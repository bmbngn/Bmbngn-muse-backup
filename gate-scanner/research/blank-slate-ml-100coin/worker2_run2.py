"""Blank-slate Worker 2 — full rerun (fixed vectorized features).
Data ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/.
No memory, no prior reports, no other files read."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from worker2_common import (COINS, OUT, load_tf, resample, make_features,
                            eval_dir, eval_mag, hetero_stats)

results = {"method": "Fresh instance. Data ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/ (Sep 2024-Oct 2026 monthly + Nov 2026 daily). No memory, no prior reports, no other files read. Chronological 60/40 splits (gap 4 bars), closed-bar features only. Features: lagged log-returns (1,2,4,8,20 bars), |ret1|, 20-bar rolling vol, volume ratio/z vs 20-bar, taker-buy share (lag + 5-bar mean), lagged wick ratio, hour sin/cos, day-of-week. Models: LogisticRegression, XGBoost (100 trees, depth 3), rules momentum (r4>0) and mean-reversion (r1<0).",
           "universe_n": len(COINS), "coins": COINS,
           "direction_1d": {}, "direction_3d": {}, "direction_pooled": {},
           "magnitude": {}, "heterogeneity": {}}

def save():
    with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
        json.dump(results, f, indent=1, default=str)

# ---------- PART 1: direction 1d / 3d ----------
pooled = {}
for tf_name, kind in [("1d", "1d"), ("3d", "3d")]:
    X_all, y1_all, y4_all, per = [], [], [], {}
    for coin in COINS:
        df1h = load_tf(coin, "1h")
        if df1h is None or len(df1h) < 50:
            per[coin] = {"error": "no/insufficient 1h data", "n_1h": 0 if df1h is None else len(df1h)}; continue
        df = resample(df1h, kind)
        X, tgt, idx = make_features(df)
        y1 = (tgt["fut1"] > 0).astype(float); y1[np.isnan(tgt["fut1"])] = np.nan
        y4 = (tgt["fut4"] > 0).astype(float); y4[np.isnan(tgt["fut4"])] = np.nan
        per[coin] = {"n_bars": int(len(df)), "first_bar": str(df.index[0].date()), "last_bar": str(df.index[-1].date())}
        for horizon, y in [("next1", y1), ("next4", y4)]:
            per[coin][horizon] = eval_dir(X, y, frac=0.6)
            r2 = eval_dir(X, y, frac=0.7)
            per[coin][horizon+"_split70"] = {"n_test": r2.get("n_test"), "lr_auc": r2.get("lr_auc"),
                "xgb_auc": r2.get("xgb_auc"), "lr_hit": r2.get("lr_hit"), "xgb_hit": r2.get("xgb_hit"),
                "rule_mom_hit": r2.get("rule_mom_hit"), "rule_mr_hit": r2.get("rule_mr_hit"),
                "base_rate": r2.get("base_rate")}
        m = ~np.isnan(y1) & ~np.isnan(X).any(axis=1)
        X_all.append(X[m]); y1_all.append(y1[m]); y4_all.append(y4[m])
        print(f"{tf_name} {coin}: n={len(df)} done", flush=True)
    results[f"direction_{tf_name}"] = per
    Xa = np.concatenate(X_all); y1a = np.concatenate(y1_all); y4a = np.concatenate(y4_all)
    pooled[tf_name] = {}
    for horizon, y in [("next1", y1a), ("next4", y4a)]:
        pooled[tf_name][horizon] = eval_dir(Xa, y, frac=0.6)
    print(f"POOLED {tf_name} done", flush=True)
    save()
results["direction_pooled"] = pooled
save()
print("PART 1 DONE", flush=True)

# ---------- PART 2: magnitude, all TFs ----------
mag = {}
for tf in ["15", "1h", "4h", "12h", "1d", "3d"]:
    per = {}
    for coin in COINS:
        if tf in ("12h", "1d", "3d"):
            df1h = load_tf(coin, "1h")
            if df1h is None: continue
            df = resample(df1h, tf)
        else:
            df = load_tf(coin, tf)
            if df is None: continue
        X, tgt, idx = make_features(df)
        entry = {"n_bars": int(len(df))}
        for horizon, fut in [("next1", tgt["fut1"]), ("next4", tgt["fut4"])]:
            entry[horizon] = eval_mag(X, fut, tgt["vol20"], frac=0.6)
        per[coin] = entry
        print(f"mag {tf} {coin} done", flush=True)
    mag[tf] = per
    results["magnitude"] = mag
    save()
print("PART 2 DONE", flush=True)

# ---------- PART 3: heterogeneity (15m + 1h) ----------
het = {}
for coin in COINS:
    entry = {}
    for tf in ["15", "1h"]:
        df = load_tf(coin, tf)
        if df is None: entry[tf] = {"error": "no data"}; continue
        X, tgt, idx = make_features(df)
        st = hetero_stats(df, tgt["lr"])
        y1 = (tgt["fut1"] > 0).astype(float); y1[np.isnan(tgt["fut1"])] = np.nan
        st["dir_next1"] = eval_dir(X, y1, frac=0.6)
        entry[tf] = st
    het[coin] = entry
    print(f"het {coin} done", flush=True)
    results["heterogeneity"] = het
    save()
print("ALL DONE", flush=True)
