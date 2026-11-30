# Volume-only test — Worker 2: effort-vs-result (c) and volume percentile (d)

## Fixed definitions (stated before results)

- **Volume measure: QUOTE volume (USDT)** — Binance kline field `quote_asset_volume`, not base volume.
- **Data:** Binance vision klines, 24 coins (BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ), Sep 2024–26 Nov 2026 (monthly zips + daily Nov 2026 zips). 15m: 1,813,152 eligible bars; 1h: 453,216.
- **Trailing window:** 30 days of *strictly prior* bars only (15m: 2,880 bars; 1h: 720 bars), full window required — no lookahead; the first 30 days of each series are warmup only.
- **Effort-vs-result:** range-per-unit-volume `rpuv = (high − low) / quote volume`, compared with its trailing-30d median.
  - **(c1) Long candle on low volume** — signal bar's range ≥ trailing-30d Q3 **and** quote volume ≤ trailing-30d Q1 → trade **AGAINST** the signal bar (effort without result = exhaustion). Median rpuv of c1 bars: 3.44× trailing median (15m), 2.90× (1h) — the filter selects what it claims to.
  - **(c2) Short candle on high volume** — range ≤ trailing-30d Q1 **and** quote volume ≥ trailing-30d Q3 → trade **IN** the direction of the signal bar (absorption / hidden strength). Median rpuv of c2 bars: 0.27× trailing median (15m), 0.32× (1h).
  - Entry at the close of the signal bar. Signal-bar direction = sign(close − open); doji bars (close = open) are excluded.
- **(d) Volume percentile alone** — trade **IN** the direction of the signal bar:
  - `d_high_q`: quote volume ≥ trailing-30d Q3. `d_low_q`: quote volume ≤ trailing-30d Q1. Sensitivity rows: `d_top_decile` (≥ P90), `d_bot_decile` (≤ P10).
- **Outcome:** primary = sign of return over the **next 4 bars** (close of bar+4 vs signal-bar close); secondary = next 1 bar. Base rate = unconditional P(up) over the same bars/timeframe (post-warmup bars with a valid t+4 outcome, pooled over coins). "Chance hit rate" for a mixed long/short rule = (n_long·P_up + n_short·(1−P_up))/n — the honest benchmark, since a short trade's chance hit rate is P(down), not P(up).
- **P&L backtest:** enter at signal close; SL = 1.5× signal-bar range; TP = 2× SL (= 3× range); time-stop at the 4-bar horizon; 0.15% round-trip fees. If SL and TP are both touched within the same bar, SL is assumed hit first (conservative). Max drawdown is the drawdown of the cumulative sum of per-trade returns (1 unit/trade, sequential) — with hundreds of thousands of overlapping pooled trades this is **not** a tradable equity curve; per-coin median/worst DDs are in the JSON.
- **Honesty:** chronological, no lookahead, n ≥ 100 to report a rate, split-sample first 70% / last 30% chronological.

## Base rates

| timeframe | P(up, next 4 bars) | n (bars) | mean \|ret4\| |
|---|---|---|---|
| 15m | 47.51% | 1,813,152 | 0.687% |
| 1h | 47.98% | 453,216 | 1.386% |

## Results — direction (primary: next 4 bars)

| rule | tf | n | hit 4-bar | chance | hit − chance | hit 1-bar | first 70% hit−chance | last 30% hit−chance |
|---|---|---|---|---|---|---|---|---|
| c1 long-on-lowvol (against) | 15m | 7,574 | 48.96% | 50.20% | **−1.24pp** | 48.98% | −1.66pp | −0.26pp |
| c1 long-on-lowvol (against) | 1h | 1,188 | 50.25% | 50.34% | **−0.09pp** | 46.89% | +0.71pp | −1.94pp |
| c2 short-on-highvol (with) | 15m | 12,728 | 45.55% | 50.11% | **−4.56pp** | 42.19% | −4.36pp | −5.02pp |
| c2 short-on-highvol (with) | 1h | 2,227 | 48.14% | 50.12% | **−1.98pp** | 46.74% | −1.48pp | −3.15pp |
| d_high_q (with) | 15m | 432,396 | 46.79% | 50.04% | **−3.25pp** | 45.41% | −3.12pp | −3.54pp |
| d_high_q (with) | 1h | 110,331 | 47.79% | 50.03% | **−2.24pp** | 46.45% | −1.85pp | −3.15pp |
| d_low_q (with) | 15m | 449,575 | 46.75% | 50.01% | **−3.26pp** | 44.62% | −3.12pp | −3.60pp |
| d_low_q (with) | 1h | 122,374 | 48.46% | 50.02% | **−1.56pp** | 46.30% | −1.37pp | −2.01pp |
| d_top_decile (with) | 15m | 183,998 | 46.35% | 50.05% | **−3.70pp** | 45.72% | −3.51pp | −4.13pp |
| d_top_decile (with) | 1h | 47,694 | 47.61% | 50.02% | **−2.41pp** | 46.32% | −1.87pp | −3.67pp |
| d_bot_decile (with) | 15m | 194,437 | 46.79% | 50.00% | **−3.21pp** | 44.70% | −3.03pp | −3.62pp |
| d_bot_decile (with) | 1h | 54,873 | 48.52% | 50.03% | **−1.51pp** | 46.28% | −1.21pp | −2.22pp |

Every rule on both timeframes is **below** its chance hit rate. The only nominally positive split is 1h c1 first 70% (+0.71pp, n=831), which reverses to −1.94pp in the last 30% — instability, not an edge.

## Results — P&L (SL 1.5× range, TP 3× range, 4-bar stop, 0.15% fees)

| rule | tf | trades | win rate | net/trade | total net | median-coin max DD |
|---|---|---|---|---|---|---|
| c1 | 15m | 7,574 | 42.9% | −0.132% | −9.98 | −46.1% |
| c1 | 1h | 1,188 | 47.4% | −0.083% | −0.98 | −16.0% |
| c2 | 15m | 12,728 | 36.2% | −0.143% | −18.21 | −76.6% |
| c2 | 1h | 2,227 | 42.2% | −0.072% | −1.61 | −15.9% |
| d_high_q | 15m | 432,396 | 40.6% | −0.156% | −675.11 | −2,841pp* |
| d_high_q | 1h | 110,331 | 44.3% | −0.132% | −145.67 | −710pp* |
| d_low_q | 15m | 449,575 | 35.9% | −0.142% | −637.23 | −2,730pp* |
| d_low_q | 1h | 122,374 | 42.0% | −0.117% | −143.71 | −630pp* |
| d_top_decile | 15m | 183,998 | 41.1% | −0.172% | −316.20 | −1,341pp* |
| d_top_decile | 1h | 47,694 | 44.6% | −0.119% | −56.54 | −295pp* |
| d_bot_decile | 15m | 194,437 | 35.1% | −0.141% | −273.73 | −1,160pp* |
| d_bot_decile | 1h | 54,873 | 41.5% | −0.121% | −66.35 | −288pp* |

\* DD in percentage points of cumulative per-trade returns, not a tradable equity curve (tens of thousands of overlapping signals per coin). The informative numbers are net/trade and total: **no rule survives fees on either timeframe; the best net/trade is −0.072% (1h c2).**

Why the P&L loses even though win rates are 35–47%: exit shares for d_high_q are TP 2.7% / SL 12.3% / time-stop 85.0% (15m; 1h: 2.7% / 11.2% / 86.1%). A 3×-range TP is almost never reached in 4 bars while the 1.5×-range SL is hit 4.5× as often — the ladder is decorative at this horizon and the time-stop exits average near zero minus fees.

## Magnitude diagnostic (confirms the prior finding)

Volume predicts **magnitude, not direction**: mean |ret4| after a signal bar vs base 0.687% (15m) / 1.386% (1h) — d_high_q 0.953% / 1.821%, d_top_decile 1.121% / 2.077%, d_low_q 0.517% / 1.095%, d_bot_decile 0.483% / 1.026%. High-volume bars are followed by bigger moves; low-volume bars by smaller ones; neither tells you which way.

## Per-coin notes (c1/c2 only; n ≥ 100)

Best cells are small-n and do not survive pooling: 15m c1 BNB 56.9% (n=248), UNI 55.5% (n=182); 1h c1 THETA 58.7% (n=126). Worst: 15m PEPE c2 39.7%, c1 40.2%. Full per-coin table is in `worker2-effort.json` (`per_coin`). No per-coin cell is claimed as an edge — the pooled result for both rules is negative.

## Verdict

**Effort-vs-result and volume percentile both fail as direction signals: every rule on both timeframes scores below chance on direction and loses money net of fees; volume percentile is no better than effort-vs-result (both ≈ −1.5 to −4.6pp vs chance), and high-volume bars are no more directional than low-volume bars — they are only more volatile.**
