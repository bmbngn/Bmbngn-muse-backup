# Download worker 3 — note

**Worker:** dl3 (of 3) · **Date:** 2026-11-28 · **Coins:** 25
COMP, ZRX, EIGEN, SFP, GRT, ENJ, SUSHI, 1INCH, HOT, CRV, ETHFI, CHZ, SNX, XVS, ENS,
2Z, S, POL, PYTH, NEO, KMNO, RSR, AERO, ICP, ALGO.
Cross-checked against `final-76.json` — **no discrepancies**; all 25 symbols, categories
and listing notes match the assignment.

## Method (matches the existing dataset)
- Source: `data.binance.vision`, spot monthly zips Sep 2024–Oct 2026 + daily zips
  1–25 Nov 2026 (dataset ends 25 Nov 2026). TFs 15m / 1h / 4h.
- Stored as `{SYM}USDT-{tf}-YYYY-MM.zip` / `-YYYY-MM-DD.zip` (one CSV each) in
  `~/workspace/gate-scanner/research/data/{coinlower}_klines15|1h|4h/`
  — same layout as the existing `sol_*` / `link_*` dirs.
- **12h is resampled from 1h** (12 × 1h, buckets aligned 00:00/12:00 UTC), written as
  monthly zips `{SYM}USDT-12h-YYYY-MM.zip` in `{coinlower}_klines12h/`, same 12-column
  CSV format. Spot-check passed: the first COMP 12h bar exactly aggregates its 12
  hourly bars (O/H/L/C, volume, quote volume, trade count).
- Scripts: `dl3_download.py` (fetch), `dl3_resample_verify.py` (resample + verify),
  raw log `dl3-download-log.json`.

## Result — total 2,418,080 bars (15m + 1h + 4h + 12h)

| Coin | 15m | 1h | 4h | 12h | Start | End |
|---|---|---|---|---|---|---|
| COMP | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| ZRX | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| EIGEN | 75,436 | 18,859 | 4,715 | 1,572 | 2024-10-01 | 2026-11-25 |
| SFP | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| GRT | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| ENJ | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| SUSHI | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| 1INCH | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| HOT | 78,336 | 19,584 | **4,897** | 1,632 | 2024-09-01 | 2026-11-25 |
| CRV | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| ETHFI | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| CHZ | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| SNX | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| XVS | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| ENS | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| 2Z | 40,268 | 10,067 | 2,517 | 839 | 2025-10-02 | 2026-11-25 |
| S | 65,152 | 16,288 | 4,072 | 1,358 | 2025-01-16 | 2026-11-25 |
| POL | 77,144 | 19,286 | 4,822 | 1,608 | 2024-09-13 | 2026-11-25 |
| PYTH | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| NEO | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| KMNO | 54,564 | 13,641 | 3,411 | 1,137 | 2025-05-06 | 2026-11-25 |
| RSR | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| AERO | 12,608 | 3,152 | 788 | 263 | 2026-07-17 | 2026-11-25 |
| ICP | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |
| ALGO | 78,336 | 19,584 | 4,896 | 1,632 | 2024-09-01 | 2026-11-25 |

Full-window expectation (1 Sep 2024 00:00 → 25 Nov 2026 23:00 UTC): 15m 78,336 ·
1h 19,584 · 4h 4,896 · 12h 1,632. Every coin ends 2026-11-25 23:00 (1h/15m).

## Failures / gaps
- **No coin failed.** Zero download errors; all 3,825 zip requests resolved (ok / exists / 404).
- **No missing-data gaps in any listed period.** Continuity check on `open_time`
  found zero missing bars for all 25 coins × 4 timeframes.
- Later starts are listings, not gaps: EIGEN 2024-10-01, POL 2024-09-13 (partial Sep),
  S 2025-01-16, KMNO 2025-05-06, 2Z 2025-10-02, AERO 2026-07-17. All 144 recorded
  404s are pre-listing monthly files.
- **One anomaly — HOT 4h (not a gap):** 4,897 bars, one extra. The source file
  `HOTUSDT-4h-2026-06.zip` itself contains the 2026-06-17 00:00 UTC bar twice,
  byte-identical (file has 181 rows instead of 180). Zip kept as-downloaded, faithful
  to source; consumers should dedupe on `open_time`. Recorded in the manifest.

## Things the coordinator / consumers should know
1. **Microsecond timestamps:** Binance Vision files from Jan 2025 onward carry
   `open_time`/`close_time` in **microseconds**, not milliseconds (Sep–Dec 2024 files
   are ms). This is also true of the pre-existing dataset (SOL/LINK/BTC dirs) — the
   zips were kept as-downloaded to match. Any reader must normalize values
   > 10¹³ by ÷1000. My resample/verify scripts do this; the 12h files I wrote are
   all in milliseconds.
2. **Partial first 12h buckets** (listing mid-bucket): 2Z, S, KMNO, AERO, POL, EIGEN
   — first 12h bar aggregates fewer than 12 hourly bars. Noted per coin in the manifest.
3. **Incidents during the run:** my first script wrote the 15m dir as `_klines15m`;
   caught, fixed to the existing `_klines15` convention and the dirs renamed before
   resuming (no files lost). The download process was killed twice by a VM/service
   restart mid-run; resumed cleanly each time via the exists-skip (final run: 25 workers).
