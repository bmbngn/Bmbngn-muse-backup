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
