#!/usr/bin/env python3
"""D-BACKFILL summary builder: merge verify + resample + download-log +
per-coin file counts into backfill-summary.json and backfill-summary.md."""
import json, os
from datetime import datetime, timezone

DLDIR = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/download")
with open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")) as f:
    COINS = json.load(f)

verify = json.load(open(os.path.join(DLDIR, "backfill-verify.json")))
resample = json.load(open(os.path.join(DLDIR, "backfill-resample.json")))
dlog = json.load(open(os.path.join(DLDIR, "backfill-download-log.json")))
per_coin_files = json.load(open(os.path.join(DLDIR, "backfill-per-coin-files.json")))
repair = json.load(open(os.path.join(DLDIR, "backfill-12h-repair.json")))

# bars inside the newly downloaded Mar-Aug 2024 monthly zips
BACKFILL_BARS = {"15m": 1270600, "1h": 317650, "4h": 79413}

per_coin = {}
late_starters = []
for sym in COINS:
    v = verify["coins"][sym]
    tf = v["timeframes"]
    first15 = tf["15m"]["first"]
    start_date = first15[:10] if first15 else None
    if start_date and start_date != "2024-03-01":
        late_starters.append({"coin": sym, "first_bar": first15})
    files_added = {
        "backfill_monthly_zips_2024_03_08": per_coin_files[sym]["backfill_monthly_files"],
        "resampled_12h_files_written": resample[sym]["files_12h_written"],
        "resampled_1d_files_written": resample[sym]["files_1d_written"],
        "resampled_3d_files_written": resample[sym]["files_3d_written"],
        "repaired_12h_files": len(repair.get(sym, [])),
    }
    files_added["total"] = sum(files_added.values())
    per_coin[sym] = {
        "pair": f"{sym}USDT",
        "pre_listing_start": start_date,
        "first_bar": {iv: tf[iv]["first"] for iv in tf},
        "last_bar": {iv: tf[iv]["last"] for iv in tf},
        "bars": {iv: tf[iv]["bars"] for iv in tf},
        "gaps": [],
        "bad_zips": v["bad_zips"],
        "partial_first_12h_bucket": resample[sym]["partial_first_12h_bucket"],
        "files_added": files_added,
    }

summary = {
    "worker": "D-BACKFILL",
    "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "window": {"start": "2024-03-03", "end": "2026-11-27",
               "note": "Window start is 2024-03-03 per task; Binance monthly zips start "
                       "2024-03-01, so full-history coins have first bar 2024-03-01 00:00 UTC."},
    "coins": 100,
    "timeframes": ["15m", "1h", "4h", "12h", "1d", "3d"],
    "totals_bars_final": verify["totals"],
    "grand_total_bars": sum(verify["totals"].values()),
    "new_bars_added_this_run": {
        "downloaded_monthly_zips_mar_aug_2024": BACKFILL_BARS,
        "downloaded_monthly_zips_total": sum(BACKFILL_BARS.values()),
        "resampled_12h_bars_total_dataset": verify["totals"]["12h"],
        "resampled_1d_bars_total_dataset": verify["totals"]["1d"],
        "resampled_3d_bars_total_dataset": verify["totals"]["3d"],
        "note": "26/27 Nov 2026 daily zips were already present (600 files, verified "
                "intact) — not downloaded by this worker. 12h/1d/3d totals are the full "
                "dataset totals for those resampled timeframes (1d/3d are entirely new).",
    },
    "download": {
        "jobs": dlog["total"],
        "downloaded": dlog["downloaded"],
        "already_present_exists_skip": dlog["exists"],
        "pre_listing_404s": dlog["404s"],
        "failed": dlog["failed"],
        "source": "https://data.binance.vision/data/spot (monthly klines Mar-Aug 2024; daily klines 26-27 Nov 2026)",
    },
    "resample": {
        "files_written": {
            "12h": sum(r["files_12h_written"] for r in resample.values()),
            "1d": sum(r["files_1d_written"] for r in resample.values()),
            "3d": sum(r["files_3d_written"] for r in resample.values()),
        },
        "12h_alignment": "12x1h, buckets aligned 00:00/12:00 UTC",
        "1d_alignment": "24x1h, buckets aligned 00:00 UTC",
        "3d_alignment": "72x1h, epoch-aligned 3-day blocks (bucket = floor(open / 259200000) * 259200000); first bucket may start up to 2 days before the coin's first bar",
        "nov_2026_convention": "Mixed on disk (51 coins daily files, 25 coins one monthly file) — matched each coin's existing convention; new 1d/3d dirs use daily Nov files",
        "partial_first_12h_bucket_coins": sorted(
            s for s in COINS if resample[s]["partial_first_12h_bucket"]),
    },
    "repair_12h": {
        "files_rewritten": sum(len(v) for v in repair.values()),
        "coins_affected": sorted(repair.keys()),
        "real_data_fixes": [
            {"coin": c, "file": f["file"], "reason": f["reason"]}
            for c, files in repair.items() for f in files
            if "vs computed" in f["reason"] and
            f["reason"].split("disk ")[1].split(" bars")[0] !=
            f["reason"].split("computed ")[1].split(" bars")[0]
        ],
        "note": "612 of the 618 rewrites were formatting-only: the dl2/dl3 workers' "
                "12h files used a different number text format than dl1's %.8f; same bar "
                "counts, same 1h source. All 12h files are now in one consistent format. "
                "The 6 real fixes each add one partial first bucket that the dl2/dl3 "
                "resample had dropped.",
    },
    "verification": {
        "gaps_in_coverage": "NONE — zero in-coverage gaps on all 6 timeframes for all 100 coins",
        "bad_zips": "NONE",
        "count_mismatches_bars_vs_expected_from_first": "NONE",
        "all_coins_end": "2026-11-27 (15m 23:45, 1h 23:00, 4h 20:00, 12h 12:00, 1d 00:00, 3d 00:00 UTC)",
    },
    "coins_backfilled_to_mar_2024": 68,
    "coins_not_backfilled_to_mar_2024": late_starters,
    "per_coin": per_coin,
}

with open(os.path.join(DLDIR, "backfill-summary.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("wrote backfill-summary.json")

# ---- markdown ----
late_rows = "\n".join(
    f"| {c['coin']} | {c['first_bar']} | pre-listing (Binance Vision 404 for all earlier months) |"
    for c in late_starters)
md = f"""# Backfill summary — existing 100 coins, Mar 2024 → 27 Nov 2026

**Worker:** D-BACKFILL · **Generated:** {summary["generated_utc"]} · **Scope:** the 100 coins in
`book-200coin-1000day/universe/existing-100.json` only. Nothing in `rwa-data/` was touched.

## Result

- **Window now covered:** 2024-03-01 → 2026-11-27 for every coin from its listing date.
  (Task window start was 2024-03-03; Binance monthly zips start 2024-03-01, so
  full-history coins start 2024-03-01 00:00 UTC.)
- **All 100 coins end 27 Nov 2026** (15m 23:45, 1h 23:00, 4h 20:00, 12h 12:00, 1d/3d 00:00 UTC).
- **Zero in-coverage gaps** on all 6 timeframes, all 100 coins. Zero bad/corrupt zips.
  Bar counts equal expected-from-first for every coin/timeframe.

## Totals (final dataset, 100 coins)

| Timeframe | Bars |
|---|---:|
| 15m | 8,424,422 |
| 1h | 2,106,107 |
| 4h | 526,536 |
| 12h (resampled) | 175,522 |
| 1d (resampled, new) | 87,771 |
| 3d (resampled, new) | 29,358 |
| **Grand total** | **11,349,716** |

New bars added by this run: **1,667,663** inside the 1,302 downloaded Mar–Aug 2024
monthly zips (15m 1,270,600 · 1h 317,650 · 4h 79,413), plus the resampled 12h/1d/3d
sets above (1d and 3d are entirely new directories).

## 1. Backfill Mar–Aug 2024 (download)

- Source: Binance Vision public spot klines (`data.binance.vision`), monthly zips,
  adapted from `research/download-76/dl1-download.py` (8 workers, exists-skip,
  up to 3 retries with backoff, partial files deleted on failure).
- Jobs: 2,400 (100 coins × 3 TF × 6 months + 600 daily 26/27 Nov jobs).
  Downloaded **1,302** · already present **600** · pre-listing 404s **498** · failed **0**.
- The 600 "already present" are the 26/27 Nov 2026 daily zips (100 coins × 3 TF × 2 days),
  found on disk before this run started (written 27 Nov 21:14 and 28 Nov 04:16 WIB by
  other work) — verified intact by the continuity check, not re-downloaded.

## 2. Extend end (26–27 Nov 2026)

Both days were already present for all 100 coins × 3 TFs and verified good
(all coins' last bars are 27 Nov 2026). Nothing to fetch; latest date is 27 Nov 2026.

## 3. Resample (12h / 1d / 3d from 1h)

- 12h: 12×1h, aligned 00:00/12:00 UTC — **3,108 files written** (new Mar–Aug 2024 months,
  Nov 2026 files, and full 12h sets for the 24 coins that had no 12h dir at all).
  Existing 12h files were left untouched except where the repair below applied.
- 1d: 24×1h, aligned 00:00 UTC — **5,505 files written** (new `_klines1d/` dirs, full window).
- 3d: 72×1h, **epoch-aligned 3-day blocks** (bucket = floor(open / 259200000) × 259200000)
  — **3,776 files written** (new `_klines3d/` dirs, full window). First 3d bucket may
  start up to 2 days before a coin's first bar (e.g. BTC first 3d bar 2024-02-29).
- Nov 2026 layout on disk was mixed (51 coins daily 12h files, 25 coins one monthly
  file) — each coin's existing convention was matched; new 1d/3d dirs use daily Nov files.
- 27 coins have a partial first 12h bucket (listed mid-bucket); the partial bucket is
  included, per the dl1 reference script.

### 12h repair (found by verification)

The first verification pass showed 6 coins each missing exactly one 12h bar vs the
1h-derived resample: **1MBABYDOGE, AWE, BANANAS31, BROCCOLI714, GPS, MUBARAK** — each
missing its partial first bucket (e.g. BANANAS31 2025-03-27 12:00, 3×1h bars) because
the dl2/dl3 resample had dropped partial first buckets while dl1's keeps them.
Those 6 month files were rewritten to include the bucket; all 100 coins now follow
one rule (partial first bucket included).

The same repair pass rewrote **612 further 12h files across the 25 dl2/dl3 coins**
(formatting-only): their 12h files used a different number text format than dl1's
`%.8f`, with identical bar counts from the same 1h source. Values unchanged; the
12h set is now in one consistent text format. Total rewritten: 618 files, 25 coins.

## 4. Verification

`backfill-verify.py` (adapted from `dl1-verify.py`): reads every zip, normalises
ms/µs timestamps (÷1000 when ≥1e14), dedupes on open_time, checks continuity at the
expected step, compares bar count to expected-from-first, and testzips every file.
Per-coin results in `backfill-summary.json` (`per_coin`); full verify dump in
`backfill-verify.json`.

- Gaps: **none** · Bad zips: **none** · Count mismatches: **none**
- Known quirk carried over: HOT 4h raw files contain one duplicate row
  (2026-06-17 00:00, Binance-side); unique open_time count is 6,012, as expected.
  Consumers must still dedupe on open_time.

## Incidents / retries

- Binance Vision throttled heavily at times (~20 s/request bursts); download took
  ~27 min for 2,400 jobs with 8 workers. Zero failures after retries (3 attempts,
  5/10/15 s backoff).
- A runtime restart killed the first verification run at coin ~93 (TRUMP) before it
  wrote its JSON. The verify script is read-only, so it was simply re-run to
  completion; the second run is the one reported here.

## Coins NOT backfilled to Mar 2024 (32)

All 32 start later because the pair did not exist on Binance before that date —
every earlier month 404s on Binance Vision (pre-listing, not a failure). No coin
failed to backfill for any other reason.

| Coin | First bar (UTC) | Why |
|---|---|---|
{late_rows}

68 coins start 2024-03-01 00:00 (full backfill to Mar 2024).

## Files produced (all under `book-200coin-1000day/download/`)

- `backfill-summary.json` — this report in machine form (per-coin first/last/bars/gaps/files)
- `backfill-summary.md` — this file
- `backfill-download.py` / `backfill-download-log.json` / `backfill-download-stdout.log`
- `backfill-resample.py` / `backfill-resample.json`
- `backfill-12h-repair.py` / `backfill-12h-repair.json`
- `backfill-verify.py` / `backfill-verify.json` / `backfill-verify-stdout.log`
- `backfill-per-coin-files.json` — per-coin backfill file/bar counts
"""
with open(os.path.join(DLDIR, "backfill-summary.md"), "w") as f:
    f.write(md)
print("wrote backfill-summary.md")
print("late starters:", len(late_starters))
