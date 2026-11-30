# Phase 6 — Group D: weighted variants of S1 (W-A / W-B / W-C) — 2026-11-27

**Worker:** backtest group D. **Status:** complete. Paper trade only, no real money, no scanner changes.
**Framework:** Phase 2 baseline with the one specified change — decision grid is
3 slots/day (04:15 / 13:15 / 21:00 WIB) instead of Phase 2's daily midnight grid.
1x, $1 per strategy in separate accounts, 10% of equity per position, ladder
(1 concurrent below $2, +1 per doubling, cap 6), 0.15% round-trip fees, 24 coins,
1 Jul 2025 → 25 Nov 2026 (Sep 2024–Jun 2025 warmup/training only), chronological,
no lookahead. **S1 control below is re-run on the same 3-slot grid** so the
gained/lost counts isolate the reweighting; it is NOT a rerun of Phase 2's
daily-grid adaptation (see §4 for why its number differs from $0.9839).

## 0. Headline result

| Variant | Final net | Gross | Trades | Win rate | Max DD | Skipped | Signals gained / lost vs S1 |
|---|---|---|---|---|---|---|---|
| S1 control (3-slot grid) | **$0.9643** | $0.9879 | 138 | 35.5% (49/138) | 5.85% | 137 | — |
| W-A ratio-only | **$0.9605** | $0.9957 | 266 | 38.7% (103/266) | 8.27% | 373 | **+377 / −13** |
| W-B component swap | **$0.9370** | $0.9607 | 157 | 34.4% (54/157) | 8.43% | 159 | **+51 / −10** |
| W-C both | **$0.9965** | $0.9985 | 46 | 45.7% (21/46) | 1.98% | 22 | **+14 / −221** |

**Verdict: no variant beats S1 by more than noise.** W-C is the closest to
breakeven ($0.9965) and has the best win rate and lowest drawdown, but on only
46 trades: +$0.0322 over the same-grid S1 control is ~1σ (per-trade net-PnL
SD 3.03%, approx. 1σ final-capital SE ≈ $0.021 for W-C, $0.033 for S1), and its
win-rate edge over S1 is z = 1.23 (not significant). Against the Phase 2
$0.9839 benchmark W-C is only +$0.0126 — and that comparison mixes in the grid
change (the same-grid S1 control itself is −$0.0196 below Phase 2). W-A trades
~2x as often as S1 for a worse net final (gross improves to $0.9957 but fee
drag from 266 trades eats it: net −$0.0038 vs control). W-B is worst on every
headline except trade count. All three variants still finish below $1, like S1.

## 1. Results per variant

### S1 control (3-slot grid, live rules — the comparator)
- Final net **$0.9643**, gross $0.9879, 138 trades, 49 wins (35.5%),
  mean net PnL/trade −0.259%, max DD 5.85%, skipped 137.
- 36,864 test rows (24 coins × 1,536 slots); 1,821 reached conf ≥ 68;
  275 signals passed all gates (138 traded, 137 skipped by the simulator:
  max-concurrency 1 while equity < $2, or same coin already open).
- 6-coin subset (fresh $1): $1.0009, n=30, win 40.0%. BTC/BNB-only: $1.0005, n=2.
- Gate failures (first-failure order): conf<68: 35,043 (of which 2,717 were
  anchor-cap kills — pre-cap conf ≥68, post-cap <68); exp<1.5%: 345;
  exp/SL<1.0: 1,090; EV≤0: 107; monthly-bias block: 4.
- ML off (prev-month walk-forward acc < 50%, cap-65 applied) on 14,714/36,864
  rows (39.9%) — same for all variants, since the ensemble is shared.

### W-A — ratio only (ML 20 / S/R 25 / structure 40 / funding-OI 15)
- Final net **$0.9605**, gross $0.9957, 266 trades, 103 wins (38.7%),
  mean net PnL/trade −0.148%, max DD 8.27%, skipped 373.
- 639 signals (3,473 reached conf ≥ 68). Gained 377 signals vs S1, lost 13,
  0 side flips. The structure-40 weight pushes far more rows over the Tier-1
  bar — but 7,747 rows that reached conf ≥ 68 pre-cap were killed by the
  anchor cap (vs 2,717 for S1), and the extra 128 traded positions roughly
  doubled fee drag. Mean PnL/trade improved vs S1 (−0.148% vs −0.259%) yet
  net final is worse: the reweighting buys a slightly better average trade
  at the cost of ~2x the trades.
- 6-coin subset: $0.9879, n=76, win 39.5%. BTC/BNB-only: $0.9984, n=12.
- Gate failures: conf<68: 33,391 (anchor-cap kills 7,747); exp<1.5%: 555;
  exp/SL<1.0: 2,032; EV≤0: 166; bias block: 81.

### W-B — components only (ML 35 / S/R 30 / structure 20 / downside-rank 15)
- Final net **$0.9370**, gross $0.9607, 157 trades, 54 wins (34.4%),
  mean net PnL/trade −0.411%, max DD 8.43%, skipped 159.
- 316 signals (1,907 reached conf ≥ 68). Gained 51, lost 10, 0 side flips.
  The downside-rank slot (top-decile big_down → +15 SHORT, bottom-decile →
  +15 LONG, else +7 each) barely moves the score: only 51 new signals and a
  worse outcome on every headline. Consistent with the component's fresh-data
  collapse (0.539/0.511) — as a 15% tilt inside S1 it does not rescue the
  signal, it just reshuffles it.
- 6-coin subset: $0.9879, n=36, win 36.1%. BTC/BNB-only: $1.0008, n=4.
- Gate failures: conf<68: 34,957 (anchor-cap kills 2,857); exp<1.5%: 374;
  exp/SL<1.0: 1,087; EV≤0: 111; bias block: 19.

### W-C — both (ML 15 / S/R 20 / structure 25 / downside-rank 15 / pattern 15 / HAR +10)
- Final net **$0.9965**, gross $0.9985, 46 trades, 21 wins (45.7%),
  mean net PnL/trade −0.072%, max DD 1.98%, skipped 22.
- 68 signals (843 reached conf ≥ 68). Gained 14, lost 221, 0 side flips.
  W-C is mostly a filter that says no: ML 15 + pattern-or-nothing + no
  funding points makes conf ≥ 68 rare, so it keeps only 54 of S1's 275
  signals and adds 14. The 46 traded are the highest-win-rate, lowest-DD
  set in this group — but n=46 is too small to call it an edge (z=1.23 on
  win rate; +$0.032 ≈ 1σ on final capital), and it still loses money net.
- Pattern agreement fired on 18,050/36,864 rows (49.0%) — S5 signals are
  frequent (6,108 long + 3,735 short in-window), so the pattern component is
  a weak filter; the binding constraint is the low ML weight. HAR top-quartile
  boost fired on 419/2,444 BTC rows (similar rates elsewhere) and was applied
  before the cap-65/anchor caps (see §5.3).
- 6-coin subset: $0.9963, n=10, win 40.0%. BTC/BNB-only: $1.0018, n=4
  (n=4 — meaningless on its own, reported only because the spec asks).
- Gate failures: conf<68: 36,021 (anchor-cap kills 1,164); exp<1.5%: 185;
  exp/SL<1.0: 569; EV≤0: 18; bias block: 3.

## 2. What the reweighting actually changed (signal level)

- **W-A** is a volume story: structure 40 roughly doubles the conf-≥68
  candidate pool (3,473 vs 1,821) and the signal pool (639 vs 275). 377
  gained signals, only 13 lost — almost a superset of S1. The anchor cap is
  what stops it being larger (7,747 kills).
- **W-B** is a near-null: 51 gained / 10 lost. The downside-rank tilt moves
  few rows across the 68 bar either way.
- **W-C** is a strict filter: 221 of S1's 275 signals lost, 14 gained. Its
  traded set overlaps S1's heavily on the kept signals, so its better win
  rate comes from *which* S1 signals it drops, not from new signal — and
  with n=46 the improvement is inside noise.
- **No side flips in any variant** (0/0/0): no slot changed LONG↔SHORT.
  Reweighting changes *whether* a slot trades, never its direction here.

## 3. Method (so the run is reproducible and auditable)

- **Shared base pass (one computation, reused by all four scorings):** per
  coin, on the 3-slot grid — 10 scanner ML features at slot bars; monthly
  ensemble refits (XGB 120 trees depth 3 + LightGBM + LogReg, soft vote,
  expanding window, purge 48h, walk-forward accuracy gate on the previous
  month's rows, ≥50% or ML off); downside-rank LogReg per coin per month
  (same refit rule, big_down = next-24h ≤ −3%, p10/p90 cutoffs from that
  month's training-window predicted probs); monthly S/R anchor as-of the slot
  (see §4); Log-HAR 250-day rolling forecasts from 15m RV; S4 breakout list
  (322 breakouts, `channel_test.detect()` on 1h); S5 sweep signals
  (6,108 long + 3,735 short, verbatim bakeoff triple logic, window extended
  3 days before 1 Jul 2025 so the first slots have a full 24h lookback).
  The ML ensemble, downside model, anchor, HAR and pattern lists are
  identical across S1/W-A/W-B/W-C — only the score function differs.
- **Scoring:** per spec §3, with the live-rule mapping in §4. Tier-1 gates
  (conf ≥ 68, exp ≥ 1.5%, exp/SL ≥ 1.0, EV > 0, monthly bias agrees or
  neutral), stops (v3 wick + v9 OB + v10 vol-scaled, `gate_scan.py`
  formulas, vol factor from own + BTC/ETH/BNB market ratio at the slot bar),
  ladder exits (TP1 1.5R 40% / TP2 2.5R 35% / TP3-or-time-stop 25%, 24h),
  simulator (`bakeoff.simulate`, 10% sizing, ladder concurrency, 0.15% fees).
- **Files:** `group_d_stage_a.py` (base pass, per-coin cache in `cache/`),
  `group_d_stage_b.py` (scoring + simulation), `group_d_patch.py` (one-row
  boundary fix, §6), `har_util.py` (Log-HAR + validation).

## 4. The S1 control is the live-rules S1, not Phase 2's adaptation — read this before comparing to $0.9839

Phase 2's bake-off S1 (42 signals, $0.9839) used three adaptations that the
Phase 6 spec replaces with the live rules: (a) S/R was a 24h-mean proxy
(+15 to the VWAP side only, no monthly levels); (b) the monthly-bias gate was
a 30d-return ±5% proxy; (c) the anchor cap was not applied. The spec defines
S1 by the live `gate_scan.py` rules, so this run implements those:

- **Monthly S/R from klines:** monthly OHLC built from 1h bars up to the
  entry bar only; swing months → levels; nearest level touched within 0.35%
  in the last 1,000 bars gives N/kind/level; anchored VWAP from the touch
  bar. Level branch = full S/R weight, VWAP fallback = half weight.
  Verified: vectorised anchor matches a brute-force recomputation (levels
  via `gate_scan.monthly_levels` + manual touch scan) exactly on 6 sampled
  rows (N, kind, level, VWAP).
- **Monthly bias gate:** from the anchor (support holding / resistance broken
  → LONG; support broken / resistance holding → SHORT; no anchor → NEUTRAL),
  not the ret30 proxy.
- **Anchor cap applied:** conf capped at 67.9% when no anchor or N > 168h.
  It is the single biggest gate in this run (1,164–7,747 kills per variant).
- **Funding guardrail:** no-op — no funding/OI data exists in spot klines
  (funding-neutral, as in Phase 2). The funding/OI *scored* component is the
  +7-each fallback in S1/W-A, replaced in W-B/W-C per spec.

Consequence: S1-on-3-slot-grid ($0.9643, 138 trades) differs from Phase 2
($0.9839, 33 trades) through grid (3 slots vs daily) *and* rules (live S/R +
bias + anchor cap). The gained/lost counts above are vs the same-grid live
control and are the clean reweighting comparison; the Phase 2 number is a
reference only, not the comparator.

## 5. Ambiguities in the spec — literal readings adopted (flagged, not improvised)

1. **Slot entry bar (closed-bars-only):** the :15 slots' current hour bar is
   unclosed at slot time, so the entry bar is the last *closed* 1h bar:
   04:15 WIB → 20:00 UTC bar, 13:15 WIB → 05:00 UTC bar, 21:00 WIB → 13:00
   UTC bar (closes exactly at 14:00 UTC). Entry price = that bar's close;
   entry_ts follows Phase 2's convention (bar open time).
2. **S/R weight mapping:** the bakeoff's +15 proxy is the live rule's VWAP
   fallback, so the level branch takes the full variant weight and the VWAP
   fallback half of it (S1 30/15, W-A 25/12.5, W-B 30/15, W-C 20/10). This
   makes the rules-only maxima W-A 25+40+7 = 72 (spec §3.2 says 80 — the
   difference is the funding fallback, +7 each, not +15 to a side) and W-C
   20+25+15+15 = 75 (+10 HAR = 85, as spec §3.4).
3. **W-C HAR boost ordering:** the +10 is added to the winning side's score
   *before* the cap-65 and anchor caps, so the caps still bind when ML is
   off — this is the only reading consistent with §3.4's "the 65 cap still
   binds". If the boost were applied after the caps, ML-off rows could reach
   75 and pass Tier-1 without ML.
4. **Monthly bias gate** uses the live monthly bias (§4), not Phase 2's
   ret30 ±5% proxy.
5. **ML/downside training rows are slot rows** (3/day, overlapping 24h
   labels), not Phase 2 daily rows — the direct consequence of the grid
   change. Monthly refits, purge 48h, and the walk-forward gate are otherwise
   identical to Phase 2.
6. **Pattern window:** a pattern signal counts if its *bar-close* time
   (S4 breakout-bar close, S5 15m-bar close) falls in (slot − 24h, slot].
   Both directions agreeing in 24h → +0 to both sides (per spec).
7. **HAR quartile:** top quartile of the *trailing-90-day* forecast
   distribution strictly before the coin-day; ≥30 prior forecasts required,
   else no boost. First 250-day forecasts 2025-06-01, so early-July slots use
   ~30 values.
8. **Downside deciles:** per coin per month, cutoffs = p10/p90 of that
   month's *training-window* predicted probabilities (not test-window).
9. **S5 window** extended 3 days before 1 Jul 2025 (§3) so the first slots
   have a full 24h pattern lookback; S4 detect() runs on full history but
   only breakout-bar times in the window count.
10. **S/R fallback when no anchor:** anchored VWAP over the last 1,000 bars
    (live behaviour); bias NEUTRAL.

## 6. Verification

- **Log-HAR:** reimplementation reproduces the published BTC 500-day
  `loghar` forecasts *exactly* (max abs err 0.000000, n=293) before use at
  the spec's 250-day window.
- **Anchor:** vectorised computation matches brute-force recomputation on
  6 sampled rows (N, kind, level, VWAP all exact).
- **Accounting identity:** Σ(size × pnl_net/100) = final_net − $1 to
  ≤1.2e-15 per strategy (S1 −5.6e-16, W-A −1.1e-15, W-B −1.2e-15,
  W-C +2.5e-16) — verified to 4 decimals as required (in fact to 15).
- **Boundary fix:** the Jul-1 04:15 WIB slot (30 Jun 21:15 UTC) fell before
  the UTC month grid, leaving p_long NaN for 1 row/coin (24 rows). Patched
  with July's own refitted models (`group_d_patch.py`); the re-run changed
  no headline number (all 24 rows fail conf<68 / anchor cap) and the
  candidate arithmetic now reconciles exactly (e.g. S1: 36,864 rows −
  35,043 conf<68 = 1,821 conf-≥68; 1,821 − 345 − 1,090 − 107 − 4 = 275
  signals = 138 traded + 137 skipped).
- **No lookahead by construction:** every input (features, ML/downside
  training rows, monthly levels, HAR forecasts, pattern signals) uses bars
  closed at or before the slot; thresholds come from training/trailing data
  only. One deliberate note: S4 `detect()` is run on the full 1h series,
  but only breakout bars (observable at their close) and their fade
  direction are used, and channel formation precedes the breakout bar by
  construction; outcomes are never used.

## 7. Files

- Report: `~/workspace/gate-scanner/research/phase6/group-d-weighted-variants-2026-11-27.md` (this file)
- Trade lists: `~/workspace/gate-scanner/research/phase6/trades_s1_3slot_phase6.csv`, `~/workspace/gate-scanner/research/phase6/trades_wa_phase6.csv`, `~/workspace/gate-scanner/research/phase6/trades_wb_phase6.csv`, `~/workspace/gate-scanner/research/phase6/trades_wc_phase6.csv`
- Equity curves: `~/workspace/gate-scanner/research/phase6/equity_s1_3slot_phase6.csv`, `~/workspace/gate-scanner/research/phase6/equity_wa_phase6.csv`, `~/workspace/gate-scanner/research/phase6/equity_wb_phase6.csv`, `~/workspace/gate-scanner/research/phase6/equity_wc_phase6.csv`
- Signal records (with conf, sl, exp, p_long, pattern/HAR flags):
  `~/workspace/gate-scanner/research/phase6/signals_s1_3slot_phase6.json`, `~/workspace/gate-scanner/research/phase6/signals_wa_phase6.json`, `~/workspace/gate-scanner/research/phase6/signals_wb_phase6.json`, `~/workspace/gate-scanner/research/phase6/signals_wc_phase6.json`
- Summary: `~/workspace/gate-scanner/research/phase6/summary_group_d.json`
- Code + per-coin cache: `~/workspace/gate-scanner/research/phase6/group_d_stage_a.py`, `~/workspace/gate-scanner/research/phase6/group_d_stage_b.py`, `~/workspace/gate-scanner/research/phase6/group_d_patch.py`, `~/workspace/gate-scanner/research/phase6/har_util.py`, `~/workspace/gate-scanner/research/phase6/cache/*.npz` (24 coins)

## 8. Bottom line for the coordinator

Reweighting S1 does not rescue it. W-A doubles the trade count for a worse
net final; W-B's downside-rank tilt is a near-null that loses the most;
W-C filters down to 46 trades, the best win rate (45.7%) and the smallest
drawdown (1.98%) in the group, and the only final within a cent of breakeven
($0.9965) — but the gain over the same-grid control (+$0.032, z=1.23) is
inside noise on n=46, and it still finishes below $1. None of the three
beats the S1 control, let alone the Phase 2 $0.9839, by more than noise.
