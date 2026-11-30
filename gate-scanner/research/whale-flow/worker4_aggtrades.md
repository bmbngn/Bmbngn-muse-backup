# Worker 4 (retry) — Stage 2 aggTrades spot check: true whale identification

**Question:** does TRUE whale flow (individual aggTrades ≥ $100k) predict next-bar returns any better
than the Stage 0 kline proxy (net taker flow), whose linear signal is ~zero
(pooled corr(imb, r1) −0.0075 at 15m)?

**Answer: no. The cheap check is enough — close Stage 2, do not run the full window.**

## 1. Feasibility (checked BEFORE downloading)

Source: `https://data.binance.vision/data/spot/daily/aggTrades/<SYMBOL>/<SYMBOL>-aggTrades-<YYYY-MM-DD>.zip`
(all 14 HEADs returned HTTP 200). Window: **2026-11-19 → 2026-11-25 UTC** (7 days, 672 × 15m bars/coin).

| coin | daily zip MB (7 days) | 7-day total | max single day |
|---|---|---|---|
| BTCUSDT | 14.5, 26.7, 27.2, 14.9, 21.0, 18.2, 25.1 | **147.6 MB** | 27.2 MB |
| PEPEUSDT | 0.53, 0.72, 0.51, 0.30, 0.65, 0.50, 0.55 | **3.8 MB** | 0.72 MB |

**Downloaded: 14 files, 151.3 MB zipped** (BTC 147.6 MB + PEPE 3.8 MB). No cap triggered
(single-day cap was 500 MB; largest file 27.2 MB). Uncompressed: BTC ~859 MB, PEPE ~16 MB.
No file exceeded the cap, so the full 7-day plan ran for both coins.

**Full-window cost estimate (2024-09-01 → 2026-11-26, 817 days), NOT downloaded:**
BTC alone ≈ **17.2 GB zipped, ~100 GB uncompressed, ~1.16 billion trades**;
PEPE ≈ 440 MB zipped. 24 coins × 26 months is far larger and explicitly out of scope.

## 2. Whale-trade counts (7-day window)

Whale (primary): single aggTrade notional ≥ **$100,000**.
Whale (alt): notional ≥ 10× the coin's median trade notional in-window
(median from a 1-in-50 systematic sample). Taker buy = `NOT is_buyer_maker`
(`is_buyer_maker=True` means the buyer was the maker, so the taker sold).
Timestamps are microseconds, floored to the 15m UTC bar. No lookahead:
flow is aggregated within bar *t* only; forward returns use the bar-*t* close.

| | BTC | PEPE |
|---|---|---|
| Total trades | 9,942,100 | 203,750 |
| Total notional | $12,068.97M | $251.51M |
| Mean trades / 15m bar | 14,795 | 303 |
| Median trade notional | $28.10 | $92.86 |
| **Whale ≥$100k trades** | **10,823** (5,046 buy / 5,777 sell) | **150** (74 buy / 76 sell) |
| Whale ≥$100k notional | $2,053.46M (**17.0%** of total) | $21.02M (**8.4%** of total) |
| Bars with ≥1 whale trade | 649 / 672 (96.6%) | 90 / 672 (**13.4%**) |
| Median whale trades / whale-bar | 9 | 1 |
| Alt threshold (10× median) | $281 | $929 |
| Alt-"whale" trades | 2,467,588 (**97.3%** of notional) | 36,755 (**90.5%** of notional) |

**The alt definition collapses.** 10× a $28 median trade is $281 — still retail size.
It captures 97% of BTC notional and 90% of PEPE notional, i.e. it is not whale
identification at all (see §3: its imbalance correlates 0.98 with the proxy).
**PEPE is too sparse at $100k:** only 150 whale trades in 7 days, and most of its
90 whale-bars contain exactly one whale trade, so the imbalance is a ±1 binary.

## 3. Whale vs proxy — apples-to-apples on the SAME bars

Merged with `proxy_15m.csv.gz` for the same window: **1,268 bars** (BTC 633, PEPE 635;
39/37 bars lost to the proxy dust floor). Forward returns r1/r4 from proxy closes,
consecutive retained rows (definitions §5). Pearson correlations; SE ≈ 1/√n.

### Correlations with forward returns

| signal | coin | corr(imb, r1) | n | corr(imb, r4) | n |
|---|---|---|---|---|---|
| **Whale ≥$100k** | BTC | −0.003 | 616 | −0.048 | 613 |
| **Whale ≥$100k** | PEPE | +0.015 | 89 ⚠️ n<100 | +0.070 | 89 ⚠️ n<100 |
| **Whale ≥$100k** | **POOLED** | **+0.003** | **705** | **−0.020** | **702** |
| Alt (10× median) | POOLED | +0.017 | 1,266 | −0.026 | 1,260 |
| **Kline proxy** | BTC | +0.009 | 632 | −0.025 | 629 |
| **Kline proxy** | PEPE | +0.025 | 634 | −0.024 | 631 |
| **Kline proxy** | **POOLED** | **+0.021** | **1,266** | **−0.025** | **1,260** |

With n=705, SE ≈ 0.038: whale r1 +0.003 and r4 −0.020 are both statistically zero,
and indistinguishable from the proxy (+0.021 / −0.025, SE ≈ 0.028). Note the proxy
is slightly positive in this one week vs −0.0075 pooled over the full Stage 0 window —
one-week noise around zero, not a signal. True whale flow does **not** beat the proxy.

### Do they even measure the same thing?

| pair | BTC | PEPE | POOLED |
|---|---|---|---|
| corr(whale ≥$100k imb, proxy imb) | 0.611 (n=617) | 0.786 (n=90) | **0.667** (n=707) |
| corr(alt imb, proxy imb) | 0.992 (n=633) | 0.975 (n=635) | **0.979** (n=1,268) |

Related but not identical for the $100k definition (0.67 pooled) — the whale slice
carries genuinely different information, it just doesn't predict. The alt definition
is a proxy clone (0.98), as expected from §2.

Magnitude check: corr(|whale imb|, |r1|) pooled +0.110 vs proxy +0.035 — but per-coin
it is −0.013 (BTC) and +0.018 (PEPE): the pooled number is a BTC/PEPE regime-mixing
artifact, not a directional edge, and |imb| was already negative for the proxy in
Stage 0 (−0.076 pooled full-window).

### Top-decile trigger (follow vs fade), hit rate vs base rate

Top decile = imbalance ≥ 90th percentile within the (pooled/per-coin) defined bars.
"Follow" = next return > 0; "fade" = next return < 0. n≥100 rule applied.

| trigger → r1 | top-decile n | follow hit | fade hit | base up-rate |
|---|---|---|---|---|
| **Whale ≥$100k, pooled** | 71 ⚠️ | 43.7% | 47.9% | 46.8% |
| **Kline proxy, pooled** | 127 | 42.5% | 36.2% | 43.0% |
| Whale ≥$100k, BTC | 62 ⚠️ | 51.6% | 48.4% | 46.9% |
| Kline proxy, BTC | 64 ⚠️ | 54.7% | 45.3% | 46.8% |
| Whale ≥$100k, PEPE | — | skipped, n=89 < 100 | — | 39.2% |
| Kline proxy, PEPE | 64 ⚠️ | 43.8% | 29.7% | 39.3% |

| trigger → r4 | top-decile n | follow hit | fade hit | base up-rate |
|---|---|---|---|---|
| **Whale ≥$100k, pooled** | 71 ⚠️ | 33.8% | 59.2% | 43.4% |
| **Kline proxy, pooled** | 126 | 32.5% | 57.9% | 43.0% |

⚠️ Per-coin decile cells are n=62–64, below the n≥100 rule — shown for completeness,
not claimable. The pooled whale r1 follow rate (43.7%, n=71) is *below* its base rate;
the r4 "fade" (59.2% vs 56.6% base down-rate) is +2.6pp on n=71 and the proxy shows
the same pattern (57.9% vs 57.0%) — a down-drift week, not a whale-specific signal.
No trigger, follow or fade, beats its base rate by more than ~1 SE anywhere.

## 4. Recommendation: SKIP full Stage 2 — close it on this cheap check

- True whale flow (≥$100k/trade) is **zero** where the proxy is zero: pooled
  corr +0.003 (r1) / −0.020 (r4), top-decile follow 43.7% vs 46.8% base. Nothing
  in the numbers justifies spending ~17 GB / ~1.2B rows (BTC alone) to re-test
  the same zero over 817 days.
- The alt 10×-median definition is unusable as "whale" identification (97% of
  BTC notional; corr 0.98 with the proxy). Any future whale work needs a much
  higher relative bar (e.g. ≥$100k absolute, or ≥100× median).
- PEPE at $100k is too sparse (150 trades / 7 days) for a 15m-bar signal; a
  meme-coin whale test would need a lower absolute bar and still faces the
  single-trade-binary problem.

## Files

- `worker4_aggtrades.json` — all numbers above (feasibility, counts, tests, recommendation)
- `worker4_aggtrades.md` — this report
- `worker4_bars.csv` — per-bar whale aggregates merged with proxy closes + r1/r4 (1,268 rows)
- `worker4_analyze.py` — reproducible analysis script (chunked zip reads; pandas 2.1.4)
