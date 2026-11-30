# Phase 9 worker — 15m timeframe

Script: `worker_15m.py` (definitions.md + Amendment v2 §2a implemented exactly).
Outputs: `results_15m.json` (schema §5 + extra `gap_check` top-level object),
this file. Window: **2024-09-16 → 2026-11-25** (see window note below).
All 60 patterns × 24 coins × 2 scopes (global pooled + per-coin).

## Bar counts per coin

| coin | bars | first bar (UTC) | last bar (UTC) |
|---|---|---|---|
| BTC, ETH, BNB, PEPE, SOL, LINK | 76,896 each | 2024-09-16 00:00 | 2026-11-25 23:45 |
| TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ | 76,992 each | 2024-09-16 00:00 | 2026-11-26 23:45 |

Total 1,847,232 bars. Note: 18 coins have one extra day of data (through
Nov 26) vs the 6 majors (through Nov 25) — the source zips simply end a day
later for those coins. One extra day in 801 has no material effect on rates.

**Window note.** definitions.md §5 schema says 2024-09-01, but §4's census
is defined on 76,896 BTC bars. `trigger.py` (the cited census source) has
`START = 2024-09-16`, and slicing from Sep 16 gives exactly 76,896 bars and
reproduces the census counts to ≤0.13% (see validation). The coordinator's
§2a note frames the census window as "the first 76,896 bars (ends
~2026-11-10)"; both framings are 76,896 bars and both pass the ±2% gate.
This worker used the Sep-16 start because it is what the cited source code
actually does. Per-coin `first_ts_ms`/`last_ts_ms` are in the JSON.

## open == prev-close check (definitions §2)

Exact float equality `open[i] == close[i-1]` **fails on 993,934 / 1,847,208
bars (53.8%)** — but the differences are one-tick dust, not gaps: median
`|diff|` over all bars is 0.0 (52.8% exactly equal on BTC), median nonzero
`|rel diff|` ≈ 1.2e-7 on BTC. Mismatches per coin (count, % of bars):

BTC 36,314 (47.2%) · ETH 37,706 (49.0%) · BNB 37,047 (48.2%) ·
PEPE 33,292 (43.3%) · SOL 37,199 (48.4%) · LINK 35,711 (46.4%) ·
TAO 39,560 (51.4%) · RENDER 43,729 (56.8%) · FET 34,583 (44.9%) ·
AXS 46,658 (60.6%) · SAND 48,433 (62.9%) · IMX 39,964 (51.9%) ·
ARB 39,787 (51.7%) · OP 37,078 (48.2%) · STRK 39,185 (50.9%) ·
PENDLE 46,344 (60.2%) · QNT 53,845 (69.9%) · POLYX 43,082 (56.0%) ·
FIL 41,539 (54.0%) · AR 37,296 (48.4%) · THETA 39,748 (51.6%) ·
UNI 48,625 (63.2%) · AAVE 55,231 (71.7%) · INJ 41,978 (54.5%)

Literal strict-gap test (`open[i] > high[i-1]` / `open[i] < low[i-1]`):
**30,666 gap-up / 30,938 gap-down pooled (1.66% / 1.67%)** — NOT literally
zero, contra the §2 premise. But it is ~0 where it matters: **BTC 83 / 77
of 76,895 (0.11%)**. The pooled count is driven by low-priced coins whose
CSV tick is coarse relative to price (POLYX 4,448/4,623; QNT, THETA, IMX,
SAND, AXS similar): a 1-tick open offset exceeds a prior candle that closed
at/near its extreme. 2,998 bars (0.16%) have `|open-prev close|` larger
than the whole prior range, again concentrated in low-priced coins. The
single largest relative jump (STRK +17.8%, 2025-10-10 21:45 UTC) opens
*inside* the prior candle's range (0.0803–0.1726) on the Oct-10 crash day —
a real move, not a gap. **Conclusion: no economic gap exists; the adapted
definitions stand, and `strict_gap_n = 0` per pattern is the contract's
structural value.** The literal dust counts are preserved in the JSON
(`gap_check` object) rather than hidden. Separating-lines strict versions
(prior candle DOJI): B17 9,298, A17 9,561 pooled.

## Census validation (BTC 15m, 76,896 candles) — Amendment v2 gate: PASS

| pattern | got | census | dev | verdict |
|---|---|---|---|---|
| S08 Shooting Star | 2,061 | 2,062 | −0.05% | OK |
| S05 Hanging Man | 1,902 | 1,903 | −0.05% | OK |
| B02 Hammer | 2,048 | 2,050 | −0.10% | OK |
| B07 Inverted Hammer | 1,821 | 1,821 | +0.00% | OK |
| B01 Bullish Engulfing (loose `<=`) | 7,359 | 7,363 | −0.05% | OK |
| S01 Bearish Engulfing (loose `>=`) | 7,404 | 7,414 | −0.13% | OK |
| A01 Doji | 6,520 | 6,365 | +2.44% | OK (±10%) |
| B03 Morning Star | 2,620 | 569 | — | GATE STRUCK (§2a) |
| S07 Evening Star | 2,672 | 570 | — | GATE STRUCK (§2a) |

B03/S07 as written in the contract (identical to `trigger.py`) yield
2,620/2,672; the struck census counts 569/570 are not reproducible from
any on-file definition (verified independently before §2a was issued, and
§2a confirms). B03/S07 are reported as measured per the contract
definition. Amendment v2 applied: engulfing open legs `<=` (B01, S01,
B11, S15) and inclusive open-inside bounds for B06/S03 — B06 n rose
31 → 161 and S03 30 → 163 pooled (both now claimable, and both land in
the bottom 5 — see below).

## Headline result (global 15m, 4-bar primary)

Global base rates: P(up, 4-bar) = **0.4941**, P(up, 1-bar) = **0.4950**
(pooled 1,847,232 bars; per-coin 4-bar base 0.4830–0.5130). NEUT patterns:
A01 Doji P(up)=0.4919 / P(down)=0.5081 (n=211,793); A03 Spinning Top
P(up)=0.4919 / P(down)=0.5081 (n=423,146 — includes all dojis, since
B=0 satisfies U>=B and W>=B trivially). Directionless, as advertised.

**Top 5 by (positive rate − base rate), n≥100:**

| ID | pattern | class | n | pos 4-bar | base | edge | pos 1-bar | split 4-bar (70/30) |
|---|---|---|---|---|---|---|---|---|
| B15 | Concealing Baby Swallow | BULL | 142 | 0.5500 | 0.4941 | **+5.59pp** | 0.5368 | 0.490 / 0.690 |
| A16 | Deliberation (Stalled) | BEAR | 3,372 | 0.5357 | 0.5059 | +2.98pp | 0.5200 | — |
| A18 | Stick Sandwich | BULL | 12,474 | 0.5195 | 0.4941 | +2.53pp | 0.5255 | — |
| A21 | Bullish Doji Star | BULL | 11,720 | 0.5177 | 0.4941 | +2.35pp | 0.5110 | — |
| B05 | Bullish Harami | BULL | 18,042 | 0.5141 | 0.4941 | +2.00pp | 0.5060 | — |

**Bottom 5:**

| ID | pattern | class | n | pos 4-bar | base | edge | pos 1-bar |
|---|---|---|---|---|---|---|---|
| A20 | Falling Window (PROXY) | CONT-BEAR | 58,593 | 0.4529 | 0.5059 | −5.30pp | 0.4398 |
| B20 | Ladder Bottom | BULL | 447 | 0.4336 | 0.4941 | −6.06pp | 0.4231 |
| S03 | Three Black Crows | BEAR | 163 | 0.4452 | 0.5059 | −6.07pp | 0.4474 |
| B06 | Three White Soldiers | BULL | 161 | 0.4052 | 0.4941 | −8.89pp | 0.3333 |
| B21 | Meeting Lines | BULL | 101 | 0.3929 | 0.4941 | −10.13pp | 0.4355 |

**Patterns with (positive − base) ≥ 5pp and n≥100: exactly one — B15
Concealing Baby Swallow (+5.59pp, n=142).** Do not claim it: the
split-sample is unstable (first 70% 0.490, last 30% 0.690 — the whole
edge comes from 42 late occurrences), and n=142 over 24 coins is ~6
occurrences per coin. Next-best is A16 at +2.98pp. Everything else sits
within ±3pp of base. The famous names are coin flips or worse at 15m:
B01 Bullish Engulfing 0.4786 (−1.55pp, n=126,109), S01 Bearish Engulfing
0.4893 (−1.66pp, n=124,494), B03 Morning Star 0.4811 (−1.31pp,
n=58,470), S07 Evening Star 0.4986 (−0.73pp, n=57,127), S08 Shooting
Star 0.5146 (+0.88pp, n=54,810), B02 Hammer 0.5024 (+0.83pp,
n=56,722). The two most anti-predictive claimable patterns are the
textbook trend-continuation trios B06/S03 — three long same-direction
candles mean-revert over the next hour at 15m.

**Rates nulled (n<100, count only):** B09 Abandoned Baby 29, B14 Rising
Three Methods 3, B16 Mat Hold 26, B19 Bullish Three-Line Strike 16, S04
Bearish Three-Line Strike 11, S11 Bearish Abandoned Baby 26, S16 Bearish
Mat Hold 15, A06 Falling Three Methods 3, A15 Advance Block 8. (The
5-candle methods/mat-holds are nearly extinct at 15m — 3–26 occurrences
pooled across 24 coins in 26 months.)
