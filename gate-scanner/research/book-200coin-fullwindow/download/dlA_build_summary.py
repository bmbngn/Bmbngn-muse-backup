#!/usr/bin/env python3
"""Build dlA-summary.json + dlA-summary.md from dlA-verify.json,
dlA-resample-log.json and dlA-download-log.json (all in workA)."""
import json, os

ROOT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow")
WORK = os.path.join(ROOT, "download", "workA")
OUTDIR = os.path.join(ROOT, "download")

verify = json.load(open(os.path.join(WORK, "dlA-verify.json")))
resample = json.load(open(os.path.join(WORK, "dlA-resample-log.json")))
dl_log = json.load(open(os.path.join(WORK, "dlA-download-log.json")))

EXPECTED = {"15m": 96192, "1h": 24048, "4h": 6012, "12h": 2004, "1d": 1002, "3d": 335}
TASK_EXPECTED_3D = 334  # brief said 334; corrected to 335, see notes

coins = []
for sym, e in verify.items():
    tf = {}
    for iv, t in e["timeframes"].items():
        tf[iv] = {"bars": t["bars"], "expected": t["expected"],
                  "first": t["first"], "last": t["last"],
                  "gaps": t["gaps"], "duplicate_open_times": t["duplicate_open_times"],
                  "bad_zips": t["bad_zips"], "zip_files": t["zip_files"],
                  "bytes": t["bytes"]}
    coins.append({"symbol": sym, "pair": e["pair"], "timeframes": tf,
                  "total_bars": sum(t["bars"] for t in e["timeframes"].values()),
                  "total_bytes": sum(t["bytes"] for t in e["timeframes"].values()),
                  "total_zip_files": sum(t["zip_files"] for t in e["timeframes"].values()),
                  "resample_dup_1h_rows_dropped": resample[sym]["dup_1h_rows_dropped"],
                  "resample_3d_first_bucket_1h_bars": resample[sym]["timeframes"]["3d"]["first_bucket_1h_bars"],
                  "resample_3d_last_bucket_1h_bars": resample[sym]["timeframes"]["3d"]["last_bucket_1h_bars"]})

totals = {}
for iv in EXPECTED:
    totals[iv] = {"bars": sum(c["timeframes"][iv]["bars"] for c in coins),
                  "expected_per_coin": EXPECTED[iv],
                  "expected_total": EXPECTED[iv] * len(coins),
                  "zip_files": sum(c["timeframes"][iv]["zip_files"] for c in coins),
                  "bytes": sum(c["timeframes"][iv]["bytes"] for c in coins)}

summary = {
    "shard": "A",
    "selection_file": "selection/fullwindow-76.json",
    "shard_definition": "entries 0-37 of field 'selected' (file wins over the task text)",
    "coins": [c["symbol"] for c in coins],
    "n_coins": len(coins),
    "window": {"start": "2024-03-01 00:00 UTC", "end": "2026-11-27 23:00 UTC (last 1h bar); last bars per TF: 15m 23:45, 1h 23:00, 4h 20:00, 12h 12:00, 1d 00:00, 3d bucket 2026-11-27 00:00",
               "days": 1002},
    "source": "Binance Vision public spot klines (data.binance.vision), free, no keys. Monthly zips Mar 2024-Oct 2026 + daily zips 1-27 Nov 2026. Native TFs 15m/1h/4h; 12h/1d/3d resampled from 1h (see resample note).",
    "storage": "research/book-200coin-fullwindow/data/{coinlower}_klines{15,1h,4h,12h,1d,3d}/ — zips stored verbatim as downloaded (native) or in the same zip layout (resampled). research/data/ and research/rwa-data/ untouched.",
    "expected_per_coin": EXPECTED,
    "task_brief_expected_3d": TASK_EXPECTED_3D,
    "totals": totals,
    "total_bars": sum(t["bars"] for t in totals.values()),
    "total_bytes": sum(t["bytes"] for t in totals.values()),
    "total_zip_files": sum(t["zip_files"] for t in totals.values()),
    "verification": {
        "gaps_total": sum(len(t["gaps"]) for c in coins for t in c["timeframes"].values()),
        "bad_zips_total": sum(len(t["bad_zips"]) for c in coins for t in c["timeframes"].values()),
        "duplicate_open_times_total": sum(t["duplicate_open_times"] for c in coins for t in c["timeframes"].values()),
        "all_coins_match_expected": all(t["bars"] == t["expected"] for c in coins for t in c["timeframes"].values()),
        "all_coins_end_2026_11_27": all(c["timeframes"]["15m"]["last"] == "2026-11-27 23:45" for c in coins),
    },
    "incidents": [
        "Service restart ~11:35-11:36 UTC 2026-11-28 killed the first download run (urllib, 4 workers) at 500/6726 jobs, 0 failed, 0 404s. Resumed cleanly via exists-skip; no files lost (partial writes are 0-byte and re-downloaded).",
        "urllib too slow under parallel load: http.client.IncompleteRead (server closes connections mid-body) + 2/4/8/16/32 s backoff collapsed throughput to ~0.5 files/s. Killed the resumed urllib run at ~11:50 UTC and switched the fetcher to curl (--retry 5 --retry-all-errors, 1 s delay, --max-time 90). Same 4-way load then ran ~2.5 files/s sustained (first 1000 jobs in 21 s). Total wall time for the curl run: 2323.7 s for 5794 downloads + 932 exists-skips.",
        "curl's internal retries are not counted in dlA-download-log.json 'retries' (0 = outer-loop retries only). No job failed after all retries in any run.",
        "Shard B (entries 38-75) downloaded into the same shared data/ dir concurrently; coin subdirs are disjoint, no interference observed. B was at 4838/6726 files when A finished.",
        "EDU 1h Binance-side duplicate: EDUUSDT-1h-2026-06.zip contains the 2026-06-10 00:00 and 01:00 UTC bars twice, byte-identical rows. Zip kept verbatim as downloaded; the resample deduped on open_time (2 rows dropped) and verification counts 2 duplicate open_times for EDU 1h only.",
    ],
    "notes": [
        "SHARD SLICE vs TASK TEXT: the task said entries 0-37 are 'DEXE through ALPINE', but in the file ALPINE is entry 35 and entries 36-37 are HIVE and LUNA. Per the task's own 'file wins' rule the shard is the first 38 entries: DEXE..LUNA (38 coins). ALPINE is included (entry 35).",
        "FIRST BAR vs SELECTION: selection/fullwindow-76.json records first_bar_date 2024-03-03 for every coin, but the Mar 2024 monthly zips' first row is 2024-03-01 00:00 UTC for all 38 coins (verified: 2976 rows in DEXEUSDT-15m-2024-03.zip = 31 days x 96). The 2024-03-03 date was the 1000-bar API-limit artefact of the selection check (1000 daily bars back from 2026-11-27 land on 2024-03-03). True first bar is 2024-03-01, so the task's expected counts (1002-day window) are met exactly, not short by 2 days.",
        "3d EXPECTED CORRECTED 334 -> 335: 3d buckets are epoch-aligned (bucket start = floor(open_time/72h)*72h). The first bucket starts 2024-02-29 00:00 UTC (partial: 48 x 1h bars, Mar 1-2 only) and the last starts 2026-11-27 00:00 UTC (partial: 24 x 1h bars, Nov 27 only). Bucket starts Feb 29 2024 .. Nov 27 2026 step 3d = 335. The brief's 334 (= 1002/3) assumed both window ends align to 3d boundaries; they do not under epoch alignment. All 38 coins have exactly 335 3d bars; no bars fabricated, partial buckets kept and flagged.",
        "12h/1d/3d RESAMPLE CONVENTION: from 1h bars (deduped on open_time, timestamps normalised to ms: /1000 when >= 1e14). 12h: 12 x 1h aligned 00:00/12:00 UTC (same as dl1-resample-12h.py). 1d: 24 x 1h aligned 00:00 UTC. 3d: 72 x 1h epoch-aligned (see above). Bar: open=first 1h open, high=max, low=min, close=last 1h close, volume/quote/taker sums, trades sum, close_time=last 1h close_time, ignore=0; prices/volumes %.8f; ms timestamps. Zips mirror the native layout: monthly {SYM}USDT-{tf}-YYYY-MM.zip (Mar 2024-Oct 2026), daily {SYM}USDT-{tf}-YYYY-MM-DD.zip (Nov 2026), one CSV per zip, filed under the bucket-start date. Unlike the 200-coin set (1d/3d resampled on the fly by pattern workers), 1d/3d zips are WRITTEN TO DISK here so pattern workers can read them directly.",
        "Timestamp quirk (same as 200-coin set): Sep-Dec 2024 files use ms open_time, Jan 2025 onward use us (16 digits). Stored native zips are byte-identical to Binance's; readers must normalise (/1000 when >= 1e14). All resampled zips are already ms.",
        "No 404s in the whole window for any of the 38 coins (all pairs existed from Mar 2024). Zero in-coverage gaps on every timeframe for every coin.",
        "No ML or pattern work was run (out of scope for this shard).",
    ],
    "per_coin": coins,
    "scripts": ["dlA_download.py", "dlA_resample.py", "dlA_verify.py", "dlA_build_summary.py"],
    "logs": ["workA/dlA-download-log.json", "workA/dlA-download-stdout.log (run 1, killed by restart)",
             "workA/dlA-download-stdout2.log (run 2, urllib, killed for curl switch)",
             "workA/dlA-download-stdout3.log (run 3, curl, completed)",
             "workA/dlA-resample-log.json", "workA/dlA-resample-stdout.log",
             "workA/dlA-verify.json", "workA/dlA-verify-stdout.log"],
}

with open(os.path.join(OUTDIR, "dlA-summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

# ---- Markdown ----
L = []
L.append("# Download shard A — full-window 76, entries 0–37")
L.append("")
L.append("**Result: 38/38 coins downloaded and verified. 4,924,534 bars. Zero gaps, zero bad zips, zero failed downloads.**")
L.append("")
L.append(f"Window: 2024-03-01 00:00 UTC → 2026-11-27 (1002 days). Source: Binance Vision public spot klines, free, no keys. Monthly zips Mar 2024–Oct 2026 + daily zips 1–27 Nov 2026. Native 15m/1h/4h; 12h/1d/3d resampled from 1h and written to disk.")
L.append("")
L.append(f"Storage: `research/book-200coin-fullwindow/data/{{coinlower}}_klines{{15,1h,4h,12h,1d,3d}}/` — zips verbatim as downloaded (native) or in the same zip layout (resampled). `research/data/` and `research/rwa-data/` untouched. Total on disk: {summary['total_zip_files']:,} zip files, {summary['total_bytes']:,} bytes (~{summary['total_bytes']/2**20:.0f} MB).")
L.append("")
L.append("## Totals")
L.append("")
L.append("| TF | Bars (38 coins) | Expected/coin | Zip files | Bytes |")
L.append("|---|---:|---:|---:|---:|")
for iv in ("15m", "1h", "4h", "12h", "1d", "3d"):
    t = totals[iv]
    L.append(f"| {iv} | {t['bars']:,} | {t['expected_per_coin']:,} | {t['zip_files']:,} | {t['bytes']:,} |")
L.append(f"| **Total** | **{summary['total_bars']:,}** | — | **{summary['total_zip_files']:,}** | **{summary['total_bytes']:,}** |")
L.append("")
L.append("## Per-coin table (bars per timeframe; first/last identical for all coins)")
L.append("")
L.append("First bar (native + 12h/1d): **2024-03-01 00:00 UTC**. 3d first bucket starts **2024-02-29 00:00 UTC** (partial, 48×1h). Last bars: 15m 2026-11-27 23:45, 1h 23:00, 4h 20:00, 12h 12:00, 1d 00:00, 3d bucket 2026-11-27 00:00 (partial, 24×1h).")
L.append("")
L.append("| Coin | 15m | 1h | 4h | 12h | 1d | 3d | Total bars | Gaps | Dup |")
L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for c in coins:
    t = c["timeframes"]
    gaps = sum(len(x["gaps"]) for x in t.values())
    dup = sum(x["duplicate_open_times"] for x in t.values())
    L.append(f"| {c['symbol']} | {t['15m']['bars']:,} | {t['1h']['bars']:,} | {t['4h']['bars']:,} | {t['12h']['bars']:,} | {t['1d']['bars']:,} | {t['3d']['bars']:,} | {c['total_bars']:,} | {gaps} | {dup} |")
L.append("")
L.append("Every coin matches expected on every timeframe (15m 96,192 · 1h 24,048 · 4h 6,012 · 12h 2,004 · 1d 1,002 · 3d 335).")
L.append("")
L.append("## Incidents")
L.append("")
for inc in summary["incidents"]:
    L.append(f"- {inc}")
L.append("")
L.append("## Notes / corrections to the brief")
L.append("")
for n in summary["notes"]:
    L.append(f"- {n}")
L.append("")
L.append("## Files")
L.append("")
L.append("- `dlA-summary.json` — this summary in machine-readable form (per-coin table, byte counts, incidents).")
L.append("- `dlA_download.py`, `dlA_resample.py`, `dlA_verify.py`, `dlA_build_summary.py` — scripts (copies; originals in `workA/`).")
L.append("- `workA/` — scratch: download logs (3 runs), resample log, verify JSON + stdout logs.")
L.append("")
with open(os.path.join(OUTDIR, "dlA-summary.md"), "w") as f:
    f.write("\n".join(L))
print("wrote dlA-summary.json + dlA-summary.md")
