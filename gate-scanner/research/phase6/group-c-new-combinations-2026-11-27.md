# Phase 6 — Group C: six new ML-combination strategies (N1–N6)

**Status:** backtest complete, 2026-11-27. Paper trade only, no real money, no scanner changes.
**Worker:** group-C backtest. **Spec:** `strategy-spec-2026-11-27.md` (§2).
**Framework (Phase 2 baseline):** 1x, $1 per strategy in separate accounts, 10% of
equity per position (except N1's HAR-scaled sizing), parallel-trade ladder
(1 concurrent below $2, +1 per doubling, cap 6), 0.15% round-trip fees,
3 decision slots/day (04:15 / 13:15 / 21:00 WIB), 24-coin universe,
1 Jul 2025 → 25 Nov 2026, chronological, no lookahead, no shuffled anything.
**S1 control (Phase 2): $0.9839** — the number every N strategy is judged against.

## Verdict in one paragraph

**None of the six beats the S1 control by more than noise.** The best final,
N3 at $1.0137, sits +0.97 standard errors above the control — noise. N2
($0.9962) and N6 ($0.9984) are flat to within a standard error; N4 ($0.9984)
is two trades and proves nothing; N1 ($0.8075) and N5 ($0.7689) lose, N5
significantly so (z = −2.22 vs the control). The no-ML control N6
(pattern + magnitude only) roughly breaks even while the ML-carrying N1/N5
lose — the lesson, if any, is that the ML components add nothing over
pattern + magnitude. The deeper finding is in the model diagnostics (§1):
under Phase 6's own protocol (pooled 24 coins, monthly expanding refits,
purge 48h), **every component measures at or below chance** — MTF-HGB AUC
0.507, MDPI-XGB 0.512 (0.499 on its validated 6 coins), ensemble 0.523,
all with accuracy *below* the majority baseline. The source reports'
0.53–0.55 AUCs (6 coins, single 70/30 split) do not reproduce under
monthly pooled refits. All six strategies are exploratory by construction,
and the backtest says: no edge found.

## Results table (final net capital)

| # | Strategy | 24-coin final | 6-coin final | Trades (24) | Win rate (24) | Max DD (24) | Ladder-skipped |
|---|---|---|---|---|---|---|---|
| N1 | Multi-TF HGB + HAR sizing | **$0.8075** | $0.9091 | 480 | 44.2% | 23.44% | 3,133 |
| N2 | MDPI-XGB + S4 fade | **$0.9962** | $0.9962 | 75 | 53.3% | 1.84% | 5 |
| N3 ⚠️ | Downside-HAR shorts (BTC/BNB) | **$1.0137** | $1.0137 (= same) | 90 | 52.2% | 3.55% | 84 |
| N4 ⚠️ | Sweep-point HGB + MDPI (S1 filter) | **$0.9984** | $1.0000 (0 trades) | 2 | 0.0% | 0.16% | 0 |
| N5 | Ensemble + MDPI agreement | **$0.7689** | $0.9502 | 145 | 41.4% | 24.37% | 420 |
| N6 | Magnitude fade (no ML) | **$0.9984** | $1.0210 | 31 | 54.8% | 4.13% | 12 |
| — | S1 control (Phase 2) | $0.9839 | — | 33 | 36.4% | 2.03% | 9 |

Gross finals (before the 0.15% fee): N1 $0.8603 / $0.9393; N2 $1.0074 / $0.9972;
N3 $1.0275; N4 $0.9987; N5 $0.7859 / $0.9544; N6 $1.0031 / $1.0228
(24-coin / 6-coin). N2's two $0.9962s are a rounding coincidence:
exact 24-coin $0.996156 vs 6-coin $0.996165 (7 trades).
N3's "6-coin" column is the strategy itself (BTC/BNB only by design).

### Beats S1 ($0.9839) by more than noise?

Noise test: z = (log F − log 0.9839) / SE, SE ≈ 0.1 · sd(per-trade net pnl%)
· √n / 100 (small-pnl approximation on the strategy's own trades).
|z| < 2 is noise at ~95%.

| # | log F − log S1 | SE | z | Reading |
|---|---|---|---|---|
| N1 | −0.198 | 0.122 | **−1.62** | Below control, marginal |
| N2 | +0.012 | 0.015 | +0.85 | Noise |
| N3 | +0.030 | 0.031 | +0.97 | Noise — the "best" is ~1 SE |
| N4 | +0.015 | — | n/a | n = 2; no inference possible (the SE formula collapses) |
| N5 | −0.247 | 0.111 | **−2.22** | Significantly *worse* than control |
| N6 | +0.015 | 0.028 | +0.52 | Noise |

Per-trade mean net pnl (t vs 0): N1 −0.454% (t = −1.79), N2 −0.050% (−0.26),
N3 +0.156% (+0.46), N4 −0.813% (n = 2), N5 −1.768% (**t = −2.31**),
N6 −0.039% (−0.04). Only N5's per-trade mean is significantly negative.

## 1. Model diagnostics — the components under Phase 6's protocol

Pooled monthly expanding refits, purge 48h, scored on hourly rows in the test
window (Jul 2025–Nov 2026). AUC is dir24 (close[t+24h] > close[t]).

| Model | 24-coin AUC | 24-coin acc / base | 6-coin AUC | 6-coin acc / base | Source-report claim |
|---|---|---|---|---|---|
| MTF HGB (27 feats) | 0.5071 | 0.5150 / 0.5312 | 0.5110 | 0.5081 / 0.5088 | 0.548 pooled (6 coins, 70/30 split) |
| MDPI XGB (37 feats) | 0.5120 | 0.5112 / 0.5314 | **0.4989** | 0.4991 / 0.5088 | 0.534 (XGB y24, purged) |
| Scanner ensemble (10 feats) | 0.5234 | 0.5254 / 0.5314 | 0.5256 | 0.5195 / 0.5088 | 0.524–0.529 purged (Flores) |
| Downside LogReg (BTC/BNB) | — | — | per-coin cutoffs §N3 | — | 0.656/0.696 in-sample, 0.539/0.511 fresh |

Every 24-coin accuracy is **below the majority baseline** (predicting "up"
every time would have scored higher). MDPI is below chance (0.4989) on the
six coins it was validated on. The 0.53–0.55 numbers do not survive the move
from a single 70/30 split on 6 coins to monthly pooled refits on 24 coins.
This is the honest context for all six backtests: they combine components
that, re-measured here, have no direction edge.

## 2. Per-strategy detail

### N1 — Multi-TF HGB + HAR sizing ("MTF-HGB-HAR")

- **Signal:** pooled HGB (27 MTF feats, hourly rows), LONG p ≥ 0.60 / SHORT
  p ≤ 0.40 at the 3 slots. Model signals **4,507** (LONG 1,902 / SHORT 2,605 —
  a 58% short skew against a 53% up base rate).
- **HAR gate:** skipped **892** (19.8%) on bottom-quartile σ̂ days;
  2 more skipped for <30 trailing σ̂ values (the Jul 1 04:15 WIB slot —
  see §4.5). Traded signals 3,613; ladder admitted 480.
- **HAR sizing:** size factor mean **0.851** (min 0.5, max 2.0) — forecast vol
  ran above its trailing median on average, so positions shrank. Diagnostic:
  the same 3,613 signals at flat 10% give $0.7981 (DD 24.62%) vs HAR-sized
  $0.8075 (DD 23.44%) — sizing helped by +$0.0094 and trimmed the drawdown,
  but it cannot fix a coin-flip direction model.
- **Exits:** S1 ladder (v3+v10+v9 stops). **Final $0.8075** (gross $0.8603),
  win 44.2%, max DD 23.44%. 6-coin: $0.9091, 236 trades, win 44.1%, DD 10.76%.
- **Reading:** the worst ML-carrying result after N5, and the biggest drawdown.
  With AUC 0.507 and a short skew, 480 trades at ~10% size bled steadily.
- **Sensitivity (spec §N1):** h1+h4-only (18-feature) variant — see §5.

### N2 — MDPI-XGB + S4 fade

- **Signal:** S4 breakouts exactly as Phase 2 — **206 breakouts** in-window
  (identical count to Phase 2's S4, a cross-check on the detector reuse).
  MDPI agreement (p ≥ 0.55 long / ≤ 0.45 short) passed **80 (38.8%)**,
  skipped 126; 0 missing probs.
- **Exits:** S4 exactly (breakout extreme + 0.5×ATR stop, TP1 = 1.0R full exit,
  else stop, else 24-bar close). **Final $0.9962** (gross $1.0074),
  75 trades, win 53.3%, max DD 1.84%. 6-coin: $0.9962, 7 trades, win 42.9%.
- **Reading:** the filter cut S4's trade count by 60% (189 → 75) and the
  final is within noise of unfiltered S4 ($0.9919, z = +0.85 vs S1). A
  near-chance filter on a near-chance pattern entry changes the trade count,
  not the outcome. Note the 6-coin subset has only 7 trades — the S4
  breakouts are spread across all 24 coins, and the six majors contribute few.

### N3 — Downside-HAR shorts, BTC/BNB only ⚠️ WEAK / EXPLORATORY

- **Signal:** per-coin big_down LogReg, top-decile cutoff from each month's
  training window (BTC cutoffs 0.088–0.112, BNB 0.117–0.149 — BNB's
  downside base rate is higher). Top-decile hits **216**; HAR top-half gate
  skipped 42; traded signals 174; ladder admitted 90.
- **Exits:** 24h close + v10 stop cap (v3×vol_factor, **no** v9 OB per spec):
  22 SL exits, 68 closes. **Final $1.0137** (gross $1.0275), 90 trades,
  win 52.2%, max DD 3.55%.
- **Reading:** the highest final of the six — and still noise (z = +0.97).
  The gain is entirely BTC: BTC 39 trades, mean +0.712%/trade (24 wins);
  BNB 51 trades, mean −0.269%/trade (23 wins). A "win" carried by one coin
  on 39 trades, with the other coin losing, is not a downside edge; it is
  consistent with the fresh-data collapse (0.539/0.511) the spec flagged.
  If N3 "wins", it wins on n≈2 coins, as warned.

### N4 — Sweep-point HGB + MDPI filter on S1 signals ⚠️ WEAK / EXPLORATORY

- **Base:** the 42 S1 Tier-1 signals from Phase 2, reused verbatim.
  HGB filter (trained on all 200 sweep points) passed **12/42**; MDPI
  agreement passed **10/42**; **both passed 2/42** — TAO 2026-07-11 SHORT
  (p_win 0.531, p_mdpi 0.439) and INJ 2025-09-19 SHORT (p_win 0.506,
  p_mdpi 0.438). Both trades lost. **Final $0.9984** (gross $0.9987),
  2 trades, win 0%, max DD 0.16%. 6-coin subset: **0 trades, $1.0000**
  (both passed signals are TAO/INJ).
- **Reading:** far thinner than the spec's "~10–20 expected trades" — the two
  filters are nearly independent (12 × 10 / 42 ≈ 2.9 expected under
  independence; got 2), so their intersection is a ~5% pass rate. A "win"
  or "loss" on 2 trades proves nothing, as the spec warned. The filter
  also disagrees with S1's own side on 4/42 signals at the scan_contract
  level (see §4.3).
- **Flags (spec-mandated, §4.3):** the 200 sweep points span Oct 2024–Nov
  2026, so the filter is trained on outcomes from the *same period* it
  filters (in-sample in time); and the sweep points cover BTC/ETH/BNB
  only while the filter is applied to 24 coins.

### N5 — Ensemble + MDPI agreement

- **Signal:** both p ≥ 0.60 / ≤ 0.40 at the slots. Counts over 36,864
  slot-coins: ensemble-only **172**, MDPI-only **19,243**, both **636**,
  neither 16,812 — **agreement rate 3.2%** (636 of 20,051 slot-coins where
  at least one model signals). Traded signals 565
  (LONG 355 / SHORT 210); ladder admitted 145.
- **Exits:** S1 ladder. **Final $0.7689** (gross $0.7859), 145 trades,
  win 41.4%, max DD 24.37%. 6-coin: $0.9502, 29 trades, win 27.6%.
- **Reading:** the worst final and joint-worst drawdown. The agreement
  rate is low not mainly because the models disagree, but because the
  threshold means different things for each model: MDPI-XGB probabilities
  are extreme (53.8% of rows outside [0.40, 0.60]; 23.9% ≥ 0.60,
  29.9% ≤ 0.40) while the ensemble's are shrunk near 0.5 (only 2.1%
  outside [0.40, 0.60]). So "both ≥ 0.60" is mostly "ensemble ≥ 0.60 AND
  MDPI happens to agree" — and the ensemble alone signals only 808 times.
  Two near-chance models agreeing do not make an edge; here agreement
  selected the ensemble's worst 145 trades (win 41.4% vs the ensemble's
  own 52.5% accuracy — the ladder and the MDPI side-selection both bite).
  Significantly worse than the S1 control (z = −2.22).

### N6 — Magnitude fade (HAR gate + S4 fade + W80 stops, no ML)

- **Signal:** S4 breakouts (206 in-window, same detector run as N2) taken
  only on top-quartile σ̂ days: **43 passed (20.9%)**, 163 skipped.
  Stop = W80 distance (warmup-only `w80.json`), TP1 = 1.0×W80.
- **Exits:** S4 race with the W80 stop. **Final $0.9984** (gross $1.0031),
  31 trades, win 54.8%, max DD 4.13%. 6-coin: **$1.0210**, 12 trades,
  win 66.7%, DD 0.64%.
- **Reading:** the no-ML control roughly breaks even on both universes and
  beats every ML-carrying strategy except N3's noisy +$0.014. The HAR
  top-quartile gate cut S4's 206 breakouts to 43 and its 189 trades to 31
  without changing the outcome (S4 alone: $0.9919). If the ML components
  added anything over pattern + magnitude, it does not show here.

## 3. What the six say together

1. **No ML combination beats the control.** N1/N5 lose; N2/N6 are flat;
   N3's lead is ~1 SE on 90 trades driven by one coin; N4 is n = 2.
2. **The components re-measure at chance under this protocol** (§1). The
   0.53–0.55 AUCs were 6-coin single-split numbers; monthly pooled refits
   on 24 coins give 0.507–0.523 with accuracy below the majority baseline.
3. **Agreement/filtering shrinks n without improving win rate.** N2: 206 →
   75 trades, same outcome as S4. N5: agreement 3.2%, win rate falls to
   41.4%. N4: 42 → 2 trades. N6: 206 → 31 trades, same outcome as S4.
   Every filter in this batch costs trades and buys nothing.
4. **The no-ML control is the best-behaved strategy in the batch**
   (N6: flat, smallest drawdowns, highest win rate). That is the result
   the spec designed N6 to test, and it is the result obtained.

## 4. Method notes, adaptations, and flagged ambiguities

All choices below are the most literal reading of the spec; each deviation
or judgement call is stated, not silently improvised.

### 4.1 Slot grid (framework adaptation)
Slots are 04:15/13:15/21:00 WIB = 21:15/06:15/14:00 UTC. Entry bar = last
1h bar whose **close time ≤ slot time** (21:00 / 06:00 / 13:00 UTC bars;
for the 14:00 UTC slot the 13:00–14:00 bar closes exactly at 14:00 and
counts as closed). Entry price = that bar's close; exits run over the next
24 1h bars. Phase 2 used a daily midnight grid; Phase 6 uses these 3 slots
per the framework. Verified: 1,536 slots, entry-bar close hours exactly
{21, 6, 14} × 1,024 each. Last entry Nov 24 2026 21:00 WIB (Nov 24 14:00 UTC);
all exits complete inside the data (majors end Nov 25 23:00 UTC, alts Nov 26).

### 4.2 Model training grid (literal reading, flagged)
The spec pins "monthly expanding refits, purge 48h" but not the training
row grid. Models are trained on the **hourly grid** (the grid the source
reports measured them on: ~19.6k rows/coin) and scored at slot/breakout
bars. Training rows are pooled across all 24 coins. The July model also
predicts Jun 29–30 rows (OOS under the 48h purge) so the Jul 1 04:15 WIB
slot is covered — see §4.6.

### 4.3 N4 — full_out provenance and side disagreement
Each S1 signal's 54 features come from `gate_scan.scan_contract` run at
the signal's (coin, entry_idx) through a ReplayWorld-style monkeypatched
data layer (funding-neutral, no network, no lookahead) — the exact path
that produced the sweep points' `full_out`. On **4/42** signals
scan_contract's own side differs from S1's side (RENDER 2026-07-11,
IMX 2025-12-25, OP 2026-03-21, POLYX 2026-03-09). Per spec, direction/side
come from S1; the side-relative features (e.g. `ml_agree`) are computed
against S1's side, but side-dependent internals (reversal signals, OB
distance) are the scanner's own for its side. No scan failed (0/42).
`full_out["p24h"]` is scan_contract's *projected* price
(price×(1+direction×exp/100)), not the price 24h ago — featurize()'s
"mom24" therefore uses the projected price. That is the same definition
the 200 sweep training rows carry, so it is used as-is, not "fixed".

### 4.4 N2/N6 window (literal reading)
Breakouts are event-driven (any 1h bar), gated by breakout-bar **close
time** in [Jul 1 2025 00:00 UTC, Nov 24 2026 14:00 UTC]. Phase 2 used
open-time ≤ Nov 24 00:00 UTC; the count is 206 either way, so the
difference is immaterial here, but the rule differs and is stated.

### 4.5 HAR — 250-day window, min-history rule
Log-HAR uses the spec's 250-day rolling variant (the 500-day window cannot
produce a forecast by Jul 1 2025). First forecast Jun 1 2025 for every
coin. Trailing-90-day σ̂ distribution / trailing-30-day median are computed
from forecasts strictly before the slot's UTC day. **Min-history rule
(adaptation):** if fewer than 30 trailing forecasts exist, the trade is
skipped. This binds only on the Jun 30 UTC day (29 values — the Jul 1
04:15 WIB slot): N1 skipped 2 model signals there; N2/N6 unaffected
(N6's first breakout with a gate is later; N3 had 0 such skips).

### 4.6 The Jun 29–30 prediction hole (found and fixed)
`save_oos` originally dropped OOS rows before Jul 1 00:00 UTC, so the Jul 1
04:15 WIB slot (Jun 30 21:00 UTC bar, 24 coin-slots) had no prediction in
any OOS file. Fixed by refitting **only the July model** per type with the
identical code path and inserting the 1,152 Jun 29–30 rows per file
(`patch_july.py`; MTF July refit 189s, MDPI 20s, ENS 7s). Deterministic for
MTF/MDPI (random_state=0). N1's missing_prob fell 178 → 154; the remaining
154 are §4.7. The 2 recovered Jul 1 04:15 model signals were then skipped
by the §4.5 min-history rule, so N1's final is unchanged ($0.8075).

### 4.7 Inf-feature rows (data quality, not a bug)
154 slot-coins (N1) had no model prediction because their MTF feature rows
contain **inf** (not NaN): zero-volume / flat-price hours make a ratio
denominator zero (e.g. `vol_ratio`, `pctb`). Concentrated in POLYX (70),
THETA (56), AR (17), STRK (9) in Mar–Aug 2026. The `isfinite` training mask
excludes these rows from training and prediction consistently. MDPI/ensemble
features do not produce inf on the same bars (N5 missing_prob = 1). The
inf rows come entirely from the nine **m15_\*** columns: the h1+h4-only
sensitivity run (§5) has 0 missing probs.

### 4.8 Simulator differences from Phase 2
The simulator is Phase 2's logic with two stated differences: (a) per-signal
`size_frac` (N1's HAR sizing; default 0.10); (b) the daily equity curve is
**marked to market** at 23:00 UTC (Phase 2 added open positions at notional).
Max drawdown is computed on that MTM curve. Accounting identity verified
per strategy: Σ per-trade net $ P&L = final − $1 to ≤1.6e-15 (see §6).

### 4.9 N5 — threshold comparability (finding, not a bug)
The p ≥ 0.60 / ≤ 0.40 threshold is applied identically to both models, but
the models' probability scales differ wildly (MDPI 53.8% of rows outside
[0.40, 0.60]; ensemble 2.1%). "Agreement" is therefore dominated by the
ensemble's rare signals, not by joint conviction. Reported as a diagnostic;
the spec's rule was implemented literally.

### 4.10 Minor reproducibility notes
- Ensemble LGBM has no `random_state` set (as in Phase 2's `bakeoff_run.py`
  and the spec, which pins no seed for it) — ENS OOS probs are not
  bit-reproducible across runs. XGB/HGB seeds are fixed (0).
- v9 OB stops use Phase 2's index-aligned 4h buckets (steps of 4 from
  i−999), not UTC-aligned 4h candles — inherited from `bakeoff.py` for
  consistency with S1. N3's stop skips the OB step entirely (v3×v10 only).
- W80 stops use `w80.json` values verbatim (warmup-only), per spec.

## 5. Sensitivity: N1 with h1+h4-only features (18 feats)

Same protocol as the 27-feature N1 (pooled HGB, monthly expanding refits,
purge 48h, same slots, same HAR gate and sizing), dropping the nine m15_*
features. **It does not change the verdict.**

| Variant | 24-coin AUC | 6-coin AUC | Model signals | Final 24-coin | Final 6-coin | Trades | Win | Max DD |
|---|---|---|---|---|---|---|---|---|
| N1 27-feat (strategy) | 0.5071 | 0.5110 | 4,507 | **$0.8075** | $0.9091 | 480 | 44.2% | 23.44% |
| N1 h1+h4 only (18 feats) | 0.5077 | 0.5120 | 4,658 | **$0.8312** | $0.8976 | 485 | 46.2% | 20.51% |

The h1+h4 variant is +$0.024 on the 24-coin book and −$0.011 on the
6-coin book — both within noise, and both still clear losses. The source
report's pooled 0.548 for h1+h4|HGB does not reproduce under monthly
pooled refits (0.5077), just as the 27-feature number does not. A side
finding: the h1+h4 variant has **0 missing probs** vs the 27-feature
run's 154 — the inf-feature rows (§4.7) come entirely from the m15_*
columns, so dropping them removes the data-quality gap at no cost to AUC.

## 6. Verification

- **Accounting identity:** per strategy, Σ size × pnl_net/100 over closed
  trades = final_net − $1: N1 −1.3e-15, N2 +1.6e-16, N3 −3.6e-16,
  N4 −2.6e-18, N5 +6.7e-16, N6 +1.1e-16; sensitivity N1-h1h4 −1.1e-15.
  All exact to machine precision.
- **Trade counts:** trade CSV row counts equal reported n for all 14 files
  (6 strategies + sensitivity, × 24-coin + 6-coin).
- **Equity curves:** last daily value equals reported final_net for all 14 files.
- **S4 cross-check:** N2/N6 breakout count 206 = Phase 2's S4 breakout count;
  N6 win rate 54.8% vs S4's 54.5%.
- **MDPI as-of join:** spot-checked on BTC @ 2026-01-15 12:00 UTC —
  frame 4h_rsi 0.766837 vs recomputed 0.766838 (diff 2.4e-08). Honest join
  (reused `mdpi-pipeline/features.py` verbatim, leaky variants not built).
- **Model OOS coverage:** all test-window slot/breakout bars have predictions
  except the 154 inf-feature rows (§4.7) and N5's 1 missing row. The
  sensitivity run's `oos_mtf18.json` lacks the Jul-patch (24 Jun 29–30
  slot-coins, same hole as §4.6); its 2 affected Jul 1 04:15 signals would
  have been skipped by the §4.5 min-history rule anyway (its no_hist = 1),
  so its final is unaffected.
- **Runtime:** precompute 181s; MTF HGB refits 1,472s; MDPI XGB 474s;
  ensemble 289s; downside LogReg 16s; N4 scan_contract scoring 455s for 42
  signals; MTF18 refits 364s. All sequential, float32, per-coin caching
  (RAM note honoured).

## 7. Files

Report: `~/workspace/gate-scanner/research/phase6/group-c-new-combinations-2026-11-27.md` (this file).
Trade lists + equity curves (in `~/workspace/gate-scanner/research/phase6/`):
`trades_n1_mtf_hgb_har.csv`, `trades_n1_mtf_hgb_har_6coin.csv`,
`trades_n2_mdpi_s4fade.csv`, `trades_n2_mdpi_s4fade_6coin.csv`,
`trades_n3_downside_har.csv` (= 6-coin file, identical),
`trades_n4_ml150_mdpi.csv`, `trades_n4_ml150_mdpi_6coin.csv` (0 trades),
`trades_n5_ens_mdpi.csv`, `trades_n5_ens_mdpi_6coin.csv`,
`trades_n6_mag_fade_w80.csv`, `trades_n6_mag_fade_w80_6coin.csv`,
`trades_n1_h1h4_sens.csv`, `trades_n1_h1h4_sens_6coin.csv` (sensitivity),
and matching `equity_*.csv` files.
Working record (scripts, caches, OOS probs, signal JSONs, summaries):
`~/workspace/gate-scanner/research/phase6/group-c/` —
`precompute.py`, `groupc_common.py`, `models.py`, `patch_july.py`,
`signals.py`, `n4.py`, `mtf18.py`, `cache/`, `out/`
(`oos_mtf.json`, `oos_mtf18.json`, `oos_mdpi.json`, `oos_ens.json`, `oos_down.json`,
`signals_*.json`, `summary_n1n2n3n5n6.json`, `summary_n4.json`,
`summary_n1sens.json`).
