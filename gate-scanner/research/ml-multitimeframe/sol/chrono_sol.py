#!/usr/bin/env python3
"""SOL chronological forward check — every cell (7 sets x 3 targets x 2 models).
Train first 70% chronologically, test last 30%. PRIMARY honest result:
shuffled KFold inflates results because rows t and t+1 share 23/24h of the
forward window and h4 features are constant over 4h blocks, so random folds
put near-duplicates across the train/test boundary.
Reads features_sol.csv.gz (or a copy); writes chrono_sol.json.
"""
import os, json, math
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, accuracy_score

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/sol")
FEATS = os.environ.get("SOL_FEATS", os.path.join(OUT, "features_sol.csv.gz"))

def wilson_ci(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, (c - m) / den), min(1.0, (c + m) / den)]

def _fast_auc(y, p):
    from scipy.stats import rankdata
    y = np.asarray(y); p = np.asarray(p)
    n1 = int(y.sum()); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(p)
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def bootstrap_auc_ci(y, p, n_boot=500, seed=0):
    r = np.random.default_rng(seed)
    y = np.asarray(y); p = np.asarray(p)
    aucs = []
    n = len(y)
    for _ in range(n_boot):
        idx = r.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        aucs.append(_fast_auc(y[idx], p[idx]))
    aucs = np.array(aucs)
    return [float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))]

def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)

def main():
    df = pd.read_csv(FEATS, compression="gzip", parse_dates=["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    feat_cols = [c for c in df.columns if c.startswith(("m15_", "h1_", "h4_"))]
    assert len(feat_cols) == 27, feat_cols
    sets = {
        "m15_only": [c for c in feat_cols if c.startswith("m15_")],
        "h1_only": [c for c in feat_cols if c.startswith("h1_")],
        "h4_only": [c for c in feat_cols if c.startswith("h4_")],
        "m15_h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
        "m15_h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
        "h1_h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
        "all": feat_cols,
    }
    n = len(df); cut = int(0.7 * n)
    print(f"n={n} train={cut} ({df['timestamp'].iloc[0]} .. {df['timestamp'].iloc[cut-1]}) "
          f"test={n-cut} ({df['timestamp'].iloc[cut]} .. {df['timestamp'].iloc[-1]})", flush=True)
    cells = []
    for sname, cols in sets.items():
        X = df[cols].values.astype(float)
        for t in ["dir24", "big_up", "big_down"]:
            y = df[t].values.astype(int)
            base_test = float(max(y[cut:].mean(), 1 - y[cut:].mean()))
            for mname in ["logreg", "hgb"]:
                m = make_model(mname)
                m.fit(X[:cut], y[:cut])
                p = m.predict_proba(X[cut:])[:, 1]
                pred = (p >= 0.5).astype(int)
                acc = float(accuracy_score(y[cut:], pred))
                auc = float(roc_auc_score(y[cut:], p))
                cell = {"set": sname, "target": t, "model": mname,
                        "train_n": cut, "test_n": int(n - cut),
                        "acc": acc, "acc_wilson95": wilson_ci(int((pred == y[cut:]).sum()), int(n - cut)),
                        "auc": auc, "auc_boot95": bootstrap_auc_ci(y[cut:], p, 500, seed=0),
                        "baseline_majority_acc_test": base_test}
                cells.append(cell)
                print(f"{sname:10s} {t:9s} {mname:6s} chrono acc={acc:.4f} auc={auc:.4f} base={base_test:.4f}", flush=True)
    out = {"coin": "SOL", "method": "chronological forward check: train first 70% chronologically, test last 30%",
           "train_end": str(df["timestamp"].iloc[cut - 1]), "test_start": str(df["timestamp"].iloc[cut]),
           "test_end": str(df["timestamp"].iloc[-1]),
           "n": n, "train_n": cut, "test_n": int(n - cut), "cells": cells}
    with open(os.path.join(OUT, "chrono_sol.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
