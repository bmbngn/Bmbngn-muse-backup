"""30 combination hypotheses — BTC/ETH/BNB 15m, Sep 2024 - Nov 2026.
Question: does combining multiple algorithms/patterns (2-4 conditions,
hard cap) produce a win rate above the existing futures scanner, given
single reversal signals all failed (48-52%, none above 80%)?

DESIGN (fixed BEFORE testing — no peeking, no redefinition after results):
- Event grid: 15m bars, inner-joined across BTC/ETH/BNB (common UTC stamps).
- Split: first 70% of bars = discovery, last 30% = holdout, per coin.
- PRIMARY WIN: +1.5% before -1% race over the next 24h (96 x 15m bars),
  the scanner's TP1/SL scale. Timeout (neither level touched) = NOT a win.
  Same-bar touch of both levels: the level nearer the bar's open is deemed
  touched first. SECONDARY WIN: 24h-close direction.
- n>=100 per cell (hypothesis x period) to report a rate.
- Each hypothesis = conjunction of 2-4 conditions, symmetric long/short
  pooled, EXCEPT H22/H23 (SHORT-only fades, see below).
- Wilson 95% CI on every rate. Overlapping events are NOT deduped (same as
  prior batches); CIs therefore assume independence and are optimistic —
  stated in the report limits.

ATOMIC CONDITIONS (all point-in-time, no lookahead):
- PB / PU: reversal pattern on the 15m candle. PB (bearish) = shooting star
  or hanging man after uptrend (C[i-1]>C[i-6]); PU (bullish) = hammer,
  inverted hammer or morning star after downtrend (C[i-1]<C[i-6]).
  Shapes (census defs): shooting/inverted hammer: upper wick >= 2x body,
  lower wick <= body, body <= range/3. Hammer/hanging man: mirror (lower
  wick >= 2x body, upper <= body, body <= range/3). Morning star: bar i-2
  bearish, bar i-1 small body (<= range/3), bar i bullish closing above the
  midpoint of bar i-2's body. Engulfings and doji EXCLUDED (census: 48.3-48.7%
  and ~51%, worse than / no better than a coin flip).
- RSI_B / RSI_U: Wilder RSI(14) on 15m closes > 70 / < 30. RSI_HI: > 60.
- PCTB_B / PCTB_U: Bollinger %B (20, 2 sigma) on 15m closes > 0.95 / < 0.05.
- RUN_B / RUN_U: 20-period (5h) return > +2% / < -2%.
- VOLREL: 15m volume > 1.5x mean volume of prior 20 bars.
- SW_B / SW_U: 15m sweep — wick beyond prior-20 swing high/low, close back
  inside (H[i] > max H[i-20:i] and C[i] < that max; mirror for lows).
  SW12_B / SW12_U: any sweep of that side in bars i-11..i (last 3h).
- IFVG_B / IFVG_U: an FVG inverted at bar i — bullish FVG (L[j] > H[j-2])
  closed through (a later close < H[j-2]) within 20 bars -> bearish signal;
  mirror for bearish FVG -> bullish signal.
- HTF_B / HTF_U: price within 0.5% of the 4h swing high (max high of last
  12 completed 4h candles) / swing low (min low of last 12).
- FRESH: monthly-anchor age N <= 24h. N = hours since price last touched a
  monthly swing level within 0.35% (scanner's rule: levels = calendar-month
  swing highs/lows, fractal; a level dated month M is usable only from the
  start of month M+2; N capped at 1000h, no touch -> N=1000).
- BIAS_B / BIAS_U: monthly bias (from the nearest-touched level: S holding
  or R broken = LONG; S broken or R holding = SHORT; no level = NEUTRAL)
  agrees with the trade side.
- BRK_B / BRK_U: 4h structure break — last completed 4h close below the
  lowest low / above the highest high of the previous 6 4h candles.
- NEAR_B / NEAR_U: price within 0.5% of the highest high / lowest low of
  the last 20 15m bars.
- VOLREG: mean |1h return| over the last 24h in the top quartile of that
  coin's discovery-period distribution.
- VOLSPIKE: the prior completed UTC day's total volume in the top decile of
  that coin's discovery daily volumes.
- SMA_B / SMA_U: close below / above the 200-period SMA on 15m closes.
- MOMREV_B / MOMREV_U: 24h return (close vs 96 bars ago) in the top /
  bottom decile of that coin's discovery distribution -> fade the move.
- DAY3: |prior completed UTC day return| >= 3%. DAY3_UP: prior day >= +3%.
  DAY3_DN: prior day <= -3%.
- NR7: the most recent completed UTC day is the narrowest-range day of the
  last 7 completed days.
- HOUR_PEAK: bar's WIB hour in {21, 22}.
- OB_B / OB_U: price within 1.0% of (or inside) the nearest live unmitigated
  4h order block — bearish OB above price / bullish OB below price. OB =
  last counter-trend 4h candle before a displacement close (body >= 1.2x
  median body of prior 20 4h candles); dies when a later 4h close goes
  through its far edge (scanner v9 definition).
- TRIPLE: sweeps of the same side on all 3 coins inside the same 3h window
  (12-bar block, aligned i//12); outcome per coin from its own last sweep
  bar in the window.

THE 30 HYPOTHESES (direction + one line of prior evidence):
 (a) best prior leads
 H1  IFVG & SW12 & HTF            ICT full setup; prior 50.7% 3h dir (n=432)
 H2  SW12 & HTF                   sweep+HTF alone 54.0% 3h dir (best part)
 H3  TRIPLE SWEEP                 57.0% pooled 3h reversal (n=6,114) — best lead
 H4  PATTERN & RSI & RUN          57.9% disc / 55.1% holdout, 45m (n=145)
 H5  PATTERN & %B & NEAR          57.4% disc / 63.1% holdout (n=65, most robust)
 H6  MOMREV & RSI                 top-decile 24h momentum reverses (44.8% up)
 H7  MOMREV & VOLREG              momentum reversal in a hot-vol regime
 (b) scanner-component combos
 H8  FRESH & PATTERN              fresh anchor 53.6% hit + pattern 52%
 H9  FRESH & SWEEP                fresh anchor + sweep signal
 H10 FRESH & RSI                  fresh anchor + exhaustion
 H11 FRESH & BIAS & PATTERN       scanner's own logic + fresh anchor
 H12 FRESH & VOLREG & PATTERN     fresh + hot market + pattern
 H13 BIAS & BRK                   scanner bias + 4h structure break (momentum)
 (c) new principled combos
 H14 PATTERN & SWEEP & VOLREG     two reversal signals + hot market
 H15 PATTERN & VOLSPIKE & NEAR    pattern at level on a volume-spike day
 H16 BRK & SWEEP-against & RSI    false-breakout fade
 H17 SWEEP & VOLREL & NEAR        sweep + climax volume at level
 H18 IFVG & SW12                  IFVG+sweep w/o HTF (prior 49.9% — was HTF needed?)
 H19 IFVG & PATTERN               two structure signals
 H20 PATTERN & RUN & VOLREL       pattern + run + climax volume
 H21 RSI-FADE-BIGDAY              faded RSI on big days, 57.9% inverse (subset)
 H22 DAY3 & VOLREG -> SHORT only  big day fades: +3%->45.9% up, -3%->46.1% up
 H23 DAY3_UP & RSI>60 -> SHORT    still-elevated RSI after a big up day
 H24 FRESH & MOMREV               fresh anchor + momentum exhaustion
 H25 OB & SWEEP                   OB alone has no edge — does the combo add?
 H26 PATTERN & SMA & VOLREG       pattern with regime + hot market
 H27 PATTERN & HOUR_PEAK          pattern at peak volume hours (21-22 WIB)
 H28 NR7 & PATTERN                pattern after a compression day
 H29 SWEEP & FRESH & VOLREG       sweep + fresh anchor + hot market
 H30 PATTERN & %B & RUN & VOLREG  4 conditions (max): best prior ingredients
"""
import os, sys, json, math, zipfile, glob, csv, io, bisect
from datetime import datetime, timezone, timedelta
import numpy as np

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/combo30'
COINS = ['BTC', 'ETH', 'BNB']
SYMS = {'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT', 'BNB': 'BNBUSDT'}
WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)
os.makedirs(OUT, exist_ok=True)


def load(sym, tf):
    """tf '15m' or '1h'. Returns list of (datetime UTC, O, H, L, C, V) sorted."""
    suffix = '15' if tf == '15m' else '1h'
    pat = f'{BASE}/{sym.lower()}_klines{suffix}/*.zip'
    rows = []
    for fn in sorted(glob.glob(pat)):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            rows.append((t, float(rec[1]), float(rec[2]), float(rec[3]),
                         float(rec[4]), float(rec[5])))
    rows.sort()
    return rows


def arrays(rows, vol=False):
    T = np.array([r[0].timestamp() for r in rows])
    O = np.array([r[1] for r in rows]); H = np.array([r[2] for r in rows])
    L = np.array([r[3] for r in rows]); C = np.array([r[4] for r in rows])
    if vol:
        return T, O, H, L, C, np.array([r[5] for r in rows])
    return T, O, H, L, C


def wilson(p, n, z=1.96):
    if n == 0:
        return (float('nan'), float('nan'))
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def roll_mean(x, w):
    """Trailing mean over prior w values INCLUDING current (nan-padded)."""
    n = len(x)
    out = np.full(n, np.nan)
    cs = np.concatenate([[0.0], np.cumsum(x)])
    out[w - 1:] = (cs[w:] - cs[:-w]) / w
    return out


def roll_std(x, w):
    n = len(x)
    out = np.full(n, np.nan)
    cs = np.concatenate([[0.0], np.cumsum(x)])
    cs2 = np.concatenate([[0.0], np.cumsum(x * x)])
    m = (cs[w:] - cs[:-w]) / w
    m2 = (cs2[w:] - cs2[:-w]) / w
    out[w - 1:] = np.sqrt(np.maximum(m2 - m * m, 0.0))
    return out


def rsi_wilder(C, period=14):
    n = len(C)
    rsi = np.full(n, np.nan)
    d = np.diff(C)
    gain = np.where(d > 0, d, 0.0)
    loss = np.where(d < 0, -d, 0.0)
    ag = np.mean(gain[:period]); al = np.mean(loss[:period])
    rsi[period] = 100 - 100 / (1 + ag / al) if al > 0 else 100.0
    for i in range(period + 1, n):
        ag = (ag * (period - 1) + gain[i - 1]) / period
        al = (al * (period - 1) + loss[i - 1]) / period
        rsi[i] = 100 - 100 / (1 + ag / al) if al > 0 else 100.0
    return rsi


print('loading 15m + 1h ...', flush=True)
m15, m1h = {}, {}
for s in COINS:
    r15 = load(s, '15m')
    r1 = load(s, '1h')
    m15[s] = r15; m1h[s] = r1
    print(f'  {s} 15m: {len(r15)}  {r15[0][0]} -> {r15[-1][0]} | 1h: {len(r1)}', flush=True)
ts_sets = [set(r[0] for r in m15[s]) for s in COINS]
common = sorted(set.intersection(*ts_sets))
print(f'common 15m timestamps: {len(common)} (dropped: '
      + ', '.join(f'{s} {len(m15[s]) - len(common)}' for s in COINS) + ')', flush=True)
idx15 = {s: {r[0]: i for i, r in enumerate(m15[s])} for s in COINS}
T, O, H, L, C, V = {}, {}, {}, {}, {}, {}
for s in COINS:
    sel = [m15[s][idx15[s][t]] for t in common]
    T[s], O[s], H[s], L[s], C[s], V[s] = arrays(sel, vol=True)
N = len(common)
SPLIT = int(N * 0.7)
print(f'aligned N={N}  {common[0]} -> {common[-1]}  split idx {SPLIT} = {common[SPLIT]} UTC', flush=True)
# 1h arrays per coin (own series, for daily/4h/vol resamples)
T1, O1, H1, L1, C1, V1 = {}, {}, {}, {}, {}, {}
for s in COINS:
    T1[s], O1[s], H1[s], L1[s], C1[s], V1[s] = arrays(m1h[s], vol=True)


# =====================================================================
# 15m-native features (per coin)
# =====================================================================
def patterns_15m(O, H, L, C):
    """Returns dict of boolean arrays. Trend filter: C[i-1] vs C[i-6]."""
    n = len(C)
    body = np.abs(C - O)
    rng = H - L
    upper = H - np.maximum(O, C)
    lower = np.minimum(O, C) - L
    uptrend = np.zeros(n, bool); downtrend = np.zeros(n, bool)
    uptrend[6:] = C[5:-1] > C[:-6]
    downtrend[6:] = C[5:-1] < C[:-6]
    small = body <= rng / 3
    ss = (rng > 0) & (upper >= 2 * np.maximum(body, 1e-9)) & (lower <= body) & small & uptrend
    hm = (rng > 0) & (lower >= 2 * np.maximum(body, 1e-9)) & (upper <= body) & small & uptrend
    ham = (rng > 0) & (lower >= 2 * np.maximum(body, 1e-9)) & (upper <= body) & small & downtrend
    ih = (rng > 0) & (upper >= 2 * np.maximum(body, 1e-9)) & (lower <= body) & small & downtrend
    # morning star: i-2 bearish, i-1 small body, i bullish closing above
    # midpoint of i-2's body, after downtrend
    ms = np.zeros(n, bool)
    b1 = (C[:-2] < O[:-2])                      # i-2 bearish
    b2 = (np.abs(C[1:-1] - O[1:-1]) <= (H[1:-1] - L[1:-1]) / 3)  # i-1 small
    b3 = (C[2:] > O[2:]) & (C[2:] > (O[:-2] + C[:-2]) / 2)      # i bullish, above mid
    ms[2:] = b1 & b2 & b3 & downtrend[2:]
    return {'ss': ss, 'hangman': hm, 'hammer': ham, 'invhammer': ih, 'mornstar': ms}


def sweep_flags(H, L, C):
    """Vectorized prior-20 swing sweep flags."""
    n = len(C)
    sh = np.full(n, -np.inf); sl = np.full(n, np.inf)
    for k in range(1, 21):
        sh[k:] = np.maximum(sh[k:], H[:-k])
        sl[k:] = np.minimum(sl[k:], L[:-k])
    sw_b = (H > sh) & (C < sh)      # sweep of highs -> bearish
    sw_u = (L < sl) & (C > sl)      # sweep of lows -> bullish
    sw_b[:20] = False; sw_u[:20] = False
    return sw_b, sw_u


def fvg_ifvg_flags(H, L, C):
    """FVG formation + inversion flags. inv_bear[k]=True when a bullish FVG
    (L[j] > H[j-2]) is closed through (close < H[j-2]) within 20 bars."""
    n = len(C)
    inv_bear = np.zeros(n, bool); inv_bull = np.zeros(n, bool)
    bull_j = np.where(L[2:] > H[:-2])[0] + 2
    bear_j = np.where(H[2:] < L[:-2])[0] + 2
    for j in bull_j:
        thr = H[j - 2]
        for k in range(j + 1, min(j + 21, n)):
            if C[k] < thr:
                inv_bear[k] = True
                break
    for j in bear_j:
        thr = L[j - 2]
        for k in range(j + 1, min(j + 21, n)):
            if C[k] > thr:
                inv_bull[k] = True
                break
    return inv_bear, inv_bull


def window_any(flag, w=12):
    """True at i if flag true anywhere in bars i-w+1..i."""
    n = len(flag)
    cs = np.concatenate([[0], np.cumsum(flag.astype(np.int64))])
    idx = np.arange(n)
    lo = np.maximum(idx - w + 1, 0)
    return (cs[idx + 1] - cs[lo]) > 0


FEAT = {}
for s in COINS:
    o, h, l, c, v = O[s], H[s], L[s], C[s], V[s]
    pat = patterns_15m(o, h, l, c)
    sw_b, sw_u = sweep_flags(h, l, c)
    inv_bear, inv_bull = fvg_ifvg_flags(h, l, c)
    rsi = rsi_wilder(c, 14)
    ma20 = roll_mean(c, 20); sd20 = roll_std(c, 20)
    pctb = (c - (ma20 - 2 * sd20)) / (4 * sd20)
    sma200 = roll_mean(c, 200)
    run20 = np.full(N, np.nan); run20[20:] = (c[20:] - c[:-20]) / c[:-20]
    mom24 = np.full(N, np.nan); mom24[96:] = (c[96:] - c[:-96]) / c[:-96]
    volmean20 = roll_mean(v, 20)
    volrel = v / volmean20
    # near 20-period swing high/low (within 0.5%)
    hi20 = np.full(N, np.nan); lo20 = np.full(N, np.nan)
    for k in range(20):
        hi20 = np.fmax(hi20, np.concatenate([np.full(k, np.nan), h[:N - k] if k else h]))
        lo20 = np.fmin(lo20, np.concatenate([np.full(k, np.inf), l[:N - k] if k else l]))
    near_hi20 = (hi20 - c) / c <= 0.005
    near_lo20 = (c - lo20) / c <= 0.005
    FEAT[s] = dict(pat=pat, sw_b=sw_b, sw_u=sw_u,
                   sw12_b=window_any(sw_b, 12), sw12_u=window_any(sw_u, 12),
                   inv_bear=inv_bear, inv_bull=inv_bull, rsi=rsi, pctb=pctb,
                   sma200=sma200, run20=run20, mom24=mom24, volrel=volrel,
                   near_hi20=near_hi20, near_lo20=near_lo20)
    print(f'{s} feats: PB={int((pat["ss"] | pat["hangman"]).sum())} '
          f'PU={int((pat["hammer"] | pat["invhammer"] | pat["mornstar"]).sum())} '
          f'swB={int(sw_b.sum())} swU={int(sw_u.sum())} '
          f'invB={int(inv_bear.sum())} invU={int(inv_bull.sum())}', flush=True)
# mom24 decile cutoffs from discovery period (per coin)
MOM_LO, MOM_HI = {}, {}
for s in COINS:
    m = FEAT[s]['mom24'][:SPLIT]
    m = m[~np.isnan(m)]
    MOM_LO[s] = float(np.quantile(m, 0.10))
    MOM_HI[s] = float(np.quantile(m, 0.90))
    print(f'{s} mom24 deciles: lo={MOM_LO[s]*100:.2f}% hi={MOM_HI[s]*100:.2f}%', flush=True)


# =====================================================================
# Slower-timeframe features (4h / daily / monthly) mapped to the 15m grid
# =====================================================================
def monthly_levels_from_daily(daily):
    """Copied from gate_scan.monthly_levels (pure stdlib). daily = list of
    dicts {t,o,h,l,c,v}. Returns [(kind, price, 'YYYY-MM-01')]."""
    months = {}
    for x in sorted(daily, key=lambda y: int(y["t"])):
        dt = datetime.fromtimestamp(int(x["t"]), timezone.utc)
        key = (dt.year, dt.month)
        o, h, l, c, v = float(x["o"]), float(x["h"]), float(x["l"]), float(x["c"]), float(x["v"])
        if key not in months:
            months[key] = {"o": o, "h": h, "l": l, "c": c, "v": v,
                           "date": f"{dt.year}-{dt.month:02d}-01"}
        else:
            m = months[key]
            m["h"] = max(m["h"], h); m["l"] = min(m["l"], l); m["c"] = c; m["v"] += v
    mlist = [months[k] for k in sorted(months)]
    levels = []
    for i in range(1, len(mlist) - 1):
        if mlist[i]["h"] > mlist[i - 1]["h"] and mlist[i]["h"] > mlist[i + 1]["h"]:
            levels.append(("R", float(mlist[i]["h"]), mlist[i]["date"]))
        if mlist[i]["l"] < mlist[i - 1]["l"] and mlist[i]["l"] < mlist[i + 1]["l"]:
            levels.append(("S", float(mlist[i]["l"]), mlist[i]["date"]))
    return levels


def resample_1h_to_daily(T1, O1, H1, L1, C1, V1):
    days = {}
    for i in range(len(T1)):
        dt = datetime.fromtimestamp(T1[i], timezone.utc)
        key = (dt.year, dt.month, dt.day)
        if key not in days:
            days[key] = {"t": int(datetime(dt.year, dt.month, dt.day,
                                           tzinfo=timezone.utc).timestamp()),
                         "o": O1[i], "h": H1[i], "l": L1[i], "c": C1[i], "v": V1[i]}
        else:
            d = days[key]
            d["h"] = max(d["h"], H1[i]); d["l"] = min(d["l"], L1[i])
            d["c"] = C1[i]; d["v"] += V1[i]
    return [days[k] for k in sorted(days)]


def resample_1h_to_4h(T1, O1, H1, L1, C1):
    """UTC-aligned 4h blocks. Returns (end_ts, O, H, L, C) arrays."""
    ends, o, h, l, c = [], [], [], [], []
    cur = None
    for i in range(len(T1)):
        dt = datetime.fromtimestamp(T1[i], timezone.utc)
        block = dt.replace(minute=0, second=0, microsecond=0, hour=(dt.hour // 4) * 4)
        if cur is None or cur[0] != block:
            if cur is not None:
                ends.append(cur[1]); o.append(cur[2]); h.append(cur[3])
                l.append(cur[4]); c.append(cur[5])
            cur = [block, int((block + timedelta(hours=4)).timestamp()),
                   O1[i], H1[i], L1[i], C1[i]]
        else:
            cur[3] = max(cur[3], H1[i]); cur[4] = min(cur[4], L1[i]); cur[5] = C1[i]
    if cur is not None:
        ends.append(cur[1]); o.append(cur[2]); h.append(cur[3]); l.append(cur[4]); c.append(cur[5])
    return (np.array(ends, dtype=np.float64), np.array(o), np.array(h),
            np.array(l), np.array(c))


# --- per-coin slow features ---
SLOW = {}
T15_close = T['BTC'] + 900.0  # close time of each aligned 15m bar (all coins share stamps)
for s in COINS:
    t1, o1, h1, l1, c1, v1 = T1[s], O1[s], H1[s], L1[s], C1[s], V1[s]
    daily = resample_1h_to_daily(t1, o1, h1, l1, c1, v1)
    d_t = np.array([d["t"] for d in daily], dtype=np.float64)
    d_o = np.array([d["o"] for d in daily]); d_h = np.array([d["h"] for d in daily])
    d_l = np.array([d["l"] for d in daily]); d_c = np.array([d["c"] for d in daily])
    d_v = np.array([d["v"] for d in daily])
    d_rng = d_h - d_l
    d_ret = np.full(len(daily), np.nan)
    d_ret[1:] = d_c[1:] / d_c[:-1] - 1
    # day index for each 15m bar (UTC date)
    day_ord = np.array([datetime.fromtimestamp(t, timezone.utc).toordinal() for t in T[s]])
    d_ord = np.array([datetime.fromtimestamp(t, timezone.utc).toordinal() for t in d_t])
    day_pos = np.searchsorted(d_ord, day_ord)  # daily index of the bar's own day
    prior = np.maximum(day_pos - 1, 0)
    has_prior = day_pos >= 1
    day3 = np.zeros(N, bool); day3_up = np.zeros(N, bool); day3_dn = np.zeros(N, bool)
    nr7 = np.zeros(N, bool)
    for i in range(N):
        k = prior[i]
        if not has_prior[i] or np.isnan(d_ret[k]):
            continue
        day3[i] = abs(d_ret[k]) >= 0.03
        day3_up[i] = d_ret[k] >= 0.03
        day3_dn[i] = d_ret[k] <= -0.03
        if k >= 6:
            nr7[i] = d_rng[k] <= np.min(d_rng[k - 6:k + 1])
    # volume-spike decile from discovery daily volumes
    split_date_ord = common[SPLIT].toordinal()
    disc_vols = d_v[d_ord < split_date_ord]
    volspike_cut = float(np.quantile(disc_vols, 0.90))
    volspike = np.zeros(N, bool)
    volspike[has_prior] = d_v[prior[has_prior]] >= volspike_cut
    # --- 4h features ---
    e4, o4, h4, l4, c4 = resample_1h_to_4h(t1, o1, h1, l1, c1)
    F4 = len(e4)
    idx4 = np.searchsorted(e4, T15_close, side='right') - 1  # last completed 4h bar
    brk_b4 = np.zeros(F4, bool); brk_u4 = np.zeros(F4, bool)
    for j in range(6, F4):
        brk_u4[j] = c4[j] > np.max(h4[j - 6:j])
        brk_b4[j] = c4[j] < np.min(l4[j - 6:j])
    hi12_4 = np.full(F4, np.nan); lo12_4 = np.full(F4, np.nan)
    for j in range(11, F4):
        hi12_4[j] = np.max(h4[j - 11:j + 1]); lo12_4[j] = np.min(l4[j - 11:j + 1])
    # --- 4h order blocks (v9 def) ---
    bodies4 = np.abs(c4 - o4)
    obs = []  # (kind, lo, hi, created_4h_idx)
    for i in range(2, F4):
        med = float(np.median(bodies4[max(0, i - 20):i]))
        if abs(c4[i] - o4[i]) < 1.2 * med:
            continue
        if c4[i] < l4[i - 1] and c4[i - 1] > o4[i - 1]:
            obs.append(('bear', float(l4[i - 1]), float(h4[i - 1]), i))
        elif c4[i] > h4[i - 1] and c4[i - 1] < o4[i - 1]:
            obs.append(('bull', float(l4[i - 1]), float(h4[i - 1]), i))
    # live intervals in 15m indices: OB created at 4h bar i is known at the
    # close of i; it dies at the first later 4h bar whose close goes through
    # its far edge. Map 4h bars to 15m bars via e4 (end times).
    ob_b15 = np.zeros(N, bool); ob_u15 = np.zeros(N, bool)
    for kind, lo, hi, ci in obs:
        # first 15m bar after the creation bar's close
        start15 = int(np.searchsorted(T[s], e4[ci], side='left'))
        # mitigation: first 4h bar j>ci with close through far edge
        end4 = F4
        if kind == 'bear':
            thr = np.where(c4[ci + 1:] > hi)[0]
            if len(thr):
                end4 = ci + 1 + int(thr[0])
            end15 = int(np.searchsorted(T[s], e4[end4] if end4 < F4 else T[s][-1] + 900, side='left')) if end4 < F4 else N
            seg = slice(start15, min(end15, N))
            ob_b15[seg] |= ((lo - C[s][seg]) / C[s][seg] <= 0.01) & (hi >= C[s][seg])
        else:
            thr = np.where(c4[ci + 1:] < lo)[0]
            if len(thr):
                end4 = ci + 1 + int(thr[0])
            end15 = int(np.searchsorted(T[s], e4[end4] if end4 < F4 else T[s][-1] + 900, side='left')) if end4 < F4 else N
            seg = slice(start15, min(end15, N))
            ob_u15[seg] |= ((C[s][seg] - hi) / C[s][seg] <= 0.01) & (lo <= C[s][seg])
    # --- monthly anchor (scanner rule, vectorized per level) ---
    levels = monthly_levels_from_daily(daily)
    N_h = np.full(N, 1000.0)
    kind_arr = np.full(N, '', dtype='<U1')  # 'R' / 'S' / ''
    lvl_arr = np.full(N, np.nan)
    for kind, lvl, mdate in levels:
        y, m = int(mdate[:4]), int(mdate[5:7])
        # usable from the start of month M+2
        am, ay = m + 2, y
        while am > 12:
            am -= 12; ay += 1
        avail = datetime(ay, am, 1, tzinfo=timezone.utc).timestamp()
        ai = int(np.searchsorted(T[s], avail, side='left'))
        if ai >= N:
            continue
        touch = (L[s] <= lvl * 1.0035) & (H[s] >= lvl * 0.9965)
        touch[:ai] = False
        last = np.maximum.accumulate(np.where(touch, np.arange(N), -1))
        nh = np.where(last >= 0, (np.arange(N) - last) * 0.25, 1000.0)
        upd = nh < N_h
        N_h[upd] = nh[upd]
        kind_arr[upd] = kind
        lvl_arr[upd] = lvl
    N_h = np.minimum(N_h, 1000.0)
    has_anchor = kind_arr != ''
    bias = np.full(N, 'NEUTRAL', dtype='<U7')
    long_b = ((kind_arr == 'S') & (C[s] >= lvl_arr)) | ((kind_arr == 'R') & (C[s] > lvl_arr))
    short_b = has_anchor & ~long_b
    bias[long_b] = 'LONG'; bias[short_b] = 'SHORT'
    # --- vol regime: mean |1h ret| last 24h, top quartile (discovery) ---
    r1 = np.abs(np.diff(c1) / c1[:-1])
    r1 = np.concatenate([[np.nan], r1])
    vol24_1h = roll_mean(np.nan_to_num(r1, nan=0.0), 24)
    idx1 = np.searchsorted(t1 + 3600.0, T15_close, side='right') - 1
    idx1 = np.clip(idx1, 0, len(t1) - 1)
    vol24_15 = vol24_1h[idx1]
    disc_v = vol24_15[:SPLIT]
    volreg_cut = float(np.nanquantile(disc_v[~np.isnan(disc_v)], 0.75))
    volreg = (~np.isnan(vol24_15)) & (vol24_15 >= volreg_cut)
    # --- WIB hour of bar close ---
    wib_hour = np.array([(datetime.fromtimestamp(t, timezone.utc) + timedelta(hours=7)).hour
                         for t in T15_close])
    SLOW[s] = dict(day3=day3, day3_up=day3_up, day3_dn=day3_dn, nr7=nr7,
                   volspike=volspike, volspike_cut=volspike_cut,
                   idx4=idx4, brk_b4=brk_b4, brk_u4=brk_u4,
                   hi12_4=hi12_4, lo12_4=lo12_4, ob_b15=ob_b15, ob_u15=ob_u15,
                   N_h=N_h, kind_arr=kind_arr, lvl_arr=lvl_arr,
                   has_anchor=has_anchor, bias=bias, volreg=volreg,
                   volreg_cut=volreg_cut, wib_hour=wib_hour, n_levels=len(levels),
                   n_obs=len(obs))
    print(f'{s} slow: levels={len(levels)} obs={len(obs)} '
          f'fresh(N<=24h)={int((N_h <= 24).sum())} '
          f'bias LONG={int((bias == "LONG").sum())} SHORT={int((bias == "SHORT").sum())} '
          f'volreg={int(volreg.sum())} day3={int(day3.sum())} nr7={int(nr7.sum())}', flush=True)


# =====================================================================
# Race outcomes (+1.5% before -1% over next 24h) + base rates
# =====================================================================
VALID = np.zeros(N, bool)
VALID[200:N - 96] = True  # enough history + full 24h outcome window
INF = 999


def race_outcomes(O, H, L, C):
    n = len(C)
    tpL = C * 1.015; slL = C * 0.99
    tpS = C * 0.985; slS = C * 1.01
    idx_tpL = np.full(n, INF); idx_slL = np.full(n, INF)
    idx_tpS = np.full(n, INF); idx_slS = np.full(n, INF)
    for k in range(1, 97):
        m = n - k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= tpL[:m]
        idx_tpL[hit & (idx_tpL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= slL[:m]
        idx_slL[hit & (idx_slL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= tpS[:m]
        idx_tpS[hit & (idx_tpS == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= slS[:m]
        idx_slS[hit & (idx_slS == INF)] = k
    # same-bar tie: nearer level (to the bar's open) deemed touched first
    jL = np.arange(n) + np.where(idx_tpL == INF, 0, idx_tpL)
    jL = np.clip(jL, 0, n - 1)
    tieL = (idx_tpL != INF) & (idx_tpL == idx_slL)
    tp_firstL = np.abs(O[jL] - tpL) < np.abs(O[jL] - slL)
    jS = np.arange(n) + np.where(idx_tpS == INF, 0, idx_tpS)
    jS = np.clip(jS, 0, n - 1)
    tieS = (idx_tpS != INF) & (idx_tpS == idx_slS)
    tp_firstS = np.abs(O[jS] - tpS) < np.abs(O[jS] - slS)
    winL = (idx_tpL < idx_slL) | (tieL & tp_firstL)
    winS = (idx_tpS < idx_slS) | (tieS & tp_firstS)
    toL = (idx_tpL == INF) & (idx_slL == INF)
    toS = (idx_tpS == INF) & (idx_slS == INF)
    up24 = np.zeros(n, bool); dn24 = np.zeros(n, bool)
    up24[:n - 96] = C[96:] > C[:n - 96]
    dn24[:n - 96] = C[96:] < C[:n - 96]
    return dict(winL=winL, winS=winS, toL=toL, toS=toS, up24=up24, dn24=dn24)


RACE = {}
for s in COINS:
    RACE[s] = race_outcomes(O[s], H[s], L[s], C[s])
    r = RACE[s]
    print(f'{s} base (VALID bars): LONG race win {r["winL"][VALID].mean()*100:.1f}% '
          f'SHORT race win {r["winS"][VALID].mean()*100:.1f}% '
          f'24h up {r["up24"][VALID].mean()*100:.1f}% '
          f'timeout L {r["toL"][VALID].mean()*100:.1f}% / S {r["toS"][VALID].mean()*100:.1f}%', flush=True)

# pooled base rates
_bl = np.concatenate([RACE[s]['winL'][VALID] for s in COINS])
_bs = np.concatenate([RACE[s]['winS'][VALID] for s in COINS])
_bu = np.concatenate([RACE[s]['up24'][VALID] for s in COINS])
BASE = dict(long_race=float(_bl.mean()), long_race_n=int(len(_bl)),
            short_race=float(_bs.mean()), short_race_n=int(len(_bs)),
            dir_up=float(_bu.mean()), dir_n=int(len(_bu)))
print(f'POOLED BASE: LONG race {BASE["long_race"]*100:.1f}% (n={BASE["long_race_n"]}) | '
      f'SHORT race {BASE["short_race"]*100:.1f}% (n={BASE["short_race_n"]}) | '
      f'24h up {BASE["dir_up"]*100:.1f}%', flush=True)

# =====================================================================
# Atomic flags per coin (mapped to the 15m grid)
# =====================================================================
AT = {}
for s in COINS:
    f = FEAT[s]; sl = SLOW[s]
    idx4c = np.clip(sl['idx4'], 0, len(sl['brk_b4']) - 1)
    idx4ok = sl['idx4'] >= 0
    brk_b = np.zeros(N, bool); brk_u = np.zeros(N, bool)
    brk_b[idx4ok] = sl['brk_b4'][idx4c[idx4ok]]
    brk_u[idx4ok] = sl['brk_u4'][idx4c[idx4ok]]
    hi12 = np.full(N, np.nan); lo12 = np.full(N, np.nan)
    hi12[idx4ok] = sl['hi12_4'][idx4c[idx4ok]]
    lo12[idx4ok] = sl['lo12_4'][idx4c[idx4ok]]
    # htf: price within 0.5% of the level (either side of it counts as "near")
    htf_b = (~np.isnan(hi12)) & (np.abs(C[s] - hi12) / C[s] <= 0.005)
    htf_u = (~np.isnan(lo12)) & (np.abs(C[s] - lo12) / C[s] <= 0.005)
    AT[s] = dict(
        PB=(f['pat']['ss'] | f['pat']['hangman']),
        PU=(f['pat']['hammer'] | f['pat']['invhammer'] | f['pat']['mornstar']),
        RSI_B=f['rsi'] > 70, RSI_U=f['rsi'] < 30, RSI_HI=f['rsi'] > 60,
        PCTB_B=f['pctb'] > 0.95, PCTB_U=f['pctb'] < 0.05,
        RUN_B=f['run20'] > 0.02, RUN_U=f['run20'] < -0.02,
        VOLREL=f['volrel'] > 1.5,
        SW_B=f['sw_b'], SW_U=f['sw_u'], SW12_B=f['sw12_b'], SW12_U=f['sw12_u'],
        IFVG_B=f['inv_bear'], IFVG_U=f['inv_bull'],
        HTF_B=htf_b, HTF_U=htf_u,
        FRESH=sl['N_h'] <= 24,
        BIAS_B=sl['bias'] == 'SHORT', BIAS_U=sl['bias'] == 'LONG',
        BRK_B=brk_b, BRK_U=brk_u,
        NEAR_B=f['near_hi20'], NEAR_U=f['near_lo20'],
        VOLREG=sl['volreg'], VOLSPIKE=sl['volspike'],
        SMA_B=C[s] < f['sma200'], SMA_U=C[s] > f['sma200'],
        MOMREV_B=f['mom24'] >= MOM_HI[s], MOMREV_U=f['mom24'] <= MOM_LO[s],
        DAY3=sl['day3'], DAY3_UP=sl['day3_up'], DAY3_DN=sl['day3_dn'],
        NR7=sl['nr7'], HOUR_PEAK=np.isin(sl['wib_hour'], [21, 22]),
        OB_B=sl['ob_b15'], OB_U=sl['ob_u15'],
    )

# =====================================================================
# =====================================================================
# TRIGGER-BIGMOVE: P(big move >= threshold in the TRIGGER direction)
# User's idea: when a set of 3-4 conditions all align in ONE direction,
# does price have a higher chance of a BIG move in that direction over
# the next 1-2h or up to 24h? Different from combo-30 (direction-right
# and the +1.5%/-1% race) — this batch tests the conditional probability
# of a big move in the trigger's direction.
#
# DESIGN (fixed BEFORE testing):
# - Event grid: same aligned 15m bars as combo-30 (N bars, SPLIT 70/30).
# - Each trigger = conjunction of 3-4 conditions from AT[s], all aligned
#   in ONE direction (long triggers and short triggers separate).
# - Events deduped: after a trigger fires for a coin, the next 96 bars
#   (24h) are skipped for that coin+trigger, so outcome windows never
#   overlap. Raw fire count (no dedupe) is reported separately as the
#   scan-viability frequency.
# - OUTCOMES per event (from the trigger bar's close): directional return
#   r_dir = C[i+h]/C[i]-1 for LONG, -(C[i+h]/C[i]-1) for SHORT, at
#   horizons 1h (4 bars), 2h (8), 24h (96). P(r_dir >= thr) for
#   thr = 2%, 3%, 5%; mean and median r_dir. PRIMARY headline: 24h >=3%.
# - BASE RATES: same quantities unconditionally over all VALID bars, per
#   direction / horizon / threshold / period. A trigger "works" only if it
#   beats its own-direction base on the HOLDOUT.
# - n>=100 per period cell to headline a rate; smaller cells are shown
#   with n and flagged as insufficient.
# =====================================================================
OUT = '/home/hatch/workspace/gate-scanner/research/trigger-bigmove'
os.makedirs(OUT, exist_ok=True)

HORIZONS = {'1h': 4, '2h': 8, '24h': 96}
THRESHOLDS = [0.02, 0.03, 0.05]
N_MONTHS = (common[-1] - common[0]).days / 30.44  # ~26.3

FWD = {}
for s in COINS:
    c = C[s]
    FWD[s] = {}
    for name, k in HORIZONS.items():
        r = np.full(N, np.nan)
        r[:N - k] = c[k:] / c[:N - k] - 1.0
        FWD[s][name] = r

# --- base rates: P(directional move >= thr), per horizon/threshold/direction/period ---
PERIODS = {'disc': lambda i: i < SPLIT, 'hold': lambda i: i >= SPLIT, 'pool': lambda i: True}
BASE_BIG = {}
for hname in HORIZONS:
    for thr in THRESHOLDS:
        for dname, is_short in (('LONG', False), ('SHORT', True)):
            for pname, psel in PERIODS.items():
                vals = []
                for s in COINS:
                    r = FWD[s][hname]
                    m = VALID & np.array([psel(i) for i in range(N)])
                    rr = r[m]
                    rr = rr[~np.isnan(rr)]
                    vals.append((-rr if is_short else rr) >= thr)
                v = np.concatenate(vals)
                p = float(v.mean()); n = int(len(v))
                BASE_BIG[(hname, thr, dname, pname)] = dict(p=p, n=n, ci=list(wilson(p, n)))
        # either-direction base (magnitude)
        for pname, psel in PERIODS.items():
            vals = []
            for s in COINS:
                r = FWD[s][hname]
                m = VALID & np.array([psel(i) for i in range(N)])
                rr = r[m]
                rr = rr[~np.isnan(rr)]
                vals.append(np.abs(rr) >= thr)
            v = np.concatenate(vals)
            p = float(v.mean()); n = int(len(v))
            BASE_BIG[(hname, thr, 'EITHER', pname)] = dict(p=p, n=n, ci=list(wilson(p, n)))

print('BASE RATES (pooled, VALID bars):', flush=True)
for hname in HORIZONS:
    for thr in THRESHOLDS:
        print(f"  {hname} >={thr*100:.0f}%: LONG {BASE_BIG[(hname, thr, 'LONG', 'pool')]['p']*100:.1f}% | "
              f"SHORT {BASE_BIG[(hname, thr, 'SHORT', 'pool')]['p']*100:.1f}% | "
              f"EITHER {BASE_BIG[(hname, thr, 'EITHER', 'pool')]['p']*100:.1f}%", flush=True)

# =====================================================================
# THE 20 TRIGGERS (each 3-4 conditions, one direction)
# =====================================================================
# (mask_fn, is_short, label, prior-evidence justification)
TRIG = {
 # --- LONG ---
 'T01': (lambda a: a['FRESH'] & a['BIAS_U'] & a['PU'], False,
         'fresh anchor + bias LONG + bullish pattern',
         'scanner logic + fresh anchor (fresh 53.6% hit, bias alone 50.5%)'),
 'T02': (lambda a: a['SW12_U'] & a['HTF_U'] & a['VOLREG'], False,
         'sweep low + HTF swing low + hot vol',
         'sweep+HTF best single part 54.0% dir; hot vol = magnitude input'),
 'T03': (lambda a: a['MOMREV_U'] & a['RSI_U'] & a['VOLREG'], False,
         'mom-reversal (bottom-decile 24h) + RSI<30 + hot vol',
         'top-decile momentum reverses (44.8% up); RSI extremes mark vol'),
 'T04': (lambda a: a['PU'] & a['PCTB_U'] & a['VOLSPIKE'], False,
         'bullish pattern + %B<0.05 + volume-spike day',
         'pattern+%B+near-level was most robust combo (63.1% holdout dir)'),
 'T05': (lambda a: a['BRK_U'] & a['SW_U'] & a['RSI_U'], False,
         '4h structure break up + sweep low + RSI<30',
         'break + sweep-against fade structure; exhaustion on the dip'),
 'T06': (lambda a: a['DAY3_DN'] & a['VOLREG'] & a['PU'], False,
         'prior day <=-3% + hot vol + bullish pattern',
         'after -3% day next day up only 46.1% — fade needs the pattern'),
 'T07': (lambda a: a['SW_U'] & a['FRESH'] & a['VOLREG'], False,
         'sweep low + fresh anchor + hot vol',
         'combo-30 H29: 42.1% holdout race — sweep+fresh+hot'),
 'T08': (lambda a: a['FRESH'] & a['BIAS_U'] & a['RSI_U'], False,
         'fresh anchor + bias LONG + RSI<30',
         'fresh anchor + exhaustion in the bias direction'),
 'T09': (lambda a: a['NR7'] & a['PU'] & a['VOLREG'], False,
         'NR7 compression day + bullish pattern + hot vol',
         'NR7 alone marks quiet (14.2% big) — pattern+vol is the test'),
 'T10': (lambda a: a['PU'] & a['SMA_U'] & a['VOLREG'] & a['VOLREL'], False,
         'bullish pattern + above SMA200 + hot vol + climax volume (4)',
         'pattern+regime+hot market was H26, best holdout race 45.1%'),
 # --- SHORT ---
 'T11': (lambda a: a['FRESH'] & a['BIAS_B'] & a['PB'], True,
         'fresh anchor + bias SHORT + bearish pattern',
         'mirror of T01 — scanner logic + fresh anchor, short side'),
 'T12': (lambda a: a['SW12_B'] & a['HTF_B'] & a['VOLREG'], True,
         'sweep high + HTF swing high + hot vol',
         'mirror of T02 — sweep+HTF+hot vol'),
 'T13': (lambda a: a['MOMREV_B'] & a['RSI_B'] & a['VOLREG'], True,
         'mom-reversal (top-decile 24h) + RSI>70 + hot vol',
         'mirror of T03 — fade the extended move'),
 'T14': (lambda a: a['PB'] & a['PCTB_B'] & a['VOLSPIKE'], True,
         'bearish pattern + %B>0.95 + volume-spike day',
         'mirror of T04'),
 'T15': (lambda a: a['BRK_B'] & a['SW_B'] & a['RSI_B'], True,
         '4h structure break down + sweep high + RSI>70',
         'mirror of T05'),
 'T16': (lambda a: a['DAY3_UP'] & a['VOLREG'] & a['PB'], True,
         'prior day >=+3% + hot vol + bearish pattern',
         'after +3% day next day up 45.9% — fade needs the pattern'),
 'T17': (lambda a: a['SW_B'] & a['FRESH'] & a['VOLREG'], True,
         'sweep high + fresh anchor + hot vol',
         'mirror of T07'),
 'T18': (lambda a: a['FRESH'] & a['BIAS_B'] & a['RSI_B'], True,
         'fresh anchor + bias SHORT + RSI>70',
         'mirror of T08'),
 'T19': (lambda a: a['NR7'] & a['PB'] & a['VOLREG'], True,
         'NR7 compression day + bearish pattern + hot vol',
         'mirror of T09'),
 'T20': (lambda a: a['PB'] & a['SMA_B'] & a['VOLREG'] & a['VOLREL'], True,
         'bearish pattern + below SMA200 + hot vol + climax volume (4)',
         'mirror of T10'),
}


def collect_events(mask_fn, is_short):
    """Returns (deduped events [(coin, idx)], raw_fire_count_all_bars).
    Dedupe: 96-bar (24h) gap per coin after a taken event."""
    events = []
    raw = 0
    for s in COINS:
        m = mask_fn(AT[s])
        raw += int(m.sum())
        idxs = np.where(m & VALID)[0]
        last_taken = -10**9
        for i in idxs:
            if i - last_taken >= 96:
                events.append((s, int(i)))
                last_taken = int(i)
    return events, raw


def eval_trigger(events, is_short):
    """Per-period big-move stats for deduped events."""
    out = {}
    for pname, psel in PERIODS.items():
        ev = [(c, i) for (c, i) in events if psel(i)]
        n = len(ev)
        d = dict(n=n, n_short=int(is_short) * n, n_long=int(not is_short) * n)
        # distinct coin-days (dedupe gap >= 24h, so expect == n; verify)
        days = set()
        for c, i in ev:
            days.add((c, datetime.fromtimestamp(T[c][i], timezone.utc).date()))
        d['n_days'] = len(days)
        for hname in HORIZONS:
            for thr in THRESHOLDS:
                hits = 0
                for c, i in ev:
                    r = FWD[c][hname][i]
                    if np.isnan(r):
                        continue
                    rd = -r if is_short else r
                    hits += int(rd >= thr)
                p = hits / n if n else None
                d[f'p_{hname}_{int(thr*100)}'] = p
                d[f'ci_{hname}_{int(thr*100)}'] = list(wilson(p, n)) if p is not None else [None, None]
            # mean / median directional move at this horizon
            rs = []
            for c, i in ev:
                r = FWD[c][hname][i]
                if not np.isnan(r):
                    rs.append(-r if is_short else r)
            rs = np.array(rs)
            d[f'mean_{hname}'] = float(np.mean(rs)) if len(rs) else None
            d[f'median_{hname}'] = float(np.median(rs)) if len(rs) else None
        out[pname] = d
    return out


RESULTS = {}
EVENTS = {}
FREQ = {}
for tid, (mfn, is_short, label, why) in TRIG.items():
    events, raw = collect_events(mfn, is_short)
    RESULTS[tid] = eval_trigger(events, is_short)
    EVENTS[tid] = [[c, int(i)] for (c, i) in events]
    FREQ[tid] = dict(raw_bars=int(raw),
                     per_coin_per_month=float(raw) / len(COINS) / N_MONTHS,
                     dedup_events=len(events),
                     dedup_per_coin_per_month=float(len(events)) / len(COINS) / N_MONTHS)
    hh = RESULTS[tid]['hold']; dd = RESULTS[tid]['disc']; pp = RESULTS[tid]['pool']
    base24 = BASE_BIG[('24h', 0.03, 'SHORT' if is_short else 'LONG', 'hold')]
    lift = (hh['p_24h_3'] - base24['p']) * 100 if hh['p_24h_3'] is not None else float('nan')
    print(f"{tid} {'SHORT' if is_short else 'LONG '} {label}: "
          f"raw={raw} ({FREQ[tid]['per_coin_per_month']:.2f}/coin/mo) dedup={len(events)} | "
          f"24h>=3% disc={dd['p_24h_3']*100 if dd['p_24h_3'] is not None else float('nan'):.1f}% (n={dd['n']}) "
          f"hold={hh['p_24h_3']*100 if hh['p_24h_3'] is not None else float('nan'):.1f}% (n={hh['n']}) "
          f"pool={pp['p_24h_3']*100 if pp['p_24h_3'] is not None else float('nan'):.1f}% (n={pp['n']}) "
          f"| holdout lift vs base {base24['p']*100:.1f}%: {lift:+.1f}pp", flush=True)

json.dump(dict(base_big={f'{k[0]}|{k[1]}|{k[2]}|{k[3]}': v for k, v in BASE_BIG.items()},
               results=RESULTS, events=EVENTS, freq=FREQ,
               triggers={tid: dict(label=v[2], is_short=v[1], why=v[3]) for tid, v in TRIG.items()},
               split_idx=SPLIT, split_utc=common[SPLIT].isoformat(), n_bars=N,
               n_months=N_MONTHS),
          open(f'{OUT}/trigger_results.json', 'w'), indent=1)
print('saved trigger_results.json', flush=True)
