#!/usr/bin/env python3
"""Ballistic download: 15m klines from data.binance.vision for 8 coins.
Spot: MOVE, XPL, TST. Futures UM (no Binance spot exists): MELANIA, KAS,
RIVER, PIPPIN, IP (IP only Feb 2025-Jun 2026; see notes).
Monthly zips Sep 2024-Oct 2026 + daily zips 1-27 Nov 2026.
Futures Vision CSVs carry a header row; it is stripped on repack so stored
files match the spot layout exactly (12 cols, no header). IP Jun 2026 is
truncated at the last live bar (2026-06-28 09:00 UTC); the flat filler bars
after that (and Jul-Oct flat files) are NOT stored."""
import os, urllib.request, urllib.error, json, zipfile, io
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_SPOT = "https://data.binance.vision/data/spot"
BASE_FUT = "https://data.binance.vision/data/futures/um"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")

# sym -> (base, first_month, last_month) ; months inclusive YYYY-MM
JOBS_SPEC = {
    "MOVE":    (BASE_SPOT, "2024-09", "2026-10"),
    "XPL":     (BASE_SPOT, "2024-09", "2026-10"),
    "TST":     (BASE_SPOT, "2024-09", "2026-10"),
    "MELANIA": (BASE_FUT,  "2024-09", "2026-10"),
    "KAS":     (BASE_FUT,  "2024-09", "2026-10"),
    "RIVER":   (BASE_FUT,  "2024-09", "2026-10"),
    "PIPPIN":  (BASE_FUT,  "2024-09", "2026-10"),
    "IP":      (BASE_FUT,  "2025-02", "2026-06"),  # truncated; flat after 28 Jun 2026
}
DAYS = [f"2026-11-{d:02d}" for d in range(1, 28)]
IP_LAST_LIVE_MS = 1782637200000  # 2026-06-28 09:00 UTC (ms); IP fut flat after this

def months_between(a, b):
    y, m = map(int, a.split("-"))
    y2, m2 = map(int, b.split("-"))
    out = []
    while (y, m) <= (y2, m2):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out

def clean_csv(data: bytes, sym: str, fname: str) -> bytes:
    """Strip a header row if present; for IP Jun 2026 drop flat filler bars
    after the last live bar. Returns repacked zip bytes (same inner name)."""
    zin = zipfile.ZipFile(io.BytesIO(data))
    names = zin.namelist()
    assert len(names) == 1, (fname, names)
    raw = zin.read(names[0]).decode()
    lines = [l for l in raw.splitlines() if l.strip()]
    if lines and lines[0].startswith("open_time"):
        lines = lines[1:]
    if sym == "IP" and fname.endswith("2026-06.zip"):
        kept = []
        for l in lines:
            p = l.split(",")
            ts = int(p[0])
            ts_ms = ts // 1000 if ts > 10**14 else ts
            if ts_ms <= IP_LAST_LIVE_MS:
                kept.append(l)
        lines = kept
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(names[0], ("\n".join(lines) + "\n").encode())
    return buf.getvalue()

def fetch(job):
    url, path, sym, fname = job
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (url, "exists")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return (url, "404")
        return (url, f"error:HTTP {e.code}")
    except Exception as e:
        return (url, f"error:{e}")
    try:
        cleaned = clean_csv(data, sym, fname)
    except Exception as e:
        return (url, f"error:repack:{e}")
    with open(path, "wb") as f:
        f.write(cleaned)
    return (url, "ok")

jobs = []
for sym, (base, first_m, last_m) in JOBS_SPEC.items():
    pair = f"{sym}USDT"
    d = os.path.join(OUT, f"{sym.lower()}_klines15")
    os.makedirs(d, exist_ok=True)
    for ym in months_between(first_m, last_m):
        fn = f"{pair}-15m-{ym}.zip"
        jobs.append((f"{base}/monthly/klines/{pair}/15m/{fn}", os.path.join(d, fn), sym, fn))
    if sym != "IP":  # IP dead after Jun 2026; no daily Nov files exist
        for day in DAYS:
            fn = f"{pair}-15m-{day}.zip"
            jobs.append((f"{base}/daily/klines/{pair}/15m/{fn}", os.path.join(d, fn), sym, fn))

print(f"total jobs: {len(jobs)}", flush=True)
results = {"404s": [], "downloaded": 0, "failed": [], "exists": 0}
with ThreadPoolExecutor(max_workers=16) as ex:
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
        elif st.startswith("error"):
            results["failed"].append((url, st))
        if done % 100 == 0:
            print(f"{done}/{len(jobs)} done, 404s={len(results['404s'])}, failed={len(results['failed'])}", flush=True)

print(json.dumps({"total": len(jobs), "downloaded": results["downloaded"],
                  "exists": results["exists"], "404s": len(results["404s"]),
                  "failed": results["failed"]}, indent=2))
with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/ballistic-dl-log.json"), "w") as f:
    json.dump(results, f, indent=2)
