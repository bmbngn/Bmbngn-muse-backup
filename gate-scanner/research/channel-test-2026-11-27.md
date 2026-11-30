# Channel / trendline wave test — does the user's definition of a wave hold up?

**Date:** 2026-11-27. **Verdict: NO — the channel definition does not hold up on our data.**
Channels form less often in real markets than in a random walk, touches respect
the line no better than arbitrary lines (on 4h, significantly *worse* than a
random walk's channels), and breakouts do not continue. The one non-null
finding points the other way: on 1h, breakouts *reverse* ~65% of the time.

## The question

John's definition, in his words: as long as the swing tops line up in small
areas to produce a line, and the same for the lows, doesn't that constitute a
wave? This test answers it mechanically, with **no Fibonacci at all** — the
channel/trendline version of a wave, fixed definitions decided in advance.

## Fixed definitions (written before running)

- **D1. Swings:** 2-bar fractals, exactly as the scanner's swing TP3 and the
  Elliott test: a swing high is strictly above the highs of the 2 bars before
  AND after; swing low mirrored. Alternation enforced (keep the more extreme
  of two consecutive same-type swings). A swing is confirmed at the close of
  the 2nd bar after it.
- **D2. Channel formation:** take the last 6 alternating swings (3 highs +
  3 lows). Fit a least-squares line to the 3 highs (x = bar index, y = price)
  and one to the 3 lows. Formation requires ALL of:
  - max |residual| of any fitted swing point from its line ≤ 0.25 × ATR(14)
    at the formation bar (ATR = simple 14-bar mean of true range);
  - parallelism: |slope_high − slope_low| × span ≤ 0.25 × width (the lines
    converge/diverge by at most 25% of the channel width over the span);
  - width: mean vertical distance between the two lines over the span ≥ 1.0%
    of the mid price;
  - lines do not cross inside the span;
  - span: last swing bar − first swing bar ≥ 24 bars on 1h / 6 bars on 4h
    (≥ 24h of price action).
  - Formation bar = confirmation bar of the last swing (swing bar + 2).
  - Lines and tolerance are **frozen** at formation. One active channel at a
    time: while a channel is active no new channel forms; after it closes
    (breakout or data end) formation scanning resumes.
- **D3. Touch:** after formation, a bar touches the lower line if
  low ≤ L(t) + tol, the upper line if high ≥ U(t) − tol, where L(t), U(t) are
  the frozen lines extrapolated to bar t and tol = 0.25 × ATR(14) frozen at
  formation. A **close** beyond a line by more than tol is a BREAKOUT, not a
  touch, and closes the channel. Consecutive bars touching the same line count
  as ONE touch event (event bar = first touch bar).
- **D4. Bounce (lower touch) / turn (upper touch):** within the next 24h
  (24 bars 1h / 6 bars 4h) after the touch bar, price moves ≥ 1% in the
  respect direction before moving ≥ 1% against it. First event wins;
  neither within the window = unresolved (reported separately, excluded from
  the rate).
- **D5. Breakout continuation:** at a breakout close bar, direction over the
  next 24h: upside breakout predicts close up, downside predicts close down.
  Report accuracy and mean return in the predicted direction.
- **D6. Base rates** for touch-and-respect, same machinery, same bars, same
  window: (a) RANDOM lines — 5 draws per real channel, same slopes and width,
  both lines shifted vertically by one uniform offset of magnitude 1.0–2.0 ×
  width in a random direction (always ≥ 1 width away from the real lines, so
  they cannot just be near-copies of them); (b) FLAT lines — horizontal lines
  at the formation-time values of the real channel's lines; (c) RANDOM-BAR
  race — the same ±1% race from N random bars (N = number of real touches);
  (d) for D5, the direction-specific 24h base rate (P(close up) for upside
  breakouts, P(close down) for downside breakouts).
- **D7. GBM null:** driftless random walk with each coin's own volatility and
  real intraday bar shapes (same generator as the Elliott test), identical
  detector + tests, 5 seeds, deterministic per-coin seeds.
- **D8. Split-sample:** first 70% / last 30% of the period (chronological).
  n ≥ 100 required before any rate is claimed; smaller n reported as-is.

### One definition correction made during the smoke test (documented, not tuned)

The first version measured the bounce race **from the line level** (high ≥
line × 1.01 before low ≤ line × 0.99). The BTC 1h smoke test showed the flaw:
real lines scored 83.3%, but random lines scored 91.7% and flat lines 90.9%.
The race is biased by construction — at the touch bar, price already sits on
the *favourable* side of the line (above it for a lower touch), so the +1%
threshold is closer than the −1% threshold and every line scores ~70–90%.
The PRIMARY outcome was therefore changed to a **symmetric race from the
close of the touch bar** (high ≥ close × 1.01 before low ≤ close × 0.99),
which is the decision point a trader actually faces. The line-level race is
kept as a SECONDARY, same machinery, for comparability with the Elliott
retracement test — and it confirms the bias (real 1h 83.7%, 4h 69.1%, vs
symmetric 62.0% / 39.4%). The change was made on the reasoning above, before
the full run, and both numbers are reported.

## Data

BTC/ETH/BNB/PEPE/SOL/LINK, 1h (19,584 bars) and 4h (4,896 bars),
2024-09-01 – 2026-11-25, Binance spot klines from
`~/workspace/gate-scanner/research/data/`. No new downloads. Code:
`~/workspace/gate-scanner/research/channel-test/` (`channel_test.py`,
`analyze.py`, `channel_events.json`, `summary_real.json`,
`summary_null3.json`, `analysis.json`, logs).

## Test 1 — Frequency: how often does a 3+3 aligned channel even form?

| | 1h channels | per coin/month | 4h channels | per coin/month |
|---|---|---|---|---|
| Real | 69 | 0.43 | 56 | 0.35 |
| GBM null (5 seeds, mean) | 97.2 | 0.60 | 92.6 | 0.57 |

A driftless random walk with the same volatility forms channels **more often**
than the real market on both timeframes (1h: 0.60 vs 0.43; 4h: 0.57 vs 0.35
per coin per month). Same pattern as the Elliott test: frequency is not
evidence of structure — if anything, real markets align *less* than noise.
Per coin (1h): BTC 11, ETH 11, BNB 11, PEPE 15, SOL 10, LINK 11. (4h):
BTC 8, ETH 14, BNB 10, PEPE 5, SOL 11, LINK 8.

## Test 2 — Touch-and-respect: after formation, does price bounce off the line?

Symmetric race from the touch-bar close, Wilson 95% CIs.

| | n (resolved) | Respect rate | 95% CI |
|---|---|---|---|
| **Real 1h** | 92 | **62.0%** | [51.7%, 71.2%] |
| Real 1h, lower line | 48 | 62.5% | [48.4%, 74.8%] |
| Real 1h, upper line | 44 | 61.4% | [46.6%, 74.3%] |
| Random lines 1h | 28 | 39.3% | [23.6%, 57.6%] |
| Flat lines 1h | 93 | 66.7% | [56.6%, 75.4%] |
| Random-bar race 1h | 96 | 51.0% | — |
| GBM null 1h | 745 | 54.9% | [51.3%, 58.4%] |
| **Real 4h** | 66 | **39.4%** | [28.5%, 51.5%] |
| Real 4h, lower line | 29 | 48.3% | [31.4%, 65.6%] |
| Real 4h, upper line | 37 | 32.4% | [19.6%, 48.5%] |
| Random lines 4h | 19 | 63.2% | [41.0%, 80.9%] |
| Flat lines 4h | 70 | 44.3% | [33.2%, 55.9%] |
| Random-bar race 4h | 64 | 45.3% | — |
| GBM null 4h | 724 | 60.6% | [57.0%, 64.1%] |
| **Real pooled** | **158** | **52.5%** | — |
| GBM pooled | 1,469 | 57.7% | — |
| Random-bar pooled | 160 | 48.8% | — |
| Flat pooled | 163 | 57.0% | — |
| Random-line pooled | 47 | 48.9% | — |

Reading:

- **1h:** 62.0% looks above 50%, but it is not significantly above any honest
  base: vs GBM 54.9% (z = 1.32, p ≈ 0.19), vs random-bar 51.0% (z = 1.53,
  p ≈ 0.13), and it is *below* flat lines at 66.7%. The only base it beats is
  random lines (39.3%), and that one has n = 28 — lines 1–2 widths away are
  rarely touched. Split-sample: first 70% 57.8% (37/64), last 30% 71.4%
  (20/28) — the last-half number rests on n = 28.
- **4h:** 39.4% is **significantly below** the GBM null of 60.6%
  (z = −3.38, p ≈ 0.0007) and below every other base. Real 4h channels
  respect *less* than a random walk's channels. Split-sample agrees: first
  36.7% (18/49), last 47.1% (8/17).
- **Pooled:** 52.5% sits in the middle of the bases (GBM 57.7%, flat 57.0%,
  random-bar 48.8%, random-line 48.9%). The line adds nothing.
- Touch events cluster in time: 92 1h touches on 64 distinct days, 66 4h
  touches on 58 distinct days — effective n is smaller than the headline n.

Per-coin touch-respect (symmetric race): 1h — BTC 50.0% (6/12), ETH 45.5%
(5/11), BNB 76.9% (10/13), PEPE 75.0% (21/28), SOL 50.0% (6/12), LINK 56.3%
(9/16). 4h — BTC 57.1% (4/7), ETH 40.0% (8/20), BNB 30.8% (4/13), PEPE
83.3% (5/6), SOL 25.0% (3/12), LINK 25.0% (2/8). No coin is consistently
above its bases on both timeframes.

## Test 3 — Breakout continuation: after a breakout close, does price continue?

| | n | Continuation | 95% CI | Direction base | GBM null |
|---|---|---|---|---|---|
| **Real 1h** | 69 | **34.8%** | [24.4%, 46.5%] | ~49.8% | 46.6% [42.2%, 51.0%] |
| Real 1h, upside | 39 | 35.9% | — | 49.8% | — |
| Real 1h, downside | 30 | 33.3% | — | 49.7% | — |
| **Real 4h** | 56 | **53.6%** | [40.7%, 66.0%] | ~49.8% | 53.4% [48.8%, 57.9%] |
| Real 4h, upside | 33 | 57.6% | — | 50.0% | — |
| Real 4h, downside | 23 | 47.8% | — | 49.5% | — |
| Real pooled | 125 | 43.2% | — | ~49.8% | 49.9% |

- **1h: breakouts REVERSE.** Continuation 34.8% vs ~50% base (z = −2.52,
  p ≈ 0.012) and vs GBM 46.6% (z = −1.91, p ≈ 0.056). Mean signed return
  −0.83% per breakout event. Split-sample agrees: first 70% 34.0% (18/53),
  last 30% 37.5% (6/16). Both directions reverse (upside 35.9%, downside
  33.3%). This is the one non-null directional finding in the test — and it
  is a *fade*, not a breakout trade. It has not been tested as a strategy
  (no stop/TP structure, no costs), and frequency is low (69 events in 27
  months across 6 coins, 0.43/month/coin). Do not trade it on this evidence.
- **4h: at base.** 53.6% vs ~50% base and 53.4% GBM — no signal. Mean signed
  return +0.73%.
- Pooled 43.2% is below base, driven entirely by the 1h reversal.

## Test 4 — Do slope or width predict the outcome? (run because test 3 was non-null on 1h)

Breakout continuation by tercile:

| | Slope low / mid / high | Width low / mid / high |
|---|---|---|
| 1h | 30.4% / 47.8% / 26.1% (n=23 each) | 30.4% / 30.4% / 43.5% (n=23 each) |
| Pooled | 45.2% / 43.9% / 40.5% (n≈41 each) | 35.7% / 39.0% / 54.8% (n≈41 each) |

No pattern: slope is non-monotone on 1h and flat pooled; the width gradient
pooled (35.7% → 54.8%) is weak (z ≈ 1.8, p ≈ 0.07, post-hoc slice, n ≈ 41
per cell) and absent on 1h. Touch-respect by tercile is likewise flat:
slope 43.1% / 63.2% / 50.0% (non-monotone), width 51.0% / 51.9% / 54.7%.
**Nothing in slope or width rescues the channel.**

## Verdict

The user's channel definition of a wave **does not hold up** on our data:

1. Channels are rarer in real markets than in a random walk (0.43 vs 0.60
   per coin/month on 1h; 0.35 vs 0.57 on 4h).
2. Touches respect the line no better than arbitrary lines — pooled 52.5%
   against bases of 48.8–57.7% — and on 4h significantly worse than a random
   walk's channels (39.4% vs 60.6%).
3. Breakouts do not continue; on 1h they reverse (34.8% continuation,
   consistent in both halves, mean −0.83% per event).

What survives is the same lesson as every other batch in this series:
direction is a coin flip, and the one repeatable deviation is a *reversal*,
not a continuation. The 1h breakout fade (65% reversal) is a follow-up
candidate only — it needs its own out-of-sample test with a stop/TP
structure and costs before it is anything more than an observation.

Caveats: (a) this falsifies the *mechanical* channel definition, not every
trader's judgement — but that judgement is unfalsifiable in its usual form;
(b) one active channel at a time and frozen lines are simplifications — a
re-fitting channel could behave differently, but re-fitting introduces
lookahead and was deliberately excluded; (c) touch events overlap in time,
so effective n is smaller than the headline n; (d) 4h touch n = 66 is small;
(e) the 1h breakout-reversal finding is one of several tests run, so the
multiple-testing caveat applies.

## Incidents

1. First GBM null run died after seed 0 with `TypeError: dict() got
   multiple values for keyword argument 'channels'` (the summary dict
   already contained the key). Fixed; rerun clean.
2. The two crashed seed-0 runs produced *different* GBM numbers because
   `gbm_bars` used `abs(hash(coin))` and Python string hashing is
   randomised per process. Fixed with deterministic per-coin seeds
   (`seed * 10000 + coin_index * 131 + 7`); only the deterministic rerun
   (5 seeds) is reported.
3. The line-level race bias (see "One definition correction" above) was
   caught in the smoke test and fixed before the full run.
