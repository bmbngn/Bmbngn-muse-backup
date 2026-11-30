# P3 worker report — 100 patterns, 1d + 3d, 200 FULL-COVERAGE coins only

**Date:** 2026-11-28. **Worker:** P3 (1d + 3d). **No ML.**
**Script:** `work_p3/worker_p3_1d_3d.py` (copy of the book's `worker_1d_3d.py`;
only the universe, data roots, output dir and added raw-count fields changed —
pattern definitions untouched). **Log:** `work_p3/worker_p3.log`.
**Outputs:** `results_1d.json`, `results_3d.json` (same schema as the book's files,
plus `pos_count_4bar/neg_count_4bar/pos_count_1bar/neg_count_1bar` on every
global and per-coin cell for downstream Wilson CIs; `base_pos_count_*` left null —
base counts are recoverable from `base_rates.global.n_4bar/n_1bar` + `up_*`).

## Method (frozen, as the book)

- Definitions: phase-9 60 (`research/phase9/definitions.md` + Amendment v2,
  engulfing/open legs `<=`) + 40 new (`definitions-40new.md`).
- Data: 1h klines resampled — 1d = 24×1h calendar-day buckets 00:00 UTC,
  3d = 72×1h epoch-aligned buckets; first/last partial buckets kept.
  Timestamps normalised (µs ÷1000 when ≥1e14), deduped on open_time.
- Outcome: primary = sign of close **4 bars** after pattern completion vs
  completion close; secondary = next 1 bar. Ties count as neither.
  Base rate = unconditional P of the pattern's direction over the same forward
  window, same TF, same scope. Split-sample first-70%/last-30% (pooled event
  time order) for any global cell ≥+5pp with n≥100.
- Claims in this report use n≥100; raw numbers for ALL cells are in the JSONs
  regardless of n.

## Universe verification — zero discrepancies

- Task's 124 == `fullwindow-76.md` §1 exactly (set-compared); task's 76 ==
  `fullwindow-76.json` `selected` exactly; no overlap; 200 total.
- All 200 coins have 1h dirs in their root (124 old root, 76 new root).
- Coverage check from the run itself: **1d = 1002 bars/coin × 200 = 200,400**;
  **3d = 335 bars/coin × 200 = 67,000**. Every coin has the full window —
  no coin was skipped for short data.
- Partial buckets: 1d — one only (AXL, first bucket 2024-03-01, data starts
  later that day; AXL still passes the ≤2024-03-03 gate). 3d — all 200 coins
  have 2 partial buckets each (first + last; Mar-01 00:00 UTC is not on a
  72h epoch boundary). RED is not in this universe, so its 2025-03-06 hole
  is irrelevant here.
- Diagnostics: open≠prev-close mismatches 120,534 (1d) / 40,220 (3d) —
  near-continuous crypto, as in the book; literal gaps beyond prior range
  288 (1d) / 44 (3d).

## Base rates (pooled, full-window coins only)

| TF | up 4-bar | up 1-bar | n_4bar | vs book |
|---|---:|---:|---:|---|
| 1d | 44.27% | 47.39% | 198,567 | book 44.19% / 47.11% |
| 3d | 40.57% | 45.47% | 65,982 | book 41.17% / 45.29% |

Base rates barely move vs the book — swapping 76 partial coins for 76
full-history coins did not change the market regime. The 3d forward window
(12 days) sits in a bear market: only ~41% of 12-day windows close up, so
BEAR-pattern base rates are ~59% and BULL-pattern bases ~41%.

## 1d results — top / bottom (n≥100, primary 4-bar outcome)

7 cells ≥+5pp, 7 cells ≤−5pp (of 69 claimable directional cells; 26 patterns
have pooled n<100, 11 of them n=0 — see below).

| Cell | Pattern | diff | n | pos | Wilson 95% | Split 70/30 | Book |
|---|---|---:|---:|---:|---|---:|---:|
| A10 | Downside Tasuki Gap | **+7.97pp** | 1,506 | 63.7% | [.612, .661] | 60.2 / 71.9 ✓ strengthens | +6.72pp |
| C17 | Opening White Marubozu | +7.30pp | 516 | 51.6% | [.473, .558] | 54.9 / 43.8 ✗ fails late | +8.20pp |
| C05 | Three Stars in the South | +7.27pp | 131 | 51.5% | [.431, .599] | 51.6 / 51.3 ✓ stable | −2.37pp |
| B18 | Bullish Belt Hold | +6.70pp | 1,301 | 51.0% | [.482, .537] | 49.7 / 53.9 ✓ | +9.50pp |
| S02 | Bearish Belt Hold | +6.32pp | 1,479 | 62.1% | [.595, .645] | 67.5 / 49.3 ✗ fails late | +3.50pp |
| A04 | White Marubozu | +5.28pp | 458 | 49.5% | [.450, .541] | 50.2 / 48.0 ~ | +6.71pp |
| S12 | Tweezer Top | +5.14pp | 8,425 | 60.9% | [.598, .619] | 61.1 / 60.3 ✓ | +4.92pp |

Bottom (n≥100): B10 Three Inside Up **−12.82pp** (n=553, pos 31.4%),
A13 Tower Bottom −12.61pp (n=139), B08 Dragonfly Doji −9.79pp (n=603),
C27 Two Black Gapping Candles −9.29pp (n=2,675), **A20 Falling Window
−7.66pp (n=6,723)**, C37 Bullish Engulfing–Long −5.90pp (n=5,448),
C19 Opening Black Marubozu −5.49pp (n=615).

**Book top-5 survival at 1d: 4 of 5 survive** — B18 (+9.50→+6.70),
C17 (+8.20→+7.30), A10 (+6.72→+7.97), A04 (+6.71→+5.28). Only A14 Tower
Top dies (+5.58→+1.87pp, n=184). New entrant: C05 flips from −2.37pp in the
book to +7.27pp here (n=131, split-stable — but Wilson CI is wide, treat as
a candidate, not a claim).
**Book bottom-5 at 1d:** A20 replicates exactly (see headline), B10 gets
worse (−8.90→−12.82pp), A13 replicates (−12.51→−12.61pp); A02 Gravestone
Doji dies (−7.41→−1.07pp, n=477) and A05 Black Marubozu weakens
(−9.20→−3.73pp, n=417).

## 3d results — top / bottom (n≥100, primary 4-bar outcome)

16 cells ≥+5pp, 9 cells ≤−5pp (of 61 claimable cells; 34 patterns pooled
n<100, 14 of them n=0).

| Cell | Pattern | diff | n | pos | Wilson 95% | Split 70/30 | Book |
|---|---|---:|---:|---:|---|---:|---:|
| C18 | Closing White Marubozu | **+21.16pp** | 115 | 61.7% | [.526, .701] | 55.0 / 77.1 (last n=35) | +11.46pp |
| A04 | White Marubozu | +15.40pp | 162 | 56.0% | [.483, .634] | 55.8 / 56.5 ✓ | +12.93pp |
| S13 | Bearish Kicker | +14.37pp | 419 | 73.8% | [.694, .778] | 78.7 / 62.4 ~ | +8.36pp |
| B10 | Three Inside Up | +14.28pp | 208 | 54.9% | [.481, .615] | 60.4 / 41.9 ✗ fails late | +8.51pp |
| B12 | Bullish Kicker | +13.69pp | 331 | 54.3% | [.489, .596] | 55.0 / 52.6 ✓ | +12.65pp |
| C39 | Piercing Line — Deep | +12.86pp | 588 | 53.4% | [.494, .574] | 56.1 / 47.1 ~ weakens | +12.19pp |
| S02 | Bearish Belt Hold | +11.33pp | 362 | 70.8% | [.659, .752] | 75.3 / 60.2 ✓ | +6.08pp |
| B04 | Piercing Line | +11.09pp | 981 | 51.7% | [.485, .548] | 56.4 / 40.4 ✗ fails late | +8.50pp |
| C37 | Bullish Engulfing — Long | +9.91pp | 1,567 | 50.5% | — | — | +8.68pp |
| C25 | Bullish Side-by-Side White Lines | +6.67pp | 218 | 47.2% | — | — | +8.83pp |

Bottom (n≥100): **A20 Falling Window −18.21pp (n=2,097)**, C19 Opening
Black Marubozu −10.64pp (n=167), S15 Three Outside Down −9.72pp (n=852),
S14 Three Inside Down −9.59pp (n=303), A16 Deliberation −7.20pp (n=247),
A10 Downside Tasuki Gap −5.90pp (n=428), C10 Bearish Harami Cross
−5.70pp (n=190), A07 Morning Doji Star −5.53pp (n=794).

**Book top-5 survival at 3d: 5 of 5 survive** — A04 (+12.93→+15.40),
B12 (+12.65→+13.69), C39 (+12.19→+12.86), C25 (+8.83→+6.67),
C37 (+8.68→+9.91). **Book bottom-5 at 3d: 5 of 5 replicate** — S15
(−9.79→−9.72), S14 (−10.91→−9.59), A16 (−11.26→−7.20), C19
(−11.29→−10.64), A20 (−17.58→−18.21).

## HEADLINE — A20 Falling Window 3d re-test: the worst cell survives, slightly stronger

| TF | Here: diff | n | pos (down) | base (down) | Book: diff | n | pos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1d | **−7.66pp** | 6,723 | 48.08% | 55.73% | −7.67pp | 5,287 | 48.13% |
| 3d | **−18.21pp** | 2,097 | 41.21% | 59.43% | −17.58pp | 1,564 | 41.25% |

The positive rate is identical to the book to within 0.05pp at both TFs —
this is not a fluke of the 76 partial coins, and it is not a small-n
artefact (n=2,097 at 3d, Wilson 95% [.391, .433] vs base 59.4%, ~16σ).
The textbook claim is backwards at 1d/3d: after a Falling Window (a
gap-down continuation pattern), price is *less* likely to be down 4 bars
later than baseline — falling windows mark exhaustion / local bottoms, not
continuation. Per-coin at 3d the big three are too small to claim anything
(BTC n=11, ETH n=11, BNB n=8). A19 Rising Window, the bullish mirror, is
unremarkable (1d −2.51pp; 3d +2.38pp) — the asymmetry is one-sided.

## Timeframe flips — same pattern, opposite sign

- **B10 Three Inside Up: 1d −12.82pp (n=553) vs 3d +14.28pp (n=208).**
- **A10 Downside Tasuki Gap: 1d +7.97pp (n=1,506) vs 3d −5.90pp (n=428).**
Neither pattern has a TF-stable claim; any use would have to be
TF-specific, and B10's 3d split fails late (60.4→41.9%) anyway.

## Per-coin (BTC / ETH / BNB) — the pooled edge is NOT a big-3 phenomenon

Per-coin cells for BTC/ETH/BNB are in every pattern's `per_coin` (raw counts
included). They are small-n at 1d/3d and mostly flat or opposite to pooled:
A10 1d is +7.97pp pooled but BTC −5.56pp (n=9), ETH −8.93pp (n=12),
BNB −9.84pp (n=13); S12 1d is +5.14pp pooled (n=8,425) but BTC −1.02pp,
BNB −1.49pp, ETH +6.54pp (all n≈49). A04/B12 at 3d have n≤3 on BTC/ETH/BNB
individually. **Do not cite a BTC/ETH/BNB cell from this run as evidence —
the a–i aggregation must pool, not cherry-pick these.**

## Patterns that never fire at 1d/3d (n=0, recorded in JSON)

- 1d (11): B09, B14, B16, B21, S04, S11, A06, A15, C01, C02, C26.
- 3d (14): the 1d list + B06, S16, C32.
Mostly strict-gap patterns (B09/S11/A06/C01/C02/C26/C27-adjacent) and
multi-bar inside-methods (B14/B16/S16) — the same structural zeros as the
book, as expected: crypto has (almost) no true gaps and these 4–5-bar
constructions are rare at daily+ TFs. A further 15 (1d) / 20 (3d) patterns
have 1≤n<100 pooled — numbers recorded, nothing claimable.

## Caveats (read before citing any cell)

1. **Multiple testing:** 100 patterns × 2 TFs, ~130 claimable cells. At
   n≈500 the SE is ~2.2pp, so a +5pp cell is only ~2.3σ — several such
   cells are expected by chance. The big-n cells (A20 both TFs, S12 1d
   n=8,425, C37 1d n=5,448, C27 1d n=2,675, B10 1d n=553) are many-σ and
   not chance artefacts; the small-n top cells (C18 3d n=115, C05 1d n=131,
   A04 3d n=162) are candidates only.
2. **"Differs from base" ≠ tradable:** no fees/slippage, 4-bar horizon
   (4d / 12d), overlapping events across coins, and a bear-window base.
   Nothing here is a trading recommendation.
3. **Split-sample failures:** C17 1d, S02 1d, B10 3d, B04 3d all clear +5pp
   pooled but fall below base in the last 30% — their pooled edge is
   front-loaded in the window. A04 3d is split-stable on 4 bars but its
   1-bar diff is −16.99pp — the move comes late, not immediately.
4. **Scope:** this test is the pooled 200 full-coverage coins. It does not
   split old-124 vs new-76 (that is the downstream a–i aggregation's job);
   the comparison vs the book is the evidence that the book's 1d/3d cells
   were not driven by its 76 partial coins.

## Bottom line

On full-window coins only, the book's 1d/3d picture largely **replicates**:
4/5 top and 3/5 bottom cells survive at 1d, 5/5 and 5/5 at 3d. The two
deaths at 1d are A14 Tower Top (top) and A02 Gravestone Doji (bottom).
The headline anti-predictive result — **A20 Falling Window, −18.21pp at
3d (n=2,097), −7.66pp at 1d (n=6,723)** — is confirmed and slightly
stronger, with positive rates identical to the book to 0.05pp. The
strongest *positive* cells remain the 3d marubozu/kicker family (A04, B12,
C39, S13) and S12 Tweezer Top at 1d (n=8,425, split-stable). No pattern
shows a big-3 (BTC/ETH/BNB) effect; the pooled edges live in smaller coins.
