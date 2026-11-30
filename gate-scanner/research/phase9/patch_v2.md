# Phase 9 — Patch v2 note (coordinator-applied, 2026-11-28)

## What and why

`definitions.md` §2a amends six patterns from strict `<` to `<=` on the
open leg (B01, S01, B11, S15 engulfing legs; B06, S03 open-inside-body
legs). Verified on BTC 15m: strict bullish engulfing counts 2,089 vs loose
7,499; the census reported 7,363 (loose, window-adjusted, matches within
0.3%). Strict `<` turned the leg into a one-tick lottery because
`open[i] == close[i-1]` up to a tick in Binance klines.

`patch_v2.py` recomputed exactly those six patterns and rewrote their
entries in `results_1h.json`, `results_4h.json`, `results_12h.json`.
Originals preserved as `results_<tf>_v1.json`. The 15m worker received the
amendment while still running and implements v2 natively (no patch needed
there). The 1h worker had already finished when the amendment was issued,
so its handoff (when delivered) will carry PRE-patch numbers for these six
patterns — the patched JSONs supersede them.

## Old (strict <) -> new (v2 <=), global n and pos_4bar

| tf | B01 | S01 | B06 | S03 | B11 | S15 |
|---|---|---|---|---|---|---|
| 1h n | 12,319 -> 35,973 | 13,628 -> 37,621 | 7 -> 32 | 5 -> 29 | 2,002 -> 5,484 | 2,427 -> 6,192 |
| 1h pos | 47.6% -> 47.9% | 49.6% -> 49.5% | 28.6% -> 58.1% | 40.0% -> 34.5% | 48.6% -> 47.4% | 49.9% -> 49.0% |
| 4h n | 3,378 -> 9,619 | 3,929 -> 10,204 | 0 -> 4 | 0 -> 5 | 552 -> 1,619 | 643 -> 1,653 |
| 4h pos | 47.4% -> 47.5% | 49.8% -> 49.5% | — -> 50.0% | — -> 60.0% | 46.4% -> 46.6% | 54.9% -> 54.1% |
| 12h n | 1,040 -> 3,143 | 1,412 -> 3,618 | 0 -> 2 | 0 -> 3 | 181 -> 548 | 270 -> 659 |
| 12h pos | 46.7% -> 45.6% | 54.0% -> 53.5% | — -> 50.0% | — -> 66.7% | 53.0% -> 50.8% | 55.4% -> 54.8% |

## Consequences

- Positive rates barely moved (tick-noise subsample was unbiased, just
  smaller) — no headline ranking changes on 4h/12h from the patch.
- B06/S03 remain ~zero even with `<=` (4h: 4/5; 12h: 2/3; 1h: 32/29):
  the binding constraint is the triple-LONG + stepping + wick conditions,
  not the open leg. Three White Soldiers / Three Black Crows as strictly
  defined (three consecutive 2x-median bodies) essentially never fire.
- §4 gate for B03/S07 (Morning/Evening Star 569/570) STRUCK — census star
  counts not reproducible from the published trigger.py function (verbatim:
  2,675/2,721 full window, 2,621/2,663 census window; closest variant
  +LONG first candle: 493/434). Census used a stricter star definition
  not on file. B03/S07 keep the contract definition, reported as measured.
- Open==prev-close: mismatches ~47-54% of transitions at every timeframe,
  but median |diff| = 0.0 (one tick). Literal strict gaps (open beyond
  prior high/low): ~0 (4h: 386/117,576 bars, all <=1 tick; 12h: 0 gap-up,
  0 gap-down except QNT with 4). The "gaps ~absent in crypto" conclusion
  stands, with the one-tick nuance.
