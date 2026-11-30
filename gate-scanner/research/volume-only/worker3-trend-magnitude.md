# Worker 3 — Volume trend, magnitude replication, straddle feasibility

Volume-only test, 24 coins (BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS,
SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ),
Binance vision klines, 1 Sep 2024 – 26 Nov 2026. 1,882,368 bars at 15m; 470,592 at 1h.
Machine-readable results: `worker3-trend-magnitude.json`.

## Fixed definitions (written before results)

- **Volume measure: QUOTE VOLUME (USDT)**, Binance kline column 7.
- **(e) Volume trend:** OLS slope of log quote volume over the last **N** bars ending at
  the signal bar's close (inclusive). Rising = slope > 0; falling = slope < 0.
  Tested N=8 and N=24 at 15m, N=24 at 1h. Both arms trade **in the direction of the
  signal bar** (sign of close−open; doji skipped). Entry at signal close.
  Primary outcome: sign of return over the **next 4 bars**; secondary: next 1 bar.
  Base rate = unconditional P(up) per timeframe.
- **P&L frame (trend + straddle):** SL = 1.5× signal-bar range, TP = 2× SL (= 3× range),
  time-stop at 4 bars, **0.15% round-trip fees**. Range = (high−low)/close(signal).
  Same-bar SL/TP touch resolves SL first (conservative). Time-stop exit at close(t+4).
- **(2) Magnitude:** top-decile volume bar = quote volume ≥ 90th percentile of the
  trailing 30 days (2,880 bars at 15m, 720 at 1h, window ending at the signal bar,
  inclusive; Sep 2024 is warmup). "Big" = |return over next 4 bars| ≥ 3%
  (sensitivities ≥ 2%, ≥ 5%).
- **(3) Straddle (15m only):** on a top-decile volume bar open **both** a long and a
  short at the signal close, 1 unit notional each (pair notional = 2). Each leg stops
  at 1.5× signal range, TPs at 3× signal range; both legs close at the 4-bar horizon.
  Fees 0.15% round trip **per leg**. Net per trade reported as % of pair notional.
- **Honesty rules:** chronological, no lookahead (signals use bars ≤ t only), n≥100 to
  report a rate, split-sample first 70% / last 30% chronological per coin.

## (e) Volume trend — no edge

Base rates: P(up next 4 bars) = 47.55% at 15m, 48.04% at 1h. P(up next 1 bar) = 46.05% / 47.65%.

| Rule | Arm | Split | n | Hit next-4 | Hit−base | Hit next-1 | Mean net/trade | TP / SL / TIME |
|---|---|---|---|---|---|---|---|---|
| 15m N=8 | rising | all | 854,637 | 46.64% | **−0.91pp** | 44.70% | −0.166% | 6.3% / 25.1% / 68.6% |
| 15m N=8 | rising | first70 | 602,927 | 46.68% | −0.87pp | 45.03% | −0.169% | 5.9% / 24.9% / 69.2% |
| 15m N=8 | rising | last30 | 251,710 | 46.53% | −1.02pp | 43.93% | −0.158% | 7.1% / 25.7% / 67.2% |
| 15m N=8 | falling | all | 891,606 | 47.03% | **−0.52pp** | 45.12% | −0.160% | 8.5% / 31.1% / 60.4% |
| 15m N=8 | falling | first70 | 632,334 | 47.18% | −0.37pp | 45.48% | −0.159% | 8.2% / 30.7% / 61.1% |
| 15m N=8 | falling | last30 | 259,272 | 46.64% | −0.91pp | 44.23% | −0.161% | 9.2% / 32.1% / 58.7% |
| 15m N=24 | rising | all | 861,187 | 46.90% | −0.65pp | 45.21% | −0.165% | 6.6% / 26.2% / 67.3% |
| 15m N=24 | falling | all | 884,695 | 46.77% | −0.78pp | 44.63% | −0.160% | 8.2% / 30.1% / 61.6% |
| 1h N=24 | rising | all | 220,376 | 47.87% | −0.17pp | 46.65% | −0.159% | 6.4% / 24.3% / 69.3% |
| 1h N=24 | falling | all | 232,119 | 48.35% | **+0.31pp** | 46.19% | −0.163% | 8.5% / 30.1% / 61.4% |
| 1h N=24 | falling | first70 | 163,019 | 48.59% | +0.55pp | 46.38% | −0.159% | 8.3% / 29.9% / 61.8% |
| 1h N=24 | falling | last30 | 69,100 | 47.79% | −0.25pp | 45.74% | −0.170% | 8.9% / 30.6% / 60.4% |

**Best hit-rate-minus-base: +0.31pp (1h, N=24, falling volume, n=232,119)** — and it
flips sign in the last-30% split (−0.25pp), so it is noise, not an edge. Every 15m arm
is *below* base: trading in the direction of the signal bar after a volume trend is
slightly worse than a coin flip. All 12 arm/split P&L rows lose ≈ −0.16% per trade
net of fees. **Volume trend does not predict direction.**

## (2) Magnitude replication — YES, it replicates

P(big move over next 4 bars | top-decile volume bar) vs base rate, pooled 24 coins:

| Timeframe | Split | n (top) | \|ret4\| ≥ 2% | \|ret4\| ≥ 3% | \|ret4\| ≥ 5% |
|---|---|---|---|---|---|
| 15m | all | 188,940 | **15.05% vs 5.44%** (2.8×) | **6.54% vs 1.85%** (3.5×) | **1.70% vs 0.36%** (4.7×) |
| 15m | first70 | 130,403 | 16.25% vs 6.04% | 7.11% vs 2.07% | 1.84% vs 0.40% |
| 15m | last30 | 58,537 | 12.36% vs 4.11% | 5.28% vs 1.36% | 1.39% vs 0.26% |
| 1h | all | 47,909 | **36.39% vs 22.00%** (1.7×) | **21.51% vs 10.69%** (2.0×) | **7.96% vs 3.00%** (2.7×) |
| 1h | first70 | 33,105 | 38.22% vs 23.89% | 22.77% vs 11.79% | 8.55% vs 3.41% |
| 1h | last30 | 14,804 | 32.28% vs 17.80% | 18.69% vs 8.26% | 6.64% vs 2.09% |

The lift holds in **both** chronological halves and for **every one of the 24 coins**
(per-coin ≥3% at 15m, top vs base: BTC 0.73%/0.16%, ETH 2.36%/0.67%, BNB 1.07%/0.27%,
PEPE 10.19%/2.78%, STRK 12.57%/3.19% — full table in the JSON). Absolute rates are
lower than the earlier batch's 35.9% vs 19.8% (that was a longer horizon / different
"big" definition), but the finding itself — volume spikes predict *magnitude*, with a
2–3.5× lift — **replicates cleanly**.

**Direction check (reverse):** P(up | big ≥3% move follows a spike) = **55.01%**
(n=12,364) at 15m, **52.31%** (n=10,304) at 1h — above 50%, but the control kills it:
P(up | big ≥3% move, *all* bars, no volume condition) = **53.11%** (n=34,170) at 15m
and **50.84%** (n=49,770) at 1h. The spike adds only +1.9pp / +1.5pp over the
background up-tilt of big moves in this window (bull-market drift). And P(up | top-decile
bar) itself is just 48.58% at 15m vs a 47.55% base. **Volume predicts magnitude, not
direction** — the earlier finding stands.

## (3) Straddle — does NOT survive fees

15m, 188,940 top-decile signals (130,403 first70 / 58,537 last30):

| Split | Trades | Mean net / trade (pair notional) | Total net | Median | Pair-net > 0 | Both legs SL | One leg TP (= one TP + one SL) | Max DD* |
|---|---|---|---|---|---|---|---|---|
| all | 188,940 | **−0.150%** | −286.33 | −0.150% | 12.02% | 0.96% | 6.88% | 286.33 |
| first70 | 130,403 | −0.150% | −196.07 | −0.150% | 12.11% | 0.88% | 6.63% | 196.07 |
| last30 | 58,537 | −0.154% | −90.27 | −0.175% | 11.83% | 1.14% | 7.45% | 90.27 |

Mean signal-bar range 1.50%. A leg TPs only 6.88% of the time (needs a 4.5% move in
4 bars); both legs stopping out (whipsaw) is rare (0.96%) — the modal outcome is both
legs drifting to the 4-bar horizon near entry and each paying 0.15% in fees, hence the
median −0.150%. Long leg mean −0.13%, short leg mean −0.17% (symmetric — no direction).

**Breakeven:** a TP+SL pair outcome nets (3r − 1.5r − 2×0.15%)/2 = (1.5r − 0.30%)/2,
so it only profits when the signal-bar range r ≥ **0.20%** (mean r is 1.50%, so that
bar is cleared) — but the binding constraint is the hit rate. In the clean two-outcome
case (TP+SL vs both-SL), breakeven needs a **71.1%** TP+SL rate; observed is **6.9%**.
Equivalently, at the observed 6.9% TP rate the winning leg would need to pay roughly
10× its 3×-range TP to cover the bleed. **The magnitude edge is real but not
tradeable with this construction: two fee charges plus a 4.5% TP hurdle inside 4 bars
kill it.**

## One-line verdict

**Volume trend is noise (best +0.31pp, sign-flips out of sample), the magnitude finding
replicates strongly (top-decile volume → 3.5× the base rate of ≥3% next-4-bar moves at
15m), but the straddle loses −0.15% per trade — a magnitude edge with no direction is
not tradeable at these fees and this TP hurdle.**

## Notes / caveats

- *Max drawdown is indicative only: cumulative sum over the pooled trade sequence
  ordered coin-major, not a true time-ordered equity curve (signals overlap in time).
  "Total net" is the sum of per-trade % returns, same caveat.
- Data quirk found and handled: monthly zips store timestamps in milliseconds, daily
  Nov-2026 zips in microseconds; loader normalises per file (median > 1e14 ⇒ µs).
- Validation: the vectorised trade simulator was checked against a brute-force
  per-trade loop on BTC 15m rising N=8 (first 20,000 signals) — identical hit rates,
  TP/SL/TIME splits and mean net (−0.158%). An earlier run had a bug (no-hit bars
  counted as SL, TIME=0); it was fixed and the whole run repeated.
- Script: `worker3.py` in this directory. JSON: `worker3-trend-magnitude.json`.
