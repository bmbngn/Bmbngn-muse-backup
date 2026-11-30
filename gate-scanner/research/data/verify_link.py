#!/usr/bin/env python3
"""Verify LINK klines: unzip-test, parse CSVs, dedupe/sort, count, gaps, manifest."""
import os, json, zipfile, urllib.request, urllib.error, csv, io
from datetime import datetime, timezone, timedelta

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
BASE = "https://data.binance.vision/data/spot"
INTERVALS = {"15m": ("link_klines15", 15*60), "1h": ("link_klines1h", 3600), "4h": ("link_klines4h", 4*3600)}
WIB = timezone(timedelta(hours=7))

def fmt(ts_ms):
    dt = datetime.fromtimestamp(ts_ms/1000, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC"), dt.astimezone(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")

def redownload(iv, fn, kind, key):
    url = f"{BASE}/{kind}/klines/LINKUSDT/{iv}/{fn}"
    sub = INTERVALS[iv][0]
    path = os.path.join(OUT, sub, fn)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
        return True
    except Exception as e:
        print(f"  re-download failed {fn}: {e}")
        return False

manifest = {"symbol": "LINKUSDT", "source": "data.binance.vision",
            "window": "2024-09 through 2026-11-25 (daily zips; Nov 26-27 not yet published)",
            "intervals": {}}

for iv, (sub, step_s) in INTERVALS.items():
    d = os.path.join(OUT, sub)
    files = sorted(f for f in os.listdir(d) if f.endswith(".zip"))
    corrupt, redownloaded = [], []
    good_files = []
    for fn in files:
        path = os.path.join(d, fn)
        try:
            with zipfile.ZipFile(path) as z:
                bad = z.testzip()
            if bad is not None:
                raise zipfile.BadZipFile(f"bad member {bad}")
            good_files.append(fn)
        except Exception as e:
            print(f"{iv} CORRUPT {fn}: {e} — re-downloading once")
            kind = "monthly" if len(fn.split("-")[-1]) == 8 else "daily"  # YYYY-MM.zip vs YYYY-MM-DD.zip
            # monthly filename: LINKUSDT-15m-2024-09.zip -> last part 2024-09.zip (len 8 incl .zip?); use date part count
            datepart = fn[len(f"LINKUSDT-{iv}-"):-4]
            kind = "monthly" if len(datepart) == 7 else "daily"
            if redownload(iv, fn, kind, datepart):
                try:
                    with zipfile.ZipFile(path) as z:
                        assert z.testzip() is None
                    good_files.append(fn)
                    redownloaded.append(fn)
                except Exception as e2:
                    corrupt.append(fn)
                    print(f"{iv} STILL CORRUPT {fn}: {e2}")
            else:
                corrupt.append(fn)
    print(f"{iv}: {len(files)} files, {len(good_files)} good, corrupt={corrupt}, redownloaded={redownloaded}")

    # parse CSVs
    times = set()
    micro_files = []
    for fn in good_files:
        path = os.path.join(d, fn)
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = z.read(name).decode("utf-8", errors="replace")
                for row in csv.reader(io.StringIO(raw)):
                    if not row or not row[0].lstrip("-").isdigit():
                        continue
                    ot = int(row[0])
                    if ot >= 10**14:
                        micro_files.append(fn)
                        ot = ot // 1000
                    times.add(ot)
    times = sorted(times)
    first, last = times[0], times[-1]
    expected = int((last - first) // (step_s * 1000)) + 1
    actual = len(times)
    gaps = []
    prev = None
    for t in times:
        if prev is not None and t - prev != step_s * 1000:
            n_missing = (t - prev) // (step_s * 1000) - 1
            gaps.append({"after": fmt(prev)[0], "before": fmt(t)[0],
                         "missing_bars": n_missing,
                         "gap_start": fmt(prev + step_s*1000)[0],
                         "gap_end": fmt(t - step_s*1000)[0]})
        prev = t
    f_utc, f_wib = fmt(first)
    l_utc, l_wib = fmt(last)
    print(f"{iv}: bars={actual} expected={expected} first={f_utc} last={l_utc} gaps={len(gaps)} micro_files={sorted(set(micro_files))}")
    for g in gaps[:20]:
        print("  GAP", g)
    manifest["intervals"][iv] = {
        "directory": sub,
        "files_downloaded": len(good_files),
        "files": good_files,
        "first_open_time_utc": f_utc,
        "first_open_time_wib": f_wib,
        "last_open_time_utc": l_utc,
        "last_open_time_wib": l_wib,
        "bar_count": actual,
        "expected_count": expected,
        "match_expected": actual == expected,
        "gaps": gaps,
        "corrupt_files": corrupt,
        "redownloaded_files": redownloaded,
        "microsecond_open_time_files": sorted(set(micro_files)),
    }

# 404s from download log
with open(os.path.join(OUT, "link_download_log.json")) as f:
    log = json.load(f)
manifest["404s"] = log["404s"]
manifest["download_failures"] = log["failed"]
manifest["last_daily_day_downloaded"] = "2026-11-25"

with open(os.path.join(OUT, "link_manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("manifest written")
