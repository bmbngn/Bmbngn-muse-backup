# ML summary — shape-only vs shape + final terms

Protocol: purged walk-forward, 3 expanding folds (test = 70–80%, 80–90%, 90–100% of the time span by timestamp); a train row is kept only if its 4-bar label window ends at least one full label window before the test start (t + 8*step <= test start). No shuffled cross-validation. Models: LightGBM, XGBoost, LogisticRegression, and their soft-vote ensemble. Outcome: sign of the close 4 bars after completion vs the completion close; ties excluded. Dataset: 200 coins, 1000 days.

The ML outputs a direction probability, not a trade, so no fee adjustment applies at this stage; a tradable edge would additionally have to clear fees and slippage.

NEUT patterns (A01, A03, C11, C12, C29) are excluded from the ML — no direction to predict. L4 confirmation is excluded from both feature sets (uses candle i+1).

## Headline (pooled, all 6 timeframes, ensemble)

- Patterns with a usable pooled result: 88 of 95 directional patterns.
- No usable pooled result (too few occurrences for the walk-forward folds): 7 — A06 (pooled n=70), A15 (pooled n=125), B14 (pooled n=68), B16 (pooled n=284), C26 (pooled n=163), C32 (pooled n=191), S16 (pooled n=289).
- Claimable (pooled test n >= 1,000): 80; too little data to claim: 8 with a result plus 7 with no result (15 total).
- Median pooled ensemble AUC, shape-only: 0.5212; shape + final terms: 0.5240.
- Mean pooled ensemble AUC uplift (b − a) across claimable patterns: 0.0033.
- Improve by >= +0.02 AUC with terms: 1; worsen by <= −0.02: 0; within ±0.02: 79.

## Top 5 pooled improvements (ensemble AUC, shape + terms minus shape-only)

- C27: 0.5176 → 0.5429 (uplift +0.0253), test n=67871, base=0.4516
- C08: 0.5107 → 0.5238 (uplift +0.0131), test n=44207, base=0.4977
- B05: 0.5038 → 0.5160 (uplift +0.0122), test n=69494, base=0.4938
- A20: 0.5120 → 0.5239 (uplift +0.0119), test n=212791, base=0.4474
- C05: 0.4941 → 0.5059 (uplift +0.0118), test n=2274, base=0.5321

## Top 5 pooled worsenings

- C28: 0.4993 → 0.4885 (uplift -0.0108), test n=1812, base=0.5193
- C13: 0.5215 → 0.5146 (uplift -0.0069), test n=1940, base=0.4768
- A16: 0.5249 → 0.5216 (uplift -0.0034), test n=13659, base=0.5596
- S10: 0.5129 → 0.5103 (uplift -0.0026), test n=46436, base=0.5413
- A14: 0.5324 → 0.5303 (uplift -0.0021), test n=4525, base=0.4877

## Per-timeframe improve / worsen counts (ensemble, claimable patterns only)

| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |
|---|---|---|---|---|---|
| 15m | 79 | 2 | 0 | 77 | +0.0022 |
| 1h | 67 | 1 | 1 | 65 | +0.0003 |
| 4h | 58 | 5 | 5 | 48 | +0.0017 |
| 12h | 35 | 2 | 4 | 29 | +0.0000 |
| 1d | 19 | 5 | 0 | 14 | +0.0000 |
| 3d | 6 | 1 | 0 | 5 | +0.0000 |

## Too little data (pooled test n < 1,000 — not claimable)

B06 (n=586), B09 (n=288), B15 (n=695), B19 (n=177), C01 (n=887), S03 (n=982), S04 (n=54), S11 (n=240)

No usable pooled result at all (pooled n shown): A06 (pooled n=70), A15 (pooled n=125), B14 (pooled n=68), B16 (pooled n=284), C26 (pooled n=163), C32 (pooled n=191), S16 (pooled n=289).

## Per-model pooled medians (claimable patterns, ensemble uplift context)

| model | median AUC shape-only | median AUC shape + terms | median uplift |
|---|---|---|---|
| lightgbm | 0.5180 | 0.5216 | +0.0021 |
| xgboost | 0.5197 | 0.5229 | +0.0026 |
| logreg | 0.5201 | 0.5232 | +0.0028 |
| ensemble | 0.5212 | 0.5240 | +0.0023 |

## Verdict

Adding the believers' full checklist as ML features does not help on average: the mean pooled ensemble AUC uplift is +0.0033 and the median is +0.0023 — essentially zero. Only 1 of 80 claimable patterns improves by >= +0.02 and none worsen by that much; the other 79 sit within ±0.02. The terms do not give the ML anything the shape does not already contain. Absolute AUCs sit near chance (around 0.50–0.53), so neither feature set is a tradable edge — the checklist is not the missing ingredient.

## Contract version note

This run used the conditions contract as it stood when extraction began (contract md5 `047a90d8100ee3a5005aa000f5d2f79c`, checklist md5 `75d1b92477e0027cc6bf7aa55f6bbd7a`; frozen copies in `ml_features/contract_at_run_*.json`). The multi-source audit updated the contract afterwards (725 conditions, 221 implementable specifics). The audit touches 70 of the 100 patterns (66 directional), adding 119 omitted conditions (118 testable) and 8 new contradictions. Those patterns would need a re-run on the updated contract before the ML verdict above can be restated for the fuller checklist.
