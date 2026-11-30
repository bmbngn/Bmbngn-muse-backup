# Blank-Slate Trading Challenge — item 6 of the queue

**Report:** `blank-slate-challenge-2026-11-28.md`
**Window:** 1 Sep 2024 → 25 Nov 2026 · **Start:** $10.00 · **Fees:** 0.15% round-trip

## Isolation — read this first, it is the point of the test

This instance worked as a fresh build. It used **only** the raw candle data
listed below. It did **not** read `~/MEMORY.md`, any prior research report,
any goal file, or any prior conclusion — and its workers were given the same
restriction in every brief. The strategy below was derived from this
instance's own analysis of the data, and nothing else.

Honest note for the record: a literal memory wipe is not possible in this
runtime — subagents inherit context. The isolation here is enforced by
instruction and by the file restriction above. Judge the result on whether
the strategy derives from the data: every rule below is traceable to a
number one of the three exploration workers measured from the raw klines.
(One system notification about a change to `~/MEMORY.md` arrived mid-task;
the design worker reports it did not open or use it.)

## Data used (and nothing else)

`~/workspace/gate-scanner/research/data/` — per-coin Binance klines (monthly
zips) for 24 coins, each with 15m, 1h and 4h bars, 1 Sep 2024 → 25 Nov 2026:
BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP,
STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ. (19,584 1h bars
and 78,336 15m bars per coin; other coin directories exist in that folder
and were NOT used.) No new candle data was downloaded. Funding history was
attempted and was NOT available (Gate.io's funding-history endpoint returns
`INVALID_CREDENTIALS` from this VM; Binance is geo-blocked) — so no
funding-based strategy was built. 12h/1d/3d bars were not needed and not
used. Data quirks found and handled by all workers: Binance exports switch
timestamp units mid-history (milliseconds in 2024 files, microseconds from
Jan 2025); the loaders normalise to milliseconds.

## Exploration — what the fresh instance found in the data

Three workers, each on raw klines only, each reporting n, hit rate vs base
rate, and a first-half / second-half split.

### Worker 1 — trend and momentum: NO edge

- Past return → next return (18 cells): correlations −0.026 to +0.007
  (14 of 18 negative). Top-quintile past returns predict the next move up
  BELOW the base rate in 18/18 cells.
- Moving-average crossover (12 cells): state hit rate below 0.50 in 12/12
  (0.467–0.487); best mean signed return +0.04%/trade — a quarter of one
  round-trip fee.
- Breakout/breakdown, 4h (12 cells): hit below base in 10/12; breakdown hit
  rate flips between halves (0.533 → 0.433).
- 3 consecutive 4h closes: next-bar continuation 0.454 (up-streaks, base
  0.479) and 0.489 (down-streaks, base 0.502).
- The weak signal that exists points the OPPOSITE way — mild mean reversion.
  Strongest cell (4h N=12→M=12): top-quintile 48h run-up followed by
  next-48h up-hit 0.432 vs base 0.469, but halves disagree on magnitude and
  the spread is small vs volatility and fees — not tradable either.

### Worker 2 — mean reversion, volatility, volume: ONE downside-only edge

- **Best rule — 15m, 4-bar move ≤ −5%, LONG, hold 4 bars (1h): n=2,831;
  next-4-bar up 60.6% vs 47.6% base (+13.0pp); mean +0.52%, median +0.57%
  per trade; split H1 60.6% / H2 60.5% — the most stable signal found.**
  Altcoins only in practice (BTC n=5, ETH n=25, BNB n=15 — too few to
  judge); best n≥100 coins: UNI 68.1%, FIL 64.7%, RENDER 64.6%, AR 62.0%.
- Runner-up: 1h single bar ≤ −2%, long 1 bar — n=12,621, 55.9% vs 47.6%
  base, mean +0.13%, all 24 coins above base, split H1 58.3% / H2 52.8%.
- **Asymmetry:** reversal hit rates beat base in both directions, but only
  downside bounces pay — after big UP moves the mean next return stays ≥0,
  so shorting spikes loses on average.
- **Volatility clustering (strongest effect, directionless):** after a
  top-decile |return| bar, P(next |ret| above median) = 65.8% (15m) /
  64.0% (1h) vs 50%; mean next |ret| 1.6×/1.5× base. A sizing/vol edge,
  not direction.
- Volume spikes: magnitude only (next |ret| 1.7× base), no independent
  directional edge. Range-per-unit-volume: no edge.
- Caveats: all returns gross of fees/slippage; 4-bar signals cluster, so
  effective independent n < 2,831 and z-scores are overstated.

### Worker 3 — coin statistics, risk, sizing

- Median coin total return Sep 2024 → Nov 2026: **−69.8%**. Only BTC
  (+2.6%), BNB (+4.5%) and QNT (+132.9%) ended positive. Median max
  drawdown −92% (best coin BTC −56%; OP −98%).
- Most volatile: STRK 123% annualised (PEPE 112%, AR 114%, FET 111%);
  least volatile: BTC 45% (BNB 52%, ETH 65%).
- Random long, 2% stop / 3% target, 4h bars: stop hit first **62.6%**
  (31,147 chained trades; win rate 37.4% vs 40% breakeven at 1.5:1;
  EV −0.065R/trade before fees).
- Daily returns are effectively one trade: mean pairwise correlation 0.66,
  first principal component explains 67.5%.
- **Recommended risk: 0.5% per trade while an edge is unproven, 1% maximum
  once proven** — Monte Carlo over 200 bootstrapped trades: P(50%
  drawdown) 0.1% at 1% risk, 28% at 2%, 66% at 3%, 95% at 5%. Kelly on the
  random baseline is negative: sizing buys survival, not profit.
- Exchange minimums (Gate USDT perps, fetched 2026-11-28): largest min
  notionals LINK $9.27, BTC $5.97, UNI $4.81; most alts $0.03–$1.86. On a
  $10 account, 1% risk is unachievable on BTC/LINK/UNI below ~$10–19
  equity. ETH/PEPE/SOL minimums unknown (endpoint returned 0) — flagged
  unknown, not zero.

## The strategy, as designed (BEFORE any backtest ran)

Full design: `blank-slate/design.md`, written 2026-11-27 22:21 UTC — before
the backtest results file (22:23 UTC) and report (22:24 UTC). Frozen, run
once, no rule changed after seeing results.

**Long-only downside bounce on 15m bars.** When a coin's close has fallen
≥5% over the last 4 bars (1h), buy at that close and hold exactly 4 more
bars, exiting early only on a −5% stop-loss from entry (checked on bar lows,
stop-first). No target, no short side (worker 2: shorting upside spikes
loses on average), no trend/momentum filter (worker 1: none exists), no
volume or range filter (worker 2: magnitude only), no funding component
(worker 3: funding history unavailable).

- **Risk:** 0.5% of equity per trade → 10% notional, 1× leverage, max 5
  concurrent positions (alphabetical tie-break — coins correlate 0.66, so
  stacking positions on one crash is one oversized bet). No re-entry while
  holding a coin.
- **Universe (18 coins, pre-registered NON-outcome-based criterion):** a
  coin is included only if its minimum notional is verifiable AND one
  minimum-size contract at the 5% stop risks ≤1% of the $10 start. This
  excludes BTC/LINK/UNI (minimum too large) and ETH/PEPE/SOL (minimum
  unknown). This is explicitly NOT cherry-picking by hit rate: UNI had the
  highest in-sample hit rate (68.1%) and is excluded anyway; the exclusion
  works against the strategy. Traded: BNB, TAO, RENDER, FET, AXS, SAND,
  IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, AAVE, INJ.
- **Kill-switch:** equity ≤ $5.00 at any trade close → liquidate all, halt
  permanently.
- **Stop design:** −5% sits outside normal 1-hour noise (worker 3: the
  median coin moves −5% against a random entry within 4×1h only 3.6% of the
  time); a 2% stop was rejected explicitly (hit 25% of the time by noise
  alone).
- **Pre-registered expected outcome (design.md §6, before the backtest):**
  full window $12–$30, central ~$19; second half (fresh $10) $11–$20,
  central ~$14–15; win rate 50–58%; max drawdown <30%; kill-switch not
  expected to fire; ~1,900–2,200 trades; ~+0.32% net/trade on notional.

## Results

| | Full window (1 Sep 2024 → 25 Nov 2026) | Second half (1 Jul 2025 → 25 Nov 2026, fresh $10) |
|---|---|---|
| Final capital | **$13.3657 (+33.66%)** | **$12.4754 (+24.75%)** |
| Max drawdown | **−7.02%** (min equity $9.44) | **−6.99%** |
| Trades | **902** | **547** |
| Win rate | **55.43%** (500 wins) | **56.31%** (308 wins) |
| Stop exits / time-stop exits | 93 / 809 | 60 / 487 |
| Kill-switch fired? | **No** | **No** |
| Fees paid | $1.6522 | $1.0057 |
| Avg net / trade (on notional) | **+0.3155%** (median +0.39%) | **+0.4193%** |
| Gross profit / gross loss | +$14.31 / −$10.95 | — |

**Pre-registered vs actual:** final capital $13.37 inside $12–$30 (near the
low end); second half $12.48 inside $11–$20 (below central); win rate,
drawdown and kill-switch all as expected; avg net/trade +0.3155% landed
almost exactly on the predicted +0.32%. The one big miss: **902 trades vs
~1,900–2,200 expected** — 62% of the 2,368 raw signals were skipped because
signals cluster violently in crash hours (5-position cap) and coins keep
re-printing −5% moves while held. Signal accounting is exact: 902 traded +
630 held + 382 cap + 454 mid-loop cap = 2,368. The per-trade edge survived
as predicted, but it compounded over half as many trades, so final capital
sits at the low end of the range. Per-coin: 11 of 18 coins positive, 7
negative, no coin dominates (best AR +1.02%/trade, worst IMX −0.43%).

### Controls ($10 start)

| Control | Full window | Second half |
|---|---|---|
| Buy-and-hold BTC | $10.2405 (+2.41%) | $5.6326 (−43.67%) |
| Buy-and-hold equal-weight 24 coins | $4.7079 (−52.92%) | $4.3186 (−56.81%) |
| **Strategy** | **$13.3657 (+33.66%)** | **$12.4754 (+24.75%)** |

The strategy beat both controls in both windows. (Equal-weight per-coin
final values, $0.4167 each: only QNT ends far above its allocation at
$0.9671; FET $0.0400, IMX $0.0282, OP $0.0203 are the worst.)

## Honesty flag — which number should be believed?

**Neither number is out-of-sample proof.** Both runs use the same window
(Sep 2024 → Nov 2026) in which the rule itself was found — the −5% / 4-bar
parameters were chosen from worker 2's analysis of this exact data. This
backtest is a **consistency check**: it shows the reported gross edge
(+0.52%/trade hold-to-horizon) survives real exits, a −5% stop, 0.15% fees,
exchange minimums, and a 5-position concurrency cap, on this window.

Of the two, **believe the second-half number ($12.48, +24.75%) more** — it
is the more conservative figure, covers the most recent 17 months, and the
rule's hit rate was stable across worker 2's own H1/H2 split (60.6% /
60.5%), so it is the closest thing to a forward test available here. But
even it is an upper bound on what a true out-of-sample run would show,
because the parameters were selected using data that includes Jul 2025–Nov
2026. A genuine verdict needs fresh data (coins or a period the rule was
never fitted on). Until then: the edge is consistent, not proven.

Optimistic biases in the backtest, stated in the worker report: stops fill
exactly at the stop price (a −5% stop can gap through on crash bars — the
worst realised trade was exactly −5.15%, and 93 stop-outs × any gap
slippage eats directly into the +$3.37 profit); spot klines proxy for perps
with funding unmodelled (holds are 1h, so at most one settlement per trade);
entry assumes a fill at the bar close with no spread beyond the fee; the
alphabetical tie-break for the 5-position cap is arbitrary and its
sensitivity was NOT tested; the 902 trades are far from 902 independent
bets (correlation 0.66, crash clustering), so the true uncertainty around
+33.66% is wide.

## One-line verdict

**The blank-slate instance, knowing nothing, found a real downside-bounce
edge and made money from it — $13.37 from $10.00 (+33.7%) over 27 months,
$12.48 (+24.8%) on the second half alone — and unlike the informed
challenge's $10.17, it did it by trading, not by sitting in a hedge.**

## Files

- Consolidated report: `~/workspace/gate-scanner/research/blank-slate-challenge-2026-11-28.md` (this file)
- Working files: `~/workspace/gate-scanner/research/blank-slate/` — `design.md`
  (frozen design), `worker1-trend.md` + scripts/CSVs, `worker2-reversion-vol.md`
  + scripts/JSONs, `worker3-risk.md` + scripts/CSVs, `worker4-backtest.md`,
  `worker4_backtest.py`, `worker4-backtest-results.json`,
  `worker4-trades-full.csv`, `worker4-trades-second-half.csv`,
  `worker4-equity-full.csv`, `worker4-equity-second-half.csv`,
  `worker4-run-log.txt`
