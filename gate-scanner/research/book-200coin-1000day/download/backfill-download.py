#!/usr/bin/env python3
"""D-BACKFILL: download Mar-Aug 2024 monthly zips (15m/1h/4h) for the existing
100 coins, plus daily zips 2026-11-26/27 (exists-skip; those already present).
Adapted from research/download-76/dl1-download.py. Retries non-404 errors
with backoff; 404 = pre-listing month, recorded not failed."""
import os, urllib.request, urllib.error, json, time, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")

with open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")) as f:
    COINS = json.load(f)
INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}

MONTHS = [f"2024-{m:02d}" for m in range(3, 9)]
DAYS = ["2026-11-26", "2026-11-27"]

def fetch_once(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
        return "ok"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "404"
        return f"error:HTTP {e.code}"
    except Exception as e:
        return f"error:{type(e).__name__}:{e}"

def fetch(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (url, "exists")
    st = fetch_once(url, path)
    for attempt in (1, 2, 3):
        if not st.startswith("error"):
            break
        time.sleep(5 * attempt)
        if os.path.exists(path):
            os.remove(path)
        st = fetch_once(url, path)
    if st.startswith("error") and os.path.exists(path):
        os.remove(path)  # do not leave a partial file for exists-skip to trust
    return (url, st)

jobs = []
for sym in COINS:
    pair = f"{sym}USDT"
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        os.makedirs(d, exist_ok=True)
        for ym in MONTHS:
            fn = f"{pair}-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
        for day in DAYS:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))

print(f"total jobs: {len(jobs)}", flush=True)
results = {"404s": [], "downloaded": 0, "exists": 0, "failed": []}
with ThreadPoolExecutor(max_workers=8) as ex:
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
        if done % 200 == 0:
            print(f"{done}/{len(jobs)} done, ok={results['downloaded']}, "
                  f"exists={results['exists']}, 404s={len(results['404s'])}, "
                  f"failed={len(results['failed'])}", flush=True)

summary = {"total": len(jobs), "downloaded": results["downloaded"],
           "exists": results["exists"], "404s": len(results["404s"]),
           "failed": results["failed"], "404_urls": results["404s"]}
print(json.dumps({k: v for k, v in summary.items() if k != "404_urls"}, indent=2))
with open(os.path.join(DLDIR, "backfill-download-log.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote backfill-download-log.json")
