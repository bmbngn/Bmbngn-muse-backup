# Download worker 2 — note (76-coin expansion)

**Status: COMPLETE — all 25 coins downloaded and verified, zero gaps, zero failures.**

- Manifest: [dl2-manifest.json](sandbox://workspace/gate-scanner/research/download-76/dl2-manifest.json)
- Scripts: `dl2_download.py` (first pass), `dl2_retry.py` (retry pass), `dl2_verify.py` (verify + 12h resample)
- Logs: `dl2_download_log.json` (overwritten by the retry pass — final state), `dl2_retry_stdout.log`, `dl2_verify_stdout.log`

## Coins (25) — all match `final-76.json`, no discrepancies

Top-gainer (20): JST, DASH, AWE, WIN, DUSK, PORTAL, SYN, GPS, DODO, MUBARAK, LUNC, BANANAS31, GNO, DCR, CAKE, SUN, RIF, BROCCOLI714, ATM, GMX.
Holders-WLFI-start (5): 1MBABYDOGE (pair `1MBABYDOGEUSDT`), LPT, BAT, TWT, MANA.

## Coverage

- Window 1 Sep 2024 → 25 Nov 2026. Monthly zips Sep 2024–Oct 2026 + daily zips 1–25 Nov 2026, timeframes 15m / 1h / 4h, from data.binance.vision — same layout as the existing dataset (`{coinlower}_klines15/1h/4h/`).
- 12h is **resampled** from 1h (12 × 1h, aligned 00:00/12:00 UTC) into `{coinlower}_klines12h/`, as monthly/daily zips in the same CSV format and naming as the other timeframes. Spot-checked one 12h bar against its 12 source 1h bars (open/high/low/close/volume/close_time/trades all match).
- **Total bars: 2,472,202** — 15m 1,854,152; 1h 463,538; 4h 115,886; 12h 38,626.
- Files on disk: 3,729 downloaded zips (15m/1h/4h) + 1,243 resampled 12h zips.

## Per-coin bar counts

| Coin | Start | 15m | 1h | 4h | 12h |
|---|---|---|---|---|---|
| JST | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| DASH | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| AWE | 2025-05-21 | 53152 | 13288 | 3322 | 1107 |
| WIN | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| DUSK | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| PORTAL | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| SYN | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| GPS | 2025-03-04 | 60620 | 15155 | 3789 | 1262 |
| DODO | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| MUBARAK | 2025-03-27 | 58380 | 14595 | 3649 | 1216 |
| LUNC | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| BANANAS31 | 2025-03-27 | 58380 | 14595 | 3649 | 1216 |
| GNO | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| DCR | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| CAKE | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| SUN | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| RIF | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| BROCCOLI714 | 2025-03-27 | 58380 | 14595 | 3649 | 1216 |
| ATM | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| GMX | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| 1MBABYDOGE | 2024-09-16 | 76856 | 19214 | 4804 | 1601 |
| LPT | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| BAT | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| TWT | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |
| MANA | 2024-09-01 | 78336 | 19584 | 4896 | 1632 |

All end 2026-11-25 (last 15m bar 23:45 UTC, last 1h bar 23:00, last 4h bar 20:00, last 12h bar 12:00).

## Gaps / failures

- **No coin failed. No in-coverage gaps.** Continuity of `open_time` checked per coin per timeframe (incl. 12h): zero missing bars anywhere.
- The 96 404s are all **pre-listing** (expected): AWE 24 files (2024-09..2025-04), GPS / MUBARAK / BANANAS31 / BROCCOLI714 18 files each (2024-09..2025-02). 1MBABYDOGE has none — its Sep-2024 monthly zip exists (partial month from 16 Sep).
- Later starts match `final-76.json` exactly: AWE 2025-05-21 08:00, GPS 2025-03-04 12:00, MUBARAK / BANANAS31 / BROCCOLI714 2025-03-27 20:00, 1MBABYDOGE 2024-09-16 08:00.
- Each of those 5 coins has exactly **one incomplete 12h bucket skipped** in the resample (the listing-day partial 00:00/12:00 bucket) — recorded in the manifest notes. This is not missing data.

## Things the coordinator / downstream should know

1. **Binance Vision timestamp quirk (also in the pre-existing dataset):** monthly files Sep–Dec 2024 use millisecond timestamps (13 digits); from Jan 2025 onward (incl. all Nov-2026 daily files) they use **microseconds** (16 digits). The stored zips are byte-identical to what Binance serves, matching the existing SOL dirs, which show the same pattern. Any reader must normalize µs → ms (divide by 1000 when the value is ≥ 10¹⁴). My verifier/resampler does this; a naive reader will see bars in year 58871 and/or a ~2-billion-iteration continuity loop.
2. **First pass hit connection trouble near the end:** 710 transient failures ("remote end closed connection" / "connection refused") in the final stretch — 1MBABYDOGE 1h/4h and LPT/BAT/TWT/MANA entirely — while all three download workers ran concurrently against data.binance.vision (plus a runtime restart mid-run). A retry pass with 3 attempts + backoff, 12 workers, zip validation, and atomic `.part` writes recovered **all 710**; final log shows 0 failed, 0 corrupt files replaced.
3. Download speed from this VM is slow (~20 KB/s per connection, ~100 files/min at 32-way parallelism, shared with the sibling workers). Nothing to do about it; the work is done.
