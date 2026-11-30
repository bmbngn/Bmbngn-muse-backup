# Worker 4 — Design (blank-slate): downside-bounce long

**Written BEFORE any backtest ran.** This design is frozen. The backtest that
follows is a single run of exactly these rules. If the engine has a bug, only
the bug may be fixed — no rule may change after seeing results.

**Inputs used:** only `worker1-trend.md`, `worker2-reversion-vol.md`,
`worker3-risk.md` (this test's own exploration) and the raw candle files in
`~/workspace/gate-scanner/research/data/`. No other report, memory file, goal
file, or prior conclusion was read.

## 1. Strategy in one paragraph

Long-only mean-reversion on sharp intraday drops: on 15-minute bars, when a
coin's close has fallen 5% or more over the last 4 bars (1 hour), buy it at
that bar's close and hold for exactly 4 more bars (1 hour), exiting early
only if price falls a further 5% from entry (stop-loss). No short side (worker
2: shorting upside spikes loses on average — mean next return after up moves
stays ≥ 0), no trend/momentum filter (worker 1: none exists), no volume or
range filter (worker 2: magnitude only, no direction), no funding component
(worker 3: funding history was unavailable — do not build what the data
cannot support).

## 2. Entry (exact)

- **Timeframe:** 15m bars, Binance spot klines (the only data available;
  venue in reality would be Gate USDT perps — basis/funding not modelled).
- **Trigger:** at the close of bar `t`, `close(t)/close(t−4) − 1 ≤ −0.05`.
  Entry price = `close(t)`.
- **Warmup:** the rule needs 5 closes (t−4 … t), so the first tradeable bar
  is index 4 of each coin's series; no signal before that.
- **No re-entry:** a new signal on a coin with an open position in that coin
  is ignored.
- **Concurrency cap:** maximum **5 open positions** at once. Worker 3: mean
  pairwise correlation is 0.66 and the first principal component explains
  67.5% of variance — these coins are effectively one trade, so stacking 10+
  simultaneous positions on the same crash would be one oversized bet, not
  diversification. If more than the free slots signal on the same bar,
  signals are taken in alphabetical coin order (deterministic, pre-registered;
  NOT by drop size or any outcome-related ranking).
- **No lookahead:** entry uses only bars closed at or before `t`.

## 3. Exits (exact)

Worker 2 reported hold-to-horizon returns only, so exits are designed here
from worker 3's adverse-move distribution — not tuned to any backtest.

- **Stop-loss: −5% from entry.** Checked on the low of each holding bar
  (`t+1` … `t+4`): if `low ≤ entry × 0.95`, exit at `entry × 0.95`. Why 5%:
  worker 3's table shows the median coin moves −5% against a random entry
  within 4×1h only 3.6% of the time (and within a single hour, less) — a 5%
  stop sits outside normal 1-hour noise, so it should rarely fire on noise
  and mostly catch genuine continuation crashes. A 2% stop is rejected
  explicitly: worker 3 shows it is hit 25% of the time within 4h by noise
  alone on the median alt. A stop at the stop price is assumed (optimistic —
  worker 3 warns a 2% stop gaps through on −10% to −30% bars; a −5% stop can
  gap too, so real losses on stop-outs would be worse than modelled).
  If the stop bar is also the time-stop bar, the stop takes precedence
  (conservative, same convention as worker 3 §3).
- **Target: none.** The reported edge IS the 4-bar mean (+0.52% gross,
  median +0.57%); a target would amputate the right tail that the mean
  depends on. Winners run to the time-stop.
- **Time-stop: exit at the close of bar `t+4`** (exactly worker 2's horizon).
- **End of data:** any position still open at the last bar is liquidated at
  the last close and counted as a trade.

## 4. Sizing, leverage, minimums

- **Risk: 0.5% of current equity per trade** (worker 3's recommendation while
  an edge is unproven — and this edge is unproven: gross-of-fees only, found
  on this same window). Stop is 5%, so **notional = 0.5% / 5% = 10% of
  current equity** per trade.
- **Leverage: 1× (none).** Margin per trade = notional = 10% of equity;
  5 concurrent positions = 50% of equity in margin. No liquidation risk.
- **Minimum notionals (Gate USDT perps, worker 3 §4c, fetched 2026-11-28):**
  notional per trade = `max(10% of current equity, coin's minimum notional)`.
  Safety valve: if `5% × notional > 2% of current equity`, skip the trade.
- **Universe (pre-registered, NON-outcome-based criterion):** a coin is
  included only if its minimum notional can be verified AND one minimum-size
  contract at the 5% stop risks ≤ 1% of the $10 starting equity. This
  excludes, on structural grounds only:
  - BTC ($5.97 min → $0.30 risk = 3.0%), LINK ($9.27 → $0.46 = 4.6%),
    UNI ($4.81 → $0.24 = 2.4%) — minimum too large for the sizing rule.
  - ETH, PEPE, SOL — minimum **unknown** (Gate endpoint returned
    order_size_min = 0 for these; worker 3 flags unknown, not zero). Cannot
    verify the sizing rule, so excluded rather than assumed.
  - This is explicitly NOT cherry-picking by hit rate: UNI had the highest
    reported in-sample hit rate (68.1%) and is excluded anyway; PEPE (n=200)
    is excluded anyway. The exclusion works against the strategy, which is
    the honest direction for a structural filter.
  - **Traded universe (18 coins):** BNB, TAO, RENDER, FET, AXS, SAND, IMX,
    ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, AAVE, INJ.
  - Minimum notionals used: BNB $0.55, TAO $1.86, RENDER $1.40, FET $0.13,
    AXS $0.06, SAND $0.03, IMX $0.09, ARB $0.11, OP $0.07, STRK $0.03,
    PENDLE $1.21, QNT $1.47, POLYX $0.27, FIL $0.01, AR $0.23, THETA $0.14,
    AAVE $0.95, INJ $0.63. (At $10 start, TAO's minimum forces $1.86
    notional = 0.93% risk — above the 0.5% design but below the 1% inclusion
    cap; accepted and disclosed. As equity grows, the 10%-of-equity rule
    takes over.)
  - Universe is FIXED for the whole backtest — no coin is re-included later
    even if equity grows enough to afford it.
- **Fees: 0.15% round-trip** (0.075% of notional at entry, 0.075% of exit
  notional at exit), charged on every trade. No slippage modelled beyond
  the stop-fill assumption above (flagged as optimistic).

## 5. Kill-switch

**If equity falls to $5.00 or below (a 50% drawdown from the $10 start) at
any trade close, stop all trading permanently.** Any open positions are
liquidated at the current bar close and the run ends in cash. Rationale:
worker 3's Monte Carlo says at 0.5% risk the chance of a 50% drawdown over
200 trades is ~0% on the random baseline — reaching $5.00 would mean the
edge is not merely absent but actively harmful (or the market regime has
broken the rule), and continued trading would be doubling down on a falsified
premise. The kill-switch level is checked after every trade close.

## 6. Pre-registered expected outcome (before the backtest)

Worker 2's headline numbers for the raw rule (24 coins pooled): n = 2,831
signals, mean next-4-bar return +0.52% gross (95% CI roughly +0.34% to
+0.70% from t = 5.9, sd 4.74%), hit rate 60.6%, split H1 60.6% / H2 60.5%.
Removing the 6 excluded coins removes ~463 signals (BTC 5, ETH 25, PEPE 200,
SOL 38, LINK 79, UNI 116), leaving ~2,368 raw signals; no-re-entry skips and
the 5-position cap should trim this to roughly **1,900–2,200 trades**.

Expected net per trade on notional: +0.52% gross − 0.15% fees − ~0.05%
stop-drag (the −5% stop converts a few would-be recoveries into full stop
losses, partly offset by capping crash continuations) ≈ **+0.32%**.
Per trade on equity: 10% notional × 0.32% ≈ +0.032%.
Over ~2,000 trades: ln growth ≈ 2,000 × 0.00032 ≈ 0.64 → ×1.9.

**Pre-registered range for final capital (full window, $10 start): $12–$30,
central expectation ≈ $19.** This range is wide on purpose: the signals
cluster in volatile periods and the 24 coins move together (correlation
0.66), so the effective number of independent bets is far below the nominal
trade count and the true uncertainty is much wider than the nominal
standard error suggests. A finish below $10 is possible if the edge was a
same-window artifact — the range above is the expectation IF the reported
gross edge is real, not a guarantee.

**Second half only (1 Jul 2025 → 25 Nov 2026, fresh $10 start):** ~55–60%
of the window, ~1,100–1,300 trades, central expectation ≈ $14–$15.
Pre-registered range: **$11–$20**.

**Other pre-registered expectations:** win rate (trades closing above entry
after fees) ≈ 50–58%; max drawdown < 30% (kill-switch at 50% should not
fire — at 0.5% risk it would take a sustained negative edge to reach it);
kill-switch: NOT expected to fire.

## 7. What would falsify the edge

Final capital below $10 on the full window, or a second-half final capital
below $10, would mean the reported +0.52% gross mean did not survive real
exits, fees, minimums, and concurrency limits — i.e. the edge as found does
not trade. A finish inside the pre-registered range would mean it survives
those frictions on this window — still NOT out-of-sample proof (see §8).

## 8. Honesty note (pre-registered)

This backtest runs on the SAME window (Sep 2024 → Nov 2026) where the rule
was found. It is a consistency check — does the rule survive real exits,
fees, minimums, and position limits — not out-of-sample proof. No part of
the design was tuned to backtest results, because no backtest had run when
this file was written.
