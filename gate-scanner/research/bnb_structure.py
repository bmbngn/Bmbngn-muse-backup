"""Tests 1 & 2 — structure: 4h order-block hold rate, unmitigated 15m FVG retest.
BNBUSDT spot 15m, 16 Sep 2024 - 25 Nov 2026 (76,896 candles).
Worker for batch 7a6d75e7. See worker-structure.md for definitions/results.

Key deviation from gate_scan.py order_blocks(), stated up front:
  the scanner returns only OBs never mitigated through the END of the data
  (a "live" list). Using that list for a historical hold-rate test is
  survivorship-biased: OBs that broke are deleted from the sample. Here an
  OB is tested point-in-time: formed at the displacement 4h close, eligible
  while no later 4h/15m close has gone through its far edge, first retest
  only. Everything else follows the v9 definition exactly.
"""
import csv, io, zipfile, glob, os, statistics
from datetime import datetime, timezone, timedelta
import numpy as np

WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)

# ---------- load 15m ----------
candles = []
for fn in sorted(glob.glob(os.path.expanduser('~/workspace/gate-scanner/research/data/bnb_klines15/*.zip'))):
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
N = len(candles)
T = np.array([c[0].timestamp() for c in candles])
O = np.array([c[1] for c in candles]); H = np.array([c[2] for c in candles])
L = np.array([c[3] for c in candles]); C = np.array([c[4] for c in candles])
print(f'15m candles: {N}  {candles[0][0]} .. {candles[-1][0]}')
SPLIT = int(N * 0.7)
print(f'split idx {SPLIT} = {candles[SPLIT][0]} (first 70% / last 30%)')

# ---------- build UTC-aligned 4h candles from 15m ----------
# four[i] = (end15_idx, o, h, l, c, close_time)
four = []
cur_block = None; cur = None
for i, (t, o, h, l, c) in enumerate(candles):
    block = t.replace(minute=0, second=0, microsecond=0, hour=(t.hour // 4) * 4)
    if cur is None or cur_block != block:
        if cur is not None:
            four.append(cur)
        cur_block = block; cur = [i, o, h, l, c, t]
    else:
        cur[0] = i; cur[2] = max(cur[2], h); cur[3] = min(cur[3], l); cur[4] = c; cur[5] = t
if cur is not None:
    four.append(cur)
F4 = len(four)
f_end = np.array([f[0] for f in four])          # last 15m idx of each 4h candle
f_o = np.array([f[1] for f in four]); f_h = np.array([f[2] for f in four])
f_l = np.array([f[3] for f in four]); f_c = np.array([f[4] for f in four])
f_t = np.array([f[5].timestamp() for f in four])
print(f'4h candles: {F4}')

# ---------- base rate: random 3h windows ----------
# Non-overlapping windows (every 12th 15m candle): reach +0.5% / -0.5% from close.
base_up = base_dn = base_n = 0
base_up_race = base_dn_race = 0  # reach target before opposite 0.5% (tougher base)
for k in range(0, N - 12, 12):
    ref = C[k]
    hi = H[k+1:k+13].max(); lo = L[k+1:k+13].min()
    base_n += 1
    if hi >= ref * 1.005: base_up += 1
    if lo <= ref * 0.995: base_dn += 1
    # race: first touch wins
    for m in range(k+1, k+13):
        if H[m] >= ref*1.005 and L[m] <= ref*0.995:
            break  # both in same candle: ambiguous, count neither
        if H[m] >= ref*1.005: base_up_race += 1; break
        if L[m] <= ref*0.995: base_dn_race += 1; break
print(f'BASE 3h windows: n={base_n}  reach +0.5% {base_up/base_n*100:.1f}%  '
      f'reach -0.5% {base_dn/base_n*100:.1f}%  | race +0.5%-first {base_up_race/base_n*100:.1f}%  '
      f'-0.5%-first {base_dn_race/base_n*100:.1f}%')

def outcome(entry_idx, kind, lo, hi):
    """12-candle (3h) window after entry candle. kind 'bull': bounce=up, far edge=lo.
    Returns 'hold' | 'break' | 'neither'. Break checked on close first each candle."""
    ref = C[entry_idx]
    if kind == 'bull':
        tgt = ref * 1.005
        for m in range(entry_idx + 1, min(entry_idx + 13, N)):
            if C[m] < lo:
                return 'break'
            if H[m] >= tgt:
                return 'hold'
        return 'neither'
    else:
        tgt = ref * 0.995
        for m in range(entry_idx + 1, min(entry_idx + 13, N)):
            if C[m] > hi:
                return 'break'
            if L[m] <= tgt:
                return 'hold'
        return 'neither'

def summarise(name, events):
    """events: list of dicts with keys kind, entry_idx, outcome, age_h (optional)."""
    dec = [e for e in events if e['outcome'] in ('hold', 'break')]
    n = len(dec)
    holds = sum(1 for e in dec if e['outcome'] == 'hold')
    neither = sum(1 for e in events if e['outcome'] == 'neither')
    rate = holds / n * 100 if n else float('nan')
    s = int(N * 0.7)
    e1 = [e for e in dec if e['entry_idx'] < s]; e2 = [e for e in dec if e['entry_idx'] >= s]
    r1 = (sum(1 for e in e1 if e['outcome']=='hold')/len(e1)*100) if e1 else float('nan')
    r2 = (sum(1 for e in e2 if e['outcome']=='hold')/len(e2)*100) if e2 else float('nan')
    print(f'{name}: events={len(events)} decided={n} hold={holds} break={n-holds} '
          f'neither={neither}  HOLD RATE {rate:.1f}%  | first70% {r1:.1f}% (n={len(e1)})  '
          f'last30% {r2:.1f}% (n={len(e2)})')
    return dict(n=n, holds=holds, rate=rate, neither=neither,
                n1=len(e1), r1=r1, n2=len(e2), r2=r2)

# ================= TEST 1: 4h order blocks =================
print('\n=== TEST 1: 4h order blocks (v9 definition) ===')
# candidate OBs: (kind, lo, hi, form_4h_idx, form_15m_start)
cands = []
bodies = np.abs(f_c - f_o)
for i in range(2, F4):
    med = statistics.median(bodies[max(0, i-20):i])
    if abs(f_c[i] - f_o[i]) < 1.2 * med:
        continue
    if f_c[i] < f_l[i-1] and f_c[i-1] > f_o[i-1]:
        cands.append(('bear', f_l[i-1], f_h[i-1], i))
    elif f_c[i] > f_h[i-1] and f_c[i-1] < f_o[i-1]:
        cands.append(('bull', f_l[i-1], f_h[i-1], i))
print(f'candidate OBs formed: {len(cands)} '
      f'(bull {sum(1 for c in cands if c[0]=="bull")}, bear {sum(1 for c in cands if c[0]=="bear")})')

ob_events = []
ob_never = 0; ob_through = 0; ob_no_window = 0
for kind, lo, hi, fi in cands:
    start = f_end[fi] + 1  # first 15m candle after displacement 4h close
    if start >= N - 13:
        ob_no_window += 1; continue
    seg_c = C[start:]
    if kind == 'bull':
        # entry: first close inside [lo,hi] (from above); through: first close < lo
        inside = np.argmax((seg_c >= lo) & (seg_c <= hi)) if np.any((seg_c >= lo) & (seg_c <= hi)) else -1
        thr = np.argmax(seg_c < lo) if np.any(seg_c < lo) else -1
    else:
        inside = np.argmax((seg_c >= lo) & (seg_c <= hi)) if np.any((seg_c >= lo) & (seg_c <= hi)) else -1
        thr = np.argmax(seg_c > hi) if np.any(seg_c > hi) else -1
    if inside == -1 and thr == -1:
        ob_never += 1; continue
    if thr != -1 and (inside == -1 or thr < inside):
        ob_through += 1; continue
    eidx = start + inside
    if eidx >= N - 12:
        ob_no_window += 1; continue
    age_h = (T[eidx] - f_t[fi]) / 3600.0
    ob_events.append(dict(kind=kind, entry_idx=int(eidx),
                          outcome=outcome(int(eidx), kind, lo, hi), age_h=age_h,
                          lo=lo, hi=hi))
print(f'OB retested (first entry): {len(ob_events)}  never retested: {ob_never}  '
      f'passed through far edge without entry: {ob_through}  no 3h window left: {ob_no_window}')
res1 = summarise('TEST1 ALL OBs', ob_events)
for kind in ('bull', 'bear'):
    summarise(f'TEST1 {kind}', [e for e in ob_events if e['kind'] == kind])
young = [e for e in ob_events if e['age_h'] < 24]
old = [e for e in ob_events if e['age_h'] >= 24]
print(f'  age split: <24h n_decided events={len(young)} | >=24h events={len(old)}')
summarise('TEST1 age<24h', young)
summarise('TEST1 age>=24h', old)
widths1 = [(e['hi']-e['lo'])/C[e['entry_idx']]*100 for e in ob_events]
print(f'  OB zone width at entry: median {statistics.median(widths1):.2f}%  mean {statistics.mean(widths1):.2f}%')

# ================= TEST 2: 15m FVGs =================
print('\n=== TEST 2: 15m FVG first retest ===')
# FVG at j: bull L[j]>H[j-2] gap (H[j-2], L[j]); bear H[j]<L[j-2] gap (H[j], L[j-2])
fvg_idx = []
for j in range(2, N):
    if L[j] > H[j-2]:
        fvg_idx.append(('bull', j, H[j-2], L[j]))
    elif H[j] < L[j-2]:
        fvg_idx.append(('bear', j, H[j], L[j-2]))
print(f'FVGs formed: {len(fvg_idx)} '
      f'(bull {sum(1 for f in fvg_idx if f[0]=="bull")}, bear {sum(1 for f in fvg_idx if f[0]=="bear")})')

fvg_events = []
fvg_dead = 0; fvg_never = 0; fvg_no_window = 0
fvg_widths = []
for n_f, (kind, j, lo, hi) in enumerate(fvg_idx):
    if n_f % 10000 == 0:
        print(f'  ... {n_f}/{len(fvg_idx)}')
    fvg_widths.append((hi - lo) / C[j] * 100)
    start = j + 1
    if start >= N - 13:
        fvg_no_window += 1; continue
    seg = C[start:]
    inside_mask = (seg >= lo) & (seg <= hi)
    if kind == 'bull':
        thr_mask = seg < lo
    else:
        thr_mask = seg > hi
    has_in = bool(np.any(inside_mask)); has_thr = bool(np.any(thr_mask))
    if not has_in and not has_thr:
        fvg_never += 1; continue
    in_i = int(np.argmax(inside_mask)) if has_in else -1
    th_i = int(np.argmax(thr_mask)) if has_thr else -1
    if has_thr and (not has_in or th_i < in_i):
        fvg_dead += 1; continue  # inverted before any retest
    eidx = start + in_i
    if eidx >= N - 12:
        fvg_no_window += 1; continue
    fvg_events.append(dict(kind=kind, entry_idx=int(eidx),
                           outcome=outcome(int(eidx), kind, lo, hi), lo=lo, hi=hi))
print(f'FVG retested: {len(fvg_events)}  inverted before retest: {fvg_dead}  '
      f'never retested/inverted: {fvg_never}  no 3h window: {fvg_no_window}')
res2 = summarise('TEST2 ALL FVGs', fvg_events)
for kind in ('bull', 'bear'):
    summarise(f'TEST2 {kind}', [e for e in fvg_events if e['kind'] == kind])
print(f'  FVG gap width: median {statistics.median(fvg_widths):.3f}%  mean {statistics.mean(fvg_widths):.3f}%')

# sensitivity: deduped FVG events, >=12 candles separation per direction
print('\n--- TEST2 sensitivity: dedup >=12 candles per direction ---')
dedup = []
last = {'bull': -100, 'bear': -100}
for e in sorted(fvg_events, key=lambda e: e['entry_idx']):
    if e['entry_idx'] - last[e['kind']] < 12:
        continue
    last[e['kind']] = e['entry_idx']
    dedup.append(e)
summarise('TEST2 dedup', dedup)

# sensitivity: OB with wider bounce threshold 1.0% (does the hold rate survive a bigger target?)
def outcome_t(entry_idx, kind, lo, hi, pct):
    ref = C[entry_idx]
    if kind == 'bull':
        tgt = ref * (1 + pct)
        for m in range(entry_idx + 1, min(entry_idx + 13, N)):
            if C[m] < lo: return 'break'
            if H[m] >= tgt: return 'hold'
        return 'neither'
    tgt = ref * (1 - pct)
    for m in range(entry_idx + 1, min(entry_idx + 13, N)):
        if C[m] > hi: return 'break'
        if L[m] <= tgt: return 'hold'
    return 'neither'
print('\n--- sensitivities: 1.0% bounce target instead of 0.5% ---')
summarise('TEST1 1.0% target', [dict(e, outcome=outcome_t(e['entry_idx'], e['kind'], e['lo'], e['hi'], 0.01)) for e in ob_events])
summarise('TEST2 1.0% target', [dict(e, outcome=outcome_t(e['entry_idx'], e['kind'], e['lo'], e['hi'], 0.01)) for e in fvg_events])
