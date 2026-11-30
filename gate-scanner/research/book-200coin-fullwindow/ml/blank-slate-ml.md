# Blank-slate directional ML — 200 FULL-COVERAGE coins, 1000 days (M-BLANK full-window)

**Date:** 2026-11-28 · **Worker:** M-BLANK full-window · **Data:** Binance Vision klines only,
200 coins, 2024-03-03–2026-11-27. Universe: 124 old-coverage coins from
`~/workspace/gate-scanner/research/data/` + 76 new full-window coins from
`book-200coin-fullwindow/data/` (selection `fullwindow-76.json`). **No other coin used.**
**Isolation:** fresh from the data alone. No prior ML/report `.md`/`.json` was read
before this run finished (not the book report, not the book's blank-slate/informed
reports, not the final report). Loader/feature code was copied (not edited) from the
book's `blank_slate_ml.py`, plus the confidence-decile logic from its `followup2.py`
(code only). Harness rules follow `~/workspace/custom-skills/model_validation_harness/SKILL.md`.

## Verdict (read this first)

**No general, tradable directional edge from price/volume alone. The null holds
on full-window coins only.**

- Pooled out-of-sample AUCs sit at **0.50–0.56** on every timeframe and horizon.
  The 0.53 bar is cleared on *both* chronological splits in exactly one cell:
  **15m next-bar, LightGBM 0.562 (split A) / 0.539 (split B)** — and that cell is
  short-horizon mean reversion (the dumb rule "last bar down → next bar up" alone
  scores 0.540 / 0.530), **and it loses money at every confidence level net of
  0.15% fees at a 1-bar hold**, even in its top confidence decile (hit 70.2%,
  net −0.083%/trade).
- The 24h-hold daily strategy (the harness DSR test) **fails decisively**:
  net Deflated Sharpe at 50 trials **0.068 (LogReg) / 0.043 (LightGBM)**,
  at 200 trials 0.024 / 0.014. Gross Sharpe looks nice (1.94 annualised both);
  fees plus multiple-testing correction kill it.
- The eye-catching per-coin numbers (**BTTC AUC 0.876**) are **tick-grid /
  base-rate artefacts**: BTTC has 183 distinct closes in 96,000 15m bars and
  56% zero returns. Its hit rate never beats the majority class. Excluding the
  two strict tick-grid coins (BTTC, NEXO) barely moves anything — pooled 15m
  LightGBM goes 0.562 → 0.557 — so the small 15m effect is **not** a BTTC
  artefact, but it is concentrated in stale low-price coins (excluding the 80
  broad-artefact coins drops it to 0.537).
- The 3d LogReg AUC of 0.538 is **small-n noise**: it collapses to 0.489 on the
  verification split (n ≈ 124 bars per coin in test).

Nothing here changes any live behaviour. The one real, replicable fact is
untradable at retail fees: **15-minute mean reversion exists, is stable across
calendar splits, and is too small to pay 0.15%.**

## Method

**Features (price/volume only, closed bars only, 10):** lagged log returns
ret1/ret4/ret12/ret24, RSI-14, log volume / rolling-24 median volume,
rolling-12 return std, taker-buy share, distance to rolling-12 high/low.
No funding, no external data. Every feature uses closes ≤ bar *i*; the target
uses bar *i+1* onward — no lookahead.

**Targets:** `y1` = sign of next 1-bar log return; `y24h` = sign of next 24h
log return (H bars: 15m = 96, 1h = 24, 4h = 6, 12h = 2, 1d = 1, 3d = 1).
Note: at 1d, `y24h` ≡ `y1`; at 3d, `y24h` is actually the next **3-day**
return (H = 1 bar), not 24h.

**Splits (chronological only, per coin):** A = train first 60% / test last 40%;
B = train first 40% / test 40–70% (verification split). **Purge + embargo:**
train ends (horizon + 48h) bars before test starts. Never shuffled.

**Models:** per-coin LogisticRegression (split A); pooled LogisticRegression +
pooled LightGBM (splits A + B); pooled XGBoost on 1h split A only; rules
MOM4 (ret4 > 0), REV1 (ret1 < 0), RSI (rsi < 50). Seed 42.

**Fees:** 0.15% round-trip per held position. "Net" in the main table is
position × next-24h log return − 0.15% (for `y1` that is a **24h hold of a
1-bar signal**, with overlapping holds — see caveats; the clean 1-bar economics
are in the decile tables below).

**DSR:** daily 00:00 UTC grid from the 1h split-A pooled models, ±1 held 24h,
equal weight across coins (median 200/day, min 4), net 0.15%/day; Bailey &
Lopez de Prado DSR, null Sharpe 0, trial counts 1/10/50/200/1000.

**Bar:** pooled purged AUC > 0.53 **and** DSR > 0, with n ≥ 100 per cell.

**Universe verification:** every one of the 200 coins has first 15m bar
2024-03-03 and last bar 2026-11-27 (96,000 15m bars, 24,000 1h bars,
1,000 1d bars per coin). Zero coins missing at any timeframe — the
full-coverage design holds. The 54 leftover directories in `research/data/`
were ignored; the universe is exactly the 124 + 76 listed coins.

## Results — pooled (split A headline, split B verification)

Test spans ≈ 399 days on every timeframe (effective n is days, not rows —
see caveats). `hit` is accuracy at p > 0.5; `base` is the majority-class rate
in the same test rows. `net` is mean net % per 24h-held trade.

### y1 — next-bar direction

| TF | Model | AUC A | 95% CI (A) | hit A / base | AUC B | n test (A) |
|---|---|---|---|---|---|---|
| 15m | LogReg | 0.541 | [0.528, 0.540] | 0.578 / 0.581 | 0.530 | 7,670,400 |
| 15m | **LightGBM** | **0.562** | [0.552, 0.565] | 0.578 / 0.581 | **0.539** | 7,670,400 |
| 15m | RULE_REV1 | 0.540 | — | 0.549 / 0.581 | 0.530 | 7,670,400 |
| 15m | RULE_MOM4 | 0.469 | — | 0.494 / 0.581 | — | 7,670,400 |
| 1h | LogReg | 0.536 | [0.533, 0.544] | 0.551 / 0.552 | 0.526 | 1,916,200 |
| 1h | LightGBM | 0.539 | [0.533, 0.545] | 0.550 / 0.552 | 0.527 | 1,916,200 |
| 1h | XGBoost | 0.541 | [0.537, 0.548] | 0.552 / 0.552 | — | 1,916,200 |
| 1h | RULE_REV1 | 0.532 | — | 0.531 / 0.552 | — | 1,916,200 |
| 4h | LogReg | 0.529 | [0.517, 0.529] | 0.543 / 0.540 | 0.514 | 477,600 |
| 4h | LightGBM | 0.514 | [0.503, 0.515] | 0.527 / 0.540 | 0.507 | 477,600 |
| 12h | LogReg | 0.523 | [0.521, 0.535] | 0.520 / 0.551 | 0.520 | 158,000 |
| 12h | LightGBM | 0.517 | [0.512, 0.526] | 0.519 / 0.551 | 0.515 | 158,000 |
| 1d | LogReg | 0.502 | [0.493, 0.506] | 0.516 / 0.556 | 0.523 | 78,000 |
| 1d | LightGBM | 0.511 | [0.505, 0.517] | 0.516 / 0.556 | 0.494 | 78,000 |
| 3d | LogReg | 0.538 | [0.531, 0.546] | 0.541 / 0.561 | **0.489** | 24,800 |
| 3d | LightGBM | 0.519 | [0.512, 0.527] | 0.527 / 0.561 | 0.494 | 24,800 |

### y24h — next-24h direction

| TF | Model | AUC A | 95% CI (A) | hit A / base | AUC B | net %/trade (A) |
|---|---|---|---|---|---|---|
| 15m | LogReg | 0.513 | [0.509, 0.522] | 0.548 / 0.552 | 0.502 | +0.099 |
| 15m | LightGBM | 0.513 | [0.507, 0.520] | 0.540 / 0.552 | 0.509 | +0.071 |
| 1h | LogReg | 0.520 | [0.506, 0.520] | 0.551 / 0.551 | 0.504 | +0.140 |
| 1h | LightGBM | 0.523 | [0.518, 0.529] | 0.542 / 0.551 | 0.511 | +0.081 |
| 1h | XGBoost | 0.522 | [0.511, 0.524] | 0.548 / 0.551 | — | +0.116 |
| 1h | RULE_RSI | 0.533 | — | 0.520 / 0.551 | — | −0.085 |
| 4h | LogReg | 0.536 | [0.520, 0.532] | 0.555 / 0.550 | 0.513 | +0.172 |
| 4h | LightGBM | 0.522 | [0.518, 0.530] | 0.536 / 0.550 | 0.494 | +0.077 |
| 12h | LogReg | 0.533 | [0.530, 0.544] | 0.539 / 0.556 | 0.503 | +0.018 |
| 12h | LightGBM | 0.523 | [0.517, 0.530] | 0.531 / 0.556 | 0.501 | +0.046 |
| 1d | = y1 (H = 1) | 0.502 | [0.493, 0.506] | 0.516 / 0.556 | 0.523 | −0.108 |
| 3d | = 3-day return | 0.538 | [0.531, 0.546] | 0.541 / 0.561 | 0.489 | +0.167 |

Reading the table: only one pooled cell clears 0.53 on split A with a CI
fully above it **and** holds above 0.53 on split B — 15m y1 LightGBM
(0.562 / 0.539). The 4h y24h LogReg (0.536) fades to 0.513 on B (failed
verification). Everywhere else the CIs straddle or sit below 0.53, and
**hit rate never beats the majority class anywhere** (best case is a tie:
1h y1 XGBoost 0.552 vs base 0.552). Momentum (MOM4) is *anti*-predictive
everywhere (AUC 0.47–0.49): past-bar returns reverse, they do not continue.

**Top features (split A, consistent story):** for `y1`, `ret1` carries a
*negative* LogReg coefficient on every timeframe (15m rsi14 −0.065 is the
largest, ret1 −0.024, ret4 −0.018) and ret4/ret1 are LightGBM's top-gain
features at 15m/1h — the models are mostly learning "last bar up → next
bar down". Nothing here looks like trend-following.

## Strategy test — DSR (1h, split A, midnight grid, 24h hold, 399 days)

| Model | Gross SR (ann.) | Gross total | Net SR (ann.) | Net total | Net mean/day | DSR net N=50 | DSR net N=200 |
|---|---|---|---|---|---|---|---|
| LogReg pooled | 1.94 | +136.1% | 0.75 | +29.8% | +0.094% | **0.068** | 0.024 |
| LightGBM pooled | 1.94 | +110.5% | 0.54 | +15.7% | +0.058% | **0.043** | 0.014 |
| BTC-only, LogReg | — | — | 0.20 | — | — | 0.019 | 0.005 |
| BTC-only, LightGBM | — | — | −1.29 | — | — | 0.000 | 0.000 |

The gross numbers look tradeable; the net numbers do not survive the
multiple-testing correction. At N = 50 the probability these net Sharpes are
false positives is ~93–96%. **DSR fails. No model passes the harness bar
(AUC > 0.53 *and* DSR > 0).**

## The 15m cell, dissected (the only above-bar result)

1. **It is mean reversion, not a model edge.** The REV1 rule alone scores
   0.540 / 0.530 (A/B). LightGBM adds ~0.02 AUC on top of the rule.
2. **It does not beat the majority class.** Pooled hit 0.578 vs base 0.581.
   The ranking works; the 0.5-threshold decision does not.
3. **It loses money at a 1-bar hold, at every confidence level**
   (split A test, n = 7,670,400; LightGBM):

   | Conf. decile | Hit | Mean gross %/trade | Mean net %/trade |
   |---|---|---|---|
   | D1 (least confident) | 0.507 | −0.000 | −0.150 |
   | D5 | 0.563 | +0.001 | −0.149 |
   | D8 | 0.607 | +0.014 | −0.136 |
   | D9 | 0.629 | +0.017 | −0.133 |
   | D10 (most confident) | **0.702** | **+0.068** | **−0.083** |

   Hit rises monotonically with confidence (0.51 → 0.70), so the ranking is
   real — but gross edge per 1-bar trade tops out at +0.068%, against a 0.15%
   fee. LogReg's top decile is the same story (hit 0.630, net −0.104%).
   The 1h LightGBM top decile at a 1-bar hold: hit 0.603, net −0.036%.
4. The 24h-hold version of the 15m signal nets +0.074%/trade on average
   (top decile +0.162%, hit 0.702) — but those are overlapping holds, and
   the clean daily DSR test on the same 24h-hold design fails (above).
   The per-trade 24h-hold mean overstates what a portfolio earns; DSR is
   the honest accounting.

## Per-coin heterogeneity — the "stars" are base-rate artefacts

Per-coin LogReg, split A, n ≥ 100. Median per-coin 15m y1 AUC is 0.536
(mean 0.542); ex-strict-artefact median 0.535, mean 0.540.

| Cell | n coins | AUC > 0.53 | AUC > 0.55 | hit > 0.60 |
|---|---|---|---|---|
| 15m y1 | 200 | 137 | 43 | 53 |
| 15m y24h | 200 | 26 | 9 | 2 |
| 1h y1 | 200 | 98 | 20 | 9 |
| 1h y24h | 200 | 39 | 9 | 1 |
| 4h y1 | 200 | 45 | 8 | 1 |
| 4h y24h | 200 | 88 | 31 | 2 |
| 12h y1 | 200 | 59 | 16 | 1 |
| 12h y24h | 200 | 80 | 29 | 1 |
| 1d y1 | 200 | 46 | 12 | 1 |
| 3d y1 | 200 | 95 | 62 | 12 |

Top per-coin cells (split A) — note the base rate column every time:

| Cell | Coin | AUC | Hit | Base | n |
|---|---|---|---|---|---|
| 15m y1 | **BTTC** | 0.876 | 0.827 | **0.831** | 38,352 |
| 15m y1 | RAD | 0.627 | 0.708 | 0.710 | 38,352 |
| 15m y1 | GTC | 0.621 | 0.675 | 0.679 | 38,352 |
| 15m y1 | GLMR | 0.598 | 0.655 | 0.661 | 38,352 |
| 15m y1 | DGB | 0.594 | 0.639 | 0.641 | 38,352 |
| 1h y1 | BTTC | 0.814 | 0.817 | 0.819 | 9,581 |
| 1h y1 | RAD | 0.576 | 0.655 | 0.662 | 9,581 |
| 4h y1 | BTTC | 0.756 | 0.797 | 0.794 | 2,388 |
| 4h y1 | NEXO | 0.601 | 0.581 | 0.554 | 2,388 |
| 3d y1 | 1000SATS | 0.661 | 0.637 | 0.573 | 124 |
| 3d y1 | GAS | 0.661 | 0.613 | 0.524 | 124 |
| 3d y1 | BTC | 0.625 | 0.565 | 0.532 | 124 |

(Full per-coin hit/base/n for every coin × TF × target is in
`blank-slate-ml.json` → `per_coin`.)

**BTTC forensics.** The 0.876 is a tick-grid artefact, not an edge:
183 distinct closes in 96,000 15m bars; 56.4% of all 15m returns are
exactly zero; price bled down over the window. A model that predicts
"down" almost always on a coin that goes down almost always is not a
signal. The 3d "stars" (1000SATS 0.661, GAS 0.661, BTC 0.625) sit on
n = 124 test bars per coin — noise, confirmed by the pooled 3d collapse
on split B (0.489).

**Majors (per-coin LogReg, split A):**

| Coin | 15m y1 | 1h y1 | 1h y24h | 4h y1 | 4h y24h | 12h y1 | 1d y1 | 3d y1 |
|---|---|---|---|---|---|---|---|---|
| BTC | 0.539 | 0.525 | 0.485 | 0.511 | 0.491 | 0.482 | 0.461 | 0.625 (n=124) |
| ETH | 0.544 | 0.518 | 0.487 | 0.513 | 0.533 | 0.538 | 0.558 | 0.507 |
| BNB | 0.530 | 0.517 | 0.532 | 0.515 | 0.564 | 0.517 | 0.487 | 0.595 (n=124) |

No major clears the bar on any timeframe with adequate n. BTC's 24h direction
is *below* 0.5 at 1h/4h/12h/1d — mildly anti-predictive, i.e. noise around
chance, not an inverse trade.

## Tick-grid sensitivity — what excluding artefact coins does

Artefact rules (pre-defined, same as the book's informed H3):
strict = distinct 15m closes < 1,000; broad = strict **or** >10% zero 15m returns.

- **Strict set (2 coins): BTTC (183 distinct closes, 56.4% zero returns),
  NEXO (978, 14.4%).** Clean refit excluding just those two, split A:
  15m y1 LightGBM **0.557** (vs 0.562 all-coins), LogReg 0.539 (vs 0.541);
  1h y1 LightGBM 0.533 (vs 0.539), LogReg 0.535 (vs 0.536). The 15m effect
  is **not** a BTTC artefact — it barely moves.
- **Broad set (80 coins — 40% of the universe):** the >10% zero-return leg
  sweeps in most low-price coins (SHIB, PEPE, TRX, THETA, RUNE, AR, FLOW,
  …). Clean refit excluding all 80, split A: 15m y1 LightGBM **0.537**,
  LogReg 0.531; 1h y1 LightGBM 0.527, LogReg 0.530. So the 15m mean
  reversion is real on the clean universe too, but materially weaker once
  the stale-quote coins are out — and it still loses money at a 1-bar hold
  in every variant. The broad rule is arguably over-aggressive (it removes
  40% of coins, including liquid ones like TRX); the honest reading is the
  strict one — the effect survives BTTC/NEXO removal — plus the gradient:
  the weaker the tick grid, the weaker the signal.
- 15m y24h barely moves under either exclusion (0.513 → 0.511 strict →
  0.510 broad, LightGBM): the 24h target was chance to begin with.

Full sensitivity table (split A, clean refits) is in `blank-slate-ml.json` →
`sensitivity_excl_artefact`; per-coin 15m artefact stats (distinct closes,
zero-return share, first/last bar) are in `tick_grid`.

## Coverage, feasibility, subsampling

- **All 200 coins** present at every timeframe (minimum 300 bars; every coin
  has the full 1,000 days). Missing list is empty.
- **15m subsample (documented):** pooled *train* used every 4th row
  (2,866,800 of ~11.47M train rows); test used all 7,670,400 rows. No other
  subsampling anywhere. 1h pooled train 2,864,400 / test 1,916,200; 4h
  713,800 / 477,600; 12h 235,800 / 158,000; 1d 116,400 / 78,000; 3d 36,600 /
  24,800.
- **Runtime:** 2,391 s total on ~1.5 shared CPUs / ~6 GB (1h 646 s, 4h 147 s,
  1d 67 s, 12h 82 s, 3d 50 s, 15m 771 s, sensitivity ~500 s, DSR ~30 s).
  No timeframe was infeasible. Python venv (sklearn 1.9.1, LightGBM 4.7.0,
  XGBoost 3.4.1, pandas 3.1.1) in `ml/venv/` — the system Python had none of
  these installed; first install attempt failed on /tmp space (tmpfs 512 MB),
  fixed by pointing TMPDIR/PIP_CACHE_DIR into the workspace.
- Data quirks handled: µs timestamps from Jan 2025 normalised (÷1000 when
  ≥1e14); duplicate open_time rows deduped; window filtered to
  2024-03-03–2026-11-27.

## Caveats (read before quoting any number)

1. **Bootstrap CIs overstate precision.** They resample rows; rows overlap in
   calendar time and coins correlate, so the effective sample is ~399 test
   days, not millions of rows. Split-B replication is the honest check — and
   on B, only the 15m cell stays above 0.53.
2. **Per-coin splits are proportional, not calendar-aligned:** each coin's
   test window is its own last 40%, so coins listed later have later test
   windows. On this full-coverage universe every coin shares the same
   2024-03-03 start, so the windows are in fact calendar-aligned here —
   unlike the book's mixed-coverage set. The pooled test therefore covers
   one shared calendar period.
3. **Main-table "net" for `y1`** is a 24h hold of a 1-bar signal (overlapping
   holds), not a 1-bar trade. The 1-bar trade economics are the decile
   tables only.
4. **Correction to the JSON:** the first version of `above_bar` contained
   `expected_gt_0.53_under_null_approx = n_cells × 0.5`, which wrongly assumes
   P(AUC > 0.53 | null) = 0.5. That field has been nulled and annotated in the
   JSON (same correction the book's worker made); counts above 0.53 must be
   judged against the pooled AUC, split-B replication and hit-vs-base, as
   done in this report.
5. 3d "y24h" is a 3-day return. 1d "y24h" ≡ "y1".
6. **Per-coin 15m AUCs are more precisely estimated here than in the book**
   (every coin has ~38,400 test rows), so the count of coins above 0.53
   (137 vs the book's 100) is higher — that is the same 15m signal measured
   on a longer shared window, not a new edge. The pooled AUC and the
   fee/DSR tests are the verdict, and they agree with the book.

## Comparison vs the book's mixed-coverage 200 (blank-slate)

| | Book (mixed coverage, 21.55M bars) | Full-window (200 full-coverage, ~25.9M bars) |
|---|---|---|
| Pooled AUC range | 0.51–0.54 | 0.50–0.56 |
| 15m y1 LightGBM A / B | 0.554 / 0.538 | 0.562 / 0.539 |
| 15m y1 LogReg A / B | 0.536 / 0.529 | 0.541 / 0.530 |
| 1h y1 LightGBM A / B | 0.536 / 0.529 | 0.539 / 0.527 |
| 1h y1 XGBoost A | 0.536 | 0.541 |
| 4h y24h LogReg A / B | 0.533 / 0.518 | 0.536 / 0.513 |
| 3d LogReg A / B | 0.541 / 0.491 | 0.538 / 0.489 |
| 15m top-decile net (1-bar) | −0.094%/trade (hit 0.677) | −0.083%/trade (hit 0.702) |
| DSR net N=50 LogReg / LGBM | 0.088 / 0.080 | 0.068 / 0.043 |
| BTTC 15m y1 AUC | 0.876 (183 closes) | 0.876 (183 closes) |
| Per-coin 15m y1 > 0.53 | 100/200 | 137/200 |

**Does the null hold on full-window coins only? Yes — and slightly more
cleanly.** Every number moves in the same direction the book found, by a
few thousandths of AUC: the 15m cell is a touch stronger (0.562 vs 0.554),
the DSR a touch weaker (0.068/0.043 vs 0.088/0.080), the per-coin counts
higher because every coin now has the full window. Nothing flips. The one
real fact — 15m mean reversion, too small to pay fees — is, if anything,
better measured here, and it still loses money in every confidence decile
at a 1-bar hold. Full coverage did not rescue direction prediction; it
confirmed the null with more data per coin.

## Files

- `blank-slate-ml.json` — full results: pooled per TF/target/split/model
  (AUC, CI, hit, base, n, net, top features), per-coin table for all 200
  coins × 6 TFs × 2 targets, DSR, above-bar counts, majors, missing list
  (empty), tick-grid stats, confidence-decile tables, artefact-exclusion
  sensitivity refits.
- `blank-slate-ml.md` — this report.
- `blank_slate_ml.py` — main run (seed 42).
- `dsr_1h_LOGREG_POOL.npz`, `dsr_1h_LGBM_POOL.npz` — 1h split-A pooled
  predictions for the DSR.
- `run.log` — run log.
- `venv/` — Python venv used (sklearn 1.9.1, LightGBM 4.7.0, XGBoost 3.4.1).

## Bottom line for the book

Price/volume-only direction prediction on 200 full-coverage coins over
1000 days is a coin flip at every horizon that matters, with one narrow,
honest exception: 15-minute mean reversion is real and stable (pooled AUC
~0.54–0.56, rule-only ~0.53–0.54, replicates on a fresh calendar split) —
and it still loses money after 0.15% fees, even when you only trade the
most confident decile. The high-AUC per-coin outliers are what a dying
low-tick coin looks like to a classifier, not edges. Full coverage changed
nothing about the verdict; it only measured the same null with more bars
per coin.
