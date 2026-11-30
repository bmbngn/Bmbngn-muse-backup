# SOL multi-timeframe ML — summary

Effective n = 18836 (1h rows 2024-10-01 04:00 → 2026-11-24 23:00 UTC; grid 19,584 rows, warm-up + last-24h target drop removed 748). Class balances: dir24 up 49.1%, big_up 18.1%, big_down 19.2%.

## PRIMARY result: chronological forward check (train first 70% → test last 30%)

Train 2024-10-01 → 2026-04-03 12:00 UTC (n=13,185); test 2026-04-03 13:00 → 2026-11-24 23:00 UTC (n=5,651). This is the honest number. Shuffled 3×5-fold OOF is reported below as secondary — it is inflated: rows t and t+1 share 23/24h of the forward window and h4 features are constant over 4h blocks, so random folds put near-duplicates across the train/test boundary (PEPE showed the same: h4/HGB dir24 shuffled AUC 0.747 → chronological 0.535; SOL h4/HGB dir24: 0.7532 → 0.4966).

### dir24 — best chronological: h1_h4 / hgb: acc 0.5142, AUC 0.5243 (test baseline 0.5089; AUC 95% CI [0.510, 0.540])
Best shuffled (secondary): h4_only / hgb: acc 0.6863, AUC 0.7532.
### big_up — best chronological: h1_h4 / logreg: acc 0.8800, AUC 0.6371 (test baseline 0.8793; AUC 95% CI [0.615, 0.660])
Best shuffled (secondary): h4_only / hgb: acc 0.8342, AUC 0.7982.
### big_down — best chronological: m15_only / hgb: acc 0.8625, AUC 0.5559 (test baseline 0.8625; AUC 95% CI [0.535, 0.577])
Best shuffled (secondary): h4_only / hgb: acc 0.8274, AUC 0.7928.

### dir24 chronological AUC by set (HGB / logreg)
- m15_only: HGB 0.4968 (acc 0.5058), logreg 0.4834 (acc 0.4953)
- h1_only: HGB 0.5093 (acc 0.5056), logreg 0.4737 (acc 0.4790)
- h4_only: HGB 0.4966 (acc 0.5006), logreg 0.4807 (acc 0.5047)
- m15_h1: HGB 0.5124 (acc 0.5070), logreg 0.4716 (acc 0.4769)
- m15_h4: HGB 0.5061 (acc 0.5111), logreg 0.4893 (acc 0.4911)
- h1_h4: HGB 0.5243 (acc 0.5142), logreg 0.4974 (acc 0.4958)
- all: HGB 0.5166 (acc 0.5173), logreg 0.4955 (acc 0.4976)

## Does any combined set beat h1-only? (chronological, dir24 AUC)
- m15_h1 HGB 0.5124 vs h1-only HGB 0.5093; logreg 0.4716 vs h1-only logreg 0.4737
- m15_h4 HGB 0.5061 vs h1-only HGB 0.5093; logreg 0.4893 vs h1-only logreg 0.4737
- h1_h4 HGB 0.5243 vs h1-only HGB 0.5093; logreg 0.4974 vs h1-only logreg 0.4737
- all HGB 0.5166 vs h1-only HGB 0.5093; logreg 0.4955 vs h1-only logreg 0.4737

Verdict: no — on dir24 the best chronological set is h1_h4 (hgb, AUC 0.5243), and every combined set sits within ~0.01–0.02 of h1-only, i.e. at chance (AUC ≈ 0.50). No combined set beats h1-only meaningfully out-of-sample on dir24.

## Secondary: shuffled 3×5-fold OOF (inflated — do not use as evidence)
- dir24 best shuffled: h4_only / hgb: acc 0.6863, AUC 0.7532 (baseline 0.5094)
- big_up best shuffled: h4_only / hgb: acc 0.8342, AUC 0.7982 (baseline 0.8191)
- big_down best shuffled: h4_only / hgb: acc 0.8274, AUC 0.7928 (baseline 0.8082)

## Overfit-gap ladder (best shuffled dir24 cell: h4_only / hgb)
- In-sample: acc 0.7284, AUC 0.8060
- Shuffled OOF: acc 0.6863, AUC 0.7532
- Chronological: acc 0.5006, AUC 0.4966
The shuffled number looked like a strong edge (AUC ~0.75); the chronological forward test removes it entirely (AUC ~0.50). The apparent h4 edge was leakage from near-duplicate rows, not signal.

## Big-move hit rates (dir24 model, predicted UP → P(ret24 ≥ +3%), predicted DOWN → P(ret24 ≤ −3%))
Unconditional base rates (full sample): P(≥+3%) 18.1%, P(≤−3%) 19.2%; (chronological test window: P(≥+3%) 12.1%, P(≤−3%) 13.7%).
Chronological (primary) — best pooled weighted hit rate per set:
- m15_only (logreg): pooled 13.6% (pred-UP hit 13.2% on n=1745, pred-DOWN hit 13.8% on n=3906)
- h1_only (logreg): pooled 13.7% (pred-UP hit 14.9% on n=2195, pred-DOWN hit 13.0% on n=3456)
- h4_only (logreg): pooled 13.9% (pred-UP hit 17.4% on n=1404, pred-DOWN hit 12.7% on n=4247)
- m15_h1 (logreg): pooled 13.8% (pred-UP hit 15.1% on n=2363, pred-DOWN hit 12.8% on n=3288)
- m15_h4 (hgb): pooled 13.9% (pred-UP hit 12.3% on n=2500, pred-DOWN hit 15.2% on n=3151)
- h1_h4 (logreg): pooled 14.5% (pred-UP hit 17.0% on n=1886, pred-DOWN hit 13.2% on n=3765)
- all (logreg): pooled 14.4% (pred-UP hit 16.8% on n=1964, pred-DOWN hit 13.1% on n=3687)
Shuffled OOF (secondary) hit rates are in results_sol.json under `big_move`.

## Feature importances (best SHUFFLED cell — read with caution)
Method: permutation_importance, model trained on first 70% chronological, scored on last 30%, scoring=roc_auc, n_repeats=5, random_state=0. Set h4_only / hgb; chronological-split test AUC 0.5156, acc 0.5095 (this is the same 70/30 split as the chronological check — the ~0.50 test AUC is consistent with the collapse above). Top 10 permutation importances (AUC drop):
- h4_vol_regime: 0.0138 ± 0.0038
- h4_pctb: 0.0115 ± 0.0054
- h4_mom6: 0.0039 ± 0.0020
- h4_atr_ratio: 0.0029 ± 0.0024
- h4_rsi14: 0.0018 ± 0.0029
- h4_ret1: 0.0014 ± 0.0004
- h4_dist_ma: 0.0005 ± 0.0012
- h4_vol_ratio: -0.0035 ± 0.0029
- h4_mom24: -0.0050 ± 0.0061

## Target-construction check (ETH-worker bug — verified NOT present here)
The ETH worker found that a bare pandas comparison (e.g. `close.shift(-24) > close`) silently turns NaN forward returns into False, keeping the last 24h with fabricated 'down' labels. In this build the comparison result is masked with `.where(ret24.notna())` and the frame is then `dropna`'d on features + targets, so all 24 unlabelled hours are removed, not labelled False. Verified directly on features_sol.csv.gz: 18,836 rows, first 2024-10-01 04:00 UTC, last 2026-11-24 23:00 UTC, 0 rows after 2026-11-24 23:00, 0 nulls in dir24/big_up/big_down/ret24. Row accounting: 19,584 grid rows − 724 warm-up rows (h4 vol_regime needs 180 4h bars) − 24 last-24h target rows = 18,836. No fabricated labels; no re-run needed.

## Data verification
- 15m: 78336 bars (expected 78336, missing 0), 2024-09-01 00:00:00+00:00 → 2026-11-25 23:45:00+00:00. Matches the brief exactly (78,336 / 19,584 / 4,896), no gaps.
- 1h: 19584 bars (expected 19584, missing 0), 2024-09-01 00:00:00+00:00 → 2026-11-25 23:00:00+00:00. Matches the brief exactly (78,336 / 19,584 / 4,896), no gaps.
- 4h: 4896 bars (expected 4896, missing 0), 2024-09-01 00:00:00+00:00 → 2026-11-25 20:00:00+00:00. Matches the brief exactly (78,336 / 19,584 / 4,896), no gaps.

Notes: features use rolling windows including the current bar; BB std is pandas ddof=1; RSI/ATR are Wilder-smoothed; TF features are asof-merged backward onto the 1h grid (a TF bar's features are available only from its close_time onward — bar close labelled as open_time + interval, i.e. ceil of Binance close_time 00:59:59.999 → 01:00:00). Timestamps: monthly zips are milliseconds, daily Nov-2026 zips are microseconds — converted per value (÷1e3 / ÷1e6). Single-threaded sklearn; pandas 3.1.1 in the gate venv.
