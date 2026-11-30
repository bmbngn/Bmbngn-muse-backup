"""LINK (LINKUSDT) multi-timeframe ML — per-coin worker (LINK only).

Parses Binance Vision kline zips, builds the FIXED 27-feature 1h-aligned
frame (9 features x {15m, 1h, 4h}, asof-merge backward, no lookahead),
targets dir24 / big_up / big_down (forward 24h), and evaluates
LogisticRegression + HistGradientBoosting across 7 feature sets with
3x repeated StratifiedKFold(5). Single-threaded.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
import math
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path.home() / "workspace/gate-scanner/research/data"
OUT = Path.home() / "workspace/gate-scanner/research/ml-multitimeframe/link"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(0)

TF_DIRS = {"m15": BASE / "link_klines15", "h1": BASE / "link_klines1h", "h4": BASE / "link_klines4h"}
EXPECTED = {"m15": 78336, "h1": 19584, "h4": 4896}
GRID_START = pd.Timestamp("2024-09-01 00:00", tz="UTC")
GRID_END = pd.Timestamp("2026-11-25 23:00", tz="UTC")


def norm_ts(s: pd.Series) -> pd.Series:
    """Binance open/close_time: us if >=1e14 else ms -> UTC datetime (ns)."""
    v = s.astype("int64")
    us = v >= 10**14
    parts = []
    if bool(us.any()):
        parts.append(pd.to_datetime(v[us], unit="us", utc=True))
    if bool((~us).any()):
        parts.append(pd.to_datetime(v[~us], unit="ms", utc=True))
    out = pd.concat(parts).sort_index()
    return out.astype("datetime64[ns, UTC]")


def load_tf(name: str) -> pd.DataFrame:
    d = TF_DIRS[name]
    zips = sorted(d.glob("*.zip"))
    frames = []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            inner = [n for n in zf.namelist() if n.endswith(".csv")]
            assert len(inner) == 1, (z, inner)
            with zf.open(inner[0]) as f:
                df = pd.read_csv(
                    f, header=None,
                    usecols=[0, 1, 2, 3, 4, 5, 6],
                    names=["open_time", "open", "high", "low", "close", "volume", "close_time"],
                )
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["open_time"] = norm_ts(df["open_time"])
    df["close_time"] = norm_ts(df["close_time"])
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = df[c].astype("float64")
    df = df.drop_duplicates(subset="open_time").sort_values("open_time").reset_index(drop=True)
    return df


def wilder_rsi(close: pd.Series, n: int = 14) -> pd.Series:
    d = close.diff()
    up = d.clip(lower=0)
    dn = (-d).clip(lower=0)
    ru = up.ewm(alpha=1 / n, adjust=False).mean()
    rd = dn.ewm(alpha=1 / n, adjust=False).mean()
    rs = ru / rd
    return 100 - 100 / (1 + rs)


def atr_wilder(df: pd.DataFrame, n: int = 14) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = pd.concat(
        [df["high"] - df["low"], (df["high"] - prev_close).abs(), (df["low"] - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def build_features(df: pd.DataFrame, prefix: str) -> pd.DataFrame:
    close = df["close"]
    ret = close / close.shift(1) - 1
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()
    bb_up = sma20 + 2 * sd20
    bb_lo = sma20 - 2 * sd20
    atr = atr_wilder(df, 14)
    atr_c = atr / close
    feats = pd.DataFrame(index=df.index)
    feats[f"{prefix}_mom6"] = close / close.shift(6) - 1
    feats[f"{prefix}_mom24"] = close / close.shift(24) - 1
    feats[f"{prefix}_rsi14"] = wilder_rsi(close, 14)
    feats[f"{prefix}_pctb"] = (close - bb_lo) / (bb_up - bb_lo)
    feats[f"{prefix}_atr_ratio"] = atr_c / atr_c.rolling(30).median()
    sma50 = close.rolling(50).mean()
    feats[f"{prefix}_dist_ma"] = (close - sma50) / sma50
    feats[f"{prefix}_vol_ratio"] = df["volume"] / df["volume"].rolling(30).median()
    feats[f"{prefix}_vol_regime"] = ret.abs().rolling(24).mean() / ret.abs().rolling(180).median()
    feats[f"{prefix}_ret1"] = ret
    feats["close_time"] = df["close_time"].reset_index(drop=True)
    feats["close"] = close.values
    return feats


def wilson(k: int, n: int, z: float = 1.96):
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / den, (c + m) / den


def boot_auc_ci(y, p, n_boot=500, seed=0):
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    p = np.asarray(p)
    aucs = []
    n = len(y)
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if y[idx].sum() in (0, n):
            continue
        aucs.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    return float(lo), float(hi), len(aucs)


def make_model(kind: str):
    if kind == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)


def eval_cell(X, y, kind: str):
    """3 repeats x StratifiedKFold(5). Returns pooled OOF preds + per-seed stats."""
    oof = np.zeros(len(y))
    seed_stats = []
    for seed in (0, 1, 2):
        skf = StratifiedKFold(5, shuffle=True, random_state=seed)
        preds = np.zeros(len(y))
        for tr, te in skf.split(X, y):
            m = make_model(kind)
            m.fit(X[tr], y[tr])
            preds[te] = m.predict_proba(X[te])[:, 1]
        oof += preds / 3.0
        pred_lab = (preds >= 0.5).astype(int)
        seed_stats.append(
            {
                "acc": float(accuracy_score(y, pred_lab)),
                "auc": float(roc_auc_score(y, preds)),
            }
        )
    oof_lab = (oof >= 0.5).astype(int)
    acc = float(accuracy_score(y, oof_lab))
    k = int((oof_lab == y).sum())
    lo, hi = wilson(k, len(y))
    auc = float(roc_auc_score(y, oof))
    alo, ahi, nb = boot_auc_ci(y, oof, 500, seed=0)
    accs = [s["acc"] for s in seed_stats]
    aucs = [s["auc"] for s in seed_stats]
    return {
        "oof_pred": oof,
        "acc": acc,
        "acc_ci": [lo, hi],
        "auc": auc,
        "auc_ci": [alo, ahi],
        "acc_mean_sd": [float(np.mean(accs)), float(np.std(accs, ddof=1))],
        "auc_mean_sd": [float(np.mean(aucs)), float(np.std(aucs, ddof=1))],
        "seed_stats": seed_stats,
        "n_boot_ok": nb,
    }


def main():
    # ---- load + verify ----
    verify = {}
    raw = {}
    for name in ("m15", "h1", "h4"):
        df = load_tf(name)
        raw[name] = df
        gaps = df["open_time"].diff().dropna()
        step = {"m15": pd.Timedelta("15min"), "h1": pd.Timedelta("1h"), "h4": pd.Timedelta("4h")}[name]
        verify[name] = {
            "files": len(list(TF_DIRS[name].glob("*.zip"))),
            "bars": int(len(df)),
            "expected": EXPECTED[name],
            "match": int(len(df)) == EXPECTED[name],
            "first_open": str(df["open_time"].iloc[0]),
            "last_open": str(df["open_time"].iloc[-1]),
            "first_close": str(df["close_time"].iloc[0]),
            "last_close": str(df["close_time"].iloc[-1]),
            "n_gaps": int((gaps != step).sum()),
            "dup_open_time": int(df["open_time"].duplicated().sum()),
        }
        print(name, verify[name], flush=True)

    # ---- features per TF ----
    feat_frames = {}
    for name, prefix in (("m15", "m15"), ("h1", "h1"), ("h4", "h4")):
        feat_frames[prefix] = build_features(raw[name], prefix)

    # ---- 1h grid + asof merge ----
    grid = pd.DataFrame({"t": pd.date_range(GRID_START, GRID_END, freq="1h", tz="UTC").astype("datetime64[ns, UTC]")})
    frame = grid.copy()
    h1_close = feat_frames["h1"][["close_time", "close"]].rename(columns={"close": "h1_close"})
    for prefix in ("m15", "h1", "h4"):
        f = feat_frames[prefix].sort_values("close_time")
        cols = [c for c in f.columns if c.startswith(prefix + "_")]
        m = pd.merge_asof(
            frame[["t"]], f[["close_time"] + cols],
            left_on="t", right_on="close_time", direction="backward",
        )
        for c in cols:
            frame[c] = m[c].values
    # 1h close aligned to grid (latest 1h bar closed by t)
    m = pd.merge_asof(
        frame[["t"]], h1_close.sort_values("close_time"),
        left_on="t", right_on="close_time", direction="backward",
    )
    frame["close"] = m["h1_close"].values

    # ---- targets (forward 24h on the 1h grid) ----
    close = frame["close"]
    fwd = close.shift(-24)
    ret24 = fwd / close - 1
    frame["ret24"] = ret24
    frame["dir24"] = (fwd > close).astype("float64")
    frame["big_up"] = (ret24 >= 0.03).astype("float64")
    frame["big_down"] = (ret24 <= -0.03).astype("float64")

    feat_cols = [f"{p}_{s}" for p in ("m15", "h1", "h4")
                 for s in ("mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
                           "vol_ratio", "vol_regime", "ret1")]
    before = len(frame)
    frame = frame.dropna(subset=feat_cols + ["dir24", "big_up", "big_down"]).reset_index(drop=True)
    frame["dir24"] = frame["dir24"].astype(int)
    frame["big_up"] = frame["big_up"].astype(int)
    frame["big_down"] = frame["big_down"].astype(int)
    n_eff = len(frame)
    print(f"grid rows {before} -> effective n {n_eff} "
          f"(dropped {before - n_eff} warm-up/target-tail)", flush=True)
    print("first t:", frame["t"].iloc[0], "last t:", frame["t"].iloc[-1], flush=True)

    balances = {}
    for tgt in ("dir24", "big_up", "big_down"):
        balances[tgt] = {
            "n_pos": int(frame[tgt].sum()),
            "n_neg": int(n_eff - frame[tgt].sum()),
            "pos_rate": float(frame[tgt].mean()),
            "majority_baseline_acc": float(max(frame[tgt].mean(), 1 - frame[tgt].mean())),
        }
    print("balances:", balances, flush=True)

    # ---- save features ----
    out_feat = frame[["t"] + feat_cols + ["dir24", "big_up", "big_down", "ret24", "close"]].copy()
    out_feat = out_feat.rename(columns={"t": "timestamp_utc"})
    out_feat.to_csv(OUT / "features_link.csv.gz", index=False, compression="gzip")
    print("saved features", out_feat.shape, flush=True)

    # ---- feature sets ----
    sets = {
        "m15_only": [c for c in feat_cols if c.startswith("m15_")],
        "h1_only": [c for c in feat_cols if c.startswith("h1_")],
        "h4_only": [c for c in feat_cols if c.startswith("h4_")],
        "m15_h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
        "m15_h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
        "h1_h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
        "all": feat_cols,
    }
    X_all = frame[feat_cols].to_numpy(dtype=np.float64)

    results = {"table": [], "big_move": {}, "verify": verify, "effective_n": n_eff,
               "class_balances": balances,
               "grid": {"start": str(GRID_START), "end": str(GRID_END),
                        "grid_rows": before, "first_t_kept": str(frame["t"].iloc[0]),
                        "last_t_kept": str(frame["t"].iloc[-1])}}
    oof_store = {}  # (set, target, model) -> oof preds, for big-move rates

    for set_name, cols in sets.items():
        Xi = frame[cols].to_numpy(dtype=np.float64)
        for tgt in ("dir24", "big_up", "big_down"):
            y = frame[tgt].to_numpy(dtype=int)
            base = float(max(y.mean(), 1 - y.mean()))
            for kind in ("logreg", "hgb"):
                print(f"--- {set_name} {tgt} {kind}", flush=True)
                r = eval_cell(Xi, y, kind)
                oof_store[(set_name, tgt, kind)] = r["oof_pred"]
                results["table"].append({
                    "feature_set": set_name, "n_features": len(cols), "target": tgt,
                    "model": kind, "n": n_eff,
                    "acc": r["acc"], "acc_ci95": r["acc_ci"],
                    "auc": r["auc"], "auc_ci95": r["auc_ci"],
                    "acc_mean_sd_3seeds": r["acc_mean_sd"],
                    "auc_mean_sd_3seeds": r["auc_mean_sd"],
                    "majority_baseline_acc": base,
                    "seed_stats": r["seed_stats"],
                })

    # ---- extra metric: big-move hit rate from dir24 OOF preds ----
    ret24v = frame["ret24"].to_numpy(dtype=np.float64)
    base_up = float((ret24v >= 0.03).mean())
    base_dn = float((ret24v <= -0.03).mean())
    for set_name in sets:
        for kind in ("logreg", "hgb"):
            oof = oof_store[(set_name, "dir24", kind)]
            up_mask = oof >= 0.5
            dn_mask = ~up_mask
            hit_up = float((ret24v[up_mask] >= 0.03).mean()) if up_mask.sum() else None
            hit_dn = float((ret24v[dn_mask] <= -0.03).mean()) if dn_mask.sum() else None
            pooled = float(
                ((ret24v[up_mask] >= 0.03).sum() + (ret24v[dn_mask] <= -0.03).sum()) / n_eff
            )
            results["big_move"][f"{set_name}__{kind}"] = {
                "n_pred_up": int(up_mask.sum()), "n_pred_down": int(dn_mask.sum()),
                "hit_up_ge3pct": hit_up, "hit_down_le-3pct": hit_dn,
                "pooled_weighted_hit": pooled,
                "base_up_ge3pct": base_up, "base_down_le-3pct": base_dn,
            }

    # ---- best cell (highest dir24 AUC) + permutation importance ----
    dir24_rows = [r for r in results["table"] if r["target"] == "dir24"]
    best = max(dir24_rows, key=lambda r: r["auc"])
    results["best_cell_dir24_auc"] = {k: v for k, v in best.items() if k != "seed_stats"}
    print("BEST dir24 cell:", best["feature_set"], best["model"], "AUC", best["auc"], flush=True)

    cols = sets[best["feature_set"]]
    Xb = frame[cols].to_numpy(dtype=np.float64)
    yb = frame["dir24"].to_numpy(dtype=int)
    split = int(0.7 * n_eff)
    model = make_model(best["model"])
    model.fit(Xb[:split], yb[:split])
    ins_acc = float(accuracy_score(yb, model.predict(Xb)))
    ins_auc = float(roc_auc_score(yb, model.predict_proba(Xb)[:, 1]))
    # in-sample here = fit on first 70%, scored on that same 70% (train fit)
    tr_acc = float(accuracy_score(yb[:split], model.predict(Xb[:split])))
    tr_auc = float(roc_auc_score(yb[:split], model.predict_proba(Xb[:split])[:, 1]))
    te_acc = float(accuracy_score(yb[split:], model.predict(Xb[split:])))
    te_auc = float(roc_auc_score(yb[split:], model.predict_proba(Xb[split:])[:, 1]))
    pi = permutation_importance(model, Xb[split:], yb[split:], n_repeats=5,
                                random_state=0, scoring="roc_auc", n_jobs=1)
    order = np.argsort(-pi.importances_mean)
    importances = [
        {"feature": cols[i], "mean_auc_drop": float(pi.importances_mean[i]),
         "sd": float(pi.importances_std[i])} for i in order
    ]
    results["overfit_gap_best_cell"] = {
        "feature_set": best["feature_set"], "model": best["model"],
        "train_first70_in_sample_acc": tr_acc, "train_first70_in_sample_auc": tr_auc,
        "chrono_last30_test_acc": te_acc, "chrono_last30_test_auc": te_auc,
        "oof_acc": best["acc"], "oof_auc": best["auc"],
        "note": "In-sample = model trained on first 70% chronological, scored on that same 70%. "
                "Never used as evidence; shown only to size the overfit gap vs OOF / chrono test.",
    }
    results["permutation_importance_best_cell"] = {
        "feature_set": best["feature_set"], "model": best["model"],
        "method": "permutation_importance, model trained on first 70% chronological, "
                  "scored on last 30% chronological, scoring=roc_auc, n_repeats=5, random_state=0",
        "top10": importances[:10],
        "all": importances,
    }

    with open(OUT / "results_link.json", "w") as f:
        json.dump(results, f, indent=2)
    print("saved results_link.json", flush=True)
    print(json.dumps({k: v for k, v in results.items() if k in ("effective_n", "class_balances", "best_cell_dir24_auc", "overfit_gap_best_cell")}, indent=2, default=str))


if __name__ == "__main__":
    main()
