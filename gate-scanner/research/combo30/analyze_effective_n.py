"""Effective-n analysis for combo30: nominal bar counts overstate independence
because many conditions persist for a whole day (DAY3, VOLREG, bias, NR7) and
because race windows overlap 24h. Report distinct (coin, UTC-day) counts per
hypothesis per period and the Wilson CI recomputed at that n (same rate) as a
sensitivity check. Also per-coin holdout race rates for the top hypotheses.
"""
import sys, json, math
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research')
from combo_lib import load, arrays
import numpy as np
from datetime import datetime, timezone

COINS = ['BTC', 'ETH', 'BNB']
R = json.load(open('/home/hatch/workspace/gate-scanner/research/combo30/combo30_results.json'))
SPLIT = R['split_idx']
EV = R['events']
RES = R['results']

# aligned timestamps (BTC's series; all three share stamps)
rows = load('BTC', '15m')
T = np.array([r[0].timestamp() for r in rows])
N = len(T)
assert N == R['n_bars'], (N, R['n_bars'])
day_ord = np.array([r[0].date().toordinal() for r in rows])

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
    jL = np.clip(np.arange(n) + np.where(idx_tpL == INF, 0, idx_tpL), 0, n - 1)
    tieL = (idx_tpL != INF) & (idx_tpL == idx_slL)
    tp_firstL = np.abs(O[jL] - tpL) < np.abs(O[jL] - slL)
    jS = np.clip(np.arange(n) + np.where(idx_tpS == INF, 0, idx_tpS), 0, n - 1)
    tieS = (idx_tpS != INF) & (idx_tpS == idx_slS)
    tp_firstS = np.abs(O[jS] - tpS) < np.abs(O[jS] - slS)
    winL = (idx_tpL < idx_slL) | (tieL & tp_firstL)
    winS = (idx_tpS < idx_slS) | (tieS & tp_firstS)
    return winL, winS


RACE = {}
for s in COINS:
    _, O, H, L, C = arrays(load(s, '15m'))
    RACE[s] = race_outcomes(O, H, L, C)


def wilson(p, n, z=1.96):
    if n == 0 or p is None:
        return (float('nan'), float('nan'))
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


print(f"{'H':4} {'period':6} {'n_bar':>6} {'race':>6} {'n_days':>6} {'CI@ndays':>15}")
for hid in sorted(EV):
    ev = EV[hid]
    for per, sel in (('disc', lambda i: i < SPLIT), ('hold', lambda i: i >= SPLIT)):
        sub = [(c, i, sh) for (c, i, sh) in ev if sel(i)]
        n = len(sub)
        if n == 0:
            continue
        r = RES[hid][per]
        days = len({(c, int(day_ord[i])) for (c, i, sh) in sub})
        lo, hi = wilson(r['race'], days)
        print(f"{hid:4} {per:6} {n:6} {r['race']*100:5.1f}% {days:6} [{lo*100:4.1f},{hi*100:4.1f}]")

print()
print('Per-coin HOLDOUT race rates (top hypotheses by holdout):')
for hid in ['H22', 'H26', 'H29', 'H3', 'H12', 'H10', 'H4']:
    ev = EV[hid]
    parts = []
    for s in COINS:
        sub = [(i, sh) for (c, i, sh) in ev if c == s and i >= SPLIT]
        if not sub:
            parts.append(f'{s} n=0')
            continue
        wL, wS = RACE[s]
        wins = sum(int(wS[i]) if sh else int(wL[i]) for (i, sh) in sub)
        parts.append(f'{s} {wins/len(sub)*100:.1f}% (n={len(sub)})')
    print(f'  {hid}: ' + ' | '.join(parts))
print()
print('Per-coin POOLED race rates (same hypotheses):')
for hid in ['H22', 'H26', 'H29', 'H3', 'H12', 'H10', 'H4']:
    ev = EV[hid]
    parts = []
    for s in COINS:
        sub = [(i, sh) for (c, i, sh) in ev if c == s]
        if not sub:
            parts.append(f'{s} n=0')
            continue
        wL, wS = RACE[s]
        wins = sum(int(wS[i]) if sh else int(wL[i]) for (i, sh) in sub)
        parts.append(f'{s} {wins/len(sub)*100:.1f}% (n={len(sub)})')
    print(f'  {hid}: ' + ' | '.join(parts))
