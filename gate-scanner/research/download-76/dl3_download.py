#!/usr/bin/env python3
"""Download worker 3 of 3 — 76-coin dataset expansion.
Coins: COMP ZRX EIGEN SFP GRT ENJ SUSHI 1INCH HOT CRV ETHFI CHZ SNX XVS ENS
       2Z S POL PYTH NEO KMNO RSR AERO ICP ALGO
Source: data.binance.vision, spot monthly zips Sep 2024-Oct 2026 + daily zips
1-25 Nov 2026. TFs 15m, 1h, 4h. 12h resampled from 1h (00:00/12:00 UTC).
Layout mirrors existing dirs: {coinlower}_klines{tf}/ containing
{SYM}USDT-{tf}-YYYY-MM.zip / {SYM}USDT-{tf}-YYYY-MM-DD.zip, each holding one CSV.
"""
import os, json, urllib.request, urllib.error, zipfile, io
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV",
         "ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO",
         "KMNO","RSR","AERO","ICP","ALGO"]
TFS = ["15m", "1h", "4h"]
TF_DIR = {"15m": "15", "1h": "1h", "4h": "4h"}  # existing convention: sol_klines15, not klines15m

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 26)]  # dataset ends 25 Nov 2026

def fetch_one(args):
    sym, tf, period, kind = args
    pair = f"{sym}USDT"
    fn = f"{pair}-{tf}-{period}.zip"
    sub = f"{sym.lower()}_klines{TF_DIR[tf]}"
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, fn)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (sym, tf, period, "exists")
    url = f"{BASE}/{kind}/klines/{pair}/{tf}/{fn}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return (sym, tf, period, "ok")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return (sym, tf, period, "404")
            if attempt == 2:
                return (sym, tf, period, f"error:HTTP {e.code}")
        except Exception as e:
            if attempt == 2:
                return (sym, tf, period, f"error:{e}")
    return (sym, tf, period, "error:unknown")

jobs = []
for sym in COINS:
    for tf in TFS:
        for ym in months:
            jobs.append((sym, tf, ym, "monthly"))
        for day in days:
            jobs.append((sym, tf, day, "daily"))

results = {}  # (sym,tf) -> {"ok":n,"exists":n,"404":[periods],"failed":[...]}
with ThreadPoolExecutor(max_workers=25) as ex:
    futs = {ex.submit(fetch_one, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        sym, tf, period, st = fut.result()
        r = results.setdefault((sym, tf), {"ok": 0, "exists": 0, "404": [], "failed": []})
        if st in ("ok", "exists"):
            r[st] += 1
        elif st == "404":
            r["404"].append(period)
        else:
            r["failed"].append((period, st))
        done += 1
        if done % 500 == 0:
            print(f"{done}/{len(jobs)} done", flush=True)

print(json.dumps({f"{k[0]}/{k[1]}": v for k, v in sorted(results.items())}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl3-download-log.json"), "w") as f:
    json.dump({f"{k[0]}/{k[1]}": v for k, v in sorted(results.items())}, f, indent=2)
print("TOTAL jobs:", len(jobs))
