#!/usr/bin/env python3
"""Feasibility sample: HEAD-check data.binance.vision spot klines zips for 10
coins across the top-200 ranks (1,3,5,25,50,75,100,125,150,200), 1h + 15m,
monthly Sep 2024-Oct 2026 + daily Nov 2026 (01-27). Records per file:
200/404 + Content-Length. Downloads one monthly zip per coin per interval
(2025-06, the microsecond-timestamp era) to verify format + measure speed.
Resumable: results JSON written after each coin; re-run skips done coins.
Usage: python sample_check.py [ranks...]  (default the 10 ranks above)"""
import sys, os, json, time, urllib.request, urllib.error, zipfile, io
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data/spot"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/alts-dataset")
UNI = os.path.join(OUT, "universe_top200_2026-11-27.json")
RES = os.path.join(OUT, "sample_availability.json")
RANKS = [int(x) for x in sys.argv[1:]] or [1, 3, 5, 25, 50, 75, 100, 125, 150, 200]

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f"{y:04d}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
days = [f"2026-11-{d:02d}" for d in range(1, 28)]

def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return 200, int(r.headers.get("Content-Length") or 0)
    except urllib.error.HTTPError as e:
        return e.code, 0
    except Exception as e:
        return f"ERR:{e}", 0

def check_coin(coin):
    res = {"coin": coin, "intervals": {}}
    for iv in ("1h", "15m"):
        files = {}
        urls = []
        for ym in months:
            fn = f"{coin}-{iv}-{ym}.zip"
            urls.append((f"monthly:{ym}", f"{BASE}/monthly/klines/{coin}/{iv}/{fn}"))
        for day in days:
            fn = f"{coin}-{iv}-{day}.zip"
            urls.append((f"daily:{day}", f"{BASE}/daily/klines/{coin}/{iv}/{fn}"))
        with ThreadPoolExecutor(max_workers=8) as ex:
            for (key, url), (st, size) in zip(urls, ex.map(lambda u: head(u[1]), urls)):
                files[key] = {"status": st, "bytes": size}
        ok = [k for k, v in files.items() if v["status"] == 200]
        nf = [k for k, v in files.items() if v["status"] == 404]
        res["intervals"][iv] = {
            "n_ok": len(ok), "n_404": len(nf),
            "n_other": len(files) - len(ok) - len(nf),
            "first_available": min(ok) if ok else None,
            "total_bytes": sum(v["bytes"] for v in files.values() if v["status"] == 200),
            "missing_months": [k.split(":")[1] for k, v in files.items()
                               if k.startswith("monthly") and v["status"] != 200],
            "files": files}
    return res

def verify_zip(coin, iv, ym="2025-06"):
    """Download one monthly zip, check bar count + open_time units. Returns dict."""
    fn = f"{coin}-{iv}-{ym}.zip"
    url = f"{BASE}/monthly/klines/{coin}/{iv}/{fn}"
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        return {"coin": coin, "interval": iv, "month": ym, "status": e.code}
    dt = time.time() - t0
    z = zipfile.ZipFile(io.BytesIO(data))
    name = z.namelist()[0]
    rows = z.read(name).decode().strip().split("\n")
    first_ot = int(rows[0].split(",")[0])
    last_ot = int(rows[-1].split(",")[0])
    return {"coin": coin, "interval": iv, "month": ym, "status": 200,
            "zip_bytes": len(data), "download_s": round(dt, 2),
            "speed_kBs": round(len(data) / 1024 / max(dt, 0.01), 1),
            "bars": len(rows), "csv": name,
            "open_time_units": "microseconds" if first_ot >= 10**14 else "milliseconds",
            "first_bar": rows[0][:60], "last_bar": rows[-1][:60]}

def main():
    uni = json.load(open(UNI))
    top = {t["rank7d"]: t["contract"] for t in uni["top200"]}
    results = {}
    if os.path.exists(RES):
        results = json.load(open(RES))
    for r in RANKS:
        coin = top[r]
        if coin in results and results[coin].get("done"):
            print(f"rank {r} {coin}: already done, skip", flush=True)
            continue
        print(f"rank {r} {coin}: HEAD-checking 106 zips ...", flush=True)
        t0 = time.time()
        res = check_coin(coin)
        res["rank7d"] = r
        res["vol7d_usd"] = next(t["vol7d_usd"] for t in uni["top200"] if t["rank7d"] == r)
        res["verify"] = [verify_zip(coin, "1h"), verify_zip(coin, "15m")]
        res["done"] = True
        res["check_s"] = round(time.time() - t0, 1)
        results[coin] = res
        json.dump(results, open(RES, "w"), indent=1)
        i1, i15 = res["intervals"]["1h"], res["intervals"]["15m"]
        print(f"  1h: {i1['n_ok']}/53 ok, first {i1['first_available']}, "
              f"{i1['total_bytes']/1e6:.1f} MB | 15m: {i15['n_ok']}/53 ok, first {i15['first_available']}, "
              f"{i15['total_bytes']/1e6:.1f} MB | verify 1h {res['verify'][0].get('bars')} bars "
              f"({res['verify'][0].get('open_time_units')}), {res['verify'][0].get('speed_kBs')} kB/s", flush=True)
    print("DONE")

if __name__ == "__main__":
    main()
