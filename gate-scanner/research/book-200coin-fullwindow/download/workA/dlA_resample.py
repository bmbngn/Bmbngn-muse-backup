#!/usr/bin/env python3
"""dlA resample: build 12h / 1d / 3d bars from downloaded 1h bars, per coin.

Convention (documented; differs from the 200-coin set only in that 1d/3d
are now ALSO written to disk, same zip layout, so pattern workers can
read them directly instead of resampling on the fly):
  - 12h: 12 x 1h, bucket start = floor(open_time / 12h) * 12h -> 00:00/12:00 UTC.
  - 1d:  24 x 1h, bucket start = floor(open_time / 24h) * 24h -> 00:00 UTC.
  - 3d:  72 x 1h, bucket start = floor(open_time / 72h) * 72h -> EPOCH-ALIGNED.
    Epoch 1970-01-01 00:00 UTC is a bucket boundary. 2024-03-01 is NOT one
    (epoch-day 19783, mod 3 = 1), so the first 3d bucket starts 2024-02-29
    00:00 UTC and is partial (2 days: Mar 1-2) IF bars start Mar 1.
    2024-03-03 00:00 UTC IS a boundary (epoch-day 19785, mod 3 = 0).
    Partial first/last buckets are KEPT (flagged in the summary), never dropped,
    so bar counts stay exactly derivable from the 1h series.
  - Bar fields: open=first 1h open, high=max, low=min, close=last 1h close,
    volume/quote/taker sums, trades sum, close_time=last 1h close_time,
    ignore col = 0. Timestamps normalised to ms (divide by 1000 when >= 1e14,
    same quirk as the 200-coin set: ms Sep-Dec 2024, us from Jan 2025).
  - Prices/volumes formatted %.8f, same as dl1-resample-12h.py.
  - Zip layout mirrors native TFs: monthly files Mar 2024-Oct 2026
    ({SYM}USDT-{tf}-YYYY-MM.zip), daily files for Nov 2026
    ({SYM}USDT-{tf}-YYYY-MM-DD.zip), one CSV per zip, same stem as zip.
    A bar is filed under the month/day of its bucket START (UTC).
"""
import os, json, zipfile, glob, io
from datetime import datetime, timezone
from collections import defaultdict

ROOT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow")
OUT = os.path.join(ROOT, "data")
WORK = os.path.join(ROOT, "download", "workA")
SEL = os.path.join(ROOT, "selection", "fullwindow-76.json")

with open(SEL) as f:
    sel = json.load(f)["selected"]
COINS = [c["symbol"] for c in sel[0:38]]

SPAN = {"12h": (12, 43_200_000), "1d": (24, 86_400_000), "3d": (72, 259_200_000)}

def to_ms(ts):
    return ts // 1000 if ts >= 10**14 else ts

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
    # dedupe on open_time (Binance-side duplicates seen in the 200-coin set)
    dedup, seen, ndup = [], set(), 0
    for r in rows:
        if r[0] in seen:
            ndup += 1
            continue
        seen.add(r[0])
        dedup.append(r)
    return dedup, ndup

def fmt_row(r):
    return (f"{r[0]},{r[1]:.8f},{r[2]:.8f},{r[3]:.8f},{r[4]:.8f},{r[5]:.8f},"
            f"{r[6]},{r[7]:.8f},{r[8]},{r[9]:.8f},{r[10]:.8f},{r[11]}")

def resample(rows, n_hours, span_ms):
    buckets = defaultdict(list)
    for r in rows:
        buckets[(r[0] // span_ms) * span_ms].append(r)
    bars = []
    for b in sorted(buckets):
        grp = buckets[b]
        bars.append([
            b, grp[0][1], max(g[2] for g in grp), min(g[3] for g in grp),
            grp[-1][4], sum(g[5] for g in grp), grp[-1][6],
            sum(g[7] for g in grp), sum(g[8] for g in grp),
            sum(g[9] for g in grp), sum(g[10] for g in grp), 0,
        ])
    return bars, buckets

summary = {}
for sym in COINS:
    rows, ndup = read_1h(sym)
    entry = {"bars_1h_read": len(rows), "dup_1h_rows_dropped": ndup, "timeframes": {}}
    for tf, (n_hours, span_ms) in SPAN.items():
        bars, buckets = resample(rows, n_hours, span_ms)
        partial_first = len(buckets[min(buckets)]) < n_hours if buckets else False
        partial_last = len(buckets[max(buckets)]) < n_hours if buckets else False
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
            for bar in blist:
                buf.write(fmt_row(bar) + "\n")
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr(key + ".csv", buf.getvalue())
        entry["timeframes"][tf] = {
            "bars": len(bars),
            "first": datetime.fromtimestamp(bars[0][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars else None,
            "last": datetime.fromtimestamp(bars[-1][0] // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if bars else None,
            "partial_first_bucket": partial_first,
            "partial_last_bucket": partial_last,
            "first_bucket_1h_bars": len(buckets[min(buckets)]) if buckets else 0,
            "last_bucket_1h_bars": len(buckets[max(buckets)]) if buckets else 0,
            "files": len(files),
        }
    summary[sym] = entry
    print(sym, {tf: v["bars"] for tf, v in entry["timeframes"].items()},
          "dup1h:", ndup, flush=True)

with open(os.path.join(WORK, "dlA-resample-log.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote workA/dlA-resample-log.json")
