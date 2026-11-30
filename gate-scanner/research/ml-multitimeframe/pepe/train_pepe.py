"""PEPE multi-timeframe ML training (per-coin worker).

Data: ~/workspace/gate-scanner/research/data/pepe_klines{15,1h,4h}/
Fixed 9-feature list per TF, 1h-aligned grid, asof-backward merge (no lookahead).
Targets: dir24 / big_up / big_down over forward 24h.
Models: LogReg(C=1.0) on StandardScaler; HistGradientBoosting(max_depth=3,
max_iter=200, lr=0.1). CV: StratifiedKFold(5, shuffle) x seeds 0,1,2.
Single-threaded (n_jobs=1, OMP/OpenBLAS/MKL threads=1).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json, math, zipfile
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.inspection import permutation_importance

BASE = os.path.expanduser("~/workspace/gate-scanner/research")
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "ml-multitimeframe", "pepe")
os.makedirs(OUT, exist_ok=True)

INTERVALS = {"m15": ("pepe_klines15", pd.Timedelta(minutes=15)),
             "h1": ("pepe_klines1h", pd.Timedelta(hours=1)),
             "h4": ("pepe_klines4h", pd.Timedelta(hours=4))}
EXPECTED = {"m15": 78336, "h1": 19584, "h4": 4896}

FEATS = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
         "vol_ratio", "vol_regime", "ret1"]


def norm_ts(s):
    """Binance open_time: ms (1e12) or us (1e15). -> UTC datetime."""
    s = s.astype(np.int64)
    sec = np.where(s >= 10**14, s / 1e6, s / 1e3)
    return pd.to_datetime(sec, unit="s", utc=True)


def load_tf(key):
    dname, delta = INTERVALS[key]
    d = os.path.join(DATA, dname)
    frames = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        zf = zipfile.ZipFile(os.path.join(d, fn))
        for name in zf.namelist():
            if not name.endswith(".csv"):
                continue
            df = pd.read_csv(zf.open(name), header=None,
                             usecols=[0, 1, 2, 3, 4, 5, 6],
                             names=["open_time", "open", "high", "low",
                                    "close", "volume", "close_time"])
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["open_time"] = norm_ts(df["open_time"])
    df["close_time"] = norm_ts(df["close_time"])
    df = df.sort_values("open_time").drop_duplicates("open_time").reset_index(drop=True)
    # feature timestamp = bar close (open + interval), exact hour/quarter marks
    df["ts"] = df["open_time"] + delta
    return df


def compute_features(df, prefix):
    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    vol = df["volume"].astype(float)
    ret = close / close.shift(1) - 1
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + avg_gain / avg_loss)
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()
    pctb = (close - (sma20 - 2 * sd20)) / (4 * sd20)
    prev_close = close.shift(1)
    tr = np.maximum.reduce([high - low, (high - prev_close).abs(),
                            (low - prev_close).abs()])
    tr = pd.Series(tr, index=df.index)
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean()
    atr_c = atr / close
    atr_ratio = atr_c / atr_c.rolling(30).median()
    sma50 = close.rolling(50).mean()
    dist_ma = (close - sma50) / sma50
    vol_ratio = vol / vol.rolling(30).median()
    absret = ret.abs()
    vol_regime = absret.rolling(24).mean() / absret.rolling(180).median()
    out = pd.DataFrame({"ts": df["ts"].values})
    vals = {"mom6": close / close.shift(6) - 1,
            "mom24": close / close.shift(24) - 1,
            "rsi14": rsi, "pctb": pctb, "atr_ratio": atr_ratio,
            "dist_ma": dist_ma, "vol_ratio": vol_ratio,
            "vol_regime": vol_regime, "ret1": ret}
    for f in FEATS:
        out[f"{prefix}_{f}"] = vals[f].values.astype(np.float64)
    # Guard: zero-variance stretches (flat price) make pctb / atr_ratio /
    # vol_regime divide by zero -> +-inf. Those rows are unusable; mark NaN
    # so the global dropna removes them, and report how many.
    inf_counts = {}
    for c in out.columns:
        if c == "ts":
            continue
        n_inf = int(np.isinf(out[c].values).sum())
        if n_inf:
            inf_counts[c] = n_inf
    if inf_counts:
        print(f"  {prefix}: inf->NaN counts: {inf_counts}", flush=True)
    out.replace([np.inf, -np.inf], np.nan, inplace=True)
    return out


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / d, (c + m) / d


def fast_auc(y, s):
    """Mann-Whitney AUC via ranks (average ranks for ties)."""
    from scipy.stats import rankdata
    y = np.asarray(y)
    s = np.asarray(s)
    ranks = rankdata(s)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def boot_auc_ci(y, s, n_boot=500, seed=12345):
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    s = np.asarray(s)
    n = len(y)
    aucs = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        yb, sb = y[idx], s[idx]
        if yb.sum() == 0 or yb.sum() == n:
            aucs[b] = np.nan
        else:
            aucs[b] = fast_auc(yb, sb)
    aucs = aucs[~np.isnan(aucs)]
    return float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))


def main():
    print("== load ==", flush=True)
    raw, feat_dfs, verify = {}, {}, {}
    for key in ["m15", "h1", "h4"]:
        df = load_tf(key)
        raw[key] = df
        exp = EXPECTED[key]
        delta = INTERVALS[key][1]
        diffs = df["open_time"].diff().dropna()
        gaps = int((diffs != delta).sum())
        verify[key] = {
            "count": int(len(df)),
            "expected": exp,
            "match": int(len(df)) == exp,
            "first_open_utc": str(df["open_time"].iloc[0]),
            "last_open_utc": str(df["open_time"].iloc[-1]),
            "first_close_ts_utc": str(df["ts"].iloc[0]),
            "last_close_ts_utc": str(df["ts"].iloc[-1]),
            "gaps": gaps,
            "dup_open_times": int(df["open_time"].duplicated().sum()),
        }
        print(key, verify[key], flush=True)
        feat_dfs[key] = compute_features(df, key)
        del df

    print("== build 1h grid ==", flush=True)
    h1 = raw["h1"]
    grid = pd.DataFrame({"ts": h1["ts"].values})
    grid = grid.sort_values("ts").reset_index(drop=True)
    close1h = pd.Series(h1["close"].values.astype(float), index=grid["ts"])
    assert (grid["ts"].values == h1["ts"].values).all()
    frame = grid.copy()
    for key in ["m15", "h1", "h4"]:
        frame = pd.merge_asof(frame.sort_values("ts"),
                              feat_dfs[key].sort_values("ts"),
                              on="ts", direction="backward")
    # targets: forward 24h on the 1h close
    c = frame["ts"].map(close1h)
    fwd = c.shift(-24)
    ret24 = fwd / c - 1
    frame["ret24"] = ret24.values
    frame["dir24"] = (ret24 > 0).astype("Int64")
    frame["big_up"] = (ret24 >= 0.03).astype("Int64")
    frame["big_down"] = (ret24 <= -0.03).astype("Int64")
    frame.loc[ret24.isna(), ["dir24", "big_up", "big_down"]] = pd.NA

    feat_cols = [f"{p}_{f}" for p in ["m15", "h1", "h4"] for f in FEATS]
    n_before = len(frame)
    clean = frame.dropna(subset=feat_cols + ["dir24"]).reset_index(drop=True)
    print(f"grid rows {n_before}, after dropna {len(clean)}", flush=True)
    print("first ts:", clean["ts"].iloc[0], "last ts:", clean["ts"].iloc[-1], flush=True)

    balances = {}
    for t in ["dir24", "big_up", "big_down"]:
        vc = clean[t].value_counts(dropna=False).to_dict()
        balances[t] = {"n": int(len(clean)),
                       "pos": int((clean[t] == 1).sum()),
                       "neg": int((clean[t] == 0).sum()),
                       "pos_rate": float((clean[t] == 1).mean())}
        print(t, balances[t], flush=True)

    # save features (full grid incl. dropped rows? spec: 1h-aligned features +
    # 3 targets + timestamp -> save the CLEAN analysis frame; note it)
    clean_out = clean[["ts"] + feat_cols + ["ret24", "dir24", "big_up",
                                            "big_down"]].copy()
    clean_out = clean_out.rename(columns={"ts": "timestamp_utc"})
    clean_out.to_csv(os.path.join(OUT, "features_pepe.csv.gz"),
                     index=False, compression="gzip")
    print("saved features", clean_out.shape, flush=True)

    sets = {
        "m15": [c for c in feat_cols if c.startswith("m15_")],
        "h1": [c for c in feat_cols if c.startswith("h1_")],
        "h4": [c for c in feat_cols if c.startswith("h4_")],
        "m15+h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
        "m15+h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
        "h1+h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
        "all": feat_cols,
    }
    targets = ["dir24", "big_up", "big_down"]
    X_all = clean[feat_cols].values.astype(np.float64)
    col_index = {c: i for i, c in enumerate(feat_cols)}

    def make_model(name):
        if name == "logreg":
            return make_pipeline(StandardScaler(),
                                 LogisticRegression(C=1.0, max_iter=1000))
        return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                              learning_rate=0.1)

    results = {"coin": "PEPEUSDT", "verify": verify,
               "grid_rows": int(n_before), "effective_n": int(len(clean)),
               "first_ts_utc": str(clean["ts"].iloc[0]),
               "last_ts_utc": str(clean["ts"].iloc[-1]),
               "class_balances": balances,
               "method": {
                   "cv": "StratifiedKFold(5, shuffle=True) x seeds 0,1,2; "
                         "pooled OOF = concat of 3 seeds' OOF preds",
                   "acc_ci": "Wilson 95% on pooled OOF",
                   "auc_ci": "bootstrap 95% (500 resamples, seed 12345) "
                             "on pooled OOF proba, Mann-Whitney AUC",
                   "features": "Wilder RSI(14)/ATR(14); BB(20,2sd) ddof=1; "
                               "rolling medians incl. current bar",
                   "merge": "asof backward onto 1h close timestamps; "
                            "feature ts = TF bar open+interval",
               },
               "cells": [], "big_move_hit_rates": {},
               "unconditional_base_rates": {
                   "P_ret24_ge_+3%": float((clean["ret24"] >= 0.03).mean()),
                   "P_ret24_le_-3%": float((clean["ret24"] <= -0.03).mean())},
               }
    dir24_oof = {}  # (set, model) -> (y, proba_pooled, pred_pooled)

    for sname, cols in sets.items():
        Xi = X_all[:, [col_index[c] for c in cols]]
        for t in targets:
            y = clean[t].values.astype(int)
            base = float(max(y.mean(), 1 - y.mean()))
            for mname in ["logreg", "hgb"]:
                seed_acc, seed_auc = [], []
                pool_y, pool_p, pool_pred = [], [], []
                for seed in [0, 1, 2]:
                    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                    oof_p = np.zeros(len(y))
                    for tr, te in skf.split(Xi, y):
                        m = make_model(mname)
                        m.fit(Xi[tr], y[tr])
                        oof_p[te] = m.predict_proba(Xi[te])[:, 1]
                    oof_pred = (oof_p >= 0.5).astype(int)
                    seed_acc.append(float(accuracy_score(y, oof_pred)))
                    seed_auc.append(float(roc_auc_score(y, oof_p)))
                    pool_y.append(y)
                    pool_p.append(oof_p)
                    pool_pred.append(oof_pred)
                py = np.concatenate(pool_y)
                pp = np.concatenate(pool_p)
                ppred = np.concatenate(pool_pred)
                pooled_acc = float((ppred == py).mean())
                lo, hi = wilson(int((ppred == py).sum()), len(py))
                pooled_auc = fast_auc(py, pp)
                alo, ahi = boot_auc_ci(py, pp)
                cell = {"set": sname, "target": t, "model": mname,
                        "n": int(len(y)), "n_features": len(cols),
                        "baseline_acc": base,
                        "pooled_oof_acc": pooled_acc,
                        "acc_wilson95": [lo, hi],
                        "pooled_oof_auc": pooled_auc,
                        "auc_boot95": [alo, ahi],
                        "seed_acc_mean": float(np.mean(seed_acc)),
                        "seed_acc_sd": float(np.std(seed_acc, ddof=1)),
                        "seed_auc_mean": float(np.mean(seed_auc)),
                        "seed_auc_sd": float(np.std(seed_auc, ddof=1)),
                        "seed_accs": seed_acc, "seed_aucs": seed_auc}
                results["cells"].append(cell)
                print(f"{sname:7s} {t:8s} {mname:6s} acc={pooled_acc:.4f} "
                      f"[{lo:.4f},{hi:.4f}] auc={pooled_auc:.4f} "
                      f"[{alo:.4f},{ahi:.4f}] base={base:.4f}", flush=True)
                if t == "dir24":
                    dir24_oof[(sname, mname)] = (py, pp, ppred)

    # big-move hit rates from dir24 OOF preds
    ret24_clean = clean["ret24"].values.astype(float)
    for (sname, mname), (py, pp, ppred) in dir24_oof.items():
        # pooled across seeds: ret24 must be tiled x3 to match pooled rows
        r = np.tile(ret24_clean, 3)
        up = ppred == 1
        dn = ppred == 0
        hit_up = float((r[up] >= 0.03).mean()) if up.sum() else float("nan")
        hit_dn = float((r[dn] <= -0.03).mean()) if dn.sum() else float("nan")
        pooled = float(((r[up] >= 0.03).sum() + (r[dn] <= -0.03).sum())
                       / len(r))
        results["big_move_hit_rates"][f"{sname}|{mname}"] = {
            "n_pred_up": int(up.sum()), "n_pred_down": int(dn.sum()),
            "hit_up_ge_+3%": hit_up, "hit_down_le_-3%": hit_dn,
            "pooled_weighted": pooled}

    # best cell by dir24 AUC -> permutation importance, chrono 70/30
    dir_cells = [c for c in results["cells"] if c["target"] == "dir24"]
    best = max(dir_cells, key=lambda c: c["pooled_oof_auc"])
    results["best_cell_dir24"] = {k: best[k] for k in
                                  ["set", "target", "model", "pooled_oof_acc",
                                   "pooled_oof_auc", "n_features"]}
    print("BEST dir24 cell:", results["best_cell_dir24"], flush=True)
    cols = sets[best["set"]]
    Xi = X_all[:, [col_index[c] for c in cols]]
    y = clean["dir24"].values.astype(int)
    n = len(y)
    cut = int(0.70 * n)
    m = make_model(best["model"])
    m.fit(Xi[:cut], y[:cut])
    ins_acc = float(accuracy_score(y[:cut], m.predict(Xi[:cut])))
    ins_auc = float(roc_auc_score(y[:cut], m.predict_proba(Xi[:cut])[:, 1]))
    te_acc = float(accuracy_score(y[cut:], m.predict(Xi[cut:])))
    te_auc = float(roc_auc_score(y[cut:], m.predict_proba(Xi[cut:])[:, 1]))
    pi = permutation_importance(m, Xi[cut:], y[cut:], n_repeats=5,
                                random_state=0, scoring="roc_auc", n_jobs=1)
    imp = sorted(zip(cols, pi.importances_mean, pi.importances_std),
                 key=lambda z: -z[1])
    results["overfit_gap_best_cell"] = {
        "set": best["set"], "model": best["model"], "target": "dir24",
        "note": "IN-SAMPLE numbers are NOT evidence; shown only to size the "
                "overfit gap. Chrono split: train first 70%, test last 30%.",
        "train_n": cut, "test_n": n - cut,
        "in_sample_acc": ins_acc, "in_sample_auc": ins_auc,
        "chrono_test_acc": te_acc, "chrono_test_auc": te_auc,
        "pooled_oof_acc": best["pooled_oof_acc"],
        "pooled_oof_auc": best["pooled_oof_auc"],
        "auc_gap_in_sample_minus_oof": ins_auc - best["pooled_oof_auc"],
    }
    results["permutation_importance_best_cell"] = {
        "method": "permutation_importance, model trained on first 70% "
                  "chronologically, scored on last 30%, scoring=roc_auc, "
                  "n_repeats=5, random_state=0",
        "set": best["set"], "model": best["model"], "target": "dir24",
        "top10": [{"feature": f, "mean_auc_drop": float(a),
                   "sd": float(s)} for f, a, s in imp[:10]],
        "all": [{"feature": f, "mean_auc_drop": float(a),
                 "sd": float(s)} for f, a, s in imp],
    }
    print("overfit gap:", results["overfit_gap_best_cell"], flush=True)
    print("top importances:", results["permutation_importance_best_cell"]["top10"],
          flush=True)

    with open(os.path.join(OUT, "results_pepe.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("saved results_pepe.json", flush=True)
    return results


if __name__ == "__main__":
    main()
