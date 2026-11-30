# BTC + ETH + BNB 30-test batch — consolidated results

**Date:** 2026-11-26 (WIB)
**Data:** Binance spot. Per coin: 15m candles 76,896, 1h candles 19,224, 16 Sep 2024 – 25 Nov 2026. Source: `data.binance.vision` public klines zips (monthly 2024-09–2026-10 + daily Nov 1–25 2026). All six datasets durable under `~/workspace/gate-scanner/research/data/` (51 zips each: `btc_klines15/`, `btc_klines1h/`, `eth_klines15/`, `eth_klines1h/`, `bnb_klines15/`, `bnb_klines1h/`). BTC 1h was re-downloaded during the combo phase (`/tmp` was wiped twice). Timestamp normalisation: open_time ≥ 1e14 treated as microseconds (÷1e6), else milliseconds (÷1e3). All hour-of-day work in WIB (UTC+7). Cross-asset alignment: inner join on identical UTC timestamps — zero rows dropped on every join.
**Method rules (same as the BTC batch):** claimed rate needs n≥100; base rate reported for comparison; split-sample first 70% vs last 30% of the window; small-n cells reported as inconclusive, never claimed; definitions stated before results; structure tests use the **distance-matched conditional base** (each coin's own medians).
**Worker files:** `btc-15m-ten-tests-2026-11-26.md` (BTC 10), `worker-eth.md` + `eth_*.py` (ETH 10), `worker-bnb.md` + `bnb_*.py` (BNB 10), `worker-combo.md` + `combo_lib.py` / `combo_1h.py` / `combo_15m.py` (10 combo tests).
**BTC reference numbers are from the BTC batch; ETH/BNB/combo numbers from the worker files.**

**One-line verdict:** 27 of 30 tests say "no edge / no change". The three assets agree on 7 of the 10 reruns outright. The ranked improvements from the BTC batch survive intact — adaptive vol-scaled stops (#1) is strengthened twice over (strongest on BNB; vol spills market-wide). Two genuinely new leads emerged, both follow-up candidates only: the triple sweep (57.0% pooled reversal) and the pooled −3%-day downside question (ETH confirms, BNB refutes).

---

## Phase 2 — Same 10 tests on ETH and BNB (20 runs)

### Test 1 — 4h order-block hold rate
Definitions: OBs per the scanner's v9 definition; first 15m close inside the zone; hold = ≥0.5% away in the OB's direction within 3h without a 15m close through the far edge. Base = distance-matched conditional base (each coin's own medians).

| Coin | Hold | n | Matched base | Split 70/30 |
|---|---|---|---|---|
| BTC | 69.4% | 360 | 71.2% / 73.3% | 72.9% / 61.9% |
| ETH | 78.6% | 393 | 80.3% / 81.6% | 79.8% / 75.2% |
| BNB | 75.6% | 365 | 71.4% / 73.8% | 78.8% / 68.2% |

**Verdict: AGREES in substance.** Raw rates differ (69–79%) because zone widths differ (median 0.95% BTC / 1.42% ETH / 0.98% BNB) — geometry, not stronger levels. BTC and ETH hold below base; BNB is above base in-sample but below base in the last 30%. No stable edge on any coin.
**Scanner: no change.** OB stop stays width-only; no lateness-gate strengthening.

### Test 2 — Unmitigated 15m FVG as support/resistance
Definitions: unmitigated 15m gaps; first 15m close inside the gap; bounce = ≥0.5% away within 3h without a close through the far edge.

| Coin | Bounce | n | Matched base | Split 70/30 | Inverted before retest |
|---|---|---|---|---|---|
| BTC | 28.4% | 7,301 | 23.9% / 25.0% | 29.5% / 25.8% | 54.3% |
| ETH | 39.3% | 6,960 | 34.7% / 34.1% | 41.9% / 33.2% | 54.1% |
| BNB | 32.5% | 7,974 | 29.3% / 29.4% | 34.5% / 27.8% | 51.5% |

**Verdict: AGREES.** Same ~3–5pp over base on all three coins; still breaks 61–72% of the time; last-30% below base on BNB. More than half of all FVGs never survive to a retest.
**Scanner: no change.** No FVG S/R or FVG-retest entries.

### Test 3 — Momentum continuation (1h)
Definitions: trigger = 1h candle body move; hit = next-1h / next-3h return in the same direction. Also 3 consecutive same-direction 1h candles.

| Coin | After ≥1%: next-1h up | After ≥1%: next-1h down | After 3×: up / down |
|---|---|---|---|
| BTC | 48.8% (n=426) | 43.6% (n=452) | 45.1% / 44.9% |
| ETH | 46.1% (n=961) | 43.7% (n=1,002) | 46.1% / 44.7% |
| BNB | 49.0% (n=557) | 41.1% (n=640) | 47.8% / 44.7% |

Base: next-1h up ~50–51%. **Verdict: AGREES.** Mild fade on all three assets at both horizons.
**Scanner: no change, same warning.** No momentum-chase input.

### Test 4 — Optimal stop distance
Definitions: momentum entry = 1h close above prior 20-period high / below prior 20-period low; adverse excursion over next 24 1h candles. Scanner SL = max(1.5×ATR(14h), p90 adverse 1h wick over 72h + 0.5×ATR), floor 0.5%.

| Coin | Scanner SL median | SL survival | 80% survival needs | Survival at 1% / 1.5% / 2% / 2.5% |
|---|---|---|---|---|
| BTC | 0.97% | 38.8% (39th pctile) | 2.78% | 39.4% / 55.3% / 66.8% / 76.0% |
| ETH | 1.53% | 40.2% (40th pctile) | 4.25% | 28.0% / 40.1% / 50.7% / 59.3% |
| BNB | 1.06% | 38.3% (38th pctile) | 3.08% | 36.7% / 52.5% / 63.9% / 73.1% |

Breakout entries survive worse than random at every distance on all three coins. **Verdict: AGREES — same percentile problem everywhere.** The ATR formula already scales ETH's stop up with vol and still lands at the same ~40th percentile; widening costs most on ETH (4.25% stop → ~3.5× leverage at the 15/SL% rule).
**Scanner: widen toward ~2.5–2.8% (BTC) / ~3.1% (BNB) / ~4.25% (ETH), or gate the tight stop on filter strength — re-test on tier-passing setups first.** Stays ranked improvement #2.

### Test 5 — Entry-hour edge
Definitions: same breakout signal as test 4; outcome over next 24 1h candles: +1.5% in signal direction before −1% against.

| Coin | Overall hit | n | 21:00 WIB | n | 22:00 WIB | n |
|---|---|---|---|---|---|---|
| BTC | 34.2% | 1,800 | 33.1% | 136 | 33.5% | 167 |
| ETH | 39.6% | 1,570 | 39.1% | 115 | 44.8% (n.s.) | 134 |
| BNB | 34.7% | 1,901 | 31.0% | 116 | 34.5% | 119 |

**Verdict: AGREES.** No hour has an edge on any coin; ETH's higher overall rate is its higher vol resolving the race toward the target, not an hour effect.
**Scanner: no change.** 21:00 stays for volume/move reasons only.

### Test 6 — Regime split (vs 200-period 1h MA)
Definitions: shooting star, bearish engulfing, FULL IFVG + sweep + HTF; outcome = predicted direction over next 3h.

| Coin | Shooting star above / below | Engulfing above / below | IFVG full above / below | IFVG total |
|---|---|---|---|---|
| BTC | 53.1% / 48.8% | 48.8% / 46.8% | 48.9% / 53.4% | 50.7% (n=432) |
| ETH | 51.3% / 52.1% | 47.9% / 45.6% | 56.1% / 58.0% | 57.5% (n=181) |
| BNB | 51.3% / 45.3% | 47.6% / 46.3% | 47.3% / 59.0% | 52.6% (n=422) |

**Verdict: MOSTLY AGREES — differs on IFVG only.** Shooting star and engulfing are coin flips in both regimes on all three coins. IFVG: ETH total 57.5% (95% CI [50.2%, 64.8%], consistent across all four split cells) and BNB's below-SMA200 cell 59.0% (n=178, both halves agree, 95% CI [51.8%, 66.2%]) vs BTC 50.7%. Still <60% everywhere; per-regime cells n<100 on ETH.
**Scanner: no change now; follow-up candidate.** Pool IFVG across BTC+ETH+BNB (and run an R-multiple race) before any rule. No regime filter.

### Test 7 — Volatility clustering
Definitions: |1h move| = |close−open|/open. Top-decile hour → next hour above median; high-vol 24h (top quartile of rolling 24h summed |1h move|) → next 24h also top-quartile.

| Coin | Lag-1 / 2 / 3 autocorr | Top-decile → above-median | 24h high → high | Non-overlap blocks |
|---|---|---|---|---|
| BTC | 0.260 / 0.191 / 0.179 | 70.4% (n=1,923) | 55.5% (n=4,777) | 57.0% |
| ETH | 0.217 / 0.159 / 0.142 | 68.5% (n=1,923) | 50.3% (n=4,801) | 52.2% |
| BNB | 0.278 / 0.227 / 0.196 | 71.5% (n=1,923) | 60.2% (n=4,798) | 61.5% |

Base: 50% / 25%. Split note: ETH's 24h leg decayed in the last 30% (30.7% vs 52.7% first 70%); the 1h leg stayed stable on all three.
**Verdict: AGREES — confirmed on all three, strongest on BNB.** The batch's one clear positive, now triply replicated.
**Scanner: adaptive vol-scaled stops/sizing, ranked #1 — STRENGTHENED.** Prefer a shorter lookback (the 1h leg is the stable one); magnitude only, never direction.

### Test 8 — Daily trend persistence
Definitions: WIB calendar days from 1h data (802 days). Daily return = (day close − day open)/day open. Base: ~51% up days.

| Coin | Lag-1 daily autocorr | After +3% day: next up | After −3% day: next up | After −3%: mean next-day |
|---|---|---|---|---|
| BTC | +0.023 / −0.024 | 47.8% (n=69) | 43.5% (n=62, inconclusive) | −0.58% |
| ETH | +0.085 | 47.9% (n=117) | 44.4% (n=124, claimable) | −0.892% |
| BNB | +0.011 | 46.5% (n=71) | 48.1% (n=79) | −0.30% |

**Verdict: DIFFERS — sharp disagreement flagged.** Daily autocorr ≈ 0 on all three; no upside persistence anywhere. The downside-only post-−3%-day hint: ETH confirms it at claimable n (both halves agree), BTC hints the same way at n<100, BNB refutes it (48.1%, split halves disagree: 50.9%/40.9%).
**Scanner: no live rule.** The pooled BTC+ETH+BNB −3%-day test is the open follow-up. Do not add a naive prior-day-return feature.

### Test 9 — R-multiple hit rates
Definitions: same momentum entry as test 4; R = scanner ATR-based stop; race within next 24 1h candles (+kR favourable vs −1R adverse; neither charged as a full −1R loss).

| Coin | +1.0R hit / EV | +1.5R (TP1) hit / EV | +2.0R hit / EV | +2.5R (TP2) hit / EV | +3.0R hit / EV |
|---|---|---|---|---|---|
| BTC | 47.1% / −0.059R | 36.3% / −0.092R | 26.7% / −0.199R | 20.7% / −0.276R | 16.2% / −0.351R |
| ETH | 49.2% / −0.015R | 37.0% / −0.076R | 27.9% / −0.163R | 21.7% / −0.240R | 17.3% / −0.308R |
| BNB | 48.7% / −0.026R | 36.5% / −0.087R | 28.0% / −0.159R | 22.0% / −0.231R | 17.3% / −0.306R |

Breakevens: +1.5R needs 40%, +2.5R needs 28.6%. Random-entry base: +1.5R 34–35%, +2.5R ~18–19%. **Verdict: AGREES almost exactly.** Expectancy falls monotonically with target on all three coins; +1.0R is least-negative everywhere.
**Scanner: no ladder change; test TP1 at 1.0R on filtered setups.** Never extend TPs higher. Stays ranked improvement #3.

### Test 10 — Sweep depth vs reversal
Definitions: 15m sweep (wick beyond prior-20-candle swing, close back inside); depth = wick excess as % of price; outcome = reversal direction over next 3h.

| Coin | <0.1% | 0.1–0.3% | >0.3% | Pooled |
|---|---|---|---|---|
| BTC | 53.1% (n=5,111) | 51.2% (n=2,050) | 47.2% (n=417) | 52.3% (n=7,578) |
| ETH | 54.9% (n=3,538) | 51.8% (n=2,631) | 50.2% (n=1,012) | 53.1% (n=7,181) |
| BNB | 51.3% (n=5,303) | 52.2% (n=1,997) | 50.5% (n=473) | 51.5% (n=7,773) |

**Verdict: DIFFERS — sharp disagreement flagged.** BTC and ETH decline monotonically with depth (deep sweeps reverse less — on BTC below a coin flip); BNB is flat ~51–52% across buckets, no gradient at all. Either way there is no "deep sweep = stronger reversal" effect.
**Scanner: no change.** Ignore sweep depth entirely.

---

## Phase 3 — 10 new combination tests (BTC + ETH + BNB)

### Combo 1 — Pooled headline rates (OB, FVG, IFVG)
Definitions: same as single-coin tests 1/2; pooled = events from all three coins; base = decision-weighted mean of per-coin distance-matched bases.
- OB pooled hold **74.7% (n=1,118)** vs pooled base 75.6%; split 77.3%/68.2%. Per-coin re-runs reproduce published numbers exactly (69.4/78.6/75.6%).
- FVG pooled bounce **33.3% (n=22,235)** vs pooled base 29.3%; split 35.2%/28.8%. 51,907 FVGs formed; 53.3% inverted before any retest.
- **Verdict: pooling moves nothing.** OBs hold at/below base; FVGs bounce ~4pp over base and break 66.7%. **Scanner: no change.**

### Combo 2 — Lead-lag (1h returns)
Definitions: lag-1 cross-correlation r(X_t, Y_{t+1}) for all 6 ordered pairs; conditional: after |X 1h body| ≥ 2%, Y next-1h return in the same direction.
- Lag-1 cross-corr ≈ 0 all 6 pairs (−0.025 to +0.004); lag-2 likewise. Contemporaneous corr: BTC–ETH +0.824, BTC–BNB +0.715, ETH–BNB +0.742.
- After |X| ≥ 2%: 40.1–46.7% vs ~50% base in all 6 cells — every pair below base (mild fade). At |X| ≥ 3%: 32.1–41.4%, mostly n<100.
- **Verdict: no lead-lag to trade.** Coins move together *within* the hour, not across hours. **Scanner: no change; warning — do not add "BTC moved, chase the alts" input.**

### Combo 3 — Breakout follow-through
Definitions: momentum entry as BTC test 4 on the source coin; follower's close-to-close return in the same direction over next 1h / 3h.
- All 12 cells 43.8–47.6% (n=1,573–1,906 each) vs 50% base; split halves agree in all 12 cells.
- **Verdict: no follow-through.** The follow-through that exists happens in the same hour and is over by the next candle. **Scanner: no change.** No cross-asset breakout confirmation.

### Combo 4 — Relative-strength momentum (24h)
Definitions: non-overlapping WIB days (800 days); hit = prior-24h outperformer keeps outperforming over the next 24h.
- ETH vs BTC: persist **48.8% (n=799)**, mean next-24h relative return −0.010%, corr +0.079. BNB vs BTC: **46.8% (n=799)**, mean +0.009%, corr −0.059. Thresholded |prior rel| ≥ 1%: 46.5% / 44.1% — worse, not better.
- **Verdict: no relative-strength momentum.** Yesterday's outperformer is a coin flip tomorrow. **Scanner: no change.** No outperformer-chasing input.

### Combo 5 — Simultaneous signals (same pattern, all 3 coins, same 1h window)
Definitions: shooting star / bearish engulfing / FULL IFVG+sweep+HTF firing on all 3 coins within the same UTC clock hour, same predicted direction; outcome per coin over next 3h; pooled hit = across the 3 coins.
- Shooting star: 185 windows, pooled hit **49.5% (n=555)**; split 46.4%/53.8%.
- Bearish engulfing: 1,730 windows, pooled hit **48.3% (n=5,190)**; split 47.9%/49.1%.
- FULL IFVG: 5 windows only — **inconclusive (n<100)**, never claimed.
- **Verdict: agreement across coins adds nothing.** Simultaneous patterns are still coin flips. **Scanner: no change.** No "pattern fired on all three" confirmation input.

### Combo 6 — Cross-asset vol spillover
Definitions: source top-decile |1h body| hour; target next-hour |1h body| above the target coin's own median. Base 50%.
- BTC→ETH 68.1%, BTC→BNB 66.9%, ETH→BTC 67.3%, ETH→BNB 66.1%, BNB→BTC 66.7%, BNB→ETH 65.4% (all n=1,923). Own-coin reference: 68.5–71.5%.
- **Verdict: vol spills across coins at near-full strength** (only ~2–5pp below own-coin clustering). **Scanner: supports ranked improvement #1, cross-asset version** — measure the vol regime market-wide (max/mean of the three coins' recent realised vol), not per coin alone. Magnitude only, never direction.

### Combo 7 — Rolling correlation regime
Definitions: 24h rolling correlation of 1h returns; high corr >0.8, low corr <0.5; outcomes over the next 24h: same-direction rate and mean |return|.
- BTC–ETH: high-corr same-direction **84.3% (n=13,602)** vs low 74.7% (n=542) vs base 83.1%; magnitude 2.05% vs 1.94% vs base 2.04%. Low-corr hours are only 2.8% of the sample.
- BTC–BNB: high **81.6% (n=8,226)** vs low 68.1% (n=2,168) vs base 78.4%; magnitude 1.76% vs 1.64% vs base 1.72%.
- **Verdict: lift over base is only +1–3pp and magnitude is flat** — the coins already move together 78–83% of the time over 24h. **Scanner: no change.** No correlation-regime filter.

### Combo 8 — Alt lag on big BTC moves
Definitions: BTC 1h body move ≥ 3% (as specified); lag = 15m candles until the alt's largest same-direction 15m body move within the next 2h. Uniform base: median lag 4.5, within-1/2/4 = 12.5%/25%/50%.
- ≥3%: n=29 — **inconclusive**. ≥2% sensitivity (n=137): median lag 4 candles for both alts; within-1 16.8% ETH / 14.6% BNB vs 12.5% base.
- **Verdict: no exploitable lag.** Median lag is a full hour; the co-move happens inside the same hour as the BTC move. **Scanner: no change.** No "BTC moved, buy the alts in the next 15m" rule.

### Combo 9 — Pooled volatility clustering
Definitions: pool the three coins' top-decile |1h body| hours (each coin's own p90/median); same two statistics as BTC test 7.
- Hourly: pooled **70.2% (n=5,769)** vs 50% base; split 71.5%/64.6%. Single-coin: BTC 70.4%, ETH 68.5%, BNB 71.5%.
- 24h: pooled **55.3% (n=14,376)** vs 25% base. Single-coin: BTC 55.5%, ETH 50.3%, BNB 60.2%.
- **Verdict: pooling ties exactly** (within 0.2pp of BTC alone on both legs) — adds precision, not edge. **Scanner: #1 strengthened by replication on three assets.** Caveat stands: 24h leg decayed late on ETH; prefer a shorter lookback.

### Combo 10 — Triple sweep
Definitions: sweep as in single-coin test 10; event = all 3 coins sweep the SAME side (all highs or all lows) with at least one sweep each inside the same 3h window (12× 15m candles). Outcome per coin = reversal over next 3h from that coin's own last sweep candle in the window.
- **Pooled reversal 57.0% (n=6,114, SE 0.6pp); split 56.9% / 57.4%.** Sweep-of-highs 55.1% (n=2,916); sweep-of-lows 58.8% (n=3,198). Both sides beat their single-coin counterparts.
- Base: pooled single-coin sweep rate ≈ 52.3% (n=22,532). **Triple sweep beats it by +4.7pp (~7–8 SEs), and beats the plain ~50% directional base by 7pp.**
- Caveats: direction only, no R-multiple race; below 60%; the three coins' outcomes inside one window are correlated (effective independent n < 6,114); the condition selects correlated extreme-move periods, so part of the lift may be generic mean reversion after a shared spike rather than sweep-specific structure; one test out of ten (multiple-comparison risk).
- **Verdict: the batch's one new lead — follow-up candidate only, not a rule.** Next steps before any scanner use: (i) R-multiple race from the triple-sweep entry; (ii) robustness pass (sweeps within the same 1h vs spread over 3h; simultaneous vs spread sweep candles); (iii) shared-spike control (is it the sweep, or just "all three spiked together"?).

---

## Where ETH/BNB agree with BTC vs where they differ

**Agree on 7 of 10 reruns (tests 1, 2, 3, 4, 5, 7, 9):** OBs hold at/below the matched base; FVGs bounce ~3–5pp over base and break ~61–72%; momentum fades; the scanner stop sits at the 38–40th percentile of adverse excursions on all three coins; no entry-hour edge anywhere; vol clustering confirms on all three (strongest on BNB); R-multiple expectancy falls monotonically on all three.

**Differ on 3 (flagged):**
- **Test 6 (IFVG):** ETH total 57.5% (n=181) and BNB below-SMA200 59.0% (n=178) vs BTC 50.7% (n=432). The only pattern-level cross-asset difference; still <60%, follow-up only.
- **Test 8 (−3%-day downside): sharp disagreement.** ETH confirms (44.4% next-day up, n=124, both halves agree); BNB refutes (48.1%, n=79, split halves disagree); BTC hints the same way at n=62. Pooled test is the only way to settle it.
- **Test 10 (sweep depth): sharp disagreement.** BTC/ETH decline with depth (deep: 47.2% / 50.2%); BNB flat (51–52% across buckets). No "deep sweep" effect on any coin.

**Combo tests that beat single-coin counterparts:** only test 10 (triple sweep, +4.7pp). Test 6 matches (extends #1 across assets); test 9 ties exactly. The directional cross-asset tests (2, 3, 4) all point the other way (fade, 44–49% vs 50% base).

---

## Ranked scanner improvements (proposals only — nothing implemented)

1. **Adaptive vol-scaled stops / sizing — UNCHANGED, stays #1, strengthened twice over.** BNB clustering beats BTC on every metric (lag-1 0.278; 71.5%; 24h 60.2%); pooled replication ties BTC exactly (70.2%/55.3%); vol spills across coins at near-full strength (65–68% vs 50% base, combo test 6). Proposal: scale the SL distance (and/or shrink size) by recent realised vol measured **market-wide** (max/mean of BTC+ETH+BNB recent vol), not per coin alone — a quiet coin in a loud market is still a loud hour. Prefer a shorter lookback (the 1h leg is stable; the 24h leg decayed late on ETH). Magnitude only, never direction.
2. **Widen the stop, or gate the tight stop on filter strength — UNCHANGED, stays #2.** Scanner SL survives 38.8% / 40.2% / 38.3% on BTC/ETH/BNB (38–40th percentile everywhere). 80% survival needs 2.78% / 4.25% / 3.08%. Decide only after re-testing SL survival on tier-passing setups.
3. **Bank earlier — test TP1 at 1.0R on filtered setups — UNCHANGED, stays #3.** +1.0R is least-negative on all three coins (EV −0.059/−0.015/−0.026R); +1.5R −0.076 to −0.092R; +2.5R −0.231 to −0.276R. Never extend TPs higher.
4. **Downside-only post-−3%-day feature — UNCHANGED (still "pooled test justified", not a rule).** Mixed single-coin evidence (ETH for at claimable n, BNB against, BTC hinting) — the combo batch did not re-run it pooled. The pooled −3%-day test is the open follow-up.
5. **OB stop: keep it as width, drop the "block holds" story — UNCHANGED.** Pooled OBs hold 74.7% vs a 75.6% matched base — below base with triple the n.

**New follow-up candidates (not ranked improvements):**
- **Triple sweep (combo test 10):** 57.0% pooled reversal, split-stable, both sides. Needs an R-multiple race + shared-spike control before it means anything for the scanner.
- **Pooled IFVG (test 6):** ETH 57.5% + BNB below-regime 59.0% vs BTC 50.7%. Needs a pooled sample + R-multiple race.
- **Pooled −3%-day test (test 8):** settles whether the downside hint is real or an ETH/BTC artefact.

**Explicitly NOT recommended (tested, no edge):** cross-asset momentum-chase inputs of any kind (combo tests 2, 3, 4 — every directional cross-asset cell at or below base); "pattern fired on all three" confirmation (combo 5 — 49.5%/48.3%); correlation-regime filter (combo 7 — +1–3pp over an already-78–83% base); "BTC moved, buy the alts in the next 15m" (combo 8 — median lag is a full hour); OB/FVG-retest entries (combo 1 + single-coin 1/2); hour filter / hour-based confidence boost (test 5); regime filter on reversal patterns (test 6); sweep-depth filter (test 10); momentum-chase input (test 3); naive prior-day-return ML feature (test 8 — daily autocorr ≈ 0 on all three coins).

## Method note

Raw structure rates are dominated by geometry (target distance vs far-edge distance), not by structure — on all three coins the OB hold and FVG bounce rates collapse to ~base against the distance-matched conditional base, and the base must use each asset's own medians (ETH zones/gaps are wider than BTC's). Pooled rates reproduce single-coin rates almost exactly (combo 1, 9), so pooling adds precision, not edge — except where the pooled condition itself selects a different regime (triple sweep, combo 10).
