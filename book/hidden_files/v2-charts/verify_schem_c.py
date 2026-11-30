"""Verify each C schematic's pattern candles fire v2lib.detect_all at completion."""
import sys
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts')
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results')
import numpy as np
import worker_c as W
import v2lib as V

def build(pid):
    _trend, _ctx, pat, _labels = W.SCHEM[pid]
    tr = W.SCHEM_TREND[pid]
    span = len(pat)
    if span >= 2:
        c_prev = pat[-2][3]  # C[i-1]
    else:
        c_prev = pat[0][0]   # pattern open (proxy; trend uses history only)
    n_hist = 24
    if tr == 'down':
        start, end = c_prev + 30.0, c_prev + 6.0
        if span == 1:
            start, end = pat[0][0] + 25.0, pat[0][0] + 2.0
    elif tr == 'up':
        start, end = c_prev - 30.0, c_prev - 6.0
        if span == 1:
            start, end = pat[0][0] - 25.0, pat[0][0] - 2.0
    else:
        start = end = pat[0][0]
    C = np.linspace(start, end, n_hist)
    O = C + np.where(np.arange(n_hist) % 2 == 0, 0.3, -0.3)
    H = np.maximum(O, C) + 0.5
    L = np.minimum(O, C) - 0.5
    for (o, h, l, c) in pat:
        O = np.append(O, o); H = np.append(H, h); L = np.append(L, l); C = np.append(C, c)
    n = len(C)
    t = np.arange(n, dtype=np.int64) * 900000 + 1709251200000
    Vv = np.ones(n) * 100.0
    return t, O, H, L, C, Vv

fails = []
for pid in W.PIDS:
    t, O, H, L, C, Vv = build(pid)
    det = V.detect_all(O, H, L, C, Vv, t=t, step_ms=900000)
    i = 24 + len(W.SCHEM[pid][2]) - 1
    ok = bool(det[pid][i])
    print(f"{pid} {'PASS' if ok else 'FAIL'} fires={ok} n_total={int(det[pid].sum())} idx={i}", flush=True)
    if not ok:
        fails.append(pid)
print('FAILURES:', fails if fails else 'none')
