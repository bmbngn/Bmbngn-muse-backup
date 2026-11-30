# Phase 9 — 12h timeframe worker report

- Timeframe: **12h**, resampled from 1h klines (no native 12h bars exist in the
  dataset). Loader: `common.load_klines(coin, "1h")`, resampled with
  `common.resample_ohlcv(..., 12*3600_000)`, complete buckets only.
- Window: 1h bars in [2024-09-01, 2026-11-25). 12h buckets run
  2024-09-01T00:00Z → 2026-11-24T12:00Z.
- Script: `worker_12h.py` (same directory). Results: `results_12h.json`
  (schema per definitions.md §5, plus `resampled_from: "1h"` and an
  explanatory `note`).

## Bar counts

Every coin: **1,630 complete 12h bars** (39,120 total). No coin differs.

| Coin | 12h bars |
|---|---|
| BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ | 1,630 each |

## Resampling alignment check — PASS

- Every coin's 1h series starts 2024-09-01T00:00:00Z, i.e. `t[0] % (12h) == 0`
  for all 24 coins. **Zero leading bars trimmed** (no partial bucket).
- All 12h bucket open timestamps satisfy `t % (12*3600*1000) == 0`
  (00:00 / 12:00 UTC), asserted in-script for every coin.
- 1h series is contiguous (verified on BTC/ETH/QNT: all diffs exactly
  3,600,000 ms, no gaps).

## open == prev-close check — NOT ~0, but the deviations are one tick

Measured on the resampled 12h bars, `open[i] != close[i-1]` (exact float
equality), per coin (of 1,629 transitions):

| Coin | mismatches | Coin | mismatches |
|---|---|---|---|
| BTC | 789 | ARB | 800 |
| ETH | 789 | OP | 782 |
| BNB | 738 | STRK | 806 |
| PEPE | 705 | PENDLE | 953 |
| SOL | 827 | QNT | 1,102 |
| LINK | 762 | POLYX | 869 |
| TAO | 842 | FIL | 879 |
| RENDER | 914 | AR | 828 |
| FET | 712 | THETA | 884 |
| AXS | 948 | UNI | 1,024 |
| SAND | 996 | AAVE | 1,147 |
| IMX | 812 | INJ | 878 |

Total: **20,786 / 39,096 ≈ 53%** of transitions. This does NOT mean real
gaps exist: at the 1h level the same check gives the same picture, and the
nonzero differences are one tick (BTC median |diff| 0.01, max 14.37 over
19,559 transitions — the open is the first trade of the hour, the prior
close the last trade of the previous hour). The economically relevant test
is the **strict gap** (open beyond the prior bar's high/low):

- 12h bars: **0 strict gap-up bars on every coin checked; 0 strict
  gap-down except QNT with 4** (of 1,629). At 1h: BTC 3 up / 6 down,
  ETH 8 / 7, QNT 222 / 238, AAVE 84 / 53 (of 19,559) — low-liquidity
  coins print a few tick-level gaps; majors essentially none.
- Measured `strict_gap_n` per gap pattern (occurrences whose strict gap
  leg actually holds, global): A09 0, A10 0, A12 0, A19 0, **A20 1**,
  A21 0, B09 0, B12 0, S06 0, S10 0, S11 0, S13 0, S17 0,
  **B04 137** (its leg is "opens below prev close", a one-tick event),
  **B17 434 / A17 429** (strict version = i-1 DOJI, per definitions).
  So the definitions' structural conclusion stands: literal gaps are
  ~absent at 12h and the ADAPTED definitions are what was scored.

## Base rates (global, pooled)

- P(up) 4-bar: **47.44%** (n_4bar 39,024); P(up) 1-bar: **48.51%**
  (n_1bar 39,096). For BEAR patterns the comparable base is
  P(down) 4-bar = **52.56%**.

## Top 5 / bottom 5 patterns by (positive rate − base rate), global 12h, 4-bar primary, n>=100

Top 5:

| Rank | Pattern | Class | n | Pos 4-bar | Base | Diff |
|---|---|---|---|---|---|---|
| 1 | S02 Bearish Belt Hold | BEAR | 255 | 69.80% | 52.56% | **+17.25pp** |
| 2 | B08 Dragonfly Doji | BULL | 112 | 58.04% | 47.44% | **+10.59pp** |
| 3 | S07 Evening Star | BEAR | 1,518 | 59.15% | 52.56% | **+6.59pp** |
| 4 | S09 Bearish Harami | BEAR | 350 | 58.96% | 52.56% | **+6.40pp** |
| 5 | A08 Evening Doji Star | BEAR | 455 | 58.39% | 52.56% | **+5.83pp** |

Bottom 5:

| Rank | Pattern | Class | n | Pos 4-bar | Base | Diff |
|---|---|---|---|---|---|---|
| 1 | A16 Deliberation (Stalled) | BEAR | 116 | 42.98% | 52.56% | **−9.57pp** |
| 2 | A20 Falling Window (PROXY) | CONT-BEAR | 1,433 | 44.65% | 52.56% | **−7.90pp** |
| 3 | A22 Thrusting Pattern | CONT-BEAR | 1,089 | 48.25% | 52.56% | **−4.30pp** |
| 4 | B17 Bullish Separating Lines | CONT-BULL | 1,733 | 44.37% | 47.44% | **−3.07pp** |
| 5 | A17 Bearish Separating Lines | CONT-BEAR | 2,030 | 49.70% | 52.56% | **−2.85pp** |

## Patterns with (positive − base) >= 5pp AND n>=100 (global, 4-bar)

12 patterns: S02 +17.25pp (n=255), B08 +10.59pp (n=112), S07 +6.59pp
(n=1,518), S09 +6.40pp (n=350), A08 +5.83pp (n=455), A18 Stick Sandwich
+5.79pp (n=326), A02 Gravestone Doji +5.61pp (n=104), B11 Three Outside Up
+5.59pp (n=181), S08 Shooting Star +5.37pp (n=895), A12 Two Crows +5.06pp
(n=151), B02 Hammer +5.03pp (n=1,123), S10 Bearish Doji Star +5.01pp
(n=273).

Split-sample (first 70% / last 30% by time) for these 12 — most do NOT
hold up across halves: S02 75.3% → 57.1% (still above base, but the edge
more than halves); S10 61.4% → **48.8% (below the 52.6% base)**;
A18 57.5% → **43.3% (flips sign)**; A02 50.7% → 75.9% (edge entirely in
the last 30%); B02 53.6% → 49.8% (last 30% barely above the 47.4% base);
S07 60.1% → 56.9%, S09 54.7% → 68.9%, S08 55.3% → 64.2%, A08 58.7% →
57.8%, A12 53.3% → 67.4%, B11 53.2% → 52.7%. The two largest "edges"
(S02, B08) rest on the smallest n (255, 112). Treat all twelve as
unconfirmed: at 12h the sample is thin and the split-sample is unstable.

## NEUT patterns (no "positive"; P(up)/P(down) vs base 47.44% up)

- A01 Doji: n=4,393, P(up) 4-bar 47.20% / P(down) 52.80% (1-bar 49.36% /
  50.64%) — indistinguishable from base.
- A03 Spinning Top: n=9,733, P(up) 4-bar 47.11% / P(down) 52.89%
  (1-bar 48.55% / 51.45%) — indistinguishable from base.

## Per-coin (BTC/ETH/BNB and all 24)

Per coin, only **2–3 patterns reach n>=100** (A01 Doji and A03 Spinning
Top everywhere; plus A17 on BTC n=100, B17 on BNB n=102). So per-coin
rate claims are essentially impossible at 12h:

- BTC (base up 50.62%): A17 n=100, pos 43.0% vs P(down) base 49.4% — negative.
- BNB (base up 52.46%): B17 n=102, pos 46.1% vs base 52.5% — negative.
- ETH: no directional pattern reaches n=100.
- All other coins: same — only A01/A03 reach n>=100.

## Coverage / unclaimable cells

- **41 of 60** patterns reach n>=100 globally; **19 do not** (rates
  suppressed to null in the JSON per the n>=100 rule).
- **11 patterns have ZERO occurrences globally at 12h**: B06 Three White
  Soldiers, B09 Bullish Abandoned Baby, B14 Rising Three Methods, B15
  Concealing Baby Swallow, B19 Three-Line Strike (bullish), B21 Meeting
  Lines, S03 Three Black Crows, S04 Bearish Three-Line Strike, S11
  Bearish Abandoned Baby, A06 Falling Three Methods, A15 Advance Block.
  At 12h (~1,630 bars/coin) the strict multi-candle LONG-body +
  inside-range conditions essentially never fire — that is itself a
  result: these patterns are untestable at this timeframe on this window.
- No pattern was dropped as unimplementable; all 60 rules were
  implemented exactly as written in definitions.md.

## Verification

Independent slow-loop recount (plain Python loop, separate code path) on
BTC 12h matches the vectorised implementation exactly for B01 (49),
S01 (63), A01 (186), S02 (11), B02 (48), S08 (23).
