# Flores Campins harness on our scanner ensemble — 2026-11-27

**Method:** Flores Campins (2026), "Does Algorithmic Directional Trading in
Cryptocurrencies Survive Transaction Costs?" — purged/embargoed walk-forward
(López de Prado) + Deflated Sharpe Ratio (Bailey & López de Prado 2014).
Applied to OUR scanner's ML ensemble, exactly as it ships in
`gate_scan.py::ml_direction`. MEASUREMENT ONLY — no scanner changes, no trading.

## Direct answer

**The ensemble fails the paper's bar, and it was already failing before purging.**
Purged out-of-sample AUC is **0.524–0.529** (naive walk-forward 0.526–0.530 —
purging costs 0.001–0.002, i.e. nothing), accuracy never beats the
majority-class baseline on any coin, and the Deflated Sharpe Ratio of the
strategy's net returns is **0.001 at N=50 trials, 0.000 at N≥200** — the same
0.0000 the paper reports. The fake edge in our numbers lives in shuffled CV
(AUC 0.609) and in-sample fits, not in the walk-forward — which means the
scanner's own walk-forward reporting was already mostly honest, and the model
itself is simply at chance. **Verdict: not believable as a directional signal.
The harness now becomes the gate every future model (#2 multi-timeframe
pipeline, #3 HAR, anything else) must pass before it is believed.**

## Method (fixed definitions, written before running)

- **Data:** 1h Binance spot klines, BTC/ETH/BNB/PEPE/SOL/LINK, 2024-09-01 →
  2026-11-26 (19,584 bars/coin, zero gaps except PEPE's known 43 missing
  hourly rows 2026-08-16→19, handled by timestamp-based purge). Same zips as
  the multi-timeframe batch. Funding-neutral, spot not perps.
- **Features:** the scanner's exact 10 (`ml_direction`): RSI(14, simple-average
  method), ATR(14)/close, mom24, distance to 24h high/low, 5h return, volume
  ratio, 1h return, mom72, ATR regime ratio. Vectorized; verified **bit-identical**
  to `gate_scan.rsi()`/`atr()` (`verify_features.py`: max |dRSI| = 0, max
  |dATR| = 0 over 400 checked rows). Rows i in [72, n−25).
- **Target:** y = 1 if close[i+24] > close[i] (next-24h direction), ret24 kept
  for the strategy.
- **Ensemble:** exact scanner params — XGB (120 trees, depth 3, lr 0.08,
  subsample 0.9), LGBM (same), LogReg pipeline (StandardScaler, C=0.5,
  max_iter 500); soft vote = mean of P(y=1). One deviation: `random_state=0`
  fixed on XGB/LGBM for reproducibility (the scanner sets no seed).
- **Protocols** (expanding window, test = next 10% of rows):
  - **A — the scanner's own protocol:** folds at b = 0.60, 0.75, 0.90 (3 folds,
    246 test days). Direct apples-to-apples with the scanner's reported accuracy.
  - **B — 5-fold:** b = 0.50…0.90 (5 folds, 406 test days, 50% coverage).
    Basis for the strategy/DSR series.
- **Variants** (same folds, same ensemble, only the training mask differs):
  - `naive` — train = all rows before test start (the scanner's actual protocol).
  - `purge0` — PURGE only: drop train rows whose 24h label window [t, t+24h]
    overlaps the test label span [T_s, T_e+24h). Train rows are all t < T_s,
    so this drops t in (T_s−24h, T_s) — the 24 most recent train rows, whose
    labels use closes inside the test window.
  - `purge24` — purge + EMBARGO 24h: train rows must satisfy t ≤ T_s − 48h.
    Embargo length = one label horizon (López de Prado's rule of thumb).
  - `purge48` — purge + EMBARGO 48h (sensitivity): t ≤ T_s − 72h.
- **Protocol C (leakage demo only):** shuffled StratifiedKFold(5, seed 0) OOF
  on the full frame, same ensemble. Never used as evidence.
- **Metrics:** AUC + 500-bootstrap CI (seed 0, rank-based), accuracy + Wilson
  95% CI, majority-class baseline on the same test rows. Effective independent
  n is the day count, not the row count (rows share 23/24h of label window);
  bootstrap CIs on pooled rows are therefore optimistic — stated, not hidden.
- **Strategy/DSR:** from protocol B OOS predictions. Daily grid: the 00:00 UTC
  bar of each test day; position +1 if p>0.5 else −1, held 24h; coin daily
  return = pos × ret24. Portfolio = equal weight across coins with a prediction
  that day (require ≥4 of 6; T=405 days, one test day dropped for <4 coins).
  Net subtracts 0.15% per daily position (one round-trip per 24h hold); gross
  also reported. DSR per Bailey & López de Prado: Var(SR) =
  (1 − skew·SR + (kurt−1)/4·SR²)/(T−1); SR0(N) from the max of N standard
  normals with Euler–Mascheroni γ; DSR(N) = Φ((SR − SR0)/√Var).
  Trial counts N ∈ {1, 10, 50, 200, 1000}: N=10 = ensemble-config variants
  tested when the scanner was built; N=50 = central (incl. weight/feature
  searches and the ML-150 / combo / trigger batch variants that were candidate
  models); N=200 = broad (incl. all multitimeframe cells); N=1000 = upper bound.

## Results — walk-forward AUC / accuracy (pooled, 6 coins)

| protocol / variant | AUC [95% CI] | acc [95% CI] | baseline | n rows | test days |
|---|---|---|---|---|---|
| A / naive (scanner's own) | 0.530 [0.524, 0.536] | 0.514 [0.509, 0.519] | 0.546 | 35,064 | 246 |
| A / purge0 | 0.528 [0.522, 0.535] | 0.513 | 0.546 | 35,064 | 246 |
| A / purge24 | 0.529 [0.523, 0.535] | 0.517 | 0.546 | 35,064 | 246 |
| A / purge48 | 0.528 [0.522, 0.535] | 0.516 | 0.546 | 35,064 | 246 |
| B / naive | 0.526 [0.522, 0.531] | 0.517 | 0.520 | 58,440 | 406 |
| B / purge0 | 0.525 [0.521, 0.530] | 0.517 | 0.520 | 58,440 | 406 |
| B / purge24 | **0.524 [0.520, 0.529]** | 0.517 | 0.520 | 58,440 | 406 |
| B / purge48 | 0.525 [0.521, 0.530] | 0.518 | 0.520 | 58,440 | 406 |
| C / shuffled (demo only) | **0.609 [0.606, 0.612]** | 0.575 | 0.501 | 116,928 | — |

Purging costs **0.001–0.002 AUC** in both protocols. The embargo length does
not matter (purge0 ≈ purge24 ≈ purge48). The purge removes **47 rows per fold**
(24 purge + 23 embargo, 0.3–0.5% of the 9,744–17,539 train rows) — the
walk-forward was already nearly clean, because only the boundary rows leak.

### Per-coin (protocol A, naive vs purge24)

| coin | A/naive AUC | A/naive acc / base | A/purge24 AUC | A/purge24 acc / base |
|---|---|---|---|---|
| BTC | 0.524 [0.510, 0.540] | 0.496 / 0.542 | 0.525 [0.511, 0.540] | 0.503 / 0.542 |
| ETH | 0.541 [0.525, 0.556] | 0.508 / 0.534 | 0.539 [0.523, 0.555] | 0.507 / 0.534 |
| BNB | 0.540 [0.528, 0.554] | 0.509 / 0.524 | 0.541 [0.528, 0.555] | 0.511 / 0.524 |
| PEPE | 0.513 [0.498, 0.527] | 0.538 / 0.572 | 0.510 [0.497, 0.525] | 0.537 / 0.572 |
| SOL | 0.509 [0.495, 0.523] | 0.506 / 0.548 | 0.507 [0.493, 0.522] | 0.511 / 0.548 |
| LINK | 0.525 [0.510, 0.540] | 0.525 / 0.552 | 0.525 [0.510, 0.540] | 0.532 / 0.552 |

Accuracy **never beats the majority baseline on any coin** in protocol A, naive
or purged. Best per-coin AUC is ETH 0.541 / BNB 0.540 — both within ~2 SE of
chance on 246 effective days. In protocol B the picture is the same (per-coin
AUC 0.498–0.547; LINK 0.498–0.499 is below chance).

### The leakage demonstration (protocol C)

Shuffled 5-fold CV on the same features, same ensemble, same target:
**pooled AUC 0.609, accuracy 0.575** (per coin 0.598–0.621, all above
baseline). That is **+0.083 AUC / +0.058 accuracy over the chronological
number** — the same mechanism as the multitimeframe batch's h4/HGB
0.75–0.78 shuffled → 0.50–0.55 chronological, at our ensemble's scale.
Every test row in shuffled CV has ~24 train neighbours sharing 23/24h of its
label window. This is the number a community bot quotes when it claims a high
win rate; it evaporates the moment the split respects time.

## Results — strategy returns and Deflated Sharpe (protocol B, T=405 days)

| series | mean/day | SR annualised | total return | skew / kurt |
|---|---|---|---|---|
| Portfolio, naive, gross | +0.081% | +0.804 | +28.91% | 0.12 / 10.97 |
| Portfolio, naive, **net 0.15%** | −0.069% | **−0.678** | **−29.79%** | 0.12 / 10.97 |
| Portfolio, purge24, gross | +0.075% | +0.731 | +25.25% | 0.04 / 10.95 |
| Portfolio, purge24, **net 0.15%** | −0.075% | **−0.739** | **−31.79%** | 0.04 / 10.95 |
| BTC-only, purge24, net | — | −0.532 | — | — |
| BTC-only, naive, net | — | −0.401 | — | — |

Fees eat the entire gross edge: gross Sharpe +0.73–0.80 becomes net −0.68–−0.74.
The returns are fat-tailed (kurtosis ~11), which the DSR variance formula
accounts for.

### Deflated Sharpe Ratio

| series | DSR N=1 | N=10 | N=50 | N=200 | N=1000 |
|---|---|---|---|---|---|
| Portfolio purge24, **net** | 0.219 | 0.009 | **0.001** | 0.000 | 0.000 |
| Portfolio naive, **net** | 0.239 | 0.011 | 0.001 | 0.000 | 0.000 |
| Portfolio purge24, gross | 0.779 | 0.210 | 0.066 | 0.023 | 0.006 |
| BTC-only purge24, net | — | — | 0.002 | — | — |

Read it plainly: net of costs, the probability this strategy is real is
**0.1% at the central trial count (N=50) and 0.0% at N≥200** — even with NO
multiple-testing correction (N=1) it is only 0.22, because the net Sharpe is
negative. And even GROSS (before fees), DSR is only 0.066 at N=50: a +0.73
annualised Sharpe over 405 days does not survive the number of strategies this
research program has tried. The paper's DSR 0.0000 reproduces exactly.

## Comparison with Flores Campins (2026)

| | paper | ours |
|---|---|---|
| Naive AUC | 0.710 (90-day) | 0.609 shuffled / 0.530 walk-forward |
| Purged AUC | 0.528 | 0.529 (A) / 0.524 (B) |
| DSR | 0.0000 | 0.001 (N=50) / 0.000 (N≥200), net |
| Costs | 0.20% round-trip | 0.15% round-trip |
| Ceiling claimed | OHLCV directional AUC ~0.53 | consistent: our purged AUC sits at 0.52–0.53 |

One difference matters: the paper's collapse (0.710 → 0.528) did **not**
reproduce in walk-forward form — our naive walk-forward was already 0.530, so
purging only cost 0.001–0.002. The collapse in our data lives between shuffled
CV (0.609) and chronological (0.526). In other words the paper's mechanism is
confirmed, but the scanner's own walk-forward reporting was already mostly
honest; what it honestly reports is a model at chance. The 57.3% walk-forward
accuracy from the v2 benchmark (Nov 2026-11-21, 5 contracts × 904 samples) is
not contradicted — it was a different, crash-week sample against a ~60%
baseline on some coins — but it does not generalise to the full 26-month
history, where accuracy sits below baseline.

## Verdict

- **Purged AUC 0.524–0.529, DSR ≈ 0.001 — the ensemble FAILS the review's
  pass bar (DSR > 0 and purged AUC > 0.53 net of costs).** It fails on both.
- Purging is not what kills it. It was already at chance under honest
  walk-forward; purging only confirms the number is real (not leakage).
- The fake edge lives in shuffled CV (+0.083 AUC) and in-sample fits — the
  two numbers most often quoted by community bots. Our harness now measures
  both, so they cannot fool us again.
- **Consequence (per the review's own rule): every new model must pass this
  same bar before it is believed** — next in line are #2 (MDPI multi-timeframe
  pipeline) and #3 (HAR-RV magnitude, where the target is volatility, not
  direction, so the pass bar is RMSE vs baselines, not AUC/DSR).
- Nothing in this result changes the live scanner's behaviour today: the
  scanner already gates ML weight on walk-forward accuracy ≥50% and caps
  confidence at 65 when ML is off. What changes is what we are allowed to
  believe about the ML component — it is a coin flip with extra steps, and
  the confidence score's ML third carries no verified signal.

## Limitations

- Spot klines, not perps; funding-neutral (no funding history in the test).
  The live scanner trades perps with funding — direction results should
  transfer (funding is small vs 24h moves), but this was not tested here.
- Six liquid coins only, ~785 days, one regime mix (Sep 2024–Nov 2026).
  Alts outside the top 6 are untested — live setups come mostly from alts.
- Strategy is a daily 00:00 UTC grid with ±1 positions and 0.15% per daily
  round-trip; the live scanner's tier/SL/TP structure is not replicated here.
  The DSR is about the ML direction signal, not the full scanner.
- Trial counts N are judgement calls (10/50/200/1000); the verdict holds at
  every N ≥ 10, and the net DSR is already 0.22 at N=1, so the conclusion
  does not hinge on the choice.
- Bootstrap CIs on pooled rows ignore cross-row correlation (overlapping
  label windows); the day-count CIs would be wider. Per-coin CIs already
  straddle 0.50 on most coins.
- PEPE's 43 missing hourly rows (Aug 2026) mean a few label windows span
  >24h of wall-clock time; effect is <0.3% of rows.

## Incidents (fixed during this run)

1. **Timestamp-unit bug (caught before any number was reported):** the first
   run crashed with "year 57979 out of range" — the loader's `norm_ts`
   returned milliseconds while `close_time` added 3600 as if seconds. Fixed
   to the multitimeframe batch's convention (epoch seconds: µs ÷ 1e6, ms ÷ 1e3);
   all 6 coins then load 19,584 bars, 2024-09-01 → 2026-11-26. No results
   from the crashed run were used.
2. **DSR degenerate at N=1 (caught in review of the output):** the Bailey–
   López de Prado max-statistic formula gives SR0 = −∞ at N=1 (Φ⁻¹(0)),
   which would have reported DSR = 1.0000 for a *negative*-Sharpe strategy.
   Fixed: N=1 uses SR0 = 0 (no selection bias with a single trial — the null
   mean). Corrected net DSR at N=1 is 0.219–0.239, consistent with the rest
   of the table. The formula is only meaningful for N ≥ 2.

## Files

- `~/workspace/gate-scanner/research/validation-harness/harness.py` — the harness
- `~/workspace/gate-scanner/research/validation-harness/verify_features.py` — feature-equivalence check vs gate_scan.py
- `~/workspace/gate-scanner/research/validation-harness/strategy.py` — daily strategy + DSR
- `~/workspace/gate-scanner/research/validation-harness/harness_results.json` — all AUC/accuracy tables
- `~/workspace/gate-scanner/research/validation-harness/strategy_dsr.json` — Sharpe/DSR tables
- `~/workspace/gate-scanner/research/validation-harness/oos_B_{naive,purge0,purge24,purge48}.npz` — protocol B OOS predictions
- `~/workspace/gate-scanner/research/validation-harness/harness_run.log` — run log (311 s)
