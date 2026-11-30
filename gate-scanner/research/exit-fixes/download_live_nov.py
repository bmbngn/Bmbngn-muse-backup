#!/usr/bin/env python3
"""Download Binance-vision DAILY 1h klines for Nov 2026 (month not
closed, so no monthly zip yet) for the live-setup coins, Nov 01-27.
Saves under exit-fixes/live_data/<COIN>/daily/. Idempotent.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "live_data")
COINS = ["ETH", "SOL", "XRP", "HYPE", "NEAR", "UNI", "INIT", "PYTH"]

jobs = []
for coin in COINS:
    d = os.path.join(OUT, coin, "daily")
    os.makedirs(d, exist_ok=True)
    for day in range(1, 28):
        dd = f"2026-11-{day:02d}"
        fn = f"{coin}USDT-1h-{dd}.zip"
        path = os.path.join(d, fn)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        url = (f"https://data.binance.vision/data/spot/daily/klines/"
               f"{coin}USDT/1h/{fn}")
        jobs.append((url, path))

print(f"{len(jobs)} daily zips to fetch", flush=True)
lst = "\n".join(f"{u} {p}" for u, p in jobs)
p = subprocess.run(
    ["xargs", "-P", "4", "-n", "2", "sh", "-c",
     'curl -fsS --max-time 60 -o "$1" "$0" || rm -f "$1"'],
    input=lst, text=True, capture_output=True)
print(p.stderr[-1000:] if p.stderr else "")
got = sum(1 for _, path in jobs if os.path.exists(path))
print(f"fetched {got}/{len(jobs)}")
for coin in COINS:
    n = len([f for f in os.listdir(os.path.join(OUT, coin, "daily"))
             if f.endswith(".zip")])
    print(f"  {coin}: {n} daily Nov zips")
