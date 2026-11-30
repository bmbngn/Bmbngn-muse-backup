# Worker 2 — Follow vs Fade the top-decile taker flow (rules a & b)

Research only — no scanner changes. Full per-rule tables in
`worker2_follow_fade.json` (same directory). Script: `worker2_compute.py`.

## Method (fixed, per `definitions.md`)

- Data: `proxy_15m.csv.gz` (1,764,404 rows) and `proxy_1h.csv.gz` (438,194 rows),
  24 coins, Binance spot. Filter `imb_pctile.notna()` (first W bars/coin are warm-up).
  Common retained window 2024-09-01 → 2026-11-26 UTC (15m end 23:00, 1h end 21:00).
- Forward returns from **consecutive retained rows** per coin: r1 = next-bar
  close / signal close − 1; r4 = 4-bars-ahead close / signal close − 1.
  `imb_pctile` and the dust floor use strictly prior bars only — no lookahead.
- (a) FOLLOW: LONG if `imb_pctile ≥ 0.90`, SHORT if `≤ 0.10`.
  (b) FADE: exact opposite. Entry at signal-bar close.
- Hit: LONG hit if r > 0, SHORT hit if r < 0 (r = 0 counts as a miss).
- Base rate: **population** P(up) / P(down) for that horizon/TF over all retained
  bars with that forward return (LONG base = P(up), SHORT base = P(down);
  pooled base = n-weighted average of the two side bases). Per-coin base is that
  coin's own population P(up)/P(down); split-sample bases are recomputed within
  each half. (An earlier draft used the signal subset as its own base, which
  makes pooled diff identically zero — caught and fixed; bases below are
  population bases.)
- Split-sample: global chronological split at the 70th percentile of retained-bar
  timestamps — 15m cutoff 2026-03-28 14:45 UTC; 1h cutoff 2026-04-05 20:00 UTC.
- P&L (4-bar setup only): entry at signal close, SL −1.0%, TP +1.5%, max hold
  4 bars, 0.15% round-trip fees. TP/SL evaluated on the **closes** of the next
  4 bars only (no intrabar high/low in the data): exit at the first breaching
  close, realised return = that close's return (not clipped to the TP/SL level);
  no breach → exit at 4th-bar close. Every signal is one trade, so trades
  overlap heavily — **total net P&L and max drawdown are sums over overlapping
  trades (trade-return units), not a deployable portfolio return**; net P&L
  per trade is the interpretable number. Equity curve = cumulative sum of
  per-trade net returns sorted by (ts, coin); max drawdown = max peak-to-trough
  fall of that curve.

## Base rates (pooled, all retained bars)

| TF | horizon | n | P(up) | P(down) | P(flat) |
|---|---|---|---|---|---|
| 15m | 1 bar | 1,748,196 | 0.4623 | 0.4719 | 0.0658 |
| 15m | 4 bars | 1,748,124 | 0.4772 | 0.4875 | 0.0353 |
| 1h | 1 bar | 420,847 | 0.4776 | 0.4881 | 0.0343 |
| 1h | 4 bars | 420,775 | 0.4811 | 0.5010 | 0.0179 |

Note P(down) > P(up) at every horizon — the pooled base for a SHORT is higher
than for a LONG, which is why per-side diffs (not raw hit rates) are the
comparison. Signals are ~20% of bars in every cell (~10% per tail, as expected
for deciles).

## Main table — hit rate vs base (diff = hit rate − base, in pp)

| Rule | TF | Horizon | Side | n | Hit rate | Base | Diff |
|---|---|---|---|---|---|---|---|
| FOLLOW | 15m | 1 bar | LONG | 179,263 | 0.4395 | 0.4623 | −2.28 pp |
| FOLLOW | 15m | 1 bar | SHORT | 179,426 | 0.4531 | 0.4719 | −1.88 pp |
| FOLLOW | 15m | 1 bar | **POOLED** | **358,689** | **0.4463** | **0.4671** | **−2.08 pp** |
| FOLLOW | 15m | 4 bars | LONG | 179,253 | 0.4603 | 0.4772 | −1.69 pp |
| FOLLOW | 15m | 4 bars | SHORT | 179,411 | 0.4758 | 0.4875 | −1.17 pp |
| FOLLOW | 15m | 4 bars | **POOLED** | **358,664** | **0.4681** | **0.4824** | **−1.43 pp** |
| FOLLOW | 1h | 1 bar | LONG | 43,397 | 0.4556 | 0.4776 | −2.20 pp |
| FOLLOW | 1h | 1 bar | SHORT | 43,626 | 0.4724 | 0.4881 | −1.56 pp |
| FOLLOW | 1h | 1 bar | **POOLED** | **87,023** | **0.4640** | **0.4829** | **−1.88 pp** |
| FOLLOW | 1h | 4 bars | LONG | 43,390 | 0.4674 | 0.4811 | −1.37 pp |
| FOLLOW | 1h | 4 bars | SHORT | 43,618 | 0.4976 | 0.5010 | −0.34 pp |
| FOLLOW | 1h | 4 bars | **POOLED** | **87,008** | **0.4825** | **0.4911** | **−0.85 pp** |
| FADE | 15m | 1 bar | LONG | 179,426 | 0.4756 | 0.4623 | +1.33 pp |
| FADE | 15m | 1 bar | SHORT | 179,263 | 0.4890 | 0.4719 | +1.71 pp |
| FADE | 15m | 1 bar | **POOLED** | **358,689** | **0.4823** | **0.4671** | **+1.52 pp** |
| FADE | 15m | 4 bars | LONG | 179,411 | 0.4866 | 0.4772 | +0.94 pp |
| FADE | 15m | 4 bars | SHORT | 179,253 | 0.5016 | 0.4875 | +1.41 pp |
| FADE | 15m | 4 bars | **POOLED** | **358,664** | **0.4941** | **0.4824** | **+1.17 pp** |
| FADE | 1h | 1 bar | LONG | 43,626 | 0.4912 | 0.4776 | +1.36 pp |
| FADE | 1h | 1 bar | SHORT | 43,397 | 0.5069 | 0.4881 | +1.89 pp |
| FADE | 1h | 1 bar | **POOLED** | **87,023** | **0.4991** | **0.4828** | **+1.62 pp** |
| FADE | 1h | 4 bars | LONG | 43,618 | 0.4823 | 0.4811 | +0.12 pp |
| FADE | 1h | 4 bars | SHORT | 43,390 | 0.5127 | 0.5010 | +1.16 pp |
| FADE | 1h | 4 bars | **POOLED** | **87,008** | **0.4974** | **0.4910** | **+0.64 pp** |

Reading: **following top-decile flow loses to base in all 8 pooled cells
(−0.85 to −2.08 pp); fading it beats base in all 8 (+0.64 to +1.62 pp).**
The effect is symmetric — both LONG and SHORT sides flip sign between the
rules — and strongest at the 1-bar horizon, decaying by 4 bars. This matches
the Stage 0 linear diagnostic (pooled corr(imb, r1) ≈ −0.006 to −0.008):
extreme net taker flow mean-reverts over the next bar(s).

## Split-sample stability (pooled hit-rate-minus-base)

| Rule | TF | Horizon | First 70% (n, diff) | Last 30% (n, diff) |
|---|---|---|---|---|
| FOLLOW | 15m | 1 bar | n=250,454, −2.09 pp | n=108,235, −2.04 pp |
| FOLLOW | 15m | 4 bars | n=250,454, −1.49 pp | n=108,210, −1.30 pp |
| FOLLOW | 1h | 1 bar | n=60,647, −2.07 pp | n=26,376, −1.45 pp |
| FOLLOW | 1h | 4 bars | n=60,647, −0.69 pp | n=26,361, −1.22 pp |
| FADE | 15m | 1 bar | n=250,454, +1.59 pp | n=108,235, +1.37 pp |
| FADE | 15m | 4 bars | n=250,454, +1.29 pp | n=108,210, +0.91 pp |
| FADE | 1h | 1 bar | n=60,647, +1.79 pp | n=26,376, +1.25 pp |
| FADE | 1h | 4 bars | n=60,647, +0.50 pp | n=26,361, +0.97 pp |

Sign is the same in **both halves of all 8 cells** — no sign flip anywhere.
Per-side split diffs are also same-signed in every half (worst case: FADE 1h
4-bar LONG first 70% −0.14 pp, the only per-side exception, vs SHORT +1.15 pp
in the same half).

## Per-coin agreement (per-coin hit-rate-minus-base, coin's own base)

| Rule | TF | Horizon | Coins beat base | Coins lose | Best coin (diff, n) | Worst coin (diff, n) |
|---|---|---|---|---|---|---|
| FOLLOW | 15m | 1 bar | 0 / 24 | 24 | PENDLE −0.80 pp (n=15,067) | ETH −3.72 pp (n=14,936) |
| FOLLOW | 15m | 4 bars | 0 / 24 | 24 | BNB −0.42 pp (n=14,956) | ETH −2.53 pp (n=14,935) |
| FOLLOW | 1h | 1 bar | 1 / 24 | 23 | PENDLE +0.19 pp (n=3,686) | PEPE −3.33 pp (n=3,612) |
| FOLLOW | 1h | 4 bars | 5 / 24 | 19 | BNB +0.69 pp (n=3,633) | STRK −2.25 pp (n=3,602) |
| FADE | 15m | 1 bar | **24 / 24** | 0 | ETH +3.69 pp (n=14,936) | PENDLE +0.35 pp (n=15,067) |
| FADE | 15m | 4 bars | **24 / 24** | 0 | ETH +2.53 pp (n=14,935) | IMX +0.38 pp (n=15,146) |
| FADE | 1h | 1 bar | 21 / 24 | 3 | BTC +3.26 pp (n=3,643) | POLYX −0.61 pp (n=3,684) |
| FADE | 1h | 4 bars | 17 / 24 | 7 | BTC +2.21 pp (n=3,641) | BNB −0.68 pp (n=3,633) |

The 15m result is unanimous: every one of 24 coins loses to base when
following and beats base when fading, at both horizons. At 1h the fade edge
is broad but not unanimous (losers at 4 bars: BNB, INJ, POLYX, ETH, SOL,
QNT, PENDLE — all within −0.68 pp of base). The largest fade edges are in
the majors (ETH/BTC/SOL at 15m 1-bar: +3.69/+3.61/+2.99 pp), the smallest in
thin alts — consistent with Stage 0's finding that imbalance autocorrelation
is highest in majors. Full per-coin diffs are in the JSON (`detail` arrays).

## P&L backtest (uniform, 4-bar setup; SL −1.0%, TP +1.5%, 0.15% fees)

| Rule | TF | Trades | Win rate | Gross P&L / trade | Net P&L / trade | Total net P&L* | Max drawdown* |
|---|---|---|---|---|---|---|---|
| FOLLOW | 15m | 358,664 | 39.03% | −0.0107% | **−0.1607%** | −576.48 | 576.51 |
| FADE | 15m | 358,664 | 41.36% | +0.0090% | **−0.1410%** | −505.69 | 505.75 |
| FOLLOW | 1h | 87,008 | 43.05% | −0.0068% | **−0.1568%** | −136.47 | 136.87 |
| FADE | 1h | 87,008 | 44.52% | +0.0029% | **−0.1471%** | −127.98 | 128.46 |

\* Total net P&L and max drawdown are sums over overlapping trades
(trade-return units, see Method) — not a portfolio return. Net P&L per trade
is the comparable figure.

**Both rules lose money on every cell, including fade.** Fade's gross edge is
real but microscopic (+0.009% per trade at 15m, +0.003% at 1h — i.e. the
+1.2–1.5 pp hit-rate edge on ~0.1%-scale next-bar moves) and the 0.15%
round-trip fee is ~17× larger than the 15m gross edge. Follow is worse on
both gross and net in every cell. The equity curve declines almost
monotonically in all four backtests (max drawdown ≈ |total net P&L|).

## One-line read

Fading top-decile taker flow predicts direction a little (a real, stable,
unanimous-at-15m mean-reversion of ~+1–1.6 pp over base), but following it
predicts the wrong way — and neither is tradeable: the fade edge is ~0.01%
per trade gross against 0.15% fees, so both rules lose ~0.14–0.16% per trade
net.
