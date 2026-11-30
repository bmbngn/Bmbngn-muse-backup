#!/usr/bin/env python3
"""Worker 3: resample 12h bars from downloaded 1h bars, then verify all four
timeframes per coin and write dl3-manifest.json.
12h buckets aligned 00:00/12:00 UTC; OHLCV aggregated from 1h bars in the
standard 12-column Binance kline CSV format, stored as monthly zips
{SYM}USDT-12h-YYYY-MM.zip in {coinlower}_klines12h/ (same layout as 15m/1h/4h).
"""
import os, json, zipfile, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV",
         "ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO",
         "KMNO","RSR","AERO","ICP","ALGO"]
TF_DIR = {"15m": "15", "1h": "1h", "4h": "4h", "12h": "12h"}
STEP_MS = {"15m": 15*60*1000, "1h": 3600*1000, "4h": 4*3600*1000, "12h": 12*3600*1000}
H12 = 12*3600*1000

def norm_ms(v):
    """Binance Vision switched open_time/close_time to microseconds in Jan 2025
    files (the existing SOL/LINK/BTC dirs have the same quirk). Normalize to ms."""
    v = int(v)
    return v // 1000 if v > 10**13 else v

def read_zip_csvs(subdir):
    """Yield (open_ms, row_fields) for every row in every zip in subdir, sorted.
    Timestamps normalized to ms; close_time (field 6) normalized too."""
    d = os.path.join(OUT, subdir)
    rows = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        with zipfile.ZipFile(os.path.join(d, fn)) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                text = z.read(name).decode()
                for line in text.splitlines():
                    if not line.strip():
                        continue
                    f = line.split(",")
                    f[0] = str(norm_ms(f[0]))
                    f[6] = str(norm_ms(f[6]))
                    rows.append((int(f[0]), f))
    rows.sort(key=lambda r: r[0])
    return rows

def fmt_row(f):
    return ",".join(str(x) for x in f)

# ---------- 1. resample 12h from 1h ----------
resample_notes = {}
for sym in COINS:
    rows = read_zip_csvs(f"{sym.lower()}_klines1h")
    buckets = {}
    for ot, f in rows:
        b = (ot // H12) * H12
        buckets.setdefault(b, []).append(f)
    # aggregate per bucket (standard 12-col Binance kline format, ms timestamps)
    agg2 = {}
    for b, fs in buckets.items():
        fs.sort(key=lambda f: int(f[0]))
        o = fs[0][1]
        h = max(float(x[2]) for x in fs)
        l = min(float(x[3]) for x in fs)
        c = fs[-1][4]
        vol = sum(float(x[5]) for x in fs)
        ct = fs[-1][6]
        qv = sum(float(x[7]) for x in fs)
        ntr = sum(int(float(x[8])) for x in fs)
        tbb = sum(float(x[9]) for x in fs)
        tbq = sum(float(x[10]) for x in fs)
        agg2[b] = [str(b), o, f"{h:.8f}", f"{l:.8f}", c, f"{vol:.8f}", str(ct),
                   f"{qv:.8f}", str(ntr), f"{tbb:.8f}", f"{tbq:.8f}", "0"]
    # write monthly zips
    d12 = os.path.join(OUT, f"{sym.lower()}_klines12h")
    os.makedirs(d12, exist_ok=True)
    by_month = defaultdict(list)
    for b in sorted(agg2):
        ym = datetime.fromtimestamp(b/1000, tz=timezone.utc).strftime("%Y-%m")
        by_month[ym].append(agg2[b])
    for ym, brows in sorted(by_month.items()):
        fn = f"{sym}USDT-12h-{ym}.zip"
        csv_name = f"{sym}USDT-12h-{ym}.csv"
        csv_text = "\n".join(fmt_row(r) for r in brows) + "\n"
        with zipfile.ZipFile(os.path.join(d12, fn), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(csv_name, csv_text)
    # partial-bucket note
    first_b = min(buckets)
    n_first = len(buckets[first_b])
    last_b = max(buckets)
    n_last = len(buckets[last_b])
    notes = []
    if n_first < 12:
        notes.append(f"first 12h bucket {datetime.fromtimestamp(first_b/1000, tz=timezone.utc):%Y-%m-%d %H:%M} UTC has {n_first}/12 hourly bars (listing mid-bucket)")
    if n_last < 12:
        notes.append(f"last 12h bucket {datetime.fromtimestamp(last_b/1000, tz=timezone.utc):%Y-%m-%d %H:%M} UTC has {n_last}/12 hourly bars (window end)")
    resample_notes[sym] = "; ".join(notes) if notes else ""
    print(sym, "1h bars:", len(rows), "-> 12h bars:", len(agg2), flush=True)

# ---------- 2. verify all timeframes ----------
def verify(sym, tf):
    rows = read_zip_csvs(f"{sym.lower()}_klines{TF_DIR[tf]}")
    step = STEP_MS[tf]
    opens = [r[0] for r in rows]
    dupes = len(opens) - len(set(opens))
    missing = []
    if opens:
        for a, b in zip(opens, opens[1:]):
            gap = b - a
            if gap > step:
                missing.append({
                    "after": datetime.fromtimestamp(a/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "before": datetime.fromtimestamp(b/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "missing_bars": int(gap // step) - 1})
            elif gap < step:
                missing.append({"after": datetime.fromtimestamp(a/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                "note": f"overlap/short step {gap}ms"})
    first = datetime.fromtimestamp(opens[0]/1000, tz=timezone.utc).strftime("%Y-%m-%d") if opens else None
    last = datetime.fromtimestamp(opens[-1]/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if opens else None
    return {"count": len(rows), "first": first, "last": last, "dupes": dupes, "missing": missing}

manifest = []
for sym in COINS:
    v = {tf: verify(sym, tf) for tf in ["15m", "1h", "4h", "12h"]}
    gaps = []
    for tf in ["15m", "1h", "4h", "12h"]:
        for m in v[tf]["missing"]:
            gaps.append(f"{tf}: {m}")
        if v[tf]["dupes"]:
            gaps.append(f"{tf}: {v[tf]['dupes']} duplicate open_time values")
    notes = []
    if resample_notes[sym]:
        notes.append("12h resampled from 1h: " + resample_notes[sym])
    else:
        notes.append("12h resampled from 1h (00:00/12:00 UTC buckets, all complete).")
    # expected full-window counts
    exp = {"15m": 78336, "1h": 19584, "4h": 4896, "12h": 1632}
    for tf in ["15m", "1h", "4h", "12h"]:
        if v[tf]["count"] != exp[tf]:
            notes.append(f"{tf} {v[tf]['count']} bars vs {exp[tf]} full-window (first bar {v[tf]['first']} — later listing start, not missing data)" if v[tf]["first"] != "2024-09-01" else f"{tf} {v[tf]['count']} bars vs {exp[tf]} expected")
    entry = {
        "symbol": sym,
        "pair": f"{sym}USDT",
        "start": v["1h"]["first"],
        "end": v["1h"]["last"][:10] if v["1h"]["last"] else None,
        "bars_15m": v["15m"]["count"],
        "bars_1h": v["1h"]["count"],
        "bars_4h": v["4h"]["count"],
        "bars_12h": v["12h"]["count"],
        "first_15m": v["15m"]["first"],
        "last_15m": v["15m"]["last"],
        "first_1h": v["1h"]["first"],
        "last_1h": v["1h"]["last"],
        "first_4h": v["4h"]["first"],
        "last_4h": v["4h"]["last"],
        "first_12h": v["12h"]["first"],
        "last_12h": v["12h"]["last"],
        "gaps": gaps,
        "notes": " ".join(notes),
    }
    manifest.append(entry)
    print(sym, v["15m"]["count"], v["1h"]["count"], v["4h"]["count"], v["12h"]["count"],
          "first", v["1h"]["first"], "last", v["1h"]["last"], "gaps:", len(gaps), flush=True)

with open(os.path.expanduser("~/workspace/gate-scanner/research/download-76/dl3-manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
total = sum(e["bars_15m"]+e["bars_1h"]+e["bars_4h"]+e["bars_12h"] for e in manifest)
print("TOTAL BARS (15m+1h+4h+12h):", total)
print("coins with gaps:", [e["symbol"] for e in manifest if e["gaps"]])
