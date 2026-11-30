#!/usr/bin/env python3
"""DOOR 1b/2a forward download: Binance Vision daily klines for 26-28 Nov 2026,
100 coins x 15m/1h/4h, into the same layout as the existing data dirs.
Same URL pattern as download-76/dl1-download.py."""
import os, urllib.request, urllib.error, json
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
LOG = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1b-door2a/download-forward.json")

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
         "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA", "UNI", "AAVE", "INJ", "HYPE", "TRX", "ZEC", "SUI", "ASTER",
         "WLFI", "ONDO", "WLD", "SHIB", "PUMP", "JUP", "MORPHO", "ENA", "KITE", "SKY", "NIGHT", "JST", "DASH", "AWE", "WIN",
         "DUSK", "PORTAL", "SYN", "GPS", "DODO", "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "PENGU", "TRUMP", "VET", "FLOKI", "W", "BONK", "ZK", "VIRTUAL", "PNUT", "HAEDAL",
         "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA", "COMP", "ZRX", "EIGEN", "SFP", "GRT", "ENJ", "SUSHI", "1INCH", "HOT",
         "CRV", "ETHFI", "CHZ", "SNX", "XVS", "ENS", "2Z", "S", "POL", "PYTH", "NEO", "KMNO", "RSR", "AERO", "ICP", "ALGO"]
INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}
DAYS = ["2026-11-26", "2026-11-27", "2026-11-28"]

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
        return (url, f"404" if e.code == 404 else f"error:HTTP {e.code}")
    except Exception as e:
        return (url, f"error:{e}")

jobs = []
for sym in COINS:
    pair = f"{sym}USDT"
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        os.makedirs(d, exist_ok=True)
        for day in DAYS:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))

print(f"total jobs: {len(jobs)}", flush=True)
results = {"downloaded": [], "exists": [], "404s": [], "failed": []}
with ThreadPoolExecutor(max_workers=16) as ex:
    futs = {ex.submit(fetch, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        url, st = fut.result()
        done += 1
        if st == "ok":
            results["downloaded"].append(url)
        elif st == "exists":
            results["exists"].append(url)
        elif st == "404":
            results["404s"].append(url)
        else:
            results["failed"].append((url, st))
        if done % 200 == 0:
            print(f"{done}/{len(jobs)} done, ok={len(results['downloaded'])}, "
                  f"404={len(results['404s'])}, failed={len(results['failed'])}", flush=True)

summary = {"total": len(jobs), "downloaded": len(results["downloaded"]),
           "exists": len(results["exists"]), "404s": len(results["404s"]),
           "failed": results["failed"], "days_attempted": DAYS}
print(json.dumps(summary, indent=2))
with open(LOG, "w") as f:
    json.dump({"summary": summary, "downloaded_urls": results["downloaded"],
               "not_found_urls": results["404s"]}, f, indent=2)
