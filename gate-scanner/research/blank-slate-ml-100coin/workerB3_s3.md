# Worker B3 — Strategy S3 (4h Mean-Reversion Fade) Trade Test

**Isolation statement:** This test used ONLY the Binance 4h klines in
`~/workspace/gate-scanner/research/data/{coin}_klines4h/` plus the frozen
strategy spec in the task brief. I read no memory file, no prior report,
no goal file, and no file from any other worker. Reproducible script:
`workerB3_s3.py` (same directory); full trade list + daily equity curve in
`workerB3_s3.json`.

## Frozen rules (as specified, unchanged)

- 4h bars. Signal at a bar's close if |close vs previous close| ≥ 2%:
  bar DOWN → BUY at close; bar UP → SHORT at close. Smaller bars: no signal.
- Entry at signal-bar close (fill at close, zero slippage — assumption).
- Exit at close of the 4th 4h bar after entry (16h hold). No stop, no target.
- One position per coin; signal while holding that coin → skip.
- 2% of current equity per trade; max 5 concurrent; if >5 signals fire at
  the same close, take the 5 with largest |bar return|, tie-break alphabetical.
- Fees 0.15% round trip on notional.
- Kill-switch: equity < $8.00 → stop trading entirely.
- Window 1 Sep 2024 → 25 Nov 2026, $10 start, warmup 2 bars.

## Accounting assumptions (stated where the brief is silent)

- Net return per trade on notional = side × (exit/entry − 1) − 0.0015.
- Equity changes only at exits (positions carried at entry value, no
  mark-to-market). At each bar close, exits process BEFORE entries; all
  entries at that close size off the same post-exit equity.
- A signal is only taken if its exit bar (i+4) exists in-window; 128
  signals in the final 16h could not complete the hold and were excluded.
- Kill-switch implementation: no new entries after a breach; already-open
  positions still exit on schedule. **It never fired.**
- "Second half" = on/after 1 Jul 2025 00:00 UTC. Second-half trades are
  those ENTERED on/after that date. The 1 Jul 2025 equity snapshot is
  after the last bar close before 1 Jul (30 Jun 20:00 UTC bar).
- Timestamps: open_time ÷1000 when ≥10¹⁴ (µs→ms); sorted; deduped on
  open_time. All 100 coins loaded; zero missing directories; zero empty series.

## Headline result

| | Full window (1 Sep 2024 → 25 Nov 2026) | Second half (1 Jul 2025 → 25 Nov 2026) |
|---|---|---|
| Final capital | **$9.3855** (−6.15%) | $9.5815 → **$9.3855** (−2.05%) |
| Trades | 6,083 | 3,827 |
| Win rate (net of fees) | 53.28% (3,241 / 6,083) | 54.25% (2,076 / 3,827) |
| Mean net return / trade | −0.044% | −0.015% |
| Max drawdown (full window) | **14.12%** (peak $10.41 → trough $8.95) | — |
| Worst single trade | −125.32% (see below) | −125.32% |
| Best single trade | +71.64% | +71.64% |
| Total P&L | −$0.6145 | −$0.1753 |
| Kill-switch fired? | No (equity low $8.95) | No |

## Long vs short split

| Side | Trades (full) | Win rate | Mean net / trade | Trades (2nd half) | Win rate (2nd) | Mean net (2nd) |
|---|---|---|---|---|---|---|
| LONG (fade down bars) | 2,381 | 46.54% | −0.089% | 1,468 | 46.39% | −0.185% |
| SHORT (fade up bars) | 3,702 | 57.62% | −0.015% | 2,359 | 59.14% | **+0.090%** |

The asymmetry is the sharpest finding: fading UP bars (shorts) wins
~58–59% of the time; fading DOWN bars (longs) wins only ~46–47%.
Shorts were the only profitable sleeve, and only in the second half
(+0.090% mean net/trade). Longs lost money in both halves. Neither side
clears fees on the full window.

## Signal flow — the 5-position cap binds extremely hard

- Qualifying signals (|4h return| ≥ 2%): **101,781**
- Taken as trades: 6,083
- Skipped by the 5-concurrent cap: **87,650 (86.1% of all signals)**
- Skipped — already holding that coin: 8,048
- Skipped — no exit bar left in window: 128

Throughput is capped at ~7.5 trades/day (5 slots turning over every 16h),
so the strategy samples only a small, largest-move-biased slice of the
signal flow. Most signals are never tradable under these rules.

## Worst trade — verified against raw data

- PORTAL, SHORT, entered 31 May 2026 16:00 UTC at $0.01657 (after a +5.68%
  bar), exited 1 Jun 2026 08:00 UTC at $0.03731: **−125.32% of notional,
  −$0.2430**. Raw candles confirm PORTAL genuinely ran +125% in 16h
  (0.01657 → 0.03245 → 0.04077 → 0.03731) — a real parabolic small-cap
  move, not a bad tick. With no stop, one such runner costs ~2.4% of
  equity and wipes out roughly 25 average winning trades.
- Next worst: PNUT short −94.98% (12 Nov 2024), SYN short −88.73%
  (15 Sep 2026). All worst-5 trades are SHORTS into parabolic up-moves.
- Best trade: DCR LONG +71.64% (3 Nov 2025, faded a −6.88% bar into a
  +72% 16h bounce).

## Controls (from the same data, $10 start)

| Control | Full window | Second half |
|---|---|---|
| (a) Buy-and-hold BTC (buy 1 Sep 2024 close $58,524.21, hold to 25 Nov 2026 close $60,458.01, less 0.15%) | **$10.3154 (+3.15%)** | $18.3081 (1 Jul 2025, BTC $107,146.50) → $10.3154 (**−43.66%**) |
| (b) Buy-and-hold equal-weight 100 coins ($0.10/coin at each coin's first close on/after 1 Sep 2024, hold to end, less fees) | **$6.9787 (−30.21%)** | $8.6105 → $6.9787 (**−18.95%**) |

Context: BTC round-tripped a huge bull run (to $107k by Jul 2025) and
then fell ~44% in the second half; the average coin lost 30% over the
window. S3 (−6.15% full, −2.05% second half) beat the equal-weight
basket by a wide margin and beat BTC in the second half, but still lost
money outright while BTC finished slightly positive.

## Equity curve

Daily series (816 days, 1 Sep 2024 → 25 Nov 2026) in `workerB3_s3.json`
under `equity_curve_daily`. Range $8.95–$10.41; never below the $8.00
kill-switch. The strategy spent most of the window slowly bleeding:
$10.00 → $9.58 by 1 Jul 2025 → $9.39 at the end.

## Verdict

**S3 loses money: $10 → $9.39 (−6.15%), 6,083 trades, 53.3% win rate,
mean −0.044%/trade — the win rate is real but the payoffs are not.**
Fading 4h moves wins slightly more often than it loses, yet the average
win is smaller than the average loss, fees take 0.15% per round trip,
and uncapped shorts periodically meet a parabolic runner (−125% worst
trade). The one genuine signal inside S3 is directional, not the
strategy as a whole: SHORTS (fading up bars) win ~58–59% and were
net profitable in the second half, while LONGS (fading down bars) win
only ~46–47% and lose in both halves — the exact opposite of a
symmetric mean-reversion edge. As specified, S3 is not tradable; a
short-only variant with a stop would be the only thread worth pulling,
and it would need to survive the same harness that killed the rest.
