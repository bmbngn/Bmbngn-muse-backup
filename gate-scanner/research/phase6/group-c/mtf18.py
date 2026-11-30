#!/usr/bin/env python3
"""N1 sensitivity: h1+h4-only HGB (18 features) — same protocol as the
27-feature MTF run (pooled, monthly expanding refits, purge 48h,
random_state=0), scored at the same slots. Outputs oos_mtf18.json.
"""
import json, os, sys, time
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groupc_common as C
import models as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def log(*a):
    print(*a, flush=True)


def main():
    from sklearn.ensemble import HistGradientBoostingClassifier
    times, X, y, coin_idx, slices = M.pooled_arrays("mtf")
    # keep h1_* and h4_* columns only (18 of 27)
    import precompute as _pc  # noqa: F401  (MTF_COLS order)
    keep = [i for i, c in enumerate(_pc.MTF_COLS)
            if c.startswith(("h1_", "h4_"))]
    X = X[:, keep]
    log(f"[mtf18] keeping {len(keep)} h1+h4 cols")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    log(f"[mtf18] pooled rows={len(y)} finite+labelled={int(finite.sum())}")
    p = np.full(len(y), np.nan)
    for mi, mstart in enumerate(M.MONTHS):
        ms0, ms1 = M.month_bounds(mstart)
        tr = finite & (times < ms0 - M.PURGE_MS)
        lo = ms0 - M.PURGE_MS if mi == 0 else ms0
        te = finite & (times >= lo) & (times < ms1)
        if te.sum() == 0:
            continue
        t0 = time.time()
        m = HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                           learning_rate=0.1, random_state=0)
        m.fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
        log(f"[mtf18] {mstart:%Y-%m}: train={int(tr.sum())} "
            f"test={int(te.sum())} ({time.time()-t0:.0f}s)")
    M.save_oos("mtf18", times, p, coin_idx, slices)
    log("[mtf18] done")


if __name__ == "__main__":
    main()
