# Phase 7b — trigger test, fixed 8×/day checks, 3h judgement window

**Date:** 2026-11-28. **Window:** 1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC, 24 coins, 15m Binance klines.
**Engine:** `phase7b/engine.py` (Phase 7 engine adapted — see "Two changes vs Phase 7"), 20x isolated, margin 10% of equity per position,
ladder exit TP1 1.5R (40%) / TP2 2.5R (35%) / TP3 (25%), SL first within a candle, **3h max hold (`TIME_STOP`)**,
3 lives of $1.00 each (life ends when settled equity < $0.50), 0.15% round-trip fee, Gate funding from 2026-06-01.
**Paper trade only. No real money. No scanner changes.**

> Status: SKELETON — controls verified from disk (Wave 1), results pending. Sections marked `[TO FILL]`
> are for the simulation workers / coordinator to complete. Nothing in this file is a result yet.

## Verdict (one line)

[TO FILL — one line: does fixing checks to 8×/day and judging on the next 3h only change anything vs Phase 7?]

## Final-capital table (per strategy, return on total deployed capital)

[TO FILL — same columns as Phase 7: events in, trades, win rate, final capital, deployed, return, lives burned, max DD (worst life), gross $, fees $, funding $.]

## Controls — Phase 7 numbers, verified from disk (Wave 1, 2026-11-28)

All five Phase 7 strategies reproduce **exactly** from `~/workspace/gate-scanner/research/phase7/summary_{scanner,t11,t13,t17,h29}.json`
and `trades_{...}.csv`. No mismatches. Win rates recomputed from the trade CSVs (net PnL > 0) match the
summary `wins` fields; event counts reconcile exactly (traded + coin-open + cooldown + cap4 + min-notional + lives-out);
per-life accounting errors ≤ 1.6e-15; CSV net-PnL sums match summary totals within $1.7e-5 (CSV rounding).

| Strategy | Events in | Trades | Win rate | Final capital | Deployed | Return | Lives burned | Max DD (worst life) | Gross $ | Fees $ | Funding $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Scanner-logic | 10,108 | 251 | 31.5% (79/251) | $1.6866 | $3.00 | −43.8% | 2 of 3 | 79.3% | −0.635 | 0.674 | −0.004 |
| T11 | 1,082 | 532 | 37.8% (201/532) | $1.3294 | $3.00 | −55.7% | 3 of 3 | 87.1% | +0.554 | 2.254 | +0.029 |
| T13 | 545 | 418 | 35.9% (150/418) | $2.7438 | $3.00 | −8.5% | 2 of 3 | 90.7% | +2.352 | 2.645 | +0.037 |
| T17 | 451 | 314 | 40.8% (128/314) | $2.6898 | $2.00 | +34.5% | 1 of 2 | 82.8% | +1.883 | 1.202 | +0.009 |
| H29 | 904 | 367 | 36.5% (134/367) | $1.3045 | $3.00 | −56.5% | 3 of 3 | 82.5% | −0.375 | 1.321 | +0.001 |

Exact on-disk values behind the rounded table: scanner total_final 1.6865854, return −43.7805%;
T11 1.3293652, −55.6878%; T13 2.7437989, −8.5400%; T17 2.6897840, +34.4892% (2 lives used, $2.00 deployed);
H29 1.3044813, −56.5173%. Lives: scanner L1 $0.4673 / L2 $0.4854 / L3 $0.7339; T11 L1 $0.4746 / L2 $0.3844 /
L3 $0.4703; T13 L1 $0.4698 / L2 $0.4896 / L3 $1.7843; T17 L1 $0.4609 / L2 $2.2289; H29 L1 $0.4907 / L2 $0.4036 /
L3 $0.4101. All lives end `equity_below_threshold` except scanner L3, T13 L3, T17 L2 (`window_end`).

Control (slot-based entry): **Phase 4 S1 at 20x = $0.7011** (−29.9% on $1, 42 trades, 16 wins, 1 life,
`window_end`), verified live in `~/workspace/gate-scanner/research/phase4/scanner-family/results.json`
(`s1_20x`, life 1 final 0.7011109166147798, trades list length 42). Phase 2 S1 at 1x = $0.9839 is
**not re-verifiable** — no Phase 2 directory exists on disk (carried as given from the Phase 7 report).

## Methods / data

- **Universe (24 coins):** BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK,
  PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ — same as Phase 7 (`phase7/common.py` `COINS`).
- **Data source:** `~/workspace/gate-scanner/research/data/` — Binance-vision klines, per-coin directories
  `<coin>_klines15` (e.g. `btc_klines15`). This is the dataset Phase 7 actually used (`phase7/common.py`
  `DATA = ".../research/data"`). `~/workspace/gate-scanner/research/alts-dataset/` is the universe-selection
  work, not the price data.
- **Data audit (Wave 1, verified by re-reading every 15m zip on disk):** all 24 coins have exactly **49,152**
  15m bars inside the trading window (512 days × 96 bars/day), first bar open 2025-07-01T00:00:00Z, last bar
  open 2025-11-24T23:45:00Z, **0 gaps** in-window and 0 gaps in the full series. No coin has missing bars, a
  shorter window, or a coverage problem inside the trading window.
  - Note (not a problem): the full series starts 2024-09-01 (warmup) for all coins, but the tail differs —
    BTC/ETH/BNB/PEPE/SOL/LINK end 2026-11-25T23:45Z (data through 2026-11-26 00:00 UTC) while the other 18 coins
    run one extra day to 2026-11-26T23:45Z (through 2026-11-27 00:00 UTC). Both tails extend past the trading
    window end (2026-11-25 00:00 UTC), so this does not affect any Phase 7b trade. Phase 7's "data ends
    26 Nov 2026" line is true only for the 6 majors; the 18 alts end 27 Nov.
- **Warmup:** Sep 2024–Jun 2025 (frozen ensembles / cutoffs, as in Phase 7). Trading window:
  1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC (512 days).
- **Strategies (unchanged from Phase 7):** scanner-logic, T11 (`FRESH & BIAS_B & PB`, SHORT),
  T13 (`MOMREV_B & RSI_B & VOLREG`, SHORT), T17 (`SW_B & FRESH & VOLREG`, SHORT),
  H29 (T17 SHORT leg + `SW_U & FRESH & VOLREG` LONG leg). Same stops (v3 wick → v10 vol scaling →
  round-number nudge → v9 OB), same ladder, same 20x, same sizing/lives/fees/funding as Phase 7.
  Trigger definitions verbatim in `phase7-trigger-2026-11-28.md`.

## The two changes vs Phase 7

1. **Fixed check times — 8 per day, 3h apart (no continuous 15m evaluation).**
   Triggers are evaluated ONLY at these times (WIB), each covering the 3h block until the next check:

   | WIB | UTC | 3h block (UTC) |
   |---|---|---|
   | 00:00 | 17:00 (prev day) | 17:00–20:00 |
   | 03:00 | 20:00 (prev day) | 20:00–23:00 |
   | 06:00 | 23:00 (prev day) | 23:00–02:00 |
   | 09:00 | 02:00 | 02:00–05:00 |
   | 12:00 | 05:00 | 05:00–08:00 |
   | 15:00 | 08:00 | 08:00–11:00 |
   | 18:00 | 11:00 | 11:00–14:00 |
   | 21:00 | 14:00 | 14:00–17:00 |

   Verification (Wave 1): WIB = UTC+7, so UTC = WIB − 7h — the conversions above are correct. The 8 starts
   are exactly 3h apart (successive gaps 3,3,3,3,3,3,3,3, wrapping midnight), so the blocks tile the day
   with **no gaps and no overlaps** (8 × 3h = 24h). Every check time is on a 15m bar boundary (all minutes
   are :00). Nominal check slots in the window: 512 days × 8 = 4,096.
   - Boundary note: the 00:00/03:00/06:00 WIB checks fall on the *previous* UTC day. The first three checks
     of 1 Jul 2025 WIB (00:00/03:00/06:00 = 30 Jun 17:00/20:00/23:00 UTC) fall **before** the trading window
     starts (1 Jul 2025 00:00 UTC), so the first in-window check is **1 Jul 2025 09:00 WIB (02:00 UTC)** and
     the effective in-window slot count is 4,096 − 3 = **4,093**. The last check is 24 Nov 2026 21:00 WIB
     (14:00 UTC); its 3h judgement window ends 17:00 UTC 24 Nov, inside the window — no end truncation.
2. **3-hour judgement window — each fired trade is judged on the NEXT 3 HOURS only.**
   Ladder exits (TP1/TP2/TP3, SL first within a candle) operate inside the window; hard time-stop at +3h
   from entry. This replaces Phase 7's 48h max hold (`TIME_STOP` 48h). Everything else about the exit
   (ladder fractions, SL-first rule, funding) is unchanged.

## Per-strategy detail

[TO FILL — one subsection per strategy: final capital, lives with finals/trades/wins/end reasons,
firing rate at the 8 check times vs Phase 7's continuous rate, SL-modal / ladder outcomes inside the
3h window, fee drag, best/worst trades.]

## Comparison vs the controls

[TO FILL — (a) does fixed 8×/day firing beat Phase 7's continuous firing and Phase 4 S1 20x ($0.7011)?
(b) does the 3h judgement window change the outcome vs the 48h hold? Note the prior expectation: a 3h
window makes the fee problem worse (smaller moves, same 0.15% fees) — state whether the data confirms it.]

## Reconciliation

[TO FILL — event counts reconcile per strategy (events = traded + skipped...); accounting identity per life;
trade-CSV sums vs summary totals; SL-cap counters vs `tightened` flag; liquidations; DATA_END exits.
Wave 1 note: in Phase 7 the analogous checks all passed; the same checks must be re-run here.]

## Files

- This report (skeleton): `~/workspace/gate-scanner/research/phase7b/report-skeleton.md`
- Phase 7 report (controls source): `~/workspace/gate-scanner/research/phase7-trigger-2026-11-28.md`
- Phase 7 run log + checks: `~/workspace/gate-scanner/research/phase7/worker-run.md`
- Phase 7 engine outputs: `~/workspace/gate-scanner/research/phase7/{trades,equity,summary}_{scanner,t11,t13,t17,h29}.{csv,json}`
- Phase 4 control: `~/workspace/gate-scanner/research/phase4/scanner-family/results.json` (`s1_20x`)
- Phase 7b engine: `~/workspace/gate-scanner/research/phase7b/engine.py`
