#!/usr/bin/env python3
"""Download 18 NEW alts coins: 15m, 1h, 4h spot klines, Sep 2024 - Nov 2026,
from data.binance.vision (monthly zips Sep 2024-Oct 2026 + daily zips Nov 2026).
Resumable: skips existing non-empty files; per-coin progress JSON after each
coin; safe to re-run. Usage: python3 download_alts.py [COIN ...]"""
import os, sys, json, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data/spot"
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/alts-dataset")
LOG = os.path.join(OUT, "download_log.json")

COINS = {
 "TAOUSDT": "AI", "RENDERUSDT": "AI", "FETUSDT": "AI",
 "AXSUSDT": "Gaming", "SANDUSDT": "Gaming", "IMXUSDT": "Gaming",
 "ARBUSDT": "Layer-2", "OPUSDT": "Layer-2", "STRKUSDT": "Layer-2",
 "PENDLEUSDT": "RWA", "QNTUSDT": "RWA", "POLYXUSDT": "RWA",
 "FILUSDT": "DePIN", "ARUSDT": "DePIN", "THETAUSDT": "DePIN",
 "UNIUSDT": "DeFi", "AAVEUSDT": "DeFi", "INJUSDT": "DeFi",
}
INTERVALS = {"15m": "klines15", "1h": "klines1h", "4h": "klines4h"}

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13: y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 28)]  # through Nov 27

def fetch(url, path, tries=3):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return "exists"
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
            return "ok"
        except urllib.error.HTTPError as e:
            if os.path.exists(path): os.remove(path)
            return f"http{e.code}"
        except Exception as e:
            if attempt == tries - 1:
                if os.path.exists(path): os.remove(path)
                return f"err:{e}"
            time.sleep(2)
    return "err"

def download_one(args):
    coin, iv, kind, tag = args
    sub = INTERVALS[iv]
    outdir = os.path.join(DATA, f"{coin[:-4].lower()}_{sub}")
    os.makedirs(outdir, exist_ok=True)
    fn = f"{coin}-{iv}-{tag}.zip"
    url = f"{BASE}/{kind}/klines/{coin}/{iv}/{fn}"
    return fetch(url, os.path.join(outdir, fn))

def main():
    targets = sys.argv[1:] or list(COINS)
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    t0 = time.time()
    for coin in targets:
        jobs = []
        for iv in INTERVALS:
            for ym in months:
                jobs.append((coin, iv, "monthly", ym))
            for d in days:
                jobs.append((coin, iv, "daily", d))
        counts = {}
        with ThreadPoolExecutor(max_workers=8) as ex:
            for r in ex.map(download_one, jobs):
                counts[r if r.startswith(("http", "err")) else r] = counts.get(r if r.startswith(("http", "err")) else r, 0) + 1
        n_ok = counts.get("ok", 0); n_ex = counts.get("exists", 0)
        fails = {k: v for k, v in counts.items() if k not in ("ok", "exists")}
        log[coin] = {"category": COINS[coin], "downloaded": n_ok, "already_present": n_ex,
                     "failures": fails, "total_jobs": len(jobs), "elapsed_s": round(time.time() - t0, 1)}
        json.dump(log, open(LOG, "w"), indent=1)
        print(f"{coin} ({COINS[coin]}): +{n_ok} new, {n_ex} present, failures={fails}  [{time.time()-t0:.0f}s]", flush=True)
    print(f"DONE {len(targets)} coins in {time.time()-t0:.0f}s")
    print(f"total size: see du in report")

if __name__ == "__main__":
    main()
