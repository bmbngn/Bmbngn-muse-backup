#!/usr/bin/env python3
"""DL-B v2: download shard B of the full-window 76 (selection file entries 38-75).

SHARD NOTE (verified from the selection file, 2026-11-28): the task message
described this shard as "HIVE through FLOW", but in
book-200coin-fullwindow/selection/fullwindow-76.json HIVE is index 36 and
LUNA is index 37. The file wins per the task: this shard is entries 38-75 =
BAND..FLOW (38 coins). HIVE/LUNA fall in indices 0-37, i.e. worker A's range
(A's log confirms its shard is DEXE..LUNA, so the two shards cover all 76
with no gap and no overlap). This script re-reads the selection file at
runtime and asserts the slice.

Source: data.binance.vision spot klines. Monthly Mar 2024-Oct 2026 + daily
1-27 Nov 2026. TFs 15m, 1h, 4h. Exists-skip (valid zip only), max 4 workers
(shard worker A runs in parallel).
Storage: research/book-200coin-fullwindow/data/{coinlower}_klines{15,1h,4h}/
(zips stored verbatim as downloaded).

v2 2026-11-28 ~11:52 UTC: switched urllib -> curl after live diagnosis.
urllib hit http.client.IncompleteRead (server closes the connection mid-body
under parallel load: 1 of 4 parallel urllib fetches failed that way in a
live test, while the same 4 URLs via curl all returned 200 in ~1.5 s).
urllib's 2/4/8/16/32 s retry backoff then collapsed throughput to ~0.2
files/s (all 4 worker threads observed sleeping in hrtimer_nanosleep).
curl --retry 5 --retry-all-errors covers error 18 (partial transfer) and
5xx/429; 404 is NOT retried (curl --fail -> rc 22). Same fix as worker A
(dlA_download.py v2), which is progressing on curl.
"""
import os, json, time, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
ROOT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow")
OUT = os.path.join(ROOT, "data")
DLDIR = os.path.join(ROOT, "download")
WORK = os.path.join(DLDIR, "workB")
SEL = os.path.join(ROOT, "selection", "fullwindow-76.json")
LOG = os.path.join(WORK, "dlB-download-log.json")

with open(SEL) as f:
    sel = json.load(f)["selected"]
SHARD = sel[38:76]
COINS = [e["symbol"] for e in SHARD]
assert len(COINS) == 38, f"shard size {len(COINS)}"
assert COINS[0] == "BAND" and COINS[-1] == "FLOW", f"shard endpoints {COINS[0]}..{COINS[-1]}"
assert all(e["pair"] == f"{e['symbol']}USDT" for e in SHARD)
assert all(e["first_bar_date"] == "2024-03-03" for e in SHARD)

INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}
months = []
y, m = 2024, 3
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13: y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 28)]

MAX_ATTEMPTS = 6
incidents = []  # (url, kind, detail) for retries that eventually succeeded or failed

def valid_zip(path):
    try:
        with zipfile.ZipFile(path) as z:
            if not z.namelist():
                return False
            return z.testzip() is None
    except Exception:
        return False

def fetch(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 100 and valid_zip(path):
        return (url, "exists")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        if os.path.exists(path):
            os.remove(path)
        cmd = ["curl", "-sS", "--fail", "--retry", "5", "--retry-all-errors",
               "--retry-delay", "1", "--max-time", "90",
               "-A", "Mozilla/5.0", "-o", path, url]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        except Exception as e:
            incidents.append((url, "retry", f"attempt {attempt} failed: subprocess {type(e).__name__}: {e}"))
            time.sleep(min(2 ** attempt, 16))
            continue
        if p.returncode == 0 and os.path.exists(path) and valid_zip(path):
            if attempt > 1:
                incidents.append((url, "recovered", f"ok on attempt {attempt}"))
            return (url, "ok")
        err = (p.stderr or "").strip().splitlines()
        last_err = f"curl rc={p.returncode}: {err[-1] if err else 'no stderr'}"
        if "404" in last_err or p.returncode == 22:
            if os.path.exists(path):
                os.remove(path)
            return (url, "404")
        incidents.append((url, "retry", f"attempt {attempt} failed: {last_err}"))
        time.sleep(min(2 ** attempt, 16))
    if os.path.exists(path):
        os.remove(path)
    return (url, f"FAILED: {last_err}")

jobs = []
for sym in COINS:
    pair = f"{sym}USDT"
    for iv, suffix in INTERVALS.items():
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        os.makedirs(d, exist_ok=True)
        for ym in months:
            fn = f"{pair}-{iv}-{ym}.zip"
            jobs.append((f"{BASE}/monthly/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))
        for day in days:
            fn = f"{pair}-{iv}-{day}.zip"
            jobs.append((f"{BASE}/daily/klines/{pair}/{iv}/{fn}", os.path.join(d, fn)))

print(f"coins: {len(COINS)} {COINS[0]}..{COINS[-1]}", flush=True)
print(f"total jobs: {len(jobs)}", flush=True)
results = {"404s": [], "failed": [], "downloaded": 0, "exists": 0, "incidents": incidents}
t0 = time.time()
with ThreadPoolExecutor(max_workers=4) as ex:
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
        else:
            results["failed"].append((url, st))
        if done % 500 == 0:
            print(f"{done}/{len(jobs)} done, 404s={len(results['404s'])}, "
                  f"failed={len(results['failed'])}, elapsed={time.time()-t0:.0f}s", flush=True)
            with open(LOG, "w") as f: json.dump(results, f, indent=2)

results["elapsed_s"] = round(time.time() - t0, 1)
print(json.dumps({"total": len(jobs), "downloaded": results["downloaded"],
                  "exists": results["exists"], "404s": len(results["404s"]),
                  "failed": results["failed"], "retries": len(incidents),
                  "elapsed_s": results["elapsed_s"]}, indent=2))
with open(LOG, "w") as f: json.dump(results, f, indent=2)
print("wrote workB/dlB-download-log.json")
