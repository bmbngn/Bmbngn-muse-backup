#!/usr/bin/env python3
"""Lead 3 robustness: is the fresh-window top-decile lift real, or an
artifact of overlapping 24h windows (rows share 23/24h of label window)?

Three checks on the SAME fresh window (train <=2025-09-01, test
2025-09-01..2026-04-02), same models/cutoffs as lead3_downside.py:
(a) daily grid — evaluate only the 00:00 UTC bar each day (no overlap);
(b) day-cluster bootstrap — resample whole days (all bars of a day move
    together), recompute pooled lift, 95% percentile CI over 2000 draws;
(c) per-day lift distribution — mean daily top-decile hit minus daily base.
"""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import wilson, z_two_prop
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = os.path.expanduser("~/workspace/gate-scanner/research/small-leads")
FEATDIR = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe")
SETS = {"btc": [f"m15_{f}" for f in ["mom6", "mom24", "rsi14", "pctb", "atr_ratio",
                "dist_ma", "vol_ratio", "vol_regime", "ret1"]] +
               [f"h4_{f}" for f in ["mom6", "mom24", "rsi14", "pctb", "atr_ratio",
                "dist_ma", "vol_ratio", "vol_regime", "ret1"]],
        "bnb": [f"h4_{f}" for f in ["mom6", "mom24", "rsi14", "pctb", "atr_ratio",
                "dist_ma", "vol_ratio", "vol_regime", "ret1"]]}
T1 = pd.Timestamp("2025-09-01", tz="UTC")
T2 = pd.Timestamp("2026-04-02", tz="UTC")
rng = np.random.default_rng(0)

per_coin = {}
for coin in ("btc", "bnb"):
    df = pd.read_csv(f"{FEATDIR}/{coin}/features_{coin}.csv.gz")
    tcol = "close_time" if "close_time" in df.columns else "timestamp_utc"
    df["t"] = pd.to_datetime(df[tcol], utc=True)
    df = df.dropna(subset=["ret24"]).reset_index(drop=True)
    feats = SETS[coin]
    tr = df[df["t"] <= T1]
    te = df[(df["t"] >= T1) & (df["t"] < T2)].copy()
    Xtr = tr[feats].to_numpy(dtype=np.float64)
    ok = np.isfinite(Xtr).all(axis=1)
    mdl = make_pipeline(StandardScaler(),
                        LogisticRegression(C=1.0, max_iter=2000, random_state=0))
    mdl.fit(Xtr[ok], tr["big_down"].to_numpy(dtype=int)[ok])
    cut = float(np.quantile(mdl.predict_proba(Xtr[ok])[:, 1], 0.90))
    Xte = te[feats].to_numpy(dtype=np.float64)
    okte = np.isfinite(Xte).all(axis=1)
    te = te[okte].reset_index(drop=True)
    te["p"] = mdl.predict_proba(Xte[okte])[:, 1]
    te["top"] = te["p"] >= cut
    te["day"] = te["t"].dt.date
    per_coin[coin] = te
    # (a) daily grid: 00:00 UTC bars only
    d = te[te["t"].dt.hour == 0]
    bk, bn = int(d["big_down"].sum()), len(d)
    tk, tn = int(d.loc[d["top"], "big_down"].sum()), int(d["top"].sum())
    z, pval = z_two_prop(tk, tn, bk, bn)
    print(f"{coin} DAILY-GRID: n={bn} base={bk/bn:.3f} top={tk/max(tn,1):.3f} "
          f"(n={tn}) lift={(tk/max(tn,1)-bk/bn)*100:+.2f}pp z={z:.2f} p={pval:.3f}",
          flush=True)
    per_coin[coin + "_daily"] = {"base": bk / bn, "top": tk / max(tn, 1),
                                 "lift_pp": (tk / max(tn, 1) - bk / bn) * 100,
                                 "z": z, "p": pval, "n": bn, "top_n": tn}

# (b) pooled day-cluster bootstrap of the lift
frames = []
for coin in ("btc", "bnb"):
    te = per_coin[coin][["day", "big_down", "top"]].copy()
    te["coin"] = coin
    frames.append(te)
allte = pd.concat(frames, ignore_index=True)
days = sorted(allte["day"].unique())
day_groups = {d: allte[allte["day"] == d] for d in days}
base_lift = (allte.loc[allte["top"], "big_down"].mean()
             - allte["big_down"].mean()) * 100
lifts = []
for _ in range(2000):
    samp_days = rng.choice(days, size=len(days), replace=True)
    sub = pd.concat([day_groups[d] for d in samp_days], ignore_index=True)
    lifts.append((sub.loc[sub["top"], "big_down"].mean()
                  - sub["big_down"].mean()) * 100)
lifts = np.array(lifts)
print(f"POOLED fresh lift (all bars): {base_lift:+.2f}pp; "
      f"day-cluster bootstrap 95% CI [{np.quantile(lifts, 0.025):+.2f}, "
      f"{np.quantile(lifts, 0.975):+.2f}]pp; "
      f"P(lift<=0) = {float((lifts <= 0).mean()):.3f}", flush=True)
# (c) per-day lift: days with >=5 top-decile bars
dl = []
for d, g in allte.groupby("day"):
    if g["top"].sum() >= 5:
        dl.append(g.loc[g["top"], "big_down"].mean() - g["big_down"].mean())
dl = np.array(dl)
print(f"per-day lift: n_days={len(dl)} mean={dl.mean()*100:+.2f}pp "
      f"median={np.median(dl)*100:+.2f}pp share_positive={(dl > 0).mean():.2f}",
      flush=True)
json.dump({"daily_grid": {k: v for k, v in per_coin.items() if k.endswith("_daily")},
           "pooled_lift_pp": float(base_lift),
           "day_cluster_ci_pp": [float(np.quantile(lifts, 0.025)),
                                 float(np.quantile(lifts, 0.975))],
           "p_lift_le_0": float((lifts <= 0).mean()),
           "per_day": {"n_days": int(len(dl)), "mean_pp": float(dl.mean() * 100),
                       "median_pp": float(np.median(dl) * 100),
                       "share_positive": float((dl > 0).mean())}},
          open(f"{OUT}/lead3_robustness.json", "w"), indent=1)
