# v2lib — retest library report

Library: [v2lib.py](sandbox://workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results/v2lib.py)
Date: 2026-11-29. Self-test: **PASS** (exit 0, ~10 s for the `__main__` run).

## What it is

One shared library the three timeframe workers import. It does **not** run the
full retest. Public API:

- `load_coin(coin, tf)` → `(t, O, H, L, C, V)`, window 2024-03-01..2026-11-27.
  15m/1h are native Binance-vision klines (old-124 dir vs new-76 dir, as in
  `worker_p1`); 4h/12h/1d/3d are resampled from 1h with
  `common.resample_ohlcv` (completed buckets only, volume summed).
- `volume_report(t, O, H, L, C, V)` → diagnostics incl. `volume_ok`.
- `detect_all(O, H, L, C, V, t=None, step_ms=None)` → `{pid: bool[N]}` shape
  completions. Reuses `worker_15m.detect` (60) + `worker_p1.detect40` (C01–C40)
  **verbatim**; completions kept only at `i>=24` with
  `t[i]-t[i-20]==20*step` when `t`/`step_ms` are given.
- `prep(t, O, H, L, C, V, step_ms)` → `ctx` (precomputed rolling series +
  median-10bar-move scalar; build **once** per coin/TF, pass to `with_mask`).
- `median10_move(C, t=None, step_ms=None)` → float (uncached form).
- `with_mask(pid, O, H, L, C, V, t=None, step_ms=None, shape=None, ctx=None)`
  → `(with_full, with_gates)` boolean arrays. L4 is never in either mask.
  `has_textbook_checklist=false` patterns return `(shape, shape)` exactly.
- `outcome_stats(mask, C, t, step, direction)` → phase-9 §1 stats
  (`n`, `pos`, `win`, `ties`, `base`, plus `up`/`down` for NEUT).

## Self-test results

### (a) Census check — BTC 15m, 76,896 bars (2024-09-16 start, first 76,896 bars)

| pid | got | census | dev | tol | |
|---|---|---|---|---|---|
| B01 | 7,359 | 7,363 | −0.05% | ±2% | PASS |
| S01 | 7,404 | 7,414 | −0.13% | ±2% | PASS |
| B02 | 2,048 | 2,050 | −0.10% | ±2% | PASS |
| S08 | 2,061 | 2,062 | −0.05% | ±2% | PASS |
| A01 | 6,520 | 6,365 | +2.44% | ±10% | PASS |

Census overall: **PASS**. (B03/S07 gate is struck per phase-9 §2a, not re-tested.)

### (b) WITH counts — BTC 15m, full window (96,192 bars)

| pid | WITHOUT | WITH-FULL | WITH-GATES | checks |
|---|---|---|---|---|
| B01 Bullish Engulfing | 9,265 | 603 | 2,973 | PASS |
| S02 Bearish Belt Hold | 1,271 | 94 | 710 | PASS |
| C22 Downside Gap Three Methods | 98 | 80 | 80 | PASS |
| A04 White Marubozu (no checklist) | 1,924 | 1,924 | 1,924 | PASS (= shape) |
| C05 Three Stars in the South | 42 | **0** | **0** | PASS |

Monotonicity overall: **PASS** — WITH-FULL ≤ WITHOUT and WITH-GATES ≥
WITH-FULL and ≤ WITHOUT for all five, and for **all 100 patterns** on both
BTC 15m and BTC 1h in the extra sweep below.

`outcome_stats` smoke test (B01 WITHOUT, BTC 15m): n_occ=9,265, n=9,264,
pos=4,484, win=0.4841, base=0.5038, ties=1.

### (c) Volume availability — BTC, all six TFs

| TF | bars | source | volume_ok | finite | zero_frac | n_unique | median V |
|---|---|---|---|---|---|---|---|
| 15m | 96,192 | native | True | 1.0000 | 0.0000 | 96,064 | 153.8 |
| 1h | 24,048 | native | True | 1.0000 | 0.0000 | 24,047 | 666.8 |
| 4h | 6,012 | resampled from 1h | True | 1.0000 | 0.0000 | 6,012 | 2,909 |
| 12h | 2,004 | resampled from 1h | True | 1.0000 | 0.0000 | 2,004 | 9,471 |
| 1d | 1,002 | resampled from 1h | True | 1.0000 | 0.0000 | 1,002 | 19,970 |
| 3d | 334 | resampled from 1h | True | 1.0000 | 0.0000 | 334 | 60,640 |

**Volume is present and non-degenerate on every timeframe for BTC.**
No TF triggers the fail-closed L2 path (L2 → all False). Workers should still
call `volume_report` per coin/TF: a coin/TF with broken volume must surface
as `volume_ok=False` (L2 False everywhere) rather than a crash — that path
is implemented but was not exercised by live data here.

Notes: BTC 15m/1h have 0 time gaps in the window. Resampled 4h/12h/1d are
**bit-identical** to the native `klines4h/12h/1d` dirs for BTC. Resampled 3d
is **not** identical to native `klines3d` (same 334 bars, different bucket
anchor) — the resampled (window-anchored, from 2024-03-01 00:00 UTC) series
is used, per the task.

## Extra sweep (beyond the required self-test)

All 100 patterns × BTC 15m + BTC 1h, `with_mask` + `outcome_stats` on every
WITH-FULL mask: no crashes, no monotonicity violations. Subset sanity:
C37 ≤ B01 (3,248 ≤ 9,265 on 15m), C08 ≤ A22 (1,110 ≤ 2,578), C09 ≤ B05
(280 ≤ 926). One definitions-level observation, **not** a library bug
(shapes are reused verbatim): C33+C34 = 2,614 vs B02 = 2,619 on BTC 15m
(exact 657 = 657 on 1h). The 5 extra B02 candles are **zero-body candles**
(C==O exactly, U==0): B02 admits them, neither colour split does, so the
§7 partition `n(C33)+n(C34)=n(B02)` holds only up to zero-body candles.
Workers should expect near-exact, not exact, on 15m.

### Thin cells — WITH-FULL n == 0 on BTC despite WITHOUT > 0

- **15m (8):** B15 (WITHOUT 9), A15 (1), C01 (21), C02 (21), C04 (140),
  C05 (42), C23 (13), C24 (5).
- **1h (9):** B15 (5), B16 (1), S03 (1), C01 (5), C02 (7), C04 (48),
  C05 (26), C23 (2), C24 (6).

C04 is the notable one: 140 shape hits on BTC 15m, zero survive WITH
(L1 gate + L3 gate + C04-S1 gate + C04-S3 factor). These are single-coin
numbers — pooled 200-coin WITH n will be larger, but workers should expect
thin/empty WITH cells for these patterns, especially C01/C02/C04/C05/C23/C24.

## L1 median-move caching (exact approach)

`prep()` computes **one scalar per coin/TF**, stored as `ctx['med10']` and
reused by every `with_mask` call for that coin/TF:

```
moves[k] = |C[k]-C[k-10]| / C[k-10]   for k = 10..N-1
valid k  = C[k-10] > 0  AND  t[k]-t[k-10] == 10*step   (contiguous 10-bar move)
med10    = np.median(moves[valid k])   (plain numpy median, not upper-median)
```

BTC 15m med10 = 0.003268; the L1 magnitude leg is
`|C[i-1]-C[i-11]|/C[i-11] >= 0.5 * med10`. Workers must build `ctx` once per
coin/TF with `prep()` and pass it to `with_mask(..., ctx=ctx)`; calling
`with_mask` without `ctx` rebuilds the context on every call (correct but
slow). The uncached helper `median10_move(C, t, step_ms)` exists for
one-off use. Rolling 20-bar series (median volume, min low, max high,
median range, median body / LONG) are vectorised in `prep()`; the 365-day
rolling min/max and EMA50 are computed lazily on first use per ctx and
cached in `ctx['_lazy']` (deque O(N) min/max; plain-loop EMA).

## NOT_IMPLEMENTED — 108 specifics, none improvised

Every checklist specific with `implementable=false` is recorded here and
**never applied** to a mask. All 76 `implementable=true` specifics have an
exact code implementation in `SPECIFIC_FN` (coverage asserted at import;
the coverage fallback list is empty). Count by reason:

| reason | n |
|---|---|
| Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. | 31 |
| No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. | 20 |
| No exact OHLCV rule stated in sources checked; no rule invented. | 13 |
| Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. | 9 |
| Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. | 6 |
| Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition. | 4 |
| Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule. | 4 |
| No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented. | 3 |
| Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close). | 3 |
| No numeric threshold stated in sources checked; no rule invented. | 3 |
| Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule. | 2 |
| States a non-restriction (either colour counts); it removes a filter rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape. | 1 |
| No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg is a gap leg, impossible in 24/7 crypto. | 1 |
| States what is NOT part of the definition; no positive OHLCV rule to apply. | 1 |
| Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test. | 1 |
| Bundles exact legs (each candle closes higher than the previous) with 'opens near the second day's close', for which no threshold is stated; no single exact rule covers the whole condition. | 1 |
| Vacuous in 24/7 crypto (open == prior close); no binding content as stated. | 1 |
| Direct contradiction with the contracted shape (contract requires C[i] > C[i-1]; Bulkowski/Nison require the third candle to stay BELOW the second close); cannot be applied as a WITH rule — recorded as a discrepancy for the chapter. | 1 |
| No threshold stated for 'long upper shadow' / 'little or no lower shadow'; no rule invented. | 1 |
| No threshold stated for 'almost no shadows'; no rule invented. | 1 |
| Equal-close leg already in the shape; the new content is a non-restriction (the low need not match) — no new OHLCV rule. | 1 |

Full per-code list (also available as `v2lib.NOT_IMPLEMENTED`):

| pid | code | reason |
|---|---|---|
| B01 | B01-S1 | No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented. |
| B03 | B03-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B04 | B04-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B04 | B04-S2 | No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented. |
| B05 | B05-S1 | States a non-restriction (either colour counts); it removes a filter rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape. |
| B06 | B06-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B09 | B09-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B12 | B12-S1 | No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg is a gap leg, impossible in 24/7 crypto. |
| B12 | B12-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B13 | B13-S1 | States what is NOT part of the definition; no positive OHLCV rule to apply. |
| B14 | B14-S3 | No exact OHLCV rule stated in sources checked; no rule invented. |
| B15 | B15-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| B15 | B15-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B16 | B16-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B16 | B16-S3 | Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close). |
| B17 | B17-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B18 | B18-S1 | No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented. |
| B19 | B19-S1 | Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test. |
| B19 | B19-S2 | Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition. |
| B20 | B20-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| B20 | B20-S2 | Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close). |
| B20 | B20-S3 | Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition. |
| B21 | B21-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| B21 | B21-S2 | No exact OHLCV rule stated in sources checked; no rule invented. |
| S08 | S08-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| S11 | S11-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| S16 | S16-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A01 | A01-S2 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| A03 | A03-S2 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| A06 | A06-S2 | No exact OHLCV rule stated in sources checked; no rule invented. |
| A07 | A07-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A08 | A08-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A09 | A09-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A10 | A10-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A12 | A12-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A13 | A13-S2 | No numeric threshold stated in sources checked; no rule invented. |
| A14 | A14-S2 | No numeric threshold stated in sources checked; no rule invented. |
| A15 | A15-S1 | Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition. |
| A16 | A16-S1 | Bundles exact legs (each candle closes higher than the previous) with 'opens near the second day's close', for which no threshold is stated; no single exact rule covers the whole condition. |
| A17 | A17-S1 | Vacuous in 24/7 crypto (open == prior close); no binding content as stated. |
| A19 | A19-S1 | Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule. |
| A19 | A19-S2 | Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule. |
| A19 | A19-S3 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| A20 | A20-S1 | Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule. |
| A20 | A20-S2 | Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule. |
| A20 | A20-S3 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| A21 | A21-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| A21 | A21-S2 | No exact OHLCV rule stated in sources checked; no rule invented. |
| A22 | A22-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C01 | C01-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C01 | C01-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C02 | C02-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C03 | C03-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C03 | C03-S2 | Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition. |
| C04 | C04-S2 | Direct contradiction with the contracted shape (contract requires C[i] > C[i-1]; Bulkowski/Nison require the third candle to stay BELOW the second close); cannot be applied as a WITH rule — recorded as a discrepancy for the chapter. |
| C04 | C04-S4 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C05 | C05-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C05 | C05-S3 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| C06 | C06-S1 | No threshold stated for 'long upper shadow' / 'little or no lower shadow'; no rule invented. |
| C06 | C06-S2 | No threshold stated for 'almost no shadows'; no rule invented. |
| C06 | C06-S3 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C07 | C07-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C07 | C07-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C08 | C08-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C08 | C08-S2 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C08 | C08-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C09 | C09-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C10 | C10-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C13 | C13-S1 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C13 | C13-S2 | Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i. |
| C14 | C14-S1 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C14 | C14-S2 | No numeric threshold stated in sources checked; no rule invented. |
| C15 | C15-S2 | Equal-close leg already in the shape; the new content is a non-restriction (the low need not match) — no new OHLCV rule. |
| C15 | C15-S3 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C16 | C16-S2 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C21 | C21-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C21 | C21-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C22 | C22-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C22 | C22-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C23 | C23-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C24 | C24-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C25 | C25-S1 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C25 | C25-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C26 | C26-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C26 | C26-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C27 | C27-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C27 | C27-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C28 | C28-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C28 | C28-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C32 | C32-S2 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C32 | C32-S3 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C33 | C33-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C34 | C34-S2 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C35 | C35-S1 | Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close). |
| C36 | C36-S1 | No exact OHLCV rule stated in sources checked; no rule invented. |
| C36 | C36-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C37 | C37-S1 | Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule. |
| C37 | C37-S2 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C37 | C37-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C38 | C38-S1 | Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule. |
| C38 | C38-S2 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C38 | C38-S3 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C39 | C39-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C39 | C39-S3 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C39 | C39-S4 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |
| C40 | C40-S2 | Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented. |
| C40 | C40-S3 | Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated. |
| C40 | C40-S4 | No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate. |

## Judgement calls (also in the v2lib.py header, D1–D6)

**D1 — NEUT L3 (A01/A03), the one real conflict.** `with_layers` lists L3 for
A01/A03 and the contract has L3 applies=true/in_main (low-based) for them, but
the task's L3 formula says 'Continuation and NEUT: does not apply'. The task text
governs: L3 is NOT applied to NEUT patterns. Flip the module flag
`APPLY_L3_TO_NEUT = True` to apply the contract's low-based L3 instead. Measured
impact on BTC 15m (WITH-FULL / WITH-GATES): A01 5,925/8,184 (L3 excluded, chosen)
vs 5,403/7,616 (L3-low applied); A03 12,642/17,087 vs 11,543/17,087. A03's GATES
number is unchanged because its L3 is factor-strength.

**D2 — 'Pattern low/high' in the 365-day specifics** (S01-S2, S02-S1, S03-S1,
S05-S2, S06-S1, S07-S1, S08-S2, S15-S1, S17-S1) is the min low / max high over
the pattern's own candles (span from the shape definitions, e.g. S01 span 2,
S03 span 3, S02 span 1). The 365-day window is the last N365 bars,
N365 = round(365 days / step) — 15m: 35,040; 1h: 8,760; 4h: 2,190; 12h: 730;
1d: 365; 3d: 122. Requires i >= N365, else False (so these WITH cells are empty
for the first 365 days of the window by construction).

**D3 — EMA50 (S02-S2):** alpha = 2/51, seeded at C[0] (pandas ewm(adjust=False)
convention). Requires i >= 50, else False.

**D4 — Exact-equality rules** (B17-S1 O[i]=L[i], C05-S2 O[i]=H[i] / C[i]=L[i],
C32-S1 U[k]=0) use a 1e-9 relative tolerance, far below one tick; parsed Binance
floats that are equal in the source are exactly equal, so this only guards
float noise.

**D5 — Contiguity.** WITH masks AND the 20-bar contiguity (t[i]-t[i-20]==20*step)
plus the L1 10-bar leg (t[i-1]-t[i-11]==10*step); shape contiguity implies the
shorter legs, the extra check makes `with_mask` robust even if the shape mask was
built without t/step. SPECIFICs needing longer history (50-bar, 365-day) require
only that the indices exist (i>=51 / i>=N365); no extra contiguity is imposed on
them, per the task text (only shape + L1/L2/L3 legs are named).

**D6 — Resampling.** 4h/12h/1d/3d are resampled from 1h per the task. Native
4h/12h/1d dirs exist and match the resampled series exactly for BTC; native 3d
differs only in bucket anchor, so the resampled (window-anchored) series is used.

Other discrepancies found while building (informational, resolved by the task's
explicit rule): C12 and C17 have an L2 layer in_main in the contract but empty
`with_layers` in the checklist — moot, because both have
`has_textbook_checklist=false`, so both masks equal the shape mask exactly.
Strength mapping: contract SPECIFIC[i] <-> checklist S{i+1} by index, verified by
content for every pattern (contract entries beyond the checklist list are dropped
yearly-tidbit / duplicate entries, never applied). L1 is gate-strength for every
pattern it applies to except S13 (factor); L3 is gate for B07, C01, C02, C03, C04, C05,
C06, C09, C10, C23, C24, C28, C32, C35, C36, C37, C38, C39, C40 and A01 (NEUT,
excluded per D1), factor elsewhere. No implementable=true specific was left
unimplemented (76 implemented, 0 in the v2lib-coverage fallback).

## Notes for the timeframe workers

- Import: `sys.path.insert(0, '<v2-results dir>'); import v2lib`. Verified from
  an unrelated cwd (`/tmp`).
- Per coin/TF: `t, O, H, L, C, V = v2lib.load_coin(coin, tf)`, then
  `ctx = v2lib.prep(t, O, H, L, C, V, v2lib.TF_STEPS[tf])`, then
  `shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=...)`, then
  `full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t, step_ms=...,
  shape=shapes[pid], ctx=ctx)` for each pid. Then `v2lib.outcome_stats(mask, C, t,
  step, direction)` with direction from `v2lib._CHECKLIST[pid]['direction']`
  ('up'/'down'/'none'; class names also accepted).
- `load_coin` raises FileNotFoundError if a coin has no data dir; the 200-coin
  universe is `v2lib.COINS_200` (= COINS_124 + COINS_76 from worker_p1).
- Check `v2lib.volume_report(...)['volume_ok']` per coin/TF; if False, L2 is
  all-False for that coin/TF and WITH n for L2 patterns will be 0 — report it as
  a data finding, not a pattern finding.
- Expect thin/empty WITH cells for B15, A15, B16, S03, C01, C02, C04, C05, C23,
  C24 (see sweep above); C04 is the sharpest (140 shape hits on BTC 15m, 0 WITH).
- The 365-day specifics need i >= N365 bars of history, so their WITH cells are
  empty for the first 365 days of the window by construction (D2).
- Full-sweep runtime reference: 100 patterns x BTC 15m + 1h (detect + both masks +
  outcome_stats) took ~8 s; the `__main__` self-test took ~10 s.
