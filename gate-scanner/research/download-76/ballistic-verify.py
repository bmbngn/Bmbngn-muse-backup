#!/usr/bin/env python3
"""Ballistic verify: per coin per timeframe (15m + 1h where present): bar
counts, first/last bar, open_time continuity (exact step, no duplicates).
Gaps are reported as ranges with missing-bar counts. For the GeckoTerminal
15m series (LIBRA/YZY/CAR) gaps mean NO TRADES in that window, not missing
data; for CoinGecko 1h series gaps mean no sampled point. Writes
ballistic-verify.json next to this script and prints a summary."""
import os, json, zipfile, glob
from datetime import datetime, timezone

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["MOVE", "XPL", "TST", "MELANIA", "KAS", "RIVER", "PIPPIN", "IP",
         "LIBRA", "YZY", "CAR"]
STEP = {"15": 900_000, "1h": 3_600_000}  # ms

def to_ms(ts):
    return ts // 1000 if ts > 10**14 else ts

def read_bars(d):
    bars = []
    bad = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        try:
            with zipfile.ZipFile(zf) as z:
                for name in z.namelist():
                    if not name.endswith(".csv"):
                        continue
                    for line in z.read(name).decode().splitlines():
                        if not line.strip():
                            continue
                        parts = line.split(",")
                        try:
                            bars.append(to_ms(int(parts[0])))
                        except ValueError:
                            bad.append((zf, line[:40]))
        except Exception as e:
            print("BAD ZIP", zf, e, flush=True)
    return sorted(set(bars)), bad

def fmt(ts_ms):
    return datetime.fromtimestamp(ts_ms // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

result = {}
for sym in COINS:
    entry = {"symbol": sym, "timeframes": {}}
    for suffix in ["15", "1h"]:
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        if not os.path.isdir(d):
            continue
        bars, bad = read_bars(d)
        gaps = []
        if bars:
            step = STEP[suffix]
            first, last = bars[0], bars[-1]
            prev = first
            for t in bars[1:]:
                if t - prev > step:
                    missing = (t - prev) // step - 1
                    gaps.append({"from": fmt(prev + step), "to": fmt(t - step),
                                 "missing_bars": missing})
                elif t - prev < step:
                    gaps.append({"overlap/duplicate-step": fmt(prev), "to": fmt(t)})
                prev = t
            entry["timeframes"][suffix] = {
                "bars": len(bars), "first": fmt(first), "last": fmt(last),
                "files": len(glob.glob(os.path.join(d, "*.zip"))),
                "gaps": gaps, "gap_bars_total": sum(g.get("missing_bars", 0) for g in gaps),
                "bad_lines": bad[:5],
            }
        else:
            entry["timeframes"][suffix] = {"bars": 0, "first": None, "last": None,
                                           "files": 0, "gaps": [], "gap_bars_total": 0,
                                           "bad_lines": bad[:5]}
        print(sym, suffix, entry["timeframes"][suffix]["bars"],
              entry["timeframes"][suffix]["first"], "->",
              entry["timeframes"][suffix]["last"],
              "gaps:", len(gaps), "missing bars:", entry["timeframes"][suffix]["gap_bars_total"],
              flush=True)
    result[sym] = entry

with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/ballistic-verify.json"), "w") as f:
    json.dump(result, f, indent=2)
print("wrote ballistic-verify.json")
