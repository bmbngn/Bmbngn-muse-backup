# Literature survey — crypto microstructure / order-flow & volatility-magnitude prediction

Survey only, 2026-11-27. No implementation, no testing.
Context: Gate.io/Binance USDT-perp scanner (ML ensemble + monthly S/R, read-only).
Our own findings on BTC/ETH/BNB spot klines 15m/1h, Sep 2024–Nov 2026:
direction is ~coin-flip (48–52% single patterns, 57–63% stacked combos mostly failing
holdout, monthly bias = base rate, ML feature ranking reverses, no 90% win rate,
best ML AUC 0.594 n=150 → 0.491 n=200). The ONE replicated finding is MAGNITUDE:
top-quartile vol day → 31.1% chance ≥3% move next day vs 20.5% base;
top-decile volume day → 35.9% vs 19.8% (direction still ~50/50).
So: prioritise magnitude/volatility methods usable for position sizing / stop placement,
not direction. Be sceptical — user is desperate for $100k, flashy claims are most
dangerous here.

Our data: BTC/ETH/BNB/PEPE/SOL/LINK spot klines 15m/1h/4h, Sep 2024–Nov 2026.
Funding-neutral (no funding history), NO order-book depth history, NO social/on-chain
feeds, NO paid data. Free sources that DO exist: Binance public klines
(`taker_buy_base_asset_volume` on perp klines, `taker_buy_volume` on spot klines),
Binance Vision historical aggTrades/klines (free bulk download), Binance public
funding-rate history endpoint (`/fapi/v1/fundingRate`, free, no key), Binance public
open-interest history (`/fapi/v1/openInterestHist`, free, no key). Live L2 depth is
free via websocket but has NO history — it can only be collected forward.

Scepticism filters applied: in-sample-only, no out-of-sample, no costs, one coin /
one regime, tiny edge after costs → flagged and down-ranked.

---

## RANKED CANDIDATES (best first)

### #1 — HAR-RV: Corsi (2009) — the benchmark magnitude model
- **Citation:** Corsi, F. (2009). "A Simple Approximate Long-Memory Model of Realized
  Volatility." *Journal of Financial Econometrics* 7(2), 174–196.
  doi:10.1093/jfinec/nbp001. https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf
- **Claim (numbers):** On S&P 500 futures (1990–2007, n=4,344 days), HAR with
  1,000-day rolling re-estimation beat AR(1)/AR(3) at 1-day, 1-week, 2-week horizons
  OOS and matched long-memory ARFIMA with far fewer parameters. Weights
  β_d=0.372, β_w=0.343, β_m=0.224. Independent BTC replication (OrderBlock.net,
  Binance BTCUSDT Oct 2020–Oct 2026, 2,191 days, 500-day rolling window, 1,669 OOS
  forecasts): HAR RMSE 1.13pp vs 1.31pp yesterday-only (−14%) and 1.24pp 22-day mean
  (−9%); Mincer–Zarnowitz R² 0.258 vs 0.246 (yesterday) / 0.124 (22-day mean).
  https://orderblock.net/blog/har-volatility-forecast-for-stops
  NOTE: the R² gain over yesterday-only is small — most of the signal is plain
  vol clustering, which we already replicated. HAR's value is the *formalisation*
  (3 horizons, 4 parameters), not a new edge.
- **Method:** Daily realised volatility RV_t = sqrt(Σ intraday squared log-returns).
  Regress RV_{t+1} = c + β_d·RV_t + β_w·mean(RV_{t-4..t}) + β_m·mean(RV_{t-21..t}) + ε,
  OLS, rolling window. Log-HAR variant regresses log RV (better for fat tails).
- **Data needed vs ours:** Intraday returns only. REPLICABLE AS-IS from our 15m/1h
  klines (RV from 1h returns within each UTC day; 15m gives finer RV). No new feed.
- **Verdict:** REPLICABLE AS-IS. Highest priority — cheapest test, directly targets
  our one replicated finding, and gives a principled stop/position-size input
  (forecast σ → stop = k·σ̂, size ∝ 1/σ̂).
- **Exact test:** Per coin (BTC/ETH/BNB first, then PEPE/SOL/LINK): build daily RV
  from 1h log-returns; train on first ~60% (or 500-day rolling), OOS on remainder
  (n≥100 days per coin, report per coin, not pooled). Baselines: yesterday-only,
  22-day mean, GARCH(1,1). Metrics: OOS RMSE/MAE, MZ R², Diebold–Mariano vs
  baselines. Then the *decision* test (separate): does a HAR-σ-scaled stop
  (e.g. stop = 1.5× forecast daily σ) beat our current v10 vol-scaled stop on
  survival / R-multiple? Report hit rate of P(|next-day move| ≥3%) in top-quartile
  forecast-σ days vs base rate, with n and 95% CI. Direction is NOT the target.

### #2 — HAR with jumps / signed jumps / HARQ: Hu et al. (2019/2021); Shen et al. (2019)
- **Citation:** Hu, J., Härdle, W.K. & Kuo, W. "Risk of Bitcoin Market: Volatility,
  Jumps, and Forecasts." arXiv:1912.05228 (Dec 2019, v3 Dec 2021).
  https://arxiv.org/abs/1912.05228
  Shen, D., Urquhart, A. & Wang, P. "Forecasting the Volatility of Bitcoin: The
  Importance of Jumps and Structural Breaks." SSRN 3449756 (2019), *European
  Financial Management* forthcoming. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3449756
- **Claim (numbers):** Hu et al., BTC 5-min returns 2017–2020: up to 68% of days
  contain jumps, but jumps contribute little to variance. Full-sample: future RV
  positively related to downside risk, negatively to positive jumps. Rolling
  90-day-window OOS: for LONG horizons (30d) modelling jumps + signed estimators
  improves accuracy and gives extra utility up to **19 bps/year**; for SHORT
  horizons plain HAR is best — jumps add nothing. Shen et al.: among 18 HAR
  variants OOS, **HARQ-F-J** (HAR with measurement-error correction + jumps, at
  daily/weekly/monthly horizons) is superior; HAR models with structural breaks
  beat those without at all horizons. NOTE: 19 bps/year is trivially small as a
  trading edge — this is a risk-management refinement, not alpha.
- **Method:** Decompose RV into continuous part (bipower variation) + jump part
  (thresholded jump estimator, Corsi et al. 2010, to fix consecutive-jump bias);
  split into realised semi-variances (upside/downside) and signed jumps
  (positive-jump vs negative-jump components). HAR-CJ / HAR-SJ regressions add
  these as regressors at d/w/m horizons. HARQ adds RV measurement-error term
  (realised quarticity).
- **Data needed vs ours:** Intraday returns only (5-min ideal; 15m workable, noisier
  jump detection). REPLICABLE AS-IS from our klines; 15m bars make the jump
  threshold coarser — report sensitivity 15m vs 1h.
- **Verdict:** REPLICABLE AS-IS (with 15m caveat). #2 because it is the direct
  extension of #1 and tests whether jump decomposition beats plain HAR *on our
  horizon* (24h setups). Expect the Hu result: no gain at 1-day horizon.
- **Exact test:** Same OOS design as #1 (rolling 90-day window per Hu, plus
  500-day window; n≥100 OOS days/coin). Compare HAR vs HAR-CJ vs HAR-SJ vs
  HARQ-F-J on 1-day and 7-day RV forecasts (RMSE, MZ R², DM test). Also test the
  directional-jump claim: do positive jumps predict *lower* next RV (Hu's sign)?
  Pre-register: HAR-J wins only if it beats HAR by >5% RMSE OOS on ≥2 of 3 coins.

### #3 — Volume-augmented volatility: unexpected volume predicts RV
- **Citation:** Conlon, T., Corbet, S. & McGee, R.J. (2024). "The Bitcoin
  volume-volatility relationship: A high frequency analysis of futures and spot
  exchanges." *International Review of Financial Analysis* 91, 105752.
  https://ideas.repec.org/a/eee/finana/v91y2024ics105752192300529x.html
  Balcilar, M., Bouri, E., Gupta, R. & Roubaud, D. (2017). "Can volume predict
  Bitcoin returns and volatility? A quantiles-based approach." *Economic Modelling*
  64, 74–81. https://ideas.repec.org/a/eee/ecmode/v64y2017icp74-81.html
  See also volume-volatility MDH paper, *European Journal of Finance* (2025):
  volume is a significant predictor of volatility (esp. with structural breaks
  and fat-tailed errors) even though MDH itself is rejected.
  https://www.tandfonline.com/doi/full/10.1080/1351847X.2025.2453732
- **Claim (numbers):** Conlon et al., BTC daily RV from high-frequency data across
  5 spot exchanges + CME futures, Jan 2017–Mar 2021: **unexpected spot volume
  explains ~20% of daily variation in spot RV**; expected and unexpected CME
  futures volume play a very limited / even calming role. Balcilar et al.
  (nonparametric causality-in-quantiles, Dec 2011–Apr 2016): volume predicts
  RETURNS except in bear/bull regimes, but **volume does NOT predict volatility
  at any quantile** — direct contradiction on the vol question, older sample.
  Our own finding sides with Conlon: top-decile volume day → 35.9% chance of
  ≥3% move next day vs 19.8% base. The disagreement is a regime/sample warning.
- **Method:** Decompose daily log-volume into expected (ARIMA forecast) vs
  unexpected (residual) components; regress daily RV (or log RV) on unexpected
  volume (+ HAR terms as controls). MDH framing: volume proxies information flow.
- **Data needed vs ours:** OHLCV only — volume is in our klines. REPLICABLE AS-IS.
  No new feed. (Spot volume only; futures-volume split in Conlon is not available
  to us — test spot-only version.)
- **Verdict:** REPLICABLE AS-IS. #3 because it directly formalises our own
  top-decile-volume finding and may add to HAR (#1) as one extra regressor.
- **Exact test:** Per coin: ARIMA( p,d,q ) on log daily volume (fit on train only);
  unexpected volume = residual. OOS (n≥100 days/coin): HAR vs HAR+unexpected-volume
  (and HAR+raw-volume-decile) on next-day RV and on P(|move|≥3%). Report DM test
  and the decile hit-rate table with base rates. Pre-register: wins only if it
  beats HAR by >5% RMSE or lifts the ≥3%-move hit rate by >5pp OOS on ≥2 coins.
  Also run the Balcilar check: does volume predict *signed* return? Expect no.

### #4 — VPIN / taker-flow toxicity: predicts |return| and jumps, NOT direction
- **Citation:** Easley, D., López de Prado, M. & O'Hara, M. (2012). "Flow Toxicity
  and Liquidity in a High Frequency World." *Review of Financial Studies* 25(5)
  (VPIN original). Crypto validation: Abad, D. et al. (2025) — VPIN on crypto
  markets (cited in practitioner replication below); Easley et al. (2024) Roll /
  VPIN / Amihud on Binance 1-min bars, BTC/ETH/XRP/SOL/ADA, Jan 2021–Jul 2023.
  Kitvanitphasu, A. et al. (2026). "Bitcoin wild moves: Evidence from order flow
  toxicity and price jumps." *Research in International Business and Finance* 81,
  103163. https://ideas.repec.org/a/eee/riibaf/v81y2026ics0275531925004192.html
  Practitioner walk-forward replication: https://medium.com/coinmonks/i-used-a-2012-market-microstructure-paper-to-find-alpha-in-btc-it-worked-but-its-dying-500f9bc0fc94
- **Claim (numbers):** Easley et al. (2024): random forest on 5 microstructure
  measures (Roll, Roll-impact, Kyle's λ, Amihud, VPIN, 50/100-bar windows) calls
  the sign of the change in realised volatility 1,500 bars ahead with accuracy
  **0.56–0.58 vs 0.50 coin-flip** — but a careful re-derivation shows the top
  feature (Roll) is mostly a scaled current-volatility proxy, i.e. the model
  rediscovers vol clustering. Crypto VPIN averages 0.47 vs 0.22 in E-mini/crude
  (partly an estimator artefact of bulk classification). Kitvanitphasu et al.:
  VPIN **significantly predicts future price jumps** (VAR, Jiang–Oomen jump test),
  with positive serial correlation in VPIN and jump size. Practitioner BTC-perp
  test (1-min klines Jan 2024–Feb 2026, 26 months, walk-forward): VPIN-spike +
  buy-heavy flow ("follow smart money") +59.4 bps/trade gross, **+31.4 bps net**
  (t=8.68), mean OOS Sharpe 0.88, 102 trades — BUT decaying fast: 2024 +82 bps/trade,
  2025 +38 bps, 2026 YTD +12 bps; works on BTC only. A second independent test
  (Aug 2026 sweep) found VPIN gave **no warning** and only a 1.4× lift overall.
  Verdict on direction: weak, decaying, BTC-only.
- **Method:** Cut trade tape into equal-volume buckets V (= ADV/50, n=50 buckets);
  VPIN = mean over last n buckets of |buyVol − sellVol| / V. Needs signed volume:
  on Binance this is OBSERVED, not inferred — perp/spot klines carry
  `taker_buy_base_asset_volume` (buy = taker buy; sell = total − taker-buy).
  Signed flow imbalance = (buy−sell)/(buy+sell) per bar is the directional cousin.
- **Data needed vs ours:** Signed volume per bar. ADAPTABLE: our spot klines
  already contain taker-buy volume if downloaded with that field (Binance spot
  klines carry `taker_buy_volume`; check our stored klines — if absent, re-pull
  from Binance Vision, free). For perps, `/fapi/v1/klines` is free but our
  scanner is funding-neutral by design; a VPIN test needs a fresh pull, not a
  new paid feed. NO order-book depth needed for VPIN itself.
- **Verdict:** REPLICABLE WITH ADAPTATION (verify taker-buy field in stored data;
  else re-pull free). Ranked #4 — and ONLY for magnitude/jump prediction, not
  direction. The directional "follow smart money" variant is a known-decaying edge
  and must not be sold as a direction signal.
- **Exact test:** Per coin, 1h bars (and 15m): build VPIN (V = ADV/50, n=50) and
  signed-flow imbalance from taker-buy volume. OOS walk-forward, n≥100 jump/big-move
  events: (a) does top-decile VPIN predict next-24h |return| / P(|move|≥3%) vs base
  rate? (b) does it predict Jiang–Oomen jumps next day? (c) directional test:
  VPIN-spike + buy-heavy → next-24h sign, hit rate vs 50% with costs (0.1% round
  trip) — expect failure, report it. Report per coin; BTC-only success = fail.

### #5 — SA-Log-HAR: cross-asset volatility spillovers (complex HAR extension)
- **Citation:** "A Predictive Framework Integrating Multi-Scale Volatility
  Components and Time-Varying Quantile Spillovers: Evidence from the
  Cryptocurrency Market." arXiv:2507.22409 (Jul 2025).
  https://arxiv.org/pdf/2507.22409
- **Claim (numbers):** 5-min data, 6 coins (BTC, DASH, ETH, LTC, XLM, XRP),
  Binance, Mar 2019–Mar 2025, last 300 days OOS. SA-Log-HAR (state-adaptive
  Log-HAR + time-varying quantile spillover features) outperforms benchmark HAR
  variants in-sample and OOS, "particularly in capturing extreme volatility and
  tail risks", confirmed by Model Confidence Set and OOS R² tests. No single
  headline R²/AUC number quoted in the abstract — the gains are relative and
  concentrated in tails. FLAG: complexity without a headline number; tail gains
  are exactly where OOS samples are thinnest (n of extremes is small).
- **Method:** Compute log-RV per coin; estimate Diebold–Yilmaz-style quantile
  spillover indices (who transmits vol to whom, in each tail quantile, time-varying);
  feed spillover features into an extended Log-HAR. State-adaptive = spillover
  weights vary with market state.
- **Data needed vs ours:** Intraday returns for ≥6 coins simultaneously.
  REPLICABLE WITH ADAPTATION from our klines (we have 6 coins, 15m/1h — spillover
  estimation on 15m is coarser than their 5-min but feasible). No new feed.
- **Verdict:** REPLICABLE WITH ADAPTATION, but #5 — only after #1–#3. Complexity
  is high, headline gain is vague, and our own 30-test batch already found
  cross-asset vol spillover (65–68% market-wide) — the marginal value over a
  simple market-wide vol factor (already in v10 stops) is unproven.
- **Exact test:** Same OOS design as #1 (last 300 days OOS, n≥100/coin). HAR vs
  Log-HAR vs SA-Log-HAR (spillover from BTC/ETH/BNB RV only, to keep it cheap).
  Metrics: OOS RMSE/MZ R² overall AND on top-decile RV days only (the claimed
  tail edge). Pre-register: wins only if tail-day RMSE improves >10% OOS.

---

## EXAMINED BUT NOT RECOMMENDED (ranked out)

### #6 — Cont, Kukanov & Stoikov (2014): Order Flow Imbalance (OFI)
- **Citation:** Cont, R., Kukanov, A. & Stoikov, S. "The Price Impact of Order Book
  Events." *Journal of Financial Econometrics* 12(1), 2014. arXiv:1011.6402.
  https://arxiv.org/html/1011.6402v3
- **Claim:** OFI (signed sum of best bid/ask size changes: adds − cancels ± trades)
  explains **contemporaneous** mid-price change with average R² ≈ 0.65 across
  50 US stocks; price-impact slope β ≈ c/depth. This is the foundational OFI paper.
- **Why ranked out:** CONTEMPORANEOUS ≠ PREDICTIVE. The R²≈0.65 is same-interval
  explanation (when the ask is eaten, that IS the move) — a near-mechanical
  identity, not a forecast. Predictive R² (next-interval return on this-interval
  OFI) collapses to ~0.0003–0.05 in honest replications. Also needs full L2
  event stream (adds/cancels/trades at best bid/ask) — we have NO L2 history;
  live websocket collection would take months to build a 24h-horizon sample,
  and our horizon is 24h, not seconds. The 3-second horizon in the literature
  is unusable for a 24h scanner anyway.
- **Verdict:** NOT REPLICABLE HERE (no L2 history; wrong horizon; contemporaneous).

### #7 — Bieganowski & Ślepaczuk (2026): explainable LOB microstructure, CatBoost + SHAP
- **Citation:** Bieganowski, B. & Ślepaczuk, R. "Explainable Patterns in
  Cryptocurrency Microstructure." arXiv:2602.00776 (Aug 2026).
  https://arxiv.org/html/2602.00776
- **Claim:** 1-sec Binance Futures LOB + trades, BTC/LTC/ETC/ENJ/ROSE, Jan 2022–
  Oct 2025; CatBoost with direction-aware GMADL loss, time-series CV; same
  features (OFI, spread, VWAP-to-mid deviation) dominate SHAP across assets;
  "conservative top-of-book taker backtest" tradable. No headline accuracy/AUC
  in the abstract; an independent replication of this paper's setup found
  3s direction accuracy 0.542, IC 0.135, and NO profitable threshold at any
  horizon once a 10 bps retail round-trip fee is applied (best case −8.97 bps/trade).
- **Why ranked out:** 3-second horizon — four orders of magnitude from our 24h
  horizon; needs 1-sec LOB history we do not have and cannot buy; signal is real
  but unmonetisable at retail fees. The SHAP universality finding is interesting
  science, not a scanner input.
- **Verdict:** NOT REPLICABLE HERE (needs 1-sec LOB history; wrong horizon; fees kill it).

### #8 — DeepLOB / Transformers vs LSTMs on LOB (Zhang et al.; ICLR 2025 submission)
- **Citation:** Zhang, Z. et al. DeepLOB (CNN on LOB states). Follow-up:
  "Transformers versus LSTMs for Electronic Trading" (ICLR 2025 under review),
  Binance LOB data. https://openreview.net/pdf/06f4232517e3c80aef7d6c683719114e1f037413.pdf
  See also "Exploring Microstructural Dynamics in Crypto LOBs" arXiv:2506.05764.
- **Claim:** DLSTM mid-price movement accuracy **63.73–73.31%** on Binance LOB;
  LSTM OOS R² ≈ 11.5% on mid-price differences; Transformers 10–25% lower error
  than LSTMs on absolute price (authors: "not sufficiently reliable for trading").
  The LOB-dynamics paper (Bybit 100ms snapshots) finds simpler models (logistic /
  XGBoost) match or beat DeepLOB once preprocessing is equalised.
- **Why ranked out:** Accuracy numbers are on 100ms–multi-second LOB snapshots,
  not 24h closes; no costs in the headline accuracy; needs LOB snapshots we do
  not have; and the "simpler beats deep" result undercuts the case for building it.
  Also directly conflicts with our own finding that ML combinations collapse OOS
  (0.594 → 0.491 AUC) — a 73% LOB accuracy at seconds horizon says nothing about
  24h direction.
- **Verdict:** NOT REPLICABLE HERE (needs LOB snapshots; wrong horizon; headline
  accuracy is horizon-mismatched and cost-free).

### #9 — Funding-rate extremes as contrarian signals (conflicting evidence)
- **Citation:** "Extreme Perpetual Futures Funding and Subsequent Bitcoin Returns:
  Intraday Evidence from Binance." *Adv. Int. J. Multidisc. Res.* 4(4), 2026.
  https://www.aijmr.com/papers/2026/4/1493.pdf
  Counter-evidence: MarketTrace (789 days, 6 coins, as-of percentiles):
  https://markettrace.ai/blog/funding-rate-extremes ; IQTrend (500k funding
  payments 2020–2026): https://iqtrend.com/blog/funding-rate-explained/
- **Claim:** The journal paper: extreme NEGATIVE funding (bottom decile of trailing
  180-day distribution, Binance BTCUSDT perp Sep 2019–Aug 2026) → mean +0.506%
  next-24h return, significant (t/Wilcoxon/directional tests, FDR-robust);
  extreme positive funding → no comparable effect. Directly contradicted by the
  two independent datasets: MarketTrace — funding ≤p10 → ≈0% median 72h return
  on all 6 coins (n=622 episodes); funding ≥p90 → BTC −1.18% median 72h (n=37),
  alts +0.7–1.7% (sign flips by coin). IQTrend — very negative funding → price
  higher after 7d only 40% vs 45% baseline, median −3.6% (i.e. NEGATIVE funding
  predicted *continuation down*, the opposite of the squeeze story). A 2017–18
  BitMEX test found ~47–53% success — coin flip.
- **Why ranked out:** Three datasets, three answers; the positive claim comes from
  the weakest venue (low-tier journal, single coin, mean returns dominated by
  fat tails). Funding is also a *coincident crowding gauge*, not a leading signal:
  funding level is highly predictable period-to-period, price is not. Data IS
  free (Binance `/fapi/v1/fundingRate`), so it is cheap to test — but as a
  *context flag* (fragility), not a direction trigger, and only after #1–#5.
- **Verdict:** REPLICABLE WITH ADAPTATION (free funding history exists; we
  currently hold none) — but EXPECTED VALUE LOW, evidence contradictory.
  Test if cheap: as-of decile funding → next-24h return, non-overlapping episodes
  only, medians + hit rates (not means), n≥100 episodes, per coin.

### #10 — GARCH-family horserace (Chi & Hao 2020; Naimy & Hayek 2018)
- **Citation:** Chi, Y. & Hao, W. "A Horserace of Volatility Models for
  Cryptocurrency: Evidence from Bitcoin Spot and Option Markets" (Sep 2020).
  Naimy, V.Y. & Hayek, M.R. (2018). "Modelling and predicting the Bitcoin
  volatility using GARCH models." *Int. J. Math. Modelling & Numerical
  Optimisation* 8(3), 197–215.
- **Claim:** GARCH/EGARCH beat HIST/EMA/ARCH in- and out-of-sample on BTC spot
  (Aug 2017–Mar 2020, minute data); EGARCH asymmetry term positive and
  insignificant (no leverage effect in BTC, unlike equities). Naimy & Hayek:
  EGARCH(1,1) beats GARCH(1,1) and EWMA in- and OOS. No headline R² given;
  GARCH is "hard to beat" as a parsimonious benchmark.
- **Why ranked out (as a standalone):** GARCH(1,1) on daily closes uses ONE number
  per day (squared close-to-close return) to infer volatility; HAR (#1) measures
  it directly from intraday data and dominates it in the literature. GARCH is
  still worth including as a *baseline* in the #1 test (it costs 5 lines), not
  as its own project. Also: single-coin, pre-2021 samples; BTC's lack of a
  leverage effect means equity-style EGARCH intuition does not transfer.
- **Verdict:** REPLICABLE AS-IS (daily closes only) — include as baseline in #1,
  not a separate candidate.

### #11 — Liquidation cascades / Slippage-at-Risk (descriptive, not predictive)
- **Citation:** Garcia Seuma, R. "Measuring the engine of a liquidation cascade:
  subcritical branching inside a first-order transition." arXiv:2608.03616
  (Aug 2026). http://arxiv.org/pdf/2608.03616v1
  Sepper, O. "Slippage-at-Risk (SaR): A Forward-Looking Liquidity Risk Framework
  for Perpetual Futures Exchanges." arXiv:2603.09164 (Mar 2026).
  https://arxiv.org/pdf/2603.09164
- **Claim:** 7 cascades 2022–2025; Oct 2025 crash branching ratio λ≈0.1–0.2
  (deeply subcritical); 88% of post-onset forced selling within 30 min; OI clears
  25–70%; severity = shock × map-in-path × liquidity withdrawal, NOT a diverging
  multiplier; "none of the scalar pre-state measures we can construct grades"
  severity — i.e. NO pre-cascade predictor was found. SaR: order-book-derived
  forward slippage quantiles; validated as a *leading indicator of systemic
  stress* on Hyperliquid data incl. Oct 10 2025, but as a risk metric, not a
  dated return forecast.
- **Why ranked out:** The cascade paper's own conclusion is that pre-state
  prediction fails (falsifiable predictions fail at power ≥0.96). SaR needs live
  L2 depth (no history). Liquidation-cluster "heatmaps" (CryptoQuant etc.) are
  modelled from OI + assumed leverage, not observed positions — relative weight
  only, and no peer-reviewed OOS hit rate exists. Useful as a *risk context*
  (don't enter into a cascade), not as a scanner signal.
- **Verdict:** NOT REPLICABLE HERE as a predictor (no pre-state signal found by
  the authors themselves; SaR needs live L2).

### #12 — Anastasopoulos et al. (2026): world order flow prices the crypto cross-section
- **Citation:** Anastasopoulos, A., Gradojevic, N., Liu, F., Maynard, A. &
  Tsiakas, I. (2026). "Order flow and cryptocurrency returns." *Journal of
  Financial Markets* 79, 101047. https://ideas.repec.org/a/eee/finmar/v79y2026ics1386418126000029.html
  Dissertation (open access, full methods): Anastasopoulos, A. (2025). "Three
  Essays on Order Flow and Cryptocurrency Returns." Univ. of Guelph.
  https://atrium.lib.uoguelph.ca/server/api/core/bitstreams/bae607b2-3fff-401a-8412-c34569fd5f98/content
- **Claim:** World order flow (log buy-volume minus log sell-volume, summed over
  11 fiat currencies, scaled by trailing 30-day σ) explains R̄²=10.4% daily /
  19.6% weekly in-sample (84 coins, Feb 2018–Jun 2022); +1σ flow → +2.2% same-day
  return. Lagged flow's predictive coefficient collapses once yesterday's return
  is controlled; the *residual* permanent component persists to a week. ML
  long-short portfolios on daily order flow: alpha up to **0.79%/day, annualised
  Sharpe 3.63** — FLAG: 0.79%/day is ~7× the market's daily mean and Sharpe 3.63
  on a cross-section that excludes dead coins (survivorship: balanced panel of
  84 coins that lived from 2018) is not credible as a live expectation; treat as
  an upper bound from an in-sample-flavoured design, not a forecast.
- **Why ranked out (for us):** The predictive leg is the weakest part (lagged
  coefficient collapses; the alpha comes from ML on contemporaneous-ish daily
  flow across 84 coins). Replicating "world" flow needs buy/sell volume split
  across 11 fiat pairs on multiple exchanges — we have USDT spot only. The
  single-asset USDT-flow version IS testable and is essentially #4 (VPIN/signed
  flow) at daily frequency — test that instead, cheaper.
- **Verdict:** NOT REPLICABLE AS-IS (needs 11-currency multi-exchange flow);
  single-asset USDT analogue = #4, test there.

### #13 — Path signatures for regime detection (Naredla 2026)
- **Citation:** Naredla, V. "Path Signatures for Regime Detection in Cryptocurrency
  Markets: A Rough-Path Framework Using Spot, Perpetual Basis, and Funding Rates."
  *NHJ* (2026). https://nhsjs.com/wp-content/uploads/2026/08/Path-Signatures-for-Regime-Detection-in-Cryptocurrency-Markets-A-Rough-Path-Framework-Using-Spot-Perpetual-Basis-and-Funding-Rates.pdf
- **Claim:** Truncated path signatures (depth 3, 168h windows, BTC+ETH returns +
  RV proxy + perp-spot basis + 8h funding), SVD → logistic regression, purged
  walk-forward with 168h embargo: competitive with HAR-RV on forward-vol
  tercile classification (24/72/168h), best test accuracy at 168h; best average
  precision on prospective top-decile forward-vol events 2023–2026; cleanest
  event-localised signals on 6 regime shifts (detects SVB/USDC depeg ±4h,
  correctly abstains on BTC ETF approval). Explicitly: "signatures do not solve
  directional return prediction at sub-daily horizons."
- **Why ranked out (for now):** Honest paper, real walk-forward, magnitude-focused
  — but needs funding + basis history we do not hold, signature machinery is
  heavy, and its edge over HAR-RV is "competitive", not a step-change. Revisit
  only if #1–#3 show HAR works and we want a regime overlay.
- **Verdict:** REPLICABLE WITH ADAPTATION (needs funding/basis pull, free) —
  DEFERRED, after #1–#3.

### #14 — Hawkes-process jump timing (dissertation, Astaburuaga 2026) — negative result, useful
- **Citation:** Astaburuaga Corveleyn, D.A. (2026). "Intraday Jump Information and
  Realized-Volatility Forecasts." MSc/thesis, Univ. Técnica Federico Santa María.
  https://repositorio.usm.cl/bitstreams/3ff874e2-bdce-47c3-8970-ce3cef36eb66/download
- **Claim (NEGATIVE, and therefore valuable):** Hawkes processes fitted to 5-min
  BTC jumps (Binance), expected next-day jump count added to HAR-CJ, matched
  rolling origins: closing intraday intensity cuts squared-log error by **1.16%**
  and relative squared error by 4.67% — but a decayed jump count with tuned memory
  does equally well, so estimating the Hawkes process is unnecessary; recent
  variance of ALL returns cuts error 12–13% and adding jump intensity adds
  nothing significant; gains do not hold at 7/30 days, are limited on ETH/LTC,
  and do not translate into economic advantage.
- **Why included:** A clean, recent, honest null — it tells us NOT to build a
  Hawkes jump-timing model. The 12–13% gain from "recent variance of all returns"
  is just HAR/vol-clustering again (#1).
- **Verdict:** NOT WORTH BUILDING. Read as a guardrail for #2: if HAR-J's gain is
  ~1%, drop it.

### #15 — Frontiers microstructure-alpha paper (2026) — the leakage-controlled null
- **Citation:** "Microstructure alpha: hierarchical learning and cross-asset
  transfer in cryptocurrency markets." *Frontiers in Blockchain* (2026).
  https://www.frontiersin.org/journals/blockchain/articles/10.3389/fbloc.2026.1811716/full
- **Claim:** 3,417,972 minute bars, 6 coins × spot+perp on Binance, Aug 2025–Feb
  2026, 9 microstructure measures, purged walk-forward, costs included: all
  features stably selected at minute frequency (spread proxies + RV most robust),
  BUT gradient-boosted models **overfit severely under proper leakage controls
  and no strategy survives realistic exchange fees**; models trained on one coin
  do not transfer to others (but transfer spot↔perp of the SAME asset).
- **Why included:** This is the closest paper to our own ML-collapse finding
  (AUC 0.594 → 0.491) and the strongest warning in the survey: microstructure
  features carry genuine but weak, non-transferable, fee-fragile information.
  It is a *methods* paper for us (use its leakage controls: purged walk-forward,
  embargo, costed backtest), not a signal source.
- **Verdict:** NOT A SIGNAL. Adopt its validation discipline for tests #1–#5.

---

## NOT WORTH IT (one line each)
- OFI (Cont et al. 2014): R²≈0.65 is contemporaneous, predictive R²≈0 — needs L2 history we lack, wrong horizon.
- Bieganowski & Ślepaczuk LOB CatBoost (3s): real signal (54.2% acc.) but −8.97 bps/trade net of fees; needs 1-sec LOB history.
- DeepLOB / DLSTM (63–73% acc.): seconds-horizon LOB accuracy, cost-free, simpler models match it — says nothing about 24h direction.
- Funding extremes as contrarian signal: three datasets, three answers (+0.51% vs ≈0% vs −3.6% median) — crowding gauge at best, not a trigger.
- Liquidation cascades (Garcia Seuma 2026): authors' own result is NO pre-state predictor exists (power ≥0.96 falsification); SaR needs live L2.
- GARCH(1,1) standalone: dominated by HAR which measures vol directly; keep only as a baseline in test #1.
- Hawkes jump timing (Astaburuaga 2026 thesis): +1.16% error cut, matched by a decayed count — do not build.
- Anastasopoulos world order flow (JFM 2026): 0.79%/day, Sharpe 3.63 is a survivorship-flavoured upper bound; needs 11-currency flow we lack.
- SA-Log-HAR spillovers: vague headline gain, heavy machinery — defer until HAR (#1) proves itself.
- Path signatures (Naredla 2026): honest and walk-forward, but only "competitive with HAR-RV" — defer.
- Kalshi/prediction-market vol signals: MSFE ratio 0.979–0.959 (2–4% gains), needs a paid Kalshi feed — not free, not worth it.
- On-chain-augmented HAR (Research Square 2026): on-chain LASSO-HAR beats HAR daily OOS (DM 2.79–4.83) but needs on-chain feeds we do not have; gains vanish at 14d.

## BOTTOM LINE FOR THE NEXT STEP
Test in this order, all OOS, walk-forward, n≥100, base rates reported, per coin:
1. HAR-RV (#1) — 4 parameters, from klines we already hold. If it cannot beat
   yesterday-only by >5% RMSE OOS, nothing fancier in this survey will either.
2. HAR + unexpected volume (#3) — one extra regressor, formalises our own finding.
3. HAR-J / signed jumps (#2) — expect no gain at 1-day horizon (Hu; Astaburuaga null).
4. VPIN for magnitude/jumps (#4) — needs taker-buy field verified/re-pulled (free).
Do NOT build: any LOB/OFI/DeepLOB direction model, any funding-contrarian trigger,
any liquidation-cascade predictor. Direction at 24h remains, on all evidence
surveyed here and in our own tests, a coin flip with expensive exceptions.
