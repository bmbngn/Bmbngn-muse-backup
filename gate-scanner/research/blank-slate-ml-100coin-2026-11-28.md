# Blank-slate ML on the 100-coin dataset — Part A

Date: 2026-11-28. Coordinator + 3 workers. Written from raw data only.

## Isolation

This analysis was done by a fresh instance. No prior report, memory file, goal file, or conclusion was read or used — only the Binance klines zips in `~/workspace/gate-scanner/research/data/`. Every finding below was derived from that data by the three workers (direction, long-timeframe/magnitude/heterogeneity, bounce), and every headline number was verified by the coordinator against the workers' JSON outputs on disk.

## Data

- Universe: 100 coins (24 originals + 76 new). 12 validation coins on disk (DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR) were ignored.
- Bars (Sep 2024 – 25 Nov 2026): 15m 7,136,926 / 1h 1,784,233 / 4h 446,067 / 12h 148,697 (resampled from 1h) / 1d 74,357 (resampled from 1h). 3d resampled from 1h (~272 bars/coin).
- Timestamps normalised (÷1000 when ≥10¹⁴, µs→ms), sorted, deduped. Listing-date starts recorded per coin (e.g. HYPE Sep 2026, AERO Jul 2026) — not gaps.
- Method, all workers: chronological splits only (walk-forward / 60-40 and 70-30), NEVER shuffled cross-validation. Features use only bars closed before the prediction point. n≥100 to report a rate. Fees 0.15% round trip wherever a trade is costed.

## Q1 — What predicts DIRECTION?

**Pooled AUC (chronological splits; split A, split B in brackets).**

| TF / target | LogReg | LightGBM/XGB | Momentum | Mean-reversion | RSI |
|---|---|---|---|---|---|
| 15m next-1 | 0.533 [0.532] | **0.550** [0.543] | 0.478 | 0.529 | 0.523 |
| 15m next-4 | 0.532 [0.525] | 0.535 [0.524] | 0.475 | 0.521 | 0.531 |
| 1h next-1 | 0.528 [0.530] | 0.530 [0.527] | 0.475 | 0.525 | 0.524 |
| 1h next-4 | 0.522 [0.528] | 0.517 [0.517] | 0.472 | 0.521 | 0.528 |
| 4h next-1 | 0.521 [0.521] | 0.508 [0.516] | 0.473 | 0.533 | 0.520 |
| 4h next-4 | 0.516 [0.535] | 0.508 [0.521] | 0.473 | 0.527 | 0.525 |
| 12h next-1 | 0.513 [0.531] | 0.510 [0.522] | 0.486 | 0.504 | 0.507 |
| 12h next-4 | 0.522 [0.546] | 0.526 [0.545] | 0.476 | 0.509 | 0.502 |
| 1d next-1 | 0.524 | 0.527 | 0.485 | 0.504 | — |
| 1d next-4 | 0.526 | 0.533 | 0.492 | 0.505 | — |
| 3d next-1 | 0.542 | 0.526 | 0.536 | 0.491 | — |
| 3d next-4 | 0.547 | 0.530 | 0.546 | 0.480 | — |

Per-coin mean AUC ≈ 0.51 on every cell. LightGBM ≈ LogReg everywhere — no missed non-linearity. Pooled LogReg 15m next-1 coefficients: RSI −0.070, ret1 −0.039, ret24 +0.034 — all |coef| ≤ 0.07.

What predicts: only weak short-horizon **mean reversion** (reversal-rule AUC 0.50–0.53 on all 8 short-TF cells; high RSI predicts down). What does not: **momentum** (AUC 0.47–0.49 — anti-predictive on every cell), volume ratio, taker-buy share, volatility, distance from low.

**Net of fees: every traded signal loses.** All 48 model/rule × timeframe × target rows lose −0.14% to −0.70% mean net per trade; gross edge ≈ +0.00–0.01% per trade at 15m against a 0.15% fee. (Caveat: the fixed −1%/+2% stop/target was far too tight for 4h/12h — stop-hit 45–84% — so long-horizon net numbers mostly measure stop-churn; the 15m read is the clean one.)

## Q4 — Are there coin × timeframe cells above 60%?

Yes, in raw accuracy — and they are (almost) all an artefact. This is the most important table in the report.

**Top 5 cells by raw accuracy (15m next-1, split A):**

| Cell | Accuracy | n | P(up) | Always-down scores | Excess over majority |
|---|---|---|---|---|---|
| XVS 15m next-1 | 70.6% | 23,493 | 0.295 | 70.6% | +0.05pp |
| HOT 15m next-1 | 66.7% | 23,493 | 0.331 | 66.9% | −0.2pp |
| WLFI 15m next-1 | 66.1% | 12,965 | 0.341 | 65.9% | +0.2pp |
| POLYX 15m next-1 | 66.1% | 23,522 | 0.339 | 66.1% | 0.0pp |
| PEPE 15m next-1 | 65.1% | 23,522 | 0.350 | 65.0% | +0.1pp |

**The catch:** the test windows are bearish — P(up) is 0.29–0.40 for the flagged coins — so always predicting DOWN alone scores 60–71%. 28 cells score above 60% raw on split A and 10 stay above 60% on split B, but measured against the majority baseline, 25 of the 28 are within ±0.5pp on split A, and **zero** beat it by >0.5pp on split B at any usable sample size. The 3 split-A exceptions are small-n 12h cells (ASTER +10.8pp n=241 → 53.5% on split B; PNUT +3.6pp n=439 → 56.2%; ENJ +1.0pp n=482 → 55.9%). Split B overlaps split A on 70–80%, so it is only a partial check — and the cells fail even that.

**On 1d/3d:** 34 hit flags + 27 AUC flags above 0.60. Most hit flags do NOT beat their base rate (e.g. ENJ 0.622 vs base 0.670). Nine AUC ≥ 0.60 cells confirm on a second split (70/30):

| Cell | AUC split 60/40 → 70/30 |
|---|---|
| ETH 3d next-1 LR | 0.692 → 0.639 |
| ICP 3d next-1 LR | 0.671 → 0.681 |
| ETHFI 3d next-1 LR | 0.629 → 0.700 |
| CHZ 3d next-1 LR | 0.632 → 0.618 |
| SFP 3d next-1 XGB | 0.654 → 0.623 |
| RENDER 3d next-4 XGB | 0.637 → 0.655 |
| ONDO 1d next-4 LR | 0.622 → 0.622 |
| GNO 1d next-4 LR | 0.610 → 0.600 |
| 2Z 1d next-4 LR | 0.630 → 0.673 |

Plus one rule cell beating base on both splits: PUMP 1d next-1 mean-reversion, hit 0.605 vs base 0.515 (split-70: 0.627 vs 0.524).

**Multiple-testing caveat (binding):** ~800 coin × timeframe × horizon × model cells were tested on 1d/3d alone. At n≈100, SE(AUC)≈0.05, so AUC ≥ 0.60 is ~2σ and dozens of such cells are expected under pure chance; ~30 were found — consistent with chance. The 9 survivors are the interesting tail, not a tradeable claim. None is believable without a fresh out-of-sample window.

**Answer to Q4:** raw >60% cells are plentiful and meaningless; after the majority-baseline and multiple-testing corrections, no cell is a demonstrated edge. The 9 + PUMP are the only candidates worth a trade test — which is exactly what Part B does (Strategy S2).

## Q2 — What predicts MAGNITUDE?

Genuinely predictable at short horizons, and mostly volatility clustering.

| TF (next-1) | Big-move AUC (XGB) | Predicted-big actually big | Base (25%) | R² |
|---|---|---|---|---|
| 15m | 0.716 | 36.8% | 25% | 0.05–0.10 |
| 1h | 0.700 | 34.5% | 25% | — |
| 4h | 0.645 | 31.1% | 25% | — |
| 12h | 0.597 | 24.9% | 25% | — |
| 1d | 0.555 | 22.4% | 25% | negative |
| 3d | 0.554 | 19.4% | 25% | negative |

Rolling volatility alone gives big-move AUC 0.66–0.69 on 15m/1h; the full model adds ~0.03. The signal decays to chance by 1d/3d.

**Direction adds nothing on big moves:** P(up | predicted big) 0.46–0.47 vs P(up | big) 0.49–0.50 vs P(up | all) 0.45–0.47. Big moves are symmetric.

**Is it monetisable? No — not from this evidence.** Mean |return| on predicted-big bars exceeds the 0.30% two-leg fee on every timeframe (15m next-1: 0.54%, net +0.25%; 1h: 1.02%, +0.72%; 1d: 3.74%, +3.44%), but that is NOT profit: a straddle pays option premium, which IS the market's price of expected |return| — premium, spread and decay are not in klines data, and a long+short perp pair nets zero minus fees. The edge would require buying options below fair value because implied vol underprices predictable realised vol — untestable here, and crypto implied vol typically sits above realised vol.

## Q3 — Do coins behave differently?

Yes in wildness, no in direction predictability.

- **(a) Nothing works anywhere** (max AUC ≤ 0.52 across every testable direction cell, all timeframes): HYPE, SKY, WIN. (HYPE caveat: very short history, only 4 testable cells.) The median coin's best AUC is 0.518, so "nothing works" is nearly the default.
- **(b) Better than the pool — direction:** the 9 split-confirmed cells above + the PUMP rule. **Magnitude:** SUN (big-AUC 0.832 / 0.814 / 0.775 / 0.720 across 15m/1h/4h/12h), SYN (0.788 / 0.788 / 0.749), ASTER (0.790 / 0.776 / 0.701). Weakest magnitude: AERO (0.63 / 0.61), HYPE (0.62), PUMP 4h (0.55).
- **(c) Erratic / manipulation-prone by data-derived measures** (extreme-bar frequency = share of 1h bars >5%; wick = median (high−low)/|close−open|; vol-spike-no-follow = share of top-5% volume bars whose next bar is below median |return|): most extreme bars — SYN 2.07%, BANANAS31 1.99%, MUBARAK 1.75%, BROCCOLI714 1.63%, PNUT 1.46%. Top-quartile on both extreme bars and wick — ZEC, WLD, PUMP, MUBARAK, BANANAS31, DCR, BROCCOLI714, ATM, PENGU, TRUMP. Single most erratic coin — BROCCOLI714 (lag-1 autocorrelation −0.264 vs next-most −0.089; highest 1h vol 2.32%/bar). Two measures failed as discriminators, stated honestly: wick ratio is 2.00–2.35 for ALL coins, and vol-spike-no-follow is 0.15–0.46 everywhere (volume spikes usually ARE followed by moves).
- **Do the wild coins fail more? No clear link.** Their best 15m/1h direction AUCs are 0.508–0.528 — chance — but so is every other coin's (median 0.518; corr of wildness vs best AUC −0.03 to −0.25). Coins differ 5× in volatility and 100× in extreme-bar frequency, but not in direction predictability — only in magnitude predictability.

## Q5 — Do sharp drops get followed by bounces?

Yes — but only violent single-bar crashes, and the effect is fading.

**Strongest pooled cell: 4h, single bar down ≥10%** — n=664, P(up next 4 bars) **64.9% vs base 47.6% (+17.3pp)**, P(up next 1 bar) 61.6% vs 47.8%, mean next-4-bar return **+4.96%**, P(recover ≥50% of drop) 35.2%. Split-sample: first 70% n=524, 67.6% / +5.80%; **last 30% n=140, 55.0% / +1.82%** — still positive but much weaker. Runners-up: 12h drop≥10% single bar (n=1,300, 60.2%, +3.28%), 1h drop≥10% (n=405, 62.7%, +1.44%).

**Bigger drops bounce more, monotonically** (4h single-bar: 2%→49.2%, 3%→50.0%, 5%→51.4%, 10%→64.9% — the jump concentrates at ≥10%). **Faster drops bounce more:** single-bar crashes beat slow slides on 1h (52.5% vs 50.2%) and 4h (51.3% vs 47.9%, slide mean −0.19%); tie on 15m; mixed on 12h/1d. Volume is uninformative for single-bar drops (crash bars are high-volume by construction). Small drops (2–5%) and slow 24-bar slides barely bounce (+2–5pp, mean +0.02–0.2%); on 1d, 24-bar drops continue down (42.5% vs 44.8%, mean −0.72%).

**Per coin:** the edge is broad, not a single-coin artefact — but per-coin n is tiny (5–29 for the strongest cell), so any per-coin ranking is noise-dominated. Largest-n coins: SYN 18/26 (69.2%, +6.64%), BANANAS31 14/29 (48.3%, −4.01%), GPS 11/25 (44.0%). Top by rate (n≥5): AR 5/5, ENS 6/6, ALGO 5/5, RSR 8/9, DUSK 7/8. Bottom: AWE 1/5, ASTER 1/5, WIN 2/8, XVS 2/6, 1MBABYDOGE 3/8.

**Mirror image (sharp rises):** much weaker and asymmetric. Best: 1h single bar up ≥10%, n=764, P(down next 4) 60.6% vs base 52.2% (+8.4pp) but mean only −1.14%. 4h rise≥10%: P(down next 4) 59.1% yet mean next-4-bar return is +0.24% (frequent small pullbacks, a few further moonshots dominate). Downside crashes mean-revert ~+5%; upside spikes ~−1% at best.

**Trade check (strongest cell, buy at close, hold 4 bars, 1x):** mean gross +4.96%/trade, **mean net after 0.15% fees +4.81%/trade**, net win rate 64.2%. It survives fees easily — fees are 3% of the mean gain. Caveats that matter more than fees: zero slippage assumed at the close of a −10% bar; events cluster in crashes so 664 trades are far from independent; the edge decays in the recent window; only ~0.25 signals/coin/month; only 35% recover half the drop — the mean rides a fat right tail. No stop was modelled.

## Cross-worker reconciliation

- Worker 1's 15m test-window n (2,140,296) is 30% of Worker 3's 15m bar count (7,136,926) — consistent.
- Worker 2's first pooled direction numbers (XGB AUC 0.59 1d / 0.63 3d) were WRONG — the pooled split cut a concatenated coin-major array by row index, putting whole coins in train vs test. Redone correctly (per-coin 60/40 first, then concatenate); the corrected numbers are used throughout this report and the wrong ones are kept in Worker 2's JSON under `direction_pooled` for audit only.
- Worker 3's first 15m run loaded zero bars (directory is `_klines15`, not `_klines15m`); fixed and reran clean.
- Base rates differ across workers because test windows differ (bearish tilt in Worker 1's 70–100% window vs Worker 2's 60–100% window); every claim above is judged against its own window's base rate, not a single global base.

## One-line verdict

**Direction is a coin flip on all 100 coins at every timeframe (pooled AUC ≤ 0.55, every traded signal loses net of fees); the >60% cells are a bear-market base-rate artefact and the multiple-testing tail is unproven; magnitude is genuinely predictable at 15m/1h but not monetisable from klines — and the single real exception is the violent-crash bounce (4h ≥10% drop: 64.9%, +4.81% net), which is fading in the recent window.**

## Worker outputs

- `blank-slate-ml-100coin/worker1_direction.{json,md,py}` — direction + >60% scan, 15m/1h/4h/12h
- `blank-slate-ml-100coin/worker2_longtf_magnitude.{json,md}` (+ `worker2_run.py`) — 1d/3d direction, magnitude, heterogeneity
- `blank-slate-ml-100coin/worker3_bounce.{json,md,py}` — sharp-drop bounce
