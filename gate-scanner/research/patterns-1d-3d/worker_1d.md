# Phase 9 extension — 1d timeframe worker

## Method

- `worker_1d.py` is a verbatim copy of `phase9/worker_12h.py` with ONLY three
  changes (verified by `diff`): bucket 12h → 24h, timeframe label `12h` → `1d`,
  output path `phase9/results_12h.json` → `patterns-1d-3d/results_1d.json`.
  **No pattern definition was changed.** All 60 definitions from
  `phase9/definitions.md` are implemented exactly as in the 12h worker,
  including Amendment v2 (`<=` engulfing legs) and the ADAPTED gap
  definitions. No threshold was adjusted for the longer timeframe; no
  pattern was dropped. (Several patterns simply never fire at 1d — see below.)
- Data: 1h klines already on disk, resampled 1h → 1d via
  `common.resample_ohlcv` (complete 24h buckets only, 00:00 UTC aligned).
  Window 2024-09-01 → 2026-11-25 (exclusive). No data downloaded.

## Bar counts and resample validation

- **815 daily bars per coin, all 24 coins** (19,560 total). First bar
  2024-09-01T00:00:00Z, last bar 2026-11-24T00:00:00Z for every coin.
  1h start remainder 0 ms, 0 leading 1h bars trimmed for every coin
  (19,560 1h bars in-window = 815 × 24 exactly).
- Spot checks (BTC, ETH, BNB × 2025-01-15, 2025-06-01, 2026-03-10 — 9 days):
  daily close == 23:00 1h close, daily open == 00:00 1h open,
  daily high == max of 24 1h highs, daily low == min of 24 1h lows,
  daily volume == sum of 24 1h volumes — **all 45 checks OK, exact equality**.
- Example: BTC 2025-01-15 daily close 100497.35 = 23:00 1h close;
  daily volume 30510 = sum of the 24 1h volumes.

## Open == prev-close check (anomaly — quantization, not gaps)

- Exact-equality `open[i] != close[i-1]` on daily bars: **359–563 per coin**
  (BTC 392, ETH 413, BNB 362; range across coins 359–563 of 814 bars) —
  NOT ~0 as expected. This is **not** a resample bug and not real gaps:
  the same check at the 1h level gives 9,199/19,559 mismatches for BTC
  (47%), and the 12h worker measured 705–1,147 mismatches per coin.
  The differences are one-tick quantization: median nonzero relative
  difference 1.2e-7 (BTC), 4.0e-6 (ETH), 1.5e-5 (BNB); max relative
  difference 2.6e-5 (BTC daily). Smallest price step in BTC closes is $0.01.
- Consequence: strict gap legs remain ~0 as definitions.md §2 predicts —
  measured `strict_gap_n` is 0 for A09, A10, A12, A19, A20, B09, B12, S06,
  S10, S11, S13, S17. The two nonzero values are one-tick artifacts, not
  gaps: B04 (Piercing Line, leg `O < C1`) = 56, A21 (Bullish Doji Star,
  leg `O < L1`) = 1. B17/A17 "strict" counts (167/254) are the i-1 DOJI
  counts, per definitions.md, not gap legs.

## Base rates

- Global (pooled, 24 coins): **P(up, 4 days) = 0.4543** (n_4bar 19,464),
  **P(up, 1 day) = 0.4780** (n_1bar 19,536). For BEAR/CONT-BEAR patterns
  the comparable base is P(down, 4d) = 0.5457.
- Per-coin: BTC up_4bar 0.5142 / up_1bar 0.5012; ETH 0.4908 / 0.5086;
  BNB 0.5154 / 0.5270 (n_4bar 811, n_1bar 814 each; 0 ties). Majors are
  above 50% while the pooled base is 45.4% — the smaller coins drag the
  pool down over this window.

## Results — global scope, 4-day primary outcome

32 of 60 patterns have n≥100 globally; 28 are below 100 (no rate claim).
Nine patterns never fire at 1d (n=0): B06 Three White Soldiers, B09
Bullish Abandoned Baby, B14 Rising Three Methods, B19 Three-Line Strike
(bullish), B21 Meeting Lines, S04 Bearish Three-Line Strike, S11 Bearish
Abandoned Baby, A06 Falling Three Methods, A11 Homing Pigeon, A15 Advance
Block — plus S03 Three Black Crows n=1, B15 n=2, B20 n=4, S16 n=6,
A13 n=12, A14 n=15, A05 n=20, A02 n=26, A04 n=30. (Multi-candle LONG-body
patterns are rare with only 815 bars/coin; this is a sample-size fact,
not a definition problem.)

### Top 5 by (positive rate − base rate), n≥100

| ID | Pattern | Class | n | pos_4bar | base | diff |
|---|---|---|---|---|---|---|
| B18 | Bullish Belt Hold | BULL | 115 | 0.6261 | 0.4543 | **+17.18pp** |
| S02 | Bearish Belt Hold | BEAR | 143 | 0.6434 | 0.5457 | **+9.76pp** |
| S13 | Bearish Kicker | BEAR | 131 | 0.6336 | 0.5457 | **+8.79pp** |
| A22 | Thrusting Pattern | CONT-BEAR | 540 | 0.6061 | 0.5457 | **+6.03pp** |
| S17 | Dark Cloud Cover | BEAR | 146 | 0.6027 | 0.5457 | **+5.70pp** |

### Bottom 5 by (positive rate − base rate), n≥100

| ID | Pattern | Class | n | pos_4bar | base | diff |
|---|---|---|---|---|---|---|
| B05 | Bullish Harami | BULL | 238 | 0.3814 | 0.4543 | −7.29pp |
| B17 | Bullish Separating Lines | CONT-BULL | 829 | 0.3969 | 0.4543 | −5.74pp |
| A20 | Falling Window | CONT-BEAR | 631 | 0.4904 | 0.5457 | −5.53pp |
| B02 | Hammer | BULL | 519 | 0.4040 | 0.4543 | −5.03pp |
| S07 | Evening Star | BEAR | 715 | 0.5028 | 0.5457 | −4.29pp |

### Patterns with (positive − base) ≥ 5pp AND n≥100 — split-sample (first 70% / last 30% by time)

| ID | Pattern | n | pos_4bar | diff | first70 | last30 | Reading |
|---|---|---|---|---|---|---|---|
| B18 | Bullish Belt Hold | 115 | 0.6261 | +17.18pp | 0.625 | 0.629 | Stable across halves |
| S02 | Bearish Belt Hold | 143 | 0.6434 | +9.76pp | 0.750 | 0.395 | **Reverses** in last 30% — not stable |
| S13 | Bearish Kicker | 131 | 0.6336 | +8.79pp | 0.681 | 0.525 | Decays, stays above base |
| A22 | Thrusting Pattern | 540 | 0.6061 | +6.03pp | 0.553 | 0.730 | Strengthens in last 30% |
| S17 | Dark Cloud Cover | 146 | 0.6027 | +5.70pp | 0.637 | 0.523 | Decays toward base |

Caveats: all five have small n (115–540 pooled over 24 coins ≈ 5–22 per
coin); per-coin BTC/ETH/BNB counts are 1–28 each, all below 100, so no
per-coin rate claim exists for any of them. B18's +17.18pp rests on 115
occurrences and its 1-bar rate is 0.5913 (base 0.4780). S02's split
reversal (75.0% → 39.5%) is the main instability flag.

### NEUT patterns (no "positive"; P(up)/P(down) vs base up_4bar 0.4543)

- A01 Doji: n=2128, P(up,4d)=0.4388, P(down,4d)=0.5612; 1-bar P(up)=0.4730.
- A03 Spinning Top: n=4758, P(up,4d)=0.4400, P(down,4d)=0.5600; 1-bar P(up)=0.4760.
  Both sit essentially at the (down-tilted) base rate — no directional signal.

## Files

- `results_1d.json` — full results (schema §5 of definitions.md, plus
  `resampled_from`, `note`, `alignment_notes`; per_coin cells for all 24
  coins, BTC/ETH/BNB included).
- `worker_1d.py` — the worker (copy of `phase9/worker_12h.py`, bucket/label/path only).
- `worker_1d.md` — this write-up.
