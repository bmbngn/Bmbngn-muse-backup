#!/usr/bin/env python3
"""Verify vectorized scanner features == gate_scan.py rsi()/atr() exactly."""
import sys, math
sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import numpy as np
import pandas as pd

# --- vectorized versions (same as harness.py will use) ---
def vec_rsi(close, period=14):
    chg = close.diff()
    gain = chg.clip(lower=0); loss = (-chg).clip(lower=0)
    ag = gain.rolling(period).mean(); al = loss.rolling(period).mean()
    rsi = 100 - 100 / (1 + ag / al)
    return rsi.where(al != 0, 100.0)

def vec_atr(high, low, close, period=14):
    prev = close.shift(1)
    tr = pd.concat([(high - low).abs(), (high - prev).abs(), (low - prev).abs()], axis=1).max(axis=1)
    return tr.rolling(period).mean()

# --- import the REAL scanner helpers ---
import gate_scan as gs

# load BTC 1h closes from the same zips the harness uses
import os, glob, zipfile, io, csv
def norm_ts(v):
    return v // 1000 if v >= 10**14 else v
rows = []
for f in sorted(glob.glob("/home/hatch/workspace/gate-scanner/research/data/btc_klines1h/*.zip")):
    with zipfile.ZipFile(f) as z:
        for name in z.namelist():
            if not name.endswith(".csv"):
                continue
            for r in csv.reader(io.StringIO(z.read(name).decode())):
                if not r or not r[0].lstrip("-").isdigit():
                    continue
                rows.append((norm_ts(int(r[0])), float(r[2]), float(r[3]), float(r[4])))
df = pd.DataFrame(rows, columns=["open_ts", "high", "low", "close"]).sort_values("open_ts").drop_duplicates("open_ts")
print("rows:", len(df))

closes = df["close"].tolist(); highs = df["high"].tolist(); lows = df["low"].tolist()
rsi_v = vec_rsi(df["close"]); atr_v = vec_atr(df["high"], df["low"], df["close"])

# scanner's rsi_series (same simple-average method as rsi()) and atr() looped
rsi_s = gs.rsi_series(closes)
max_drsi = 0.0; max_datr = 0.0; nchk = 0
for i in range(100, 500):
    if rsi_s[i] is None:
        continue
    max_drsi = max(max_drsi, abs(rsi_s[i] - rsi_v.iloc[i]))
    a_loop = gs.atr(highs[:i+1], lows[:i+1], closes[:i+1])
    max_datr = max(max_datr, abs(a_loop - atr_v.iloc[i]))
    nchk += 1
print(f"checked {nchk} rows: max |dRSI| = {max_drsi:.2e}, max |dATR| = {max_datr:.2e}")
assert max_drsi < 1e-6, "RSI mismatch"
assert max_datr < 1e-6, "ATR mismatch"
print("FEATURE EQUIVALENCE VERIFIED")
