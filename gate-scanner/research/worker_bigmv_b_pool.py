"""Pool worker_bigmv_b_{btc,eth,bnb}.json and print report tables.
Pooled rates are exact weighted averages of per-coin counts (hits = hit*n).
Pooled split = union of the per-coin 70/30 splits.
"""
import json

D = '/home/hatch/workspace/gate-scanner/research'
coins = ['BTC', 'ETH', 'BNB']
data = {}
for c in coins:
    with open(f'{D}/worker_bigmv_b_{c.lower()}.json') as fh:
        data[c] = json.load(fh)


def pool(key, sub=None):
    """key: 'test5'/'test6' cell; sub None -> the agg dict itself."""
    tot_n = tot_h = tot_n1 = tot_h1 = tot_n2 = tot_h2 = tot_big = tot_bighit = 0
    for c in coins:
        a = data[c][key] if sub is None else data[c][key][sub]
        n = a['n']
        if n == 0:
            continue
        tot_n += n
        tot_h += round(a['hit'] * n) if a['hit'] is not None else 0
        tot_n1 += a['n1']; tot_h1 += round(a['hit1'] * a['n1']) if a['hit1'] is not None else 0
        tot_n2 += a['n2']; tot_h2 += round(a['hit2'] * a['n2']) if a['hit2'] is not None else 0
        tot_big += a['n_big']; tot_bighit += round(a['big_hit_rate'] * a['n_big']) if a['big_hit_rate'] is not None else 0
    def r(h, n):
        return h / n if n else None
    return {'n': tot_n, 'hit': r(tot_h, tot_n), 'hit1': r(tot_h1, tot_n1), 'n1': tot_n1,
            'hit2': r(tot_h2, tot_n2), 'n2': tot_n2,
            'big_rate': tot_big / tot_n if tot_n else None,
            'big_hit_rate': r(tot_bighit, tot_big), 'n_big': tot_big}


def fmt(x):
    return f'{x * 100:.1f}%' if x is not None else '—'


def row(label, a, base):
    n = a['n']
    flag = '' if n >= 100 else '  [n<100 INCONCLUSIVE]'
    print(f'{label:28s} n={n:5d} hit={fmt(a["hit"]):>6s} base={fmt(base):>6s} '
          f'70%={fmt(a["hit1"])} (n={a["n1"]})  30%={fmt(a["hit2"])} (n={a["n2"]})'
          f'  big={fmt(a["big_rate"])} big-hit={fmt(a["big_hit_rate"])} (n_big={a["n_big"]}){flag}')


for c in coins + ['POOLED']:
    d = data[c] if c != 'POOLED' else None
    if c == 'POOLED':
        base_up = sum(round(data[x]['base_up'] * data[x]['n_outcomes']) for x in coins) / \
            sum(data[x]['n_outcomes'] for x in coins)
        base_big = sum(round(data[x]['base_big'] * data[x]['n_outcomes']) for x in coins) / \
            sum(data[x]['n_outcomes'] for x in coins)
    else:
        base_up = d['base_up']; base_big = d['base_big']
    print(f'\n=== {c} ===  outcomes={d["n_outcomes"] if d else 2400} '
          f'base_up={base_up:.3f} base_big(|r|>=3%)={base_big:.3f} '
          f'levels={d["level_stats"] if d else "30 (11+8+11)"} '
          f'e: no-level={d["e_no_level"] if d else sum(data[x]["e_no_level"] for x in coins)} '
          f'far={d["e_far"] if d else sum(data[x]["e_far"] for x in coins)}')
    print('--- Test 5: monthly bias -> next-day direction ---')
    for k, lab in [('a', '(a) S held -> UP'), ('b', '(b) R held -> DOWN'),
                   ('c', '(c) S broken -> DOWN'), ('d', '(d) R broken -> UP'),
                   ('break_day', 'break day (fresh) -> break dir'),
                   ('all_pred', 'ALL predicted (a+b+c+d)')]:
        a = d['test5'][k] if d else pool('test5', k)
        row(lab, a, base_up)
    print('  (e) no anchor: n only (no prediction) =',
          d['test5']['e']['n'] if d else pool('test5', 'e')['n'])
    print('--- Test 6: RSI(14) -> next-day direction ---')
    for k, lab in [('lt25', 'RSI<25 -> UP'), ('lt30', 'RSI<30 -> UP'),
                   ('gt70', 'RSI>70 -> DOWN'), ('gt75', 'RSI>75 -> DOWN'),
                   ('mid', 'RSI 30-70 (no pred; up-rate shown)')]:
        a = d['test6'][k] if d else pool('test6', k)
        row(lab, a, base_up)
