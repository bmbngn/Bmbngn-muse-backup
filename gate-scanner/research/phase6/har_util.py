#!/usr/bin/env python3
"""Phase 6 group D — shared helpers: Log-HAR forecasts + validation.
Validates the Log-HAR reimplementation against har-rv/har_forecasts_BTC.csv
(window=500) before trusting it at the spec's 250-day window.
"""
import os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
HAR_DIR = "/home/hatch/workspace/gate-scanner/research/har-rv"
DATA = "/home/hatch/workspace/gate-scanner/research/data"


def daily_rv15_from_15m(d15):
    """d15: dict of 1d arrays t/o/h/l/c/v (ms). Returns DataFrame indexed by
    UTC date with rv15 (daily vol in %), close. Mirrors har-rv/load_rv.py."""
    ts = pd.to_datetime(d15["t"], unit="ms", utc=True)
    df = pd.DataFrame({"ts": ts, "close": d15["c"], "volume": d15["v"]})
    df["date"] = df["ts"].dt.date
    df["lr"] = np.log(df["close"] / df["close"].shift(1))
    df["prev_date"] = df["date"].shift(1)
    df.loc[df["date"] != df["prev_date"], "lr"] = np.nan
    g = df.groupby("date")
    out = pd.DataFrame({
        "n_bars": g.size(),
        "rv_var": g["lr"].apply(lambda s: np.nansum(s ** 2)),
        "log_volume": np.log(g["volume"].sum()),
        "close": g["close"].last(),
    })
    out = out[out["n_bars"] >= 90]
    out["rv"] = np.sqrt(out["rv_var"]) * 100.0
    out.index = pd.to_datetime(out.index)
    return out[["rv", "close"]]


def loghar_forecasts(rv, window=250):
    """rv: 1d array of daily RV (%) indexed by date (pd DatetimeIndex).
    Returns (dates, sigma_hat) where sigma_hat[k] is the Log-HAR forecast
    for date dates[k], made from data through dates[k]-1 (design row at
    t = k-1). Mirrors har-rv/har.py run_coin (loghar only).
    First forecastable index: window + 22."""
    rv = np.asarray(rv, dtype=float)
    n = len(rv)
    X = pd.DataFrame({
        "rv_d": rv,
        "rv_w": pd.Series(rv).rolling(5).mean().to_numpy(),
        "rv_m": pd.Series(rv).rolling(22).mean().to_numpy(),
    })
    y = pd.Series(rv).shift(-1).to_numpy()
    start = window + 22
    fc_dates, fc = [], []
    for t in range(start, n - 1):
        Xtr = X.iloc[t - window:t].values
        ytr = y[t - window:t]
        ok = ~np.isnan(Xtr).any(axis=1) & ~np.isnan(ytr)
        Xtr, ytr = Xtr[ok], ytr[ok]
        if len(Xtr) < 50:
            continue
        xt = X.iloc[t].values
        if np.isnan(xt).any():
            continue
        lXtr = np.log(np.maximum(Xtr, 1e-6))
        lytr = np.log(np.maximum(ytr, 1e-6))
        Xd = np.column_stack([np.ones(len(lXtr)), lXtr])
        beta, *_ = np.linalg.lstsq(Xd, lytr, rcond=None)
        f = float(np.exp(np.dot(np.r_[1.0, np.log(np.maximum(xt, 1e-6))], beta)))
        fc_dates.append(t + 1)  # forecast is for day t+1
        fc.append(max(f, 0.05))
    return np.array(fc_dates), np.array(fc)


if __name__ == "__main__":
    # Validate: window=500 on the published BTC daily file must reproduce
    # har_forecasts_BTC.csv loghar.
    df = pd.read_csv(os.path.join(HAR_DIR, "daily_BTC.csv"), index_col=0,
                     parse_dates=True)
    idx, fc = loghar_forecasts(df["rv15"].values, window=500)
    dates = df.index[idx]
    pub = pd.read_csv(os.path.join(HAR_DIR, "har_forecasts_BTC.csv"),
                      parse_dates=["date"]).set_index("date")
    common = pub.index.intersection(dates)
    mine = pd.Series(fc, index=dates).loc[common]
    theirs = pub.loc[common, "loghar"]
    err = np.abs(mine.values - theirs.values)
    print(f"BTC window=500 validation: n_common={len(common)} "
          f"max|err|={err.max():.6f} mean|err|={err.mean():.6f}")
    print(f"  first forecast {dates[0].date()}, last {dates[-1].date()}")
    # 250-day window range check
    idx250, fc250 = loghar_forecasts(df["rv15"].values, window=250)
    print(f"BTC window=250: first forecast {df.index[idx250[0]].date()}, "
          f"n={len(idx250)}")
