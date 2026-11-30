#!/usr/bin/env python3
"""Scan B01-B21 for chart candidates using v2lib (shared library only)."""
import sys, os, json
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import numpy as np
import v2lib

PIDS = [f"B{i:02d}" for i in range(1, 22)]
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
OUTDIR = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
os.makedirs(OUTDIR, exist_ok=True)

def cond_status(pid, ctx):
    """dict code->bool array for every in_main applicable condition."""
    st = {}
    for layer in v2lib.LAYERS[pid]:
        st[layer] = v2lib._LAYER_FN[layer](ctx, pid)
    for spec in v2lib._CHECKLIST[pid]["with_specific"]:
        if not spec["implementable"]:
            continue
        fn = v2lib.SPECIFIC_FN.get(spec["code"])
        if fn is None:
            continue
        st[spec["code"]] = fn(ctx)
    return st

def main():
    # results[pid] = {"win": {tf: [cand...]}, "lose": {tf: [cand...]},
    #                 "n_with_full": int, "n_with_full_win": int, "n_shape_lose_no_with": int}
    results = {pid: {"win": {}, "lose": {}, "n_with_full": 0,
                     "n_with_full_win": 0, "n_shape_lose_no_with": 0} for pid in PIDS}
    for tf in TFS:
        step = v2lib.TF_STEPS[tf]
        for ci, coin in enumerate(v2lib.COINS_200):
            try:
                t, O, H, L, C, V = v2lib.load_coin(coin, tf)
            except Exception as e:
                print(f"{tf} {coin}: load fail {e}", flush=True)
                continue
            if len(C) < 100:
                continue
            try:
                shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
                ctx = v2lib.prep(t, O, H, L, C, V, step)
            except Exception as e:
                print(f"{tf} {coin}: detect fail {e}", flush=True)
                continue
            n = len(C)
            # valid 4-bar outcome indices
            valid_out = np.zeros(n, dtype=bool)
            idx = np.arange(0, n - 4)
            valid_out[idx] = (t[idx + 4] - t[idx] == 4 * step)
            ret4 = np.full(n, np.nan)
            ret4[idx] = (C[idx + 4] - C[idx]) / C[idx]
            for pid in PIDS:
                shape = shapes[pid]
                full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t, step_ms=step,
                                              shape=shape, ctx=ctx)
                results[pid]["n_with_full"] += int(full.sum())
                # winners: full & valid & ret4>0
                widx = np.where(full & valid_out & (ret4 > 0))[0]
                results[pid]["n_with_full_win"] += int(len(widx))
                cands = []
                for i in widx:
                    r = float(ret4[i])
                    if r < 0.005 or r > 0.35:
                        continue
                    score = abs(abs(r) - 0.03)
                    cands.append((score, int(i), r))
                cands.sort()
                if cands:
                    lst = results[pid]["win"].setdefault(tf, [])
                    for score, i, r in cands[:3]:
                        lst.append({"coin": coin, "idx": i, "ts_ms": int(t[i]),
                                    "ret4": r, "score": float(score)})
                # losers: shape & ~full & valid & ret4<0
                lidx = np.where(shape & (~full) & valid_out & (ret4 < 0))[0]
                results[pid]["n_shape_lose_no_with"] += int(len(lidx))
                if len(lidx):
                    # condition status computed lazily once per pid/coin
                    st = cond_status(pid, ctx)
                    lcands = []
                    for i in lidx:
                        r = float(ret4[i])
                        if r > -0.005 or r < -0.35:
                            continue
                        failed = [k for k, arr in st.items() if not bool(arr[i])]
                        if not failed:
                            continue
                        score = abs(abs(r) - 0.03)
                        lcands.append((score, int(i), r, failed))
                    lcands.sort(key=lambda x: x[0])
                    if lcands:
                        lst = results[pid]["lose"].setdefault(tf, [])
                        for score, i, r, failed in lcands[:3]:
                            lst.append({"coin": coin, "idx": i, "ts_ms": int(t[i]),
                                        "ret4": r, "score": float(score),
                                        "failed": failed})
            if ci % 50 == 0:
                print(f"{tf} coin {ci}/200 {coin} done", flush=True)
        print(f"=== TF {tf} DONE ===", flush=True)
        for pid in PIDS:
            r = results[pid]
            print(f"  {pid}: with_full={r['n_with_full']} with_full_win={r['n_with_full_win']} "
                  f"shape_lose_no_with={r['n_shape_lose_no_with']} "
                  f"win_tfs={sorted(r['win'])} lose_tfs={sorted(r['lose'])}", flush=True)
        with open(os.path.join(OUTDIR, "scan_b_partial.json"), "w") as f:
            json.dump(results, f, indent=1)
    with open(os.path.join(OUTDIR, "scan_b.json"), "w") as f:
        json.dump(results, f, indent=1)
    print("SCAN COMPLETE", flush=True)

if __name__ == "__main__":
    main()
