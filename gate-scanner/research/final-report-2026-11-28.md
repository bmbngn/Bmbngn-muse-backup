# Final Report — The Expanded-Coin Research (items 6–10)

*28 Nov 2026. Synthesis only — no new tests were run for this report. Every number below is taken from a report on disk (see the index at the end).*

## The bottom line

Two weeks of research, ~10.7 million candles, 100 coins, and every method we could think of — and the honest answer is this: **there is no general, tradable directional edge in crypto prices at retail fees.** Direction at any timeframe is a coin flip. What does exist is narrow and small: a basis hedge that pays about 0.65% a year, a crash bounce that makes real money in backtest but is unproven out of sample, and one single ML cell (ASTER, 12-hour bars) that survived every check and earns almost nothing. **The $100k path from $10 does not run through directional trading.** It runs through the make.fun bounties, which are already live, plus the basis hedge only once there is real size. Everything else in this report is the evidence for that sentence — and the two small doors that are still open.

## 1. Where we started

The Gate scanner was built on a premise: monthly support/resistance plus an ML ensemble plus funding and open-interest confluence could predict the direction of the next 24 hours at 68%+ confidence, and turn that into 24-hour long/short setups. The scanner itself was built honestly — it reports what it measures — but the premise was never tested. This research was the test. The premise is dead. The scanner remains a monitor, not a money-maker.

What we believed before the study: that the 68% confidence number meant something like a 68% win rate; that monthly levels, funding, order blocks and ML features each carried some signal; that the right combination of triggers could reach 80%+. None of that survived contact with the data.

## 2. What the research killed

Each line below was tested with fixed definitions, chronological splits, and net-of-fee accounting. Each failed.

| What was tested | Result |
|---|---|
| The scanner's own ML ensemble (XGBoost + LightGBM + LogReg) | Purged walk-forward AUC **0.524–0.529** — chance. Shuffled CV showed 0.609: a fake edge of +0.083 AUC. Gross Sharpe +0.73 (+25.25%) becomes net Sharpe −0.74 (**−31.79%**) after fees. Fees eat the whole gross edge. *(flores-harness-2026-11-27.md)* |
| Strategy bake-off, 10 strategies, $1 each, 1x | **No strategy ends above $1 net of fees.** Best was $0.9957. The current scanner algorithm: $0.9839. *(strategy-bakeoff-2026-11-27.md)* |
| Same 10 strategies at 20x leverage | Leverage accelerates the outcome, it does not change it. Three strategies burned all three lives to $0.00. *(phase4-leverage-2026-11-27.md)* |
| Trigger-fired trading (discard the 24h window, trade on triggers, 48h and 3h holds) | Same coin flip firing more often. Four of five trigger strategies worse than the control. *(phase7/7b-2026-11-28.md)* |
| 60 candlestick patterns, 15m/1h/4h/12h, global + per-coin | **No pattern survives all 8 cuts.** Famous names are coin flips: Bullish Engulfing −1.55pp, Bearish Engulfing −1.66pp, Hammer +0.83pp at 15m. *(phase9-candlesticks-2026-11-28.md)* |
| Same 60 patterns on 1-day and 3-day candles | **No pattern survives all 4 cuts.** Three textbook bullish patterns are anti-predictive on both timeframes (Hammer −5.03pp at 1d, −11.60pp at 3d). *(patterns-1d-3d-2026-11-28.md)* |
| Volume-only trading | The best rule (fade top-decile volume spikes) is real: +3.19pp, split-stable, 24/24 coins. It still loses **−0.1191%/trade** net — the edge is worth ~+0.03% gross against a 0.15% fee. Volume predicts magnitude, not direction. *(volume-only-2026-11-28.md)* |
| Whale-flow trading | Best rule (fade top-decile taker flow) is real: +1.52pp at 15m, +1.62pp at 1h. It still loses **−0.141%/trade** net. True whale trades from aggTrades are equally zero. *(whale-flow-2026-11-28.md)* |
| Funding filter on the basis trade | Every variant loses, badly (−13% to −53% annualised). One 0.38% round trip costs ~13 days of maximum funding. *(phase10-followups-2026-11-28.md)* |
| Bearish Harami (the one pattern that looked alive) | Collapses on fresh coins: the in-sample gradient (+1.7pp → +6.4pp) flattens to ~+1pp everywhere; the trade loses money net of fees. *(phase10-followups-2026-11-28.md)* |
| Academic literature, top 3 | MDPI multi-timeframe pipeline: honest AUC 0.534 vs the paper's 0.6087; event backtest nets **−84.74% / −98.40%** after fees. HAR-RV replicates as a volatility forecaster but its stop loses to the scanner's v10 stop (52.1% vs 58.1% survival). Guo cross-coin spillovers: gross +0.23%/day becomes net **−23.43%/day** — turnover 315/day × 0.075% fee is ~100× the edge. *(mdpi-multitimeframe, har-rv, guo-spillovers-2026-11-27.md)* |
| Elliott Wave, channels, ICT, candlestick combinations | A random walk produces *more* clean 5-wave impulses than real data. Channels form more often in a random walk. ICT's full setup: 31.2% on the race, below base. *(elliott-wave, channel-test, combo-30-2026-11-27.md)* |

The pattern across all of it: every time a signal looked alive, it was one of three things — a shuffled-CV artefact, a base-rate artefact, or in-sample selection. The three honest signals (volume fade, whale fade, crash bounce) are all small, and two of the three are fee-killed.

## 3. The blank-slate challenge (item 6) — the fresh mind beat us

A fresh instance was given only the candle data — no conversation, no findings, no conclusions — and told to design the best strategy it could from the data alone, $10 from day one.

It found the one directional edge the informed work had missed: a **downside bounce**. Buy after a coin falls ≥5% over four 15-minute bars, hold four bars, stop at −5%. The edge: **60.6% up over the next hour vs a 47.6% base (+13.0pp, n=2,831), identical in both halves of the data (60.6% / 60.5%)**. Its trade test: **$13.37 from $10.00 (+33.7%) over 27 months, $12.48 (+24.8%) on the second half alone**, max drawdown 7.02%. It beat the informed challenge's design — a static basis hedge at **$10.17 (+1.67%)** — by trading, not by sitting in a hedge.

What that says: our knowledge narrowed us. We "knew" direction doesn't work, so we designed around a hedge. The fresh instance didn't know that, and found the one directional effect we hadn't tested in exactly that form: the sharp one-hour drop and the one-hour bounce after it. The design was written down before the backtest ran (timestamps verified), frozen, one run, no rule changed after seeing results. The caveats are real — the −5%/4-bar parameters were chosen from this same data, stops are assumed to fill exactly, and the 902 trades cluster in crash hours — but the result stands as the strongest directional finding in the archive. *(blank-slate-challenge-2026-11-28.md)*

## 4. The 100-coin expansion (item 7)

To test whether the bounce and the ML results were 24-coin flukes, we expanded to 100 coins: **76 new coins, 7,006,094 new bars** (15m 5,254,558; 1h 1,313,641; 4h 328,420; 12h 109,475 resampled from 1h). Zero coins failed, zero in-coverage gaps. The ML universe is 24 + 76 = **100 coins, ~9.48M bars**; ~10.71M bars sit on disk including 12 validation coins from an earlier step.

The 76 were chosen in six categories: 16 top FDV; 20 highest gain since the WLFI launch (1 Sep 2025); 10 most talked; 10 most holders at WLFI launch; 10 most holders today; 10 random (seed 20261128). Two categories needed documented approximations — no source gives a cumulative mention ranking or a historical holder-count series — and the work caught and fixed a bad holder ranking and wrong pair flags along the way. One honest note: the "top gainers" are mostly least-bad losers — only 6 of the 20 are actually positive over the period (JST +319% down to GMX −40.4%). It is a bear window. *(download-76-coins-2026-11-28.md)*

## 5. Blank-slate ML on 100 coins (items 8 / 8b)

A second fresh instance ran ML on the 100 coins, then built 3 strategies from its own findings.

- **Direction is a coin flip on all 100 coins at every timeframe.** Pooled AUC tops 0.55 (15m LightGBM, next-1-bar); per-coin mean ≈ 0.51. Momentum is anti-predictive (AUC 0.47–0.49). Every traded signal loses net of fees (all 48 rows, −0.14% to −0.70%/trade).
- **The >60% cells are a bear-market base-rate artefact.** 28 cells score above 60% raw; the top one, XVS at 70.6%, is a coin that goes *down* 70.5% of the time — always predicting down scores 70.6% with no signal at all. **Zero** cells beat the always-down baseline by more than 0.5pp. The 1d/3d tail (9 cells with AUC ≥0.60 on two splits) is exactly what chance predicts from ~800 tests.
- **Magnitude is real but not monetisable.** Big-move AUC ~0.72 at 15m / 0.70 at 1h (mostly volatility clustering), decaying to chance by 1d/3d. Direction adds nothing on big moves. A straddle cannot monetise it from klines at retail fees.
- **Coins differ in wildness, not in direction predictability.** Most erratic: BROCCOLI714 (lag-1 autocorrelation −0.264). Nothing works anywhere on HYPE, SKY, WIN (max AUC ≤0.52). Wild coins fail no more than calm ones (correlation −0.03 to −0.25).
- **The crash bounce generalises — and is fading.** A single 4-hour bar down ≥10%: **64.9% up over the next 4 bars vs 47.6% base (+17.3pp, n=664), mean +4.96%, +4.81% net of fees.** Bigger drops bounce more, monotonically (2% → 49.2%, 5% → 51.4%, 10% → 64.9%). But the split warns: 67.6% in the first 70% of the data, 55.0% in the last 30%.
- Its 3 strategies: **S2 Split-Confirmed Tail $10.98 (+9.79%)** — best result in the arc, but selection-contaminated (cells picked on these same splits; ETHFI 3d alone is 43% of the profit); **S1 Crash Bounce $10.25 (+2.51%)** — the measured edge neutered by a 5-concurrent cap (cap-skipped signals average ~+11%); **S3 Mean-Reversion Fade $9.39 (−6.15%)** — loses, including one uncapped short that ran −125.32% in 16 hours. *(blank-slate-ml-100coin-2026-11-28.md, blank-slate-3-strategies-2026-11-28.md)*

## 6. Informed ML on 100 coins (items 9 / 9b)

The informed instance combined everything we knew with the blank-slate findings, and tested the two open questions properly.

- **The tail collapses.** It replicates on the same data (8 of 9 cells + PUMP), but the calibration is decisive: once the broad weak 3d signal is conditioned on, **expected 36.9 vs observed 32** both-split AUC ≥0.60 cells — the tail is exactly what that signal plus small-n noise predicts. Fresh validation coins show the tail at a *higher* rate (4.2% vs 2.2%) with zero accuracy-excess cells. ETHFI 3d rides a shared 3d factor (ETH 3d LogReg is itself 0.681); its AUC lives mostly in one middle-third spike (0.842, Apr–Aug 2026). The full table: 1,156 cells; 75 raw >60%, 33 with excess >0.5pp, 48 >60% on both splits, 17 with excess on both — and on the 12 held-out validation coins, **0 with any excess**.
- **Only one cell survives every check: ASTER 12h next-4 LogReg** (n=322/241, accuracy 64.9–68.3%, excess +10.4 to +12.7pp, AUC 0.64–0.74). Its forward trade test: **$10.08 (+0.79%)**, 150 trades, 62.7% win, live accuracy 64.67% — it did not collapse. But it is worth about eight cents at prudent size.
- **The bounce's concurrency problem is solved — by taking the later legs.** First legs of a crash average −0.50%; legs with 1–5 priors average +8.68%; rank 5+ averages +9.93%. The 5-concurrent cap takes ranks 0–4 and blocks rank 5+. Trading the later legs: **$13.66 (+36.56%), max drawdown −0.90%, 371 trades, 77.1% win — replicated exactly to the cent by an independent implementation.** But it is in-sample (the rule was designed from the same buckets it is tested on) and faded: the second half alone makes **+4.30% at +2.57%/trade**, and it leans on zero-slippage fills across up to 86 simultaneous crash positions.
- **No combination beats the harness bar.** Best combination DSR 0.414; uncapped bounce 0.935, still below 0.95. A high-vol filter on the bounce *hurts* — it discards the best bucket (low-vol later legs, +9.84%/trade vs high-vol +7.94%) and costs $1.02.
- **Memes bounce least (54.4% / +1.20%), Layer-1 bounces most (71.7% / +7.80%).** The gap is ~17pp, about 3σ. *(informed-ml-100coin-2026-11-28.md, informed-3-strategies-2026-11-28.md)*

## 7. What survives

Four things, stated plainly, in order of how much they are worth:

1. **The basis hedge — the only positive-EV, low-risk thing. +0.65%/yr pooled, net, after costs; hedge max drawdown 0.17%.** It needs a minimum account of **$6.17 at 1x** (Gate's $3.00 spot minimum is the blocker; a $1 account cannot do it at all). At $10 it earns cents — about +$0.02–$0.04 over six months. It only matters with real size. The reverse leg (long perp + short spot when funding is negative) is untested: borrow costs are unknown for every coin except BTC and ETH.
2. **The later-legs crash bounce — the only directional strategy with a fee-surviving measured edge.** $13.66 from $10 in backtest, −0.90% drawdown, replicates exactly. But: in-sample, faded to +4.30% in the second half, and it assumes zero slippage while holding up to 86 positions at once. **It needs a genuinely held-out test on fresh post-25-Nov-2026 data (or fresh coins) before any size above 1%.** That test is the single most valuable next step in the whole research program.
3. **The ASTER 12h cell — the only ML cell that survived every check.** It did not collapse forward (+0.79%, live accuracy 64.67%). It is worth ~8 cents at prudent size. Same held-out test, at 2% or less.
4. **Magnitude predictability — real, not monetisable from klines at retail fees.** Volatile hours follow volatile hours (70.4% after a top-decile hour). A straddle cannot bank it: the option premium *is* the market's price of the expected move, and a long+short perp pair nets zero minus fees.

Everything else is closed. The scanner stays a monitor. The $100k-from-$10 math stands: at the informed challenge's realised +1.67% per 27 months, $10 reaches $100k in roughly 3,900 years. Even the best backtested strategy in the archive (+36.56% over 27 months, in-sample, faded) would not get there in a lifetime.

## 8. How to look forward

**The $100k path as it stands:** make.fun bounties (live, volume plus thin fields, already submitted entries in play) + the basis hedge only with real size + the two held-out tests as the only open directional doors. Nothing else in this research justifies time or money.

**What would make a directional strategy believable from here:** a genuinely held-out test — fresh data after 25 Nov 2026, or fresh coins never used in selection — with the harness bar (purged AUC > 0.53 **and** net Deflated Sharpe > 0), no in-sample selection, and fees included. The later-legs bounce and the ASTER cell are the only two candidates that have earned that test. If they fail it, the directional question is closed for good.

**What to stop doing:** everything in section 2. Specifically: stop re-testing ML direction models on the same data; stop chasing candlestick patterns, Elliott Wave, channels, ICT setups, and trigger combinations; stop believing any accuracy above 60% until the always-up/always-down baseline is printed next to it; stop stacking filters on the bounce (the high-vol filter cost $1.02); stop trading shorts without a stop (one PORTAL short lost 125% of notional in 16 hours).

## 9. Method lessons

- **Shuffled cross-validation manufactures fake edges.** Our ensemble scored 0.609 shuffled and 0.524–0.529 purged. Anyone reporting a shuffled number believes a 0.08-AUC edge that does not exist. Chronological splits only, forever.
- **Pooled averages hide base-rate artefacts.** A 70.6% "accuracy" can be a coin that falls 70.5% of the time. Print the majority baseline next to every accuracy, always.
- **In-sample selection is the recurring trap.** It killed Harami, it killed the 9-cell tail, and it flatters S2's +9.79%. A result is only as good as the data it was *not* selected on.
- **Fees are the whole game at retail size.** 0.15% round trip turns a +25% gross edge into −32% net, turns a real +3.2pp volume fade into a loser, and turns Guo's +0.23%/day into −23.43%/day. At 0.02% or with rebates, the same coin flips could win. The game is fee-shaped, not signal-shaped.
- **A fresh mind beat the informed one once.** The blank-slate challenge found the bounce because it didn't know direction was "impossible". Keep a blank-slate check in the toolkit: when a question is declared closed, hand the raw data to a fresh instance and see what it finds.

## Report index

All files under `~/workspace/gate-scanner/research/`:

- `synthesis-2026-11-28.md` (with addendum) — the pre-expansion synthesis
- `flores-harness-2026-11-27.md` — the validation harness; the bar every model must pass
- `strategy-bakeoff-2026-11-27.md`, `phase4-leverage-2026-11-27.md`, `phase6-selection-2026-11-27.md` — the strategy bake-offs
- `phase7-trigger-2026-11-28.md`, `phase7b-trigger-3h-2026-11-28.md` — trigger-fired trading
- `phase9-candlesticks-2026-11-28.md`, `patterns-1d-3d-2026-11-28.md` — the 60-pattern census
- `volume-only-2026-11-28.md`, `whale-flow-2026-11-28.md` — volume and whale fades
- `phase8-funding-basis-2026-11-28.md`, `phase10-followups-2026-11-28.md` — basis trade, funding filter, Harami
- `literature-review-2026-11-27.md`, `mdpi-multitimeframe-2026-11-27.md`, `har-rv-2026-11-27.md`, `guo-spillovers-2026-11-27.md`, `elliott-wave-2026-11-27.md`, `channel-test-2026-11-27.md` — the literature thread
- `trading-challenge-2026-11-28.md` — the informed challenge, $10.17
- `blank-slate-challenge-2026-11-28.md` — the blank-slate challenge, $13.37
- `download-76-coins-2026-11-28.md` — the 76-coin expansion
- `blank-slate-ml-100coin-2026-11-28.md`, `blank-slate-3-strategies-2026-11-28.md` — blank-slate ML and its 3 strategies
- `informed-ml-100coin-2026-11-28.md`, `informed-3-strategies-2026-11-28.md` — informed ML and its 3 strategies
- `final-report-2026-11-28.md` — this report
