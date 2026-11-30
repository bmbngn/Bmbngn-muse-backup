#!/usr/bin/env python3
"""Download 1m klines from data.binance.vision: Sep 2024 - Nov 2026.

Usage: download_1m.py BTC ETH BNB   (symbols without USDT suffix)
Monthly zips 2024-09..2026-10 + daily zips 2026-11-01..26.
Skips files that already exist. Writes a manifest JSON per coin.
"""
import os, sys, urllib.request, urllib.error, json, zipfile
from datetime import datetime, timezone

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 27)]

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return "exists"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
        # sanity: must be a valid zip
        if not zipfile.is_zipfile(path):
            os.remove(path)
            return "badzip"
        return "ok"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "404"
        return f"http{e.code}"
    except Exception as e:
        return f"error:{e}"

for sym in sys.argv[1:]:
    pair = f"{sym}USDT"
    sub = f"{sym.lower()}_klines1m"
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    dl, missing, failed = [], [], []
    for ym in months:
        fn = f"{pair}-1m-{ym}.zip"
        url = f"{BASE}/monthly/klines/{pair}/1m/{fn}"
        st = fetch(url, os.path.join(d, fn))
        if st in ("ok", "exists"):
            dl.append(fn)
        elif st == "404":
            missing.append(fn)
        else:
            failed.append((fn, st))
        print(sym, ym, st, flush=True)
    for day in days:
        fn = f"{pair}-1m-{day}.zip"
        url = f"{BASE}/daily/klines/{pair}/1m/{fn}"
        st = fetch(url, os.path.join(d, fn))
        if st in ("ok", "exists"):
            dl.append(fn)
        elif st == "404":
            missing.append(fn)
        else:
            failed.append((fn, st))
        print(sym, day, st, flush=True)
    manifest = {
        "symbol": pair, "interval": "1m", "source": "data.binance.vision",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "directory": sub, "files_downloaded": len(dl), "files": dl,
        "missing_404": missing, "failed": failed,
    }
    with open(os.path.join(OUT, f"{sym.lower()}_klines1m_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(sym, "DONE downloaded:", len(dl), "404:", len(missing), "failed:", len(failed), flush=True)
print("ALL DONE", flush=True)
