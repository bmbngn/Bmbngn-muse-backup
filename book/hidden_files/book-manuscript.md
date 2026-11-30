# What 25 Million Candles Taught Us

## The Crypto Trading Patterns That Don't Work — And What Actually Happens Next

*100 candlestick patterns, 200 coins, 1,000 days, tested with machine learning. No secrets. Just measurements.*

---

## Contents

1. Introduction — the verdict up front
2. How we tested it
3. The ranked list — all 46 patterns that cleared the bar
4. The top patterns in pictures
5. The psychology — why the stories feel true and the numbers say otherwise
6. Three real trades — the path is where accounts die
7. Machine learning — the 67%-win-rate that loses money
8. The crash bounce, killed twice
9. Does size change it? The nine-column test
10. Tokenised stocks — two animals in one ticker
11. What would change our minds — and what to do instead
12. Caveats appendix
13. Data appendix
Appendix A. After the crash — how far it falls, how high it bounces (MAE/MFE)

---

# 1. Introduction — the verdict up front

This book is about what does not work.

That sounds like a strange thing to sell. Most trading books sell a secret. They sell a pattern, a system, a set of rules that the author swears will make you money. This book sells the opposite: a measurement. We tested 100 candlestick patterns on 200 crypto coins over 1,000 days. We counted more than 25 million price bars. We ran machine-learning models on the same data. And the honest result is that no pattern and no model in this test is a tradable edge.

Read that again, because the rest of the book only makes sense if you hold it in mind. No pattern in this test can be recommended as a way to make money trading. Not the best one. Not the one with the highest win rate. Not the one with the prettiest chart.

That is not a failure of the test. It is the finding.

## Who this book is for

This book is for you if you have ever looked at a chart, seen a shape, and felt sure you knew what would happen next. It is for you if you have bought a trading book, followed its patterns, and lost money anyway — and wondered whether it was your fault. It is for you if you are new to trading and want to know, before you risk real money, what the shapes on a chart are actually worth.

You do not need to know how to trade to read this book. You do not need to know what a candlestick is yet. Every term is explained in plain words the first time it appears. Every number comes with the two numbers that make it honest: the base rate it should be compared with, and the count of times it was actually seen.

If you are an experienced trader, this book is still for you — but in a different way. It is a check on the stories you already believe. Some of them will survive as stories. None of them survive as systems, on this data.

## What we tested

Between March 2024 and November 2026, we collected the price history of 200 crypto coins traded on Binance, the world's largest crypto exchange, using only free public data. That is 1,002 days. On the full set of coins that existed for the whole period, that is 25,918,541 price bars — about 25.9 million candles. On the mixed set, which also includes coins that listed part-way through, it is 21,548,690 bars. We explain the difference in Chapter 2. Both sets give the same answer.

On that data we tested 100 candlestick patterns. A candlestick pattern is a shape made by a few price bars in a row — for example, three small candles falling in a row, or one long candle that opens at its low and closes at its high. Trading books have claimed for centuries — candlesticks were first used for rice trading in Japan in the 1700s — that these shapes predict what the price will do next. We tested whether they do.

We also tested machine learning: computer models trained on price and volume, asked to predict whether the price would go up or down. We tested them the strict way, with the model only ever allowed to learn from the past and be judged on the future. We tested them after fees. And we tested a crash-bounce idea that looked, for a while, like the one real edge in the whole project.

And we tested something new: tokenised stocks. These are crypto tokens that track real stocks like Apple and Nvidia, traded around the clock. Do they behave like stocks, like crypto, or like something else? The answer turns out to depend on what time it is in New York.

## The verdict, in numbers

Here is the whole book in one paragraph of numbers.

Of 600 pattern-and-timeframe combinations tested, 46 cleared our bar of beating their base rate by 5 percentage points. That sounds like a lot. It is roughly what chance produces: if you test 600 things and accept a 5% false-positive rate, you expect about 30 false alarms. We found 46. Eighteen of them pass a stricter statistical screen and hold up in the most recent 30% of the data. None of them can be recommended as tradable, for reasons this book explains in full: the events cluster together in time, so the statistics overstate how sure we can be; not one of them has enough occurrences on any single coin to be tested coin by coin; and most of them do not repeat across different timeframes.

The best pattern in the whole test, Downside Gap Three Methods on 12-hour bars, won 69.32% of the time against a 53.27% base rate — a 16.05-point edge, on 457 occurrences. But in the first 70% of the sample it won 77.29%, and in the last 30% it won 50.74%, below its base rate. The edge lived in the past and died in the present. That is the opposite of what a real edge does.

The best machine-learning result, a model predicting the next 15-minute bar, scored an AUC of 0.562. AUC is explained in Chapter 2; briefly, 0.50 is a coin flip and 1.00 is perfect. At its most confident, the model was right 70.2% of the time — and still lost 0.083% per trade after fees. A 70% win rate that loses money is the most important lesson in this book, and Chapter 7 is devoted to it.

The crash bounce — buy after a coin falls 10% in four hours, if it has already crashed recently — made $24.65 from a starting $10 in the first part of the data, then fell to $10.88 in the second part. Its success turned out to be two single days: 3 February 2025 and 5 March 2024. Take those two days away and there was never an edge at all.

Tokenised stocks track their underlying stock almost perfectly while the US market is open — the daily correlation is 0.999 — and their overnight move predicts the next morning's opening gap with a correlation of 0.95. After the open, nothing is left: the overnight move tells you nothing about the rest of the day. Off-hours, the token is a quiet crypto. No exchange can predict the next hour. An earlier result that seemed to show one exchange predicting the next move turned out to be a leak — the "prediction" was looking at the same hour through two windows.

## How to read a win percentage

Almost every trading book you have ever seen quotes a win percentage without the two numbers that give it meaning. This book never does that. Here is how to read every number in it.

A **win percentage** is the share of times a pattern's textbook direction came true over the next four bars. If a bullish pattern — one that is supposed to predict a rise — is followed by a rise in 60 out of 100 cases, its win rate is 60%.

A **base rate** is how often that direction happens anyway, with no pattern at all. If prices rise 49% of the time over the same window, then a bullish pattern that wins 60% of the time is 11 points better than doing nothing. If prices rise 60% of the time anyway, that same 60% win rate is worth exactly nothing. A win rate without its base rate is a lie. A win rate with the wrong base rate is a subtler lie. This matters enormously in crypto, because the window we tested was brutal: the median coin in our universe lost 86% of its value over the 1,000 days. In a falling market, "down" happens more often than "up", so bearish patterns — ones that predict a fall — start with an inflated base rate. We always print the base rate next to the win rate.

**n** is the number of times the pattern actually occurred. A 70% win rate on 20 occurrences means 14 wins. One bad month moves it by 10 points. A 54% win rate on 5,820 occurrences means 3,163 wins, and it is far harder to move by luck. Small n is where the biggest win rates live, and that is not a coincidence — it is what noise looks like. Our rule: below 100 occurrences, we claim no rate at all. We show the count, and nothing else.

A **Wilson interval** is the honest range around a win rate. If a pattern won 62% of the time on 41 occurrences, the Wilson 95% interval is roughly 47% to 75%. That means the true rate could plausibly be anywhere in that range — including below the base rate. The smaller the n, the wider the interval. Wherever we show a small-n cell, we show its interval next to it.

**Split-sample** is the simplest honesty test there is: does the pattern still work in the most recent 30% of the data, after you found it in the first 70%? A real edge should. Many of ours did not.

Keep those four ideas — win rate, base rate, n, and split-sample — and you can read this whole book. Everything else is detail.

## Why this book exists

We did not set out to write a book about failure. We set out to find what works. For two weeks we tested everything we could think of: the scanner's own machine-learning ensemble, ten trading strategies, trigger-fired trading, volume, whale flows, funding rates, academic papers, Elliott Wave, channels, and sixty candlestick patterns, then forty more. Almost everything failed. The few things that looked alive turned out to be artefacts — a shuffled test that manufactured a fake edge, a base rate that made a coin flip look like 70% accuracy, a result selected from the same data it was tested on.

When the tests kept coming back null, the null became the story. A book that tells you honestly that the patterns do not work is more useful than a book that sells you one more pattern. It saves you the money you would have lost finding out the hard way.

That is what this book is. It is not a system. It is a measurement, written in plain language, with the pictures, the psychology, and the caveats. If you finish it and decide not to trade patterns at all, it has done its job.

## A note on what this book is not

This book is not financial advice. It does not recommend any coin, any trade, or any strategy. It makes no promise of profit anywhere. It does not tell you what to buy. It tells you what we measured, on data anyone can download for free, using methods anyone can repeat. The final chapter lists exactly what a pattern would have to do before we would believe in it — and what you can do instead with the time and money you save.

---

# 2. How we tested it

## The dataset

We used Binance USDT spot prices — the price of each coin measured in Tether, the dollar-pegged stablecoin, on Binance's spot market. The data comes from Binance Vision, Binance's free public archive. No keys, no payment, no private data. Anyone can download the same files.

The window is 1 March 2024 to 27 November 2026: 1,002 days. It starts on 1 March rather than 3 March because Binance's monthly archives are whole months. Two days make no difference to any result.

There are two datasets in this book, and the difference between them matters.

The **mixed-coverage set** is 200 coins, of which only 124 existed for the whole 1,000 days. The other 76 listed part-way through — HYPE in September 2026, AERO in July 2026, and dozens more. A coin cannot have price bars before it exists. That set has 21,548,690 bars.

The **full-window set** is 200 different coins, every one of which existed for the whole 1,000 days. That set has 25,918,541 bars. It is the cleaner test: no result in it can be blamed on coins that listed halfway through in a bear market.

We ran the full test on both sets. The answer is the same on both. That is itself a finding: the null was not an artefact of partial-history coins. Full coverage made the picture sharper, not kinder.

The 100 new coins in the mixed set, and the 76 new coins in the full-window set, were picked by the same reproducible method in six categories: highest market value, biggest gainers over the window, most talked about, most holders at the start of the window, most holders today, and a seeded random draw. Every coin was verified as a live trading USDT pair on Binance before it was included. No coin was added or removed because of its results. Nothing was padded.

One honest fact about the universe: the "top gainers" were mostly least-bad losers. The median coin across all 531 Binance pairs lost 86.0% over the 1,000 days, and no eligible crypto coin was positive over the window at all — the best was ESP at minus 5.45%. In the full-window selection pool, the median return was minus 94.3%, and again zero of 106 eligible coins were positive; the best was NMR at minus 78.7%. This was a brutal window. It is why the base rates in this book fall as the timeframe gets longer, and why bearish patterns look better than they are. A bear market is not an excuse for the null — it is part of the test, and Chapter 9 shows the window contained a full market cycle, bull and bear.

## The bars

Prices come as candles, or bars. Each bar covers a fixed stretch of time — 15 minutes, 1 hour, 4 hours, 12 hours, 1 day, or 3 days — and records four prices: the open (first price), the high, the low, and the close (last price). A candlestick draws those four numbers as a little shape: a body between open and close, and wicks up to the high and down to the low. A white or green body means the close was above the open. A black or red body means the close was below the open.

We tested six timeframes. The bar counts for the mixed set are: 15 minutes, 15,994,668 bars; 1 hour, 3,998,671; 4 hours, 999,695; 12 hours, 333,250; 1 day, 166,652; 3 days, 55,754. The 12-hour, 1-day and 3-day bars are resampled from hourly bars, not native — they are hourly data re-bucketed into longer bars. That matters, and it is flagged wherever it matters: the 3-day cells have the biggest edges and the smallest counts, which is exactly what small-sample noise looks like.

Two data defects are worth stating plainly, because a book that hides its defects is not honest. The coin RED is genuinely missing bars on 6 March 2025 from 09:00 to 15:00 UTC in Binance's own archive — 28 bars at 15 minutes, 7 at 1 hour, 1 at 4 hours. We treated those bars as missing. We never invented them. And a few coins carry one duplicated row in the 4-hour data — HOT, AVAX and TLM — which we removed by deduplicating on the timestamp. Nothing else was missing. Continuity was checked for every coin at every timeframe.

## The patterns

We tested 100 patterns. The first 60 were the standard set from earlier work: the famous names — Bullish Engulfing, Hammer, Shooting Star, Doji, Three White Soldiers — plus the less famous ones. The other 40 were added from the classic candlestick literature, and their definitions were written down in a pre-registered document *before* any test ran. That order matters. If you define a pattern after looking at the results, you can always define one that "works". We defined them first, then tested them, and never changed a definition because of a result.

Each pattern has a textbook direction: bullish (price should rise), bearish (price should fall), continuation (the trend should keep going), or neutral (the pattern predicts indecision, not direction). Neutral patterns — doji, spinning top, high-wave — are excluded from the ranking, because a pattern that predicts "I don't know" cannot win or lose on direction. They are tested separately, and the result is boring in the best way: they sit within 0.7 percentage points of base at the fast timeframes, and within 3.1 points at 1 day and 3 days, where counts are smaller. A draw predicts nothing.

The outcome is the sign of the close four bars after the pattern completes, compared with the completion close. Four bars is the primary window: four 15-minute bars is one hour; four 3-day bars is twelve days. We also record the next single bar as a secondary outcome. Ties — the price exactly unchanged — count as neither a win nor a loss, and are removed from both the top and the bottom of the win rate.

One adaptation needs stating. In stocks, some patterns need real price gaps — the market closes, then opens higher or lower the next day, leaving a gap on the chart. Crypto never closes. There is no overnight gap. For gap patterns, we used the crypto adaptation: a gap is a jump between one bar's close and the next bar's open, which in a 24-hour market is usually small. This is the standard adaptation, and it is one reason to be cautious about gap patterns in crypto: the thing the textbook describes cannot quite happen here.

## The base rates

The base rate is the share of times the pattern's direction happens anyway, over the same forward window, on the same timeframe, over the same coins. For a bullish pattern it is the probability that the price is up four bars later. For a bearish pattern it is the probability that the price is down four bars later, which is one minus the probability it is up.

Base rates differ by timeframe, because the window was net-down and the longer the window, the more the down drift shows. On the mixed set, the probability of being up after four bars is 49.06% at 15 minutes, 48.65% at 1 hour, 47.73% at 4 hours, 46.47% at 12 hours, 44.19% at 1 day, and 41.17% at 3 days. On the full-window set the same numbers are 49.26% at 15 minutes falling to 40.57% at 3 days. The direction is the same: longer windows, lower up-rate.

Base rates also differ by coin. Bitcoin's own 1-day up-rate is 50.0%, while the pooled rate across all coins is 44.2% on the mixed set and 44.27% on the full-window set. The same pattern on Bitcoin and on the pool is judged against different bases. That is why a pooled win rate cannot be applied to the one coin you hold: the coin you hold might be one of the 199 that contributed nothing.

## The rules that kept us honest

Five rules, applied before any result was looked at:

**n ≥ 100.** Below 100 occurrences, no rate is claimed. Only the count is shown. At 1 day, 26 of 100 patterns have fewer than 100 occurrences; at 3 days, 35 do. Ten patterns never fire at all at 1 day, thirteen never at 3 days — including both Breakaway patterns, whose fifth-candle rule is the likely suspect. The definition was not loosened to make them fire.

**Split-sample.** Anything that beats its base rate by 5 points or more with n ≥ 100 is also reported for the first 70% of the sample versus the last 30%, split by time. If it falls below base in the last 30%, it stopped working when it mattered most.

**Multiple-testing screen.** We tested 600 cells: 100 patterns times 6 timeframes. At a 5% false-positive rate you expect about 30 cells to clear a loose bar by chance. We use the Bonferroni correction — divide the usual 5% threshold by 600, giving 0.000083 — as a screen, not as proof. A cell must pass that screen *and* hold up in the last 30% to be called a survivor. And even then, we do not recommend trading it, for the reasons in Chapter 3.

**Frozen definitions.** As above: definitions written before testing, never changed after seeing results.

**Fees and the machine-learning harness.** For the ML work, chronological splits only — the model learns from the past and is judged on the future, never shuffled. Shuffled testing is the single biggest source of fake edges in this field: our own scanner ensemble scored 0.609 on shuffled data and 0.524 to 0.529 on purged walk-forward data. The shuffled number is a mirage. The purged number is the truth. The bar for a model to be believed is an AUC above 0.53, and a Deflated Sharpe Ratio above 0.95. AUC is the area under the curve: 0.50 is a coin flip, 1.00 is perfect. The Deflated Sharpe Ratio, or DSR, is a Sharpe ratio — a measure of return per unit of risk — adjusted for the fact that we tried many models. A DSR below 0.95 means the result could plausibly be the best of many lucky tries. Fees are 0.15% per round trip: buying and then selling costs 0.15% of the trade, every time.

## What the numbers in this book cost

Nothing in this book required paid data, paid tools, or paid access. The price data is Binance's free public archive. The machine-learning models are standard open libraries. The tokenised-stock data is free public exchange data and Yahoo Finance prices. The whole test can be repeated by anyone with a computer and patience. The data appendix in Chapter 13 lists every file, so a reader can check any number in this book against the source.

That is the point. A claim that can only be checked by paying the author is not a measurement. It is a sales pitch.

---

# 3. The ranked list — all 46 patterns that cleared the bar

This chapter is the heart of the book. It is a ranking of 100 candlestick patterns by how often their textbook direction came true, on 200 coins that existed for the whole 1,000 days, over 25,918,541 bars.

Read it the way the test was designed to be read. The ranking is a measurement, not a leaderboard of recommendations. The most useful thing in it may be how quickly the strong numbers get thin.

## How to read the table

Each row is one pattern at one timeframe — a "cell". There are 600 cells in total: 100 patterns times 6 timeframes. Of those, 461 have at least 100 occurrences and a direction to judge. The table lists the 46 that beat their base rate by 5 percentage points or more.

**Win %** is the share of occurrences whose textbook direction came true over the next four bars. **Base %** is how often that direction happens anyway. **Edge** is the difference, in percentage points. **n** is the number of occurrences. **Last 30%** is the win rate in the most recent 30% of the sample. **Survives?** means the cell passes the naive Bonferroni screen (a p-value below 0.05 divided by 600) *and* stays above its base rate in the last 30%.

Two warnings before you read it. First, the "naive z" test behind the Bonferroni screen assumes each occurrence is independent. They are not. Hundreds of coins often fire the same pattern on the same day, because the whole market moves together. The screen is a filter, not proof. Second, the last-30% column is the most important column in the table. A pattern that won in the past and loses now is not an edge. It is history.

## The full 46-cell ranking (full-window coins)

| Rank | Pattern | TF | Win % | Base % | Edge | n | Last 30% | Survives? |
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
| 11 | B04 Piercing Line | 3d | 51.66 | 40.57 | +11.09 | 981 | 40.42 | No — split fails |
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

Eighteen cells survive every cut we applied: C18 3d, A04 3d, C05 12h, S13 3d, B10 3d, B12 3d, C39 3d, S02 3d, C37 3d, S02 12h, A10 1d, A22 3d, C34 12h, B18 1d, B08 12h, S08 12h, S12 1d, and C05 15m. None of them is recommended as tradable.

## What changed from the first 200-coin report

The first report, on the mixed-coverage 200 coins, found 35 cells clearing +5 points, with 13 survivors. The full-window report finds 46 cells and 18 survivors. More cells, more survivors — and a worse picture, not a better one.

Of the first report's 35 clearing cells, 32 still clear +5 points on full-window coins. Three die outright: A21 Rising Window at 3 days falls from +6.83 points to +0.41 (n=379); C19 Opening Black Marubozu at 12 hours falls from +5.96 to +4.57 (n=1,257); A14 Tower Top at 1 day falls from +5.58 to +1.87 (n=184). Fourteen new clearers appear, concentrated where counts are smallest — 3-day and 1-hour cells — which is where chance clearers live.

And the new number one is a warning in itself. C18 Bullish Belt Hold — Long at 3 days wins 61.74% against a 40.57% base: a 21.16-point edge, the biggest in either report. Its n is 115. One bad month of data moves it by 10 points. It holds in the last 30% (77.14%), but it fails the cross-timeframe test — no other timeframe clears for C18 — and it fails the per-coin test. It is the closest thing to a new lead in the addendum, and it meets none of the bars that would make it believable.

The top of the new ranking is dominated by 3-day cells. Eleven of the 18 survivors are 3-day cells, and 3 days is the thinnest timeframe in the test: 335 bars per coin in 1,000 days, resampled from hourly data, with the biggest edges sitting on n=115 to 588. The combination "biggest edge plus smallest n" is exactly what small-sample noise looks like. The largest-n survivor is S08 Shooting Star at 12 hours (n=10,506, +5.16 points) and the second-largest is S12 Tweezer Top at 1 day (n=8,425, +5.14 points). The best-supported cells are the weakest edges. That is what noise looks like.

## The top ten, in plain English

**1. C18 Bullish Belt Hold — Long, 3 days, 61.74% vs 40.57% base, n=115.** One long white candle that opens at its low and closes at its high, and stays long. Buyers owned the whole three days. The textbook says control persists. The number is the biggest edge in the book and the thinnest: 115 occurrences in 1,000 days across 200 coins. Treat it as a lead that failed its other tests, not as a finding.

**2. C22 Downside Gap Three Methods, 12 hours, 69.32% vs 53.27% base, n=457.** The highest win rate in the test. The price falls hard, inches back up in three small steps, then falls hard again. The textbook says the bounce was just sellers catching their breath. In the first report it held up in the last 30% (62.86%). On full-window coins it collapses: 77.29% in the first 70%, 50.74% in the last 30% — below base. The pooled number barely moved. The verdict flipped completely. A pattern whose edge lives entirely in the first 70% of a 1,000-day window is not an edge. It is a period effect. Chapter 4 shows its chart.

**3. A04 White Marubozu, 3 days, 55.97% vs 40.57% base, n=162.** A long white candle with almost no wicks. For three days, every dip was bought. It survives every cut, and its split holds (56.52% in the last 30%). But n=162 is thin, and no single coin has 100 occurrences. The edge is spread so thinly across 200 coins that it cannot be assigned to any coin you would actually trade.

**4. C05 Three Stars in the South, 12 hours, 61.61% vs 46.73% base, n=324.** Three small candles, each closing lower than the last, each with a long tail underneath. Sellers push down, buyers drag it back from the lows. The textbook says the sellers are running out of strength. It survives the cuts in the table — but look at its last 30%: 47.42%, above its 46.73% base by less than one point. It survives by a hair, on a pooled number that has already faded.

**5. S13 Bearish Kicker, 3 days, 73.80% vs 59.43% base, n=419.** The second-highest win rate in the ranking. A sharp reversal candle that gaps in the direction of the fall. It holds in the last 30% (62.40%). It is also a 3-day cell with n=419, in the thinnest timeframe, in a bear window where the down base rate is already 59.43%. More than half the "edge" is the market falling anyway.

**6. B10 Three Inside Up, 3 days, 54.85% vs 40.57% base, n=208.** A three-candle reversal: a long fall, a small candle inside it, then a rise that closes above the first candle's midpoint. It survives the cuts — but its last 30% is 41.94%, barely above the 40.57% base. And the same pattern at 1 day is the opposite story: minus 12.82 points (n=553). A pattern that flips sign between 1 day and 3 days is not a signal at either timeframe.

**7. B12 Bullish Kicker, 3 days, 54.27% vs 40.57% base, n=331.** The mirror of S13: a sharp reversal candle gapping upward. It holds in the last 30% (52.58%) and passes the Bonferroni screen. Same cautions as its twin: thin timeframe, thin n, bear-window base rate.

**8. C39 Piercing Line — Deep, 3 days, 53.44% vs 40.57% base, n=588.** A long fall, then a green candle that opens below the low and closes deep into the previous candle's body. Buyers stepping in hard. It survives the cuts, but its last 30% is 47.09% — above base, but fading. Its 1-bar outcome is weaker than its 4-bar outcome, which is the usual shape: the pattern completes, and the easy move is often already gone.

**9. B20 Ladder Bottom, 4 hours, 60.34% vs 48.02% base, n=241.** A rounded bottom: a fall, a pause, a rise. The textbook says the fall exhausted itself. Its split fails: 43.66% in the last 30%, below base. It is in the table on its pooled number and out on its recent number. That is the ranking doing its job — showing you a number that was true and then stopped being true.

**10. S02 Bearish Belt Hold, 3 days, 70.75% vs 59.43% base, n=362.** One long black candle, open at the top, close at the bottom. Sellers in charge for three straight days. It holds in the last 30% (60.19%). Its 12-hour version is also in the ranking at rank 18, with n=3,074 — one of the best-supported cells in the test. Of all the survivors, S02 has the best cross-timeframe support. It is still not recommended as tradable, for the reasons below.

## Why 46 is roughly what chance produces

Step back from the table and count. We tested 600 cells. At a 5% false-positive rate, about 30 cells should clear a loose bar by luck alone. We found 46 clearing +5 points. The naive statistics assume the 600 cells are independent tests. They are not. Hundreds of coins fire the same pattern on the same day, because the market moves as one. The true false-positive count is higher than the naive maths says — and the 18 "survivors" are the naive screen's output, not 18 discoveries.

Three disqualifiers apply to every survivor, and a fourth applies to the new ranking.

First, the independence problem above. The crash-bounce autopsy in Chapter 8 is the proof: 352 of 407 extreme events sat on two dates. Pooled z-scores overstate confidence whenever events cluster in time, and in crypto they always cluster in time.

Second, not one survivor has a per-coin rate. Bitcoin, Ethereum, BNB — every one of them has fewer than 100 occurrences at the timeframe where the pattern clears. The effect, if it is real, is diffuse across 200 coins. You cannot take a pooled 63% and apply it to the one coin you hold.

Third, most survivors do not replicate across timeframes. C05 is the exception: it clears at 15 minutes, 12 hours, 1 hour and 1 day. C22 clears at 12 hours and 4 hours. S02 clears at 12 hours, 3 days and 1 day. A04 clears at 3 days and 1 day. Most of the rest clear at exactly one timeframe and nowhere else. A real market effect should show up in more than one window.

Fourth, the new top of the list is the thinnest timeframe. Eleven of 18 survivors are 3-day cells. A 3-day bar is 72 hours of hourly data re-bucketed. There are only 335 of them per coin. The biggest edges sit on the smallest counts. That is the signature of noise, not of signal.

## The bottom of the ranking

The worst cells matter as much as the best, because they kill textbook claims outright.

A20 Falling Window at 3 days wins only 41.21% of the time against a 59.43% base — minus 18.21 points, on n=2,097. At 1 day it is minus 7.66 points (n=6,723). A20 is a textbook *continuation* pattern: after a gap down, the price is supposed to keep falling. Instead, the price goes up more often than base. The textbook claim is backwards, at two timeframes, on two different coin sets. It is the most stable number in either report — the book's minus 17.58 points (n=1,564) strengthened to minus 18.21 points (n=2,097), with the 1-day figure identical to within 0.05 points.

C02 Breakaway (bearish) at 12 hours is minus 15.23 points (n=164). C01 Breakaway (bullish) at 12 hours is minus 15.15 points (n=152). Both Breakaway patterns point the wrong way. B10 Three Inside Up at 1 day is minus 12.82 points (n=553) — the same pattern that is plus 14.28 points at 3 days.

None of this is a trade either. Nobody should short the Falling Window on the strength of this result, for the same multiple-testing reasons. But the textbook claim is dead twice over, and that is a finding worth more than another entry in the ranking: the stories fit both outcomes, so they explain everything and predict nothing.

## What the ranking is, and what it is not

The ranking is an honest measurement of how often each pattern's textbook direction came true, on the biggest dataset we have ever tested, with every number checkable against the source files. What it is not is a system. No stop-loss, no position size, no slippage, no fee is inside any win percentage in this chapter. A pattern can win 70% of the time and still lose money — Chapter 7 shows exactly how, with a model that wins 70.2% of its most confident trades and still loses 0.083% per trade after fees.

If you came to this book for a list of patterns to trade, this chapter is the answer, and the answer is no. The next chapters show you why the numbers look the way they do, what the charts actually show, and what the psychology behind them gets right and wrong.

---

# 4. The top patterns in pictures

A chart is worth a thousand win percentages — and it can also lie a thousand times faster than a table. Every chart in this chapter is drawn from the real data: 30 bars, the pattern bars highlighted in gold, the entry line at the completion candle's close, and the next four bars in blue with the outcome. The pooled rate in each caption is the evidence. The single chart is only an illustration.

All six charts in this chapter happen to show winning cases. They were picked that way. The losing side of the story is in Chapter 6. A book that only shows winners is lying by selection, and this book says so on the page where it matters most.

## 1. C22 — Downside Gap Three Methods, 12 hours — 69.32% vs 53.27% base (n=457)

![C22 Downside Gap Three Methods, DOGE 12h](charts/top2_c22_downside-gap-three-methods_12h.png)

*DOGE, 12-hour bars, 20 December 2024. The pattern completed, and the price fell a further 1.67% over the next four 12-hour bars.*

Plain English: the price fell hard, then spent a day and a half inching back up in three small steps that never got far, then fell hard again. The textbook story is that the little bounce was just sellers catching their breath, not buyers taking over.

Across all 200 coins, this shape pointed the right way 69.32% of the time on full-window coins — the highest win rate in the whole test. In the first report it held up in the last 30% of the sample (62.86%). On full-window coins it does not: 77.29% in the first 70%, 50.74% in the last 30%, below its base rate. It also clears at 4 hours (+5.48 points, n=958, split 57.40% to 57.60%), which is the only cross-timeframe support it has left.

But no single coin has enough occurrences to claim it per-coin. And the three small up-candles in crypto are an adapted definition: in stocks this pattern needs real price gaps, which cannot happen in a market that never closes. The chart is real. The edge it seems to show lived in the past.

## 2. C05 — Three Stars in the South, 15 minutes — 54.31% vs 49.26% base (n=5,820)

![C05 Three Stars in the South, BTC 15m](charts/top1_c05_three-stars-south_15m.png)

*Bitcoin, 15-minute bars, 2 May 2024. The pattern completed at 58,397.85, and the price rose 1.46% over the next hour.*

Plain English: three small candles in a row, each closing a little lower than the last, each with a long tail underneath. Sellers keep pushing the price down, and buyers keep dragging it back up from the lows. The textbook story is that the sellers are running out of strength.

This is the only pattern in the top 46 with a large n at the fastest timeframe (5,820 occurrences), and it is the best-replicated pattern in the test: +5.05 points at 15 minutes, +14.88 points at 12 hours, +5.88 points at 4 hours, +7.27 points at 1 day. But the 12-hour version collapsed in the last 30% of the first sample (69.5% down to 44.4%, below base), and on full-window coins its 12-hour last-30% is 47.42% against a 46.73% base — surviving by less than one point. The story held in the past and stopped holding recently. That is exactly the behaviour a real edge should not show.

## 3. S02 — Bearish Belt Hold, 12 hours — 62.82% vs 53.27% base (n=3,074)

![S02 Bearish Belt Hold, NEAR 12h](charts/top3_s02_bearish-belt-hold_12h.png)

*NEAR, 12-hour bars, 27 July 2026. The price fell a further 4.02% over the next four 12-hour bars.*

Plain English: one long black candle that opens at the very top of its range and closes near the very bottom. For twelve straight hours, sellers were in charge from the first minute to the last. Buyers never got a look in. The textbook story is that total control by one side does not flip in a day.

With n=3,074, this is one of the best-supported cells in the test. It holds in the last 30% (57.92%), and it is one of only two top patterns that is a single candle — no multi-candle choreography needed. Its 3-day version also clears (+11.33 points, n=362, last 30% 60.19%), and its 1-day version clears too (+6.32 points, n=1,479) but fails its split-sample (49.32% in the last 30%, below its 55.73% base). Of all the survivors, S02 has the best cross-timeframe support. It is still not a recommendation, because no single coin has 100 occurrences and the 1-bar edge is smaller than the 4-bar edge.

## 4. B18 — Bullish Belt Hold, 1 day — 50.97% vs 44.27% base (n=1,301)

![B18 Bullish Belt Hold, TRX 1d](charts/top4_b18_bullish-belt-hold_1d.png)

*TRX, daily bars, 3 July 2026. The price rose a further 2.57% over the next four days.*

Plain English: the mirror image of S02. One long white candle that opens at the very bottom and closes near the very top. Buyers in charge all day.

This one improved in the last 30% on the mixed set (50.3% to 61.6%), the opposite of the usual fade, and on full-window coins its last 30% is 53.89% against a 44.27% base. It clears the naive Bonferroni bar. The catch is the same as everywhere: the effect is spread thinly across 200 coins, and no single coin has 100 occurrences to test it on. A 6.70-point edge on a 44.27% base is a 51% win rate. A coin that lands heads 51 times in 100 is not a system.

## 5. A04 — White Marubozu, 3 days — 55.97% vs 40.57% base (n=162)

![A04 White Marubozu, SUI 3d](charts/top5_a04_white-marubozu_3d.png)

*SUI, 3-day bars, 6 August 2024. The price rose a further 2.12% over the next four 3-day bars.*

Plain English: a long white candle with almost no wicks — no tail at the top, no tail at the bottom. For three whole days, every dip was bought and the price never looked back. The textbook story is that one-sided strength carries forward.

The warning is the n: only 162 occurrences in 1,000 days across 200 coins. A 15.40-point edge on 162 events, with a split-sample that holds in both halves (last 30% 56.52%, above the 40.57% base), is the thinnest cell in the top ten. Its 1-day version also clears (+5.28 points, n=458) but fails Bonferroni. And in the chart's own example, the 1-bar outcome was actually better than the 4-bar outcome (+2.49% in one bar, +2.12% over four). The pattern completes, and the move is often already gone.

## 6. A13 — Tower Bottom, 4 hours — 54.39% vs 48.02% base (n=988)

![A13 Tower Bottom, OP 4h](charts/top6_a13_tower-bottom_4h.png)

*OP, 4-hour bars, 5 April 2026. The price rose a further 3.08% over the next four 4-hour bars.*

Plain English: a long fall, then a small candle that goes nowhere, then a long rise. The chart draws the shape of a tower's base — a rounded bottom. The textbook story is that the fall exhausted itself, the market paused, and the buyers came back.

**This chart is the trap, and it is included deliberately.** A13 is the one top pattern whose split-sample fails: on the mixed set, 59.0% in the first 70% and 46.3% in the last 30%, below its 47.7% base. On full-window coins it is worse: 40.89% in the last 30% against a 48.02% base. A single winning picture of a pattern that stopped working is exactly how bad trading books are made. The picture is real. The edge it seems to show is not.

That is why this chapter exists. A chart can show you what happened once. Only the table in Chapter 3 can show you what happened 988 times. Never buy a book that shows you the first and hides the second.

---

# 5. The psychology — why the stories feel true and the numbers say otherwise

Candlestick psychology is a set of stories about who is trapped and who is exhausted. Every story in this chapter is real human behaviour. The question the data answers is whether the behaviour leaves a repeatable footprint. Mostly, it does not.

## Exhaustion — "the sellers have run out of sellers"

Three Stars in the South (C05) and Tower Bottom (A13) are exhaustion stories. Each push down gets weaker. The tails get longer. The sellers cannot hold the lows. The psychology is sound: a seller who has sold everything cannot push the price down further.

The data says: C05 works at 15 minutes and 12 hours in the full sample, but its 12-hour version died in the last 30% of the first sample and barely survives on full-window coins. A13 worked in the first 70% and died in the last 30% on both coin sets. Exhaustion is real as an event, but it is not a clock. Knowing the sellers are tired does not tell you when the buyers return, and by the time the pattern completes, the easy move is often already gone. The 1-bar outcomes confirm this: C05's 1-bar edge is smaller than its 4-bar edge at 15 minutes, and A13's chart example made most of its move in the first bar.

There is a second problem with exhaustion stories. They are told after the fact. When you look at a chart that has already bottomed, the exhaustion is obvious: of course the sellers were tired, look at the long tails. When you look at a chart in real time, the third small candle looks exactly like the start of a fourth, fifth and sixth small candle on the way down. The pattern is only complete when the move is over. That is true of every pattern in this book, and it is the quiet reason so many of them fail: the signal arrives after the information it contains has already been priced in.

## One-sided control — "one side owned the whole session"

Belt Holds (S02, B18) and the Marubozu (A04) are control stories. The candle opens at one extreme and closes at the other, so one side never gave an inch. The psychology is that control persists: the side that owned the day owns the next day too.

The data says these are among the best-supported cells in the test. S02 at 12 hours has n=3,074. B18 at 1 day has n=1,301. A04 at 3 days survives every cut. They survive split-sample. But their edges are 7 to 15 points on a roughly 50% base, and at 1-bar horizons they are weaker. A 63% win rate with no stop and no size is not a system. It is a coin that lands heads 63 times in 100, and the 37 tails include the days that wipe out the 63 heads if you size them equally. Chapter 7 is the receipt: even a 70.2% hit rate loses money after fees when the average win is small.

Control stories also have a selection problem. A candle that opens at its low and closes at its high is, by definition, a candle in which the price went up a lot. The next four bars start from a price that has just risen a lot. In a market where big moves are followed by reversals as often as by continuations — and our machine-learning work says momentum is anti-predictive at every timeframe, with AUCs of 0.46 to 0.49 — a control candle is as much a sign of overextension as of strength. The story picks one reading. The data does not.

## Continuation — "the trend is your friend, the pause is a breather"

Downside Gap Three Methods (C22) and Falling Window (A20) are continuation stories. A strong move, a small pause, then the move resumes. The data splits them in half: C22 is the number-two pattern in the full-window test (+16.05 points at 12 hours), A20 is the worst (minus 18.21 points at 3 days, minus 7.66 points at 1 day). Price goes up after A20 more often than base — the exact opposite of the textbook. Two patterns with the same story, opposite results.

That is what a story without a footprint looks like. The narrative fits both outcomes, so it explains everything and predicts nothing.

The honest psychological reading of A20 is not "continuation" but "capitulation washout". By the time a window has gapped down that far in crypto, the weak hands have already sold, and the next move is as likely to be a snap-back. But that is also a story, and it would need its own held-out test before anyone trades it. We do not trade stories in this book. We measure them, and when the measurement says the story points backwards, we print the measurement.

There is a wider lesson here. Continuation is the most seductive story in trading, because trends are real. Prices do trend. The mistake is to think that a three-candle shape can tell you whether this particular pause is a breather or an ending. The pause looks the same either way until the next candle arrives. By then, the pattern is complete, and the information is old.

## Indecision — "nobody knows"

The doji family is the exception that proves the rule. A doji is a candle where the open and the close are almost the same: buyers and sellers fought to a draw. The psychology — a draw means nobody is in charge — is correct, and the data agrees with it in the most boring way possible. Neutral patterns sit within 0.7 points of base at the fast timeframes, and within 3.1 points at 1 day and 3 days, where counts are smaller. A draw predicts nothing, in either direction.

One doji is the exception: Dragonfly Doji (B08) at 12 hours clears +6.67 points (n=1,163, last 30% 51.34%). A dragonfly has a long tail below and almost no tail above: the price fell hard during the bar and came all the way back. The story is that buyers defended the low. It survives every cut. It is also a single cell, at one timeframe, with an edge that fades in the last 30% from 53.40% to 51.34%. We list it because the table lists it, not because we believe in it.

A pattern that says "I don't know" is the most honest pattern in the book, and the least useful. That is not a joke. It is a standard to judge the others by. If a pattern cannot beat "I don't know", it has no business in a trading book.

## The meta-lesson

The stories are about why a shape forms. The test is about what happens next. Those are different questions, and 25.9 million bars say the first does not answer the second — not for the 60 patterns tested before, and not for the 40 new ones tested here.

That does not mean psychology is useless in markets. Fear and greed are real. Exhaustion is real. Capitulation is real. What the data says is that these forces do not leave a repeatable footprint in the shape of three or four candles. They leave their footprint in volume, in volatility, in the size of moves — and even there, as Chapter 7 shows, the footprint is too small to monetise after fees at retail size.

If you love the stories, keep them. They are good stories. They explain the past beautifully. Just do not mistake an explanation of the past for a prediction of the future. That mistake is the most expensive one in trading, and it is the mistake this book exists to prevent.

---

# 6. Three real trades — the path is where accounts die

A win rate counts the close four bars later. It does not count the path. This chapter is about the path.

Each example below is a real occurrence from the data, in a different timeframe. One loses. One wins. One wins on paper and would have destroyed an account on the way. Together they show why a win percentage, on its own, tells you almost nothing about what trading a pattern actually feels like — or costs.

## Example 1 — 15 minutes: Bullish Engulfing (B01), BONK, 22 January 2025 — loss, −3.00%

![B01 Bullish Engulfing, BONK 15m](charts/example1_b01_bullish-engulfing_15m.png)

*BONK, 15-minute bars, 22 January 2025. A small red candle, then a big green candle that swallows it whole. The pattern completed, and BONK fell 3.00% over the next four 15-minute bars — down 1.78% in the very next bar.*

What happened: a small red candle, then a big green candle that swallows it whole. This is the textbook's most famous bullish reversal. The green candle opens below the red candle's close and closes above the red candle's open. Buyers, the story goes, have overwhelmed sellers in a single bar.

The pattern completed, and BONK fell 3.00% over the next hour. It fell 1.78% in the very next bar. The most famous pattern in the book is a coin flip that lands tails slightly more often: pooled, B01 at 15 minutes wins 47.1% against a 49.1% base. Below base.

This is the losing example on purpose. Most real occurrences of famous patterns look exactly like this, and a book that only shows winners is lying by selection. If you traded every Bullish Engulfing on every coin at 15 minutes, you would lose slightly more often than you win, before fees. After fees, you would lose more.

There is a reason the most famous pattern is the worst advertisement for patterns. Fame is not evidence. Bullish Engulfing is famous because it is easy to draw, easy to explain, and dramatic to look at. None of those things is a reason to believe it predicts anything. The data says it does not.

## Example 2 — 12 hours: Shooting Star (S08), STRK, 27 March 2024 — win, −3.01%

![S08 Shooting Star, STRK 12h](charts/example2_s08_shooting-star_12h.png)

*STRK, 12-hour bars, 27 March 2024. A candle with a long tail on top and a small body at the bottom. The pattern completed, and STRK fell 3.01% over the next four 12-hour bars — down 1.15% in the next bar.*

What happened: a candle with a long tail on top and a small body at the bottom. Buyers pushed the price high, sellers dragged it back down, and it closed weak. The textbook says the buyers tried and failed, and the fall will continue.

The pattern completed, and STRK fell 3.01% over the next two days. Pooled, S08 at 12 hours wins 59.2% against a 53.5% base on the mixed set (n=8,533), and 58.43% against a 53.27% base on full-window coins (n=10,506). It holds in the last 30% (60.91% on full-window coins) and clears the naive Bonferroni bar. It is one of the 18 cells that survive every cut we applied.

And it is still not a recommendation. No single coin has 100 occurrences. The 1-bar edge is smaller than the 4-bar edge. And a 58% win rate with an average win of about 3% and an average loss of about the same size, traded with a 0.15% fee on every round trip, is a marginal proposition at best — before slippage, before the days when the pattern fires on twenty coins at once and you cannot take them all, before the days when it fires and the price gaps against you.

This example is here to show that winning examples exist. They do. The test found 46 cells that beat their base rate by 5 points. The question was never whether winning examples exist. The question was whether winning examples add up to a system. They do not, for the reasons in Chapter 3: clustered events, no per-coin replication, no cross-timeframe replication, and edges that fade when you need them most.

## Example 3 — 3 days: Piercing Line (B04), ALGO, 22 December 2024 — win over four bars, +2.25% — but −15.95% in the very next bar

![B04 Piercing Line, ALGO 3d](charts/example3_b04_piercing-line_3d.png)

*ALGO, 3-day bars, 22 December 2024. A long red candle, then a green candle that opens below the low and closes above the midpoint of the red candle's body. The pattern completed, and ALGO rose 2.25% over the next four 3-day bars. But the very next bar fell 15.95%.*

What happened: a long red candle, then a green candle that opens below the low and closes above the midpoint of the red candle's body. Buyers stepping in hard after a fall. The pattern completed, and ALGO rose 2.25% over the next twelve days.

But the very next bar fell 15.95%. Anyone who bought the pattern and held through that bar with no stop lost a sixth of their money before the "win" arrived. Anyone who bought it with a stop — say, 5% below entry — was stopped out on the first bar and never saw the win at all. Anyone who bought it with a 10% stop was stopped out too. Only a trader willing to sit through a 16% drawdown on a single position would have collected the +2.25%.

Pooled, B04 at 3 days wins 49.67% against a 41.17% base on the mixed set (n=772) and 51.66% against a 40.57% base on full-window coins (n=981). It survives the naive cuts on the mixed set. On full-window coins its split fails: 40.42% in the last 30%, a hair below its 40.57% base. The pattern that produced this chapter's most dramatic chart stopped working in the recent data.

This is the single most important chart in the book. A win rate counts the close four bars later. It does not count the path, and the path is where accounts die. Every win percentage in Chapter 3 hides a path like this one. Some paths are gentle. Some pass through minus 16% on the first bar. The win rate cannot tell them apart. A trading system needs the path, the exit, and the size. This test has none of those, by design — and that is why no number in this book is a trading system.

Think about what the path means for position sizing. If you risk 1% of your account per trade, a 16% adverse move costs you 0.16% of your account — survivable. If you risk 10% per trade, it costs you 1.6% — painful. If you go all in, it costs you 16% — and you need a 19% gain just to get back to where you started. The pattern does not tell you how big to bet. No pattern does. That is a separate decision, and it is the decision that determines whether you survive long enough for any edge — if you had one — to show up.

---

# 7. Machine learning — the 67%-win-rate that loses money

Candlestick patterns are the old way of predicting prices: look at a shape, guess the direction. Machine learning is the new way: feed a computer thousands of examples, let it find the shape itself. We tested both. Both failed, in the same way, for the same reason: fees.

## What we did

Two rounds, on each dataset. First, blank-slate: a fresh model given only price and volume, ten features, barred from reading any prior report, so it could not be guided toward what we already believed. Then informed: a model given everything we knew, including the five best hypotheses from the earlier work, and asked to rescue the signal.

The test harness is strict. Chronological splits only: the model trains on the first 60% of the data and is tested on the last 40%, then again on a second split. Never shuffled. Shuffled testing — mixing past and future, then testing on a random sample — manufactures fake edges. Our own scanner ensemble scored 0.609 shuffled and 0.524 to 0.529 purged. The shuffled number is a mirage. The bar for a model to be believed is an AUC above 0.53.

AUC is the area under the curve. It measures how well a model ranks its predictions: if you take a random up-move and a random down-move, how often does the model score the up-move higher? An AUC of 0.50 is a coin flip. An AUC of 1.00 is perfect. An AUC of 0.53 is the bar we set — barely better than chance, but better in a way that survives purging and walk-forward testing.

Fees are 0.15% per round trip. Every buy-and-sell costs 0.15%. And the Deflated Sharpe Ratio — DSR — is the Sharpe ratio adjusted for the number of models we tried. A Sharpe ratio measures return per unit of risk. A DSR above 0.95 means the result is probably real. Below that, it could plausibly be the best of many lucky tries.

## Blank-slate: one cell clears the bar, and it loses money

On the mixed 200-coin set, pooled test AUCs run from 0.51 to 0.54 across all timeframes and both models (logistic regression and LightGBM). Only one cell clears the 0.53 bar on both splits: 15-minute next-bar LightGBM, at 0.554 and 0.538. On the full-window set, the same cell scores 0.562 and 0.539 — slightly better measured, with more bars per coin.

That cell is short-horizon mean reversion. The dumb version of the rule — bet against the last bar, known as REV1 — scores 0.540 and 0.533 on its own. Momentum is anti-predictive everywhere, with AUCs of 0.46 to 0.49: betting that the price keeps going the way it just went loses more often than chance. The hit rate never beats the majority class anywhere. At 15 minutes, the model is right 56.7% of the time against a 56.8% base rate — it never beats "always guess the majority direction".

And that one clearing cell is untradable. At a 1-bar hold, it loses net of fees at every confidence decile. The top decile — the model's most confident 10% of predictions — has a 67.7% hit rate on the mixed set and a 70.2% hit rate on full-window coins. Gross, it makes +0.056% per trade on the mixed set and +0.067% on full-window coins. Net of the 0.15% round-trip fee, it loses 0.094% per trade on the mixed set and 0.083% per trade on full-window coins.

Read that slowly. The model is right seven times out of ten on its best predictions. It still loses money on every trade, on average. The wins are small. The losses are bigger. The fee takes 0.15% off every round trip, win or lose. A 70% win rate with an average win smaller than the average loss, minus fees, is a losing system. This is the lesson the whole book is built around: a win rate is not a profit. A win rate without the size of wins and losses, and without fees, is a story, not a system.

The Deflated Sharpe Ratio fails decisively. Net DSR at 50 trials is 0.088, 0.080 and 0.097 for logistic regression, LightGBM and XGBoost on the mixed set, and 0.068 and 0.043 on the full-window set. The bar is 0.95. Gross Sharpe looks good — 1.96 to 2.10 annualised on the mixed set, 1.94 on the full-window set — but fees plus multiple-testing kill it. Bitcoin-only DSR is about 0.02. There is no edge hiding in the biggest coin either.

Two artefacts are worth naming, because they show how easily a model can fool you. BTTC, a coin priced at about one-millionth of a dollar, scored an AUC of 0.88 — apparently spectacular. It is a tick-grid artefact: BTTC has only 183 distinct closing prices in 96,192 fifteen-minute bars, and 66% of its test returns are exactly zero. Its hit rate of 0.769 never beats always predicting down, whose base rate is 0.780. The model looks brilliant and is worse than a rule that says "down, always". Excluding the strict tick-grid coins — BTTC and NEXO — barely moves the pooled result (0.562 to 0.557 on a clean refit), so the 15-minute effect is not a BTTC artefact. But excluding 80 broad-artefact coins drops it to 0.537: the effect lives disproportionately in low-price, stale coins. Only Ethereum and Bitcoin beat the majority base by more than 2 points on hit rate, at +2.5 points each.

## Informed: 0 of 5 hypotheses survived

The informed round tested five hypotheses, on each dataset. All five failed, on both.

H1: 15-minute mean reversion at longer holds rescues the signal. Failed. AUC decays with hold: LightGBM 0.562, then 0.546 at 4 bars, then 0.515 at 24 hours. Every 1-bar and 4-bar variant nets minus 0.06% to minus 0.14% per trade. The 24-hour hold's small positive net is drift at chance AUC.

H2: the later-legs crash bounce. Failed — the kill confirmed at three times the data, and harder on full-window coins. Chapter 8 is the full story.

H3: the signal is a tick-grid artefact, or lives in specific coins. Failed as an edge. The strict clean refit is 0.557, the broad exclusion is 0.537. Per-coin, 23 of 27 coins keep AUC above 0.53, but the best hit-rate advantage over base is only +2.5 points. BTTC replicates at 0.795 and still never beats base.

H4: the signal works in some regime — high volatility, trending, ranging. Failed. The edge is about 0.54 to 0.56 in every regime, with no regime special, and all 1-bar and 4-bar nets are negative.

H5: adding the top pattern flags as machine-learning features lifts any timeframe. Failed. The lift is at most +0.008 AUC, against a bar of +0.01, and net returns are still about minus 0.14% per trade. Patterns are mean reversion repackaged. They add nothing the price itself does not already say.

## The earlier arc, in brief

This is not the first time the models failed. The earlier research arc, on 100 coins, found the same null from every direction. The scanner's own ensemble scored a purged AUC of 0.524 to 0.529. The strategy bake-off found no strategy ending above $1 net of fees from a $1 start; the best was $0.9957. Trigger-fired trading was the same coin flip firing more often. Volume-only trading found a real fade — top-decile volume spikes reverse by +3.19 points, split-stable across 24 of 24 coins — and still lost 0.1191% per trade net. Whale-flow fading was real at +1.52 points and still lost 0.141% per trade net. The pattern is always the same: a small real effect, worth about +0.03% gross, against a 0.15% fee. The game is fee-shaped, not signal-shaped.

Magnitude, by contrast, is real but not monetisable. Big moves follow big moves: volatile hours follow volatile hours about 70% of the time. But direction adds nothing on big moves, and a straddle — betting on movement in either direction — cannot bank it from price data at retail fees, because the option premium is the market's price of the expected move.

## What machine learning is good for here

Machine learning is very good at finding that there is nothing to find — if you test it honestly. The harness matters more than the model. Chronological splits, purged walk-forward testing, fees included, the majority baseline printed next to every accuracy, the Deflated Sharpe Ratio instead of the raw Sharpe. Without those, a model will find an edge in shuffled noise and sell it to you. With them, the answer on 25.9 million bars is: direction is a coin flip at every timeframe, the one real signal loses money after fees at every confidence level, and no combination of features lifts any timeframe above the bar.

That is a useful answer. It is worth more than a model that claims 70% accuracy and hides the fee line.

---

# 8. The crash bounce, killed twice

Of everything in this book, the crash bounce was the closest thing to a real edge. It made real money in backtest. It replicated exactly, to the cent, in an independent implementation. And it was killed twice — once on the mixed 200-coin set, and once, harder, on the full-window set. This chapter is its autopsy, because the way it died teaches more than the way most patterns merely fade.

## The idea

The idea is simple, and it came from a fresh mind. A blank-slate challenge — a model given only candle data, no prior findings, no conclusions — found it: buy after a coin falls sharply, hold briefly, and the price bounces. The sharp one-hour drop and the one-hour bounce after it. The design was written down before the backtest ran, frozen, run once, with no rule changed after seeing results.

The refined version, the one that made the most money, was the later-legs rule. A "leg" is a single 4-hour bar down 10% or more. The first leg of a crash — a coin falling 10% with no recent crash behind it — averages minus 0.50%. Legs with one to five prior crashes behind them average +8.68%. Legs ranked fifth or later average +9.93%. The logic is intuitive: the first fall catches everyone by surprise; by the fifth fall, the sellers are exhausted and the buyers step in. Trading the later legs, at 1% sizing, turned $10 into $13.66 — plus 36.56% — over 27 months, with a maximum drawdown of 0.90%, 371 trades, and a 77.1% win rate. It replicated exactly to the cent in an independent implementation.

But it was in-sample: the rule was designed from the same buckets it was tested on. And it faded: the second half alone made only +4.30%, at +2.57% per trade. It leaned on zero-slippage fills across up to 86 simultaneous crash positions. It needed a genuinely held-out test before any size above 1%. That test is what this chapter reports.

## The kill, first time

On the mixed 200-coin set, the later-legs rule at 4 hours and 10% was re-tested with a calendar split: discovery up to 30 June 2025, verification from 1 July 2025. Discovery: 80.7% up, mean net return +10.43% (n=734). Verification: 56.4% up, mean net +0.94% (n=582). The trade simulation at 1% sizing: $18.91 down to $10.90.

The discovery success turned out to be two single days. The 6-or-more-priors bucket — 96.5% up, n=283 — is 133 events on 3 February 2025 and 110 events on 5 March 2024. Two dates. In verification there are 21 such events, at 57.1%. Take the two days away and there was never an edge at all.

That is the clustering problem in its purest form. Pooled statistics treat 283 events as 283 independent observations. They were not. They were two market-wide crash days, counted 283 times. Every pooled z-score in Chapter 3 carries the same flaw, in smaller doses. The crash bounce is the case where the flaw is big enough to see with the naked eye.

## The kill, second time — harder

On the full-window 200 coins, the kill is confirmed harder. The trade simulation: $24.65 in discovery down to $10.88 in verification. The discovery 6-or-more bucket is 98.5% up (n=407), and again it is two crash days: 179 events on 3 February 2025 and 173 on 5 March 2024 — 86% of the bucket. Verification has 36 events at 50.0%. A coin flip.

Then the last open candidate died too. The first report had left one thread open: 4-hour later legs after a fall of 15% or more, rather than 10%. On the mixed set it looked strong: verification 78.8% up, mean net +5.34% (n=193), against first legs at 42.3% and minus 2.77%. It was found by looking after the 10% rule failed, so it needed its own genuinely held-out test. The full-window set was that test, and it failed outright — no held-out test needed beyond it.

On full-window coins, the 15% later legs reverse. Discovery: 98.7% up, +18.40% (n=152). Verification: 46.8% up, minus 3.09% (n=62). First legs in verification are 70.8% up, +4.08% (n=267). The filter does not just fade. It points the wrong way. Later legs do worse than first legs. The book's last open thread is closed.

There is no remaining open thread from the first report. The later-legs rule is killed at 10% and at 15%, on two different coin sets. The bounce watch's live record is the only ongoing evidence that could revive anything it tracks, and the full-window addendum gives it no support.

## Why it looked so good

Three reasons, and each one is a lesson.

First, in-sample selection. The later-legs rule was designed by looking at the buckets. The buckets that looked best — ranks 5 and above — were the ones the rule traded. A result is only as good as the data it was not selected on. The bounce was selected on the data it was tested on, and the test flattered it.

Second, clustering. The edge lived on two days. On 3 February 2025 and 5 March 2024, the whole market crashed and bounced together. Every coin that crashed that day bounced, because the market bounced. Counting each coin as a separate success multiplies one market event into hundreds of apparent successes. Pooled win rates cannot tell one market day from a hundred independent trades. Only the autopsy can, and the autopsy says: two days.

Third, the concurrency cap. The original backtest capped concurrent positions at five, and the cap took the earliest legs — ranks 0 to 4 — and blocked rank 5 and above, which were the best bucket. Removing the cap, and trading the later legs, was the fix that made $13.66. But the fix assumed zero slippage while holding up to 86 positions at once, in the middle of a market-wide crash. In real trading, 86 simultaneous crash positions do not fill at the close price. They fill worse, or not at all. The backtest's best number is the one that depends most on an assumption no real trader can rely on.

## What survives of the bounce

Two things, both small. First, the shape: after a crash, prices do fall further before they bounce, and the bounce is real but mostly given back. Appendix A measures the shape precisely. Second, the method lesson: a fresh mind found the bounce because it did not know direction was "impossible". Keep a blank-slate check in the toolkit. When a question is declared closed, hand the raw data to a fresh instance and see what it finds. It found the strongest directional result in the archive — and the held-out test killed it anyway. That is how the process is supposed to work.

---

# 9. Does size change it? The nine-column test

Two questions from the reader who commissioned this test. Both are good questions, and both have clean answers.

Question one: does n change the result? Does a pattern behave differently when you have thousands of examples versus dozens?

Question two: does high value change the result? Does a pattern behave differently on Bitcoin — the biggest, most liquid, most watched coin — than on the average coin?

To answer them, we built a table with nine columns for every pattern. One hundred patterns, nine columns each, every cell showing win rate, base rate, n, and a Wilson interval. Every cell is shown, even the ones with n below 100. The interval is the honesty mechanism now, not suppression. The window spans a full market cycle, so even a small-n cell is drawn from bull and bear — but its interval, not its point estimate, is the number to trust.

## The nine columns, in plain words

(a) **Global, all fast timeframes pooled.** 15-minute, 1-hour, 4-hour and 12-hour results added together, for all 200 coins. A summary, not independent evidence — see the warning below.

(b) **Global, 15 minutes.** All coins, 15-minute bars only.

(c) **Bitcoin only, 15 minutes.** Just BTC, 15-minute bars.

(d) **Global, 1 hour.** All coins, 1-hour bars.

(e) **Bitcoin only, 1 hour.**

(f) **Global, 4 hours.** All coins, 4-hour bars.

(g) **Bitcoin only, 4 hours.**

(h) **Global, 12 hours.** All coins, 12-hour bars.

(i) **Bitcoin only, 12 hours.**

One-day and 3-day results are not columns in this table. They were used only to verify the calculation method. That means the Falling Window's 3-day result — minus 18.21 points — is not in this table. It is in Chapter 3, where it belongs.

**The column (a) warning, mandatory.** Pooling across timeframes double-counts the same market events at different resolutions. One 12-hour pattern contains forty-eight 15-minute bars. Column (a) is a summary, not independent evidence, and its n overstates the number of independent tests. A pattern can top column (a) on the back of one timeframe's noise. Never treat column (a) as a separate test. It is a convenient way to sort the table, nothing more.

## The top 20 by column (a)

Ranked by column (a) win rate, for patterns with n ≥ 100 in column (a):

| Rank | Pattern | Win % | Base % | Edge | n | Wilson 95% |
|---|---|---|---|---|---|---|
| 1 | C26 Bearish Side-by-Side White Lines | 60.74 | 50.75 | +9.98 | 166 | 53.1–67.9% |
| 2 | C32 Three Identical Crows | 58.92 | 50.86 | +8.06 | 194 | 51.7–65.8% |
| 3 | S04 Bearish Three-Line Strike | 58.36 | 50.82 | +7.55 | 288 | 52.4–64.1% |
| 4 | A15 Advance Block | 57.60 | 50.88 | +6.72 | 131 | 48.8–65.9% |
| 5 | A16 Deliberation (Stalled) | 54.68 | 50.94 | +3.74 | 47,731 | 54.2–55.1% |
| 6 | C06 Three Stars in the North | 54.55 | 51.00 | +3.56 | 8,830 | 53.5–55.6% |
| 7 | C05 Three Stars in the South | 54.17 | 48.98 | +5.19 | 9,587 | 53.2–55.2% |
| 8 | C16 Matching High | 53.71 | 50.88 | +2.83 | 189,837 | 53.5–53.9% |
| 9 | S05 Hanging Man | 53.64 | 50.87 | +2.77 | 720,427 | 53.5–53.8% |
| 10 | C10 Bearish Harami Cross | 53.05 | 50.85 | +2.20 | 175,082 | 52.8–53.3% |
| 11 | A11 Homing Pigeon | 52.71 | 49.20 | +3.50 | 17,715 | 52.0–53.5% |
| 12 | S09 Bearish Harami | 52.68 | 50.90 | +1.78 | 268,544 | 52.5–52.9% |
| 13 | S03 Three Black Crows | 52.58 | 50.87 | +1.71 | 2,575 | 50.6–54.5% |
| 14 | S10 Bearish Doji Star | 52.56 | 50.91 | +1.66 | 160,871 | 52.3–52.8% |
| 15 | C15 Matching Low | 52.38 | 49.11 | +3.27 | 197,969 | 52.2–52.6% |
| 16 | B15 Concealing Baby Swallow | 51.77 | 49.14 | +2.63 | 2,550 | 49.8–53.7% |
| 17 | B07 Inverted Hammer | 51.55 | 49.12 | +2.42 | 769,200 | 51.4–51.7% |
| 18 | A21 Bullish Doji Star | 51.47 | 49.08 | +2.38 | 164,888 | 51.2–51.7% |
| 19 | C28 Bearish Meeting Lines | 51.45 | 50.77 | +0.68 | 2,983 | 49.5–53.4% |
| 20 | C23 Bullish Tri-Star | 51.39 | 49.13 | +2.26 | 6,421 | 50.1–52.7% |

Read the table from the bottom up and the finding jumps out. The top of the pooled ranking is small-n cells: ranks 1 to 4 have n of 166, 194, 288 and 131, and their Wilson intervals are 15 to 17 points wide. Rank 4, Advance Block, has an interval of 48.8% to 65.9% — it covers its base rate. The large-n cells sit at +3 to +5 points: rank 5 has n=47,731 and an interval of 54.2% to 55.1%, just 0.9 points wide. The bigger the n, the smaller the edge. That ordering is itself the finding.

## Does n change the result? Yes.

Small-n cells per column, out of 100 patterns: column (a) 2; (b) 15-minute global, 3; (c) Bitcoin 15-minute, 31; (d) 1-hour global, 11; (e) Bitcoin 1-hour, 40; (f) 4-hour global, 16; (g) Bitcoin 4-hour, 74; (h) 12-hour global, 19; (i) Bitcoin 12-hour, 91.

Ninety-one of 100 patterns have fewer than 100 Bitcoin occurrences at 12 hours. Their Wilson intervals are correspondingly wide: a 62% win rate on n=41 carries an interval of roughly 47% to 75%. Where n is large, win rates regress toward base. The best-measured Bitcoin cell in the table, S12 Tweezer Top at 15 minutes (n=5,248), sits within 2.2 points of the global rate. Nothing in the table survives the n test. The strong numbers live where n is small, and the large-n numbers are weak.

That is the direction noise predicts. If you test 100 patterns and most of them are coin flips, the ones that look best will be the ones you measured least. More data does not make a pattern look better. It makes it look more ordinary.

## Does high value — Bitcoin — change the result? No.

Of 400 Bitcoin-versus-global pairs, 185 disagree: the Bitcoin difference has the opposite sign to the global difference, or the gap between them is 5 points or more. But 138 of those 185 have Bitcoin n below 100. They are noise. Of the 47 with Bitcoin n ≥ 100, only 10 have a gap of 5 points or more. The largest: C33 White Hammer at 4 hours (global +2.46 points versus Bitcoin minus 6.32 points, a gap of 8.78 points, Bitcoin n=113); C29 High-Wave at 12 hours (a neutral pattern, gap minus 8.32 points, n=291); A01 Doji at 12 hours (neutral, gap minus 7.97 points, n=227); S14 at 1 hour (gap +7.83 points, n=102). Every one of the 10 fits inside a roughly 9-point Wilson interval at its Bitcoin n, and two of the 10 are neutral patterns that predict no direction anyway. Where Bitcoin is well measured, the gaps vanish. High value does not change the result. Small n does.

That matters, because it answers the most natural objection to this book: "maybe patterns work on Bitcoin, the real market, and fail on the small coins nobody trades." They do not. On Bitcoin, with the counts we have, patterns behave the same as they do everywhere else — which is to say, like coin flips with a small upward bias in the pooled numbers that disappears when you measure carefully.

## The window as one Bitcoin season

The reason for showing small-n cells at all is the shape of the window. One thousand days is roughly the average length of a Bitcoin season — the distance from one all-time high to the low of the following season. A small-n cell is therefore drawn from a full market cycle, bull and bear, not a single regime. That makes it worth showing. But its Wilson interval, not its point estimate, is the number to trust.

The Bitcoin daily data supports the shape of that claim, with two qualifications. The window opens at $62,388 on 1 March 2024 and closes at $59,923 on 27 November 2026 — nearly flat over 1,000 days, which is itself the point: the window contains a full round trip. Inside it: the March 2024 top, a $73,072 close on 13 March; a 26% drawdown to a $53,963 close on 6 September 2024, with an intraday low of $49,000 on 5 August; the January 2025 top, a $106,144 close on 21 January; a 28% drawdown to $76,322 on 8 April 2025; the cycle high, a $124,659 close and $126,200 intraday on 6 October 2025; then a 53% drawdown to $58,625 on 30 June 2026, the window's deepest fall.

Qualification one: the window contains two all-time-high regimes — March 2024 and October 2025 — not one clean season. Qualification two: the following season's low is not a confirmed bottom inside the window. The $58,625 low on 30 June 2026 is the lowest close so far, but the window ends five months later with Bitcoin still near $60,000, so whether that low holds is unknowable from this data.

The small-n cells are therefore worth showing, as the reader who commissioned this test argued. But they are worth showing with their intervals attached, and the intervals say: do not trust the point estimate. A 62% win rate on 41 occurrences is a shrug, not a signal.

---

# 10. Tokenised stocks — two animals in one ticker

Everything so far in this book has been about crypto coins. This chapter is about something new: tokens that track real stocks.

A tokenised stock is a crypto token whose price is supposed to follow a real share — Apple, Nvidia, Tesla, the S&P 500 index, gold. It trades on crypto exchanges, around the clock, including nights and weekends when the stock market is closed. The question is simple: does the token behave like the stock, like a crypto coin, or like something else?

The answer is: it depends what time it is in New York.

## What we tested

We collected tokenised traditional assets — stocks, ETFs, indices, treasuries, commodities — on Gate perpetuals first and Binance second, plus cross-checks on OKX, Bitget, KuCoin and Kraken. The main machine-learning universe is 424 Gate perpetuals with at least 500 hours of history, drawn from 534 distinct underlyings across all venues and 1,800 series totalling 5,369,060 hourly rows. Pre-IPO and private-company tokens, leveraged and inverse ETFs, Bitcoin-linked stocks, and foreign-exchange tokens were excluded — they do not test the stock-versus-crypto question. Bybit contributed nothing: its API was unreachable from our machine.

History is short and uneven. Gate's tokenised stocks mostly start in mid-2025. OKX has about 60 days, Kraken about 30. Binance has about 331 days. Every cross-venue test uses the overlap window for that pair. The machine-learning test window is November 2026 only — 27 days — and the last two weeks of it sit inside one trending regime. That is a real limitation, and it is stated here rather than hidden.

## While New York is open, the token is the stock

Market hours are weekday bars opening 09:00 to 15:00 Eastern Time, covering the 09:30 to 16:00 session. Only 21.0% of hourly bars fall in market hours. Those bars carry 43.9% of the total variance. Per hour, market-hours moves are about twice as large as off-hours moves: mean absolute 1-hour return 0.56% against 0.27%, standard deviation 1.09% against 0.64%.

Against the underlying stock, measured on 26 plain tickers — Apple, AMD, Amazon, Google, Meta, Microsoft, Nvidia, QQQ, SPY, Tesla, gold ETFs and others — the token's daily return correlates with the underlying at a median of 0.999. The range is 0.972 to 1.000 for stocks and ETFs. The token is the stock at the daily close. The median premium is +0.12%, plus or minus 0.12%: tokens trade a hair above the underlying close, tightly.

The exceptions prove the rule. TLT, a bond ETF, tracks worst: correlation 0.659, premium +1.56% plus or minus 1.71%. Gold ETFs are looser than stocks: GLD 0.895, IAU 0.964, premium standard deviation about 0.5 to 0.6%. TLT, GLD and IAU are the thin books. The liquid names are 0.99 and above.

## Overnight, the token calls the open — and nothing after it

The token trades all night while the stock market sleeps. The overnight move — 16:00 Eastern to 09:00 the next day, 17 hours — has a standard deviation of 2.44% and a mean absolute move of 1.41%. The intraday move — 09:30 to 16:00, six and a half hours — has a standard deviation of 2.31% and a mean absolute move of 1.28%. The 17-hour overnight stretch is barely more volatile than the 6.5-hour session. Off-hours, the token drifts like a quiet crypto, not like a stock.

Direction memory across the boundary is nil. The correlation between the overnight move and the next intraday move is 0.005. Sign agreement is 45.0% — a touch below 50%, a faint reversal, not continuation. The correlation between the previous intraday move and the overnight move is minus 0.054.

But the overnight move predicts the open. The token's overnight move predicts the underlying stock's opening gap — the jump from yesterday's close to today's open — at a median correlation of 0.946, ranging from 0.77 to 0.98. QQQ is 0.984, Nvidia 0.975, SPY 0.973. The overnight crypto session discovers the price the stock opens at, almost exactly.

And then nothing is left. The correlation between the token's overnight move and the underlying's next intraday return is minus 0.012. The correlation between the underlying's gap and its next intraday return is minus 0.002. The overnight move is fully priced into the open. There is no trade there. If you buy the token overnight hoping the stock will keep rising after the open, you are betting on a correlation of minus 0.012. That is a coin flip with a minus sign.

## Direction prediction: a coin flip that dies after fees

The machine-learning test, on the same strict harness as the crypto work, is a coin flip in calm weeks and momentum-flavoured only in the trending weeks of November. On Gate, logistic regression scores an AUC of 0.536 and XGBoost 0.558 on the single split (train before 30 October, test 1 to 27 November, n=9,933). On Binance, the numbers are 0.562 and 0.558 (n=4,398). The purged walk-forward tells the regime story: the first two weekly folds sit at 0.53 to 0.57, the third at 0.57 to 0.67, the fourth at 0.65 to 0.75. November was a trending month — SPY fell 4.5% on 5 November, then 1.9%, 1.0%, 2.0% and 3.7% on 16, 17, 19 and 20 November, then rose 4.6% on 23 November — and in a market-wide slide, past losers keep losing. That is a regime effect, not a general predictor. Note the last fold: logistic regression scores an AUC of 0.662 with an accuracy of 0.464, below the 0.589 majority baseline. The ranking is right and the 0.5 threshold is wrong after the regime flips. A model that is "right" at 0.66 and still loses at the natural threshold is not a trade.

Net of fees it dies, like everything else in this book. A daily strategy from the Gate model's November out-of-sample predictions, equal-weighted, held 24 hours: gross Sharpe 1.42 over 26 days, net Sharpe minus 0.28 after the 0.15% round-trip fee, total net return minus 0.65% for November. Deflated Sharpe 0.000 at both 50 and 200 trials. Twenty-six test days is far too little to believe a Sharpe anyway — and the one we have is negative.

Gold is a curiosity, not a trade: an AUC of 0.35 to 0.41 on n=156, below 0.5, with a confidence interval of 0.31 to 0.51 that touches chance. Do not trade the inverse.

## The exchanges agree — and Gate is an hour slow

Across venues, prices agree closely. On 311 bases compared across two or more perpetual venues, the overall median absolute close difference is 0.046%, and the 95th percentile is 0.52%. At the final bar, 27 November 2026 at 23:00 UTC, the median worst-venue deviation is 0.19%. The exchanges all print the same price, within about 0.05%.

Three genuine exceptions. KR200 differs by 99.9% — a units mismatch, not a pricing failure: Gate's KR200 trades at 0.57 to 0.90 while OKX and Bitget print 764 to 1,108. Returns still track; levels must never be compared raw. H100 is a real persistent gap: OKX's H100 runs 5.8% above the cross-venue median, while Gate and Bitget agree within about 1.3%. SNDK's maximum difference of 698% is a split applied on different days per venue; after the split, all five venues agree at 85.5 to 85.6.

Lead-lag: Gate lags about one hour. Every other venue's return at hour t predicts Gate's return at t+1, with correlations of 0.04 to 0.09, while Gate's return at t predicts nobody's t+1, at about 0.00. Among Binance, OKX, Bitget and KuCoin, the lag correlations are small (0.015 to 0.031) and symmetric — they move together within the hour. There is no trendsetter among them at one-hour resolution. Per-asset leader counts, out of 288 bases: Binance 93, Bitget 81, OKX 66, KuCoin 30, Gate 18.

Why Gate lags is visible in the data: 17.3% of Gate's hourly bars are zero-return — stale — against 1.7% to 3.1% for the other venues. Gate's tokenised-stock books are thin. Its price catches up to the common move an hour late. The lag is a staleness artefact, not information leadership, and at a correlation of about 0.06 with a one-hour horizon it is not a tradable edge either.

## No fortune-teller

The fortune-teller test asks: does any exchange's return predict the next hour's return of the cross-venue median price? The honest answer is no. Train correlations are about 0.005 for every venue. Test correlations in November are about 0.04 for every venue — a trending-regime artefact, identical across venues, not a venue property. Controlling for the other venues' returns at the same hour and the target's own return collapses every venue to between minus 0.013 and +0.015. The multivariate honest model, all five venues' returns predicting the median's next hour, has an R-squared of 0.0006. Six ten-thousandths of the variance explained. Nothing.

The leaky version, by contrast, reads 0.94 to 0.997: correlating each venue's same-hour return with the target's same-hour return. OKX is 0.994, Binance 0.997. That is what a lookahead "prediction" looks like — and it is exactly the shape of an earlier result that seemed to show OKX predicting the next move. OKX is not special: its honest number, 0.039, is the same as every other venue's, and its leaky number, 0.994, is the same as every other venue's. The earlier finding was the same-hour correlation wearing a predictor's clothes. The shifted predictor confirms it: using the venue's return an hour earlier gives minus 0.011 to minus 0.013, a faint two-bar reversal, not prediction. A real one-bar lead would survive in some form. It does not.

## The plain verdict

Tokenised stocks are two different animals in one ticker. While New York is open, the token is the stock. It tracks the underlying to 0.999, and its overnight session calls the next morning's open almost exactly, at a correlation of 0.95. While New York sleeps, the token is a quiet crypto: half the hourly volatility, no memory of where it came from, and no power to say where the stock goes next. You cannot predict tomorrow's direction from the token any better than from the crypto prices we already tested — a coin flip when markets are calm, a momentum echo when the whole market is sliding, and less than nothing after fees. The exchanges all print the same price within about 0.05%. Gate is just an hour slow because its book is thin. And nobody — not OKX, not anyone — can see the next hour coming.

---

# 11. What would change our minds — and what to do instead

A book that only says "it doesn't work" is half a book. The other half is: what would it take to believe, and what should you do in the meantime?

## The bar a pattern would have to clear

Nothing in this book meets the bar below. That is the point of stating it: it is a test any future claim can be run against, including ours.

A pattern would have to clear +5 points over its base rate, with n ≥ 100, and hold above base in the last 30% of the sample, and replicate on at least two timeframes, and replicate on at least one single coin with n ≥ 100, and survive a forward test — not a split-sample, but a test on data after 27 November 2026 that nobody had seen when the pattern was picked.

The closest thing to a new lead, C18 Bullish Belt Hold — Long at 3 days, fails the cross-timeframe test and the per-coin test. The best-supported survivors, S08 Shooting Star at 12 hours (n=10,506) and S12 Tweezer Top at 1 day (n=8,425), pass the first cuts and fail the per-coin test. The crash bounce passed every in-sample test we threw at it and died on the forward test. That is what the bar is for.

For a machine-learning model, the bar is the harness bar: purged walk-forward AUC above 0.53, net Deflated Sharpe above 0.95, fees included, the majority baseline printed next to every accuracy. The best model in this book scores 0.562 and a net DSR of 0.043. It is not close.

If a pattern or a model ever clears that bar, we will be the first to say so. Until then, the honest position is the null.

## Why a win percentage is not a system

A system needs four things this book's numbers do not contain: an entry, an exit, a size, and a cost.

The entry is when you buy. The exit is when you sell — a stop-loss, a take-profit, or a time rule. The size is how much of your account you risk. The cost is fees and slippage on every trade. A win percentage contains none of these. It counts the close four bars later and ignores everything in between. Chapter 6, Example 3, is the proof: a "win" of +2.25% that passed through minus 15.95% in the first bar. A trader with a 5% stop never saw the win. A trader with no stop lost a sixth of the position before the win arrived.

Fees are the quiet killer. At 0.15% per round trip, a strategy must earn more than 0.15% per trade, on average, just to break even. The best machine-learning signal in 25.9 million bars earns +0.067% gross per trade at its most confident and loses 0.083% net. The best volume fade earns about +0.03% gross against the same 0.15% fee. The game at retail size is fee-shaped, not signal-shaped. At 0.02%, or with rebates, the same coin flips could win. That is a statement about costs, not about patterns, and it is the most actionable sentence in this book: if you are going to trade at all, the fee you pay matters more than the pattern you pick.

Position sizing is the other half. Risking 1% of your account per trade means a 16% adverse move costs 0.16% of your account. Risking 10% means it costs 1.6%. Going all in means it costs 16%, and you need a 19% gain just to get back to where you started. No pattern tells you how big to bet. The pattern does not know your account size, your rent, or your stomach. Anyone who sells you a pattern without a sizing rule is selling you half a system and keeping the half that determines whether you survive.

## What to do instead

First, do not trade patterns with real money on the strength of a win rate. If you want to trade, paper-trade first — with fake money, for months, with fees included — and judge yourself by net return after fees, not by win rate. If your paper account does not make money after fees, your real account will not either.

Second, if you want exposure to crypto, the boring answers are the ones that survive this book's tests. The basis hedge — long spot, short perpetual when funding is positive — paid about 0.65% a year, net, after costs, in the earlier research, with a maximum drawdown of 0.17%. It needs a minimum account of about $6.17 at 1x leverage, because the exchange's $3.00 spot minimum is the blocker. At $10 it earns cents. It only matters with real size. It is not exciting. It is the only positive-expected-value, low-risk thing in the whole research arc. The reverse leg — long perpetual, short spot when funding is negative — is untested, because borrow costs are unknown for every coin except Bitcoin and Ethereum.

Third, treat any future claim the way this book treats claims: ask for the base rate, the n, the split-sample, and the fee-inclusive net return. Ask whether the test was chronological or shuffled. Ask whether the rule was picked on the same data it was tested on. If the seller cannot answer those questions, the seller is selling a story, not a measurement.

Fourth, remember what the earlier research found about where money actually comes from in this project: free bounty competitions, built at volume, in thin fields — not directional trading. That is a statement about this author's circumstances, not a general recommendation. But the logic generalises: the money is where the edge is measured, not where the story is loudest.

## No trading advice for a specific coin

This book recommends no coin, no trade, and no strategy. It promises no profit anywhere. Anybody who tells you that a pattern on a specific coin will make you money is either selling something or has not run the test. The test has been run. On 200 coins, over 1,000 days, the patterns do not work. That is the whole book, and it is enough.

---

# 12. Caveats appendix

This chapter collects every caveat in the book in one place, so a sceptical reader can find them without hunting.

**Multiple testing is the whole game.** 100 patterns times 6 timeframes is 600 cells. At a 5% false-positive rate you expect about 30 cells to clear a loose bar by chance. We found 46 clearing +5 points on full-window coins, and 35 on the mixed set. The naive z-scores assume occurrences are independent. They are not: hundreds of coins fire the same pattern on the same day. The crash-bounce autopsy found 352 of 407 extreme events on two dates. The true false-positive count is higher than the naive maths says, and the 18 "survivors" are the naive screen's output, not 18 discoveries.

**Base rates differ by coin and by window — and this window was brutal.** The median coin lost 86% over the 1,000 days on the mixed set, and 94.3% in the full-window selection pool. That is why the probability of being up after four bars falls from 49.26% at 15 minutes to 40.57% at 3 days, and why bearish patterns look better than they are: their base rate is the down rate, inflated by a bear window. Bitcoin's own 1-day up-rate is 50.0% while the pooled rate is 44.27%. A win rate without its base rate is a lie; a win rate with the wrong base rate is a subtler one.

**Fees kill small edges — this was measured, not asserted.** The best machine-learning signal in 25.9 million bars, with a 70.2% top-decile hit rate, loses 0.083% per trade after a 0.15% round-trip fee. Pattern win rates in this book have no fee inside them at all. A pattern that wins 55% of the time with an average win smaller than its average loss, traded with fees, loses money. The win percentages are before every cost of actually trading.

**Per-coin n is usually too small to say anything about a coin.** Not one top-46 cell has a per-coin n ≥ 100 for Bitcoin, Ethereum or BNB at the timeframe where it clears. The nine-column table shows why: 91 of 100 patterns have Bitcoin n below 100 at 12 hours. Every pooled result is diffuse across 200 coins. You cannot take a pooled 63% and apply it to the one coin you hold.

**A pattern's win percentage is not a trading system.** No stop-loss, no position size, no slippage, no fee, no holding-period rule beyond "four bars later" is inside any number in this book. Chapter 6, Example 3, is the proof: a "win" of +2.25% that passed through minus 15.95% in the first bar.

**12-hour, 1-day and 3-day bars are resampled from 1 hour, not native.** Their patterns are patterns in hourly data re-bucketed, not patterns a 3-day trader would have seen live. The 3-day cells have the biggest edges and the smallest counts — that combination is exactly what small-sample noise looks like.

**Definitions were frozen before testing, and two of them are imperfect.** The Breakaway patterns (C01, C02) never fire at 1 day or 3 days; the fifth-candle midpoint rule is the suspect, and the definition was not loosened to make them fire. The subset claim that C33 plus C34 equals B02 fails by exactly the zero-body candle count — flat candles, where open equals close, are neither white nor black, so they fall out of the colour partitions. That is a definition quirk, verified independently by all three pattern workers, not a code error. C30 and C31, single long candles, fire on about 11.5% of all 15-minute bars at below-base rates, exactly as flagged when they were defined.

**The RED hole and the duplicates are real data defects, handled, not hidden.** RED is missing 6 March 2025, 09:00 to 15:00 UTC, in every timeframe. HOT, AVAX and TLM each carry one duplicated 4-hour row in Binance's archive, and EDU carries one duplicated 1-hour row on the full-window set. All were deduplicated on the timestamp. Consumers of the dataset must do the same.

**The crash-bounce candidate is closed, not open.** The 4-hour, 15%-or-more later-legs rule was the first report's one candidate. On full-window coins it reverses: 46.8% up and minus 3.09% in verification, against 70.8% and +4.08% for first legs. There is no remaining open thread from the first report. The bounce watch's live record is the only ongoing evidence that could revive anything it tracks, and the full-window addendum gives it no support.

**The tokenised-stock test window is short.** November 2026 only — 27 days — for the machine-learning test, and the last two folds sit inside one trending regime. Gate history starts mostly in mid-2025. Long-history conclusions rest on Binance, Bitget and KuCoin. The walk-forward pattern — calm 0.53 to 0.55, trending 0.65 to 0.75 — is a hypothesis about regimes, not a measured edge.

**What would change our minds.** A pattern that clears +5 points with n ≥ 100, holds in the last 30%, replicates on at least two timeframes and on at least one single coin with n ≥ 100, and survives a forward test on data after 27 November 2026. Nothing in this book meets that bar.

---

# 13. Data appendix

Every number in this book can be checked against the source files. That is the point.

## Sources

- **Price data:** Binance Vision public spot klines, monthly zips March 2024 to October 2026, plus daily zips 1 to 27 November 2026. Free, no keys. Window 1 March 2024 to 27 November 2026, 1,002 days.
- **Mixed-coverage set:** 200 coins, 21,548,690 bars (15m 15,994,668; 1h 3,998,671; 4h 999,695; 12h 333,250; 1d 166,652; 3d 55,754).
- **Full-window set:** 200 coins, every one present for the whole window, 25,918,541 bars (15m 19,238,354; 1h 4,809,589; 4h 1,202,398; 12h 400,800; 1d 200,400; 3d 67,000). The 124 full-window coins from the mixed set plus 76 new full-window coins, 9,849,068 bars downloaded fresh.
- **Universe selection:** six categories — top market value, top gainers, most talked, most holders at window start, most holders today, seeded random (seed 20261128). Every coin verified as a live trading USDT pair in Binance exchangeInfo.
- **Pattern definitions:** the existing 60, frozen in the earlier phase-9 definitions plus amendment v2, and 40 new ones defined in a pre-registered contract before any test ran.
- **Machine learning:** logistic regression, LightGBM and XGBoost, ten price/volume features, chronological splits, purged walk-forward, 0.15% round-trip fees, Deflated Sharpe Ratio.
- **Tokenised stocks:** Gate, Binance, OKX, Bitget, KuCoin and Kraken perpetuals, 1,800 series, 5,369,060 hourly rows; underlying prices from Yahoo Finance daily data; 26 tickers for the tracking test.
- **Crash MAE/MFE:** 999,694 four-hour bars across 200 coins; 2,081 crash bars down 10% or more; 195 later-legs events under the watch's per-coin rule.

## How to reproduce it

Download the Binance Vision monthly klines for the coins listed in the universe files, for March 2024 to November 2026. Normalise timestamps — milliseconds from September to December 2024, microseconds from January 2025. Deduplicate on open time. Resample 12-hour, 1-day and 3-day bars from hourly bars, aligned 00:00 and 12:00 UTC for 12-hour, 00:00 UTC for daily, and epoch-aligned 72-hour buckets for 3-day. Apply the frozen pattern definitions. Score the close four bars after completion against the completion close, ties excluded. Compare against the unconditional base rate for the same timeframe and scope. Split the sample 70/30 by time. That is the whole test. The pattern and machine-learning code paths are documented in the source reports listed below.

## File index

- `research/book-200coin-1000day-2026-11-28.md` — the main book report, mixed-coverage 200 coins.
- `research/book-200coin-1000day/ranked-patterns.json` — the full 456-cell ranking.
- `research/book-200coin-1000day/patterns/results_{15m,1h,4h,12h,1d,3d}.json` — per-pattern pooled and per-coin results.
- `research/book-200coin-1000day/ml/blank-slate-ml.json`, `informed-ml.json` — machine learning.
- `research/book-200coin-1000day/charts/` — the nine charts used in this book.
- `research/book-200coin-fullwindow-2026-11-28.md` — the addendum, 200 full-window coins.
- `research/book-200coin-fullwindow/ranked-patterns.json` — the full 461-cell ranking (coordinator recomputation).
- `research/book-200coin-fullwindow/per-pattern-a-i.json` — the 100-by-9 table, with Wilson intervals.
- `research/book-200coin-fullwindow/patterns/results_{15m,1h,4h,12h,1d,3d}.json` — per-pattern results.
- `research/book-200coin-fullwindow/ml/blank-slate-ml.json`, `informed-ml.json` — machine learning.
- `research/rwa-ml-2026-11-28.md` — the tokenised-stock report.
- `research/final-report-2026-11-28.md` — the earlier research arc, items 6 to 10.
- `research/crash-mae-mfe-2026-11-28.md` — the crash MAE/MFE analysis (Appendix A).

## A final word

We tested 100 patterns, 200 coins, 1,000 days, and 25.9 million candles. We tested machine learning, volume, whale flows, funding rates, academic papers, Elliott Wave, channels, and crash bounces. We tested tokenised stocks on six exchanges. The answer is the same every time: direction is a coin flip at retail fees, and the stories that feel true do not leave a repeatable footprint.

That is not a reason to stop learning about markets. It is a reason to start learning from measurements instead of stories. If this book saves you the money you would have spent finding that out the hard way, it has earned its price.

*No pattern in this book is a recommendation. No coin is recommended. No profit is promised. The numbers are the content.*

---

# Appendix A. After the crash — how far it falls, how high it bounces

*Descriptive only. This appendix measures the shape of the moves after a crash. It must not be presented as reviving the bounce rule, or as a working stop-loss and take-profit system. No stop or target derived here makes the rule an edge.*

The question: for every crash that fits the live bounce-watch rule, how much further does the price fall on average before it bounces — for a stop-loss — and how high does the bounce go — for a take-profit?

The dataset is the 200-coin, 1,000-day set: 999,694 four-hour bars. A crash bar is a single 4-hour bar down 10% or more against the previous close. There are 2,081 of them. The watch's rule — the primary event — is a crash bar with at least one prior crash bar in the four bars before it, a 16-hour window, counted per coin. Entry is the crash bar's close. There are 195 such events. First legs, with zero priors, are the comparison: 1,886 events. The hold is the next four bars, 16 hours. MAE — maximum adverse excursion — is the lowest low in the hold, as a percentage below entry. MFE — maximum favourable excursion — is the highest high in the hold, as a percentage above entry.

## The direct answer

After the crash bar closes, the price falls a further 10.99% on average — 7.14% at the median — before the 16-hour hold ends. At its best it bounces 16.35% above entry on average — 12.39% at the median. But the bounce is mostly given back: the 16-hour close is only +2.49% on average, up 54.9% of the time. The fall comes first, almost always: 97.9% of events dip below entry in the very first hold bar, 98.5% dip below entry at some point in the hold, and only 59.0% close the first hold bar above entry.

The distribution is wide. A quarter of events fall 15% or more further (MAE at the 25th percentile is minus 15.11%), and a quarter bounce 24% or more (MFE at the 75th percentile is +23.82%). There is no tight "typical" drawdown to hide a stop behind.

## Stop and target hit rates — marginal, read the next section first

Share of the 195 events whose MAE goes beyond each stop level, and whose MFE reaches each target level, within 16 hours:

| Stop | % stopped out | Target | % reached |
|---|---|---|---|
| −2% | 90.3% | +1% | 95.9% |
| −3% | 82.1% | +2% | 93.3% |
| −5% | 62.1% | +3% | 90.8% |
| −8% | 47.7% | +5% | 82.6% |
| −10% | 38.5% | +8% | 69.7% |
| −15% | 25.6% | +10% | 57.9% |

A 5% stop would have cut 62% of trades. A 5% target would have been reached 83% of the time. Both numbers are true, and together they are misleading, because the stop usually fires first.

## The honest table — which fires first?

Bar by bar over the four hold bars, the first level touched wins. If one 4-hour bar touches both levels, the order is unknowable from hourly open-high-low-close data, so it is counted as stopped first — conservative for a long position — and reported as ambiguous. Mean outcome is gross, before the 0.15% round-trip fee. A trade held to the close scores its 16-hour-close return.

Pooled, n=195:

| Pair | Stop first | Target first | Neither | Ambiguous | Mean outcome |
|---|---|---|---|---|---|
| SL −3% / TP +3% | 66.7% | 33.3% | 0.0% | 45.1% | −1.00% |
| SL −5% / TP +3% | 45.6% | 53.8% | 0.5% | 27.2% | −0.67% |
| SL −5% / TP +5% | 49.2% | 50.3% | 0.5% | 19.0% | +0.05% |
| SL −8% / TP +5% | 33.8% | 64.6% | 1.5% | 9.2% | +0.49% |
| SL −10% / TP +5% | 26.7% | 69.7% | 3.6% | 6.2% | +0.69% |
| SL −5% / TP +8% | 51.8% | 44.1% | 4.1% | 10.8% | +1.03% |
| SL −8% / TP +8% | 37.9% | 54.9% | 7.2% | 5.1% | +1.37% |
| SL −10% / TP +10% | 32.3% | 50.3% | 17.4% | 1.5% | +1.78% |

For tight pairs the numbers depend heavily on the unknowable intrabar order: at SL −3% / TP +3%, nearly half the outcomes (45.1%) are ambiguous. Wide pairs are clean — 1.5% ambiguous at −10% / +10%.

In verification only (n=116), every pair loses:

| Pair | Stop first | Target first | Mean outcome |
|---|---|---|---|
| SL −3% / TP +3% | 69.8% | 30.2% | −1.19% |
| SL −5% / TP +3% | 55.2% | 44.0% | −1.45% |
| SL −5% / TP +5% | 59.5% | 39.7% | −1.00% |
| SL −8% / TP +5% | 41.4% | 56.0% | −0.57% |
| SL −10% / TP +5% | 34.5% | 60.3% | −0.61% |
| SL −5% / TP +8% | 62.9% | 33.6% | −0.36% |
| SL −8% / TP +8% | 47.4% | 44.8% | −0.23% |
| SL −10% / TP +10% | 42.2% | 38.8% | −0.59% |

The best pooled pair, SL −10% / TP +10% at +1.78% gross, is discovery-driven and still loses in verification (−0.59%). No stop-and-target pair rescues the rule in verification. Net of fees every verification pair is further underwater. This is the same kill as Chapter 8, seen from the stop-loss side.

## Splits — does the profile hold on the fresh coins?

The shape holds on the fresh coins. New-100 coins fall a further 10.87% mean and 7.35% median, and bounce 15.28% and 11.53% — nearly the same as the original 100 (minus 11.18% and 7.12%, plus 18.05% and 13.75%). What does not hold is the outcome: new-100 coins close +1.29% on average (median +0.07%, 50.8% up) against +4.41% for the original coins. Same shape, worse ending.

The discovery-to-verification collapse is in the shape too. Verification events fall almost twice as far further (MAE mean minus 13.69% against minus 7.02%) and bounce less (MFE mean +12.69% against +21.72%). The 2026 split says the same thing: MAE minus 13.69%, close minus 4.00%. The profile is not stable over time. It decayed with the rule.

First legs, for comparison (n=1,886): MAE mean minus 6.60% and median minus 4.46%; MFE mean +11.63% and median +8.80%; close mean +4.50% and median +3.37%, 66.3% up. On the watch's own rule, first legs fall less far, bounce less high at the extreme, and end better than later legs (+4.50% against +2.49% mean, 66.3% against 54.9% up). With SL −5% / TP +5%, first legs score +0.51% mean against +0.05% for later legs. The later-legs filter — the heart of the rule — makes the per-coin trade worse, not better.

## Why the two definitions disagree

Under the global definition — priors counted across any coin in the last 16 hours, not per coin — later legs do beat first legs: MAE mean minus 5.94% against minus 8.84%, MFE +13.81% against +9.07%, close +6.38% against +0.75%, 69.9% against 57.2% up (n=1,317 against 764). The "later-legs edge" exists only when priors are counted across the whole market. Per coin, it inverts.

That is the mechanism. The apparent edge was never about a coin crashing twice. It was about market-wide crash days bouncing together. The clustering proves it: 49% of all global later-legs events sit on five dates — 10 October 2025 (159 events), 3 February 2025 (133), 20 December 2024 (129), 5 March 2024 (115), 12 April 2024 (109). A coin crashing on its own, even for the second time in 16 hours, does not bounce better than a first leg. It falls further first and ends worse.

Per-coin priors can only be 1 to 4 — four bars in the window — so the first report's 6-or-more bucket (283 events, 96.5% up, two dates) is structurally impossible under the watch's rule. It exists only under the global definition. The watch never fires on a "6 or more priors" setup.

## Plain verdict

After a crash under the watch's rule, price falls a further 11% on average (7% median) before the 16-hour hold ends, and bounces 16% above entry on average (12% median) at its best — but gives most of it back (+2.5% at the close, 55% up). In verification it is worse on every number: minus 13.7% further down, +12.7% bounce, minus 4.4% at the close. A stop has nowhere cheap to hide: minus 5% gets hit 62% of the time, minus 10% still 39%, minus 15% still 26%. A +5% target is reached 83% of the time — but the stop fires first about half the time at SL −5% / TP +5%, and the pair averages +0.05% gross, minus 1.00% in verification. No stop-and-target pair makes the rule profitable in verification. The shape holds on fresh coins. The outcome does not. Whatever the bounce was, it was market-wide crash days, not per-coin repetition — and that is exactly what Chapter 8 already showed.

*End of manuscript.*
