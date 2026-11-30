"""Redraw all C charts with the fixed (non-clipping) draw functions.

Reads manifest-c.json, re-verifies every real occurrence with worker_c.verify
(reload + detector + with_mask at the charted index), and redraws the PNGs in
place. Manifest entries are unchanged (same coin/TF/date/outcome).
"""
import sys, os, json
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts')
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results')
import numpy as np
from datetime import datetime, timezone
import worker_c as W
import v2lib as V

OUT = W.OUT
man = json.load(open(os.path.join(OUT, 'manifest-c.json')))
n_redrawn = 0
for e in man:
    pid = e['id']
    W.draw_schematic(pid)
    n_redrawn += 1
    for kind, w in [('winner', e['winner1']), ('winner', e['winner2']), ('loser', e['loser'])]:
        if not w:
            continue
        ms = int(datetime.strptime(w['date_utc'], '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp() * 1000)
        t, _, _, _, _, _ = V.load_coin(w['coin'], w['tf'])
        idx = int(np.where(t == ms)[0][0])
        ver = W.verify(pid, w['coin'], w['tf'], idx)
        assert ver is not None, f'verify failed {pid} {w}'
        fname = os.path.basename(w['file'])
        W.draw_real(ver, pid, w['tf'], w['coin'], fname, kind)
        n_redrawn += 1
    print(f'redrew {pid}', flush=True)
print(f'REDRAWN {n_redrawn} PNGs (40 schematics + 114 real)')
