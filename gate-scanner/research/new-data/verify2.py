#!/usr/bin/env python3
"""Track C verification part 2:
 1. Day-block bootstrap CIs for V0/V2/V3 (resample DAYS, not rows: market-wide
    features make rows on the same day correlated; row-bootstrap overstates
    precision). 1000 resamples, seed 0.
 2. Spot-check feature alignment on 3 dates (F&G lag, COT value, funding).
 3. Single-feature LogReg AUCs: on-chain (BTC/ETH) + OKX OI/funding (short).
"""
import json, os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
RAW = os.path.join(ND, "raw")
_src = open(os.path.join(ND, "incremental_test.py")).read()
_ns = {}
exec(_src.split("\npanel = ")[0], _ns)
BASE, FUND, MKT, ONCHAIN = _ns["BASE"], _ns["FUND"], _ns["MKT"], _ns["ONCHAIN"]
ensemble, fit_predict = _ns["ensemble"], _ns["fit_predict"]
logreg_single = _ns["logreg_single"]
rng = np.random.default_rng(0)

panel = pd.read_csv(os.path.join(ND, "panel_daily.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
short = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
btceth = pd.read_csv(os.path.join(ND, "panel_btceth.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])

def wf(df, feats, folds=(0.5, 0.6, 0.7, 0.8, 0.9), embargo=2):
    d = df.dropna(subset=feats + ["y"]).copy()
    days = np.sort(d["date"].unique()); n = len(days); out = []
    for b in folds:
        i0 = int(n * b); i1 = min(n, i0 + max(1, int(n * 0.10)))
        if i1 <= i0: continue
        ts, te_ = days[i0], days[i1 - 1]
        tr = d[d["date"] <= ts - pd.Timedelta(days=embargo)]
        te = d[(d["date"] >= ts) & (d["date"] <= te_)]
        if len(tr) < 100 or len(te) < 20: continue
        p = fit_predict(ensemble(), tr[feats].values, tr["y"].values, te[feats].values)
        o = te[["date", "coin", "y"]].copy(); o["p"] = p; out.append(o)
    return pd.concat(out, ignore_index=True)

def dayblock_ci(oos, n=2000):
    y = oos["y"].values; p = oos["p"].values
    codes, uniq = pd.factorize(oos["date"])
    groups = [np.where(codes == k)[0] for k in range(len(uniq))]
    a = roc_auc_score(y, p)
    aucs = []
    for _ in range(n):
        idx = np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])
        if len(np.unique(y[idx])) < 2: continue
        aucs.append(roc_auc_score(y[idx], p[idx]))
    return round(float(a), 4), [round(float(np.percentile(aucs, 2.5)), 4),
                                round(float(np.percentile(aucs, 97.5)), 4)], len(uniq)

out = {}
for name, feats in [("V0_BASE", BASE), ("V2_BASE+MKT", BASE + MKT), ("V3_BASE+FUND+MKT", BASE + FUND + MKT)]:
    oos = wf(panel, feats)
    a, ci, nd = dayblock_ci(oos)
    out[name] = {"auc": a, "dayblock_ci95": ci, "n_days": nd, "n_rows": int(len(oos))}
    print(name, out[name], flush=True)

# 2. spot checks
fg = {int(r["timestamp"]): int(r["value"]) for r in json.load(open(os.path.join(RAW, "fear_greed.json")))["data"]}
for dstr in ["2025-06-15", "2026-03-10", "2026-11-20"]:
    d = pd.Timestamp(dstr)
    row = panel[(panel["date"] == d) & (panel["coin"] == "BTC")].iloc[0]
    prev = int(d.timestamp()) - 86400
    print(f"SPOT {dstr}: panel fng_lag1={row['fng_lag1']} vs api value prior day={fg.get(prev)}; "
          f"fund_mean={row['fund_mean']:.6f}; cot_hf={row['cot_hf']:.3f}", flush=True)
# COT spot: report 2026-08-25 (Tue) -> available 2026-09-01; panel 2026-09-02 cot_hf should equal that report's ratio
cot = pd.read_csv(os.path.join(RAW, "bykaranteli_cot-weekly.csv"), parse_dates=["report_date"])
r = cot[(cot["market_code"] == 133741) & (cot["report_date"] == "2026-08-25")].iloc[0]
ratio = (r["hedge_fund_long"] - r["hedge_fund_short"]) / (r["hedge_fund_long"] + r["hedge_fund_short"])
prow = panel[(panel["date"] == "2026-09-02") & (panel["coin"] == "BTC")].iloc[0]
print(f"SPOT COT: report 2026-08-25 hf_ratio={ratio:.4f} vs panel 2026-09-02 cot_hf={prow['cot_hf']:.4f}", flush=True)

# 3. singles
singles = []
for feat in ONCHAIN:
    r = logreg_single(btceth, feat)
    if r: singles.append(r); print("single-btceth", r, flush=True)
for feat in ["oi_chg1", "oi_chg7", "okx_fund"]:
    r = logreg_single(short, feat)
    if r: singles.append(r); print("single-short", r, flush=True)

with open(os.path.join(ND, "verification2_results.json"), "w") as f:
    json.dump({"dayblock": out, "singles": singles}, f, indent=2, default=str)
print("DONE")
