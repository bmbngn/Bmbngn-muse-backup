#!/usr/bin/env python3
"""Chronological forward check on EVERY cell (7 sets x 3 targets x 2 models).

Primary honest result: train first 70% chronologically, test last 30%.
Also in-sample acc/AUC per cell (fit on 100%, score on 100%) so the
overfit-gap chain in-sample -> shuffled OOF -> chronological is complete.
Shuffled-OOF numbers come from results_bnb.json (specified protocol).

Why: rows t and t+1 share 23/24h of the forward window, and h4 features are
constant over 4h blocks, so shuffled KFold puts near-duplicates across the
train/test boundary and inflates AUC (PEPE h4/HGB dir24: 0.747 shuffled ->
0.535 chrono; BNB showed the same collapse on spot checks).
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import roc_auc_score, accuracy_score

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/bnb")
df = pd.read_csv(os.path.join(OUT, "features_bnb.csv.gz"))
n = len(df)
n70 = int(0.7 * n)
print(f"n={n} train first 70% ({df['timestamp_utc'].iloc[0]} -> {df['timestamp_utc'].iloc[n70-1]}) "
      f"test last 30% ({df['timestamp_utc'].iloc[n70]} -> {df['timestamp_utc'].iloc[-1]})", flush=True)

SETS = {
    "m15": [c for c in df.columns if c.startswith("m15_")],
    "h1": [c for c in df.columns if c.startswith("h1_")],
    "h4": [c for c in df.columns if c.startswith("h4_")],
    "m15+h1": [c for c in df.columns if c.startswith(("m15_", "h1_"))],
    "m15+h4": [c for c in df.columns if c.startswith(("m15_", "h4_"))],
    "h1+h4": [c for c in df.columns if c.startswith(("h1_", "h4_"))],
    "all": [c for c in df.columns if c.startswith(("m15_", "h1_", "h4_"))],
}


def make(name):
    if name == "logreg":
        return Pipeline([("sc", StandardScaler()),
                         ("clf", LogisticRegression(C=1.0, max_iter=1000))])
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)


out = {}
for sname, cols in SETS.items():
    X = df[cols].to_numpy(dtype=np.float64)
    for t in ["dir24", "big_up", "big_down"]:
        y = df[t].to_numpy(dtype=int)
        base_te = float(max(y[n70:].mean(), 1 - y[n70:].mean()))
        for mname in ["logreg", "hgb"]:
            # chronological forward test
            m = make(mname)
            m.fit(X[:n70], y[:n70])
            p = m.predict_proba(X[n70:])[:, 1]
            c_auc = float(roc_auc_score(y[n70:], p))
            c_acc = float(accuracy_score(y[n70:], (p >= 0.5).astype(int)))
            # in-sample (fit on 100%, score on 100%)
            mi = make(mname)
            mi.fit(X, y)
            pi = mi.predict_proba(X)[:, 1]
            i_auc = float(roc_auc_score(y, pi))
            i_acc = float(accuracy_score(y, (pi >= 0.5).astype(int)))
            key = f"{sname}|{t}|{mname}"
            out[key] = {
                "feature_set": sname, "target": t, "model": mname,
                "chrono_acc": c_acc, "chrono_auc": c_auc,
                "chrono_test_baseline": base_te,
                "in_sample_acc": i_acc, "in_sample_auc": i_auc,
            }
            print(f"{key}: chrono acc={c_acc:.4f} auc={c_auc:.4f} (base {base_te:.4f}) | "
                  f"in-sample acc={i_acc:.4f} auc={i_auc:.4f}", flush=True)

with open(os.path.join(OUT, "chrono_all.json"), "w") as f:
    json.dump({"method": "train first 70% chronologically, test last 30%; "
                         "in-sample = fit on 100%, score on 100%",
               "n": n, "n_train": n70, "n_test": n - n70,
               "train_range": [str(df['timestamp_utc'].iloc[0]), str(df['timestamp_utc'].iloc[n70-1])],
               "test_range": [str(df['timestamp_utc'].iloc[n70]), str(df['timestamp_utc'].iloc[-1])],
               "cells": out}, f, indent=2)
print("saved chrono_all.json", flush=True)
