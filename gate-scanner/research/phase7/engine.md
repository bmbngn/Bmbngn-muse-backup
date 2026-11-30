# Phase 7 backtest engine — exact spec

Engine: `engine.py` in this directory. Smoke test: `test_engine.py`
(`python3 test_engine.py` — must print `SMOKE TEST PASSED`).
Paper trade only. No real money. No scanner changes.

## 1. Input — event-list schema (exact, do not change)

JSONL, one row per trigger event:

```json
{"ts": "2025-07-01T00:15:00Z", "coin": "BTC", "side": "LONG", "entry": 107500.0, "sl": 106000.0, "tp1": 109750.0, "tp2": 111250.0, "tp3": 111250.0, "lev": 20}
```

- `ts`: UTC ISO of the 15m candle CLOSE that fired the trigger.
- `entry`: that candle's close. The engine verifies `entry` against
  the actual candle close and **skips** the event (`entry_mismatch`)
  if they differ by more than 1e-6 relative — the four existing
  event lists match to ~6e-8 (float32 rounding), so a larger gap is
  a corrupt event, not rounding.
- `sl`/`tp1`/`tp2`/`tp3`: price levels. `tp3` may equal `tp2`.
- `lev`: always 20; any other value is a bad row (skipped, counted).
- Rows missing a field, with a bad side/coin/price, or an unparsable
  `ts` are skipped and counted (`n_bad`), never silently fixed.
- Events are sorted chronologically (`ts`, `coin`, `side`) before
  the run. Deterministic: no randomness anywhere.

## 2. Data and window

- 15m candles: `~/workspace/gate-scanner/research/data/<coin>_klines15/`
  (Binance zip CSVs, 24 coins). Loaded lazily per coin, float32 OHLC;
  only coins present in the event list are ever loaded (~1 MB each).
- Trading window: **1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC**.
  Events with `ts` outside `[start, end)` are ignored
  (`outside_window`). An event whose `ts` is not a candle close in
  that coin's data is skipped (`no_entry_candle`).
- Candle `t` is its CLOSE timestamp (open + 15 min).
- **Late-window truncation:** most coins' data ends at the
  2026-11-26 00:00 UTC close (POLYX runs to 2026-11-27 00:00).
  A position entered near the end of the window whose 48h hold runs
  past the last candle is closed at the last available candle close
  with reason `DATA_END` (see §3). The last ~24h of entries cannot
  get a full 48h hold on most coins.

## 3. Exit rules (ladder, 15m candles after entry)

Evaluated on candles `entry+15m … entry+48h` (192 bars). Touch checks
use candle high/low. LONG: high touches a TP, low touches the SL.
SHORT mirrored.

- **TP1 = 1.5R** closes **40%** of the position.
- **TP2 = 2.5R** closes **35%**.
- **TP3** (the event's tp3 level) closes the **remaining 25%**.
  R = the (possibly SL-capped, §5) stop distance as a fraction of entry.
- **Same-candle rule: within one 15m candle the STOP is checked
  before the targets.** TP1/TP2/TP3 are then checked sequentially in
  the same candle, so one candle can fill several legs (e.g. a candle
  whose high reaches TP2 fills TP1 and TP2 in that candle).
- **SL** closes whatever is still open, at the SL price (even on a
  gap — the SL fills at the SL price, not the open).
- **Max hold 48h:** at the first candle close at/after entry+48h
  (bar 192), whatever remains closes at that candle's close
  (reason `TIME_STOP`, or `TP1+TIME_STOP` / `TP1+TP2+TIME_STOP` if
  legs already filled).
- **Data end:** if candles run out first, close at the last available
  candle close (reason `DATA_END`, same `TPx+DATA_END` prefix rule).
- Reason strings join the filled legs in order, e.g. `TP1+SL`,
  `TP1+TP2+TP3`, `SL`, `TIME_STOP`, `LIQ`, `TP1+LIQ`.
- Legs are recorded with `{part, frac, px, close_ts, bar_j, liq}`.
  A leg's close timestamp is the close of the candle that filled it;
  cash for a position returns at its final leg's close timestamp.

## 4. Filters (enforced in the engine, in this order)

1. **Max 4 NEW positions per UTC calendar day**, across all coins
   (`skipped_cap4`). UTC day of the event `ts` — not WIB (Phase 4
   used a WIB day; Phase 7 uses UTC per the task).
2. **One open position per coin** (`skipped_coin_open`).
3. **24h cooldown per coin** (`skipped_cooldown`): skip an event if
   `event_ts − last_close_ts < 24h`, where `last_close_ts` is the
   exit close timestamp of that coin's last closed position.
   (Filter order only affects which counter a multiply-skipped event
   is attributed to; the event is skipped either way.)

## 5. SL cap (0.8 × liquidation distance)

- Liquidation distance uses the **exact Binance isolated-margin
  formula** from Phase 4 (`phase4/liquidation.py`, imported):
  long `d = (1/L − MMR)/(1 − MMR)`, short `d = (1/L − MMR)/(1 + MMR)`,
  L = 20, per-coin tier-1 MMR (default 0.4%; POLYX 1.50% → long liq
  distance 3.5533%, cap 2.8426%).
- If the event's SL distance exceeds `0.8 × liq distance`, the SL is
  tightened to **exactly** `0.8 × liq distance` and TP1/TP2/TP3 are
  **re-derived from the tightened SL distance**: TP1 = entry ±
  1.5×SLdist, TP2 = entry ± 2.5×SLdist, TP3 keeps its original
  R-multiple R3 = |tp3 − entry| / SLdist_orig, i.e. tp3 = entry ±
  R3×SLdist_new. If the original tp3 equalled tp2 (R3 = 2.5), the
  re-derived tp3 equals the re-derived tp2.
- Counters report `sl_capped_all` (all in-window events) and
  `sl_capped_traded` (those actually traded).

## 6. Sizing and lives

- **20x isolated. Margin per position = 10% of current equity** at
  entry; **notional = 20 × margin = 2 × equity**. Equity at entry =
  cash + locked margins of open positions (remaining fraction) +
  unrealised MTM at the entry candle close + accrued funding —
  the same mark-to-market definition Phase 4 used.
- **$1 minimum notional.** Phase 4's exact rule was to *skip* a
  position whose notional would be < $1, which needs equity < $0.50
  (notional = 2 × equity). The task's wording ("the position is $1
  notional") and Phase 4's rule coincide here: a life ends at
  equity < $0.50 (§6, next bullet), so at any open equity ≥ $0.50
  and notional = 2 × equity ≥ $1 — the $1 floor never binds. The
  engine implements `notional = max(20 × 0.10 × equity, $1)` and
  keeps a `skipped_min_notional` guard counter, which should stay 0.
- **3 lives per strategy.** A life starts at **$1.00** equity and
  ends when settled equity (no open positions) falls **below $0.50**;
  the next life restarts at $1.00. A life can dip below $0.50 while
  positions are open; it ends only once they settle.
- **Return is reported on TOTAL deployed capital: $1 × lives used.**
  Outputs carry `total_final`, `total_deployed_usd`,
  `return_on_deployed_pct`, and per-life `final`/`trades`/`wins`/
  `max_dd_pct`/`end_reason` (`equity_below_threshold` | `window_end`).

## 7. Fees

- **0.15% round-trip on notional**, split as the task states:
  **0.075% of notional at open** (deducted from cash at entry, with
  the margin) **+ 0.075% of the leg notional at each close leg**.
  Total for a fully closed position = 0.15% of notional — identical
  to Phase 4, which charged 0.0015 × frac × notional per filled leg
  at close (only the timing differs: Phase 4 charged everything at
  close; Phase 7 charges half at open). A liquidated fraction pays
  **no** taker fee (no fill occurs); its cost is the full margin lost.
- Per-trade `fees_usd` = open fee + close-leg fees; `pnl_net_usd` =
  return cash − (margin + open fee). Funding is reported separately
  and is not part of fees.

## 8. Funding

- Source: `phase4/funding/funding_24coins.csv` (Gate funding,
  2026-06-01 → 2026-11-27). **Before 2026-06-01 funding = 0**
  (180-day wall, same as Phase 4 — funding history is simply not
  fetchable further back).
- Timestamps floored to the hour. Settlements are at 00/08/16 UTC
  for most coins, 00/04/08/12/16/20 UTC for the 4h coins
  (TAO, RENDER, IMX, STRK, POLYX).
- Charged on the **remaining notional** at each settlement while
  open: funding cost = `−direction × rate × remaining_frac ×
  notional` — a long pays when the rate is positive, a short receives
  (and vice versa for a negative rate).
- Timing (Phase 4's rule, adapted to 15m): a settlement at time `s`
  is charged on the remaining notional **after fills in the candle
  closing at `s`**. Exceptions, both from Phase 4:
  - a settlement exactly at the **entry close** is charged on the
    full notional (the position opens at that instant);
  - a settlement at the **time-stop close** is charged on the
    **pre-exit** remaining notional (the position was open through
    that bar).
  - A settlement at the close of a candle in which the SL/TPs
    filled is charged only on what remains after those fills
    (zero if the candle closed the whole position).
- `total_funding_usd` is reported **separately from trading PnL**
  in the summary; per-trade `funding_usd` is in the trades CSV.

## 9. Liquidations

- Checked on **every** 15m candle. With the SL capped inside the
  liquidation distance, an intrabar touch of the liquidation price
  is impossible without the SL filling first (SL is checked first
  in the candle) — so **liquidation can only happen on a gap: if a
  candle OPENS beyond the liquidation price**, the remaining position
  liquidates **at the open**, losing that fraction's **full margin**
  (−frac × 100/20 % of notional), with no taker fee on it. This is
  Phase 4's gap rule verbatim; the liquidation price itself is the
  exact Binance price from `liquidation.py` (mark ≈ close is NOT
  assumed here — the open is the observed gap price).
- Any liquidation is counted (`liquidations`) and flagged per trade
  (`liquidated` = 1, reason contains `LIQ`).
- Note: during development a real-data gap liquidation fired on
  2026-11-24 BTC (open 60,424 vs a liquidation price of 85,843 for
  a mismatched 90,000 entry) — the path works on real candles, not
  just synthetic ones. That entry was mismatched and would now be
  rejected by the §1 check.

## 10. Outputs and how to run

```
python3 engine.py <events.jsonl> --tag <name>
# writes trades_<tag>.csv  equity_<tag>.csv  summary_<tag>.json
#   in this directory; prints a one-line summary + per-life lines.
python3 test_engine.py   # smoke test; must print SMOKE TEST PASSED
```

- `trades_<tag>.csv` columns: `life, coin, entry_ts, entry_px, side,
  sl_nat_pct, sl_cap_pct, sl_used_pct, tightened, sl_px, liq_px,
  tp1_px, tp2_px, tp3_px, margin_usd, notional_usd, reason,
  liquidated, exit_ts, pnl_gross_pct, fees_usd, funding_usd,
  pnl_net_usd, pnl_net_pct, legs, funded_window`.
  (`sl_*_pct` are percent of entry; `pnl_gross_pct` is % of notional;
  `legs` is `PART:frac@price;…`.)
- `equity_<tag>.csv`: daily equity snapshots at 00:00 UTC
  (`date,equity_usd,life`).
- `summary_<tag>.json`: counters, per-life records, totals
  (`total_final`, `total_deployed_usd`, `return_on_deployed_pct`,
  `total_fees_usd`, `total_funding_usd`, `total_gross_usd`,
  `total_net_usd`, `lives_used`, `lives_burned`).
- `Engine` is importable: `from engine import Engine, load_events`
  then `Engine().run(events, tag=...)`. Exits are precomputed once
  per event (fills don't depend on equity), then the life/filter
  loop applies sizing — same structure as Phase 4.

## 11. Guarantees and limits

- **Chronological only, no lookahead.** The exit walk reads only
  candles with close time ≤ the candle being evaluated; funding
  uses only settlements at or before the exit; sizing uses only
  closes at or before the entry.
- **Accounting identity** (asserted inside `run()`, per life):
  `final_cash − $1.00 = Σ trade net $` (unrounded) to < 1e-9.
  The smoke test re-checks it to ≤ 1e-6.
- **Memory:** lazy per-coin float32 loads, ≤ 24 coins cached
  (~1 MB each). No full-history load.
- Known limits: candle high/low touch checks (intrabar path
  unobservable, same caveat as Phase 4); liquidation is triggered
  on the candle open as a proxy for the mark price; funding before
  2026-06-01 is 0 by necessity, not by observation; entries in the
  last ~24h of the window cannot get a full 48h hold (§2).
