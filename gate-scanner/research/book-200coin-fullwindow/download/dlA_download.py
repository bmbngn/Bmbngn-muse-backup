#!/usr/bin/env python3
"""dlA: download shard A (selection entries 0-37) of the 76 full-window coins.

Source: Binance Vision public spot klines, no keys.
  Monthly zips Mar 2024 -> Oct 2026 + daily zips 1-27 Nov 2026.
  Timeframes 15m, 1h, 4h (native).
Storage: ~/workspace/gate-scanner/research/book-200coin-fullwindow/data/
  {coinlower}_klines15/ | _klines1h/ | _klines4h/  (zips verbatim).
Coins read from selection/fullwindow-76.json field 'selected', entries 0-37.
  File wins over any hand-typed list: this run's shard is DEXE..LUNA
  (task text said "DEXE through ALPINE", but entry 37 in the file is LUNA;
  ALPINE is entry 35. Shard = first 38 entries of the file.)
Concurrency: 4 workers (shard B downloads the other 38 in parallel).
Retries: curl --retry 5 --retry-all-errors (1 s delay) inside, plus up to 6
  outer attempts with capped backoff; 404 recorded (pre-listing month) and
  NOT retried. Resume: existing file skipped only if it is a VALID zip
  (testzip clean) — a partial/corrupt file from a killed run is re-downloaded.
  v2 2026-11-28 ~11:50 UTC: switched urllib -> curl after live diagnosis:
  urllib hit http.client.IncompleteRead (server closes mid-body under
  parallel load) and its 2/4/8/16/32 s backoff collapsed throughput to
  ~0.5 files/s; curl did the same 4-way load at ~1.5 s/file, 0 failures.
"""
import os, json, time, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://data.binance.vision/data/spot"
ROOT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow")
OUT = os.path.join(ROOT, "data")
WORK = os.path.join(ROOT, "download", "workA")
SEL = os.path.join(ROOT, "selection", "fullwindow-76.json")

with open(SEL) as f:
    sel = json.load(f)["selected"]
COINS = [c["symbol"] for c in sel[0:38]]
assert len(COINS) == 38, COINS
print("shard A coins:", COINS, flush=True)

INTERVALS = {"15m": "15", "1h": "1h", "4h": "4h"}

months = []
y, m = 2024, 3
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 28)]

MAX_ATTEMPTS = 6
incidents = []  # (url, kind, detail) for retries that eventually succeeded or failed

def valid_zip(path):
    """True only if the file is a readable zip with a clean central directory."""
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
    # curl, not urllib: under parallel load Binance Vision closes connections
    # mid-body (http.client.IncompleteRead in urllib) and urllib's retry
    # backoff then collapses throughput to ~0.5 files/s. curl retried the
    # same 4-way load at ~1.5 s/file with zero failures in a live test.
    # --retry-all-errors covers error 18 (partial transfer) and 5xx/429;
    # 404 is NOT retried by curl (--fail makes it exit 22 immediately).
    # NOTE: curl writes the file itself; a failed attempt leaves a partial
    # file, so success is only accepted after valid_zip() passes.
    for attempt in range(1, MAX_ATTEMPTS + 1):
        if os.path.exists(path):
            os.remove(path)
        cmd = ["curl", "-sS", "--fail", "--retry", "5", "--retry-all-errors",
               "--retry-delay", "1", "--max-time", "90",
               "-A", "Mozilla/5.0", "-o", path, url]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if p.returncode == 0 and os.path.exists(path) and valid_zip(path):
            if attempt > 1:
                incidents.append((url, "recovered", f"ok on attempt {attempt}"))
            return (url, "ok")
        err = (p.stderr or "").strip().splitlines()
        last_err = f"curl rc={p.returncode}: {err[-1] if err else 'no stderr'}"
        if "404" in last_err or p.returncode == 22:
            # HTTP 404 (curl --fail -> rc 22): pre-listing month, do not retry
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

results["elapsed_s"] = round(time.time() - t0, 1)
print(json.dumps({"total": len(jobs), "downloaded": results["downloaded"],
                  "exists": results["exists"], "404s": len(results["404s"]),
                  "failed": results["failed"], "retries": len(incidents),
                  "elapsed_s": results["elapsed_s"]}, indent=2))
os.makedirs(WORK, exist_ok=True)
with open(os.path.join(WORK, "dlA-download-log.json"), "w") as f:
    json.dump(results, f, indent=2)
print("wrote workA/dlA-download-log.json")
