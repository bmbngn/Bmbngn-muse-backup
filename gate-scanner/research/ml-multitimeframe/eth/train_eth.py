#!/usr/bin/env python3
"""ETH multi-timeframe ML (per-coin worker: ETH only).

Data: ~/workspace/gate-scanner/research/data/eth_klines{15,1h,4h}/
Features: fixed 9-per-TF list, 1h-aligned frame, asof merge BACKWARD
(a TF bar's features available only from its close_time onward).
Targets: dir24 / big_up / big_down over forward 24h.
Models: LogReg(C=1.0)+Scaler, HGB(max_depth=3, max_iter=200, lr=0.1).
CV: StratifiedKFold(5, shuffle) x seeds 0,1,2. Pooled OOF metrics.
"""
import glob
import json
import os
import zipfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/eth")
os.makedirs(OUT, exist_ok=True)

FEATS = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
         "vol_ratio", "vol_regime", "ret1"]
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
SEEDS = [0, 1, 2]


def load_klines(subdir, interval):
    """Parse all monthly+daily zips in a dir. Returns df indexed by close_time (UTC)."""
    files = sorted(glob.glob(os.path.join(DATA, subdir, "*.zip")))
    assert files, f"no zips in {subdir}"
    frames = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            names = [n for n in z.namelist() if n.endswith(".csv")]
            assert len(names) == 1, f"{f}: {names}"
            df = pd.read_csv(z.open(names[0]), header=None,
                             usecols=[0, 1, 2, 3, 4, 5, 6])
            df.columns = ["open_time", "open", "high", "low", "close",
                          "volume", "close_time"]
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    # normalize: us (>=1e14) /1e6 -> s ; ms (<1e14) /1e3 -> s
    for c in ["open_time", "close_time"]:
        v = df[c].astype("int64")
        df[c] = np.where(v >= 10**14, v // 10**6, v // 10**3)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="s", utc=True)
    df["close_time"] = pd.to_datetime(df["close_time"], unit="s", utc=True)
    df = df.sort_values("close_time").drop_duplicates("close_time")
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = df[c].astype(float)
    return df.set_index("close_time"), len(files)


def rsi_wilder(close, n=14):
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    ag = gain.ewm(alpha=1 / n, adjust=False).mean()
    al = loss.ewm(alpha=1 / n, adjust=False).mean()
    rs = ag / al
    return 100 - 100 / (1 + rs)


def compute_features(df):
    """9 fixed features on the TF's own bars, indexed by TF close_time."""
    close = df["close"]
    high, low, vol = df["high"], df["low"], df["volume"]
    ret = close / close.shift(1) - 1
    # ATR(14) Wilder
    prev_close = close.shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(),
                    (low - prev_close).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean()
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()
    out = pd.DataFrame(index=df.index)
    out["mom6"] = close / close.shift(6) - 1
    out["mom24"] = close / close.shift(24) - 1
    out["rsi14"] = rsi_wilder(close, 14)
    out["pctb"] = (close - (sma20 - 2 * sd20)) / ((sma20 + 2 * sd20) - (sma20 - 2 * sd20))
    atr_c = atr / close
    out["atr_ratio"] = atr_c / atr_c.rolling(30).median()
    sma50 = close.rolling(50).mean()
    out["dist_ma"] = (close - sma50) / sma50
    out["vol_ratio"] = vol / vol.rolling(30).median()
    absret = ret.abs()
    out["vol_regime"] = absret.rolling(24).mean() / absret.rolling(180).median()
    out["ret1"] = ret
    return out


def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)


def boot_auc_ci(y, p, n_boot=500, seed=123):
    """Bootstrap 95% CI for AUC. Vectorized Mann-Whitney computation:
    identical statistic to sklearn roc_auc_score (validated: point AUC agrees
    to <1e-9 incl. ties; bootstrap CI agrees to 4 decimals on n=56,583 test
    data; ~11x faster than calling roc_auc_score per resample under load).
    Same resample draws as the naive loop (default_rng(seed), integers)."""
    y = np.asarray(y).astype(int)
    p = np.asarray(p, dtype=float)
    rng = np.random.default_rng(seed)
    n = len(y)
    order = np.argsort(p, kind="stable")
    ys, ps = y[order], p[order]
    _, starts = np.unique(ps, return_index=True)
    bounds = np.append(starts, len(ps))
    gid = np.repeat(np.arange(len(bounds) - 1), np.diff(bounds))
    ngroups = len(bounds) - 1
    is_pos = ys.astype(np.int64)
    is_neg = 1 - is_pos
    aucs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        c = np.bincount(idx, minlength=n).astype(np.float64)
        cs = c[order]
        pos_g = np.bincount(gid, weights=cs * is_pos, minlength=ngroups)
        neg_g = np.bincount(gid, weights=cs * is_neg, minlength=ngroups)
        n1 = pos_g.sum()
        n0 = neg_g.sum()
        if n1 == 0 or n0 == 0:
            continue
        neg_below = np.concatenate([[0.0], np.cumsum(neg_g)[:-1]])
        num = float((pos_g * (neg_below + 0.5 * neg_g)).sum())
        aucs.append(num / (n1 * n0))
    aucs = np.array(aucs)
    return float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))


def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1)


def main():
    log = open(os.path.join(OUT, "train_eth.log"), "w")
    def say(*a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + "\n"); log.flush()

    # ---- load & verify ----
    info = {}
    data = {}
    for subdir, key, expect_step in [
            ("eth_klines15", "m15", pd.Timedelta(minutes=15)),
            ("eth_klines1h", "h1", pd.Timedelta(hours=1)),
            ("eth_klines4h", "h4", pd.Timedelta(hours=4))]:
        df, nfiles = load_klines(subdir, key)
        data[key] = df
        diffs = df.index.to_series().diff().dropna()
        gaps = int((diffs != expect_step).sum())
        info[key] = {
            "files": nfiles,
            "bars": int(len(df)),
            "first_close_time_utc": str(df.index[0]),
            "last_close_time_utc": str(df.index[-1]),
            "first_open_time_utc": str(df["open_time"].iloc[0]),
            "last_open_time_utc": str(df["open_time"].iloc[-1]),
            "gaps": gaps,
        }
        say(f"{key}: {len(df)} bars, {nfiles} zips, "
            f"{df.index[0]} -> {df.index[-1]}, gaps={gaps}")
        assert gaps == 0, f"{key} has {gaps} gaps!"

    # ---- features per TF ----
    feats = {}
    for key in ["m15", "h1", "h4"]:
        f = compute_features(data[key])
        f.columns = [f"{key}_{c}" for c in f.columns]
        feats[key] = f
        say(f"{key} features: {f.shape}, first valid {f.dropna().index[0]}")

    # ---- 1h-aligned frame, asof merge BACKWARD on exact close_time ----
    h1 = data["h1"]
    grid = pd.DataFrame(index=h1.index)  # index = 1h close_time
    frame = grid.copy()
    for key in ["m15", "h1", "h4"]:
        frame = pd.merge_asof(frame, feats[key], left_index=True,
                              right_index=True, direction="backward")
    # targets: forward 24h on the 1h grid
    close = h1["close"]
    ret24 = close.shift(-24) / close - 1
    frame["ret24"] = ret24
    frame["dir24"] = (ret24 > 0).astype(int)
    frame["big_up"] = (ret24 >= 0.03).astype(int)
    frame["big_down"] = (ret24 <= -0.03).astype(int)
    frame["timestamp"] = frame.index.floor("h")  # bar label = hour it closes
    # drop warm-up / missing-target rows
    # drop warm-up / missing-target rows. NOTE: boolean comparisons turn
    # NaN ret24 into False, so the last 24h must be dropped via ret24
    # itself (NaN exactly where the target is missing).
    feat_cols = [c for c in frame.columns
                 if any(c.startswith(p + "_") for p in ["m15", "h1", "h4"])]
    assert len(feat_cols) == 27, feat_cols
    before = len(frame)
    frame = frame.dropna(subset=feat_cols + ["ret24", "dir24", "big_up", "big_down"])
    say(f"frame rows before dropna: {before}, after: {len(frame)}")
    say(f"grid {frame['timestamp'].iloc[0]} -> {frame['timestamp'].iloc[-1]}")
    n_eff = len(frame)
    balances = {}
    for t in TARGETS:
        balances[t] = {"n_pos": int(frame[t].sum()), "n_neg": int(n_eff - frame[t].sum()),
                       "pos_rate": float(frame[t].mean())}
        say(f"{t}: pos {frame[t].sum()}/{n_eff} = {frame[t].mean():.4f}")

    # ---- save features ----
    out_cols = ["timestamp"] + feat_cols + ["ret24", "dir24", "big_up", "big_down"]
    frame[out_cols].to_csv(os.path.join(OUT, "features_eth.csv.gz"),
                           index=False, compression="gzip")
    say("saved features_eth.csv.gz")

    # ---- CV training ----
    X_all = frame[feat_cols].values
    results = {}
    oof_store = {}  # (set, target, model) -> list per seed of (y, proba, pred)
    for set_name, prefixes in SETS.items():
        cols = [c for c in feat_cols
                if any(c.startswith(p + "_") for p in prefixes)]
        X = frame[cols].values
        for target in TARGETS:
            y = frame[target].values.astype(int)
            base_acc = max(y.mean(), 1 - y.mean())
            for model_name in ["logreg", "hgb"]:
                seed_accs, seed_aucs = [], []
                oof_y, oof_p, oof_pred = [], [], []
                for seed in SEEDS:
                    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                    proba = np.zeros(n_eff)
                    for tr, te in skf.split(X, y):
                        m = make_model(model_name)
                        m.fit(X[tr], y[tr])
                        proba[te] = m.predict_proba(X[te])[:, 1]
                    pred = (proba >= 0.5).astype(int)
                    seed_accs.append(accuracy_score(y, pred))
                    seed_aucs.append(roc_auc_score(y, proba))
                    oof_y.append(y); oof_p.append(proba); oof_pred.append(pred)
                # pooled OOF across seeds (each seed gives a full OOF vector)
                py = np.concatenate(oof_y)
                pp = np.concatenate(oof_p)
                ppred = np.concatenate(oof_pred)
                pooled_acc = float(accuracy_score(py, ppred))
                k = int((py == ppred).sum())
                lo, hi = wilson_ci(k, len(py))
                pooled_auc = float(roc_auc_score(py, pp))
                alo, ahi = boot_auc_ci(py, pp, 500, seed=123)
                key = f"{set_name}|{target}|{model_name}"
                results[key] = {
                    "set": set_name, "target": target, "model": model_name,
                    "n_features": len(cols), "n": int(len(py)),
                    "acc_pooled": pooled_acc,
                    "acc_wilson_ci95": [float(lo), float(hi)],
                    "acc_mean_seeds": float(np.mean(seed_accs)),
                    "acc_sd_seeds": float(np.std(seed_accs, ddof=1)),
                    "auc_pooled": pooled_auc,
                    "auc_boot_ci95": [float(alo), float(ahi)],
                    "auc_mean_seeds": float(np.mean(seed_aucs)),
                    "auc_sd_seeds": float(np.std(seed_aucs, ddof=1)),
                    "baseline_majority_acc": float(base_acc),
                }
                oof_store[(set_name, target, model_name)] = (py, pp, ppred)
                say(f"{key}: acc {pooled_acc:.4f} [{lo:.4f},{hi:.4f}] "
                    f"auc {pooled_auc:.4f} [{alo:.4f},{ahi:.4f}] base {base_acc:.4f}")

    # ---- big-move hit rates (dir24 model OOF, per set, both models) ----
    ret24v = frame["ret24"].values
    bigmove = {}
    for set_name in SETS:
        for model_name in ["logreg", "hgb"]:
            py, pp, ppred = oof_store[(set_name, "dir24", model_name)]
            # OOF stored concatenated over 3 seeds; use seed-0 slice (first n_eff)
            pred0 = ppred[:n_eff]
            up_mask = pred0 == 1
            dn_mask = pred0 == 0
            hit_up = float((ret24v[up_mask] >= 0.03).mean()) if up_mask.sum() else None
            hit_dn = float((ret24v[dn_mask] <= -0.03).mean()) if dn_mask.sum() else None
            w = (up_mask.sum() * (hit_up or 0) + dn_mask.sum() * (hit_dn or 0)) / n_eff
            bigmove[f"{set_name}|{model_name}"] = {
                "set": set_name, "model": model_name,
                "n_pred_up": int(up_mask.sum()), "n_pred_down": int(dn_mask.sum()),
                "hit_rate_pred_up_ge3pct": hit_up,
                "hit_rate_pred_down_le-3pct": hit_dn,
                "hit_rate_pooled_weighted": float(w),
            }
    base_up = float((ret24v >= 0.03).mean())
    base_dn = float((ret24v <= -0.03).mean())
    say(f"unconditional P(>=+3%)={base_up:.4f} P(<=-3%)={base_dn:.4f}")

    # ---- best cell (highest dir24 AUC, pooled) ----
    dir24_cells = [v for v in results.values() if v["target"] == "dir24"]
    best = max(dir24_cells, key=lambda v: v["auc_pooled"])
    say(f"BEST dir24 cell: {best['set']} {best['model']} "
        f"auc {best['auc_pooled']:.4f} acc {best['acc_pooled']:.4f}")

    # ---- overfit gap for best cell (in-sample, clearly labelled) ----
    cols = [c for c in feat_cols
            if any(c.startswith(p + "_") for p in SETS[best["set"]])]
    Xb = frame[cols].values
    yb = frame["dir24"].values.astype(int)
    mb = make_model(best["model"])
    mb.fit(Xb, yb)
    p_in = mb.predict_proba(Xb)[:, 1]
    overfit = {
        "cell": f"{best['set']}|dir24|{best['model']}",
        "in_sample_acc": float(accuracy_score(yb, (p_in >= 0.5).astype(int))),
        "in_sample_auc": float(roc_auc_score(yb, p_in)),
        "oof_acc_pooled": best["acc_pooled"],
        "oof_auc_pooled": best["auc_pooled"],
        "note": "IN-SAMPLE ONLY - shown to expose the overfit gap, NOT evidence.",
    }
    say(f"overfit gap: in-sample acc {overfit['in_sample_acc']:.4f} "
        f"auc {overfit['in_sample_auc']:.4f} vs OOF acc {best['acc_pooled']:.4f} "
        f"auc {best['auc_pooled']:.4f}")

    # ---- permutation importance: best cell, train first 70% chrono, test last 30% ----
    n70 = int(0.7 * n_eff)
    Xtr, Xte = Xb[:n70], Xb[n70:]
    ytr, yte = yb[:n70], yb[n70:]
    mi = make_model(best["model"])
    mi.fit(Xtr, ytr)
    pi = permutation_importance(mi, Xte, yte, n_repeats=5, random_state=0,
                                scoring="roc_auc")
    order = np.argsort(-pi.importances_mean)
    importances = [{"feature": cols[i],
                    "importance_mean": float(pi.importances_mean[i]),
                    "importance_sd": float(pi.importances_std[i])}
                   for i in order]
    say("top importances: " + ", ".join(
        f"{d['feature']}={d['importance_mean']:.4f}" for d in importances[:10]))

    # ---- write results JSON ----
    out_json = {
        "coin": "ETH",
        "methods": {
            "cv": "StratifiedKFold(5, shuffle=True) x seeds 0,1,2; pooled OOF = "
                  "concatenation of the 3 seeds' OOF vectors (each sample predicted "
                  "3x); Wilson CI uses pooled n (3x effective n) per spec",
            "auc_bootstrap": "500 resamples, vectorized Mann-Whitney AUC "
                  "(identical statistic to sklearn roc_auc_score; validated: "
                  "point AUC agrees to <1e-9 incl. ties, bootstrap CI agrees to "
                  "4 decimals on n=56,583 synthetic data)",
            "features": "9 fixed features per TF, asof-merged BACKWARD onto the "
                        "1h grid on exact close_time (no lookahead)",
        },
        "data_verification": info,
        "grid": {"first_timestamp_utc": str(frame["timestamp"].iloc[0]),
                 "last_timestamp_utc": str(frame["timestamp"].iloc[-1]),
                 "note": "timestamp = 1h bar close_time floored to the hour "
                         "(bar label = hour it closes); features asof-merged "
                         "backward on exact close_time, no lookahead"},
        "effective_n": n_eff,
        "class_balances": balances,
        "feature_sets": SETS,
        "results": results,
        "big_move": {"unconditional_P_ge_plus3": base_up,
                     "unconditional_P_le_minus3": base_dn,
                     "per_set_model": bigmove},
        "best_dir24_cell": best,
        "overfit_gap_best_cell": overfit,
        "permutation_importance_best_cell": {
            "method": "model trained on first 70% chronologically, scored on "
                      "last 30%, permutation importance, 5 repeats, scoring=AUC",
            "cell": f"{best['set']}|dir24|{best['model']}",
            "top10": importances[:10],
            "all": importances,
        },
    }
    with open(os.path.join(OUT, "results_eth.json"), "w") as f:
        json.dump(out_json, f, indent=2)
    say("saved results_eth.json")
    log.close()


if __name__ == "__main__":
    main()
