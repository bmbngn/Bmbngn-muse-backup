# Phase 3 — Validation of the two near-misses + per-category tests

**Date:** 2026-11-27. **Status:** complete, all four workers verified on disk.
**Question asked by the user:** (1) do the near-misses validate on fresh data? (2) does anything transfer across categories?
**Short answer: (1) No — both fail. (2) No — nothing transfers.**

Full per-worker reports under `~/workspace/gate-scanner/research/phase3/`:
`cot/cot-fresh-2026-11-27.md`, `okx-oi/okx-oi-fresh-2026-11-27.md`,
`cross-category/cross-category-2026-11-27.md`, `per-category/per-category-bakeoff-2026-11-27.md`.

Harness rules throughout (see `~/workspace/custom-skills/model_validation_harness/SKILL.md`):
purged chronological walk-forward, AUC ≤ 0.53 = chance for 24h direction, day-block
bootstrap CIs, fees 0.15% round-trip, DSR at N=50/200, n ≥ 100 where possible.

---

## Job 1(a) — COT trio on fresh data: FAILS

Frozen ensemble (XGB+LGB+LogReg, Track C's exact V2 feature set), trained once on
data ≤ 2026-06-29, tested only on 2026-07-01 → 2026-11-24 (882 rows / 147 days):

| Metric | Fresh holdout | Bar |
|---|---|---|
| Pooled AUC | **0.496**, day-block CI [0.422, 0.570] | > 0.53 |
| Accuracy | 0.486 vs 0.520 majority baseline | > baseline |
| Net Sharpe | **−1.02** | > 0 |
| DSR N=50 / N=200 | 0.0 / 0.0 | > 0 |
| Total net return | **−26.3%** (equity 1.00 → 0.74) | > 0 |

- Stale-COT version (forward-filled after the Sep 2026 freeze) also fails:
  AUC 0.511, Sharpe −1.44, −32.5%. S2 LogReg variant is worse (AUC 0.482,
  Sharpe −2.10, −43.0%). The price-only control beats the trio on the fresh
  window (−16.0% vs −26.3%) — the market features actively hurt.
- Decisive detail: sub-window A (Jul 1–Sep 1, COT live in both panels) already
  scores AUC 0.477 / Sharpe −3.80 / −34.3%. **The edge was dead before the
  ByKaranteli freeze mattered.** Sub-window B's positive strategy return
  (+12.1%, DSR 1.0) is not a trio effect: price-only does the same (+12.6%)
  with AUC 0.495.
- **Live COT past Sep 2026 exists free.** CFTC's own TFF bulk file
  `https://www.cftc.gov/files/dea/history/fut_fin_txt_2026.zip` (browser UA
  needed — plain curl gets Cloudflare 403) gives 11 new weekly BTC reports
  Sep 8–Nov 17 2026, verified 315/315 cells identical to ByKaranteli on
  overlap. The new data shows a regime flip (HF ratio −0.44 → −0.09) and the
  model still lost with it in the features. Nov 24 report releases Fri Nov 27
  15:30 ET, after this run; the weekly `deatff.txt` URL is dead (404), the
  annual zip is the working source.
- Panel bug found: `y` for 2026-11-25 was a fabricated 0 (no 2026-11-26 close
  exists); that date was dropped from the test.

**Verdict: the COT trio is closed.** It does not validate on data it never saw.

---

## Job 1(b) — OKX OI on fresh data: FAILS — the 0.627 was a lookahead artefact

- **The leakage (proven three ways):** OKX 1D OI bars are timestamped 16:00 UTC
  (UTC+8 days) and hold the *end-of-period* OI — the 1D bar ts 11-25 16:00
  equals the 1H bar ts 11-26 15:00 exactly (1,940,027,288.41), and the newest
  1D bar's value moved +0.088% between Track C's fetch and this fetch. So
  `oi_chg1(t)` spans [t 16:00, t+1 16:00], overlapping the label window
  [t+1 00:00, t+2 00:00] by 16 hours (two-thirds of the feature window).
- **Leakage-free retests:** lagged OKX AUC **0.527** [0.456, 0.594], coef flips
  sign (+0.485 → −0.134). Gate long window (817 days, 4,902 rows) AUC **0.472**
  [row 0.448, 0.493; day-block 0.428, 0.516], n = 2,430 test rows / 405 test
  days, all six coins below 0.5, p-rule makes 0 trades. Per-fold Gate AUCs:
  0.501 / 0.457 / 0.498 / 0.455 / 0.575 — only the last fold (overlapping the
  OKX window) is above chance. Gate on the same Aug–Nov window: 0.584 but
  day-block CI [0.496, 0.688] and per-fold AUCs swinging 0.47–0.69 — small-sample
  noise, fails the harness bar.
- **Longest free OI history found: Gate.io `contract_stats` 1d — 1,144 days
  (2023-10-11 → 2026-11-27), all 6 coins, 0 gaps, no key.** This overturns
  Phase 1's "no free OI history over ~100 days" — Gate OI history was never
  probed. OKX rubik stays hard-capped at 100 days (limit=300 still 100 rows;
  before/after pagination returns 0 new rows; 1H also capped at 100 rows).
  Bybit is CloudFront geo-blocked; Bitget history endpoint 404s (current OI
  only); Binance Vision has no OI dataset and fapi/spot REST are 451-blocked;
  Deribit is reachable again (200) but has no public perps-OI history endpoint.
- **Fresh-day test:** only 1 complete new day exists — 2026-11-25, n = 6 rows.
  Original model: 2 LONGs (BTC p=0.642, LINK p=0.661), both "hit" (y=1) —
  unclaimable at n=2 trades, and exactly what leakage predicts. The lagged
  model takes 0 positions that day. Pending 2026-11-26 predictions: leaky
  model 5 LONGs (ETH, BNB, PEPE, SOL, LINK), lagged model none; labels need
  the 11-27 close (28 Nov).
- **Split robustness (not fresh data):** leaky feature survives both splits —
  AUC 0.622 (fit 1st → test 2nd, n=294/49d) and 0.601 (reverse, n=288/48d) —
  expected, since the lookahead is in both halves. Lagged split: 0.531.
- Reproduction check: original AUC reproduced exactly (0.6266), fitted coef
  +0.485 vs stated +0.488 (282 rows after dropping 6 NaN first-day values).
- Follow-ups worth doing: check the pending 2026-11-26 predictions against
  the 11-27 close on 28 Nov, and audit the OKX funding daily means for the
  same UTC+8 timestamp issue before anyone reuses them (funding singles were
  0.468, so no artefact is suspected there).

**Verdict: the OKX OI signal is closed.** Its 0.627 AUC was a timestamp
artefact; leakage-free it is at or below chance on 1,144 days of free data.

---

## Job 2(a) — Cross-category generalisation: DOES NOT TRANSFER

Ensemble (scanner's XGB+LGB+LogReg, 10 price features), leave-one-category-out,
purged expanding walk-forward, 48h purge+embargo, day-block bootstrap CI.
Train on 6 groups, test on the held-out group (24h direction, daily grid).

| Held-out category | WF AUC [95% CI] | Accuracy | Majority baseline | n rows / n days | Full-window LOCO AUC [CI] |
|---|---|---|---|---|---|
| AI | 0.530 [0.502, 0.557] | 0.540 | 0.548 | 29,265 / 407 | 0.550 [0.531, 0.570] |
| Gaming | 0.516 [0.490, 0.541] | 0.532 | 0.564 | 29,265 / 407 | 0.549 [0.527, 0.568] |
| L2 | 0.509 [0.485, 0.536] | 0.520 | 0.561 | 29,265 / 407 | 0.539 [0.520, 0.559] |
| RWA | 0.514 [0.492, 0.536] | 0.524 | 0.545 | 29,265 / 407 | 0.544 [0.528, 0.561] |
| DePIN | 0.524 [0.498, 0.551] | 0.534 | 0.557 | 29,265 / 407 | 0.554 [0.535, 0.575] |
| DeFi | 0.534 [0.511, 0.558] | 0.531 | 0.531 | 29,265 / 407 | 0.555 [0.536, 0.572] |
| Originals | 0.526 [0.499, 0.549] | 0.519 | 0.520 | 58,458 / 406 | 0.537 [0.519, 0.555] |

- Accuracy beats the majority baseline in **0 of 10 holdouts**; every CI covers
  0.50 and no category passes the harness bar (AUC > 0.53 with CI lower bound
  > 0.53). The best, DeFi at 0.534, has CI lower bound 0.511 and accuracy
  0.531 vs baseline 0.531 — exactly the baseline.
- Leave-two-out is no worse (AI+Gaming 0.521 [0.497, 0.545], L2+RWA 0.511
  [0.491, 0.530], DePIN+DeFi 0.529 [0.508, 0.552]) — the signature of a model
  with nothing to transfer, since doubling the distance costs nothing.
- Per-coin AUCs span only 0.492–0.542 (ARB/QNT worst, FET/UNI best) with every
  CI covering 0.50 — no coin drives any category. Full-window LOCO runs ~+0.02
  higher everywhere (0.537–0.556) — the contemporaneous-regime premium,
  reported as the optimism gauge, not a result. Volatility explains nothing
  (highest-vol L2 has the lowest AUC).
- Portable logics: S4 channel fade pooled EV −0.06pp/trade (333 breakouts);
  Originals fade-direction 65.2% is just the already-known, already-unprofitable
  lead-1 finding restated, and it does not reproduce on new categories (47–58%).
  mom24 D10 reversal tilt exists in 5 of 7 categories but loses money in all 7
  (EV −0.12R to −0.21R per trade, both arms). S3 (OKX OI) not attempted — OI
  data exists only for the original 6, so it is not portable across categories
  by construction.
- Two small-n curiosities only, neither a trade: (1) **Gaming breakouts
  continue instead of reversing** — fade-direction correct 34.1%
  (CI 21.9–48.9%, base 50.2%), consistent across all three coins (AXS 0.33,
  SAND 0.38, IMX 0.31), but the fade's TP1 hit is still 56.8% and EV −0.01pp,
  so it is EV-zero as a fade; breakout *continuation* on gaming would be a new
  untested claim (n=44), not a finding. (2) **DePIN's S4 62.0% is one coin** —
  AR 0.82 on n=17; FIL 0.58, THETA 0.48; without AR it is 0.55 on n=33.

**Verdict: nothing transfers.** The ensemble is at chance (0.509–0.534) on
every held-out category.

---

## Job 2(b) — Per-category bake-off (S1/S3/S4/S8): FLAT EVERYWHERE

Same framework as the Phase 2 bake-off ($1 start per category sub-account, 10%
positions, ladder 1 concurrent below $2, 0.15% fees), 1 Jul 2025 → 25 Nov 2026.
Final capital net, trades, win rate, max DD.

| Category | S1 control | S3 OKX OI | S4 channel fade | S8 W80 |
|---|---|---|---|---|
| AI | $1.0022 · n=8 · 50% · DD 0.7% | — | $0.9919 · n=27 · 48% · DD 1.3% | $1.0062 · n=8 · 62% · DD 0.2% |
| Gaming | $0.9986 · n=2 · 50% · DD 0.3% | — | $0.9961 · n=26 · 50% · DD 0.6% | $0.9983 · n=2 · 50% · DD 0.4% |
| Layer-2 | $0.9962 · n=2 · 0% · DD 0.4% | — | $0.9965 · n=30 · 50% · DD 1.0% | $0.9997 · n=2 · 50% · DD 0.3% |
| RWA | $0.9990 · n=5 · 40% · DD 0.6% | — | $0.9884 · n=24 · 38% · DD 1.3% | $1.0059 · n=5 · 60% · DD 0.8% |
| DePIN | $0.9997 · n=8 · 38% · DD 0.5% | — | $1.0039 · n=30 · 63% · DD 0.6% | $1.0008 · n=8 · 62% · DD 0.6% |
| DeFi | $0.9906 · n=8 · 25% · DD 1.0% | — | $1.0030 · n=28 · 61% · DD 1.2% | $0.9844 · n=8 · 38% · DD 1.7% |
| Originals | $1.0010 · n=8 · 50% · DD 0.3% | $0.9957 · n=32 · 47% · DD 3.2% | $1.0073 · n=39 · 62% · DD 0.6% | $1.0110 · n=8 · 62% · DD 0.1% |
| **Pooled (published)** | **$0.9839** | **$0.9957** | **$0.9919** | **$0.9885** |

- All 25 cells land within $0.984–$1.011 (±1.6% of $1) over 17 months. Best cell
  is S8 Originals +1.1% on 8 trades; worst is S8 DeFi −1.6% on 8 trades.
- S1/S8 cells have n=2–8 — too small to claim anything; S4 (n=24–39/cell) is
  the only strategy with usable per-cell n, and its 1.9pp spread is within
  ~2 SE of flat.
- Per-coin check on the standout cells: S8 Originals ($1.0110) is spread
  across coins (LINK $1.0059 n=3, PEPE $1.0040 n=2, ETH $1.0019 n=2) — no
  single coin. S4 Originals ($1.0073) is mostly PEPE ($1.0072, n=8) but +0.7%
  on 8 trades is noise. The worst cells are INJ cells, not DeFi cells (S8
  DeFi: INJ $0.9863 on 7 of 8 trades; S1 DeFi likewise INJ-driven). S3 is a
  PEPE-heavy coin flip: PEPE $0.9931 on 19 of 32 trades.
- Pooled recomputation matches published to 4 decimals on all four strategies
  (S1 $0.9839, S8 $0.9885, S4 $0.9919, S3 $0.9957, gross included). S4 signals
  regenerated exactly: 206/206 via the verbatim `bakeoff_run.py` block; S1
  signals reused from `signals_s1.json` (42); S8 rebuilt from them with
  `w80.json`. S3 has an Originals row only (OI data exists only for the
  Originals 6; its universe *is* the pooled universe).
- One trap caught and documented: pooled finals sit below every per-category
  cell, but that is arithmetic, not a finding — each $1 sub-account takes only
  ~1/7 of the trades, so its deviation from $1 is ~1/7 of the pooled deviation
  (verified: S1 mean cell $0.9982 predicted $0.998 from the trade sums). The
  ladder-skip effect itself is small and sign-inconsistent (S1 skipped 9
  net-winning signals, ~−0.2pp; S4 skipped 17 net-losing signals, ~+0.7pp).

**Verdict: flat everywhere.** No category drives the bake-off result.

---

## Consolidated answers

1. **Do the near-misses validate on fresh data? No — both fail, and one was an
   artefact.** The COT trio scores AUC 0.496 and loses 26.3% on data it never
   saw, worse than price-only; the edge was already dead in Jul–Sep 2026. The
   OKX OI 0.627 was a 16-hour lookahead in OKX's 1D bar timestamps; leakage-free
   it is 0.527 on OKX and 0.472 on 1,144 days of Gate OI history. Both are
   closed. The two durable by-products: live COT past Sep 2026 exists free
   from CFTC's own bulk files, and Gate.io gives 1,144 days of free OI history
   — neither of which rescues the signals.
2. **Does anything transfer across categories? No.** The ensemble is at chance
   on every held-out category (0.509–0.534, 0 of 10 holdouts beating baseline),
   the portable logics lose money in every category, and the per-category
   bake-off is flat everywhere ($0.984–$1.011 in all 25 cells). No category is
   different in any tradable sense.

No scanner changes follow from Phase 3. The direction thread is now 0-for-2 on
its last two non-null leads, with the stronger of the two exposed as a data
artefact.
