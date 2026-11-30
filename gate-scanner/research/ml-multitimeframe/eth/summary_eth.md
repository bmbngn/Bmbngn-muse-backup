# ETH multi-timeframe ML — summary

Coin: ETH (ETHUSDT). 1h-aligned frame, 27 features (9 per TF: mom6, mom24,
rsi14, pctb, atr_ratio, dist_ma, vol_ratio, vol_regime, ret1), asof-merged
BACKWARD on exact close_time (no lookahead). Targets: 24h forward
dir24 / big_up (≥+3%) / big_down (≤−3%).

> **Headline: the chronological numbers are the PRIMARY result.**
> Shuffled StratifiedKFold inflates this task badly (see "Why shuffled CV
> lies" below), so every shuffled number in this file is labelled
> SECONDARY. On the honest forward test, ETH 24h direction is essentially
> unpredictable from these features (best AUC 0.56) and no combined set
> beats h1-only by anything meaningful.

## Data verification (all zips parsed, 51 files per interval, zero gaps)

| TF | bars | first close (UTC) | last close (UTC) |
|----|------|-------------------|------------------|
| 15m | 78,336 | 2024-09-01 00:14:59 | 2026-11-25 23:59:59 |
| 1h | **19,584** (starts 2024-09-01 — the 19,584 variant, not 19,224) | 2024-09-01 00:59:59 | 2026-11-25 23:59:59 |
| 4h | 4,896 | 2024-09-01 03:59:59 | 2026-11-25 23:59:59 |

Timestamps: Binance values are ms; normalized per spec (÷1e6 if ≥1e14,
else ÷1e3) to seconds. Grid timestamp = 1h close_time floored to the hour.

**Effective n = 18,837** rows (grid 2024-10-01 03:00 → 2026-11-24 23:00 UTC;
warm-up is the h4 180-bar vol_regime median, ~30 days; last 24h dropped
for missing target). Class balances: dir24 50.51% up; big_up 14.34%;
big_down 15.07%.

## PRIMARY — chronological forward check (train first 70%, test last 30%)

Test window 2026-04-03 12:00 → 2026-11-24 23:00 UTC, n_train = 13,185,
n_test = 5,652. Full 42-cell table in `results_eth.json → chronological`
(also `chronological_eth.json`).

Best per target (chronological):

| target | best set | model | acc | AUC | test baseline |
|--------|----------|-------|-----|-----|---------------|
| dir24 | m15 | HGB | 0.539 | **0.557** | 0.502 |
| big_up | all | LogReg | 0.913 | **0.615** | 0.911 |
| big_down | m15_h1 | HGB | 0.892 | **0.571** | 0.893 |

dir24, all 14 cells ranked (chronological AUC): m15|HGB 0.557,
h1_h4|LogReg 0.549, all|LogReg 0.549, m15_h4|LogReg 0.546,
h4|LogReg 0.543, h4|HGB 0.543, m15|LogReg 0.540, m15_h4|HGB 0.537,
m15_h1|HGB 0.536, all|HGB 0.528, h1|HGB 0.528, h1|LogReg 0.524,
h1_h4|HGB 0.524, m15_h1|LogReg 0.521.

h1-only (chronological, dir24): LogReg AUC 0.524, HGB 0.528.
**Does any combined set beat h1-only? No, not meaningfully.** The best
combined dir24 cells (all|LogReg 0.549, h1_h4|LogReg 0.549) sit ~0.02
above h1-only — inside run-to-run noise (see jitter note) and below the
best single set (m15-only HGB 0.557). big_up: all|LogReg 0.615 vs
h1|HGB 0.607 (+0.008). big_down: m15_h1|HGB 0.571 vs h1|HGB 0.542
(+0.029, still a weak 0.57 AUC). Walk-forward check agrees: pooled AUC
h4 0.521, h1 0.518, all 0.531 — chance.

## SECONDARY — shuffled KFold (pooled OOF, 5-fold × seeds 0,1,2)

Best per target (shuffled; full table in `results_eth.json → results`):

| target | best set | model | acc (Wilson 95%) | AUC (boot 95%) | majority baseline |
|--------|----------|-------|------------------|----------------|-------------------|
| dir24 | h1_h4 | HGB | 0.679 [0.675, 0.683] | 0.750 [0.746, 0.754] | 0.505 |
| big_up | h1_h4 | HGB | 0.877 [0.874, 0.880] | 0.841 [0.836, 0.846] | 0.857 |
| big_down | h1_h4 | HGB | 0.859 [0.856, 0.862] | 0.810 [0.805, 0.815] | 0.849 |

h1-only shuffled (dir24): LogReg AUC 0.554, HGB 0.616. Under shuffled CV
the h4-containing HGB cells look far better than h1-only — that gap is
the artifact below, not signal. LogReg on every set/target (shuffled):
AUC 0.53–0.60, never above 0.60.

## Why shuffled CV lies here (verified, not assumed)

1. **Chronological collapse.** h4|dir24|HGB: shuffled AUC 0.747 →
   chronological **0.543**. h1_h4|dir24|HGB: 0.750 → **0.524**.
   big_up h1_h4|HGB: 0.841 → 0.596. Same pattern the PEPE worker found
   (PEPE h4/HGB dir24: shuffled 0.747 → chronological 0.535).
2. **Mechanism.** Rows t and t+1 share 23/24h of the forward window, so
   adjacent targets correlate ~0.95; h4 features are *identical* for 4
   consecutive hourly rows. A tree model keys on near-constant feature
   values that identify a time neighbourhood and interpolates the target
   from neighbouring train rows. Shuffled KFold rewards that; a forward
   test does not. LogReg cannot do this keying, which is why it stays
   ~0.54 on the same features.
3. **Not the contemporaneous 4h bar.** h4 features shifted +1h (only 4h
   bars closed ≥1h before T), shuffled CV: AUC **0.749** — still high.
   The inflation survives removing the just-closed bar, so it is the
   overlap + slow features, not lookahead at the bar boundary. (Features
   themselves are causal: asof-merged backward on exact close_time.)
4. **No single feature carries it.** Univariate h4 AUCs vs dir24: best
   flipped 0.535 (pctb); all others 0.50–0.53.

## Overfit-gap chain (in-sample → shuffled OOF → chronological)

Two chains — the best *chronological* cell, and the best *shuffled* cell
(the one the shuffled table would crown):

| cell | in-sample acc/AUC | shuffled OOF acc/AUC | chronological acc/AUC |
|------|-------------------|----------------------|-----------------------|
| m15\|dir24\|HGB (best chrono) | 0.575 / 0.613 | 0.534 / 0.549 | **0.539 / 0.557** |
| h1_h4\|dir24\|HGB (best shuffled) | 0.723 / 0.811 | 0.679 / 0.750 | **0.522 / 0.524** |

In-sample numbers are labelled ONLY to expose the gap, never as evidence.
The second row is the cautionary tale: a model that looks like AUC 0.81
in-sample and 0.75 out-of-fold is a coin flip (0.52) on the next 8 months.
For the best chronological cell the three numbers agree (~0.55–0.61) —
there was never much to overfit; the signal itself is just weak.

## Feature importances — best *shuffled* cell (h1_h4|dir24|HGB)

Permutation importance, model trained on first 70% chronologically,
scored on last 30%, 5 permutations, scoring = AUC. Top 10 (mean AUC drop):

1. h4_atr_ratio 0.0203 · 2. h1_pctb 0.0121 · 3. h1_atr_ratio 0.0112 ·
4. h4_mom24 0.0102 · 5. h4_vol_ratio 0.0061 · 6. h1_mom24 0.0054 ·
7. h4_vol_regime 0.0043 · 8. h1_dist_ma 0.0033 · 9. h4_pctb 0.0018 ·
10. h1_mom6 0.0003

Caveat: on the chronological holdout this model is barely above chance
(AUC 0.524), so these importances rank weak signals — volatility
(atr_ratio) and Bollinger position (pctb) lead, but no feature dominates
(top drop is only 0.02 AUC).

## Big-move hit rates (dir24 model predictions)

Unconditional base rates (full sample): P(≥+3%) = 0.1434, P(≤−3%) = 0.1507.
Shuffled hit rates use seed-0 OOF predictions (one OOF vector, not the
triple-counted pooled concatenation).

Shuffled (SECONDARY) — h4+HGB looks strong: h1_h4|HGB hit ↑ 0.211 /
hit ↓ 0.229 / pooled 0.220; h1|HGB 0.159 / 0.186 / 0.172; any LogReg
0.139–0.148 / 0.156–0.164 / 0.146–0.154.

Chronological (PRIMARY, test window 2026-04-03→11-24 where base rates are
lower: 0.089 / 0.107) — pooled hit rate vs unconditional-equivalent in
the same window:

| set | model | hit ↑ (vs 0.089) | hit ↓ (vs 0.107) | pooled (vs ~0.098) |
|-----|-------|------------------|------------------|---------------------|
| h1 | HGB | 0.087 | 0.126 | 0.105 |
| h1 | LogReg | 0.099 | 0.107 | 0.103 |
| h1_h4 | HGB | 0.084 | 0.118 | 0.100 |
| h1_h4 | LogReg | 0.104 | 0.112 | 0.109 |
| all | HGB | 0.092 | 0.117 | 0.104 |
| all | LogReg | 0.105 | 0.112 | 0.109 |

No edge: +0.2 to +1.1pp over the unconditional equivalent.

## Bottom line

- On a true forward test, ETH 24h direction from these features is
  essentially unpredictable: best chronological AUC 0.557 (dir24),
  0.615 (big_up), 0.571 (big_down). No combined set beats h1-only
  out-of-sample by anything beyond noise.
- The headline shuffled-CV numbers (AUC 0.75–0.84 for h4+HGB) are a
  shuffled-CV overlap artifact, proven by the chronological collapse,
  the walk-forward ~0.52, and the lagged-h4 check. Any cross-coin
  comparison should use the chronological numbers, or it will rank coins
  by artifact size.
- Same story as the earlier batches (confidence sweep, trigger batch,
  combo-30, ML-150): no learnable edge on majors at these horizons.

## Methods notes

- Chronological split: train first 70% (13,185 rows), test last 30%
  (5,652 rows, 2026-04-03 12:00 → 2026-11-24 23:00 UTC). Single split,
  no CI — it is one forward realisation, not a distribution.
- Shuffled CV: StratifiedKFold(5, shuffle) × seeds 0,1,2; pooled OOF
  concatenates the 3 seeds' OOF vectors, so Wilson/boot CIs use
  n = 3 × 18,837 = 56,511 (per spec); effective independent n is 18,837.
- AUC bootstrap: 500 resamples, vectorized Mann–Whitney computation —
  identical statistic to `sklearn.metrics.roc_auc_score` (validated:
  point AUC agrees to <1e-9 incl. ties; bootstrap CI agrees to 4 decimals
  on n=56,583 synthetic data; ~11× faster under load).
- HGB run-to-run jitter: HistGradientBoostingClassifier with
  early_stopping='auto' (active at n>10k) draws a random validation split
  per fit (no random_state in spec), so identical re-runs differ by
  ~0.005–0.02 AUC (e.g. h1_h4|big_up|HGB chronological AUC 0.57 vs 0.60
  across two runs; h4|dir24|HGB chronological 0.543 vs 0.546). Nothing in
  the conclusions is within that jitter band except the smallest
  combined-vs-h1 gaps, which is why they are called noise, not wins.
- sklearn was missing from every venv on this VM (prior run's env gone);
  scikit-learn 1.9.1 was installed via `pip3 install --user` for system
  python3.12 (user site needed `PYTHONPATH`). The PEPE worker has since
  installed pandas 3.1.1 + sklearn 1.9.1 in
  `~/workspace/gate-scanner/venv`, which the diagnostic/chronological runs
  used directly. Sibling workers were concurrently installing into that
  venv during the first training run; this run used system python then.
- Bug found and fixed mid-run: boolean target construction masked NaN
  ret24 as False, so the last 24h were kept with fabricated labels. Fixed
  by dropping on ret24 itself; features + full 42-cell table were
  re-run (n 18,861 → 18,837, grid end 2026-11-25 → 2026-11-24 23:00 UTC).
- No live scan was running (checked `ps` + `free` before training).
  Single-threaded (OMP/OPENBLAS/MKL_NUM_THREADS=1).

## Files

- `features_eth.csv.gz` — 1h-aligned features + ret24 + 3 targets + timestamp
- `results_eth.json` — PRIMARY chronological 42-cell table + SECONDARY
  shuffled 42-cell table, big-move hit rates (both), best-cell
  importances, overfit-gap chain, robustness diagnostics
- `chronological_eth.json` — chronological table + gap chain (standalone)
- `diagnostics_eth.json` — walk-forward / univariate / lagged-h4 /
  chronological hit-rate checks (also merged into `results_eth.json`)
- `train_eth.py`, `chrono_eth.py`, `diag_eth.py`, `chrono_hitrates.py`,
  `merge_chrono.py` — reproducible code
