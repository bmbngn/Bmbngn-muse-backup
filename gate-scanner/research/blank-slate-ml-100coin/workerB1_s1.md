# Worker B1 — Strategy S1 (Crash Bounce) Trade Test

Frozen rules, executed exactly as specified in the brief. No rule was changed.

## Isolation statement

Data used: **only** the Binance 4h klines in
`~/workspace/gate-scanner/research/data/` (100 coins, 1 Sep 2024 – 25 Nov 2026,
445,923 bars total) plus the frozen strategy spec in the brief. I did **not**
read `~/MEMORY.md`, anything under `~/workspace/goals/`, any prior report or
conclusion, or any other worker's files in `blank-slate-ml-100coin/`.

## Method / assumptions (stated where the brief leaves a choice)

- Signal: 4h bar close ≥10% below the previous 4h bar close; buy at that close,
  fill at close, zero slippage.
- Exit: close of the 4th 4h bar after entry (16h hold, verified: every
  non-forced exit is exactly 16h after entry). No stop, no target.
- One position per coin; a signal while holding that coin is skipped
  (47 such skips).
- Sizing: notional = 2% of equity; simultaneous entries at one bar close share
  a single equity snapshot taken after that bar's exits. Max 5 concurrent;
  excess signals ranked by largest % drop, tie-break alphabetical.
- Fees: entry `units = notional × (1 − 0.00075) / entry_price`;
  exit `proceeds = units × exit_price × (1 − 0.00075)` (0.15% round trip).
- Kill-switch: mark-to-market equity < $8.00 at a bar close → liquidate open
  positions at that close and stop. **Never triggered.**
- Trades whose 4th-bar exit would fall past the window are liquidated at the
  last in-window close. **Zero such forced exits occurred** (last entries
  exited inside the window).
- Daily equity = cash + positions marked at the latest close ≤ day end (UTC).
  Max drawdown is computed on this daily series.
- Second half = entries with entry time ≥ 1 Jul 2025 00:00 UTC; second-half
  base equity = daily equity at 30 Jun 2025.
- Controls use the same `(1 − 0.00075)²` round-trip fee model.

## Results

| Metric | Full window (1 Sep 2024 – 25 Nov 2026) | Second half (Jul 2025 – Nov 2026) |
|---|---|---|
| Final capital | **$10.2507** (+2.51%) | $10.2507 from $10.0906 at 1 Jul 2025 (**+1.59%**) |
| Trades | 358 | 244 |
| Win rate (net of fees) | 49.16% | 51.64% |
| Mean net return / trade | +0.373% | +0.346% |
| Max drawdown | −6.76% (peak → trough on daily equity) | — |
| Worst single trade | −44.12% (RIF, 21 Jul 2026: entry 0.0888 → exit 0.0497, crash kept crashing) | — |
| Best single trade | +139.65% (PORTAL, 31 May 2026: 0.01352 → 0.03245) | — |
| Total P&L | +$0.2507 (reconciles exactly: Σ(proceeds − notional) = final − $10) | — |

- Kill-switch: not triggered. Equity range on the daily curve: $9.5851 – $10.2802.
- Signals: 664 total. Skipped by the 5-concurrent cap: **259 (39% of all
  signals)** — the cap binds hard because crash signals cluster on the same
  bar closes. Skipped while already holding the coin: 47.
- Trades by year: 2024: 42, 2025: 162, 2026: 154. Most-traded coins:
  GPS (22), BANANAS31 (22), SYN (19), PORTAL (17), PNUT (16).
  20 of 100 coins never fired a signal (no single-bar −10% 4h drop).
- Notionals $0.1917 – $0.2062 (2% of ~$10 equity throughout — equity barely
  moved, so sizing stayed near $0.20/trade).

## Controls ($10 start, same fee model)

| Control | Full window | Second half |
|---|---|---|
| (a) Buy-and-hold BTC (buy 1 Sep 2024 close $58,524.21, hold to 25 Nov 2026 close $60,458.01) | **$10.3149 (+3.15%)** | −43.62% (equity $18.2943 at 1 Jul 2025 → $10.3149; BTC peaked mid-2025, then fell hard) |
| (b) Buy-and-hold equal-weight 100 coins ($0.10/coin at each coin's first close ≥ 1 Sep 2024) | **$6.9832 (−30.17%)** | −18.85% (equity $8.6048 at 1 Jul 2025 → $6.9832) |

## Verdict

S1 is a **marginal, weak positive**: +2.51% over 26 months on 358 trades
(+0.37% mean net per trade, 49% win rate), beating the equal-weight basket
(−30%) but **not beating buy-and-hold BTC (+3.15%)**, with the edge
concentrated in a few violent bounces (best +140%) against a −44% worst trade
and 39% of signals discarded by the 5-position cap. Not a compelling
standalone strategy at 2% sizing and retail fees.

## Files

- `workerB1_s1.json` — full results, daily equity curve (816 days), all 358
  trades, controls, per-coin load stats.
- `workerB1_s1.py` — the backtest script (re-runnable).
- `workerB1_s1.md` — this report.
