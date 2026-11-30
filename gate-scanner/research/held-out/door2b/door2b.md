# Door 2b — ASTER 12h next-4 LogReg cell, generalisation on fresh coins

Date: 2026-11-28. Worker report. No rule re-derived, no tuning, no re-selection:
the cell under test is ASTER 12h next-4 per-coin LogReg, fixed, and the
procedure is A2's `run_tf_12h` LOGREG_PC verbatim (imported as a module, as B3 did).

## 1. Fresh coins (seeded random draw)

- **Seed:** 20261128 (`random.Random(20261128).shuffle()` over the eligible list
  in alphabetical order).
- **Universe:** all Binance spot USDT pairs in TRADING status, live
  2026-11-28 via `data-api.binance.vision/api/v3/exchangeInfo`
  (`api.binance.com` returns 451 from this VM) — **531 pairs**.
- **Exclusions:** 100-coin universe; A2's 12 validation coins; top-60 FDV coins
  (live CoinGecko `coins/markets`, sorted locally by FDV desc, 2026-11-28);
  stablecoins / pegged / wrapped tokens; digit-prefixed pairs; leveraged tokens.
  Eligible universe: **398 coins**.
- **Full-history filter:** Sep-2024 monthly 1h zip must exist on Binance Vision.
  Draw order was walked until 10 coins passed this check; 14 of the first 24
  draws failed it (newer listings: IBMB, COOKIE, TQQQB, STO, EWJB, NFLXB, WCT,
  MEGA, SKUUB, YB, CETUS, BARD, ME, TSMB) and were skipped, not substituted
  by hand.
- **Selected 10:** STX, BEL, GALA, MBL, CTSI, ADX, SEI, BICO, STEEM, IO.
  Reserves in draw order: ILV, ACH, OSMO, ORDI, AEVO (unused).
- Full selection record (universe, exclusions, draw order, history checks):
  `selection.json`.

## 2. Data

- Source: Binance Vision, monthly zips Sep 2024–Oct 2026 + daily zips 1–25 Nov 2026.
- Fetched: **1h only** (510/510 files, 0 404s, 0 failures) into
  `~/workspace/gate-scanner/research/data/{coin}_klines1h/`; 12h resampled from
  1h (same script as download-76 `dl1-resample-12h.py`, adapted coin list) into
  `{coin}_klines12h/`. No 15m/4h fetched — not needed for this cell.
- Verification (via A2's own loader): every coin **19,584 1h bars**
  (2024-09-01 00:00 → 2026-11-25 23:00 UTC), **0 in-coverage gaps**;
  **1,632 12h bars** (2024-09-01 00:00 → 2026-11-25 12:00), no partial first
  bucket. Full window, exactly as specified. Per-coin log: `verify-1h.json`,
  `resample-12h.json`, `download-log.json`.

## 3. Procedure (verbatim A2)

12h bars resampled from 1h (`a2.resample`); W1 features (`a2.feats_w1`);
label = sign of next-4-bar log return; valid rows = finite X and finite
fwd1/fwd4; chronological splits 60/40 and 70/30 with gap 4 bars
(`a2.split_idx`); `StandardScaler + LogReg(C=1.0)` (`a2.fit_lr`); predict
p > 0.5. Baselines: always-up / always-down, majority reported alongside.
n_valid = 1,604 for every fresh coin (1,632 bars − warmup/label rows).

**Bar to survive** (same as ASTER cleared): accuracy > 60% AND excess over
the majority baseline > 0.5pp AND AUC ≥ 0.60, on **both** splits.

**Replication control:** the same code path run on ASTER reproduces A2:
split60 acc 66.25% (A2: 66.46%), excess +13.0pp (A2: +12.73pp), AUC 0.674
(A2: 0.6703), n=323 (A2: 322); split70 acc 62.55% (A2: 63.07%), excess
+10.7pp (A2: +10.37pp), AUC 0.641 (A2: 0.6361), n=243 (A2: 241). The code
path is validated; the ±0.5pp / n±2 differences are the 1–2 extra valid rows
(807 vs ~805) from the data end date.

## 4. Per-coin results (12h next-4 LogReg)

| Coin | n_valid | Split 60/40 (n=642): acc / excess / AUC | Split 70/30 (n=482): acc / excess / AUC | Survives? |
|---|---|---|---|---|
| STX | 1604 | 52.18% / −3.58pp / 0.494 | 54.98% / +1.87pp / 0.516 | No |
| BEL | 1604 | 49.38% / −4.52pp / 0.499 | 52.28% / −0.41pp / 0.521 | No |
| GALA | 1604 | 49.69% / −12.77pp / 0.556 | 57.05% / −3.73pp / 0.541 | No |
| MBL | 1604 | 50.00% / −6.07pp / 0.521 | 49.17% / −7.26pp / 0.497 | No |
| CTSI | 1604 | 52.34% / −5.45pp / 0.545 | 57.05% / +0.62pp / 0.526 | No |
| ADX | 1604 | 52.65% / −5.14pp / 0.574 | 51.24% / −4.15pp / 0.548 | No |
| SEI | 1604 | 49.53% / −9.35pp / 0.478 | 53.32% / −3.11pp / 0.448 | No |
| BICO | 1604 | 49.38% / −11.68pp / 0.506 | 52.28% / −6.02pp / 0.485 | No |
| STEEM | 1604 | 54.67% / −3.27pp / 0.521 | 54.56% / −3.11pp / 0.518 | No |
| IO | 1604 | 56.23% / +0.16pp / 0.497 | 55.39% / +0.62pp / 0.503 | No |
| **ASTER (control, in-sample)** | 807 | 66.25% / +13.0pp / 0.674 | 62.55% / +10.7pp / 0.641 | **Yes** |

No fresh coin clears even one leg of the bar on both splits — in fact no
fresh coin clears **any** leg on **either** split except excess alone:
best single-split accuracy is 57.05% (GALA/CTSI 70/30), best AUC is 0.574
(ADX 60/40), and the only positive excesses are +1.87pp (STX 70/30),
+0.62pp (CTSI/IO 70/30) and +0.16pp (IO 60/40) — all with accuracy ≤57%
and AUC ≤0.53. Most coins lose to always predicting the majority class on
both splits (majority baselines 52.7–62.5%, i.e. these coins trend down over
the next 4 bars more often than up; P(up) 0.375–0.469).

## 5. Multiple-testing / chance expectation

Joint label-permutation null, 2,000 replicates per coin: permute the full
valid label vector once per replicate (fixed model scores), recompute both
splits' accuracy/excess/AUC, count replicates passing the full bar on both
splits. This preserves the overlap correlation between the two test windows
(70/30 test is a subset of the 60/40 test window).

- Per-coin P(pass both splits under chance): **0/2000 for all 10 coins**
  (below the 0.0005 resolution of the null).
- Expected survivors under pure chance across 10 coins: **< 0.015**
  (95% upper bound via rule of three: 3/2000 × 10).
- Observed survivors: **0**. Exactly what chance predicts. A single survivor
  would have been surprising under this null (expected ≈ 0.005) — none appeared.

## 6. Verdict: ASTER-specific

**The ASTER cell is ASTER-specific.** The identical procedure, validated by
reproducing ASTER's own numbers in the same code path, finds nothing above
57.1% accuracy or 0.574 AUC on any split of any of 10 fresh full-history
coins, while ASTER clears 62–66% accuracy with +10.7–13.0pp excess and
0.64–0.67 AUC on both splits — so the cell is not a shared 12h property of
crypto prices; it lives in ASTER (its coin, its short post-listing window,
or both), not in the 12h timeframe.

Caveats: (1) the full-history requirement biases the fresh universe toward
older, established coins, whereas ASTER listed Oct 2025 — a short-history
effect cannot be separated from a coin effect by this test alone; (2) 10
coins cannot rule out a *rare* effect — 0/10 only bounds the prevalence of
such cells at ≲30% (rule of three); what it rules out is a *general* 12h
phenomenon, which is the claim under test.

## Files

- `select.py`, `selection.json` — universe, seed, draw, exclusions, history checks
- `download.py`, `download-log.json` — 1h download (510/510)
- `resample12h.py`, `resample-12h.json` — 12h resample
- `verify-1h.json` — bar counts, coverage, gaps
- `test.py`, `door2b_results.json` — verbatim-A2 test + permutation null + ASTER control
