"""LINK chronological forward check — EVERY cell (7 sets x 3 targets x 2 models).

Train first 70% chronologically, test last 30%. Reports per cell:
test acc/AUC (PRIMARY honest result) and in-sample train acc/AUC
(for the overfit-gap chain: in-sample -> shuffled OOF -> chronological).
Loads the already-built features_link.csv.gz; does not retrain shuffled CV.
Single-threaded.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

OUT = Path.home() / "workspace/gate-scanner/research/ml-multitimeframe/link"
FEATS = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma", "vol_ratio", "vol_regime", "ret1"]
SETS = {
    "m15_only": [f"m15_{s}" for s in FEATS],
    "h1_only": [f"h1_{s}" for s in FEATS],
    "h4_only": [f"h4_{s}" for s in FEATS],
    "m15_h1": [f"m15_{s}" for s in FEATS] + [f"h1_{s}" for s in FEATS],
    "m15_h4": [f"m15_{s}" for s in FEATS] + [f"h4_{s}" for s in FEATS],
    "h1_h4": [f"h1_{s}" for s in FEATS] + [f"h4_{s}" for s in FEATS],
    "all": [f"{p}_{s}" for p in ("m15", "h1", "h4") for s in FEATS],
}


def make_model(kind):
    if kind == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)


def main():
    df = pd.read_csv(OUT / "features_link.csv.gz")
    n = len(df)
    split = int(0.7 * n)
    print(f"n={n} train_first70={split} test_last30={n - split} "
          f"train_end={df['timestamp_utc'].iloc[split - 1]} test_start={df['timestamp_utc'].iloc[split]}",
          flush=True)
    rows = []
    for set_name, cols in SETS.items():
        X = df[cols].to_numpy(dtype=np.float64)
        for tgt in ("dir24", "big_up", "big_down"):
            y = df[tgt].to_numpy(dtype=int)
            base_test = float(max(y[split:].mean(), 1 - y[split:].mean()))
            for kind in ("logreg", "hgb"):
                m = make_model(kind)
                m.fit(X[:split], y[:split])
                p_tr = m.predict_proba(X[:split])[:, 1]
                p_te = m.predict_proba(X[split:])[:, 1]
                row = {
                    "feature_set": set_name, "n_features": len(cols), "target": tgt,
                    "model": kind, "n_train": split, "n_test": n - split,
                    "chrono_test_acc": float(accuracy_score(y[split:], p_te >= 0.5)),
                    "chrono_test_auc": float(roc_auc_score(y[split:], p_te)),
                    "insample_train_acc": float(accuracy_score(y[:split], p_tr >= 0.5)),
                    "insample_train_auc": float(roc_auc_score(y[:split], p_tr)),
                    "majority_baseline_acc_test": base_test,
                }
                rows.append(row)
                print(f"{set_name:9} {tgt:9} {kind:7} test_acc={row['chrono_test_acc']:.4f} "
                      f"test_auc={row['chrono_test_auc']:.4f} "
                      f"(in-sample acc={row['insample_train_acc']:.4f} auc={row['insample_train_auc']:.4f})",
                      flush=True)
    with open(OUT / "chrono_link.json", "w") as f:
        json.dump({"method": "train first 70% chronological, test last 30% chronological, "
                             "single split, no shuffling",
                   "n": n, "n_train": split, "n_test": n - split,
                   "train_end": str(df["timestamp_utc"].iloc[split - 1]),
                   "test_start": str(df["timestamp_utc"].iloc[split]),
                   "table": rows}, f, indent=2)
    print("saved chrono_link.json", flush=True)


if __name__ == "__main__":
    main()
