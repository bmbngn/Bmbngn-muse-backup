#!/usr/bin/env python3
"""Track C verification of the V2/V3 surprise (AUC 0.516 -> 0.560, DSR 1.0).
Before believing it, run:
 1. Per-fold AUCs for V0 / V2 / V3 (is the gain in all folds or one regime?).
 2. Ablation: BASE + each MKT component alone (F&G / stable / COT).
 3. Strict embargo: same variants with train ending 8 days before test start
    (purges slow market-wide features' same-week overlap).
 4. Placebo: MKT features shuffled within train only (link broken) -> expect ~V0.
 5. V5a/V5b on identical 5-fold protocol.
 6. Single-feature LogReg for on-chain features + okx_fund (short panel).
"""
import json, os
import numpy as np
import pandas as pd
# Load only the helper definitions from incremental_test.py (its main body is
# unguarded, so importing the module would re-run the whole test).
_src = open(os.path.join(os.path.expanduser("~/workspace/gate-scanner/research/new-data"),
                         "incremental_test.py")).read()
_ns = {}
exec(_src.split("\npanel = ")[0], _ns)
BASE, FUND, MKT, PREM, ONCHAIN = _ns["BASE"], _ns["FUND"], _ns["MKT"], _ns["PREM"], _ns["ONCHAIN"]
ensemble, fit_predict = _ns["ensemble"], _ns["fit_predict"]
boot_auc, summarise = _ns["boot_auc"], _ns["summarise"]
dsr_from_oos, logreg_single = _ns["dsr_from_oos"], _ns["logreg_single"]

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
panel = pd.read_csv(os.path.join(ND, "panel_daily.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
short = pd.read_csv(os.path.join(ND, "panel_short.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])
btceth = pd.read_csv(os.path.join(ND, "panel_btceth.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])

def walkforward_folds(df, feats, folds, embargo_days=2, shuffle_feats=None, seed=0):
    d = df.dropna(subset=feats + ["y"]).copy()
    days = np.sort(d["date"].unique()); n = len(days)
    rows = []
    for b in folds:
        i0 = int(n * b); i1 = min(n, i0 + max(1, int(n * 0.10)))
        if i1 <= i0: continue
        t_start, t_end = days[i0], days[i1 - 1]
        tr = d[d["date"] <= t_start - pd.Timedelta(days=embargo_days)].copy()
        te = d[(d["date"] >= t_start) & (d["date"] <= t_end)]
        if len(tr) < 100 or len(te) < 20: continue
        if shuffle_feats:
            r = np.random.default_rng(seed)
            for f in shuffle_feats:
                tr[f] = r.permutation(tr[f].values)
        p = fit_predict(ensemble(), tr[feats].values, tr["y"].values, te[feats].values)
        o = te[["date", "coin", "y", "ret_next"]].copy(); o["p"] = p; o["fold"] = b
        rows.append(o)
    return pd.concat(rows, ignore_index=True) if rows else None

def per_fold(oos):
    out = {}
    for b, g in oos.groupby("fold"):
        a, ci = boot_auc(g["y"], g["p"], n=200)
        out[str(b)] = {"auc": round(float(a), 3), "ci95": [round(ci[0], 3), round(ci[1], 3)],
                       "n": int(len(g)), "days": f"{g.date.min().date()}->{g.date.max().date()}"}
    return out

F = (0.5, 0.6, 0.7, 0.8, 0.9)
res = {}
for name, feats in [("V0_BASE", BASE), ("V2_BASE+MKT", BASE + MKT), ("V3_BASE+FUND+MKT", BASE + FUND + MKT)]:
    oos = walkforward_folds(panel, feats, F)
    res[name] = {"pooled": summarise(name, oos), "per_fold": per_fold(oos)}
    print(name, res[name]["pooled"], flush=True)
    print("  folds:", res[name]["per_fold"], flush=True)

# ablation: one MKT component at a time
FG = ["fng_lag1", "fng_chg1_lag1", "fng_chg7_lag1"]
ST = ["stable_chg1_lag1", "stable_chg7_lag1"]
COT = ["cot_hf", "cot_inst", "cot_oi_chg"]
for name, feats in [("ABL_FG", BASE + FG), ("ABL_STABLE", BASE + ST), ("ABL_COT", BASE + COT)]:
    oos = walkforward_folds(panel, feats, F)
    res[name] = {"pooled": summarise(name, oos), "per_fold": per_fold(oos)}
    print(name, res[name]["pooled"], flush=True)

# strict 8-day embargo
for name, feats in [("EMB8_V0", BASE), ("EMB8_V2", BASE + MKT), ("EMB8_V3", BASE + FUND + MKT)]:
    oos = walkforward_folds(panel, feats, F, embargo_days=8)
    res[name] = {"pooled": summarise(name, oos)}
    print(name, res[name]["pooled"], flush=True)

# placebo: shuffle MKT features inside train only
oos = walkforward_folds(panel, BASE + MKT, F, shuffle_feats=MKT, seed=1)
res["PLACEBO_V2_shuffledMKT"] = {"pooled": summarise("placebo", oos)}
print("PLACEBO", res["PLACEBO_V2_shuffledMKT"]["pooled"], flush=True)

# V5 same protocol (5 folds) for base and OI
for name, feats in [("V5a_SHORT_BASE_5f", BASE), ("V5b_SHORT_BASE+OI+FUND_5f", BASE + ["oi_chg1", "oi_chg7", "okx_fund"])]:
    oos = walkforward_folds(short, feats, F)
    res[name] = {"pooled": summarise(name, oos)}
    print(name, res[name]["pooled"], flush=True)
    if "OI" in name:
        try:
            print("  DSR:", dsr_from_oos(oos, min_coins=4), flush=True)
        except Exception as e:
            print("  DSR skipped (T too small / non-positive variance):", e, flush=True)

# singles: on-chain + okx_fund on short panel
singles = []
for feat in ONCHAIN:
    r = logreg_single(btceth, feat)
    if r: singles.append(r); print("single-btceth", r, flush=True)
for feat in ["oi_chg1", "oi_chg7", "okx_fund"]:
    r = logreg_single(short, feat)
    if r: singles.append(r); print("single-short", r, flush=True)

with open(os.path.join(ND, "verification_results.json"), "w") as f:
    json.dump({"results": res, "singles": singles}, f, indent=2, default=str)
print("DONE")
