#!/usr/bin/env python3
"""Phase 4 pattern strategies — S4, S5, S6, S7 at fixed 20x isolated leverage.
Paper trade only. No real money, no scanner changes.

Reuses Phase 2 signal logic (strategy-bakeoff/bakeoff.py + bakeoff_run.py)
verbatim except for the Phase 4 adaptations, which are all explicit:
  * SL cap: every stop = min(natural SL, 0.8 x liq distance) from
    phase4/liquidation.py (exact Binance formula, per-coin tier-1 MMR).
    TP levels derive from the (possibly tightened) SL exactly as in Phase 2.
  * S5/S6 race bound (-1%) IS the stop; liq cap (~2.76-3.69%) is wider,
    so no tightening — but a gap opening beyond the liq price liquidates.
  * S7 (Phase 2 had NO stop): stop IS the cap, 0.8 x liq distance, exit at
    the stop if hit before the 24h close, else exit at close.
  * Liquidation ONLY on a gap: a candle whose OPEN is beyond the liq price
    liquidates (full margin lost = -5% of notional, + 0.15% fee, + funding
    accrued). A candle merely reaching liq intrabar must pass the SL first,
    so the SL fills instead. Mark price ~= close; intrabar excursions
    unobservable (same caveat as Phase 2).
  * Sizing: margin = 10% of current equity; notional = 20 x margin.
    $1 notional minimum per position (needs equity >= $0.50 to open).
  * Cap: max 4 NEW positions per UTC calendar day, across all signals.
    Earliest 4 by signal time; ties: largest strength first, then coin
    order in COINS, then LONG before SHORT. One open position per coin.
  * Lives: 3 per strategy. Life ends when equity < $0.50. Reason: margin
    per position = 10% of equity, notional = 20 x margin = 2 x equity, so
    a $1-notional position needs equity >= $0.50; below that no position
    can open at all. (The $0.05 figure is the MARGIN for a $1 notional
    position at 20x, not the equity threshold — a $0.0515 threshold would
    stall a life forever.) Balance resets to $1.00, new life starts,
    max 3 lives. Burned life counts as $0.00 final capital (remainder
    shown in parentheses). A $0.0515-literal counterfactual is also run
    for one report line per strategy.
  * Funding: Gate funding_24coins.csv, 2026-06-01 -> 2026-11-27 only.
    1 Jul 2025 -> 31 May 2026 is funding-neutral by necessity (Gate 180-day
    wall). Settlements in [entry_ts, exit_ts) per the infra doc; long pays
    when rate positive. 4h coins: TAO, RENDER, IMX, STRK, POLYX.
  * Costs: 0.15% round-trip per trade on notional (charged on every closed
    trade including liquidations); net reported beside gross.
  * Entry times are the Phase 2 signal times (S4 breakout-bar close,
    S5 sweep-bar close, S6/S7 midnight UTC); the 4/day cap is applied per
    UTC calendar day across all signals of that day.

Run: ~/workspace/gate-scanner/venv/bin/python phase4_pattern.py
"""
import sys, os, json, math
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/phase4")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone

from bakeoff import *  # noqa: F401,F403  (H1, FEAT, EIDX, load_15m, COINS, ...)
from liquidation import liq_distance, liq_price, sl_cap, MMR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
UTC = timezone.utc
LEV = 20
FEE_RT = 0.0015            # 0.15% round-trip on notional
MARGIN_FRAC = 0.10         # margin per position = 10% of equity
MIN_NOTIONAL = 1.00        # $1 notional minimum per position
LIFE_THRESHOLD = 0.50      # life ends when equity < $0.50 (see docstring);
                           # $0.0515-literal counterfactual run separately
MAX_NEW_PER_DAY = 4
MAX_LIVES = 3
FUND_START = datetime(2026, 6, 1, tzinfo=UTC)

# ---------------------------------------------------------------- funding
print("Loading funding ...", flush=True)
_fund = pd.read_csv("/home/hatch/workspace/gate-scanner/research/phase4/funding/funding_24coins.csv")
# Robust ms conversion: astype("int64") is resolution-dependent across pandas
# versions (it returned microseconds here, silently shifting all stamps by
# 1000x and zeroing every funding join). Use epoch seconds explicitly.
_fund["ts"] = pd.to_datetime(_fund["timestamp_utc"], utc=True).apply(
    lambda d: int(d.timestamp() * 1000))
FUND = {}
for _coin, _g in _fund.groupby("coin"):
    _g = _g.sort_values("ts")
    FUND[_coin] = (_g["ts"].to_numpy(dtype=np.int64),
                   _g["funding_rate"].to_numpy(dtype=float))
print(f"  funding coins: {len(FUND)}, rows: {len(_fund)}, "
      f"{datetime.fromtimestamp(min(v[0][0] for v in FUND.values())/1000, UTC):%Y-%m-%d} -> "
      f"{datetime.fromtimestamp(max(v[0][-1] for v in FUND.values())/1000, UTC):%Y-%m-%d %H:%M}", flush=True)

def funding_rate_sum(coin, entry_ts, exit_ts):
    """Sum of Gate funding rates for settlements t with entry_ts <= t < exit_ts."""
    if coin not in FUND or exit_ts <= entry_ts:
        return 0.0
    ts, rates = FUND[coin]
    lo = int(np.searchsorted(ts, entry_ts, side="left"))
    hi = int(np.searchsorted(ts, exit_ts, side="left"))
    if hi <= lo:
        return 0.0
    return float(np.sum(rates[lo:hi]))

# ------------------------------------------------------- gap-aware exits
def _gap_liq(d, k, side, liq_px):
    """True if bar k OPENS beyond the liquidation price (gap liquidation)."""
    o = float(d["o"][k])
    return o <= liq_px if side == "LONG" else o >= liq_px

def replay_s4(coin, b, side, sl_px, tp_px, liq_px):
    """Channel fade: TP1 1.0R full exit, else stop, else bar+24 close.
    Exact Phase 2 lead1 logic + gap-liquidation check per bar.
    Returns (r_frac, reason, exit_idx, liquidated)."""
    d = H1[coin]; entry = float(d["c"][b]); direction = 1 if side == "LONG" else -1
    R = abs(tp_px / entry - 1) if side == "LONG" else abs(1 - tp_px / entry)
    for k in range(b + 1, min(b + 25, len(d["c"]))):
        if _gap_liq(d, k, side, liq_px):
            return -1.0 / LEV, "LIQ", k, True
        if side == "SHORT":
            hs = d["h"][k] >= sl_px; ht = d["l"][k] <= tp_px
        else:
            hs = d["l"][k] <= sl_px; ht = d["h"][k] >= tp_px
        if hs and ht:
            if abs(d["o"][k] - sl_px) < abs(d["o"][k] - tp_px):
                return -R, "SL", k, False
            return R, "TP1", k, False
        if hs:
            return -R, "SL", k, False
        if ht:
            return R, "TP1", k, False
    ei = min(b + 24, len(d["c"]) - 1)
    r = (float(d["c"][ei]) / entry - 1) if side == "LONG" else (1 - float(d["c"][ei]) / entry)
    return r, "TIMEOUT", ei, False

def replay_race_1h(coin, i, side, liq_px, bars=24, win=1.5, lose=1.0):
    """S6 race on 1h: +win% before -lose% in fade direction, timeout 0R.
    Exact Phase 2 exit_race logic + gap-liquidation check per bar."""
    d = H1[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    up = entry * (1 + win / 100) if direction == 1 else entry * (1 + lose / 100)
    dn = entry * (1 - lose / 100) if direction == 1 else entry * (1 - win / 100)
    for j in range(1, bars + 1):
        k = i + j
        if k >= len(d["c"]):
            break
        if _gap_liq(d, k, side, liq_px):
            return -1.0 / LEV, "LIQ", k, True
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hit_up = hi >= up; hit_dn = lo <= dn
        if hit_up and hit_dn:
            if abs(o - up) < abs(o - dn):
                g = win if direction == 1 else -lose
            else:
                g = -lose if direction == 1 else win
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
        if hit_up:
            g = win if direction == 1 else -lose
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
        if hit_dn:
            g = -lose if direction == 1 else win
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
    k = min(i + bars, len(d["c"]) - 1)
    return 0.0, "TIMEOUT", k, False

def replay_race_15m(M15, coin, i, side, liq_px, bars=96, win=1.5, lose=1.0):
    """S5 race on 15m: exact Phase 2 race_15m logic + gap-liquidation check."""
    d = M15[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    up = entry * (1 + win / 100) if direction == 1 else entry * (1 + lose / 100)
    dn = entry * (1 - lose / 100) if direction == 1 else entry * (1 - win / 100)
    for j in range(1, bars + 1):
        k = i + j
        if k >= len(d["c"]):
            break
        if _gap_liq(d, k, side, liq_px):
            return -1.0 / LEV, "LIQ", k, True
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hu, hd = hi >= up, lo <= dn
        if hu and hd:
            g = (win if abs(o - up) < abs(o - dn) else -lose) if direction == 1 else \
                (-lose if abs(o - up) < abs(o - dn) else win)
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
        if hu:
            g = win if direction == 1 else -lose
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
        if hd:
            g = -lose if direction == 1 else win
            return g / 100, ("WIN" if g > 0 else "LOSS"), k, False
    return 0.0, "TIMEOUT", min(i + bars, len(d["c"]) - 1), False

def replay_s7(coin, i, liq_px, stop_px):
    """S7 downside-rank short: stop IS the 0.8x-liq cap; else 24h close.
    Exact Phase 2 exit_close_hold + stop + gap-liquidation check."""
    d = H1[coin]; entry = float(d["c"][i])
    stop_dist = stop_px / entry - 1  # positive fraction
    for k in range(i + 1, min(i + 25, len(d["c"]))):
        if _gap_liq(d, k, "SHORT", liq_px):
            return -1.0 / LEV, "LIQ", k, True
        if d["h"][k] >= stop_px:
            return -stop_dist, "SL_CAP", k, False
    ei = min(i + 24, len(d["c"]) - 1)
    return 1 - float(d["c"][ei]) / entry, "CLOSE24", ei, False

# ------------------------------------------- Phase 2-original replays (validation)
def orig_s4(coin, b, side, sl_px, tp_px):
    """Literal Phase 2 lead1 logic (no cap, no liq) — validation only."""
    d = H1[coin]; entry = float(d["c"][b])
    R = abs(tp_px / entry - 1) if side == "LONG" else abs(1 - tp_px / entry)
    for k in range(b + 1, min(b + 25, len(d["c"]))):
        if side == "SHORT":
            hs = d["h"][k] >= sl_px; ht = d["l"][k] <= tp_px
        else:
            hs = d["l"][k] <= sl_px; ht = d["h"][k] >= tp_px
        if hs and ht:
            return (-R if abs(d["o"][k] - sl_px) < abs(d["o"][k] - tp_px) else R)
        if hs:
            return -R
        if ht:
            return R
    ei = min(b + 24, len(d["c"]) - 1)
    return (float(d["c"][ei]) / entry - 1) if side == "LONG" else (1 - float(d["c"][ei]) / entry)

def orig_race_1h(coin, i, side, bars=24, win=1.5, lose=1.0):
    d = H1[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    up = entry * (1 + win / 100) if direction == 1 else entry * (1 + lose / 100)
    dn = entry * (1 - lose / 100) if direction == 1 else entry * (1 - win / 100)
    for j in range(1, bars + 1):
        k = i + j
        if k >= len(d["c"]):
            break
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hit_up = hi >= up; hit_dn = lo <= dn
        if hit_up and hit_dn:
            if abs(o - up) < abs(o - dn):
                return (win if direction == 1 else -lose) / 100
            return (-lose if direction == 1 else win) / 100
        if hit_up:
            return (win if direction == 1 else -lose) / 100
        if hit_dn:
            return (-lose if direction == 1 else win) / 100
    return 0.0

def orig_race_15m(M15, coin, i, side, bars=96, win=1.5, lose=1.0):
    d = M15[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    up = entry * (1 + win / 100) if direction == 1 else entry * (1 + lose / 100)
    dn = entry * (1 - lose / 100) if direction == 1 else entry * (1 - win / 100)
    for j in range(1, bars + 1):
        k = i + j
        if k >= len(d["c"]):
            break
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hu, hd = hi >= up, lo <= dn
        if hu and hd:
            g = (win if abs(o - up) < abs(o - dn) else -lose) if direction == 1 else \
                (-lose if abs(o - up) < abs(o - dn) else win)
            return g / 100
        if hu:
            return (win if direction == 1 else -lose) / 100
        if hd:
            return (-lose if direction == 1 else win) / 100
    return 0.0

def orig_close_hold(coin, i, side):
    d = H1[coin]; entry = float(d["c"][i]); k = min(i + 24, len(d["c"]) - 1)
    return (float(d["c"][k]) / entry - 1) if side == "LONG" else (1 - float(d["c"][k]) / entry)

# ============================================================ signal generation
# Phase 2 logic reused verbatim; only the exit replay is Phase 4 (cap + liq).
FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo", "ret5",
           "ret1", "vol_ratio", "atr_ratio"]
MONTHS = []
_d = datetime(2025, 7, 1, tzinfo=UTC)
while _d <= datetime(2026, 11, 1, tzinfo=UTC):
    MONTHS.append(_d)
    _d = (_d.replace(day=1) + timedelta(days=32)).replace(day=1)

def _mk_signal(coin, entry_ts, exit_ts, entry_px, side, kind, reason, r,
               entry_idx, exit_idx, liq_px, liq_dist, sl_px, sl_nat, sl_used,
               capped, tp_px=None, orig_r=None, strength=0.0):
    return {"coin": coin, "entry_ts": int(entry_ts), "exit_ts": int(exit_ts),
            "entry_px": float(entry_px), "side": side, "kind": kind,
            "reason": reason, "r": float(r), "entry_idx": int(entry_idx),
            "exit_idx": int(exit_idx), "liq_px": float(liq_px),
            "liq_dist": float(liq_dist), "sl_px": float(sl_px),
            "sl_nat_pct": float(sl_nat) * 100, "sl_used_pct": float(sl_used) * 100,
            "capped": bool(capped), "tp_px": (None if tp_px is None else float(tp_px)),
            "orig_r": (None if orig_r is None else float(orig_r)),
            "strength": float(strength),
            "fund_sum": funding_rate_sum(coin, int(entry_ts), int(exit_ts))}

# ------------------------------------------------------------- S4 channel fade
print("S4: channel-breakout fade (detect() on 1h, all 24 coins) ...", flush=True)
import channel_test as ct

def hourly_atr(coin):
    d = H1[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    tr = pd.concat([(h - l), (h - c.shift(1)).abs(), (l - c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()

SIG4 = []
for coin in COINS:
    d = H1[coin]
    df = pd.DataFrame({"o": d["o"], "h": d["h"], "l": d["l"], "c": d["c"], "v": d["v"]})
    _ch, _tch, bos = ct.detect(df, "1h")
    atr = hourly_atr(coin)
    for bo in bos:
        b = int(bo["bar"])
        if b + 24 >= len(d["c"]):
            continue
        if d["t"][b] < ms(START) or d["t"][b] > ms(LAST_ENTRY):
            continue
        fade = "SHORT" if bo["dir"] == 1 else "LONG"
        entry = float(d["c"][b]); a = float(atr[b])
        if fade == "SHORT":
            stop_nat = float(d["h"][b]) + 0.5 * a; R_nat = (stop_nat - entry) / entry
        else:
            stop_nat = float(d["l"][b]) - 0.5 * a; R_nat = (entry - stop_nat) / entry
        if R_nat <= 0:
            continue
        direction = 1 if fade == "LONG" else -1
        ld = liq_distance(LEV, MMR[coin], fade.lower())
        cap = sl_cap(ld)
        R_used = min(R_nat, cap)
        capped = R_used < R_nat - 1e-12
        sl_px = entry * (1 - direction * R_used)
        tp_px = entry * (1 + direction * R_used)  # TP1 = 1.0R on tightened R
        liq_px = liq_price(entry, fade.lower(), LEV, MMR[coin])
        r, reason, ei, _liq = replay_s4(coin, b, fade, sl_px, tp_px, liq_px)
        # validation: original Phase 2 replay at the NATURAL stop
        sl_nat_px = entry * (1 - direction * R_nat)
        tp_nat_px = entry * (1 + direction * R_nat)
        orig_r = orig_s4(coin, b, fade, sl_nat_px, tp_nat_px)
        SIG4.append(_mk_signal(coin, d["t"][b], d["t"][ei], entry, fade,
                                "fade_tp1", reason, r, b, ei, liq_px, ld,
                                sl_px, R_nat, R_used, capped, tp_px=tp_px,
                                orig_r=orig_r, strength=R_nat))
    print(f"  S4 {coin}: signals so far={len(SIG4)}", flush=True)
print(f"S4 signals: {len(SIG4)} (Phase 2: 206)", flush=True)

# ------------------------------------------------------------- S6 mom24 fade
print("S6: mom24 decile fade (cutoffs from 2024) ...", flush=True)
SIG6 = []
for coin in COINS:
    d = H1[coin]; c = d["c"]
    m24_2024 = []
    dd = datetime(2024, 9, 1, tzinfo=UTC)
    while dd <= datetime(2024, 12, 31, tzinfo=UTC):
        target = ms(dd) - 3600 * 1000
        i = int(np.searchsorted(d["t"], target))
        if i < len(d["t"]) and d["t"][i] == target and i >= 24:
            m24_2024.append(c[i] / c[i - 24] - 1)
        dd += timedelta(days=1)
    d1, d10 = np.percentile(m24_2024, 10), np.percentile(m24_2024, 90)
    F = FEAT[coin]
    for j in range(len(F)):
        if F["date"].iloc[j] < START:
            continue
        m = float(F["mom24"].iloc[j])
        if m >= d10:
            side = "SHORT"
        elif m <= d1:
            side = "LONG"
        else:
            continue
        i = int(EIDX[coin][j])
        entry = float(c[i])
        ld = liq_distance(LEV, MMR[coin], side.lower())
        liq_px = liq_price(entry, side.lower(), LEV, MMR[coin])
        # race bound -1% is the stop; cap (~2.76-3.69%) is wider: no tightening
        sl_px = entry * (1 - (1 if side == "LONG" else -1) * 0.01)
        r, reason, ei, _liq = replay_race_1h(coin, i, side, liq_px)
        orig_r = orig_race_1h(coin, i, side)
        SIG6.append(_mk_signal(coin, d["t"][i], d["t"][ei], entry, side,
                                "race24h", reason, r, i, ei, liq_px, ld,
                                sl_px, 0.01, 0.01, False,
                                orig_r=orig_r, strength=abs(m)))
print(f"S6 signals: {len(SIG6)} (Phase 2: 1921)", flush=True)

# ------------------------------------------------------------- S7 downside ranker
print("S7: per-coin big-down LogReg, top-decile shorts ...", flush=True)
from sklearn.linear_model import LogisticRegression as _LR3
from sklearn.pipeline import make_pipeline as _mp3
from sklearn.preprocessing import StandardScaler as _SS3
SIG7 = []
for coin in COINS:
    F = FEAT[coin]; Xall = F[FEATS10].to_numpy(dtype=float)

    def big_down(j, _coin=coin):
        i = int(EIDX[_coin][j])
        return 1 if H1[_coin]["c"][i + 24] / H1[_coin]["c"][i] - 1 <= -0.03 else 0

    for mi, mstart in enumerate(MONTHS):
        mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
        js = [j for j in range(len(F)) if mstart <= F["date"].iloc[j] < mend]
        if not js:
            continue
        tr = [j for j in range(len(F)) if F["date"].iloc[j] < mstart - timedelta(days=2)
              and not np.isnan(Xall[j]).any()]
        if len(tr) < 100:
            continue
        mdl7 = _mp3(_SS3(), _LR3(max_iter=500, C=1.0))
        mdl7.fit(Xall[tr], np.array([big_down(j) for j in tr]))
        cutoff = float(np.percentile(mdl7.predict_proba(Xall[tr])[:, 1], 90))
        for j in js:
            if np.isnan(Xall[j]).any():
                continue
            p = float(mdl7.predict_proba(Xall[j].reshape(1, -1))[0, 1])
            if p < cutoff:
                continue
            i = int(EIDX[coin][j]); entry = float(H1[coin]["c"][i])
            # Phase 4 adaptation: stop IS the cap (0.8 x liq distance, short side)
            ld = liq_distance(LEV, MMR[coin], "short")
            stop_dist = sl_cap(ld)
            liq_px = liq_price(entry, "short", LEV, MMR[coin])
            stop_px = entry * (1 + stop_dist)
            r, reason, ei, _liq = replay_s7(coin, i, liq_px, stop_px)
            orig_r = orig_close_hold(coin, i, "SHORT")
            SIG7.append(_mk_signal(coin, H1[coin]["t"][i], H1[coin]["t"][ei],
                                    entry, "SHORT", "close24_stop", reason, r,
                                    i, ei, liq_px, ld, stop_px, stop_dist,
                                    stop_dist, False, orig_r=orig_r, strength=p))
    print(f"  S7 {coin}: signals so far={len(SIG7)}", flush=True)
print(f"S7 signals: {len(SIG7)} (Phase 2: 1004)", flush=True)

# ------------------------------------------------------------- S5 triple sweep
print("S5: triple-sweep fade, same-hour arm, category triples (15m) ...", flush=True)
M15 = {}
for coin in COINS:
    if coin in ("PEPE", "SOL", "LINK"):
        continue  # no triple partners, excluded as in Phase 2
    M15[coin] = load_15m(coin)
print(f"  15m loaded for {len(M15)} coins", flush=True)

def sweep_events(coin):
    d = M15[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    hi20 = h.rolling(20).max().shift(1); lo20 = l.rolling(20).min().shift(1)
    lows = ((l < lo20) & (c > lo20)).to_numpy()
    highs = ((h > hi20) & (c < hi20)).to_numpy()
    return {"long": np.where(lows)[0], "short": np.where(highs)[0]}

SIG5 = []
SW = {coin: sweep_events(coin) for coin in M15}
t0, t1 = ms(START), ms(LAST_ENTRY)
for triple in TRIPLES:
    for fade in ("long", "short"):
        ev = [SW[c][fade] for c in triple]
        times0 = M15[triple[0]]["t"]
        seen = set()
        for a in ev[0]:
            if not (t0 <= times0[a] <= t1):
                continue
            if a + 96 >= len(M15[triple[0]]["c"]):
                continue
            lasts = []
            ok = True
            for ci in range(3):
                arr = ev[ci]
                lo = np.searchsorted(arr, a); hi = np.searchsorted(arr, a + 12)
                if hi <= lo:
                    ok = False; break
                lasts.append(int(arr[hi - 1]))
            if not ok:
                continue
            if max(lasts) - min(lasts) > 3:
                continue  # same-hour arm only
            key = tuple(lasts)
            if key in seen:
                continue
            seen.add(key)
            for ci, coin in enumerate(triple):
                b = lasts[ci]; d = M15[coin]
                side = "LONG" if fade == "long" else "SHORT"
                entry = float(d["c"][b])
                ld = liq_distance(LEV, MMR[coin], side.lower())
                liq_px = liq_price(entry, side.lower(), LEV, MMR[coin])
                sl_px = entry * (1 - (1 if side == "LONG" else -1) * 0.01)
                r, reason, ei, _liq = replay_race_15m(M15, coin, b, side, liq_px)
                orig_r = orig_race_15m(M15, coin, b, side)
                SIG5.append(_mk_signal(coin, d["t"][b], d["t"][ei], entry, side,
                                        "race15m", reason, r, b, ei, liq_px, ld,
                                        sl_px, 0.01, 0.01, False,
                                        orig_r=orig_r, strength=1.0))
    print(f"  S5 {triple}: signals so far={len(SIG5)}", flush=True)
print(f"S5 signals: {len(SIG5)} (Phase 2: 9801)", flush=True)

# ============================================================ simulator
COIN_ORDER = {c: k for k, c in enumerate(COINS)}

def mark_px(data, ts_ms):
    """Last closed bar's close at/before ts (bar open < ts)."""
    t = data["t"]
    k = int(np.searchsorted(t, ts_ms, side="left")) - 1
    k = max(0, min(k, len(t) - 1))
    return float(data["c"][k])

def simulate_strategy(sid, signals, tf_data, life_threshold=LIFE_THRESHOLD):
    """tf_data: '1h' (H1) or '15m' (M15). Returns (lives, summary, trades, curve)."""
    sigs = sorted(signals, key=lambda s: (s["entry_ts"], -s["strength"],
                                          COIN_ORDER[s["coin"]],
                                          0 if s["side"] == "LONG" else 1))
    midnights = []
    d = datetime(2025, 7, 2, tzinfo=UTC)  # first snapshot labels 1 Jul (day just ended)
    while d <= datetime(2026, 11, 26, tzinfo=UTC):
        midnights.append(d)
        d += timedelta(days=1)
    mid_idx = 0

    lives = []          # per-life summaries
    all_trades = []     # trade dicts (with life)
    curve = []          # (date_iso, equity, life)
    skipped = {"cap": 0, "coin_open": 0, "min_notional": 0, "stopped": 0}
    day_counts = {}

    life_no = 1
    cash = 1.0
    opens = []          # dicts: signal + margin + notional
    life_start = datetime(2025, 7, 1, tzinfo=UTC)
    life_trades = []
    life_curve = [(life_start.date().isoformat(), 1.0)]
    life_fees = 0.0; life_funding = 0.0; life_gross = 0.0

    def data_for(coin):
        return H1[coin] if tf_data == "1h" else M15[coin]

    def mtm_equity(ts_ms):
        eq = cash
        for o in opens:
            px = mark_px(data_for(o["coin"]), ts_ms)
            r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
            eq += o["margin"] + o["notional"] * r
        return eq

    def settle(upto_ts):
        nonlocal cash, life_fees, life_funding, life_gross
        keep = []
        for o in opens:
            if o["exit_ts"] <= upto_ts:
                price_pnl = o["notional"] * o["r"]
                fee = FEE_RT * o["notional"]
                fund_cost = o["notional"] * o["fund_sum"] * (1 if o["side"] == "LONG" else -1)
                cash += o["margin"] + price_pnl - fee - fund_cost
                life_fees += fee; life_funding += fund_cost; life_gross += price_pnl
                tr = dict(o)
                tr.update({"life": life_no, "margin": o["margin"],
                           "notional": o["notional"], "price_pnl_usd": price_pnl,
                           "fee_usd": fee, "funding_usd": fund_cost,
                           "pnl_net_usd": price_pnl - fee - fund_cost})
                life_trades.append(tr); all_trades.append(tr)
            else:
                keep.append(o)
        opens[:] = keep

    def close_life(end_date, end_equity, burned):
        nonlocal life_no, cash, life_trades, life_curve
        nonlocal life_fees, life_funding, life_gross
        eqs = [e for _, e in life_curve]
        peak = -1e18; dd = 0.0
        for e in eqs:
            peak = max(peak, e)
            dd = max(dd, (peak - e) / peak * 100 if peak > 0 else 0.0)
        wins = sum(1 for t in life_trades if t["pnl_net_usd"] > 0)
        lives.append({"life": life_no, "start": life_start.date().isoformat(),
                      "end": end_date, "trades": len(life_trades), "wins": wins,
                      "win_rate": (wins / len(life_trades)) if life_trades else 0.0,
                      "end_equity": float(end_equity),
                      "counted_final": 0.0 if burned else float(end_equity),
                      "burned": bool(burned), "max_dd_pct": float(dd),
                      "fees_usd": float(life_fees), "funding_usd": float(life_funding),
                      "gross_pnl_usd": float(life_gross),
                      "gross_final": float(1.0 + life_gross),
                      "liquidations": sum(1 for t in life_trades if t["reason"] == "LIQ"),
                      "capped_trades": sum(1 for t in life_trades if t["capped"])})
        curve.extend((dt, e, life_no) for dt, e in life_curve)

    def burn_life(when_date, when_equity):
        """End current life below threshold; start a fresh $1 life."""
        nonlocal life_no, cash, life_trades, life_curve
        nonlocal life_fees, life_funding, life_gross, life_start
        life_curve.append((when_date, float(when_equity)))
        close_life(when_date, when_equity, burned=True)
        life_no += 1
        cash = 1.0
        life_trades = []
        life_curve = [(when_date, 1.0)]
        life_fees = 0.0; life_funding = 0.0; life_gross = 0.0
        life_start = datetime.fromisoformat(when_date).replace(tzinfo=UTC)

    def snapshot(mid):
        """Midnight snapshot: settle due, mark equity, maybe burn life.
        Labelled with the day just ended (midnight D -> date D-1)."""
        nonlocal mid_idx
        settle(ms(mid))
        eq = cash
        for o in opens:
            px = mark_px(data_for(o["coin"]), ms(mid) - 1)
            r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
            eq += o["margin"] + o["notional"] * r
        day_label = (mid - timedelta(days=1)).date().isoformat()
        if not opens and cash < life_threshold:
            burn_life(day_label, cash)
            return False  # lives may be exhausted; caller checks
        life_curve.append((day_label, float(eq)))
        return True

    stopped = False
    for s in sigs:
        if life_no > MAX_LIVES:
            skipped["stopped"] += 1
            stopped = True
            continue
        # advance day snapshots up to this signal
        while mid_idx < len(midnights) and ms(midnights[mid_idx]) <= s["entry_ts"]:
            if not snapshot(midnights[mid_idx]):
                if life_no > MAX_LIVES:
                    stopped = True
                    break
            mid_idx += 1
        if stopped or life_no > MAX_LIVES:
            skipped["stopped"] += 1
            continue
        settle(s["entry_ts"])
        # life-end check (only meaningful with no positions open)
        if not opens and cash < life_threshold:
            burn_life(datetime.fromtimestamp(s["entry_ts"] / 1000, UTC).date().isoformat(), cash)
            if life_no > MAX_LIVES:
                skipped["stopped"] += 1
                continue
        if any(o["coin"] == s["coin"] for o in opens):
            skipped["coin_open"] += 1
            continue
        eq_now = mtm_equity(s["entry_ts"])
        margin = MARGIN_FRAC * eq_now
        notional = LEV * margin
        if notional < MIN_NOTIONAL - 1e-9:
            skipped["min_notional"] += 1
            continue
        day = datetime.fromtimestamp(s["entry_ts"] / 1000, UTC).date().isoformat()
        if day_counts.get(day, 0) >= MAX_NEW_PER_DAY:
            skipped["cap"] += 1
            continue
        day_counts[day] = day_counts.get(day, 0) + 1
        o = dict(s)
        o["margin"] = margin; o["notional"] = notional
        opens.append(o)
        cash -= margin
    # final snapshots through 2026-11-26 00:00 UTC
    while mid_idx < len(midnights):
        if life_no > MAX_LIVES:
            break
        if not snapshot(midnights[mid_idx]):
            if life_no > MAX_LIVES:
                break
        mid_idx += 1
    # any positions still open past the window: mark to market at last close
    # (should not happen: last entries 24 Nov, max hold 24h — kept as a guard)
    if opens and life_no <= MAX_LIVES:
        for o in list(opens):
            data = data_for(o["coin"])
            px = float(data["c"][-1])
            r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
            o["r"] = r; o["reason"] = o["reason"] + "+TRUNCATED"
            o["exit_ts"] = int(data["t"][-1])
            price_pnl = o["notional"] * r
            fee = FEE_RT * o["notional"]
            fund_cost = o["notional"] * o["fund_sum"] * (1 if o["side"] == "LONG" else -1)
            cash += o["margin"] + price_pnl - fee - fund_cost
            life_fees += fee; life_funding += fund_cost; life_gross += price_pnl
            tr = dict(o)
            tr.update({"life": life_no, "margin": o["margin"], "notional": o["notional"],
                       "price_pnl_usd": price_pnl, "fee_usd": fee,
                       "funding_usd": fund_cost, "pnl_net_usd": price_pnl - fee - fund_cost})
            life_trades.append(tr); all_trades.append(tr)
        opens.clear()
    # close the final life
    if life_no <= MAX_LIVES:
        life_curve.append(("2026-11-25", float(cash)))
        if not opens and cash < life_threshold:
            burn_life("2026-11-25", cash)
        else:
            close_life("2026-11-25", cash, burned=False)

    # accounting verification per life: end = 1 + sum(price - fee - funding)
    checks = []
    for lv in lives:
        trs = [t for t in all_trades if t["life"] == lv["life"]]
        s = 1.0 + sum(t["price_pnl_usd"] - t["fee_usd"] - t["funding_usd"] for t in trs)
        # burned lives: end_equity is the pre-reset cash; identity holds on it
        checks.append({"life": lv["life"],
                       "identity_diff": float(lv["end_equity"] - s),
                       "ok": bool(abs(lv["end_equity"] - s) < 0.0001)})
    total_final = float(sum(lv["counted_final"] for lv in lives))
    n_trades = len(all_trades)
    wins = sum(1 for t in all_trades if t["pnl_net_usd"] > 0)
    summary = {"strategy": sid, "signals": len(sigs), "taken": n_trades,
               "skipped_cap": skipped["cap"], "skipped_coin_open": skipped["coin_open"],
               "skipped_min_notional": skipped["min_notional"],
               "skipped_stopped": skipped["stopped"],
               "lives_used": len(lives),
               "lives_burned": sum(1 for lv in lives if lv["burned"]),
               "total_final_net": total_final,
               "win_rate": (wins / n_trades) if n_trades else 0.0,
               "max_dd_pct": max((lv["max_dd_pct"] for lv in lives), default=0.0),
               "liquidations": sum(1 for t in all_trades if t["reason"] == "LIQ"),
               "capped_trades": sum(1 for t in all_trades if t["capped"]),
               "funded_trades": sum(1 for t in all_trades if t["fund_sum"] != 0),
               "total_fees_usd": float(sum(t["fee_usd"] for t in all_trades)),
               "total_funding_usd": float(sum(t["funding_usd"] for t in all_trades)),
               "total_gross_pnl_usd": float(sum(t["price_pnl_usd"] for t in all_trades)),
               "lives": lives, "accounting_checks": checks}
    return lives, summary, all_trades, curve

# ------------------------------------------------------------- validation
def validate(sid, signals):
    exp = {"s4": 206, "s5": 9801, "s6": 1921, "s7": 1004}[sid]
    n_liq = sum(1 for s in signals if s["reason"] == "LIQ")
    mism = [s for s in signals if abs(s["r"] - s["orig_r"]) > 1e-12]
    if sid == "s4":
        bad = [s for s in mism if not (s["capped"] or s["reason"] == "LIQ")]
    elif sid == "s7":
        bad = [s for s in mism if s["reason"] not in ("SL_CAP", "LIQ")]
    else:
        bad = [s for s in mism if s["reason"] != "LIQ"]
    return {"strategy": sid, "signals": len(signals), "phase2_signals": exp,
            "count_match": len(signals) == exp,
            "replay_mismatches_vs_phase2": len(mism),
            "liquidations_in_signals": n_liq,
            "unexplained_mismatches": len(bad),
            "capped_signals": sum(1 for s in signals if s["capped"])}

# ------------------------------------------------------------- outputs
def save_trades(sid, trades):
    path = os.path.join(OUT, f"trades_{sid}.csv")
    cols = ["life", "coin", "entry_time_utc", "exit_time_utc", "side",
            "entry_px", "sl_px", "liq_px", "tp_px", "sl_dist_nat_pct",
            "sl_dist_used_pct", "liq_dist_pct", "sl_capped", "margin_usd",
            "notional_usd", "price_pnl_pct", "price_pnl_usd", "fee_usd",
            "funding_rate_sum", "funding_usd", "pnl_net_usd", "reason", "kind"]
    with open(path, "w") as fh:
        fh.write(",".join(cols) + "\n")
        for t in sorted(trades, key=lambda x: (x["life"], x["entry_ts"])):
            tp = "" if t["tp_px"] is None else f"{t['tp_px']:.8g}"
            fh.write(f"{t['life']},{t['coin']},"
                     f"{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                     f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                     f"{t['side']},{t['entry_px']:.8g},{t['sl_px']:.8g},{t['liq_px']:.8g},{tp},"
                     f"{t['sl_nat_pct']:.4f},{t['sl_used_pct']:.4f},{t['liq_dist']*100:.4f},"
                     f"{1 if t['capped'] else 0},{t['margin']:.6f},{t['notional']:.6f},"
                     f"{t['r']*100:.4f},{t['price_pnl_usd']:.6f},{t['fee_usd']:.6f},"
                     f"{t['fund_sum']:.6f},{t['funding_usd']:.6f},{t['pnl_net_usd']:.6f},"
                     f"{t['reason']},{t['kind']}\n")
    # one file per life as well (same rows, split)
    for lv in sorted(set(t["life"] for t in trades)):
        p2 = os.path.join(OUT, f"trades_{sid}_life{lv}.csv")
        with open(p2, "w") as fh:
            fh.write(",".join(cols) + "\n")
            for t in sorted([x for x in trades if x["life"] == lv], key=lambda x: x["entry_ts"]):
                tp = "" if t["tp_px"] is None else f"{t['tp_px']:.8g}"
                fh.write(f"{t['life']},{t['coin']},"
                         f"{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                         f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                         f"{t['side']},{t['entry_px']:.8g},{t['sl_px']:.8g},{t['liq_px']:.8g},{tp},"
                         f"{t['sl_nat_pct']:.4f},{t['sl_used_pct']:.4f},{t['liq_dist']*100:.4f},"
                         f"{1 if t['capped'] else 0},{t['margin']:.6f},{t['notional']:.6f},"
                         f"{t['r']*100:.4f},{t['price_pnl_usd']:.6f},{t['fee_usd']:.6f},"
                         f"{t['fund_sum']:.6f},{t['funding_usd']:.6f},{t['pnl_net_usd']:.6f},"
                         f"{t['reason']},{t['kind']}\n")
    return path

def save_curve(sid, curve):
    path = os.path.join(OUT, f"equity_{sid}.csv")
    with open(path, "w") as fh:
        fh.write("date,equity_usd,life\n")
        for dt, eq, lv in sorted(curve, key=lambda x: (x[0], x[2])):
            fh.write(f"{dt},{eq:.6f},{lv}\n")
    return path

# ------------------------------------------------------------- run
RESULTS = {}
VALID = {}
JOBS = [("s4_channel_fade", SIG4, "1h"),
        ("s5_triple_sweep", SIG5, "15m"),
        ("s6_mom24_fade", SIG6, "1h"),
        ("s7_downside_rank", SIG7, "1h")]
for sid, sigs, tf in JOBS:
    key = sid.split("_")[0]
    v = validate(key, sigs)
    VALID[sid] = v
    print(f"[validate {sid}] signals={v['signals']} (phase2 {v['phase2_signals']}) "
          f"match={v['count_match']} replay_mismatch={v['replay_mismatches_vs_phase2']} "
          f"liq_in_signals={v['liquidations_in_signals']} unexplained={v['unexplained_mismatches']} "
          f"capped={v['capped_signals']}", flush=True)
    lives, summary, trades, curve = simulate_strategy(sid, sigs, tf)
    # $0.0515-literal counterfactual (one line in the report; same signals,
    # only the life-end threshold differs)
    _lv, cf, _tr, _cu = simulate_strategy(sid, sigs, tf, life_threshold=0.0515)
    summary["counterfactual_threshold_00515"] = {
        "total_final_net": cf["total_final_net"], "lives_used": cf["lives_used"],
        "lives_burned": cf["lives_burned"], "taken": cf["taken"]}
    print(f"    [counterfactual $0.0515] final_net=${cf['total_final_net']:.4f} "
          f"lives={cf['lives_used']} burned={cf['lives_burned']} taken={cf['taken']}", flush=True)
    RESULTS[sid] = summary
    save_trades(sid, trades)
    save_curve(sid, curve)
    print(f"[{sid}] signals={summary['signals']} taken={summary['taken']} "
          f"skip_cap={summary['skipped_cap']} skip_coin={summary['skipped_coin_open']} "
          f"skip_minnot={summary['skipped_min_notional']} skip_stopped={summary['skipped_stopped']} "
          f"lives={summary['lives_used']} burned={summary['lives_burned']} "
          f"final_net=${summary['total_final_net']:.4f} win={summary['win_rate']:.1%} "
          f"maxDD={summary['max_dd_pct']:.1f}% liq={summary['liquidations']} "
          f"capped_trades={summary['capped_trades']} fees=${summary['total_fees_usd']:.4f} "
          f"funding=${summary['total_funding_usd']:.4f}", flush=True)
    for lv in lives:
        print(f"    life {lv['life']}: {lv['start']}->{lv['end']} trades={lv['trades']} "
              f"win={lv['win_rate']:.1%} end=${lv['end_equity']:.4f} "
              f"counted=${lv['counted_final']:.4f} burned={lv['burned']} "
              f"maxDD={lv['max_dd_pct']:.1f}% gross_final=${lv['gross_final']:.4f}", flush=True)
    for c in summary["accounting_checks"]:
        print(f"    accounting life {c['life']}: diff={c['identity_diff']:.6f} ok={c['ok']}", flush=True)

json.dump(RESULTS, open(os.path.join(OUT, "results.json"), "w"), indent=1)
json.dump(VALID, open(os.path.join(OUT, "validation.json"), "w"), indent=1)
print("All Phase 4 pattern strategies done.", flush=True)
