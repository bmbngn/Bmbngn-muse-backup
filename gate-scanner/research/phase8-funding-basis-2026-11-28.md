# Phase 8 — Funding / basis (delta-neutral) test — 2026-11-28

**Question:** the basis trade — long spot + short perp on the same coin, delta-neutral so
direction doesn't matter — collects the funding rate. Does it actually pay on our coins,
net of all costs, and can a tiny account capture it?

**Verdict in one line:** the trade pays almost nothing pooled (+0.65%/yr net, negative at
realistic alt spreads), the hedge itself is remarkably safe (0.17% max drawdown), the real
risk is persistent negative funding — and John cannot capture it at $1, and at $10 it
earns cents.

## 0. Window, coverage, method

- **Funding window: 2026-06-01 00:00 UTC → 2026-11-27 16:00/20:00 UTC (180 days).**
  Gate's funding endpoint enforces a 180-day wall (HTTP 400 `from time exceeds 180-day
  limit` when probed further back). Funding before 1 Jun 2026 is unavailable and was
  **not** extrapolated. This window is shorter than the Jul 2025–Nov 2026 price window
  used in Phases 2/4/7.
- **Coverage: 24 of 24 coins** in the universe have a live Gate USDT perp, a tradable
  spot pair, and complete gap-free funding history — **15,660 settlements total**
  (19 coins × 540 at 8h intervals, 5 coins × 1,080 at 4h intervals). Two workers
  fetched funding independently; their per-coin funding sums match **exactly on all
  24 coins** (counts, first/last timestamps, sums to <1e-12).
- **Trade tested:** enter once at window start (buy 1 coin spot + short 1 coin perp),
  hold the whole window, exit once. No rebalancing (coin ratio stays 1:1; all drift
  is the basis). No direction prediction anywhere. No lookahead: each settlement's
  rate is credited only on its own date.
- **Prices:** Gate spot + Gate futures 1d closes, same venue — no venue mismatch.
- **Workers:** A = funding data + distribution (`worker-funding.md`), B = net yield +
  basis risk (`worker-basis.md`), C = small-account feasibility + reverse leg
  (`worker-feasibility.md`). All data and scripts in
  `~/workspace/gate-scanner/research/phase8-funding/`.

## 1. Per-coin results

Gross annualized (A) is rate-based: mean funding rate × settlements/day × 365.
Net annualized (B) is price-weighted USD funding on entry notional minus costs,
annualized over the 179.67-day window. Hedged MTM max DD (B) is the peak-to-trough
fall of long-spot + short-perp mark-to-market. Sorted by net annualized yield.

| Coin | Gross ann. % (A) | Net ann. % (B, 0.38% RT) | Net ann. % @0.58% RT | Net ann. % @1.00% RT | Hedged MTM max DD % |
|---|---|---|---|---|---|
| AR | +8.09 | **+8.25** | +7.84 | +6.99 | 1.16 |
| THETA | +8.32 | **+6.49** | +6.08 | +5.24 | 1.31 |
| UNI | +3.40 | **+6.36** | +5.95 | +5.11 | 0.48 |
| IMX | +8.57 | **+6.14** | +5.74 | +4.89 | 1.97 |
| PENDLE | +4.73 | **+5.40** | +5.00 | +4.15 | 1.00 |
| LINK | +4.00 | +3.79 | +3.38 | +2.53 | 0.23 |
| AAVE | +2.72 | +3.62 | +3.21 | +2.36 | 0.23 |
| TAO | +4.56 | +3.40 | +2.99 | +2.14 | 0.29 |
| AXS | +5.15 | +3.33 | +2.92 | +2.07 | 0.55 |
| BTC | +4.06 | +3.22 | +2.82 | +1.97 | 0.06 |
| BNB | +3.87 | +2.95 | +2.54 | +1.69 | 0.17 |
| ETH | +2.82 | +2.45 | +2.04 | +1.19 | 0.06 |
| RENDER | +3.77 | +2.19 | +1.79 | +0.94 | 0.39 |
| PEPE | +2.34 | +1.91 | +1.51 | +0.66 | 0.31 |
| FET | +2.52 | +1.24 | +0.83 | −0.02 | 0.36 |
| FIL | +1.87 | +1.15 | +0.75 | −0.10 | 0.24 |
| ARB | +1.18 | +0.83 | +0.42 | −0.42 | 0.27 |
| STRK | +1.54 | +0.57 | +0.16 | −0.68 | 0.56 |
| SOL | +0.89 | +0.50 | +0.10 | −0.75 | 0.10 |
| OP | +0.96 | +0.23 | −0.17 | −1.02 | 0.44 |
| INJ | −1.03 | −1.11 | −1.52 | −2.37 | 0.38 |
| POLYX | −9.47 | **−7.32** | −7.73 | −8.58 | 0.97 |
| QNT | −2.10 | **−13.65** | −14.06 | −14.91 | 2.86 |
| SAND | −31.36 | **−26.44** | −26.84 | −27.70 | 1.47 |
| **POOLED (equal-weight)** | **+1.31 mean / +1.42 price-wtd** | **+0.65** | **+0.24** | **−0.61** | **0.17** |

- 20 of 24 coins are net-positive after base costs; the **median coin earns +2.32%/yr
  net**. The pooled +0.65% is far below the median because four losers dominate
  (SAND, QNT, POLYX, INJ). A passive hold earns the pooled number, not the median —
  there is no ex-ante filter in this test that would have excluded the losers.
- Even the best coin (AR, +8.25%/yr) is a savings-account return, not a trading
  return, and it required holding through the full window.
- At the 1.00% round-trip stress (realistic for thin alts, whose spreads are widest),
  the pooled yield is negative and only 13 of 24 coins stay positive.

## 2. Pooled result

- Gross funding **+1.42%/yr** (price-weighted; +1.31%/yr as the plain mean of
  rate-based annualizations) → costs eat 0.77pp at base fees → **net +0.65%/yr**
  at 0.38% round trip, **+0.24%/yr** at 0.58%, **−0.61%/yr** at 1.00%.
- **Hedged MTM max drawdown: 0.17% pooled** (worst pooled day −0.08%, 2026-10-05).
  Median per-coin MTM DD 0.38%; worst coin QNT 2.86%. Including funding accrual,
  pooled equity max DD is 0.47%.
- **The risk is the funding leg, not the basis.** SAND's equity DD (13.92%) is ~10×
  its basis MTM DD (1.47%); QNT's 9.55% vs 2.86%; POLYX's 3.91% vs 0.97%. The
  hedge removes price risk almost completely; nothing hedges a funding rate that
  stays negative for six months.

## 3. Why the negative coins lost — two different mechanisms

- **SAND (−26.44%/yr net):** funding itself was deeply negative — mean
  −0.0286%/settlement, including a single **−1.1022%** settlement (110× the
  positive cap). The price fell ~51% over the window, which *softened* the bleed
  in % of entry notional.
- **QNT (−13.65%/yr net):** funding was only mildly negative (raw Σr −1.04%,
  64% of settlements positive) — but the price **doubled**, so every negative
  settlement was charged on a much larger position value. Paying funding while
  the price rises is the leveraged version of this loss. POLYX is the mirror:
  Σr −4.67% but the price fell, softening gross to −3.23%.
- Lesson: the funding P&L of an unrebalanced hedge scales with the price path,
  not just with Σr.

## 4. Structural findings (worker A)

1. **The upside is capped at +10.95%/yr for every coin.** The largest positive
   print on every 8h coin is exactly +0.0100%/settlement (4h coins +0.0050%),
   with up to 90% of settlements pinned exactly at the cap (IMX 90.1%, THETA
   84.3%, AR 82.0%). The top 3 coins are already at 74–78% of the ceiling —
   there is almost no headroom above the leaders.
2. **The downside is uncapped and dominates the losers.** Max negative prints:
   SAND −1.1022%, POLYX −0.9091%, QNT −0.3191%, AXS −0.2318% in a single
   settlement. Median funding is positive on **all 24** coins — the negative
   means are entirely a left-tail story.
3. **Five coins settle every 4h, not 8h** (TAO, RENDER, IMX, STRK, POLYX —
   `funding_interval` 14400). The task's stated `mean × 3 × 365` formula would
   understate them by exactly half. Both annualizations are in `stats.json`.
4. **October 2026 was the only negative month pooled** (−0.00343%/settlement);
   the SAND/POLYX/QNT blowouts all sit in Sep–Oct. The 180-day mean mixes a
   benign Jun–Sep with a hostile Oct.
5. **Basis is small and mean-reverting:** majors sit at +5 bps ± 1–2 bps; even
   the wildest (IMX) spans only ±~140 bps. Mean basis is positive on all 24
   coins (+4.6 to +29.8 bps) — partly a daily-close measurement artefact
   between the two books; the *change* in basis is what matters for risk, and
   that is tiny.

## 5. Small-account feasibility (worker C)

Live Gate specs, fetched 2026-11-28. Leverage assumption: **1x isolated** on the
short perp leg (liquidation 96–99.7% away — the hedge effectively cannot
liquidate; at 3x it is ~29–33% away, which a small alt can travel in a day).

- **Minimum feasible account: $6.17 at 1x** (any of 21 spot-bound coins), **$4.17
  at 3x**. Formula: N × 2.0555 at 1x, where N = max(perp min notional, $3.00
  spot min) — spot buy + 0.2% fee, perp margin N/L, perp open fee 0.075%,
  exit-fee reserve 0.275%, 5% slippage/drift buffer. Per-coin: 21 coins $6.17,
  UNI $9.94, BTC $12.28, LINK $19.26 (all at 1x).
- **$1 account: NOT feasible for any coin.** Exact blocker: Gate's **$3.00 spot
  minimum order** — the long leg alone exceeds $1. (Smallest perp minimum is
  FIL at $0.0053, but the hedge needs both legs.) Feasible from $6.17 (1x).
- **$10 account: FEASIBLE for 22/24 coins at 1x** (not BTC $12.28 or LINK
  $19.26; BTC fits at 3x for $8.29, LINK at no sane leverage). But economically
  trivial: at the ~2.5%/yr representative yield, a $10 account holding a $3
  hedge the whole 6-month window netted **+$0.02–$0.04** after the 0.55%
  round-trip fee (best case BTC at 3x: +$0.086); SOL's funding over the window
  wouldn't even have covered fees (net −$0.004). About **six cents a year** at
  full-year run rate. At 2.5%/yr on deployed capital, doubling the account
  takes ~28 years.
- Caveat: one extra round trip (re-entry after a flip) wipes out ~4–13 months
  of funding income at these yields.

## 6. Reverse leg (long perp + short spot when funding is negative)

**UNTESTED.** Spot margin borrowing exists as a product for all 24 coins, but
per-coin borrow cost could not be established from any public endpoint (the
interest-rate endpoint needs auth; Gate's loan-info page is a JS shell).
Established only for BTC (~0.11–0.42%/yr, sources disagree) and ETH (~2%/yr,
sources agree — it eats ~70% of ETH's gross funding yield). The most attractive
reverse-leg candidates (SOL negative 44% of settlements, PEPE mean |neg| funding
0.009%/8h) have **no public borrow rate**. Do not assume free spot borrowing.
Each flip between normal and reverse legs costs a 0.55% round trip, which at the
measured rates needs ~330–440 negative settlements just to pay for one flip.
Testing it properly needs an authenticated Gate account or a venue that publishes
per-coin borrow rates publicly.

## 7. Reconciliation notes (coordinator)

- **A gross vs B gross:** A is rate-based (mean × settlements/day × 365); B is
  price-weighted USD funding on entry notional. That is why B's AR net (+8.25%)
  exceeds A's AR gross (+8.09%): AR's price rose, so funding collected in USD
  exceeded rate × entry notional. Not an error — the two measures answer
  slightly different questions, and the pooled figures agree (+1.31% vs +1.42%).
- **Fee assumptions differ between workers:** B's base round trip is **0.38%**
  (spot taker 0.10% — the live published VIP 0 rate since the Jan-2024 cut,
  verified against Nov-2026 sources; perp taker 0.05%; spread 2 bps/exec).
  C used **0.55%** (spot 0.20% from the live API pair field + perp 0.075%
  from the live contract field). B's 0.58% sensitivity column (≈ C's
  assumption) gives pooled net +0.24%/yr — C's $10 earnings estimate is on the
  conservative side; under B's base costs it would be a few cents higher, and
  the verdicts do not change.
- **B's denominator caveat:** yield is on $1 of hedge notional (the spot
  purchase); the short's margin is not counted as extra capital. If it were,
  yield on total capital would be roughly halved at 2× effective leverage.
  This flatters every yield in §1 — the true return on total capital is lower.
- **B's open flag (short-leg liquidation risk) is closed by C:** at 1x the
  liquidation is 96–99.7% away on every coin.
- **Process note:** worker B's fetch script overwrote 15 of worker A's raw
  funding files mid-run (same filenames, shared directory). Worker A re-fetched
  all 24 coins afterwards and verified the final files (counts 540/1,080,
  ranges, no duplicates/gaps — 15,660 settlements); worker B's funding sums
  match A's final files exactly on 24/24 coins. No number in this report comes
  from a corrupted file. Future parallel workers must not share output
  filenames.

## 8. Verdict

- **Does the basis trade pay?** Pooled, no — **+0.65%/yr net** at honest base
  costs, +0.24% under worker C's fee assumption, **negative at realistic
  thin-alt spreads**. The median coin (+2.32%/yr) looks better only because
  four coins contribute catastrophic funding bleed; a passive hold earns the
  pooled number. The best coin in the universe pays +8.25%/yr — a savings
  account, not a trading return, and it is already at ~75% of the +10.95%/yr
  funding cap, so there is no headroom above it.
- **Is it safe?** The hedge itself, yes — pooled basis MTM max drawdown **0.17%**
  over six months including the Oct–Nov volatility. Price risk is not the reason
  to avoid this trade. The unhedged risk is the funding leg: it can stay negative
  for six months, spike to −1.1% in one settlement, and compound against you
  when the price rises.
- **Can John capture it?** Not at $1 (Gate's $3 spot minimum blocks it), and
  at $10 it earns cents per year. Minimum feasible account is **$6.17** — but
  feasibility is not profitability: at ~2.5%/yr on deployed capital, the trade
  cannot move a $10 account toward $100k in any meaningful timeframe.
- **Follow-up candidate (not ordered, hypothesis only):** re-run the same
  computation with a rule that exits a coin after N consecutive negative-funding
  days — the only version of this trade whose yield could plausibly clear costs.
  The static hold is closed as a strategy.

## 9. Files

- Consolidated report: `~/workspace/gate-scanner/research/phase8-funding-basis-2026-11-28.md` (this file)
- Worker reports: `~/workspace/gate-scanner/research/phase8-funding/worker-funding.md`,
  `worker-basis.md`, `worker-feasibility.md`
- Data: `funding_<COIN>.json` (24, worker A, verified), `stats.json`,
  `worker-basis-funding_<COIN>.json`, `worker-basis-results.json` (per-coin +
  pooled, incl. daily pooled MTM/equity series), `spot_<COIN>.json`,
  `fut_<COIN>.json` (Gate 1d candles), scripts `fetch_funding.py`,
  `worker-basis-fetch2.py`, `worker-basis-analysis.py`
