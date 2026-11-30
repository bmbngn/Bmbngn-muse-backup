# Backfill summary — existing 100 coins, Mar 2024 → 27 Nov 2026

**Worker:** D-BACKFILL · **Generated:** 2026-11-28 07:22 UTC · **Scope:** the 100 coins in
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
| 1MBABYDOGE | 2024-09-16 10:00 | pre-listing (Binance Vision 404 for all earlier months) |
| 2Z | 2025-10-02 13:00 | pre-listing (Binance Vision 404 for all earlier months) |
| AERO | 2026-07-17 16:00 | pre-listing (Binance Vision 404 for all earlier months) |
| ASTER | 2025-10-06 12:00 | pre-listing (Binance Vision 404 for all earlier months) |
| AWE | 2025-05-21 08:00 | pre-listing (Binance Vision 404 for all earlier months) |
| BANANAS31 | 2025-03-27 21:00 | pre-listing (Binance Vision 404 for all earlier months) |
| BROCCOLI714 | 2025-03-27 21:00 | pre-listing (Binance Vision 404 for all earlier months) |
| EIGEN | 2024-10-01 05:00 | pre-listing (Binance Vision 404 for all earlier months) |
| ENA | 2024-04-02 08:00 | pre-listing (Binance Vision 404 for all earlier months) |
| ETHFI | 2024-03-18 12:00 | pre-listing (Binance Vision 404 for all earlier months) |
| GPS | 2025-03-04 13:00 | pre-listing (Binance Vision 404 for all earlier months) |
| HAEDAL | 2025-05-21 15:00 | pre-listing (Binance Vision 404 for all earlier months) |
| HYPE | 2026-09-24 11:00 | pre-listing (Binance Vision 404 for all earlier months) |
| KITE | 2025-11-03 13:00 | pre-listing (Binance Vision 404 for all earlier months) |
| KMNO | 2025-05-06 15:00 | pre-listing (Binance Vision 404 for all earlier months) |
| MORPHO | 2025-10-03 15:00 | pre-listing (Binance Vision 404 for all earlier months) |
| MUBARAK | 2025-03-27 21:00 | pre-listing (Binance Vision 404 for all earlier months) |
| NIGHT | 2026-03-11 15:30 | pre-listing (Binance Vision 404 for all earlier months) |
| ONDO | 2025-04-11 14:00 | pre-listing (Binance Vision 404 for all earlier months) |
| PENGU | 2024-12-17 14:00 | pre-listing (Binance Vision 404 for all earlier months) |
| PNUT | 2024-11-11 10:00 | pre-listing (Binance Vision 404 for all earlier months) |
| POL | 2024-09-13 10:00 | pre-listing (Binance Vision 404 for all earlier months) |
| PUMP | 2025-09-11 12:30 | pre-listing (Binance Vision 404 for all earlier months) |
| RENDER | 2024-07-26 08:00 | pre-listing (Binance Vision 404 for all earlier months) |
| S | 2025-01-16 08:00 | pre-listing (Binance Vision 404 for all earlier months) |
| SKY | 2025-09-17 08:00 | pre-listing (Binance Vision 404 for all earlier months) |
| TAO | 2024-04-11 12:00 | pre-listing (Binance Vision 404 for all earlier months) |
| TRUMP | 2025-01-19 08:30 | pre-listing (Binance Vision 404 for all earlier months) |
| VIRTUAL | 2025-04-11 14:00 | pre-listing (Binance Vision 404 for all earlier months) |
| W | 2024-04-03 12:00 | pre-listing (Binance Vision 404 for all earlier months) |
| WLFI | 2025-09-01 13:00 | pre-listing (Binance Vision 404 for all earlier months) |
| ZK | 2024-06-17 10:00 | pre-listing (Binance Vision 404 for all earlier months) |

68 coins start 2024-03-01 00:00 (full backfill to Mar 2024).

## Files produced (all under `book-200coin-1000day/download/`)

- `backfill-summary.json` — this report in machine form (per-coin first/last/bars/gaps/files)
- `backfill-summary.md` — this file
- `backfill-download.py` / `backfill-download-log.json` / `backfill-download-stdout.log`
- `backfill-resample.py` / `backfill-resample.json`
- `backfill-12h-repair.py` / `backfill-12h-repair.json`
- `backfill-verify.py` / `backfill-verify.json` / `backfill-verify-stdout.log`
- `backfill-per-coin-files.json` — per-coin backfill file/bar counts
