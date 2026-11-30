# Phase 7 — trigger test: does discarding the 24h window change anything?

**Date:** 2026-11-28. **Window:** 1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC, 24 coins, 15m Binance klines.
**Engine:** `phase7/engine.py` (shared simulator, spec in `engine.md`), 20x isolated, margin 10% of equity per position,
ladder exit TP1 1.5R (40%) / TP2 2.5R (35%) / TP3 (25%), SL first within a candle, 48h max hold (`TIME_STOP`),
3 lives of $1.00 each (life ends when settled equity < $0.50), 0.15% round-trip fee, Gate funding from 2026-06-01.
**Paper trade only. No real money. No scanner changes.**

## Verdict (one line)

**Discarding the 24h window changes nothing: four of five trigger strategies still lose money, the fifth (T17, +34.5%) earns its entire profit in one 22-trade November-2026 burst after burning its first life over 14 months — it is the same coin flip firing more often, with more trades and more fees.**

## Final-capital table (per strategy, return on total deployed capital)

| Strategy | Events in | Trades | Win rate | Final capital | Deployed | Return | Lives burned | Max DD (worst life) | Gross $ | Fees $ | Funding $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Scanner-logic | 10,108 | 251 | 31.5% (79/251) | **$1.6866** | $3.00 | **−43.8%** | 2 of 3 | 79.3% | −0.635 | 0.674 | −0.004 |
| T11 | 1,082 | 532 | 37.8% (201/532) | **$1.3294** | $3.00 | **−55.7%** | 3 of 3 | 87.1% | +0.554 | 2.254 | +0.029 |
| T13 | 545 | 418 | 35.9% (150/418) | **$2.7438** | $3.00 | **−8.5%** | 2 of 3 | 90.7% | +2.352 | 2.645 | +0.037 |
| T17 | 451 | 314 | 40.8% (128/314) | **$2.6898** | $2.00 | **+34.5%** | 1 of 2 | 82.8% | +1.883 | 1.202 | +0.009 |
| H29 | 904 | 367 | 36.5% (134/367) | **$1.3045** | $3.00 | **−56.5%** | 3 of 3 | 82.5% | −0.375 | 1.321 | +0.001 |

Controls (as specified for this test): **Phase 4 S1 at 20x = $0.7011** (42 trades, 1 life, verified live in
`phase4/scanner-family/results.json`: life 1 final 0.7011109, 16 wins, window_end) and **Phase 2 S1 at 1x = $0.9839**
(taken as given — no Phase 2 directory exists on disk to re-verify it against; see `worker-run.md`).

### Reading the table

- **Every strategy burned at least one life; three of five burned all three.** T17 is the only strategy that did not
  burn its last life — and its first life still burned ($1.00 → $0.4609 over 250 trades, Jul 2025–Sep 2026).
- **Win rates 31–41% are coin-flip territory** once the ladder's partial wins are counted (a "win" here is any trade
  with net PnL > 0, including a trade that hit TP1 then stopped out). The SL is the modal outcome in every strategy:
  any-SL 165/251 scanner, 304/532 T11, 255/418 T13, 179/314 T17, 229/367 H29. Full ladder (TP1+TP2+TP3) only
  51/251, 106/532, 85/418, 72/314, 69/367.
- **Fees are the visible drag.** T11 was gross-positive (+$0.554) and still lost 55.7% because fees took $2.254 —
  4× its gross profit. T13 gross +$2.352, fees $2.645, net −$0.256. Scanner gross −$0.635, fees $0.674, net −$1.313.
  T17 is the only strategy whose gross (+$1.883) clears its fees ($1.202) with room to spare.
- **Funding is negligible everywhere** (−$0.004 to +$0.037 per strategy) — it never decides anything in this test.
- **No liquidations in any run** (0 across 1,882 trades). The gap-liquidation path that fired once during engine
  development (real 2026-11-24 BTC candles, on a mismatched entry that the engine now rejects) did not fire on any
  real traded event.
- **DATA_END exits: 2, both in T17** (one `TP1+DATA_END`, one `TP1+TP2+DATA_END`) — positions entered in the last ~24h
  of the window, truncated as the spec expects. All other strategies had 0, because their final lives had already
  settled before the data end.

## Per-strategy detail

### Scanner-logic — $1.6866 (−43.8%), 251 trades from 10,108 events

- Firing rate vs trading rate: **only 2.5% of events became trades** (251/10,108). The engine's filters ate the rest:
  one-open-per-coin 7,375 (73.0%), 24h cooldown 2,296 (22.7%), 4/day cap 185 (1.8%), min-notional 1.
  The scanner fires on consecutive 15m candles while conditions hold, so the coin-open filter is the binding constraint.
- Lives: L1 $0.4673 (86 trades, 29 wins, DD 79.3%, burned), L2 $0.4854 (112 trades, 34 wins, DD 59.2%, burned),
  L3 $0.7339 (53 trades, 16 wins, DD 48.4%, window_end). All three lives net-negative; no life ever got above water.
- Gross −$0.635, fees $0.674 — the strategy loses on direction *and* pays more in fees than its gross loss.
  SL-capped (tightened) trades: 34 of 251 (13.5%) — the lowest cap rate, because scanner stops are the tightest.
- Sides traded: LONG 171, SHORT 80. Best trade: ARB LONG 2025-08-12, +$0.301 (full ladder). Worst: INJ LONG 2025-08-13, −$0.154 (SL).

### T11 (fresh anchor + bias SHORT + bearish pattern) — $1.3294 (−55.7%), 532 trades, all SHORT

- **Worst strategy by return; all 3 lives burned.** L1 $0.4746 (15 trades, burned in 3 weeks, Jul 2025),
  L2 $0.3844 (500 trades, 195 wins, DD 87.1%, burned), L3 $0.4703 (17 trades, burned in 6 days, Aug–Sep 2026).
- The fee story in one line: **L2 gross +$1.536 on 500 trades, fees $2.177, net −$0.616.** The trigger finds small
  edges and the 0.15% round-trip at 20x eats them all. Total gross +$0.554, total fees $2.254.
- SL-capped: 318 of 532 traded (59.8%) — the wide hot-vol stops constantly hit the 0.8×-liquidation cap.
- Best trades cluster in the Feb 2026 sell-off (TAO SHORT 2026-02-05 +$0.474, ARB 2026-02-21 +$0.432, OP 2026-02-19 +$0.403);
  the top 10 trades of L2 earned $3.781 while L2 netted −$0.616 — the other 490 trades gave it all back and more.

### T13 (mom-reversal + RSI>70 + hot vol) — $2.7438 (−8.5%), 418 trades, all SHORT

- Closest to breakeven, but only by concentration. L1 $0.4698 (26 trades, burned), L2 $0.4896 (112 trades, burned),
  L3 **$1.7843** (280 trades, 108 wins, DD 90.7%, window_end) — a single surviving life that at one point drew down 90.7%.
- L3 monthly net: Jan–May 2026 all positive (+$0.89, +$0.73, +$0.70, +$1.10, +$1.46), then Jun–Sep negative
  (−$0.79, −$0.92, −$2.66, −$0.30), Oct/Nov +$0.47/+$0.12. **Its top 10 trades earned $6.915 while L3 netted +$0.784**
  — the other 270 trades lost $6.13. The five best trades are all Jun 2026 (QNT 2026-06-02 +$0.913, FIL 2026-06-03 +$0.861,
  FIL 2026-06-01 +$0.768) and Feb 2026. Remove the two crash windows and T13 is a losing strategy like the rest.
- SL-capped: 383 of 418 traded (91.6%) — the highest cap rate; nearly every T13 stop is tightened by the engine.
  Gross +$2.352, fees $2.645: even the best gross in the test does not survive its own fee bill.

### T17 (sweep high + fresh anchor + hot vol) — $2.6898 (+34.5%), 314 trades, all SHORT

- **The only profitable strategy — and the least trustworthy one.** L1 $0.4609 (250 trades, 96 wins, DD 82.8%, burned
  over 14 months, Jul 2025–Sep 2026). L2 **$2.2289** (64 trades, 32 wins, DD 44.8%, window_end, 20 Sep–24 Nov 2026).
- L2's profit is a **single-regime burst: Sep −$0.291, Oct +$0.339, Nov +$1.181** (22 trades). $1.18 of the $1.23 L2 net
  came in November 2026 alone. Top-10 trades of L2 earned $1.743 vs L2 net $1.229 — concentrated, but not a single-trade
  story (best single trade +$0.298, BTC SHORT 2026-02-04, in L1).
- Pooled across both lives the strategy is 40.8% wins with 179/314 hitting the SL — the L2 burst sits on top of a
  14-month losing base. One life, 64 trades, one month doing the work: this is a regime sample, not a demonstrated edge.
  It beats the Phase 4 control ($0.7011 on $1 deployed) only because it got a second $1 life after burning the first.
- SL-capped: 299 of 314 traded (95.2%). DATA_END exits: 2 (the only ones in the test).

### H29 (sweep + fresh anchor + hot vol, reversal, both sides) — $1.3045 (−56.5%), 367 trades

- **H29 is T17 plus a LONG leg — and the LONG leg is what kills it.** Split by side: SHORT leg net **+$0.652**
  (197 trades, 75 wins), LONG leg net **−$2.347** (170 trades, 59 wins, 34.7%). The reversal hypothesis fails on the
  long side outright: fading sweep-lows into longs lost $2.35 while fading sweep-highs into shorts made $0.65.
- All 3 lives burned (L1 $0.4907 / 273 trades, L2 $0.4036 / 32 trades, L3 $0.4101 / 62 trades).
  Gross −$0.375, fees $1.321.
- H29 SHORT is **not** independent evidence for T17: its traded SHORT set overlaps T17's by 188 of 197 trades
  (the other 9 were displaced by LONG events competing for the cap4/coin-open/cooldown slots, and lives burned at
  different times). Its SHORT-leg net (+$0.652) vs T17's total (+$0.690) is the same result measured twice, minus the
  displacement — do not count it as a second confirmation of T17.

## Comparison vs the controls

**(a) Does trigger-firing beat slot-based entry?** No. Phase 4 S1 at 20x (slot-based, 3 scans/day, 24h judgement)
finished at **$0.7011 on $1 deployed (−29.9%)** in 42 trades. The trigger strategies, given *more* chances to trade
(251–532 trades each), finished at −43.8% (scanner), −55.7% (T11), −8.5% (T13), +34.5% (T17, on $2 deployed),
−56.5% (H29). Four of five are worse than the control in return terms; the one that beats it (T17) does so on a
second life after burning the first, in a single month. Per-trade, the controls and the triggers all live in the same
place: win rates in the 30s–40%, SL the modal outcome, fees eating gross edge. Firing more often produced more trades,
not better trades.

**(b) Does the ladder + 48h-cap exit change the outcome vs the 24h-clock judgement?** No, in any way that saves a
strategy. The ladder does what it is supposed to do mechanically — it banks partials (full TP1+TP2+TP3 in 20–23% of
trades; TP1 hit before the exit in roughly a third) and the 48h cap replaces the 24h clock with a longer leash
(TIME_STOP is the exit in only 35/251 scanner, 122/532 T11, 78/418 T13, 61/314 T17, 69/367 H29 trades). But the exit
structure cannot fix entries that are coin flips: in every strategy the SL still fires more often than any TP leg
combination, and the net result is set by direction + fees, not by how the exit is laddered. The genuinely new part of
Phase 7 was the exit — and the exit did not change the outcome.

**The scanner trigger specifically:** 10,108 raw events → 251 trades (2.5%). The trigger fires constantly (consecutive
15m candles while conditions hold); the engine's one-open-per-coin filter is what throttles it to a tradeable rate.
Firing rate and trading rate are different numbers by a factor of 40 — any future claim about "how often the trigger
fires" must state which one it means.

## Trigger definitions (verbatim, as the workers wrote them)

### Scanner-logic trigger (worker-scanner.md)

The live `gate_scan.py` entry criteria, evaluated on every 15m candle — fire on the first 15m candle where a coin passes.
All must hold:

- confidence ≥ its rank tier's bar
- exp/SL ratio ≥ the tier bar
- fresh anchor N ≤ 168h
- monthly bias agrees with the side
- no v5 reversal hard-block (signal C true AND score ≥ 2)
- not late_block (ob_distance_x_exp ≤ 4.0)

One open position per coin is enforced by the ENGINE, not here — this list contains EVERY passing candle, including
consecutive ones.

Tier bars (from `gate_scan.py` TIERS): Tier 1 (rank 1–25): conf ≥ 68%, exp ≥ 1.5%, ratio ≥ 1.0. Tier 2 (rank 26–50):
conf ≥ 75%, exp ≥ 3.0%, ratio ≥ 1.25, 7d vol ≥ $50M, spread ≤ 0.05%. Tier 3 (rank 51–100): conf ≥ 80%, exp ≥ 5.0%,
ratio ≥ 1.5, 7d vol ≥ $20M, spread ≤ 0.05%. Tier 4 (rank 101–200): flat Tier 2 bar with a $10M floor.

SL/TPs exactly as `gate_scan.py`: v3 wick SL (1.5× ATR(14) vs p90 72h adverse wick + 0.5× ATR, floor 0.5%),
v10 vol scaling (× clip(max(own, market), 1.0, 2.5)), round-number nudge, v9 order-block stop (only if the wider stop
still affords the tier ratio, else wick SL stands with ob_gap_flag). TP1 = entry ± 1.5×SLdist, TP2 = entry ± 2.5×SLdist,
TP3 via `tp3_level` (further of 24h target and TP2, or the prior daily swing when within 1.5× TP2 distance).
Entry = the triggering 15m candle's close; ts = its close time (UTC ISO).

**Frozen-model caveat (required, prominent):** `scan_contract` retrains the XGBoost + LightGBM + LogisticRegression
ensemble on every call; retraining on every 15m candle is infeasible. Each coin's ensemble was trained **once on the
warmup window (Sep 2024–Jun 2025, 7,176 rows)** and **frozen** for all trigger evaluations in the trading window.
Walk-forward accuracy / baseline are likewise frozen. The live scanner retrains per scan, so this slightly understates
adaptivity. The frozen model is the identical ensemble (same hyperparameters, same feature definitions) — validated
exactly: on BTC's first 1,200 warmup candles walk-forward accuracy is 0.612121…, identical to `ml_direction`'s
(diff 0.0), and the vectorised features match a direct transcription of `ml_direction`'s feature loop to ≤ 2e-11 on
every coin. Frozen walk-forward accuracy is barely above a coin flip on every coin (0.465–0.554). Nine coins score
**below 0.50**, so the scanner's own rule switches their ML weight off and caps confidence at 65 — below every tier
bar — and they can never fire: BNB 0.4960, IMX 0.4928, AXS 0.4905, OP 0.4900, QNT 0.4895, UNI 0.4840, AR 0.4788,
PEPE 0.4663, AAVE 0.4649.

**Tier-1-only caveat:** rank is computed across only the 24 coins in this universe, so every coin ranks 1–24 on every
day and **every evaluation is Tier 1** (conf ≥ 68, exp ≥ 1.5, ratio ≥ 1.0); Tier 2/3/4 bars, volume floors and spread
floors never bind in this test. **Spread:** historical spread is not in the candle data. No spread condition is applied,
and none needs to be: Tier 1 has `spread_max = None`, and no coin ever leaves Tier 1. **Funding (funding-neutral,
exactly like the Binance scanner):** funding_pct = 0.0, funding_cost_24h_pct = 0.0, oi_change = 0.0, the funding
guardrail never fires, v5 signal A is always False (funding_hist empty), crowd neutral. Net move = directional expected
move − 0.15% round-trip fees only.

Event list: `events_scanner.jsonl` — 10,108 events (LONG 6,679 / SHORT 3,429), 15 coins with events, first
2025-07-02T07:00:00Z (STRK LONG), last 2026-11-18T17:45:00Z. Gate funnel over 1,179,648 evaluations: anchor fail
751,868 (63.7%), confidence fail 1,118,163 (94.8%), exp fail 151,274 (12.8%), ratio fail 790,618 (67.0%), bias fail
146,677 (12.4%), reversal fail 10,775 (0.9%), late fail 180,273 (15.3%). OB stop used in 925 events; ob_gap_flag in
7,446 events. Deviation note: `scan_contract`'s `actionable` additionally requires expectancy > 0 when ML is applied.
That gate was **not** applied here, per the task's list — but it would not have changed anything: **0 of the 10,108
events fail EV > 0**.

### Pattern triggers T11 / T13 / T17 / H29 (worker-patterns.md, verbatim definitions)

Atomic conditions, quoted verbatim from `trigger-bigmove/trigger.py` (which reuses `combo30/combo30.py`):

- **PB (bearish pattern):** "shooting star or hanging man after uptrend (C[i-1]>C[i-6])". Shapes (census defs):
  "shooting/inverted hammer: upper wick >= 2x body, lower wick <= body, body <= range/3. Hammer/hanging man: mirror
  (lower wick >= 2x body, upper <= body, body <= range/3)."
- **SW_B / SW_U (sweep):** "15m sweep — wick beyond prior-20 swing high/low, close back inside (H[i] > max H[i-20:i]
  and C[i] < that max; mirror for lows)."
- **RSI_B:** "Wilder RSI(14) on 15m closes > 70".
- **MOMREV_B (mom-reversal):** "24h return (close vs 96 bars ago) in the top decile of that coin's discovery
  distribution -> fade the move."
- **VOLREG (hot vol):** "mean |1h return| over the last 24h in the top quartile of that coin's discovery distribution."
- **FRESH:** "monthly-anchor age N <= 24h. N = hours since price last touched a monthly swing level within 0.35%
  (scanner's rule: levels = calendar-month swing highs/lows, fractal; a level dated month M is usable only from the
  start of month M+2; N capped at 1000h, no touch -> N=1000)."
- **BIAS_B / BIAS_U (monthly bias):** "monthly bias (from the nearest-touched level: S holding or R broken = LONG;
  S broken or R holding = SHORT; no level = NEUTRAL) agrees with the trade side."

Trigger conjunctions, verbatim from `trigger.py`'s `TRIG` dict and `combo30.py`'s `H` dict:

- **T11 — SHORT:** `FRESH & BIAS_B & PB` — "fresh anchor + bias SHORT + bearish pattern". Continuation direction
  (trade SHORT, the pattern/bias direction). Prior batch (majors only): best reportable pair — holdout P(24h ≥3% down)
  = 11.0%, n=118, EV 0.52%, base 7.9% inside the CI, i.e. not significant.
- **T13 — SHORT:** `MOMREV_B & RSI_B & VOLREG` — "mom-reversal (top-decile 24h) + RSI>70 + hot vol". Continuation
  direction (SHORT, fading the extended move). Prior batch: holdout P(24h ≥3%) = 26.9%, **n=26**, EV 1.26% —
  **EXPLORATORY, small-n**.
- **T17 — SHORT:** `SW_B & FRESH & VOLREG` — "sweep high + fresh anchor + hot vol". Continuation direction (SHORT).
  Prior batch: holdout P(24h ≥3%) = 17.9%, **n=39**, EV 0.85% — **EXPLORATORY, small-n** (the only small-n candidate
  whose discovery rate, 22.6%, was close to its holdout rate).
- **H29 — REVERSAL, both sides:** from `combo30.py`, `H29: sweep & fresh anchor & top-quartile vol`, direction
  **reversal**. Verbatim side rule from the code: bear leg `SW_B & FRESH & VOLREG → SHORT`; bull leg
  `SW_U & FRESH & VOLREG → LONG`. I.e. a sweep of the highs is faded SHORT, a sweep of the lows is faded LONG — the
  trade goes *against* the sweep, which is the reversal hypothesis (combo-30 report: "sweep + fresh anchor + hot
  market", holdout race win 42.1%, **n=309 bars but only 70 distinct coin-days**, pooled 40.4% vs ~35% base —
  **EXPLORATORY, reversal hypothesis, small effective-n**).

**H29 SHORT ≡ T17 — read this before citing H29:** the H29 bear leg is the *same conjunction* as T17
(`SW_B & FRESH & VOLREG → SHORT`). Verified: the 451 H29 SHORT rows are byte-identical (as JSON, sorted) to the 451
T17 rows. H29's only new content vs T17 is its 453 LONG rows. Present H29 honestly as "T17 + a LONG leg", NOT as a
fully independent strategy, and do not double-count its SHORT performance as independent evidence. (In the engine run
the traded SHORT sets still differ slightly — 188 of H29's 197 traded SHORTs are identical to T17 trades — because
H29's LONG events compete for the same cap4/coin-open/cooldown slots and the lives burn at different times.)

All four pattern triggers use the **scanner's stop formula** (v3 wick SL → v10 vol scaling → round-number nudge →
v9 order-block stop, Tier-1 ratio bar for the OB affordability decision; TP1/TP2/TP3 from the final stop distance),
**lev = 20** per the Phase 7 spec (overriding the scanner's leverage formula). No trigger has its own natural stop.
Stops are wide because these triggers select hot-vol regimes (mean vol factor 1.79 / 2.18 / 2.32 / 2.32, often at the
2.5 cap): mean SL distance T11 5.11%, T13 7.53%, T17 9.34%, H29 9.67% (medians 3.77 / 7.04 / 8.19 / 8.31%; maxima
38.5 / 28.1 / 40.0 / 58.5%). OB stop almost never binds (13/2,982 events). Cutoff adaptation (the only definitional
deviation): MOMREV deciles and the VOLREG top-quartile cutoff are computed from the **warmup only (Sep 2024–Jun 2025)**,
per coin, same quantile definitions — the prior batches' discovery-period cutoffs were majors-only and overlapped the
trading window, so they could not be reused. No trading-window data enters any cutoff; no lookahead. Dedupe: 96 bars
(24h) per (coin, trigger, side), exactly as `trigger.py`'s `collect_events`.

**Dropped degenerate rows (20, not re-added):** 20 deduped events were dropped because the scanner stop made a TP
(or SL) ≤ 0 — all SHORTs with SL distance 40.8–59.0%, all timestamped **2025-10-10T22:00Z – 2025-10-11T09:15Z**,
the genuine 10 Oct 2025 crash (THETA's 21:00 UTC 1h candle O 0.612 / H 0.748 / L 0.20 / C 0.453, confirmed by its 15m
bars; ATR(14) spiked to 14.78%, vol factor at the 2.5 cap, giving a 55% stop). Dropped per trigger: T11 6, T13 0,
T17 7, H29 7 (all H29 drops are SHORT rows). Originals preserved verbatim in `dropped_degenerate.jsonl`. Rows with
wide-but-positive stops (SLdist up to 58.5% on a LONG) were kept — the engine can price them; only physically
impossible rows were removed.

## Reconciliation (all verified — see `worker-run.md` for the full check log)

- Event counts reconcile exactly per strategy: events = traded + skipped (coin-open + cooldown + cap4 + min-notional +
  lives-out). Scanner 10,108 = 251+7,375+2,296+185+1+0; T11 1,082 = 532+89+164+23+1+273; T13 545 = 418+7+39+81+0+0;
  T17 451 = 314+16+57+64+0+0; H29 904 = 367+138+195+155+5+44.
- Accounting identity per life: |final − $1.00 − Σ trade net| ≤ 2.3e-15 (spec allows ≤ 1e-6). Trade-CSV sums match
  summary totals to ≤ $2e-5 (CSV rounding). Win counts per life sum to the CSV win counts in all five runs.
- SL-cap counters match the trades CSV `tightened` flag exactly in all five runs (34/318/383/299/347).
- Engine smoke test passed before the runs (`SMOKE TEST PASSED`). No engine or event-list file was modified.
- Two items that did not verify cleanly, both documented in `worker-run.md`: (1) `skipped_min_notional` is 1/1/0/0/5,
  not 0 as the spec expected — it fires when equity dips below $0.50 while positions are still open; (2) the
  worker-scanner.md V6 spot-check "SOL 2026-12-17" is a typo — the event is **2025-12-17T08:30:00Z** (entry 127.3
  matches the event list exactly; no 2026-12 rows exist in `events_scanner.jsonl`, whose max ts is 2026-11-18).

## Files

- This report: `~/workspace/gate-scanner/research/phase7-trigger-2026-11-28.md`
- Run log + checks: `~/workspace/gate-scanner/research/phase7/worker-run.md`
- Engine outputs: `~/workspace/gate-scanner/research/phase7/{trades,equity,summary}_{scanner,t11,t13,t17,h29}.{csv,json}`
- Inputs (unmodified): `~/workspace/gate-scanner/research/phase7/{engine.py,engine.md,events_scanner,events_t11,events_t13,events_t17,events_h29,dropped_degenerate}.jsonl`
