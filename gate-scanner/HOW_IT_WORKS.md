# How the Gate.io Futures Scanner Works — in Plain Language

*Last updated: 2026-11-21 (v4 multi-timeframe rebuild). Written so a
complete beginner can follow it. No trading knowledge assumed.*

## What is this thing?

A program that looks at the 25 biggest futures contracts on Gate.io (a
crypto exchange) and answers one question, twice a day: **"Is there a
trade here worth taking in the next 24 hours, and if so, which coin, how
much leverage, where do I get out if I'm wrong, and where do I take
profit?"**

It never places a trade. It only reads public data (anyone on the
internet can see it) and prints a plan. A human decides what to do with
the plan.

## The words you need

- **Long** = you profit if the price goes UP. **Short** = you profit if
  the price goes DOWN.
- **Leverage (the "x")** = borrowed size. 2x means a 1% price move
  changes your money by 2%. 10x means a 1% move changes it by 10% — in
  either direction. Bigger x = bigger wins and bigger losses.
- **Stop-loss (SL)** = the price where you admit you were wrong and
  exit, to stop the loss getting bigger.
- **Take-profit (TP)** = the price where you cash in part of the win.
- **Support** = a price level where buyers have stepped in before, so
  the price tends to stop falling there. **Resistance** = the opposite:
  sellers stepped in before, price tends to stop rising there.
- **FVG (Fair Value Gap)** = an empty price zone. When price jumps very
  fast, it skips over some prices without trading there. That empty zone
  is the gap. Price often comes back to "fill" it later. A gap *above*
  the price acts like a ceiling (supply); a gap *below* acts like a
  floor (demand).
- **ATR** = how much the price normally wiggles in one hour, on
  average. If ATR is 2%, a normal hour moves about 2% up or down.
- **Funding rate** = a small fee traders pay each other to keep the
  futures price near the real price. Positive means most traders are
  long; negative means most are short.
- **Open interest (OI)** = how much money is currently bet on a coin.
  Rising OI = new bets coming in. Falling OI = bets closing.

## The big idea: three timeframes, three jobs

One timeframe cannot do everything. A monthly chart is calm and
reliable, but its levels sit 30–160% away from the price — useless for
a trade that lasts one day. A 1-hour chart is close to the action, but
it's noisy — every little spike looks important. So the scanner splits
the job:

| Timeframe | Job | Why |
|---|---|---|
| **Monthly** | Decide the *direction* (bias) | The big picture is the least noisy. It only says "lean short" or "lean long". It never sets a price. |
| **4-hour** | Find the *structure* (where supply and demand sit) | Gaps on the 4h chart sit 2–6% from the price — close enough to matter for a 24h trade, far enough not to be noise. |
| **1-hour** | Measure the *danger* (how far price can spike against you) | One hour is the unit of a stop-hunt. The scanner looks at the worst hourly spikes of the last 3 days to size the stop. |

## Step by step, what it does

### 1. Pick the 25 biggest coins
It ranks all ~1,000 Gate.io futures contracts by how much money
changed hands in the last 7 days, and takes the top 25. Big volume =
enough buyers and sellers that you can get in and out without moving
the price yourself. (Shortcut, stated honestly: it ranks by 24h volume
first, then computes the true 7-day volume for the top 50 only, because
checking all 1,000 would take 22 minutes.)

### 2. Monthly bias — "which way is the wind blowing?"
It rebuilds monthly candles from 1,000 daily candles (Gate.io won't
give real monthly candles) and finds the monthly support and resistance
levels. Then it looks at the most recent level the price touched:
- Price holding *above* a support, or breaking *above* a resistance
  → the wind blows up → only LONG trades allowed.
- Price breaking *below* a support, or held *under* a resistance →
  the wind blows down → only SHORT trades allowed.
- No level touched in the last 1,000 hours → no opinion (neutral).

If the trade's direction fights the monthly wind, the setup is
flagged (`monthly_bias_warning`) — but since v11 (28 Nov) it is no
longer thrown out. The research measured the wind's predictive power
directly: monthly bias points the right way for the next 24 hours
50.5% of the time, against a 51.2% base rate (685 days) — exactly
chance. Blocking on it was blocking on noise. The wind still shows
in every result, and a carried position is no longer closed just
because the wind flipped either; it closes on its stop, its targets,
its time stop, a direction flip, or the reversal block.

### 3. The machine guess — three "students" vote
Three different prediction programs (XGBoost, LightGBM, and a simple
logistic regression) each look at the last 1,000 hourly candles and
guess: will the price be higher or lower 24 hours from now? They vote
together. The scanner also measures how often the vote was right in the
past (walk-forward accuracy, usually 50–73%) and compares it with just
guessing the most common direction. If the vote is worse than a coin
flip (under 50%), its opinion is ignored completely — a model worse
than chance is worse than no model.

Reasoning: no single model is close to the truth, and a GRU neural
network (the original idea) can't run here — the computer has no
graphics card and only ~600 MB of free memory. Three small, different
models voting together are more stable than one.

### 4. The ratio — "is a normal day big enough to pay for the stop?"
This is the most important filter. It asks: on a typical day, how far
does this coin move *in the direction of the trade*? (Down days only,
for a short — up days don't pay a short.) Then it subtracts the trading
fees (0.15% round trip) and the spread, and divides by the stop
distance. The result must be at least 1.0: a normal day must at least
cover the stop. If it doesn't, the trade is rejected no matter how
confident the machine is. Example from testing: HYPE scored 92.6%
confidence but its ratio was 0.66 — rejected. Confidence without
room to move is worthless.

### 5. The stop-loss — "how far can it spike against me?"
The stop is built to survive two things, and takes the wider of them:
- **Average wiggle:** 1.5× the hourly ATR (the normal hourly move).
- **Bad spikes:** the 90th-percentile worst hourly spike of the last
  3 days, plus half an ATR. This makes the stop survive 9 out of 10
  recent spikes. The single worst spike is *not* used — one coin once
  spiked 700% in an hour (a data glitch), and sizing stops for that
  would make every trade impossible.

Then the stop is nudged past the next round number (e.g. $42.00),
because stops pile up at round numbers and price often sweeps them
first. A warning flag is raised if even this stop would not survive the
single worst spike of the last 3 days ("hunt risk").

Reasoning: a stop must survive normal bad luck *and* deliberate
spikes (stop hunts). A stop that only covers the average move gets
hunted exactly when you are most right.

Since 25 Nov (v9) the stop can also move beyond the nearest order
block — see "Stops that sit behind real supply" below.

Since 26 Nov (v10) the stop also scales with how wild the market is
right now. Volatility clusters: after a wild hour, the next hour is
usually wild too (about 70% of the time, on BTC, ETH and BNB alike).
So the scanner measures the last 24 hours of hourly moves against
the coin's own 30-day normal, and does the same for BTC, ETH and BNB
together — because wildness spills across coins, a quiet coin in a
loud market is still a loud hour. It takes the hotter of the two
numbers and multiplies the stop by it, never below 1× (a calm market
never shrinks the stop) and never above 2.5×. In a normal market
nothing changes; in a wild one the stop widens, the leverage drops,
and fewer setups pass — which is the point, since the old ~1% stop
survived only about 39% of bad moves.

### 6. The targets and the leverage
- **TP1** = 1.5× the stop distance (take 40% off the table).
- **TP2** = 2.5× the stop distance (take 35% off).
- **TP3** = the expected 24h move, or TP2 if that's further (keep
  25% running).
- **Leverage** = 15 ÷ stop distance, capped at 20× and at the
  contract's own maximum. A 3% stop gives 5× leverage; a 7% stop
  gives 2×. The rule behind it: if the stop is hit, you lose about
  1.5% of the account — never more, whatever the leverage. Leverage
  is the *result* of the stop size, never the starting point.

### 7. The crowd check — "what is everyone else doing?"
A warning flag only (it never changes the result). It looks at three
things:
- **Retail traders** (small accounts): if they're piled on the
  opposite side, that *supports* the trade — the crowd is usually
  wrong at extremes.
- **Top traders** (big accounts): if they're on the opposite side,
  that *warns* against the trade — big money is usually right more
  often.
- **Order-book depth:** if far more money waits on the opposite side
  of the price, that supports the trade; if it waits on our side, it
  warns.

Score +2 or more = the crowd confirms; −2 or less = the crowd is
against; anything else = mixed. Both of today's setups are mixed:
retail says "fade them" but the big traders disagree. The scanner
shows that honestly instead of pretending the crowd agrees.

### 8. The FVG warnings — "is there a wall in the way?"
Also warnings only:
- **Stop inside supply:** if the stop price sits *inside* the
  nearest 4h gap above (for a short), a normal bounce into that gap
  sweeps the stop while the trade idea is still alive.
- **Bounce risk:** if the price sits right on top of a demand gap
  below (for a short), you're shorting into a floor — expect a bounce.
- **Target behind demand:** if TP1 sits *beyond* a demand gap below,
  the price has to smash through that floor to reach your target.

### 9. The turning-point filter — "a bounce is not a U-turn" (v5)
A falling price does not fall in a straight line. On the way from
$90,000 to $50,000, Bitcoin went up and down many times. A trader who
flipped long on every bounce made a little money each time — and missed
the generational money, which belonged to the trader who stayed short
the whole way down, because the stop-loss never got touched.

So the scanner has a rule for telling a bounce apart from a real turn.
It watches five things on the 4-hour chart:
1. **Funding percentile** — is the funding rate more extreme than
   anything in the last 10 days? (SOXL's funding hit -0.1050%, more
   negative than any settlement in 10 days — the short is maximally
   crowded.)
2. **RSI divergence** — price makes a lower low, but RSI makes a
   higher low. The sellers are pushing with less and less force.
3. **Structure break** — the last 4-hour candle closed *above* the
   highest price of the previous day. The downtrend has actually
   broken, not just paused.
4. **%B** — price is statistically stretched far below its average.
5. **Volume climax** — the biggest-volume candle in 3 days looks like
   a hammer: a long tail below, closing near the top. Panic selling
   that got bought up.

Each one scores a point. **The block only fires when the structure
break (number 3) is true AND the total is 2 or more.** A score of 2
without the break is only a warning. Why so strict? Because in a crash,
numbers 1, 2, 4 and 5 fire constantly — the market is oversold and
crowded the whole way down. If any of those alone could block a trade,
the scanner would have blocked the $90k-to-$50k short at every bounce
and missed the big move. Only the structure break says "the trend has
actually turned."

Two more promises: the filter only ever *blocks* opening a new trade.
It never closes a trade you already hold, and it never tells you to buy
the bounce. The most it can say is "don't open a fresh short right now."

### 10. The tiers — "if the big coins give nothing, look smaller"
If Tier 1 (top 25) gives zero setups, the scanner looks at ranks
26–50, then 51–100 — but with *stricter* rules each time (higher
confidence, bigger expected move, better ratio, minimum volume, maximum
spread). Smaller coins move more, but their prices are easier to push
around and their spreads are wider, so the bar goes up, not down.

Since 23 Nov there is a fourth tier, ranks 101–200 — and its bar is
*not* stricter. The measured cliff in volume and spread sits at rank
25, not between 26 and 200, so ranks 26–200 all face the same bar:
75% confidence, 3% expected move, 1.25 ratio, 0.05% spread cap, with
only the volume floor stepping down ($50M, then $20M, then $10M).
The cascade order now means "prefer the more liquid coin at the same
bar". A full four-tier run on an empty night takes about 80 minutes.

Since v11 (28 Nov) the morning (04:15) and midday (13:15) scans are
Tier 1 only — 25 contracts instead of 200. The history says why: 31
of the 32 actionable setups the scanner ever produced came from Tier
1, and the deep tiers scanned 1,015 Gate contracts for zero
actionable setups (Binance deep tiers: 353 contracts, one setup,
which lost). The full cascade still runs at 21:00, but only if Tier
1 gives nothing — the evening deep job at 21:20. The recheck (which
only looks at carried positions, not the whole universe) is
unaffected.

### 11. The expectancy check
Using the machine's accuracy as a rough win rate: expected value =
(win rate × TP1 distance) − (loss rate × stop distance). It must be
positive. It is a rough check, not a promise. One honest gap in it:
it treats "direction right" as "TP1 reached", which overstates the
edge a little — a right-direction day does not always reach TP1, since
TP1 sits above the median day's move (see the note in step 4).

### 12. The recheck — "is yesterday's trade still a good trade?" (v6)
Every scan now looks back at the previous scan's setups and asks
whether they are still worth holding. It checks, from the hourly
candles since entry, whether the stop or TP1 was already touched, and
re-judges each setup against today's read of the coin: would we still
open this trade today? A setup stays open only if it would still pass
its own tier's bar.

But the rule is **not the same morning and evening**, and that is the
whole point. The morning session is slow — the 22:00 WIB volume peak
is 2.4 times the 09:00 peak — so a morning confidence dip is usually
just noise. Closing on a slow morning would kill a setup before the
night move that could still prove it right. So:

- **Morning scan (08:00):** report only. It closes a setup only on a
  *hard* invalidation — the direction flipped with real confidence,
  the monthly bias flipped against the trade, the turning-point block
  fired, or the stop was hit. A mere confidence dip is reported as
  "weakened — evening decides".
- **Evening scan (21:00):** this is the decision. If the setup no
  longer passes its tier bar, close it before the night session —
  because the night is when the money moves, and you do not want to
  hold a dead setup into it.
- **24 hours after entry:** the setup expires and closes regardless.
  The thesis was for one day.

Live test, 22 Nov ~09:00: last night's SNDK short (was 72%
confident) had fallen to 46%, and SOXL (was 69%) to 60% — under a
flat rule both would have been closed this morning. Under the
asymmetric rule both were held: "weakened — evening decides". Tonight's
scan will make the call.

### 13. The time stop and the funding bill — "no position for eternity" (v7)
Three fixes to the logic, because a 24-hour trade has three holes:

- **Funding is a daily bill.** A perpetual charges funding every 8
  hours. Hold three days and that is 9 settlements. If funding is
  -0.05% and you are short, you pay 0.45% over three days — against
  an expected move of 1.5–4%. So the net move, the ratio and the
  expectancy now all subtract the funding cost of the hold (3
  settlements a day, from the live funding rate). A short *pays* when
  funding is negative and *earns* when it is positive; a long is the
  mirror. A setup whose funding works hard against it now fails the
  ratio outright.
- **Every setup has a close-by time.** Printed on the setup: entry +
  24 hours. When the window ends, the recheck closes the trade at
  whatever the market price is — banking a partial profit if the
  price moved our way but never reached TP1, or a small loss if it
  drifted. Right direction but never touching TP1 is a bounded
  outcome, not an infinite hold.
- **One conditional extension, never more.** At the 24-hour mark, a
  setup may live one more day — but only if it is winning, still
  passes its tier bar with fresh numbers, and the funding-adjusted
  ratio still passes for the next day. Then the stop trails to
  breakeven, so the extension risks no capital, only the profit
  already made, and the targets are re-derived from the current
  price. Maximum life: 48 hours. A losing trade never extends.

Live test, 22 Nov ~09:15: SNDK and SOXL were carried correctly with
close-by tonight 20:58 WIB. Neither is winning enough to extend, so
tonight's scan will close both at market.

Since 23 Nov the scanner runs three times a day — 04:15 (just after
the US close), 13:15 (just after the Japan close) and 21:00 (just
before the US open and the evening volume peak). Only the 21:00 scan
decides on weakness; the 04:15 and 13:15 scans only ever close a
position on a hard invalidation, because the evening scan will
re-judge everything with fresher data right before the night session.

## The TP3 trial: aim the runner at the last daily top (v8, 24 Nov)

Until now every target was a fixed multiple of the stop: TP1 at 1.5
times the stop, TP2 at 2.5 times, TP3 the further of the day's
typical move and TP2. John asked whether a chart level would make a
better target, so we backtested four of them on 90 days of daily
candles for the top 15 coins (1,290 days). The answer for TP1 was no:
at the same distance, a fixed percentage is reached more often than
open plus one ATR (27% of days vs 12%), and the nearer chart levels
sit below the stop, which would break the exit math.

One level did show a real signal: the prior daily swing high — a day
whose high beat the two days before and after it. When price reaches
it, it turns back 59% of the time. So TP3 — the 25% runner — now aims
at it when one sits beyond TP2, and stays as before when there isn't
one. TP1 and TP2 don't change. The same rule applies when a winning
position extends for a second day.

One catch, found in the live check before it went into a real scan:
in this crash the most recent swing high can sit 12–34% away (BTC
$81,194, SOXL $56.48, ETH $1,511) — a pre-crash top, not the day's
top. The backtest's signal lives only in swing highs 0–8% away
(reached 17% of days, reversed 62%); 8–15% away they were reached
under 2% of days and reversed never. So the swing only replaces TP3
when it sits within 1.5 times the TP2 distance from entry — John's
pick, 24 Nov. That cap scales with each coin's volatility, and it
keeps the runner aiming at a level it can actually reach. Live check
the same morning: BTC SHORT and ETH SHORT both use their swing lows
(inside the cap), SOXL falls back to TP2 (its swing is 29% away). The
recheck already records TP3 touches, so the trial is measurable from
the scan files either way. One more thing found while checking it:
the scanner's web calls started failing that morning — Gate's pages
kept cutting off mid-download for Python's built-in fetcher, while
curl fetched them fine — so fetching now tries curl first. Same data,
just a different way of asking for it.

## Stale anchors can't open a trade (24 Nov)

Every setup is anchored to the last time price touched a strong
monthly level, and N counts the hours since that touch. A backtest
of 257 past reads found the anchor's age predicts direction: when
the anchor was under a day old, the call was right 54% of the time;
when it was over a week old, only 39%. Five of our seven real picks
had an anchor over a week old — and all five lost. The one winner,
UNI, had an anchor 3 hours old.

So since 24 Nov, an anchor older than 168 hours (7 days) blocks the
trade: confidence is capped at 67.9%, just under the lowest bar of
68%, so no tier can take it. A position already open is judged the
same way — if its anchor has aged past a week, the next scan treats
it as weakened and closes it on weakness in the evening scan.

## Stops that sit behind real supply (v9, 25 Nov)

An order block is the last candle that went the *wrong* way before a
big move: the last up-candle before price fell hard (a bearish block,
where sellers stepped in), or the last down-candle before price rose
hard (a bullish block). The block is that candle's high-to-low range.
It only counts if the move after it was a real displacement (the
candle's body at least 1.2× the median body of the previous 20
candles), and it only stays live if no later candle has *closed*
through it — a wick poking into the block doesn't kill it, a close
through it does.

Why this exists: on 25 Nov the fresh 21:00 short setups got their
stops clipped by the 22:00 bounce — HYPE's stop at $58.15 was hit by
a $58.18 high, XRP's $0.909 by $0.9136 — while the carried positions'
wider stops survived. The wick stop is built from the last 72 hours
of mostly-downward wicks, so right after a crash leg it
underestimates how far the bounce goes. The order block is where the
sellers actually are, so a stop behind it survives the bounce.

The rule, applied right after the wick stop is computed and before
the targets, leverage, ratio and expectancy are derived from it:

- **SHORT:** find the nearest unmitigated bearish block above the
  entry (its top edge above the entry, including a block the entry
  sits inside). The candidate stop is the block's high plus a tenth
  of an ATR.
- **LONG:** mirror image — nearest unmitigated bullish block below,
  candidate stop is the block's low minus a tenth of an ATR.
- The candidate only replaces the wick stop if the trade can still
  afford it: the expected net day move divided by the candidate stop
  distance must still clear the tier's ratio bar. If it can't, the
  wick stop stays and the setup is flagged `ob_gap_flag` — the stop
  sits below supply with no affordable protection.
- If the wick stop is already beyond the block, nothing changes and
  no flag is set: the stop was already protected.

There is a second, separate gauge from the same block: **lateness**.
When the nearest supply is far away, the trade is late — most of the
move is already done — not just hard to stop. The distance from the
entry to the near edge of the block, as a percentage of the entry,
divided by the expected net day move, is `ob_distance_x_exp`. Above
4.0 the fresh setup is blocked outright (`late_block`): the supply is
more than four days' worth of expected move away. This gate touches
only fresh setups — carried positions and the recheck ignore it.

The honest limit: when the nearest supply is far, the block cannot
save the stop and the flag is all you get. On 25 Nov, XRP's nearest
block sat at $0.9796–$0.9936, about 9% above the entry, and SOL's at
$75.02–$76.18, about 12% away — both stops stayed on the wick rule
with the gap flag, and both fresh entries were blocked as late
(about 5× the expected move). HYPE's block, $59.17–$60.71, was close
enough that a 13:15-style entry at $59.33 takes the block stop at
$60.80 and still passes the ratio — the entry sits inside the block,
so the lateness distance is zero. 23 unit tests pass
(`~/workspace/gate-scanner/tests/test_ob_v9.py`).

## Scanner v11 (28 Nov): what two weeks of research changed

Three changes, all from the research, all kept small on purpose —
John's words were "even if it's weak, improvement still
improvement". A fourth followed when John asked to take the
60-pattern candlestick census into account too.

**1. The monthly wind is a warning, not a wall (see step 2).** The
bias still prints, but a setup fighting it is flagged, not rejected,
and a carried position no longer closes just because the wind
flipped. The measured power of the wind is 50.5% vs a 51.2% base —
chance. The gate was blocking on noise, and it rarely fired anyway
(71.5% of days have no anchor at all, so the wind is usually
neutral). Expect this to change little day to day; it removes a
noise filter, nothing more.

**2. Morning and midday scan 25 coins, not 200 (see step 10).** The
deep tiers produced nothing for weeks. The 21:00 scan is unchanged:
Tier 1 first, deep tiers only if Tier 1 gives nothing. The daily
contract count drops from ~600 to ~75 plus the conditional evening
deep run — about an 85% cut in work for no lost setups in the
recorded history.

**3. A new crash-bounce watch, every 4 hours.** This was the one real
directional signal the research found, and it gets its own lightweight
watch (`~/workspace/gate-scanner/bounce_watch.py`) instead of being
crammed into the 24-hour scanner. The rule, frozen from the informed
3-strategies test (S1, which replicates exactly): a single 4-hour
bar down 10% or more bounces 64.9% of the time over the next 4 bars
— but only the *later* legs. The first crash bar of a cluster
averages −0.50%; bars with 1–5 prior crash signals in the last 16
hours average +8.68%. So the watch fires a LONG setup only on a
later leg (1% sizing, hold exactly 4 bars / 16 hours, exit at close,
no stop, one position per coin). A first leg is reported as a watch
only, not a setup. The watch checks the 100-coin research universe
on Gate, 15 minutes after each 4-hour bar closes (03:15, 07:15,
11:15, 15:15, 19:15, 23:15 WIB), keeps its own state file of open
positions, and reports entries, 16-hour exits, and first legs.

The honest limits, carried into every watch report: the S1 rule is
in-sample (designed from the same buckets it was tested on) and
faded — the second half of the backtest makes +4.30% at +2.57% per
trade, not the +36.56% headline — so sizing uses the recent
+1.5–2.5% per-trade mean. It assumes zero slippage while holding up
to 86 positions at once in a crash cluster. A genuinely held-out test on fresh coins and fresh data ran 2026-11-28
and Door 1 FAILED (frozen S1 +3.75% vs +36.56% in-sample) — so the
watch reports setups at 1% sizing and nothing more, paper/monitor
only, never an edge. Every report carries a plain action line:
actionable = OPEN LONG with entry + the 16h close as the exit (no
stop-loss by design); first leg = WAIT for more candles until a
second ≥10% 4h crash before the deadline; empty run = nothing to do,
next watch time. The scanner itself still never trades.

**4. The turning-point filter lost its hammer (60-pattern census).**
The v5 filter's fifth signal used to be a "volume-climax hammer" (or
shooting star): the highest-volume 4-hour candle in 72 hours had to
*look* like a hammer. The 60-pattern census says the look adds
nothing — Hammer is +0.83 points and Shooting Star +0.88 at 15
minutes (coin flips), and both are anti-predictive on 1-day and
3-day candles (Hammer −5.03 / −11.60 points). No pattern survives
any timeframe. What *is* real is the volume: top-decile volume
spikes fade, +3.19 points, split-stable, on all 24 coins. So signal
E is now volume only: the highest-volume 4-hour candle in the last
72 hours must sit at or above the 99th percentile of 4-hour volume
over the 250 bars the scanner holds — top ~1%, with a guard so flat
volume cannot fire it. The threshold was picked by fire rate, not by
feel: 2× the median volume fires 85.9% of the time (a constant, not
a vote); the 99th-percentile rule fires 26.2% (the old hammer-shape
signal fired 18.4%), measured on 10 coins × 201 windows of live
4-hour data. The machine-learning features never used candlestick
patterns (RSI, ATR, momentum, distance to highs/lows, returns,
volume ratio), so nothing else in the scanner changes. The order
blocks (v9) are untouched too — they are stops placed behind real
supply, not a pattern prediction, and the census does not test
stops.

## What the v5 test showed (16:26 WIB, Top 5, 142 seconds)
- **XAG SHORT 69.6%, 8x** — still the only actionable setup. Entry
  $41.34, SL $42.04 (-1.69%), TP1 $40.29, TP2 $39.59. Reversal score
  1/5 (only RSI divergence on, no structure break, funding percentile
  20%) — the block stayed off, correctly.
- **SOXL SHORT 55.9%** — dropped out, but NOT because of the block.
  Its reversal score was 1/5 (only the funding extreme: percentile
  0.0%, funding -0.1488%, more negative than any settlement in 10
  days). It failed on confidence: 55.9% is below the 68% bar, down
  from 76.9% ninety minutes earlier. Honest note: confidence swings a
  lot run to run — treat any single run as a snapshot, not a verdict.
- **BTC** flipped to LONG 40.0% (price $57,946, just above monthly
  support $57,746 touched 3 hours ago) but fails on confidence anyway.
  **ETH** SHORT 43.4% fails on ratio. **XAU** SHORT 69.1% fails on
  ratio 0.91. The block fired nowhere in this test — no false alarms.

## A worked example (SOXL, 14:50 test run)

- **Coin:** SOXL (a leveraged semiconductor ETF future), SHORT.
- **Monthly bias:** SHORT — price broke below monthly support $86.01
  and now sits at $32.12. Wind blows down.
- **Machine:** 3-model vote, accuracy ~57% — weak, but above a coin flip.
- **Typical day:** moves 7.81% in our direction; after fees, 7.62%.
  Stop is 6.97% away. Ratio 7.62 ÷ 6.97 = **1.09** — just passes.
- **Stop $34.36:** survives 9 of 10 recent hourly spikes, sits past
  the $34 round number. Worst spike of 3 days was 16.48% — hunt risk
  YES, stated openly.
- **Targets:** TP1 $28.76, TP2 $26.52. **Leverage 2×** (15 ÷ 6.97).
- **Crowd:** mixed (score 0) — retail is long (supports fading them),
  top traders are also long (warns against it).
- **Warnings:** the stop sits inside the nearest 4h supply gap
  ($33.95–$35.09), so a bounce into that gap can sweep it.

## What it does NOT do (the honest limits)

- It never trades, never logs in, never holds money.
- The machine's guess is a guess: 50–73% right in testing, and its
  accuracy jumps around from run to run on wild coins.
- It only looks at the top 25 by volume (from a top-50 shortcut).
- Monthly candles are rebuilt from daily ones because Gate.io won't
  give real monthly candles.
- There is no GRU neural network, despite the original plan — the
  computer can't run one.
- A setup passing all filters is still a bet, not a certainty.
  The scanner's job is to make the bet as honest as possible, not
  to make it safe.
