#!/usr/bin/env python3
"""Guo et al. (2024) lead-lag replication on 1m Binance spot klines.

FIXED DEFINITIONS (written before running):
- Universe: coins passed on argv (core BTC ETH BNB; extended + PEPE SOL LINK).
- Returns: 1m log returns r_t = ln(c_t / c_{t-1}).
- Target for focal coin i at time t, horizon h in {1,5,10} min:
    y_{i,t}^{(h)} = ln(c_{t+h} / c_t)   (return over bars t..t+h-1, known only after t+h)
- Predictors at time t (all from bars closed <= t, no lookahead):
    own:  r_{i,t}..r_{i,t-5}, trailing-5m return, trailing-10m return   (8)
    cross per other coin j: same 8 features.
- Analysis A: pairwise lagged correlations corr(y_{i,t}^{(h)}, r_{j,t-k}), k=0..10,
  plus contemporaneous corr as the base-rate anchor. Pooled across ordered
  pairs; CI by day-blocked bootstrap (500 reps, resampling calendar days).
- Analysis B: OOS OLS regression, chronological 70/30 split. Purge + embargo:
  test rows start 10 min after the train end (horizon max 10 min), so no train
  target window overlaps any test target window. Full model (own+cross) vs
  own-only baseline. Metrics: OOS R^2, dR^2 vs baseline, Diebold-Mariano on
  squared-error loss (HAC lag 2h), sign hit rate vs 50%.
- Effective n reported in DAYS, not rows (rows share most of their window).

Outputs leadlag_results.json.
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats

OUT = os.path.expanduser("~/workspace/gate-scanner/research/guo-spillovers")
HORIZONS = [1, 5, 10]
LAGS = list(range(0, 11))
N_BOOT = 500
SEED = 20261127

def load_npz(sym):
    z = np.load(os.path.join(OUT, f"{sym.lower()}_1m.npz"))
    return z["t"], z["close"].astype(np.float64)

def logret(close):
    r = np.full(len(close), np.nan)
    r[1:] = np.log(close[1:] / close[:-1])
    return r

def roll_sum(r, w):
    """sum of last w 1m returns ending at t (inclusive of r_t), NaN if incomplete."""
    out = np.full(len(r), np.nan)
    cs = np.nancumsum(np.where(np.isnan(r), 0.0, r))
    idx = np.arange(len(r))
    # sum r[t-w+1..t]
    prev = np.where(idx - w >= 0, cs[np.maximum(idx - w, 0)], 0.0)
    out = cs - prev
    out[:w] = np.nan
    out[np.isnan(r)] = np.nan
    return out

def build_features(rets):
    """rets: dict coin -> 1m log returns (float64, NaN at 0).
    Returns dict coin -> feature matrix (n, 8) float32: lags0..5,
    trailing-5m, trailing-10m (all ending at or before bar t, hence known
    at time t). float32 halves the memory footprint (6 coins x 1.17M rows)."""
    feats = {}
    for c, r in rets.items():
        r5 = roll_sum(r, 5)
        r10 = roll_sum(r, 10)
        cols = [np.roll(r, k) for k in range(0, 6)] + [r5, r10]
        # np.roll wraps around; fix first rows to NaN
        M = np.column_stack(cols).astype(np.float32)
        M[:11, :] = np.nan
        feats[c] = M
    return feats

def main(coins):
    rng = np.random.default_rng(SEED)
    times = {}
    closes = {}
    for c in coins:
        t, cl = load_npz(c)
        times[c] = t
        closes[c] = cl
    t0 = times[coins[0]]
    assert all(np.array_equal(t0, times[c]) for c in coins), "time grids differ"
    dates = pd.to_datetime(t0, unit="s", utc=True).date
    uniq_days = np.array(sorted(set(dates)))
    n_days = len(uniq_days)
    day_id = np.searchsorted(uniq_days, dates)

    rets = {c: logret(closes[c]) for c in coins}
    feats = build_features(rets)
    # targets: y^{(h)} at t = sum of r[t..t+h-1] = ln(c[t+h]/c[t])
    targets = {}
    for c in coins:
        targets[c] = {}
        for h in HORIZONS:
            y = np.full(len(t0), np.nan)
            y[:-h] = np.log(closes[c][h:] / closes[c][:-h])
            targets[c][h] = y

    # ---------- Analysis A: pairwise lagged correlations ----------
    # per-day correlations for pooled CI; full-sample pooled point estimate.
    corr_A = {}
    for h in HORIZONS:
        for k in LAGS:
            vals = []
            for j in coins:
                for i in coins:
                    if i == j:
                        continue
                    x = np.roll(rets[j], k) if k > 0 else rets[j]
                    if k > 0:
                        x[:k] = np.nan
                    y = targets[i][h]
                    m = ~(np.isnan(x) | np.isnan(y))
                    vals.append(np.corrcoef(x[m], y[m])[0, 1])
            corr_A[(h, k)] = float(np.mean(vals))
    # contemporaneous base: corr(r_i,t , r_j,t)
    cont = []
    for j in coins:
        for i in coins:
            if i == j:
                continue
            m = ~(np.isnan(rets[i]) | np.isnan(rets[j]))
            cont.append(np.corrcoef(rets[i][m], rets[j][m])[0, 1])
    corr_A["contemporaneous"] = float(np.mean(cont))

    # day-blocked bootstrap CI for pooled lagged corr, h=1,5,10, k=0..10
    # per-day pooled correlation (average across ordered pairs within the day)
    def per_day_pooled(h, k):
        out = np.full(n_days, np.nan)
        for d in range(n_days):
            m_d = day_id == d
            vals = []
            for j in coins:
                for i in coins:
                    if i == j:
                        continue
                    x = np.roll(rets[j], k) if k > 0 else rets[j]
                    if k > 0:
                        x[:k] = np.nan
                    y = targets[i][h]
                    m = m_d & ~(np.isnan(x) | np.isnan(y))
                    if m.sum() > 1000:
                        vals.append(np.corrcoef(x[m], y[m])[0, 1])
            if vals:
                out[d] = np.mean(vals)
        return out
    boot_ci = {}
    for h in HORIZONS:
        for k in [0, 1, 2, 5, 10]:
            pd_arr = per_day_pooled(h, k)
            ok = ~np.isnan(pd_arr)
            arr = pd_arr[ok]
            boots = [np.mean(rng.choice(arr, size=len(arr), replace=True)) for _ in range(N_BOOT)]
            boot_ci[f"h{h}_k{k}"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)),
                                     int(ok.sum())]

    # ---------- Analysis B: OOS OLS regression ----------
    # NOTE: the design matrix is built in 100k-row chunks and never
    # materialised whole (6 coins x 822k train rows x 49 cols float64
    # is 322MB; the first 6-coin run materialised it and thrashed).
    n = len(t0)
    split = int(n * 0.70)
    # purge/embargo: test starts 10 min after train end
    test_start = split + 10
    test_idx = np.arange(test_start, n - 10)  # need y defined (h<=10)

    def design_rows(focal, idxs):
        """Design matrix rows for arbitrary row indices (own 8 + cross 8
        per other coin + intercept), built chunk-free per call."""
        cols = [feats[focal][idxs]]
        for j in coins:
            if j != focal:
                cols.append(feats[j][idxs])
        return np.column_stack(cols + [np.ones(len(idxs))])

    def fit_predict_chunked(focal, idxs_tr, ytr, mtr, idxs_te):
        p = 8 * len(coins) + 1
        XtX = np.zeros((p, p))
        Xty = np.zeros(p)
        tr_rows = np.where(mtr)[0]
        CH = 100_000
        for s in range(0, len(tr_rows), CH):
            ii = idxs_tr[tr_rows[s:s + CH]]
            Xc = design_rows(focal, ii).astype(np.float64)
            XtX += Xc.T @ Xc
            Xty += Xc.T @ ytr[tr_rows[s:s + CH]]
        beta = np.linalg.solve(XtX + 1e-8 * np.eye(p), Xty)
        pred = np.empty(len(idxs_te))
        for s in range(0, len(idxs_te), CH):
            ii = idxs_te[s:s + CH]
            pred[s:s + CH] = design_rows(focal, ii).astype(np.float64) @ beta
        return pred

    reg_B = {}
    for h in HORIZONS:
        for i in coins:
            y = targets[i][h]
            ytr, yte = y[np.arange(0, split)], y[test_idx]
            # masks need the design; check NaN per chunk instead of whole X
            def valid_mask(idxs, focal=i):
                ok = ~np.isnan(y[idxs])
                for s in range(0, len(idxs), 100_000):
                    ii = idxs[s:s + 100_000]
                    ok[s:s + 100_000] &= ~np.isnan(design_rows(focal, ii)).any(axis=1)
                return ok
            mtr = valid_mask(np.arange(0, split))
            mte = valid_mask(test_idx)
            pred_full = fit_predict_chunked(i, np.arange(0, split), ytr, mtr, test_idx)
            # own-only baseline: refit with own 8 + intercept only
            p_base = 9
            XtX = np.zeros((p_base, p_base))
            Xty = np.zeros(p_base)
            tr_rows = np.where(mtr)[0]
            for s in range(0, len(tr_rows), 100_000):
                ii = tr_rows[s:s + 100_000]
                Xc = np.column_stack([feats[i][ii].astype(np.float64), np.ones(len(ii))])
                XtX += Xc.T @ Xc
                Xty += Xc.T @ ytr[ii]
            beta_b = np.linalg.solve(XtX + 1e-8 * np.eye(p_base), Xty)
            pred_base = np.empty(len(test_idx))
            for s in range(0, len(test_idx), 100_000):
                ii = test_idx[s:s + 100_000]
                pred_base[s:s + 100_000] = np.column_stack(
                    [feats[i][ii].astype(np.float64), np.ones(len(ii))]) @ beta_b
            yv = yte[mte]
            pf, pb = pred_full[mte], pred_base[mte]
            mse_full = float(np.mean((yv - pf) ** 2))
            mse_base = float(np.mean((yv - pb) ** 2))
            var_y = float(np.var(yv))
            r2_full = 1 - mse_full / var_y
            r2_base = 1 - mse_base / var_y
            # Diebold-Mariano on squared-error loss, HAC lag 2h
            d = (yv - pb) ** 2 - (yv - pf) ** 2
            dm = dm_test(d, 2 * h)
            hit_full = float(np.mean(np.sign(pf) == np.sign(yv)))
            hit_base = float(np.mean(np.sign(pb) == np.sign(yv)))
            reg_B[f"{i}_h{h}"] = {
                "n_test_rows": int(mte.sum()), "n_test_days": int(len(np.unique(day_id[test_idx][mte]))),
                "r2_full": r2_full, "r2_base_own_only": r2_base, "d_r2": r2_full - r2_base,
                "dm_stat": dm[0], "dm_p": dm[1],
                "hit_full": hit_full, "hit_base": hit_base, "var_y": var_y,
            }

    res = {
        "coins": coins, "window": ["2024-09-01", "2026-11-26"], "n_rows": n, "n_days": n_days,
        "split": {"train_frac": 0.70, "test_start_row": test_start, "purge_embargo_min": 10},
        "analysis_A_pooled_lagged_corr": {f"h{kk[0]}_k{kk[1]}": v for kk, v in corr_A.items() if isinstance(kk, tuple)},
        "analysis_A_contemporaneous_corr": corr_A["contemporaneous"],
        "analysis_A_day_blocked_boot_CI": boot_ci,
        "analysis_B_oos_regression": reg_B,
    }
    with open(os.path.join(OUT, "leadlag_results.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps({k: v for k, v in res.items() if k != "analysis_B_oos_regression"}, indent=2))
    print("REGRESSION:")
    for k, v in reg_B.items():
        print(k, {kk: round(vv, 5) if isinstance(vv, float) else vv for kk, vv in v.items()})

def dm_test(d, lag):
    """Diebold-Mariano statistic for loss differential d (full better if mean>0)."""
    d = np.asarray(d, dtype=np.float64)
    n = len(d)
    mean = d.mean()
    gamma0 = d.var(ddof=1)
    var = gamma0
    for l in range(1, lag + 1):
        g = np.mean((d[l:] - mean) * (d[:-l] - mean))
        var += 2 * (1 - l / (lag + 1)) * g
    se = np.sqrt(var / n)
    stat = mean / se if se > 0 else 0.0
    p = 2 * (1 - stats.norm.cdf(abs(stat)))
    return float(stat), float(p)

if __name__ == "__main__":
    main(sys.argv[1:])
