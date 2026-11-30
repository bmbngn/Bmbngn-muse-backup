# Combo (cross-asset) ten-test batch — BTC + ETH + BNB

**Date:** 2026-11-26 (WIB)
**Data:** Binance spot. 15m: 76,896 candles per coin; 1h: 19,224 per coin; 16 Sep 2024 – 25 Nov 2026. Source: `data.binance.vision` public klines zips (monthly + daily Nov 2026). BTC 1h was missing (`/tmp` wiped again) — re-downloaded into durable storage `data/btc_klines1h/` (51 zips: 26 monthly 2024-09–2026-10 + 25 daily Nov 1–25 2026), verified 19,224 rows, same window as ETH/BNB. Timestamp normalisation: open_time ≥ 1e14 treated as microseconds (÷1e6), else milliseconds (÷1e3). All hour-of-day work in WIB (UTC+7). **Alignment: inner join on identical UTC timestamps — zero rows dropped on every join** (1h: 19,224 common of 19,224 each; 15m: 76,896 common of 76,896 each). No misalignment to report.
**Method rules (same as BTC batch):** claimed rate needs n≥100; base rate reported for comparison; split-sample first 70% vs last 30% of the window (split 30 Mar 2026 16:00 UTC 1h / 16:45 UTC 15m); small-n cells reported as inconclusive, never claimed; definitions stated before results; structure tests use the distance-matched conditional base (each coin's own medians).
**Scripts:** `combo_lib.py` (loader + shared definitions, copied exactly from `bnb_structure.py` / `bnb_hours_regimes.py` / `bnb_vol_sweep.py`), `combo_1h.py` (tests 2, 3, 4, 6, 7, 8, 9), `combo_15m.py` (tests 1, 5, 10). Raw outputs: `combo_out_1h.log`, `combo_out_15m.log`.
**Single-coin references:** `btc-15m-ten-tests-2026-11-26.md`, `worker-eth.md`, `worker-bnb.md`.

**One-line verdict:** 8 of 10 combo tests say "no edge / no change". Two are genuinely new: (a) test 10 — the triple sweep reverses at 57.0% pooled (n=6,114), ~5pp above the single-coin sweep rate, split-stable on both sides; (b) test 6 — vol spills across coins at full strength (65–68% vs 50% base), which strengthens the adaptive-vol case. Neither is a scanner rule yet: the triple sweep is direction-only, below 60%, and untested as an R-multiple race; the vol spillover changes risk sizing, not direction. Pooling otherwise adds nothing — pooled OB/FVG and pooled vol clustering reproduce the single-coin numbers almost exactly, and there is no lead-lag at 1h at all.

---

## Test 1 — Pooled headline rates: OB hold + FVG bounce

**Definitions:** identical to single-coin tests 1/2. OBs per the scanner's v9 definition, point-in-time (not the survivorship-biased "live" list); first 15m close inside the zone; hold = ≥0.5% away in the OB's direction within 3h without a 15m close through the far edge. FVGs: unmitigated 15m gaps (bull low[j] > high[j−2], bear high[j] < low[j−2]); first 15m close inside the gap; bounce = ≥0.5% away within 3h without a close through the far edge. Pooled = events from all three coins combined. Distance-matched base: per coin, random 3h windows with that coin's own median break distance (0.5% target vs barrier); pooled base = decision-weighted mean of the three per-coin bases.
**Reproduction check:** per-coin re-runs reproduce the published single-coin numbers exactly (OB: BTC 69.4% n=360, ETH 78.6% n=393, BNB 75.6% n=365; FVG: BTC 28.4% n=7,301, ETH 39.3% n=6,960, BNB 32.5% n=7,974).
**Results — OB:** pooled **74.7% hold (n=1,118, SE 1.3pp)**; split 77.3% (n=794) / 68.2% (n=324).
**Base rate:** pooled distance-matched base **75.6%** (n=22,478 base windows; per-coin bull/bear: BTC 71.2%/73.2%, ETH 80.3%/81.6%, BNB 71.4%/73.8%). Pooled OBs hold **below** base, same as BTC and ETH individually (BNB alone was above base in-sample, below in the last 30%).
**Results — FVG:** pooled **33.3% bounce (n=22,235, SE 0.3pp)**; split 35.2% (n=15,617) / 28.8% (n=6,618). 51,907 FVGs formed across the three coins; 27,661 (53.3%) inverted before any retest, same as single-coin.
**Base rate:** pooled distance-matched base **29.3%** (n=36,327 base windows; per-coin bull/bear: BTC 23.9%/25.0%, ETH 34.7%/34.0%, BNB 28.7%/28.8%). Pooled FVGs bounce ~4pp above base — the same ~3–5pp gap as on every single coin — and still break 66.7% of the time.
**Scanner implication: no change.** Pooling triples n and moves nothing: OBs hold at base, FVGs bounce ~4pp over base and break two-thirds of the time. Do not add OB-retest or FVG-retest entries; do not strengthen the lateness gate on hold-rate grounds.

## Test 2 — Lead-lag: lag-1 cross-correlation of 1h returns

**Definitions:** 1h close-to-close returns on aligned timestamps. Lag-1 cross-correlation r(X_t, Y_{t+1}) for all 6 ordered pairs; lag-2 and contemporaneous r(X_t, Y_t) for reference. Conditional: after |X 1h body move| ≥ 2%, hit = Y next-1h close-to-close return in the same direction as the X move. Base: unconditional P(Y next-1h up) ≈ 50%.
**Results — correlations:** all six lag-1 cross-correlations are **≈ 0** (BTC→ETH −0.001, BTC→BNB −0.025, ETH→BTC −0.007, ETH→BNB −0.020, BNB→BTC −0.008, BNB→ETH +0.004); lag-2 likewise (−0.022 to +0.003). Contemporaneous correlations are high: BTC–ETH +0.824, BTC–BNB +0.715, ETH–BNB +0.742.
**Results — conditional after |X 1h body| ≥ 2%:** BTC→ETH **44.5% (n=137, SE 4.2pp)** vs 50.3% base; BTC→BNB **40.1% (n=137)** vs 51.2%; ETH→BTC **46.7% (n=407)** vs 50.2%; ETH→BNB **46.7% (n=407)** vs 51.2%; BNB→BTC **45.0% (n=180)** vs 50.2%; BNB→ETH **42.2% (n=180)** vs 50.3%. Every pair is **below** base — a mild fade, consistent in both split halves for the powered cells (ETH-source cells: first-70% 47.6%/46.2%, last-30% 41.8%/49.3%). At |X| ≥ 3% the rates fall further (32.1–41.4%) but n=29–116, mostly below the claim bar (ETH-source n=116 is the only claimable cell: 39.7%/41.4%).
**Scanner implication: no change, and a warning in the other direction.** There is no 1h lead-lag to trade — the coins move together *within* the hour (corr 0.72–0.82), not across hours (lag-1 ≈ 0). A big BTC hour does not predict the alts' next hour; if anything the next hour fades. Do not add a "BTC moved, chase the alts next hour" input; do not use one coin's last hour as a directional signal for another.

## Test 3 — Breakout follow-through

**Definitions:** momentum entry exactly as BTC test 4: 1h close above the prior 20-period high (long) or below the prior 20-period low (short), entry = that close. Follow = follower coin's close-to-close return in the same direction over the next 1h / next 3h (sign match; zero return = miss). Base (a): unconditional same-direction rate for the follower given the signal mix (≈50.0%); base (b): contemporaneous sign agreement of the pair over all hours (76–82% — what "follow" would look like if the move were simultaneous).
**Results (12 cells, all n≥1,500):**
| source → follower | next 1h | next 3h |
|---|---|---|
| BTC → ETH (n=1,802) | 45.9% | 46.1% |
| BTC → BNB (n=1,802) | 44.2% | 44.7% |
| ETH → BTC (n=1,573) | 46.2% | 45.3% |
| ETH → BNB (n=1,573) | 43.8% | 44.4% |
| BNB → BTC (n=1,906) | 47.2% | 46.7% |
| BNB → ETH (n=1,906) | 46.5% | 47.6% |
Every cell is below the 50.0% base (a) and far below the contemporaneous base (b); split halves agree in all 12 cells (e.g. BTC→ETH 1h: 45.6%/46.8%).
**Scanner implication: no change.** A breakout on one coin does not pull the others along over the next 1–3h — the follow-through that exists happens in the same hour (test 2's contemporaneous corr) and is already over by the next candle. Same mild-fade shape as single-coin momentum (BTC test 3). Do not add cross-asset breakout confirmation to the scanner.

## Test 4 — Relative-strength momentum (24h)

**Definitions:** non-overlapping WIB calendar days built from 1h closes (800 days with ≥20 1h candles). Prior-24h relative return = alt 24h return minus BTC 24h return. Hit = the prior-24h outperformer keeps outperforming over the next 24h (same sign of the relative return). Base: 50% (sign persistence of an uncorrelated pair). Also mean next-24h relative return, and the |prior rel| ≥ 1% thresholded version.
**Results:** ETH vs BTC **48.8% persist (n=799, SE 1.8pp)**; split 47.9%/50.8%; mean next-24h relative return −0.010% (after prior outperformance +0.040%, after prior underperformance −0.054%); corr(prior rel, next rel) = +0.079. BNB vs BTC **46.8% persist (n=799)**; split 46.3%/47.9%; mean next-24h relative return +0.009% (after prior outperformance −0.056%, after prior underperformance +0.066%); corr = −0.059. Thresholded |prior rel| ≥ 1%: ETH 46.5% (n=372), BNB 44.1% (n=363) — worse, not better.
**Scanner implication: no change.** No relative-strength momentum: yesterday's outperformer is a coin flip (if anything a slight mean-reverter) tomorrow, and the mean relative payoff is ~0. Do not add a relative-strength / outperformer-chasing input to the scanner or the ML features.

## Test 5 — Simultaneous signals (same pattern on all 3 coins, same 1h window)

**Definitions:** patterns exactly as in single-coin test 6 (shooting star: upper wick ≥ 2× body, body ≤ range/3, after uptrend C[i−1] > C[i−6]; bearish engulfing; FULL IFVG + sweep + HTF per `btc_ifvg.py`, dedup ≥12 candles per side). A 1h window = a UTC clock hour (4× 15m candles). Event = the pattern fires on ALL 3 coins within the same 1h window with the SAME predicted direction (bearish for SS/engulfing; same side for IFVG). Outcome per coin = predicted direction over next 3h from the coin's own firing candle. Pooled hit = across the 3 coins (n = 3 × windows); unanimous = all 3 coins correct in the same window. Base: single-coin rates (SS ~51%, engulfing ~47%, IFVG BTC 50.7% / ETH 57.5% / BNB 52.6%).
**Results:**
- Shooting star: 185 same-direction windows; pooled per-coin hit **49.5% (n=555, SE 2.1pp)**; split 46.4%/53.8%. Unanimous (all 3 correct) 31.9% — not an edge: the three coins' 3h directions are highly correlated (contemporaneous corr 0.72–0.82), so unanimity is far above the 12.5% independent-coins figure by construction; the pooled per-coin rate is the honest comparator, and it is below the single-coin rate.
- Bearish engulfing: 1,730 windows; pooled per-coin hit **48.3% (n=5,190, SE 0.7pp)**; split 47.9%/49.1%; unanimous 32.6% (same correlation caveat).
- FULL IFVG + sweep + HTF: **5 windows only**; pooled per-coin hit 60.0% (n=15) — **inconclusive (n<100)**, never claimed. The full setup is rare per coin (BTC n=432, ETH n=181, BNB n=422 over 2+ years) and almost never coincides on all three in the same hour.
**Scanner implication: no change.** Agreement across coins adds nothing to reversal patterns — simultaneous shooting stars and engulfings are still coin flips (49.5% / 48.3% vs ~51% / ~47% single-coin). The simultaneous-IFVG cell is too rare to test, let alone trade. Do not add a "pattern fired on all three" confirmation input.

## Test 6 — Cross-asset vol spillover

**Definitions:** source top-decile |1h body| hour (source coin's own p90 threshold); target next-hour |1h body| above the TARGET coin's own median. Base 50% by construction. n = number of source top-decile hours with a next hour (1,923 per source).
**Results (all 6 ordered pairs):** BTC→ETH **68.1%**, BTC→BNB **66.9%**, ETH→BTC **67.3%**, ETH→BNB **66.1%**, BNB→BTC **66.7%**, BNB→ETH **65.4%** (all n=1,923, SE 1.1pp). Split halves agree in every pair (first-70% 66.9–69.3%, last-30% 58.2–65.7%; the last-30% dip mirrors the own-coin split decay seen in single-coin test 7).
**Base / own-coin reference:** own-coin clustering is BTC 70.4%, ETH 68.5%, BNB 71.5%. Cross-asset spillover (65–68%) is only ~2–5pp below own-coin clustering — vol spills across coins at essentially full strength.
**Scanner implication: supports ranked improvement #1 (adaptive vol-scaled stops/sizing), cross-asset version.** A BTC vol spike predicts high vol on ETH and BNB next hour just as reliably as it predicts high vol on BTC itself. The scanner's vol scaling should use the *market-wide* vol regime (e.g. max or mean of the three coins' recent realised vol), not each coin's own vol alone — a quiet coin in a loud market is still a loud hour. Magnitude-only, never direction (test 2 shows direction does not spill).

## Test 7 — Rolling correlation regime

**Definitions:** 24h rolling correlation of 1h close-to-close returns (trailing 24 returns, step 1h). Regime at hour t from corr ending at t. Outcomes over the NEXT 24h (starting at the close the regime window ends at, no overlap): (a) same-direction rate = sign agreement of the pair's next-24h close-to-close returns; (b) average |next-24h return| per coin (magnitude). High corr >0.8, low corr <0.5. Base: same stats on ALL hours regardless of regime.
**Results — BTC–ETH:** rolling corr median 0.861, mean 0.827; 71.0% of hours are high-corr, only 2.8% low-corr. Same-direction next-24h: high **84.3% (n=13,602)** vs low **74.7% (n=542)** vs base 83.1%. Mean |next-24h return|: high 2.05% vs low 1.94% vs base 2.04%. Split: high 82.5%/87.5%; low 74.3%/80.5% (last-30% low cell n=41, below the claim bar).
**Results — BTC–BNB:** rolling corr median 0.774, mean 0.731; 43.0% high, 11.3% low. Same-direction next-24h: high **81.6% (n=8,226)** vs low **68.1% (n=2,168)** vs base 78.4%. Mean |next-24h return|: high 1.76% vs low 1.64% vs base 1.72%. Split: high 80.9%/82.6%; low 66.9%/76.2%.
**Scanner implication: no change.** Alignment differs by regime (high-corr hours align ~10–14pp more than low-corr hours), but the base is already 78–83% — the coins almost always move together over 24h — so the lift over base is only +1.2pp (BTC–ETH) / +3.2pp (BTC–BNB), and magnitude barely differs (+0.1pp). A correlation-regime filter buys almost nothing over "assume the coins move together". Do not add a correlation-regime input; the low-corr BTC–ETH cell is also nearly empty (2.8% of hours), so it would almost never fire.

## Test 8 — Alt lag on big BTC moves

**Definitions:** BTC 1h body move ≥ 3% (as specified) and ≥ 2% sensitivity (powered). For each event, look at the next 2h (8× 15m candles) of the alt coin; lag = number of 15m candles until the alt's LARGEST same-direction 15m body move in that window (lag 1 = first 15m candle after the BTC hour close). Base: if the largest move were uniform over the 8 candles, median lag 4.5, % within 1/2/4 candles = 12.5/25.0/50.0%.
**Results — ≥3% (as specified):** n=29 events — **inconclusive (n<100)**. ETH: median lag 4, within 1/2/4 = 13.8%/27.6%/58.6%, mean lag 4.03. BNB: median lag 3, within 1/2/4 = 17.2%/34.5%/69.0%, mean lag 3.48.
**Results — ≥2% sensitivity (powered):** n=137. ETH: median lag 4, within 1/2/4 = 16.8%/32.1%/61.3%, mean lag 3.93. BNB: median lag 4, within 1/2/4 = 14.6%/29.9%/57.7%, mean lag 4.12.
**Scanner implication: no change.** There is a slight tilt toward faster-than-uniform (mean lag ~4.0 vs 4.5 uniform; within-1 15–17% vs 12.5% base), but the median lag is 4 candles — a full hour — in every powered cell, i.e. the alt's biggest follow move is *not* in the first 15m candle. Combined with test 2 (lag-1 cross-corr ≈ 0, contemporaneous corr 0.72–0.82), the honest reading is that the co-move happens inside the same hour as the BTC move, and what remains in the next 2h is noise with a weak centre-tilt. No exploitable lag; do not build a "BTC moved, buy the alts in the next 15m" rule.

## Test 9 — Pooled volatility clustering

**Definitions:** pool the three coins' top-decile |1h body| hours (each coin's own p90, own median). Same two statistics as BTC test 7: (a) next hour above own median; (b) high-vol 24h (top quartile of rolling 24h summed |1h body|) → next 24h also top-quartile. Base: 50% / 25%.
**Results — (a) hourly:** pooled **70.2% (n=5,769, SE 0.6pp)** vs 50% base; split 71.5% (n=4,641) / 64.6% (n=1,128). Single-coin: BTC 70.4%, ETH 68.5%, BNB 71.5%.
**Results — (b) 24h:** pooled **55.3% (n_high=14,376)** vs 25% base. Single-coin: BTC 55.5%, ETH 50.3%, BNB 60.2%. Non-overlapping-block robustness per coin: BTC 57.0%, ETH 52.2%, BNB 61.5% (n≈200 each).
**Scanner implication: no change to the numbers, strengthens ranked improvement #1 by replication.** Pooling triples n and lands within 0.2pp of the BTC-alone rate on both legs (70.2% vs 70.4%; 55.3% vs 55.5%) — the clustering effect is the same on pooled data as on BTC alone, neither stronger nor weaker. The case for adaptive vol-scaled stops/sizing now rests on three assets, not one. Caveat stands: magnitude only, never direction; and the 24h leg decayed in the last 30% on ETH (see worker-eth.md), so prefer a shorter lookback or re-check before hard-coding a 24h window.

## Test 10 — Triple sweep

**Definitions:** sweep exactly as in single-coin test 10 (15m wick beyond the prior-20-candle swing high/low, closes back inside). A 3h window = 12 consecutive 15m candles. Event = all 3 coins sweep the SAME side (all highs or all lows) with at least one sweep each inside the same 3h window. Outcome per coin = reversal direction over the next 3h from the coin's own LAST sweep candle in the window (C[i+12] vs C[i]). Pooled hit = across the 3 coins. Base: single-coin sweep rates (BTC 52.3% n=7,578; ETH 53.1% n=7,181; BNB 51.5% n=7,773) and plain 3h directional base ~50%.
**Results:** 2,038 triple-sweep windows (972 highs, 1,066 lows). Pooled per-coin reversal **57.0% (n=6,114, SE 0.6pp)**; split **56.9% (n=4,158) / 57.4% (n=1,956)** — stable in both halves. By side: sweep-of-highs **55.1% (n=2,916)**, split 53.5%/58.5%; sweep-of-lows **58.8% (n=3,198)**, split 59.9%/56.4%. Both sides beat their single-coin counterparts; the lows side is the stronger one.
**Base rate:** pooled single-coin sweep rate ≈ 52.3% (n=22,532). The triple sweep beats it by **+4.7pp** (57.0% vs 52.3%), ~7–8 SEs — not noise. It also beats the plain ~50% directional base by 7pp.
**Caveats (read before using this):** (1) direction only, no R-multiple race — a 57% directional hit at 1:1 is thin and says nothing about expectancy after the scanner's stop/target ladder; (2) below 60%, the bar the single-coin batches used for a pattern worth a rule; (3) the three coins' outcomes inside one window are correlated (same 3h period), so the effective independent n is smaller than 6,114 even though the split halves agree; (4) the condition selects correlated extreme-move periods, so part of the lift may be generic mean reversion after a shared spike rather than sweep-specific structure; (5) one test out of ten — multiple-comparison risk.
**Scanner implication: follow-up candidate only — the batch's one new lead, not a rule.** Do not add a triple-sweep input now. Next steps before any scanner use: (i) R-multiple race from the triple-sweep entry (does 57% direction survive the stop/target ladder?); (ii) a dedup/robustness pass (e.g. require the sweeps to be within the same 1h rather than 3h, and check the hit rate when the sweep candles are simultaneous vs spread); (iii) check whether the lift survives conditioning on the shared move (is it the sweep, or just "all three spiked together"?). If it survives those, it is a candidate confirmation input for reversal setups — the only combo test that beat its single-coin counterpart on direction.

---

## Summary table (combo vs single-coin)

| Test | Combo headline | Single-coin reference | Verdict |
|---|---|---|---|
| 1 Pooled OB/FVG | OB 74.7% (n=1,118) vs base 75.6%; FVG 33.3% (n=22,235) vs base 29.3% | OB 69–79% vs own bases; FVG 28–39% vs own bases | NO CHANGE — pooling moves nothing |
| 2 Lead-lag | lag-1 cross-corr ≈ 0 all 6 pairs; after ≥2% hit 40–47% vs ~50% base | momentum continuation 44–49% vs ~50% base | NO CHANGE — no lead-lag; mild fade |
| 3 Breakout follow | 43.8–47.6% in all 12 cells vs 50% base | BTC breakout hit 34.2% (1.5%-before-1% race) | NO CHANGE — no follow-through |
| 4 Rel strength | persist 48.8% ETH / 46.8% BNB vs 50%; mean rel ~0 | daily autocorr ≈ 0 | NO CHANGE — no RS momentum |
| 5 Simultaneous | SS 49.5% (n=555); engulf 48.3% (n=5,190); IFVG n=5 windows, inconclusive | SS ~51%, engulf ~47%, IFVG 50.7–57.5% | NO CHANGE — agreement adds nothing |
| 6 Vol spillover | 65.4–68.1% all 6 pairs vs 50% base | own-coin 68.5–71.5% | SUPPORTS #1 — vol spills at full strength |
| 7 Corr regime | high-corr same-dir 84.3%/81.6% vs base 83.1%/78.4%; magnitude flat | — | NO CHANGE — lift over base +1–3pp only |
| 8 Alt lag | ≥3% n=29 inconclusive; ≥2% median lag 4 candles both alts | — | NO CHANGE — no exploitable lag |
| 9 Pooled vol clustering | 70.2% (n=5,769) / 55.3% (n=14,376) | BTC 70.4% / 55.5% | NO CHANGE to numbers; #1 strengthened by replication |
| 10 Triple sweep | **57.0% (n=6,114)**, split 56.9/57.4; hi 55.1%, lo 58.8% | single sweep 51.5–53.1% | FOLLOW-UP CANDIDATE — only combo test that beats single-coin |

## Which combo tests beat their single-coin counterparts?

- **Test 10 (triple sweep) — yes, the only one.** 57.0% pooled vs ~52.3% pooled single-coin sweep rate (+4.7pp, split-stable, both sides). Still below 60% and direction-only; needs an R-multiple race and a "is it the sweep or the shared spike?" control before any scanner use.
- **Test 6 (vol spillover) — matches, does not beat.** Cross-asset spillover (65–68%) is slightly *below* own-coin clustering (68.5–71.5%), but the point is it exists at near-full strength — it extends improvement #1 across assets rather than beating a single-coin number.
- **Test 9 (pooled vol clustering) — ties.** 70.2%/55.3% vs BTC's 70.4%/55.5%: pooling adds precision, not edge.
- **Tests 1, 2, 3, 4, 5, 7, 8 — no.** Pooled OB/FVG reproduce the single-coin numbers; lead-lag, breakout follow-through, relative strength, simultaneous patterns, correlation regime and alt lag all show no edge, and the directional ones point the *other* way (fade, 44–49% vs 50% base).

## Ranked improvements — do the combo results change the BTC batch's ranking?

1. **Adaptive vol-scaled stops / sizing — UNCHANGED, stays #1, strengthened twice over.** Test 9 replicates clustering on pooled data at the same rates (70.2%/55.3%); test 6 shows vol spills across coins at near-full strength (65–68% vs 50% base), so the vol regime should be measured market-wide (max/mean of the three coins), not per coin. Caveats unchanged: magnitude only, never direction; 24h leg decayed late on ETH, prefer a shorter lookback.
2. **Widen the stop, or gate the tight stop on filter strength — UNCHANGED, stays #2.** No combo test touches stop survival; the single-coin case (scanner SL at the 38–40th percentile of excursions on all three coins) stands as-is.
3. **Bank earlier — test TP1 at 1.0R on filtered setups — UNCHANGED, stays #3.** No combo test touches the TP ladder; the monotonic EV decline on all three coins stands as-is.
4. **Downside-only post-−3%-day feature — UNCHANGED (still "pooled test justified", not a rule).** The combo batch did not re-run the −3%-day test pooled; the mixed single-coin evidence (ETH claimable 44.4% n=124, BTC hint 43.5% n=62, BNB no replication 48.1% n=79) is unchanged. A pooled −3%-day test is still the open follow-up for that feature.
5. **OB stop: keep it as width, drop the "block holds" story — UNCHANGED.** Pooled OBs hold 74.7% vs a 75.6% matched base — below base, same conclusion with triple the n.

**New follow-up candidate (not a ranked improvement):** triple sweep (test 10) — 57.0% pooled reversal, split-stable, both sides. Needs an R-multiple race + shared-spike control before it means anything for the scanner. It is the only combo result that would ever justify a new scanner input, and it is not there yet.

**Explicitly NOT recommended (tested, no edge):** cross-asset momentum-chase inputs of any kind (tests 2, 3, 4 — every directional cross-asset cell is at or below its base, several significantly so); "pattern fired on all three" confirmation (test 5 — 49.5%/48.3%, still coin flips); correlation-regime filter (test 7 — lift over an already-78–83% base is +1–3pp, magnitude flat); "BTC moved, buy the alts in the next 15m" (test 8 — median lag is a full hour, and the co-move happens inside the same hour); OB/FVG-retest entries (test 1 — pooled numbers confirm the single-coin verdicts).
