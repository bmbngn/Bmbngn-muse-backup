# Phase 10 — Follow-up Validations: Funding-Filter Basis Test + Bearish Harami Fresh-Data Test

**Date:** 2026-11-28
**Status:** DONE — both items closed, both fail.
**Worker reports:** [worker-funding-filter.md](sandbox://workspace/gate-scanner/research/phase10/worker-funding-filter.md) · [worker-harami.md](sandbox://workspace/gate-scanner/research/phase10/worker-harami.md)
**Data:** `~/workspace/gate-scanner/research/phase10/` (worker reports, results JSONs, scripts)

Phase 8 and Phase 9 each left exactly one follow-up candidate open. Phase 10 tests both. Both fail.

- **Item A — funding filter:** no variant beats the static hold's +0.65%/yr; the best loses −3.21%/yr. The funding-filter follow-up is closed.
- **Item B — Bearish Harami:** the in-sample edge collapses on fresh coins (flat ~+1pp at every timeframe vs +1.7→+6.4pp in-sample), and the SHORT trade loses money net of fees at 15m/1h in both datasets. Do not trade it.

---

## Item A — Funding-filter basis test

### Question
Phase 8 closed the static basis hold (long spot + short perp, enter once, hold the 180-day window, exit once) at **+0.65%/yr pooled net**, and flagged only one follow-up: a version with a funding filter/exit rule. Does filtering beat the static hold?

### Rules (fixed in writing before running)
All three variants use the same Phase 8 data (Gate funding history, window 2026-06-01 → 2026-11-27, 180 days), the same costs (0.19%/leg; 0.38% / 0.58% / 1.00% round-trip sensitivities), the same price-weighting, and chronological decisions only (a funding rate is known only after its settlement prints).

| Variant | Rule |
|---|---|
| **V1 exit-on-negative N=3** | Exit the hedge after 3 consecutive negative settlements; re-enter on the first positive settlement. |
| **V2 above trailing 30d median** | In iff the latest funding ≥ trailing 30-day median (flat June warmup); out when it falls below. |
| **V3 weekly top-5 rotation** | Each Monday 00:00 UTC, hold the hedge only on the top-5 coins by trailing 7-day mean funding, equal-weight; 25 rebalances. |

### Engine validation
An always-in run reproduces the Phase 8 static hold at pooled **+0.637%/yr vs +0.65%** (max per-coin diff 0.037pp). The engine is faithful; the variants are judged on the same footing.

### Results — pooled net annualized yield

| Variant | Net ann. base (0.38% RT) | Mid (0.58%) | Stress (1.00%) | Pooled MTM max DD | Pooled eq. max DD | Entries | Legs |
|---|---|---|---|---|---|---|---|
| Static hold (Phase 8) | **+0.65%** | +0.24% | −0.61% | 0.17% | 0.47% | 24 | 48 |
| V1 exit-on-negative N=3 | −13.02% | −21.64% | −39.73% | 0.18% | 6.37% | 509 | 1,018 |
| V2 above 30d median | −52.62% | −82.04% | −143.83% | 0.16% | 25.89% | 1,738 | 3,476 |
| V3 weekly top-5 rotation | −3.21% | −8.00% | −18.07% | 0.68% | 1.92% | 59 | 118 |

**No variant beats +0.65%/yr. Not one is even positive at base costs.** V3 is the least bad by a wide margin and still loses 3.86pp/yr against the static hold.

### Why the filters lose — it is structural, not tuning
Funding is capped at +0.03%/day for every coin, so one 0.38% round trip costs **12.7 days of maximum funding**. V1 (21.2 round trips/coin) would need to save ~269 days of funding inside a 180-day window; V2 ~920 days. The filters do work directionally — V1/V2 collect ~2× the static gross funding, and V1 cuts SAND's gross bleed from −12.63% to −4.83% — but the gain is ~+0.95pp over the window against 8.06pp (V1) / 27.52pp (V2) of turnover. V2 churns because the trailing median IS the +0.0100% cap for top coins, so any dip flips it out and the next cap print flips it back in. V3 holds the right coins (THETA 20/25 weeks, AR 19/25) and its portfolio gross is the best (5.91%/yr annualised), but one round trip costs ~1.8× a maximum-funding week, so 59 round trips still exceed collections.

### Small-account feasibility (best variant, V3)
$1 infeasible (same $3 Gate spot-minimum blocker as Phase 8). $10 infeasible as designed (5 simultaneous $3 spot legs = $15 spot; $30.83 at 1x / $20.83 at 3x by Phase 8 worker C's formula) — and it loses money at any size (~−$0.80/yr on a $30.83 account deploying $25). Best single-coin outcome anywhere is V1/THETA +3.70%/yr → +$0.11/yr on a $3 deployment, ex-post cherry-pick only.

### Verdict — Item A
**The funding filter does not beat the static hold (+0.65%/yr).** Every filter saves ~1pp of funding and pays 8–28pp in turnover. The funding-filter follow-up is closed, and with it the Phase 8 thread: the basis trade is done as a research line.

---

## Item B — Bearish Harami fresh-data validation

### Question
Phase 9 found Bearish Harami positive on all four timeframes (+1.69pp at 15m, +2.78pp at 1h, +4.15pp at 4h, +6.40pp at 12h over base) — but that is in-sample: the pattern was picked *because* it looked good on that data. Does it survive fresh data, and does a ~52% direction call survive trading costs?

### Detector check (reproduction first)
The exact Phase 9 rules (definitions.md, amendment v2) were re-run on the original 24 coins: **1h and 12h reproduce Phase 9 exactly per-coin** (1h n=4,313, pos 0.5380; 12h n=350, pos 0.5896); 15m differs only by the known window (Sep-1 vs Sep-16 start + Nov-26 day); 4h within 5 occurrences (0.5%). The detector is faithful.

### Fresh data
- **Fresh coins (12):** DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR — all verified full Sep 2024–Nov 2026 Binance history, zero gaps, none in the original 24.
- **Post-window:** Nov-26 daily zips only; Nov-27 daily zips 404 (day not yet published) — post-window is one day only: 15m n=30 (pos 0.448), 1h n=10, 4h n=3, 12h n=0. Counts only, no claim possible.

### Fresh-data direction test (fresh coins, pooled, 4-bar P(down) vs base)

| Timeframe | n | Positive rate | Base rate | Diff | In-sample diff | Naive z |
|---|---:|---:|---:|---:|---:|---:|
| 15m | 8,469 | 0.519 | 0.506 | **+1.30pp** | +1.69pp | +2.40 |
| 1h | 1,922 | 0.518 | 0.510 | **+0.76pp** | +2.78pp | +0.67 |
| 4h | 459 | 0.529 | 0.519 | **+0.95pp** | +4.15pp | +0.41 |
| 12h | 158 | 0.541 | 0.533 | **+0.89pp** | +6.40pp | +0.22 |

The in-sample gradient (+1.7 → +6.4pp rising with timeframe) is gone — flat ~+1pp everywhere. The 12h +6.40pp cell that made Harami the candidate collapses to +0.89pp (z +0.22). The 15m naive z=+2.40 must not be quoted without the clustering/selection caveat: occurrences cluster across correlated coins and bars, so the naive z overstates significance; the 4h split flips (55.8% first 70% / 46.0% last 30%).

### Trade test (SHORT at pattern close, SL = pattern high +0.1%, TP 1.5R, 4-bar time-stop, 0.15% round-trip fee; rules fixed before running)

| Timeframe | Original 24 (mean net/trade) | Fresh coins (mean net/trade) |
|---|---|---|
| 15m | **−0.142%** (17,669 trades) | **−0.145%** (8,469 trades) |
| 1h | −0.083% | −0.182% |
| 4h | +0.053% (t=0.52) | −0.132% (t=−1.00) |
| 12h | +0.401% (t=1.31) | +0.504% (t=1.41) |

At 15m the trade loses in both datasets; TP is hit only 22.4% of the time and the stop is the modal exit. At 1h it loses in both. At 4h the sign flips and neither side is significant. At 12h it is positive in both but neither is significant (t≈1.3–1.4, 95% CIs span zero), and the in-sample median trade is negative (−0.95%, fat right tail). (Note: 12h fresh trade n=157 vs direction n=158 — one occurrence unpriceable; immaterial.)

### Verdict — Item B
**Bearish Harami collapses.** The in-sample +6.4pp at 12h was selection noise; on fresh coins the edge flattens to ~+1pp at every timeframe, and the SHORT trade loses money net of fees at 15m/1h in both datasets, flips sign at 4h, and is positive-but-insignificant at 12h. **Do not trade it.** It joins the other 59 patterns as noise.

---

## Overall

Both remaining follow-up candidates from Phases 8 and 9 are closed:

- **Funding filter:** best variant −3.21%/yr vs static +0.65%/yr. Closed.
- **Bearish Harami:** fresh-data edge ~+1pp (from +6.4pp in-sample); trade test loses net of fees at 15m/1h. Closed.

No further follow-ups remain from the Phase 8 or Phase 9 threads. The research queue is empty.
