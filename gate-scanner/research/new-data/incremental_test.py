#!/usr/bin/env python3
"""Track C incremental test — FIXED DEFINITIONS (written before running):
- Daily panel (panel_daily.csv): 6 coins, 2024-09-01..2026-11-25, target y = next-day
  close up (midnight-UTC grid). Baseline = 9 price-only features.
- Model: harness ensemble (XGB 120/depth3/lr0.08/sub0.9 + LGBM same + LogReg
  StandardScaler/C=0.5), soft vote, seeds fixed 0.
- Walk-forward: expanding, 5 folds b in {0.5,0.6,0.7,0.8,0.9}, test = next 10% of
  DAYS; train rows must satisfy date <= test_start - 2 days (1d label purge + 1d
  embargo). Pooled AUC + 200-bootstrap CI (seed 0), accuracy vs majority baseline
  on the same OOS rows, per-coin AUC, n test rows/days.
- Variants: V0 BASE; V1 +Vision funding; V2 +market (F&G, stablecoins, COT);
  V3 +all full-window new; V2b +Coinbase premium (window ends 2026-09-10, frozen
  source); V4 BTC/ETH +CoinMetrics on-chain; V4b BTC-only +on-chain+Blockchain.com;
  V5 SHORT-WINDOW (99d) +OKX OI/funding (exploratory, 2 folds).
- Pass bar (harness): pooled purged AUC > 0.53 AND net DSR > 0 at N=50 and 200
  (0.15% round-trip/day). DSR computed from OOS preds for V0/V3/V4.
- Single-feature LogReg walk-forward AUCs reported for every new feature.
"""
import json, math, os
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
RAW = os.path.join(ND, "raw")
rng = np.random.default_rng(0)
BASE = ["ret1", "ret3", "ret7", "ret30", "ma7", "ma30", "rv1h", "dlogvol", "ret1_lag1"]
FUND = ["fund_mean", "fund_z30", "fund_chg1"]
MKT = ["fng_lag1", "fng_chg1_lag1", "fng_chg7_lag1", "stable_chg1_lag1", "stable_chg7_lag1",
       "cot_hf", "cot_inst", "cot_oi_chg"]
PREM = ["prem_btc", "prem_btc_chg1"]
ONCHAIN = ["adr_chg1_lag1", "adr_chg7_lag1", "tx_chg1_lag1", "CapMVRVCur_lag1",
           "mvrv_chg1_lag1", "netflow_usd_lag1", "splyex_chg7_lag1"]

def ensemble():
    xgb = XGBClassifier(n_estimators=120, max_depth=3, learning_rate=0.08,
                        subsample=0.9, random_state=0, eval_metric="logloss", n_jobs=1)
    lgb = LGBMClassifier(n_estimators=120, max_depth=3, learning_rate=0.08,
                         subsample=0.9, random_state=0, verbose=-1, n_jobs=1)
    lr = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500, random_state=0))
    return [xgb, lgb, lr]

def fit_predict(models, Xtr, ytr, Xte):
    ps = []
    for m in models:
        m.fit(Xtr, ytr)
        ps.append(m.predict_proba(Xte)[:, 1])
    return np.mean(ps, axis=0)

def boot_auc(y, p, n=200):
    y = np.asarray(y); p = np.asarray(p)
    if len(np.unique(y)) < 2: return float("nan"), [float("nan"), float("nan")]
    a = roc_auc_score(y, p)
    bs = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2: continue
        bs.append(roc_auc_score(y[idx], p[idx]))
    return a, [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if bs else [float("nan")] * 2

def walkforward(df, feats, folds=(0.5, 0.6, 0.7, 0.8, 0.9), models_fn=ensemble):
    """df: date, coin, y, ret_next + feats. Returns OOS frame with p, date, coin."""
    d = df.dropna(subset=feats + ["y"]).copy()
    days = np.sort(d["date"].unique())
    n = len(days)
    oos = []
    for b in folds:
        i0 = int(n * b)
        i1 = min(n, i0 + max(1, int(n * 0.10)))
        if i1 <= i0: continue
        t_start, t_end = days[i0], days[i1 - 1]
        tr = d[d["date"] <= t_start - pd.Timedelta(days=2)]
        te = d[(d["date"] >= t_start) & (d["date"] <= t_end)]
        if len(tr) < 100 or len(te) < 20: continue
        p = fit_predict(models_fn(), tr[feats].values, tr["y"].values, te[feats].values)
        o = te[["date", "coin", "y", "ret_next"]].copy()
        o["p"] = p
        oos.append(o)
    if not oos: return None
    return pd.concat(oos, ignore_index=True)

def summarise(name, oos):
    if oos is None or len(oos) == 0: return {"variant": name, "error": "no OOS rows"}
    auc, ci = boot_auc(oos["y"], oos["p"])
    acc = float((oos["p"] > 0.5).astype(int).eq(oos["y"].astype(int)).mean())
    base = float(max(oos["y"].mean(), 1 - oos["y"].mean()))
    per = {}
    for c, g in oos.groupby("coin"):
        if len(np.unique(g["y"])) == 2 and len(g) >= 50:
            per[c] = round(float(roc_auc_score(g["y"], g["p"])), 3)
    return {"variant": name, "auc": round(float(auc), 4), "ci95": [round(ci[0], 4), round(ci[1], 4)],
            "acc": round(acc, 4), "majority_base": round(base, 4),
            "n_test_rows": int(len(oos)), "n_test_days": int(oos["date"].nunique()),
            "per_coin_auc": per, "pos_rate": round(float(oos["y"].mean()), 4)}

def dsr_from_oos(oos, min_coins=4):
    """Daily ±1 strategy, 0.15% round-trip/day. DSR at N=50, 200."""
    if oos is None or len(oos) == 0: return {}
    o = oos.copy()
    o["pos"] = np.where(o["p"] > 0.5, 1, -1)
    o["ret"] = o["pos"] * o["ret_next"] - 0.0015
    g = o.groupby("date").agg(port=("ret", "mean"), n=("ret", "size")).reset_index()
    g = g[g["n"] >= min_coins]
    r = g["port"].values
    if len(r) < 30: return {"dsr_note": f"only {len(r)} strategy days"}
    mu, sd = r.mean(), r.std(ddof=1)
    if sd == 0: return {"dsr_note": "zero variance"}
    sr = mu / sd * math.sqrt(252)
    T = len(r)
    var = (1 - skew(r) * sr + (kurtosis(r) - 1) / 4 * sr ** 2) / (T - 1)
    if var <= 0: return {"dsr_note": "non-positive Sharpe variance (small T / extreme skew)"}
    out = {"strategy_days": T, "net_sharpe_ann": round(float(sr), 3),
           "net_mean_day_pct": round(float(mu * 100), 4)}
    for N in (50, 200):
        gamma = 0.5772156649
        sr0 = math.sqrt(var) * ((1 - gamma) * norm.ppf(1 - 1 / N) + gamma * norm.ppf(1 - 1 / (N * math.e)))
        out[f"dsr_N{N}"] = round(float(norm.cdf((sr - sr0) / math.sqrt(var))), 4)
    return out

def logreg_single(df, feat):
    d = df.dropna(subset=[feat, "y"]).copy()
    days = np.sort(d["date"].unique()); n = len(days); oos = []
    for b in (0.5, 0.6, 0.7, 0.8, 0.9):
        i0 = int(n * b); i1 = min(n, i0 + max(1, int(n * 0.10)))
        if i1 <= i0: continue
        t_start, t_end = days[i0], days[i1 - 1]
        tr = d[d["date"] <= t_start - pd.Timedelta(days=2)]
        te = d[(d["date"] >= t_start) & (d["date"] <= t_end)]
        if len(tr) < 100 or len(te) < 20: continue
        m = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500, random_state=0))
        m.fit(tr[[feat]].values, tr["y"].values)
        o = te[["date", "coin", "y"]].copy(); o["p"] = m.predict_proba(te[[feat]].values)[:, 1]
        oos.append(o)
    if not oos: return None
    o = pd.concat(oos, ignore_index=True)
    auc, ci = boot_auc(o["y"], o["p"])
    return {"feature": feat, "logreg_auc": round(float(auc), 4),
            "ci95": [round(ci[0], 4), round(ci[1], 4)], "n": int(len(o))}

panel = pd.read_csv(os.path.join(ND, "panel_daily.csv"), parse_dates=["date"])
panel = panel.dropna(subset=["y", "ret_next"])
print(f"panel rows {len(panel)}, dates {panel.date.min().date()}->{panel.date.max().date()}", flush=True)
results = {}

# ---- main pooled variants (full window) ----
variants = {
    "V0_BASE": BASE,
    "V1_BASE+FUND": BASE + FUND,
    "V2_BASE+MKT": BASE + MKT,
    "V3_BASE+FUND+MKT": BASE + FUND + MKT,
}
oos_store = {}
for name, feats in variants.items():
    oos = walkforward(panel, feats)
    oos_store[name] = oos
    results[name] = summarise(name, oos)
    print(name, results[name], flush=True)

# ---- V2b premium (window to 2026-09-10, source frozen) ----
prem_panel = panel[panel["date"] <= "2026-09-10"]
oos = walkforward(prem_panel, BASE + MKT + PREM)
oos_store["V2b_BASE+MKT+PREM<=2026-09-10"] = oos
results["V2b_BASE+MKT+PREM<=2026-09-10"] = summarise("V2b", oos)
print("V2b", results["V2b_BASE+MKT+PREM<=2026-09-10"], flush=True)
oos_b = walkforward(prem_panel, BASE)
results["V0b_BASE<=2026-09-10"] = summarise("V0b", oos_b)
print("V0b", results["V0b_BASE<=2026-09-10"], flush=True)

# ---- V4 on-chain (BTC/ETH) ----
btceth = pd.read_csv(os.path.join(ND, "panel_btceth.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
oos = walkforward(btceth, BASE)
results["V4a_BTCETH_BASE"] = summarise("V4a_base", oos)
print("V4a base", results["V4a_BTCETH_BASE"], flush=True)
oos = walkforward(btceth, BASE + ONCHAIN)
oos_store["V4_ONCHAIN"] = oos
results["V4b_BTCETH_BASE+ONCHAIN"] = summarise("V4b_onchain", oos)
print("V4b onchain", results["V4b_BTCETH_BASE+ONCHAIN"], flush=True)

# ---- V4b BTC-only + Blockchain.com (daily-ffill chg, lag 1d) ----
def bc_daily(fname):
    d = json.load(open(os.path.join(RAW, fname)))
    s = pd.DataFrame(d["values"]).rename(columns={"x": "ts", "y": "v"})
    s["date"] = pd.to_datetime(s["ts"], unit="s").dt.normalize()
    s = s.sort_values("date").drop_duplicates("date").set_index("date")["v"]
    s = s.reindex(pd.date_range("2024-09-01", "2026-11-26", freq="D")).ffill()
    return s
btc = btceth[btceth["coin"] == "BTC"].copy()
for fname, col in (("blockchain_n-unique-addresses.json", "bc_addr"),
                   ("blockchain_hash-rate.json", "bc_hash"),
                   ("blockchain_transactions-per-second.json", "bc_tps")):
    s = bc_daily(fname)
    chg1 = (s / s.shift(1) - 1)
    chg7 = (s / s.shift(7) - 1)
    btc[col + "_chg1_lag1"] = btc["date"].map(chg1.shift(1))
    btc[col + "_chg7_lag1"] = btc["date"].map(chg7.shift(1))
BC = ["bc_addr_chg1_lag1", "bc_addr_chg7_lag1", "bc_hash_chg1_lag1", "bc_tps_chg1_lag1"]
oos = walkforward(btc, BASE)
results["V4c_BTC_BASE"] = summarise("V4c_btc_base", oos)
print("V4c btc base", results["V4c_BTC_BASE"], flush=True)
oos = walkforward(btc, BASE + ONCHAIN + BC)
oos_store["V4d_BTC_ONCHAIN+BC"] = oos
results["V4d_BTC_BASE+ONCHAIN+BC"] = summarise("V4d_btc_onchain_bc", oos)
print("V4d btc onchain+bc", results["V4d_BTC_BASE+ONCHAIN+BC"], flush=True)

# ---- V5 short window: OKX OI + funding (99 days, exploratory) ----
short = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
print(f"short rows {len(short)}, dates {short.date.min().date()}->{short.date.max().date()}", flush=True)
oos = walkforward(short, BASE, folds=(0.5, 0.67))
results["V5a_SHORT_BASE"] = summarise("V5a_short_base", oos)
print("V5a", results["V5a_SHORT_BASE"], flush=True)
oos = walkforward(short, BASE + ["oi_chg1", "oi_chg7", "okx_fund"])
oos_store["V5_SHORT_OI"] = oos
results["V5b_SHORT_BASE+OI+FUND"] = summarise("V5b_short_oi", oos)
print("V5b", results["V5b_SHORT_BASE+OI+FUND"], flush=True)

# ---- DSR for the headline variants ----
for key, minc in (("V0_BASE", 4), ("V3_BASE+FUND+MKT", 4), ("V4b_BTCETH_BASE+ONCHAIN", 2)):
    if key in oos_store and oos_store[key] is not None:
        results[key]["dsr"] = dsr_from_oos(oos_store[key], min_coins=minc)
        print(key, "DSR:", results[key]["dsr"], flush=True)

# ---- single-feature LogReg AUCs (pooled, full window) ----
singles = []
for feat in FUND + MKT + PREM:
    r = logreg_single(panel, feat)
    if r: singles.append(r); print("single", r, flush=True)
for feat in ONCHAIN:
    r = logreg_single(btceth, feat)
    if r: singles.append(r); print("single-btceth", r, flush=True)
short_s = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
for feat in ["oi_chg1", "oi_chg7", "okx_fund"]:
    r = logreg_single(short_s, feat)
    if r: singles.append(r); print("single-short", r, flush=True)

with open(os.path.join(ND, "incremental_results.json"), "w") as f:
    json.dump({"results": results, "singles": singles}, f, indent=2, default=str)
print("DONE")
