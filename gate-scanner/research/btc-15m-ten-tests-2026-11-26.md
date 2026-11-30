# BTC 15m ten-test batch — consolidated results

**Date:** 2026-11-26 (WIB)
**Data:** Binance BTCUSDT spot. 15m candles: 76,896 (16 Sep 2024 – 25 Nov 2026); 1h candles: 19,224, same window. Source: `data.binance.vision` public klines zips (monthly + daily Nov 2026). Timestamp normalisation: open_time ≥ 1e14 treated as microseconds (÷1e6), else milliseconds (÷1e3). All hour-of-day work in WIB (UTC+7).
**Method rules (applied to every test):** claimed rate needs n≥100; base rate reported for comparison; split-sample first 70% vs last 30% of the window; small-n cells reported as inconclusive, never claimed; definitions stated before results.
**Data incident:** `/tmp` was wiped mid-batch. The structure worker re-downloaded all 51 15m zips into durable storage (`research/data/btc_klines15/`) and re-ran — every headline number reproduced exactly.
**Worker files:** `worker-structure.md` (tests 1–2), `worker-trend.md` (3, 8), `worker-stops.md` (4, 9), `worker-hours-regimes.md` (5, 6), `worker-vol-sweep.md` (7, 10). Scripts alongside each.

**One-line verdict:** 9 of 10 tests say "no edge / no change". The single clear positive is volatility clustering (test 7), which justifies adaptive vol-scaled risk. The stop is too tight and the TP ladder carries no edge on raw entries (tests 4, 9) — any scanner edge must come from its filters, not the ladder.

---

## Test 1 — 4h order-block hold rate

**Definitions:** OBs per the scanner's v9 definition (`gate_scan.py` lines 246–340): last counter-trend 4h candle before a displaced move (body ≥ 1.2× median body of prior 20 4h candles), unmitigated = no later 4h close through it. Point-in-time testing (the scanner's end-of-data "live" OB list is survivorship-biased). First 15m close inside the zone from the expected side; hold = ≥0.5% away in the OB's direction within 3h without a 15m close through the far edge; break = close through the far edge. 4h candles UTC-aligned, built from 15m data.
**Results:** 590 OBs formed, 558 first-retested, 360 decided. **Hold 69.4%** (250 hold / 110 break); bull 67.9% (n=184), bear 71.0% (n=176); age <24h 70.9% (n=254) vs ≥24h 66.0% (n=106, not significant). Split: first 70% 72.9% (n=247) vs last 30% 61.9% (n=113).
**Base rate:** the headline flatters — median zone width 0.95%, break distance 0.779% vs the 0.5% target. Against the **distance-matched conditional base** (random 3h windows, +0.5% target vs 0.78% close-through barrier, win among decided): **71.2% bull / 73.3% bear**. OBs hold at exactly the base rate, if anything below it. At a 1.0% target: OBs 43.9% vs base 45–50%.
**Scanner implication: no change.** The v9 OB stop's value, if any, is purely that it is *wider* than the wick stop — not that the block is a real level. Do not add OB-retest entries; do not strengthen the lateness gate (4× rule) on hold-rate grounds; do not describe OBs as high-probability hold levels.

## Test 2 — Unmitigated 15m FVG as support/resistance

**Definitions:** 15m FVG at candle j: bullish if low[j] > high[j−2], bearish if high[j] < low[j−2]; unmitigated = never closed through. First 15m close inside the gap after formation; bounce = ≥0.5% away within 3h without a close through the far edge; break-through = close through the far edge.
**Results:** 17,922 FVGs formed; 8,056 retested (45.0%); **9,740 (54.3%) inverted before any retest**. Decided n=7,301: **bounce 28.4%**, break 71.6%, neither 9.4%. Bull 29.2%, bear 27.6%. Split: 29.5% → 25.8%. Dedup (≥12 candles apart): 28.0% — stable.
**Base rate:** median gap only 0.067% wide, so the far edge is ~8× closer than the 0.5% target. Distance-matched conditional base: **23.9% bull / 25.0% bear**. FVGs bounce only ~4pp above base — and still break 71.6% of the time.
**Scanner implication: no change.** Do not use unmitigated 15m FVGs as S/R; do not add FVG-retest entries. More than half of all FVGs never survive to a retest at all.

## Test 3 — Momentum continuation (1h)

**Definitions:** trigger = 1h candle body move (close−open)/open; hit = next-1h / next-3h close-to-close return in the same direction as the trigger. Also 3 consecutive same-direction 1h candles (by body).
**Results:** after a ≥1% candle (the only adequately powered cells): next-1h hit **48.8% up (n=426) / 43.6% down (n=452)**; next-3h 48.6% / 44.0%; mean continuation return ~0 or negative. After 3× same direction (n=2,162 up / 2,085 down): next-1h hit **45.1% / 44.9%**, next-3h 44.4% / 45.6% — ~5pp *below* base at both horizons, consistent in both split halves. ≥2% (n=67/70) and ≥3% (n=13/16) cells lean the same way but are **inconclusive (n<100)**.
**Base rate:** next-1h up 50.2%, next-3h up 50.5%.
**Scanner implication: no change, and a warning.** Do not add a "chase the last 1–3 strong hours" momentum input; the evidence points the other way (fade), though too thinly to build a fade rule on.

## Test 4 — Optimal stop distance

**Definitions:** momentum entry = 1h close above the prior 20-period high (long) or below the prior 20-period low (short), entry = that close; forward window next 24 1h candles; adverse excursion = worst low (long) / worst high (short). Scanner SL = max(1.5×ATR(14h), p90 adverse 1h wick over 72h + 0.5×ATR), floor 0.5% — base wick stop, before round-number nudge and v9 OB stop.
**Results:** n=1,793 entries (long 920 / short 873). Survival over 24h: **1% → 39.4%, 1.5% → 55.3%, 2% → 66.8%, 2.5% → 76.0%**. Scanner's own SL (median 0.97%) survives only **38.8%** — it sits at the **39th percentile** of the adverse-excursion distribution (median excursion 1.31% > median stop 0.97%). 80% survival needs **2.78%**, 90% needs 3.80%. Split stable (38.5% first 70% vs 39.4% last 30%).
**Base rate:** random entry (n=2,000): scanner-SL survival 44.8%; survival 44.8% / 60.2% / 69.7% / 77.8% at 1 / 1.5 / 2 / 2.5%. **Breakout entries survive worse than random at every distance** — the entry is adverse-selected for pullbacks.
**Scanner implication: widen the stop or gate it on filter strength.** Either widen toward ~2.5–2.8% (≈76–80% survival) and accept lower leverage / worse ratio (a 2.8% stop at the 15/SL% rule cuts leverage from ~15× to ~5× and needs ~4.2% just to reach TP1 1.5R), or keep the tight stop only where the scanner's other filters (anchor, ML, tiers) demonstrably add edge — the raw breakout entry has none (see test 9). Re-test SL survival on tier-passing setups only before deciding.

## Test 5 — Entry-hour edge

**Definitions:** same 1h 20-period breakout signal as test 4; entry hour = WIB hour of the signal candle's close; outcome over next 24 1h candles: hit if price reaches +1.5% in the signal direction before −1% against (1h touch checks).
**Results:** overall **34.2% hit (n=1,800)**; long 31.9% (n=927), short 36.7% (n=873); deduped 32.7% (n=655). **21:00 WIB: 33.1% (n=136, SE 4.0pp); 22:00: 33.5% (n=167, SE 3.7pp)** — both below the overall rate; z vs other hours −0.29 / −0.20, p ≈ 0.77 / 0.84. No hour claims an edge: the highest-looking (11:00, 50.0%) has n=54, below the bar, and every hour's 95% CI overlaps the overall rate. Split stable: 21:00 33.0%/33.3%, 22:00 32.8%/35.4% (first 70% / last 30%).
**Scanner implication: no change.** The 21:00 slot is justified by volume/move (earlier volume study), not by a better hit rate. Do not add an hour filter or hour-based confidence boost.

## Test 6 — Regime split

**Definitions:** regime = 1h close above vs below its 200-period simple MA (causal, last completed 1h candle). Patterns exactly as in the earlier work: (a) shooting star, (b) bearish engulfing, (c) FULL IFVG + liquidity sweep + HTF level (from `/tmp/btc_ifvg.py`). Outcome = predicted direction over next 3h (12× 15m candles).
**Results:** shooting star above SMA200 **53.1% (n=1,070)** / below 48.8% (n=970); bearish engulfing above 48.8% (n=3,721) / below 46.8% (n=3,603); IFVG full above 48.9% (n=235) / below 53.4% (n=193); IFVG overall 50.7% (n=432), matching the earlier work.
**Base rate:** shooting star's 51.0% overall exactly equals the 51.0% base rate of "down over 3h after any uptrend candle" — the pattern adds nothing. The one 60.0% cell (IFVG below SMA200, last 30%) is n=65, below the bar, first-70% counterpart 50.0% — noise, not claimed.
**Scanner implication: no change.** No pattern flips to >60% in either regime. Do not add a regime filter to reversal-pattern logic; the IFVG setup stays a coin flip.

## Test 7 — Volatility clustering

**Definitions:** |1h move| = |close−open|/open per 1h candle (median 0.202%, 90th pct 0.698%). Top-decile test: after a top-decile |move| hour, is the next hour above median? 24h test: rolling 24h windows, window vol = sum of |1h moves|; high-vol 24h = top quartile; next 24h = the following 24 non-overlapping hours.
**Results:** lag-1/2/3 autocorrelation of |1h move|: **0.260 / 0.191 / 0.179**. After a top-decile hour, next hour above median: **70.4% (n=1,923)** vs 50% base. Split: 72.2% / 64.4%. After a high-vol 24h, next 24h also top-quartile: **55.5% (n=4,777)** vs 25% base; non-overlapping-block check 57.0% (n=200). Split: 57.7% / 46.5%. Mean next-24h summed |move| 10.38% after high-vol vs 6.46% after non-high.
**Scanner implication: concrete improvement — adaptive vol-scaled stops and sizing.** A fixed-% stop is hit far more often in the high-vol regime that reliably follows a high-vol day, so stops should scale with recent realised vol (e.g. a multiple of recent 24h summed |move| or ATR percentile) and/or position size should shrink after high-vol days. Caveat: clustering predicts magnitude, not direction — vol-scaled risk only, never long/short bias.

## Test 8 — Daily trend persistence

**Definitions:** daily candles built from 1h data, WIB calendar days (802 days; UTC-day robustness check agrees). Daily return = (day close − day open)/day open. Base: 51.1% up days, unconditional next-day up 51.2%.
**Results:** daily-return autocorrelation ≈ 0 at lags 1–5 (lag 1: **+0.023 WIB / −0.024 UTC**; all |r| ≤ 0.055; sign flips between day definitions). After a +3% day (n=69): next day up **47.8%** vs 51.2% base, median −0.11% — no upside persistence. After a −3% day (n=62): next day up **43.5%** vs 51.2% base, mean −0.58%, median −0.49% — a downside-continuation hint, consistent across day definitions and split halves, but **inconclusive (n<100)**.
**Scanner implication: no change to the ML's 24h-direction premise, but no support for it either.** The ML's ~55–60% accuracy cannot come from raw daily autocorrelation (there is none) — its edge must come from its features. Do not add a naive prior-day-return feature. Follow-up candidate only: a downside-only post-−3%-day feature, pending a larger sample.

## Test 9 — R-multiple hit rates

**Definitions:** same test-4 momentum entry; R = scanner's ATR-based stop at entry; race within next 24 1h candles: +kR favourable vs −1R adverse (stop-first on same-candle both-touch; neither = neither touched in 24h). Expectancy = hit×k − (1−hit)×1 in R units (neither charged as a full −1R loss; the neither=0 variant is also reported).
**Results:** n=1,793 per target. **+1.0R: hit 47.1%, EV −0.059R; +1.5R (TP1): hit 36.3%, EV −0.092R** (breakeven needs 40%); +2.0R: 26.7%, −0.199R; **+2.5R (TP2): hit 20.7%, EV −0.276R** (breakeven needs 28.6%); +3.0R: 16.2%, −0.351R. Expectancy falls monotonically with target — **best multiple is +1.0R and even it is breakeven at best**. Split stable (+1.5R: 36.3% vs 36.5%). Long +1.5R 33.0% vs short 39.7% — neither side profitable at TP2.
**Base rate:** random entry: +1.5R hit 34.9% (EV −0.128R), +2.5R hit 18.1%. The breakout entry beats random by only +1.4pp / +2.6pp — negligible, and fees (~0.15R/round trip at median R 0.97%) push even the breakeven cases negative.
**Scanner implication: no change to the TP ladder on this evidence alone — but no validation either.** Do not loosen TP2 or chase higher multiples — expectancy gets worse with distance. If anything the data favour banking earlier (+1.0R least-negative), but that is a breakeven target, not a fix. Any TP claim must be re-tested on the scanner's *filtered* (tier-passing) setups, not raw breakouts — the ladder alone carries no edge.

## Test 10 — Sweep depth vs reversal

**Definitions:** liquidity sweep exactly as in `/tmp/btc_ifvg.py` (15m candle wicks beyond prior-20-candle swing high/low, closes back inside). Depth = wick excess beyond the swing as % of price. Buckets: <0.1%, 0.1–0.3%, >0.3%. Outcome: close 12 candles later vs sweep close; reversal = opposite the sweep direction.
**Results:** pooled hit rate falls with depth: **<0.1% → 53.1% (n=5,111), 0.1–0.3% → 51.2% (n=2,050), >0.3% → 47.2% (n=417)**; mean signed 3h return +0.013% → −0.001% → −0.069%. Holds in both split halves and in a deduped sensitivity check (>0.3% hit 45.5%, n=202). All sweeps pooled: 52.3% hit (n=7,578), mean signed return +0.005%.
**Base rate:** plain 3h directional base ~50.7% up / 49.3% down — the sweep alone is barely an edge at all, and deep sweeps reverse *less* than a coin flip.
**Scanner implication: no change.** Do not add a "deep sweep = stronger reversal" filter — the data say the opposite. Deep sweeps look like momentum, not traps. Ignore sweep depth entirely (treat >0.3% as a mild continuation warning at most).

---

## Ranked scanner improvements (proposals only — nothing implemented)

1. **Adaptive vol-scaled stops / sizing — Test 7.** Lag-1 autocorr of |1h move| 0.260; after a top-decile hour the next hour is above-median vol 70.4% (n=1,923) vs 50% base; after a high-vol 24h the next 24h is top-quartile 55.5% (n=4,777) vs 25% base, confirmed on non-overlapping blocks (57.0%). Proposal: scale the SL distance (and/or shrink size) by recent realised vol — e.g. a multiple of the recent 24h summed |1h move| or an ATR percentile — so the stop widens automatically in the high-vol regime that reliably follows high-vol days. Magnitude-only; never use it for direction.
2. **Widen the stop, or gate the tight stop on filter strength — Test 4.** Scanner SL (median 0.97%) survives only 38.8% of raw breakout entries over 24h (39th percentile of adverse excursion); 80% survival needs 2.78%. Proposal: widen toward ~2.5–2.8% (accepting leverage ~15×→~5× and a worse ratio), OR keep the tight stop only for setups where the other filters demonstrably add edge. Decide only after re-testing SL survival on tier-passing setups, not raw breakouts.
3. **Bank earlier — test TP1 at 1.0R on filtered setups — Test 9.** Expectancy falls monotonically with target (+1.0R −0.059R, +1.5R −0.092R, +2.5R −0.276R); +1.0R is least-negative. Proposal: test a 1.0R first bank on the scanner's filtered setups before any ladder change; do NOT extend TPs higher — every step up loses more.
4. **Downside-only post-−3%-day feature — follow-up test only, do not add now — Test 8.** After a −3% day the next day is up only 43.5% (vs 51.2% base), mean −0.58%, consistent across day definitions and split halves — but n=62, below the claim bar. Proposal: test on a larger or pooled cross-asset sample first.
5. **OB stop: keep it as width, drop the "block holds" story — Test 1.** OBs hold at the distance-matched base rate (69.4% vs 71–73%), so the v9 stop's value is width only. Proposal: no lateness-gate strengthening on hold-rate grounds (age split shows no freshness effect either: <24h 70.9% vs ≥24h 66.0%, n.s.); consider a separate test of OB-high vs wick-level stop hit rates from actual entries (not covered here).

**Explicitly NOT recommended (tested, no edge):** hour filter / hour-based confidence boost (test 5 — 21:00 33.1%, 22:00 33.5% vs 34.2% overall); regime filter on reversal patterns (test 6 — nothing >60% in either regime); sweep-depth filter (test 10 — deep sweeps reverse less, 47.2%); FVG as S/R or FVG-retest entries (test 2 — 28.4% bounce, 71.6% break); momentum-chase input (test 3 — continuation 44–49% vs ~50% base, i.e. mild fade); naive prior-day-return ML feature (test 8 — daily autocorr ≈ 0).

## Method note (for future structure tests)

Raw hold/bounce rates are dominated by geometry (target distance vs far-edge distance), not by structure. Test 1's 69.4% OB hold and test 2's 28.4% FVG bounce both look meaningful against a plain reach base — and both collapse to ~base once compared against a **distance-matched conditional base** (random 3h windows with the same target and the same adverse barrier, win among decided). Any future structure test must use that comparator.
