#!/usr/bin/env python3
"""Gate.io USDT Perpetual scanner - HONEST middle-ground implementation.

What this DOES (verified 2026-11-21):
- Gate.io public API only, no login, no trading, read-only.
- Top 25 by 7-day quote volume: rank all 1037 tickers by 24h volume in
  1 call, then compute true 7d volume (sum of 7x 1d candle `sum` field)
  for the top 50 only. Full 1037-contract 7d scan takes ~22 min
  (20 contracts = 25.3s measured), so the 50-contract shortcut is used
  and disclosed in output.
- Monthly S/R: Gate.io has NO usable monthly candles. interval=1M is
  INVALID, interval=30d returns flat fake candles (same price, vol 0).
  Monthly candles are therefore resampled from 1d candles (limit 1000,
  ~2.7y) with pandas resample('M'). 3-bar fractal swing highs/lows.
- Dynamic N: scan 1000x 1h candles back for most recent touch within
  0.35% of a monthly swing level. N = hours ago, min 3, max 1000.
- OI 24h change: GET contract_stats?limit=288 (5-min rows, 23.9h span).
  The dedicated open_interest endpoint needs auth and is NOT used.
- Funding guardrail: -15pp if LONG and funding > +0.05%, or SHORT and
  funding < -0.05%.

What this does NOT do (do not claim otherwise):
- NO GRU. torch is not installed, RAM free ~660MB, no pretrained
  weights exist, and gate_hybrid_forecast.py does not exist.
  ML component is XGBoost (2.1.3, CPU) IF available in the venv,
  else HistGradientBoosting from sklearn, else NO ML and confidence
  is capped at 65 (rule-only) so no setup can pass the 68% filter
  on rules alone. Confidence is never invented: the ML weight is the
  walk-forward directional accuracy measured on that contract's own
  1h history, not a fixed 84%.
- No 24h price is a prediction guarantee. P_24h is the median
  absolute 24h move from the last 90 days, signed by the rule/ML
  direction. If expected move < 2% or confidence < 68%, no setup.
- No trade is executed. Output is analysis only.

Usage:
  system python:  python3 gate_scan.py --top 3
  venv (with xgboost): ~/workspace/gate-scanner/venv/bin/python gate_scan.py --top 25
"""
import argparse, json, math, os, statistics, sys, time, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

BASE = "https://api.gateio.ws/api/v4/futures/usdt"
TOUCH_TOL = 0.0035
# Tiered cascade, agreed with John 2026-11-21. Small account, every penny
# matters, and 1 big move beats 10 small ones, so deeper ranks must earn
# their way in with stricter rules, not looser ones.
# Tier 1 (ranks 1-25 by 7d volume): base rules from the cutoff discussion.
# Tier 2 (ranks 26-50): stricter on every number, plus volume/spread floors.
# Tier 3 (ranks 51-100): strictest, only scanned if Tiers 1 and 2 give 0.
# Tier 4 (ranks 101-200, added 2026-11-23, John's go): the bar is FLAT
# from Tier 2 (conf 75% / exp 3.0% / ratio 1.25) — the measured cliff is
# at rank 25, not between 26 and 200 — with a lower $10M 7d volume floor.
# The cascade order is now "prefer the more liquid coin at the same bar":
# 1-25 first, then 26-50, 51-100, finally 101-200, stopping at the first
# tier that gives >= 1 actionable setup.
TIERS = {
    1: {"conf": 68, "exp": 1.5, "ratio": 1.0, "vol7d_min": 0, "spread_max": None},
    2: {"conf": 75, "exp": 3.0, "ratio": 1.25, "vol7d_min": 50_000_000, "spread_max": 0.05},
    3: {"conf": 80, "exp": 5.0, "ratio": 1.5, "vol7d_min": 20_000_000, "spread_max": 0.05},
    4: {"conf": 75, "exp": 3.0, "ratio": 1.25, "vol7d_min": 10_000_000, "spread_max": 0.05},
}

def fetch(path, timeout=20, retries=2):
    url = BASE + path
    # Transport note (2026-11-24): curl first, urllib as fallback. Python's
    # http.client started hitting IncompleteRead on Gate responses from this
    # VM (large and small alike, 10+ failures in a row across headers,
    # timeouts and read patterns) while curl completes the same URLs every
    # time. curl-first also keeps scans fast: urllib-first with the fallback
    # added ~7-10s per fetch (3 failed attempts + sleeps), which stretched a
    # Top-3 scan to 272s and would have pushed a full cascade hours past its
    # slot. Same URL, same JSON parse either way — transport only.
    import subprocess
    try:
        out = subprocess.run(["curl", "-sSf", "--max-time", str(max(timeout, 30)), url],
                             capture_output=True, timeout=max(timeout, 30) + 10)
        out.check_returncode()
        return json.loads(out.stdout.decode("utf-8"))
    except Exception:
        pass
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:
            if i == retries:
                raise
            time.sleep(1.5 * (i + 1))

def candles(contract, interval, limit):
    return fetch(f"/candlesticks?contract={contract}&interval={interval}&limit={limit}")

def f(x):
    return float(x)

def rsi(closes, period=14):
    if len(closes) < period + 1:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0)); losses.append(max(-d, 0.0))
    ag = sum(gains[-period:]) / period; al = sum(losses[-period:]) / period
    if al == 0:
        return 100.0
    rs = ag / al
    return 100.0 - 100.0 / (1.0 + rs)

def atr(h, l, c, period=14):
    trs = []
    for i in range(1, len(h)):
        trs.append(max(h[i] - l[i], abs(h[i] - c[i-1]), abs(l[i] - c[i-1])))
    return sum(trs[-period:]) / min(period, len(trs)) if trs else 0.0

def monthly_levels(daily):
    """Resample 1d candles to calendar-month OHLC, return swing levels + FVGs.
    Pure stdlib (no pandas): the venv has no pandas, system python has
    pandas 2.1.4 where resample('ME') fails, so grouping by (year, month)
    in plain Python is the portable fix."""
    from datetime import datetime, timezone
    months = {}
    for x in sorted(daily, key=lambda y: int(y["t"])):
        dt = datetime.fromtimestamp(int(x["t"]), tz=timezone.utc)
        key = (dt.year, dt.month)
        o, h, l, c, v = f(x["o"]), f(x["h"]), f(x["l"]), f(x["c"]), f(x["v"])
        if key not in months:
            months[key] = {"o": o, "h": h, "l": l, "c": c, "v": v, "date": f"{dt.year}-{dt.month:02d}-01"}
        else:
            m = months[key]
            m["h"] = max(m["h"], h); m["l"] = min(m["l"], l); m["c"] = c; m["v"] += v
    mlist = [months[k] for k in sorted(months)]
    levels = []  # (kind, price, date)
    for i in range(1, len(mlist) - 1):
        if mlist[i]["h"] > mlist[i-1]["h"] and mlist[i]["h"] > mlist[i+1]["h"]:
            levels.append(("R", float(mlist[i]["h"]), mlist[i]["date"]))
        if mlist[i]["l"] < mlist[i-1]["l"] and mlist[i]["l"] < mlist[i+1]["l"]:
            levels.append(("S", float(mlist[i]["l"]), mlist[i]["date"]))
    fvgs = []
    for i in range(2, len(mlist)):
        if mlist[i]["l"] > mlist[i-2]["h"]:  # bullish gap
            gap = (float(mlist[i]["l"]), float(mlist[i-2]["h"]))
            mitigated = any(float(mlist[j]["l"]) <= gap[1] for j in range(i+1, len(mlist)))
            if not mitigated:
                fvgs.append(("bull", gap, mlist[i]["date"]))
        if mlist[i]["h"] < mlist[i-2]["l"]:  # bearish gap
            gap = (float(mlist[i]["h"]), float(mlist[i-2]["l"]))
            mitigated = any(float(mlist[j]["h"]) >= gap[0] for j in range(i+1, len(mlist)))
            if not mitigated:
                fvgs.append(("bear", gap, mlist[i]["date"]))
    return levels, fvgs

def prior_daily_swing(daily, direction, tp2):
    """Most recent CONFIRMED daily swing high (LONG) or swing low (SHORT)
    beyond TP2, or None. v8 trial (2026-11-24, John's go): the structure-TP
    backtest (1,290 days, top 15 contracts) found the prior daily swing high
    is the one level price genuinely respects when reached (58.6% reversal,
    median close 1.88% back below it). TP1/TP2 stay fixed R multiples; only
    the TP3 runner aims at it.
    Swing = 2-bar fractal: high above the highs of the 2 days before and the
    2 days after (mirror with lows for SHORT). Confirmed only at the close of
    the 2nd day after, so with the current in-progress day dropped, candidate
    days run to index M-3 of the completed candles. A swing between entry and
    TP2 does not count — TP3 must sit beyond TP2."""
    comp = sorted(daily, key=lambda y: int(y["t"]))[:-1]  # drop in-progress day
    m = len(comp)
    if m < 5:
        return None
    highs = [f(x["h"]) for x in comp]
    lows = [f(x["l"]) for x in comp]
    for j in range(m - 3, 1, -1):  # most recent confirmed first
        if direction == 1:
            if (highs[j] > highs[j-2] and highs[j] > highs[j-1]
                    and highs[j] > highs[j+1] and highs[j] > highs[j+2]
                    and highs[j] > tp2):
                return highs[j]
        else:
            if (lows[j] < lows[j-2] and lows[j] < lows[j-1]
                    and lows[j] < lows[j+1] and lows[j] < lows[j+2]
                    and lows[j] < tp2):
                return lows[j]
    return None

def tp3_level(price, direction, exp_move_pct, r_pct, swing=None):
    """TP3 = further of the 24h target and TP2, or the prior daily swing
    high/low when one sits beyond TP2 (v8 trial). r_pct is R as a % of price.
    Returns (tp3_price, source) with source in p24h / tp2 / swing_high /
    swing_low. Shared by the fresh-setup path and the EXTEND_24H path so
    both derive TP3 the same way.
    Cap (2026-11-24, John's go): the swing only replaces TP3 when its
    distance from entry is at most 1.5x the TP2 distance. The backtest's
    signal lives in swing highs 0-8% away (reached 17%, reversed 62%);
    8-15% away they were reached 1.8% and reversed 0% — a far swing high
    is a level the runner will never bank, worse than TP2. Live check that
    forced the cap: BTC swing +32.9%, SOXL +34.4%, ETH -12.4% all exceed
    1.5x their TP2 distance, so all three fall back to TP2."""
    tp2 = price * (1 + direction * 2.5 * r_pct / 100)
    tp2_move = 2.5 * r_pct
    if swing is not None and ((direction == 1 and swing > tp2)
                              or (direction == -1 and swing < tp2)):
        swing_move = abs(swing / price - 1) * 100 if price else 0
        if swing_move <= 1.5 * tp2_move:
            return swing, ("swing_high" if direction == 1 else "swing_low")
    tp3_move = max(exp_move_pct, 2.5 * r_pct)
    return (price * (1 + direction * tp3_move / 100),
            "p24h" if tp3_move == exp_move_pct else "tp2")

def anchor_cap(conf, n, has_anchor):
    """Cap confidence at 67.9% when the monthly anchor is missing or stale
    (N > 168h). 67.9% sits below every tier bar (Tier 1 needs >=68%), so a
    capped setup can never be actionable. Anchor-freshness block (2026-11-24,
    John's go): the backtest (257 reads) showed hit rate falls 53.6%
    (N<=24h) -> 38.8% (N>168h), and 5 of 7 actionable picks had N>168h, all
    losers. Returns the capped confidence."""
    if not has_anchor or n > 168:
        return min(conf, 67.9)
    return conf

def fvgs_from_candles(cand, min_width_pct=0.1, ref_price=0):
    """Unmitigated fair value gaps on any candle list (1h, 4h, daily).
    Bull gap: low[i] > high[i-2]; bear gap: high[i] < low[i-2]. A gap
    counts only if its width is at least min_width_pct of ref_price (a
    $0.02 gap on a $41 coin is noise, not structure) and no later candle
    has traded through it. Returns [(kind, (lo, hi))] with lo < hi.
    v4: monthly FVGs are too far away (30-157% in our scans) to be a stop
    or target for a 24h trade, so structure comes from 4h/1h gaps."""
    out = []
    for i in range(2, len(cand)):
        lo_i, hi_i = f(cand[i]["l"]), f(cand[i]["h"])
        hi_2, lo_2 = f(cand[i-2]["h"]), f(cand[i-2]["l"])
        if lo_i > hi_2:
            gap = (hi_2, lo_i)
            if ref_price and (gap[1] - gap[0]) / ref_price * 100 < min_width_pct:
                continue
            if not any(f(cand[j]["l"]) <= gap[0] for j in range(i + 1, len(cand))):
                out.append(("bull", gap))
        if hi_i < lo_2:
            gap = (hi_i, lo_2)
            if ref_price and (gap[1] - gap[0]) / ref_price * 100 < min_width_pct:
                continue
            if not any(f(cand[j]["h"]) >= gap[1] for j in range(i + 1, len(cand))):
                out.append(("bear", gap))
    return out

def order_blocks(cand):
    """Unmitigated ICT order blocks on any candle list (4h in practice).
    Bearish OB: the last up-candle before a displacement down-candle that
    closes below the prior candle's low; zone = that candle's high-low.
    Bullish OB: the last down-candle before a displacement up-candle that
    closes above the prior candle's high. Displacement = body >= 1.2x the
    median body of the previous 20 candles. An OB is dead (mitigated) if
    any later candle CLOSES through its zone (bear: close > zone high;
    bull: close < zone low); wicks inside the zone do not kill it.
    Returns [(kind, lo, hi, t)] with kind 'bear'/'bull', lo < hi.
    v9 (2026-11-25): the wick stop is set from 72h of mostly-downward
    wicks, so it underestimates the bounce right after a crash leg —
    the 21:00 Nov 25 fresh HYPE SL $58.15 was clipped by a $58.18
    bounce high, XRP $0.909 by $0.9136, while the carried stops (inside
    the $59.17-$60.71 HYPE block) survived."""
    out = []
    for i in range(2, len(cand)):
        o_i, h_i, l_i, c_i = f(cand[i]["o"]), f(cand[i]["h"]), f(cand[i]["l"]), f(cand[i]["c"])
        o_p, h_p, l_p, c_p = f(cand[i - 1]["o"]), f(cand[i - 1]["h"]), f(cand[i - 1]["l"]), f(cand[i - 1]["c"])
        bodies = [abs(f(x["c"]) - f(x["o"])) for x in cand[max(0, i - 20):i]]
        med = statistics.median(bodies) if bodies else 0
        if abs(c_i - o_i) < 1.2 * med:
            continue
        if c_i < l_p and c_p > o_p:
            out.append(("bear", l_p, h_p, cand[i - 1]["t"], i - 1))
        elif c_i > h_p and c_p < o_p:
            out.append(("bull", l_p, h_p, cand[i - 1]["t"], i - 1))
    live = []
    for kind, lo, hi, t, idx in out:
        later = cand[idx + 1:]
        if kind == "bear":
            dead = any(f(c["c"]) > hi for c in later)
        else:
            dead = any(f(c["c"]) < lo for c in later)
        if not dead:
            live.append((kind, lo, hi, t))
    return live

def ob_stop_for(side, entry, wick_sl, h4, atr):
    """v9: the order-block stop candidate for a fresh setup. SHORT: the
    nearest unmitigated bearish OB whose zone HIGH sits above the entry;
    candidate SL = OB high + 0.1*ATR. LONG: the nearest unmitigated
    bullish OB whose zone LOW sits below the entry; candidate SL = OB
    low - 0.1*ATR. Returns (candidate_sl_or_None, ob_zone_or_None) with
    ob_zone = [lo, hi]. wick_sl is accepted for signature symmetry with
    the call site; the candidate itself depends only on entry, the OBs
    and ATR — whether the wick stop is already beyond the block is
    decided by apply_ob_stop, not here.
    NOTE (deviation from the first-draft spec, 2026-11-25): the draft
    said "zone LOW above the entry", which SKIPS the block the entry
    sits inside — exactly the block the stop must clear (13:15-style
    HYPE entry $59.33 sits inside the $59.17-$60.71 zone; the draft rule
    picked the $68.09 block instead and called the trade late at 5.4x).
    The filter is therefore zone HIGH above the entry (SHORT) / zone LOW
    below it (LONG): an entry inside supply still gets the stop beyond
    that supply, and the lateness distance is 0 there, as the lateness
    spec's "zero when the entry sits at or inside the zone" requires."""
    obs = order_blocks(h4)
    if side == "SHORT":
        cands = [(lo, hi) for kind, lo, hi, _t in obs
                 if kind == "bear" and hi > entry]
        if not cands:
            return None, None
        lo, hi = min(cands, key=lambda x: x[0])
        return hi + 0.1 * (atr or 0), [lo, hi]
    cands = [(lo, hi) for kind, lo, hi, _t in obs
             if kind == "bull" and lo < entry]
    if not cands:
        return None, None
    lo, hi = max(cands, key=lambda x: x[1])
    return lo - 0.1 * (atr or 0), [lo, hi]

def apply_ob_stop(side, entry, wick_sl, ob_cand, ob_zone, net_move, ratio_bar):
    """v9: decide whether the OB stop replaces the wick stop.
    Returns (final_sl, ob_stop_used, ob_gap_flag).
    - No OB: wick stop stands, no flag.
    - Wick stop already beyond the block: protected already, keep it.
    - Candidate affordable (net move / candidate SL distance >= the
      tier's ratio bar): use the candidate.
    - Otherwise the stop sits below supply with no affordable
      protection: keep the wick stop and flag the gap."""
    if ob_cand is None or ob_zone is None:
        return wick_sl, False, False
    if side == "SHORT" and wick_sl >= ob_zone[1]:
        return wick_sl, False, False
    if side == "LONG" and wick_sl <= ob_zone[0]:
        return wick_sl, False, False
    cand_dist = abs(ob_cand / entry - 1) * 100 if entry else 0
    cand_ratio = net_move / cand_dist if cand_dist else 0
    if cand_ratio >= ratio_bar:
        return ob_cand, True, False
    return wick_sl, False, True

def ob_lateness(side, entry, ob_zone, net_move):
    """v9: when the nearest supply/demand is far away the trade is LATE
    (most of the move is already done), not just hard to stop. Distance
    is entry to the NEAR edge of the nearest relevant OB, as % of entry
    (0 when the entry sits at or inside the zone). Returns
    (ob_distance_pct, ob_distance_x_exp, late_block, reason). late_block
    is True when the OB sits more than 4x the expected net day move
    away. No OB, or no usable net move, means no lateness call."""
    if ob_zone is None:
        return None, None, False, None
    if side == "SHORT":
        dist = max(0.0, (ob_zone[0] - entry) / entry * 100) if entry else 0.0
        what = "supply"
    else:
        dist = max(0.0, (entry - ob_zone[1]) / entry * 100) if entry else 0.0
        what = "demand"
    if net_move is None or net_move <= 0:
        return round(dist, 2), None, False, None
    x = dist / net_move
    if x > 4.0:
        return round(dist, 2), round(x, 2), True, (
            f"too late — nearest {what} >4x expected move away")
    return round(dist, 2), round(x, 2), False, None

def vol_ratio(closes, recent_h=24, base_h=720):
    """Volatility regime ratio (v10, pure function): mean |1h return| over
    the last `recent_h` hours divided by the median |1h return| over the
    last `base_h` hours (30d). >1 = running hotter than its own norm.
    Returns 1.0 when there is not enough data or the baseline is flat.
    Evidence: BTC/ETH/BNB 1h, Sep 2024-Nov 2026 — after a top-decile
    volatile hour the next hour is above-median volatile ~70% of the
    time (vs 50% base); a high-vol 24h predicts a high-vol next 24h
    ~55% (vs 25%). Volatility clusters, so the stop scales with the
    regime. The 24h recent window matches the setup's 24h horizon; the
    24h leg decayed late on ETH, so the factor is capped (see vol_factor)."""
    if not closes or len(closes) < recent_h + 2:
        return 1.0
    rets = [abs(closes[i] / closes[i - 1] - 1.0)
            for i in range(1, len(closes)) if closes[i - 1]]
    if len(rets) < recent_h:
        return 1.0
    recent = rets[-recent_h:]
    base = rets[-base_h:] if len(rets) >= base_h else rets
    med = sorted(base)[len(base) // 2] if base else 0
    if not med:
        return 1.0
    return (sum(recent) / len(recent)) / med


def vol_factor(own_ratio, market_ratio=None, cap=2.5):
    """Adaptive stop multiplier (v10). Magnitude only, never directional.
    Floor 1.0 — a quiet regime never narrows the stop below the v3
    wick/ATR stop (which is already too tight: it survives only ~39% of
    adverse moves). Cap 2.5 — a 2.5% stop survives ~76% (test 4). Takes
    the max of the coin's own ratio and the market-wide ratio: vol spills
    across coins at near-full strength (65-68% cross-coin vs 68-72%
    own-coin), so a quiet coin in a loud market is still a loud hour."""
    r = own_ratio
    if market_ratio is not None:
        r = max(r, market_ratio)
    return min(max(r, 1.0), cap)


def rsi_series(closes, period=14):
    """Rolling RSI(14) with the same simple-average method as rsi(), so the
    last value matches rsi(closes). None before index `period`."""
    out = [None] * len(closes)
    for i in range(period, len(closes)):
        ch = [closes[j] - closes[j - 1] for j in range(i - period + 1, i + 1)]
        ag = sum(c for c in ch if c > 0) / period
        al = sum(-c for c in ch if c < 0) / period
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out

def reversal_signals(h4, funding_hist, cur_funding, direction):
    """Turning-point detection for the v5 hard block. direction is -1 for a
    SHORT (we look for a BOTTOM) or +1 for a LONG (we look for a TOP).
    Five signals, all from data already fetched except funding history:
      A funding percentile: current funding vs last 30 settlements (~10d).
        SHORT: percentile <= 5 (the short is maximally crowded).
        LONG:  percentile >= 95.
      B 4h RSI divergence: price makes a lower low but RSI a higher low
        (SHORT) / higher high but RSI lower high (LONG), last two 4h
        swing extremes in 72h.
      C 4h structure break: last 4h close above the highest high of the
        previous 6 4h candles (SHORT) / below the lowest low (LONG).
        This is the NECESSARY condition for the block: a bounce that
        never breaks structure is noise inside the trend, and the
        god-level trade (short BTC $90k -> $50k straight through every
        bounce) must survive it.
      D %B extreme on 4h (20-period, 2 std): %B < 0.05 (SHORT) / > 0.95
        (LONG) — price statistically stretched.
      E volume climax (v11, shape removed): the highest-volume 4h
        candle in the last 72h is at or above the 99th percentile of
        4h volume over the bars passed in (250 on both scanners) —
        top ~1%, with a median guard so flat volume cannot fire it.
        The hammer / shooting-star shape is gone — the 60-pattern
        census found Hammer (+0.83pp) and Shooting Star (+0.88pp) are
        coin flips at 15m and anti-predictive at 1d/3d (Hammer
        -5.03pp / -11.60pp); no pattern survives any timeframe. The
        volume spike itself is the real signal (volume-only test:
        top-decile volume-spike fade +3.19pp at 15m, split-stable,
        24/24 coins). Threshold chosen by fire rate, not by feel: 2x
        median fires 85.9% of the time (a constant, not a vote); the
        p99 rule fires 26.2% (old hammer-shape E fired 18.4%),
        measured on 10 coins x 201 windows of live 4h data.
    Score = number of signals true. Hard block only when C is true AND
    score >= 2. Score >= 2 without C is a warning only — stretched
    conditions alone (divergence, %B, crowded funding) fire constantly
    in a crash and must never block a trend trade by themselves.
    Returns dict(signals, score, block, warning)."""
    closes = [f(c["c"]) for c in h4]
    highs = [f(c["h"]) for c in h4]
    lows = [f(c["l"]) for c in h4]
    opens = [f(c["o"]) for c in h4]
    vols = [f(c["v"]) for c in h4]
    sig = {}
    # A: funding percentile
    if funding_hist and len(funding_hist) >= 10 and cur_funding is not None:
        pct = sum(1 for r in funding_hist if r <= cur_funding) / len(funding_hist) * 100
        sig["funding_pctile"] = round(pct, 1)
        sig["funding_extreme"] = pct <= 5 if direction == -1 else pct >= 95
    else:
        sig["funding_pctile"] = None
        sig["funding_extreme"] = False
    # B: 4h RSI divergence on the last two swing extremes (72h = 18 candles)
    rs = rsi_series(closes)
    n = len(closes)
    lo_i = max(0, n - 18)
    def _swings(vals, want_min):
        out = []
        for i in range(max(2, lo_i), n - 2):
            w = vals[i - 2:i + 3]
            if (want_min and vals[i] == min(w)) or (not want_min and vals[i] == max(w)):
                out.append(i)
        return out
    if direction == -1:
        sw = _swings(closes, True)
        sig["rsi_divergence"] = bool(
            len(sw) >= 2 and closes[sw[-1]] < closes[sw[-2]]
            and rs[sw[-1]] is not None and rs[sw[-2]] is not None
            and rs[sw[-1]] > rs[sw[-2]])
    else:
        sw = _swings(closes, False)
        sig["rsi_divergence"] = bool(
            len(sw) >= 2 and closes[sw[-1]] > closes[sw[-2]]
            and rs[sw[-1]] is not None and rs[sw[-2]] is not None
            and rs[sw[-1]] < rs[sw[-2]])
    # C: 4h structure break vs previous 6 candles (24h)
    if len(closes) >= 8:
        if direction == -1:
            sig["structure_break"] = closes[-1] > max(highs[-7:-1])
        else:
            sig["structure_break"] = closes[-1] < min(lows[-7:-1])
    else:
        sig["structure_break"] = False
    # D: %B on 4h, 20-period
    if len(closes) >= 20:
        m = statistics.mean(closes[-20:])
        sd = statistics.pstdev(closes[-20:])
        pb = (closes[-1] - (m - 2 * sd)) / (4 * sd) if sd > 0 else 0.5
        sig["pct_b"] = round(pb, 2)
        sig["pct_b_extreme"] = pb < 0.05 if direction == -1 else pb > 0.95
    else:
        sig["pct_b"] = None
        sig["pct_b_extreme"] = False
    # E (v11): volume climax ONLY — the hammer / shooting-star shape
    # is gone. The 60-pattern census (Phase 9) found Hammer +0.83pp and
    # Shooting Star +0.88pp at 15m (coin flips), and both ANTI-predictive
    # at 1d/3d (Hammer -5.03pp / -11.60pp); no pattern survives any
    # timeframe. The shape contributed nothing. What IS real is the
    # volume: the volume-only test found top-decile volume-spike fades
    # real (+3.19pp at 15m, split-stable, 24/24 coins). So E is now:
    # the highest-volume 4h candle in the last 18 bars (72h) is at or
    # above the 99th percentile of 4h volume over the bars passed in
    # (250 on both scanners) — top ~1%. Threshold chosen by fire rate,
    # not by feel: 2x median fires 85.9% of the time (a constant, not
    # a vote); the p99 rule fires 26.2% (the old hammer-shape E fired
    # 18.4%), measured on 10 coins x 201 windows of live 4h data.
    # The median guard is a degenerate guard only: on flat volume
    # (every bar the same volume) the recent max equals the median and
    # there is no climax to detect.
    sig["volume_climax"] = False
    if len(h4) >= 50:
        srt = sorted(vols)
        p99 = srt[min(len(srt) - 1, int(0.99 * len(srt)))]
        med = statistics.median(vols)
        j = max(0, n - 18)
        max_vol_recent = max(vols[j:])
        sig["volume_climax"] = bool(max_vol_recent >= p99 and max_vol_recent > med)
    score = sum([sig["funding_extreme"], sig["rsi_divergence"],
                 sig["structure_break"], sig["pct_b_extreme"], sig["volume_climax"]])
    block = bool(sig["structure_break"] and score >= 2)
    warning = bool(score >= 2 and not block)
    return {"signals": sig, "score": score, "block": block, "warning": warning}

def recheck_verdict(pos, cur, session, now_utc, touches):
    """Verdict for one open position. pos: the position record (fresh
    setup or carried forward from the previous recheck). cur: this run's
    result for the contract (or None if not scanned). session: 'morning'
    (report-only: only hard invalidation closes) or 'evening' (decision:
    a weak setup closes before the night session). touches: dict of booleans sl_hit,
    tp1_hit, tp2_hit, tp3_hit from 1h candles since checked_from_utc.
    Returns (verdict, reason).
    v7 (John's fix, 2026-11-22): no position lives forever. The thesis
    is 24h and every setup carries a time stop. At the time stop the
    position closes at market — unless it earns ONE 24h extension:
    winning, still passing its tier bar with fresh numbers, and the
    funding-aware ratio still passing for the next day. Then the stop
    trails to breakeven (the extension risks no capital, only the open
    profit) and the targets re-derive from the current price. Max life
    48h, no second extension, a loser never extends. The v6 asymmetry
    still holds inside the window: the morning recheck only ever closes
    on hard invalidation, the evening scan decides on weakness."""
    tier = pos.get("tier", 1)
    rule = TIERS.get(tier, TIERS[1])
    side = pos["side"]
    direction = 1 if side == "LONG" else -1
    if touches.get("sl_hit"):
        return ("SL_HIT", f"stop ${pos['sl']:,.2f} was touched — closed at a loss")
    if touches.get("tp3_hit"):
        return ("TP3_HIT", f"final target ${pos['tp3']:,.2f} was touched — fully banked, position closed")
    notes = []
    if touches.get("tp1_hit"):
        notes.append(f"TP1 ${pos['tp1']:,.2f} touched — 40% banked")
    if touches.get("tp2_hit"):
        notes.append(f"TP2 ${pos['tp2']:,.2f} touched — 75% banked")
    note = (" — " + "; ".join(notes)) if notes else ""
    if cur is None:
        return ("NOT_SCANNED", "contract was not scanned this run — hold to the next scan" + note)
    opp = "LONG" if side == "SHORT" else "SHORT"
    if cur["side"] == opp and cur["confidence"] >= rule["conf"]:
        return ("CLOSE_HARD", f"direction flipped to {opp} at {cur['confidence']:.0f}% confidence" + note)
    # v11: a monthly-bias flip no longer hard-closes a carried position.
    # Same evidence as the fresh-setup gate (bias -> direction 50.5% vs
    # 51.2% base): the flip carries no 24h information. The position now
    # closes on SL/TP/time-stop/direction-flip/reversal-block only.
    if cur["reversal_block"]:
        return ("CLOSE_HARD", "reversal block fired — the turn has started" + note)

    def _passes():
        return (cur["confidence"] >= rule["conf"] and cur["expected_24h_move_pct"] >= rule["exp"]
                and cur["exp_sl_ratio"] >= rule["ratio"])
    # Time stop: the thesis window is over. Expire, or earn one extension.
    try:
        stop_dt = datetime.fromisoformat(pos["time_stop_utc"]) if pos.get("time_stop_utc") else None
    except Exception:
        stop_dt = None
    try:
        entered_dt = datetime.fromisoformat(pos["entered_utc"]) if pos.get("entered_utc") else None
    except Exception:
        entered_dt = None
    hours_old = (now_utc - entered_dt).total_seconds() / 3600 if entered_dt else 24.0
    expired = (stop_dt is not None and now_utc >= stop_dt) or (stop_dt is None and hours_old >= 24)
    if expired:
        if pos.get("extensions", 0) == 0:
            cur_price = cur["price"]
            in_favor = (cur_price - pos["entry"]) * direction > 0
            if in_favor and _passes():
                return ("EXTEND_24H", f"winning and still passes — stop trails to breakeven "
                        f"${pos['entry']:,.2f}, targets re-derived, new close-by +24h (max 48h total)" + note)
        return ("CLOSE_EXPIRED", f"24h window over ({hours_old:.0f}h old) — close at market" + note)
    if session == "morning":
        if _passes():
            return ("HOLD", "still passes its tier bar" + note)
        return ("HOLD_WEAK", f"weakened (conf {cur['confidence']:.0f}%, below the bar) — morning is slow, evening decides" + note)
    if _passes():
        return ("HOLD", "still passes its tier bar" + note)
    return ("CLOSE_WEAK", f"no longer passes its tier bar (conf {cur['confidence']:.0f}%) — close before the night session" + note)

def ml_direction(h1):
    """Ensemble ML: XGBoost + LightGBM + LogisticRegression soft vote.
    10 features (RSI, ATR%, 24h/72h momentum, distance to 24h high/low,
    5h/1h returns, volume ratio, ATR regime ratio). Target is the sign of
    the 24h-ahead return. Honest 3-fold expanding walk-forward accuracy,
    plus the majority-class baseline on the same test folds for reference.
    The caller applies the ML weight only when accuracy >= 50% (better
    than a coin flip); below that the model is actively misleading and
    confidence caps at 65, same as missing ML. Returns
    (p_long, accuracy, baseline, model_name). GRU was ruled out earlier
    (no torch, ~660MB RAM free, no pretrained weights); this ensemble is
    the feasible hybrid instead: three different algorithm families whose
    averaged probabilities are more stable than any single model. On
    2026-11-21 benchmarks (5 contracts, 904 samples each) the ensemble
    averaged 57.3% walk-forward accuracy vs 56.0% XGBoost alone, and was
    the most stable across folds -- but it only beat the majority baseline
    on 1 of 5 contracts (HYPE 73.3% vs 60.2%). The baseline is reported,
    not used as the gate: in a crash week it hits ~85% and no model can
    beat it, so the gate is accuracy >= 50% (better than a coin flip).
    """
    import statistics
    closes = [f(x["c"]) for x in h1]
    highs = [f(x["h"]) for x in h1]
    lows = [f(x["l"]) for x in h1]
    vols = [f(x.get("v") or 0) for x in h1]
    if len(closes) < 200:
        return None, None, None, "none: <200 candles"
    try:
        import numpy as np
        from sklearn.ensemble import HistGradientBoostingClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
    except Exception:
        return None, None, None, "none: sklearn missing"
    X, y = [], []
    for i in range(72, len(closes) - 24):
        r = rsi(closes[:i+1])
        a = atr(highs[:i+1], lows[:i+1], closes[:i+1]) / closes[i] if closes[i] else 0
        atr_hist = [atr(highs[:j+1], lows[:j+1], closes[:j+1]) / closes[j]
                    for j in range(max(30, i-30), i+1) if closes[j]]
        atr_ratio = a / (statistics.mean(atr_hist) if atr_hist else a) if a else 0
        vol_ratio = vols[i] / (statistics.mean(vols[max(0, i-20):i]) or 1) if i >= 20 else 1
        mom24 = closes[i] / closes[i-24] - 1 if i >= 24 else 0
        mom72 = closes[i] / closes[i-72] - 1 if i >= 72 else 0
        hi24 = max(highs[i-23:i+1]) if i >= 23 else highs[i]
        lo24 = min(lows[i-23:i+1]) if i >= 23 else lows[i]
        X.append([r, a, mom24, closes[i]/hi24 - 1, closes[i]/lo24 - 1,
                  closes[i]/closes[i-5]-1, vol_ratio, closes[i]/closes[i-1]-1,
                  mom72, atr_ratio])
        y.append(1 if closes[i+24] > closes[i] else 0)
    if len(X) < 100:
        return None, None, None, "none: <100 samples"
    X = np.array(X); y = np.array(y)

    def make_models():
        models = []
        try:
            import xgboost as xgb
            models.append(("xgb", lambda: xgb.XGBClassifier(
                n_estimators=120, max_depth=3, learning_rate=0.08,
                subsample=0.9, eval_metric="logloss", n_jobs=2)))
        except Exception:
            pass
        try:
            import lightgbm as lgb
            models.append(("lgb", lambda: lgb.LGBMClassifier(
                n_estimators=120, max_depth=3, learning_rate=0.08,
                subsample=0.9, verbose=-1, n_jobs=2)))
        except Exception:
            pass
        models.append(("logreg", lambda: make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=500, C=0.5))))
        return models

    def ensemble_proba(models, Xtr, ytr, Xte):
        ps = []
        for _name, make in models:
            m = make()
            m.fit(Xtr, ytr)
            ps.append(m.predict_proba(Xte)[:, 1])
        return np.mean(ps, axis=0)

    models = make_models()
    if not models:
        return None, None, None, "none: no models"
    n = len(X)
    accs, bases = [], []
    try:
        for b in (0.60, 0.75, 0.90):
            s = int(n * b); e = min(n, s + int(n * 0.10))
            if e - s < 20:
                continue
            p = ensemble_proba(models, X[:s], y[:s], X[s:e])
            accs.append(float(((p > 0.5).astype(int) == y[s:e]).mean()))
            maj = max(y[s:e].mean(), 1 - y[s:e].mean())
            bases.append(float(maj))
        if not accs:
            return None, None, None, "none: no folds"
        acc = float(np.mean(accs)); base = float(np.mean(bases))
        p_all = ensemble_proba(models, X, y, X[-1:])
        p_long = float(p_all[0])
        name = "ens-" + "+".join(m[0] for m in models)
        return p_long, acc, base, name
    except Exception as e:
        return None, None, None, f"none: train failed {e}"

def scan_contract(contract, tick, max_lev, tier=1, vol7d=0, market_ratio=None):
    out = {"contract": contract, "tier": tier, "vol7d_usd": vol7d}
    funding = f(tick.get("funding_rate") or 0)
    out["funding_pct"] = funding * 100
    # Live bid/ask spread, for the Tier 2/3 spread floors.
    try:
        bid = f(tick.get("highest_bid") or 0); ask = f(tick.get("lowest_ask") or 0)
        out["spread_pct"] = (ask - bid) / ((bid + ask) / 2) * 100 if bid and ask else None
    except Exception:
        out["spread_pct"] = None
    out["mark_price"] = f(tick.get("mark_price") or tick.get("last") or 0)
    out["leverage_max"] = int(float(max_lev or 20))
    # 1h candles
    h1 = candles(contract, "1h", 1000)
    h1 = sorted(h1, key=lambda x: int(x["t"]))
    closes = [f(x["c"]) for x in h1]; highs = [f(x["h"]) for x in h1]; lows = [f(x["l"]) for x in h1]
    out["live_1m_price"] = None
    try:
        m1 = candles(contract, "1m", 30)
        m1 = sorted(m1, key=lambda x: int(x["t"]))
        out["live_1m_price"] = f(m1[-1]["c"])
        out["m1_candles"] = len(m1)
    except Exception as e:
        out["m1_error"] = str(e)
    price = out["live_1m_price"] or closes[-1]
    out["price"] = price
    # Monthly levels from daily
    daily = candles(contract, "1d", 1000)
    levels, fvgs = monthly_levels(daily)
    out["monthly_levels"] = len(levels); out["monthly_fvgs"] = len(fvgs)
    # Dynamic N: most recent touch within 0.35%
    best = None  # (N, kind, level, date)
    for kind, lvl, date in levels:
        for idx in range(len(h1) - 1, -1, -1):
            if lows[idx] <= lvl * (1 + TOUCH_TOL) and highs[idx] >= lvl * (1 - TOUCH_TOL):
                n = len(h1) - 1 - idx
                if best is None or n < best[0]:
                    best = (n, kind, lvl, date)
                break
    if best is None:
        n, kind, lvl = 1000, None, None
    else:
        n, kind, lvl, _date = best
    n = max(3, min(1000, n))
    out["N"] = n; out["anchor_kind"] = kind; out["anchor_level"] = lvl
    # v4 multi-timeframe: monthly = bias only. The anchor is too far away
    # (30-167% in our scans) to be a stop or target for a 24h trade, but
    # it still says which way the big picture leans. Bias rule: support
    # holding or resistance broken = LONG; support broken or resistance
    # holding = SHORT. No anchor = NEUTRAL.
    if kind is None or lvl is None:
        bias = "NEUTRAL"
    elif (kind == "S" and price >= lvl) or (kind == "R" and price > lvl):
        bias = "LONG"
    else:
        bias = "SHORT"
    out["monthly_bias"] = bias
    # 4h FVG structure (one extra public call) + 1h FVGs from the candles
    # we already fetch. Minimum width 0.1% of price: a $0.02 gap is noise.
    try:
        h4 = sorted(candles(contract, "4h", 250), key=lambda x: int(x["t"]))
        f4 = fvgs_from_candles(h4, 0.1, price)
    except Exception as e:
        h4, f4 = [], []
        out["fvg4h_error"] = str(e)
    # v5: funding history for the turning-point percentile (30 settlements,
    # ~10 days, 1 extra public call). Stored raw; the percentile is
    # computed once the trade direction is known.
    try:
        fh = fetch(f"/funding_rate?contract={contract}&limit=30")
        out["funding_hist"] = [f(x["r"]) for x in fh]
    except Exception as e:
        out["funding_hist"] = []
        out["funding_hist_error"] = str(e)
    f1 = fvgs_from_candles(h1, 0.1, price)
    out["fvg4h_count"] = len(f4); out["fvg1h_count"] = len(f1)
    def _nearest(fv, kind_want, above):
        cands = [(lo, hi) for k, (lo, hi) in fv
                 if k == kind_want and ((lo > price) if above else (hi < price))]
        if not cands:
            return None
        return min(cands, key=lambda x: x[0]) if above else max(cands, key=lambda x: x[1])
    out["fvg4h_bear_above"] = _nearest(f4, "bear", True)
    out["fvg4h_bull_below"] = _nearest(f4, "bull", False)
    out["fvg1h_bear_above"] = _nearest(f1, "bear", True)
    out["fvg1h_bull_below"] = _nearest(f1, "bull", False)
    # Anchored VWAP from touch candle
    start = len(h1) - n
    tpv = 0.0; vol = 0.0
    for x in h1[start:]:
        tp = (f(x["h"]) + f(x["l"]) + f(x["c"])) / 3
        v = f(x["v"]); tpv += tp * v; vol += v
    out["anchored_vwap"] = tpv / vol if vol else price
    out["vwap_dist_pct"] = (price / out["anchored_vwap"] - 1) * 100 if out["anchored_vwap"] else 0
    a = atr(highs, lows, closes)
    out["atr_pct"] = a / price * 100 if price else 0
    out["atr"] = a
    out["rsi14"] = rsi(closes)
    # Median absolute 24h move, last 90 days of 1h closes (kept for reference;
    # the actionable ratio below uses the directional 30-day move instead).
    moves = [abs(closes[i] / closes[i-24] - 1) * 100 for i in range(24, len(closes))]
    moves_sorted = sorted(moves[-2160:]) if moves else [0]
    out["median_24h_move_pct"] = moves_sorted[len(moves_sorted)//2] if moves_sorted else 0
    # Signed 24h returns, last 30 days (720 hourly values), for the
    # directional expected move: a SHORT only earns down moves, a LONG
    # only up moves. The absolute median mixes both and misstates either.
    signed30 = [(closes[i] / closes[i-24] - 1) * 100 for i in range(max(24, len(closes)-720), len(closes))]
    out["_signed30"] = signed30
    # OI 24h + crowd positioning from the same contract_stats response
    # (no extra API call): long/short ratios and liquidation imbalance.
    try:
        stats = fetch(f"/contract_stats?contract={contract}&limit=288")
        oi0 = f(stats[0]["open_interest_usd"]); oi1 = f(stats[-1]["open_interest_usd"])
        out["oi_change_24h_pct"] = (oi1 / oi0 - 1) * 100 if oi0 else 0
        out["oi_usd"] = oi1
        last = stats[-1]
        out["lsr_account"] = f(last.get("lsr_account") or 0)
        out["lsr_taker"] = f(last.get("lsr_taker") or 0)
        out["top_lsr_account"] = f(last.get("top_lsr_account") or 0)
        out["long_liq_usd"] = f(last.get("long_liq_usd") or 0)
        out["short_liq_usd"] = f(last.get("short_liq_usd") or 0)
    except Exception as e:
        out["oi_change_24h_pct"] = 0; out["oi_error"] = str(e)
        out["lsr_account"] = None; out["lsr_taker"] = None; out["top_lsr_account"] = None
        out["long_liq_usd"] = None; out["short_liq_usd"] = None
    # Order-book depth within 1% of mid: the slippage/manipulation guard.
    try:
        ob = fetch(f"/order_book?contract={contract}&limit=20")
        asks = [(f(a["p"]), f(a["s"])) for a in ob.get("asks", [])]
        bids = [(f(b["p"]), f(b["s"])) for b in ob.get("bids", [])]
        mid = (asks[0][0] + bids[0][0]) / 2 if asks and bids else price
        out["depth_bid_1pct_usd"] = sum(s * p for p, s in bids if p >= mid * 0.99)
        out["depth_ask_1pct_usd"] = sum(s * p for p, s in asks if p <= mid * 1.01)
        out["depth_total_1pct_usd"] = out["depth_bid_1pct_usd"] + out["depth_ask_1pct_usd"]
        out["depth_bid_ask_ratio"] = (out["depth_bid_1pct_usd"] / out["depth_ask_1pct_usd"]
                                      if out["depth_ask_1pct_usd"] else None)
    except Exception as e:
        out["depth_error"] = str(e)
        out["depth_bid_1pct_usd"] = None; out["depth_ask_1pct_usd"] = None
        out["depth_total_1pct_usd"] = None; out["depth_bid_ask_ratio"] = None
    # ML ensemble (XGBoost + LightGBM + LogisticRegression soft vote)
    p_long, acc, base, model = ml_direction(h1)
    out["ml_model"] = model; out["ml_p_long"] = p_long; out["ml_accuracy"] = acc
    out["ml_baseline"] = base
    # Edge gate: the walk-forward baseline is the majority-class rate on
    # the test folds, which hits 85% in a crash week (nearly every 24h
    # window is down) -- no model can beat that, and gating on it would
    # switch ML off permanently in any strong trend, making the scanner
    # silent forever. The honest bar is simpler: a model worse than a
    # coin flip (accuracy < 50%) is actively misleading and its weight is
    # not applied (confidence caps at 65, same as missing ML). The
    # baseline is still reported so the weakness stays visible.
    out["ml_beats_baseline"] = bool(acc is not None and base is not None and acc > base)
    out["ml_edge_ok"] = bool(acc is not None and acc >= 0.50)
    # Direction + confidence (honest weights, ML capped if missing)
    long_score = 0.0; short_score = 0.0
    # S/R reaction 30%: price above support + above VWAP = long bias, etc.
    if kind == "S" and price >= lvl * 0.999:
        long_score += 30
    elif kind == "R" and price <= lvl * 1.001:
        short_score += 30
    elif price > out["anchored_vwap"]:
        long_score += 15
    else:
        short_score += 15
    # MSS/FVG 20%: RSI + momentum
    if out["rsi14"] > 55: long_score += 20
    elif out["rsi14"] < 45: short_score += 20
    else: long_score += 10; short_score += 10
    # Funding/OI 15%
    if out["oi_change_24h_pct"] > 0 and funding <= 0.0005: long_score += 15
    elif out["oi_change_24h_pct"] < 0 and funding >= -0.0005: short_score += 15
    else: long_score += 7; short_score += 7
    # ML 35% -- only when the ensemble is at least better than chance.
    if p_long is not None and acc is not None and out["ml_edge_ok"]:
        ml_long = min(35.0, p_long * 35)
        ml_short = min(35.0, (1 - p_long) * 35)
        long_score += ml_long; short_score += ml_short
        out["ml_weight_applied"] = True
    else:
        out["ml_weight_applied"] = False
    side = "LONG" if long_score >= short_score else "SHORT"
    conf = max(long_score, short_score)
    # Funding guardrail -15pp
    if side == "LONG" and funding > 0.0005:
        conf -= 15; out["funding_guardrail"] = "-15pp LONG vs funding >+0.05%"
    elif side == "SHORT" and funding < -0.0005:
        conf -= 15; out["funding_guardrail"] = "-15pp SHORT vs funding <-0.05%"
    else:
        out["funding_guardrail"] = None
    # If no ML, cap at 65 so nothing passes 68% on rules alone
    if not out["ml_weight_applied"]:
        conf = min(conf, 65.0)
    # A setup with no monthly anchor in 1000h is not anchored to monthly S/R,
    # so it cannot be actionable however high the ML/rules score is. Same
    # cap now applies to a STALE anchor (N > 168h) — the anchor-freshness
    # block, 2026-11-24. A carried position is re-judged the same way: if
    # its anchor has aged past 168h, the fresh read caps at 67.9% and it
    # fails its tier bar (HOLD_WEAK morning / CLOSE_WEAK evening).
    out["no_anchor"] = out["anchor_level"] is None
    out["anchor_stale_block"] = bool(out["anchor_level"] is not None and n > 168)
    conf = anchor_cap(conf, n, out["anchor_level"] is not None)
    out["side"] = side; out["confidence"] = round(conf, 1)
    # Directional expected move: median 24h move in the trade direction
    # over the last 30 days. Fresher than the 90-day absolute median, and
    # it does not credit a SHORT with up days or a LONG with down days.
    if side == "SHORT":
        dir_moves = sorted(-r for r in signed30 if r < 0)
    else:
        dir_moves = sorted(r for r in signed30 if r > 0)
    dir_move = dir_moves[len(dir_moves)//2] if len(dir_moves) >= 50 else out["median_24h_move_pct"]
    out["expected_24h_move_pct"] = round(dir_move, 2)
    out["expected_24h_move_30d_dir_pct"] = round(dir_move, 2)
    # Net of costs: taker fee 0.075% per side (0.15% round trip) + spread.
    # On a 1% move this eats ~15-20% of the move; on a small account that
    # is not rounding error.
    fee_pct = 0.15
    spread = out.get("spread_pct") or 0
    # v7 funding-aware net move: a perp charges funding every 8h, so a
    # 24h hold pays 3 settlements. Funding rate f (percent per
    # settlement): a LONG pays 3f, a SHORT pays -3f (shorts receive when
    # f > 0, pay when f < 0). Holding 3 days is 9 settlements — at
    # -0.05% on a short that is 0.45% gone against a 1.5-4% expected
    # move, so the R:R must carry it. The net move, the ratio and the
    # EV all use this funding-aware figure.
    fund = out.get("funding_pct") or 0
    funding_cost_24h_pct = 3 * fund * (1 if side == "LONG" else -1)
    out["funding_cost_24h_pct"] = round(funding_cost_24h_pct, 4)
    net_move = max(0.0, dir_move - fee_pct - spread - funding_cost_24h_pct)
    out["expected_net_move_pct"] = round(net_move, 2)
    exp_move = dir_move
    direction = 1 if side == "LONG" else -1
    out["p24h"] = price * (1 + direction * exp_move / 100)
    # Risk math -- manipulation-aware stop-loss (added 2026-11-21 on John's
    # point: a stop must survive market-maker wicks, not just average noise).
    # SL is 1.5x ATR(14h) as before, but never smaller than the 90th
    # percentile adverse 1h wick of the last 72h plus half an ATR: the SL
    # must survive 9 of 10 recent hourly spikes. The MAX wick is NOT used:
    # SNDK's max 72h wick is 700% (a split/data outlier), which would make
    # any SL absurd. p90 is robust to that. A plain 1.5x ATR is inside the
    # worst recent wick for every setup we checked (BTC max wick 4.18% vs
    # SL 2.66%), which is exactly how a 90%-sure trade still gets stopped out.
    atr_pct = out["atr_pct"]
    if direction == -1:  # SHORT: adverse wick is (high - close)/close
        adv_wicks = sorted((f(x["h"]) - f(x["c"])) / f(x["c"]) * 100
                           for x in h1[-72:] if f(x["c"]))
    else:  # LONG: adverse wick is (close - low)/close
        adv_wicks = sorted((f(x["c"]) - f(x["l"])) / f(x["c"]) * 100
                           for x in h1[-72:] if f(x["c"]))
    p90_wick = adv_wicks[min(len(adv_wicks) - 1, int(0.90 * len(adv_wicks)))] if adv_wicks else 0
    max_wick = adv_wicks[-1] if adv_wicks else 0
    out["p90_wick_72h_pct"] = round(p90_wick, 2)
    out["max_wick_72h_pct"] = round(max_wick, 2)
    sl_dist_pct = max(1.5 * atr_pct, p90_wick + 0.5 * atr_pct, 0.5)
    # v10 adaptive vol-scaled stop (2026-11-26, John's go — improvement #1
    # from the 30-test batch): the stop scales with the vol regime, from
    # the coin's own last-24h |1h| moves vs its 30d median and the
    # market-wide (BTC/ETH/BNB) ratio passed in from main(). Floor 1.0x so
    # a quiet regime never narrows the v3 stop; cap 2.5x. Applied BEFORE
    # the round-number nudge and the v9 OB logic, so both work from the
    # scaled stop; TPs, leverage, ratio and EV all derive from it.
    _sl_v3 = sl_dist_pct
    _own_ratio = vol_ratio(closes)
    _vfactor = vol_factor(_own_ratio, market_ratio)
    sl_dist_pct = _sl_v3 * _vfactor
    out["sl_dist_pct_v3"] = round(_sl_v3, 2)
    out["vol_ratio_own"] = round(_own_ratio, 2)
    out["vol_ratio_mkt"] = round(market_ratio, 2) if market_ratio is not None else None
    out["vol_factor"] = round(_vfactor, 2)
    sl = price * (1 - direction * sl_dist_pct / 100)
    # Round-number nudge: stops cluster at round numbers, and hunts sweep
    # them. If the next round number beyond the SL sits within 0.5% of it,
    # push the SL beyond that number by 0.25%.
    step = 1 if price < 100 else (25 if price < 1000 else 500)
    import math as _math
    if direction == -1:
        nxt = _math.ceil(sl / step) * step
        if 0 <= (nxt - sl) / sl * 100 <= 0.5:
            sl = nxt * 1.0025
            out["sl_round_nudge"] = True
        else:
            out["sl_round_nudge"] = False
    else:
        nxt = _math.floor(sl / step) * step
        if 0 <= (sl - nxt) / sl * 100 <= 0.5:
            sl = nxt * 0.9975
            out["sl_round_nudge"] = True
        else:
            out["sl_round_nudge"] = False
    sl_dist_pct = abs(sl / price - 1) * 100
    # v9 order-block-aware stop + lateness gauge (2026-11-25). The wick
    # stop is set from 72h of mostly-downward wicks, so it underestimates
    # the bounce right after a crash leg: the 21:00 Nov 25 fresh HYPE SL
    # $58.15 was clipped by a $58.18 bounce high, XRP $0.909 by $0.9136,
    # while the carried stops (inside the $59.17-$60.71 HYPE block)
    # survived. If an unmitigated block sits above (SHORT) / below (LONG),
    # the stop goes beyond it — but only if the wider stop still affords
    # the tier's ratio; otherwise the wick stop stands and ob_gap_flag
    # marks the unprotected stop. Separately, a far-away block means the
    # trade is LATE: ob_distance_x_exp > 4.0 hard-blocks the fresh setup
    # (carried positions and the recheck are untouched by that gate).
    # Everything downstream (TPs, leverage, ratio, EV, FVG warnings,
    # hunt risk) derives from the FINAL sl below.
    out["wick_sl"] = sl
    ob_cand, ob_zone = ob_stop_for(side, price, sl, h4, out["atr"])
    sl, ob_used, ob_gap = apply_ob_stop(side, price, sl, ob_cand, ob_zone,
                                        net_move, TIERS[tier]["ratio"])
    sl_dist_pct = abs(sl / price - 1) * 100
    out["ob_zone"] = list(ob_zone) if ob_zone else None
    out["ob_sl"] = ob_cand
    out["ob_stop_used"] = ob_used
    out["ob_gap_flag"] = ob_gap
    ob_dist, ob_x, late, late_reason = ob_lateness(side, price, ob_zone, net_move)
    out["ob_distance_pct"] = ob_dist
    out["ob_distance_x_exp"] = ob_x
    out["late_block"] = late
    out["late_block_reason"] = late_reason
    # Hunt risk: the single worst hourly spike of the last 72h would still
    # stop this trade out. Reported as a warning, not a filter: surviving
    # the max wick would need a 5-7% SL and kill every setup's ratio.
    out["hunt_risk"] = bool(max_wick > sl_dist_pct)
    out["sl_dist_pct"] = round(sl_dist_pct, 2)
    tp1 = price * (1 + direction * 1.5 * sl_dist_pct / 100)
    tp2 = price * (1 + direction * 2.5 * sl_dist_pct / 100)
    lev = min(out["leverage_max"], 20, math.floor(15 / sl_dist_pct)) if sl_dist_pct > 0 else 1
    # TP3 must sit beyond TP2. If the median 24h move is smaller than 2.5R,
    # the raw P_24h would exit before TP1, so TP3 uses the further of the two
    # and says so instead of presenting an incoherent ladder. v8 trial: the
    # prior daily swing high/low replaces TP3 when one sits beyond TP2.
    swing = prior_daily_swing(daily, direction, tp2)
    tp3, tp3_source = tp3_level(price, direction, exp_move, sl_dist_pct, swing)
    tp3_move = abs(tp3 / price - 1) * 100 if price else 0
    out.update({"sl": sl, "sl_dist_pct": round(sl_dist_pct, 2), "tp1": tp1, "tp2": tp2,
                "tp3": tp3, "tp3_move_pct": round(tp3_move, 2),
                "tp3_is_p24h": tp3_source == "p24h", "tp3_source": tp3_source,
                "tp3_swing_level": swing, "leverage": max(1, lev)})
    # v7 time stop: the thesis is 24h. No position lives forever — every
    # setup prints its close-by time, and the recheck closes it at market
    # when the window ends (or extends it once, see recheck_verdict).
    _now = datetime.now(timezone.utc)
    out["entered_utc"] = _now.isoformat()
    out["time_stop_utc"] = (_now + timedelta(hours=24)).isoformat()
    # v4 FVG warnings (display only, never change the gate):
    # - sl_inside_supply: the stop sits INSIDE the nearest bearish FVG
    #   above (SHORT) — a normal retracement into the gap sweeps the stop
    #   while the thesis is still alive.
    # - bounce_risk: price sits within 0.5% of a bullish 1h FVG below
    #   (SHORT) — shorting right on top of demand.
    # - tp_demand_warning: TP1 sits beyond the nearest bullish FVG below
    #   (SHORT) — the target is behind a demand wall price must break.
    # LONG mirrors all three (bull/bear swapped). The FVG stop is NOT
    # forced: on 4h the nearest supply top can be 6-10% away, which would
    # kill every ratio, so the wick-based stop stays and the FVG only warns.
    def _inside(x, gap):
        return gap is not None and gap[0] <= x <= gap[1]
    if direction == -1:
        out["sl_inside_supply"] = bool(
            _inside(sl, out["fvg4h_bear_above"]) or _inside(sl, out["fvg1h_bear_above"]))
        bull_below = out["fvg1h_bull_below"]
        out["bounce_risk"] = bool(bull_below and 0 <= (price - bull_below[1]) / price * 100 <= 0.5)
        out["tp_demand_warning"] = bool(bull_below and tp1 < bull_below[0])
    else:
        out["sl_inside_supply"] = bool(
            _inside(sl, out["fvg4h_bull_below"]) or _inside(sl, out["fvg1h_bull_below"]))
        bear_above = out["fvg1h_bear_above"]
        out["bounce_risk"] = bool(bear_above and 0 <= (bear_above[0] - price) / price * 100 <= 0.5)
        out["tp_demand_warning"] = bool(bear_above and tp1 > bear_above[1])
    # v5 turning-point filter (hard block). See reversal_signals(): the
    # block needs a 4h structure break AND one more signal. Without the
    # break, a score >= 2 is a warning only — stretched conditions fire
    # constantly in a crash and must not kill a trend trade.
    cur_fund = out["funding_pct"] / 100 if out.get("funding_pct") is not None else None
    rev = reversal_signals(h4, out.get("funding_hist") or [], cur_fund, direction)
    out["reversal_signals"] = rev["signals"]
    out["reversal_score"] = rev["score"]
    out["reversal_block"] = rev["block"]
    out["reversal_warning"] = rev["warning"]
    # Tiered actionable rule: expected move must cover the stop (ratio),
    # with stricter confidence, move and ratio in deeper tiers, plus the
    # volume and spread floors for Tiers 2 and 3.
    rule = TIERS[tier]
    # Old absolute ratio kept for comparison; the actionable ratio is the
    # directional net-of-costs one.
    out["exp_sl_ratio_abs"] = round(out["median_24h_move_pct"] / sl_dist_pct, 2) if sl_dist_pct else 0
    out["exp_sl_ratio"] = round(net_move / sl_dist_pct, 2) if sl_dist_pct else 0
    # Expectancy with the walk-forward accuracy as the win-rate proxy:
    # EV = p_win * TP1 - (1 - p_win) * SL. Breakeven accuracy for a 1.5R
    # first target is 40%. Only computed when ML weight was applied.
    tp1_dist = 1.5 * sl_dist_pct
    if out["ml_weight_applied"] and acc is not None:
        # Funding is paid in both outcomes (win or lose), so it comes off
        # the expectancy too.
        out["expectancy_pct"] = round(acc * tp1_dist - (1 - acc) * sl_dist_pct - out.get("funding_cost_24h_pct", 0), 2)
    else:
        out["expectancy_pct"] = None
    # Crowd / depth warning (display only — never changes confidence or
    # the actionable gate). Retail positioning is faded: retail leaning
    # against our side supports the trade. Top-trader positioning is
    # followed, not faded: top traders leaning against our side warn,
    # because they are the smart money. Depth within 1% supports the
    # trade when the opposing side stacks (asks for a SHORT, bids for a
    # LONG) and warns when our own side stacks. Score +1 per supporting
    # signal, -1 per warning; >=+2 confirms, <=-2 against, mixed when
    # supporting and warning signals disagree. Liquidation imbalance is
    # NOT used: Gate returns 0.0 for long/short_liq_usd on 23 of 25
    # contracts in the v3 run, so it carries no signal.
    _crowd_score = 0; _crowd_parts = []
    _lsr = out.get("lsr_account"); _top = out.get("top_lsr_account")
    _dbar = out.get("depth_bid_ask_ratio")
    if _lsr is not None:
        if direction == -1:
            if _lsr > 1.5: _crowd_score += 1; _crowd_parts.append("retail long (fade, supports)")
            elif _lsr < 0.67: _crowd_score -= 1; _crowd_parts.append("retail short (crowded, warns)")
        else:
            if _lsr < 0.67: _crowd_score += 1; _crowd_parts.append("retail short (fade, supports)")
            elif _lsr > 1.5: _crowd_score -= 1; _crowd_parts.append("retail long (crowded, warns)")
    if _top is not None:
        if direction == -1:
            if _top < 0.77: _crowd_score += 1; _crowd_parts.append("top short (with us, supports)")
            elif _top > 1.3: _crowd_score -= 1; _crowd_parts.append("top long (smart money against, warns)")
        else:
            if _top > 1.3: _crowd_score += 1; _crowd_parts.append("top long (with us, supports)")
            elif _top < 0.77: _crowd_score -= 1; _crowd_parts.append("top short (smart money against, warns)")
    if _dbar is not None:
        if direction == -1:
            if _dbar < 0.8: _crowd_score += 1; _crowd_parts.append("asks stack (supports)")
            elif _dbar > 1.2: _crowd_score -= 1; _crowd_parts.append("bids stack (warns)")
        else:
            if _dbar > 1.2: _crowd_score += 1; _crowd_parts.append("bids stack (supports)")
            elif _dbar < 0.8: _crowd_score -= 1; _crowd_parts.append("asks stack (warns)")
    _has_support = any("supports" in p for p in _crowd_parts)
    _has_warn = any("warns" in p for p in _crowd_parts)
    if _crowd_score >= 2: _crowd_flag = "crowd_confirms"
    elif _crowd_score <= -2: _crowd_flag = "crowd_against"
    elif _has_support and _has_warn: _crowd_flag = "crowd_mixed"
    elif _crowd_parts: _crowd_flag = "crowd_mixed"
    else: _crowd_flag = "crowd_neutral"
    out["crowd_score"] = _crowd_score
    out["crowd_flag"] = _crowd_flag
    out["crowd_note"] = "; ".join(_crowd_parts) if _crowd_parts else "no crowd/depth signal"
    out["tier_rule"] = rule
    vol_ok = vol7d >= rule["vol7d_min"]
    spread_ok = rule["spread_max"] is None or (
        out["spread_pct"] is not None and out["spread_pct"] <= rule["spread_max"])
    ev_ok = out["expectancy_pct"] is None or out["expectancy_pct"] > 0
    # v11: monthly bias is a WARNING only, not a gate. Big-move batch
    # (2026-11-26): monthly bias -> 24h direction 50.5% vs 51.2% base
    # (n=685) — no signal, so blocking on it blocked on noise. The bias
    # still prints in every result; a setup fighting it is flagged, not
    # rejected. NEUTRAL (no anchor) never flags.
    out["monthly_bias_warning"] = not (
        out["monthly_bias"] == "NEUTRAL" or side == out["monthly_bias"])
    out["actionable"] = bool(
        conf >= rule["conf"] and exp_move >= rule["exp"]
        and out["exp_sl_ratio"] >= rule["ratio"]
        and vol_ok and spread_ok and ev_ok and not out["no_anchor"]
        and not out["reversal_block"] and not out["late_block"])
    out.pop("_signed30", None)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--crypto-only", action="store_true", help="exclude stock/commodity perps like SOXL/XAU/NVDA")
    ap.add_argument("--cascade", action="store_true",
                    help="Tiered cascade: Tier 1 ranks 1-25, then Tier 2 ranks 26-50 only if Tier 1 gives 0 actionable, then Tier 3 ranks 51-100 only if Tier 2 also gives 0, then Tier 4 ranks 101-200 only if Tier 3 also gives 0. Tiers 1-3 use stricter rules as they deepen; Tier 4 uses the flat Tier 2 bar with a $10M volume floor.")
    ap.add_argument("--out", default="")
    ap.add_argument("--resume", action="store_true",
                    help="Resume from an --out file left by a cut-off run: contracts already scanned in it are skipped instead of re-scanned. Use with the same --out path as the interrupted run.")
    ap.add_argument("--prev", default="",
                    help="Previous scan JSON to recheck (v6). Default: auto-discover the newest scan-*.json in the --out directory. Empty + no --out = no recheck.")
    ap.add_argument("--no-recheck", action="store_true", help="Skip the v6 recheck of the previous scan's setups.")
    ap.add_argument("--session", choices=["morning", "evening", "auto"], default="auto",
                    help="Recheck session: morning = report-only (only hard invalidation closes a position), evening = decision (a weak setup closes before the night session). auto: evening only when WIB hour >= 20 (the 21:00 scan), else morning.")
    args = ap.parse_args()
    t0 = time.time()
    tickers = fetch("/tickers")
    # Rank by 24h, then true 7d for top 50
    ranked24 = sorted(tickers, key=lambda x: f(x.get("volume_24h_settle") or 0), reverse=True)
    if args.crypto_only:
        # crude filter: drop known non-crypto tickers by contract name
        non_crypto = {"SOXL", "SOXS", "XAU", "XAG", "QQQ", "SPCX", "NVDA", "SNDK", "MU", "SKHY", "SKHYNIX", "OPENAI", "ANT"}
        ranked24 = [t for t in ranked24 if t["contract"].split("_")[0] not in non_crypto]
    cand = ranked24[:50]
    print(f"Step 1: {len(tickers)} tickers, computing true 7d volume for top 50 by 24h...", flush=True)
    for t in cand:
        try:
            d7 = candles(t["contract"], "1d", 7)
            t["_vol7d"] = sum(f(x["sum"]) for x in d7)
        except Exception as e:
            t["_vol7d"] = f(t.get("volume_24h_settle") or 0) * 7
            t["_vol7d_fallback"] = str(e)
    contracts = fetch("/contracts")
    lev_map = {c["name"]: c.get("leverage_max") for c in contracts}
    tick_map = {t["contract"]: t for t in tickers}

    # v10 market-wide vol regime (2026-11-26): BTC/ETH/BNB 1h closes,
    # fetched once per run — vol spills market-wide at near-full strength
    # (combo test 6: 65-68% cross-coin vs 68-72% own-coin), so the regime
    # is measured on the majors, not per coin. Each major is fetched
    # independently; on any failure that major is skipped, and if all
    # fail market_ratio stays None (each contract then uses its own
    # ratio only). Never fails the scan.
    market_ratio = None
    try:
        _majors = []
        for _m in ("BTC_USDT", "ETH_USDT", "BNB_USDT"):
            try:
                _mc = sorted(candles(_m, "1h", 1000), key=lambda x: int(x["t"]))
                _majors.append((_m, vol_ratio([f(x["c"]) for x in _mc])))
            except Exception as _e:
                print(f"  Market vol: {_m} fetch failed ({_e}), skipped.", flush=True)
        if _majors:
            market_ratio = sum(r for _, r in _majors) / len(_majors)
            print(f"Market vol regime: " + " ".join(f"{m} {r:.2f}x" for m, r in _majors) +
                  f" -> mean {market_ratio:.2f}x", flush=True)
    except Exception as e:
        print(f"Market vol fetch failed ({e}) — vol factor uses each coin's own ratio only.", flush=True)
        market_ratio = None

    # Checkpoint / resume: the first cascade run was killed mid-scan by a
    # service restart and lost everything, because results were only saved
    # at the end. Now every finished contract is checkpointed to --out
    # immediately (atomic write via temp file + rename), and --resume
    # skips contracts already in that file instead of starting over.
    results = []
    done = set()
    recheck_results = []
    scan_started_utc = datetime.now(timezone.utc).isoformat()

    def save_checkpoint(partial=True):
        if not args.out:
            return
        payload = {"scan_utc": scan_started_utc, "results": results,
                   "recheck": recheck_results, "partial": partial}
        tmp = args.out + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(payload, fh, indent=2, default=str)
        os.replace(tmp, args.out)

    if args.resume and args.out and os.path.exists(args.out):
        try:
            with open(args.out) as fh:
                prev = json.load(fh)
            results = prev.get("results", [])
            scan_started_utc = prev.get("scan_utc", scan_started_utc)
            done = {(r["contract"], r["tier"]) for r in results}
            # Keep the earlier run's recheck verdicts: a --no-recheck resume
            # (evening Tiers 2-4) must not wipe the Tier 1 run's decisions.
            recheck_results = prev.get("recheck", [])
            print(f"Resuming: {len(results)} contracts already scanned in {args.out}, skipping them. "
                  f"Kept {len(recheck_results)} recheck verdicts.", flush=True)
        except Exception as e:
            print(f"Resume file unreadable ({e}), starting fresh.", flush=True)
            results, done = [], set()

    def scan_list(candidates, tier):
        rule = TIERS[tier]
        print(f"\nTier {tier}: scanning {len(candidates)} contracts "
              f"(conf>={rule['conf']}%, exp>={rule['exp']}%, ratio>={rule['ratio']}, "
              f"7d vol>={rule['vol7d_min']/1e6:.0f}M, spread<={rule['spread_max']}%)", flush=True)
        out_list = []
        for t in candidates:
            c = t["contract"]
            if (c, tier) in done:
                print(f"  [T{tier}] {c}: skipped (already in checkpoint)", flush=True)
                continue
            try:
                r = scan_contract(c, tick_map[c], lev_map.get(c, 20),
                                  tier=tier, vol7d=t["_vol7d"], market_ratio=market_ratio)
                out_list.append(r)
                results.append(r)
                done.add((c, tier))
                save_checkpoint()
                print(f"  [T{tier}] {c}: N={r['N']}h {r['anchor_kind']} "
                      f"${r['anchor_level'] if r['anchor_level'] else 0:,.2f} "
                      f"price ${r['price']:,.4f} VWAPdist {r['vwap_dist_pct']:+.2f}% RSI {r['rsi14']:.0f} "
                      f"fund {r['funding_pct']:+.4f}% OI24h {r['oi_change_24h_pct']:+.2f}% "
                      f"spread {r['spread_pct'] if r['spread_pct'] is not None else float('nan'):.4f}% "
                      f"ML {r['ml_model']} acc={r['ml_accuracy']} base={r['ml_baseline']} "
                      f"beats_base={r['ml_beats_baseline']} -> {r['side']} {r['confidence']}% "
                      f"expDir {r['expected_24h_move_pct']}% net {r['expected_net_move_pct']}% "
                      f"ratio {r['exp_sl_ratio']} (abs {r['exp_sl_ratio_abs']}) EV {r['expectancy_pct']}% "
                      f"LSR {r['lsr_account']} topLSR {r['top_lsr_account']} "
                      f"depth1% ${r['depth_total_1pct_usd'] if r['depth_total_1pct_usd'] is not None else 0:,.0f} "
                      f"crowd {r['crowd_flag']} ({r['crowd_score']:+d}) "
                      f"SL {r['sl_dist_pct']}% volF {r.get('vol_factor', 1.0)}x p90wick {r['p90_wick_72h_pct']}% maxwick {r['max_wick_72h_pct']}% "
                      f"hunt={'YES' if r['hunt_risk'] else 'no'} "
                      f"bias {r['monthly_bias']} "
                      f"slInSupply={'YES' if r['sl_inside_supply'] else 'no'} "
                      f"bounce={'YES' if r['bounce_risk'] else 'no'} "
                      f"tpWall={'YES' if r['tp_demand_warning'] else 'no'} "
                      f"rev={r['reversal_score']}"
                      f"{' BLOCK' if r['reversal_block'] else (' warn' if r['reversal_warning'] else '')} "
                      f"actionable={r['actionable']}", flush=True)
            except Exception as e:
                print(f"  [T{tier}] {c}: FAILED {e}", flush=True)
        return out_list

    def run_recheck():
        """v7: re-evaluate the previous run's OPEN POSITIONS against this
        run. --prev overrides; otherwise auto-discover the newest scan-*.json
        in the --out directory. Open positions = carried positions from the
        previous scan's recheck list (verdict HOLD, HOLD_WEAK or EXTEND_24H)
        plus fresh actionable setups from the previous scan's results;
        carried takes precedence per contract. A position's contract not
        scanned this run is read directly (diagnostic only, NOT added to
        this run's results). SL/TP1/TP2/TP3 touches are checked from 1h
        candles since checked_from_utc — for an extended position that is
        the extension time, NOT entry, because the breakeven stop sits at
        the entry price and every candle since entry touches it.
        On EXTEND_24H the record is rewritten with the new levels (stop
        at breakeven, targets re-derived from the current price, new
        close-by +24h, extensions 1) so the next recheck carries them."""
        prev_path = args.prev
        if not prev_path and args.out:
            out_dir = os.path.dirname(os.path.abspath(args.out))
            try:
                cands = [os.path.join(out_dir, f) for f in os.listdir(out_dir)
                         if f.startswith("scan-") and f.endswith(".json")]
            except Exception:
                cands = []
            cands = [p for p in cands if os.path.abspath(p) != os.path.abspath(args.out)]
            cands.sort(key=os.path.getmtime, reverse=True)
            # v7.1 lookback: the newest file may carry no open positions
            # (e.g. it predates the recheck, or had 0 actionable). Walk
            # back over the newest few files. A file WITH a recheck key
            # already adjudicated its positions, so it is authoritative
            # — use it and stop, never walk past it (that would
            # resurrect positions it already closed). A file WITHOUT a
            # recheck key predates the feature: skip it unless it has
            # fresh actionable setups to carry.
            prev_path = ""
            for p in cands[:5]:
                try:
                    with open(p) as fh:
                        _d = json.load(fh)
                except Exception:
                    continue
                if "recheck" in _d:
                    prev_path = p
                    break
                if [r for r in _d.get("results", []) if r.get("actionable")]:
                    prev_path = p
                    break
            if not prev_path and cands:
                prev_path = cands[0]
        if not prev_path or not os.path.exists(prev_path):
            print("\nRecheck: no previous scan file found — nothing to recheck.", flush=True)
            return []
        try:
            with open(prev_path) as fh:
                prev_data = json.load(fh)
        except Exception as e:
            print(f"\nRecheck: previous file unreadable ({e}).", flush=True)
            return []
        try:
            prev_utc = datetime.fromisoformat(prev_data.get("scan_utc", ""))
        except Exception:
            prev_utc = None
        now_utc = datetime.now(timezone.utc)

        def _norm(rec, is_carried):
            # One open-position record, from either a carried recheck entry
            # or a fresh actionable setup. Old-schema entries (v6, no
            # time_stop / tp2 / tp3 / extensions) fall back sensibly.
            entered = rec.get("entered_utc")
            if not entered and is_carried and rec.get("hours_old") is not None and prev_utc is not None:
                # v6 entries have no entered_utc; reconstruct it from the
                # hours_old they were stored with (within ~1h, the scan
                # duration). Without this they would get a fresh 24h.
                entered = (prev_utc - timedelta(hours=float(rec["hours_old"]))).isoformat()
            if not entered:
                entered = prev_data.get("scan_utc") or now_utc.isoformat()
            try:
                entered_dt = datetime.fromisoformat(entered)
            except Exception:
                entered_dt = now_utc
            stop = rec.get("time_stop_utc") or (entered_dt + timedelta(hours=24)).isoformat()
            return {"contract": rec["contract"], "side": rec["side"],
                    "entry": rec.get("entry") if is_carried else rec.get("price"),
                    "sl": rec["sl"], "tp1": rec["tp1"],
                    "tp2": rec.get("tp2") or rec["tp1"], "tp3": rec.get("tp3") or rec["tp1"],
                    "tier": rec.get("tier", 1), "entered_utc": entered,
                    "time_stop_utc": stop, "extensions": rec.get("extensions", 0),
                    "prev_confidence": rec.get("prev_confidence") if is_carried else rec.get("confidence"),
                    "checked_from_utc": rec.get("checked_from_utc") or entered}
        positions = []
        seen = set()
        for rec in prev_data.get("recheck", []) or []:
            if rec.get("verdict") in ("HOLD", "HOLD_WEAK", "EXTEND_24H"):
                positions.append(_norm(rec, True))
                seen.add(rec["contract"])
        for r in prev_data.get("results", []) or []:
            if r.get("actionable") and r["contract"] not in seen:
                positions.append(_norm(r, False))
                seen.add(r["contract"])
        if not positions:
            print(f"\nRecheck: previous scan {os.path.basename(prev_path)} has no open positions — nothing to recheck.", flush=True)
            return []
        if args.session in ("morning", "evening"):
            session = args.session
        else:
            # auto: only the 21:00 scan decides on weakness — it sits 1h
            # before the 22:00 volume peak. The 04:15 and 13:15 scans are
            # warn-only; the evening scan re-judges with fresher data.
            wib_hour = (now_utc.hour + 7) % 24
            session = "evening" if wib_hour >= 20 else "morning"
        print(f"\nRecheck ({session} session, {len(positions)} open position(s) from "
              f"{os.path.basename(prev_path)}):", flush=True)
        cur_by_contract = {r["contract"]: r for r in results}
        out = []
        for pos in positions:
            c = pos["contract"]
            cur = cur_by_contract.get(c)
            if cur is None:
                try:
                    d7 = candles(c, "1d", 7)
                    v7 = sum(f(x["sum"]) for x in d7)
                except Exception:
                    v7 = 0
                try:
                    cur = scan_contract(c, tick_map[c], lev_map.get(c, 20),
                                        tier=pos.get("tier", 1), vol7d=v7, market_ratio=market_ratio)
                except Exception as e:
                    cur = None
                    print(f"  {c}: recheck read failed ({e})", flush=True)
            touches = {"sl_hit": False, "tp1_hit": False, "tp2_hit": False, "tp3_hit": False}
            try:
                try:
                    chk_dt = datetime.fromisoformat(pos["checked_from_utc"])
                except Exception:
                    chk_dt = now_utc
                hrs = max(0.0, (now_utc - chk_dt).total_seconds() / 3600)
                lim = max(3, min(48, int(hrs) + 2))
                h1 = sorted(candles(c, "1h", lim), key=lambda x: int(x["t"]))
                if pos["side"] == "SHORT":
                    touches["sl_hit"] = any(f(x["h"]) >= pos["sl"] for x in h1)
                    touches["tp1_hit"] = any(f(x["l"]) <= pos["tp1"] for x in h1)
                    touches["tp2_hit"] = any(f(x["l"]) <= pos["tp2"] for x in h1)
                    touches["tp3_hit"] = any(f(x["l"]) <= pos["tp3"] for x in h1)
                else:
                    touches["sl_hit"] = any(f(x["l"]) <= pos["sl"] for x in h1)
                    touches["tp1_hit"] = any(f(x["h"]) >= pos["tp1"] for x in h1)
                    touches["tp2_hit"] = any(f(x["h"]) >= pos["tp2"] for x in h1)
                    touches["tp3_hit"] = any(f(x["h"]) >= pos["tp3"] for x in h1)
            except Exception as e:
                print(f"  {c}: touch check failed ({e})", flush=True)
            verdict, reason = recheck_verdict(pos, cur, session, now_utc, touches)
            rec = {"contract": c, "side": pos["side"], "entry": pos["entry"],
                   "sl": pos["sl"], "tp1": pos["tp1"], "tp2": pos["tp2"], "tp3": pos["tp3"],
                   "tier": pos.get("tier", 1), "entered_utc": pos["entered_utc"],
                   "time_stop_utc": pos["time_stop_utc"], "extensions": pos.get("extensions", 0),
                   "checked_from_utc": pos["checked_from_utc"],
                   "prev_confidence": pos["prev_confidence"],
                   "hours_old": round((now_utc - datetime.fromisoformat(pos["entered_utc"])).total_seconds() / 3600, 1) if pos.get("entered_utc") else None,
                   "session": session,
                   "sl_hit": touches["sl_hit"], "tp1_hit": touches["tp1_hit"],
                   "tp2_hit": touches["tp2_hit"], "tp3_hit": touches["tp3_hit"],
                   "cur_confidence": cur["confidence"] if cur else None,
                   "cur_side": cur["side"] if cur else None,
                   "cur_price": cur["price"] if cur else None,
                   "verdict": verdict, "reason": reason}
            if verdict == "EXTEND_24H" and cur is not None:
                # Rewrite the record with the extension's new levels so
                # the next recheck carries them: stop at breakeven (the
                # extension risks no capital, only the open profit), R is
                # the open profit, targets re-derive from the current price.
                direction = 1 if pos["side"] == "LONG" else -1
                r_new = abs(cur["price"] - pos["entry"])
                rec["sl"] = pos["entry"]
                rec["tp1"] = cur["price"] + direction * 1.5 * r_new
                rec["tp2"] = cur["price"] + direction * 2.5 * r_new
                # v8 trial: TP3 re-derives through the same helper as fresh
                # setups, so the swing-high override applies here too. This
                # also fixes a latent units bug in the old line: it took
                # max(expected_24h_move_pct, 2.5 * r_new), mixing a percent
                # with a price distance — on a cheap coin that inflated TP3
                # wildly (e.g. UNI $5 + 2.51 = $7.51 instead of $5.38).
                # Never fired in production (no position ever extended), so
                # no past verdict changes.
                r_new_pct = r_new / cur["price"] * 100 if cur["price"] else 0
                rec["tp3"], rec["tp3_source"] = tp3_level(
                    cur["price"], direction, cur["expected_24h_move_pct"],
                    r_new_pct, cur.get("tp3_swing_level"))
                rec["time_stop_utc"] = (now_utc + timedelta(hours=24)).isoformat()
                rec["extensions"] = 1
                rec["checked_from_utc"] = now_utc.isoformat()
                reason += (f" | new SL ${rec['sl']:,.2f} (breakeven) TP1 ${rec['tp1']:,.2f} "
                           f"TP2 ${rec['tp2']:,.2f} TP3 ${rec['tp3']:,.2f}")
                rec["reason"] = reason
            out.append(rec)
            print(f"  {c} {pos['side']} entry ${pos['entry']:,.2f} (was {pos['prev_confidence']:.0f}%) -> "
                  f"{verdict}: {reason}", flush=True)
        return out

    ranked7d = sorted(cand, key=lambda x: x["_vol7d"], reverse=True)
    if args.cascade:
        print(f"Cascade scan {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", flush=True)
        tier1 = ranked7d[:25]
        for i, t in enumerate(tier1, 1):
            print(f"  T1 {i:2d}. {t['contract']:15s} 7d ${t['_vol7d']/1e9:.2f}B", flush=True)
        scan_list(tier1, 1)
        actionable = [r for r in results if r["actionable"]]
        if not actionable:
            tier2 = ranked7d[25:50]
            print("\nTier 1 gave 0 actionable, moving to Tier 2 (ranks 26-50).", flush=True)
            scan_list(tier2, 2)
            actionable = [r for r in results if r["actionable"]]
        if not actionable:
            print("\nTier 2 gave 0 actionable, moving to Tier 3 (ranks 51-100). "
                  "Computing true 7d volume for ranks 51-100 by 24h...", flush=True)
            cand2 = ranked24[50:100]
            for t in cand2:
                try:
                    d7 = candles(t["contract"], "1d", 7)
                    t["_vol7d"] = sum(f(x["sum"]) for x in d7)
                except Exception:
                    t["_vol7d"] = f(t.get("volume_24h_settle") or 0) * 7
            all100 = sorted(cand + cand2, key=lambda x: x["_vol7d"], reverse=True)
            # Ranks 51-100 by 7d among the top 100 by 24h. A few of these may
            # have been scanned in Tier 2 (they dropped down once the full 100
            # were ranked); that re-scan is intentional, not a bug: Tier 3's
            # volume floor is lower ($20M vs $50M), so a strong-signal
            # contract that failed Tier 2 only on volume can still pass
            # Tier 3, where the signal bar is higher instead.
            tier3 = all100[50:100]
            scan_list(tier3, 3)
            actionable = [r for r in results if r["actionable"]]
        if not actionable:
            print("\nTier 3 gave 0 actionable, moving to Tier 4 (ranks 101-200). "
                  "Computing true 7d volume for ranks 101-200 by 24h...", flush=True)
            cand3 = ranked24[100:200]
            for t in cand3:
                try:
                    d7 = candles(t["contract"], "1d", 7)
                    t["_vol7d"] = sum(f(x["sum"]) for x in d7)
                except Exception:
                    t["_vol7d"] = f(t.get("volume_24h_settle") or 0) * 7
            all200 = sorted(cand + cand2 + cand3, key=lambda x: x["_vol7d"], reverse=True)
            # Ranks 101-200 by 7d among the top 200 by 24h. Same re-scan
            # note as Tier 3: a few may have been scanned in Tier 3 (they
            # dropped down once the full 200 were ranked); that re-scan is
            # intentional, not a bug — Tier 4's bar is the flat Tier 2 bar
            # (conf 75% / exp 3.0% / ratio 1.25) with a lower $10M floor,
            # so a strong-signal contract that failed Tier 3 only on the
            # 5.0% expected-move bar can still pass here.
            tier4 = all200[100:200]
            scan_list(tier4, 4)
    else:
        top = ranked7d[:args.top]
        print(f"Top {args.top} by 7d volume (scan {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC):", flush=True)
        for i, t in enumerate(top, 1):
            print(f"  {i:2d}. {t['contract']:15s} 7d ${t['_vol7d']/1e9:.2f}B  24h ${f(t['volume_24h_settle'])/1e9:.2f}B", flush=True)
        scan_list(top, 1)
    results.sort(key=lambda x: x["confidence"], reverse=True)
    actionable = [r for r in results if r["actionable"]]
    tiers_scanned = sorted(set(r["tier"] for r in results))
    print(f"\nScan time: {time.time()-t0:.0f}s | Contracts: {len(results)} | Tiers scanned: {tiers_scanned} | "
          f"Fresh touch <72h: {sum(1 for r in results if r['N'] < 72)} | Actionable: {len(actionable)}")
    for i, r in enumerate(actionable, 1):
        print(f"\n#{i} [Tier {r['tier']}] {r['contract']} {r['side']} {r['confidence']}% lev {r['leverage']}x")
        tp3_note = ""
        if r.get("tp3_source") == "swing_high": tp3_note = " [TP3 = prior daily swing high — v8 trial]"
        elif r.get("tp3_source") == "swing_low": tp3_note = " [TP3 = prior daily swing low — v8 trial]"
        print(f"  Entry ${r['price']:,.4f} | SL ${r['sl']:,.4f} (-{r['sl_dist_pct']}%) | "
              f"TP1 ${r['tp1']:,.4f} TP2 ${r['tp2']:,.4f} TP3 ${r['tp3']:,.4f} (TP3 move {r['tp3_move_pct']:+.2f}%, P_24h {r['expected_24h_move_pct']:+.2f}%){tp3_note}")
        try:
            _stop_wib = datetime.fromisoformat(r["time_stop_utc"]) + timedelta(hours=7)
            print(f"  Close by {_stop_wib:%Y-%m-%d %H:%M} WIB (24h thesis — funding cost {r.get('funding_cost_24h_pct', 0):+.4f}%/day already in the net move; recheck closes at market, or extends once if winning)")
        except Exception:
            pass
        anchor_txt = (f"Monthly {r['anchor_kind']} ${r['anchor_level']:,.2f} touched N={r['N']}h ago"
                      if r['anchor_level'] is not None else "No monthly anchor touched in 1000h")
        print(f"  Anchor: {anchor_txt} | "
              f"Funding {r['funding_pct']:+.4f}% OI24h {r['oi_change_24h_pct']:+.2f}% | ML {r['ml_model']} acc={r['ml_accuracy']}")
        print(f"  Crowd: {r['crowd_flag']} ({r['crowd_score']:+d}) — {r['crowd_note']} (warning only, does not change the gate)")
        fvg_txt = []
        if r['fvg4h_bear_above']: fvg_txt.append(f"4h bear FVG above ${r['fvg4h_bear_above'][0]:,.2f}-${r['fvg4h_bear_above'][1]:,.2f}")
        if r['fvg4h_bull_below']: fvg_txt.append(f"4h bull FVG below ${r['fvg4h_bull_below'][0]:,.2f}-${r['fvg4h_bull_below'][1]:,.2f}")
        if r['fvg1h_bull_below']: fvg_txt.append(f"1h bull FVG below ${r['fvg1h_bull_below'][0]:,.2f}-${r['fvg1h_bull_below'][1]:,.2f}")
        if r['fvg1h_bear_above']: fvg_txt.append(f"1h bear FVG above ${r['fvg1h_bear_above'][0]:,.2f}-${r['fvg1h_bear_above'][1]:,.2f}")
        warn_txt = []
        if r['sl_inside_supply']: warn_txt.append("STOP SITS INSIDE SUPPLY — a retracement into the gap can sweep it")
        if r['bounce_risk']: warn_txt.append("BOUNCE RISK — price sits on demand below")
        if r['tp_demand_warning']: warn_txt.append("TP1 IS BEHIND DEMAND — target sits beyond a demand wall")
        if r['hunt_risk']: warn_txt.append("HUNT RISK — worst 72h wick beats the SL")
        print(f"  Monthly bias: {r['monthly_bias']} | FVG: {'; '.join(fvg_txt) if fvg_txt else 'none nearby'}")
        if warn_txt: print(f"  Warnings: {'; '.join(warn_txt)}")
        rs = r['reversal_signals']
        rev_on = [k for k in ("funding_extreme", "rsi_divergence", "structure_break", "pct_b_extreme", "volume_climax") if rs.get(k)]
        print(f"  Reversal: score {r['reversal_score']}/5"
              f"{' — BLOCKED (structure broke + another signal)' if r['reversal_block'] else (' — warning only' if r['reversal_warning'] else '')}"
              f" | on: {', '.join(rev_on) if rev_on else 'none'}"
              f" | funding percentile {rs.get('funding_pctile')}% | %B {rs.get('pct_b')}")
    if not args.no_recheck:
        recheck_results = run_recheck()
    save_checkpoint(partial=False)
    if args.out:
        print(f"\nSaved {args.out}")
    if not actionable:
        print("\nNo setup passed its tier rules (Tier 1: conf>=68%, exp>=1.5%, ratio>=1.0; "
              "Tier 2: conf>=75%, exp>=3.0%, ratio>=1.25; Tier 3: conf>=80%, exp>=5.0%, ratio>=1.5; "
              "Tier 4: conf>=75%, exp>=3.0%, ratio>=1.25, 7d vol>=$10M). "
              "No trade signal - this is the honest output, not a forced pick.")

if __name__ == "__main__":
    main()
