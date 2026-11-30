# Worker B3 — Strategy S3 design (FROZEN before backtest)

**Strategy:** ASTER 12h next-4 per-coin LogReg, forward trade test.
**Worker:** B3, informed 3-strategies trade tests (item 9b).
**Date frozen:** 2026-11-28. No rule changes after seeing the backtest.
**Status:** rules below are frozen. Any deviation in the code is a bug, not a revision.

## 0. What this tests, and the selection-bias warning (stated up front)

Part A (Q2/Q3, Worker A2) killed the 9-cell tail: it is fully explained by the
broad weak 3d signal plus small-n noise (expected 36.9 vs observed 32
both-split AUC ≥ 0.60 cells; 0 accuracy-excess cells on 12 genuinely held-out
validation coins). The 9-cell tail is deliberately NOT traded here.

The SOLE cell that survived every check in Part A is **ASTER 12h next-4
per-coin LogReg**:

| Split | Accuracy | n | Majority baseline | Excess | AUC |
|---|---|---|---|---|---|
| 50/50 | 64.9% | 402 | 53.7% | +11.2pp | 0.690 |
| 60/40 (primary) | 66.5% | 322 | 53.7% | +12.7pp | 0.670 |
| 70/30 (confirm) | 63.1% | 241 | 52.7% | +10.4pp | 0.636 |
| 80/20 | 68.3% | 161 | 57.1% | +11.2pp | 0.741 |
| Test halves (60/40) | 67.1% / 65.8% | 161 / 161 | — | +16.8pp / +8.7pp | 0.646 / 0.704 |

Source: `informed-ml-100coin/workerA2_tail_hetero.json` (`q1_table_100` ASTER
12h next-4 row; `q2_top_cell_subperiods` ASTER entry). P(up) in the test
windows is 0.463–0.473, so the majority baseline is always-down (52.7–53.7%).

**Selection-bias statement (binding): the CELL was selected on the full
window.** It was picked as the best of 1,156 coin×timeframe cells, and all
four splits share the same Jun–Nov 2026 test bars, so there is no genuinely
fresh window — the last-20% split is the closest thing and it holds. This
trade test is therefore the first out-of-sample-ish check of the cell, NOT a
clean holdout. A good result here does not prove the edge; a bad result kills
it. Nothing in this design is tuned to improve the result.

## 1. Universe, data, timeframe

- **Coin:** ASTER only. Single coin, single cell. No other coin, no other
  timeframe, no other horizon.
- **Data:** Binance klines in `~/workspace/gate-scanner/research/data/`,
  ASTER 1h files (`aster_klines1h/`), resampled to 12h exactly as A2 did —
  NOT the native `aster_klines12h/` files, so the bars are bit-identical to
  the bars A2 evaluated. Resample: group 1h bars by `floor("12h")`
  (00:00/12:00 UTC boundaries); open = first, high = max, low = min,
  close = last, volumes summed.
- **Coverage:** ASTER listed **2025-10-06** (first 1h bar 2025-10-06 12:00 UTC;
  first 12h bar 2025-10-06 12:00 UTC). Last 12h bar 2026-11-25 12:00 UTC.
  Total 831 12h bars, 803 valid feature rows (see §3). Listing start is not
  a gap. The window 1 Sep 2024 → 25 Nov 2026 is the nominal window; ASTER
  simply has no bars before 6 Oct 2025 and no trades before the warmup ends
  (§5).
- **Timestamp hygiene (as A2):** open_time ≥ 10¹⁴ → ÷1000 (µs→ms); sort by
  timestamp; dedupe on open time.
- **Timeframe:** 12h bars, closes at 00:00 and 12:00 UTC. Horizon = next 4
  bars = 48h.

## 2. Features — quoted EXACTLY from A2 (`feats_w1` in `workerA2_tail_hetero.py`)

No redefinition, no added features, no dropped features. The 10 features, in
column order, computed on the resampled 12h bars:

| # | Name | Definition (verbatim from `feats_w1`) |
|---|---|---|
| 0 | `ret1` | log(close[t]) − log(close[t−1]) |
| 1 | `ret4` | log(close[t]) − log(close[t−4]) |
| 2 | `ret12` | log(close[t]) − log(close[t−12]) |
| 3 | `ret24` | log(close[t]) − log(close[t−24]) |
| 4 | `rsi14` | RSI(14) via EWM alpha=1/14 on gains/losses of 1-bar log returns; **divided by 100** in X |
| 5 | `vol_ratio` | log(volume[t] / rolling-24 median volume) |
| 6 | `vola12` | rolling-12 std of ret1 |
| 7 | `taker_share` | clip(taker-buy-base-volume / volume, 0, 1) |
| 8 | `dist_high12` | close[t] / rolling-12 max high − 1 |
| 9 | `dist_low12` | close[t] / rolling-12 min low − 1 |

Feature code is copied verbatim from A2's `feats_w1` (including the EWM
`alpha=1/14, adjust=False` RSI, the `np.maximum(..., 1e-12)` guards, and the
`rsi/100.0` scaling). A row is **valid** iff no feature is NaN. Valid rows
begin at the 25th 12h bar (ret24 needs 24 lags): first valid bar
2025-10-18 12:00 UTC; 803 valid rows in total; last valid bar
2026-11-23 12:00 UTC.

**Target (training only):** `y4 = 1` iff log(close[t+4]) − log(close[t]) > 0,
i.e. the sign of the next-4-bar log return. A training row's label is known
only once bar t+4 has closed.

## 3. Model — exactly A2's specification

- **Model:** per-coin LogisticRegression, A2's `fit_lr`:
  `make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))`.
  No hyperparameter change, no class weighting, no threshold tuning.
- **Decision rule:** predict `p = P(up)`; **p > 0.5 → LONG, p ≤ 0.5 → SHORT**.
  (Exactly A2's `p > 0.5` prediction rule. No confidence threshold — every
  valid entry point trades, long or short.)
- **No other model is used.** Not the pooled LogReg (acc 55.0%/63.1%),
  not pooled LightGBM (51.9%/51.0%), not the RSI rule (61.5%/59.3%) — those
  are reported in A2's table for context only.

## 4. Entry, exit, concurrency

- **Entry:** at the close of 12h bar `i`, if and only if ALL hold:
  1. no position is currently open (max 1 concurrent — see §4.1);
  2. bar `i` has a valid feature row;
  3. a trained model exists (warmup passed, §5);
  4. the exit bar `i+4` exists in the data (else skip — no trade);
  5. equity ≥ $8.00 (kill-switch not fired, §7).
  Then predict with the current model and open the position at bar `i`'s
  close: long if p > 0.5, short otherwise.
- **Exit:** at the close of bar `i+4`, unconditionally. No stop, no target,
  no early exit, no trailing rule. Hold is exactly 4 bars (48h).
- **§4.1 — why positions never overlap:** a hold lasts 4 bars and max 1
  concurrent position is allowed, so entry decisions are only evaluated on
  bars where the strategy is flat. In practice entries fall on bars
  `i, i+4, i+8, …` from the first entry (one trade per 2 days at most).
  This differs from A2's evaluation, which scored a prediction at EVERY bar
  (overlapping windows); the live accuracy in §8 is therefore computed on
  the sparser, non-overlapping entry bars only, and the two accuracies are
  not directly comparable bar-for-bar — stated here so the comparison is
  read correctly.
- **Fill:** at the bar close, zero slippage (stated assumption, as in Part B).
  No partial fills, no rejected orders.

## 5. Walk-forward retraining and warmup (frozen schedule)

- **Training set at prediction bar `i`:** all valid rows `j` with
  `j + 4 ≤ i` — i.e. rows whose 4-bar label is fully known at bar `i`'s
  close. This is the same 4-bar purge gap A2 used between train and test
  (`split_idx` gap=4); no label may use a close after bar `i`. No other
  lookahead is permitted anywhere.
- **Expanding window:** the training set only grows; no rolling window, no
  forgetting, no down-weighting.
- **Retrain schedule (exact):** refit from scratch at the first entry
  decision on/after the 1st of each calendar month (00:00 UTC), plus the
  first-ever fit when the warmup is first satisfied. Within a month the
  model is frozen — new bars closing mid-month do NOT trigger a refit, even
  though their labels become known. (Rationale: monthly refits match Part
  B's S2 convention and keep compute trivial; the edge, if real, should not
  need daily refits.)
- **Warmup / minimum training size:** **200 labelled training rows**
  (20 rows per feature — the minimum for a 10-feature LogReg to be stable
  rather than noise-fitting). No trade before this is met.
- **First trade date (computed from data alone, before any backtest):**
  the 200th labelled row becomes available at bar index 227, close
  **2026-01-28 00:00 UTC**. That is the first entry decision. (For
  reference: 100 rows would give 2025-12-09, 150 rows 2026-01-03; 200 was
  chosen on the rows-per-feature argument above, not on any result.)
- **Consequence:** the tradable window is 28 Jan 2026 → 25 Nov 2026
  (~10 months, ≈150 entry opportunities). The whole tradable window lies
  inside the "second half" (Jul 2025 → Nov 2026) as defined for the other
  strategies — so for S3 the second-half segment starts at the untouched
  $10.00 (no trades before Jul 2025) and the full-window and second-half
  returns coincide. This is stated, not hidden.

## 6. Sizing, leverage, fees

- **Sizing: 2% of equity per trade.** Notional = 0.02 × equity at entry.
  Equity is the cash balance; the 98% not in the trade sits in cash.
- **Why 2% (justification from A2's measured edge):** the measured excess
  is large (+10.4 to +12.7pp over majority, AUC 0.64–0.74) — larger than
  any other surviving cell — which supports betting more than S2's 1%
  (S2's cells were small-edge, multi-concurrent noise candidates). But it
  is NOT larger than 2% because: (a) the cell was selected as the best of
  1,156 cells, so the true edge is almost certainly smaller than measured
  (selection bias / winner's curse); (b) there is no genuinely fresh
  window — all splits share Jun–Nov 2026 bars; (c) it is a single coin
  with ~13 months of history (n=803 valid bars), so one regime change ends
  the edge; (d) a 4-bar hold on a 12h coin can move violently — blank-slate
  S3's worst single trade was −125% of notional on an uncapped short, which
  at 2% sizing is −2.5% of equity on one trade: survivable, but the same
  trade at 10% sizing would be −12.5% of equity. 2% keeps any single trade
  to a few percent of equity while still letting a real +10pp edge show up
  in the final capital. A Kelly calculation on the measured edge would
  suggest more, but Kelly assumes the measured edge is true — here it is
  not established, so Kelly does not apply.
- **Leverage: 1x.** No leverage. Long/short are directional positions at
  1x (perp-equivalent); there is no liquidation risk from leverage. A short
  can still lose more than its notional in principle (unbounded upside
  move); at 2% sizing that risk is bounded in equity terms by the size.
- **Fees: 0.15% round-trip on notional per trade** (deducted as
  `0.0015 × notional` at exit, same convention as Part B). No other costs.
  Gross trade return (on notional): long `(exit−entry)/entry`;
  short `(entry−exit)/entry`, using simple returns on closes. Net trade
  return = gross − 0.0015. Equity change = notional × net return.
- **Win:** a trade with net return > 0 after fees.

## 7. Risk limits

- **Hard kill-switch: stop trading permanently if equity falls below
  $8.00.** Checked after every exit (equity only changes at exits). If
  fired, no new entries; remaining equity stays in cash to the end of the
  window. The open position, if any, still exits at its scheduled bar.
- **No other risk rule:** no stop-loss, no take-profit, no daily loss
  limit, no volatility filter, no regime filter. Adding any of these after
  seeing results would be tuning.
- **Max drawdown** is reported on the equity curve recorded after every
  12h bar's processing (exit settlements only move it), peak-to-trough.

## 8. Reporting (frozen before the backtest)

- Final capital, full window (1 Sep 2024 → 25 Nov 2026; effectively
  28 Jan 2026 → 25 Nov 2026 for trading) and second half
  (equity at first 12h close on/after 2025-07-01 00:00 UTC → final).
- Max drawdown, number of trades, win rate, mean net return/trade (on
  notional, after fees), best/worst trade, long/short split (trades, win
  rate, mean net).
- **Live walk-forward accuracy:** per entry, predicted direction vs actual
  sign of the next-4-bar log return — overall, and split by calendar half
  of the trade period (28 Jan–30 Jun 2026 vs 1 Jul–25 Nov 2026), plus the
  live AUC of the predicted probabilities. Compared against A2's in-sample
  cell numbers (§0 table): accuracy 63.1–68.3%, excess +10.4–12.7pp, AUC
  0.636–0.741, majority (always-down) baseline 52.7–57.1%. Also report the
  live majority baseline on the entry bars (share of entry bars whose
  next-4 return was down) and the live excess over it.
- Daily equity curve in the JSON (equity after each 12h bar close).
- **Controls (computed from the data, daily-close convention to match the
  headline controls):** buy at the first 1d close on/after 1 Sep 2024
  (BTC $57,301.86 — verified against the data), hold to the last 1d close
  on/before 25 Nov 2026 (bar opening 2026-11-25, close $60,458.01).
  - BTC buy-and-hold: $10 → $10 × 60458.01/57301.86.
  - Equal-weight 100 coins: $0.10 per coin, each bought at its own first 1d
    close on/after 1 Sep 2024 (late listers bought at listing; cash held
    meanwhile is not modelled — the $0.10 is deployed at listing), held to
    its last 1d close ≤ 25 Nov 2026. Second-half controls: the same
    positions valued at the first 1d close on/after 1 Jul 2025 → final
    (segment of the full-window position, as in Part B's table).
  - 1d bars are resampled from 1h exactly as A2 (`floor("D")`).
- **What is NOT traded:** the 9-cell tail (Part A killed it), any other
  coin, any other timeframe/horizon, any rule/model other than A2's
  `LOGREG_PC` for this cell.

## 9. Assumptions and limitations (frozen)

- Fill at close, zero slippage; 0.15% round-trip fee is the only cost.
  A real 12h-close fill on ASTER (a new, volatile listing) would carry
  slippage this test ignores.
- Shorting is assumed available at 1x with no borrow cost and no
  funding — a simplification; funding on ASTER is not modelled.
- The model is refit monthly, not per-trade; a stale mid-month model is a
  deliberate feature of the schedule, not an oversight.
- 803 valid bars is a small training set; the first model trains on 200
  rows covering Oct 2025–Jan 2026 only.
- This test cannot distinguish "ASTER 12h LogReg has a real edge" from
  "the luckiest of 1,156 cells stayed lucky for 10 more months" — that
  distinction needs genuinely post-25-Nov-2026 data, which does not exist
  yet. The honest read of any positive result is "survived one more
  window", not "proven".
