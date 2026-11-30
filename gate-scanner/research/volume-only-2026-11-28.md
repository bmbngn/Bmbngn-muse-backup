# Volume-only test — 2026-11-28

**One-line verdict: volume alone predicts magnitude, not direction — and nothing tradeable survives fees. The one real direction signal (volume-spike fade, +3.2pp) is too small to pay for itself; every other rule is at or below chance, and the straddle built on the magnitude edge loses 0.15% per trade.**

## Method (fixed before running)

- **Question (user's):** trade SOLELY based on volume — the relationship between a candle's length and its volume. No price patterns, no ML, no funding, no candlestick shapes.
- **Data:** Binance-vision klines, 24 coins (BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ), 1 Sep 2024 – 26 Nov 2026. 15m: 1,882,368 bars; 1h: 470,592 bars.
- **Volume measure:** quote volume (USDT, kline column 7) throughout. Trailing stats over the prior 30 days on the same timeframe (15m: 2,880 bars; 1h: 720 bars), signal bar excluded — no lookahead.
- **Entry:** at the close of the signal bar. **Primary outcome:** sign of the return over the next 4 bars (close[i+4] vs close[i]). **Secondary:** next 1 bar.
- **P&L frame (all workers, identical):** SL = 1.5× signal-bar range, TP = 3× range (2× SL), time-stop at bar+4, SL wins same-bar ties, 0.15% round-trip fees, 1 unit notional, overlapping signals are separate trades.
- **Honesty:** chronological, n≥100 to report a rate, split-sample first 70% / last 30%, base rates alongside every hit rate.
- **Workers:** three parallel workers (spikes / effort-vs-result + percentile / trend + magnitude + straddle), each with its own script and JSON in `research/volume-only/`.

## Reconciliation — read this before the tables

Two discrepancies between workers were found and adjudicated by independent recomputation (clean loader, `/tmp/reconcile_base.py`, `/tmp/reconcile_base2.py`):

1. **Base rates: worker 1 was right, workers 2 and 3 were wrong.** True pooled P(up, next 4 bars) = **49.42% at 15m, 48.99% at 1h** (verified twice; post-warmup 49.38% / 48.94%, so the warmup is not the cause). Workers 2 and 3 reported 47.51% / 47.55% (15m) and 47.98% / 48.04% (1h) — those numbers do not reproduce from the same data and are not used below. **Consequence:** worker 3's trend hit-minus-base figures are corrected downward by ~1.9pp (15m) and ~0.95pp (1h) in the table below; its "best +0.31pp" arm becomes −0.64pp. The correction only strengthens the no-edge verdict.
2. **Hit-rate tie convention: both workers right, different denominators.** Worker 1 excludes exact ties (close[i+4] == close[i], ~2.6% of bars) from hit-rate denominators; worker 2 counts them as misses. On the one overlapping rule (top-decile continuation, n=183,998) worker 1 reports 47.40% and worker 2 reports 46.35% — the gap is exactly the tie convention, confirmed by recomputation. Tables below use each worker's own convention and say which one.
3. **Magnitude numbers verified twice:** base P(|ret4| ≥ 3%) = 1.82% at 15m (worker 3: 1.85%), top-decile 6.60% (worker 3: 6.54%); 1h base 10.58% (worker 3: 10.69%), top-decile 21.52% (worker 3: 21.51%). Mean |ret4| base 0.685% at 15m (worker 2: 0.687%). The magnitude finding is solid.

## (a) Volume spikes — continuation vs fade (Worker 1)

Spike = quote volume ≥ 2× trailing-30d median (S2), ≥ 3× (S3), or top decile (D10). Direction = signal-bar direction (close vs open); doji excluded.

| Rule | TF | n | Hit 4-bar | Hit − base | Split first70 / last30 | P&L net/trade | Win rate |
|---|---|---|---|---|---|---|---|
| S2 continuation | 15m | 403,401 | 47.94% | −1.48pp | 47.99% / 47.81% | −0.1717% | 40.19% |
| **S2 fade** | 15m | 403,401 | **52.06%** | **+2.65pp** | 52.01% / 52.19% | −0.1321% | 43.83% |
| D10 continuation | 15m | 183,998 | 47.40% | −2.02pp | 47.50% / 47.14% | −0.1841% | 40.68% |
| **D10 fade** | 15m | 183,998 | **52.60%** | **+3.19pp** | 52.50% / 52.86% | **−0.1191%** | 45.32% |
| S3 continuation | 15m | 236,666 | 47.61% | −1.80pp | 47.76% / 47.26% | −0.1800% | 40.70% |
| **S3 fade** | 15m | 236,666 | **52.39%** | **+2.97pp** | 52.24% / 52.74% | −0.1229% | 44.95% |
| S2 continuation | 1h | 90,221 | 48.31% | −0.68pp | 48.69% / 47.41% | −0.1711% | 43.68% |
| **S2 fade** | 1h | 90,221 | **51.69%** | **+2.70pp** | 51.31% / 52.59% | −0.1536% | 46.72% |
| D10 continuation | 1h | 47,694 | 48.22% | −0.77pp | 48.73% / 47.03% | −0.1524% | 44.11% |
| **D10 fade** | 1h | 47,694 | **51.78%** | **+2.79pp** | 51.27% / 52.97% | −0.1727% | 47.20% |

- **Fade beats continuation in all 10 rule/timeframe cells.** Continuation is worse than a coin flip everywhere (47.4–48.3%); fade is above 50% everywhere (51.7–52.6%).
- **Breadth is real:** at 15m all 24/24 coins show fade > 50% and continuation < 50% (same 24/24 at 1h). This is a genuine small mean-reversion effect, not a pooled artifact — but only ~+2–3pp over base.
- **It does not survive fees.** Best P&L is 15m D10 fade at −0.1191%/trade. ~75–82% of trades exit at the 4-bar time-stop (SL/TP at 1.5×/3× a *spike* bar's range are far away); TP is reached only 3–4.5% of the time while SL is hit 17–21%. The ~+2pp sign edge is worth only ~+0.03%/trade gross — about a fifth of the 0.15% fee. Every per-coin fade P&L is also negative.

## (b) Effort-vs-result and volume percentile (Worker 2)

- **(c1)** long candle on low volume (range ≥ Q3, volume ≤ Q1) — trade AGAINST the bar. **(c2)** short candle on high volume (range ≤ Q1, volume ≥ Q3) — trade WITH the bar. Range-per-unit-volume of c1 bars is 3.44× trailing median (the filter selects what it claims); c2 bars 0.27×.
- **(d)** volume percentile alone — trade WITH the bar: top quartile, bottom quartile, top decile, bottom decile.
- Hit rates below are vs the mixed long/short chance benchmark (≈50% for balanced mixes; the workers' base-rate error moves this by ≤0.1pp, so these figures stand).

| Rule | TF | n | Hit 4-bar | Hit − chance | Split first70 / last30 | P&L net/trade |
|---|---|---|---|---|---|---|
| c1 long-on-lowvol (against) | 15m | 7,574 | 48.96% | −1.24pp | −1.66pp / −0.26pp | −0.132% |
| c1 long-on-lowvol (against) | 1h | 1,188 | 50.25% | −0.09pp | +0.71pp / −1.94pp | −0.083% |
| **c2 short-on-highvol (with)** | 15m | 12,728 | **45.55%** | **−4.56pp** | −4.36pp / −5.02pp | −0.143% |
| c2 short-on-highvol (with) | 1h | 2,227 | 48.14% | −1.98pp | −1.48pp / −3.15pp | −0.072% |
| d_high_q (with) | 15m | 432,396 | 46.79% | −3.25pp | −3.12pp / −3.54pp | −0.156% |
| d_high_q (with) | 1h | 110,331 | 47.79% | −2.24pp | −1.85pp / −3.15pp | −0.132% |
| d_low_q (with) | 15m | 449,575 | 46.75% | −3.26pp | −3.12pp / −3.60pp | −0.142% |
| d_low_q (with) | 1h | 122,374 | 48.46% | −1.56pp | −1.37pp / −2.01pp | −0.117% |
| d_top_decile (with) | 15m | 183,998 | 46.35%* | −3.70pp | −3.51pp / −4.13pp | −0.172% |
| d_top_decile (with) | 1h | 47,694 | 47.61%* | −2.41pp | −1.87pp / −3.67pp | −0.119% |
| d_bot_decile (with) | 15m | 194,437 | 46.79%* | −3.21pp | −3.03pp / −3.62pp | −0.141% |
| d_bot_decile (with) | 1h | 54,873 | 48.52%* | −1.51pp | −1.21pp / −2.22pp | −0.121% |

\* ties counted as misses (see reconciliation note); ties-excluded equivalents are ~1pp higher and do not change any conclusion.

- **Every rule on both timeframes is below chance.** Best is 1h c1 at −0.09pp — zero, and it flips to −1.94pp in the last-30% split (instability, not an edge). Worst is 15m c2 at −4.56pp, consistent in both splits.
- **High-volume and low-volume bars are equally non-directional** (d_high_q −3.25pp vs d_low_q −3.26pp at 15m; top decile −3.70pp vs bottom decile −3.21pp). They differ only in volatility: mean |ret4| after top-decile bars 1.12% vs 0.69% base at 15m (2.08% vs 1.39% at 1h); after bottom-decile bars 0.48% / 1.03%.
- **No rule survives fees:** best net/trade −0.072% (1h c2), worst −0.172% (15m top decile). Exit shares explain why (d_high_q 15m: TP 2.7% / SL 12.3% / time-stop 85.0%) — a 3×-range TP is almost never reached in 4 bars while the 1.5×-range SL is hit 4.5× as often.

## (c) Volume trend (Worker 3 — hit-minus-base CORRECTED against true bases)

Trend = OLS slope of log quote volume over the last N bars; trade IN the signal-bar direction.

| Rule | TF | n | Hit 4-bar | Hit − base (corrected) | Split first70 / last30 | P&L net/trade |
|---|---|---|---|---|---|---|
| N=8 rising | 15m | 854,637 | 46.64% | −2.78pp | −0.87pp / −1.02pp (uncorrected) | −0.166% |
| N=8 falling | 15m | 891,606 | 47.03% | −2.39pp | −0.37pp / −0.91pp (uncorrected) | −0.160% |
| N=24 rising | 15m | 861,187 | 46.90% | −2.52pp | — | −0.165% |
| N=24 falling | 15m | 884,695 | 46.77% | −2.65pp | — | −0.160% |
| N=24 rising | 1h | 220,376 | 47.87% | −1.12pp | — | −0.159% |
| N=24 falling | 1h | 232,119 | 48.35% | −0.64pp | +0.55pp / −0.25pp (uncorrected) | −0.163% |

- **Volume trend is noise — and with the corrected bases, every arm is below base.** The worker's reported "best +0.31pp" (1h N=24 falling) was an artifact of its wrong base rate; against the true 48.99% base it is −0.64pp, and it flips sign in the last-30% split anyway. All 12 arm/split P&L rows lose ≈ −0.16%/trade.

## (d) Magnitude — the finding REPLICATES (Worker 3, independently verified)

Top-decile volume bar (trailing 30d) → big move over the next 4 bars. Pooled, 24 coins:

| TF | Split | n (top) | \|ret4\| ≥ 2% | \|ret4\| ≥ 3% | \|ret4\| ≥ 5% |
|---|---|---|---|---|---|
| 15m | all | 188,940 | **15.14% vs 5.38%** (2.8×) | **6.60% vs 1.82%** (3.6×) | **1.71% vs 0.35%** (4.9×) |
| 15m | first70 | 130,403 | 16.25% vs 6.04% | 7.11% vs 2.07% | 1.84% vs 0.40% |
| 15m | last30 | 58,537 | 12.36% vs 4.11% | 5.28% vs 1.36% | 1.39% vs 0.26% |
| 1h | all | 47,909 | **36.40% vs 21.86%** (1.7×) | **21.52% vs 10.58%** (2.0×) | **7.98% vs 2.95%** (2.7×) |
| 1h | first70 | 33,105 | 38.22% vs 23.89% | 22.77% vs 11.79% | 8.55% vs 3.41% |
| 1h | last30 | 14,804 | 32.28% vs 17.80% | 18.69% vs 8.26% | 6.64% vs 2.09% |

- The lift holds in **both** chronological halves and for **every one of the 24 coins** (BTC weakest in absolute terms, 0.73% vs 0.16% at 15m, still 4.5×; PEPE 10.19% vs 2.78%; STRK 12.57% vs 3.19%).
- **Direction check (reverse):** P(up | big ≥3% move follows a spike) = 55.01% at 15m — but the control P(up | big ≥3% move, *all* bars) is 53.11%, so the spike adds only +1.9pp over the background up-tilt of big moves in this window (bull-market drift). At 1h: 52.31% vs control 50.84% (+1.5pp). **Volume predicts magnitude, not direction — the earlier big-move finding stands, on 24 coins instead of 3.**

## (e) Straddle — the magnitude edge is not tradeable (Worker 3)

15m, top-decile volume bar, open BOTH a long and a short at the signal close (1 unit each, pair notional 2). Each leg stops at 1.5× signal range, TPs at 3× range, both legs close at the 4-bar horizon. Fees 0.15% per leg.

| Split | Trades | Mean net / trade (pair notional) | Median | Pairs net > 0 | One leg TP | Both legs SL |
|---|---|---|---|---|---|---|
| all | 188,940 | **−0.150%** | −0.150% | 12.02% | 6.88% | 0.96% |
| first70 | 130,403 | −0.150% | −0.150% | 12.11% | 6.63% | 0.88% |
| last30 | 58,537 | −0.154% | −0.175% | 11.83% | 7.45% | 1.14% |

- A leg TPs only 6.88% of the time (needs a 4.5% move in 4 bars; mean signal-bar range is 1.50%). Both-legs-SL whipsaw is rare (0.96%) — the modal outcome is both legs drifting to the horizon near entry and each paying 0.15% in fees, hence the median −0.150%. Long leg mean −0.13%, short leg −0.17% (symmetric — no direction).
- **Breakeven:** in the clean two-outcome case (TP+SL vs both-SL), breakeven needs a **71.1%** TP+SL rate; observed is 6.9%. At the observed 6.9% TP rate the winning leg would need to pay roughly 10× its 3×-range TP to cover the bleed. **Two fee charges plus a 4.5% TP hurdle inside 4 bars kill the magnitude edge.**

## Direction vs magnitude — the split, stated plainly

| | Direction (which way?) | Magnitude (how big?) |
|---|---|---|
| Volume spike | Fade +2–3pp (real, small, 24/24 coins); continuation below chance | Top-decile volume → 3.6× the base rate of ≥3% next-4-bar moves at 15m (2.0× at 1h) |
| Effort-vs-result | Below chance everywhere (−0.1 to −4.6pp) | High-volume bars → bigger next moves; low-volume → smaller (mean \|ret4\| 1.12% vs 0.48% at 15m) |
| Volume percentile | Below chance everywhere, high = low | Same magnitude pattern |
| Volume trend | Below base everywhere (corrected) | Not tested for magnitude; trend adds nothing to direction |
| Tradeable? | No — best rule loses −0.12%/trade net | No — straddle loses −0.15%/trade net |

## What survives, and what doesn't

- **Survives as a fact:** (1) volume spikes mark short-term reversals, not continuations — fade wins in 10/10 cells with 24/24-coin breadth; (2) volume predicts the *size* of the next move with a 2–3.6× lift, on all 24 coins, in both halves. Both were already known in weaker form (the magnitude finding from the earlier 3-coin batch); both now replicate on 24 coins.
- **Does not survive as a trade:** no volume-only rule makes money net of 0.15% fees at any timeframe tested. The fade edge (+3.2pp best) is worth ~+0.03%/trade gross against a 0.15% fee; the straddle pays fees twice for a 6.9% TP rate. The ladder (1.5×/3× range, 4-bar stop) is decorative at this horizon — 60–85% of trades time out, TP is reached 3–9% of the time.
- **Follow-up candidates (hypotheses only, none tested):** a fade rule with a *tighter* stop/target (the current 1.5×/3× range structure wastes the edge — but the earlier exit-fix batch already found wider/tighter stop changes don't turn ladder EV positive, so this is a weak lead); a volatility-sized position rather than a straddle (size up after volume spikes, direction from elsewhere — but that concedes direction comes from outside volume, which is the point of this test).

## Files

- Consolidated report: this file.
- Worker outputs: `research/volume-only/worker1-spike.{json,md,py}`, `worker2-effort.{json,md,py}`, `worker3-trend-magnitude.{json,md,py}`.
- Reconciliation scripts (independent recomputation): `/tmp/reconcile_base.py`, `/tmp/reconcile_base2.py` — ephemeral; rerun from the worker scripts if needed.
