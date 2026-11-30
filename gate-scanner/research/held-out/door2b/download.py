#!/usr/bin/env python3
"""Door 2b download: 1h klines Sep 2024 - 25 Nov 2026 for the 10 selected coins.
Monthly zips Sep 2024-Oct 2026 + daily zips 1-25 Nov 2026, Binance Vision.
Mirrors download-76/dl1-download.py. Only 1h is fetched (12h resampled from 1h)."""
import os, urllib.request, urllib.error, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["STX", "BEL", "GALA", "MBL", "CTSI", "ADX", "SEI", "BICO", "STEEM", "IO"]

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
    for attempt in range(4):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r, open(path, "wb") as f:
                f.write(r.read())
            return (url, "ok")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return (url, "404")
            time.sleep(2 ** attempt)
        except Exception:
            time.sleep(2 ** attempt)
    return (url, "error:retries-exhausted")

jobs = []
for sym in COINS:
    pair = f"{sym}USDT"
    d = os.path.join(OUT, f"{sym.lower()}_klines1h")
    os.makedirs(d, exist_ok=True)
    for ym in months:
        fn = f"{pair}-1h-{ym}.zip"
        jobs.append((f"{BASE}/monthly/klines/{pair}/1h/{fn}", os.path.join(d, fn)))
    for day in days:
        fn = f"{pair}-1h-{day}.zip"
        jobs.append((f"{BASE}/daily/klines/{pair}/1h/{fn}", os.path.join(d, fn)))

print(f"total jobs: {len(jobs)}", flush=True)
results = {"404s": [], "failed": [], "downloaded": 0, "exists": 0}
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(fetch, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        url, st = fut.result()
        done += 1
        if st == "404":
            results["404s"].append(url)
        elif st.startswith("error"):
            results["failed"].append((url, st))
        elif st == "ok":
            results["downloaded"] += 1
        else:
            results["exists"] += 1
        if done % 100 == 0:
            print(f"{done}/{len(jobs)} done, 404s={len(results['404s'])}, failed={len(results['failed'])}", flush=True)

print(json.dumps({"downloaded": results["downloaded"], "exists": results["exists"],
                  "404s": len(results["404s"]), "failed": results["failed"]}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/held-out/door2b/download-log.json"), "w") as f:
    json.dump(results, f, indent=2)
