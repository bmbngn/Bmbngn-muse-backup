# Trading Challenge — Frozen Strategy Design

**Status:** FROZEN — design only. No backtest has been run. No rule in this document
may change after backtest results exist. Handed to a separate engine worker for
implementation exactly as written.

**Author:** Strategy Designer (subagent), 2026-11-28.
**Challenge brief:** start day 1 of our data (1 Sep 2024), any coin across our 24,
initial capital $10, any sizing (full positions allowed, but justified).

---

## 1. Strategy name and thesis

**Name: Static Top-1 Basis Hold.**

**Thesis (one paragraph):** Every directional rule tested in this research program
loses money net of the 0.15% round-trip fee — price-only ML sits at purged AUC
0.524–0.529 with net Deflated Sharpe ≈ 0, candlesticks are coin flips, momentum
reverses or vanishes, and every trigger strategy in Phases 7/7b either loses or
wins only on small-n noise. The single exception in the entire archive is the
delta-neutral basis trade (long spot + short perp on the same coin), which is the
only thing both safe (pooled hedged mark-to-market max drawdown 0.17%) and
positive (+0.65%/yr pooled net). The design therefore takes no directional bet
at all: it holds cash until funding data exists, then puts the whole feasible
stake into exactly one static basis hedge — the coin collecting the most funding
over the trailing 7 days — at 1x, with no rebalancing, no rotation, no exit on
funding signals, and a hard −10% equity kill-switch. It is designed to be the
only positive-expectancy trade the evidence supports, and its honest expected
gain on $10 is about ten cents — because no tested rule can move $10 toward
$100k, and designing a negative-expectancy directional strategy to pretend
otherwise would be designing to lose.

---

## 2. Universe

**All 24 coins are eligible for selection.** BTC, ETH, BNB, PEPE, SOL, LINK,
AR, THETA, UNI, IMX, PENDLE, AAVE, TAO, AXS, RENDER, FET, FIL, ARB, STRK, OP,
INJ, POLYX, QNT, SAND — i.e. the 24-coin Track D universe (6 majors + 18 alts
across AI, gaming, L2, RWA, DePIN, DeFi).

**Why all 24, and why only one is ever held:** Phase 8 verified that all 24 coins
have a live Gate USDT perp, a tradable spot pair, and complete gap-free funding
history — 15,660 settlements, two independent fetches matching exactly on all 24
coins (phase8-funding-basis-2026-11-28.md §0). No coin is excluded ex ante, because
Phase 8 found no ex-ante filter that would have excluded the losers ("there is no
ex-ante filter in this test that would have excluded the losers", §1). Only one
coin is held because $10 cannot fund more: five simultaneous $3 spot legs cost
$30.83 at 1x / $20.83 at 3x, and even two 1x hedges cost $12.34 (phase10
§A, "Small-account feasibility"). The single-coin choice is a capital constraint,
not a conviction bet — and §10 states the variance this creates.

---

## 3. Timeframe(s) and warmup

- **Decision timeframe: daily, at 00:00 UTC.** Funding settles every 8h on 19
  coins and every 4h on 5 coins (TAO, RENDER, IMX, STRK, POLYX —
  phase8 §4.3). No intraday price timeframe is used for any signal; price is
  used only for mark-to-market and the kill-switch (§7).
- **Data window: 1 Sep 2024 (Sunday) → 27 Nov 2026 (Friday).** The strategy is
  in CASH for the first ~21 months, because the only edge it trades requires
  funding history, and Gate's funding endpoint enforces a 180-day wall:
  funding before 1 Jun 2026 is unavailable and was not extrapolated
  (phase8 §0). There is no funding signal to trade on before June 2026, so no
  trade is taken — holding cash is the design, not a gap in it.
- **Warmup (exact): 7 calendar days of funding history = 21 settlements for
  8h coins, 42 settlements for 4h coins.** Observation window: Mon 1 Jun 2026
  00:00 UTC → Mon 8 Jun 2026 00:00 UTC. **First (and only) trade: Mon 8 Jun
  2026 at 00:00 UTC** — i.e. the first decision point after the warmup
  completes (candle/settlement N+1 rule applied to funding settlements).
  Relative rule (frozen, date-independent): the first trade is on day 8 of
  available funding history. If the engine worker's funding fetch wall falls
  on a different date, the observation window is the first 7 days of
  available funding history and the trade is on day 8 — the rule, not the
  calendar date, is frozen.
- **Hold period: 8 Jun 2026 → 27 Nov 2026** (172 days, 0.47 yr). Exit at
  00:00 UTC on the last available data day (Fri 27 Nov 2026).
- **No price-candle warmup is needed:** the strategy uses no price-derived
  indicator (no ATR, no RSI, no momentum, no moving average), so no candle
  count applies.

---

## 4. Entry rules — exact, implementable, no discretion

At 00:00 UTC on Mon 8 Jun 2026, and at no other time:

1. **Compute, for each of the 24 coins, the trailing 7-day funding sum**
   S_coin = Σ (funding rate at each settlement) over the observation window
   1 Jun 00:00 UTC → 8 Jun 00:00 UTC. (Sum, not mean: a 4h coin collects
   twice as many settlements per day as an 8h coin, and the sum is what the
   trade actually collects. This corrects the asymmetry documented in
   phase8 §4.3, where a mean×3×365 formula understates 4h coins by exactly
   half.)
2. **Select the coin with the highest S_coin.** Tie-break (deterministic):
   higher S_coin wins; exact tie → the alphabetically-first symbol wins.
   Only settlements printed before 8 Jun 00:00 UTC may enter the sum —
   chronological decisions only, no lookahead (same rule as phase10 §A).
3. **Enter the hedge simultaneously at 00:00 UTC 8 Jun 2026:**
   - Buy N = $4.80 of the selected coin on Gate spot (market).
   - Short N = $4.80 notional of the same coin's Gate USDT perp, 1x
     isolated margin (market).
   - Both legs at the same timestamp; if either leg fails to fill, fill the
     other leg's mirror immediately or do not trade at all that day — a
     half-hedge is never held. (If no trade is possible on 8 Jun, retry at
     00:00 UTC each following day with the trailing 7-day sum recomputed
     from the 7 days before that day, until filled or 15 Jun 2026, after
     which the strategy stays in cash to window end.)
4. **No further entries ever.** One trade per challenge. No re-entry after
   exit, no second coin, no adding to the position.

**Selection worked example (illustrative, from Phase 10):** the weekly top-5
rotation held THETA 20/25 weeks and AR 19/25 weeks — the top funding coins
persist for months, they are not a one-week accident (phase10 §A). The
selection below uses the same trailing-funding ranking, but pays the round
trip exactly once instead of 59 times.

---

## 5. Exit rules — exact

1. **Scheduled exit:** close both legs at 00:00 UTC on Fri 27 Nov 2026
   (market orders, spot sell + perp buy-back, same timestamp). This is the
   only planned exit.
2. **Kill-switch exit:** §7 — close both legs immediately if equity < $9.00
   at any 00:00 UTC daily mark, then stop permanently.
3. **No other exit exists.** In particular:
   - NO exit on negative funding prints (Phase 10 V1 exit-after-3-negative-
     settlements lost −13.02%/yr vs +0.65% static — phase10 §A).
   - NO exit on a trailing-median flip (V2 lost −52.62%/yr — phase10 §A).
   - NO weekly rotation or rebalancing (V3 lost −3.21%/yr — phase10 §A).
   - NO rebalancing of the 1:1 spot/perp ratio — Phase 8 tested no
     rebalancing ("coin ratio stays 1:1; all drift is the basis", phase8 §0),
     and the design keeps it.
   - NO time-stop, NO stop-loss on price, NO take-profit on price: the
     position is delta-neutral, so price stops are meaningless — the hedge's
     pooled MTM max drawdown was 0.17% (phase8 §2). The only risk that can
     kill it is the funding leg, and that risk is governed by the equity
     kill-switch, not by a price level.
4. **Forced-exit contingency:** if the selected coin's perp is delisted or
   its spot pair halted before 27 Nov 2026, close whichever leg can be
   closed, hold the other leg flat (do not add a replacement hedge), and
   stop permanently. Report the event; do not substitute another coin.

---

## 6. Sizing — with the numbers

| Parameter | Value |
|---|---|
| Initial capital | **$10.00** |
| Position size per leg | **$4.80 notional** (48% of equity per leg; $9.60 deployed across both legs) |
| Leverage | **1x isolated** on the short perp leg |
| Max risk per trade | **10% of equity ($1.00)** — enforced by the kill-switch, not by the stop, because the position is delta-neutral |
| Max concurrent positions | **1 hedge (2 legs)** |
| Max daily trades | **1 entry, on 8 Jun 2026 only; 0 on every other day** |
| Cash reserve | $10.00 − $4.80 × 2.0555 = **$0.13** idle (see formula below) |

**How $4.80 is derived (Phase 8 worker C's formula, phase8 §5):** minimum
feasible account at 1x = N × 2.0555, where N is the hedge notional (spot buy
+ 0.2% fee, perp margin N/L, perp open fee 0.075%, exit-fee reserve 0.275%,
5% slippage/drift buffer). $10.00 / 2.0555 = $4.865 maximum notional.
N = $4.80 is set just under that ceiling. It clears Gate's $3.00 spot
minimum order (phase8 §5) with room to spare.

**Why 1x and not 3x:** at 3x the same $10 could carry N ≈ $7.10 (margin
N/3), collecting ~46% more funding — but at 3x the short leg's liquidation
sits only ~29–33% away, "which a small alt can travel in a day"
(phase8 §5), while at 1x liquidation is 96–99.7% away on every coin and
"the hedge effectively cannot liquidate". The extra ~46% of an expected
~$0.12 gain is ~$0.05; the price is a liquidation event with no tested
recovery rule (any post-liquidation rule would be untraced — §8). Not taken.

**Why one trade, and why the ruin math forces it:** the books test (T8)
bootstrapped the Turtle system's realised R-multiples over 200 trades:
probability of losing >50% of equity is **8.3% at 1% risk, 40.7% at 2%,
79.9% at 5%, 96.0% at 10%** per trade, and the Kelly fraction on that
system is **−0.011 — negative, i.e. the optimal bet is zero**
(explore-all-2026-11-27.md §Track F2 / track-f/books-2026-11-27.md T8).
Every directional candidate in the archive has zero-or-negative expectancy
net of fees, so any multi-trade directional design at 10% risk is a
~96%-ruin design, and even at 1% risk it is an 8%-ruin design that bleeds.
This design sidesteps the table entirely: exactly one trade, delta-neutral,
max loss capped at 10% of equity by the kill-switch — losing >50% of equity
is impossible by construction, because there is no second trade to lose it
on and no price exposure to gap through the stop.

**Fee math (the binding constraint on everything in this archive):**
round trip is 0.38% at base costs (spot taker 0.10% + perp taker 0.05% +
spread, phase8 §7). On $4.80 notional one round trip costs ≈ **$0.018**.
Funding is capped at +0.03%/day per coin, so one 0.38% round trip costs
**12.7 days of maximum funding** (phase10 §A) — which is exactly why the
design pays it once and never again: every filter/rotation variant lost
because it paid 8–28pp of turnover to save ~1pp of funding. Expected
collection: top-selected coins' portfolio gross was 5.91%/yr annualised
(V3, phase10 §A); $4.80 × 5.91% × (172/365) ≈ **+$0.134 gross**, minus
$0.018 fees → **≈ +$0.116 net expected**. Pooled-static anchor (if the
selection adds nothing): +0.65%/yr → +$0.015 net. Honest expected terminal
equity: **$10.02–$10.12**. This is stated here, before any test, so the
backtest cannot surprise anyone into claiming more.

---

## 7. Kill-switch

- **Trigger:** total account equity (spot MTM + perp MTM + accrued funding
  − fees) **< $9.00 at any 00:00 UTC daily mark**.
- **Action:** close both legs immediately at market at that mark; the
  remaining cash stays in cash until 27 Nov 2026. **Trading stops
  permanently — no re-entry, no second coin, no restart.**
- **Why −10%:** the pooled hedged equity max drawdown over six months was
  **0.47%** (phase8 §2); a −10% equity move is ~20× the worst pooled
  drawdown ever observed and can only mean the funding leg is in a
  SAND/QNT-style persistent bleed (SAND equity DD 13.92%, QNT 9.55% —
  phase8 §2; SAND printed a single −1.1022% settlement, 110× the positive
  cap — phase8 §4.2). The kill-switch exists for exactly that left tail,
  which the basis MTM cannot hedge: "nothing hedges a funding rate that
  stays negative for six months" (phase8 §8).
- **Open positions on kill:** closed as above, both legs, same timestamp.
  No position is ever left open after the kill-switch fires.
- **What does NOT trigger the kill-switch:** price moves of any size
  (delta-neutral — price cannot move equity except through the basis, whose
  pooled max DD is 0.17%), single negative funding settlements, or the
  passage of time.

---

## 8. Justification trace — every rule, with its source

| # | Rule | Traced to (report + number) |
|---|---|---|
| 1 | No directional trade of any kind | flores-harness-2026-11-27.md: purged AUC 0.524–0.529, net DSR 0.001 at N=50 / 0.000 at N≥200 — ensemble FAILS the harness bar. big-move-direction-2026-11-26.md: direction at 24h unfixable with every input tested; ML features rank-order direction the wrong way (mom24 top−bottom −7.4pp). |
| 2 | Trade the basis (long spot + short perp), delta-neutral | phase8-funding-basis-2026-11-28.md §8: only thing both safe (pooled MTM max DD 0.17%) and positive (+0.65%/yr pooled net). |
| 3 | Hold cash Sep 2024–May 2026; no trade before funding data exists | phase8 §0: Gate funding endpoint 180-day wall; funding before 1 Jun 2026 unavailable, not extrapolated. |
| 4 | 7-day observation warmup; first trade day 8 | Warmup rule from the brief (N candles → trade from N+1) applied to funding settlements; 7 days = 21 settlements (8h) / 42 (4h). V3's trailing-7-day ranking window (phase10 §A). |
| 5 | Select by trailing 7-day SUM of funding rates | phase10 §A: V3 top-5 by trailing 7-day funding, portfolio gross 5.91%/yr annualised (best gross of any variant) — selection identifies the collectors. Sum (not mean) corrects the 4h/8h asymmetry, phase8 §4.3. |
| 6 | Hold the selected coin statically; no rotation, no funding-filter exit | phase10 §A: V1 −13.02%/yr, V2 −52.62%/yr, V3 −3.21%/yr vs static +0.65%/yr; "every filter saves ~1pp and pays 8–28pp in turnover". phase8 §8: static hold is the only closed-positive version. |
| 7 | No rebalancing of the 1:1 ratio | phase8 §0: tested with no rebalancing; "all drift is the basis". |
| 8 | One coin only, N = $4.80 at 1x | phase8 §5: min feasible account $6.17 at 1x (formula N × 2.0555); $10 / 2.0555 = $4.865 max notional. phase10 §A: 5 simultaneous hedges need $30.83 at 1x — infeasible on $10. |
| 9 | 1x, not 3x | phase8 §5: 1x liquidation 96–99.7% away ("effectively cannot liquidate"); 3x only ~29–33% away, "a small alt can travel in a day". |
| 10 | Kill-switch at equity < $9.00 (−10%) | phase8 §2: pooled equity max DD 0.47%; SAND equity DD 13.92%, QNT 9.55% — the funding left tail is the real risk. §7 trigger level set ~20× the worst pooled drawdown. |
| 11 | Fee assumption 0.38% round trip; one round trip only | phase8 §7 (worker B base costs); phase10 §A: one 0.38% round trip = 12.7 days of maximum funding — turnover is what killed every filter variant. |
| 12 | No price stop / TP / time-stop on the hedge | phase8 §2: hedged MTM max DD 0.17% pooled; price risk is not the reason to avoid this trade (§8). A price stop on a delta-neutral position has no traced justification. |
| 13 | Universe = all 24 coins, none excluded ex ante | phase8 §1: "no ex-ante filter… would have excluded the losers"; all 24 verified live perp + spot + complete funding history (§0). |

**Rules considered and DROPPED for lack of a trace (per the brief, §8):**
- *Add a 1h channel-breakout fade sleeve* — the fade is real as a frequency
  (34.8% continuation, 65.2% reversal, z = −2.52, p ≈ 0.012, both halves
  agree — channel-test-2026-11-27.md Test 3) but its own backtest is
  net-negative: Phase 2 S4 finished $0.9919 on $1 at 1x (gross $1.0204,
  fees eat it), and at 20x its return on deployed capital is −35.5%
  (phase4-leverage-2026-11-27.md). A rule whose own trace ends in a net
  loss does not go in. Dropped.
- *Add a triple-sweep fade sleeve* — direction 55.0% in majors holdout,
  but race win 35.9% vs 46% breakeven, EV −0.10R/trade, and direction
  vanishes on fresh coins (50.8%) (strategy-bakeoff §S5;
  explore-all Track B). Dropped.
- *Add a COT-trio directional sleeve* — the only non-null directional
  signal in the program (AUC 0.560, DSR 1.0, net Sharpe +0.75) but it FAILS
  the strict bar (day-block CI lower bound 0.513 < 0.53), the edge decayed
  (all profit Oct 2025–Jun 2026), top-5 days = 72–93% of profit, and its
  Phase 2 backtest finished $0.8236 (explore-all Track C;
  strategy-bakeoff §S2). Dropped.
- *Select the coin by momentum / volume / volatility instead of funding* —
  magnitude is predictable (top-quartile vol → ≥3% move 31.1% vs 20.5%
  base; top-decile volume day → 35.9% vs 19.8% — big-move-direction Tests
  1/7) but magnitude is not direction (Test 2: 50.0% up vs 51.3% base),
  and no tested finding links any price/volume signal to future funding
  rates. Dropped.
- *Use HAR or vol-scaled stops* — HAR replicates as a forecaster (pooled
  RMSE −10.7% vs yesterday-only) but its stop survives WORSE than v10
  (52.1% vs 58.1% pooled — har-rv-2026-11-27.md), and a delta-neutral
  position has no stop to scale. Dropped.

---

## 9. What the strategy deliberately does NOT do (and why)

- **No ML component.** The scanner ensemble fails the Flores harness
  (purged AUC 0.524–0.529, net DSR ≈ 0); the multi-timeframe pipeline's
  honest AUC is 0.534 vs the paper's 0.6087; every ML combination in Phase 6
  finished within noise of the control or worse (N1 $0.8075, N5 $0.7689 —
  the two ML-carrying combinations with real trade counts lose the most).
  No ML is included, so no walk-forward requirement arises.
- **No candlestick patterns.** Phase 9: no pattern survives all 8 cuts;
  famous names are coin flips at 15m (Bullish Engulfing −1.55pp,
  Bearish Engulfing −1.66pp, n > 120k each). Bearish Harami, the closest
  survivor, collapsed on fresh coins (12h +6.40pp → +0.89pp, z +0.22) and
  its SHORT trade loses net of fees at 15m/1h in both datasets
  (phase10 §B).
- **No momentum, reversal, breakout, or mean-reversion directional trade.**
  mom24 reversal: fade race 38% vs 46% breakeven, EV −0.15 to −0.20R
  (explore-all Track B). Kitron 15-min mean reversion: real (52.32%
  reversal) but gross +0.67 bp/trade vs 15 bp cost — net −14.33 bp
  (explore-all Track E). Guo spillovers: net −23.43%/day at 0.15%
  round-trip fees (guo-spillovers-2026-11-27.md). Weekly momentum: powered
  null, beta +0.017 (t = +0.39). Turtle System 1: −39.0R net over 936
  trades (explore-all Track F2).
- **No leverage above 1x, no second trade, no rotation, no funding filter.**
  Each is traced to a failure in §8 (rows 6, 9, 11).
- **No trading before June 2026.** There is no signal before funding data
  exists, and inventing one from price data would be inventing the edge
  that Phases 2/4/6/7/7b spent 17 months failing to find.

---

## 10. Expected failure modes — stated before any test

The design is wrong if any of these show up in the backtest; each is
checkable from the engine output alone:

1. **Selection does not persist (most likely failure).** The +$0.12
   expectation rests on V3's top-5 gross (5.91%/yr), measured on weekly
   top-5 holdings — not on a single top-1 pick held once. If the selected
   coin's funding mean-reverts in week 2, the trade collects near the
   pooled +0.65%/yr or less, and terminal equity lands ~$10.02. Signal:
   selected coin's realised funding over the hold is far below its
   trailing-7-day sum annualised.
2. **The selected coin is a SAND/QNT/POLYX.** A single coin carries the
   full left tail: SAND −26.44%/yr net, QNT −13.65%/yr (phase8 §1). On
   $4.80 for 0.47 yr that is −$0.60 / −$0.31 before the kill-switch.
   Signal: kill-switch fires (equity < $9.00) and terminal equity is
   ~$9.00. This is a designed-for loss, not a surprise — but if it fires,
   the single-coin concentration (forced by the $10 capital) is confirmed
   as the binding weakness.
3. **A hostile funding regime (Oct-2026-type month).** October 2026 was
   the only negative month pooled (−0.00343%/settlement); the SAND/POLYX/
   QNT blowouts all sit in Sep–Oct (phase8 §4.4). The hold window
   (Jun–Nov) contains that regime. Signal: pooled funding negative in
   Sep–Oct 2026 while the position is open.
4. **Funding data unavailable / wall moves.** If the engine worker cannot
   fetch funding back to 1 Jun 2026, the observation window cannot be
   built and the strategy never trades: terminal equity exactly $10.00.
   Signal: zero trades in the output. That is a data failure, not a
   strategy failure — report it as such.
5. **Basis blowout.** Never observed beyond 2.86% per-coin MTM drawdown
   (QNT) and 0.17% pooled (phase8 §1–2). Signal: hedged MTM drawdown
   materially above 3% would falsify the "hedge is safe" premise the whole
   design stands on.
6. **The backtest flatters the design.** This design is built from findings
   derived from the full window (including the Jun–Nov 2026 funding
   window itself), so the backtest is an **upper bound / consistency
   check, not proof**. The cleaner read is second-half-only performance:
   report the hold's Sep–Nov 2026 segment separately from the Jun–Aug
   segment. If the design only "works" in the half its selection was
   tuned on, it does not work.

**Bottom line, pre-registered:** expected terminal equity $10.02–$10.12;
worst designed-for outcome $9.00 (kill-switch); best plausible outcome
~$10.30 (top coin holds an AR/THETA-class +6–8%/yr funding rate all
window). If the backtest reports materially more than ~$10.30, suspect an
implementation error (lookahead in the selection sum, a missing fee leg,
or a mis-signed funding settlement) before believing it.

---

## Appendix — engine implementation checklist (frozen)

- [ ] Funding: Gate funding history for all 24 coins from the earliest
      available settlement (180-day wall as of run date; expected 1 Jun 2026).
- [ ] Observation window: first 7 days of available funding; selection at
      00:00 UTC day 8 by trailing-7-day SUM of funding rates; tie-break
      alphabetical.
- [ ] Entry: day 8, 00:00 UTC — buy $4.80 spot + short $4.80 perp, 1x
      isolated, same timestamp. Retry daily to day 15 if unfilled.
- [ ] Costs: 0.38% round trip base (spot 0.10% + perp 0.05% taker + spread
      per leg); report also at 0.58% and 1.00% sensitivities (phase8 §1).
- [ ] Funding credited per settlement, price-weighted on entry notional
      (phase8 §1, worker B method). No rebalancing.
- [ ] Kill-switch checked at each 00:00 UTC mark: equity < $9.00 → close
      both legs, stop permanently.
- [ ] Scheduled exit: 00:00 UTC 27 Nov 2026 (last available data day).
- [ ] Report: terminal equity, realised funding collected (gross), fees
      paid, kill-switch fired Y/N, selected coin + its trailing-7-day sum
      at selection, Sep–Nov segment separately from Jun–Aug segment.
- [ ] Do NOT add: any directional signal, any filter, any rotation, any
      second trade, any leverage change. Any deviation voids the freeze —
      report it, do not silently "improve" it.
