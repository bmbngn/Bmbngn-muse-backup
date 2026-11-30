#!/usr/bin/env python3
"""Phase 9 reconciliation: build the 60x8 global table + rankings +
cross-timeframe survival analysis from results_{15m,1h,4h,12h}.json.
Writes phase9/reconcile.json (machine-readable) and prints summaries.
"""
import json, os
P9 = '/home/hatch/workspace/gate-scanner/research/phase9'
TFS = ['15m', '1h', '4h', '12h']
D = {tf: json.load(open(os.path.join(P9, f'results_{tf}.json'))) for tf in TFS}

def base_for(d, pid):
    cls = d['patterns'][pid]['class']
    b = d['base_rates']['global']['up_4bar']
    if cls in ('BULL', 'CONT-BULL'):
        return b
    if cls in ('BEAR', 'CONT-BEAR'):
        return 1 - b
    return None  # NEUT

def diff(d, pid):
    g = d['patterns'][pid]['global']
    b = base_for(d, pid)
    if g['pos_4bar'] is None or b is None:
        return None
    return (g['pos_4bar'] - b) * 100

out = {'patterns': {}}
for pid in D['15m']['patterns']:
    name = D['15m']['patterns'][pid]['name']
    cls = D['15m']['patterns'][pid]['class']
    entry = {'name': name, 'class': cls, 'cells': {}}
    for tf in TFS:
        g = D[tf]['patterns'][pid]['global']
        b = base_for(D[tf], pid)
        entry['cells'][tf] = {
            'n': g['n'], 'n_4bar': g.get('n_4bar'), 'pos_4bar': g.get('pos_4bar'),
            'pos_1bar': g.get('pos_1bar'),
            'base_up_4bar': D[tf]['base_rates']['global']['up_4bar'],
            'base_4bar': b, 'diff_pp': diff(D[tf], pid),
            'split_4bar': g.get('split_4bar'),
            'up_4bar': g.get('up_4bar'),
        }
    # per-coin BTC/ETH/BNB global diffs (4-bar primary)
    entry['per_coin'] = {}
    for coin in ('BTC', 'ETH', 'BNB'):
        entry['per_coin'][coin] = {}
        for tf in TFS:
            pc = D[tf]['patterns'][pid]['per_coin'][coin]
            b = D[tf]['base_rates']['per_coin'][coin]['up_4bar']
            if cls in ('BULL', 'CONT-BULL'):
                bb = b
            elif cls in ('BEAR', 'CONT-BEAR'):
                bb = 1 - b
            else:
                bb = None
            entry['per_coin'][coin][tf] = {
                'n': pc['n'], 'pos_4bar': pc.get('pos_4bar'),
                'diff_pp': ((pc['pos_4bar'] - bb) * 100
                            if pc.get('pos_4bar') is not None and bb is not None else None),
            }
    out['patterns'][pid] = entry

# rankings per timeframe (directional only, n>=100)
for tf in TFS:
    rows = []
    for pid, e in out['patterns'].items():
        if e['class'] == 'NEUT':
            continue
        c = e['cells'][tf]
        if c['n'] >= 100 and c['diff_pp'] is not None:
            rows.append((c['diff_pp'], pid, e['name'], c['n'], c['pos_4bar'],
                         c['split_4bar']))
    rows.sort(reverse=True)
    out[f'rank_{tf}'] = [{'diff_pp': round(r[0], 2), 'id': r[1], 'name': r[2],
                          'n': r[3], 'pos_4bar': r[4], 'split_4bar': r[5]}
                         for r in rows]
    print(f"--- {tf} top 5 (n>=100) ---")
    for r in rows[:5]:
        print(f"  {r[1]} {r[2]}: {r[0]:+.2f}pp n={r[3]} split={r[5]}")
    print(f"--- {tf} bottom 5 (n>=100) ---")
    for r in rows[-5:]:
        print(f"  {r[1]} {r[2]}: {r[0]:+.2f}pp n={r[3]} split={r[5]}")

# >=5pp at n>=100 per timeframe + split stability
print("\n=== >=+5pp at n>=100 (global, 4-bar) ===")
for tf in TFS:
    hits = [r for r in out[f'rank_{tf}'] if r['diff_pp'] >= 5]
    print(f"{tf}: {len(hits)}")
    for r in hits:
        print(f"  {r['id']} {r['name']}: {r['diff_pp']:+.2f}pp n={r['n']} split={r['split_4bar']}")

# cross-timeframe survival: patterns with diff>=+5pp at n>=100 on >=1 tf
print("\n=== cross-timeframe sign consistency (global diffs, pp) ===")
for pid, e in out['patterns'].items():
    if e['class'] == 'NEUT':
        continue
    ds = {tf: e['cells'][tf]['diff_pp'] for tf in TFS}
    ns = {tf: e['cells'][tf]['n'] for tf in TFS}
    strong = [tf for tf in TFS if ds[tf] is not None and ds[tf] >= 5 and ns[tf] >= 100]
    if strong:
        print(f"{pid} {e['name']}: " + ", ".join(
            f"{tf}:{ds[tf]:+.1f}(n={ns[tf]})" if ds[tf] is not None else f"{tf}:--"
            for tf in TFS) + f"  STRONG@{strong}")

# extinct / near-zero patterns
print("\n=== total global n across all 4 timeframes ===")
tot = sorted(((sum(out['patterns'][pid]['cells'][tf]['n'] for tf in TFS), pid,
               out['patterns'][pid]['name']) for pid in out['patterns']))
for t, pid, name in tot[:15]:
    print(f"  {pid} {name}: total n={t} " +
          " ".join(f"{tf}={out['patterns'][pid]['cells'][tf]['n']}" for tf in TFS))

# per-coin extremes: count cells with |diff|>=5pp at n>=100 (multiple-comparison context)
cnt = 0; tot_cells = 0
for pid, e in out['patterns'].items():
    if e['class'] == 'NEUT':
        continue
    for coin in ('BTC', 'ETH', 'BNB'):
        for tf in TFS:
            c = e['per_coin'][coin][tf]
            tot_cells += 1
            if c['n'] >= 100 and c['diff_pp'] is not None and abs(c['diff_pp']) >= 5:
                cnt += 1
print(f"\nper-coin (BTC/ETH/BNB) cells with |diff|>=5pp at n>=100: {cnt} of {tot_cells}")
# NEUT deviations
print("\n=== NEUT patterns: P(up) 4-bar vs base (pp) ===")
for pid, e in out['patterns'].items():
    if e['class'] != 'NEUT':
        continue
    print(f"{pid} {e['name']}: " + ", ".join(
        f"{tf}:{(e['cells'][tf]['up_4bar'] - e['cells'][tf]['base_up_4bar'])*100:+.2f}pp"
        f"(n={e['cells'][tf]['n']})" if e['cells'][tf]['up_4bar'] is not None else f"{tf}:--"
        for tf in TFS))

json.dump(out, open(os.path.join(P9, 'reconcile.json'), 'w'), indent=1)
print("\nwrote reconcile.json")
