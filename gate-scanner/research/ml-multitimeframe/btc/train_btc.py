#!/usr/bin/env python3
"""BTC multi-timeframe ML — per-coin worker (BTC only).

Data: ~/workspace/gate-scanner/research/data/btc_klines{15,1h,4h}/ (raw zips).
Features: fixed 9 per TF (15m, 1h, 4h), asof-merged BACKWARD onto 1h grid.
Targets: dir24 / big_up / big_down over forward 24h.
Models: LogReg(C=1.0, scaler) + HistGB(max_depth=3, max_iter=200, lr=0.1).
CV: StratifiedKFold(5, shuffle) x seeds 0,1,2. n_jobs=1.
"""
import os, json, math, zipfile, glob, io, csv
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.inspection import permutation_importance

BASE = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/btc")
os.makedirs(OUT, exist_ok=True)
rng_global = np.random.default_rng(0)

def norm_ts(x):
    return x // 10**6 if x >= 10**14 else x // 10**3  # -> epoch seconds

def load_tf(tf, d):
    files = sorted(glob.glob(os.path.join(BASE, d, "*.zip")))
    rows = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                txt = z.read(name).decode()
                for r in csv.reader(io.StringIO(txt)):
                    if not r or not r[0].lstrip("-").isdigit():
                        continue
                    ot = norm_ts(int(r[0]))
                    rows.append((ot, float(r[1]), float(r[2]), float(r[3]),
                                 float(r[4]), float(r[5])))
    df = pd.DataFrame(rows, columns=["open_ts", "open", "high", "low", "close", "volume"])
    df = df.sort_values("open_ts").drop_duplicates("open_ts")
    step = {"15m": 900, "1h": 3600, "4h": 14400}[tf]
    df["close_time"] = pd.to_datetime(df["open_ts"] + step, unit="s", utc=True)
    return df

def wilder_rsi(close, n=14):
    d = close.diff()
    gain = d.clip(lower=0)
    loss = (-d).clip(lower=0)
    ag = gain.ewm(alpha=1 / n, adjust=False).mean()
    al = loss.ewm(alpha=1 / n, adjust=False).mean()
    rs = ag / al
    return 100 - 100 / (1 + rs)

def atr(close, high, low, n=14):
    prev_close = close.shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(),
                    (low - prev_close).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()

def tf_features(df, prefix):
    close, high, low, vol = df["close"], df["high"], df["low"], df["volume"]
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()
    a = atr(close, high, low, 14)
    atr_c = a / close
    ret = close / close.shift(1) - 1
    feats = pd.DataFrame(index=df.index)
    feats[f"{prefix}_mom6"] = close / close.shift(6) - 1
    feats[f"{prefix}_mom24"] = close / close.shift(24) - 1
    feats[f"{prefix}_rsi14"] = wilder_rsi(close, 14)
    feats[f"{prefix}_pctb"] = (close - (sma20 - 2 * sd20)) / ((sma20 + 2 * sd20) - (sma20 - 2 * sd20))
    feats[f"{prefix}_atr_ratio"] = atr_c / atr_c.rolling(30).median()
    sma50 = close.rolling(50).mean()
    feats[f"{prefix}_dist_ma"] = (close - sma50) / sma50
    feats[f"{prefix}_vol_ratio"] = vol / vol.rolling(30).median()
    feats[f"{prefix}_vol_regime"] = ret.abs().rolling(24).mean() / ret.abs().rolling(180).median()
    feats[f"{prefix}_ret1"] = ret
    feats["close_time"] = df["close_time"]
    return feats

def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)

def _auc_rank(y, p):
    # Mann-Whitney U via ranks, ties get average rank (fully vectorized)
    p = np.asarray(p, dtype=float)
    y = np.asarray(y)
    order = np.argsort(p, kind="mergesort")
    sp = p[order]
    _, counts = np.unique(sp, return_counts=True)
    ends = np.cumsum(counts)
    starts = ends - counts
    avg_rank = (starts + ends - 1) / 2.0 + 1
    ranks = np.empty(len(p), dtype=float)
    ranks[order] = np.repeat(avg_rank, counts)
    n1 = int(y.sum()); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def boot_auc_ci(y, p, n_boot=500, seed=0):
    rng = np.random.default_rng(seed)
    y = np.asarray(y); p = np.asarray(p)
    aucs = []
    n = len(y)
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        aucs.append(_auc_rank(y[idx], p[idx]))
    if not aucs:
        return (float("nan"), float("nan"))
    return (float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5)))

# ---------- load ----------
counts = {}
dfs = {}
for tf, d in [("15m", "btc_klines15"), ("1h", "btc_klines1h"), ("4h", "btc_klines4h")]:
    df = load_tf(tf, d)
    dfs[tf] = df
    counts[tf] = {
        "files": len(glob.glob(os.path.join(BASE, d, "*.zip"))),
        "bars": int(len(df)),
        "first_open_utc": df["close_time"].iloc[0].strftime("%Y-%m-%d %H:%M"),
        "last_close_utc": df["close_time"].iloc[-1].strftime("%Y-%m-%d %H:%M"),
    }
    print(tf, counts[tf], flush=True)

# ---------- features, 1h-aligned ----------
grid = pd.DataFrame({"close_time": dfs["1h"]["close_time"]})
grid = grid.sort_values("close_time").reset_index(drop=True)
h1_close = dfs["1h"][["close_time", "close"]].rename(columns={"close": "close_1h"})
grid = grid.merge(h1_close, on="close_time", how="left")

for tf, prefix in [("15m", "m15"), ("1h", "h1"), ("4h", "h4")]:
    f = tf_features(dfs[tf], prefix)
    f = f.sort_values("close_time")
    grid = pd.merge_asof(grid.sort_values("close_time"), f,
                         on="close_time", direction="backward")
    print("merged", prefix, "cols now", grid.shape, flush=True)

# ---------- targets ----------
grid["ret24"] = grid["close_1h"].shift(-24) / grid["close_1h"] - 1
grid["dir24"] = (grid["ret24"] > 0).astype("Int64")
grid["big_up"] = (grid["ret24"] >= 0.03).astype("Int64")
grid["big_down"] = (grid["ret24"] <= -0.03).astype("Int64")

feat_cols = [c for c in grid.columns if c.startswith(("m15_", "h1_", "h4_"))]
target_cols = ["dir24", "big_up", "big_down"]
keep = ["close_time", "close_1h", "ret24"] + feat_cols + target_cols
FEAT_PATH = os.path.join(OUT, "features_btc.csv.gz")
if os.path.exists(FEAT_PATH):
    data = pd.read_csv(FEAT_PATH, parse_dates=["close_time"])
    print("loaded existing features_btc.csv.gz, n =", len(data), flush=True)
else:
    data = grid[keep].dropna(subset=feat_cols + target_cols).reset_index(drop=True)
    print("effective n:", len(data), "dropped:", len(grid) - len(data), flush=True)
    data.to_csv(FEAT_PATH, index=False, compression="gzip")
    print("saved features_btc.csv.gz", flush=True)
feat_cols = [c for c in data.columns if c.startswith(("m15_", "h1_", "h4_"))]

balances = {}
for t in target_cols:
    vc = data[t].astype(int).value_counts().to_dict()
    balances[t] = {"n": int(len(data)), "pos": int(vc.get(1, 0)),
                   "neg": int(vc.get(0, 0)), "pos_rate": float(vc.get(1, 0) / len(data))}
    print(t, balances[t], flush=True)

# ---------- feature sets / models ----------
SETS = {
    "m15": [c for c in feat_cols if c.startswith("m15_")],
    "h1": [c for c in feat_cols if c.startswith("h1_")],
    "h4": [c for c in feat_cols if c.startswith("h4_")],
    "m15+h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
    "m15+h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
    "h1+h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
    "all": feat_cols,
}

def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1)

results = {}
bigmove = {}
best_dir24 = None  # (auc_mean, set, model)
oof_store = {}  # (set, target, model) -> pooled OOF proba across seeds (concat)
CELL_PATH = os.path.join(OUT, "cells.jsonl")
done_cells = {}
if os.path.exists(CELL_PATH):
    for line in open(CELL_PATH):
        try:
            r = json.loads(line)
            done_cells[f"{r['feature_set']}|{r['target']}|{r['model']}"] = r
        except Exception:
            pass
    print("resuming with", len(done_cells), "cells done", flush=True)
    results.update(done_cells)
    for k, r in done_cells.items():
        if r["target"] == "dir24":
            npz = os.path.join(OUT, f"oof_{k.replace('|', '_')}.npz")
            if os.path.exists(npz):
                z = np.load(npz)
                oof_store[tuple(k.split("|"))] = (z["y"], z["p"])
        if r["target"] == "dir24":
            a = r["auc_mean_seeds"]
            if best_dir24 is None or a > best_dir24[0]:
                best_dir24 = (a, r["feature_set"], r["model"])

for sname, cols in SETS.items():
    X = data[cols].to_numpy(dtype=float)
    for t in target_cols:
        y = data[t].astype(int).to_numpy()
        base_acc = max(np.mean(y), 1 - np.mean(y))
        for mname in ["logreg", "hgb"]:
            if f"{sname}|{t}|{mname}" in done_cells:
                print("skip done", sname, t, mname, flush=True)
                continue
            accs, aucs = [], []
            oof_p_all, oof_y_all = [], []
            for seed in [0, 1, 2]:
                skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                oof = np.zeros(len(y))
                for tr, te in skf.split(X, y):
                    m = make_model(mname)
                    m.fit(X[tr], y[tr])
                    oof[te] = m.predict_proba(X[te])[:, 1]
                accs.append(float(accuracy_score(y, (oof >= 0.5).astype(int))))
                aucs.append(float(roc_auc_score(y, oof)))
                oof_p_all.append(oof); oof_y_all.append(y)
            oof_p = np.concatenate(oof_p_all); oof_y = np.concatenate(oof_y_all)
            oof_store[(sname, t, mname)] = (oof_y, oof_p)
            pooled_acc = float(accuracy_score(oof_y, (oof_p >= 0.5).astype(int)))
            pooled_auc = float(roc_auc_score(oof_y, oof_p))
            k = int(np.sum((oof_p >= 0.5).astype(int) == oof_y))
            wlo, whi = wilson(k, len(oof_y))
            alo, ahi = boot_auc_ci(oof_y, oof_p, 500, seed=0)
            key = f"{sname}|{t}|{mname}"
            results[key] = {
                "feature_set": sname, "target": t, "model": mname,
                "n": int(len(data)), "n_features": len(cols),
                "acc_pooled_oof": pooled_acc,
                "acc_wilson95": [wlo, whi],
                "acc_mean_seeds": float(np.mean(accs)), "acc_sd_seeds": float(np.std(accs, ddof=1)),
                "auc_pooled_oof": pooled_auc,
                "auc_boot95": [alo, ahi],
                "auc_mean_seeds": float(np.mean(aucs)), "auc_sd_seeds": float(np.std(aucs, ddof=1)),
                "acc_per_seed": accs, "auc_per_seed": aucs,
                "majority_baseline_acc": float(base_acc),
            }
            with open(CELL_PATH, "a") as fh:
                fh.write(json.dumps(results[key]) + "\n")
            if t == "dir24":
                np.savez_compressed(os.path.join(OUT, f"oof_{key.replace('|', '_')}.npz"),
                                    y=oof_y, p=oof_p)
            if t == "dir24" and (best_dir24 is None or float(np.mean(aucs)) > best_dir24[0]):
                best_dir24 = (float(np.mean(aucs)), sname, mname)
            print(key, f"acc {pooled_acc:.4f} (mean {np.mean(accs):.4f}±{np.std(accs, ddof=1):.4f})",
                  f"auc {pooled_auc:.4f} (mean {np.mean(aucs):.4f}±{np.std(aucs, ddof=1):.4f})",
                  f"base {base_acc:.4f}", flush=True)

# ---------- big-move hit rate (dir24 OOF, per set, both models) ----------
ret24 = data["ret24"].to_numpy(dtype=float)
base_up = float(np.mean(ret24 >= 0.03)); base_dn = float(np.mean(ret24 <= -0.03))
for sname in SETS:
    bigmove[sname] = {}
    for mname in ["logreg", "hgb"]:
        # use seed-0-equivalent pooled OOF: average proba across the 3 seed repeats
        # (oof_store holds concatenated 3x; reshape to (3, n) and average)
        oy, op = oof_store[(sname, "dir24", mname)]
        n = len(data)
        op_avg = op.reshape(3, n).mean(axis=0)
        pred_up = op_avg >= 0.5
        n_up = int(pred_up.sum()); n_dn = int((~pred_up).sum())
        hit_up = float(np.mean(ret24[pred_up] >= 0.03)) if n_up else float("nan")
        hit_dn = float(np.mean(ret24[~pred_up] <= -0.03)) if n_dn else float("nan")
        pooled = float((n_up * hit_up + n_dn * hit_dn) / (n_up + n_dn)) if (n_up + n_dn) else float("nan")
        bigmove[sname][mname] = {
            "n_pred_up": n_up, "n_pred_down": n_dn,
            "hit_up_ge3pct": hit_up, "hit_down_le-3pct": hit_dn,
            "hit_pooled_weighted": pooled,
        }
bigmove["_base_rates"] = {"P_ret24_ge_+3pct": base_up, "P_ret24_le_-3pct": base_dn}

# ---------- overfit gap + importances for best dir24 cell ----------
b_auc, b_set, b_model = best_dir24
cols = SETS[b_set]
X = data[cols].to_numpy(dtype=float)
y = data["dir24"].astype(int).to_numpy()
split = int(0.7 * len(data))
m_full = make_model(b_model)
m_full.fit(X[:split], y[:split])
tr_p = m_full.predict_proba(X[:split])[:, 1]
te_p = m_full.predict_proba(X[split:])[:, 1]
overfit = {
    "best_cell": {"feature_set": b_set, "model": b_model, "dir24_auc_mean_seeds": b_auc},
    "train_first70_n": int(split), "test_last30_n": int(len(data) - split),
    "in_sample_train_acc": float(accuracy_score(y[:split], (tr_p >= 0.5).astype(int))),
    "in_sample_train_auc": float(roc_auc_score(y[:split], tr_p)),
    "out_sample_test_acc": float(accuracy_score(y[split:], (te_p >= 0.5).astype(int))),
    "out_sample_test_auc": float(roc_auc_score(y[split:], te_p)),
}
print("OVERFIT GAP", overfit, flush=True)

pi = permutation_importance(m_full, X[split:], y[split:], n_repeats=5,
                            random_state=0, scoring="roc_auc", n_jobs=1)
imp = sorted(zip(cols, pi.importances_mean, pi.importances_std),
             key=lambda r: -r[1])
importances = [{"feature": f, "mean_auc_drop": float(m), "sd": float(s)}
               for f, m, s in imp]
print("TOP IMPORTANCES", importances[:10], flush=True)

out_json = {
    "coin": "BTCUSDT",
    "bar_counts": counts,
    "grid": {"index": "1h close_time", "first": str(data["close_time"].iloc[0]),
             "last": str(data["close_time"].iloc[-1])},
    "effective_n": int(len(data)),
    "class_balances": balances,
    "feature_sets": {k: v for k, v in SETS.items()},
    "results": results,
    "big_move_hit_rates": bigmove,
    "best_dir24_cell": {"feature_set": b_set, "model": b_model,
                        "dir24_auc_mean_seeds": b_auc},
    "overfit_gap_best_cell": overfit,
    "permutation_importance_best_cell": {
        "method": ("model trained on first 70% chronologically, scored on last 30% "
                   "(roc_auc), sklearn permutation_importance, 5 permutations per feature"),
        "top10": importances[:10], "all": importances},
    "cv": "StratifiedKFold(5, shuffle=True), seeds 0,1,2; pooled OOF = concat across "
          "folds; acc CI = Wilson 95% on pooled OOF across 3 seed repeats; "
          "AUC CI = bootstrap 95% (500 resamples) on pooled OOF across 3 seed repeats",
}
with open(os.path.join(OUT, "results_btc.json"), "w") as f:
    json.dump(out_json, f, indent=2)
print("saved results_btc.json", flush=True)
