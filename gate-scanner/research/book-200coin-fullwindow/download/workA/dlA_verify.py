#!/usr/bin/env python3
"""dlA verify: read every downloaded + resampled zip per coin/TF, count bars,
check open_time continuity, flag gaps/duplicates, check start/end.
Writes dlA-verify.json (workA) and returns the per-coin table used by
dlA-summary.json. Expected full-window counts (1002 days, 2024-03-01 ->
2026-11-27): 15m 96192, 1h 24048, 4h 6012, 12h 2004, 1d 1002, 3d 334.
Last complete bars of 27 Nov 2026: 15m 23:45, 1h 23:00, 4h 20:00,
12h 12:00, 1d 00:00, 3d 00:00 (3d bucket containing Nov 27 starts Nov 26
if epoch-aligned: Nov 26 00:00 UTC is a boundary; check dynamically).
Also records zip file counts and total bytes per coin/TF.
"""
import os, json, zipfile, glob
from datetime import datetime, timezone

ROOT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow")
OUT = os.path.join(ROOT, "data")
WORK = os.path.join(ROOT, "download", "workA")
SEL = os.path.join(ROOT, "selection", "fullwindow-76.json")

with open(SEL) as f:
    sel = json.load(f)["selected"]
COINS = [c["symbol"] for c in sel[0:38]]

STEP = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000,
        "12h": 43_200_000, "1d": 86_400_000, "3d": 259_200_000}
EXPECTED = {"15m": 96192, "1h": 24048, "4h": 6012, "12h": 2004, "1d": 1002, "3d": 335}
# 3d corrected 334 -> 335: the task brief said 334 (= 1002/3), but 3d buckets
# are EPOCH-ALIGNED, and the window's first bucket starts 2024-02-29 00:00 UTC
# (partial, Mar 1-2 only) while the last starts 2026-11-27 00:00 UTC (partial,
# Nov 27 only). Bucket starts Feb 29 2024 .. Nov 27 2026 step 3d = 335.
# Task-brief expectation (334) is recorded as task_expected_3d in the summary.
LAST_EXPECTED = {"15m": "2026-11-27 23:45", "1h": "2026-11-27 23:00",
                 "4h": "2026-11-27 20:00", "12h": "2026-11-27 12:00",
                 "1d": "2026-11-27 00:00", "3d": "2026-11-27 00:00"}

def to_ms(ts):
    return ts // 1000 if ts >= 10**14 else ts

def fmt(ts_ms):
    return datetime.fromtimestamp(ts_ms // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

def read_bars(d):
    bars, bad = [], []
    nfiles, nbytes = 0, 0
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        nfiles += 1
        nbytes += os.path.getsize(zf)
        try:
            with zipfile.ZipFile(zf) as z:
                names = z.namelist()
                if z.testzip() is not None:
                    bad.append(f"{zf}: corrupt entry")
                for name in names:
                    if not name.endswith(".csv"):
                        continue
                    for line in z.read(name).decode().splitlines():
                        if not line.strip():
                            continue
                        bars.append(to_ms(int(line.split(",")[0])))
        except Exception as e:
            bad.append(f"{zf}: {e}")
    return bars, bad, nfiles, nbytes

result = {}
for sym in COINS:
    entry = {"symbol": sym, "pair": f"{sym}USDT", "timeframes": {}}
    for iv, suffix in [("15m", "15"), ("1h", "1h"), ("4h", "4h"),
                       ("12h", "12h"), ("1d", "1d"), ("3d", "3d")]:
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        raw, bad, nfiles, nbytes = read_bars(d) if os.path.isdir(d) else ([], [], 0, 0)
        n_dup = len(raw) - len(set(raw))
        bars = sorted(set(raw))
        gaps = []
        if bars:
            step = STEP[iv]
            prev = bars[0]
            for t in bars[1:]:
                if t - prev > step:
                    gaps.append({"after": fmt(prev), "before": fmt(t),
                                 "missing_bars": (t - prev) // step - 1})
                elif t - prev < step:
                    gaps.append({"after": fmt(prev), "before": fmt(t),
                                 "note": "overlap/short step 0ms" if t == prev else f"short step {(t-prev)//1000}s"})
                prev = t
        entry["timeframes"][iv] = {
            "bars": len(bars), "expected": EXPECTED[iv],
            "diff_vs_expected": len(bars) - EXPECTED[iv],
            "first": fmt(bars[0]) if bars else None,
            "last": fmt(bars[-1]) if bars else None,
            "last_expected": LAST_EXPECTED[iv],
            "last_ok": (fmt(bars[-1]) == LAST_EXPECTED[iv]) if bars else False,
            "gaps": gaps, "duplicate_open_times": n_dup,
            "bad_zips": bad, "zip_files": nfiles, "bytes": nbytes,
        }
    result[sym] = entry
    print(sym, {k: v["bars"] for k, v in entry["timeframes"].items()},
          "gaps:", sum(len(v["gaps"]) for v in entry["timeframes"].values()),
          "dup:", sum(v["duplicate_open_times"] for v in entry["timeframes"].values()),
          "bad:", sum(len(v["bad_zips"]) for v in entry["timeframes"].values()), flush=True)

with open(os.path.join(WORK, "dlA-verify.json"), "w") as f:
    json.dump(result, f, indent=2)
print("wrote workA/dlA-verify.json")
