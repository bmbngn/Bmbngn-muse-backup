# ETH 15m ten-test batch — consolidated results

**Date:** 2026-11-26 (WIB)
**Data:** Binance ETHUSDT spot. 15m candles: 76,896 (16 Sep 2024 – 25 Nov 2026); 1h candles: 19,224, same window. Source: `data.binance.vision` public klines zips (monthly 2024-09–2026-10 + daily Nov 1–25 2026), all 102 zips downloaded with 0 missing/404. Saved to `data/eth_klines15/` and `data/eth_klines1h/` (51 files each). Timestamp normalisation: open_time ≥ 1e14 treated as microseconds (÷1e6), else milliseconds (÷1e3). All hour-of-day work in WIB (UTC+7). Row counts match BTC exactly (76,896 / 19,224); window ends 25 Nov 2026 23:45 UTC (15m) / 23:00 UTC (1h). Zero non-1h gaps in the 1h series.
**Method rules (applied to every test, same as BTC):** claimed rate needs n≥100; base rate reported for comparison; split-sample first 70% vs last 30% of the window; small-n cells reported as inconclusive, never claimed; definitions stated before results. Structure tests (1, 2) use the **distance-matched conditional base** (random 3h windows, same target and same adverse close-through barrier, win among decided) — and this time the base is computed with **ETH's own measured medians**, not BTC's (see Test 1/2 base notes).
**Worker files:** `eth_test_structure.py` (+ `eth_test_structure_base2.py`, `eth_test_structure_controls.py`, `eth_test_structure_base_eth.py`), `eth_worker_trend_tests.py`, `eth_worker_stops.py`, `eth_worker_hours_regimes.py`, `eth_vol_sweep.py`. Raw outputs: `eth_out_*.log` in the same directory.
**BTC reference:** `btc-15m-ten-tests-2026-11-26.md` (BTC 15m 76,896 / 1h 19,224, same window).

**One-line verdict:** ETH agrees with BTC on 8 of 10 tests and differs on 2 — and neither difference changes a scanner rule. Volatility clustering (test 7) confirms again, slightly weaker; the stop is too tight in the same way (test 4) but wider in absolute terms because ETH is more volatile; the TP ladder still loses expectancy with distance (test 9). The two differences: (a) test 8 — the downside-only post-−3%-day hint is now **claimable on ETH (n=124)** and points the same way as BTC's inconclusive hint; (b) test 6 — the full IFVG setup scores **57.5% on ETH vs 50.7% on BTC**, still below 60% and not a rule, but the only pattern that looks different across assets. ETH is simply a more volatile asset: median |1h move| 0.290% vs BTC 0.202%; ±3% days are 14.6%/15.5% of days vs BTC 8.6%/7.7%.

---

## Test 1 — 4h order-block hold rate

**Definitions:** OBs per the scanner's v9 definition (`gate_scan.py`): last counter-trend 4h candle before a displaced move (body ≥ 1.2× median body of prior 20 4h candles), point-in-time testing (not the scanner's survivorship-biased end-of-data "live" list). First 15m close inside the zone from the expected side; hold = ≥0.5% away in the OB's direction within 3h without a 15m close through the far edge; break = close through the far edge. 4h candles UTC-aligned, built from 15m data.
**Results:** 553 OBs formed (bull 278, bear 275), 517 first-retested, 393 decided. **Hold 78.6%** (309 hold / 84 break); bull 78.2% (n=197), bear 79.1% (n=196); age <24h 79.4% (n=282) vs ≥24h 76.6% (n=111, not significant). Split: first 70% 79.8% (n=292) vs last 30% 75.2% (n=101). Median zone width 1.42% (mean 1.67%); median break distance (entry close → far edge) 1.162%.
**Base rate:** the headline flatters more on ETH than BTC because ETH's zones are wider. Plain reach +0.5% in a random 3h window: 53.5% up / 54.3% down. Against the **ETH distance-matched conditional base** (random 3h windows, +0.5% target vs 1.162% close-through barrier, win among decided): **80.3% bull / 81.6% bear**; vs the 1.42% zone width: 84.8% / 86.4%. OBs hold **below** the matched base. At a 1.0% target: OBs 62.2% (n=267) vs base 64.1% bull / 66.5% bear — also below. The flipped-direction control (39.9%) is misleading in the other direction, as on BTC: the flipped break barrier is the near edge (~0.14% away), so flipped breaks are trivially easy.
**ETH vs BTC: AGREES.** BTC 69.4% vs its matched base 71.2%/73.3% (below base); ETH 78.6% vs its matched base 80.3%/81.6% (below base). The higher raw rate is geometry (wider zones), not stronger levels.
**Scanner implication: no change.** Same as BTC — the v9 OB stop's value, if any, is purely that it is *wider* than the wick stop. Do not add OB-retest entries; do not strengthen the lateness gate on hold-rate grounds (no freshness effect either).

## Test 2 — Unmitigated 15m FVG as support/resistance

**Definitions:** 15m FVG at candle j: bullish if low[j] > high[j−2], bearish if high[j] < low[j−2]; unmitigated = never closed through. First 15m close inside the gap after formation; bounce = ≥0.5% away within 3h without a close through the far edge; break-through = close through the far edge.
**Results:** 16,179 FVGs formed (bull 8,240, bear 7,939); 7,299 retested (45.1%); **8,751 (54.1%) inverted before any retest**; 125 never retested/inverted. Decided n=6,960: **bounce 39.3%**, break 60.7%, neither 4.6%. Bull 39.0%, bear 39.6%. Split: 41.9% → 33.2% (mild decay, both well above n=100). Dedup (≥12 candles apart): 39.5% — stable. Median gap 0.099% (mean 0.182%); median break distance 0.102%.
**Base rate:** ETH-matched conditional base (0.5% target vs 0.102% close-through barrier): **34.7% bull / 34.1% bear**. FVGs bounce ~5pp above base — same magnitude as BTC (~4pp: 28.4% vs 23.9%/25.0%) — and still break 60.7% of the time. At a 1.0% target: 23.5% vs base 19.2%/19.9% (same ~4pp gap). Flipped control 30.4%, below the matched base as expected.
**ETH vs BTC: AGREES (with a higher raw rate explained by geometry).** BTC bounce 28.4% on 0.067% median gaps; ETH 39.3% on 0.099% median gaps. The edge-over-base is the same ~4–5pp on both assets, and the majority of retests still break.
**Scanner implication: no change.** Do not use unmitigated 15m FVGs as S/R; do not add FVG-retest entries. More than half of all FVGs never survive to a retest at all (54.1%, identical to BTC's 54.3%).

## Test 3 — Momentum continuation (1h)

**Definitions:** trigger = 1h candle body move (close−open)/open; hit = next-1h / next-3h close-to-close return in the same direction as the trigger. Also 3 consecutive same-direction 1h candles (by body).
**Results:** after a ≥1% candle: next-1h hit **46.1% up (n=961) / 43.7% down (n=1,002)**; next-3h 51.1% / 44.5%; mean continuation return ~0 or negative (up +0.027% 1h, down −0.026% 1h). After 3× same direction (n=2,209 up / 2,021 down): next-1h hit **46.1% / 44.7%**, next-3h 46.1% / 46.8% — ~4–5pp *below* base at both horizons, consistent in both split halves. ≥2% up leans the other way (50.8% 1h / 56.6% 3h, n=189) but ≥2% down is 42.2%/42.2% (n=218) and the ≥3% cells (n=52/64) are **inconclusive (n<100)**. Median |1h move| 0.290%; 10.2% of 1h candles are ≥1% (BTC: 0.202%, share not directly comparable).
**Base rate:** next-1h up 50.3%, next-3h up 50.9%.
**ETH vs BTC: AGREES.** BTC ≥1%: 48.8% up / 43.6% down; 3×: 45.1% / 44.9%. Same mild-fade shape on both assets.
**Scanner implication: no change, and the same warning.** Do not add a "chase the last 1–3 strong hours" momentum input; the evidence points the other way (fade), though too thinly to build a fade rule on.

## Test 4 — Optimal stop distance

**Definitions:** momentum entry = 1h close above the prior 20-period high (long) or below the prior 20-period low (short), entry = that close; forward window next 24 1h candles; adverse excursion = worst low (long) / worst high (short). Scanner SL = max(1.5×ATR(14h), p90 adverse 1h wick over 72h + 0.5×ATR), floor 0.5% — base wick stop, before round-number nudge and v9 OB stop.
**Results:** n=1,566 entries (long 836 / short 730). Survival over 24h: **1% → 28.0%, 1.5% → 40.1%, 2% → 50.7%, 2.5% → 59.3%**. Scanner's own SL (median 1.53%) survives only **40.2%** — it sits at the **40th percentile** of the adverse-excursion distribution (median excursion 1.97% > median stop 1.53%). 80% survival needs **4.25%**, 90% needs 5.94%, 95% needs 7.55%. Split stable (39.8% first 70% vs 41.4% last 30%). Long 40.6% / short 39.9%. SL leg binding: 1.5×ATR 44.4%, p90+0.5ATR 55.6%.
**Base rate:** random entry (n=2,000): scanner-SL survival 43.3%; survival 31.4% / 44.5% / 54.4% / 63.6% at 1 / 1.5 / 2 / 2.5%. **Breakout entries survive worse than random at every distance** — the entry is adverse-selected for pullbacks, same as BTC.
**ETH vs BTC: AGREES in shape, WORSE in absolute terms.** BTC: median SL 0.97%, median excursion 1.31%, scanner-SL survival 38.8% (39th percentile), 80% survival at 2.78%. ETH's ATR formula already scales the stop up with ETH's higher vol (median SL 1.53% vs 0.97%), yet survival is the same ~40% — the stop sits at the same percentile of a wider excursion distribution. Widening toward 80% survival costs more on ETH (4.25% stop vs 2.78%).
**Scanner implication: widen the stop or gate it on filter strength — same as BTC, more expensive on ETH.** A 4.25% stop at the 15/SL% rule implies ~3.5× leverage and ~6.4% just to reach TP1 1.5R. Re-test SL survival on tier-passing setups only before deciding.

## Test 5 — Entry-hour edge

**Definitions:** same 1h 20-period breakout signal as test 4; entry hour = WIB hour of the signal candle's close; outcome over next 24 1h candles: hit if price reaches +1.5% in the signal direction before −1% against (1h touch checks; same-candle both-touch counted as a miss, 24 cases).
**Results:** overall **39.6% hit (n=1,570)**; long 39.3% (n=839), short 39.8% (n=731); deduped 40.4% (n=622). **21:00 WIB: 39.1% (n=115, SE 4.6pp); 22:00: 44.8% (n=134, SE 4.3pp)** — 21:00 equals the overall rate (z vs other hours −0.10, p ≈ 0.92); 22:00 is above it but not significant (z +1.29, p ≈ 0.20). No hour claims an edge: the highest-looking (11:00, 52.2%) has n=46, below the bar, and every hour's 95% CI overlaps the overall rate. Split: 21:00 41.2%/34.3%, 22:00 44.4%/45.7% (first 70% / last 30%).
**ETH vs BTC: AGREES.** BTC overall 34.2%; 21:00 33.1% (n=136), 22:00 33.5% (n=167), both below overall. ETH's overall hit is higher (39.6% vs 34.2% — ETH's higher vol makes the +1.5%-before-−1% race resolve toward the target more often), but neither asset shows an hour edge.
**Scanner implication: no change.** The 21:00 slot is justified by volume/move, not by a better hit rate. Do not add an hour filter or hour-based confidence boost.

## Test 6 — Regime split

**Definitions:** regime = 1h close above vs below its 200-period simple MA (causal, last completed 1h candle). Patterns exactly as in the earlier work: (a) shooting star, (b) bearish engulfing, (c) FULL IFVG + liquidity sweep + HTF level (from `btc_ifvg.py` definitions). Outcome = predicted direction over next 3h (12× 15m candles).
**Results:** regime split of 15m candles: above 46.8%, below 52.2%. Shooting star above SMA200 **51.3% (n=1,040)** / below **52.1% (n=1,027)**, total 51.7% (n=2,089); bearish engulfing above **47.9% (n=3,416)** / below **45.6% (n=3,656)**, total 46.8% (n=7,146); IFVG full above **56.1% (n=98)** / below **58.0% (n=81)**, total **57.5% (n=181, SE 3.7pp)**. IFVG split-sample: above 58.5% (n=65) / 51.5% (n=33); below 57.7% (n=52) / 58.6% (n=29) — same direction in all four cells, though the last-30% cells are n<100 individually.
**Base rate:** shooting star's 51.7% overall vs the 50.3% base rate of "down over 3h after any uptrend candle" — the pattern adds ~1pp. Engulfing is below its base.
**ETH vs BTC: DIFFERS on (c) only — the one material pattern difference in the batch.** BTC: shooting star 53.1%/48.8%, engulfing 48.8%/46.8%, IFVG full 50.7% overall (n=432). ETH's shooting star and engulfing match BTC (coin flips in both regimes); ETH's IFVG full setup is 57.5% vs BTC's 50.7% (+6.8pp), consistent across regimes and split halves, with a 95% CI of [50.2%, 64.8%] that only just clears 50%. Per-regime IFVG cells are n<100, so the regime split itself is inconclusive — only the pooled 57.5% (n=181) is claimable.
**Scanner implication: no change now; follow-up candidate.** 57.5% is still below 60% and the edge, if real, is thin at 1:1 R:R (untested here — direction only, no R-multiple race). Do not add a regime filter or an IFVG input on this alone. Worth a pooled cross-asset IFVG test (BTC+ETH+BNB) before any rule.

## Test 7 — Volatility clustering

**Definitions:** |1h move| = |close−open|/open per 1h candle (median 0.290%, 90th pct 1.011%). Top-decile test: after a top-decile |move| hour, is the next hour above median? 24h test: rolling 24h windows, window vol = sum of |1h moves|; high-vol 24h = top quartile; next 24h = the following 24 non-overlapping hours.
**Results:** lag-1/2/3 autocorrelation of |1h move|: **0.217 / 0.159 / 0.142**. After a top-decile hour, next hour above median: **68.5% (n=1,923)** vs 50% base. Split: 69.1% / 65.7%; lag-1 autocorr within splits 0.202 / 0.216. After a high-vol 24h, next 24h also top-quartile: **50.3% (n=4,801)** vs 25% base; non-overlapping-block check 52.2% (n=201). Split: 52.7% / **30.7%** (n=4,273 / 528) — the 24h persistence weakened markedly in the last 30% (Mar–Nov 2026), though the hourly effect did not. Mean next-24h summed |move| 14.42% after high-vol vs 9.56% after non-high.
**ETH vs BTC: AGREES, slightly weaker.** BTC: lag-1 0.260; top-decile 70.4% (n=1,923); 24h high→high 55.5% (n=4,777), blocks 57.0%; split 57.7%/46.5%. Same shape on ETH at every checkpoint, 2–5pp lower, with the same split decay (worse on ETH's 24h leg).
**Scanner implication: concrete improvement stands — adaptive vol-scaled stops and sizing.** A fixed-% stop is hit far more often in the high-vol regime that reliably follows a high-vol day, so stops should scale with recent realised vol and/or position size should shrink after high-vol days. Caveat (same as BTC): clustering predicts magnitude, not direction — vol-scaled risk only, never long/short bias. Note the last-30% 24h decay: re-check the 24h leg on a longer window before hard-coding a 24h lookback; the 1h leg is the stable one.

## Test 8 — Daily trend persistence

**Definitions:** daily candles built from 1h data, WIB calendar days (802 days). Daily return = (day close − day open)/day open. Base: 50.1% up days, unconditional next-day up 50.2%.
**Results:** daily-return autocorrelation ≈ 0 at lags 1–5 (lag 1: **+0.085**; lag 2 −0.027; lag 3 −0.030; lag 4 +0.022; lag 5 +0.042; lag-1 split +0.094 / +0.048 — small positive, consistent across halves, but |r| < 0.1 throughout). After a +3% day (n=117): next day up **47.9%** vs 50.2% base, mean +0.381%, median −0.309% — no upside persistence (the positive mean is outlier-driven; the median is negative). After a −3% day (n=124): next day up **44.4%** vs 50.2% base, mean **−0.892%**, median −0.390% — a downside-continuation effect, consistent across split halves (45.7% / 40.0% up; means −0.792% / −1.205%). ±3% days are far more common on ETH: +3% on 14.6% of days, −3% on 15.5% (BTC: 8.6% / 7.7%).
**ETH vs BTC: DIFFERS — the BTC hint becomes claimable on ETH.** BTC after −3% day: 43.5% up, mean −0.58%, but n=62, below the bar — inconclusive. ETH: same direction, n=124, both split halves agree. Lag-1 autocorr is also a touch higher on ETH (+0.085 vs BTC +0.023/−0.024) but still ≈0 in practical terms.
**Scanner implication: no live rule yet, but the follow-up is now justified.** The downside-only post-−3%-day feature (ranked improvement #4 in the BTC batch, "test on a larger or pooled sample first") now has a second asset pointing the same way at claimable n. Next step: pooled BTC+ETH+BNB test; if it holds pooled, test as an ML feature. Do not add a naive prior-day-return feature — daily autocorr is still ≈0.

## Test 9 — R-multiple hit rates

**Definitions:** same test-4 momentum entry; R = scanner's ATR-based stop at entry; race within next 24 1h candles: +kR favourable vs −1R adverse (stop-first on same-candle both-touch; neither = neither touched in 24h). Expectancy = hit×k − (1−hit)×1 in R units (neither charged as a full −1R loss; the neither=0 variant is also reported).
**Results:** n=1,566 per target. **+1.0R: hit 49.2%, EV −0.015R** (EV neither=0 **+0.025R**); **+1.5R (TP1): hit 37.0%, EV −0.076R** (neither=0 +0.024R; breakeven needs 40%); +2.0R: 27.9%, −0.163R; **+2.5R (TP2): hit 21.7%, EV −0.240R** (breakeven needs 28.6%); +3.0R: 17.3%, −0.308R. Expectancy falls monotonically with target — **best multiple is +1.0R and even it is breakeven at best**. Split stable (+1.5R: 37.2% vs 36.2%). Long +1.5R 35.8% vs short 38.4% — neither side profitable at TP2.
**Base rate:** random entry: +1.5R hit 34.2% (EV −0.144R), +2.5R hit 18.8%. The breakout entry beats random by only +2.8pp / +2.9pp — negligible, and fees (~0.15R/round trip at median R 1.53% — smaller in R terms than BTC's ~0.15R at 0.97% median R, roughly 0.10R) push even the breakeven cases negative.
**ETH vs BTC: AGREES.** BTC: +1.0R 47.1% EV −0.059R; +1.5R 36.3% −0.092R; +2.5R 20.7% −0.276R. ETH is 1–2pp better at every multiple and its +1.0R/+1.5R EVs are the only non-negative (neither=0) numbers in either batch — but under the specified EV accounting every multiple is still ≤0, and the ordering is identical.
**Scanner implication: no change to the TP ladder on this evidence alone — but no validation either.** Do not loosen TP2 or chase higher multiples — expectancy gets worse with distance. If anything the data favour banking earlier (+1.0R least-negative), but that is a breakeven target, not a fix. Any TP claim must be re-tested on the scanner's *filtered* (tier-passing) setups, not raw breakouts — the ladder alone carries no edge.

## Test 10 — Sweep depth vs reversal

**Definitions:** liquidity sweep exactly as in `btc_ifvg.py` (15m candle wicks beyond prior-20-candle swing high/low, closes back inside). Depth = wick excess beyond the swing as % of price. Buckets: <0.1%, 0.1–0.3%, >0.3%. Outcome: close 12 candles later vs sweep close; reversal = opposite the sweep direction.
**Results:** pooled hit rate falls with depth: **<0.1% → 54.9% (n=3,538), 0.1–0.3% → 51.8% (n=2,631), >0.3% → 50.2% (n=1,012)**; mean signed 3h return +0.027% → −0.025% → −0.109%. Holds in both split halves and in a deduped sensitivity check (>0.3% hit 51.1%, n=564). All sweeps pooled: 53.1% hit (n=7,181), mean signed return −0.011%. By side: sweep-of-highs 51.6% (n=3,709), sweep-of-lows 54.8% (n=3,472). Median depth 0.102%, mean 0.161%, max 11.458%.
**Base rate:** plain 3h directional base ~51.0% up / 48.9% down — the sweep alone is barely an edge at all, and deep sweeps reverse at exactly a coin flip on ETH.
**ETH vs BTC: AGREES in shape, milder at the deep end.** BTC: <0.1% → 53.1% (n=5,111), 0.1–0.3% → 51.2% (n=2,050), >0.3% → 47.2% (n=417); pooled 52.3%. Same monotonic decline; on BTC deep sweeps reverse *less* than a coin flip (47.2%), on ETH they are exactly a flip (50.2%). Either way there is no "deep sweep = stronger reversal" effect.
**Scanner implication: no change.** Do not add a "deep sweep = stronger reversal" filter — the data say the opposite on BTC and neutral on ETH. Deep sweeps look like momentum, not traps. Ignore sweep depth entirely (treat >0.3% as a mild continuation warning at most).

---

## Summary table (ETH vs BTC)

| Test | ETH headline | BTC headline | Verdict |
|---|---|---|---|
| 1 OB hold | 78.6% (n=393) vs matched base 80.3/81.6% | 69.4% (n=360) vs base 71.2/73.3% | AGREES — below base both |
| 2 FVG bounce | 39.3% (n=6,960) vs base 34.7/34.1% | 28.4% (n=7,301) vs base 23.9/25.0% | AGREES — ~5pp over base both, still breaks ~61–72% |
| 3 Momentum | ≥1% 1h: 46.1% up / 43.7% dn; 3×: 46.1% / 44.7% | ≥1% 1h: 48.8% / 43.6%; 3×: 45.1% / 44.9% | AGREES — mild fade both |
| 4 Stop survival | scanner SL survives 40.2%; 80% needs 4.25% | survives 38.8%; 80% needs 2.78% | AGREES — same percentile, wider absolute |
| 5 Entry hour | overall 39.6%; 21:00 39.1%, 22:00 44.8% (n.s.) | overall 34.2%; 21:00 33.1%, 22:00 33.5% | AGREES — no hour edge |
| 6 Regime | SS 51.3/52.1%; engulf 47.9/45.6%; IFVG 56.1/58.0%, total 57.5% (n=181) | SS 53.1/48.8%; engulf 48.8/46.8%; IFVG 48.9/53.4%, total 50.7% (n=432) | DIFFERS on IFVG only (57.5% vs 50.7%) |
| 7 Vol clustering | lag-1 0.217; top-decile→above-median 68.5%; 24h high→high 50.3% | lag-1 0.260; 70.4%; 55.5% | AGREES — confirmed, slightly weaker |
| 8 Daily persistence | autocorr lag-1 +0.085; after −3% day next up 44.4% (n=124), mean −0.892% | autocorr ≈0; after −3% day 43.5% (n=62, inconclusive) | DIFFERS — hint now claimable |
| 9 R-multiples | +1.0R 49.2% EV −0.015R; +1.5R 37.0% −0.076R; +2.5R 21.7% −0.240R | +1.0R 47.1% −0.059R; +1.5R 36.3% −0.092R; +2.5R 20.7% −0.276R | AGREES — monotonic decline both |
| 10 Sweep depth | <0.1% 54.9% / 0.1–0.3% 51.8% / >0.3% 50.2% | 53.1% / 51.2% / 47.2% | AGREES — decline both; deep = flip on ETH, sub-flip on BTC |

## Ranked improvements — do the ETH results change the BTC batch's ranking?

1. **Adaptive vol-scaled stops / sizing — UNCHANGED, stays #1.** Confirmed on ETH at every checkpoint (lag-1 0.217; 68.5% vs 50% base; 50.3% vs 25% base; blocks 52.2%), only slightly weaker than BTC. New caveat: the 24h leg decayed in ETH's last 30% (30.7% vs 52.7% first 70%) while the 1h leg stayed stable (0.202/0.216) — prefer a shorter lookback or re-check the 24h leg before hard-coding it.
2. **Widen the stop, or gate the tight stop on filter strength — UNCHANGED, stays #2.** Same story (scanner SL at the 40th percentile of excursions, breakout entries survive worse than random), but the price is higher on ETH: 80% survival needs a 4.25% stop (BTC 2.78%). The ATR formula already scales with vol and still lands at the same percentile — vol-scaling the stop via ATR alone does not fix the percentile problem.
3. **Bank earlier — test TP1 at 1.0R on filtered setups — UNCHANGED, stays #3.** Monotonic EV decline confirmed (+1.0R −0.015R is the least-negative, and the only multiple with a non-negative EV under neither=0 accounting in either batch). Still a breakeven target, not a fix; test on filtered setups only.
4. **Downside-only post-−3%-day feature — UPGRADED from "follow-up only" to "pooled test now justified".** ETH gives it claimable n (124) in the same direction as BTC's hint, consistent across split halves. Still do not add it live — run the pooled BTC+ETH+BNB test first.
5. **OB stop: keep it as width, drop the "block holds" story — UNCHANGED.** ETH OBs hold below their own matched base, same as BTC.

**New follow-up candidate (not a ranked improvement):** pooled cross-asset IFVG test — ETH's full IFVG setup at 57.5% (n=181) vs BTC's 50.7% (n=432) is the batch's only pattern-level cross-asset difference; it needs a pooled sample and an R-multiple race before it means anything for the scanner.

**Explicitly NOT recommended (tested, no edge on ETH either):** hour filter / hour-based confidence boost (test 5); regime filter on reversal patterns (test 6 — shooting star and engulfing are coin flips in both regimes on both assets); sweep-depth filter (test 10); FVG as S/R or FVG-retest entries (test 2); momentum-chase input (test 3); naive prior-day-return ML feature (test 8 — daily autocorr ≈ 0 on both assets).
