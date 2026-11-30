# Phase 7 worker report — backtest engine

## What was built

In `~/workspace/gate-scanner/research/phase7/`:

- **`engine.py`** — the one shared Phase 7 simulator. Importable
  (`Engine`, `load_events`, `simulate_position`, `apply_sl_cap`) and
  runnable as a CLI: `python3 engine.py <events.jsonl> --tag <name>`
  writes `trades_<tag>.csv`, `equity_<tag>.csv`, `summary_<tag>.json`.
- **`engine.md`** — the exact written spec (schema, exit rules,
  filters, SL cap, sizing/lives, fees, funding, liquidation,
  outputs, guarantees) so the run worker can use the engine without
  asking anything.
- **`test_engine.py`** — smoke test, hand-made events on real
  candles plus synthetic edge cases. **PASSES: 47/47 checks.**
  Smoke outputs (`trades_smoke*.csv`, `equity_smoke*.csv`,
  `summary_smoke*.json`) are kept in the same directory as evidence.

No scanner changes. Paper trade only. No real money.

## What was reused from Phase 4 (file paths)

- `~/workspace/gate-scanner/research/phase4/liquidation.py` —
  **imported directly** (`liq_distance`, `liq_price`, `sl_cap`, `MMR`).
  Its `_self_test()` runs on import. Confirmed: POLYX MMR 1.50% →
  long liq distance 3.5533%, cap 2.8426%. If the import ever fails,
  `engine.py` carries a verbatim fallback copy of the same MMR table
  and formulas (flagged in output as `liq_source`).
- `~/workspace/gate-scanner/research/phase4/scanner-family/phase4_scanner_family.py` —
  fee convention (0.15% round-trip on notional, pro-rata per filled
  leg), lives ($1.00 start, end < $0.50, max 3), funding convention
  (settlement charged on notional open after fills in bars ending at
  or before it, with the time-stop-close exception), gap-liquidation
  rule (only a candle OPEN beyond the liquidation price liquidates;
  SL is closer), same-candle SL-before-targets rule, exit
  precomputation (fills don't depend on equity), accounting identity.
- `~/workspace/gate-scanner/research/phase4/funding/funding_24coins.csv` —
  Gate funding history, 2026-06-01 → 2026-11-27, timestamps floored
  to the hour (15,626 settlements, 24 coins; 4h coins TAO/RENDER/
  IMX/STRK/POLYX settle 6×/day, rest 3×/day).
- Data: `~/workspace/gate-scanner/research/data/<coin>_klines15/`
  (Binance zip CSVs; loader adapted from Phase 4's `load_1h` to 15m,
  float32, close timestamps = open + 15 min).

## Places where Phase 4 was ambiguous, and the choice made

1. **Fee split.** Phase 4 charged the whole 0.15% at close legs
   (0.0015 × frac × notional per leg). The task states 0.075% at open
   + 0.075% per close leg. The totals are identical (0.15% of
   notional for a fully closed position); I implemented the task's
   split literally (open fee deducted from cash at entry). Only
   intra-trade equity timing differs, not any final number.
2. **$1 minimum notional.** Phase 4 *skipped* positions whose
   notional would be < $1 (needs equity < $0.50). The task says the
   position *is* $1 notional in that case. They coincide: a life ends
   below $0.50, so at any open equity ≥ $0.50 and notional = 2×equity
   ≥ $1 — the floor never binds. Engine does
   `notional = max(20 × 0.10 × equity, $1)` plus a
   `skipped_min_notional` guard counter (expected to stay 0).
3. **TP3 re-derivation on SL cap.** The task says tp3 is "re-derived
   the same way". I preserve TP3's original R-multiple:
   R3 = |tp3−entry| / SLdist_orig, tp3_new = entry ± R3 × SLdist_new.
   If the original tp3 equalled tp2, R3 = 2.5 and tp3_new = tp2_new.
4. **Funding timing on 15m bars.** Phase 4's rule ("after fills in
   bars ending at or before the settlement") is implemented as:
   settlement at `s` charged on the remaining notional after fills in
   the candle closing at `s`; the time-stop candle is the Phase 4
   exception (charged on pre-exit remainder); a settlement exactly at
   the entry close is charged on the full notional. One ordering fix
   during development: on the 48h candle, funding is only charged if
   the position actually survives to the time-stop (not if it
   liquidates at that candle's open).
5. **Day cap timezone.** Phase 4 counted per WIB day; the task says
   UTC calendar day. Engine uses UTC.
6. **Reason strings.** Phase 4's leveraged run collapsed a full
   ladder to `"TP3"`; the engine joins all filled legs
   (`TP1+TP2+TP3`, `TP1+SL`, `TP1+TIME_STOP`). Cosmetic only; leg
   data is identical.
7. **Entry validation (new, not in Phase 4).** The engine verifies
   `entry` equals the trigger candle's close (tolerance 1e-6
   relative) and skips mismatches. The four existing event lists
   already in this directory match to ~6e-8, so this rejects only
   corrupt rows. It caught a real bug during development: a
   hand-written test entry of 90,000 vs the true 60,424 close.
8. **Late-window truncation.** Data ends 2026-11-26 00:00 UTC close
   for most coins (POLYX: 2026-11-27 00:00), so the last ~24h of
   entries cannot get a full 48h hold. Positions close at the last
   available candle (`DATA_END` reason) instead of erroring.

## Smoke-test result (47/47 PASS)

Real-data cases on BTC/SOL/POLYX (deterministic search, no randomness):
1. LONG BTC TP1-then-SL — gross/fees/net hand-computed leg by leg
   and matched to < 1e-6 (net −$0.0030 on $2 notional).
2. SHORT BTC full TP1+TP2+TP3 with tp3 == tp2 — gross exactly
   2.1% of notional (0.40×1.5 + 0.35×2.5 + 0.25×2.5).
3. POLYX 10% SL → capped to 2.8426%; TP1/TP2/TP3 re-derived and
   verified (TP3 R-multiple 3.0 preserved); SL inside liq price.
4. 48h TIME_STOP — exit exactly entry+48h at that candle's close.
5. Same-candle SL+TP1 touch → SL fills the FULL position, no TP1 leg.
6. Synthetic gap liquidation — candle opens beyond LP → LIQ at the
   open, −5.00% of notional (full margin), no fee. (The path also
   fired once on real 2026-11-24 BTC candles during development.)
7. Filters — 4 trade / 5th skipped by the UTC day cap; same-coin
   re-fire skipped as coin-open; event 1h after a close skipped by
   the 24h cooldown; event 25h after the close trades.
8. Funding — June 2026 SOL long accrues nonzero funding, and the
   amount was re-computed independently from the funding CSV
   (engine $0.000100 vs independent $0.000100).
9. Synthetic DATA_END — data runs out before 48h → close at the
   last candle, flat PnL.

Smoke run totals: 6 trades, final equity $0.8890 on $1.00 deployed,
fees $0.0179, funding $0.0001, 0 liquidations, 2 SL-capped.

## Accounting-identity check

Asserted inside `Engine.run()` per life (unrounded):
`final_cash − $1.00 = Σ trade net $` to < 1e-9. Smoke run life 1:
error **2.78e-17** (≤ 1e-6 required). The smoke test re-checks it
independently per life. A CLI end-to-end run on a 3-row JSONL
(1 outside-window row ignored, 1 bad row skipped, 2 trades) also
passed with accounting error 8.33e-17.

## Notes for the run worker

- Run: `python3 engine.py <events.jsonl> --tag <strategy>`.
- The four event files already in this directory
  (`events_h29/t11/t13/t17.jsonl`, written by the parallel workers)
  were read-only checked against candle closes: all match to ~6e-8,
  zero missing entry candles in the first 200 rows sampled per file.
  I did not modify them.
- Counters to watch in `summary_<tag>.json`: `outside_window`,
  `no_entry_candle`, `entry_mismatch`, `skipped_*`,
  `sl_capped_traded`, `liquidations`, `data_end_exits`,
  `lives_burned`. `data_end_exits` > 0 is expected for strategies
  with late-window entries, not an error.
- Data coverage: BTC bars/day ≈ 96 (complete) over the full span;
  78,336 bars per coin loaded in the smoke run.
