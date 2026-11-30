#!/usr/bin/env python3
"""Download Binance-vision monthly 1h klines for the live-setup coins.

Coins: ETH SOL XRP HYPE NEAR UNI INIT PYTH (spot USDT pairs).
Months: 2024-09 .. 2026-11. 404s expected for coins listed later
(HYPE ~Dec 2024, INIT ~Apr 2025). Small zips (~100-200 KB each).
Saves under exit-fixes/live_data/<COIN>/. Idempotent: skips existing.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "live_data")
COINS = ["ETH", "SOL", "XRP", "HYPE", "NEAR", "UNI", "INIT", "PYTH"]

months = []
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if y == 2024 and m < 9:
            continue
        if y == 2026 and m > 11:
            continue
        months.append(f"{y}-{m:02d}")

jobs = []
for coin in COINS:
    d = os.path.join(OUT, coin)
    os.makedirs(d, exist_ok=True)
    for mm in months:
        fn = f"{coin}USDT-1h-{mm}.zip"
        path = os.path.join(d, fn)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        url = (f"https://data.binance.vision/data/spot/monthly/klines/"
               f"{coin}USDT/1h/{fn}")
        jobs.append((url, path))

print(f"{len(jobs)} zips to fetch", flush=True)
# xargs parallel curl; -f fails silently on 404, -sS quiet unless error
lst = "\n".join(f"{u} {p}" for u, p in jobs)
p = subprocess.run(
    ["xargs", "-P", "4", "-n", "2", "sh", "-c",
     'curl -fsS --max-time 60 -o "$1" "$0" || rm -f "$1"'],
    input=lst, text=True, capture_output=True)
print(p.stdout)
print(p.stderr[-2000:] if p.stderr else "")
got = sum(1 for _, path in jobs if os.path.exists(path))
print(f"fetched {got}/{len(jobs)} (remainder: 404 / not listed yet)")
for coin in COINS:
    n = len([f for f in os.listdir(os.path.join(OUT, coin))
             if f.endswith(".zip")])
    print(f"  {coin}: {n} monthly zips")
