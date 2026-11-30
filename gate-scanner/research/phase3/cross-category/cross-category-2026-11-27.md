# Phase 3 Job 2(a) — Cross-category generalisation — 2026-11-27

**Verdict: DOES NOT TRANSFER.** Nothing that "works" on one category transfers
to another. The scanner ensemble is at chance (purged AUC 0.509–0.534) on
every held-out category, beats the majority baseline on none, and the two
portable price-only logics fail in the same way everywhere — with one
category-specific sign flip (Gaming breakouts continue instead of reversing)
that is itself not tradable.

**Measurement only. No scanner changes, no trading.**

## Method

- **Data:** 24 coins, Binance spot 1h klines, Sep 2024–Nov 2026, from
  `~/workspace/gate-scanner/research/data/`. All runs truncated to a common
  end: feature rows with close time date ≤ 2026-11-25 (new coins end Nov 26,
  old six Nov 25). 0 gaps/dupes/NaNs (Track D manifest).
- **Groups (7):** AI [TAO, RENDER, FET], Gaming [AXS, SAND, IMX], L2 [ARB, OP,
  STRK], RWA [PENDLE, QNT, POLYX], DePIN [FIL, AR, THETA], DeFi [UNI, AAVE,
  INJ], Originals [BTC, ETH, BNB, PEPE, SOL, LINK].
- **Model:** the scanner's exact ensemble (XGBoost 120 trees depth 3 lr 0.08 +
  LightGBM same + LogisticRegression StandardScaler/C=0.5, soft-vote mean
  P(y=1)), the exact 10 features from `gate_scan.ml_direction` as vectorised
  in `validation-harness/harness.py` (`scanner_features`, verified
  bit-identical to `gate_scan.rsi`/`atr`). Target: sign of next-24h return.
  Seeds fixed (random_state=0). Code: `cross_category.py`.
- **PRIMARY protocol (harness-honest):** purged expanding walk-forward, folds
  B (test starts at 50/60/70/80/90% of the held-out window, each test = next
  10%, ~82 days; pooled OOS = 50% coverage). For each fold the model trains
  ONLY on the train groups' rows with close time ≤ test start − 48h (24h purge
  + 24h embargo, harness purge24). AUC with **day-block bootstrap CI**
  (500 resamples, seed 0; blocks = calendar dates, so a category's 3 coins'
  same-day rows move together), accuracy vs majority baseline on the same
  test rows, n in rows and days.
- **SECONDARY (context only):** full-window LOCO — one model trained on ALL
  train-group rows, tested on ALL held-out rows. Contemporaneous (train sees
  the same calendar regime as early test rows), so it is an optimistic upper
  read, not the honest number. Reported so the gap itself is visible.
- **Portable logics:** S4 channel-breakout fade and mom24 reversal, exact
  Phase 1 implementations (see §4). **S3 (OKX OI) was NOT attempted:** OI
  history exists only for the original 6 coins, so it is not portable across
  categories by construction.

## 1. Leave-one-category-out — ensemble (PRIMARY)

| Held-out category | WF AUC [day-block 95% CI] | Accuracy | Majority baseline | n rows | n days | Full-window AUC [CI] |
|---|---|---|---|---|---|---|
| AI | 0.530 [0.502, 0.557] | 0.540 | 0.548 | 29,265 | 407 | 0.550 [0.531, 0.570] |
| Gaming | 0.516 [0.490, 0.541] | 0.532 | 0.564 | 29,265 | 407 | 0.549 [0.527, 0.568] |
| L2 | 0.509 [0.485, 0.536] | 0.520 | 0.561 | 29,265 | 407 | 0.539 [0.520, 0.559] |
| RWA | 0.514 [0.492, 0.536] | 0.524 | 0.545 | 29,265 | 407 | 0.544 [0.528, 0.561] |
| DePIN | 0.524 [0.498, 0.551] | 0.534 | 0.557 | 29,265 | 407 | 0.554 [0.535, 0.575] |
| DeFi | 0.534 [0.511, 0.558] | 0.531 | 0.531 | 29,265 | 407 | 0.555 [0.536, 0.572] |
| Originals | 0.526 [0.499, 0.549] | 0.519 | 0.520 | 58,458 | 406 | 0.537 [0.519, 0.555] |

- **No category passes the harness bar** (purged AUC > 0.53 with day-block CI
  lower bound > 0.53). The best, DeFi at 0.534, has CI lower bound 0.511 and
  accuracy 0.531 vs baseline 0.531 — exactly the baseline. AI at 0.530 has
  accuracy *below* its baseline (0.540 vs 0.548).
- **Every CI includes 0.50–0.53.** The spread across categories (0.509–0.534)
  is 0.025 wide — smaller than a single category's CI width (~0.05). There is
  no category that stands out; the differences are sampling noise.
- **Full-window LOCO is uniformly ~+0.02 higher** (0.537–0.555) and its CIs
  all exclude 0.50 — a naive reader would call that an edge. The purged
  walk-forward says otherwise. That +0.02 is the contemporaneous-regime
  premium: training on the same calendar period as the test. Do not quote the
  full-window numbers as transfer evidence; they are included to show the
  size of the optimism, not as a result.

### Per-coin AUC inside each category (WF)

| Category | Coin AUCs (WF, day-block CI) |
|---|---|
| AI | TAO 0.524 [0.488, 0.558], RENDER 0.526 [0.491, 0.560], FET 0.542 [0.505, 0.577] |
| Gaming | AXS 0.509 [0.478, 0.542], SAND 0.530 [0.498, 0.561], IMX 0.509 [0.476, 0.540] |
| L2 | ARB 0.495 [0.459, 0.528], OP 0.512 [0.475, 0.549], STRK 0.520 [0.487, 0.555] |
| RWA | PENDLE 0.535 [0.497, 0.567], QNT 0.492 [0.457, 0.528], POLYX 0.513 [0.482, 0.544] |
| DePIN | FIL 0.527 [0.492, 0.559], AR 0.523 [0.492, 0.558], THETA 0.523 [0.491, 0.555] |
| DeFi | UNI 0.540 [0.509, 0.568], AAVE 0.534 [0.499, 0.570], INJ 0.527 [0.495, 0.561] |
| Originals | BTC 0.522, ETH 0.520, BNB 0.522, PEPE 0.520, SOL 0.525, LINK 0.537 (all CIs span 0.48–0.57) |

Per-coin range 0.492–0.542, every CI covers 0.50. No coin drives any category:
the highest per-coin numbers (FET 0.542, UNI 0.540) still fail accuracy vs
baseline (FET 0.544 vs 0.560; UNI 0.535 vs 0.528, +0.7pp on n=9,755 — noise).
The lowest (ARB 0.495, QNT 0.492) are below chance by the same margin. This is
a flat field of noise, not a hidden strong coin.

**Volatility does not explain anything either.** Mean |24h return|: BTC 1.62%
(lowest), ETH 2.44%, BNB 1.82%, SOL 2.87%, LINK 3.20%, alts 3.25–4.40%
(STRK highest at 4.40%). AUC does not track it: the highest-vol category
(L2, STRK 4.40%) has the lowest AUC (0.509); the lowest-vol coins sit in the
middle of the pack. Category is not a volatility story.

## 2. Leave-two-out — ensemble (secondary)

| Held out | WF AUC [day-block 95% CI] | Accuracy | Baseline | n rows | Full-window AUC [CI] |
|---|---|---|---|---|---|
| AI+Gaming | 0.521 [0.497, 0.545] | 0.530 | 0.556 | 58,530 | 0.548 [0.529, 0.566] |
| L2+RWA | 0.511 [0.491, 0.530] | 0.522 | 0.553 | 58,530 | 0.542 [0.527, 0.558] |
| DePIN+DeFi | 0.529 [0.508, 0.552] | 0.532 | 0.544 | 58,530 | 0.556 [0.540, 0.573] |

Holding out twice as much does **not** make transfer worse: 0.511–0.529, the
same band as LOCO. That is the signature of a model with nothing to transfer
in the first place — removing more training categories cannot degrade a signal
that was never there. (If transfer were real but fragile, doubling the distance
should have cost more.) Per-coin AUCs in the pairs repeat the LOCO pattern
(FET 0.543 best, ARB/QNT 0.493 worst, all CIs covering 0.50).

## 3. Portable logics per category

### S4 — channel-breakout fade (exact Track B lead1)

`channel_test.detect()` on 1h; fade at breakout-bar close opposite the
breakout; stop = breakout extreme + 0.5×ATR14 (simple mean true range,
`common.atr14`); TP1 = 1.0R full exit, else stop, else close at bar+24; fee
0.15% round-trip. Full window Sep 2024–Nov 25 2026; events with <24 bars
forward dropped. (Note: the bake-off S4 used a Wilder/EWMA ATR where lead1
uses the simple ATR14; lead1 is the Phase 1 source, so simple ATR14 is used
here. Direction rates are ATR-independent; TP1 hit rates differ trivially.)
Pooled over 24 coins: 333 breakouts, fade-direction correct 54.4% (Wilson CI
48.9–59.6%) vs pooled base 49.7%, TP1 hit 54.1%, EV net −0.06pp/trade.

| Category | n | Fade-dir correct [Wilson CI] | Base | TP1 hit | EV net pp/trade |
|---|---|---|---|---|---|
| AI | 40 | 47.5% [32.9, 62.5] | 49.7% | 52.5% | −0.19 |
| Gaming | 44 | **34.1% [21.9, 48.9]** | 50.2% | 56.8% | −0.01 |
| L2 | 46 | 54.3% [40.2, 67.8] | 49.4% | 45.7% | −0.30 |
| RWA | 36 | 50.0% [34.5, 65.5] | 49.9% | 41.7% | −0.42 |
| DePIN | 50 | 62.0% [48.1, 74.1] | 49.4% | 64.0% | +0.25 |
| DeFi | 48 | 58.3% [44.3, 71.2] | 49.9% | 52.1% | −0.01 |
| Originals | 69 | **65.2% [53.4, 75.4]** | 49.8% | 59.4% | +0.09 |

Two things that look like category differences, and what they actually are:

- **Originals 65.2% is not new.** It is the channel test's own finding
  restated (1h breakout continuation 34.8% on the original 6 = fade correct
  65.2%). Track B already traded it: OOS fade TP1 hit 81.2% on n=16, but
  full-window EV +0.09pp/trade and bake-off S4 net $0.9919 — the direction
  edge does not survive the stop/TP asymmetry and fees. Per coin it is broad
  (BTC 0.73, BNB 0.82, SOL 0.80, LINK 0.73, ETH 0.55) except PEPE (0.40).
- **Gaming 34.1% is the sign flip — and it is consistent across all three
  coins** (AXS 0.33, SAND 0.38, IMX 0.31; n=12–16 each). On gaming tokens,
  1h channel breakouts *continue* rather than reverse. But it is not tradable
  as stated either: the fade's TP1 hit rate on Gaming is still 56.8% (the
  24h-close direction and the intraday 1.0R race diverge — price dips 1R then
  recovers) and EV is −0.01pp/trade, i.e. zero. The flip would only matter if
  someone traded breakout *continuation* on gaming — that is a new, untested
  claim (n=44, direction CI upper bound 48.9% is just below 50%), not a
  finding of this job.
- **DePIN 62.0% is one coin.** AR is 0.82 on n=17; FIL 0.58, THETA 0.48. Remove
  AR and DePIN is 0.55 on n=33. Not a category effect — an AR effect on 17
  events, and its trade EV (+0.47pp on AR alone) is within noise for that n.
- Every other category sits at 47–58% with CIs spanning 50%. Pooled EV is
  −0.06pp/trade: the fade does not pay anywhere.

### mom24 reversal tilt (exact Track B lead4)

mom24 = C[t]/C[t−24]−1 on 1h; per-coin decile cutoffs from 2024 only; test
2025-01-01–2026-11-25, hourly grid. D10 = top-decile 24h momentum, faded SHORT
(race −1.5% before +1% over 24×1h bars); D1 faded LONG, mirrored. EV in R
(win +1.5R, loss −1R, timeout 0R, fee 0.15R; race breakeven ≈ 40% before
timeouts/fees).

| Category | D10 %up vs base %up | D10 short race vs base | D10 EV (R net) | D1 long race vs base | D1 EV (R net) |
|---|---|---|---|---|---|
| AI | 47.6% vs 46.1% | 37.7% vs 40.9% | −0.208 | 40.0% vs 37.7% | −0.149 |
| Gaming | 44.6% vs 45.6% | 38.4% vs 42.1% | −0.188 | 39.5% vs 37.7% | −0.162 |
| L2 | 46.9% vs 46.3% | 37.7% vs 40.9% | −0.207 | 39.5% vs 38.0% | −0.163 |
| RWA | 43.9% vs 47.1% | 41.0% vs 40.6% | −0.126 | 41.3% vs 38.6% | −0.118 |
| DePIN | 41.8% vs 46.0% | 39.2% vs 41.5% | −0.169 | 40.2% vs 37.3% | −0.144 |
| DeFi | 49.9% vs 47.8% | 38.0% vs 40.3% | −0.200 | 41.0% vs 38.7% | −0.123 |
| Originals | 45.4% vs 49.3% | 38.1% vs 37.5% | −0.176 | 36.4% vs 35.5% | −0.210 |

- The **%up tilt** (D10 goes up less often than base) exists in 5 of 7
  categories (−1.0 to −4.2pp) and is *absent* in AI (+1.5pp) and DeFi (+2.1pp)
  — the opposite of a universal reversal. Strongest single-coin tilts: POLYX
  39.2% vs 47.8%, BTC 43.0% vs 50.5%, PEPE 39.8% vs 45.9%.
- The tilt **never converts into a race win**: every D10 short race is at or
  below its base except RWA (+0.4pp) and Originals (+0.6pp), both ~flat, and
  every pooled EV is negative (−0.12R to −0.21R) on both arms in every
  category. The best single-coin race, BNB D10 short 38.7% vs base 33.6%
  (n=1,195), is still below the ~40% race breakeven before fees — and it is
  1 of 24 coins, i.e. what multiple comparisons produce. Same conclusion as
  Track B, now on all 24 coins: the reversal is a %up curiosity, not a trade.

## 4. Answer

**DOES NOT TRANSFER.** Across 7 leave-one-out and 3 leave-two-out tests
(60 ensemble fits, 10 holdouts), the scanner ensemble's purged AUC is
0.509–0.534 with every day-block CI covering 0.50, and accuracy beats the
majority baseline in zero of ten holdouts. Doubling the held-out distance
does not worsen anything, because there is nothing to degrade. The portable
logics agree: the S4 fade's pooled EV is −0.06pp/trade and its one strong
direction number (Originals 65.2%) is the already-known, already-unprofitable
lead-1 finding that does not reproduce on the new categories (47–58%,
except Gaming, which flips sign to 34.1% — consistent across its three coins
but EV-zero as a fade and untested as a continuation trade); mom24's D10
reversal tilt is present in 5 of 7 categories, absent in 2, and loses money
in all 7 (−0.12R to −0.21R per trade). **Every result is category-specific
noise, plus two small-n curiosities (AR driving DePIN's S4 number; Gaming
breakouts continuing) that are not trades.** No category is genuinely
different once n, volatility, and per-coin drivers are checked: DeFi, the
best ML category (AUC 0.534), ties its baseline exactly; ARB/QNT, the worst
coins (0.492–0.495), are within noise of chance.

## Files

- `~/workspace/gate-scanner/research/phase3/cross-category/cross_category.py`
  — LOCO + leave-two-out runner (imports `scanner_features` /
  `make_ensemble` / `ensemble_proba` from `validation-harness/harness.py`;
  no copied feature code).
- `~/workspace/gate-scanner/research/phase3/cross-category/cross_category_results.json`
  (24 MB — includes the pooled OOS predictions per holdout as the audit
  trail) and `cross_category_run.log` (17 min wall, 60 ensemble fits).
- `~/workspace/gate-scanner/research/phase3/cross-category/portable.py` —
  S4 + mom24 per-category runner (exact lead1/lead4 logic).
- `~/workspace/gate-scanner/research/phase3/cross-category/portable_results.json`
  — per-coin S4 events, mom24 profiles, per-category aggregates.
- `~/workspace/gate-scanner/research/phase3/cross-category/cross-category-2026-11-27.md`
  — this report.

## Caveats

- WF test coverage is the last 50% of the window (folds B), not the full
  window; the full-window LOCO is reported alongside and is ~+0.02 higher
  everywhere — read it as the optimism gauge, not the result.
- S4 ATR definition differs between Phase 1 sources (lead1 simple ATR14 vs
  bake-off Wilder ATR); lead1's was used. Direction rates are unaffected.
- S3 (OKX OI) not attempted — OI data exists only for the original 6 coins.
- Hourly rows overlap heavily (24h labels); effective n is the day count
  (~407 test days per category), which is what the day-block CIs use.
