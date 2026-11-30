"""Tests 7 (volatility clustering) and 10 (sweep depth vs reversal).
Binance BNBUSDT spot, 16 Sep 2024 - 25 Nov 2026.
1h: /home/hatch/workspace/gate-scanner/research/data/bnb_klines1h/*.zip ; 15m: /home/hatch/workspace/gate-scanner/research/data/bnb_klines15/*.zip.
Timestamp normalisation: if open_time >= 1e14 divide by 1e6 (microseconds) else by 1e3 (ms).
All hour-of-day work in WIB (UTC+7) where relevant; vol tests are hour-agnostic.
"""
import csv, io, zipfile, glob
from datetime import datetime, timezone, timedelta
import numpy as np

WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)

def load(pattern):
    rows = []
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
            rows.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
    rows.sort()
    return rows

h1 = load('/home/hatch/workspace/gate-scanner/research/data/bnb_klines1h/*.zip')
m15 = load('/home/hatch/workspace/gate-scanner/research/data/bnb_klines15/*.zip')
print(f'1h candles: {len(h1)}  range {h1[0][0]} .. {h1[-1][0]}')
print(f'15m candles: {len(m15)}  range {m15[0][0]} .. {m15[-1][0]}')

# ---------------------------------------------------------------- TEST 7
print('\n===== TEST 7 — VOLATILITY CLUSTERING (1h) =====')
O1 = np.array([r[1] for r in h1]); C1 = np.array([r[4] for r in h1])
absret = np.abs(C1 - O1) / O1          # |1h move| as a fraction of open
N1 = len(absret)
med = np.median(absret)
p90 = np.percentile(absret, 90)
print(f'n = {N1} hourly candles')
print(f'median |1h move| = {med*100:.3f}%   90th pct = {p90*100:.3f}%   mean = {absret.mean()*100:.3f}%')

def autocorr(x, lag):
    a, b = x[:-lag], x[lag:]
    return float(np.corrcoef(a, b)[0, 1])

for lag in (1, 2, 3):
    print(f'lag-{lag} autocorr of |1h move|: {autocorr(absret, lag):.3f}')

# After a top-decile |move| hour, is the NEXT hour's |move| above the median?
is_top = absret >= p90
# pairs (i, i+1), both in sample
n_top = int(is_top[:-1].sum())
n_top_next_above = int(((absret[1:] > med) & is_top[:-1]).sum())
print(f'\nTop-decile hours: {n_top} (of {N1-1} with a next hour)')
print(f'  next hour |move| > median: {n_top_next_above}/{n_top} = {n_top_next_above/n_top*100:.1f}%')
print(f'  BASE RATE (unconditional % of hours above median): 50.0% by construction')
# split-sample
split1 = int(N1 * 0.7)
for name, sl in (('first 70%', slice(0, split1)), ('last 30%', slice(split1, N1))):
    a = absret[sl]
    # top-decile threshold kept GLOBAL (whole-sample p90) so the split is comparable
    top = a[:-1] >= p90
    n = int(top.sum())
    hit = int(((a[1:] > med) & top).sum()) if n else 0
    print(f'  {name}: n_top={n}, next-hour above median {hit/n*100:.1f}%' if n else f'  {name}: n=0')
    # also lag-1 autocorr within the split
    print(f'    lag-1 autocorr within split: {autocorr(a, 1):.3f}')

# 24h vol: rolling 24h windows, step 1h. Window sum of |1h moves|.
# High-vol 24h = window sum in top quartile of all rolling windows.
# Next 24h = the following 24 non-overlapping hours. Is IT also top quartile?
w = np.convolve(absret, np.ones(24), mode='valid')   # w[t] = sum of hours t..t+23
q75 = np.percentile(w, 75)
print(f'\nRolling 24h windows: {len(w)}; top-quartile threshold (sum |1h moves|) = {q75*100:.2f}%')
is_high = w >= q75
# pairs: window starting t, next window starting t+24 (non-overlapping)
n_pairs = len(w) - 24
hi = is_high[:n_pairs]
nxt = is_high[24:24 + n_pairs]
n_hi = int(hi.sum())
n_hi_next = int((hi & nxt).sum())
print(f'High-vol 24h windows with a following window: {n_hi} (of {n_pairs} pairs)')
print(f'  next 24h also top-quartile: {n_hi_next}/{n_hi} = {n_hi_next/n_hi*100:.1f}%')
print(f'  BASE RATE (unconditional % of windows in top quartile): 25.0% by construction')
# also: mean next-window sum after high vs after non-high (extra colour, same data)
print(f'  mean next-24h sum after high-vol 24h: {w[24:24+n_pairs][hi].mean()*100:.2f}%  vs after non-high: {w[24:24+n_pairs][~hi].mean()*100:.2f}%')
# split-sample on window starts
splitw = int(len(w) * 0.7)
for name, sl in (('first 70%', slice(0, splitw)), ('last 30%', slice(splitw, len(w)))):
    ww = w[sl]
    hh = ww >= q75          # global threshold again
    # next window must exist within the FULL series: use global arrays restricted to the split range
    idx = np.arange(sl.start, sl.stop)
    valid = idx <= len(w) - 25
    idx = idx[valid]
    hh = is_high[idx]; nn = is_high[idx + 24]
    n = int(hh.sum())
    hit = int((hh & nn).sum()) if n else 0
    print(f'  {name}: n_high={n}, next-24h also high {hit/n*100:.1f}%' if n else f'  {name}: n=0')

# Robustness: non-overlapping 24h blocks (aligned to sample start), step 24h
nb = N1 // 24
blocks = absret[:nb * 24].reshape(nb, 24).sum(axis=1)
bq75 = np.percentile(blocks, 75)
bhi = blocks >= bq75
n_b = int(bhi[:-1].sum())
n_b_next = int((bhi[:-1] & bhi[1:]).sum())
print(f'\n[robustness] Non-overlapping 24h blocks: {nb} blocks; high blocks with a next block: {n_b}')
print(f'  next block also top-quartile: {n_b_next}/{n_b} = {n_b_next/n_b*100:.1f}% (base 25.0%)')
print(f'  mean next-block sum after high: {blocks[1:][bhi[:-1]].mean()*100:.2f}% vs after non-high: {blocks[1:][~bhi[:-1]].mean()*100:.2f}%')

# ---------------------------------------------------------------- TEST 10
print('\n===== TEST 10 — SWEEP DEPTH vs REVERSAL (15m) =====')
T = [r[0] for r in m15]
O = np.array([r[1] for r in m15]); H = np.array([r[2] for r in m15])
L = np.array([r[3] for r in m15]); C = np.array([r[4] for r in m15])
N = len(C)
print(f'n = {N} 15m candles')

# Sweeps exactly as in /tmp/btc_ifvg.py:
#   sweep of highs: H[i] > max(H[i-20:i]) and C[i] < that max
#   sweep of lows:  L[i] < min(L[i-20:i]) and C[i] > that min
# Depth = excess beyond the swing, as % of the swing price.
# Outcome: 3h later = 12 candles. Reversal direction = opposite the sweep.
#   sweep-of-highs -> reversal is DOWN: signed ret = (C[i]-C[i+12])/C[i], hit = C[i+12]<C[i]
#   sweep-of-lows  -> reversal is UP:   signed ret = (C[i+12]-C[i])/C[i], hit = C[i+12]>C[i]
events = []  # (i, side 'hi'/'lo', depth_pct, signed_ret_pct, hit)
for i in range(20, N - 12):
    sh = H[i-20:i].max(); sl = L[i-20:i].min()
    if H[i] > sh and C[i] < sh:
        depth = (H[i] - sh) / sh * 100
        sret = (C[i] - C[i+12]) / C[i] * 100
        events.append((i, 'hi', depth, sret, C[i+12] < C[i]))
    if L[i] < sl and C[i] > sl:
        depth = (sl - L[i]) / sl * 100
        sret = (C[i+12] - C[i]) / C[i] * 100
        events.append((i, 'lo', depth, sret, C[i+12] > C[i]))
print(f'total sweeps: {len(events)}  (hi: {sum(1 for e in events if e[1]=="hi")}, lo: {sum(1 for e in events if e[1]=="lo")})')

# Plain 3h directional base rates (all candles, no sweep)
up3 = (C[12:] > C[:-12]); dn3 = (C[12:] < C[:-12])
print(f'PLAIN 3h base rate: close 12 candles later UP {up3.mean()*100:.1f}%, DOWN {dn3.mean()*100:.1f}% (n={len(up3)})')

def bucket_report(name, evs):
    n = len(evs)
    if n == 0:
        print(f'{name}: n=0'); return
    sret = np.array([e[3] for e in evs]); hit = np.array([e[4] for e in evs])
    split = int(N * 0.7)
    e1 = [e for e in evs if e[0] < split]; e2 = [e for e in evs if e[0] >= split]
    def s(evs_):
        if not evs_:
            return 'n=0'
        sr = np.array([e[3] for e in evs_]); ht = np.array([e[4] for e in evs_])
        return f'n={len(evs_)} mean signed ret {sr.mean():+.3f}% hit {ht.mean()*100:.1f}%'
    print(f'{name}: n={n}  mean signed 3h ret {sret.mean():+.3f}%  hit rate {hit.mean()*100:.1f}%'
          f'  | first70: {s(e1)} | last30: {s(e2)}')

# Base: all sweeps pooled
bucket_report('BASE  all sweeps pooled', events)
bucket_report('BASE  sweep-of-highs only', [e for e in events if e[1] == 'hi'])
bucket_report('BASE  sweep-of-lows only', [e for e in events if e[1] == 'lo'])

print('\n--- by depth bucket (pooled, both directions) ---')
for name, lo_b, hi_b in (('<0.1%', 0.0, 0.1), ('0.1-0.3%', 0.1, 0.3), ('>0.3%', 0.3, 1e9)):
    bucket_report(f'DEPTH {name}', [e for e in events if lo_b <= e[2] < hi_b])

print('\n--- by depth bucket, split by side ---')
for side in ('hi', 'lo'):
    for name, lo_b, hi_b in (('<0.1%', 0.0, 0.1), ('0.1-0.3%', 0.1, 0.3), ('>0.3%', 0.3, 1e9)):
        bucket_report(f'DEPTH {name} sweep-{side}', [e for e in events if e[1] == side and lo_b <= e[2] < hi_b])

# Depth distribution summary
d = np.array([e[2] for e in events])
print(f'\nSweep depth distribution: median {np.median(d):.3f}%  mean {d.mean():.3f}%  '
      f'max {d.max():.3f}%  | <0.1%: {(d<0.1).sum()}  0.1-0.3%: {((d>=0.1)&(d<0.3)).sum()}  >0.3%: {(d>=0.3).sum()}')

# Sensitivity: de-duplicated events (>=12 candles apart per side), pooled buckets
print('\n--- sensitivity: de-duplicated sweeps (>=12 candles apart, per side) ---')
dedup = []
last = {'hi': -100, 'lo': -100}
for e in events:
    if e[0] - last[e[1]] >= 12:
        dedup.append(e); last[e[1]] = e[0]
print(f'dedup sweeps: {len(dedup)}')
bucket_report('DEDUP all sweeps pooled', dedup)
for name, lo_b, hi_b in (('<0.1%', 0.0, 0.1), ('0.1-0.3%', 0.1, 0.3), ('>0.3%', 0.3, 1e9)):
    bucket_report(f'DEDUP {name}', [e for e in dedup if lo_b <= e[2] < hi_b])
