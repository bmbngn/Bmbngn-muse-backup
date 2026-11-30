#!/usr/bin/env python3
"""D-BACKFILL verify: read all zips per coin/TF (15m, 1h, 4h, 12h, 1d, 3d),
count bars, check open_time continuity over the full window, flag corrupt
zips and any in-coverage gaps. Writes backfill-verify.json.
Adapted from research/download-76/dl1-verify.py."""
import os, json, zipfile, glob
from datetime import datetime, timezone

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
with open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")) as f:
    COINS = json.load(f)
STEP = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000,
        "12h": 43_200_000, "1d": 86_400_000, "3d": 259_200_000}  # ms
SUFFIX = {"15m": "15", "1h": "1h", "4h": "4h", "12h": "12h", "1d": "1d", "3d": "3d"}

def to_ms(ts):
    return ts // 1000 if ts > 10**14 else ts

def read_bars(d, bad):
    bars = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        try:
            with zipfile.ZipFile(zf) as z:
                if z.testzip() is not None:
                    bad.append((zf, "testzip failed"))
                    continue
                for name in z.namelist():
                    if not name.endswith(".csv"):
                        continue
                    for line in z.read(name).decode().splitlines():
                        if not line.strip():
                            continue
                        bars.append(to_ms(int(line.split(",")[0])))
        except Exception as e:
            bad.append((zf, f"{type(e).__name__}:{e}"))
    bars = sorted(set(bars))
    return bars

def fmt(ts_ms):
    return datetime.fromtimestamp(ts_ms // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

result = {}
totals = {iv: 0 for iv in STEP}
for sym in COINS:
    entry = {"symbol": sym, "pair": f"{sym}USDT", "timeframes": {}, "bad_zips": []}
    for iv in STEP:
        d = os.path.join(OUT, f"{sym.lower()}_klines{SUFFIX[iv]}")
        bad = []
        bars = read_bars(d, bad) if os.path.isdir(d) else []
        entry["bad_zips"].extend(bad)
        gaps = []
        dup_note = None
        if bars:
            step = STEP[iv]
            first, last = bars[0], bars[-1]
            expected = (last - first) // step + 1
            prev = first
            for t in bars[1:]:
                if t - prev > step:
                    gaps.append({"from": fmt(prev + step), "to": fmt(t - step),
                                 "missing_bars": (t - prev) // step - 1})
                elif t - prev < step:
                    dup_note = f"overlap/short step at {fmt(t)}"
                prev = t
            entry["timeframes"][iv] = {
                "bars": len(bars), "first": fmt(first), "last": fmt(last),
                "expected_from_first": expected, "gaps": gaps,
                "dup_note": dup_note,
            }
            totals[iv] += len(bars)
        else:
            entry["timeframes"][iv] = {"bars": 0, "first": None, "last": None,
                                       "expected_from_first": 0, "gaps": [], "dup_note": None}
    result[sym] = entry
    print(sym, {k: v["bars"] for k, v in entry["timeframes"].items()},
          "gaps:", sum(len(v["gaps"]) for v in entry["timeframes"].values()),
          "bad:", len(entry["bad_zips"]), flush=True)

out = {"totals": totals, "coins": result}
with open(os.path.join(DLDIR, "backfill-verify.json"), "w") as f:
    json.dump(out, f, indent=2)
print("TOTALS", totals)
print("wrote backfill-verify.json")
