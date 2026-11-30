# Phase 6 — Group B: S1 control + top-3 survivors (S4, S5, S8) — 2026-11-27

**Paper trade only. No real money, no scanner changes.**
**Worker:** group B backtest. **Framework:** Phase 2 baseline, 1x, $1 per strategy
in separate accounts, 10% of equity per position, parallel-trade ladder
(1 concurrent below $2, +1 per doubling, cap 6), 0.15% round-trip fees,
24-coin universe, 1 Jul 2025 → 25 Nov 2026, chronological, no lookahead,
funding-neutral, spot klines (Binance Vision 1h/15m, Sep 2024–Nov 2026).
**The one framework change vs Phase 2:** the decision grid is 3 slots/day
(04:15 / 13:15 / 21:00 WIB) instead of Phase 2's daily midnight grid.

## Headline

| Strategy | Final NET | Final GROSS | Trades | Win rate (net) | Max DD | Skipped | Phase 2 NET | Δ vs Phase 2 | Material? |
|---|---|---|---|---|---|---|---|---|---|
| S1 control (3-slot) | **$1.0196** | $1.0208 | 8 | 75.0% (6/8) | 0.1% | 3 | $0.9839 | **+$0.0357** | **Yes — but n=8, see caveat** |
| S8 W80 wider stops | **$1.0115** | $1.0127 | 8 | 50.0% (4/8) | 0.2% | 3 | $0.9885 | **+$0.0230** | **Yes — but n=8, same caveat** |
| S4 channel-breakout fade | **$0.9919** | $1.0204 | 189 | 54.5% (103/189) | 3.1% | 17 | $0.9919 | $0.0000 | No — identical |
| S5 triple-sweep fade | **$0.9793** | $1.2490 | 1,658 | 43.8% (726/1,658) | 5.5% | 8,143 | $0.9793 | $0.0000 | No — identical |

**Verdict.** On the 3-slot grid the control and its W80 variant both end above
$1 net for the first time in this program — but on **8 trades each**, six of
them in Jul–Aug 2025, with no trade at all for most months. That is noise on
a tiny sample, not evidence of an edge: the $0.036 "win" is one good INJ
trade (+6.19% net, 2025-08-17) away from breakeven. S4 and S5 are unchanged from Phase 2, exactly as expected
(they are event-driven — see §1). Nothing here changes the Phase 2
conclusion that no strategy makes money net of fees on a meaningful sample.

## 1. What the grid change actually applies to

**S1/S8 — grid change applied.** Slots are 04:15 / 13:15 / 21:00 WIB
(= 21:15 / 06:15 / 14:00 UTC). Entry bar = the last fully closed 1h bar
before the slot (20:00 / 05:00 / 13:00 UTC bar); entry price = that bar's
close; entry timestamp = the slot time. No lookahead: the 13:00 UTC bar
closes exactly at the 14:00 UTC (21:00 WIB) slot; the other two bars closed
15 min before their slots. Tradable slots: entry time in
[2025-07-01 00:00 UTC, 2026-11-24 14:00 UTC] (last slot 21:00 WIB 24 Nov
2026, so every 24h exit completes inside the data, which ends 25 Nov 2026
23:00 UTC for the 6 old coins). Everything else in S1/S8 is verbatim
Phase 2: the same 10 features, per-coin XGB(120, depth 3) + LightGBM +
LogReg ensemble, monthly expanding refits on rows ending ≥2 days before
the refit month, walk-forward accuracy gate (prior month's model ≥50% or
ML off that month), Tier-1 gates (conf ≥68, exp ≥1.5%, exp/SL ≥1.0, EV >0,
monthly bias agrees or neutral), v3 wick + v10 vol-scaled + v9 OB stops,
ladder TP1 1.5R 40% / TP2 2.5R 35% / TP3-or-time-stop 25%, same simulator
(including its daily equity curve and ladder cap). S8 reuses `w80.json`
from Phase 2 (warmup-only distances, not recomputed).

**S4/S5 — grid change does NOT apply; rerun verbatim.** S4 fades at
breakout-bar close and S5 fades at 15m sweep events; Phase 2 never put
either on a daily grid, so there is no grid to change. Their Phase 6 runs
are reproducibility checks of the Phase 2 code, and they reproduce it
exactly (see §4): same signals, same trades, same finals to 4 decimals.
Imposing the 3 slots on them (e.g. deferring a breakout fade to the next
slot) would have invented a new strategy, not re-run S4/S5.

## 2. S1/S8 — why only 11 signals (8 traded) instead of Phase 2's 42

This was the surprising result, so it was diagnosed, not assumed
(`group_b_diag.py`, log `group_b_diag.log`):

1. **The code is faithful.** Re-running the S1 loop on the Phase 2 daily
   grid through the same code path reproduces Phase 2 **exactly**: 42
   signals, identical set (coin, entry bar, side) — zero differences.
   The 11-signal result is therefore a genuine consequence of the
   3-slot grid, not a bug.
2. **The bottleneck is the confidence gate, not the accuracy gate.**
   Conf ≥68 candidates: **120 on the daily grid → 40 on the 3-slot grid**,
   despite 3× as many decision points (~37k slot rows vs ~12k daily rows).
   The walk-forward accuracy gate is off in a similar number of
   coin-months on both grids (166/408 slot vs 180/408 daily), so it does
   not explain the drop.
3. **Mechanism.** On the slot grid each month's training set is ~3× larger
   but consists of three heavily overlapping copies of each day (the three
   slots share nearly identical features, with 24h labels shifted 7–9h).
   The ensemble trained on that noisier, overlapping set produces tamer
   probabilities — `p_long` rarely reaches the extremes (≈0.74+) needed
   for confidence ≥68 with full rule support. Gate funnel on slots:
   40 conf≥68 → 33 pass exp≥1.5% → 12 pass exp/SL≥1.0 → 12 pass EV>0 →
   11 pass the bias gate → 11 signals, 8 traded (3 skipped by the
   ladder cap: a position was already open).
4. **Consequence.** The 3-slot grid does not give "3× the trades". It gives
   a *different, smaller, tamer* signal set: 9 of the 11 signals fall in
   Jul–Aug 2025; after that, only Dec 2025 (RENDER SHORT) and Jul 2026
   (AR SHORT) produce anything. The equity curve is flat for ~10 months
   (see §3). Any Phase 6 comparison that treats S1's $1.0196 as a win
   must carry the n=8 prominently.

## 3. Per-strategy detail

### S1 control — $1.0196 net (8 trades, win 75.0%, max DD 0.1%, skipped 3)

Trades (all 8):

| Coin | Entry (UTC) | Side | Exit reason | PnL net % |
|---|---|---|---|---|
| AXS | 2025-07-04 21:15 | SHORT | TIME_STOP | −0.15 |
| INJ | 2025-07-27 06:15 | LONG | TIME_STOP | +2.67 |
| INJ | 2025-08-03 21:15 | LONG | TP1+TIME | +5.36 |
| QNT | 2025-08-08 06:15 | LONG | TP1+TIME | +3.15 |
| ETH | 2025-08-09 14:00 | LONG | TP1+TIME | +1.30 |
| INJ | 2025-08-17 06:15 | LONG | TP3 | +6.19 |
| RENDER | 2025-12-05 21:15 | SHORT | TIME_STOP | −0.84 |
| AR | 2026-07-19 06:15 | SHORT | TP3 | +1.78 |

Mean PnL net +2.43%/trade. The two losses are both time-stop exits. Six of
eight trades are Jul–Aug 2025; the strategy then goes silent until Dec 2025
and again until Jul 2026. Month-end equity: Jul 2025 $1.0025, Aug 2025
$1.0186, then flat $1.0186 through Jun 2026, $1.0178 after the Dec RENDER
loss, $1.0196 after Jul 2026. **Phase 2 comparison:** $0.9839 (33 trades,
36.4% win) → $1.0196 (8 trades, 75.0% win), +$0.0357. Material in size,
not in evidence: the entire gain is 6 winning trades in a 6-week window.

### S8 W80 — $1.0115 net (8 trades, win 50.0%, max DD 0.2%, skipped 3)

Same 8 entries as S1, SL replaced by the warmup-only W80 distance.
Mean PnL net +1.44%/trade. Wider stops flip two S1 winners into losers:
ETH 2025-08-09 (+1.30% → −0.10%: wider TP1 never hit) and INJ 2025-08-17
(+6.19% → −1.03%: wider TP3 never hit, time-stop loss); INJ 2025-08-03
improves (+5.36% → +6.01%). **Phase 2 comparison:** $0.9885 → $1.0115,
+$0.0230. Same n=8 caveat as S1; unlike Phase 2 (where S8 beat S1 by
+$0.0046 on the same 33 trades), on the slot grid S8 trails S1 by $0.0081.
Month-end equity: Jul 2025 $1.0025, Aug 2025 $1.0106, flat through Jun 2026,
$1.0097 after Dec, $1.0115 after Jul 2026.

### S4 channel-breakout fade — $0.9919 net (189 trades, win 54.5%, max DD 3.1%, skipped 17)

206 breakouts in-window, 189 traded, gross $1.0204 / net $0.9919, mean
PnL net −0.04%/trade. **Identical to Phase 2 in every reported number.**
Month-end equity matches Phase 2 (Jul 2025 $1.0045 → Nov 2026 $0.9919).
Return on deployed: 1x framework, single $1 account, no lives — not
applicable (the Phase 4 deployed-capital caveat concerned 20x lives).

### S5 triple-sweep fade — $0.9793 net (1,658 trades, win 43.8%, max DD 5.5%, skipped 8,143)

9,801 signals, 1,658 traded, gross $1.2490 / net $0.9793, mean PnL net
−0.01%/trade. **Identical to Phase 2 in every reported number.**
Month-end equity matches Phase 2 (Jul 2025 $0.9922 → Nov 2026 $0.9793).
The gross edge (+$0.2490) is still entirely consumed by fees
(1,658 × 0.15% ≈ $0.27 of cost at 10% size).

## 4. Verification

- **Accounting identity** (Σ size × pnl_net = final capital − $1):
  S1 diff 0.000000, S8 diff −0.000000, S4 diff 0.000000, S5 diff −0.000000.
- **S4/S5 reproduction:** trade lists are identical to Phase 2's
  (`diff` on sorted CSVs empty) and equity curves identical.
- **S1 code fidelity:** the diagnostic daily-grid rerun reproduces Phase 2's
  42 S1 signals exactly (set match, no differences either way).
- **S1/S8 signal file:** `signals_s1.json` (11 signals, 3-slot grid).
- **Run:** `group_b.py`, log `group_b.log`, ~4 min, venv python,
  `nice -n 10`, run after the 21:00 WIB live scan window (started 22:13 WIB)
  to avoid heavy compute at the scan slots. S4/S5 were first reproduced in
  a staged run (`group_b_s45.py`, log `group_b_s45.log`) before the full run.

## 5. Open flag for the coordinator

An unrelated file appeared in this shared folder during the run window:
`trades_s1_3slot_phase6.csv` (138 trades, written ~13:58 UTC by another
group's worker, alongside `trades_wa/wb/wc_phase6.csv` and the N-group
files). It disagrees sharply with this group's verified S1 3-slot result
(8 trades). This group's result was **not** taken from that file and was
verified by exact Phase 2 reproduction on the daily grid; the coordinator
should check which definition/gates that file used before anyone cites
either number. (Its companion `equity_s1_3slot_phase6.csv` is likewise
not this group's output.)

## Files

- Report: `~/workspace/gate-scanner/research/phase6/group-b-control-survivors-2026-11-27.md`
- Code: `~/workspace/gate-scanner/research/phase6/group_b.py`
  (log `group_b.log`; staged S4/S5 run `group_b_s45.py` / `group_b_s45.log`;
  diagnostic `group_b_diag.py` / `group_b_diag.log`, plus
  `signals_s1_daily_diag.json`, `stats_daily_diag.json`,
  `stats_3slot_diag.json`)
- Trades: `trades_s1_control.csv`, `trades_s8_w80.csv`,
  `trades_s4_channel_fade.csv`, `trades_s5_triple_sweep.csv`
- Equity curves: `equity_s1_control.csv`, `equity_s8_w80.csv`,
  `equity_s4_channel_fade.csv`, `equity_s5_triple_sweep.csv`
- Signals: `signals_s1.json` (11 signals, 3-slot grid)
- Summary: `summary.json`
