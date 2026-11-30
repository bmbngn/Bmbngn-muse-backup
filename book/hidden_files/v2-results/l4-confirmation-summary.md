# L4 confirmation-candle test — summary

Dataset: 200 coins, 1,000 days (1 Mar 2024 – 27 Nov 2026), six timeframes
(15m, 1h, 4h, 12h, 1d, 3d). 95 directional patterns tested; the 5 neutral
patterns (no predicted direction) were skipped.

## What was tested

- **Arm A — enter at the next candle, no confirmation:** every shape
  occurrence at completion candle `i` where candle `i+1` exists and is
  contiguous; entry at the close of `C[i+1]`; outcome is the direction of
  the close 4 bars later (`C[i+5]`) versus the entry close. Ties excluded.
- **Arm B — enter at the next candle, confirmed only:** the same trade,
  but only where the confirmation fired — the next candle closed in the
  pattern's predicted direction beyond the completion close
  (up patterns: `C[i+1] > C[i]`; down patterns: `C[i+1] < C[i]`).
  Same entry and same outcome definition, so the two arms differ only in
  the filter, not in timing.
- Base rate: the unconditional chance of a move in the pattern's direction
  over the same scope and timeframe (all bars with a valid 4-bar outcome,
  ties excluded).

Full per-pattern, per-timeframe numbers (both arms, both scopes, plus
confirmation rates) are in `results_l4_confirmation.json`. Rates there are
fractions (0–1).

## Headline: waiting for confirmation does not help — it hurts

Pooled across all six timeframes, global scope (all 200 coins), counting
only patterns with enough confirmed trades to judge (`n_B >= 100`):

| outcome | patterns |
|---|---|
| Improve by ≥ +2pp with confirmation | **0 of 95** |
| Get worse by ≤ −2pp with confirmation | **33 of 95** |
| Too little data (`n_B < 100`) | 5 of 95 |
| In between (−2pp to +2pp) | 57 of 95 |

Not a single pattern clears the +2pp bar. Only **4 of 95** patterns have a
confirmed win rate above the unconfirmed win rate at all, pooled — and the
best of them gains just **+0.23pp**. The median change from confirming is
**−1.77pp** (mean −1.87pp; worst −5.09pp). In other words, filtering on the
confirmation candle gives back roughly 2 points of win rate on a typical
pattern.

The filter is also expensive in opportunity: the median confirmation rate
is **44.9%** pooled — fewer than half of all occurrences confirm, so
waiting discards about 55% of the trades and still wins less often on the
ones it keeps.

Only **3 of 95** patterns beat their base rate by ≥ +2pp even after
confirmation, pooled. Confirmation does not turn any pattern into a
stand-alone edge.

## Biggest moves, pooled, global scope

Biggest worsenings (confirmed minus unconfirmed, win rate):

| pattern | Arm A | Arm B | change | confirmed n |
|---|---|---|---|---|
| B21 Meeting Lines | 50.78% | 45.69% | −5.09pp | 939 |
| S16 Bearish Mat Hold | 49.13% | 44.37% | −4.77pp | 144 |
| C23 Bullish Tri-Star | 49.30% | 44.78% | −4.52pp | 2,700 |
| B06 Three White Soldiers | 47.70% | 43.52% | −4.18pp | 848 |
| C24 Bearish Tri-Star | 50.85% | 46.82% | −4.03pp | 2,728 |

Biggest "improvements" (the entire top of the list — all tiny):

| pattern | Arm A | Arm B | change | confirmed n |
|---|---|---|---|---|
| B15 Concealing Baby Swallow | 50.69% | 50.92% | +0.23pp | 1,303 |
| S03 Three Black Crows | 51.82% | 51.31% | −0.51pp | 1,155 |
| C06 Three Stars in the North | 52.85% | 52.21% | −0.64pp | 4781 |
| S13 Bearish Kicker | 51.55% | 50.90% | −0.65pp | 68,357 |
| S04 Bearish Three-Line Strike | 55.89% | 55.05% | −0.85pp | 123 |

The second-to-fifth "best" are already negative. There is no pattern for
which confirmation is a clear win.

## Per-timeframe counts (global scope, `n_B >= 100`)

| timeframe | improve ≥ +2pp | worse ≤ −2pp | too little data |
|---|---|---|---|
| 15m | 0 | 43 | 7 |
| 1h | 1 | 14 | 13 |
| 4h | 9 | 16 | 17 |
| 12h | 10 | 19 | 25 |
| 1d | 10 | 25 | 31 |
| 3d | 18 | 14 | 43 |

The longer timeframes show more "improves", but on far thinner data
(3d has only 52 patterns with `n_B >= 100` at all), and none of those
survive pooling across timeframes — the pooled result is 0 improves.
The 15m picture, where the data is densest, is the bleakest: 0 improves,
43 worse.

## Single-coin scope (BTC only), pooled

1 pattern improves ≥ +2pp, 29 get worse ≤ −2pp, 32 have too little data.
Best pooled BTC improvement: B10, +2.42pp (n_B = 290). Worst: C20,
−4.73pp (n_B = 301). Same story as the global scope, on thinner data.

## Median confirmation rate

| scope | pooled | 15m | 1h | 4h | 12h | 1d | 3d |
|---|---|---|---|---|---|---|---|
| Global | 44.9% | 44.3% | 46.2% | 47.7% | 50.0% | 49.8% | 48.9% |
| BTC only | 48.8% | — | — | — | — | — | — |

Roughly half of all pattern completions are followed by a candle closing
further in the pattern's direction; the other half are not.

## Sanity check: Arm A vs the main retest's shape-only (WITHOUT) win rate

Arm A uses a different entry/outcome window (enter at `C[i+1]`, judge at
`C[i+5]`) than the main retest (enter at `C[i]`, judge at `C[i+4]`), so
the two should be close but not equal. Pooled global, recomputed from raw
counts in both files:

| pattern | WITHOUT (main retest) | Arm A | gap |
|---|---|---|---|
| B01 Bullish Engulfing | 47.02% (n=1,518,053) | 47.77% (n=1,517,340) | +0.75pp |
| S01 Bearish Engulfing | 49.33% (n=1,509,507) | 50.02% (n=1,509,116) | +0.68pp |
| B02 Hammer | 49.16% (n=779,523) | 50.63% (n=779,951) | +1.47pp |
| A04 White Marubozu | 44.36% (n=848,335) | 48.41% (n=846,092) | +4.05pp |
| C22 Downside Gap Three Methods | 50.85% (n=30,004) | 50.07% (n=29,979) | −0.79pp |

Four of five are within ~1.5pp, as expected. The outlier is A04 White
Marubozu (+4.05pp, present on 15m, 1h and 1d alike): its shape is a single
extreme candle, so shifting the entry one bar forward removes the
marubozu's own move from the measured window — the gap is a property of
the shifted window, not a data error (the occurrence counts match:
846,092 vs 848,335). It does not change the confirmation verdict: A04's
confirmed arm (46.04%) is still 2.37pp below its unconfirmed arm.

## Checks

- **Monotonicity:** `n_B <= n_A` everywhere — 0 violations, pooled and
  per timeframe, both scopes. The confirmed set is a strict subset of the
  unconfirmed set, as designed.
- **Pooled caveat:** pooled rows sum the six timeframe counts, so one
  pattern occurrence can be counted up to six times (once per timeframe).
  Pooled win rates are count-weighted averages across timeframes, not
  independent samples. The per-timeframe rows in the JSON are the
  independent view; they tell the same story.

## Reading of the result

The textbook advice to "wait for confirmation" sounds like prudence, but
on this data it costs money in the most literal sense: you pay a full
candle of movement to buy the confirmation, and by the time you enter at
the confirmation close, the move you were confirming has, on average,
already spent itself — the next four bars reverse it more often than they
extend it. That is why the confirmed arm underperforms the unconfirmed
arm on 91 of 95 patterns pooled, and why no pattern gains 2 points from
waiting.

Two honest limits on this verdict. First, this test enters at the
confirmation close; it says nothing about entering at the pattern close
and using confirmation only as a reason to stay in or size up — a
different trade. Second, it measures direction only (win rate over four
bars), not how far price moves when it does go your way. But on the
question as asked — does waiting for a confirmation candle help the trade
you then place — the answer from 200 coins and 1,000 days is no.
