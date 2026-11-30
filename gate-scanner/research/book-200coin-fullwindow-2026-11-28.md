# The 200 Full-Window Coins — Addendum to the 200-Coin, 1000-Day Book Report

**Date:** 2026-11-28 · **Window:** 2024-03-01 → 2026-11-27 (1,002 days) · **Universe:** 200 coins with FULL 1000-day coverage, Binance USDT spot
**Parent report:** `research/book-200coin-1000day-2026-11-28.md` (200 mixed-coverage coins, 21,548,690 bars, verdict null)
**Data:** `research/data/` (124 full-window coins from the old set) + `research/book-200coin-fullwindow/data/` (76 new full-window coins)
**Pattern results:** `research/book-200coin-fullwindow/patterns/results_{15m,1h,4h,12h,1d,3d}.json`
**ML results:** `research/book-200coin-fullwindow/ml/blank-slate-ml.json`, `informed-ml.json`
**Ranked table:** `research/book-200coin-fullwindow/ranked-patterns.json` (recomputed by the coordinator from the six results JSONs)
**Per-pattern a–i table:** `research/book-200coin-fullwindow/per-pattern-a-i.json` + `per-pattern-a-i.md`

## THE VERDICT, UP FRONT — READ THIS FIRST

**The null holds on full-window coins only. Nothing in the book report's ranking was an artefact of partial-history coins — and nothing new becomes tradable when the partial coins are removed.**

Three things changed, and all three cut against the book's top cells rather than for them:

- **The book's #1 pattern dies on split-sample.** C22 Downside Gap Three Methods at 12h still wins 69.32% pooled (n=457, +16.05pp) — but on full-window coins the edge is entirely a first-70% phenomenon: 77.29% → 50.74% in the last 30%, below base. In the book it held (73.17% → 62.86%). The pattern did not survive the coin swap; the timeframe did not save it.
- **The book's last open candidate is dead — it fails outright, no held-out test needed.** The 4h ≥15% later-legs crash bounce, the one follow-up the book left open (78.8% / +5.34%, n=193), reverses on full-window coins: verification later legs 46.8% / −3.09% (n=62) vs first legs 70.8% / +4.08% (n=267). The filter does not just fade — it points the wrong way. The ≥10% rule's kill is confirmed harder too: trade sim $24.65 discovery → $10.88 verification.
- **The anti-predictive pattern strengthens.** A20 Falling Window at 3d, the book's worst cell, goes from −17.58pp (n=1,564) to −18.21pp (n=2,097), with the 1d figure identical to 0.05pp. The textbook continuation claim is backwards at two timeframes, on two different coin sets.

What survives: 46 of 461 claimable pattern cells clear +5pp (book: 35 of 456), and 18 pass the naive Bonferroni bar *and* hold in the last 30% (book: 13). None is recommended as tradable, for the same three reasons as the book — the naive z-test assumes independent events when they cluster in time, not one has a per-coin rate (BTC/ETH/BNB n is under 100 almost everywhere), and most do not replicate across timeframes — plus one new reason: the top of the new ranking is dominated by 3d cells with n=115–588, the thinnest, most resampled timeframe in the test. The ML verdict is unchanged: pooled AUCs 0.50–0.56, the one real signal (15m mean reversion) loses net of fees at every 1-bar decile, net DSR 0.068/0.043 where 0.95+ would mean "probably real", and informed ML is 0/5 again.

**What this addendum is:** the same tests, on a cleaner universe — every coin present for the whole 1000 days, so no result can be blamed on coins that listed halfway through. **What it is not:** a rescue of the book's top cells. Full coverage made the picture sharper, not kinder.

---

## 0. What was done

### 0.1 The count — 124, exactly, so 76 new coins

John's order said "add 76 coins so it will make full 200 for 1000 days". The coordinator counted first, from the first 15m bar in `research/data/` for each of the authoritative 200 coins (first bar ≤ 2024-03-03, last bar ≥ 2026-11-27): **exactly 124 full / 76 partial, zero ambiguity** — and the selection worker recomputed it independently with the same result. The 76 partials are the coins that listed after Mar 2024 (HYPE Sep 2026, AERO Jul 2026, WLFI Sep 2025, ASTER Oct 2025, and 72 more). One edge case: WIF's first bar is 2024-03-05, two days late, so it counts as partial under the strict rule.

### 0.2 The 76 new coins — eligible pool 106, no padding needed

Selection (`research/book-200coin-fullwindow/selection/fullwindow-76.md` + `.json`): 531 live TRADING USDT pairs → 238 with first 1d bar 2024-03-03 + 1000 bars → 114 not in the 200 → **106 eligible** after excluding 8 stable/pegged/wrapped (EUR, FDUSD, PAXG, TUSD, USDC, USTC, WBETH, WBTC). No tokenised-stock or RWA-platform token survived to the pool. Selected by the same 6-category method, scaled 16/20/3/10/10/10+7: top FDV 16 (DEXE, NMR, EGLD, ARKM, QTUM, DYDX, GAS, FTT, CELO, TFUEL, ACH, ORDI, MINA, KSM, EDU, DGB), top gainers 20 (XNO, ADX, PHA, STEEM, QKC, PUNDIX, ONG, ARK, KNC, T, ONT, MTL, TRB, PEOPLE, ARPA, POWR, PORTO, MBL, LAZIO, ALPINE), most talked 3 (HIVE, LUNA, BAND — only 3 eligible coins scored at all in the snapshot tally; the 7 shortfall was filled from the seeded-random reserve, labelled as such), holders at window start 10, holders today 10 (Cat 4 and Cat 5 collapse into one ranking under the full-history gate — Cat 4 takes ranks 1–10, Cat 5 ranks 11–20; documented, not hidden), seeded random 10 + 7 reserve fill (DYM, ASTR, API3, MOVR, CELR, RAD, MANTA, GLMR, ACE, SC, then BEL, FLUX, IOTX, LSK, 1000SATS, CTSI, FLOW). Every pick verified TRADING in live exchangeInfo and HTTP-200 on its 2024-03-03 daily 15m Vision zip (76/76). Two honest flags: the top-gainer list is least-bad losers again (median pool return −94.3%, zero of 106 positive; best is NMR −78.7%), and FTT (FTX token) was kept under the stated exclusion rules — it is a plain crypto token, bankrupt exchange or not.

### 0.3 The dataset — 25,918,541 bars, all full-window

| Timeframe | Bars (200 coins) | Per coin |
|---|---:|---:|
| 15m | 19,238,354 | 96,192 (AXL 96,146) |
| 1h | 4,809,589 | 24,048 (AXL 24,037) |
| 4h | 1,202,398 | 6,012 (AXL 6,010) |
| 12h (resampled from 1h) | 400,800 | 2,004 |
| 1d (resampled from 1h) | 200,400 | 1,002 |
| 3d (resampled from 1h) | 67,000 | 335 |
| **Total (deduped)** | **25,918,541** | |

Source: Binance Vision public spot klines, monthly zips Mar 2024–Oct 2026 + daily zips 1–27 Nov 2026. New 76 downloaded fresh (9,849,068 bars, 38+38 shards, zero in-coverage gaps, zero failed downloads); old 124 read from `research/data/` (their Mar–Aug 2024 backfill from the book job). Window starts 2024-03-01 (monthly zips are whole-month), not 03-03 — the Mar-3 date was a 1000-bar API-limit artefact in the selection spot-check. Quirks: timestamps ms Sep–Dec 2024 then µs from Jan 2025 (normalised); dedupe on open_time (HOT/AVAX/TLM 4h duplicates, EDU 1h duplicate pair — raw 4h count is 1,202,401, deduped 1,202,398); AXL genuinely starts 2024-03-01 11:00/11:30 UTC, 46 bars short at 15m, still inside the ≤03-03 gate; 3d is 335 buckets, not 334 (two partial edge buckets, first 2024-02-29, last 2026-11-27). `research/rwa-data/` untouched throughout.

### 0.4 Test rules (unchanged from the book)

- **Patterns:** same 100, same frozen definitions (`phase9/definitions.md` + v2 patch + `definitions-40new.md`), same outcome (next 4 bars primary, next 1 bar secondary), same n≥100 rule for claims, same split-sample for ≥+5pp, pooled + per-coin (BTC/ETH/BNB).
- **ML harness:** chronological splits only, purged walk-forward, AUC bar 0.53, 0.15% round-trip fees, DSR, no lookahead. Blank-slate first (worker barred from prior reports), then informed.
- **Coordinator's recount:** the ranked list in §2 was recomputed by the coordinator from the six results JSONs with one consistent script (win% = positives ÷ non-tie trials, i.e. occurrences minus ties — the workers' convention), after catching a denominator error in the first pass that understated win% by up to 5pp. Every number in §2 was re-derived this way; see §6.

---

## 1. Machine learning on the 200 full-coverage coins — null, again

### 1.1 Blank-slate ML (price/volume only, 10 features)

Pooled test AUCs (split A train first 60% / test last 40%; split B train first 40% / test 40–70%). Same table shape as the book.

| TF | Target | LogReg A/B | LightGBM A/B | Best rule |
|---|---|---|---|---|
| 15m | next bar | 0.541 / 0.530 | **0.562 / 0.539** | REV1 0.540 / 0.533 |
| 15m | next 24h | 0.513 / 0.502 | 0.513 / 0.509 | RSI 0.528 / 0.506 |
| 1h | next bar | 0.536 / 0.526 | 0.539 / 0.527 | XGB 0.541 / — |
| 1h | next 24h | 0.520 / 0.504 | 0.523 / 0.511 | RSI 0.533 / 0.519 |
| 4h | next bar | 0.529 / 0.514 | 0.514 / 0.507 | RSI 0.528 / 0.519 |
| 4h | next 24h | 0.536 / 0.513 | 0.522 / 0.494 | RSI 0.536 / 0.530 |
| 12h | next bar | 0.523 / 0.520 | 0.517 / 0.515 | RSI 0.516 / 0.525 |
| 12h | next 24h | 0.533 / 0.503 | 0.523 / 0.501 | RSI 0.518 / 0.530 |
| 1d | next bar | 0.502 / 0.523 | 0.511 / 0.494 | REV1 0.524 / 0.497 |
| 3d | next bar | 0.538 / 0.489 | 0.519 / 0.494 | REV1 0.546 / 0.539 |

Only one cell clears 0.53 on both splits: **15m next-bar LightGBM, 0.562 / 0.539** (book: 0.554 / 0.538) — the same short-horizon mean reversion, slightly better measured with more bars per coin. The dumb REV1 rule alone scores 0.540/0.533. Momentum is anti-predictive everywhere (AUC 0.46–0.49). Hit rate never beats the majority class anywhere.

**That 15m cell is untradable, again.** At a 1-bar hold *every* confidence decile loses net — top decile: 70.2% hit, gross +0.067% per trade, **net −0.083% per trade** (book: 67.7%, −0.094%). At a 24h hold the top decile nets +0.162%, but those are overlapping holds at chance AUC. Net DSR at N=50 trials: **0.068 (LogReg) / 0.043 (LightGBM)** (book: 0.088/0.080); BTC-only net DSR ≈ 0.02 / 0.0001. Gross Sharpe looks good (1.94 annualised) — fees plus multiple-testing kill it, exactly as in the book.

**Tick grid:** the strict set is just **BTTC (183 distinct closes, 56.4% zero 15m returns) and NEXO (978, 14.4%)**. Excluding them barely moves anything (15m LGBM 0.562 → 0.557 on a clean refit); excluding the 80 broad-artefact coins drops it to 0.537. The effect is not a BTTC artefact, but it lives in stale coins — same conclusion as the book.

### 1.2 Informed ML — 0 of 5 hypotheses survived, again

| # | Hypothesis | Verdict |
|---|---|---|
| H1 | 15m mean reversion at longer holds rescues the signal | **FAILED.** AUC decays with hold (LGBM 0.562 → 0.546 → 0.515); every 1/4-bar variant nets −0.06 to −0.14%; H1 DSR N=50 is 0.097. |
| H2 | Later-legs crash bounce (≥10% 4h drops) | **FAILED — kill confirmed harder.** Trade sim at 1% sizing: **$24.65 discovery → $10.88 verification** (book: $18.91 → $10.90). The discovery 6+ bucket (98.5% up, n=407) is two crash days again: 179 events on 2025-02-03 + 173 on 2024-03-05 = 86% of the bucket; verification has 36 events at 50.0%. |
| H2b | The book's one candidate: 4h ≥15% later legs | **FAILED OUTRIGHT — no held-out test needed.** Discovery later legs 98.7% / +18.40% (n=152) → verification **46.8% / −3.09% (n=62)**, while first legs in verification are 70.8% / +4.08% (n=267). The filter reverses. The book's last open thread is closed. |
| H3 | The signal is a tick-grid artefact / lives in specific coins | **FAILED as an edge.** Strict clean refit 0.557, broad 0.537; per-coin, 23/27 keep AUC >0.53 but best hit−base is only +2.5pp (BTC/ETH/FTT); BTTC replicates at 0.795 and still never beats base. |
| H4 | The signal works in some regime | **FAILED.** Edge ~0.54–0.56 in *every* regime, no regime special, all 1/4-bar nets negative. |
| H5 | Adding the top pattern flags as ML features lifts any timeframe | **FAILED.** Pattern lift ≤ +0.008 AUC, net still −0.14%/trade. Patterns are REV1 repackaged. |

---

## 2. (a) The ranked list — 100 patterns by win percentage, full-window coins

461 of 600 pattern×timeframe cells have n≥100 and a direction to judge (book: 456). The table below lists the 46 cells that clear +5pp over base (book: 35). Full 461-cell ranking: `ranked-patterns.json`. Read it as in the book: "Win %" is the share of occurrences whose textbook direction came true over the next 4 bars (ties excluded); "Base" is how often that direction happens anyway; "Last 30%" is the win % in the most recent 30% of the sample. "Survives" means it passes the naive Bonferroni bar (p < 0.05/600) *and* stays above base in the last 30%.

| Rank | Pattern | TF | Win % | Base % | Edge (pp) | n | Last 30% | Survives? |
|---|---|---|---|---|---|---|---|---|
| 1 | C18 Bullish Belt Hold — Long | 3d | 61.74 | 40.57 | +21.16 | 115 | 77.14 | Yes |
| 2 | C22 Downside Gap Three Methods | 12h | 69.32 | 53.27 | +16.05 | 457 | 50.74 | No — split fails |
| 3 | A04 White Marubozu | 3d | 55.97 | 40.57 | +15.40 | 162 | 56.52 | Yes |
| 4 | C05 Three Stars in the South | 12h | 61.61 | 46.73 | +14.88 | 324 | 47.42 | Yes |
| 5 | S13 Bearish Kicker | 3d | 73.80 | 59.43 | +14.37 | 419 | 62.40 | Yes |
| 6 | B10 Three Inside Up | 3d | 54.85 | 40.57 | +14.28 | 208 | 41.94 | Yes |
| 7 | B12 Bullish Kicker | 3d | 54.27 | 40.57 | +13.69 | 331 | 52.58 | Yes |
| 8 | C39 Piercing Line — Deep | 3d | 53.44 | 40.57 | +12.86 | 588 | 47.09 | Yes |
| 9 | B20 Ladder Bottom | 4h | 60.34 | 48.02 | +12.32 | 241 | 43.66 | No — split fails |
| 10 | S02 Bearish Belt Hold | 3d | 70.75 | 59.43 | +11.33 | 362 | 60.19 | Yes |
| 11 | B04 Piercing Line | 3d | 51.66 | 40.57 | +11.09 | 981 | 40.42 | No — split fails (40.42 vs 40.57 base) |
| 12 | C40 Dark Cloud Cover — Deep | 3d | 70.50 | 59.43 | +11.07 | 201 | 43.33 | No — split fails |
| 13 | S17 Bearish Engulfing | 3d | 70.03 | 59.43 | +10.60 | 340 | 45.54 | No — split fails |
| 14 | S04 Bearish Three-Line Strike | 15m | 60.93 | 50.74 | +10.19 | 234 | 59.38 | No — fails Bonferroni |
| 15 | C26 Bearish Side-by-Side White Lines | 15m | 60.65 | 50.74 | +9.91 | 158 | 62.50 | No — fails Bonferroni |
| 16 | C37 Bullish Engulfing — Long | 3d | 50.48 | 40.57 | +9.91 | 1,567 | 55.27 | Yes |
| 17 | C13 Dumpling Top | 12h | 62.88 | 53.27 | +9.61 | 134 | 57.50 | No — fails Bonferroni |
| 18 | S02 Bearish Belt Hold | 12h | 62.82 | 53.27 | +9.55 | 3,074 | 57.92 | Yes |
| 19 | B21 Bullish Doji Star | 1h | 57.98 | 48.95 | +9.03 | 144 | 56.25 | No — fails Bonferroni |
| 20 | A14 Tower Top | 12h | 61.82 | 53.27 | +8.55 | 333 | 61.62 | No — fails Bonferroni |
| 21 | A10 Downside Tasuki Gap | 1d | 63.71 | 55.73 | +7.97 | 1,506 | 71.94 | Yes |
| 22 | C17 Opening White Marubozu | 1d | 51.56 | 44.27 | +7.30 | 516 | 43.79 | No — split fails |
| 23 | A22 Thrusting Pattern | 3d | 66.71 | 59.43 | +7.28 | 1,777 | 66.54 | Yes |
| 24 | C05 Three Stars in the South | 1d | 51.54 | 44.27 | +7.27 | 131 | 51.28 | No — fails Bonferroni |
| 25 | C34 Black Hammer | 12h | 53.59 | 46.73 | +6.85 | 6,117 | 51.46 | Yes |
| 26 | C20 Closing Black Marubozu | 12h | 60.08 | 53.27 | +6.82 | 720 | 52.31 | No — fails Bonferroni |
| 27 | B18 Bullish Belt Hold | 1d | 50.97 | 44.27 | +6.70 | 1,301 | 53.89 | Yes |
| 28 | B08 Dragonfly Doji | 12h | 53.40 | 46.73 | +6.67 | 1,163 | 51.34 | Yes |
| 29 | C25 Bullish Side-by-Side White Lines | 3d | 47.25 | 40.57 | +6.67 | 218 | 67.69 | No — fails Bonferroni |
| 30 | C03 Ladder Top | 4h | 58.51 | 51.98 | +6.53 | 327 | 59.79 | No — fails Bonferroni |
| 31 | A13 Tower Bottom | 4h | 54.39 | 48.02 | +6.37 | 988 | 40.89 | No — split fails |
| 32 | S02 Bearish Belt Hold | 1d | 62.05 | 55.73 | +6.32 | 1,479 | 49.32 | No — split fails |
| 33 | B20 Ladder Bottom | 12h | 52.94 | 46.73 | +6.21 | 102 | 64.52 | No — fails Bonferroni |
| 34 | C28 Bullish Harami Cross | 1h | 57.25 | 51.05 | +6.20 | 166 | 51.22 | No — fails Bonferroni |
| 35 | C08 Three White Soldiers — Strict | 3d | 65.57 | 59.43 | +6.14 | 778 | 61.67 | No — fails Bonferroni |
| 36 | C06 Three Stars in the North | 12h | 59.27 | 53.27 | +6.01 | 249 | 55.41 | No — fails Bonferroni |
| 37 | C05 Three Stars in the South | 4h | 53.90 | 48.02 | +5.88 | 881 | 50.00 | No — fails Bonferroni |
| 38 | A05 Black Marubozu | 12h | 58.94 | 53.27 | +5.67 | 1,187 | 48.08 | No — split fails |
| 39 | C04 Advance Block — Strict | 3d | 46.20 | 40.57 | +5.62 | 177 | 29.41 | No — split fails |
| 40 | A02 Gravestone Doji | 12h | 58.85 | 53.27 | +5.58 | 1,231 | 62.05 | No — fails Bonferroni |
| 41 | C17 Opening White Marubozu | 3d | 46.15 | 40.57 | +5.58 | 132 | 35.90 | No — split fails |
| 42 | C22 Downside Gap Three Methods | 4h | 57.46 | 51.98 | +5.48 | 958 | 57.60 | No — fails Bonferroni |
| 43 | A04 White Marubozu | 1d | 49.55 | 44.27 | +5.28 | 458 | 48.00 | No — fails Bonferroni |
| 44 | S08 Shooting Star | 12h | 58.43 | 53.27 | +5.16 | 10,506 | 60.91 | Yes |
| 45 | S12 Tweezer Top | 1d | 60.87 | 55.73 | +5.14 | 8,425 | 60.27 | Yes |
| 46 | C05 Three Stars in the South | 15m | 54.31 | 49.26 | +5.05 | 5,820 | 52.85 | Yes |

**18 cells survive every cut we applied** (naive Bonferroni + last-30% above base): C18 3d, A04 3d, C05 12h, S13 3d, B10 3d, B12 3d, C39 3d, S02 3d, C37 3d, S02 12h, A10 1d, A22 3d, C34 12h, B18 1d, B08 12h, S08 12h, S12 1d, C05 15m. **None is recommended as tradable** — same three disqualifiers as the book, and the new top of the list adds a fourth: 11 of the 18 survivors are 3d cells, and 3d is the thinnest timeframe (335 bars per coin, resampled from 1h, smallest n). The largest-n survivor is S08 12h (n=10,506, +5.16pp) and the second-largest is S12 1d (n=8,425, +5.14pp) — the best-supported cells are the weakest edges, which is what noise looks like.

**The bottom of the ranking:** A20 Falling Window at 3d wins only 41.21% against a 59.43% base (−18.21pp, n=2,097) and at 1d −7.66pp (n=6,723); C02 Breakaway (bearish) at 12h −15.23pp (n=164); C01 Breakaway (bullish) at 12h −15.15pp (n=152); B10 Three Inside Up at 1d −12.82pp (n=553) — the same pattern that is +14.28pp at 3d. A pattern that flips sign between 1d and 3d is not a signal at either timeframe.

**NEUT patterns:** doji/spinning-top/high-wave sit at base everywhere (≤0.35pp at 15m/1h, ≤3.1pp at 1d/3d where n is smaller). A draw predicts nothing — the most honest patterns in the test, and the least useful.

---

## 3. Direct comparison vs the book report (mixed-coverage 200)

| | Book (mixed 200) | Full-window 200 | Change |
|---|---|---|---|
| Bars | 21,548,690 | 25,918,541 | +4.37M, all full-window |
| Claimable cells (n≥100) | 456 | 461 | +5 |
| Cells ≥ +5pp | 35 | 46 | +11 |
| Survive Bonferroni + split | 13 | 18 | +5 |
| Top cell | C22 12h +16.56pp (n=355) | C18 3d +21.16pp (n=115) | New #1, thin n |
| Worst cell | A20 3d −17.58pp (n=1,564) | A20 3d −18.21pp (n=2,097) | Strengthens |
| ML pooled AUC | 0.51–0.54 | 0.50–0.56 | Same null |
| 15m LGBM AUC | 0.554 / 0.538 | 0.562 / 0.539 | Slightly better, still untradable |
| Net DSR @50 | 0.088 / 0.080 | 0.068 / 0.043 | Worse |
| Informed hypotheses | 0/5 survived | 0/5 survived | Same |
| Crash bounce sim | $18.91 → $10.90 | $24.65 → $10.88 | Kill harder |
| ≥15% candidate | 78.8% / +5.34% (n=193), open | 46.8% / −3.09% (n=62), **closed** | Reverses |

**Of the book's 35 ≥+5pp cells, 32 still clear +5pp pooled on full-window coins; 3 die:** A21 Rising Window 3d (+6.83 → +0.41, n=379), C19 Opening Black Marubozu 12h (+5.96 → +4.57, n=1,257), A14 Tower Top 1d (+5.58 → +1.87, n=184). (A09 Bullish Abandoned Baby 3d, displayed as +5.00pp in the book but 4.997pp unrounded, so not one of the book's 35, also falls to +2.23pp, n=560.) **14 new clearers appear:** C18 3d (+21.16pp, n=115 — the new #1, split-stable at 77.14% but the thinnest top cell in either report), B21 1h (+9.03pp, n=144), C28 1h (+6.20pp, n=166), A05 12h, A02 12h, B20 12h, S12 1d, C08 3d, C04 3d, C17 3d, A22 3d, C05 1d, C05 4h, S02 1d. The new clearers are concentrated where n is smallest — 3d and 1h — which is where chance clearers live.

**The C22 story, in full:** book 70.09% (n=355, base 53.53%, split 73.17% → 62.86%) → full-window 69.32% (n=457, base 53.27%, split 77.29% → 50.74%). The pooled number barely moved; the split-sample verdict flipped completely. A pattern whose edge lives entirely in the first 70% of a 1000-day window, on a different set of coins, is not an edge — it is a period effect. C22 at 4h holds flat (57.46%, split 57.40% → 57.60%), which is the only cross-timeframe support it has left, at +5.48pp.

**The A20 story, in full:** book 3d −17.58pp (n=1,564, 41.25% vs 58.83%) → full-window −18.21pp (n=2,097, 41.21% vs 59.43%); 1d −7.67pp → −7.66pp, identical to 0.05pp. The anti-predictive result is the most stable number in either report. It is a finding about the textbook, not a trade: nobody should short the Falling Window on this either, for the same multiple-testing reasons — but the textbook claim is dead twice over.

---

## 4. The per-pattern a–i table — does n change the result, and does high FDV (BTC) change it?

John's two questions behind this table, answered on the 200 full-coverage coins. Full table: `per-pattern-a-i.md` (100 patterns × 9 columns); machine-readable: `per-pattern-a-i.json`. Columns: (a) global intraday-pooled (15m+1h+4h+12h), (b) global 15m, (c) BTC 15m, (d) global 1h, (e) BTC 1h, (f) global 4h, (g) BTC 4h, (h) global 12h, (i) BTC 12h. Every cell shows win% + base% + n + Wilson 95% CI. **Every cell is shown, even n<100** — the CI is the honesty mechanism now, not suppression. The ranked list in §2 still claims only n≥100 cells; the table below shows everything, because the window spans a full market cycle (see the season paragraph).

**Column (a) caveat, mandatory:** pooling across timeframes double-counts the same market events at different resolutions — one 12h pattern contains forty-eight 15m bars — so (a) is a summary, not independent evidence, and its n overstates independent tests. A pattern can top column (a) on the back of one timeframe's noise.

**Top 20 by column (a) win% (n≥100 in column (a) only):** C26 60.74% (n=166, CI 53.1–67.9%), C32 58.92% (n=194), S04 58.36% (n=288), A15 57.60% (n=131, CI 48.8–65.9% — the interval covers base), then the large-n cells: A16 54.68% (n=47,731, CI 54.2–55.1%), C06 54.55%, C05 54.17% (n=9,587). The top of the pooled ranking is small-n cells; the large-n cells sit at +3–5pp. That ordering is itself the finding: the bigger the n, the smaller the edge.

**Does n change the result?** Yes, in the direction noise predicts. Small-n cells per column (of 100 patterns): (a) 2, (b) 3, (c) 31, (d) 11, (e) 40, (f) 16, (g) 74, (h) 19, (i) 91. The BTC columns are mostly small-n — 91 of 100 patterns have fewer than 100 BTC occurrences at 12h — and their Wilson intervals are correspondingly wide (a 62% win on n=41 carries a 47–75% interval). Where n is large, win% regresses toward base: the best-measured BTC cell in the table, S12 15m (n=5,248), sits within 2.2pp of global. Nothing in the table survives the n test — the strong numbers live where n is small, and the large-n numbers are weak.

**Does high FDV (BTC) change the result?** No systematic effect. **185 of 400 BTC-vs-global pairs disagree** (opposite sign of diff, or a gap ≥5pp) — but 138 of those have BTC n<100, i.e. noise. Of the 47 with BTC n≥100, only 10 have a gap ≥5pp. Largest: C33 White Hammer 4h (global +2.46pp vs BTC −6.32pp, gap −8.78pp, BTC n=113), C29 High-Wave 12h (NEUT, gap −8.32pp, n=291), A01 Doji 12h (NEUT, gap −7.97pp, n=227), S14 1h (gap +7.83pp, n=102). Every one of the 10 fits inside a ±~9pp Wilson interval at its BTC n (102–291), and 2 of the 10 are NEUT patterns that predict no direction anyway. Where BTC is well-measured, the gaps vanish. High FDV does not change the result; small n does.

**The window as one BTC season.** John's reasoning for showing small-n cells: 1000 days is roughly the average length of a BTC season — the distance from one ATH to the ATL of the following season — so even a small-n cell is drawn from a full market cycle, bull and bear, not a single regime. The BTC daily data on disk (1,002 bars, resampled from 1h) supports the shape of that claim, with two qualifications. The window opens at $62,388 (1 Mar 2024 close) and closes at $59,923 (27 Nov 2026) — nearly flat over 1000 days, which is itself the point: the window contains a full round trip. Inside it: the Mar 2024 top, $73,072 close (13 Mar); a −26% drawdown to a $53,963 close (6 Sep 2024; intraday low $49,000 on 5 Aug); the Jan 2025 top, $106,144 close (21 Jan); a −28% drawdown to $76,322 (8 Apr 2025); the cycle high, $124,659 close / $126,200 intraday (6 Oct 2025); then a −53% drawdown to $58,625 (30 Jun 2026), the window's deepest fall. Qualification 1: the window contains *two* ATH regimes (Mar 2024 and Oct 2025), not one clean season. Qualification 2: the following season's ATL is not a confirmed bottom inside the window — the $58,625 low (30 Jun 2026) is the lowest close so far, but the window ends five months later with BTC still near $60,000, so whether that low holds is unknowable from this data. The small-n cells are therefore worth showing, as John says — but their Wilson intervals, not their point estimates, are the numbers to trust.

**No new charts.** The book report's §3 and §5 charts stand as the illustrations — the new information in this addendum is in the numbers (split-sample reversals, the candidate's reversal, the a–i table), and no new chart would add to it. The two cells that most deserve a picture, C22 12h and A20 3d, are already pictured in the book report; their full-window numbers are in §2–§3 above.

---

## 5. (e) Caveats and important things people should know

- **Full coverage did not rescue anything.** The book's null was tested on a mixed universe (124 full + 76 partial coins). The suspicion was that partial-history coins — mostly 2025–2026 listings, mostly in a bear window — dragged the results down. They did not: on 200 full-window coins the ML verdict is identical, the pattern verdict is identical in shape (46 vs 35 clearers is what a larger n and more 3d cells produce, not a discovery), and the two headline cells moved in opposite directions for the wrong reasons (C22's split died, A20's anti-prediction strengthened).
- **Multiple testing is still the whole game.** 100 patterns × 6 timeframes = 600 cells. At a 5% false-positive rate you would expect ~30 cells to clear a loose bar by chance; we found 46 clearing +5pp. The naive z-scores assume independent events. They are not: hundreds of coins fire the same pattern on the same day (the crash-bounce autopsy found 352 of 407 discovery 6+ events on two dates). The true false-positive count is higher than the naive math says — and the 18 "survivors" are the naive screen's output, not 18 discoveries.
- **The top of the new ranking is the thinnest timeframe.** 11 of the 18 survivors are 3d cells. A 3d bar is 72 hours of hourly data re-bucketed; there are only 335 of them per coin in 1000 days, and the biggest 3d edges sit on n=115–588. The combination "biggest edge + smallest n" is exactly what small-sample noise looks like. The new #1, C18 3d at +21.16pp, has n=115 — one bad month of data moves it by 10pp.
- **Base rates differ by coin and by window — and this window was brutal.** The median coin in the eligible pool lost 94.3% over the 1000 days (new-76 selection); the book's median was −86.0%. That is why P(up) over 4 bars falls from 49.26% at 15m to 40.57% at 3d, and why bearish patterns look better than they are: their base rate is the *down* rate, inflated by a bear window. BTC's own 1d up-rate is 50.0% while the pooled rate is 44.27% — the same pattern on BTC and on the pool is judged against different bases.
- **Fees kill small edges — measured again, not asserted.** The best ML signal (15m mean reversion, 70.2% top-decile hit rate) loses 0.083% per trade after 0.15% round-trip fees. Pattern win rates have no fee inside them at all. A pattern that wins 55% of the time with an average win smaller than its average loss, traded with fees, loses money.
- **Per-coin n is still too small to say anything about a coin.** Not one top-46 cell has a per-coin n≥100 for BTC, ETH, or BNB at the timeframes where it clears — the a–i table shows why: 91/100 patterns have BTC n<100 at 12h. Every pooled result is diffuse across 200 coins. You cannot take a pooled 63% and apply it to the one coin you hold.
- **A pattern's win % is not a trading system.** No stop-loss, no position size, no slippage, no fee, no holding-period rule beyond "4 bars later" is inside any number in this report. The book's Example 3 (a "win" of +2.25% that passed through −15.95% in the first bar) applies unchanged.
- **The ≥15% crash-bounce pocket is closed, not open.** It was the book's one candidate. On full-window coins it reverses (46.8% vs 70.8% for first legs). There is no remaining open thread from the book report: the later-legs rule is killed at ≥10% and at ≥15%, on two different coin sets. The bounce watch's live record is the only ongoing evidence that could revive anything it tracks, and this addendum gives it no support.
- **What would change our minds:** a pattern that clears +5pp with n≥100, holds in the last 30%, replicates on at least two timeframes *and* on at least one single coin with n≥100, and survives a forward (not split-sample) test on data after 27 Nov 2026. Nothing in this report meets that bar. C18 3d is the closest thing to a new lead — and it fails the cross-timeframe test (no other timeframe clears for C18) and the per-coin test.

---

## 6. Reconciliation — worker disagreements and how they were resolved

All eight workers finished (selection, download A/B, patterns P1/P2/P3, ML, a–i aggregation). Every headline number in this report was re-derived by the coordinator from the JSONs on disk; the checks below are the discrepancies found and resolved.

1. **Coordinator's own denominator error (caught before writing).** The first reconciliation pass computed win% as positives ÷ raw n, understating win% by up to 5pp (S04 15m 55.98% instead of 60.93%). The workers' convention — and the book's — is positives ÷ non-tie trials (occurrences minus ties). Fixed, re-run, and the corrected numbers match all three pattern workers' reports exactly (S04 60.93%, C22 12h 69.32%, A20 3d 41.21%).
2. **Schema differences across pattern workers.** P1 leaves `pos_4bar` null when n<100 and `diff_4bar_pp` null throughout; P2 uses `positives_4bar`; P3 uses `pos_count_4bar`/`neg_count_4bar` and stores `diff_4bar_pp`. The coordinator's script handles all three and recomputes diff from rates; the aggregator recomputed 1,200 cells from raw counts with 0 mismatches >0.01pp. The `ranked-patterns.json` in this directory is the coordinator's recomputation, not any single worker's file.
3. **Shard slice.** Both download workers were told different shard boundaries in their briefs (A: "DEXE through ALPINE", B: "HIVE through FLOW"); the file wins — A is entries 0–37 (DEXE..LUNA), B is 38–75 (BAND..FLOW). A+B cover all 76 with no gap and no overlap, verified by the coordinator from both summaries.
4. **3d is 335 bars, not 334.** Both download workers and the pattern workers agree: epoch-aligned 3d buckets give two partial edge buckets (first 2024-02-29, last 2026-11-27) plus 333 full buckets. The brief's 334 assumed 1002/3 with no edge buckets. Verified identical in the old `research/data/` (BTC 3d = 335).
5. **First bar 2024-03-01, not 03-03.** The selection's `first_bar_date` 2024-03-03 was a 1000-bar API-limit artefact; monthly zips are whole-month, so the first bar is 2024-03-01 00:00 UTC for every coin (AXL excepted, 11:00/11:30). Window is 1,002 days, as in the book.
6. **C33+C34 = B02 subset claim fails again.** P2 verified by recount that the shortfall is exactly the zero-body (C==O) candle count (113 at 12h) — the definition's exact-partition premise overlooks flat candles, not a code error. Same failure as the book run.
7. **ML worker's first two informed runs died silently** from memory pressure on the ~6 GB cell (H5/H3 refits). Fixed by freeing arrays and checkpointing; the final run reproduced the earlier runs' numbers exactly, seed 42. Method and hypotheses unchanged.
8. **One correction in the ML JSON, same as the book's worker:** the `above_bar.expected_gt_0.53_under_null_approx` field was nulled (n×0.5 wrongly assumes P(AUC>0.53|null)=0.5).

## Appendix — file index

| File | Contents |
|---|---|
| `research/book-200coin-fullwindow-2026-11-28.md` | This report |
| `research/book-200coin-fullwindow/ranked-patterns.json` | Full 461-cell ranking (coordinator recomputation), with split-sample |
| `research/book-200coin-fullwindow/reconcile_ranked.py` | The coordinator's ranking script |
| `research/book-200coin-fullwindow/per-pattern-a-i.json` + `.md` | 100×9 per-pattern table (win% + base% + n + Wilson 95% CI), BTC read-out, BTC-season paragraph |
| `research/book-200coin-fullwindow/per-pattern-a-i-work/` | Aggregation scripts + `btc_season_stats.json` + `verification.json` |
| `research/book-200coin-fullwindow/selection/fullwindow-76.json` + `.md` | The 76 new coins, categories, method, audit trail |
| `research/book-200coin-fullwindow/download/dlA-summary.json` + `.md`, `dlB-summary.json` + `.md` | New-76 download + verification (9,849,068 bars) |
| `research/book-200coin-fullwindow/patterns/results_{15m,1h,4h,12h,1d,3d}.json` | Per-pattern pooled + per-coin results, base rates, split-sample |
| `research/book-200coin-fullwindow/patterns/results_{15m_1h,4h_12h,1d_3d}.md` | Per-timeframe pattern worker reports |
| `research/book-200coin-fullwindow/ml/blank-slate-ml.json` + `.md` | Blank-slate ML (null) |
| `research/book-200coin-fullwindow/ml/informed-ml.json` + `.md` | Informed ML, H1–H5 + H2b candidate (0/5, candidate closed) |
| `research/book-200coin-fullwindow/data/` | The 76 new full-window coins, 9,849,068 bars |

*Coordinator's note: this addendum closes the book report's last open thread (the ≥15% candidate) and confirms its null on a cleaner universe. The book work — plain-language chapters, layout, the selling version — waits in its own thread for this report and the RWA verdict, as John ordered. Nothing in this report was dressed up for sale: the nulls are the content.*
