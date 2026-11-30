# BTC multi-timeframe ML — summary

Coin: **BTCUSDT**. Effective **n = 18,861** 1h-aligned rows (2024-09-01 → 2026-11-25).
Features: fixed 9 per timeframe (mom6, mom24, rsi14, pctb, atr_ratio, dist_ma,
vol_ratio, vol_regime, ret1) × {15m, 1h, 4h} = 27, asof-merged backward onto the
1h grid (no lookahead). Targets: 24h direction / ≥+3% / ≤−3%.

## Data verified (raw Binance zips, no re-download)

| interval | files | bars | first open | last close | gaps |
|---|---|---|---|---|---|
| 15m | 51 | 78,336 | 2024-09-01 00:00 UTC | 2026-11-26 00:00 UTC | 0 |
| 1h | 51 | **19,584** (starts **2024-09-01**, not 09-16) | 2024-09-01 00:00 UTC | 2026-11-26 00:00 UTC | 0 |
| 4h | 51 | 4,896 | 2024-09-01 00:00 UTC | 2026-11-26 00:00 UTC | 0 |

723 rows dropped (feature warm-up + last 24h with no target). Class balances:
dir24 51.0% up (9,617/18,861); big_up 7.9% (1,488); big_down 7.1% (1,331).

## Methodology — read this first (correction applied)

**The chronological forward check is the PRIMARY result; shuffled KFold is
secondary and inflated.** Shuffled StratifiedKFold puts near-duplicates across
the train/test boundary: rows t and t+1 share 23/24h of the forward 24h window,
and h4 features are constant over 4h blocks, so a test row's neighbours sit in
training with nearly identical features and nearly identical targets. HGB
exploits that; logreg mostly cannot, which is why the inflation is concentrated
in HGB-on-h4 cells. The PEPE worker found the same pattern (h4/HGB dir24:
shuffled 0.747 → chronological 0.535). The chronological split (train first
70%, 2024-09-01 → 2026-04-04; test last 30%, 2026-04-04 → 2026-11-26, n=5,659)
has no such leakage. All "best" claims below are chronological.

## Best cell per target — chronological (PRIMARY)

| target | best (set, model) | acc (Wilson 95%) | AUC (bootstrap 95%) | majority baseline* |
|---|---|---|---|---|
| dir24 | **all, HGB** | 0.521 [0.508, 0.534] | **0.524 [0.509, 0.539]** | 0.504 (test window) |
| big_up | **m15, HGB** | 0.941 [0.934, 0.946] | **0.572 [0.542, 0.603]** | 0.940 |
| big_down | **m15+h4, LogReg** | 0.942 [0.936, 0.948] | **0.656 [0.625, 0.685]** | 0.942 |

\* Accuracy on big_up/big_down ≈ majority baseline because the classes are
~7–8% — accuracy is meaningless there; AUC is the signal. For dir24 the
baseline is the test-window majority rate.

## Does any combined set beat h1-only on dir24?

**Technically yes, meaningfully no.** Chronological dir24 AUC: h1-only is
0.475 (logreg) / 0.493 (HGB) — *below* chance in the test window — while
combined sets score 0.504–0.524 (all/HGB 0.524, m15+h4/logreg 0.518,
h1+h4/HGB 0.518). So combinations beat h1-only, but only because h1-only
fails outright; the best absolute level (0.524) is barely above a coin flip
and its CI lower bound is 0.509. **No feature set predicts 24h direction
usefully.** (The shuffled numbers would have said the opposite story —
h4/HGB 0.747 — which is exactly the inflation this correction removes.)

## The one real signal: downside ranking (big_down)

Every one of the 14 big_down cells has a chronological AUC CI lower bound
above 0.5, and logreg leads, not HGB (m15+h4/logreg 0.656, h4/logreg 0.643,
all/logreg 0.642; HGB 0.56–0.63). Unlike dir24, this survives the
chronological split, and the logreg-over-HGB ordering is the opposite of the
shuffled pattern — consistent with a genuine weak linear signal rather than a
memorisation artefact. Caveats: it is ranking signal only (accuracy = baseline),
it is measured on one test window (Apr–Nov 2026, possibly regime-specific),
and it needs a second out-of-sample window / other coins before anyone trades
on it. big_up is weaker (best 0.572).

## Big-move hit rate (dir24 models, chronological)

Pooled weighted hit rate 5.3–5.9% across all sets/models, vs test-window base
rates P(≥+3%) = 5.96% and P(≤−3%) = 5.76%. **Predicted direction adds nothing
over the base rates.** (Shuffled OOF had shown 7.8–11.6% vs 7.9%/7.1% base —
the h4/HGB 11.6% was the same inflation.)

## Overfit chain — in-sample → shuffled OOF → chronological (AUC)

| cell | in-sample (train 70%) | shuffled OOF | chronological (test 30%) |
|---|---|---|---|
| h4 \| dir24 \| HGB (shuffled-best) | 0.836 | 0.747 | **0.497** |
| all \| dir24 \| HGB (chrono-best) | 0.857 | 0.736 | **0.524** |
| h1 \| dir24 \| LogReg | 0.548 | 0.528 | **0.475** |
| h4 \| big_up \| HGB | 0.950 | 0.876 | **0.566** |
| h4 \| big_down \| HGB | 0.939 | 0.874 | **0.563** |

HGB fits the training window at 0.84–0.95 AUC and collapses to ~0.50–0.57
forward. In-sample accuracy/AUC appear here only as the first link of this
chain, never as evidence. (In-sample values in this table come from the
chronological script; the `overfit_gap_best_cell` entry in `results_btc.json`
was computed on the in-memory frame before the CSV round-trip and differs by
≤0.006 — same model, same split, CSV float precision only.)

## Feature importances — best shuffled cell (h4, HGB, dir24)

Method: model trained on first 70% chronologically, scored on last 30%
(ROC-AUC), `sklearn.inspection.permutation_importance`, 5 permutations per
feature. Top 3: **h4_vol_regime** (mean AUC drop 0.0367 ± 0.0055),
**h4_vol_ratio** (0.0042 ± 0.0037), **h4_mom24** (0.0016 ± 0.0023); all other
h4 features ≤ 0.0002 or negative. **Caveat: this model scores 0.497 AUC
chronologically — these importances rank the features of a fit that does not
generalise forward. Do not trade on them.** The only feature with a real
permutation signal is h4_vol_regime, and even it cannot save the model
out-of-sample.

## Verdict

- 24h direction on BTC from these 27 features: **no usable edge**
  (best honest AUC 0.524).
- 24h ≥+3% up moves: weak (best 0.572).
- 24h ≤−3% down moves: the only surviving signal (best 0.656, logreg-led,
  consistent across sets) — a follow-up candidate, not a trade.
- Multi-timeframe helps only in the trivial sense that h1-only is below
  chance forward; adding 15m/4h lifts dir24 from ~0.49 to ~0.52, still
  ~chance.

## Files

- `features_btc.csv.gz` — 1h-aligned features + 3 targets + timestamp UTC
- `results_btc.json` — full table: every set × target × model with shuffled
  OOF acc/CI/AUC/CI/baseline/n, chronological acc/AUC/CIs per cell, big-move
  hit rates (both protocols), best-cell importances, overfit chain
- `train_btc.py`, `chrono_btc.py` — reproducible scripts; `cells.jsonl` —
  per-cell checkpoints; `oof_*_dir24_*.npz` — pooled shuffled OOF predictions
