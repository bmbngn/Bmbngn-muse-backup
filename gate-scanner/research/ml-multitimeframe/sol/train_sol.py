#!/usr/bin/env python3
"""SOL multi-timeframe ML — per task spec. Single coin (SOLUSDT) only.
Parses Binance monthly+daily kline zips, builds 1h-aligned 27-feature frame
(9 features x 15m/1h/4h, asof-merged backward), 3 targets (24h forward),
7 feature sets x 3 targets x 2 models, 3x5-fold stratified CV.
Single-threaded (n_jobs=1, OMP threads=1 via env).
"""
import os, json, math, zipfile, glob
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.inspection import permutation_importance

COIN = "SOL"
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/sol")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(0)

# ---------------- load klines ----------------
def load_tf(tf_dir, step):
    frames = []
    for zpath in sorted(glob.glob(os.path.join(DATA, tf_dir, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(z.open(name), header=None, usecols=[0, 1, 2, 3, 4, 5, 6])
                df.columns = ["open_time", "open", "high", "low", "close", "volume", "close_time"]
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    # normalize timestamps per VALUE: >=1e14 are microseconds (divide by 1e6),
    # otherwise milliseconds (divide by 1e3). Monthly zips are ms; some daily
    # zips are us, so the unit must be decided per row, not per column.
    # Exact integer conversion to ns (no float rounding of the .999 closes).
    for col in ["open_time", "close_time"]:
        v = df[col].astype("int64").to_numpy()
        ns = np.where(v >= 10**14, v * 1_000, v * 1_000_000).astype("int64")
        df[col] = pd.to_datetime(ns, unit="ns", utc=True)
    # bar close label = open_time + interval (== ceil of Binance close_time,
    # e.g. 1h bar closing 00:59:59.999 labels as 01:00:00); this is the
    # timestamp at which the bar's features become available.
    df["bar_close"] = df["open_time"] + pd.Timedelta(step)
    df = df.drop_duplicates(subset="open_time").sort_values("open_time").reset_index(drop=True)
    return df

def wilder_rsi(close, n=14):
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)
    avg_gain = gain.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    avg_loss = loss.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = avg_gain / avg_loss
    return 100 - 100 / (1 + rs)

def atr14(high, low, close, n=14):
    prev_close = close.shift(1)
    tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()

def compute_features(df, prefix):
    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    vol = df["volume"].astype(float)
    ret = close / close.shift(1) - 1
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()  # pandas ddof=1
    bb_up = sma20 + 2 * sd20
    bb_lo = sma20 - 2 * sd20
    atr = atr14(high, low, close, 14)
    atr_c = atr / close
    out = pd.DataFrame(index=df["bar_close"].values)
    out.index = pd.DatetimeIndex(out.index, tz="UTC").astype("datetime64[ns, UTC]")
    out[f"{prefix}_mom6"] = (close / close.shift(6) - 1).values
    out[f"{prefix}_mom24"] = (close / close.shift(24) - 1).values
    out[f"{prefix}_rsi14"] = wilder_rsi(close, 14).values
    out[f"{prefix}_pctb"] = ((close - bb_lo) / (bb_up - bb_lo)).values
    out[f"{prefix}_atr_ratio"] = (atr_c / atr_c.rolling(30).median()).values
    out[f"{prefix}_dist_ma"] = ((close - close.rolling(50).mean()) / close.rolling(50).mean()).values
    out[f"{prefix}_vol_ratio"] = (vol / vol.rolling(30).median()).values
    out[f"{prefix}_vol_regime"] = (ret.abs().rolling(24).mean() / ret.abs().rolling(180).median()).values
    out[f"{prefix}_ret1"] = ret.values
    return out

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
    # Fast rank-based AUC (identical to roc_auc_score, no sklearn overhead)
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

def main():
    counts = {}
    dfs = {}
    for tf, d in [("15m", "sol_klines15"), ("1h", "sol_klines1h"), ("4h", "sol_klines4h")]:
        df = load_tf(d, {"15m": "15min", "1h": "1h", "4h": "4h"}[tf])
        dfs[tf] = df
        counts[tf] = {
            "n_bars": int(len(df)),
            "first_open": str(df["open_time"].iloc[0]),
            "last_open": str(df["open_time"].iloc[-1]),
            "first_close": str(df["close_time"].iloc[0]),
            "last_close": str(df["close_time"].iloc[-1]),
            "n_unique_open": int(df["open_time"].nunique()),
        }
        # gap check on expected grid
        step = {"15m": "15min", "1h": "1h", "4h": "4h"}[tf]
        expected = pd.date_range(df["open_time"].iloc[0], df["open_time"].iloc[-1], freq=step, tz="UTC")
        counts[tf]["expected_bars"] = int(len(expected))
        counts[tf]["missing_bars"] = int(len(expected) - len(df))
        print(tf, counts[tf], flush=True)

    # features per TF indexed by TF close_time
    feats = {}
    for tf, prefix in [("15m", "m15"), ("1h", "h1"), ("4h", "h4")]:
        feats[prefix] = compute_features(dfs[tf], prefix)

    # 1h-aligned grid: 1h bar close_time 2024-09-01 00:00 -> 2026-11-25 23:00 UTC
    grid = pd.DataFrame(index=pd.date_range("2024-09-01 00:00", "2026-11-25 23:00", freq="1h", tz="UTC").astype("datetime64[ns, UTC]"))
    grid.index.name = "timestamp"
    frame = grid.copy()
    h1_close = dfs["1h"].set_index("bar_close")["close"].astype(float)
    h1_close.index = h1_close.index.astype("datetime64[ns, UTC]")
    frame["close_1h"] = h1_close.reindex(frame.index)
    for prefix in ["m15", "h1", "h4"]:
        frame = pd.merge_asof(frame, feats[prefix], left_index=True, right_index=True, direction="backward")

    # targets: forward 24h from 1h close
    close = frame["close_1h"]
    fwd = close.shift(-24)
    ret24 = fwd / close - 1
    frame["ret24"] = ret24
    frame["dir24"] = (ret24 > 0).astype("Int64")
    frame["big_up"] = (ret24 >= 0.03).astype("Int64")
    frame["big_down"] = (ret24 <= -0.03).astype("Int64")
    frame["dir24"] = frame["dir24"].where(ret24.notna())
    frame["big_up"] = frame["big_up"].where(ret24.notna())
    frame["big_down"] = frame["big_down"].where(ret24.notna())

    feat_cols = [c for c in frame.columns if c.startswith(("m15_", "h1_", "h4_"))]
    assert len(feat_cols) == 27, feat_cols
    before = len(frame)
    clean = frame.dropna(subset=feat_cols + ["dir24", "big_up", "big_down"]).copy()
    clean = clean.reset_index().rename(columns={"index": "timestamp"})
    print(f"grid rows {before}, after dropna {len(clean)}", flush=True)
    print("first ts", clean["timestamp"].iloc[0], "last ts", clean["timestamp"].iloc[-1], flush=True)

    # save features
    save_cols = ["timestamp"] + feat_cols + ["ret24", "dir24", "big_up", "big_down", "close_1h"]
    clean[save_cols].to_csv(os.path.join(OUT, "features_sol.csv.gz"), index=False, compression="gzip")

    balances = {}
    for t in ["dir24", "big_up", "big_down"]:
        vc = clean[t].value_counts(dropna=False).to_dict()
        balances[t] = {"n": int(len(clean)), "pos": int(vc.get(1, 0)), "neg": int(vc.get(0, 0)),
                       "pos_rate": float(clean[t].mean())}
    print("balances", balances, flush=True)

    sets = {
        "m15_only": [c for c in feat_cols if c.startswith("m15_")],
        "h1_only": [c for c in feat_cols if c.startswith("h1_")],
        "h4_only": [c for c in feat_cols if c.startswith("h4_")],
        "m15_h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
        "m15_h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
        "h1_h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
        "all": feat_cols,
    }
    targets = ["dir24", "big_up", "big_down"]
    X_all = clean[feat_cols].values.astype(float)

    def make_model(name):
        if name == "logreg":
            return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
        return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)

    results = {"coin": "SOL", "counts": counts, "effective_n": int(len(clean)),
               "grid_rows": int(before), "balances": balances, "cells": []}
    oof_dir24 = {}  # set -> pooled (y, prob) for big-move metric

    for sname, cols in sets.items():
        X = clean[cols].values.astype(float)
        for t in targets:
            y = clean[t].values.astype(int)
            base = float(max(y.mean(), 1 - y.mean()))
            for mname in ["logreg", "hgb"]:
                seed_accs, seed_aucs = [], []
                pool_y, pool_p, pool_pred = [], [], []
                for seed in [0, 1, 2]:
                    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                    oof_p = np.zeros(len(y))
                    for tr, te in skf.split(X, y):
                        m = make_model(mname)
                        m.fit(X[tr], y[tr])
                        oof_p[te] = m.predict_proba(X[te])[:, 1]
                    pred = (oof_p >= 0.5).astype(int)
                    seed_accs.append(float(accuracy_score(y, pred)))
                    seed_aucs.append(float(roc_auc_score(y, oof_p)))
                    pool_y.append(y); pool_p.append(oof_p); pool_pred.append(pred)
                py = np.concatenate(pool_y); pp = np.concatenate(pool_p); pr = np.concatenate(pool_pred)
                n_pool = len(py)
                acc = float((pr == py).mean())
                ci = wilson_ci(int((pr == py).sum()), n_pool)
                auc = float(roc_auc_score(py, pp))
                auc_ci = bootstrap_auc_ci(py, pp, 500, seed=0)
                cell = {"set": sname, "target": t, "model": mname, "n": int(len(y)),
                        "n_pooled": int(n_pool), "acc": acc, "acc_wilson95": ci,
                        "auc": auc, "auc_boot95": auc_ci,
                        "acc_mean_sd_seeds": [float(np.mean(seed_accs)), float(np.std(seed_accs, ddof=1))],
                        "auc_mean_sd_seeds": [float(np.mean(seed_aucs)), float(np.std(seed_aucs, ddof=1))],
                        "baseline_majority_acc": base,
                        "seed_accs": seed_accs, "seed_aucs": seed_aucs}
                results["cells"].append(cell)
                print(f"{sname:10s} {t:9s} {mname:6s} acc={acc:.4f} auc={auc:.4f} base={base:.4f}", flush=True)
                if t == "dir24":
                    oof_dir24.setdefault(sname, {})[mname] = (py, pp, pr)

    # big-move hit rates from dir24 pooled OOF predictions (per set; report both models, primary = best dir24 AUC model per set)
    ret24 = clean["ret24"].values.astype(float)
    ret24_pool = np.tile(ret24, 3)  # pooled OOF stacks 3 seeds: seed0, seed1, seed2 blocks
    bm = {}
    base_up = float((ret24 >= 0.03).mean()); base_dn = float((ret24 <= -0.03).mean())
    for sname, md in oof_dir24.items():
        bm[sname] = {}
        for mname, (py, pp, pr) in md.items():
            up_mask = pr == 1; dn_mask = pr == 0
            up_hit = float((ret24_pool[up_mask] >= 0.03).mean()) if up_mask.sum() else None
            dn_hit = float((ret24_pool[dn_mask] <= -0.03).mean()) if dn_mask.sum() else None
            n_up, n_dn = int(up_mask.sum()), int(dn_mask.sum())
            pooled = float((up_hit * n_up + dn_hit * n_dn) / (n_up + n_dn)) if (n_up + n_dn) else None
            bm[sname][mname] = {"pred_up_n": n_up, "pred_down_n": n_dn,
                                 "hit_rate_pred_up_ge3pct": up_hit, "hit_rate_pred_down_le-3pct": dn_hit,
                                 "pooled_weighted_hit_rate": pooled}
    results["big_move"] = {"base_P_ge3pct": base_up, "base_P_le-3pct": base_dn, "per_set": bm}

    # best cell by dir24 AUC
    dir_cells = [c for c in results["cells"] if c["target"] == "dir24"]
    best = max(dir_cells, key=lambda c: c["auc"])
    results["best_dir24_cell"] = {"set": best["set"], "model": best["model"], "auc": best["auc"], "acc": best["acc"]}
    print("BEST dir24:", best["set"], best["model"], best["auc"], flush=True)

    # permutation importance: train on first 70% chronologically, score last 30% (AUC), 5 perms
    cols = sets[best["set"]]
    X = clean[cols].values.astype(float)
    y = clean["dir24"].values.astype(int)
    n = len(y); cut = int(0.7 * n)
    m = make_model(best["model"])
    m.fit(X[:cut], y[:cut])
    pi = permutation_importance(m, X[cut:], y[cut:], n_repeats=5, random_state=0, scoring="roc_auc", n_jobs=1)
    imp = sorted(zip(cols, pi.importances_mean, pi.importances_std), key=lambda r: -r[1])
    results["best_cell_importance"] = {
        "method": "permutation_importance, model trained on first 70% chronological, scored on last 30%, scoring=roc_auc, n_repeats=5, random_state=0",
        "set": best["set"], "model": best["model"], "train_n": cut, "test_n": n - cut,
        "test_auc": float(roc_auc_score(y[cut:], m.predict_proba(X[cut:])[:, 1])),
        "test_acc": float(accuracy_score(y[cut:], m.predict(X[cut:]))),
        "importances": [{"feature": f, "mean": float(v), "std": float(s)} for f, v, s in imp],
    }
    print("top importances:", [(f, round(v, 4)) for f, v, s in imp[:10]], flush=True)

    # overfit gap: in-sample acc/AUC for best cell only, same chronological split model
    m_full = make_model(best["model"])
    m_full.fit(X, y)
    pin = m_full.predict_proba(X)[:, 1]
    results["overfit_gap_best_cell"] = {
        "set": best["set"], "model": best["model"],
        "in_sample_acc": float(accuracy_score(y, (pin >= 0.5).astype(int))),
        "in_sample_auc": float(roc_auc_score(y, pin)),
        "oof_acc": best["acc"], "oof_auc": best["auc"],
        "note": "In-sample numbers are shown ONLY here as an overfit-gap diagnostic; they are not evidence of predictive skill.",
    }

    with open(os.path.join(OUT, "results_sol.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
