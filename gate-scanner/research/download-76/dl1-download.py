#!/usr/bin/env python3
"""DL1: download 15m/1h/4h klines from data.binance.vision for 26 coins.
Monthly zips Sep 2024 - Oct 2026; daily zips 1-25 Nov 2026.
Mirrors ~/workspace/gate-scanner/research/data/download_link.py layout."""
import os, urllib.request, urllib.error, json
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")

COINS = ["HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP",
         "JUP","MORPHO","ENA","KITE","SKY","NIGHT",
         "PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL"]
INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}  # dir suffix: klines15 (NOT klines15m)

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 26)]

def fetch(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (url, "exists")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
        return (url, "ok")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return (url, "404")
        return (url, f"error:HTTP {e.code}")
    except Exception as e:
        return (url, f"error:{e}")

jobs = []
for sym in COINS:
    pair = f"{sym}USDT"
for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        os.makedirs(d, exist_ok=True)
        for ym in months:
            fn = f"{pair}-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
        for day in days:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))

print(f"total jobs: {len(jobs)}", flush=True)
results = {"404s": [], "downloaded": {}, "failed": []}
with ThreadPoolExecutor(max_workers=16) as ex:
    futs = {ex.submit(fetch, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        url, st = fut.result()
        done += 1
        if st == "404":
            results["404s"].append(url)
        elif st.startswith("error"):
            results["failed"].append((url, st))
        if done % 500 == 0:
            print(f"{done}/{len(jobs)} done, 404s={len(results['404s'])}, failed={len(results['failed'])}", flush=True)

print(json.dumps({"total": len(jobs), "404s": len(results["404s"]),
                  "failed": results["failed"]}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl1-download-log.json"), "w") as f:
    json.dump(results, f, indent=2)
