#!/usr/bin/env python3
"""Phase 6 group C — model OOS probabilities (paper trade only).

Monthly expanding pooled refits, purge 48h (train rows t <= refit month
start - 48h), chronological, no shuffled anything. Models are trained on
the HOURLY grid (the grid the source reports measured them on) and scored
at the decision slots / breakout bars by the signal stage.

  mtf  : HGB(max_depth=3, max_iter=200, lr=0.1, random_state=0) on 27 MTF
         feats, target dir24. -> oos_mtf.npz (N1)
  mdpi : XGB(200, depth 6, lr 0.1, subsample 0.9, random_state=0) on 37 MDPI
         feats, target y24. -> oos_mdpi.npz (N2/N4/N5, computed ONCE)
  ens  : scanner ensemble soft vote (XGB 120/d3/lr0.08 + LGBM 120/d3/lr0.08
         + LogReg C=0.5) on 10 scanner feats, target dir24. -> oos_ens.npz (N5)
  down : per-coin LogReg(C=1.0, scaler) on 10 scanner feats, target
         big_down (ret24 <= -3%), BTC/BNB only, top-decile cutoff from the
         TRAINING window each month. -> oos_down.npz + down_cutoffs.json (N3)

Run sequentially (RAM): --models mtf|mdpi|ens|down (comma list).
"""
import argparse, json, os, sys, time
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groupc_common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
UTC = timezone.utc

MONTHS = []
d = datetime(2025, 7, 1, tzinfo=UTC)
while d <= datetime(2026, 11, 1, tzinfo=UTC):
    MONTHS.append(d)
    d = (d.replace(day=1) + timedelta(days=32)).replace(day=1)
TEST_START_MS = C.ms(datetime(2025, 7, 1, tzinfo=UTC))
PURGE_MS = 48 * 3600 * 1000


def log(*a):
    print(*a, flush=True)


def month_bounds(mstart):
    mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
    return C.ms(mstart), C.ms(mend)


def pooled_arrays(kind):
    """Concatenate per-coin (times, X, y). kind in mtf/mdpi/ens.
    Returns (times, X float32, y int8, coin_idx, per-coin row slices)."""
    times_l, X_l, y_l, coin_l = [], [], [], []
    slices = {}
    for ci, coin in enumerate(C.COINS):
        d1h = C.load_h1(coin)
        if kind == "mtf":
            fr = C.load_mtf(coin)
            X = fr["X"]; times = fr["times_ms"]
            y, _ = C.dir24_labels(d1h, times)
        elif kind == "mdpi":
            fr = C.load_mdpi(coin)
            X = fr["X"]; times = fr["times_ms"]
            y = fr["y24"].astype(np.int8)
        else:  # ens
            fr = C.load_feat10(coin)
            X = fr["X10"]; times = d1h["t"] + 3600000
            y, _ = C.dir24_labels(d1h, times)
        s0 = sum(len(t) for t in times_l)
        times_l.append(times); X_l.append(X); y_l.append(y)
        coin_l.append(np.full(len(times), ci, dtype=np.int8))
        slices[coin] = (s0, s0 + len(times))
    times = np.concatenate(times_l)
    X = np.concatenate(X_l).astype(np.float32)
    y = np.concatenate(y_l)
    coin_idx = np.concatenate(coin_l)
    return times, X, y, coin_idx, slices


def auc_rank(y, p):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    order = np.argsort(p, kind="mergesort")
    sp = p[order]
    _, counts = np.unique(sp, return_counts=True)
    ends = np.cumsum(counts); starts = ends - counts
    avg_rank = (starts + ends - 1) / 2.0 + 1
    ranks = np.empty(len(p), dtype=float)
    ranks[order] = np.repeat(avg_rank, counts)
    n1 = int(y.sum()); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def save_oos(name, times, p, coin_idx, slices):
    """Save per-coin OOS probs (test-window rows only) + pooled AUC diagnostic."""
    out = {}
    for coin, (s0, s1) in slices.items():
        # include Jun 29-30 rows: the Jul 1 04:15 WIB slot enters on the
        # Jun 30 21:00 UTC bar (predicted by the July model, OOS under purge).
        m = (times[s0:s1] >= TEST_START_MS - 3 * 24 * 3600 * 1000) & ~np.isnan(p[s0:s1])
        out[coin] = {"times_ms": times[s0:s1][m].tolist(),
                     "p": p[s0:s1][m].astype(float).tolist()}
    # pooled test-window AUC (diagnostic only, labels known ex post)
    all_y, all_p = [], []
    for coin in C.COINS:
        d1h = C.load_h1(coin)
        tt = np.array(out[coin]["times_ms"])
        yy, _ = C.dir24_labels(d1h, tt)
        ok = (yy >= 0) & (tt >= TEST_START_MS)  # AUC diagnostic: Jul 1+ only
        all_y.append(yy[ok]); all_p.append(np.array(out[coin]["p"])[ok])
    y = np.concatenate(all_y); pp = np.concatenate(all_p)
    auc = auc_rank(y, pp)
    acc = float(np.mean((pp >= 0.5).astype(int) == y))
    log(f"[{name}] test-window OOS rows={len(y)} pooled AUC={auc:.4f} "
        f"acc={acc:.4f} base={max(y.mean(), 1-y.mean()):.4f}")
    with open(os.path.join(OUT, f"oos_{name}.json"), "w") as fh:
        json.dump({"auc": auc, "acc": acc, "n": int(len(y)), "per_coin": out}, fh)
    return auc


def run_mtf():
    from sklearn.ensemble import HistGradientBoostingClassifier
    times, X, y, coin_idx, slices = pooled_arrays("mtf")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    log(f"[mtf] pooled rows={len(y)} finite+labelled={int(finite.sum())} "
        f"(dropped {int((~finite).sum())} warmup/NaN rows)")
    p = np.full(len(y), np.nan)
    for mi, mstart in enumerate(MONTHS):
        ms0, ms1 = month_bounds(mstart)
        tr = finite & (times < ms0 - PURGE_MS)
        # First month also predicts Jun 29-30 rows (OOS under the purge):
        # the Jul 1 04:15 WIB slot enters on the Jun 30 21:00 UTC bar.
        lo = ms0 - PURGE_MS if mi == 0 else ms0
        te = finite & (times >= lo) & (times < ms1)
        if te.sum() == 0:
            continue
        t0 = time.time()
        m = HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                           learning_rate=0.1, random_state=0)
        m.fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
        log(f"[mtf] {mstart:%Y-%m}: train={int(tr.sum())} test={int(te.sum())} "
            f"({time.time()-t0:.0f}s)")
    save_oos("mtf", times, p, coin_idx, slices)
    del X, y, p


def run_mdpi():
    import xgboost as xgb
    times, X, y, coin_idx, slices = pooled_arrays("mdpi")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    log(f"[mdpi] pooled rows={len(y)} finite+labelled={int(finite.sum())}")
    ck = os.path.join(OUT, "oos_mdpi_partial.npz")
    if os.path.exists(ck):
        z = np.load(ck)
        p = z["p"]
        log(f"[mdpi] resumed from checkpoint: {int(np.isfinite(p).sum())} rows done")
    else:
        p = np.full(len(y), np.nan)
    for mi, mstart in enumerate(MONTHS):
        ms0, ms1 = month_bounds(mstart)
        tr = finite & (times < ms0 - PURGE_MS)
        # First month also predicts Jun 29-30 rows (OOS under the purge):
        # the Jul 1 04:15 WIB slot enters on the Jun 30 21:00 UTC bar.
        lo = ms0 - PURGE_MS if mi == 0 else ms0
        te = finite & (times >= lo) & (times < ms1)
        if te.sum() == 0:
            continue
        if np.isfinite(p[te]).all():
            log(f"[mdpi] {mstart:%Y-%m}: cached, skipping")
            continue
        t0 = time.time()
        m = xgb.XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                              subsample=0.9, eval_metric="logloss",
                              n_jobs=2, random_state=0)
        m.fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
        np.savez_compressed(ck, p=p)
        log(f"[mdpi] {mstart:%Y-%m}: train={int(tr.sum())} test={int(te.sum())} "
            f"({time.time()-t0:.0f}s)")
    save_oos("mdpi", times, p, coin_idx, slices)
    del X, y, p


def run_ens():
    import xgboost as xgb
    import lightgbm as lgb
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    def make_models():
        return [
            ("xgb", lambda: xgb.XGBClassifier(n_estimators=120, max_depth=3,
                learning_rate=0.08, subsample=0.9, eval_metric="logloss", n_jobs=2)),
            ("lgb", lambda: lgb.LGBMClassifier(n_estimators=120, max_depth=3,
                learning_rate=0.08, subsample=0.9, verbose=-1, n_jobs=2)),
            ("logreg", lambda: make_pipeline(StandardScaler(),
                LogisticRegression(max_iter=500, C=0.5))),
        ]

    times, X, y, coin_idx, slices = pooled_arrays("ens")
    finite = np.isfinite(X).all(axis=1) & (y >= 0)
    log(f"[ens] pooled rows={len(y)} finite+labelled={int(finite.sum())}")
    ck = os.path.join(OUT, "oos_ens_partial.npz")
    if os.path.exists(ck):
        z = np.load(ck)
        p = z["p"]
        log(f"[ens] resumed from checkpoint: {int(np.isfinite(p).sum())} rows done")
    else:
        p = np.full(len(y), np.nan)
    for mi, mstart in enumerate(MONTHS):
        ms0, ms1 = month_bounds(mstart)
        tr = finite & (times < ms0 - PURGE_MS)
        # First month also predicts Jun 29-30 rows (OOS under the purge):
        # the Jul 1 04:15 WIB slot enters on the Jun 30 21:00 UTC bar.
        lo = ms0 - PURGE_MS if mi == 0 else ms0
        te = finite & (times >= lo) & (times < ms1)
        if te.sum() == 0:
            continue
        if np.isfinite(p[te]).all():
            log(f"[ens] {mstart:%Y-%m}: cached, skipping")
            continue
        t0 = time.time()
        ps = []
        for _n, make in make_models():
            m = make()
            m.fit(X[tr], y[tr])
            ps.append(m.predict_proba(X[te])[:, 1])
        p[te] = np.mean(ps, axis=0)
        np.savez_compressed(ck, p=p)
        log(f"[ens] {mstart:%Y-%m}: train={int(tr.sum())} test={int(te.sum())} "
            f"({time.time()-t0:.0f}s)")
    save_oos("ens", times, p, coin_idx, slices)
    del X, y, p


def run_down():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    out = {}
    cutoffs = {}
    for coin in ("BTC", "BNB"):
        d1h = C.load_h1(coin)
        fr = C.load_feat10(coin)
        X = fr["X10"]; times = d1h["t"] + 3600000
        ret24, _ = C.ret24_arr(d1h, times)
        y = np.full(len(times), -1, dtype=np.int8)
        y[~np.isnan(ret24)] = (ret24[~np.isnan(ret24)] <= -0.03).astype(np.int8)
        finite = np.isfinite(X).all(axis=1) & (y >= 0)
        p = np.full(len(times), np.nan)
        cutoffs[coin] = {}
        for mi, mstart in enumerate(MONTHS):
            ms0, ms1 = month_bounds(mstart)
            tr = finite & (times < ms0 - PURGE_MS)
            lo = ms0 - PURGE_MS if mi == 0 else ms0
            te = finite & (times >= lo) & (times < ms1)
            if te.sum() == 0:
                continue
            mdl = make_pipeline(StandardScaler(),
                                LogisticRegression(max_iter=500, C=1.0))
            mdl.fit(X[tr], y[tr])
            ptr = mdl.predict_proba(X[tr])[:, 1]
            cut = float(np.percentile(ptr, 90))
            cutoffs[coin][mstart.strftime("%Y-%m")] = cut
            p[te] = mdl.predict_proba(X[te])[:, 1]
            log(f"[down:{coin}] {mstart:%Y-%m}: train={int(tr.sum())} "
                f"pos_rate={float(y[tr].mean()):.3f} cutoff={cut:.4f} "
                f"test={int(te.sum())}")
        m = (times >= TEST_START_MS) & ~np.isnan(p)
        out[coin] = {"times_ms": times[m].tolist(), "p": p[m].astype(float).tolist()}
    with open(os.path.join(OUT, "oos_down.json"), "w") as fh:
        json.dump({"per_coin": out}, fh)
    with open(os.path.join(OUT, "down_cutoffs.json"), "w") as fh:
        json.dump(cutoffs, fh, indent=1)
    log("[down] saved oos_down.json + down_cutoffs.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="mtf,mdpi,ens,down")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for name in args.models.split(","):
        t0 = time.time()
        {"mtf": run_mtf, "mdpi": run_mdpi, "ens": run_ens, "down": run_down}[name]()
        log(f"[{name}] done in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
