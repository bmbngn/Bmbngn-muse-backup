"""HAR-RV OOS forecasting: HAR / Log-HAR / AR(1) / yesterday / 22d-mean / GARCH(1,1)
+ v10-style current-regime forecast. Target: next-day RV from 15m log-returns (pp).

Design (fixed before running):
- RV_d = RV_t, RV_w = mean(RV_{t-4..t}), RV_m = mean(RV_{t-21..t}); target RV_{t+1}.
- Primary: 500-day rolling OLS, refit daily. OOS starts after 500+22 days.
  Sensitivity: expanding window (same refit cadence).
- GARCH(1,1) on daily close-to-close log returns, MLE via scipy, re-fit every
  25 OOS days on the expanding window; forecast sigma_{t+1}.
- v10-style forecast: mean|1h ret| over last 24h * sqrt(24) * sqrt(pi/2) (normal
  mean-abs -> sigma conversion), using the day just ended.
- Metrics: RMSE/MAE (pp), Mincer-Zarnowitz R2, Diebold-Mariano vs HAR (HAC lag 5).
- Extra: P(|next-day close-to-close move| >= 3%) on top-quartile forecast-sigma
  days vs base rate (Wilson 95% CI).
"""
import os, json
import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
WINDOW = 500
RV_COL = "rv15"


def design(df):
    rv = df[RV_COL]
    X = pd.DataFrame({
        "rv_d": rv,
        "rv_w": rv.rolling(5).mean(),
        "rv_m": rv.rolling(22).mean(),
    })
    y = rv.shift(-1)
    return X, y


def ols_fit_predict(Xtr, ytr, Xte):
    Xd = np.column_stack([np.ones(len(Xtr)), Xtr])
    beta, *_ = np.linalg.lstsq(Xd, ytr, rcond=None)
    return float(np.dot(np.r_[1.0, Xte], beta)), beta


def garch_fit(returns):
    """MLE GARCH(1,1) on daily log returns (percent). Returns (omega, alpha, beta)."""
    r = np.asarray(returns, dtype=float)
    r = r - r.mean()
    var0 = np.var(r)
    def nll(p):
        om, al, be = p
        if om <= 0 or al < 0 or be < 0 or al + be >= 0.999:
            return 1e10
        h = np.empty_like(r)
        h[0] = var0
        for i in range(1, len(r)):
            h[i] = om + al * r[i - 1] ** 2 + be * h[i - 1]
        h = np.maximum(h, 1e-8)
        return 0.5 * np.sum(np.log(h) + r ** 2 / h)
    res = minimize(nll, [var0 * 0.05, 0.08, 0.90], method="Nelder-Mead",
                   options={"maxiter": 2000, "xatol": 1e-6, "fatol": 1e-6})
    return res.x


def garch_forecast(returns, params):
    om, al, be = params
    r = np.asarray(returns, dtype=float)
    r = r - r.mean()
    h = np.var(r)
    for i in range(1, len(r)):
        h = om + al * r[i - 1] ** 2 + be * h
    # one-step-ahead: h_{t+1} = om + al*r_t^2 + be*h_t ; r_t is last return
    h_next = om + al * r[-1] ** 2 + be * h
    return float(np.sqrt(max(h_next, 0)))


def dm_test(e1, e2, lag=5):
    """Diebold-Mariano on squared-error loss differential. Returns (stat, p)."""
    from scipy.stats import norm
    d = np.asarray(e1) ** 2 - np.asarray(e2) ** 2
    n = len(d)
    mean = d.mean()
    gamma = [np.mean((d[:n - k] - mean) * (d[k:] - mean)) for k in range(lag + 1)]
    var = (gamma[0] + 2 * sum((1 - k / (lag + 1)) * gamma[k] for k in range(1, lag + 1))) / n
    stat = mean / np.sqrt(max(var, 1e-12))
    return float(stat), float(2 * norm.sf(abs(stat)))


def mz_r2(y, f):
    X = np.column_stack([np.ones(len(f)), f])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    return float(1 - np.sum(resid ** 2) / np.sum((y - y.mean()) ** 2))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)


def run_coin(coin, window=WINDOW):
    df = pd.read_csv(os.path.join(HERE, f"daily_{coin}.csv"), index_col=0, parse_dates=True)
    X, y = design(df)
    rv = df[RV_COL].values
    ret = df["ret"].values  # close-to-close daily %, NaN first
    mabs = df["mabs1h"].values
    dates = df.index
    n = len(df)
    # first forecastable index: need 22 days of RV history + window of design rows
    start = window + 22
    models = ["har", "loghar", "ar1", "yesterday", "mean22", "garch", "v10style"]
    fc = {m: [] for m in models}
    actual, fdates = [], []
    garch_params, garch_next_fit = None, start
    for t in range(start, n - 1):  # forecast RV_{t+1}; t is last known day
        tr = slice(t - window, t)  # design rows with known y (y = RV_{t+1} of row t-... )
        # design row i uses RV up to day i and targets RV_{i+1}; train rows i in [t-window, t-1]
        Xtr = X.iloc[t - window:t].values
        ytr = y.iloc[t - window:t].values
        ok = ~np.isnan(Xtr).any(axis=1) & ~np.isnan(ytr)
        Xtr, ytr = Xtr[ok], ytr[ok]
        xt = X.iloc[t].values  # today's RV_d/w/m -> forecast tomorrow
        # HAR
        f_har, _ = ols_fit_predict(Xtr, ytr, xt)
        fc["har"].append(max(f_har, 0.05))
        # Log-HAR
        lXtr = np.log(np.maximum(Xtr, 1e-6))
        lytr = np.log(np.maximum(ytr, 1e-6))
        f_lh, _ = ols_fit_predict(lXtr, lytr, np.log(np.maximum(xt, 1e-6)))
        fc["loghar"].append(max(float(np.exp(f_lh)), 0.05))
        # AR(1)
        ar_tr = np.column_stack([rv[t - window:t]])
        ar_y = rv[t - window + 1:t + 1]
        okar = ~np.isnan(ar_y)
        f_ar, _ = ols_fit_predict(ar_tr[okar], ar_y[okar], np.array([rv[t]]))
        fc["ar1"].append(max(f_ar, 0.05))
        # baselines
        fc["yesterday"].append(rv[t])
        fc["mean22"].append(float(np.nanmean(rv[t - 21:t + 1])))
        # GARCH: re-fit every 25 OOS days on expanding window of daily returns
        if garch_params is None or t >= garch_next_fit:
            rtr = ret[1:t + 1]
            rtr = rtr[~np.isnan(rtr)]
            try:
                garch_params = garch_fit(rtr)
            except Exception:
                garch_params = (np.var(rtr) * 0.05, 0.08, 0.90)
            garch_next_fit = t + 25
        rtr = ret[1:t + 1]
        rtr = rtr[~np.isnan(rtr)]
        fc["garch"].append(garch_forecast(rtr, garch_params))
        # v10-style: today's mean|1h ret| scaled to a day
        fc["v10style"].append(float(mabs[t] * np.sqrt(24) * np.sqrt(np.pi / 2) * 100))
        actual.append(rv[t + 1])
        fdates.append(dates[t + 1])
    out = pd.DataFrame({"date": fdates, "actual": actual,
                        **{m: fc[m] for m in models}})
    return out


def metrics(out):
    y = out["actual"].values
    res = {}
    for m in out.columns[2:]:
        f = out[m].values
        e = y - f
        res[m] = {
            "rmse": float(np.sqrt(np.mean(e ** 2))),
            "mae": float(np.mean(np.abs(e))),
            "mz_r2": mz_r2(y, f),
            "corr": float(np.corrcoef(y, f)[0, 1]),
        }
    # DM vs HAR
    for m in out.columns[2:]:
        if m == "har":
            continue
        stat, p = dm_test(y - out["har"].values, y - out[m].values)
        res[m]["dm_vs_har_stat"] = stat
        res[m]["dm_vs_har_p"] = p
    return res


def big_move_hit(out, model="har"):
    """P(|next-day move| >= 3%) on top-quartile forecast-sigma days vs base."""
    # need daily returns aligned to forecast dates: reload ret by date
    return None  # computed separately with ret series


if __name__ == "__main__":
    all_out, all_met = {}, {}
    for c in COINS:
        out = run_coin(c)
        out.to_csv(os.path.join(HERE, f"har_forecasts_{c}.csv"), index=False)
        met = metrics(out)
        all_out[c], all_met[c] = out, met
        print(f"\n{c}: OOS n={len(out)} ({out['date'].iloc[0].date()} -> {out['date'].iloc[-1].date()})")
        for m, v in met.items():
            extra = f" | DM vs HAR {v.get('dm_vs_har_stat', 0):+.2f} (p={v.get('dm_vs_har_p', 1):.3f})" if m != "har" else ""
            print(f"  {m:10s} RMSE {v['rmse']:.3f}  MAE {v['mae']:.3f}  MZ R2 {v['mz_r2']:.3f}  corr {v['corr']:.3f}{extra}")
    json.dump(all_met, open(os.path.join(HERE, "har_metrics.json"), "w"), indent=2)
    # pooled
    rows = []
    for c, out in all_out.items():
        o = out.copy(); o["coin"] = c; rows.append(o)
    pooled = pd.concat(rows)
    y = pooled["actual"].values
    print("\nPOOLED (errors concatenated across coins):")
    for m in ["har", "loghar", "ar1", "yesterday", "mean22", "garch", "v10style"]:
        f = pooled[m].values
        e = y - f
        print(f"  {m:10s} RMSE {np.sqrt(np.mean(e**2)):.3f}  MAE {np.mean(np.abs(e)):.3f}  MZ R2 {mz_r2(y, f):.3f}")
    print("\nMean per-coin RMSE ratio vs yesterday-only:")
    for m in all_met["BTC"].keys():
        ratios = [all_met[c][m]["rmse"] / all_met[c]["yesterday"]["rmse"] for c in COINS]
        print(f"  {m:10s} mean ratio {np.mean(ratios):.3f}  ratios {['%.3f' % r for r in ratios]}")
