# Phase 7 worker 1 — scanner-logic trigger event list

## Deliverable

`events_scanner.jsonl` — **10,108 events** over 1,179,648 evaluated 15m candles
(24 coins × 49,152 candles each, trading window 1 Jul 2025 00:00 UTC →
25 Nov 2026 00:00 UTC; first event 2025-07-02T07:00:00Z STRK LONG, last
2026-11-18T17:45:00Z). Exact schema, `lev` always 20, sorted by (ts, coin).
Per-event diagnostics (conf, exp, ratio, N, bias, reversal score, ob_x,
tier, rank, expectancy, tp3 source, …) are in `diag_<COIN>.jsonl`;
per-coin counters in `diag_<COIN>_summary.json`. Code: `common.py`,
`prep.py`, `build.py`, `validate.py`, `merge.py`; frozen models +
arrays in `prep/`.

## Trigger definition (verbatim, as assigned)

The live `gate_scan.py` entry criteria, evaluated on every 15m candle —
fire on the first 15m candle where a coin passes. All must hold:

- confidence ≥ its rank tier's bar
- exp/SL ratio ≥ the tier bar
- fresh anchor N ≤ 168h
- monthly bias agrees with the side
- no v5 reversal hard-block (signal C true AND score ≥ 2)
- not late_block (ob_distance_x_exp ≤ 4.0)

One open position per coin is enforced by the ENGINE, not here — this
list contains EVERY passing candle, including consecutive ones.

Tier bars (from `gate_scan.py` TIERS): Tier 1 (rank 1–25): conf ≥ 68%,
exp ≥ 1.5%, ratio ≥ 1.0. Tier 2 (rank 26–50): conf ≥ 75%, exp ≥ 3.0%,
ratio ≥ 1.25, 7d vol ≥ $50M, spread ≤ 0.05%. Tier 3 (rank 51–100):
conf ≥ 80%, exp ≥ 5.0%, ratio ≥ 1.5, 7d vol ≥ $20M, spread ≤ 0.05%.
Tier 4 (rank 101–200): flat Tier 2 bar with a $10M floor.

SL/TPs exactly as `gate_scan.py`: v3 wick SL (1.5× ATR(14) vs p90
72h adverse wick + 0.5× ATR, floor 0.5%), v10 vol scaling
(× clip(max(own, market), 1.0, 2.5)), round-number nudge, v9
order-block stop (only if the wider stop still affords the tier ratio,
else wick SL stands with ob_gap_flag). TP1 = entry ± 1.5×SLdist,
TP2 = entry ± 2.5×SLdist, TP3 via `tp3_level` (further of 24h target
and TP2, or the prior daily swing when within 1.5× TP2 distance).
Entry = the triggering 15m candle's close; ts = its close time (UTC ISO).

## Frozen-model approximation (required, documented prominently)

`scan_contract` retrains the XGBoost + LightGBM + LogisticRegression
ensemble on every call; retraining on every 15m candle is infeasible.
Each coin's ensemble was trained **once on the warmup window
(Sep 2024–Jun 2025, 7,176 rows)** and **frozen** for all trigger
evaluations in the trading window. Walk-forward accuracy / baseline are
likewise frozen (same 60/75/90% folds with 10% test windows as
`ml_direction`). The live scanner retrains per scan, so this slightly
understates adaptivity. The frozen model is the identical ensemble
(same hyperparameters, same feature definitions) — validated exactly:
on BTC's first 1,200 warmup candles my walk-forward accuracy is
0.612121…, identical to `ml_direction`'s (diff 0.0), and the vectorised
features match a direct transcription of `ml_direction`'s feature loop
to ≤ 2e-11 on every coin.

Frozen walk-forward accuracy is barely above a coin flip on every coin
(0.465–0.554). Nine coins score **below 0.50**, so the scanner's own
rule switches their ML weight off and caps confidence at 65 — below
every tier bar — and they can never fire (see "Coins with no events").

## Rank rule (exact)

Per coin per DAY: trailing 7d volume = sum(close × volume) over the
last 7 **completed** daily candles (daily candles resampled from 1h),
as of 00:00 UTC on that day; coins ranked across the 24-coin universe,
1 = highest volume. **Every coin ranks 1–24 on every day, so every
evaluation is Tier 1** (conf ≥ 68, exp ≥ 1.5, ratio ≥ 1.0); Tier 2/3/4
bars, volume floors and spread floors never bind in this universe.
Rank ranges among actual events: BTC 1, ETH 1–2, SOL 3–4, TAO 4–11,
STRK 5–22, LINK 6–10, ARB 6–13, FET 9–12, FIL 10–12, INJ 10–21,
PENDLE 10–21, RENDER 10–18, THETA 17–24, POLYX 19–24, SAND 19–21.

## Spread and funding handling (explicit, not silent)

- **Spread:** historical spread is not in the candle data. No spread
  condition is applied, and none needs to be: Tier 1 has
  `spread_max = None`, and no coin ever leaves Tier 1 (see rank rule).
  Had a coin reached Tier 2/3 there would have been no data to test
  spread ≤ 0.05% against — that case never arises here.
- **Funding (funding-neutral, exactly like the Binance scanner):**
  funding_pct = 0.0, funding_cost_24h_pct = 0.0, oi_change = 0.0, the
  funding guardrail never fires, v5 signal A is always False
  (funding_hist empty), crowd neutral. Net move = directional expected
  move − 0.15% round-trip fees only.

## Method (no lookahead)

At a 15m candle closing at T: the 1h window is the last 1,000 1h
candles with close ≤ T; 4h and daily are completed buckets only;
monthly levels come from completed daily candles only; the ML feature
row for an hour uses 1h candles with index ≤ that hour. Features are
recomputed only on 1h boundaries (only the live price — the 15m close —
changes within the hour). Data: Binance-vision klines, verified
complete with zero gaps for all 24 coins; 1h close = :45 15m close and
resampled 4h = provided 4h files, both exact. The hourly state is
assembled from the real helpers wherever feasible (`monthly_levels`
per day, `order_blocks` per 4h block, `reversal_signals` per 4h block
both directions, `apply_ob_stop` / `ob_lateness` / `tp3_level` /
`anchor_cap` / `vol_factor` per evaluation, `prior_daily_swing` on
pass only); numpy equivalents cover vol_ratio, ATR(14), RSI(14),
directional 24h-move medians, anchor-N search, anchored VWAP and p90
wicks. 1h/4h FVGs are not computed: in `scan_contract` they feed
display-only warnings and no gate reads them.

Two exactness fixes found by validation and applied (see Validation):
(1) `gate_scan` takes medians as `sorted(x)[len(x)//2]` (upper middle
for even lengths); `np.median` averages the two middles and disagreed
by up to 0.04 on expected moves — all medians now use the upper-middle
rule. (2) RSI(14) for the score is computed with `gate_scan.rsi`'s own
sequential summation: the numpy rolling RSI differed in the last
~1e-11, which flipped the 45/55 branch when RSI sat exactly on 45
(observed on OP 2026-03-05: 44.999999999992 vs 45.00000000000001, a
10pt confidence gap). The ML feature RSI stays the numpy version
(diff ~1e-11, no effect on p_long).

## Results

Total: **10,108 events** — LONG 6,679, SHORT 3,429.

| coin | events | LONG | SHORT | coin | events | LONG | SHORT |
|------|--------|------|-------|------|--------|------|-------|
| STRK | 1,788 | 1,383 | 405 | TAO | 745 | 687 | 58 |
| PENDLE | 1,237 | 428 | 809 | THETA | 696 | 668 | 28 |
| SOL | 1,199 | 683 | 516 | INJ | 605 | 398 | 207 |
| LINK | 1,020 | 675 | 345 | POLYX | 454 | 454 | 0 |
| ARB | 901 | 334 | 567 | RENDER | 330 | 283 | 47 |
| FET | 350 | 190 | 160 | FIL | 278 | 276 | 2 |
| ETH | 322 | 120 | 202 | BTC | 99 | 16 | 83 |
| SAND | 84 | 84 | 0 | | | | |

Events by month: Jul 2025: 449, Aug: 1,155, Sep: 1,070, Oct: 661,
Nov: 693, Dec: 629, Jan 2026: 192, Feb: 28, Mar: 245, Apr: 555,
May: 523, Jun: 276, Jul: 1,440, Aug: 385, Sep: 560, Oct: 1,025,
Nov (to 18th): 222.

Gate funnel over 1,179,648 evaluations (each gate counted
independently): anchor fail 751,868 (63.7%), confidence fail 1,118,163
(94.8%), exp fail 151,274 (12.8%), ratio fail 790,618 (67.0%), bias
fail 146,677 (12.4%), reversal fail 10,775 (0.9%), late fail 180,273
(15.3%). The binding constraints are confidence and the anchor: the
monthly anchor is stale (N > 168h) or missing almost two-thirds of the
time. OB stop used in 925 events; ob_gap_flag (wick stop stands
unprotected below supply/demand) in 7,446 events.

## Coins with no events (computed, not missing)

Nine coins produced **zero** events, all for the same structural
reason: their frozen walk-forward accuracy is below 0.50, so
`scan_contract`'s own rule applies no ML weight and caps confidence
at 65, below the Tier 1 bar of 68 — they fail the confidence gate on
all 49,152 candles each. Frozen acc: BNB 0.4960, IMX 0.4928,
AXS 0.4905, OP 0.4900, QNT 0.4895, UNI 0.4840, AR 0.4788,
PEPE 0.4663, AAVE 0.4649. No coin's events "could not be computed":
all 24 coins ran to completion (1,179,648 evaluations).

## Deviation note (for the parent to confirm)

The task's enumerated criteria are the six gates above. `scan_contract`'s
`actionable` additionally requires expectancy > 0 when ML is
applied. That gate was **not** applied here, per the task's list — but
it would not have changed anything: **0 of the 10,108 events fail
EV > 0** (with acc > 0.46 the scanner's EV formula,
acc×1.5R − (1−acc)×R, is positive whenever the ratio gate passes).
Each event's expectancy is recorded in its diag record.

## Validation (validate.py, validation.json)

- V1 feature equivalence: vectorised ML features vs direct
  transcription of `ml_direction`'s loop — max diff 2.0e-11 (all coins).
- V2 fold-accuracy equivalence: BTC 1,200-candle warmup slice — mine
  0.612121… vs `ml_direction` 0.612121…, diff **0.0**.
- V3 end-to-end vs REAL `scan_contract` (mocked data layer, frozen-ML
  patch, 1m price = 15m close, fetch raising = funding-neutral):
  **195/195 points, 0 mismatches** — side, confidence, exp/net move,
  ratio, SL, TP1/TP2/TP3 (max relative price diff 1.6e-13), N, bias,
  reversal block, late block, ob distance, and all seven gate
  booleans agree. Event decisions: 75 mine / 75 scan / 75 both,
  0 mine-only, 0 scan-only. (First run caught the median and RSI
  issues above: 62/195 mismatched then, all numeric, event decisions
  already identical.)
- V4 OB selection: my selection over real `order_blocks` output vs
  real `ob_stop_for` — 200/200 match.
- V5 vol_ratio / RSI: numpy vol_ratio vs helper max diff 4.0e-13;
  exact RSI vs `rsi()` diff **0.0** (60 random hours).
- V6 hand spot-checks (3 events re-verified straight from the raw
  monthly zips — entry == 15m close, SL/TPs on the correct side,
  tier bar met):
  - BTC 2025-11-08T13:00:00Z SHORT entry 102065.14, raw 15m close
    102065.14, conf 72.9, exp 1.93, ratio 1.07, N 130, bias SHORT.
  - ETH 2025-11-02T21:15:00Z SHORT entry 3851.24, raw 15m close
    3851.24, conf 75.8, exp 2.47, ratio 2.56, N 121, bias SHORT.
  - SOL 2026-12-17T08:30:00Z LONG entry 127.3, raw 15m close 127.3,
    conf 75.7, exp 2.57, ratio 1.21, N 17, bias LONG.

## Files

- `events_scanner.jsonl` — the event list (this worker's deliverable)
- `worker-scanner.md` — this report
- `common.py`, `prep.py`, `build.py`, `validate.py`, `merge.py` —
  pipeline code
- `prep/` — per-coin arrays (`<COIN>.npz`), frozen models
  (`<COIN>_model.pkl`), prep metas with frozen acc/base
- `events_<COIN>.jsonl`, `diag_<COIN>.jsonl`,
  `diag_<COIN>_summary.json` — per-coin outputs
- `validation.json`, `prep_summary.json` — validation + prep summaries

Note: this directory also holds sibling Phase 7 workers' files
(engine, pattern triggers); this worker's files are the ones listed
above — `events_<COIN>.jsonl` (24 coins), `diag_*`, `prep/`,
`prep.py`, `build.py`, `common.py`, `validate.py`, `merge.py`,
`events_scanner.jsonl`, `worker-scanner.md`.
