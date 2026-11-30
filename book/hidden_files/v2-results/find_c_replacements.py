#!/usr/bin/env python3
"""Find v2.1 replacement charts for C patterns whose v1 charts failed
re-verification (see verify_c_v21.json). One pass per pattern over
coin/TF combos in priority order, collecting all needed slots from each
loaded series; stops early when every slot has a good candidate.

Rules (same as the original C chart worker, worker_c.py):
  directional winner: WITH-FULL v2.1, outcome in pattern direction,
    |4-bar move| near 3% (score |aret-0.03|), <= 35%
  NEUT winner: WITH-FULL v2.1, |4-bar move| <= TF median, >= 0.05%
  directional loser: shape, NOT WITH-FULL, outcome against direction,
    |move| near 3%, <= 35%
  NEUT loser: shape, NOT WITH-FULL, |move| >= TF q75, <= 35%
TFs already used by a kept chart for the pattern are avoided first.
C23 is NEVER searched (task: record shortfall, do not force a replacement).
Draws replacements with worker_c.draw_real (same style) and updates
manifest-c.json, keeping a 'replaced_v2p1' note per replaced slot.
"""
import sys, os, json, shutil
from datetime import datetime, timezone
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CHARTS = os.path.join(HIDDEN, 'v2-charts')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HIDDEN, 'v2-charts'))
import verify_c_v21 as V
import v2lib
import worker_c as WC

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
PREFERRED = WC.PREFERRED
MANIFEST = json.load(open(os.path.join(CHARTS, 'manifest-c.json')))
VERIFY = json.load(open(os.path.join(HERE, 'verify_c_v21.json')))
TABLES = json.load(open(os.path.join(HERE, 'v2-chapter-tables-v2.json')))['patterns']
DIST = json.load(open(os.path.join(CHARTS, 'dist_c.json')))
DIR = {pid: {'up': 1, 'down': -1, 'none': 0}[V.CHECKLIST[pid]['direction']] for pid in V.PIDS}

def dt_str(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).strftime('%Y-%m-%d %H:%M')

def tf_order(pid, kind):
    """TFs sorted by abundance for the slot kind (WITH n for winners,
    WITHOUT n for losers), global scope, from the v2.1 chapter tables."""
    cells = TABLES[pid]['cells']
    key = 'full' if kind == 'winner' else 'without'
    order = sorted(TFS, key=lambda tf: -(cells.get(f'{tf}_global_{key}', {}).get('n') or 0))
    return order

def scan_series(pid, coin, tf, ctx, t, O, H, L, C, shape, full, entries):
    """Return list of candidate dicts for this series (all slots)."""
    step = v2lib.TF_STEPS[tf]
    d = DIR[pid]
    valid = np.zeros(len(C), dtype=bool)
    valid[:-4] = (t[4:] - t[:-4] == 4*step)
    ret4 = np.full(len(C), np.nan)
    ret4[:-4] = (C[4:] - C[:-4]) / C[:-4]
    aret = np.abs(ret4)
    pref_pen = 0.0 if coin in PREFERRED else 0.002
    # per-code status masks at any idx: from entries; yearly codes individually
    code_masks = {}
    for tag, mask, _st, codes in entries:
        if tag == 'yearly_pair':
            for code in codes:
                code_masks[code] = V.SPEC_FN[(pid, code)](ctx)
        else:
            for code in codes:
                code_masks[code] = mask
    def cond_at(idx):
        return {c: bool(m[idx]) for c, m in code_masks.items()}
    def mk(idx, kind):
        r = float(ret4[idx])
        cond = cond_at(idx)
        return {'coin': coin, 'tf': tf, 'idx': int(idx), 'ret4': r,
                'date_utc': dt_str(int(t[idx])),
                'cond_met': [c for c, v in cond.items() if v],
                'cond_failed': [c for c, v in cond.items() if not v],
                'cond': cond,
                'occ': {'t': t, 'O': O, 'H': H, 'L': L, 'C': C, 'idx': int(idx),
                        'ret4': r, 'cond': cond, 'entry': float(C[idx])}}
    out = []
    if d == 0:
        med, q75 = DIST[tf]['median_abs_ret4'], DIST[tf]['q75_abs_ret4']
        m = full & valid & (aret <= med) & (aret >= 0.0005)
        for i in np.where(m)[0]:
            out.append(('winner', abs(aret[i]-0.5*med)+pref_pen, mk(i, 'winner')))
        m = shape & (~full) & valid & (aret >= q75) & (aret <= 0.35)
        for i in np.where(m)[0]:
            out.append(('loser', abs(aret[i]-q75)+pref_pen, mk(i, 'loser')))
    else:
        m = full & valid & (ret4*d > 0) & (aret >= 0.005) & (aret <= 0.35)
        for i in np.where(m)[0]:
            out.append(('winner', abs(aret[i]-0.03)+pref_pen, mk(i, 'winner')))
        m = shape & (~full) & valid & (ret4*d < 0) & (aret >= 0.005) & (aret <= 0.35)
        for i in np.where(m)[0]:
            out.append(('loser', abs(aret[i]-0.03)+pref_pen, mk(i, 'loser')))
    return out

def find_for_pattern(pid, need, used_tfs, used_dates, max_loads=90):
    """need: {slot: kind}. Returns {slot: candidate} (best found).
    Keeps the best-so-far candidate per slot; stops early when every slot
    has a good candidate (score <= 0.002); at the end accepts best-so-far
    up to score 0.01 for directional slots, any score for NEUT slots."""
    best = {}  # slot -> (score, cand)
    deferred = {}  # slot -> (score, cand): same-TF-as-another-slot candidates,
                   # used only if no different-TF candidate is found

    def good_enough(slot, score):
        if DIR[pid] == 0:
            return score <= 0.002
        return score <= 0.002

    def acceptable(slot, score):
        if DIR[pid] == 0:
            return True
        return score <= 0.01

    kinds = set(need.values())
    rank = {}
    for tf in TFS:
        r = 0
        for k in kinds:
            r = max(r, tf_order(pid, k).index(tf))
        rank[tf] = r
    tf_list = sorted(TFS, key=lambda tf: (tf in used_tfs, rank[tf]))
    coins = PREFERRED + [c for c in v2lib.COINS_200 if c not in PREFERRED]
    loads = 0
    # coin-major, TF-minor (round-robin across TFs): TF diversity for the
    # slots is reached within the first few coins, instead of spending
    # 200 loads in the most abundant TF before ever trying another one.
    for coin in coins:
        if len(best) == len(need) and all(good_enough(s, sc) for s, (sc, _c) in best.items()):
            break
        for tf in tf_list:
            if len(best) == len(need) and all(good_enough(s, sc) for s, (sc, _c) in best.items()):
                break
            if loads >= max_loads:
                break
            step = v2lib.TF_STEPS[tf]
            try:
                t, O, H, L, C, Vv = v2lib.load_coin(coin, tf)
            except Exception as e:
                print(f'  load fail {tf} {coin}: {e}', flush=True)
                continue
            loads += 1
            if len(C) < 30:
                continue
            ctx = V.prep2(t, O, H, L, C, Vv, step)
            idx = np.arange(24, len(C))
            idx = idx[(t[idx] - t[idx-20] == 20*step)]
            det = v2lib._W1.detect40(O, H, L, C, idx)
            shape = np.zeros(len(C), dtype=bool)
            shape[idx] = det[pid]
            if not shape.any():
                continue
            entries = V.cond_entries(pid, ctx)
            full = shape.copy() & ctx['contig20']
            for _tag, mask, _st, _codes in entries:
                full &= mask
            cands = scan_series(pid, coin, tf, ctx, t, O, H, L, C, shape, full, entries)
            taken = {(c['coin'], c['tf'], c['idx']) for _sc, c in best.values()}
            for kind, score, cand in sorted(cands, key=lambda x: x[1]):
                if (cand['coin'], cand['tf'], cand['date_utc']) in used_dates:
                    continue
                if (cand['coin'], cand['tf'], cand['idx']) in taken:
                    continue  # one occurrence cannot fill two slots
                for slot, k in need.items():
                    if k != kind:
                        continue
                    if slot in best and score >= best[slot][0]:
                        continue
                    # prefer a TF different from every other slot's best
                    conflict = any(s2 != slot and s2 in best and best[s2][1]['tf'] == cand['tf']
                                   for s2 in need)
                    if conflict:
                        if slot not in deferred or score < deferred[slot][0]:
                            deferred[slot] = (score, cand)
                        continue
                    if slot not in best or score < best[slot][0]:
                        best[slot] = (score, cand)
                        taken.add((cand['coin'], cand['tf'], cand['idx']))
                        break  # one occurrence fills at most one slot
            if best:
                print(f'  {pid} after {coin} {tf} ({loads} loads): best=' +
                      ', '.join(f"{s}:{sc:.4f} {c['coin']} {c['tf']}" for s, (sc, c) in best.items()), flush=True)
        print(f'  {pid}: scanned coin {coin} ({loads} loads), best slots {sorted(best)}', flush=True)
    found = {}
    for slot, (score, cand) in best.items():
        if acceptable(slot, score):
            found[slot] = cand
            used_dates.add((cand['coin'], cand['tf'], cand['date_utc']))
            used_tfs.add(cand['tf'])
            print(f'  ACCEPT {pid} {slot}: {cand["coin"]} {cand["tf"]} {cand["date_utc"]} '
                  f'ret4={cand["ret4"]*100:+.2f}% score={score:.4f}', flush=True)
        else:
            print(f'  REJECT (score too far) {pid} {slot}: score={score:.4f} {cand["coin"]} {cand["tf"]}', flush=True)
    for slot, (score, cand) in deferred.items():
        if slot in found:
            continue
        if (cand['coin'], cand['tf'], cand['date_utc']) in used_dates:
            continue
        if any(c['coin'] == cand['coin'] and c['tf'] == cand['tf'] and c['idx'] == cand['idx']
               for c in found.values()):
            continue  # same occurrence already fills another slot
        if acceptable(slot, score):
            found[slot] = cand
            used_dates.add((cand['coin'], cand['tf'], cand['date_utc']))
            used_tfs.add(cand['tf'])
            print(f'  ACCEPT (same-TF fallback) {pid} {slot}: {cand["coin"]} {cand["tf"]} {cand["date_utc"]} '
                  f'ret4={cand["ret4"]*100:+.2f}% score={score:.4f}', flush=True)
    return found, loads

def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    new_manifest = json.loads(json.dumps(MANIFEST))
    report = {}
    for entry in new_manifest:
        pid = entry['id']
        if only and pid not in only:
            continue
        ver = VERIFY[pid]['charts']
        done = entry.get('replaced_v2p1') or {}
        need = {}
        for slot in ('winner1', 'winner2', 'loser'):
            if ver[slot].get('kept') is False and slot not in done:
                need[slot] = 'winner' if slot.startswith('winner') else 'loser'
        if not need and pid != 'C23':
            report[pid] = {'replaced': {}, 'note': 'all charts kept'}
            continue
        if pid == 'C23' and done:
            report[pid] = {'replaced': {}, 'note': 'SHORTFALL already recorded'}
            continue
        if pid == 'C23':
            # task: record shortfall, never force a replacement
            entry['shortfall'] = ('No WITH-FULL-v2.1 winner exists in 1000 days of data '
                                  '(pooled WITH-FULL-v2.1 n = 0): the combined checklist '
                                  'leaves zero qualifying cases, so no with-checklist winning '
                                  'example can be shown. The two winner charts below are '
                                  'shape occurrences from the earlier test and do not meet '
                                  'the final checklist.')
            entry['replaced_v2p1'] = {'winner1': 'shortfall — no WITH-FULL-v2.1 winner exists (pooled n=0); chart kept as a shape example only',
                                      'winner2': 'shortfall — no WITH-FULL-v2.1 winner exists (pooled n=0); chart kept as a shape example only'}
            report[pid] = {'replaced': {}, 'note': 'SHORTFALL: no v2.1 winner exists (pooled WITH n=0); winners kept as shape examples only, shortfall recorded'}
            print(f'{pid}: SHORTFALL, no search', flush=True)
            continue
        used_tfs = {entry[s]['tf'] for s in ('winner1', 'winner2', 'loser')
                    if entry.get(s) and ver[s].get('kept')}
        used_dates = {(entry[s]['coin'], entry[s]['tf'], entry[s]['date_utc'])
                      for s in ('winner1', 'winner2', 'loser') if entry.get(s)}
        found, loads = find_for_pattern(pid, need, used_tfs, used_dates)
        entry.setdefault('replaced_v2p1', {})
        for slot, cand in found.items():
            old = entry.get(slot)
            kind = 'winner' if slot.startswith('winner') else 'loser'
            fname = f'{slot}.png'
            WC.draw_real(cand['occ'], pid, cand['tf'], cand['coin'], fname, kind)
            new_entry = {'file': f'v2-charts/{pid}/{fname}', 'coin': cand['coin'], 'tf': cand['tf'],
                         'date_utc': cand['date_utc']}
            if DIR[pid] == 0:
                new_entry['abs_move_4bar_pct'] = round(abs(cand['ret4'])*100, 4)
            else:
                new_entry['outcome_4bar_pct'] = round(cand['ret4']*100, 4)
            if kind == 'winner':
                new_entry['conditions_met'] = cand['cond_met']
            else:
                new_entry['conditions_failed'] = cand['cond_failed']
            entry['replaced_v2p1'][slot] = {
                'old': ({'coin': old['coin'], 'tf': old['tf'], 'date_utc': old['date_utc']} if old else None),
                'new': {'coin': cand['coin'], 'tf': cand['tf'], 'date_utc': cand['date_utc']},
                'reason': (f"v1 chart failed v2.1 re-verification ({ver[slot].get('reason')}); "
                           f"replaced with a WITH-FULL-v2.1 occurrence" if kind == 'winner' else
                           f"v1 chart failed v2.1 re-verification ({ver[slot].get('reason')}); "
                           f"replaced with a shape occurrence that violates the v2.1 checklist")}
            entry[slot] = new_entry
            print(f'{pid} {slot} REPLACED {old["coin"] if old else None} {old["tf"] if old else None} {old["date_utc"] if old else None} -> {cand["coin"]} {cand["tf"]} {cand["date_utc"]}', flush=True)
        missing = [s for s in need if s not in found]
        for slot in missing:
            entry.setdefault('replaced_v2p1', {})[slot] = (
                f"shortfall — no qualifying v2.1 replacement found in {loads} series scanned; "
                f"v1 chart kept as a shape example only ({ver[slot].get('reason')})")
            note = (f'No qualifying v2.1 replacement for {slot} found '
                    f'({ver[slot].get("reason")}); v1 chart kept as a shape example only.')
            entry['shortfall'] = (entry.get('shortfall') + ' ' + note) if entry.get('shortfall') else note
            print(f'{pid} {slot} SHORTFALL: {note}', flush=True)
        report[pid] = {'replaced': {s: found[s]['coin'] + ' ' + found[s]['tf'] + ' ' + found[s]['date_utc'] for s in found},
                       'missing': missing, 'loads': loads}
    # backup original manifest once
    bak = os.path.join(CHARTS, 'manifest-c-v1.json')
    if not os.path.exists(bak):
        shutil.copy(os.path.join(CHARTS, 'manifest-c.json'), bak)
    json.dump(new_manifest, open(os.path.join(CHARTS, 'manifest-c.json'), 'w'), indent=1)
    json.dump(report, open(os.path.join(HERE, 'replacements_c_v21.json'), 'w'), indent=1)
    print('MANIFEST UPDATED', flush=True)
    print(json.dumps(report, indent=1), flush=True)

if __name__ == '__main__':
    main()
