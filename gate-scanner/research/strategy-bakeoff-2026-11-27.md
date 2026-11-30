# Phase 2 — Top-10 strategy bake-off — 2026-11-27

**Paper trade only. No real money, no scanner changes.** The bake-off is a paper
result; wiring any winner into the live scanner is a separate decision for the user.

**Headline: no strategy ends above $1 net of fees. The current algorithm is NOT
the best — three strategies beat it net, by $0.005–$0.012 on a $1 start, which is
noise, not an edge.** Ranked by final capital net (see table below):
S3 OKX OI $0.9957 > S4 channel fade $0.9919 > S8 W80 $0.9885 > **S1 control
$0.9839** > S9 TP1-1.0R $0.9835 > S5 triple sweep $0.9793 > S6 mom24 $0.8938 >
S2 COT trio $0.8236 > S7 downside rank $0.8107 > S10 Kitron $0.0044.

## Sizing and ladder (same framework for all 10)

- Start: **$1.00 per strategy**. Never full-in.
- Position size: **10% of current equity** per position.
- Parallel-trade ladder (scales with capital): max concurrent positions =
  1 while equity < $2, +1 per doubling ($2–4 → 2, $4–8 → 3, $8–16 → 4,
  $16–32 → 5, ≥ $32 → 6, cap 6). One open position per coin at a time.
  Because every strategy stayed near $1, the ladder almost always bound
  at **1 concurrent position** — the strongest signal each day (or each
  15m bar) traded, the rest skipped. Skip counts are reported per strategy.
- Costs: **0.15% round-trip per trade** on every trade, net reported beside
  gross. No leverage (spot-equivalent 1x notionals; the scanner's leverage
  is a sizing overlay, not traded here).
- Period: **1 Jul 2025 → 25 Nov 2026**. Data Sep 2024–Jun 2025 is warmup /
  training only — no trades before 1 Jul 2025.
- End-date caveat: the 6 old coins end 25 Nov 2026, the 18 new coins end
  26 Nov 2026. **Choice: truncate everything to the common end, 25 Nov 2026
  23:00 UTC.** Last entries 24 Nov 2026, so every 24h exit completes inside
  the data. (The extra 26 Nov day on the new coins is unused.)
- Universe: only the 24 Track D coins. Coins all have history from Sep 2024,
  so all 24 trade from 1 Jul 2025.
- Protocol: chronological, no lookahead in any signal (features use closed
  bars only; models refit monthly on rows ending ≥ 2 days before the refit
  month). Exit outcomes are computed from bars after entry — outcome
  computation, not signal lookahead. No shuffled anything. Daily grid at
  midnight UTC unless the strategy's own definition is intraday (S5/S10:
  15m). Equity curve = end-of-day settled cash + open notional at cost;
  positions hold ≤ 24h, so this captures essentially all movement.
  Max drawdown is computed on that daily curve.

## Ranked results (final capital NET is the headline)

| Rank | Strategy | Final NET | Final GROSS | Trades | Win rate (net) | Max DD | Skipped |
|---|---|---|---|---|---|---|---|
| 1 | S3 OKX OI-change | **$0.9957** | $1.0005 | 32 | 46.9% | 3.2% | 29 |
| 2 | S4 Channel-breakout fade | **$0.9919** | $1.0204 | 189 | 54.5% | 3.1% | 17 |
| 3 | S8 W80 wider stops | **$0.9885** | $0.9934 | 33 | 48.5% | 1.4% | 9 |
| 4 | **S1 Current scanner (control)** | **$0.9839** | $0.9888 | 33 | 36.4% | 2.0% | 9 |
| 5 | S9 TP1 at 1.0R | **$0.9835** | $0.9884 | 33 | 36.4% | 1.9% | 9 |
| 6 | S5 Triple-sweep fade | **$0.9793** | $1.2490 | 1,658 | 43.8% | 5.5% | 8,143 |
| 7 | S6 mom24 reversal fade | **$0.8938** | $0.9462 | 380 | 34.2% | 10.9% | 1,541 |
| 8 | S2 COT+F&G+stablecoins trio | **$0.8236** | $0.8586 | 277 | 54.9% | 21.7% | 2,595 |
| 9 | S7 BTC/BNB downside ranking | **$0.8107** | $0.8525 | 335 | 54.0% | 25.7% | 669 |
| 10 | S10 Kitron 15-min mean reversion | **$0.0044** | $7.18* | 49,247 | 43.0% | 99.6% | 0 |

\* S10 gross $7.18 is the **same-trade gross** (the same 49,247 trades, fee
removed). A naive ladder replay with fees off gives $58.62, but that replay
takes more trades as gross capital grows (ladder opens to 6 concurrent), so
it is not the gross of the same trades — $7.18 is the comparable number.
Either way the fee story is the same: gross edge +0.0405%/trade, fee
−0.15%/trade, net −0.1095%/trade × 49,247 trades → $0.0044.

**Verdict.** The control is 4th of 10 net, beaten by S3 (+$0.0118), S4
(+$0.0080) and S8 (+$0.0046). None of those margins is meaningful: S3 ran
on 32 trades over 7 weeks, S4's gross edge is +2% over 189 trades, S8 is
the same 33 trades as the control with a wider stop. **No strategy makes
money net of fees, and only S4 and S5 end above $1 gross** (S10's gross is
real but uncollectable — see below). This is the same conclusion as Phase 1
from a different angle: direction at 24h is not paying for its costs on
this universe.

## Strategy proposals (one-line rationale + evidence state)

| # | Strategy | Rationale (Phase 1 track) | Evidence state |
|---|---|---|---|
| 1 | Current scanner (control) | The live Gate/Binance ensemble: tiers, XGB+LGBM+LogReg soft vote, v3 wick stops, v9 OB stops, v10 vol-scaled stops | CONTROL — Flores purged AUC 0.524–0.529, net DSR ~0 |
| 2 | COT+F&G+stablecoins trio | Track C: the only non-null directional signal in the program, AUC 0.560, DSR 1.0, net Sharpe +0.75 | EXPLORATORY — fails strict bar (day-block CI lower bound 0.513 < 0.53); edge decayed, all profit Oct 2025–Jun 2026 |
| 3 | OKX OI-change | Track C: strongest single feature found, LogReg AUC 0.627 (oi_chg1) | EXPLORATORY — 45 test days, one regime, no free OI history > ~100 days |
| 4 | Channel-breakout fade | Track B lead 1: 1h breakout fade, TP1 1.0R hit 81.2% OOS | EXPLORATORY — OOS n=16 (below n≥100); discovery slice EV negative; full-window EV ≈ +0.09 pp/trade |
| 5 | Triple-sweep fade | Track B lead 2: direction 55.0% in majors holdout, same-hour arm best | EXPLORATORY — race 35.9% vs 46% breakeven, EV −0.10R; edge is the shared spike, not the sweep; direction vanishes on fresh coins (50.8%) |
| 6 | mom24 reversal fade | Track B lead 4: D10 %up 44.4% vs 50.9% base on majors | EXPLORATORY — majors-only tilt, absent on alts; fade race 38% vs 46% breakeven, EV −0.15 to −0.20R everywhere |
| 7 | BTC/BNB downside ranking | Track B lead 3: top-decile big-down lift +3.6pp pooled on fresh data | EXPLORATORY — AUC collapsed to 0.539/0.511 on fresh data; day-cluster CI includes 0; 24h-hold EV ≈ 0 |
| 8 | W80 wider stops | Track A fix #2: best exit variant, ladder EV −0.013R (closest to zero) | EXPLORATORY — still negative EV; worst on live setups (−0.369R); split-sample sign flips |
| 9 | TP1 at 1.0R | Track A fix #3: TP1 hit 33.0% vs 50% breakeven, ladder EV −0.090R | EXPLORATORY — failed; barely better than BASE (−0.106R) |
| 10 | Kitron 15-min mean reversion | Track E: REAL reversal 52.32% (CI 52.18–52.47%, n=432,707), AUC gap +0.0232 | EXPLORATORY — real but uneconomic: gross +0.67 bp/trade, net −14.33 bp at 15 bp cost; survives on no coin |

All nine new strategies are flagged EXPLORATORY, as the task anticipated:
every Phase 1 lead either failed its race/EV test, failed the strict bar, or
is real-but-uneconomic. Nothing here was invented as filler — each is a
faithful implementation of a tested Phase 1 claim.

## Per-strategy notes

- **S1 control.** Per-coin ensemble (XGB 120 trees depth 3 + LightGBM +
  LogReg, same hyperparams and 10 features as `gate_scan.ml_direction`),
  monthly expanding refits, walk-forward accuracy gate (prior month's model
  must score ≥ 50% or ML is off that month). Tier-1 gates: confidence ≥ 68
  (rule scores + ML 35%), expected directional 24h move ≥ 1.5% (median
  directional 24h move, last 30d), exp/SL ≥ 1.0, EV > 0, monthly bias
  (30d return ±5% band) agrees or neutral. Stops: v3
  max(1.5×ATR14%, p90 adverse 72h wick + 0.5×ATR, 0.5%) × v10 vol factor
  (clip(max(own, market BTC/ETH/BNB), 1, 2.5)), then v9 order-block stop
  from 4h candles if affordable at the 1.0 ratio bar. Ladder TP1 1.5R (40%),
  TP2 2.5R (35%), TP3 max(exp move, 2.5R) / time-stop 25%, SL-first tie
  rule on 1h bars (exact `replay.evaluate` logic). Only 42 signals in 17
  months across 24 coins — the gates are strict, as live (many live days
  give 0 actionable). 33 traded, 9 skipped (ladder cap 1 / coin already
  open). Mean pnl −0.49%/trade net.
  Adaptations vs live (stated, not hidden): daily midnight grid instead of
  04:15/13:15/21:00 scans; no monthly S/R anchor gate (bias proxy instead);
  the provisional v9 lateness block was NOT applied (never approved);
  funding-neutral (funding = 0, as in replay).
- **S2 COT trio.** Pooled LogReg on the 10 price features + 8 market
  features (F&G level/1d/7d change, stablecoin 1d/7d change, COT hedge-fund
  ratio, institutional ratio, COT OI change), monthly expanding refits,
  trade at p ≥ 0.60 long / ≤ 0.40 short, exit at 24h close (the Track C
  harness strategy, not the ladder). COT ends 1 Sep 2026 (source frozen) —
  forward-filled after that. Win rate 54.9% looks good and final is $0.82:
  the wins are small, the losses are un-capped close-hold losses (no stop),
  and the equity curve tells the decay story directly: $1.047 at Dec 2025,
  $1.020 at Jun 2026, then $0.836 in Sep 2026 — the edge died exactly where
  Track C said it decayed. 2,595 of 2,872 signals skipped (ladder cap 1).
- **S3 OKX OI.** Pooled single-feature LogReg on oi_chg1, fit on 19 Aug–
  6 Oct 2026 (n=288, fitted coef +0.488: OI rising → long), traded
  7 Oct–25 Nov 2026 on the 6 coins with OI data, p ≥ 0.60 / ≤ 0.40, ladder
  exits with v10 stops. 32 trades, $0.9957 net ($1.0005 gross) — the best
  net result, on the smallest sample and the shortest window. Not evidence
  of an edge; it is a 7-week, 32-trade coin flip that landed $0.004 below
  breakeven instead of above it.
- **S4 channel fade.** `channel_test.detect()` rerun on 1h for all 24 coins
  (2-bar fractals, 3+3 swings, least-squares lines — the exact Track B
  detector). 206 breakouts in-window; fade at breakout-bar close, stop =
  breakout extreme + 0.5×ATR14, TP1 = 1.0R full exit, else stop, else
  24-bar close (exact `lead1_fade.run_trade` logic). 189 traded, win 54.5%,
  gross $1.0204 / net $0.9919 — the only strategy besides S5 with gross
  above $1 and a positive-looking win rate. But the win is +1.0R against
  losses of −1R and timeouts at the close: mean pnl +0.11%/trade gross,
  −0.04% net. Fees take the whole edge, as Track B found.
- **S5 triple sweep.** 15m sweeps (wick beyond prior-20 swing high/low,
  close back inside) on category triples (7 triples; PEPE/SOL/LINK have no
  triple partners and are excluded), same-hour arm only (last-sweep bars
  span ≤ 3 bars), fade, race +1.5% before −1% over 96×15m bars, timeout =
  0R. 9,801 signals, 1,658 traded (8,143 skipped under the ladder cap).
  Gross $1.2490 — the largest gross gain of any 24h-horizon strategy —
  net $0.9793: 1,658 trades × 0.15% fee ≈ $0.27 of cost against $0.25 of
  gross edge. The gross edge is real in-sample (race win 43.8% vs ~38–40%
  base) and still does not survive its own turnover.
- **S6 mom24 fade.** Per-coin D1/D10 cutoffs from 2024 mom24; short D10 /
  long D1 at midnight, race +1.5%/−1% over 24×1h, timeout = loss (0R).
  1,921 signals, 380 traded, win 34.2%, $0.8938 net. Steady bleed all 17
  months ($0.9995 → $0.8938, no winning month after Jul 2025) — the
  majors-only direction tilt does not pay for the asymmetric race, exactly
  as Track B found (38% vs 46% breakeven).
- **S7 downside ranking.** Per-coin LogReg on the 10 price features,
  target big-down (next-24h ≤ −3%), monthly refits, top-decile cutoff from
  train predicted probs, shorts only, exit at 24h close. Generalised from
  Track B's BTC/BNB-only test to all 24 coins (flagged adaptation). Win
  54.0% but $0.8107 net, max DD 25.7% — the biggest drawdown in the
  24h group. Like S2, the Sep 2026 leg does the damage ($1.020 at Jun 2026
  → $0.814 at Sep 2026). A 54% win rate with uncapped close-hold exits
  loses when the 46% of losses are larger than the wins.
- **S8 W80.** Same 33 trades as S1 (same entries), SL replaced by the
  per-coin 80%-survival distance computed on warmup only (Sep 2024–Jun
  2025, test-4 method; BTC 3.18% / ETH 4.67% / BNB 3.46% / PEPE 8.56% /
  SOL 5.13% / LINK 6.30%, alts 5.5–8.5%). Note these run ~0.4–1.4pp wider
  than Track A's full-window values (BTC 2.78 / ETH 4.25 / BNB 3.08) —
  warmup-only is the honest (no-lookahead) choice; using Track A's values
  would leak the test window. Win rate 48.5% vs 36.4% for S1, final
  $0.9885 vs $0.9839 (+$0.0046). The wider stop buys survival and a better
  win rate, exactly as Track A measured — and, exactly as Track A measured,
  it does not turn the ladder positive.
- **S9 TP1 1.0R.** Same 33 trades as S1, TP1 moved to 1.0R (TP2 stays
  2.5R). Final $0.9835 vs $0.9839 control — no difference. Track A's
  verdict stands: TP1 at 1.0R hits 33% against a 50% breakeven.
- **S10 Kitron.** 15m fade of the previous bar, hold one bar, every bar,
  top-|prev-return| coin per bar under the ladder (max 1 concurrent while
  capital < $2, which is the whole run once it starts shrinking). 49,247
  trades, win 43.0%, mean gross +0.0405%/trade (4.05 bp — larger than the
  paper's +0.67 bp because the ladder's top-|prev| selection conditions on
  the biggest movers, where reversal is strongest), mean net −0.1095%.
  Final $0.0044, max DD 99.6%. The monthly curve is a straight staircase
  down ($0.726 → $0.489 → $0.349 → … → $0.0045) with no recovery month.
  This is the cleanest demonstration in the bake-off: a statistically real
  reversal (52%+ in Track E) that is 27× smaller than the round-trip cost,
  multiplied by 49,247 trades.

## Equity curves (month-end, $ net)

| Strategy | Jul 25 | Oct 25 | Dec 25 | Mar 26 | Jun 26 | Sep 26 | Nov 25 2026 |
|---|---|---|---|---|---|---|---|
| S1 control | 1.002 | 0.997 | 0.994 | 0.987 | 0.985 | 0.983 | 0.984 |
| S8 W80 | 0.996 | 0.990 | 0.998 | 0.997 | 0.993 | 0.988 | 0.989 |
| S9 TP1 1.0R | 1.001 | 0.996 | 0.993 | 0.988 | 0.985 | 0.983 | 0.984 |
| S2 COT trio | 1.009 | 1.033 | 1.047 | 0.965 | 0.987 | 0.836 | 0.824 |
| S3 OKX OI | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.996 |
| S4 channel fade | 1.005 | 1.005 | 1.005 | 0.985 | 0.985 | 0.985 | 0.992 |
| S5 triple sweep | 0.992 | 0.967 | 0.960 | 0.962 | 0.971 | 0.968 | 0.979 |
| S6 mom24 fade | 1.000 | 0.989 | 0.966 | 0.936 | 0.932 | 0.915 | 0.894 |
| S7 downside rank | 1.011 | 1.002 | 0.949 | 0.950 | 1.020 | 0.814 | 0.811 |
| S10 Kitron | 0.726 | 0.240 | 0.123 | 0.055 | 0.025 | 0.009 | 0.004 |

Full daily curves: `equity_<strategy>.csv` in the bake-off folder. (S3 is flat
at $1.00 until Oct 2026 because OI data — and therefore trading — starts
7 Oct 2026.)

## Methods, data and files

- Code: `~/workspace/gate-scanner/research/strategy-bakeoff/bakeoff.py`
  (engine: data, features, exits, simulator) and `bakeoff_run.py` (signal
  generation per strategy). Log: `bakeoff_run.log`.
- Data: Binance Vision spot klines from `~/workspace/gate-scanner/research/data/`
  (1h for S1–S9, 15m for S5/S10); COT/F&G/stablecoins from Track C
  `new-data/panel_daily.csv`; OKX OI from Track C `new-data/panel_short.csv`.
- Trade lists (auditable, every trade): `trades_<strategy>.csv` (S1–S9);
  S10's 49,247 trades as `trades_s10_kitron.npz` (per-trade net pnl % +
  coin index — a CSV would be ~5 MB of near-identical rows; the npz holds
  the same per-trade values). Equity curves: `equity_<strategy>.csv`.
  Summary: `summary.json`. W80 distances: `w80.json`. S1 signals (with
  levels, p_long, confidence, OB flag): `signals_s1.json`.
- Verification: (1) accounting identity — for all 9 CSV strategies,
  Σ(size × pnl_net) equals final capital − $1 to 4 decimal places;
  (2) S10 net cross-checked from the stored per-trade pnls
  (mean −0.1095%/trade × 49,247 trades at 10% size reproduces $0.0044);
  (3) a simulator accounting bug found mid-run (close credited full
  notional without deducting it at open — it had inflated S1 to $44.67)
  was fixed and the whole run redone from scratch; the numbers above are
  from the fixed run.
- Known limitations: the ladder binds at 1 concurrent position for almost
  every strategy (capital never doubles), so most signals are skipped and
  results reflect the strongest-signal subset, not the full signal set;
  S1's daily-grid adaptation (see notes) makes it slightly more permissive
  than the live scanner (no anchor gate); S7 generalises a BTC/BNB-only
  test to 24 coins; S5 excludes PEPE/SOL/LINK (no triple partners); S10
  trades only the top-|prev| coin per bar under the ladder, not every bar
  on every coin. None of these limitations changes the ranking: the gaps
  between strategies 1–6 are $0.017 total, and strategies 7–10 lose by
  11–99%.

## Bottom line for the user

Nothing in Phase 1 survives as a money-making strategy when paper-traded
with honest costs on the 24-coin set — including the current scanner, which
finishes 4th of 10 at $0.98. The three strategies that beat it do so by
less than 1.2 cents on the dollar, on small samples. The two strategies
with real gross edges (S5 triple sweep, S10 Kitron) both die on turnover:
their gross edge is smaller than the 0.15% round-trip fee. The COT trio —
the only Phase 1 signal that ever looked non-null — makes money until
Jun 2026 and then gives it all back plus 18% in Sep–Nov 2026. No wiring
decision follows from this bake-off.
