"""Shared loader for lower-tier literature replications (Kitron 15m reversal,
Liu & Tsyvinski weekly momentum). Loads Binance Vision kline zips one coin at
a time, returns close-only series to keep RAM low (~700 MB available).

Data: BTC/ETH/BNB/PEPE/SOL/LINK spot klines, 15m/1h, Sep 2024 - Nov 2026.
Source dir: ~/workspace/gate-scanner/research/data
"""
import glob, zipfile, io, os
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
COLS = ["open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_volume", "trades",
        "taker_buy_base", "taker_buy_quote", "ignore"]


def load_closes(coin, interval):
    """Return pd.Series of closes indexed by UTC bar-open time."""
    pattern = os.path.join(DATA, f"{coin.lower()}_klines{interval}", "*.zip")
    files = sorted(glob.glob(pattern))
    assert files, f"no files for {coin} {interval}"
    frames = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(z.read(name)), header=None,
                                 names=COLS, usecols=["open_time", "close"])
                if df["open_time"].median() > 1e14:  # microseconds in some zips
                    df["open_time"] = (df["open_time"] // 1000).astype("int64")
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(subset="open_time").sort_values("open_time")
    ts = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    s = pd.Series(df["close"].to_numpy(dtype=float), index=ts)
    return s


def log_returns(closes):
    """Log returns in percent; drops the return across a missing-bar gap.

    Bars are expected contiguous; any gap > 1.5x the modal spacing invalidates
    that bar's return (it would span the gap).
    """
    idx = closes.index
    dt = idx.to_series().diff().dt.total_seconds()
    modal = dt.mode().iloc[0]
    r = np.log(closes / closes.shift(1)) * 100.0  # percent
    r = r.to_numpy(dtype=float)
    ok = (dt.to_numpy(dtype=float) <= 1.5 * modal)
    ok[0] = False
    r[~ok] = np.nan
    return pd.Series(r, index=idx)


def binom_ci(k, n, z=1.96):
    """Wilson 95% CI for a proportion."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def auc_mannwhitney(score, y):
    """AUC via Mann-Whitney U. score: continuous predictor, y: 0/1."""
    pos = score[y == 1]
    neg = score[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    # rank-based, vectorised with searchsorted on sorted neg
    neg_sorted = np.sort(neg)
    # for each pos: #neg < pos + 0.5 * #neg == pos
    lt = np.searchsorted(neg_sorted, pos, side="left")
    le = np.searchsorted(neg_sorted, pos, side="right")
    u = (lt + 0.5 * (le - lt)).sum()
    return u / (len(pos) * len(neg))


def ols_hac(x, y, lags=4):
    """OLS y ~ 1 + x with Newey-West (Bartlett) HAC SEs. Returns dict."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    n = len(y)
    X = np.column_stack([np.ones(n), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    XtX_inv = np.linalg.inv(X.T @ X)
    # Newey-West meat
    S = X.T @ (X * resid[:, None] ** 2)
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        g = (X[:-L] * resid[:-L, None]).T @ (X[L:] * resid[L:, None])
        S = S + w * (g + g.T)
    cov = XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    t = beta / se
    # R^2
    ss_tot = ((y - y.mean()) ** 2).sum()
    ss_res = (resid ** 2).sum()
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    return {"n": n, "alpha": beta[0], "beta": beta[1], "se_beta": se[1],
            "t_beta": t[1], "r2": r2, "resid_sd": resid.std(ddof=2)}
