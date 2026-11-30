# Structure-TP research — can a chart level beat fixed R multiples?

Date: 2026-11-24. Research only — no scanner code was changed.
Question from John: targets today are fixed R multiples (TP1 = 1.5R, TP2 = 2.5R),
so a typical day never reaches TP1. Would a chart-structure level make a
better TP1 — the day's likely top?

Short answer: **no technique earns a place as a TP1 replacement.** At TP1
distance (~4%) the fixed level beats every structure candidate on reach and
on banked rate. The one candidate with a genuine signal is the prior daily
swing high: it reverses more often than any other level when reached
(58.6%), and it earns a small bounded trial as the **TP3** (runner) level
only. The one-sentence rule is at the end.

## Method

- **Universe:** top 15 contracts by 7d volume from
  `scan-2026-11-23-2100.json`: BTC, ETH, SOXL, XAG, XAU, SOL, SNDK, ZEC,
  SOXS, NVDA, DOGE, QQQ, OPENAI, SKHYNIX, MU.
- **Data:** Gate.io public daily candles, 110 per contract
  (~Aug 5 – Nov 23, 2026), one call each. 20-day warm-up, then 90 scored
  days per contract. NVDA and QQQ have shorter histories (62 scored days
  each). Total: **1,290 scored days**.
- **No lookahead:** every level is computed from completed prior days plus
  the scored day's own open. Outcomes use that day's high/close only.
  LONG side tested; SHORT mirrors it.
- **Definitions, precisely:**
  - ATR(14) = mean of the last 14 daily true ranges
    (TR = max(high−low, |high−prev close|, |low−prev close|)).
  - Swing high = 2-bar fractal: a day's high above the highs of the 2
    days before and the 2 days after it. It is only *confirmed* at the
    close of the 2nd day after, so at a day's open only swing highs on
    days ≤ open−3 count. Take the most recent confirmed one above the open.
  - Fib extensions: H = highest high and L = lowest low of the prior 10
    days; levels H + 0.272×(H−L) and H + 0.618×(H−L).
  - Bollinger upper = SMA20 of the prior 20 closes + 2× population
    standard deviation of those closes.
  - A level only counts on a day if it sits **above the open**; otherwise
    that day is excluded for that candidate (n_valid < 1,290 for
    SwingHigh, PrevDayHigh, BollUpper).
  - **Reached** = day's high ≥ level. **Reversed** = reached and the day's
    close < level (price touched it and closed back below — a real
    rejection, not a hairline: median close when reversed is 1.3–2.3%
    below the level). **Blew through** = reached and close ≥ level.
  - **Banked rate** = reached AND reversed, as a share of all valid days
    (days where exiting at the level captured the move and the price then
    fell back — the well-timed exit).
  - **Expected capture** = reach rate × median distance from the open.
    This is the fair cross-distance comparison: a nearer level is reached
    more often but pays less per reach.
  - **Well-timed capture** = banked rate × median distance.
- **Baseline (today's rule):** fixed +3% and +5% from the open, standing
  in for typical 1.5R / 2.5R targets. The scanner's own history (9
  actionable setups) has median TP1 distance **4.13%** and median TP2
  distance **6.88%**, so the +3%/+5% baselines sit just under the real
  TP1/TP2. Median stop distance (R) in that history is 2.75%.
- **Split handling:** Gate's candles are NOT split-adjusted. SNDK did an
  8-for-1 split on Nov 20, 2026, landing mid-session (open $750 on the
  old scale, close $81 on the new one — an −89% day in the raw data).
  Its scored days Nov 20–23 are excluded (4 days); its earlier 86 scored
  days are internally consistent pre-split prices and are kept. No other
  contract needed adjustment (largest other single-day move: SOXL −37.7%
  on Nov 5, a real crash day).

## Results

| Technique | n | Median dist | Reach | Reversed \| reached | Blew \| reached | Banked | Expected capture | Well-timed capture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ATR 0.5× | 1290 | 2.36% | 34.0% | 50.9% | 49.1% | 17.3% | 0.80% | 0.41% |
| ATR 1.0× | 1290 | 4.71% | 11.9% | 56.5% | 43.5% | 6.7% | 0.56% | 0.32% |
| ATR 1.5× | 1290 | 7.07% | 4.0% | 54.9% | 45.1% | 2.2% | 0.28% | 0.15% |
| **Swing high** | 1224 | 7.82% | 9.5% | **58.6%** | 41.4% | 5.6% | 0.74% | **0.43%** |
| Prev day high | 1285 | 1.71% | 43.3% | 48.7% | 51.3% | 21.1% | 0.74% | 0.36% |
| Fib 1.272 | 1290 | 12.15% | 2.6% | 51.5% | 48.5% | 1.3% | 0.31% | 0.16% |
| Fib 1.618 | 1290 | 17.78% | 0.7% | 22.2% | 77.8% | 0.2% | 0.12% | 0.03% |
| Bollinger upper | 1243 | 11.01% | 6.4% | 50.0% | 50.0% | 3.2% | 0.71% | 0.35% |
| Fixed +3% (TP1 proxy) | 1290 | 3.00% | 26.7% | 45.1% | 54.9% | 12.0% | 0.80% | 0.36% |
| Fixed +5% (TP2 proxy) | 1290 | 5.00% | 15.8% | 48.5% | 51.5% | 7.7% | 0.79% | 0.38% |

Per-contract reach rates are consistent across the 15 contracts (no single
contract drives the result — e.g. SwingHigh reach is 5.6–18.6% per
contract, PrevDayHigh 32–51%, ATR0.5 26–44%).

## Reading the numbers

**1. Reach is mostly a function of distance.** Nearer levels are reached
more often — that is mechanical, not an edge. The fair comparison is
expected capture (reach × distance), and it is roughly conserved:
Fixed +3% (0.80%), ATR 0.5× (0.80%), Fixed +5% (0.79%), PrevDayHigh
(0.74%), SwingHigh (0.74%), Bollinger (0.71%). Picking a nearer level
just trades distance for frequency. No technique buys a meaningfully
bigger expected capture than the fixed levels.

**2. The reversal rates cluster in a narrow band, 44–59%.** No technique
reverses dramatically more often than a fixed level. The best conditional
reversal is the swing high at 58.6% (116 days reached), then ATR 1.0× at
56.5% and ATR 1.5× at 54.9%. The swing-high edge over Fixed +5%
(58.6% vs 48.5%) is suggestive, not conclusive (z ≈ 1.7, p ≈ 0.08).

**3. The head-to-head at TP1 distance kills the working hypothesis.**
The hypothesis was TP1 = nearer of the structure target and 1.5R.
- At ~TP1 distance (4.13% median), the direct comparison is open + 1 ATR
  (median 4.71%) vs fixed +3%: the fixed level is reached **more than
  twice as often** (26.7% vs 11.9%) and banks nearly twice as often
  (12.0% vs 6.7%). ATR 1.0× loses on reach, on banked rate, and on
  expected capture (0.56% vs 0.80%). Open + k×ATR for k ≥ 1 is a
  *worse* target than a fixed percentage at the same distance.
- The nearer structure levels do beat the fixed baseline on both
  criteria — PrevDayHigh (reach 43.3%, reversal 48.7% vs 26.7%/45.1%)
  and ATR 0.5× (34.0%/50.9%) — but they sit at 1.71% and 2.36% from the
  open, **below the median stop (R = 2.75%)**. Taking the nearer would
  put TP1 at 0.62R–0.86R: banking 40% of the position for less than the
  amount risked. That breaks the exit math the whole design rests on.
  A TP1 below 1R is not a target, it is a surrender.
- Fib extensions (12–18% away, reached 0.7–2.6% of days) and the
  Bollinger upper band (11% away, reached 6.4%) are too far to be daily
  targets at all. Fib 1.618 reverses only 22% of the time when reached
  (n = 9) — when price gets that far it usually keeps going.

**4. The swing high is the only candidate with a genuine signal.**
It has the highest conditional reversal rate (58.6%), the rejections are
real (median close −1.88% below the level when it reverses), and it has
the best well-timed capture of any candidate (0.43%/day). Its distance
(median 7.82%) sits in the TP2/TP3 band (TP2 median 6.88%), not the TP1
band — so it cannot fix TP1, but it can aim the runner. The catch: it is
reached only 9.5% of days, so 90% of the time the runner would ride to
the time stop exactly as today. The effect is small by construction.

## Recommendation

**No technique earns a place as a TP1 replacement — TP1 stays at 1.5R.**
The prior daily swing high earns a small bounded trial as the TP3 level
only, because it is the one level price genuinely respects when reached.

Proposed rule, in one sentence: **TP1 stays at 1.5R, and TP3 becomes the
prior daily swing high above the entry when one exists above TP2,
otherwise TP3 stays as today.**

Notes on the trial: it touches only the 25% runner portion, and only on
days where a confirmed swing high sits above TP2 — so the downside is
bounded (the runner exits at a level that reverses 59% of the time when
reached, instead of at 2.5R). The recheck already records TP3 touches,
so the trial is measurable from the existing scan files. Expected effect
is small (well-timed capture 0.43% vs 0.38% per day on the runner
portion) and the evidence is one regime — treat it as a trial, not a
proven improvement. If John wants no change, that is also a defensible
reading of these numbers: the fixed levels are not broken, they are
just ordinary.

## Limits (honest)

- **One regime.** ~Aug 5 – Nov 23, 2026 is a single crash quarter (the
  November unwind dominates the window). The pattern may not hold in a
  trending or ranging regime.
- **Daily granularity.** A level can be touched and rejected intraday
  without the daily close showing it; the reversal test uses the daily
  close only. Intraday structure (the scanner's 4h/1h FVGs) was not
  tested here.
- **Small reached samples for far levels.** Fib 1.618 was reached on 9
  days; its 22% reversal rate is noise. SwingHigh was reached on 116
  days — the best-powered far level, and still only suggestive (p ≈ 0.08).
- **Overlapping windows.** The same 90 days are tested across 15
  contracts that move together (especially in the crash), so the 1,290
  observations are not independent — the effective sample is smaller.
- **LONG side only.** SHORT mirrors it by symmetry, but was not
  separately measured.
- **No fees, no spread, no funding in this test.** The reach/reversal
  rates are gross price moves; a level 0.62R away (PrevDayHigh) looks
  good gross and is still a bad TP1 net of the risk math.
- **SNDK split.** See the split note in the method section; 4 scored
  days excluded, 86 kept. NVDA and QQQ have shorter histories (62 scored
  days each) because Gate listed them more recently.

## Files

- `numbers.json` — full per-day table (1,290 rows), per-technique stats
  with per-contract reach rates, split log, and the scanner's historical
  TP distances.
- `backtest.py` — the script that produced the numbers (re-runnable).
