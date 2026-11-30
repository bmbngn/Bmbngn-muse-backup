#!/usr/bin/env python3
"""BNB multi-timeframe ML — per-coin worker (BNB only).
Features: fixed 9 per TF (15m, 1h, 4h), asof-merged backward onto 1h grid.
Targets: dir24 / big_up / big_down over forward 24h.
Models: LogReg(C=1.0) on StandardScaler; HistGB(max_depth=3, max_iter=200, lr=0.1).
CV: StratifiedKFold(5, shuffle) seeds 0,1,2.
"""
import os, json, math, zipfile, glob
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.inspection import permutation_importance

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/bnb")
os.makedirs(OUT, exist_ok=True)
GRID_END = pd.Timestamp("2026-11-25 23:00", tz="UTC")
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time",
        "qav", "n_trades", "tbb", "tbq", "ignore"]
FEATS = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
         "vol_ratio", "vol_regime", "ret1"]


def load_klines(d):
    frames = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if name.endswith(".csv"):
                    with z.open(name) as f:
                        frames.append(pd.read_csv(
                            f, header=None, names=COLS,
                            usecols=["open_time", "open", "high", "low", "close", "volume"]))
    df = pd.concat(frames, ignore_index=True)
    ot = df["open_time"].to_numpy(dtype=np.int64)
    # normalize: us (>=1e14) -> /1e6, ms -> /1e3, both to ms
    ot_ms = np.where(ot >= 10**14, ot // 1000, ot)
    df["ts_open"] = pd.to_datetime(ot_ms, unit="ms", utc=True)
    df = df.drop(columns=["open_time"]).drop_duplicates("ts_open").sort_values("ts_open")
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = df[c].astype(np.float64)
    return df.reset_index(drop=True)


def rsi_wilder(close, n=14):
    d = close.diff()
    up = d.clip(lower=0.0)
    dn = (-d).clip(lower=0.0)
    au = up.ewm(alpha=1.0 / n, adjust=False).mean()
    ad = dn.ewm(alpha=1.0 / n, adjust=False).mean()
    rs = au / ad
    return 100.0 - 100.0 / (1.0 + rs)


def atr_wilder(high, low, close, n=14):
    pc = close.shift(1)
    tr = pd.concat([(high - low).abs(), (high - pc).abs(), (low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False).mean()


def compute_features(df, interval):
    """Features on TF's own bars. Index = bar close time (open + interval)."""
    close, high, low, vol = df["close"], df["high"], df["low"], df["volume"]
    mid = close.rolling(20).mean()
    sd = close.rolling(20).std(ddof=1)
    atr = atr_wilder(high, low, close, 14)
    atr_c = atr / close
    ret = close.pct_change()
    absret = ret.abs()
    out = pd.DataFrame({
        "mom6": close / close.shift(6) - 1,
        "mom24": close / close.shift(24) - 1,
        "rsi14": rsi_wilder(close, 14),
        "pctb": (close - (mid - 2 * sd)) / ((mid + 2 * sd) - (mid - 2 * sd)),
        "atr_ratio": atr_c / atr_c.rolling(30).median(),
        "dist_ma": (close - close.rolling(50).mean()) / close.rolling(50).mean(),
        "vol_ratio": vol / vol.rolling(30).median(),
        "vol_regime": absret.rolling(24).mean() / absret.rolling(180).median(),
        "ret1": ret,
    })
    out["ts"] = df["ts_open"] + interval
    return out.set_index("ts")


def wilson(p, n, z=1.959964):
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / den, (c + m) / den


def fast_auc(y, s):
    """Rank-based AUC, no sklearn (used inside bootstrap)."""
    y = np.asarray(y, dtype=bool)
    s = np.asarray(s, dtype=float)
    pos = s[y]; neg = np.sort(s[~y])
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = np.searchsorted(neg, pos, side="left")   # neg < pos
    ge = np.searchsorted(neg, pos, side="right")  # neg <= pos
    return float((gt.sum() + 0.5 * (ge - gt).sum()) / (len(pos) * len(neg)))


def boot_auc_ci(y, s, n_boot=500, seed=123):
    rng = np.random.default_rng(seed)
    y = np.asarray(y); s = np.asarray(s)
    n = len(y)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        vals.append(fast_auc(y[idx], s[idx]))
    vals = np.array(vals)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def main():
    print("== data verification ==", flush=True)
    info = {}
    dfs = {}
    for tf, sub, interval in [("15m", "bnb_klines15", pd.Timedelta(minutes=15)),
                              ("1h", "bnb_klines1h", pd.Timedelta(hours=1)),
                              ("4h", "bnb_klines4h", pd.Timedelta(hours=4))]:
        df = load_klines(os.path.join(DATA, sub))
        dfs[tf] = (df, interval)
        first, last = df["ts_open"].iloc[0], df["ts_open"].iloc[-1]
        exp = int((last - first) / interval) + 1
        gaps = exp - len(df)
        info[tf] = {"bars": int(len(df)), "first_open_utc": str(first),
                    "last_open_utc": str(last), "expected_if_continuous": exp, "gaps": int(gaps)}
        print(f"{tf}: n={len(df)} first={first} last={last} expected={exp} gaps={gaps}", flush=True)

    df1h, _ = dfs["1h"]
    # 1h close series indexed by bar close time (open + 1h)
    close_1h = pd.Series(df1h["close"].to_numpy(),
                         index=df1h["ts_open"] + pd.Timedelta(hours=1))
    first_close = close_1h.index[0]
    grid = pd.date_range(first_close, GRID_END, freq="h", tz="UTC")
    print(f"grid: {grid[0]} -> {grid[-1]}  n_grid={len(grid)}", flush=True)

    feat_frames = {}
    for tf, (df, interval) in dfs.items():
        f = compute_features(df, interval)
        prefix = {"15m": "m15", "1h": "h1", "4h": "h4"}[tf]
        f.columns = [f"{prefix}_{c}" for c in f.columns]
        feat_frames[tf] = f

    frame = pd.DataFrame(index=grid)
    for tf in ["15m", "1h", "4h"]:
        frame = pd.merge_asof(frame, feat_frames[tf],
                              left_index=True, right_index=True, direction="backward")
    # targets
    cg = close_1h.reindex(grid)
    ret24 = cg.shift(-24) / cg - 1
    # targets — NaN where ret24 is missing (last 24h), so dropna removes them
    frame["ret24"] = ret24
    frame["dir24"] = pd.Series(np.where(ret24.isna(), np.nan, (ret24 > 0).astype(float)),
                               index=frame.index, dtype="Float64")
    frame["big_up"] = pd.Series(np.where(ret24.isna(), np.nan, (ret24 >= 0.03).astype(float)),
                                index=frame.index, dtype="Float64")
    frame["big_down"] = pd.Series(np.where(ret24.isna(), np.nan, (ret24 <= -0.03).astype(float)),
                                  index=frame.index, dtype="Float64")
    frame["close"] = cg
    feat_cols = [c for c in frame.columns if c.startswith(("m15_", "h1_", "h4_"))]
    assert len(feat_cols) == 27, feat_cols
    frame = frame.dropna(subset=feat_cols + ["dir24", "big_up", "big_down"])
    frame.index.name = "timestamp_utc"
    n = len(frame)
    print(f"effective n={n}  range {frame.index[0]} -> {frame.index[-1]}", flush=True)
    balances = {}
    for t in ["dir24", "big_up", "big_down"]:
        vc = frame[t].value_counts().to_dict()
        balances[t] = {"n1": int(vc.get(1, 0)), "n0": int(vc.get(0, 0)),
                       "p1": float(frame[t].mean())}
        print(f"  {t}: pos={vc.get(1,0)} neg={vc.get(0,0)} p1={frame[t].mean():.4f}", flush=True)
    base_up = float((frame["ret24"] >= 0.03).mean())
    base_dn = float((frame["ret24"] <= -0.03).mean())
    print(f"  base P(+3%)={base_up:.4f}  P(-3%)={base_dn:.4f}", flush=True)

    # save features
    out_csv = frame.reset_index()
    out_csv.to_csv(os.path.join(OUT, "features_bnb.csv.gz"), index=False, compression="gzip")
    print("saved features_bnb.csv.gz", flush=True)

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

    def make_model(name):
        if name == "logreg":
            return Pipeline([("sc", StandardScaler()),
                             ("clf", LogisticRegression(C=1.0, max_iter=1000))])
        return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)

    results = {}
    bigmove = {}
    dir24_oof = {}  # (set, model) -> pooled OOF proba (3 seeds concatenated)
    ckpt_json = os.path.join(OUT, "results_bnb_partial.json")
    ckpt_npz = os.path.join(OUT, "dir24_oof_partial.npz")
    if os.path.exists(ckpt_json):
        results = json.load(open(ckpt_json))
        print(f"resumed: {len(results)} cells already done", flush=True)
    if os.path.exists(ckpt_npz):
        z = np.load(ckpt_npz)
        for k in z.files:
            sname, mname = k.rsplit("|", 1)
            dir24_oof[(sname, mname)] = z[k]
    for sname, cols in sets.items():
        X = frame[cols].to_numpy(dtype=np.float64)
        for t in targets:
            y = frame[t].to_numpy(dtype=int)
            baseline = float(max(y.mean(), 1 - y.mean()))
            for mname in ["logreg", "hgb"]:
                _key = f"{sname}|{t}|{mname}"
                if _key in results:
                    print(f"{_key}: SKIPPED (checkpoint)", flush=True)
                    continue
                oof_p = np.zeros((3, n))
                oof_y = np.zeros((3, n), dtype=int)
                seed_acc, seed_auc = [], []
                for si, seed in enumerate([0, 1, 2]):
                    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                    proba = np.zeros(n)
                    for tr, te in skf.split(X, y):
                        m = make_model(mname)
                        m.fit(X[tr], y[tr])
                        proba[te] = m.predict_proba(X[te])[:, 1]
                    oof_p[si] = proba
                    pred = (proba >= 0.5).astype(int)
                    seed_acc.append(float(accuracy_score(y, pred)))
                    seed_auc.append(float(roc_auc_score(y, proba)))
                pooled_p = oof_p.ravel()
                pooled_y = np.tile(y, 3)
                if t == "dir24":
                    dir24_oof[(sname, mname)] = pooled_p
                pooled_pred = (pooled_p >= 0.5).astype(int)
                acc = float(accuracy_score(pooled_y, pooled_pred))
                lo, hi = wilson(acc, len(pooled_y))
                auc = float(roc_auc_score(pooled_y, pooled_p))
                alo, ahi = boot_auc_ci(pooled_y, pooled_p, 500)
                key = f"{sname}|{t}|{mname}"
                results[key] = {
                    "feature_set": sname, "target": t, "model": mname, "n": n,
                    "acc_pooled": acc, "acc_wilson_lo": lo, "acc_wilson_hi": hi,
                    "auc_pooled": auc, "auc_boot_lo": alo, "auc_boot_hi": ahi,
                    "acc_mean_seeds": float(np.mean(seed_acc)), "acc_sd_seeds": float(np.std(seed_acc, ddof=1)),
                    "auc_mean_seeds": float(np.mean(seed_auc)), "auc_sd_seeds": float(np.std(seed_auc, ddof=1)),
                    "baseline_majority_acc": baseline,
                    "acc_per_seed": seed_acc, "auc_per_seed": seed_auc,
                }
                print(f"{key}: acc={acc:.4f} [{lo:.4f},{hi:.4f}] auc={auc:.4f} [{alo:.4f},{ahi:.4f}] base={baseline:.4f}",
                      flush=True)
                with open(ckpt_json, "w") as _f:
                    json.dump(results, _f)
                if t == "dir24":
                    np.savez(ckpt_npz, **{f"{s}|{m}": v for (s, m), v in dir24_oof.items()})
    # big-move hit rates from dir24 pooled OOF predictions (reused, no refit)
    y24 = frame["dir24"].to_numpy(dtype=int)
    ret = frame["ret24"].to_numpy(dtype=float)
    for sname in sets:
        for mname in ["logreg", "hgb"]:
            pp = dir24_oof[(sname, mname)]
            rr = np.tile(ret, 3)
            pred_up = pp >= 0.5
            n_up = int(pred_up.sum()); n_dn = int((~pred_up).sum())
            hit_up = float(((rr[pred_up] >= 0.03).mean())) if n_up else float("nan")
            hit_dn = float(((rr[~pred_up] <= -0.03).mean())) if n_dn else float("nan")
            hit_pool = float((((rr[pred_up] >= 0.03).sum() + (rr[~pred_up] <= -0.03).sum())
                              / max(n_up + n_dn, 1)))
            bigmove[f"{sname}|{mname}"] = {
                "feature_set": sname, "model": mname,
                "n_pred_up": n_up, "n_pred_down": n_dn,
                "hit_up_ge3pct": hit_up, "hit_down_le_3pct": hit_dn,
                "hit_pooled_weighted": hit_pool,
                "base_up_ge3pct": base_up, "base_down_le_3pct": base_dn,
            }
            print(f"bigmove {sname}|{mname}: up {n_up} hit {hit_up:.4f} | down {n_dn} hit {hit_dn:.4f} | pooled {hit_pool:.4f} (base {base_up:.4f}/{base_dn:.4f})",
                  flush=True)

    # best cell by dir24 AUC
    dir24_cells = {k: v for k, v in results.items() if v["target"] == "dir24"}
    best_key = max(dir24_cells, key=lambda k: dir24_cells[k]["auc_pooled"])
    best = dir24_cells[best_key]
    print(f"BEST dir24 cell: {best_key} auc={best['auc_pooled']:.4f}", flush=True)

    # overfit gap for best cell (in-sample on full data)
    bcols = sets[best["feature_set"]]
    Xb = frame[bcols].to_numpy(dtype=np.float64)
    yb = frame["dir24"].to_numpy(dtype=int)
    mb = make_model(best["model"])
    mb.fit(Xb, yb)
    p_in = mb.predict_proba(Xb)[:, 1]
    overfit = {
        "best_cell": best_key,
        "in_sample_acc": float(accuracy_score(yb, (p_in >= 0.5).astype(int))),
        "in_sample_auc": float(roc_auc_score(yb, p_in)),
        "oof_acc_pooled": best["acc_pooled"],
        "oof_auc_pooled": best["auc_pooled"],
        "acc_gap": float(accuracy_score(yb, (p_in >= 0.5).astype(int)) - best["acc_pooled"]),
        "auc_gap": float(roc_auc_score(yb, p_in) - best["auc_pooled"]),
    }
    print("overfit gap:", overfit, flush=True)

    # permutation importance: train first 70% chrono, score last 30%
    n70 = int(0.7 * n)
    Xtr, Xte = Xb[:n70], Xb[n70:]
    ytr, yte = yb[:n70], yb[n70:]
    mi = make_model(best["model"])
    mi.fit(Xtr, ytr)
    pi = permutation_importance(mi, Xte, yte, n_repeats=5, random_state=0,
                                scoring="roc_auc", n_jobs=1)
    order = np.argsort(-pi.importances_mean)
    importances = [{"feature": bcols[i], "importance_mean": float(pi.importances_mean[i]),
                    "importance_sd": float(pi.importances_std[i])} for i in order]
    print("top importances:", importances[:10], flush=True)

    out = {
        "coin": "BNBUSDT",
        "data_verification": info,
        "grid": {"first": str(grid[0]), "last": str(grid[-1]), "n_grid": int(len(grid))},
        "effective_n": n,
        "row_range": [str(frame.index[0]), str(frame.index[-1])],
        "class_balances": balances,
        "base_rates": {"P_ret24_ge_3pct": base_up, "P_ret24_le_-3pct": base_dn},
        "results": results,
        "big_move_hit_rates": bigmove,
        "best_dir24_cell": best_key,
        "overfit_gap_best_cell": overfit,
        "permutation_importance_best_cell": {
            "method": "model trained on first 70% chronological, scored on last 30%, "
                      "permutation_importance scoring=roc_auc, n_repeats=5, random_state=0",
            "model": best["model"], "feature_set": best["feature_set"],
            "importances": importances,
        },
    }
    with open(os.path.join(OUT, "results_bnb.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("saved results_bnb.json", flush=True)
    return out


if __name__ == "__main__":
    main()
