#!/usr/bin/env python3
"""ML training for book v2.1 re-run: shape-only (a, copied from the first
run, NOT recomputed) vs shape + v1 terms + NEW v2.1 terms (b2).

Protocol -- identical to the first run (ml_train.py / results_ml.json):
  - 3 expanding folds; test blocks are the 70-80%, 80-90%, 90-100%
    slices of the time span (by timestamp, not row count).
  - Label window is 4 bars; a train row is kept only if t + 8*step <=
    test start (purge + embargo).
  - No shuffled CV anywhere. Seeds fixed (42).
  - LightGBM / XGBoost n_estimators=60, LogisticRegression (scaled),
    soft-vote ensemble (mean of the three OOF probabilities; no extra fit).
  - Scopes: pooled (all 6 TFs + TF one-hot, known at completion) and
    per-TF (15m, 1h, 4h, 12h, 1d, 3d). No BTC-only scope.
  - Outcome: sign of the close 4 bars after completion vs the completion
    close; ties excluded (same rows as the first run).

Feature sets in the output file:
  - "shape_only": copied verbatim from results_ml.json (first run).
  - "shape_plus_terms": b2 = v1 shape + v1 term features + NEW v2.1
    term features (ml_features_v2/{pid}_{tf}.npz, row-aligned to the v1
    tables -- timestamps verified equal at extraction).

Patterns with no new v2.1 features (A06, A18, B08): b2 == v1 (b) by
construction, so their shape_plus_terms numbers are copied from the
first run and no model is fit for them.
The 29 directional patterns the audit passed keep their v1 results
entirely; they are listed under top-level "unchanged_patterns" and are
NOT trained here.

Usage:
  python3 ml_train_v2.py [pid1,pid2,...] [--scopes pooled|15m,1h,...]
  Defaults: all 63 patterns with new features; scopes pooled first,
  then per-TF. Run pooled first (headline), then per-TF -- if runtime
  forces a cut, per-TF scopes go before pooled.
Output: results_ml_v2.json, written incrementally after each
(pattern, scope-group) so a restart resumes.
"""
import sys, os, json, time, warnings
warnings.filterwarnings("ignore")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEAT = os.path.join(HERE, "ml_features")
FEAT2 = os.path.join(HERE, "ml_features_v2")
V1_PATH = os.path.join(HERE, "results_ml.json")
OUT_PATH = os.path.join(HERE, "results_ml_v2.json")
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
TF_IDX = {tf: i for i, tf in enumerate(TFS)}
SEED = 42

V1 = json.load(open(V1_PATH))
AUD = json.load(open(os.path.join(os.path.dirname(HERE), "v2-multisource-audit.json")))
NEUT = {"A01", "A03", "C11", "C12", "C29"}
RERUN = [p for p in [x["pattern_id"] for x in AUD["patterns"] if x["verdict"] != "PASS"]
         if p not in NEUT]
UNCHANGED = [x["pattern_id"] for x in AUD["patterns"]
             if x["verdict"] == "PASS" and x["pattern_id"] not in NEUT]
ZERO_NEW = ["A06", "A18", "B08"]
TRAIN_PIDS = [p for p in RERUN if p not in ZERO_NEW]
assert len(RERUN) == 66 and len(UNCHANGED) == 29 and len(TRAIN_PIDS) == 63

def load_scope_v2(pid, scope):
    """(t, y, X_shape, X_terms_v1, X_new, tf_code) for one pattern/scope.
    Returns None if no rows at all."""
    tfs = TFS if scope == "pooled" else [scope]
    ts, ys, xs, xt, xn, tc = [], [], [], [], [], []
    for tf in tfs:
        fn = os.path.join(FEAT, f"{pid}_{tf}.npz")
        if not os.path.exists(fn):
            continue
        d = np.load(fn)
        if len(d["y"]) == 0:
            continue
        fn2 = os.path.join(FEAT2, f"{pid}_{tf}.npz")
        if not os.path.exists(fn2):
            raise RuntimeError(f"missing v2 features {pid} {tf}")
        d2 = np.load(fn2)
        assert len(d2["y"]) == len(d["y"]) and np.array_equal(d2["t"], d["t"]), \
            f"row misalign {pid} {tf}"
        ts.append(d["t"]); ys.append(d["y"])
        xs.append(d["X_shape"]); xt.append(d["X_terms"])
        xn.append(d2["X_new"])
        tc.append(np.full(len(d["y"]), TF_IDX[tf], dtype=np.int8))
    if not ts:
        return None
    return (np.concatenate(ts), np.concatenate(ys).astype(np.int8),
            np.concatenate(xs).astype(np.float32),
            np.concatenate(xt).astype(np.float32),
            np.concatenate(xn).astype(np.float32),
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

def run_scope_b2(pid, scope):
    """Train ONLY the b2 feature set for one pattern/scope. Returns the
    shape_plus_terms result dict (same schema as the first run)."""
    from sklearn.metrics import roc_auc_score, accuracy_score
    data = load_scope_v2(pid, scope)
    if data is None:
        return None
    t, y, Xs, Xt, Xn, tc = data
    n = len(y)
    if n < 100:
        return None
    tmin, tmax = int(t.min()), int(t.max())
    span = tmax - tmin
    if span <= 0:
        return None
    if scope == "pooled":
        oh = np.zeros((n, 6), dtype=np.float32)
        oh[np.arange(n), tc] = 1.0
        Xb = np.hstack([Xs, Xt, Xn, oh])
    else:
        Xb = np.hstack([Xs, Xt, Xn])
    step_of = np.array([v2lib.TF_STEPS[tf] for tf in TFS], dtype=np.int64)[tc]
    oof_p = {m: np.full(n, np.nan) for m in ("lightgbm", "xgboost", "logreg")}
    n_train_tot, n_test_tot = 0, 0
    for f in range(3):
        lo = tmin + span * (0.70 + 0.10 * f)
        hi = tmin + span * (0.80 + 0.10 * f)
        te = (t >= lo) & (t < hi if f < 2 else t <= tmax)
        tr = (t + 8 * step_of) <= lo
        if te.sum() < 50 or tr.sum() < 200:
            continue
        models = make_models(Xb.shape[1])
        Xtr, ytr, Xte = Xb[tr], y[tr], Xb[te]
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
        return res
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
    return res

def load_results():
    if os.path.exists(OUT_PATH):
        return json.load(open(OUT_PATH))
    proto = dict(V1["protocol"])
    proto["feature_sets"] = ["shape_only", "shape_plus_terms"]
    proto["note"] = ("shape_only copied verbatim from results_ml.json (first run, "
                     "not recomputed). shape_plus_terms here is b2 = v1 shape + v1 "
                     "term features + NEW v2.1 term features (ml_features_v2). "
                     "No shuffled CV. No fee adjustment: the ML outputs a direction "
                     "probability, not a trade.")
    proto["contract"] = "v2.1 (725 conditions)"
    proto["contract_md5"] = json.load(open(os.path.join(FEAT2, "manifest.json")))["contract_md5"]
    proto["checklist_md5"] = json.load(open(os.path.join(FEAT2, "manifest.json")))["checklist_md5"]
    return {"protocol": proto, "patterns": {}, "unchanged_patterns": UNCHANGED,
            "zero_new_patterns_copied": ZERO_NEW,
            "rerun_patterns": RERUN}

def train_one(args):
    pid, scopes = args
    res = {}
    for scope in scopes:
        try:
            r = run_scope_b2(pid, scope)
        except Exception as e:
            r = {"error": f"{type(e).__name__}: {e}"}
        if r is not None:
            v1sc = V1["patterns"][pid].get(scope, {})
            res[scope] = {"shape_only": v1sc.get("shape_only"),
                          "shape_plus_terms": r}
    return pid, res

def main():
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    scopes_arg = None
    for a in sys.argv[1:]:
        if a.startswith("--scopes="):
            scopes_arg = a.split("=", 1)[1].split(",")
    only = argv[0].split(",") if argv else None
    pids = [p for p in TRAIN_PIDS if only is None or p in only]
    scopes = scopes_arg or (["pooled"] + TFS)
    results = load_results()
    todo = []
    for p in pids:
        have = results["patterns"].get(p, {})
        missing = [s for s in scopes if s not in have]
        if missing:
            todo.append((p, missing))
    # zero-new patterns: copy v1 (b) for the requested scopes, no training
    for p in ZERO_NEW:
        if only is not None and p not in only:
            continue
        entry = results["patterns"].setdefault(p, {})
        for s in scopes:
            if s not in entry and s in V1["patterns"].get(p, {}):
                entry[s] = V1["patterns"][p][s]
    json.dump(results, open(OUT_PATH, "w"), indent=1)  # checkpoint copies now
    if not todo:
        json.dump(results, open(OUT_PATH, "w"), indent=1)
        print("ALL DONE (nothing to train)", flush=True)
        return
    print(f"todo: {len(todo)} patterns, scopes={scopes}", flush=True)
    from multiprocessing import Pool
    t0 = time.time()
    done = 0
    with Pool(3) as pool:
        for pid, res in pool.imap_unordered(train_one, todo):
            results["patterns"].setdefault(pid, {}).update(res)
            json.dump(results, open(OUT_PATH, "w"), indent=1)
            done += 1
            print(f"[{done}/{len(todo)}] {pid} {sorted(res)} done in {time.time()-t0:.0f}s", flush=True)
    print("TRAINING V2 COMPLETE", flush=True)

if __name__ == "__main__":
    main()
