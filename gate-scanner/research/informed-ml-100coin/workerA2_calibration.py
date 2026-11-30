#!/usr/bin/env python3
"""Worker A2 — part 2b: analytic calibration of the tail count given the BROAD weak
signal (the score-permutation null kills all signal, so it overstates surprise),
plus sub-period checks on the top excess cells (ASTER 12h, CAKE/DCR/TRX 3d)."""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
from scipy.stats import multivariate_normal, norm
from sklearn.metrics import roc_auc_score
import importlib.util
_spec = importlib.util.spec_from_file_location("wA2", os.path.join(os.path.dirname(__file__), "workerA2_tail_hetero.py"))
wA2 = importlib.util.module_from_spec(_spec)
import sys; sys.modules["wA2"] = wA2
_spec.loader.exec_module(wA2)
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
d = json.load(open(os.path.join(OUT, "workerA2_tail_hetero.json")))
ckpt = json.load(open(os.path.join(OUT, "workerA2_table_checkpoint.json")))

def hn_se(auc, n1, n0):
    if n1 < 5 or n0 < 5: return None
    q1 = auc/(2-auc); q2 = 2*auc*auc/(1+auc)
    var = (auc*(1-auc) + (n1-1)*(q1-auc*auc) + (n0-1)*(q2-auc*auc)) / (n1*n0)
    return float(np.sqrt(max(var, 1e-12)))

def calibrate(key, label):
    """Expected #cells with AUC>=0.60 on both splits if each cell's true AUC equals
    its family median (broad weak signal), with split correlation rho estimated from
    the observed paired AUCs across cells in the same family."""
    # gather per-family paired AUCs
    fams = {}
    for tf in ("1d", "3d"):
        for coin, entry in ckpt[key].get(tf, {}).get("per_coin", {}).items():
            if not isinstance(entry, dict) or "error" in entry: continue
            for hz in ("next1", "next4"):
                d60 = entry.get(hz, {}).get("split60", {})
                d70 = entry.get(hz, {}).get("split70", {})
                if not isinstance(d60, dict) or not isinstance(d70, dict): continue
                for m in set(d60) & set(d70):
                    v60, v70 = d60[m], d70[m]
                    if not (isinstance(v60, dict) and isinstance(v70, dict)): continue
                    a60, a70 = v60.get("auc"), v70.get("auc")
                    if a60 is None or a70 is None: continue
                    fams.setdefault((tf, hz, m), []).append(
                        (a60, a70, v60["n"], v60["p_up"], v70["n"], v70["p_up"]))
    out = {"families": {}, "expected_total": 0.0, "observed_total": 0, "n_cells": 0}
    for fam, rows in sorted(fams.items()):
        a60 = np.array([r[0] for r in rows]); a70 = np.array([r[1] for r in rows])
        mu = float(np.median(a60))
        rho = float(np.corrcoef(a60, a70)[0, 1]) if len(rows) > 5 else 0.8
        rho = float(np.clip(rho, 0.0, 0.95))
        exp_c = 0.0; obs_c = 0
        for a60v, a70v, n60, p60, n70, p70 in rows:
            n1_60, n0_60 = max(1, round(n60*p60)), max(1, round(n60*(1-p60)))
            n1_70, n0_70 = max(1, round(n70*p70)), max(1, round(n70*(1-p70)))
            se60, se70 = hn_se(mu, n1_60, n0_60), hn_se(mu, n1_70, n0_70)
            if se60 is None or se70 is None: continue
            z60, z70 = (0.60-mu)/se60, (0.60-mu)/se70
            p_both = float(multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([np.inf, np.inf])
                         - multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([z60, np.inf])
                         - multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([np.inf, z70])
                         + multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([z60, z70]))
            # P(X>z60, Y>z70) = 1 - Phi(z60) - Phi(z70) + Phi2(z60,z70)
            p_both = 1 - norm.cdf(z60) - norm.cdf(z70) + float(
                multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([z60, z70]))
            exp_c += p_both
            if a60v >= 0.60 and a70v >= 0.60: obs_c += 1
        out["families"][f"{fam[0]} {fam[1]} {fam[2]}"] = {
            "n_cells": len(rows), "median_auc60": round(mu, 4), "rho_splits": round(rho, 3),
            "expected_both_ge060": round(exp_c, 2), "observed_both_ge060": obs_c}
        out["expected_total"] += exp_c; out["observed_total"] += obs_c; out["n_cells"] += len(rows)
    out["expected_total"] = round(out["expected_total"], 2)
    print(f"{label}: expected {out['expected_total']} vs observed {out['observed_total']} over {out['n_cells']} cells")
    for k, v in out["families"].items(): print(f"   {k}: n={v['n_cells']} mu={v['median_auc60']} rho={v['rho_splits']} exp={v['expected_both_ge060']} obs={v['observed_both_ge060']}")
    return out

cal100 = calibrate("table_100", "100-COIN")
calval = calibrate("table_valid", "VALIDATION-12")

# ---- sub-period checks on the top excess cells ----
def subperiod_check(coin, tf, hz, model, kind):
    """Re-fit the flagged model; report accuracy/AUC on test-window halves and on a
    third split (train 50% / test 50-100%, and train 80% / test last 20%)."""
    if kind == "w1":
        if tf == "12h":
            d1 = wA2.load_tf(coin, "1h"); df = wA2.resample(d1, "12h")
        else:
            df = wA2.load_tf(coin, "15" if tf == "15m" else tf)
        X, f1, f4 = wA2.feats_w1(df); rule_fn = wA2.rules_w1_scores
    else:
        d1 = wA2.load_tf(coin, "1h"); df = wA2.resample(d1, tf)
        X, f1, f4 = wA2.feats_w2(df); rule_fn = wA2.rules_w2_scores
    fut = f1 if hz == "next1" else f4
    y = (fut > 0).astype(np.int8)
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(f1)) & (~np.isnan(f4))
    Xv, yv, idx = X[valid], y[valid], df.index[valid]
    n = len(Xv)
    def predict(tr, te):
        if model.startswith("RULE"):
            s, p = rule_fn(Xv[te])[model]
            return p.astype(int), s
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
        m.fit(Xv[tr], yv[tr]); pr = m.predict_proba(Xv[te])[:, 1]
        return (pr > 0.5).astype(int), pr
    res = {"coin": coin, "timeframe": tf, "horizon": hz, "model": model, "n_valid": int(n)}
    for name, frac in (("split60", 0.6), ("split70", 0.7), ("split50", 0.5), ("split80", 0.8)):
        tr, te = wA2.split_idx(n, frac)
        pred, score = predict(tr, te)
        acc = float((pred == yv[te]).mean()); maj = float(max(yv[te].mean(), 1-yv[te].mean()))
        res[name] = {"n_test": int(len(te)), "acc": round(acc, 4), "majority": round(maj, 4),
                     "excess": round(acc-maj, 4), "auc": round(float(roc_auc_score(yv[te], score)), 4)}
        halves = np.array_split(te, 2)
        res[name]["halves"] = []
        for j, ch in enumerate(halves):
            pp, ss = predict(tr, ch) if False else (None, None)
            # scores for the chunk: recompute from the same fit
            if model.startswith("RULE"):
                s2, p2 = rule_fn(Xv[ch])[model]; pred2, sc2 = p2.astype(int), s2
            else:
                m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
                m.fit(Xv[tr], yv[tr]); pr2 = m.predict_proba(Xv[ch])[:, 1]; pred2, sc2 = (pr2 > 0.5).astype(int), pr2
            a2 = float((pred2 == yv[ch]).mean()); mj2 = float(max(yv[ch].mean(), 1-yv[ch].mean()))
            res[name]["halves"].append({"chunk": j, "n": int(len(ch)),
                                        "dates": f"{idx[ch[0]].date()}..{idx[ch[-1]].date()}",
                                        "acc": round(a2, 4), "excess": round(a2-mj2, 4),
                                        "auc": round(float(roc_auc_score(yv[ch], sc2)), 4) if len(np.unique(yv[ch])) > 1 else None})
    return res

checks = [subperiod_check("ASTER", "12h", "next4", "LOGREG_PC", "w1"),
          subperiod_check("CAKE", "3d", "next4", "RULE_MOM", "w2"),
          subperiod_check("DCR", "3d", "next4", "RULE_MOM", "w2"),
          subperiod_check("TRX", "3d", "next1", "RULE_MOM", "w2"),
          subperiod_check("PENDLE", "1d", "next4", "RULE_MOM", "w2")]
for c in checks:
    print(c["coin"], c["timeframe"], c["horizon"], c["model"],
          {k: (v["acc"], v["excess"], v["auc"]) for k, v in c.items() if k.startswith("split")})
    print("   halves60:", [(h["dates"], h["acc"], h["excess"]) for h in c["split60"]["halves"]])

with open(os.path.join(OUT, "workerA2_calibration.json"), "w") as f:
    json.dump({"calibration_100": cal100, "calibration_valid": calval, "top_cell_subperiods": checks}, f, indent=1, default=str)
print("CALIBRATION DONE")
