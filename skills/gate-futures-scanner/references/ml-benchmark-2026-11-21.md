# ML benchmark — 2026-11-21

Question: with GRU ruled out (no torch, ~660 MB RAM free, no pretrained
weights), which feasible CPU model gets closest to the truth for the
24h-ahead direction call?

Method: 5 contracts (BTC, ETH, HYPE, SKHYNIX, INTC), 1,000 hourly candles
each, 904 samples, 10 features (RSI, ATR%, mom24, mom72, 5h/1h returns,
distance to 24h high/low, volume ratio, ATR regime ratio). Target: sign of
the 24h-ahead return. 3-fold expanding walk-forward (train on first 60% /
75% / 90%, test on the next 10%). Script: `/tmp/bench_ml.py` (not kept in
the skill; numbers below are its output).

## Walk-forward accuracy (%)

| Contract | XGBoost | LightGBM | HistGB | LogReg | Ensemble (XGB+LGB+LogReg) | Majority baseline |
|---|---|---|---|---|---|---|
| BTC | 53.3 | 54.8 | 56.3 | 52.2 | 55.6 | 63.1 down |
| ETH | 61.9 | 60.7 | 61.5 | 53.3 | 60.7 | 62.8 down |
| HYPE | 73.3 | 71.5 | 70.4 | 70.4 | 73.3 | 60.2 down |
| SKHYNIX | 47.0 | 41.1 | 43.0 | 47.4 | 49.6 | 53.5 down |
| INTC | 44.4 | 45.9 | 45.6 | 53.7 | 47.4 | 59.1 down |
| **Mean** | **56.0** | **54.8** | **55.4** | **55.4** | **57.3** | |

## Conclusions (all measured, not claimed)

- The ensemble is best on average (57.3% vs 56.0% XGBoost alone) and the
  most stable across folds. The gain is small (+1.3pp). LogReg alone is
  unstable (BTC folds 40.0 / 31.1 / 85.6) and must never be used alone.
- Only HYPE beats its majority baseline. In the crash week the test folds
  are ~85% down days, so "always predict down" is a hard baseline to beat.
  The baseline is therefore reported, not used as the gate: the gate is
  accuracy >= 50% (better than a coin flip). Below 50% the ML weight is
  not applied and confidence caps at 65.
- The ceiling right now is signal/regime, not model family. No model is
  close to "truth": the two stock perps that were actionable under
  XGBoost-only (INTC 47.4%, SKHYNIX 49.6% ensemble) are below a coin flip
  on direction, so under the ensemble + gate they lose their ML weight
  and are no longer actionable.
- ML accuracy is unstable run to run for volatile names: SNDK scored
  73.7% in the v2 cascade and below 50% in the v3 cascade about an hour
  later, flipping it from actionable to not actionable with no change in
  the rules. Treat any single run's accuracy as a noisy snapshot.
- Cost: ensemble does 12 small fits per contract (~1.6s) vs 1 fit for
  XGBoost alone (~0.3s). A full 25-contract Tier 1 scan takes ~400-430s
  (v3: 404s) vs ~210s before. Acceptable within the cron budget.
