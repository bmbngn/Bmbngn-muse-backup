# Can we predict a coin going ballistic? — ML test

Date: 2026-11-28. Script: `ballistic-ml.py` (+ `ballistic-verify.py`,
label checks + coin-cluster bootstrap). Results:
`ballistic-ml-results.json`. Model: logistic regression + XGBoost,
seed 42, Gate venv python. Free only, no keys, no spending.

## Verdict up front

**No — not in the sense that matters. Forward prediction is a coin flip.**
A model trained on data up to mid-2025 and tested after scores AUC
0.44–0.51 on the primary event (chance is 0.50) and its precision equals
the base rate: it finds nothing. Leave-coins-out looks better
(AUC 0.65–0.69), but that signal does not transfer forward in time — it is
a within-regime separation, not a coin-level rule you can trade on.
The folk setup behind the question is also backwards in the data:
ballistic moves are preceded by *elevated* volume and prices already
lifting off their lows, not by volatility compression and volume dry-up.

## Universe (37 coins after a decided exclusion)

- **List A — widely-known / strongly manipulated (17 in test):** MOVE, IP,
  RIVER, PIPPIN, WLFI, TRUMP, MELANIA, ASTER (contested), XPL, HYPE
  (venue-level only), PUMP, TRX, TAO (weak), TST, BROCCOLI714, MUBARAK
  (ticker caveat), GPS.
- **List B — strange pump, measured (20):** ZEC, FIL, AR, ICP, QNT, STX,
  ARB, AXS, BAT, CFX, DCR, ENJ, LPT, NMR, SYN, WLD, ZK, DUSK, ETHFI, KAS.
- **EXCLUDED — LIBRA, YZY, CAR (decided before modelling).** Their defining
  pumps (Feb 2025 LIBRA/CAR, Aug 2025 YZY) are outside all free reachable
  history (GeckoTerminal 15m only reaches ~180 days back, CoinGecko 1h
  only ~365 days). Their data is post-crash only, with zero ballistic
  events in-window; keeping them would only contaminate the test.
- Source detail per coin: `ballistic-universe-2026-11-28.md`.

## Data coverage

- 15m Binance klines, daily closes = last 15m close of each UTC day,
  Sep 2024 – 27 Nov 2026. 22,693 usable rows after requiring 90 days of
  history for features and a full forward window for labels.
- **5 coins are Binance FUTURES series (no spot exists):** MELANIA, KAS,
  RIVER, PIPPIN, IP. The rest are spot. Closes used as-is.
- **IP ends 2026-06-28** (perp went dead after the rename; no post-rename
  continuation exists on Binance/Gate).
- **HYPE contributes 0 rows:** only 65 days on disk (spot listed Sep 2026),
  shorter than the 90-day feature window. Effectively 36 coins in the test.
- STX / CFX / NMR end 2026-11-25, two days short of the rest. Minor.
- Timestamps normalised (ms Sep–Dec 2024, microseconds Jan 2025+; ÷1000
  when ≥1e14). Full manifest: `ballistic-coverage-2026-11-28.md`.

## Fixed event definition (set before modelling, unchanged)

- **Primary:** close rises ≥50% within the next 7 days — label 1 if the
  max close over days t+1..t+7 is ≥1.5× today's close.
- **Secondary:** close rises ≥100% within the next 30 days — max close
  over t+1..t+30 ≥2× today's close.
- Base rates (full sample): primary **2.29%** (519/22,693 rows),
  secondary **4.41%** (1,001/22,693). Majority-class accuracy:
  97.7% / 95.6% — the "always say no" baseline, which any model must
  beat in precision, not accuracy.
- Rows overstate the evidence: one ballistic move labels up to 7 (or 30)
  rows. Distinct episodes: **115 primary, 100 secondary**
  (most: PIPPIN 14, ZEC 10, BROCCOLI714/SYN 8). Events also cluster in
  time (Oct 2025 crash-rebound window; Aug–Oct 2026), so effective N is
  far smaller than 22,693 rows.
- Per-list base rates, primary: A 2.78% (226/8,120), B 2.01% (293/14,573);
  secondary: A 4.14%, B 4.56%. Being a "manipulated" coin barely raises
  the per-day ballistic rate in this universe — and List B was selected
  *because* its coins had events, so these rates are far above the
  general coin population. The honest comparison is model vs base rate
  *within* this universe.

## Features (point-in-time only, no lookahead)

Daily frequency, one row per coin per day: volatility compression
(7d range / 90d range), volume dry-up (7d mean volume / 90d mean),
distance from 90d high and 90d low, 7d and 30d momentum, days since
listing, list membership (A/B). All windows end at day t.

## Method note — a label bug found and fixed

The first run reported AUC 0.92–0.97. That was a bug, not a discovery:
the forward max was built as `shift(-1).rolling(7).max()`, which in
pandas takes the max over days t−5..t+1 — six *past* closes inside the
"future" window. After a crash, a past close easily exceeds 1.5× today's
close, so the label fired on crashes and the features "predicted" the
past. Fixed to `shift(-k).rolling(k).max()` (= max over t+1..t+k) and
verified by spot check: ZEC rows 24–28 Sep 2025 are labelled 1 ahead of
its +182% run; FIL rows 11–16 Oct 2025, right after the crash with no
rebound yet, are labelled 0; FIL 31 Oct 2025 is labelled 1 ahead of its
+124% run. **All numbers below are from the corrected labels.**

## Evaluation

Two pre-specified evaluations, threshold fixed *before* looking at test
results: the threshold giving a 10% predicted-positive rate on train.

1. **Time split** — train ≤ 2025-06-30, test after; train rows whose
   label window overlaps the test start purged (7d primary / 30d
   secondary). Train is thin and lopsided, as expected: primary train
   4,968 rows, only 62 positives (base 1.25%); test 17,508 rows,
   454 positives (base 2.59%). 7 test coins never appear in train at
   all (ASTER, RIVER, WLFI, XPL, PUMP, MUBARAK, BROCCOLI714 — all
   launched after Jun 2025). **This is the evaluation that carries the
   verdict**, because the use case is predicting *future* ballistic moves.
2. **Leave-coins-out** — 5-fold GroupKFold over coins, pooled
   out-of-fold predictions. Coins are held out, but time is shared
   across folds, so market-wide regimes leak across the split.

## Results — primary (+50% in 7 days)

| Evaluation | Model | AUC | Precision | Recall | Base rate |
|---|---|---|---|---|---|
| Time split | LogReg | **0.435** | 2.2% | 32.2% | 2.59% |
| Time split | XGBoost | **0.506** | 2.8% | 16.3% | 2.59% |
| Leave-coins-out | LogReg | 0.654 | 7.3% | 32.0% | 2.29% |
| Leave-coins-out | XGBoost | 0.686 | 7.9% | 34.7% | 2.29% |

- Time split: both models at or below chance, precision ≈ base rate
  (no lift). Per-list time-split AUCs: A 0.41 (LogReg) / 0.56 (XGB),
  B 0.46 / 0.45 — no list is predictable forward.
- Leave-coins-out: above chance, precision ~3× base rate at the fixed
  threshold, recall ~1/3. XGB LCO AUC 0.686, coin-cluster bootstrap
  (resampling coins, 500 reps) 95% CI [0.636, 0.735] — the within-period
  separation is real, not noise. Per-list LCO AUC (XGB): A 0.627, B 0.723.
- But it does not transfer: the same features that separate event-days
  from non-event-days *within* a period fail completely on the *next*
  period. The LCO signal rides on market-wide conditions shared across
  coins at the same time (the Oct 2025 rebound window, the Aug–Oct 2026
  window) — "the market is rebounding" is not a rule for picking the
  next coin.

## Results — secondary (+100% in 30 days)

| Evaluation | Model | AUC | Precision | Recall | Base rate |
|---|---|---|---|---|---|
| Time split | LogReg | **0.474** | 5.0% | 82.5% | 5.09% |
| Time split | XGBoost | **0.430** | 4.5% | 29.6% | 5.09% |
| Leave-coins-out | LogReg | 0.531 | 7.8% | 17.7% | 4.41% |
| Leave-coins-out | XGBoost | 0.621 | 9.0% | 20.4% | 4.41% |

Same pattern, weaker: forward AUC below chance, precision = base rate.
Per-list time-split AUCs (XGB): A 0.507, B 0.399. (LogReg's 82.5%
recall on the time split is an artefact: the train-set threshold fired
on 84% of test rows after the distribution shifted — precision still
exactly the base rate.)

## Best single feature (univariate AUC, full sample)

Primary: distance from 90d low **0.641**, volume dry-up **0.634**,
30d return 0.602, 7d return 0.583, list A 0.540, distance from 90d high
0.529, **volatility compression 0.523**, days since listing 0.508.
Secondary: volume dry-up 0.572, distance from 90d low 0.565,
7d return 0.562, 30d return 0.557, days since listing 0.534,
distance from 90d high 0.521, volatility compression 0.515,
list A 0.488.

Two readings that matter:

- **The quiet-before-the-storm hypothesis is backwards.** Volatility
  compression is chance (0.52). Volume "dry-up" separates events at
  0.63 — but in the *opposite* direction: ballistic moves follow
  *elevated* recent volume vs the 90d mean, not dry volume. And events
  follow prices sitting *above* their 90d lows (0.64), i.e. already
  lifting off the bottom, with positive recent momentum. The features
  mostly mark a move already underway / a market rebounding, not a
  coiled spring.
- **List membership is not a predictor.** List A vs B alone: AUC 0.54
  primary, 0.49 secondary. Knowing a coin is "manipulated" tells you
  almost nothing about whether *it* goes ballistic *next*.

## Caveats

- (a) Outcome-selected universe: List B replacements were picked
  *because* they had ballistic events in-window, so base rates here
  (2.3% / 4.4% per day) are far above the general coin population.
  Model-vs-base-rate comparisons are valid only within this universe,
  and leave-coins-out is the key test of generalisation across coins —
  which is why its failure to transfer forward in time is the verdict.
- (b) IP ends Jun 2026; HYPE has ~2 months and contributes 0 rows.
- (c) 5 coins are futures series (MELANIA, KAS, RIVER, PIPPIN, IP),
  the rest spot.
- (d) LIBRA / YZY / CAR excluded — defining pumps outside all free
  reachable history, zero in-window events (see Universe).
- Effective sample is ~115 / ~100 distinct episodes, clustered in two
  time windows; row-level AUCs flatter the evidence.
- The label is "max close over the next N days" — even a perfect
  classifier would not hand you a trade: you would still have to buy
  the signal-day close and exit near the top of the move.

## Verdict

**Predicting a coin going ballistic is a coin flip too — same as
direction.** The forward test (train to mid-2025, test after) gives
AUC 0.43–0.51 and precision equal to the base rate on both horizons
and both lists. The only above-chance number in the whole test is
leave-coins-out (AUC 0.65–0.69, precision ~3× base rate), and it does
not survive the one step that matters: carrying it forward in time.
What it captures is regime, not coin selection — beaten-down coins
bouncing together in market-wide rebound windows. There is no
actionable rule here, and no follow-up is warranted on price/volume
features alone.
