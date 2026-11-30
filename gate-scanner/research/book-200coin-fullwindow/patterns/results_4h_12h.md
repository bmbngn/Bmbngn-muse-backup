# Patterns on 4h + 12h — 100 patterns × 200 FULL-COVERAGE coins (P2)

Worker: P2 (timeframes 4h + 12h). Definitions: `phase9/definitions.md` +
`phase9/patch_v2.md` (amendment v2, `<=` engulfing/open-inside-body legs) +
`book-200coin-1000day/patterns/definitions-40new.md` (C01–C40). No definition
was changed, loosened, or improvised. Script:
`patterns/work_p2/worker_4h_12h_p2.py` — a copy of the book worker
`book-200coin-1000day/patterns/worker_4h_12h.py` with the pattern code
**unchanged** (all 100 definitions verbatim); only the universe, data roots,
loaders, and output schema differ (see Method). No ML was run.

## Method

- **Universe:** 200 full-coverage coins ONLY — 124 from the old set
  (`research/data/`) + 76 new (`research/book-200coin-fullwindow/data/`,
  `selection/fullwindow-76.json` field `selected`). No other coin was used;
  the 54 leftover dirs in `research/data/` were ignored, and RED (partial)
  is not in the universe.
- **Cross-check (task requirement):** the 124 in the task text vs
  `selection/fullwindow-76.md` §1 — **identical, zero discrepancies**
  (124/124, no additions, no omissions). The 76 and the 124 do not overlap.
- **Window:** 2024-03-01 → 2026-11-27 (open times in
  `[2024-03-01 00:00 UTC, 2026-11-28 00:00 UTC)`).
- **4h:** Binance klines loaded directly from native `_klines4h` zips.
- **12h:** loaded directly from the `_klines12h` resampled zips in both
  roots (NOT resampled on the fly from 1h). The download workers built
  them from 1h by timestamp bucket (00:00/12:00 UTC), keeping partial edge
  buckets — see the AXL note below.
- **Loader quirks (as specified):** timestamps ms Sep–Dec 2024, µs from Jan
  2025 (normalised ÷1000 when ≥1e14); dedupe on `open_time` (covers the
  HOT/AVAX/TLM 4h duplicate rows in the old root).
- **Outcome (fixed):** primary = sign of `C[i+4]−C[i]`; secondary = sign of
  `C[i+1]−C[i]`; ties count as neither. Positive = up for BULL/CONT-BULL,
  down for BEAR/CONT-BEAR; NEUT reports P(up)/P(down) separately, no
  "positive". Base rate = unconditional P(up) (P(down) for BEAR) over the
  same forward window on the same timeframe/scope.
- **Hole rule:** an outcome counts only if its forward window is contiguous
  in time (`t[i+k]−t[i] == k·step`). **Zero non-step transitions in either
  timeframe** (RED's 2025-03-06 hole is not in this universe) — every
  pattern occurrence has an outcome except the last 4/1 bars of each series.
- **n≥100 rule:** applies to CLAIMS in this report only (ranked lists show
  rates only for n≥100; per-coin cells show n only, except the two per-coin
  cells with n≥100 named in §"Per-coin"). The JSONs record raw counts AND
  rates for ALL cells regardless of n (see Schema note).
- **Split-sample:** for (positive − base) ≥ 5pp AND n≥100, first-70% /
  last-30% positive rates by completion time (pooled events sorted by time).
- **`strict_gap_n`:** count of bars where `open[i] != close[i-1]`, pooled
  over the 200 coins, reported for gap/ADAPTED patterns. Literal strict gaps
  (open beyond the prior high/low) are reported separately — see §"Gaps".
- **Per-coin sub-table:** each pattern's JSON entry carries BTC, ETH, BNB
  plus its top coin (highest pooled `n` across the 200). Full per-coin cells
  for all 200 coins are in `worker_{tf}_aux.json` (`per_coin_cells_raw`).

## Schema note (deviation from the book files, required by the task)

`results_4h.json` / `results_12h.json` match the book files' shape, PLUS
raw counts in every global and per-coin cell: `positives_4bar` /
`positives_1bar` (counts of positive outcomes), `up_count_4bar` /
`down_count_4bar` / `up_count_1bar` / `down_count_1bar`,
`base_4bar` / `base_1bar` (comparable base as a fraction) and
`base_pct_4bar` / `base_pct_1bar` (same, in percent). `base_rates` also
carries raw up/down counts (global + per-coin). One deliberate deviation:
**rates are NOT nulled below n=100** in these files (the book worker nulled
them) — the downstream a–i aggregator needs small-n cells with their counts
to compute Wilson CIs. The n≥100 rule is enforced in this report's claims,
not by hiding numbers in the JSON. Each result file also records
`universe`, `coins_old124`, and `coins_new76`.

## Coverage

| | 4h | 12h |
|---|---|---|
| Total bars (200 coins) | 1,202,398 | 400,800 |
| Bars/coin (full-history) | 6,012 (except AXL 6,010) | 2,004 |
| Base rate P(up), 4-bar / 1-bar | 48.02% / 48.96% | 46.73% / 48.38% |
| `open != prev close` bars (strict_gap_n) | 726,060 (60.4% of transitions) | 239,854 (59.8%) |
| Literal gaps (open beyond prior H/L) | 8,610 (0.72%) | 958 (0.24%) |
| Non-step transitions (holes) | 0 | 0 |
| Directional cells with n≥100 (of 95) | 79 | 76 |
| Cells clearing +5pp, 4-bar, n≥100 | **5** | **13** |
| Cells clearing +5pp, 1-bar, n≥100 | 2 | 9 |
| Zero-n patterns | B09, B14, S11, C26 | B09, B14, B16, S11, A06, C26 |
| Patterns with n<100 | 16 | 19 |

**AXL note (the only data anomaly).** AXL's history starts 2024-03-01
11:00 UTC (15m/1h first bar), so its opening bars are ragged across TFs:
native 4h starts 08:00 (6,010 bars, not 6,012 — the first two 4h bars are
absent from the native zips), and its first 12h bucket (2024-03-01 00:00)
is partial — it holds a single 1h bar (11:00). The download resample keeps
partial edge buckets, so direct 12h gives AXL 2,004 bars, while the book
worker's on-the-fly resample (complete buckets only) gave 2,003. One bar in
400,800, at index 0; no pattern can complete before index 20 (LONG needs
20 prior bars), so this changes no pattern count beyond history. Every
other coin is exactly 6,012 / 2,004 bars with no gaps.

**Base-rate shift vs the book.** P2 bases run ~0.3pp higher than the
book's (4h up4 48.02% vs 47.73%; 12h 46.73% vs 46.47%). Full-window coins
are the older, larger coins; the partial (later-listed) coins in the book
universe drifted down slightly more. Small, but it is why the same
positive rate can clear +5pp in one universe and not the other.

## HEADLINE — C22 12h: the pooled rate survives, the split-sample does not

The book's #1 cell was **C22 Downside Gap Three Methods at 12h: 70.09%,
n=355, +16.56pp** vs base. On full-window coins only:

| | n | positives (down) | pos 4-bar | base (down) | diff | split first70 → last30 |
|---|---|---|---|---|---|---|
| Book (200 mixed coins) | 355 | 246 | 70.09% | 53.53% | +16.56pp | 73.17% → 62.86% (held) |
| **P2 (200 full-window)** | **457** | **314** | **69.32%** | **53.27%** | **+16.05pp** | **77.29% → 50.74% (collapses)** |

The pooled rate is essentially unchanged (69.32% vs 70.09%, +102 events
from the fuller window) — but the time-split reverses the book's verdict.
In the book the edge held into the last 30% (62.86%, still 9.3pp above
base); here the last 30% is **50.74%, below the 53.27% base**. On
full-coverage coins the C22 12h edge is entirely a first-70% phenomenon.
Per-coin n are all tiny (BTC 3, ETH 4, BNB 4, top SHIB 8) — no per-coin
rate claim is possible; the signal is diffuse across coins, not driven by
one coin. Verdict: **C22 12h survives as a pooled number and dies as a
stable-through-time edge.** Do not carry it forward without a genuinely
held-out test. (At 4h C22 is unremarkable either way: 57.46%, n=958,
+5.48pp, split 57.40% → 57.60% — holds, but far weaker.)

## 4h — top cells by (positive rate − base), 4-bar, n≥100

Base up 48.02% (BULL/CONT-BULL) / base down 51.98% (BEAR/CONT-BEAR).
`pos1` = 1-bar positive rate. `z`/`p` = naive two-proportion z-test vs base
(illustrative only — see the multiple-testing note).

| ID | Pattern | Class | n | pos4 | diff | pos1 | split 70/30 | z | p |
|---|---|---|---|---|---|---|---|---|---|
| B20 | Ladder Bottom | BULL | 241 | 60.34% | **+12.32pp** | 38.72% | 67.47 / 43.66 | 3.80 | 1.5e-04 |
| C03 | Ladder Top | BEAR | 327 | 58.51% | **+6.53pp** | 46.60% | 57.96 / 59.79 | 2.35 | 0.019 |
| A13 | Tower Bottom | BULL | 988 | 54.39% | **+6.37pp** | 44.48% | 60.18 / 40.89 | 3.97 | 7.2e-05 |
| C05 | Three Stars in the South | BULL | 881 | 53.90% | **+5.88pp** | 53.36% | 55.57 / 50.00 | 3.48 | 5.1e-04 |
| C22 | Downside Gap Three Methods | CONT-BEAR | 958 | 57.46% | **+5.48pp** | 46.35% | 57.40 / 57.60 | 3.37 | 7.5e-04 |
| A11 | Homing Pigeon | BULL | 238 | 52.77% | +4.75pp | 53.62% | — | 1.46 | 0.14 |
| S14 | Three Inside Down | BEAR | 5,544 | 56.53% | +4.54pp | 49.06% | — | 6.73 | 1.7e-11 |
| C40 | Dark Cloud Cover — Deep | BEAR | 5,392 | 56.06% | +4.08pp | 51.07% | — | 5.96 | 2.5e-09 |
| C04 | Unique Three River Bottom | BULL | 2,415 | 51.97% | +3.95pp | 53.58% | — | 3.87 | 1.1e-04 |
| A21 | Bullish Doji Star | BULL | 8,893 | 51.64% | +3.62pp | 48.75% | — | 6.79 | 1.1e-11 |

### 4h — every ≥+5pp cell, split-sample verdict

- **B20 Ladder Bottom** (n=241, +12.32pp — the strongest 4h cell): split
  **collapses** — 67.47% → 43.66% (below base). Small n, and the 1-bar rate
  is 38.72% (−10.24pp): the pattern points up at 4 bars and down at 1 bar.
  Unstable, not an edge.
- **C03 Ladder Top** (n=327, +6.53pp): split holds — 57.96% → 59.79%.
  Per-coin n: BTC 3, ETH 1, BNB 0, top JUP 7.
- **A13 Tower Bottom** (n=988, +6.37pp): split **collapses** — 60.18% →
  40.89% (below base). Same story as in the book (59.00% → 46.25%).
- **C05 Three Stars in the South** (n=881, +5.88pp): split holds, weakly —
  55.57% → 50.00% (still above base 48.02%).
- **C22 Downside Gap Three Methods** (n=958, +5.48pp): split holds —
  57.40% → 57.60%. The only 4h clearer whose split is flat rather than
  fading or collapsing.

Note the near-misses just under the +5pp line: S14 (+4.54pp, n=5,544,
p=1.7e-11), C40 (+4.08pp, n=5,392), C04 (+3.95pp, n=2,415). The line is a
screen, not a cliff — but none of them clears it.

### 4h — bottom 10 (most negative)

| ID | Pattern | Class | n | pos4 | diff | z |
|---|---|---|---|---|---|---|
| C02 | Breakaway (bearish) | BEAR | 326 | 41.54% | −10.45pp | −3.77 |
| C14 | Frypan Bottom | BULL | 282 | 39.86% | −8.16pp | −2.71 |
| A05 | Black Marubozu | BEAR | 6,735 | 44.94% | −7.04pp | −11.22 |
| B10 | Three Inside Up | BULL | 4,885 | 42.81% | −5.20pp | −7.24 |
| A09 | Upside Tasuki Gap | CONT-BULL | 10,087 | 43.94% | −4.07pp | −8.15 |
| A17 | Bearish Separating Lines | CONT-BEAR | 59,153 | 48.29% | −3.69pp | −17.88 |
| C27 | Two Black Gapping Candles | CONT-BEAR | 14,176 | 48.43% | −3.55pp | −8.41 |
| A20 | Falling Window | CONT-BEAR | 43,096 | 48.55% | −3.43pp | −14.18 |
| C19 | Opening Black Marubozu | BEAR | 4,827 | 49.19% | −2.79pp | −3.86 |
| B17 | Bullish Separating Lines | CONT-BULL | 52,137 | 45.29% | −2.73pp | −12.41 |

The negative side is again the stronger statistical story at 4h:
continuation patterns (Falling Window, Bearish Separating Lines, Two Black
Gapping Candles, Upside Tasuki Gap) systematically go the *wrong* way at
the 4-bar horizon with huge n. That is a description of the data, not a
trade: fading them is a separate claim that needs its own held-out test,
fees, and slippage.

### 4h — NEUT patterns (P(up) 4-bar vs base 48.02%)

| ID | Pattern | n | P(up) 4-bar | P(down) 4-bar | P(up) 1-bar |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 138,283 | 48.19% | 51.81% | 48.95% |
| A03 | Spinning Top | 304,114 | 47.94% | 52.06% | 49.03% |
| C11 | Long-Legged Doji | 32,515 | 48.10% | 51.90% | 49.25% |
| C12 | Rickshaw Man | 40,962 | 47.88% | 52.12% | 49.27% |
| C29 | High-Wave Candle | 173,178 | 48.12% | 51.88% | 49.12% |

Doji-family patterns predict nothing at 4h: every P(up) is within 0.2pp of
base. 1-bar ≥+5pp at 4h (2 cells): S05 Hanging Man (+5.80pp, n=26,080),
C23 Bullish Tri-Star (+5.76pp, n=266).

### 4h — classic patterns for the record

B01 Bullish Engulfing n=90,917, pos4 47.00% (−1.02pp); S01 Bearish
Engulfing n=96,000, pos4 50.34% (−1.64pp vs base down 51.98%). Engulfing
is a coin flip at 4h. B06 Three White Soldiers n=63, S03 Three Black Crows
n=80 — still ~zero even with the v2 `<=` legs. C30 Long White Line
n=134,700, pos4 46.53% (−1.49pp); C31 Long Black Line n=142,911, pos4
50.22% (−1.76pp) — degenerate as flagged in the definitions: a single LONG
candle fires on ~11% of all bars and sits at base.

## 12h — top cells by (positive rate − base), 4-bar, n≥100

Base up 46.73% (BULL/CONT-BULL) / base down 53.27% (BEAR/CONT-BEAR).

| ID | Pattern | Class | n | pos4 | diff | pos1 | split 70/30 | z | p |
|---|---|---|---|---|---|---|---|---|---|
| C22 | Downside Gap Three Methods | CONT-BEAR | 457 | 69.32% | **+16.05pp** | 46.78% | 77.29 / 50.74 | 6.85 | 7.6e-12 |
| C05 | Three Stars in the South | BULL | 324 | 61.61% | **+14.88pp** | 58.62% | 67.70 / 47.42 | 5.36 | 8.4e-08 |
| C13 | Dumpling Top | BEAR | 134 | 62.88% | **+9.61pp** | 54.89% | 65.22 / 57.50 | 2.21 | 0.027 |
| S02 | Bearish Belt Hold | BEAR | 3,074 | 62.82% | **+9.55pp** | 57.88% | 64.92 / 57.92 | 10.57 | 4e-26 |
| A14 | Tower Top | BEAR | 333 | 61.82% | **+8.55pp** | 55.21% | 61.90 / 61.62 | 3.11 | 0.0019 |
| C34 | Black Hammer | BULL | 6,117 | 53.59% | **+6.85pp** | 52.02% | 54.50 / 51.46 | 10.70 | 1e-26 |
| C20 | Closing Black Marubozu | BEAR | 720 | 60.08% | **+6.82pp** | 57.77% | 63.42 / 52.31 | 3.66 | 2.5e-04 |
| B08 | Dragonfly Doji | BULL | 1,163 | 53.40% | **+6.67pp** | 47.32% | 54.28 / 51.34 | 4.47 | 7.9e-06 |
| B20 | Ladder Bottom | BULL | 102 | 52.94% | **+6.21pp** | 47.00% | 47.89 / 64.52 | 1.26 | 0.21 |
| C06 | Three Stars in the North | BEAR | 249 | 59.27% | **+6.01pp** | 60.98% | 60.92 / 55.41 | 1.90 | 0.058 |
| A05 | Black Marubozu | BEAR | 1,187 | 58.94% | **+5.67pp** | 46.94% | 63.59 / 48.08 | 3.82 | 1.3e-04 |
| A02 | Gravestone Doji | BEAR | 1,231 | 58.85% | **+5.58pp** | 49.20% | 57.48 / 62.05 | 3.88 | 1.0e-04 |
| S08 | Shooting Star | BEAR | 10,506 | 58.43% | **+5.16pp** | 54.61% | 57.37 / 60.91 | 10.55 | 5e-26 |

### 12h — every ≥+5pp cell, split-sample verdict

" holds" = last-30% still above the comparable base (BULL 46.73% /
BEAR 53.27%).

- **Holds:** S02 (64.92→57.92), A14 (61.90→61.62, flat), C34 (54.50→
  51.46), B08 (54.28→51.34), C06 (60.92→55.41), A02 (57.48→62.05,
  strengthens), S08 (57.37→60.91, strengthens), C13 (65.22→57.50),
  B20 (47.89→64.52, strengthens — but n=102, z=1.26, not significant).
- **Fades to ~base:** C05 (67.70→47.42, just 0.69pp above base — in the
  book it fell below base, 69.47→44.44; same shape, marginally less bad).
- **Collapses below base:** C22 (77.29→50.74, see Headline), C20
  (63.42→52.31, just below base 53.27%), A05 (63.59→48.08).
- **Per-coin:** for all 13 cells, BTC/ETH/BNB/top-coin n are all <100
  except two: A05 top coin BTTC n=166, pos4 **29.17%** — strongly
  *anti*-predictive on one coin inside a pooled +5.67pp clear; and S08
  top coin RAD n=102, pos4 51.02% (below base). No per-coin rate claim is
  possible for the rest; every 12h clear is diffuse across coins.

### 12h — bottom 10

| ID | Pattern | Class | n | pos4 | diff | z |
|---|---|---|---|---|---|---|
| C02 | Breakaway (bearish) | BEAR | 164 | 38.04% | −15.23pp | −3.90 |
| C01 | Breakaway (bullish) | BULL | 152 | 31.58% | −15.15pp | −3.74 |
| A20 | Falling Window | CONT-BEAR | 15,409 | 44.19% | −9.07pp | −22.50 |
| C27 | Two Black Gapping Candles | CONT-BEAR | 5,127 | 44.25% | −9.02pp | −12.90 |
| C35 | White Inverted Hammer | BULL | 6,094 | 41.77% | −4.96pp | −7.72 |
| A09 | Upside Tasuki Gap | CONT-BULL | 3,123 | 41.94% | −4.79pp | −5.35 |
| A22 | Thrusting Pattern | CONT-BEAR | 11,912 | 49.84% | −3.43pp | −7.47 |
| A10 | Downside Tasuki Gap | CONT-BEAR | 3,472 | 49.99% | −3.28pp | −3.86 |
| B07 | Inverted Hammer | BULL | 10,549 | 43.71% | −3.02pp | −6.18 |
| B10 | Three Inside Up | BULL | 1,574 | 43.86% | −2.87pp | −2.27 |

**C01 is again the oddest cell in the run:** at 12h it is *anti*-predictive
at 4 bars (31.58%, −15.15pp) but *pro*-predictive at 1 bar (57.72%,
+9.34pp) — the same flip the book found (34.48% / 61.95%). n=152, and the
flip between horizons says "unstable", not "signal". C02 is
anti-predictive at both horizons (−15.23pp 4-bar, −11.74pp 1-bar).

### 12h — NEUT patterns (P(up) 4-bar vs base 46.73%)

| ID | Pattern | n | P(up) 4-bar | P(down) 4-bar | P(up) 1-bar |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 46,553 | 45.91% | 54.09% | 48.06% |
| A03 | Spinning Top | 102,754 | 46.50% | 53.50% | 48.20% |
| C11 | Long-Legged Doji | 10,373 | 48.01% | 51.99% | 49.01% |
| C12 | Rickshaw Man | 13,381 | 47.52% | 52.48% | 48.67% |
| C29 | High-Wave Candle | 58,626 | 46.23% | 53.77% | 48.17% |

Doji-family patterns predict nothing at 12h either (all P(up) within
1.3pp of base). 1-bar ≥+5pp at 12h (9 cells): C05 +10.24, C06 +9.35,
C01 +9.34, A21 +8.14, C09 +7.51, S02 +6.26, C20 +6.15, S09 +5.98,
C14 +5.37.

## Comparison vs the book report — which top cells survive on full-window coins only

Book cells: `research/book-200coin-1000day/ranked-patterns.json` +
`patterns/results_4h.json`, `results_12h.json` (200 mixed coins: 124
full + 76 partial). "Survives" = pooled diff still ≥+5pp at n≥100 on the
full-window 200.

### 4h — 4 of 4 book top cells survive

| ID | Pattern | Book pos / diff | P2 pos / diff | Verdict |
|---|---|---|---|---|
| A13 | Tower Bottom | 55.18% / +7.45pp (n=814) | 54.39% / +6.37pp (n=988) | Survives pooled; split collapses in both |
| B20 | Ladder Bottom | 54.24% / +6.51pp (n=179) | 60.34% / +12.32pp (n=241) | Survives, strengthens pooled; split collapses |
| C22 | Downside Gap Three Methods | 58.51% / +6.24pp (n=761) | 57.46% / +5.48pp (n=958) | Survives; split holds |
| C03 | Ladder Top | 57.62% / +5.35pp (n=274) | 58.51% / +6.53pp (n=327) | Survives; split holds |

New clearer at 4h: C05 Three Stars in the South (+4.73pp book → +5.88pp
P2, n=881). No 4h book top cell dies.

### 12h — 10 of 11 book top cells survive

| ID | Pattern | Book pos / diff | P2 pos / diff | Verdict |
|---|---|---|---|---|
| C22 | Downside Gap Three Methods | 70.09% / +16.56pp (n=355) | 69.32% / +16.05pp (n=457) | Survives pooled; **split dies** (see Headline) |
| C05 | Three Stars in the South | 61.99% / +15.52pp (n=271) | 61.61% / +14.88pp (n=324) | Survives pooled; split fades to ~base in both |
| S02 | Bearish Belt Hold | 63.16% / +9.63pp (n=2,541) | 62.82% / +9.55pp (n=3,074) | Survives; split holds |
| C06 | Three Stars in the North | 61.93% / +8.40pp (n=219) | 59.27% / +6.01pp (n=249) | Survives; split holds |
| A14 | Tower Top | 61.92% / +8.40pp (n=284) | 61.82% / +8.55pp (n=333) | Survives; split flat-holds |
| C13 | Dumpling Top | 61.74% / +8.21pp (n=117) | 62.88% / +9.61pp (n=134) | Survives; split holds |
| C20 | Closing Black Marubozu | 61.27% / +7.74pp (n=601) | 60.08% / +6.82pp (n=720) | Survives pooled; split dips below base |
| B08 | Dragonfly Doji | 53.80% / +7.33pp (n=927) | 53.40% / +6.67pp (n=1,163) | Survives; split holds |
| C34 | Black Hammer | 52.71% / +6.24pp (n=4,980) | 53.59% / +6.85pp (n=6,117) | Survives; split holds |
| C19 | Opening Black Marubozu | 59.48% / +5.96pp (n=1,093) | 57.84% / +4.57pp (n=1,257) | **Dies** — falls below the +5pp line |
| S08 | Shooting Star | 59.25% / +5.72pp (n=8,533) | 58.43% / +5.16pp (n=10,506) | Survives; split strengthens |

New clearers at 12h: B20 Ladder Bottom (+6.21pp, n=102, not significant),
A02 Gravestone Doji (+5.58pp, book +4.59pp), A05 Black Marubozu (+5.67pp,
book +3.95pp).

### The joint screen (pooled ≥+5pp AND naive-Bonferroni AND split holds)

Naive per-TF Bonferroni bar: p < 0.05/100 = 5e-4. The z/p values are
illustrative only (overlapping forward windows, coins pooled, 200 cells
tested) — but as a screen they are informative:

- **4h: no cell passes all three.** B20 and A13 pass Bonferroni but their
  splits collapse below base; C03, C05, C22 hold their splits but fail
  Bonferroni (C05 p=5.1e-4 is a hair above the bar).
- **12h: five cells pass all three** — S02, C34, B08, A02, S08 (and C20
  passes Bonferroni but its last-30% dips just below base, so it does not).
  The five are the honest carry-forwards from this round, and even they are
  in-sample pooled rates with no fee/slippage accounting: S02 62.82%
  (n=3,074), C34 53.59% (n=6,117), B08 53.40% (n=1,163), A02 58.85%
  (n=1,231), S08 58.43% (n=10,506). A14 and C13 hold their splits but fail
  Bonferroni; C22 and C05 pass Bonferroni but fail the split.

Bottom line of the comparison: **restricting to full-window coins changes
almost nothing pooled** (10/11 at 12h and 4/4 at 4h survive; rates move by
≤2pp) — the book's top cells were not artefacts of the partial coins.
What changes is the **time-stability** verdict for the two biggest cells:
C22 12h and C05 12h both lose their last-30% on full-window coins.

## Gaps (structural check)

- `open[i] != close[i-1]` on 60.4% (4h) / 59.8% (12h) of transitions —
  same one-tick dust as the book (~59%). Median |diff| is one tick; the
  "gaps ~absent in crypto" conclusion stands.
- Literal strict gaps (open beyond the prior high/low): 8,610 bars at 4h
  (0.72%), 958 at 12h (0.24%) — all ≤1 tick in the book's measurement, and
  the same order here. All ADAPTED gap patterns are therefore scored on
  their adapted definitions, as in the book.

## Validation checks (definitions-40new §7 subset/partition checks)

25 of 26 checks pass on both timeframes. The one failure is pre-existing
and identical in the book run:

- **FAIL (both TFs, also FAIL in the book):**
  `n(C33)+n(C34) = n(B02)` — 4h: 15,773+18,257=34,030 vs B02 34,643
  (shortfall 613); 12h: 5,173+6,117=11,290 vs 11,403 (shortfall 113).
  Root cause verified by direct recount at 12h: the shortfall is **exactly
  the 113 zero-body (C==O) B02 candles** — a hammer-shaped candle with no
  body and no upper wick satisfies B02 (SMALL, W≥2·eps, U≤B=0) but is
  neither white (C33 needs C>O) nor black (C34 needs C<O). The definition
  file's "exact partition" premise overlooks the C==O case; the code
  implements the definitions as written. The book run fails the same check
  with the same signature (4h shortfall 422, 12h 101). Not a P2
  implementation error — the partition claim needs a C==O carve-out.
- All other checks pass on both TFs, including `n(C08) ≤ n(A22)`,
  `n(C09) ≤ n(B05)`, `n(C10) ≤ n(S09)`, `n(C11)/n(C12) ≤ n(A01)`,
  `n(C13) ≤ n(A14)`, `n(C14) ≤ n(A13)`, `n(C29) ≤ n(A03)`,
  `n(C37) ≤ n(B01)`, `n(C38) ≤ n(S01)`, `n(C39) ≤ n(B04)`,
  `n(C40) ≤ n(S17)`.

## Other notes

- Zero-n patterns: B09, B14, S11, C26 never fire at either TF (same as the
  book, except B16 fires once at 4h here, n=1, vs zero in the book; and
  A15 fires once at 12h, n=1, vs zero in the book). B06/S03 remain ~zero
  (4h: 62/78; 12h: see JSONs).
- Per-coin coverage: for every ≥+5pp cell, BTC/ETH/BNB/top-coin n are all
  <100 except A05/BTTC (n=166, 29.17% — anti-predictive) and S08/RAD
  (n=102, 51.02%) at 12h. Every pooled clear is diffuse across coins.
- Multiple-testing note: 200 pattern×TF cells were scored (95 directional
  per TF with n≥100 at 4h/12h: 79/76). Naive p-values ignore overlapping
  forward windows and cross-coin correlation; the Bonferroni screen above
  is a rough guard, not a proof. Nothing here is a trade: no fees,
  slippage, or held-out test.
- Files were written while sibling workers P1/P3 were writing their own
  outputs into the same `patterns/` directory (`results_1d.json`,
  `results_3d.json`, `work_p1/`, `work_p3/`); P2 touched only its own
  files listed below.

## Files

- `research/book-200coin-fullwindow/patterns/results_4h.json`
- `research/book-200coin-fullwindow/patterns/results_12h.json`
- `research/book-200coin-fullwindow/patterns/results_4h_12h.md` (this report)
- `research/book-200coin-fullwindow/patterns/worker_4h_aux.json`
  (full per-coin raw cells, 4h)
- `research/book-200coin-fullwindow/patterns/worker_12h_aux.json`
  (full per-coin raw cells, 12h)
- `research/book-200coin-fullwindow/patterns/worker_4h_12h_checks.json`
  (subset/partition checks, both TFs)
- `research/book-200coin-fullwindow/patterns/work_p2/worker_4h_12h_p2.py`
  (worker script — copy of the book worker, pattern code unchanged)
- `research/book-200coin-fullwindow/patterns/work_p2/check_data.py`,
  `data_check.json` (universe/data verification)
- `research/book-200coin-fullwindow/patterns/work_p2/summarise_4h_12h_p2.py`,
  `summary_4h_12h.txt` (summary + book comparison)
- `research/book-200coin-fullwindow/patterns/work_p2/worker_4h_12h_p2.log`
  (run log)
