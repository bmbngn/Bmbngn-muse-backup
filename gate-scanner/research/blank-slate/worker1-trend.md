# Worker 1 — Trend and Momentum (blank-slate)

**Data only:** Binance spot klines from `~/workspace/gate-scanner/research/data/`
(24 coins × 1h/4h, monthly zips; 15m used for one spot check). No prior report,
memory file, or conclusion was read. **Window:** 1 Sep 2024 → 25 Nov 2026 (UTC).
**Coverage:** every coin has the full window — 19,584 1h bars and 4,896 4h bars
each (first bar 2024-09-01 00:00 UTC, last 1h bar 2026-11-25 23:00, last 4h bar
2026-11-25 20:00). **Coins (24):** BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER,
FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI,
AAVE, INJ.

**Script:** `worker1_trend.py` (same folder). **Numbers:**
`worker1-trend-results.json`, `worker1-test{1,2,3,4}-{pooled,percoin}.csv`,
`worker1-test1-15m.csv`.

## Methods (thresholds fixed before running)

- **Entry:** at the close of bar `t`. Forward return = `close[t+M]/close[t] − 1`.
  Every signal uses only bars closed at or before `t` — no lookahead.
- **Base rate:** unconditional P(next-M-bar return > 0) pooled over all bars/coins
  (for short-side tests, P(next < 0)). Hit rate is only reported for n ≥ 100.
- **Split:** first half < 2025-10-14 00:00 UTC; second half ≥ that date.
- **Test 1 quintiles:** past-return quintiles computed per coin on its full-sample
  distribution. The grouping cutoffs use full-sample quantiles; the signal
  direction itself is causal. Top-quintile = largest 20% of past-N returns.
- **z-scores:** binomial z of hit rate vs base rate using nominal n. **Caution:**
  forward windows overlap (especially M = 12), so effective n is smaller than
  nominal n and z-scores are overstated. Treat |z| < ~5 as weak.
- **Returns are gross of fees.** A retail round trip costs ~0.15%; any mean
  edge below that per trade is not tradable.
- **Data quirk found:** Binance exports switch timestamp units across files —
  milliseconds (13 digits) in 2024 files, microseconds (16 digits) from Jan 2025.
  The loader normalises to ms. A first run that missed this loaded only Sep–Dec
  2024; all numbers below are from the corrected full-window run.

## Test 1 — Past-N return → next-M return

Pooled over 24 coins. `corr` = Pearson corr(past-N return, next-M return);
`topQ hit` = P(next > 0 | past return in top quintile); `base` = P(next > 0).

### 1h bars (n ≈ 469k per cell)

| N | M | corr | sign-agree | topQ hit | base | topQ mean next | botQ mean next | h1 topQ hit | h2 topQ hit |
|---|---|------|-----------|----------|------|----------------|----------------|-------------|-------------|
| 4 | 1 | −0.004 | 0.460 | 0.458 | 0.476 | +0.01% | +0.01% | 0.465 | 0.449 |
| 4 | 4 | −0.003 | 0.473 | 0.466 | 0.480 | +0.02% | +0.01% | 0.476 | 0.453 |
| 4 | 12 | −0.013 | 0.481 | 0.471 | 0.481 | +0.05% | +0.04% | 0.498 | 0.439 |
| 12 | 1 | −0.012 | 0.464 | 0.458 | 0.476 | +0.00% | +0.02% | 0.470 | 0.443 |
| 12 | 4 | −0.013 | 0.474 | 0.465 | 0.480 | +0.02% | +0.02% | 0.484 | 0.441 |
| 12 | 12 | −0.001 | 0.485 | 0.472 | 0.481 | +0.09% | −0.02% | 0.500 | 0.436 |
| 24 | 1 | −0.010 | 0.465 | 0.459 | 0.476 | −0.01% | +0.02% | 0.468 | 0.446 |
| 24 | 4 | −0.014 | 0.469 | 0.459 | 0.480 | +0.00% | +0.05% | 0.472 | 0.441 |
| 24 | 12 | −0.007 | 0.476 | 0.463 | 0.481 | +0.04% | +0.12% | 0.482 | 0.435 |

### 4h bars (n ≈ 117k per cell)

| N | M | corr | sign-agree | topQ hit | base | topQ mean next | botQ mean next | h1 topQ hit | h2 topQ hit |
|---|---|------|-----------|----------|------|----------------|----------------|-------------|-------------|
| 4 | 1 | +0.007 | 0.473 | 0.468 | 0.479 | +0.07% | −0.03% | 0.486 | 0.444 |
| 4 | 4 | +0.002 | 0.480 | 0.469 | 0.480 | +0.08% | +0.01% | 0.490 | 0.441 |
| 4 | 12 | +0.001 | 0.487 | 0.463 | 0.469 | +0.28% | +0.13% | 0.484 | 0.436 |
| 12 | 1 | −0.002 | 0.480 | 0.472 | 0.479 | +0.04% | +0.01% | 0.479 | 0.462 |
| 12 | 4 | +0.001 | 0.484 | 0.464 | 0.480 | +0.11% | +0.03% | 0.479 | 0.443 |
| **12** | **12** | **−0.026** | 0.474 | **0.432** | 0.469 | **−0.16%** | **+0.54%** | 0.455 | 0.399 |
| 24 | 1 | −0.005 | 0.478 | 0.471 | 0.479 | +0.04% | +0.04% | 0.480 | 0.459 |
| 24 | 4 | −0.013 | 0.477 | 0.460 | 0.480 | +0.04% | +0.19% | 0.479 | 0.431 |
| 24 | 12 | −0.018 | 0.481 | 0.457 | 0.470 | +0.06% | +0.56% | 0.485 | 0.415 |

### 15m spot check

| N | M | n | corr | sign-agree | topQ hit | base | topQ mean next |
|---|---|---|------|-----------|----------|------|----------------|
| 12 | 4 | 1,879,680 | −0.022 | 0.458 | 0.456 | 0.476 | −0.00% |
| 24 | 4 | 1,879,392 | −0.012 | 0.463 | 0.456 | 0.476 | −0.00% |

**Read:** correlations are ~0 everywhere (−0.026 to +0.007 pooled; 14 of 18
cells negative). **In all 18 cells the top-quintile hit rate is BELOW the base
rate** — big up moves are followed by up moves *less* often than average.
Sign agreement is 0.46–0.51, mostly below 0.50. That is mild **mean reversion**,
not momentum. The strongest cell is 4h N=12 → M=12 (48h run-up → next 48h):
top-quintile mean −0.16% vs bottom-quintile +0.54% (0.70 pp spread), topQ hit
0.432 vs base 0.469, and it is broad-based — 21 of 24 coins have topQ hit below
their own base (worst: FIL 0.348, PEPE 0.392, STRK 0.403, THETA 0.407, POLYX
0.416). But the halves disagree on magnitude (h1 topQ 0.455, h2 0.399), and the
0.70 pp spread over 48h is small next to 4h-bar volatility and two legs of fees.

**Per-coin:** no coin shows momentum. Best pooled correlations per coin are
tiny (1h N=12 M=4: best ETH +0.014; worst POLYX −0.055). The one outlier is
QNT on 4h (corr +0.11 to +0.19 at M=12), but its top-quintile *hit rate* is
still below base (0.427 vs 0.450 at N=12 M=12) — the positive correlation is
driven by return magnitude (fat right tail: topQ mean +1.64%), not direction —
and on 1h QNT is flat/negative (corr −0.03 to +0.07). Not a tradable rule.

## Test 2 — Moving-average crossover

Long if close > N-bar SMA, short if close < SMA. `state` = always positioned by
MA side; `event` = enter only on the bar where the cross freshly happens.
Hit = trade direction matches sign of next-M return. Base for a directional
call is 0.50.

| TF | SMA | M | state n | state hit | state mean/trade | always-long mean | event n | event hit | event mean/trade | h1 state hit/mean | h2 state hit/mean |
|----|-----|---|---------|-----------|------------------|------------------|---------|-----------|------------------|-------------------|-------------------|
| 1h | 20 | 1 | 469,271 | 0.467 | −0.00% | −0.00% | 57,162 | 0.461 | −0.00% | 0.475 / +0.00% | 0.458 / −0.01% |
| 1h | 20 | 4 | 469,199 | 0.478 | +0.01% | −0.00% | 57,162 | 0.485 | −0.01% | 0.490 / +0.03% | 0.466 / −0.02% |
| 1h | 20 | 12 | 469,007 | 0.487 | +0.03% | −0.01% | 57,138 | 0.492 | −0.01% | 0.498 / +0.06% | 0.475 / +0.01% |
| 1h | 50 | 1 | 468,765 | 0.470 | −0.00% | −0.00% | 35,504 | 0.456 | −0.00% | 0.479 / +0.00% | 0.461 / −0.00% |
| 1h | 50 | 4 | 468,693 | 0.478 | +0.00% | −0.00% | 35,497 | 0.478 | −0.01% | 0.486 / +0.02% | 0.471 / −0.01% |
| 1h | 50 | 12 | 468,501 | 0.484 | +0.03% | −0.01% | 35,480 | 0.489 | −0.03% | 0.491 / +0.04% | 0.478 / +0.03% |
| 4h | 10 | 1 | 117,175 | 0.475 | +0.00% | −0.00% | 20,987 | 0.474 | +0.01% | 0.485 / +0.02% | 0.465 / −0.01% |
| 4h | 10 | 4 | 117,103 | 0.486 | +0.04% | −0.02% | 20,963 | 0.491 | +0.06% | 0.491 / +0.02% | 0.482 / +0.06% |
| 4h | 10 | 12 | 116,911 | 0.486 | −0.00% | −0.05% | 20,944 | 0.506 | +0.14% | 0.485 / −0.03% | 0.487 / +0.02% |
| 4h | 20 | 1 | 116,996 | 0.476 | −0.00% | −0.00% | 14,217 | 0.473 | −0.01% | 0.483 / +0.01% | 0.469 / −0.01% |
| 4h | 20 | 4 | 116,924 | 0.483 | +0.01% | −0.02% | 14,207 | 0.494 | +0.05% | 0.486 / −0.01% | 0.481 / +0.03% |
| 4h | 20 | 12 | 116,732 | 0.478 | −0.08% | −0.05% | 14,178 | 0.501 | +0.17% | 0.477 / −0.13% | 0.480 / −0.04% |

**Read:** state hit rate is below 0.50 in **12 of 12** cells; event hit below
0.50 in 10 of 12 (the two exceptions, 4h SMA10/SMA20 at M=12, are 0.506/0.501
— a coin flip). Mean signed return per trade is −0.08% to +0.04% for the state
version — essentially zero, and the best (+0.04%, 4h SMA10 M=4) is a quarter of
one round-trip fee. The best event cell (+0.17%/trade, 4h SMA20 M=12) is
contradicted by its own state version (−0.08%) and barely covers one fee.
Per-coin: best state hit in any cell ≤ 0.515 (ARB, 4h SMA10 M=12) and best
state mean ≤ +0.31%/trade (PEPE, same cell, hit 0.489). No coin, no SMA, no
hold length works.

## Test 3 — Breakout / breakdown (4h)

Close above the highest high (breakout) or below the lowest low (breakdown) of
the prior N bars; hold M bars. Base = unconditional P(next > 0) / P(next < 0).

| Kind | N | M | n | hit | base | mean next | z | h1 hit | h2 hit |
|------|---|---|---|-----|------|-----------|---|--------|--------|
| breakout | 12 | 1 | 7,176 | 0.460 | 0.479 | +0.09% | −3.3 | 0.470 | 0.447 |
| breakdown | 12 | 1 | 7,918 | 0.482 | 0.502 | −0.06% | −3.5 | 0.533 | 0.433 |
| breakout | 12 | 4 | 7,176 | 0.484 | 0.480 | +0.28% | +0.6 | 0.508 | 0.451 |
| breakdown | 12 | 4 | 7,884 | 0.492 | 0.511 | −0.15% | −3.5 | 0.529 | 0.455 |
| breakout | 12 | 12 | 7,176 | 0.451 | 0.469 | +0.28% | −3.1 | 0.469 | 0.426 |
| breakdown | 12 | 12 | 7,857 | 0.496 | 0.526 | −0.07% | −5.4 | 0.500 | 0.492 |
| breakout | 24 | 1 | 4,833 | 0.458 | 0.479 | +0.10% | −3.0 | 0.469 | 0.442 |
| breakdown | 24 | 1 | 4,989 | 0.481 | 0.502 | −0.07% | −3.0 | 0.536 | 0.430 |
| breakout | 24 | 4 | 4,833 | 0.489 | 0.480 | +0.38% | +1.2 | 0.520 | 0.445 |
| breakdown | 24 | 4 | 4,976 | 0.484 | 0.511 | −0.12% | −3.9 | 0.533 | 0.439 |
| breakout | 24 | 12 | 4,833 | 0.464 | 0.469 | +0.59% | −0.7 | 0.497 | 0.417 |
| breakdown | 24 | 12 | 4,975 | 0.475 | 0.526 | **+0.17%** | −7.3 | 0.497 | 0.455 |

**Read:** hit rate is below base in **10 of 12** cells. Breakouts do not
continue: at M=1 and M=12 they reverse slightly (hit 0.45–0.46 vs base ~0.47–
0.48). Breakdowns are worse — below base in 5 of 6 cells, and the M=12
breakdown mean return is *positive* (+0.17% after a breakdown, N=24), i.e.
wrong-signed. Halves are unstable: breakdown N=12 M=1 is 0.533 in h1 but 0.433
in h2 — a sign flip. Breakout mean returns look positive (+0.28% to +0.59% at
longer holds) only because of skew: the median breakout still loses direction
(hits < 50%) while a few large up moves drag the mean up. Per-coin best hits
(ARB 0.513 breakout N=12 M=1; FET 0.543 breakdown N=12 M=1; RENDER 0.540
breakout N=24 M=4) are the expected maxima over 24 coins × 12 cells with
n ≈ 200–360 each — no coin repeats as best across cells. No breakout edge.

## Test 4 — Trend persistence: 3 consecutive same-direction 4h closes

| Streak | M | n | continuation | base | mean next | z | h1 cont | h2 cont |
|--------|---|---|--------------|------|-----------|---|---------|---------|
| 3 up | 1 | 12,093 | 0.454 | 0.479 | +0.00% | −5.7 | 0.463 | 0.442 |
| 3 down | 1 | 14,082 | 0.489 | 0.502 | −0.04% | −3.0 | 0.504 | 0.474 |
| 3 up | 4 | 12,093 | 0.484 | 0.480 | +0.25% | +0.7 | 0.512 | 0.449 |
| 3 down | 4 | 14,057 | 0.514 | 0.511 | −0.22% | +0.7 | 0.499 | 0.530 |

**Read:** after 3 up closes, the next 4h bar goes up only 45.4% of the time
(vs 47.9% base) — continuation is *below* chance in both halves. After 3 down
closes, 48.9% vs 50.2% base. At 4 bars both are at base. Per-coin, no coin
continues up more than 48.7% of the time after 3 ups (best ARB 0.487, n=555);
after 3 downs the best is AAVE 0.531 (n=631) but the pooled rate says no edge
and the h1/h2 split for down3-M1 flips (0.504 / 0.474). Streaks reverse
slightly at 1 bar and are noise at 4 bars.

## Bottom line

**No trend/momentum edge found.** Across 18 past-return cells, 12 MA-crossover
cells, 12 breakout/breakdown cells, and 4 streak cells:

- Past returns do not predict future returns in the momentum direction.
  Pooled correlations are −0.026 to +0.007. The top-quintile hit rate is below
  base in **18 of 18** cells. If anything the data leans the other way.
- MA crossovers lose direction: state hit < 0.50 in 12/12 cells, mean
  +0.04%/trade at best — untradable after fees.
- Breakouts/breakdowns hit below base in 10/12 cells, with a half-to-half sign
  flip on breakdowns. Their positive mean returns are skew, not edge.
- 3-bar streaks continue *less* often than base at 1 bar and at base at 4 bars.

The single strongest pattern is a **reversal, not momentum**: after a
top-quintile 48h run-up (4h bars, N=12), the next 48h goes up only 43.2% of
the time (base 46.9%), top-quintile mean −0.16% vs bottom-quintile +0.54%,
broad-based across 21/24 coins. As a fade rule it would be: short (or skip
longs) after a top-quintile 48h run-up, hold 48h. But the halves disagree on
magnitude (h1 0.455, h2 0.399), the spread is 0.70 pp over 48h against
multi-percent 4h volatility, and overlapping windows inflate the nominal
significance — I would not call this a tradable edge either. The honest
summary is: **price-only trend/momentum does not predict 1–48h moves in this
data; the weak signal that exists points to mean reversion, and it is too
small and too unstable to trade.**

## Caveats

- Overlapping forward windows (M > 1) mean nominal n overstates independent
  observations; z-scores are upper bounds on significance.
- Quintile cutoffs use full-sample quantiles (grouping only); signals are causal.
- Gross returns; no fees, spread, or funding. Spot klines, not perps.
- All 24 coins traded the full window, so no survivorship filtering was needed.
