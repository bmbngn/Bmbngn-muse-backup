# Volume-only Worker 1 — Volume Spike: Continuation vs Fade

## Fixed definitions (stated before results)

- **Volume measure: QUOTE VOLUME (USDT)** — Binance kline column 7. Not base volume.
- **Data:** Binance-vision monthly zips on disk, 24 coins (BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ), 15m + 1h. Window 2024-09-01 → 2026-11-26 (15m: 78,432 bars/coin, 1,882,368 total; 1h: 19,608 bars/coin, 470,592 total; no gaps).
- **Trailing window:** 30 days on the same timeframe, **excluding** the signal bar (median/percentile over bars i−W … i−1 only). 15m: W = 2,880 bars; 1h: W = 720 bars. No lookahead: everything used at signal i is known at i's close.
- **Triggers:**
  - **S2 (spike ≥2×):** quote_vol[i] ≥ 2 × trailing-30d median quote volume.
  - **S3 (spike ≥3×, 15m sensitivity only):** quote_vol[i] ≥ 3 × trailing-30d median.
  - **D10 (top decile):** quote_vol[i] ≥ 90th percentile of trailing-30d quote volume.
- **Signal direction d[i]:** +1 if close > open, −1 if close < open. Doji bars (close == open) have no direction and are **excluded** from both rules (counted separately).
- **(a) CONTINUATION:** trade in the signal-bar direction. **(b) FADE:** trade against it. Entry at the close of the signal bar.
- **Primary outcome:** sign of close[i+4] − close[i] (next 4 bars, same TF). **Secondary:** sign of close[i+1] − close[i]. Hit = trade direction equals outcome sign. Ties (diff == 0) excluded from hit-rate denominators, counted separately.
- **Base rate:** unconditional P(up) over all bars with a 4-bar (resp. 1-bar) outcome, pooled across coins: 15m P(up, 4-bar) = 49.42%, P(up, 1-bar) = 49.50%; 1h P(up, 4-bar) = 48.99%, P(up, 1-bar) = 49.48%.
- **Null hit rate (reported alongside):** expected hit rate under independence given the rule's own signal-direction mix = P(up)·P(sig up) + P(down)·P(sig down). With P(up) ≈ 0.5 this is ≈ 50.0% for every rule, so hit-minus-base and hit-minus-null differ by <0.6pp and the ranking is the same either way.
- **P&L backtest (per rule per TF):** entry at signal close; range R = signal-bar high − low; SL = 1.5×R from entry, TP = 3×R from entry (TP = 2× SL distance); time-stop at close of bar i+4. Within each of bars i+1…i+4, if the bar touches SL it exits at SL (SL wins same-bar SL/TP ties — conservative); else if it touches TP it exits at TP; else exit at close[i+4]. Fees 0.15% round trip on every trade. 1 unit notional per trade, no compounding, overlapping signals are separate trades. Win rate = fraction of trades with net P&L > 0 after fees. Max drawdown is on the cumulative per-trade-return curve (time-ordered), so it scales with trade count — mean/trade and win rate are the meaningful P&L numbers; "total net" is the uncompounded sum over all trades.
- **Honesty:** chronological; split-sample first 70% / last 30% by signal timestamp (pooled, time-ordered) reported for every rule; rates only when n ≥ 100 (all pooled n are ≫100; per-coin n also ≫100).

## Pooled results — 15m

Base: P(up, 4-bar) = 49.42%, P(up, 1-bar) = 49.50%.

| Rule | n | Hit 4-bar | Hit−base | Hit−null | Hit 1-bar | Split 4-bar first70 / last30 | P&L mean/trade | Win rate | P&L exits (TS / SL / TP) |
|---|---|---|---|---|---|---|---|---|---|
| S2 continuation | 403,401 | 47.94% | −1.48pp | −2.07pp | 47.50% | 47.99% / 47.81% | −0.1717% | 40.19% | 304,491 / 80,553 / 18,357 |
| S2 fade | 403,401 | **52.06%** | **+2.65pp** | **+2.07pp** | 52.50% | 52.01% / 52.19% | −0.1321% | 43.83% | 303,427 / 84,149 / 15,825 |
| D10 continuation | 183,998 | 47.40% | −2.02pp | −2.62pp | 47.57% | 47.50% / 47.14% | −0.1841% | 40.68% | 146,226 / 31,014 / 6,758 |
| D10 fade | 183,998 | **52.60%** | **+3.19pp** | **+2.62pp** | 52.43% | 52.50% / 52.86% | −0.1191% | 45.32% | 145,392 / 33,024 / 5,582 |
| S3 continuation | 236,666 | 47.61% | −1.80pp | −2.40pp | 47.54% | 47.76% / 47.26% | −0.1800% | 40.70% | 184,181 / 42,868 / 9,617 |
| S3 fade | 236,666 | **52.39%** | **+2.97pp** | **+2.40pp** | 52.46% | 52.24% / 52.74% | −0.1229% | 44.95% | 183,237 / 45,328 / 8,101 |

Spike frequency: S2 fires on 420,096/1,882,368 bars (22.3%; 16,695 doji excluded); D10 on 189,414 (10.1%); S3 on 245,145 (13.0%).

## Pooled results — 1h

Base: P(up, 4-bar) = 48.99%, P(up, 1-bar) = 49.48%.

| Rule | n | Hit 4-bar | Hit−base | Hit−null | Hit 1-bar | Split 4-bar first70 / last30 | P&L mean/trade | Win rate | P&L exits (TS / SL / TP) |
|---|---|---|---|---|---|---|---|---|---|
| S2 continuation | 90,221 | 48.31% | −0.68pp | −1.71pp | 47.44% | 48.69% / 47.41% | −0.1711% | 43.68% | 70,687 / 15,926 / 3,608 |
| S2 fade | 90,221 | **51.69%** | **+2.70pp** | **+1.71pp** | 52.56% | 51.31% / 52.59% | −0.1536% | 46.72% | 70,381 / 16,823 / 3,017 |
| D10 continuation | 47,694 | 48.22% | −0.77pp | −1.79pp | 47.35% | 48.73% / 47.03% | −0.1524% | 44.11% | 39,065 / 7,023 / 1,606 |
| D10 fade | 47,694 | **51.78%** | **+2.79pp** | **+1.79pp** | 52.65% | 51.27% / 52.97% | −0.1727% | 47.20% | 38,681 / 7,780 / 1,233 |

Spike frequency: S2 fires on 91,924/470,592 bars (19.5%; 1,703 doji excluded); D10 on 48,377 (10.3%).

## Breadth check (per-coin, S2, 4-bar)

- **15m fade:** all 24/24 coins above 50% (range 50.40% PENDLE → 52.84% POLYX); all 24/24 continuation below 50%. Split halves agree per coin (e.g. BTC fade 51.84% / 52.49%).
- **1h fade:** all 24/24 coins above 50% (range 50.30% FET → 53.54% RENDER); all 24/24 continuation below 50%.
- **P&L per coin:** every coin's fade mean/trade is negative at both TFs (15m: −0.107% POLYX → −0.161% FIL; 1h: −0.062% RENDER → −0.224% FET). No coin, no rule, no timeframe survives fees.

## Reading the P&L

The directional edge is real but small, and the trade structure wastes it. ~75–82% of trades exit at the 4-bar time-stop (SL/TP are 1.5×/3× a *spike* bar's range, so they are far away), and time-stop exits carry small moves. Best gross case (15m D10 fade): mean net −0.1191%/trade → gross ≈ +0.031%/trade before the 0.15% fee. The ~+2pp sign edge is worth only ~+0.03%/trade gross in this structure — about one-fifth of the fee. Win rates (40–47%) stay below 50% even for fade rules because the 3R TP is rarely reached (TP exits only 3–4.5% of trades) while SL exits run 17–21%.

## Verdict

**Fade beats continuation everywhere, but no spike rule survives fees: volume spikes mark short-term reversals, not continuations — a real ~+2pp sign edge that is too small and too far from the wide SL/TP to pay for itself.**

Best spike rule by hit-rate-minus-base: **15m top-decile fade, 52.60% vs base 49.42% (+3.19pp, n = 183,998)**. Worst: **15m top-decile continuation, 47.40% (−2.02pp, n = 183,998)**. Continuation is worse than a coin flip in all 10 rule/TF cells; fade is above 50% in all 10. No rule is net-profitable: best P&L is 15m D10 fade at −0.1191%/trade (win rate 45.32%); worst is 15m D10 continuation at −0.1841%/trade.

## Files

- Machine-readable: `worker1-spike.json` (per rule per TF per split: n, hit rates, base rates, null rates, P&L stats; per-coin breakdowns included)
- Script: `worker1-spike.py`
