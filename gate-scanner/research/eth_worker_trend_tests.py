"""Tests 3 & 8 — trend/momentum on Binance ETHUSDT 1h candles, 16 Sep 2024 - 25 Nov 2026.
Test 3: momentum continuation after big 1h moves and after 3 same-direction 1h candles.
Test 8: daily trend persistence — autocorrelation + post +/-3% day next-day returns.
Definitions are printed before results; every rate needs n>=100; split-sample 70/30 by time.
"""
import csv, io, zipfile, glob, math
from datetime import datetime, timezone, timedelta
from collections import defaultdict

WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)

rows = []
for fn in sorted(glob.glob('/home/hatch/workspace/gate-scanner/research/data/eth_klines1h/*.zip')):
    z = zipfile.ZipFile(fn)
    for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if len(rec) < 8 or not rec[0].isdigit():
            continue
        ts = int(rec[0])
        ts = ts / 1000 if ts < 10**14 else ts / 10**6
        t = datetime.fromtimestamp(ts, timezone.utc)
        if t < START:
            continue
        rows.append((t, float(rec[1]), float(rec[4])))
rows.sort()
N = len(rows)
T = [r[0] for r in rows]
O = [r[1] for r in rows]
C = [r[2] for r in rows]
print(f'1h candles: {N}  {T[0]} -> {T[-1]} (UTC)')
print(f'split point (70%): index {int(N*0.7)} = {T[int(N*0.7)]} UTC')

move = [(C[i]-O[i])/O[i]*100 for i in range(N)]  # 1h candle body move %
ret1 = [None]*N   # next-1h close-to-close return % (C[i+1]-C[i])/C[i]
ret3 = [None]*N   # next-3h close-to-close return % (C[i+3]-C[i])/C[i]
for i in range(N-1):
    ret1[i] = (C[i+1]-C[i])/C[i]*100
for i in range(N-3):
    ret3[i] = (C[i+3]-C[i])/C[i]*100

def stats(idx, ret, direction):
    """idx: list of i; direction +1 want up, -1 want down. Returns n, hit%, mean ret% (signed in move direction)."""
    vals = [(ret[i], (ret[i] > 0) if direction > 0 else (ret[i] < 0)) for i in idx if ret[i] is not None]
    n = len(vals)
    if n == 0:
        return 0, float('nan'), float('nan')
    hits = sum(1 for _, h in vals if h)
    mean_signed = sum(v * direction for v, _ in vals) / n  # mean return in the trigger direction
    return n, hits / n * 100, mean_signed

def split_stats(idx, ret, direction):
    cut = int(N * 0.7)
    a = [i for i in idx if i < cut]
    b = [i for i in idx if i >= cut]
    return stats(a, ret, direction), stats(b, ret, direction)

# ---------- base rates (unconditional) ----------
up1 = sum(1 for r in ret1 if r is not None and r > 0) / sum(1 for r in ret1 if r is not None)
dn1 = sum(1 for r in ret1 if r is not None and r < 0) / sum(1 for r in ret1 if r is not None)
up3 = sum(1 for r in ret3 if r is not None and r > 0) / sum(1 for r in ret3 if r is not None)
dn3 = sum(1 for r in ret3 if r is not None and r < 0) / sum(1 for r in ret3 if r is not None)
mean1 = sum(r for r in ret1 if r is not None) / sum(1 for r in ret1 if r is not None)
mean3 = sum(r for r in ret3 if r is not None) / sum(1 for r in ret3 if r is not None)
print(f'\nBASE RATES (all 1h windows): next-1h up {up1*100:.1f}% / down {dn1*100:.1f}% (n={sum(1 for r in ret1 if r is not None)}), mean ret {mean1:+.4f}%')
print(f'BASE RATES (all 3h windows): next-3h up {up3*100:.1f}% / down {dn3*100:.1f}% (n={sum(1 for r in ret3 if r is not None)}), mean ret {mean3:+.4f}%')
print(f'median |1h move| {sorted(abs(m) for m in move)[N//2]:.3f}%; share of 1h candles |move|>=1%: {sum(1 for m in move if abs(m)>=1)/N*100:.1f}%, >=2%: {sum(1 for m in move if abs(m)>=2)/N*100:.1f}%, >=3%: {sum(1 for m in move if abs(m)>=3)/N*100:.1f}%')

# ---------- TEST 3a: single big candle ----------
print('\n=== TEST 3a: after a 1h candle with |move| >= threshold (move=(close-open)/open) ===')
print('hit = next window moves in SAME direction as the trigger candle; mean = mean next return signed in trigger direction')
for thr in (1, 2, 3):
    for d, lab in ((1, 'UP  '), (-1, 'DOWN')):
        idx = [i for i in range(N-3) if (move[i] >= thr if d > 0 else move[i] <= -thr)]
        s1, s3 = stats(idx, ret1, d), stats(idx, ret3, d)
        sp1 = split_stats(idx, ret1, d)
        sp3 = split_stats(idx, ret3, d)
        print(f'thr {thr}% {lab} n={len(idx):5d} | next-1h hit {s1[1]:5.1f}% mean {s1[2]:+.3f}% | next-3h hit {s3[1]:5.1f}% mean {s3[2]:+.3f}%')
        print(f'        split 1h: first70% hit {sp1[0][1]:5.1f}% (n={sp1[0][0]}) mean {sp1[0][2]:+.3f}% | last30% hit {sp1[1][1]:5.1f}% (n={sp1[1][0]}) mean {sp1[1][2]:+.3f}%')
        print(f'        split 3h: first70% hit {sp3[0][1]:5.1f}% (n={sp3[0][0]}) mean {sp3[0][2]:+.3f}% | last30% hit {sp3[1][1]:5.1f}% (n={sp3[1][0]}) mean {sp3[1][2]:+.3f}%')

# ---------- TEST 3b: 3 consecutive same-direction candles ----------
print('\n=== TEST 3b: after 3 consecutive same-direction 1h candles (all closes > opens, or all <) ===')
for d, lab in ((1, 'UP  '), (-1, 'DOWN')):
    idx = []
    for i in range(2, N-3):
        if d > 0 and all(C[j] > O[j] for j in (i-2, i-1, i)):
            idx.append(i)
        if d < 0 and all(C[j] < O[j] for j in (i-2, i-1, i)):
            idx.append(i)
    # also record the 3-candle cumulative move for context
    cum = [sum(move[j] for j in (i-2, i-1, i)) for i in idx]
    s1, s3 = stats(idx, ret1, d), stats(idx, ret3, d)
    sp1 = split_stats(idx, ret1, d)
    sp3 = split_stats(idx, ret3, d)
    print(f'3x {lab} n={len(idx):5d} | median 3-candle cum move {sorted(cum)[len(cum)//2]:+.2f}% | next-1h hit {s1[1]:5.1f}% mean {s1[2]:+.3f}% | next-3h hit {s3[1]:5.1f}% mean {s3[2]:+.3f}%')
    print(f'        split 1h: first70% hit {sp1[0][1]:5.1f}% (n={sp1[0][0]}) mean {sp1[0][2]:+.3f}% | last30% hit {sp1[1][1]:5.1f}% (n={sp1[1][0]}) mean {sp1[1][2]:+.3f}%')
    print(f'        split 3h: first70% hit {sp3[0][1]:5.1f}% (n={sp3[0][0]}) mean {sp3[0][2]:+.3f}% | last30% hit {sp3[1][1]:5.1f}% (n={sp3[1][0]}) mean {sp3[1][2]:+.3f}%')
# pooled 3x (either direction)
idx_all = [i for i in range(2, N-3) if all(C[j] > O[j] for j in (i-2, i-1, i)) or all(C[j] < O[j] for j in (i-2, i-1, i))]
print(f'3x either direction pooled n={len(idx_all)}')

# ---------- TEST 8: daily candles ----------
print('\n=== TEST 8: daily trend persistence ===')
# WIB days: a WIB day = UTC 17:00 -> 17:00. Build from 1h candles grouped by WIB calendar date.
days = {}
for t, o, c in rows:
    d = t.astimezone(WIB).date()
    e = days.setdefault(d, {'o': o, 'c': c})
    e['c'] = c
dlist = sorted(days)
print(f'daily candles (WIB days): {len(dlist)} days, {dlist[0]} -> {dlist[-1]}')
dret = []
for k in dlist:
    d = days[k]
    dret.append((d['c'] - d['o']) / d['o'] * 100)
# note: first 1h candle of the window starts 16 Sep 2024 07:00 WIB (00:00 UTC) so first WIB day is complete.
# autocorrelation of daily returns, lags 1..5
def autocorr(x, lag):
    a = x[:-lag]
    b = x[lag:]
    ma = sum(a)/len(a); mb = sum(b)/len(b)
    num = sum((u-ma)*(v-mb) for u, v in zip(a, b))
    den = math.sqrt(sum((u-ma)**2 for u in a) * sum((v-mb)**2 for v in b))
    return num/den if den else float('nan')
print('daily return stats: mean %.3f%%, median %.3f%%, sd %.3f%%, %% up %.1f%% (n=%d)' % (
    sum(dret)/len(dret), sorted(dret)[len(dret)//2],
    (sum((x-sum(dret)/len(dret))**2 for x in dret)/len(dret))**0.5,
    sum(1 for x in dret if x > 0)/len(dret)*100, len(dret)))
for lag in range(1, 6):
    print(f'autocorr lag {lag}: {autocorr(dret, lag):+.3f} (n pairs={len(dret)-lag})')
# split-sample autocorr lag1
cut = int(len(dret)*0.7)
print(f'split lag-1 autocorr: first70% {autocorr(dret[:cut], 1):+.3f} (n={cut}) | last30% {autocorr(dret[cut:], 1):+.3f} (n={len(dret)-cut})')

def nextday_stats(thr, direction):
    idx = [i for i in range(len(dret)-1) if (dret[i] >= thr if direction > 0 else dret[i] <= -thr)]
    vals = [dret[i+1] for i in idx]
    n = len(vals)
    if n == 0:
        return idx, n, float('nan'), float('nan'), float('nan')
    mean = sum(vals)/n
    med = sorted(vals)[n//2]
    pct_up = sum(1 for v in vals if v > 0)/n*100
    return idx, n, mean, med, pct_up

for thr, d, lab in ((3, 1, 'after +3% day'), (3, -1, 'after -3% day')):
    idx, n, mean, med, pct_up = nextday_stats(thr, d)
    # split
    cutd = int(len(dret)*0.7)
    idx_a = [i for i in idx if i < cutd]; idx_b = [i for i in idx if i >= cutd]
    def ss(idxs):
        v = [dret[i+1] for i in idxs]
        if not v: return (0, float('nan'), float('nan'), float('nan'))
        return (len(v), sum(v)/len(v), sorted(v)[len(v)//2], sum(1 for x in v if x > 0)/len(v)*100)
    sa, sb = ss(idx_a), ss(idx_b)
    print(f'{lab}: n={n} | next-day mean {mean:+.3f}% median {med:+.3f}% % up {pct_up:.1f}%')
    print(f'   split first70%: n={sa[0]} mean {sa[1]:+.3f}% median {sa[2]:+.3f}% %up {sa[3]:.1f}% | last30%: n={sb[0]} mean {sb[1]:+.3f}% median {sb[2]:+.3f}% %up {sb[3]:.1f}%')
# how common are +/-3% days?
print(f'share of days >=+3%: {sum(1 for x in dret if x>=3)/len(dret)*100:.1f}% (n={sum(1 for x in dret if x>=3)}); <=-3%: {sum(1 for x in dret if x<=-3)/len(dret)*100:.1f}% (n={sum(1 for x in dret if x<=-3)})')
# also: unconditional next-day % up for base rate
print(f'BASE next-day % up (all days): {sum(1 for x in dret[1:] if x>0)/len(dret[1:])*100:.1f}% (n={len(dret)-1}); unconditional daily mean {sum(dret)/len(dret):+.3f}%')
