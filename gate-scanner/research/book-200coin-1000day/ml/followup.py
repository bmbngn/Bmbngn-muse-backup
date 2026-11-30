#!/usr/bin/env python3
"""M-BLANK follow-up: (1) BTTC outlier forensics, (2) 15m fee bound, (3) calendar-split check of 15m reversion.
Loads only closes (15m) + full features for BTTC/GTC 15m/1h. No prior reports read."""
import os, json, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/ml"))
from blank_slate_ml import load_coin_tf, add_features, fit_logreg, auc_or_none, UNIVERSE

OUT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/ml")
R = json.load(open(os.path.join(OUT, "blank-slate-ml.json")))

print("=== BTTC base rates (per-coin LogReg A) ===")
for tf in ("15m", "1h", "4h", "12h"):
    for tgt in ("y1", "y24h"):
        d = R['per_coin'][tf]['BTTC'][tgt]['LOGREG_PC_A']
        print(f"BTTC {tf} {tgt}: auc={d['auc']:.4f} hit={d['hit_rate']} base={d['base_rate']} n={d['n']}")

print("\n=== BTTC 15m diagnostics ===")
df = load_coin_tf("BTTC", "15m")
c = df["close"].to_numpy(np.float64)
lc = np.log(np.maximum(c, 1e-12))
r1 = np.diff(lc)
print(f"n bars={len(df)} first={df['ts'].iloc[0]} last={df['ts'].iloc[-1]}")
print(f"price first={c[0]:.10g} last={c[-1]:.10g} min={c.min():.10g} max={c.max():.10g}")
print(f"unique closes={len(np.unique(c))} ({100*len(np.unique(c))/len(c):.1f}% of bars)")
print(f"zero 15m returns: {100*np.mean(r1 == 0):.2f}% ; |r1|==0 in test-A window (last 40%): "
      f"{100*np.mean(r1[int(len(r1)*0.6):] == 0):.2f}%")
print(f"mean|r1| all={100*np.mean(np.abs(r1)):.4f}%  test-A={100*np.mean(np.abs(r1[int(len(r1)*0.6):])):.4f}%")
print(f"up-rate all={100*np.mean(r1 > 0):.2f}% test-A={100*np.mean(r1[int(len(r1)*0.6):] > 0):.2f}%")
print(f"std r1 all={100*np.std(r1):.4f}% ; lag-1 autocorr r1={np.corrcoef(r1[:-1], r1[1:])[0,1]:.4f}")
# up-rate by quarter in test window
ts = df["ts"].iloc[1:]
test_mask = np.zeros(len(r1), dtype=bool); test_mask[int(len(r1)*0.6):] = True
q = pd.DataFrame({"ts": ts.values, "r": r1, "test": test_mask})
q["qtr"] = pd.to_datetime(q["ts"]).dt.to_period("Q")
print(q[q["test"]].groupby("qtr")["r"].agg(["count", lambda s: 100*np.mean(s > 0), lambda s: 100*np.mean(np.abs(s))]).rename(
    columns={"<lambda_0>": "up_pct", "<lambda_1>": "mean_abs_pct"}).to_string())

print("\n=== BTTC per-coin LogReg, split B verification (train first 40%, test 40-70%) ===")
for tf, hz in (("15m", 1), ("1h", 1)):
    d = load_coin_tf("BTTC", tf)
    X, lc2 = add_features(d)
    n_all = len(d)
    fwd1 = np.full(n_all, np.nan); fwd1[:-1] = lc2[1:] - lc2[:-1]
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1))
    Xv, yv = X[valid], (fwd1[valid] > 0).astype(np.int8)
    n = len(Xv)
    gap = hz + int(np.ceil(48.0 / {"15m": 0.25, "1h": 1.0}[tf]))
    for name, sl_tr, sl_te in (("A", slice(0, int(n*0.6)-gap), slice(int(n*0.6), n)),
                               ("B", slice(0, int(n*0.4)-gap), slice(int(n*0.4), int(n*0.7)))):
        m = fit_logreg(Xv[sl_tr], yv[sl_tr])
        p = m.predict_proba(Xv[sl_te])[:, 1]
        print(f"BTTC {tf} {name}: train_auc={auc_or_none(yv[sl_tr], m.predict_proba(Xv[sl_tr])[:, 1])} "
              f"test_auc={auc_or_none(yv[sl_te], p)} hit={float(np.mean((p > 0.5).astype(np.int8) == yv[sl_te])):.4f} "
              f"base={max(yv[sl_te].mean(), 1-yv[sl_te].mean()):.4f} n={len(yv[sl_te])}")
        if name == "A":
            co = m.steps[-1][1].coef_[0]
            feats = ["ret1","ret4","ret12","ret24","rsi14","vol_ratio","vola12","taker_share","dist_high12","dist_low12"]
            print("   coefs:", {f: round(float(v), 3) for f, v in sorted(zip(feats, co), key=lambda kv: -abs(kv[1]))[:5]})

print("\n=== GTC 15m split B verification ===")
d = load_coin_tf("GTC", "15m")
X, lc2 = add_features(d)
n_all = len(d)
fwd1 = np.full(n_all, np.nan); fwd1[:-1] = lc2[1:] - lc2[:-1]
valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1))
Xv, yv = X[valid], (fwd1[valid] > 0).astype(np.int8)
n = len(Xv); gap = 1 + 192
for name, sl_tr, sl_te in (("A", slice(0, int(n*0.6)-gap), slice(int(n*0.6), n)),
                           ("B", slice(0, int(n*0.4)-gap), slice(int(n*0.4), int(n*0.7)))):
    m = fit_logreg(Xv[sl_tr], yv[sl_tr])
    p = m.predict_proba(Xv[sl_te])[:, 1]
    print(f"GTC 15m {name}: test_auc={auc_or_none(yv[sl_te], p)} hit={float(np.mean((p > 0.5).astype(np.int8) == yv[sl_te])):.4f} "
          f"base={max(yv[sl_te].mean(), 1-yv[sl_te].mean()):.4f} n={len(yv[sl_te])}")

print("\n=== 15m pooled: mean |fwd1| (perfect-predictor fee bound) + REV1 calendar check ===")
# pooled REV1 rule AUC on three test windows, closes only
tot_abs, tot_n = [], []
rev = {"A_last40": ([], []), "B_40_70": ([], []), "CAL_2026": ([], [])}
for coin in UNIVERSE:
    d = load_coin_tf(coin, "15m")
    if d is None or len(d) < 1000:
        continue
    cc = d["close"].to_numpy(np.float64)
    lcc = np.log(np.maximum(cc, 1e-12))
    rr = np.diff(lcc)
    n = len(rr)
    # test-A rows (last 40% of bars, features need 24 bars warm-up; use rr index directly)
    for key, sl in (("A_last40", slice(int(n*0.6), n)),
                    ("B_40_70", slice(int(n*0.4), int(n*0.7))),
                    ("CAL_2026", slice(None))):
        if key == "CAL_2026":
            tst = pd.to_datetime(d["ts"].iloc[1:]) >= pd.Timestamp("2026-01-01", tz="UTC")
            idx = np.where(tst.to_numpy())[0]
            idx = idx[idx >= 24]
        else:
            idx = np.arange(sl.start, sl.stop)
            idx = idx[idx >= 24]
        if len(idx) < 100:
            continue
        s = -rr[idx-1]           # REV1 score: predict up when last return < 0
        y = (rr[idx] > 0).astype(int)
        rev[key][0].append(s); rev[key][1].append(y)
        if key == "A_last40":
            tot_abs.append(np.abs(rr[idx])); tot_n.append(len(idx))
abs_all = np.concatenate(tot_abs)
print(f"pooled 15m test-A mean|fwd1| = {100*np.mean(abs_all):.4f}%  median={100*np.median(abs_all):.4f}%  "
      f"(fee 0.15% -> perfect 1-bar predictor nets {100*np.mean(abs_all)-0.15:.4f}%/trade)")
for key, (ss, yy) in rev.items():
    s = np.concatenate(ss); y = np.concatenate(yy)
    from sklearn.metrics import roc_auc_score
    print(f"REV1 15m {key}: auc={roc_auc_score(y, s):.4f} hit={float(np.mean((s > 0).astype(int) == y)):.4f} "
          f"base={max(y.mean(), 1-y.mean()):.4f} n={len(y)}")

print("\n=== 1h pooled mean |fwd1| for reference ===")
tot = []
for coin in UNIVERSE[:50]:
    d = load_coin_tf(coin, "1h")
    if d is None: continue
    cc = d["close"].to_numpy(np.float64)
    rr = np.diff(np.log(np.maximum(cc, 1e-12)))
    tot.append(np.abs(rr[int(len(rr)*0.6):]))
print(f"1h test-A mean|fwd1| (first 50 coins) = {100*np.mean(np.concatenate(tot)):.4f}%")
print("FOLLOWUP DONE")
