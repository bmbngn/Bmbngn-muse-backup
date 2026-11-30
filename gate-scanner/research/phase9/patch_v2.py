#!/usr/bin/env python3
"""Phase 9 patch v2: recompute B01/S01/B06/S03/B11/S15 with the <= amendment
(definitions.md §2a) and rewrite those six entries in results_<tf>.json.
Usage: patch_v2.py <tf>   (tf in 1h, 4h, 12h)
- Backs up the original JSON to results_<tf>_v1.json (strict-< version).
- 12h bars are resampled from 1h exactly as the 12h worker did.
- Split-sample: a cell reports split_4bar only when its own trigger fires
  (positive rate - base >= 5pp AND n>=100); split buckets are pooled
  per-coin pos/den for the global cell.
"""
import sys, os, json, shutil
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np

TF = sys.argv[1]
assert TF in ("1h", "4h", "12h"), TF
P9 = '/home/hatch/workspace/gate-scanner/research/phase9'
JPATH = os.path.join(P9, f'results_{TF}.json')
shutil.copyfile(JPATH, os.path.join(P9, f'results_{TF}_v1.json'))
d = json.load(open(JPATH))
COINS = C.COINS

PATTERNS = {
    'B01': ('Bullish Engulfing', 'BULL'),
    'S01': ('Bearish Engulfing', 'BEAR'),
    'B06': ('Three White Soldiers', 'BULL'),
    'S03': ('Three Black Crows', 'BEAR'),
    'B11': ('Three Outside Up', 'BULL'),
    'S15': ('Three Outside Down', 'BEAR'),
}

def load_series(coin):
    if TF == '12h':
        t, o, h, l, c, v = C.load_klines(coin, '1h')
        return C.resample_ohlcv(t, o, h, l, c, v, 12 * 3600_000)
    return C.load_klines(coin, TF)

def rolling_med20(body):
    n = len(body)
    med = np.full(n, np.nan)
    if n >= 20:
        w = np.lib.stride_tricks.sliding_window_view(body, 20)
        med[20:] = np.median(w, axis=1)[:-1]  # med[k] = median(body[k-20:k])
    return med

def detect(o, h, l, c):
    n = len(c)
    B = np.abs(c - o)
    U = h - np.maximum(o, c)
    med = rolling_med20(B)
    LONG = B >= 2 * med
    UP = np.zeros(n, bool); DOWN = np.zeros(n, bool)
    UP[6:] = c[5:-1] > c[:-6]; DOWN[6:] = c[5:-1] < c[:-6]
    out = {}
    b01 = np.zeros(n, bool)
    b01[1:] = (c[:-1] < o[:-1]) & (c[1:] > o[1:]) & (o[1:] <= c[:-1]) & (c[1:] > o[:-1])
    s01 = np.zeros(n, bool)
    s01[1:] = (c[:-1] > o[:-1]) & (c[1:] < o[1:]) & (o[1:] >= c[:-1]) & (c[1:] < o[:-1])
    out['B01'] = b01; out['S01'] = s01
    b06 = np.zeros(n, bool); s03 = np.zeros(n, bool)
    bull3 = (c > o)
    b06[2:] = (bull3[:-2] & bull3[1:-1] & bull3[2:]
               & LONG[:-2] & LONG[1:-1] & LONG[2:]
               & (o[1:-1] >= o[:-2]) & (o[1:-1] <= c[:-2])
               & (o[2:] >= o[1:-1]) & (o[2:] <= c[1:-1])
               & (c[1:-1] > c[:-2]) & (c[2:] > c[1:-1])
               & (U[:-2] <= B[:-2]) & (U[1:-1] <= B[1:-1]) & (U[2:] <= B[2:])
               & DOWN[2:])
    bear3 = (c < o)
    s03[2:] = (bear3[:-2] & bear3[1:-1] & bear3[2:]
               & LONG[:-2] & LONG[1:-1] & LONG[2:]
               & (o[1:-1] <= o[:-2]) & (o[1:-1] >= c[:-2])
               & (o[2:] <= o[1:-1]) & (o[2:] >= c[1:-1])
               & (c[1:-1] < c[:-2]) & (c[2:] < c[1:-1])
               & (U[:-2] <= B[:-2]) & (U[1:-1] <= B[1:-1]) & (U[2:] <= B[2:])
               & UP[2:])
    out['B06'] = b06; out['S03'] = s03
    b11 = np.zeros(n, bool); s15 = np.zeros(n, bool)
    b11[2:] = ((c[:-2] < o[:-2])
               & (c[1:-1] > o[1:-1]) & (o[1:-1] <= c[:-2]) & (c[1:-1] > o[:-2])
               & (c[2:] > o[2:]) & (c[2:] > c[1:-1])
               & DOWN[2:])
    s15[2:] = ((c[:-2] > o[:-2])
               & (c[1:-1] < o[1:-1]) & (o[1:-1] >= c[:-2]) & (c[1:-1] < o[:-2])
               & (c[2:] < o[2:]) & (c[2:] < c[1:-1])
               & UP[2:])
    out['B11'] = b11; out['S15'] = s15
    return out

def rate_and_buckets(ok_idx, c, k, bullish):
    """ok_idx: completion indices with a k-bar outcome available.
    Returns (pos, den, ties, {'first70': (pos, den), 'last30': (pos, den)})
    with buckets split at 70% of the series length."""
    n = len(c)
    rets = c[ok_idx + k] - c[ok_idx]
    ties = int((rets == 0).sum())
    posmask = (rets > 0) if bullish else (rets < 0)
    pos = int(posmask.sum())
    den = len(rets) - ties
    cut = int(0.7 * n)
    buckets = {}
    for name, sel in (('first70', ok_idx < cut), ('last30', ok_idx >= cut)):
        r = rets[sel]
        t = int((r == 0).sum())
        p = int(((r > 0) if bullish else (r < 0)).sum())
        buckets[name] = (p, len(r) - t)
    return pos, den, ties, buckets

def make_cell(mask, c, bullish, base4, base1):
    idx = np.where(mask)[0]
    n = int(len(idx))
    res = {'n': n}
    for k, fwd, base in ((4, '4bar', base4), (1, '1bar', base1)):
        ok = idx[idx + k < len(c)]
        pos, den, ties, buckets = rate_and_buckets(ok, c, k, bullish)
        res[f'n_{fwd}'] = int(len(ok))
        res[f'pos_{fwd}'] = (pos / den) if den > 0 else None
        res[f'ties_{fwd}'] = ties
        b = base if bullish else (1 - base if base is not None else None)
        trig = (n >= 100 and res[f'pos_{fwd}'] is not None and b is not None
                and (res[f'pos_{fwd}'] - b) >= 0.05)
        if trig:
            res[f'split_{fwd}'] = {nm: ((p / dn) if dn > 0 else None)
                                   for nm, (p, dn) in buckets.items()}
        else:
            res[f'split_{fwd}'] = None
        res[f'_b_{fwd}'] = buckets
        res[f'_pos_{fwd}'] = pos
        res[f'_den_{fwd}'] = den
    return res

def strip_private(cell):
    return {k: v for k, v in cell.items() if not k.startswith('_')}

per_coin = {pid: {} for pid in PATTERNS}
for coin in COINS:
    t, o, h, l, c, v = load_series(coin)
    det = detect(o, h, l, c)
    bc = d['base_rates']['per_coin'][coin]
    for pid, (name, cls) in PATTERNS.items():
        per_coin[pid][coin] = make_cell(det[pid], c, cls == 'BULL',
                                        bc['up_4bar'], bc['up_1bar'])

for pid, (name, cls) in PATTERNS.items():
    bullish = (cls == 'BULL')
    gbase = d['base_rates']['global']
    g = {'n': int(sum(per_coin[pid][cn]['n'] for cn in COINS))}
    for fwd, bkey in (('4bar', 'up_4bar'), ('1bar', 'up_1bar')):
        n_ok = sum(per_coin[pid][cn][f'n_{fwd}'] for cn in COINS)
        pos = sum(per_coin[pid][cn][f'_pos_{fwd}'] for cn in COINS)
        den = sum(per_coin[pid][cn][f'_den_{fwd}'] for cn in COINS)
        ties = sum(per_coin[pid][cn][f'ties_{fwd}'] for cn in COINS)
        g[f'n_{fwd}'] = int(n_ok)
        g[f'pos_{fwd}'] = (pos / den) if den > 0 else None
        g[f'ties_{fwd}'] = int(ties)
        base = gbase[bkey]
        b = base if bullish else (1 - base if base is not None else None)
        trig = (g['n'] >= 100 and g[f'pos_{fwd}'] is not None and b is not None
                and (g[f'pos_{fwd}'] - b) >= 0.05)
        if trig:
            sp = {}
            for nm in ('first70', 'last30'):
                p = sum(per_coin[pid][cn][f'_b_{fwd}'][nm][0] for cn in COINS)
                dn = sum(per_coin[pid][cn][f'_b_{fwd}'][nm][1] for cn in COINS)
                sp[nm] = (p / dn) if dn > 0 else None
            g[f'split_{fwd}'] = sp
        else:
            g[f'split_{fwd}'] = None
    d['patterns'][pid]['global'] = g
    for cn in COINS:
        d['patterns'][pid]['per_coin'][cn] = strip_private(per_coin[pid][cn])
    d['patterns'][pid]['notes'] = (d['patterns'][pid].get('notes') or '') + \
        ' [PATCH v2: open leg <= per definitions.md §2a; strict-< counts in results_' + TF + '_v1.json]'

json.dump(d, open(JPATH, 'w'))
old = json.load(open(os.path.join(P9, f'results_{TF}_v1.json')))
print(f'{TF} patched. Old (strict <) vs new (v2 <=) global cells:')
for pid in PATTERNS:
    o, nw = old['patterns'][pid]['global'], d['patterns'][pid]['global']
    print(f"  {pid} {PATTERNS[pid][0]}: n {o['n']} -> {nw['n']}, "
          f"pos_4bar {o.get('pos_4bar')} -> {nw.get('pos_4bar')}")
    print(f"      BTC n {old['patterns'][pid]['per_coin']['BTC']['n']} -> "
          f"{d['patterns'][pid]['per_coin']['BTC']['n']}")
