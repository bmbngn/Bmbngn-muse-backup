# Informed 3 strategies + trade tests — Part B

Date: 2026-11-28. Coordinator + 3 workers (B1 S1, B2 S2, B3 S3). This run is INFORMED: it read Part A (`informed-ml-100coin-2026-11-28.md`) and the worker files behind it, plus the blank-slate Part B. The 3 strategies below were designed from the COMBINED findings (Part A + everything before it). The 9-cell tail is deliberately NOT traded again — Part A killed it (fully explained by the broad weak 3d signal plus small-n noise; 0 accuracy-excess cells on held-out coins) — so no strategy here is built on it.

## Common test parameters

- $10 initial capital, 1 Sep 2024 → 25 Nov 2026, 0.15% round-trip fees, warmup rule (trade only once enough bars exist), hard kill-switch: stop trading if equity falls below $8.00 (never fired for any strategy).
- Fill at close with zero slippage (stated assumption — the least realistic one in S1/S2, see below).
- Each worker wrote its design file BEFORE running any backtest; no rule was changed after seeing a backtest.
- Controls, daily-close convention: buy at the first 1d close on/after 1 Sep 2024 (BTC $57,301.86 → $60,458.01). Full window: BTC **$10.5350** (+5.35%), equal-weight 100 coins **$7.3234** (−26.77%). Second half standalone ($10 invested 1 Jul 2025): BTC **$5.7122** (−42.88%), EW100 **$7.3216** (−26.78%).

## The 3 strategies as designed (frozen before results)

**S1 — Later-Legs Crash Bounce.** From Part A Q1: a single 4h bar down ≥10% bounces 64.9% over the next 4 bars, but first legs average −0.50% while legs with 1–5 priors in 16h average +8.68%. Rules: buy at the close of a 4h bar down ≥10% vs the previous close, ONLY when ≥1 prior such signal occurred in the last 16h; 1% of equity per trade; NO concurrent-position cap; hold exactly 4 bars (16h); exit at close; no stop, no target; one position per coin at a time.

**S2 — High-Vol Later-Legs Bounce.** From Part A Q4: A3's best combination was bounce + high-vol regime filter ($10.6228 vs $10.2507 bounce alone, DSR 0.414). Rules: S1's rules PLUS A3's high-vol regime definition used verbatim (trailing 20-bar std over t−20..t−1 above its trailing-180-bar median), quoted in the design file, not redefined or tuned. Asks whether the filter ALSO helps the later-legs bounce.

**S3 — ASTER 12h LogReg forward test.** From Part A Q2/Q3: the SOLE cell surviving every check (ASTER 12h next-4 LogReg, accuracy 64.9–68.3%, excess +10.4 to +12.7pp, AUC 0.64–0.74). Rules: at each 12h close, A2's feature definitions and LogReg spec (StandardScaler + LogReg C=1.0, p>0.5 rule) used verbatim; walk-forward expanding-window retraining at each month start on bars closed before the prediction point; predicted up → long, down → short; hold exactly 4 bars (48h); exit at close; no stop/target; 2% per trade, max 1 concurrent (single coin). The cell was selected best-of-1,156 on this same window, so this is the first out-of-sample-ish check of the cell, not a clean holdout.

## Results

| Strategy | Final capital | Return | 2nd half (Jul 2025 → Nov 2026) | Max DD | Trades | Win rate | Mean net/trade |
|---|---|---|---|---|---|---|---|
| **S1 Later-Legs Bounce** | **$13.6564** | +36.56% | $10.4300 (+4.30%) standalone | −0.90% | 371 | 77.09% | +8.93% |
| **S2 High-Vol Later-Legs** | **$12.6330** | +26.33% | $12.1199 → $12.6330 (+4.23%) | −0.89% | 288 | 77.08% | +8.487% |
| **S3 ASTER 12h LR** | **$10.0794** | +0.79% | $10.0794 (+0.79%) — all trades in 2H | −0.66% | 150 | 62.67% | +0.2651% |
| BTC buy-and-hold | $10.5350 | +5.35% | $5.7122 (−42.88%) | — | — | — | — |
| Equal-weight 100 coins | $7.3234 | −26.77% | $7.3216 (−26.78%) | — | — | — | — |

Kill-switch never fired for any strategy. Ranked: S1 (+36.56%) > S2 (+26.33%) > S3 (+0.79%). S1 and S2 beat both controls in both windows; S3 beats the EW basket but loses to BTC.

## S1 — replicates exactly, but the edge is in-sample and faded

- **Replication is exact to the cent:** $13.6564, −0.90% max DD, 371 trades, 77.09% win, +8.93% mean net — identical to A1's variant (c) on every metric, including the stop variant ($13.5337) and the signal counts (664 signals, 266 first legs skipped, 27 holding-skipped, prior buckets identical to 5dp). The $13.66 is a property of the rule and the data, not of one script.
- **Second half standalone: $10.4300 (+4.30%), 168 trades, 67.26% win, +2.57% mean net/trade.** The fade shows up almost exactly in trade terms: mean/trade falls from +8.93% to +2.57%, win rate 77.1% → 67.3%. Equity path: $10 → $13.09 by Jul 2025, then essentially flat (+4.3% over the last 17 months). The stop sensitivity flips sign in the second half ($10.5227 beats no-stop $10.43, though it still cuts win rate to 57.1%) — reported only, main result unchanged.
- **Least realistic assumption: peak concurrency is 86 simultaneous positions** (Oct 2025 crash cluster), i.e. 86% of equity deployed at once — all assumed to fill at the close of −10% bars with zero slippage.
- Method note: one controls-only deviation from the frozen design — the design first said controls charge no fees, but the headline values prove the 0.15% fee was charged (BTC $57,301.86 → $60,458.01 = $10.5508 gross × 0.9985 = $10.5350 exactly). Corrected in the design doc and code, annotated in both; no strategy rule was touched and strategy numbers are identical before/after.

**S1 verdict:** the strongest strategy in the combined archive, and it replicates exactly — but it is in-sample (the rule was designed from the same buckets it is tested on) and faded: the second half alone makes +4.30% at +2.57%/trade, and the result leans on zero-slippage fills across up to 86 simultaneous crash positions.

## S2 — the high-vol filter HURTS the later-legs bounce

- **$12.6330 (+26.33%) vs S1 $13.6564 (+36.56%) through the same engine** — S1 replicates exactly ($13.6564, −0.90% DD, 371 trades, 77.09% win), so the comparison is apples-to-apples. The gap (−$1.02, −10.2pp) is the finding. Max DD −0.89% (no benefit), DSR 0.985 vs S1 0.982 (no benefit). In the second half the filter is roughly neutral (+4.23% vs +4.30%); the damage is in the first half.
- **Why it hurts:** the diagnostic cell shows A3's filter separates first legs, not later legs. Within later legs, the low-vol bucket the filter discards averages **+9.84%/trade (n=89, 76.4% win)** vs high-vol **+7.94% (n=309, 75.4%)**. The later-legs condition already does the regime selection the filter was proxying for. A warmup decomposition isolates the effect: filter alone −$0.95, 200-bar warmup alone only −$0.08 (S1-with-warmup200 diagnostic: $13.5781).
- Method note: one documented deviation — A1's docstring says "warmup 2 bars" but its code enforces none beyond a signal needing a prior bar; B2's first run enforced idx≥2 ($13.7028) and corrected S1's warmup to 1 bar to match A1's code. S2's rules were untouched. Recorded in the write-up; design file left unedited.
- Caveats: in-sample on the discovery window (both DSRs clear 0.95 numerically, but that is not proof of a live edge); zero-slippage fills across up to ~40 simultaneous positions is the least realistic assumption.

**S2 verdict:** do not stack the high-vol filter on the later-legs regime — it discards the best bucket (+9.84%/trade low-vol later legs) and costs $1.02 with no drawdown or DSR benefit.

## S3 — survives, barely matters

- **$10.0794 (+0.79%), max DD −0.66%, 150 trades (37 longs, 113 shorts), 62.67% win, +0.2651% mean net/trade** (gross +0.4151%, fee 0.15%). Best +12.67%, worst −15.73% (both on notional). Kill-switch never fired.
- **Second half is identical to the full window** — ASTER listed 6 Oct 2025 and the 200-row warmup ends 28 Jan 2026, so all 150 trades fall inside Jul 2025 → Nov 2026. First trade 28 Jan 2026 00:00 UTC, exactly as the design predicted pre-backtest.
- **Live walk-forward accuracy did NOT collapse:** 64.67% overall (excess +11.33pp over the 53.33% always-down baseline), AUC 0.6271 — inside A2's in-sample ranges on both halves (Jan–Jun 2026: 61.04%, +6.49pp; Jul–Nov 2026: 68.49%, +16.44pp). One soft spot: live AUC 0.6271 is just below A2's lowest split (0.6361). The cell was selected best-of-1,156 on this same window and forward trades overlap A2's test bars, so this is "survived one more window", not a clean holdout or proof.
- Method: A2's `feats_w1` / `fit_lr` / loader / resampler imported verbatim; 12h bars resampled from 1h (not native 12h files); 11 monthly expanding-window refits; no lookahead (training rows only j+4 ≤ i). Verified: 3 sampled trades recomputed from raw closes (match <0.001pp), final equity re-walked from all 150 trades ($10.0794 exact).

**S3 verdict:** the only cell that did not collapse forward — but worth ~8 cents at prudent size. Hold at 2% or less and re-test only on genuinely fresh post-25-Nov-2026 data.

## Controls reconciliation

- B1 and B2/B3 agree on the full-window controls once fees are accounted for: B2/B3 reported gross controls (BTC $10.5508, EW100 $7.3344); ×0.9985 = the net headline figures ($10.5350, $7.3234) exactly.
- Second-half EW100 differs by convention and is documented, not an error: B1's standalone ($10 invested 1 Jul 2025, late-listed coins bought at listing) gives $7.3216 (−26.78%); B3's continuation (Sep-2024 position carried through, $8.5949 at 1 Jul 2025 → $7.3344) gives −14.67%. The baskets differ because a fresh Jul-2025 investment re-weights everything equally at Jul-2025 prices while the carried position keeps its drifted weights. No strategy verdict changes under either convention — all three strategies beat EW100 in the second half under both (−26.78% and −14.67%), and all three beat BTC's −42.8% second half. Second-half BTC agrees across workers (−42.88% vs −42.79%, a 30-Jun/1-Jul close-boundary difference).

## Overall verdict for Part B

The strongest strategy in the combined archive (S1, +36.56%) is the one built on the only fee-surviving measured edge — and it replicates exactly, which is the good news, while the bad news is that it is in-sample, faded to +4.30% in the second half, and leans on zero-slippage fills across up to 86 simultaneous crash positions. The best combination from Part A makes the bounce worse, not better (S2, +26.33%). The one ML cell that survived every check survives its forward trade test too (S3, +0.79%) — and earns almost nothing. None of the three is a proven live edge; the two things worth carrying forward are narrow: a genuinely held-out test of the later-legs bounce on fresh post-25-Nov-2026 data (or fresh coins) before any size above 1%, and the same for the ASTER cell at 2% or less.

## Worker outputs

- `informed-3-strategies/workerB1_s1_design.md`, `workerB1_s1.{json,md,py}` — S1
- `informed-3-strategies/workerB2_s2_design.md`, `workerB2_s2.{json,md,py}` — S2
- `informed-3-strategies/workerB3_s3_design.md`, `workerB3_s3.{json,md,py}` — S3
