#!/usr/bin/env python3
"""M-BLANK follow-up 2: is the 15m above-bar cell tradable at a 1-bar hold?
Refit pooled LogReg + LightGBM on 15m (same features/splits as main run),
evaluate 1-bar-hold trades net of 0.15% overall and by confidence decile.
No prior reports read."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/ml"))
from blank_slate_ml import load_coin_tf, add_features, fit_logreg, fit_lgbm, auc_or_none, UNIVERSE

OUT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/ml")
FEE = 0.0015
Xtr_l, ytr_l, Xte_l, yte_l, fwd1_l = [], [], [], [], []
for ci, coin in enumerate(UNIVERSE):
    d = load_coin_tf(coin, "15m")
    if d is None or len(d) < 300:
        continue
    X, lc = add_features(d)
    n_all = len(d)
    fwd1 = np.full(n_all, np.nan); fwd1[:-1] = lc[1:] - lc[:-1]
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1))
    Xv, yv, f1v = X[valid], (fwd1[valid] > 0).astype(np.int8), fwd1[valid]
    n = len(Xv); cut = int(n*0.6); gap = 1 + 192
    idx_tr = np.arange(0, max(0, cut-gap), 4)  # every 4th train row, as main run
    Xtr_l.append(Xv[idx_tr]); ytr_l.append(yv[idx_tr])
    Xte_l.append(Xv[cut:]); yte_l.append(yv[cut:]); fwd1_l.append(f1v[cut:])
    del d
    if (ci+1) % 50 == 0:
        print(f"loaded {ci+1}/200", flush=True)
Xtr = np.concatenate(Xtr_l); ytr = np.concatenate(ytr_l)
Xte = np.concatenate(Xte_l); yte = np.concatenate(yte_l); fwd1 = np.concatenate(fwd1_l)
print(f"train {len(Xtr)} test {len(Xte)}", flush=True)
res = {}
for name, fitfn in (("LOGREG_POOL", fit_logreg), ("LGBM_POOL", fit_lgbm)):
    m = fitfn(Xtr, ytr)
    p = m.predict_proba(Xte)[:, 1].astype(np.float32)
    pos = np.where(p > 0.5, 1.0, -1.0)
    gross = pos * fwd1; net = gross - FEE
    conf = np.abs(p - 0.5)
    dec = np.quantile(conf, np.linspace(0, 1, 11))
    by_dec = []
    for k in range(10):
        mask = (conf >= dec[k]) & (conf <= dec[k+1] if k == 9 else conf < dec[k+1])
        by_dec.append({"decile": k+1, "conf_min": round(float(dec[k]), 4), "n": int(mask.sum()),
                       "hit": round(float(np.mean((p[mask] > 0.5).astype(np.int8) == yte[mask])), 4),
                       "mean_net_pct": round(float(np.mean(net[mask]))*100, 4),
                       "mean_gross_pct": round(float(np.mean(gross[mask]))*100, 4),
                       "win_rate_net": round(float(np.mean(net[mask] > 0)), 4)})
    res[name] = {"auc": auc_or_none(yte, p),
                 "overall": {"n": int(len(net)), "mean_net_pct": round(float(np.mean(net))*100, 4),
                             "mean_gross_pct": round(float(np.mean(gross))*100, 4),
                             "win_rate_net": round(float(np.mean(net > 0)), 4),
                             "total_net_pct": round(float(np.sum(net))*100, 1)},
                 "by_conf_decile": by_dec}
    print(name, "auc", res[name]["auc"], "overall mean_net%", res[name]["overall"]["mean_net_pct"], flush=True)
    for b in by_dec:
        print(f"  decile {b['decile']}: conf>={b['conf_min']} n={b['n']} hit={b['hit']} net={b['mean_net_pct']}%", flush=True)
    del m, p
np.savez_compressed(os.path.join(OUT, "followup2_15m.npz"), fwd1=fwd1, yte=yte)
with open(os.path.join(OUT, "followup2_15m.json"), "w") as f:
    import json; json.dump(res, f, indent=1)
print("FOLLOWUP2 DONE", flush=True)
