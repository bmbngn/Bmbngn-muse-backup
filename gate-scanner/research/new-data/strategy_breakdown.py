#!/usr/bin/env python3
"""Track C final: V3 strategy breakdown + save OOS predictions for audit.
- Walk-forward V0/V2/V3 (5 folds, 2d embargo), save OOS preds.
- Daily portfolio returns (equal weight, >=4 coins, 0.15%/day): per-fold net
  return, concentration (share of total from top-5 days), worst/best day.
- DSR for V2 as well as V3.
"""
import json, os
import numpy as np
import pandas as pd

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
_src = open(os.path.join(ND, "incremental_test.py")).read()
_ns = {}
exec(_src.split("\npanel = ")[0], _ns)
BASE, FUND, MKT = _ns["BASE"], _ns["FUND"], _ns["MKT"]
ensemble, fit_predict = _ns["ensemble"], _ns["fit_predict"]
summarise, dsr_from_oos = _ns["summarise"], _ns["dsr_from_oos"]

panel = pd.read_csv(os.path.join(ND, "panel_daily.csv"), parse_dates=["date"]).dropna(subset=["y", "ret_next"])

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
        o = te[["date", "coin", "y", "ret_next"]].copy(); o["p"] = p; o["fold"] = b
        out.append(o)
    return pd.concat(out, ignore_index=True)

def strat_stats(oos, name):
    o = oos.copy()
    o["pos"] = np.where(o["p"] > 0.5, 1, -1)
    o["ret"] = o["pos"] * o["ret_next"] - 0.0015
    g = o.groupby(["fold", "date"])["ret"].mean().reset_index()
    tot = g["ret"].sum()
    top5 = g.nlargest(5, "ret")["ret"].sum()
    bot5 = g.nsmallest(5, "ret")["ret"].sum()
    per_fold = g.groupby("fold")["ret"].agg(["sum", "count"]).round(4).to_dict("index")
    return {"variant": name, "total_net_return_pct": round(float(tot * 100), 2),
            "n_days": int(len(g)), "top5_days_share_of_total": round(float(top5 / tot), 3) if tot != 0 else None,
            "bottom5_days_sum_pct": round(float(bot5 * 100), 2),
            "best_day_pct": round(float(g["ret"].max() * 100), 2),
            "worst_day_pct": round(float(g["ret"].min() * 100), 2),
            "per_fold_net_pct": {str(k): round(float(v["sum"]) * 100, 2) for k, v in per_fold.items()},
            "dsr": dsr_from_oos(oos, min_coins=4)}

res = {}
for name, feats in [("V0_BASE", BASE), ("V2_BASE+MKT", BASE + MKT), ("V3_BASE+FUND+MKT", BASE + FUND + MKT)]:
    oos = wf(panel, feats)
    oos.to_csv(os.path.join(ND, f"oos_{name}.csv"), index=False)
    res[name] = strat_stats(oos, name)
    print(name, json.dumps(res[name], indent=1), flush=True)

with open(os.path.join(ND, "strategy_breakdown.json"), "w") as f:
    json.dump(res, f, indent=2, default=str)
print("DONE")
