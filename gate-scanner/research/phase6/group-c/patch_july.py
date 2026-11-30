#!/usr/bin/env python3
"""Patch Jun 29-30 2025 predictions into the OOS files.

The July monthly refit predicts rows >= Jun 29 00:00 UTC (OOS under the
48h purge), but save_oos originally dropped rows < Jul 1 00:00, so the
Jul 1 04:15 WIB slot (Jun 30 21:00 UTC bar, 24 coin-slots) had no
prediction. Refit ONLY the July model per type (same code path as
models.py) and insert those rows. Deterministic for MTF/MDPI
(random_state=0); ENS's LGBM has no seed set (as in models.py).
"""
import json, os, sys, time
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groupc_common as C
import models as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
UTC = timezone.utc


def log(*a):
    print(*a, flush=True)


def patch(name, fit_predict):
    path = os.path.join(OUT, f"oos_{name}.json")
    d = json.load(open(path))
    per = d["per_coin"]
    lo = C.ms(datetime(2025, 6, 29, tzinfo=UTC))
    hi = C.ms(datetime(2025, 7, 1, tzinfo=UTC))
    preds = fit_predict(lo, hi)  # {coin: (times, p)}
    n_add = 0
    for coin, (times, p) in preds.items():
        have = set(per[coin]["times_ms"])
        add_t, add_p = [], []
        for t, pp in zip(times, p):
            if int(t) not in have and lo <= int(t) < hi:
                add_t.append(int(t)); add_p.append(float(pp))
        merged_t = per[coin]["times_ms"] + add_t
        merged_p = per[coin]["p"] + add_p
        order = np.argsort(merged_t)
        per[coin]["times_ms"] = [merged_t[i] for i in order]
        per[coin]["p"] = [merged_p[i] for i in order]
        n_add += len(add_t)
    json.dump(d, open(path, "w"))
    log(f"[{name}] patched {n_add} Jun 29-30 rows into oos_{name}.json")


def july_fit_mtf(lo, hi):
    from sklearn.ensemble import HistGradientBoostingClassifier
    times, X, y, _ci, slices = M.pooled_arrays("mtf")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    ms0, _ = M.month_bounds(M.MONTHS[0])
    tr = finite & (times < ms0 - M.PURGE_MS)
    te = finite & (times >= lo) & (times < hi)
    m = HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                       learning_rate=0.1, random_state=0)
    t0 = time.time()
    m.fit(X[tr], y[tr])
    log(f"[patch mtf] July refit train={int(tr.sum())} ({time.time()-t0:.0f}s)")
    out = {}
    for coin, (s0, s1) in slices.items():
        mm = te[s0:s1]
        out[coin] = (times[s0:s1][mm], m.predict_proba(X[s0:s1][mm])[:, 1])
    return out


def july_fit_mdpi(lo, hi):
    import xgboost as xgb
    times, X, y, _ci, slices = M.pooled_arrays("mdpi")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    ms0, _ = M.month_bounds(M.MONTHS[0])
    tr = finite & (times < ms0 - M.PURGE_MS)
    te = finite & (times >= lo) & (times < hi)
    m = xgb.XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                          subsample=0.9, eval_metric="logloss",
                          n_jobs=2, random_state=0)
    t0 = time.time()
    m.fit(X[tr], y[tr])
    log(f"[patch mdpi] July refit train={int(tr.sum())} ({time.time()-t0:.0f}s)")
    out = {}
    for coin, (s0, s1) in slices.items():
        mm = te[s0:s1]
        out[coin] = (times[s0:s1][mm], m.predict_proba(X[s0:s1][mm])[:, 1])
    return out


def july_fit_ens(lo, hi):
    import xgboost as xgb
    import lightgbm as lgb
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    times, X, y, _ci, slices = M.pooled_arrays("ens")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    ms0, _ = M.month_bounds(M.MONTHS[0])
    tr = finite & (times < ms0 - M.PURGE_MS)
    te = finite & (times >= lo) & (times < hi)
    models = [
        xgb.XGBClassifier(n_estimators=120, max_depth=3, learning_rate=0.08,
                          subsample=0.9, eval_metric="logloss", n_jobs=2),
        lgb.LGBMClassifier(n_estimators=120, max_depth=3, learning_rate=0.08,
                           subsample=0.9, verbose=-1, n_jobs=2),
        make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=0.5)),
    ]
    t0 = time.time()
    ps = []
    for m in models:
        m.fit(X[tr], y[tr])
        ps.append(m.predict_proba(X[te])[:, 1])
    p = np.mean(ps, axis=0)
    log(f"[patch ens] July refit train={int(tr.sum())} ({time.time()-t0:.0f}s)")
    out = {}
    pos = 0
    for coin, (s0, s1) in slices.items():
        mm = te[s0:s1]
        n = int(mm.sum())
        out[coin] = (times[s0:s1][mm], p[pos:pos + n])
        pos += n
    return out


if __name__ == "__main__":
    which = sys.argv[1:] or ["mtf", "mdpi", "ens"]
    fn = {"mtf": july_fit_mtf, "mdpi": july_fit_mdpi, "ens": july_fit_ens}
    for name in which:
        patch(name, fn[name])
