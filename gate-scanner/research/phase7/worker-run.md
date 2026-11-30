# Phase 7 — worker-run.md (run + reconciliation log)

**Date:** 2026-11-28. **Role:** run the engine over all five event lists, reconcile, write the consolidated report.
**Report:** `~/workspace/gate-scanner/research/phase7-trigger-2026-11-28.md`

## Run

- Smoke test first: `python3 test_engine.py` → **SMOKE TEST PASSED** (all checks green).
- Then, unmodified engine, unmodified event lists:
  - `python3 engine.py events_scanner.jsonl --tag scanner`
  - `python3 engine.py events_t11.jsonl --tag t11`
  - `python3 engine.py events_t13.jsonl --tag t13`
  - `python3 engine.py events_t17.jsonl --tag t17`
  - `python3 engine.py events_h29.jsonl --tag h29`
- All five runs completed with exit code 0, no errors, no engine patches. Outputs:
  `trades_{scanner,t11,t13,t17,h29}.csv`, `equity_{...}.csv`, `summary_{...}.json` in `phase7/`.

## Results (one-line engine output, per strategy)

- scanner: total=$1.6866 deployed=$3.00 return=-43.78% lives=3 burned=2 trades=251 fees=$0.6738 funding=$-0.0044 liq=0 sl_capped=34/985
- t11: total=$1.3294 deployed=$3.00 return=-55.69% lives=3 burned=3 trades=532 fees=$2.2538 funding=$0.0289 liq=0 sl_capped=318/630
- t13: total=$2.7438 deployed=$3.00 return=-8.54% lives=3 burned=2 trades=418 fees=$2.6447 funding=$0.0369 liq=0 sl_capped=383/498
- t17: total=$2.6898 deployed=$2.00 return=+34.49% lives=2 burned=1 trades=314 fees=$1.2021 funding=$0.0091 liq=0 sl_capped=299/433
- h29: total=$1.3045 deployed=$3.00 return=-56.52% lives=3 burned=3 trades=367 fees=$1.3209 funding=$0.0008 liq=0 sl_capped=347/870

## Reconciliation checks (all passed unless noted)

1. **Event-count identity** — events = traded + skipped_coin_open + skipped_cooldown + skipped_cap4 +
   skipped_min_notional + skipped_lives_out (+ 0 outside_window / no_entry_candle / entry_mismatch / no_data in all runs):
   - scanner: 10,108 = 251 + 7,375 + 2,296 + 185 + 1 + 0 ✓
   - t11: 1,082 = 532 + 89 + 164 + 23 + 1 + 273 ✓
   - t13: 545 = 418 + 7 + 39 + 81 + 0 + 0 ✓
   - t17: 451 = 314 + 16 + 57 + 64 + 0 + 0 ✓
   - h29: 904 = 367 + 138 + 195 + 155 + 5 + 44 ✓
2. **Accounting identity per life** (engine asserts; re-read from summaries): max |accounting_err| = 2.22e-15
   (t11 life 3), all ≤ 2.3e-15, far inside the 1e-6 spec. ✓
3. **CSV vs summary totals:** Σ pnl_net_usd over trades CSV vs summary total_net_usd — scanner −1.313416 vs −1.313415;
   t11 −1.670632 vs −1.670635; t13 −0.256184 vs −0.256201; t17 +0.689778 vs +0.689784; h29 −1.695524 vs −1.695519.
   Max diff ~$1.7e-5, consistent with CSV rounding. Fees and funding sums match to the same tolerance. ✓
4. **Win counts:** per-life wins in each summary sum to the CSV count of pnl_net_usd > 0 trades:
   scanner 29+34+16=79 ✓; t11 3+195+3=201 ✓; t13 8+34+108=150 ✓; t17 96+32=128 ✓; h29 105+7+22=134 ✓.
5. **SL-cap counters:** summary `sl_capped_traded` equals the count of `tightened=1` rows in the trades CSV in all five
   runs (34 / 318 / 383 / 299 / 347). The CSV column is 0/1, not True/False. ✓
6. **Gross − fees + funding = net** per strategy (from summaries): scanner −0.635−0.674−0.004=−1.313 ✓;
   t11 +0.554−2.254+0.029=−1.671 ✓; t13 +2.352−2.645+0.037=−0.256 ✓; t17 +1.883−1.202+0.009=+0.690 ✓;
   h29 −0.375−1.321+0.001=−1.696 ✓ (all to $0.001 rounding).
7. **H29 SHORT ≡ T17 (event lists):** taken from worker-patterns.md (byte-identical as sorted JSON, verified by that
   worker). Cross-checked at the *traded* level here: 188 of H29's 197 traded SHORTs are identical (coin, entry_ts,
   side) to T17 trades; the 9 differences are displacement by H29 LONG events under the shared filters plus different
   life-burn timing. H29 SHORT-leg net +$0.652 vs T17 total +$0.690 — consistent, not independent. ✓
8. **Controls:** Phase 4 S1 at 20x = $0.7011 verified live in `phase4/scanner-family/results.json`
   (life 1 final 0.7011109, 42 trades, 16 wins, end_reason window_end). Phase 2 S1 at 1x = $0.9839 could NOT be
   re-verified — no Phase 2 directory exists on disk; it is used in the report as the task-specified control, flagged
   as taken-as-given. (See "Did not verify" below.)

## Things that did not verify / deviations found

1. **`skipped_min_notional` is not 0.** engine.md §6 says the counter "should stay 0"; actual values: scanner 1,
   t11 1, t13 0, t17 0, h29 5. This is NOT an engine bug: a life ends only when *settled* equity falls below $0.50,
   so equity can dip below $0.50 while positions are still open; a new entry attempted in that window has
   notional = 2 × equity < $1 and is skipped by the guard. It fires rarely (7 events across 13,090) and only in
   already-dying lives. No action taken; noted in the report's reconciliation section. Worth a one-line spec
   correction in engine.md if the engine is ever reused (the "should stay 0" expectation is wrong in exactly this
   corner).
2. **SOL spot-check date typo in worker-scanner.md.** The V6 spot-check lists "SOL 2026-12-17T08:30:00Z LONG" —
   outside the data window (data ends 26 Nov 2026). Confirmed typo, not a data problem: `grep -c "2026-12-17"
   events_scanner.jsonl` = 0; the event list's max ts is 2026-11-18T17:45:00Z; and the matching event exists at
   **2025-12-17T08:30:00Z** (SOL LONG, entry 127.3, conf 75.7 / exp 2.57 / ratio 1.21 / N 17 as stated). The scanner
   worker's validation was not re-run, per the task. One line in the consolidated report.
3. **Phase 2 S1 1x = $0.9839 control not re-verifiable on disk.** No `phase2*` directory exists under
   `~/workspace/gate-scanner/research/` (only phase3, phase4, phase6, phase7). A repo-wide grep for "0.9839" hits
   only unrelated files (ml-multitimeframe, mdpi-pipeline, har-rv). The report uses $0.9839 as the task-specified
   control and flags it. The Phase 4 control was verified directly.
4. **No liquidations in any run** (0 across 1,882 trades) and **DATA_END exits only in T17 (2)**. Both are consistent
   with the engine spec (SL capped inside liquidation distance; data ends 2026-11-26 00:00 UTC) and are reported,
   not treated as errors. The gap-liquidation path from engine development (2026-11-24 BTC, mismatched entry) did
   not fire on any real traded event.

## Extra analysis done for the report (from the trades CSVs, no re-runs)

- Per-life date ranges, top-5 / worst-3 trades, top-10 concentration per life, monthly net for T13 life 3 and
  T17 life 2, H29 LONG vs SHORT leg split, scanner filter breakdown (coin-open 73.0% / cooldown 22.7% / cap4 1.8%).
- Key fragility findings: T17's entire profit is life 2, Sep–Nov 2026, with Nov 2026 (+$1.181 on 22 trades) doing
  the work after life 1 burned over 14 months; T13 life 3's top 10 trades earned $6.915 against a +$0.784 life net
  (other 270 trades −$6.13), concentrated in the Feb and Jun 2026 crash windows; T11 life 2 gross +$1.536, fees
  $2.177, net −$0.616.
