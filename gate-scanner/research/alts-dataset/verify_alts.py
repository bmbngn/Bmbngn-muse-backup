#!/usr/bin/env python3
"""Verify all 24 coins x 3 intervals: bar counts, gaps, timestamp normalisation,
NaNs. Reads zips in filename order, one file at a time (light RAM).
Writes manifest.json. Usage: python3 verify_alts.py"""
import os, json, csv, zipfile, math
from datetime import datetime, timezone

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/alts-dataset")
MANIFEST = os.path.join(OUT, "manifest.json")

COINS = {
 "BTC": "Majors", "ETH": "Majors", "BNB": "Majors", "PEPE": "Meme", "SOL": "Layer-1", "LINK": "DeFi/oracle",
 "TAO": "AI", "RENDER": "AI", "FET": "AI",
 "AXS": "Gaming", "SAND": "Gaming", "IMX": "Gaming",
 "ARB": "Layer-2", "OP": "Layer-2", "STRK": "Layer-2",
 "PENDLE": "RWA", "QNT": "RWA", "POLYX": "RWA",
 "FIL": "DePIN", "AR": "DePIN", "THETA": "DePIN",
 "UNI": "DeFi", "AAVE": "DeFi", "INJ": "DeFi",
}
INTERVALS = {"15m": ("klines15", 900), "1h": ("klines1h", 3600), "4h": ("klines4h", 14400)}

def norm_ts(raw):
    v = int(raw)
    if v > 10**15:  # microseconds (some 2025 files)
        return v // 1000, "us"
    return v, "ms"

def verify(coin, iv):
    sub, step_s = INTERVALS[iv]
    d = os.path.join(DATA, f"{coin.lower()}_{sub}")
    files = sorted(f for f in os.listdir(d) if f.endswith(".zip")) if os.path.isdir(d) else []
    bars = 0; gaps = 0; nans = 0; prev = None; first = None; last = None
    ts_kinds = set(); dupes = 0; bad_rows = 0
    for fn in files:
        with zipfile.ZipFile(os.path.join(d, fn)) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                text = fh.read().decode()
        for row in csv.reader(text.splitlines()):
            if len(row) < 6:
                bad_rows += 1; continue
            try:
                ts, kind = norm_ts(row[0]); ts_kinds.add(kind)
                vals = [float(x) for x in row[1:6]]
            except Exception:
                bad_rows += 1; continue
            if any(math.isnan(v) or math.isinf(v) for v in vals):
                nans += 1
            if first is None: first = ts
            last = ts
            if prev is not None:
                delta = (ts - prev) // 1000
                if delta == 0:
                    dupes += 1
                elif delta != step_s:
                    gaps += max(0, delta // step_s - 1)
                    if delta < 0: bad_rows += 1
            prev = ts
            bars += 1
    return {"coin": coin, "category": COINS[coin], "interval": iv, "files": len(files),
            "bars": bars, "gaps_missing_bars": gaps, "dupes": dupes, "nan_rows": nans,
            "bad_rows": bad_rows, "ts_units_seen": sorted(ts_kinds),
            "first_bar_utc": datetime.fromtimestamp(first/1000, tz=timezone.utc).isoformat() if first else None,
            "last_bar_utc": datetime.fromtimestamp(last/1000, tz=timezone.utc).isoformat() if last else None}

manifest = {}
for coin in COINS:
    for iv in INTERVALS:
        r = verify(coin, iv)
        manifest[f"{coin}_{iv}"] = r
        print(f"{coin:7s} {iv:3s} files={r['files']:2d} bars={r['bars']:6d} gaps={r['gaps_missing_bars']:3d} "
              f"dupes={r['dupes']} nan={r['nan_rows']} bad={r['bad_rows']} ts={r['ts_units_seen']} "
              f"{r['first_bar_utc'][:10]} -> {r['last_bar_utc'][:16]}", flush=True)
json.dump(manifest, open(MANIFEST, "w"), indent=1)
tot = {}
for iv in INTERVALS:
    tot[iv] = sum(v["bars"] for k, v in manifest.items() if v["interval"] == iv)
print("TOTAL BARS:", tot, "sum=", sum(tot.values()))
print("TOTAL GAPS:", sum(v["gaps_missing_bars"] for v in manifest.values()),
      "NAN:", sum(v["nan_rows"] for v in manifest.values()),
      "BAD:", sum(v["bad_rows"] for v in manifest.values()))
