#!/usr/bin/env python3
"""Phase 7 worker 1 (scanner-logic trigger) — shared data / ML prep.

Loads Binance-vision klines (1h + 15m) for the 24 coins, resamples daily
and 4h candles exactly as research/replay/replay.py does (completed
buckets only, UTC days), precomputes the ML feature matrix with numpy
(vectorised equivalents of gate_scan.ml_direction's feature loop), and
trains the FROZEN ensemble once per coin on the warmup window
(Sep 2024 - Jun 2025).

Frozen-model approximation (required by the task): the live scanner
retrains the ensemble on every scan; retraining on every 15m candle
(24 coins x ~49k candles) is infeasible, so each coin's ensemble is
trained ONCE on warmup and frozen for the whole trading window. This
slightly understates adaptivity. Walk-forward accuracy / baseline are
also frozen (computed on the warmup folds, same fold scheme as
ml_direction: test folds at 60/75/90% with a 10% test window).

No lookahead: every feature row i uses only 1h candles with index <= i.
Training labels y[i] use closes[i+24]; training rows are restricted so
the label close is also inside the warmup window.
"""
import glob
import json
import math
import os
import pickle
import zipfile
from datetime import datetime, timezone

import numpy as np

DATA = "/home/hatch/workspace/gate-scanner/research/data"
PHASE7 = os.path.dirname(os.path.abspath(__file__))
PREP = os.path.join(PHASE7, "prep")

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK",
         "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
         "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA",
         "UNI", "AAVE", "INJ"]

WARMUP_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
TRADE_START_MS = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
TRADE_END_MS = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp() * 1000)
# 15m candle CLOSE times in the trading window: (TRADE_START, TRADE_END].
# A 15m candle with open t closes at t+900_000.


def load_klines(coin, tf):
    """Binance-vision klines -> (t_ms int64, o,h,l,c,v float64), sorted,
    deduped. t is the OPEN time (ms). Microsecond stamps normalised to ms
    (as in replay.py). No gaps in any of the 24 coins (verified)."""
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p = line.decode().strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10 ** 14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[5]))
    ts = np.array(sorted(rows), dtype=np.int64)
    arr = np.array([rows[t] for t in ts], dtype=np.float64)
    return ts, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]


def resample_ohlcv(t, o, h, l, c, v, bucket_ms):
    """Aggregate 1h candles into bucket_ms candles (daily / 4h).
    Only COMPLETE buckets (full count of 1h candles) are kept, exactly
    like replay.py's resample()/resample_daily(). Returns
    (bt, bo, bh, bl, bc, bv); bt is the bucket OPEN time."""
    per = bucket_ms // 3600_000
    n = len(t) // per * per
    tt = t[:n].reshape(-1, per)
    oo = o[:n].reshape(-1, per)
    hh = h[:n].reshape(-1, per)
    ll = l[:n].reshape(-1, per)
    cc = c[:n].reshape(-1, per)
    vv = v[:n].reshape(-1, per)
    return (tt[:, 0], oo[:, 0], hh.max(axis=1), ll.min(axis=1),
            cc[:, -1], vv.sum(axis=1))


# ------------------------------------------------------------ rolling helpers
def _roll_mean(x, w):
    """Trailing mean over the last w values, aligned to the last index.
    Positions with < w values are NaN. NaN-aware: a window's mean is
    taken over its non-NaN entries (fully-valid windows — the only ones
    this pipeline reads — are exact plain means)."""
    out = np.full(len(x), np.nan)
    if len(x) >= w:
        xf = np.where(np.isnan(x), 0.0, x)
        cnt = (~np.isnan(x)).astype(np.float64)
        cs = np.concatenate([[0.0], np.cumsum(xf)])
        cc = np.concatenate([[0.0], np.cumsum(cnt)])
        sums = cs[w:] - cs[:-w]
        ns = cc[w:] - cc[:-w]
        out[w - 1:] = np.where(ns > 0, sums / np.where(ns == 0, 1.0, ns), np.nan)
    return out


def _roll_max(x, w):
    out = np.full(len(x), np.nan)
    if len(x) >= w:
        sw = np.lib.stride_tricks.sliding_window_view(x, w)
        out[w - 1:] = sw.max(axis=1)
    return out


def _roll_min(x, w):
    out = np.full(len(x), np.nan)
    if len(x) >= w:
        sw = np.lib.stride_tricks.sliding_window_view(x, w)
        out[w - 1:] = sw.min(axis=1)
    return out


def _roll_median(x, w):
    out = np.full(len(x), np.nan)
    if len(x) >= w:
        sw = np.lib.stride_tricks.sliding_window_view(x, w)
        out[w - 1:] = np.median(sw, axis=1)
    return out


# ------------------------------------------------------------- ML features
def ml_features(o, h, l, c, v):
    """Vectorised equivalent of gate_scan.ml_direction's feature loop.

    Row i (valid for i >= 72) is:
      [rsi14, atr_pct, mom24, c/hi24-1, c/lo24-1, c/c[i-5]-1,
       vol_ratio, c/c[i-1]-1, mom72, atr_ratio]
    with rsi14 = simple-average RSI(14) over the last 14 changes,
    atr_pct = mean last-14 TR / close, atr_ratio = atr_pct / mean of
    atr_pct over the last 31 values, vol_ratio = v[i] / mean(v[i-20:i]).
    Returns X (N, 10) with NaN rows where i < 72.
    """
    n = len(c)
    # True range and ATR(14)
    tr = np.empty(n)
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum.reduce([
        h[1:] - l[1:],
        np.abs(h[1:] - c[:-1]),
        np.abs(l[1:] - c[:-1])])
    atr14 = _roll_mean(tr, 14)
    atr_pct = atr14 / c
    atr_ratio = atr_pct / _roll_mean(atr_pct, 31)
    # RSI(14), simple average of gains/losses over the last 14 changes
    d = np.empty(n)
    d[0] = 0.0
    d[1:] = c[1:] - c[:-1]
    gains = np.maximum(d, 0.0)
    losses = np.maximum(-d, 0.0)
    ag = _roll_mean(gains, 14)
    al = _roll_mean(losses, 14)
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = np.where(al == 0, np.inf, ag / np.where(al == 0, 1.0, al))
        rsi = 100.0 - 100.0 / (1.0 + rs)
    rsi = np.where(al == 0, 100.0, rsi)
    # Momentum / range position / returns
    mom24 = np.full(n, np.nan); mom24[24:] = c[24:] / c[:-24] - 1
    mom72 = np.full(n, np.nan); mom72[72:] = c[72:] / c[:-72] - 1
    hi24 = _roll_max(h, 24)
    lo24 = _roll_min(l, 24)
    ret5 = np.full(n, np.nan); ret5[5:] = c[5:] / c[:-5] - 1
    ret1 = np.full(n, np.nan); ret1[1:] = c[1:] / c[:-1] - 1
    volr = np.full(n, np.nan)
    # mean of the 20 volumes BEFORE i: mean(v[i-20..i-1])
    prev20 = np.full(n, np.nan)
    if n > 20:
        cs = np.concatenate([[0.0], np.cumsum(v)])
        idx = np.arange(20, n)
        prev20[idx] = (cs[idx] - cs[idx - 20]) / 20.0
    volr = np.where(np.isnan(prev20), 1.0, v / np.where(prev20 == 0, 1.0, prev20))
    volr[:20] = 1.0
    X = np.column_stack([rsi, atr_pct, mom24, c / hi24 - 1, c / lo24 - 1,
                         ret5, volr, ret1, mom72, atr_ratio])
    X[:72, :] = np.nan
    return X


def slow_feature_row(o, h, l, c, v, i):
    """Direct transcription of ml_direction's per-row computation, for
    validating the vectorised ml_features(). Only used by prep checks."""
    import statistics
    import sys
    sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
    import gate_scan as g
    closes = list(c[:i + 1])
    highs = list(h[:i + 1])
    lows = list(l[:i + 1])
    vols = list(v[:i + 1])
    r = g.rsi(closes)
    a = g.atr(highs, lows, closes) / closes[i] if closes[i] else 0
    atr_hist = [g.atr(highs[:j + 1], lows[:j + 1], closes[:j + 1]) / closes[j]
                for j in range(max(30, i - 30), i + 1) if closes[j]]
    atr_ratio = a / (statistics.mean(atr_hist) if atr_hist else a) if a else 0
    vol_ratio = vols[i] / (statistics.mean(vols[max(0, i - 20):i]) or 1) if i >= 20 else 1
    mom24 = closes[i] / closes[i - 24] - 1 if i >= 24 else 0
    mom72 = closes[i] / closes[i - 72] - 1 if i >= 72 else 0
    hi24 = max(highs[i - 23:i + 1]) if i >= 23 else highs[i]
    lo24 = min(lows[i - 23:i + 1]) if i >= 23 else lows[i]
    return [r, a, mom24, closes[i] / hi24 - 1, closes[i] / lo24 - 1,
            closes[i] / closes[i - 5] - 1, vol_ratio,
            closes[i] / closes[i - 1] - 1, mom72, atr_ratio]


# ------------------------------------------------------------ frozen ensemble
def make_models():
    """Same model factory as gate_scan.ml_direction (hyperparameters
    copied verbatim — the only way to freeze the identical ensemble,
    since ml_direction builds its models internally and returns only
    probabilities, not the fitted models)."""
    models = []
    try:
        import xgboost as xgb
        models.append(("xgb", lambda: xgb.XGBClassifier(
            n_estimators=120, max_depth=3, learning_rate=0.08,
            subsample=0.9, eval_metric="logloss", n_jobs=2)))
    except Exception:
        pass
    try:
        import lightgbm as lgb
        models.append(("lgb", lambda: lgb.LGBMClassifier(
            n_estimators=120, max_depth=3, learning_rate=0.08,
            subsample=0.9, verbose=-1, n_jobs=2)))
    except Exception:
        pass
    from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: F401 (kept for parity note)
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    models.append(("logreg", lambda: make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=500, C=0.5))))
    return models


def ensemble_proba(models, X):
    import numpy as np
    ps = []
    for _name, m in models:
        ps.append(m.predict_proba(X)[:, 1])
    return np.mean(ps, axis=0)


def train_frozen(X, y):
    """Walk-forward accuracy (same folds as ml_direction) + final models
    fitted on the full warmup X. Returns (fitted_models, acc, base, name).
    Each fold trains fresh models, exactly like ml_direction does."""
    import numpy as np
    n = len(X)
    accs, bases = [], []
    for b in (0.60, 0.75, 0.90):
        s = int(n * b)
        e = min(n, s + int(n * 0.10))
        if e - s < 20:
            continue
        fold_models = [(nm, mk()) for nm, mk in make_models()]
        for _nm, m in fold_models:
            m.fit(X[:s], y[:s])
        p = ensemble_proba(fold_models, X[s:e])
        accs.append(float(((p > 0.5).astype(int) == y[s:e]).mean()))
        maj = max(y[s:e].mean(), 1 - y[s:e].mean())
        bases.append(float(maj))
    if not accs:
        return None, None, None, "none: no folds"
    acc = float(np.mean(accs))
    base = float(np.mean(bases))
    final = [(nm, mk()) for nm, mk in make_models()]
    for _nm, m in final:
        m.fit(X, y)
    name = "frozen-ens-" + "+".join(nm for nm, _ in final)
    return final, acc, base, name


def upper_median(a):
    """gate_scan's median convention: sorted(a)[len(a)//2] (the UPPER
    middle for even lengths), NOT numpy's mean-of-two-middles. Used for
    vol_ratio's baseline, the directional 24h-move medians and the
    absolute-move fallback — scan_contract indexes the sorted list
    directly, so np.median would disagree by up to ~0.04 on exp moves."""
    a = np.asarray(a)
    if len(a) == 0:
        return float("nan")
    return float(np.partition(a, len(a) // 2)[len(a) // 2])


def vol_ratio_series(c):
    """Vectorised gate_scan.vol_ratio() per 1h candle: mean |1h return|
    over the last 24h divided by the median |1h return| over the last
    720h. 1.0 when there is not enough data or the baseline is flat."""
    n = len(c)
    rets = np.abs(c[1:] / c[:-1] - 1.0)
    rets = np.concatenate([[0.0], rets])  # rets[i] = |c[i]/c[i-1]-1|
    out = np.ones(n)
    # recent = mean(rets[i-23..i]); base = median(rets[i-719..i])
    cs = np.concatenate([[0.0], np.cumsum(rets)])
    for i in range(n):
        if i < 25:
            continue
        recent = (cs[i + 1] - cs[i - 23]) / 24.0
        lo = max(0, i - 719)
        med = upper_median(rets[lo:i + 1])
        out[i] = recent / med if med else 1.0
    return out
