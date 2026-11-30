#!/usr/bin/env python3
"""Summarise results_4h.json / results_12h.json for results_4h_12h.md.
Reads only the delivered JSONs (numbers in the md are verified against them).
"""
import json, math

def ztest(p, b, n):
    if n == 0 or b in (0, 1):
        return None, None
    se = math.sqrt(b * (1 - b) / n)
    z = (p - b) / se
    # two-sided normal p
    pval = math.erfc(abs(z) / math.sqrt(2))
    return z, pval

for tf in ('4h', '12h'):
    d = json.load(open(f'results_{tf}.json'))
    g = d['base_rates']['global']
    print(f'=== {tf} ===')
    print(f"bars={d['total_bars']} base_up4={g['up_4bar']:.4f} base_up1={g['up_1bar']:.4f} "
          f"mismatch={d['open_eq_prev_close_mismatches_total']} litgap={d['strict_gap_beyond_prior_range_total']} "
          f"clear5pp={d['cells_clearing_5pp_4bar_n100']}")
    rows = []
    neut = []
    for pid, v in d['patterns'].items():
        gl = v['global']
        n = gl['n']
        if v['class'] == 'NEUT':
            neut.append((pid, v['name'], n, gl['up_4bar'], gl['down_4bar'], gl['up_1bar']))
            continue
        if n < 100 or gl['pos_4bar'] is None:
            continue
        base = g['up_4bar'] if v['class'] in ('BULL', 'CONT-BULL') else 1 - g['up_4bar']
        diff = gl['pos_4bar'] - base
        z, pv = ztest(gl['pos_4bar'], base, gl['n_4bar'] - gl['ties_4bar'])
        rows.append((diff, pid, v['name'], v['class'], n, gl['n_4bar'], gl['pos_4bar'],
                     gl['pos_1bar'], base, gl['split_4bar'], z, pv, v['top_coin'],
                     v['per_coin']))
    rows.sort(reverse=True)
    print(f'-- TOP 10 by (pos4-base), n>=100 (of {len(rows)} directional cells with n>=100) --')
    for r in rows[:10]:
        print(f"  {r[1]:4s} {r[2][:34]:34s} {r[3]:9s} n={r[4]:6d} pos4={r[6]:.4f} base={r[8]:.4f} diff={r[0]*100:+.2f}pp pos1={r[7] if r[7] is None else round(r[7],4)} z={r[10]:.2f} p={r[11]:.2g} top={r[12]}")
    print('-- BOTTOM 10 --')
    for r in rows[-10:]:
        print(f"  {r[1]:4s} {r[2][:34]:34s} {r[3]:9s} n={r[4]:6d} pos4={r[6]:.4f} base={r[8]:.4f} diff={r[0]*100:+.2f}pp pos1={r[7] if r[7] is None else round(r[7],4)} z={r[10]:.2f} p={r[11]:.2g} top={r[12]}")
    print('-- ALL >= +5pp (4-bar, n>=100) with split-sample + per-coin --')
    for r in rows:
        if r[0] >= 0.05:
            sp = r[9]
            sp_s = f"split first70={sp['first70']:.4f} last30={sp['last30']:.4f}" if sp else "split=None"
            print(f"  {r[1]:4s} {r[2][:34]:34s} n={r[4]:6d} pos4={r[6]:.4f} base={r[8]:.4f} diff={r[0]*100:+.2f}pp z={r[10]:.2f} p={r[11]:.2g} {sp_s}")
            for co, cell in r[13].items():
                if cell['n'] >= 100 and cell['pos_4bar'] is not None:
                    print(f"      {co:4s} n={cell['n']:6d} pos4={cell['pos_4bar']:.4f} pos1={cell['pos_1bar']:.4f}")
                else:
                    print(f"      {co:4s} n={cell['n']:6d} (n<100 or no rate)")
    print('-- NEUT patterns (P(up)/P(down) 4-bar, n>=100 only) --')
    for pid, name, n, up4, dn4, up1 in neut:
        print(f"  {pid:4s} {name[:30]:30s} n={n:6d} up4={up4 if up4 is None else round(up4,4)} down4={dn4 if dn4 is None else round(dn4,4)} up1={up1 if up1 is None else round(up1,4)}")
    print('-- zero-n patterns --')
    print(' ', [pid for pid, v in d['patterns'].items() if v['global']['n'] == 0])
    print('-- n<100 patterns (count) --')
    print(' ', sum(1 for v in d['patterns'].values() if v['global']['n'] < 100),
          [pid for pid, v in d['patterns'].items() if v['global']['n'] < 100])
    # 1-bar >= +5pp count (context only)
    c1 = sum(1 for r in rows if r[7] is not None and (r[7] - (g['up_1bar'] if r[3] in ('BULL','CONT-BULL') else 1-g['up_1bar'])) >= 0.05)
    print(f'-- 1-bar >= +5pp cells (n>=100): {c1}')
