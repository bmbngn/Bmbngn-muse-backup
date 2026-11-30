#!/usr/bin/env python3
"""DL1 verify: read all downloaded zips per coin/TF, count bars, check
open_time continuity, find gaps. Writes dl1-verify.json."""
import os, json, zipfile, glob
from datetime import datetime, timezone

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP",
         "JUP","MORPHO","ENA","KITE","SKY","NIGHT",
         "PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL"]
STEP = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "12h": 43_200_000}  # ms
END = datetime(2026, 11, 25, 23, 0, tzinfo=timezone.utc)

def to_ms(ts):
    # Binance Vision switched open_time/close_time precision from ms (13 digits)
    # to microseconds (16 digits) in files from ~mid-2025 onward. Normalize to ms.
    return ts // 1000 if ts > 10**14 else ts

def read_bars(d):
    bars = []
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
                        bars.append(to_ms(int(parts[0])))
        except Exception as e:
            print("BAD ZIP", zf, e, flush=True)
    bars = sorted(set(bars))
    return bars

def fmt(ts_ms):
    return datetime.fromtimestamp(ts_ms // 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

result = {}
for sym in COINS:
    entry = {"symbol": sym, "pair": f"{sym}USDT", "timeframes": {}}
    for iv, suffix in [("15m", "15"), ("1h", "1h"), ("4h", "4h"), ("12h", "12h")]:
        d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
        bars = read_bars(d) if os.path.isdir(d) else []
        gaps = []
        if bars:
            step = STEP[iv]
            first, last = bars[0], bars[-1]
            # continuity within [first, last]
            prev = first
            for t in bars[1:]:
                if t - prev > step:
                    missing = (t - prev) // step - 1
                    gaps.append({"from": fmt(prev + step), "to": fmt(t - step),
                                 "missing_bars": missing})
                prev = t
            # trailing: last bar should be the last complete bar of 25 Nov 2026
            # (15m: 23:45, 1h: 23:00, 4h: 20:00, 12h: 12:00)
            entry["timeframes"][iv] = {
                "bars": len(bars),
                "first": fmt(first),
                "last": fmt(last),
                "gaps": gaps,
            }
        else:
            entry["timeframes"][iv] = {"bars": 0, "first": None, "last": None, "gaps": []}
    result[sym] = entry
    print(sym, {k: v["bars"] for k, v in entry["timeframes"].items()}, flush=True)

with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl1-verify.json"), "w") as f:
    json.dump(result, f, indent=2)
print("wrote dl1-verify.json")
