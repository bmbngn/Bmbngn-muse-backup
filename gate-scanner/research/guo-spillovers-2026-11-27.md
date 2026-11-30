# Guo et al. (2024) cross-coin spillovers — replication on our data

**Date:** 2026-11-27. **Verdict: DOES NOT REPLICATE as a tradable edge.**
The lead-lag is ~0 (pooled lagged correlation ≤ +0.018, everything else
zero-to-negative). The 5-minute long-short portfolio does earn a small,
stable gross edge on the majors (+0.23%/day, Sharpe 2.95) and a large one
once PEPE joins (+4.51%/day) — but neither is Guo's spillover: own-lag-only
earns the same as cross-only on the majors, and 95% of the 6-coin gross
is PEPE's own 1-minute mean reversion (lag-1 autocorrelation −0.34 in the
test window), which is the bid-ask bounce — the Roll-implied spread is
~0.27%, larger than the edge it creates. Net of the conservative 0.15%
round-trip fee the portfolios lose −23.4%/day (majors) and −18.8%/day
(6 coins); even at a realistic 0.05%/side taker fee they lose −15.5% and
−11.0%/day. At a 60-minute holding period the gross edge collapses and
net is still −1.3 to −1.7%/day. The paper's +2.16%/day AFTER costs does
not reproduce on our coins and window. Net Deflated Sharpe ≈ 0. No new
engine should be built on this.

## Claim under test

Guo, L., Sang, B., Tu, J. & Wang, Y. (2024). "Cross-cryptocurrency return
predictability." *Journal of Economic Dynamics and Control* 163, 104863.
DOI: 10.1016/j.jedc.2024.104863. SSRN 3974583.

- Lagged returns of other coins predict the focal coin's return up to
  ~10 minutes out.
- A long-short portfolio built on that earns **+2.16%/day out-of-sample
  AFTER transaction costs**, rebalanced every 5 minutes.
- This was the only after-costs profit claim in the literature survey
  (`literature-review-2026-11-27.md`, item #4).

## Fixed definitions (written before running)

- **Universe:** BTC, ETH, BNB (core), then PEPE, SOL, LINK (extension).
  Binance spot klines, 1-minute bars, 2024-09-01 → 2026-11-25 23:59 UTC
  (816 days; window ends Nov 26 00:00 because the BTC Nov-26 daily zip
  404s — publication lag — and ETH/BNB Nov-26 data was dropped for
  consistency). 1,175,040 bars per coin, zero missing bars.
  Source: `data.binance.vision` monthly zips + daily zips for Nov 2026;
  open_time normalised (µs if ≥1e14 else ms).
- **Returns:** 1m log returns r_t = ln(c_t / c_{t-1}).
- **Target:** y_{i,t}^{(h)} = ln(c_{t+h} / c_t), h ∈ {1, 5, 10} min.
- **Predictors at time t** (bars closed ≤ t only, no lookahead): per coin,
  1m returns at lags 0..5 plus trailing-5m and trailing-10m returns
  (8 features per coin). Own lags and cross lags enter the same way.
- **Split:** chronological 70/30. Purge + embargo = max(10, h) minutes:
  the test window starts that far after the train end, so no train target
  window overlaps any test target window.
- **Effective n is counted in DAYS, not rows** (rows share most of their
  window): 816 days total, 245 test days.
- **Portfolio:** weights w_i = sign(pred_i)/N, equal-weight long-short,
  rebalanced every h minutes; realised return = Σ w_i · y_i^{(h)}.
  Turnover_t = Σ|w_i,t − w_i,t−1| (entry from 0 counts).
  cost_t = turnover_t × fee_per_side; fee_per_side = 0.075% (conservative:
  0.15% round-trip / 2) and 0.05% (realistic perp taker). Verdict uses the
  conservative fee.
- **Deflated Sharpe** (Bailey & López de Prado 2014) on DAILY net returns
  at N=50 and N=200 (N=1 uses SR0=0 — the standard formula is degenerate
  at N=1, as documented in `flores-harness-2026-11-27.md`). Formula copied
  verbatim from `validation-harness/strategy.py`.
- **Pass bar (pre-registered):** OOS R² > 0 with Diebold–Mariano p<0.05
  vs the own-lag baseline AND net daily return > 0 after costs.

## 1. Lead-lag (core: BTC/ETH/BNB, 816 days)

### Analysis A — pooled lagged correlations (ordered pairs, n=6)

| target \ lag | k=0 | k=1 | k=2 | k=5 | k=10 |
|---|---|---|---|---|---|
| next 1m | **+0.0110** | −0.0007 | +0.0002 | +0.0009 | −0.0018 |
| next 5m | +0.0003 | −0.0042 | — | — | — |
| next 10m | +0.0000 | −0.0040 | — | — | — |

Day-blocked bootstrap 95% CIs (500 reps, resampling calendar days):
h1_k0 [0.0091, 0.0147]; h1_k1 [−0.0060, −0.0007]; h5_k1 [−0.0085, −0.0040];
h10_k1 [−0.0111, −0.0069]. Contemporaneous correlation (base rate): **0.7367**.

Reading: the co-move is contemporaneous (0.74), not lagged. The only
positive lagged cell is the immediately-preceding minute predicting the
next minute (+0.011 — 1/67th of the contemporaneous correlation). Every
other cell is zero or slightly NEGATIVE: at 5–10 minute horizons the
cross-coin signal is a faint reversal, not continuation. This reproduces
our own 30-test batch (lead-lag ~0 at 1h) at the minute scale.

### Analysis B — OOS OLS regression (test: 245 days, 352,492 rows)

Full model (own + cross lags) vs own-lag-only baseline. OOS R²:

| focal \ h | h=1 full | h=1 base | h=5 full | h=5 base | h=10 full | h=10 base |
|---|---|---|---|---|---|---|
| BTC | 0.00066 | −0.00011 | 0.00046 | 0.00029 | 0.00021 | 0.00020 |
| ETH | −0.00062 | −0.00046 | −0.00010 | 0.00018 | 0.00020 | 0.00008 |
| BNB | −0.00128 | −0.00098 | −0.00238 | −0.00219 | −0.00025 | −0.00033 |

ΔR² (full − own-only): −0.0003 to +0.0008 — cross-coin lags add nothing.
Sign hit rates: 48.1–51.5% (coin flips). The two "significant" DM stats
(BTC h=1: 5.23, p≈0; BTC h=5: 3.30, p=0.001) are an artefact of n=352k
rows: with 245 effective days the effect size (R² ≈ 0.0007, i.e. 0.07%
of variance) is economically zero, and the hit rate is 49.3%.

**Lead-lag verdict: ~0. Guo's spillover does not exist on our coins at
1–10 minute lags in any size that could pay.**

## 2. Long-short portfolio (core: BTC/ETH/BNB, test 245 days)

Model fitted on train, frozen for the test window. Gross and net daily
returns (UTC days):

| variant | gross/day | gross SR_ann | net (cons.)/day | net SR_ann | total net | MDD | turnover/day | trades/day | DSR50 | DSR200 |
|---|---|---|---|---|---|---|---|---|---|---|
| 5-min, full | +0.2275% | 2.95 | −23.43% | −335 | −100% | 100% | 315.4 | 473 | 1e-91 | 4e-96 |
| 5-min, cross-only | +0.2706% | 3.18 | −22.41% | −287 | −100% | 100% | 302.4 | 454 | 2e-85 | 1e-89 |
| 5-min, own-only | +0.2105% | 2.23 | −22.89% | −303 | −100% | 100% | 308.0 | 462 | 1e-75 | 1e-79 |
| 60-min, full | +0.0372% | 0.35 | −1.66% | −15.6 | −98.4% | 98.4% | 22.6 | 34 | 8e-19 | 9e-21 |

At the realistic 0.05%/side fee the 5-min full portfolio still nets
−15.5%/day (total −100%). The fee arithmetic is the whole story:
mean turnover 315/day × 0.075% = 23.6%/day of cost against a 0.23%/day
gross edge — the edge is ~100x too small. (The net Sharpe of −335 looks
absurd because the fee drag is near-deterministic: a −23%/day mean
against ~1.5%/day of daily volatility. The number is arithmetically
correct; the economics is "ruin by fees", not a Sharpe fact.)

### The gross edge is real, stable — and not Guo's

- Split-half: full model +0.228%/day in the first half of the test
  window, +0.227% in the second — not a few-days artifact. 57% of days
  positive; max day +4.38%, min −4.12%.
- But own-lag-only earns the same (+0.21%/day, SR 2.23), and the
  cross-only and own-only portfolios' daily returns correlate **0.62** —
  they are the same signal seen twice. The cross-only model's "edge" is
  the own-lag microstructure signal laundered through cross-coin lags
  (contemporaneous cross-correlation is 0.74, so other coins' last-minute
  returns proxy your own last-minute return).
- The most likely mechanism is 1-minute bid-ask bounce / microstructure
  mean reversion: the model shorts the last minute's up-move. That is a
  real statistical effect and a well-known untradable one — it exists
  inside the spread.
- At a 60-minute holding period the gross edge collapses to +0.037%/day
  (SR 0.35): the signal is a 5-minute microstructure phenomenon, not a
  spillover that survives to the paper's ~10-minute horizon and beyond.

**Portfolio verdict: gross-positive, net-catastrophic. The paper's
+2.16%/day AFTER costs is not reproduced — ours is −23.4%/day after
costs at the same 5-minute frequency. The gap is two orders of magnitude
in the wrong direction and is entirely explained by turnover: the
strategy flips ~473 coin-weights a day chasing a 0.8bp-per-trade edge.**

## 3. Extension: PEPE/SOL/LINK (6 coins)

### Lead-lag, pooled (30 ordered pairs, 816 days)

Contemporaneous correlation falls to 0.6361 (PEPE correlates less with the
majors). Pooled lagged correlations: h1_k0 **+0.0184** [0.0110, 0.0157],
h1_k1 +0.0040 [−0.0043, 0.0002], h5_k0 +0.0071, h10_k0 +0.0047; all other
cells −0.001 to −0.004. The per-pair table shows where the positive h1_k0
lives — the largest cells all point INTO PEPE and LINK as focals:
BNB→PEPE +0.052, PEPE→LINK +0.062, BNB→LINK +0.052, LINK→PEPE +0.037,
ETH→PEPE +0.033, BTC→LINK +0.030, BTC→PEPE +0.030. Cells into SOL/ETH
are +0.002 to +0.014. That pattern is the tell: the "cross" signal is
strongest exactly on the two coins with the strongest OWN mean reversion
(see below) — other coins' last-minute returns proxy the focal coin's own
last-minute return through the 0.64 contemporaneous correlation, and the
focal's own last minute predicts its next minute by bouncing.

### Regression, OOS R² (test: 245 days)

Majors unchanged: R² between −0.011 and +0.0002, ΔR² vs own-only between
−0.009 and +0.0002, hit rates 48–51%. The full (own+cross) model is
significantly WORSE than own-only for BNB (ΔR² −0.0069 at h=1, DM −11.2)
and LINK (ΔR² −0.0183, DM −5.1): adding 40 noisy cross features injects
variance. The only large R² in the whole batch is PEPE — and it is not a
spillover:

| PEPE | R² full | R² own-only | ΔR² | hit rate |
|---|---|---|---|---|
| h=1 | 0.0974 | 0.0365 | +0.0609 | 0.359 |
| h=5 | 0.0602 | 0.0277 | +0.0325 | 0.418 |
| h=10 | 0.0382 | 0.0195 | +0.0187 | 0.435 |

Note the contradiction that resolves the puzzle: R² ≈ 0.10 with a hit
rate of 0.36. The fitted coefficients are dominated by PEPE's OWN lags
(h=5: lag0 −0.601, lag1 −0.480, lag2 −0.466, trailing-5m +0.375; cross
coefficients ≤ 0.07) — the model is a mean-reversion loader. With
fat-tailed returns, being wrong on 64% of small minutes and right on the
big reversals still yields a positive R² and a positive portfolio return.
Excluding the top 0.1% / 1% of |y| rows leaves R² unchanged (0.101 /
0.104), so it is not a few-outlier artifact — it is broad-based.

### The PEPE effect, isolated (no model)

- PEPE 1m lag-1 autocorrelation: **train −0.061, test −0.339**.
  Majors: −0.02 to +0.03. LINK test −0.048.
- PEPE trailing-5m vs next-5m correlation (test): **−0.173**. Majors:
  −0.019 to +0.005.
- Simple fade strategy (short PEPE's trailing-5m return, 5-min grid,
  no model at all): **train +4.63%/day (SR 10.7, 73% of days positive),
  test +14.50%/day (SR 35.9, 98% of days positive)**. Turnover 291.5/day
  → net −7.37%/day at the conservative fee.
- Mechanism (Roll 1984): lag-1 autocovariance −s²/4. PEPE's test-window
  numbers imply an effective spread **s ≈ 0.25%**. The tick is 1e-8 on a
  price that halved over the window (7.59e-6 → 3.49e-6), so the tick grew
  from 0.13% to 0.29% of price — and the bounce strengthened 5.6x from
  train to test in step. The "edge" IS the spread: the backtest trades at
  last-trade closes, but any real trade crosses ~0.27% of spread plus the
  taker fee. The fee framework in this test (0.075%/side) already kills
  it; including the spread kills it ~3x over.
- Portfolio attribution (5-min full, 6 coins): PEPE contributes
  **+4.30%/day of the +4.51%/day total (95.4%)**; BTC +0.05, LINK +0.12,
  BNB +0.03, ETH +0.00, SOL +0.00. Top 5 days are only 4.4% of the total
  — the edge is persistent, not concentrated — but it is one coin's
  spread, not a cross-coin spillover.

### Portfolio, 6 coins (test: 245 days)

| variant | gross/day | gross SR_ann | net (cons.)/day | net SR_ann | total net | MDD | turnover/day | trades/day | DSR50 | DSR200 |
|---|---|---|---|---|---|---|---|---|---|---|
| 5-min, full | +4.5061% | 36.17 | −18.83% | −152 | −100% | 100% | 311.1 | 933 | 2e-122 | 2e-127 |
| 5-min, cross-only | +0.1381% | 1.48 | −23.33% | −241 | −100% | 100% | 312.9 | 939 | 3e-58 | 9e-62 |
| 5-min, own-only | +3.9526% | 30.21 | −17.48% | −159 | −100% | 100% | 285.8 | 857 | 4e-118 | 4e-123 |
| 60-min, full | +0.4659% | 4.70 | −1.30% | −13.1 | −96.1% | 96.1% | 23.5 | 70 | 3e-13 | 6e-15 |

The cross-only portfolio earns just +0.14%/day gross (SR 1.48) — the
spillover leg on its own is nearly nothing. The own-only portfolio earns
+3.95%/day. The 60-minute variant keeps a gross edge (+0.47%/day,
SR 4.70) because PEPE's bounce persists at that horizon in gross terms,
but net is still −1.30%/day (conservative) / −0.71%/day (realistic).

**Extension verdict: adding the alt cross-section does not rescue Guo.
It surfaces a different, larger effect — PEPE's bid-ask bounce — which
is real, persistent, and untradable at any fee/spread assumption that
reflects reality.**

## Incidents (caught before any number was reported)

1. **Timestamp-unit bug in the loader (pandas 3):** `DatetimeIndex.astype("int64")`
   returns MICROSECONDS in pandas 3.1, not nanoseconds. The first load
   divided by 1e9 and stored seconds/1000, collapsing all 816 days into
   two "days" (n_test_days=1, bootstrap CIs over 2 days). Caught by the
   day-count check, fixed to `asi8 // 10**6`, all three coins reloaded and
   verified (816 days, monotonic 60s steps). The regression point
   estimates were unaffected (they use row order, not timestamps), but
   every day-based number was recomputed after the fix.
2. **60-minute portfolio variant (first draft):** credited only the first
   5 minutes of each hour's holding period (target was hard-coded to 5m).
   Fixed: the variant now fits and realises the 60-minute target with a
   60-minute purge/embargo. The corrected gross is +0.037%/day, not the
   draft's +0.031% — the conclusion (collapses at 60 min) is unchanged.
3. **Two `leadlag.py` bugs in the first runs:** a dict-comprehension that
   tried to unpack the "contemporaneous" string key as a (h, k) tuple,
   and the own-only baseline slicing the intercept column wrong (fixed to
   first-8-cols + last-col). Both caught by tracebacks / code review
   before any number was reported.
4. **6-coin run SIGTERM'd at 634s (10.6 min):** the first 6-coin
   `leadlag.py` + `portfolio.py` combined run was killed mid-way (load
   had finished). Cause: the design matrices were materialised whole —
   6 coins × 822k train rows × 49 cols float64 ≈ 322MB per matrix, plus
   ~450MB of float64 features, on a box with ~430MB free at the time.
   Fixed with chunked design-row construction (100k rows at a time) and
   float32 features in both scripts; leadlag re-ran clean in 16m19s,
   portfolio in 41s. Core 3-coin numbers were unaffected (they were
   computed before the change and are preserved in `leadlag_core.log` /
   `portfolio_core.log`); the 6-coin rerun reproduces the same methods.
   Lesson: never materialise a full design matrix at 1m resolution.

## Files

- `guo-spillovers/download_1m.py` — Binance vision 1m downloader.
- `guo-spillovers/load_1m.py` — zip → per-coin .npz (t, close, volume).
- `guo-spillovers/leadlag.py` — Analysis A + B.
- `guo-spillovers/portfolio.py` — portfolio + DSR.
- `guo-spillovers/leadlag_results.json`, `portfolio_results.json` —
  6-coin results (the files were overwritten by the extension run; the
  core 3-coin numbers are in §1–2 above and in `leadlag_core.log` /
  `portfolio_core.log`).
- `guo-spillovers/download_core.log`, `download_ext.log`,
  `leadlag_core.log`, `leadlag_ext.log`, `portfolio_core.log`,
  `portfolio_ext.log`.
- Data: `research/data/{btc,eth,bnb,pepe,sol,link}_klines1m/` + manifests.
  Window 2024-09-01 → 2026-11-25 23:59 UTC, 1,175,040 bars/coin,
  zero missing bars (BTC and PEPE Nov-26 daily zips 404 — publication lag).

## Bottom line

Guo is the fourth direction method to fail in tradable terms in this
series (ensemble, MDPI, HAR-as-direction, now spillovers) — and the
pattern has sharpened: the survey's one surviving after-costs claim
dissolves into (a) a ~0 lead-lag on the majors, (b) a small gross edge
that own-lags earn just as well as cross-lags, and (c) a large PEPE
gross edge that is the bid-ask spread wearing a signal's clothes. The
paper's +2.16%/day after costs becomes −19 to −23%/day after costs on
our data at the same 5-minute frequency. Nothing in this test supports
building a spillover engine. The one durable artifact is a measurement:
PEPE's 1-minute bounce (lag-1 autocorrelation −0.34, Roll spread
~0.27%) is the strongest minute-scale regularity in the dataset — and
its lesson is about costs, not signals: at minute frequency the spread
is the trade.
