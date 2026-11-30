#!/usr/bin/env python3
"""D-NEW-A: resample 12h/1d/3d from 1h, then verify all 6 timeframes.
12h buckets: 12x1h aligned 00:00/12:00 UTC. 1d: 24x1h aligned 00:00 UTC.
3d: 72x1h aligned to 3-day boundaries from epoch (Binance 3d convention).
Layout: monthly zips + daily zips for Nov 2026, ms timestamps, same 12-col
Binance kline CSV format. First bucket partial for mid-bucket listings
(noted, not dropped); last bucket partial at window end (noted).
Verify: per coin per TF, open_time continuity, bar counts, first/last,
dupes, corrupt zips. Writes newA-summary.json.
"""
import os, json, zipfile, io
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
WORK = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
UNI = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/universe/universe-100new.json")
COINS = [c["symbol"] for c in json.load(open(UNI))[:50]]
PAIR = {c["symbol"]: c["pair"] for c in json.load(open(UNI))[:50]}

TF_DIR = {"15m": "15", "1h": "1h", "4h": "4h", "12h": "12h", "1d": "1d", "3d": "3d"}
STEP_MS = {"15m": 15*60*1000, "1h": 3600*1000, "4h": 4*3600*1000,
           "12h": 12*3600*1000, "1d": 24*3600*1000, "3d": 72*3600*1000}
RESAMPLE = {"12h": 12*3600*1000, "1d": 24*3600*1000, "3d": 72*3600*1000}

def norm_ms(v):
    v = int(v)
    return v // 1000 if v > 10**13 else v

def read_zip_csvs(subdir):
    """Return (rows, corrupt_files). rows = sorted list of (open_ms, fields)."""
    d = os.path.join(OUT, subdir)
    rows, corrupt = [], []
    if not os.path.isdir(d):
        return rows, corrupt
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        try:
            with zipfile.ZipFile(os.path.join(d, fn)) as z:
                bad = z.testzip()
                if bad is not None:
                    corrupt.append(fn + f" (bad member {bad})")
                    continue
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
        except Exception as e:
            corrupt.append(fn + f" ({type(e).__name__}: {e})")
    rows.sort(key=lambda r: r[0])
    return rows, corrupt

def agg_bucket(fs, step):
    fs.sort(key=lambda f: int(f[0]))
    b = (int(fs[0][0]) // step) * step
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
    return [str(b), o, f"{h:.8f}", f"{l:.8f}", c, f"{vol:.8f}", str(ct),
            f"{qv:.8f}", str(ntr), f"{tbb:.8f}", f"{tbq:.8f}", "0"]

def fmt_dt(ms):
    return datetime.fromtimestamp(ms/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

# ---------- 1. resample 12h/1d/3d from 1h ----------
resample_notes = {}
for sym in COINS:
    rows, corrupt = read_zip_csvs(f"{sym.lower()}_klines1h")
    if corrupt:
        print(f"WARNING {sym} 1h corrupt files: {corrupt}", flush=True)
    for tf, step in list(RESAMPLE.items()):
        buckets = defaultdict(list)
        for ot, f in rows:
            buckets[(ot // step) * step].append(f)
        agg = {}
        for b, fs in buckets.items():
            agg[b] = agg_bucket(fs, step)
        d_out = os.path.join(OUT, f"{sym.lower()}_klines{TF_DIR[tf]}")
        os.makedirs(d_out, exist_ok=True)
        files = defaultdict(list)
        for b in sorted(agg):
            dt = datetime.fromtimestamp(b/1000, tz=timezone.utc)
            if dt.year == 2026 and dt.month == 11:
                key = f"{sym}USDT-{tf}-{dt.strftime('%Y-%m-%d')}"
            else:
                key = f"{sym}USDT-{tf}-{dt.strftime('%Y-%m')}"
            files[key].append(agg[b])
        for key, blist in files.items():
            zpath = os.path.join(d_out, key + ".zip")
            buf = io.StringIO()
            for bar in blist:
                buf.write(",".join(str(x) for x in bar) + "\n")
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr(key + ".csv", buf.getvalue())
        notes = []
        if buckets:
            fb, lb = min(buckets), max(buckets)
            if len(buckets[fb]) < step // 3600000:
                notes.append(f"first {tf} bucket {fmt_dt(fb)} UTC has {len(buckets[fb])}/{step//3600000} hourly bars (listing mid-bucket)")
            if len(buckets[lb]) < step // 3600000:
                notes.append(f"last {tf} bucket {fmt_dt(lb)} UTC has {len(buckets[lb])}/{step//3600000} hourly bars (window end)")
        resample_notes.setdefault(sym, {})[tf] = {"bars": len(agg), "notes": "; ".join(notes)}
    print(sym, "1h:", len(rows), "->", {tf: resample_notes[sym][tf]["bars"] for tf in ["12h", "1d", "3d"]}, flush=True)

# ---------- 2. verify all timeframes ----------
def verify(sym, tf):
    rows, corrupt = read_zip_csvs(f"{sym.lower()}_klines{TF_DIR[tf]}")
    step = STEP_MS[tf]
    opens = [r[0] for r in rows]
    dupes = len(opens) - len(set(opens))
    missing = []
    if opens:
        for a, b in zip(opens, opens[1:]):
            gap = b - a
            if gap > step:
                missing.append({"after": fmt_dt(a), "before": fmt_dt(b),
                                "missing_bars": int(gap // step) - 1})
            elif gap < step:
                missing.append({"after": fmt_dt(a), "note": f"overlap/short step {gap}ms"})
    first = datetime.fromtimestamp(opens[0]/1000, tz=timezone.utc).strftime("%Y-%m-%d") if opens else None
    last = fmt_dt(opens[-1]) if opens else None
    return {"count": len(rows), "first": first, "last": last, "dupes": dupes,
            "missing": missing, "corrupt": corrupt}

manifest = []
for sym in COINS:
    v = {tf: verify(sym, tf) for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]}
    gaps = []
    for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
        for m in v[tf]["missing"]:
            gaps.append(f"{tf}: {m}")
        if v[tf]["dupes"]:
            gaps.append(f"{tf}: {v[tf]['dupes']} duplicate open_time values")
        for c in v[tf]["corrupt"]:
            gaps.append(f"{tf}: CORRUPT {c}")
    notes = []
    for tf in ["12h", "1d", "3d"]:
        n = resample_notes[sym][tf]["notes"]
        notes.append(f"{tf} resampled from 1h: {n}" if n else f"{tf} resampled from 1h (all buckets complete).")
    entry = {
        "symbol": sym,
        "pair": PAIR[sym],
        "pre_listing_start": v["1h"]["first"],
        "bars": {tf: v[tf]["count"] for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]},
        "first": {tf: v[tf]["first"] for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]},
        "last": {tf: v[tf]["last"] for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]},
        "gaps": gaps,
        "notes": " ".join(notes),
    }
    manifest.append(entry)
    print(sym, {tf: v[tf]["count"] for tf in v}, "first", v["1h"]["first"],
          "last", v["1h"]["last"], "gaps:", len(gaps), flush=True)

with open(os.path.join(WORK, "newA-summary.json"), "w") as f:
    json.dump(manifest, f, indent=2)
total = sum(sum(e["bars"].values()) for e in manifest)
print("TOTAL BARS (all 6 TFs):", total)
print("coins with gaps:", [e["symbol"] for e in manifest if e["gaps"]])
