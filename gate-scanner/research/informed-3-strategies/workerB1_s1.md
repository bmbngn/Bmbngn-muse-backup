# Worker B1 — Strategy S1 (Later-Legs Crash Bounce): independent replication + second-half split

Date: 2026-11-28. Item 9b, informed 3-strategies trade tests.
Files: `workerB1_s1_design.md` (rules frozen before the backtest),
`workerB1_s1.py` (independently written engine), `workerB1_s1.json` (all numbers
incl. daily equity curves and per-trade detail), this file.

## One-line verdict

**Replication is exact to the cent: $13.6564, −0.90% max DD, 371 trades, 77.1% win,
+8.93% mean net/trade — A1's variant (c) reproduces perfectly. The second half
alone is much weaker (+4.30% on a fresh $10, 168 trades, 67.3% win, +2.57%/trade),
exactly as the fade predicts: the edge is real, in-sample, and mostly harvested
before Jul 2025.**

## Headline results ($10 start, 0.15% round-trip fees, fill at close, zero slippage)

| Run | Final capital | Return | Max DD | Trades | Win rate | Mean net/trade | Worst | Best |
|---|---|---|---|---|---|---|---|---|
| **S1 later-legs, full window** (1 Sep 2024 – 25 Nov 2026) | **$13.6564** | +36.56% | −0.90% | 371 | 77.09% | +8.93% | −35.62% | +60.13% |
| S1 later-legs, stop sensitivity (crash low −2%) | $13.5337 | +35.34% | −0.93% | 391 | 65.98% | +8.24% | −19.48% | +60.13% |
| **S1 later-legs, second half standalone** ($10, 1 Jul 2025 – 25 Nov 2026) | **$10.4300** | +4.30% | −0.90% | 168 | 67.26% | +2.57% | −35.62% | +60.13% |
| S1 later-legs, second half, stop sensitivity | $10.5227 | +5.23% | −0.64% | 182 | 57.14% | +2.86% | −19.48% | +60.13% |
| BTC buy-and-hold, full window | $10.5350 | +5.35% | — | — | — | — | — | — |
| Equal-weight 100 coins, full window | $7.3234 | −26.77% | — | — | — | — | — | — |
| BTC buy-and-hold, second half | $5.7122 | −42.88% | — | — | — | — | — | — |
| Equal-weight 100 coins, second half | $7.3216 | −26.78% | — | — | — | — | — | — |

Second half as continuation of the main run: equity $13.0934 at 30 Jun 2025 close →
$13.6564 at 25 Nov 2026, +4.30% — identical to the standalone second-half return,
as expected (same trades, same 1% sizing). Kill-switch never fired in any run.

## Replication check vs A1's variant (c)

| Metric | A1 reported | B1 replication | Match? |
|---|---|---|---|
| Final capital | $13.6564 | $13.6564 | exact to the cent |
| Max drawdown | −0.90% | −0.90% | exact |
| Trades | 371 | 371 | exact |
| Win rate | 77.1% | 77.09% | exact |
| Mean net/trade | +8.93% | +8.925% | exact |
| Stop variant final | $13.5337 | $13.5337 | exact to the cent |
| Stop variant trades / win | 391 / 66.0% | 391 / 65.98% | exact |
| Signals total | 664 | 664 | exact |
| First legs skipped by rule | 266 | 266 | exact |
| Skipped-holding | 27 | 27 | exact |
| Prior buckets | 0: −0.50% / 47.0%; 1–5: +8.68% / 76.3%; 6+: +1.67% / 61.1% | identical to 5dp | exact |
| Unconditional all-signal mean net | +4.81% | +4.81% | exact |

The replication criterion in the frozen design (within $0.05, trades = 371,
win within 0.5pp, DD within 0.2pp) is met with zero difference on every metric.
The engine is independently written but follows A1's conventions exactly (same
signal definition, same strictly-earlier 16h prior window, same per-bar ordering:
exits → entries on one equity snapshot → kill-switch check, same window-end
liquidation). An exact match on all of these simultaneously is strong evidence
both engines implement the same rule — and that the $13.66 is a property of the
rule and the data, not of one script.

## What the strategy did

- **Rule (frozen before testing):** 4h single-bar drop ≤ −10%, tradeable only if
  ≥1 prior such signal (any coin, strictly earlier timestamp) occurred in the
  last 16h; 1% of equity per trade; no concurrent cap; one position per coin;
  hold exactly 4 bars; exit at close; no stop, no target.
- **Signal accounting (full window):** 664 crash signals → 266 first legs skipped
  by the rule → 27 skipped because the coin was already held → 371 trades.
  All 371 exits were time exits; 0 forced-end exits (no position was still open
  at the window end).
- **Where the money came from:** equity $10 → $11.47 by 1 Jan 2025 → $13.09 by
  1 Jul 2025 → $13.56 by 1 Jan 2026 → $13.68 by 1 Jul 2026 → $13.66 at the end.
  The first 10 months made +30.9%; the last 17 months made +4.3%. The strategy
  essentially stopped making money after mid-2025.
- **Trade clustering:** signals arrive in bursts. Two clusters dominate: ~165
  trades in Dec 2024–Feb 2025 and 96 trades around the Oct 2025 market-wide
  crash (the 10 Oct 2025 bar alone crashed 86 coins ≥10% in one 4h bar).
  Between clusters there are months with almost no trades (e.g. only 1 trade
  in the bucket covering ~Apr–May 2025). The 371 trades are not 371 independent
  observations; effective n is far smaller.
- **Concentration:** no single coin dominates. Top contributors by total PnL:
  SYN +$0.181 (over its trades), RSR +$0.111, PNUT +$0.106, DCR +$0.103,
  PORTAL +$0.100. Worst: BANANAS31 −$0.043, TRUMP −$0.026, ENA −$0.025.
  The edge is broad across coins, not one lucky coin.
- **Peak concurrency: 86 simultaneous positions.** At the Oct 2025 crash peak,
  86 coins were held at once — 86% of equity deployed in crash positions
  simultaneously. A1's report said "30s–40s" for the no-cap variant's peak;
  my diagnostic counts positions after entries at each bar close and reaches 86
  for variant (c) (the Oct 2025 cluster is a later-legs cluster, so (c) takes
  nearly all of it). This is the least realistic part of the result: 86 fills
  at the close of −10% bars with zero slippage. Any real implementation would
  face fills, liquidity, and margin constraints that this backtest assumes away.

## The second half — the fade, quantified in trade terms

- Standalone $10 from 1 Jul 2025: **$10.43 (+4.30%)**, 168 trades, 67.26% win,
  mean net **+2.57%/trade**, max DD −0.90%. Skipped: 176 first legs, 18 holding.
- The cell-level fade A1 measured (4h ≥10%: mean +9.12% first calendar half →
  +1.49% second half; recent 6m +2.53%) shows up almost exactly in trade terms:
  mean net/trade falls from +8.93% (full window) to +2.57% (second half), and
  the win rate from 77.1% to 67.3%.
- The second half is still positive and still beats both second-half controls
  by a wide margin (BTC −42.88%, EW100 −26.78% — the second half was a bear
  market for buy-and-hold). But +4.30% over 17 months is not the +36.6% the
  full window suggests, and the full-window number is carried by the
  pre-Jul-2025 regime.
- The second half is NOT a clean holdout: the rule (later-legs filter, 16h
  window, 4-bar hold) was designed from buckets computed over this same window.
  Treat +4.30% as "the rule still worked, weakly, on the part of the data it
  was partly fitted to" — not as out-of-sample proof.

## Stop sensitivity

- Full window: stop costs $0.12 of final capital ($13.6564 → $13.5337) and
  11.1pp of win rate (77.1% → 66.0%), because 111 of 391 positions stop out
  and would mostly have recovered by bar +4. It caps the worst trade at
  −19.48% (from −35.62% in this variant; the −44.1% RIF trade belongs to the
  uncapped all-signals variant). Insurance, not alpha — same verdict as A1.
- Second half: the stop does the OPPOSITE — it ADDS $0.09 ($10.43 → $10.5227)
  and improves mean net/trade (+2.57% → +2.86%), while still cutting the win
  rate (67.3% → 57.1%) and capping the worst trade at −19.48%. In the faded
  regime, where bounces are smaller, cutting the left tail helps more than the
  lost recoveries hurt. This is a 168-trade subsample observation, not a
  recommendation to add the stop — the design froze the no-stop main result,
  and the stop must not change it. It is reported because the sign flip between
  halves is itself informative about regime dependence.

## Controls (daily-close convention, matching the headline controls)

- BTC: buy at the close of the first 1d bar starting on/after the entry date
  ($57,301.86 on 1 Sep 2024; $105,681.14 on 1 Jul 2025), sell at the close of
  the last 1d bar starting on/before 25 Nov 2026 ($60,458.01). 1d bars
  resampled from 1h, UTC-midnight aligned.
- EW100: $0.10 per coin at the same convention; coins not yet listed at entry
  buy at their first available 1d close, cash idle until then.
- Full window: BTC $10.5350 (+5.35%), EW100 $7.3234 (−26.77%) — both reproduce
  the blank-slate headline controls exactly. Second half: BTC $5.7122
  (−42.88%), EW100 $7.3216 (−26.78%).
- S1 beats both controls full-window (+36.56% vs +5.35% / −26.77%) and
  second-half (+4.30% vs −42.88% / −26.78%). Note the second-half control
  numbers are dominated by the 2026 bear market, so "beats buy-and-hold" in
  the second half is a low bar.

## Diagnostics reproduced (independent confirmation of A1's mechanism)

| Prior signals in last 16h | n | Mean net next-4 | P(up net) |
|---|---|---|---|
| 0 (first leg) | 266 | −0.50% | 47.0% |
| 1–5 | 380 | +8.68% | 76.3% |
| 6+ | 18 | +1.67% | 61.1% |

Identical to A1 to the last basis point. First legs are coin flips; the edge
lives entirely in the later legs. The 5-concurrent cap's crime stands confirmed:
it would have taken the −0.50% legs and blocked the +8.68% legs.

## Deviations from the frozen design (one, controls-only)

The design first stated the controls charge "no fees". That was wrong: the
blank-slate headline controls provably include the 0.15% round-trip fee —
$57,301.86 → $60,458.01 is $10.5508 gross, × 0.9985 = $10.5350 exactly the
headline BTC number, and EW $7.3344 × 0.9985 = $7.3234 exactly the headline.
The controls were corrected to charge the fee (design doc and code both
annotated); the strategy rules were not touched, and the strategy numbers are
identical before and after the correction. No other deviation.

## Caveats (binding, carried from A1)

1. **In-sample.** The rule was designed from the same Sep 2024 – Nov 2026 window
   it is tested on. The second-half split is selection-contaminated, not a clean
   holdout. A genuinely held-out test (fresh window, or the same rules on new
   coins) is needed before sizing above 1%.
2. **Clustering / non-independence.** 371 trades collapse into a handful of
   crash clusters; effective n is far below 371. Rates, win rates and drawdowns
   overstate precision.
3. **Zero slippage, 86 concurrent positions.** Up to 86% of equity deployed at
   once, all assumed to fill at the close of −10% bars with zero slippage. The
   least realistic assumption; real fills would eat an unknown share of the edge.
4. **The fade is a fact about the past window, not a forecast.** The edge could
   strengthen again in the next crash-dense period — or stay at +2–3%/trade.
   Sizing must use the recent mean (+2.57% second-half trade mean), not the
   full-sample +8.93%.

## Method (summary)

- Data: Binance 4h klines, 100 coins, `~/workspace/gate-scanner/research/data/`.
  Timestamps normalised (÷1000 when ≥10¹⁴), sorted, deduped on open_time.
  Window: bars with open_time in [2024-09-01, 2026-11-26). Coverage starts
  recorded per coin in the JSON (latest listings: HYPE 24 Sep 2026, AERO
  17 Jul 2026, NIGHT 11 Mar 2026).
- Per-bar ordering: update closes → stop/time exits → entries on a single
  equity snapshot → kill-switch check (equity < $8.00 liquidates everything
  and stops trading; never fired).
- Second-half standalone run: $10 from 1 Jul 2025, same rules, priors counted
  from the full global signal history (pre-Jul 2025 signals count — they are
  market history known at the time).
- Fees 0.15% round trip (0.075%/leg), 1x long only, 1% of equity per trade.

## Answers to the assigned questions

- Final capital, full window: **$13.6564 (+36.56%)**.
- Final capital, second half (standalone $10): **$10.4300 (+4.30%)**;
  as continuation of the main run: $13.0934 → $13.6564, also +4.30%.
- Max drawdown: **−0.90%** full window; **−0.90%** second half.
- Trades: **371** full window; **168** second half.
- Win rate: **77.09%** full window; **67.26%** second half.
- Mean net/trade: **+8.93%** full window; **+2.57%** second half.
- Replication vs A1's $13.6564: **exact match, to the cent, on every metric**
  (final, DD, trades, win rate, mean/trade, stop variant, signal counts,
  prior buckets).
- Stop sensitivity: **$13.5337** full window; $10.5227 second half.
- Controls: BTC $10.5350 / EW100 $7.3234 full window; BTC $5.7122 / EW100
  $7.3216 second half.
