# DL1 download note — 26 coins (top-fdv 16 + most-talked 10)

Worker 1 of 3 for the 76-coin dataset expansion. All 26 assigned coins downloaded
and verified. No coin failed; no gaps anywhere. Manifest: `dl1-manifest.json`
(scripts: `dl1-download.py`, `dl1-verify.py`, `dl1-resample-12h.py`;
download log: `dl1-download-log.json`; verify output: `dl1-verify.json`;
resample output: `dl1-resample-12h.json`).

## Result

- **26/26 coins complete, 0 failed, 0 gaps** in any timeframe.
- **Total bars: 2,115,812** (15m 1,586,850 + 1h 396,714 + 4h 99,184 + 12h 33,064).
- Window: 1 Sep 2024 → 25 Nov 2026 (or Binance listing date if later).
  All series end 25 Nov 2026 (last bars: 15m 23:45, 1h 23:00, 4h 20:00, 12h 12:00 UTC).
- 12 full-window coins (from 2024-09-01): TRX, ZEC, SUI, WLD, SHIB, JUP, ENA,
  VET, FLOKI, W, BONK, ZK — 104,448 bars each.
- 14 listing-limited coins, first bar matches `final-76.json` notes exactly:
  HYPE 2026-09-24, ASTER 2025-10-06, WLFI 2025-09-01, ONDO 2025-04-11,
  PUMP 2025-09-11, MORPHO 2025-10-03, KITE 2025-11-03, SKY 2025-09-17,
  NIGHT 2026-03-11, PENGU 2024-12-17, TRUMP 2025-01-19, VIRTUAL 2025-04-11,
  PNUT 2024-11-11, HAEDAL 2025-05-21.
- No symbol discrepancies vs `final-76.json` — all 26 assigned symbols match.

## Layout

- `~/workspace/gate-scanner/research/data/{coinlower}_klines15/` (note: `15`, not `15m`),
  `{coinlower}_klines1h/`, `{coinlower}_klines4h/`, `{coinlower}_klines12h/`.
- Monthly zips Sep 2024–Oct 2026 + daily zips 1–25 Nov 2026, verbatim from
  data.binance.vision, same naming as the existing dataset
  (`{SYM}USDT-{tf}-YYYY-MM.zip` / `{SYM}USDT-{tf}-YYYY-MM-DD.zip`).
- 4,708 zip files on disk (3,531 source + 1,177 resampled 12h).

## 12h resample

- Built from the downloaded 1h bars: 12 × 1h, aligned 00:00/12:00 UTC, same
  12-column Binance CSV format inside monthly/daily zips of the same layout.
- Timestamps in ms (13-digit). Open = first 1h open, high/low = max/min,
  close = last 1h close, volumes/trades summed.
- First 12h bucket is partial (fewer than 12 1h bars) for 12 coins whose
  listing fell mid-bucket: HYPE, WLFI, ONDO, MORPHO, KITE, SKY, NIGHT,
  PENGU, TRUMP, VIRTUAL, PNUT, HAEDAL (flagged in each coin's manifest notes).
  All later 12h bars are complete.

## Things the coordinator / downstream code should know

1. **Microsecond timestamps in source files.** Binance Vision switched
   open_time/close_time precision from ms (13 digits) to microseconds
   (16 digits) in files from ~mid-2025 onward (e.g. TRX 1h 2024-09 is ms,
   TRX 1h 2026-11-25 is µs; all HYPE/ASTER/WLFI/KITE/NIGHT files are µs).
   The zips are stored verbatim, so any reader must normalize
   (µs → ms when the value exceeds ~1e14). Verification and the 12h
   resample both normalize to ms. The 12h files I wrote are ms throughout.
2. **447 HTTP 404s, all pre-listing.** Every 404 is a monthly zip for a
   month before the coin's Binance listing (e.g. HYPE through Aug 2026,
   NIGHT through Feb 2026). No post-listing month/day 404'd. Zero
   non-404 download failures across 3,978 requests.
3. **Download was slow and interrupted once.** Binance Vision throttles to
   ~20 s per request, so the run took ~50 min across two runs (a runtime
   restart killed the first run mid-way; the script skips existing files,
   so the resume was clean). 1h/4h counts and 15m counts are consistent
   everywhere (15m = 4× 1h exactly for all 26 coins).
4. **My first script wrote 15m files to `{coin}_klines15m/`** (wrong suffix).
   Fixed: all 952 files moved into `{coin}_klines15/`, 225 duplicates found
   there removed after md5 verification (0 mismatches), no `*klines15m`
   dirs remain. The download script is corrected for future re-runs.

## Verification performed

- Per coin per timeframe: bar counts, first/last bar, open_time continuity
  (exact step, no duplicates). All gaps lists empty.
- Cross-timeframe consistency: 15m = 4× 1h, 1h ≈ 4× 4h, 12h ≈ 1h/12
  (small excess where the first bucket is partial).
