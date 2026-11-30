#!/usr/bin/env python3
"""LEAD 3 — BTC/BNB downside ranking as a FILTER (Track B).

FIXED DEFINITIONS (written before running):
- Model: per-coin LogisticRegression (C=1.0, StandardScaler), same 9-feature
  per-timeframe definitions as the ml-multitimeframe batch, reusing its
  feature files (features_btc.csv.gz / features_bnb.csv.gz; NaN ret24 rows
  dropped — this removes the 24 fabricated label rows noted in that batch).
  Feature sets = the batch's best chronological big_down cells:
  BTC = m15+h4 (18 features), BNB = h4 (9 features).
- Universe ("downside setups"): EVERY 1h bar in the test window is a
  potential short entry. Unfiltered hit rate = P(big_down=1) in the test
  window (big_down = close[t+24h]/close[t]-1 <= -3%). Filtered = bars in
  the TOP DECILE of predicted big_down probability, where the decile cutoff
  is the 90th percentile of predicted probabilities on the TRAIN window
  (no lookahead into test).
- Hit rate = fraction of filtered bars with big_down=1. Lift vs base tested
  with a two-proportion z-test + Wilson CIs. Also: recall = share of all
  test-window big_down events captured by the top decile (10% would be
  chance), and per-coin + pooled numbers.
- PRIMARY OOS: train <= 2025-09-01, test 2025-09-01 -> 2026-04-02. This
  window was only ever TRAIN data in the multitimeframe batch (whose
  chronological test was 2026-04-02 -> 2026-11-24), and the top-decile
  hit-rate statistic was never computed anywhere. SECONDARY (labelled
  discovery-window): the batch's own holdout 2026-04-02 -> 2026-11-24,
  trained <= 2026-04-02, for comparability with the 0.656/0.696 AUCs.
- Secondary strategy EV: short every top-decile bar, hold 24h, exit at
  close, 0.15% round-trip fee; mean net return per trade. (A filter that
  cannot pay for a 24h hold is not a tradable filter.)
- Harness rules: chronological splits only, n>=100, base rates shown, DSR
  not computed — this is a filter test, not a standalone strategy; the EV
  line is the tradability check.
"""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import wilson, z_two_prop, FEE_RT
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

OUT = os.path.expanduser("~/workspace/gate-scanner/research/small-leads")
FEATDIR = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe")
SETS = {"btc": [f"m15_{f}" for f in
                ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
                 "vol_ratio", "vol_regime", "ret1"]] +
               [f"h4_{f}" for f in
                ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
                 "vol_ratio", "vol_regime", "ret1"]],
        "bnb": [f"h4_{f}" for f in
                ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
                 "vol_ratio", "vol_regime", "ret1"]]}


def load_feat(coin):
    df = pd.read_csv(f"{FEATDIR}/{coin}/features_{coin}.csv.gz")
    tcol = "close_time" if "close_time" in df.columns else "timestamp_utc"
    df["t"] = pd.to_datetime(df[tcol], utc=True)
    df = df.dropna(subset=["ret24"]).reset_index(drop=True)
    return df


def run(coin, train_end, test_start, test_end, label):
    df = load_feat(coin)
    feats = SETS[coin]
    tr = df[df["t"] <= train_end]
    te = df[(df["t"] >= test_start) & (df["t"] < test_end)]
    Xtr = tr[feats].to_numpy(dtype=np.float64)
    Xte = te[feats].to_numpy(dtype=np.float64)
    ytr = tr["big_down"].to_numpy(dtype=int)
    yte = te["big_down"].to_numpy(dtype=int)
    # drop any residual NaN feature rows (PEPE-style vol_regime inf was
    # already handled upstream; guard anyway)
    ok_tr = np.isfinite(Xtr).all(axis=1)
    ok_te = np.isfinite(Xte).all(axis=1)
    Xtr, ytr = Xtr[ok_tr], ytr[ok_tr]
    Xte, yte, ret_te = Xte[ok_te], yte[ok_te], te["ret24"].to_numpy()[ok_te]
    mdl = make_pipeline(StandardScaler(),
                        LogisticRegression(C=1.0, max_iter=2000,
                                           random_state=0))
    mdl.fit(Xtr, ytr)
    p_te = mdl.predict_proba(Xte)[:, 1]
    p_tr = mdl.predict_proba(Xtr)[:, 1]
    cut = float(np.quantile(p_tr, 0.90))
    top = p_te >= cut
    n = len(yte)
    base_k = int(yte.sum())
    top_k = int(yte[top].sum())
    top_n = int(top.sum())
    z, pval = z_two_prop(top_k, top_n, base_k, n)
    # AUC on this test window (sanity vs the batch's 0.656/0.696)
    auc = float(roc_auc_score(yte, p_te)) if len(np.unique(yte)) > 1 else float("nan")
    # secondary: short top-decile bars, 24h hold, exit at close
    strat_rets = -ret_te[top] - FEE_RT  # short: profit = -ret24 - fee
    res = {"coin": coin, "label": label, "features": feats,
           "n_train": int(len(ytr)), "n_test": n,
           "test_window": [str(test_start), str(test_end)],
           "auc_test": auc, "cutoff_train_p90": cut,
           "base_rate": base_k / n, "base_ci": list(wilson(base_k, n)),
           "base_k": base_k,
           "top_n": top_n, "top_hit": top_k / top_n if top_n else float("nan"),
           "top_ci": list(wilson(top_k, top_n)),
           "top_k": top_k,
           "lift_pp": (top_k / top_n - base_k / n) * 100 if top_n else float("nan"),
           "z": z, "p_two_sided": pval,
           "recall_top_decile": top_k / base_k if base_k else float("nan"),
           "strat_mean_net_pp": float(np.mean(strat_rets) * 100),
           "strat_blended_net_pp": float(np.sum(strat_rets) * 100),
           "strat_win_rate": float(np.mean(strat_rets > 0))}
    print(f"{coin} {label}: AUC={auc:.3f} base={base_k/n:.3f} (n={n}) "
          f"top-decile hit={top_k/max(top_n,1):.3f} (n={top_n}) "
          f"lift={(top_k/max(top_n,1)-base_k/n)*100:+.2f}pp z={z:.2f} p={pval:.3f} "
          f"recall={top_k/max(base_k,1):.3f} stratEV={np.mean(strat_rets)*100:+.3f}pp",
          flush=True)
    return res


T1 = pd.Timestamp("2025-09-01", tz="UTC")
T2 = pd.Timestamp("2026-04-02", tz="UTC")
T3 = pd.Timestamp("2026-11-25", tz="UTC")
out = {}
for coin in ("btc", "bnb"):
    out[f"{coin}_fresh"] = run(coin, T1, T1, T2, "fresh 2025-09-01..2026-04-02")
    out[f"{coin}_batch_holdout"] = run(coin, T2, T2, T3,
                                       "batch holdout 2026-04-02..2026-11-24")
# pooled fresh-window: combine per-coin top-decile flags (each coin's own
# cutoff, same as per-coin runs — recompute from stored numbers)
pool = {}
for key in ("fresh", "batch_holdout"):
    tk = sum(out[f"{c}_{key}"]["top_k"] for c in ("btc", "bnb"))
    tn = sum(out[f"{c}_{key}"]["top_n"] for c in ("btc", "bnb"))
    bk = sum(out[f"{c}_{key}"]["base_k"] for c in ("btc", "bnb"))
    bn = sum(out[f"{c}_{key}"]["n_test"] for c in ("btc", "bnb"))
    z, pval = z_two_prop(tk, tn, bk, bn)
    pool[key] = {"top_hit": tk / tn, "top_ci": list(wilson(tk, tn)),
                 "base_rate": bk / bn, "base_ci": list(wilson(bk, bn)),
                 "lift_pp": (tk / tn - bk / bn) * 100, "z": z,
                 "p_two_sided": pval, "recall": tk / bk,
                 "top_n": tn, "top_k": tk, "n_test": bn}
    print(f"POOLED {key}: hit={tk/tn:.3f} vs base {bk/bn:.3f} "
          f"lift={(tk/tn-bk/bn)*100:+.2f}pp z={z:.2f} p={pval:.3f} recall={tk/bk:.3f}",
          flush=True)
out["pooled"] = pool
json.dump(out, open(f"{OUT}/lead3_downside_summary.json", "w"), indent=1)
