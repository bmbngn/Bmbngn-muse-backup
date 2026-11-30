#!/usr/bin/env python3
"""Worker 2 retry pass: re-fetch every missing or corrupt file from the first run.
Resume-safe + validates existing zips (testzip). Retries transient errors 3x
with backoff. 12 workers to share the pipe with sibling workers dl1/dl3.
Writes dl2_download_log.json (merged view: counts from disk at the end).
"""
import os, urllib.request, urllib.error, json, threading, time, zipfile
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["JST", "DASH", "AWE", "WIN", "DUSK", "PORTAL", "SYN", "GPS", "DODO",
         "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA"]
INTERVALS = {"15m": "klines15", "1h": "klines1h", "4h": "klines4h"}
WORKERS = 12

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 26)]

results = {"404s": [], "failed": [], "downloaded": {}, "retried_ok": 0, "corrupt_replaced": 0}
lock = threading.Lock()
done = [0]
total = [0]

def valid_zip(path):
    try:
        if os.path.getsize(path) == 0:
            return False
        with zipfile.ZipFile(path) as z:
            if z.testzip() is not None:
                return False
            if not z.namelist():
                return False
        return True
    except Exception:
        return False

def fetch_once(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp = path + ".part"
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            f.write(r.read())
        os.replace(tmp, path)
        return "ok"
    except urllib.error.HTTPError as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        if e.code == 404:
            return "404"
        return f"http{e.code}"
    except Exception as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        return f"error:{e}"

def fetch(job):
    url, path = job
    if os.path.exists(path) and valid_zip(path):
        with lock:
            done[0] += 1
        return "exists"
    if os.path.exists(path):
        with lock:
            results["corrupt_replaced"] += 1
    st = "404"
    for attempt in range(3):
        st = fetch_once(url, path)
        if st in ("ok", "404"):
            break
        time.sleep(5 * (attempt + 1))
    with lock:
        done[0] += 1
        if st == "ok":
            results["retried_ok"] += 1
        elif st == "404":
            results["404s"].append(url)
        else:
            results["failed"].append((url, st))
        if done[0] % 200 == 0:
            print(f"{done[0]}/{total[0]}", flush=True)
    return st

jobs = []
for coin in COINS:
    pair = f"{coin}USDT"
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{suffix}")
        os.makedirs(d, exist_ok=True)
        for ym in months:
            fn = f"{pair}-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
        for day in days:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
total[0] = len(jobs)
print(f"total jobs: {total[0]}", flush=True)

with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    list(ex.map(fetch, jobs))

for coin in COINS:
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{coin.lower()}_{suffix}")
        results["downloaded"][f"{coin}_{iv}"] = len(
            [f for f in os.listdir(d) if f.endswith(".zip") and os.path.getsize(os.path.join(d, f)) > 0])

print(json.dumps({"downloaded": results["downloaded"], "retried_ok": results["retried_ok"],
                  "corrupt_replaced": results["corrupt_replaced"],
                  "n_404": len(results["404s"]), "failed": results["failed"]}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl2_download_log.json"), "w") as f:
    json.dump(results, f, indent=2)
