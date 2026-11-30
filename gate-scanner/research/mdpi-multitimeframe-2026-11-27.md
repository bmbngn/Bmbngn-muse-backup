# MDPI Forecasting (2026) multi-timeframe pipeline — replication on our data

**Date:** 2026-11-27. **Paper:** Nagy & Valaskova, "Multi-Timeframe Feature Engineering
for Bitcoin Market Prediction: A Price-Level-Agnostic Machine Learning Approach",
*Forecasting* 2026, 8(3), 40. DOI: 10.3390/forecast8030040.
**Scope:** literature shortlist item #2. MEASUREMENT ONLY — no scanner changes, no trading.

## Direct answer

**The pipeline does NOT replicate at the paper's level, and it does not survive costs.**
Best honest (shifted, purged) AUC is **0.534** (XGBoost, protocol B, 24h-sign label;
0.545 on protocol A) vs the paper's **0.6087** — short by 0.06–0.07. Best honest
LogReg (the paper's holdout-best model) is 0.519–0.530. Net Deflated Sharpe is
**0.000–0.001 at N=50 trials** for both models and both labels. The event backtest
mirrors the paper's gross (+37% LogReg / +54% XGB vs their +35.97%) but nets
**−84.74% / −98.40%** after 0.15% round-trip fees (net Sharpe −4.1 / −5.1) — the
paper's own "likely negligible" turns out, on our data, to be decisively negative.

It beats our scanner ensemble only marginally on AUC (0.534 vs 0.524–0.529 purged)
and loses on everything else: the ensemble's daily strategy nets −30%/−32%, the
MDPI event backtest nets −85%/−98% because it trades 8–16× more often. **Verdict:
not an improvement, not tradable. The "more features" door closes with this test.**

The most valuable output is the leakage check: unshifted higher-timeframe candles
inflate AUC by **+0.13 (Random Forest) to +0.24 (LogReg)** — the paper's ~+0.20
claim confirmed on our data. Anyone replicating MDPI without the shift reports
0.65–0.75 and believes it.

## Method (fixed definitions, written before running)

- **Data:** Binance spot klines, BTC/ETH/BNB/PEPE/SOL/LINK, 2024-09-01 → 2026-11-25.
  15m/1h/4h from `~/workspace/gate-scanner/research/data/{coin}_klines{15,1h,4h}/`
  (monthly zips); daily and 3-day bars resampled from 1h (label='right',
  closed='right', index = bar close time). Timestamp convention: epoch seconds
  (µs ÷ 1e6, ms ÷ 1e3) — the harness convention. Funding-neutral, spot not perps.
- **Features — 37, price-agnostic (ratios/positions, no raw prices).** Per timeframe
  (15m, 4h, daily, 3-day), 9 features: RSI(14)/100 (simple-average method, as in
  `gate_scan.py`), Stochastic RSI %K (14, smoothed 3), Bollinger %B (20, 2σ),
  Bollinger bandwidth, ADX(14)/100 (Wilder, ewm α=1/14), (DI+ − DI−)/100,
  close/EMA(20) − 1, close/EMA(50) − 1, ATR(14)/close. Plus 1: 15m volume ratio
  (volume / SMA20 volume) → 37 total. This matches the paper's five indicator
  families (RSI, StochRSI, Bollinger, ADX, EMA) + ATR as the vol feature + one
  volume feature. Warmup: first fully-valid row is 2024-11-30 (90 days — driven
  by ADX on 3-day bars); 17,401 rows/coin, 2024-11-30 → 2026-11-25.
- **As-of join (honest):** each timeframe's indicator frame is indexed by bar
  CLOSE time; `merge_asof(backward)` onto the hourly grid takes the last
  COMPLETED bar at or before t. This is the paper's "shifted by one period" rule.
- **Leak variants (check only):** `leakstart` — TF frame indexed by bar OPEN time,
  so at t it picks the bar that STARTED before t, whose indicators were computed
  from the COMPLETE bar (up to 4h/24h/3d into the future). `leaknext` — TF frame
  shifted −1 bar (next bar's values). The two coincide by construction (both
  reduce to "the in-progress bar's completed values") — verified: identical AUCs.
  15m cannot leak in either variant (bar starting at t−15m ends at t).
- **Labels (row-based windows, same as the harness):**
  - `y_sltp` (primary, the paper's label): majority vote over 54 SL/TP combos,
    SL ∈ {0.5,1,1.5,2,3,5}% × TP ∈ {0.5,1,1.5,2,3,5,7,10,15}%. Per combo, over
    the next 24 hourly bars: TP hit if any bar's high ≥ close×(1+TP); SL hit if
    any bar's low ≤ close×(1−SL). First touch wins; both in one bar → the level
    closer to that bar's open decides; neither in 24 bars → the combo votes by
    the 24-row return sign. Label = 1 if TP-first votes > 27. (The paper does not
    publish its exact grid — this is a reconstruction; stated, not hidden.)
    Positive rates: BTC 0.453, ETH 0.423, BNB 0.459, PEPE 0.345, SOL 0.385,
    LINK 0.382 (paper: 0.485). Pooled baseline (majority class) 0.584–0.594.
  - `y24` (secondary, harness comparability): 1 if close[i+24] > close[i];
    ret24 kept for the strategy/DSR. Positive rates 0.46–0.52.
- **Models (same five as the paper):** LogReg (StandardScaler + C=1.0, max_iter=1000),
  DecisionTree (random_state=0), RandomForest (200 trees, random_state=0),
  XGBoost (200 trees, depth 6, lr 0.1, subsample 0.9), LightGBM (200 trees, lr 0.1,
  subsample 0.9). All with fixed seeds.
- **Protocols:** (1) paper protocol — `TimeSeriesSplit(n_splits=5)` expanding window,
  all 5 models, `y_sltp`, per coin + pooled. (2) Holdout — train t < 2026-06-15,
  test t ≥ 2026-06-15 (last ~20%, 23,478 pooled rows, ~163 days/coin), all 5 models,
  both labels. (3) Leak check — RF + LogReg, TSS 5-fold, `y_sltp`, honest vs
  leakstart vs leaknext. (4) Flores harness — LogReg (best on the paper's label)
  and XGB (best on the y24 holdout), protocols A (b = 0.60/0.75/0.90) and B
  (b = 0.50–0.90), variants naive + purge24 (train rows t ≤ T_s − 48h), both labels;
  DSR from protocol B purge24 OOS (daily 00:00 UTC grid, ±1 positions, equal-weight
  6-coin portfolio, ≥4 coins/day, 0.15% per daily round-trip; `deflated_sharpe` from
  `validation-harness/harness.py`, incl. the N=1 SR0=0 fix). (5) Event backtest on
  the holdout OOS predictions (paper mirror): p ≥ 0.7 → long, p ≤ 0.3 → short,
  SL 1% / TP 2% on hourly high/low (both in one bar → closer-to-open rule),
  24h max hold, no overlapping positions per coin; gross and net (0.15%/trade).
- **Metrics:** identical code to the Flores harness (AUC + 500-bootstrap CI,
  accuracy + Wilson 95% CI, majority baseline). Effective independent n is the day
  count, not the row count — row-level CIs are optimistic; stated, not hidden.
- **Pass bar (from the literature review):** pooled OOS AUC > 0.58 AND net return > 0;
  harness bar: DSR > 0 and purged AUC > 0.53 net of costs.

## Results — paper protocol (TSS 5-fold, y_sltp, pooled n=87,000)

| model | AUC [95% CI] | acc | baseline |
|---|---|---|---|
| LogReg | **0.517** [0.513, 0.520] | 0.547 | 0.584 |
| RandomForest | 0.515 [0.511, 0.519] | 0.544 | 0.584 |
| XGBoost | 0.507 [0.503, 0.511] | 0.539 | 0.584 |
| DecisionTree | 0.505 [0.502, 0.508] | 0.517 | 0.584 |
| LightGBM | 0.501 [0.497, 0.505] | 0.539 | 0.584 |

Paper: RF 0.6086, all models 0.57–0.61. Ours: best 0.517, worst 0.501 — a gap of
−0.09 AUC. Accuracy is BELOW the majority baseline (0.584) for every model: the
models are worse than always predicting the majority class (down) on this label.

Per-coin TSS AUC (y_sltp): every cell 0.48–0.52. Best: ETH/RF 0.519, ETH/LogReg
0.517. Worst: BNB/LogReg 0.480 (below chance), SOL/Tree 0.486. No coin, no model
stands out — the pooled number is not hiding a good coin.

## Results — holdout (train < 2026-06-15, test ≥ 2026-06-15, pooled n=23,478)

| model | y_sltp AUC | y_sltp acc / base | y24 AUC | y24 acc / base |
|---|---|---|---|---|
| LogReg | **0.531** [0.523, 0.538] | 0.558 / 0.576 | 0.518 | 0.509 / 0.508 |
| XGBoost | 0.529 [0.521, 0.537] | 0.556 / 0.576 | **0.534** [0.527, 0.542] | 0.520 / 0.508 |
| RandomForest | 0.528 [0.520, 0.535] | 0.549 / 0.576 | 0.521 | 0.510 / 0.508 |
| LightGBM | 0.523 [0.516, 0.531] | 0.547 / 0.576 | 0.522 | 0.515 / 0.508 |
| DecisionTree | 0.507 [0.501, 0.513] | 0.524 / 0.576 | 0.508 | 0.508 / 0.508 |

Paper: LogReg 0.6087 on the 2025 holdout (n=1,136). Ours: best 0.534. Per-coin
holdout cells are noisy (n≈3,900 rows / ~163 days per coin): ETH/LogReg 0.579 and
BNB/XGB 0.591 on y_sltp look good in isolation, but the same coins score 0.477
(BNB/LogReg) and 0.494 (PEPE/XGB) under other models — model disagreement on the
same coin is the signature of noise, not signal.

## Results — the leakage check (TSS, y_sltp, pooled)

| model | honest AUC | leakstart AUC | leaknext AUC | inflation |
|---|---|---|---|---|
| RandomForest | 0.515 [0.511, 0.519] | 0.647 [0.644, 0.651] | 0.647 | **+0.132** |
| LogReg | 0.517 [0.513, 0.520] | 0.754 [0.751, 0.758] | 0.754 | **+0.237** |

Per-coin leak inflation: RF +0.11 to +0.17 (BTC 0.499→0.629, PEPE 0.501→0.673);
LogReg +0.23 to +0.28 (BNB 0.480→0.723, BTC 0.502→0.782). The paper's "~+0.20
AUC" claim is confirmed on our data, model-dependent (+0.13 to +0.24).
`leakstart` ≡ `leaknext` exactly (same bar by construction — see Method).
LogReg's leaky 0.754 sits in the same territory as the multitimeframe batch's
shuffled-CV 0.75–0.78: the same leak, wearing a different hat. **Anyone who
replicates MDPI without the shift reports 0.65–0.75 and believes it.**

## Results — Flores harness (LogReg + XGB, purged walk-forward, pooled)

| model / label | A naive | A purge24 | B naive | B purge24 |
|---|---|---|---|---|
| LogReg / y_sltp | 0.529 | 0.530 | 0.529 | 0.529 |
| LogReg / y24 | 0.522 | 0.521 | 0.519 | 0.519 |
| XGB / y_sltp | 0.541 | 0.536 | 0.530 | 0.527 |
| XGB / y24 | 0.549 | **0.545** | 0.539 | **0.534** |

Purging costs 0.000–0.005 AUC — same as the ensemble harness (0.001–0.002): the
walk-forward was already nearly clean; the leak lives in the join, not the folds.
Best honest purged AUC in the whole replication: **0.534** (XGB, B, y24) / 0.545 (A).
Per-coin B/purge24 (XGB/y24): BTC 0.543, ETH 0.547, BNB 0.549, PEPE 0.516, SOL 0.516,
LINK 0.536. Accuracy never beats baseline on y_sltp (base 0.586–0.594); on y24 it
beats baseline by 1–2pp at best (0.527 vs 0.517).

## Results — strategy returns and Deflated Sharpe (protocol B purge24, T=362 days)

| series | gross SR ann. | gross total | net SR ann. | net total | net DSR N=50 | net DSR N=200 |
|---|---|---|---|---|---|---|
| LogReg / y_sltp | −0.901 | −35.79% | −2.258 | −62.74% | 0.0000 | 0.0000 |
| LogReg / y24 | +0.098 | −3.44% | −1.350 | −43.93% | 0.0001 | 0.0000 |
| XGB / y_sltp | +0.002 | −7.82% | −1.348 | −46.48% | 0.0001 | 0.0000 |
| XGB / y24 | +0.696 | +20.69% | −0.773 | −29.90% | 0.0011 | 0.0002 |

Even GROSS, the best DSR is only 0.056 at N=50 (XGB/y24) — a +0.70 annualised
Sharpe over 362 days does not survive the number of strategies this research
program has tried. Net of 0.15% fees, every series is deeply negative and every
DSR is ≈ 0.000–0.001. The harness bar (DSR > 0, purged AUC > 0.53 net of costs)
fails: XGB/y24 marginally clears 0.53 on AUC (0.534) but fails DSR and net return;
LogReg fails on all three.

## Results — event backtest (holdout, p ≥ 0.7 / ≤ 0.3, SL 1% / TP 2%)

| model | n trades | win rate | gross total | net total | Sharpe gross | Sharpe net |
|---|---|---|---|---|---|---|
| LogReg | 1,463 | 35.3% | +37.14% | **−84.74%** | +1.117 | −4.138 |
| XGBoost | 3,043 | 35.7% | +54.06% | **−98.40%** | +1.009 | −5.132 |

Paper: gross +35.97%, 185 trades, Sharpe 0.14. Our gross totals are in the same
ballpark — but the per-trade edge is 8× smaller (LogReg +0.025%/trade gross vs
their +0.19%/trade), so the same 0.15% fee that leaves them "likely negligible"
leaves us at −85%/−98%. Win rate 35% is expected at chance for a 2:1 payoff
(breakeven ≈ 33%); the models add ~2pp of win rate, worth ~+0.02%/trade gross —
an order of magnitude below the fee. Every coin nets negative for both models
(best: SOL/LogReg +0.77% on 147 trades; worst: PEPE/XGB −85.12% on 1,009 trades).
PEPE fires 5–10× more trades than the majors (802/1,009 vs 83–424) because its
predicted probabilities are more dispersed — and it loses the most. Sharpe is on
the daily-aggregated trade-return series (×√365); gross Sharpe ≈ +1.0 is a
mirage of the gross series — net Sharpe is −4 to −5.

## Feature importances (fit on train < 2026-06-15, y_sltp, mean across coins)

- RandomForest: 4h leads (0.317) > 15m (0.290) > 1d (0.219) > 3d (0.149); top
  single features 4h_adx (0.041), 15m_ema50 (0.040), 4h_bandwidth (0.039). Weakly
  consistent with the paper's "4h Bollinger + 4h RSI dominate" — but from a
  chance-level model, importance is not evidence of signal.
- LogReg |coefficients|: 3d dominates (2.619) > 1d (1.939) > 4h (1.645) > 15m
  (0.870); top: 3d_ema20 (0.640), 1d_ema20 (0.482), 3d_ema50 (0.461).
- The two models "use" different timeframes to reach the same ~0.52 AUC — the
  signature of no stable signal, not of complementary views.

## Comparison with the paper — why the gap?

| | paper | ours |
|---|---|---|
| Best CV AUC | RF 0.6086 (5-fold TSS) | LogReg 0.517 (TSS) |
| Best holdout AUC | LogReg 0.6087 (2025, n=1,136) | XGB 0.534 / LogReg 0.531 (n=23,478) |
| Backtest gross | +35.97% (185 trades) | +37% / +54% (1,463 / 3,043 trades) |
| Backtest net | "likely negligible" | −84.74% / −98.40% |
| Leak (unshifted) | ~+0.20 AUC | +0.13 (RF) to +0.24 (LogReg) |

Candidate explanations for the −0.06 to −0.09 AUC gap (stated as hypotheses,
not proven): (1) **window** — paper Jan 2020–Nov 2025 includes the 2020–21 bull
market and the 2024 trend; ours Sep 2024–Nov 2026 is choppier, and 2025's holdout
was a strongly trending year; (2) **sample density** — the paper has 6,951 samples
over ~6 years (≈3/day), ours 17,401 rows/coin over ~2 years (hourly grid) — their
task is sparser and may select easier moments; (3) **label grid** — the paper does
not publish its 54 SL/TP combinations; ours is a reconstruction; (4) **single coin,
single year** — their 0.6087 rests on n=1,136 BTC rows from one year; a 0.61 AUC
on that n has a wide CI and no cross-coin check. What is NOT the explanation:
BTC-only (our BTC cells are also ≈0.50) or the leak (our honest numbers already
exclude it — and the leak check confirms their warning, it does not explain the
gap). The honest reading: the paper's 0.60 is a BTC-in-2025 number that does not
generalise to six coins over Sep 2024–Nov 2026 at hourly resolution.

## Verdict

- **Best honest (shifted, purged) AUC 0.534 vs the paper's 0.6087; net DSR
  0.000–0.001; backtest net −85%/−98%. The pipeline FAILS the review's pass bar
  (pooled OOS AUC > 0.58 AND net return > 0) and the harness bar (DSR > 0).**
- It beats our scanner ensemble only on AUC (+0.01: 0.534 vs 0.524–0.529 purged)
  and loses on everything tradable — the ensemble's daily strategy nets −30%/−32%,
  the MDPI event backtest nets −85%/−98% because it trades far more often for a
  ~2pp win-rate lift. No meaningful improvement; nothing from this pipeline goes
  into the scanner.
- The leak finding stands on its own: **+0.13 to +0.24 AUC from unshifted
  higher-timeframe candles, confirmed on our data** — the single most useful
  number in this replication. It is now a standing rule: any multi-timeframe
  feature set must prove its as-of join with a shifted-vs-unshifted comparison
  before its AUC is believed.
- **Consequence (per the review's order): next is #3 HAR-RV magnitude** — the
  target is volatility, not direction, so its pass bar is RMSE vs baselines, not
  AUC/DSR. Direction work on price-only features is now 0-for-2 against the
  literature (ensemble, MDPI).

## Limitations

- The paper's exact 54-combination SL/TP grid is unpublished; ours is a
  reconstruction (6 SL × 9 TP). A different grid shifts the label balance
  (ours: 34–46% positive vs paper 48.5%) and could shift AUC by a few points —
  not by the 0.09 needed to reach 0.61.
- The paper's exact indicator parameters (RSI lookback, Bollinger window,
  ADX smoothing) are not fully specified in the abstract/survey notes; ours use
  standard 14/20/14 with the scanner's simple-average RSI. Parameter tweaks move
  AUC by noise, not by 0.09 — the TSS spread across five models is only 0.016.
- Spot klines, not perps; funding-neutral. Six liquid coins only, ~725 days,
  one regime mix (Nov 2024–Nov 2026). Alts outside the top 6 untested.
- Row-level bootstrap CIs ignore cross-row correlation (overlapping 24h label
  windows); day-level CIs would be wider. Per-coin holdout cells (n≈3,900 rows /
  ~163 days) have ±0.03–0.04 CIs — the 0.58–0.59 cells are noise.
- The backtest uses the scanner's 0.15% round-trip fee; the paper's fee
  assumption is unstated ("realistic round-trip fees"). At 0.05%/trade the net
  would still be ≈ −40%/−60% (1,463–3,043 trades × 0.05% ≈ 73–152% of fee drag
  vs +37%/+54% gross) — the conclusion does not hinge on the fee level.
- PEPE's 43 missing hourly rows (Aug 2026) mean a few 24-row windows span >24h
  of wall-clock time; effect <0.3% of rows (same caveat as the harness).

## Incidents (fixed during this run)

1. **15m directory-suffix bug (caught by the NaN audit before any training):**
   `load_klines` built the path as `btc_klines15m` (tf="15m") but the directory
   is `btc_klines15` (the "m" is dropped for 15m only; 1h/4h keep theirs). The
   loader silently returned 0 rows, so the first frame build had all-NaN 15m
   features — caught because the warmup audit showed `warmup_first=2024-09-01`
   (impossible: 3-day Bollinger needs 60 days). Fixed with an explicit suffix
   map; the assert `valid.any()` now guards the warmup. No numbers from the
   bad frames were used; frames were rebuilt.
2. **Warmup `argmax` bug (same catch):** `np.argmax(valid)` on an all-False array
   silently returns 0. Fixed with an assert + comment. Same run, same fix.
3. **First full train run SIGTERM-killed at ~346 s** (exit signal 15, no OOM:
   oomKills=0) mid-XGB phase 1, after LogReg/Tree/RF had completed. Cause
   unknown — likely a runtime cap on backgrounded exec. Worked around by
   splitting into per-model/per-phase runs with resumable npz caching; the two
   XGB coins completed before the kill were reused from cache.
4. **`train_results.json` overwrite bug:** each `--only` rerun replaced the whole
   phase dict instead of merging, so the JSON lost models. Fixed by rebuilding
   the JSON from the saved npz files (the npz files are the ground truth; the
   rebuild script re-runs `H.summarize` on them).

## Files

- `~/workspace/gate-scanner/research/mdpi-pipeline/features.py` — 37-feature
  builder + both labels + honest/leaky joins
- `~/workspace/gate-scanner/research/mdpi-pipeline/train.py` — phases 1–3
  (TSS, holdout, leak check; resumable via `--phase` / `--only`)
- `~/workspace/gate-scanner/research/mdpi-pipeline/harness_mdpi.py` — Flores
  harness on LogReg + XGB + DSR + event backtest
- `~/workspace/gate-scanner/research/mdpi-pipeline/frames/` — per-coin frames
  (`{COIN}.pkl`, 17,401 rows × 37 features) + `manifest.json`
- `~/workspace/gate-scanner/research/mdpi-pipeline/train_results.json` — all
  phase 1–3 AUC/accuracy tables (rebuilt from npz)
- `~/workspace/gate-scanner/research/mdpi-pipeline/harness_results.json` —
  harness + DSR + backtest tables and trade lists
- `~/workspace/gate-scanner/research/mdpi-pipeline/*.npz` — all OOS predictions
  (TSS, holdout, leak, harness A/B)
- `~/workspace/gate-scanner/research/mdpi-pipeline/logs/` — run logs
  (`features.log`, `train*.log`, `harness_*.log`, `importances.log`)
