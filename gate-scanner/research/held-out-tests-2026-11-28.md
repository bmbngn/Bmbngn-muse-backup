# Held-out tests — the two open doors (2026-11-28)

Both doors from the final report were tested on data they never saw. The rules were frozen from the reports — nothing was re-derived or tuned. Data on disk ends 25 Nov 2026; today is 28 Nov 2026, so only ~2 days of forward data exist.

## Bottom line

- **Door 1 — Later-legs crash bounce: COLLAPSES.** On 25 fresh coins the frozen S1 rule makes +3.75% vs +36.56% in-sample, its defining later-vs-first gap shrinks from +9.2pp to +0.5pp of mean return (and reverses in the second half), and dropping the filter entirely does better (+7.87%). The forward test is inconclusive (0 signals in 2 days), but the fresh-coins test carries the verdict — and it fails.
- **Door 2 — ASTER 12h cell: ASTER-SPECIFIC.** The identical procedure finds nothing above 57.1% accuracy or 0.574 AUC on any split of any of 10 fresh coins, while ASTER clears 62–66% with +10.7–13.0pp excess on both splits. The forward test is inconclusive (0 forward trades in 2 days). ASTER is real and specific to ASTER — and it earns ~8 cents.

## Door 1a — Later-legs bounce on fresh coins: COLLAPSES

**Coins:** 25, next-ranked by FDV after the 16 already used in the 76-coin download (CoinGecko `coins/markets` `fdv_desc`, fetched 28 Nov 2026 ~04:16 UTC, re-sorted locally; Binance pair verified via `exchangeInfo`; full-history filter = Sep-2024 4h zip exists). Inside the top 60 by FDV there was exactly one fresh candidate (GRAM, rank 25) and it fails the history check (klines start Jul 2026), so reaching 25 coins with full history walks down to FDV rank 357. Full audit trail (all 84 candidates, dispositions, FDV values) in `held-out/door1a/selection.json`.

ZRO (82), RAY (106), NEXO (114), STX (125), APT (129), TIA (137), SEI (141), XTZ (180), LDO (188), JTO (189), RUNE (203), CFX (220), IOTA (231), JASMY (237), WIF (247), SUPER (271), CVX (278), DEXE (291), XEC (293), GLM (308), PROM (320), NMR (342), ZEN (343), IO (344), GALA (357). None are in the 100-coin universe or the 12 validation coins.

**Data:** 15m/1h/4h, Sep 2024–25 Nov 2026, Binance Vision — 3,825 jobs, 0 404s, 0 failed; exact expected counts (15m 78,336; 1h 19,584; 4h 4,896 each), zero gaps, zero duplicates — **2,570,400 bars**.

**Cell numbers (forward 4-bar return, net = gross − 0.15% fee).** Base rate over all 4h bars: P(up next 4) 47.34%, mean −0.02% (in-sample base 47.6%).

| Bucket | n | P(up) net | Mean net |
|---|---:|---:|---:|
| All ≥10% signals | 194 | 62.37% | +3.80% |
| First legs (0 priors) | 112 | 58.93% | +3.60% |
| **Later legs (≥1 prior)** | **82** | **67.07%** | **+4.07%** |
| 1–5 priors / 5+ priors | 81 / 1 | 67.90% / 0% | +4.26% / −11.84% |
| H1 later legs | 36 | 77.78% | +11.84% (first legs +5.82%) |
| H2 later legs | 46 | 58.70% | **−2.02%** (first legs +0.84%) |

In-sample comparison: all +4.96%, first legs −0.50% (n=266), 1–5 priors +8.68% (n=380), rank 5+ +9.93% (n=319). The mechanism replicated in H1 on fresh coins, then reversed in H2; the deep-leg bucket is absent (6+ priors: n=0; the single 5+ trade lost −11.84%).

**Trade test (frozen S1, $10, 1% sizing, hold 4 bars, 0.15% fees):**

| Run | Final | Return | Max DD | Trades | Win rate | Mean net/trade |
|---|---:|---:|---:|---:|---:|---:|
| Main, full window | **$10.3748** | **+3.75%** | −1.70% | 72 | 70.83% | +5.23% |
| Second half standalone | **$10.0241** | **+0.24%** | −1.70% | 40 | 65.00% | +0.63% |

194 signals seen, 112 first legs skipped, 10 skipped-holding; kill-switch never fired; peak concurrent 23 (in-sample 86); worst trade −65.35% of notional (DEXE, 21 Jul 2026). Controls: BTC buy-and-hold $10.5350 (+5.35%) full window — **the rule underperforms BTC**; EW25 $3.0153. Caveat: the H2 trade result (+0.24%) is flattered vs the H2 cell (−2.02%) by holding-skip subset selection; the cell is the cleaner read.

**Diagnostic (not the frozen rule):** variant (a), all signals with the filter off — $10.787 (+7.87%), 176 trades, H2 $10.0601 (+0.60%). The filter subtracts $0.41 on fresh coins; in-sample it added +$0.24. What carries the small profit is the unconditional bounce, not the later-legs selection — and even that is flat since Jul 2025.

**Rule fidelity:** engine is B1's `workerB1_s1.py` with only coin list, output dir, and EW-control size changed; no parameter was touched. No material ambiguity — prior window `[t−16h, t)` implemented exactly as B1's code; both A1 (0/1–4/5+) and B1 (0/1–5/6+) bucketings reported.

## Door 1b — Later-legs bounce, forward data: INCONCLUSIVE

**Data actually downloaded:** 26 + 27 Nov 2026 — all 100 coins × 15m/1h/4h = 600 files, 0 failures, verified. **28 Nov 2026 does not exist yet** — all 300 URLs return 404 on Binance Vision (expected ~1-day lag). Last data: 4h bars through 27 Nov 20:00 open (close 28 Nov 00:00 UTC).

**Result: 0 signals in 1,200 forward 4h bars. 0 trades. $10.00 → $10.00.** Quiet two days — worst single-bar 4h drop was RIF −9.69% (27 Nov 08:00), just under the frozen −10% threshold; only 10/1,200 bars fell ≥5%. Threshold not adjusted.

**Validation:** the original-window replication on extended data reproduces B1 **exactly to the cent ($13.6564, 371 trades, 286 wins, 664 signals, 266 first legs skipped)** — loader/engine verified, so the forward zero is real, not a code error.

**Verdict: INCONCLUSIVE (n=0).** S1 averages ~0.5 trades/day historically, so 0 in 2 days is expected. Needs weeks + a crash cluster. The fresh-coins test (Door 1a) carries the Door 1 verdict — and it fails.

## Door 2a — ASTER 12h cell, forward data: INCONCLUSIVE

**Result: 0 forward trades.** Live accuracy / excess / AUC: not computable (no rate reported — n=0, far below the n≥100 bar). Capital $10.0794 → $10.0794.

**Why (mechanical, not a model call):** the extended data lets one pre-forward trade complete that B3 had to skip — SHORT entered 24 Nov 12:00 close (p(up)=0.4749), exited 26 Nov 12:00 close, net +0.0715%, +$0.0001, prediction correct. That position was open at the 26 Nov 00:00 decision point, and every later forward bar lacks an i+4 exit bar yet. Full rerun is therefore 151 trades / $10.0795 vs B3's 150 / $10.0794 — a window-edge effect of +1 trade, +$0.0001, not a rule difference. The Nov model (fit 2 Nov, 756 rows) was never asked to predict forward.

**Verdict: INCONCLUSIVE (n=0).** S3 trades at most once per 2 days; a 2-day window can yield at most 1 trade. Needs weeks of data (~10+ entry opportunities) before the verdict can move. Follow-up: re-run once 28 Nov zips appear and more days accumulate.

## Door 2b — ASTER 12h cell, generalisation on fresh coins: ASTER-SPECIFIC

**Coins (seeded draw, seed 20261128):** STX, BEL, GALA, MBL, CTSI, ADX, SEI, BICO, STEEM, IO. Universe: all 531 Binance spot USDT pairs in TRADING status (live `data-api.binance.vision` exchangeInfo), minus the 100-coin universe, minus the 12 validation coins, minus top-60 FDV (live CoinGecko pull), minus stable/pegged/wrapped/leveraged/digit-prefixed → 398 eligible. Draw walked in shuffled order until 10 passed the full-history check (Sep-2024 monthly 1h zip exists); 14 early draws were newer listings and were skipped; reserves ILV/ACH/OSMO/ORDI/AEVO unused.

**Data:** 1h only, Binance Vision, Sep 2024–25 Nov 2026 — 510/510 files, 0 404s, 0 failures. Every coin exactly 19,584 1h bars, 0 in-coverage gaps; 1,632 12h bars resampled from 1h, 2024-09-01 → 2026-11-25.

**Procedure:** A2's `load_tf` / `resample` / `feats_w1` / `fit_lr` / `split_idx` / `metrics` imported verbatim (as B3 did); 12h next-4 per-coin LogReg, chronological 60/40 + 70/30 splits, gap 4. Replication control on ASTER in the same code path reproduces A2 almost exactly (split60 acc 66.25% vs 66.46%, AUC 0.674 vs 0.6703; split70 acc 62.55% vs 63.07%, AUC 0.641 vs 0.6361) — the code path is validated.

**Per-coin table (n_valid = 1,604 for all; test n = 642 / 482):**

| Coin | 60/40 acc / excess / AUC | 70/30 acc / excess / AUC | Survives? |
|---|---|---|---|
| STX | 52.18% / −3.58pp / 0.494 | 54.98% / +1.87pp / 0.516 | No |
| BEL | 49.38% / −4.52pp / 0.499 | 52.28% / −0.41pp / 0.521 | No |
| GALA | 49.69% / −12.77pp / 0.556 | 57.05% / −3.73pp / 0.541 | No |
| MBL | 50.00% / −6.07pp / 0.521 | 49.17% / −7.26pp / 0.497 | No |
| CTSI | 52.34% / −5.45pp / 0.545 | 57.05% / +0.62pp / 0.526 | No |
| ADX | 52.65% / −5.14pp / 0.574 | 51.24% / −4.15pp / 0.548 | No |
| SEI | 49.53% / −9.35pp / 0.478 | 53.32% / −3.11pp / 0.448 | No |
| BICO | 49.38% / −11.68pp / 0.506 | 52.28% / −6.02pp / 0.485 | No |
| STEEM | 54.67% / −3.27pp / 0.521 | 54.56% / −3.11pp / 0.518 | No |
| IO | 56.23% / +0.16pp / 0.497 | 55.39% / +0.62pp / 0.503 | No |
| ASTER (control) | 66.25% / +13.0pp / 0.674 | 62.55% / +10.7pp / 0.641 | Yes |

No fresh coin clears even one leg of the bar on both splits — best single-split accuracy anywhere is 57.05%, best AUC 0.574. Most coins lose to the always-majority baseline on both splits.

**Survivors vs chance:** 0 observed vs **< 0.015 expected** under a joint label-permutation null (2,000 replicates/coin, permuting the full label vector to preserve the overlap between the two test windows; 0/2000 replicates passed the full bar for every coin). 0 survivors is exactly what chance predicts; a single survivor would have been surprising.

**Verdict: the ASTER cell is ASTER-specific** — the identical procedure, validated by reproducing ASTER's own numbers, finds nothing above 57.1% accuracy or 0.574 AUC on any split of any of 10 fresh full-history coins, while ASTER clears 62–66% accuracy with +10.7–13.0pp excess and 0.64–0.67 AUC on both splits. The cell is not a shared 12h property of crypto prices.

**Caveats:** the full-history requirement biases the fresh universe toward older coins while ASTER listed Oct 2025, so a short-history effect can't be separated from a coin effect here; and 0/10 only bounds the prevalence of such cells at ≲30% — it rules out a *general* 12h phenomenon, not a rare one.

## What this means for the v11 bounce watch — FLAG

The v11 bounce watch (`bounce_watch.py`, Gate only, 100-coin ML universe, S1 later-legs rule, 1% sizing, hold 16h, first legs watch-only; 6 crons at 03:15/07:15/11:15/15:15/19:15/23:15 WIB, first run 15:15 WIB 28 Nov 2026) runs the **exact rule that just failed its held-out test**. The watch is paper/monitoring only, at 1% sizing, so the downside of letting it run is small — and its own live record is now the only evidence that could revive the rule. But it must not be presented or treated as an edge: on fresh coins the rule earns +3.75% over 27 months, underperforms buy-and-hold BTC, and its defining mechanism reverses in the second half. Whether to keep it as a monitor, pause it, or strip the rule is a decision for John — this test does not make it, it only supplies the evidence.

## One-line verdicts

- **Door 1 — Later-legs crash bounce: COLLAPSES.** Fresh coins: +3.75% vs +36.56% in-sample; the later-vs-first gap is +0.5pp (was +9.2pp) and reverses to −2.9pp in H2; filter-off does better (+7.87%). Forward: inconclusive (0 signals in 2 days).
- **Door 2 — ASTER 12h cell: ASTER-SPECIFIC.** 0/10 fresh coins survive (best 57.05% acc, 0.574 AUC); ASTER reproduces at 62–66% with +10.7–13.0pp excess. Forward: inconclusive (0 trades in 2 days). The cell is real, specific to ASTER, and worth ~8 cents.

## Files

- This report: `~/workspace/gate-scanner/research/held-out-tests-2026-11-28.md`
- Door 1a: `~/workspace/gate-scanner/research/held-out/door1a/` — `door1a.md`, `selection.json`, `door1a_test.json` (+ per-trade detail, daily equity curves), `door1a_test.py`, `door1a_diagnostic_variant_a.json`, `verify.json`, `download.py` / `download-log.json`
- Doors 1b + 2a: `~/workspace/gate-scanner/research/held-out/door1b-door2a/` — `door1b-door2a.md`, `download_forward.py` + `download-forward.json`, `door1b_s1_forward.py` / `.json`, `door2a_s3_forward.py` / `.json`
- Door 2b: `~/workspace/gate-scanner/research/held-out/door2b/` — `door2b.md`, `door2b_results.json`, `selection.json`, `test.py`, `verify-1h.json`
- New data: 25 fresh coins (Door 1a) + 10 fresh coins (Door 2b) in `~/workspace/gate-scanner/research/data/{coin}_klines{15,1h,4h}/` (or `{1h,12h}` for Door 2b); forward 26–27 Nov 2026 klines for the 100 coins alongside the existing per-coin dirs. 28 Nov zips do not exist yet (all 404 as of 28 Nov).
