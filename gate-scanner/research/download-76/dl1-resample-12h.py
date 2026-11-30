#!/usr/bin/env python3
"""DL1 12h resample: build 12h bars from downloaded 1h bars (12 x 1h,
aligned 00:00/12:00 UTC). Same zip layout as other TFs:
{SYM}USDT-12h-YYYY-MM.zip (monthly) / {SYM}USDT-12h-YYYY-MM-DD.zip (daily Nov),
each containing one CSV with standard Binance kline columns."""
import os, json, zipfile, glob, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP",
         "JUP","MORPHO","ENA","KITE","SKY","NIGHT",
         "PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL"]

def to_ms(ts):
    # Binance Vision switched open_time/close_time precision from ms (13 digits)
    # to microseconds (16 digits) in files from ~mid-2025 onward. Normalize to ms.
    return ts // 1000 if ts > 10**14 else ts

def read_1h(sym):
    d = os.path.join(OUT, f"{sym.lower()}_klines1h")
    rows = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                for line in z.read(name).decode().splitlines():
                    if not line.strip():
                        continue
                    p = line.split(",")
                    rows.append([to_ms(int(p[0])), float(p[1]), float(p[2]), float(p[3]),
                                 float(p[4]), float(p[5]), to_ms(int(p[6])), float(p[7]),
                                 int(p[8]), float(p[9]), float(p[10]), int(p[11])])
    rows.sort(key=lambda r: r[0])
    return rows

def fmt_row(r):
    # keep Binance's 8-decimal style for prices/volumes
    return (f"{r[0]},{r[1]:.8f},{r[2]:.8f},{r[3]:.8f},{r[4]:.8f},{r[5]:.8f},"
            f"{r[6]},{r[7]:.8f},{r[8]},{r[9]:.8f},{r[10]:.8f},{r[11]}")

summary = {}
for sym in COINS:
    rows = read_1h(sym)
    buckets = defaultdict(list)
    for r in rows:
        # 12h bucket start: floor open_time to 12h boundary (UTC)
        bucket = (r[0] // 43200000) * 43200000
        buckets[bucket].append(r)
    bars12 = []
    partial_first = False
    for b in sorted(buckets):
        grp = buckets[b]
        if len(grp) < 12:
            # partial bucket: only possible at listing start (first bucket)
            # or at the very end of the window; flag it
            if b == min(buckets):
                partial_first = True
        bars12.append([
            b,
            grp[0][1],                       # open
            max(g[2] for g in grp),          # high
            min(g[3] for g in grp),          # low
            grp[-1][4],                      # close
            sum(g[5] for g in grp),          # volume
            grp[-1][6],                      # close_time
            sum(g[7] for g in grp),          # quote volume
            sum(g[8] for g in grp),          # trades
            sum(g[9] for g in grp),          # taker buy base
            sum(g[10] for g in grp),         # taker buy quote
            0,
        ])
    # group bars into monthly / daily files matching the other TFs' layout
    d12 = os.path.join(OUT, f"{sym.lower()}_klines12h")
    os.makedirs(d12, exist_ok=True)
    files = defaultdict(list)
    for bar in bars12:
        dt = datetime.fromtimestamp(bar[0] // 1000, tz=timezone.utc)
        if dt.year == 2026 and dt.month == 11:
            key = f"{sym}USDT-12h-{dt.strftime('%Y-%m-%d')}"
        else:
            key = f"{sym}USDT-12h-{dt.strftime('%Y-%m')}"
        files[key].append(bar)
    for key, blist in files.items():
        zpath = os.path.join(d12, key + ".zip")
        csvname = key + ".csv"
        buf = io.StringIO()
        for bar in blist:
            buf.write(fmt_row(bar) + "\n")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(csvname, buf.getvalue())
    first = datetime.fromtimestamp(bars12[0][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars12 else None
    last = datetime.fromtimestamp(bars12[-1][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars12 else None
    summary[sym] = {"bars_12h": len(bars12), "first": first, "last": last,
                    "partial_first_bucket": partial_first,
                    "files": len(files)}
    print(sym, summary[sym], flush=True)

with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl1-resample-12h.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote dl1-resample-12h.json")
