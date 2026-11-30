# Big-move + direction: does any criteria set predict a big 24h move AND its direction?

**Date:** 2026-11-26. **Data:** Binance 1h klines, BTC/ETH/BNB, 16 Sep 2024 – 25 Nov 2026, 19,224 hourly candles per coin (801 UTC calendar days per coin). **Workers:** A (tests 1, 2, 3, 4, 7, 8), B (tests 5, 6), C (tests 9, 10, 11). Pure stdlib only; no live scans; no scanner code touched. Proposals only — no scanner change implemented.

**Headline verdict: NO. There is no criteria set in this batch that predicts big-move direction above ~55–60% with n≥100 and a holdout. Direction at 24h is unfixable in this data with every input tested — including the two inputs the scanner itself uses (monthly bias and the ML momentum features), which fail their own backtests. Magnitude is predictable (vol and volume, twice confirmed); direction is not. The one consistent directional pattern in the data points the OPPOSITE way from what the scanner assumes: strong 24h momentum reverses.**

## Fixed definitions

- Next-24h return = close[t+24]/close[t]−1 (rolling windows, tests 1–2, 11) or next UTC calendar day's return (day-level tests 3–10). Stated per test below.
- Big move = |24h return| ≥ 3%; 2% and 5% cuts reported where n allows.
- Direction = sign of the 24h return. Base rates: pooled % up day 51.2% (A/B) — see reconciliation note on C's 52.9%; pooled % big-move day 19.8% (calendar days) / 20.5% (rolling 24h).
- n≥100 required for any claimed rate; smaller cells are "inconclusive". Every rate shows first-70% / last-30% split-sample.

## Per-test results (pooled; per-coin in worker write-ups)

| # | Test | Magnitude | Direction | Verdict |
|---|---|---|---|---|
| 1 | Top-quartile 24h vol → next 24h (rolling) | **Big ≥3%: 31.1% vs 20.5% base** (n=14,382; split 31.7/29.5; non-overlap check 29.8% vs 20.2%, n=620) | — | **YES — clean magnitude finding** |
| 2 | Top-quartile vol → direction (rolling) | — | **50.0% up vs 51.3% base** (n=14,382; split 53.7/41.5 — halves flip sign) | **NO. Magnitude is not direction.** |
| 3 | Prior-day ±3%/±5% → direction | After −3%: next-day big 30.3% vs 19.8% base (clustering, not direction) | +3%→up 45.9% (n=233, split 50.9/34.3 unstable); −3%→up **46.1% (n=241, split 45.2/47.9)** — weak ~5pp reversal lean, ~1.6σ, not proven; +5% 40.0% (n=105, split unstable); −5% n=85 inconclusive | **NO stable edge** |
| 4 | 2-/3-day runs → direction | — | 2-up→up 47.4% (n=623); 2-down→up 51.2% (n=566); 3-up→up 49.5% (n=295); 3-down→up 55.1% (n=276, ~4pp over base, SE ~3pp) | **NO edge** |
| 5 | Monthly bias → direction (B) | Bias days are LESS likely big: 13.7% vs 19.8% base | **ALL predicted 50.5% (n=685) vs 51.2% base**; (c) S-broken 49.6% (n=272); (d) R-broken 52.7% (n=355); (a)/(b) holding classes n=32/26 inconclusive; fresh break days n=13 inconclusive; 71.5% of days no anchor | **NO edge. Scanner's bias rule unproven.** |
| 6 | RSI(14) extremes → direction (B) | RSI<30 days more volatile (25.6% big vs 19.8% base) but direction random on those days (47.8%) | RSI<30→UP **49.3% (n=270)**; RSI>70→DOWN **49.3% (n=335)**; <25: 50.7% (n=136); >75: 50.0% (n=210); splits agree | **NO edge. John's RSI challenge upheld.** |
| 7 | Top-decile volume day | **Next-day big ≥3%: 35.9% vs 19.8% base** (n=234; split 34.4/39.4) | 49.6% up vs 51.2% base | **Magnitude YES, direction NO** |
| 8 | NR7 → next day | **14.2% big vs 19.8% base** (n=373; below base on all 3 coins, both halves) | 52.5% up vs 51.2% base | **Textbook claim FAILS — NR7 marks quiet** |
| 9 | First-4h move → rest-of-day (C) | — | P(rest up\|up) **50.1%** (n=1,279); P(rest down\|down) **47.9%** (n=1,118); \|first4\|≥1% doesn't help (49.1%/47.7%) | **No carry** |
| 10 | Combo on big-move days (C) | — | Standalone → joint (+high vol): (a) prior-day **54.2%** (n=153) → 51.0%; (b) RSI **42.1%** (n=126) → 39.2%; (c) monthly bias **43.2%** (n=296) → 49.5%; (d) first-4h **49.7%** (n=457) → 43.6%. Best holdout (a) 65.5% is n=29 — inconclusive. Only (c) improves with vol, still <50%. | **NO combo works** |
| 11 | ML-feature deciles (C) | — | Top−bottom %up pooled: mom24 **−7.4**; RSI −3.0; ATR ratio −5.7; dist −3.5. **All spreads negative.** mom24: D1–D8 flat ~51–54% up, D9/D10 cliff to 47.2%/44.8%, on all 3 coins, split-consistent | **No feature rank-orders direction the assumed way** |

### Test 1 detail (per coin, big ≥3% cond / base)
BTC 24.2/14.9; ETH 39.1/29.2; BNB 29.9/17.2; pooled 31.1/20.5. Also ≥2%: 48.0/35.3 pooled; ≥5%: 13.7/7.7 pooled.

### Test 5 detail (per coin, hit vs base up-rate)
(a) S-held→UP: BTC 33.3% (n=12), ETH 0.0% (n=3), BNB 76.5% (n=17) — all inconclusive. (b) R-held→DOWN: BTC 20.0% (n=10), ETH 0.0% (n=1), BNB 33.3% (n=15) — all inconclusive. (c) S-broken→DOWN: BTC 49.3% (n=146), ETH 48.2% (n=56), BNB 51.4% (n=70). (d) R-broken→UP: BTC 51.2% (n=168), ETH 48.8% (n=80), BNB 57.9% (n=107). Monthly levels found: BTC 11, ETH 8, BNB 11 over 27 months. Break days total 13 pooled in 26 months — the fresh-break question is unanswerable on this data.

### Test 10 detail (all-days secondary, pooled)
(a) 46.6% (n=509) → 44.5% joint; (b) 49.7% (n=584) → 46.0%; (c) 48.9% (n=1,534) → **53.5% (n=312**, disc 54.5 / hold 51.1, consistent across coins) — the only joint lift, small, and it does NOT survive the big-move filter (49.5%). (d) 49.2% (n=2,394) → 47.8%. At the ≥5% cut: (a) 58.6% (n=70, inconclusive); (c) 38.3% (n=115, wrong-way).

### Test 11 detail (pooled decile % up, D1 → D10)
mom24: 52.1, 54.1, 53.1, 51.5, 52.8, 51.4, 52.2, 51.4, **47.2, 44.8**. RSI: 52.5 → 49.5. ATR ratio: 56.9 (D1 outlier), then ~48–52, no ordering. Dist: 52.2 → 48.7. Mean next-24h return by decile is flat (±0.12%) for every feature.

## Reconciliation (cross-worker disagreements, checked)

1. **Monthly bias — B vs C disagree on the number, agree on the verdict.** B (exact fractal copy, held/broken classes, no lookahead): 50.5% pooled (n=685) on all days; on big days 51.1% correct. C (task's nearest-level classes, most-recently-broken decides, fires far more often — signal on 556/799 BTC days vs B's 336/800): 48.9% on all days; on big days 43.2% (n=296). The 43.2% wrong-way result is definition-sensitive: it comes from C's looser classes, not from B's strict held/broken test. B is the closer copy of the bias logic and the authoritative number. Common ground: **neither version beats 50% on all days.** The bias input is unproven; whether it is actively wrong-way on big days needs a re-test with the literal live rule (nearest *touched* anchor, 0.35% tolerance) before concluding.
2. **RSI — B and C agree.** All-days: B 49.3%/49.3% (n=270/335); C's (b) 49.7% (n=584). Big days: B's RSI<30 47.8% correct (n=69), RSI>70 40.6% (n=64); C's (b) 42.1% (n=126). Same direction: at or below flip, worse on big days.
3. **−3%-day — A vs the prior batch: not directly comparable, and the pooled follow-up is now answered.** A (UTC calendar days): ETH 47.8% (n=115), BNB 50.0% (n=68), pooled 46.1% (n=241, split 45.2/47.9). Prior batch: ETH 44.4% (n=124), BNB 48.1% (n=79) — different day definition, different n. C's combined ±3% signal: 46.6% (n=509) on all days, vs A's combined ~50.0% (n=474) — a ~3.4pp gap, ~1.5σ, likely threshold/boundary detail; both agree there is no edge. **Pooled −3%-day verdict: weak ~5pp reversal lean, ~1.6σ, both halves below 50% — suggestive, not a rule.**
4. **Base up-rate — C's 52.9% pooled vs A/B's 51.2%.** C's calendar-day base runs ~1.7pp higher than A/B's on the same data (799 vs 801 days, likely day-partition detail); C's own rolling-24h base in test 11 is 51.5%, matching A/B. Every test was judged against its own worker's base rate, so no verdict changes. Noted, not chased.
5. **Test 9 full-day numbers are mechanical, not an edge.** First-4h vs full-day direction is 65.0%/61.0% pooled only because the first 4h are part of the full day. The clean rest-of-day test is a coin flip. Do not quote the full-day numbers.

## What this means for the scanner

- **Direction is the unproven core, and this batch removes its last untested justification.** The scanner's direction comes from the ML ensemble (momentum/RSI/ATR features) plus the monthly-bias gate. Test 11: every ML feature rank-orders next-24h direction the WRONG way (all top−bottom spreads negative). Test 5: monthly bias is exactly at base rate (50.5% vs 51.2%). Neither input survives its own backtest. This does not prove the multivariate ML ensemble is useless — a model can beat univariate deciles via interactions — but the ensemble's own v2 benchmark (57.3% walk-forward) never beat its majority-class baseline either. There is no tested directional input left standing.
- **Magnitude is the only proven edge, and the scanner already leans on it.** Test 1 extends volatility clustering to the 24h horizon (top-quartile vol → 31.1% big vs 20.5%). Test 7 adds a second magnitude input (top-decile volume → 35.9% big vs 19.8%). Both are sizing/stop-width inputs, never direction.

## Improvement ranking — verdict

1. **Adaptive vol-scaled stops (#1) — STAYS #1, strengthened again.** Test 1 is the third independent confirmation of clustering (now at the 24h horizon, split-stable, non-overlap confirmed). V10 is already built.
2. **Widen the stop (#2) — unchanged.** No new evidence for or against a fixed wider stop in this batch.
3. **TP1 at 1.0R (#3) — unchanged.** No new evidence.
4. **−3%-day downside feature — CLOSED as a follow-up, not a rule.** Pooled 46.1% (n=241), weak lean, definition-sensitive. Do not build.
5. **OB stop as width only — unchanged.**

## Follow-up candidates (hypotheses for fresh-data validation only, NOT rules)

1. **mom24 reversal** — strongest lead in the batch: top-decile 24h momentum reverses next 24h (D9/D10 47.2%/44.8% up pooled, all 3 coins, split-consistent −7.4/−7.5). Needs validation on data outside 16 Sep 2024 – 25 Nov 2026 (or a pre-registered holdout) before any scanner discussion. Note it points the OPPOSITE way from the ML's momentum features.
2. **Faded RSI extremes on big days** — inverse of signal (b) is 57.9% pooled on big-move days (n=126), but (b) is 49.7% on all days, so the effect is big-day-only and needs fresh-data validation.
3. **Monthly bias with the literal live rule** — nearest *touched* anchor (0.35% tolerance) instead of nearest-within-5%; plus break follow-through on 4h closes/intraday timing (daily closes give only 13 fresh breaks in 26 months); plus a powered re-test of class (b) held-resistance (26.9%, n=26 — the only cell pointing the wrong way).
4. **Validation-window down-lean** (A's flag): direction after high-vol / +3% days leans down only in Apr–Nov 2026 (test 2 pooled 41.5% up; test 3 +3% 34.3% up). Contradicts discovery; test on a fresh window before believing it.
5. **Volume-spike magnitude input** — top-decile volume day → 35.9% big next day. Candidate second magnitude input for sizing/stop-width alongside vol (test 1). Direction-free by design.

## Explicitly NOT recommended

- Any direction rule from prior returns, run length, vol regime, volume, NR7, RSI extremes, monthly bias, or first-4h carry — alone or combined with high vol.
- NR7 as a breakout/expansion trigger (it marks quiet: 14.2% big vs 19.8% base).
- Quoting first-4h vs full-day direction (65%) as carry — it is overlap, not prediction.
- Building the mom24-reversal or faded-RSI inverse without fresh-data validation — both were found by looking at the same data that would "confirm" them.

## Files

- This report: `~/workspace/gate-scanner/research/big-move-direction-2026-11-26.md`
- Worker A: `worker-bigmv-a.md`, `worker_bigmv_a.py`, `worker-bigmv-a-results.json`
- Worker B: `worker-bigmv-b.md`, `worker_bigmv_b.py`, `worker_bigmv_b_pool.py`, `worker_bigmv_b_{btc,eth,bnb}.json`
- Worker C: `worker-bigmv-c.md`, `worker_c_bigmv.py`, `worker-c-results.json`, `worker-c-cuts.json`
- Prior batches for reference: `btc-15m-ten-tests-2026-11-26.md`, `btc-eth-bnb-30-tests-2026-11-26.md`
