"""Tests 4 & 9 — optimal stop distance and R-multiple hit rates.
Binance BNBUSDT spot 1h candles, 16 Sep 2024 - 25 Nov 2026.

Definitions (stated before results):
  Entry (momentum breakout, 1h candles): LONG when close[i] > max(high[i-20:i])
    (prior 20-period high, current candle excluded); SHORT when
    close[i] < min(low[i-20:i]). Entry price = close[i]. Every qualifying
    candle is an entry (windows overlap; samples are correlated, not
    independent trades). Forward window = next 24 1h candles (i+1..i+24).
  Scanner SL (from gate_scan.py, base wick stop ONLY — before the
    round-number nudge and before the v9 order-block stop, which need
    4h data / affordability checks and are not part of the ATR formula):
      ATR(14h) = mean of last 14 true ranges, TR = max(h-l, |h-c_prev|,
        |l-c_prev|)  [simple mean, as coded in gate_scan.atr]
      atr_pct = ATR / close[i] * 100
      p90_wick (last 72 1h candles incl. candle i) = sorted adverse wicks
        [(c-l)/c for LONG, (h-c)/c for SHORT] in %, index int(0.90*72)=64
      sl_dist_pct = max(1.5*atr_pct, p90_wick + 0.5*atr_pct, 0.5)
      R = sl_dist_pct (in % of entry price).
  Test 4: adverse excursion = worst low (LONG) / worst high (SHORT) over
    the next 24 1h candles, as % from entry. Survival at stop d% =
    share of entries with adverse excursion <= d%.
  Test 9: race within the next 24 1h candles — which touches first,
    +kR favourable (high for LONG / low for SHORT) or -1R adverse
    (low for LONG / high for SHORT)? Touch checks on 1h candles.
    Same-candle both-touch is counted as a STOP loss (conservative,
    stop-first) and the count is reported. Entries reaching neither
    in 24h are "neither". Expectancy (as specified) =
    hit_rate*k - (1-hit_rate)*1 in R units; also reported with
    neither counted as 0 (time-stop breakeven) for honesty.
  Base rate: the same quantities computed from a RANDOM 1h candle
    (no breakout condition), same R formula, same 24h window.
  Split-sample: entries with candle index < 70% of N vs >= 70%.
"""
import csv, io, zipfile, glob, statistics
from datetime import datetime, timezone

START = datetime(2024, 9, 16, tzinfo=timezone.utc)

candles = []
for fn in sorted(glob.glob('/home/hatch/workspace/gate-scanner/research/data/bnb_klines1h/*.zip')):
    z = zipfile.ZipFile(fn)
    for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if len(rec) < 8 or not rec[0].isdigit():
            continue
        ts = int(rec[0])
        ts = ts / 1000 if ts < 10**14 else ts / 10**6
        t = datetime.fromtimestamp(ts, timezone.utc)
        if t < START:
            continue
        candles.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
candles.sort()
# dedupe on timestamp (monthly + daily Nov files could overlap)
seen = set(); ded = []
for c in candles:
    if c[0] in seen:
        continue
    seen.add(c[0]); ded.append(c)
candles = ded
N = len(candles)
T = [c[0] for c in candles]
O = [c[1] for c in candles]
H = [c[2] for c in candles]
L = [c[3] for c in candles]
C = [c[4] for c in candles]
print(f'candles: {N}  {T[0]} .. {T[-1]}')
# continuity check: expected hourly spacing
gaps = sum(1 for i in range(1, N) if (T[i] - T[i-1]).total_seconds() != 3600)
print(f'non-1h gaps: {gaps}')

# ---- ATR(14h), simple mean of last 14 TRs, exactly as gate_scan.atr ----
TR = [0.0] * N
for i in range(1, N):
    TR[i] = max(H[i] - L[i], abs(H[i] - C[i-1]), abs(L[i] - C[i-1]))
ATR = [None] * N
for i in range(14, N):
    ATR[i] = sum(TR[i-13:i+1]) / 14

def p90_wick(i, direction):
    """p90 adverse 1h wick over last 72 candles incl. i, in %."""
    w = []
    for j in range(i - 71, i + 1):
        if direction == 1:   # LONG adverse = (c-l)/c
            w.append((C[j] - L[j]) / C[j] * 100)
        else:                # SHORT adverse = (h-c)/c
            w.append((H[j] - C[j]) / C[j] * 100)
    w.sort()
    return w[min(len(w) - 1, int(0.90 * len(w)))]

def scanner_sl_pct(i, direction):
    atr_pct = ATR[i] / C[i] * 100
    p90 = p90_wick(i, direction)
    sl = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    leg = 'atr' if 1.5 * atr_pct >= p90 + 0.5 * atr_pct else 'wick'
    return sl, atr_pct, p90, leg

# ---- entries ----
entries = []  # (i, direction, entry_price, sl_pct, atr_pct, p90, leg)
for i in range(72, N - 24):
    hi20 = max(H[i-20:i]); lo20 = min(L[i-20:i])
    if C[i] > hi20:
        d = 1
    elif C[i] < lo20:
        d = -1
    else:
        continue
    sl, atr_pct, p90, leg = scanner_sl_pct(i, d)
    entries.append((i, d, C[i], sl, atr_pct, p90, leg))
n_long = sum(1 for e in entries if e[1] == 1)
n_short = sum(1 for e in entries if e[1] == -1)
print(f'entries: {len(entries)} (LONG {n_long}, SHORT {n_short})')
SPLIT = int(N * 0.7)
split_date = T[SPLIT]
print(f'split at candle {SPLIT}/{N} = {split_date} (first 70% before, last 30% after)')

def adv_exc(e):
    i, d, entry, sl, *_ = e
    if d == 1:
        worst = min(L[i+1:i+25])
        return (entry - worst) / entry * 100
    else:
        worst = max(H[i+1:i+25])
        return (worst - entry) / entry * 100

def race(e, k):
    """Return 'tp' / 'sl' / 'neither'; also flag same-candle both-touch."""
    i, d, entry, sl, *_ = e
    R = sl / 100.0
    both = False
    for j in range(i + 1, i + 25):
        if d == 1:
            sl_hit = L[j] <= entry * (1 - R)
            tp_hit = H[j] >= entry * (1 + k * R)
        else:
            sl_hit = H[j] >= entry * (1 + R)
            tp_hit = L[j] <= entry * (1 - k * R)
        if sl_hit and tp_hit:
            both = True
            return 'sl', True
        if tp_hit:
            return 'tp', both
        if sl_hit:
            return 'sl', both
    return 'neither', both

# ---- TEST 4 ----
print('\n=== TEST 4: adverse excursion / survival ===')
exc = [adv_exc(e) for e in entries]
sls = [e[3] for e in entries]
print(f'SL dist: median {statistics.median(sls):.2f}%  p10 {sorted(sls)[len(sls)//10]:.2f}%  '
      f'p90 {sorted(sls)[int(len(sls)*0.9)]:.2f}%  min {min(sls):.2f}%  max {max(sls):.2f}%')
print(f'adverse excursion: median {statistics.median(exc):.2f}%  p10 {sorted(exc)[len(exc)//10]:.2f}%  '
      f'p90 {sorted(exc)[int(len(exc)*0.9)]:.2f}%  p95 {sorted(exc)[int(len(exc)*0.95)]:.2f}%')
legs = {'atr': sum(1 for e in entries if e[6] == 'atr'),
        'wick': sum(1 for e in entries if e[6] == 'wick')}
print(f'SL leg binding: 1.5xATR {legs["atr"]} ({legs["atr"]/len(entries)*100:.1f}%), '
      f'p90+0.5ATR {legs["wick"]} ({legs["wick"]/len(entries)*100:.1f}%)')
for d in (1.0, 1.5, 2.0, 2.5):
    print(f'  survival at {d:.1f}% stop: {sum(1 for x in exc if x <= d)/len(exc)*100:.1f}% '
          f'(n={sum(1 for x in exc if x <= d)}/{len(exc)})')
cov = sum(1 for e, x in zip(entries, exc) if x <= e[3]) / len(entries)
print(f'scanner SL covers: {cov*100:.1f}% of entries survive (n={sum(1 for e, x in zip(entries, exc) if x <= e[3])}/{len(entries)})')
print(f'  -> scanner SL sits at the {cov*100:.0f}th percentile of the adverse-excursion distribution')
# fixed-stop percentiles: what distance gives 80/90/95% survival
sx = sorted(exc)
for q in (0.80, 0.90, 0.95):
    print(f'  distance for {q*100:.0f}% survival: {sx[int(q*len(sx))]:.2f}%')
for label, sel in [('first 70%', [e for e in entries if e[0] < SPLIT]),
                   ('last 30%', [e for e in entries if e[0] >= SPLIT]),
                   ('LONG only', [e for e in entries if e[1] == 1]),
                   ('SHORT only', [e for e in entries if e[1] == -1])]:
    ex = [adv_exc(e) for e in sel]
    cv = sum(1 for e, x in zip(sel, ex) if x <= e[3]) / len(sel)
    surv = {d: sum(1 for x in ex if x <= d)/len(ex)*100 for d in (1.0, 1.5, 2.0, 2.5)}
    print(f'  {label}: n={len(sel)} median SL {statistics.median([e[3] for e in sel]):.2f}% '
          f'median exc {statistics.median(ex):.2f}% scanner-SL survival {cv*100:.1f}% | '
          f'surv 1/1.5/2/2.5% = {surv[1.0]:.1f}/{surv[1.5]:.1f}/{surv[2.0]:.1f}/{surv[2.5]:.1f}%')

# base rate: random 1h candle, same R formula, same 24h window
import random
random.seed(42)
rand_idx = [random.randrange(72, N - 24) for _ in range(2000)]
# random direction: use the breakout direction distribution? No — base rate is
# directionless: adverse excursion measured both ways, take the worse side?
# Cleanest base: pick random candle + random direction (50/50), same formulas.
rand_entries = []
for i in rand_idx:
    d = 1 if random.random() < 0.5 else -1
    sl, atr_pct, p90, leg = scanner_sl_pct(i, d)
    rand_entries.append((i, d, C[i], sl, atr_pct, p90, leg))
rex = [adv_exc(e) for e in rand_entries]
rcov = sum(1 for e, x in zip(rand_entries, rex) if x <= e[3]) / len(rand_entries)
print(f'BASE RATE (random candle, random direction, n=2000): median exc {statistics.median(rex):.2f}% '
      f'survival 1/1.5/2/2.5% = {sum(1 for x in rex if x<=1.0)/len(rex)*100:.1f}/'
      f'{sum(1 for x in rex if x<=1.5)/len(rex)*100:.1f}/'
      f'{sum(1 for x in rex if x<=2.0)/len(rex)*100:.1f}/'
      f'{sum(1 for x in rex if x<=2.5)/len(rex)*100:.1f}%  scanner-SL survival {rcov*100:.1f}%')

# ---- TEST 9 ----
print('\n=== TEST 9: R-multiple hit rates (1h touch checks, stop-first on same-candle both-touch) ===')
for k in (1.0, 1.5, 2.0, 2.5, 3.0):
    res = [race(e, k) for e in entries]
    hits = sum(1 for r, _ in res if r == 'tp')
    sls_n = sum(1 for r, _ in res if r == 'sl')
    nei = sum(1 for r, _ in res if r == 'neither')
    both_n = sum(1 for _, b in res if b)
    hr = hits / len(entries)
    exp_spec = hr * k - (1 - hr) * 1
    exp_nei0 = hr * k - (sls_n / len(entries)) * 1  # neither = 0
    print(f'  +{k}R vs -1R: hit {hr*100:.1f}% (n={hits}/{len(entries)})  SL-first {sls_n/len(entries)*100:.1f}%  '
          f'neither {nei/len(entries)*100:.1f}%  same-candle-both {both_n}  '
          f'EV(spec) {exp_spec:+.3f}R  EV(neither=0) {exp_nei0:+.3f}R')
    for label, sel in [('first 70%', [e for e in entries if e[0] < SPLIT]),
                       ('last 30%', [e for e in entries if e[0] >= SPLIT])]:
        rr = [race(e, k) for e in sel]
        h = sum(1 for r, _ in rr if r == 'tp') / len(sel)
        s = sum(1 for r, _ in rr if r == 'sl') / len(sel)
        print(f'      {label}: n={len(sel)} hit {h*100:.1f}% SL {s*100:.1f}% '
              f'EV(spec) {h*k-(1-h):+.3f}R EV(neither=0) {h*k-s:+.3f}R')
# base rate race: random entries
for k in (1.5, 2.5):
    res = [race(e, k) for e in rand_entries]
    hits = sum(1 for r, _ in res if r == 'tp') / len(res)
    sls_n = sum(1 for r, _ in res if r == 'sl') / len(res)
    print(f'  BASE RATE +{k}R vs -1R (random, n=2000): hit {hits*100:.1f}% SL {sls_n*100:.1f}% '
          f'EV(spec) {hits*k-(1-hits):+.3f}R')
# long/short split for the two scanner targets
for k in (1.5, 2.5):
    for label, sel in [('LONG', [e for e in entries if e[1] == 1]),
                       ('SHORT', [e for e in entries if e[1] == -1])]:
        rr = [race(e, k) for e in sel]
        h = sum(1 for r, _ in rr if r == 'tp') / len(sel)
        print(f'  +{k}R {label}: n={len(sel)} hit {h*100:.1f}% EV(spec) {h*k-(1-h):+.3f}R')
