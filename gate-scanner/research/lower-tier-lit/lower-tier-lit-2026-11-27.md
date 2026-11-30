# Lower-tier literature replications — Kitron 15m mean reversion & Liu–Tsyvinski weekly momentum

**Date:** 2026-11-27. **Track:** E (lower-tier literature), explore-all. **Status: measurement only — no scanner changes.**
**Data:** BTC/ETH/BNB/PEPE/SOL/LINK Binance spot klines, 15m/1h, 2024-09-01 → 2026-11-25 (~816 days).
**Code:** `kitron.py`, `weekly_momentum.py`, `common.py` in this directory. Results JSON alongside.
**Rules:** model-validation harness (chronological splits only, n≥100, base rates, fixed definitions before running, fees 0.15% round-trip as the conservative bar). No sklearn/statsmodels on this VM — OLS with Newey–West HAC SEs, Mann–Whitney AUC and permutation nulls hand-coded (numpy/pandas/scipy only). RAM was tight (~0.7–1.1 GB available); loaders read close-only series one coin at a time.

## Verdicts (one line each)

- **Kitron 15m mean reversion: REAL, but UNECONOMIC on every coin.** Pooled reversal 52.32% (95% CI 52.18–52.47%), AUC gap +0.0232 — the effect exists and is bigger than the paper's conservative +0.011. Gross edge only **+0.67 bp/trade** pooled (paper: ~1.3 bp peak); net **−4.33 bp at the paper's 5 bp cost, −14.33 bp at the scanner's 0.15% (15 bp), −19.33 bp at a realistic 0.10%/side taker fee (20 bp)**. No coin survives any cost bar on the full sample. The one cell that clears the paper's 5 bp bar (PEPE 15m, second half only, +2.04 bp net) is unstable across halves and is a bid-ask-bounce artefact, not a tradable edge (see §1.4).
- **Weekly momentum: DEAD on our data, as Grobys claims.** Pooled 1-week predictive beta **+0.017 (t=+0.39, R²=0.0003, n=689)** vs Liu–Tsyvinski's 0.20 / R²=0.04; tercile spread +0.85pp vs the paper's +6.91pp; long-top/short-bottom portfolio **+0.29%/wk gross (t=+0.90), +0.19%/wk net (t=+0.59)**. The daily analogue (n=4,889, the powered test) is also exactly zero: beta +0.002, t=+0.09. The pooled weekly test is powered enough to have detected a paper-sized effect (minimum detectable beta ≈ 0.084 vs the paper's 0.20) — this is a genuine null, not an underpowered one.

---

## 1. Kitron & Wengrowicz (2026) — 15-minute mean reversion

### 1.1 Paper claim

Kitron, N.A. & Wengrowicz, J.M. (2026). "Short-horizon mean reversion in cryptocurrency markets: a matched cross-market measurement." arXiv:2608.21888.

- 90% of 183 Binance pairs reverse out-of-sample; class-mean AUC gap +0.031 as designed, **+0.011 (95% CI [+0.008, +0.014])** under the most conservative accounting; frozen 6-month holdout; exact permutation null.
- Signal lives in **signs, not magnitudes**: lag-1 return autocorrelation near zero on majors, yet betting against the previous candle captures most of it. Reversal concentrates after moves driven by aggressive taker flow and grows with flow intensity.
- **Gross edge peaks near 1.3 bp/trade against a 5 bp round-trip cost — real, detectable, not tradable.**

### 1.2 Replication method (fixed before running)

- r_t = log return of bar t, in percent. Predictor = sign(r_t), target = sign(r_{t+1}). Bars where either return is exactly zero are dropped (PEPE's tick granularity makes this material — see §1.4).
- Reversal rate = P(sign(r_{t+1}) ≠ sign(r_t)); base rate 50%. Wilson 95% CI; z vs 50%.
- Fade strategy: enter at close of bar t against sign(r_t), exit at close of t+1. Gross bp/trade = mean(−sign(r_t)·r_{t+1})·100, with t-stat and 95% CI. No filters, no sizing — the paper's headline test.
- AUC: score = −sign(r_t) vs y = 1[r_{t+1}>0], Mann–Whitney; AUC gap = AUC − 0.5. Permutation null: 500 shuffles of y.
- Costs: (a) paper's **5 bp** round-trip; (b) scanner conservative **0.15% = 15 bp**; (c) realistic Binance spot taker **0.10%/side = 20 bp**. Spread excluded — it can only worsen net.
- Horizons: **15m (paper) and 1h** (our scanner's horizon; the paper says the effect decays within hours).
- Splits: first half vs second half (the rule has no fitted parameters, so splits are a stability check, not a leakage guard). Magnitude conditioning: quintiles of |r_t|.

### 1.3 Results — 15m

| Coin | n | Reversal rate (95% CI) | z vs 50% | Lag-1 autocorr | AUC gap (perm p99) | Gross bp/trade (95% CI) | Net @5bp | Net @15bp | Net @20bp |
|---|---|---|---|---|---|---|---|---|---|
| BTC | 78,239 | 51.82% (51.47–52.17) | +10.2 | −0.004 | +0.0182 (0.5042) | +0.22 (+0.05 to +0.39) | −4.78 | −14.78 | −19.78 |
| ETH | 78,174 | 52.37% (52.02–52.72) | +13.3 | +0.005 | +0.0237 (0.5045) | +0.02 (−0.22 to +0.27) | −4.98 | −14.98 | −19.98 |
| BNB | 77,320 | 51.38% (51.03–51.73) | +7.7 | −0.008 | +0.0138 (0.5042) | +0.15 (−0.05 to +0.36) | −4.85 | −14.85 | −19.85 |
| PEPE | 55,218 | 55.10% (54.68–55.51) | +24.0 | −0.040 | +0.0510 (0.5047) | +3.08 (+2.48 to +3.68) | −1.92 | −11.92 | −16.92 |
| SOL | 76,312 | 51.81% (51.46–52.16) | +10.0 | −0.014 | +0.0181 (0.5042) | +0.34 (+0.04 to +0.64) | −4.66 | −14.66 | −19.66 |
| LINK | 67,444 | 52.26% (51.88–52.63) | +11.7 | −0.044 | +0.0226 (0.5040) | +0.93 (+0.54 to +1.32) | −4.07 | −14.07 | −19.07 |
| **POOLED** | **432,707** | **52.32% (52.18–52.47)** | **+30.6** | **−0.027** | **+0.0232 (0.5017)** | **+0.67 (+0.54 to +0.80), t=+10.21** | **−4.33** | **−14.33** | **−19.33** |

Notes:
- The effect is **real and larger than the paper's conservative number** on our coins: pooled AUC gap +0.0232 vs the paper's +0.011 (CI [+0.008, +0.014]); every coin's reversal rate is significantly above 50% (z +7.7 to +24.0). The paper replicates — directionally and then some.
- But the **gross edge is half the paper's peak**: +0.67 bp/trade pooled vs ~1.3 bp. The sign bet wins 52.3% of the time yet pays almost nothing, because the wins are small and the losses are large — exactly the paper's "signal lives in signs, not magnitudes" finding, and exactly why it doesn't pay. Lag-1 autocorrelation is ~0 on the majors (−0.004 to −0.044), confirming the sign/magnitude split.
- **No coin survives any cost bar on the full sample.** Even at the paper's lenient 5 bp, the best coin (PEPE) is −1.92 bp/trade; at the scanner's 15 bp the pooled net is −14.33 bp. Spread is excluded, so true net is worse.
- Pooled z/CI overstate precision slightly (the six coins share the market factor), but every per-coin CI excludes 50% on its own, so the existence claim does not depend on pooling.

### 1.4 The PEPE exception that isn't

PEPE is the only coin whose gross edge looks material (+3.08 bp) — and its second half alone is +7.04 bp/trade (n=21,860, 95% CI +6.18 to +7.90, t=+16.06), which would net **+2.04 bp at the paper's 5 bp cost**. Three reasons not to chase it:

1. **Unstable across halves:** PEPE H1 gross is +0.48 bp vs H2 +7.04 bp — a 14× swing. A stable edge does not do that. The other five coins' halves are all within ~0.6 bp of each other.
2. **Fails every realistic bar anyway:** PEPE H2 nets −7.96 bp at 15 bp and −12.96 bp at 20 bp. Only the paper's 5 bp benchmark (which excludes spread) is cleared, and only in one half.
3. **It is the bid-ask bounce, already measured:** the Guo spillovers test (2026-11-27) found PEPE's 1m lag-1 autocorrelation −0.339 and an implied effective spread of ~0.27% (27 bp) — the "edge" IS the spread. Consistent with that, PEPE's 15m series has ~30% zero-return bars (55,218 usable pairs out of 78,335 — price ticks are coarse relative to the price level), so sign flips among nonzero bars are partly mechanical tick/bounce artefacts. Fading a bounce means paying the spread to collect it.

### 1.5 Magnitude conditioning (|r_t| quintiles, 15m)

Reversal rate rises with the size of the previous move on every coin (Q1 ≈ 49.8–51.6% → Q5 ≈ 52.5–55.6%), consistent with the paper's flow-intensity conditioning (bigger moves reverse more often). But **gross bp/trade does not rise with it** — it is flat to non-monotone (e.g. BTC Q3 +0.51, Q5 +0.04; ETH Q5 −0.07; PEPE Q3 +4.81, Q5 +1.79). Winning the sign bet more often on big moves does not pay more, because the adverse moves are bigger too. No magnitude filter rescues the trade: the best quintile on any major is +1.43 bp (LINK Q4), still below the 5 bp bar.

### 1.6 Results — 1h (does the effect survive to our horizon?)

| Coin | n | Reversal rate | AUC gap | Gross bp/trade | Net @5bp | Net @15bp |
|---|---|---|---|---|---|---|
| BTC | 19,580 | 52.02% | +0.0202 | +0.47 | −4.53 | −14.53 |
| ETH | 19,558 | 52.33% | +0.0233 | −0.33 | −5.33 | −15.33 |
| BNB | 19,466 | 51.52% | +0.0156 | −0.08 | −5.08 | −15.08 |
| PEPE | 15,910 | 53.27% | +0.0327 | +1.11 | −3.89 | −13.89 |
| SOL | 19,325 | 51.84% | +0.0184 | +1.04 | −3.96 | −13.96 |
| LINK | 18,076 | 52.59% | +0.0260 | +1.47 | −3.53 | −13.53 |
| **POOLED** | **111,915** | **52.23% (51.93–52.52)** | **+0.0223** | **+0.58 (+0.10 to +1.07), t=+2.38** | **−4.42** | **−14.42** |

The sign-reversal rate barely decays from 15m to 1h (52.32% → 52.23% pooled) — the paper's "decays within hours" is not visible at 1h on our window — but the gross edge is no bigger (+0.58 bp) and three of six coins are gross-negative at 1h. Same verdict: real, uneconomic.

### 1.7 Kitron verdict

**Replicates as a real effect, fails as a trade — exactly the paper's own conclusion, on our data, with a slightly larger AUC gap and a slightly smaller gross edge.** Close the 15m-reversal door with these numbers. No DSR computed: no variant has a positive net Sharpe to deflate.

---

## 2. Liu & Tsyvinski (2021) weekly momentum + Grobys et al. (2025) update

### 2.1 Paper claims

- Liu, Y. & Tsyvinski, A. (2021). "Risks and Returns of Cryptocurrency." *Review of Financial Studies* 34(6), 2689–2727. BTC Jan 2011–May 2018: a 1-SD rise in this week's return predicts **+3.30% next-week return**; regression coefficient on weekly return **0.20 at 1w rising to 1.62 at 8w** (cumulative future return), R² 0.04 at 1w → 0.02 at 8w; top-tercile weeks average **8.01%/wk next week (t=4.30)** vs bottom tercile 1.10% (t=0.92); top-quintile 11.22% vs bottom 2.60%.
- Grobys, K. et al. (2025). "Cryptocurrency Momentum Has (Not) Its Moments." 30 large caps, Jan 2016–Dec 2023, 416 weekly obs.: full-sample time-series momentum **0.90%/wk, NOT significant**; pre-Jul 2020 1.74%/wk (10% only); **post-Jul 2020 NEGATIVE, not significant**; after trimming the single largest outlier, 1.51%/wk (t=2.63); volatility-scaled momentum **1.86%/wk (5% significant)** on an 8-week vol window.

### 2.2 Replication method (fixed before running)

- Weeks: Monday 00:00 UTC → Sunday, close = last 1h close of the week (≥100 of 168 bars required). Weekly return = log(close_w / close_{w−1})·100 (%). Window Sep 2024–Nov 2026: **115 weeks per coin** (2024-09-09 → 2026-11-16), entirely in Grobys' post-Jul-2020 regime.
- (a) Predictive regressions: next-1w return on current-week return, and cumulative 2w/4w/8w future returns on current-week return (the paper's horizons), OLS with Newey–West HAC SEs (4 lags, or k lags for overlapping k-week sums). Per coin + pooled (689 obs) + pooled coin-demeaned + pooled with a market-factor control (own prior week + equal-weight market prior week).
- (b) Tercile sort on current-week return: mean next-week return by tercile, per coin + pooled.
- (c) Long-top/short-bottom weekly portfolio: each week long the 2 coins with the highest prior-week return, short the 2 lowest, equal weight, hold 1 week. Costs: 0.15% round-trip per changed leg only, on that leg's 0.25-of-capital notional (measured turnover 2.61 legs/week, not assumed). Variants: outlier-trimmed (drop the single largest |market| week, per Grobys) and vol-scaled (signal = r_t / rolling 8w std, per Grobys).
- (d) Power check: daily analogue (1-day return → next-day return), 815 days/coin, 4,889 pooled obs — the test with power if weekly n is too small.
- Split halves for stability. No fitted parameters beyond OLS coefficients.

### 2.3 Results — weekly regressions

| | 1w beta (t) | R² | 8w beta (t) | R² | n |
|---|---|---|---|---|---|
| BTC | +0.130 (+1.31) | 0.0169 | +0.213 (+0.87) | 0.0041 | 114 |
| ETH | +0.115 (+1.58) | 0.0132 | +0.225 (+1.17) | 0.0044 | 114 |
| BNB | −0.012 (−0.12) | 0.0001 | +0.012 (+0.05) | 0.0000 | 114 |
| PEPE | −0.002 (−0.02) | 0.0000 | +0.032 (+0.15) | 0.0001 | 114 |
| SOL | −0.015 (−0.18) | 0.0002 | −0.058 (−0.32) | 0.0004 | 114 |
| LINK | −0.002 (−0.02) | 0.0000 | +0.060 (+0.32) | 0.0004 | 114 |
| **POOLED** | **+0.017 (+0.39)** | **0.0003** | **+0.047 (+0.46)** | **0.0003** | **689** |
| POOLED demeaned | +0.016 (+0.37) | 0.0003 | +0.039 (+0.41) | 0.0002 | 689 |
| POOLED, market control | β_own −0.012 (t=−0.15); β_mkt +0.043 (t=+0.56) | — | — | — | 689 |

Paper comparison: Liu–Tsyvinski's 1w beta is **0.20** (R² 0.04) rising to **1.62** at 8w. Ours is 0.017 at 1w and 0.047 at 8w — an order of magnitude smaller, same sign, nowhere near significant. The only coins with positive 1w betas are BTC/ETH (t +1.31/+1.58, not significant); the other four are exactly zero or negative. Split halves agree: first-half pooled beta −0.005 (t=−0.11), second-half +0.017 (t=+0.23).

**Power:** the pooled weekly SE is 0.043, so the minimum detectable beta at 5% is ≈ 1.96·0.043 ≈ **0.084** — well below the paper's 0.20. Had a Liu–Tsyvinski-sized effect existed in our window, the pooled test would have shown t ≈ +4.6. It shows +0.39. This is a genuine null, not an underpowered one. (Per-coin n=114 alone is weak — SE ≈ 0.09–0.13, MDE ≈ 0.20 — which is why the pooled + daily tests carry the verdict.)

### 2.4 Results — tercile sorts (weekly, mean next-week return)

| | Bottom tercile | Middle | Top tercile | Top − Bottom |
|---|---|---|---|---|
| POOLED (n≈230 each) | −1.13% (t=−1.43) | +0.70% (t=+1.20) | −0.28% (t=−0.42) | **+0.85pp** |
| BTC | −0.55% | — | −0.21% | +0.34pp |
| ETH | −2.51% | — | −0.66% | +1.86pp |
| BNB | −0.74% | — | −0.58% | +0.16pp |
| PEPE | −1.22% | — | −1.28% | −0.06pp |
| SOL | −0.97% | — | −1.31% | −0.33pp |
| LINK | −1.04% | — | −0.04% | +1.00pp |

Paper comparison: Liu–Tsyvinski top tercile **+8.01%/wk** vs bottom **+1.10%/wk** (spread +6.91pp). Ours: top tercile averages **−0.28%/wk** — the "winners" lose money next week. The pooled pattern is non-monotone (middle tercile is the best), which is what noise looks like.

### 2.5 Results — long-top/short-bottom weekly portfolio

| Variant | Gross %/wk (t) | Net %/wk (t) | Ann. Sharpe (net) | Legs changed/wk |
|---|---|---|---|---|
| Raw | +0.289 (+0.90) | +0.192 (+0.59) | +0.40 | 2.61 |
| Raw, outlier-trimmed | +0.423 (+1.34) | +0.326 (+1.03) | +0.70 | 2.59 |
| Vol-scaled (8w vol) | +0.440 (+1.39) | +0.346 (+1.10) | +0.76 | 2.51 |
| Vol-scaled, trimmed | +0.527 (+1.70) | +0.433 (+1.40) | +0.98 | 2.49 |

None of the four variants is significant at 5% (best t=+1.70 gross, +1.40 net). Grobys' full-sample 0.90%/wk was also not significant, and their post-2020 number was negative; ours sits between, at +0.29%/wk gross. The vol-scaled variant is the best of four tries — a multiple-testing caveat applies, and even unadjusted it fails. No DSR computed: no variant has a significant positive Sharpe to deflate.

### 2.6 Results — daily analogue (the powered test)

| | 1-day beta (t) | R² | n |
|---|---|---|---|
| BTC | −0.019 (−0.36) | 0.0004 | 814 |
| ETH | −0.003 (−0.06) | 0.0000 | 814 |
| BNB | +0.033 (+0.90) | 0.0011 | 814 |
| PEPE | +0.029 (+0.67) | 0.0008 | 814 |
| SOL | −0.023 (−0.41) | 0.0005 | 814 |
| LINK | −0.027 (−0.66) | 0.0007 | 814 |
| **POOLED** | **+0.002 (+0.09)** | **0.0000** | **4,889** |

Daily momentum is also exactly zero pooled (t=+0.09), with three coins negative and three positive — the signature of no effect. Pooled daily terciles: bottom −0.13%/day, middle −0.04%, top +0.07% (spread +0.20pp, all t < 1.3). Momentum is dead at the weekly horizon *and* at the daily horizon on our window.

### 2.7 Weekly-momentum verdict

**Dead, as Grobys claims — confirmed on our entirely post-2020 window, with enough pooled power to have detected a paper-sized effect and with the daily analogue agreeing.** The Liu–Tsyvinski numbers (beta 0.20, top tercile +8.01%/wk) do not survive into Sep 2024–Nov 2026 on any of six coins, at any horizon 1–8 weeks, in any variant (raw, demeaned, market-controlled, tercile, portfolio, vol-scaled, outlier-trimmed). Close the weekly-momentum door.

---

## 3. What this means for the literature thread

Lower tier is now **0-for-2 in tradable terms**, matching the top tier (Flores, MDPI, HAR all failed as trades; Guo failed too):

| Item | Replicates? | Tradable? |
|---|---|---|
| Flores harness (#1) | — (harness) | Ensemble fails: purged AUC 0.524–0.529, DSR ~0 |
| MDPI multi-timeframe (#2) | No | Honest AUC 0.534 vs paper 0.6087 |
| HAR-RV (#3) | Yes, as forecaster | No — stop loses to v10 |
| Guo spillovers (#4) | No | Net −23%/day |
| **Kitron 15m reversal (#5)** | **Yes — reversal 52.3%, AUC gap +0.023** | **No — gross +0.67bp vs 15bp cost** |
| **Liu–Tsyvinski weekly momentum (#7)** | **No — beta 0.017 vs 0.20** | **No — portfolio +0.19%/wk net, t=+0.59** |

The honest-centre-of-gravity conclusion from the review stands, now with our own numbers behind both lower-tier items: the two remaining "real" micro-effects in the survey are (a) a reversal that exists but pays 0.67 bp against a 15 bp cost, and (b) a momentum effect that no longer exists at all. Nothing in this track changes the scanner. The only direction the evidence keeps pointing is the one already in the system: magnitude/volatility is predictable (HAR, vol clustering), direction is not — effort belongs in vol sizing and risk, not another direction signal.

## 4. Files & reproducibility

- `common.py` — close-only kline loader (Binance Vision zips), log returns with gap handling, Wilson CI, Mann–Whitney AUC, Newey–West OLS.
- `kitron.py` — Test 1. Run: `python3 kitron.py`. Output: `kitron_results.json` (per-coin + pooled, both horizons, split halves, |r| quintiles).
- `weekly_momentum.py` — Test 2. Run: `python3 weekly_momentum.py`. Output: `weekly_momentum_results.json` (regressions, terciles, 4 portfolio variants, daily analogue, split halves).
- `lower-tier-lit-2026-11-27.md` — this report.
- Seeds: permutation RNG seed 20261127. No fitted parameters in Test 1; Test 2 fits only OLS coefficients on the evaluated sample (no train/test split — the claim is about the population coefficient, and the split-half check agrees).
- Limitations: (1) Kitron's taker-flow conditioning not replicated — taker-buy volume is in our klines but the paper's flow-intensity split was proxied by |r_t| magnitude only; the headline sign test does not need it. (2) Pooled statistics treat coin-bars as independent; per-coin results are the honest unit and agree. (3) Weekly per-coin n=114 is weak alone; the verdict rests on pooled (n=689, MDE 0.084) + daily (n=4,889). (4) Costs exclude spread; including it only strengthens both nulls. (5) PEPE 15m zero-return bars (~30%) dropped — a tick-granularity caveat on the PEPE numbers.
