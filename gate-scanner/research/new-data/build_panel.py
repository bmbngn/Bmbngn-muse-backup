#!/usr/bin/env python3
"""Track C: build daily panel (price baseline + new-data features) from fetched raws.
FIXED DEFINITIONS (written before running the test):
- Base: har-rv daily CSVs (close, ret, rv1h, log_volume), 2024-09-01..2026-11-26.
- Target: y=1 if close[t+1] > close[t]; ret_next = close[t+1]/close[t]-1.
- Baseline price features (closes <= t only): ret1, ret3, ret7, ret30, ma7, ma30,
  rv1h, dlogvol, ret1_lag1.
- New features, all timestamped <= prediction time (midnight UTC at end of day t):
  * Vision funding (per coin, 8h settlements of day t): fund_mean, fund_z30, fund_chg1.
  * Market-wide, lagged 1d for publication lag: F&G level/chg1/chg7; DefiLlama
    stablecoin supply chg1/chg7; CoinMetrics/Blochchain on-chain (BTC/ETH rows only).
  * Coinbase premium (close-based, day t): prem_btc level/chg1. COT weekly:
    last report lagged 7d, forward-filled (market-wide).
  * OKX funding + OI: SHORT WINDOW ONLY (~93d / ~100d) -> separate short panel.
- Outputs: panel_daily.csv (pooled, full-window features), panel_short.csv
  (last-100d slice with OKX OI/funding), panel_btceth.csv (BTC/ETH + on-chain).
"""
import json, os
import numpy as np
import pandas as pd

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
RAW = os.path.join(ND, "raw")
HAR = os.path.expanduser("~/workspace/gate-scanner/research/har-rv")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
MAN = {}

def load_daily(coin):
    df = pd.read_csv(os.path.join(HAR, f"daily_{coin}.csv"), parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df["coin"] = coin
    return df

def pct_chg(s, n=1):
    return s / s.shift(n) - 1

# ---------------- baseline panel ----------------
frames = []
for c in COINS:
    df = load_daily(c)
    cl = df["close"]
    df["ret1"] = cl / cl.shift(1) - 1
    df["ret3"] = cl / cl.shift(3) - 1
    df["ret7"] = cl / cl.shift(7) - 1
    df["ret30"] = cl / cl.shift(30) - 1
    df["ma7"] = cl / cl.rolling(7).mean() - 1
    df["ma30"] = cl / cl.rolling(30).mean() - 1
    df["dlogvol"] = df["log_volume"] - df["log_volume"].shift(1)
    df["ret1_lag1"] = df["ret1"].shift(1)
    df["ret_next"] = cl.shift(-1) / cl - 1
    df["y"] = (df["ret_next"] > 0).astype(float)
    frames.append(df)
panel = pd.concat(frames, ignore_index=True)
BASE = ["ret1", "ret3", "ret7", "ret30", "ma7", "ma30", "rv1h", "dlogvol", "ret1_lag1"]

# ---------------- Vision funding (per coin) ----------------
fund_feats = {}
for c in COINS:
    path = os.path.join(RAW, f"binance_vision_funding_{c}.csv")
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line: continue
            ms, _h, rate = line.split(",")
            rows.append((int(ms), float(rate)))
    fd = pd.DataFrame(rows, columns=["ts", "rate"])
    fd["date"] = pd.to_datetime(fd["ts"], unit="ms").dt.tz_localize("UTC").dt.tz_convert(None).dt.normalize()
    g = fd.groupby("date")["rate"].mean().rename("fund_mean")
    fund_feats[c] = g
    MAN[f"vision_funding_{c}"] = {"rows_raw": len(rows), "days": len(g),
                                  "first": str(g.index.min().date()), "last": str(g.index.max().date())}
fund = pd.DataFrame(fund_feats).stack().rename("fund_mean").reset_index()
fund.columns = ["date", "coin", "fund_mean"]
panel = panel.merge(fund, on=["date", "coin"], how="left")
panel = panel.sort_values(["coin", "date"]).reset_index(drop=True)
panel["fund_z30"] = panel.groupby("coin")["fund_mean"].transform(
    lambda s: (s - s.rolling(30).mean()) / s.rolling(30).std())
panel["fund_chg1"] = panel.groupby("coin")["fund_mean"].transform(lambda s: s - s.shift(1))
FUND = ["fund_mean", "fund_z30", "fund_chg1"]

# ---------------- market-wide daily series (lag 1d) ----------------
def lag1(s):
    return s.shift(1)

# Fear & Greed
fg = json.load(open(os.path.join(RAW, "fear_greed.json")))["data"]
fgd = pd.DataFrame({"date": pd.to_datetime([int(r["timestamp"]) for r in fg], unit="s").normalize(),
                    "fng": [int(r["value"]) for r in fg]}).drop_duplicates("date").sort_values("date")
fgd["fng_chg1"] = fgd["fng"] - fgd["fng"].shift(1)
fgd["fng_chg7"] = fgd["fng"] - fgd["fng"].shift(7)
for col in ["fng", "fng_chg1", "fng_chg7"]:
    fgd[col + "_lag1"] = lag1(fgd[col])
panel = panel.merge(fgd[["date", "fng_lag1", "fng_chg1_lag1", "fng_chg7_lag1"]], on="date", how="left")
MAN["fear_greed"] = {"rows": len(fgd), "first": str(fgd.date.min().date()), "last": str(fgd.date.max().date())}

# DefiLlama stablecoins
st = json.load(open(os.path.join(RAW, "defillama_stablecoins.json")))
std = pd.DataFrame({"date": pd.to_datetime([int(r["date"]) for r in st], unit="s").normalize(),
                    "stable_usd": [r["totalCirculatingUSD"]["peggedUSD"] for r in st]})
std = std.drop_duplicates("date").sort_values("date")
std["stable_chg1"] = pct_chg(std["stable_usd"], 1)
std["stable_chg7"] = pct_chg(std["stable_usd"], 7)
for col in ["stable_chg1", "stable_chg7"]:
    std[col + "_lag1"] = lag1(std[col])
panel = panel.merge(std[["date", "stable_chg1_lag1", "stable_chg7_lag1"]], on="date", how="left")
MAN["defillama_stablecoins"] = {"rows": len(std), "first": str(std.date.min().date()), "last": str(std.date.max().date())}

# Coinbase premium (ByKaranteli) - inspect header at runtime
prem_path = os.path.join(RAW, "bykaranteli_premium-daily.csv")
prem = pd.read_csv(prem_path)
print("PREMIUM COLUMNS:", list(prem.columns))
print(prem.head(3).to_string())
MAN["premium_columns"] = list(prem.columns)

# COT weekly - inspect header at runtime
cot_path = os.path.join(RAW, "bykaranteli_cot-weekly.csv")
cot = pd.read_csv(cot_path)
print("COT COLUMNS:", list(cot.columns))
print(cot.head(3).to_string())
MAN["cot_columns"] = list(cot.columns)

panel.to_csv(os.path.join(ND, "panel_stage1.csv"), index=False)
with open(os.path.join(ND, "panel_manifest_stage1.json"), "w") as f:
    json.dump(MAN, f, indent=2, default=str)
print("STAGE1 rows:", len(panel), "cols:", list(panel.columns))
print(panel.groupby("coin")["fund_mean"].count().to_dict())
