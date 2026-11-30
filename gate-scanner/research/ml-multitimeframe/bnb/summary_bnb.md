# BNB (BNBUSDT) — multi-timeframe ML

## Data verified (all zips parsed, no re-download)

| Interval | Bars | First open (UTC) | Last open (UTC) | Gaps |
|---|---|---|---|---|
| 15m | 78,336 | 2024-09-01 00:00 | 2026-11-25 23:45 | 0 |
| 1h | 19,584 | **2024-09-01** 00:00 | 2026-11-25 23:00 | 0 |
| 4h | 4,896 | 2024-09-01 00:00 | 2026-11-25 20:00 | 0 |

The 1h starts **2024-09-01 (19,584 bars)**, not 2024-09-16. All three intervals
continuous, no gaps. `open_time` was in ms (< 1e14, divided by 1e3).

## ⚠️ Target-construction bug check (ETH worker's finding — CHECKED, was present, FIXED)

The bug: building boolean targets with a pandas comparison
(e.g. `close.shift(-24) > close`) silently maps NaN forward returns to
`False`, keeping the last 24h with fabricated "down" labels instead of
dropping them.

- **My first run HAD this bug**: 18,860 rows ending 2026-11-25 23:00 UTC,
  last 24 rows with `ret24 = NaN` but `dir24/big_up/big_down = 0`.
- **Fixed**: targets are now masked to NaN wherever `ret24` is missing
  (`np.where(ret24.isna(), nan, ...)`) before `dropna`, and **all cells were
  re-run** on the corrected frame.
- **Verified on the actual file** `features_bnb.csv.gz`: **18,836 rows**
  (exactly 24 fewer), **last timestamp 2026-11-24 23:00 UTC** (not
  2026-11-25 23:00), **zero nulls anywhere**, last rows carry genuine labels
  (e.g. 2026-11-24 23:00: ret24 = +0.0035, dir24 = 1). No fabricated labels
  remain. All numbers below are from the corrected frame.

## Frame

1h-aligned grid 2024-09-01 01:00 → 2026-11-24 23:00 UTC; 27 features
(9 per TF, asof-merged backward from each TF bar's close_time — no lookahead).
**Effective n = 18,836** rows (2024-10-01 04:00 → 2026-11-24 23:00 UTC,
after warm-up + dropping the last 24h without targets).

Class balances: dir24 up 9,799 / down 9,037 (p1 = 0.520); big_up 1,591 (8.45%);
big_down 1,640 (8.71%). Unconditional base rates: P(+3%) = 8.45%, P(−3%) = 8.71%.

## PRIMARY RESULT — chronological forward test (train first 70%, test last 30%)

Train 2024-10-01 → 2026-04-03, test 2026-04-04 → 2026-11-24 UTC
(n_train = 13,185, n_test = 5,651). Same 7 sets × 3 targets × 2 models.
This is the honest result; the shuffled-KFold numbers below it are secondary.

Best (feature set, model) per target, chronological:

| Target | Best cell (chrono AUC) | Chrono acc (test baseline) | Chrono AUC |
|---|---|---|---|
| dir24 | **h4, LogReg** | 0.535 (0.518) | **0.538** |
| big_up | **h1, LogReg** | 0.947 (0.947) | **0.638** |
| big_down | **h4, LogReg** | 0.935 (0.935) | **0.696** |

**Read this carefully: no cell beats the majority baseline on accuracy in the
forward test.** The big_up/big_down "best" AUCs (0.64/0.70) come with accuracy
exactly at baseline — at the 0.5 threshold the models predict (almost) all
negative, so the AUC reflects ranking only, not a usable classifier. The only
cell with accuracy above baseline forward is dir24 h4/LogReg (+1.7pp), with a
weak AUC of 0.538. **Verdict: no tradeable edge on BNB from any feature set.**

Full chronological table (chrono AUC / chrono acc / shuffled-OOF AUC / in-sample AUC):

### dir24 (test baseline 0.518)

| Set | Model | Chrono AUC | Chrono acc | Shuffled AUC | In-sample AUC |
|---|---|---|---|---|---|
| h4 | logreg | 0.538 | 0.535 | 0.555 | 0.557 |
| h1 | logreg | 0.537 | 0.531 | 0.550 | 0.552 |
| m15+h1 | logreg | 0.534 | 0.537 | 0.549 | 0.556 |
| all | logreg | 0.533 | 0.538 | 0.559 | 0.566 |
| h1+h4 | logreg | 0.533 | 0.542 | 0.559 | 0.563 |
| m15+h4 | logreg | 0.531 | 0.529 | 0.555 | 0.560 |
| m15+h4 | hgb | 0.524 | 0.524 | 0.734 | 0.796 |
| h4 | hgb | 0.523 | 0.530 | 0.749 | 0.801 |
| all | hgb | 0.521 | 0.524 | 0.742 | 0.815 |
| h1+h4 | hgb | 0.514 | 0.520 | 0.746 | 0.814 |
| m15+h1 | hgb | 0.509 | 0.512 | 0.590 | 0.705 |
| m15 | hgb | 0.507 | 0.523 | 0.530 | 0.560 |
| h1 | hgb | 0.503 | 0.511 | 0.602 | 0.672 |
| m15 | logreg | 0.497 | 0.517 | 0.521 | 0.527 |

### big_up (test baseline 0.947)

| Set | Model | Chrono AUC | Chrono acc | Shuffled AUC | In-sample AUC |
|---|---|---|---|---|---|
| h1 | logreg | 0.638 | 0.947 | 0.580 | 0.586 |
| m15+h1 | logreg | 0.616 | 0.947 | 0.579 | 0.589 |
| h1+h4 | logreg | 0.562 | 0.947 | 0.594 | 0.603 |
| all | logreg | 0.557 | 0.947 | 0.593 | 0.606 |
| m15+h1 | hgb | 0.525 | 0.947 | 0.687 | 0.783 |
| m15 | hgb | 0.523 | 0.946 | 0.625 | 0.695 |
| m15+h4 | logreg | 0.522 | 0.946 | 0.595 | 0.605 |
| m15 | logreg | 0.519 | 0.947 | 0.537 | 0.547 |
| h4 | logreg | 0.507 | 0.947 | 0.600 | 0.606 |
| h1 | hgb | 0.488 | 0.944 | 0.682 | 0.784 |
| h4 | hgb | 0.486 | 0.946 | 0.849 | 0.900 |
| m15+h4 | hgb | 0.482 | 0.946 | 0.833 | 0.906 |
| h1+h4 | hgb | 0.481 | 0.946 | 0.849 | 0.913 |
| all | hgb | 0.476 | 0.946 | 0.839 | 0.918 |

### big_down (test baseline 0.935)

| Set | Model | Chrono AUC | Chrono acc | Shuffled AUC | In-sample AUC |
|---|---|---|---|---|---|
| h4 | logreg | 0.696 | 0.935 | 0.630 | 0.634 |
| h1+h4 | logreg | 0.693 | 0.935 | 0.641 | 0.647 |
| all | logreg | 0.690 | 0.935 | 0.644 | 0.652 |
| m15+h4 | logreg | 0.687 | 0.935 | 0.637 | 0.643 |
| m15 | hgb | 0.662 | 0.935 | 0.635 | 0.710 |
| m15+h1 | logreg | 0.612 | 0.936 | 0.611 | 0.620 |
| h1 | logreg | 0.611 | 0.935 | 0.606 | 0.612 |
| h1 | hgb | 0.594 | 0.937 | 0.703 | 0.739 |
| m15+h1 | hgb | 0.590 | 0.935 | 0.691 | 0.786 |
| h1+h4 | hgb | 0.582 | 0.929 | 0.851 | 0.911 |
| all | hgb | 0.581 | 0.929 | 0.841 | 0.914 |
| h4 | hgb | 0.556 | 0.927 | 0.852 | 0.906 |
| m15 | logreg | 0.554 | 0.935 | 0.567 | 0.574 |
| m15+h4 | hgb | 0.547 | 0.930 | 0.827 | 0.904 |

Two patterns worth noting: (1) **LogReg survives the forward test far better
than HistGB** — HistGB's shuffled AUCs of 0.74–0.85 collapse to 0.48–0.66,
while LogReg's 0.55–0.64 mostly hold or even rise (big_down LogReg 0.63 →
0.70). The tree model was memorizing near-duplicates; the linear model was
not. (2) The only forward ranking signal of any size is **LogReg on big_down
(AUC 0.69)** — downside moves are more predictable than upside ones on BNB —
but with accuracy at baseline it is not a classifier you can trade at 0.5;
it would need a different threshold / cost setup to be usable at all.

## Does any combined set beat h1-only? (chronological — primary answer)

- **dir24: no.** h1-only LogReg (0.537) is as good as any combo (0.531–0.534);
  HGB combos (0.509–0.524) beat h1-only HGB (0.503) but all are ~chance.
- **big_up: no.** h1-only LogReg (0.638) is the best cell overall; every
  combo is below it.
- **big_down: yes on ranking only.** h4-containing LogReg combos (0.687–0.696)
  beat h1-only LogReg (0.611) by ~0.08 AUC — but accuracy stays at baseline,
  so this is ranking signal, not a tradeable edge.

(Under shuffled CV the answer looked different — every h4 combo "beat" h1-only
by ~0.14 AUC on dir24 — that was the leakage, not the features.)

## SECONDARY — shuffled StratifiedKFold OOF (specified protocol, inflated)

Best per target, pooled OOF AUC [bootstrap 95% CI]:

| Target | Best cell | Acc [Wilson 95%] | AUC [boot 95%] | Majority baseline |
|---|---|---|---|---|
| dir24 | h4, HistGB | 0.681 [0.677, 0.685] | 0.749 [0.744, 0.752] | 0.520 |
| big_up | h4, HistGB | 0.924 [0.922, 0.927] | 0.849 [0.843, 0.855] | 0.916 |
| big_down | h4, HistGB | 0.925 [0.923, 0.927] | 0.852 [0.845, 0.857] | 0.913 |

Full 42-cell shuffled table is in `results_bnb.json`. **Do not use these
numbers as evidence of predictability.** Mechanism (confirmed on BNB, same as
PEPE): rows t and t+1 share 23/24h of the forward window, and h4 features are
constant over 4h blocks, so random folds put near-identical neighbours with
near-identical targets on both sides of the split — the model interpolates
between neighbours instead of forecasting. This is why h4/HistGB looks
spectacular shuffled (0.85) and is at/below chance forward (0.49–0.56).

## Overfit-gap chain: in-sample → shuffled OOF → chronological (AUC)

| Cell | In-sample | Shuffled OOF | Chrono | Diagnosis |
|---|---|---|---|---|
| h4 dir24 HistGB | 0.799 | 0.749 | 0.523 | shuffled-CV leakage, not in-sample overfit (gap only 0.05) |
| h4 big_up HistGB | 0.900 | 0.849 | 0.486 | same; forward below chance |
| h4 big_down HistGB | 0.906 | 0.852 | 0.556 | same |
| h4 dir24 LogReg | 0.557 | 0.555 | 0.538 | no gap anywhere — small real signal, honestly measured |
| h4 big_down LogReg | 0.634 | 0.630 | 0.696 | chrono *above* shuffled — LogReg generalizes; ranking signal is real |

The in-sample → shuffled gap is small (≤0.05) everywhere; the real distortion
is shuffled → chrono (−0.23 for h4/HistGB dir24, −0.36 for big_up). The
"overfit" is in the validation design, not the model fitting.

## Big-move hit rates (dir24 model, pooled OOF — shuffled CV only, not forward-validated)

Best pooled: h4 HistGB 0.125 (up-hit 0.117, down-hit 0.137) vs base ~0.086;
h1+h4 HistGB 0.124; all-HistGB 0.123. LogReg and m15/h1-only: 0.087–0.096.
Same leakage caveat — do not trade on these.

## Feature importances — best cell by PRIMARY (chrono) dir24 AUC: h4|LogReg

Permutation importance, model trained on first 70% chronological, scored on
last 30%, scoring = ROC AUC, 5 repeats. (The shuffled-best cell was
h4|HistGB; its importances are superseded by this table.)

1. h4_dist_ma +0.0472 ± 0.0052
2. h4_pctb +0.0445 ± 0.0063
3. h4_atr_ratio +0.0086 ± 0.0010
4. h4_mom24 +0.0059 ± 0.0031
5. h4_vol_ratio +0.0023 ± 0.0010
6. h4_vol_regime +0.0021 ± 0.0008
7. h4_ret1 +0.0004 ± 0.0007
8. h4_rsi14 −0.0007 ± 0.0042
9. h4_mom6 −0.0014 ± 0.0011

Distance from the 4h SMA-50 and Bollinger %b carry nearly all of the (small)
forward signal; momentum (mom6/mom24) and RSI contribute nothing or hurt.
Caveat: this model scores AUC 0.538 forward, so these importances rank
features inside a weak model.

## Notes

- HistGB runs differ by ~±0.001 AUC between repeats: `early_stopping='auto'`
  (active at n > 10k) draws an unseeded random validation split. Immaterial
  to every conclusion above.
- No scans were running during training (checked `ps` + `free` first);
  single-threaded sklearn, `OMP_NUM_THREADS=1`.
- One runtime restart mid-run (first, buggy run) — the script checkpoints per
  cell, so the resume only redid ~2 min of work. The corrected run then
  re-ran all 42 cells from scratch.

## Files

- `features_bnb.csv.gz` — 1h-aligned features + 3 targets + timestamp UTC
  (18,836 rows, last 24h dropped, zero nulls)
- `results_bnb.json` — full 42-cell table with shuffled OOF + chrono + 
  in-sample per cell, big-move hit rates, importances, overfit-gap chain
- `summary_bnb.md` — this file
- `train_bnb.py`, `chrono_all.py` (+ `chrono_check.py`, early HGB-only spot
  check, superseded by `chrono_all.py`) — reproducible scripts
