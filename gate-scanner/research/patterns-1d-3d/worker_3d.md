# Phase 9 extension — 3-day timeframe worker

Worker: `worker_3d.py` (copy of `phase9/worker_12h.py` with ONLY the bucket
72h, the timeframe label `3d`, and the output paths changed, plus a
resample spot-check block). Results: `results_3d.json`.
No pattern definition was changed. No threshold was adjusted for the longer
timeframe. No pattern was dropped — 13 patterns simply have zero occurrences
at 3d (see below).

## Resampling and alignment

- 3d bar = 72 × 1h bars, epoch-aligned 72h buckets (`open time % 72h == 0`),
  opens at 00:00 UTC every 3rd day. Open = first 1h open, High = max 1h high,
  Low = min 1h low, Close = last 1h close, Volume = sum of 1h volumes.
  Only complete 72-bar buckets kept (`common.resample_ohlcv`).
- Window start 2024-09-01 00:00 UTC sits 48h into an epoch 72h bucket
  (`start % 72h = 172,800,000 ms`), so the first 24 × 1h bars (all of
  2024-09-01) are trimmed and the first 3d bar opens **2024-09-02 00:00 UTC**.
  The 24h tail (2026-11-24 → 2026-11-25) is an incomplete bucket and is
  dropped. Last 3d bar opens **2026-11-21 00:00 UTC** (closes 2026-11-24).
- **Bar counts: 271 per coin, all 24 coins, 6,504 bars total** — exactly as
  expected (815 days in window → 271 complete 72h buckets after the 24h
  head trim). First bar 2024-09-02, last bar 2026-11-21, identical for every
  coin. Full per-coin alignment notes are in `results_3d.json`
  (`alignment_notes`).

## Resample validation

- Spot-checks (buckets 0, 100, 270) for **every coin**: open == first 1h
  open, close == last 1h close, high == max 1h high, low == min 1h low,
  volume == sum of the 72 1h volumes — **all 72 checks pass, zero failures**
  (stored in `results_3d.json: resample_spot_checks`). E.g. BTC bucket 0
  opens 2024-09-02, bucket 100 opens 2025-06-29, bucket 270 opens
  2026-11-21, all exact.
- `open[i] != close[i-1]` check (exact float equality) on the 3d bars:
  **119–197 of 270 boundaries per coin (44–73%) — NOT ~0.**
  Before treating this as gaps: at the raw 1h level the same check fails on
  47% (BTC) to 69% (QNT) of bars, with median relative difference ~1e-7
  (BTC) — one-tick quantization noise — and **zero missing hours**
  (consecutive 1h timestamps always exactly 1h apart). The 12h worker shows
  the same rate (789/1,630 ≈ 48% for BTC). So the §2 expectation of "~0"
  exact-equality mismatches was already false at 12h; the economic point
  stands (no real gaps, no tradable gap), but the count itself is ~half, not
  ~0. Consequence: any strict `<`/`>` leg on open-vs-prior-close is a
  one-tick lottery at every timeframe — which is exactly why Amendment v2
  mandates `<=` on the engulfing legs. The measured `strict_gap_n` values
  below should be read in that light (e.g. B04's strict leg `O < C[i-1]`
  fires 16 times on pure tick noise).

## Base rates

- Global (pooled, 24 coins): **P(up) 4-bar = 43.45%** (n=6,408),
  **P(up) 1-bar = 46.39%** (n=6,480). The 12-day-ahead window is
  down-biased overall — the alt-heavy pool fell more often than it rose.
- Per-coin: BTC up_4bar **52.06%** / up_1bar 50.37% (n=267/270);
  ETH **48.69%** / 50.37%; BNB **54.68%** / 54.81%. The majors were
  up-biased while the pooled global rate is down-biased — the global base
  is dragged down by the alts. Any "bullish pattern wins" claim at 3d is
  therefore measured against a 43.5% bar globally but a ~52–55% bar on the
  majors; per-coin rates are not reported (see n≥100 rule) so this
  divergence cannot be resolved per coin at 3d.

## How many patterns reach n≥100

- **Global: 17 of 60.** The other 43 (including all 13 zero-occurrence
  patterns) make no rate claim.
- **Per-coin (BTC, ETH, BNB): 0 of 60 for every coin.** Max per-coin n is
  A03 Spinning Top: BTC 66, ETH 62, BNB 72. As the task predicted, per-coin
  cells at 3d can essentially never reach n=100 — **no per-coin rate claim
  is made anywhere in this write-up or in `results_3d.json`** (all per-coin
  `pos_*`/`up_*`/`down_*` are null for n<100; counts are reported honestly).
- Note: `results_3d.json` keeps per-coin cells for all 24 coins (inherited
  from the 12h worker, which the task told me to copy changing only bucket/
  label/paths) — the BTC/ETH/BNB cells the task asked for are in there, plus
  the other 21. All of them are n<100, so all rates are null.
- **Zero-occurrence patterns (n=0 globally, 13):** B06 Three White Soldiers,
  B09 Bullish Abandoned Baby, B14 Rising Three Methods, B16 Mat Hold,
  B19 Three-Line Strike (bullish), B21 Meeting Lines, S03 Three Black Crows,
  S04 Bearish Three-Line Strike, S11 Bearish Abandoned Baby, S16 Bearish
  Mat Hold, A06 Falling Three Methods, A11 Homing Pigeon, A15 Advance
  Block. These are overwhelmingly the 3–5-candle patterns requiring several
  LONG bodies in a row; with only 271 bars per coin they (nearly) never
  complete. Definitions applied as written — not dropped, just absent at
  this sample size. (B09/S11 also need a doji sandwiched between LONG
  bodies with tight range conditions.)

## Top 5 / bottom 5 (global, 4-bar primary, n≥100 only)

Positive = in the pattern's predicted direction; base = P(up) for
BULL/CONT-BULL (43.45%), P(down) = 56.55% for BEAR/CONT-BEAR.

Top 5 by (positive − base):

| ID | Pattern | Class | n | pos_4bar | base | diff |
|---|---|---|---|---|---|---|
| A22 | Thrusting Pattern | CONT-BEAR | 171 | 62.50% | 56.55% | **+5.95pp** |
| S05 | Hanging Man | BEAR | 102 | 61.76% | 56.55% | **+5.21pp** |
| S12 | Tweezer Top | BEAR | 218 | 61.75% | 56.55% | **+5.20pp** |
| S07 | Evening Star | BEAR | 215 | 61.68% | 56.55% | **+5.13pp** |
| B01 | Bullish Engulfing | BULL | 158 | 48.41% | 43.45% | +4.96pp |

Bottom 5:

| ID | Pattern | Class | n | pos_4bar | base | diff |
|---|---|---|---|---|---|---|
| A20 | Falling Window (PROXY) | CONT-BEAR | 196 | 37.02% | 56.55% | **−19.53pp** |
| B03 | Morning Star | BULL | 192 | 29.69% | 43.45% | **−13.76pp** |
| B02 | Hammer | BULL | 157 | 31.85% | 43.45% | **−11.60pp** |
| B07 | Inverted Hammer | BULL | 181 | 37.02% | 43.45% | −6.43pp |
| A17 | Bearish Separating Lines | CONT-BEAR | 404 | 54.40% | 56.55% | −2.15pp |

Full n≥100 ranking (15 non-NEUT patterns): A20 −19.53, B03 −13.76,
B02 −11.60, B07 −6.43, A17 −2.15, B13 −0.54, A19 +1.00, S08 +2.44,
S01 +2.77, B17 +3.49, B01 +4.96, S07 +5.13, S12 +5.20, S05 +5.21,
A22 +5.95 (all pp, 4-bar).

## Patterns ≥5pp with n≥100 (split-sample)

Four patterns clear +5pp — all bearish, all with n=102–218:

| ID | n | pos_4bar | split first-70% | split last-30% | Verdict |
|---|---|---|---|---|---|
| A22 Thrusting | 171 | 62.50% | 72.64% | **39.13%** | **Fails split — sign flip** |
| S05 Hanging Man | 102 | 61.76% | 63.38% | 58.06% | Holds direction, weakens; n=102 is the thinnest claim |
| S12 Tweezer Top | 218 | 61.75% | 72.37% | **36.92%** | **Fails split — sign flip** |
| S07 Evening Star | 215 | 61.68% | 64.43% | 55.38% | Holds direction, weakens |

So of the four ≥5pp patterns, **two (S12, A22) reverse completely in the
last 30% of the sample** and the other two decay toward the base. None of
the four is a stable edge. With 60 patterns tested, four +5pp excursions
on n≈100–200 are consistent with multiple-testing noise, and the split
results confirm instability rather than an edge.

The negative side is more striking and more stable-looking, but it is a
finding about *anti*-prediction, not a trade: A20 Falling Window
(−19.53pp, n=196) — the "continuation" proxy (close below prior low) is
followed by UP 63% of the time at 3d, i.e. it behaves as a reversal, not a
continuation. B03 Morning Star (−13.76pp, n=192) and B02 Hammer (−11.60pp,
n=157) — textbook bullish reversals are followed by DOWN ~68–70% of the
time over the next 12 days. No split-sample is computed for negative
excursions (the §1 trigger is one-sided, positive-only), so I do not claim
stability for these — but the counts (n≈160–200) are the largest
deviations in the whole 3d run and they all point the same way: at 3d,
buying the classic bullish reversal prints loses.

## NEUT patterns (no "positive"; P(up)/P(down) vs base 43.45%/56.55%)

- A01 Doji: n=739, P(up) 4-bar **41.92%**, P(down) 58.08%
  (1-bar: 41.76% / 58.24%) — essentially the base rate; a doji predicts
  nothing at 3d.
- A03 Spinning Top: n=1,581, P(up) 4-bar **42.47%**, P(down) 57.53%
  (1-bar: 42.32% / 57.68%) — also the base rate. The two NEUT patterns are
  the two most frequent patterns at 3d and both are pure noise.

## Gap patterns (adapted; strict_gap_n measured)

Strict-gap leg counts are 0 for A09, A10, A12, A19, A20, A21, B09, B12,
S06, S10, S11, S13, S17 — structural, as §2 predicts (no real gaps in a
24/7 market). Exceptions are measurement artefacts of the one-tick noise
above, not real gaps: B04 Piercing Line strict leg (`O < C[i-1]`) fires 16
times; B17/A17 strict versions (i−1 DOJI) count 68 / 101 — those are the
separating-lines strict definitions (i−1 DOJI), not gap legs. B09/S11
adapted n=0 (see zero-occurrence list).

## Bottom line

At 3d, with 271 bars per coin: 17/60 patterns reach n≥100 globally, 0/60
per coin. Four bearish patterns clear +5pp but two flip sign out-of-sample
and two decay; none survives as an edge. The largest deviations are
negative — classic bullish reversals (Morning Star, Hammer) and the Falling
Window continuation proxy are strongly *anti*-predictive over the next 12
days. The two NEUT patterns sit exactly on the base rate. Net: no pattern
at 3d earns a tradable claim; the 3d run's main contribution is the
negative result plus the anti-predictive reversal finding.
