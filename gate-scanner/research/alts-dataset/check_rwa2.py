#!/usr/bin/env python3
import sys, urllib.request, urllib.error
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
for s in ["QNTUSDT", "CPOOLUSDT", "POLYXUSDT", "THETAUSDT", "IOTXUSDT"]:
    h = head(f"{BASE}/{s}/15m/{s}-15m-2024-09.zip")
    print(f"{s:12s} perp={s in perp_vol} perp24h=${perp_vol.get(s,0)/1e6:6.1f}M sep2024_15m={h}", flush=True)
