# Phase 4 — scanner-family leveraged backtest (S1 / S8 / S9) — 2026-11-27

**Paper trade only. No real money, no scanner changes.**

## Headline

Fixed 20x isolated leverage, 1 Jul 2025 → 25 Nov 2026, $1 start, 42 signals
each (all 42 traded — Phase 2's cap-1 ladder skipped 9 of them; the Phase 4
4/day cap never binds). **No strategy ends above $1 net at 20x, and leverage
makes S1 and S9 much worse than at 1x.** S8 is the most resilient: its gross
is the only one above $1 ($1.0894), but fees ($0.1321) still drag it to
$0.9646 net. No life burned in any strategy; no gap liquidation occurred.

| Strategy | Final NET (20x) | Final GROSS (20x replay) | Lives used / burned | Trades | Win rate (net) | Max DD | Stops tightened by cap |
|---|---|---|---|---|---|---|---|
| S1 control | **$0.7011** | $0.7939 | 1 / 0 | 42 | 38.1% (16/42) | 35.75% | 4 / 42 |
| S8 W80 wider stops | **$0.9646** | $1.0894 | 1 / 0 | 42 | 50.0% (21/42) | 33.42% | 42 / 42 |
| S9 TP1 at 1.0R | **$0.7301** | $0.8263 | 1 / 0 | 42 | 38.1% (16/42) | 30.76% | 4 / 42 |

Per-life detail (each strategy ran a single life; "total across lives" =
the life-1 final in every case):

| Strategy | Life 1 final | Life 1 trades / wins | Life 1 max DD | Life 1 end |
|---|---|---|---|---|
| S1 | $0.7011 | 42 / 16 | 35.75% | window_end |
| S8 | $0.9646 | 42 / 21 | 33.42% | window_end |
| S9 | $0.7301 | 42 / 16 | 30.76% | window_end |

Same-path decomposition of the net result (price PnL − fees + funding,
on the net equity path — this reconciles exactly; the GROSS column above
is a separate replay, see Methods):

| Strategy | Price PnL (gross $) | Fees | Funding | Net $ |
|---|---|---|---|---|
| S1 | −$0.1905 | −$0.1093 | +$0.0009 | −$0.2989 |
| S8 | +$0.0948 | −$0.1321 | +$0.0020 | −$0.0354 |
| S9 | −$0.1605 | −$0.1104 | +$0.0009 | −$0.2699 |

## 1x-vs-20x comparison (Phase 2 net vs Phase 4 20x net)

| Strategy | 1x net (Phase 2, 33 trades) | 20x net (42 trades) | Change |
|---|---|---|---|
| S1 control | $0.9839 | $0.7011 | −$0.2828 |
| S8 W80 | $0.9885 | $0.9646 | −$0.0239 |
| S9 TP1 1.0R | $0.9835 | $0.7301 | −$0.2534 |

Leverage scales the (negative) per-trade expectancy ~20x in equity terms:
each trade risks 10% margin × 20x = 2x equity of notional, so a −2.84%
SL that cost −0.28% of equity at 1x costs −5.68% at 20x, and the 0.15%
round-trip fee costs 0.30% of equity per trade instead of 0.015%.
S1/S9 lose ~$0.25–0.28; S8 loses only $0.024, for two identifiable
reasons (see § Per-strategy notes).

## Methods (as ordered)

- **Signals reused, not regenerated:** `signals_s1.json` (42 signals,
  entries at the 23:00 UTC bar close, 23:00 UTC = 06:00 WIB). The 3 live
  scan slots are applied as the per-day cap counted per WIB calendar day;
  re-deriving entries at slot times would have meant inventing new
  entries, contradicting the reuse order. Max 3 signals on any WIB day,
  so the 4/day cap skipped **0** signals in all three strategies.
  One-per-coin skipped 0; $1-notional minimum skipped 0.
- **Sizing:** margin = 10% of current equity at entry; notional = 20 ×
  margin ($2.00 on $1 equity). $1 notional minimum needs equity ≥ $0.50.
- **SL cap:** SL = min(natural SL, 0.8 × exact liq distance) per coin and
  side, from `liquidation.py` (Binance tier-1 MMR, 2026-11-27 snapshot).
  TPs derive from the tightened SL exactly as Phase 2 (TP1 mult×R,
  TP2 2.5R, TP3 max(exp_move, 2.5R)). Ladder 40% / 35% / 25%, SL-first
  tie rule on 1h bars, 24h time-stop — `bakeoff.exit_ladder` logic.
- **Lives (CORRECTED threshold):** a life ends when equity < **$0.50**.
  The original brief's $0.0515 is wrong: $0.05 is the *margin* for a $1
  notional at 20x ($1/20), not the equity threshold — notional = 2 ×
  equity, so below $0.50 equity no position can open at all and a life
  would stall forever instead of ending. Standardised across all Phase 4
  workers (S10 caught it). **Counterfactual (one line, as ordered):**
  with the literal $0.0515 threshold every strategy is identical —
  S1 $0.7011, S8 $0.9646, S9 $0.7301, 1 life, 0 burned — because minimum
  equity never fell below $0.50 in any strategy (minima: S1 $0.6891,
  S8 $0.9304, S9 $0.7255), so the correction never bit.
- **Liquidation:** gap-only rule. SL is always closer than liquidation,
  so a candle reaching liquidation passes the SL first and the SL fills.
  Liquidation occurs only if a candle OPENS beyond the liquidation
  price; then the remaining margin is lost in full (+ funding accrued).
  **0 gap liquidations** in 126 traded positions. A liquidated leg's
  loss is −5.00% of notional per unit fraction (margin = notional/20),
  not the price move to the liquidation price.
- **Funding:** Gate `funding_24coins.csv`, 2026-06-01 → 2026-11-27 only
  (180-day wall: 1 Jul 2025 → 31 May 2026 is funding-neutral by
  necessity). Charged on notional at each settlement while open (long
  pays when rate positive); timestamps floored to the hour/grid; 4h
  coins (TAO/RENDER/IMX/STRK/POLYX) 6x/day, rest 3x/day. Only **6 of
  42 trades** fall in the funded window (FIL 2026-06-27, RENDER +
  TAO 2026-07-11, INJ 2026-07-16, FET 2026-10-22, THETA 2026-11-02) —
  and all six are SHORTS, so funding is a small receipt, not a cost:
  +$0.0009 (S1/S9) to +$0.0020 (S8) across the whole run. Funding is
  immaterial to every result here (≤ 0.2 cents on the dollar).
- **Costs:** 0.15% round-trip on notional, pro-rata per filled leg.
  A liquidated fraction pays no taker fee (no fill occurs).
- **Gross:** a separate replay with fee = 0 and funding off, same fills,
  sizes recomputed on the gross equity path (Phase 2 convention) — so
  gross final is NOT net + fees on the same path; the same-path
  decomposition table above is the exact reconciliation.
- **Drawdown:** daily equity curve, 23:00 UTC snapshots, chronological
  peak-to-trough per life. S1 peak $1.0726 (2025-12-01) → trough
  $0.6891 (2026-07-17); S8 peak $1.4153 (2025-12-15) → trough
  2026-07-17; S9 peak $1.0478 (2025-12-01) → trough $0.7255
  (2026-04-29).

## Per-strategy notes

- **S1 control.** 42 trades (the 9 Phase 2 skipped trades are in:
  they net +$0.0073 combined, 4 wins — not the story). The story is
  leverage on a negative-expectancy base: gross −$0.1905, fees
  −$0.1093. Four stops tightened, all on 1.00%-MMR coins where the
  natural SL (3.19–3.82%) exceeded the 3.1683% short cap: FET
  2025-07-04 (3.677% → 3.1683%), IMX 2025-07-04 (3.821% →
  3.1683%), FET 2025-12-05 (3.477% → 3.1683%), IMX 2025-12-25
  (3.193% → 3.1683%). Tightening changed almost nothing here — three
  of the four never touched the stop (TIME_STOP outcomes identical to
  Phase 2); only IMX 2025-12-25 took the capped SL (−3.1683% vs
  −3.1933% natural).
- **S8 W80.** Every single W80 stop (3.18–8.56%) exceeds its coin's
  cap (2.76–3.69%), so **42/42 tightened** — at 20x, S8 is not a
  "wider stops" strategy at all; it is S1 with stops pinned to ~3.2%
  (and TPs derived from the pinned R). That pinning is why it survives
  leverage best: its 1x W80 SL losses of −5.7% to −7.0% of notional
  become −3.17% capped losses, and the 9 extra trades it gains over
  Phase 2 net +$0.1428 (6 wins, incl. FIL 2025-11-30 TP3 +$0.1154 and
  POLYX 2025-11-30 TP3 +$0.0949). Gross +$0.0948 on the net path
  ($1.0894 in the gross replay) is the only positive gross in the
  family — but the fee bill is the largest ($0.1321, because equity
  stays near $1 so notionals stay near $2/trade), and fees alone erase
  the gross edge.
- **S9 TP1 1.0R.** Same 4 tightened stops as S1; otherwise the same
  story as the control, slightly worse on fees ($0.1104) and gross
  (−$0.1605). The earlier TP1 (e.g. TAO 2026-07-11: TP1 hit, then SL
  on the remainder, net −0.27% of notional) does not rescue the
  expectancy at 20x any more than it did at 1x.

## Verification

1. **Plain-ladder reproduction (before any leverage):** the exit code
   reproduces Phase 2 `pnl_gross` to max 0.000005 pp over all 42 S1
   signals (vs `signals_s1.json`), and to max 0.000052 pp over the 33
   traded signals for S8 (vs `trades_s8_w80.csv`) and S9 (vs
   `trades_s9_tp1_1r.csv`). The 0.000052 is CSV 4-decimal rounding.
2. **Accounting identity:** per life, Σ(trade net $) equals the cash
   change to <1e-9 (unrounded values; the CSV-rounded sum differs by
   ~2e-6 over 42 trades, inside 4 decimals). Asserted in code, all
   runs, all lives, net and gross.
3. **Max DD independently recomputed** from the saved equity curves
   (numpy peak-to-trough): 35.75% / 33.42% / 30.76% — matches the
   reported values exactly.
4. **Hand checks:** S1 FIL 2025-07-01 SHORT — SL 2.23862, liq
   2.289208 (= 2.202×1.05/1.01), pnl −1.663% × $2.00 notional =
   −$0.03326, fee $0.003 → net −$0.03626, matches the CSV
   (−$0.036261). S8 FIL 2025-07-01 — capped SL 3.1683%, TP1/TP2/TP3
   2.09735/2.02758/2.02758, net −$0.066366, matches. S9 TAO
   2026-07-11 TP1+SL: 40% × +1.3267% + 60% × −1.3267% = −0.2653%,
   matches.
5. `liquidation.py` self-test passes (run at script start).

## Limitations (carried from the shared order)

- MMR is a 2026-11-27 snapshot applied to the whole window; Binance
  changes tiers by announcement (AXS changed Mar 2025 → Nov 2026).
- Funding covers only the last ~35% of the window; Jul 2025–May 2026
  is funding-neutral by necessity (Gate 180-day wall), not by choice.
  Only 6 trades are affected and funding there is ≤ $0.002 total, so
  this cannot change any conclusion.
- Binance MMR for liquidation, Gate funding (mixed venues, per order).
  On Gate's own schedule the distances would differ (e.g. POLYX
  ~1.0% instead of 3.6% at 20x) — no POLYX trade liquidated here, and
  no trade liquidated at all, so the venue split is untested by this
  run rather than load-bearing.
- Liquidation is computed on 1h candles with mark ≈ close; intrabar
  mark excursions beyond liquidation are unobservable (same caveat as
  Phase 2's stop race).
- Entries are the reused daily-grid signals (23:00 UTC); the 3 live
  scan slots enter only as the WIB-day 4/day cap, which never bound.

## Files (in `~/workspace/gate-scanner/research/phase4/scanner-family/`)

- `phase4_scanner_family.py` — the simulator (leverage, cap, funding,
  gap-liquidation, lives, gross replay, counterfactual)
- `results.json` — full per-strategy results (lives, counters, gross
  run, $0.0515 counterfactual)
- `trades_s1_20x_20x_net.csv`, `trades_s8_20x_20x_net.csv`,
  `trades_s9_20x_20x_net.csv` — every trade (entry, SL natural/cap/
  used, liq price, TPs, margin, notional, fees, funding, outcome, legs)
- `trades_s1_20x_20x_gross.csv`, `trades_s8_20x_20x_gross.csv`,
  `trades_s9_20x_20x_gross.csv` — the fee/funding-free replay trades
- `equity_s1_20x_20x_net.csv`, `equity_s8_20x_20x_net.csv`,
  `equity_s9_20x_20x_net.csv` — daily equity curves (23:00 UTC)
- `equity_*_20x_gross.csv` — gross-replay curves

## Bottom line

At 20x, the scanner family loses more, not less: S1 $0.98 → $0.70,
S9 $0.98 → $0.73. S8's $0.96 is the least-bad, and its relative
resilience is an artefact of the SL cap (which forcibly tightens every
W80 stop to ~3.2%) plus the 9 extra trades the 4/day cap admits — not
evidence that wider stops work at leverage. The only gross-positive
result (S8, $1.0894) still nets $0.9646 after fees. Nothing here
supports wiring leverage into the scanner.
