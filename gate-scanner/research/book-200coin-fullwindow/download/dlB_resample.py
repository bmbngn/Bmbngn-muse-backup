#!/usr/bin/env python3
"""DL-B: resample 12h / 1d / 3d from downloaded 1h bars (shard B, entries 38-75).
12h buckets 00:00/12:00 UTC; 1d 00:00 UTC; 3d epoch-aligned (72h from
1970-01-01, bucket = floor(open / 259200000) * 259200000).
Same zip layout as native TFs: monthly zips, daily zips for Nov 2026
(bucket-start month/day decides the file name).
OHLCV aggregated in standard 12-col Binance kline format, ms timestamps
(normalised: microsecond open/close_time // 1000 when > 1e13).
First bucket partial for mid-bucket listings (noted, not dropped); last
bucket partial at window end (noted). Full-window 3d count is 335, NOT 334:
the epoch-aligned grid starts 2024-02-29 and ends 2026-11-27, so there are
two partial edge buckets (Feb 29: Mar 1-2 only; Nov 27: Nov 27 only) on top
of 333 full buckets. This matches the existing data/ convention exactly
(BTC 3d = 335 bars, first 2024-02-29, last 2026-11-27; newB-summary.json
records the same 335 for every full-window coin). The task brief's "334"
assumed 1002/3 with no edge buckets and is off by one.
Adapted from research/book-200coin-1000day/download/newB_resample.py."""
import os, json, zipfile, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/data")
DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/download")
SEL = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/selection/fullwindow-76.json")

with open(SEL) as f:
    sel = json.load(f)["selected"]
COINS = [e["symbol"] for e in sel[38:76]]
assert len(COINS) == 38 and COINS[0] == "BAND" and COINS[-1] == "FLOW"

SPECS = {"12h": 12*3600*1000, "1d": 24*3600*1000, "3d": 72*3600*1000}
EXPECT_PER_BUCKET = {"12h": 12, "1d": 24, "3d": 72}

def norm_ms(v):
    v = int(v)
    return v // 1000 if v > 10**13 else v

def read_1h(sym):
    d = os.path.join(OUT, f"{sym.lower()}_klines1h")
    rows = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"): continue
        with zipfile.ZipFile(os.path.join(d, fn)) as z:
            for name in z.namelist():
                if not name.endswith(".csv"): continue
                for line in z.read(name).decode().splitlines():
                    if not line.strip(): continue
                    p = line.split(",")
                    rows.append([norm_ms(p[0]), float(p[1]), float(p[2]), float(p[3]),
                                 float(p[4]), float(p[5]), norm_ms(p[6]), float(p[7]),
                                 int(float(p[8])), float(p[9]), float(p[10]), int(p[11])])
    rows.sort(key=lambda r: r[0])
    seen, out = set(), []
    for r in rows:
        if r[0] in seen: continue
        seen.add(r[0]); out.append(r)
    return out

def fmt_row(r):
    return (f"{r[0]},{r[1]:.8f},{r[2]:.8f},{r[3]:.8f},{r[4]:.8f},{r[5]:.8f},"
            f"{r[6]},{r[7]:.8f},{r[8]},{r[9]:.8f},{r[10]:.8f},{r[11]}")

summary = {}
for sym in COINS:
    rows = read_1h(sym)
    entry = {"bars_1h": len(rows)}
    for tf, span in SPECS.items():
        buckets = defaultdict(list)
        for r in rows:
            buckets[(r[0] // span) * span].append(r)
        bars = []
        notes = []
        for b in sorted(buckets):
            grp = buckets[b]
            if len(grp) < EXPECT_PER_BUCKET[tf]:
                dt = datetime.fromtimestamp(b//1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
                if b == min(buckets):
                    notes.append(f"first {tf} bucket {dt} UTC has {len(grp)}/{EXPECT_PER_BUCKET[tf]} hourly bars (listing mid-bucket / window start)")
                elif b == max(buckets):
                    notes.append(f"last {tf} bucket {dt} UTC has {len(grp)}/{EXPECT_PER_BUCKET[tf]} hourly bars (window end)")
                else:
                    notes.append(f"MID {tf} bucket {dt} UTC has {len(grp)}/{EXPECT_PER_BUCKET[tf]} hourly bars (1h gap!)")
            bars.append([b, grp[0][1], max(g[2] for g in grp), min(g[3] for g in grp),
                         grp[-1][4], sum(g[5] for g in grp), grp[-1][6],
                         sum(g[7] for g in grp), sum(g[8] for g in grp),
                         sum(g[9] for g in grp), sum(g[10] for g in grp), 0])
        d = os.path.join(OUT, f"{sym.lower()}_klines{tf}")
        os.makedirs(d, exist_ok=True)
        files = defaultdict(list)
        for bar in bars:
            dt = datetime.fromtimestamp(bar[0] // 1000, tz=timezone.utc)
            if dt.year == 2026 and dt.month == 11:
                key = f"{sym}USDT-{tf}-{dt.strftime('%Y-%m-%d')}"
            else:
                key = f"{sym}USDT-{tf}-{dt.strftime('%Y-%m')}"
            files[key].append(bar)
        for key, blist in files.items():
            zpath = os.path.join(d, key + ".zip")
            buf = io.StringIO()
            for bar in blist: buf.write(fmt_row(bar) + "\n")
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr(key + ".csv", buf.getvalue())
        entry[tf] = {"bars": len(bars), "files": len(files),
                     "first": datetime.fromtimestamp(bars[0][0]//1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars else None,
                     "last": datetime.fromtimestamp(bars[-1][0]//1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars else None,
                     "notes": notes}
    summary[sym] = entry
    print(sym, {k: (v["bars"] if isinstance(v, dict) else v) for k, v in entry.items()}, flush=True)

with open(os.path.join(DLDIR, "workB", "dlB-resample-log.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote workB/dlB-resample-log.json")
