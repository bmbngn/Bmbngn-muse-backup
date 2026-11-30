#!/usr/bin/env python3
"""Second-chance replacement scan for C patterns whose first-chance
90-load search shortfalled. Targets the TFs that actually hold WITH
occurrences (from the v2.1 tables) and scans ALL coins in those TFs,
with a relaxed acceptance score (<=0.02, i.e. 1-5% move) since the
strict 2-4% window found nothing in the first pass.

Reuses find_c_replacements.scan_series / loading (same masks, same
draw call). Updates manifest-c.json in place, one pattern at a time,
replacing the first-pass shortfall string with a replaced_v2p1 dict on
success, or refreshing the shortfall string on continued failure.

Usage:
  python3 find_c_second_chance.py '{"pid":"C24","slots":["winner1","winner2"],"tfs":["15m","1h"]}' ...
Env: MAX_SCORE (default 0.02), MAX_LOADS (default 250).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import find_c_replacements as FR
import verify_c_v21 as V
import v2lib
import worker_c as WC

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CHARTS = os.path.join(HIDDEN, 'v2-charts')
MANIFEST_PATH = os.path.join(CHARTS, 'manifest-c.json')
VERIFY = json.load(open(os.path.join(HERE, 'verify_c_v21.json')))
MANIFEST = json.load(open(MANIFEST_PATH))
BY_ID = {e['id']: e for e in MANIFEST}
COINS = FR.PREFERRED + [c for c in v2lib.COINS_200 if c not in FR.PREFERRED]

def scan_one(pid, coin, tf):
    """All winner candidates in one series, via the first-pass scanner."""
    step = v2lib.TF_STEPS[tf]
    try:
        t, O, H, L, C, Vv = v2lib.load_coin(coin, tf)
    except Exception:
        return []
    if len(C) < 30:
        return []
    ctx = V.prep2(t, O, H, L, C, Vv, step)
    idx = np.arange(24, len(C))
    idx = idx[(t[idx] - t[idx - 20] == 20 * step)]
    det = v2lib._W1.detect40(O, H, L, C, idx)
    shape = np.zeros(len(C), dtype=bool)
    shape[idx] = det[pid]
    if not shape.any():
        return []
    entries = V.cond_entries(pid, ctx)
    full = shape.copy() & ctx['contig20']
    for _tag, mask, _st, _codes in entries:
        full &= mask
    return FR.scan_series(pid, coin, tf, ctx, t, O, H, L, C, shape, full, entries)

def main():
    specs = [json.loads(a) for a in sys.argv[1:]]
    max_score = float(os.environ.get('MAX_SCORE', '0.02'))
    max_loads = int(os.environ.get('MAX_LOADS', '250'))
    orig = json.load(open(os.path.join(CHARTS, 'manifest-c-v1.json')))
    orig_by_id = {e['id']: e for e in orig}
    for spec in specs:
        pid, slots, tfs = spec['pid'], spec['slots'], spec['tfs']
        print(f"== {pid} slots={slots} tfs={tfs} max_score={max_score}", flush=True)
        entry = BY_ID[pid]
        ver = VERIFY[pid]['charts']
        # occurrences already used by kept/other charts in this pattern
        used = {(entry[s]['coin'], entry[s]['tf'], entry[s]['date_utc'])
                for s in ('winner1', 'winner2', 'loser') if entry.get(s)}
        best = {}
        deferred = {}
        loads = 0
        for tf in tfs:
            if len(best) == len(slots) and all(sc <= 0.01 for sc, _ in best.values()):
                break
            for coin in COINS:
                if loads >= max_loads:
                    break
                if len(best) == len(slots) and all(sc <= 0.01 for sc, _ in best.values()):
                    break
                loads += 1
                for kind, score, cand in scan_one(pid, coin, tf):
                    if kind != 'winner':
                        continue
                    if (cand['coin'], cand['tf'], cand['date_utc']) in used:
                        continue
                    if score > max_score:
                        continue
                    for slot in slots:
                        if any(c['coin'] == cand['coin'] and c['tf'] == cand['tf']
                               and c['idx'] == cand['idx'] for _s, (_sc2, c) in best.items()):
                            continue
                        if slot not in best or score < best[slot][0]:
                            best[slot] = (score, cand)
                            break
                if loads % 25 == 0:
                    print(f"  {pid} {tf} loads={loads} best="
                          f"{ {s: round(sc, 4) for s, (sc, _c) in best.items()} }", flush=True)
        for slot in slots:
            if slot in best:
                score, cand = best[slot]
                old = orig_by_id[pid].get(slot) or entry.get(slot)
                fname = f'{slot}.png'
                WC.draw_real(cand['occ'], pid, cand['tf'], cand['coin'], fname, 'winner')
                new_entry = {'file': f'v2-charts/{pid}/{fname}', 'coin': cand['coin'],
                             'tf': cand['tf'], 'date_utc': cand['date_utc']}
                if FR.DIR[pid] == 0:
                    new_entry['abs_move_4bar_pct'] = round(abs(cand['ret4']) * 100, 4)
                else:
                    new_entry['outcome_4bar_pct'] = round(cand['ret4'] * 100, 4)
                new_entry['conditions_met'] = cand['cond_met']
                kept_tf = None
                for s in ('winner1', 'winner2'):
                    if s != slot and (entry.get(s) or {}).get('tf'):
                        kept_tf = entry[s]['tf']
                note = (f"v1 chart failed v2.1 re-verification ({ver[slot].get('reason')}); "
                        f"replaced with a WITH-FULL-v2.1 occurrence found in a targeted "
                        f"all-coin scan of {cand['tf']} (4-bar move {cand['ret4']*100:+.2f}%, "
                        f"outside the usual 2-4% window)")
                if kept_tf and cand['tf'] == kept_tf:
                    note += (f"; same timeframe as the other winner chart ({cand['tf']}) — "
                             f"no qualifying example was found on a different timeframe")
                entry.setdefault('replaced_v2p1', {})[slot] = {
                    'old': {'coin': old['coin'], 'tf': old['tf'], 'date_utc': old['date_utc']} if old else None,
                    'new': {'coin': cand['coin'], 'tf': cand['tf'], 'date_utc': cand['date_utc']},
                    'reason': note,
                }
                entry[slot] = new_entry
                used.add((cand['coin'], cand['tf'], cand['date_utc']))
                print(f"  REPLACED {pid} {slot}: {cand['coin']} {cand['tf']} {cand['date_utc']} "
                      f"ret4={cand['ret4']*100:+.2f}% score={score:.4f}", flush=True)
            else:
                entry.setdefault('replaced_v2p1', {})[slot] = (
                    f"shortfall — no qualifying v2.1 replacement found even in a targeted "
                    f"all-coin scan of {', '.join(tfs)} ({loads} series, max score {max_score}); "
                    f"v1 chart kept as a shape example only ({ver[slot].get('reason')})")
                print(f"  {pid} {slot} SECOND-CHANCE SHORTFALL ({loads} loads)", flush=True)
        json.dump(MANIFEST, open(MANIFEST_PATH, 'w'), indent=1)
        print(f"  MANIFEST WRITTEN for {pid}", flush=True)

if __name__ == '__main__':
    main()
