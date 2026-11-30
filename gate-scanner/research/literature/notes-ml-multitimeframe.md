# Literature survey: ML crypto direction prediction + multi-timeframe models

Survey date: 2026-11-27. Survey only — nothing implemented or tested.
Surveyor: literature-search subagent. Sources: arXiv, Google Scholar, SSRN, MDPI, university dissertation repositories. Abstracts + methods + results tables read, not just titles.

## Our context (for the replicability verdicts)

- Scanner: Gate.io/Binance USDT perpetuals, ML ensemble (XGBoost + LightGBM + LogisticRegression soft vote) + monthly S/R bias, read-only.
- Our own findings on BTC/ETH/BNB spot klines 15m/1h, Sep 2024–Nov 2026: single reversals 48–52%; stacked combos cap ~57–63%, mostly fail holdout; monthly bias = base rate (50.5% vs 51.2%); every ML feature rank-orders next-24h direction the WRONG way (top-decile 24h momentum reverses, 44.8% up); no confidence threshold gives 90% win rate (45.0% overall on 200 simulated points); best AUC 0.594 on n=150 collapses to 0.491 on n=200; gradient boosting 90.0% in-sample → 57.3% out-of-sample.
- Our data for a replication: BTC/ETH/BNB/PEPE/SOL/LINK spot klines, 15m/1h/4h, Sep 2024–Nov 2026. Funding-neutral (no funding history), no order-book depth history, no social/on-chain feeds, no paid data.
- Base rates to beat: next-24h up ~51%; a 90% win rate is the user's (unrealistic) aspiration — no paper below credibly claims anything near it for 24h direction.

## Headline synthesis

The honest literature converges on the same numbers we found ourselves: out-of-sample AUC 0.53–0.61, accuracy 52–56%, and **net-of-costs returns ≈ 0** once realistic fees/spread are charged. The two exceptions that claim real money after costs both change the task, not the model: Guo et al. (2024) use **cross-coin** lagged returns at **1–10 minute** horizons with 5-minute rebalancing, and Yousefnezhad et al. (2026) predict a **rare +5% in 7 days** event, not next-day direction. Nothing in the literature supports a 24h-direction edge large enough to trade on, and several papers explicitly prove the ceiling. The most valuable replication is therefore not a new model but the **validation protocol** (Flores Campins 2026; López de Prado): purged/embargoed CV + Deflated Sharpe Ratio, which is exactly the machinery that collapses flashy in-sample claims.

---

## Ranked candidates

### 1. Multi-timeframe feature engineering (TOP CANDIDATE — directly replicable, our exact setup)

**Citation:** Nagy, K. & Valaskova, K. (?) — "Multi-Timeframe Feature Engineering for Bitcoin Market Prediction: A Price-Level-Agnostic Machine Learning Approach", *Forecasting* 2026, 8(3), 40. DOI: 10.3390/forecast8030040.
**Link:** https://www.mdpi.com/2571-9394/8/3/40

**Claim (with numbers):** 37-feature hierarchical multi-timeframe pipeline, four resolutions (15-min, 4-h, daily, 3-day), BTC Jan 2020–Nov 2025. Expanding-window TimeSeriesSplit (5 folds): Random Forest best ROC-AUC **0.6086**, all five models (LogReg, Decision Tree, Random Forest, XGBoost, LightGBM) **0.57–0.61**. True out-of-sample 2025 holdout (n=1,136): Logistic Regression **0.6087 AUC** — generalisation confirmed. Feature importance: **4h Bollinger Band position and 4h RSI dominate**; all timeframes contribute. Event-driven backtest on 2025 OOS: gross **+35.97% (185 trades, SL 1%, TP 2%, threshold 0.7, Sharpe 0.14)** before costs — authors state **net returns "likely negligible"** after realistic round-trip fees. Central finding, in their words: "models with ROC-AUC ≈ 0.60 cannot reliably generate economically significant returns once transaction costs are accounted for."

**Method (reimplementable):** Per timeframe independently compute RSI, Stochastic RSI, Bollinger Bands, ADX, EMA; normalise to price-agnostic oscillators in [0,1] / ratios (no raw price levels, so features generalise across regimes). Labels by majority vote across **54 stop-loss/take-profit combinations** (not fixed-horizon sign), giving 6,951 balanced samples (48.5% positive). **Critical detail:** higher-timeframe candles are timestamp-shifted by one period before the as-of join (closed candles only) — the authors found an uncorrected multi-timeframe look-ahead bias inflated AUC by **~0.20 points** before correction. This is the single most important implementation warning in the whole survey.

**Data needed vs ours:** Only OHLCV at 15m/4h/daily/3d — **we have 15m/1h/4h; daily and 3d are trivially resampled from 4h**. No funding, depth, sentiment, or on-chain needed. Fully replicable as-is, extended to 6 coins.

**Replicability verdict: REPLICABLE AS-IS** (closest match in the survey to our data and our 15m+4h question).

**Exact test to run:** Build the 37-feature pipeline (or our closest analogue) on BTC/ETH/BNB/PEPE/SOL/LINK; label = majority vote over SL/TP grid (or, as a cheaper first pass, our existing next-24h sign label — report both); expanding-window TimeSeriesSplit 5 folds + a **final untouched 2026 holdout, n≥100 per coin**; report AUC + accuracy + base rate per coin; then event-driven backtest with Gate/Binance taker fees + spread (≥0.10% round trip) and the 1%/2% SL/TP grid. Pass bar: OOS AUC ≥0.60 **on the untouched holdout** AND net-of-cost Sharpe >0.5. Expectation from the paper itself: AUC ~0.60, net ≈ 0 — a null result here would be a *confirmation*, not a failure.

### 2. Cross-cryptocurrency spillovers (TOP CANDIDATE — only peer-reviewed after-costs profit claim; changes the feature set, not the model)

**Citation:** Guo, L., Sang, B., Tu, J. & Wang, Y. (2024). "Cross-cryptocurrency return predictability." *Journal of Economic Dynamics and Control*, 163, 104863. DOI: 10.1016/j.jedc.2024.104863.
**Link:** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3974583 (SSRN WP) / https://research-information.bris.ac.uk/ws/files/416503708/CryptoCrossPredictability.pdf

**Claim (with numbers):** Binance minute-frequency data, 30 coins, 25 Mar 2019–30 Apr 2021. Lagged returns of *other* coins significantly predict a focal coin's return, robust to adaptive LASSO and PCA. Predictability lasts **up to ~10 minutes** (slow information diffusion / limited attention). Long-short portfolio on past returns: **+2.16% per day out-of-sample after transaction costs** (1-min forecasts, rebalance every 5 min); significant at 1%, robust in spot and futures. This is the strongest after-costs number in the survey — and the most horizon-specific.

**Method:** Univariate OLS of focal return on each other coin's lagged return; adaptive LASSO / PCA for the multivariate version; long-short portfolio sorted on past cross-coin returns. Mechanism: common shocks + slow diffusion across a fragmented market (BTC moves first, alts follow with a delay).

**Data needed vs ours:** Minute bars ideally; we have **15m bars** — the 10-minute lead may be *invisible* at 15m resolution. No funding/depth/sentiment needed. Cross-coin features are free from our existing 6-coin store.

**Replicability verdict: REPLICABLE WITH ADAPTATION** — the idea (lagged cross-coin returns as features) ports directly, but the horizon does not: test at 15m lags (does a 15m BTC move predict the next 15m/1h/24h alt move?) and be explicit that a null at 15m does **not** refute Guo (their edge lives under 10 min). Note also our own 30-test batch already found cross-asset direction tests fade (lead-lag ~0, breakout follow-through 44–48%, relative strength ~47–49% at daily/24h scale) — Guo's edge, if real, is intraday-minutes, not 24h.

**Exact test to run:** For each ordered pair (BTC→ETH/BNB/SOL/LINK/PEPE and reverse), regress next-15m and next-1h return on the other coin's lagged 15m return(s), OOS walk-forward, n≥100 per pair, with base-rate and naive (own-lag only) controls; then a pooled long-short paper portfolio rebalanced hourly with 0.10–0.20% round-trip costs. Pass bar: OOS R² > 0 with Diebold-Mariano p<0.05 vs own-lag baseline AND net daily return > 0 after costs. If it fails at 15m, the follow-up is a 1-minute data pull (cheap, Binance public klines) — do not extrapolate a 15m null to "Guo is wrong".

### 3. The validation protocol / negative ceiling (TOP CANDIDATE — not a model, the test harness every other claim must survive)

**Citation:** Flores Campins, J. L. (2026). "Does Algorithmic Directional Trading in Cryptocurrencies Survive Transaction Costs? An Empirical Study with Public Binance Futures Data." Preprint, Oct 2026.
**Link:** https://www.academia.edu/177963091/Does_Algorithmic_Directional_Trading_in_Cryptocurrencies_Survive_Transaction_Costs_An_Empirical_Study_with_Public_Binance_Futures_Data

**Claim (with numbers):** 60 configurations (~45 directional) across 8 categories (supervised ML, genetic algorithms, microstructure, multi-temporal ensembles, latent-state, asymmetric beta, quantised waves, horizon analysis), public Binance Futures data only, walk-forward with horizon-scaled purging, point-in-time universe incl. delisted assets, **0.20% round-trip costs**. Headline: **directional AUC ceiling using OHLCV features ≈ 0.53**; microstructure models best at **0.540**. Horizon analysis: 90-day AUC **0.710 under the legacy (leaky) protocol → 0.644 under correct purging → 0.528 under non-overlapping subsampling** (indistinguishable from chance). Operational backtest **Calmar ratio 0.115**. Best candidate Sharpe 0.237 (N=45 directional trials) → **Deflated Sharpe Ratio 0.0000**. Block bootstrap: no horizon's AUC differs significantly from chance. Conclusion: "no robust directional edge that meets institutional standards" on public data at retail costs; complex systems do not even reach a canonical momentum rule's Calmar of 1.101.

**Method (reimplementable):** Walk-forward + purging + embargo; horizon-scaled purge windows; non-overlapping subsampling as the unbiased estimator; Deflated Sharpe Ratio (Bailey & López de Prado 2014) over the full trial count; block bootstrap significance. Companion framework: López de Prado, *Advances in Financial Machine Learning* (2018), Ch. 7 (labeling), Ch. 12 (CPCV), DSR/PBO — implementable from the book + open-source CPCV implementations (e.g. skfolio `CombinatorialPurgedCV`).

**Data needed vs ours:** Public OHLCV only — **we have everything needed**. No funding/depth/sentiment.

**Replicability verdict: REPLICABLE AS-IS** as a harness, not a signal. This is the paper to replicate *first*: run our current scanner's ML through its protocol before testing any new model.

**Exact test to run:** Take our existing ensemble's OOS predictions; recompute AUC/accuracy under (a) our current walk-forward, (b) purged + embargoed CV, (c) non-overlapping subsampling; compute DSR over the full count of configurations we have ever tried (not just the best one) and block-bootstrap CIs. Pass bar for *any* future model claim: DSR ≥ 0.95 and subsampled AUC CI excludes 0.50. If our current 0.594 (n=150) does not survive this, that is the expected outcome — report it as such.

### 4. Multi-scale TCN for economically significant moves (CANDIDATE — best AUC in survey, but retargets the problem and needs data we lack)

**Citation:** Yousefnezhad, P., Mansourfar, G. & Feizi Derakhshi, M. (2026). "Forecasting Economically Significant Bitcoin Moves: A Multi-Scale TCN with Profit-Optimized Thresholds." arXiv:2608.26174 [q-fin].
**Link:** https://arxiv.org/abs/2608.26174v1

**Claim (with numbers):** Target: will BTC rise **>5% within the next 7 days** (binary, imbalanced — hence AUC not accuracy). Data Feb 2018–Dec 2025, on-chain + market + sentiment. Model: multi-scale TCN with InceptionTCN blocks (dilated convolutions, dilations 1/2/4, horizons 1–4 days), CNN channel attention, adaptive pooling, pairwise ranking loss. **AUC 0.6316, profit 1.703** (profit function units not fully specified in abstract; threshold profit-optimised), beating 5 baselines (ImprovedTCN-GRU, LSTM, TCN, XGBoost, Random Forest). Walk-forward validation claimed.

**Method:** Parallel convolutional branches at multiple dilations fuse short/long horizons; channel attention weights features; ranking loss optimises ordering of up-moves rather than classification error; decision threshold chosen to maximise profit, not accuracy — a genuinely good idea we should steal regardless of the model.

**Data needed vs ours:** On-chain + sentiment feeds — **we do not have these** (no on-chain/social feeds, no paid data). Market/OHLCV part is replicable; the full model is not. Also single-coin (BTC), single regime-spanning period, and the "profit 1.703" is not expressed as a net-of-cost return, so cost survival is unproven.

**Replicability verdict: REPLICABLE WITH ADAPTATION** — reimplement the *architecture idea* (multi-scale dilated TCN + ranking loss + profit-optimised threshold) on OHLCV-only features, retargeted to our horizon (e.g. >+5% within 7 days, or >+3% in 24h), and compare against our XGBoost/LightGBM on the same label. Do not expect the 0.6316 to survive without the on-chain/sentiment features.

**Exact test to run:** Label = close rises ≥5% within next 7 days (base rate first!); OHLCV-only multi-scale TCN (or, cheaper, our existing ensemble on the same label) vs XGBoost baseline; walk-forward, n≥100 positive events; report AUC + precision/recall at the profit-optimised threshold + net return at 0.10–0.20% round-trip costs. Pass bar: OOS AUC ≥0.60 AND profit-optimised threshold beats a fixed 0.5 threshold net of costs. Note: with ~2 years of data, +5%/7d events are rare — check the positive count before building anything.

### 5. The sobering survey (FRAMING CANDIDATE — read it, don't replicate it)

**Citation:** Baquero, C. (2026). "Bitcoin Price Prediction: Peer-Reviewed Evidence and Social Media Discourse." arXiv:2606.00071.
**Link:** https://arxiv.org/html/2606.00071

**Claim (with numbers):** Survey of the peer-reviewed landscape (23 papers discussed in depth, hundreds screened), papers tiered by evaluation rigour (Tier 1 walk-forward, Tier 2 single split, Tier 3 in-sample only — "the vast majority fall into Tier 3"). Headline: **at 1–6 month horizons, no peer-reviewed study has robustly beaten the naive baseline (today's price / zero return) across multiple regimes**; Puoti et al. (2024) walk-forward test of 12 models (ARIMA, Prophet, RF, XGBoost, LSTM, NBEATS…) at 1/7/30-day horizons — **naive models consistently win**, univariate crypto forecasting "essentially comparable to pure noise forecasting". Daily predictability is real but does not extend to hourly or monthly horizons and **may not survive transaction costs**; only 2 of 12 predictive indices in Arain & Snudden (2025) yield significant excess profits, only during large swings; in-sample predictors (Yae & Tian 2022) fail OOS except stochastic stock-market correlation (OOS R² up to **2.7%** for BTC); Cakici et al. (2024, 500+ coins): **OLS beats trees and neural nets OOS** — complexity penalty. Proposes standards: walk-forward, multi-regime holdouts, naive baseline, zero in hyperparameter grids, Diebold-Mariano tests.

**Method:** Systematic categorisation + synthesis; the value is the evaluation-tier framework and the cited primary results, not a new model.

**Data needed vs ours:** None — it is a survey.

**Replicability verdict: NOT A MODEL TO REPLICATE** — use as the standard our replications are judged against. Its Tier 1/2/3 scheme maps directly onto our skepticism filters.

**Exact test to run:** None. Action: adopt its checklist (naive baseline in every report; multi-regime holdout; DM test; zero in the grid) as the acceptance criteria for candidates 1–4 above.

---

## Also examined (supporting / methodology)

### 6. John, Binnewies & Stantic (2024) — broad survey, 2014–2024
" Cryptocurrency Price Prediction Algorithms: A Survey and Future Directions." *Forecasting* 2024, 6, 637–671. DOI: 10.3390/forecast6030034. https://mdpi-res.com/d_attachment/forecasting/forecasting-06-00034/article_deploy/forecasting-06-00034.pdf
Systematic review 2014–2024: statistical → ML → deep learning → transformers/hybrids; parameters incl. sentiment, technicals, blockchain features. Useful as a taxonomy and for the pre-2024 baseline (LSTM/GRU-era claims); superseded as a numbers source by Baquero (2026), which is stricter about evaluation tiers. No single headline number to replicate.

### 7. Wei, M. (2022) — PhD thesis, University of Glasgow
"Essays in cryptocurrencies' forecasting and trading with technical analysis and advanced machine learning methods." https://theses.gla.ac.uk/82986/
Ch. 3: Sullivan et al. (1999) technical-rule universe on 6 coins + index, 2013–2018 — short-term rules beat buy-and-hold, but **none of the top rules survives the Lucky Factors (Harvey & Liu 2021) data-snooping correction**. Ch. 4: large technical+fundamental factor pool 2015–2018; a new Log-price Moving Average (PMA) ratio has significant forecasting ability **after** snooping correction. Ch. 5: ML + narrative sentiment + leverage on BTC.
**Verdict: REPLICABLE WITH ADAPTATION (methodology only).** The Lucky Factors / data-snooping correction is directly applicable to our 30-test batch (we have tried dozens of rules — our "best" needs the same deflation as Flores Campins' DSR). The PMA ratio is a cheap single feature to add to a replication test. The ML+sentiment chapter needs sentiment data we lack.

### 8. Amirshahi, B. (2024) — PhD thesis, Concordia University
"Three Essays on Cryptocurrency Analytics and Forecasting by Using Deep Learning Models." https://spectrum.library.concordia.ca/id/eprint/994075/
25 coins (~75% of market cap); essay 1 volatility (econometrics + DL hybrids), essay 2 per-coin price architectures + Twitter sentiment (sentiment improves prediction for **>70% of coins**), essay 3 **denoising + ML for direction**, tested before/during/after COVID, claimed robust to high volatility with "significantly higher accuracies".
**Verdict: NOT REPLICABLE AS-IS — numbers not verifiable from the abstract/repository page** (no accuracy/AUC figures in the abstract; full text not extracted in this survey). Flagged for two reasons: (a) denoising (wavelet/SSA) applied to the full series before splitting is a classic look-ahead leak — any replication must denoise *inside* each training fold only; (b) the sentiment result needs Twitter data we do not have. Worth a second look only if the full text yields exact OOS numbers and a causal denoising protocol.

### 9. Yang, Q. (2024) — GAS blending ensemble, arXiv:2411.03035
"Blending Ensemble for Classification with Genetic-algorithm generated Alpha factors and Sentiments (GAS)." https://arxiv.org/pdf/2411.03035
Daily BTC trend, 2015–2024 (3,109 days), 34 genetic-algorithm alpha factors + 8 news-sentiment factors, stacked LightGBM+XGBoost+Random Forest, time-series CV. Results: per-class precision **0.48–0.60**, recall **0.45–0.65**, F1 **0.48–0.62** — i.e. ~52–55% accuracy territory, **no overall accuracy or AUC reported**, backtest chart with no cost accounting, no Sharpe. Sentiment from 377k Chinese news items (jin10.com, GPT-3.5 annotated) — not reproducible from our data.
**Verdict: NOT WORTH REPLICATING** — see "not worth it" list. The one stealable idea (genetic-algorithm alpha mining, e.g. `ts_argmin(CumLgReturn_40d)`) is a feature-generation method, not evidence of edge.

### 10. Wavelet–Transformer negative result (Algorithms 2026)
"Algorithmic Complexity vs. Market Efficiency: Evaluating Wavelet–Transformer Architectures for Cryptocurrency Price Forecasting." *Algorithms* 2026, 19, 101. DOI: 10.3390/a19020101. https://mdpi-res.com/d_attachment/algorithms/algorithms-19-00101/article_deploy/algorithms-19-00101.pdf
2.1M-parameter wavelet-enhanced transformer (wavelet-decomposed Fear & Greed Index + technicals) vs ARIMA/XGBoost/LSTM/vanilla Transformer, 513 OOS predictions, 1-day horizon, Diebold-Mariano with HAC variance: **all models fail to beat the O(1) naive persistence baseline (DM +19.13, p<0.001, naive preferred)**; wavelet-transformer RMSE **$2,005 vs naive $1,986 (ratio 1.010)**, at **3,909× the inference time**. Only positional encoding mattered in ablation (−30% RMSE without it).
**Verdict: NOT A MODEL TO REPLICATE — a negative control.** Its value: it kills the "wavelet + transformer" idea with a formal test on the same data diet we would use, and it justifies *not* spending compute on deep architectures. If we test wavelets at all, test the cheap version (DWT features into XGBoost, cf. §"not worth it" DWT-LSTM) with a naive baseline and a DM test, and stop if it does not beat naive.

---

## "Not worth it" list (one line each)

- **Yang (2024) GAS ensemble** — F1 0.48–0.62, no accuracy/AUC, no costs, needs 377k GPT-annotated Chinese news items we cannot reproduce.
- **DWT-LSTM hybrid (ScienceDirect 2024, Bitcoin/Ripple returns)** — "outperforms benchmarks" with no AUC/accuracy in the abstract; best predictor is the Twitter Economic Uncertainty index, which we do not have.
- **DecoKAN wavelet+KAN (arXiv 2512.20028)** — lowest RMSE/MSE claim only, no direction/AUC/costs; interpretability is not edge.
- **WT-ConvLSTM (2024)** — wavelet+ConvLSTM on daily BTC 2018–2023, no OOS accuracy/AUC/cost numbers surfaced; complexity without a tradable metric.
- **Nguyen Thang Son (2026) DBA, RSI-divergence + XGBoost** — 60.68% win rate, +25.5% on $10k in 117 trades, but one coin, one year (Mar 2025–Mar 2026), no cost accounting stated — single-regime, likely overfit.
- **IJEDR (2025) hybrid review + case study** — direction LSTM 52.77% accuracy but XGBoost "R² ≈ 0.99, MAPE ≈ 1.7%" is explicitly **in-sample**; textbook in-sample trap, matches our own 90%→57% collapse.
- **LSTM vs LightGBM note (arXiv 2511.00665, "Technical Analysis Meets ML")** — LSTM +65.23% cumulative in under a year vs buy-and-hold, single split (train 2021–2024, test ETF-approval year 2024), no costs, no DM test — one-regime bull-year result.
- **Nydar/DEV "13,500 fits" blog series (2026)** — XGBoost 54.9% vs LSTM 53.6% vs Transformer 50.1% walk-forward is directionally consistent with the literature, but it is vendor content, not peer-reviewed; cite only as corroboration, never as evidence.
- **Any paper reporting R²/MAPE on price *levels* without a naive baseline** — price-level R² ≈ 0.99 is what a random walk gives you for free; Baquero's Tier 3, ignore on sight.
- **Any "wavelet denoising then predict" paper that denoises before the train/test split** — leakage by construction; Amirshahi essay 3 is the live suspect until its protocol is verified causal.

## What to do next (for the parent agent, not this survey)

1. **First:** replicate Flores Campins' protocol on our *existing* ensemble (purged CV + DSR + non-overlapping subsampling). Cost: hours, no new model. This sets the bar every later claim must clear.
2. **Second:** replicate the MDPI multi-timeframe pipeline (candidate 1) — it is our exact data and horizon, and its own authors expect a net-zero outcome, so a null confirms the literature rather than disappointing it.
3. **Third:** test Guo cross-coin lags at 15m (candidate 2); if null, pull 1-minute klines before concluding.
4. **Only then:** the multi-scale TCN retarget (candidate 4), OHLCV-only, on the >5%/7d label.
5. **Do not build:** GAS, DWT-LSTM, DecoKAN, wavelet-transformer, or any denoising-first pipeline without a causal protocol.

## Method note / limitations of this survey

- ~10 papers examined in depth (abstracts + methods + results tables); Baquero (2026) and John et al. (2024) surveys were used to triangulate the wider field (hundreds of papers, mostly Tier 3 in-sample).
- Several 2026 papers are very recent preprints (Flores Campins, Yousefnezhad, Baquero) — not yet peer-reviewed; their numbers are taken as reported, not independently verified.
- Amirshahi (2024) full text was not extracted — verdict is provisional on the abstract only.
- No paper in the survey claims a 24h-direction win rate above ~60%, and none claims anything near 90%. The user's $100k goal does not change that; if anything it raises the bar for what counts as evidence.
