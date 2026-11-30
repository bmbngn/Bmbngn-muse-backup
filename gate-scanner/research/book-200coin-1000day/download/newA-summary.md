# D-NEW-A download summary — first 50 of universe-100new (indices 0–49)

**Result: 50/50 coins downloaded and verified. 4,581,607 bars total. Zero coins failed, zero download failures.**
One genuine source-side hole (RED, see §4) and one Binance-side duplicate row (AVAX 4h, see §4). Everything else is continuous.

## 1. Totals (verified bar counts)

| Timeframe | Bars |
|---|---:|
| 15m | 3,400,714 |
| 1h | 850,180 |
| 4h | 212,556 |
| 12h (resampled) | 70,855 |
| 1d (resampled) | 35,438 |
| 3d (resampled) | 11,864 |
| **Total** | **4,581,607** |

- Window: 2024-03-01 → 2026-11-27 23:00 UTC (1h last bar; 15m last bar 23:45). Monthly zips start Mar 2024, so the earliest bar is 1 Mar 2024, two days before the nominal 3 Mar window start — a superset, not a shortfall.
- All 50 coins end 27 Nov 2026 (daily zips 1–27 Nov 2026 all exist and were fetched).
- 26 coins cover the full window from 2024-03-01; 24 start later (listing dates, see table).
- Expected full-window per coin: 15m 96,192 · 1h 24,048 · 4h 6,012 · 12h 2,004 · 1d 1,002 · 3d 335.

## 2. Method

- Source: Binance Vision (`data.binance.vision`), public spot klines, free, no keys. Monthly zips Mar 2024–Oct 2026 + daily zips 1–27 Nov 2026, TFs 15m, 1h, 4h.
- Storage: `~/workspace/gate-scanner/research/data/{coinlower}_klines15/` (note `15`, not `15m`), `_klines1h/`, `_klines4h/` — zips stored verbatim as downloaded. Resampled TFs in `_klines12h/`, `_klines1d/`, `_klines3d/`, same zip layout (monthly zips + daily zips for Nov 2026), ms timestamps.
- Resample from 1h: 12h = 12×1h aligned 00:00/12:00 UTC; 1d = 24×1h aligned 00:00 UTC; 3d = 72×1h aligned to 3-day boundaries from epoch (Binance 3d convention). First bucket partial for mid-bucket listings (noted per coin in `newA-summary.json`, not dropped); last bucket partial at window end.
- Timestamp quirk handled: Sep–Dec 2024 files use ms, Jan 2025 onward µs — normalised ÷1000 when ≥10¹⁴ (≥10¹³ in the verify script's threshold, equivalent for these magnitudes). Resampled files are all ms.
- Pre-existing dirs: 14 of the 50 already had partial dirs (Sep 2024–Nov 2026, 15m/1h/4h; STX also had a Sep-2024-window 12h dir). They were NOT assumed complete: every missing month was downloaded (notably Mar–Aug 2024 for all pre-existing coins, Nov 26–27 daily zips, and XPL's entirely missing 1h/4h), and continuity was verified from scratch. STX's 12h was regenerated from 1h for the full Mar 2024 window.
- Scripts: `newA_download.py`, `newA_resample_verify.py` (in this directory).

## 3. Incidents / retries

- **Runtime restart mid-download (28 Nov ~07:0x UTC):** first download run was killed at 5,500/8,850 jobs with no log file written. Resumed cleanly via exists-skip; second run completed all 8,850 jobs. No file was corrupted by the restart (verify found zero corrupt zips).
- **Binance Vision throttling:** under parallel load (12 workers) requests intermittently slowed to ~20 s and stalled for minutes; 5-attempt retry with backoff (2/4/6/8/10 s) recovered all of them. Final download log: 8,850 jobs — 2,287 newly fetched, 5,159 already present (exists-skip), 1,404 pre-listing 404s, **0 failed**.
- 1,404 404s are all pre-listing months (e.g. RE: 27 months × 3 TFs; ZRO: 3 months × 3 TFs), recorded in `newA-download-log.json`, not failures.
- No other worker's dirs were touched (verified zero overlap with the existing-100 backfill set). `rwa-data/` untouched.

## 4. Anomalies (the only two non-clean coins)

- **RED — genuine Binance source hole, NOT a download failure.** 2025-03-06 09:00–15:00 UTC missing in all three native TFs (28×15m, 7×1h, 1×4h). Verified identical in the monthly zips AND the daily zips `REDUSDT-{1h,15m}-2025-03-06.zip` (17/24 1h rows, 68/96 15m rows). XRP control has all 8 1h bars in that window, so it is RED-specific (pair halted/suspended; the 16:00 reopen bar has 36M volume, range 0.7134–1.2890). No Binance Vision source carries these bars, so they cannot be filled; nothing was fabricated. Resampled 12h/1d/3d aggregate the available 1h bars only. Recorded in `newA-summary.json` gaps for RED (3 entries).
- **AVAX 4h — Binance-side duplicate row** (same class as HOT 4h in the 76-coin download). The 2026-05-06 00:00 UTC bar appears twice, byte-identical, in `AVAXUSDT-4h-2026-05.zip`; zip kept as-downloaded. 4h count 6,013 vs 6,012 expected. Consumers must dedupe on `open_time`. Recorded in `newA-summary.json` gaps for AVAX (2 entries: overlap note + duplicate count).

## 5. Coins that could not be downloaded

None. All 50 coins have a verified Binance USDT spot pair and complete in-coverage data (apart from the RED hole above).

## 6. Per-coin table

| Coin | Pair | Start | 15m | 1h | 4h | 12h | 1d | 3d | Gaps |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| XRP | XRPUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| DOGE | DOGEUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| ADA | ADAUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| XLM | XLMUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| BCH | BCHUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| NEAR | NEARUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| LTC | LTCUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| AVAX | AVAXUSDT | 2024-03-01 | 96,192 | 24,048 | 6,013 | 2,004 | 1,002 | 335 | 2 |
| HBAR | HBARUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| DOT | DOTUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| ZRO | ZROUSDT | 2024-06-20 | 85,484 | 21,371 | 5,343 | 1,781 | 891 | 298 | 0 |
| FF | FFUSDT | 2025-09-29 | 40,746 | 10,187 | 2,547 | 849 | 425 | 143 | 0 |
| ETC | ETCUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| SENT | SENTUSDT | 2026-01-22 | 29,708 | 7,427 | 1,857 | 619 | 310 | 104 | 0 |
| RAY | RAYUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| ATOM | ATOMUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| NEXO | NEXOUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| ZAMA | ZAMAUSDT | 2026-02-02 | 28,652 | 7,163 | 1,791 | 597 | 299 | 101 | 0 |
| STX | STXUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| APT | APTUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| XPL | XPLUSDT | 2025-09-25 | 41,132 | 10,283 | 2,571 | 857 | 429 | 144 | 0 |
| ESP | ESPUSDT | 2026-02-12 | 27,692 | 6,923 | 1,731 | 577 | 289 | 97 | 0 |
| OPG | OPGUSDT | 2026-05-22 | 18,192 | 4,548 | 1,137 | 379 | 190 | 64 | 0 |
| RE | REUSDT | 2026-06-18 | 15,592 | 3,898 | 975 | 325 | 163 | 55 | 0 |
| MET | METUSDT | 2025-11-13 | 36,424 | 9,106 | 2,277 | 759 | 380 | 128 | 0 |
| CHIP | CHIPUSDT | 2026-04-21 | 21,162 | 5,291 | 1,323 | 441 | 221 | 75 | 0 |
| GENIUS | GENIUSUSDT | 2026-05-22 | 18,192 | 4,548 | 1,137 | 379 | 190 | 64 | 0 |
| PROM | PROMUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| 1000CHEEMS | 1000CHEEMSUSDT | 2025-02-09 | 63,028 | 15,757 | 3,940 | 1,314 | 657 | 220 | 0 |
| AIGENSYN | AIGENSYNUSDT | 2026-05-14 | 18,940 | 4,735 | 1,184 | 395 | 198 | 67 | 0 |
| REQ | REQUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| SYRUP | SYRUPUSDT | 2025-05-06 | 54,756 | 13,689 | 3,423 | 1,141 | 571 | 191 | 0 |
| OG | OGUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| AVA | AVAUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| BANK | BANKUSDT | 2025-11-13 | 36,424 | 9,106 | 2,277 | 759 | 380 | 128 | 0 |
| CFG | CFGUSDT | 2026-03-16 | 24,620 | 6,155 | 1,539 | 513 | 257 | 87 | 0 |
| TUT | TUTUSDT | 2025-03-27 | 58,572 | 14,643 | 3,661 | 1,221 | 611 | 205 | 0 |
| KAT | KATUSDT | 2026-03-18 | 24,428 | 6,107 | 1,527 | 509 | 255 | 86 | 0 |
| RED | REDUSDT | 2025-02-28 | 61,180 | 15,295 | 3,825 | 1,276 | 638 | 214 | 3 |
| ALLO | ALLOUSDT | 2025-11-11 | 36,616 | 9,154 | 2,289 | 763 | 382 | 128 | 0 |
| AT | ATUSDT | 2025-11-27 | 35,080 | 8,770 | 2,193 | 731 | 366 | 123 | 0 |
| BNT | BNTUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| SOMI | SOMIUSDT | 2025-09-02 | 43,334 | 10,834 | 2,709 | 903 | 452 | 152 | 0 |
| MEGA | MEGAUSDT | 2026-04-30 | 20,308 | 5,077 | 1,270 | 424 | 212 | 72 | 0 |
| CVX | CVXUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| ASR | ASRUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| BTTC | BTTCUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| YFI | YFIUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |
| BMT | BMTUSDT | 2025-03-18 | 59,460 | 14,865 | 3,717 | 1,239 | 620 | 208 | 0 |
| MAGIC | MAGICUSDT | 2024-03-01 | 96,192 | 24,048 | 6,012 | 2,004 | 1,002 | 335 | 0 |

Gaps column counts verify-script findings per coin (AVAX: duplicate row; RED: source hole). All other coins: zero in-coverage gaps in all six timeframes. Machine-readable detail (first/last per timeframe, gap records, resample notes) in `newA-summary.json` in this directory.
