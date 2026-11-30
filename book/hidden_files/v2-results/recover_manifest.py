#!/usr/bin/env python3
"""Recover manifest entries for replacements accepted by run 5 of
find_c_replacements.py before the service restart killed it mid-C20
(manifest is only written at end of run, so C10-C18 acceptances were
in-memory only; the PNGs were already drawn).

Parses the ACCEPT lines from find_c_replacements5.log, re-verifies each
candidate at its exact index with the v2.1 logic (verify_c_v21), asserts
the 4-bar return matches the log, and writes the manifest entries
(including replaced_v2p1 old -> new + reason) into manifest-c.json.
C20 onwards are left for a fresh find_c_replacements.py run.
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_c_v21 as V
import v2lib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CHARTS = os.path.join(HIDDEN, 'v2-charts')
LOG = os.path.join(HERE, 'find_c_replacements5.log')
MANIFEST_PATH = os.path.join(CHARTS, 'manifest-c.json')
VERIFY = json.load(open(os.path.join(HERE, 'verify_c_v21.json')))
MANIFEST = json.load(open(MANIFEST_PATH))
BY_ID = {e['id']: e for e in MANIFEST}

ACCEPT_RE = re.compile(
    r"ACCEPT (C\d+) (winner1|winner2|loser): (\S+) (\S+) (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) ret4=([+-][0-9.]+)% score=([0-9.]+)")
REPLACED_RE = re.compile(
    r"(C\d+) (winner1|winner2|loser) REPLACED (\S+) (\S+) (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) -> ")

def main():
    accepted = {}
    for line in open(LOG):
        m = ACCEPT_RE.search(line)
        if m:
            pid, slot, coin, tf, date, ret4, score = m.groups()
            accepted[(pid, slot)] = (coin, tf, date, float(ret4))
    print(f"accepted from log: {len(accepted)}", flush=True)
    # old chart info from the v1 backup manifest (pre-patch)
    orig = json.load(open(os.path.join(CHARTS, 'manifest-c-v1.json')))
    orig_by_id = {e['id']: e for e in orig}
    for (pid, slot), (coin, tf, date, ret4_log) in sorted(accepted.items()):
        if (BY_ID[pid].get('replaced_v2p1') or {}).get(slot):
            print(f"SKIP {pid} {slot}: already in manifest", flush=True)
            continue
        loaded, step, _ts = V.load_idx(coin, tf, date)
        assert loaded is not None, f"{pid} {slot}: date not found {coin} {tf} {date}"
        t, O, H, L, C, Vv, ctx, shapes, idx = loaded
        shape = bool(shapes[pid][idx])
        full = V.with_full(pid, shapes[pid], ctx)
        full_i = bool(full[idx])
        ret4 = float((C[idx+4] - C[idx]) / C[idx]) * 100
        assert abs(ret4 - ret4_log) < 0.011, f"{pid} {slot}: ret4 {ret4} != log {ret4_log}"
        cond = V.cond_status(pid, ctx, idx)
        met = [c for c, v in cond.items() if v]
        failed = [c for c, v in cond.items() if not v]
        d = V.DIR[pid]
        kind = 'winner' if slot.startswith('winner') else 'loser'
        if kind == 'winner':
            assert shape and full_i, f"{pid} {slot}: not WITH-FULL (shape={shape} full={full_i})"
            if d == 0:
                assert abs(ret4/100) <= V.DIST[tf]['median_abs_ret4'], f"{pid} {slot}: NEUT move too big"
            else:
                assert (ret4/100)*d > 0, f"{pid} {slot}: wrong direction"
        else:
            assert shape and not full_i, f"{pid} {slot}: loser not checklist-violating (shape={shape} full={full_i})"
            if d == 0:
                assert abs(ret4/100) >= V.DIST[tf]['q75_abs_ret4'], f"{pid} {slot}: NEUT loser move too small"
            else:
                assert (ret4/100)*d < 0, f"{pid} {slot}: loser wrong direction"
        entry = {'file': f'v2-charts/{pid}/{slot}.png', 'coin': coin, 'tf': tf, 'date_utc': date}
        if d == 0:
            entry['abs_move_4bar_pct'] = round(abs(ret4), 4)
        else:
            entry['outcome_4bar_pct'] = round(ret4, 4)
        if kind == 'winner':
            entry['conditions_met'] = met
        else:
            entry['conditions_failed'] = failed
        old = orig_by_id[pid].get(slot) or BY_ID[pid].get(slot)
        ver_reason = VERIFY[pid]['charts'][slot].get('reason')
        BY_ID[pid].setdefault('replaced_v2p1', {})[slot] = {
            'old': {'coin': old['coin'], 'tf': old['tf'], 'date_utc': old['date_utc']} if old else None,
            'new': {'coin': coin, 'tf': tf, 'date_utc': date},
            'reason': (f"v1 chart failed v2.1 re-verification ({ver_reason}); "
                       f"replaced with a WITH-FULL-v2.1 occurrence" if kind == 'winner' else
                       f"v1 chart failed v2.1 re-verification ({ver_reason}); "
                       f"replaced with a shape occurrence that violates the v2.1 checklist"),
        }
        BY_ID[pid][slot] = entry
        png = os.path.join(CHARTS, pid, f'{slot}.png')
        assert os.path.exists(png), f"missing drawn PNG {png}"
        print(f"RECOVERED {pid} {slot}: {coin} {tf} {date} ret4={ret4:+.2f}% met={met} failed={failed}", flush=True)
    json.dump(MANIFEST, open(MANIFEST_PATH, 'w'), indent=1)
    print("MANIFEST WRITTEN", flush=True)

if __name__ == '__main__':
    main()
