# Phase 4 — Pattern strategies (S4, S5, S6, S7) at fixed 20x isolated leverage — 2026-11-27

Paper trade only. No real money, no scanner changes.
Window 1 Jul 2025 → 25 Nov 2026, 24 coins, $1 start per life, 3 lives max.

## Headline

| Strategy | Phase 2 net (1x) | Phase 4 net (20x, total) | Lives used / burned | Trades | Win rate | Max DD | Stops tightened | Taken / skipped by 4/day cap |
|---|---|---|---|---|---|---|---|---|
| S4 channel fade | $0.9919 | **$1.2904** | 2 / 1 | 206 | 53.4% | 56.5% | 4 | 206 / 0 |
| S5 triple sweep | $0.9793 | **$2.1036** | 2 / 1 | 1,969 | 45.6% | 80.7% | 0 | 1,969 / 7,505 |
| S6 mom24 fade | $0.8938 | **$0.0000** | 3 / 3 | 453 | 37.5% | 52.8% | 0 | 453 / 468 |
| S7 downside rank | $0.8107 | **$0.0000** | 3 / 3 | 200 | 37.0% | 77.2% | 0 (stop IS the cap) | 200 / 100 |

Leverage amplifies; it does not create an edge. S5's thin gross edge
(+0.20% of notional per trade vs the 0.15% fee) compounds to $2.10 in its
surviving life — but through an 80.7% drawdown (peak $3.54 on 27 Nov 2025,
trough $0.68 on 2 Aug 2026). S4's small edge likewise survives in life 2
($1.29) after life 1 burned. S6 and S7, whose 1x expectancy was already
negative, burn all 3 lives: S6 by 1 Feb 2026, S7 by 20 Nov 2025. No
liquidations occurred in any strategy (0 gap-opens beyond a liq price).

## Per-life detail

"Counted final" is what the life contributes to the total: a burned life
counts $0.00 (its sub-$0.50 remainder is shown in parentheses).
Gross final = same trades with fee and funding removed (1 + Σ price PnL$).

### S4 channel fade — total net $1.2904 (Phase 2 1x: $0.9919)

| Life | Dates | Trades | Win | End equity | Counted | Max DD | Gross final |
|---|---|---|---|---|---|---|---|
| 1 (burned) | 2025-07-01 → 2026-03-22 | 119 | 48.7% | $0.4997 | $0.00 | 56.5% | $0.8218 |
| 2 | 2026-03-22 → 2026-11-25 | 87 | 59.8% | $1.2904 | $1.2904 | 13.9% | $1.5725 |

Life 1 peaked $1.1484 (1 Aug 2025) then bled for 7 months to the $0.50
burn. Life 2: 52 TP1 / 35 SL, mean price PnL +0.313% of notional per trade.
All 206 signals taken (breakouts are sparse; the 4/day cap never bound).

### S5 triple sweep — total net $2.1036 (Phase 2 1x: $0.9793)

| Life | Dates | Trades | Win | End equity | Counted | Max DD | Gross final |
|---|---|---|---|---|---|---|---|
| 1 (burned) | 2025-07-01 → 2025-09-09 | 274 | 40.5% | $0.4798 | $0.00 | 67.3% | $1.2331 |
| 2 | 2025-09-09 → 2026-11-25 | 1,695 | 46.4% | $2.1036 | $2.1036 | 80.7% | $10.8258 |

Life 2: 786 WIN / 838 LOSS / 71 TIMEOUT; mean price PnL +0.2012% of
notional per trade vs the 0.15% fee — the gross edge is real but only
+0.05pp/trade net of fee, and it took a $3.54 → $0.68 round trip to
collect it. The 4/day cap binds hard, as briefed: 7,505 signals skipped
by the cap, 320 by 1-per-coin, 7 by the $1-notional minimum. Ceiling check:
1,969 taken is under the ~2,068 naive 4/day × 517-day ceiling, as expected
once 1-per-coin and hold times are accounted for.

### S6 mom24 fade — total net $0.0000 (Phase 2 1x: $0.8938)

| Life | Dates | Trades | Win | End equity | Counted | Max DD | Gross final |
|---|---|---|---|---|---|---|---|
| 1 (burned) | 2025-07-01 → 2025-11-11 | 276 | 41.7% | $0.4801 | $0.00 | 52.0% | $1.0998 |
| 2 (burned) | 2025-11-11 → 2026-01-16 | 129 | 35.7% | $0.4980 | $0.00 | 52.8% | $0.7968 |
| 3 (burned) | 2026-01-16 → 2026-02-01 | 48 | 18.8% | $0.4930 | $0.00 | 50.7% | $0.6091 |

Taken 453 of 1,921 signals: 468 skipped by the cap, 38 by the
$1-notional minimum (MTM equity dipped under $0.50 while positions were
open), 962 skipped after the 3rd life burned on 1 Feb 2026 (strategy
stopped; 10 months of signals never traded). Taken outcomes: 282 LOSS /
170 WIN / 1 TIMEOUT — the race is lost far more often than won, and at
20x each −1% race loss is −2.3% of equity after fee.

### S7 downside rank — total net $0.0000 (Phase 2 1x: $0.8107)

| Life | Dates | Trades | Win | End equity | Counted | Max DD | Gross final |
|---|---|---|---|---|---|---|---|
| 1 (burned) | 2025-07-01 → 2025-08-12 | 59 | 39.0% | $0.4586 | $0.00 | 54.1% | $0.5898 |
| 2 (burned) | 2025-08-12 → 2025-10-12 | 61 | 39.3% | $0.4011 | $0.00 | 74.9% | $0.5784 |
| 3 (burned) | 2025-10-12 → 2025-11-20 | 80 | 33.8% | $0.4320 | $0.00 | 77.2% | $0.7245 |

Taken 200 of 1,004 signals: 100 skipped by the cap, 704 skipped after
the 3rd life burned on 20 Nov 2025. Of the 200 taken, 103 stopped out at
the cap and 97 exited at the 24h close. Win rate 37.0% vs Phase 2's 54.0%
— the cap stop converts many would-be close-wins into stop-outs (price
spikes 3.67% against the short, then falls by the close). Life 3 peaked
$1.8938 on 4 Nov 2025 and burned 16 days later: at 20x a short-bias
strategy can give back +89% in a fortnight. All three lives burned before
Jun 2026, so S7 paid no funding at all.

## Rules as implemented

- **Life-end threshold: equity < $0.50** (corrected brief). Margin is 10%
  of equity, notional = 20 × margin = 2 × equity, so a $1-notional position
  needs equity ≥ $0.50. The $0.05 figure is the margin for $1 notional,
  not the equity threshold. A life ends at the first moment with no
  positions open and settled equity < $0.50 (checked after every
  settlement and at every midnight snapshot); the balance resets to $1.00.
  A $0.0515-literal counterfactual was run (see below).
- **Sizing:** margin = 10% of MTM equity at signal time; notional =
  20 × margin. $1 notional minimum (needs equity ≥ $0.50 to open).
  If MTM equity < $0.50 while positions are open, the signal is skipped
  as min-notional (S5: 7, S6: 38, S4/S7: 0).
- **4/day cap:** max 4 new positions per UTC calendar day, across all
  signals. Earliest 4 by signal time; ties: largest strength first, then
  coin order in the COINS list, then LONG before SHORT. One open position
  per coin. Day counts persist across a life reset within the same day.
- **SL cap:** SL distance = min(natural SL, 0.8 × liq distance), exact
  Binance formula from `liquidation.py` (per-coin tier-1 MMR). TPs derive
  from the tightened SL exactly as in Phase 2.
  - S4: 4 of 206 signals tightened — AAVE LONG 7.64%→3.23% (10 Oct 2025),
    ARB LONG 3.58%→3.54% (5 Feb 2026), TAO LONG 3.69%→3.23% (13 Mar 2026),
    INJ SHORT 4.91%→3.17% (11 Jun 2026). All 4 were taken.
  - S5/S6: race bound −1% IS the stop; the liq cap (2.76–3.69%) is wider,
    so no tightening applies (0 tightened).
  - S7 (Phase 2 had NO stop — stated adaptation): stop IS the cap,
    0.8 × liq distance for shorts (3.67% BTC/ETH down to 2.76% POLYX);
    exit at the stop if hit before the 24h close, else exit at close.
- **Liquidation:** ONLY on a gap — a candle whose OPEN is beyond the liq
  price liquidates (full margin lost = −5% of notional, + 0.15% fee, +
  funding accrued). A candle merely reaching liq intrabar must pass the
  SL first, so the SL fills. **0 liquidations in all four strategies**
  (also 0 in the full signal sets, not just taken trades), so the
  fee-on-liquidation choice never affected a number.
- **Funding:** Gate `funding_24coins.csv`, settlements in
  [entry_ts, exit_ts), long pays when rate positive; 4h coins TAO,
  RENDER, IMX, STRK, POLYX. 1 Jul 2025 → 31 May 2026 is funding-neutral
  by necessity (Gate 180-day wall). Funded trades: S4 24 (paid $0.0024,
  received $0.0018, net +$0.0005), S5 304 (paid $0.0337, received
  $0.0271, net +$0.0067). S6/S7: 0 funded trades — all lives burned
  before the funding window opens (Feb 2026 / Nov 2025), so their $0.00
  funding is correct, not missing data. Funding is immaterial throughout
  (largest net effect: $0.0067 on S5) because holds are ≤24h and long/short
  funding largely cancels.
- **Costs:** 0.15% round-trip per trade on notional, charged on every
  closed trade. Total fees: S4 $0.6036, S5 $9.4688, S6 $1.0345, S7 $0.6010.
- **Entry times:** the Phase 2 signal times (S4 breakout-bar close, S5
  sweep-bar close, S6/S7 midnight UTC); the 4/day cap is applied per UTC
  calendar day. No re-bucketing to the 04:15/13:15/21:00 WIB scan slots —
  that would have rewritten the strategies' entry logic, which the brief
  forbids reusing.
- **Max DD:** on the daily equity curve (midnight snapshots, open
  positions marked at the 23:00 bar close), per life; the table reports
  the worst life.

## $0.0515-literal counterfactual (one line per strategy)

With the original (wrong) $0.0515 threshold, every strategy stalls
forever just below $0.50 — equity in ($0.0515, $0.50) can neither open a
$1-notional position (needs equity ≥ $0.50) nor end the life:

| Strategy | $0.0515 counterfactual final | Lives / burned | Taken |
|---|---|---|---|
| S4 | $0.4997 (stalled from 22 Mar 2026) | 1 / 0 | 119 |
| S5 | $0.4798 (stalled from 9 Sep 2025) | 1 / 0 | 274 |
| S6 | $0.4801 (stalled from 11 Nov 2025) | 1 / 0 | 276 |
| S7 | $0.4586 (stalled from 12 Aug 2025) | 1 / 0 | 59 |

This is exactly the stall the correction described, and it confirms the
$0.50 threshold is the operative one: under $0.0515 all four strategies
would have stopped trading months before the window ended, with no life
ever burning.

## Validation

- Signal counts reproduce Phase 2 exactly: S4 206/206, S5 9,801/9,801,
  S6 1,921/1,921, S7 1,004/1,004 (same detectors, cutoffs, refits, triples).
- Replay check (Phase 4 gap-aware replay vs a literal copy of the Phase 2
  replay on the same signals): S5 0 mismatches, S6 0 mismatches, S4 4
  mismatches — all 4 are the capped trades, S7 476 mismatches — all are
  SL_CAP stop-outs (103 taken) or LIQ (0). No unexplained mismatch.
- Accounting identity verified per life to 4 decimals (all diffs 0.000000):
  end equity = $1 + Σ(price PnL$ − fee$ − funding$).
- One bug caught and fixed mid-run: the first run's funding loader used
  `.astype("int64")` on the funding timestamps, which in this pandas
  version returns microseconds, silently shifting every funding stamp
  1000× and zeroing every funding join (funded_trades = 0). Caught by the
  funded-trades check, fixed to an explicit epoch-seconds conversion,
  verified on a known 24h BTC hold (3 settlements, +0.0161%), and the
  whole run redone. The numbers above are from the fixed run.

## Limitations (same as Phase 2, plus Phase 4's)

- Mark price ≈ close; intrabar excursions beyond SL/liq are unobservable
  on 1h/15m candles (same caveat as Phase 2). The gap-liquidation rule
  only sees opens.
- Binance MMR is a 2026-11-27 snapshot applied to the whole window;
  funding is Gate's (mixed venues, per the Phase 4 order). On Gate's own
  schedule POLYX would liquidate at ~1.0% adverse, not 3.6%.
- Funding covers only Jun–Nov 2026; Jul 2025–May 2026 is funding-neutral
  by necessity.
- S5's life-2 $2.10 is a single 1,695-trade path through an 80.7%
  drawdown on a 4/day earliest-first subset that differs from Phase 2's
  ladder subset; it is not a claim that the edge is robust — life 1 of
  the same strategy burned.
- Totals count burned lives as $0.00; capital actually deployed was $2
  per strategy for S4/S5 (2 lives) and $3 for S6/S7 (3 lives).

## Files

- Code: `phase4_pattern.py` (imports `liquidation.py`; reuses
  `strategy-bakeoff/bakeoff.py` data/features and `bakeoff_run.py` signal
  logic; run log `phase4_pattern.log`)
- `results.json` (per-strategy summaries incl. per-life detail and the
  $0.0515 counterfactual), `validation.json`
- Trade CSVs (every trade: entry, SL, liq price, TPs, fees, funding paid,
  outcome): `trades_<strategy>.csv` plus `trades_<strategy>_life<N>.csv`
- Daily equity curves: `equity_<strategy>.csv` (date, equity_usd, life)
