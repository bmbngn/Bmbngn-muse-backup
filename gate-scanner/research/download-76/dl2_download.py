#!/usr/bin/env python3
"""Download worker 2 of 3 for the 76-coin dataset expansion (parallel version).
Coins: JST DASH AWE WIN DUSK PORTAL SYN GPS DODO MUBARAK LUNC BANANAS31 GNO DCR
CAKE SUN RIF BROCCOLI714 ATM GMX 1MBABYDOGE LPT BAT TWT MANA.
Source: data.binance.vision, monthly Sep 2024-Oct 2026 + daily 1-25 Nov 2026.
Timeframes 15m, 1h, 4h. Mirrors download_link.py layout exactly.
16-way parallel: single-connection throughput from this VM is ~20KB/s.
Resume-safe: skips existing non-empty files.
"""
import os, urllib.request, urllib.error, json, threading
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["JST", "DASH", "AWE", "WIN", "DUSK", "PORTAL", "SYN", "GPS", "DODO",
         "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA"]
INTERVALS = {"15m": "klines15", "1h": "klines1h", "4h": "klines4h"}
WORKERS = 32

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 26)]  # dataset ends 25 Nov 2026

results = {"404s": [], "failed": [], "downloaded": {}}
lock = threading.Lock()
done = [0]
total = [0]

def fetch(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with lock:
            done[0] += 1
        return "exists"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
        st = "ok"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            with lock:
                results["404s"].append(url)
            st = "404"
        else:
            with lock:
                results["failed"].append((url, f"HTTP {e.code}"))
            st = f"http{e.code}"
    except Exception as e:
        with lock:
            results["failed"].append((url, str(e)))
        st = f"error:{e}"
    with lock:
        done[0] += 1
        if done[0] % 200 == 0:
            print(f"{done[0]}/{total[0]}", flush=True)
    return st

jobs = []
for coin in COINS:
    pair = f"{coin}USDT"
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{suffix}")
        os.makedirs(d, exist_ok=True)
        for ym in months:
            fn = f"{pair}-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
        for day in days:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
total[0] = len(jobs)
print(f"total jobs: {total[0]}", flush=True)

with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    list(ex.map(fetch, jobs))

# recount per coin/tf from disk
for coin in COINS:
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{suffix}")
        results["downloaded"][f"{coin}_{iv}"] = len(
            [f for f in os.listdir(d) if f.endswith(".zip") and os.path.getsize(os.path.join(d, f)) > 0])

print(json.dumps({"downloaded": results["downloaded"],
                  "n_404": len(results["404s"]), "failed": results["failed"]}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl2_download_log.json"), "w") as f:
    json.dump(results, f, indent=2)
