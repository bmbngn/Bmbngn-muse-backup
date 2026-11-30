#!/usr/bin/env python3
"""Worker A2 — part 2: build the best-per-cell table, tail tests, ETHFI deep dive,
heterogeneity. Reads workerA2_table_checkpoint.json + workerA2_scores_1d3d.npz.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from scipy.stats import rankdata

def auc_fast(y, s):
    y = np.asarray(y); s = np.asarray(s, dtype=np.float64)
    n1 = int(y.sum()); n0 = len(y) - n1
    if n1 == 0 or n0 == 0: return None
    r = rankdata(s)
    return float((r[y == 1].sum() - n1*(n1+1)/2) / (n1*n0))
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

import importlib.util
_spec = importlib.util.spec_from_file_location("wA2", os.path.join(os.path.dirname(__file__), "workerA2_tail_hetero.py"))
wA2 = importlib.util.module_from_spec(_spec)
import sys; sys.modules["wA2"] = wA2
_spec.loader.exec_module(wA2)  # only defines functions; main() guarded

OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
CKPT = os.path.join(OUT, "workerA2_table_checkpoint.json")
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
HORIZONS = ["next1", "next4"]

def load_ckpt():
    with open(CKPT) as f: return json.load(f)

# ---------------- Q1: best-per-cell table ----------------
def build_table(ckpt, key):
    rows, above60_raw, above60_excess, above60_both, above60_both_excess = [], [], [], [], []
    for tf in TFS:
        for coin, entry in ckpt[key].get(tf, {}).get("per_coin", {}).items():
            if not isinstance(entry, dict) or "error" in entry: continue
            for hz in HORIZONS:
                d60 = entry.get(hz, {}).get("split60", {})
                d70 = entry.get(hz, {}).get("split70", {})
                if not isinstance(d60, dict) or d60.get("insufficient"): continue
                cands = [(v["accuracy"], k, v) for k, v in d60.items()
                         if isinstance(v, dict) and v.get("accuracy") is not None and v.get("n", 0) >= 30]
                if not cands: continue
                cands.sort(key=lambda t: -t[0])
                acc, model, v = cands[0]
                v70 = d70.get(model, {}) if isinstance(d70, dict) else {}
                acc70 = v70.get("accuracy") if isinstance(v70, dict) else None
                exc70 = v70.get("excess_over_majority") if isinstance(v70, dict) else None
                row = {"coin": coin, "timeframe": tf, "horizon": hz,
                       "best_model": model, "accuracy_60": acc, "accuracy_70": acc70,
                       "n_60": v["n"], "n_70": v70.get("n") if isinstance(v70, dict) else None,
                       "p_up_60": v["p_up"], "p_up_70": v70.get("p_up") if isinstance(v70, dict) else None,
                       "always_up_acc_60": v["always_up_acc"], "always_down_acc_60": v["always_down_acc"],
                       "majority_baseline_60": v["majority_baseline"],
                       "majority_baseline_70": v70.get("majority_baseline") if isinstance(v70, dict) else None,
                       "excess_over_majority_60": v["excess_over_majority"],
                       "excess_over_majority_70": exc70,
                       "auc_60": v.get("auc"), "auc_70": v70.get("auc") if isinstance(v70, dict) else None,
                       "small_n": bool(v["n"] < 100),
                       "all_models_60": {k: {"accuracy": vv.get("accuracy"), "auc": vv.get("auc"), "n": vv.get("n")}
                                         for k, vv in d60.items() if isinstance(vv, dict) and vv.get("accuracy") is not None},
                       "all_models_70": {k: {"accuracy": vv.get("accuracy"), "auc": vv.get("auc"), "n": vv.get("n")}
                                         for k, vv in d70.items() if isinstance(vv, dict) and isinstance(d70, dict) and vv.get("accuracy") is not None}}
                row["above60_raw"] = bool(acc > 0.60)
                row["above60_excess05"] = bool(acc > 0.60 and v["excess_over_majority"] > 0.005)
                row["above60_both_splits"] = bool(acc > 0.60 and acc70 is not None and acc70 > 0.60)
                row["above60_both_excess05"] = bool(row["above60_both_splits"] and v["excess_over_majority"] > 0.005
                                                    and exc70 is not None and exc70 > 0.005)
                rows.append(row)
                if row["above60_raw"]: above60_raw.append(row)
                if row["above60_excess05"]: above60_excess.append(row)
                if row["above60_both_splits"]: above60_both.append(row)
                if row["above60_both_excess05"]: above60_both_excess.append(row)
    rows.sort(key=lambda r: -r["accuracy_60"])
    return {"rows": rows, "n_cells": len(rows),
            "n_above60_raw": len(above60_raw), "above60_raw": above60_raw,
            "n_above60_excess05": len(above60_excess), "above60_excess05": above60_excess,
            "n_above60_both_splits": len(above60_both), "above60_both_splits": above60_both,
            "n_above60_both_excess05": len(above60_both_excess), "above60_both_excess05": above60_both_excess}

# ---------------- Q2a: tail counts (AUC>=0.60 both splits), 1d/3d ----------------
TAIL_CELLS = [  # (coin, tf, horizon, model) from blank-slate Q4
    ("ETH", "3d", "next1", "LOGREG_PC"), ("ICP", "3d", "next1", "LOGREG_PC"),
    ("ETHFI", "3d", "next1", "LOGREG_PC"), ("CHZ", "3d", "next1", "LOGREG_PC"),
    ("SFP", "3d", "next1", "XGB_PC"), ("RENDER", "3d", "next4", "XGB_PC"),
    ("ONDO", "1d", "next4", "LOGREG_PC"), ("GNO", "1d", "next4", "LOGREG_PC"),
    ("2Z", "1d", "next4", "LOGREG_PC")]
PUMP_RULE = ("PUMP", "1d", "next1", "RULE_MR")

def tail_counts(ckpt, key):
    """Count every (coin,tf,horizon,model) 1d/3d cell with AUC>=0.60 on BOTH splits."""
    hits = []
    total = 0
    for tf in ("1d", "3d"):
        for coin, entry in ckpt[key].get(tf, {}).get("per_coin", {}).items():
            if not isinstance(entry, dict) or "error" in entry: continue
            for hz in HORIZONS:
                d60 = entry.get(hz, {}).get("split60", {})
                d70 = entry.get(hz, {}).get("split70", {})
                if not isinstance(d60, dict): continue
                models = set(d60) & set(d70 if isinstance(d70, dict) else {})
                for m in models:
                    v60, v70 = d60.get(m), d70.get(m)
                    if not (isinstance(v60, dict) and isinstance(v70, dict)): continue
                    a60, a70 = v60.get("auc"), v70.get("auc")
                    if a60 is None or a70 is None: continue
                    total += 1
                    if a60 >= 0.60 and a70 >= 0.60:
                        hits.append({"coin": coin, "timeframe": tf, "horizon": hz, "model": m,
                                     "auc_60": a60, "auc_70": a70,
                                     "acc_60": v60.get("accuracy"), "acc_70": v70.get("accuracy"),
                                     "n_60": v60.get("n"), "n_70": v70.get("n"),
                                     "p_up_60": v60.get("p_up")})
    return {"total_auc_cells": total, "n_both_ge060": len(hits), "hits": sorted(hits, key=lambda h: -(h["auc_60"]+h["auc_70"]))}

def tail_cell_values(ckpt, key, cells):
    out = []
    for coin, tf, hz, model in cells:
        entry = ckpt[key].get(tf, {}).get("per_coin", {}).get(coin, {})
        d60 = entry.get(hz, {}).get("split60", {}).get(model, {})
        d70 = entry.get(hz, {}).get("split70", {}).get(model, {})
        out.append({"coin": coin, "timeframe": tf, "horizon": hz, "model": model,
                    "auc_60": d60.get("auc"), "auc_70": d70.get("auc"),
                    "acc_60": d60.get("accuracy"), "acc_70": d70.get("accuracy"),
                    "n_60": d60.get("n"), "n_70": d70.get("n"),
                    "majority_60": d60.get("majority_baseline"), "majority_70": d70.get("majority_baseline"),
                    "excess_60": d60.get("excess_over_majority"), "excess_70": d70.get("excess_over_majority"),
                    "both_auc_ge060": bool(d60.get("auc") is not None and d70.get("auc") is not None
                                           and d60["auc"] >= 0.60 and d70["auc"] >= 0.60)})
    return out

# ---------------- Q2b: permutation calibration ----------------
def permutation_null(seed=7, n_perm=200):
    """Score-permutation null: for every 1d/3d cell, permute y over the split60 test
    window (same permutation for the split70 suffix, preserving overlap), count cells
    with AUC>=0.60 on both splits. Returns null distribution + per-cell empirical p."""
    z = np.load(os.path.join(OUT, "workerA2_scores_1d3d.npz"))
    rng = np.random.default_rng(seed)
    # parse keys: {universe}__{coin}__{horizon}__{model}; universe '1d'/'3d' or 'valid_1d'/'valid_3d'
    cells = {}
    for k in z.files:
        uni, coin, hz, model = k.split("__")
        cells.setdefault((uni, coin, hz), {})[model] = z[k]
    # observed counts (recomputed from scores, split70 = suffix of split60 window)
    def count_both(score_dict, yperm=None):
        n_hits = 0; hits = []
        for (uni, coin, hz), models in score_dict.items():
            y = models["y"]
            n70 = N70[(uni, coin, hz)]
            y70 = y[-n70:]
            for m, s in models.items():
                if m == "y": continue
                s = np.asarray(s, dtype=np.float64)
                if yperm is not None:
                    yp = y[yperm[(uni, coin, hz)]]
                    yp70 = yp[-n70:]
                else:
                    yp, yp70 = y, y70
                if len(np.unique(yp)) < 2: continue
                a60 = auc_fast(yp, s); a70 = auc_fast(yp70, s[-n70:])
                if a60 is None or a70 is None: continue
                if a60 >= 0.60 and a70 >= 0.60:
                    n_hits += 1; hits.append((uni, coin, hz, m, round(a60, 3), round(a70, 3)))
        return n_hits, hits
    # split70 test sizes from checkpoint
    ckpt = load_ckpt()
    global N70
    N70 = {}
    for uni_key, ck in (("1d", "table_100"), ("3d", "table_100"), ("valid_1d", "table_valid"), ("valid_3d", "table_valid")):
        tf = uni_key.replace("valid_", "")
        for coin, entry in ckpt[ck].get(tf, {}).get("per_coin", {}).items():
            if not isinstance(entry, dict) or "error" in entry: continue
            for hz in HORIZONS:
                d70 = entry.get(hz, {}).get("split70", {})
                n70 = d70.get("LOGREG_PC", {}).get("n") if isinstance(d70, dict) else None
                if n70: N70[(uni_key, coin, hz)] = int(n70)
    # restrict to cells present in both npz and N70
    cells = {k: v for k, v in cells.items() if k in N70}
    obs_hits, obs_list = count_both(cells)
    # per-cell: does the OBSERVED score beat 0.60 on both splits under permutation?
    null_counts = []
    for it in range(n_perm):
        perms = {k: rng.permutation(len(v["y"])) for k, v in cells.items()}
        c, _ = count_both(cells, yperm=perms)
        null_counts.append(c)
    null_counts = np.array(null_counts)
    return {"n_cells_scored": len(cells),
            "observed_both_ge060": obs_hits, "observed_list": obs_list,
            "null_mean": float(null_counts.mean()), "null_median": float(np.median(null_counts)),
            "null_p95": float(np.percentile(null_counts, 95)), "null_max": int(null_counts.max()),
            "null_counts_hist": {int(v): int((null_counts == v).sum()) for v in np.unique(null_counts)},
            "p_value_ge_observed": float((null_counts >= obs_hits).mean()) if obs_hits > 0 else None,
            "n_perm": n_perm}

def refit_permutation_check():
    """Full refit null on a subset: 3d next-1 LR, 12 coins, 10 label shuffles of TRAIN.
    Checks the cheap score-permutation null is not misleading."""
    rng = np.random.default_rng(11)
    coins = ["ETHFI", "BTC", "ETH", "SOL", "XRP", "ADA", "DOGE", "LINK", "ONDO", "GNO", "CHZ", "ICP"]
    rows = []
    for coin in coins:
        df1h = wA2.load_tf(coin, "1h")
        if df1h is None: continue
        df = wA2.resample(df1h, "3d")
        X, fut1, fut4 = wA2.feats_w2(df)
        y = (fut1 > 0).astype(np.int8)
        valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fut1)) & (~np.isnan(fut4))
        Xv, yv = X[valid], y[valid]
        n = len(Xv)
        tr, te = wA2.split_idx(n, 0.6)
        Xtr, Xte, ytr, yte = Xv[tr], Xv[te], yv[tr], yv[te]
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
        m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:, 1]
        obs_auc = roc_auc_score(yte, p)
        null_aucs = []
        for _ in range(10):
            ytr_s = rng.permutation(ytr)
            mm = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
            mm.fit(Xtr, ytr_s)
            null_aucs.append(roc_auc_score(yte, mm.predict_proba(Xte)[:, 1]))
        rows.append({"coin": coin, "n_test": int(len(yte)), "obs_auc": round(float(obs_auc), 3),
                     "null_mean_auc": round(float(np.mean(null_aucs)), 3),
                     "null_frac_ge060": float(np.mean([a >= 0.60 for a in null_aucs]))})
    return rows

# ---------------- Q2c: ETHFI 3d deep dive ----------------
def ethfi_dive():
    df1h = wA2.load_tf("ETHFI", "1h")
    df = wA2.resample(df1h, "3d")
    X, fut1, fut4 = wA2.feats_w2(df)
    y = (fut1 > 0).astype(np.int8)
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fut1)) & (~np.isnan(fut4))
    Xv, yv, idx = X[valid], y[valid], df.index[valid]
    n = len(Xv)
    out = {"coverage_start_1h": str(df1h.index[0].date()), "n_3d_bars": int(len(df)),
           "n_valid_3d": int(n), "first_3d": str(df.index[0].date()), "last_3d": str(df.index[-1].date()),
           "p_up_all": round(float(yv.mean()), 3)}
    def fit_eval(tr, te):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
        m.fit(Xv[tr], yv[tr]); p = m.predict_proba(Xv[te])[:, 1]
        coef = m.named_steps["logisticregression"].coef_[0]
        return p, coef, float(roc_auc_score(yv[te], p)), float(((p > 0.5) == yv[te]).mean())
    # main splits
    for frac in (0.6, 0.7):
        tr, te = wA2.split_idx(n, frac)
        p, coef, auc, acc = fit_eval(tr, te)
        feat_names = ["r1","r2","r4","r8","r20","absr1","vol20","vol_ratio","vol_z","tbs_lag","tbs_m5","wick_lag","hour_sin","hour_cos","dow"]
        top = sorted([(feat_names[i], round(float(c), 3)) for i, c in enumerate(coef)],
                     key=lambda t: -abs(t[1]))[:5]
        out[f"split{int(frac*100)}"] = {"n_train": int(len(tr)), "n_test": int(len(te)),
                                        "test_start": str(idx[te[0]].date()), "auc": round(auc, 4), "acc": round(acc, 4),
                                        "coef_top": top}
    # sub-period AUCs inside the 60/40 test window (chronological halves + thirds)
    tr, te = wA2.split_idx(n, 0.6)
    p, coef, auc, acc = fit_eval(tr, te)
    halves, thirds = [], []
    for name, parts in (("halves", 2), ("thirds", 3)):
        chunks = np.array_split(te, parts)
        for j, ch in enumerate(chunks):
            if len(np.unique(yv[ch])) < 2: continue
            a = roc_auc_score(yv[ch], p[np.searchsorted(te, ch)])
            (halves if name == "halves" else thirds).append(
                {"chunk": j, "n": int(len(ch)), "dates": f"{idx[ch[0]].date()}..{idx[ch[-1]].date()}",
                 "auc": round(float(a), 3), "p_up": round(float(yv[ch].mean()), 3)})
    out["test_window_halves"] = halves; out["test_window_thirds"] = thirds
    # leave-out influence: drop the 5 largest-|fut1| test bars, recompute AUC
    f1 = fut1[valid]
    te_fut = np.abs(f1[te])
    keep = np.argsort(te_fut)[:-5]
    out["auc_drop5_biggest_test_bars"] = round(float(roc_auc_score(yv[te][keep], p[keep])), 4)
    keep10 = np.argsort(te_fut)[:-10]
    out["auc_drop10_biggest_test_bars"] = round(float(roc_auc_score(yv[te][keep10], p[keep10])), 4)
    # volatility regime: mean |3d return| by test-window half vs train
    out["mean_abs_3dret_train"] = round(float(np.mean(np.abs(f1[tr]))), 4)
    out["mean_abs_3dret_test"] = round(float(np.mean(np.abs(f1[te]))), 4)
    out["mean_abs_3dret_test_half1"] = round(float(np.mean(np.abs(f1[te[:len(te)//2]]))), 4)
    out["mean_abs_3dret_test_half2"] = round(float(np.mean(np.abs(f1[te[len(te)//2:]]))), 4)
    # same model on other ETHFI TFs + BTC/ETH 3d (is it market-wide?)
    out["cross_checks"] = {}
    for coin, tf, kind in [("ETHFI", "1d", "w2"), ("ETHFI", "4h", "w1"), ("ETHFI", "12h", "w2"),
                           ("BTC", "3d", "w2"), ("ETH", "3d", "w2"), ("SOL", "3d", "w2")]:
        try:
            if kind == "w1":
                d = wA2.load_tf(coin, tf); X2, f1b, f4b = wA2.feats_w1(d)
            else:
                d1 = wA2.load_tf(coin, "1h"); d = wA2.resample(d1, tf); X2, f1b, f4b = wA2.feats_w2(d)
            y2 = (f1b > 0).astype(np.int8)
            v2 = (~np.isnan(X2).any(axis=1)) & (~np.isnan(f1b)) & (~np.isnan(f4b))
            X2v, y2v = X2[v2], y2[v2]
            nn = len(X2v)
            if nn < 150: out["cross_checks"][f"{coin}_{tf}"] = {"error": f"n={nn}"}; continue
            tr2, te2 = wA2.split_idx(nn, 0.6)
            m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
            m.fit(X2v[tr2], y2v[tr2]); p2 = m.predict_proba(X2v[te2])[:, 1]
            out["cross_checks"][f"{coin}_{tf}"] = {"n_test": int(len(te2)),
                                                   "lr_auc_60": round(float(roc_auc_score(y2v[te2], p2)), 3),
                                                   "lr_acc_60": round(float(((p2 > 0.5) == y2v[te2]).mean()), 3)}
        except Exception as e:
            out["cross_checks"][f"{coin}_{tf}"] = {"error": str(e)[:80]}
    return out

# ---------------- Q3: heterogeneity ----------------
def hetero_stats_1h(coin):
    df = wA2.load_tf(coin, "1h")
    if df is None: return None
    c = df["c"].to_numpy(); o = df["o"].to_numpy(); h = df["h"].to_numpy(); l = df["l"].to_numpy()
    v = df["v"].to_numpy(); qv = df["qv"].to_numpy()
    lr = np.zeros(len(df)); lr[1:] = np.log(c[1:]/c[:-1])
    body = np.abs(c-o); rng_ = h-l
    with np.errstate(all="ignore"):
        wbr = float(np.nanmedian(np.where(body > 1e-12, rng_/np.where(body == 0, np.nan, body), np.nan)))
    ac1 = float(np.corrcoef(lr[1:-1], lr[2:])[0, 1]) if len(lr) > 10 else None
    ext5 = float((np.abs(lr) > np.log(1.05)).mean())
    ext2 = float((np.abs(lr) > np.log(1.02)).mean())
    thr = np.quantile(v, 0.95); spike = v[:-1] > thr
    no_follow = float((np.abs(lr[1:])[spike] < np.median(np.abs(lr[1:]))).mean()) if spike.sum() > 20 else None
    return {"vol_per_bar_1h": round(float(np.std(lr[1:])), 4), "autocorr_lag1_1h": round(ac1, 3) if ac1 is not None else None,
            "wick_body_median_1h": round(wbr, 3), "extreme_gt5pct_1h": round(ext5, 4),
            "extreme_gt2pct_1h": round(ext2, 4), "vol_spike_no_follow_1h": round(no_follow, 3) if no_follow is not None else None,
            "first_bar_1h": str(df.index[0].date()), "n_bars_1h": int(len(df))}

def hetero_table(ckpt, table100):
    # best AUC per coin across ALL cells (split60, any model) + best excess
    best = {}
    for tf in TFS:
        for coin, entry in ckpt["table_100"].get(tf, {}).get("per_coin", {}).items():
            if not isinstance(entry, dict) or "error" in entry: continue
            for hz in HORIZONS:
                d60 = entry.get(hz, {}).get("split60", {})
                if not isinstance(d60, dict): continue
                for m, vv in d60.items():
                    if not isinstance(vv, dict) or vv.get("auc") is None: continue
                    b = best.setdefault(coin, {"best_auc": 0, "best_auc_cell": None, "best_excess": -9, "best_excess_cell": None, "n_cells": 0})
                    b["n_cells"] += 1
                    if vv["auc"] > b["best_auc"]:
                        b["best_auc"] = vv["auc"]; b["best_auc_cell"] = f"{tf} {hz} {m}"
                    if vv.get("excess_over_majority", -9) > b["best_excess"]:
                        b["best_excess"] = vv["excess_over_majority"]; b["best_excess_cell"] = f"{tf} {hz} {m}"
    rows = []
    for coin in wA2.COINS100:
        h = hetero_stats_1h(coin)
        b = best.get(coin, {})
        rows.append({"coin": coin, **(h or {}), "best_auc_all_cells": b.get("best_auc"),
                     "best_auc_cell": b.get("best_auc_cell"), "best_excess": b.get("best_excess"),
                     "best_excess_cell": b.get("best_excess_cell"), "n_auc_cells": b.get("n_cells")})
    # correlations: wildness vs best AUC
    import math
    def corr(xs, ys):
        pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None and not (isinstance(x, float) and math.isnan(x))]
        if len(pairs) < 10: return None
        xa = np.array([p[0] for p in pairs]); ya = np.array([p[1] for p in pairs])
        return round(float(np.corrcoef(xa, ya)[0, 1]), 3)
    aucs = [r["best_auc_all_cells"] for r in rows]
    corrs = {"extreme_gt5pct_vs_best_auc": corr([r.get("extreme_gt5pct_1h") for r in rows], aucs),
             "wick_vs_best_auc": corr([r.get("wick_body_median_1h") for r in rows], aucs),
             "lag1autocorr_vs_best_auc": corr([r.get("autocorr_lag1_1h") for r in rows], aucs),
             "vol_per_bar_vs_best_auc": corr([r.get("vol_per_bar_1h") for r in rows], aucs),
             "extreme_gt5pct_vs_best_excess": corr([r.get("extreme_gt5pct_1h") for r in rows], [r.get("best_excess") for r in rows])}
    rows_sorted_auc = sorted(rows, key=lambda r: (r["best_auc_all_cells"] is None, r["best_auc_all_cells"]))
    fail = [r for r in rows if r.get("best_auc_all_cells") is not None and r["best_auc_all_cells"] <= 0.52]
    return {"rows": rows, "correlations": corrs,
            "fail_everywhere_best_auc_le052": [{"coin": r["coin"], "best_auc": r["best_auc_all_cells"],
                                                "best_auc_cell": r["best_auc_cell"], "extreme_gt5pct": r.get("extreme_gt5pct_1h"),
                                                "autocorr_lag1": r.get("autocorr_lag1_1h")} for r in fail],
            "n_fail_everywhere": len(fail),
            "median_best_auc": round(float(np.median([r["best_auc_all_cells"] for r in rows if r["best_auc_all_cells"] is not None])), 4)}

def main():
    ckpt = load_ckpt()
    out = {"meta": ckpt["meta"], "coverage": ckpt.get("coverage", {})}
    print("building Q1 table...", flush=True)
    out["q1_table_100"] = build_table(ckpt, "table_100")
    out["q1_table_valid"] = build_table(ckpt, "table_valid")
    print("tail counts...", flush=True)
    out["q2_tail_100"] = tail_counts(ckpt, "table_100")
    out["q2_tail_valid"] = tail_counts(ckpt, "table_valid")
    out["q2_tail_cells_100"] = tail_cell_values(ckpt, "table_100", TAIL_CELLS + [PUMP_RULE])
    out["q2_tail_cells_valid_same9"] = "validation coins have no ETH/ICP/... tail cells by construction; tail_valid counts all 1d/3d AUC>=0.60 both-split cells"
    print("permutation null (200 perms)...", flush=True)
    out["q2_permutation"] = permutation_null()
    with open(os.path.join(OUT, "workerA2_part2_checkpoint.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    print("refit permutation check...", flush=True)
    out["q2_refit_perm_check"] = refit_permutation_check()
    print("ETHFI dive...", flush=True)
    out["q2_ethfi_dive"] = ethfi_dive()
    print("heterogeneity...", flush=True)
    out["q3_hetero"] = hetero_table(ckpt, out["q1_table_100"])
    with open(os.path.join(OUT, "workerA2_part2_checkpoint.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(OUT, "workerA2_tail_hetero.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(OUT, "workerA2_part2_checkpoint.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    print("PART2 DONE", flush=True)
    print(json.dumps({"q1_100_above60": out["q1_table_100"]["n_above60_raw"],
                      "q1_100_above60_excess": out["q1_table_100"]["n_above60_excess05"],
                      "q1_100_both": out["q1_table_100"]["n_above60_both_splits"],
                      "q1_100_both_excess": out["q1_table_100"]["n_above60_both_excess05"],
                      "tail100": out["q2_tail_100"]["n_both_ge060"], "tail100_total": out["q2_tail_100"]["total_auc_cells"],
                      "tailvalid": out["q2_tail_valid"]["n_both_ge060"], "tailvalid_total": out["q2_tail_valid"]["total_auc_cells"],
                      "perm_null_mean": out["q2_permutation"]["null_mean"],
                      "perm_obs": out["q2_permutation"]["observed_both_ge060"]}, indent=1))

if __name__ == "__main__":
    main()
