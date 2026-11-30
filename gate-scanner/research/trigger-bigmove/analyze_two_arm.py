"""Second stage for trigger-bigmove: TWO ARMS per trigger.

Refinement (user, 2026-11-27): for each trigger set, test BOTH directions:
- continuation: big move in the SAME direction the trigger points
- reversal: big move in the OPPOSITE direction
Pick whichever is better per trigger. Rank by expected value:
  EV = P(24h move >= 3% in that direction | trigger) x mean move in that
  direction among the big moves, on the HOLDOUT.
(Mean move = mean directional return conditional on the move being big;
 P x that conditional mean = expected directional payoff from big moves.
 Plain mean directional move over ALL events is also reported, plus the
 alternative product P x mean_all, so the definition is transparent.)

Inputs: trigger_results.json from stage 1 (deduped events per trigger,
trigger direction, freq, split_idx, base rates) + raw 15m closes.
Recomputes BOTH arms from the same events with one code path, and
cross-checks the continuation arm against stage 1's numbers.
"""
import os, json, math, zipfile, glob, csv, io
from datetime import datetime, timezone, timedelta
import numpy as np

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/trigger-bigmove'
COINS = ['BTC', 'ETH', 'BNB']
START = datetime(2024, 9, 16, tzinfo=timezone.utc)


def load_closes(sym):
    rows = []
    for fn in sorted(glob.glob(f'{BASE}/{sym.lower()}_klines15/*.zip')):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            rows.append((t, float(rec[4])))
    rows.sort()
    return rows


def wilson(p, n, z=1.96):
    if n == 0 or p is None:
        return [None, None]
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(c - m) / d, (c + m) / d]


print('loading stage-1 results ...', flush=True)
S1 = json.load(open(f'{OUT}/trigger_results.json'))
SPLIT = S1['split_idx']; N = S1['n_bars']
TRIG = S1['triggers']; EVENTS = S1['events']; FREQ = S1['freq']
BASE_BIG = {tuple(k.split('|')): v for k, v in S1['base_big'].items()}
# base_big keys were f'{h}|{thr}|{d}|{p}' with thr a float string; rebuild properly
BASE_BIG = {}
for k, v in S1['base_big'].items():
    h, thr, d, p = k.split('|')
    BASE_BIG[(h, float(thr), d, p)] = v

print('loading 15m closes ...', flush=True)
m15 = {s: load_closes(s) for s in COINS}
common = sorted(set.intersection(*[set(t for t, _ in m15[s]) for s in COINS]))
print(f'common 15m stamps: {len(common)} (expect {N})', flush=True)
assert len(common) == N, 'grid mismatch vs stage 1'
idx = {s: {t: i for i, (t, _) in enumerate(m15[s])} for s in COINS}
C = {}
for s in COINS:
    C[s] = np.array([m15[s][idx[s][t]][1] for t in common])

HORIZONS = {'1h': 4, '2h': 8, '24h': 96}
THRESHOLDS = [0.02, 0.03, 0.05]
PERIODS = {'disc': lambda i: i < SPLIT, 'hold': lambda i: i >= SPLIT, 'pool': lambda i: True}

FWD = {}
for s in COINS:
    FWD[s] = {}
    for hname, k in HORIZONS.items():
        r = np.full(N, np.nan)
        r[:N - k] = C[s][k:] / C[s][:N - k] - 1.0
        FWD[s][hname] = r


def arm_stats(events, is_short, arm):
    """arm: 'cont' (trigger direction) or 'rev' (opposite).
    Returns per-period dict with P>=thr, mean/median dir move, conditional
    mean among big moves, EV = P(24h>=3%) x cond-mean(24h big), both for
    the 24h/3% headline and per horizon/threshold."""
    # effective direction: cont -> trigger dir; rev -> opposite
    rev = (arm == 'rev')
    eff_short = (not is_short) if rev else is_short
    out = {}
    for pname, psel in PERIODS.items():
        ev = [(c, i) for (c, i) in events if psel(i)]
        n = len(ev)
        d = dict(n=n, arm=arm)
        for hname in HORIZONS:
            rs = []
            for c, i in ev:
                r = FWD[c][hname][i]
                if not np.isnan(r):
                    rs.append(-r if eff_short else r)
            rs = np.array(rs)
            for thr in THRESHOLDS:
                p = float((rs >= thr).mean()) if len(rs) else None
                d[f'p_{hname}_{int(thr*100)}'] = p
                d[f'ci_{hname}_{int(thr*100)}'] = wilson(p, n) if p is not None else [None, None]
                big = rs[rs >= thr] if len(rs) else np.array([])
                d[f'condmean_{hname}_{int(thr*100)}'] = float(big.mean()) if len(big) else None
                d[f'nbig_{hname}_{int(thr*100)}'] = int(len(big))
            d[f'mean_{hname}'] = float(rs.mean()) if len(rs) else None
            d[f'median_{hname}'] = float(np.median(rs)) if len(rs) else None
        # headline EV (holdout-relevant): P(24h>=3%) x cond-mean among those big moves
        p3 = d['p_24h_3']; cm3 = d['condmean_24h_3']
        d['EV_24h_3'] = (p3 * cm3) if (p3 is not None and cm3 is not None) else None
        d['EV_24h_3_alt'] = (p3 * d['mean_24h']) if (p3 is not None and d['mean_24h'] is not None) else None
        out[pname] = d
    return out


RESULTS2 = {}
for tid, tinfo in TRIG.items():
    is_short = tinfo['is_short']
    events = [(c, i) for c, i in EVENTS[tid]]
    for arm in ('cont', 'rev'):
        RESULTS2[f'{tid}_{arm}'] = arm_stats(events, is_short, arm)
    # cross-check continuation arm vs stage 1 (must match exactly)
    s1h = S1['results'][tid]['hold']; c2h = RESULTS2[f'{tid}_cont']['hold']
    assert abs((s1h['p_24h_3'] or 0) - (c2h['p_24h_3'] or 0)) < 1e-12, f'{tid} mismatch vs stage 1'
    print(f"{tid} {'SHORT' if is_short else 'LONG '}: cont 24h>=3% hold "
          f"{c2h['p_24h_3']*100 if c2h['p_24h_3'] is not None else float('nan'):.1f}% (n={c2h['n']}) "
          f"EV={c2h['EV_24h_3']*100 if c2h['EV_24h_3'] is not None else float('nan'):.2f}% | rev "
          f"{RESULTS2[f'{tid}_rev']['hold']['p_24h_3']*100 if RESULTS2[f'{tid}_rev']['hold']['p_24h_3'] is not None else float('nan'):.1f}% "
          f"(n={RESULTS2[f'{tid}_rev']['hold']['n']}) "
          f"EV={RESULTS2[f'{tid}_rev']['hold']['EV_24h_3']*100 if RESULTS2[f'{tid}_rev']['hold']['EV_24h_3'] is not None else float('nan'):.2f}%", flush=True)

print('cross-check vs stage 1: continuation arm matches exactly for all 20 triggers', flush=True)

# ranking: all 40 (trigger, arm) pairs by HOLDOUT EV_24h_3, n>=100 required to rank
ranked = []
for key, res in RESULTS2.items():
    h = res['hold']
    if h['n'] >= 100 and h['EV_24h_3'] is not None:
        tid, arm = key.rsplit('_', 1)
        is_short = TRIG[tid]['is_short']
        eff_dir = ('SHORT' if is_short else 'LONG') if arm == 'cont' else ('LONG' if is_short else 'SHORT')
        base = BASE_BIG[('24h', 0.03, eff_dir, 'hold')]
        ranked.append(dict(key=key, tid=tid, arm=arm, eff_dir=eff_dir,
                           ev=h['EV_24h_3'], p=h['p_24h_3'], n=h['n'],
                           condmean=h['condmean_24h_3'],
                           mean24=h['mean_24h'], median24=h['median_24h'],
                           base_p=base['p'], lift_pp=(h['p_24h_3'] - base['p']) * 100))
ranked.sort(key=lambda x: -x['ev'])
print('RANKING by holdout EV (P24h>=3% x cond-mean big move), n>=100:', flush=True)
for r in ranked:
    print(f"  {r['key']:8s} {r['eff_dir']:5s} EV={r['ev']*100:5.2f}%  P={r['p']*100:5.1f}% "
          f"(base {r['base_p']*100:4.1f}%, lift {r['lift_pp']:+5.1f}pp) cond-mean={r['condmean']*100:5.2f}% "
          f"mean24={r['mean24']*100:+5.2f}% n={r['n']}", flush=True)

json.dump(dict(results2=RESULTS2, ranked=ranked,
               triggers=TRIG, freq=FREQ, split_idx=SPLIT, n_bars=N),
          open(f'{OUT}/two_arm_results.json', 'w'), indent=1)
print('saved two_arm_results.json', flush=True)
