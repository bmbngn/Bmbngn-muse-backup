# BNB 15m ten-test batch — consolidated results

**Date:** 2026-11-26 (WIB)
**Data:** Binance BNBUSDT spot. 15m candles: 76,896 (16 Sep 2024 – 25 Nov 2026); 1h candles: 19,224, same window. Source: `data.binance.vision` public klines zips (monthly + daily Nov 2026). Timestamp normalisation: open_time ≥ 1e14 treated as microseconds (÷1e6), else milliseconds (÷1e3). All hour-of-day work in WIB (UTC+7).
**Method rules (applied to every test):** claimed rate needs n≥100; base rate reported for comparison; split-sample first 70% vs last 30% of the window (split 30 Mar 2026 16:00/16:45 UTC); small-n cells reported as inconclusive, never claimed; definitions stated before results; structure tests (1, 2) use the distance-matched conditional base.
**Data incident:** none on the final pass. First download attempts failed on every 15m file while 1h succeeded — root cause was a script bug, not the source: `bnb_klines${tf}` expanded to `bnb_klines15m` (no such directory) for 15m while accidentally producing the correct `bnb_klines1h` for 1h. Fixed, re-ran: all 102 zips downloaded, zero 404s (26 monthly 2024-09–2026-10 + 25 daily Nov 1–25 per timeframe). Row counts exact: 76,896 × 15m and 19,224 × 1h, fully continuous (single 900s / 3600s step, no gaps), range 16 Sep 2024 00:00 UTC → 25 Nov 2026 23:45/23:00 UTC.
**Worker files:** `bnb_structure.py` (tests 1–2), `bnb_trend.py` (3, 8), `bnb_stops.py` (4, 9), `bnb_hours_regimes.py` (5, 6), `bnb_vol_sweep.py` (7, 10), `bnb_structure_base2.py` (distance-matched bases, BNB-matched parameters). Data in `data/bnb_klines15/` and `data/bnb_klines1h/`.

**One-line verdict:** 9 of 10 tests agree with BTC — no edge / no change. The single clear positive is volatility clustering (test 7), and it is *stronger* on BNB than on BTC. Two BTC findings do not replicate: the downside-only post-−3%-day hint (test 8) and the "deep sweeps reverse less" gradient (test 10). One new cell deserves a follow-up, not a change: bearish IFVG in a below-SMA200 regime at 59.0% (test 6).

---

## Test 1 — 4h order-block hold rate

**Definitions:** OBs per the scanner's v9 definition: last counter-trend 4h candle before a displaced move (body ≥ 1.2× median body of prior 20 4h candles), unmitigated = no later 4h close through it. Point-in-time testing (first 15m close inside the zone from the expected side; hold = ≥0.5% away in the OB's direction within 3h without a 15m close through the far edge; break = close through the far edge). 4h candles UTC-aligned, built from 15m data.
**Results:** 571 OBs formed, 547 first-retested, 365 decided. **Hold 75.6%** (276 hold / 89 break); bull 74.5% (n=188), bear 76.8% (n=177); age <24h 75.3% (n=259) vs ≥24h 76.4% (n=106) — no freshness effect. Split: first 70% 78.8% (n=255) vs last 30% 68.2% (n=110).
**Base rate:** median zone width 0.98% (BTC 0.95%), median actual break distance (entry close → far edge) 0.831% (BTC 0.779%). Against the **distance-matched conditional base** (random 3h windows, +0.5% target vs 0.831% close-through barrier, win among decided): **71.4% bull / 73.8% bear**. OBs hold ~3pp *above* base overall — but the excess is entirely in the first 70% (78.8% vs ~72% base); the last 30% (68.2%) is *below* base. At a 1.0% target: OBs 56.8% vs base 47.9% bull / 53.3% bear; split 61.5% → 44.9% (last-30% n=69, below the claim bar).
**BNB vs BTC:** BTC 69.4% vs base 71.2%/73.3% (below base); BNB 75.6% vs base 71.4%/73.8% (above base in-sample, below base out-of-sample). **Agrees in substance, differs in sign:** neither asset shows a stable, split-robust OB edge.
**Scanner implication: no change.** Do not add OB-retest entries; do not strengthen the lateness gate on hold-rate grounds. The v9 OB stop's value, if any, is width only.

## Test 2 — Unmitigated 15m FVG as support/resistance

**Definitions:** 15m FVG at candle j: bullish if low[j] > high[j−2], bearish if high[j] < low[j−2]; unmitigated = never closed through. First 15m close inside the gap after formation; bounce = ≥0.5% away within 3h without a close through the far edge; break-through = close through the far edge.
**Results:** 17,806 FVGs formed; 8,506 retested (47.8%); **9,170 (51.5%) inverted before any retest**. Decided n=7,974: **bounce 32.5%**, break 67.5%, neither 6.3%. Bull 33.2%, bear 31.7%. Split: 34.5% → 27.8%. Dedup (≥12 candles apart): 32.2% — stable.
**Base rate:** median gap 0.085% wide (BTC 0.067%), so the far edge is ~6× closer than the 0.5% target. Distance-matched conditional base: **29.3% bull / 29.4% bear**. FVGs bounce only ~3pp above base — and still break 67.5% of the time; the last 30% (27.8%) is *below* base.
**BNB vs BTC:** BTC 28.4% vs base 23.9%/25.0% (+4pp); BNB 32.5% vs base 29.3%/29.4% (+3pp). **Agrees.**
**Scanner implication: no change.** Do not use unmitigated 15m FVGs as S/R; do not add FVG-retest entries. More than half of all FVGs never survive to a retest at all.

## Test 3 — Momentum continuation (1h)

**Definitions:** trigger = 1h candle body move (close−open)/open; hit = next-1h / next-3h close-to-close return in the same direction as the trigger. Also 3 consecutive same-direction 1h candles (by body).
**Results:** after a ≥1% candle: next-1h hit **49.0% up (n=557) / 41.1% down (n=640)**; next-3h 51.0% / 40.6%; mean continuation return ~0 up, −0.067%/−0.137% down. After 3× same direction (n=2,349 up / 1,978 down): next-1h hit **47.8% / 44.7%**, next-3h 49.4% / 46.8% — below base at both horizons. ≥2% down (n=102): next-1h 38.2%, mean −0.161% — a fade hint, but the last-30% cell is n=14, so it is not claimable as a rule. ≥2% up (n=78) and ≥3% cells (n=24/29) are **inconclusive (n<100)**.
**Base rate:** next-1h up 51.2%, next-3h up 51.7%.
**BNB vs BTC:** BTC ≥1% next-1h 48.8% up / 43.6% down; BNB 49.0% / 41.1%. **Agrees, with the down-side fade slightly stronger on BNB.**
**Scanner implication: no change, and a warning.** Do not add a "chase the last 1–3 strong hours" momentum input; the evidence points the other way (fade), though too thinly to build a fade rule on.

## Test 4 — Optimal stop distance

**Definitions:** momentum entry = 1h close above the prior 20-period high (long) or below the prior 20-period low (short), entry = that close; forward window next 24 1h candles; adverse excursion = worst low (long) / worst high (short). Scanner SL = max(1.5×ATR(14h), p90 adverse 1h wick over 72h + 0.5×ATR), floor 0.5% — base wick stop, before round-number nudge and v9 OB stop.
**Results:** n=1,897 entries (long 1,058 / short 839). Survival over 24h: **1% → 36.7%, 1.5% → 52.5%, 2% → 63.9%, 2.5% → 73.1%**. Scanner's own SL (median 1.06%) survives only **38.3%** — it sits at the **38th percentile** of the adverse-excursion distribution (median excursion 1.42% > median stop 1.06%). 80% survival needs **3.08%**, 90% needs 4.29%. Split: scanner-SL survival 37.6% first 70% vs 40.1% last 30%.
**Base rate:** random entry (n=2,000): scanner-SL survival 43.2%; survival 40.4% / 55.4% / 65.9% / 74.2% at 1 / 1.5 / 2 / 2.5%. **Breakout entries survive worse than random at every distance** — the entry is adverse-selected for pullbacks.
**BNB vs BTC:** BTC scanner-SL survival 38.8%, median SL 0.97%, median excursion 1.31%, 80% survival 2.78%. **Agrees, and BNB is slightly worse on every number** (wider excursions: median 1.42% vs 1.31%; 80% survival 3.08% vs 2.78%).
**Scanner implication: widen the stop or gate it on filter strength — same as BTC, marginally stronger case.** Widen toward ~2.5–3.1% (accepting lower leverage / worse ratio), or keep the tight stop only where the scanner's other filters demonstrably add edge. Re-test SL survival on tier-passing setups only before deciding.

## Test 5 — Entry-hour edge

**Definitions:** same 1h 20-period breakout signal as test 4; entry hour = WIB hour of the signal candle's close; outcome over next 24 1h candles: hit if price reaches +1.5% in the signal direction before −1% against (1h touch checks).
**Results:** overall **34.7% hit (n=1,901)**; long 33.9% (n=1,061), short 35.7% (n=840); deduped 33.2% (n=669). **21:00 WIB: 31.0% (n=116, SE 4.3pp); 22:00: 34.5% (n=119, SE 4.4pp)** — 21:00 below the overall rate, 22:00 at it; z vs other hours −0.86 / −0.06, p ≈ 0.39 / 0.95. No hour claims an edge: the highest-looking (19:00, 45.3%) has n=64, below the bar, and every hour's 95% CI overlaps the overall rate. Split: 21:00 31.0%/31.1%, 22:00 36.9%/28.6% (first 70% / last 30%).
**BNB vs BTC:** BTC overall 34.2%, 21:00 33.1% (n=136), 22:00 33.5% (n=167). **Agrees.**
**Scanner implication: no change.** The 21:00 slot is justified by volume/move (earlier volume study), not by a better hit rate. Do not add an hour filter or hour-based confidence boost.

## Test 6 — Regime split

**Definitions:** regime = 1h close above vs below its 200-period simple MA (causal, last completed 1h candle). Patterns exactly as in the earlier work: (a) shooting star, (b) bearish engulfing, (c) FULL IFVG + liquidity sweep + HTF level. Outcome = predicted direction over next 3h (12× 15m candles).
**Results:** shooting star above SMA200 **51.3% (n=1,086)** / below 45.3% (n=890); bearish engulfing above 47.6% (n=3,915) / below 46.3% (n=3,438); IFVG full above 47.3% (n=239) / below **59.0% (n=178)**; IFVG overall 52.6% (n=422).
**Base rate:** shooting star's 48.5% overall vs the 48.9% base rate of "down over 3h after any uptrend candle" — the pattern adds nothing. Bearish engulfing 47.0% overall is below the ~48–49% down base.
**BNB vs BTC:** BTC IFVG full above 48.9% (n=235) / below 53.4% (n=193), overall 50.7%. **Mostly agrees — except the IFVG-below-SMA200 cell: BNB 59.0% (n=178) vs BTC 53.4% (n=193).** On BNB it holds in both split halves (56.6% first 70% n=106; 62.5% last 30% n=72 — the latter below the claim bar on its own) and the 95% CI [51.8%, 66.2%] excludes 50%. Caveats: one cell out of six pattern×regime cells (multiple-comparison risk); the mirror cell (above SMA200) is 47.3%; n=178 is modest. **Follow-up candidate only: pool IFVG-below-SMA200 across BTC+ETH+BNB before any scanner use. Do not add a regime filter now.**
**Scanner implication: no change.** No pattern flips to >60% in either regime. Do not add a regime filter to reversal-pattern logic.

## Test 7 — Volatility clustering

**Definitions:** |1h move| = |close−open|/open per 1h candle (median 0.238%, 90th pct 0.800%). Top-decile test: after a top-decile |move| hour, is the next hour above median? 24h test: rolling 24h windows, window vol = sum of |1h moves|; high-vol 24h = top quartile; next 24h = the following 24 non-overlapping hours.
**Results:** lag-1/2/3 autocorrelation of |1h move|: **0.278 / 0.227 / 0.196**. After a top-decile hour, next hour above median: **71.5% (n=1,923)** vs 50% base. Split: 73.2% / 63.8%. After a high-vol 24h, next 24h also top-quartile: **60.2% (n=4,798)** vs 25% base; non-overlapping-block check 61.5% (n=200). Split: 61.5% / 49.6%. Mean next-24h summed |move| 12.87% after high-vol vs 7.21% after non-high.
**BNB vs BTC:** BTC lag-1 0.260, top-decile→above-median 70.4%, 24h persistence 55.5% (blocks 57.0%). **Agrees and is stronger on BNB on every number.**
**Scanner implication: concrete improvement — adaptive vol-scaled stops and sizing (ranked #1, strengthened).** A fixed-% stop is hit far more often in the high-vol regime that reliably follows a high-vol day, so stops should scale with recent realised vol (e.g. a multiple of recent 24h summed |move| or ATR percentile) and/or position size should shrink after high-vol days. Caveat: clustering predicts magnitude, not direction — vol-scaled risk only, never long/short bias.

## Test 8 — Daily trend persistence

**Definitions:** daily candles built from 1h data, WIB calendar days (802 days). Daily return = (day close − day open)/day open. Base: 51.0% up days, unconditional next-day up 51.1%.
**Results:** daily-return autocorrelation ≈ 0 at lags 1–5 (lag 1: **+0.011**; all |r| ≤ 0.056). After a +3% day (n=71): next day up **46.5%** vs 51.1% base, median −0.22% — no upside persistence. After a −3% day (n=79): next day up **48.1%** vs 51.1% base, mean −0.30%, median −0.06% — no downside continuation either; split halves disagree (first 70% 50.9%, last 30% 40.9% with n=22).
**BNB vs BTC:** BTC after −3% day: next day up 43.5% (n=62), mean −0.58% — a downside-continuation hint, consistent across day definitions and split halves but n<100. **Differs: the BTC hint does NOT replicate on BNB** (48.1% vs 43.5%; BNB split halves disagree). Pooled cross-asset evidence is now mixed.
**Scanner implication: no change — and ranked improvement #4 (downside-only post-−3%-day feature) is weakened.** Do not add a naive prior-day-return feature. The −3%-day feature now needs a pooled cross-asset test, not a single-asset follow-up.

## Test 9 — R-multiple hit rates

**Definitions:** same test-4 momentum entry; R = scanner's ATR-based stop at entry; race within next 24 1h candles: +kR favourable vs −1R adverse (stop-first on same-candle both-touch; neither = neither touched in 24h). Expectancy = hit×k − (1−hit)×1 in R units (neither charged as a full −1R loss; the neither=0 variant is also reported).
**Results:** n=1,897 per target. **+1.0R: hit 48.7%, EV −0.026R** (neither=0: +0.013R); **+1.5R (TP1): hit 36.5%, EV −0.087R** (breakeven needs 40%; neither=0: +0.003R); +2.0R: 28.0%, −0.159R; **+2.5R (TP2): hit 22.0%, EV −0.231R** (breakeven needs 28.6%; neither=0: −0.049R); +3.0R: 17.3%, −0.306R. Expectancy falls monotonically with target — **best multiple is +1.0R and even it is breakeven at best**. Split stable (+1.5R: 35.2% vs 40.1%). Long +1.5R 34.7% vs short 38.9% — neither side profitable at TP2.
**Base rate:** random entry: +1.5R hit 35.1% (EV −0.121R), +2.5R hit 18.6%. The breakout entry beats random by only +1.4pp / +3.4pp — negligible, and fees (~0.15R/round trip at median R 1.06%) push even the breakeven cases negative.
**BNB vs BTC:** BTC +1.0R 47.1%/−0.059R, +1.5R 36.3%/−0.092R, +2.5R 20.7%/−0.276R. **Agrees almost exactly.**
**Scanner implication: no change to the TP ladder on this evidence alone — but no validation either.** Do not loosen TP2 or chase higher multiples — expectancy gets worse with distance. If anything the data favour banking earlier (+1.0R least-negative), but that is a breakeven target, not a fix. Any TP claim must be re-tested on the scanner's *filtered* (tier-passing) setups, not raw breakouts — the ladder alone carries no edge.

## Test 10 — Sweep depth vs reversal

**Definitions:** liquidity sweep exactly as in the BTC batch (15m candle wicks beyond prior-20-candle swing high/low, closes back inside). Depth = wick excess beyond the swing as % of price. Buckets: <0.1%, 0.1–0.3%, >0.3%. Outcome: close 12 candles later vs sweep close; reversal = opposite the sweep direction.
**Results:** pooled hit rate is FLAT with depth: **<0.1% → 51.3% (n=5,303), 0.1–0.3% → 52.2% (n=1,997), >0.3% → 50.5% (n=473)**; mean signed 3h return −0.001% → +0.034% → −0.050%. Holds in both split halves and in a deduped sensitivity check (>0.3% hit 49.6%, n=238). All sweeps pooled: 51.5% hit (n=7,773), mean signed return +0.005%. By side, deep sweep-of-highs 46.0% (n=189) vs deep sweep-of-lows 53.5% (n=284) — opposite directions, both small-n, no consistent story.
**Base rate:** plain 3h directional base 51.5% up / 48.3% down — the sweep alone is barely an edge at all.
**BNB vs BTC:** BTC fell with depth: 53.1% → 51.2% → 47.2% ("deep sweeps reverse less"). **Differs: BNB shows no depth gradient at all — flat ~51–52% across buckets.** The BTC gradient does not replicate.
**Scanner implication: no change.** Do not add a "deep sweep = stronger reversal" filter — on BNB there is no gradient to exploit, and on BTC it pointed the other way. Ignore sweep depth entirely.

---

## Ranked scanner improvements — BNB verdict on the BTC batch's ranking

1. **Adaptive vol-scaled stops / sizing — Test 7. STRENGTHENED.** BNB clustering is stronger than BTC on every number (lag-1 autocorr 0.278 vs 0.260; top-decile→above-median 71.5% vs 70.4%; 24h persistence 60.2% vs 55.5%, blocks 61.5% vs 57.0%). Stays #1.
2. **Widen the stop, or gate the tight stop on filter strength — Test 4. UNCHANGED, marginally stronger case.** BNB scanner-SL survival 38.3% (BTC 38.8%); 80% survival needs 3.08% (BTC 2.78%). Stays #2.
3. **Bank earlier — test TP1 at 1.0R on filtered setups — Test 9. UNCHANGED.** BNB expectancy is near-identical to BTC (+1.0R −0.026R vs −0.059R; +1.5R −0.087R vs −0.092R; +2.5R −0.231R vs −0.276R). Stays #3.
4. **Downside-only post-−3%-day feature — follow-up test only, do not add now — Test 8. WEAKENED.** The BTC hint (43.5% next-day up, n=62) does not replicate on BNB (48.1%, n=79; split halves disagree). Now needs a pooled cross-asset test; a single-asset follow-up is no longer enough.
5. **OB stop: keep it as width, drop the "block holds" story — Test 1. UNCHANGED.** BNB OBs hold 75.6% vs a 71.4%/73.8% distance-matched base, but the excess vanishes in the last 30% (68.2% vs base) — no stable edge, same conclusion as BTC despite the opposite in-sample sign.

**New follow-up candidate (not a ranked improvement):** IFVG + sweep + HTF, bearish, below SMA200 — BNB 59.0% (n=178, both split halves agree, 95% CI excludes 50%) vs BTC 53.4% (n=193). Pool across BTC+ETH+BNB before any scanner use; one cell out of six, multiple-comparison risk.

**Explicitly NOT recommended (tested, no edge — same as BTC):** hour filter / hour-based confidence boost (test 5 — 21:00 31.0%, 22:00 34.5% vs 34.7% overall); regime filter on reversal patterns (test 6 — nothing >60% in either regime except the one follow-up cell above); sweep-depth filter (test 10 — flat 51–52% across buckets on BNB, no gradient); FVG as S/R or FVG-retest entries (test 2 — 32.5% bounce, 67.5% break); momentum-chase input (test 3 — continuation 41–49% vs ~51% base, i.e. mild fade); naive prior-day-return ML feature (test 8 — daily autocorr ≈ 0).

## Method note (for future structure tests)

Raw hold/bounce rates are dominated by geometry (target distance vs far-edge distance), not by structure. BNB confirms the BTC lesson: the OB hold rate (75.6%) and FVG bounce rate (32.5%) both look meaningful against a plain reach base and both collapse to ~base once compared against a **distance-matched conditional base** (BNB: OB 71.4%/73.8%, FVG 29.3%/29.4%). Any future structure test must use that comparator — and must use the asset's own medians (BNB break distance 0.831% vs BTC 0.779%; BNB FVG gap 0.085% vs BTC 0.067%).
