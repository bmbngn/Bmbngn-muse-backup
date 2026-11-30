# Phase 10 worker — Bearish Harami (S09) fresh-data validation

**One-line verdict: Bearish Harami collapses — the in-sample +6.4pp at 12h was
selection noise; on fresh coins the edge flattens to ~+1pp at every timeframe,
and the SHORT trade loses money net of fees at 15m/1h in BOTH datasets, flips
sign at 4h, and is positive-but-insignificant at 12h (t ≈ 1.3–1.4). Do not trade it.**

## 0. Method (fixed before running)

- **Pattern (definitions.md, exact):** S09 Bearish Harami, BEAR. `UP(i)`
  (`C[i-1] > C[i-6]`); `LONG(i-1)` bullish (`B[i-1] >= 2*median(B[i-21:i-1])`);
  `C[i]<O[i]`; `O[i]<C[i-1]`; `C[i]>O[i-1]`; `B(i)<B(i-1)`. No v2 amendment
  touches S09 (no engulfing/open-inside-body leg).
- **Outcome:** sign of `C[i+4]-C[i]`, positive = down, vs base `P(down)`;
  ties excluded from rate denominators. n>=100 to claim a rate.
  12h resampled from 1h (complete 12h buckets, 00:00/12:00 UTC), as in Phase 9.
- **Detector validation (reproduction on the original 24 coins):** 1h and 12h
  reproduce Phase 9 EXACTLY (per-coin n identical: 1h n=4,313 pos 0.5380;
  12h n=350 pos 0.5896). 15m differs only by the known window (Phase 9 used a
  Sep-16 start; this run uses Sep-1, +15 days, plus the Nov-26 day:
  n=17,669 vs 17,336, pos 0.5236 vs 0.5228). 4h is within 5 occurrences
  (978 vs 983, pos 0.5546 vs 0.5569; 7 coins off by ±1, a start-boundary
  effect). The detector is correct.

## 1a. Post-window data (original 24 coins, after 26 Nov 2026)

Only **one extra day exists**: Nov-26 daily zips are published; Nov-27 daily
zips 404 on data.binance.vision (the UTC day had not ended at download time,
28 Nov ~04:15 WIB = 27 Nov 21:15 UTC). Data ends 26 Nov 23:45 UTC (15m).

| tf | n | n_4bar | pos (P down) | comment |
|---|---|---:|---:|---|
| 15m | 30 | 30 | 0.448 | below base (~0.506) — wrong direction, n=30 |
| 1h | 10 | 8 | 0.625 | n=8 with outcome |
| 4h | 3 | 2 | 0.000 | n=2 with outcome |
| 12h | 0 | 0 | — | no occurrence in one day |

Every cell is far below n=100: **counts only, no rate claim is possible**.
The post-window test is weak by construction (one day) and says nothing on
its own — it neither confirms nor refutes anything. The fresh-coins test
below is the real validation.

## 1b. Fresh coins (the real test)

12 coins NOT in the 24, all with full Sep 2024–Nov 2026 Binance history
verified (first bar 2024-09-01, last 2026-11-26, **zero gaps** in any coin/tf;
15m 78,432 bars, 1h 19,608, 4h 4,902 per coin): DOGE, XRP, ADA, LTC, DOT,
NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR.

### Global pooled (fresh coins) vs in-sample (original 24)

| tf | fresh n | fresh pos | fresh base P(down) | fresh diff | in-sample diff | naive z |
|---|---:|---:|---:|---:|---:|---:|
| 15m | 8,469 | 0.519 | 0.506 | **+1.30pp** | +1.69pp | +2.40 |
| 1h | 1,922 | 0.518 | 0.510 | **+0.76pp** | +2.78pp | +0.67 |
| 4h | 459 | 0.529 | 0.519 | **+0.95pp** | +4.15pp | +0.41 |
| 12h | 158 | 0.541 | 0.533 | **+0.89pp** | +6.40pp | +0.22 |

What died: the in-sample gradient (+1.7 → +2.8 → +4.2 → +6.4pp, rising
with timeframe) is **gone**. On fresh coins the diff is flat at ~+1pp on all
four timeframes. The 12h +6.40pp — the cell that made Harami the "closest
survivor" — collapses to +0.89pp (n=157, z=+0.22). Only the 15m cell clears
even a naive z>2, and that z overstates significance: occurrences are NOT
independent (the pattern fires on many correlated coins at once and on
consecutive bars), so the effective sample is far below 8,469; and this is
the best of four timeframes for a pattern selected precisely because it
looked good in-sample. Split-sample on fresh coins is unstable where it
matters: 4h first-70% 55.8% / last-30% 46.0% (sign flip); 15m 50.9% / 54.0%
(edge concentrated in the last 30%).

### Per-coin (fresh, 15m, 4-bar)

| coin | n | pos | diff |
|---|---:|---:|---:|
| DOGE | 769 | 0.507 | +0.87pp |
| XRP | 767 | 0.516 | +1.28pp |
| ADA | 683 | 0.533 | +2.59pp |
| LTC | 807 | 0.526 | +2.91pp |
| DOT | 638 | 0.526 | +1.99pp |
| NEAR | 639 | 0.520 | +1.10pp |
| ATOM | 762 | 0.507 | +0.26pp |
| AVAX | 617 | 0.488 | −1.61pp |
| BCH | 657 | 0.554 | +4.79pp |
| ETC | 512 | 0.543 | +3.36pp |
| XLM | 616 | 0.515 | +0.25pp |
| HBAR | 1,002 | 0.503 | −0.76pp |

10 of 12 coins positive at 15m but small (+0.3 to +4.8pp); per-coin 4h/12h
diffs swing ±17pp (e.g. 4h AVAX −16.94pp, LTC +13.21pp; 12h BCH +27.94pp,
XLM −19.70pp) — small-n noise, not a signal any coin carries. Secondary
1-bar outcome: fresh diffs +0.42pp (15m), −0.50pp (1h), +1.09pp (4h),
+8.12pp (12h, n=158) — the 12h 1-bar blip does not persist to 4 bars
(+0.89pp), i.e. microstructure, not a signal, exactly as Phase 9 warned.

Reading: a ~+1pp directional tilt on fresh coins is consistent with either
a tiny real tilt or chance. Either way it is an order of magnitude too
small to trade (see §2).

## 2. Trade test — SHORT on Harami, net of 0.15% fees

**Rules fixed in writing before running** (also in `worker_harami.py`
docstring): enter SHORT at the close of the completion candle `i`
(entry = `C[i]`); SL = `max(H[i-1], H[i]) * 1.001` (pattern high + 0.1%
buffer); R = SL − entry; TP = entry − 1.5R; exit over bars `i+1..i+4` on
bar high/low (both hit in one bar → SL, conservative); no hit by close of
`i+4` → time-stop exit at `C[i+4]`; fee 0.15% round-trip charged as
net = gross − 0.0015 per trade; each occurrence = one independent trade.
No lookahead: entries/exits use only closes/highs/lows of bars after `i`.

### Original 24 coins (in-sample trade test)

| tf | trades | TP | SL | TIME | TP rate | mean net / trade | total net* | median net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15m | 17,669 | 3,959 | 7,171 | 6,539 | 22.4% | **−0.142%** | −25.09 | −0.254% |
| 1h | 4,311 | 1,124 | 1,827 | 1,360 | 26.1% | **−0.083%** | −3.59 | −0.366% |
| 4h | 977 | 276 | 412 | 289 | 28.2% | +0.053% (t=0.52) | +0.52 | −0.504% |
| 12h | 350 | 96 | 146 | 108 | 27.4% | +0.401% (t=1.31) | +1.40 | −0.951% |

### Fresh 12 coins

| tf | trades | TP | SL | TIME | TP rate | mean net / trade | total net* | median net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15m | 8,469 | 1,901 | 3,358 | 3,210 | 22.4% | **−0.145%** | −12.31 | −0.242% |
| 1h | 1,922 | 484 | 851 | 587 | 25.2% | **−0.182%** | −3.50 | −0.432% |
| 4h | 457 | 125 | 212 | 120 | 27.4% | −0.132% (t=−1.00) | −0.60 | −0.857% |
| 12h | 157 | 47 | 59 | 51 | 29.9% | +0.504% (t=1.41) | +0.79 | +0.320% |

\*Total net = sum of per-trade net returns (units of one fixed notional per
trade); not compounded. 95% CIs on the mean net: orig 12h [−0.20%, +1.00%],
fresh 12h [−0.20%, +1.21%], orig 4h [−0.15%, +0.25%], fresh 4h [−0.39%, +0.13%].

Why a ~52% direction call loses: the TP (1.5R) is hit only 22–30% of the
time while the SL (1R) is the modal exit (37–42%), and the time-stop exits
(29–37%) carry roughly the ~52% tilt — too small to pay for the
TP/SL asymmetry plus the 0.15% fee. Gross mean per trade is ≈ +0.005% at
15m (orig) and −0.032% (fresh 1h): the direction edge is real-but-tiny and
the trade structure eats it. The only positive cells, 12h in both datasets,
are individually insignificant (t≈1.3–1.4, CIs span zero), the in-sample
12h median trade is negative (−0.95% — the positive mean is a fat right
tail, max +21.9%), and the 4h cell flips sign between datasets. Two
t≈1.3 results do not make a finding.

**Answer to the task's question: no — a ~52% direction call does NOT
survive the 0.15% fee under this trade structure. It loses at 15m/1h in
both datasets and is indistinguishable from zero at 4h/12h.**

## 3. Conclusion

Bearish Harami does not survive fresh data as a tradable edge. The
in-sample pattern — positive at all four timeframes, rising to +6.4pp at
12h — was the winner's curse: the pattern was picked because it looked
good on that data. On 12 fresh coins the edge is a flat ~+1pp that no
per-coin cell carries reliably, and the trade test loses money net of fees
wherever n is large. The Phase 9 verdict stands, now with the follow-up
closed: **no candlestick pattern in the 60 survives fresh-data validation
as a trade**. No scanner change follows from this; no further Harami work
is warranted (a 1-bar 12h blip at +8.12pp on n=158 is not a follow-up —
it does not persist to 4 bars).

## Files

- This report: `phase10/worker-harami.md`
- Machine-readable results: `phase10/harami_results.json`
  (reproduction + post_window + fresh_coins 8-cell tables + trade summaries
  + significance block)
- Code: `phase10/worker_harami.py` (detection = definitions.md S09 exactly;
  trade rules in docstring)
- Downloads: `phase10/download_phase10.py`, `phase10/download_log.json`
  (985 downloaded, 0 failed; 108 404s = Nov-27 daily zips not yet published)
- Data: `research/data/{doge,xrp,ada,ltc,dot,near,atom,avax,bch,etc,xlm,hbar}_klines{15,1h,4h}`
  + Nov-26 daily zips added to the original 24 coins' folders
