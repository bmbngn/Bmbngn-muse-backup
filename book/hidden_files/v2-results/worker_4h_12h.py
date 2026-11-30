import sys, json, math
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results')
import numpy as np
import v2lib

OUTDIR = '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results'
COINS = v2lib.COINS_200
PIDS = sorted(v2lib._CHECKLIST.keys())
assert len(PIDS) == 100, len(PIDS)

def arm_dict(st, neut):
    d = {
        'n_occ': st['n_occurrences'],
        'n': st['n'],
        'pos': st['pos'],
        'ties': st['ties'],
        'win_pct': (st['win'] * 100.0) if st['win'] is not None else None,
        'base_pct': (st['base'] * 100.0) if st['base'] is not None else None,
    }
    if neut:
        d['pos'] = None
        d['win_pct'] = None
        d['up_pct'] = (st['up'] * 100.0) if st['up'] is not None else None
        d['down_pct'] = (st['down'] * 100.0) if st['down'] is not None else None
        d['up_count'] = st['up_count']
        d['down_count'] = st['down_count']
    return d

def run_tf(tf):
    step = v2lib.TF_STEPS[tf]
    bars_per_coin = {}
    vol_bad = []
    total_bars = 0
    # pooled accumulators per pid/arm/scope: [n_occ, n, pos, ties, up_c, dn_c, base_up_c, base_dn_c, base_ties, base_n]
    scopes = ['global', 'btc']
    arms = ['without', 'full', 'gates']
    acc = {pid: {s: {a: dict(n_occ=0, n=0, pos=0, ties=0, up_c=0, dn_c=0) for a in arms} for s in scopes} for pid in PIDS}
    base_acc = {s: dict(up=0, dn=0, ties=0, n=0) for s in scopes}
    for ci, coin in enumerate(COINS):
        t, O, H, L, C, V = v2lib.load_coin(coin, tf)
        bars_per_coin[coin] = int(len(C))
        total_bars += len(C)
        vr = v2lib.volume_report(t, O, H, L, C, V)
        if not vr['volume_ok']:
            vol_bad.append(coin)
        ctx = v2lib.prep(t, O, H, L, C, V, step)
        shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
        scope = 'btc' if coin == 'BTC' else None
        for pid in PIDS:
            info = v2lib._CHECKLIST[pid]
            direction = info['direction']
            shape = shapes[pid]
            full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t, step_ms=step, shape=shape, ctx=ctx)
            for arm, mask in (('without', shape), ('full', full), ('gates', gates)):
                st = v2lib.outcome_stats(mask, C, t, step, direction)
                for s in (['global'] + ([scope] if scope else [])):
                    a = acc[pid][s][arm]
                    a['n_occ'] += st['n_occurrences']
                    a['n'] += st['n']
                    a['ties'] += st['ties']
                    a['up_c'] += st['up_count']
                    a['dn_c'] += st['down_count']
                    if st['pos'] is not None:
                        a['pos'] += st['pos']
                # base counts (same for all arms/patterns; take once, first pid only)
                if arm == 'without' and pid == PIDS[0]:
                    b_up = int(round(st['base_up'] * (st['base_n'] - st['base_ties']))) if st['base_up'] is not None else 0
                    b_dn = int(round(st['base_down'] * (st['base_n'] - st['base_ties']))) if st['base_down'] is not None else 0
                    for s in (['global'] + ([scope] if scope else [])):
                        ba = base_acc[s]
                        ba['up'] += b_up; ba['dn'] += b_dn; ba['ties'] += st['base_ties']; ba['n'] += st['base_n']
        if (ci + 1) % 50 == 0:
            print(f'{tf}: {ci+1}/200 coins', flush=True)

    def pct(num, den):
        return (num / den * 100.0) if den else None

    def build_scope(pid, s):
        info = v2lib._CHECKLIST[pid]
        neut = bool(info.get('neut', False)) or info['direction'] == 'none'
        ba = base_acc[s]
        bden = ba['up'] + ba['dn']
        base_up_pct = pct(ba['up'], bden)
        base_dn_pct = pct(ba['dn'], bden)
        out = {}
        for arm in arms:
            a = acc[pid][s][arm]
            den = a['n'] - a['ties']
            if neut:
                d = {'n_occ': a['n_occ'], 'n': a['n'], 'pos': None, 'ties': a['ties'],
                     'win_pct': None, 'base_pct': None,
                     'up_pct': pct(a['up_c'], den), 'down_pct': pct(a['dn_c'], den),
                     'up_count': a['up_c'], 'down_count': a['dn_c']}
            else:
                d = {'n_occ': a['n_occ'], 'n': a['n'], 'pos': a['pos'], 'ties': a['ties'],
                     'win_pct': pct(a['pos'], den),
                     'base_pct': base_up_pct if info['direction'] == 'up' else base_dn_pct}
            out[arm] = d
        return out

    base_rates = {}
    for s in scopes:
        ba = base_acc[s]
        bden = ba['up'] + ba['dn']
        base_rates[s] = {'up_4bar': pct(ba['up'], bden), 'down_4bar': pct(ba['dn'], bden),
                         'n_4bar': ba['n'], 'ties_4bar': ba['ties']}

    patterns = {}
    for pid in PIDS:
        info = v2lib._CHECKLIST[pid]
        patterns[pid] = {
            'name': info['name'], 'class': info['class'],
            'direction': info['direction'],
            'neut': bool(info.get('neut', False)) or info['direction'] == 'none',
            'global': build_scope(pid, 'global'),
            'btc': build_scope(pid, 'btc'),
        }
    result = {'timeframe': tf, 'coins': 200, 'coin_list': COINS,
              'bars_per_coin': bars_per_coin, 'total_bars': total_bars,
              'volume_ok_false_coins': vol_bad,
              'base_rates': base_rates, 'patterns': patterns}
    path = f'{OUTDIR}/results_{tf}.json'
    with open(path, 'w') as f:
        json.dump(result, f)
    print(f'{tf}: wrote {path} total_bars={total_bars} vol_bad={vol_bad}')
    return result

if __name__ == '__main__':
    for tf in sys.argv[1:]:
        run_tf(tf)
