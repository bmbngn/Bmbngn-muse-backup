"""Robustness: (a) 250-day rolling window, (b) RV from 1h bars instead of 15m.
Same OOS machinery as har.py; pooled RMSE only."""
import os
import numpy as np
import pandas as pd
import har as H


def pooled_rmse(window, rv_col):
    H.WINDOW = window
    H.RV_COL = rv_col
    errs = {m: [] for m in ["har", "loghar", "yesterday", "mean22"]}
    ns = {}
    for c in H.COINS:
        out = H.run_coin(c, window=window)
        ns[c] = len(out)
        for m in errs:
            errs[m].extend((out["actual"].values - out[m].values))
    print(f"window={window} RV={rv_col} OOS n/coin={ns}")
    for m, e in errs.items():
        e = np.array(e)
        print(f"  {m:10s} pooled RMSE {np.sqrt(np.mean(e**2)):.3f}")
    y = None
    return errs


pooled_rmse(250, "rv15")
pooled_rmse(500, "rv1h")
