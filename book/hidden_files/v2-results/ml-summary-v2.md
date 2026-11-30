# ML summary v2.1 — shape-only vs shape + v1 terms + NEW v2.1 terms

Protocol: purged walk-forward, 3 expanding folds (test = 70–80%, 80–90%, 90–100% of the time span by timestamp); a train row is kept only if its 4-bar label window ends at least one full label window before the test start (t + 8*step <= test start). No shuffled cross-validation. Models: LightGBM, XGBoost, LogisticRegression, and their soft-vote ensemble. Outcome: sign of the close 4 bars after completion vs the completion close; ties excluded. Dataset: 200 coins, 1000 days.

The ML outputs a direction probability, not a trade, so no fee adjustment applies at this stage; a tradable edge would additionally have to clear fees and slippage.

NEUT patterns (A01, A03, C11, C12, C29) are excluded from the ML — no direction to predict. L4 confirmation is excluded from both feature sets (uses candle i+1).

This re-run covers the 66 directional patterns the multi-source audit touched. Feature set (b2) = v1 shape features + v1 term features + NEW v2.1 term features (one flag + underlying continuous value per new implementable in-main v2.1 condition; yearly OR-pairs as two separate features; variant-only yearly tidbits excluded). Shape-only (a) numbers are copied from the first run, not recomputed. Three re-run patterns (A06, A18, B08) gained no new implementable in-main v2.1 condition, so (b2) == (b) for them and their first-run numbers are carried over. The 29 directional patterns the audit passed keep their first-run results; the combined 95-pattern headline below uses v2.1-based numbers where re-run and first-run numbers where unchanged.

## Headline (pooled, all 6 timeframes, ensemble) — the 66 re-run patterns

- Patterns with a usable pooled result: 59 of 66.
- No usable pooled result (too few occurrences for the walk-forward folds): 7 — A06, A15, B14, B16, C26, C32, S16
- Claimable (pooled test n >= 1,000): 56; too little data to claim: 10 with a result or no result.
- Median pooled ensemble AUC, shape-only: 0.5207; shape + v2.1 terms: 0.5257.
- Mean pooled ensemble AUC uplift (b2 − a) across claimable patterns: 0.0047; median uplift: 0.0031.
- Improve by >= +0.02 AUC with the fuller checklist: 1; worsen by <= −0.02: 0; within ±0.02: 55.

## Headline (pooled, ensemble) — all 95 directional patterns combined

- Patterns with a usable pooled result: 88 of 95.
- Claimable (pooled test n >= 1,000): 80; too little data to claim: 15.
- Median pooled ensemble AUC, shape-only: 0.5212; shape + fuller checklist: 0.5253.
- Mean pooled ensemble AUC uplift (b2 − a) across claimable patterns: 0.0042; median uplift: 0.0025.
- Improve by >= +0.02 AUC: 1; worsen by <= −0.02: 0; within ±0.02: 79.

## Top 5 pooled improvements, re-run 66 (ensemble AUC, b2 minus shape-only)

- C27: 0.5176 → 0.5480 (uplift +0.0304), test n=67871
- C08: 0.5107 → 0.5260 (uplift +0.0152), test n=44207
- C24: 0.5021 → 0.5167 (uplift +0.0146), test n=2308
- B12: 0.5118 → 0.5253 (uplift +0.0135), test n=42686
- C19: 0.5228 → 0.5350 (uplift +0.0123), test n=31468

## Top 5 pooled worsenings, re-run 66

- A16: 0.5249 → 0.5210 (uplift -0.0039), test n=13659
- C18: 0.5130 → 0.5095 (uplift -0.0035), test n=20984
- C28: 0.4993 → 0.4959 (uplift -0.0035), test n=1812
- C17: 0.5106 → 0.5090 (uplift -0.0016), test n=31189
- C10: 0.5476 → 0.5463 (uplift -0.0013), test n=61277

## Top 5 pooled improvements, all 95 combined

- C27: 0.5176 → 0.5480 (uplift +0.0304), test n=67871
- C08: 0.5107 → 0.5260 (uplift +0.0152), test n=44207
- C24: 0.5021 → 0.5167 (uplift +0.0146), test n=2308
- B12: 0.5118 → 0.5253 (uplift +0.0135), test n=42686
- C19: 0.5228 → 0.5350 (uplift +0.0123), test n=31468

## Top 5 pooled worsenings, all 95 combined

- C13: 0.5215 → 0.5146 (uplift -0.0069), test n=1940
- A16: 0.5249 → 0.5210 (uplift -0.0039), test n=13659
- C18: 0.5130 → 0.5095 (uplift -0.0035), test n=20984
- C28: 0.4993 → 0.4959 (uplift -0.0035), test n=1812
- S10: 0.5129 → 0.5103 (uplift -0.0026), test n=46436

## Per-timeframe improve / worsen counts (ensemble, claimable patterns only)

Re-run 66:

| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |
|---|---|---|---|---|---|
| 15m | 56 | 2 | 0 | 54 | +0.0032 |
| 1h | 50 | 2 | 1 | 47 | +0.0028 |
| 4h | 43 | 7 | 5 | 31 | +0.0063 |
| 12h | 25 | 2 | 7 | 16 | -0.0045 |
| 1d | 12 | 3 | 0 | 9 | +0.0085 |
| 3d | 5 | 1 | 1 | 3 | -0.0001 |

All 95 combined:

| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |
|---|---|---|---|---|---|
| 15m | 79 | 2 | 0 | 77 | +0.0029 |
| 1h | 67 | 2 | 1 | 64 | +0.0014 |
| 4h | 58 | 8 | 5 | 45 | +0.0066 |
| 12h | 35 | 2 | 7 | 26 | -0.0022 |
| 1d | 19 | 5 | 0 | 14 | +0.0059 |
| 3d | 6 | 2 | 1 | 3 | +0.0009 |

## Too little data (pooled test n < 1,000 — not claimable), re-run 66

A06, A15, B06, B09, B14, B16, B19, C26, C32, S16

## Per-model pooled medians (claimable patterns)

| model | median AUC shape-only | median AUC shape + fuller terms | median uplift |
|---|---|---|---|
| lightgbm | 0.5180 | 0.5217 | +0.0034 |
| xgboost | 0.5197 | 0.5247 | +0.0032 |
| logreg | 0.5201 | 0.5239 | +0.0032 |
| ensemble | 0.5212 | 0.5253 | +0.0025 |

## Verdict

Adding the fuller v2.1 checklist as ML features does not change the first run's verdict: the mean pooled ensemble AUC uplift across claimable re-run patterns is +0.0047 (median +0.0031), essentially zero. Only 1 of 56 claimable patterns improve by >= +0.02 and 0 worsen by that much; the other 55 sit within ±0.02. The fuller checklist does not give the ML anything the shape and the v1 terms do not already contain. Absolute AUCs sit near chance (around 0.50–0.53), so neither feature set is a tradable edge — the checklist is not the missing ingredient.

## Per-pattern feature lists

See `ml_features_v2/FEATURES-v2.md` for every re-run pattern: each NEW v2.1 term feature with its source condition (layer + setter), the full (b2) term column list, and every v2.1 condition excluded from the ML with its reason. The first run's per-pattern lists are in `ml_features/FEATURES.md`. New feature columns are in `ml_features_v2/{pattern}_{timeframe}.npz` (`X_new`, `new_cols`), row-aligned to the v1 tables (timestamps verified equal).
