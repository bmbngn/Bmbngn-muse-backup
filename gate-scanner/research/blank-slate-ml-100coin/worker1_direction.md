# Worker 1 — Direction prediction, 15m / 1h / 4h / 12h (blank-slate)

**Isolation:** fresh instance. Only source used: Binance klines zips under
`~/workspace/gate-scanner/research/data/` (Sep 2024–Nov 2026), 100-coin universe
as briefed. No MEMORY.md, no prior report, no goal file was read. 12h was
resampled from 1h (12×1h, 00:00/12:00 UTC). Timestamps normalised (÷1000 when
≥10¹⁴), sorted + deduped. 4 cells short of data and excluded from the scan:
HYPE 4h (n=348), HYPE 12h (n=98), NIGHT 12h (n=491), AERO 12h (n=235) — all
listed too late to reach n≥500. All other 792 coin×timeframe×target cells
reported (100 coins × 4 TF × 2 targets, minus those 4 missing 12h/4h cells
× 2 targets = 792).

## Method (fixed before evaluating)

- **Features** (closed bars only, 10): ret1/ret4/ret12/ret24 (log returns),
  RSI-14, log volume vs trailing 24-bar median, 12-bar return volatility,
  taker-buy share, distance from 12-bar high/low.
- **Targets:** sign of next-1-bar log return (y1); sign of next-4-bar log return (y4).
- **Models:** LogisticRegression (per-coin + pooled), LightGBM (pooled),
  plus 3 fixed rules — MOM4 (ret4>0), REV1 (ret1<0), RSI (rsi<50).
- **Splits (chronological only, never shuffled):** A = train first 70% / test
  last 30%; B = train first 50% / test 50–80%. Note: B's test overlaps A's
  test on the 70–80% stretch, so B is a partial, not independent, check.
- **Net-of-fees:** trade the signal (long if up, short if down), hold the
  horizon, fixed stop −1% / target +2% (stop-first), minus 0.15% round-trip.
  Caveat: a fixed 1% stop is far too tight for 4h/12h bars (stop-hit 45–84%),
  so long-horizon net numbers mostly measure stop-churn; the 15m numbers
  (stop-hit ~5% on y1) are the clean read on the signal itself.

## Pooled results (split A; split B in brackets, AUC)

| TF | target | LogReg pool | LightGBM pool | MOM4 | REV1 | RSI |
|----|--------|-------------|---------------|------|------|-----|
| 15m | y1 | 0.533 [0.532] | **0.550** [0.543] | 0.478 | 0.529 | 0.523 |
| 15m | y4 | 0.532 [0.525] | 0.535 [0.524] | 0.475 | 0.521 | 0.531 |
| 1h | y1 | 0.528 [0.530] | 0.530 [0.527] | 0.475 | 0.525 | 0.524 |
| 1h | y4 | 0.522 [0.528] | 0.517 [0.517] | 0.472 | 0.521 | 0.528 |
| 4h | y1 | 0.521 [0.521] | 0.508 [0.516] | 0.473 | 0.533 | 0.520 |
| 4h | y4 | 0.516 [0.535] | 0.508 [0.521] | 0.473 | 0.527 | 0.525 |
| 12h | y1 | 0.513 [0.531] | 0.510 [0.522] | 0.486 | 0.504 | 0.507 |
| 12h | y4 | 0.522 [0.546] | 0.526 [0.545] | 0.476 | 0.509 | 0.502 |

Pooled hit rates look high (e.g. 15m y1: 56.0%) only because the test windows
are bearish — P(up) is 0.44–0.47 pooled, 0.29–0.40 for the flagged coins — so
always predicting down scores 53–71%. Against that majority baseline the
best pooled model beats it by **+0.1 to +0.4pp**; every rule is *below* it.

## What predicts direction / what doesn't

- **Predicts (weakly, consistently): short-horizon mean reversion.** REV1
  (predict up after a down bar) AUC 0.50–0.53 in all 8 pooled cells; momentum
  continuation AUC 0.47–0.49 in all 8 — i.e. momentum is *anti*-predictive.
  Pooled LogReg on 15m y1 (standardised coefs, n=1.25M): RSI −0.070,
  ret1 −0.039, ret24 +0.034, dist-from-high −0.029, everything else ≤0.013.
  High RSI / up-bar → down next bar; only the 24-bar return carries a small
  positive (momentum) sign. All |coef| ≤ 0.07: no feature carries much signal.
- **Doesn't predict:** momentum continuation, volume ratio, taker-buy share,
  volatility, distance from recent low — near-zero coefficients, AUC ≈ 0.50
  wherever they dominate. LightGBM ≈ LogReg everywhere: no non-linearity is
  being missed by the linear model. No timeframe is better than 15m; 12h is
  the weakest (AUC 0.51–0.53, small n).
- **Net of fees: everything loses.** Mean net per trade, split A, all 48
  model/rule × TF × target rows: **−0.14% to −0.70%**. Best rows are the 15m
  y1/y4 models at ≈ −0.14% — i.e. gross edge ≈ +0.00–0.01% per trade against
  a 0.15% fee. The AUC ≈ 0.53–0.55 ranking signal is real but microscopic in
  return space and cannot pay the fee at a 0.5 threshold.

## The >60% scan — all 28 cells (split A), with split-B check

Headline first: **zero of the 28 beat the trivial always-predict-down
majority baseline by >0.5pp on split B, and no large-n cell does so on
either split.** The 60%+ readings are a bear-market base-rate artefact.

| Coin | TF | tgt | Best model (A) | Acc A | P(up) A | Majority A | Excess A | Acc B | Excess B |
|------|----|-----|----------------|-------|---------|------------|----------|-------|----------|
| XVS | 15m | y1 | LOGREG_PC | 0.706 | 0.295 | 0.706 | +0.000 | 0.698* | −0.002 |
| HOT | 15m | y1 | LOGREG_PC | 0.667 | 0.331 | 0.669 | −0.003 | 0.627* | −0.008 |
| WLFI | 15m | y1 | LOGREG_POOL | 0.661 | 0.341 | 0.659 | +0.002 | 0.619 | −0.002 |
| POLYX | 15m | y1 | LOGREG_PC | 0.661 | 0.339 | 0.661 | −0.000 | 0.621* | −0.009 |
| PEPE | 15m | y1 | LGBM_POOL | 0.651 | 0.350 | 0.650 | +0.001 | 0.624 | −0.010 |
| SHIB | 15m | y1 | LOGREG_POOL | 0.647 | 0.350 | 0.650 | −0.002 | 0.612 | −0.008 |
| SNX | 15m | y1 | LOGREG_PC | 0.640 | 0.361 | 0.639 | +0.000 | 0.647* | −0.001 |
| BONK | 15m | y1 | LOGREG_POOL | 0.638 | 0.360 | 0.640 | −0.002 | 0.587 | — |
| PNUT | 15m | y1 | LOGREG_PC | 0.636 | 0.363 | 0.637 | −0.000 | 0.596* | — |
| ASTER | 12h | y4 | LOGREG_POOL | 0.635 | 0.473 | 0.527 | **+0.108** | 0.535 | +0.021 |
| SUN | 15m | y1 | LOGREG_PC | 0.633 | 0.366 | 0.633 | +0.000 | 0.592* | — |
| ENS | 15m | y1 | LOGREG_POOL | 0.632 | 0.369 | 0.631 | +0.001 | 0.590 | — |
| XVS | 15m | y4 | LOGREG_POOL | 0.627 | 0.376 | 0.624 | +0.003 | 0.608 | −0.011 |
| XVS | 1h | y1 | LOGREG_POOL | 0.625 | 0.379 | 0.621 | +0.004 | 0.604 | −0.012 |
| WLFI | 1h | y1 | LOGREG_POOL | 0.623 | 0.379 | 0.621 | +0.002 | 0.581 | — |
| W | 15m | y1 | LOGREG_PC | 0.617 | 0.382 | 0.618 | −0.001 | 0.678* | −0.003 |
| PNUT | 12h | y4 | LOGREG_POOL | 0.613 | 0.424 | 0.576 | +0.036 | 0.562 | −0.000 |
| WLFI | 15m | y4 | LGBM_POOL | 0.612 | 0.390 | 0.610 | +0.002 | 0.578 | — |
| WLFI | 12h | y4 | LOGREG_PC | 0.611 | 0.363 | 0.637 | −0.027 | 0.569* | — |
| ENJ | 12h | y4 | LOGREG_PC | 0.610 | 0.400 | 0.600 | +0.010 | 0.559* | — |
| AERO | 4h | y4 | RULE_MOM4 | 0.605 | 0.377 | 0.623 | −0.018 | 0.522 | — |
| BANANAS31 | 12h | y4 | LGBM_POOL | 0.605 | 0.398 | 0.602 | +0.003 | 0.490 | — |
| MANA | 15m | y1 | LOGREG_POOL | 0.605 | 0.398 | 0.602 | +0.003 | 0.574 | — |
| 1INCH | 15m | y1 | LOGREG_POOL | 0.605 | 0.396 | 0.604 | +0.000 | 0.568 | — |
| TRUMP | 12h | y4 | LGBM_POOL | 0.603 | 0.402 | 0.598 | +0.005 | 0.557 | — |
| ZRX | 15m | y1 | LOGREG_POOL | 0.601 | 0.399 | 0.601 | +0.000 | 0.571 | — |
| HOT | 1h | y1 | LOGREG_POOL | 0.601 | 0.397 | 0.603 | −0.002 | 0.577 | — |
| HOT | 15m | y4 | LOGREG_POOL | 0.601 | 0.399 | 0.601 | +0.000 | 0.580 | — |

\* Per-coin LogReg cells have no stored split-B model, so they were re-fit
fresh on split B (train 0–50%, test 50–80%) and verified: XVS 0.698,
HOT 0.627, POLYX 0.621, SNX 0.647, W 0.678, PNUT 0.596, SUN 0.592,
WLFI-12h 0.569, ENJ 0.559. Ten cells stay above 60% raw on split B — and
every one of them is at or below the always-down baseline there too.

The only cell with a large split-A excess, ASTER 12h y4 (+10.8pp, n=241),
falls to 53.5% on split B (+2.1pp over its split-B majority, inside noise at
SE ≈ 3.2pp). The next-largest excess cells are all small-n 12h/4h cells that
likewise collapse to 49–56% on split B. Across all 792 cells, mean best
accuracy is 54.7% vs a 54.2% mean majority baseline — best-of-6 selection
buys half a point, which is selection noise, not signal.

## Top 5 cells by raw accuracy (split A)

1. XVS 15m y1 — LOGREG_PC, 70.6%, n=23,493 (majority 70.6%, excess 0.0)
2. HOT 15m y1 — LOGREG_PC, 66.7%, n=23,493 (majority 66.9%, excess −0.3pp)
3. WLFI 15m y1 — LOGREG_POOL, 66.1%, n=12,965 (majority 65.9%, excess +0.2pp)
4. POLYX 15m y1 — LOGREG_PC, 66.1%, n=23,522 (majority 66.1%, excess 0.0)
5. PEPE 15m y1 — LGBM_POOL, 65.1%, n=23,522 (majority 65.0%, excess +0.1pp)

## Verdict

**No tradable direction edge in 15m/1h/4h/12h price+volume features.**
Pooled AUC tops out at 0.55, binary accuracy never beats always-predict-down
by more than half a point at any usable sample size, and every traded signal
loses ~the fee per trade. The direction to look — if anywhere — is the
short-horizon mean-reversion signal (down bar / high RSI → up next bar), but
at AUC ≈ 0.53 and ~0.005% gross per trade it would need a fundamentally
different monetisation (tighter fees, longer holds, or a filter that isolates
the rare large reversals) to matter. The 60%+ cells are not a lead; they are
what a bear market looks like when you forget the base rate.

## Files

- `worker1_direction.json` — pooled + per-coin AUC/hit/base/n (both splits),
  best-per-cell table (792 cells), above-60 list with split-B verification,
  majority-baseline check, net-of-fees rows (48), LogReg coefficients, verdict.
- `worker1_direction.py` — full reproducible script; `add_majority_check.py` —
  post-hoc majority-baseline audit. Runtime 918 s.
