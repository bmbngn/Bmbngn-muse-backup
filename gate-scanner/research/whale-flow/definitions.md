# Whale-flow proxy — Stage 0 definitions and data notes

Shared dataset for the whale-flow test (workers 2–3 read these files; do not
re-derive the proxy). Built 2026-11-28 by `build_proxy.py` in this directory.
Research only — no trading rules were run from these files.

## Files

| file | rows | size | content |
|---|---|---|---|
| `proxy_15m.csv.gz` | 1,764,404 | 72 MB | one row per retained 15m bar × 24 coins |
| `proxy_1h.csv.gz` | 438,194 | 18 MB | one row per retained 1h bar × 24 coins |
| `stats.json` | — | 53 KB | pooled + per-coin stats (same numbers as §6) |
| `build_proxy.py` | — | — | the exact builder (re-runnable) |
| `build.log` | — | — | per-coin build log |

Columns (identical in both files): `coin, ts, close, quote_volume,
taker_buy_quote, buy_share, imbalance, imb_pctile`.

- `coin`: BTC, ETH, BNB, SOL, PEPE, LINK, TAO, RENDER, FET, AXS, SAND, IMX,
  ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ
  (all quoted USDT, Binance spot).
- `ts`: bar open time, UTC, ISO `YYYY-MM-DDTHH:MM:SSZ`.
- `close`: Binance kline close. `quote_volume`: kline col 7 (quote asset
  volume, USDT). `taker_buy_quote`: kline col 10 (taker buy quote asset
  volume, USDT).

## 1. Source data — taker columns were already on disk, no re-download

Source: `~/workspace/gate-scanner/research/data/<coin>_klines15|1h/` —
Binance `data.binance.vision` monthly zips (Sep 2024–Oct 2026) + daily zips
(2026-11-01…26), 52 zip files per coin per timeframe. The cached zips carry
all 12 Binance kline columns, including col 7 (quote volume) and col 10
(taker buy quote volume). **No re-download was needed.**

Data quirks found (all handled in the builder, none required dropping a coin):

- **Mixed timestamp units.** Monthly zips use milliseconds; the Nov-2026
  daily zips use microseconds (e.g. `1795651200000000`). Converted per row:
  values > 10^14 are treated as µs and divided by 1000. A naive whole-file
  conversion would have corrupted the monthly rows to 1970 dates.
- **Zero-volume bars.** 15m: POLYX 1,012, THETA 84, IMX 56, AR 14, QNT 13,
  STRK 5, AXS 4, OP 1 (total 1,189 of 1,882,368 raw bars). 1h: POLYX 2.
  These bars have `quote_volume = 0` (no trades) and are excluded from the
  output per §2. No missing/NaN closes or taker values anywhere.
- **No gaps, no duplicates.** After per-row unit conversion and
  dedupe-by-timestamp, every coin/TF is a continuous bar grid with zero
  missing steps: 78,432 bars (15m) and 19,608 bars (1h) per coin raw.
- **Sanity check passed: `buy_share` in [0, 1] everywhere.** Zero
  violations in all 2,352,958 raw bars (`taker_buy_quote ≤ quote_volume`
  in every bar). Several thin alts do hit exactly 0.0 / 1.0 (single-trade
  bars); the dust floor (§4) removes most of those.

## 2. Definitions (fixed, no variations)

- `buy_share = taker_buy_quote / quote_volume` per bar. Bars with
  `quote_volume` 0 or missing are **excluded from the output** (not set to
  NaN — the row is absent).
- `imbalance = 2 * buy_share − 1`, in [−1, +1]. Positive = net taker buying.
- `imb_pctile[t] = (#{prior < imbalance[t]} + 0.5 * #{prior == imbalance[t]}) / W`,
  i.e. scipy `percentileofscore(kind='mean')`, range [0, 1], average ties.
  The window is the **strictly prior W bars, trailing only, no lookahead**:
  W = 672 bars for 15m (7 days), W = 720 bars for 1h (30 days). The first W
  **retained** bars per coin have `imb_pctile` empty (NaN) — no percentile
  until the window is full. Sanity: P(imb_pctile ≥ 0.90) ≈ 0.10 and
  P(imb_pctile ≥ 0.99) ≈ 0.011 in both files, as expected for a rank.
- This is a **kline proxy for whale flow, not whale identification**:
  klines cannot identify individual whales. Net taker flow per bar is the
  proxy; true whale identification from aggTrades is Stage 2 (separate worker).

## 3. Coverage

Raw coverage is identical for all 24 coins in both timeframes:
**2024-09-01 00:00 UTC → 2026-11-26 23:45 UTC (15m) / 23:00 UTC (1h)**.
The earlier phases' trading window (Jul 2025 → Nov 2026) lies fully inside.

Output coverage per coin (first/last **retained** timestamp; first is
2024-09-01 00:00 UTC for every coin/TF; last varies because the dust floor
can remove the final low-volume bars):

15m last timestamps — 23:45: BTC, ETH, PEPE, LINK, TAO, FET, SAND, IMX, OP,
PENDLE, QNT, POLYX, FIL, AR, THETA, INJ. 23:30: AXS, RENDER, ARB, STRK, UNI,
AAVE. 23:15: SOL. 23:00: BNB.
Common retained window, 15m: **2024-09-01 00:00 → 2026-11-26 23:00 UTC**
(BNB is the binding coin).

1h last timestamps — 23:00: all coins except ARB (21:00), BNB (22:00),
UNI (22:00).
Common retained window, 1h: **2024-09-01 00:00 → 2026-11-26 21:00 UTC**
(ARB is the binding coin).

Output row counts: 15m ≈ 72,863–73,828 per coin (raw 78,432);
1h ≈ 18,063–18,489 per coin (raw 19,608). Exact counts per coin are in
`stats.json` (`coins.<COIN>.output_rows`).

## 4. Dust-bar check — floor APPLIED

**Decision: apply the volume floor.** Extreme `buy_share` values cluster
heavily on tiny-volume bars at 15m (pre-floor, valid bars only; "extreme" =
`buy_share ≤ 0.05` or `≥ 0.95`):

| coin (15m) | P(extreme) | median QV, extreme bars / overall | extreme rate, bottom vol decile | extreme rate, top half of volume |
|---|---|---|---|---|
| POLYX | 9.60% | 0.095× | 47.8% | 0.85% |
| THETA | 5.32% | 0.102× | 24.2% | 0.44% |
| IMX | 3.36% | 0.086× | 16.4% | 0.18% |
| AR | 2.36% | 0.108× | 13.6% | 0.18% |
| QNT | 2.19% | 0.149× | 11.5% | 0.35% |
| STRK | 0.90% | 0.072× | 7.2% | 0.03% |
| AXS | 0.76% | 0.139× | 4.8% | 0.11% |
| SAND | 0.70% | 0.125× | 4.1% | 0.07% |
| PEPE | 0.29% | 0.080× | 2.2% | 0.00% |
| RENDER | 0.11% | 0.082× | 0.8% | 0.01% |
| BTC / ETH / SOL | 0.00% | — | 0.00% | 0.00% |

Majors have essentially no extreme bars; the effect is entirely in thin
alts, i.e. single tiny trades printing `buy_share` 0 or 1. At 1h the effect
is weaker but still present (POLYX 0.87% extreme, bottom-decile rate 6.6%
vs 0.02% top half).

**Floor rule (applied to both timeframes):** a bar is excluded when its
`quote_volume` is below the trailing 5th percentile of quote volume over
the strictly prior W valid bars (same W as §2: 672 for 15m, 720 for 1h;
5th percentile by linear interpolation, numpy default). The floor window
uses all valid (`quote_volume > 0`) bars — a floored bar still counts in
later bars' volume windows. The first W bars have no trailing window, so
no floor is applied to them (they also carry NaN `imb_pctile`). The
percentile window (§2) uses **retained** bars only, so a floored bar does
not enter later bars' imbalance ranks either.

**How much the floor removes:** 15m: 4,604–5,095 bars per coin
(5.9–6.5% of raw — slightly above 5% because volume trends down in
stretches, putting more bars below their trailing p5). 1h: 1,119–1,545 per
coin (5.7–7.9%). The floor barely moves the `buy_share` distribution
(pooled 15m mean 0.4927 → 0.4926, std 0.1583 → 0.1564) — it removes noise
bars, not signal mass.

## 5. Verification performed

- `buy_share` in [0, 1] and `imbalance` in [−1, +1] in every output row;
  `imbalance == 2*buy_share − 1` and `buy_share == taker_buy_quote /
  quote_volume` to float precision (max error ~3e-16).
- `imb_pctile` in [0, 1] everywhere (an earlier build used
  (rank+0.5)/W, which could exceed 1.0 — caught in verification, fixed to
  the §2 formula, rebuilt). Exactly W NaN percentiles per coin (672 for
  15m, 720 for 1h). Timestamps strictly increasing, no duplicates, per coin.
- Brute-force re-computation of `imb_pctile` (independent numpy code) at
  random indices for BTC, POLYX, THETA, PEPE in both TFs: exact match.
- Independent re-implementation of the floor (pandas rolling quantile on
  the raw series) for POLYX and BTC in both TFs: kept-bar timestamp sets
  identical to the files (0 missing, 0 extra).
- Forward returns in §6 use consecutive **retained** rows: where a
  zero-volume or floored bar was removed, the "next bar" is the next
  retained bar (occasionally a 30-min step at 15m for POLYX). Workers 2–3
  should do the same if they compute forward returns from these files.

## 6. Base rates and diagnostics (retained bars; full per-coin table in `stats.json`)

Pooled `buy_share` (retained bars):

| | mean | std | p1 | p5 | p50 | p95 | p99 |
|---|---|---|---|---|---|---|---|
| 15m (n=1,764,404) | 0.4926 | 0.1564 | 0.097 | 0.233 | 0.493 | 0.751 | 0.887 |
| 1h (n=438,194) | 0.4919 | 0.0985 | 0.237 | 0.330 | 0.493 | 0.650 | 0.741 |

Base rates, pooled: 15m P(buy_share ≥ 0.6) = 0.229, P(buy_share ≤ 0.4) =
0.259, P(imb_pctile ≥ 0.90) = 0.102, P(imb_pctile ≥ 0.99) = 0.011.
1h: 0.118, 0.154, 0.099, 0.012. Per-coin `buy_share` means sit in
0.483–0.501 (15m) and 0.483–0.500 (1h); thin alts have much wider
`buy_share` (POLYX 15m std 0.240, p1 0.000, p99 1.000; THETA std 0.219;
QNT/IMX std ~0.20) vs majors (BTC 15m std 0.121, ETH 0.106).

Autocorrelation of imbalance, lag 1 (pooled): **15m +0.071, 1h +0.091**.
Per coin 15m: majors highest (ETH 0.231, SOL 0.226, BTC 0.187, BNB 0.161),
thin alts near zero (THETA 0.012, AR 0.026, FIL 0.044, OP 0.046, POLYX
0.048). 1h similar (ETH 0.233, SOL 0.202, BNB 0.200, BTC 0.186; AR −0.014,
THETA 0.009). Imbalance is weakly persistent, mostly in majors.

Correlation of imbalance with forward close-to-close return (pooled,
Pearson; r1 = next 1 bar, r4 = next 4 bars from the signal-bar close):

| | corr(imb, r1) | corr(imb, r4) | corr(\|imb\|, \|r1\|) |
|---|---|---|---|
| 15m pooled | −0.0075 | −0.0057 | −0.0763 |
| 1h pooled | −0.0061 | −0.0018 | −0.0689 |

Per coin, corr(imb, r1) at 15m ranges −0.0161 (BTC) to −0.0003 (BNB);
at 1h −0.0178 (AR) to +0.0025 (SAND). **No coin in either timeframe has a
positive corr(imb, r1) above +0.003.** The magnitude check is negative in
every coin at both timeframes (15m: −0.066 to −0.123; 1h: −0.057 to
−0.110): larger |imbalance| is associated with *smaller* next-bar |return|,
i.e. strong one-sided taker flow coincides with quieter, not more
explosive, next bars. Directionally the linear signal is ~zero and
slightly negative pooled — consistent with the program's prior finding
that 24h price direction is ~a coin flip from price-only data. These are
univariate linear diagnostics only; workers 2–3 test the actual rules
(thresholds, tails, conditioning), which is where any non-linear edge
would have to live.

## 7. Notes for workers 2–3

- Read with `pd.read_csv(path)`; `ts` parses as UTC. Filter
  `imb_pctile.notna()` before using the percentile signal (first W rows
  per coin are warm-up).
- Do not re-derive `buy_share`/`imbalance` from raw klines — the floor and
  the retained-row set are part of the dataset definition.
- No lookahead anywhere: `imb_pctile` and the floor both use strictly
  prior bars only. A signal computed at bar t uses only information
  available at bar t's close.
- The common analysis window where all 24 coins have retained bars is
  2024-09-01 → 2026-11-26 23:00 UTC (15m) / 21:00 UTC (1h). The Jul 2025 →
  Nov 2026 trading window used by earlier phases is fully covered.
