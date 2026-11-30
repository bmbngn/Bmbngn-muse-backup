# Phase 7b — corrected trigger test: 8 fixed checks/day, 3-hour window

**Date:** 2026-11-28. **Window:** 1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC, 24 coins, 15m Binance klines.
**Engine:** `phase7b/engine.py` (Phase 7 engine with exactly two behavioural changes — see Methods), 20x isolated,
margin 10% of equity per position, ladder exit TP1 1.5R (40%) / TP2 2.5R (35%) / TP3 (25%), SL first within a candle,
**3h max hold** (hard time-stop at +3h), 3 lives of $1.00 each (life ends when settled equity < $0.50), 0.15% round-trip fee,
Gate funding from 2026-06-01.
**Paper trade only. No real money. No scanner changes.**

## The correction

Phase 7 misread "discard the 24h window" as "extend the hold to 48h". The user corrected it: NOT 3 checks/day and NOT
a 48h hold — check triggers at a FIXED 8 times per day (to save resources) and judge each fired trade on the NEXT 3 HOURS only.
Phase 7b is the corrected run: same five trigger sets, 8 fixed check times/day, 3h max hold, 20x, Phase 4 sizing/lives.

**Check times:** WIB 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00
(= UTC 17:00, 20:00, 23:00, 02:00, 05:00, 08:00, 11:00, 14:00). The 8 × 3h blocks tile the day with no gaps or overlaps.
Triggers are evaluated on the just-closed 15m bar ending at the check time; entry is at that bar's close — verified identical
to Phase 7's entry convention (Phase 7 engine rejects entry/close mismatches > 1e-6).

## Verdict (one line)

**The 3-hour window does not change the conclusion: three of five trigger strategies still lose money, and the two that
finish positive do so on 37 and 63 trades with fees eating about half their gross — it is the same coin flip on a shorter
clock, and most positions simply expire at the time-stop.**

## Final-capital table (per strategy, return on total deployed capital)

| Strategy | Events in | Trades | Win rate | Final capital | Deployed | Return | Lives burned | Max DD (worst life) | Gross $ | Fees $ | Funding $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Scanner-logic | 846 | 253 | 40.7% (103/253) | **$1.9544** | $3.00 | **−34.85%** | 2 of 3 | 50.98% | −0.4429 | 0.6021 | −0.0006 |
| T11 | 91 | 89 | 41.6% (37/89) | **$0.6510** | $1.00 | **−34.90%** | 0 of 1 | 46.99% | −0.0941 | 0.2548 | −0.0001 |
| T13 | 114 | 110 | 41.8% (46/110) | **$1.2447** | $2.00 | **−37.77%** | 1 of 2 | 52.61% | −0.5072 | 0.2475 | −0.0006 |
| T17 | 37 | 37 | 51.4% (19/37) | **$1.1225** | $1.00 | **+12.25%** | 0 of 1 | 30.59% | +0.2329 | 0.1109 | +0.0005 |
| H29 | 68 | 63 | 46.0% (29/63) | **$1.1550** | $1.00 | **+15.50%** | 0 of 1 | 42.23% | +0.3242 | 0.1709 | +0.0017 |

Controls: **Phase 4 S1 at 20x = $0.7011** (−29.9% on $1, 42 trades, verified live in `phase4/scanner-family/results.json`).
Phase 2 S1 at 1x ($0.9839) remains unverifiable — no Phase 2 directory exists on disk.
In return terms, scanner (−34.85%), T11 (−34.90%) and T13 (−37.77%) are all worse than the Phase 4 control; T17 and H29
beat it only at small n (37 and 63 trades).

## Comparison vs Phase 7 (48h hold, every-15m evaluation)

| Strategy | Phase 7 (48h) | Phase 7b (3h) | Change |
|---|---:|---:|---|
| Scanner-logic | −43.8% ($1.6866/$3, 251 trades) | −34.85% ($1.9544/$3, 253 trades) | +8.9pp — better, still losing |
| T11 | −55.7% ($1.3294/$3, 532 trades) | −34.90% ($0.6510/$1, 89 trades) | +20.8pp — better, still losing |
| T13 | −8.5% ($2.7438/$3, 418 trades) | −37.77% ($1.2447/$2, 110 trades) | −29.3pp — worse |
| T17 | +34.5% ($2.6898/$2, 314 trades) | +12.25% ($1.1225/$1, 37 trades) | still positive, n=37, not claimable |
| H29 | −56.5% ($1.3045/$3, 367 trades) | +15.50% ($1.1550/$1, 63 trades) | sign flip on n=63 — instability, not an edge |

No consistent direction: two improve, one worsens, two flip sign at small n. The window changes the numbers; it does not
change the conclusion. Total trades 552 (vs 1,882 in Phase 7); total lives burned 3 of 8 used (vs 11 of 13 in Phase 7).

## Reading the table

- **TIME_STOP is the modal exit everywhere.** Pooled across all five strategies, 422 of 552 trades (76.4%) end at the
  3h time-stop: scanner 219/253 (86.6%), T11 77/89 (86.5%), T13 62/110 (56.4%), T17 24/37 (64.9%), H29 40/63 (63.5%).
  TP2/TP3 are almost never reached in 3h — a full ladder (TP1+TP2+TP3) happens in only 12 of 552 trades (2.2%):
  scanner 0, T11 1, T13 4, T17 3, H29 3. In a 3h window the ladder is mostly decorative; the trade lives or dies on
  whether the stop is hit before the clock runs out.
- **Fees still dominate.** Scanner fees $0.6021 vs gross −$0.4429; T11 fees $0.2548 vs gross −$0.0941 (fees 2.7× the
  gross loss). Even the two winners are fee-marginal: T17 fees ate 48% of gross (+$0.2329 gross, $0.1109 fees),
  H29 fees ate 53% (+$0.3242 gross, $0.1709 fees). Funding is negligible everywhere (−$0.0006 to +$0.0017).
- **The 24h cooldown is the binding filter for scanner-logic:** 575 of 846 events (68%) died on cooldown — the same
  coin re-triggers within 24h of a close constantly. That is why scanner produced nearly the same trade count as
  Phase 7 (253 vs 251) despite 12× fewer events (846 vs 10,108); the cooldown, not the check frequency, capped it.
  Other filters barely bound: 4/day cap 18 (scanner) / 3 (T13), coin-open 0–1, min-notional 0.
- **H29's sign flip is the tell.** Worst in Phase 7 (−56.5% over 367 trades) to best in 7b (+15.50% over 63 trades).
  A strategy whose character flips with the hold horizon is unstable across horizons, not an edge. T17 shows the same
  fragility in the other direction: Phase 7's +34.5% came entirely from a 22-trade November burst in life 2 after
  burning life 1; 7b's +12.25% is 37 trades with a 51.4% win rate — inside noise.
- **Small-n flags (do not claim as edges):** T17 n=37, H29 n=63. At n=37 a 51.4% win rate and +12.25% return sit
  well inside chance; at n=63 the +15.50% rests on a handful of ladder/TP outcomes (3 full ladders).
- **No liquidations in any run** (0 across 552 trades). **DATA_END exits: 0** in all five runs, as predicted
  (3h hold + data extending ≥24h past the window end). The SL cap binds almost everywhere for the pattern triggers
  (T11 53/53 events tightened, T13 96/110, T17 36/37, H29 60/63) — same as Phase 7.

## Per-strategy detail

### Scanner-logic — $1.9544 (−34.85%), 253 trades from 846 events

- Lives: L1 $0.4902 (151 trades, 65 wins, DD 50.98%, burned), L2 $0.4924 (92 trades, 35 wins, DD 48.77%, burned),
  L3 $0.9718 (10 trades, 3 wins, DD 5.76%, window_end). All three lives net-negative.
- Exits: TIME_STOP 219, SL 28, TP1+TIME_STOP 6 — zero TP2 or TP3 fills. SL-capped (tightened) 28 of traded.
- Gross −$0.4429, fees $0.6021 — loses on direction and pays more in fees than its gross loss.
- Sides traded: LONG 169, SHORT 84.

### T11 (fresh anchor + bias SHORT + bearish pattern) — $0.6510 (−34.90%), 89 trades, all SHORT

- One life only, never burned: $0.6510, 89 trades, 37 wins, DD 46.99%, window_end.
- Exits: TIME_STOP 77, SL 10, TP1+TIME_STOP 1, one full ladder. Every event's SL was tightened by the 0.8× liq cap (53/53).
- Gross −$0.0941, fees $0.2548 — fees 2.7× the gross loss. Better than Phase 7's −55.7% (which burned all 3 lives over
  532 trades), but the improvement is fewer, shorter trades bleeding slower, not an edge appearing.

### T13 (mom-reversal + RSI>70 + hot vol) — $1.2447 (−37.77%), 110 trades, all SHORT

- Lives: L1 $0.4746 (21 trades, 3 wins, DD 52.61%, burned fast — first trade 2025-07-10, last exit 2025-09-16,
  zero TP hits, 7 SL + 14 TIME_STOP), L2 $0.7700 (89 trades, 43 wins, DD 41.7%, window_end).
- Exits: TIME_STOP 62, SL 34, TP1+TIME_STOP 8, full ladder 4, TP1+TP2+TIME_STOP 1, TP1+SL 1.
- The only strategy that got WORSE going to the 3h window (−8.5% → −37.77%). Its Phase 7 result depended on long
  holds through the Feb/Jun 2026 crash windows; the 3h clock cuts those trades off.
- SL-capped: 96/110 traded. Gross −$0.5072, fees $0.2475.

### T17 (sweep high + fresh anchor + hot vol) — $1.1225 (+12.25%), 37 trades, all SHORT

- One life, never burned: $1.1225, 37 trades, 19 wins (51.4%), DD 30.59%, window_end. Zero filter skips (37/37 events traded).
- Exits: TIME_STOP 24, SL 7, TP1+TIME_STOP 3, full ladder 3.
- **Not claimable:** n=37 over 16 months. Gross +$0.2329, fees $0.1109 (48% of gross), funding +$0.0005.
  Phase 7's +34.5% was a different shape (life-2 November burst); 7b's +12.25% is a different, smaller shape. Neither is
  a stable edge.

### H29 (sweep + fresh anchor + hot vol, reversal, both sides) — $1.1550 (+15.50%), 63 trades

- One life, never burned: $1.1550, 63 trades, 29 wins (46.0%), DD 42.23%, window_end.
- Exits: TIME_STOP 40, SL 14, TP1+TIME_STOP 6, full ladder 3. Skips: coin-open 1, cooldown 4.
- **Not claimable:** n=63; fees ate 53% of gross (+$0.3242 gross, $0.1709 fees). The contrast with Phase 7
  (−56.5%, worst of five, 367 trades) is the finding: the same trigger set flips sign when the hold horizon changes,
  which is what a coin flip does, not what an edge does.

## Methods

- **What changed vs Phase 7 (exactly two things, diff-confirmed):** (1) MAX_HOLD 48h → 3h (`MAX_BARS = 12`);
  (2) check-time filtering — `CHECK_HOURS_UTC = {2,5,8,11,14,17,20,23}` (= WIB 00,03,06,09,12,15,18,21),
  `load_events()` drops non-check-time rows. Ladder fractions, SL-first-in-candle, SL cap with TP re-derivation,
  0.15% fee split, Gate funding from 2026-06-01, 4 new/day UTC cap, one-open-per-coin, 24h cooldown, window,
  and accounting identity are all unchanged. Entry convention confirmed identical to Phase 7 (trigger candle close
  timestamp, entry at that candle's close; exit walk starts at the next candle).
- **Event filtering:** 13,090 Phase 7 events → 1,156 check-time events (8.83% kept): scanner 10,108→846, T11 1,082→91,
  T13 545→114, T17 451→37, H29 904→68. All five lists still span Jul 2025 → Nov 2026 inside the window.
  The T13 keep rate (20.9% vs ~8.3% expected) is real, not a filter bug: its VOLREG input is computed from 1h data
  mapped onto the 15m grid, so it only changes at hour boundaries (289/545 = 53% of T13 events are on :00 minutes);
  an independent recount reproduces 114 exactly.
- **Boundary note:** the first three checks of 1 Jul 2025 WIB (00:00/03:00/06:00 = 30 Jun 17:00/20:00/23:00 UTC) fall
  before the trading window starts, so the first in-window check is 1 Jul 09:00 WIB (02:00 UTC) and the effective
  in-window slot count is 4,093, not 4,096. Last check is 24 Nov 21:00 WIB (14:00 UTC); its 3h window ends 17:00 UTC
  24 Nov, inside the window — no end truncation.
- **Data:** 24-coin 15m Binance klines in `research/data/`; all 24 coins have exactly 49,152 bars in-window
  (512 days × 96), first bar 2025-07-01T00:00:00Z, last bar 2025-11-24T23:45:00Z, 0 gaps in-window and 0 gaps in the
  full series. (Tail note: the 6 majors end 2026-11-25T23:45Z, the other 18 run to 2026-11-26T23:45Z; both extend past
  the window end, so no trade is affected.)
- **Controls verified from disk:** Phase 7 finals reproduce exactly from `phase7/summary_*.json` and `trades_*.csv`
  (win rates recomputed from CSV `pnl_net_usd > 0`; accounting errors ≤1.6e-15). Phase 4 S1 20x $0.7011 verified in
  `phase4/scanner-family/results.json` (life 1 final 0.7011109166147798, 42 trades, 16 wins).

## Reconciliation

- Event identities exact for all five strategies (traded + all skip categories = events in; prep skips 0 everywhere).
- Accounting identity per life: errors 1.1e-16 to 1.1e-15 (limit 1e-9). CSV `pnl_net_usd` sums match summary nets to
  within $0.000003 (CSV 6-dp rounding). Win counts in CSVs match summary `wins` per life.
- Exit-reason counts verified directly from the trades CSVs (`reason` column).
- No Phase 7 file was modified by this run. No engine or event-list file was modified after the runs.

## Files

- Consolidated report: `~/workspace/gate-scanner/research/phase7b-trigger-3h-2026-11-28.md` (this file)
- Engine + docs: `~/workspace/gate-scanner/research/phase7b/engine.py`, `engine7b.md`, `filter_events.py`, `test_engine.py`
- Filtered events: `~/workspace/gate-scanner/research/phase7b/events_{scanner,t11,t13,t17,h29}.jsonl`
- Outputs: `~/workspace/gate-scanner/research/phase7b/summary_{scanner,t11,t13,t17,h29}.json`,
  `trades_{scanner,t11,t13,t17,h29}.csv`, `equity_{scanner,t11,t13,t17,h29}.csv`
- Controls/audit skeleton: `~/workspace/gate-scanner/research/phase7b/report-skeleton.md`
