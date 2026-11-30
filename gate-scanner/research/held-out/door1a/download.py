#!/usr/bin/env python3
"""Door 1a download: 15m/1h/4h klines from data.binance.vision for 25 fresh coins.
Monthly zips Sep 2024 - Oct 2026; daily zips 1-25 Nov 2026.
Same layout as download-76/dl1-download.py: {coinlower}_klines{15,1h,4h}/.
Coins: next-ranked by FDV after the 16 used in the 76-coin download (CoinGecko
coins/markets fdv_desc, fetched 28 Nov 2026 ~04:16 UTC), skipping in-100 coins,
12 validation coins, non-tradables, no-Binance-USDT-pair coins, and coins whose
Sep-2024 4h monthly zip 404s (no full klines history). First 25 passing, in FDV order.
"""
import os, urllib.request, urllib.error, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
LOGDIR = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1a")
os.makedirs(LOGDIR, exist_ok=True)

COINS = ["ZRO", "RAY", "NEXO", "STX", "APT", "TIA", "SEI", "XTZ", "LDO", "JTO",
         "RUNE", "CFX", "IOTA", "JASMY", "WIF", "SUPER", "CVX", "DEXE", "XEC",
         "GLM", "PROM", "NMR", "ZEN", "IO", "GALA"]
INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 26)]

def fetch(job, attempt=0):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (url, "exists")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
        return (url, "ok")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return (url, "404")
        return (url, f"error:HTTP {e.code}")
    except Exception as e:
        if attempt < 3:
            time.sleep(5 * (attempt + 1))
            return fetch(job, attempt + 1)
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
results = {"404s": [], "downloaded": 0, "failed": [], "exists": 0}
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = {ex.submit(fetch, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        url, st = fut.result()
        done += 1
        if st == "404":
            results["404s"].append(url)
        elif st == "ok":
            results["downloaded"] += 1
        elif st == "exists":
            results["exists"] += 1
        elif st.startswith("error"):
            results["failed"].append((url, st))
        if done % 500 == 0:
            print(f"{done}/{len(jobs)} done, 404s={len(results['404s'])}, failed={len(results['failed'])}, downloaded={results['downloaded']}", flush=True)

print(json.dumps({"total": len(jobs), "404s": len(results["404s"]),
                  "downloaded": results["downloaded"], "exists": results["exists"],
                  "failed": results["failed"]}, indent=2))
with open(os.path.join(LOGDIR, "download-log.json"), "w") as f:
    json.dump(results, f, indent=2)
