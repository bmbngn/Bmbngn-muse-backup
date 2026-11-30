# Phase 8 worker B — Net yield after costs + basis risk (delta-neutral basis trade)

**Trade tested:** long spot + short USDT perp, same coin, on Gate.io, collecting funding.
**Date run:** 2026-11-27 ~20:15–21:00 UTC (03:15–04:00 WIB 28 Nov). Paper analysis only. No scanner changes.

## 0. Headline answers (for the coordinator)

- **Pooled net annualized yield (equal-weight, 24 coins): +0.65%/yr** at base costs (0.38% round trip). +0.24%/yr if the stale 0.20% spot fee applied; **−0.61%/yr** at a 1.00% round-trip cost (wide-spread alts). In words: the pooled carry is ~zero — the funding edge, such as it is, is entirely consumed by entry/exit costs.
- **Pooled hedged max drawdown: 0.17%** (pure basis MTM, long spot P&L + short perp P&L). Worst pooled single day **−0.08%** (2026-10-05). Including funding accrual, pooled equity max drawdown is **0.47%**.
- **The risk is not the basis. It is the funding rate itself.** The hedge removes price risk almost completely (pooled MTM DD 0.17%), but nothing hedges a funding rate that stays negative: SAND bled −13.0% net over the window (−26.4%/yr) and QNT −6.7% (−13.7%/yr) while their basis MTMs barely moved (DD 1.47% / 2.86%). The "safe" carry trade's loss mode is paying funding for six months, not a basis blowout.
- **Coverage: 24 of 24 coins** have usable funding history. No coin was excluded.

## 1. Window and data (fetched independently by this worker)

- **Window: 2026-06-01 00:00 UTC → 2026-11-27 16:00 UTC** (8h coins) / **20:00 UTC** (4h coins). 179.67 / 179.83 days. The start is Gate's 180-day wall: the funding endpoint rejects `from` older than 180 days, so nothing before 1 Jun 2026 is observable from Gate's public API. **No extrapolation beyond the window.**
- **Endpoint:** `GET /futures/usdt/funding_rate?contract=X&limit=100&from=A&to=B` (public, no key). Two findings that matter for anyone re-running this:
  - `/funding_rate_history` is **not** a public endpoint (returns `INVALID_CREDENTIALS`); the history endpoint is `/funding_rate`.
  - Without `from`/`to` the server caps at 90 records (~30 days); with `from`/`to` it returns up to 100 per call. Chunked walking is required.
  - **5 coins settle every 4h, not 8h:** TAO, RENDER, IMX, STRK, POLYX (`funding_interval` 14400). They have 1,080 settlements in the window vs 540 for the 8h coins. A 30-day chunk at limit=100 silently truncates 4h coins (180 settlements > 100) and drops the oldest ~2 weeks — my first fetch did exactly this for STRK/POLYX; the re-fetch probes `funding_interval` per contract first and chunks at 25d (8h) / 12d (4h). Final fetch: **0 gaps, every coin's count equals its expected slot count.**
- **Verification:** my per-coin funding sums match the parallel worker's independently fetched files **exactly** (24/24 coins, same counts, same first/last timestamps, sums identical to <1e-12). Data files: `worker-basis-funding_<COIN>.json` (mine), raw candles `spot_<COIN>.json` / `fut_<COIN>.json` (Gate spot + Gate futures 1d closes, same venue — **no venue mismatch**).
- **Chronology / lookahead:** none. The trade is buy-and-hold for the whole window, so no timing decision exists that could use a future rate. Each settlement's rate is credited on its own UTC date only.

## 2. Method (fixed before running)

- **Trade:** enter once at window start (buy 1 coin spot + short 1 coin perp), exit once at window end. **Held the whole window. No rebalancing.**
- **Gross funding (short receives +r):** Σ r_i × P_perp(day_i) / P_perp(entry), as % of entry notional. Funding is charged on the *current* position value, so a settlement when the price is 2× entry pays 2× in % of entry notional. P_perp(day) is the Gate futures 1d close; entry price is the 2026-05-31 futures close. (Daily close is a proxy for the settlement-time mark price — second-order, stated.)
- **Costs — Gate.io VIP 0, no VIP, no GT discount:**
  - Spot taker **0.10%**/trade, perp taker **0.05%**/trade, spread **0.02%** (2 bps) per execution.
  - **Round trip (base) = 2×(0.10+0.02) + 2×(0.05+0.02) = 0.38%** of notional (4 executions).
  - Correction found mid-task: I first used the stale 0.20% spot fee (still sitting in Gate's public API pair field). Gate's published schedule since the Jan-2024 fee cut, confirmed by its fee page / Gate Learn updated 4 Nov 2026 and multiple Nov-2026 checks, is **0.10% spot taker at VIP 0** (0.09% with GT). The 0.20% figure is kept as a sensitivity, not the base case.
  - Sensitivities: net at **0.58%** RT (stale-fee case) and **1.00%** RT (wide-spread thin alts).
  - The 2 bps spread is optimistic for thin alts (IMX/STRK/POLYX/THETA basis std is 20–30 bps) — the 1.00% stress column is the honest number for those.
- **Denominator:** $1 of hedge notional (= the spot purchase). The short's margin is **not** counted as extra capital. If the short needed separate margin, yield on total capital would be lower (halve it at 2× effective leverage). This flatters the yield; stated, not hidden.
- **Annualisation:** net × 365/days (days = 179.67 for 8h coins, 179.83 for 4h coins).
- **Drift (no rebalance):** the coin ratio stays 1:1 by construction. Dollar drift is the basis b(t) = (S(t)−F(t))/F(t) from Gate spot vs futures 1d closes.
- **Basis-risk MTM:** MTM(t) = [S(t)−S0]/S0 − [F(t)−F0]/F0, % of entry notional, S0/F0 = 2026-05-31 closes. Max DD = worst peak-to-trough fall of the MTM series (starts at 0). Worst day = minimum daily change. Also reported: total equity E(t) = MTM(t) + funding accrued through day t, and its max DD — the realistic P&L of the trade.
- **Pooled:** equal-weight mean across all 24 coins, daily series aligned on the 180 common dates (all coins cover the full window).
- **Caveat:** the 2026-11-27 candle is a partial day (fetched ~20:15 UTC); it affects only the final MTM point and the last settlement's price weight, not the totals.

## 3. Net yield per coin (enter once, hold whole window, exit once)

Gross = Σ funding received (price-weighted, §2). Net = gross − 0.38%. Net ann. = net × 365/days. Sorted by net ann.

| Coin | Settl. | Gross % | Cost % | Net % | Net ann. % | Net ann. @0.58% RT | Net ann. @1.00% RT |
|---|---|---|---|---|---|---|---|
| AR | 540 | +4.44 | 0.38 | +4.06 | **+8.25** | +7.84 | +6.99 |
| THETA | 540 | +3.58 | 0.38 | +3.20 | **+6.49** | +6.08 | +5.24 |
| UNI | 540 | +3.51 | 0.38 | +3.13 | **+6.36** | +5.95 | +5.11 |
| IMX | 1080 | +3.41 | 0.38 | +3.03 | **+6.14** | +5.74 | +4.89 |
| PENDLE | 540 | +3.04 | 0.38 | +2.66 | **+5.40** | +5.00 | +4.15 |
| LINK | 540 | +2.24 | 0.38 | +1.86 | **+3.79** | +3.38 | +2.53 |
| AAVE | 540 | +2.16 | 0.38 | +1.78 | **+3.62** | +3.21 | +2.36 |
| TAO | 1080 | +2.05 | 0.38 | +1.67 | **+3.40** | +2.99 | +2.14 |
| AXS | 540 | +2.02 | 0.38 | +1.64 | **+3.33** | +2.92 | +2.07 |
| BTC | 540 | +1.97 | 0.38 | +1.59 | **+3.22** | +2.82 | +1.97 |
| BNB | 540 | +1.83 | 0.38 | +1.45 | **+2.95** | +2.54 | +1.69 |
| ETH | 540 | +1.58 | 0.38 | +1.20 | **+2.45** | +2.04 | +1.19 |
| RENDER | 1080 | +1.46 | 0.38 | +1.08 | **+2.19** | +1.79 | +0.94 |
| PEPE | 540 | +1.32 | 0.38 | +0.94 | **+1.91** | +1.51 | +0.66 |
| FET | 540 | +0.99 | 0.38 | +0.61 | **+1.24** | +0.83 | −0.02 |
| FIL | 540 | +0.95 | 0.38 | +0.57 | **+1.15** | +0.75 | −0.10 |
| ARB | 540 | +0.79 | 0.38 | +0.41 | **+0.83** | +0.42 | −0.42 |
| STRK | 1080 | +0.66 | 0.38 | +0.28 | **+0.57** | +0.16 | −0.68 |
| SOL | 540 | +0.63 | 0.38 | +0.25 | **+0.50** | +0.10 | −0.75 |
| OP | 540 | +0.49 | 0.38 | +0.11 | **+0.23** | −0.17 | −1.02 |
| INJ | 540 | −0.17 | 0.38 | −0.55 | **−1.11** | −1.52 | −2.37 |
| POLYX | 1080 | −3.23 | 0.38 | −3.61 | **−7.32** | −7.73 | −8.58 |
| QNT | 540 | −6.34 | 0.38 | −6.72 | **−13.65** | −14.06 | −14.91 |
| SAND | 540 | −12.63 | 0.38 | −13.01 | **−26.44** | −26.84 | −27.70 |
| **POOLED (equal-weight)** | — | **+0.70** | 0.38 | **+0.32** | **+0.65** | **+0.24** | **−0.61** |

Reading the table:
- **20 of 24 coins are net-positive after base costs; the median coin earns +2.32%/yr net.** The pooled +0.65% is far below the median because four losers dominate: SAND (−26.4%/yr), QNT (−13.7%), POLYX (−7.3%), INJ (−1.1%). The pooled carry is a bet on *not* holding the funding-negative tail, and there is no ex-ante filter in this test that would have excluded them (all four had positive funding ~51–76% of settlements — see §5).
- Even the best coin (AR, +8.25%/yr) is a savings-account return, not a trading return, and it required holding through the full window. Gross pooled funding was only +1.42%/yr before costs; costs eat 0.77pp of it at base fees.
- At the 1.00% round-trip stress (realistic for the thin alts whose spreads are widest), the pooled yield is negative and only 13 of 24 coins stay positive.

## 4. Rebalancing: none — drift measurement

**Rule: hold without rebalancing.** The hedge ratio in coin terms is fixed 1:1 (1 coin long spot, 1 coin short perp), so there is no rebalancing cost and no drift in the coin ratio. All drift is in dollars, i.e. it *is* the basis:

| Coin | Basis mean (bps) | Basis std (bps) | Basis min / max (bps) | Basis end (bps) | MTM end % |
|---|---|---|---|---|---|
| BTC | +4.6 | 1.0 | −0.4 / +7.2 | +5.4 | +0.01 |
| ETH | +4.9 | 1.0 | +2.2 / +7.5 | +3.5 | +0.00 |
| BNB | +5.1 | 2.2 | −6.9 / +10.1 | +2.7 | +0.04 |
| SOL | +5.4 | 1.6 | +1.2 / +10.7 | +9.7 | +0.05 |
| PEPE | +5.4 | 4.4 | −8.1 / +17.6 | +11.4 | +0.09 |
| LINK | +6.1 | 2.7 | −4.9 / +17.5 | +7.5 | +0.02 |
| UNI | +6.4 | 3.8 | −4.6 / +16.2 | +2.1 | −0.18 |
| TAO | +6.6 | 5.4 | −10.3 / +22.6 | +1.6 | −0.10 |
| ARB | +7.5 | 4.7 | −3.9 / +32.1 | +6.1 | +0.08 |
| FET | +5.6 | 9.3 | −18.5 / +29.9 | −7.9 | −0.12 |
| FIL | +5.8 | 4.7 | −9.0 / +22.1 | +11.3 | +0.01 |
| STRK | +5.5 | 8.8 | −18.5 / +39.3 | +9.6 | −0.03 |
| INJ | +7.7 | 6.0 | −12.1 / +27.8 | +1.6 | −0.06 |
| OP | +10.5 | 6.9 | −7.9 / +35.6 | +17.0 | +0.01 |
| RENDER | +10.5 | 7.9 | −19.6 / +36.1 | +22.2 | −0.01 |
| AXS | +12.6 | 13.6 | −34.0 / +46.2 | +4.7 | +0.06 |
| PENDLE | +11.8 | 14.3 | −40.3 / +55.9 | +24.9 | +0.15 |
| SAND | +12.4 | 21.1 | −81.2 / +89.0 | −5.8 | +0.25 |
| POLYX | +11.7 | 23.5 | −77.5 / +98.2 | +45.1 | +0.35 |
| THETA | +12.1 | 23.1 | −78.2 / +95.1 | 0.0 | +0.00 |
| AR | +13.8 | 12.8 | −27.4 / +47.4 | +41.5 | +0.50 |
| QNT | +18.4 | 18.6 | −43.2 / +101.8 | +10.3 | −1.12 |
| IMX | +29.8 | 31.6 | −139.5 / +130.7 | +63.3 | +0.03 |

- Basis is small and mean-reverting: majors sit at +5 bps ± 1–2 bps; even the wildest (IMX) only spans ±~140 bps. End-of-window MTM is within ±0.5% of zero for 23 of 24 coins (QNT −1.12% is the exception).
- **Flag:** mean basis is positive on *all 24 coins* (+4.6 to +29.8 bps). A uniform +5 bps spot-over-perp premium on every coin smells partly of measurement (daily-close timing/rounding between the two books) rather than pure economics. It does not change the conclusion: what matters for risk is the *change* in basis, and that is tiny (§5). But do not quote the +5 bps level as a tradable premium.

## 5. Basis risk — MTM of the hedged position (the safety number)

| Coin | Hedged MTM max DD % | Hedged worst day % (date) | MTM range % | Equity incl. funding: max DD % / end % |
|---|---|---|---|---|
| BTC | 0.06 | −0.05 (2026-11-04) | 0.07 | 0.04 / +1.98 |
| ETH | 0.06 | −0.05 (2026-11-21) | 0.06 | 0.09 / +1.58 |
| SOL | 0.10 | −0.07 (2026-09-19) | 0.11 | 0.24 / +0.68 |
| BNB | 0.17 | −0.10 (2026-10-08) | 0.18 | 0.16 / +1.87 |
| LINK | 0.23 | −0.19 (2026-06-26) | 0.25 | 0.17 / +2.26 |
| AAVE | 0.23 | −0.20 (2026-06-19) | 0.23 | 0.35 / +2.19 |
| FIL | 0.24 | −0.15 (2026-09-02) | 0.25 | 0.33 / +0.96 |
| ARB | 0.27 | −0.23 (2026-07-01) | 0.31 | 0.29 / +0.80 |
| TAO | 0.29 | −0.20 (2026-06-23) | 0.29 | 0.26 / +2.05 |
| PEPE | 0.31 | −0.15 (2026-06-13) | 0.31 | 0.30 / +1.33 |
| FET | 0.36 | −0.19 (2026-06-19) | 0.36 | 0.33 / +0.87 |
| INJ | 0.38 | −0.24 (2026-10-10) | 0.38 | 1.03 / −0.11 |
| RENDER | 0.39 | −0.39 (2026-07-10) | 0.46 | 0.56 / +1.47 |
| OP | 0.44 | −0.30 (2026-09-13) | 0.44 | 0.54 / +0.50 |
| UNI | 0.48 | −0.26 (2026-08-10) | 0.48 | 0.43 / +3.33 |
| AXS | 0.55 | −0.27 (2026-09-03) | 0.55 | 0.78 / +2.08 |
| STRK | 0.56 | −0.29 (2026-06-19) | 0.56 | 1.04 / +0.67 |
| POLYX | 0.97 | −0.82 (2026-07-03) | 1.16 | 3.91 / −2.88 |
| PENDLE | 1.00 | −0.51 (2026-06-05) | 1.00 | 0.67 / +3.19 |
| AR | 1.16 | −0.83 (2026-09-19) | 1.16 | 1.22 / +4.94 |
| THETA | 1.31 | −0.74 (2026-06-26) | 1.37 | 1.04 / +3.58 |
| SAND | 1.47 | −0.98 (2026-06-02) | 1.65 | **13.92 / −12.39** |
| IMX | 1.97 | −1.37 (2026-07-22) | 1.97 | 1.35 / +3.44 |
| QNT | 2.86 | −1.64 (2026-06-23) | 2.86 | **9.55 / −5.64** |
| **POOLED** | **0.17** | **−0.08 (2026-10-05)** | — | **0.47 / +0.70** |

- **Median per-coin hedged MTM max DD is 0.38%; median worst day −0.25%.** The worst single coin (QNT, 2.86%) is still a small number for a six-month hold. Diversification crushes it further: pooled MTM DD 0.17%, pooled worst day −0.08%.
- **The equity column is where the damage is — and it is funding, not basis.** SAND's equity DD (13.92%) is ~10× its basis MTM DD (1.47%); QNT's 9.55% vs 2.86%; POLYX's 3.91% vs 0.97%. For every negative-funding coin, the equity drawdown is just the accumulated funding bleed plus basis noise.
- **Why the negative coins lost — two different mechanisms:**
  - *SAND (−12.63% gross):* funding itself was deeply negative — mean −0.0286%/settlement, 51% of settlements positive but the negative prints far larger, including a single **−1.1022%** settlement. Raw Σr = −15.46%; the price fell ~51% over the window, which *softened* the bleed in % of entry notional to −12.63%.
  - *QNT (−6.34% gross):* funding was only mildly negative (raw Σr = −1.04%, mean −0.0019%/settlement, 64% positive) — but the price **doubled** (F_end/F0 2.04, avg price ratio 1.55), so every negative settlement was charged on a much larger position value. Paying funding while the price rises is the leveraged version of this loss. POLYX is the mirror: Σr −4.67% but price fell (avg ratio 0.71), softening gross to −3.23%.
  - Lesson: the funding P&L of an unrebalanced hedge scales with the price path, not just with Σr. A coin that doubles while funding is slightly negative loses like a coin with deeply negative funding.
- **Not measured here (out of this track's scope, flag for the coordinator):** liquidation risk on the short perp leg during a violent upside spike (the hedge is delta-neutral only if the short survives; a liquidation would un-hedge it at the worst moment), and margin/capital efficiency. The MTM numbers above assume the position stays open.

## 6. Verdict

- **Yield: the pooled basis trade is not worth doing as a passive hold.** +0.65%/yr net at honest base costs, +0.24% if the stale spot fee applied, negative at realistic thin-alt spreads. The median coin (+2.32%/yr) looks better than the pool only because four coins contribute catastrophic funding bleed; a strategy that cannot identify and exclude the negative-funding tail in advance earns the pooled number, not the median.
- **Safety: the hedge itself is remarkably safe.** Pooled basis MTM max DD 0.17% and worst day −0.08% over six months including the Oct–Nov volatility. Price risk is not the reason to avoid this trade.
- **The real risk is the funding leg, which is unhedged and persistent:** negative funding can run for six months (SAND mean −0.029%/settlement), spike to −1.1% in one settlement, and compound against you when the price rises (QNT). Any live version of this trade needs a funding filter / exit rule — which is presumably worker A/C territory, not this track's.
- **If the coordinator wants a next step from this track:** re-run the same computation *with* a rule that exits a coin after N consecutive negative-funding days, and price it — that is the only version of this trade whose yield could plausibly clear costs. As a static hold, the answer is no.

## 7. Reproducibility

- Scripts: `worker-basis-fetch2.py` (funding fetch, fixed chunking), `worker-basis-analysis.py` (all numbers in this report), `worker-basis-fetch.py` (v1, superseded — had the 4h truncation bug, kept for the audit trail).
- Data: `worker-basis-funding_<COIN>.json` (my funding fetch), `spot_<COIN>.json`, `fut_<COIN>.json` (Gate 1d candles), `worker-basis-results.json` (full per-coin + pooled results incl. daily pooled MTM/equity series), `worker-basis-fetch-summary.json`.
- Cross-check: my funding sums match the parallel worker's `funding_<COIN>.json` exactly on all 24 coins (counts, sums, first/last timestamps).
