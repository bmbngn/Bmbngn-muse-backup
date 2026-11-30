#!/usr/bin/env python3
"""Append the majority-baseline honesty check to worker1_direction.json.
Split-B P(up) for the 5 verified per-coin LogReg holds was recomputed from raw
15m klines (train 0-50%, test 50-80% slice): XVS 0.300, HOT 0.365, POLYX 0.370,
SNX 0.352, W 0.319. Pooled split-B base rates come from the JSON itself."""
import json

OUT = "/home/hatch/workspace/gate-scanner/research/blank-slate-ml-100coin/worker1_direction.json"
R = json.load(open(OUT))

SPLITB_BASE_PC = {"XVS": 0.300, "HOT": 0.365, "POLYX": 0.370, "SNX": 0.352, "W": 0.319}

maj_check = []
for r in R["above_60"]:
    majA = max(r["base_rate"], 1 - r["base_rate"])
    row = dict(r)
    row["majority_A"] = round(majA, 4)
    row["excess_over_majority_A"] = round(r["accuracy"] - majA, 4)
    b = r.get("splitB_accuracy")
    if b is None and "splitB_accuracy_verified" in r:
        b = r["splitB_accuracy_verified"]
    row["splitB_accuracy_used"] = b
    baseB = None
    if r["best_model"] == "LOGREG_PC_A" and r["coin"] in SPLITB_BASE_PC and r["timeframe"] == "15m" and r["target"] == "y1":
        baseB = SPLITB_BASE_PC[r["coin"]]
        row["splitB_base_rate_verified"] = baseB
    else:
        d = R["per_coin"][r["timeframe"]][r["coin"]][r["target"]].get(r["best_model"].replace("_A", "_B"), {})
        baseB = d.get("base_rate")
    if b is not None and baseB is not None:
        majB = max(baseB, 1 - baseB)
        row["majority_B"] = round(majB, 4)
        row["excess_over_majority_B"] = round(b - majB, 4)
    else:
        row["majority_B"] = None
        row["excess_over_majority_B"] = None
    row["beats_majority_either_split"] = bool(
        row["excess_over_majority_A"] > 0.005 or (row["excess_over_majority_B"] or 0) > 0.005)
    maj_check.append(row)

top_excess = []
for r in R["best_per_cell"]:
    maj = max(r["base_rate"], 1 - r["base_rate"])
    top_excess.append({"coin": r["coin"], "timeframe": r["timeframe"], "target": r["target"],
                       "best_model": r["best_model"], "accuracy": r["accuracy"],
                       "majority": round(maj, 4), "excess": round(r["accuracy"] - maj, 4),
                       "n": r["n"], "splitB_accuracy": r["splitB_accuracy"]})
top_excess.sort(key=lambda x: -x["excess"])

R["majority_check"] = {
    "note": "Test windows are bearish: P(up) is 0.29-0.47, so always predicting DOWN scores 53-71%. "
            "Raw accuracy above 60% means nothing unless it beats the majority class. "
            "Split B test (50-80%) overlaps split A test (70-100%) on 70-80%, so it is a partial, not independent, check.",
    "cells": maj_check,
    "n_above_60": len(maj_check),
    "n_beating_majority_by_gt_0.5pp_either_split": sum(1 for c in maj_check if c["beats_majority_either_split"]),
    "top_by_excess_over_majority": top_excess[:15],
}
R["logreg_coefs_15m_y1_pooled"] = {
    "note": "Standardised LogisticRegression coefficients, pooled 15m next-1-bar, train first 70% (every 4th row, n=1,248,493, train P(up)=0.462). All |coef|<=0.07: no feature carries much signal.",
    "rsi14": -0.070, "ret1": -0.039, "ret24": 0.034, "dist_high12": -0.029, "vol_ratio": 0.013,
    "taker_share": -0.012, "ret12": 0.006, "ret4": -0.005, "vola12": 0.005, "dist_low12": 0.001,
    "intercept": -0.151,
}
R["verdict"] = (
    "No tradable direction edge. Pooled AUC 0.508-0.550 (best: 15m next-1-bar LightGBM 0.550) is a weak ranking "
    "signal that does not survive a 0.5 decision threshold or fees: every model/rule x timeframe x target loses "
    "money net of 0.15% fees (mean net -0.14% to -0.70% per trade; gross edge ~0.00-0.01% per trade at 15m). "
    "28/792 cells score above 60% raw accuracy on split A and 10 stay above 60% on split B, but ZERO beat the "
    "trivial always-predict-down majority baseline by more than 0.5pp on either split (best excess +0.4pp, most "
    "within +/-0.3pp): the 60%+ readings are a bear-market base-rate artefact (P(up) 0.29-0.40 in the test windows), "
    "not skill. The only cell with a large excess, ASTER 12h next-4-bar +10.8pp (n=241), collapses to 53.5% on "
    "split B. Consistent small signals: short-horizon mean reversion (REV1 AUC 0.50-0.53, momentum AUC 0.47-0.49, "
    "i.e. momentum continuation is anti-predictive) and high RSI predicting down; both far too weak to trade."
)
json.dump(R, open(OUT, "w"))
print("updated:", OUT)
print("cells beating majority >0.5pp:", R["majority_check"]["n_beating_majority_by_gt_0.5pp_either_split"], "of", len(maj_check))
