# Phase 4 — S2 (COT trio) + S3 (OKX OI) — leveraged backtest — 2026-11-27

**Paper trade only. No real money, no scanner changes.** Worker: market-data (S2, S3).
Code: `phase4_s2_s3.py`; log: `phase4_s2_s3.log`; results: `results_s2_s3.json`;
trades: `trades_s2_cot_trio.csv`, `trades_s3_okx_oi.csv`;
equity curves: `equity_s2_cot_trio.csv`, `equity_s3_okx_oi.csv`.
Counterfactual (non-operative) files carry the `_cf00515` suffix.

## Rules as applied (correction included)

- Window 1 Jul 2025 → 25 Nov 2026, 24 coins, $1.00 start per strategy per life.
- Fixed 20x isolated; margin = 10% of equity; notional = 20 × margin; $1 notional
  minimum (needs equity ≥ $0.50). Up to 4 new positions per WIB calendar day,
  one per coin, no other concurrent cap. Entries at the first live scan slot
  after each daily signal is known (00:00 UTC): 13:15 WIB = 06:15 UTC; entry
  price = close of the last fully-closed 1h bar before the slot (05:00 bar,
  close 06:00 UTC). Signals are the Phase 2 signals exactly (see below) —
  the slot fill is a fill delay, not signal lookahead.
- SL cap: stop = min(natural SL, 0.8 × liquidation distance), exact Binance
  formula from `liquidation.py` (per-coin MMR). S2 had no stop in Phase 2, so
  its Phase 4 stop IS the cap on every trade. S3 TPs derive from the
  (possibly tightened) SL exactly as Phase 2 (TP1 1.5R 40%, TP2 2.5R 35%,
  TP3 max(exp, 2.5R) 25%, time-stop remainder at the 24h close).
- Exits replayed on 1h bars, per bar in order: (1) gap liquidation — bar OPENS
  beyond the liquidation price → full remaining margin lost; (2) SL fill;
  (3) TP legs (S3, SL-first tie rule as Phase 2). Liquidation occurred
  **0 times** in either strategy: every adverse excursion passed the SL first.
- Costs: 0.15% round-trip on notional, per closed leg. Funding: Gate
  `funding_24coins.csv`, charged on notional at each settlement while open
  (long pays when the rate is positive), timestamps floored to the settlement
  grid. 1 Jul 2025 → 31 May 2026 is funding-neutral by necessity (180-day
  wall — no Gate funding fetchable before 2026-06-01).
- **Life-end threshold: equity < $0.50** (correction standardised across Phase 4
  workers). $0.05 is the *margin* for a $1 notional position ($1/20), not the
  equity threshold: 10% × 20x = 2 × equity, so below $0.50 no position can
  open at all. 3 lives per strategy; balance resets to $1.00; if all 3 burn,
  the strategy stops.
- **$0.0515 counterfactual (one line, as requested):** with the original
  brief's literal $0.0515 threshold, S2 would have stranded after 20 trades
  at $0.4836 with 2,821 zombie skips (alive but unable to open — exactly the
  stall the correction was made to prevent) and never reached lives 2–3;
  S3 is unchanged ($1.1031, 58 trades). Full numbers in
  `results_s2_s3_cf00515.json`.

## Signal fidelity (Phase 2 exact — verified)

- S2 regenerated: **2,872 signals** (Phase 2: 2,872), pooled LogReg, monthly
  expanding refits, p ≥ 0.60 long / ≤ 0.40 short.
- S3 regenerated: **61 signals** (Phase 2: 61 = 32 traded + 29 skipped),
  fit n = 288, coef +0.488 (Phase 2: +0.488), same fit/trade windows.
- All 2,872 + 61 signals got a slot entry (0 dropped for missing bars).
- Accounting identity verified per life: Σ(trade net $) == final capital −
  $1.00, residual 0.0 to 4dp, every life, both strategies.

## S2 — COT trio — 20x: all 3 lives burned in the first 132 days

| Life | Final capital (net) | Trades | Win rate | Max DD | Gross | Fees | Funding |
|---|---|---|---|---|---|---|---|
| 1 (1–9 Jul 2025) | **$0.4836** — burned | 20 | 25.0% | 52.9% | −$0.469 | $0.047 | $0.000 |
| 2 (9–29 Jul 2025) | **$0.4722** — burned | 49 | 30.6% | 64.1% | −$0.402 | $0.126 | $0.000 |
| 3 (29 Jul–9 Nov 2025) | **$0.4528** — burned | 148 | 40.5% | 82.3% | +$0.066 | $0.613 | $0.000 |
| **Total** | **$1.4086** (of $3.00 deployed) | **217** | **36.9%** | **82.3%** | −$0.805 | $0.787 | $0.000 |

- Trading **stopped 9 Nov 2025** (all lives burned); the remaining ~12 months
  of signals were never evaluated: 217 taken, 421 skipped on the 4/day cap,
  2,234 never reached. Life 3 peaked at **$2.5618 on 14 Oct 2025** before
  collapsing to $0.4528 — 20x turns the trio's edge decay into a
  gambler's-ruin ride in both directions (life 1 peaked $1.0746 on 2 Jul,
  life 2 peaked $1.3366 on 13 Jul).
- Stops: **217/217 tightened by the cap** (stop = cap on every trade, by
  definition — Phase 2 had no stop). SL exits 97 (mean net −$0.089/trade),
  24h-close exits 120 (mean net +$0.059). Liquidations 0.
- Funding $0.000 is legitimate, not a bug: **no S2 trade occurred in the
  funded window** — all 217 trades are Jul–Nov 2025, before Gate funding
  starts (2026-06-01). The whole S2 run is funding-neutral by necessity.
- **1x vs 20x:** Phase 2 (1x) $0.8236 net, 277 trades, 54.9% win, max DD
  21.7%, traded over the full 17 months. Phase 4 (20x) ≈ $0.47 per life,
  217 trades, 36.9% win, max DD up to 82.3%, dead by Nov 2025. Leverage did
  not just scale the 1x result — it changed the trade set (lives burned
  early, 4/day cap instead of 1-concurrent ladder, capped stops instead of
  uncapped close-holds) and converted a slow −18% bleed into three fast
  −52% ruin events.
- **Phase 3 verdict (flagged, as ordered):** the COT trio does NOT validate
  on fresh data (frozen-model holdout AUC 0.496, −26.3%). This 20x run was
  executed faithfully anyway for the leverage comparison; the strategy
  itself is closed.

## S3 — OKX OI-change — 20x: the only strategy above $1, on a broken feature

| | Final capital (net) | Trades | Win rate | Max DD | Gross | Fees | Funding |
|---|---|---|---|---|---|---|---|
| Life 1 (only) | **$1.1031** — not burned | 58 | 43.1% | 36.0% | +$0.291 | $0.183 | $0.0044 paid |

- 61 signals, 58 taken, 3 skipped on the 4/day cap. Entries 7 Oct → 24 Nov
  2026; by coin PEPE 24, ETH 11, LINK 7, BNB 7, BTC 6, SOL 3. No life
  burned; one life, $1.1031 at window end.
- Exits: SL 28 (mean net −$0.056), TP3 12 (+$0.076), TIME_STOP 12 (+$0.024),
  TP1+TIME 6 (+$0.076). Stops tightened by the cap on **23/58** trades;
  natural SLs on the rest ran 0.70–3.69% (median 2.86%).
  Liquidations 0. Funding $0.0044 paid across 57/58 trades (PEPE $0.0015,
  ETH $0.0010, LINK $0.0010, BTC $0.0007, BNB $0.0003, SOL −$0.0001 i.e.
  received) — small, as expected at ~$2 notionals and ~1e-4 rates.
- **1x vs 20x:** Phase 2 (1x) $0.9957 net, 32 trades, 46.9% win, max DD
  3.2%. Phase 4 (20x) $1.1031 net, 58 trades, 43.1% win, max DD 36.0%.
  The 20x number is NOT a clean leverage multiple of the 1x number: the
  trade sets differ (58 vs 32 trades — Phase 2's 1-concurrent ladder skipped
  29 signals, Phase 4's 4/day cap only 3), fills differ (06:00 UTC slot vs
  23:00 bar), and 23 stops were tightened to the cap. The +$0.107 net is
  gross +$0.291 on a 7-week, 58-trade sample — the same sample size the
  Phase 2 report called "a coin flip that landed $0.004 below breakeven".
- **Phase 3 verdict (flagged PROMINENTLY, as ordered):** the 0.627 AUC was a
  **16-hour lookahead artefact in OKX's 1D bar timestamps**; leakage-free
  AUC is 0.527 on OKX and 0.472 on 1,144 days of Gate OI. S3's 20x result
  inherits a known-broken feature. The leverage comparison is valid as a
  leverage test; the strategy itself is closed. Do not read $1.1031 as
  evidence the feature works.

## Bugs caught by sanity checks before delivery (fixed run only)

Three bugs were found in my own first run by checking the numbers against
Phase 2 (win rates ~1%, funding exactly 0.0) and fixed before delivering;
the numbers above are from the corrected re-run. The first (bad) run's
files were deleted, not shipped.

1. **Stop units (critical):** `sl_cap()` returns a fraction (0.032–0.037)
   but every downstream use treats `sl_dist` as a percent. The first run
   used the raw fraction as a percent → stops 0.03% away → 99% SL hits.
   Fixed: `cap = sl_cap(liq_d) * 100`.
2. **Entry-bar lookahead:** first run used the 06:00 bar (closes 07:00) for
   a 06:15 slot — its close is 45 min after the slot. Fixed: last fully
   closed bar (05:00, close 06:00 UTC).
3. **Funding timestamps (critical):** venv pandas 3.1.1 reads the funding
   CSV as datetime64[us], so `.astype(int64) // 10**6` yields seconds, and
   every settlement lookup missed → funding silently 0.0. Fixed by casting
   to `datetime64[ms]` first. Separately, Gate's raw timestamps jitter
   0–8s past the settlement, so they are floored to the settlement grid
   (8h, or 4h for TAO/RENDER/IMX/STRK/POLYX) per the brief.

## Caveats for the coordinator

- Daily equity curves are UTC-midnight snapshots (cash + open margins +
  unrealised at the last closed bar). A life's final capital can sit below
  its curve's last snapshot (e.g. S2 life 1: curve ends $0.5063 on 9 Jul,
  final $0.4836) because the life burned mid-day after its last positions
  settled. Life 3's curve carries one trailing point dated 2026-11-27 —
  that is the window-end cash marker, not a year of trading (trading
  stopped Nov 2025).
- Max DD is per life on its own daily curve (peak $1.00 start included).
  S2 life 3's 82.3% DD is peak $2.5618 (14 Oct 2025) → $0.4528.
- S2's "TIME_STOP" exits are 24h-close exits under the cap stop (the stop
  never fired on those bars). S3's reason labels are terminal-event labels:
  "TP1+TIME" means TP1 fired then the remainder time-stopped; "SL" after a
  TP leg means the remainder later stopped out.
- MMR is the 2026-11-27 Binance snapshot applied to the whole window
  (shared-module approximation, per `liquidation.py`).
- No trade in either strategy ever reached its liquidation price on an open;
  the gap-liquidation rule was implemented and never triggered.
