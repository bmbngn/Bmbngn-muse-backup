# Blank-slate 3 strategies + trade tests — Part B

Date: 2026-11-28. Coordinator + 3 workers. Strategies designed by the coordinator from the Part A findings alone (`blank-slate-ml-100coin-2026-11-28.md`); rules frozen before any backtest ran; no rule changed after seeing results.

## Isolation

Fresh instance. Only the Binance klines in `~/workspace/gate-scanner/research/data/` plus the frozen specs below were used. No prior report, memory file, or goal file was read. (Worker B2 also read `worker2_run.py` — a script produced inside this task — solely to recover feature definitions; see the bug note under S2.)

## The 3 strategies as designed (frozen before results)

**S1 — Crash Bounce.** From Part A Q5: a single 4h bar down ≥10% bounces 64.9% over the next 4 bars (+4.96% mean, +4.81% net), bigger drops bounce more, single-bar crashes beat slow slides. Rules: buy at the close of a 4h bar down ≥10% vs the previous close; hold exactly 4 bars (16h); exit at close; no stop, no target. Sizing 2% of equity/trade (edge is decaying and events cluster, so small), max 5 concurrent (largest drop first, then alphabetical), one position per coin. Kill-switch: stop trading if equity < $8.00.

**S2 — Split-Confirmed Tail.** From Part A Q4: 9 coin×timeframe cells with AUC ≥ 0.60 on two chronological splits + 1 mean-reversion rule beating base on both splits. Rules: trade the 10 cells with their flagged models (ETH/ICP/ETHFI/CHZ/SFP 3d next-1, RENDER 3d next-4, ONDO/GNO/2Z 1d next-4, PUMP 1d next-1 rule); per-coin model retrained at each month start on bars closed before that month (expanding window, no lookahead); predicted up → long, down → short; hold = the cell's horizon (1 or 4 bars), exit at close; no stop/target. Sizing 1% per signal (these cells are plausibly multiple-testing noise), max 10 concurrent. Kill-switch $8.00.

**S3 — 4h Mean-Reversion Fade.** From Part A Q1: short-horizon mean reversion is the one consistent directional signal (reversal AUC 0.50–0.53 every timeframe; momentum 0.47–0.49, anti-predictive) and Q5 (bigger moves reverse more). Rules: at a 4h close, if |bar return| ≥ 2%, trade against the bar (down → long, up → short); hold 4 bars; exit at close; no stop/target. Sizing 2%/trade, max 5 concurrent (largest |return| first), one position per coin. Kill-switch $8.00.

Common to all three: $10 start, 1 Sep 2024 → 25 Nov 2026, 0.15% round-trip fees, warmup rule (trade only once enough bars exist), fill at close with zero slippage (stated assumption).

## Results

| Strategy | Final capital | Return | 2nd half (Jul 2025 → Nov 2026) | Max DD | Trades | Win rate | Mean net/trade |
|---|---|---|---|---|---|---|---|
| **S1 Crash Bounce** | **$10.2507** | +2.51% | $10.0906 → $10.2507 (+1.59%) | −6.76% | 358 (244 in 2H) | 49.16% (51.64% 2H) | +0.373% (+0.346% 2H) |
| **S2 Tail** | **$10.9786** | +9.79% | $10.1879 → $10.9786 (+7.76%) | −2.49% | 1,888 (1,610 in 2H) | 54.18% (55.28% 2H) | +0.50% (+0.48% 2H) |
| **S3 Mean-Reversion Fade** | **$9.3855** | −6.15% | $9.5815 → $9.3855 (−2.05%) | −14.12% | 6,083 (3,827 in 2H) | 53.28% (54.25% 2H) | −0.044% (−0.015% 2H) |
| BTC buy-and-hold | $10.5350 | +5.35% | $18.6986 → $10.5350 (−43.57%) | — | — | — | — |
| Equal-weight 100 coins | $7.3234 | −26.77% | $8.8963 → $7.3234 (−17.56%) | — | — | — | — |

Kill-switch never fired for any strategy. Ranked: S2 (+9.79%) > S1 (+2.51%) > S3 (−6.15%). S2 beats both controls; S1 and S3 lose to BTC but beat the equal-weight basket.

**Controls note (important):** the headline controls use the daily-close convention (buy at the first 1d close on/after 1 Sep 2024: BTC $57,301.86 → $60,458.01). Workers B1/B3 computed the same controls on 4h closes (first 4h close Sep 1 04:00 UTC, BTC $58,524.21) and got BTC $10.3149 (+3.15%), EW100 $6.9832 (−30.17%). The difference is a one-day entry shift on Sep 1, 2024 — a down day (BTC fell 2.9% open-to-close) — so the later daily-close entry buys lower. All strategy-vs-control verdicts are identical under both conventions. Second-half controls agree across workers to within 0.1pp.

## S1 — why +2.51% when the cell it trades measured +4.96%/trade

This is the most important finding in Part B, and it was verified independently by the coordinator — it is not a bug in either worker.

- Worker 3's cell (verified twice from raw klines): 664 signals, P(up next 4) 64.9%, mean +4.96%, net +4.81%.
- B1's backtest: 358 trades (259 signals skipped by the 5-concurrent cap, 47 skipped while already holding), mean net +0.37%, win rate 49.2%.
- Coordinator's independent cap simulation reproduces B1 exactly (358 taken, 259 cap-skipped, 47 holding-skipped, mean +0.52% gross = +0.37% net after fees). Without the cap, the same signals average +5.24% (616 trades).
- The tie-break does not matter: largest-drop-first, smallest-drop-first and random order all give ~+0.5%.
- The mechanism: crash signals cluster. The cap fills at a crash's FIRST bar-close and stays full for the 16h hold, blocking all later signals — and the later signals are the best ones. Signals with 1–5 prior signals in the last 16h average +6.66% (P(up) 75.3%); first signals average +3.66%. The cap-skipped signals average roughly +11%. The cap lets through the first leg down (whose forward window still contains more crash) and blocks the legs near the bottom (whose forward windows are pure bounce).
- Worst trade −44.12% (RIF, Jul 2026 — the crash kept crashing); best +139.65% (PORTAL, May 2026). Equity range $9.5851–$10.2802.

**S1 verdict:** a marginal weak positive (+2.51% over 26 months) that beats the equal-weight basket but not buy-and-hold BTC — not compelling standalone at 2% sizing and retail fees. The bounce edge as measured is real but not tradeable under a 5-concurrent cap; trading it properly would mean holding dozens of concurrent crash positions, which is a different (much riskier) strategy than the one tested.

## S2 — the tail makes money, but it is not proof

- Final $10.9786 (+9.79%), second half +7.76%, max DD only 2.49%, 1,888 trades, 54.18% win rate, +0.50% mean net/trade. Beat both controls.
- Per-cell PnL: ETHFI 3d next-1 LR **+$0.4225** (210 trades, 59.5% win, +1.98% mean net — 43% of all profit; stable across halves); CHZ +$0.1474; SFP +$0.1396; ONDO +$0.1212; PUMP +$0.1126; ICP +$0.0953; ETH +$0.0576; 2Z +$0.0389; GNO −$0.0135 (~breakeven); RENDER 3d next-4 XGB **−$0.1429** (52 trades, 50.0% win, −2.67% mean net — losing 4-bar holds far larger than winners; negative in both halves). 8 of 10 cells net positive.
- 85% of S2's trades fall in the second half (3d cells start Mar 2025 after the 60-bar warmup; ONDO Jul 2025; 2Z Dec 2025; PUMP Nov 2025) — so the "second half" is not a clean holdout; it is where most of the trading happens.
- **Method notes:** (1) Latent bug in the allowed feature file: `worker2_run.py`'s `roll_mean` uses `np.cumsum`, which propagates the single leading NaN of the lagged taker-buy-share through the whole column — `tbs_m5` is all-NaN, so a literal copy yields 0 valid rows and 0 trades in all 10 cells (verified empirically on GNO 1d: 816/816 NaN). B2 repaired it with a NaN-aware rolling mean of the identical window; the other 14 features are bit-identical. (2) PUMP's rule was implemented as Worker 2's `rule_mr` (long iff the lagged 1-bar return is negative — i.e. bar t−1's return, not the bar that just closed), because that is what was evaluated on the two splits.

**S2 verdict:** made money (+9.79% full, +7.76% second half, 2.49% max drawdown) and beat both buy-and-hold controls — but it is not proof the tail is real, because the 10 cells were selected for looking good on these same splits, so even the second half is selection-contaminated; a genuinely held-out check is needed before sizing above 1%. Profit is also concentrated: ETHFI alone is 43% of it.

## S3 — wins more often, still loses

- Final $9.3855 (−6.15%), second half −2.05%, max DD 14.12% (peak $10.41 → trough $8.95), 6,083 trades, 53.28% win rate — but mean net −0.044%/trade. Wins are smaller than losses and fees eat the rest.
- Long vs short: LONG (fade down bars) 2,381 trades, 46.54% win, −0.089%/trade; SHORT (fade up bars) 3,702 trades, 57.62% win, −0.015%/trade. Second half: longs 46.39% / −0.185%; shorts 59.14% / **+0.090%** — shorts are the only profitable sleeve, and only in the second half.
- Worst trade **−125.32%** — PORTAL short, 31 May 2026: faded a +5.7% bar at $0.01657, the coin ran to $0.03731 in 16h (verified against raw candles — a real parabolic move, not a bad tick). A short with no stop can lose more than its notional; at 2% sizing that is −2.5% of equity on one trade. Best trade: DCR long +71.64%.
- Throughput: 101,781 qualifying signals, **87,650 (86.1%) skipped by the 5-concurrent cap** — the strategy samples only a largest-move-biased slice of the signal flow. 8,048 skipped (already holding), 128 skipped (no exit bar left).

**S3 verdict:** loses money ($10 → $9.39) — the fade wins slightly more often than it loses, but wins are smaller than losses, fees eat the edge, and uncapped shorts periodically meet a parabolic runner; only the short side shows a real signal (58–59% wins), so as specified S3 is not tradable.

## Overall verdict for Part B

The only strategy that made real money (S2, +9.79%) is the one most likely to be selection noise; the only strategy built on a fee-surviving measured edge (S1) was neutered by the concurrency cap (+2.51%); the broad mean-reversion (S3) loses (−6.15%). None of the three is a proven edge. The two things worth carrying forward are narrow: the crash-bounce under a concurrency regime that can actually take the later legs of a crash, and a genuinely held-out test of the S2 tail (especially ETHFI 3d) on fresh data before any real size.

## Worker outputs

- `blank-slate-ml-100coin/workerB1_s1.{json,md,py}` — S1 backtest
- `blank-slate-ml-100coin/workerB2_s2.{json,md,py}` — S2 backtest
- `blank-slate-ml-100coin/workerB3_s3.{json,md,py}` — S3 backtest
