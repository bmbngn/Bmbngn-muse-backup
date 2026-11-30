#!/usr/bin/env python3
"""BTC chronological forward check — PRIMARY honest result.

Same 7 sets x 3 targets x 2 models as the shuffled-CV run, but a single
chronological split: train first 70%, test last 30%. No shuffling, so no
near-duplicate rows across the train/test boundary (rows t and t+1 share
23/24h of the forward window, and h4 features are constant over 4h blocks).

Also records in-sample train acc/AUC per cell, so each cell has the full
chain: in-sample -> shuffled OOF (from results_btc.json) -> chronological.
Big-move hit rates recomputed from the chronological dir24 models.
"""
import os, json, math
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, accuracy_score

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/btc")
FEAT = os.path.join(OUT, "features_btc.csv.gz")

def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)

def _auc_rank(y, p):
    p = np.asarray(p, dtype=float); y = np.asarray(y)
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

def boot_auc_ci(y, p, n_boot=500, seed=0):
    rng = np.random.default_rng(seed)
    y = np.asarray(y); p = np.asarray(p); n = len(y); aucs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        aucs.append(_auc_rank(y[idx], p[idx]))
    return (float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))) if aucs else (float("nan"), float("nan"))

def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)

data = pd.read_csv(FEAT, parse_dates=["close_time"])
feat_cols = [c for c in data.columns if c.startswith(("m15_", "h1_", "h4_"))]
SETS = {
    "m15": [c for c in feat_cols if c.startswith("m15_")],
    "h1": [c for c in feat_cols if c.startswith("h1_")],
    "h4": [c for c in feat_cols if c.startswith("h4_")],
    "m15+h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
    "m15+h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
    "h1+h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
    "all": feat_cols,
}
split = int(0.7 * len(data))
print(f"n={len(data)} train_first70={split} test_last30={len(data) - split}")
print(f"train {data['close_time'].iloc[0]} -> {data['close_time'].iloc[split - 1]}")
print(f"test  {data['close_time'].iloc[split]} -> {data['close_time'].iloc[-1]}")

chrono = {}
bigmove_chrono = {}
ret24 = data["ret24"].to_numpy(dtype=float)
te_ret = ret24[split:]
base_up = float(np.mean(te_ret >= 0.03)); base_dn = float(np.mean(te_ret <= -0.03))

for sname, cols in SETS.items():
    X = data[cols].to_numpy(dtype=float)
    for t in ["dir24", "big_up", "big_down"]:
        y = data[t].astype(int).to_numpy()
        base_acc = float(max(np.mean(y[split:]), 1 - np.mean(y[split:])))
        for mname in ["logreg", "hgb"]:
            m = make_model(mname)
            m.fit(X[:split], y[:split])
            tr_p = m.predict_proba(X[:split])[:, 1]
            te_p = m.predict_proba(X[split:])[:, 1]
            yte = y[split:]
            te_pred = (te_p >= 0.5).astype(int)
            acc = float(accuracy_score(yte, te_pred))
            auc = float(roc_auc_score(yte, te_p))
            k = int(np.sum(te_pred == yte))
            wlo, whi = wilson(k, len(yte))
            alo, ahi = boot_auc_ci(yte, te_p, 500, seed=0)
            key = f"{sname}|{t}|{mname}"
            chrono[key] = {
                "feature_set": sname, "target": t, "model": mname,
                "n_train": int(split), "n_test": int(len(data) - split),
                "acc_chrono": acc, "acc_wilson95": [wlo, whi],
                "auc_chrono": auc, "auc_boot95": [alo, ahi],
                "in_sample_train_acc": float(accuracy_score(y[:split], (tr_p >= 0.5).astype(int))),
                "in_sample_train_auc": float(roc_auc_score(y[:split], tr_p)),
                "majority_baseline_acc_test": base_acc,
            }
            print(key, f"chrono acc {acc:.4f} auc {auc:.4f} | train acc "
                  f"{chrono[key]['in_sample_train_acc']:.4f} auc "
                  f"{chrono[key]['in_sample_train_auc']:.4f} | base {base_acc:.4f}", flush=True)
            if t == "dir24":
                pred_up = te_p >= 0.5
                n_up = int(pred_up.sum()); n_dn = int((~pred_up).sum())
                hit_up = float(np.mean(te_ret[pred_up] >= 0.03)) if n_up else float("nan")
                hit_dn = float(np.mean(te_ret[~pred_up] <= -0.03)) if n_dn else float("nan")
                pooled = float((n_up * hit_up + n_dn * hit_dn) / (n_up + n_dn))
                bigmove_chrono.setdefault(sname, {})[mname] = {
                    "n_pred_up": n_up, "n_pred_down": n_dn,
                    "hit_up_ge3pct": hit_up, "hit_down_le-3pct": hit_dn,
                    "hit_pooled_weighted": pooled}
bigmove_chrono["_base_rates_test30"] = {"P_ret24_ge_+3pct": base_up, "P_ret24_le_-3pct": base_dn}

with open(os.path.join(OUT, "chrono_btc.json"), "w") as f:
    json.dump({"chronological": chrono, "big_move_hit_rates_chronological": bigmove_chrono,
               "split": {"train_first70_n": split, "test_last30_n": len(data) - split,
                         "test_start": str(data["close_time"].iloc[split]),
                         "test_end": str(data["close_time"].iloc[-1])}}, f, indent=2)
print("saved chrono_btc.json")
