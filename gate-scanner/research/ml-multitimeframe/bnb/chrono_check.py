#!/usr/bin/env python3
"""Chronological-holdout sanity check for the headline BNB cells.
Shuffled KFold on overlapping 24h windows + slow-moving 4h features can
inflate AUC (near-identical neighbours leak across folds). This trains on
the first 70% chronologically and tests on the last 30% — a true forward test.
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
      f"test last 30% ({df['timestamp_utc'].iloc[n70]} -> {df['timestamp_utc'].iloc[-1]})")

SETS = {
    "h4": [c for c in df.columns if c.startswith("h4_")],
    "m15+h4": [c for c in df.columns if c.startswith(("m15_", "h4_"))],
    "h1+h4": [c for c in df.columns if c.startswith(("h1_", "h4_"))],
    "all": [c for c in df.columns if c.startswith(("m15_", "h1_", "h4_"))],
    "h1": [c for c in df.columns if c.startswith("h1_")],
}
res = json.load(open(os.path.join(OUT, "results_bnb.json")))["results"]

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
        for mname in ["hgb"]:
            m = make(mname)
            m.fit(X[:n70], y[:n70])
            p = m.predict_proba(X[n70:])[:, 1]
            auc = float(roc_auc_score(y[n70:], p))
            acc = float(accuracy_score(y[n70:], (p >= 0.5).astype(int)))
            base = float(max(y[n70:].mean(), 1 - y[n70:].mean()))
            oof = res[f"{sname}|{t}|{mname}"]["auc_pooled"]
            out[f"{sname}|{t}|{mname}"] = {"chrono_auc": auc, "chrono_acc": acc,
                                           "chrono_baseline": base, "shuffled_oof_auc": oof,
                                           "auc_drop": oof - auc}
            print(f"{sname}|{t}|{mname}: chrono AUC={auc:.4f} acc={acc:.4f} (base {base:.4f}) "
                  f"vs shuffled-OOF AUC={oof:.4f}  drop={oof-auc:+.4f}", flush=True)

with open(os.path.join(OUT, "chrono_holdout_check.json"), "w") as f:
    json.dump(out, f, indent=2)
print("saved chrono_holdout_check.json")
