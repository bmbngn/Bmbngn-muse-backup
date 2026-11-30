#!/usr/bin/env python3
"""Guo long-short portfolio backtest on 1m klines (chronological OOS only).

FIXED DEFINITIONS (written before running):
- Model: per-coin OLS for the h-minute target y^(h), features = own + cross
  1m lags 0..5 + trailing 5m/10m returns (same as leadlag.py), fitted on the
  first 70% of the timeline, FROZEN for the test window (last 30%, starting
  max(10, h) min after the train end: purge + embargo for the horizon).
  Variants: 'full' (own+cross), 'cross' (other coins' lags only — isolates
  Guo's spillover claim), 'own' (own lags only — microstructure control).
- Rebalance: every h minutes (the paper's frequency is h=5) at the bar close.
  Realised return is the NEXT h minutes (not 5 min): a 60-min rebalance
  holds the position for 60 min and is credited the full 60-min move.
  (An earlier draft credited only the first 5 min of each hour — fixed.)
- Costs: turnover_t = sum_i |w_i,t - w_i,t-1| (entry from 0 at the first bar
  counts). cost_t = turnover_t * fee_per_side, with fee_per_side =
  0.075% (conservative: 0.15% round-trip / 2) and 0.05% (realistic perp taker).
  Verdict uses the conservative fee.
- Daily aggregation on UTC calendar days. Metrics: mean gross/net return/day,
  annualised Sharpe (sqrt(365)), max drawdown of cumulative net, mean
  turnover/day, mean trades/day (coin-weight changes per day), T = test days.
- Deflated Sharpe (Bailey & Lopez de Prado 2014) on DAILY net returns at
  N=50 and N=200 (also N=1,10,1000 for the table); N=1 uses SR0=0 — the
  standard formula is degenerate at N=1 (documented in flores-harness).
  Formula copied verbatim from validation-harness/strategy.py.

Outputs portfolio_results.json.
"""
import os, sys, json, math
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leadlag import load_npz, logret, build_features  # noqa: E402

OUT = os.path.expanduser("~/workspace/gate-scanner/research/guo-spillovers")
FEE_CONSERVATIVE = 0.00075  # 0.15% round-trip / 2 per side
FEE_REALISTIC = 0.0005      # 0.05% per side taker


def deflated_sharpe(sr, T, sk, ku, N):
    gamma = 0.5772156649
    var_sr = (1 - sk * sr + (ku - 1) / 4 * sr * sr) / (T - 1)
    sd_sr = math.sqrt(var_sr)
    if N <= 1:
        sr0 = 0.0
    else:
        z_N = norm.ppf(1 - 1 / N)
        z_Ne = norm.ppf(1 - 1 / (N * math.e))
        sr0 = sd_sr * ((1 - gamma) * z_N + gamma * z_Ne)
    dsr = float(norm.cdf((sr - sr0) / sd_sr))
    return {"SR_daily": float(sr), "SR_annualised": float(sr * math.sqrt(365)),
            "T_days": int(T), "skew": float(sk), "kurtosis": float(ku),
            "N_trials": int(N), "SR0_daily": float(sr0),
            "DSR": dsr, "P_false_positive": float(1 - dsr)}


def fit_ols(Xtr, ytr, mtr):
    p = Xtr.shape[1]
    XtX = np.zeros((p, p))
    Xty = np.zeros(p)
    idx = np.where(mtr)[0]
    CH = 100_000
    for s in range(0, len(idx), CH):
        ii = idx[s:s + CH]
        Xc = Xtr[ii]
        XtX += Xc.T @ Xc
        Xty += Xc.T @ ytr[ii]
    return np.linalg.solve(XtX + 1e-8 * np.eye(p), Xty)


def fit_ols_chunked(idxs_tr, ytr, mtr, design_rows):
    """OLS via normal equations; design rows supplied by a callable so the
    full matrix is never materialised. ytr is aligned with idxs_tr."""
    tr_rows = np.where(mtr)[0]
    p = design_rows(idxs_tr[:1]).shape[1]
    XtX = np.zeros((p, p))
    Xty = np.zeros(p)
    CH = 100_000
    for s in range(0, len(tr_rows), CH):
        ii = idxs_tr[tr_rows[s:s + CH]]
        Xc = design_rows(ii)
        XtX += Xc.T @ Xc
        Xty += Xc.T @ ytr[tr_rows[s:s + CH]]
    return np.linalg.solve(XtX + 1e-8 * np.eye(p), Xty)


def run(coins, rebalance_min, mode="full"):
    times = {}
    closes = {}
    for c in coins:
        t, cl = load_npz(c)
        times[c] = t
        closes[c] = cl
    t0 = times[coins[0]]
    assert all(np.array_equal(t0, times[c]) for c in coins)
    n = len(t0)
    h = rebalance_min
    split = int(n * 0.70)
    test_start = split + max(10, h)
    rets = {c: logret(closes[c]) for c in coins}
    feats = build_features(rets)
    # h-minute target
    targets = {}
    for c in coins:
        y = np.full(n, np.nan)
        y[:-h] = np.log(closes[c][h:] / closes[c][:-h])
        targets[c] = y
    # rebalance grid: times where (minute-of-day) % h == 0, in test window
    dt = pd.to_datetime(t0, unit="s", utc=True)
    grid_mask = (dt.minute % h == 0) & (np.arange(n) >= test_start) & (np.arange(n) < n - h)
    grid = np.where(grid_mask)[0]
    # fit per-coin OLS on train (rows < split), predict on grid.
    # Design rows are built in 100k-row chunks and never materialised
    # whole (6 coins x 1.17M rows x 49 cols float64 is 460MB; the first
    # 6-coin run materialised it and thrashed until the session was killed).
    N = len(coins)
    preds = np.full((len(grid), N), np.nan)
    for ci, c in enumerate(coins):
        def design_rows(ii, mode=mode):
            own = feats[c][ii].astype(np.float64)
            if mode == "full":
                cross = np.column_stack([feats[j][ii].astype(np.float64) for j in coins if j != c])
                return np.column_stack([own, cross, np.ones(len(ii))])
            if mode == "cross":
                cross = np.column_stack([feats[j][ii].astype(np.float64) for j in coins if j != c])
                return np.column_stack([cross, np.ones(len(ii))])
            return np.column_stack([own, np.ones(len(ii))])  # own
        y = targets[c]
        tr = np.arange(0, split)
        # valid train rows: y not NaN and no NaN in design
        mtr = ~np.isnan(y[tr])
        for s in range(0, len(tr), 100_000):
            ii = tr[s:s + 100_000]
            mtr[s:s + 100_000] &= ~np.isnan(design_rows(ii)).any(axis=1)
        beta = fit_ols_chunked(tr, y[tr], mtr, design_rows)
        for s in range(0, len(grid), 100_000):
            ii = grid[s:s + 100_000]
            preds[s:s + 100_000, ci] = design_rows(ii) @ beta
    # weights and realised returns
    W = np.sign(preds) / N
    W[preds == 0] = 0.0
    Y = np.column_stack([targets[c][grid] for c in coins])
    m = ~np.isnan(Y).any(axis=1)
    W, Y, preds = W[m], Y[m], preds[m]
    grid = grid[m]
    gross_5m = np.sum(W * Y, axis=1)
    # turnover: |w_t - w_{t-1}| summed over coins; first bar from 0
    Wprev = np.vstack([np.zeros((1, N)), W[:-1]])
    turnover = np.sum(np.abs(W - Wprev), axis=1)
    n_changes = np.sum(W != Wprev, axis=1)  # coin-weight changes per rebalance
    dates = pd.to_datetime(t0[grid], unit="s", utc=True).date
    df = pd.DataFrame({"date": dates, "gross": gross_5m,
                       "turnover": turnover, "changes": n_changes})
    out = {}
    for label, fee in (("net_conservative_0.15pct_rt", FEE_CONSERVATIVE),
                       ("net_realistic_0.05pct_side", FEE_REALISTIC)):
        net_5m = gross_5m - turnover * fee
        df[label] = net_5m
        daily = df.groupby("date")[label].sum()
        r = daily.to_numpy(dtype=float)
        T = len(r)
        sr = float(r.mean() / r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        sk, ku = float(skew(r)), float(kurtosis(r, fisher=False))
        cum = np.cumprod(1 + r)
        dd = float((np.maximum.accumulate(cum) - cum).max() / np.maximum.accumulate(cum).max()) if len(cum) else 0.0
        # max drawdown as fraction of peak
        peak = np.maximum.accumulate(cum)
        mdd = float(np.max((peak - cum) / peak))
        out[label] = {
            "T_days": T, "mean_daily_pct": float(r.mean() * 100),
            "std_daily_pct": float(r.std(ddof=1) * 100),
            "total_return_pct": float((np.prod(1 + r) - 1) * 100),
            "SR_daily": sr, "SR_annualised": sr * math.sqrt(365),
            "max_drawdown_pct": mdd * 100,
            "mean_turnover_per_day": float(df.groupby("date")["turnover"].sum().mean()),
            "mean_trades_per_day": float(df.groupby("date")["changes"].sum().mean()),
            "n_rebalances": int(len(df)),
            "DSR_by_N": {str(Nn): deflated_sharpe(sr, T, sk, ku, Nn) for Nn in (1, 10, 50, 200, 1000)},
        }
    # gross daily too
    daily_g = df.groupby("date")["gross"].sum()
    rg = daily_g.to_numpy(dtype=float)
    out["gross"] = {
        "T_days": len(rg), "mean_daily_pct": float(rg.mean() * 100),
        "std_daily_pct": float(rg.std(ddof=1) * 100),
        "total_return_pct": float((np.prod(1 + rg) - 1) * 100),
        "SR_daily": float(rg.mean() / rg.std(ddof=1)),
        "SR_annualised": float(rg.mean() / rg.std(ddof=1) * math.sqrt(365)),
    }
    out["n_test_days"] = int(len(np.unique(dates)))
    return out


def main(coins):
    res = {"coins": coins, "window": ["2024-09-01", "2026-11-26"],
           "train_frac": 0.70, "purge_embargo_min": "max(10, horizon)",
           "weights": "sign(pred)/N equal-weight long-short",
           "fees": {"conservative_per_side_pct": FEE_CONSERVATIVE * 100,
                    "realistic_per_side_pct": FEE_REALISTIC * 100}}
    for rb, mode in ((5, "full"), (5, "cross"), (5, "own"), (60, "full")):
        key = f"rebalance_{rb}min_{mode}"
        res[key] = run(coins, rb, mode)
        print(f"{key}:", json.dumps(res[key], indent=1, default=str), flush=True)
    with open(os.path.join(OUT, "portfolio_results.json"), "w") as f:
        json.dump(res, f, indent=2, default=str)
    print("PORTFOLIO DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
