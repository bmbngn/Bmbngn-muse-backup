#!/usr/bin/env python3
"""Load 1m klines zips into per-coin .npz (times int64 seconds UTC, close float32).

Normalises open_time: microseconds (>=1e14) -> /1e6, else ms -> /1e3.
Checks for gaps/duplicates on a continuous 1-minute grid 2024-09-01..2026-11-27.
Writes <coin>_1m.npz + load_report.json in guo-spillovers/.
"""
import os, sys, json, zipfile, glob
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/guo-spillovers")
START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-11-26", tz="UTC")  # exclusive; Nov 26 daily zip is
# publication-lagged (BTC 404s it), so the window ends Nov 26 00:00 for all coins.
COLS = ["open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_vol", "n_trades", "taker_buy_base", "taker_buy_quote", "ignore"]

def load_coin(sym):
    d = os.path.join(DATA, f"{sym.lower()}_klines1m")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    frames = []
    for fn in files:
        with zipfile.ZipFile(fn) as z:
            inner = z.namelist()[0]
            with z.open(inner) as f:
                df = pd.read_csv(f, header=None, names=COLS, usecols=["open_time", "close", "volume"])
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    # normalise open_time to seconds
    ot = df["open_time"].to_numpy(dtype=np.int64)
    sec = np.where(ot >= 10**14, ot // 10**6, ot // 10**3)
    times = pd.to_datetime(sec, unit="s", utc=True)
    df = pd.DataFrame({"t": times, "close": df["close"].to_numpy(dtype=np.float64),
                       "volume": df["volume"].to_numpy(dtype=np.float64)})
    df = df.drop_duplicates("t").sort_values("t")
    n_raw = len(df)
    # continuous grid
    grid = pd.date_range(START, END - pd.Timedelta(minutes=1), freq="1min", tz="UTC")
    df = df.set_index("t").reindex(grid)
    n_missing = int(df["close"].isna().sum())
    # fill tiny gaps forward for return computation, but record them
    df["close"] = df["close"].ffill()
    df["volume"] = df["volume"].fillna(0.0)
    # pandas 3 returns MICROSECONDS from DatetimeIndex.astype("int64") (asi8),
    # not nanoseconds — divide by 1e6 to get epoch seconds. (A //1e9 here once
    # silently stored seconds/1000 and collapsed all days into two.)
    times_s = (grid.asi8 // 10**6).astype(np.int64)
    np.savez_compressed(os.path.join(OUT, f"{sym.lower()}_1m.npz"),
                        t=times_s, close=df["close"].to_numpy(dtype=np.float32),
                        volume=df["volume"].to_numpy(dtype=np.float32))
    return {"symbol": sym, "files": len(files), "rows_raw": n_raw,
            "grid_rows": len(grid), "missing_bars_filled": n_missing,
            "first": str(grid[0]), "last": str(grid[-1]),
            "close_first": float(df["close"].iloc[0]), "close_last": float(df["close"].iloc[-1])}

if __name__ == "__main__":
    report = {}
    for sym in sys.argv[1:]:
        report[sym] = load_coin(sym)
        print(sym, report[sym], flush=True)
    with open(os.path.join(OUT, "load_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("LOAD DONE", flush=True)
