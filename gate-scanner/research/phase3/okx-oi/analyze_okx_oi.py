#!/usr/bin/env python3
"""Phase 3 Job 1(b) — OKX OI validation.
1. Reproduce the original single-feature LogReg fit (coef check) + fresh-day test.
2. Split-robustness on the ~100d OKX window (both directions).
3. Leakage diagnosis: lagged (leakage-free) oi_chg1, same walk-forward protocol.
4. Gate long-window test: Gate 1d OI (1000d, timing verified end-of-day UTC)
   with the leakage-free construction, same LogReg protocol.
Protocol mirrors Track C incremental_test.py logreg_single: StandardScaler +
LogReg(C=0.5, max_iter=500, seed 0); expanding folds b in {0.5..0.9}, test =
next 10% of days; train rows date <= test_start - 2d. Bootstrap CIs: row (200,
seed 0) + day-block (500, seed 0).
"""
import json, os, zipfile, io, urllib.request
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
rng = np.random.default_rng(0)
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]

def boot_auc(y, p, n=200):
    y = np.asarray(y); p = np.asarray(p)
    a = roc_auc_score(y, p)
    bs = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2: continue
        bs.append(roc_auc_score(y[idx], p[idx]))
    return a, [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if bs else [np.nan] * 2

def dayblock_auc(df_oos, n=500):
    """df_oos: date, y, p. Resample days."""
    days = np.sort(df_oos["date"].unique())
    a = roc_auc_score(df_oos["y"], df_oos["p"])
    bs = []
    r2 = np.random.default_rng(0)
    for _ in range(n):
        samp = r2.choice(days, size=len(days), replace=True)
        yy, pp = [], []
        for d in samp:
            g = df_oos[df_oos["date"] == d]
            yy.extend(g["y"].tolist()); pp.extend(g["p"].tolist())
        if len(set(yy)) < 2: continue
        bs.append(roc_auc_score(yy, pp))
    return a, [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if bs else [np.nan] * 2

def lr_model():
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500, random_state=0))

def walkforward_single(df, feat, folds=(0.5, 0.6, 0.7, 0.8, 0.9)):
    d = df.dropna(subset=[feat, "y"]).copy()
    days = np.sort(d["date"].unique()); n = len(days); oos = []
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
        oos.append(o)
    return pd.concat(oos, ignore_index=True) if oos else None

def summarise_oos(oos, label):
    auc, ci = boot_auc(oos["y"], oos["p"])
    _, dci = dayblock_auc(oos)
    acc = float(((oos["p"] > 0.5).astype(int) == oos["y"].astype(int)).mean())
    base = float(max(oos["y"].mean(), 1 - oos["y"].mean()))
    per = {}
    for c, g in oos.groupby("coin"):
        if len(np.unique(g["y"])) == 2 and len(g) >= 50:
            per[c] = round(float(roc_auc_score(g["y"], g["p"])), 3)
    tr = oos[(oos["p"] >= 0.60) | (oos["p"] <= 0.40)].copy()
    tr["hit"] = np.where(tr["p"] >= 0.60, tr["y"] == 1, tr["y"] == 0)
    return {"label": label, "auc": round(float(auc), 4), "ci95_row": [round(ci[0], 4), round(ci[1], 4)],
            "ci95_dayblock": [round(dci[0], 4), round(dci[1], 4)],
            "acc": round(acc, 4), "majority_base": round(base, 4),
            "n_test_rows": int(len(oos)), "n_test_days": int(oos["date"].nunique()),
            "per_coin_auc": per, "pos_rate": round(float(oos["y"].mean()), 4),
            "rule_trades": int(len(tr)),
            "rule_hit_rate": round(float(tr["hit"].mean()), 4) if len(tr) else None,
            "rule_longs": int((tr["p"] >= 0.60).sum()), "rule_shorts": int((tr["p"] <= 0.40).sum())}

results = {}

# ------------------------------------------------------------------ original panel
short = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"])
s = short.dropna(subset=["y", "ret_next"]).copy()
print(f"OKX short panel: {len(s)} rows, {s.date.nunique()} days "
      f"{s.date.min().date()}->{s.date.max().date()}", flush=True)

# --- reproduce original single-feature result (sanity: expect AUC 0.627) ---
oos_orig = walkforward_single(s, "oi_chg1")
results["repro_single_oi_chg1"] = summarise_oos(oos_orig, "repro: logreg_single oi_chg1")
print("REPRO", results["repro_single_oi_chg1"], flush=True)

# --- reproduce the ORIGINAL fitted model: first fold train (fit 19 Aug - ~5 Oct) ---
days = np.sort(s["date"].unique()); n = len(days)
t_start = days[int(n * 0.5)]
train = s[s["date"] <= t_start - pd.Timedelta(days=2)].dropna(subset=["oi_chg1", "y"])
print(f"first-fold train: {train.date.min().date()}->{train.date.max().date()} "
      f"n={len(train)} rows, test_start={pd.Timestamp(t_start).date()}", flush=True)
m0 = lr_model(); m0.fit(train[["oi_chg1"]].values, train["y"].values)
sc, lr = m0.steps[0][1], m0.steps[1][1]
orig = {"train_range": [str(train.date.min().date()), str(train.date.max().date())],
        "n_train_rows": int(len(train)), "test_start": str(pd.Timestamp(t_start).date()),
        "scaler_mean": float(sc.mean_[0]), "scaler_scale": float(sc.scale_[0]),
        "coef_standardised": float(lr.coef_[0][0]), "intercept": float(lr.intercept_[0])}
results["original_fit"] = orig
print("ORIGINAL FIT", orig, flush=True)

# ------------------------------------------------------------------ fresh-day test
# Labels for 2026-11-25 from Binance Vision daily closes 11-26 (verified == har-rv
# construction: 11-25 closes match har-rv exactly for all 6 coins).
vis_close26 = {"BTC": 60577.18, "ETH": 1689.85, "BNB": 554.21,
               "PEPE": 3.48e-06, "SOL": 71.03, "LINK": 9.278}
fresh = short[short["date"] == "2026-11-25"][["date", "coin", "oi_chg1", "close"]].copy()
fresh["p"] = m0.predict_proba(fresh[["oi_chg1"]].values)[:, 1]
fresh["y_fresh"] = [1 if vis_close26[c] > cl else 0 for c, cl in zip(fresh["coin"], fresh["close"])]
fresh["ret_next"] = [vis_close26[c] / cl - 1 for c, cl in zip(fresh["coin"], fresh["close"])]
fresh["position"] = np.where(fresh["p"] >= 0.60, "LONG", np.where(fresh["p"] <= 0.40, "SHORT", "NONE"))
fresh["hit"] = np.where(fresh["position"] == "LONG", fresh["y_fresh"] == 1,
                        np.where(fresh["position"] == "SHORT", fresh["y_fresh"] == 0, np.nan))
print(fresh[["coin", "oi_chg1", "p", "position", "y_fresh", "ret_next"]].to_string(index=False), flush=True)
results["fresh_day_2026_11_25"] = {
    "n_rows": int(len(fresh)), "n_days": 1,
    "per_coin": [{k: (round(v, 6) if isinstance(v, float) else v)
                  for k, v in r.items()} for r in fresh[["coin", "oi_chg1", "p", "position", "y_fresh", "ret_next"]].to_dict("records")],
    "trades": int((fresh["position"] != "NONE").sum()),
    "hits": int(fresh["hit"].sum(skipna=True)) if (fresh["position"] != "NONE").any() else 0,
    "note": "label = Binance Vision 2026-11-26 close vs 2026-11-25 close (same construction as har-rv; 11-25 closes verified equal to har-rv for all 6 coins)"}

# --- pending 2026-11-26 predictions (label needs 2026-11-27 close, not yet available) ---
oi26 = {}
for c in COINS:
    d = json.load(open(os.path.join(OUT, "raw", f"okx_oi_fresh_{c}.json")))
    od = pd.DataFrame(d, columns=["ts", "oi", "oi_ccy", "oi_usd"])
    od["date"] = pd.to_datetime(od["ts"].astype(int), unit="ms").dt.normalize()
    od["oi_usd"] = od["oi_usd"].astype(float)
    od = od.drop_duplicates("date").sort_values("date")
    od["oi_chg1"] = od["oi_usd"] / od["oi_usd"].shift(1) - 1
    oi26[c] = float(od.loc[od["date"] == "2026-11-26", "oi_chg1"].iloc[0])
pend = pd.DataFrame({"coin": COINS, "oi_chg1": [oi26[c] for c in COINS]})
pend["p"] = m0.predict_proba(pend[["oi_chg1"]].values)[:, 1]
pend["position"] = np.where(pend["p"] >= 0.60, "LONG", np.where(pend["p"] <= 0.40, "SHORT", "NONE"))
print("PENDING 2026-11-26 predictions (label = 2026-11-27 close, unavailable until 28 Nov):")
print(pend.to_string(index=False), flush=True)
results["pending_day_2026_11_26"] = {
    "n_rows": 6, "n_days": 1, "label_status": "pending — needs 2026-11-27 close",
    "per_coin": [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()}
                 for r in pend.to_dict("records")]}

# ------------------------------------------------------------------ split robustness
mid = days[n // 2]
first = s[s["date"] <= days[n // 2 - 1]]   # first half of days
second = s[s["date"] >= days[n // 2]]      # second half
print(f"split at {pd.Timestamp(days[n//2]).date()}: first {len(first)} rows "
      f"({first.date.min().date()}->{first.date.max().date()}), second {len(second)} rows "
      f"({second.date.min().date()}->{second.date.max().date()})", flush=True)
# A: fit first half, test second half (train ends >=2d before test start)
trA = first[first["date"] <= second["date"].min() - pd.Timedelta(days=2)].dropna(subset=["oi_chg1", "y"])
mA = lr_model(); mA.fit(trA[["oi_chg1"]].values, trA["y"].values)
oA = second.dropna(subset=["oi_chg1"])[["date", "coin", "y"]].copy()
oA["p"] = mA.predict_proba(second.dropna(subset=["oi_chg1"])[["oi_chg1"]].values)[:, 1]
results["split_fit_first_test_second"] = summarise_oos(oA, "fit 1st half -> test 2nd half")
print("SPLIT A", results["split_fit_first_test_second"], flush=True)
# B: fit second half, test first half (train starts >=2d after test end)
trB = second[second["date"] >= first["date"].max() + pd.Timedelta(days=2)].dropna(subset=["oi_chg1", "y"])
mB = lr_model(); mB.fit(trB[["oi_chg1"]].values, trB["y"].values)
oB = first.dropna(subset=["oi_chg1"])[["date", "coin", "y"]].copy()
oB["p"] = mB.predict_proba(first.dropna(subset=["oi_chg1"])[["oi_chg1"]].values)[:, 1]
results["split_fit_second_test_first"] = summarise_oos(oB, "fit 2nd half -> test 1st half")
print("SPLIT B", results["split_fit_second_test_first"], flush=True)

# ------------------------------------------------------------------ leakage diagnosis
# Lagged feature: feature for date t = original oi_chg1 at t-1 (uses OI only up to
# 16:00 UTC on day t, i.e. 8h BEFORE the label window [00:00 t+1, 00:00 t+2] starts).
s_lag = s.sort_values(["coin", "date"]).copy()
s_lag["oi_chg1_lag1"] = s_lag.groupby("coin")["oi_chg1"].shift(1)
oos_lag = walkforward_single(s_lag, "oi_chg1_lag1")
results["lagged_oi_chg1_walkforward"] = summarise_oos(oos_lag, "oi_chg1 lagged 1d (leakage-free)")
print("LAGGED", results["lagged_oi_chg1_walkforward"], flush=True)
# Lagged split robustness too
s_lag_f = s_lag[s_lag["date"] <= days[n // 2 - 1]]; s_lag_s = s_lag[s_lag["date"] >= days[n // 2]]
trA2 = s_lag_f[s_lag_f["date"] <= s_lag_s["date"].min() - pd.Timedelta(days=2)].dropna(subset=["oi_chg1_lag1"])
mA2 = lr_model(); mA2.fit(trA2[["oi_chg1_lag1"]].values, trA2["y"].values)
oA2 = s_lag_s.dropna(subset=["oi_chg1_lag1"])[["date", "coin", "y"]].copy()
oA2["p"] = mA2.predict_proba(s_lag_s.dropna(subset=["oi_chg1_lag1"])[["oi_chg1_lag1"]].values)[:, 1]
results["lagged_split_fit_first_test_second"] = summarise_oos(oA2, "lagged: fit 1st -> test 2nd")
print("LAGGED SPLIT A", results["lagged_split_fit_first_test_second"], flush=True)

# ------------------------------------------------------------------ Gate long-window test
gate_frames = []
for c in COINS:
    d = json.load(open(os.path.join(OUT, "raw", f"gate_oi_1d_{c}.json")))
    g = pd.DataFrame(d)[["time", "open_interest_usd"]].rename(columns={"time": "ts"})
    g["date"] = pd.to_datetime(g["ts"], unit="s").dt.normalize()
    g["coin"] = c
    g = g.drop_duplicates("date").sort_values("date")
    # Verified: 1d row dated D == 5m row D 23:55 == OI at end of day D (00:00 UTC D+1).
    # So chg(D) = row(D)/row(D-1)-1 measures the OI change over day D, known exactly
    # at the prediction time for panel row D (00:00 UTC D+1). Leakage-free.
    g["oi_chg1_gate"] = g["open_interest_usd"] / g["open_interest_usd"].shift(1) - 1
    gate_frames.append(g[["date", "coin", "open_interest_usd", "oi_chg1_gate"]])
gate = pd.concat(gate_frames, ignore_index=True)
print("Gate OI rows:", len(gate), "per coin:", gate.groupby("coin").size().to_dict(),
      "gaps:", int(gate.groupby("coin")["date"].apply(lambda x: (x.diff().dt.days > 1).sum()).sum()), flush=True)

# Labels: har-rv daily closes 2024-09-01..2026-11-25 + Vision 2026-11-26 closes.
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
prices["ret_next"] = prices["close_next"] / prices["close"] - 1
gpanel = prices.merge(gate, on=["date", "coin"], how="inner").dropna(subset=["y"])
print(f"Gate panel: {len(gpanel)} rows, {gpanel.date.nunique()} days "
      f"{gpanel.date.min().date()}->{gpanel.date.max().date()}", flush=True)
oos_gate = walkforward_single(gpanel, "oi_chg1_gate")
results["gate_long_window"] = summarise_oos(oos_gate, "Gate OI chg1, leakage-free, 2024-09-01..2026-11-25")
print("GATE LONG", results["gate_long_window"], flush=True)
# Gate on the same window as the OKX test (head-to-head, same dates)
gwin = gpanel[(gpanel["date"] >= "2026-08-19") & (gpanel["date"] <= "2026-11-24")].copy()
oos_gate_win = walkforward_single(gwin, "oi_chg1_gate", folds=(0.5, 0.6, 0.7, 0.8, 0.9))
if oos_gate_win is not None:
    results["gate_same_window_as_okx"] = summarise_oos(oos_gate_win, "Gate OI chg1, OKX window only")
    print("GATE SAME WINDOW", results["gate_same_window_as_okx"], flush=True)
# Correlation Gate chg vs OKX chg (leaky) and vs OKX lagged chg, overlapping window
ov = s[["date", "coin", "oi_chg1"]].merge(
    gpanel[["date", "coin", "oi_chg1_gate"]], on=["date", "coin"], how="inner")
ov = ov.merge(s_lag[["date", "coin", "oi_chg1_lag1"]], on=["date", "coin"], how="left")
results["venue_correlation_overlap"] = {
    "n_rows": int(len(ov)),
    "corr_gate_vs_okx_leaky": round(float(ov["oi_chg1_gate"].corr(ov["oi_chg1"])), 4),
    "corr_gate_vs_okx_lagged": round(float(ov["oi_chg1_gate"].corr(ov["oi_chg1_lag1"])), 4),
    "corr_okx_leaky_vs_okx_lagged": round(float(ov["oi_chg1"].corr(ov["oi_chg1_lag1"])), 4)}
print("VENUE CORR", results["venue_correlation_overlap"], flush=True)

with open(os.path.join(OUT, "okx_oi_results.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)
print("DONE — results written to", os.path.join(OUT, "okx_oi_results.json"), flush=True)
