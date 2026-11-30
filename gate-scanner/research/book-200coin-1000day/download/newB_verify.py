#!/usr/bin/env python3
"""D-NEW-B: verify all 6 timeframes per coin (15m,1h,4h native + 12h,1d,3d resampled).
Counts bars (deduped on open_time), first/last, in-coverage gaps, duplicates.
Writes newB-summary.json (+ per-coin pre-listing start)."""
import os, json, zipfile, glob
from datetime import datetime, timezone

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
BASE = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
COINS = ["DIA","ZEN","BEAMX","REZ","FORM","PLUME","IO","AIXBT","XVG","SPK",
"GALA","APE","MAV","AMP","JASMY","ID","GTC","GMT","C98","ONE",
"AXL","TLM","LDO","SXT","PARTI","LISTA","WCT","ZBT","SAHARA","ANIME",
"CGPT","MITO","TURBO","ANKR","SLP","CVC","SUPER","XEC","CFX","IOTA",
"XTZ","ORCA","A","RUNE","GLM","WIF","SEI","JTO","KAIA","TIA"]
STEP = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000,
        "12h": 43_200_000, "1d": 86_400_000, "3d": 259_200_000}
SUFFIX = {"15m": "15", "1h": "1h", "4h": "4h", "12h": "12h", "1d": "1d", "3d": "3d"}

def to_ms(ts):
    ts = int(ts)
    return ts // 1000 if ts > 10**13 else ts

def fmt(ts_ms):
    return datetime.fromtimestamp(ts_ms // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

def read_bars(d):
    bars, bad = [], []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        try:
            with zipfile.ZipFile(zf) as z:
                for name in z.namelist():
                    if not name.endswith(".csv"): continue
                    for line in z.read(name).decode().splitlines():
                        if not line.strip(): continue
                        bars.append(to_ms(line.split(",")[0]))
        except Exception as e:
            bad.append(f"{zf}: {e}")
    dupes = len(bars) - len(set(bars))
    return sorted(set(bars)), dupes, bad

result = {}
for sym in COINS:
    entry = {"symbol": sym, "pair": f"{sym}USDT", "timeframes": {}}
    for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
        d = os.path.join(OUT, f"{sym.lower()}_klines{SUFFIX[tf]}")
        bars, dupes, bad = read_bars(d) if os.path.isdir(d) else ([], 0, [f"missing dir {d}"])
        gaps = []
        if bars:
            step = STEP[tf]
            prev = bars[0]
            for t in bars[1:]:
                if t - prev > step:
                    gaps.append({"from": fmt(prev + step), "to": fmt(t - step),
                                 "missing_bars": (t - prev) // step - 1})
                elif t - prev < step:
                    gaps.append({"after": fmt(prev), "note": f"overlap/short step {t-prev}ms"})
                prev = t
            entry["timeframes"][tf] = {"bars": len(bars), "first": fmt(bars[0]),
                                       "last": fmt(bars[-1]), "gaps": gaps,
                                       "duplicates": dupes, "bad_zips": bad}
        else:
            entry["timeframes"][tf] = {"bars": 0, "first": None, "last": None,
                                       "gaps": gaps, "duplicates": dupes, "bad_zips": bad}
    # pre-listing start = first 1h bar date
    entry["pre_listing_start"] = entry["timeframes"]["1h"]["first"]
    entry["gaps_all"] = [f"{tf}: {g}" for tf in entry["timeframes"] for g in entry["timeframes"][tf]["gaps"]]
    result[sym] = entry
    print(sym, {k: v["bars"] for k, v in entry["timeframes"].items()},
          "gaps:", len(entry["gaps_all"]), "dupes:", sum(v["duplicates"] for v in entry["timeframes"].values()), flush=True)

with open(os.path.join(BASE, "newB-summary.json"), "w") as f:
    json.dump(result, f, indent=2)
tot = {tf: sum(result[s]["timeframes"][tf]["bars"] for s in result) for tf in STEP}
print("TOTALS:", tot, "GRAND:", sum(tot.values()))
print("coins with gaps:", [s for s in result if result[s]["gaps_all"]])
print("wrote newB-summary.json")
