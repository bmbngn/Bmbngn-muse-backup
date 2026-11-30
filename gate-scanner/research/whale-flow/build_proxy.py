#!/usr/bin/env python3
"""Whale-flow STAGE 0 — kline taker-flow proxy construction.

Source: Binance spot klines (data.binance.vision monthly + daily zips) already on
disk at ~/workspace/gate-scanner/research/data/<coin>_klines15|1h/.
No re-download was needed: the cached zips carry all 12 Binance columns,
including col 7 (quote asset volume) and col 10 (taker buy quote asset volume).

Definitions (fixed, no variations):
  buy_share  = taker_buy_quote / quote_volume per bar (bars with quote_volume
               0 or missing are excluded from the output).
  imbalance  = 2 * buy_share - 1, in [-1, +1]. Positive = net taker buying.
  imb_pctile[t] = percentile rank of imbalance[t] within the strictly prior
               W bars, divided by W. W = 672 for 15m (7 days), 720 for 1h
               (30 days). Trailing only, NO lookahead. Average ties:
               (#{prior < x} + 0.5 * #{prior == x}) / W, i.e. scipy
               percentileofscore kind='mean', range [0, 1]. First W retained
               bars per coin have no percentile (NaN in output).

Dust-bar floor (APPLIED — see definitions.md for the evidence): extreme
buy_share values cluster on tiny-volume bars (e.g. POLYX 15m: 47.8% of
bottom-volume-decile bars are extreme vs 0.85% of the top half). A bar is
excluded when its quote_volume is below the trailing 5th percentile of quote
volume over the strictly prior W valid bars (same W as above). The floor
window uses all valid (quote_volume > 0) bars; the percentile window uses
retained bars only. Bars in the first W have no trailing window, so no floor
is applied to them (they also carry NaN imb_pctile).

Forward returns used ONLY for the Stage-0 diagnostic correlations in this
script (not written to the proxy files): r1[t] = close[t+1]/close[t]-1 and
r4[t] = close[t+4]/close[t]-1 over consecutive RETAINED bars.

Output: proxy_15m.csv.gz, proxy_1h.csv.gz, stats.json in this directory.
Columns: coin, ts (UTC ISO), close, quote_volume, taker_buy_quote,
         buy_share, imbalance, imb_pctile.
"""
import bisect
import glob
import json
import os
import zipfile
from collections import deque

import numpy as np
import pandas as pd

COINS = ["BTC", "ETH", "BNB", "SOL", "PEPE", "LINK", "TAO", "RENDER", "FET",
         "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
         "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
BASE = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUTDIR = os.path.expanduser("~/workspace/gate-scanner/research/whale-flow")
W = {"15m": 672, "1h": 720}
TFSUFFIX = {"15m": "15", "1h": "1h"}


def load_raw(coin, tf):
    """Load all zips for one coin/TF. Returns df with ts, close, quote_vol, tb_quote."""
    d = os.path.join(BASE, f"{coin.lower()}_klines{TFSUFFIX[tf]}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    assert files, f"no zip files for {coin} {tf} in {d}"
    frames = []
    for f in files:
        z = zipfile.ZipFile(f)
        for name in z.namelist():
            if not name.endswith(".csv"):
                continue
            df = pd.read_csv(z.open(name), header=None, usecols=[0, 4, 7, 10])
            df.columns = ["ts_raw", "close", "quote_vol", "tb_quote"]
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    raw = df["ts_raw"].to_numpy(dtype=np.int64)
    # Monthly zips use ms; Nov-2026 daily zips use us. Convert per row.
    ms = np.where(raw > 10**14, raw // 1000, raw)
    df["ts"] = pd.to_datetime(ms, unit="ms", utc=True)
    df = df.drop_duplicates(subset=["ts"]).sort_values("ts").reset_index(drop=True)
    return df, len(files)


def trailing_p5(sorted_win, w):
    """Numpy-default (linear interpolation) 5th percentile of a sorted window."""
    pos = 0.05 * (w - 1)
    lo = int(np.floor(pos))
    frac = pos - lo
    if lo + 1 >= w:
        return sorted_win[w - 1]
    return sorted_win[lo] * (1.0 - frac) + sorted_win[lo + 1] * frac


def apply_floor(qv, w):
    """keep[i] = True unless qv[i] < trailing p5 of prior w valid bars' qv.
    First w bars: no trailing window, kept. Floor window uses ALL valid bars
    (a floored bar still counts in later bars' volume windows)."""
    n = len(qv)
    keep = np.ones(n, dtype=bool)
    win = deque()          # prior w quote volumes, in time order
    swin = []              # same, sorted
    for i in range(n):
        if len(win) == w:
            floor = trailing_p5(swin, w)
            if qv[i] < floor:
                keep[i] = False
        # slide: current bar enters the window for later bars regardless
        bisect.insort(swin, qv[i])
        win.append(qv[i])
        if len(win) > w:
            old = win.popleft()
            del swin[bisect.bisect_left(swin, old)]
    return keep


def trailing_pctile(vals, w):
    """Percentile rank of each value within the strictly prior w values:
    (#{prior < x} + 0.5 * #{prior == x}) / w  (scipy percentileofscore,
    kind='mean'). Range [0, 1]. First w entries are NaN. Window = prior w
    values of the input series."""
    n = len(vals)
    out = np.full(n, np.nan)
    win = deque()
    swin = []
    for i in range(n):
        if len(win) == w:
            x = vals[i]
            less = bisect.bisect_left(swin, x)
            leq = bisect.bisect_right(swin, x)
            out[i] = (less + 0.5 * (leq - less)) / w
        bisect.insort(swin, vals[i])
        win.append(vals[i])
        if len(win) > w:
            old = win.popleft()
            del swin[bisect.bisect_left(swin, old)]
    return out


def pearson(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 10:
        return float("nan"), int(m.sum())
    return float(np.corrcoef(a[m], b[m])[0, 1]), int(m.sum())


def build(tf):
    w = W[tf]
    rows_out = []
    stats = {"timeframe": tf, "W": w, "coins": {}}
    pooled = {"bs": [], "imb": [], "r1": [], "r4": [], "absimb": [], "absr1": [],
              "pct": []}
    for coin in COINS:
        df, nfiles = load_raw(coin, tf)
        n_raw = len(df)
        valid = (df["quote_vol"] > 0) & df["quote_vol"].notna() \
            & df["tb_quote"].notna() & df["close"].notna()
        v = df[valid].reset_index(drop=True)
        n_qv0 = int((~valid).sum())
        qv = v["quote_vol"].to_numpy(dtype=float)
        tb = v["tb_quote"].to_numpy(dtype=float)
        close = v["close"].to_numpy(dtype=float)
        bs = tb / qv
        viol = int(((bs < 0) | (bs > 1)).sum())
        imb = 2.0 * bs - 1.0
        keep = apply_floor(qv, w)
        n_floor = int((~keep).sum())
        r = v[keep].reset_index(drop=True)
        ts_r = r["ts"]
        close_r = r["close"].to_numpy(dtype=float)
        qv_r = r["quote_vol"].to_numpy(dtype=float)
        tb_r = r["tb_quote"].to_numpy(dtype=float)
        bs_r = tb_r / qv_r
        imb_r = 2.0 * bs_r - 1.0
        pct = trailing_pctile(imb_r, w)
        # forward returns over consecutive RETAINED bars (diagnostics only)
        r1 = np.full(len(close_r), np.nan)
        r4 = np.full(len(close_r), np.nan)
        r1[:-1] = close_r[1:] / close_r[:-1] - 1.0
        r4[:-4] = close_r[4:] / close_r[:-4] - 1.0
        c_imb_r1, n1 = pearson(imb_r, r1)
        c_imb_r4, n4 = pearson(imb_r, r4)
        c_abs, na = pearson(np.abs(imb_r), np.abs(r1))
        imb_lag = imb_r[:-1]
        c_ac, nac = pearson(imb_r[1:], imb_lag)
        # pooled accumulators (finite pairs only, built from full arrays)
        pooled["bs"].append(bs_r)
        pooled["imb"].append(imb_r)
        pooled["r1"].append(r1)
        pooled["r4"].append(r4)
        pooled["absimb"].append(np.abs(imb_r))
        pooled["absr1"].append(np.abs(r1))
        pooled["pct"].append(pct)
        out = pd.DataFrame({
            "coin": coin,
            "ts": ts_r.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "close": close_r,
            "quote_volume": qv_r,
            "taker_buy_quote": tb_r,
            "buy_share": bs_r,
            "imbalance": imb_r,
            "imb_pctile": pct,
        })
        rows_out.append(out)
        stats["coins"][coin] = {
            "zip_files": nfiles,
            "raw_bars": n_raw,
            "excluded_qv0_or_missing": n_qv0,
            "buy_share_outside_[0,1]": viol,
            "excluded_by_volume_floor": n_floor,
            "output_rows": int(len(out)),
            "first_ts": str(ts_r.iloc[0]),
            "last_ts": str(ts_r.iloc[-1]),
            "buy_share_mean": float(np.mean(bs_r)),
            "buy_share_std": float(np.std(bs_r)),
            "buy_share_p1": float(np.percentile(bs_r, 1)),
            "buy_share_p5": float(np.percentile(bs_r, 5)),
            "buy_share_p50": float(np.percentile(bs_r, 50)),
            "buy_share_p95": float(np.percentile(bs_r, 95)),
            "buy_share_p99": float(np.percentile(bs_r, 99)),
            "P_buy_share_ge_0.6": float(np.mean(bs_r >= 0.6)),
            "P_buy_share_le_0.4": float(np.mean(bs_r <= 0.4)),
            "P_pctile_ge_0.90": float(np.nanmean(pct >= 0.90)),
            "P_pctile_ge_0.99": float(np.nanmean(pct >= 0.99)),
            "n_pctile_nonnull": int(np.isfinite(pct).sum()),
            "autocorr_imb_lag1": c_ac,
            "corr_imb_next1ret": c_imb_r1,
            "corr_imb_next4ret": c_imb_r4,
            "corr_absimb_next1_absret": c_abs,
        }
        print(f"{tf} {coin}: raw={n_raw} qv0={n_qv0} floor_out={n_floor} "
              f"out={len(out)} bs_mean={np.mean(bs_r):.4f} "
              f"ac1={c_ac:.4f} c_r1={c_imb_r1:.4f} c_r4={c_imb_r4:.4f} "
              f"c_abs={c_abs:.4f}", flush=True)
    full = pd.concat(rows_out, ignore_index=True)
    path = os.path.join(OUTDIR, f"proxy_{tf}.csv.gz")
    full.to_csv(path, index=False, compression="gzip")
    # pooled stats
    bs = np.concatenate(pooled["bs"])
    imb = np.concatenate(pooled["imb"])
    r1 = np.concatenate(pooled["r1"])
    r4 = np.concatenate(pooled["r4"])
    pct = np.concatenate(pooled["pct"])
    c_ac, _ = pearson(np.concatenate([x[1:] for x in pooled["imb"]]),
                      np.concatenate([x[:-1] for x in pooled["imb"]]))
    c_r1, _ = pearson(imb, r1)
    c_r4, _ = pearson(imb, r4)
    c_abs, _ = pearson(np.abs(imb), np.abs(r1))
    stats["pooled"] = {
        "output_rows": int(len(full)),
        "buy_share_mean": float(np.mean(bs)),
        "buy_share_std": float(np.std(bs)),
        "buy_share_p1": float(np.percentile(bs, 1)),
        "buy_share_p5": float(np.percentile(bs, 5)),
        "buy_share_p50": float(np.percentile(bs, 50)),
        "buy_share_p95": float(np.percentile(bs, 95)),
        "buy_share_p99": float(np.percentile(bs, 99)),
        "P_buy_share_ge_0.6": float(np.mean(bs >= 0.6)),
        "P_buy_share_le_0.4": float(np.mean(bs <= 0.4)),
        "P_pctile_ge_0.90": float(np.nanmean(pct >= 0.90)),
        "P_pctile_ge_0.99": float(np.nanmean(pct >= 0.99)),
        "autocorr_imb_lag1": c_ac,
        "corr_imb_next1ret": c_r1,
        "corr_imb_next4ret": c_r4,
        "corr_absimb_next1_absret": c_abs,
    }
    stats["output_file"] = path
    print(f"{tf} POOLED: rows={len(full)} bs mean={np.mean(bs):.4f} "
          f"std={np.std(bs):.4f} p1={np.percentile(bs,1):.4f} "
          f"p5={np.percentile(bs,5):.4f} p50={np.percentile(bs,50):.4f} "
          f"p95={np.percentile(bs,95):.4f} p99={np.percentile(bs,99):.4f} "
          f"P>=0.6={np.mean(bs>=0.6):.4f} P<=0.4={np.mean(bs<=0.4):.4f} "
          f"Ppct>=.90={np.nanmean(pct>=0.90):.4f} Ppct>=.99={np.nanmean(pct>=0.99):.4f} "
          f"ac1={c_ac:.4f} c_r1={c_r1:.4f} c_r4={c_r4:.4f} c_abs={c_abs:.4f}",
          flush=True)
    return stats


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    all_stats = {}
    for tf in ["15m", "1h"]:
        all_stats[tf] = build(tf)
    with open(os.path.join(OUTDIR, "stats.json"), "w") as f:
        json.dump(all_stats, f, indent=2)
    print("DONE")
