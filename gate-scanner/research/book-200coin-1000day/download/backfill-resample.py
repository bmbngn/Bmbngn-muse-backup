#!/usr/bin/env python3
"""D-BACKFILL resample: build 12h / 1d / 3d bars from 1h bars.
- 12h: 12x1h, aligned 00:00/12:00 UTC. Writes ONLY files for months
  2024-03..2024-08, Nov-2026 daily files, and any month whose 12h file is
  missing (24 coins have no 12h dir at all). Existing 12h files untouched.
- 1d: 24x1h, aligned 00:00 UTC. 3d: 72x1h, epoch-aligned 3-day blocks
  (bucket = floor(open / 259200000) * 259200000). Full window 2024-03-03
  to end, into {coinlower}_klines1d/ and {coinlower}_klines3d/.
Same zip layout as other TFs, ms timestamps, Binance kline columns.
Adapted from research/download-76/dl1-resample-12h.py."""
import os, json, zipfile, glob, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
with open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")) as f:
    COINS = json.load(f)

NEW_MONTHS = {f"2024-{m:02d}" for m in range(3, 9)}  # backfilled months

def to_ms(ts):
    return ts // 1000 if ts > 10**14 else ts

def read_1h(sym):
    d = os.path.join(OUT, f"{sym.lower()}_klines1h")
    rows = {}
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                for line in z.read(name).decode().splitlines():
                    if not line.strip():
                        continue
                    p = line.split(",")
                    ot = to_ms(int(p[0]))
                    rows[ot] = [ot, float(p[1]), float(p[2]), float(p[3]),
                                float(p[4]), float(p[5]), to_ms(int(p[6])), float(p[7]),
                                int(p[8]), float(p[9]), float(p[10]), int(p[11])]
    return [rows[k] for k in sorted(rows)]

def aggregate(rows, bucket_ms):
    buckets = defaultdict(list)
    for r in rows:
        buckets[(r[0] // bucket_ms) * bucket_ms].append(r)
    bars = []
    for b in sorted(buckets):
        grp = buckets[b]
        bars.append([
            b, grp[0][1], max(g[2] for g in grp), min(g[3] for g in grp),
            grp[-1][4], sum(g[5] for g in grp), grp[-1][6],
            sum(g[7] for g in grp), sum(g[8] for g in grp),
            sum(g[9] for g in grp), sum(g[10] for g in grp), 0,
        ])
    return bars

def fmt_row(r):
    return (f"{r[0]},{r[1]:.8f},{r[2]:.8f},{r[3]:.8f},{r[4]:.8f},{r[5]:.8f},"
            f"{r[6]},{r[7]:.8f},{r[8]},{r[9]:.8f},{r[10]:.8f},{r[11]}")

def file_key(sym, iv, bar_ms, nov_daily=True):
    dt = datetime.fromtimestamp(bar_ms // 1000, tz=timezone.utc)
    if nov_daily and dt.year == 2026 and dt.month == 11:
        return f"{sym}USDT-{iv}-{dt.strftime('%Y-%m-%d')}"
    return f"{sym}USDT-{iv}-{dt.strftime('%Y-%m')}"

def write_files(sym, iv, bars):
    d = os.path.join(OUT, f"{sym.lower()}_klines{iv}")
    os.makedirs(d, exist_ok=True)
    files = defaultdict(list)
    for bar in bars:
        files[file_key(sym, iv, bar[0])].append(bar)
    written = []
    for key, blist in files.items():
        zpath = os.path.join(d, key + ".zip")
        csvname = key + ".csv"
        buf = io.StringIO()
        for bar in blist:
            buf.write(fmt_row(bar) + "\n")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(csvname, buf.getvalue())
        written.append(key + ".zip")
    return written

summary = {}
for sym in COINS:
    rows = read_1h(sym)
    b12 = aggregate(rows, 43_200_000)
    b1d = aggregate(rows, 86_400_000)
    b3d = aggregate(rows, 259_200_000)
    # 12h: write only new-month files, Nov-2026 files, or missing files.
    # Nov 2026 convention on disk is mixed (51 coins daily files, 25 coins
    # one monthly file): match each coin's existing convention; no-dir coins
    # get the majority (daily) convention.
    d12 = os.path.join(OUT, f"{sym.lower()}_klines12h")
    os.makedirs(d12, exist_ok=True)
    existing12 = set(os.listdir(d12))
    nov_daily = f"{sym}USDT-12h-2026-11.zip" not in existing12
    files12 = defaultdict(list)
    for bar in b12:
        files12[file_key(sym, "12h", bar[0], nov_daily)].append(bar)
    wrote12 = []
    for key, blist in files12.items():
        # key forms: SYMUSDT-12h-YYYY-MM  or  SYMUSDT-12h-YYYY-MM-DD
        parts = key.split("-")
        ym = parts[2] + "-" + parts[3][:2]
        is_new_month = ym in NEW_MONTHS
        is_nov26 = (ym == "2026-11")
        if is_new_month or is_nov26 or (key + ".zip") not in existing12:
            zpath = os.path.join(d12, key + ".zip")
            buf = io.StringIO()
            for bar in blist:
                buf.write(fmt_row(bar) + "\n")
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr(key + ".csv", buf.getvalue())
            wrote12.append(key + ".zip")
    wrote1d = write_files(sym, "1d", b1d)
    wrote3d = write_files(sym, "3d", b3d)
    def fl(bars):
        if not bars:
            return (None, None)
        f = datetime.fromtimestamp(bars[0][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        l = datetime.fromtimestamp(bars[-1][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        return (f, l)
    f12, l12 = fl(b12); f1d, l1d = fl(b1d); f3d, l3d = fl(b3d)
    summary[sym] = {"bars_12h": len(b12), "first_12h": f12, "last_12h": l12,
                    "files_12h_written": len(wrote12),
                    "bars_1d": len(b1d), "first_1d": f1d, "last_1d": l1d,
                    "files_1d_written": len(wrote1d),
                    "bars_3d": len(b3d), "first_3d": f3d, "last_3d": l3d,
                    "files_3d_written": len(wrote3d),
                    "partial_first_12h_bucket": len([r for r in rows if r[0] < (b12[0][0] + 43_200_000)]) < 12 if b12 else False}
    print(sym, summary[sym], flush=True)

with open(os.path.join(DLDIR, "backfill-resample.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote backfill-resample.json")
