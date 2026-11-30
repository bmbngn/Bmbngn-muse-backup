# Worker B3 — S3: ASTER 12h next-4 LogReg forward trade test

Date: 2026-11-28. Item 9b (informed 3-strategies trade tests), Strategy S3.
Design: `workerB3_s3_design.md` — frozen BEFORE the backtest; code:
`workerB3_s3.py`; numbers: `workerB3_s3.json`.

**One-line verdict: the cell survives its first forward check — live
walk-forward accuracy 64.7% (excess +11.3pp, n=150) sits inside A2's
in-sample range (63.1–68.3%, +10.4–12.7pp) — but at 2% sizing on a single
coin it earns almost nothing: $10 → $10.08 (+0.79%), max drawdown −0.66%.
Directionally right, economically trivial; not a proven edge, and not a
tradeable one at this size.**

## Results

| Metric | Full window | Second half (Jul 2025 → Nov 2026) |
|---|---|---|
| Final capital | **$10.0794 (+0.79%)** | $10.00 → **$10.0794 (+0.79%)** |
| Max drawdown | −0.66% (trough 2026-03-05; peak $10.1013, trough $9.9715) | same (all trades are in 2H) |
| Trades | 150 | 150 |
| Win rate | 62.67% | 62.67% |
| Mean net / trade | +0.2651% | +0.2651% |
| Mean gross / trade | +0.4151% | +0.4151% |
| Best / worst trade | +12.67% / −15.73% (net, on notional) | same |

The full window and the second half coincide for S3: ASTER listed 6 Oct 2025
and the 200-row warmup ends 28 Jan 2026, so no trade exists before Jul 2025
and the second-half segment starts at the untouched $10.00. Kill-switch
never fired (equity never went near $8.00). 11 monthly model fits (first
28 Jan 2026, then the first entry decision of each month through Nov 2026).
First trade entry 2026-01-28 00:00 UTC, last exit 2026-11-24 00:00 UTC. No
open position at data end.

### Controls (daily-close convention, computed from the data)

| Control | Full window | Second-half segment |
|---|---|---|
| BTC buy-and-hold | $10.5508 (+5.51%) | $18.4429 → $10.5508 (−42.79%) |
| Equal-weight 100 coins | $7.3344 (−26.66%) | $8.5949 → $7.3344 (−14.67%) |

BTC: $57,301.86 (1 Sep 2024 close) → $60,458.01 (25 Nov 2026 close);
1 Jul 2025 close $105,681.14. EW100: $0.10 per coin at each coin's first 1d
close on/after 1 Sep 2024 (10 coins listed after 1 Jul 2025 and are held as
cash until listing). Small note: my BTC control is $10.5508 vs Part B's
headline $10.5350, and EW100 $7.3344 vs $7.3234 — the prices I used are
verified verbatim from the data (see Verification), so the ~0.15pp gap is a
convention difference in Part B's headline (probably its last close), not an
error here; no verdict changes. **S3 beats the equal-weight basket
(+0.79% vs −26.66%) but loses to BTC buy-and-hold (+0.79% vs +5.51%)** —
and that comparison flatters S3, because BTC's +5.51% is a full-window
number earned mostly in 2024–25 while S3 only traded from Jan 2026.

## Live walk-forward accuracy vs A2's in-sample cell numbers

| | Accuracy | n | Majority baseline | Excess | AUC |
|---|---|---|---|---|---|
| **Live walk-forward (all 150 entries)** | **64.67%** | 150 | 53.33% (always-down) | **+11.33pp** | **0.6271** |
| Live, Jan–Jun 2026 (77 trades) | 61.04% | 77 | 54.55% | +6.49pp | — |
| Live, Jul–Nov 2026 (73 trades) | 68.49% | 73 | 52.05% | +16.44pp | — |
| A2 split 50/50 | 64.93% | 402 | 53.73% | +11.19pp | 0.6903 |
| A2 split 60/40 (primary) | 66.46% | 322 | 53.73% | +12.73pp | 0.6703 |
| A2 split 70/30 (confirm) | 63.07% | 241 | 52.70% | +10.37pp | 0.6361 |
| A2 split 80/20 | 68.32% | 161 | 57.14% | +11.18pp | 0.7413 |

The live accuracy (64.7%) and live excess (+11.3pp) land squarely inside
A2's in-sample ranges — the cell did NOT collapse on the forward window, on
either half of it (61.0% then 68.5%). The one soft spot: live AUC 0.6271 is
just below A2's lowest split AUC (0.6361) — the model's ranking is slightly
worse than its hard calls, i.e. the 0.5 threshold is doing a little of the
work. Caveats that still apply, as stated in the design: (1) this is NOT a
clean holdout — the cell was selected as the best of 1,156 on this same
window, and the forward trades overlap A2's test bars (Jun–Nov 2026); a
genuinely fresh window needs post-25-Nov-2026 data. (2) Live accuracy is
measured on 150 non-overlapping entry bars (one per 4-bar hold), while A2
scored every bar — the two samples differ by construction. (3) n=150 is
small: the 95% Wilson interval on 64.7% is roughly [56.8%, 71.8%], and on
the 77-trade first half [49.9%, 71.3%] — the first half alone does not
exclude the majority baseline.

## Trade anatomy

- **Direction split:** 37 longs (72.97% win, +0.171%/trade) vs 113 shorts
  (59.29% win, +0.296%/trade). The model predicted down on 75% of entries
  (mean predicted P(up) 0.39, range 0.016–0.771) — consistent with ASTER's
  bearish drift over the window (P(up) on entry bars 46.7%). Direction
  accuracy: longs 73.0% correct, shorts 61.9% correct — the model is better
  at calling up-moves than down-moves, but it calls down-moves far more
  often.
- **Win rate (62.67%) vs accuracy (64.67%):** 97 of 150 direction calls
  were right, but only 94 trades won net — 3 correct calls lost money
  because the 4-bar move was smaller than the 0.15% fee. Fees cost
  0.15pp/trade against a mean gross of +0.415%/trade: about a third of the
  gross edge goes to fees.
- **Magnitude:** mean |gross return| 2.71%/trade (median 1.78%); 22 of 150
  trades moved more than ±5% net. Best trade: short entered 2026-01-28 (the
  very first trade), +12.67% net (+$0.0253). Worst trade: long entered
  2026-11-14, −15.73% net (−$0.0317) — at 2% sizing, −0.32% of equity; the
  sizing justification in the design (a −125%-of-notional short would cost
  −2.5% of equity) was never stress-tested, because no such trade occurred.
- **Monthly PnL ($):** Jan +0.0035, Feb −0.0214, Mar +0.0111, Apr +0.0146,
  May +0.0146, Jun +0.0253, Jul +0.0378, Aug −0.0279, Sep +0.0232,
  Oct +0.0172, Nov −0.0191 (cumulative +$0.0794; monthly sums rounded).
  8 of 11 months positive; no month worse than −$0.028. July 2026 was the
  hottest month (accuracy 93.75%, 15/16) and March the coldest (43.75%) —
  both are n≈15 noise, reported, not interpreted.

## Why +0.79% when the cell measured +11pp of accuracy edge

The accuracy edge is real in direction but small in money, for three
mechanical reasons, none of which is a bug:

1. **2% sizing on a 48h hold.** Mean net +0.265%/trade on 2% of equity is
   +0.0053% of equity per trade; 150 trades compound to +0.79%. The edge
   per trade is +0.27pp of notional — even 150 correct-ish calls cannot
   move $10 much at 2%.
2. **Wins are barely bigger than losses in return terms, and the edge is
   mostly hit-rate, not payoff.** The model wins 62.7% of the time but the
   mean gross move it captures is only +0.42% per trade — ASTER's 4-bar
   moves are small on average (median |move| 1.78%), so a +11pp accuracy
   edge over a ~53% baseline converts to only ~+0.27pp of expected net
   return per trade.
3. **The short side dominates and ASTER fell.** 113 of 150 entries were
   shorts; the strategy is effectively a slow bleed-down harvest, not a
   two-sided signal. It made money because ASTER drifted down over the
   window while the model timed the down legs slightly better than chance.

A back-of-envelope check: at the live win rate and payoff, sizing would
need to be ~10–13% per trade to match BTC's +5.51% over the same period —
and the design explicitly refused that sizing, because the edge is
selection-contaminated and unproven on fresh data. That refusal is the
correct call: the +0.79% is what a +11pp accuracy edge is actually worth at
prudent size on one coin.

## What this means for the cell

- **Not dead.** Of everything Part A tested, ASTER 12h next-4 is still the
  only cell whose forward accuracy matches its in-sample numbers. The
  9-cell tail is dead; this one cell is not — yet.
- **Not proven.** Selection on the full window + overlap with A2's test
  bars means this forward test is weak evidence. The honest statement is
  "survived one more window", and the only decisive test is post-25-Nov-2026
  data, which does not exist yet.
- **Not tradeable at this size.** +0.79% over 10 months at −0.66% max
  drawdown is a rounding error, not an income. It would need either much
  larger size (unjustified by the evidence) or the same edge on many
  uncorrelated coins (no other coin has it — A2 checked).
- **The AUC softness (0.627 vs 0.636–0.741 in-sample) is the thing to
  watch** on fresh data: if the ranking decays while the hard-call
  accuracy holds, the edge is threshold luck, not signal.

## Verification (recomputed independently from raw klines)

- 3 sampled trades (first, middle, last) recomputed from 12h closes:
  gross/net match the JSON to <0.001pp.
- Final equity recomputed by walking all 150 trades from $10: $10.0794,
  exact match.
- Max drawdown recomputed from the 831-bar equity curve: −0.66%, match.
- Live accuracy recomputed: 97/150 correct (64.67%), 94 wins, 37 longs /
  113 shorts, match.
- BTC control prices verified: 1 Sep 2024 close $57,301.86, 1 Jul 2025
  $105,681.14, 25 Nov 2026 $60,458.01 → full $10.5508, Jul-1 value $18.4429.
- Lookahead audit: training rows are valid rows `j` with `j+4 ≤ i`
  (label fully known at bar `i`'s close); features use only closes ≤ bar
  `i`; model refits happen only at month starts on data available then.
  First entry bar index 227 (2026-01-28 00:00 UTC) is the first bar with
  200 labelled rows, exactly as the design predicted before the backtest.
- Features/model are A2's code imported verbatim (`feats_w1`, `fit_lr`,
  `load_tf`, `resample`); 12h bars resampled from 1h, not the native 12h
  files.

## Files

- `workerB3_s3_design.md` — frozen rules (written before the backtest)
- `workerB3_s3.py` — backtest code (imports A2's feature/model code verbatim)
- `workerB3_s3.json` — all numbers, 150 trades, 12h + daily equity curves
- `workerB3_s3.md` — this write-up

## Verdict

**Survives, barely matters: $10 → $10.08 (+0.79%), max DD −0.66%, 150
trades, 62.67% win, live accuracy 64.7% (excess +11.3pp) inside A2's
in-sample range — the only cell that did not collapse forward, but worth
~8 cents at prudent size, so hold at 2% or less and re-test only on
genuinely fresh post-25-Nov-2026 data.**
