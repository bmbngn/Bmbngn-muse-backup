#!/usr/bin/env python3
"""ETH chronological forward check — PRIMARY honest result.

Same 7 sets x 3 targets x 2 models as the shuffled-CV table, but with a
single chronological split: train first 70%, test last 30%. Shuffled KFold
inflates results on this data (rows t and t+1 share 23/24h of the forward
window; h4 features are constant over 4h blocks), so the chronological
numbers are reported as primary and the shuffled numbers as secondary.

Also records, for the best chronological dir24 cell, the full overfit-gap
chain: in-sample (train 70%) -> shuffled OOF -> chronological holdout.
The shuffled-OOF values are read from results_eth.json (same spec run).
"""
import json
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/eth")
SETS = {
    "m15": ["m15"],
    "h1": ["h1"],
    "h4": ["h4"],
    "m15_h1": ["m15", "h1"],
    "m15_h4": ["m15", "h4"],
    "h1_h4": ["h1", "h4"],
    "all": ["m15", "h1", "h4"],
}
TARGETS = ["dir24", "big_up", "big_down"]


def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1)


def main():
    F = pd.read_csv(os.path.join(OUT, "features_eth.csv.gz"))
    n = len(F)
    n70 = int(0.7 * n)
    feat_cols = [c for c in F.columns
                 if c.startswith(("m15_", "h1_", "h4_"))]
    assert len(feat_cols) == 27
    chrono = {}
    for sname, prefixes in SETS.items():
        cols = [c for c in feat_cols
                if any(c.startswith(p + "_") for p in prefixes)]
        X = F[cols].values
        for target in TARGETS:
            y = F[target].values.astype(int)
            base_test = float(max(y[n70:].mean(), 1 - y[n70:].mean()))
            for mname in ["logreg", "hgb"]:
                m = make_model(mname)
                m.fit(X[:n70], y[:n70])
                p = m.predict_proba(X[n70:])[:, 1]
                pred = (p >= 0.5).astype(int)
                key = "%s|%s|%s" % (sname, target, mname)
                chrono[key] = {
                    "set": sname, "target": target, "model": mname,
                    "n_features": len(cols),
                    "n_train": n70, "n_test": int(n - n70),
                    "acc": float(accuracy_score(y[n70:], pred)),
                    "auc": float(roc_auc_score(y[n70:], p)),
                    "baseline_majority_acc_test": base_test,
                }
                print(key, "acc %.4f auc %.4f base %.4f"
                      % (chrono[key]["acc"], chrono[key]["auc"], base_test),
                      flush=True)

    # overfit-gap chain for the best chronological dir24 cell
    dir24 = [v for v in chrono.values() if v["target"] == "dir24"]
    best = max(dir24, key=lambda v: v["auc"])
    cols = [c for c in feat_cols
            if any(c.startswith(p + "_") for p in SETS[best["set"]])]
    X = F[cols].values
    y = F["dir24"].values.astype(int)
    m = make_model(best["model"])
    m.fit(X[:n70], y[:n70])
    p_in = m.predict_proba(X[:n70])[:, 1]
    in_sample = {
        "acc": float(accuracy_score(y[:n70], (p_in >= 0.5).astype(int))),
        "auc": float(roc_auc_score(y[:n70], p_in)),
    }
    # shuffled OOF for the same cell, from the spec run
    res = json.load(open(os.path.join(OUT, "results_eth.json")))
    shuf = res["results"]["%s|dir24|%s" % (best["set"], best["model"])]
    gap = {
        "cell": "%s|dir24|%s" % (best["set"], best["model"]),
        "note": "Best cell by CHRONOLOGICAL dir24 AUC. Chain: in-sample "
                "(fit on first 70pct, scored on same 70pct) -> shuffled "
                "pooled OOF (StratifiedKFold x3 seeds) -> chronological "
                "holdout (trained first 70pct, tested last 30pct).",
        "in_sample_acc": in_sample["acc"],
        "in_sample_auc": in_sample["auc"],
        "shuffled_oof_acc": shuf["acc_pooled"],
        "shuffled_oof_auc": shuf["auc_pooled"],
        "chronological_acc": best["acc"],
        "chronological_auc": best["auc"],
    }
    out = {
        "method": "train first 70pct chronologically, test last 30pct. "
                  "Test window: " + str(F["timestamp"].iloc[n70]) + " -> "
                  + str(F["timestamp"].iloc[-1])
                  + " (n_test=%d). PRIMARY honest result; "
                  "shuffled-KFold numbers in results_eth.json are secondary."
                  % (n - n70),
        "n": n,
        "n_train": n70,
        "n_test": int(n - n70),
        "test_first_timestamp_utc": str(F["timestamp"].iloc[n70]),
        "test_last_timestamp_utc": str(F["timestamp"].iloc[-1]),
        "chronological": chrono,
        "best_chronological_dir24_cell": best,
        "overfit_gap_chain_best_chrono_cell": gap,
    }
    with open(os.path.join(OUT, "chronological_eth.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("BEST chrono dir24:", best)
    print("GAP CHAIN:", json.dumps(gap, indent=2))
    print("saved chronological_eth.json")


if __name__ == "__main__":
    main()
