#!/usr/bin/env python3
"""Phase 3 Job 1(b) supplement: per-fold Gate AUCs + lagged-model fresh/pending days."""
import json, os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

BASE = os.path.expanduser("~/workspace/gate-scanner/research")
ND = os.path.join(BASE, "new-data")
OUT = os.path.join(BASE, "phase3/okx-oi")
HAR = os.path.join(BASE, "har-rv")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]

def lr_model():
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500, random_state=0))

def wf_folds(df, feat, folds=(0.5, 0.6, 0.7, 0.8, 0.9)):
    d = df.dropna(subset=[feat, "y"]).copy()
    days = np.sort(d["date"].unique()); n = len(days); out = []
    for b in folds:
        i0 = int(n * b); i1 = min(n, i0 + max(1, int(n * 0.10)))
        if i1 <= i0: continue
        t_start, t_end = days[i0], days[i1 - 1]
        tr = d[d["date"] <= t_start - pd.Timedelta(days=2)]
        te = d[(d["date"] >= t_start) & (d["date"] <= t_end)]
        if len(tr) < 100 or len(te) < 20: continue
        m = lr_model(); m.fit(tr[[feat]].values, tr["y"].values)
        o = te[["date", "coin", "y"]].copy()
        o["p"] = m.predict_proba(te[[feat]].values)[:, 1]
        o["fold"] = b
        out.append(o)
    return pd.concat(out, ignore_index=True) if out else None

# rebuild Gate panel (same as main script)
gate_frames = []
for c in COINS:
    d = json.load(open(os.path.join(OUT, "raw", f"gate_oi_1d_{c}.json")))
    g = pd.DataFrame(d)[["time", "open_interest_usd"]]
    g["date"] = pd.to_datetime(g["time"], unit="s").dt.normalize()
    g["coin"] = c
    g = g.drop_duplicates("date").sort_values("date")
    g["oi_chg1_gate"] = g["open_interest_usd"] / g["open_interest_usd"].shift(1) - 1
    gate_frames.append(g[["date", "coin", "oi_chg1_gate"]])
gate = pd.concat(gate_frames, ignore_index=True)
price_frames = []
for c in COINS:
    d = pd.read_csv(os.path.join(HAR, f"daily_{c}.csv"), parse_dates=["date"])[["date", "close"]]
    d["coin"] = c
    price_frames.append(d)
prices = pd.concat(price_frames, ignore_index=True)
vis26 = pd.DataFrame({"date": pd.to_datetime(["2026-11-26"] * 6), "coin": COINS,
                      "close": [60577.18, 1689.85, 554.21, 3.48e-06, 71.03, 9.278]})
prices = pd.concat([prices, vis26], ignore_index=True).sort_values(["coin", "date"])
prices["close_next"] = prices.groupby("coin")["close"].shift(-1)
prices["y"] = (prices["close_next"] > prices["close"]).astype(float)
gpanel = prices.merge(gate, on=["date", "coin"], how="inner").dropna(subset=["y"])

oos = wf_folds(gpanel, "oi_chg1_gate")
print("GATE LONG per-fold AUC:")
fold_rows = []
for b, g in oos.groupby("fold"):
    a = roc_auc_score(g["y"], g["p"])
    fold_rows.append({"fold": b, "test_range": [str(g["date"].min().date()), str(g["date"].max().date())],
                      "n_days": int(g["date"].nunique()), "n_rows": int(len(g)), "auc": round(float(a), 4)})
    print(f"  fold {b}: {g['date'].min().date()}->{g['date'].max().date()} "
          f"n={len(g)} rows/{g['date'].nunique()} days AUC={a:.4f}")

gwin = gpanel[(gpanel["date"] >= "2026-08-19") & (gpanel["date"] <= "2026-11-24")].copy()
oosw = wf_folds(gwin, "oi_chg1_gate")
print("GATE SAME-WINDOW per-fold AUC:")
fold_rows_w = []
for b, g in oosw.groupby("fold"):
    a = roc_auc_score(g["y"], g["p"])
    fold_rows_w.append({"fold": b, "test_range": [str(g["date"].min().date()), str(g["date"].max().date())],
                        "n_days": int(g["date"].nunique()), "n_rows": int(len(g)), "auc": round(float(a), 4)})
    print(f"  fold {b}: {g['date'].min().date()}->{g['date'].max().date()} "
          f"n={len(g)} rows/{g['date'].nunique()} days AUC={a:.4f}")

# Lagged OKX model: fit on first-fold train, predict fresh 11-25 + pending 11-26
short = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"])
s = short.dropna(subset=["y", "ret_next"]).sort_values(["coin", "date"]).copy()
s["oi_chg1_lag1"] = s.groupby("coin")["oi_chg1"].shift(1)
days = np.sort(s["date"].unique()); n = len(days)
t_start = days[int(n * 0.5)]
train = s[(s["date"] <= t_start - pd.Timedelta(days=2))].dropna(subset=["oi_chg1_lag1", "y"])
ml = lr_model(); ml.fit(train[["oi_chg1_lag1"]].values, train["y"].values)
sc, lr = ml.steps[0][1], ml.steps[1][1]
print(f"lagged-model fit: coef={lr.coef_[0][0]:.4f} intercept={lr.intercept_[0]:.4f} "
      f"(vs leaky-model coef +0.485)")
fresh = short[short["date"] == "2026-11-25"][["coin", "oi_chg1"]].copy()
fresh["oi_chg1_lag1"] = fresh["oi_chg1"]  # lagged feature for 11-25 = original oi_chg1 at 11-24
# NOTE: lagged feature for date t is oi_chg1(t-1); compute properly from panel:
full = short.sort_values(["coin", "date"]).copy()
full["oi_chg1_lag1"] = full.groupby("coin")["oi_chg1"].shift(1)
f25 = full[full["date"] == "2026-11-25"][["coin", "oi_chg1_lag1"]].copy()
f25["p_lagged"] = ml.predict_proba(f25[["oi_chg1_lag1"]].values)[:, 1]
vis_close26 = {"BTC": 60577.18, "ETH": 1689.85, "BNB": 554.21, "PEPE": 3.48e-06, "SOL": 71.03, "LINK": 9.278}
cl25 = short[short["date"] == "2026-11-25"].set_index("coin")["close"]
f25["y_fresh"] = [1 if vis_close26[c] > cl25[c] else 0 for c in f25["coin"]]
f25["position"] = np.where(f25["p_lagged"] >= 0.60, "LONG", np.where(f25["p_lagged"] <= 0.40, "SHORT", "NONE"))
print("LAGGED model on fresh day 2026-11-25:")
print(f25.to_string(index=False))
# pending 11-26 with lagged model: lagged feature = oi_chg1(11-25) from panel
f26 = full[full["date"] == "2026-11-25"][["coin", "oi_chg1"]].rename(columns={"oi_chg1": "oi_chg1_lag1"}).copy()
f26["p_lagged"] = ml.predict_proba(f26[["oi_chg1_lag1"]].values)[:, 1]
f26["position"] = np.where(f26["p_lagged"] >= 0.60, "LONG", np.where(f26["p_lagged"] <= 0.40, "SHORT", "NONE"))
print("LAGGED model pending 2026-11-26 (lagged feature = oi_chg1 of 11-25):")
print(f26.to_string(index=False))

supp = {"gate_long_per_fold": fold_rows, "gate_same_window_per_fold": fold_rows_w,
        "lagged_model_coef": float(lr.coef_[0][0]), "lagged_model_intercept": float(lr.intercept_[0]),
        "lagged_fresh_2026_11_25": f25.to_dict("records"),
        "lagged_pending_2026_11_26": f26.to_dict("records")}
with open(os.path.join(OUT, "okx_oi_supplement.json"), "w") as f:
    json.dump(supp, f, indent=2, default=str)
print("DONE")
