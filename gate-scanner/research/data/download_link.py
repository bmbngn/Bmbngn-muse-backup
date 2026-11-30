#!/usr/bin/env python3
"""Download LINKUSDT klines from data.binance.vision: 15m, 1h, 4h, Sep 2024 - Nov 2026."""
import os, urllib.request, urllib.error, json, zipfile

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
INTERVALS = {"15m": "link_klines15", "1h": "link_klines1h", "4h": "link_klines4h"}

# monthly 2024-09 .. 2026-10
months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1

# daily Nov 2026: 01..27
days = [f"2026-11-{d:02d}" for d in range(1, 28)]

results = {"404s": [], "downloaded": {}, "failed": []}

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return "exists"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
        return "ok"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            results["404s"].append(url)
            return "404"
        raise
    except Exception as e:
        results["failed"].append((url, str(e)))
        return f"error:{e}"

for iv, sub in INTERVALS.items():
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    dl = []
    for ym in months:
        fn = f"LINKUSDT-{iv}-{ym}.zip"
        url = f"{BASE}/monthly/klines/LINKUSDT/{iv}/{fn}"
        st = fetch(url, os.path.join(d, fn))
        if st in ("ok", "exists"):
            dl.append(fn)
        print(iv, ym, st, flush=True)
    for day in days:
        fn = f"LINKUSDT-{iv}-{day}.zip"
        url = f"{BASE}/daily/klines/LINKUSDT/{iv}/{fn}"
        st = fetch(url, os.path.join(d, fn))
        if st in ("ok", "exists"):
            dl.append(fn)
        print(iv, day, st, flush=True)
    results["downloaded"][iv] = dl

print(json.dumps({"downloaded_counts": {k: len(v) for k, v in results["downloaded"].items()},
                  "404s": results["404s"], "failed": results["failed"]}, indent=2))
with open(os.path.join(OUT, "link_download_log.json"), "w") as f:
    json.dump(results, f, indent=2)
