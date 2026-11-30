# Multi-timeframe ML: 15m / 1h / 4h on six coins — 2026-11-27

## Direct answer

**No usable 24h-direction edge on any coin or pooled, and multi-timeframe adds nothing over the best single timeframe.**
Pooled chronological dir24 best is h1+h4/HGB at AUC 0.548 [0.542, 0.554],
accuracy 0.538 vs a 0.504 baseline — barely above a coin flip.
Per-coin best dir24 AUCs run 0.518–0.552. PEPE is not more predictable than the majors; it is only more volatile.
The sole surviving signal is downside *ranking* on BTC/BNB (big_down LogReg AUC 0.656 / 0.696) — ranking only,
accuracy at baseline, and it does not beat base on hit rate. It is a follow-up candidate, not a trade.

The shuffled-CV numbers that look like a real edge (h4/HGB dir24 AUC 0.75–0.78) are leakage, not signal:
rows t and t+1 share 23/24h of the forward window and 4h features are constant over 4h blocks,
so random folds put near-duplicates across the train/test boundary. Every shuffled "edge" in this report
collapses to AUC 0.50–0.55 on the chronological forward check. This is the same overfit mechanism as the
ML-150 finding (gradient boosting 90.0% in-sample → 57.3% out-of-sample), one level deeper: the overfit
is in the validation design, not the fitting.

## Phase 1 — download manifest

Binance vision klines zips (`data.binance.vision`; the `-api` host 404s on klines zips).
Window 2024-09-01 → 2026-11-25 for every coin and interval. Raw zips saved in the existing
convention (`{SYMBOL}-{interval}-{YYYY-MM}.zip` monthly + `{SYMBOL}-{interval}-{YYYY-MM-DD}.zip` daily).

| coin | 15m bars | 1h bars | 4h bars | first | last | gaps | corrupt | 404s |
|---|---|---|---|---|---|---|---|---|
| PEPE (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| SOL (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| LINK (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| BTC (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| ETH (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| BNB (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |

\* BTC/ETH/BNB 15m and 1h already existed durably and were re-verified from the raw zips by the per-coin
workers (1h starts 2024-09-01, not 2024-09-16 as the earlier research window suggested).
Majors' 4h bars were spot-checked 5/5 consistent with their constituent 1h bars.
New candles downloaded: PEPE+SOL+LINK 3 × 102,816 = 308,448 (of which 15m = 235,008 ≈ the ~240k asked for)
plus majors 4h 3 × 4,896 = 14,688 — **323,136 new bars in total**.
Only 404s anywhere are the Nov 26–27 daily zips (Binance publishes a daily zip only after the UTC day closes).
Manifests: `research/data/pepe_manifest.json`, `sol_manifest.json`, `link_manifest.json`, `majors4h_manifest.json`.
Per-coin quirks: PEPE's frame lacks 43 hourly rows 2026-08-16 07:00 → 2026-08-19 10:00 (its `m15_vol_regime`
had 173 infinite values where median |return| = 0 over a flat stretch — set to NaN and dropped with warm-up rows).
Monthly zips store ms timestamps, Nov-2026 daily zips store µs (÷1e6 when ≥1e14).

## Phase 2 — features (fixed list, same for every coin and timeframe)

Built on a 1h-aligned grid, using ONLY completed bars as of each timestamp (a 4h bar counts only after it closes;
features computed on each timeframe's own bars, indexed by bar close_time, then asof-merged backward onto the 1h grid).
Nine features per timeframe (27 in the full set):

| # | feature | definition |
|---|---|---|
| 1 | mom6 | close / close.shift(6) − 1 (6 bars of that timeframe) |
| 2 | mom24 | close / close.shift(24) − 1 |
| 3 | rsi14 | Wilder RSI(14) on closes |
| 4 | pctb | Bollinger %B, 20-period, 2σ |
| 5 | atr_ratio | (ATR(14)/close) ÷ median(ATR(14)/close, last 30 bars) |
| 6 | dist_ma | (close − SMA(50)) / SMA(50) |
| 7 | vol_ratio | volume ÷ median(volume, last 30 bars) |
| 8 | vol_regime | mean \|return\| last 24 bars ÷ median \|return\| last 180 bars |
| 9 | ret1 | close / close.shift(1) − 1 |

Column names: `m15_*`, `h1_*`, `h4_*`. Seven feature sets per coin: (a) 15m, (b) 1h, (c) 4h,
(d) 15m+1h, (e) 15m+4h, (f) 1h+4h, (g) all three — 42 trainings per coin (7 sets × 2 models × 3 targets).

Targets at each 1h timestamp t (close = 1h close at t, forward 24h):
- **dir24** (primary): 1 if close[t+24h] > close[t], else 0.
- **big_up**: 1 if close[t+24h]/close[t]−1 ≥ +3%, else 0.
- **big_down**: 1 if close[t+24h]/close[t]−1 ≤ −3%, else 0.

Common window after warm-up and alignment: **18,793 rows, 2024-10-01 04:00:00+00:00 → 2026-11-24 23:00:00+00:00 UTC
(785 distinct days)**. Per-coin effective n ≈ 18,836 rows each; pooled n = 112,758 rows
(train 78,930 / test 33,828). Effective independent n is the day count, not the row count:
~785 days (~549 train / ~237 test), because the 24h forward windows overlap — the same
effective-n correction as the combo-30 batch.

## Phase 3 — ML protocol

- Models: regularized LogisticRegression (C=1.0, StandardScaler) + HistGradientBoostingClassifier
  (max_depth=3, max_iter=200, learning_rate=0.1).
- **PRIMARY: chronological forward check** — train first 70% of the timeline, test last 30%
  (test window 2026-04-02 → 2026-11-24). Reported below.
- SECONDARY: shuffled 5-fold OOF (labelled inflated everywhere; kept only to show the leakage).
- Per-coin workers also ran shuffled 5-fold CV × 3 seeds; the pooling worker recomputed everything
  with ONE uniform script (fixed random_state=0) so the headline table is apples-to-apples.
  Cross-check of 234 chronological cells vs the workers: mean |ΔAUC| 0.004–0.010 per coin,
  no LogReg cell off by >0.021. Larger divergences are all HGB — a probe showed unset random_state
  (auto early stopping) swings one fixed cell 0.486–0.540 AUC across 8 seeds, so the workers'
  "±0.001–0.01 jitter" notes understate it (true band ~±0.02–0.03 on weak big-move cells).
  No worker conclusion changes.
- In-sample numbers appear ONLY in the overfit-gap section, never as evidence.

## Phase 3 — results

### Best cell per coin and pooled (chronological, uniform recompute)

| coin | dir24 best (acc / AUC) | big_up best (acc / AUC) | big_down best (acc / AUC) |
|---|---|---|---|
| PEPE | all|hgb 0.531 / 0.537 (base 0.535) | h4|hgb 0.800 / 0.569 (base 0.818) | m15|hgb 0.806 / 0.593 (base 0.806) |
| SOL | m15+h1|hgb 0.512 / 0.518 (base 0.510) | h1+h4|logreg 0.882 / 0.638 (base 0.882) | m15|hgb 0.862 / 0.561 (base 0.862) |
| LINK | h4|hgb 0.540 / 0.552 (base 0.506) | h4|logreg 0.857 / 0.564 (base 0.857) | h1+h4|hgb 0.840 / 0.596 (base 0.849) |
| BTC | m15|hgb 0.530 / 0.549 (base 0.505) | m15|hgb 0.943 / 0.593 (base 0.943) | m15+h4|logreg 0.942 / 0.656 (base 0.942) |
| ETH | all|logreg 0.537 / 0.547 (base 0.502) | all|logreg 0.915 / 0.614 (base 0.913) | m15|hgb 0.892 / 0.575 (base 0.892) |
| BNB | h4|logreg 0.536 / 0.538 (base 0.521) | h1|logreg 0.949 / 0.656 (base 0.949) | h4|logreg 0.935 / 0.695 (base 0.935) |
| **POOLED** | h1+h4|hgb 0.538 / 0.548 (base 0.504) | m15+h1|hgb 0.893 / 0.644 (base 0.893) | m15|hgb 0.881 / 0.663 (base 0.881) |

Best = highest AUC within that target. Pooled test n = 33,828 rows; per-coin test n = 5,638 rows.

### next-24h direction — chronological (primary), AUC / accuracy

| set \| model | PEPE | SOL | LINK | BTC | ETH | BNB |
|---|---|---|---|---|---|---|
| 15m \| LogReg | 0.503 / 0.536 | 0.480 / 0.496 | 0.475 / 0.495 | 0.511 / 0.508 | 0.539 / 0.522 | 0.499 / 0.521 |
| 15m \| HGB | 0.500 / 0.532 | 0.506 / 0.507 | 0.504 / 0.509 | 0.549 / 0.530 | 0.540 / 0.527 | 0.502 / 0.523 |
| 1h \| LogReg | 0.488 / 0.522 | 0.470 / 0.480 | 0.477 / 0.494 | 0.473 / 0.483 | 0.522 / 0.513 | 0.538 / 0.533 |
| 1h \| HGB | 0.522 / 0.523 | 0.518 / 0.510 | 0.503 / 0.510 | 0.497 / 0.493 | 0.519 / 0.514 | 0.511 / 0.515 |
| 4h \| LogReg | 0.520 / 0.537 | 0.477 / 0.502 | 0.536 / 0.507 | 0.498 / 0.491 | 0.540 / 0.537 | 0.538 / 0.536 |
| 4h \| HGB | 0.528 / 0.550 | 0.499 / 0.504 | 0.552 / 0.540 | 0.522 / 0.512 | 0.532 / 0.526 | 0.521 / 0.522 |
| 15m+1h \| LogReg | 0.483 / 0.508 | 0.468 / 0.475 | 0.469 / 0.487 | 0.475 / 0.491 | 0.519 / 0.509 | 0.536 / 0.536 |
| 15m+1h \| HGB | 0.517 / 0.526 | 0.518 / 0.512 | 0.506 / 0.512 | 0.502 / 0.498 | 0.525 / 0.510 | 0.509 / 0.519 |
| 15m+4h \| LogReg | 0.517 / 0.530 | 0.487 / 0.492 | 0.506 / 0.515 | 0.516 / 0.522 | 0.543 / 0.528 | 0.533 / 0.530 |
| 15m+4h \| HGB | 0.527 / 0.540 | 0.497 / 0.493 | 0.538 / 0.536 | 0.521 / 0.513 | 0.547 / 0.532 | 0.526 / 0.525 |
| 1h+4h \| LogReg | 0.533 / 0.537 | 0.495 / 0.496 | 0.506 / 0.507 | 0.494 / 0.499 | 0.547 / 0.537 | 0.533 / 0.545 |
| 1h+4h \| HGB | 0.534 / 0.529 | 0.508 / 0.511 | 0.546 / 0.529 | 0.523 / 0.519 | 0.520 / 0.517 | 0.515 / 0.509 |
| all three \| LogReg | 0.528 / 0.527 | 0.493 / 0.496 | 0.496 / 0.504 | 0.503 / 0.508 | 0.547 / 0.537 | 0.535 / 0.542 |
| all three \| HGB | 0.537 / 0.531 | 0.511 / 0.512 | 0.538 / 0.535 | 0.529 / 0.523 | 0.528 / 0.520 | 0.527 / 0.520 |
| majority baseline (acc) | 0.535 | 0.510 | 0.506 | 0.505 | 0.502 | 0.521 |

Test n per coin: 5,638 rows. Majority baseline is the accuracy of always predicting the majority class in the test window.

### big up (24h return >= +3%) — chronological (primary), AUC / accuracy

| set \| model | PEPE | SOL | LINK | BTC | ETH | BNB |
|---|---|---|---|---|---|---|
| 15m \| LogReg | 0.529 / 0.818 | 0.525 / 0.882 | 0.502 / 0.857 | 0.569 / 0.943 | 0.565 / 0.913 | 0.527 / 0.949 |
| 15m \| HGB | 0.525 / 0.815 | 0.555 / 0.882 | 0.524 / 0.857 | 0.593 / 0.943 | 0.594 / 0.913 | 0.564 / 0.949 |
| 1h \| LogReg | 0.527 / 0.818 | 0.596 / 0.882 | 0.527 / 0.857 | 0.535 / 0.943 | 0.565 / 0.913 | 0.656 / 0.949 |
| 1h \| HGB | 0.532 / 0.815 | 0.578 / 0.882 | 0.505 / 0.853 | 0.500 / 0.941 | 0.612 / 0.915 | 0.535 / 0.949 |
| 4h \| LogReg | 0.535 / 0.819 | 0.595 / 0.882 | 0.564 / 0.857 | 0.498 / 0.943 | 0.569 / 0.915 | 0.524 / 0.949 |
| 4h \| HGB | 0.569 / 0.800 | 0.525 / 0.868 | 0.549 / 0.847 | 0.540 / 0.936 | 0.534 / 0.907 | 0.519 / 0.949 |
| 15m+1h \| LogReg | 0.519 / 0.818 | 0.591 / 0.882 | 0.518 / 0.857 | 0.546 / 0.942 | 0.574 / 0.913 | 0.634 / 0.949 |
| 15m+1h \| HGB | 0.533 / 0.813 | 0.589 / 0.882 | 0.517 / 0.855 | 0.513 / 0.943 | 0.591 / 0.912 | 0.548 / 0.949 |
| 15m+4h \| LogReg | 0.526 / 0.820 | 0.584 / 0.882 | 0.553 / 0.857 | 0.544 / 0.943 | 0.567 / 0.916 | 0.539 / 0.949 |
| 15m+4h \| HGB | 0.550 / 0.801 | 0.512 / 0.870 | 0.547 / 0.850 | 0.550 / 0.936 | 0.559 / 0.911 | 0.490 / 0.949 |
| 1h+4h \| LogReg | 0.561 / 0.820 | 0.638 / 0.882 | 0.513 / 0.857 | 0.512 / 0.942 | 0.612 / 0.915 | 0.583 / 0.949 |
| 1h+4h \| HGB | 0.561 / 0.803 | 0.547 / 0.871 | 0.531 / 0.853 | 0.527 / 0.937 | 0.577 / 0.913 | 0.499 / 0.948 |
| all three \| LogReg | 0.541 / 0.820 | 0.623 / 0.882 | 0.509 / 0.857 | 0.535 / 0.943 | 0.614 / 0.915 | 0.577 / 0.949 |
| all three \| HGB | 0.550 / 0.801 | 0.548 / 0.877 | 0.535 / 0.852 | 0.531 / 0.938 | 0.588 / 0.910 | 0.492 / 0.948 |
| majority baseline (acc) | 0.818 | 0.882 | 0.857 | 0.943 | 0.913 | 0.949 |

Test n per coin: 5,638 rows. Majority baseline is the accuracy of always predicting the majority class in the test window.

### big down (24h return <= -3%) — chronological (primary), AUC / accuracy

| set \| model | PEPE | SOL | LINK | BTC | ETH | BNB |
|---|---|---|---|---|---|---|
| 15m \| LogReg | 0.576 / 0.805 | 0.489 / 0.862 | 0.514 / 0.849 | 0.594 / 0.942 | 0.532 / 0.892 | 0.554 / 0.935 |
| 15m \| HGB | 0.593 / 0.806 | 0.561 / 0.862 | 0.591 / 0.849 | 0.624 / 0.942 | 0.575 / 0.892 | 0.650 / 0.935 |
| 1h \| LogReg | 0.520 / 0.806 | 0.475 / 0.862 | 0.513 / 0.849 | 0.606 / 0.942 | 0.543 / 0.892 | 0.612 / 0.935 |
| 1h \| HGB | 0.556 / 0.797 | 0.498 / 0.858 | 0.533 / 0.841 | 0.613 / 0.942 | 0.546 / 0.888 | 0.601 / 0.935 |
| 4h \| LogReg | 0.536 / 0.803 | 0.517 / 0.862 | 0.503 / 0.849 | 0.642 / 0.942 | 0.519 / 0.892 | 0.695 / 0.935 |
| 4h \| HGB | 0.512 / 0.770 | 0.540 / 0.850 | 0.589 / 0.842 | 0.569 / 0.931 | 0.544 / 0.887 | 0.549 / 0.929 |
| 15m+1h \| LogReg | 0.540 / 0.805 | 0.472 / 0.862 | 0.499 / 0.849 | 0.617 / 0.942 | 0.553 / 0.891 | 0.613 / 0.935 |
| 15m+1h \| HGB | 0.573 / 0.794 | 0.528 / 0.860 | 0.548 / 0.841 | 0.614 / 0.941 | 0.561 / 0.888 | 0.622 / 0.936 |
| 15m+4h \| LogReg | 0.552 / 0.802 | 0.501 / 0.862 | 0.498 / 0.849 | 0.656 / 0.942 | 0.521 / 0.890 | 0.687 / 0.935 |
| 15m+4h \| HGB | 0.541 / 0.775 | 0.553 / 0.850 | 0.595 / 0.844 | 0.575 / 0.935 | 0.547 / 0.887 | 0.543 / 0.933 |
| 1h+4h \| LogReg | 0.538 / 0.804 | 0.490 / 0.862 | 0.519 / 0.850 | 0.638 / 0.942 | 0.515 / 0.887 | 0.693 / 0.935 |
| 1h+4h \| HGB | 0.539 / 0.770 | 0.533 / 0.843 | 0.596 / 0.840 | 0.589 / 0.940 | 0.568 / 0.886 | 0.579 / 0.930 |
| all three \| LogReg | 0.553 / 0.799 | 0.488 / 0.862 | 0.515 / 0.850 | 0.643 / 0.942 | 0.516 / 0.887 | 0.691 / 0.935 |
| all three \| HGB | 0.563 / 0.770 | 0.559 / 0.846 | 0.589 / 0.839 | 0.593 / 0.939 | 0.559 / 0.886 | 0.596 / 0.932 |
| majority baseline (acc) | 0.806 | 0.862 | 0.849 | 0.942 | 0.892 | 0.935 |

Test n per coin: 5,638 rows. Majority baseline is the accuracy of always predicting the majority class in the test window.

### Shuffled vs chronological — the leakage demonstration (dir24, best shuffled cell per coin)

| coin | best shuffled cell | shuffled AUC | chronological AUC (same cell) | in-sample AUC |
|---|---|---|---|---|
| PEPE | h4|hgb | 0.749 | 0.528 | — |
| SOL | h4|hgb | 0.752 | 0.499 | — |
| LINK | h4|hgb | 0.769 | 0.552 | — |
| BTC | h4|hgb | 0.752 | 0.522 | — |
| ETH | h1+h4|hgb | 0.748 | 0.520 | — |
| BNB | h1+h4|hgb | 0.753 | 0.515 | — |

In-sample AUC is the model fit on the training window and scored on the same window. Where the per-coin JSONs did not record it in a uniform key, the cell shows —; the overfit-gap chains quoted in the text below come from the workers' summaries.

Overfit-gap chains (AUC, in-sample → shuffled OOF → chronological), from the per-coin workers:
- PEPE h4/dir24/HGB: 0.827 → 0.747 → 0.535. LINK h4/dir24/HGB: 0.845 → 0.778 → 0.539.
- BTC h4/dir24/HGB: 0.836 → 0.747 → 0.497; all/dir24/HGB: 0.857 → 0.736 → 0.524.
- ETH h1+h4/dir24/HGB: 0.811 → 0.750 → 0.524. BNB h4/dir24/HGB: 0.799 → 0.749 → 0.523.
- SOL h4/dir24/HGB: 0.806 → 0.753 → 0.497. A lagged-4h check on ETH (+1h shift, shuffled AUC still 0.749)
  proves the inflation is overlap + slow features, not lookahead at the bar boundary.
  The in-sample→shuffled gap is small (≤0.05); the distortion is shuffled→chronological.

### The four answers

**(i) Does any feature set beat the 1h-only baseline out-of-sample for that coin?**
No, meaningfully. Chronological dir24 gaps (best combined minus h1-only best): LINK +0.043, BTC +0.033,
ETH +0.025, PEPE +0.015, SOL +0.001, BNB −0.001; pooled +0.029. But best absolute dir24 AUCs are only
0.518–0.552, and the gaps come from h1-only sitting at or below chance (pooled h1-only HGB 0.520,
LogReg 0.502), not from combined sets succeeding.

**(ii) Does multi-timeframe beat the best single timeframe?**
No. Best combined minus best single on dir24: PEPE +0.009, SOL +0.001, LINK −0.006, BTC −0.020,
ETH +0.007, BNB −0.002, pooled +0.009 (≤+0.017 on any target). All noise. On big_up/big_down the same:
pooled combined-vs-single +0.017 / −0.010.

**(iii) Does PEPE behave differently?**
No — it is not more predictable. PEPE dir24 best 0.537 ranks 5th of 6; big_up 0.569 and big_down 0.593
are mid/low; its best sets are HGB-led like the majors. Only its volatility differs: big_up base rate
22.0% and big_down 26.0%, vs BTC 7.8% / 7.1% (SOL 18.1% / 19.2%, LINK 19.9% / 20.7%,
ETH 14.3% / 15.1%, BNB 8.5% / 8.7%). A meme coin moves bigger, not more predictably.

**(iv) Pooled across coins, same three questions?**
Same answers. Pooled dir24 best 0.548 (h1+h4/HGB, acc 0.538 vs 0.504 baseline); combined beats h1-only
only because h1-only is at chance (+0.029); combined vs best single +0.009; no PEPE-like subgroup edge
(pooled model's within-coin dir24 AUCs 0.515–0.586).

### Big_down reconciliation — the one surviving signal, and its limit

Per-coin LogReg big_down chronological AUC: BTC **0.656** [0.623, 0.689], BNB **0.696** [0.664, 0.726]
(deterministic, CIs far above 0.5; all 7 BTC LogReg cells 0.594–0.656) vs 0.517–0.576 on the other four coins
and pooled LogReg 0.559. It is real but coin-specific and ranking-only: accuracy sits exactly at baseline
in every big-move cell (the models predict the majority class almost always at the 0.5 threshold).
The pooled HGB big_down AUC of 0.663 is NOT that signal — a no-feature coin-base-rate-only predictor already
scores 0.629 pooled, and the pooled HGB model's mean within-coin AUC is 0.622 (~0.04 is composition from
PEPE's 26% vs BTC's 7% down-rates). And it does not beat base on hit rate: best pooled lift is +1.17pp
(12.44% vs 11.27% blended base). Per-coin chronological hit rates are likewise flat
(SOL best pooled 14.5% vs test bases 12.1%/13.7%; ETH 0.100–0.109 vs ~0.098; BTC 5.3–5.9% vs 5.8–6.0%).
Follow-up candidate, not a trade.

### Feature importances (best cell per coin — all from near-chance models, so "least useless", not signal)

- PEPE (h4/HGB dir24, chrono-split permutation): h4_vol_regime (+0.0265), h4_dist_ma (+0.0155), h4_vol_ratio (+0.0055).
- SOL (h4/HGB dir24, same method): h4_vol_regime (0.0138), h4_pctb (0.0115), h4_mom6 (0.0039).
- LINK (h4/HGB dir24): h4_mom24 (0.0231), h4_dist_ma (0.0210), h4_atr_ratio (0.0197).
- BTC (h4/HGB dir24): h4_vol_regime (0.0367), h4_vol_ratio (0.0042), h4_mom24 (0.0016).
- ETH (h1+h4/HGB dir24): h4_atr_ratio (0.0203), h1_pctb (0.0121), h1_atr_ratio (0.0112).
- BNB (h4/LogReg dir24 — the only importance set computed on the chronological-best cell):
  h4_dist_ma (+0.0472), h4_pctb (+0.0445), h4_atr_ratio (+0.0086). Distance from 4h SMA-50 and
  Bollinger %B carry nearly all of the small forward signal; momentum/RSI contribute nothing or hurt.

Pattern: 4h features dominate every coin's importance list (vol regime, distance from MA, %B, ATR ratio,
mom24) — the slow timeframe carries whatever weak structure exists, and the 15m features are near-zero everywhere.
But every importance set comes from a model at AUC 0.50–0.56 forward, so these rank weak structure, not an edge.

## Verification notes and honest limits

- **Label-bug audit (pooling worker):** LINK and BTC feature files end with 24 fabricated rows
  (LINK ends 2026-11-25 23:00, BTC 2026-11-26 00:00; ret24=NaN with all three labels forced 0) —
  and both workers' summaries wrongly claim a clean frame. ETH and BNB were found and fixed by their workers;
  SOL was clean; PEPE is clean (ends 2026-11-25 00:00 with genuine ret24 +0.0087; its missing 43 rows are the
  vol_regime NaN drops, not the label bug). Effect size: 24/18,850 = 0.13% of rows, 0.42% of the chrono test
  window, <0.005 AUC — small, but the summaries are wrong and the uniform recompute (which drops NaN ret24)
  is the authoritative table. The pooling worker's verification is in `pooled/verification.json`.
- **HGB jitter:** unset random_state (auto early stopping) swings one fixed cell 0.486–0.540 AUC across 8 seeds.
  All HGB numbers in this report carry ~±0.02–0.03 of seed noise on weak cells; LogReg is deterministic and
  cross-checks within 0.021 everywhere. The uniform recompute fixes random_state=0.
- **Spot klines vs perps:** all data is Binance SPOT klines, not perpetuals (funding/OI absent by construction);
  the scanner trades perps, so transfer is approximate. Funding-neutral throughout.
- **Majors + PEPE/SOL/LINK only:** six coins, all top-liquidity; the live scanner's setups come mostly from
  smaller alts, which are not in this data.
- **24h-target effective n:** ~18,800 hourly rows per coin, but only ~785 independent days — the CIs above
  already reflect the row count, so the true uncertainty on slow-moving effects is wider than a naive read.
- **One chronological split, not walk-forward:** the primary result is a single 70/30 split
  (test window Apr–Nov 2026, a quieter regime: holdout big-move base rates run lower than pooled).
  A rolling walk-forward would be the next robustness step if any cell had looked promising; none did.
- **No scanner changes proposed or made.** The scanner's own ML (ens-xgb+lgb+logreg on 1h) sits inside
  the tested space (h1-only) and shares its fate: ~0.52–0.55 forward AUC.

## Files

- This report: `research/ml-multitimeframe-2026-11-27.md`
- Per-coin: `research/ml-multitimeframe/{pepe,sol,link,btc,eth,bnb}/features_{coin}.csv.gz`,
  `results_{coin}.json`, `summary_{coin}.md` + training scripts
- Pooled: `research/ml-multitimeframe/pooled/pooled_results.json` (full 252-cell chrono + shuffled tables,
  verification, cross-check), `pooled_summary.md`, scripts (`verify_files.py`, `recompute_uniform.py`,
  `crosscheck_and_diag.py`, `probe_bnb_hgb_jitter.py`, `build_outputs.py`)
- Data: `research/data/{pepe,sol,link}_klines{15,1h,4h}/`, `{btc,eth,bnb}_klines4h/`,
  manifests `pepe_manifest.json`, `sol_manifest.json`, `link_manifest.json`, `majors4h_manifest.json`
