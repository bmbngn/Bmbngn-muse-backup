#!/usr/bin/env python3
"""ML training for book v2: shape-only (a) vs shape + final terms (b).

Purged walk-forward, adapted from the validation harness skill:
  - 3 expanding folds; test blocks are the 70-80%, 80-90%, 90-100%
    slices of the time span (by timestamp, not row count).
  - Label window is 4 bars; a train row is kept only if its label window
    ends at least one full label window (4 bars) before the test start,
    i.e. t + 8*step <= test_start (purge + embargo, mirroring the
    harness's 24h label -> 24h purge + 24h embargo = 48h rule).
  - No shuffled CV anywhere. Seeds fixed (42).
  - Metrics are computed on concatenated out-of-fold test predictions.

Models: LightGBM, XGBoost, LogisticRegression (scaled), and their
soft-vote ensemble (mean of the three OOF probabilities; no extra fit).

Scopes: pooled (all 6 TFs + TF one-hot, known at completion) and
per-TF (15m, 1h, 4h, 12h, 1d, 3d). No BTC-only scope.
Feature sets: (a) shape-only, (b) shape + final terms.

Output: results_ml.json, written incrementally after each
(pattern, scope) so a restart resumes. Rates as fractions.
"""
import sys, os, json, time, warnings
warnings.filterwarnings("ignore")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEAT = os.path.join(HERE, "ml_features")
OUT_PATH = os.path.join(HERE, "results_ml.json")
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
TF_IDX = {tf: i for i, tf in enumerate(TFS)}
DIR_PIDS = [p for p in v2lib.PIDS if v2lib.PCLASS[p] != "NEUT"]
SEED = 42

def load_scope(pid, scope):
    """Return (t, y, X_shape, X_terms, tf_code) for one pattern/scope."""
    tfs = TFS if scope == "pooled" else [scope]
    ts, ys, xs, xt, tc = [], [], [], [], []
    for tf in tfs:
        fn = os.path.join(FEAT, f"{pid}_{tf}.npz")
        if not os.path.exists(fn):
            continue
        d = np.load(fn)
        if len(d["y"]) == 0:
            continue
        ts.append(d["t"]); ys.append(d["y"])
        xs.append(d["X_shape"]); xt.append(d["X_terms"])
        tc.append(np.full(len(d["y"]), TF_IDX[tf], dtype=np.int8))
    if not ts:
        return None
    return (np.concatenate(ts), np.concatenate(ys).astype(np.int8),
            np.concatenate(xs).astype(np.float32),
            np.concatenate(xt).astype(np.float32),
            np.concatenate(tc))

def make_models(n_feat):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    import lightgbm as lgb
    import xgboost as xgb
    return {
        "lightgbm": lgb.LGBMClassifier(n_estimators=60, learning_rate=0.05,
                                       num_leaves=31, min_child_samples=20,
                                       max_bin=128,
                                       subsample=0.9, colsample_bytree=0.9,
                                       random_state=SEED, n_jobs=1, verbose=-1),
        "xgboost": xgb.XGBClassifier(n_estimators=60, learning_rate=0.05,
                                     max_depth=4, subsample=0.9,
                                     max_bin=128,
                                     colsample_bytree=0.9, random_state=SEED,
                                     n_jobs=1, eval_metric="logloss"),
        "logreg": make_pipeline(StandardScaler(),
                                LogisticRegression(C=1.0, max_iter=300,
                                                 random_state=SEED)),
    }

def run_scope(pid, scope):
    from sklearn.metrics import roc_auc_score, accuracy_score
    data = load_scope(pid, scope)
    if data is None:
        return None
    t, y, Xs, Xt, tc = data
    n = len(y)
    if n < 100:
        return None
    tmin, tmax = int(t.min()), int(t.max())
    span = tmax - tmin
    if span <= 0:
        return None
    # TF one-hot for pooled scope (known at completion, not a leak)
    if scope == "pooled":
        oh = np.zeros((n, 6), dtype=np.float32)
        oh[np.arange(n), tc] = 1.0
        Xa = np.hstack([Xs, oh])
        Xb = np.hstack([Xs, Xt, oh]) if Xt.shape[1] else Xa
    else:
        Xa, Xb = Xs, (np.hstack([Xs, Xt]) if Xt.shape[1] else Xs)
    step_of = np.array([v2lib.TF_STEPS[tf] for tf in TFS], dtype=np.int64)[tc]
    out = {}
    for fset, X in (("shape_only", Xa), ("shape_plus_terms", Xb)):
        oof_p = {m: np.full(n, np.nan) for m in ("lightgbm", "xgboost", "logreg")}
        n_train_tot, n_test_tot = 0, 0
        for f in range(3):
            lo = tmin + span * (0.70 + 0.10 * f)
            hi = tmin + span * (0.80 + 0.10 * f)
            te = (t >= lo) & (t < hi if f < 2 else t <= tmax)
            tr = (t + 8 * step_of) <= lo
            if te.sum() < 50 or tr.sum() < 200:
                continue
            models = make_models(X.shape[1])
            Xtr, ytr, Xte = X[tr], y[tr], X[te]
            for name, mdl in models.items():
                mdl.fit(Xtr, ytr)
                oof_p[name][te] = mdl.predict_proba(Xte)[:, 1]
            n_train_tot += int(tr.sum()); n_test_tot += int(te.sum())
        res = {}
        valid = ~np.isnan(oof_p["lightgbm"])
        if valid.sum() < 50:
            res = {m: {"auc": None, "accuracy": None} for m in
                   ("lightgbm", "xgboost", "logreg", "ensemble")}
            res["n_train"] = n_train_tot; res["n_test"] = int(valid.sum())
            res["base"] = float(y[valid].mean()) if valid.sum() else None
            res["claimable"] = False
            out[fset] = res
            continue
        yv = y[valid]
        base = float(yv.mean())
        ens = np.nanmean(np.column_stack([oof_p[m][valid] for m in
                                          ("lightgbm", "xgboost", "logreg")]), axis=1)
        for name in ("lightgbm", "xgboost", "logreg"):
            p = oof_p[name][valid]
            try:
                auc = float(roc_auc_score(yv, p))
            except ValueError:
                auc = None
            res[name] = {"auc": auc,
                         "accuracy": float(accuracy_score(yv, (p >= 0.5).astype(int)))}
        try:
            auc_e = float(roc_auc_score(yv, ens))
        except ValueError:
            auc_e = None
        res["ensemble"] = {"auc": auc_e,
                           "accuracy": float(accuracy_score(yv, (ens >= 0.5).astype(int)))}
        res["n_train"] = n_train_tot
        res["n_test"] = int(valid.sum())
        res["base"] = base
        res["claimable"] = bool(valid.sum() >= 1000)
        out[fset] = res
    return out

def load_results():
    if os.path.exists(OUT_PATH):
        return json.load(open(OUT_PATH))
    return {"protocol": {
                "folds": "3 expanding folds; test = 70-80%, 80-90%, 90-100% of time span by timestamp",
                "purge_embargo": "train kept only if t + 8*step <= test start (4-bar label window purge + 4-bar embargo)",
                "outcome": "sign of close 4 bars after completion vs completion close, ties excluded",
                "models": {"lightgbm": "LGBMClassifier n_estimators=60 lr=0.05 leaves=31 max_bin=128",
                           "xgboost": "XGBClassifier n_estimators=60 lr=0.05 depth=4 max_bin=128",
                           "logreg": "StandardScaler + LogisticRegression C=1.0 max_iter=300",
                           "ensemble": "soft vote = mean of the three OOF probabilities"},
                "seed": SEED,
                "scopes": ["pooled", "15m", "1h", "4h", "12h", "1d", "3d"],
                "feature_sets": ["shape_only", "shape_plus_terms"],
                "note": "No shuffled CV. No fee adjustment: the ML outputs a direction probability, not a trade.",
                "dataset": "200 coins, 1000 days"},
            "patterns": {}}

def train_one(pid):
    """Train all scopes for one pattern; returns (pid, results_dict)."""
    res = {}
    for scope in ["pooled"] + TFS:
        try:
            r = run_scope(pid, scope)
        except Exception as e:
            r = {"error": f"{type(e).__name__}: {e}"}
        if r is not None:
            res[scope] = r
    return pid, res

def main():
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    pids = [p for p in DIR_PIDS if only is None or p in only]
    results = load_results()
    todo = [p for p in pids if p not in results["patterns"]]
    print(f"todo: {len(todo)} patterns", flush=True)
    if not todo:
        print("ALL DONE", flush=True)
        return
    from multiprocessing import Pool
    t0 = time.time()
    done = 0
    with Pool(3) as pool:
        for pid, res in pool.imap_unordered(train_one, todo):
            results["patterns"][pid] = res
            json.dump(results, open(OUT_PATH, "w"), indent=1)
            done += 1
            print(f"[{done}/{len(todo)}] {pid} done in {time.time()-t0:.0f}s", flush=True)
    print("TRAINING COMPLETE", flush=True)

if __name__ == "__main__":
    main()
