#!/usr/bin/env python3
"""D-BACKFILL repair: recompute 12h bars from 1h for all 100 coins, compare
per file key against on-disk content, rewrite any file whose bar set differs.
Root cause found 2026-11-28: 6 coins' pre-existing 12h month files lack the
partial first bucket (dl2/dl3 resample dropped it); dl1's reference script
includes it, so the fix includes it everywhere for consistency."""
import os, json, zipfile, glob, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
with open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")) as f:
    COINS = json.load(f)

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
        bars.append([b, grp[0][1], max(g[2] for g in grp), min(g[3] for g in grp),
                     grp[-1][4], sum(g[5] for g in grp), grp[-1][6],
                     sum(g[7] for g in grp), sum(g[8] for g in grp),
                     sum(g[9] for g in grp), sum(g[10] for g in grp), 0])
    return bars

def fmt_row(r):
    return (f"{r[0]},{r[1]:.8f},{r[2]:.8f},{r[3]:.8f},{r[4]:.8f},{r[5]:.8f},"
            f"{r[6]},{r[7]:.8f},{r[8]},{r[9]:.8f},{r[10]:.8f},{r[11]}")

def file_key(sym, bar_ms, nov_daily):
    dt = datetime.fromtimestamp(bar_ms // 1000, tz=timezone.utc)
    if nov_daily and dt.year == 2026 and dt.month == 11:
        return f"{sym}USDT-12h-{dt.strftime('%Y-%m-%d')}"
    return f"{sym}USDT-12h-{dt.strftime('%Y-%m')}"

def read_disk_bars(zpath):
    bars = []
    with zipfile.ZipFile(zpath) as z:
        for name in z.namelist():
            if name.endswith(".csv"):
                for line in z.read(name).decode().splitlines():
                    if line.strip():
                        bars.append(line.strip())
    return bars

repaired = {}
for sym in COINS:
    bars = aggregate(read_1h(sym), 43_200_000)
    d12 = os.path.join(OUT, f"{sym.lower()}_klines12h")
    existing = set(os.listdir(d12))
    nov_daily = f"{sym}USDT-12h-2026-11.zip" not in existing
    files = defaultdict(list)
    for bar in bars:
        files[file_key(sym, bar[0], nov_daily)].append(bar)
    fixed = []
    for key, blist in files.items():
        zpath = os.path.join(d12, key + ".zip")
        new_lines = [fmt_row(b) for b in blist]
        if os.path.exists(zpath):
            old_lines = read_disk_bars(zpath)
            if old_lines == new_lines:
                continue
            reason = f"disk {len(old_lines)} bars vs computed {len(new_lines)}"
        else:
            reason = "missing file"
        buf = io.StringIO()
        for line in new_lines:
            buf.write(line + "\n")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(key + ".csv", buf.getvalue())
        fixed.append({"file": key + ".zip", "reason": reason})
    if fixed:
        repaired[sym] = fixed
        print(sym, fixed, flush=True)

with open(os.path.join(DLDIR, "backfill-12h-repair.json"), "w") as f:
    json.dump(repaired, f, indent=2)
print("repaired coins:", len(repaired), "| files rewritten:",
      sum(len(v) for v in repaired.values()))
print("wrote backfill-12h-repair.json")
