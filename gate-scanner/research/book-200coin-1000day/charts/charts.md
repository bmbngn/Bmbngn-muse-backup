# Book charts — real candlestick examples (200 coins, 2024-03-01 to 2026-11-27)

Every chart is drawn from the actual Binance-vision klines in `research/data/` — no stock photos, no invented charts. Each pattern occurrence was found by running the exact detector code that produced the `results_*.json` tables, then re-verified by reloading the coin series a second time from the zips and re-running the detector at that index (fired = True, 20-bar lookback and 4-bar outcome contiguous in time; returns recomputed from closes). Each chart shows 30 bars: 25 of context, the pattern bars (gold band + gold outline), the entry line at the completion-bar close, and the next 4 bars (blue band) with the honest outcome. All timestamps UTC. Generator: `charts.py`.

## Top patterns (book section b) — the 6 headline cells, across 5 timeframes

| File | Pattern | Coin / TF | Completion bar (UTC) | What the chart shows | Outcome |
|---|---|---|---|---|---|
| `top1_c05_three-stars-south_15m.png` | C05 Three Stars in the South (BULL) — pooled n=5,330, 54.35% positive vs 49.06% base (+5.29pp) | BTC 15m | 2024-05-02 14:00 | 3-bar pattern highlighted in gold; entry = close 58397.85 (dashed line); next 4 bars in blue | **WIN** +1.46% over 4 bars, +0.45% over 1 bar |
| `top2_c22_downside-gap-three-methods_12h.png` | C22 Downside Gap Three Methods (CONT-BEAR) — pooled n=354, 70.09% positive vs 53.53% base (+16.56pp) | DOGE 12h | 2024-12-20 12:00 | 3-bar pattern highlighted in gold; entry = close 0.31793 (dashed line); next 4 bars in blue | **WIN** -1.67% over 4 bars, +5.91% over 1 bar |
| `top3_s02_bearish-belt-hold_12h.png` | S02 Bearish Belt Hold (BEAR) — pooled n=2,539, 63.16% positive vs 53.53% base (+9.63pp) | NEAR 12h | 2026-07-27 12:00 | 1-bar pattern highlighted in gold; entry = close 1.69 (dashed line); next 4 bars in blue | **WIN** -4.02% over 4 bars, -1.72% over 1 bar |
| `top4_b18_bullish-belt-hold_1d.png` | B18 Bullish Belt Hold (BULL) — pooled n=1,061, 53.69% positive vs 44.19% base (+9.5pp) | TRX 1d | 2026-07-03 00:00 | 1-bar pattern highlighted in gold; entry = close 0.3234 (dashed line); next 4 bars in blue | **WIN** +2.57% over 4 bars, +0.56% over 1 bar |
| `top5_a04_white-marubozu_3d.png` | A04 White Marubozu (BULL) — pooled n=124, 54.1% positive vs 41.17% base (+12.93pp) | SUI 3d | 2024-08-06 00:00 | 1-bar pattern highlighted in gold; entry = close 0.8525 (dashed line); next 4 bars in blue | **WIN** +2.12% over 4 bars, +2.49% over 1 bar |
| `top6_a13_tower-bottom_4h.png` | A13 Tower Bottom (BULL) — pooled n=814, 55.18% positive vs 47.73% base (+7.45pp) | OP 4h | 2026-04-05 20:00 | 5-bar pattern highlighted in gold; entry = close 0.1103 (dashed line); next 4 bars in blue | **WIN** +3.08% over 4 bars, +1.18% over 1 bar |

## Three worked examples (book section d) — different timeframes, both sides shown

| File | Pattern | Coin / TF | Completion bar (UTC) | What the chart shows | Outcome |
|---|---|---|---|---|---|
| `example1_b01_bullish-engulfing_15m.png` | B01 Bullish Engulfing (BULL) — pooled n=964,782, 47.14% positive vs 49.06% base (-1.92pp) | BONK 15m | 2025-01-22 20:45 | 2-bar pattern highlighted in gold; entry = close 3.372e-05 (dashed line); next 4 bars in blue | **LOSS** -3.00% over 4 bars, -1.78% over 1 bar |
| `example2_s08_shooting-star_12h.png` | S08 Shooting Star (BEAR) — pooled n=8,519, 59.25% positive vs 53.53% base (+5.72pp) | STRK 12h | 2024-03-27 00:00 | 1-bar pattern highlighted in gold; entry = close 2.262 (dashed line); next 4 bars in blue | **WIN** -3.01% over 4 bars, -1.15% over 1 bar |
| `example3_b04_piercing-line_3d.png` | B04 Piercing Line (BULL) — pooled n=763, 49.67% positive vs 41.17% base (+8.50pp) | ALGO 3d | 2024-12-22 00:00 | 2-bar pattern highlighted in gold; entry = close 0.3963 (dashed line); next 4 bars in blue | **WIN** +2.25% over 4 bars, -15.95% over 1 bar |

## Notes for the book text

- **The losing example is deliberate.** Example 1 (Bullish Engulfing, BONK 15m, 22 Jan 2025) fired exactly as defined and the price fell 3.00% over the next 4 bars. Pooled, that pattern is actually *below* base (47.1% vs 49.1%) — the textbook shape does not predict direction on this data.
- **Example 3 is a warning about the 1-bar read.** Piercing Line on ALGO (3d, 22 Dec 2024) fell 15.95% in the very next 3-day bar, then recovered to +2.25% over 4 bars. A "win" over 4 bars can still be a brutal ride.
- **Top-cell split-sample honesty.** Five of the six headline cells held up in the last 30% of the sample (C05 15m 55.2% → 52.3%; C22 12h 73.2% → 62.9%; S02 12h 65.6% → 57.4%; B18 1d 50.3% → 61.6%; A04 3d 51.7% → 60.0%). The exception is A13 Tower Bottom 4h, which faded 59.0% → 46.3% — below its 47.7% base in the last 30%. Its chart shows a single real case that went the pattern's way; that does not revive the pooled fade.
- **Selection bias, stated plainly.** The six top charts were chosen as cases whose outcome matched the pattern's direction (that is what "top pattern" illustrations are for); the pooled rates in the captions are the evidence, not these single charts.
- **No chart was dropped.** All 9 planned charts verified on the first pass (re-check: detector fired at the index, contiguous lookback/outcome, returns recomputed from closes).
