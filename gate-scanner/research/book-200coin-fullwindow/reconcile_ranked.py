"""Coordinator reconciliation: ranked pattern list on the 200 full-coverage coins.
Reads the six results_{tf}.json, recomputes win% from raw counts (schemas differ
across workers), applies the book's rules: n>=100 to claim, split-sample for >=+5pp,
naive Bonferroni p < 0.05/600. NEUT patterns excluded from direction ranking.
"""
import json, math, os
from math import erf, sqrt

BASE = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns'
BOOK = '/home/hatch/workspace/gate-scanner/research/book-200coin-1000day'

def norm_sf(z):
    return 0.5 * (1 - erf(z / sqrt(2)))

def get_counts(g):
    # returns (n_raw, positives, n_4bar_non_tie, base_pct) or None
    n = g.get('n')
    # positives from any available key
    pos = None
    for k in ('pos_count_4bar', 'positives_4bar'):
        if g.get(k) is not None:
            pos = g[k]; break
    if pos is None:
        up = g.get('up_count_4bar'); down = g.get('down_count_4bar')
        if up is not None and down is not None:
            # positives = direction count: for BULL/CONT-BULL up; BEAR/CONT-BEAR down; NEUT up
            pos = None  # resolved by caller with class
    # non-tie trials: workers define pos_4bar = positives / (n_4bar - ties_4bar)
    # (n_4bar is occurrences with forward data; ties excluded from numerator+denominator)
    n4 = g.get('n_4bar')
    ties = g.get('ties_4bar') or 0
    if n4 is not None:
        n4 = n4 - ties
    if n4 is None and g.get('up_count_4bar') is not None:
        n4 = g['up_count_4bar'] + g['down_count_4bar']
    if n4 is None and g.get('neg_count_4bar') is not None and pos is not None:
        n4 = pos + g['neg_count_4bar']
    base = None
    for k in ('base_pct_4bar', 'base_4bar', 'base_pos_4bar'):
        if g.get(k) is not None:
            base = g[k] if g[k] > 1 else g[k] * 100; break
    return n, pos, n4, base

cells = []
for tf in ['15m','1h','4h','12h','1d','3d']:
    d = json.load(open(f'{BASE}/results_{tf}.json'))
    pats = d['patterns']
    for pid, p in pats.items():
        cls = p.get('class')
        if cls == 'NEUT':
            continue
        g = p['global']
        n, pos, n4, base = get_counts(g)
        # resolve positives for P1 schema (up/down counts only)
        if pos is None:
            up = g.get('up_count_4bar'); down = g.get('down_count_4bar')
            if up is not None:
                pos = up if cls in ('BULL','CONT-BULL') else down
        if n is None or pos is None or n4 is None or base is None:
            print('SKIP', tf, pid, 'missing fields', {k: g.get(k) for k in ('n','n_4bar','pos_count_4bar','positives_4bar','up_count_4bar','base_pos_4bar','base_4bar')})
            continue
        if n4 == 0:
            continue
        win = 100 * pos / n4
        diff = win - base
        # naive z vs base (binomial, p0=base/100, trials=n4)
        p0 = base / 100
        se = math.sqrt(p0*(1-p0)/n4)
        z = (win/100 - p0) / se if se else 0
        pval = norm_sf(abs(z)) * 2
        split = g.get('split_4bar') or {}
        last30 = None
        if isinstance(split, dict):
            last30 = split.get('last30')
            if last30 is not None:
                last30 = last30 * 100 if last30 <= 1 else last30
        cells.append(dict(pattern=pid, name=p.get('name'), cls=cls, tf=tf, n=n, n_4bar=n4,
                          positives=pos, win_pct=round(win,2), base_pct=round(base,2),
                          diff_pp=round(diff,2), z=round(z,2), p=pval,
                          bonferroni=bool(pval < 0.05/600), last30_pct=(round(last30,2) if last30 is not None else None)))

ranked = sorted([c for c in cells if c['n'] >= 100], key=lambda c: -c['diff_pp'])
ge5 = [c for c in ranked if c['diff_pp'] >= 5]
surv = [c for c in ge5 if c['bonferroni'] and c['last30_pct'] is not None and c['last30_pct'] > c['base_pct']]
print(f"claimable cells (n>=100, non-NEUT): {len(ranked)}")
print(f">= +5pp: {len(ge5)}")
print(f"survive naive Bonferroni + last30>base: {len(surv)}")
for c in ge5:
    print(f"{c['pattern']:>4} {c['tf']:>3} win {c['win_pct']:6.2f} base {c['base_pct']:5.2f} diff +{c['diff_pp']:5.2f} n={c['n']:>6} last30={c['last30_pct']} z={c['z']} bonf={c['bonferroni']}")
print("SURVIVORS:", [(c['pattern'], c['tf']) for c in surv])
# worst cells
print("WORST 5:")
for c in sorted(ranked, key=lambda c: c['diff_pp'])[:5]:
    print(f"{c['pattern']:>4} {c['tf']:>3} win {c['win_pct']:6.2f} base {c['base_pct']:5.2f} diff {c['diff_pp']:6.2f} n={c['n']}")

out = {'n_cells_ranked': len(ranked), 'n_ge_5pp': len(ge5), 'n_survivors': len(surv),
       'ranked': ranked, 'ge_5pp': ge5, 'survivors': surv}
json.dump(out, open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/ranked-patterns.json','w'), indent=1)
print('wrote ranked-patterns.json')

# comparison vs book
book = json.load(open(f'{BOOK}/ranked-patterns.json'))
bmap = {(c['pattern'], c['tf']): c for c in book['ranked']}
print(f"\nbook claimable cells: {book['n_cells_ranked']}, book >=+5pp: {book['n_ge_5pp']}")
print("Book >=+5pp cells on full-window (win/diff/n):")
book_ge5 = [c for c in book['ranked'] if c['diff_pp'] >= 5]
for c in book_ge5:
    m = [x for x in ranked if x['pattern']==c['pattern'] and x['tf']==c['tf']]
    if m:
        m=m[0]
        print(f"  {c['pattern']:>4} {c['tf']:>3} book +{c['diff_pp']:5.2f} (n={c['n']}) -> full +{m['diff_pp']:6.2f} win {m['win_pct']:.2f} (n={m['n']}) last30={m['last30_pct']} {'SURVIVES' if m['diff_pp']>=5 else 'DIES'}")
    else:
        print(f"  {c['pattern']:>4} {c['tf']:>3} book +{c['diff_pp']:5.2f} -> NO claimable cell on full-window (n<100 or absent)")
