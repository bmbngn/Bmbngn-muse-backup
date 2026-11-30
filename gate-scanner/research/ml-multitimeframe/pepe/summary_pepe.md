# PEPE (PEPEUSDT) — multi-timeframe ML summary

## Data verified
- Bars parsed from zips, window 2024-09-01 → 2026-11-25, **no discrepancies**:
  15m **78,336** / 1h **19,584** / 4h **4,896** — all match expected counts, **0 gaps, 0 duplicate opens**.
  First open 2024-09-01 00:00 UTC; last opens 15m 2026-11-25 23:45, 1h 23:00, 4h 20:00.
- 1h-aligned frame: grid = 1h close timestamps, 19,584 rows. After warm-up drop
  (h4 `vol_regime` needs 180 × 4h bars) and dropping the last 24h (no target):
  **effective n = 18,794**, 2024-10-01 04:00 → 2026-11-25 00:00 UTC.
- Class balances: dir24 up 46.4% (baseline acc 53.6%); big_up ≥+3% 22.0%
  (baseline 78.0%); big_down ≤−3% 26.0% (baseline 74.0%).
- Data quirk: `m15_vol_regime` had 173 infinite values (median |ret| = 0 over a
  flat-price stretch) → set to NaN and dropped with the warm-up rows.
- Method: 9 fixed features per TF, asof-backward merge (no lookahead);
  LogReg(C=1.0, scaler) and HGB(depth 3, 200 iters, lr 0.1);
  StratifiedKFold(5, shuffle) × seeds 0,1,2; pooled OOF acc (Wilson 95%) and
  AUC (bootstrap 95%, 500 resamples). Full table in `results_pepe.json`.

## Best set per target (shuffled-KFold pooled OOF, as specified)

| target | best (set, model) | acc [95% CI] | AUC [95% CI] | baseline |
|---|---|---|---|---|
| dir24 | **h4, HGB** | 0.679 [0.676, 0.683] | **0.747 [0.743, 0.751]** | 0.536 |
| big_up | **h4, HGB** | 0.798 [0.795, 0.801] | **0.783 [0.778, 0.787]** | 0.780 |
| big_down | **all, HGB** | 0.765 [0.762, 0.769] | **0.769 [0.764, 0.774]** | 0.740 |

h1-only for comparison (dir24): LogReg AUC 0.528, HGB AUC 0.598.
LogReg never exceeds AUC 0.59 in any cell — the high AUCs are HGB-only,
and only in sets containing h4 features.

## Does any combined set beat h1-only out-of-sample on dir24?
**On the specified shuffled KFold: yes, by a lot** — h4 HGB 0.747, h1+h4 HGB 0.741,
all HGB 0.734 vs h1-only HGB 0.598. **On a true forward split: no.**
A supplementary chronological check (train first 70%, test last 30%, n=5,639)
collapses every cell to AUC 0.48–0.58, accuracy at/below baseline:
h4 dir24 HGB 0.535–0.547, all dir24 HGB 0.538, h1 dir24 HGB 0.518.
Best forward AUC anywhere is 0.577 (m15+h1, big_down, HGB).

**Why the shuffled OOF is inflated:** rows t and t+1 share 23/24h of the
forward 24h window, and h4 features are constant over 4h blocks — so random
folds put near-duplicate rows with near-identical targets across the
train/test boundary, and HGB (a local, nonlinear learner) exploits them.
LogReg, which cannot exploit local neighbourhoods, stays near 0.53–0.59 even
shuffled. The honest read is the forward split: **no feature set, single or
combined, predicts PEPE's 24h direction above chance.** The h4 "edge" is a
CV-design artifact, not signal. (Same lesson as the majors work: a random-fold
win rate on overlapping 24h windows is not evidence.)

## Big-move hit rates (from dir24 OOF predictions — shuffled, so inflated like the AUCs)
Unconditional base rates: P(≥+3%) = 22.0%, P(≤−3%) = 26.0%.
Best (h4, HGB): predicted UP → 37.0% actually ≥+3%; predicted DOWN → 34.7%
actually ≤−3%; pooled 35.6%. h1-only HGB: 28.4% / 28.1% / 28.2%. LogReg
everywhere ≈ 26–27% pooled — barely above the 24% blended base. Do not use
the HGB hit rates as evidence; they inherit the same fold leakage.

## Overfit gap (best cell: h4, HGB, dir24 — in-sample shown ONLY to size the gap)
- In-sample (train 70%): acc 0.739, **AUC 0.827**
- Pooled shuffled OOF: acc 0.679, AUC 0.747
- Chronological test (last 30%): acc 0.538, **AUC 0.535** (re-run: 0.547;
  HGB's auto early-stopping split adds small run-to-run jitter)
- The 0.83 → 0.75 → 0.54 staircase is in-sample fit, then fold leakage,
  then reality.

## Feature importances (best cell, permutation, train 70% / test 30%, AUC, 5 repeats)
Top 3: **h4_vol_regime** (+0.0265 AUC drop), **h4_dist_ma** (+0.0155),
**h4_vol_ratio** (+0.0055). All other 6 features ≤ 0 (permuting them does not
hurt on the forward test). Importances are tiny because the model itself is
at chance forward — vol regime is the least-useless feature, not a signal.

## Verdict
No usable signal. Multi-timeframe features do not beat h1-only on PEPE once
evaluated forward in time; the apparent h4/HGB advantage (AUC ~0.75–0.78)
is leakage from shuffled folds over overlapping 24h targets. Any follow-up
should use purged/embargoed or chronological CV — and expect ~0.53 AUC.
No scanner changes proposed.
