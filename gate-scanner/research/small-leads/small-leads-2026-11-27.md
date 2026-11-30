# Track B — Surviving small leads: out-of-sample verdicts

**Date:** 2026-11-27. **Verdict: 0-for-4 as tradable leads.** Every lead was
tested with a fixed stop/TP (or race) structure, fees, and an out-of-sample
slice it was not discovered on. Two direction tilts partly survive
(triple-sweep direction, mom24 direction on majors) — and both lose money
once the trade structure and the 0.15% round-trip fee are applied. Same
pattern as every other batch in this series: small direction tilts exist,
the trade does not pay for them.

**Harness rules applied:** chronological splits only, n ≥ 100 required before
any rate is claimed (lead 1's OOS slice fails this and is reported as-is),
base rates shown beside every number, Wilson 95% CIs, fees 0.15% round-trip
before any EV, no shuffled CV anywhere. DSR note: every lead's mean EV is
negative, so net Sharpe < 0 and net Deflated Sharpe ≈ 0 at any trial count
(N=50 or 200) — no lead gets a positive DSR to report. The breakeven race
win rate for the +1.5%/−1% race is **46%** ((1 + 0.15) / (1.5 + 1)); every
race result below is judged against that, not against 50%.

**Data:** BTC/ETH/BNB/PEPE/SOL/LINK 1h + 15m Binance spot klines,
2024-09-01 – 2026-11-25, `~/workspace/gate-scanner/research/data/`.
No new downloads, no scanner changes, no trading — measurement only.
Code + logs: `~/workspace/gate-scanner/research/small-leads/`
(`common.py`, `lead1_fade.py`, `lead2_sweep.py`, `lead3_downside.py`,
`lead3_robust.py`, `lead4_mom24.py`, JSON summaries + logs alongside).

---

## Lead 1 — 1h channel-breakout fade: FAIL

**Fixed definitions (before running).** Events: the 69 1h channel breakouts
from `channel-test/channel_events.json` (same detector: 2-bar fractals,
3+3 swings, least-squares lines frozen at formation). Trade: enter at the
close of the breakout bar, OPPOSITE the breakout direction. Stop =
breakout bar's extreme + 0.5 × ATR(14) beyond it (upside breakout → fade
SHORT, stop = bar high + 0.5·ATR; downside → fade LONG, stop = bar low −
0.5·ATR). R = |entry − stop| / entry (pooled mean 0.93%, median 0.82%).
TP1 = 1.0R, TP2 = 1.5R. Max hold 24 bars; exit at the close of bar+24 if
neither level is hit; same-bar stop/TP tie → nearer level to the bar's open
first. Fee 0.15% round-trip per trade. Hit rate = TP reached before stop
(timeouts count as non-wins). OOS slice: breakout bar ≥ 2026-04-02 00:00 UTC
(last ~30% of the window; the fade direction was discovered on the full
window, so this is the closest available holdout).

| Slice | n | 24h-close fade dir. | TP1.0 hit | TP1.0 EV net | TP1.5 hit | TP1.5 EV net |
|---|---|---|---|---|---|---|
| **OOS (≥2026-04-02)** | **16** | 37.5% [18.5, 61.4] | 81.2% [57.0, 93.4] | **+0.82 pp/trade** | 62.5% [38.6, 81.5] | **+1.10 pp/trade** |
| Discovery (first 70%) | 53 | 34.0% [22.7, 47.4] | 52.8% [39.7, 65.6] | −0.13 pp/trade | 37.7% [25.9, 51.2] | −0.14 pp/trade |
| Full window | 69 | 34.8% [24.6, 46.6] | 59.4% [47.6, 70.2] | +0.09 pp/trade | 43.5% [32.4, 55.2] | +0.15 pp/trade |

Fade-direction 24h-close base in the OOS slice: 49.0% (per-coin slice
P(close up/down) pooled over the 16 events' directions).

**Reading.** The OOS slice looks good on the race and terrible on direction
at the same time: only 6/16 closes went the fade way (37.5%, *below* the
49.0% base), yet 13/16 hit a 1.0R TP. That is the tell — R averages 0.93%,
so the TP is a sub-1% intraday wiggle that mean-reverts off the breakout
extreme even while the 24h close drifts the other way. The "edge" is a
small-target intraday bounce, not the 24h reversal the lead claims. And it
does not pay where n is largest: the 53-trade discovery slice is negative
EV at both TPs, and the full-window EV is +0.09 pp/trade — ~zero. The OOS
slice is n=16, below the n≥100 rule, and its CIs are wide; it cannot carry
a verdict against 53 negative-EV trades. **FAIL: no tradable fade.**
Frequency is also prohibitive: 69 events in 27 months across 6 coins.

---

## Lead 2 — Triple sweep R-race + shared-spike control: FAIL

**Fixed definitions (before running).** Sweep (combo-30 definition, copied
exactly): 15m wick beyond the prior-20-bar swing high/low, close back
inside. Triple event (combo H30): all 3 coins sweep the SAME side inside
the same aligned 3h window (12 × 15m bars); entry per coin = its own last
sweep bar in the window; trade = fade (highs-sweep → SHORT, lows-sweep →
LONG). Race (combo-30 race, trade direction): +1.5% before −1% (long) /
−1.5% before +1% (short) over the next 96 × 15m bars; same-bar tie →
nearer level to the bar's open first; timeout counts as a loss. EV in R:
win +1.5R, loss −1R, timeout 0R, minus 0.15R fee (R = 1%). Shared-spike
control: arm (a) SAME-HOUR — the three coins' last-sweep bars span ≤ 3 bars;
arm (b) SPREAD — span ≥ 4 bars. OOS: (i) BTC/ETH/BNB holdout = entry bar ≥
combo-30 split (2026-03-30 16:45 UTC); (ii) fresh coins PEPE/SOL/LINK
triple, full window (never used for the discovery).

| Set / slice | n | Race win | 95% CI | Direction | EV net |
|---|---|---|---|---|---|
| **Majors HOLDOUT** | **1,941** | **35.9%** | [33.8, 38.1] | 55.0% | **−0.10 R/trade** |
| Majors holdout, same-hour | 1,284 | 40.7% | [38.0, 43.4] | 55.5% | +0.01 R/trade |
| Majors holdout, spread | 657 | 26.6% | [23.4, 30.1] | 54.0% | −0.32 R/trade |
| Majors single-sweep, holdout | 6,623 | 32.9% | [31.8, 34.0] | 52.5% | −0.17 R/trade |
| Majors triple, full window | 6,084 | 37.6% | [36.4, 38.9] | 53.6% | −0.11 R/trade |
| **Alts (fresh coins), full** | **4,773** | **43.7%** | [42.3, 45.1] | 50.8% | **−0.05 R/trade** |
| Alts, same-hour | 2,889 | 47.4% | [45.6, 49.2] | 52.0% | +0.04 R/trade |
| Alts, spread | 1,884 | 38.1% | [35.9, 40.3] | 49.0% | −0.19 R/trade |
| Alts single-sweep, full | 19,348 | 38.6% | [38.0, 39.3] | 50.5% | −0.17 R/trade |

Race bases (all VALID bars): majors long 34.2% / short 35.3%; alts long
38.0% / short 40.4%. Fade-direction 24h-close base ≈ 48.7% (majors),
≈ 51% (alts). Breakeven race win = 46%.

**Reading.** Two things are true at once. The *direction* edge survives
the holdout on majors (55.0% vs ~48.7% base) — but the *race* does not pay:
35.9% vs a 46% breakeven, EV −0.10R/trade. Direction at 55% is not enough
when the target sits 1.5× as far as the stop. And on fresh coins the
direction edge vanishes entirely (50.8%) while the race stays below
breakeven (43.7%, EV −0.05R). The shared-spike control answers the
question the batch posed: the edge, such as it is, lives in the same-hour
arm on BOTH coin sets (majors holdout 40.7% vs spread 26.6%; alts 47.4% vs
38.1%) — the spread arm is at or *below* base. It is a shared-spike
mean-reversion effect, not sweep-specific structure. Even the best arm
anywhere (alts same-hour, full window, 47.4%) is +0.04R/trade on the full
window and −0.055R in its own holdout. **FAIL: no tradable triple-sweep
trade; the control attributes what edge exists to the shared spike.**

---

## Lead 3 — BTC/BNB downside ranking as a filter: FAIL

**Fixed definitions (before running).** Model: per-coin LogisticRegression
(C=1.0, StandardScaler), same 9-features-per-timeframe definitions as the
ml-multitimeframe batch, reusing its feature files (NaN-ret24 rows dropped,
removing the 24 fabricated label rows). Sets = the batch's best chronological
big_down cells: BTC m15+h4 (18 features), BNB h4 (9 features). Universe:
every 1h bar in the test window is a potential short entry; unfiltered hit
rate = P(big_down = close[t+24h]/close[t]−1 ≤ −3%). Filtered = top decile
of predicted big_down probability, cutoff = 90th percentile of predicted
probabilities on TRAIN (no lookahead). PRIMARY OOS: train ≤ 2025-09-01,
test 2025-09-01 → 2026-04-02 (only ever train data in the batch; the
top-decile hit-rate statistic was never computed anywhere). SECONDARY:
the batch's own holdout 2026-04-02 → 2026-11-24, labelled discovery-window.

| Slice | Coin | AUC | Base hit | Top-decile hit | Lift | Naive p | Recall |
|---|---|---|---|---|---|---|---|
| **Fresh 2025-09→2026-04** | **BTC** | **0.539** | 9.7% (n=5,112) | 12.8% (n=602) | +3.1 pp | 0.016 | 15.6% |
| **Fresh** | **BNB** | **0.511** | 12.4% (n=5,112) | 17.2% (n=412) | +4.9 pp | 0.004 | 11.2% |
| **Fresh pooled** | — | — | 11.0% | 14.6% (n=1,014) | +3.6 pp | 0.001 | 13.1% |
| Batch holdout (discovery) | BTC | 0.658 | 5.7% (n=5,688) | 13.7% (n=665) | +8.0 pp | <0.001 | 27.9% |
| Batch holdout (discovery) | BNB | 0.691 | 6.5% (n=5,688) | 16.5% (n=564) | +10.0 pp | <0.001 | 25.3% |
| Batch holdout pooled | — | — | 6.1% | 15.0% | +8.9 pp | <0.001 | 26.5% |

Strategy EV (short every top-decile bar, 24h hold, exit at close, 0.15%
fee): fresh BTC +0.31 pp/trade, BNB +0.03 pp/trade — ~zero. Batch holdout:
BTC +0.01 pp, BNB +0.37 pp — also ~zero despite the big hit-rate lift.

**Robustness (the part that decides it).** The naive p-values above treat
hourly rows as independent; rows share 23/24h of label window, so they are
inflated. Honest checks on the fresh window:
- Day-cluster bootstrap of the pooled lift (resample whole days, 2,000
  draws): 95% CI **[−1.00, +8.45] pp**, P(lift ≤ 0) = 6.8% — includes zero.
- Daily grid (00:00 UTC bars only, no overlap): BTC lift **−3.45 pp**
  (p=0.59, wrong way), BNB +17.3 pp on n=14 top-decile days (p=0.056) —
  the two coins disagree in sign.
- Per-day lift: mean +0.94 pp, median 0.00 pp, only 21% of days positive.

**Reading.** The ranking itself does not replicate: AUC collapses from
0.656/0.696 on the discovery window to 0.539/0.511 on fresh data — chance.
The small fresh-window lift (+3.6 pp pooled) does not survive honest
day-clustered inference, flips sign between coins on the daily grid, and
even at face value leaves you wrong 85% of the time (14.6% hit rate).
The 24h-hold strategy EV is ~zero on both windows. **FAIL: the downside
ranker is not a usable filter.** The batch-holdout numbers reproduce the
discovery exactly as expected — they are the window the signal was found
on, not evidence.

---

## Lead 4 — mom24 reversal validation: FAIL (as a trade)

**Fixed definitions (before running).** mom24 = C[t]/C[t−24]−1 on 1h closes
(worker-C test-11 definition). Decile cutoffs: PER COIN, trained on 2024
only (2024-09-01 → 2024-12-31); test = 2025-01-01 → 2026-11-25. Groups:
MAJORS = BTC/ETH/BNB (discovery coins), ALTS = PEPE/SOL/LINK (fresh coins).
Outcomes for D10 (top decile): (a) % up next 24h vs base %up (lead predicts
D10 %up < base); (b) fade race: SHORT D10 bars, win = −1.5% before +1%
over the next 24 × 1h bars, same-bar tie → nearer level to the bar's open
first, timeout = loss; base = short-race win over all test bars on the 1h
grid. EV in R: win +1.5R, loss −1R, timeout 0R, minus 0.15R fee.
Secondary: D1 long race (symmetry), 2025-vs-2026 split, full decile profile.

| Group | D10 %up | Base %up | D10 short race | Race base | EV net |
|---|---|---|---|---|---|
| **Majors (BTC/ETH/BNB)** | **44.4% (n=3,564)** | 50.9% | **38.0%** | 34.9% | **−0.16 R/trade** |
| **Alts (PEPE/SOL/LINK)** | **46.5% (n=3,237)** | 47.7% | **38.2%** | 40.0% | **−0.19 R/trade** |
| All six pooled | 45.4% (n=6,801) | 49.3% | 38.1% | 37.5% | −0.18 R/trade |

Per coin, D10 %up / short race / EV: BTC 43.0% / 35.7% / −0.17R;
ETH 44.8% / 38.8% / −0.17R; BNB 44.8% / 38.7% / −0.15R; PEPE 39.8% /
38.6% / −0.19R; SOL 51.5% / 37.8% / −0.20R; LINK 44.8% / 38.5% / −0.19R.
Breakeven race win = 46%. D1 long race (symmetry): 30.5–39.9%, EV
−0.15 to −0.30R — no long-side edge either. 2025-vs-2026 split: D10 short
race 35.5–39.6% in every coin-year, always below breakeven.

**Robustness.** Daily grid (00:00 UTC bars, no overlap): majors D10 %up
41.3% vs base 50.5% (n=150, z=−2.16, p=0.031) — the direction tilt
survives at daily resolution, weaker. Alts: 51.1% vs 47.1% (n=137,
p=0.37) — no reversal, slightly the wrong way. The D9/D10 "cliff" does
NOT reproduce as a shape: BTC declines gradually to D10, ETH/BNB D9≈D10,
PEPE declines steadily from D1 (50.5% → 39.8%), SOL D10 is 51.5% up
(no reversal at all), LINK D7/D8 ≈ D10. D10 mean next-24h return is ~0 on
5 of 6 coins (BTC −0.36 pp, ETH +0.03, BNB +0.04, PEPE +0.43, SOL +0.07,
LINK −0.20) — the %up tilt is a small-move frequency effect, not a
mean-return edge, exactly as worker C noted for the discovery window.

**Reading.** The direction tilt is real but narrow: majors-only, modest
(44.4% vs 50.9% hourly; 41.3% vs 50.5% daily), absent on fresh coins, and
with no stable decile shape (SOL contradicts it outright). And it does not
pay: the fade race wins 38% against a 46% breakeven on every coin, EV
−0.15 to −0.20R per trade, in both 2025 and 2026. **FAIL as a tradable
lead.** The direction tilt survives as a fact about majors; it is not a
trade.

---

## Consolidated verdict

| Lead | OOS headline | Tradable? |
|---|---|---|
| 1. Channel-breakout fade | OOS n=16 (below n≥100); discovery slice EV −0.13 pp/trade at both TPs; full-window EV ≈ +0.1 pp/trade | **NO** |
| 2. Triple sweep | Holdout race 35.9% vs 46% breakeven, EV −0.10R; edge is the shared spike (same-hour 40.7% vs spread 26.6%), not the sweep | **NO** |
| 3. BTC/BNB downside ranking | AUC 0.539/0.511 on fresh data (was 0.656/0.696); lift +3.6 pp pooled, day-cluster CI includes 0; strategy EV ~0 | **NO** |
| 4. mom24 reversal | Direction tilt majors-only (44.4% vs 50.9%), absent on alts; race 38% vs 46% breakeven, EV −0.16 to −0.20R everywhere | **NO** |

**No scanner changes.** Nothing here becomes a rule, a filter, or an input.
The two partial survivals (triple-sweep direction 55% in holdout; mom24
direction tilt on majors) are facts about direction frequency, not trades —
in both cases the race/EV test that decides tradability is negative by a
wide margin (35–38% vs 46% breakeven). The common thread across all four:
a direction tilt of 5–7 pp is not enough to pay for an asymmetric
1.5R:1R structure plus fees, and the tilts themselves shrink or vanish on
fresh coins/windows.

**Caveats.** (1) Lead 1's OOS slice is n=16 — the fade was discovered on the
full window and there is no more 1h data to test on; its verdict rests on
the 53-trade discovery slice being negative EV plus the full-window EV
being ~zero. (2) Lead 2's majors full-window n=6,084 vs the batch's 6,114 —
30 fewer events from grid alignment/VALID differences; immaterial.
(3) All hourly-row z-tests in this report are inflated by overlapping 24h
windows; every verdict above was additionally checked on a daily grid or
with a day-cluster bootstrap, and the checks are reported where they
changed the conclusion (lead 3) or qualified it (lead 4). (4) Four leads
tested, one test each per the task — the multiple-testing caveat applies to
the two partial direction survivals.
