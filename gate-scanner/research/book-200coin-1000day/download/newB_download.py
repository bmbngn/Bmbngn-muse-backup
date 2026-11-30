#!/usr/bin/env python3
"""D-NEW-B: download last 50 of universe-100new (indices 50-99).
Source: data.binance.vision spot klines. Monthly Mar 2024-Oct 2026 + daily 1-27 Nov 2026.
TFs 15m, 1h, 4h. Exists-skip (valid zip only), retry with backoff, low parallelism.
Adapted from research/download-76/dl3_download.py."""
import os, json, urllib.request, urllib.error, zipfile, time, random
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
LOG = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download/newB-download-log.json")
COINS = ["DIA","ZEN","BEAMX","REZ","FORM","PLUME","IO","AIXBT","XVG","SPK",
"GALA","APE","MAV","AMP","JASMY","ID","GTC","GMT","C98","ONE",
"AXL","TLM","LDO","SXT","PARTI","LISTA","WCT","ZBT","SAHARA","ANIME",
"CGPT","MITO","TURBO","ANKR","SLP","CVC","SUPER","XEC","CFX","IOTA",
"XTZ","ORCA","A","RUNE","GLM","WIF","SEI","JTO","KAIA","TIA"]
assert len(COINS)==50
TFS = ["15m", "1h", "4h"]
TF_DIR = {"15m": "15", "1h": "1h", "4h": "4h"}
months = []
y, m = 2024, 3
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13: y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 28)]

def valid_zip(path):
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith(".csv")]
            return bool(names) and z.testzip() is None
    except Exception:
        return False

def fetch_one(args):
    sym, tf, period, kind = args
    pair = f"{sym}USDT"
    fn = f"{pair}-{tf}-{period}.zip"
    d = os.path.join(OUT, f"{sym.lower()}_klines{TF_DIR[tf]}")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, fn)
    if os.path.exists(path) and os.path.getsize(path) > 0 and valid_zip(path):
        return (sym, tf, period, "exists")
    url = f"{BASE}/{kind}/klines/{pair}/{tf}/{fn}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            tmp = path + ".tmp"
            with open(tmp, "wb") as f: f.write(data)
            if not valid_zip(tmp):
                os.remove(tmp)
                raise ValueError("downloaded file is not a valid zip")
            os.replace(tmp, path)
            return (sym, tf, period, "ok")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                if os.path.exists(path): os.remove(path)
                return (sym, tf, period, "404")
            time.sleep(2 ** attempt * 2 + random.random())
        except Exception as e:
            time.sleep(2 ** attempt * 2 + random.random())
            if attempt == 4:
                return (sym, tf, period, f"error:{type(e).__name__}:{e}")
    return (sym, tf, period, "error:unknown")

jobs = []
for sym in COINS:
    for tf in TFS:
        for ym in months: jobs.append((sym, tf, ym, "monthly"))
        for day in days: jobs.append((sym, tf, day, "daily"))

results = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(fetch_one, j): j for j in jobs}
    done = 0
    for fut in as_completed(futs):
        sym, tf, period, st = fut.result()
        r = results.setdefault(f"{sym}/{tf}", {"ok": 0, "exists": 0, "404": [], "failed": []})
        if st in ("ok", "exists"): r[st] += 1
        elif st == "404": r["404"].append(period)
        else: r["failed"].append((period, st))
        done += 1
        if done % 500 == 0:
            print(f"{done}/{len(jobs)} done", flush=True)
            with open(LOG, "w") as f: json.dump(results, f, indent=2)

print(json.dumps(results, indent=2))
with open(LOG, "w") as f: json.dump(results, f, indent=2)
print("TOTAL jobs:", len(jobs))
print("FAILED:", {k: v["failed"] for k, v in results.items() if v["failed"]})
