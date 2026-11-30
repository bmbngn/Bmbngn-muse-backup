# Worker 4 — Backtest: downside-bounce long (blank-slate)

**Design frozen first:** the strategy in `design.md` was written BEFORE any
backtest ran, from the three worker reports only. This file reports the single
run of that frozen design. No rule was changed after seeing results. The only
post-design code changes were bug/diagnostic fixes that did not change trading
behaviour (kill-switch check restricted to trade closes per the design, window
truncated to the specified 25 Nov 2026 end, signal-accounting counters added —
headline numbers were identical across all runs: final $13.3657, 902 trades,
55.43% win rate, every time).

**Window:** 1 Sep 2024 00:00 → 25 Nov 2026 23:45 UTC (78,336 15m bars/coin).
**Start:** $10.00. **Fees:** 0.15% round-trip. **Leverage:** 1×.

## Strategy (from the frozen design)

Long only, 15m bars. Enter at the close of bar `t` when
`close(t)/close(t−4) − 1 ≤ −5%`. Exit at the close of bar `t+4` (time-stop),
or earlier if a bar's low touches entry × 0.95 (stop-loss, filled at the stop
price). No target. Risk 0.5% of equity per trade → notional 10% of equity,
floored at the coin's Gate minimum notional; skip if the 5% stop on the
minimum notional would risk > 2% of equity. Max 5 open positions (signals
taken alphabetically when slots are scarce). No re-entry while holding a coin.
Kill-switch: equity ≤ $5.00 at a trade close → liquidate everything, halt.
Universe (18 coins, structural minimum-notional criterion only): BNB, TAO,
RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR,
THETA, AAVE, INJ. Excluded: BTC, LINK, UNI (minimum notional too large) and
ETH, PEPE, SOL (minimum unknown).

## Results — full window

| Metric | Value |
|---|---|
| Final capital | **$13.3657** (+33.66%) |
| Max drawdown | **−7.02%** (min equity $9.44, max $13.42) |
| Trades | **902** |
| Wins (net pnl > 0) | 500 → **win rate 55.43%** |
| Stop exits | 93 (10.3%) |
| Time-stop exits | 809 (89.7%) |
| Kill-switch exits | 0 |
| Kill-switch fired? | **No** |
| Total fees paid | $1.6522 |
| Avg pnl / trade | +$0.00373 |
| Avg return / trade (on notional) | **+0.3155%** (median +0.39%) |
| Gross profit / gross loss | +$14.31 / −$10.95 |
| Best / worst trade (on notional) | +40.56% / −5.15% |
| Stop trades mean return | −5.15% (stop + fees, by construction) |
| Time-stop trades mean return | +0.94% |

Signal accounting (full window): 2,368 raw signals → 902 traded, 630 skipped
(coin already held), 382 skipped (at 5-position cap at bar start), 454
skipped (cap filled mid-bar, alphabetical order). All 2,368 accounted for;
0 unaccounted. No trade was skipped by the risk valve or for cash.

## Results — second half only (fresh $10 start, 1 Jul 2025 → 25 Nov 2026)

| Metric | Value |
|---|---|
| Final capital | **$12.4754** (+24.75%) |
| Max drawdown | **−6.99%** |
| Trades | **547** |
| Wins | 308 → **win rate 56.31%** |
| Stop exits | 60 (11.0%) |
| Time-stop exits | 487 (89.0%) |
| Kill-switch fired? | **No** |
| Total fees paid | $1.0057 |
| Avg return / trade (on notional) | **+0.4193%** |
| Avg pnl / trade | +$0.00453 |

Signal accounting (second half): 1,320 raw signals → 547 traded, 400 held,
158 cap, 215 mid-loop cap. All accounted for.

## Controls (buy-and-hold, $10 start, gross of fees — one round trip only)

| Control | Full window (Sep 2024–Nov 2026) | Second half (Jul 2025–Nov 2026) |
|---|---|---|
| Buy-and-hold BTC | $10.2405 (+2.41%) | $5.6326 (−43.67%) |
| Buy-and-hold equal-weight 24 coins | $4.7079 (−52.92%) | $4.3186 (−56.81%) |
| **Strategy** | **$13.3657 (+33.66%)** | **$12.4754 (+24.75%)** |

Equal-weight per-coin final values (full window, $0.4167 each): BTC $0.4267,
ETH $0.2804, BNB $0.4334, PEPE $0.1906, SOL $0.2167, LINK $0.3427,
TAO $0.2692, RENDER $0.1078, FET $0.0400, AXS $0.0560, SAND $0.0538,
IMX $0.0282, ARB $0.0917, OP $0.0203, STRK $0.0363, PENDLE $0.1624,
QNT $0.9671, POLYX $0.0502, FIL $0.0638, AR $0.0441, THETA $0.0449,
UNI $0.3324, AAVE $0.3060, INJ $0.1431. Only QNT ends above its starting
allocation by a wide margin; the strategy beat both controls in both windows.

## Per-coin breakdown (full window, net of fees)

| Coin | Trades | Mean return / trade (on notional) |
|---|---|---|
| BNB | 9 | +1.46% |
| AR | 93 | +1.02% |
| THETA | 20 | +1.01% |
| STRK | 94 | +0.80% |
| AAVE | 50 | +0.77% |
| FET | 66 | +0.62% |
| ARB | 77 | +0.48% |
| TAO | 37 | +0.32% |
| FIL | 63 | +0.18% |
| OP | 37 | +0.10% |
| RENDER | 38 | +0.09% |
| QNT | 38 | −0.09% |
| POLYX | 41 | −0.10% |
| SAND | 35 | −0.10% |
| AXS | 81 | −0.17% |
| PENDLE | 34 | −0.22% |
| INJ | 46 | −0.35% |
| IMX | 43 | −0.43% |

11 of 18 coins positive, 7 negative; no coin dominates. (Per-coin figures
are descriptive only — coins were NOT selected on them.)

## Pre-registered expectations vs actual

| Pre-registered (design.md §6) | Actual | Verdict |
|---|---|---|
| Final capital $12–$30, central ~$19 | **$13.37** | Inside range, near the low end |
| Second-half final $11–$20, central ~$14–15 | **$12.48** | Inside range, below central |
| Win rate 50–58% | **55.43%** (56.31% 2H) | Inside |
| Max drawdown < 30% | **−7.02%** (−6.99% 2H) | Inside, comfortably |
| Kill-switch: not expected to fire | Did not fire | As expected |
| Avg net/trade ≈ +0.32% on notional | **+0.3155%** | Almost exactly as predicted |
| Trades ≈ 1,900–2,200 | **902** | **Far below** — see note |

**Why the trade count missed:** the design assumed no-re-entry skips and the
5-position cap would trim ~2,368 raw signals to ~1,900–2,200. In fact 1,466
signals (62%) were skipped — signals cluster violently in crash hours, when
many coins print −5% simultaneously and only 5 slots exist, and the coins
that just dropped keep printing fresh −5% 4-bar moves while held. The
per-trade edge survived almost exactly as predicted (+0.32% vs +0.3155%),
but it compounded over half as many trades as expected, which is why final
capital sits at the low end of the pre-registered range instead of near the
centre. This is a capacity/clustering fact about the rule, not a failure of
the edge — and it is also why the nominal trade count overstates the number
of independent bets.

## Which number should be believed?

**Neither number is out-of-sample proof.** Both runs use the same window
(Sep 2024 → Nov 2026) in which the rule itself was found — the −5% / 4-bar
parameters were chosen from worker 2's analysis of this exact data. This
backtest is a **consistency check**: it shows the reported gross edge
(+0.52%/trade hold-to-horizon) survives real exits, a −5% stop, 0.15% fees,
exchange minimums, and a 5-position concurrency cap, on this window.

Of the two, **believe the second-half number ($12.48, +24.75%) more** — it is
the more conservative figure, it covers the most recent 17 months, and the
rule's hit rate was stable across worker 2's own H1/H2 split (60.6%/60.5%),
so the second half is the closest thing to a forward test available here.
But even it is an upper bound on what a true out-of-sample run would show,
because the parameters were selected using data that includes Jul 2025–Nov
2026. A genuine verdict needs fresh data (coins or a period the rule was
never fitted on). Until then: the edge is consistent, not proven.

## Limitations (optimistic biases in this backtest)

- **Stops fill exactly at the stop price.** Worker 3 warns a stop gaps
  through on −10% to −30% bars. Worst realised trade was exactly −5.15%
  (stop + fees); real stop-outs on crash continuations would lose more.
  93 stop-outs × any gap slippage would eat directly into the +$3.37 profit.
- **Spot klines proxy for perps.** Funding is not modelled (holds are 1h, so
  at most one funding settlement per trade — small, but unmodelled).
- **Entry at the bar close** assumes a fill at the close price; no
  spread/slippage beyond the 0.15% fee.
- **Alphabetical tie-break** for the 5-position cap is arbitrary; a
  different tie-break (e.g. largest drop first) would give a different
  result. Sensitivity was NOT tested — the design was frozen and run once.
- **Clustering:** the 902 trades are not 902 independent bets. Signals
  arrive in correlated crash clusters (mean pairwise coin correlation 0.66),
  so the effective sample size is much smaller and the true uncertainty
  around +33.66% is wide.
- **Data quirk:** the files carry one extra day (26 Nov 2026, 78,432 bars);
  the run was truncated to the specified window end, 25 Nov 2026 23:45
  (78,336 bars). Timestamps normalised ms/µs as in workers 1–3; all 24
  coins verified aligned with no gaps.

## Files

- `design.md` — frozen design (written before the backtest)
- `worker4_backtest.py` — engine (single run, frozen rules)
- `worker4-backtest-results.json` — full numbers
- `worker4-trades-full.csv` — all 902 trades
- `worker4-trades-second-half.csv` — all 547 second-half trades
- `worker4-equity-full.csv` — per-bar mark-to-market equity, full window
- `worker4-equity-second-half.csv` — per-bar equity, second half
- `worker4-run-log.txt` — run log (data load, raw signal counts)
