"""Corrected POOLED direction 1d/3d: split EACH coin chronologically 60/40 first,
then concatenate train parts and test parts (the first run split the concatenated
coin-major array by row index, which put whole coins in train vs test)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from worker2_common import COINS, OUT, load_tf, resample, make_features, eval_dir

out = {}
for tf_name, kind in [("1d", "1d"), ("3d", "3d")]:
    for horizon, hidx in [("next1", "fut1"), ("next4", "fut4")]:
        Xtr_l, ytr_l, Xte_l, yte_l = [], [], [], []
        for coin in COINS:
            df1h = load_tf(coin, "1h")
            if df1h is None or len(df1h) < 50: continue
            df = resample(df1h, kind)
            X, tgt, idx = make_features(df)
            y = (tgt[hidx] > 0).astype(float); y[np.isnan(tgt[hidx])] = np.nan
            m = ~np.isnan(y) & ~np.isnan(X).any(axis=1)
            X, y = X[m], y[m]
            n = len(y); cut = int(n*0.6)
            Xtr_l.append(X[:max(0, cut-4)]); ytr_l.append(y[:max(0, cut-4)])
            Xte_l.append(X[cut:]); yte_l.append(y[cut:])
        Xtr = np.concatenate(Xtr_l); ytr = np.concatenate(ytr_l)
        Xte = np.concatenate(Xte_l); yte = np.concatenate(yte_l)
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        from sklearn.pipeline import make_pipeline
        from sklearn.metrics import roc_auc_score
        import xgboost as xgb
        res = {"n_train": int(len(ytr)), "n_test": int(len(yte)),
               "base_rate": float(max(yte.mean(), 1-yte.mean())), "up_rate_test": float(yte.mean())}
        mod = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
        mod.fit(Xtr, ytr); p = mod.predict_proba(Xte)[:, 1]
        res["lr_auc"] = float(roc_auc_score(yte, p)); res["lr_hit"] = float(((p > 0.5) == yte).mean())
        mod = xgb.XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05,
                                subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
        mod.fit(Xtr, ytr); p = mod.predict_proba(Xte)[:, 1]
        res["xgb_auc"] = float(roc_auc_score(yte, p)); res["xgb_hit"] = float(((p > 0.5) == yte).mean())
        res["rule_mom_hit"] = float(((Xte[:, 3] > 0) == yte).mean())
        res["rule_mr_hit"] = float(((Xte[:, 0] < 0) == yte).mean())
        res["rule_mom_auc"] = float(roc_auc_score(yte, Xte[:, 3]))
        res["rule_mr_auc"] = float(roc_auc_score(yte, -Xte[:, 0]))
        out.setdefault(tf_name, {})[horizon] = res
        print(tf_name, horizon, res, flush=True)

d = json.load(open(os.path.join(OUT, "worker2_longtf_magnitude.json")))
d["direction_pooled_corrected"] = out
d["direction_pooled_note"] = ("First-run pooled numbers were WRONG: eval split the concatenated coin-major array by row index, so train held whole coins and test held other whole coins (a cross-coin split, not chronological). direction_pooled_corrected splits each coin 60/40 chronologically first, then concatenates. The original direction_pooled entry is retained for audit but must NOT be cited.")
with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
    json.dump(d, f, indent=1, default=str)
print("SAVED corrected pooled", flush=True)
