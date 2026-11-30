#!/usr/bin/env python3
"""Worker 2: verify downloaded klines, resample 12h from 1h, write manifest.
Memory-light: continuity checks keep open_times only (ints); the 12h resample
streams 1h rows and aggregates per 12h bucket without holding all rows.
12h bars: 12 x 1h aligned 00:00/12:00 UTC, written as monthly/daily zips
containing CSVs in the same format/naming as the other timeframes.
"""
import os, json, zipfile, csv, io
from datetime import datetime, timezone

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUTDIR = os.path.expanduser("~/workspace/gate-scanner/research/download-76")
COINS = ["JST", "DASH", "AWE", "WIN", "DUSK", "PORTAL", "SYN", "GPS", "DODO",
         "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA"]
STEP = {"15m": 15 * 60 * 1000, "1h": 60 * 60 * 1000,
        "4h": 4 * 60 * 60 * 1000, "12h": 12 * 60 * 60 * 1000}
SUFFIX = {"15m": "klines15", "1h": "klines1h", "4h": "klines4h", "12h": "klines12h"}

def norm_ms(v):
    """Binance Vision timestamps are ms up to Dec 2024, microseconds from
    Jan 2025 on (same quirk in the pre-existing SOL dataset). Normalize to ms."""
    return v // 1000 if v >= 10 ** 14 else v

def read_times(coin, tf):
    """Sorted list of open_time ints from all zips in the dir (streamed)."""
    d = os.path.join(DATA, f"{coin.lower()}_{SUFFIX[tf]}")
    times = set()
    if not os.path.isdir(d):
        return []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        try:
            with zipfile.ZipFile(os.path.join(d, fn)) as z:
                for name in z.namelist():
                    with z.open(name) as fh:
                        for line in io.TextIOWrapper(fh):
                            if line.strip():
                                times.add(norm_ms(int(line.split(",", 1)[0])))
        except Exception as e:
            print(f"WARN {coin} {tf} {fn}: {e}")
    return sorted(times)

def check_continuity(times, step_ms):
    """Missing open_times between first and last, at the given step."""
    if len(times) < 2:
        return []
    ts = set(times)
    missing = []
    expected = times[0]
    while expected <= times[-1]:
        if expected not in ts:
            missing.append(expected)
        expected += step_ms
    return missing

def fmt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

def fmt_num(x):
    s = f"{x:.8f}".rstrip("0").rstrip(".")
    return s or "0"

def resample_12h(coin):
    """Build 12h bars from 1h bars; write monthly/daily zips like other TFs.
    Streams 1h rows; aggregates per bucket on the fly."""
    d = os.path.join(DATA, f"{coin.lower()}_klines1h")
    d12 = os.path.join(DATA, f"{coin.lower()}_klines12h")
    os.makedirs(d12, exist_ok=True)
    pair = f"{coin}USDT"
    buckets = {}  # bucket_start_ms -> dict of aggregates
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        with zipfile.ZipFile(os.path.join(d, fn)) as z:
            for name in z.namelist():
                with z.open(name) as fh:
                    for row in csv.reader(io.TextIOWrapper(fh)):
                        if not row:
                            continue
                        t = norm_ms(int(row[0]))
                        row[6] = str(norm_ms(int(row[6])))
                        dt = datetime.fromtimestamp(t / 1000, tz=timezone.utc)
                        bms = int(dt.replace(hour=0 if dt.hour < 12 else 12,
                                             minute=0, second=0, microsecond=0
                                             ).timestamp() * 1000)
                        b = buckets.get(bms)
                        if b is None:
                            b = buckets[bms] = {"n": 0, "open": row[1], "high": float(row[2]),
                                                "low": float(row[3]), "close": row[4],
                                                "vol": 0.0, "close_time": row[6], "qvol": 0.0,
                                                "trades": 0, "tbb": 0.0, "tbq": 0.0,
                                                "last_t": None, "ok": True}
                        if b["last_t"] is not None and t - b["last_t"] != 3600000:
                            b["ok"] = False
                        b["n"] += 1
                        b["high"] = max(b["high"], float(row[2]))
                        b["low"] = min(b["low"], float(row[3]))
                        b["close"] = row[4]
                        b["vol"] += float(row[5])
                        b["close_time"] = row[6]
                        b["qvol"] += float(row[7])
                        b["trades"] += int(row[8])
                        b["tbb"] += float(row[9])
                        b["tbq"] += float(row[10])
                        b["last_t"] = t
    out12 = {}
    skipped = 0
    for bms in sorted(buckets):
        b = buckets[bms]
        if b["n"] != 12 or not b["ok"]:
            skipped += 1
            continue
        out12[bms] = [str(bms), b["open"], fmt_num(b["high"]), fmt_num(b["low"]),
                      b["close"], fmt_num(b["vol"]), b["close_time"], fmt_num(b["qvol"]),
                      str(b["trades"]), fmt_num(b["tbb"]), fmt_num(b["tbq"]), "0"]
    by_file = {}
    for bms, row in out12.items():
        dt = datetime.fromtimestamp(bms / 1000, tz=timezone.utc)
        key = dt.strftime("%Y-%m-%d") if (dt.year == 2026 and dt.month == 11) else dt.strftime("%Y-%m")
        by_file.setdefault(key, []).append(row)
    for key, rows in sorted(by_file.items()):
        rows.sort(key=lambda r: int(r[0]))
        csv_name = f"{pair}-12h-{key}.csv"
        zip_name = f"{pair}-12h-{key}.zip"
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerows(rows)
        with zipfile.ZipFile(os.path.join(d12, zip_name), "w",
                             compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr(csv_name, buf.getvalue())
    return len(out12), skipped

def main():
    with open(os.path.join(OUTDIR, "dl2_download_log.json")) as f:
        log = json.load(f)
    missing_404 = log.get("404s", [])
    manifest = []
    for coin in COINS:
        entry = {"symbol": coin, "pair": f"{coin}USDT", "start": None, "end": None,
                 "bars_15m": 0, "bars_1h": 0, "bars_4h": 0, "bars_12h": 0,
                 "gaps": [], "notes": ""}
        notes = []
        first_all, last_all = None, None
        for tf in ("15m", "1h", "4h"):
            times = read_times(coin, tf)
            entry[f"bars_{tf}"] = len(times)
            if times:
                first_all = times[0] if first_all is None else min(first_all, times[0])
                last_all = times[-1] if last_all is None else max(last_all, times[-1])
                miss = check_continuity(times, STEP[tf])
                if miss:
                    entry["gaps"].append(
                        {"timeframe": tf, "missing_bars": len(miss),
                         "first_missing": fmt(miss[0]), "last_missing": fmt(miss[-1]),
                         "missing_open_times": [fmt(x) for x in miss[:20]]})
            else:
                entry["gaps"].append({"timeframe": tf, "missing_bars": "ALL",
                                      "first_missing": None, "last_missing": None,
                                      "missing_open_times": []})
        if entry["bars_1h"]:
            n12, skipped = resample_12h(coin)
            entry["bars_12h"] = n12
            if skipped:
                notes.append(f"12h resample: {skipped} incomplete 12-bar group(s) skipped.")
            t12 = read_times(coin, "12h")
            miss12 = check_continuity(t12, STEP["12h"])
            if miss12:
                entry["gaps"].append({"timeframe": "12h", "missing_bars": len(miss12),
                                      "first_missing": fmt(miss12[0]),
                                      "last_missing": fmt(miss12[-1]),
                                      "missing_open_times": [fmt(x) for x in miss12[:20]]})
        else:
            notes.append("No 1h data, so no 12h resample possible.")
        if first_all is not None:
            entry["start"] = fmt(first_all)[:10]
            entry["end"] = fmt(last_all)[:10]
            entry["first_bar_utc"] = fmt(first_all)
            entry["last_bar_utc"] = fmt(last_all)
        else:
            notes.append("FAILED ENTIRELY: no data for any timeframe.")
        coin404 = [u for u in missing_404 if f"/{coin}USDT/" in u]
        pre_list, in_cov = [], []
        for u in coin404:
            tail = u.rsplit("-", 1)[-1].replace(".zip", "")  # YYYY-MM or YYYY-MM-DD
            if entry["start"] and tail < entry["start"]:
                pre_list.append(tail)
            else:
                in_cov.append(tail)
        if pre_list:
            notes.append(f"Pre-listing 404s (expected, {len(pre_list)}): "
                         f"{pre_list[0]}..{pre_list[-1]}.")
        if in_cov:
            entry["gaps"].append({"timeframe": "ALL",
                                  "missing_bars": f"{len(in_cov)} file(s) 404 in coverage",
                                  "first_missing": in_cov[0], "last_missing": in_cov[-1],
                                  "missing_open_times": in_cov})
            notes.append(f"WARNING: {len(in_cov)} file(s) 404 inside coverage: {in_cov}.")
        entry["notes"] = " ".join(notes) if notes else "Full coverage, no gaps."
        manifest.append(entry)
        print(coin, entry["start"], "->", entry["end"], "15m", entry["bars_15m"],
              "1h", entry["bars_1h"], "4h", entry["bars_4h"], "12h", entry["bars_12h"],
              "gaps:", len(entry["gaps"]), flush=True)
    with open(os.path.join(OUTDIR, "dl2-manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    total = sum(e["bars_15m"] + e["bars_1h"] + e["bars_4h"] + e["bars_12h"] for e in manifest)
    print("TOTAL BARS:", total)

if __name__ == "__main__":
    main()
