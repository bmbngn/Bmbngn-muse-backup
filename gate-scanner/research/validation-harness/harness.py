#!/usr/bin/env python3
"""Flores Campins (2026) purged walk-forward + Deflated Sharpe harness,
applied to OUR scanner's ML ensemble (XGB + LGBM + LogReg soft vote, 10 features).

MEASUREMENT ONLY. No scanner changes, no trading.

FIXED DEFINITIONS (written before running):
- Data: 1h Binance spot klines, BTC/ETH/BNB/PEPE/SOL/LINK, 2024-09-01 -> 2026-11-25,
  from ~/workspace/gate-scanner/research/data/{coin}_klines1h/ (same zips as the
  multi-timeframe batch). Close_time = bar close (open_ts + 3600s).
- Features: the scanner's exact 10 (gate_scan.py ml_direction), vectorized.
  Verified bit-identical to gate_scan.rsi()/atr() by verify_features.py
  (max |dRSI| = 0, max |dATR| = 0 over 400 checked rows).
  Rows i in [72, n-25): y = 1 if close[i+24] > close[i], ret24 = close[i+24]/close[i]-1.
- Ensemble: exact scanner params (XGB 120 trees depth 3 lr 0.08 subsample 0.9;
  LGBM same; LogReg pipeline StandardScaler + C=0.5, max_iter 500), soft vote =
  mean of P(y=1). Deviation from the scanner: random_state=0 fixed on XGB/LGBM
  for determinism (the scanner sets no seed; tree ensembles are near-deterministic
  at these settings, but a fixed seed makes the harness reproducible).
- Fold protocols (expanding window, test = next 10% of rows):
    A = the scanner's OWN protocol: b in (0.60, 0.75, 0.90)  -> 3 folds.
    B = 5-fold: b in (0.50, 0.60, 0.70, 0.80, 0.90)         -> 5 folds, 50% coverage.
- Variants per protocol (same folds, same ensemble, only the training mask differs):
    naive   = train = all rows before test start (the scanner's actual protocol).
    purge0  = PURGE only: drop train rows whose 24h label window [t, t+24h]
              overlaps the test label span [T_s, T_e+24h). Train rows are all
              t < T_s, so this drops t in (T_s - 24h, T_s) -- the 24 most recent
              train rows, whose labels use closes inside the test window.
    purge24 = purge + EMBARGO 24h: additionally drop t in (T_s - 48h, T_s - 24h].
              I.e. train rows must satisfy t <= T_s - 48h. Embargo length = one
              label horizon, per Lopez de Prado's rule of thumb.
    purge48 = purge + EMBARGO 48h (sensitivity): train rows must satisfy t <= T_s - 72h.
  NOTE on what purge can and cannot do here: in expanding walk-forward only the
  boundary rows leak (labels of the last 24 train rows reach into the test window),
  so purge removes ~24-72 of ~10k train rows. The BIG leakage in this literature
  is shuffled CV (every test row has ~24 train neighbours sharing 23/24h of its
  label window) and in-sample fits -- demonstrated separately in protocol C.
- Protocol C (leakage demo only): shuffled StratifiedKFold(5, seed 0) OOF on the
  full frame, same ensemble. Never used as evidence; shown to quantify the fake edge.
- Metrics: AUC + 500-bootstrap CI (seed 0, rank-based), accuracy + Wilson 95% CI,
  majority-class baseline on the same test rows. n>=100 per reported rate (test
  folds are ~1,880 rows/coin). Effective independent n is the day count (~785 days
  total; ~235 in protocol A test, ~392 in protocol B test) -- reported alongside.
- Strategy / DSR: from protocol B OOS predictions (purge24 primary, naive for
  comparison). Daily grid: the 00:00 UTC bar of each test day; position +1 if
  p>0.5 else -1, held 24h; coin daily return = pos * ret24. Portfolio = equal
  weight across coins with a prediction that day (require >=4 of 6). Net returns
  subtract 0.15% per daily position (one round-trip per 24h hold); gross also
  reported. DSR per Bailey & Lopez de Prado (2014) on the daily portfolio series:
  Var(SR) = (1 - skew*SR + (kurt-1)/4 * SR^2)/(T-1); SR0(N) uses Euler-Mascheroni
  gamma and the max of N standard normals; DSR(N) = Phi((SR - SR0)/sqrt(Var)).
  Trial counts N in {1, 10, 50, 200, 1000}: N=10 = ensemble-config variants tested
  when the scanner was built; N=50 = central (incl. weight/feature searches and
  the ML-150 / combo / trigger batch variants that were candidate models);
  N=200 = broad (incl. all multitimeframe cells); N=1000 = upper bound.
  BTC-only DSR also reported as the single-asset headline.
"""
import os, sys, json, math, glob, zipfile, io, csv, time
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

OUT = os.path.expanduser("~/workspace/gate-scanner/research/validation-harness")
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
VENV = os.path.expanduser("~/workspace/gate-scanner/venv/bin/python")

def log(*a):
    print(*a, flush=True)

# ---------------------------------------------------------------- data
def norm_ts(v):
    return v // 10**6 if v >= 10**14 else v // 10**3  # -> epoch seconds (as in train_btc.py)

def load_klines(coin):
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, f"{coin.lower()}_klines1h", "*.zip"))):
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                for r in csv.reader(io.StringIO(z.read(name).decode())):
                    if not r or not r[0].lstrip("-").isdigit():
                        continue
                    rows.append((norm_ts(int(r[0])), float(r[1]), float(r[2]),
                                 float(r[3]), float(r[4]), float(r[5])))
    df = pd.DataFrame(rows, columns=["open_ts", "open", "high", "low", "close", "volume"])
    df = df.sort_values("open_ts").drop_duplicates("open_ts").reset_index(drop=True)
    df["close_time"] = pd.to_datetime(df["open_ts"] + 3600, unit="s", utc=True)
    return df

# ---------------------------------------------------------------- features (scanner's 10, vectorized)
def scanner_features(df):
    c = df["close"]; h = df["high"]; l = df["low"]; v = df["volume"]
    chg = c.diff()
    gain = chg.clip(lower=0); loss = (-chg).clip(lower=0)
    ag = gain.rolling(14).mean(); al = loss.rolling(14).mean()
    rsi14 = (100 - 100 / (1 + ag / al)).where(al != 0, 100.0)
    prev = c.shift(1)
    tr = pd.concat([(h - l).abs(), (h - prev).abs(), (l - prev).abs()], axis=1).max(axis=1)
    atr14 = tr.rolling(14).mean()
    atr_pct = atr14 / c
    atr_ratio = atr_pct / atr_pct.rolling(31).mean()
    mom24 = c / c.shift(24) - 1
    mom72 = c / c.shift(72) - 1
    dist_hi = c / h.rolling(24).max() - 1
    dist_lo = c / l.rolling(24).min() - 1
    ret5 = c / c.shift(5) - 1
    ret1 = c / c.shift(1) - 1
    vol_ratio = v / v.shift(1).rolling(20).mean()
    X = pd.DataFrame({
        "rsi14": rsi14, "atr_pct": atr_pct, "mom24": mom24,
        "dist_hi24": dist_hi, "dist_lo24": dist_lo, "ret5": ret5,
        "vol_ratio": vol_ratio, "ret1": ret1, "mom72": mom72,
        "atr_ratio": atr_ratio,
    })
    ret24 = c.shift(-24) / c - 1
    y = (ret24 > 0).astype(int)
    idx = np.arange(72, len(df) - 24)
    X = X.iloc[idx].reset_index(drop=True)
    return (X, y.iloc[idx].reset_index(drop=True),
            ret24.iloc[idx].reset_index(drop=True),
            df["close_time"].iloc[idx].reset_index(drop=True),
            df["close"].iloc[idx].reset_index(drop=True))

# ---------------------------------------------------------------- ensemble (scanner's exact params)
def make_ensemble():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    models = []
    try:
        import xgboost as xgb
        models.append(("xgb", lambda: xgb.XGBClassifier(
            n_estimators=120, max_depth=3, learning_rate=0.08, subsample=0.9,
            eval_metric="logloss", n_jobs=2, random_state=0)))
    except Exception:
        pass
    try:
        import lightgbm as lgb
        models.append(("lgb", lambda: lgb.LGBMClassifier(
            n_estimators=120, max_depth=3, learning_rate=0.08, subsample=0.9,
            verbose=-1, n_jobs=2, random_state=0)))
    except Exception:
        pass
    models.append(("logreg", lambda: make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=500, C=0.5))))
    return models

def ensemble_proba(models, Xtr, ytr, Xte):
    ps = []
    for _name, make in models:
        m = make()
        m.fit(Xtr, ytr)
        ps.append(m.predict_proba(Xte)[:, 1])
    return np.mean(ps, axis=0)

# ---------------------------------------------------------------- metrics
def _auc_rank(y, p):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    order = np.argsort(p, kind="mergesort")
    sp = p[order]
    _, counts = np.unique(sp, return_counts=True)
    ends = np.cumsum(counts); starts = ends - counts
    avg_rank = (starts + ends - 1) / 2.0 + 1
    ranks = np.empty(len(p), dtype=float)
    ranks[order] = np.repeat(avg_rank, counts)
    n1 = int(y.sum()); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def auc_ci(y, p, n_boot=500, seed=0):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    auc = _auc_rank(y, p)
    rng = np.random.default_rng(seed)
    n = len(y); aucs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        aucs.append(_auc_rank(y[idx], p[idx]))
    lo, hi = (float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))) if aucs else (float("nan"), float("nan"))
    return auc, lo, hi

def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)

def summarize(y, p):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    auc, lo, hi = auc_ci(y, p)
    pred = (p > 0.5).astype(int)
    acc = float((pred == y).mean())
    alo, ahi = wilson(int((pred == y).sum()), len(y))
    base = float(max(y.mean(), 1 - y.mean()))
    return {"n": int(len(y)), "auc": auc, "auc_lo": lo, "auc_hi": hi,
            "acc": acc, "acc_lo": alo, "acc_hi": ahi, "baseline": base,
            "n_pos": int(y.sum())}

# ---------------------------------------------------------------- walk-forward
FOLDS = {
    "A": [0.60, 0.75, 0.90],          # the scanner's own protocol
    "B": [0.50, 0.60, 0.70, 0.80, 0.90],  # 5-fold, 50% test coverage (DSR basis)
}
VARIANTS = {"naive": None, "purge0": 0, "purge24": 24, "purge48": 48}  # embargo hours

def run_wf(X, y, times, folds, variant):
    """Returns list of (fold, test_idx, p) and train-size accounting."""
    n = len(X)
    models = make_ensemble()
    out = []
    accounting = []
    embargo = VARIANTS[variant]
    for fi, b in enumerate(folds):
        s = int(n * b)
        e = min(n, s + int(n * 0.10))
        if e - s < 100:
            continue
        T_s = times.iloc[s]
        train_mask = np.arange(n) < s
        n_train_before = int(train_mask.sum())
        if embargo is not None:
            cutoff = T_s - pd.Timedelta(hours=24 + embargo)
            keep = (times <= cutoff).to_numpy() | (np.arange(n) >= s)
            train_mask = train_mask & keep
        n_train_after = int(train_mask.sum())
        accounting.append({"fold": fi, "b": b, "test_n": int(e - s),
                           "train_before": n_train_before, "train_after": n_train_after,
                           "purged_rows": n_train_before - n_train_after,
                           "test_start": str(T_s), "test_end": str(times.iloc[e - 1])})
        p = ensemble_proba(models, X.to_numpy()[train_mask], y.to_numpy()[train_mask],
                           X.to_numpy()[s:e])
        out.append((fi, np.arange(s, e), p))
    return out, accounting

def run_shuffled(X, y, seed=0):
    from sklearn.model_selection import StratifiedKFold
    models = make_ensemble()
    oof = np.full(len(y), np.nan)
    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
    for tr, te in skf.split(X, y):
        oof[te] = ensemble_proba(models, X.to_numpy()[tr], y.to_numpy()[tr], X.to_numpy()[te])
    return oof

# ---------------------------------------------------------------- DSR (Bailey & Lopez de Prado 2014)
def deflated_sharpe(sr, T, sk, ku, N):
    gamma = 0.5772156649
    var_sr = (1 - sk * sr + (ku - 1) / 4 * sr * sr) / (T - 1)
    sd_sr = math.sqrt(var_sr)
    if N <= 1:
        # BLP max-statistic approximation is degenerate at N=1 (Phi^-1(0) = -inf);
        # with a single trial there is no selection bias, so SR0 = 0 (null mean).
        sr0 = 0.0
    else:
        z_N = norm.ppf(1 - 1 / N)
        z_Ne = norm.ppf(1 - 1 / (N * math.e))
        sr0 = sd_sr * ((1 - gamma) * z_N + gamma * z_Ne)
    dsr = float(norm.cdf((sr - sr0) / sd_sr))
    return {"SR": float(sr), "T": int(T), "skew": float(sk), "kurt": float(ku),
            "N_trials": int(N), "SR0": float(sr0), "DSR": dsr,
            "P_false_positive": float(1 - dsr)}

def main():
    t0 = time.time()
    results = {"protocols": {}, "shuffled": {}, "strategy": {}, "notes": []}
    frames = {}
    for coin in COINS:
        df = load_klines(coin)
        X, y, ret24, times, closes = scanner_features(df)
        frames[coin] = {"X": X, "y": y, "ret24": ret24, "times": times, "close": closes}
        n = len(X)
        gaps = df["close_time"].diff().dt.total_seconds().div(3600)
        log(f"{coin}: klines={len(df)} frame_rows={n} "
            f"{times.iloc[0]} -> {times.iloc[-1]} pos_rate={y.mean():.3f} "
            f"max_gap_h={gaps.max():.0f}")
    # ---- protocols A and B, all variants
    oos_store = {}  # (proto, variant, coin) -> (test_idx, p, y) for strategy/DSR
    for proto, folds in FOLDS.items():
        for variant in VARIANTS:
            pooled_y, pooled_p = [], []
            per_coin = {}
            acct_all = {}
            for coin in COINS:
                fr = frames[coin]
                out, acct = run_wf(fr["X"], fr["y"], fr["times"], folds, variant)
                acct_all[coin] = acct
                ys, ps, idxs = [], [], []
                for fi, idx, p in out:
                    ys.append(fr["y"].to_numpy()[idx]); ps.append(p); idxs.append(idx)
                y_c = np.concatenate(ys); p_c = np.concatenate(ps); i_c = np.concatenate(idxs)
                oos_store[(proto, variant, coin)] = (i_c, p_c, y_c)
                per_coin[coin] = summarize(y_c, p_c)
                pooled_y.append(y_c); pooled_p.append(p_c)
                log(f"  {proto}/{variant} {coin}: auc={per_coin[coin]['auc']:.3f} "
                    f"[{per_coin[coin]['auc_lo']:.3f},{per_coin[coin]['auc_hi']:.3f}] "
                    f"acc={per_coin[coin]['acc']:.3f} base={per_coin[coin]['baseline']:.3f} "
                    f"n={per_coin[coin]['n']}")
            y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
            pooled = summarize(y_p, p_p)
            # effective independent n: distinct test days
            days = set()
            for coin in COINS:
                fr = frames[coin]
                for fi, b in enumerate(folds):
                    s = int(len(fr["X"]) * b); e = min(len(fr["X"]), s + int(len(fr["X"]) * 0.10))
                    days |= set(fr["times"].iloc[s:e].dt.date)
            pooled["test_days"] = len(days)
            results["protocols"][f"{proto}/{variant}"] = {
                "per_coin": per_coin, "pooled": pooled, "accounting": acct_all}
            log(f"== {proto}/{variant} POOLED: auc={pooled['auc']:.3f} "
                f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
                f"base={pooled['baseline']:.3f} n={pooled['n']} test_days={pooled['test_days']}")
            # stash OOS predictions for protocol B (strategy/DSR basis) once per variant
            if proto == "B":
                np.savez(os.path.join(OUT, f"oos_B_{variant}.npz"), **{
                    f"{c}_idx": oos_store[("B", variant, c)][0] for c in COINS} | {
                    f"{c}_p": oos_store[("B", variant, c)][1] for c in COINS} | {
                    f"{c}_y": oos_store[("B", variant, c)][2] for c in COINS})
    # ---- protocol C: shuffled CV (leakage demo only)
    oofs = {}
    for coin in COINS:
        fr = frames[coin]
        oof = run_shuffled(fr["X"], fr["y"])
        oofs[coin] = oof
        s = summarize(fr["y"].to_numpy(), oof)
        results["shuffled"][coin] = s
        log(f"  C/shuffled {coin}: auc={s['auc']:.3f} [{s['auc_lo']:.3f},{s['auc_hi']:.3f}] "
            f"acc={s['acc']:.3f} base={s['baseline']:.3f} n={s['n']}")
    y_p = np.concatenate([frames[c]["y"].to_numpy() for c in COINS])
    results["shuffled"]["POOLED"] = summarize(y_p, np.concatenate([oofs[c] for c in COINS]))
    log(f"== C/shuffled POOLED: auc={results['shuffled']['POOLED']['auc']:.3f} "
        f"acc={results['shuffled']['POOLED']['acc']:.3f}")
    with open(os.path.join(OUT, "harness_results.json"), "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    log(f"done in {time.time()-t0:.0f}s")
    return results

if __name__ == "__main__":
    main()
