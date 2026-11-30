#!/usr/bin/env python3
"""Phase 3 Job 2(a) — leave-one-category-out / leave-two-out, scanner ensemble.

MEASUREMENT ONLY. No scanner changes, no trading.

Model: the scanner's exact ensemble (XGB 120 trees depth 3 lr 0.08 +
LGBM same + LogReg StandardScaler/C=0.5, soft-vote mean P(y=1)), the exact
10 features from gate_scan.ml_direction as vectorised in
validation-harness/harness.py (scanner_features, verified bit-identical to
gate_scan.rsi/atr). Target: sign of next-24h return. Fixed seeds (random_state=0).

Protocol (PRIMARY, harness-honest):
  Purged expanding walk-forward, folds B = test starts at 50/60/70/80/90%
  of the held-out group's time window, each test = next 10% of the window
  (~82 days), pooled OOS across folds = 50% coverage. For each fold the
  model trains ONLY on the train groups' rows with close_time <=
  test_start - 48h (24h purge + 24h embargo, harness purge24). Test rows
  are the held-out group's rows in the fold window. All coins truncated to
  a common end: feature rows with close_time date <= 2026-11-25.
  Metrics: pooled AUC with DAY-BLOCK bootstrap CI (500 resamples, seed 0;
  blocks = calendar dates, so the 3 coins' same-day rows move together),
  accuracy vs majority baseline on the same test rows, n rows, n test days,
  per-coin AUC (day-block CI per coin too).
SECONDARY (context only, labelled as such): full-window LOCO — one model
  trained on ALL train-group rows, tested on ALL held-out rows. This is
  contemporaneous (train sees the same calendar regime as early test rows),
  so it is an upper, optimistic read on transfer, not the honest number.

Groups: AI [TAO,RENDER,FET], Gaming [AXS,SAND,IMX], L2 [ARB,OP,STRK],
RWA [PENDLE,QNT,POLYX], DePIN [FIL,AR,THETA], DeFi [UNI,AAVE,INJ],
Originals [BTC,ETH,BNB,PEPE,SOL,LINK].
Leave-two-out pairs: (AI+Gaming), (L2+RWA), (DePIN+DeFi) — same WF protocol.
"""
import json, math, os, sys, time
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/validation-harness"))
from harness import load_klines, scanner_features, make_ensemble, ensemble_proba, _auc_rank, wilson

OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase3/cross-category")
os.makedirs(OUT, exist_ok=True)

GROUPS = {
    "AI": ["TAO", "RENDER", "FET"],
    "Gaming": ["AXS", "SAND", "IMX"],
    "L2": ["ARB", "OP", "STRK"],
    "RWA": ["PENDLE", "QNT", "POLYX"],
    "DePIN": ["FIL", "AR", "THETA"],
    "DeFi": ["UNI", "AAVE", "INJ"],
    "Originals": ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"],
}
PAIRS = [("AI+Gaming", ["AI", "Gaming"]), ("L2+RWA", ["L2", "RWA"]),
         ("DePIN+DeFi", ["DePIN", "DeFi"])]
FOLDS = [0.50, 0.60, 0.70, 0.80, 0.90]
END_DATE = pd.Timestamp("2026-11-25", tz="UTC")
EMBARGO = pd.Timedelta(hours=48)

def log(*a):
    print(*a, flush=True)

def auc_dayblock_ci(y, p, dates, n_boot=500, seed=0):
    """Day-block bootstrap CI for AUC. dates: array of date objects/strs."""
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    auc = _auc_rank(y, p)
    days = np.array(sorted(set(dates)))
    idx_by_day = {d: np.where(dates == d)[0] for d in days}
    rng = np.random.default_rng(seed)
    aucs = []
    for _ in range(n_boot):
        chosen = rng.choice(days, size=len(days), replace=True)
        idx = np.concatenate([idx_by_day[d] for d in chosen])
        if len(np.unique(y[idx])) < 2:
            continue
        aucs.append(_auc_rank(y[idx], p[idx]))
    lo, hi = (float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))) if aucs else (float("nan"), float("nan"))
    return auc, lo, hi

def summarise_block(y, p, dates):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    auc, lo, hi = auc_dayblock_ci(y, p, dates)
    pred = (p > 0.5).astype(int)
    acc = float((pred == y).mean())
    alo, ahi = wilson(int((pred == y).sum()), len(y))
    base = float(max(y.mean(), 1 - y.mean()))
    return {"n": int(len(y)), "n_days": int(len(set(dates))), "auc": auc,
            "auc_lo": lo, "auc_hi": hi, "acc": acc, "acc_lo": alo, "acc_hi": ahi,
            "baseline": base, "pos_rate": float(y.mean())}

def load_frames():
    frames = {}
    for g, coins in GROUPS.items():
        for coin in coins:
            df = load_klines(coin)
            X, y, ret24, times, closes = scanner_features(df)
            m = times.dt.date <= END_DATE.date()
            X = X[m].reset_index(drop=True)
            y = y[m].reset_index(drop=True)
            ret24 = ret24[m].reset_index(drop=True)
            times = times[m].reset_index(drop=True)
            frames[coin] = {
                "X": X.to_numpy(dtype=np.float32),
                "y": y.to_numpy(dtype=np.int8),
                "ret24": ret24.to_numpy(dtype=np.float32),
                "times": times,  # pandas datetime64[ns, UTC]
                "dates": np.array([str(d) for d in times.dt.date]),
            }
            log(f"{coin}: rows={len(y)} {times.iloc[0]} -> {times.iloc[-1]} "
                f"pos={y.mean():.3f} mean|ret24|={np.abs(ret24).mean() * 100:.2f}%")
            del df, X, y, ret24, times
    return frames

def pool(frames, coins):
    X = np.concatenate([frames[c]["X"] for c in coins])
    y = np.concatenate([frames[c]["y"] for c in coins])
    t = np.concatenate([frames[c]["times"].to_numpy() for c in coins])
    d = np.concatenate([frames[c]["dates"] for c in coins])
    coin_arr = np.concatenate([np.full(len(frames[c]["y"]), c) for c in coins])
    order = np.argsort(t, kind="stable")
    return X[order], y[order], t[order], d[order], coin_arr[order]

def run_holdout(frames, held_coins, label):
    """WF-primary + full-window-secondary for one held-out set."""
    train_coins = [c for g in GROUPS.values() for c in g if c not in held_coins]
    Xtr_all, ytr_all, ttr, dtr, _ = pool(frames, train_coins)
    Xte_all, yte_all, tte, dte, cte = pool(frames, held_coins)
    t0, t1 = tte.min(), tte.max()
    span = (t1 - t0) * 0.10
    models = make_ensemble()
    oos_y, oos_p, oos_d, oos_c = [], [], [], []
    fold_info = []
    for fi, b in enumerate(FOLDS):
        Ts = t0 + (t1 - t0) * b
        Te = Ts + span
        te_mask = (tte >= Ts) & (tte < Te)
        cutoff = Ts - EMBARGO
        tr_mask = ttr <= cutoff
        n_tr = int(tr_mask.sum())
        p = ensemble_proba(models, Xtr_all[tr_mask], ytr_all[tr_mask], Xte_all[te_mask])
        oos_y.append(yte_all[te_mask]); oos_p.append(p)
        oos_d.append(dte[te_mask]); oos_c.append(cte[te_mask])
        fold_info.append({"fold": fi, "b": b, "test_start": str(Ts), "test_end": str(Te),
                          "test_n": int(te_mask.sum()), "train_n": n_tr,
                          "train_cutoff": str(cutoff)})
        log(f"  {label} fold{fi} b={b}: test_n={int(te_mask.sum())} train_n={n_tr} "
            f"auc_fold={_auc_rank(yte_all[te_mask], p):.3f}")
    y = np.concatenate(oos_y); p = np.concatenate(oos_p)
    d = np.concatenate(oos_d); c = np.concatenate(oos_c)
    pooled = summarise_block(y, p, d)
    per_coin = {}
    for coin in held_coins:
        m = c == coin
        per_coin[coin] = summarise_block(y[m], p[m], d[m])
        per_coin[coin]["mean_abs_ret24_pp"] = float(
            np.abs(np.concatenate([frames[coin]["ret24"]])) .mean() * 100)
    # secondary: full-window LOCO
    p_full = ensemble_proba(models, Xtr_all, ytr_all, Xte_all)
    full = summarise_block(yte_all, p_full, dte)
    full_per_coin = {}
    for coin in held_coins:
        m = cte == coin
        full_per_coin[coin] = summarise_block(yte_all[m], p_full[m], dte[m])
    log(f"== {label} WF-POOLED: auc={pooled['auc']:.3f} [{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] "
        f"acc={pooled['acc']:.3f} base={pooled['baseline']:.3f} n={pooled['n']} days={pooled['n_days']}")
    log(f"== {label} FULL-WINDOW: auc={full['auc']:.3f} [{full['auc_lo']:.3f},{full['auc_hi']:.3f}] "
        f"acc={full['acc']:.3f} base={full['baseline']:.3f} n={full['n']}")
    return {"held_out": held_coins, "folds": fold_info,
            "wf_pooled": pooled, "wf_per_coin": per_coin,
            "full_pooled": full, "full_per_coin": full_per_coin,
            "wf_oos": {"y": y.tolist(), "p": p.tolist(), "dates": d.tolist(), "coins": c.tolist()}}

def main():
    smoke = "--smoke" in sys.argv
    t_start = time.time()
    frames = load_frames()
    results = {}
    jobs = list(GROUPS.items()) if not smoke else [("Originals", GROUPS["Originals"])]
    for g, coins in jobs:
        log(f"--- LOCO {g} (train on other 6 groups) ---")
        results[g] = run_holdout(frames, coins, g)
        json.dump(results, open(os.path.join(OUT, "cross_category_results.json"), "w"),
                  indent=1, default=str)
        log(f"  elapsed {time.time() - t_start:.0f}s")
    if not smoke:
        for label, gs in PAIRS:
            coins = [c for g in gs for c in GROUPS[g]]
            log(f"--- LEAVE-TWO-OUT {label} ---")
            results[label] = run_holdout(frames, coins, label)
            json.dump(results, open(os.path.join(OUT, "cross_category_results.json"), "w"),
                      indent=1, default=str)
            log(f"  elapsed {time.time() - t_start:.0f}s")
    # strip OOS arrays from the saved file copy? keep them — they are the audit trail.
    log(f"done in {time.time() - t_start:.0f}s")

if __name__ == "__main__":
    main()
