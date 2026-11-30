# Confidence sweep: is there a scanner confidence score with a ≥90% win rate? — 2026-11-27

**Direct answer: NONE. No confidence bucket reaches a 90% win rate, and the win rate does not rise with confidence at all.**

- Best bucket: **75–85, 3/5 = 60.0%, Wilson 95% CI [23.1%, 88.2%]** — 5 points, interval spans 65 points.
- The bucket just above the scanner's own Tier 1 bar (68–75) is the *worst* bucket in the sweep: 1/5 = 20.0%, CI [3.6%, 62.4%].
- Pooled, reads at or above the 68 bar won **4/11 = 36.4%** (CI [15.2%, 64.6%]) vs **86/189 = 45.5%** (CI [38.6%, 52.6%]) below it. Above-bar reads did worse, not better — though with n=11 the difference is noise.
- Trend check: win rate is not monotone across buckets (43% → 40% → 57% → 20% → 60% → 0%). Spearman(conf, win) = **+0.042, p=0.55** — no association. Mean confidence of wins 51.6 vs losses 50.5 (1.1pp gap, noise).
- Overall: **90/200 wins = 45.0%, CI [38.3%, 51.9%]** — statistically indistinguishable from a coin flip, and the interval excludes 90% by a wide margin. Net of 0.15% round-trip fees: 82/200 = 41.0%. Mean blended P&L +0.08% gross, −0.07% net — the hypothetical trades are, on average, worth nothing.

## What a 90% claim would need

Even the *best* bucket's interval tops out at 88.2%. For a 90% observed win rate to be a tight claim:

- Wilson lower bound ≥80% needs **n=54** (49/54 wins).
- Wilson lower bound ≥85% needs **n=184** (166/184 wins).
- ±5pp half-width at p=0.90 needs **n≈139** (normal approximation).

The high-confidence buckets here have n=5, 5, 1. At that size no 90% claim is even statable — 5/5 wins would still give CI [56.6%, 100%]. And collecting n=54 reads at conf ≥68 would take ~1,000 random major-coin points at the observed rate (11/200 clear 68), before even asking whether the rate holds.

## Bucket table (200 reads: 50 reused + 150 new)

Win = blended gross P&L > 0 (40% at TP1, 35% at TP2, 25% at TP3 or 24h time-stop; SL first — see simulator rule below). Net win = gross minus 0.15% round-trip fees.

| Bucket | n | Win % | Wilson 95% CI | Win % net | TP1-before-SL | Direction-right | Mean P&L |
|---|---:|---:|---:|---:|---:|---:|---:|
| <50 | 95 | 43.2% | [33.7%, 53.2%] | 40.0% | 15.8% | 48.4% | −0.15% |
| 50–60 | 48 | 39.6% | [27.0%, 53.7%] | 35.4% | 18.8% | 43.8% | +0.06% |
| 60–68 | 46 | 56.5% | [42.2%, 69.8%] | 50.0% | 23.9% | 56.5% | +0.48% |
| 68–75 | 5 | 20.0% | [3.6%, 62.4%] | 20.0% | 0.0% | 20.0% | −0.07% |
| 75–85 | 5 | 60.0% | [23.1%, 88.2%] | 60.0% | 20.0% | 60.0% | +1.54% |
| 85+ | 1 | 0.0% | [0.0%, 79.3%] | 0.0% | 0.0% | 0.0% | −1.85% |
| **Overall** | **200** | **45.0%** | **[38.3%, 51.9%]** | **41.0%** | **18.0% [13.3%, 23.9%]** | **48.5% [41.7%, 55.4%]** | **+0.08%** |

Two supporting readings: TP1-before-SL is low everywhere (18.0% overall) — most hypothetical trades never banked anything before the stop or the time-stop; and direction-right is 48.5%, a coin flip, consistent with the earlier finding that 24h direction is unfixable in this data. Per-coin win rates are flat too (BTC 45.6%, ETH 42.7%, BNB 47.4%). The two samples agree (first 50: 52.0% wins; new 150: 42.7%; z=1.15, p≈0.25).

## The 11 reads at or above the 68 bar — every one of them

| Coin | Timestamp (WIB) | Side | Conf | Ratio | Outcome | Events |
|---|---|---|---|---:|---:|---|---|
| BTC | 2026-04-23 04:00 | LONG | 88.7 | 0.66 | −1.85% LOSS | SL |
| ETH | 2025-11-04 18:00 | SHORT | 84.0 | 0.52 | +8.76% WIN | TP1, TP2, TIME_STOP |
| BNB | 2026-09-15 13:00 | SHORT | 79.5 | 0.74 | +0.59% WIN | TIME_STOP |
| BTC | 2025-07-08 00:00 | SHORT | 79.4 | 0.58 | −0.97% LOSS | TIME_STOP |
| BNB | 2026-02-06 02:00 | SHORT | 78.8 | 0.16 | −2.75% LOSS | TIME_STOP |
| BTC | 2026-08-24 01:00 | LONG | 78.0 | 0.20 | +2.05% WIN | TIME_STOP |
| BTC | 2025-05-28 21:00 | SHORT | 73.1 | 0.39 | −0.09% LOSS | TIME_STOP |
| BNB | 2025-08-16 01:00 | SHORT | 69.8 | 0.78 | −1.65% LOSS | TIME_STOP |
| ETH | 2026-09-30 20:00 | LONG | 69.7 | 0.63 | −0.46% LOSS | TIME_STOP |
| ETH | 2025-10-13 18:00 | SHORT | 69.7 | 0.23 | +2.66% WIN | TIME_STOP |
| BTC | 2026-09-25 07:00 | LONG | 68.3 | 0.31 | −0.80% LOSS | TIME_STOP |

The single highest-confidence read in 200 points (88.7 — the closest call in the first run) hit its stop and lost. Only 1 of the 11 ever touched TP1. Nine of the 11 simply drifted to the 24h time-stop, neither TP1 nor SL. Note every one of these 11 fails the scanner's ratio bar (ratio 0.16–0.78, all <1.0) — that is why none of them is actionable, and why the sweep's "win rate" is the win rate of *hypothetical trades at the scanner's levels*, not of setups the scanner would actually take (see limits).

## Method

- **Points.** 50 reused reads (seed 20261126, `replay_results.jsonl`) + 150 new random points (seed **20261127**, `sweep_points.json`: BTC 55 / ETH 53 / BNB 42). New points checked against (coin, idx) of the first 50: **0 duplicates, 0 collisions in 150 draws**. Valid range 1000 ≤ idx ≤ N−25 per coin (N=19,584 loaded 1h candles each, 1 Sep 2024 – 26 Nov 2026 WIB). Every point has ≥1000h history before and ≥24h after.
- **Reads.** The REAL `gate_scan.scan_contract`, same monkeypatched data layer as the 2026-11-26 replay (1h slice ending at the timestamp, 4h/daily resampled, monthly levels from the real `monthly_levels()`, `fetch` patched to raise → funding-neutral, spread 0, Tier 1 levels). No lookahead: ML trains only on closes before the timestamp. Every point records the full read regardless of the Tier 1 bar.
- **Simulator** (`replay/simulate.py`, wrapping `replay.evaluate()` — one implementation, not two). Over the next 24h of 1h candles: 40% off at TP1, 35% at TP2, remaining 25% at TP3 if hit else at the 24h time-stop close; if SL hits first, the unbanked remainder closes at SL. Touch checks use candle highs/lows in time order. **Same-candle rule (stated once, applied consistently): within one 1h candle the stop is checked FIRST — a candle whose range crosses both SL and TP1 counts as stopped out.** This is the conservative rule: intra-candle order is unknowable on 1h bars, so the adverse outcome wins the tie. (The brief floated "SL first only if the adverse excursion is larger"; that comparison cannot be settled from 1h bars either, so the simpler always-SL-first rule already coded in `replay.evaluate()` was kept.) The rule biases win rates slightly *down*, not up. TP2 is only checked after TP1 banks; TP3 only after TP1+TP2.
- **Batches.** 6 batches × 25 points, one process per batch (`run_sweep.sh`), results appended incrementally to `sweep_results.jsonl` (flushed per point). The driver checks `ps` for a live `gate_scan.py`/`binance_scan.py` before each batch and sleeps until it finishes. **No wait was ever needed**: batches ran 03:52–04:09 WIB, all finished before the 04:15 scan started; no live scan ran during any batch. 0 errors (`sweep_errors.jsonl` was never created). Per-point cost ~6–7s; total sweep ~17 min.
- **Analysis** (`replay/analyze.py` → `confidence_analysis.json`): buckets <50 / 50–60 / 60–68 / 68–75 / 75–85 / 85+, Wilson 95% CIs, Spearman trend test.

## Full component breakdown — what the raw file does and does not have (new requirement)

Every one of the 150 new rows carries **`full_out`: the complete `scan_contract` result dict verbatim (103 keys each)** — every confidence-component input the scanner returns: `ml_p_long`, `ml_accuracy`, `ml_baseline`, `ml_beats_baseline`, `ml_edge_ok`, `ml_weight_applied`, `rsi14`, `anchored_vwap`, anchor `N`/`anchor_kind`/`anchor_level`, `monthly_bias`, `funding_pct`, `funding_guardrail`, `funding_cost_24h_pct`, `oi_change_24h_pct`, `reversal_signals` (dict: funding_pctile, funding_extreme, rsi_divergence, structure_break, pct_b, pct_b_extreme, volume_climax) + `reversal_score`, FVG fields (`fvg1h/4h_bull_below`, `bear_above`, counts), order-block fields (`ob_zone`, `ob_sl`, `ob_stop_used`, `ob_gap_flag`, `ob_distance_pct`, `ob_distance_x_exp`), crowd/depth fields, `atr`/`atr_pct`, `vwap_dist_pct`, `median_24h_move_pct`, `exp_sl_ratio`/`exp_sl_ratio_abs`, `expected_24h_move_pct`/`expected_24h_move_30d_dir_pct`, `expected_net_move_pct`, `expectancy_pct`, `tier_rule`, SL/TP/leverage, and the rest. Verified: 150/150 rows have `full_out`, 150/150 have `outcome`, 0 missing.

Two honest caveats for the weight search:

1. **The four weighted confidence sub-scores themselves (S/R 30 / MSS-FVG 20 / funding-OI 15 / ML 35) are locals inside `scan_contract`, not fields of `out`** — no separate "S/R contributed 30" number exists to save. But every input they are computed from IS in `full_out` (anchor kind/level vs price, `anchored_vwap`, `rsi14`, `oi_change_24h_pct` + `funding_pct`, `ml_p_long` + `ml_edge_ok`), so the sub-scores are **exactly reconstructible** from `full_out` by replaying the four branches in `gate_scan.py` (lines 858–901), including the −15pp funding guardrail, the 65 cap without ML, and the anchor cap.
2. **`full_out` carries replay artifacts, not point properties:** `entered_utc`/`time_stop_utc` are wall-clock times from the replay run (the true point time is `ts_wib`); `live_1m_price` is None with `m1_error` set (no 1m candles in replay); `oi_usd` is absent (the OI fetch raises in replay, so that key is never set — OI/LSR/depth are None or absent throughout, exactly as in the funding-neutral live Binance mode).

**Gap in the first 50 — stated plainly, as instructed:** the existing 50 rows in `replay_results.jsonl` do **NOT** contain the full component breakdown. They hold 37 keys: the headline fields plus `ml_accuracy`, `ml_baseline`, `ml_model`, `ml_weight_applied`, `monthly_bias`, `N`, anchor kind/level, ratio, exp, `reversal_block` (bool only), `late_block`, `ob_stop_used`. They are **missing** everything the weight search needs to reconstruct the sub-scores — above all `ml_p_long` (the ML 35% leg) and `rsi14` (the MSS-FVG 20% leg) — plus `anchored_vwap`, `funding_pct`, `funding_guardrail`, `oi_change_24h_pct`, `reversal_signals`/`reversal_score`, all FVG fields, order-block distance fields, crowd/depth fields, `atr_pct`, `median_24h_move_pct`, and the rest. **The weight search therefore has full components for the 150 new points only, unless the 50 are re-run.** The 50 were NOT re-run for this (per instruction).

## Honest limits

- **Majors-only (BTC/ETH/BNB).** Live setups come almost entirely from alts; this may not transfer. The setup rate on majors is now **0/200, Wilson 95% CI [0%, 1.9%]** — the sweep measured hypothetical trades at the scanner's levels, never a trade the scanner would actually take. The confidence-threshold question as posed is answered on that hypothetical basis; the win rate of *actionable* setups remains unmeasured (it needs a full-universe walk-forward, per the 2026-11-26 report).
- **Funding-neutral; spread 0.** Funding/OI/LSR/depth fall back to the scanner's neutral defaults, exactly like the live Binance scanner. Live Gate scans have real funding; funding affects net move, ratio and EV.
- **Confidence is a weighted score, not a calibrated probability.** 88.7 does not mean "88.7% likely to win" — and the data agree: the 88.7 read lost.
- **High-confidence buckets have tiny n.** Report n everywhere; never quote a rate without its interval. The 75–85 "best" bucket is 3 wins out of 5 points.
- **The simulator is conservative** (SL wins same-candle ties) and uses 1h highs/lows — intra-hour whipsaws that would stop a live trade out between hourly prints are invisible, which if anything flatters the win rate; the observed 45% is already a coin flip.

## Interpretation — what this does and does not mean

- It does **not** mean the scanner has no edge: the edge, if it exists, lives in alts and in the full Tier 1 bar jointly (conf + exp + ratio + fresh anchor + bias + EV), and this sweep deliberately scored confidence alone, on majors, at levels that mostly fail the ratio bar.
- It **does** mean confidence, by itself, carries no signal about whether the scanner's levels make money on majors: the win rate is flat from conf 27 to conf 88.7, the above-bar reads won less often than the below-bar reads, and the single best-looking bucket is 3/5. There is no confidence threshold to raise or lower on this evidence — raising the bar to 75 or 85 would not buy a 90% win rate, it would buy an empty bucket.
- The next step for a win rate is unchanged from the 2026-11-26 report: a full-universe walk-forward over the 200 contracts at historical scan slots, scoring only setups the scanner actually produces. The `full_out` saved here makes the weight search on these 200 points possible without re-running ML training.

## Files

- Report: `~/workspace/gate-scanner/research/confidence-threshold-2026-11-27.md` (this file)
- Harness: `~/workspace/gate-scanner/research/replay/simulate.py` (outcome simulator, wraps `replay.evaluate()`), `~/workspace/gate-scanner/research/replay/sweep.py` (batch runner, saves `full_out` + `outcome` per point), `~/workspace/gate-scanner/research/replay/gen_sweep_points.py`, `~/workspace/gate-scanner/research/replay/run_sweep.sh` (batch driver with live-scan wait), `~/workspace/gate-scanner/research/replay/analyze.py`
- Raw results: `~/workspace/gate-scanner/research/replay/sweep_results.jsonl` (150 new reads, each with `full_out` + `outcome`), `~/workspace/gate-scanner/research/replay/outcomes_50.jsonl` (50 reused reads + outcomes), `~/workspace/gate-scanner/research/replay/sweep_points.json` (seed 20261127), `~/workspace/gate-scanner/research/replay/sweep_run.log`, `~/workspace/gate-scanner/research/replay/confidence_analysis.json`
- Prior work reused: `~/workspace/gate-scanner/research/replay/replay.py`, `~/workspace/gate-scanner/research/replay/replay_results.jsonl`, `~/workspace/gate-scanner/research/replay-10-points-2026-11-26.md`
