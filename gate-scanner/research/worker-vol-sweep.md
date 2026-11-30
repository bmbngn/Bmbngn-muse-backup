# Worker results — Tests 7 & 10 (Binance BTC candle data)

Batch: 10-test sweep on Binance BTCUSDT spot. This worker did **tests 7 and 10 only**.

- **Data:** 1h candles `/tmp/btc_klines/*.zip` — 19,224 candles; 15m candles `/tmp/btc_klines15/*.zip` — 76,896 candles; window 16 Sep 2024 – 25 Nov 2026 (1h ends 25 Nov 23:00 UTC, 15m ends 25 Nov 23:45 UTC). All zips present locally, no re-download needed.
- **Timestamp normalisation:** open_time ≥ 1e14 divided by 1e6 (microseconds), else by 1e3 (ms) — as specified.
- **Definitions reused:** liquidity sweep exactly as in `/tmp/btc_ifvg.py` (see Test 10).
- **Script:** `~/workspace/gate-scanner/research/vol_sweep.py` (reproducible; re-run with `python3 vol_sweep.py`).
- **Honesty rule applied:** every headline rate below has n ≥ 100 unless flagged; split-sample is first 70% vs last 30% of the sample by candle index.

---

## TEST 7 — Volatility clustering (1h candles)

### Definitions
- |1h move| = |close − open| / open per 1h candle. n = 19,224.
- Median |1h move| = **0.202%**; 90th percentile = **0.698%**; mean = 0.310%.
- Autocorrelation: Pearson correlation of |1h move| with itself lagged 1, 2, 3 hours.
- Top-decile test: hours with |move| ≥ 90th percentile (n = 1,923 with a following hour). Question: is the *next* hour's |move| above the median?
- 24h test: rolling 24h windows (step 1h), window vol = sum of |1h moves| over the 24 hours. High-vol 24h = window sum in the top quartile of all rolling windows (threshold = 9.03% summed |move|). Next 24h = the following 24 *non-overlapping* hours — so the persistence result is not mechanical overlap between the two windows. Question: is the next 24h also top-quartile?
- Robustness check: non-overlapping 24h blocks (801 blocks, aligned to sample start) with the same top-quartile rule.
- Split-sample thresholds (median, 90th pct, top quartile) are the **global whole-sample** values, so the two halves are comparable.

### Results

| Measure | Headline | Base rate | n |
|---|---|---|---|
| Lag-1 autocorr of \|1h move\| | **0.260** | 0 (no clustering) | 19,223 pairs |
| Lag-2 autocorr | **0.191** | 0 | 19,222 pairs |
| Lag-3 autocorr | **0.179** | 0 | 19,221 pairs |
| Next hour above median after a top-decile hour | **70.4%** (1,354/1,923) | 50.0% by construction | 1,923 |
| Next 24h also top-quartile after a high-vol 24h | **55.5%** (2,651/4,777) | 25.0% by construction | 4,777 pairs |
| Next 24h also top-quartile, non-overlapping blocks | **57.0%** (114/200) | 25.0% by construction | 200 |

Extra colour (same data, not a separate test): mean next-24h summed |move| is 10.38% after a high-vol 24h vs 6.46% after a non-high 24h (non-overlapping blocks: 10.62% vs 6.39%).

### Split-sample (first 70% vs last 30%)

| Measure | First 70% | Last 30% |
|---|---|---|
| Lag-1 autocorr of \|1h move\| | 0.265 | 0.234 |
| Next hour above median after top-decile hour | **72.2%** (n_top = 1,487) | **64.4%** (n_top = 436) |
| Next 24h also top-quartile after high-vol 24h | **57.7%** (n_high = 3,845) | **46.5%** (n_high = 932) |

Clustering is present in both halves, somewhat weaker in the last 30% but still far above base in every cell. No cell is too small (smallest n = 436).

### Verdict
**Volatility clustering is real and robust in this sample.** A big hour is followed by an above-median hour 70% of the time (vs 50% base); a high-vol day is followed by another high-vol day ~55–57% of the time (vs 25% base). Autocorrelation decays with lag (0.26 → 0.19 → 0.18) but persists out to at least 3 hours.

### What it means for the Gate/Binance futures scanner
**Concrete improvement: yes — this justifies adaptive (volatility-scaled) stops and sizing.** A fixed-% stop is hit far more often in the high-vol regime that reliably follows a high-vol day, so stops should scale with recent realised vol (e.g. a multiple of recent 24h summed |move| or ATR) and/or position size should shrink after high-vol days. Caveat: clustering is about *magnitude*, not *direction* — it says nothing about which way price moves, so it supports vol-scaled risk, not directional timing. Do not use it to flip long/short bias.

---

## TEST 10 — Sweep depth vs reversal (15m candles)

### Definitions (exactly as in `/tmp/btc_ifvg.py`)
- **Sweep of highs:** a 15m candle with high above the highest high of the prior 20 candles, closing back *below* that high. **Sweep of lows:** mirror (low below the lowest low of the prior 20, close back above it).
- **Depth** = wick excess beyond the swing, as % of the swing price: (high − swing high)/swing high for highs; (swing low − low)/swing low for lows.
- **Buckets:** <0.1%, 0.1–0.3%, >0.3%.
- **Outcome (3h):** close 12 candles later vs the sweep candle's close. **Reversal direction** = opposite the sweep (sweep-of-highs → down; sweep-of-lows → up). Reported per bucket: mean signed 3h return (signed in the reversal direction, so positive = price went the reversal way) and directional hit rate (% of events where price ends 3h later in the reversal direction).
- **Counting:** every sweep candle is an event (no de-duplication in the headline numbers). A de-duplicated sensitivity check (≥12 candles apart per side) is reported at the bottom and agrees.
- **Base rates:** (a) unconditional 3h reversal rate after *any* sweep (pooled hit rate across all sweeps); (b) plain 3h directional base rate over all 15m candles.

### Results — headline (pooled, both directions)

| Depth bucket | n | Mean signed 3h ret | Hit rate | First 70% (n / ret / hit) | Last 30% (n / ret / hit) |
|---|---|---|---|---|---|
| <0.1% | 5,111 | **+0.013%** | **53.1%** | 3,605 / +0.008% / 52.6% | 1,506 / +0.026% / 54.5% |
| 0.1–0.3% | 2,050 | −0.001% | 51.2% | 1,484 / −0.002% / 51.8% | 566 / +0.001% / 49.6% |
| >0.3% | 417 | **−0.069%** | **47.2%** | 306 / −0.081% / 47.7% | 111 / −0.035% / 45.9% |
| **BASE — all sweeps pooled** | **7,578** | **+0.005%** | **52.3%** | 5,395 / +0.000% / 52.1% | 2,183 / +0.016% / 52.8% |

**Plain 3h directional base rate (all candles, n = 76,884):** close 12 candles later UP 50.7%, DOWN 49.3% — i.e. a coin-flip baseline of ~50% for any directional call.

### Results — split by side

| Bucket | Sweep-of-highs (n / ret / hit) | Sweep-of-lows (n / ret / hit) |
|---|---|---|
| <0.1% | 2,614 / +0.005% / 52.3% | 2,497 / +0.022% / 54.0% |
| 0.1–0.3% | 959 / −0.038% / 49.3% | 1,091 / +0.031% / 52.8% |
| >0.3% | 159 / −0.133% / 43.4% | 258 / −0.029% / 49.6% |
| All depths | 3,732 / −0.012% / 51.2% | 3,846 / +0.021% / 53.4% |

Side split in the last 30%: the >0.3% sweep-of-highs cell is **n = 43 — too small to trust** (hit 37.2% there is not a claimable rate); the pooled >0.3% cells (n = 417 overall, 306/111 by split) are above n = 100 and are the ones to judge by. The sweep-of-lows side shows the same *direction* of pattern (deepest bucket worst) but milder, and its >0.3% last-30% cell (n = 68) is also below 100.

### Depth distribution
Median sweep depth 0.058%, mean 0.098%, max 2.225%. Counts: <0.1% = 5,111; 0.1–0.3% = 2,050; >0.3% = 417. Deep sweeps are uncommon — only 5.5% of all sweeps exceed 0.3%.

### Sensitivity — de-duplicated sweeps (≥12 candles apart, per side)
n = 3,755. Pooled: hit 52.6%, mean signed ret +0.012%. By bucket: <0.1% hit 53.4% (n = 2,555); 0.1–0.3% hit 52.1% (n = 998); >0.3% hit **45.5%** (n = 202), mean signed ret −0.092%. Same pattern as the headline numbers — the result is not an artefact of overlapping/duplicate sweep events.

### Verdict
**No — a deeper sweep does NOT predict a better reversal. It predicts a slightly *worse* one.** Hit rate falls monotonically with depth (53.1% → 51.2% → 47.2%) and mean signed return goes from +0.013% to −0.069%; the pattern holds in both split-sample halves and in the de-duplicated sensitivity check. The deepest bucket actually reverses *less* often than a coin flip. This is the opposite of the ICT intuition that a deeper liquidity grab means a stronger reversal — a deep sweep looks more like genuine momentum/breakout pressure than a trap. Separately, the sweep alone is barely an edge at all: 52.3% hit vs ~50% base, with a mean signed 3h return of +0.005% — statistically a whisper, economically zero before costs.

### What it means for the Gate/Binance futures scanner
**No change.** Do not add a "deep sweep = stronger reversal" filter or bonus — the data says the opposite. Do not trade sweeps standalone either (52.3% hit, ~0.00% mean return over 3h is not a tradeable edge, and the scanner works on 24h closes, not 3h reversals). If sweeps are used at all, treat shallow sweeps as no better than neutral and deep sweeps (>0.3%) as a mild *continuation* warning, not a reversal signal — but the effect is small enough that the honest default is to ignore sweep depth entirely.

---

## Cross-test note
Test 7 gives the scanner something usable (vol-scaled risk). Test 10 takes something away (no sweep-depth reversal filter). Neither test supports any directional timing change: vol clustering predicts magnitude only, and sweep depth predicts reversal *negatively* with a near-zero mean return.
