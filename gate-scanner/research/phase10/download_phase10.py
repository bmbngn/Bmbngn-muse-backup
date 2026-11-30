#!/usr/bin/env python3
"""Phase 10 worker-harami: download post-window data (24 coins, Nov 26-27 2026)
and full Sep 2024-Nov 2026 history for 12 fresh coins, from data.binance.vision."""
import os, json, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
INTERVALS = {"15m": "klines15", "1h": "klines1h", "4h": "klines4h"}

ORIG24 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
          "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
          "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
FRESH12 = ["DOGE", "XRP", "ADA", "LTC", "DOT", "NEAR", "ATOM", "AVAX",
           "BCH", "ETC", "XLM", "HBAR"]

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
nov_days = [f"2026-11-{d:02d}" for d in range(1, 28)]  # 01..27 (27 may 404)

jobs = []  # (url, path)
# (a) post-window: 24 coins, daily Nov 26 + Nov 27 (27 expected 404)
for coin in ORIG24:
    for iv, sub in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{sub}")
        os.makedirs(d, exist_ok=True)
        for day in ("2026-11-26", "2026-11-27"):
            fn = f"{coin}USDT-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{coin}USDT/{iv}/{fn}",
                         os.path.join(d, fn)))
# (b) fresh coins: monthly Sep 2024-Oct 2026 + daily Nov 1-27
for coin in FRESH12:
    for iv, sub in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{sub}")
        os.makedirs(d, exist_ok=True)
        for ym in months:
            fn = f"{coin}USDT-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{coin}USDT/{iv}/{fn}",
                         os.path.join(d, fn)))
        for day in nov_days:
            fn = f"{coin}USDT-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{coin}USDT/{iv}/{fn}",
                         os.path.join(d, fn)))

results = {"downloaded": 0, "exists": 0, "404": [], "failed": []}

def fetch(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return "exists"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
        return "ok"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "404:" + url
        return f"error:{e}:{url}"
    except Exception as e:
        return f"error:{e}:{url}"

with ThreadPoolExecutor(max_workers=8) as ex:
    for st in ex.map(fetch, jobs):
        if st == "ok":
            results["downloaded"] += 1
        elif st == "exists":
            results["exists"] += 1
        elif st.startswith("404:"):
            results["404"].append(st[4:])
        else:
            results["failed"].append(st)

print(json.dumps({"jobs": len(jobs), "downloaded": results["downloaded"],
                  "exists": results["exists"], "n_404": len(results["404"]),
                  "failed": results["failed"]}, indent=2))
print("404 sample:", results["404"][:10])
with open(os.path.expanduser("~/workspace/gate-scanner/research/phase10/download_log.json"), "w") as f:
    json.dump(results, f, indent=2)
