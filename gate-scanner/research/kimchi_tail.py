#!/usr/bin/env python3
"""Kimchi tail: mania bands + ML, loading saved series (no re-download)."""
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd
from scipy.stats import pearsonr

OUT = os.path.expanduser("~/workspace/gate-scanner/research/kimchi-data")
df = pd.read_csv(f"{OUT}/btc_premium_daily.csv", parse_dates=["date"])
df["date"] = df["date"].dt.date
df = df.dropna(subset=["premium"]).sort_values("date").reset_index(drop=True)
for h in (1, 7, 30, 90):
    df[f"ret{h}"] = df["cb_usd"].shift(-h) / df["cb_usd"] - 1
df["prem_chg_7d"] = df["premium"] - df["premium"].shift(7)
df["prem_pctile_90d"] = df["premium"].rolling(90).rank(pct=True)

print("Mania band >=10% forward returns (mean, n):")
for h in (7, 30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"])
    mania = s[s["premium"] >= 0.10]
    cut = date(2022, 6, 30)
    old = mania[mania["date"] <= cut]
    new = mania[mania["date"] > cut]
    print(f"  {h}d: mania {mania[f'ret{h}'].mean():+.2%} (n={len(mania)}) vs all "
          f"{s[f'ret{h}'].mean():+.2%} | older {old[f'ret{h}'].mean():+.2%} (n={len(old)}) "
          f"vs newer {new[f'ret{h}'].mean():+.2%} (n={len(new)})")
    # median too (means are pulled by 2018 blow-offs)
    print(f"       median: mania {mania[f'ret{h}'].median():+.2%} vs all {s[f'ret{h}'].median():+.2%}")

print("\nMania band >=5% forward returns:")
for h in (30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"])
    mania = s[s["premium"] >= 0.05]
    cut = date(2022, 6, 30)
    old = mania[mania["date"] <= cut]
    new = mania[mania["date"] > cut]
    print(f"  {h}d: mania {mania[f'ret{h}'].mean():+.2%} (n={len(mania)}) vs all "
          f"{s[f'ret{h}'].mean():+.2%} | older {old[f'ret{h}'].mean():+.2%} (n={len(old)}) "
          f"vs newer {new[f'ret{h}'].mean():+.2%} (n={len(new)})")

print("\nPremium level vs forward return, NON-overlapping (every 30th day) — honest p:")
for h in (30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"]).iloc[::h]
    r, p = pearsonr(s["premium"], s[f"ret{h}"])
    print(f"  {h}d non-overlap: r={r:+.4f} p={p:.4g} n={len(s)}")

# --- ML direction test: premium predicts next-30d up? ---
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

ml = df.dropna(subset=["premium", "prem_chg_7d", "prem_pctile_90d", "ret30"]).copy()
ml["y"] = (ml["ret30"] > 0).astype(int)
X = ml[["premium", "prem_chg_7d", "prem_pctile_90d"]].values
y = ml["y"].values
cut = date(2025, 1, 1)
tr = (ml["date"] < cut).values
# purge: drop 30d before cut so no train label overlaps test features
purge = ((ml["date"] >= cut - timedelta(days=30)) & (ml["date"] < cut)).values
tr = tr & ~purge
te = (ml["date"] >= cut).values
sc = StandardScaler().fit(X[tr])
lr = LogisticRegression(max_iter=1000).fit(sc.transform(X[tr]), y[tr])
xgb = XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, eval_metric="logloss").fit(X[tr], y[tr])
for name, pred in (("LogReg", lr.predict_proba(sc.transform(X[te]))[:, 1]),
                   ("XGBoost", xgb.predict_proba(X[te])[:, 1])):
    auc = roc_auc_score(y[te], pred)
    print(f"ML {name}: train AUC {roc_auc_score(y[tr], lr.predict_proba(sc.transform(X[tr]))[:, 1]) if name=='LogReg' else roc_auc_score(y[tr], xgb.predict_proba(X[tr])[:, 1]):.4f} | "
          f"test AUC {auc:.4f} (train n={tr.sum()}, test n={te.sum()}, base up-rate {y[te].mean():.3f}) — bar 0.53")

# --- Premium level today vs history ---
print("\nToday (2026-11-27) premium 1.82% — percentile of full history: "
      f"{(df['premium'] <= 0.018209).mean():.1%}")
print("DONE")
