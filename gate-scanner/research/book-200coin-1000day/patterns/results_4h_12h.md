# Patterns on 4h + 12h — 100 patterns × 200 coins (PT-2)

Worker: PT-2 (timeframes 4h + 12h). Definitions: `phase9/definitions.md` +
`phase9/patch_v2.md` (amendment v2, `<=` engulfing/open-inside-body legs) +
`book-200coin-1000day/patterns/definitions-40new.md` (C01–C40). No definition
was changed, loosened, or improvised. Script:
`patterns/worker_4h_12h.py` (60-pattern code copied from phase-9 `worker_4h.py`
with the six v2 `<=` fixes applied; C01–C40 implemented from
`definitions-40new.md` §4).

## Method

- **Universe:** 200 coins (`existing-100.json` + `universe-100new.json`, no
  overlap). The 25 extra `data/` prefixes not in the 200 (IP, LIBRA, YZY, CAR,
  MELANIA, …) were ignored.
- **Window:** 2024-03-01 → 2026-11-27 (open times in
  `[2024-03-01 00:00 UTC, 2026-11-28 00:00 UTC)`).
- **4h:** Binance klines loaded directly (`common.load_klines`, dedupes on
  `open_time` — covers the HOT 2026-06-17, AVAX 2026-05-06, TLM 2026-05-31
  duplicates). Timestamps normalised ms/µs as in `common`.
- **12h:** resampled from 1h klines by timestamp bucket, complete 12-bar
  buckets only (a bucket with a missing hour is dropped, never fabricated).
- **Outcome (fixed):** primary = sign of `C[i+4]−C[i]`; secondary = sign of
  `C[i+1]−C[i]`; ties count as neither. Positive = up for BULL/CONT-BULL,
  down for BEAR/CONT-BEAR; NEUT reports P(up)/P(down) separately, no
  "positive". Base rate = unconditional P(up) (P(down) for BEAR) over the same
  forward window on the same timeframe/scope.
- **Hole rule:** an outcome counts only if its forward window is contiguous
  in time (`t[i+k]−t[i] == k·step`). RED has a genuine source hole
  (2025-03-06, 1 missing 4h bar; the same hole drops two 12h buckets, leaving
  one 24h step in RED 12h). Patterns completing near the hole count in `n`
  but have no outcome. Base rates use valid windows only. No other coin has
  a non-step transition in either timeframe (RED is the only `gapbars=1`).
- **n≥100 rule:** below 100 occurrences the JSON reports `n` only — all rates
  are `null`. This is applied in `results_4h.json` / `results_12h.json`;
  unmasked values are kept only in `worker_{tf}_aux.json` for audit.
- **Split-sample:** for (positive − base) ≥ 5pp AND n≥100, first-70% /
  last-30% positive rates by time (pooled events sorted by completion time).
- **`strict_gap_n`:** per the task, the count of bars where
  `open[i] != close[i-1]`, pooled over the 200 coins, reported for gap/ADAPTED
  patterns. Literal strict gaps (open beyond the prior high/low) are reported
  separately as `strict_gap_beyond_prior_range_total` — see §"Gaps".
- **Per-coin sub-table:** each pattern's JSON entry carries BTC, ETH, BNB
  plus its top coin (highest pooled `n` across the 200). Full per-coin cells
  for all 200 coins are in `worker_{tf}_aux.json` (`per_coin_cells_raw`).

## Coverage

| | 4h | 12h |
|---|---|---|
| Total bars (200 coins) | 999,694 | 333,181 |
| Bars/coin (full-history, e.g. BTC) | 6,012 | 2,004 |
| Base rate P(up), 4-bar / 1-bar | 47.73% / 48.64% | 46.47% / 47.93% |
| `open != prev close` bars (strict_gap_n) | 594,133 (59.44% of transitions) | 196,605 (59.04%) |
| Literal gaps (open beyond prior H/L) | 5,885 (0.59%) | 662 (0.20%) |
| Directional cells with n≥100 (of 95) | 79 | 75 |
| Cells clearing +5pp, 4-bar, n≥100 | **4** | **11** |
| Cells clearing +5pp, 1-bar, n≥100 | 1 | 11 |
| Zero-n patterns | B09, B14, B16, S11, C26 | B09, B14, B16, S11, A06, A15, C26 |
| Patterns with n<100 | 16 | 20 |

## 4h — top cells by (positive rate − base), 4-bar, n≥100

Base up 47.73% (BULL/CONT-BULL) / base down 52.27% (BEAR/CONT-BEAR).
`pos1` = 1-bar positive rate. `z`/`p` = naive two-proportion z-test vs base
(illustrative only — see the multiple-testing note).

| ID | Pattern | Class | n | pos4 | diff | pos1 | split 70/30 | z | p |
|---|---|---|---|---|---|---|---|---|---|
| A13 | Tower Bottom | BULL | 814 | 55.18% | **+7.45pp** | 45.09% | 59.00 / 46.25 | 4.22 | 2.4e-05 |
| B20 | Ladder Bottom | BULL | 179 | 54.24% | **+6.51pp** | 38.51% | 58.06 / 45.28 | 1.73 | 0.083 |
| C22 | Downside Gap Three Methods | CONT-BEAR | 761 | 58.51% | **+6.24pp** | 45.63% | 57.79 / 60.18 | 3.42 | 6.2e-04 |
| C03 | Ladder Top | BEAR | 274 | 57.62% | **+5.35pp** | 48.90% | 58.51 / 55.56 | 1.76 | 0.079 |
| C05 | Three Stars in the South | BULL | 681 | 52.45% | +4.73pp | 50.30% | — | 2.45 | 0.014 |
| S14 | Three Inside Down | BEAR | 4,827 | 56.77% | +4.49pp | 49.85% | — | 6.21 | 5.3e-10 |
| C40 | Dark Cloud Cover — Deep | BEAR | 4,628 | 56.41% | +4.13pp | 52.47% | — | 5.61 | 2.1e-08 |
| C04 | Unique Three River Bottom | BULL | 2,004 | 51.84% | +4.11pp | 53.27% | — | 3.67 | 2.4e-04 |
| C23 | Bullish Tri-Star | BULL | 231 | 51.10% | +3.37pp | 53.39% | — | 1.02 | 0.31 |
| A16 | Deliberation (Stalled) | BEAR | 2,712 | 55.25% | +2.97pp | 53.20% | — | 3.09 | 0.002 |

### 4h — every ≥+5pp cell with split-sample and per-coin

- **A13 Tower Bottom** (n=814, +7.45pp): split **fades** — first70 59.00%,
  last30 46.25% (below base 47.73%). Per-coin n: BTC 8, ETH 7, BNB 2,
  top GNO 11 — all <100, no per-coin rate claim; the signal is diffuse.
- **B20 Ladder Bottom** (n=179, +6.51pp): split fades — 58.06% → 45.28%
  (below base). Per-coin n: BTC 2, ETH 3, BNB 1, top SUN 4.
- **C22 Downside Gap Three Methods** (n=761, +6.24pp): split **holds** —
  57.79% → 60.18%. Per-coin n: BTC 3, ETH 9, BNB 6, top FET 12.
- **C03 Ladder Top** (n=274, +5.35pp): split holds — 58.51% → 55.56%.
  Per-coin n: BTC 3, ETH 1, BNB 0, top JUP 7.

Note the near-misses just under the arbitrary +5pp line: S14 (+4.49pp,
n=4,827, p=5.3e-10), C40 (+4.13pp, n=4,628, p=2.1e-08), C04 (+4.11pp,
n=2,004). The line is a screen, not a cliff.

### 4h — bottom 10 (most negative)

| ID | Pattern | Class | n | pos4 | diff | z |
|---|---|---|---|---|---|---|
| C02 | Breakaway (bearish) | BEAR | 293 | 43.34% | −8.93pp | −3.06 |
| A05 | Black Marubozu | BEAR | 5,049 | 45.33% | −6.94pp | −9.56 |
| C24 | Bearish Tri-Star | BEAR | 198 | 46.91% | −5.37pp | −1.50 |
| C14 | Frypan Bottom | BULL | 245 | 43.15% | −4.57pp | −1.42 |
| B10 | Three Inside Up | BULL | 3,944 | 43.34% | −4.38pp | −5.48 |
| A09 | Upside Tasuki Gap | CONT-BULL | 8,951 | 43.47% | −4.25pp | −8.02 |
| A17 | Bearish Separating Lines | CONT-BEAR | 50,156 | 48.53% | −3.74pp | −16.69 |
| A20 | Falling Window | CONT-BEAR | 35,190 | 48.60% | −3.67pp | −13.71 |
| C27 | Two Black Gapping Candles | CONT-BEAR | 11,909 | 49.03% | −3.24pp | −7.05 |
| C13 | Dumpling Top | BEAR | 269 | 49.44% | −2.84pp | −0.93 |

The negative side is the stronger statistical story at 4h: continuation
patterns (Falling Window, Bearish Separating Lines, Two Black Gapping
Candles, Upside Tasuki Gap) systematically go the *wrong* way at the 4-bar
horizon with huge n — i.e. continuation fails, it does not merely vanish.
That is a description of the data, not a trade: fading them is a separate
claim that needs its own held-out test, fees, and slippage.

### 4h — NEUT patterns (P(up) 4-bar vs base 47.73%)

| ID | Pattern | n | P(up) 4-bar | P(down) 4-bar | P(up) 1-bar |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 113,685 | 47.78% | 52.22% | 48.70% |
| A03 | Spinning Top | 251,026 | 47.59% | 52.41% | 48.66% |
| C11 | Long-Legged Doji | 26,635 | 47.83% | 52.17% | 49.01% |
| C12 | Rickshaw Man | 33,896 | 47.63% | 52.37% | 48.90% |
| C29 | High-Wave Candle | 142,793 | 47.74% | 52.26% | 48.74% |

Doji-family patterns predict nothing at 4h: every P(up) is within 0.2pp of
base. 1-bar ≥+5pp: only **S05 Hanging Man** (+5.5pp, n=20,746).

### 4h — classic patterns for the record

B01 Bullish Engulfing n=77,341, pos4 46.76% (−0.97pp); S01 Bearish
Engulfing n=81,472, pos4 50.79% (−1.48pp vs base down 52.27%). Engulfing is
a coin flip at 4h. B06 Three White Soldiers n=53, S03 Three Black Crows
n=75 — still ~zero even with the v2 `<=` legs (binding constraint is the
triple-LONG + stepping + wick conditions, as patch_v2 found). C30 Long White
Line n=113,204, pos4 46.51% (−1.22pp); C31 Long Black Line n=116,716,
pos4 50.41% (−1.86pp) — degenerate as flagged in the definitions: a single
LONG candle fires on ~11% of all bars and sits at base.

## 12h — top cells by (positive rate − base), 4-bar, n≥100

Base up 46.47% (BULL/CONT-BULL) / base down 53.53% (BEAR/CONT-BEAR).

| ID | Pattern | Class | n | pos4 | diff | pos1 | split 70/30 | z | p |
|---|---|---|---|---|---|---|---|---|---|
| C22 | Downside Gap Three Methods | CONT-BEAR | 355 | 70.09% | **+16.56pp** | 50.99% | 73.17 / 62.86 | 6.22 | 5.0e-10 |
| C05 | Three Stars in the South | BULL | 271 | 61.99% | **+15.52pp** | 55.81% | 69.47 / 44.44 | 5.12 | 3.0e-07 |
| S02 | Bearish Belt Hold | BEAR | 2,541 | 63.16% | **+9.63pp** | 58.20% | 65.63 / 57.41 | 9.69 | 3.2e-22 |
| C06 | Three Stars in the North | BEAR | 219 | 61.93% | **+8.40pp** | 62.21% | 64.71 / 55.38 | 2.49 | 0.013 |
| A14 | Tower Top | BEAR | 284 | 61.92% | **+8.40pp** | 55.23% | 63.96 / 57.14 | 2.82 | 0.0048 |
| C13 | Dumpling Top | BEAR | 117 | 61.74% | **+8.21pp** | 52.17% | 60.00 / 65.71 | 1.77 | 0.077 |
| C20 | Closing Black Marubozu | BEAR | 601 | 61.27% | **+7.74pp** | 59.12% | 63.01 / 57.22 | 3.80 | 1.5e-04 |
| B08 | Dragonfly Doji | BULL | 927 | 53.80% | **+7.33pp** | 47.97% | 53.32 / 54.92 | 4.36 | 1.3e-05 |
| C34 | Black Hammer | BULL | 4,980 | 52.71% | **+6.24pp** | 52.12% | 53.33 / 51.28 | 8.79 | 1.5e-18 |
| C19 | Opening Black Marubozu | BEAR | 1,093 | 59.48% | **+5.96pp** | 55.82% | 60.79 / 56.44 | 3.94 | 8.3e-05 |
| S08 | Shooting Star | BEAR | 8,533 | 59.25% | **+5.72pp** | 56.35% | 58.18 / 61.74 | 10.55 | 5.2e-26 |

### 12h — every ≥+5pp cell, split-sample verdict

- **Holds in last-30%:** C22 (73.17→62.86), S02 (65.63→57.41, still above
  base 53.53%), C06 (64.71→55.38), A14 (63.96→57.14), C13 (60.00→65.71),
  C20 (63.01→57.22), B08 (53.32→54.92), C34 (53.33→51.28), C19
  (60.79→56.44), S08 (58.18→61.74, strengthens).
- **Collapses:** C05 Three Stars in the South (69.47→**44.44%**, below base
  46.47%) — its pooled +15.52pp is entirely a first-70% phenomenon. Do not
  carry C05 forward as an edge.
- **Per-coin:** for all 11 cells, BTC/ETH/BNB/top-coin n are all <100
  (largest: B08 top BTTC n=90 of 927; S02 top BTTC n=38 of 2,541; C34 top
  FIL n=42 of 4,980). No per-coin rate claim is possible; every 12h clear
  is diffuse across coins, not driven by one coin.

### 12h — bottom 10

| ID | Pattern | Class | n | pos4 | diff | z |
|---|---|---|---|---|---|---|
| C01 | Breakaway (bullish) | BULL | 116 | 34.48% | −11.99pp | −2.59 |
| C02 | Breakaway (bearish) | BEAR | 130 | 43.41% | −10.12pp | −2.30 |
| A20 | Falling Window | CONT-BEAR | 12,355 | 44.94% | −8.58pp | −19.07 |
| C27 | Two Black Gapping Candles | CONT-BEAR | 4,263 | 45.79% | −7.73pp | −10.09 |
| C35 | White Inverted Hammer | BULL | 5,001 | 42.99% | −3.48pp | −4.91 |
| A09 | Upside Tasuki Gap | CONT-BULL | 2,828 | 43.43% | −3.04pp | −3.24 |
| A10 | Downside Tasuki Gap | CONT-BEAR | 2,821 | 50.66% | −2.86pp | −3.04 |
| A22 | Thrusting Pattern | CONT-BEAR | 9,529 | 50.68% | −2.85pp | −5.56 |
| C37 | Bullish Engulfing — Long | BULL | 9,535 | 43.88% | −2.59pp | −5.05 |
| C07 | On-Neck Pattern | CONT-BEAR | 326 | 51.23% | −2.29pp | −0.83 |

C01 is the oddest cell in the whole run: at 12h it is *anti*-predictive at
4 bars (34.48%, −11.99pp) but *pro*-predictive at 1 bar (61.95%, +14.01pp,
the largest 1-bar clear on either timeframe). n=116 — small, and the flip
between horizons says "unstable", not "signal". 1-bar ≥+5pp at 12h (11
cells): C01 +14.01, C06 +10.15, C09 +8.12 (n=1,556), C05 +7.87, A21 +7.75
(n=2,494), C20 +7.06, S02 +6.14, C40 +5.74, S09 +5.68 (n=3,559), S17
+5.19, C14 +5.01.

### 12h — NEUT patterns (P(up) 4-bar vs base 46.47%)

| ID | Pattern | n | P(up) 4-bar | P(down) 4-bar | P(up) 1-bar |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 38,372 | 45.83% | 54.17% | 47.92% |
| A03 | Spinning Top | 84,762 | 46.24% | 53.76% | 47.75% |
| C11 | Long-Legged Doji | 8,629 | 47.13% | 52.87% | 47.61% |
| C12 | Rickshaw Man | 11,153 | 46.71% | 53.29% | 47.81% |
| C29 | High-Wave Candle | 48,266 | 45.97% | 54.03% | 47.84% |

Again at base (within 0.7pp). B01 n=25,707, pos4 44.96% (−1.51pp); S01
n=28,765, pos4 54.80% (+1.27pp). B06 n=14, S03 n=33. C30 n=35,031,
pos4 45.61% (−0.86pp); C31 n=38,786, pos4 51.58% (−1.95pp).

## Multiple testing — read this before quoting any cell

- **Cells screened here:** 200 pooled cells (100 patterns × 2 timeframes);
  the coordinator's full set is 600+ (× 6 timeframes). **15 clear +5pp**
  on the 4-bar primary (4 at 4h, 11 at 12h). Under a null of "no pattern
  beats base", ~200 cells × P(diff ≥ 5pp by chance) is not negligible, and
  the naive z p-values in the tables assume independent events — they are
  not: events are pooled across 200 coins that move together, and patterns
  overlap (one candle completes many patterns at once).
- **Bonferroni yardstick:** 0.05/200 = 2.5e-04 for my two timeframes;
  0.05/600 ≈ 8.3e-05 for the full set. Survivors on the naive z-test:
  4h A13 (p=2.4e-05); 12h C22 (5.0e-10), C05 (3.0e-07 — but its
  split-sample collapses), S02 (3.2e-22), B08 (1.3e-05), C34 (1.5e-18),
  S08 (5.2e-26). C19 (8.3e-05) sits exactly on the 600-cell line; C20
  (1.5e-04) does not survive it. B20/C03 (4h) and C06/A14/C13 (12h) do not
  survive Bonferroni at all (p 0.005–0.083) — they are +5pp screens, not
  significant findings.
- **Split-sample is the better filter here:** of the 15 clears, 3 fade
  below base in the last 30% (A13 4h, B20 4h, C05 12h). The ones that hold
  across both halves *and* clear Bonferroni are: **C22 (12h), S02
  (12h), B08 (12h), C34 (12h), S08 (12h)**. (The 4h C22 cell holds its
  split but misses Bonferroni at p=6.2e-04; the 4h A13 cell clears
  Bonferroni but fails its split.) Even those are in-sample
  pooled screens with no fees, no slippage, and no held-out test — the
  honest statement is "survived this screen", not "edge".
- **The negative side survives everything:** A17/A20/C27 at 4h and A20/C27
  at 12h are significantly *anti*-predictive with n in the thousands to
  tens of thousands (z −7 to −19). If the book wants one robust claim from
  these two timeframes, it is that textbook continuation patterns do not
  continue at 4h/12h horizons — they mildly reverse.

## Gaps — crypto market structure, not pattern failure

- `open[i] != close[i-1]` on 59.44% of 4h transitions and 59.04% of 12h
  transitions (594,133 / 196,605 bars). This is one-tick quantization
  dust, as phase 9 found (median |diff| = 0.0); it is the count the task
  asked for as `strict_gap_n`, reported per ADAPTED pattern in the JSONs.
- Literal strict gaps (open beyond the prior high/low): 5,885 bars at 4h
  (0.59%) and 662 at 12h (0.20%) — the "gaps are structurally ~absent in
  crypto" conclusion stands. All gap patterns therefore use their ADAPTED
  definitions, as contracted, and are labelled `adapted: true` in the JSONs.

## Validation performed

- **§7 subset/partition checks** (`worker_4h_12h_checks.json`): 12 of 13
  pass on both timeframes. The one failure is **n(C33)+n(C34) = n(B02)**:
  4h 27,541 vs 27,963 (diff 422); 12h 9,054 vs 9,153 (diff 99). Root cause
  verified by direct recount: the difference is *exactly* the count of
  flat candles (`C == O`, zero body) satisfying B02 — B02 as defined admits
  them (B=0, U=0, W>0), and they are neither white (C33) nor black (C34).
  BTTC contributes 90 of the 99 at 12h (low-price tick quantization: most
  of its 12h B02 completions are flat candles). The implementation follows
  the contract verbatim; the definitions file's "exact partition" claim is
  wrong for zero-body candles. No other check fails.
- **BTC cross-check vs phase 9** (`results_4h.json`, 24 coins,
  Sep 2024–Nov 2026): my BTC 4h counts are 1.16–1.26× phase 9 (B01 577 vs
  473, S01 613 vs 504, B02 193 vs 153, S05 126 vs 104, S08 128 vs 110, A01
  630 vs 516, B03 210 vs 168, S07 235 vs 189), consistent with the bar
  ratio 6,012/4,896 = 1.23 for the longer window.
- **Pooled aggregation re-derived** from the aux per-coin cells
  (reconstructing up/down counts from per-coin rates and re-pooling): all
  95 directional patterns × 2 TFs, **0 mismatches** in n or pos4; base
  rates re-derived exactly (4h 0.4773, 12h 0.4647). n≥100 masking verified
  (rates null iff n<100).
- **Split-sample spot-checks recomputed from raw data:** A13 4h
  (n=814, pos4 0.5518, split 0.5900/0.4625) and S02 12h (n=2,541, pos4
  0.6316, split 0.6563/0.5741) — both exact matches to the JSONs.
- **Zero-n patterns are definition-driven, not bugs:** B09/S11 (Abandoned
  Baby — the adapted gap legs plus LONG+DOJI+LONG stack never fires in
  999,694 bars), B14/B16/S16/A06 (Three Methods / Mat Hold — 5-candle
  inside-range + breakout stack), C26 (Side-by-Side White Lines bearish),
  A15 (12h only). The midpoint-recovery legs of C01/C02 and the "low
  holds" leg of C04 are the flagged uncertainties; C01 fires (4h n=213,
  12h n=116) and C04 fires often (4h n=2,004), so those thresholds are
  not the binding constraint — the zero-n patterns fail on their
  multi-candle stacks instead.

## Files

- `results_4h.json` — 100 patterns, pooled + per-coin (BTC/ETH/BNB/top),
  `strict_gap_n`, split-sample, base rates. (222,592 bytes)
- `results_12h.json` — same shape, 12h resampled from 1h. (215,127 bytes)
- `worker_4h_12h.py` — the worker (definitions implemented verbatim).
- `worker_4h_aux.json`, `worker_12h_aux.json` — unmasked rates, full
  per-coin cells for all 200 coins, per-pattern diffs.
- `worker_4h_12h_checks.json` — the 13 §7 subset/partition checks per TF.
- `summarise_4h_12h.py` — the summariser that produced every number in
  this file from the two result JSONs.
- `worker_4h_12h.log` — run log (200 coins × 2 TFs, all checks).
- Note: `results_1d.json` in this directory is another worker's file, not
  this run's.

## Bottom line for the coordinator

- 15 of 200 pooled 4-bar cells clear +5pp (4 at 4h, 11 at 12h); after the
  Bonferroni yardstick *and* the split-sample filter, the survivors are
  **C22, S02, B08, C34, S08 (all 12h)** — screen survivors, not
  edges, and all diffuse across coins (no per-coin n ≥ 100 anywhere among
  the clears).
- The most robust finding is negative: continuation patterns (A17, A20,
  C27, A09) are significantly anti-predictive at 4h/12h.
- Doji-family patterns (all 5 NEUT) sit within 0.7pp of base on both
  timeframes. Engulfing is a coin flip. Three White Soldiers / Three Black
  Crows essentially never fire. C30/C31 fire on ~11% of all bars at base,
  exactly as the definitions warned.
- One definition correction for the book: the C33+C34=B02 "exact partition"
  fails by exactly the flat-candle count (422 at 4h, 99 at 12h) because B02
  admits zero-body candles.
