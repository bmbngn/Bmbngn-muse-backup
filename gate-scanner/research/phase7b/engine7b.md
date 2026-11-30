# Phase 7b engine — adapted from Phase 7 (exactly two changes)

**Date:** 2026-11-28. **Source engine:** `~/workspace/gate-scanner/research/phase7/engine.py`
(spec: `phase7/engine.md`). Nothing under `phase7/` was modified.
**Adapted engine:** `~/workspace/gate-scanner/research/phase7b/engine.py`
**Filtered event lists:** `~/workspace/gate-scanner/research/phase7b/events_{scanner,t11,t13,t17,h29}.jsonl`
**Filter script:** `~/workspace/gate-scanner/research/phase7b/filter_events.py`
**Smoke test:** `~/workspace/gate-scanner/research/phase7b/test_engine.py` — **SMOKE TEST PASSED**
(all checks green, run 2026-11-28).

Paper trade only. No real money. No scanner changes.

## 1. The 8 check times (fixed, 3h apart, tiling the day)

WIB = UTC+7, so UTC = WIB − 7h.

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

All 8 are on hour boundaries, hence on 15m bar boundaries. An event is a
check-time event iff its UTC timestamp has minute == 0, second == 0 and its
UTC hour ∈ {2, 5, 8, 11, 14, 17, 20, 23} — implemented as
`CHECK_HOURS_UTC` / `is_check_time()` in `engine.py`.

Boundary note: the 00:00/03:00/06:00 WIB checks fall on the previous UTC day,
so the first three checks of 1 Jul 2025 WIB (30 Jun 17:00/20:00/23:00 UTC)
fall before the trading window starts (1 Jul 2025 00:00 UTC). First
in-window check: **1 Jul 2025 09:00 WIB (02:00 UTC)**; last check:
24 Nov 2026 21:00 WIB (14:00 UTC), whose 3h judgement window ends 17:00 UTC
24 Nov, inside the window. Nominal slots 512 days × 8 = 4,096; effective
in-window slots 4,093.

## 2. Entry convention — CONFIRMED identical to Phase 7 (no change needed)

Verified from `phase7/engine.py` + `phase7/engine.md` §1 and
`phase7/build.py` ("Entry = the triggering 15m candle's close; ts = its
close time"):

- `ts` = the UTC ISO timestamp of the **15m candle CLOSE** that fired the
  trigger. `entry` = **that candle's close price**.
- The engine verifies `entry` against the actual candle close and skips
  the event (`entry_mismatch`) if they differ by more than 1e-6 relative.
- The exit walk starts at the **next** candle after entry (bar j=1).
- Phase 7b wording — "the trigger is evaluated on the just-closed 15m bar
  ending at the check time, entry at that bar's close" — is exactly this
  convention. The filtered event lists were built by keeping Phase 7 rows
  whose `ts` is a check time, so every kept row's `entry` is still the close
  of the bar ending at that check time. **No entry-convention difference
  exists between Phase 7 and Phase 7b.**

## 3. Changes vs the Phase 7 engine — exactly two

Verified by `diff phase7/engine.py phase7b/engine.py`: the only behavioural
differences are (a) and (b) below (plus docstring text and the CLI default
`--tag` `phase7` → `phase7b`, so outputs land in `phase7b/`).

### (a) Max hold TIME_STOP 48h → 3h

- `MAX_HOLD = timedelta(hours=48)` → `timedelta(hours=3)`;
  `MAX_BARS = 192` → `12` (3h / 15m).
- The ladder still applies inside the window: TP1 1.5R closes 40%,
  TP2 2.5R closes 35%, TP3 closes the remaining 25%, SL-first within a
  candle, TPs checked sequentially in the same candle. Whatever remains
  closes at the first candle close at/after entry+3h (bar j=12), at that
  candle's close, reason `TIME_STOP` (or `TP1+TIME_STOP` /
  `TP1+TP2+TIME_STOP`).
- The time-stop funding exception is unchanged: a settlement at the
  time-stop close IS charged on the pre-exit remaining notional.
- Consequence for `DATA_END`: Phase 7's last ~24h of entries could be
  truncated by data end. In Phase 7b the hold is only 3h and all coin data
  extends ≥24h past the window end (majors to 2026-11-26 00:00 UTC, alts to
  2026-11-27 00:00 UTC), so **no Phase 7b position can hit `DATA_END`** —
  every in-window entry has a full 3h of candles after it. (If it ever
  fired, the code path is unchanged from Phase 7.)

### (b) Event filtering — only check-time events are considered

- `load_events()` now drops any row whose `ts` is not exactly on one of
  the 8 check times (counted separately as `n_offcheck` and printed, not
  counted as a bad row). The return signature is unchanged:
  `(events, n_bad)`.
- This is defence-in-depth: the filtered event lists below already contain
  check-time events only, so a Wave 2 run through this engine can never
  accidentally simulate an off-check-time event — feeding it an unfiltered
  Phase 7 list yields exactly the filtered counts (verified, §5).
- Scope note: the filter lives in `load_events()` (the file-ingestion
  path). `Engine.run()` itself assumes pre-filtered input; the smoke
  test's hand-built events bypass `load_events()` and are unaffected.

## 4. Preserved Phase 7 conventions (all verified unchanged in the diff)

- 20x isolated; margin 10% of current equity per position;
  notional = 20 × margin = 2 × equity; $1 minimum notional (guard counter,
  never binds while equity ≥ $0.50).
- 3 lives of $1.00; a life ends when settled equity < $0.50; return
  reported on total deployed capital ($1 × lives used).
- Ladder TP1 1.5R 40% / TP2 2.5R 35% / TP3 25%; SL-first within a candle;
  SL closes the remainder at the SL price; gap-only liquidation at the
  candle open (SL capped inside the liquidation distance).
- SL cap 0.8 × liquidation distance (exact Binance isolated formula,
  per-coin tier-1 MMR from `phase4/liquidation.py`, imported); TPs
  re-derived from the tightened SL, TP3 keeping its original R-multiple.
- 0.15% round-trip fee: 0.075% of notional at open + 0.075% of leg
  notional at each close leg; liquidated fractions pay no fee.
- Gate funding from `phase4/funding/funding_24coins.csv`, 2026-06-01 →
  2026-11-27, floored to the hour; funding = 0 before 2026-06-01;
  charged on remaining notional after fills in the candle closing at the
  settlement; entry-close settlement charged on the full notional.
- Filters, in engine order: max 4 NEW positions per UTC calendar day
  (across all coins); one open position per coin; 24h cooldown per coin
  after a close (`event_ts − last_close_ts < 24h`).
- Trading window 1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC
  (`[start, end)`; `outside_window` / `no_entry_candle` /
  `entry_mismatch` skips unchanged); 15m Binance klines from
  `~/workspace/gate-scanner/research/data/`; chronological-only, no
  lookahead; per-life accounting identity asserted (< 1e-9).
- Outputs: `trades_<tag>.csv`, `equity_<tag>.csv`, `summary_<tag>.json`
  in this directory. Run: `python3 engine.py <events.jsonl> --tag <name>`
  (default tag `phase7b`).

## 5. Filtered event lists — counts before vs after

Source: `~/workspace/gate-scanner/research/phase7/events_{...}.jsonl`.
Filter: keep rows whose `ts` is exactly on a check time (§1); rows copied
verbatim, order preserved. Expected keep rate ≈ 8/96 = 8.33% (8 check bars
of 96 15m bars per day).

| Strategy | Phase 7 events | Phase 7b (check-time only) | Kept | First event | Last event |
|---|---:|---:|---:|---|---|
| scanner | 10,108 | **846** | 8.37% | 2025-07-02T08:00:00Z | 2026-11-18T17:00:00Z |
| t11 | 1,082 | **91** | 8.41% | 2025-07-03T02:00:00Z | 2026-11-24T17:00:00Z |
| t13 | 545 | **114** | 20.92% | 2025-07-10T23:00:00Z | 2026-11-23T14:00:00Z |
| t17 | 451 | **37** | 8.20% | 2025-07-17T14:00:00Z | 2026-11-21T11:00:00Z |
| h29 | 904 | **68** | 7.52% | 2025-07-17T14:00:00Z | 2026-11-24T11:00:00Z |
| **Total** | **13,090** | **1,156** | 8.83% | | |

- **Span check:** every filtered list's first and last event fall inside
  the trading window (1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC), and
  each list still spans most of the window (Jul 2025 → Nov 2026). No list
  is empty or degenerate.
- **T13 keep rate (20.92%) is real, not a filter bug.** T13 source events
  are skewed to :00 minutes (289/545 = 53% at :00 vs ~25% uniform, while
  the other four strategies are ~25% at each quarter-hour). Cause: T13 =
  `MOMREV_B & RSI_B & VOLREG`, and VOLREG is computed from 1h data mapped
  onto the 15m grid, so it only changes at hour boundaries — the
  conjunction flips most often exactly when VOLREG flips. Independent
  recount (hour ∈ check set AND minute == 00) reproduces 114 exactly.
- **Verification performed:** all 1,156 filtered rows are check-time
  rows, sorted, in-window, `lev == 20`, valid side; `load_events()` on
  each filtered file returns all rows (0 bad, 0 off-check); `load_events()`
  on each *unfiltered* Phase 7 file returns exactly the filtered count
  (846 / 91 / 114 / 37 / 68).

## 6. Smoke test adaptation (test-only, not an engine change)

`test_engine.py` is the Phase 7 smoke test with the hold changed 48h → 3h:
case 4 is now a 3h `TIME_STOP` (exit == entry+3h, exit px == close of the
+3h candle); the case finders search only within `MAX_BARS` (12) after
entry; case 8's funding comment now notes the 3h hold crosses only the
entry-close settlement (SOL 2026-06-10 00:00 UTC rate −0.000007, nonzero —
check still meaningful). One hand-check changed: case 1's finder now finds
its case after case 3 chronologically, so its expected margin/notional are
derived from the equity at its entry ($1.00 + case 3's net) instead of
assuming $1.00. **Result: `SMOKE TEST PASSED: all checks green`** (all
cases 1–9 incl. SL cap, gap liquidation, DATA_END, funding recompute,
day-cap / cooldown / coin-open filters, accounting identity).

## 7. Cases where a Phase 7 convention could not be preserved exactly

**None.** Every Phase 7 convention listed in §4 is preserved byte-for-byte
in behaviour; the diff between the two engines contains only the two
changes in §3 (plus docstrings and the default output tag). Two
consequences worth flagging to Wave 2 (not convention breaks):

1. `DATA_END` exits should be 0 in every Phase 7b run (§3a) — if a run
   reports any, something is wrong with the data, not the engine.
2. With only 37 T17 and 68 H29 events feeding the filters (4/day cap,
   coin-open, 24h cooldown), those two strategies may produce very few
   trades — that is the design of the test (fewer checks → fewer
   chances), not an engine defect.
