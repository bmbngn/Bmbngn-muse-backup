# P1 results — 100 patterns (60 phase-9 + 40 new) on 15m and 1h, full-window coins only

**Worker:** P1 (timeframes 15m + 1h). **Window:** 2024-03-01 to 2026-11-27.
**Universe:** 200 FULL-COVERAGE coins only (124 old + 76 new, zero overlap).
**Contract:** `phase9/definitions.md` + `patch_v2.md` (Amendment v2, `<=` engulfing/open-inside-body legs)
+ `book-200coin-1000day/patterns/definitions-40new.md` (C01–C40). No ML.
Script: `patterns/work_p1/worker_p1.py` (60-pattern detector reused verbatim from census-validated
`phase9/worker_15m.py`; C01–C40 `detect40` copied verbatim from book `worker_pt1.py`; only the
data loader changed — it routes the old 124 to `research/data/` and the new 76 to
`book-200coin-fullwindow/data/`).

## Method (fixed, per contract)

- Outcome: **primary** sign of `C[i+4]-C[i]`; **secondary** sign of `C[i+1]-C[i]`. Ties count as neither
  (excluded from numerator and denominator). Positive per direction class: BULL/CONT-BULL = up,
  BEAR/CONT-BEAR = down, NEUT = report P(up)/P(down), no positive.
- Base rate: unconditional P(up) (or P(down) for BEAR) over the same forward window on the same
  timeframe/scope.
- **n≥100 rule for CLAIMS:** below 100 occurrences only n is reported, no rate. Raw counts are
  recorded for every cell regardless of n (see Schema note).
- Split-sample: first-70% / last-30% (by time, pooled) only where (positive − base) ≥ 5pp AND n≥100.
- Completion validity: a pattern completing at bar `i` counts only if `t[i]-t[i-20] == 20*step`
  (covers LONG med20, trend `C[i-1]` vs `C[i-6]`, 5-candle lookback); an outcome at horizon h counts
  only if `t[i+h]-t[i] == h*step`. Drops any completion/outcome crossing a time gap instead of
  fabricating bars.
- Gap patterns use the ADAPTED definitions. `strict_gap_n` = pooled count of bars where
  `open[i] != close[i-1]`; `strict_gap_literal_n` = pooled count of literal strict gaps
  (`open[i] > high[i-1]` or `open[i] < low[i-1]`). Both reported per gap pattern in the JSONs.

## Universe verification

- Task 124 == selection `recount-200.json` "full" list, **exact match, 0 discrepancies**; task 76 ==
  `fullwindow-76.json` "selected", **exact match, 0 discrepancies**; overlap 0. Asserted in code
  (`worker_p1.py` main) before running.
- Every coin's first 15m bar is 2024-03-01 00:00 UTC and last is 2026-11-27 23:45 UTC, **except AXL**:
  its Binance series genuinely starts 2024-03-01 11:30 UTC (15m; 11:00 on 1h) — 46 bars short at
  15m (96,146 vs 96,192), 11 short at 1h (24,037 vs 24,048), zero duplicates, no internal gap. The
  recount already records this first bar; AXL still passes the ≤2024-03-03 gate by 2+ days.
  Pooled bars: 15m **19,238,354** (nominal 19,238,400 − 46 AXL), 1h **4,809,589** (nominal 4,809,600 − 11 AXL).
- **Time gaps: none in either timeframe.** RED (partial, source hole 2025-03-06) is NOT in this
  universe, and no other coin has a gap. The contiguity rule therefore dropped nothing.
- **Validation:** before the full run, the P1 loader + detectors reproduced the book run's BTC
  per-coin cells EXACTLY (all 100 patterns × both TFs: n, ties, pos rates) and DEXE loaded from
  the new dir with full bars. (`work_p1/` validation script output.)

## 15m — summary

- Bars pooled: **19,238,354** across 200 coins (min 96,146 AXL, max 96,192). Base rates: P(up) 4-bar
  **0.4926** (n=19,237,554), 1-bar **0.4947** (n=19,238,154). Book (200 mixed incl. partials):
  0.4906 / 0.4934 — the full-window base is ~0.2pp higher.
- `open[i] != close[i-1]` mismatches pooled: **11,673,110** (60.7% of transitions). Literal strict gaps
  pooled: **1,378,869**. Same one-tick-dust story as the book run — the 'no gaps in crypto' conclusion stands.
- Rate-bearing 4-bar cells (n≥100, non-NEUT): **92** of 95. Cells clearing +5pp (4-bar): **3**.
  Cells clearing +5pp (1-bar): **4**. Patterns with n<100 (rate withheld, counts kept): 3
  (B14 n=61, A06 n=55, A15 n=99).

### 15m — top 10 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|
| S04 | Bearish Three-Line Strike | CONT-BEAR | 234 | 0.6093 | +10.19pp | 0.5397 | +3.44pp |
| C26 | Bearish Side-by-Side White Lines | CONT-BEAR | 158 | 0.6065 | +9.91pp | 0.5685 | +6.32pp |
| C05 | Three Stars in the South | BULL | 5,820 | 0.5431 | +5.05pp | 0.5797 | +8.50pp |
| C32 | Three Identical Crows | BEAR | 152 | 0.5556 | +4.82pp | 0.5118 | +0.65pp |
| A16 | Deliberation (Stalled) | BEAR | 33,090 | 0.5513 | +4.39pp | 0.5283 | +2.30pp |
| A11 | Homing Pigeon | BULL | 15,391 | 0.5295 | +3.69pp | 0.5244 | +2.97pp |
| C06 | Three Stars in the North | BEAR | 5,564 | 0.5442 | +3.68pp | 0.5603 | +5.50pp |
| C15 | Matching Low | BULL | 150,451 | 0.5281 | +3.55pp | 0.5340 | +3.93pp |
| C16 | Matching High | BEAR | 146,389 | 0.5409 | +3.35pp | 0.5436 | +3.83pp |
| B19 | Three-Line Strike (bullish) | CONT-BULL | 354 | 0.5260 | +3.34pp | 0.5647 | +7.00pp |

### 15m — bottom 5 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|---:|
| B09 | Bullish Abandoned Baby | BULL | 541 | 0.4137 | -7.90pp | 0.4368 | -5.79pp |
| A20 | Falling Window | CONT-BEAR | 598,542 | 0.4525 | -5.48pp | 0.4398 | -6.55pp |
| C27 | Two Black Gapping Candles | CONT-BEAR | 207,225 | 0.4548 | -5.26pp | 0.4491 | -5.62pp |
| A04 | White Marubozu | BULL | 866,209 | 0.4432 | -4.94pp | 0.4115 | -8.32pp |
| A05 | Black Marubozu | BEAR | 897,753 | 0.4593 | -4.81pp | 0.4207 | -8.46pp |

### 15m — NEUT patterns (P(up) / P(down), 4-bar)

| ID | Pattern | n | P(up) | P(down) | base P(up) |
|---|---|---:|---:|---:|---:|
| A01 | Doji (standard) | 2,383,371 | 0.4923 | 0.5077 | 0.4926 |
| A03 | Spinning Top | 4,564,662 | 0.4915 | 0.5085 | 0.4926 |
| C11 | Long-Legged Doji | 535,567 | 0.4920 | 0.5080 | 0.4926 |
| C12 | Rickshaw Man | 594,159 | 0.4918 | 0.5082 | 0.4926 |
| C29 | High-Wave Candle | 2,068,716 | 0.4925 | 0.5075 | 0.4926 |

### 15m — every ≥ +5pp cell (4-bar primary) with split-sample

- **S04 Bearish Three-Line Strike** (CONT-BEAR): n=234, pos 4-bar **0.6093** vs base 0.5074
  (**+10.19pp**), pos 1-bar 0.5397 (diff +3.44pp). Binomial z vs base ≈ 3.0 (n_non-tie=215,
  nominal p ≈ 0.003 two-sided, BEFORE any multiple-testing correction). Split-sample 4-bar:
  first-70% **0.6159**, last-30% **0.5938** — holds across the split, unlike in the book run.
  Per-coin: BTC n=1, ETH n=0, BNB n=0, top coin BNT n=7. Pooled n is spread thinly across coins.
- **C26 Bearish Side-by-Side White Lines** (CONT-BEAR): n=158, pos 4-bar **0.6065** vs base 0.5074
  (**+9.91pp**), pos 1-bar 0.5685 (diff +6.32pp). z ≈ 2.5 (n_non-tie=155, nominal p ≈ 0.013,
  BEFORE correction). Split: first-70% **0.5981**, last-30% **0.6250** — holds.
  Per-coin: BTC n=0, ETH n=0, BNB n=0, top coin GNO n=8.
- **C05 Three Stars in the South** (BULL): n=5,820, pos 4-bar **0.5431** vs base 0.4926
  (**+5.05pp**), pos 1-bar 0.5797 (diff +8.50pp). z ≈ 7.6 (n_non-tie=5,688, nominal p ≈ 3e-14,
  BEFORE correction). Split: first-70% **0.5493**, last-30% **0.5285** — fades.
  Per-coin: BTC n=42, ETH n=56, BNB n=49, top coin SUI n=59. No single coin carries it.

## 1h — summary

- Bars pooled: **4,809,589** across 200 coins (min 24,037 AXL, max 24,048). Base rates: P(up) 4-bar
  **0.4895** (n=4,808,789), 1-bar **0.4938** (n=4,809,389). Book: 0.4865 / 0.4913.
- `open[i] != close[i-1]` mismatches pooled: **2,907,378** (60.4% of transitions). Literal strict gaps
  pooled: **115,330**.
- Rate-bearing 4-bar cells (n≥100, non-NEUT): **84** of 95. Cells clearing +5pp (4-bar): **2**.
  Cells clearing +5pp (1-bar): **1**. Patterns with n<100: 11 (B09 n=31, B14 n=4, B16 n=54,
  B19 n=48, S04 n=49, S11 n=28, S16 n=67, A06 n=9, A15 n=24, C26 n=8, C32 n=34).

### 1h — top 10 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|---:|
| B21 | Meeting Lines | BULL | 144 | 0.5798 | +9.03pp | 0.4667 | -2.71pp |
| C28 | Bearish Meeting Lines | BEAR | 166 | 0.5725 | +6.20pp | 0.5462 | +4.00pp |
| C06 | Three Stars in the North | BEAR | 2,233 | 0.5533 | +4.28pp | 0.5289 | +2.27pp |
| C05 | Three Stars in the South | BULL | 2,562 | 0.5301 | +4.06pp | 0.5277 | +3.39pp |
| B15 | Concealing Baby Swallow | BULL | 446 | 0.5237 | +3.42pp | 0.5553 | +6.15pp |
| A16 | Deliberation (Stalled) | BEAR | 10,569 | 0.5359 | +2.55pp | 0.5484 | +4.21pp |
| C15 | Matching Low | BULL | 35,084 | 0.5129 | +2.34pp | 0.5186 | +2.48pp |
| B07 | Inverted Hammer | BULL | 133,379 | 0.5129 | +2.34pp | 0.5292 | +3.55pp |
| A18 | Stick Sandwich | BULL | 34,609 | 0.5112 | +2.17pp | 0.5111 | +1.73pp |
| S05 | Hanging Man | BEAR | 125,111 | 0.5321 | +2.16pp | 0.5417 | +3.55pp |

### 1h — bottom 5 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|---:|
| C13 | Dumpling Top | BEAR | 1,260 | 0.4381 | -7.24pp | 0.5432 | +3.70pp |
| C14 | Frypan Bottom | BULL | 1,263 | 0.4402 | -4.93pp | 0.4795 | -1.43pp |
| A20 | Falling Window | CONT-BEAR | 164,093 | 0.4668 | -4.37pp | 0.4378 | -6.84pp |
| A04 | White Marubozu | BULL | 73,245 | 0.4459 | -4.36pp | 0.4097 | -8.41pp |
| A19 | Rising Window | CONT-BULL | 149,262 | 0.4490 | -4.05pp | 0.4419 | -5.19pp |

### 1h — NEUT patterns (P(up) / P(down), 4-bar)

| ID | Pattern | n | P(up) | P(down) | base P(up) |
|---|---|---:|---:|---:|---:|
| A01 | Doji (standard) | 556,075 | 0.4886 | 0.5114 | 0.4895 |
| A03 | Spinning Top | 1,156,991 | 0.4874 | 0.5126 | 0.4895 |
| C11 | Long-Legged Doji | 129,089 | 0.4867 | 0.5133 | 0.4895 |
| C12 | Rickshaw Man | 153,500 | 0.4860 | 0.5140 | 0.4895 |
| C29 | High-Wave Candle | 631,369 | 0.4879 | 0.5121 | 0.4895 |

### 1h — every ≥ +5pp cell (4-bar primary) with split-sample

- **B21 Meeting Lines** (BULL): n=144, pos 4-bar **0.5798** vs base 0.4895 (**+9.03pp**),
  pos 1-bar 0.4667 (diff −2.71pp — the 1-bar sign FLIPS). z ≈ 2.0 (n_non-tie=119, nominal
  p ≈ 0.05, BEFORE correction). Split: first-70% **0.5862**, last-30% **0.5625** — holds.
  Per-coin: BTC n=0, ETH n=2, BNB n=0, top coin BTTC n=19. In the book run this pattern had
  n=75 on 1h (below the n=100 floor, no rate) — it is newly rate-bearing here, not a survivor.
- **C28 Bearish Meeting Lines** (BEAR): n=166, pos 4-bar **0.5725** vs base 0.5105
  (**+6.20pp**), pos 1-bar 0.5462 (diff +4.00pp). z ≈ 1.5 (n_non-tie=138, nominal p ≈ 0.14,
  BEFORE correction). Split: first-70% **0.5979**, last-30% **0.5122** — fades hard.
  Per-coin: BTC n=0, ETH n=0, BNB n=0, top coin BTTC n=16. Book run: n=75, no rate — same
  newly-rate-bearing status as B21.

## Comparison vs the book report (same cells, 200 mixed coins incl. partials)

### 15m — all three book clearers SURVIVE, and two strengthen

| ID | Pattern | Book diff (n) | Full-window diff (n) | Verdict |
|---|---|---:|---:|---|
| S04 | Bearish Three-Line Strike | +7.06pp (156) | +10.19pp (234) | SURVIVES, stronger; split now holds (61.6% → 59.4% vs book 60.6% → 52.2%) |
| C26 | Bearish Side-by-Side White Lines | +7.06pp (102) | +9.91pp (158) | SURVIVES, stronger; split holds (59.8% → 62.5%) |
| C05 | Three Stars in the South | +5.29pp (5,330) | +5.05pp (5,820) | SURVIVES, same rate; split still fades (54.9% → 52.9%) |
| B15 | Concealing Baby Swallow | +3.68pp (1,522) | +2.69pp (1,983) | Same direction, weaker |
| A16 | Deliberation (Stalled) | +3.67pp (28,908) | +4.39pp (33,090) | Same direction, slightly stronger |
| A11 | Homing Pigeon | +3.40pp (10,007) | +3.69pp (15,391) | Same direction, same size |
| C15 | Matching Low | +3.08pp (121,152) | +3.55pp (150,451) | Same direction, same size |
| C16 | Matching High | +3.00pp (114,382) | +3.35pp (146,389) | Same direction, same size |

No NEW 15m clearer appears: the three FW ≥+5pp cells are exactly the book's three.

### 1h — the book's top cell DIES; two new thin-n clearers appear

| ID | Pattern | Book diff (n) | Full-window diff (n) | Verdict |
|---|---|---:|---:|---|
| B06 | Three White Soldiers | +4.66pp (231) — book's #1 1h cell | +0.72pp (316) | DIES — collapses to base |
| C05 | Three Stars in the South | +3.73pp (2,238) | +4.06pp (2,562) | Same direction, same size (still below +5pp) |
| C06 | Three Stars in the North | +3.34pp (1,922) | +4.28pp (2,233) | Same direction, slightly stronger (still below +5pp) |
| A11 | Homing Pigeon | +2.90pp (1,258) | +1.92pp (2,051) | Same direction, weaker |
| C04 | Unique Three River Bottom | +2.27pp (6,751) | +1.44pp (7,725) | Same direction, weaker |
| C15 | Matching Low | +2.15pp (29,047) | +2.34pp (35,084) | Same direction, same size |
| B07 | Inverted Hammer | +2.13pp (109,504) | +2.34pp (133,379) | Same direction, same size |
| A18 | Stick Sandwich | +2.08pp (29,482) | +2.17pp (34,609) | Same direction, same size |
| B21 | Meeting Lines | no rate (n=75) | +9.03pp (144) | NEW clearer — thin n, 1-bar sign flips |
| C28 | Bearish Meeting Lines | no rate (n=75) | +6.20pp (166) | NEW clearer — thin n, split fades to 51.2% |

The book had ZERO ≥+5pp cells on 1h; the full-window set has two — both newly rate-bearing
because the full-window coins contribute more occurrences (book n=75 each), both with z ≤ 2.0
nominal and no per-coin support (top coin BTTC, n=19/16).

### What replicates, what does not

- **Replicates:** the mid-tier +2–4pp cluster is stable across universes on both TFs — A16, A11,
  C15, C16, C06, C05 all keep the same sign and roughly the same size as in the book. The
  anti-predictive side replicates too: A20 (−5.40pp → −5.48pp 15m; −4.40pp → −4.37pp 1h),
  C27 (−5.14pp → −5.26pp 15m), A04/A05 marubozu (both ≈ −4–5pp on both TFs), B09 (−12.22pp →
  −7.90pp 15m, still the worst cell). NEUT patterns sit at base on both TFs (within 0.11pp on 15m,
  0.35pp on 1h).
- **Does not replicate:** B06 on 1h (book's top cell, +4.66pp → +0.72pp). B21/C28 on 1h have no
  book rate to replicate against and fail their own cross-checks (B21's 1-bar flips negative;
  C28's split fades to 51.2%).
- **Strengthens but stays thin:** S04/C26 on 15m survive with HIGHER diffs and holding splits —
  the one genuine surprise in this run. They remain n=234/158 with max per-coin n=7/8, so this
  is a survived small-n signal, not a confirmed edge.

## Multiple testing — read this before claiming anything

- Cells tested for the +5pp claim: 100 patterns × 2 timeframes = **200** 4-bar cells (92
  rate-bearing on 15m, 84 on 1h after the n≥100 / non-NEUT filter; 176 rate-bearing cells in total).
- Cells clearing +5pp on the 4-bar primary: **5 of 200** (3 on 15m, 2 on 1h).
- Four of the five clearers sit at n=144–234, where the binomial standard error of a ~50–60%
  rate is ≈ 4–5pp — a +6–10pp reading there is ~1.5–2.5 standard errors, i.e. weak evidence
  before any multiple-testing correction, and across 176 noisy cells several such readings are
  expected by chance. Their splits hold for S04/C26/B21 but B21's 1-bar flips and C28's split fades.
- The one large-n clearer, **C05 Three Stars in the South (15m, n=5,820, +5.05pp, z≈7.6 nominal)**,
  is the same cell the book run flagged: it does NOT clear +5pp on 1h (+4.06pp, n=2,562) and its
  split fades (54.9% → 52.9%). A nominal z that survives a Bonferroni correction on paper still
  does not survive the cross-timeframe + split-sample check. **No edge is claimed from any single cell.**
- The stable +2–4pp mid-tier (C15/C16/A16/A11/C05/C06) is below the +5pp bar on every cell and was
  not tested against fees/slippage; it is a replication observation, not a trading signal.

## Files and schema note (for the downstream a–i aggregator)

- `results_15m.json`, `results_1h.json` — same shape as the book report's files (all book keys
  present, plus a top-level `universe` audit block). 100 patterns each; per-coin cells for BTC,
  ETH, BNB + top coin, as in the book.
- **Added (additive, book schema untouched):** every cell — global AND per-coin — now carries raw
  counts for any n: `up_count_4bar`, `down_count_4bar`, `up_count_1bar`, `down_count_1bar`,
  `positives_4bar`, `positives_1bar` (count in the pattern's direction; `null` for NEUT),
  `base_4bar`, `base_1bar` (direction-appropriate base rate as a fraction; per-coin cells use
  that coin's own base), and `pos_pct_4bar`, `pos_pct_1bar`, `base_pct_4bar`, `base_pct_1bar`
  (0–100 scale; `pos_pct_*` is `null` when n<100, per the claims rule, but the counts are always
  present — small-n cells are usable for Wilson CIs). Existing `pos_4bar`/`up_4bar`/etc. keep the
  book behaviour (`null` when n<100). `base_rates.per_coin` covers all 200 coins, as in the book.
- `work_p1/worker_p1.py` — the run script (copied from book `worker_pt1.py`, loader + count fields
  only). `work_p1/worker_p1.log` — full run log (400 coin lines, 0 gaps, 0 missing-bars lines).
  `work_p1/analysis_p1.txt` — the analysis output this report is drawn from.
