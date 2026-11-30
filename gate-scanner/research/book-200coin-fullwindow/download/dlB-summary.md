# Download shard B — full-window 76, entries 38–75 (BAND..FLOW)

**Result: 38/38 coins downloaded, full window, zero gaps, zero duplicates, zero bad zips.
4,924,534 bars, 202,390,793 bytes, 12,806 files.** All 38 coins hit the exact
full-window expected counts on every timeframe. No ML or patterns run (out of scope).

## 0. Shard definition — read this first (two discrepancies vs the task text)

- **Shard = selection-file entries 38–75, BAND through FLOW (38 coins).** Verified from
  `selection/fullwindow-76.json`, field `selected`, at runtime by all three scripts
  (each asserts `COINS[0] == "BAND"` and `COINS[-1] == "FLOW"`).
- **Discrepancy 1 — shard endpoints.** The task message described this shard as
  "HIVE through FLOW" and listed HIVE, LUNA first. In the file HIVE is index 36 and
  LUNA is index 37. The file wins per the task, so this shard is BAND..FLOW and
  **HIVE/LUNA are NOT in it**. They fall in indices 0–37, i.e. worker A's range —
  and worker A's log confirms its shard is DEXE..LUNA (its script notes the same
  off-by-two in its own task text). A + B together cover all 76 with no gap and no
  overlap. The coordinator should not treat HIVE/LUNA as missing from B.
- **Discrepancy 2 — expected 3d count.** The task brief said 3d = 334. The established
  epoch-aligned 3d convention yields **335**: buckets start 2024-02-29 (48/72h, Mar 1–2
  only) and end 2026-11-27 (24/72h, Nov 27 only), with 333 full buckets between.
  Verified identical in the existing `research/data/` (BTC 3d = 335 bars, first
  2024-02-29, last 2026-11-27) and in `book-200coin-1000day/download/newB-summary.json`
  (every full-window coin 335). The brief figure assumed 1002/3 with no edge buckets.
  No bucket was dropped or added to force 334.
- **Selection `first_bar_date` vs actual first bar.** The selection lists
  `first_bar_date` 2024-03-03 for every coin (that was a spot-check date — a daily
  15m zip HEAD check). Monthly zips are whole-month, so the actual first bar is
  **2024-03-01 00:00 UTC** for every coin, exactly matching the 200-coin job's window
  definition (`book-200coin-1000day-2026-11-28.md` §0.1: window 2024-03-01 →
  2026-11-27, 1,002 days). Not a data error.

## 1. Method and source

- **Source:** Binance Vision (`data.binance.vision`) public spot klines, free, no keys.
  Monthly zips Mar 2024 → Oct 2026 + daily zips 1–27 Nov 2026. Timeframes 15m, 1h, 4h
  native; 12h/1d/3d resampled from 1h (see §4).
- **Storage:** `research/book-200coin-fullwindow/data/{coinlower}_klines15/` (note: `15`,
  not `15m`), `_klines1h/`, `_klines4h/`, `_klines12h/`, `_klines1d/`, `_klines3d/` —
  zips stored verbatim as downloaded (native) or in the same zip layout (resampled).
  Nothing written into `research/data/` or `research/rwa-data/`.
- **Parallelism:** max 4 concurrent requests (worker A downloading the other 38 coins
  at the same time).
- **Scripts (saved alongside this report):** `dlB_download.py` (v2, curl),
  `dlB_resample.py`, `dlB_verify.py`. Scratch/logs in `workB/`.

## 2. Verification — totals

| Timeframe | Bars (38 coins) | Expected per coin | Shortfall |
|---|---:|---:|---:|
| 15m | 3,655,296 | 96,192 | 0 |
| 1h | 913,824 | 24,048 | 0 |
| 4h | 228,456 | 6,012 | 0 |
| 12h (resampled) | 76,152 | 2,004 | 0 |
| 1d (resampled) | 38,076 | 1,002 | 0 |
| 3d (resampled) | 12,730 | 335 | 0 |
| **Total** | **4,924,534** | — | **0** |

- **Continuity:** `open_time` checked per coin per timeframe. **Zero in-coverage gaps,
  zero duplicate `open_time` values, zero bad/corrupt zips** across all 38 coins × 6
  timeframes. No genuine Binance source hole found in this shard (contrast RED's
  2025-03-06 hole in the 200-coin set — nothing like it here). No bars fabricated.
- **Coverage:** every coin starts 2024-03-01 00:00 UTC and ends 2026-11-27
  (15m last 23:45, 1h 23:00, 4h 20:00, 12h 12:00, 1d 00:00, 3d 00:00).
  Every coin's first bar is ≤ 2024-03-03 as the selection required — in fact all are
  2024-03-01, so no shortfall is a listing date.
- **Timestamps:** normalised (÷1000 when ≥ 1e13) in resamples and verification, same
  quirk as the 200-coin set (ms Sep–Dec 2024, µs from Jan 2025). Resampled zips are
  stored with ms timestamps.

## 3. Per-coin table (bars, gaps, bytes, files)

| Coin | Start | End (15m last) | 15m | 1h | 4h | 12h | 1d | 3d | Gaps | Dupes | Bytes | Files |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BAND | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,773,573 | 337 |
| MEME | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,686,649 | 337 |
| JOE | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,431,592 | 337 |
| ZIL | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,571,184 | 337 |
| TKO | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,189,852 | 337 |
| ILV | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,299,560 | 337 |
| XAI | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,522,377 | 337 |
| ALT | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,486,651 | 337 |
| BLUR | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,525,331 | 337 |
| WOO | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,166,419 | 337 |
| ALICE | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,533,907 | 337 |
| AI | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,228,871 | 337 |
| OGN | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,903,530 | 337 |
| QI | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,152,697 | 337 |
| AUDIO | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,274,261 | 337 |
| SPELL | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,808,647 | 337 |
| CYBER | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,342,589 | 337 |
| SKL | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,343,237 | 337 |
| RLC | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,856,442 | 337 |
| COTI | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,484,537 | 337 |
| UMA | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,789,658 | 337 |
| DYM | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,168,247 | 337 |
| ASTR | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,545,162 | 337 |
| API3 | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,579,595 | 337 |
| MOVR | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,724,356 | 337 |
| CELR | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,669,696 | 337 |
| RAD | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,801,805 | 337 |
| MANTA | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,348,314 | 337 |
| GLMR | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,305,027 | 337 |
| ACE | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,112,626 | 337 |
| SC | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,487,722 | 337 |
| BEL | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,310,737 | 337 |
| FLUX | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,594,457 | 337 |
| IOTX | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,297,295 | 337 |
| LSK | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,646,996 | 337 |
| 1000SATS | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 6,139,949 | 337 |
| CTSI | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 4,879,504 | 337 |
| FLOW | 2024-03-01 | 2026-11-27 23:45 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 | 0 | 5,407,741 | 337 |

Per-coin files: 59 per TF for 15m/1h/4h/12h/1d (32 monthly + 27 daily) and 42 for 3d
(33 monthly Feb 2024–Oct 2026 + 9 daily Nov 2026), 337 files per coin. Bytes are
sums of zip file sizes on disk. Total shard: **202,390,793 bytes, 12,806 files.**

## 4. Resample conventions (12h / 1d / 3d, from 1h)

- 12h buckets 00:00/12:00 UTC; 1d 00:00 UTC; 3d epoch-aligned 72h blocks
  (`bucket = floor(open / 259200000) * 259200000`). OHLCV aggregated in the standard
  12-col Binance kline format, ms timestamps; close_time = last 1h bar's close_time.
  Monthly zips, except Nov 2026 written as daily zips (bucket-start date decides the
  file name) — same layout as the 200-coin job's `newB_resample.py`, which this
  script adapts.
- **Partial buckets (by construction, all 38 coins identical):** first 3d bucket
  2024-02-29 00:00 UTC has 48/72 hourly bars (Mar 1–2 only); last 3d bucket
  2026-11-27 00:00 UTC has 24/72 hourly bars (Nov 27 only). All 12h and 1d buckets
  are complete. **No MID-bucket partials** — i.e. no 1h gaps anywhere.
- This job writes resampled 1d/3d zips to disk (the 200-coin `research/data/` has
  1d/3d dirs too — they were written by the same resample step there; the brief's
  note that "the existing data/ dir has no _klines1d/_klines3d dirs" does not match
  what is on disk: BTC and the other 200 coins do have them, and this shard follows
  the identical layout).

## 5. Incidents

1. **Service restart killed run 1 (~11:35 UTC 2026-11-28).** The first (urllib)
   download run died at 500/6,726 jobs. 620 files already on disk survived; the
   rerun resumed cleanly via exists-skip with valid-zip check. No partial `.tmp`
   files left behind.
2. **urllib `IncompleteRead` under parallel load.** Live diagnosis: 1 of 4 parallel
   urllib fetches failed with `http.client.IncompleteRead` (server closes the
   connection mid-body — e.g. 49,773 of 115,560 bytes read); the same 4 URLs via
   curl all returned 200 in ~1.5 s. All 4 urllib worker threads were observed
   sleeping in retry backoff (`hrtimer_nanosleep`); throughput had collapsed to
   ~0.2 files/s (run 1 had done 620 files in ~4 min before the restart, then the
   resumed run crawled). The run was killed and the downloader rewritten.
   **Worker A hit the identical failure independently and made the identical fix**
   (`dlA_download.py` v2 header documents it).
3. **Downloader v2: urllib → curl.** `curl --retry 5 --retry-all-errors
   --retry-delay 1 --max-time 90` + up to 6 outer attempts with capped backoff
   (min(2^attempt, 16)s); 404 not retried (curl `--fail` → rc 22). Curl run:
   6,726 jobs, **5,975 downloaded + 751 exists-skipped, 0 failed, 0 HTTP 404,
   0 outer retry incidents, 2,383 s (~2.5 files/s)**. (Curl's internal retries are
   not counted per file; the outer incidents list records only outer-attempt
   failures, of which there were none.)
4. **No 404s at all.** Every monthly/daily zip exists for all 38 coins, consistent
   with full Mar-2024 history for the whole shard.

## 6. Files

- Data: `research/book-200coin-fullwindow/data/` — 38 coins × 6 TF dirs.
- This report: `research/book-200coin-fullwindow/download/dlB-summary.md`
- Machine-readable summary: `research/book-200coin-fullwindow/download/dlB-summary.json`
  (per-coin entries in the same shape as `newB-summary.json`, plus a `_meta` key with
  shard/method/totals/incidents and per-coin byte/file counts).
- Scripts: `download/dlB_download.py`, `download/dlB_resample.py`,
  `download/dlB_verify.py`.
- Logs/scratch: `download/workB/` — `dlB-download-stdout.log` (urllib run 1, killed),
  `dlB-download-stdout2.log` (urllib run 2, killed), `dlB-download-stdout3.log`
  (curl run, complete), `dlB-download-log.json`, `dlB-resample-log.json`,
  `dlB-resample-stdout.log`, `dlB-verify-stdout.log`, `dlB-byte-table.json`,
  `dlB-table.md`.
