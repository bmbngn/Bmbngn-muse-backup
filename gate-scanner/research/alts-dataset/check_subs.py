#!/usr/bin/env python3
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/hatch/workspace/binance-scanner")
from tv_client import fetch_universe

tickers = fetch_universe()
perp_vol = {t["contract"]: t["quote24h"] for t in tickers}

def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return 200
    except urllib.error.HTTPError as e: return e.code
    except Exception: return "ERR"

BASE = "https://data.binance.vision/data/spot/monthly/klines"
months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}"); m += 1
    if m == 13: y, m = y + 1, 1

def first_avail(symbol):
    # check 15m monthly zips Sep 2024..Oct 2026, return first 200 month
    for ym in months:
        if head(f"{BASE}/{symbol}/15m/{symbol}-15m-{ym}.zip") == 200:
            return ym
    return None

for s in ["ONDOUSDT", "CFGUSDT", "XDCUSDT", "POLYXUSDT", "TRADEUSDT", "AKTUSDT", "LPTUSDT", "JASMYUSDT", "ANKRUSDT"]:
    print(f"{s:12s} perp={s in perp_vol} perp24h=${perp_vol.get(s,0)/1e6:6.1f}M first15m={first_avail(s)}", flush=True)
