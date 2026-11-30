# Whale-flow test — trade solely on whale activity (2026-11-28)

**Verdict in one line:** Whale flow alone predicts a small *reversal*, not continuation — and even fading it loses money after fees; true whale trades from aggTrades are equally zero, so the thread is closed.

## 1. The proxy problem — stated up front

Klines do **not** identify individual whales. What they give, per bar, is taker-buy volume (quote) — so taker-sell volume = total quote volume − taker-buy quote volume. That gives a **net taker flow** per bar, the proxy for whale flow. A large net taker-buy could be one whale or a thousand small buyers; the proxy cannot tell them apart. True whale identification needs individual-trade data (aggTrades). The test therefore ran in two stages:

- **Stage 1 (always):** the kline proxy, rules (a)–(d) below.
- **Stage 2 (cheap spot check):** aggTrades for BTC + PEPE over one week — it ran, and it confirmed the proxy's zero (§7). A full Stage 2 (all coins, full window) was costed and skipped on the evidence.

## 2. Method

**Data:** Binance spot klines, 24 coins (BTC, ETH, BNB, SOL, PEPE, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ), 15m + 1h, 2024-09-01 → 2026-11-26 UTC. Taker-buy columns were already on disk (no re-download). Full definitions in `whale-flow/definitions.md`.

**Proxy definitions (fixed before running, no variations):**
- `buy_share = taker_buy_quote / quote_volume` per bar; bars with zero quote volume excluded.
- `imbalance = 2 × buy_share − 1` ∈ [−1, +1]; positive = net taker buying.
- `imb_pctile[t]` = percentile rank of imbalance[t] within the strictly prior W bars (no lookahead): W = 672 (7 days) at 15m, 720 (30 days) at 1h.
- **Dust-bar floor (applied):** extreme buy_share (≤0.05 / ≥0.95) clusters on tiny-volume bars in thin alts (POLYX: 47.8% of bottom-volume-decile bars extreme vs 0.85% of the top half). Bars with quote volume below the trailing 5th percentile are excluded (~6% of bars). Majors are unaffected.

**Rules (fixed before running):**
- (a) **Follow top decile:** LONG when imb_pctile ≥ 0.90, SHORT when ≤ 0.10.
- (b) **Fade top decile:** the exact opposite.
- (c) **Extreme:** same as (a)/(b) at the top 1% (pctile ≥ 0.99 / ≤ 0.01), follow and fade.
- (d) **Persistent:** D1 = 3 consecutive bars, same sign, each |imbalance| ≥ 0.2, signal at the close of the 3rd bar; D2 = 4-bar cumulative imbalance in the top decile of its own trailing distribution. Both follow and fade.
- Entry at the close of the signal bar; horizons next 1 bar and next 4 bars (close-to-close); positive = return sign matches the traded direction. Split-sample first 70% / last 30% by time. n≥100 to report a rate.
- **P&L (uniform):** entry at signal close, SL −1.0%, TP +1.5%, max hold 4 bars, 0.15% round-trip fees. TP/SL judged on closes only (no intrabar highs/lows in the data).

**Base rates (pooled, retained bars):** 15m h1 P(up) 46.23% / P(down) 47.20%; h4 47.71% / 48.76%. 1h h1 47.83% / 48.76%; h4 48.16% / 50.06%. (Workers 2 and 3 computed bases independently; they agree to ≤0.07pp.)

## 3. Stage 0 — what the flow looks like

| | n | buy_share mean | std | p1 | p50 | p99 |
|---|---:|---:|---:|---:|---:|---:|
| 15m | 1,764,404 | 0.4926 | 0.1564 | 0.097 | 0.493 | 0.887 |
| 1h | 438,194 | 0.4919 | 0.0985 | 0.237 | 0.493 | 0.741 |

- How often is flow strongly one-sided? 15m: P(buy_share ≥ 0.6) = 0.229, P(≤ 0.4) = 0.259, P(imb_pctile ≥ 0.90) = 0.102, P(≥ 0.99) = 0.011. 1h: 0.118 / 0.154 / 0.099 / 0.012. Top-decile flow is common (~10% of bars by construction); top-1% is rare (~1%).
- Imbalance is weakly autocorrelated (lag 1: +0.071 at 15m, +0.091 at 1h), mostly in majors (ETH 0.231, SOL 0.226, BTC 0.187); thin alts ~0.
- **Linear signal is ~zero and slightly negative:** corr(imbalance, next-1-bar return) = −0.0075 (15m), −0.0061 (1h); next-4-bar −0.0057 / −0.0018. **No coin in either timeframe exceeds +0.003.**
- Magnitude: corr(|imbalance|, next-bar |return|) = −0.076 (15m), −0.069 (1h), negative in *every* coin — strong one-sided flow coincides with **quieter**, not more explosive, next bars.

## 4. Rules (a)/(b) — follow vs fade the top decile

Pooled hit-rate-minus-base (pp). Follow loses in all 8 cells; fade wins in all 8.

| Rule | TF | 1-bar (n) | 4-bar (n) |
|---|---|---|---|
| (a) Follow | 15m | **−2.08pp** (358,689) | **−1.43pp** (358,664) |
| (a) Follow | 1h | **−1.88pp** (87,023) | **−0.85pp** (87,008) |
| (b) Fade | 15m | **+1.52pp** (358,689) | **+1.17pp** (358,664) |
| (b) Fade | 1h | **+1.62pp** (87,023) | **+0.64pp** (87,008) |

- Split-sample: sign identical in both halves of all 8 cells — no flip anywhere. Effect strongest at 1 bar, decaying by 4 bars.
- Per-coin agreement: follow 15m 1-bar **0/24 coins beat base** (worst ETH −3.72pp); fade 15m 1-bar **24/24 beat base** (best ETH +3.69pp, worst PENDLE +0.35pp). Fade 1h 1-bar 21/24. Largest fade edges are in majors; smallest in thin alts.

## 5. Rules (c)/(d) — extreme and persistent

Pooled hit-rate-minus-base (pp). Same pattern at every extremity: follow loses, fade wins a little.

| Variant | TF | 1-bar (n) | 4-bar (n) |
|---|---|---|---|
| (c) Extreme follow | 15m | −2.43pp (39,184) | −1.57pp (39,176) |
| (c) Extreme follow | 1h | −2.17pp (10,328) | −1.22pp (10,328) |
| (c) Extreme fade | 15m | +1.36pp (39,184) | +1.24pp (39,176) |
| (c) Extreme fade | 1h | +1.07pp (10,328) | +0.97pp (10,328) |
| (d) D1 streak follow | 15m | −2.99pp (92,217) | −2.14pp (92,214) |
| (d) D1 streak follow | 1h | −2.69pp (7,065) | −1.30pp (7,065) |
| (d) D1 streak fade | 15m | +1.03pp (92,217) | +1.18pp (92,214) |
| (d) D1 streak fade | 1h | +0.85pp (7,065) | +0.67pp (7,065) |
| (d) D2 cumulative follow | 15m | −1.70pp (362,217) | −1.48pp (362,193) |
| (d) D2 cumulative follow | 1h | −1.62pp (88,173) | −0.37pp (88,164) |
| (d) D2 cumulative fade | 15m | +1.31pp (362,217) | +1.28pp (362,193) |
| (d) D2 cumulative fade | 1h | +1.32pp (88,173) | +0.30pp (88,164) |

- Split-sample: sign stable in every cell in both halves.
- Per-coin agreement: follow variants 0–11/24 coins beat base; fade variants 13–23/24. Best single-coin fade cells: BTC D1-fade 15m 4-bar +4.97pp (n=3,330), BTC D1-fade 15m 1-bar +4.25pp; worst single-coin follow cells: PEPE D1-follow 1h 1-bar −11.90pp (n=138), AR c-follow 15m 1-bar −5.74pp (n=1,693).
- Note: D2 fires on ~20% of all bars, so its nominal n (≈362k) overstates the effective sample — signals overlap heavily.

## 6. P&L — every rule loses money

Net return per trade, uniform backtest (SL −1.0%, TP +1.5%, 4-bar hold, 0.15% fees). Totals are sums over heavily overlapping trades, not portfolio returns; net/trade is the comparable figure.

| Rule | TF | Trades | Win rate | Net / trade |
|---|---|---:|---:|---:|
| (a) Follow | 15m | 358,664 | 39.0% | **−0.161%** |
| (b) Fade | 15m | 358,664 | 41.4% | **−0.141%** |
| (a) Follow | 1h | 87,008 | 43.1% | **−0.157%** |
| (b) Fade | 1h | 87,008 | 44.5% | **−0.147%** |
| (c) Extreme follow | 15m | 39,176 | 38.6% | −0.160% |
| (c) Extreme fade | 15m | 39,176 | 41.1% | −0.141% |
| (c) Extreme follow | 1h | 10,328 | 42.4% | −0.169% |
| (c) Extreme fade | 1h | 10,328 | 44.7% | −0.132% |
| (d) D1 follow | 15m | 92,214 | 38.4% | −0.160% |
| (d) D1 fade | 15m | 92,214 | 41.4% | −0.142% |
| (d) D1 follow | 1h | 7,065 | 43.3% | −0.156% |
| (d) D1 fade | 1h | 7,065 | 44.0% | −0.153% |
| (d) D2 follow | 15m | 362,193 | 39.0% | −0.159% |
| (d) D2 fade | 15m | 362,193 | 41.5% | −0.144% |
| (d) D2 follow | 1h | 88,164 | 43.5% | −0.148% |
| (d) D2 fade | 1h | 88,164 | 44.2% | −0.158% |

All 16 rule/TF combinations lose −0.13% to −0.17% per trade net. The fade direction edge is worth only ~+0.03% gross per trade against a 0.15% fee. 51–83% of trades never touch SL or TP and exit at the 4-bar close. One anomaly: 1h D2-fade has the best direction hit rate among 1h variants (+1.32pp at 1 bar) yet the worst 1h net/trade (−0.158%) — its wins are smaller than its stop-outs. Direction edge and P&L edge are not the same thing.

## 7. Stage 2 — aggTrades: true whale trades are equally zero

**Feasibility (checked first):** 14 daily aggTrades zips, window 2026-11-19 → 2026-11-25, BTC + PEPE, 151.3 MB total (BTC daily zips 14.5–27.2 MB, PEPE 0.30–0.72 MB/day). Full-window cost if run (NOT downloaded): BTC alone ≈ 17.2 GB zipped, ~100 GB uncompressed, ~1.16B trades over 817 days; PEPE ≈ 440 MB.

**Whale counts (≥$100k single trade):**
- BTC: 9,942,100 trades, $12,069M notional, median trade $28.10. Whales: **10,823 trades** (5,046 buy / 5,777 sell), $2,053M = **17.0%** of notional, present in 649/672 bars (median 9/bar).
- PEPE: 203,750 trades, $251.5M notional, median trade $92.86. Whales: **only 150 trades** (74 buy / 76 sell), $21.0M = 8.4% of notional, present in just 90/672 bars — mostly a ±1 single-trade binary, too sparse for a 15m signal.
- Alternative definition (≥10× median trade size) collapses: threshold $281 (BTC) / $929 (PEPE) captures 97.3% / 90.5% of notional — retail size, not whales. Unusable as whale identification.

**Whale vs proxy, same 1,268 bars (BTC 633, PEPE 635):**

| Signal (pooled) | corr(imb, r1) | n | corr(imb, r4) | n | Top-decile follow, r1 | n | Base up-rate |
|---|---|---:|---:|---:|---:|---:|---:|
| Whale ≥$100k | +0.003 | 705 | −0.020 | 702 | 43.7% | 71 | 46.8% |
| Alt (10× median) | +0.017 | 1,266 | −0.026 | 1,260 | — | — | — |
| Kline proxy | +0.021 | 1,266 | −0.025 | 1,260 | 42.5% | 127 | 43.0% |

- Per coin: BTC whale r1 −0.003 (n=616), r4 −0.048; PEPE whale r1 +0.015, r4 +0.070 — both n=89, **below the n≥100 rule**, so PEPE decile tests were skipped. With SE ≈ 0.038 at n=705, every whale correlation is statistically zero and indistinguishable from the proxy.
- Do they measure the same thing? corr(whale imbalance, proxy imbalance) = **0.667** pooled (BTC 0.611, PEPE 0.786) — related but genuinely different information; it just doesn't predict. Alt vs proxy = 0.979 — the alt is a proxy clone.
- **Recommendation: SKIP full Stage 2.** True whale flow is zero exactly where the proxy is zero; nothing justifies ~17 GB / ~1.2B rows (BTC alone) to re-test the same zero over 817 days.

## 8. Best and worst rule

- **Best rule: fade the top-decile taker flow** — 15m 1-bar +1.52pp (n=358,689), 1h 1-bar +1.62pp (n=87,023), stable across split halves, 24/24 coins at 15m. Still loses −0.141%/trade net of fees.
- **Worst rule: follow persistent imbalance (D1 streaks)** — 15m 1-bar −2.99pp (n=92,217), 1h 1-bar −2.69pp (n=7,065); 0/24 coins beat base at 15m. Sustained one-sided flow is the strongest *counter*-signal in the test.
- No rule, variant, timeframe, or horizon produces a tradeable edge. The fade edge exists in direction only; the P&L test kills it in all 16 combinations.

## 9. Interpretation

The sign of the result is consistent everywhere in this test: **flow predicts reversal, not continuation.** Following strong taker flow loses ~1–3pp against base; fading it wins ~1–1.6pp. That is the same shape as the volume-only test's finding (top-decile volume-spike fade +3.19pp, also fee-killed) — a small, genuine mean-reversion tendency in 15m/1h bars, strongest in majors, decaying by 4 bars. It is worth roughly +0.01–0.03% gross per trade against a 0.15% round-trip fee, so it cannot pay. The magnitude result points the same way: strong one-sided flow coincides with *quieter* next bars, not explosive ones — the flow is the end of a move, not the start of one.

What would have to be true for whale flow to be tradeable: either the fade edge would need to be ~5× larger, or the fee ~5× smaller, or the edge would need to concentrate in large moves rather than 1-bar sign flips (it doesn't — the TP rate in the P&L test is only ~5%). None of those holds. The thread is closed: neither the kline proxy nor true whale trades carry a tradeable signal on this data.

## 10. Caveats

- The proxy cannot distinguish one whale from a thousand small buyers; Stage 2 (true whale trades) was run on 1 week / 2 coins only, and PEPE was too sparse to test. A full-window aggTrades test was costed (~17 GB BTC alone) and skipped as not worth re-testing a zero.
- D2's nominal n overstates its effective sample (fires on ~20% of bars, heavily overlapping signals).
- P&L uses closes only for TP/SL; intrabar touches are missed, which slightly understates both TP hits and SL hits.
- Workers 2–4 first attempts failed identically (each echoed the attached definitions file instead of running its rules) and were re-run without the attachment; the re-runs produced the verified results above. Worker 2's early base-rate draft used the signal subset as its own base (which forces diff to zero); caught and fixed before reporting.
- Base rates differ by ≤0.07pp between workers 2 and 3 (retained-row handling at window edges) — immaterial to every verdict.

## 11. Files

- Consolidated report: `~/workspace/gate-scanner/research/whale-flow-2026-11-28.md` (this file)
- Stage 0: `~/workspace/gate-scanner/research/whale-flow/definitions.md`, `proxy_15m.csv.gz` (1,764,404 rows), `proxy_1h.csv.gz` (438,194 rows), `stats.json`, `build_proxy.py`, `build.log`
- Worker 2 (follow/fade): `worker2_follow_fade.json`, `worker2_follow_fade.md`, `worker2_compute.py`
- Worker 3 (extreme/persistent): `worker3_extreme_persistent.json`, `worker3_extreme_persistent.md`, `worker3_compute.py`
- Worker 4 (aggTrades): `worker4_aggtrades.json`, `worker4_aggtrades.md`, `worker4_bars.csv`, `worker4_analyze.py`
