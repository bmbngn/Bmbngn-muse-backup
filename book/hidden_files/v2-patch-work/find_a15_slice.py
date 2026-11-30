#!/usr/bin/env python3
"""A15 15m slice scan: find ALL qualifying winner occurrences (WITH-FULL,
down 2-4%) in a slice of COINS_200 on 15m. Usage:
  A15_SLICE=0:50 A15_OUT=a15_slice_0.json python3 find_a15_slice.py
The 5 pooled A15 15m WITH occurrences are all down moves (win 1.0); the 4
1h occurrences are all up moves, and 4h/12h/1d/3d have zero — so 15m is the
only TF that can supply an A15 winner. Each slice worker records every
qualifying candidate; merging slices gives the complete candidate list."""
import sys, os, json
from datetime import datetime, timezone
import numpy as np

WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import v2lib
import verify_lib as vl
from find_a15_fast import min_ctx, outcome_array

PID = "A15"
TF = "15m"

def main():
    sl = os.environ.get("A15_SLICE", "0:200")
    a, b = (int(x) for x in sl.split(":"))
    out_path = os.path.join(WORK, os.environ.get("A15_OUT", "a15_slice.json"))
    coins = v2lib.COINS_200[a:b]
    step = v2lib.TF_STEPS[TF]
    cands = []
    for ci, coin in enumerate(coins):
        if ci % 10 == 0:
            print(f"  slice {sl} {TF}: coin {a+ci} cands={len(cands)}", flush=True)
        try:
            t, O, H, L, C, V = v2lib.load_coin(coin, TF)
        except Exception:
            continue
        ctx = min_ctx(t, O, H, L, C, V, step)
        n = len(C)
        idx = np.arange(24, n)
        idx = idx[(t[idx] - t[idx - 20] == 20 * step)]
        det = v2lib._W15.detect(O, H, L, C, idx)
        shape = np.zeros(n, dtype=bool)
        shape[idx] = det[PID]
        full, _, _, conds3 = vl.with_masks(PID, shape, ctx)
        cond_masks = {tag: m for (m, s, tag) in conds3}
        out, valid = outcome_array(C, t, step)
        cand = np.where(shape & valid & full)[0]
        cand = cand[cand >= 25]
        for i in cand:
            o = float(out[i])
            if not (o < 0 and 2.0 <= abs(o) <= 4.0):
                continue
            ds = datetime.fromtimestamp(int(t[i]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
            passed = [tag for tag, m in cond_masks.items() if bool(m[i])]
            failed = [tag for tag, m in cond_masks.items() if not bool(m[i])]
            cands.append({"coin": coin, "tf": TF, "date_utc": ds, "outcome_pct": o,
                          "passed": passed, "failed": failed,
                          "score": abs(abs(o) - 3.0), "idx": int(i)})
            print(f"  slice {sl}: CANDIDATE {coin} {ds} out={o:.4f}", flush=True)
    json.dump(cands, open(out_path, "w"), indent=1)
    print(f"slice {sl} DONE: {len(cands)} candidates -> {out_path}", flush=True)

if __name__ == "__main__":
    main()
