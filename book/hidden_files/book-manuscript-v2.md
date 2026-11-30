# What 25 Million Candles Taught Us

## A test of 100 candlestick patterns — shape alone, then with the textbooks' full checklists

---

# Introduction: the verdict first

This book tests 100 candlestick patterns — every pattern in the classic books — against 1,000 days of real crypto price data: 200 coins, 25,918,541 candles, six timeframes from 15 minutes to 3 days.

Each pattern gets the fairest test its believers could ask for. First we test the shape alone, exactly as the pattern is drawn. Then we test the shape **with the full checklist** — every condition the textbooks attach to that pattern, combined from every source that states one, each condition named for who set it. If Nison gave four conditions and Bulkowski added two more that do not contradict them, the test uses all six. Where two sources contradict each other, both sides are shown and tested separately. Nothing was left out to make a pattern look bad, and nothing was added to make one look good.

**The verdict: the checklists do not save the patterns.**

- Pooled across all timeframes, only **2 of 95** directional patterns improve by 2 percentage points or more when the full checklist is applied — and 7 get worse by that much. The other 72 sit within 2 points of the shape alone, 10 have too little data to judge, and 4 have zero qualifying cases under the full checklist.
- Only **16 patterns** beat the base rate (what you would get by guessing the more common direction) by 2 points or more, with enough cases to count.
- Waiting for a confirmation candle makes things worse, not better: **0 of 95** patterns improve by 2 points, **33 get worse**, and waiting throws away about 55% of all occurrences.
- Given the full checklist as extra information, machine-learning models do no better either: the median AUC moves from **0.521 to 0.525** — barely above a coin flip — and only **1 of 80** patterns improves by a meaningful amount.

Two patterns do improve with the checklist, and this book names them plainly: Deliberation (A16) and Bullish Separating Lines (B17). Read their chapters before you trade on them — both come with catches, and neither clears the bar this book sets for a recommendation. No pattern in this book is recommended as a trading edge.

That is the honest result of giving the believers everything they asked for: the shape, the checklist, the confirmation candle, and the machine-learning model. The patterns are still, overwhelmingly, a coin flip.

## How to read a chapter

Each chapter follows the same shape:

1. **A schematic** of the pattern, drawn from its definition, followed by a plain-language description that names who wrote it.
2. **The checklist** — every condition that must be met before the pattern counts, each labelled **Gate** (the textbook states it as required) or **Factor** (the textbook states it helps), and each grouped by who set it: "Conditions 1–4: Nison; conditions 5–6: Bulkowski", for example. If the sources contradict each other on a condition, the chapter says so and reports both versions.
3. **The table** — win rate without the checklist vs with the full checklist, pooled and per timeframe, for all 200 coins and for Bitcoin alone. Every cell shows three numbers: **win%** (how often the pattern's predicted direction came true over the next 4 bars), **base%** (how often that direction happens anyway, with no pattern at all), and **n** (how many cases). A win rate only means something if it beats the base rate — and only if n is big enough. **Any cell with n under 100 is not claimable**, and the chapter says so wherever it applies.
4. **Why traders believe it** — the psychology: what the shape would mean if it worked.
5. **Three real charts** — two examples where the checklist was met and the pattern worked, and one where a condition was broken and it failed. Every chart is a real occurrence from the data, verified at the exact candle, with coin, timeframe, date, and outcome stated. Where no winning example exists under the final checklist, the chapter says so instead of showing one.
6. **Caveats** — what the numbers do and do not prove.

A note on the pooled rows: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled figure is a summary, not six independent pieces of evidence. The per-timeframe rows are the evidence; the pooled row is the headline.

---

# Methods

## The data

- **200 coins** with 1,000 days of candles each, 1 March 2024 to 27 November 2026: **25,918,541 bars** in total.
- **Six timeframes:** 15 minutes, 1 hour, 4 hours, 12 hours, 1 day, 3 days. The 12-hour, 1-day and 3-day series are resampled from the 1-hour series.
- **Outcome:** for a pattern completing at candle *i*, did the close 4 bars later move in the pattern's predicted direction, compared with the completion close? Ties (exactly unchanged) are excluded from the win rate. The **base rate** is the unconditional probability of that direction over the same window and scope — the rate a pattern must beat to show any skill at all.
- **Scope:** every table shows the global result (all 200 coins) and the Bitcoin-only result, at each timeframe and pooled.

## What the earlier test did — and did not — include

An earlier version of this test used the shape alone plus a simple 5-bar trend check. It did not include volume confirmation, a confirmation candle, location at support or resistance, trend strength or duration, or any other textbook condition. The win rates from that test were description-only rates. This book closes that gap: the retest applies the full checklist, and the earlier numbers appear in every table as the WITHOUT column, so the reader can see exactly what the conditions add.

## The conditions contract

Before any retesting, the conditions for all 100 patterns were written down in a single contract, pattern by pattern, from Steve Nison's *Japanese Candlestick Charting Techniques*, Thomas Bulkowski's *Encyclopedia of Candlestick Charts* and thepatternsite.com, and the Groww candlestick list where it applies. The contract holds **725 conditions** (242 Gates, 483 Factors). Every condition names who set it. Conditions that cannot be tested from price and volume alone are listed as untested — 197 of them — never silently dropped. Where a condition needed support or resistance, the proxy was defined in writing first (for example, the pattern's extreme sitting within 2% of the lowest low or highest high of the prior 20 bars, or within a third of the prior 365-day range) and used consistently.

Four standard layers were applied only where the textbook states the underlying concept:

- **L1 — sustained trend:** the prior move holds over both 5 and 10 bars, with the 10-bar move at least half the median 10-bar move for that coin and timeframe.
- **L2 — volume:** the completion candle's volume is above the median of the prior 20 bars.
- **L3 — location:** for reversal patterns, the pattern's extreme sits within 2% of the 20-bar extreme (at support for bullish patterns, at resistance for bearish ones). Location does not apply to continuation patterns or to direction-free patterns.
- **L4 — confirmation candle:** the next candle closes in the pattern's direction beyond the completion close. This is tested **separately**, in the closing chapter, because it uses the candle after completion — folding it into a completion-based outcome would mechanically inflate the with-checklist win rate.

The **WITH** arm of every table is the shape plus **all** in-main checklist conditions combined — Nison's and Bulkowski's together, wherever they do not contradict. The **WITH-GATES** figure (reported as a note in each chapter) is the shape plus only the Gate conditions. Where the two sources contradict each other — 18 patterns carry a recorded contradiction — both sides are shown in the chapter and, where feasible, tested as separate variants.

Two corrections made during the work are recorded here so the reader can trust the numbers:

- **The dual-yearly fix.** Thirteen patterns carried both a yearly-low and a yearly-high condition. Applied together, both can hold only if the pattern spans a third of the yearly range, so the with-checklist sample collapsed to almost nothing. Those pairs are alternative regimes, not joint requirements: where both point the same way, the test accepts either; where the second points the opposite way, it became a separate variant arm. One pattern (C23) still has zero qualifying cases under its combined checklist, because its yearly condition alone leaves almost nothing — the chapter states that rather than dropping the condition.
- **Two old errors corrected.** An earlier pass used the wrong trend direction for two patterns (Rising Three Methods and Mat Hold); the corrected numbers supersede the old ones. And the 3-day series is anchored to the data window, not to calendar epochs, which changes the 3-day counts slightly from the earlier test.

## The machine-learning test

For each of the 95 directional patterns, three models (LightGBM, XGBoost, logistic regression) plus their soft-vote ensemble were trained to predict the same 4-bar outcome, under purged walk-forward validation: three expanding time folds, with the training data cut off 8 bars before each test window so no label can leak across the boundary. No shuffled cross-validation was used. Two feature sets were compared: **shape-only** (measurable shape quantities) vs **shape plus the final checklist** (one met/not-met flag per implementable condition, plus the underlying value where it exists — volume ratio, distance to support or resistance, trend strength, body ratios). The confirmation candle was excluded from the features, since it uses the next candle. Conditions untestable from price and volume cannot be features and are listed per pattern as excluded. The models output a direction probability, not a trade, so no fee adjustment is invented at this stage — a tradable edge would additionally have to clear fees and slippage, which no pattern here approaches.

## The charts

Every real chart shows 30 bars centred on the pattern, with the pattern band marked, the entry line at the completion close, and the next 4 bars highlighted. Each occurrence was re-verified with the exact detector and the final checklist at its exact index before drawing. Winners are occurrences that met the full checklist and moved in the predicted direction; losers are shape occurrences that broke at least one condition and moved against the pattern. Where a pattern's earlier charts no longer qualified under the final checklist, they were replaced with qualifying ones; where none exists, the chapter says so and shows only what exists.

## What would count as evidence

A pattern would be worth a reader's attention if it cleared three bars at once: a with-checklist win rate at least 5 points above the base rate, on at least 10,000 cases pooled, with the gates-only figure agreeing rather than contradicting it. No pattern in this book clears all three. The two that improve most with the checklist are discussed honestly in the closing chapter, with their catches attached.

---

## B01 — Bullish Engulfing

![B01 schematic](v2-charts/B01/schematic.png)

Two candles after a decline: a small bearish candle followed by a larger bullish candle whose real body completely engulfs the prior bearish body. The claim is that buyers have taken control in a single session: the second candle wipes out the whole of the first candle's body, so anyone who sold during the first candle is now losing money.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–2, 4–6; Bulkowski set conditions 3, 7–8.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Bulkowski)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **First real body small and second real body large; the larger the second body relative to the first, the stronger the signal.** (Factor, Nison; not testable as written)
- **Engulfing more than one prior real body is stronger.** (Factor, Nison)
- **Bullish engulfing candles that appear within a third of the yearly low perform best (Bulkowski, p.320).** (Factor, Bulkowski)
- **Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend (Bulkowski, p.322).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 6 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'At a known support level' beyond the L3 proxy (which named support level, trendline or prior low is not specified in the sources checked); 'first real body small and second real body large; the larger the second body relative to the first' — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test had no trend filter at all for this pattern — not even the five-candle check.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 47.02% | 49.05% | 1518053 | 46.22% | 49.05% | 17035 |
| II | 15m | All coins | 47.10% | 49.26% | 1056504 | 44.78% | 49.26% | 12877 |
|  | 15m | Bitcoin only | 48.41% | 50.38% | 9263 | 43.48% | 50.38% | 46 |
| III | 1h | All coins | 47.30% | 48.95% | 323266 | 50.69% | 48.95% | 3328 |
|  | 1h | Bitcoin only | 50.02% | 50.63% | 2259 | 68.75% | 50.63% | 16 |
| IV | 4h | All coins | 46.95% | 48.02% | 89573 | 51.11% | 48.02% | 677 |
|  | 4h | Bitcoin only | 45.66% | 50.97% | 576 | 33.33% | 50.97% | 3 |
| V | 12h | All coins | 45.32% | 46.74% | 29626 | 52.99% | 46.74% | 117 |
|  | 12h | Bitcoin only | 47.94% | 50.20% | 194 | 100.00% | 50.20% | 1 |
| VI | 1d | All coins | 41.25% | 44.26% | 14589 | 37.50% | 44.26% | 32 |
|  | 1d | Bitcoin only | 47.92% | 50.00% | 96 | 100.00% | 50.00% | 2 |
| VII | 3d | All coins | 40.24% | 40.16% | 4495 | 25.00% | 40.16% | 4 |
|  | 3d | Bitcoin only | 64.00% | 51.52% | 25 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 48.45% (base 49.05%, n=559703).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=46); 1h Bitcoin only With (n=16); 4h Bitcoin only With (n=3); 12h Bitcoin only With (n=1); 1d All coins With (n=32); 1d Bitcoin only Without (n=96); 1d Bitcoin only With (n=2); 3d All coins With (n=4); 3d Bitcoin only Without (n=25); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 46.22%, against 47.02% without it — a difference of -0.80 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 2.83 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+3.39pp, n=3328), 4h (+4.16pp, n=677), 12h (+7.67pp, n=117), and trailed at 15m (-2.32pp, n=12877), 1d (-3.75pp, n=32), 3d (-15.24pp, n=4).
With 17,035 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits below the base rate with the checklist.

### Why traders believe it

The story is about trapped sellers. Everyone who sold during the first candle watched the second candle erase their whole session. Some of them buy back to cut the loss, and that buying pushes the price higher. The bigger the second candle is compared with the first, the more sellers are trapped.

It is a convincing story, and it is also a story that can be told after the fact about almost any two-candle move. The table below is the check on whether it holds up in advance.

### Three real examples

![B01 winner 1](v2-charts/B01/winner1.png)
*ARB, 1h candles, 2026-09-20 01:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, engulfing more than one prior real body is stronger, bullish engulfing candles that appear within a third of the yearly low perform best, avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend. Price rose +3.00% over the next four candles.*

![B01 winner 2](v2-charts/B01/winner2.png)
*XVG, 15m candles, 2025-05-28 06:45 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, engulfing more than one prior real body is stronger, bullish engulfing candles that appear within a third of the yearly low perform best, avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend. Price rose +3.00% over the next four candles.*

![B01 loser](v2-charts/B01/loser.png)
*EDU, 15m candles, 2025-09-22 04:45 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, engulfing more than one prior real body is stronger, avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 46.22% against a base rate of 49.05% (n=17035). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's 'known support level' has no exact definition in the sources checked — which named level counts is not specified — so the retest uses a proxy: the pattern low within 2% of the lowest low of the previous 20 candles.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B02 — Hammer

![B02 schematic](v2-charts/B02/schematic.png)

One candle after a decline: a small real body at the top of its range, a lower shadow at least twice the body, and little or no upper shadow. The long lower shadow is the point of the shape: sellers pushed the price well down during the session, then buyers dragged it back up near where it opened. The claim is that the sellers ran out of force at that low.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–3, 5; Common trading practice set condition 4; Bulkowski set conditions 6–7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Common trading practice; tested separately, not in the WITH test)
- **White (bullish) body is more bullish than a black body; the longer the lower shadow, the smaller the upper shadow and the smaller the real body, the more significant.** (Factor, Nison)
- **Hammers that appear within a third of the yearly low perform best (Bulkowski, p.351).** (Factor, Bulkowski)
- **Hammers within a third of the yearly high frequently act as reversals (Bulkowski, p.353).** (Factor, Bulkowski; tested as a variant arm only, not in the WITH test)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 4 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'At a support level / swing low' beyond the L3 proxy (which level counts as support is not specified).

'hammers within a third of the yearly high frequently act as reversals' is not part of the WITH test — v2.1: opposite-direction tidbit — moved to variant arm 'bearish_hammer_at_high'; not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** The sources disagree twice on the hammer. First, on confirmation: Nison says a hammer does not need confirmation, while common trading practice says to wait for the next candle to close above the hammer high before acting. The confirmation condition is therefore tested separately, not in the WITH test, and it is not Nison's requirement — no source was verified that would let it be credited to Bigalow. Second, on the yearly high: Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — hammers within a third of the yearly high frequently act as reversals — was tested as a separate variant arm entering short. It won 48.37% of the time it fell (n=2,061) against a base rate of 50.95% for falling, so the reversal reading loses and the yearly-low reading stands.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 49.16% | 49.05% | 779523 | 50.01% | 49.05% | 95150 |
| II | 15m | All coins | 49.04% | 49.26% | 585487 | 50.14% | 49.26% | 70477 |
|  | 15m | Bitcoin only | 51.18% | 50.38% | 2618 | 45.25% | 50.38% | 221 |
| III | 1h | All coins | 49.76% | 48.95% | 141643 | 49.76% | 48.95% | 18492 |
|  | 1h | Bitcoin only | 52.51% | 50.63% | 657 | 55.88% | 50.63% | 68 |
| IV | 4h | All coins | 49.66% | 48.02% | 33961 | 49.35% | 48.02% | 4294 |
|  | 4h | Bitcoin only | 50.53% | 50.97% | 190 | 48.00% | 50.97% | 25 |
| V | 12h | All coins | 51.40% | 46.74% | 11144 | 52.75% | 46.74% | 1183 |
|  | 12h | Bitcoin only | 44.64% | 50.20% | 56 | 0.00% | 50.20% | 3 |
| VI | 1d | All coins | 42.41% | 44.26% | 5206 | 39.59% | 44.26% | 538 |
|  | 1d | Bitcoin only | 52.63% | 50.00% | 19 | 66.67% | 50.00% | 3 |
| VII | 3d | All coins | 37.42% | 40.16% | 2082 | 52.41% | 40.16% | 166 |
|  | 3d | Bitcoin only | 0.00% | 51.52% | 4 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 49.84% (base 49.05%, n=472056).

Cells with n below 100 are not claimable: 1h Bitcoin only With (n=68); 4h Bitcoin only With (n=25); 12h Bitcoin only Without (n=56); 12h Bitcoin only With (n=3); 1d Bitcoin only Without (n=19); 1d Bitcoin only With (n=3); 3d Bitcoin only Without (n=4); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 50.01%, against 49.16% without it — a difference of +0.85 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.96 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+1.10pp, n=70477), 12h (+1.35pp, n=1183), 3d (+14.99pp, n=166), and trailed at 4h (-0.31pp, n=4294), 1d (-2.82pp, n=538).
With 95,150 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits above the base rate with the checklist.

### Why traders believe it

The story is about a failed push down. Sellers drove the price well below the open, then buyers brought it back. Anyone who sold at the low is now regretting it, and anyone waiting for a low to buy has just seen one defended.

The problem is that the same shape appears constantly in the middle of nowhere — a small dip inside a sideways market looks exactly like a hammer at a bottom. That is why the textbook insists on the decline before it and the low it sits at.

### Three real examples

![B02 winner 1](v2-charts/B02/winner1.png)
*GALA, 1h candles, 2025-03-26 23:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, white body is more bullish than a black body; the longer the lower shadow, hammers that appear within a third of the yearly low perform best. Price rose +3.00% over the next four candles.*

![B02 winner 2](v2-charts/B02/winner2.png)
*AR, 15m candles, 2025-07-27 09:45 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, white body is more bullish than a black body; the longer the lower shadow, hammers that appear within a third of the yearly low perform best. Price rose +3.00% over the next four candles.*

![B02 loser](v2-charts/B02/loser.png)
*JASMY, 4h candles, 2026-09-09 20:00 UTC. Checklist not met — failed: white body is more bullish than a black body; the longer the lower shadow. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 50.01% against a base rate of 49.05% (n=95150). That is the result; everything else in this chapter is commentary on it.
- The WITH rows at every timeframe rest on at least 100 cases, but most Bitcoin-only cells are far smaller — do not read the Bitcoin-only rows as evidence on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The sources disagree on this pattern — see the note in the checklist section above. The disagreement is part of the result, not a footnote to it.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B03 — Morning Star

![B03 schematic](v2-charts/B03/schematic.png)

Three candles after a decline: a long bearish candle, a small-bodied star candle, then a long bullish candle that closes well into (at least halfway into) the first candle's body. The middle candle is the pause: selling pressure stops, the market hesitates, and then buyers take the third session strongly. The claim is that the hesitation marks the end of the fall.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6; Bulkowski set conditions 7–8.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Star body gaps below the first body, and the third body gaps above the star body (Nison/Bulkowski).** (Factor, Nison; not testable as written)
- **Third candle must close at least halfway (above the midpoint) into the first candle's body.** (Gate, Nison)
- **Morning stars that appear within a third of the yearly low perform best (Bulkowski, p.601).** (Factor, Bulkowski)
- **Look for the morning star to appear in a downward retrace of the primary uptrend (Bulkowski, p.603).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: Gap legs (star gaps below first body; third body gaps above star) — structurally impossible in crypto, no proxy invented; 'At a level' beyond the L3 proxy (which level is not specified); 'star body gaps below the first body, and the third body gaps above the star body' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 47.43% | 49.05% | 777543 | 47.44% | 49.05% | 56651 |
| II | 15m | All coins | 47.55% | 49.26% | 541639 | 47.25% | 49.26% | 43044 |
|  | 15m | Bitcoin only | 49.91% | 50.38% | 3260 | 44.38% | 50.38% | 169 |
| III | 1h | All coins | 47.36% | 48.95% | 165534 | 47.68% | 48.95% | 11077 |
|  | 1h | Bitcoin only | 49.22% | 50.63% | 896 | 48.78% | 50.63% | 41 |
| IV | 4h | All coins | 47.61% | 48.02% | 44594 | 49.33% | 48.02% | 1932 |
|  | 4h | Bitcoin only | 49.76% | 50.97% | 209 | 75.00% | 50.97% | 4 |
| V | 12h | All coins | 47.01% | 46.74% | 16319 | 54.93% | 46.74% | 477 |
|  | 12h | Bitcoin only | 46.48% | 50.20% | 71 | 0.00% | 50.20% | 1 |
| VI | 1d | All coins | 42.00% | 44.26% | 7297 | 35.14% | 44.26% | 111 |
|  | 1d | Bitcoin only | 40.48% | 50.00% | 42 | 0.00% | 50.00% | 1 |
| VII | 3d | All coins | 39.26% | 40.16% | 2160 | 40.00% | 40.16% | 10 |
|  | 3d | Bitcoin only | 60.00% | 51.52% | 10 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 48.11% (base 49.05%, n=463877).

Cells with n below 100 are not claimable: 1h Bitcoin only With (n=41); 4h Bitcoin only With (n=4); 12h Bitcoin only Without (n=71); 12h Bitcoin only With (n=1); 1d Bitcoin only Without (n=42); 1d Bitcoin only With (n=1); 3d All coins With (n=10); 3d Bitcoin only Without (n=10); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 47.44%, against 47.43% without it — a difference of +0.01 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 1.61 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+0.32pp, n=11077), 4h (+1.72pp, n=1932), 12h (+7.92pp, n=477), 3d (+0.74pp, n=10), and trailed at 15m (-0.30pp, n=43044), 1d (-6.86pp, n=111).
With 56,651 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits below the base rate with the checklist.

### Why traders believe it

The story is about a change of mood in three acts: panic, hesitation, then confidence. The middle candle is the key — the market stops falling, if only for one session, and the third candle shows buyers willing to pay up.

Three-act stories are satisfying, which is part of their danger. A pause in a fall is common, and most pauses are followed by more falling. The third candle is meant to separate the real turns from the pauses.

### Three real examples

![B03 winner 1](v2-charts/B03/winner1.png)
*RLC, 15m candles, 2025-07-21 17:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must close at least halfway into the first candle's body, morning stars that appear within a third of the yearly low perform best, look for the morning star to appear in a downward retrace of the primary uptrend. Price rose +3.00% over the next four candles.*

![B03 winner 2](v2-charts/B03/winner2.png)
*SPELL, 4h candles, 2025-07-19 16:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must close at least halfway into the first candle's body, morning stars that appear within a third of the yearly low perform best, look for the morning star to appear in a downward retrace of the primary uptrend. Price rose +3.00% over the next four candles.*

![B03 loser](v2-charts/B03/loser.png)
*XNO, 12h candles, 2026-11-25 12:00 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars, look for the morning star to appear in a downward retrace of the primary uptrend. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 47.44% against a base rate of 49.05% (n=56651). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's gap legs — the star gapping below the first body, the third body gapping above the star — cannot happen in crypto, where one candle opens where the last closed. The retest uses the adapted form without gaps.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B04 — Piercing Line

![B04 schematic](v2-charts/B04/schematic.png)

Two candles after a decline: a long bearish candle, then a bullish candle that opens lower and closes above the midpoint (more than 50%) of the first candle's body. The second candle opens lower, so sellers are still in charge at the start of the session, then buyers push the close more than halfway back through the first candle's body. The claim is that the sellers' push failed.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6; Bulkowski set conditions 7–9.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **Second candle opens below the first candle's low (gap down in stocks).** (Factor, Nison; not testable as written)
- **The deeper the second candle closes into the first body, the stronger the signal; 50% is only the minimum.** (Factor, Nison; not testable as written)
- **Piercing patterns that appear within a third of the yearly low perform best (Bulkowski, p.619).** (Factor, Bulkowski)
- **Avoid trading piercing patterns when the primary trend is downward (Bulkowski, pp.620-621).** (Factor, Bulkowski)
- **Identification: the white candle must close BETWEEN the midpoint and the opening price of the black candle — a close above the black candle's open is an engulfing, not a piercing (Bulkowski, identification guidelines).** (Gate, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 6 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: Gap-down open (strict) — structurally impossible in crypto; 'Near key support levels' beyond the L3 proxy (which level is not specified); 'second candle opens below the first candle's low' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented; 'the deeper the second candle closes into the first body, the stronger the signal; 50% is only the minimum' — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 49.30% | 49.05% | 491108 | 47.86% | 49.05% | 11076 |
| II | 15m | All coins | 49.23% | 49.26% | 366001 | 47.13% | 49.26% | 8618 |
|  | 15m | Bitcoin only | 52.31% | 50.38% | 1841 | 50.00% | 50.38% | 36 |
| III | 1h | All coins | 50.16% | 48.95% | 92902 | 52.16% | 48.95% | 2036 |
|  | 1h | Bitcoin only | 53.16% | 50.63% | 506 | 70.00% | 50.63% | 10 |
| IV | 4h | All coins | 48.88% | 48.02% | 21989 | 44.96% | 48.02% | 278 |
|  | 4h | Bitcoin only | 52.63% | 50.97% | 114 | 100.00% | 50.97% | 3 |
| V | 12h | All coins | 47.37% | 46.74% | 6527 | 41.84% | 46.74% | 98 |
|  | 12h | Bitcoin only | 53.49% | 50.20% | 43 | — | 50.20% | 0 |
| VI | 1d | All coins | 39.52% | 44.26% | 2953 | 23.26% | 44.26% | 43 |
|  | 1d | Bitcoin only | 50.00% | 50.00% | 16 | 0.00% | 50.00% | 1 |
| VII | 3d | All coins | 42.53% | 40.16% | 736 | 33.33% | 40.16% | 3 |
|  | 3d | Bitcoin only | 60.00% | 51.52% | 5 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 50.94% (base 49.05%, n=204403).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=36); 1h Bitcoin only With (n=10); 4h Bitcoin only With (n=3); 12h All coins With (n=98); 12h Bitcoin only Without (n=43); 12h Bitcoin only With (n=0); 1d All coins With (n=43); 1d Bitcoin only Without (n=16); 1d Bitcoin only With (n=1); 3d All coins With (n=3); 3d Bitcoin only Without (n=5); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 47.86%, against 49.30% without it — a difference of -1.44 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 1.19 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+2.00pp, n=2036), and trailed at 15m (-2.10pp, n=8618), 4h (-3.92pp, n=278), 12h (-5.53pp, n=98), 1d (-16.26pp, n=43), 3d (-9.20pp, n=3).
With 11,076 pooled WITH cases the checklist hurts here: WITH trails WITHOUT by 1.44 points and sits below the base rate.

### Why traders believe it

The story is about sellers failing at the open. The second candle starts lower, so the sellers are still pushing, and then the close comes back more than halfway through the first candle. The deeper the close, the more of the sellers' work is undone.

It is a weaker story than the engulfing: the second candle does not wipe out the first, it only takes back half of it. The textbook's 50% line is a minimum, not a guarantee.

### Three real examples

![B04 winner 1](v2-charts/B04/winner1.png)
*RSR, 1h candles, 2025-08-04 12:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, piercing patterns that appear within a third of the yearly low perform best, avoid trading piercing patterns when the primary trend is downward, identification. Price rose +3.00% over the next four candles.*

![B04 winner 2](v2-charts/B04/winner2.png)
*ENS, 15m candles, 2025-05-11 00:30 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, piercing patterns that appear within a third of the yearly low perform best, avoid trading piercing patterns when the primary trend is downward, identification. Price rose +2.99% over the next four candles.*

![B04 loser](v2-charts/B04/loser.png)
*RIF, 15m candles, 2025-11-20 15:15 UTC. Checklist not met — failed: volume of the completion candle exceeds the median volume of the prior 20 bars, identification. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 47.86% against a base rate of 49.05% (n=11076). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's gap-down open cannot happen in crypto, where one candle opens where the last closed. The retest uses the adapted form without it.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B05 — Bullish Harami

![B05 schematic](v2-charts/B05/schematic.png)

Two candles after a decline: a long bearish candle followed by a smaller candle whose real body sits entirely inside the first candle's body — selling stalls but buyers have not yet taken over. The small second candle sits entirely inside the first candle's body. Nothing dramatic happens: selling simply stalls. The claim is only that the fall has lost its force, not that buyers have taken over yet.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6; Bulkowski set conditions 7–9.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; tested separately, not in the WITH test)
- **Second candle colour is not decisive (either colour counts); a white second candle is the classic form.** (Gate, Nison; not testable as written)
- **If the second candle is a doji it is a harami cross, which Nison rates as more significant than the standard harami.** (Factor, Nison)
- **Bullish harami that appear within a third of the yearly low perform best (Bulkowski, p.385).** (Factor, Bulkowski)
- **Trade bullish harami as part of a downward reversal in an up trend (Bulkowski, pp.387-388).** (Factor, Bulkowski)
- **Shape nuance: the tops or bottoms of the two bodies can be the same price, but not both (Bulkowski, identification guidelines).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 6 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'At a tested level' beyond the L3 proxy (which level is not specified); 'second candle colour is not decisive ; a white second candle is the classic form' — States a non-restriction (either colour counts); it removes a filter rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test also required the second candle to be bullish, which is stricter than Nison, who allows either colour.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 51.04% | 49.05% | 273181 | 49.09% | 49.05% | 1265 |
| II | 15m | All coins | 51.49% | 49.26% | 195812 | 48.38% | 49.26% | 831 |
|  | 15m | Bitcoin only | 50.27% | 50.38% | 925 | — | 50.38% | 0 |
| III | 1h | All coins | 50.31% | 48.95% | 55865 | 51.44% | 48.95% | 313 |
|  | 1h | Bitcoin only | 53.98% | 50.63% | 289 | 75.00% | 50.63% | 4 |
| IV | 4h | All coins | 50.34% | 48.02% | 13447 | 53.33% | 48.02% | 75 |
|  | 4h | Bitcoin only | 40.54% | 50.97% | 74 | 0.00% | 50.97% | 1 |
| V | 12h | All coins | 48.96% | 46.74% | 4990 | 42.31% | 46.74% | 26 |
|  | 12h | Bitcoin only | 34.38% | 50.20% | 32 | — | 50.20% | 0 |
| VI | 1d | All coins | 39.51% | 44.26% | 2354 | 36.84% | 44.26% | 19 |
|  | 1d | Bitcoin only | 30.77% | 50.00% | 13 | — | 50.00% | 0 |
| VII | 3d | All coins | 50.63% | 40.16% | 713 | 0.00% | 40.16% | 1 |
|  | 3d | Bitcoin only | 40.00% | 51.52% | 5 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 51.95% (base 49.05%, n=199315).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=0); 1h Bitcoin only With (n=4); 4h All coins With (n=75); 4h Bitcoin only Without (n=74); 4h Bitcoin only With (n=1); 12h All coins With (n=26); 12h Bitcoin only Without (n=32); 12h Bitcoin only With (n=0); 1d All coins With (n=19); 1d Bitcoin only Without (n=13); 1d Bitcoin only With (n=0); 3d All coins With (n=1); 3d Bitcoin only Without (n=5); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 49.09%, against 51.04% without it — a difference of -1.95 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 0.04 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+1.13pp, n=313), 4h (+2.99pp, n=75), and trailed at 15m (-3.11pp, n=831), 12h (-6.65pp, n=26), 1d (-2.67pp, n=19), 3d (-50.63pp, n=1).
With 1,265 pooled WITH cases the checklist hurts, by 1.95 points — though WITH still sits above the base rate.

### Why traders believe it

The story is deliberately modest: nothing has reversed yet, the fall has only stalled. A small candle inside a big one means the sellers could not extend their move. Traders who like this pattern are really betting that a stall at a low is the first sign of a turn.

The risk is obvious from the shape itself. A stall is also what a fall looks like when it is catching its breath before the next leg down.

### Three real examples

![B05 winner 1](v2-charts/B05/winner1.png)
*COTI, 1h candles, 2025-04-27 16:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, if the second candle is a doji it is a harami cross, bullish harami that appear within a third of the yearly low perform best, trade bullish harami as part of a downward reversal in an up trend, shape nuance. Price rose +2.99% over the next four candles.*

![B05 winner 2](v2-charts/B05/winner2.png)
*XNO, 15m candles, 2025-03-11 14:45 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, if the second candle is a doji it is a harami cross, bullish harami that appear within a third of the yearly low perform best, trade bullish harami as part of a downward reversal in an up trend, shape nuance. Price rose +3.07% over the next four candles.*

![B05 loser](v2-charts/B05/loser.png)
*LINK, 4h candles, 2025-06-04 00:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, if the second candle is a doji it is a harami cross, trade bullish harami as part of a downward reversal in an up trend. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 49.09% against a base rate of 49.05% (n=1265). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The old test required the second candle to be bullish, which is stricter than Nison: either colour counts, with a white second candle as the classic form. The shape is unchanged.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B06 — Three White Soldiers

![B06 schematic](v2-charts/B06/schematic.png)

Three consecutive long bullish candles after a decline, each opening inside the prior body and closing higher, near its own high, with short upper shadows. Three strong rising sessions in a row, each closing near its high. The claim is that buyers are in control and keep coming back, session after session.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1, 3–6; Bulkowski set conditions 2, 7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Bulkowski)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **Each body should be long with short upper shadows; bodies similar in size or growing — a shrinking third body is Nison's warning sign (advance block / stalled pattern).** (Factor, Nison)
- **A gap-up open breaks the steady rhythm and is not part of the pattern.** (Factor, Nison; not testable as written)
- **Three white soldiers within a third of the yearly high frequently act as reversals (Bulkowski, p.800).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: Gap-up-open exclusion — structurally vacuous in crypto (opens equal prior closes by construction); 'a gap-up open breaks the steady rhythm and is not part of the pattern' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** The textbook label says bullish reversal after a decline, but Bulkowski's tidbit says to look for three white soldiers that appear as an upward retrace in a downward price trend — and to expect the downtrend to continue. Both readings were tested. As a reversal, entering long, the full checklist won 25.00% (n=4) against a base rate of 49.05%. As a retrace, entering short only when the 50-bar trend is down, it won 56.40% of the time it fell (n=172) against a base rate of 50.95% for falling. The retrace reading wins on the larger sample, but the reversal arm has only 4 cases, so neither reading is claimable; the WITH test above keeps the reversal reading.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 46.00% | 49.05% | 1989 | 25.00% | 49.05% | 4 |
| II | 15m | All coins | 45.41% | 49.26% | 1601 | 33.33% | 49.26% | 3 |
|  | 15m | Bitcoin only | 44.44% | 50.38% | 9 | — | 50.38% | 0 |
| III | 1h | All coins | 49.67% | 48.95% | 304 | 0.00% | 48.95% | 1 |
|  | 1h | Bitcoin only | — | 50.63% | 0 | — | 50.63% | 0 |
| IV | 4h | All coins | 44.26% | 48.02% | 61 | — | 48.02% | 0 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | 45.00% | 46.74% | 20 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | 33.33% | 44.26% | 3 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | — | 40.16% | 0 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 48.86% (base 49.05%, n=1228).

Cells with n below 100 are not claimable: Pooled All coins With (n=4); 15m All coins With (n=3); 15m Bitcoin only Without (n=9); 15m Bitcoin only With (n=0); 1h All coins With (n=1); 1h Bitcoin only Without (n=0); 1h Bitcoin only With (n=0); 4h All coins Without (n=61); 4h All coins With (n=0); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=20); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=3); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 25.00%, against 46.00% without it — a difference of -21.00 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 24.05 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at none, and trailed at 15m (-12.08pp, n=3), 1h (-49.67pp, n=1). At 4h, 12h, 1d, 3d there were no WITH cases.
With only 4 pooled WITH cases the pattern is nearly untestable: the table above is the evidence, and no claim can rest on it.

### Why traders believe it

The story is momentum you can see: three sessions, each one closing higher, each one closing near its high. Buyers are not hesitating. The textbook's warning is about the third candle — if it is smaller than the first two, the advance is tiring even as it looks strong.

Three strong sessions in a row are rare, which is why this pattern is rare in the data. Rarity makes it memorable, and memorable patterns get more credit than they earn.

### Three real examples

No winning example with the full checklist exists in the data: the checklist leaves only 4 pooled WITH cases, of which 1 rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.

No winning example with the full checklist exists in the data: the checklist leaves only 4 pooled WITH cases, of which 1 rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.

![B06 loser](v2-charts/B06/loser.png)
*ADX, 4h candles, 2026-02-28 20:00 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars, three white soldiers within a third of the yearly high frequently act as reversals. Price fell -2.76% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 25.00% against a base rate of 49.05% (n=4). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at every timeframe rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's gap-up exclusion cannot be tested in crypto, where one candle opens where the last closed. The shrinking-third-body warning was not checked in the old test.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B07 — Inverted Hammer

![B07 schematic](v2-charts/B07/schematic.png)

One candle after a decline: a small real body near the low of its range, a long upper shadow at least twice the body, and little or no lower shadow — buyers tested higher but could not hold it. Buyers push the price well up during the session but cannot hold it, so the candle closes near its low with a long wick above. The claim is that the attempt itself matters: buyers showed they could reach higher prices, and a strong next session would confirm the turn.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–4; Bulkowski set conditions 5–7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Gate, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **Bulkowski's version is stricter than the one-candle shape: it needs a preceding tall black candle.** (Gate, Bulkowski)
- **Inverted hammer candles with tall shadows often perform well (Bulkowski, pp.359-360).** (Factor, Bulkowski)
- **Identification: the second candle cannot be a doji (Bulkowski, identification guidelines).** (Gate, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'At a low / support' beyond the L3 proxy (which level is not specified).

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test did not require Bulkowski's preceding tall black candle.

**Where the sources disagree.** The textbook label says bullish reversal after a decline, but Bulkowski says inverted hammers within a third of the yearly low often act as continuations — and, separately, that they should be picked as part of a downward retrace in an existing uptrend. Both disagreements were tested. On the yearly low, the reversal reading won 53.05% (n=34,406) against a base rate of 49.05%, while the continuation reading won 46.95% of the time it fell (n=34,406) against 50.95% — the reversal reading wins. On the retrace, the retrace arm won 51.08% (n=18,715) against the reversal WITH figure of 52.63% (n=59,468) — the reversal reading beats the retrace reading too.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 51.46% | 49.05% | 731983 | 52.63% | 49.05% | 59468 |
| II | 15m | All coins | 51.96% | 49.26% | 556185 | 53.13% | 49.26% | 45709 |
|  | 15m | Bitcoin only | 51.21% | 50.38% | 2240 | 54.59% | 50.38% | 218 |
| III | 1h | All coins | 51.29% | 48.95% | 128485 | 51.83% | 48.95% | 11050 |
|  | 1h | Bitcoin only | 55.98% | 50.63% | 443 | 55.10% | 50.63% | 49 |
| IV | 4h | All coins | 47.61% | 48.02% | 29520 | 45.07% | 48.02% | 1948 |
|  | 4h | Bitcoin only | 49.38% | 50.97% | 81 | 57.14% | 50.97% | 7 |
| V | 12h | All coins | 43.74% | 46.74% | 10377 | 53.44% | 46.74% | 509 |
|  | 12h | Bitcoin only | 77.42% | 50.20% | 31 | 100.00% | 50.20% | 3 |
| VI | 1d | All coins | 44.36% | 44.26% | 5300 | 52.36% | 44.26% | 212 |
|  | 1d | Bitcoin only | 50.00% | 50.00% | 8 | 0.00% | 50.00% | 1 |
| VII | 3d | All coins | 40.64% | 40.16% | 2116 | 57.50% | 40.16% | 40 |
|  | 3d | Bitcoin only | 71.43% | 51.52% | 7 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 52.65% (base 49.05%, n=60338).

Cells with n below 100 are not claimable: 1h Bitcoin only With (n=49); 4h Bitcoin only Without (n=81); 4h Bitcoin only With (n=7); 12h Bitcoin only Without (n=31); 12h Bitcoin only With (n=3); 1d Bitcoin only Without (n=8); 1d Bitcoin only With (n=1); 3d All coins With (n=40); 3d Bitcoin only Without (n=7); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 52.63%, against 51.46% without it — a difference of +1.17 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 3.58 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+1.17pp, n=45709), 1h (+0.54pp, n=11050), 12h (+9.70pp, n=509), 1d (+8.00pp, n=212), 3d (+16.86pp, n=40), and trailed at 4h (-2.54pp, n=1948).
With 59,468 pooled WITH cases the checklist gives a small edge here: WITH beats WITHOUT by 1.17 points and sits above the base rate — but the edge is thin, and the pooled row double-counts one move at up to six timeframes.

### Why traders believe it

The story is about buyers testing higher ground. They pushed the price well up, even though they could not hold it by the close. The textbook is unusually blunt here: this shape on its own means little, and it needs a strong next session to count for anything.

That honesty is worth noting. A candle that closes near its low after a failed push up looks, on the face of it, like a bearish candle. The bullish reading depends entirely on what happens next.

### Three real examples

![B07 winner 1](v2-charts/B07/winner1.png)
*LAZIO, 15m candles, 2025-11-16 17:30 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, bulkowski's version is stricter than the one-candle shape, inverted hammer candles with tall shadows often perform well, identification. Price rose +3.00% over the next four candles.*

![B07 winner 2](v2-charts/B07/winner2.png)
*MANTA, 1h candles, 2025-03-04 14:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, bulkowski's version is stricter than the one-candle shape, inverted hammer candles with tall shadows often perform well, identification. Price rose +3.00% over the next four candles.*

![B07 loser](v2-charts/B07/loser.png)
*AR, 4h candles, 2025-04-29 16:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, bulkowski's version is stricter than the one-candle shape. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 52.63% against a base rate of 49.05% (n=59468). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Bulkowski's version is stricter than the one-candle shape: it needs a preceding tall black candle, which the old test did not require.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B08 — Dragonfly Doji

![B08 schematic](v2-charts/B08/schematic.png)

One doji candle: open, close and high at or near the same price at the top of the range, with a long lower shadow and little or no upper shadow — sellers pushed price down and buyers brought it all back. A doji is a candle whose open and close are almost the same price. Here they sit at the top of the range, with a long tail below: sellers pushed the price down and buyers brought it all the way back. The claim is that the low was defended.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Bulkowski set conditions 1–3, 5; Nison set condition 4.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Factor, Bulkowski; does not apply to this pattern)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Bulkowski)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Bulkowski)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **For those dragonfly doji in which the opening and closing prices are different, white bodies perform best after upward breakouts, and those with black bodies outperform after downward breakouts (Bulkowski, p.207).** (Factor, Bulkowski; not testable as written)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 2 in-main conditions above, all required at once.

No prior-trend condition applies to this pattern: the textbook sets no requirement about the trend before it.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'Near the yearly low / at a support level' beyond the L3 proxy (which level is not specified); 'for those dragonfly doji in which the opening and closing prices are different' — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test imposed a five-candle fall that the textbook does not require; the retest drops it.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 47.17% | 49.05% | 181457 | 48.60% | 49.05% | 76868 |
| II | 15m | All coins | 46.98% | 49.26% | 153811 | 48.14% | 49.26% | 65340 |
|  | 15m | Bitcoin only | 48.30% | 50.38% | 352 | 49.72% | 50.38% | 177 |
| III | 1h | All coins | 48.33% | 48.95% | 21926 | 51.72% | 48.95% | 9340 |
|  | 1h | Bitcoin only | 45.33% | 50.63% | 75 | 42.42% | 50.63% | 33 |
| IV | 4h | All coins | 49.15% | 48.02% | 3870 | 50.84% | 48.02% | 1481 |
|  | 4h | Bitcoin only | 33.33% | 50.97% | 15 | 25.00% | 50.97% | 8 |
| V | 12h | All coins | 52.94% | 46.74% | 1105 | 55.68% | 46.74% | 370 |
|  | 12h | Bitcoin only | 100.00% | 50.20% | 3 | — | 50.20% | 0 |
| VI | 1d | All coins | 34.37% | 44.26% | 579 | 31.19% | 44.26% | 295 |
|  | 1d | Bitcoin only | 66.67% | 50.00% | 3 | 100.00% | 50.00% | 2 |
| VII | 3d | All coins | 33.73% | 40.16% | 166 | 40.48% | 40.16% | 42 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 47.17% (base 49.05%, n=181457).

Cells with n below 100 are not claimable: 1h Bitcoin only Without (n=75); 1h Bitcoin only With (n=33); 4h Bitcoin only Without (n=15); 4h Bitcoin only With (n=8); 12h Bitcoin only Without (n=3); 12h Bitcoin only With (n=0); 1d Bitcoin only Without (n=3); 1d Bitcoin only With (n=2); 3d All coins With (n=42); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 48.60%, against 47.17% without it — a difference of +1.43 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.45 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+1.16pp, n=65340), 1h (+3.39pp, n=9340), 4h (+1.69pp, n=1481), 12h (+2.74pp, n=370), 3d (+6.75pp, n=42), and trailed at 1d (-3.18pp, n=295).
With 76,868 pooled WITH cases the checklist helps, by 1.43 points — but WITH still sits below the base rate, so following the checklist is better than ignoring it and still worse than guessing up every time.

### Why traders believe it

The story is about a defended low. Sellers pushed the price down a long way and buyers brought it all back to the top of the range, so the session ends where it started. The shape looks like a dragonfly: a thin body at the top and one long tail below.

Bulkowski's own numbers are a cold shower here: he found it reversed the prior trend only about half the time, and ranked its post-breakout performance 98th of 103 patterns. The textbook story and the textbook numbers do not agree.

### Three real examples

![B08 winner 1](v2-charts/B08/winner1.png)
*SLP, 1h candles, 2026-11-25 14:00 UTC. Checklist met: volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars. Price rose +3.00% over the next four candles.*

![B08 winner 2](v2-charts/B08/winner2.png)
*TKO, 4h candles, 2025-04-28 00:00 UTC. Checklist met: volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars. Price rose +3.00% over the next four candles.*

![B08 loser](v2-charts/B08/loser.png)
*PORTAL, 15m candles, 2025-06-27 22:30 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 48.60% against a base rate of 49.05% (n=76868). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Bulkowski requires no prior trend for this pattern. The old test imposed a five-candle fall that the textbook does not require; the retest drops it. Bulkowski also found it reversed the prior trend only about half the time.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B09 — Bullish Abandoned Baby

![B09 schematic](v2-charts/B09/schematic.png)

Three candles after a decline: a long bearish candle, a doji that gaps completely below it (no range overlap), then a long bullish candle that gaps completely above the doji — the doji is stranded at the low. The middle doji is stranded: it sits entirely below the first candle and entirely below the third. The claim is that the gap on both sides shows a clean break — sellers gave up the low, then buyers took the price back above where the fall started.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6; Bulkowski set conditions 7–8.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Doji's entire range sits below the first candle and the third candle's entire range sits above the doji — clean gaps on both sides, no overlap.** (Factor, Nison; not testable as written)
- **Third candle must be long and bullish and close above the first candle's open (recovery leg).** (Gate, Nison)
- **Abandoned babies that appear within a third of the yearly low perform best after an upward breakout (Bulkowski, p.83; small-sample caveat — Bulkowski found few).** (Factor, Bulkowski)
- **Abandoned babies form at the end of short down trends (Bulkowski, pp.84-86) — a trend-DURATION qualifier on L1.** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: Gap legs on both sides of the doji — structurally impossible in crypto (adapted form already used in the old test); 'doji's entire range sits below the first candle and the third candle's entire range sits above the doji — clean gaps on both sides' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

Some textbook wording could not be tested at all: Gap legs on both sides of the doji — structurally impossible in crypto (adapted form already used in the old test).

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 42.40% | 49.05% | 526 | 49.28% | 49.05% | 69 |
| II | 15m | All coins | 41.37% | 49.26% | 498 | 49.25% | 49.26% | 67 |
|  | 15m | Bitcoin only | — | 50.38% | 0 | — | 50.38% | 0 |
| III | 1h | All coins | 60.71% | 48.95% | 28 | 50.00% | 48.95% | 2 |
|  | 1h | Bitcoin only | — | 50.63% | 0 | — | 50.63% | 0 |
| IV | 4h | All coins | — | 48.02% | 0 | — | 48.02% | 0 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | — | 46.74% | 0 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | — | 44.26% | 0 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | — | 40.16% | 0 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 46.10% (base 49.05%, n=295).

Cells with n below 100 are not claimable: Pooled All coins With (n=69); 15m All coins With (n=67); 15m Bitcoin only Without (n=0); 15m Bitcoin only With (n=0); 1h All coins Without (n=28); 1h All coins With (n=2); 1h Bitcoin only Without (n=0); 1h Bitcoin only With (n=0); 4h All coins Without (n=0); 4h All coins With (n=0); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=0); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=0); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 49.28%, against 42.40% without it — a difference of +6.88 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.23 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+7.88pp, n=67), and trailed at 1h (-10.71pp, n=2). At 4h, 12h, 1d, 3d there were no WITH cases.
With only 69 pooled WITH cases the pattern is nearly untestable: the table above is the evidence, and no claim can rest on it.

### Why traders believe it

The story is about a clean break. The doji is stranded between two gaps, so the market jumped down, paused at the low, and jumped back up without ever trading in between. Nothing is ambiguous about the shape when it appears in full.

In crypto it almost never appears in full, because one candle opens where the last one closed — there are no gaps. What the test counts is the adapted form, with the doji near the first candle's range and the third candle recovering above the first candle's open.

### Three real examples

![B09 winner 1](v2-charts/B09/winner1.png)
*DYM, 15m candles, 2026-03-01 01:30 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must be long and bullish and close above the first candle's open, abandoned babies that appear within a third of the yearly low perform best after an upward breakout, abandoned babies form at the end of short down trends — a trend-DURATION qualifier on L1. Price rose +3.21% over the next four candles.*

![B09 winner 2](v2-charts/B09/winner2.png)
*XVS, 15m candles, 2026-03-02 14:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must be long and bullish and close above the first candle's open, abandoned babies that appear within a third of the yearly low perform best after an upward breakout, abandoned babies form at the end of short down trends — a trend-DURATION qualifier on L1. Price rose +3.40% over the next four candles.*

![B09 loser](v2-charts/B09/loser.png)
*PORTAL, 1h candles, 2025-12-06 06:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars. Price fell -2.65% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 49.28% against a base rate of 49.05% (n=69). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at every timeframe rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's clean gaps on both sides of the doji cannot happen in crypto, where one candle opens where the last closed. The retest uses the adapted form already used in the old test.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B10 — Three Inside Up

![B10 schematic](v2-charts/B10/schematic.png)

Three candles after a decline: a bullish harami (long bearish candle, small bullish body inside it) followed by a third bullish candle that closes above the first candle's open — the harami plus its confirmation, built in. This is the bullish harami with its confirmation built in: the small inside candle says selling has stalled, and the third candle closes above the first candle's open, so buyers have now taken back the ground the first candle lost.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–4; Bulkowski set conditions 5–9.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Third candle must close above the first candle's open (in the old test: C[i] > O[i-2]); some summaries state closing above the second candle's close — sources disagree on the exact third-candle bar.** (Gate, Bulkowski)
- **Three inside up candles that appear within a third of the yearly low perform best (Bulkowski, p.750).** (Factor, Bulkowski)
- **Three inside up patterns within a third of the yearly high tend to act as reversals most often (Bulkowski, p.753).** (Factor, Bulkowski; tested as a variant arm only, not in the WITH test)
- **Trade the three inside up during a downward retracement of the primary uptrend (Bulkowski, p.752).** (Factor, Bulkowski)
- **Shape nuance (Morris config): the tops or bottoms of the two bodies can be the same price, but not both (Bulkowski, identification guidelines).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 6 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: 'At a tested level' (harami leg) beyond the L3 proxy (which level is not specified).

'three inside up patterns within a third of the yearly high tend to act as reversals most often' is not part of the WITH test — v2.1: opposite-direction tidbit — moved to variant arm 'bearish_three_inside_up_at_high'; not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.

- **Price had been falling for a while before the pattern — down over both the last 5 candles and the last 10 candles, with a fall at least half the usual size for that coin and timeframe.** (Gate, Nison)
- **The pattern formed near the recent low — its lowest price was within 2% of the lowest low of the previous 20 candles.** (Factor, Nison)
- **Third candle must close above the first candle's open (in the old test: C[i] > O[i-2]); some summaries state closing above the second candle's close — sources disagree on the exact third-candle bar.** (Gate, Bulkowski)

**Where the sources disagree.** Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — three inside up patterns within a third of the yearly high tend to act as reversals most often — was tested as a separate variant arm entering short. It won 48.61% of the time it fell (n=216) against a base rate of 50.95% for falling, so the reversal reading loses; the sample is thin, but it points the same way as the main test.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 48.79% | 49.05% | 107432 | 49.20% | 49.05% | 6913 |
| II | 15m | All coins | 49.34% | 49.26% | 79936 | 48.85% | 49.26% | 5769 |
|  | 15m | Bitcoin only | 48.30% | 50.38% | 470 | 52.94% | 50.38% | 17 |
| III | 1h | All coins | 48.88% | 48.95% | 20411 | 49.91% | 48.95% | 1066 |
|  | 1h | Bitcoin only | 46.67% | 50.63% | 135 | 37.50% | 50.63% | 8 |
| IV | 4h | All coins | 42.80% | 48.02% | 4843 | 66.20% | 48.02% | 71 |
|  | 4h | Bitcoin only | 42.86% | 50.97% | 28 | 100.00% | 50.97% | 1 |
| V | 12h | All coins | 43.89% | 46.74% | 1556 | 57.14% | 46.74% | 7 |
|  | 12h | Bitcoin only | 33.33% | 50.20% | 18 | — | 50.20% | 0 |
| VI | 1d | All coins | 31.51% | 44.26% | 549 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | 50.00% | 50.00% | 4 | — | 50.00% | 0 |
| VII | 3d | All coins | 49.64% | 40.16% | 137 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | 50.00% | 51.52% | 2 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 50.07% (base 49.05%, n=65561).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=17); 1h Bitcoin only With (n=8); 4h All coins With (n=71); 4h Bitcoin only Without (n=28); 4h Bitcoin only With (n=1); 12h All coins With (n=7); 12h Bitcoin only Without (n=18); 12h Bitcoin only With (n=0); 1d All coins With (n=0); 1d Bitcoin only Without (n=4); 1d Bitcoin only With (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=2); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 49.20%, against 48.79% without it — a difference of +0.41 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.15 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+1.03pp, n=1066), 4h (+23.40pp, n=71), 12h (+13.25pp, n=7), and trailed at 15m (-0.49pp, n=5769). At 1d, 3d there were no WITH cases.
With 6,913 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits above the base rate with the checklist.

### Why traders believe it

The story is the harami's story with the ending included. The stall says the fall has lost force; the third candle says buyers have taken the ground back. Because the confirmation is built into the pattern, traders who use it do not have to wait for one more candle.

The built-in confirmation is also the trap. By the time the third candle has closed above the first candle's open, much of the move may already have happened.

### Three real examples

![B10 winner 1](v2-charts/B10/winner1.png)
*APE, 15m candles, 2026-03-01 01:30 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must close above the first candle's open ; some summaries state closing above the second candle's close — sources disagree on the exact third-candle bar, three inside up candles that appear within a third of the yearly low perform best, trade the three inside up during a downward retracement of the primary uptrend, shape nuance. Price rose +3.00% over the next four candles.*

![B10 winner 2](v2-charts/B10/winner2.png)
*KNC, 1h candles, 2026-06-07 21:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle must close above the first candle's open ; some summaries state closing above the second candle's close — sources disagree on the exact third-candle bar, three inside up candles that appear within a third of the yearly low perform best, trade the three inside up during a downward retracement of the primary uptrend, shape nuance. Price rose +3.01% over the next four candles.*

![B10 loser](v2-charts/B10/loser.png)
*AI, 4h candles, 2025-12-29 00:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, trade the three inside up during a downward retracement of the primary uptrend. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 49.20% against a base rate of 49.05% (n=6913). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Sources disagree on the third candle: Bulkowski (as cited in secondary sources) states it closes above the second candle's close; other summaries state above the first candle's open. The old test used the stricter first-open form, and the retest keeps it.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B11 — Three Outside Up

![B11 schematic](v2-charts/B11/schematic.png)

Three candles after a decline: a bullish engulfing (bearish candle engulfed by a bullish candle) followed by a third bullish candle that closes higher still — the engulfing plus its confirmation, built in. This is the bullish engulfing with its confirmation built in: the engulfing candle says buyers took over, and the third candle closes higher still, so the move continued into the next session.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–4; Bulkowski set conditions 5–7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Third candle closes higher than the engulfing candle's close.** (Factor, Bulkowski)
- **Three outside up candles that appear within a third of the yearly low perform best (Bulkowski, p.785).** (Factor, Bulkowski)
- **For the best performance, look for the pattern in a downward retracement of the upward price trend (Bulkowski, pp.786-787).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 6 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: 'At support' beyond the L3 proxy (which level is not specified).

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 46.94% | 49.05% | 228583 | 47.44% | 49.05% | 5122 |
| II | 15m | All coins | 46.90% | 49.26% | 156440 | 48.28% | 49.26% | 3973 |
|  | 15m | Bitcoin only | 48.05% | 50.38% | 1642 | 38.46% | 50.38% | 13 |
| III | 1h | All coins | 47.61% | 48.95% | 48937 | 44.20% | 48.95% | 1025 |
|  | 1h | Bitcoin only | 46.72% | 50.63% | 411 | 66.67% | 50.63% | 6 |
| IV | 4h | All coins | 45.58% | 48.02% | 14506 | 49.02% | 48.02% | 102 |
|  | 4h | Bitcoin only | 46.51% | 50.97% | 86 | 0.00% | 50.97% | 2 |
| V | 12h | All coins | 47.01% | 46.74% | 5256 | 40.00% | 46.74% | 20 |
|  | 12h | Bitcoin only | 46.34% | 50.20% | 41 | — | 50.20% | 0 |
| VI | 1d | All coins | 44.56% | 44.26% | 2747 | 50.00% | 44.26% | 2 |
|  | 1d | Bitcoin only | 37.50% | 50.00% | 16 | — | 50.00% | 0 |
| VII | 3d | All coins | 44.05% | 40.16% | 697 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | 83.33% | 51.52% | 6 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 47.54% (base 49.05%, n=123621).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=13); 1h Bitcoin only With (n=6); 4h Bitcoin only Without (n=86); 4h Bitcoin only With (n=2); 12h All coins With (n=20); 12h Bitcoin only Without (n=41); 12h Bitcoin only With (n=0); 1d All coins With (n=2); 1d Bitcoin only Without (n=16); 1d Bitcoin only With (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=6); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 47.44%, against 46.94% without it — a difference of +0.50 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 1.61 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+1.38pp, n=3973), 4h (+3.44pp, n=102), 1d (+5.44pp, n=2), and trailed at 1h (-3.41pp, n=1025), 12h (-7.01pp, n=20). At 3d there were no WITH cases.
With 5,122 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits below the base rate with the checklist.

### Why traders believe it

The story is the engulfing's story with the ending included. The engulfing says buyers took over; the third candle says they kept going. Bulkowski's tests put this version ahead of the engulfing alone — about 75% reversals against about 63% — which is the kind of number that makes a pattern famous.

Those numbers come from stock-market data, not from this dataset. The table below is the same pattern tested on crypto candles, and the two do not match.

### Three real examples

![B11 winner 1](v2-charts/B11/winner1.png)
*MOVR, 4h candles, 2026-04-07 20:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle closes higher than the engulfing candle's close, three outside up candles that appear within a third of the yearly low perform best, for the best performance, look for the pattern in a downward retracement of the upward price trend. Price rose +3.03% over the next four candles.*

![B11 winner 2](v2-charts/B11/winner2.png)
*DASH, 15m candles, 2026-04-21 22:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, third candle closes higher than the engulfing candle's close, three outside up candles that appear within a third of the yearly low perform best, for the best performance, look for the pattern in a downward retracement of the upward price trend. Price rose +2.97% over the next four candles.*

![B11 loser](v2-charts/B11/loser.png)
*SLP, 4h candles, 2024-05-12 12:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, three outside up candles that appear within a third of the yearly low perform best, for the best performance, look for the pattern in a downward retracement of the upward price trend. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 47.44% against a base rate of 49.05% (n=5122). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- No definition discrepancy was recorded for this pattern beyond the untestable items above.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B12 — Bullish Kicker

![B12 schematic](v2-charts/B12/schematic.png)

Two candles: a long bearish (ideally marubozu) candle followed by a long bullish (ideally marubozu) candle that gaps up so the second candle opens above the first candle's open, with no overlap between the bodies — a sudden, violent sentiment flip. Two long candles in opposite directions with a jump between them: a long falling candle, then a long rising candle that opens above where the first candle opened. The claim is a sudden, violent change of mood — the market flips from selling to buying overnight.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–3, 5–6; Bulkowski set conditions 4, 7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison; does not apply to this pattern)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Bulkowski; tested separately, not in the WITH test)
- **Both candles are marubozu or near-marubozu (very small or no shadows); the gap between the bodies must not be filled during the second candle.** (Gate, Nison; not testable as written)
- **Strict gap: second candle opens above the first candle's open (in the strict form, the entire second candle sits above the first).** (Factor, Nison; not testable as written)
- **Breakouts below the 50-trading day moving average result in the best performance (Bulkowski, p.457).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 3 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
No location condition applies to this pattern: the textbook sets no requirement about where it forms.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: Strict gap between the bodies — structurally impossible in crypto (adapted form already used in the old test); 'Magnified in the overbought/oversold area' — no price-level proxy exists; not tested; 'both candles are marubozu or near-marubozu ; the gap between the bodies must not be filled during the second candle' — No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg is a gap leg, impossible in 24/7 crypto.

Some textbook wording could not be tested at all: Strict gap between the bodies — structurally impossible in crypto (adapted form already used in the old test). 'Magnified in the overbought/oversold area' — no price-level proxy exists; not tested.

**Where the sources disagree.** Nison requires a downtrend first; Bulkowski's identification guidelines say no trend is required. Both were tested, and it is a dead heat: with the trend gate the full checklist won 50.38% (n=53,195), without it 50.24% (n=59,472) — a difference of 0.14 percentage points. The trend requirement neither helps nor hurts, so the WITH test above keeps it.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 48.51% | 49.05% | 144499 | 50.38% | 49.05% | 53195 |
| II | 15m | All coins | 48.43% | 49.26% | 106015 | 51.04% | 49.26% | 38868 |
|  | 15m | Bitcoin only | 52.11% | 50.38% | 568 | 54.33% | 50.38% | 254 |
| III | 1h | All coins | 49.23% | 48.95% | 28228 | 49.49% | 48.95% | 10242 |
|  | 1h | Bitcoin only | 54.30% | 50.63% | 186 | 55.42% | 50.63% | 83 |
| IV | 4h | All coins | 48.69% | 48.02% | 7189 | 48.66% | 48.02% | 2795 |
|  | 4h | Bitcoin only | 36.11% | 50.97% | 36 | 46.67% | 50.97% | 15 |
| V | 12h | All coins | 45.22% | 46.74% | 1913 | 41.59% | 46.74% | 856 |
|  | 12h | Bitcoin only | 46.67% | 50.20% | 15 | 62.50% | 50.20% | 8 |
| VI | 1d | All coins | 41.55% | 44.26% | 893 | 41.47% | 44.26% | 340 |
|  | 1d | Bitcoin only | 80.00% | 50.00% | 5 | 100.00% | 50.00% | 2 |
| VII | 3d | All coins | 45.21% | 40.16% | 261 | 37.23% | 40.16% | 94 |
|  | 3d | Bitcoin only | 100.00% | 51.52% | 1 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 49.40% (base 49.05%, n=100742).

Cells with n below 100 are not claimable: 1h Bitcoin only With (n=83); 4h Bitcoin only Without (n=36); 4h Bitcoin only With (n=15); 12h Bitcoin only Without (n=15); 12h Bitcoin only With (n=8); 1d Bitcoin only Without (n=5); 1d Bitcoin only With (n=2); 3d All coins With (n=94); 3d Bitcoin only Without (n=1); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 50.38%, against 48.51% without it — a difference of +1.87 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 1.33 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+2.61pp, n=38868), 1h (+0.26pp, n=10242), and trailed at 4h (-0.03pp, n=2795), 12h (-3.63pp, n=856), 1d (-0.08pp, n=340), 3d (-7.98pp, n=94).
With 53,195 pooled WITH cases the checklist gives a small edge here: WITH beats WITHOUT by 1.87 points and sits above the base rate — but the edge is thin, and the pooled row double-counts one move at up to six timeframes.

### Why traders believe it

The story is a shock. A long falling candle, then a jump, then a long rising candle: the market changes its mind completely between one session and the next. Traders who use this pattern are betting that a move that violent leaves the old direction behind.

Violent moves cut both ways. A jump up after a fall is also what a short squeeze looks like, and squeezes reverse fast when the buying runs out.

### Three real examples

![B12 winner 1](v2-charts/B12/winner1.png)
*SUSHI, 1h candles, 2025-03-11 15:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, breakouts below the 50-trading day moving average result in the best performance. Price rose +3.00% over the next four candles.*

![B12 winner 2](v2-charts/B12/winner2.png)
*OG, 15m candles, 2025-09-12 17:45 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, breakouts below the 50-trading day moving average result in the best performance. Price rose +3.00% over the next four candles.*

![B12 loser](v2-charts/B12/loser.png)
*AMP, 4h candles, 2025-10-20 00:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 50.38% against a base rate of 49.05% (n=53195). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's strict gap between the two bodies cannot happen in crypto, where one candle opens where the last closed. The retest uses the adapted form already used in the old test.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B13 — Tweezer Bottom

![B13 schematic](v2-charts/B13/schematic.png)

Two adjacent candles after a decline that print the same (or nearly the same) low — sellers test one price twice and cannot push through it. Two sessions in a row bottom at the same price. The claim is that sellers tested one price twice and could not push through it, so that price is a floor.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–3, 5; Bulkowski set conditions 4, 6–7.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Bulkowski; tested separately, not in the WITH test)
- **Colour and body size are NOT part of the definition; the matching extreme is the definition. More than two candles may share the low (Nison).** (Gate, Nison; not testable as written)
- **Tweezer bottoms that appear within a third of the yearly low perform best (Bulkowski, p.832).** (Factor, Bulkowski)
- **Tweezer bottoms within a third of the yearly high tend to act as reversals most often (Bulkowski, p.834).** (Factor, Bulkowski; tested as a variant arm only, not in the WITH test)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 3 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: 'Where a level already exists' beyond the L3 proxy (which level counts is not specified); 'colour and body size are NOT part of the definition; the matching extreme is the definition' — States what is NOT part of the definition; no positive OHLCV rule to apply.

'tweezer bottoms within a third of the yearly high tend to act as reversals most often' is not part of the WITH test — v2.1: opposite-direction tidbit — moved to variant arm 'bearish_tweezer_bottom_at_high'; not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** The sources disagree twice on the tweezer bottom. First, on size: Nison says colour and size are not part of the definition, while Bulkowski says to select tall candles for the best performance. Both were tested and both are untestable — the definition arm has 3 cases (33.33% up) and the tall arm 1 case (0.00% up) — so the WITH test above does not filter on size. Second, on the yearly high: Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — tweezer bottoms within a third of the yearly high tend to act as reversals — was tested as a separate variant arm entering short. It won 49.43% of the time it fell (n=8,133) against a base rate of 50.95% for falling, so the reversal reading loses.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 48.85% | 49.05% | 1069740 | 49.69% | 49.05% | 329887 |
| II | 15m | All coins | 48.98% | 49.26% | 760827 | 49.55% | 49.26% | 240952 |
|  | 15m | Bitcoin only | 52.26% | 50.38% | 4962 | 52.55% | 50.38% | 862 |
| III | 1h | All coins | 49.14% | 48.95% | 217985 | 50.48% | 48.95% | 66810 |
|  | 1h | Bitcoin only | 52.55% | 50.63% | 1176 | 57.44% | 50.63% | 195 |
| IV | 4h | All coins | 48.75% | 48.02% | 58795 | 50.73% | 48.02% | 15117 |
|  | 4h | Bitcoin only | 47.83% | 50.97% | 276 | 53.85% | 50.97% | 39 |
| V | 12h | All coins | 46.94% | 46.74% | 18882 | 48.66% | 46.74% | 4379 |
|  | 12h | Bitcoin only | 49.33% | 50.20% | 75 | 55.56% | 50.20% | 9 |
| VI | 1d | All coins | 39.99% | 44.26% | 10028 | 37.68% | 44.26% | 2216 |
|  | 1d | Bitcoin only | 55.56% | 50.00% | 45 | 66.67% | 50.00% | 6 |
| VII | 3d | All coins | 38.10% | 40.16% | 3223 | 41.65% | 40.16% | 413 |
|  | 3d | Bitcoin only | 60.00% | 51.52% | 15 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 49.74% (base 49.05%, n=683707).

Cells with n below 100 are not claimable: 4h Bitcoin only With (n=39); 12h Bitcoin only Without (n=75); 12h Bitcoin only With (n=9); 1d Bitcoin only Without (n=45); 1d Bitcoin only With (n=6); 3d Bitcoin only Without (n=15); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 49.69%, against 48.85% without it — a difference of +0.84 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.64 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+0.57pp, n=240952), 1h (+1.34pp, n=66810), 4h (+1.98pp, n=15117), 12h (+1.72pp, n=4379), 3d (+3.55pp, n=413), and trailed at 1d (-2.31pp, n=2216).
With 329,887 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits above the base rate with the checklist.

### Why traders believe it

The story is about a floor that holds twice. Sellers test a price, fail, test it again, and fail again. Two failures at the same price feel like evidence that buyers are defending that level.

Two tests at the same price also happen by chance whenever a market goes sideways. Bulkowski's tests found tweezer bottoms acting as bearish continuations 52% of the time — close to random on their own, which is why the textbook wants a sustained fall before them.

### Three real examples

![B13 winner 1](v2-charts/B13/winner1.png)
*PORTAL, 15m candles, 2025-12-15 18:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, tweezer bottoms that appear within a third of the yearly low perform best. Price rose +3.00% over the next four candles.*

![B13 winner 2](v2-charts/B13/winner2.png)
*LSK, 1h candles, 2025-12-26 08:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, tweezer bottoms that appear within a third of the yearly low perform best. Price rose +3.00% over the next four candles.*

![B13 loser](v2-charts/B13/loser.png)
*ILV, 1h candles, 2026-07-30 13:00 UTC. Checklist not met — failed: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 49.69% against a base rate of 49.05% (n=329887). That is the result; everything else in this chapter is commentary on it.
- The WITH rows at every timeframe rest on at least 100 cases, but most Bitcoin-only cells are far smaller — do not read the Bitcoin-only rows as evidence on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Bulkowski's tests found tweezer bottoms acting as bearish continuations 52% of the time — close to random on their own.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B14 — Rising Three Methods

![B14 schematic](v2-charts/B14/schematic.png)

Five candles in an uptrend: a long bullish candle, three small candles drifting lower but staying inside the first candle's range, then a long bullish candle closing above the first candle's close — a pause, then the uptrend resumes. This is a continuation pattern, not a reversal: the market is already rising, pauses for three small sessions that drift lower but stay inside the first long candle's range, then a long rising candle resumes the climb. The claim is that the pause was profit-taking, not a turn.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1, 3–4, 6–7; Bulkowski set conditions 2, 5, 8–11.

- **Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Bulkowski)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison; does not apply to this pattern)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Middle candles must stay wholly inside the first candle's high-to-low range; any close outside it invalidates the pattern.** (Gate, Bulkowski)
- **Final candle must close above the first candle's close (Nison) — some summaries state above the first candle's high; sources disagree on close-vs-high.** (Gate, Nison)
- **Middle candles are usually bearish and their closes drift lower; the textbook standard is three middle candles, though two or four are accepted by some summaries as long as they stay inside the first range.** (Gate, Nison; not testable as written)
- **Trade this candle only when the primary trend is up (Bulkowski, p.638).** (Gate, Bulkowski)
- **Tall shadows on the last candle tend to outperform (Bulkowski, p.637).** (Factor, Bulkowski)
- **Shape: Bulkowski's config has candles 2 and 4 black, day 3 any colour (Bulkowski, identification guidelines).** (Gate, Bulkowski)
- **Volume pattern: volume during the three middle candles is typically LOWER than the first candle's volume (Bulkowski, pp.637-638).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 8 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
No location condition applies to this pattern: the textbook sets no requirement about where it forms.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: 'middle candles are usually bearish and their closes drift lower; the textbook standard is three middle candles' — No exact OHLCV rule stated in sources checked; no rule invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test used the stricter above-the-first-high form for the final candle.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 48.53% | 49.05% | 68 | 40.00% | 49.05% | 5 |
| II | 15m | All coins | 54.10% | 49.26% | 61 | 50.00% | 49.26% | 4 |
|  | 15m | Bitcoin only | — | 50.38% | 0 | — | 50.38% | 0 |
| III | 1h | All coins | 0.00% | 48.95% | 4 | — | 48.95% | 0 |
|  | 1h | Bitcoin only | — | 50.63% | 0 | — | 50.63% | 0 |
| IV | 4h | All coins | 0.00% | 48.02% | 2 | 0.00% | 48.02% | 1 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | 0.00% | 46.74% | 1 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | — | 44.26% | 0 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | — | 40.16% | 0 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 66.67% (base 49.05%, n=15).

Cells with n below 100 are not claimable: Pooled All coins Without (n=68); Pooled All coins With (n=5); 15m All coins Without (n=61); 15m All coins With (n=4); 15m Bitcoin only Without (n=0); 15m Bitcoin only With (n=0); 1h All coins Without (n=4); 1h All coins With (n=0); 1h Bitcoin only Without (n=0); 1h Bitcoin only With (n=0); 4h All coins Without (n=2); 4h All coins With (n=1); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=1); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=0); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 40.00%, against 48.53% without it — a difference of -8.53 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 9.05 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at none, and trailed at 15m (-4.10pp, n=4). At 1h, 12h, 1d, 3d there were no WITH cases.
With only 5 pooled WITH cases the pattern is nearly untestable: the table above is the evidence, and no claim can rest on it.

### Why traders believe it

The story is about a pause, not a turn. The market is rising, takes three small sessions to breathe, and then carries on. The middle candles must stay inside the first candle's range — if they break out of it, the pause is not a pause any more.

Continuation patterns are psychologically easier to believe than reversals: you are betting that what was happening keeps happening. The catch is that a pause in a rise and the start of a fall look identical for three candles.

### Three real examples

![B14 winner 1](v2-charts/B14/winner1.png)
*XNO, 15m candles, 2025-02-13 02:00 UTC. Checklist met: prior uptrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, middle candles must stay wholly inside the first candle's high-to-low range; any close outside it invalidates the pattern, final candle must close above the first candle's close — some summaries state above the first candle's high; sources disagree on close-vs-high, trade this candle only when the primary trend is up, tall shadows on the last candle tend to outperform, shape, volume pattern. Price rose +1.69% over the next four candles.*

No winning example with the full checklist exists in the data: the checklist leaves only 5 pooled WITH cases, of which 2 rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.

![B14 loser](v2-charts/B14/loser.png)
*CRV, 1h candles, 2026-06-25 21:00 UTC. Checklist not met — failed: prior uptrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, trade this candle only when the primary trend is up, tall shadows on the last candle tend to outperform. Price fell -1.74% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 40.00% against a base rate of 49.05% (n=5). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at every timeframe rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Nison states the final candle closes above the first candle's close; some summaries state above the first candle's high. The old test used the stricter above-the-high form. The retest follows Nison's close form. An earlier count also used the wrong direction for the first candle on two timeframes; the numbers here use the corrected definition.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B15 — Concealing Baby Swallow

![B15 schematic](v2-charts/B15/schematic.png)

Four black candles in a downtrend: two black marubozu, a third black candle that gaps down but trades back up into the prior body (long upper shadow), and a fourth black candle that completely engulfs the third, shadows included — read traditionally as a bullish reversal despite four black candles. Four black candles in a row, read — surprisingly — as a bullish sign. The claim is that the fourth candle, which swallows the third candle whole including its long upper shadow, shows sellers overreaching at the end of a fall. Bulkowski's own tests found the opposite: in rising markets it kept falling 75% of the time, and he ranks it 101st of 103 patterns.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

- **Price had been falling for a while before the pattern — down over both the last 5 candles and the last 10 candles, with a fall at least half the usual size for that coin and timeframe.** (Gate, Nison)
- **Confirmation: the next candle after the pattern closed further in the pattern's direction, above the pattern's closing price.** (Gate, Nison)
- **First two candles must be black marubozu (long bodies with tiny or no shadows).** (Gate, Nison)
- **Third candle gaps down at the open, then trades up into the second candle's body, leaving a long upper shadow; it still closes black.** (Factor, Nison)
- **Fourth candle must engulf the third candle INCLUDING its shadows (open at/above the third high, close at/below the third low).** (Gate, Nison)

Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.

No location condition applies to this pattern: the textbook sets no requirement about where it forms.

Some textbook wording could not be tested at all: Gap-down open of the third candle — structurally impossible in crypto (adapted form already used in the old test).

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 51.39% | 49.05% | 2483 | 52.40% | 49.05% | 250 |
| II | 15m | All coins | 51.95% | 49.26% | 1919 | 51.29% | 49.26% | 232 |
|  | 15m | Bitcoin only | 66.67% | 50.38% | 9 | — | 50.38% | 0 |
| III | 1h | All coins | 52.37% | 48.95% | 422 | 66.67% | 48.95% | 18 |
|  | 1h | Bitcoin only | 40.00% | 50.63% | 5 | — | 50.63% | 0 |
| IV | 4h | All coins | 45.83% | 48.02% | 96 | — | 48.02% | 0 |
|  | 4h | Bitcoin only | 100.00% | 50.97% | 2 | — | 50.97% | 0 |
| V | 12h | All coins | 50.00% | 46.74% | 24 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | 9.52% | 44.26% | 21 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | 0.00% | 40.16% | 1 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 52.40% (base 49.05%, n=250).

Cells with n below 100 are not claimable: 15m Bitcoin only Without (n=9); 15m Bitcoin only With (n=0); 1h All coins With (n=18); 1h Bitcoin only Without (n=5); 1h Bitcoin only With (n=0); 4h All coins Without (n=96); 4h All coins With (n=0); 4h Bitcoin only Without (n=2); 4h Bitcoin only With (n=0); 12h All coins Without (n=24); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=21); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=1); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 52.40%, against 51.39% without it — a difference of +1.01 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat +3.35 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+14.30pp, n=18), and trailed at 15m (-0.66pp, n=232).
With 250 pooled WITH cases the improvement is real in the data, but it is small: the pattern with the checklist still wins barely more often than the base rate.

### Why traders believe it

The story is hard to believe on its face: four black candles, and the textbook calls it bullish. The argument is that the fourth candle swallowing the third — long upper shadow and all — shows the sellers finally overreaching at the end of a fall.

Belief is not the issue here; the numbers are. Bulkowski found this pattern continued downward 75% of the time in rising markets and ranked it 101st of 103. The textbook label and the textbook data point in opposite directions, and the table below sides with the data.

### Three real examples

![B15 winner 1](v2-charts/B15/winner1.png)
*QKC, 15m candles, 2025-02-05 10:00 UTC. Checklist met: a sustained fall beforehand, fourth candle must engulf the third candle INCLUDING its shadows (open at/above the third high, close at/below the third low).. Price rose +2.28% over the next four candles.*

![B15 winner 2](v2-charts/B15/winner2.png)
*DYM, 1h candles, 2025-04-06 20:00 UTC. Checklist met: a sustained fall beforehand, fourth candle must engulf the third candle INCLUDING its shadows (open at/above the third high, close at/below the third low).. Price rose +2.19% over the next four candles.*

![B15 loser](v2-charts/B15/loser.png)
*AUDIO, 4h candles, 2024-05-26 00:00 UTC. Checklist not met — failed: fourth candle must engulf the third candle INCLUDING its shadows (open at/above the third high, close at/below the third low).. Price fell -2.76% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 52.40% against a base rate of 49.05% (n=250). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 1h, 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Bulkowski found this pattern continued downward 75% of the time in rising markets (rank 101 of 103), contradicting the bullish label. The shape is unchanged.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B16 — Mat Hold (bullish)

![B16 schematic](v2-charts/B16/schematic.png)

Five candles in an uptrend: a long white candle, a small black candle that gaps up above the first body, two more small candles drifting lower but holding above the middle of the first body, then a long white candle closing above the highs of the reaction candles — a pause on a raised platform, then resumption. This is a continuation pattern: the market is already rising, the next candle jumps up to a higher platform, a few small sessions drift lower without giving the platform back, then a long rising candle resumes the climb. The claim is that the pause happened on raised ground.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–7; Bulkowski set conditions 8–10.

- **Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison; does not apply to this pattern)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Second candle's small black body gaps up above the first body (the upside gap / rising window is the defining difference from Rising Three Methods).** (Factor, Nison; not testable as written)
- **Middle (reaction) candles drift lower but their bodies hold above the middle of the first body (some summaries: above the first candle's low).** (Gate, Nison)
- **Fifth candle opens above the prior close and closes above the highs of the three reaction candles.** (Gate, Nison; not testable as written)
- **Mat hold candles taller than the median show price that moves farther than those shorter than the median (Bulkowski, p.556).** (Factor, Bulkowski)
- **Identification: the second candle is a small black candle with a HIGHER close than day 1 (Bulkowski, identification guidelines).** (Gate, Bulkowski)
- **After the mat hold completes, expect a price reversal — a short dip right after the 5th candle before the eventual upward breakout (Bulkowski, pp.554, 558).** (Factor, Bulkowski; not testable as written)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 4 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
No location condition applies to this pattern: the textbook sets no requirement about where it forms.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: Gap-up of the second body — structurally impossible in crypto; Exact floor of the pullback is stated two ways in sources checked (above the middle of the first body vs above the first candle's low) — disagreement recorded, no threshold invented; 'second candle's small black body gaps up above the first body' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented; 'fifth candle opens above the prior close and closes above the highs of the three reaction candles' — Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close); 'after the mat hold completes, expect a price reversal — a short dip right after the 5th candle before the eventual upward breakout' — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply. The old test required the fifth candle to close above the first candle's high, which is stricter than the textbook's bar of closing above the reaction highs.

**Where the sources disagree.** The contract and the old test require the middle candles to close strictly lower one after another; Bulkowski's identification guidelines say day 3 is any colour. Both forms were tested and both are untestable — the strict form has 1 case (0.00% up) and the any-colour form 9 cases (44.44% up) — so the WITH test above keeps the strict form.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 42.96% | 49.05% | 284 | 0.00% | 49.05% | 1 |
| II | 15m | All coins | 45.74% | 49.26% | 188 | 0.00% | 49.26% | 1 |
|  | 15m | Bitcoin only | 50.00% | 50.38% | 4 | — | 50.38% | 0 |
| III | 1h | All coins | 46.15% | 48.95% | 52 | — | 48.95% | 0 |
|  | 1h | Bitcoin only | 100.00% | 50.63% | 1 | — | 50.63% | 0 |
| IV | 4h | All coins | 42.86% | 48.02% | 14 | — | 48.02% | 0 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | 14.81% | 46.74% | 27 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | 100.00% | 44.26% | 2 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | 0.00% | 40.16% | 1 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 0.00% (base 49.05%, n=1).

Cells with n below 100 are not claimable: Pooled All coins With (n=1); 15m All coins With (n=1); 15m Bitcoin only Without (n=4); 15m Bitcoin only With (n=0); 1h All coins Without (n=52); 1h All coins With (n=0); 1h Bitcoin only Without (n=1); 1h Bitcoin only With (n=0); 4h All coins Without (n=14); 4h All coins With (n=0); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=27); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=2); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=1); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 0.00%, against 42.96% without it — a difference of -42.96 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 49.05 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at none, and trailed at 15m (-45.74pp, n=1). At 1h, 4h, 12h, 1d, 3d there were no WITH cases.
With only 1 pooled WITH cases the pattern is nearly untestable: the table above is the evidence, and no claim can rest on it.

### Why traders believe it

The story is a pause on raised ground. The second candle jumps up to a higher platform, the next few sessions drift lower without giving the platform back, and the fifth candle resumes the climb. The gap up is what separates this from the Rising Three Methods: the pause happens higher, not inside the first candle.

The shape is intricate — five candles, a gap, a floor that two sources describe differently — and intricate shapes are rare. Rare shapes give small samples, and small samples give noisy answers.

### Three real examples

No winning example with the full checklist exists in the data: the checklist leaves only 1 pooled WITH case, of which 0 rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.

No winning example with the full checklist exists in the data: the checklist leaves only 1 pooled WITH case, of which 0 rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.

![B16 loser](v2-charts/B16/loser.png)
*ARK, 4h candles, 2025-05-14 08:00 UTC. Checklist not met — failed: prior uptrend sustained over both the 5-bar window AND the 10-bar window, middle candles drift lower but their bodies hold above the middle of the first body, identification. Price fell -3.13% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 0.00% against a base rate of 49.05% (n=1). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at every timeframe rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook states the fifth candle closes above the reaction highs; the old test required above the first candle's high, which is stricter. The shape keeps the stricter close. The pullback floor is also stated two ways in the sources checked — above the middle of the first body, or above the first candle's low — and no threshold was invented.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B17 — Bullish Separating Lines

![B17 schematic](v2-charts/B17/schematic.png)

Two candles in an uptrend: a black candle against the rise, then a white candle that opens at the same price as the black candle's open and closes higher — from one shared open the two bodies separate in opposite directions, and the bulls regain control. This is a continuation pattern in a rising market: a black candle pushes against the rise, then a white candle opens at exactly the same price as the black candle's open and closes higher. The claim is that, given the same starting price, buyers won the session.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6; Bulkowski set condition 7.

- **Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison; does not apply to this pattern)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Second candle must be a bullish belt hold — it opens on the low of the session (very small lower shadow) — and a long body.** (Gate, Nison)
- **Same open: the second candle opens at (gaps up to) the first candle's open.** (Factor, Nison; not testable as written)
- **Bullish separating lines within a third of the yearly high tend to act as continuations (Bulkowski, pp.656-657).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 3 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
No location condition applies to this pattern: the textbook sets no requirement about where it forms.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: Same-open leg — vacuous in crypto (open equals prior close by construction); 'same open' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 46.08% | 49.05% | 931112 | 49.32% | 49.05% | 659 |
| II | 15m | All coins | 46.21% | 49.26% | 659605 | 50.38% | 49.26% | 530 |
|  | 15m | Bitcoin only | 48.18% | 50.38% | 5261 | 62.07% | 50.38% | 29 |
| III | 1h | All coins | 46.23% | 48.95% | 193638 | 44.55% | 48.95% | 101 |
|  | 1h | Bitcoin only | 48.47% | 50.63% | 1271 | 57.14% | 50.63% | 7 |
| IV | 4h | All coins | 45.29% | 48.02% | 51333 | 40.00% | 48.02% | 15 |
|  | 4h | Bitcoin only | 47.32% | 50.97% | 336 | 100.00% | 50.97% | 1 |
| V | 12h | All coins | 45.01% | 46.74% | 16676 | 66.67% | 46.74% | 6 |
|  | 12h | Bitcoin only | 47.71% | 50.20% | 109 | — | 50.20% | 0 |
| VI | 1d | All coins | 40.23% | 44.26% | 7783 | 42.86% | 44.26% | 7 |
|  | 1d | Bitcoin only | 47.06% | 50.00% | 51 | — | 50.00% | 0 |
| VII | 3d | All coins | 39.00% | 40.16% | 2077 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | 50.00% | 51.52% | 12 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 45.27% (base 49.05%, n=61325).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=29); 1h Bitcoin only With (n=7); 4h All coins With (n=15); 4h Bitcoin only With (n=1); 12h All coins With (n=6); 12h Bitcoin only With (n=0); 1d All coins With (n=7); 1d Bitcoin only Without (n=51); 1d Bitcoin only With (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=12); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 49.32%, against 46.08% without it — a difference of +3.24 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 0.27 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+4.17pp, n=530), 12h (+21.66pp, n=6), 1d (+2.63pp, n=7), and trailed at 1h (-1.68pp, n=101), 4h (-5.29pp, n=15). At 3d there were no WITH cases.
With 659 pooled WITH cases the checklist gives a small edge here: WITH beats WITHOUT by 3.24 points and sits above the base rate — but the edge is thin, and the pooled row double-counts one move at up to six timeframes.
The pooled gain rests mostly on the 15-minute timeframe (+4.17pp); the 1-hour arm got worse with the checklist (-1.68pp), and the 4h, 12h, 1d, 3d arms have 15 or fewer WITH cases each.

### Why traders believe it

The story is about a fair fight from the same starting price. The black candle and the white candle open at the same price; one session the sellers win from there, the next session the buyers win. The claim is that the second win, in a rising market, shows who is in charge.

The shape depends on the shared open, and in crypto the shared open is automatic — every candle opens where the last one closed. That makes the pattern easy to find and, arguably, less meaningful than it is in a market with real gaps.

### Three real examples

![B17 winner 1](v2-charts/B17/winner1.png)
*PROM, 1h candles, 2025-09-14 12:00 UTC. Checklist met: prior uptrend sustained over both the 5-bar window AND the 10-bar window, second candle must be a bullish belt hold — it opens on the low of the session — and a long body, bullish separating lines within a third of the yearly high tend to act as continuations. Price rose +3.01% over the next four candles.*

![B17 winner 2](v2-charts/B17/winner2.png)
*DASH, 15m candles, 2025-11-07 02:30 UTC. Checklist met: prior uptrend sustained over both the 5-bar window AND the 10-bar window, second candle must be a bullish belt hold — it opens on the low of the session — and a long body, bullish separating lines within a third of the yearly high tend to act as continuations. Price rose +2.86% over the next four candles.*

![B17 loser](v2-charts/B17/loser.png)
*HOT, 4h candles, 2025-12-28 04:00 UTC. Checklist not met — failed: second candle must be a bullish belt hold — it opens on the low of the session — and a long body, bullish separating lines within a third of the yearly high tend to act as continuations. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 49.32% against a base rate of 49.05% (n=659). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The same-open leg is automatic in crypto, where one candle opens where the last closed, so it adds nothing to the test.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B18 — Bullish Belt Hold

![B18 schematic](v2-charts/B18/schematic.png)

One long white candle after a decline that opens at (or within a few ticks of) its low and runs higher for the rest of the session, with almost no lower shadow — one side grabs the market from the first trade and pushes it the whole session. One long white candle that opens at its low and climbs for the whole session, with almost no tail below. The claim is that buyers grabbed the market from the first trade and never let go.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–5; Bulkowski set conditions 6–8.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **The longer the belt-hold candle, the more significant it becomes; belt holds are also more important if they have not appeared for a while.** (Factor, Nison; not testable as written)
- **Belt holds that appear within a third of the yearly low perform best (Bulkowski, p.130).** (Factor, Bulkowski)
- **Belt hold candles taller than the median have post-breakout performance significantly better (Bulkowski, p.131).** (Factor, Bulkowski)
- **Tall upper shadows outperform (Bulkowski, p.131).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: 'At a low price area' beyond the L3 proxy (which area counts is not specified); 'Has not appeared for a while' (recency) — no threshold stated in sources checked; not tested; 'the longer the belt-hold candle, the more significant it becomes; belt holds are also more important if they have not appeared for a while' — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 46.42% | 49.05% | 386798 | 47.79% | 49.05% | 5551 |
| II | 15m | All coins | 46.14% | 49.26% | 316067 | 47.84% | 49.26% | 4703 |
|  | 15m | Bitcoin only | 51.21% | 50.38% | 1326 | 43.75% | 50.38% | 16 |
| III | 1h | All coins | 47.37% | 48.95% | 55167 | 48.82% | 48.95% | 762 |
|  | 1h | Bitcoin only | 50.00% | 50.63% | 248 | 66.67% | 50.63% | 3 |
| IV | 4h | All coins | 48.57% | 48.02% | 11322 | 39.19% | 48.02% | 74 |
|  | 4h | Bitcoin only | 40.43% | 50.97% | 47 | — | 50.97% | 0 |
| V | 12h | All coins | 49.24% | 46.74% | 2577 | 20.00% | 46.74% | 10 |
|  | 12h | Bitcoin only | 36.36% | 50.20% | 11 | — | 50.20% | 0 |
| VI | 1d | All coins | 50.73% | 44.26% | 1293 | 0.00% | 44.26% | 2 |
|  | 1d | Bitcoin only | 66.67% | 50.00% | 3 | — | 50.00% | 0 |
| VII | 3d | All coins | 46.24% | 40.16% | 372 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | 100.00% | 51.52% | 2 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 47.43% (base 49.05%, n=236492).

Cells with n below 100 are not claimable: 15m Bitcoin only With (n=16); 1h Bitcoin only With (n=3); 4h All coins With (n=74); 4h Bitcoin only Without (n=47); 4h Bitcoin only With (n=0); 12h All coins With (n=10); 12h Bitcoin only Without (n=11); 12h Bitcoin only With (n=0); 1d All coins With (n=2); 1d Bitcoin only Without (n=3); 1d Bitcoin only With (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=2); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 47.79%, against 46.42% without it — a difference of +1.37 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 1.26 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+1.70pp, n=4703), 1h (+1.45pp, n=762), and trailed at 4h (-9.38pp, n=74), 12h (-29.24pp, n=10), 1d (-50.73pp, n=2). At 3d there were no WITH cases.
With 5,551 pooled WITH cases the checklist helps, by 1.37 points — but WITH still sits below the base rate, so following the checklist is better than ignoring it and still worse than guessing up every time.

### Why traders believe it

The story is about control from the first trade. A belt-hold candle opens at its low and climbs all session: buyers set the price at the open and never let sellers take it back. The longer the candle, the stronger the claim.

One strong session is also what a bounce looks like. A single candle that runs higher tells you about that session; it says nothing on its own about the next four.

### Three real examples

![B18 winner 1](v2-charts/B18/winner1.png)
*AAVE, 1h candles, 2026-11-15 02:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, belt holds that appear within a third of the yearly low perform best, belt hold candles taller than the median have post-breakout performance significantly better, tall upper shadows outperform. Price rose +3.00% over the next four candles.*

![B18 winner 2](v2-charts/B18/winner2.png)
*IOTX, 15m candles, 2025-04-02 23:30 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, belt holds that appear within a third of the yearly low perform best, belt hold candles taller than the median have post-breakout performance significantly better, tall upper shadows outperform. Price rose +3.02% over the next four candles.*

![B18 loser](v2-charts/B18/loser.png)
*QI, 15m candles, 2026-09-25 16:45 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars. Price fell -3.00% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 47.79% against a base rate of 49.05% (n=5551). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- No definition discrepancy was recorded for this pattern beyond the untestable items above. The textbook's 'has not appeared for a while' (recency) condition has no stated threshold and was not tested.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B19 — Three-Line Strike (bullish)

![B19 schematic](v2-charts/B19/schematic.png)

Four candles in an uptrend: three long white candles closing higher, then a fourth long black candle that opens above the third close and closes below the first candle's open, wiping out all three white bodies in one session — read by Nison as a bullish continuation (a shakeout), not a reversal. Three long white candles, then one long black candle that wipes out all three in a single session. Nison reads it as a bullish continuation — a shakeout that clears out weak holders before the rise resumes. Bulkowski's data found the opposite more often: it behaved as a reversal. Both readings are on the record, and the test below follows Nison's reading, counting a rise over the next four candles as a win.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1, 3–6; Bulkowski set conditions 2, 7.

- **Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Bulkowski)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison; does not apply to this pattern)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Gate, Nison; tested separately, not in the WITH test)
- **Fourth (strike) candle opens at or above the third candle's close and closes below the first candle's open, covering all three white bodies.** (Factor, Nison; not testable as written)
- **First three candles each open inside the prior real body (or at least not far below it) and close higher.** (Gate, Nison; not testable as written)
- **After a downward breakout from a bullish three-line strike in an uptrend, wait 3 days before selling (Bulkowski, p.770).** (Factor, Bulkowski; not testable as written)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 2 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
No location condition applies to this pattern: the textbook sets no requirement about where it forms.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: Whether the strike is a continuation (Nison) or a reversal (Bulkowski's data) — a source disagreement on the pattern's direction, not a testable condition; the chapter must report both; 'fourth candle opens at or above the third candle's close and closes below the first candle's open' — Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test; 'first three candles each open inside the prior real body and close higher' — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition; 'after a downward breakout from a bullish three-line strike in an uptrend, wait 3 days before selling' — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** Nison requires an advance before the pattern; Bulkowski says to trade tall bullish three-line strikes in a bear market for the best performance. Both regimes were tested. In an uptrend the full checklist won 52.84% (n=299), in a bear market 58.33% (n=84). The bear market looks better by 5.49 percentage points, but on 84 cases that is not claimable, so the WITH test above keeps the uptrend.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 51.01% | 49.05% | 396 | 52.84% | 49.05% | 299 |
| II | 15m | All coins | 52.60% | 49.26% | 327 | 54.81% | 49.26% | 239 |
|  | 15m | Bitcoin only | 0.00% | 50.38% | 1 | 0.00% | 50.38% | 1 |
| III | 1h | All coins | 46.81% | 48.95% | 47 | 50.00% | 48.95% | 40 |
|  | 1h | Bitcoin only | — | 50.63% | 0 | — | 50.63% | 0 |
| IV | 4h | All coins | 38.89% | 48.02% | 18 | 37.50% | 48.02% | 16 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | 33.33% | 46.74% | 3 | 33.33% | 46.74% | 3 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | 0.00% | 44.26% | 1 | 0.00% | 44.26% | 1 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | — | 40.16% | 0 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 52.05% (base 49.05%, n=317).

Cells with n below 100 are not claimable: 15m Bitcoin only Without (n=1); 15m Bitcoin only With (n=1); 1h All coins Without (n=47); 1h All coins With (n=40); 1h Bitcoin only Without (n=0); 1h Bitcoin only With (n=0); 4h All coins Without (n=18); 4h All coins With (n=16); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=3); 12h All coins With (n=3); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=1); 1d All coins With (n=1); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=0); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 52.84%, against 51.01% without it — a difference of +1.83 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 3.79 percentage points above the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 15m (+2.21pp, n=239), 1h (+3.19pp, n=40), and trailed at 4h (-1.39pp, n=16). At 3d there were no WITH cases.
With 299 pooled WITH cases the checklist gives a small edge here: WITH beats WITHOUT by 1.83 points and sits above the base rate — but the edge is thin, and the pooled row double-counts one move at up to six timeframes.

### Why traders believe it

The story is about a shakeout. Three rising sessions, then one black candle wipes them all out — weak holders panic and sell, strong hands buy, and the rise resumes. Nison reads the wipeout as the setup, not the ending.

Bulkowski's data reads it the other way: the wipeout was more often the ending. Two respected sources disagree about the direction of the same shape, which is itself a useful fact. A pattern whose own authors disagree about it is not a pattern to lean on.

### Three real examples

![B19 winner 1](v2-charts/B19/winner1.png)
*CYBER, 1h candles, 2026-01-28 00:00 UTC. Checklist met: prior uptrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars. Price rose +2.86% over the next four candles.*

![B19 winner 2](v2-charts/B19/winner2.png)
*WOO, 15m candles, 2026-07-14 14:15 UTC. Checklist met: prior uptrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars. Price rose +3.24% over the next four candles.*

![B19 loser](v2-charts/B19/loser.png)
*BAND, 4h candles, 2026-03-27 08:00 UTC. Checklist not met — failed: prior uptrend sustained over both the 5-bar window AND the 10-bar window. Price fell -2.40% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 52.84% against a base rate of 49.05% (n=299). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 1h, 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- Nison reads this as a bullish continuation; Bulkowski's data found it more often a reversal. The shape is unchanged and the test follows Nison's reading.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B20 — Ladder Bottom

![B20 schematic](v2-charts/B20/schematic.png)

Five candles after a decline: three long black candles stepping lower, a fourth black candle with a long upper shadow (sellers push down, buyers probe up, then fail to hold it), then a white candle that opens above the fourth body and closes higher — the turn after the last push down. Three long black candles step lower, a fourth black candle spikes up and fails to hold it, then a white candle opens above the fourth candle's body and closes higher. The claim is that the last push down failed and buyers stepped in.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1, 3–7; Bulkowski set conditions 2, 8.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Bulkowski)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; does not apply to this pattern)
- **Fourth candle must carry a long upper shadow: the session trades well above the open, then fails to hold the bounce, and still finishes black.** (Gate, Nison; not testable as written)
- **Fifth candle opens above the fourth candle's real body (a rising window versus that fourth body is the clean version) and closes higher, recovering a large part of the recent fall.** (Gate, Nison; not testable as written)
- **First three candles open inside (or near) the prior real body, so the fall is a staircase, with modest shadows — bodies, not spinning tops.** (Gate, Nison; not testable as written)
- **Ladder bottom candles taller than the median show price that moves farther after the breakout (Bulkowski, pp.462-463).** (Factor, Bulkowski)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 4 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
The volume condition (condition 2) is part of the WITH test below.
The location condition (condition 3) is part of the WITH test below.
No separate confirmation condition applies: the final candle of the pattern is itself the confirmation.

Some textbook wording could not be tested at all: 'Use candle color as the entry signal in a bull market' (Bulkowski, p.467) — a regime/entry note, not an OHLCV-testable condition as stated; listed as untested, no proxy invented; 'fourth candle must carry a long upper shadow' — No exact OHLCV rule stated in sources checked; no rule invented; 'fifth candle opens above the fourth candle's real body and closes higher' — Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close); 'first three candles open inside the prior real body' — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** Nison requires a long upper shadow on the fourth candle; Bulkowski requires an upper shadow but explicitly does not require it to be tall. Both were tested and there is no difference: the long-shadow arm won 45.77% (n=3,063) and the any-shadow arm 45.91% (n=3,463), both below the base rate of 49.05%. No threshold for 'long' is stated in the sources, so the long arm uses the contract's own proxy — the fourth candle's upper shadow above the median upper shadow of the prior 20 bars.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 45.78% | 49.05% | 6392 | 45.82% | 49.05% | 3806 |
| II | 15m | All coins | 45.01% | 49.26% | 4914 | 44.90% | 49.26% | 3071 |
|  | 15m | Bitcoin only | 40.91% | 50.38% | 22 | 56.25% | 50.38% | 16 |
| III | 1h | All coins | 45.33% | 48.95% | 1125 | 46.86% | 48.95% | 621 |
|  | 1h | Bitcoin only | 0.00% | 50.63% | 3 | 0.00% | 50.63% | 2 |
| IV | 4h | All coins | 60.34% | 48.02% | 237 | 63.22% | 48.02% | 87 |
|  | 4h | Bitcoin only | 100.00% | 50.97% | 2 | 100.00% | 50.97% | 2 |
| V | 12h | All coins | 52.94% | 46.74% | 102 | 70.37% | 46.74% | 27 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | 58.33% | 44.26% | 12 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | 0.00% | 40.16% | 2 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 46.20% (base 49.05%, n=5736).

Cells with n below 100 are not claimable: 15m Bitcoin only Without (n=22); 15m Bitcoin only With (n=16); 1h Bitcoin only Without (n=3); 1h Bitcoin only With (n=2); 4h All coins With (n=87); 4h Bitcoin only Without (n=2); 4h Bitcoin only With (n=2); 12h All coins With (n=27); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=12); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=2); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 45.82%, against 45.78% without it — a difference of +0.04 percentage points — and against a base rate of 49.05%. So the checklist helped pooled, and with the checklist the pattern sat 3.23 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at 1h (+1.53pp, n=621), 4h (+2.88pp, n=87), 12h (+17.43pp, n=27), and trailed at 15m (-0.11pp, n=3071). At 1d, 3d there were no WITH cases.
With 3,806 pooled WITH cases the sample is large, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits below the base rate with the checklist.

### Why traders believe it

The story is about the last push down failing. Three falling candles, then a fourth that spikes up and cannot hold it, then a white candle that opens above the fourth body and closes higher. The turn comes after the sellers have shown they can push the price up as well as down — and still lost.

Five-candle bottoms are specific shapes, and specific shapes are rare. The sample below is small, and the 12-hour row in particular rests on a handful of cases.

### Three real examples

![B20 winner 1](v2-charts/B20/winner1.png)
*ONT, 1h candles, 2024-05-13 06:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, ladder bottom candles taller than the median show price that moves farther after the breakout. Price rose +3.01% over the next four candles.*

![B20 winner 2](v2-charts/B20/winner2.png)
*APT, 12h candles, 2025-09-26 12:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, volume of the completion candle exceeds the median volume of the prior 20 bars, pattern low sits within 2% of the lowest low of the prior 20 bars, ladder bottom candles taller than the median show price that moves farther after the breakout. Price rose +3.02% over the next four candles.*

![B20 loser](v2-charts/B20/loser.png)
*CELO, 15m candles, 2024-12-09 21:15 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars. Price fell -2.95% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 45.82% against a base rate of 49.05% (n=3806). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The sources disagree on this pattern — see the note in the checklist section above. The disagreement is part of the result, not a footnote to it.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## B21 — Meeting Lines

![B21 schematic](v2-charts/B21/schematic.png)

Two long opposite-colour candles after a decline: a long black candle, then a long white candle that gaps down at the open and rallies all the way back to close at (or very near) the first candle's close — the gap is erased in one session, but no ground inside the first body is taken. A long black candle, then a long white candle that rallies all the way back to close at the same price as the first candle's close. The gap is erased in one session, but no ground inside the first candle's body is taken. Nison calls it less forceful than the piercing line for exactly that reason.

This is a bullish pattern: it claims the price will rise next. The description above follows Steve Nison, who brought candlestick charting to the West, and Thomas Bulkowski, who tested the patterns against market data. A candle's real body is the stretch between its open and its close; its shadows (or wicks) are the stretches above and below the body, where the price went during the session but did not settle.

### The checklist

Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.

The conditions come from Nison set conditions 1–6, 10; Bulkowski set conditions 7–9.

- **Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe.** (Gate, Nison)
- **Volume of the completion candle exceeds the median volume of the prior 20 bars.** (Factor, Nison; does not apply to this pattern)
- **Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02.** (Factor, Nison)
- **Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i].** (Factor, Nison; tested separately, not in the WITH test)
- **Second candle gaps down at the open (in the same direction as the trend) before rallying back to the first close.** (Factor, Nison; not testable as written)
- **Second candle must NOT drive through the midpoint of the first candle's body — if it closes deep inside the first body it is a piercing line, not meeting lines.** (Gate, Nison; not testable as written)
- **Meeting lines that appear within a third of the yearly low perform best (Bulkowski, p.582).** (Factor, Bulkowski)
- **Reversals occur most often within a third of the yearly high in a bull market (Bulkowski, p.585).** (Factor, Bulkowski; tested as a variant arm only, not in the WITH test)
- **Trade in the direction of the breakout when it agrees with the primary trend (Bulkowski, pp.583-584).** (Factor, Bulkowski)
- **Identification (Nison/therighttrader): the 2nd candle is a real body, not a doji.** (Gate, Nison)

The WITH test below uses the full combined non-contradictory checklist: the shape plus all 5 in-main conditions above, all required at once.
Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).

The prior-trend condition (condition 1) is part of the WITH test below.
Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked.
The location condition (condition 3) is part of the WITH test below.
The confirmation condition (condition 4) is tested separately, not in the WITH test below.

Some textbook wording could not be tested at all: Gap-down open of the second candle — structurally impossible in crypto; 'After a long move into a level' beyond the L3 proxy (which level is not specified); 'second candle gaps down at the open before rallying back to the first close' — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented; 'second candle must NOT drive through the midpoint of the first candle's body — if it closes deep inside the first body it is a piercing line' — No exact OHLCV rule stated in sources checked; no rule invented.

'reversals occur most often within a third of the yearly high in a bull market' is not part of the WITH test — v2.1: opposite-direction tidbit — moved to variant arm 'bearish_meeting_lines_at_high'; not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.

The earlier shape-only test did not meet this checklist. It counted the pattern whenever the shape appeared, plus a simple check that price had moved in the expected direction over the previous five candles. It checked no volume, no location near the recent low, no sustained longer move, and no confirmation candle. The retest below counts the pattern only when the checklist above is met — shape plus the gates and factors that apply.

**Where the sources disagree.** Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — reversals occur most often within a third of the yearly high in a bull market — was tested as a separate variant arm entering short. It has a single case, which went up, so it won 0.00% of the time it fell (n=1) against a base rate of 50.95% for falling. That is untestable, and the one case weakly favours the retrace reading over the reversal reading.

### Without vs with the checklist

Win means the price closed higher four candles after the pattern completed. Base is the share of all candles in the data that rose over the next four candles — the rate you would get by guessing up every time. n counts cases after removing ties (flat outcomes). The data are 200 coins with 1,000 days of candles, at six timeframes from 15 minutes to 3 days.

| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |
|---|---|---|---|---|---|---|---|---|
| I | Pooled | All coins | 49.14% | 49.05% | 2428 | 47.55% | 49.05% | 286 |
| II | 15m | All coins | 48.73% | 49.26% | 2284 | 47.50% | 49.26% | 280 |
|  | 15m | Bitcoin only | — | 50.38% | 0 | — | 50.38% | 0 |
| III | 1h | All coins | 57.98% | 48.95% | 119 | 50.00% | 48.95% | 6 |
|  | 1h | Bitcoin only | — | 50.63% | 0 | — | 50.63% | 0 |
| IV | 4h | All coins | 42.86% | 48.02% | 21 | — | 48.02% | 0 |
|  | 4h | Bitcoin only | — | 50.97% | 0 | — | 50.97% | 0 |
| V | 12h | All coins | 66.67% | 46.74% | 3 | — | 46.74% | 0 |
|  | 12h | Bitcoin only | — | 50.20% | 0 | — | 50.20% | 0 |
| VI | 1d | All coins | — | 44.26% | 0 | — | 44.26% | 0 |
|  | 1d | Bitcoin only | — | 50.00% | 0 | — | 50.00% | 0 |
| VII | 3d | All coins | 0.00% | 40.16% | 1 | — | 40.16% | 0 |
|  | 3d | Bitcoin only | — | 51.52% | 0 | — | 51.52% | 0 |

For reference, the pooled figure using only the gate conditions was 48.88% (base 49.05%, n=1659).

Cells with n below 100 are not claimable: 15m Bitcoin only Without (n=0); 15m Bitcoin only With (n=0); 1h All coins With (n=6); 1h Bitcoin only Without (n=0); 1h Bitcoin only With (n=0); 4h All coins Without (n=21); 4h All coins With (n=0); 4h Bitcoin only Without (n=0); 4h Bitcoin only With (n=0); 12h All coins Without (n=3); 12h All coins With (n=0); 12h Bitcoin only Without (n=0); 12h Bitcoin only With (n=0); 1d All coins Without (n=0); 1d All coins With (n=0); 1d Bitcoin only Without (n=0); 1d Bitcoin only With (n=0); 3d All coins Without (n=1); 3d All coins With (n=0); 3d Bitcoin only Without (n=0); 3d Bitcoin only With (n=0).

Pooled across all coins, the full checklist won 47.55%, against 49.14% without it — a difference of -1.59 percentage points — and against a base rate of 49.05%. So the checklist hurt pooled, and with the checklist the pattern sat 1.50 percentage points below the base rate.
Across timeframes (all coins), WITH beat WITHOUT at none, and trailed at 15m (-1.23pp, n=280), 1h (-7.98pp, n=6). At 4h, 12h, 1d, 3d there were no WITH cases.
With 286 pooled WITH cases the checklist hurts here: WITH trails WITHOUT by 1.59 points and sits below the base rate.

### Why traders believe it

The story is about a gap erased. The second candle opens lower, rallies the whole session, and closes exactly where the first candle closed. The sellers' gap is gone, but no ground inside the first candle's body has been taken — which is why Nison calls this less forceful than the piercing line.

It is a pattern of almosts: almost a piercing line, almost a reversal. Almost-patterns are common in real markets, and their results, as the table shows, are close to chance.

### Three real examples

![B21 winner 1](v2-charts/B21/winner1.png)
*GLM, 15m candles, 2026-08-19 14:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, meeting lines that appear within a third of the yearly low perform best, trade in the direction of the breakout when it agrees with the primary trend, identification. Price rose +3.01% over the next four candles.*

![B21 winner 2](v2-charts/B21/winner2.png)
*QI, 1h candles, 2026-07-20 23:00 UTC. Checklist met: prior downtrend sustained over both the 5-bar window AND the 10-bar window, pattern low sits within 2% of the lowest low of the prior 20 bars, meeting lines that appear within a third of the yearly low perform best, trade in the direction of the breakout when it agrees with the primary trend, identification. Price rose +1.77% over the next four candles.*

![B21 loser](v2-charts/B21/loser.png)
*ARPA, 4h candles, 2024-06-07 20:00 UTC. Checklist not met — failed: pattern low sits within 2% of the lowest low of the prior 20 bars, meeting lines that appear within a third of the yearly low perform best, trade in the direction of the breakout when it agrees with the primary trend. Price fell -3.29% over the next four candles.*

### Caveats

- The table's headline is the pooled WITH figure: 47.55% against a base rate of 49.05% (n=286). That is the result; everything else in this chapter is commentary on it.
- Small samples: the WITH rows at 1h, 4h, 12h, 1d, 3d each rest on fewer than 100 cases, and most Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.
- The pooled row double-counts: one market move is counted at up to six timeframes, so the pooled figure is a summary across timeframes, not six independent pieces of evidence.
- The textbook's gap-down open of the second candle cannot happen in crypto, where one candle opens where the last closed.
- Win means the price rose over the next four candles; ties (flat outcomes) are removed from n. Fees, slippage and the cost of waiting for a confirmation candle are not in these numbers, and all of them would make real results worse than the table.
- A single chart proves nothing. The three examples above were picked because they show the pattern working twice and failing once; they are illustrations, not evidence. The table is the evidence.

---

## S01 — Bearish Engulfing

![S01 schematic](v2-charts/S01/schematic.png)

A small rising candle is followed by a falling candle whose body completely covers the first candle's body, after a rise. In a single session, sellers take over from buyers — the second candle wipes out all of the first candle's gains and then some.

Steve Nison, who brought candlestick charting to the West in *Japanese Candlestick Charting Techniques* (1991), and Thomas Bulkowski, in the *Encyclopedia of Candlestick Charts* (2008), both describe this as a top-reversal pattern: the sudden takeover is supposed to mark the end of the rise, with price falling next. The Groww list of candlestick patterns describes the same shape in the same terms.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Nison): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): Heavy volume on the engulfing candle — above the median volume of the prior 20 bars.
- **Factor** (Nison): The pattern forms near the recent high — its high within 2% of the highest high of the prior 20 bars.
- **Gate** (Bulkowski): Confirmation — the next candle closes lower still, below the pattern, in the predicted direction.
- **Factor** (Bulkowski): The engulfing candle should be long-bodied, and the bigger the size gap between the two bodies, the stronger the signal.
- **Factor** (Bulkowski): Patterns near the yearly low perform best — within the lowest third of the past year's range.
- **Factor** (Bulkowski): Best as an upward retracement inside a longer downtrend — price still lower than 50 bars earlier.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 49.33% | 50.95% | 1,509,507 |
| Pooled — WITH (full checklist) | 48.96% | 50.95% | 21,971 |
| 15m global — WITHOUT | 48.88% | 50.74% | 1,031,594 |
| 15m global — WITH | 48.06% | 50.74% | 15,592 |
| 15m BTC — WITHOUT | 48.12% | 49.62% | 9,211 |
| 15m BTC — WITH | 55.36% | 49.62% | 56 |
| 1h global — WITHOUT | 49.35% | 51.05% | 326,692 |
| 1h global — WITH | 49.69% | 51.05% | 4,673 |
| 1h BTC — WITHOUT | 47.51% | 49.37% | 2,385 |
| 1h BTC — WITH | 52.38% | 49.37% | 21 |
| 4h global — WITHOUT | 50.39% | 51.98% | 94,548 |
| 4h global — WITH | 53.94% | 51.98% | 1,294 |
| 4h BTC — WITHOUT | 45.51% | 49.03% | 613 |
| 4h BTC — WITH | 25.00% | 49.03% | 4 |
| 12h global — WITHOUT | 54.23% | 53.26% | 33,767 |
| 12h global — WITH | 56.86% | 53.26% | 299 |
| 12h BTC — WITHOUT | 51.23% | 49.80% | 203 |
| 12h BTC — WITH | 0.00% | 49.80% | 1 |
| 1d global — WITHOUT | 57.24% | 55.74% | 16,821 |
| 1d global — WITH | 62.34% | 55.74% | 77 |
| 1d BTC — WITHOUT | 48.15% | 50.00% | 108 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 59.41% | 59.84% | 6,085 |
| 3d global — WITH | 72.22% | 59.84% | 36 |
| 3d BTC — WITHOUT | 53.66% | 48.48% | 41 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITH, 12h BTC — WITH, 1d global — WITH, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 50.44% (base 50.95%, n = 524,663).

The checklist does not help this pattern. Pooled across all timeframes, the shape alone wins 49.33% of the time and the full checklist wins 48.96% — slightly worse, and both below the 50.95% base rate, meaning the pattern predicts a fall less often than price falls anyway. The WITH sample is large (n = 21,971), so this is not a small-sample fluke. The only bright spots are thin: the 1-day WITH cell reads 62.34%, but on just 77 cases, and the 3-day WITH cell reads 72.22% on 36 cases — neither is enough to trust.

### Why traders believe it

The story is easy to believe. Buyers have been in charge, pushing price up. Then one session opens higher and sellers overwhelm them so completely that the candle swallows the previous day's whole body. Anyone who bought near the top is suddenly losing money, and the fear is that they will all rush for the exit at once, pushing price down further.

That story assumes the sellers in that one candle are a new, committed force rather than a brief burst of profit-taking. A single strong session can just as easily be noise inside an uptrend that resumes the next day — which is what the table suggests happens about as often as not.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S01 winner 1](v2-charts/S01/winner1.png)

*Winner 1 — NEO, 15m candles, 10 April 2025, 15:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); L3 (the pattern forming near the recent high); S01-S1 (the engulfing candle being long-bodied); S01-S2 (the pattern sitting in the lowest third of the past year's range); S01-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S01 winner 2](v2-charts/S01/winner2.png)

*Winner 2 — ALGO, 1h candles, 12 November 2025, 14:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); L3 (the pattern forming near the recent high); S01-S1 (the engulfing candle being long-bodied); S01-S2 (the pattern sitting in the lowest third of the past year's range); S01-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 3.99% — the direction the pattern predicts.*

![S01 loser](v2-charts/S01/loser.png)

*Loser — MAV, 4h candles, 19 December 2025, 08:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); L3 (the pattern forming near the recent high); S01-S1 (the engulfing candle being long-bodied); S01-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The WITH figures rest on the checklist as tested here, including proxies the textbooks never stated numerically — for example, 'near the recent high' was tested as within 2% of the 20-bar high, and 'heavy volume' as above the 20-bar median. A different proxy could give a different number.
- Bulkowski's 'within a third of the yearly low' tip sits oddly with a top-reversal pattern, and the retest keeps it as a factor exactly as stated rather than resolving the tension.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S02 — Bearish Belt Hold

![S02 schematic](v2-charts/S02/schematic.png)

A single long red candle that opens at the high of the session and closes near the low, with little to no upper shadow, after an uptrend. Sellers control the whole session from the open — there is no point in the candle where buyers manage to push price up.

Thomas Bulkowski describes this bearish belt hold in the *Encyclopedia of Candlestick Charts* (2008) as a reversal pattern, and the Groww list of candlestick patterns describes the same shape. The claim is that a full session of selling, starting from the very top, shows buyers have given up and price should keep falling.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): The pattern forms near the recent high — its high within 2% of the highest high of the prior 20 bars.
- **Gate** (Nison): Confirmation — price crosses below the close before the belt-hold candle, with the next candle closing lower still.
- **Factor** (Bulkowski): Patterns within a third of the yearly low act as reversals most often.
- **Factor** (Bulkowski): Breakouts below the 50-bar moving average tend to outperform.

Bulkowski sets no volume condition for this pattern, so volume is not on the checklist.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 48.14% | 50.95% | 368,847 |
| Pooled — WITH (full checklist) | 45.57% | 50.95% | 47,168 |
| 15m global — WITHOUT | 47.69% | 50.74% | 302,121 |
| 15m global — WITH | 45.28% | 50.74% | 40,531 |
| 15m BTC — WITHOUT | 47.52% | 49.62% | 1,271 |
| 15m BTC — WITH | 45.74% | 49.62% | 94 |
| 1h global — WITHOUT | 49.09% | 51.05% | 51,150 |
| 1h global — WITH | 46.44% | 51.05% | 5,571 |
| 1h BTC — WITHOUT | 50.67% | 49.37% | 225 |
| 1h BTC — WITH | 44.44% | 49.37% | 18 |
| 4h global — WITHOUT | 50.08% | 51.98% | 10,659 |
| 4h global — WITH | 51.17% | 51.98% | 940 |
| 4h BTC — WITHOUT | 45.83% | 49.03% | 48 |
| 4h BTC — WITH | 50.00% | 49.03% | 2 |
| 12h global — WITHOUT | 62.80% | 53.26% | 3,051 |
| 12h global — WITH | 64.77% | 53.26% | 88 |
| 12h BTC — WITHOUT | 61.54% | 49.80% | 13 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 61.92% | 55.74% | 1,468 |
| 1d global — WITH | 37.93% | 55.74% | 29 |
| 1d BTC — WITHOUT | 50.00% | 50.00% | 4 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 55.03% | 59.84% | 398 |
| 3d global — WITH | 88.89% | 59.84% | 9 |
| 3d BTC — WITHOUT | 0.00% | 48.48% | 2 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 48.78% (base 50.95%, n = 214,452).

The checklist makes this pattern worse, not better. Pooled, the shape alone wins 48.14% of the time and the full checklist wins 45.57% — a drop of 2.57 percentage points, on a large WITH sample (n = 47,168), and both are below the 50.95% base rate. The 12-hour and 1-day WITHOUT cells look strong (62.80% and 61.92%), but their WITH versions rest on 88 and 29 cases, far too few to claim anything. On the evidence here, adding the textbook conditions filters out the better cases rather than the worse ones.

### Why traders believe it

The appeal is the completeness of the selling: not a wobble, but a whole session where sellers never let go. If buyers cannot even lift price off the open, the reasoning goes, nobody is left to defend the rally, and the next sessions should belong to sellers too.

But a long red candle after a rise is also exactly what profit-taking looks like. Traders who bought lower sell into strength, price drops for a session, and the uptrend resumes. A single candle cannot tell you whether the sellers are a new trend or the old buyers cashing in.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S02 winner 1](v2-charts/S02/winner1.png)

*Winner 1 — RUNE, 15m candles, 23 February 2026, 00:15 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S02-S1 (the pattern sitting in the lowest third of the past year's range); S02-S2 (the close sitting below the 50-bar moving average). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S02 winner 2](v2-charts/S02/winner2.png)

*Winner 2 — SLP, 1h candles, 31 July 2025, 10:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S02-S1 (the pattern sitting in the lowest third of the past year's range); S02-S2 (the close sitting below the 50-bar moving average). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S02 loser](v2-charts/S02/loser.png)

*Loser — MANTA, 4h candles, 16 December 2024, 08:00 UTC. The checklist was not met: it failed L3 (the pattern forming near the recent high); S02-S1 (the pattern sitting in the lowest third of the past year's range). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The WITH figures rest on the checklist as tested here, including proxies the textbooks never stated numerically — 'near the recent high' was tested as within 2% of the 20-bar high.
- The 12-hour and 1-day cells look strong for the shape alone, but their WITH samples (88 and 29 cases) are far too small to support a claim.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S03 — Three Black Crows

![S03 schematic](v2-charts/S03/schematic.png)

Three consecutive long red candles, each opening inside the previous candle's body and closing lower, near its low, after an uptrend. Sellers win three sessions in a row, each one closing weaker than the last.

Thomas Bulkowski, in the *Encyclopedia of Candlestick Charts* (2008), and Steve Nison, in *Japanese Candlestick Charting Techniques* (1991), both describe the three black crows as a top-reversal pattern, and the Groww list of candlestick patterns describes the same shape. The claim is that three straight sessions of determined selling mean the uptrend is over.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): The pattern forms at a high price area — its high within 2% of the highest high of the prior 20 bars.
- **Gate** (Bulkowski): Confirmation — the next candle closes below the lowest low of the three crows.
- **Factor** (Bulkowski): Patterns within a third of the yearly low act as reversals most often.
- **Factor** (Bulkowski): Select tall candles for the best performance.

Bulkowski sets no volume condition for this pattern, so volume is not on the checklist.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 52.68% | 50.95% | 2,479 |
| Pooled — WITH (full checklist) | 50.63% | 50.95% | 476 |
| 15m global — WITHOUT | 52.68% | 50.74% | 1,902 |
| 15m global — WITH | 51.63% | 50.74% | 430 |
| 15m BTC — WITHOUT | 25.00% | 49.62% | 8 |
| 15m BTC — WITH | 0.00% | 49.62% | 1 |
| 1h global — WITHOUT | 50.57% | 51.05% | 441 |
| 1h global — WITH | 41.30% | 51.05% | 46 |
| 1h BTC — WITHOUT | 0.00% | 49.37% | 1 |
| 1h BTC — WITH | — | 49.37% | 0 |
| 4h global — WITHOUT | 58.97% | 51.98% | 78 |
| 4h global — WITH | — | 51.98% | 0 |
| 4h BTC — WITHOUT | — | 49.03% | 0 |
| 4h BTC — WITH | — | 49.03% | 0 |
| 12h global — WITHOUT | 57.50% | 53.26% | 40 |
| 12h global — WITH | — | 53.26% | 0 |
| 12h BTC — WITHOUT | — | 49.80% | 0 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 68.75% | 55.74% | 16 |
| 1d global — WITH | — | 55.74% | 0 |
| 1d BTC — WITHOUT | — | 50.00% | 0 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 50.00% | 59.84% | 2 |
| 3d global — WITH | — | 59.84% | 0 |
| 3d BTC — WITHOUT | — | 48.48% | 0 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITHOUT, 15m BTC — WITH, 1h global — WITH, 1h BTC — WITHOUT, 1h BTC — WITH, 4h global — WITHOUT, 4h global — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITHOUT, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITHOUT, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITHOUT, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 55.39% (base 50.95%, n = 1,641).

The checklist does not help, and the pattern is rare. Pooled, the shape alone wins 52.68% of the time and the full checklist wins 50.63% — a drop of 2.05 percentage points, and the WITH figure sits below the 50.95% base rate. The WITH sample is only 476 cases in total, and at 4 hours and above there are no WITH cases at all. The shape-alone win rate looks mildly positive, but it rests on 2,479 cases and barely beats the base rate, so even that is thin evidence.

### Why traders believe it

Three red candles in a row feels like proof: one bad session could be an accident, but three is a trend. Each candle opens inside the last one's body and closes lower, which reads as sellers growing bolder while buyers give ground a little more each time.

The catch is that three strong down sessions often arrive after the move is already mostly done. By the time the third crow closes, the sellers who were going to sell may have sold, and price is as likely to bounce as to keep falling — the classic problem of a signal that confirms a move only after it has happened.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S03 winner 1](v2-charts/S03/winner1.png)

*Winner 1 — QTUM, 15m candles, 8 October 2026, 15:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S03-S1 (the pattern sitting in the lowest third of the past year's range); S03-S2 (all three candles being long-bodied). Over the next four candles, price fell 3.94% — the direction the pattern predicts.*

![S03 winner 2](v2-charts/S03/winner2.png)

*Winner 2 — APT, 1h candles, 11 February 2026, 05:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S03-S1 (the pattern sitting in the lowest third of the past year's range); S03-S2 (all three candles being long-bodied). Over the next four candles, price fell 2.14% — the direction the pattern predicts.*

![S03 loser](v2-charts/S03/loser.png)

*Loser — ONE, 4h candles, 22 July 2026, 04:00 UTC. The checklist was not met: it failed L3 (the pattern forming near the recent high). Over the next four candles, price rose 3.94% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- This is a rare pattern: only 476 WITH cases in 1,000 days of data, and none at all at 4 hours or above, so almost every long-timeframe cell is empty.
- One of Bulkowski's own notes on this pattern describes a setup where it is followed by an upward breakout — which contradicts the bearish-reversal label. That note was recorded, not applied, and the contradiction is left standing.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S04 — Bearish Three-Line Strike

![S04 schematic](v2-charts/S04/schematic.png)

Three consecutive long red candles stepping lower, then a single long green candle that opens lower and closes above the first candle's opening. The fourth candle looks bullish — it recovers everything the three red candles lost — yet the textbooks call this pattern a continuation of the downtrend, not a reversal.

That is the strange heart of the bearish three-line strike, as described by Bulkowski in the *Encyclopedia of Candlestick Charts* and by Steve Nison, and listed by Groww. The claim is that the green candle is a short pullback — a brief bounce inside a decline — and price should fall again once it is over. Note the disagreement in the sources: Bulkowski's own tests show this pattern reversing upward 84% of the time, which contradicts the continuation label. The retest below follows the textbook label, predicting down.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real downtrend before the pattern — price lower than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Gate** (Bulkowski): Confirmation — trade only after a breakout close, with the next candle closing lower still, in the downtrend direction.

Bulkowski sets no volume or location condition for this pattern — it is a continuation pattern, so there is no 'near a high' requirement — and the checklist is just the downtrend plus confirmation.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 58.52% | 50.95% | 270 |
| Pooled — WITH (full checklist) | 58.12% | 50.95% | 191 |
| 15m global — WITHOUT | 60.93% | 50.74% | 215 |
| 15m global — WITH | 61.11% | 50.74% | 144 |
| 15m BTC — WITHOUT | 100.00% | 49.62% | 1 |
| 15m BTC — WITH | 100.00% | 49.62% | 1 |
| 1h global — WITHOUT | 44.90% | 51.05% | 49 |
| 1h global — WITH | 43.90% | 51.05% | 41 |
| 1h BTC — WITHOUT | — | 49.37% | 0 |
| 1h BTC — WITH | — | 49.37% | 0 |
| 4h global — WITHOUT | 75.00% | 51.98% | 4 |
| 4h global — WITH | 75.00% | 51.98% | 4 |
| 4h BTC — WITHOUT | — | 49.03% | 0 |
| 4h BTC — WITH | — | 49.03% | 0 |
| 12h global — WITHOUT | 100.00% | 53.26% | 1 |
| 12h global — WITH | 100.00% | 53.26% | 1 |
| 12h BTC — WITHOUT | — | 49.80% | 0 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | — | 55.74% | 0 |
| 1d global — WITH | — | 55.74% | 0 |
| 1d BTC — WITHOUT | — | 50.00% | 0 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 100.00% | 59.84% | 1 |
| 3d global — WITH | 100.00% | 59.84% | 1 |
| 3d BTC — WITHOUT | — | 48.48% | 0 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITHOUT, 15m BTC — WITH, 1h global — WITHOUT, 1h global — WITH, 1h BTC — WITHOUT, 1h BTC — WITH, 4h global — WITHOUT, 4h global — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITHOUT, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITHOUT, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITHOUT, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 58.12% (base 50.95%, n = 191).

This pattern has the strongest pooled result of the seventeen in this section, and the checklist barely changes it: the shape alone wins 58.52% and the full checklist wins 58.12%, both well above the 50.95% base rate. But the numbers are small — 270 cases without the checklist, 191 with it — and almost all of them are at 15 minutes (144 WITH cases), where the win rate is 61.11%. At 1 hour the WITH win rate is only 43.90% on 41 cases. A real edge would need far more cases, spread across timeframes, before it could be trusted.

### Why traders believe it

The pattern plays on a counter-intuitive idea: a big green candle after three red ones is not strength, it is a trap. Short-term buyers rush in, price recovers, and the textbooks say the longer downtrend simply reasserts itself and punishes them.

That is a plausible story, but it cuts both ways. A green candle that recovers three sessions of losses can equally be genuine buying — the start of a reversal, which is exactly what Bulkowski's own 84% reversal figure suggests. The two readings cannot both be right, and the table cannot settle it on 191 cases.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S04 winner 1](v2-charts/S04/winner1.png)

*Winner 1 — JTO, 15m candles, 15 October 2026, 01:30 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 3.73% — the direction the pattern predicts.*

![S04 winner 2](v2-charts/S04/winner2.png)

*Winner 2 — WOO, 1h candles, 6 September 2026, 15:00 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 5.19% — the direction the pattern predicts.*

![S04 loser](v2-charts/S04/loser.png)

*Loser — TIA, 15m candles, 21 October 2025, 14:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement). Over the next four candles, price rose 3.79% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The textbook label (continuation, predicting down) contradicts Bulkowski's own test result (reversal upward 84% of the time). The chapter follows the label; the contradiction is not resolved.
- This is a rare pattern — 191 WITH cases in 1,000 days of data, almost all at 15 minutes — so the pooled 58.12% rests on a thin base.
- The loser chart below is on 15-minute candles, the same timeframe as the first winner. Timeframe does not separate the wins from the losses here.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S05 — Hanging Man

![S05 schematic](v2-charts/S05/schematic.png)

A single candle with a small body near the top of its range and a long lower shadow at least twice the body, after an uptrend. During the session, sellers push price far down — then buyers pull it all the way back by the close.

Steve Nison, in *Japanese Candlestick Charting Techniques* (1991), calls this a hanging man when it appears after a rise, and Thomas Bulkowski covers it in the *Encyclopedia of Candlestick Charts* (2008); the Groww list of candlestick patterns describes the same shape. The claim is that the long lower shadow shows sellers testing lower prices and finding buyers — but at the top of a rally, that test is supposed to be a warning that the rally is exhausted and price should fall.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Nison): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): The pattern forms near the recent high — its high within 2% of the highest high of the prior 20 bars.
- **Gate** (Nison): Confirmation is required — the next candle closes below the hanging man's body.
- **Factor** (Nison): A red body (close below open) is a little more bearish than a green body.
- **Factor** (Bulkowski): Patterns within a third of the yearly low perform best, and taller candles move further after the breakout.

Bulkowski sets no volume condition for this pattern, so volume is not on the checklist. Nison's 'preferably at an all-time high' could not be tested as stated, since 'all-time' has no bounded lookback — the 20-bar high is the proxy used.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 53.67% | 50.95% | 683,665 |
| Pooled — WITH (full checklist) | 54.47% | 50.95% | 33,093 |
| 15m global — WITHOUT | 53.69% | 50.74% | 525,369 |
| 15m global — WITH | 54.75% | 50.74% | 25,604 |
| 15m BTC — WITHOUT | 53.07% | 49.62% | 2,408 |
| 15m BTC — WITH | 49.15% | 49.62% | 59 |
| 1h global — WITHOUT | 53.21% | 51.05% | 120,652 |
| 1h global — WITH | 53.09% | 51.05% | 6,337 |
| 1h BTC — WITHOUT | 53.67% | 49.37% | 600 |
| 1h BTC — WITH | 58.82% | 49.37% | 17 |
| 4h global — WITHOUT | 54.68% | 51.98% | 25,436 |
| 4h global — WITH | 54.33% | 51.98% | 900 |
| 4h BTC — WITHOUT | 57.60% | 49.03% | 125 |
| 4h BTC — WITH | 50.00% | 49.03% | 4 |
| 12h global — WITHOUT | 54.10% | 53.26% | 8,004 |
| 12h global — WITH | 57.73% | 53.26% | 194 |
| 12h BTC — WITHOUT | 39.39% | 49.80% | 33 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 56.18% | 55.74% | 3,229 |
| 1d global — WITH | 73.47% | 55.74% | 49 |
| 1d BTC — WITHOUT | 50.00% | 50.00% | 16 |
| 1d BTC — WITH | 100.00% | 50.00% | 1 |
| 3d global — WITHOUT | 58.26% | 59.84% | 975 |
| 3d global — WITH | 88.89% | 59.84% | 9 |
| 3d BTC — WITHOUT | 42.86% | 48.48% | 7 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 53.93% (base 50.95%, n = 386,802).

The checklist helps a little, and this is one of the better-supported patterns in the book. Pooled, the shape alone wins 53.67% and the full checklist wins 54.47% — a gain of 0.80 percentage points, above the 50.95% base rate, on a large WITH sample (n = 33,093). The gain is consistent at 15 minutes (54.75%) and 12 hours (57.73%), but the eye-catching cells are not to be trusted: the 1-day WITH win rate of 73.47% rests on 49 cases and the 3-day figure of 88.89% on 9. The honest reading is a small, real-looking tilt — about 3.5 points above the base rate — not a reliable signal.

### Why traders believe it

The hanging man is a picture of a failed attack. Sellers drag price down hard during the session, which shows they are willing and able to push. Buyers rescue the close, but the rescue itself is the warning: if buyers were still strong, sellers would never have got that far down in the first place.

The problem is that the same shape appears constantly inside healthy uptrends, where a dip gets bought and the rally continues. The shadow shows sellers tried — it does not show they will succeed next time. That is why Nison insists on confirmation, and why even with it the edge stays small.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S05 winner 1](v2-charts/S05/winner1.png)

*Winner 1 — CYBER, 15m candles, 13 September 2026, 04:15 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S05-S1 (the candle closing below its open (a red body)); S05-S2 (the pattern sitting in the lowest third of the past year's range, with a taller-than-usual candle). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S05 winner 2](v2-charts/S05/winner2.png)

*Winner 2 — PEPE, 1h candles, 26 March 2025, 12:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S05-S1 (the candle closing below its open (a red body)); S05-S2 (the pattern sitting in the lowest third of the past year's range, with a taller-than-usual candle). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S05 loser](v2-charts/S05/loser.png)

*Loser — IOTX, 4h candles, 29 September 2026, 16:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S05-S2 (the pattern sitting in the lowest third of the past year's range, with a taller-than-usual candle). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The 1-day and 3-day WITH cells (73.47% on 49 cases, 88.89% on 9) look spectacular and mean almost nothing at those sample sizes.
- Nison's 'preferably at an all-time high' was tested with a 20-bar-high proxy, because 'all-time' has no stated lookback. A different reading of 'high' could change the numbers.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S06 — Upside Gap Two Crows

![S06 schematic](v2-charts/S06/schematic.png)

A long green candle, then a small red candle that gaps up above it, then a larger red candle that opens higher still and engulfs the second candle's body but closes above the first candle's close. The upside gap fails to hold for two sessions in a row.

Thomas Bulkowski describes the upside gap two crows in the *Encyclopedia of Candlestick Charts* (2008), with Steve Nison covering the same family in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that two failed attempts to hold higher prices show buyers are exhausted and price should fall.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): Patterns within a third of the yearly high tend to act as continuations most often.
- **Factor** (Bulkowski): Select tall candles for the best performance.

Bulkowski sets no volume, location, or confirmation condition for this pattern, so none of those appear on the checklist. The textbook gap legs — the second candle's body gapping above the first, the third opening above the second — cannot happen in a market that trades around the clock, where each open equals the prior close; the retest uses an adapted form that replaces the gap with a higher high.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.14% | 50.95% | 91,300 |
| Pooled — WITH (full checklist) | 48.75% | 50.95% | 1,323 |
| 15m global — WITHOUT | 49.76% | 50.74% | 60,332 |
| 15m global — WITH | 48.40% | 50.74% | 843 |
| 15m BTC — WITHOUT | 48.25% | 49.62% | 487 |
| 15m BTC — WITH | 37.93% | 49.62% | 58 |
| 1h global — WITHOUT | 49.73% | 51.05% | 21,299 |
| 1h global — WITH | 47.42% | 51.05% | 291 |
| 1h BTC — WITHOUT | 52.27% | 49.37% | 132 |
| 1h BTC — WITH | 50.00% | 49.37% | 24 |
| 4h global — WITHOUT | 52.80% | 51.98% | 6,451 |
| 4h global — WITH | 46.67% | 51.98% | 90 |
| 4h BTC — WITHOUT | 57.78% | 49.03% | 45 |
| 4h BTC — WITH | 33.33% | 49.03% | 6 |
| 12h global — WITHOUT | 54.85% | 53.26% | 1,947 |
| 12h global — WITH | 52.38% | 53.26% | 42 |
| 12h BTC — WITHOUT | 75.00% | 49.80% | 8 |
| 12h BTC — WITH | 100.00% | 49.80% | 1 |
| 1d global — WITHOUT | 53.31% | 55.74% | 996 |
| 1d global — WITH | 61.76% | 55.74% | 34 |
| 1d BTC — WITHOUT | 50.00% | 50.00% | 2 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 57.82% | 59.84% | 275 |
| 3d global — WITH | 60.87% | 59.84% | 23 |
| 3d BTC — WITHOUT | — | 48.48% | 0 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h global — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 50.55% (base 50.95%, n = 63,262).

The checklist hurts this pattern. Pooled, the shape alone wins 50.14% and the full checklist wins 48.75% — a drop of 1.39 percentage points, below the 50.95% base rate, on a WITH sample of 1,323 cases. Every timeframe's WITH cell is below its WITHOUT cell except the tiny 3-day one (60.87% on 23 cases). The pattern's name promises two crows, but the data says the shape with its textbook conditions predicts a fall less often than price falls on its own.

### Why traders believe it

The story is about rejection at higher prices. Buyers gap price up, then gap it up again — and both times sellers push it back down. Two failed breakouts in a row feel like proof that nobody wants to pay more.

But gaps are the heart of this pattern, and in a market that never closes there are no gaps: each candle opens where the last one closed. What the retest measures is an adapted shape, not the textbook pattern, and the adaptation may not carry the same meaning. A higher high that gets sold off is also just an ordinary volatile session.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S06 winner 1](v2-charts/S06/winner1.png)

*Winner 1 — ZEC, 15m candles, 3 October 2025, 11:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S06-S1 (the pattern sitting in the highest third of the past year's range); S06-S2 (the first candle being long-bodied). Over the next four candles, price fell 3.97% — the direction the pattern predicts.*

![S06 winner 2](v2-charts/S06/winner2.png)

*Winner 2 — TRX, 1h candles, 30 October 2026, 02:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S06-S1 (the pattern sitting in the highest third of the past year's range); S06-S2 (the first candle being long-bodied). Over the next four candles, price fell 4.24% — the direction the pattern predicts.*

![S06 loser](v2-charts/S06/loser.png)

*Loser — ID, 4h candles, 22 September 2026, 08:00 UTC. The checklist was not met: it failed S06-S1 (the pattern sitting in the highest third of the past year's range). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The strict textbook form needs gaps between candles, which cannot occur in a market that trades around the clock. The retest uses an adapted form, so the results describe the adaptation, not the pattern as Bulkowski wrote it.
- The WITH sample is small (1,323 cases pooled) and thin at every timeframe above 1 hour.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S07 — Evening Star

![S07 schematic](v2-charts/S07/schematic.png)

A long green candle, a small-bodied star candle that gaps above it, then a long red candle that closes below the midpoint of the first candle's body. Buyers reach a high, stall for a session, then lose the ground they just won.

Thomas Bulkowski describes the evening star in the *Encyclopedia of Candlestick Charts* (2008), Steve Nison in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that the star — a session where price barely moves — shows buyers have run out of conviction, and the long red candle that follows confirms the turn.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): Patterns within a third of the yearly low in a bull market perform best.
- **Factor** (Bulkowski): Trade the evening star when it appears in an upward retracement of the primary downtrend — price still lower than 50 bars earlier.

Bulkowski sets no volume, location, or further confirmation condition for this pattern, so none of those appear on the checklist. The star's gap legs cannot happen in a market that trades around the clock, where each open equals the prior close; the retest drops the gaps and keeps the small middle body.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 49.68% | 50.95% | 758,281 |
| Pooled — WITH (full checklist) | 48.90% | 50.95% | 75,838 |
| 15m global — WITHOUT | 49.31% | 50.74% | 530,179 |
| 15m global — WITH | 48.43% | 50.74% | 50,255 |
| 15m BTC — WITHOUT | 48.61% | 49.62% | 3,345 |
| 15m BTC — WITH | 47.09% | 49.62% | 189 |
| 1h global — WITHOUT | 49.07% | 51.05% | 159,397 |
| 1h global — WITH | 48.00% | 51.05% | 17,464 |
| 1h BTC — WITHOUT | 47.62% | 49.37% | 926 |
| 1h BTC — WITH | 41.18% | 49.37% | 51 |
| 4h global — WITHOUT | 52.39% | 51.98% | 44,024 |
| 4h global — WITH | 49.66% | 51.98% | 4,944 |
| 4h BTC — WITHOUT | 50.21% | 49.03% | 233 |
| 4h BTC — WITH | 56.25% | 49.03% | 16 |
| 12h global — WITHOUT | 57.78% | 53.26% | 15,522 |
| 12h global — WITH | 64.33% | 53.26% | 1,744 |
| 12h BTC — WITHOUT | 60.98% | 49.80% | 82 |
| 12h BTC — WITH | 100.00% | 49.80% | 2 |
| 1d global — WITHOUT | 53.54% | 55.74% | 6,970 |
| 1d global — WITH | 52.48% | 55.74% | 989 |
| 1d BTC — WITHOUT | 42.42% | 50.00% | 33 |
| 1d BTC — WITH | 0.00% | 50.00% | 2 |
| 3d global — WITHOUT | 60.30% | 59.84% | 2,189 |
| 3d global — WITH | 61.99% | 59.84% | 442 |
| 3d BTC — WITHOUT | 60.00% | 48.48% | 10 |
| 3d BTC — WITH | 100.00% | 48.48% | 1 |

Cells with n below 100 are not claimable: 1h BTC — WITH, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 49.87% (base 50.95%, n = 439,606).

The checklist does not help. Pooled, the shape alone wins 49.68% and the full checklist wins 48.90% — a drop of 0.78 percentage points, below the 50.95% base rate, on a large WITH sample (n = 75,838). The 12-hour WITH cell is the one bright spot at 64.33% on 1,744 cases, against 57.78% without — but the 15-minute, 1-hour, 4-hour and 1-day WITH cells are all worse than their WITHOUT versions, so the pooled verdict stands: the textbook conditions add nothing.

### Why traders believe it

The evening star tells a three-act story, which is why traders like it: strong buying, then hesitation, then strong selling. The star in the middle is the hinge — a session where buyers and sellers end almost exactly where they started, as if the market cannot decide.

The trouble is that a small candle in the middle of a move is common and mostly meaningless. Markets pause all the time without reversing, and the long red third candle often just marks the pause ending, not a new downtrend beginning. A good story in three candles is still only three candles.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S07 winner 1](v2-charts/S07/winner1.png)

*Winner 1 — PYTH, 15m candles, 11 October 2025, 00:45 UTC. The checklist was met in full: L1 (the prior-trend requirement); S07-S1 (the pattern sitting in the lowest third of the past year's range); S07-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S07 winner 2](v2-charts/S07/winner2.png)

*Winner 2 — LPT, 1h candles, 28 April 2025, 11:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S07-S1 (the pattern sitting in the lowest third of the past year's range); S07-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S07 loser](v2-charts/S07/loser.png)

*Loser — T, 4h candles, 23 June 2025, 04:00 UTC. The checklist was not met: it failed S07-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The strict textbook form needs the star to gap above both neighbours, which cannot occur in a market that trades around the clock. The retest uses an adapted form, so the results describe the adaptation, not the pattern as written.
- A note in the source definitions records that the star counts used in the earlier census are not reproducible from the published trigger definition — the census used a stricter star definition that is not on file. The retest here uses the published definition.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S08 — Shooting Star

![S08 schematic](v2-charts/S08/schematic.png)

A single candle with a small body near the bottom of its range and a long upper shadow at least twice the body, after an uptrend. Buyers push price to a new high during the session, then sellers drive it all the way back down by the close.

Thomas Bulkowski describes the shooting star in the *Encyclopedia of Candlestick Charts* (2008), Steve Nison in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that the failed push to new highs shows buyers are exhausted at the top, and price should fall next.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): The pattern forms near the recent high — its high within 2% of the highest high of the prior 20 bars.
- **Gate** (Nison): Confirmation — the next candle closes below the shooting star's body.
- **Factor** (Bulkowski): Patterns within a third of the yearly low perform best.
- **Factor** (Bulkowski): Best as an upward retracement in a downward price trend — price still lower than 50 bars earlier.

Bulkowski sets no volume condition for this pattern, so volume is not on the checklist. Nison's ideal form gaps up from the prior body, which cannot happen in a market that trades around the clock; that leg could not be tested.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.95% | 50.95% | 759,070 |
| Pooled — WITH (full checklist) | 50.26% | 50.95% | 78,395 |
| 15m global — WITHOUT | 50.68% | 50.74% | 575,245 |
| 15m global — WITH | 49.81% | 50.74% | 62,265 |
| 15m BTC — WITHOUT | 51.88% | 49.62% | 2,560 |
| 15m BTC — WITH | 56.14% | 49.62% | 114 |
| 1h global — WITHOUT | 50.90% | 51.05% | 135,252 |
| 1h global — WITH | 51.81% | 51.05% | 12,370 |
| 1h BTC — WITHOUT | 49.69% | 49.37% | 644 |
| 1h BTC — WITH | 41.18% | 49.37% | 34 |
| 4h global — WITHOUT | 52.27% | 51.98% | 32,124 |
| 4h global — WITH | 51.22% | 51.98% | 2,509 |
| 4h BTC — WITHOUT | 46.88% | 49.03% | 128 |
| 4h BTC — WITH | 25.00% | 49.03% | 8 |
| 12h global — WITHOUT | 58.41% | 53.26% | 10,301 |
| 12h global — WITH | 58.24% | 53.26% | 740 |
| 12h BTC — WITHOUT | 60.71% | 49.80% | 28 |
| 12h BTC — WITH | 0.00% | 49.80% | 1 |
| 1d global — WITHOUT | 57.94% | 55.74% | 4,615 |
| 1d global — WITH | 48.37% | 55.74% | 368 |
| 1d BTC — WITHOUT | 36.84% | 50.00% | 19 |
| 1d BTC — WITH | 0.00% | 50.00% | 1 |
| 3d global — WITHOUT | 60.08% | 59.84% | 1,533 |
| 3d global — WITH | 56.64% | 59.84% | 143 |
| 3d BTC — WITHOUT | 50.00% | 48.48% | 6 |
| 3d BTC — WITH | 100.00% | 48.48% | 1 |

Cells with n below 100 are not claimable: 1h BTC — WITH, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 51.55% (base 50.95%, n = 444,308).

The checklist does not help, and the shape alone is a coin flip. Pooled, the shape alone wins 50.95% — exactly the base rate — and the full checklist wins 50.26%, slightly worse, on a large WITH sample (n = 78,395). The 1-hour WITH cell (51.81%) and the 15-minute BTC WITH cell (56.14% on 114 cases) are the only positive notes, and neither is large enough to change the pooled verdict. A pattern that wins exactly as often as price falls anyway is not a signal.

### Why traders believe it

The shooting star is the mirror image of the hanging man: buyers attack to new highs and are thrown back. The long upper shadow is the visible trace of the failed attack, and it is easy to read as exhaustion — buyers spent their energy and have nothing left.

But a failed push to new highs is also what a normal volatile session looks like near the top of a range. Price probes higher, finds sellers, comes back — and then tries again. One rejected probe does not mean the buyers have quit; it often means they are still testing.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S08 winner 1](v2-charts/S08/winner1.png)

*Winner 1 — GTC, 15m candles, 13 March 2026, 16:30 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S08-S2 (the pattern sitting in the lowest third of the past year's range); S08-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S08 winner 2](v2-charts/S08/winner2.png)

*Winner 2 — LAZIO, 1h candles, 16 May 2026, 02:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L3 (the pattern forming near the recent high); S08-S2 (the pattern sitting in the lowest third of the past year's range); S08-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 3.99% — the direction the pattern predicts.*

![S08 loser](v2-charts/S08/loser.png)

*Loser — ONE, 4h candles, 5 January 2026, 00:00 UTC. The checklist was not met: it failed S08-S3 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- Nison's ideal shooting star gaps up from the prior body, which cannot occur in a market that trades around the clock. The retest measures the shape without that leg.
- 'Near the recent high' was tested as within 2% of the 20-bar high — a proxy the textbooks never stated numerically.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S09 — Bearish Harami

![S09 schematic](v2-charts/S09/schematic.png)

A long green candle followed by a smaller red candle whose whole body sits inside the first candle's body. The rally stalls: buyers cannot press higher, but sellers have not yet taken over in a single candle.

Steve Nison describes the bearish harami in *Japanese Candlestick Charting Techniques* (1991), the Groww list of candlestick patterns describes the same shape, and Bulkowski covers the harami family in the *Encyclopedia of Candlestick Charts* (2008). The claim is modest — the harami is a warning, not a reversal by itself — and price should fall once a following candle confirms the stall.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Nison): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): Confirmation — a later candle closes below the harami's low, in the predicted direction.

No volume or location condition exists for this pattern in the textbook sources checked — 'at a known resistance level' appears only in non-textbook guides — so neither is on the checklist. The checklist is short: the uptrend plus confirmation.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 52.75% | 50.95% | 264,353 |
| Pooled — WITH (full checklist) | 53.45% | 50.95% | 187,268 |
| 15m global — WITHOUT | 52.53% | 50.74% | 193,979 |
| 15m global — WITH | 53.21% | 50.74% | 137,999 |
| 15m BTC — WITHOUT | 52.65% | 49.62% | 944 |
| 15m BTC — WITH | 54.18% | 49.62% | 694 |
| 1h global — WITHOUT | 52.44% | 51.05% | 51,397 |
| 1h global — WITH | 53.10% | 51.05% | 35,846 |
| 1h BTC — WITHOUT | 47.33% | 49.37% | 243 |
| 1h BTC — WITH | 50.00% | 49.37% | 166 |
| 4h global — WITHOUT | 54.94% | 51.98% | 12,203 |
| 4h global — WITH | 55.72% | 51.98% | 8,569 |
| 4h BTC — WITHOUT | 42.00% | 49.03% | 50 |
| 4h BTC — WITH | 48.72% | 49.03% | 39 |
| 12h global — WITHOUT | 56.21% | 53.26% | 4,104 |
| 12h global — WITH | 57.94% | 53.26% | 2,955 |
| 12h BTC — WITHOUT | 54.55% | 49.80% | 11 |
| 12h BTC — WITH | 66.67% | 49.80% | 9 |
| 1d global — WITHOUT | 59.88% | 55.74% | 2,014 |
| 1d global — WITH | 60.04% | 55.74% | 1,439 |
| 1d BTC — WITHOUT | 40.00% | 50.00% | 5 |
| 1d BTC — WITH | 33.33% | 50.00% | 3 |
| 3d global — WITHOUT | 57.01% | 59.84% | 656 |
| 3d global — WITH | 59.57% | 59.84% | 460 |
| 3d BTC — WITHOUT | 0.00% | 48.48% | 2 |
| 3d BTC — WITH | 0.00% | 48.48% | 2 |

Cells with n below 100 are not claimable: 4h BTC — WITHOUT, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 53.45% (base 50.95%, n = 187,268).

The checklist helps a little, and this is the most consistent small edge in this section. Pooled, the shape alone wins 52.75% and the full checklist wins 53.45% — a gain of 0.70 percentage points, above the 50.95% base rate, on a very large WITH sample (n = 187,268). The gain shows up at every timeframe: 15 minutes 53.21%, 1 hour 53.10%, 4 hours 55.72%, 12 hours 57.94%, 1 day 60.04%. Even so, the edge is small — about 2.5 points above the base rate — and the shape alone already captures most of it, so the checklist adds less than a point.

### Why traders believe it

The harami is a picture of momentum running out. The first candle is a strong buying session; the second is small and trapped entirely inside it, like a market that has stopped moving. Buyers are no longer pushing, and the range shrinks.

Unlike the dramatic engulfing patterns, the harami does not claim sellers have taken over — only that buyers have stopped. That modesty may be why it holds up slightly better in the data: a stall is a common, real phenomenon, while a sudden violent reversal is rarer than the textbooks suggest. But a stall can also resolve upward, and it often does.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S09 winner 1](v2-charts/S09/winner1.png)

*Winner 1 — DGB, 15m candles, 4 June 2026, 00:45 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S09 winner 2](v2-charts/S09/winner2.png)

*Winner 2 — PORTAL, 1h candles, 4 June 2026, 18:00 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S09 loser](v2-charts/S09/loser.png)

*Loser — LAZIO, 4h candles, 6 October 2025, 08:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The edge is small (53.45% against a 50.95% base rate) and the shape alone already wins 52.75%, so the checklist itself adds less than a percentage point.
- No volume or location condition exists for this pattern in the textbook sources checked, so the retest cannot say whether adding one would help.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S10 — Bearish Doji Star

![S10 schematic](v2-charts/S10/schematic.png)

A long green candle followed by a doji that gaps up, so its thin open-to-close range sits above the first candle's body. Buyers stall after a strong session and end the next session nearly even — the open and close are almost the same price.

Thomas Bulkowski describes the bearish doji star in the *Encyclopedia of Candlestick Charts* (2008), Steve Nison covers the same family in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that a doji after a strong rise shows indecision at the top, and price should fall once a following candle confirms.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): Volume on the completion candle above the median volume of the prior 20 bars.
- **Factor** (Nison): Confirmation — a following candle covers the gap, closing below the doji's low.
- **Gate** (Bulkowski): The doji's shadows combined (upper plus lower) should be smaller than the body of the white candle.
- **Factor** (Bulkowski): Trade it as part of an upward retracement in a downward price trend — price still lower than 50 bars earlier.

Bulkowski's volume tip states no direction or threshold, so the volume item uses the usual proxy (above the 20-bar median) rather than a textbook number. The gap leg cannot happen in a market that trades around the clock; the retest replaces it with the doji extending above the prior high.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 52.58% | 50.95% | 155,466 |
| Pooled — WITH (full checklist) | 51.91% | 50.95% | 10,730 |
| 15m global — WITHOUT | 52.64% | 50.74% | 111,410 |
| 15m global — WITH | 50.66% | 50.74% | 7,530 |
| 15m BTC — WITHOUT | 49.91% | 49.62% | 531 |
| 15m BTC — WITH | 50.00% | 49.62% | 48 |
| 1h global — WITHOUT | 52.11% | 51.05% | 31,496 |
| 1h global — WITH | 55.60% | 51.05% | 2,243 |
| 1h BTC — WITHOUT | 53.80% | 49.37% | 171 |
| 1h BTC — WITH | 44.44% | 49.37% | 18 |
| 4h global — WITHOUT | 52.63% | 51.98% | 8,487 |
| 4h global — WITH | 53.77% | 51.98% | 610 |
| 4h BTC — WITHOUT | 40.43% | 49.03% | 47 |
| 4h BTC — WITH | 100.00% | 49.03% | 2 |
| 12h global — WITHOUT | 54.82% | 53.26% | 2,477 |
| 12h global — WITH | 52.30% | 53.26% | 174 |
| 12h BTC — WITHOUT | 40.00% | 49.80% | 10 |
| 12h BTC — WITH | 100.00% | 49.80% | 1 |
| 1d global — WITHOUT | 52.60% | 55.74% | 1,249 |
| 1d global — WITH | 48.97% | 55.74% | 145 |
| 1d BTC — WITHOUT | 33.33% | 50.00% | 3 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 56.77% | 59.84% | 347 |
| 3d global — WITH | 64.29% | 59.84% | 28 |
| 3d BTC — WITHOUT | 33.33% | 48.48% | 3 |
| 3d BTC — WITH | 100.00% | 48.48% | 1 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 52.48% (base 50.95%, n = 62,482).

The checklist hurts this pattern. Pooled, the shape alone wins 52.58% and the full checklist wins 51.91% — a drop of 0.67 percentage points, though still above the 50.95% base rate, on a WITH sample of 10,730 cases. The 1-hour WITH cell is the one exception at 55.60% (n = 2,243), but the 15-minute WITH cell falls to 50.66% and the 12-hour to 52.30%. The shape alone is mildly positive; the textbook conditions trim the good cases away rather than keeping them.

### Why traders believe it

A doji is indecision made visible: the session opens, wanders, and closes almost exactly where it started. After a long green candle, that reads as buyers suddenly unsure — they pushed hard, then stopped.

But indecision cuts both ways. A doji at the top can precede a fall, a pause, or a fresh leg up, because 'unsure' is not a direction. The textbook answer is to wait for confirmation, yet even with confirmation the retest finds the checklist version weaker than the bare shape.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S10 winner 1](v2-charts/S10/winner1.png)

*Winner 1 — LDO, 15m candles, 15 March 2024, 19:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S10-S1 (the doji's two shadows combined being smaller than the first candle's body); S10-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.01% — the direction the pattern predicts.*

![S10 winner 2](v2-charts/S10/winner2.png)

*Winner 2 — DOGE, 1h candles, 1 November 2024, 14:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S10-S1 (the doji's two shadows combined being smaller than the first candle's body); S10-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 3.99% — the direction the pattern predicts.*

![S10 loser](v2-charts/S10/loser.png)

*Loser — STRK, 4h candles, 30 September 2025, 12:00 UTC. The checklist was not met: it failed S10-S1 (the doji's two shadows combined being smaller than the first candle's body); S10-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The strict textbook form needs the doji to gap above the first candle's body, which cannot occur in a market that trades around the clock. The retest uses an adapted form, so the results describe the adaptation, not the pattern as written.
- The volume item has no textbook threshold — Bulkowski's tip gives no direction or number — so it uses the usual above-median proxy.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S11 — Bearish Abandoned Baby

![S11 schematic](v2-charts/S11/schematic.png)

A long green candle, a doji that gaps fully above it so even the shadows do not overlap, then a long red candle that gaps fully below the doji. The doji is abandoned by price on both sides, stranded at the top of an uptrend.

Thomas Bulkowski describes the bearish abandoned baby in the *Encyclopedia of Candlestick Charts* (2008), Steve Nison in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that a candle nobody will trade near — gapped away from on both sides — marks a top so clean that price should fall next.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): Select tall candles in a bull market for the best performance — the first and third candles long-bodied.

Bulkowski sets no volume, location, or further confirmation condition for this pattern. The strict gap legs — the doji's shadows fully above the first candle's high, the third candle's shadow below the doji's low — cannot happen in a market that trades around the clock, where each open equals the prior close; the retest uses an adapted form built on range offsets.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 48.67% | 50.95% | 450 |
| Pooled — WITH (full checklist) | 48.57% | 50.95% | 245 |
| 15m global — WITHOUT | 48.83% | 50.74% | 426 |
| 15m global — WITH | 48.47% | 50.74% | 229 |
| 15m BTC — WITHOUT | — | 49.62% | 0 |
| 15m BTC — WITH | — | 49.62% | 0 |
| 1h global — WITHOUT | 45.83% | 51.05% | 24 |
| 1h global — WITH | 50.00% | 51.05% | 16 |
| 1h BTC — WITHOUT | — | 49.37% | 0 |
| 1h BTC — WITH | — | 49.37% | 0 |
| 4h global — WITHOUT | — | 51.98% | 0 |
| 4h global — WITH | — | 51.98% | 0 |
| 4h BTC — WITHOUT | — | 49.03% | 0 |
| 4h BTC — WITH | — | 49.03% | 0 |
| 12h global — WITHOUT | — | 53.26% | 0 |
| 12h global — WITH | — | 53.26% | 0 |
| 12h BTC — WITHOUT | — | 49.80% | 0 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | — | 55.74% | 0 |
| 1d global — WITH | — | 55.74% | 0 |
| 1d BTC — WITHOUT | — | 50.00% | 0 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | — | 59.84% | 0 |
| 3d global — WITH | — | 59.84% | 0 |
| 3d BTC — WITHOUT | — | 48.48% | 0 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITHOUT, 15m BTC — WITH, 1h global — WITHOUT, 1h global — WITH, 1h BTC — WITHOUT, 1h BTC — WITH, 4h global — WITHOUT, 4h global — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITHOUT, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITHOUT, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITHOUT, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 48.57% (base 50.95%, n = 245).

The checklist changes nothing, and the pattern is rare. Pooled, the shape alone wins 48.67% and the full checklist wins 48.57% — essentially identical, both below the 50.95% base rate. The whole pattern rests on 450 cases without the checklist and 245 with it, and there is no data at all beyond 1 hour: the 4-hour, 12-hour, 1-day and 3-day rows are all empty. A pattern this rare, with a win rate below the base rate, cannot support any claim at all.

### Why traders believe it

The abandoned baby is the most dramatic top pattern in the books: a doji left floating alone, touched by nothing on either side, like a market that jumped up, thought better of it, and jumped straight back down. The visual drama is the point — it is meant to look like a top nobody could miss.

Drama is not evidence. The shape is so strict that it almost never occurs, and when it does, the textbooks' own gap legs cannot even exist in a market that never closes. What the retest measures is a loose adaptation, and the adaptation does not predict a fall.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S11 winner 1](v2-charts/S11/winner1.png)

*Winner 1 — XVS, 15m candles, 18 January 2026, 23:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S11-S2 (the first and third candles being long-bodied). Over the next four candles, price fell 4.21% — the direction the pattern predicts.*

![S11 winner 2](v2-charts/S11/winner2.png)

*Winner 2 — ID, 1h candles, 23 July 2026, 02:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S11-S2 (the first and third candles being long-bodied). Over the next four candles, price fell 2.54% — the direction the pattern predicts.*

![S11 loser](v2-charts/S11/loser.png)

*Loser — LSK, 15m candles, 2 June 2026, 20:15 UTC. The checklist was not met: it failed L1 (the prior-trend requirement). Over the next four candles, price rose 1.87% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- This is a rare pattern: 245 WITH cases in 1,000 days of data, and no cases at all at 4 hours or above, so most of the table is empty.
- The strict textbook form needs gaps on both sides of the doji, which cannot occur in a market that trades around the clock. The retest uses an adapted form, so the results describe the adaptation, not the pattern as written.
- The loser chart below is on 15-minute candles, the same timeframe as the first winner. Timeframe does not separate the wins from the losses here.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S12 — Tweezer Top

![S12 schematic](v2-charts/S12/schematic.png)

Two neighbouring candles that reach the same — or nearly the same — high after a rally. Buyers test the same ceiling twice and fail to break through either time.

Thomas Bulkowski describes the tweezer top in the *Encyclopedia of Candlestick Charts* (2008), and Steve Nison covers tweezers in *Japanese Candlestick Charting Techniques* (1991). The claim is that a ceiling tested twice and respected twice is a real ceiling, and price should fall away from it.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Gate** (Bulkowski): Confirmation — a close below the lowest low of the pair.

Bulkowski sets no volume or location condition for this pattern, so neither is on the checklist. The shared high is itself the level — there is no separate textbook resistance condition to test.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 51.03% | 50.95% | 1,043,276 |
| Pooled — WITH (full checklist) | 51.48% | 50.95% | 651,857 |
| 15m global — WITHOUT | 50.64% | 50.74% | 748,561 |
| 15m global — WITH | 51.23% | 50.74% | 473,680 |
| 15m BTC — WITHOUT | 50.26% | 49.62% | 5,247 |
| 15m BTC — WITH | 51.69% | 49.62% | 3,221 |
| 1h global — WITHOUT | 51.12% | 51.05% | 213,074 |
| 1h global — WITH | 51.43% | 51.05% | 131,231 |
| 1h BTC — WITHOUT | 50.04% | 49.37% | 1,277 |
| 1h BTC — WITH | 51.11% | 49.37% | 765 |
| 4h global — WITHOUT | 52.63% | 51.98% | 54,485 |
| 4h global — WITH | 52.54% | 51.98% | 32,160 |
| 4h BTC — WITHOUT | 50.32% | 49.03% | 308 |
| 4h BTC — WITH | 49.71% | 49.03% | 175 |
| 12h global — WITHOUT | 55.71% | 53.26% | 16,752 |
| 12h global — WITH | 56.68% | 53.26% | 9,369 |
| 12h BTC — WITHOUT | 52.63% | 49.80% | 95 |
| 12h BTC — WITH | 50.88% | 49.80% | 57 |
| 1d global — WITHOUT | 60.98% | 55.74% | 8,213 |
| 1d global — WITH | 58.74% | 55.74% | 4,341 |
| 1d BTC — WITHOUT | 46.81% | 50.00% | 47 |
| 1d BTC — WITH | 46.67% | 50.00% | 30 |
| 3d global — WITHOUT | 62.57% | 59.84% | 2,191 |
| 3d global — WITH | 63.66% | 59.84% | 1,076 |
| 3d BTC — WITHOUT | 55.00% | 48.48% | 20 |
| 3d BTC — WITH | 53.33% | 48.48% | 15 |

Cells with n below 100 are not claimable: 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 51.48% (base 50.95%, n = 651,857).

The checklist helps by a whisker, and the pattern is barely above the base rate either way. Pooled, the shape alone wins 51.03% and the full checklist wins 51.48% — a gain of 0.45 percentage points, against a 50.95% base rate, on a very large WITH sample (n = 651,857). The gain is consistent but tiny at every timeframe, and the 1-day WITH cell actually falls (58.74% against 60.98% without). With more than half a million cases, the honest reading is that the pattern is real but almost useless: it predicts a fall about half a percentage point more often than chance.

### Why traders believe it

A double top is one of the oldest ideas in chart reading: price hits a level, falls back, climbs to the same level, and fails again. The second failure is supposed to prove the level is defended — that sellers are waiting there.

The problem is that matching highs happen by chance all the time in choppy markets. Two candles reaching nearly the same high is not evidence of a defended ceiling; it is often just two candles in a sideways drift. The data agrees: the shape is everywhere, and it barely beats doing nothing.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S12 winner 1](v2-charts/S12/winner1.png)

*Winner 1 — DODO, 15m candles, 12 August 2026, 14:15 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S12 winner 2](v2-charts/S12/winner2.png)

*Winner 2 — SLP, 1h candles, 1 August 2024, 13:00 UTC. The checklist was met in full: L1 (the prior-trend requirement). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S12 loser](v2-charts/S12/loser.png)

*Loser — NEO, 4h candles, 6 August 2025, 16:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The edge is tiny — 51.48% against a 50.95% base rate — and the shape alone already wins 51.03%, so the checklist adds less than half a percentage point.
- The matching-high rule uses a tolerance (the two highs within a tenth of the first candle's range), which the textbooks never stated numerically.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S13 — Bearish Kicker

![S13 schematic](v2-charts/S13/schematic.png)

A long green marubozu candle followed by a long red marubozu candle that gaps down below it, with no overlap between the two. The market changes its mind overnight: yesterday's buyers are immediately wrong, and the new candle gives back everything in one move.

Thomas Bulkowski describes the bearish kicker in the *Encyclopedia of Candlestick Charts* (2008), and Steve Nison covers the kicker family in *Japanese Candlestick Charting Techniques* (1991). The claim is that a sudden, violent flip in sentiment — from a full session of buying to a full session of selling — marks a top.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Factor** (Nison): A prior uptrend — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe. Note that Bulkowski requires no prior trend for this pattern; the uptrend comes from Nison-derived guides.
- **Factor** (Bulkowski): Volume on the completion candle above the median volume of the prior 20 bars.
- **Gate** (Bulkowski): Both candles are marubozu — a white marubozu followed by a black marubozu, with a gap between them and no overlap.
- **Factor** (Bulkowski): Select tall candles for the best performance.

Bulkowski sets no location or confirmation condition for this pattern, so neither is on the checklist. The gap leg cannot happen in a market that trades around the clock; the retest drops it and keeps only the second candle closing below the first candle's open.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.49% | 50.95% | 145,780 |
| Pooled — WITH (full checklist) | 48.14% | 50.95% | 4,188 |
| 15m global — WITHOUT | 50.00% | 50.74% | 104,042 |
| 15m global — WITH | 47.63% | 50.74% | 3,586 |
| 15m BTC — WITHOUT | 48.64% | 49.62% | 479 |
| 15m BTC — WITH | 35.71% | 49.62% | 14 |
| 1h global — WITHOUT | 49.86% | 51.05% | 29,755 |
| 1h global — WITH | 48.08% | 51.05% | 443 |
| 1h BTC — WITHOUT | 53.22% | 49.37% | 171 |
| 1h BTC — WITH | 33.33% | 49.37% | 3 |
| 4h global — WITHOUT | 55.24% | 51.98% | 8,163 |
| 4h global — WITH | 59.72% | 51.98% | 144 |
| 4h BTC — WITHOUT | 50.00% | 49.03% | 42 |
| 4h BTC — WITH | — | 49.03% | 0 |
| 12h global — WITHOUT | 56.44% | 53.26% | 2,220 |
| 12h global — WITH | 54.55% | 53.26% | 11 |
| 12h BTC — WITHOUT | 27.27% | 49.80% | 11 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 59.46% | 55.74% | 1,179 |
| 1d global — WITH | 66.67% | 55.74% | 3 |
| 1d BTC — WITHOUT | 57.14% | 50.00% | 7 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 66.75% | 59.84% | 421 |
| 3d global — WITH | 100.00% | 59.84% | 1 |
| 3d BTC — WITHOUT | 100.00% | 48.48% | 1 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 47.76% (base 50.95%, n = 9,564).

The checklist hurts this pattern badly. Pooled, the shape alone wins 50.49% and the full checklist wins 48.14% — a drop of 2.35 percentage points, below the 50.95% base rate, on a WITH sample of 4,188 cases. The 4-hour WITH cell reads 59.72%, but on just 144 cases, and the 1-day and 3-day WITH cells rest on 3 cases and 1 case. The shape alone is a coin flip; the textbook version is worse than one.

### Why traders believe it

The kicker's appeal is its violence. There is no gradual turn, no hesitation — one session the market buys everything, the next it sells everything. That kind of sudden flip feels like news, like something real has changed, and traders expect the new direction to persist.

But a violent flip is also what a sharp, short-lived move looks like when it ends. A long red candle after a long green one can be the end of a spike rather than the start of a decline, and the retest suggests it usually is. Suddenness is not the same as durability.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S13 winner 1](v2-charts/S13/winner1.png)

*Winner 1 — APE, 15m candles, 21 May 2025, 16:45 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S13-S1 (both candles being near-marubozu (almost no shadows)); S13-S2 (both candles being long-bodied). Over the next four candles, price fell 3.90% — the direction the pattern predicts.*

![S13 winner 2](v2-charts/S13/winner2.png)

*Winner 2 — LTC, 1h candles, 12 November 2024, 09:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S13-S1 (both candles being near-marubozu (almost no shadows)); S13-S2 (both candles being long-bodied). Over the next four candles, price fell 4.05% — the direction the pattern predicts.*

![S13 loser](v2-charts/S13/loser.png)

*Loser — KNC, 4h candles, 7 September 2026, 12:00 UTC. The checklist was not met: it failed S13-S1 (both candles being near-marubozu (almost no shadows)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The strict textbook form needs a gap between two marubozu candles, which cannot occur in a market that trades around the clock. The retest uses an adapted form, so the results describe the adaptation, not the pattern as written.
- The two sources disagree on the prior trend: Bulkowski requires no prior trend, while Nison-derived guides ask for an advance first. The retest includes the uptrend as a factor, not a gate.
- The 1-day and 3-day WITH cells rest on 3 cases and 1 case. They mean nothing.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S14 — Three Inside Down

![S14 schematic](v2-charts/S14/schematic.png)

A long green candle, a small red candle whose whole body sits inside it (a bearish harami), then a red candle that closes below the first candle's open. The harami's warning, confirmed by the third candle.

Steve Nison describes three inside down in *Japanese Candlestick Charting Techniques* (1991), Bulkowski covers the harami and inside family in the *Encyclopedia of Candlestick Charts* (2008), and Groww lists it among its candlestick patterns. The claim is that the third candle turns a stall into a reversal: sellers have now closed below where the rally started, and price should keep falling.

### The checklist

Before this pattern counts, the textbooks ask for all of the following. Each item is marked Gate — the textbook states it as a requirement — or Factor — the textbook states it helps, without making it a requirement. The items are grouped by who set them.

**Conditions 1 and 5: Nison**

- **1. Gate:** A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **5. Gate:** The third candle closes below the first candle's open — the stronger version of the pattern, closing below the first candle's midpoint or even its low. This is already part of the shape as tested, so it adds no new filter.

**Conditions 2–4 and 6–8: Bulkowski**

- **2. Factor:** Volume — no volume condition is stated for this pattern in the textbook sources checked, so there is nothing to test here. (Non-textbook guides describe light volume on the middle candle and expanding volume on the third; that is not a textbook condition.)
- **3. Factor:** Location at a prior high — no such condition is stated for this pattern in the textbook sources checked, so there is nothing to test here. ('At a prior high' appears only in non-textbook guides.)
- **4. Factor:** Further confirmation — none is required. The third candle is itself the confirmation, built into the pattern.
- **6. Factor:** The pattern forms near the yearly low — its low sits within the lowest third of the prior 365-day high-to-low range.
- **7. Factor:** Tall candles perform best — the first candle is long, at least twice the typical body size of the prior 20 bars. This is already part of the shape as tested, so it adds no new filter.
- **8. Factor:** The pattern works best as an upward retracement inside a downward trend — price lower than 50 bars earlier, while the last 10 bars moved up.

The WITH column in the table below counts only the cases that meet every testable item on this checklist at once — the shape plus conditions 1, 5, 6, 7 and 8. Conditions 2 and 3 state no textbook rule, so they add nothing; condition 4 is not a separate test because the third candle already confirms the pattern. The sources do not contradict each other for this pattern, so the full combined checklist is used with nothing set aside. One audit caution: the sibling Three Inside Up pattern has a yearly-high tidbit, but Three Inside Down does not — its page records the yearly-low, tall-candle and retracement notes instead, and no yearly-high condition was added.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no 10-bar trend window, no move-magnitude filter, and no check of where the pattern formed or whether it was a retracement. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.69% | 50.95% | 109,092 |
| Pooled — WITH (full checklist) | 51.73% | 50.95% | 10,101 |
| 15m global — WITHOUT | 50.13% | 50.74% | 79,024 |
| 15m global — WITH | 49.96% | 50.74% | 6,768 |
| 15m BTC — WITHOUT | 47.01% | 49.62% | 368 |
| 15m BTC — WITH | 50.00% | 49.62% | 14 |
| 1h global — WITHOUT | 50.72% | 51.05% | 21,475 |
| 1h global — WITH | 51.09% | 51.05% | 2,257 |
| 1h BTC — WITHOUT | 56.86% | 49.37% | 102 |
| 1h BTC — WITH | 33.33% | 49.37% | 9 |
| 4h global — WITHOUT | 56.40% | 51.98% | 5,470 |
| 4h global — WITH | 64.86% | 51.98% | 626 |
| 4h BTC — WITHOUT | 33.33% | 49.03% | 30 |
| 4h BTC — WITH | 100.00% | 49.03% | 2 |
| 12h global — WITHOUT | 52.42% | 53.26% | 1,776 |
| 12h global — WITH | 53.49% | 53.26% | 215 |
| 12h BTC — WITHOUT | 50.00% | 49.80% | 6 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 57.11% | 55.74% | 970 |
| 1d global — WITH | 62.77% | 55.74% | 137 |
| 1d BTC — WITHOUT | 50.00% | 50.00% | 2 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 60.48% | 59.84% | 377 |
| 3d global — WITH | 85.71% | 59.84% | 98 |
| 3d BTC — WITHOUT | 100.00% | 48.48% | 1 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 51.20% (base 50.95%, n = 66,180).

The checklist helps by about a point, and the pattern sits just above the base rate. Pooled, the shape alone wins 50.69% and the full checklist wins 51.73% — a gain of 1.04 percentage points, against a 50.95% base rate, on 10,101 WITH cases (down from 66,180 under the gates-only version, because the yearly-low and retracement factors are strict). The 4-hour WITH cell reads 64.86% on 626 cases and the 1-day cell 62.77% on 137, but the 15-minute cell is slightly worse with the checklist (49.96% against 50.13%), and the 3-day cell's 85.71% rests on just 98 cases. The honest reading: a small gain, uneven across timeframes, and still under a point above doing nothing.

### Why traders believe it

Three inside down is the harami with its proof attached. The harami alone only says buyers stopped; the third candle says sellers have now taken price below the rally's starting line. That extra step feels like it should filter out the false alarms.

It does, slightly — about a point slightly. The reason the gain is so small is that the third candle's close is itself part of the move being predicted: by the time sellers have closed below the first candle's open, much of the fall the pattern promises has already happened in those same three candles.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S14 winner 1](v2-charts/S14/winner1.png)

*Winner 1 — ASTR, 15m candles, 23 February 2026, 00:15 UTC. The checklist was met in full: L1 (the prior-trend requirement); S14-S1 (the third candle closing below the first candle's open); S14-S2 (pattern low in the lowest third of the prior 365-day range); S14-S3 (tall first candle); S14-S4 (upward retracement inside a downward trend). Over the next four candles, price fell 3.98% — the direction the pattern predicts.*

![S14 winner 2](v2-charts/S14/winner2.png)

*Winner 2 — RIF, 1h candles, 27 November 2026, 09:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S14-S1 (the third candle closing below the first candle's open); S14-S2 (pattern low in the lowest third of the prior 365-day range); S14-S3 (tall first candle); S14-S4 (upward retracement inside a downward trend). Over the next four candles, price fell 3.97% — the direction the pattern predicts.*

![S14 loser](v2-charts/S14/loser.png)

*Loser — BAND, 4h candles, 12 March 2025, 00:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement) and S14-S4 (upward retracement inside a downward trend). Over the next four candles, price rose 4.01% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The edge is negligible — 51.73% against a 50.95% base rate — and the 3-day WITH cell (85.71% on 98 cases) is too thin to rescue it.
- No volume condition exists for this pattern in the textbook sources checked, so the retest cannot say whether adding one would help. A location condition does exist — the yearly-low factor — and it is in the WITH test.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S15 — Three Outside Down

![S15 schematic](v2-charts/S15/schematic.png)

A green candle, a red candle that completely engulfs it (a bearish engulfing), then another red candle that closes lower. The engulfing's attack, confirmed by the third candle.

Thomas Bulkowski describes three outside down in the *Encyclopedia of Candlestick Charts* (2008), with Steve Nison covering the same family in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that the third candle proves the engulfing was real: sellers did not just win one session, they followed through.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Bulkowski): Patterns within a third of the yearly low perform best.
- **Factor** (Bulkowski): The best version occurs as an upward retracement of the primary downtrend — price still lower than 50 bars earlier.
- **Factor** (Bulkowski): Select tall candles for the best performance — the engulfing candle long-bodied.

Bulkowski sets no volume, location, or further confirmation condition for this pattern, so none of those are on the checklist. The third candle is itself the confirmation, built into the pattern.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.04% | 50.95% | 229,705 |
| Pooled — WITH (full checklist) | 51.85% | 50.95% | 6,866 |
| 15m global — WITHOUT | 49.45% | 50.74% | 154,232 |
| 15m global — WITH | 47.66% | 50.74% | 4,228 |
| 15m BTC — WITHOUT | 48.19% | 49.62% | 1,633 |
| 15m BTC — WITH | 61.11% | 49.62% | 18 |
| 1h global — WITHOUT | 49.69% | 51.05% | 50,896 |
| 1h global — WITH | 53.45% | 51.05% | 1,622 |
| 1h BTC — WITHOUT | 46.47% | 49.37% | 439 |
| 1h BTC — WITH | 42.86% | 49.37% | 7 |
| 4h global — WITHOUT | 53.28% | 51.98% | 15,024 |
| 4h global — WITH | 67.50% | 51.98% | 560 |
| 4h BTC — WITHOUT | 53.92% | 49.03% | 102 |
| 4h BTC — WITH | 50.00% | 49.03% | 2 |
| 12h global — WITHOUT | 56.44% | 53.26% | 5,592 |
| 12h global — WITH | 57.28% | 53.26% | 206 |
| 12h BTC — WITHOUT | 58.82% | 49.80% | 34 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 55.70% | 55.74% | 2,964 |
| 1d global — WITH | 69.48% | 55.74% | 154 |
| 1d BTC — WITHOUT | 52.94% | 50.00% | 17 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 57.27% | 59.84% | 997 |
| 3d global — WITH | 78.12% | 59.84% | 96 |
| 3d BTC — WITHOUT | 71.43% | 48.48% | 7 |
| 3d BTC — WITH | 100.00% | 48.48% | 1 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 49.87% (base 50.95%, n = 118,971).

The checklist helps on the pooled figure, but the details argue against trusting it. Pooled, the shape alone wins 50.04% and the full checklist wins 51.85% — a gain of 1.81 percentage points, above the 50.95% base rate, on a WITH sample of 6,866 cases. Yet the 15-minute WITH cell, which holds most of the cases (4,228), is worse than without (47.66% against 49.45%). The pooled gain is carried by the 4-hour cell (67.50% on 560 cases), the 1-day cell (69.48% on 154) and the 3-day cell (78.12% on 96) — all thin. And the gates-only pooled figure is 49.87% on 118,971 cases, which says the full checklist's gain comes from the factors, not the gates, on a much smaller sample. This one needs more data before it can be believed.

### Why traders believe it

Three outside down adds a second witness to the engulfing pattern: the third candle. If the engulfing was a fluke, the reasoning goes, price would bounce back; a further red close shows sellers are still in charge the next session too.

That logic is sound as far as it goes — follow-through is genuinely informative. The problem is arithmetic: requiring three specific candles in a row makes the pattern rare, and rare patterns produce small samples, and small samples produce flattering numbers that do not survive contact with more data.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S15 winner 1](v2-charts/S15/winner1.png)

*Winner 1 — RAD, 15m candles, 1 February 2026, 06:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S15-S1 (the pattern sitting in the lowest third of the past year's range); S15-S2 (the longer 50-bar trend still pointing down (an upward retracement)); S15-S3 (the engulfing candle being long-bodied). Over the next four candles, price fell 3.91% — the direction the pattern predicts.*

![S15 winner 2](v2-charts/S15/winner2.png)

*Winner 2 — BONK, 1h candles, 5 March 2025, 12:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); S15-S1 (the pattern sitting in the lowest third of the past year's range); S15-S2 (the longer 50-bar trend still pointing down (an upward retracement)); S15-S3 (the engulfing candle being long-bodied). Over the next four candles, price fell 4.00% — the direction the pattern predicts.*

![S15 loser](v2-charts/S15/loser.png)

*Loser — ZEN, 4h candles, 31 December 2024, 20:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement); S15-S1 (the pattern sitting in the lowest third of the past year's range); S15-S3 (the engulfing candle being long-bodied). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The pooled WITH gain is carried by thin cells — 4 hours (560 cases), 1 day (154), 3 days (96) — while the largest cell, 15 minutes (4,228 cases), is worse with the checklist than without.
- The gates-only pooled figure is 49.87% on 118,971 cases, below the base rate, so the full-checklist gain comes from the factor items on a far smaller sample.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S16 — Bearish Mat Hold

![S16 schematic](v2-charts/S16/schematic.png)

A long red candle, a small white candle that gaps down below it, two more small bounce candles that stay below the first candle's high, then a long red candle that closes at a new low. A brief pause inside a decline before the drop resumes.

Steve Nison describes the mat hold in *Japanese Candlestick Charting Techniques* (1991) and *Beyond Candlesticks* (1994), Bulkowski covers it in the *Encyclopedia of Candlestick Charts*, and Groww lists it among its candlestick patterns. The claim is that the three small candles are only a rest: buyers cannot lift price back above the first candle's high, and the final long red candle shows the decline continuing.

### The checklist

Before this pattern counts, the textbooks ask for all of the following. Each item is marked Gate — the textbook states it as a requirement — or Factor — the textbook states it helps, without making it a requirement. The items are grouped by who set them.

**Conditions 1 and 5: Nison**

- **1. Gate:** A real downtrend before the pattern — price lower than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **5. Factor:** The second candle gaps down below the first — a falling window after the first candle. This is Nison's identifying tell for the mat hold, but it cannot happen in a market that trades around the clock, so it cannot be tested and is left out of the WITH test. Without it, the retest cannot separate a mat hold from the falling three methods on this leg.

**Conditions 2–4 and 6–8: Bulkowski**

- **2. Factor:** Volume — no volume condition is stated for the mat hold itself in the textbook sources checked, so there is nothing to test here.
- **3. Factor:** Location near a high — not applicable. This is a continuation pattern inside a decline, so a near-the-high location test does not apply.
- **4. Factor:** Further confirmation — none is required. The fifth candle closing at a new low is itself the proof the decline is still in charge.
- **6. Factor:** Taller patterns move farther — the pattern's full height, from its highest high to its lowest low, is above the typical candle range of the prior 20 bars.
- **7. Gate:** The second candle is a small white candle that closes below the first candle's close.
- **8. Factor:** After the pattern completes, expect a short bounce — price reverses briefly after the fifth candle before the eventual downward move. This describes what happens after the pattern, so it is a separate note, not part of the WITH test.

The WITH column in the table below counts only the cases that meet every testable item on this checklist at once — the shape plus conditions 1, 6 and 7. Conditions 2 and 3 state no textbook rule, condition 4 needs no further candle, condition 5 cannot be tested, and condition 8 happens after completion. The sources do not contradict each other for this pattern, so the full combined checklist is used with nothing set aside. One honesty note: the mat-hold page the tall, second-candle and bounce notes come from shows the bullish form of the pattern; the bearish form used here is its colour-mirror, and the conditions above are that mirror, stated as such rather than hidden.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no 10-bar trend window, no move-magnitude filter, no pattern-height check, and no second-candle close check. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 48.44% | 50.95% | 289 |
| Pooled — WITH (full checklist) | 0.00% | 50.95% | 4 |
| 15m global — WITHOUT | 50.62% | 50.74% | 160 |
| 15m global — WITH | 0.00% | 50.74% | 3 |
| 15m BTC — WITHOUT | 100.00% | 49.62% | 1 |
| 15m BTC — WITH | — | 49.62% | 0 |
| 1h global — WITHOUT | 56.72% | 51.05% | 67 |
| 1h global — WITH | 0.00% | 51.05% | 1 |
| 1h BTC — WITHOUT | — | 49.37% | 0 |
| 1h BTC — WITH | — | 49.37% | 0 |
| 4h global — WITHOUT | 43.75% | 51.98% | 32 |
| 4h global — WITH | — | 51.98% | 0 |
| 4h BTC — WITHOUT | — | 49.03% | 0 |
| 4h BTC — WITH | — | 49.03% | 0 |
| 12h global — WITHOUT | 25.00% | 53.26% | 4 |
| 12h global — WITH | — | 53.26% | 0 |
| 12h BTC — WITHOUT | — | 49.80% | 0 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 20.00% | 55.74% | 25 |
| 1d global — WITH | — | 55.74% | 0 |
| 1d BTC — WITHOUT | — | 50.00% | 0 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 100.00% | 59.84% | 1 |
| 3d global — WITH | — | 59.84% | 0 |
| 3d BTC — WITHOUT | — | 48.48% | 0 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: Pooled — WITH (full checklist), 15m global — WITH, 15m BTC — WITHOUT, 15m BTC — WITH, 1h global — WITHOUT, 1h global — WITH, 1h BTC — WITHOUT, 1h BTC — WITH, 4h global — WITHOUT, 4h global — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h global — WITHOUT, 12h global — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d global — WITHOUT, 1d global — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITHOUT, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 0.00% (base 50.95%, n = 4) — the same four cases as the full checklist, since the single factor item, pattern height, passes all four.

The full checklist leaves almost nothing to count. Pooled, the shape alone wins 48.44% and the full checklist wins 0.00% — but that 0.00% is 4 cases: only four occurrences in the whole dataset meet every checklist item, and all four went up over the next four candles (three on 15-minute candles, one on 1-hour candles). The gates-only figure is the same 0.00% on the same 4 cases, so the factor items add nothing: the collapse from the 172 cases that pass the downtrend gate alone to 4 comes from a single gate — the second candle must close below the first candle's close — and only 4 of 229 shape occurrences on 15-minute and 1-hour candles pass that leg. The remaining factor item, pattern height, passes all four. Nothing here is claimable — neither the 0.00% (four cases cannot show a pattern fails) nor any per-timeframe cell, since every WITH cell is empty or under 100 cases.

### Why traders believe it

The mat hold is a story about a pause that fails. Three small candles try to bounce and cannot even reach the high of the first red candle — buyers are too weak to reclaim lost ground. When the long red candle arrives, it reads as the decline resuming after a breather.

The story is plausible, but the pattern is five candles long with strict rules, so it barely ever occurs — the bare shape appears 289 times in 1,000 days of data across 200 coins, and only 4 of those meet the full checklist. And without the gap that Nison uses to identify it, the retest cannot even separate a mat hold from the falling three methods, a near-identical pattern. A signal that rare, measured this loosely, is not a signal a reader can use.

### A real example

No chart here shows the pattern working with the checklist met, because no such case exists in the data: only four occurrences meet the full checklist, and all four went up over the next four candles, against the direction the pattern predicts. The one chart below shows the pattern failing with the checklist broken. It illustrates the shape — it is not evidence, and one chart proves nothing.

![S16 loser](v2-charts/S16/loser.png)

*Loser — UNI, 4h candles, 10 August 2025, 04:00 UTC. The checklist was not met: it failed L1 (the prior-trend requirement) and S16-S3 (the second candle closing below the first candle's close). Over the next four candles, price rose 2.97% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- Every WITH cell is empty or under 100 cases, and the pooled WITH sample is only 4 — nothing here is claimable.
- The pooled WITH figure of 0.00% is four cases, all of which went up — it does not show the pattern reverses, only that the checklist as specified leaves almost nothing to test.
- Nison's identifying leg — the falling-window gap after the first candle — cannot occur in a market that trades around the clock, so the retest cannot separate Mat Hold from Falling Three Methods on that leg.
- The chart below is an illustration picked to show the shape failing. It proves nothing on its own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## S17 — Dark Cloud Cover

![S17 schematic](v2-charts/S17/schematic.png)

A long green candle followed by a red candle that opens above the previous high and closes below the midpoint of the green candle's body. Buyers try to extend the rally, are rejected, and sellers close the session deep inside the prior gains.

Thomas Bulkowski describes dark cloud cover in the *Encyclopedia of Candlestick Charts* (2008), Steve Nison in *Japanese Candlestick Charting Techniques* (1991), and Groww lists it among its candlestick patterns. The claim is that closing below the midpoint — giving back more than half the prior session's gains — shows sellers have real strength, and price should fall next.

### The checklist

Before this pattern counts, the textbooks ask for all of the following:

- **Gate** (Bulkowski): A real uptrend before the pattern — price higher than both 5 and 10 bars earlier, with the 10-bar move at least half the typical size for that coin and timeframe.
- **Factor** (Nison): Volume on the completion candle above the median volume of the prior 20 bars.
- **Gate** (Nison): Confirmation — a third bearish candle, follow-through on the next candle. Nison explicitly requires a second confirmation when the close penetrates less than 50% into the first body.
- **Factor** (Bulkowski): Patterns within a third of the yearly low perform best; reversals occur most often there.
- **Factor** (Bulkowski): Best as an upward retracement of a downtrend — price still lower than 50 bars earlier.

No textbook location condition exists for this pattern — 'at or near known resistance' appears only in non-textbook guides — so none is on the checklist. The gap-up open leg cannot happen in a market that trades around the clock; the retest replaces it with the second candle's high rising above the prior high.

Our earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, and no check of where the pattern formed. The retest below does it differently: the WITH column counts only the cases that meet every item on the checklist above, and the WITHOUT column counts the bare shape, so the two columns show what the textbook conditions actually add.

### Without vs with the checklist

The table below is the retest on 200 coins with 1,000 days of candles. Win% is the share of cases where price moved in the pattern's predicted direction — down, for the bearish patterns in this section — over the next four candles. Base% is how often price moved down anyway, with no pattern at all. n is the number of cases counted, excluding ties. WITHOUT means the bare shape; WITH means the shape plus the full checklist.

| Row | Win% | Base% | n |
| --- | ---: | ---: | ---: |
| Pooled — WITHOUT (shape only) | 50.90% | 50.95% | 164,029 |
| Pooled — WITH (full checklist) | 51.23% | 50.95% | 10,938 |
| 15m global — WITHOUT | 50.65% | 50.74% | 114,866 |
| 15m global — WITH | 50.31% | 50.74% | 6,836 |
| 15m BTC — WITHOUT | 49.19% | 49.62% | 681 |
| 15m BTC — WITH | 58.82% | 49.62% | 17 |
| 1h global — WITHOUT | 49.90% | 51.05% | 35,730 |
| 1h global — WITH | 50.02% | 51.05% | 2,723 |
| 1h BTC — WITHOUT | 48.04% | 49.37% | 179 |
| 1h BTC — WITH | 20.00% | 49.37% | 5 |
| 4h global — WITHOUT | 54.87% | 51.98% | 9,221 |
| 4h global — WITH | 57.11% | 51.98% | 921 |
| 4h BTC — WITHOUT | 47.06% | 49.03% | 51 |
| 4h BTC — WITH | 66.67% | 49.03% | 3 |
| 12h global — WITHOUT | 55.80% | 53.26% | 2,466 |
| 12h global — WITH | 57.20% | 53.26% | 257 |
| 12h BTC — WITHOUT | 30.00% | 49.80% | 10 |
| 12h BTC — WITH | — | 49.80% | 0 |
| 1d global — WITHOUT | 58.92% | 55.74% | 1,295 |
| 1d global — WITH | 61.61% | 55.74% | 112 |
| 1d BTC — WITHOUT | 60.00% | 50.00% | 5 |
| 1d BTC — WITH | — | 50.00% | 0 |
| 3d global — WITHOUT | 61.86% | 59.84% | 451 |
| 3d global — WITH | 68.54% | 59.84% | 89 |
| 3d BTC — WITHOUT | 100.00% | 48.48% | 1 |
| 3d BTC — WITH | — | 48.48% | 0 |

Cells with n below 100 are not claimable: 15m BTC — WITH, 1h BTC — WITH, 4h BTC — WITHOUT, 4h BTC — WITH, 12h BTC — WITHOUT, 12h BTC — WITH, 1d BTC — WITHOUT, 1d BTC — WITH, 3d global — WITH, 3d BTC — WITHOUT, 3d BTC — WITH.

For reference, the gates-only pooled WITH figure (gates without the factor items) is 51.66% (base 50.95%, n = 115,807).

The checklist helps by a third of a point, which is to say it does not help. Pooled, the shape alone wins 50.90% and the full checklist wins 51.23% — a gain of 0.33 percentage points, against a 50.95% base rate, on a WITH sample of 10,938 cases. The 15-minute WITH cell is actually worse than without (50.31% against 50.65%), and the gains sit in the thinner cells: 4 hours 57.11% on 921 cases, 1 day 61.61% on 112, 3 days 68.54% on 89. With a large pooled sample, a third of a point is the sound of no effect.

### Why traders believe it

Dark cloud cover is the piercing line's dark twin, and its story is about how much ground sellers take back. Closing below the midpoint means sellers did not just trim the rally — they erased most of the last session's work in a single move. That feels like strength, not noise.

But 'most of one session' is a small amount of ground in a real uptrend. A red candle that closes halfway into the prior green candle is an ordinary down session, and ordinary down sessions happen inside uptrends all the time. The midpoint is a neat line on a chart, not a law of markets.

### Three real examples

These three charts are real cases from the data. Two show the pattern working with the checklist met; the third shows it failing with the checklist broken. They illustrate the shape — they are not evidence, and one chart proves nothing.

![S17 winner 1](v2-charts/S17/winner1.png)

*Winner 1 — CYBER, 15m candles, 28 February 2026, 06:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S17-S1 (the pattern sitting in the lowest third of the past year's range); S17-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 3.99% — the direction the pattern predicts.*

![S17 winner 2](v2-charts/S17/winner2.png)

*Winner 2 — TRB, 1h candles, 17 December 2025, 15:00 UTC. The checklist was met in full: L1 (the prior-trend requirement); L2 (above-average volume on the completion candle); S17-S1 (the pattern sitting in the lowest third of the past year's range); S17-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price fell 4.01% — the direction the pattern predicts.*

![S17 loser](v2-charts/S17/loser.png)

*Loser — ARB, 4h candles, 9 July 2026, 20:00 UTC. The checklist was not met: it failed S17-S2 (the longer 50-bar trend still pointing down (an upward retracement)). Over the next four candles, price rose 4.00% — against the direction the pattern predicts.*

### Caveats

- The pooled row counts one market move at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so it is a summary, not six independent pieces of evidence.
- The gain from the checklist is 0.33 percentage points on a large sample — no effect, not a small one.
- The gap-up open leg cannot occur in a market that trades around the clock, so the retest uses an adapted form with a higher high instead of a gap.
- 'The deeper the close into the first body, the stronger the signal' is a gradient with no stated threshold, so no gate was built from it.
- The three charts below are illustrations picked to show the shape working and failing. They prove nothing on their own — the table is the evidence.
- Win% counts only the next four candles. It says nothing about larger moves, longer holds, or whether a trade after this pattern would make money after costs.

---

## A01 — Doji (standard)

![A01 schematic](v2-charts/A01/schematic.png)

A doji is the simplest candle in the book: one candle, almost no body at all. The open and the close land at nearly the same price, so the candle looks like a cross or a plus sign. During the session price may have moved up and down, but by the close neither buyers nor sellers had won anything. The textbook reading, from Steve Nison and Thomas Bulkowski, is indecision. A doji does not point up or down. It says the last move has run out of conviction, and the next candle will decide what happens next.

That makes the doji different from every directional pattern in this book. There is no direction to be right or wrong about. The only question is whether the market stays quiet after a doji, or breaks out hard in one direction. Bulkowski splits the same shape by context into the northern doji, after a rise, and the southern doji, after a fall. Either way, the doji itself is a pause, not a prediction.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–3 (Nison):
- **Factor** — A prior downtrend over the 5- and 10-bar windows, with a 10-bar move at least half the typical size. This is a direction-free pattern, so no trend condition applies — not in WITH.
- **Factor** — The next candle closes beyond the completion close. This is a direction-free pattern, so no directional confirmation applies — not in WITH.
- **Factor** — A doji only carries meaning after an extended move; in a range it is just indecision. Bulkowski splits the same shape by trend into the northern doji (after a rise) and the southern doji (after a fall). In WITH, tested as the 10-bar move-magnitude leg with the direction ignored.

Conditions 4–9 (Bulkowski):
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Gate** — The pattern low sits within 2% of the lowest low of the previous 20 candles. In WITH in name, but note: the location layer does not filter occurrences for direction-free patterns in this test, so the effective WITH filter is the extended-move leg and the tall-shadow leg below.
- **Factor** — The next candle decides what the doji meant: a close beyond the doji's high or low resolves the indecision. Tested separately — not in WITH.
- **Factor** — Southern doji that appear within a third of the yearly low perform best. Not in WITH — tested as the separate yearly-low regime arm instead (see below).
- **Factor** — Southern doji with shadows taller than the median outperform. In WITH, tested as the combined upper-plus-lower shadow above the median combined shadow of the prior 20 bars.
- **Factor** — Southern doji within a third of the yearly high tend to act as reversals. Not in WITH — tested as the separate yearly-high regime arm instead (see below).

The yearly-low and yearly-high tidbits cannot both be in one WITH column: a doji cannot sit in both thirds of the yearly range at once, and this pattern predicts no direction, so there is no direction to resolve them by. They are tested as two separate regime arms, each reporting the share of up and down moves, in the paragraph below the table.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape only (DOJI: body <= 0.10x range). No trend, no volume, no location, no confirmation.

### Without vs with the checklist

This pattern predicts no direction, so there is no win rate. The table shows the share of up moves and down moves over the next 4 candles after the pattern, against the base rate — the share of up and down moves after any candle at all. A win rate would be meaningless here; what matters is whether the split moves away from the base rate.

| Timeframe | Scope | WITHOUT Up% / Down% | WITHOUT base% | WITHOUT n | WITH Up% / Down% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 48.98% up / 51.02% down | 49.05% up / 50.95% down | 2909151 | 49.17% up / 50.83% down | 49.05% up / 50.95% down | 1688052 |
| 15m | Global | 49.23% up / 50.77% down | 49.26% up / 50.74% down | 2170612 | 49.36% up / 50.64% down | 49.26% up / 50.74% down | 1248973 |
| 15m | BTC | 50.06% up / 49.94% down | 50.38% up / 49.62% down | 8184 | 49.73% up / 50.27% down | 50.38% up / 49.62% down | 5200 |
| 1h | Global | 48.86% up / 51.14% down | 48.95% up / 51.05% down | 529967 | 49.12% up / 50.88% down | 48.95% up / 51.05% down | 315197 |
| 1h | BTC | 50.42% up / 49.58% down | 50.63% up / 49.37% down | 2511 | 49.60% up / 50.40% down | 50.63% up / 49.37% down | 1504 |
| 4h | Global | 48.13% up / 51.87% down | 48.02% up / 51.98% down | 134697 | 48.69% up / 51.31% down | 48.02% up / 51.98% down | 80767 |
| 4h | BTC | 50.32% up / 49.68% down | 50.97% up / 49.03% down | 626 | 50.30% up / 49.70% down | 50.97% up / 49.03% down | 334 |
| 12h | Global | 45.70% up / 54.30% down | 46.74% up / 53.26% down | 45272 | 46.32% up / 53.68% down | 46.74% up / 53.26% down | 26489 |
| 12h | BTC | 40.36% up / 59.64% down | 50.20% up / 49.80% down | 223 | 40.98% up / 59.02% down | 50.20% up / 49.80% down | 122 |
| 1d | Global | 42.47% up / 57.53% down | 44.26% up / 55.74% down | 21511 | 44.17% up / 55.83% down | 44.26% up / 55.74% down | 12760 |
| 1d | BTC | 48.65% up / 51.35% down | 50.00% up / 50.00% down | 111 | 49.09% up / 50.91% down | 50.00% up / 50.00% down | 55 |
| 3d | Global | 39.86% up / 60.14% down | 40.16% up / 59.84% down | 7092 | 36.94% up / 63.06% down | 40.16% up / 59.84% down | 3866 |
| 3d | BTC | 50.00% up / 50.00% down | 51.52% up / 48.48% down | 32 | 50.00% up / 50.00% down | 51.52% up / 48.48% down | 24 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 48.98% up / 51.02% down (n=2909151); BTC 49.95% up / 50.05% down (n=11687).

Cells with n below 100 are not claimable: 1d BTC WITH (n=55), 3d BTC WITHOUT (n=32), 3d BTC WITH (n=24).

Pooled across all timeframes, the share of up moves after this pattern was 48.98% without the checklist (n=2909151) and 49.17% with it (n=1688052), against a base rate of 49.05% up moves after any candle. That is a change of +0.19 percentage points from applying the checklist — effectively nothing. Neither number is far from the base rate, which is what indecision looks like in numbers: the pattern does not tilt the next move either way, with or without its checklist. Across timeframes the split barely moves, except at 3d, where the checklist pushes the up share down to 36.94% from 39.66% (n=3866), further from the base rate of 40.16% up rather than closer to it.

Two yearly-location tidbits in the textbook pull in different directions for the southern doji, so they were tested as two separate regime arms instead of one checklist item. Doji at the yearly low went up 48.98% of the time (n=1076513), and doji at the yearly high went up 49.32% (n=20486), against a base rate of 49.05% up — no location effect either way. The high arm is also far thinner than the low arm: doji cluster at yearly lows, not highs.

### Why traders believe it

A doji feels meaningful because it looks like a fight that ended in a draw. After a long run in one direction, traders see the tiny body and read exhaustion: the side that was winning could not push any further. That story is plausible, and it is also the trap. A draw can mean exhaustion, but it can also mean both sides are simply waiting — for news, for the next session, for someone else to move first. Nothing in the shape itself says which it is.

The honest version of the doji is narrower than the folklore. It marks indecision, and indecision is resolved by the next candle, not by the doji. A trader who acts on the doji alone is betting that a pause must become a turn. Most pauses are just pauses.

### Three real examples

![A01 winner 1](v2-charts/A01/winner1.png)

*1INCH, 15m, 01 Feb 2025, 20:45 UTC. checklist met (a sustained 10-bar move at least half the usual size (either direction); upper and lower shadows longer than the usual shadows of the last 20 bars). Price moved only 0.30% in either direction over the next 4 bars — indecision held.*
![A01 winner 2](v2-charts/A01/winner2.png)

*TRX, 1h, 10 Nov 2025, 19:00 UTC. checklist met (a sustained 10-bar move at least half the usual size (either direction); upper and lower shadows longer than the usual shadows of the last 20 bars). Price moved only 0.47% in either direction over the next 4 bars — indecision held.*
![A01 loser](v2-charts/A01/loser.png)

*OP, 4h, 30 Sep 2025, 20:00 UTC. checklist failed (a sustained 10-bar move at least half the usual size (either direction)). Price moved 3.79% in either direction over the next 4 bars — a strong move, so indecision did not hold.*

### Caveats

- Pooled, the split after this pattern is 48.98% up / 51.02% down without the checklist and 49.17% up / 50.83% down with it, against a base of 49.05% up. That is indecision, with or without the checklist.
- Small samples are a problem beyond the pooled row: 3 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The textbook gives the doji meaning only after an extended move. In a sideways range it is, in Nison's words, just indecision. Our earlier shape-only test counted every doji anywhere, including ones in the middle of nowhere.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A02 — Gravestone Doji

![A02 schematic](v2-charts/A02/schematic.png)

A gravestone doji looks like an upside-down T. The open, the low and the close all sit at nearly the same price at the bottom of the candle, and a long upper shadow stretches above them. During the session buyers pushed price well up, and by the close sellers had driven it all the way back down. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bearish sign at a market top: buyers tried, failed, and gave everything back.

Bulkowski is unusually blunt about this one. In his own tests the gravestone doji reversed the trend only about 51% of the time, and he calls that random. The shape is dramatic, but drama is not evidence.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Condition 1 (Nison):
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. In WITH.

Conditions 2–6 (Bulkowski):
- **Factor** — A prior uptrend over the 5- and 10-bar windows, with a 10-bar move at least half the typical size. Bulkowski requires no prior trend for the gravestone doji — not in WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (down) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — Gravestone doji candles that appear within a third of the yearly low perform best. In WITH.
- **Factor** — Gravestone doji candles taller than the median move about 50% farther after the breakout than shorter ones. In WITH, tested as the candle's range above the median range of the prior 20 bars.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (DOJI, upper shadow >= 0.5x range, lower shadow <= 0.1x range) + 5-bar UP trend — but the UP trend was IMPOSED by the old test and is NOT a textbook requirement (Bulkowski: no trend required). No volume, no location, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 48.95% | 50.95% | 176781 | 49.95% | 50.95% | 26375 |
| 15m | Global | 48.65% | 50.74% | 150889 | 49.50% | 50.74% | 21294 |
| 15m | BTC | 51.98% | 49.62% | 329 | 50.00% | 49.62% | 34 |
| 1h | Global | 49.70% | 51.05% | 20281 | 50.27% | 51.05% | 3718 |
| 1h | BTC | 53.41% | 49.37% | 88 | 33.33% | 49.37% | 12 |
| 4h | Global | 52.82% | 51.98% | 3754 | 55.16% | 51.98% | 881 |
| 4h | BTC | 36.36% | 49.03% | 11 | — | 49.03% | 0 |
| 12h | Global | 58.61% | 53.26% | 1191 | 59.51% | 53.26% | 326 |
| 12h | BTC | 60.00% | 49.80% | 5 | — | 49.80% | 0 |
| 1d | Global | 55.03% | 55.74% | 467 | 61.26% | 55.74% | 111 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | 51.76% | 59.84% | 199 | 33.33% | 59.84% | 45 |
| 3d | BTC | — | 48.48% | 0 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 48.95% (n=176781); BTC 51.96% (n=433).

Cells with n below 100 are not claimable: 15m BTC WITH (n=34), 1h BTC WITHOUT (n=88), 1h BTC WITH (n=12), 4h BTC WITHOUT (n=11), 4h BTC WITH (n=0), 12h BTC WITHOUT (n=5), 12h BTC WITH (n=0), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITH (n=45), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 48.95% of the time without the checklist (n=176781) and 49.95% with it (n=26375), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +1.00 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 4h (55.16% vs 52.82%, n=881) and 1d (61.26% vs 55.03%, n=111); nowhere does it clearly hurt.

### Why traders believe it

The gravestone tells a vivid story, and vivid stories are easy to believe. Buyers charged higher, sellers stood their ground, price collapsed back to where it started. It looks like rejection, and rejection at a top feels like exactly the moment to sell. The problem is that a single failed push happens all the time in healthy uptrends too. One candle of selling does not mean the buyers are finished. It means they lost one session.

What makes the shape tempting is that it shows the top of the move. Traders anchor on the high of the shadow as the level that could not hold. But a level that could not hold for one candle is not the same as a level that will never hold again.

### Three real examples

![A02 winner 1](v2-charts/A02/winner1.png)

*SHIB, 1h, 13 Apr 2025, 18:00 UTC. checklist met (near the 20-bar high; Pattern low sits within the lowest third of the prior 365-day high-low range.; R[i] > median(R[i-20..i-1])). Price fell 3.00% over the next 4 bars.*
![A02 winner 2](v2-charts/A02/winner2.png)

*ARB, 15m, 30 Jun 2025, 08:00 UTC. checklist met (near the 20-bar high; Pattern low sits within the lowest third of the prior 365-day high-low range.; R[i] > median(R[i-20..i-1])). Price fell 3.24% over the next 4 bars.*
![A02 loser](v2-charts/A02/loser.png)

*SEI, 1d, 27 May 2026, 00:00 UTC. checklist failed (near the 20-bar high). Price rose 2.96% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 49.95% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 12 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski requires no prior trend for the gravestone doji, but our earlier shape-only test imposed a 5-bar uptrend that the textbook does not require. The retest drops that imposed trend, so the WITH column here is built on the textbook's own terms, not the old test's.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A03 — Spinning Top

![A03 schematic](v2-charts/A03/schematic.png)

A spinning top is one candle with a small body in the middle and long shadows above and below it. Price swung both ways during the session and finished near where it started. Like the doji, it is a picture of indecision: buyers pushed, sellers pushed back, nobody won. Steve Nison treats it as a pause rather than a stand-alone reversal, and Thomas Bulkowski's tests found it reversing about 50% of the time — he calls that acting randomly.

The difference from a doji is only one of degree. A doji has almost no body at all; a spinning top has a small one. Both say the same thing: the market could not decide. The spinning top appears far more often than the doji, because its shape is looser, so it is the more common version of the same shrug.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–3 (Nison):
- **Factor** — A prior downtrend over the 5- and 10-bar windows, with a 10-bar move at least half the typical size. This is a direction-free pattern, so no trend condition applies — not in WITH.
- **Factor** — The next candle closes beyond the completion close. This is a direction-free pattern, so no directional confirmation applies — not in WITH.
- **Factor** — After a strong move (several large candles in one direction) a spinning top warns the move is slowing; in a range it is more of the same indecision. Nison treats it as a pause, not a stand-alone reversal. In WITH, tested as the 10-bar move-magnitude leg with the direction ignored.

Conditions 4–8 (Bulkowski):
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. In WITH in name, but note: the location layer does not filter occurrences for direction-free patterns in this test, so the effective WITH filter is the strong-move leg, the tall-shadow leg and the yearly-low leg below.
- **Factor** — The next candle resolves the stalemate: a close above the spinning top's high (bullish) or below its low (bearish) shows the direction. Tested separately — not in WITH.
- **Factor** — White spinning tops with shadows taller than the median outperform shorter ones. In WITH, tested as the combined upper-plus-lower shadow above the median combined shadow of the prior 20 bars.
- **Factor** — Spinning tops within a third of the yearly low perform best. In WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape only (SMALL body, upper and lower shadows >= body). No trend, no volume, no location, no confirmation.

### Without vs with the checklist

This pattern predicts no direction, so there is no win rate. The table shows the share of up moves and down moves over the next 4 candles after the pattern, against the base rate — the share of up and down moves after any candle at all. A win rate would be meaningless here; what matters is whether the split moves away from the base rate.

| Timeframe | Scope | WITHOUT Up% / Down% | WITHOUT base% | WITHOUT n | WITH Up% / Down% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 48.88% up / 51.12% down | 49.05% up / 50.95% down | 5793673 | 48.89% up / 51.11% down | 49.05% up / 50.95% down | 1783130 |
| 15m | Global | 49.15% up / 50.85% down | 49.26% up / 50.74% down | 4217880 | 49.16% up / 50.84% down | 49.26% up / 50.74% down | 1280934 |
| 15m | BTC | 50.31% up / 49.69% down | 50.38% up / 49.62% down | 17085 | 50.36% up / 49.64% down | 50.38% up / 49.62% down | 3358 |
| 1h | Global | 48.74% up / 51.26% down | 48.95% up / 51.05% down | 1115593 | 48.88% up / 51.12% down | 48.95% up / 51.05% down | 355768 |
| 1h | BTC | 50.37% up / 49.63% down | 50.63% up / 49.37% down | 5279 | 49.67% up / 50.33% down | 50.63% up / 49.37% down | 906 |
| 4h | Global | 47.90% up / 52.10% down | 48.02% up / 51.98% down | 297414 | 48.09% up / 51.91% down | 48.02% up / 51.98% down | 95958 |
| 4h | BTC | 51.97% up / 48.03% down | 50.97% up / 49.03% down | 1470 | 55.08% up / 44.92% down | 50.97% up / 49.03% down | 236 |
| 12h | Global | 46.29% up / 53.71% down | 46.74% up / 53.26% down | 100255 | 46.31% up / 53.69% down | 46.74% up / 53.26% down | 30738 |
| 12h | BTC | 46.49% up / 53.51% down | 50.20% up / 49.80% down | 527 | 45.05% up / 54.95% down | 50.20% up / 49.80% down | 91 |
| 1d | Global | 43.07% up / 56.93% down | 44.26% up / 55.74% down | 47776 | 40.90% up / 59.10% down | 44.26% up / 55.74% down | 15285 |
| 1d | BTC | 52.73% up / 47.27% down | 50.00% up / 50.00% down | 256 | 52.50% up / 47.50% down | 50.00% up / 50.00% down | 40 |
| 3d | Global | 39.66% up / 60.34% down | 40.16% up / 59.84% down | 14755 | 32.49% up / 67.51% down | 40.16% up / 59.84% down | 4447 |
| 3d | BTC | 52.46% up / 47.54% down | 51.52% up / 48.48% down | 61 | 36.36% up / 63.64% down | 51.52% up / 48.48% down | 11 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 48.88% up / 51.12% down (n=5793673); BTC 50.37% up / 49.63% down (n=24678).

Cells with n below 100 are not claimable: 12h BTC WITH (n=91), 1d BTC WITH (n=40), 3d BTC WITHOUT (n=61), 3d BTC WITH (n=11).

Pooled across all timeframes, the share of up moves after this pattern was 48.88% without the checklist (n=5793673) and 48.89% with it (n=1783130), against a base rate of 49.05% up moves after any candle. That is a change of +0.01 percentage points from applying the checklist — effectively nothing. Neither number is far from the base rate, which is what indecision looks like in numbers: the pattern does not tilt the next move either way, with or without its checklist. Across timeframes the split barely moves, except at 3d, where the checklist pushes the up share down to 32.49% from 39.66% (n=4447), further from the base rate of 40.16% up rather than closer to it.

### Why traders believe it

A spinning top after a strong run feels like a warning. The move that was going straight up or straight down suddenly wobbles, with long shadows in both directions. Traders read that wobble as the trend losing its nerve. Sometimes it is. But a wobble is also what a trend looks like when it is catching its breath. Strong moves do not travel in straight lines; they pause, shake out the nervous, and continue.

The psychology cuts both ways, which is why the pattern is hard to trade. Bulls see the lower shadow as buyers stepping in; bears see the upper shadow as sellers stepping in. Both can point at the same candle and feel confirmed. A shape that confirms everyone confirms no one.

### Three real examples

![A03 winner 1](v2-charts/A03/winner1.png)

*1INCH, 15m, 15 Dec 2025, 06:45 UTC. checklist met (a sustained 10-bar move at least half the usual size (either direction); upper and lower shadows longer than the usual shadows of the last 20 bars; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved only 0.30% in either direction over the next 4 bars — indecision held.*
![A03 winner 2](v2-charts/A03/winner2.png)

*1INCH, 15m, 25 Sep 2026, 06:45 UTC. checklist met (a sustained 10-bar move at least half the usual size (either direction); upper and lower shadows longer than the usual shadows of the last 20 bars; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved only 0.30% in either direction over the next 4 bars — indecision held.*
![A03 loser](v2-charts/A03/loser.png)

*FET, 1d, 15 Jun 2026, 00:00 UTC. checklist failed (a sustained 10-bar move at least half the usual size (either direction); upper and lower shadows longer than the usual shadows of the last 20 bars). Price moved 9.65% in either direction over the next 4 bars — a strong move, so indecision did not hold.*

### Caveats

- Pooled, the split after this pattern is 48.88% up / 51.12% down without the checklist and 48.89% up / 51.11% down with it, against a base of 49.05% up. That is indecision, with or without the checklist.
- Small samples are a problem beyond the pooled row: 4 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Nison reads the spinning top as a warning only after a strong move, with several large candles in one direction behind it. In a range it is more of the same indecision. Our earlier shape-only test counted every spinning top anywhere, with no regard for what came before it.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A04 — White Marubozu

![A04 schematic](v2-charts/A04/schematic.png)

A white marubozu is one tall white candle with almost no shadow at either end. It opens at or near its low and closes at or near its high, so buyers controlled the whole session from start to finish. There is no wobble, no rejection, no indecision — just a clean, full-length push upward. The textbook reading, from Thomas Bulkowski and Steve Nison, is continuation: strength like this is supposed to carry forward.

Bulkowski's own tests are cooler than the theory. He found the white marubozu continuing only about 56% of the time, and called that near random. A candle that already moved a long way in one session has, by definition, already done the moving.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Factor** — A prior uptrend over the 5- and 10-bar windows, with a 10-bar move at least half the typical size. The textbook sets no trend requirement for this pattern — not in WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement of this kind for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (up) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — White marubozu candles within a third of the yearly low perform best. In WITH — one half of the yearly location check.
- **Factor** — White marubozu patterns within a third of the yearly high act as continuations most often. In WITH — the other half of the yearly location check. A continuation of a white marubozu is up, so both halves point the same way.
- **Factor** — Breakouts below the 50-trading-day moving average tend to work best. In WITH, tested as the close below the 50-bar exponential moving average.

The two yearly conditions are ORed, not ANDed: the location check passes if the pattern sits in either third of the yearly range. A pattern cannot sit in both thirds at once, so ANDing them would leave almost no occurrences at all. This pattern does have a checklist now — the earlier edition's claim that it had none was wrong: the yearly-location notes and the moving-average note above are the checklist, and the WITH column applies them.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape only (bullish, body >= 0.95x range). No trend (none required by the textbook either), no volume, no location, no confirmation.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 44.36% | 49.05% | 848335 | 46.27% | 49.05% | 281897 |
| 15m | Global | 44.32% | 49.26% | 773373 | 46.33% | 49.26% | 256564 |
| 15m | BTC | 49.74% | 50.38% | 1924 | 51.83% | 50.38% | 355 |
| 1h | Global | 44.59% | 48.95% | 67147 | 45.90% | 48.95% | 22830 |
| 1h | BTC | 48.59% | 50.63% | 177 | 58.33% | 50.63% | 36 |
| 4h | Global | 45.68% | 48.02% | 6388 | 44.66% | 48.02% | 2078 |
| 4h | BTC | 50.00% | 50.97% | 18 | 50.00% | 50.97% | 2 |
| 12h | Global | 46.32% | 46.74% | 911 | 37.45% | 46.74% | 259 |
| 12h | BTC | 100.00% | 50.20% | 1 | — | 50.20% | 0 |
| 1d | Global | 49.05% | 44.26% | 422 | 46.09% | 44.26% | 115 |
| 1d | BTC | 50.00% | 50.00% | 4 | 0.00% | 50.00% | 1 |
| 3d | Global | 41.49% | 40.16% | 94 | 31.37% | 40.16% | 51 |
| 3d | BTC | — | 51.52% | 0 | — | 51.52% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 44.36% (n=848335); BTC 49.67% (n=2124).

Cells with n below 100 are not claimable: 1h BTC WITH (n=36), 4h BTC WITHOUT (n=18), 4h BTC WITH (n=2), 12h BTC WITHOUT (n=1), 12h BTC WITH (n=0), 1d BTC WITHOUT (n=4), 1d BTC WITH (n=1), 3d Global WITHOUT (n=94), 3d Global WITH (n=51), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 44.36% of the time without the checklist (n=848335) and 46.27% with it (n=281897), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by +1.91 percentage points — the largest gain the checklist produces for this pattern — and it still leaves the pattern 2.78 points below the base rate. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 15m (46.33% vs 44.32%, n=256564) and hurts at 12h (37.45% vs 46.32%, n=259) and 1d (46.09% vs 49.05%, n=115).

### Why traders believe it

A marubozu is the most confident-looking candle there is, and confidence is contagious. Traders see a session where buyers never let go and conclude that buyers are in charge now. Momentum feels like the safest bet in markets: buy what is going up, because it is going up.

The counter-story is just as simple. A candle with no shadows has already used up a whole session's worth of buying in one go. The buyers who wanted in are in. What is left is the question of who buys next, at a higher price, after the easy move is over. Momentum works until the moment it does not, and the marubozu gives no hint about when that moment arrives.

### Three real examples

![A04 winner 1](v2-charts/A04/winner1.png)

*1INCH, 15m, 03 Oct 2026, 10:00 UTC. checklist met (yearly location (pattern in the yearly-low or yearly-high third); C[i] < EMA50 of closes (50-bar exponential moving average)). Price rose 2.85% over the next 4 bars.*
![A04 winner 2](v2-charts/A04/winner2.png)

*ALGO, 15m, 09 Nov 2025, 10:15 UTC. checklist met (yearly location (pattern in the yearly-low or yearly-high third); C[i] < EMA50 of closes (50-bar exponential moving average)). Price rose 2.98% over the next 4 bars.*
![A04 loser](v2-charts/A04/loser.png)

*OP, 4h, 03 Jun 2026, 04:00 UTC. checklist failed (C[i] < EMA50 of closes (50-bar exponential moving average)). Price fell 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 46.27% against a base rate of 49.05% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 11 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: This pattern has a checklist after all — Bulkowski's yearly-location notes (near the yearly low it performs best; near the yearly high it most often acts as a continuation, which for a white marubozu is up) plus the close-below-the-50-bar-moving-average note. The WITH column applies the location check (either third) and the moving-average factor.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A05 — Black Marubozu

![A05 schematic](v2-charts/A05/schematic.png)

A black marubozu is the mirror of the white one: a single tall black candle with almost no shadow at either end. It opens at or near its high and closes at or near its low, so sellers controlled the whole session from start to finish. The textbook reading, from Thomas Bulkowski and Steve Nison, is continuation downward: strength like this is supposed to carry forward.

Bulkowski's own tests are cooler than the theory. He found the black marubozu continuing only about 53% of the time, and called that near random. A candle that already fell a long way in one session has, by definition, already done the falling.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–5 (Bulkowski):
- **Factor** — A prior uptrend over the 5- and 10-bar windows, with a 10-bar move at least half the typical size. The textbook sets no trend requirement for this pattern — not in WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. The textbook sets no location requirement of this kind for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (down) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — Black marubozu candles within a third of the yearly low perform best. In WITH. This single location condition is the whole checklist for this pattern: WITH means the shape plus the yearly-low location.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape only (bearish, body >= 0.95x range). No trend (none required by the textbook either), no volume, no location, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 46.04% | 50.95% | 876281 | 45.73% | 50.95% | 705706 |
| 15m | Global | 45.93% | 50.74% | 798270 | 45.56% | 50.74% | 645923 |
| 15m | BTC | 47.36% | 49.62% | 1856 | 47.90% | 49.62% | 524 |
| 1h | Global | 47.27% | 51.05% | 70079 | 47.51% | 51.05% | 54451 |
| 1h | BTC | 50.00% | 49.37% | 168 | 50.00% | 49.37% | 60 |
| 4h | Global | 44.95% | 51.98% | 6338 | 47.02% | 51.98% | 4358 |
| 4h | BTC | 26.09% | 49.03% | 23 | 28.57% | 49.03% | 7 |
| 12h | Global | 58.80% | 53.26% | 1119 | 55.65% | 53.26% | 699 |
| 12h | BTC | — | 49.80% | 0 | — | 49.80% | 0 |
| 1d | Global | 52.02% | 55.74% | 396 | 46.22% | 55.74% | 225 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | 36.71% | 59.84% | 79 | 42.00% | 59.84% | 50 |
| 3d | BTC | 0.00% | 48.48% | 1 | 0.00% | 48.48% | 1 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 46.04% (n=876281); BTC 47.31% (n=2048).

Cells with n below 100 are not claimable: 1h BTC WITH (n=60), 4h BTC WITHOUT (n=23), 4h BTC WITH (n=7), 12h BTC WITHOUT (n=0), 12h BTC WITH (n=0), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=79), 3d Global WITH (n=50), 3d BTC WITHOUT (n=1), 3d BTC WITH (n=1).

Pooled across all timeframes, the pattern pointed in its expected direction 46.04% of the time without the checklist (n=876281) and 45.73% with it (n=705706), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only -0.31 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 4h (47.02% vs 44.95%, n=4358) and hurts at 12h (55.65% vs 58.80%, n=699) and 1d (46.22% vs 52.02%, n=225).

### Why traders believe it

A black marubozu looks like panic made visible. Sellers never let go for a whole session, and traders read that as the start of something bigger — the first candle of a collapse. Fear moves fast, and a candle like this makes it easy to imagine the next one will look the same.

The counter-story is the same as for its white twin. The sellers who wanted out are out. The move has already happened. A market that has just fallen hard in one session can keep falling, but it can also bounce simply because the selling is spent. The candle shows what happened, not what happens next.

### Three real examples

![A05 winner 1](v2-charts/A05/winner1.png)

*1INCH, 15m, 05 Jun 2026, 05:00 UTC. checklist met (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 2.99% over the next 4 bars.*
![A05 winner 2](v2-charts/A05/winner2.png)

*1INCH, 15m, 22 Nov 2025, 11:30 UTC. checklist met (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 2.91% over the next 4 bars.*
![A05 loser](v2-charts/A05/loser.png)

*XLM, 4h, 06 Aug 2025, 00:00 UTC. checklist failed (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price rose 2.99% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 45.73% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 11 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's trading note — black marubozu candles near the yearly low performed best — is now the checklist for this pattern: WITH means the shape plus the yearly-low location. The earlier edition's claim that the pattern had no textbook checklist was wrong.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A06 — Falling Three Methods

![A06 schematic](v2-charts/A06/schematic.png)

Falling three methods is a five-candle pause inside a decline. First comes a tall black candle. Then three small candles drift upward, staying inside the first candle's range — a small bounce that never gets anywhere. Then a second tall black candle closes below the first candle's close, and the decline resumes. The textbook reading, from Thomas Bulkowski and Steve Nison, is bearish continuation: the pause was a rest, not a turn. Bulkowski's tests put the continuation rate at about 71%.

It is one of the rarest patterns in this book. The shape is so specific — five candles, all in the right places — that it hardly ever appears. Rarity makes it feel special, but it also makes it almost impossible to test properly.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Bulkowski).
- **Gate** — The three middle candles must remain within the high-low range of the first candle; the final candle closes below the first day's close (Bulkowski). The old test used the stricter close below the first candle's LOW. (set by Bulkowski).
- **Gate** — The three middle candles trend upward as a group; the middle one of the three may be either black or white (Bulkowski). (set by Bulkowski).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bearish + three bullish inside first range + LONG bearish close below first low) + 5-bar DOWN trend, middle closes NOT strictly ascending (partition vs S16). No volume, no location, no 10-bar/magnitude, no further confirmation (fifth candle is the confirmation).

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 44.29% | 50.95% | 70 | 52.78% | 50.95% | 36 |
| 15m | Global | 34.55% | 50.74% | 55 | 44.83% | 50.74% | 29 |
| 15m | BTC | — | 49.62% | 0 | — | 49.62% | 0 |
| 1h | Global | 88.89% | 51.05% | 9 | 100.00% | 51.05% | 4 |
| 1h | BTC | — | 49.37% | 0 | — | 49.37% | 0 |
| 4h | Global | 66.67% | 51.98% | 6 | 66.67% | 51.98% | 3 |
| 4h | BTC | — | 49.03% | 0 | — | 49.03% | 0 |
| 12h | Global | — | 53.26% | 0 | — | 53.26% | 0 |
| 12h | BTC | — | 49.80% | 0 | — | 49.80% | 0 |
| 1d | Global | — | 55.74% | 0 | — | 55.74% | 0 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | — | 59.84% | 0 | — | 59.84% | 0 |
| 3d | BTC | — | 48.48% | 0 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 52.78% (n=36); BTC — (n=0).

Cells with n below 100 are not claimable: Pooled Global WITHOUT (n=70), Pooled Global WITH (n=36), 15m Global WITHOUT (n=55), 15m Global WITH (n=29), 15m BTC WITHOUT (n=0), 15m BTC WITH (n=0), 1h Global WITHOUT (n=9), 1h Global WITH (n=4), 1h BTC WITHOUT (n=0), 1h BTC WITH (n=0), 4h Global WITHOUT (n=6), 4h Global WITH (n=3), 4h BTC WITHOUT (n=0), 4h BTC WITH (n=0), 12h Global WITHOUT (n=0), 12h Global WITH (n=0), 12h BTC WITHOUT (n=0), 12h BTC WITH (n=0), 1d Global WITHOUT (n=0), 1d Global WITH (n=0), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=0), 3d Global WITH (n=0), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 44.29% of the time without the checklist (n=70) and 52.78% with it (n=36), against a base rate of 50.95% — how often that direction happened after any candle at all. That is a change of +8.49 percentage points from applying the checklist, but the WITH sample is only 36, below 100, so the WITH figure is not claimable and the change means nothing on its own.  Across timeframes (counting only cells with n of 100 or more on both sides) there is no timeframe where the checklist changes the rate by 2 percentage points or more in either direction.

### Why traders believe it

The pattern tells a clean story about a tired market. Sellers push price down hard, buyers try a small recovery, the recovery stalls inside the sellers' range, and then sellers return and finish the job. Each small up candle looks like hope, and the final black candle looks like hope being answered.

The story works because it matches how declines actually feel: not one straight fall, but a fall, a pause, a fall. Traders who lived through the pause remember the relief of the small bounce, and the final candle feels like betrayal. But a pause that ends in resumption is only visible in hindsight. While the three small candles are forming, they look exactly like the start of a recovery.

### Three real examples

![A06 winner 1](v2-charts/A06/winner1.png)

*AAVE, 15m, 02 Apr 2025, 22:00 UTC. checklist met (sustained prior trend; H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k; C[i] < C[i-4] (Bulkowski; the old test's stricter C[i] < L[i-4] already implies it)). Price fell 1.94% over the next 4 bars.*
![A06 winner 2](v2-charts/A06/winner2.png)

*HIVE, 1h, 03 Mar 2025, 18:00 UTC. checklist met (sustained prior trend; H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k; C[i] < C[i-4] (Bulkowski; the old test's stricter C[i] < L[i-4] already implies it)). Price fell 1.60% over the next 4 bars.*
![A06 loser](v2-charts/A06/loser.png)

*ETC, 4h, 05 Oct 2024, 16:00 UTC. checklist failed (sustained prior trend). Price rose 1.36% over the next 4 bars.*

### Caveats

- The pooled WITH sample is only 36, below 100, so the WITH rate of 52.78% is not claimable — it could easily be noise.
- Small samples are a problem beyond the pooled row: 26 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Our earlier test used a stricter final leg than Bulkowski: it required the last candle to close below the first candle's low, while Bulkowski requires only a close below the first candle's close. The retest follows Bulkowski's version. The old test also did not check that the three middle candles rose as a group.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A07 — Morning Doji Star

![A07 schematic](v2-charts/A07/schematic.png)

The morning doji star is three candles after a decline. First a tall black candle, then a doji that gaps below it — selling has stalled so completely that the session ends in a draw at the low. Then a tall white candle that gaps above the doji and closes well into the first candle's body. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bullish reversal, and it is one of the strongest claims in the candlestick literature: Bulkowski's tests put the reversal rate at about 76%. Nison considers the doji version more bullish than the regular morning star, because the middle candle shows selling stopping dead.

The catch is in the gaps. In stock markets the candles genuinely gap apart. In crypto, which trades around the clock, one candle's open is the last candle's close, so true gaps cannot happen. The version tested here is adapted: the doji sits below the first candle's range and the third candle recovers, without literal gaps.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. In WITH. (The earlier edition said the textbook sets no volume requirement for this pattern; that was wrong — Bulkowski's page states verbatim that volume gives performance clues.)
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (up) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — The middle doji's body gaps below the prior candle's body, and the final white candle's body gaps above the doji's body. Could not be tested: gaps are structurally impossible in crypto, so no proxy was invented — not in WITH.
- **Gate** — The final white candle must close well into the first candle's body (above its midpoint, as in the morning star). In WITH.
- **Factor** — Morning doji star candles that appear within a third of the yearly high tend to act as reversals most often. In WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bearish + DOJI middle + bullish close above first-body midpoint) + 5-bar DOWN trend. Gap legs dropped (adapted). No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 47.32% | 49.05% | 251996 | 47.99% | 49.05% | 796 |
| 15m | Global | 47.40% | 49.26% | 179246 | 47.16% | 49.26% | 598 |
| 15m | BTC | 48.04% | 50.38% | 895 | 44.64% | 50.38% | 56 |
| 1h | Global | 46.99% | 48.95% | 51434 | 50.97% | 48.95% | 155 |
| 1h | BTC | 44.79% | 50.63% | 259 | 66.67% | 50.63% | 9 |
| 4h | Global | 48.70% | 48.02% | 13596 | 56.25% | 48.02% | 32 |
| 4h | BTC | 50.00% | 50.97% | 56 | 100.00% | 50.97% | 2 |
| 12h | Global | 47.84% | 46.74% | 4887 | 33.33% | 46.74% | 3 |
| 12h | BTC | 47.62% | 50.20% | 21 | — | 50.20% | 0 |
| 1d | Global | 41.78% | 44.26% | 2154 | 20.00% | 44.26% | 5 |
| 1d | BTC | 33.33% | 50.00% | 12 | — | 50.00% | 0 |
| 3d | Global | 38.29% | 40.16% | 679 | 33.33% | 40.16% | 3 |
| 3d | BTC | 100.00% | 51.52% | 2 | — | 51.52% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 48.06% (n=149645); BTC 48.34% (n=664).

Cells with n below 100 are not claimable: 15m BTC WITH (n=56), 1h BTC WITH (n=9), 4h Global WITH (n=32), 4h BTC WITHOUT (n=56), 4h BTC WITH (n=2), 12h Global WITH (n=3), 12h BTC WITHOUT (n=21), 12h BTC WITH (n=0), 1d Global WITH (n=5), 1d BTC WITHOUT (n=12), 1d BTC WITH (n=0), 3d Global WITH (n=3), 3d BTC WITHOUT (n=2), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 47.32% of the time without the checklist (n=251996) and 47.99% with it (n=796), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.67 percentage points — essentially nothing — but it shrinks the sample from 251,996 to 796, so the WITH figure rests on very little data: the yearly-high location factor is rare after a downtrend, and the full checklist almost never fires. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps only at 1h (50.97% vs 46.99%, n=155); nowhere does it clearly hurt.

### Why traders believe it

This pattern is a three-act story, and that is why traders love it. Act one: panic, a long black candle. Act two: exhaustion, a doji — the sellers have nothing left. Act three: return, a long white candle that takes back much of the loss. It reads like a market hitting bottom and turning in real time.

The story is compelling because each act has a clear emotional meaning. Capitulation, then stillness, then buying. But the third candle is doing most of the work. By the time it has closed well into the first candle's body, the turn has already happened. The pattern does not predict the recovery so much as describe it after the fact.

### Three real examples

![A07 winner 1](v2-charts/A07/winner1.png)

*DODO, 15m, 14 Nov 2026, 16:30 UTC. checklist met (sustained prior trend; volume above the 20-bar median; C[i] > midpoint of first candle's body; Pattern high sits within the highest third of the prior 365-day high-low range.). Price rose 2.90% over the next 4 bars.*
![A07 winner 2](v2-charts/A07/winner2.png)

*CRV, 15m, 30 Jul 2025, 19:15 UTC. checklist met (sustained prior trend; volume above the 20-bar median; C[i] > midpoint of first candle's body; Pattern high sits within the highest third of the prior 365-day high-low range.). Price rose 3.44% over the next 4 bars.*
![A07 loser](v2-charts/A07/loser.png)

*OP, 1h, 18 Dec 2024, 15:00 UTC. checklist failed (sustained prior trend; Pattern high sits within the highest third of the prior 365-day high-low range.). Price fell 2.99% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 47.99% against a base rate of 49.05% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 14 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The gap legs — the doji gapping below the first body and the third candle gapping above the doji — are structurally impossible in crypto, so no proxy was invented for them. The tested version is the adapted form, and the gap requirement is recorded as untestable rather than silently dropped. The full checklist leaves only 796 pooled (from 251,996 without it), mostly because the yearly-high location factor is rare after a downtrend — so the WITH rate rests on very little data.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A08 — Evening Doji Star

![A08 schematic](v2-charts/A08/schematic.png)

The evening doji star is the mirror of the morning doji star, after a rise. First a tall white candle, then a doji that gaps above it — buying has stalled so completely that the session ends in a draw at the high. Then a tall black candle that gaps below the doji and closes well into the first candle's body. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bearish reversal. Bulkowski's tests put the reversal rate at about 71%, and he ranks it 12th of 103 patterns for reversal performance.

As with its morning twin, the gaps are the catch. In crypto, which trades around the clock, one candle's open is the last candle's close, so true gaps cannot happen. The version tested here is adapted: the doji sits above the first candle's range and the third candle gives back much of the gain, without literal gaps.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (down) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — The middle doji's body gaps above the prior candle's body, and the final black candle's body gaps below the doji's body. Could not be tested: gaps are structurally impossible in crypto, so no proxy was invented — not in WITH.
- **Gate** — The final black candle must close well into the first candle's body (below its midpoint, as in the evening star). In WITH.
- **Factor** — Evening doji stars within a third of the yearly low tend to act as reversals most often. In WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bullish + DOJI middle + bearish close below first-body midpoint) + 5-bar UP trend. Gap legs dropped (adapted). No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 49.50% | 50.95% | 244393 | 49.74% | 50.95% | 76870 |
| 15m | Global | 49.23% | 50.74% | 174554 | 49.56% | 50.74% | 55184 |
| 15m | BTC | 48.01% | 49.62% | 956 | 46.25% | 49.62% | 160 |
| 1h | Global | 48.75% | 51.05% | 48977 | 48.95% | 51.05% | 15490 |
| 1h | BTC | 45.11% | 49.37% | 266 | 47.37% | 49.37% | 38 |
| 4h | Global | 51.60% | 51.98% | 13286 | 50.15% | 51.98% | 4014 |
| 4h | BTC | 47.95% | 49.03% | 73 | 63.64% | 49.03% | 11 |
| 12h | Global | 57.76% | 53.26% | 4792 | 61.05% | 53.26% | 1317 |
| 12h | BTC | 64.52% | 49.80% | 31 | 0.00% | 49.80% | 4 |
| 1d | Global | 55.00% | 55.74% | 2098 | 54.53% | 55.74% | 662 |
| 1d | BTC | 45.45% | 50.00% | 11 | 50.00% | 50.00% | 2 |
| 3d | Global | 57.43% | 59.84% | 686 | 60.10% | 59.84% | 203 |
| 3d | BTC | 100.00% | 48.48% | 2 | 100.00% | 48.48% | 1 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 49.78% (n=140832); BTC 49.27% (n=751).

Cells with n below 100 are not claimable: 1h BTC WITH (n=38), 4h BTC WITHOUT (n=73), 4h BTC WITH (n=11), 12h BTC WITHOUT (n=31), 12h BTC WITH (n=4), 1d BTC WITHOUT (n=11), 1d BTC WITH (n=2), 3d BTC WITHOUT (n=2), 3d BTC WITH (n=1).

Pooled across all timeframes, the pattern pointed in its expected direction 49.50% of the time without the checklist (n=244393) and 49.74% with it (n=76870), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.24 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 12h (61.05% vs 57.76%, n=1317) and 3d (60.10% vs 57.43%, n=203); nowhere does it clearly hurt.

The textbook disagrees with its own label here. The pattern is classed as a bearish reversal, but Bulkowski's own trading notes say evening doji star candles with upward breakouts perform well. The main test already reports both breakout directions, so no separate variant test was needed — and the data sides with the note, not the label: with the checklist applied, price rose 50.26% of the time and fell 49.74% (n=76870), so the pattern's best measured moves come when it fails upward. The bearish reading does work at the longer timeframes (12h: 61.05% down, n=1317; 3d: 60.10% down, n=203), but pooled, the label is doing more work than the data.

### Why traders believe it

The evening doji star is the top told as a story. Euphoria, in a long white candle. Then hesitation, in a doji at the high — the buyers have nothing left. Then rejection, in a long black candle that takes back much of the gain. It reads like a market that has run out of buyers in real time.

The story is compelling for the same reason its mirror is: each act has a clear emotional meaning. But again the third candle does most of the work. By the time it has closed well into the first candle's body, the fall has already happened. The pattern describes a top after the fact more than it predicts one in advance.

### Three real examples

![A08 winner 1](v2-charts/A08/winner1.png)

*ARB, 15m, 28 Aug 2026, 15:00 UTC. checklist met (sustained prior trend; C[i] < midpoint of first candle's body; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 3.00% over the next 4 bars.*
![A08 winner 2](v2-charts/A08/winner2.png)

*ARB, 4h, 13 Mar 2026, 16:00 UTC. checklist met (sustained prior trend; C[i] < midpoint of first candle's body; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 3.00% over the next 4 bars.*
![A08 loser](v2-charts/A08/loser.png)

*NEAR, 1h, 07 Aug 2024, 23:00 UTC. checklist failed (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price rose 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 49.74% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 9 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The gap legs — the doji gapping above the first body and the third candle gapping below the doji — are structurally impossible in crypto, so no proxy was invented for them. The tested version is the adapted form, and the gap requirement is recorded as untestable rather than silently dropped.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A09 — Upside Tasuki Gap

![A09 schematic](v2-charts/A09/schematic.png)

The upside tasuki gap is three candles in an uptrend. First a white candle, then a second white candle gapping above it, leaving a gap between the two. Then a black candle that opens inside the second candle's body and closes inside the gap — but does not close the gap. The textbook reading, from Thomas Bulkowski, is bullish continuation: the pullback failed to fill the gap, so the uptrend resumes. Bulkowski's tests put the continuation rate at about 57%, and he ranks the pattern 5th of 103 for overall performance.

The gap is the whole pattern, and it is also the problem. In crypto, which trades around the clock, one candle's open is the last candle's close, so a true gap between candles cannot happen. The version tested here is adapted: two strong up candles followed by a down candle that gives back only part of the move, without a literal gap.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (up) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — The second white candle gaps higher, including a gap between the shadows of the first two candles. Could not be tested: gaps are structurally impossible in crypto, so no proxy was invented — not in WITH.
- **Factor** — The third (black) candle opens in the body of the second candle and closes within the gap created between the first two candles, without closing the gap. In WITH.
- **Factor** — Upside Tasuki gap candles that appear within a third of the yearly low usually perform best. In WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape in ADAPTED form (LONG bullish + LONG bullish + bearish close between first open and second close) + 5-bar UP trend; gap leg dropped. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the resolution).

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 46.26% | 49.05% | 192377 | 45.89% | 49.05% | 92225 |
| 15m | Global | 46.42% | 49.26% | 138821 | 46.40% | 49.26% | 65209 |
| 15m | BTC | 48.41% | 50.38% | 787 | 48.64% | 50.38% | 220 |
| 1h | Global | 46.77% | 48.95% | 38295 | 45.98% | 48.95% | 19178 |
| 1h | BTC | 46.39% | 50.63% | 194 | 35.42% | 50.63% | 48 |
| 4h | Global | 43.90% | 48.02% | 9982 | 42.11% | 48.02% | 5016 |
| 4h | BTC | 47.46% | 50.97% | 59 | 37.50% | 50.97% | 16 |
| 12h | Global | 41.83% | 46.74% | 3086 | 39.75% | 46.74% | 1527 |
| 12h | BTC | 65.00% | 50.20% | 20 | 66.67% | 50.20% | 3 |
| 1d | Global | 43.37% | 44.26% | 1591 | 39.27% | 44.26% | 960 |
| 1d | BTC | 66.67% | 50.00% | 6 | 50.00% | 50.00% | 2 |
| 3d | Global | 44.19% | 40.16% | 602 | 43.58% | 40.16% | 335 |
| 3d | BTC | 0.00% | 51.52% | 1 | 0.00% | 51.52% | 1 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 45.94% (n=161844); BTC 48.37% (n=922).

Cells with n below 100 are not claimable: 1h BTC WITH (n=48), 4h BTC WITHOUT (n=59), 4h BTC WITH (n=16), 12h BTC WITHOUT (n=20), 12h BTC WITH (n=3), 1d BTC WITHOUT (n=6), 1d BTC WITH (n=2), 3d BTC WITHOUT (n=1), 3d BTC WITH (n=1).

Pooled across all timeframes, the pattern pointed in its expected direction 46.26% of the time without the checklist (n=192377) and 45.89% with it (n=92225), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only -0.37 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist hurts at 12h (39.75% vs 41.83%, n=1527) and 1d (39.27% vs 43.37%, n=960); nowhere does it clearly help.

### Why traders believe it

A gap is supposed to mean urgency — buyers so eager that they skipped prices to get in. When the next candle tries to come back down and cannot even fill the gap, the story writes itself: the buyers are defending their ground, and the trend is healthy. Traders love gaps because they look like footprints of big, determined money.

The trouble is that a gap in a 24-hour market is a different animal from a gap in a market that closes overnight. In stocks, a gap means something happened while the market was shut. In crypto there is no shut. The adapted version keeps the shape — a strong rise, a small pullback — but the urgency the gap was supposed to prove was never there to begin with.

### Three real examples

![A09 winner 1](v2-charts/A09/winner1.png)

*1INCH, 15m, 12 Oct 2025, 15:30 UTC. checklist met (sustained prior trend; O[i-2] < C[i] < C[i-1] (body terms, already in old test; textbook states it in shadow/gap terms); Pattern low sits within the lowest third of the prior 365-day high-low range.). Price rose 2.98% over the next 4 bars.*
![A09 winner 2](v2-charts/A09/winner2.png)

*1INCH, 15m, 11 Sep 2026, 13:00 UTC. checklist met (sustained prior trend; O[i-2] < C[i] < C[i-1] (body terms, already in old test; textbook states it in shadow/gap terms); Pattern low sits within the lowest third of the prior 365-day high-low range.). Price rose 3.12% over the next 4 bars.*
![A09 loser](v2-charts/A09/loser.png)

*ETC, 4h, 17 Mar 2025, 20:00 UTC. checklist failed (sustained prior trend). Price fell 2.97% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 45.89% against a base rate of 49.05% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 9 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The gap between the shadows of the first two candles is structurally impossible in crypto, so no proxy was invented for it. The tested version is the adapted form. Bulkowski's 57% continuation figure comes from stock data with real gaps, not from this adapted shape.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A10 — Downside Tasuki Gap

![A10 schematic](v2-charts/A10/schematic.png)

The downside tasuki gap is the mirror of the upside version, in a downtrend. First a black candle, then a second black candle gapping below it, leaving a gap between the two. Then a white candle that opens inside the second candle's body and closes inside the gap — but does not close the gap. The textbook reading, from Thomas Bulkowski, is bearish continuation: the bounce failed to fill the gap, so the downtrend resumes.

Here the textbook disagrees with itself. Bulkowski labels the pattern a bearish continuation, but his own tests found it acting as a bullish reversal about 54% of the time. That disagreement is recorded here, not resolved. And as with the upside version, the gap itself cannot happen in crypto, which trades around the clock, so the version tested here is adapted: two strong down candles followed by an up candle that recovers only part of the move.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–9 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (down) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — The second black candle gaps lower, with no shadow overlap between the first two candles. Could not be tested: gaps are structurally impossible in crypto, so no proxy was invented — not in WITH.
- **Factor** — The final white candle opens in the body of the second candle and closes within the gap, without closing the gap. In WITH.
- **Factor** — Downside Tasuki gap candles that appear within a third of the yearly low perform best. In WITH.
- **Factor** — A 4 to 6 week downward move with a downside Tasuki gap is likely to see a reversal. In WITH, tested as a downtrend that began 20 to 30 bars ago.
- **Factor** — Look for the downside Tasuki gap to form as part of an inverted and ascending scallop. Could not be tested from candles alone — not in WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape in ADAPTED form (LONG bearish + LONG bearish + bullish close between second close and first open) + 5-bar DOWN trend; gap leg dropped. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the resolution). NOTE: Bulkowski's tests contradict the bearish-continuation label (bullish reversal 54%) — recorded as a disagreement, not resolved.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 49.70% | 50.95% | 191538 | 50.01% | 50.95% | 6373 |
| 15m | Global | 49.37% | 50.74% | 136907 | 52.03% | 50.74% | 4449 |
| 15m | BTC | 49.37% | 49.62% | 798 | 68.75% | 49.62% | 16 |
| 1h | Global | 49.70% | 51.05% | 39763 | 41.11% | 51.05% | 1591 |
| 1h | BTC | 48.55% | 49.37% | 241 | 0.00% | 49.37% | 3 |
| 4h | Global | 51.98% | 51.98% | 9686 | 66.03% | 51.98% | 262 |
| 4h | BTC | 46.25% | 49.03% | 80 | 100.00% | 49.03% | 1 |
| 12h | Global | 50.06% | 53.26% | 3440 | 59.09% | 53.26% | 44 |
| 12h | BTC | 39.13% | 49.80% | 23 | — | 49.80% | 0 |
| 1d | Global | 63.98% | 55.74% | 1502 | 66.67% | 55.74% | 24 |
| 1d | BTC | 44.44% | 50.00% | 9 | — | 50.00% | 0 |
| 3d | Global | 50.42% | 59.84% | 240 | 100.00% | 59.84% | 3 |
| 3d | BTC | 33.33% | 48.48% | 3 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 49.05% (n=161169); BTC 48.59% (n=990).

Cells with n below 100 are not claimable: 15m BTC WITH (n=16), 1h BTC WITH (n=3), 4h BTC WITHOUT (n=80), 4h BTC WITH (n=1), 12h Global WITH (n=44), 12h BTC WITHOUT (n=23), 12h BTC WITH (n=0), 1d Global WITH (n=24), 1d BTC WITHOUT (n=9), 1d BTC WITH (n=0), 3d Global WITH (n=3), 3d BTC WITHOUT (n=3), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 49.70% of the time without the checklist (n=191538) and 50.01% with it (n=6373), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.31 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 15m (52.03% vs 49.37%, n=4449) and 4h (66.03% vs 51.98%, n=262) and hurts at 1h (41.11% vs 49.70%, n=1591).

### Why traders believe it

The story is the same as the upside tasuki, in reverse. Sellers are so eager they skip prices on the way down, and when buyers try to come back they cannot even fill the gap. It reads as sellers defending their ground and the downtrend staying healthy.

But the disagreement inside Bulkowski's own work is the more interesting fact. If the pattern's own author found it reversing more often than continuing, then the label on the pattern is doing more work than the data. Traders who learn the label — bearish continuation — and never read the test results will trade the opposite of what the tests showed.

### Three real examples

![A10 winner 1](v2-charts/A10/winner1.png)

*COMP, 15m, 12 May 2025, 13:45 UTC. checklist met (sustained prior trend; C[i-1] < C[i] < O[i-2] (body terms, already in old test; textbook states it in shadow/gap terms); Pattern low sits within the lowest third of the prior 365-day high-low range.; C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)). Price fell 3.17% over the next 4 bars.*
![A10 winner 2](v2-charts/A10/winner2.png)

*DCR, 15m, 14 Jan 2026, 21:15 UTC. checklist met (sustained prior trend; C[i-1] < C[i] < O[i-2] (body terms, already in old test; textbook states it in shadow/gap terms); Pattern low sits within the lowest third of the prior 365-day high-low range.; C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)). Price fell 3.28% over the next 4 bars.*
![A10 loser](v2-charts/A10/loser.png)

*BTC, 4h, 16 May 2024, 20:00 UTC. checklist failed (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)). Price rose 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 50.01% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 13 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Two disagreements are recorded for this pattern. First, Bulkowski's tests contradict his bearish-continuation label, finding a bullish reversal about 54% of the time. Second, the gap between the shadows of the first two candles is structurally impossible in crypto, so the tested version is the adapted form with no literal gap.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A11 — Homing Pigeon

![A11 schematic](v2-charts/A11/schematic.png)

The homing pigeon is two candles in a downtrend. First a tall black candle, then a smaller black candle whose body fits entirely inside the first candle's body. Sellers still win the second day, but with much less force. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bullish reversal: selling is losing steam.

Here again the textbook disagrees with its own tests. Bulkowski labels the homing pigeon a bullish reversal, but his tests found it acting as a bearish continuation about 56% of the time — the decline more often kept going. That disagreement is recorded here, not resolved.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–8 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (up) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — The first day is a tall black body; the second day is a small black body that fits inside the body of the prior day. Shadows are not mentioned in the rules, so some homing pigeons are not inside days at all. In WITH.
- **Factor** — Homing pigeon candles that appear within a third of the yearly low perform best. In WITH.
- **Factor** — Select tall candles for the best performance. In WITH, tested as the first candle being LONG (its body at least twice the median body of the prior 20 bars).
- **Factor** — Reversals from homing pigeons occur on the right of an inverted and ascending scallop. Could not be tested from candles alone — not in WITH.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bearish + small bearish body inside first body, second body <= 0.5x first) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 52.69% | 49.05% | 17100 | 53.35% | 49.05% | 7740 |
| 15m | Global | 52.95% | 49.26% | 14804 | 53.09% | 49.26% | 6647 |
| 15m | BTC | — | 50.38% | 0 | — | 50.38% | 0 |
| 1h | Global | 50.87% | 48.95% | 2003 | 55.02% | 48.95% | 936 |
| 1h | BTC | — | 50.63% | 0 | — | 50.63% | 0 |
| 4h | Global | 52.99% | 48.02% | 234 | 57.26% | 48.02% | 117 |
| 4h | BTC | — | 50.97% | 0 | — | 50.97% | 0 |
| 12h | Global | 52.94% | 46.74% | 34 | 45.45% | 46.74% | 22 |
| 12h | BTC | — | 50.20% | 0 | — | 50.20% | 0 |
| 1d | Global | 43.48% | 44.26% | 23 | 44.44% | 44.26% | 18 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | 0.00% | 40.16% | 2 | — | 40.16% | 0 |
| 3d | BTC | — | 51.52% | 0 | — | 51.52% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 53.58% (n=11494); BTC — (n=0).

Cells with n below 100 are not claimable: 15m BTC WITHOUT (n=0), 15m BTC WITH (n=0), 1h BTC WITHOUT (n=0), 1h BTC WITH (n=0), 4h BTC WITHOUT (n=0), 4h BTC WITH (n=0), 12h Global WITHOUT (n=34), 12h Global WITH (n=22), 12h BTC WITHOUT (n=0), 12h BTC WITH (n=0), 1d Global WITHOUT (n=23), 1d Global WITH (n=18), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=2), 3d Global WITH (n=0), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 52.69% of the time without the checklist (n=17100) and 53.35% with it (n=7740), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.66 percentage points — essentially nothing. The edge over the base rate is 4.30 percentage points — the best this pattern manages — but it is measured before any trading costs, and it comes from a pattern the textbook itself describes inconsistently. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 1h (55.02% vs 50.87%, n=936) and 4h (57.26% vs 52.99%, n=117); nowhere does it clearly hurt.

### Why traders believe it

The homing pigeon is a quiet pattern, and quiet patterns invite wishful reading. The second candle is small and contained, so it looks like the sellers are running out of energy. A trader who has been watching a decline wants to believe the selling is tiring, and the small second candle gives them permission.

But a smaller black candle is still a black candle. Sellers won the day, just by less. Losing force is not the same as losing control, and a market can grind down in small candles for a long time. The pattern needs the next candle to turn up before it means anything, which is why the textbook's confirmation matters more here than for most patterns.

### Three real examples

![A11 winner 1](v2-charts/A11/winner1.png)

*ATM, 15m, 26 Aug 2026, 08:45 UTC. checklist met (sustained prior trend; LONG(i-1) bearish; body(i) inside body(i-1) with B(i) <= 0.5x B(i-1); Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-1] >= 2x median body of prior 20 bars (LONG; the tall mother candle)). Price rose 2.84% over the next 4 bars.*
![A11 winner 2](v2-charts/A11/winner2.png)

*XTZ, 15m, 04 Nov 2026, 14:15 UTC. checklist met (sustained prior trend; LONG(i-1) bearish; body(i) inside body(i-1) with B(i) <= 0.5x B(i-1); Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-1] >= 2x median body of prior 20 bars (LONG; the tall mother candle)). Price rose 3.01% over the next 4 bars.*
![A11 loser](v2-charts/A11/loser.png)

*RAD, 4h, 03 Sep 2024, 16:00 UTC. checklist failed (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 2.96% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 53.35% against a base rate of 49.05%, an edge of +4.30 percentage points before any trading costs.
- Small samples are a problem beyond the pooled row: 18 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bullish-reversal label, finding a bearish continuation about 56% of the time. The disagreement is recorded, not resolved. The old test also had no confirmation requirement, which the textbook does require.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A12 — Two Crows

![A12 schematic](v2-charts/A12/schematic.png)

Two crows is three candles in an uptrend. First a tall white candle, then a small black candle gapping above it, then a larger black candle that opens inside the second candle's body and closes inside the first white candle's body. The textbook reading, from Thomas Bulkowski, is a bearish reversal: buyers fail twice in a row at the top. Bulkowski's own tests put the reversal rate at about 54% — barely better than a coin flip, in his words only about randomly — and he ranks the pattern 61st of 103.

The gap is the usual problem. In crypto, which trades around the clock, the second candle cannot truly gap above the first. The version tested here is adapted: the second candle's high rises above the first candle's high, without a literal gap between the bodies.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–9 (Bulkowski):
- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. The textbook sets no location requirement of this kind for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (down) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — The second (black) candle has a body that gaps above the prior candle's body. Could not be tested as a gap: gaps are structurally impossible in crypto, so the shape uses the adapted high-above-high leg instead — not in WITH as a separate condition.
- **Gate** — The last day is another black candle that opens inside the second body and closes inside the first white body. In WITH.
- **Factor** — Two crows candles that appear within a third of the yearly low perform best. In WITH.
- **Factor** — Select tall candles for the best performance. In WITH, tested as the pattern's range above the median range of the prior 20 bars.
- **Factor** — Trade the two crows in an upward retrace of the primary down trend. In WITH, tested as the 50-bar trend down while the 10-bar trend is up.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape in ADAPTED form (LONG bullish + small bearish with high above first high + bearish close inside first body) + 5-bar UP trend; gap leg adapted. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 50.53% | 50.95% | 68731 | 50.65% | 50.95% | 6424 |
| 15m | Global | 50.06% | 50.74% | 45155 | 49.05% | 50.74% | 4012 |
| 15m | BTC | 48.16% | 49.62% | 407 | 52.00% | 49.62% | 25 |
| 1h | Global | 50.23% | 51.05% | 16224 | 54.17% | 51.05% | 1547 |
| 1h | BTC | 50.45% | 49.37% | 111 | 60.00% | 49.37% | 5 |
| 4h | Global | 53.85% | 51.98% | 4871 | 51.97% | 51.98% | 533 |
| 4h | BTC | 61.11% | 49.03% | 36 | 50.00% | 49.03% | 2 |
| 12h | Global | 55.09% | 53.26% | 1494 | 56.07% | 53.26% | 173 |
| 12h | BTC | 83.33% | 49.80% | 6 | — | 49.80% | 0 |
| 1d | Global | 53.20% | 55.74% | 797 | 40.74% | 55.74% | 108 |
| 1d | BTC | 0.00% | 50.00% | 1 | — | 50.00% | 0 |
| 3d | Global | 58.42% | 59.84% | 190 | 58.82% | 59.84% | 51 |
| 3d | BTC | — | 48.48% | 0 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 50.92% (n=48018); BTC 48.31% (n=385).

Cells with n below 100 are not claimable: 15m BTC WITH (n=25), 1h BTC WITH (n=5), 4h BTC WITHOUT (n=36), 4h BTC WITH (n=2), 12h BTC WITHOUT (n=6), 12h BTC WITH (n=0), 1d BTC WITHOUT (n=1), 1d BTC WITH (n=0), 3d Global WITH (n=51), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 50.53% of the time without the checklist (n=68731) and 50.65% with it (n=6424), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.12 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 1h (54.17% vs 50.23%, n=1547) and hurts at 1d (40.74% vs 53.20%, n=108).

### Why traders believe it

Two crows tells a story of two failed attempts. Buyers push to a new high, a small black candle appears above the white one, and then a bigger black candle drags price back inside the first candle's body. The second failure feels decisive: the buyers tried, failed, tried again, failed worse.

The story is neat, but two failures at a top happen constantly in uptrends that keep going. Every new high involves sellers trying to push price back down, and often they succeed for a candle or two. The pattern needs the failures to mean the buyers are finished, rather than merely pausing, and nothing in the three candles says which it is.

### Three real examples

![A12 winner 1](v2-charts/A12/winner1.png)

*IMX, 15m, 15 May 2025, 00:30 UTC. checklist met (sustained prior trend; C[i] < C[i-1] and C[i] > O[i-2] (already in old test; the open-inside-second-body leg is vacuous in crypto); Pattern low sits within the lowest third of the prior 365-day high-low range.; max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1]); C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)). Price fell 2.73% over the next 4 bars.*
![A12 winner 2](v2-charts/A12/winner2.png)

*BONK, 15m, 06 Nov 2025, 13:45 UTC. checklist met (sustained prior trend; C[i] < C[i-1] and C[i] > O[i-2] (already in old test; the open-inside-second-body leg is vacuous in crypto); Pattern low sits within the lowest third of the prior 365-day high-low range.; max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1]); C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)). Price fell 2.40% over the next 4 bars.*
![A12 loser](v2-charts/A12/loser.png)

*BONK, 15m, 28 May 2024, 18:30 UTC. checklist failed (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)). Price rose 2.96% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 50.65% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 11 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The gap of the second black body above the prior body is structurally impossible in crypto, so the tested version uses the adapted high-above-high leg instead. The old test already used that adaptation.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A13 — Tower Bottom

![A13 schematic](v2-charts/A13/schematic.png)

The tower bottom is a slow bottom, built over several candles. First a tall black candle, then a cluster of small candles stalling near the low, then a tall white candle that rebuilds most of the first candle's drop. The textbook reading, from Steve Nison and Greg Morris, is a possible reversal: the decline grinds to a halt, the market rests at the low, and buyers gradually take over. Morris describes towers as many long days that slowly change colour.

There is no Bulkowski page for towers in the sources checked, so the description rests on Nison and Morris. And the textbook never says exactly how many small candles make a cluster, or exactly how far the final white candle must retrace the first black candle. Those numbers were left open, and the test had to choose its own.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Nison).
- **Factor** — The middle small bodies cluster near the low (old test: their closes lie within 0.3x the first candle's range of each other); the final candle is LONG and bullish. (set by Nison).
- **Gate** — The final white candle rebuilds a large part of the drop — it closes back near the first black candle's open (Nison/Morris summaries). (set by Nison).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

Some textbook conditions could not be tested at all in this data and are not in the WITH column:
- How far the final white candle must retrace the first black candle ('closes near the first open' / 'rebuilds a large part') — no numeric threshold stated in sources checked.
- The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bearish + three SMALL bodies with closes within 0.3x first range + LONG bullish) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation (final candle is the reversal leg); retracement of the first candle not tested.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 46.30% | 49.05% | 14051 | 47.40% | 49.05% | 9160 |
| 15m | Global | 45.48% | 49.26% | 9316 | 46.35% | 49.26% | 6106 |
| 15m | BTC | 48.72% | 50.38% | 39 | 54.17% | 50.38% | 24 |
| 1h | Global | 47.15% | 48.95% | 3268 | 48.63% | 48.95% | 2124 |
| 1h | BTC | 30.77% | 50.63% | 13 | 30.00% | 50.63% | 10 |
| 4h | Global | 54.50% | 48.02% | 967 | 55.26% | 48.02% | 608 |
| 4h | BTC | 50.00% | 50.97% | 8 | 33.33% | 50.97% | 6 |
| 12h | Global | 45.57% | 46.74% | 316 | 46.75% | 46.74% | 231 |
| 12h | BTC | 50.00% | 50.20% | 2 | 100.00% | 50.20% | 1 |
| 1d | Global | 31.65% | 44.26% | 139 | 36.25% | 44.26% | 80 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | 26.67% | 40.16% | 45 | 54.55% | 40.16% | 11 |
| 3d | BTC | — | 51.52% | 0 | — | 51.52% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 47.40% (n=9160); BTC 46.34% (n=41).

Cells with n below 100 are not claimable: 15m BTC WITHOUT (n=39), 15m BTC WITH (n=24), 1h BTC WITHOUT (n=13), 1h BTC WITH (n=10), 4h BTC WITHOUT (n=8), 4h BTC WITH (n=6), 12h BTC WITHOUT (n=2), 12h BTC WITH (n=1), 1d Global WITH (n=80), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=45), 3d Global WITH (n=11), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 46.30% of the time without the checklist (n=14051) and 47.40% with it (n=9160), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +1.10 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) there is no timeframe where the checklist changes the rate by 2 percentage points or more in either direction.

### Why traders believe it

A tower bottom feels different from a sharp reversal because it is slow. There is no single dramatic candle, just a stall and then a gradual rebuild. That slowness is the appeal: it looks like real buying, patient and sustained, rather than one frantic bounce. Traders read a slow bottom as a durable one.

The risk is that slowness also looks like a market that cannot decide. A cluster of small candles near a low can be a base forming, or it can be a market resting before the next leg down. The final white candle is the only part that shows buyers actually returning, and by the time it has closed, the rebuild has already happened.

### Three real examples

![A13 winner 1](v2-charts/A13/winner1.png)

*BONK, 1h, 14 Apr 2024, 04:00 UTC. checklist met (sustained prior trend; Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)). Price rose 3.01% over the next 4 bars.*
![A13 winner 2](v2-charts/A13/winner2.png)

*SEI, 4h, 04 Mar 2025, 16:00 UTC. checklist met (sustained prior trend; Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)). Price rose 2.97% over the next 4 bars.*
![A13 loser](v2-charts/A13/loser.png)

*XRP, 15m, 26 Aug 2026, 12:15 UTC. checklist failed (sustained prior trend). Price fell 3.05% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 47.40% against a base rate of 49.05% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 15 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The textbook states no exact number of middle candles and no numeric threshold for how far the final white candle must retrace the first black candle. The test used three small middle candles and did not test the retracement leg at all, so the WITH column does not include it.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A14 — Tower Top

![A14 schematic](v2-charts/A14/schematic.png)

The tower top is the mirror of the tower bottom: a slow top, built over several candles. First a tall white candle, then a cluster of small candles stalling near the high, then a tall black candle that erases most of the first candle's rise. The textbook reading, from Steve Nison and Greg Morris, is a possible reversal: the advance grinds to a halt, the market rests at the high, and sellers gradually take over.

There is no Bulkowski page for towers in the sources checked, so the description rests on Nison and Morris. And the textbook never says exactly how many small candles make a cluster, or exactly how far the final black candle must retrace the first white candle. Those numbers were left open, and the test had to choose its own.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Nison).
- **Factor** — The middle small bodies cluster near the high (old test: their closes lie within 0.3x the first candle's range of each other); the final candle is LONG and bearish. (set by Nison).
- **Gate** — The final black candle erases most of the first candle's rise — it closes back near the first white candle's open (Nison/Morris summaries). (set by Nison).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

Some textbook conditions could not be tested at all in this data and are not in the WITH column:
- How far the final black candle must retrace the first white candle ('closes near the first open' / 'erases most of the rise') — no numeric threshold stated in sources checked.
- The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bullish + three SMALL bodies with closes within 0.3x first range + LONG bearish) + 5-bar UP trend. No volume, no location, no 10-bar/magnitude, no further confirmation (final candle is the reversal leg); retracement of the first candle not tested.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 48.87% | 50.95% | 13869 | 49.71% | 50.95% | 9135 |
| 15m | Global | 47.97% | 50.74% | 9320 | 48.61% | 50.74% | 6081 |
| 15m | BTC | 54.55% | 49.62% | 33 | 38.89% | 49.62% | 18 |
| 1h | Global | 48.30% | 51.05% | 3093 | 50.24% | 51.05% | 2082 |
| 1h | BTC | 50.00% | 49.37% | 18 | 72.73% | 49.37% | 11 |
| 4h | Global | 53.53% | 51.98% | 893 | 53.44% | 51.98% | 582 |
| 4h | BTC | 80.00% | 49.03% | 5 | 100.00% | 49.03% | 1 |
| 12h | Global | 61.75% | 53.26% | 332 | 58.45% | 53.26% | 219 |
| 12h | BTC | 100.00% | 49.80% | 1 | 100.00% | 49.80% | 1 |
| 1d | Global | 57.14% | 55.74% | 182 | 59.54% | 55.74% | 131 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | 53.06% | 59.84% | 49 | 55.00% | 59.84% | 40 |
| 3d | BTC | — | 48.48% | 0 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 49.71% (n=9135); BTC 54.84% (n=31).

Cells with n below 100 are not claimable: 15m BTC WITHOUT (n=33), 15m BTC WITH (n=18), 1h BTC WITHOUT (n=18), 1h BTC WITH (n=11), 4h BTC WITHOUT (n=5), 4h BTC WITH (n=1), 12h BTC WITHOUT (n=1), 12h BTC WITH (n=1), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=49), 3d Global WITH (n=40), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 48.87% of the time without the checklist (n=13869) and 49.71% with it (n=9135), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.84 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes the picture is mixed: the checklist helps at 1d (59.54% vs 57.14%, n=131) but hurts at 12h (58.45% vs 61.75%, n=219).

### Why traders believe it

A tower top feels like a slow leak rather than a crash. The market climbs, stalls, drifts sideways in small candles, and then gives back the gain in one long black candle. Traders read the stall as distribution: the smart money quietly leaving while the price barely moves.

The risk is the same as at the bottom. A cluster of small candles near a high can be distribution, or it can be a market resting before the next leg up. Sideways drift after a rise is normal. The final black candle is the only part that shows sellers actually returning, and by the time it has closed, the damage has already happened.

### Three real examples

![A14 winner 1](v2-charts/A14/winner1.png)

*ATOM, 1h, 28 Aug 2024, 13:00 UTC. checklist met (sustained prior trend; Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)). Price fell 3.00% over the next 4 bars.*
![A14 winner 2](v2-charts/A14/winner2.png)

*ETC, 12h, 28 Oct 2025, 12:00 UTC. checklist met (sustained prior trend; Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)). Price fell 3.02% over the next 4 bars.*
![A14 loser](v2-charts/A14/loser.png)

*ARB, 4h, 12 Dec 2025, 12:00 UTC. checklist failed (sustained prior trend). Price rose 3.07% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 49.71% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 14 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The textbook states no exact number of middle candles and no numeric threshold for how far the final black candle must retrace the first white candle. The test used three small middle candles and did not test the retracement leg at all, so the WITH column does not include it.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A15 — Advance Block

![A15 schematic](v2-charts/A15/schematic.png)

The advance block is three rising white candles in an uptrend whose advance weakens as it goes. Each candle opens inside the previous candle's body, and the bodies shrink, or the upper shadows lengthen, on the last two candles. Buyers still push price higher each time, but they keep less and less of each push. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bearish reversal — Nison suggests it as a signal to close long positions.

Here the textbook disagrees with its own tests again. Bulkowski labels the advance block a bearish reversal, but his tests found it acting as a bullish continuation about 64% of the time. The disagreement is recorded here, not resolved. It is also one of the rarest patterns in this book, so the numbers below rest on very little data.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (down) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — Each candle opens within the body of the previous candle; the height of the shadows grows taller on the last two candles. In WITH.
- **Gate** — Bodies shrink and/or upper shadows lengthen. In WITH, tested as either one, not both: strictly decreasing bodies OR lengthening upper shadows.
- **Factor** — Select tall candles for the best performance. In WITH, tested as all three bodies LONG (each at least twice the median body of the prior 20 bars).

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (three bullish, each body >= 0.5x range, strictly decreasing bodies, each upper shadow >= 0.5x body) + 5-bar UP trend. Open-inside-prior-body leg NOT in the old test. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 57.60% | 50.95% | 125 | 55.56% | 50.95% | 9 |
| 15m | Global | 60.64% | 50.74% | 94 | 100.00% | 50.74% | 5 |
| 15m | BTC | 100.00% | 49.62% | 1 | — | 49.62% | 0 |
| 1h | Global | 47.83% | 51.05% | 23 | 0.00% | 51.05% | 4 |
| 1h | BTC | — | 49.37% | 0 | — | 49.37% | 0 |
| 4h | Global | 57.14% | 51.98% | 7 | — | 51.98% | 0 |
| 4h | BTC | — | 49.03% | 0 | — | 49.03% | 0 |
| 12h | Global | 0.00% | 53.26% | 1 | — | 53.26% | 0 |
| 12h | BTC | — | 49.80% | 0 | — | 49.80% | 0 |
| 1d | Global | — | 55.74% | 0 | — | 55.74% | 0 |
| 1d | BTC | — | 50.00% | 0 | — | 50.00% | 0 |
| 3d | Global | — | 59.84% | 0 | — | 59.84% | 0 |
| 3d | BTC | — | 48.48% | 0 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 60.24% (n=83); BTC — (n=0).

Cells with n below 100 are not claimable: Pooled Global WITH (n=9), 15m Global WITHOUT (n=94), 15m Global WITH (n=5), 15m BTC WITHOUT (n=1), 15m BTC WITH (n=0), 1h Global WITHOUT (n=23), 1h Global WITH (n=4), 1h BTC WITHOUT (n=0), 1h BTC WITH (n=0), 4h Global WITHOUT (n=7), 4h Global WITH (n=0), 4h BTC WITHOUT (n=0), 4h BTC WITH (n=0), 12h Global WITHOUT (n=1), 12h Global WITH (n=0), 12h BTC WITHOUT (n=0), 12h BTC WITH (n=0), 1d Global WITHOUT (n=0), 1d Global WITH (n=0), 1d BTC WITHOUT (n=0), 1d BTC WITH (n=0), 3d Global WITHOUT (n=0), 3d Global WITH (n=0), 3d BTC WITHOUT (n=0), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 57.60% of the time without the checklist (n=125) and 55.56% with it (n=9), against a base rate of 50.95% — how often that direction happened after any candle at all. That is a change of -2.04 percentage points from applying the checklist, but the WITH sample is only 9, below 100, so the WITH figure is not claimable and the change means nothing on its own. Across timeframes (counting only cells with n of 100 or more on both sides) there is no timeframe where the checklist changes the rate by 2 percentage points or more in either direction — no cell has 100 or more occurrences on both sides at all.

The textbook disagrees about which trend this pattern belongs in. The label and the main checklist read it as a bearish reversal after an uptrend; Bulkowski's trading notes also describe buying it as a retrace in a downtrend. Both readings were tested. The reversal reading (the WITH column) went down 55.56% of the time (n=9) against a base rate of 50.95% down, and the retrace reading went down 0.00% of the time (n=1) — neither arm has enough data to judge, so the disagreement is recorded here, not resolved.

### Why traders believe it

The advance block is a picture of effort fading. The first candle is strong, the second is weaker, the third barely advances at all, with long shadows showing how far price was pushed back. It looks like buyers running out of breath at the top of a climb.

The story is intuitive, and that is the danger. Weakening candles can mean the buyers are tired, but they can also mean the buyers are being careful — advancing in smaller steps after a long run, consolidating before the next push. A rally that slows down is not a rally that has reversed. The difference only shows up in the candles that come after, which the pattern itself cannot see.

### Three real examples

*No with-checklist winning example exists under the final checklist: no occurrence met every v2.1 checklist condition with a positive 4-bar outcome, so no winning chart is shown here.*

*No with-checklist winning example exists under the final checklist: no occurrence met every v2.1 checklist condition with a positive 4-bar outcome, so no winning chart is shown here.*
![A15 loser](v2-charts/A15/loser.png)

*SKL, 12h, 12 Oct 2024, 00:00 UTC. checklist failed (sustained prior trend; B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the advancing candles)). Price rose 3.91% over the next 4 bars.*

### Caveats

- The pooled WITH sample is only 9, below 100, so the WITH rate of 55.56% is not claimable — it could easily be noise.
- Small samples are a problem beyond the pooled row: 25 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bearish-reversal label, finding a bullish continuation about 64% of the time. The old test also required both shrinking bodies and long upper shadows, while the textbook requires either one or the other; the retest follows the textbook's either-or version.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A16 — Deliberation (Stalled)

![A16 schematic](v2-charts/A16/schematic.png)

Deliberation, also called the stalled pattern, is three white candles in an uptrend. The first two are tall-bodied, and the third is a small body that opens near the second candle's close. Each candle opens and closes higher than the last, so the rally continues — but the third candle barely advances. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bearish reversal: the rally is stalling.

Once more the textbook disagrees with its own tests. Bulkowski labels deliberation a bearish reversal, but his tests found it acting as a bullish continuation about 77% of the time. The disagreement is recorded here, not resolved. Unlike the advance block, this pattern is common, so the numbers below rest on plenty of data.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–8 (Bulkowski):
- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern high sits within 2% of the highest high of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (down) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Gate** — The first two candles are tall-bodied; the third has a small body that opens near the second day's close; each candle opens and closes higher than the previous one. Could not be tested as stated: no threshold is given for "opens near the second day's close", so this condition is not in WITH. The tall-bodies part is covered by the tall-candles condition below.
- **Factor** — Deliberation candles within a third of the yearly low perform best. In WITH.
- **Factor** — Select tall candles for the best performance. In WITH, tested as all three bodies LONG (each at least twice the median body of the prior 20 bars).
- **Factor** — Deliberations within a third of the yearly high act as continuations most often. Not in WITH — it points the opposite way (continuation up, against the tested down direction), so it is tested as the separate variant arm instead (see below).

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (two LONG bullish + SMALL bullish third with upper shadow >= body) + 5-bar UP trend. The 'each opens and closes higher' staircase and the 'third opens near second close' legs were NOT in the old test. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 54.64% | 50.95% | 47229 | 59.79% | 50.95% | 2579 |
| 15m | Global | 55.13% | 50.74% | 32174 | 59.96% | 50.74% | 1591 |
| 15m | BTC | 50.96% | 49.62% | 157 | 50.00% | 49.62% | 2 |
| 1h | Global | 53.59% | 51.05% | 10378 | 56.22% | 51.05% | 587 |
| 1h | BTC | 56.52% | 49.37% | 69 | — | 49.37% | 0 |
| 4h | Global | 53.81% | 51.98% | 3029 | 62.56% | 51.98% | 203 |
| 4h | BTC | 56.25% | 49.03% | 16 | — | 49.03% | 0 |
| 12h | Global | 53.91% | 53.26% | 998 | 61.34% | 53.26% | 119 |
| 12h | BTC | 40.00% | 49.80% | 5 | — | 49.80% | 0 |
| 1d | Global | 54.23% | 55.74% | 461 | 73.33% | 55.74% | 60 |
| 1d | BTC | 33.33% | 50.00% | 3 | — | 50.00% | 0 |
| 3d | Global | 47.09% | 59.84% | 189 | 73.68% | 59.84% | 19 |
| 3d | BTC | 0.00% | 48.48% | 2 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 54.94% (n=40082); BTC 50.44% (n=226).

Cells with n below 100 are not claimable: 15m BTC WITH (n=2), 1h BTC WITHOUT (n=69), 1h BTC WITH (n=0), 4h BTC WITHOUT (n=16), 4h BTC WITH (n=0), 12h BTC WITHOUT (n=5), 12h BTC WITH (n=0), 1d Global WITH (n=60), 1d BTC WITHOUT (n=3), 1d BTC WITH (n=0), 3d Global WITH (n=19), 3d BTC WITHOUT (n=2), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 54.64% of the time without the checklist (n=47229) and 59.79% with it (n=2579), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by +5.15 percentage points — the largest gain from a checklist in this slice of the book. The edge over the base rate is 8.84 percentage points, but it is measured before any trading costs, and the shape alone already wins 54.64%, so the shape does most of the work and the checklist adds the rest. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 15m (59.96% vs 55.13%, n=1591), 1h (56.22% vs 53.59%, n=587), 4h (62.56% vs 53.81%, n=203) and 12h (61.34% vs 53.91%, n=119); nowhere does it clearly hurt.

The textbook disagrees with itself about deliberation near the yearly high. The main checklist keeps the yearly-low tidbit — deliberations near the yearly low perform best — and tests the yearly-high tidbit separately as a continuation arm: deliberations at the yearly high were supposed to keep rising. They did not. The continuation arm went up only 37.11% of the time (n=97) against a base rate of 49.05% up — it went down 62.89% of the time, so deliberations at the yearly high still act as reversals, the tested direction, even at the high. The arm is thin (97 occurrences), but the direction is unambiguous.

### Why traders believe it

Deliberation looks like a runner slowing to a walk. Two strong candles, then a small one that barely moves. Traders read the small third candle as the moment the buyers lost their nerve, and the name — deliberation — suggests the market pausing to think.

But a pause to think is not a decision to turn around. Strong rallies routinely take a breath in the form of one small candle before continuing. The third candle is small because the buyers stopped pushing for one session, not necessarily because the sellers took over. A stall is a fact; a reversal is an interpretation.

### Three real examples

![A16 winner 1](v2-charts/A16/winner1.png)

*ATM, 15m, 09 Feb 2026, 09:45 UTC. checklist met (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the deliberation candles)). Price fell 3.07% over the next 4 bars.*
![A16 winner 2](v2-charts/A16/winner2.png)

*ATM, 15m, 29 Oct 2026, 11:30 UTC. checklist met (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the deliberation candles)). Price fell 2.80% over the next 4 bars.*
![A16 loser](v2-charts/A16/loser.png)

*INJ, 1h, 29 Jun 2025, 20:00 UTC. checklist failed (sustained prior trend; B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the deliberation candles)). Price rose 2.99% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 59.79% against a base rate of 50.95%, an edge of +8.84 percentage points before any trading costs.
- Small samples are a problem beyond the pooled row: 13 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bearish-reversal label, finding a bullish continuation about 77% of the time. The old test also missed the staircase leg — each candle opening and closing higher than the last, with the third opening near the second candle's close — which could not be tested as stated either, because no threshold is given for 'near the second close'.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A17 — Bearish Separating Lines

![A17 schematic](v2-charts/A17/schematic.png)

Bearish separating lines is two candles in a downtrend. First a tall white candle — a bounce against the trend — then a tall black candle that opens at the same price the white candle opened at. The bounce is immediately rejected, and the downtrend resumes. The textbook reading, from Thomas Bulkowski, is bearish continuation, with a tested rate of about 63%. It is a rare pattern, ranked 82nd of 103 for frequency.

The shared opening price is the whole pattern, and it is also the problem. In crypto, which trades around the clock, one candle's open is the last candle's close, so two candles sharing an opening price cannot happen in the textbook sense. The version tested here is adapted: a bullish candle followed by a bearish candle that closes below the first candle's open.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–7 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The next candle closes further in the expected direction (down) than the pattern's own close. The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation — not in WITH.
- **Factor** — The two candles share a common opening price. Could not be tested as stated: in crypto each candle opens where the last one closed, so the shared-open leg is dropped in the adapted shape — not in WITH.
- **Gate** — The first candle is a tall white candle in the downtrend; the second is a tall black candle. In WITH.
- **Factor** — Bearish separating lines candles that appear within a third of the yearly low perform best. In WITH.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape in ADAPTED form (bullish then bearish, second close below first open) + 5-bar DOWN trend; same-open leg dropped (strict version = first candle DOJI, reported separately). No volume, no location, no 10-bar/magnitude, no confirmation; 'tall' requirement for both candles not applied.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 48.44% | 50.95% | 990493 | 44.07% | 50.95% | 15801 |
| 15m | Global | 47.99% | 50.74% | 689481 | 43.88% | 50.74% | 11963 |
| 15m | BTC | 46.61% | 49.62% | 4810 | 50.00% | 49.62% | 30 |
| 1h | Global | 49.00% | 51.05% | 206463 | 46.83% | 51.05% | 2857 |
| 1h | BTC | 45.30% | 49.37% | 1148 | 40.00% | 49.37% | 10 |
| 4h | Global | 48.28% | 51.98% | 58413 | 34.75% | 51.98% | 754 |
| 4h | BTC | 45.45% | 49.03% | 308 | 50.00% | 49.03% | 2 |
| 12h | Global | 51.67% | 53.26% | 20878 | 43.14% | 53.26% | 153 |
| 12h | BTC | 44.35% | 49.80% | 124 | 0.00% | 49.80% | 1 |
| 1d | Global | 57.43% | 55.74% | 11064 | 62.00% | 55.74% | 50 |
| 1d | BTC | 46.77% | 50.00% | 62 | — | 50.00% | 0 |
| 3d | Global | 56.75% | 59.84% | 4194 | 75.00% | 59.84% | 24 |
| 3d | BTC | 47.37% | 48.48% | 19 | — | 48.48% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 45.00% (n=27673); BTC 44.31% (n=167).

Cells with n below 100 are not claimable: 15m BTC WITH (n=30), 1h BTC WITH (n=10), 4h BTC WITH (n=2), 12h BTC WITH (n=1), 1d Global WITH (n=50), 1d BTC WITHOUT (n=62), 1d BTC WITH (n=0), 3d Global WITH (n=24), 3d BTC WITHOUT (n=19), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 48.44% of the time without the checklist (n=990493) and 44.07% with it (n=15801), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist makes the rate worse by 4.37 percentage points. The checklist does not help this pattern; it filters out cases and leaves a worse set behind. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist hurts at 15m (43.88% vs 47.99%, n=11963), 1h (46.83% vs 49.00%, n=2857), 4h (34.75% vs 48.28%, n=754) and 12h (43.14% vs 51.67%, n=153); nowhere does it clearly help.

### Why traders believe it

Separating lines tell a story of a single failed rescue. Buyers step in with a strong white candle, and the very next candle opens where the rescue began and falls hard. It reads as the market saying the bounce was a mistake and correcting it at once.

The story works because the rejection is immediate. There is no slow fade, no ambiguity — one candle up, one candle down, the downtrend intact. But a single strong bounce followed by a single strong fall is also just volatility. Downtrends contain sharp up candles all the time, and sharp down candles after them prove very little on their own.

### Three real examples

![A17 winner 1](v2-charts/A17/winner1.png)

*STRK, 1h, 18 Oct 2026, 16:00 UTC. checklist met (sustained prior trend; B[i-1] LONG and C[i-1] > O[i-1]; B[i] LONG and C[i] < O[i]; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 2.99% over the next 4 bars.*
![A17 winner 2](v2-charts/A17/winner2.png)

*AR, 15m, 11 Jul 2025, 21:30 UTC. checklist met (sustained prior trend; B[i-1] LONG and C[i-1] > O[i-1]; B[i] LONG and C[i] < O[i]; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 2.50% over the next 4 bars.*
![A17 loser](v2-charts/A17/loser.png)

*NEAR, 15m, 25 Sep 2025, 12:15 UTC. checklist failed (B[i-1] LONG and C[i-1] > O[i-1]; B[i] LONG and C[i] < O[i]). Price rose 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 44.07% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 10 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The shared opening price is vacuous in crypto, since each candle opens where the last one closed. The tested version uses the adapted form, and the strict version — where the first candle is a doji — was reported separately rather than folded in silently.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A18 — Stick Sandwich

![A18 schematic](v2-charts/A18/schematic.png)

The stick sandwich is three candles after a decline. First a black candle, then a white candle, then a second black candle that closes at or near the first black candle's close. Sellers push twice to the same floor and fail to break it. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bullish reversal: the floor held twice, so buyers should take over.

Once more the textbook disagrees with its own tests. Bulkowski labels the stick sandwich a bullish reversal, but his tests found it acting as a bearish continuation about 62% of the time — the decline more often kept going after the floor was tested twice. That disagreement is recorded here, not resolved.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Conditions 1–6 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Gate** — The next candle closes further in the expected direction (up) than the pattern's own close. Tested separately — not in WITH.
- **Factor** — The first candle is black in a falling trend; the second is white and trades above the close of the prior day; the last candle is black and closes at or near the close of the first day. In WITH.
- **Factor** — Buy the stick sandwich as part of a downward retrace in an upward price trend. Not in WITH — it contradicts the downtrend reading above, so it is tested as the separate retrace variant arm instead (see below).

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (black, white, black with matching first/third closes) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 51.23% | 49.05% | 161935 | 51.89% | 49.05% | 95881 |
| 15m | Global | 51.47% | 49.26% | 113571 | 52.09% | 49.26% | 66054 |
| 15m | BTC | 53.91% | 50.38% | 627 | 53.08% | 50.38% | 341 |
| 1h | Global | 51.12% | 48.95% | 33763 | 52.09% | 48.95% | 20666 |
| 1h | BTC | 57.63% | 50.63% | 177 | 61.76% | 50.63% | 102 |
| 4h | Global | 50.13% | 48.02% | 9329 | 49.85% | 48.02% | 5745 |
| 4h | BTC | 54.55% | 50.97% | 55 | 61.76% | 50.97% | 34 |
| 12h | Global | 50.95% | 46.74% | 3040 | 53.32% | 46.74% | 1943 |
| 12h | BTC | 55.00% | 50.20% | 20 | 50.00% | 50.20% | 12 |
| 1d | Global | 43.78% | 44.26% | 1697 | 47.09% | 44.26% | 1170 |
| 1d | BTC | 81.82% | 50.00% | 11 | 66.67% | 50.00% | 6 |
| 3d | Global | 52.52% | 40.16% | 535 | 44.55% | 40.16% | 303 |
| 3d | BTC | 50.00% | 51.52% | 2 | 100.00% | 51.52% | 1 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 51.89% (n=95881); BTC 55.65% (n=496).

Cells with n below 100 are not claimable: 4h BTC WITHOUT (n=55), 4h BTC WITH (n=34), 12h BTC WITHOUT (n=20), 12h BTC WITH (n=12), 1d BTC WITHOUT (n=11), 1d BTC WITH (n=6), 3d BTC WITHOUT (n=2), 3d BTC WITH (n=1).

Pooled across all timeframes, the pattern pointed in its expected direction 51.23% of the time without the checklist (n=161935) and 51.89% with it (n=95881), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.66 percentage points — essentially nothing. The edge over the base rate is 2.84 percentage points — the best this pattern manages — but it is measured before any trading costs, and it comes from a pattern the textbook itself describes inconsistently. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 1h BTC (61.76% vs 57.63%, n=102), 12h (53.32% vs 50.95%, n=1943) and 1d (47.09% vs 43.78%, n=1170) and hurts at 3d (44.55% vs 52.52%, n=303).

The textbook disagrees about which trend this pattern belongs in. The label and the main checklist read it as a bullish reversal after a downtrend; Bulkowski's trading notes also describe buying it as part of a downward retrace in an upward trend. Both readings were tested. The reversal reading (the WITH column) went up 51.89% of the time (n=95881) against a base rate of 49.05% up, and the retrace reading went up 50.43% (n=38217). The reversal side wins, narrowly — the retrace reading works too, it is just not better.

### Why traders believe it

A floor that holds twice feels like a floor. The first black candle sets a low, the white candle bounces off it, and the second black candle comes back down to the same level and stops. Traders read repetition as confirmation: if sellers could not break it twice, they cannot break it.

The flaw is that a floor is only a floor until it breaks, and testing it twice is also weakening it. Each test uses up buyers who were willing to defend that level. The third test — the one that comes after the pattern — is the one that matters, and the pattern cannot show it. Two holds can be the prelude to a break as easily as to a bounce.

### Three real examples

![A18 winner 1](v2-charts/A18/winner1.png)

*FLOKI, 15m, 15 Nov 2026, 08:00 UTC. checklist met (sustained prior trend; Bearish, bullish, bearish with |C[i]-C[i-2]| <= 0.1x B[i-2]). Price rose 3.00% over the next 4 bars.*
![A18 winner 2](v2-charts/A18/winner2.png)

*BCH, 4h, 10 Mar 2024, 20:00 UTC. checklist met (sustained prior trend; Bearish, bullish, bearish with |C[i]-C[i-2]| <= 0.1x B[i-2]). Price rose 3.00% over the next 4 bars.*
![A18 loser](v2-charts/A18/loser.png)

*TIA, 1h, 21 Oct 2026, 20:00 UTC. checklist failed (sustained prior trend). Price fell 3.01% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 51.89% against a base rate of 49.05%, an edge of +2.84 percentage points before any trading costs.
- Small samples are a problem beyond the pooled row: 8 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bullish-reversal label, finding a bearish continuation about 62% of the time. The disagreement is recorded, not resolved. A trading note in the textbook also suggests buying the pattern as part of a downward retrace inside an upward trend, which is a different context from the decline tested here.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A19 — Rising Window

![A19 schematic](v2-charts/A19/schematic.png)

A rising window is a gap in an uptrend. Yesterday's high sits below today's low, leaving an empty window on the chart — a stretch of prices where no trading happened at all. Candle colour does not matter. The textbook reading, from Thomas Bulkowski and Steve Nison, is bullish continuation, and the window is read as support: as long as it stays open, the side that created it controls the market. Bulkowski's tests put the continuation rate at about 75%.

The gap is the whole pattern, and in crypto it cannot happen. Crypto trades around the clock, so one candle's low cannot sit above the last candle's high with nothing in between — the candles join up by construction. The version tested here is an adapted proxy: a long bullish candle closing above the prior high, standing in for a gap that never existed.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price rose over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Bulkowski).
- **Factor** — Strict gap: yesterday's high is below today's low, leaving a hole on the chart (Bulkowski). Candle colour is not important. (set by Bulkowski).
- **Gate** — The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's Rising Window example distinguishes them. (set by Bulkowski).
- **Factor** — The window acts as support: as long as it stays open the side that created it controls the market; price returning to the window should stop there. Bulkowski found support inside the gap only 20% of the time in a bull market and 16% in a bear market. (set by Bulkowski).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

Some textbook conditions could not be tested at all in this data and are not in the WITH column:
- Strict gap: yesterday's high below today's low (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.
- Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: ADAPTED PROXY shape only (bullish candle + LONG bullish close above prior high) + 5-bar UP trend. The strict gap was never tested (structural zero). No volume, no location, no 10-bar/magnitude, no confirmation; gap type and window-as-support retest not tested.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 44.74% | 49.05% | 756081 | 44.50% | 49.05% | 487922 |
| 15m | Global | 44.59% | 49.26% | 550780 | 44.31% | 49.26% | 358264 |
| 15m | BTC | 45.41% | 50.38% | 2938 | 43.79% | 50.38% | 1907 |
| 1h | Global | 44.90% | 48.95% | 146425 | 44.75% | 48.95% | 92805 |
| 1h | BTC | 46.60% | 50.63% | 839 | 44.20% | 50.63% | 509 |
| 4h | Global | 46.22% | 48.02% | 38685 | 46.83% | 48.02% | 24433 |
| 4h | BTC | 44.92% | 50.97% | 236 | 45.45% | 50.97% | 143 |
| 12h | Global | 46.46% | 46.74% | 12655 | 45.52% | 46.74% | 7872 |
| 12h | BTC | 56.41% | 50.20% | 78 | 62.79% | 50.20% | 43 |
| 1d | Global | 41.73% | 44.26% | 5608 | 39.54% | 44.26% | 3389 |
| 1d | BTC | 43.24% | 50.00% | 37 | 41.67% | 50.00% | 24 |
| 3d | Global | 41.49% | 40.16% | 1928 | 41.07% | 40.16% | 1159 |
| 3d | BTC | 81.82% | 51.52% | 11 | 85.71% | 51.52% | 7 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 44.50% (n=487922); BTC 44.36% (n=2633).

Cells with n below 100 are not claimable: 12h BTC WITHOUT (n=78), 12h BTC WITH (n=43), 1d BTC WITHOUT (n=37), 1d BTC WITH (n=24), 3d BTC WITHOUT (n=11), 3d BTC WITH (n=7).

Pooled across all timeframes, the pattern pointed in its expected direction 44.74% of the time without the checklist (n=756081) and 44.50% with it (n=487922), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only -0.24 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes the checklist hurts at 1d (39.54% vs 41.73%, n=3389); nowhere does it clearly help.

### Why traders believe it

A gap feels like urgency made visible. Buyers were so eager that they skipped a whole range of prices to get in. An unfilled gap feels like unfinished business — the market left prices behind and should not come back to them. That is why windows are read as support: the gap is the buyers' territory, and they should defend it.

The psychology survives the adaptation, but the evidence for it does not transfer. In a market that closes overnight, a gap means something happened while nobody could trade. In a market that never closes, there is no while-nobody-could-trade. The proxy keeps the shape of a strong rise and calls it a window, but the urgency the gap was supposed to prove was never there.

### Three real examples

![A19 winner 1](v2-charts/A19/winner1.png)

*DOGE, 15m, 09 Mar 2024, 15:30 UTC. checklist met (sustained prior trend). Price rose 3.00% over the next 4 bars.*
![A19 winner 2](v2-charts/A19/winner2.png)

*DOGE, 4h, 15 Jul 2024, 00:00 UTC. checklist met (sustained prior trend). Price rose 3.00% over the next 4 bars.*
![A19 loser](v2-charts/A19/loser.png)

*UNI, 1h, 04 Mar 2024, 12:00 UTC. checklist failed (sustained prior trend). Price fell 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 44.50% against a base rate of 49.05% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 6 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The strict gap — yesterday's high below today's low — is structurally impossible in 24/7 crypto, so the pattern as tested is an adapted proxy, not the textbook pattern. The gap type (breakaway, continuation, exhaustion, or common) was also not determined, and Bulkowski himself found the window acting as support only about 20% of the time in a bull market.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A20 — Falling Window

![A20 schematic](v2-charts/A20/schematic.png)

A falling window is the mirror of the rising window: a gap in a downtrend. Yesterday's low sits above today's high, leaving an empty window on the chart — a stretch of prices where no trading happened at all. Candle colour does not matter. The textbook reading, from Thomas Bulkowski and Steve Nison, is bearish continuation, and the window is read as resistance: as long as it stays open, the side that created it controls the market. Bulkowski's tests put the continuation rate at about 67%.

The gap is the whole pattern, and in crypto it cannot happen. Crypto trades around the clock, so one candle's high cannot sit below the last candle's low with nothing in between — the candles join up by construction. The version tested here is an adapted proxy: a long bearish candle closing below the prior low, standing in for a gap that never existed.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Bulkowski).
- **Factor** — Strict gap: the low of the first candle remains above the high of the next bar, leaving a hole on the chart (Bulkowski). Candle colour is not important. (set by Bulkowski).
- **Gate** — The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's window discussion distinguishes them. (set by Bulkowski).
- **Factor** — The window acts as resistance: as long as it stays open the side that created it controls the market; price returning to the window should stop there. Bulkowski found resistance inside the gap only 25% of the time in a bull market and 33% in a bear market. (set by Bulkowski).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

The textbook requires no further confirmation candle beyond the pattern itself — the last candle of the pattern is the confirmation.

Some textbook conditions could not be tested at all in this data and are not in the WITH column:
- Strict gap: first candle's low above the next bar's high (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.
- Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: ADAPTED PROXY shape only (bearish candle + LONG bearish close below prior low) + 5-bar DOWN trend. The strict gap was never tested (structural zero). No volume, no location, no 10-bar/magnitude, no confirmation; gap type and window-as-resistance retest not tested.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 45.73% | 50.95% | 804718 | 44.97% | 50.95% | 526950 |
| 15m | Global | 45.25% | 50.74% | 577778 | 44.69% | 50.74% | 382900 |
| 15m | BTC | 44.11% | 49.62% | 3219 | 43.26% | 49.62% | 2122 |
| 1h | Global | 46.68% | 51.05% | 160756 | 45.67% | 51.05% | 101390 |
| 1h | BTC | 46.65% | 49.37% | 866 | 45.72% | 49.37% | 538 |
| 4h | Global | 48.58% | 51.98% | 42590 | 47.62% | 51.98% | 27613 |
| 4h | BTC | 48.03% | 49.03% | 229 | 50.00% | 49.03% | 150 |
| 12h | Global | 44.24% | 53.26% | 15295 | 39.89% | 53.26% | 9667 |
| 12h | BTC | 45.45% | 49.80% | 77 | 44.44% | 49.80% | 54 |
| 1d | Global | 48.07% | 55.74% | 6686 | 47.39% | 55.74% | 4412 |
| 1d | BTC | 44.12% | 50.00% | 34 | 48.00% | 50.00% | 25 |
| 3d | Global | 50.22% | 59.84% | 1613 | 50.10% | 59.84% | 968 |
| 3d | BTC | 62.50% | 48.48% | 8 | 66.67% | 48.48% | 6 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 44.97% (n=526950); BTC 44.18% (n=2895).

Cells with n below 100 are not claimable: 12h BTC WITHOUT (n=77), 12h BTC WITH (n=54), 1d BTC WITHOUT (n=34), 1d BTC WITH (n=25), 3d BTC WITHOUT (n=8), 3d BTC WITH (n=6).

Pooled across all timeframes, the pattern pointed in its expected direction 45.73% of the time without the checklist (n=804718) and 44.97% with it (n=526950), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only -0.76 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes the checklist hurts at 12h (39.89% vs 44.24%, n=9667); nowhere does it clearly help.

### Why traders believe it

A falling window feels like panic made visible. Sellers were so eager that they skipped a whole range of prices to get out. An unfilled gap feels like a ceiling the market should not come back through. That is why windows are read as resistance: the gap is the sellers' territory, and they should defend it.

The psychology survives the adaptation, but the evidence for it does not transfer. In a market that closes overnight, a gap means something happened while nobody could trade. In a market that never closes, there is no while-nobody-could-trade. The proxy keeps the shape of a strong fall and calls it a window, but the urgency the gap was supposed to prove was never there.

### Three real examples

![A20 winner 1](v2-charts/A20/winner1.png)

*UNI, 12h, 19 Jan 2026, 00:00 UTC. checklist met (sustained prior trend). Price fell 3.00% over the next 4 bars.*
![A20 winner 2](v2-charts/A20/winner2.png)

*BONK, 15m, 03 Nov 2024, 01:45 UTC. checklist met (sustained prior trend). Price fell 3.00% over the next 4 bars.*
![A20 loser](v2-charts/A20/loser.png)

*STRK, 1h, 05 Oct 2024, 02:00 UTC. checklist failed (sustained prior trend). Price rose 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 44.97% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 6 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: The strict gap — the first candle's low above the next bar's high — is structurally impossible in 24/7 crypto, so the pattern as tested is an adapted proxy, not the textbook pattern. The gap type (breakaway, continuation, exhaustion, or common) was also not determined, and Bulkowski himself found the window acting as resistance only about 25% of the time in a bull market.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A21 — Bullish Doji Star

![A21 schematic](v2-charts/A21/schematic.png)

The bullish doji star is two candles after a decline. First a long black candle, then a doji whose body gaps below the first candle's body — the selloff stalls at the low, ending in a draw. The textbook reading, from Thomas Bulkowski and Steve Nison, is a bullish reversal: selling has stopped, and the next session should turn up. Nison calls the doji star an important reversal pattern, with confirmation during the next session.

The textbook disagrees with its own tests here too. Bulkowski labels the bullish doji star a bullish reversal, but his tests found it acting as a bearish continuation about 64% of the time. That disagreement is recorded here, not resolved. And the gap itself cannot happen in crypto, which trades around the clock, so the tested version is adapted: the doji extends below the prior candle's low, without a literal gap between the bodies.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

The WITH column below tests the shape plus every condition in the combined checklist that could be tested on candles up to the pattern's completion. The conditions below are the full combined checklist from both sources, grouped by who set them; each is labelled Gate or Factor as the contract labels it. The WITH test uses the full combined non-contradictory checklist: every condition marked "in WITH" below is applied together, and no contradictory condition is ANDed in.

Condition 1 (Nison):
- **Gate** — The next candle closes further in the expected direction (up) than the pattern's own close. Tested separately — not in WITH.

Conditions 2–8 (Bulkowski):
- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. In WITH.
- **Factor** — The completion candle's volume exceeds the median volume of the prior 20 bars. The textbook sets no volume requirement for this pattern — not in WITH.
- **Factor** — The pattern low sits within 2% of the lowest low of the previous 20 candles. The textbook sets no location requirement for this pattern — not in WITH.
- **Factor** — The doji's real body gaps below the first (long black) candle's real body; shadows may overlap — the gap is between bodies, not wicks. Could not be tested as a gap: gaps are structurally impossible in crypto, so the shape uses the adapted below-prior-low leg instead — not in WITH as a separate condition.
- **Factor** — The doji extends below the prior low. In WITH.
- **Factor** — Bullish doji star candles that appear within a third of the yearly low perform best. In WITH.
- **Factor** — Select tall candles for the best performance. In WITH, tested as the first candle being LONG (its body at least twice the median body of the prior 20 bars).

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape in ADAPTED form (LONG bearish + DOJI extending below prior low) + 5-bar DOWN trend; gap leg adapted. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved up over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 51.39% | 49.05% | 159689 | 51.79% | 49.05% | 61884 |
| 15m | Global | 51.85% | 49.26% | 113316 | 52.28% | 49.26% | 44368 |
| 15m | BTC | 50.38% | 50.38% | 532 | 47.76% | 50.38% | 134 |
| 1h | Global | 50.25% | 48.95% | 32596 | 50.29% | 48.95% | 12143 |
| 1h | BTC | 48.04% | 50.63% | 179 | 47.37% | 50.63% | 38 |
| 4h | Global | 51.62% | 48.02% | 8751 | 51.92% | 48.02% | 3507 |
| 4h | BTC | 37.78% | 50.97% | 45 | 22.22% | 50.97% | 9 |
| 12h | Global | 49.53% | 46.74% | 3063 | 52.87% | 46.74% | 1082 |
| 12h | BTC | 72.73% | 50.20% | 11 | 100.00% | 50.20% | 1 |
| 1d | Global | 41.42% | 44.26% | 1567 | 45.31% | 44.26% | 704 |
| 1d | BTC | 50.00% | 50.00% | 4 | 50.00% | 50.00% | 2 |
| 3d | Global | 63.13% | 40.16% | 396 | 45.00% | 40.16% | 80 |
| 3d | BTC | 50.00% | 51.52% | 2 | — | 51.52% | 0 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 52.38% (n=112183); BTC 50.00% (n=572).

Cells with n below 100 are not claimable: 1h BTC WITH (n=38), 4h BTC WITHOUT (n=45), 4h BTC WITH (n=9), 12h BTC WITHOUT (n=11), 12h BTC WITH (n=1), 1d BTC WITHOUT (n=4), 1d BTC WITH (n=2), 3d Global WITH (n=80), 3d BTC WITHOUT (n=2), 3d BTC WITH (n=0).

Pooled across all timeframes, the pattern pointed in its expected direction 51.39% of the time without the checklist (n=159689) and 51.79% with it (n=61884), against a base rate of 49.05% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only +0.40 percentage points — essentially nothing. The edge over the base rate is 2.74 percentage points — the best this pattern manages — but it is measured before any trading costs, and it comes from a pattern the textbook itself describes inconsistently. Across timeframes (counting only cells with n of 100 or more on both sides) the checklist helps at 12h (52.87% vs 49.53%, n=1082) and 1d (45.31% vs 41.42%, n=704); nowhere does it clearly hurt.

### Why traders believe it

A doji after a long black candle looks like the moment the selling stops. The sellers pushed hard, and then — nothing. A draw. Traders read the draw as exhaustion: the sellers have run out of things to sell, and the buyers only need to show up.

But a draw after a fall can also be a pause before more falling. Sellers stop for a session for many reasons — they are waiting, they are regrouping, the market is quiet. The doji shows that selling stopped for one candle. It does not show that buying started. That is why Nison insists on confirmation in the next session, and why the pattern without it is only half a signal.

### Three real examples

![A21 winner 1](v2-charts/A21/winner1.png)

*1INCH, 15m, 11 Mar 2025, 00:45 UTC. checklist met (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-1] >= 2x median body of prior 20 bars (LONG; the tall black first candle)). Price rose 3.02% over the next 4 bars.*
![A21 winner 2](v2-charts/A21/winner2.png)

*1INCH, 15m, 23 Jun 2025, 16:30 UTC. checklist met (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.; B[i-1] >= 2x median body of prior 20 bars (LONG; the tall black first candle)). Price rose 2.95% over the next 4 bars.*
![A21 loser](v2-charts/A21/loser.png)

*ADA, 4h, 24 Jun 2024, 00:00 UTC. checklist failed (sustained prior trend; Pattern low sits within the lowest third of the prior 365-day high-low range.). Price fell 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 51.79% against a base rate of 49.05%, an edge of +2.74 percentage points before any trading costs.
- Small samples are a problem beyond the pooled row: 10 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bullish-reversal label, finding a bearish continuation about 64% of the time. The doji body gapping below the prior body is also structurally impossible in crypto, so the tested version uses the adapted below-prior-low leg instead.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## A22 — Thrusting Pattern

![A22 schematic](v2-charts/A22/schematic.png)

The thrusting pattern is two candles in a downtrend. First a long black candle, then a white candle that opens below the prior low and closes inside the black candle's body — but below its midpoint. The bounce dies in the lower half of the prior candle. The textbook reading, from Thomas Bulkowski and Steve Nison, is bearish continuation: the buyers were too weak to reclaim even half the loss, so the downtrend resumes. Nison calls thrusting the strongest of the on-neck, in-neck and thrusting family — but still not a close above the middle of the black body.

The textbook disagrees with its own tests once more. Bulkowski labels thrusting a bearish continuation, but his tests found it acting as a bullish reversal about 57% of the time. That disagreement is recorded here, not resolved. And the gap-open leg cannot happen in crypto, which trades around the clock, so the tested version drops it.

Tested on 200 coins with 1,000 days of candles, the question for this chapter is simple: does the shape, on its own, tell you anything about the next 4 candles — and does it tell you more once the textbook's own conditions are applied?

### The checklist

- **Gate** — A real prior trend: price fell over both the last 5 candles and the last 10 candles, and the 10-candle move was at least half the typical 10-candle move for that coin and timeframe. (set by Bulkowski).
- **Gate** — The next candle closes further in the expected direction (down) than the pattern's own close. (set by Bulkowski).
- **Factor** — The white candle opens below the prior low (gap-open leg) and closes near but below the midpoint of the black candle's body (Bulkowski). (set by Bulkowski).
- **Factor** — The white candle closes inside the black body but below its midpoint (old test: C[i-1] < C[i] < midpoint of the first body). If it closed above the midpoint it would be a piercing pattern, not thrusting. (set by Nison).

The textbook sets no volume requirement for this pattern, so volume is not part of the checklist.

Some textbook conditions could not be tested at all in this data and are not in the WITH column:
- White candle opens below the prior low (Bulkowski/Nison gap-open leg) — structurally impossible in crypto; the old test dropped it.

One more honesty note: where the textbook asks for a confirmation candle after the pattern, that candle was tested separately. The WITH column below covers the checklist up to the pattern's completion; it does not include the confirmation candle.

The earlier shape-only test did not meet these conditions. It tested the shape plus a simple 5-bar trend check only — no volume check, no confirmation candle, no check of where the pattern sat. The retest below applies the full checklist above (the WITH column) and compares it with the shape alone (the WITHOUT column). For this pattern the old test met the following: shape (LONG bearish + bullish close inside first body below its midpoint) + 5-bar DOWN trend; gap-open leg dropped. No volume, no location, no 10-bar/magnitude, no confirmation.

### Without vs with the checklist

Win means the price moved down over the next 4 candles, in the pattern's expected direction. Base% is how often that direction happened after any candle at all, with no pattern present. WITH means the shape plus every applicable checklist item above; WITHOUT means the shape alone.

| Timeframe | Scope | WITHOUT Win% | WITHOUT base% | WITHOUT n | WITH Win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|---|
| Pooled | Global | 49.15% | 50.95% | 521745 | 48.30% | 50.95% | 381489 |
| 15m | Global | 48.81% | 50.74% | 354390 | 48.13% | 50.74% | 259280 |
| 15m | BTC | 48.88% | 49.62% | 2578 | 47.11% | 49.62% | 1923 |
| 1h | Global | 49.36% | 51.05% | 115794 | 48.10% | 51.05% | 84509 |
| 1h | BTC | 49.37% | 49.37% | 717 | 47.93% | 49.37% | 507 |
| 4h | Global | 49.71% | 51.98% | 32989 | 48.60% | 51.98% | 23795 |
| 4h | BTC | 52.40% | 49.03% | 208 | 48.20% | 49.03% | 139 |
| 12h | Global | 49.86% | 53.26% | 11806 | 48.90% | 53.26% | 8928 |
| 12h | BTC | 57.81% | 49.80% | 64 | 60.00% | 49.80% | 45 |
| 1d | Global | 60.45% | 55.74% | 5163 | 58.92% | 55.74% | 3931 |
| 1d | BTC | 48.28% | 50.00% | 29 | 47.62% | 50.00% | 21 |
| 3d | Global | 55.77% | 59.84% | 1603 | 55.83% | 59.84% | 1046 |
| 3d | BTC | 37.50% | 48.48% | 8 | 40.00% | 48.48% | 5 |

Pooled WITH-GATES (only the items labelled Gate, without the Factor items): global 48.30% (n=381489); BTC 47.54% (n=2640).

Cells with n below 100 are not claimable: 12h BTC WITHOUT (n=64), 12h BTC WITH (n=45), 1d BTC WITHOUT (n=29), 1d BTC WITH (n=21), 3d BTC WITHOUT (n=8), 3d BTC WITH (n=5).

Pooled across all timeframes, the pattern pointed in its expected direction 49.15% of the time without the checklist (n=521745) and 48.30% with it (n=381489), against a base rate of 50.95% — how often that direction happened after any candle at all. Applying the checklist changes the rate by only -0.85 percentage points — essentially nothing. The checklist does not rescue the pattern. With the checklist applied the pattern still does no better than the base rate, so there is no edge here to trade on. Across timeframes (counting only cells with n of 100 or more on both sides) there is no timeframe where the checklist changes the rate by 2 percentage points or more in either direction.

### Why traders believe it

Thrusting is a story about a weak bounce. Buyers try, and they get somewhere — the white candle closes inside the black body — but not far enough. Halfway is the line, and they could not cross it. Traders read that as proof the sellers are still in charge: the buyers had their chance and managed only a partial recovery.

The line at the midpoint is arbitrary, but it feels meaningful. A bounce that reclaims more than half the loss looks like a real recovery; a bounce that reclaims less looks like a dead cat. The trouble is that the difference between 49% and 51% of a candle is noise, and the market does not know where the textbook drew its line. A weak bounce can precede a strong recovery just as easily as a further fall.

### Three real examples

![A22 winner 1](v2-charts/A22/winner1.png)

*LTC, 1h, 17 Mar 2025, 21:00 UTC. checklist met (sustained prior trend; C[i-1] < C[i] < midpoint of first candle's body). Price fell 3.00% over the next 4 bars.*
![A22 winner 2](v2-charts/A22/winner2.png)

*DOGE, 15m, 13 Nov 2025, 17:15 UTC. checklist met (sustained prior trend; C[i-1] < C[i] < midpoint of first candle's body). Price fell 3.00% over the next 4 bars.*
![A22 loser](v2-charts/A22/loser.png)

*BTC, 4h, 16 May 2024, 20:00 UTC. checklist failed (sustained prior trend). Price rose 3.00% over the next 4 bars.*

### Caveats

- With the checklist applied the pattern wins 48.30% against a base rate of 50.95% — it does not beat doing nothing.
- Small samples are a problem beyond the pooled row: 6 cells in the table have n below 100, including the longer timeframes, so the per-timeframe numbers there prove nothing on their own.
- The pooled row double-counts: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled number is a summary across resolutions, not six independent pieces of evidence.
- Definition note: Bulkowski's tests contradict his bearish-continuation label, finding a bullish reversal about 57% of the time. The white candle opening below the prior low is also structurally impossible in crypto, so the tested version drops the gap-open leg. Nison adds a qualifier — the pattern reads as bullish in a rising market, or if it occurs twice within several days — which the test does not apply.
- Some textbook conditions could not be tested in this data at all (see the checklist section), so the WITH column is the checklist as far as it could be applied — not the textbook in full.
- A single chart proves nothing. The three examples above were chosen because they show the pattern working and failing; they are illustrations, not evidence. The table is the evidence.

---

## C01 — Breakaway (bullish)

![C01 schematic](v2-charts/C01/schematic.png)

Five candles in a downtrend: a tall black candle, a second black candle gapping down, two more candles pressing lower, then a tall white candle closing back inside the gap between the first two bodies. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Gate** (Nison): Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Factor** (Bulkowski): Candles 3 and 4: day 3 any colour with a lower close, day 4 black with a lower close (Bulkowski); contract has i-2 SMALL bearish and i-1 bullish, which differs from Bulkowski's day-4-black — see notes.
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Textbook gap down between candles 1 and 2 (O[i-3] < L[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape. Fifth-candle recovery depth ('closes within the gap') — qualitative in textbook; contract midpoint is an operationalisation, not a textbook threshold.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar downtrend only. Met L1's direction (5-bar) but not its 10-bar/magnitude parts; no volume, no location, no confirmation. Gap leg adapted, not textbook. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 45.83 | 49.05 | 4449 | — | 49.05 | 0 |
| II — 15m — all coins | 44.54 | 49.26 | 2975 | — | 49.26 | 0 |
| II — 15m — BTC only | 42.86 | 50.38 | 21 | — | 50.38 | 0 |
| III — 1h — all coins | 50.05 | 48.95 | 1033 | — | 48.95 | 0 |
| III — 1h — BTC only | 40.00 | 50.63 | 5 | — | 50.63 | 0 |
| IV — 4h — all coins | 51.19 | 48.02 | 252 | — | 48.02 | 0 |
| IV — 4h — BTC only | 0.00 | 50.97 | 1 | — | 50.97 | 0 |
| V — 12h — all coins | 32.00 | 46.74 | 150 | — | 46.74 | 0 |
| V — 12h — BTC only | 100.00 | 50.20 | 1 | — | 50.20 | 0 |
| VI — 1d — all coins | 50.00 | 44.26 | 34 | — | 44.26 | 0 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 60.00 | 40.16 | 5 | — | 40.16 | 0 |
| VII — 3d — BTC only | — | 51.52 | 0 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: pooled (n=0); 15m all coins (n=0); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, there is no WITH data at all (WITH n=0), so the checklist cannot be judged from this test: not a single case in 1,000 days of data met the full checklist. WITHOUT the checklist, the pattern won 45.83% of the time against a base of 49.05% (n=4449), which is below the base rate. Nothing here supports using the pattern, with or without its checklist.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

No with-checklist winning example exists in 1,000 days of data, so no winner chart could be shown — only the loser below.

![C01 loser](v2-charts/C01/loser.png)

Loser — UNI, 1h, 2024-07-23 01:00 UTC. Failed condition(s): L1 (prior trend), C01-S3 (Candles 3 and 4: day 3 any colour with a lower close, day 4 black with a lower close…). Price moved -2.96% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: the WITH column is empty (n=0) — the full checklist never occurred in 1,000 days of data — and WITHOUT the checklist the pattern won 45.83% against a base of 49.05%.
- Small numbers: with zero WITH cases, no claim about the checklist can be made at all.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C02 — Breakaway (bearish)

![C02 schematic](v2-charts/C02/schematic.png)

Five candles in an uptrend: a tall white candle, a second white candle gapping up, two more candles pressing higher, then a tall black candle closing back inside the gap between the first two bodies. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Gate** (Nison): Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).
- **Factor** (Bulkowski): Days 3 and 4 both white with higher closes (Bulkowski bearish example: 'Days 3 and 4 are white candles, both of which have higher closes'); contract has i-2 SMALL bullish and i-1 bearish, which differs from Bulkowski's day-4-white.
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Textbook gap up between candles 1 and 2 (O[i-3] > H[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape. Fifth-candle recovery depth — qualitative in textbook; contract midpoint is an operationalisation.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar uptrend only. Met L1's direction (5-bar) but not its 10-bar/magnitude parts; no volume, no location, no confirmation. Gap leg adapted, not textbook. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 49.10 | 50.95 | 4291 | — | 50.95 | 0 |
| II — 15m — all coins | 49.57 | 50.74 | 2802 | — | 50.74 | 0 |
| II — 15m — BTC only | 38.10 | 49.62 | 21 | — | 49.62 | 0 |
| III — 1h — all coins | 51.61 | 51.05 | 930 | — | 51.05 | 0 |
| III — 1h — BTC only | 57.14 | 49.37 | 7 | — | 49.37 | 0 |
| IV — 4h — all coins | 41.41 | 51.98 | 326 | — | 51.98 | 0 |
| IV — 4h — BTC only | 0.00 | 49.03 | 2 | — | 49.03 | 0 |
| V — 12h — all coins | 38.04 | 53.26 | 163 | — | 53.26 | 0 |
| V — 12h — BTC only | 100.00 | 49.80 | 1 | — | 49.80 | 0 |
| VI — 1d — all coins | 61.11 | 55.74 | 54 | — | 55.74 | 0 |
| VI — 1d — BTC only | 100.00 | 50.00 | 1 | — | 50.00 | 0 |
| VII — 3d — all coins | 50.00 | 59.84 | 16 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: pooled (n=0); 15m all coins (n=0); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, there is no WITH data at all (WITH n=0), so the checklist cannot be judged from this test: not a single case in 1,000 days of data met the full checklist. WITHOUT the checklist, the pattern won 49.10% of the time against a base of 50.95% (n=4291), which is below the base rate. Nothing here supports using the pattern, with or without its checklist.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

No with-checklist winning example exists in 1,000 days of data, so no winner chart could be shown — only the loser below.

![C02 loser](v2-charts/C02/loser.png)

Loser — AAVE, 1h, 2025-05-03 16:00 UTC. Failed condition(s): L1 (prior trend), C02-S2 (Days 3 and 4 both white with higher closes…). Price moved +2.97% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: the WITH column is empty (n=0) — the full checklist never occurred in 1,000 days of data — and WITHOUT the checklist the pattern won 49.10% against a base of 50.95%.
- Small numbers: with zero WITH cases, no claim about the checklist can be made at all.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C03 — Ladder Top

![C03 schematic](v2-charts/C03/schematic.png)

Five candles in an uptrend: three tall white candles with higher closes, a fourth white candle with a long lower shadow (hammer-like), then a long black candle that opens below the fourth body and closes lower. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Factor** (Bulkowski): Volume of the completion candle must exceed the median volume of the prior 20 bars.
- **Gate** (Nison): Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).
- **Gate** (Nison): Each of the first three candles opens inside the prior real body or near it, so the rise is a staircase, not three distant gaps (therighttrader.com summary of Nison/Bulkowski).
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Fifth-candle gap open above/below the prior body — structurally impossible in 24/7 crypto (open == prior close).

Our earlier shape-only test did not meet these conditions. Shape + 5-bar uptrend only. Met L1's direction (5-bar) but not 10-bar/magnitude; no volume, no location, no confirmation. Fourth-candle shadow and fifth-candle gap legs not in old test. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 51.24 | 50.95 | 7053 | 50.12 | 50.95 | 4433 |
| II — 15m — all coins | 51.24 | 50.74 | 5199 | 51.15 | 50.74 | 3537 |
| II — 15m — BTC only | 33.33 | 49.62 | 18 | 37.50 | 49.62 | 16 |
| III — 1h — all coins | 48.84 | 51.05 | 1298 | 45.85 | 51.05 | 735 |
| III — 1h — BTC only | 50.00 | 49.37 | 6 | 40.00 | 49.37 | 5 |
| IV — 4h — all coins | 57.80 | 51.98 | 327 | 47.79 | 51.98 | 113 |
| IV — 4h — BTC only | 33.33 | 49.03 | 3 | 33.33 | 49.03 | 3 |
| V — 12h — all coins | 54.42 | 53.26 | 147 | 41.67 | 53.26 | 36 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | 56.36 | 55.74 | 55 | 50.00 | 55.74 | 8 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 59.26 | 59.84 | 27 | 75.00 | 59.84 | 4 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=16); 1h BTC only (n=5); 4h BTC only (n=3); 12h all coins (n=36); 12h BTC only (n=0); 1d all coins (n=8); 1d BTC only (n=0); 3d all coins (n=4); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 50.12% against a base of 50.95% (n=4433), which is -1.12 percentage points worse than WITHOUT (51.24%) and -0.83 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 15m (-0.09 percentage points, n=3537), and the weakest is at 4h (-10.01 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C03 winner1](v2-charts/C03/winner1.png)

Winner 1 — FLOKI, 15m, 2026-04-19 14:30 UTC. Checklist met: L1 (prior trend), L2 (volume above the 20-bar median), L3 (location near the recent low or high). Price moved -3.02% over the next 4 bars, in the pattern's expected direction (down).

![C03 winner2](v2-charts/C03/winner2.png)

Winner 2 — SEI, 1h, 2025-07-29 09:00 UTC. Checklist met: L1 (prior trend), L2 (volume above the 20-bar median), L3 (location near the recent low or high). Price moved -2.92% over the next 4 bars, in the pattern's expected direction (down).

![C03 loser](v2-charts/C03/loser.png)

Loser — FET, 12h, 2025-11-08 12:00 UTC. Failed condition(s): L3 (location near the recent low or high). Price moved +2.96% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 50.12% (n=4433) against a base of 50.95%, versus 51.24% WITHOUT — a change of -1.12 percentage points.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook ladder has a fourth candle with an upper shadow and a fifth candle that gaps open; the shape tested here has a small fourth candle and a long fifth candle with no gap leg.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C04 — Unique Three River Bottom

![C04 schematic](v2-charts/C04/schematic.png)

Three candles in a downtrend: a long black candle, a second black candle whose body sits inside the first body (harami) but whose lower shadow makes a new low, then a short white candle that stays below the second candle's close. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C04-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C04-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C04-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C04-C5]: Second candle's body rests inside the first candle's body (harami), but its lower shadow goes below the first day's low (Bulkowski). Contract does not require the harami-body leg.
- **Not tested** (Bulkowski) [C04-C6]: Third candle is a short white candle that REMAINS BELOW the body/close of the second candle (Bulkowski: 'remains below the body of the prior candle'; Nison via therighttrader.com: 'does not close above the close of candle two'). Contract requires C[i] > C[i-1] — the OPPOSITE. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it. See the discrepancy note below.
- **Factor** (Bulkowski) [C04-C8]: Unique three-river bottom candles within a third of the yearly low act as continuations most often (Bulkowski, Encyclopedia of Candlestick Charts, p.867).
- **Factor** (Bulkowski) [C04-C9]: Select tall candles for the best performance (Bulkowski, p.864).
- **Factor** (Bulkowski) [C04-C10]: Trade a downward breakout from the candle in a downward primary trend (Bulkowski, p.866).

**Nison's conditions:**

- **Gate** (Nison) [C04-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Factor** (Nison) [C04-C7]: Third candle's low stays above the low of candle 2 — the new bottom is not retested (patternswizard.com strict rule, summarising Nison/Bulkowski). Contract's L[i] >= L[i-1] leg is the same content.

Discrepancy between the contract and the textbook: C04-C6: DIRECT CONTRADICTION between contract and textbook: contract C04 requires the third candle to close ABOVE the second candle's close; Bulkowski and Nison require it to stay BELOW.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 50.63 | 49.05 | 31333 | 50.45 | 49.05 | 561 |
| II — 15m — all coins | 50.77 | 49.26 | 19658 | 50.24 | 49.26 | 418 |
| II — 15m — BTC only | 47.14 | 50.38 | 140 | — | 50.38 | 0 |
| III — 1h — all coins | 50.40 | 48.95 | 7580 | 50.46 | 48.95 | 109 |
| III — 1h — BTC only | 47.92 | 50.63 | 48 | — | 50.63 | 0 |
| IV — 4h — all coins | 51.86 | 48.02 | 2389 | 57.69 | 48.02 | 26 |
| IV — 4h — BTC only | 42.11 | 50.97 | 19 | — | 50.97 | 0 |
| V — 12h — all coins | 47.87 | 46.74 | 988 | 33.33 | 46.74 | 6 |
| V — 12h — BTC only | 25.00 | 50.20 | 4 | — | 50.20 | 0 |
| VI — 1d — all coins | 42.93 | 44.26 | 566 | 50.00 | 44.26 | 2 |
| VI — 1d — BTC only | 20.00 | 50.00 | 5 | — | 50.00 | 0 |
| VII — 3d — all coins | 71.71 | 40.16 | 152 | — | 40.16 | 0 |
| VII — 3d — BTC only | 0.00 | 51.52 | 1 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=0); 1h BTC only (n=0); 4h all coins (n=26); 4h BTC only (n=0); 12h all coins (n=6); 12h BTC only (n=0); 1d all coins (n=2); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 50.45% against a base of 49.05% (n=561), which is -0.18 percentage points worse than WITHOUT (50.63%) and +1.40 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+0.06 percentage points, n=109), and the weakest is at 15m (-0.53 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C04 winner1](v2-charts/C04/winner1.png)

Winner 1 — EDU, 1h, 2025-11-21 10:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C04-S1 (Body(i-1) inside body(i-2) and L[i-1] < L[i-2] (second candle's body rests inside the…), C04-S3 (L[i] >= L[i-1] (third candle's low stays above the low of candle 2; the new bottom is…), C04-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C04-S5 (B[i-2] >= 2x median body of prior 20 bars (LONG; the tall black first candle)), C04-S6 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved +2.97% over the next 4 bars, in the pattern's expected direction (up).

![C04 winner2](v2-charts/C04/winner2.png)

Winner 2 — IMX, 15m, 2025-07-17 20:15 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C04-S1 (Body(i-1) inside body(i-2) and L[i-1] < L[i-2] (second candle's body rests inside the…), C04-S3 (L[i] >= L[i-1] (third candle's low stays above the low of candle 2; the new bottom is…), C04-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C04-S5 (B[i-2] >= 2x median body of prior 20 bars (LONG; the tall black first candle)), C04-S6 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved +2.97% over the next 4 bars, in the pattern's expected direction (up).

![C04 loser](v2-charts/C04/loser.png)

Loser — ETH, 4h, 2024-04-15 20:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C04-S1 (Body(i-1) inside body(i-2) and L[i-1] < L[i-2] (second candle's body rests inside the…), C04-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 50.45% (n=561) against a base of 49.05%, versus 50.63% WITHOUT — a change of -0.18 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook third candle must stay below the second candle's close, but the shape tested here has it closing above the second close — so the tested pattern is not the textbook pattern on its third candle. The contract also lacks the textbook harami-body leg for the second candle.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C05 — Three Stars in the South

![C05 schematic](v2-charts/C05/schematic.png)

Three black candles in a downtrend that shrink: a tall black candle with a long lower shadow, a smaller black candle with a higher low, then a small black marubozu contained inside the second candle's range. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Gate** (Nison): Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Gate** (Bulkowski): First candle is a tall black candle with a long lower shadow and no upper shadow (Bulkowski identification guidelines; Leavitt Brothers summary of Nison). Contract requires only LONG(i-2) bearish — no shadow legs.
- **Gate** (Bulkowski): Third candle is a small black marubozu (open is the high, close is the low) lying within the second day's trading range (Bulkowski; Leavitt Brothers). Contract requires only SMALL(i) bearish inside the second range — no marubozu (no-shadow) leg.
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor — confirmation, after completion** (Nison): Leavitt Brothers summary of Nison: 'As long as the low of the first candle is held, and a white candle on volume can form soon after, a reversal may be in the works' — a white candle on volume AFTER the pattern is part of the reversal read. This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar downtrend only. Met L1 direction (5-bar) but not 10-bar/magnitude; no volume, no location, no confirmation. First-candle shadow legs and third-candle marubozu leg not in old test. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 54.21 | 49.05 | 9598 | — | 49.05 | 0 |
| II — 15m — all coins | 54.31 | 49.26 | 5688 | — | 49.26 | 0 |
| II — 15m — BTC only | 69.05 | 50.38 | 42 | — | 50.38 | 0 |
| III — 1h — all coins | 53.01 | 48.95 | 2526 | — | 48.95 | 0 |
| III — 1h — BTC only | 50.00 | 50.63 | 26 | — | 50.63 | 0 |
| IV — 4h — all coins | 54.01 | 48.02 | 872 | — | 48.02 | 0 |
| IV — 4h — BTC only | 66.67 | 50.97 | 6 | — | 50.97 | 0 |
| V — 12h — all coins | 61.61 | 46.74 | 323 | — | 46.74 | 0 |
| V — 12h — BTC only | 66.67 | 50.20 | 3 | — | 50.20 | 0 |
| VI — 1d — all coins | 52.31 | 44.26 | 130 | — | 44.26 | 0 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 62.71 | 40.16 | 59 | — | 40.16 | 0 |
| VII — 3d — BTC only | — | 51.52 | 0 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: pooled (n=0); 15m all coins (n=0); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, there is no WITH data at all (WITH n=0), so the checklist cannot be judged from this test: not a single case in 1,000 days of data met the full checklist. WITHOUT the checklist, the pattern won 54.21% of the time against a base of 49.05% (n=9598), which is below the base rate. Nothing here supports using the pattern, with or without its checklist.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

No with-checklist winning example exists in 1,000 days of data, so no winner chart could be shown — only the loser below.

![C05 loser](v2-charts/C05/loser.png)

Loser — SEI, 1h, 2024-08-11 16:00 UTC. Failed condition(s): C05-S2 (Third candle is a small black marubozu (open is the high, close is the low) lying within…). Price moved -2.95% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: the WITH column is empty (n=0) — the full checklist never occurred in 1,000 days of data — and WITHOUT the checklist the pattern won 54.21% against a base of 49.05%.
- Small numbers: with zero WITH cases, no claim about the checklist can be made at all.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C06 — Three Stars in the North

![C06 schematic](v2-charts/C06/schematic.png)

Three white candles in an uptrend that shrink: a long white candle with a long upper shadow, a smaller white candle whose range stays inside the first, then a still smaller white candle with almost no shadows and a lower high. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Gate** (Nison): Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).
- **Gate** (Nison): First candle is a long white body with a long upper shadow and little or no lower shadow (therighttrader.com, summarising Nison). Contract requires only LONG(i-2) bullish — no shadow legs.
- **Gate** (Nison): Third candle is a small white body with almost no shadows, its entire range inside candle 2 (therighttrader.com). Contract requires only SMALL(i) bullish inside the second range — no no-shadow leg.
- **Gate** (Nison): No gap is required; the definition is containment and shrinking buying (therighttrader.com).
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Bulkowski has no separate 'Three Stars in the North' page on thepatternsite.com; the pattern is documented as Nison's mirror of the South pattern. No Bulkowski-specific condition was found for the North form — the checklist above is the Nison mirror.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar uptrend only. Met L1 direction (5-bar) but not 10-bar/magnitude; no volume, no location, no confirmation. First/third-candle shadow legs not in old test. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 54.50 | 50.95 | 8826 | 55.25 | 50.95 | 5622 |
| II — 15m — all coins | 54.42 | 50.74 | 5432 | 55.00 | 50.74 | 3840 |
| II — 15m — BTC only | 41.86 | 49.62 | 43 | 43.24 | 49.62 | 37 |
| III — 1h — all coins | 55.33 | 51.05 | 2196 | 56.42 | 51.05 | 1285 |
| III — 1h — BTC only | 66.67 | 49.37 | 15 | 72.73 | 49.37 | 11 |
| IV — 4h — all coins | 51.80 | 51.98 | 776 | 51.69 | 51.98 | 385 |
| IV — 4h — BTC only | 25.00 | 49.03 | 4 | 33.33 | 49.03 | 3 |
| V — 12h — all coins | 59.44 | 53.26 | 249 | 62.82 | 53.26 | 78 |
| V — 12h — BTC only | 100.00 | 49.80 | 1 | — | 49.80 | 0 |
| VI — 1d — all coins | 51.94 | 55.74 | 129 | 60.71 | 55.74 | 28 |
| VI — 1d — BTC only | 50.00 | 50.00 | 2 | 50.00 | 50.00 | 2 |
| VII — 3d — all coins | 50.00 | 59.84 | 44 | 66.67 | 59.84 | 6 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=37); 1h BTC only (n=11); 4h BTC only (n=3); 12h all coins (n=78); 12h BTC only (n=0); 1d all coins (n=28); 1d BTC only (n=2); 3d all coins (n=6); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 55.25% against a base of 50.95% (n=5622), which is +0.75 percentage points better than WITHOUT (54.50%) and +4.30 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+1.09 percentage points, n=1285), and the weakest is at 4h (-0.11 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C06 winner1](v2-charts/C06/winner1.png)

Winner 1 — TIA, 4h, 2025-01-17 08:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved -3.02% over the next 4 bars, in the pattern's expected direction (down).

![C06 winner2](v2-charts/C06/winner2.png)

Winner 2 — ETC, 15m, 2025-02-10 00:30 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved -3.04% over the next 4 bars, in the pattern's expected direction (down).

![C06 loser](v2-charts/C06/loser.png)

Loser — ETC, 1h, 2026-05-23 16:00 UTC. Failed condition(s): L1 (prior trend). Price moved +3.04% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 55.25% (n=5622) against a base of 50.95%, versus 54.50% WITHOUT — a change of +0.75 percentage points.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: there is no separate textbook page for the North form; the checklist here is the mirror of the South pattern, as described by Nison.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C07 — On-Neck Pattern

![C07 schematic](v2-charts/C07/schematic.png)

Two candles in a downtrend: a tall black candle, then a small white candle that opens below the first candle's low and closes at (on the neck of) that low. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C07-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C07-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C07-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C07-C5]: Second candle opens below the first candle's low (Bulkowski via TA-Lib CDLONNECK: open < prior low). Contract requires only the close-at-low leg. Not applied in the test: Structurally impossible in 24/7 crypto: O[i] == C[i-1] >= L[i-1] by construction, so the second candle can never open below the prior low.
- **Factor** (Bulkowski) [C07-C6]: On-neck candles within a third of the yearly low perform best; on-neck continuations occur most often within a third of the yearly low (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).

**Nison's conditions:**

- **Not tested** (Nison) [C07-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 49.09 | 50.95 | 27497 | 49.52 | 50.95 | 9879 |
| II — 15m — all coins | 48.75 | 50.74 | 19919 | 48.95 | 50.74 | 7105 |
| II — 15m — BTC only | 48.05 | 49.62 | 154 | 60.98 | 49.62 | 41 |
| III — 1h — all coins | 49.03 | 51.05 | 5356 | 49.36 | 51.05 | 1866 |
| III — 1h — BTC only | 66.67 | 49.37 | 33 | 66.67 | 49.37 | 12 |
| IV — 4h — all coins | 52.87 | 51.98 | 1566 | 54.82 | 51.98 | 653 |
| IV — 4h — BTC only | 75.00 | 49.03 | 12 | 100.00 | 49.03 | 2 |
| V — 12h — all coins | 50.38 | 53.26 | 397 | 46.94 | 53.26 | 147 |
| V — 12h — BTC only | 50.00 | 49.80 | 2 | — | 49.80 | 0 |
| VI — 1d — all coins | 57.39 | 55.74 | 176 | 64.37 | 55.74 | 87 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 38.55 | 59.84 | 83 | 47.62 | 59.84 | 21 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=41); 1h BTC only (n=12); 4h BTC only (n=2); 12h BTC only (n=0); 1d all coins (n=87); 1d BTC only (n=0); 3d all coins (n=21); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 49.52% against a base of 50.95% (n=9879), which is +0.43 percentage points better than WITHOUT (49.09%) and 1.43 percentage points below the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 4h (+1.95 percentage points, n=653), and the weakest is at 12h (-3.44 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a fall, not a turn. The sellers take a breath, the price drifts sideways or bounces a little, and then the same sellers carry it lower again. The shape looks like a rest before the next leg down.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C07 winner1](v2-charts/C07/winner1.png)

Winner 1 — OP, 4h, 2026-08-28 04:00 UTC. Checklist met: L1 (prior trend), C07-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.01% over the next 4 bars, in the pattern's expected direction (down).

![C07 winner2](v2-charts/C07/winner2.png)

Winner 2 — ADA, 15m, 2025-12-25 22:15 UTC. Checklist met: L1 (prior trend), C07-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.88% over the next 4 bars, in the pattern's expected direction (down).

![C07 loser](v2-charts/C07/loser.png)

Loser — LTC, 12h, 2025-01-19 12:00 UTC. Failed condition(s): L1 (prior trend), C07-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.06% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 49.52% (n=9879) against a base of 50.95%, versus 49.09% WITHOUT — a change of +0.43 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C08 — In-Neck Pattern

![C08 schematic](v2-charts/C08/schematic.png)

Two candles in a downtrend: a tall black candle, then a small white candle that opens below the first candle's low and closes just inside the first candle's body. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C08-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C08-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C08-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C08-C5]: Second candle opens below the first (black) day's low (Bulkowski identification guidelines). Contract requires only the close-inside-body leg. Not applied in the test: Structurally impossible in 24/7 crypto (open == prior close >= prior low).
- **Not tested** (Bulkowski) [C08-C6]: How far 'just into the body' means is left to the trader to decide (Bulkowski: 'What is meant by "much" is left for the trader to decide'). Contract's 25%-of-body cap is an operationalisation, not a textbook threshold. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C08-C7]: In-neck candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).
- **Factor** (Bulkowski) [C08-C8]: Trade in-neck candles in a falling price trend for best results (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).

**Nison's conditions:**

- **Not tested** (Nison) [C08-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.69 | 50.95 | 198071 | 47.43 | 50.95 | 53154 |
| II — 15m — all coins | 48.10 | 50.74 | 125713 | 46.82 | 50.74 | 32482 |
| II — 15m — BTC only | 50.18 | 49.62 | 1110 | 53.00 | 49.62 | 217 |
| III — 1h — all coins | 49.20 | 51.05 | 48467 | 48.46 | 51.05 | 13028 |
| III — 1h — BTC only | 51.38 | 49.37 | 325 | 49.12 | 49.37 | 57 |
| IV — 4h — all coins | 49.31 | 51.98 | 14786 | 46.07 | 51.98 | 4582 |
| IV — 4h — BTC only | 53.12 | 49.03 | 96 | 40.00 | 49.03 | 15 |
| V — 12h — all coins | 51.19 | 53.26 | 5775 | 47.88 | 53.26 | 1836 |
| V — 12h — BTC only | 56.25 | 49.80 | 32 | 85.71 | 49.80 | 7 |
| VI — 1d — all coins | 57.55 | 55.74 | 2551 | 57.77 | 55.74 | 952 |
| VI — 1d — BTC only | 36.36 | 50.00 | 11 | 100.00 | 50.00 | 1 |
| VII — 3d — all coins | 54.30 | 59.84 | 779 | 53.65 | 59.84 | 274 |
| VII — 3d — BTC only | 66.67 | 48.48 | 3 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=57); 4h BTC only (n=15); 12h BTC only (n=7); 1d BTC only (n=1); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 47.43% against a base of 50.95% (n=53154), which is -1.26 percentage points worse than WITHOUT (48.69%) and -3.52 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+0.22 percentage points, n=952), and the weakest is at 12h (-3.31 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a fall, not a turn. The sellers take a breath, the price drifts sideways or bounces a little, and then the same sellers carry it lower again. The shape looks like a rest before the next leg down.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C08 winner1](v2-charts/C08/winner1.png)

Winner 1 — ETH, 12h, 2026-06-25 00:00 UTC. Checklist met: L1 (prior trend), C08-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C08-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved -3.02% over the next 4 bars, in the pattern's expected direction (down).

![C08 winner2](v2-charts/C08/winner2.png)

Winner 2 — BNB, 1h, 2026-06-24 14:00 UTC. Checklist met: L1 (prior trend), C08-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C08-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved -2.96% over the next 4 bars, in the pattern's expected direction (down).

![C08 loser](v2-charts/C08/loser.png)

Loser — TIA, 15m, 2025-09-17 18:45 UTC. Failed condition(s): L1 (prior trend). Price moved +3.01% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.43% (n=53154) against a base of 50.95%, versus 48.69% WITHOUT — a change of -1.26 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C09 — Bullish Harami Cross

![C09 schematic](v2-charts/C09/schematic.png)

Two candles in a downtrend: a tall black candle followed by a doji that fits inside the prior day. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C09-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C09-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C09-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C09-C5]: Doji fits within the high-low price range of the prior day (Bulkowski identification guidelines) — shadows included. Contract requires the doji BODY inside the prior BODY, which is stricter on the body and looser on shadows.
- **Factor** (Bulkowski) [C09-C6]: Bullish harami cross candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.403-406).
- **Factor** (Bulkowski) [C09-C7]: Select tall candles for the best performance (Bulkowski, pp.403-406).

**Nison's conditions:**

- **Gate** (Nison) [C09-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 51.26 | 49.05 | 167823 | 52.17 | 49.05 | 35780 |
| II — 15m — all coins | 51.52 | 49.26 | 131175 | 52.12 | 49.26 | 30282 |
| II — 15m — BTC only | 52.50 | 50.38 | 280 | 54.55 | 50.38 | 11 |
| III — 1h — all coins | 50.67 | 48.95 | 27723 | 53.10 | 48.95 | 4554 |
| III — 1h — BTC only | 47.17 | 50.63 | 106 | 71.43 | 50.63 | 7 |
| IV — 4h — all coins | 50.65 | 48.02 | 5890 | 52.43 | 48.02 | 658 |
| IV — 4h — BTC only | 46.43 | 50.97 | 28 | 100.00 | 50.97 | 1 |
| V — 12h — all coins | 48.74 | 46.74 | 1863 | 47.92 | 46.74 | 192 |
| V — 12h — BTC only | 28.57 | 50.20 | 7 | 0.00 | 50.20 | 1 |
| VI — 1d — all coins | 40.55 | 44.26 | 915 | 30.59 | 44.26 | 85 |
| VI — 1d — BTC only | 66.67 | 50.00 | 3 | — | 50.00 | 0 |
| VII — 3d — all coins | 48.64 | 40.16 | 257 | 33.33 | 40.16 | 9 |
| VII — 3d — BTC only | 50.00 | 51.52 | 2 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=11); 1h BTC only (n=7); 4h BTC only (n=1); 12h BTC only (n=1); 1d all coins (n=85); 1d BTC only (n=0); 3d all coins (n=9); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 52.17% against a base of 49.05% (n=35780), which is +0.91 percentage points better than WITHOUT (51.26%) and 3.12 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+2.43 percentage points, n=4554), and the weakest is at 12h (-0.82 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C09 winner1](v2-charts/C09/winner1.png)

Winner 1 — APT, 1h, 2025-10-20 01:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C09-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C09-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C09-S3 (B[i-1] >= 2x median body of prior 20 bars (LONG)). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C09 winner2](v2-charts/C09/winner2.png)

Winner 2 — SUI, 15m, 2025-11-17 14:15 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C09-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C09-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C09-S3 (B[i-1] >= 2x median body of prior 20 bars (LONG)). Price moved +2.97% over the next 4 bars, in the pattern's expected direction (up).

![C09 loser](v2-charts/C09/loser.png)

Loser — ADA, 4h, 2024-06-24 00:00 UTC. Failed condition(s): L1 (prior trend), C09-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C09-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 52.17% (n=35780) against a base of 49.05%, versus 51.26% WITHOUT — a change of +0.91 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook counts the doji as contained when it sits inside the prior candle's full high-to-low range, shadows included; the tested shape requires the doji body inside the prior body — stricter on the body, looser on the shadows.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C10 — Bearish Harami Cross

![C10 schematic](v2-charts/C10/schematic.png)

Two candles in an uptrend: a tall white candle followed by a doji that fits inside the prior day. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C10-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C10-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C10-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C10-C5]: Doji, including its shadows, fits inside the high-low range of the white candle (Bulkowski). Contract requires the doji BODY inside the prior BODY — stricter on body, looser on shadows.
- **Factor** (Bulkowski) [C10-C6]: Bearish harami cross candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.394-397).
- **Factor** (Bulkowski) [C10-C7]: Select tall candles for the best performance (Bulkowski, pp.394-397).

**Nison's conditions:**

- **Gate** (Nison) [C10-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 53.07 | 50.95 | 159941 | 54.25 | 50.95 | 31903 |
| II — 15m — all coins | 53.09 | 50.74 | 127005 | 54.37 | 50.74 | 27834 |
| II — 15m — BTC only | 52.07 | 49.62 | 290 | 68.75 | 49.62 | 16 |
| III — 1h — all coins | 52.82 | 51.05 | 25337 | 53.84 | 51.05 | 3542 |
| III — 1h — BTC only | 48.94 | 49.37 | 94 | 60.00 | 49.37 | 5 |
| IV — 4h — all coins | 52.59 | 51.98 | 5313 | 50.24 | 51.98 | 410 |
| IV — 4h — BTC only | 36.00 | 49.03 | 25 | — | 49.03 | 0 |
| V — 12h — all coins | 54.77 | 53.26 | 1477 | 47.73 | 53.26 | 88 |
| V — 12h — BTC only | 71.43 | 49.80 | 7 | 100.00 | 49.80 | 2 |
| VI — 1d — all coins | 58.87 | 55.74 | 620 | 66.67 | 55.74 | 21 |
| VI — 1d — BTC only | 100.00 | 50.00 | 1 | — | 50.00 | 0 |
| VII — 3d — all coins | 57.14 | 59.84 | 189 | 62.50 | 59.84 | 8 |
| VII — 3d — BTC only | 0.00 | 48.48 | 2 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=16); 1h BTC only (n=5); 4h BTC only (n=0); 12h all coins (n=88); 12h BTC only (n=2); 1d all coins (n=21); 1d BTC only (n=0); 3d all coins (n=8); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 54.25% against a base of 50.95% (n=31903), which is +1.18 percentage points better than WITHOUT (53.07%) and 3.30 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 15m (+1.28 percentage points, n=27834), and the weakest is at 4h (-2.35 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C10 winner1](v2-charts/C10/winner1.png)

Winner 1 — AVAX, 1h, 2025-12-25 19:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C10-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C10-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C10-S3 (B[i-1] >= 2x median body of prior 20 bars (LONG)). Price moved -3.05% over the next 4 bars, in the pattern's expected direction (down).

![C10 winner2](v2-charts/C10/winner2.png)

Winner 2 — AVAX, 15m, 2026-05-10 19:30 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C10-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C10-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C10-S3 (B[i-1] >= 2x median body of prior 20 bars (LONG)). Price moved -2.87% over the next 4 bars, in the pattern's expected direction (down).

![C10 loser](v2-charts/C10/loser.png)

Loser — NEAR, 1h, 2026-09-24 14:00 UTC. Failed condition(s): C10-S1 (H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range,…), C10-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 54.25% (n=31903) against a base of 50.95%, versus 53.07% WITHOUT — a change of +1.18 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook counts the doji as contained when it sits inside the prior candle's full high-to-low range, shadows included; the tested shape requires the doji body inside the prior body — stricter on the body, looser on the shadows.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C11 — Long-Legged Doji

![C11 schematic](v2-charts/C11/schematic.png)

One candle: a doji (open and close within pennies of each other) with long upper and lower shadows — indecision, no direction implied. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of no particular direction over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks, and the claim is not about direction at all — it is that the market is undecided, so the next move should be small.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C11-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C11-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C11-C4]: Confirmation candle does not apply. This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C11-C5]: Shadows need not be the same length, only longer than recent shadows on other candles (Bulkowski). Contract operationalises as both wicks >= 0.4*R; Bulkowski states no 0.4 threshold. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C11-C6]: Long-legged doji candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts).
- **Factor** (Bulkowski) [C11-C7]: Long-legged doji shadows taller than the median show price moving 50% farther after the breakout (Bulkowski, Encyclopedia of Candlestick Charts).

**Nison's conditions:**

- **Not tested** (Nison) [C11-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT up% | WITHOUT down% | WITHOUT base up% | WITHOUT base down% | WITHOUT n | WITH up% | WITH down% | WITH base up% | WITH base down% | WITH n |
| I — Pooled, all coins | 48.95 | 51.05 | 49.05 | 50.95 | 663145 | 48.86 | 51.14 | 49.05 | 50.95 | 346508 |
| II — 15m — all coins | 49.20 | 50.80 | 49.26 | 50.74 | 492273 | 49.09 | 50.91 | 49.26 | 50.74 | 262830 |
| II — 15m — BTC only | 49.30 | 50.70 | 50.38 | 49.62 | 1635 | 46.58 | 53.42 | 50.38 | 49.62 | 483 |
| III — 1h — all coins | 48.67 | 51.33 | 48.95 | 51.05 | 122828 | 48.55 | 51.45 | 48.95 | 51.05 | 60823 |
| III — 1h — BTC only | 52.06 | 47.94 | 50.63 | 49.37 | 557 | 49.32 | 50.68 | 50.63 | 49.37 | 148 |
| IV — 4h — all coins | 48.06 | 51.94 | 48.02 | 51.98 | 31635 | 48.39 | 51.61 | 48.02 | 51.98 | 15368 |
| IV — 4h — BTC only | 46.36 | 53.64 | 50.97 | 49.03 | 151 | 43.24 | 56.76 | 50.97 | 49.03 | 37 |
| V — 12h — all coins | 47.90 | 52.10 | 46.74 | 53.26 | 10117 | 48.33 | 51.67 | 46.74 | 53.26 | 4670 |
| V — 12h — BTC only | 47.73 | 52.27 | 50.20 | 49.80 | 44 | 54.55 | 45.45 | 50.20 | 49.80 | 11 |
| VI — 1d — all coins | 41.37 | 58.63 | 44.26 | 55.74 | 4842 | 36.86 | 63.14 | 44.26 | 55.74 | 2233 |
| VI — 1d — BTC only | 34.62 | 65.38 | 50.00 | 50.00 | 26 | 33.33 | 66.67 | 50.00 | 50.00 | 6 |
| VII — 3d — all coins | 39.86 | 60.14 | 40.16 | 59.84 | 1450 | 38.01 | 61.99 | 40.16 | 59.84 | 584 |
| VII — 3d — BTC only | 20.00 | 80.00 | 51.52 | 48.48 | 5 | 0.00 | 100.00 | 51.52 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 4h BTC only (n=37); 12h BTC only (n=11); 1d BTC only (n=6); 3d BTC only (n=1).

Pooled, WITH the checklist the up share is 48.86% against a base up share of 49.05% (n=346508), versus 48.95% WITHOUT — a change of -0.09 percentage points. The up share sits almost exactly on the base rate, which is what indecision looks like in the numbers: after this shape, the next move is no more likely to be up than on any ordinary candle.
Across timeframes, the largest WITH change in the up share on a usable sample is at 12h (+0.43 percentage points, n=4670), and the weakest is at 1d (-4.51 percentage points). No timeframe moves the up share far from the base rate.

### Why traders believe it

Traders read this shape as indecision. Buyers pushed one way, sellers pushed the other, and by the close neither side had won — the price ended almost where it started. The shape looks like a market that cannot decide.

That story is easy to believe, because indecision is real and markets do stall. The question this chapter tests is whether this particular shape really marks a stall — a small move afterwards — more often than chance. For a neutral pattern there is no direction to be right about, only the size of what follows, and the table above is the answer, not the story.

### Three real examples

![C11 winner1](v2-charts/C11/winner1.png)

Winner 1 — BTC, 1h, 2026-02-17 04:00 UTC. Checklist met: C11-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C11-S3 (U[i]+W[i] > median combined shadow of prior 20 bars). The winner is chosen by the size of the move: the price moved only 0.44% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C11 winner2](v2-charts/C11/winner2.png)

Winner 2 — BTC, 4h, 2026-04-08 08:00 UTC. Checklist met: C11-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C11-S3 (U[i]+W[i] > median combined shadow of prior 20 bars). The winner is chosen by the size of the move: the price moved only 0.95% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C11 loser](v2-charts/C11/loser.png)

Loser — BTC, 12h, 2024-10-27 00:00 UTC. Failed condition(s): C11-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C11-S3 (U[i]+W[i] > median combined shadow of prior 20 bars). This pattern has no direction, so the loser is chosen by the size of the move: the price moved 6.44% in absolute terms over the next 4 bars — a large move, so the shape did not mark indecision.

### Caveats

- What the table actually shows: after this shape, the up share is 48.86% with the checklist and 48.95% without it, against a base up share of 49.05% — essentially the ordinary odds, with no direction to be right about.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C12 — Rickshaw Man

![C12 schematic](v2-charts/C12/schematic.png)

One candle: a doji with unusually tall upper and lower shadows and the body near the middle of the range — indecision, no direction implied. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of no particular direction over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks, and the claim is not about direction at all — it is that the market is undecided, so the next move should be small.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C12-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C12-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Gate — confirmation, after completion** (Bulkowski) [C12-C4]: Confirmation candle does not apply. This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C12-C5]: A rickshaw man is a long-legged doji but a long-legged doji is not necessarily a rickshaw man: the body must be near the middle of the candle (Bulkowski). Contract operationalises centring as within 0.1*R of the range midpoint; Bulkowski states no number.
- **Not tested** (Bulkowski) [C12-C6]: Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low usually perform best; use the price trend leading to the rickshaw man to help predict the breakout direction; volume gives performance clues (Encyclopedia of Candlestick Charts, pp.628-630). Not applied in the test: Performance tidbits, not validity gates.
- **Not tested** (Bulkowski) [C12-C7]: Rickshaw man candles within a third of the yearly low usually perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.628-630). Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.

**Nison's conditions:**

- **Not tested** (Nison) [C12-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT up% | WITHOUT down% | WITHOUT base up% | WITHOUT base down% | WITHOUT n | WITH up% | WITH down% | WITH base up% | WITH base down% | WITH n |
| I — Pooled, all coins | 48.88 | 51.12 | 49.05 | 50.95 | 758362 | 48.76 | 51.24 | 49.05 | 50.95 | 460361 |
| II — 15m — all coins | 49.18 | 50.82 | 49.26 | 50.74 | 550121 | 49.10 | 50.90 | 49.26 | 50.74 | 335341 |
| II — 15m — BTC only | 49.91 | 50.09 | 50.38 | 49.62 | 2210 | 47.74 | 52.26 | 50.38 | 49.62 | 731 |
| III — 1h — all coins | 48.60 | 51.40 | 48.95 | 51.05 | 146977 | 48.41 | 51.59 | 48.95 | 51.05 | 88406 |
| III — 1h — BTC only | 51.17 | 48.83 | 50.63 | 49.37 | 729 | 49.37 | 50.63 | 50.63 | 49.37 | 237 |
| IV — 4h — all coins | 47.84 | 52.16 | 48.02 | 51.98 | 39959 | 47.93 | 52.07 | 48.02 | 51.98 | 23865 |
| IV — 4h — BTC only | 48.28 | 51.72 | 50.97 | 49.03 | 203 | 49.25 | 50.75 | 50.97 | 49.03 | 67 |
| V — 12h — all coins | 47.36 | 52.64 | 46.74 | 53.26 | 13065 | 48.06 | 51.94 | 46.74 | 53.26 | 7782 |
| V — 12h — BTC only | 50.00 | 50.00 | 50.20 | 49.80 | 62 | 58.82 | 41.18 | 50.20 | 49.80 | 17 |
| VI — 1d — all coins | 41.40 | 58.60 | 44.26 | 55.74 | 6345 | 37.11 | 62.89 | 44.26 | 55.74 | 3864 |
| VI — 1d — BTC only | 42.86 | 57.14 | 50.00 | 50.00 | 35 | 33.33 | 66.67 | 50.00 | 50.00 | 9 |
| VII — 3d — all coins | 39.47 | 60.53 | 40.16 | 59.84 | 1895 | 38.17 | 61.83 | 40.16 | 59.84 | 1103 |
| VII — 3d — BTC only | 20.00 | 80.00 | 51.52 | 48.48 | 5 | 0.00 | 100.00 | 51.52 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 4h BTC only (n=67); 12h BTC only (n=17); 1d BTC only (n=9); 3d BTC only (n=1).

Pooled, WITH the checklist the up share is 48.76% against a base up share of 49.05% (n=460361), versus 48.88% WITHOUT — a change of -0.12 percentage points. The up share sits almost exactly on the base rate, which is what indecision looks like in the numbers: after this shape, the next move is no more likely to be up than on any ordinary candle.
Across timeframes, the largest WITH change in the up share on a usable sample is at 12h (+0.70 percentage points, n=7782), and the weakest is at 1d (-4.29 percentage points). No timeframe moves the up share far from the base rate.

### Why traders believe it

Traders read this shape as indecision. Buyers pushed one way, sellers pushed the other, and by the close neither side had won — the price ended almost where it started. The shape looks like a market that cannot decide.

That story is easy to believe, because indecision is real and markets do stall. The question this chapter tests is whether this particular shape really marks a stall — a small move afterwards — more often than chance. For a neutral pattern there is no direction to be right about, only the size of what follows, and the table above is the answer, not the story.

### Three real examples

![C12 winner1](v2-charts/C12/winner1.png)

Winner 1 — BTC, 1h, 2026-02-17 04:00 UTC. Checklist met: C12-S1 (Pattern low sits within the lowest third of the prior 365-day high-low range.). The winner is chosen by the size of the move: the price moved only 0.44% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C12 winner2](v2-charts/C12/winner2.png)

Winner 2 — BTC, 4h, 2026-04-08 08:00 UTC. Checklist met: C12-S1 (Pattern low sits within the lowest third of the prior 365-day high-low range.). The winner is chosen by the size of the move: the price moved only 0.95% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C12 loser](v2-charts/C12/loser.png)

Loser — BTC, 12h, 2024-10-27 00:00 UTC. Failed condition(s): C12-S1 (Pattern low sits within the lowest third of the prior 365-day high-low range.). This pattern has no direction, so the loser is chosen by the size of the move: the price moved 6.44% in absolute terms over the next 4 bars — a large move, so the shape did not mark indecision.

### Caveats

- What the table actually shows: after this shape, the up share is 48.76% with the checklist and 48.88% without it, against a base up share of 49.05% — essentially the ordinary odds, with no direction to be right about.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C13 — Dumpling Top

![C13 schematic](v2-charts/C13/schematic.png)

Several small candles curving over into a rounded dome after a rise, then a candle that gaps down and closes lower — the gap (window) is the confirmation of the top. As described by Steve Nison, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Factor** (Nison): Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor — confirmation, after completion** (Nison): If price climbs back through the gap, the signal is cancelled (synapsetrading.com summary of Nison/Morris). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Textbook downside window (gap down from the dome) — structurally impossible in 24/7 crypto; adapted 'closes below the cluster' replacement already in shape. Number of candles in the dome — Nison states no fixed count; the contract's 3 small candles is an operationalisation.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar uptrend only. Met L1 direction (5-bar) but not 10-bar/magnitude; no volume, no location, no confirmation. Window confirmation adapted, not textbook. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 47.19 | 50.95 | 5539 | 47.35 | 50.95 | 3001 |
| II — 15m — all coins | 47.13 | 50.74 | 3792 | 46.74 | 50.74 | 2257 |
| II — 15m — BTC only | 66.67 | 49.62 | 12 | 50.00 | 49.62 | 6 |
| III — 1h — all coins | 43.81 | 51.05 | 1212 | 48.30 | 51.05 | 617 |
| III — 1h — BTC only | 33.33 | 49.37 | 9 | 60.00 | 49.37 | 5 |
| IV — 4h — all coins | 51.80 | 51.98 | 334 | 50.98 | 51.98 | 102 |
| IV — 4h — BTC only | 100.00 | 49.03 | 1 | — | 49.03 | 0 |
| V — 12h — all coins | 63.16 | 53.26 | 133 | 55.00 | 53.26 | 20 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | 58.18 | 55.74 | 55 | 100.00 | 55.74 | 5 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 53.85 | 59.84 | 13 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=6); 1h BTC only (n=5); 4h BTC only (n=0); 12h all coins (n=20); 12h BTC only (n=0); 1d all coins (n=5); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 47.35% against a base of 50.95% (n=3001), which is +0.16 percentage points better than WITHOUT (47.19%) and -3.60 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+4.49 percentage points, n=617), and the weakest is at 4h (-0.82 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C13 winner1](v2-charts/C13/winner1.png)

Winner 1 — SHIB, 1h, 2026-11-13 01:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved -3.00% over the next 4 bars, in the pattern's expected direction (down).

![C13 winner2](v2-charts/C13/winner2.png)

Winner 2 — XLM, 15m, 2025-11-03 14:30 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved -3.12% over the next 4 bars, in the pattern's expected direction (down).

![C13 loser](v2-charts/C13/loser.png)

Loser — ARB, 4h, 2025-12-12 12:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high). Price moved +3.07% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.35% (n=3001) against a base of 50.95%, versus 47.19% WITHOUT — a change of +0.16 percentage points.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C14 — Frypan Bottom

![C14 schematic](v2-charts/C14/schematic.png)

Several small candles curving into a rounded bottom after a fall, then a candle that gaps up into a white candle — the gap (window) is the confirmation of the bottom. As described by Steve Nison, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

- **Gate** (Bulkowski): Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Factor** (Nison): Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Gate — confirmation, after completion** (Bulkowski): Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.

Some textbook legs could not be tested: Textbook upside window (gap up from the base) — structurally impossible in 24/7 crypto; adapted 'closes above the cluster' replacement already in shape. Number of candles in the base — Nison states no fixed count.

Our earlier shape-only test did not meet these conditions. Shape + 5-bar downtrend only. Met L1 direction (5-bar) but not 10-bar/magnitude; no volume, no location, no confirmation. Window confirmation adapted, not textbook. The retest does it differently: it applies the full checklist above — the sustained prior trend with its size test, the volume test where the textbook states one, and the location test where the textbook states one — and only then counts the pattern as WITH the checklist. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
|---|---|---|---|---|---|---|
| I — Pooled, all coins | 45.40 | 49.05 | 5647 | 45.72 | 49.05 | 3143 |
| II — 15m — all coins | 46.03 | 49.26 | 3934 | 46.76 | 49.26 | 2380 |
| II — 15m — BTC only | 0.00 | 50.38 | 6 | 0.00 | 50.38 | 3 |
| III — 1h — all coins | 44.02 | 48.95 | 1229 | 44.38 | 48.95 | 649 |
| III — 1h — BTC only | 75.00 | 50.63 | 4 | 100.00 | 50.63 | 3 |
| IV — 4h — all coins | 39.86 | 48.02 | 276 | 35.11 | 48.02 | 94 |
| IV — 4h — BTC only | 50.00 | 50.97 | 4 | 100.00 | 50.97 | 1 |
| V — 12h — all coins | 50.93 | 46.74 | 161 | 15.79 | 46.74 | 19 |
| V — 12h — BTC only | 0.00 | 50.20 | 1 | — | 50.20 | 0 |
| VI — 1d — all coins | 38.46 | 44.26 | 39 | 0.00 | 44.26 | 1 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 62.50 | 40.16 | 8 | — | 40.16 | 0 |
| VII — 3d — BTC only | — | 51.52 | 0 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=3); 1h BTC only (n=3); 4h all coins (n=94); 4h BTC only (n=1); 12h all coins (n=19); 12h BTC only (n=0); 1d all coins (n=1); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 45.72% against a base of 49.05% (n=3143), which is +0.32 percentage points better than WITHOUT (45.40%) and -3.33 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 15m (+0.73 percentage points, n=2380), and the weakest is at 1h (+0.36 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C14 winner1](v2-charts/C14/winner1.png)

Winner 1 — ETC, 15m, 2025-03-02 15:15 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved +3.06% over the next 4 bars, in the pattern's expected direction (up).

![C14 winner2](v2-charts/C14/winner2.png)

Winner 2 — OP, 4h, 2026-04-05 20:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high). Price moved +3.08% over the next 4 bars, in the pattern's expected direction (up).

![C14 loser](v2-charts/C14/loser.png)

Loser — DOGE, 1h, 2024-11-08 12:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high). Price moved -3.01% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 45.72% (n=3143) against a base of 49.05%, versus 45.40% WITHOUT — a change of +0.32 percentage points.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C15 — Matching Low

![C15 schematic](v2-charts/C15/schematic.png)

Two black candles in a downtrend whose closes match — the repeated close marks a support zone. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C15-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C15-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C15-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C15-C5]: First candle has a tall body; the second need not (Bulkowski). Contract has no LONG requirement on either candle.
- **Not tested** (Bulkowski) [C15-C6]: It is the CLOSE that matches, not the low (Bulkowski: 'The closing price is what matches in the matching low, not the low price'). Contract requires equal closes AND L[i] <= L[i-1]; the low leg is the contract's addition. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C15-C7]: Bulkowski trading tidbit: trade the matching low as part of a downward retracement in an upward price trend — the best setup is a retracement, not a primary downtrend (Encyclopedia of Candlestick Charts, pp.564-567).
- **Factor** (Bulkowski) [C15-C8]: Matching low candles that appear within a third of the yearly low perform best; matching lows within a third of the yearly low act as continuations most often (Bulkowski, pp.564-567).

**Nison's conditions:**

- **Factor** (Nison) [C15-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 52.28 | 49.05 | 187827 | 51.84 | 49.05 | 8058 |
| II — 15m — all coins | 52.81 | 49.26 | 139497 | 52.32 | 49.26 | 6231 |
| II — 15m — BTC only | 52.28 | 50.38 | 702 | 52.38 | 50.38 | 21 |
| III — 1h — all coins | 51.29 | 48.95 | 33792 | 51.17 | 48.95 | 1411 |
| III — 1h — BTC only | 53.22 | 50.63 | 171 | 100.00 | 50.63 | 5 |
| IV — 4h — all coins | 50.78 | 48.02 | 9021 | 48.41 | 48.02 | 252 |
| IV — 4h — BTC only | 55.56 | 50.97 | 36 | 100.00 | 50.97 | 1 |
| V — 12h — all coins | 49.22 | 46.74 | 3202 | 47.27 | 46.74 | 110 |
| V — 12h — BTC only | 60.00 | 50.20 | 15 | — | 50.20 | 0 |
| VI — 1d — all coins | 44.06 | 44.26 | 1743 | 40.38 | 44.26 | 52 |
| VI — 1d — BTC only | 45.45 | 50.00 | 11 | — | 50.00 | 0 |
| VII — 3d — all coins | 46.85 | 40.16 | 572 | 0.00 | 40.16 | 2 |
| VII — 3d — BTC only | 0.00 | 51.52 | 1 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=21); 1h BTC only (n=5); 4h BTC only (n=1); 12h BTC only (n=0); 1d all coins (n=52); 1d BTC only (n=0); 3d all coins (n=2); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 51.84% against a base of 49.05% (n=8058), which is -0.44 percentage points worse than WITHOUT (52.28%) and +2.79 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (-0.12 percentage points, n=1411), and the weakest is at 4h (-2.37 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C15 winner1](v2-charts/C15/winner1.png)

Winner 1 — DOGE, 4h, 2026-05-08 04:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C15-S1 (B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body' as translated in S01/S03/S06)), C15-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…), C15-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.02% over the next 4 bars, in the pattern's expected direction (up).

![C15 winner2](v2-charts/C15/winner2.png)

Winner 2 — LTC, 1d, 2026-08-01 00:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C15-S1 (B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body' as translated in S01/S03/S06)), C15-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…), C15-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +2.44% over the next 4 bars, in the pattern's expected direction (up).

![C15 loser](v2-charts/C15/loser.png)

Loser — DOGE, 4h, 2025-05-23 12:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C15-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…), C15-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 51.84% (n=8058) against a base of 49.05%, versus 52.28% WITHOUT — a change of -0.44 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C16 — Matching High

![C16 schematic](v2-charts/C16/schematic.png)

Two white candles in an uptrend whose closes match — the repeated close marks a resistance zone. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C16-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C16-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C16-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C16-C5]: Mirror of Matching Low: first candle has a tall body, the second need not; it is the CLOSE that matches, not the high (Bulkowski, Matching Low page). Contract has no LONG requirement and adds an H[i] >= H[i-1] leg not in Bulkowski.
- **Factor** (Bulkowski) [C16-C6]: Mirror of the Matching Low tidbit: best setup is an upward retracement in a downward primary trend (Bulkowski, Matching Low pp.564-567, mirrored).

**Nison's conditions:**

- **Factor** (Nison) [C16-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 53.73 | 50.95 | 179555 | 53.53 | 50.95 | 16092 |
| II — 15m — all coins | 54.09 | 50.74 | 136044 | 53.36 | 50.74 | 12126 |
| II — 15m — BTC only | 51.78 | 49.62 | 732 | 46.77 | 49.62 | 62 |
| III — 1h — all coins | 52.45 | 51.05 | 31752 | 54.19 | 51.05 | 2897 |
| III — 1h — BTC only | 57.73 | 49.37 | 194 | 52.94 | 49.37 | 17 |
| IV — 4h — all coins | 51.60 | 51.98 | 7958 | 51.03 | 51.98 | 727 |
| IV — 4h — BTC only | 46.00 | 49.03 | 50 | 57.14 | 49.03 | 7 |
| V — 12h — all coins | 55.94 | 53.26 | 2297 | 65.17 | 53.26 | 178 |
| V — 12h — BTC only | 46.15 | 49.80 | 13 | 0.00 | 49.80 | 1 |
| VI — 1d — all coins | 54.79 | 55.74 | 1190 | 51.91 | 55.74 | 131 |
| VI — 1d — BTC only | 40.00 | 50.00 | 10 | 0.00 | 50.00 | 1 |
| VII — 3d — all coins | 60.83 | 59.84 | 314 | 57.58 | 59.84 | 33 |
| VII — 3d — BTC only | 100.00 | 48.48 | 3 | 100.00 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=62); 1h BTC only (n=17); 4h BTC only (n=7); 12h BTC only (n=1); 1d BTC only (n=1); 3d all coins (n=33); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 53.53% against a base of 50.95% (n=16092), which is -0.20 percentage points worse than WITHOUT (53.73%) and +2.58 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 12h (+9.23 percentage points, n=178), and the weakest is at 1d (-2.88 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C16 winner1](v2-charts/C16/winner1.png)

Winner 1 — BTC, 1h, 2024-11-01 14:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C16-S1 (B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body') — the close-match leg is…), C16-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -2.97% over the next 4 bars, in the pattern's expected direction (down).

![C16 winner2](v2-charts/C16/winner2.png)

Winner 2 — SOL, 15m, 2024-11-12 15:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C16-S1 (B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body') — the close-match leg is…), C16-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -2.83% over the next 4 bars, in the pattern's expected direction (down).

![C16 loser](v2-charts/C16/loser.png)

Loser — DOGE, 4h, 2024-12-28 04:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C16-S1 (B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body') — the close-match leg is…), C16-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved +2.99% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 53.53% (n=16092) against a base of 50.95%, versus 53.73% WITHOUT — a change of -0.20 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: there is no separate textbook page for the High form; the checklist here is the mirror of the Low form.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C17 — Opening White Marubozu

![C17 schematic](v2-charts/C17/schematic.png)

One tall white candle that opens at its low (no lower shadow) but closes below its high (has an upper shadow). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

Location check (yearly pair): the two yearly conditions below form ONE check — the pattern passes if EITHER holds (pattern low in the lowest third of the prior 365-day range, or pattern high in the highest third). They are ORed, not ANDed: a pattern cannot sit in both thirds of the yearly range at once.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C17-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Factor** (Bulkowski) [C17-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars.
- **Gate — confirmation, after completion** (Bulkowski) [C17-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C17-C5]: Candle must be tall — height is relative; compare with other recent candles to gauge whether it is 'tall' (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C17-C6]: Opening white marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.539-541).
- **Factor** (Bulkowski) [C17-C7]: Opening white marubozu within a third of the yearly high frequently act as continuations (Bulkowski, Encyclopedia of Candlestick Charts, pp.539-541).

**Nison's conditions:**

- **Not tested** (Nison) [C17-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.14 | 49.05 | 134429 | 46.06 | 49.05 | 42029 |
| II — 15m — all coins | 48.23 | 49.26 | 103834 | 46.17 | 49.26 | 31483 |
| II — 15m — BTC only | 49.94 | 50.38 | 855 | 48.68 | 50.38 | 228 |
| III — 1h — all coins | 47.57 | 48.95 | 23984 | 45.89 | 48.95 | 8305 |
| III — 1h — BTC only | 45.52 | 50.63 | 134 | 53.66 | 50.63 | 41 |
| IV — 4h — all coins | 49.50 | 48.02 | 4909 | 45.12 | 48.02 | 1753 |
| IV — 4h — BTC only | 53.85 | 50.97 | 26 | 66.67 | 50.97 | 6 |
| V — 12h — all coins | 44.48 | 46.74 | 1086 | 43.65 | 46.74 | 307 |
| V — 12h — BTC only | 71.43 | 50.20 | 7 | 100.00 | 50.20 | 1 |
| VI — 1d — all coins | 51.80 | 44.26 | 500 | 49.38 | 44.26 | 160 |
| VI — 1d — BTC only | 100.00 | 50.00 | 1 | 100.00 | 50.00 | 1 |
| VII — 3d — all coins | 43.97 | 40.16 | 116 | 23.81 | 40.16 | 21 |
| VII — 3d — BTC only | 100.00 | 51.52 | 1 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=41); 4h BTC only (n=6); 12h BTC only (n=1); 1d BTC only (n=1); 3d all coins (n=21); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 46.06% against a base of 49.05% (n=42029), which is -2.08 percentage points worse than WITHOUT (48.14%) and -2.99 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 12h (-0.83 percentage points, n=307), and the weakest is at 4h (-4.38 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C17 winner1](v2-charts/C17/winner1.png)

Winner 1 — BNB, 12h, 2026-05-05 00:00 UTC. Checklist met: L2 (volume above the 20-bar median), C17-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.09% over the next 4 bars, in the pattern's expected direction (up).

![C17 winner2](v2-charts/C17/winner2.png)

Winner 2 — ETC, 15m, 2026-03-02 14:30 UTC. Checklist met: L2 (volume above the 20-bar median), C17-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C17 loser](v2-charts/C17/loser.png)

Loser — BNB, 4h, 2024-11-09 00:00 UTC. Failed condition(s): C17-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C17-S3 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved -3.06% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 46.06% (n=42029) against a base of 49.05%, versus 48.14% WITHOUT — a change of -2.08 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook treats this shape as a continuation pattern, while this chapter's classification treats it as a bullish pattern. The textbook states no prior trend for it.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C18 — Closing White Marubozu

![C18 schematic](v2-charts/C18/schematic.png)

One tall white candle that closes at its high (no upper shadow) but opens above its low (has a lower shadow). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

Location check (yearly pair): the two yearly conditions below form ONE check — the pattern passes if EITHER holds (pattern low in the lowest third of the prior 365-day range, or pattern high in the highest third). They are ORed, not ANDed: a pattern cannot sit in both thirds of the yearly range at once.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C18-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C18-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C18-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C18-C5]: Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C18-C6]: Closing white marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.523-525).
- **Factor** (Bulkowski) [C18-C7]: Closing white marubozu candles taller than the median show price moving about 50% farther after the breakout (Bulkowski, pp.523-525).
- **Factor** (Bulkowski) [C18-C8]: Closing white marubozu within a third of the yearly high tend to act as continuations (Bulkowski, pp.523-525).

**Nison's conditions:**

- **Not tested** (Nison) [C18-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 47.36 | 49.05 | 91978 | 46.05 | 49.05 | 33928 |
| II — 15m — all coins | 47.19 | 49.26 | 71844 | 45.57 | 49.26 | 25666 |
| II — 15m — BTC only | 49.42 | 50.38 | 516 | 46.97 | 50.38 | 132 |
| III — 1h — all coins | 47.67 | 48.95 | 15850 | 47.42 | 48.95 | 6521 |
| III — 1h — BTC only | 51.25 | 50.63 | 80 | 60.00 | 50.63 | 25 |
| IV — 4h — all coins | 50.47 | 48.02 | 3202 | 48.96 | 48.02 | 1344 |
| IV — 4h — BTC only | 17.65 | 50.97 | 17 | 20.00 | 50.97 | 5 |
| V — 12h — all coins | 49.77 | 46.74 | 643 | 49.12 | 46.74 | 228 |
| V — 12h — BTC only | 40.00 | 50.20 | 5 | — | 50.20 | 0 |
| VI — 1d — all coins | 40.69 | 44.26 | 317 | 41.13 | 44.26 | 124 |
| VI — 1d — BTC only | 100.00 | 50.00 | 1 | — | 50.00 | 0 |
| VII — 3d — all coins | 29.51 | 40.16 | 122 | 33.33 | 40.16 | 45 |
| VII — 3d — BTC only | 100.00 | 51.52 | 1 | 100.00 | 51.52 | 1 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=25); 4h BTC only (n=5); 12h BTC only (n=0); 1d BTC only (n=0); 3d all coins (n=45); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 46.05% against a base of 49.05% (n=33928), which is -1.31 percentage points worse than WITHOUT (47.36%) and -3.00 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+0.44 percentage points, n=124), and the weakest is at 15m (-1.62 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C18 winner1](v2-charts/C18/winner1.png)

Winner 1 — BTC, 1h, 2025-12-02 14:00 UTC. Checklist met: C18-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C18-S3 (R[i] > median(R[i-20..i-1])). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C18 winner2](v2-charts/C18/winner2.png)

Winner 2 — LTC, 15m, 2025-08-10 14:15 UTC. Checklist met: C18-S3 (R[i] > median(R[i-20..i-1])), C18-S4 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved +3.07% over the next 4 bars, in the pattern's expected direction (up).

![C18 loser](v2-charts/C18/loser.png)

Loser — INJ, 1h, 2025-02-09 03:00 UTC. Failed condition(s): C18-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C18-S4 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved -2.99% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 46.05% (n=33928) against a base of 49.05%, versus 47.36% WITHOUT — a change of -1.31 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook treats this shape as a continuation pattern, while this chapter's classification treats it as a bullish pattern. The textbook states no prior trend for it.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C19 — Opening Black Marubozu

![C19 schematic](v2-charts/C19/schematic.png)

One tall black candle that opens at its high (no upper shadow) but closes above its low (has a lower shadow). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C19-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C19-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C19-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C19-C5]: Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C19-C6]: Opening black marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.531-534).
- **Factor** (Bulkowski) [C19-C7]: If price breaks out below the 50-trading-day exponential moving average from an opening black marubozu, price tends to outperform (Bulkowski, pp.531-534).

**Nison's conditions:**

- **Not tested** (Nison) [C19-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.92 | 50.95 | 138440 | 47.52 | 50.95 | 51083 |
| II — 15m — all coins | 48.64 | 50.74 | 106199 | 47.16 | 50.74 | 36821 |
| II — 15m — BTC only | 48.30 | 49.62 | 795 | 47.37 | 49.62 | 152 |
| III — 1h — all coins | 49.55 | 51.05 | 25395 | 48.24 | 51.05 | 10887 |
| III — 1h — BTC only | 46.03 | 49.37 | 126 | 38.10 | 49.37 | 21 |
| IV — 4h — all coins | 49.27 | 51.98 | 4780 | 45.67 | 51.98 | 2312 |
| IV — 4h — BTC only | 36.36 | 49.03 | 11 | 0.00 | 49.03 | 1 |
| V — 12h — all coins | 58.09 | 53.26 | 1255 | 58.35 | 53.26 | 653 |
| V — 12h — BTC only | 62.50 | 49.80 | 8 | 50.00 | 49.80 | 2 |
| VI — 1d — all coins | 50.00 | 55.74 | 608 | 54.21 | 55.74 | 321 |
| VI — 1d — BTC only | 0.00 | 50.00 | 1 | 0.00 | 50.00 | 1 |
| VII — 3d — all coins | 50.25 | 59.84 | 203 | 50.56 | 59.84 | 89 |
| VII — 3d — BTC only | 50.00 | 48.48 | 2 | 100.00 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=21); 4h BTC only (n=1); 12h BTC only (n=2); 1d BTC only (n=1); 3d all coins (n=89); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 47.52% against a base of 50.95% (n=51083), which is -1.40 percentage points worse than WITHOUT (48.92%) and -3.43 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+4.21 percentage points, n=321), and the weakest is at 4h (-3.60 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C19 winner1](v2-charts/C19/winner1.png)

Winner 1 — UNI, 15m, 2025-10-11 18:45 UTC. Checklist met: C19-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C19-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved -3.00% over the next 4 bars, in the pattern's expected direction (down).

![C19 winner2](v2-charts/C19/winner2.png)

Winner 2 — STRK, 1h, 2025-03-03 14:00 UTC. Checklist met: C19-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C19-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved -3.00% over the next 4 bars, in the pattern's expected direction (down).

![C19 loser](v2-charts/C19/loser.png)

Loser — SUI, 12h, 2024-07-04 12:00 UTC. Failed condition(s): C19-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.52% (n=51083) against a base of 50.95%, versus 48.92% WITHOUT — a change of -1.40 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook treats this shape as a continuation pattern, while this chapter's classification treats it as a bearish pattern. The textbook states no prior trend for it.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C20 — Closing Black Marubozu

![C20 schematic](v2-charts/C20/schematic.png)

One tall black candle that closes at its low (no lower shadow) but opens below its high (has an upper shadow). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C20-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C20-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C20-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C20-C5]: Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C20-C6]: Closing black marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.515-517).
- **Factor** (Bulkowski) [C20-C7]: Closing black marubozu candles with tall upper shadows outperform (Bulkowski, pp.515-517).

**Nison's conditions:**

- **Not tested** (Nison) [C20-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.36 | 50.95 | 85013 | 47.83 | 50.95 | 5852 |
| II — 15m — all coins | 48.00 | 50.74 | 66176 | 47.56 | 50.74 | 5156 |
| II — 15m — BTC only | 50.18 | 49.62 | 542 | 50.00 | 49.62 | 12 |
| III — 1h — all coins | 48.70 | 51.05 | 15152 | 49.41 | 51.05 | 591 |
| III — 1h — BTC only | 49.30 | 49.37 | 71 | 100.00 | 49.37 | 1 |
| IV — 4h — all coins | 51.55 | 51.98 | 2640 | 62.03 | 51.98 | 79 |
| IV — 4h — BTC only | 63.64 | 49.03 | 11 | 100.00 | 49.03 | 1 |
| V — 12h — all coins | 59.64 | 53.26 | 716 | 22.22 | 53.26 | 18 |
| V — 12h — BTC only | 100.00 | 49.80 | 3 | — | 49.80 | 0 |
| VI — 1d — all coins | 58.16 | 55.74 | 239 | 16.67 | 55.74 | 6 |
| VI — 1d — BTC only | 50.00 | 50.00 | 2 | — | 50.00 | 0 |
| VII — 3d — all coins | 45.56 | 59.84 | 90 | 50.00 | 59.84 | 2 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=12); 1h BTC only (n=1); 4h all coins (n=79); 4h BTC only (n=1); 12h all coins (n=18); 12h BTC only (n=0); 1d all coins (n=6); 1d BTC only (n=0); 3d all coins (n=2); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 47.83% against a base of 50.95% (n=5852), which is -0.53 percentage points worse than WITHOUT (48.36%) and -3.12 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+0.71 percentage points, n=591), and the weakest is at 15m (-0.44 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C20 winner1](v2-charts/C20/winner1.png)

Winner 1 — UNI, 4h, 2026-06-17 08:00 UTC. Checklist met: C20-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C20-S3 (U[i] > median upper shadow of prior 20 bars). Price moved -2.60% over the next 4 bars, in the pattern's expected direction (down).

![C20 winner2](v2-charts/C20/winner2.png)

Winner 2 — ADA, 15m, 2026-02-11 14:15 UTC. Checklist met: C20-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C20-S3 (U[i] > median upper shadow of prior 20 bars). Price moved -3.01% over the next 4 bars, in the pattern's expected direction (down).

![C20 loser](v2-charts/C20/loser.png)

Loser — XRP, 15m, 2026-11-20 20:30 UTC. Failed condition(s): C20-S3 (U[i] > median upper shadow of prior 20 bars). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.83% (n=5852) against a base of 50.95%, versus 48.36% WITHOUT — a change of -0.53 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook treats this shape as a continuation pattern, while this chapter's classification treats it as a bearish pattern. The textbook states no prior trend for it.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C21 — Upside Gap Three Methods

![C21 schematic](v2-charts/C21/schematic.png)

Three candles in an uptrend: two tall white candles with a gap between them (shadows not overlapping), then a black candle that fills the gap. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C21-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C21-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C21-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C21-C5]: Gap must exist between the two white candles INCLUDING between the shadows — the candles do not overlap (Bulkowski). Contract adapts this to C[i-1] > H[i-2] (closes beyond the prior high). Not applied in the test: Textbook gap (open above prior high, shadows not overlapping) is structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **Gate** (Bulkowski) [C21-C6]: Third (black) candle fills the gap: it opens above the lower shadow of the second day and has a low below the upper shadow of the first day (Bulkowski example). Contract requires the third candle to open inside the second body and close inside the first body — a stricter body test, not the shadow test.
- **Factor** (Bulkowski) [C21-C7]: Upside gap three methods candles within a third of the yearly low act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.873-876).
- **Factor** (Bulkowski) [C21-C8]: Select tall candles for the best performance (Bulkowski, pp.873-876).

**Nison's conditions:**

- **Not tested** (Nison) [C21-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 47.75 | 49.05 | 30702 | 47.32 | 49.05 | 14314 |
| II — 15m — all coins | 47.73 | 49.26 | 24329 | 47.43 | 49.26 | 10965 |
| II — 15m — BTC only | 48.05 | 50.38 | 77 | 54.55 | 50.38 | 22 |
| III — 1h — all coins | 48.42 | 48.95 | 4853 | 47.28 | 48.95 | 2519 |
| III — 1h — BTC only | 25.00 | 50.63 | 16 | 16.67 | 50.63 | 6 |
| IV — 4h — all coins | 46.86 | 48.02 | 1050 | 46.13 | 48.02 | 581 |
| IV — 4h — BTC only | 50.00 | 50.97 | 4 | 0.00 | 50.97 | 1 |
| V — 12h — all coins | 44.75 | 46.74 | 257 | 46.23 | 46.74 | 106 |
| V — 12h — BTC only | 100.00 | 50.20 | 2 | — | 50.20 | 0 |
| VI — 1d — all coins | 45.95 | 44.26 | 148 | 47.52 | 44.26 | 101 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 35.38 | 40.16 | 65 | 38.10 | 40.16 | 42 |
| VII — 3d — BTC only | — | 51.52 | 0 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=22); 1h BTC only (n=6); 4h BTC only (n=1); 12h BTC only (n=0); 1d BTC only (n=0); 3d all coins (n=42); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 47.32% against a base of 49.05% (n=14314), which is -0.43 percentage points worse than WITHOUT (47.75%) and -1.73 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+1.57 percentage points, n=101), and the weakest is at 1h (-1.14 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a rise, not a turn. The buyers take a breath, the price drifts sideways or dips a little, and then the same buyers carry it higher again. The shape looks like a rest before the next leg up.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C21 winner1](v2-charts/C21/winner1.png)

Winner 1 — OP, 15m, 2026-01-23 16:15 UTC. Checklist met: L1 (prior trend), C21-S2 (O[i] > L[i-1] and L[i] < H[i-2] (Bulkowski's shadow fill test; the contract uses the…), C21-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C21-S4 (B[i-2] and B[i-1] >= 2x median body of prior 20 bars (LONG; the two tall white candles)). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C21 winner2](v2-charts/C21/winner2.png)

Winner 2 — ADA, 15m, 2026-09-11 13:00 UTC. Checklist met: L1 (prior trend), C21-S2 (O[i] > L[i-1] and L[i] < H[i-2] (Bulkowski's shadow fill test; the contract uses the…), C21-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C21-S4 (B[i-2] and B[i-1] >= 2x median body of prior 20 bars (LONG; the two tall white candles)). Price moved +2.90% over the next 4 bars, in the pattern's expected direction (up).

![C21 loser](v2-charts/C21/loser.png)

Loser — ETC, 4h, 2025-03-17 20:00 UTC. Failed condition(s): L1 (prior trend). Price moved -2.97% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.32% (n=14314) against a base of 49.05%, versus 47.75% WITHOUT — a change of -0.43 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook tests the third candle's fill using shadows; the tested shape uses bodies instead.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C22 — Downside Gap Three Methods

![C22 schematic](v2-charts/C22/schematic.png)

Three candles in a downtrend: two long black candles with a gap between them (shadows not overlapping), then a white candle that opens within the second body and closes within the first body, closing the gap. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C22-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C22-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C22-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C22-C5]: Gap must exist between the two black candles, shadows do not overlap (Bulkowski). Contract adapts to C[i-1] < L[i-2] (closes below the prior low). Not applied in the test: Textbook gap structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **Factor** (Bulkowski) [C22-C6]: Downside gap three methods candles within a third of the yearly high act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.294-296).
- **Not tested** (Bulkowski) [C22-C7]: Look for the downside gap three methods pattern near the end of an inverted and ascending scallop (Bulkowski, p.294). Not applied in the test: Bulkowski trading tidbit; a chart-pattern context, not definable from OHLCV alone — recorded, not applied.

**Nison's conditions:**

- **Not tested** (Nison) [C22-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 50.85 | 50.95 | 30004 | 51.64 | 50.95 | 213 |
| II — 15m — all coins | 49.96 | 50.74 | 24003 | 51.57 | 50.74 | 159 |
| II — 15m — BTC only | 53.06 | 49.62 | 98 | 54.55 | 49.62 | 11 |
| III — 1h — all coins | 52.07 | 51.05 | 4473 | 53.66 | 51.05 | 41 |
| III — 1h — BTC only | 48.15 | 49.37 | 27 | 50.00 | 49.37 | 4 |
| IV — 4h — all coins | 57.55 | 51.98 | 947 | 37.50 | 51.98 | 8 |
| IV — 4h — BTC only | 33.33 | 49.03 | 3 | — | 49.03 | 0 |
| V — 12h — all coins | 69.47 | 53.26 | 452 | 75.00 | 53.26 | 4 |
| V — 12h — BTC only | 33.33 | 49.80 | 3 | — | 49.80 | 0 |
| VI — 1d — all coins | 56.63 | 55.74 | 83 | 0.00 | 55.74 | 1 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 67.39 | 59.84 | 46 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=11); 1h all coins (n=41); 1h BTC only (n=4); 4h all coins (n=8); 4h BTC only (n=0); 12h all coins (n=4); 12h BTC only (n=0); 1d all coins (n=1); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 51.64% against a base of 50.95% (n=213), which is +0.79 percentage points better than WITHOUT (50.85%) and 0.69 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Only one timeframe, 15m, has a usable WITH sample (n=159); there the WITH rate is +1.61 percentage points from WITHOUT. No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a fall, not a turn. The sellers take a breath, the price drifts sideways or bounces a little, and then the same sellers carry it lower again. The shape looks like a rest before the next leg down.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C22 winner1](v2-charts/C22/winner1.png)

Winner 1 — BCH, 15m, 2025-10-10 21:30 UTC. Checklist met: L1 (prior trend), C22-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved -3.02% over the next 4 bars, in the pattern's expected direction (down).

![C22 winner2](v2-charts/C22/winner2.png)

Winner 2 — ETH, 4h, 2025-08-28 20:00 UTC. Checklist met: L1 (prior trend), C22-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved -4.33% over the next 4 bars, in the pattern's expected direction (down).

![C22 loser](v2-charts/C22/loser.png)

Loser — SNX, 4h, 2026-05-07 16:00 UTC. Failed condition(s): L1 (prior trend), C22-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved +3.02% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 51.64% (n=213) against a base of 50.95%, versus 50.85% WITHOUT — a change of +0.79 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C23 — Bullish Tri-Star

![C23 schematic](v2-charts/C23/schematic.png)

Three doji in a downtrend, the middle doji lowest — three sessions of indecision at a bottom. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C23-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C23-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C23-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor** (Bulkowski) [C23-C5]: Middle doji has a BODY below the other two (Bulkowski identification guidelines: 'The middle doji has a body below the other two'). Contract uses the middle LOW (L[i-1] < L[i-2] and < L[i]) — a low test, not a body test.
- **Factor** (Bulkowski) [C23-C6]: Bullish tri-star candles within a third of the yearly high tend to act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.823-825).
- **Factor** (Bulkowski) [C23-C7]: Select tall candles for the best performance (Bulkowski, pp.823-824).
- **Factor** (Bulkowski) [C23-C8]: For the best performance look for the bullish tri-star as part of a downward retracement in an upward price trend (Bulkowski, p.825).

**Nison's conditions:**

- **Gate** (Nison) [C23-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).

As specified, the combined checklist leaves zero qualifying cases pooled (WITH n = 0), so no with-checklist win rate can be quoted — see the table below. The yearly-high location is nearly incompatible with the rest of the checklist: a tri-star at the yearly high after a sustained downtrend, with its low at the 20-bar low, is vanishingly rare.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 51.29 | 49.05 | 5839 | — | 49.05 | 0 |
| II — 15m — all coins | 51.85 | 49.26 | 4434 | — | 49.26 | 0 |
| II — 15m — BTC only | 100.00 | 50.38 | 13 | — | 50.38 | 0 |
| III — 1h — all coins | 50.61 | 48.95 | 988 | — | 48.95 | 0 |
| III — 1h — BTC only | 50.00 | 50.63 | 2 | — | 50.63 | 0 |
| IV — 4h — all coins | 48.08 | 48.02 | 260 | — | 48.02 | 0 |
| IV — 4h — BTC only | 0.00 | 50.97 | 1 | — | 50.97 | 0 |
| V — 12h — all coins | 46.43 | 46.74 | 84 | — | 46.74 | 0 |
| V — 12h — BTC only | — | 50.20 | 0 | — | 50.20 | 0 |
| VI — 1d — all coins | 44.90 | 44.26 | 49 | — | 44.26 | 0 |
| VI — 1d — BTC only | 100.00 | 50.00 | 1 | — | 50.00 | 0 |
| VII — 3d — all coins | 41.67 | 40.16 | 24 | — | 40.16 | 0 |
| VII — 3d — BTC only | — | 51.52 | 0 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m all coins (n=0); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, there is no WITH data at all (WITH n=0), so the checklist cannot be judged from this test: not a single case in 1,000 days of data met the full checklist. WITHOUT the checklist, the pattern won 51.29% of the time against a base of 49.05% (n=5839), which is above the base rate. Nothing here supports using the pattern, with or without its checklist — and because the combined checklist leaves zero qualifying cases, the checklist as specified is untestable for this pattern, not a finding that the pattern fails.
No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C23 winner1](v2-charts/C23/winner1.png)

Winner 1 — RIF, 1h, 2026-01-29 05:00 UTC. This example does NOT meet the final checklist: Failed condition(s): C23-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.), C23-S4 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…). No with-checklist winning example exists under the final checklist, so this shape example is shown instead. Price moved +3.32% over the next 4 bars, in the pattern's expected direction (up).

![C23 winner2](v2-charts/C23/winner2.png)

Winner 2 — SUN, 15m, 2024-08-17 06:00 UTC. This example does NOT meet the final checklist: Failed condition(s): C23-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.), C23-S3 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C23-S4 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…). No with-checklist winning example exists under the final checklist, so this shape example is shown instead. Price moved +2.62% over the next 4 bars, in the pattern's expected direction (up).

![C23 loser](v2-charts/C23/loser.png)

Loser — ANKR, 4h, 2024-10-09 04:00 UTC. Failed condition(s): C23-S1 (max(O[i-1],C[i-1]) < min(O[i-2],C[i-2]) and max(O[i-1],C[i-1]) < min(O[i],C[i])…), C23-S2 (Pattern high sits within the highest third of the prior 365-day high-low range.), C23-S4 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…). Price moved -3.02% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist there are no qualifying cases pooled (n=0), so no with-checklist win rate can be quoted; WITHOUT the checklist the win rate is 51.29% (n=5839) against a base of 49.05%.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook tests the middle doji on its body position relative to the other two dojis; the tested shape tests the middle candle's low and high instead.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C24 — Bearish Tri-Star

![C24 schematic](v2-charts/C24/schematic.png)

Three doji in an uptrend, the middle doji highest — three sessions of indecision at a top. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C24-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C24-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C24-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor** (Bulkowski) [C24-C5]: Middle doji has a BODY above the other two (Bulkowski). Contract uses the middle HIGH (H[i-1] > H[i-2] and > H[i]) — a high test, not a body test.
- **Factor** (Bulkowski) [C24-C6]: Bearish tri-star candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.814-816).
- **Factor** (Bulkowski) [C24-C7]: Select tall candles for the best performance (Bulkowski, pp.814-816).
- **Factor** (Bulkowski) [C24-C8]: For best performance trade the bearish tri-star in an upward retrace of the primary downtrend (Bulkowski, pp.814-816).

**Nison's conditions:**

- **Gate** (Nison) [C24-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 51.30 | 50.95 | 5657 | 54.69 | 50.95 | 64 |
| II — 15m — all coins | 51.17 | 50.74 | 4290 | 54.10 | 50.74 | 61 |
| II — 15m — BTC only | 20.00 | 49.62 | 5 | — | 49.62 | 0 |
| III — 1h — all coins | 49.80 | 51.05 | 988 | 66.67 | 51.05 | 3 |
| III — 1h — BTC only | 50.00 | 49.37 | 6 | — | 49.37 | 0 |
| IV — 4h — all coins | 51.03 | 51.98 | 243 | — | 51.98 | 0 |
| IV — 4h — BTC only | — | 49.03 | 0 | — | 49.03 | 0 |
| V — 12h — all coins | 68.89 | 53.26 | 90 | — | 53.26 | 0 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | 63.64 | 55.74 | 33 | — | 55.74 | 0 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 61.54 | 59.84 | 13 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m all coins (n=61); 15m BTC only (n=0); 1h all coins (n=3); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 54.69% against a base of 50.95% (n=64), a change of +3.39 percentage points from WITHOUT (51.30%). That n is below 100, so the WITH figure is not claimable — it rests on too few cases to trust, whatever the percentage says.
No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C24 winner1](v2-charts/C24/winner1.png)

Winner 1 — PUNDIX, 15m, 2025-03-29 10:30 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C24-S1 (min(O[i-1],C[i-1]) > max(O[i-2],C[i-2]) and min(O[i-1],C[i-1]) > max(O[i],C[i])…), C24-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C24-S3 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C24-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -1.82% over the next 4 bars, in the pattern's expected direction (down).

![C24 winner2](v2-charts/C24/winner2.png)

Winner 2 — GTC, 15m, 2025-05-29 22:15 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C24-S1 (min(O[i-1],C[i-1]) > max(O[i-2],C[i-2]) and min(O[i-1],C[i-1]) > max(O[i],C[i])…), C24-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C24-S3 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C24-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -1.41% over the next 4 bars, in the pattern's expected direction (down).

![C24 loser](v2-charts/C24/loser.png)

Loser — ETH, 4h, 2025-03-23 12:00 UTC. Failed condition(s): C24-S1 (min(O[i-1],C[i-1]) > max(O[i-2],C[i-2]) and min(O[i-1],C[i-1]) > max(O[i],C[i])…), C24-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved +3.09% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 54.69% (n=64) against a base of 50.95%, versus 51.30% WITHOUT — a change of +3.39 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook tests the middle doji on its body position relative to the other two dojis; the tested shape tests the middle candle's low and high instead.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C25 — Bullish Side-by-Side White Lines

![C25 schematic](v2-charts/C25/schematic.png)

Three white candles in an uptrend: the last two have bodies of similar size, open near the same price, and sit above the top of the first candle's body. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

Location check (yearly pair): the two yearly conditions below form ONE check — the pattern passes if EITHER holds (pattern low in the lowest third of the prior 365-day range, or pattern high in the highest third). They are ORed, not ANDed: a pattern cannot sit in both thirds of the yearly range at once.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C25-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C25-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C25-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C25-C5]: Last two candles should have bodies of similar size, open near the same price and above the top of the body of the first white candle (Bulkowski) — that restriction produces a gap between the first candle and the last two, ignoring shadows. Not applied in the test: Gap leg structurally impossible in 24/7 crypto; 'same open' leg vacuous in crypto (O[i] == C[i-1] by construction).
- **Factor** (Bulkowski) [C25-C6]: Bullish side-by-side white lines candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.688-690).
- **Factor** (Bulkowski) [C25-C7]: Select tall candles for the best performance (Bulkowski, pp.688-690).
- **Factor** (Bulkowski) [C25-C8]: Bullish side-by-side white lines within a third of the yearly high tend to act as continuations (Bulkowski, pp.688-690).

**Nison's conditions:**

- **Not tested** (Nison) [C25-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 45.56 | 49.05 | 59762 | 45.58 | 49.05 | 28184 |
| II — 15m — all coins | 44.79 | 49.26 | 42492 | 44.51 | 49.26 | 19707 |
| II — 15m — BTC only | 44.25 | 50.38 | 226 | 50.00 | 50.38 | 106 |
| III — 1h — all coins | 46.85 | 48.95 | 12159 | 47.46 | 48.95 | 5955 |
| III — 1h — BTC only | 42.27 | 50.63 | 97 | 41.46 | 50.63 | 41 |
| IV — 4h — all coins | 49.15 | 48.02 | 3528 | 49.88 | 48.02 | 1624 |
| IV — 4h — BTC only | 50.00 | 50.97 | 22 | 54.55 | 50.97 | 11 |
| V — 12h — all coins | 48.40 | 46.74 | 1000 | 51.77 | 46.74 | 566 |
| V — 12h — BTC only | 62.50 | 50.20 | 8 | 60.00 | 50.20 | 5 |
| VI — 1d — all coins | 47.39 | 44.26 | 403 | 44.31 | 44.26 | 246 |
| VI — 1d — BTC only | 75.00 | 50.00 | 4 | 100.00 | 50.00 | 3 |
| VII — 3d — all coins | 47.22 | 40.16 | 180 | 43.02 | 40.16 | 86 |
| VII — 3d — BTC only | 100.00 | 51.52 | 2 | 100.00 | 51.52 | 1 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=41); 4h BTC only (n=11); 12h BTC only (n=5); 1d BTC only (n=3); 3d all coins (n=86); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 45.58% against a base of 49.05% (n=28184), which is +0.02 percentage points better than WITHOUT (45.56%) and 3.47 percentage points below the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 12h (+3.37 percentage points, n=566), and the weakest is at 1d (-3.08 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a rise, not a turn. The buyers take a breath, the price drifts sideways or dips a little, and then the same buyers carry it higher again. The shape looks like a rest before the next leg up.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C25 winner1](v2-charts/C25/winner1.png)

Winner 1 — SOL, 15m, 2026-03-15 21:45 UTC. Checklist met: L1 (prior trend), C25-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C25-S3 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])). Price moved +2.93% over the next 4 bars, in the pattern's expected direction (up).

![C25 winner2](v2-charts/C25/winner2.png)

Winner 2 — BONK, 15m, 2025-06-29 21:45 UTC. Checklist met: L1 (prior trend), C25-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C25-S3 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])). Price moved +3.01% over the next 4 bars, in the pattern's expected direction (up).

![C25 loser](v2-charts/C25/loser.png)

Loser — FET, 1h, 2024-12-30 19:00 UTC. Failed condition(s): L1 (prior trend), C25-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C25-S4 (Pattern high sits within the highest third of the prior 365-day high-low range.). Price moved -3.01% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 45.58% (n=28184) against a base of 49.05%, versus 45.56% WITHOUT — a change of +0.02 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C26 — Bearish Side-by-Side White Lines

![C26 schematic](v2-charts/C26/schematic.png)

One black candle in a downtrend, then two white candles with bodies of similar size and similar opening prices, both staying below the black candle's body. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C26-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C26-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C26-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C26-C5]: Closing prices of both white candles must remain below the body of the black candle (Bulkowski). Contract does not require this leg.
- **Not tested** (Bulkowski) [C26-C6]: Gap-down leg: the two white candles sit below the black candle with a gap (Bulkowski configuration). Contract adapts to C[i-1] < L[i-2]. Not applied in the test: Textbook gap structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **Factor** (Bulkowski) [C26-C7]: Bearish side-by-side white lines candles with tall upper shadows perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.679-682).
- **Factor** (Bulkowski) [C26-C8]: Select tall candles for the best performance (Bulkowski, pp.679-682).
- **Factor** (Bulkowski) [C26-C9]: Bearish side-by-side white lines within a third of the yearly low tend to act as continuations most often (Bulkowski, pp.679-682).

**Nison's conditions:**

- **Not tested** (Nison) [C26-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 60.74 | 50.95 | 163 | 71.43 | 50.95 | 21 |
| II — 15m — all coins | 60.65 | 50.74 | 155 | 71.43 | 50.74 | 21 |
| II — 15m — BTC only | — | 49.62 | 0 | — | 49.62 | 0 |
| III — 1h — all coins | 62.50 | 51.05 | 8 | — | 51.05 | 0 |
| III — 1h — BTC only | — | 49.37 | 0 | — | 49.37 | 0 |
| IV — 4h — all coins | — | 51.98 | 0 | — | 51.98 | 0 |
| IV — 4h — BTC only | — | 49.03 | 0 | — | 49.03 | 0 |
| V — 12h — all coins | — | 53.26 | 0 | — | 53.26 | 0 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | — | 55.74 | 0 | — | 55.74 | 0 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | — | 59.84 | 0 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m all coins (n=21); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 71.43% against a base of 50.95% (n=21), a change of +10.69 percentage points from WITHOUT (60.74%). That n is below 100, so the WITH figure is not claimable — it rests on too few cases to trust, whatever the percentage says.
No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made.

### Why traders believe it

Traders read this shape as a pause inside a fall, not a turn. The sellers take a breath, the price drifts sideways or bounces a little, and then the same sellers carry it lower again. The shape looks like a rest before the next leg down.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C26 winner1](v2-charts/C26/winner1.png)

Winner 1 — ARK, 15m, 2026-06-04 08:15 UTC. Checklist met: L1 (prior trend), C26-S1 (C[i-1] < C[i-2] and C[i] < C[i-2] (both white candles' closes remain below the black…), C26-S3 (U[i] > median upper shadow of prior 20 bars), C26-S4 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C26-S5 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.83% over the next 4 bars, in the pattern's expected direction (down).

![C26 winner2](v2-charts/C26/winner2.png)

Winner 2 — 1000SATS, 15m, 2025-11-13 16:00 UTC. Checklist met: L1 (prior trend), C26-S1 (C[i-1] < C[i-2] and C[i] < C[i-2] (both white candles' closes remain below the black…), C26-S3 (U[i] > median upper shadow of prior 20 bars), C26-S4 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C26-S5 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.58% over the next 4 bars, in the pattern's expected direction (down).

![C26 loser](v2-charts/C26/loser.png)

Loser — POWR, 15m, 2025-12-09 14:45 UTC. Failed condition(s): L1 (prior trend). Price moved +2.97% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 71.43% (n=21) against a base of 50.95%, versus 60.74% WITHOUT — a change of +10.69 percentage points.

- Small numbers: the pooled WITH sample is only n=86, below 100, so the WITH win rate is not claimable.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook requires both white candles to close below the black candle's body — a leg the tested shape does not have.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C27 — Two Black Gapping Candles

![C27 schematic](v2-charts/C27/schematic.png)

In a downtrend, a gap followed by two black candles, the second with a lower high — sellers gapping down twice. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks inside an existing trend, and the claim is that when you see it, the trend is more likely to continue than to turn.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C27-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C27-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C27-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C27-C5]: Bulkowski counts this as a TWO-line pattern ('Number of candle lines: Two') — a price gap followed by two black candles — while the contract is a THREE-candle pattern (LONG first candle + two gapping candles). The contract's first LONG candle is the candle before the gap in Bulkowski's reading. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Gate** (Bulkowski) [C27-C6]: Second black candle should have a high below the prior candle's high (Bulkowski). Contract requires a lower close and lower low, not a lower high.
- **Factor** (Bulkowski) [C27-C7]: Two black gapping candles that appear within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.848-850).
- **Factor** (Bulkowski) [C27-C8]: Select tall candles for the best performance (Bulkowski, p.848).
- **Factor** (Bulkowski) [C27-C9]: For the best performance, trade the two black gapping candles when the primary trend is downward (Bulkowski, p.850).

**Nison's conditions:**

- **Not tested** (Nison) [C27-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 45.98 | 50.95 | 276092 | 43.88 | 50.95 | 80576 |
| II — 15m — all coins | 45.48 | 50.74 | 201123 | 43.41 | 50.74 | 57022 |
| II — 15m — BTC only | 45.60 | 49.62 | 1158 | 43.24 | 49.62 | 222 |
| III — 1h — all coins | 47.23 | 51.05 | 52639 | 44.76 | 51.05 | 16393 |
| III — 1h — BTC only | 43.68 | 49.37 | 261 | 36.84 | 49.37 | 57 |
| IV — 4h — all coins | 48.44 | 51.98 | 14024 | 45.65 | 51.98 | 4655 |
| IV — 4h — BTC only | 46.03 | 49.03 | 63 | 60.00 | 49.03 | 10 |
| V — 12h — all coins | 44.19 | 53.26 | 5096 | 38.58 | 53.26 | 1506 |
| V — 12h — BTC only | 50.00 | 49.80 | 28 | 80.00 | 49.80 | 5 |
| VI — 1d — all coins | 46.46 | 55.74 | 2654 | 54.90 | 55.74 | 776 |
| VI — 1d — BTC only | 28.57 | 50.00 | 14 | 60.00 | 50.00 | 5 |
| VII — 3d — all coins | 61.33 | 59.84 | 556 | 58.93 | 59.84 | 224 |
| VII — 3d — BTC only | 33.33 | 48.48 | 3 | 0.00 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=57); 4h BTC only (n=10); 12h BTC only (n=5); 1d BTC only (n=5); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 43.88% against a base of 50.95% (n=80576), which is -2.10 percentage points worse than WITHOUT (45.98%) and -7.07 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+8.44 percentage points, n=776), and the weakest is at 12h (-5.61 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as a pause inside a fall, not a turn. The sellers take a breath, the price drifts sideways or bounces a little, and then the same sellers carry it lower again. The shape looks like a rest before the next leg down.

That story is easy to believe, because trends do pause and resume. The question this chapter tests is whether this particular shape marks a real pause-and-resume more often than chance — and the table above is the answer, not the story.

### Three real examples

![C27 winner1](v2-charts/C27/winner1.png)

Winner 1 — ETH, 1h, 2026-02-05 12:00 UTC. Checklist met: L1 (prior trend), C27-S2 (H[i] < H[i-1]), C27-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C27-S4 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C27-S5 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved -3.16% over the next 4 bars, in the pattern's expected direction (down).

![C27 winner2](v2-charts/C27/winner2.png)

Winner 2 — FLOKI, 1h, 2025-04-06 18:00 UTC. Checklist met: L1 (prior trend), C27-S2 (H[i] < H[i-1]), C27-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C27-S4 (max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])), C27-S5 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)). Price moved -3.00% over the next 4 bars, in the pattern's expected direction (down).

![C27 loser](v2-charts/C27/loser.png)

Loser — HBAR, 4h, 2026-01-20 12:00 UTC. Failed condition(s): C27-S2 (H[i] < H[i-1]). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 43.88% (n=80576) against a base of 50.95%, versus 45.98% WITHOUT — a change of -2.10 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook counts this as two lines (a gap followed by two black candles); the shape tested here is three candles, adding a preceding long candle. The textbook also requires the second black candle to have a lower high; the tested shape requires a lower close and lower low instead.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C28 — Bearish Meeting Lines

![C28 schematic](v2-charts/C28/schematic.png)

Two tall candles in an uptrend — a tall white candle then a tall black candle — whose closes meet at near the same price. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

Location check (yearly pair): the two yearly conditions below form ONE check — the pattern passes if EITHER holds (pattern low in the lowest third of the prior 365-day range, or pattern high in the highest third). They are ORed, not ANDed: a pattern cannot sit in both thirds of the yearly range at once.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C28-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C28-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C28-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C28-C5]: Closes of the two candles should be 'near' one another — Bulkowski leaves 'near' undefined ('whatever that means'). Contract's |C[i]-C[i-1]| <= 0.1*B(i-1) is an operationalisation, not a textbook threshold. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C28-C6]: Bearish meeting lines candles that appear within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.573-576).
- **Factor** (Bulkowski) [C28-C7]: Bearish meeting lines in a bear market within a third of the yearly high act as continuations most often (Bulkowski, pp.573-576).
- **Not tested** (Bulkowski) [C28-C8]: A lower close the day after the bearish meeting lines candle completes suggests a reversal 67% to 70% of the time (Bulkowski, p.575). Not applied in the test: Bulkowski trading tidbit (thepatternsite.com/MeetingLinesBear.html, p.575); added v2 after live-page verification 2026-11-29.

**Nison's conditions:**

- **Gate** (Nison) [C28-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 51.45 | 50.95 | 2513 | 51.36 | 50.95 | 1511 |
| II — 15m — all coins | 50.92 | 50.74 | 2339 | 51.14 | 50.74 | 1443 |
| II — 15m — BTC only | 100.00 | 49.62 | 1 | — | 49.62 | 0 |
| III — 1h — all coins | 57.25 | 51.05 | 138 | 56.45 | 51.05 | 62 |
| III — 1h — BTC only | — | 49.37 | 0 | — | 49.37 | 0 |
| IV — 4h — all coins | 57.69 | 51.98 | 26 | 40.00 | 51.98 | 5 |
| IV — 4h — BTC only | — | 49.03 | 0 | — | 49.03 | 0 |
| V — 12h — all coins | 100.00 | 53.26 | 6 | — | 53.26 | 0 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | 33.33 | 55.74 | 3 | 100.00 | 55.74 | 1 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 100.00 | 59.84 | 1 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=0); 1h all coins (n=62); 1h BTC only (n=0); 4h all coins (n=5); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=1); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 51.36% against a base of 50.95% (n=1511), which is -0.09 percentage points worse than WITHOUT (51.45%) and +0.41 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Only one timeframe, 15m, has a usable WITH sample (n=1443); there the WITH rate is +0.22 percentage points from WITHOUT. No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C28 winner1](v2-charts/C28/winner1.png)

Winner 1 — FLOKI, 15m, 2026-09-04 09:45 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C28-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.48% over the next 4 bars, in the pattern's expected direction (down).

![C28 winner2](v2-charts/C28/winner2.png)

Winner 2 — STEEM, 1h, 2026-03-01 01:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C28-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.81% over the next 4 bars, in the pattern's expected direction (down).

![C28 loser](v2-charts/C28/loser.png)

Loser — BNT, 4h, 2026-06-15 00:00 UTC. Failed condition(s): L1 (prior trend), C28-S3 (Pattern high sits within the highest third of the prior 365-day high-low range AND…). Price moved +3.50% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 51.36% (n=1511) against a base of 50.95%, versus 51.45% WITHOUT — a change of -0.09 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C29 — High-Wave Candle

![C29 schematic](v2-charts/C29/schematic.png)

One small-bodied candle with tall upper and lower shadows (at least twice the body) — indecision, no direction implied. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of no particular direction over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks. This pattern is a particular arrangement of those bodies and wicks, and the claim is not about direction at all — it is that the market is undecided, so the next move should be small.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C29-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C29-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C29-C4]: Confirmation candle does not apply. This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C29-C5]: Body is not a doji — opening and closing prices must be more than a few pennies apart (Bulkowski). Contract uses SMALL + wicks >= 2x body, which already excludes a doji-sized body in practice. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C29-C6]: High-wave candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.412-414).
- **Factor** (Bulkowski) [C29-C7]: Breakouts below the 50-trading-day moving average tend to outperform (Bulkowski, pp.412-414).
- **Not tested** (Bulkowski) [C29-C8]: High-wave candles confirmed by an opening gap tend to perform best (Bulkowski, pp.412-414). Not applied in the test: Bulkowski trading tidbit; a gap confirmation, structurally impossible in 24/7 crypto (open == prior close) — recorded, not applied.

**Nison's conditions:**

- **Not tested** (Nison) [C29-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT up% | WITHOUT down% | WITHOUT base up% | WITHOUT base down% | WITHOUT n | WITH up% | WITH down% | WITH base up% | WITH base down% | WITH n |
| I — Pooled, all coins | 48.92 | 51.08 | 49.05 | 50.95 | 2850579 | 50.09 | 49.91 | 49.05 | 50.95 | 860951 |
| II — 15m — all coins | 49.25 | 50.75 | 49.26 | 50.74 | 1973748 | 50.60 | 49.40 | 49.26 | 50.74 | 561064 |
| II — 15m — BTC only | 50.33 | 49.67 | 50.38 | 49.62 | 9670 | 50.41 | 49.59 | 50.38 | 49.62 | 1595 |
| III — 1h — all coins | 48.79 | 51.21 | 48.95 | 51.05 | 613722 | 50.30 | 49.70 | 48.95 | 51.05 | 195570 |
| III — 1h — BTC only | 50.65 | 49.35 | 50.63 | 49.37 | 3017 | 52.72 | 47.28 | 50.63 | 49.37 | 514 |
| IV — 4h — all coins | 48.07 | 51.93 | 48.02 | 51.98 | 169855 | 49.05 | 50.95 | 48.02 | 51.98 | 64044 |
| IV — 4h — BTC only | 51.38 | 48.62 | 50.97 | 49.03 | 833 | 58.06 | 41.94 | 50.97 | 49.03 | 155 |
| V — 12h — all coins | 46.01 | 53.99 | 46.74 | 53.26 | 57272 | 47.07 | 52.93 | 46.74 | 53.26 | 23427 |
| V — 12h — BTC only | 40.56 | 59.44 | 50.20 | 49.80 | 286 | 33.96 | 66.04 | 50.20 | 49.80 | 53 |
| VI — 1d — all coins | 42.36 | 57.64 | 44.26 | 55.74 | 27370 | 39.03 | 60.97 | 44.26 | 55.74 | 12169 |
| VI — 1d — BTC only | 48.98 | 51.02 | 50.00 | 50.00 | 147 | 57.50 | 42.50 | 50.00 | 50.00 | 40 |
| VII — 3d — all coins | 39.61 | 60.39 | 40.16 | 59.84 | 8612 | 39.06 | 60.94 | 40.16 | 59.84 | 4677 |
| VII — 3d — BTC only | 50.00 | 50.00 | 51.52 | 48.48 | 36 | 44.44 | 55.56 | 51.52 | 48.48 | 9 |

Any WITH cell with n below 100 is not claimable: 12h BTC only (n=53); 1d BTC only (n=40); 3d BTC only (n=9).

Pooled, WITH the checklist the up share is 50.09% against a base up share of 49.05% (n=860951), versus 48.92% WITHOUT — a change of +1.17 percentage points. The up share sits 1.04 percentage points above the base rate — a small tilt up, not indecision in the strict sense, but far from a usable signal.
Across timeframes, the largest WITH change in the up share on a usable sample is at 1h (+1.51 percentage points, n=195570), and the weakest is at 1d (-3.33 percentage points). No timeframe moves the up share far from the base rate.

### Why traders believe it

Traders read this shape as indecision. Buyers pushed one way, sellers pushed the other, and by the close neither side had won — the price ended almost where it started. The shape looks like a market that cannot decide.

That story is easy to believe, because indecision is real and markets do stall. The question this chapter tests is whether this particular shape really marks a stall — a small move afterwards — more often than chance. For a neutral pattern there is no direction to be right about, only the size of what follows, and the table above is the answer, not the story.

### Three real examples

![C29 winner1](v2-charts/C29/winner1.png)

Winner 1 — ETH, 15m, 2026-09-01 20:15 UTC. Checklist met: C29-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C29-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). The winner is chosen by the size of the move: the price moved only 0.22% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C29 winner2](v2-charts/C29/winner2.png)

Winner 2 — BTC, 1h, 2026-09-02 18:00 UTC. Checklist met: C29-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C29-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). The winner is chosen by the size of the move: the price moved only 0.44% in absolute terms over the next 4 bars — a small move, in line with indecision.

![C29 loser](v2-charts/C29/loser.png)

Loser — XLM, 4h, 2024-08-07 00:00 UTC. Failed condition(s): C29-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). This pattern has no direction, so the loser is chosen by the size of the move: the price moved 3.56% in absolute terms over the next 4 bars — a large move, so the shape did not mark indecision.

### Caveats

- What the table actually shows: after this shape, the up share is 50.09% with the checklist and 48.92% without it, against a base up share of 49.05% — essentially the ordinary odds, with no direction to be right about.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C30 — Long White Line

![C30 schematic](v2-charts/C30/schematic.png)

One tall white candle with shadows shorter than the body — a single long day, no trend or follow-through condition in the textbook. As described by Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C30-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C30-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C30-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C30-C5]: Body at least three times taller than the average body height over the last 2 or 3 weeks, with shadows shorter than the body (Bulkowski). Contract's LONG is body >= 2x median body of prior 20 candles — a different threshold and window. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C30-C6]: Long white line candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.499-501).
- **Factor** (Bulkowski) [C30-C7]: Long white line candles taller than the median show price moving almost twice as far after the breakout (Bulkowski, pp.499-501).
- **Factor** (Bulkowski) [C30-C8]: Breakouts below the 50-trading-day moving average tend to outperform (Bulkowski, pp.499-501).

**Nison's conditions:**

- **Not tested** (Nison) [C30-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 45.68 | 49.05 | 2859486 | 47.26 | 49.05 | 510972 |
| II — 15m — all coins | 45.54 | 49.26 | 2130272 | 47.08 | 49.26 | 368849 |
| II — 15m — BTC only | 47.85 | 50.38 | 9949 | 49.12 | 50.38 | 967 |
| III — 1h — all coins | 46.27 | 48.95 | 531400 | 49.01 | 48.95 | 98636 |
| III — 1h — BTC only | 48.46 | 50.63 | 2726 | 49.64 | 50.63 | 278 |
| IV — 4h — all coins | 46.53 | 48.02 | 132889 | 46.96 | 48.02 | 27751 |
| IV — 4h — BTC only | 49.59 | 50.97 | 736 | 51.22 | 50.97 | 82 |
| V — 12h — all coins | 45.51 | 46.74 | 40597 | 44.13 | 46.74 | 8935 |
| V — 12h — BTC only | 54.20 | 50.20 | 238 | 63.33 | 50.20 | 30 |
| VI — 1d — all coins | 40.09 | 44.26 | 18772 | 34.83 | 44.26 | 4947 |
| VI — 1d — BTC only | 46.96 | 50.00 | 115 | 27.27 | 50.00 | 11 |
| VII — 3d — all coins | 41.94 | 40.16 | 5556 | 41.21 | 40.16 | 1854 |
| VII — 3d — BTC only | 69.23 | 51.52 | 26 | 66.67 | 51.52 | 3 |

Any WITH cell with n below 100 is not claimable: 4h BTC only (n=82); 12h BTC only (n=30); 1d BTC only (n=11); 3d BTC only (n=3).

Pooled, WITH the checklist the win rate is 47.26% against a base of 49.05% (n=510972), which is +1.58 percentage points better than WITHOUT (45.68%) and 1.79 percentage points below the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+2.74 percentage points, n=98636), and the weakest is at 1d (-5.26 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C30 winner1](v2-charts/C30/winner1.png)

Winner 1 — PEPE, 1h, 2025-03-31 10:00 UTC. Checklist met: C30-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C30-S3 (R[i] > median(R[i-20..i-1])), C30-S4 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C30 winner2](v2-charts/C30/winner2.png)

Winner 2 — DOGE, 4h, 2026-09-17 12:00 UTC. Checklist met: C30-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C30-S3 (R[i] > median(R[i-20..i-1])), C30-S4 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C30 loser](v2-charts/C30/loser.png)

Loser — PEPE, 15m, 2025-12-08 16:30 UTC. Failed condition(s): C30-S4 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.26% (n=510972) against a base of 49.05%, versus 45.68% WITHOUT — a change of +1.58 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook requires a body at least three times the average body height over two to three weeks; the tested shape uses a looser bar (twice the median body over 20 bars). The textbook also treats this as a continuation pattern, while this chapter's classification treats it as a bullish pattern.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C31 — Long Black Line

![C31 schematic](v2-charts/C31/schematic.png)

One tall black candle with shadows shorter than the body — a single long day, no trend or follow-through condition in the textbook. As described by Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Not tested** (Bulkowski) [C31-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe. No such condition is stated for this pattern in the sources checked.
- **Not tested** (Bulkowski) [C31-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C31-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C31-C5]: Body three times the average body height of recent candles, with shadows shorter than the body (Bulkowski). Contract's LONG is body >= 2x median body of prior 20 candles — a different threshold and window. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C31-C6]: Long black line candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.490-493).
- **Not tested** (Bulkowski) [C31-C7]: Upward breakouts that reverse an existing downtrend tend to do well (Bulkowski, pp.490-493). Not applied in the test: Bulkowski trading tidbit; a post-pattern breakout-direction observation.

**Nison's conditions:**

- **Not tested** (Nison) [C31-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). No such condition is stated for this pattern in the sources checked.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 47.63 | 50.95 | 2906168 | 47.39 | 50.95 | 1718656 |
| II — 15m — all coins | 47.12 | 50.74 | 2142803 | 46.72 | 50.74 | 1270228 |
| II — 15m — BTC only | 46.94 | 49.62 | 9967 | 46.23 | 49.62 | 3260 |
| III — 1h — all coins | 48.18 | 51.05 | 546561 | 48.52 | 51.05 | 319805 |
| III — 1h — BTC only | 47.34 | 49.37 | 2744 | 48.24 | 49.37 | 881 |
| IV — 4h — all coins | 50.23 | 51.98 | 140765 | 49.94 | 51.98 | 83314 |
| IV — 4h — BTC only | 50.26 | 49.03 | 772 | 50.40 | 49.03 | 248 |
| V — 12h — all coins | 51.32 | 53.26 | 47336 | 51.64 | 53.26 | 27651 |
| V — 12h — BTC only | 49.59 | 49.80 | 244 | 55.17 | 49.80 | 87 |
| VI — 1d — all coins | 55.48 | 55.74 | 22119 | 54.42 | 55.74 | 13682 |
| VI — 1d — BTC only | 49.57 | 50.00 | 117 | 51.35 | 50.00 | 37 |
| VII — 3d — all coins | 58.90 | 59.84 | 6584 | 60.87 | 59.84 | 3976 |
| VII — 3d — BTC only | 52.94 | 48.48 | 34 | 70.00 | 48.48 | 10 |

Any WITH cell with n below 100 is not claimable: 12h BTC only (n=87); 1d BTC only (n=37); 3d BTC only (n=10).

Pooled, WITH the checklist the win rate is 47.39% against a base of 50.95% (n=1718656), which is -0.24 percentage points worse than WITHOUT (47.63%) and -3.56 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 3d (+1.97 percentage points, n=3976), and the weakest is at 1d (-1.06 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C31 winner1](v2-charts/C31/winner1.png)

Winner 1 — BTC, 12h, 2026-05-26 12:00 UTC. Checklist met: C31-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.05% over the next 4 bars, in the pattern's expected direction (down).

![C31 winner2](v2-charts/C31/winner2.png)

Winner 2 — BTC, 1d, 2026-03-26 00:00 UTC. Checklist met: C31-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.94% over the next 4 bars, in the pattern's expected direction (down).

![C31 loser](v2-charts/C31/loser.png)

Loser — BTC, 4h, 2024-11-06 04:00 UTC. Failed condition(s): C31-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 47.39% (n=1718656) against a base of 50.95%, versus 47.63% WITHOUT — a change of -0.24 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook requires a body at least three times the average body height over two to three weeks; the tested shape uses a looser bar (twice the median body over 20 bars). The textbook also treats this as a continuation pattern, while this chapter's classification treats it as a bearish pattern.
- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C32 — Three Identical Crows

![C32 schematic](v2-charts/C32/schematic.png)

Three tall black candles in an uptrend, each opening near the prior candle's close and closing in the lower 10% of its range, with successively lower closes. As described by Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C32-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Factor** (Bulkowski) [C32-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars.
- **Gate — confirmation, after completion** (Bulkowski) [C32-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Gate** (Bulkowski) [C32-C5]: Pattern is composed of three opening black marubozu candles — tall black candles with no upper shadows (Bulkowski example). Contract does not require the no-upper-shadow leg.
- **Not tested** (Bulkowski) [C32-C6]: Some sources require each candle to be similar in size, but Bulkowski explicitly does NOT impose that restriction ('this one is rare enough without that restriction'). Do not add a similar-size condition. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C32-C7]: Breakouts below the 50-trading-day moving average lead to the best performance in most, but not all, market conditions and breakout directions (Bulkowski, p.433).
- **Not tested** (Bulkowski) [C32-C8]: In an uptrend leading to the identical three crows pattern, expect a downward breakout but a quick recovery (Bulkowski, p.432). Not applied in the test: Bulkowski trading tidbit; a post-pattern direction observation (downward breakout, then a quick recovery).

**Nison's conditions:**

- **Gate** (Nison) [C32-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 58.64 | 50.95 | 191 | 50.00 | 50.95 | 2 |
| II — 15m — all coins | 55.56 | 50.74 | 144 | 50.00 | 50.74 | 2 |
| II — 15m — BTC only | — | 49.62 | 0 | — | 49.62 | 0 |
| III — 1h — all coins | 69.70 | 51.05 | 33 | — | 51.05 | 0 |
| III — 1h — BTC only | — | 49.37 | 0 | — | 49.37 | 0 |
| IV — 4h — all coins | 66.67 | 51.98 | 6 | — | 51.98 | 0 |
| IV — 4h — BTC only | — | 49.03 | 0 | — | 49.03 | 0 |
| V — 12h — all coins | 100.00 | 53.26 | 2 | — | 53.26 | 0 |
| V — 12h — BTC only | — | 49.80 | 0 | — | 49.80 | 0 |
| VI — 1d — all coins | 50.00 | 55.74 | 2 | — | 55.74 | 0 |
| VI — 1d — BTC only | — | 50.00 | 0 | — | 50.00 | 0 |
| VII — 3d — all coins | 50.00 | 59.84 | 4 | — | 59.84 | 0 |
| VII — 3d — BTC only | — | 48.48 | 0 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m all coins (n=2); 15m BTC only (n=0); 1h all coins (n=0); 1h BTC only (n=0); 4h all coins (n=0); 4h BTC only (n=0); 12h all coins (n=0); 12h BTC only (n=0); 1d all coins (n=0); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 50.00% against a base of 50.95% (n=2), a change of -8.64 percentage points from WITHOUT (58.64%). That n is below 100, so the WITH figure is not claimable — it rests on too few cases to trust, whatever the percentage says.
No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C32 winner1](v2-charts/C32/winner1.png)

Winner 1 — NMR, 15m, 2026-11-23 06:30 UTC. This example does NOT meet the final checklist: Failed condition(s): C32-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). No qualifying with-checklist winning example was found to replace this chart in the search, so the earlier shape example is shown instead. Price moved -1.85% over the next 4 bars, in the pattern's expected direction (down).

![C32 winner2](v2-charts/C32/winner2.png)

Winner 2 — FLUX, 15m, 2026-08-01 17:00 UTC. Checklist met: L1 (prior trend), L2 (volume above the 20-bar median), L3 (location near the recent low or high), C32-S1 (U[k] = 0 (no upper shadow) with B[k] LONG and bearish for k = i-2, i-1, i (three…), C32-S3 (C[i] < EMA50 of closes (50-bar exponential moving average)). Price moved -0.76% over the next 4 bars, in the pattern's expected direction (down).

![C32 loser](v2-charts/C32/loser.png)

Loser — INJ, 1h, 2024-03-05 00:00 UTC. Failed condition(s): L2 (volume above the 20-bar median), L3 (location near the recent low or high), C32-S1 (U[k] = 0 (no upper shadow) with B[k] LONG and bearish for k = i-2, i-1, i (three…). Price moved +3.07% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 50.00% (n=2) against a base of 50.95%, versus 58.64% WITHOUT — a change of -8.64 percentage points.

- Small numbers: the pooled WITH sample is only n=4, below 100, so the WITH win rate is not claimable.
- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition note: the textbook example is three opening black marubozu candles with no upper shadows; the tested shape has no no-upper-shadow leg.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C33 — White Hammer

![C33 schematic](v2-charts/C33/schematic.png)

One small white-bodied candle at the bottom of a downtrend, with a long lower shadow (at least 2-3x the body) and little or no upper shadow. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C33-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C33-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C33-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor** (Bulkowski) [C33-C5]: Trade white-bodied hammers for the best performance (Bulkowski, Encyclopedia of Candlestick Charts, p.353). The white body is the whole distinction of C33 from the colour-blind hammer.
- **Factor** (Bulkowski) [C33-C6]: Hammers within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.351-353).
- **Variant only — not in the WITH checklist** (Bulkowski) [C33-C7]: Hammers within a third of the yearly high frequently act as reversals (Bulkowski, pp.351-353). This reading contradicts the main checklist and is tested separately as a variant arm (see below), not ANDed into WITH.

**Nison's conditions:**

- **Factor** (Nison) [C33-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).

Contradiction in the sources: the same shape near the yearly high is also described as acting as a reversal — the opposite direction to the main test. Tested separately as a variant arm (enter short at the yearly high), it wins 48.37% down (n=2084) against a 50.95% base, so the reversal reading loses: hammers at the yearly high go up more often than the base down rate. The variant arm is not part of the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 49.09 | 49.05 | 310920 | 50.01 | 49.05 | 95150 |
| II — 15m — all coins | 49.00 | 49.26 | 224647 | 50.14 | 49.26 | 70477 |
| II — 15m — BTC only | 49.70 | 50.38 | 1328 | 45.25 | 50.38 | 221 |
| III — 1h — all coins | 49.53 | 48.95 | 62557 | 49.76 | 48.95 | 18492 |
| III — 1h — BTC only | 52.94 | 50.63 | 340 | 55.88 | 50.63 | 68 |
| IV — 4h — all coins | 50.39 | 48.02 | 15546 | 49.35 | 48.02 | 4294 |
| IV — 4h — BTC only | 44.64 | 50.97 | 112 | 48.00 | 50.97 | 25 |
| V — 12h — all coins | 49.14 | 46.74 | 5059 | 52.75 | 46.74 | 1183 |
| V — 12h — BTC only | 51.85 | 50.20 | 27 | 0.00 | 50.20 | 3 |
| VI — 1d — all coins | 41.71 | 44.26 | 2172 | 39.59 | 44.26 | 538 |
| VI — 1d — BTC only | 55.56 | 50.00 | 9 | 66.67 | 50.00 | 3 |
| VII — 3d — all coins | 38.02 | 40.16 | 939 | 52.41 | 40.16 | 166 |
| VII — 3d — BTC only | 0.00 | 51.52 | 1 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=68); 4h BTC only (n=25); 12h BTC only (n=3); 1d BTC only (n=3); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 50.01% against a base of 49.05% (n=95150), which is +0.92 percentage points better than WITHOUT (49.09%) and 0.96 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 3d (+14.39 percentage points, n=166), and the weakest is at 1d (-2.12 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C33 winner1](v2-charts/C33/winner1.png)

Winner 1 — OP, 15m, 2026-09-23 01:45 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C33-S1 (C[i] > O[i]), C33-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C33 winner2](v2-charts/C33/winner2.png)

Winner 2 — BNB, 12h, 2026-02-19 12:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C33-S1 (C[i] > O[i]), C33-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +2.93% over the next 4 bars, in the pattern's expected direction (up).

![C33 loser](v2-charts/C33/loser.png)

Loser — SEI, 4h, 2024-05-28 16:00 UTC. Failed condition(s): L1 (prior trend), C33-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 50.01% (n=95150) against a base of 49.05%, versus 49.09% WITHOUT — a change of +0.92 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C34 — Black Hammer

![C34 schematic](v2-charts/C34/schematic.png)

One small black-bodied candle at the bottom of a downtrend, with a long lower shadow (at least 2-3x the body) and little or no upper shadow — the weaker hammer colour. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C34-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C34-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C34-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Factor** (Bulkowski) [C34-C6]: Black hammers within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.351-353, as for the hammer generally).
- **Variant only — not in the WITH checklist** (Bulkowski) [C34-C7]: Black hammers within a third of the yearly high frequently act as reversals (Bulkowski, pp.351-353). This reading contradicts the main checklist and is tested separately as a variant arm (see below), not ANDed into WITH.

**Nison's conditions:**

- **Factor** (Nison) [C34-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Factor** (Nison) [C34-C5]: Nison: hammer colour matters less than shape; the black version is the weaker of the two (definitions file §4, C34 note, summarising Nison). Bulkowski's tidbit is to trade white-bodied hammers for best performance — the black hammer is the complement.

Contradiction in the sources: the same shape near the yearly high is also described as acting as a reversal — the opposite direction to the main test. Tested separately as a variant arm (enter short at the yearly high), it wins 48.69% down (n=2200) against a 50.95% base, so the reversal reading loses: hammers at the yearly high go up more often than the base down rate. The variant arm is not part of the WITH column.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 50.55 | 49.05 | 343699 | 51.12 | 49.05 | 108911 |
| II — 15m — all coins | 50.65 | 49.26 | 245406 | 51.19 | 49.26 | 79392 |
| II — 15m — BTC only | 52.76 | 50.38 | 1285 | 52.23 | 50.38 | 224 |
| III — 1h — all coins | 50.82 | 48.95 | 70182 | 51.68 | 48.95 | 21282 |
| III — 1h — BTC only | 52.05 | 50.63 | 317 | 52.46 | 50.63 | 61 |
| IV — 4h — all coins | 49.35 | 48.02 | 17954 | 50.08 | 48.02 | 5306 |
| IV — 4h — BTC only | 58.97 | 50.97 | 78 | 45.45 | 50.97 | 11 |
| V — 12h — all coins | 53.43 | 46.74 | 6012 | 55.23 | 46.74 | 1778 |
| V — 12h — BTC only | 37.93 | 50.20 | 29 | 83.33 | 50.20 | 6 |
| VI — 1d — all coins | 42.99 | 44.26 | 3008 | 37.14 | 44.26 | 894 |
| VI — 1d — BTC only | 50.00 | 50.00 | 10 | 25.00 | 50.00 | 4 |
| VII — 3d — all coins | 36.76 | 40.16 | 1137 | 23.94 | 40.16 | 259 |
| VII — 3d — BTC only | 0.00 | 51.52 | 3 | 0.00 | 51.52 | 2 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=61); 4h BTC only (n=11); 12h BTC only (n=6); 1d BTC only (n=4); 3d BTC only (n=2).

Pooled, WITH the checklist the win rate is 51.12% against a base of 49.05% (n=108911), which is +0.57 percentage points better than WITHOUT (50.55%) and 2.07 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 12h (+1.80 percentage points, n=1778), and the weakest is at 3d (-12.82 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C34 winner1](v2-charts/C34/winner1.png)

Winner 1 — SOL, 1h, 2026-01-08 14:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C34-S1 (C[i] < O[i]), C34-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.01% over the next 4 bars, in the pattern's expected direction (up).

![C34 winner2](v2-charts/C34/winner2.png)

Winner 2 — SOL, 4h, 2026-07-13 20:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C34-S1 (C[i] < O[i]), C34-S2 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved +3.16% over the next 4 bars, in the pattern's expected direction (up).

![C34 loser](v2-charts/C34/loser.png)

Loser — XLM, 1d, 2025-12-21 00:00 UTC. Failed condition(s): L3 (location near the recent low or high). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 51.12% (n=108911) against a base of 49.05%, versus 50.55% WITHOUT — a change of +0.57 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C35 — White Inverted Hammer

![C35 schematic](v2-charts/C35/schematic.png)

One small white-bodied candle at the bottom of a downtrend, with a long upper shadow (at least 2x the body) and little or no lower shadow. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C35-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C35-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C35-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C35-C5]: Bulkowski defines the inverted hammer as a TWO-line pattern: a tall black candle closing near its low, then a short candle with a tall upper shadow and little or no lower shadow, which cannot be a doji and opens below the first candle's close (Bulkowski, via trademomentum.org/wolfgpt.app summaries of thepatternsite.com). The contract's C35 is the single-candle second line only. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C35-C7]: Inverted hammer candles with tall shadows often perform well (Bulkowski, pp.359-360).
- **Gate** (Bulkowski) [C35-C8]: Identification: the second candle cannot be a doji (Bulkowski, identification guidelines).

**Nison's conditions:**

- **Gate** (Nison) [C35-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Factor** (Nison) [C35-C6]: Colour: a green/white inverted hammer is generally read as slightly stronger than a red/black one (buyers kept a small edge into the close); colour matters less than context (Vantage Markets / trademomentum.org summaries of Nison/Bulkowski).

Contradictions in the sources: first, whether a white inverted hammer near the yearly low is a reversal or a continuation — the same occurrences read long win 51.18% up against a 49.05% base (n=90,006), while the same occurrences read short win only 48.82% down against a 50.95% base, so the reversal reading wins pooled, though the continuation reading wins on the 4h, 12h and 3d timeframes. Second, whether it is a reversal after a decline or a retrace in an uptrend — the reversal reading wins 50.72% up and the retrace reading 50.34% up, a dead heat, so the two readings cannot be separated in this data.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 49.68 | 49.05 | 325363 | 50.72 | 49.05 | 149195 |
| II — 15m — all coins | 50.15 | 49.26 | 233228 | 50.96 | 49.26 | 116354 |
| II — 15m — BTC only | 50.97 | 50.38 | 1085 | 52.65 | 50.38 | 547 |
| III — 1h — all coins | 49.87 | 48.95 | 65738 | 50.76 | 48.95 | 27394 |
| III — 1h — BTC only | 54.29 | 50.63 | 210 | 58.33 | 50.63 | 96 |
| IV — 4h — all coins | 46.94 | 48.02 | 16072 | 45.17 | 48.02 | 4113 |
| IV — 4h — BTC only | 46.81 | 50.97 | 47 | 40.00 | 50.97 | 10 |
| V — 12h — all coins | 41.80 | 46.74 | 5997 | 43.72 | 46.74 | 860 |
| V — 12h — BTC only | 73.68 | 50.20 | 19 | 66.67 | 50.20 | 3 |
| VI — 1d — all coins | 42.57 | 44.26 | 3136 | 50.00 | 44.26 | 394 |
| VI — 1d — BTC only | 50.00 | 50.00 | 6 | 66.67 | 50.00 | 3 |
| VII — 3d — all coins | 41.53 | 40.16 | 1192 | 46.25 | 40.16 | 80 |
| VII — 3d — BTC only | 100.00 | 51.52 | 5 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=96); 4h BTC only (n=10); 12h BTC only (n=3); 1d BTC only (n=3); 3d all coins (n=80); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 50.72% against a base of 49.05% (n=149195), which is +1.04 percentage points better than WITHOUT (49.68%) and 1.67 percentage points above the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1d (+7.43 percentage points, n=394), and the weakest is at 4h (-1.77 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C35 winner1](v2-charts/C35/winner1.png)

Winner 1 — FET, 15m, 2024-11-28 03:45 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C35-S2 (C[i] > O[i]), C35-S3 (U[i] > median upper shadow of prior 20 bars), C35-S4 (B[i] > 0.10 x R[i]). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C35 winner2](v2-charts/C35/winner2.png)

Winner 2 — BNB, 1h, 2025-02-28 11:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C35-S2 (C[i] > O[i]), C35-S3 (U[i] > median upper shadow of prior 20 bars), C35-S4 (B[i] > 0.10 x R[i]). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C35 loser](v2-charts/C35/loser.png)

Loser — STRK, 12h, 2026-03-24 00:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high). Price moved -3.01% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 50.72% (n=149195) against a base of 49.05%, versus 49.68% WITHOUT — a change of +1.04 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook inverted hammer is a two-line pattern — a tall black candle first, then the inverted-hammer candle. The shape tested here is the single candle only.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C36 — Black Shooting Star

![C36 schematic](v2-charts/C36/schematic.png)

One small black-bodied candle at the top of an uptrend, with a tall upper shadow (at least 2x the body) and little or no lower shadow. As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C36-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C36-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C36-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C36-C5]: Bulkowski's shooting star comes in two varieties, a single candle line and a two-line candle; the contract's C36 is the single-line form (Bulkowski, Shooting Star page). Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C36-C6]: Colour: the black body (close near the low) is the stronger form — with the close near the low it should not take much for price to break out downward (Bulkowski, Shooting Star page).
- **Factor** (Bulkowski) [C36-C7]: Black shooting star candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.663-665).
- **Factor** (Bulkowski) [C36-C8]: For best performance select black shooting stars as part of an upward retracement in a downward price trend (Bulkowski, pp.663-665).

**Nison's conditions:**

- **Gate** (Nison) [C36-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 50.47 | 50.95 | 304537 | 49.78 | 50.95 | 28151 |
| II — 15m — all coins | 50.20 | 50.74 | 221830 | 48.88 | 50.74 | 21454 |
| II — 15m — BTC only | 49.74 | 49.62 | 1321 | 50.79 | 49.62 | 63 |
| III — 1h — all coins | 50.31 | 51.05 | 60443 | 52.09 | 51.05 | 5133 |
| III — 1h — BTC only | 48.53 | 49.37 | 340 | 44.44 | 49.37 | 18 |
| IV — 4h — all coins | 51.35 | 51.98 | 14694 | 53.00 | 51.98 | 1068 |
| IV — 4h — BTC only | 37.88 | 49.03 | 66 | 33.33 | 49.03 | 3 |
| V — 12h — all coins | 57.31 | 53.26 | 4645 | 58.23 | 53.26 | 316 |
| V — 12h — BTC only | 64.29 | 49.80 | 14 | — | 49.80 | 0 |
| VI — 1d — all coins | 58.37 | 55.74 | 2193 | 55.83 | 55.74 | 120 |
| VI — 1d — BTC only | 20.00 | 50.00 | 10 | — | 50.00 | 0 |
| VII — 3d — all coins | 60.52 | 59.84 | 732 | 60.00 | 59.84 | 60 |
| VII — 3d — BTC only | 25.00 | 48.48 | 4 | 100.00 | 48.48 | 1 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=63); 1h BTC only (n=18); 4h BTC only (n=3); 12h BTC only (n=0); 1d BTC only (n=0); 3d all coins (n=60); 3d BTC only (n=1).

Pooled, WITH the checklist the win rate is 49.78% against a base of 50.95% (n=28151), which is -0.69 percentage points worse than WITHOUT (50.47%) and -1.17 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+1.78 percentage points, n=5133), and the weakest is at 1d (-2.54 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C36 winner1](v2-charts/C36/winner1.png)

Winner 1 — ATOM, 1h, 2025-04-30 11:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C36-S2 (C[i] < O[i]), C36-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C36-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -3.00% over the next 4 bars, in the pattern's expected direction (down).

![C36 winner2](v2-charts/C36/winner2.png)

Winner 2 — ATOM, 4h, 2025-08-17 20:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C36-S2 (C[i] < O[i]), C36-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C36-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved -3.29% over the next 4 bars, in the pattern's expected direction (down).

![C36 loser](v2-charts/C36/loser.png)

Loser — UNI, 15m, 2024-10-22 06:15 UTC. Failed condition(s): L1 (prior trend), C36-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C36-S4 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 49.78% (n=28151) against a base of 50.95%, versus 50.47% WITHOUT — a change of -0.69 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C37 — Bullish Engulfing — Long

![C37 schematic](v2-charts/C37/schematic.png)

Two candles: a black candle followed by a taller white candle whose body engulfs the black body — and the white candle is LONG. As described by Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C37-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C37-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C37-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C37-C5]: Bulkowski identification guidelines state the price trend leading to the pattern is DOWNWARD. The contract sets trend=none for C37, so the old test did not apply any trend filter — L1 is entirely new for this pattern. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C37-C6]: Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising (upward primary) trend for the best chance of success (Bulkowski, Encyclopedia of Candlestick Charts, p.322; example discussion).
- **Factor** (Bulkowski) [C37-C7]: Bullish engulfing (long) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.320-321).
- **Factor** (Bulkowski) [C37-C8]: Select tall candles for the best performance (Bulkowski, pp.320-321).

**Nison's conditions:**

- **Gate** (Nison) [C37-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 46.38 | 49.05 | 688655 | 45.94 | 49.05 | 32153 |
| II — 15m — all coins | 46.38 | 49.26 | 493490 | 44.94 | 49.26 | 24765 |
| II — 15m — BTC only | 47.97 | 50.38 | 3246 | 45.45 | 50.38 | 88 |
| III — 1h — all coins | 46.94 | 48.95 | 140119 | 49.32 | 48.95 | 6113 |
| III — 1h — BTC only | 48.87 | 50.63 | 841 | 68.00 | 50.63 | 25 |
| IV — 4h — all coins | 46.26 | 48.02 | 37121 | 48.35 | 48.02 | 1030 |
| IV — 4h — BTC only | 50.00 | 50.97 | 230 | 50.00 | 50.97 | 6 |
| V — 12h — all coins | 44.16 | 46.74 | 10937 | 56.92 | 46.74 | 195 |
| V — 12h — BTC only | 52.56 | 50.20 | 78 | — | 50.20 | 0 |
| VI — 1d — all coins | 38.28 | 44.26 | 5408 | 36.17 | 44.26 | 47 |
| VI — 1d — BTC only | 52.08 | 50.00 | 48 | 100.00 | 50.00 | 2 |
| VII — 3d — all coins | 42.53 | 40.16 | 1580 | 33.33 | 40.16 | 3 |
| VII — 3d — BTC only | 80.00 | 51.52 | 5 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=88); 1h BTC only (n=25); 4h BTC only (n=6); 12h BTC only (n=0); 1d all coins (n=47); 1d BTC only (n=2); 3d all coins (n=3); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 45.94% against a base of 49.05% (n=32153), which is -0.44 percentage points worse than WITHOUT (46.38%) and -3.11 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 12h (+12.76 percentage points, n=195), and the weakest is at 15m (-1.44 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C37 winner1](v2-charts/C37/winner1.png)

Winner 1 — AVAX, 15m, 2025-08-20 14:15 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C37-S2 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…), C37-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C37-S4 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved +2.96% over the next 4 bars, in the pattern's expected direction (up).

![C37 winner2](v2-charts/C37/winner2.png)

Winner 2 — AVAX, 1h, 2026-04-16 15:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C37-S2 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…), C37-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C37-S4 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved +2.92% over the next 4 bars, in the pattern's expected direction (up).

![C37 loser](v2-charts/C37/loser.png)

Loser — ARB, 1h, 2025-07-18 12:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C37-S2 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is…). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 45.94% (n=32153) against a base of 49.05%, versus 46.38% WITHOUT — a change of -0.44 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook identification guidelines state a prior downtrend for this pattern, but the shape tested in the earlier test had no trend filter at all — so the prior-trend condition is entirely new in the retest.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C38 — Bearish Engulfing — Long

![C38 schematic](v2-charts/C38/schematic.png)

Two candles: a white candle followed by a taller black candle whose body engulfs the white body — and the black candle is LONG. As described by Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C38-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C38-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C38-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C38-C5]: Bulkowski identification guidelines state the price trend leading to the pattern is UPWARD. The contract sets trend=none for C38, so the old test did not apply any trend filter — L1 is entirely new for this pattern. Listed as in-main in the contract but with no implementable rule in the checklist, so the WITH test does not enforce it.
- **Factor** (Bulkowski) [C38-C6]: Trade upward retracements in a downward price trend (Bulkowski, Encyclopedia of Candlestick Charts, p.313) — the mirror of the bullish engulfing primary-trend advice.
- **Factor** (Bulkowski) [C38-C7]: Bearish engulfing (long) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, p.311).
- **Factor** (Bulkowski) [C38-C8]: Select tall candles for the best performance (Bulkowski, p.311).

**Nison's conditions:**

- **Gate** (Nison) [C38-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.67 | 50.95 | 674392 | 48.72 | 50.95 | 33958 |
| II — 15m — all coins | 48.21 | 50.74 | 473134 | 47.90 | 50.74 | 24853 |
| II — 15m — BTC only | 48.65 | 49.62 | 3211 | 50.47 | 49.62 | 107 |
| III — 1h — all coins | 48.66 | 51.05 | 140136 | 49.57 | 51.05 | 6785 |
| III — 1h — BTC only | 47.24 | 49.37 | 923 | 53.57 | 49.37 | 28 |
| IV — 4h — all coins | 49.86 | 51.98 | 39482 | 54.09 | 51.98 | 1725 |
| IV — 4h — BTC only | 50.19 | 49.03 | 265 | 40.00 | 49.03 | 5 |
| V — 12h — all coins | 54.24 | 53.26 | 13493 | 56.94 | 53.26 | 432 |
| V — 12h — BTC only | 56.00 | 49.80 | 75 | 0.00 | 49.80 | 1 |
| VI — 1d — all coins | 60.25 | 55.74 | 6010 | 55.83 | 55.74 | 120 |
| VI — 1d — BTC only | 63.41 | 50.00 | 41 | 100.00 | 50.00 | 1 |
| VII — 3d — all coins | 61.58 | 59.84 | 2137 | 72.09 | 59.84 | 43 |
| VII — 3d — BTC only | 52.63 | 48.48 | 19 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 1h BTC only (n=28); 4h BTC only (n=5); 12h BTC only (n=1); 1d BTC only (n=1); 3d all coins (n=43); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 48.72% against a base of 50.95% (n=33958), which is +0.05 percentage points better than WITHOUT (48.67%) and 2.23 percentage points below the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is small: the checklist helps a little, it does not turn the pattern into a reliable signal.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 4h (+4.23 percentage points, n=1725), and the weakest is at 1d (-4.42 percentage points). No single timeframe overturns the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C38 winner1](v2-charts/C38/winner1.png)

Winner 1 — BTC, 1h, 2026-02-12 14:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C38-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…), C38-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C38-S4 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved -2.94% over the next 4 bars, in the pattern's expected direction (down).

![C38 winner2](v2-charts/C38/winner2.png)

Winner 2 — BTC, 4h, 2026-04-01 16:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C38-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…), C38-S3 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C38-S4 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved -2.87% over the next 4 bars, in the pattern's expected direction (down).

![C38 loser](v2-charts/C38/loser.png)

Loser — OP, 4h, 2026-10-18 12:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C38-S2 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 48.72% (n=33958) against a base of 50.95%, versus 48.67% WITHOUT — a change of +0.05 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Definition discrepancy: the textbook identification guidelines state a prior uptrend for this pattern, but the shape tested in the earlier test had no trend filter at all — so the prior-trend condition is entirely new in the retest.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C39 — Piercing Line — Deep

![C39 schematic](v2-charts/C39/schematic.png)

Two candles in a downtrend: a long black candle, then a white candle opening below the black low and closing more than 75% up the black body (deep penetration). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a rise over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C39-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C39-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C39-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C39-C6]: White candle opens below the black candle's low (Bulkowski identification guidelines). Contract B04/C39 adapted note drops the strict open-below-prev-low leg. Not applied in the test: Structurally impossible in 24/7 crypto (open == prior close >= prior low).
- **Factor** (Bulkowski) [C39-C7]: Avoid trading piercing patterns when the primary trend is downward (Bulkowski, Encyclopedia of Candlestick Charts, pp.620-621) — best as a retracement in an upward primary trend.
- **Factor** (Bulkowski) [C39-C8]: Piercing line (deep) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, p.619).
- **Factor** (Bulkowski) [C39-C9]: Select tall candles for the best performance (Bulkowski, p.619).

**Nison's conditions:**

- **Gate** (Nison) [C39-C3]: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).
- **Gate** (Nison) [C39-C5]: Penetration past 75% of the prior body (contract leg; Nison deep-penetration reading). Bulkowski's piercing guideline requires only a close between the midpoint and the opening price; the 75% threshold is the contract's deep variant, not a Bulkowski number — record it as the pattern's defining condition, set by the contract following Nison's deep-penetration discussion.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 48.86 | 49.05 | 301206 | 46.38 | 49.05 | 20133 |
| II — 15m — all coins | 48.73 | 49.26 | 227581 | 45.04 | 49.26 | 16348 |
| II — 15m — BTC only | 52.70 | 50.38 | 983 | 31.58 | 50.38 | 38 |
| III — 1h — all coins | 49.76 | 48.95 | 55181 | 53.28 | 48.95 | 3228 |
| III — 1h — BTC only | 55.48 | 50.63 | 301 | 83.33 | 50.63 | 12 |
| IV — 4h — all coins | 49.26 | 48.02 | 12992 | 47.03 | 48.02 | 438 |
| IV — 4h — BTC only | 49.30 | 50.97 | 71 | 20.00 | 50.97 | 5 |
| V — 12h — all coins | 45.75 | 46.74 | 3480 | 44.71 | 46.74 | 85 |
| V — 12h — BTC only | 51.85 | 50.20 | 27 | — | 50.20 | 0 |
| VI — 1d — all coins | 41.30 | 44.26 | 1557 | 32.35 | 44.26 | 34 |
| VI — 1d — BTC only | 77.78 | 50.00 | 9 | — | 50.00 | 0 |
| VII — 3d — all coins | 42.17 | 40.16 | 415 | — | 40.16 | 0 |
| VII — 3d — BTC only | 60.00 | 51.52 | 5 | — | 51.52 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=38); 1h BTC only (n=12); 4h BTC only (n=5); 12h all coins (n=85); 12h BTC only (n=0); 1d all coins (n=34); 1d BTC only (n=0); 3d all coins (n=0); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 46.38% against a base of 49.05% (n=20133), which is -2.48 percentage points worse than WITHOUT (48.86%) and -2.67 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 1h (+3.52 percentage points, n=3228), and the weakest is at 15m (-3.69 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as sellers running out of strength. After a fall, the sellers who were pushing price down start to hesitate, and buyers who were waiting for a cheaper price step in. The shape looks like the moment the balance tips: the fall stalls, buyers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when sellers stop and buyers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C39 winner1](v2-charts/C39/winner1.png)

Winner 1 — PEPE, 1h, 2025-10-02 15:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C39-S1 (C[i] >= C[first candle] + 0.75*B[first candle] (white candle closes at least 75% up…), C39-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)), C39-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C39-S5 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved +3.00% over the next 4 bars, in the pattern's expected direction (up).

![C39 winner2](v2-charts/C39/winner2.png)

Winner 2 — BTC, 1h, 2026-06-07 20:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C39-S1 (C[i] >= C[first candle] + 0.75*B[first candle] (white candle closes at least 75% up…), C39-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)), C39-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.), C39-S5 (B[i] >= 2x median body of prior 20 bars (LONG)). Price moved +2.83% over the next 4 bars, in the pattern's expected direction (up).

![C39 loser](v2-charts/C39/loser.png)

Loser — LINK, 4h, 2025-06-04 00:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C39-S3 (C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)). Price moved -3.00% over the next 4 bars, against the pattern's expected direction (up).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 46.38% (n=20133) against a base of 49.05%, versus 48.86% WITHOUT — a change of -2.48 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

## C40 — Dark Cloud Cover — Deep

![C40 schematic](v2-charts/C40/schematic.png)

Two candles in an uptrend: a tall white candle, then a black candle opening above the white high and closing more than 75% down the white body (deep penetration). As described by Steve Nison and Thomas Bulkowski, it is read as a signal of a fall over the next few candles.

In plain terms: a candle chart shows, for each period, where the price opened, how high and low it went, and where it closed. The coloured body is the distance between open and close; the thin lines above and below it are the wicks, showing how far the price travelled and came back. This pattern is a particular arrangement of those bodies and wicks, and the claim is that when you see it, the next move is more likely to go one way than the other.

### The checklist

The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.

**Bulkowski's conditions:**

- **Gate** (Bulkowski) [C40-C1]: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] must be at least 0.5x the median 10-bar |move| for that coin/timeframe.
- **Not tested** (Bulkowski) [C40-C2]: Volume of the completion candle must exceed the median volume of the prior 20 bars. No such condition is stated for this pattern in the sources checked.
- **Gate — confirmation, after completion** (Bulkowski) [C40-C4]: Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]). This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below.
- **Not tested** (Bulkowski) [C40-C6]: Black candle opens above the top of the white candle — above the prior high (Bulkowski). Contract S17/C40 adapted note replaces this with H(i) > H(i-1). Not applied in the test: Strict open-above-prior-high is structurally impossible in 24/7 crypto (open == prior close <= prior high).
- **Factor** (Bulkowski) [C40-C7]: Best setup: the pattern appears as an upward retrace of a downward primary trend, then breaks out downward and rejoins the primary trend (Bulkowski, Dark Cloud Cover example).
- **Factor** (Bulkowski) [C40-C8]: Dark cloud cover (deep) candles within a third of the yearly low perform best; reversals occur most often within a third of the yearly low (Bulkowski, Encyclopedia of Candlestick Charts, pp.185-188).

**Nison's conditions:**

- **Gate** (Nison) [C40-C3]: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).
- **Gate** (Nison) [C40-C5]: Penetration past 75% down the prior body (contract leg; Nison deep-penetration reading). Bulkowski's dark-cloud guideline requires only a close below the midpoint of the white body; the 75% threshold is the contract's deep variant, not a Bulkowski number.

### Without vs with the checklist

Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.

| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |
| I — Pooled, all coins | 50.61 | 50.95 | 89974 | 49.13 | 50.95 | 7500 |
| II — 15m — all coins | 50.06 | 50.74 | 62616 | 47.12 | 50.74 | 5113 |
| II — 15m — BTC only | 49.72 | 49.62 | 352 | 53.33 | 49.62 | 15 |
| III — 1h — all coins | 49.91 | 51.05 | 19692 | 51.44 | 51.05 | 1742 |
| III — 1h — BTC only | 51.00 | 49.37 | 100 | 33.33 | 49.37 | 3 |
| IV — 4h — all coins | 56.05 | 51.98 | 5322 | 59.58 | 51.98 | 475 |
| IV — 4h — BTC only | 40.00 | 49.03 | 25 | 100.00 | 49.03 | 1 |
| V — 12h — all coins | 57.81 | 53.26 | 1351 | 49.02 | 53.26 | 102 |
| V — 12h — BTC only | 42.86 | 49.80 | 7 | — | 49.80 | 0 |
| VI — 1d — all coins | 58.16 | 55.74 | 705 | 70.97 | 55.74 | 31 |
| VI — 1d — BTC only | 100.00 | 50.00 | 3 | — | 50.00 | 0 |
| VII — 3d — all coins | 65.62 | 59.84 | 288 | 67.57 | 59.84 | 37 |
| VII — 3d — BTC only | 100.00 | 48.48 | 1 | — | 48.48 | 0 |

Any WITH cell with n below 100 is not claimable: 15m BTC only (n=15); 1h BTC only (n=3); 4h BTC only (n=1); 12h BTC only (n=0); 1d all coins (n=31); 1d BTC only (n=0); 3d all coins (n=37); 3d BTC only (n=0).

Pooled, WITH the checklist the win rate is 49.13% against a base of 50.95% (n=7500), which is -1.48 percentage points worse than WITHOUT (50.61%) and -1.82 percentage points from the base rate. The checklist does not help here — applying it makes the result worse, not better — and the WITH n is large enough that this is not a small-sample fluke.
Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at 4h (+3.53 percentage points, n=475), and the weakest is at 12h (-8.79 percentage points). No single timeframe rescues the pooled picture.

### Why traders believe it

Traders read this shape as buyers running out of strength. After a rise, the buyers who were pushing price up start to hesitate, and sellers who were waiting for a better price step in. The shape looks like the moment the balance tips: the rise stalls, sellers show up, and the price turns.

That story is easy to believe, because every turn in a market really does happen when buyers stop and sellers start. The question this chapter tests is whether this particular shape marks that moment more often than chance — and the table above is the answer, not the story.

### Three real examples

![C40 winner1](v2-charts/C40/winner1.png)

Winner 1 — ETH, 15m, 2025-06-22 13:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C40-S1 (C[i] <= C[first candle] - 0.75*B[first candle] (black candle closes at least 75% down…), C40-S3 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…), C40-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -3.15% over the next 4 bars, in the pattern's expected direction (down).

![C40 winner2](v2-charts/C40/winner2.png)

Winner 2 — XRP, 1h, 2026-11-13 00:00 UTC. Checklist met: L1 (prior trend), L3 (location near the recent low or high), C40-S1 (C[i] <= C[first candle] - 0.75*B[first candle] (black candle closes at least 75% down…), C40-S3 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…), C40-S4 (Pattern low sits within the lowest third of the prior 365-day high-low range.). Price moved -2.88% over the next 4 bars, in the pattern's expected direction (down).

![C40 loser](v2-charts/C40/loser.png)

Loser — DOGE, 3d, 2025-08-23 00:00 UTC. Failed condition(s): L1 (prior trend), L3 (location near the recent low or high), C40-S3 (C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is…). Price moved +3.00% over the next 4 bars, against the pattern's expected direction (down).

### Caveats

- What the table actually shows: WITH the checklist the pooled win rate is 49.13% (n=7500) against a base of 50.95%, versus 50.61% WITHOUT — a change of -1.48 percentage points.

- The pooled row is a summary, not independent evidence: one market move is counted at up to six timeframes (15m, 1h, 4h, 12h, 1d, 3d), so the pooled n is not six independent samples.
- Some textbook legs could not be tested in 24/7 crypto — most often gap legs, because one candle's open equals the prior candle's close — so the tested shape is an adapted version of the textbook pattern, not the textbook pattern itself.
- All rates in the table come from the same 1,000 days of data across 200 coins; a pattern that appears rarely at the longer timeframes (1d, 3d) has very few cases there, so those rows should be read with extra care.
- A single chart proves nothing: the three examples above are individual cases picked to illustrate the pattern, and one win or one loss says nothing about the rates in the table.

---

# Closing chapter: what the checklists change — and what would change our minds

## The headline, one more time

One hundred patterns. Seven hundred and twenty-five conditions, combined from every source that states one, each attributed to who set it. Two hundred coins, 1,000 days, 25,918,541 candles, six timeframes.

**The full checklist changes almost nothing.**

Pooled across all timeframes, comparing the with-checklist win rate against the shape alone (only patterns with at least 100 with-checklist cases):

- **2 patterns improve by 2 points or more:** Deliberation (A16), 54.64% → 59.79% on 2,579 cases; Bullish Separating Lines (B17), 46.08% → 49.32% on 659 cases.
- **7 patterns get worse by 2 points or more:** Bearish Separating Lines (A17), 48.44% → 44.07%; Opening Black Marubozu (C17), 48.14% → 46.06%; Three-Line Strike bearish (C27), 45.98% → 43.88%; Three Stars in the South (C39), 48.86% → 46.38%; Bearish Belt Hold (S02), 48.14% → 45.57%; Three Black Crows (S03), 52.68% → 50.63%; Bearish Kicker (S13), 50.49% → 48.14%.
- **72 patterns sit within 2 points** of the shape alone. **10** have too little with-checklist data to judge. **4** have zero qualifying cases under the full checklist (C01, C02, C05, C23). Five patterns have no direction to predict and are judged differently.
- Only **16 patterns** beat the base rate by 2 points or more with enough cases to count — and the largest such edge on a decent sample is Deliberation at +8.84 points above base. The next, Bearish Three-Line Strike (S04), reads +7.17 points above base but on only 191 cases.

The earlier, shape-only test had found 1 pattern improving and 5 worsening with the first version of the checklist. Giving the believers the fuller, combined checklist — 119 more conditions — moved the headline from 1 to 2 improvers. That is the size of the effect.

## Gates only vs the full checklist

Restricting the checklist to the Gate conditions alone — the ones the textbooks state as required, leaving out the Factors — gives a pooled headline of **3 improve / 2 worsen** against the shape alone. The full checklist gives 2 improve / 7 worsen. Adding the Factors does not help; if anything it filters the sample down to a worse set. The gates-only figure is reported in every chapter for the reader who wants to check this.

## Waiting for confirmation hurts

The confirmation candle — the next candle closing in the pattern's direction — was tested separately, with entry at the confirmation candle's close and the outcome measured 4 bars after that, so the test cannot flatter itself. Pooled across all timeframes, with at least 100 confirmed cases:

- **0 of 95 patterns improve by 2 points or more.**
- **33 get worse by 2 points or more.** The median change is −1.77 points.
- Only 4 of 95 patterns win more often confirmed than unconfirmed, at all.
- The median confirmation rate is 44.9%: waiting discards about 55% of all occurrences and still wins less often on the ones it keeps.

The biggest improvement anywhere is Concealing Baby Swallow at +0.23 points — noise. The biggest worsening is Meeting Lines at −5.09 points. The textbook advice to wait for confirmation is, on this data, advice to trade less often and win less often.

## When the sources disagree, the data picks a side

Eighteen patterns carry a recorded contradiction between sources. The variant tests, where feasible, mostly resolve them against the textbook label:

- **Hammer (B02):** Nison says a hammer needs no confirmation; common practice demands the next candle close above it. The yearly-high variant — a hammer near the yearly high acting as a reversal down — loses: 48.37% down against a 50.95% base.
- **Three White Soldiers (B06):** the reversal label against Bulkowski's own note that it is an upward retrace in a downtrend. The with-checklist arms are unusable (4 and 1 cases), but a pure-retrace short arm reads 56.4% down on 172 cases — suggestive only, not a claim.
- **Inverted Hammer (B07):** reversal beats continuation (53.05% up vs 46.95% down on 34,406 cases) and beats the retrace variant narrowly (52.63% vs 51.08%).
- **Bullish Kicker (B12):** Nison requires a downtrend, Bulkowski requires none. Dead heat: 50.38% with the trend requirement vs 50.24% without.
- **Three-Line Strike (B19):** the bear-market variant reads better (58.33% vs 52.84%) but on 84 cases — not claimable.
- **Ladder Bottom (B20):** requiring a long upper shadow on the fourth candle changes nothing (45.77% vs 45.91%).
- **Deliberation (A16):** the yearly-high continuation arm fails badly — 37.11% up against a 49.05% base. At the yearly high it still reverses down.
- **Evening Doji Star (A08):** the bearish label is not supported pooled (upward breakouts 50.26% vs downward 49.74% with the checklist), though two long timeframes lean down.
- **Stick Sandwich (A18):** reversal beats retrace narrowly, 51.89% vs 50.43%.

None of these variants turns a losing pattern into a winning one. They settle arguments between books; they do not create edges.

## The machine-learning test agrees

Given the shape plus the full checklist as features — one flag per condition plus the underlying values — the models do no better than shape alone. Pooled ensemble AUC, median across the 95 directional patterns: **0.521 shape-only vs 0.525 shape plus the full checklist**. Only **1 of 80** claimable patterns improves AUC by 0.02 or more (Three-Line Strike bearish, C27, +0.0304) and **none** worsens by that much; 79 sit within 0.02. The fuller checklist did not change the first run's verdict — the re-run on the expanded conditions moved the median uplift from +0.0025 to +0.0032, still essentially zero. Absolute AUCs sit at 0.50–0.53, barely above chance. The checklist's conditions add nothing the shape doesn't already contain, at least nothing a gradient-boosted model can use to predict the next four bars.

## The two improvers, with their catches

- **Deliberation (A16), 54.64% → 59.79% (n=2,579), +8.84 points above base.** The clearest gainer in the book — and Bulkowski's own tests contradict his bearish label for it (77% continuation in his data). The checklist helps at 15m, 1h, 4h and 12h. The catch: 2,579 cases is a thin base for a 5-point claim, and the pattern's own author data points the other way.
- **Bullish Separating Lines (B17), 46.08% → 49.32% (n=659), +0.27 points above base.** The gain is real against the shape alone but the pattern still barely beats guessing the base direction, and the whole improvement is driven by the 15m timeframe on 659 cases. It is an improvement over a bad baseline, not a good rate.

Neither clears the bar set in the methods chapter: 5 points above base, on 10,000 cases, with the gates-only figure agreeing. Nothing in this book does.

## What would change our minds

Four things, stated plainly so the reader can hold us to them:

1. **A pattern clearing 5 points above base on 10,000+ with-checklist cases, with the gates-only figure agreeing.** Deliberation is the closest and is a factor of four short on cases.
2. **Fresh data.** These results are one window: 1 March 2024 to 27 November 2026. A pattern that held its edge on a fresh set of coins, or a fresh two years, would count for more than any in-sample table.
3. **The thin patterns resolving.** Bearish Three-Line Strike (S04, +7.17 above base on 191 cases), Advance Block (A15, 55.56% on 9 cases), and the 10 thin-sample patterns need an order of magnitude more cases before their numbers mean anything.
4. **A fee-inclusive test.** Every rate in this book is gross. A pattern that survived transaction costs and slippage on a realistic trading rule would be a different claim from a 4-bar win rate — and a much harder one to meet.

Until one of those happens, the honest summary of 100 patterns, 725 conditions, and 25 million candles is the one at the front of this book: the shape is a coin flip, the checklist does not fix it, confirmation makes it worse, and the models cannot learn what the textbooks promise. Trade the pattern if you like its story — but do not trade it because the data says it works. The data says it does not.
