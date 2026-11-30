#!/usr/bin/env python3
"""Audit: count A15 shape + WITH-FULL occurrences on 15m in a coin slice and
record every WITH occurrence with its outcome. Verifies the slice scan saw
the 5 pooled occurrences (expect total full n_occ == 5 across slices)."""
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
    out_path = os.path.join(WORK, os.environ.get("A15_OUT", "a15_audit.json"))
    coins = v2lib.COINS_200[a:b]
    step = v2lib.TF_STEPS[TF]
    n_shape = n_full = 0
    occ = []
    for ci, coin in enumerate(coins):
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
        n_shape += int(shape.sum())
        n_full += int(full.sum())
        out, valid = outcome_array(C, t, step)
        for i in np.where(full)[0]:
            if not valid[i]:
                continue
            ds = datetime.fromtimestamp(int(t[i]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
            occ.append({"coin": coin, "date_utc": ds, "outcome_pct": float(out[i])})
    json.dump({"slice": sl, "n_shape": n_shape, "n_full": n_full, "occurrences": occ},
              open(out_path, "w"), indent=1)
    print(f"slice {sl} DONE: shapes={n_shape} full={n_full} occ={occ}", flush=True)

if __name__ == "__main__":
    main()
