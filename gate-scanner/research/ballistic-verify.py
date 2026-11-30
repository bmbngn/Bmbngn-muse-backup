#!/usr/bin/env python3
"""Verification add-on for ballistic-ml.py (run once, results folded into the
report; not a follow-up arc):
1. Label spot checks — ZEC's known Sep 2025 event must be labelled 1 in the
   days before it; a post-crash day must NOT be labelled 1 unless a real
   +50% rebound follows within 7 days.
2. Distinct-event (episode) counts — positive rows overstate N because one
   ballistic move labels up to 7 (primary) / 30 (secondary) rows.
3. Coin-cluster bootstrap of the leave-coins-out XGBoost AUC (resample coins,
   not rows) — the honest uncertainty given time-clustered events.
"""
import os

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from xgboost import XGBClassifier

import importlib.util

_spec = importlib.util.spec_from_file_location(
    "ballistic_ml", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "ballistic-ml.py"))
bm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bm)

SEED = 42


def main():
    frames = []
    for coin in bm.COINS:
        frames.append(bm.build_features(bm.load_daily(coin)))
    df = pd.concat(frames, ignore_index=True)

    # --- 1. label spot checks
    zec = df[df["coin"] == "zec"].set_index("date")
    print("ZEC rows 2025-09-18..2025-09-28 (event peak 27 Sep, +182% in 7d):")
    print(zec.loc["2025-09-18":"2025-09-28", ["close", "y7", "y30"]].to_string())
    # FIL crashed ~Oct 10-11 2025 then exploded Oct 31. Rows right after the
    # crash (Oct 12-14) should be y7=0 (no +50% in the next 7d); rows Oct 24-30
    # should be y7=1.
    fil = df[df["coin"] == "fil"].set_index("date")
    print("\nFIL rows 2025-10-11..2025-10-16 (post-crash, no rebound yet):")
    print(fil.loc["2025-10-11":"2025-10-16", ["close", "y7", "y30"]].to_string())
    print("\nFIL rows 2025-10-24..2025-10-31 (run-up to the +124% event):")
    print(fil.loc["2025-10-24":"2025-10-31", ["close", "y7", "y30"]].to_string())

    # --- 2. distinct episodes: a new episode starts when y flips 0 -> 1
    for target in ("y7", "y30"):
        eps = 0
        per_coin = {}
        for coin, sub in df.groupby("coin"):
            s = sub[target].astype(int).values
            starts = int(((s == 1) & (np.r_[0, s[:-1]] == 0)).sum())
            per_coin[coin] = starts
            eps += starts
        print(f"\n{target}: {int(df[target].sum())} positive rows = {eps} distinct "
              f"episodes. Per-coin top: "
              + str(sorted(per_coin.items(), key=lambda kv: -kv[1])[:8]))

    # --- 3. LCO XGB primary, save OOF preds, coin-cluster bootstrap on AUC
    X = df[bm.FEATURES].values
    y = df["y7"].astype(int).values
    groups = df["coin"].values
    oof = np.full(len(y), np.nan)
    gkf = GroupKFold(n_splits=5)
    for tr, te in gkf.split(X, y, groups):
        m = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                          subsample=0.8, colsample_bytree=0.8,
                          eval_metric="logloss", random_state=SEED)
        m.fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    np.save("ballistic-oof-xgb-y7.npy", oof)
    base_auc = roc_auc_score(y, oof)
    print(f"\nLCO XGB primary OOF AUC: {base_auc:.3f}")
    rng = np.random.default_rng(SEED)
    coins = np.array(sorted(df["coin"].unique()))
    coin_of_row = df["coin"].values
    boots = []
    for _ in range(500):
        sampled = rng.choice(coins, size=len(coins), replace=True)
        idx = np.concatenate([np.where(coin_of_row == c)[0] for c in sampled])
        try:
            boots.append(roc_auc_score(y[idx], oof[idx]))
        except ValueError:
            pass
    boots = np.array(boots)
    print(f"coin-cluster bootstrap (500 reps): mean {boots.mean():.3f}, "
          f"95% CI [{np.quantile(boots, 0.025):.3f}, {np.quantile(boots, 0.975):.3f}]")
    # how many distinct episodes sit in the top-decile of OOF scores?
    print(f"base rate y7: {y.mean():.4f}")


if __name__ == "__main__":
    main()
