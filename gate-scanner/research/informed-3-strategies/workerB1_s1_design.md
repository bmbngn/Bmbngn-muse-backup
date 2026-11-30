# Worker B1 — Strategy S1 (Later-Legs Crash Bounce): design, frozen BEFORE the backtest

Date: 2026-11-28. Item 9b, informed 3-strategies trade tests.
Author role: Worker B1. Informed: read `informed-ml-100coin-2026-11-28.md` (Part A, Q1)
and `informed-ml-100coin/workerA1_bounce.md` before writing this file. No backtest
has been run yet at the time this file is written; no rule below may change after
seeing backtest results. Any deviation found during implementation must be recorded
in `workerB1_s1.md` as a deviation, not silently folded into the rules.

## 0. What this strategy is

An independent replication of Worker A1's variant (c) — later-legs-only crash bounce —
plus its second-half split. It is NOT a redesign and NOT a tuning exercise. A1 measured
variant (c) at $13.6564 (+36.6%), max DD −0.90%, 371 trades, 77.1% win, +8.93% mean
net/trade, versus the blank-slate S1 reference (5-concurrent cap, 2% sizing) at
$10.2507. My job is to reproduce that number with an independently written engine
and to report the second half (Jul 2025 → Nov 2026) separately.

## 1. Universe and data

- **Universe:** the same 100 coins as A1 (24 originals + 76 new), Binance klines in
  `~/workspace/gate-scanner/research/data/`, Sep 2024 – 25 Nov 2026.
- **Timeframe:** native 4h bars only for the strategy. (1h bars are used only to
  resample 1d closes for the buy-and-hold controls.)
- **Technical handling (identical to A1):** timestamps normalised by dividing by 1000
  when ≥10¹⁴ (µs → ms); bars sorted by open_time; deduped on open_time (HOT 4h has
  one duplicate row). Directories are named `_klines15` (not `_klines15m`) — only
  relevant to the loader, not to this strategy's 4h bars.
- **Coverage:** each coin's listing start is recorded; a coin simply has no bars
  before it lists. Listing starts are not gaps. Coins listing after 1 Sep 2024
  (latest: HYPE 24 Sep 2026, AERO 17 Jul 2026, NIGHT 11 Mar 2026) contribute
  signals only once listed.
- **Window:** bars with open_time in [2024-09-01 00:00 UTC, 2026-11-26 00:00 UTC).
  The last in-window 4h bar opens 25 Nov 2026 20:00 UTC.

## 2. Entry rule (frozen)

1. **Signal (crash bar):** for a coin's 4h bar `i` (i ≥ 1), `close[i] / close[i−1] − 1 ≤ −0.10`.
   Single-bar drop of at least 10% versus the previous close. No other threshold,
   no volume filter, no category filter, no volatility filter.
2. **Later-legs filter:** the signal is tradeable ONLY if at least one other crash
   signal (same ≥10% single-bar definition, any coin including the same coin)
   occurred with a strictly earlier timestamp within the last 16 hours, i.e. with
   close-time in `[t − 16h, t)`, where `t` is this signal bar's close time
   (open_time + 4h − 1 ms). Signals at the exact same timestamp do NOT count as
   priors for each other. Signals with zero priors in that window are skipped:
   they are first legs.
3. **Fill:** buy at the close of the signal bar, at the close price, zero slippage
   (stated assumption — the least realistic one; up to ~40 simultaneous positions
   can be open in a market-wide crash and all are assumed to fill at close).
4. **One position per coin:** if the coin already holds an open position from an
   earlier signal, a new signal for that coin is skipped (counted as skipped-holding).
   No scale-in, no averaging down.
5. **No concurrent-position cap.** Any number of coins may be held simultaneously.

### Justification (from Part A Q1)

- The 4h ≥10% single-bar cell is the robust core: n=664, P(up next 4 bars) 64.9%
  vs 47.6% base, mean next-4 return +4.96% (net +4.81% after fees). It is monotone
  in drop size (2%→49.3%, 5%→51.4%, 10%→64.9%, 15%→80.9%) and strongest for
  single-bar crashes over multi-bar slides of the same size (w1 +4.96% vs w4
  +1.22% vs w24 +0.38%), so the rule uses w1 only.
- The later-legs filter is the concurrency solution: first legs (0 priors in 16h)
  average −0.50% net (n=266, P(up) 47.0% — a coin flip); legs with 1–5 priors
  average +8.68% (n=380, P(up) 76.3%); cluster rank 5+ averages +9.93% (n=319).
  The blank-slate 5-concurrent cap took ranks 0–4 (mean ≈ −0.3%) and blocked
  rank 5+ — 93% of the edge was cap-skipped. Filtering to later legs keeps the
  deep legs and skips all 266 first legs.
- The 15m ≥15% cell (+23.69%, n=115) is larger but small-n and least fillable;
  it is NOT used. The bounce dies at 1d for multi-bar drops and entirely at 3d,
  so no longer timeframe is used.
- The fade is acknowledged, not designed around: the 4h ≥10% cell faded from
  ~70–75% / +9–11% early to ~51–60% / +1.5–2.5% in 2026, recent 6m (25 May–
  25 Nov 2026) 60.6% / +2.53% (n=127). Sizing uses the frozen 1% from A1; no
  rule is added to chase or dodge the fade.

## 3. Exit rule (frozen)

- **Hold exactly 4 bars (16h).** Exit at the close of the bar `i+4`, at its close
  price. No target, no trailing stop, no early exit on a bounce, no extension.
- **Window-end handling:** a position entered so late that bar `i+4` falls past
  the last in-window bar is liquidated at the last in-window close (forced-end
  exit, same fee). This matches A1.
- **Stop sensitivity ONLY (separate run, never the main result):** stop price =
  low of the crash (signal) bar × 0.98. If any hold bar after entry (bars
  `i+1 … exit bar`, inclusive) has low ≤ stop price, exit at the stop price on
  that bar (exit fee applies). The stop is checked before the time exit when
  both fall on the same bar. A1 measured this at $13.5337 for variant (c)
  (vs $13.6564 without) with win rate falling 77.1% → 66.0% — insurance, not
  alpha — and the main result must not be adjusted by it.

## 4. Sizing, fees, leverage (frozen)

- **Sizing:** 1% of current equity per trade. Equity is snapshotted once per bar
  close, after that bar's exits and before that bar's entries; all entries at
  the same bar close use that same snapshot, each 1% of it. Compounding is
  therefore included in final capital. No Kelly, no adaptive sizing, no
  sizing by drop size or cluster rank.
- **Fees:** 0.15% round trip, i.e. 0.075% per leg. Entry: units =
  notional × (1 − 0.00075) / entry price. Exit: proceeds =
  units × exit price × (1 − 0.00075).
- **Leverage:** 1x, long only. No shorts (the mirror — fading sharp rises — is
  not a trade: 4h rise ≥10% has P(down next 4) 59.1% but mean +0.24%).
- **Risk limits:** hard kill-switch — if equity falls below $8.00 at a bar close
  (after that bar's entries), liquidate every open position at that close and
  stop trading permanently for the run. A1 reports it never fired in any variant.
- **Warmup:** trade only once enough bars exist — a signal needs a prior close,
  so the first tradeable bar index is i=1 (two bars of history). The prior-signal
  window needs no extra warmup beyond the signals themselves existing.

## 5. Trade-test specification (frozen)

- **Capital:** $10 initial. Full window 1 Sep 2024 → 25 Nov 2026.
- **Second half:** a standalone $10 run over signals with close-time on/after
  1 Jul 2025 00:00 UTC, same rules, same kill-switch, priors counted from the
  full global signal history (pre-Jul 2025 signals count as priors — they are
  market history known at the time). In addition, report the main run's equity
  at 1 Jul 2025 and its growth to the end, so the second half is visible both
  as a fresh-$10 test and as the continuation of the full run.
- **Ordering within a bar close:** (1) update latest closes; (2) stop checks and
  time exits due at this close; (3) entries (rule filter, holding check, single
  equity snapshot); (4) kill-switch check on equity after entries. Same as A1.
- **Reporting (main + stop sensitivity + second half):** final capital, return %,
  max drawdown % (from the daily equity curve: last equity snapshot at or before
  each day-end, final day = final capital), trades, win rate (net return > 0),
  mean net return per trade, worst/best trade, signals seen, skipped-by-rule
  (first legs), skipped-holding, stop exits, kill-switch fired or not.
- **Replication criterion:** the main full-window run matches A1's variant (c)
  if final capital is within $0.05 of $13.6564 AND trades = 371 AND win rate
  within 0.5pp of 77.1% AND max DD within 0.2pp of −0.90%. Small differences
  would most plausibly come from the equity-snapshot or window-end conventions;
  any difference larger than that must be investigated and explained, not tuned away.

## 6. Controls (frozen, daily-close convention to match the headline controls)

- **BTC buy-and-hold:** buy at the close of the first 1d bar starting on/after
  1 Sep 2024 (BTC $57,301.86 in the blank-slate headline), sell at the close of
  the last 1d bar starting on/before 25 Nov 2026. 1d bars resampled from 1h,
  aligned to UTC midnight. The 0.15% round-trip fee is charged (see EW100 bullet
  for the verification).
- **Equal-weight 100 coins:** $0.10 per coin at the same entry convention. A coin
  not yet listed at the entry date buys at the close of its first available 1d
  bar, its $0.10 sitting idle in cash until then. All coins sell at the same
  exit convention (last 1d close on/before 25 Nov 2026; a coin whose data ends
  earlier uses its last available close). The 0.15% round-trip fee IS charged
  (correction, 2026-11-28: the design first said "no fees", but the blank-slate
  headline values prove the fee was charged — BTC $57,301.86 → $60,458.01 is
  $10.5508 gross, × 0.9985 = $10.5350 exactly the headline; EW $7.3344 × 0.9985
  = $7.3234 likewise. This is a controls-convention correction, not a strategy
  change; no strategy rule was touched).
- **Second-half controls:** same construction with entry at the first 1d close
  on/after 1 Jul 2025, exit as above. Full-window and second-half controls
  reported separately.
- Expected headline values (blank-slate, for cross-check only, not targets):
  BTC $10.5350 (+5.35%), EW100 $7.3234 (−26.77%) full window.

## 7. What is deliberately NOT in the rules

- No ≥15% variant (stronger cell, n=209, +9.19% — left for the follow-up
  candidates; this worker replicates the ≥10% rule exactly).
- No Layer-1 filter (L1 bounces most, 71.7% / +7.80%, n=113 — a Q5 follow-up,
  not part of A1's variant (c)).
- No volume-spike, high-vol-regime, or breadth filter (A3's combinations did
  not beat the harness bar; best DSR 0.414).
- No queue/rank implementation (the distinct-timestamp queue works, $11.95 /
  $11.46, but variant (c) dominates it and is the assigned rule).
- No sizing above 1%: A1's own caveat — everything is in-sample on the discovery
  window, the later-legs rule was designed from the same buckets it is tested
  on, and zero-slippage fills across ~40 simultaneous crash positions are the
  least realistic assumption. A genuinely held-out test is needed before any
  sizing above 1%.

## 8. Known limitations (carried from A1, stated before testing)

1. In-sample: the rule was designed from the same Sep 2024 – Nov 2026 window it
   is tested on; the second-half split is selection-contaminated, not a clean holdout.
2. Clustering: crash signals arrive in bursts (195 clusters for 664 signals);
   effective n is far below nominal n; rates and drawdowns overstate precision.
3. Zero slippage at the close of a −10% bar, repeated across dozens of
   simultaneous positions, is the least realistic assumption.
4. The fade: if the recent regime (+1.5–2.5% mean) persists, forward mean/trade
   is roughly +2–3%, not the full-sample +8.93%.

---
Frozen: 2026-11-28, before any backtest code was executed for this worker.
Files: `workerB1_s1_design.md` (this file), `workerB1_s1.py`, `workerB1_s1.md`,
`workerB1_s1.json`.
