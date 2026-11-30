#!/usr/bin/env python3
"""MDPI Forecasting (2026) multi-timeframe feature pipeline — feature builder.

MEASUREMENT ONLY. No scanner changes, no trading.

FIXED DEFINITIONS (written before running):
- Data: Binance spot klines, BTC/ETH/BNB/PEPE/SOL/LINK, 2024-09-01 -> 2026-11-25,
  from ~/workspace/gate-scanner/research/data/{coin}_klines{15,1h,4h}/ (monthly zips).
  Daily / 3-day bars resampled from 1h (label='right', closed='right', so the
  index is the bar CLOSE time). Timestamp convention: epoch seconds
  (us // 1e6 if >= 1e14 else ms // 1e3) — the multitimeframe batch / harness
  convention. The timestamp-unit bug from the harness run is NOT repeated here.
- Prediction grid: hourly, t = 1h bar close_time.
- 37 FEATURES, price-agnostic (ratios / positions, no raw price levels).
  Per timeframe (15m, 4h, daily, 3-day), 9 features:
    1. rsi14/100            (simple-average RSI, as in gate_scan.py)
    2. stoch_rsi_k          (%K of RSI over 14, smoothed 3)
    3. boll_pct_b           (Bollinger 20, 2 sigma, position in band)
    4. boll_bandwidth       (upper-lower)/middle
    5. adx14/100            (Wilder ADX, ewm alpha=1/14, min_periods=14)
    6. di_diff              (DI+ - DI-)/100
    7. close/ema20 - 1
    8. close/ema50 - 1
    9. atr14/close
  Plus 1: 15m volume ratio (volume / SMA20 volume) -> 37 total.
  This matches the paper's five indicator families (RSI, StochRSI, Bollinger,
  ADX, EMA) + ATR as the vol feature + one volume feature.
- AS-OF JOIN (honest): each timeframe's indicator frame is indexed by bar
  CLOSE time; merge_asof(backward) onto the hourly grid takes the last
  COMPLETED bar at or before t. A 4h bar closing at 16:00 is only usable at
  t >= 16:00. This is the paper's "shifted by one period" rule.
- LEAKY VARIANTS (leakage check only):
    leaky_start: TF frame indexed by bar OPEN time (period start),
      merge_asof(backward) — at t this picks the bar that STARTED before t,
      whose indicators were computed from the COMPLETE bar (up to 4h / 24h /
      3d into the future). Faithful reproduction of the paper's uncorrected join.
    leaky_next: TF frame indexed by close time but shifted -1 bar — at t this
      uses the NEXT bar's indicator values (upper bound on the leak).
  15m does not leak in either variant (bar starting at t-15m ends at t).
- LABELS (row-based windows, same as the harness: rows i, forward 24 rows):
    y_sltp (primary, the paper's label): majority vote over 54 SL/TP combos
      SL in {0.5,1,1.5,2,3,5}% x TP in {0.5,1,1.5,2,3,5,7,10,15}%.
      For each combo, over the next 24 hourly bars: TP hit if any bar's high
      >= close*(1+TP); SL hit if any bar's low <= close*(1-SL). First touch
      wins; if both touch in the SAME bar, the level closer to that bar's
      open decides. If neither touches in 24 bars, the combo votes by the
      24-row return sign. Label = 1 if TP-first votes > 27, else 0.
    y24 (secondary, for harness comparability): 1 if close[i+24] > close[i].
      ret24 = close[i+24]/close[i] - 1 kept for the strategy/DSR.
- Rows: i in [warmup, n-25) where warmup = first index with all features
  non-NaN (driven by Bollinger 20 on 3-day bars = 60 days). PEPE's 43 missing
  hourly rows (Aug 2026) mean a few 24-row windows span >24h wall-clock
  (same caveat as the harness, <0.3% of rows).
"""
import os, sys, glob, zipfile, io, csv, json, time
import numpy as np
import pandas as pd

OUT = os.path.expanduser("~/workspace/gate-scanner/research/mdpi-pipeline")
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
TF_KEYS = ["15m", "4h", "1d", "3d"]

SL_GRID = [0.005, 0.01, 0.015, 0.02, 0.03, 0.05]
TP_GRID = [0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.07, 0.10, 0.15]

def log(*a):
    print(*a, flush=True)

def norm_ts(v):
    return v // 10**6 if v >= 10**14 else v // 10**3

def load_klines(coin, tf):
    # directory suffix drops the "m" for 15m: btc_klines15, btc_klines1h, btc_klines4h
    suffix = {"15m": "15", "1h": "1h", "4h": "4h"}[tf]
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, f"{coin.lower()}_klines{suffix}", "*.zip"))):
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
    secs = {"15m": 900, "1h": 3600, "4h": 14400}[tf]
    df["close_time"] = pd.to_datetime(df["open_ts"] + secs, unit="s", utc=True)
    return df

def resample_tf(df1h, rule):
    d = df1h.set_index("close_time")
    r = d.resample(rule, label="right", closed="right").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return r.reset_index().rename(columns={"close_time": "close_time"})

def indicators(df):
    """9 price-agnostic features from an OHLCV frame (any timeframe)."""
    c = df["close"]; h = df["high"]; l = df["low"]; v = df["volume"]
    chg = c.diff()
    gain = chg.clip(lower=0); loss = (-chg).clip(lower=0)
    ag = gain.rolling(14).mean(); al = loss.rolling(14).mean()
    rsi = (100 - 100 / (1 + ag / al)).where(al != 0, 100.0)
    rsi_min = rsi.rolling(14).min(); rsi_max = rsi.rolling(14).max()
    stoch_rsi = ((rsi - rsi_min) / (rsi_max - rsi_min)).rolling(3).mean()
    mid = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=1)
    upper = mid + 2 * sd; lower = mid - 2 * sd
    pct_b = (c - lower) / (upper - lower)
    bandwidth = (upper - lower) / mid
    prev = c.shift(1)
    tr = pd.concat([(h - l).abs(), (h - prev).abs(), (l - prev).abs()], axis=1).max(axis=1)
    dm_up = (h - h.shift(1)).clip(lower=0)
    dm_dn = (l.shift(1) - l).clip(lower=0)
    dm_up = dm_up.where(dm_up >= dm_dn, 0.0); dm_dn = dm_dn.where(dm_dn > dm_up, 0.0)
    atr_s = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    dmp_s = dm_up.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    dmn_s = dm_dn.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    di_p = 100 * dmp_s / atr_s; di_n = 100 * dmn_s / atr_s
    dx = 100 * (di_p - di_n).abs() / (di_p + di_n)
    adx = dx.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    ema20 = c.ewm(span=20, adjust=False).mean()
    ema50 = c.ewm(span=50, adjust=False).mean()
    atr14 = tr.rolling(14).mean()
    vol_ratio = v / v.rolling(20).mean()
    return pd.DataFrame({
        "rsi": rsi / 100.0, "stoch_rsi": stoch_rsi, "pct_b": pct_b,
        "bandwidth": bandwidth, "adx": adx / 100.0,
        "di_diff": (di_p - di_n) / 100.0,
        "ema20": c / ema20 - 1, "ema50": c / ema50 - 1,
        "atr": atr14 / c, "vol_ratio": vol_ratio,
    })

def asof_join(grid_times, tf_frame, time_col, feature_cols):
    """merge_asof backward: last TF bar with time_col <= t."""
    tf = tf_frame[[time_col] + feature_cols].sort_values(time_col).reset_index(drop=True)
    g = pd.DataFrame({"t": pd.to_datetime(grid_times, utc=True).astype("datetime64[ns, UTC]")})
    tf[time_col] = pd.to_datetime(tf[time_col], utc=True).astype("datetime64[ns, UTC]")
    m = pd.merge_asof(g, tf, left_on="t", right_on=time_col, direction="backward")
    return m[feature_cols].reset_index(drop=True)

def build_labels(df1h):
    """SL/TP majority-vote label + 24-row sign label. Row-based windows."""
    n = len(df1h)
    close = df1h["close"].to_numpy()
    op = df1h["open"].to_numpy(); hi = df1h["high"].to_numpy(); lo = df1h["low"].to_numpy()
    # forward matrices (n, 24): rows i, forward bars j=1..24
    H = np.full((n, 24), np.nan); L = np.full((n, 24), np.nan); O = np.full((n, 24), np.nan)
    for j in range(1, 25):
        H[:-j, j - 1] = hi[j:]; L[:-j, j - 1] = lo[j:]; O[:-j, j - 1] = op[j:]
    c0 = close[:, None]
    ret24 = np.full(n, np.nan)
    ret24[:-24] = close[24:] / close[:-24] - 1
    votes_up = np.zeros(n, dtype=int)
    for sl in SL_GRID:
        sl_level = c0 * (1 - sl)
        sl_hit = L <= sl_level  # (n,24) bool
        sl_idx = np.where(sl_hit.any(axis=1), np.argmax(sl_hit, axis=1), 24)
        for tp in TP_GRID:
            tp_level = c0 * (1 + tp)
            tp_hit = H >= tp_level
            tp_idx = np.where(tp_hit.any(axis=1), np.argmax(tp_hit, axis=1), 24)
            # decide per row
            both_none = (tp_idx == 24) & (sl_idx == 24)
            tp_first = tp_idx < sl_idx
            sl_first = sl_idx < tp_idx
            tie = (tp_idx == sl_idx) & (tp_idx < 24)
            # tie-break: level closer to the tie bar's open decides
            tie_vote = np.zeros(n, dtype=bool)
            if tie.any():
                ti = np.where(tie)[0]
                j = tp_idx[ti]
                tp_dist = tp_level[ti, 0] - O[ti, j]
                sl_dist = O[ti, j] - sl_level[ti, 0]
                tie_vote[ti] = tp_dist < sl_dist
            vote = tp_first | tie_vote | (both_none & (ret24 > 0))
            votes_up += vote.astype(int)
    y_sltp = (votes_up > 27).astype(int)
    y24 = (ret24 > 0).astype(int)
    return y_sltp, y24, ret24, votes_up

def build_coin(coin):
    t0 = time.time()
    df1h = load_klines(coin, "1h")
    df15 = load_klines(coin, "15m")
    df4h = load_klines(coin, "4h")
    df1d = resample_tf(df1h, "1D")
    df3d = resample_tf(df1h, "3D")
    tf_frames = {"15m": df15, "4h": df4h, "1d": df1d, "3d": df3d}
    grid = df1h["close_time"]
    n = len(df1h)
    feats = {}
    period_h = {"15m": 0.25, "4h": 4, "1d": 24, "3d": 72}
    for key in TF_KEYS:
        ind = indicators(tf_frames[key])
        cols = ["rsi", "stoch_rsi", "pct_b", "bandwidth", "adx", "di_diff",
                "ema20", "ema50", "atr"]
        # honest: indexed by close_time
        f = asof_join(grid, ind.assign(close_time=tf_frames[key]["close_time"]),
                      "close_time", cols)
        feats[key] = f
        # leaky_start: indexed by bar OPEN time (period start)
        if "open_ts" in tf_frames[key]:
            open_time = pd.to_datetime(tf_frames[key]["open_ts"], unit="s", utc=True)
        else:
            open_time = tf_frames[key]["close_time"] - pd.Timedelta(hours=period_h[key])
        f_ls = asof_join(grid, ind.assign(open_time=open_time), "open_time", cols)
        feats[key + "_leakstart"] = f_ls
        # leaky_next: close-time indexed, shifted -1 bar (next bar's values)
        ind_next = ind.shift(-1)
        f_ln = asof_join(grid, ind_next.assign(close_time=tf_frames[key]["close_time"]),
                         "close_time", cols)
        feats[key + "_leaknext"] = f_ln
    # 15m volume ratio (37th feature)
    vol15 = indicators(df15)[["vol_ratio"]]
    vol15_h = asof_join(grid, vol15.assign(close_time=df15["close_time"]),
                        "close_time", ["vol_ratio"])
    X = pd.DataFrame()
    for key in TF_KEYS:
        for c in ["rsi", "stoch_rsi", "pct_b", "bandwidth", "adx", "di_diff",
                  "ema20", "ema50", "atr"]:
            X[f"{key}_{c}"] = feats[key][c]
    X["m15_vol_ratio"] = vol15_h["vol_ratio"]
    Xl_start = pd.DataFrame()
    Xl_next = pd.DataFrame()
    for key in TF_KEYS:
        for c in ["rsi", "stoch_rsi", "pct_b", "bandwidth", "adx", "di_diff",
                  "ema20", "ema50", "atr"]:
            Xl_start[f"{key}_{c}"] = feats[key + "_leakstart"][c]
            Xl_next[f"{key}_{c}"] = feats[key + "_leaknext"][c]
    Xl_start["m15_vol_ratio"] = vol15_h["vol_ratio"]
    Xl_next["m15_vol_ratio"] = vol15_h["vol_ratio"]
    y_sltp, y24, ret24, votes = build_labels(df1h)
    # warmup: first row with all honest features non-NaN; need 24 forward rows
    valid = X.notna().all(axis=1).to_numpy()
    assert valid.any(), f"{coin}: no fully-valid feature row (15m join broken?)"
    first = int(np.argmax(valid))  # argmax on all-False would silently return 0
    idx = np.arange(first, n - 24)
    out = {
        "coin": coin,
        "times": grid.iloc[idx].reset_index(drop=True),
        "close": df1h["close"].iloc[idx].reset_index(drop=True),
        "X": X.iloc[idx].reset_index(drop=True),
        "X_leakstart": Xl_start.iloc[idx].reset_index(drop=True),
        "X_leaknext": Xl_next.iloc[idx].reset_index(drop=True),
        "y_sltp": pd.Series(y_sltp[idx]),
        "y24": pd.Series(y24[idx]),
        "ret24": pd.Series(ret24[idx]),
        "votes_up": pd.Series(votes[idx]),
        "n_klines_1h": n,
        "warmup_first": str(grid.iloc[first]),
    }
    log(f"{coin}: 1h={n} warmup_first={out['warmup_first']} rows={len(idx)} "
        f"y_sltp_pos={y_sltp[idx].mean():.3f} y24_pos={y24[idx].mean():.3f} "
        f"votes_mean={votes[idx].mean():.1f}/54 ({time.time()-t0:.0f}s)")
    return out

def main():
    manifest = {}
    for coin in COINS:
        fr = build_coin(coin)
        path = os.path.join(OUT, "frames", f"{coin}.pkl")
        pd.to_pickle(fr, path)
        manifest[coin] = {
            "rows": len(fr["times"]), "first": str(fr["times"].iloc[0]),
            "last": str(fr["times"].iloc[-1]),
            "y_sltp_pos_rate": float(fr["y_sltp"].mean()),
            "y24_pos_rate": float(fr["y24"].mean()),
            "votes_up_mean": float(fr["votes_up"].mean()),
            "n_features": fr["X"].shape[1],
            "warmup_first": fr["warmup_first"],
        }
    with open(os.path.join(OUT, "frames", "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    log("saved frames + manifest")

if __name__ == "__main__":
    main()
