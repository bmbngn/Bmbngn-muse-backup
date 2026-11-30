#!/usr/bin/env python3
"""MDPI (2026) multi-timeframe pipeline — training & evaluation (phases 1-3).

MEASUREMENT ONLY. No scanner changes, no trading.

FIXED DEFINITIONS (written before running):
- Frames: ~/workspace/gate-scanner/research/mdpi-pipeline/frames/{COIN}.pkl
  (37 features, honest as-of join; X_leakstart / X_leaknext for the leak check;
  y_sltp = majority vote over 54 SL/TP combos; y24 = next-24-row sign).
- Models (same five as the paper, sklearn defaults except where noted):
    logreg: StandardScaler + LogisticRegression(C=1.0, max_iter=1000)
    tree:   DecisionTreeClassifier(random_state=0)
    rf:     RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=2)
    xgb:    XGBClassifier(n_estimators=200, max_depth=6, lr=0.1, subsample=0.9,
            eval_metric="logloss", n_jobs=2, random_state=0)
    lgb:    LGBMClassifier(n_estimators=200, lr=0.1, subsample=0.9,
            verbose=-1, n_jobs=2, random_state=0)
- Phase 1 (paper protocol): TimeSeriesSplit(n_splits=5) expanding window,
  all 5 models, y_sltp, per coin. Pooled = concatenated OOS predictions.
- Phase 2 (holdout): train rows with time < 2026-06-15, test >= 2026-06-15
  (last ~20% of the window, ~3,480 rows/coin), all 5 models, y_sltp and y24.
- Phase 3 (leak check): RF + LogReg, TSS 5-fold, y_sltp, honest vs
  X_leakstart vs X_leaknext. Headline = honest; the leaky numbers quantify
  the paper's +0.20 AUC inflation claim on OUR data.
- Metrics: identical code to the Flores harness (imported from
  validation-harness/harness.py): AUC + 500-bootstrap CI, accuracy + Wilson
  95% CI, majority-class baseline. Effective independent n = test days.
"""
import os, sys, json, time
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/validation-harness"))
import harness as H

OUT = os.path.expanduser("~/workspace/gate-scanner/research/mdpi-pipeline")
FRAMES = os.path.join(OUT, "frames")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
HOLDOUT_START = pd.Timestamp("2026-06-15", tz="UTC")

def log(*a):
    print(*a, flush=True)

def make_model(name):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.ensemble import RandomForestClassifier
    if name == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=1.0))
    if name == "tree":
        return DecisionTreeClassifier(random_state=0)
    if name == "rf":
        return RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=2)
    if name == "xgb":
        import xgboost as xgb
        return xgb.XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                                  subsample=0.9, eval_metric="logloss", n_jobs=2, random_state=0)
    if name == "lgb":
        import lightgbm as lgb
        return lgb.LGBMClassifier(n_estimators=200, learning_rate=0.1, subsample=0.9,
                                  verbose=-1, n_jobs=2, random_state=0)
    raise ValueError(name)

MODELS = ["logreg", "tree", "rf", "xgb", "lgb"]

def load_frames():
    frames = {}
    for coin in COINS:
        fr = pd.read_pickle(os.path.join(FRAMES, f"{coin}.pkl"))
        frames[coin] = fr
        log(f"{coin}: rows={len(fr['times'])} {fr['times'].iloc[0]} -> {fr['times'].iloc[-1]} "
            f"y_sltp_pos={fr['y_sltp'].mean():.3f} y24_pos={fr['y24'].mean():.3f}")
    return frames

def tss_oos(X, y, model_name):
    """TimeSeriesSplit(5) expanding window; returns OOS p (NaN outside test folds)."""
    from sklearn.model_selection import TimeSeriesSplit
    tss = TimeSeriesSplit(n_splits=5)
    oof = np.full(len(y), np.nan)
    for tr, te in tss.split(X):
        m = make_model(model_name)
        m.fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    return oof

def run_phase1(frames, only=None):
    """Paper protocol: TSS 5-fold, all models, y_sltp.
    Resumable: skips (model, coin) whose npz already exists."""
    res = {}
    for model in MODELS:
        if only and model not in only:
            continue
        per_coin, pooled_y, pooled_p = {}, [], []
        for coin in COINS:
            path = os.path.join(OUT, f"tss_{model}_{coin}_sltp.npz")
            if os.path.exists(path):
                z = np.load(path)
                y = z["y"]; p = z["p"]
                s = H.summarize(y, p)
                s["test_days"] = len(set(frames[coin]["times"].iloc[z["idx"]].dt.date))
                per_coin[coin] = s
                pooled_y.append(y); pooled_p.append(p)
                log(f"TSS y_sltp {model} {coin}: cached auc={s['auc']:.3f}")
                continue
            fr = frames[coin]
            X = fr["X"].to_numpy(dtype=float); y = fr["y_sltp"].to_numpy()
            oof = tss_oos(X, y, model)
            mask = ~np.isnan(oof)
            s = H.summarize(y[mask], oof[mask])
            s["test_days"] = len(set(fr["times"].iloc[mask].dt.date))
            per_coin[coin] = s
            pooled_y.append(y[mask]); pooled_p.append(oof[mask])
            np.savez(path, idx=np.where(mask)[0], p=oof[mask], y=y[mask])
        y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
        pooled = H.summarize(y_p, p_p)
        pooled["test_days"] = sum(per_coin[c]["test_days"] for c in COINS)
        res[model] = {"per_coin": per_coin, "pooled": pooled}
        log(f"TSS y_sltp {model}: pooled auc={pooled['auc']:.3f} "
            f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
            f"base={pooled['baseline']:.3f} n={pooled['n']}")
    return res

def run_phase2(frames):
    """Holdout: train < 2026-06-15, test >= 2026-06-15. Both labels."""
    res = {}
    for label in ("y_sltp", "y24"):
        for model in MODELS:
            per_coin, pooled_y, pooled_p = {}, [], []
            for coin in COINS:
                path = os.path.join(OUT, f"holdout_{model}_{coin}_{label}.npz")
                if os.path.exists(path):
                    z = np.load(path)
                    s = H.summarize(z["y"], z["p"])
                    s["test_days"] = len(set(frames[coin]["times"].iloc[z["idx"]].dt.date))
                    per_coin[coin] = s
                    pooled_y.append(z["y"]); pooled_p.append(z["p"])
                    log(f"HOLDOUT {label} {model} {coin}: cached auc={s['auc']:.3f}")
                    continue
                fr = frames[coin]
                times = fr["times"]
                tr = (times < HOLDOUT_START).to_numpy()
                te = ~tr
                X = fr["X"].to_numpy(dtype=float); y = fr[label].to_numpy()
                m = make_model(model)
                m.fit(X[tr], y[tr])
                p = m.predict_proba(X[te])[:, 1]
                s = H.summarize(y[te], p)
                s["test_days"] = len(set(times.iloc[te].dt.date))
                per_coin[coin] = s
                pooled_y.append(y[te]); pooled_p.append(p)
                np.savez(path, idx=np.where(te)[0], p=p, y=y[te])
            y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
            pooled = H.summarize(y_p, p_p)
            pooled["test_days"] = sum(per_coin[c]["test_days"] for c in COINS)
            res[f"{model}/{label}"] = {"per_coin": per_coin, "pooled": pooled}
            log(f"HOLDOUT {label} {model}: pooled auc={pooled['auc']:.3f} "
                f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
                f"base={pooled['baseline']:.3f} n={pooled['n']}")
    return res

def run_phase3(frames, only=None):
    """Leak check: RF + LogReg, TSS 5-fold, y_sltp, honest vs leakstart vs leaknext."""
    res = {}
    for variant, key in (("honest", "X"), ("leakstart", "X_leakstart"), ("leaknext", "X_leaknext")):
        for model in ("rf", "logreg"):
            if only and model not in only:
                continue
            per_coin, pooled_y, pooled_p = {}, [], []
            for coin in COINS:
                path = os.path.join(OUT, f"leak_{variant}_{model}_{coin}.npz")
                if os.path.exists(path):
                    z = np.load(path)
                    s = H.summarize(z["y"], z["p"])
                    per_coin[coin] = s
                    pooled_y.append(z["y"]); pooled_p.append(z["p"])
                    log(f"LEAK {variant} {model} {coin}: cached auc={s['auc']:.3f}")
                    continue
                fr = frames[coin]
                X = fr[key].to_numpy(dtype=float); y = fr["y_sltp"].to_numpy()
                oof = tss_oos(X, y, model)
                mask = ~np.isnan(oof)
                s = H.summarize(y[mask], oof[mask])
                per_coin[coin] = s
                pooled_y.append(y[mask]); pooled_p.append(oof[mask])
                np.savez(path, idx=np.where(mask)[0], p=oof[mask], y=y[mask])
            y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
            pooled = H.summarize(y_p, p_p)
            res[f"{model}/{variant}"] = {"per_coin": per_coin, "pooled": pooled}
            log(f"LEAK {variant} {model}: pooled auc={pooled['auc']:.3f} "
                f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
                f"base={pooled['baseline']:.3f} n={pooled['n']}")
    return res

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["1", "2", "3"], required=True)
    ap.add_argument("--only", default=None, help="comma-separated model names")
    args = ap.parse_args()
    only = args.only.split(",") if args.only else None
    t0 = time.time()
    frames = load_frames()
    out_path = os.path.join(OUT, "train_results.json")
    results = {}
    if os.path.exists(out_path):
        with open(out_path) as fh:
            results = json.load(fh)
    if args.phase == "1":
        results["phase1_tss_sltp"] = run_phase1(frames, only)
    elif args.phase == "2":
        results["phase2_holdout"] = run_phase2(frames)
    elif args.phase == "3":
        results["phase3_leak"] = run_phase3(frames, only)
    with open(out_path, "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    log(f"phase {args.phase} done in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
