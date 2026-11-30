#!/usr/bin/env python3
"""ETH leakage/robustness diagnostics (run AFTER train_eth.py finishes).

Question: h4|dir24|hgb shuffled-CV AUC ~0.75 vs logreg ~0.54. Is it real or
an artifact of overlapping 24h targets + shuffled KFold?
- 1h-spaced samples share 23/24h of forward window -> adjacent targets
  correlate ~0.95; h4 features are IDENTICAL for 4 consecutive hourly rows.
  Shuffled CV lets HGB interpolate a test point's target from its
  same-block / neighbouring train rows. A chronological split (train past,
  test future) removes that.
Checks:
  (a) chronological 70/30 holdout AUC/acc for h4/h1/m15/all x hgb/logreg,
      targets dir24/big_up/big_down.
  (b) walk-forward: 4 test blocks (60-70%, 70-80%, 80-90%, 90-100%),
      train on all data before each block; pooled AUC.
  (c) univariate AUC of each h4 feature vs dir24 (descriptive).
  (d) lagged-h4 check: h4 features shifted +1h (only 4h bars closed >=1h
      before T), shuffled 5-fold CV, 1 seed, dir24/hgb -- if AUC stays high
      the edge is not the contemporaneous 4h bar.
"""
import json
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/eth")
FEATS = pd.read_csv(os.path.join(OUT, "features_eth.csv.gz"))
SETS = {
    "m15": [c for c in FEATS.columns if c.startswith("m15_")],
    "h1": [c for c in FEATS.columns if c.startswith("h1_")],
    "h4": [c for c in FEATS.columns if c.startswith("h4_")],
    "all": [c for c in FEATS.columns
            if c.startswith(("m15_", "h1_", "h4_"))],
}


def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1)


def main():
    n = len(FEATS)
    res = {"n": n, "chrono_70_30": {}, "walk_forward": {}, "univariate": {},
           "lagged_h4": {}}
    # (a) chronological 70/30
    n70 = int(0.7 * n)
    for sname, cols in SETS.items():
        X = FEATS[cols].values
        for target in ["dir24", "big_up", "big_down"]:
            y = FEATS[target].values.astype(int)
            for mname in ["hgb", "logreg"]:
                m = make_model(mname)
                m.fit(X[:n70], y[:n70])
                p = m.predict_proba(X[n70:])[:, 1]
                res["chrono_70_30"][f"{sname}|{target}|{mname}"] = {
                    "auc": float(roc_auc_score(y[n70:], p)),
                    "acc": float(accuracy_score(y[n70:], (p >= 0.5).astype(int))),
                    "baseline": float(max(y[n70:].mean(), 1 - y[n70:].mean())),
                    "n_test": int(n - n70),
                }
    # (b) walk-forward, 4 blocks
    bounds = [(0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.0)]
    for sname in ["h4", "h1", "all"]:
        cols = SETS[sname]
        X = FEATS[cols].values
        for target in ["dir24"]:
            y = FEATS[target].values.astype(int)
            for mname in ["hgb"]:
                block_aucs, all_y, all_p = [], [], []
                for lo, hi in bounds:
                    a, b = int(lo * n), int(hi * n)
                    m = make_model(mname)
                    m.fit(X[:a], y[:a])
                    p = m.predict_proba(X[a:b])[:, 1]
                    block_aucs.append(float(roc_auc_score(y[a:b], p)))
                    all_y.append(y[a:b])
                    all_p.append(p)
                ay, ap = np.concatenate(all_y), np.concatenate(all_p)
                res["walk_forward"][f"{sname}|{target}|{mname}"] = {
                    "block_aucs": block_aucs,
                    "pooled_auc": float(roc_auc_score(ay, ap)),
                    "pooled_acc": float(accuracy_score(ay, (ap >= 0.5).astype(int))),
                }
    # (c) univariate AUCs, h4 features vs dir24
    y = FEATS["dir24"].values.astype(int)
    for c in SETS["h4"]:
        v = FEATS[c].values
        a = roc_auc_score(y, v)
        res["univariate"][c] = {"auc": float(a),
                                "auc_flipped": float(max(a, 1 - a))}
    # (d) lagged h4: shift +1h, shuffled 5-fold, seed 0, dir24/hgb
    cols = SETS["h4"]
    X = FEATS[cols].shift(1).dropna().values
    y = FEATS["dir24"].values.astype(int)[1:]
    skf = StratifiedKFold(5, shuffle=True, random_state=0)
    proba = np.zeros(len(y))
    for tr, te in skf.split(X, y):
        m = make_model("hgb")
        m.fit(X[tr], y[tr])
        proba[te] = m.predict_proba(X[te])[:, 1]
    res["lagged_h4"]["h4_lag1h|dir24|hgb"] = {
        "auc": float(roc_auc_score(y, proba)),
        "acc": float(accuracy_score(y, (proba >= 0.5).astype(int))),
        "note": "h4 features shifted +1h; shuffled 5-fold, seed 0 only",
    }
    with open(os.path.join(OUT, "diagnostics_eth.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
