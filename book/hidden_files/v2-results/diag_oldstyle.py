#!/usr/bin/env python3
"""DIAGNOSTIC ONLY (does not change results_*.json).

Reproduce the OLD worker_p3 1d/3d WITHOUT numbers with old-style rules:
  - epoch-aligned resample (worker_p3.resample), partial buckets kept
  - NO i>=24 restriction, NO 20-bar contiguity on shapes
  - NO contiguity check on 4-bar outcomes (only idx+4 < len)
and compare global WITHOUT win% to the old results files.
If this reproduces old within 0.5pp for ~100/100, the mismatch of the
v2lib run is fully explained by (a) i>=24 + contiguity convention and
(b) for 3d, the bucket anchor (window-anchored vs epoch-aligned).
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns/work_p3")
import v2lib
import importlib.util
spec = importlib.util.spec_from_file_location(
    "w3", "/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns/work_p3/worker_p3_1d_3d.py")
w3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w3)
w3.NEW76 = set(v2lib.COINS_76)  # module leaves NEW76 empty at import; its main block fills it

NEUT = {"A01", "A03", "C11", "C12", "C29"}


def run(tf, bucket_ms):
    old = json.load(open(
        f"/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns/results_{tf}.json"))
    # aggregate old-style
    agg = {pid: {"n": 0, "up": 0, "dn": 0, "tie": 0} for pid in v2lib.PIDS}
    for coin in v2lib.COINS_200:
        root = w3.NEW_ROOT if coin in w3.NEW76 else w3.OLD_ROOT
        t1, o1, h1, l1, c1, v1 = w3.load_klines_root(coin, "1h", root)
        bt, bo, bh, bl, bc, bv, cnt = w3.resample(t1, o1, h1, l1, c1, v1, bucket_ms)
        n = len(bc)
        if n < 30:
            continue
        x = w3.Ctx(bo, bh, bl, bc)
        P = {**w3.patterns60(x), **w3.patterns40(x)}
        for pid, mask in P.items():
            idx = np.where(mask)[0]
            ok = idx[idx + 4 < n]
            d = bc[ok + 4] - bc[ok]
            a = agg[pid]
            a["n"] += int(len(idx))
            a["up"] += int((d > 0).sum()); a["dn"] += int((d < 0).sum()); a["tie"] += int((d == 0).sum())
    match = 0; mism = []; comparable = 0
    for pid in v2lib.PIDS:
        o = old["patterns"][pid]["global"]
        a = agg[pid]
        den = a["up"] + a["dn"]
        if pid in NEUT:
            nw = (a["up"] / den) if den else None; ow = o["up_4bar"]
        else:
            cls = v2lib.PCLASS[pid]
            nw = ((a["up"] / den) if cls in ("BULL", "CONT-BULL") else (a["dn"] / den)) if den else None
            ow = o["pos_4bar"]
        if nw is None or ow is None:
            mism.append((pid, "null", nw, ow)); continue
        comparable += 1
        if abs(nw - ow) * 100 <= 0.5:
            match += 1
        else:
            mism.append((pid, round(nw * 100, 2), round(ow * 100, 2), round((nw - ow) * 100, 2)))
    print(f"{tf} OLD-STYLE reproduction: match {match}/{comparable} comparable "
          f"({match}/100 incl nulls); mismatches: {mism}")
    # also n comparison
    ndiff = [(pid, agg[pid]["n"], old["patterns"][pid]["global"]["n"]) for pid in v2lib.PIDS]
    badn = [r for r in ndiff if r[1] != r[2]]
    print(f"{tf} n mismatches (old-style n vs old n): {len(badn)} {badn[:8]}")


if __name__ == "__main__":
    run("1d", 86_400_000)
    run("3d", 259_200_000)
