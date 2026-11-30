# Worker A2 — Tail held-out test + per-coin heterogeneity (informed ML re-run)

Date: 2026-11-28. Worker A2 for the informed ML re-run on the 100-coin dataset.
Informed: blank-slate Part A (`blank-slate-ml-100coin-2026-11-28.md`, Q4/Q3) and Part B
(`blank-slate-3-strategies-2026-11-28.md`, S2) were read first; the pipeline below
was then re-run independently from raw klines.

**One-line verdict: the tail collapses — the 9-cell tail replicates on the same data
but is fully explained by the broad weak 3d signal plus small-n noise (expected 36.9
vs observed 32 both-split AUC ≥ 0.60 cells); fresh validation coins show the same tail
at a higher rate (8/192 vs 32/1,432) and zero accuracy-excess cells. Only ASTER 12h
next-4 LR survives every split and sub-period check and is the sole candidate worth
forward testing.**

## Method (fixed in advance — same models/rules as the blank-slate ML, no new ones)

- **Short TFs (15m/1h/4h/12h):** Worker-1 features
  [ret1, ret4, ret12, ret24, RSI14, vol_ratio, vola12, taker_share, dist_high12,
  dist_low12]; models: per-coin LogReg, pooled LogReg, pooled LightGBM, rules
  MOM4 (ret4>0), REV1 (ret1<0), RSI (rsi<50). 12h resampled from 1h, W1 features.
- **Long TFs (1d/3d, resampled from 1h):** Worker-2 features (15 feats); models:
  per-coin LogReg, per-coin XGB, rules MOM (r4>0), MR (r1<0).
- **Targets:** sign of next-1-bar and next-4-bar log return.
- **Splits:** chronological only, **60/40 primary + 70/30 confirm**, gap 4 bars,
  never shuffled. **Caveat (binding):** the 70/30 test window is nested inside the
  60/40 test window (last 30% ⊂ last 40%), so "both splits" is a partial check,
  weaker than blank-slate Worker 1's 50–80% window. The genuinely independent
  checks are the validation coins and the permutation/calibration in §2.
- **Gates:** n≥30 per metric (worker-2 bar); 3d test windows are ~99/75 by
  construction, so a strict n≥100 gate would delete the whole tail by fiat —
  cells with n<100 are flagged `small_n` in the JSON instead. 1,156 of 1,200
  possible cells report (44 missing: late listings with <200 valid bars, e.g.
  HYPE/AERO on 1d/3d).
- **Data hygiene:** timestamps ÷1000 when ≥10¹⁴ (µs→ms); sort + dedupe on open
  time (removes the HOT 4h duplicate); dirs are `_klines15`, not `_klines15m`;
  listing starts recorded per coin (e.g. ASTER 2025-10-06, HYPE 2026-09-24,
  AERO 2026-07-17, 2Z 2025-10-02, PUMP 2025-09-11) — not gaps.
- **Bug fixed vs blank-slate:** Worker 2's `roll_mean` used `np.cumsum`, which
  propagated the leading NaN of lagged taker-buy-share through the whole column
  (`tbs_m5` all-NaN). Fixed with a NaN-aware rolling mean, same window; other
  14 features bit-identical.
- **Replication check:** the pipeline reproduces blank-slate's headline cells
  closely (ETHFI 3d next-1 LR AUC 0.647/0.692 vs blank-slate 0.629/0.700;
  ETH 3d 0.681/0.654 vs 0.692/0.639; PUMP 1d MR rule acc 0.608/0.632 vs 0.605/0.627).
  One exception: SFP 3d next-1 XGB gives 0.575/0.581 here vs 0.654/0.623 in
  blank-slate — XGB's subsample/colsample randomness flips marginal tail cells.
  That instability is itself a finding: XGB tail cells are not reproducible.

## Q1 — Per-coin heterogeneity: the big table (1,156 cells)

Full machine-readable table: `workerA2_tail_hetero.json`, `q1_table_100.rows`
(and `q1_table_valid.rows` for the 12 validation coins). Each row: coin,
timeframe, horizon, best model (max accuracy on split 60/40), accuracy/n/P(up)/
always-up/always-down/majority-baseline/excess/AUC on both splits, all models'
accuracy+AUC, and flags (`above60_raw`, `above60_excess05`,
`above60_both_splits`, `above60_both_excess05`, `small_n`).

**Flag counts (100 coins):** raw accuracy >60%: **75** cells; >60% with excess
over majority >0.5pp: **33**; >60% on both splits: **48**; >60% on both splits
with excess >0.5pp on both: **17**. **Validation coins (144 cells):** raw >60%:
**3**; excess >0.5pp: **0**; both splits: **2**; both+excess: **0**. The
accuracy-excess tail does not exist on fresh coins.

**Top 5 cells by raw accuracy (split 60/40) — the base-rate story, replicated:**

| Cell | Best model | Acc 60 | Acc 70 | n | P(up) | Majority | Excess 60 | Excess 70 | AUC 60 |
|---|---|---|---|---|---|---|---|---|---|
| XVS 15m next-1 | LOGREG_PC | 70.0% | 70.6% | 31,324 | 0.299 | 70.1% | −0.1pp | +0.0pp | 0.569 |
| TRUMP 3d next-4 | LOGREG_PC | 68.8% | 66.7% | 80 | 0.263 | 73.8% | −5.0pp | −5.0pp | 0.488 |
| JST 3d next-4 | LOGREG_PC | 68.7% | 80.0% | 99 | 0.828 | 82.8% | −14.1pp | −2.7pp | 0.505 |
| WIN 3d next-4 | RULE_MOM | 68.0% | 65.3% | 100 | 0.580 | 58.0% | +10.0pp | −6.7pp | 0.695 |
| TRUMP 3d next-1 | LOGREG_PC | 67.5% | 65.0% | 80 | 0.350 | 65.0% | +2.5pp | +1.7pp | 0.611 |

As in blank-slate Q4, the top of the raw-accuracy ranking is a bear-market
base-rate artefact: 3 of the top 5 lose to always predicting the majority class.
Only WIN 3d next-4 beats the baseline on split 60 — and it fails on split 70.

**The 17 both-split + excess cells** (accuracy >60% and excess >0.5pp on both
splits) — the strongest accuracy candidates in the table:

| Cell | Model | Acc 60→70 | n 60→70 | Excess 60→70 | AUC 60→70 |
|---|---|---|---|---|---|
| ASTER 12h next-4 | LOGREG_PC | 66.5%→63.1% | 322→241 | +12.7pp→+10.4pp | 0.670→0.636 |
| PENDLE 1d next-4 | RULE_MOM | 60.4%→60.3% | 316→237 | +4.1pp→+5.5pp | 0.598→0.600 |
| POLYX 1d next-4 | LOGREG_PC | 62.5%→63.3% | 312→234 | +1.6pp→+4.3pp | 0.558→0.573 |
| ONDO 1d next-4 | LOGREG_PC | 61.8%→66.7% | 228→171 | +4.8pp→+3.5pp | 0.636→0.645 |
| PUMP 1d next-1 | RULE_MR | 60.8%→63.2% | 166→125 | +9.0pp→+10.4pp | 0.619→0.609 |
| POLYX 3d next-4 | LOGREG_PC | 65.0%→61.3% | 100→75 | +5.0pp→+1.3pp | 0.591→0.595 |
| AAVE 3d next-4 | XGB_PC | 63.0%→62.7% | 100→75 | +8.0pp→+9.3pp | 0.593→0.645 |
| TRX 3d next-1 | RULE_MOM | 62.6%→66.2% | 99→74 | +9.1pp→+13.5pp | 0.593→0.653 |
| WIN 3d next-1 | RULE_MOM | 62.0%→64.0% | 100→75 | +4.0pp→+1.3pp | 0.561→0.476 |
| SYN 3d next-4 | LOGREG_PC | 65.7%→67.6% | 99→74 | +4.0pp→+5.4pp | 0.618→0.600 |
| DCR 3d next-4 | RULE_MOM | 66.7%→72.0% | 99→75 | +7.1pp→+9.3pp | 0.652→0.724 |
| CAKE 3d next-4 | RULE_MOM | 64.6%→72.0% | 99→75 | +13.1pp→+21.3pp | 0.596→0.691 |
| TRUMP 3d next-1 | LOGREG_PC | 67.5%→65.0% | 80→60 | +2.5pp→+1.7pp | 0.611→0.603 |
| LPT 3d next-4 | RULE_MOM | 65.7%→64.0% | 99→75 | +1.0pp→+6.7pp | 0.637→0.621 |
| GRT 3d next-1 | RULE_MOM | 64.0%→64.0% | 100→75 | +3.0pp→+6.7pp | 0.592→0.630 |
| ETHFI 3d next-1 | XGB_PC | 62.6%→64.0% | 99→75 | +12.1pp→+12.0pp | 0.590→0.599 |
| ICP 3d next-1 | LOGREG_PC | 64.6%→62.7% | 99→75 | +7.1pp→+6.7pp | 0.673→0.660 |

Two patterns: (i) 13 of 17 are 3d cells with n≈100 — the small-n tail; (ii) the
only large-n cell is **ASTER 12h next-4** (n=322/241, excess +12.7/+10.4pp) —
see the sub-period check in §2. CAKE 3d MOM looks strong on both splits but its
split-60 first half is −6.0pp excess and the whole effect lives in Jun–Nov 2026
(+22.5pp); DCR 3d MOM fails a 50/50 split (excess −0.8pp). TRX 3d MOM and PENDLE
1d MOM are the most split-stable of the small-n cells, but their edges are
small and their families' medians are ~0.52/0.48.

## Q2 — Is the 9-cell tail real? No.

### (a) Replication on the same data: 8 of 9 + PUMP hold

| Cell | AUC 60→70 (this run) | AUC 60→70 (blank-slate) | Holds? |
|---|---|---|---|
| ETH 3d next-1 LR | 0.681→0.654 | 0.692→0.639 | yes |
| ICP 3d next-1 LR | 0.673→0.660 | 0.671→0.681 | yes |
| ETHFI 3d next-1 LR | 0.647→0.692 | 0.629→0.700 | yes |
| CHZ 3d next-1 LR | 0.634→0.635 | 0.632→0.618 | yes (but acc < majority both splits) |
| SFP 3d next-1 XGB | 0.575→0.581 | 0.654→0.623 | **no** (XGB randomness) |
| RENDER 3d next-4 XGB | 0.631→0.651 | 0.637→0.655 | yes |
| ONDO 1d next-4 LR | 0.636→0.645 | 0.622→0.622 | yes |
| GNO 1d next-4 LR | 0.606→0.606 | 0.610→0.600 | yes (acc 59.5%→56.5%, excess +5.1pp→−0.8pp) |
| 2Z 1d next-4 LR | 0.613→0.650 | 0.630→0.673 | yes (acc 44.0%→53.8% — below majority both splits) |
| PUMP 1d next-1 MR rule | 0.619→0.609 | (rule beat base both splits) | yes |

Note CHZ and 2Z "hold" on AUC while their accuracy is *below* the majority
baseline — AUC ≥ 0.60 without a usable accuracy edge. Replication on the same
data is expected (same bars, same pipeline) and proves nothing about reality;
the held-out tests below are the verdict.

### (b) Genuinely held-out coins: the tail appears there too — at a HIGHER rate

Same models/rules, same TFs/horizons, 12 validation coins (DOGE, XRP, ADA, LTC,
DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR) that were never in the 100:

- **100 coins: 32 / 1,432 cells (2.2%)** with AUC ≥ 0.60 on both splits.
- **Validation: 8 / 192 cells (4.2%)** — a *higher* rate on fresh coins.
- Validation hits: ADA/DOGE/ATOM/XLM 3d next-4 RULE_MOM, XLM 3d next-4 RULE_MR,
  DOT 3d next-1 RULE_MR, AVAX 3d next-4 LR, AVAX 3d next-1 LR. Five of eight are
  the plain 3d momentum rule — the generic 3d effect, not coin-specific skill.
- Validation accuracy-excess tail: **0 cells** (see §Q1). The AUC tail exists on
  fresh coins; the tradeable accuracy tail does not.

### (c) Multiple-testing calibration: the tail is exactly what the broad signal predicts

The naive score-permutation null (shuffle test labels, 200 perms) gives
**mean 27.0, p95 36, max 43** both-split ≥0.60 cells vs **52 observed**
(single-fit scores) — p≈0. But that null is the *wrong* null: it destroys the
genuine broad weak signal (pooled 3d AUC ≈ 0.52–0.55, 3d momentum 0.536/0.546
in blank-slate Q1), so it tests "is there any signal at all", which was never
in doubt. The right calibration conditions on the broad signal level:

**Analytic calibration:** for each (TF, horizon, model) family, take the
family's median AUC as the true AUC, Hanley–McNeil SEs from each cell's n and
P(up), and the observed split-correlation ρ (0.59–0.95, test-window overlap);
expected count = Σ P(AUC60 ≥ 0.60, AUC70 ≥ 0.60) under a bivariate normal.

| Universe | Expected both-split ≥0.60 | Observed | Cells |
|---|---|---|---|
| 100 coins | **36.9** | **32** | 1,432 |
| Validation 12 | **4.2** | **8** | 192 |

The observed tail is *below* expectation on the 100 and within ~2σ above it on
validation. The tail is fully explained: family medians on 3d are 0.51–0.54
(not 0.50), and at n≈100 the AUC standard error is ~0.05, so a 0.60+ reading is
a ~1.5–2σ fluctuation of a weak broad effect — dozens are expected, ~30 were
found. The 9 S2 cells are the luckiest draws from that distribution, not
coin-specific edges. One sub-pattern to note honestly: the 1d next-4 LR family
has observed 3 vs expected 0.21 (ONDO/GNO/2Z) — but the same family on
validation coins has observed 0 vs expected 0.0, so it does not replicate
out-of-sample. A refit-permutation sanity check (3d next-1 LR, 12 coins,
train-label shuffle ×10) gives null AUCs centred ~0.48–0.56 with 0–30% of
shuffles ≥0.60 per coin — consistent with the analytic picture, not with a
sharp 0.50 null.

**S2 implication:** S2's +9.79% was earned trading the luckiest draws of a
generic small-n tail. Nothing here rescues it as a proven edge; the
concentration (ETHFI 43% of profit) is exactly what a noise tail looks like.

### (d) ETHFI 3d deep dive: stable, mean-reversion-flavoured, and not ETHFI-specific

- **No listing quirk:** ETHFI data starts 2024-09-01 (window start, not listing);
  272 3d bars, 247 valid. P(up) 0.486 overall.
- **Not one sub-period:** test-window halves AUC 0.661 (Jan–Jun 2026) / 0.648
  (Jun–Nov 2026). Thirds: 0.588 / **0.842** (30 Apr–4 Aug 2026) / 0.590 — the
  middle third is hot, but both halves clear 0.64 on their own.
- **Not outlier-driven:** dropping the 5 largest-|return| test bars moves AUC
  0.647→0.656; dropping 10 → 0.628.
- **What the model learned:** top split-60 coefficients absr1 −0.874,
  wick_lag −0.780, r8 +0.265 — i.e. "big |return| and big wick → down next 3d":
  short-horizon mean reversion at 3d scale, not momentum. Coefficients are
  stable across splits (split-70 top: wick_lag −0.736, absr1 −0.707).
- **No signal at other ETHFI timeframes:** 1d LR AUC 0.493, 4h 0.531, 12h 0.519.
- **Not ETHFI-specific:** BTC 3d LR 0.522, SOL 3d 0.523 — but **ETH 3d LR 0.681**,
  itself a tail cell. ETHFI's 3d signal rides the same 3d factor as ETH (both
  are mean-reversion-flavoured at 3d); there is nothing special about ETHFI
  the coin. Volatility regime: mean |3d return| 9.1% train vs 6.4% test — the
  test window is *calmer*, so the AUC is not a volatility-regime artefact.

### The one cell that survives everything: ASTER 12h next-4 LR

Sub-period check (fresh fits, four splits + test-window halves):

| Split | Acc | Excess | AUC |
|---|---|---|---|
| train 50% / test 50–100% | 64.9% | +11.2pp | 0.690 |
| train 60% / test 60–100% | 66.5% | +12.7pp | 0.670 |
| train 70% / test 70–100% | 63.1% | +10.4pp | 0.636 |
| train 80% / test 80–100% | 68.3% | +11.2pp | 0.741 |
| test halves (60/40) | 67.1% / 65.8% | +16.8pp / +8.7pp | — |

ASTER (listed 2025-10-06, ~13 months of history) is the only cell with a
double-digit excess on four different splits and both halves. Caveats that
still apply: it was selected as the best of 1,156 cells; all four splits share
the same Jun–Nov 2026 test bars, so there is no genuinely fresh window — the
last-20% split is the closest thing and it holds (+11.2pp, AUC 0.741). It is
the sole candidate worth forward-testing on post-25-Nov-2026 data, at small
size, and nothing else in this table earns that status.

## Q3 — Manipulation-prone vs signal coins

**Wildness measures (1h bars, blank-slate definitions):** extreme-bar frequency
(share of 1h bars >5%), wick ratio (median (high−low)/|close−open|), lag-1
autocorrelation of log returns, vol-spike-no-follow. Full per-coin table:
`workerA2_tail_hetero.json`, `q3_hetero.rows`.

- **Most extreme bars:** SYN 2.07%, BANANAS31 1.99%, MUBARAK 1.75%,
  BROCCOLI714 1.62%, PNUT 1.46% — identical ranking to blank-slate Q3.
  Single most erratic: BROCCOLI714 (lag-1 autocorr −0.264 vs next −0.089;
  highest 1h vol 2.32%/bar). Wick ratio is 2.00–2.35 for *all* coins and
  vol-spike-no-follow 0.15–0.46 everywhere — both fail as discriminators,
  as blank-slate found.
- **Do wild coins fail more? No.** Correlations of wildness vs best AUC:
  extreme-bars −0.09, wick +0.13, lag-1 autocorr −0.04, vol/bar −0.10; vs best
  excess: extreme-bars +0.01. Coins differ 5× in volatility and 100× in
  extreme-bar frequency, but not in direction predictability — only in
  magnitude predictability (not re-tested here).
- **"Fails everywhere" (best LR/XGB AUC ≤ 0.52 across all cells):** only
  **AERO (0.516)** — and AERO has ~4 months of history (listed 2026-07-17),
  so the verdict is thin data, not proven unpredictability. Next-lowest:
  S 0.526, UNI 0.533, DUSK 0.534, SKY 0.534. Median coin's best LR/XGB AUC is
  0.577 — but that is max-over-~24-cells selection inflation, so "fails
  everywhere" is nearly vacuous as a test: any coin clears 0.52 somewhere by
  chance. Blank-slate's HYPE/SKY/WIN call does **not** replicate exactly here
  (HYPE 0.587, WIN 0.556, SKY 0.534 under LR/XGB-only max) — the difference is
  definitional (their max was over fewer model types), not a real disagreement:
  on the excess-based criterion all three have zero both-split excess cells.
- **Signal-bearing coins (accuracy-excess criterion):** ASTER (12h next-4 LR,
  the only large-n candidate), PENDLE (1d next-4 MOM, small but stable across
  all four splits), TRX (3d next-1 MOM, +4 to +13.5pp across splits),
  ONDO/PUMP/ICP/ETHFI (3d/1d tail cells, §2 caveats apply). No coin shows a
  broad, multi-timeframe signal — every candidate is a single cell.

## Limitations

- 70/30 confirm window is nested in the 60/40 test window (see Method) — the
  validation coins and the analytic calibration carry the evidentiary weight,
  not the second split.
- XGB tail cells are seed-sensitive (SFP flips 0.654→0.575 between runs);
  LogReg cells replicate.
- No data exists past 25 Nov 2026, so ASTER (and everything else) has no
  genuinely fresh window; forward data is the only remaining test.
- The analytic calibration assumes family-median AUC as the true AUC and a
  bivariate-normal split correlation; it is a calibration, not a proof — but it
  agrees with the validation coins, which are assumption-free.

## Files

- `workerA2_tail_hetero.md` — this write-up
- `workerA2_tail_hetero.json` — all numbers, including the complete 1,156-cell
  100-coin table (`q1_table_100.rows`), the 144-cell validation table
  (`q1_table_valid.rows`), tail counts, permutation null, analytic calibration,
  ETHFI deep dive, heterogeneity ranking
- `workerA2_tail_hetero.py` — part 1 (big table, both universes)
- `workerA2_part2.py` — part 2 (table build, tail counts, permutation, ETHFI dive, hetero)
- `workerA2_calibration.py` — analytic calibration + top-cell sub-period checks
- `workerA2_scores_1d3d.npz` — per-cell 1d/3d test scores (permutation input)
- `workerA2_table_checkpoint.json` — raw per-coin/per-model results
- `a2venv/` — Python venv used (sklearn/lightgbm/xgboost/pandas; system Python
  has none of these; /tmp is a 512 MB tmpfs so the venv lives here)
