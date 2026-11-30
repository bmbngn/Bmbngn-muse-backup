# Blank-slate directional ML — 200 coins, 1000 days (M-BLANK)

**Date:** 2026-11-28 · **Worker:** M-BLANK · **Data:** Binance Vision klines only,
`~/workspace/gate-scanner/research/data/`, 200 coins, 2024-03-01–2026-11-27.
**Isolation:** fresh from the data alone. No prior ML/report `.md`/`.json` was read
(not the 100-coin blank-slate/informed reports, not the final report). Loader/feature
code was adapted from `blank-slate-ml-100coin/worker1_direction.py` (code only).
Harness rules follow `~/workspace/custom-skills/model_validation_harness/SKILL.md`.

## Verdict (read this first)

**No general, tradable directional edge from price/volume alone. The null stands.**

- Pooled out-of-sample AUCs sit at **0.51–0.54** on every timeframe and horizon.
  The 0.53 bar is cleared on *both* chronological splits in exactly one cell:
  **15m next-bar, LightGBM 0.554 (split A) / 0.538 (split B)** — and that cell is
  short-horizon mean reversion (the dumb rule "last bar down → next bar up" alone
  scores 0.533 / 0.530), **and it loses money at every confidence level net of
  0.15% fees**, even in its top confidence decile (hit 67.7%, net −0.094%/trade).
- The 24h-hold daily strategy (the harness DSR test) **fails decisively**:
  net Deflated Sharpe at 50 trials **0.088 (LogReg) / 0.080 (LightGBM)**,
  at 200 trials 0.033 / 0.029. Gross Sharpe looks nice (1.96 / 2.10 annualised);
  fees plus multiple-testing correction kill it.
- The eye-catching per-coin numbers (**BTTC AUC 0.88**) are **tick-grid /
  base-rate artefacts**: BTTC has 183 distinct closes in 96,192 15m bars and
  66% zero returns in the test window. Its hit rate (0.827) never beats
  always-predicting-down (base 0.831). There is no threshold edge to trade.
- The 3d LogReg AUC of 0.541 is **small-n noise**: it collapses to 0.491 on the
  verification split (n = 124 bars per coin in test).

Nothing here changes any live behaviour. The one real, replicable fact is
untradable at retail fees: **15-minute mean reversion exists, is stable across
calendar splits, and is too small to pay 0.15%.**

## Method

**Features (price/volume only, closed bars only, 10):** lagged log returns
ret1/ret4/ret12/ret24, RSI-14, log volume / rolling-24 median volume,
rolling-12 return std, taker-buy share, distance to rolling-12 high/low.
No funding, no external data. Every feature uses closes ≤ bar *i*; the target
uses bar *i+1* onward — no lookahead.

**Targets:** `y1` = sign of next 1-bar log return; `y24h` = sign of next 24h
log return (H bars: 15m = 96, 1h = 24, 4h = 6, 12h = 2, 1d = 1, 3d = 1).
Note: at 1d, `y24h` ≡ `y1`; at 3d, `y24h` is actually the next **3-day**
return (H = 1 bar), not 24h.

**Splits (chronological only, per coin):** A = train first 60% / test last 40%;
B = train first 40% / test 40–70% (verification split). **Purge + embargo:**
train ends (horizon + 48h) bars before test starts. Never shuffled.

**Models:** per-coin LogisticRegression (split A); pooled LogisticRegression +
pooled LightGBM (splits A + B); pooled XGBoost on 1h split A only; rules
MOM4 (ret4 > 0), REV1 (ret1 < 0), RSI (rsi < 50). Seed 42.

**Fees:** 0.15% round-trip per held position. "Net" in the main table is
position × next-24h log return − 0.15% (for `y1` that is a **24h hold of a
1-bar signal**, with overlapping holds — see caveats; the clean 1-bar economics
are in follow-up 2).

**DSR:** daily 00:00 UTC grid from the 1h split-A pooled models, ±1 held 24h,
equal weight across coins (median 169/day, min 4), net 0.15%/day; Bailey &
Lopez de Prado DSR, null Sharpe 0, trial counts 1/10/50/200/1000.

**Bar:** pooled purged AUC > 0.53 **and** DSR > 0, with n ≥ 100 per cell.

## Results — pooled (split A headline, split B verification)

Test spans ≈ 400 days on every timeframe (effective n is days, not rows —
see caveats). `hit` is accuracy at p > 0.5; `base` is the majority-class rate
in the same test rows. `net` is mean net % per 24h-held trade.

### y1 — next-bar direction

| TF | Model | AUC A | 95% CI (A) | hit A / base | AUC B | n test (A) |
|---|---|---|---|---|---|---|
| 15m | LogReg | 0.536 | [0.526, 0.538] | 0.567 / 0.568 | 0.529 | 6,388,320 |
| 15m | **LightGBM** | **0.554** | [0.544, 0.555] | 0.567 / 0.568 | **0.538** | 6,388,320 |
| 15m | RULE_REV1 | 0.533 | — | 0.539 / 0.568 | 0.530 | 6,388,320 |
| 15m | RULE_MOM4 | 0.474 | — | 0.493 / 0.568 | 0.477 | 6,388,320 |
| 1h | LogReg | 0.532 | [0.525, 0.538] | 0.546 / 0.544 | 0.525 | 1,595,654 |
| 1h | LightGBM | 0.536 | [0.527, 0.539] | 0.545 / 0.544 | 0.529 | 1,595,654 |
| 1h | XGBoost | 0.536 | [0.529, 0.541] | 0.546 / 0.544 | — | 1,595,654 |
| 1h | RULE_REV1 | 0.527 | — | 0.525 / 0.544 | 0.523 | 1,595,654 |
| 4h | LogReg | 0.528 | [0.522, 0.534] | 0.542 / 0.537 | 0.516 | 397,533 |
| 4h | LightGBM | 0.518 | [0.510, 0.522] | 0.530 / 0.537 | 0.518 | 397,533 |
| 12h | LogReg | 0.520 | [0.515, 0.527] | 0.534 / 0.548 | 0.523 | 131,088 |
| 12h | LightGBM | 0.519 | [0.508, 0.522] | 0.529 / 0.548 | 0.528 | 131,088 |
| 1d | LogReg | 0.514 | [0.507, 0.519] | 0.534 / 0.552 | 0.525 | 63,634 |
| 1d | LightGBM | 0.514 | [0.507, 0.519] | 0.521 / 0.552 | 0.531 | 63,634 |
| 3d | LogReg | 0.541 | [0.531, 0.551] | 0.538 / 0.559 | **0.491** | 15,622 |
| 3d | LightGBM | 0.524 | [0.517, 0.532] | 0.526 / 0.559 | 0.489 | 15,622 |
| 3d | RULE_REV1 | 0.551 | — | 0.534 / 0.559 | 0.539 | 15,622 |

### y24h — next-24h direction

| TF | Model | AUC A | 95% CI (A) | hit A / base | AUC B | net %/trade (A) |
|---|---|---|---|---|---|---|
| 15m | LogReg | 0.516 | [0.509, 0.521] | 0.547 / 0.547 | 0.504 | +0.090 |
| 15m | LightGBM | 0.516 | [0.512, 0.524] | 0.545 / 0.547 | 0.513 | +0.080 |
| 1h | LogReg | 0.521 | [0.511, 0.523] | 0.549 / 0.547 | 0.506 | +0.108 |
| 1h | LightGBM | 0.526 | [0.515, 0.528] | 0.543 / 0.547 | 0.519 | +0.073 |
| 1h | XGBoost | 0.526 | [0.517, 0.529] | 0.546 / 0.547 | — | +0.096 |
| 1h | RULE_RSI | 0.529 | — | 0.518 / 0.547 | 0.519 | −0.121 |
| 4h | LogReg | 0.533 | [0.530, 0.543] | 0.552 / 0.546 | 0.518 | +0.126 |
| 4h | LightGBM | 0.526 | [0.518, 0.530] | 0.540 / 0.546 | 0.513 | +0.088 |
| 12h | LogReg | 0.530 | [0.521, 0.533] | 0.545 / 0.552 | 0.514 | +0.028 |
| 12h | LightGBM | 0.526 | [0.518, 0.532] | 0.536 / 0.552 | 0.518 | +0.070 |
| 1d | = y1 (H = 1) | 0.514 | [0.507, 0.519] | 0.534 / 0.552 | 0.525 | −0.009 |
| 3d | = 3-day return | 0.541 | [0.531, 0.551] | 0.538 / 0.559 | 0.491 | +0.118 |

Reading the table: only two pooled cells clear 0.53 on split A with a CI
fully above it — 15m y1 LightGBM (0.554) and 4h y24h LogReg (0.533). The 4h
cell fades to 0.518 on split B (failed verification). The 15m cell holds at
0.538 on B but, as shown below, cannot be traded. Everywhere else the CIs
straddle or sit below 0.53, and **hit rate beats the majority class by at most
~0.6pp anywhere** (4h y24h LogReg: 0.552 vs 0.546) — noise at day-level
effective n. Momentum (MOM4) is *anti*-predictive everywhere (AUC 0.46–0.49):
past-bar returns reverse, they do not continue.

**Top features (split A, consistent story):** for `y1`, `ret1` carries a
*negative* LogReg coefficient on every timeframe (15m −0.029, 1h −0.065,
4h −0.043) and is LightGBM's top-gain feature at 15m/1h/4h/12h — the models
are mostly learning "last bar up → next bar down". For `y24h`, longer returns
(ret24, ret12) go negative too. RSI's coefficient is negative for `y1`
(high RSI → down next bar) and flips sign for `y24h`. Nothing here looks like
trend-following.

## Strategy test — DSR (1h, split A, midnight grid, 24h hold, 400 days)

| Model | Gross SR (ann.) | Gross total | Net SR (ann.) | Net total | Net mean/day | DSR net N=50 | DSR net N=200 |
|---|---|---|---|---|---|---|---|
| LogReg pooled | 1.96 | +157.8% | 0.88 | +41.6% | +0.122% | **0.088** | 0.033 |
| LightGBM pooled | 2.10 | +143.2% | 0.83 | +33.6% | +0.098% | **0.080** | 0.029 |
| XGBoost pooled | 2.10 | — | 0.93 | +43.1% | — | **0.097** | 0.037 |
| BTC-only, LogReg | — | — | 0.18 | — | — | 0.019 | 0.005 |
| BTC-only, LightGBM | — | — | −0.24 | — | — | 0.006 | 0.001 |

The gross numbers look tradeable; the net numbers do not survive the
multiple-testing correction. At N = 50 the probability these net Sharpes are
false positives is ~91–92%. **DSR fails. No model passes the harness bar
(AUC > 0.53 *and* DSR > 0).**

## The 15m cell, dissected (the only above-bar result)

1. **It is mean reversion, not a model edge.** The REV1 rule alone scores
   0.533 / 0.530 (A/B) and replicates on a pure calendar split (Jan–Nov 2026:
   AUC 0.531, n = 6,201,558). LightGBM adds ~0.02 AUC on top of the rule.
2. **It does not beat the majority class.** Pooled hit 0.567 vs base 0.568.
   The ranking works; the 0.5-threshold decision does not.
3. **It loses money at a 1-bar hold, at every confidence level**
   (refit, follow-up 2, test A, n = 6,395,920):

   | | Overall | Top confidence decile |
   |---|---|---|
   | LogReg (AUC 0.536) | net −0.141%/trade | hit 0.610, net −0.108% |
   | LightGBM (AUC 0.554) | net −0.141%/trade | hit 0.677, net −0.094% (gross +0.056%) |

   Hit rises monotonically with confidence (0.51 → 0.68), so the ranking is
   real — but gross edge per 1-bar trade tops out at +0.056%, against a 0.15%
   fee. The fee bound is not the binding constraint in principle (pooled mean
   |15m return| is 0.344%, so a *perfect* predictor would net +0.194%/trade);
   our models are just far from perfect.
4. The 24h-hold version of the 15m signal nets +0.044–0.059% per
   (overlapping) hold — small, and the clean daily DSR test on the same
   24h-hold design fails (above).

## Per-coin heterogeneity — the "stars" are base-rate artefacts

Per-coin LogReg, split A, n ≥ 100. Counts of coins with AUC > 0.53:

| Cell | n coins | AUC > 0.53 | AUC > 0.55 | hit > 0.60 |
|---|---|---|---|---|
| 15m y1 | 200 | 100 | 24 | 36 |
| 15m y24h | 200 | 32 | 9 | 1 |
| 1h y1 | 200 | 67 | 9 | 6 |
| 1h y24h | 200 | 44 | 13 | 1 |
| 4h y1 | 200 | 41 | 4 | 1 |
| 4h y24h | 200 | 78 | 29 | 2 |
| 12h y1 | 197 | 50 | 17 | 1 |
| 12h y24h | 197 | 79 | 33 | 3 |
| 1d y1 | 186 | 47 | 19 | 2 |
| 3d y1 | 126 | 56 | 40 | 5 |

Top per-coin cells (split A) — note the base rate column every time:

| Cell | Coin | AUC | Hit | Base | n |
|---|---|---|---|---|---|
| 15m y1 | **BTTC** | 0.876 | 0.827 | **0.831** | 38,429 |
| 15m y1 | GTC | 0.622 | 0.675 | 0.679 | 38,429 |
| 15m y1 | BANK | 0.600 | 0.653 | 0.653 | 14,522 |
| 15m y1 | NEXO | 0.590 | 0.603 | 0.594 | 38,429 |
| 15m y1 | AMP | 0.577 | 0.595 | 0.608 | 38,429 |
| 1h y1 | BTTC | 0.813 | 0.816 | 0.818 | 9,600 |
| 1h y1 | GTC | 0.570 | 0.618 | — | 9,600 |
| 1h y1 | ASTER | 0.556 | 0.562 | — | 3,989 |
| 4h y24h | BTTC | 0.696 | 0.733 | 0.741 | 2,393 |
| 4h y24h | ASTER | 0.585 | 0.574 | — | 990 |
| 1d y1 | ALLO | 0.636 | 0.685 | — | 143 |
| 1d y1 | ASTER | 0.596 | 0.582 | — | 158 |
| 3d y1 | BTC | 0.625 | 0.565 | — | 124 |
| 3d y1 | SHIB | 0.625 | 0.637 | — | 124 |

**BTTC forensics (follow-up 1).** The 0.88 is a tick-grid artefact, not an
edge: 183 distinct closes in 96,192 15m bars; 56% of all 15m returns are
exactly zero (66% in the test window); price fell 1.23e-06 → 3.1e-07 over the
window; lag-1 return autocorrelation −0.437 (price bouncing between adjacent
ticks on a slow bleed down). Test-window up-rate by quarter collapses
22.4% → 21.6% → 20.8% → 10.9% → 6.6% through 2026. The AUC *replicates* on
split B (15m 0.795, 1h 0.746) — the pattern is stable — but hit never beats
the majority class (15m B: hit 0.769 vs base 0.780; 1h B: 0.757 vs 0.756).
A model that predicts "down" almost always on a coin that goes down almost
always is not a signal. GTC is the same story (B: AUC 0.587, hit 0.666 vs
base 0.667). The 3d "stars" (BTC 0.625) sit on n = 124 test bars, where the
AUC standard error is ~0.045 — noise, confirmed by the pooled 3d collapse.

**Majors (per-coin LogReg, split A):**

| Coin | 15m y1 | 1h y1 | 1h y24h | 4h y1 | 4h y24h | 12h y1 | 1d y1 | 3d y1 |
|---|---|---|---|---|---|---|---|---|
| BTC | 0.539 | 0.525 | 0.485 | 0.511 | 0.491 | 0.485 | 0.463 | 0.625 (n=124) |
| ETH | 0.544 | 0.518 | 0.486 | 0.514 | 0.531 | 0.536 | 0.561 (n=391) | 0.507 |
| BNB | 0.530 | 0.517 | 0.531 | 0.517 | 0.566 (n=2,393) | 0.521 | 0.484 | 0.595 (n=124) |

No major clears the bar on any timeframe with adequate n. BTC's 24h direction
is *below* 0.5 at 1h/4h/12h/1d — mildly anti-predictive, i.e. noise around
chance, not an inverse trade (n is large, but the deviation is ~0.01–0.04 and
inconsistent across splits).

## Coverage, feasibility, subsampling

- **All 200 coins** present at 15m/1h/4h. Short-history coins drop out at
  longer TFs (minimum 300 bars): 1d missing 14 (AERO n=134, HYPE 65, NIGHT
  262, SENT valid 285, ZAMA 299, ESP 289, OPG 190, RE 163, CHIP 221, GENIUS
  190, AIGENSYN 198, CFG 257, KAT 255, MEGA 212); 12h missing 3 (AERO, HYPE,
  RE); **3d missing 74** (mostly 2025 listings; only 126 coins qualify).
  Full missing list is in `blank-slate-ml.json` (`missing`).
- **15m subsample (documented):** pooled *train* used every 4th row
  (2,386,025 of ~9.55M train rows); test used all 6,388,320 rows. No other
  subsampling anywhere. 1h pooled train 2,383,617 / test 1,595,654; 4h
  593,561 / 397,533; 12h 195,333 / 131,088; 1d 94,765 / 63,634; 3d 23,055 /
  15,622.
- **Runtime:** 1,780 s total on ~1.5 shared CPUs / ~6 GB (1h 639 s, 4h 186 s,
  1d 106 s, 12h 117 s, 3d 53 s, 15m 675 s). Peak memory ~50% during 15m pooled
  fits. No timeframe was infeasible.
- Data quirks handled: µs timestamps from Jan 2025 normalised (÷1000 when
  ≥1e14); duplicate open_time rows deduped (HOT/AVAX/TLM 4h among them);
  RED's 2025-03-06 hole treated as missing, never filled; the 25 extra
  prefixes in `data/` (IP, LIBRA, YZY, CAR, MELANIA, …) ignored — universe is
  exactly the 200 listed coins.
- Window: data filtered to 2024-03-01–2026-11-27. BTC 15m runs the full
  96,192 bars; newer coins start at listing (first-bar dates in JSON).

## Caveats (read before quoting any number)

1. **Bootstrap CIs overstate precision.** They resample rows; rows overlap in
   calendar time and coins correlate, so the effective sample is ~400 test
   days, not millions of rows. Split-B replication is the honest check — and
   on B, only the 15m cell stays above 0.53.
2. **Per-coin splits are proportional, not calendar-aligned:** each coin's
   test window is its own last 40%, so coins listed later have later test
   windows. The pooled test therefore mixes calendar periods.
3. **Main-table "net" for `y1`** is a 24h hold of a 1-bar signal (overlapping
   holds), not a 1-bar trade. The 1-bar trade economics are follow-up 2 only.
4. **Correction to the JSON:** the first version of `above_bar` contained
   `expected_gt_0.53_under_null_approx = n_cells × 0.5`, which wrongly assumes
   P(AUC > 0.53 | null) = 0.5. That field has been nulled and annotated in the
   JSON; counts above 0.53 must be judged against the pooled AUC, split-B
   replication and hit-vs-base, as done in this report.
5. 3d "y24h" is a 3-day return. 1d "y24h" ≡ "y1".
6. Train AUC was checked for BTTC only (15m: train 0.759 vs test 0.876;
   1h: 0.708 vs 0.813) — test AUC *above* train AUC, which is consistent with
   a stable tick-grid regime, not overfitting, and still untradable because
   hit ≈ base.

## Files

- `blank-slate-ml.json` — full results: pooled per TF/target/split/model
  (AUC, CI, hit, base, n, net, top features), per-coin table for all 200
  coins × 6 TFs × 2 targets, DSR, above-bar counts, majors, missing list,
  follow-up findings (`followup` key).
- `blank-slate-ml.md` — this report.
- `blank_slate_ml.py` — main run (seed 42).
- `followup.py` / `followup2.py` (+ `.log`, `followup2_15m.json`,
  `dsr_1h_LOGREG_POOL.npz`, `dsr_1h_LGBM_POOL.npz`) — BTTC forensics, fee
  bound, REV1 calendar check, 15m 1-bar-hold confidence deciles.
- `run.log` — run log.

## Bottom line for the book

Price/volume-only direction prediction on 200 coins over 1000 days is a
coin flip at every horizon that matters, with one narrow, honest exception:
15-minute mean reversion is real and stable (pooled AUC ~0.54–0.55, rule-only
~0.53, replicates on a fresh calendar split) — and it still loses money after
0.15% fees, even when you only trade the most confident decile. The
high-AUC per-coin outliers are what a dying low-tick coin looks like to a
classifier, not edges. If the book has a chapter on "what doesn't work",
this is its cleanest exhibit: 21.5M bars, two model families, six
timeframes, and the market keeps the money.
