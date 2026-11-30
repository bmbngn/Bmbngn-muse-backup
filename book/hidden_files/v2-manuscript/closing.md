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
