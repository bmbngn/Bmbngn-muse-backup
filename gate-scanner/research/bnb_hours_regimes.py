"""Tests 5 and 6 — Binance BTC candle research batch.
Test 5: entry-hour edge for a 1h 20-period breakout signal, next-24h +1.5% before -1%.
Test 6: regime split (1h close vs 200-period SMA) for shooting star, bearish
engulfing, and the FULL IFVG+sweep+HTF setup (definitions reused from /tmp/btc_ifvg.py).
Data: BNBUSDT spot, 15m (76,896) and 1h (19,224), 16 Sep 2024 - 25 Nov 2026.
All times WIB (UTC+7). Timestamp normalisation: >=1e14 -> /1e6 (microseconds) else /1e3.
"""
import csv, io, zipfile, glob, math, bisect
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)

def load(pattern):
    out = []
    for fn in sorted(glob.glob(pattern)):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            out.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
    out.sort()
    return out

c15 = load('/home/hatch/workspace/gate-scanner/research/data/bnb_klines15/*.zip')
c1h = load('/home/hatch/workspace/gate-scanner/research/data/bnb_klines1h/*.zip')
print(f'15m candles: {len(c15)}  {c15[0][0]} -> {c15[-1][0]}')
print(f'1h  candles: {len(c1h)}  {c1h[0][0]} -> {c1h[-1][0]}')

def se(p, n):
    return math.sqrt(p * (1 - p) / n) if n else float('nan')

# =====================================================================
# TEST 5 — entry-hour edge, 1h breakout signal
# =====================================================================
T1 = [c[0] for c in c1h]
O1 = [c[1] for c in c1h]
H1 = [c[2] for c in c1h]
L1 = [c[3] for c in c1h]
C1 = [c[4] for c in c1h]
N1 = len(c1h)

# Signal at close of candle i (i>=20): long if C[i] > max high of prior 20 candles
# (i-20..i-1), short if C[i] < min low of prior 20. Entry hour = WIB hour of the
# signal candle's CLOSE (= open hour + 1), i.e. the hour the scanner/trader acts.
# Outcome over next 24 1h candles: reach +1.5% in signal direction before -1%
# against, using candle highs/lows. Both touched in the same candle = ambiguous,
# counted as a MISS (order inside the candle is unknowable) and tallied separately.
events5 = []  # (idx, dir +1 long/-1 short, entry_close_hour_wib, hit, ambiguous)
for i in range(20, N1 - 24):
    hi20 = max(H1[i - 20:i])
    lo20 = min(L1[i - 20:i])
    d = 0
    if C1[i] > hi20:
        d = 1
    elif C1[i] < lo20:
        d = -1
    if d == 0:
        continue
    ref = C1[i]
    tgt = ref * 1.015 if d == 1 else ref * 0.985
    stp = ref * 0.99 if d == 1 else ref * 1.01
    hit, amb = False, False
    for m in range(i + 1, i + 25):
        t_touch = (H1[m] >= tgt) if d == 1 else (L1[m] <= tgt)
        s_touch = (L1[m] <= stp) if d == 1 else (H1[m] >= stp)
        if t_touch and s_touch:
            amb = True
            break
        if t_touch:
            hit = True
            break
        if s_touch:
            break
    close_hour = (T1[i] + timedelta(hours=1)).astimezone(WIB).hour
    events5.append((i, d, close_hour, hit, amb))

n5 = len(events5)
hits5 = sum(1 for e in events5 if e[3])
amb5 = sum(1 for e in events5 if e[4])
print(f'\n=== TEST 5 ===\nall signals n={n5} hit={hits5/n5*100:.1f}% ambiguous(same-candle both touch)={amb5}')
longs = [e for e in events5 if e[1] == 1]
shorts = [e for e in events5 if e[1] == -1]
print(f'long n={len(longs)} hit={sum(e[3] for e in longs)/len(longs)*100:.1f}% | '
      f'short n={len(shorts)} hit={sum(e[3] for e in shorts)/len(shorts)*100:.1f}%')

# Deduplicated sensitivity: first signal per direction per 24h window
ded = []
last = {}
for e in events5:
    k = e[1]
    if k in last and e[0] - last[k] < 24:
        continue
    last[k] = e[0]
    ded.append(e)
print(f'deduped (24h gap, per direction) n={len(ded)} hit={sum(e[3] for e in ded)/len(ded)*100:.1f}%')

print(f'\n{"hour(WIB close)":>16s} {"n":>5s} {"hit%":>6s} {"SE pp":>6s}  95% CI')
overall = hits5 / n5
by_hour = {}
for h in range(24):
    sel = [e for e in events5 if e[2] == h]
    by_hour[h] = sel
    if sel:
        p = sum(e[3] for e in sel) / len(sel)
        s = se(p, len(sel)) * 100
        print(f'{h:>16d} {len(sel):5d} {p*100:6.1f} {s:6.1f}  [{max(0,p-1.96*se(p,len(sel)))*100:.1f}, {min(1,p+1.96*se(p,len(sel)))*100:.1f}]')
    else:
        print(f'{h:>16d} {0:5d}    -')

# z-test vs overall for 21:00 and 22:00
for h in (21, 22):
    sel = by_hour[h]
    p = sum(e[3] for e in sel) / len(sel)
    # two-proportion z vs all other hours
    rest = [e for e in events5 if e[2] != h]
    pr = sum(e[3] for e in rest) / len(rest)
    pooled = (sum(e[3] for e in sel) + sum(e[3] for e in rest)) / (len(sel) + len(rest))
    z = (p - pr) / math.sqrt(pooled * (1 - pooled) * (1 / len(sel) + 1 / len(rest)))
    print(f'hour {h:02d}: n={len(sel)} hit={p*100:.1f}% vs rest {pr*100:.1f}%  z={z:+.2f} (two-sided p~{2*(1-0.5*(1+math.erf(abs(z)/math.sqrt(2)))):.3f})')

# Split-sample first 70% vs last 30% for 21:00 / 22:00 (split on 1h index)
split1 = int(N1 * 0.7)
print(f'\nSplit-sample (first 70% of 1h candles vs last 30%, split idx {split1}):')
for h in (21, 22):
    for lab, sel in (('first70', [e for e in by_hour[h] if e[0] < split1]),
                     ('last30 ', [e for e in by_hour[h] if e[0] >= split1])):
        if sel:
            p = sum(e[3] for e in sel) / len(sel)
            print(f'  hour {h:02d} {lab}: n={len(sel)} hit={p*100:.1f}% (SE {se(p,len(sel))*100:.1f}pp)')
        else:
            print(f'  hour {h:02d} {lab}: n=0')
# overall split too
for lab, sel in (('first70', [e for e in events5 if e[0] < split1]),
                 ('last30 ', [e for e in events5 if e[0] >= split1])):
    p = sum(e[3] for e in sel) / len(sel)
    print(f'  ALL {lab}: n={len(sel)} hit={p*100:.1f}%')

# =====================================================================
# TEST 6 — regime split for reversal patterns
# Regime: 1h close above vs below its 200-period SIMPLE MA on 1h closes.
# For a 15m candle at time t, regime uses the last COMPLETED 1h candle (close
# time <= t): close vs SMA200 of 1h closes ending at that candle. Causal.
# =====================================================================
T15 = [c[0] for c in c15]
O15 = [c[1] for c in c15]
H15 = [c[2] for c in c15]
L15 = [c[3] for c in c15]
C15 = [c[4] for c in c15]
N15 = len(c15)

# SMA200 on 1h closes
sma200 = [None] * N1
run = 0.0
for i in range(N1):
    run += C1[i]
    if i >= 200:
        run -= C1[i - 200]
    if i >= 199:
        sma200[i] = run / 200

# 1h candle close times (open + 1h); bisect to find last completed 1h candle at t
close_times = [t + timedelta(hours=1) for t in T1]
def regime_at(t):
    """+1 above SMA200, -1 below, 0 unknown (not enough 1h history)."""
    j = bisect.bisect_right(close_times, t) - 1
    if j < 199 or sma200[j] is None:
        return 0
    return 1 if C1[j] > sma200[j] else -1

regime = [regime_at(t) for t in T15]
n_up = sum(1 for r in regime if r == 1)
n_dn = sum(1 for r in regime if r == -1)
print(f'\n=== TEST 6 ===\nRegime (1h close vs SMA200): 15m candles above={n_up} ({n_up/N15*100:.1f}%), '
      f'below={n_dn} ({n_dn/N15*100:.1f}%), unknown={N15-n_up-n_dn}')

def shape15(i):
    o, h, l, c = O15[i], H15[i], L15[i], C15[i]
    body = abs(c - o)
    rng = h - l
    return body, rng, h - max(o, c), min(o, c) - l

def trend_up15(i):
    return i >= 6 and C15[i - 1] > C15[i - 6]

def is_shooting(i):
    body, rng, upper, lower = shape15(i)
    return rng > 0 and upper >= 2 * max(body, 1e-9) and lower <= body and body <= rng / 3 and trend_up15(i)

def is_bear_engulf(i):
    return i >= 1 and C15[i - 1] > O15[i - 1] and C15[i] < O15[i] \
        and O15[i] >= C15[i - 1] and C15[i] <= O15[i - 1]

def report6(name, events):
    """events: list of (idx15, bearish_bool). Outcome: 3h direction (C[i+12] vs C[i])."""
    ev = [(i, b) for i, b in events if i + 12 < N15]
    def rate(sel):
        if not sel:
            return None, 0
        hits = sum(1 for i, b in sel if (C15[i + 12] < C15[i]) == b)
        return hits / len(sel), len(sel)
    tot, n = rate(ev)
    up, nu = rate([(i, b) for i, b in ev if regime[i] == 1])
    dn, nd = rate([(i, b) for i, b in ev if regime[i] == -1])
    print(f'\n{name}: total n={n} dir3h={tot*100:.1f}% (SE {se(tot,n)*100:.1f}pp)')
    for lab, r, nn in (('above SMA200 (uptrend regime)', up, nu), ('below SMA200 (downtrend regime)', dn, nd)):
        print(f'  {lab}: n={nn} dir3h={r*100:.1f}% (SE {se(r,nn)*100:.1f}pp)' if r is not None else f'  {lab}: n=0')
    # split-sample per regime (split on 15m index, first 70% / last 30%)
    sp = int(N15 * 0.7)
    for lab, rg in (('above', 1), ('below', -1)):
        for slab, sel in (('first70', [(i, b) for i, b in ev if regime[i] == rg and i < sp]),
                          ('last30 ', [(i, b) for i, b in ev if regime[i] == rg and i >= sp])):
            r, nn = rate(sel)
            print(f'    {lab} {slab}: n={nn} dir3h={r*100:.1f}% (SE {se(r,nn)*100:.1f}pp)' if r is not None else f'    {lab} {slab}: n=0')

# (a) shooting star (bearish reversal, predicted direction = down)
ss = [(i, True) for i in range(6, N15) if is_shooting(i)]
report6('(a) shooting star (bearish, want down over next 3h)', ss)
# (b) bearish engulfing (predicted direction = down)
be = [(i, True) for i in range(1, N15) if is_bear_engulf(i)]
report6('(b) bearish engulfing (want down over next 3h)', be)

# (c) FULL IFVG + sweep + HTF — definitions copied exactly from /tmp/btc_ifvg.py
# 4h candles (UTC-aligned) from 15m data
four_h = []
cur = None
for i, (t, o, h, l, c) in enumerate(c15):
    block = t.replace(minute=0, second=0, microsecond=0, hour=(t.hour // 4) * 4)
    if cur is None or cur[0] != block:
        if cur is not None:
            four_h.append(cur[1])
        cur = (block, [i, o, h, l, c])
    else:
        cur[1][0] = i
        cur[1][2] = max(cur[1][2], h)
        cur[1][3] = min(cur[1][3], l)
        cur[1][4] = c
if cur is not None:
    four_h.append(cur[1])
four_end = [f[0] for f in four_h]
htf_high = [None] * N15
htf_low = [None] * N15
for i in range(N15):
    j = bisect.bisect_right(four_end, i) - 1
    if j >= 11:
        window = four_h[j - 11:j + 1]
        htf_high[i] = max(f[2] for f in window)
        htf_low[i] = min(f[3] for f in window)

sweep_hi = [False] * N15
sweep_lo = [False] * N15
for i in range(20, N15):
    sh = max(H15[i - 20:i])
    sl = min(L15[i - 20:i])
    if H15[i] > sh and C15[i] < sh:
        sweep_hi[i] = True
    if L15[i] < sl and C15[i] > sl:
        sweep_lo[i] = True

inv_bear = [False] * N15
inv_bull = [False] * N15
for j in range(2, N15):
    if L15[j] > H15[j - 2]:
        for k in range(j + 1, min(j + 21, N15)):
            if C15[k] < H15[j - 2]:
                inv_bear[k] = True
                break
    if H15[j] < L15[j - 2]:
        for k in range(j + 1, min(j + 21, N15)):
            if C15[k] > L15[j - 2]:
                inv_bull[k] = True
                break

def near_htf(k, bearish):
    if bearish:
        return htf_high[k] is not None and abs(C15[k] - htf_high[k]) / C15[k] <= 0.005
    return htf_low[k] is not None and abs(C15[k] - htf_low[k]) / C15[k] <= 0.005

def swept(k, bearish):
    lo, hi = max(0, k - 12), k + 1
    return any(sweep_hi[s] for s in range(lo, hi)) if bearish else any(sweep_lo[s] for s in range(lo, hi))

def is_inv(k, bearish):
    return inv_bear[k] if bearish else inv_bull[k]

# collect with >=12-candle separation per side, exactly as btc_ifvg.py
full_ev = []
last = {'b': -100, 'u': -100}
for k in range(25, N15 - 13):
    for bearish in (True, False):
        if is_inv(k, bearish) and swept(k, bearish) and near_htf(k, bearish):
            key = 'b' if bearish else 'u'
            if k - last[key] < 12:
                continue
            last[key] = k
            full_ev.append((k, bearish))
report6('(c) FULL IFVG + liquidity sweep + HTF level (want predicted dir over next 3h)', full_ev)

# base rates for comparison: unconditional 3h direction after an uptrend / downtrend
up_idx = [i for i in range(6, N15 - 12) if trend_up15(i)]
down_rate = sum(1 for i in up_idx if C15[i + 12] < C15[i]) / len(up_idx)
print(f'\nBASE: after uptrend (C[i-1]>C[i-6]), price down over next 3h: {down_rate*100:.1f}% n={len(up_idx)}')
