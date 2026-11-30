# Trading Challenge — item 1 of the queue

**Date:** 2026-11-28 · **Report:** `trading-challenge-2026-11-28.md`
**Working files:** `research/trading-challenge/` — `design.md` (frozen design), `controls.md` (+ `controls_compute.py`, `controls_basis_recompute.py`), `backtest.py`, `backtest_results.md`, `backtest_summary.json`, `equity_curve.csv`, `funding_detail.csv`
**Coordinator:** design → controls → engine, run in that order; the design was frozen before any backtest ran, and no rule was changed after seeing results.

## One-line verdict

**The best-effort strategy we can design from everything we know makes money — $10.1669 from $10.00 (+1.67%) over 27 months — and that is the honest answer to the challenge: survival is achievable, getting rich from $10 is not, on any rule we have tested.**

---

## 1. The strategy as designed (frozen BEFORE any backtest)

**Name: Static Top-1 Basis Hold.**

**Thesis (one paragraph):** Every directional rule tested in this program loses net of the 0.15% round-trip fee — price-only ML sits at purged AUC 0.524–0.529 with net Deflated Sharpe ≈ 0, candlesticks are coin flips, momentum reverses or vanishes, and every trigger strategy in Phases 7/7b either loses or wins only on small-n noise. The single exception is the delta-neutral basis trade (long spot + short perp), the only thing both safe (pooled hedged MTM max drawdown 0.17%) and positive (+0.65%/yr pooled net). The design therefore takes no directional bet at all: it holds cash until funding data exists, then puts the whole feasible stake into exactly one static basis hedge — the coin collecting the most funding over the trailing 7 days — at 1x, with no rebalancing, no rotation, no exit on funding signals, and a hard −10% equity kill-switch. Its honest expected gain on $10 is about ten cents, because no tested rule can move $10 toward $100k, and designing a negative-expectancy directional strategy to pretend otherwise would be designing to lose.

### Rules

| Parameter | Rule |
|---|---|
| Universe | All 24 coins (6 majors + 18 alts); none excluded ex ante |
| Timeframe / decisions | Daily 00:00 UTC marks |
| Window | 1 Sep 2024 → 27 Nov 2026 |
| Warmup | Cash Sep 2024–May 2026: Gate's 180-day funding wall means no funding data exists before 1 Jun 2026. 7-day observation warmup (21 settlements @8h / 42 @4h). **First (and only) trade: Mon 8 Jun 2026 00:00 UTC** |
| Entry (8 Jun 2026 only) | Select the coin with the **highest trailing-7-day SUM of funding rates** (sum, not mean — corrects the 4h/8h settlement asymmetry). Buy **$4.80 spot + short $4.80 notional perp, 1x isolated**, same timestamp |
| Exits | **Scheduled close Fri 27 Nov 2026 00:00 UTC only.** No exit on negative funding, no median flip, no rotation, no rebalancing |
| Sizing | $4.80 per leg (48% of equity per leg; $9.60 deployed; $0.13 idle cash) |
| Leverage | 1x isolated on the short perp leg |
| Max risk | 10% of equity ($1.00), enforced by the kill-switch, not by a stop — the position is delta-neutral |
| Max concurrent positions | 1 hedge (2 legs) |
| Max daily trades | 1 entry, on 8 Jun 2026 only; 0 on every other day |
| Kill-switch | Equity **< $9.00 at any 00:00 UTC mark** → close both legs immediately, trading stops permanently, no re-entry |

### Sizing justification (from the ruin math and the fee math)

- **How $4.80 is derived (Phase 8 worker C's formula):** minimum feasible account at 1x = N × 2.0555, where N is the hedge notional (spot buy + 0.2% fee, perp margin N/L, perp open fee 0.075%, exit-fee reserve 0.275%, 5% slippage/drift buffer). $10.00 / 2.0555 = **$4.865 maximum notional**; N = $4.80 sits just under that ceiling. It clears Gate's $3.00 spot minimum order with room to spare. Five simultaneous hedges would need $30.83 at 1x (Phase 10) — infeasible on $10, so exactly one coin is held.
- **Why 1x and not 3x:** at 3x the same $10 could carry N ≈ $7.10 and collect ~46% more funding — but at 3x the short leg's liquidation sits only ~29–33% away, "which a small alt can travel in a day" (Phase 8 §5), while at 1x liquidation is 96–99.7% away on every coin and "the hedge effectively cannot liquidate". The extra ~46% of an expected ~$0.12 gain is ~$0.05; the price is a liquidation event with no tested recovery rule. Not taken.
- **Why one trade — the ruin math forces it:** the books test bootstrapped the Turtle system's realised R-multiples over 200 trades: probability of losing >50% of equity is **8.3% at 1% risk, 40.7% at 2%, 79.9% at 5%, 96.0% at 10%** per trade, and the Kelly fraction on that system is **−0.011 — negative, i.e. the optimal bet is zero**. Every directional candidate in the archive has zero-or-negative expectancy net of fees, so any multi-trade directional design at 10% risk is a ~96%-ruin design, and even at 1% risk it is an 8%-ruin design that bleeds. This design sidesteps the table entirely: exactly one trade, delta-neutral, max loss capped at 10% of equity by the kill-switch — losing >50% of equity is impossible by construction, because there is no second trade to lose it on and no price exposure to gap through the stop.
- **Fee math (the binding constraint on everything in this archive):** one round trip costs ≈ **$0.018** on $4.80 notional (0.38% at base costs). Funding is capped at +0.03%/day per coin, so one 0.38% round trip costs **12.7 days of maximum funding** — which is exactly why the design pays it once and never again: every filter/rotation variant lost because it paid 8–28pp of turnover to save ~1pp of funding. Expected collection: top-selected coins' portfolio gross was 5.91%/yr annualised (Phase 10 V3); $4.80 × 5.91% × (172/365) ≈ **+$0.134 gross**, minus $0.018 fees → **≈ +$0.116 net**. Pooled-static anchor (if the selection adds nothing): +0.65%/yr → +$0.015 net.
- **Pre-registered expected outcome (stated before any test):** terminal **$10.02–$10.12**; worst designed-for outcome $9.00; best plausible ~$10.30. Anything materially above $10.30 should be suspected as an implementation error before being believed.

### Kill-switch rationale

The pooled hedged equity max drawdown over six months was **0.47%** (Phase 8 §2); a −10% equity move is ~20× the worst pooled drawdown ever observed and can only mean the funding leg is in a SAND/QNT-style persistent bleed (SAND equity DD 13.92%, QNT 9.55%; SAND printed a single −1.1022% settlement, 110× the positive cap). The kill-switch exists for exactly that left tail, which the basis MTM cannot hedge: "nothing hedges a funding rate that stays negative for six months" (Phase 8 §8). Price moves of any size do NOT trigger it — the position is delta-neutral.

### What was deliberately NOT included (each with its trace)

- **No ML component.** Scanner ensemble fails the Flores harness (purged AUC 0.524–0.529, net DSR ≈ 0); MDPI honest AUC 0.534 vs the paper's 0.6087; the two ML-carrying Phase 6 combinations with real trade counts lose the most (N1 $0.8075, N5 $0.7689). No ML is included, so no walk-forward requirement arises.
- **No candlesticks.** Phase 9: no pattern survives all 8 cuts; Bearish Harami collapsed on fresh coins (12h +6.40pp → +0.89pp) and its SHORT trade loses net of fees (Phase 10 §B).
- **No directional sleeve of any kind.** Channel-breakout fade: reversal is real (65.2%, p ≈ 0.012) but its own backtest is net-negative (S4 $0.9919 at 1x; −35.5% return on deployed at 20x). Triple sweep: EV −0.10R/trade, direction vanishes on fresh coins (50.8%). COT trio: fails the strict bar, edge decayed, Phase 2 backtest $0.8236. Momentum/volume selection: magnitude is predictable but magnitude is not direction, and no tested finding links any price/volume signal to future funding rates. HAR stop: survives worse than v10 (52.1% vs 58.1%); a delta-neutral position has no stop to scale.
- **No price stop / TP / time-stop on the hedge.** Hedged MTM max DD is 0.17% pooled; a price stop on a delta-neutral position has no traced justification.

Full justification trace (13 rules, each cited to a report + number) and the dropped-rules list are in `trading-challenge/design.md` §8–§9.

### Expected failure modes (stated before the test)

1. The selected coin's funding does not persist (selection adds nothing → terminal ≈ pooled anchor, ~$10.02).
2. A SAND/QNT-style funding bleed hits the selected coin (kill-switch at $9.00).
3. The basis spikes (MTM drawdown beyond the pooled 0.17% — the 0.78% realised drawdown, §2, is a mild version of this).

---

## 2. Backtest results

| Item | Result |
|---|---|
| Selected coin | **IMX** — trailing-7d funding sum **+0.002100** (42 settlements, all printed at the 4h cap +0.00005 — the maximum possible 7-day sum). Next: THETA +0.001809, POLYX +0.001740 |
| Entry | Mon 8 Jun 2026 00:00 UTC — buy $4.80 IMX spot @ $0.13525 + short $4.80 IMX perp @ $0.1348, 1x isolated |
| Exit | Fri 27 Nov 2026 00:00 UTC (scheduled; kill-switch never fired) |
| **Final capital** | **$10.1669** (from $10.00; **+1.67%** over the full window; **+3.48%** on the $4.80 deployed notional over the 172 live days) |
| Funding collected | **+$0.1844** over 1,032 settlements (mean +0.000039/settlement; 925 prints at the cap, 70 negative, no negative month) |
| Spot MTM | −$1.4913 · Perp MTM +$1.4920 · **Net MTM +$0.0007 while IMX fell 31%** — the hedge did exactly what it was supposed to do |
| Fees paid | −$0.0182 (0.38% round trip) |
| Accounting identity | 10 + 0.1844 − 0.0182 + 0.0007 = **$10.1669**, exact to < $0.000001 |
| **Max drawdown** | **$0.0782 (0.78%)**, 30 → 31 Aug 2026 — a one-day basis spike (MTM +0.245% → −1.411%, verified real closes), not funding bleed |
| Kill-switch | **Did NOT fire** (minimum daily equity $9.9905 vs the $9.00 trigger) |
| Trades | **1 entry + 1 exit = 1 round trip.** Win rate 1/1 = 100% on n = 1 — meaningless as a rate, stated only for completeness |
| Pre-registered band | **$10.02–$10.12: NOT inside — above it by $0.047**, below the "best plausible ~$10.30" cap. Re-checked before reporting rather than adjusting the design: the driver is genuine — IMX collected **8.15%/yr annualised funding** vs the 5.91%/yr top-5 average the band assumed. Failure mode #1 (selection does not persist) did not occur. |

### Equity curve (daily 00:00 UTC, `equity_curve.csv`)

Flat at $10.00 from 1 Sep 2024 to 8 Jun 2026 (cash — no funding data existed), then the live hedge: a slow, near-monotonic climb to $10.1669, minimum $9.9905 (16 Jun 2026), maximum $10.1669 at exit. No month went negative on funding.

### Splits — the cleaner read

| Segment | P&L | Composition |
|---|---|---|
| **Jun–Aug 2026** (first live segment) | **+$0.0695** | funding +$0.0870, MTM −$0.0083, entry fee −$0.0091 |
| **Sep–Nov 2026** (second live segment) | **+$0.0974** | funding +$0.0974, MTM +$0.0090, exit fee −$0.0091 |

The second segment earned **more** than the first — the opposite of the usual edge-decay pattern, and the design's required internal check passes in that sense. Both segments are in-sample by construction (see §4).

**Second-half window (Jul 2025 → Nov 2026), as the brief requested:** identical to the full-window live numbers — the strategy was cash until 8 Jun 2026, so there is no separate second-half result to report. The "cleaner read" split is degenerate here: there is no out-of-sample second half, because the strategy only traded in the last 5.5 months and the funding data only exists for that period. The Jun–Aug vs Sep–Nov split above is the meaningful internal check instead.

### Sensitivities (all re-checked, none change the verdict)

- Fees at 0.58% round trip → $10.1573; at 1.00% → $10.1371 — still above the pre-registered band.
- Worker-B literal F0 keying convention → $10.1583.
- Raw-timestamp settlement handling → $10.1671 (difference $0.0002).
- Funding engine cross-checked vs Phase 8: recomputed IMX gross +3.4063% matches `worker-basis-results.json` to 8.4e-15 pp. Selection recomputed by an independent second method (per-day Decimal sums, different code path): identical sums/counts for all 24 coins, same winner.

### Implementation ambiguities (literal readings used, flagged)

1. **Gate candle convention:** a daily candle keyed *d* closes at ~*d*+1 00:00 UTC, so entry/exit reference prices use closes keyed 7 Jun / 26 Nov. Worker B's code keyed by entry date (one day late) was not copied, since a 27 Nov-keyed close is the price at 28 Nov, after exit. Sensitivity: $0.009.
2. **Settlement timestamp jitter (0–3 s):** boundary rules use the nominal settlement slot — the 8 Jun 00:00 print (stamped 00:00:02) covers pre-entry time and is NOT credited; the 27 Nov 00:00 print IS credited.
3. **Fee split:** the design states only the $0.018 round-trip total; charged half at entry, half at exit.

---

## 3. Controls (all on a $10 start, 1 Sep 2024 → 25 Nov 2026; recomputed, not copied)

| Control | Final capital | Total return | Max DD | Note |
|---|---|---|---|---|
| **1. Buy-and-hold BTC** | **$10.54** | +5.35% | 52.97% | Entry $57,301.86 → exit $60,458.01, less 0.15% RT fee. Peak $21.75 (6 Oct 2025) → trough $10.23 (30 Jun 2026) |
| **2. Buy-and-hold equal-weight 24 coins** | **$4.93** | −50.69% | 81.87% | Only 3/24 coins finished positive. Best QNT +139.8%; worst OP −94.9%, IMX −92.8%, STRK −91.3%. Peak $22.74 (8 Dec 2024) → trough $4.12 (10 Jun 2026) |
| **3. Static basis trade (EW 24)** | **$10.15** extrapolated; **$10.03** measured | +1.45% / +0.32% | 0.47% | Reproduces Phase 8 exactly: pooled net +0.6458%/yr, MTM DD 0.1693%, equity DD 0.4698%. Full-window figure is an extrapolation — Gate funding is only observable 1 Jun → 27 Nov 2026 (179.67 days); the measured figure is $10.0318 over that sub-window |
| **4. Phase 4 scanner control S1 at 20x** | **$7.01** | −29.9% | 35.75% | Verified from raw run data (`phase4/scanner-family/results.json`: final 0.7011109166), scaled ×10 linearly. Window is 1 Jul 2025 → 25 Nov 2026, ~10 months shorter than the challenge window |

**The bar is BTC ($10.54), not the alt basket.** The challenge ($10.1669) beats the static basis extrapolation ($10.15) by $0.02 — because it picked the single best funder instead of the equal-weight pool — beats the scanner control ($7.01) and the alt basket ($4.93), and loses to BTC buy-and-hold ($10.54) on final capital while crushing it on drawdown (0.78% vs 52.97%).

---

## 4. Honesty flag — which number to believe

The strategy was designed from findings derived from this full window, so the full-window backtest is an **upper bound / consistency check, NOT out-of-sample proof**. There is no ML component, so no harness bar arises — but the same logic applies to the hand-designed rule: the trailing-7-day funding selection was chosen because Phase 10 showed it identified the best collectors *in this window*.

- **The believable expected value for repeating this is the pre-registered band, $10.02–$10.12** (top-5 average 5.91%/yr → ~+$0.12; pooled anchor +0.65%/yr → ~+$0.02). That is what the design said before seeing any result, and it is what a repeat should be expected to earn.
- **$10.1669 is the realised single draw** — one trade, one coin, one 172-day period — above the band because IMX's funding happened to sit at the cap for 925 of 1,032 settlements and persist for the whole hold. It is not an edge estimate. A different coin, or the same coin in a different half-year, could as easily land at the pooled anchor or at the kill-switch.
- **The second-half "cleaner read" does not exist for this strategy** (§2): the live period is entirely inside the second half, and entirely inside the funding-data window. The Jun–Aug vs Sep–Nov split is the only internal check, and it passes (second segment earned more), but both segments are in-sample.
- **Win rate 100% (1/1) is not a finding.** It is one trade.

## 5. What this means

- **Does the best-effort strategy make money from $10? Yes — $0.17 in 27 months.** It never risked more than 0.78% of equity, never came near its kill-switch, and its hedge worked exactly as designed while its coin fell 31%.
- **Does it move $10 toward $100k? No — not by any rule we have tested.** At the realised +1.67% per 27 months, $10 reaches $100k in roughly 3,900 years. At the pooled basis rate (+0.65%/yr) it never gets there in a lifetime. The challenge's real result is the size of the gap: the best design the archive supports earns cents, and every attempt to earn more (leverage, direction, rotation, filters) has a documented negative expected value.
- **The one thing that would change the answer** is a rule that survives the Flores harness (purged AUC > 0.53 AND net DSR > 0) on fresh data — nothing in the archive does — or a new data source that passes the same bar. Until then, the honest strategy is the one in this report: collect the funding, pay the fee once, and do not trade direction.
