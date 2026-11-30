# LINK (LINKUSDT) — multi-timeframe ML summary

## Data (verified, no re-download)
- Window 2024-09-01 → 2026-11-25, Binance Vision zips (51 files per timeframe).
- Bar counts match the manifest exactly, zero gaps, zero duplicate open_times:
  15m **78,336** (first 2024-09-01 00:00, last 2026-11-25 23:45 UTC),
  1h **19,584** (00:00 → 23:00), 4h **4,896** (00:00 → 20:00).
  Note: monthly zips store timestamps in ms, daily Nov-2026 zips in µs — handled by the
  ≥1e14 rule (divide µs by 1e6, ms by 1e3).
- 1h-aligned frame, 27 features (9 per TF), asof-merged backward (no lookahead).
- **Effective n = 18,860** (19,584 grid rows minus ~700 warm-up rows for the 4h
  180-bar median plus the last 24h with no forward target). Kept window
  2024-10-01 05:00 → 2026-11-24 23:00 UTC.
- Class balances: dir24 48.6% up (majority baseline 51.4%); big_up ≥+3% 19.9%
  (baseline 80.1%); big_down ≤−3% 20.7% (baseline 79.3%).

## ⚠️ Read this first: shuffled CV is inflated — chronological is the honest result
Same finding as the PEPE worker. Shuffled StratifiedKFold puts rows t and t+1 in
different folds, but they share 23/24h of the forward window, and h4 features are
constant over 4h blocks — so random folds leak near-duplicates across the
train/test boundary. The chronological forward check (train first 70%,
2024-10-01 → 2026-04-04 05:00 UTC; test last 30%, 2026-04-04 06:00 → 2026-11-24)
collapses the headline number. **All verdicts below use the chronological
numbers as primary; shuffled OOF is secondary.** Full tables (42 cells, both
metrics) in `results_link.json` (`table` + `chronological_forward_check`).

## Primary result — chronological 70/30 forward check (best per target)
| target | best (set, model) | chrono acc | chrono AUC | test majority baseline | shuffled AUC (same cell) |
|---|---|---|---|---|---|
| dir24 | m15_h4, HGB | 0.5350 | **0.5409** | 0.508 | 0.7619 |
| big_up | h4_only, LogReg | 0.8549 | **0.5624** | 0.8549 | 0.5522 |
| big_down | m15_h4, HGB | 0.8439 | **0.6148** | 0.8498 | 0.7935 |

- **dir24: no usable edge.** Best honest AUC 0.54, accuracy 0.535 vs 0.508 baseline.
  h1-only HGB is 0.5070 and LogReg 0.4800 (below chance on the test window).
- **big_up: no usable edge.** Best honest AUC 0.56, and accuracy never beats the
  majority baseline (0.855) — the model ranks slightly but predicts the majority
  class almost always.
- **big_down: the only mildly interesting family.** HGB with h4 features reaches
  0.59–0.61 AUC chronologically (m15_h4 0.6148, all 0.5936, h1_h4 0.5905,
  m15_only 0.5882), but accuracy is still *below* the majority baseline (0.844 vs
  0.850) — ranking signal only, threshold miscalibrated, one holdout window.
  Not actionable as-is.

## Does any combined set beat h1-only? (chronological answer: no, meaningfully)
- dir24 HGB: h1_only 0.5070 → m15_h4 0.5409 / all 0.5390 / h4_only 0.5387.
  Nominally +0.03, but every number sits in the 0.51–0.54 band, barely above
  chance, on a single holdout — not a real beat. LogReg is worse: h1_only 0.4800,
  combined sets 0.496–0.507, all still ≈ chance.
- big_up: combined ≈ 0.55 vs h1-only 0.51–0.52 — same story, marginal.
- big_down: m15_h4 0.6148 vs h1-only HGB 0.5476 (+0.067) is the largest gap, but
  m15_only alone is already 0.5882, so most of it is not from combining, and
  accuracy never beats baseline.
- The large shuffled-CV advantage of h4/combined sets (0.76–0.78 vs h1-only 0.59)
  was **pure leakage**: h4 features change only every 4h, maximising the
  near-duplicate overlap. It disappears chronologically.

## Overfit gap (headline cell h4_only / HGB / dir24)
In-sample AUC **0.845** → shuffled OOF AUC **0.778** → chronological AUC **0.539**
(acc 0.767 → 0.701 → 0.542). Same chain for the chrono-best dir24 cell
(m15_h4 / HGB): 0.843 → 0.762 → 0.541. In-sample numbers are never evidence;
the shuffled number is inflated by the overlap mechanism above; 0.54 is the
honest estimate. (Same pattern as PEPE: 0.747 → 0.535.)

## Best per target under shuffled CV (secondary, for the record)
- dir24: h4_only / HGB — acc 0.7014 [0.695, 0.708], AUC 0.7776 [0.771, 0.785].
- big_up: h4_only / HGB — acc 0.8249, AUC 0.8025.
- big_down: h4_only / HGB — acc 0.8131, AUC 0.8180.
- LogReg everywhere: AUC 0.51–0.57, accuracy ≈ baseline. HGB beats LogReg only
  where the leakage is strongest (h4 sets) — further evidence the HGB "edge"
  is memorising near-duplicates, not signal.

## Big-move hit rates (from shuffled OOF dir24 predictions — same inflation caveat)
Unconditional base rates: P(≥+3%) = 19.9%, P(≤−3%) = 20.7%. Best pooled
weighted hit rate 0.316 (h4_only/HGB: 33.3% of predicted-UP rows went ≥+3%,
30.3% of predicted-DOWN went ≤−3%); h1-only/HGB pooled 0.238. These inherit
the shuffled-CV inflation and are **not** honest forward estimates.

## Feature importances (best cells, permutation, chrono 70/30, ROC-AUC, 5 repeats)
- Shuffled-best dir24 cell (h4_only / HGB): **1. h4_mom24 (0.0231), 2. h4_dist_ma
  (0.0210), 3. h4_atr_ratio (0.0197)**, then h4_vol_regime (0.0181), h4_pctb (0.0109).
- Chrono-best dir24 cell (m15_h4 / HGB): **1. h4_mom24 (0.0235), 2. h4_vol_regime
  (0.0146), 3. h4_atr_ratio (0.0108)**; all m15 features ≤ 0.0012 — the 15m block
  contributes nothing.
- All drops are tiny because the underlying model is near chance (AUC ~0.54):
  no single feature carries real signal.

## Caveats
- HGB was run with the specified params and defaults, including
  `early_stopping='auto'`, which activates for n_train > 10,000 and splits a
  random 10% validation set (random_state unset). Repeat runs of the same cell
  wobble ~±0.01 AUC (e.g. h4_only/HGB/dir24 chrono AUC 0.5492 in the first run
  vs 0.5387 in the chrono-table run). No conclusion here depends on a gap that small.
- Chronological check is a single 70/30 split (test = Apr–Nov 2026); regime shift
  in the test window is visible (several LogReg dir24 AUCs < 0.50).
- Files: `features_link.csv.gz`, `results_link.json` (42 shuffled cells +
  42 chrono cells merged, big-move rates, importances, overfit chains),
  `chrono_link.json`, `train_link.py`, `chrono_link.py`, `merge_chrono.py`.
- No scanner changes made (proposals only, per brief).
