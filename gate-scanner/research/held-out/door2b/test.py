#!/usr/bin/env python3
"""Door 2b: ASTER 12h next-4 LogReg cell, tested on 10 fresh coins.
Imports A2's loader / resampler / feats_w1 / fit_lr / split_idx / metrics
VERBATIM (module import, as B3 did). No rule re-derived, no tuning.
Procedure per coin (identical to A2 run_tf_12h, LOGREG_PC, next4 only):
  12h bars resampled from 1h; W1 features; y4 = sign(log close[i+4]-log close[i]);
  valid rows = finite X and finite fwd1/fwd4; chronological splits 60/40 and
  70/30 with gap 4 bars; StandardScaler + LogReg(C=1.0); predict p>0.5.
Bar to survive (same as ASTER cleared): accuracy >60% AND excess over the
majority baseline >0.5pp AND AUC >=0.60, on BOTH splits.
Chance expectation: joint label-permutation null (2000 replicates per coin):
  permute y4 over the valid rows once per replicate, recompute both splits'
  accuracy/excess/AUC from the FIXED model scores; P(pass both splits) per
  coin; expected survivors = sum over coins. Permuting the full label vector
  preserves the overlap correlation between the two test windows (70/30 test
  is a subset of the 60/40 test window).
ASTER is run as a replication control only (not counted as fresh).
"""
import os, json, importlib.util
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door2b")
os.makedirs(OUT, exist_ok=True)
_spec = importlib.util.spec_from_file_location(
    "a2", os.path.expanduser(
        "~/workspace/gate-scanner/research/informed-ml-100coin/workerA2_tail_hetero.py"))
a2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a2)

COINS = ["STX", "BEL", "GALA", "MBL", "CTSI", "ADX", "SEI", "BICO", "STEEM", "IO"]
N_PERM = 2000
rng = np.random.default_rng(20261128)


def run_coin(coin):
    df1h = a2.load_tf(coin, "1h")
    df = a2.resample(df1h, "12h")
    del df1h
    X, fwd1, fwd4 = a2.feats_w1(df)
    y4 = (fwd4 > 0).astype(np.int8)
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1)) & (~np.isnan(fwd4))
    Xv, yv = X[valid], y4[valid]
    n_valid, n_bars = int(len(Xv)), int(len(df))
    out = {"coin": coin, "n_bars_12h": n_bars, "n_valid": n_valid,
           "first_bar": str(df.index[0]), "last_bar": str(df.index[-1]),
           "splits": {}}
    scores = {}
    for frac in (0.6, 0.7):
        tr, te = a2.split_idx(n_valid, frac)
        mdl = a2.fit_lr(Xv[tr], yv[tr])
        p = mdl.predict_proba(Xv[te])[:, 1]
        m = a2.metrics(yv[te], p > 0.5, p)
        out["splits"][f"split{int(frac*100)}"] = m
        scores[frac] = (te, p)
    s60, s70 = out["splits"]["split60"], out["splits"]["split70"]
    out["survives_bar"] = bool(
        s60 and s70
        and s60["accuracy"] > 0.60 and s60["excess_over_majority"] > 0.005 and s60["auc"] is not None and s60["auc"] >= 0.60
        and s70["accuracy"] > 0.60 and s70["excess_over_majority"] > 0.005 and s70["auc"] is not None and s70["auc"] >= 0.60)
    # ---- joint permutation null (fixed scores, permuted labels) ----
    # permute the full valid label vector; both test windows read off it.
    passes = 0
    yv_np = yv.astype(np.int8)
    for _ in range(N_PERM):
        yp = rng.permutation(yv_np)
        ok = True
        for frac in (0.6, 0.7):
            te, p = scores[frac]
            yt = yp[te]
            acc = float(((p > 0.5) == (yt == 1)).mean())
            maj = max(float(yt.mean()), 1 - float(yt.mean()))
            auc = float(roc_auc_score(yt, p)) if len(np.unique(yt)) > 1 else 0.0
            if not (acc > 0.60 and (acc - maj) > 0.005 and auc >= 0.60):
                ok = False
                break
        if ok:
            passes += 1
    out["perm_null"] = {"n_perm": N_PERM,
                        "p_pass_both_splits_under_chance": round(passes / N_PERM, 5),
                        "n_pass_replicates": passes}
    print(f"{coin}: n_valid={n_valid} 60/40 acc={s60['accuracy']} exc={s60['excess_over_majority']} auc={s60['auc']} n={s60['n']} | "
          f"70/30 acc={s70['accuracy']} exc={s70['excess_over_majority']} auc={s70['auc']} n={s70['n']} | "
          f"survives={out['survives_bar']} p_chance={out['perm_null']['p_pass_both_splits_under_chance']}", flush=True)
    return out


results = {"method": "A2 run_tf_12h LOGREG_PC next-4 verbatim (load_tf/resample/feats_w1/fit_lr/split_idx/metrics); "
                     "chronological 60/40 + 70/30 splits, gap 4; bar = acc>60% + excess>0.5pp + AUC>=0.60 on BOTH splits",
           "bar": {"accuracy_gt": 0.60, "excess_over_majority_pp_gt": 0.5, "auc_gte": 0.60, "both_splits": True},
           "aster_reference_in_sample": {"split60": {"acc": 0.6646, "excess_pp": 12.73, "auc": 0.6703, "n": 322},
                                         "split70": {"acc": 0.6307, "excess_pp": 10.37, "auc": 0.6361, "n": 241}},
           "coins": [], "control_aster_replication": None}
for c in COINS:
    results["coins"].append(run_coin(c))
print("--- ASTER replication control (same code path) ---", flush=True)
results["control_aster_replication"] = run_coin("ASTER")
surv = [c["coin"] for c in results["coins"] if c["survives_bar"]]
exp = float(sum(c["perm_null"]["p_pass_both_splits_under_chance"] for c in results["coins"]))
results["summary"] = {"n_fresh_coins_tested": len(COINS),
                      "n_survivors": len(surv), "survivors": surv,
                      "expected_survivors_under_chance_perm_null": round(exp, 4)}
print(json.dumps(results["summary"], indent=1))
with open(os.path.join(OUT, "door2b_results.json"), "w") as f:
    json.dump(results, f, indent=1)
print("wrote door2b_results.json")
