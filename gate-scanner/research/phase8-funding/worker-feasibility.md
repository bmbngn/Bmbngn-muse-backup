# Phase 8 — Worker C: Small-account feasibility + reverse leg

**Date:** 2026-11-28 (~03:15–03:35 WIB; prices as of 2026-11-27 ~20:15 UTC)
**Scope:** delta-neutral basis trade on Gate.io — long spot + short USDT perp on the same coin, collecting funding. Paper analysis only; no trades placed, no scanner changes.
**Data:** all contract/spot/margin specs fetched live from Gate.io public API v4 on 2026-11-28 (curl-first, per the `fetch()` pattern in `gate_scan.py`). Funding history fetched live for BTC/ETH/SOL/PEPE, 1 Jun–27 Nov 2026 (536 settlements each).

## 0. Coverage

- **24/24 coins in the universe have a live Gate USDT perp** (`status: trading`, 1,042 contracts total on Gate). No coverage gap.
- **24/24 have a tradable Gate spot pair** (`trade_status: tradable`).
- **24/24 have a classic isolated-margin pair** (`status: 1`, leverage 4x–20x) — relevant to the reverse leg (§5).

## 1. Per-coin minimum sizes (live specs)

Definitions: 1 perp contract = `quanto_multiplier` units of the coin. Perp min notional = `order_size_min` × `quanto_multiplier` × mark price. Spot min notional = `min_quote_amount` = **$3.00 for all 24 coins** (live `spot/currency_pairs`). Spot fee (live pair field): **0.2%**. Perp fees (live contract fields, all 24 coins): **taker 0.075%, maker −0.01%** (rebate). Note: third-party pages quote a 0.05% VIP0 taker fee; the live contract spec says 0.075% and this report uses the live value.

**Leverage assumption (stated): primary = 1x isolated on the short perp leg.** At 1x, liquidation of the short needs a price rise of ≈ (1 − maintenance_rate): 96.0–99.7% across the universe — i.e. the short leg effectively cannot liquidate on any plausible hedged hold (the spot leg gains dollar-for-dollar as the short loses). 3x is shown as a sensitivity only: liquidation then sits ~29–33% above entry, which a small alt can travel in a day, so 3x is *not* the recommended leverage for a hold-this-hedge-forever trade — it is only what shrinks the minimum account.

| Coin | Perp min (contracts) | Quanto mult. | Mark price | Perp min notional | Binding leg / hedge notional N | Min account @1x | Min account @3x | Perp max lev | Maint. rate | Liq. distance @1x / @3x | Funding interval | Spot margin max lev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC_USDT | 1 | 0.0001 | $59,726.10 | $5.97 | perp / $5.97 | **$12.28** | $8.29 | 200x | 0.30% | 99.7% / 33.0% | 8h | 20x |
| ETH_USDT | 0 * | 0.01 | $1,667.43 | — * | spot / $3.00 | **$6.17** | $4.17 | 200x | 0.30% | 99.7% / 33.0% | 8h | 20x |
| BNB_USDT | 1 | 0.001 | $552.60 | $0.55 | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.66% | 99.3% / 32.7% | 8h | 20x |
| PEPE_USDT | 0 * | 10,000,000 | $0.000003513 | — * | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.65% | 99.4% / 32.7% | 8h | 10x |
| SOL_USDT | 0 * | 1 | $71.98 | — * | spot / $3.00 | **$6.17** | $4.17 | 100x | 0.50% | 99.5% / 32.8% | 8h | 20x |
| LINK_USDT | 1 | 1 | $9.369 | $9.37 | perp / $9.37 | **$19.26** | $13.01 | 75x | 0.65% | 99.4% / 32.7% | 8h | 20x |
| TAO_USDT | 1 | 0.01 | $184.60 | $1.85 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 4h | 10x |
| RENDER_USDT | 1 | 1 | $1.397 | $1.40 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 4h | 10x |
| FET_USDT | 1 | 1 | $0.126 | $0.13 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 10x |
| AXS_USDT | 1 | 0.1 | $0.6442 | $0.06 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 4x |
| SAND_USDT | 1 | 1 | $0.03463 | $0.03 | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.50% | 99.5% / 32.8% | 8h | 4x |
| IMX_USDT | 1 | 1 | $0.0933 | $0.09 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 4h | 4x |
| ARB_USDT | 1 | 1 | $0.1147 | $0.11 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 10x |
| OP_USDT | 1 | 1 | $0.07068 | $0.07 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 10x |
| STRK_USDT | 1 | 1 | $0.03126 | $0.03 | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.83% | 99.2% / 32.5% | 4h | 6x |
| PENDLE_USDT | 1 | 1 | $1.205 | $1.21 | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.83% | 99.2% / 32.5% | 8h | 6x |
| QNT_USDT | 1 | 0.01 | $146.39 | $1.46 | spot / $3.00 | **$6.17** | $4.17 | 25x | 2.50% | 97.5% / 30.8% | 8h | 6x |
| POLYX_USDT | 1 | 10 | $0.02663 | $0.27 | spot / $3.00 | **$6.17** | $4.17 | 20x | 4.00% | 96.0% / 29.3% | 4h | 6x |
| FIL_USDT | 1 | 0.01 | $0.5316 | $0.005 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 20x |
| AR_USDT | 1 | 0.1 | $2.269 | $0.23 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 6x |
| THETA_USDT | 1 | 1 | $0.1357 | $0.14 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 4x |
| UNI_USDT | 1 | 1 | $4.838 | $4.84 | perp / $4.84 | **$9.94** | $6.72 | 75x | 0.70% | 99.3% / 32.6% | 8h | 20x |
| AAVE_USDT | 1 | 0.01 | $95.04 | $0.95 | spot / $3.00 | **$6.17** | $4.17 | 75x | 0.66% | 99.3% / 32.7% | 8h | 10x |
| INJ_USDT | 1 | 0.1 | $6.351 | $0.64 | spot / $3.00 | **$6.17** | $4.17 | 50x | 1.00% | 99.0% / 32.3% | 8h | 10x |

\* **ETH, PEPE, SOL return `order_size_min: 0` with `enable_decimal: true`.** That is Gate's fractional-contract regime (announced Dec 2025, rolling out from end-Jan 2026): these contracts accept fractional sizes, so the API states no integer contract floor. The exact fractional floor is **not published in the public contract spec**, so I do not invent one. It does not change any conclusion: even at a hypothetical 0.1-contract floor the perp minimum would be ≈$1.90 (ETH), ≈$3.51 (PEPE), ≈$0.72 (SOL) — the $3.00 spot floor still binds (PEPE: $3.51 → min account $7.22, still the same order of magnitude). If Gate enforces a larger fractional floor than 0.1 contract on any of these three, the three rows would need re-checking at order time.

**Margin required for the short perp leg (stated separately):** at 1x, initial margin = N (i.e. $3.00 for 21 coins, $4.84 UNI, $5.97 BTC, $9.37 LINK). At 3x, N/3 ($1.00 / $1.61 / $1.99 / $3.12). Maintenance margin is the table's maint. rate × N (e.g. BTC $0.018, POLYX $0.12) — negligible at this size, but it is what sets the liquidation distance above.

**What binds:** for 21 of 24 coins the binding constraint is the **$3 spot minimum order**, not the perp. Only BTC ($5.97), LINK ($9.37) and UNI ($4.84) are perp-bound. The smallest perp minimum in the universe (FIL, $0.0053) is irrelevant — a hedge needs both legs at equal notional.

## 2. Minimum feasible account size

**Formula** (hedge notional N = max(perp min notional, $3.00 spot min)):

```
min_account = spot buy cost  + perp initial margin + perp open fee
            + exit-fee reserve + slippage/drift buffer
          = N×(1 + 0.002)    + N/L                + N×0.00075
            + N×(0.002 + 0.00075)                + N×0.05
          = N × (2.0555) at L=1x
          = N × (1.3888) at L=3x
```

Components: spot buy N + 0.2% taker; perp margin N/L; perp open taker 0.075%; exit reserve = spot sell 0.2% + perp close 0.075% (fees are deducted from proceeds on exit, but the cash must exist in the account until then); 5% buffer for the two legs filling at slightly different prices / adverse drift between fills. All fees are taker (market orders — a hedge needs both legs filled near-simultaneously; limit/maker fills are not guaranteed). Maker alternative noted in §3: perp maker rebate −0.01% would cut the round-trip fee from 0.55% to 0.38% of N, but does not change the verdicts.

**Overall minimum: $6.17 at 1x** (any of the 21 spot-bound coins, N = $3.00). **$4.17 at 3x** (same coins; liquidation ~29–33% away instead of ~96–100% — see §1 for why 1x is the primary recommendation). Without the 5% buffer the bare minimum would be $6.02 at 1x ($4.02 at 3x) — the buffer is not what decides anything.

Per-coin minima: 21 coins $6.17 / UNI $9.94 / BTC $12.28 / LINK $19.26 (all at 1x).

## 3. $1 and $10 simulation

### Funding yield used (live, 1 Jun–27 Nov 2026, 536 settlements per coin)

| Coin | Mean funding / settlement | Annualised | % settlements positive | Cumulative funding over window (% of notional) | Break-even hold (round-trip fee 0.55% ÷ mean rate) |
|---|---|---|---|---|---|
| BTC_USDT | +0.00371% / 8h | +4.06% | 83% (445/536) | +1.9891% | 148 settlements ≈ 49 days |
| ETH_USDT | +0.00256% / 8h | +2.81% | 76% (407/536) | +1.3731% | 215 settlements ≈ 72 days |
| SOL_USDT | +0.00078% / 8h | +0.86% | 56% (300/536) | +0.4186% | 705 settlements ≈ 235 days |
| PEPE_USDT | +0.00214% / 8h | +2.34% | 67% (360/536) | +1.1474% | 257 settlements ≈ 86 days |

Representative annualised net yield across the four measured coins: **≈2.5%/yr on notional** (mean of 4.06 / 2.81 / 0.86 / 2.34). Funding is *not* guaranteed income: 17–44% of settlements in the window were negative, i.e. the short *paid* funding on those settlements. Funding caps at ±0.10%/8h (BTC/ETH) and higher for alts (e.g. PEPE ±1.5%) — the mean is small because most settlements cluster near zero.

### $1 account: NOT FEASIBLE — for any of the 24 coins

- **Exact blocker: the $3.00 Gate spot minimum order.** A $1 account cannot even open the long leg, let alone the hedge. The perp leg is not the problem (smallest perp minimum is FIL at $0.0053) — the spot leg is.
- Second blocker, even hypothetically: funding per settlement on a $3 notional is ~$0.0001 (BTC: $3 × 0.00371% = $0.00011/8h) — three orders of magnitude below the $0.0165 round-trip fee on that notional. There is no coin and no leverage at which $1 captures this trade.
- **Becomes feasible at $6.17 (1x) / $4.17 (3x).**

### $10 account: FEASIBLE — for 22 of 24 coins at 1x; economically trivial

- At 1x, min account $6.17 covers 21 coins; UNI needs $9.94 (just fits). **BTC ($12.28) and LINK ($19.26) do not fit at 1x.** BTC fits at 3x ($8.29, liquidation ~33% away). LINK does not fit at 3x ($13.01) and would need ~30x+ leverage to squeeze into $10 — liquidation ~3% away, which is not a hedge, it is a liquidation waiting to happen. **LINK is infeasible at $10 at any sane leverage.**
- **What a $10 account would have earned over the window** (held the whole 1 Jun–27 Nov 2026, taker fees, 1x):
  - On a $3-notional coin (e.g. ETH): gross funding $3 × 1.3731% = **$0.0412**; round-trip fees $0.0165; **net +$0.0247 over ~6 months (+0.25% on the $10 account)**.
  - Same notional on BTC's funding: gross $0.0597, net **+$0.0432**. On PEPE's funding: net **+$0.0179**. On SOL's funding: gross $0.0126 < fees $0.0165 → **net −$0.0039 (a loss)** — coin choice decides whether the window is profitable at all.
  - Best $10 case, BTC at 3x (N = $5.97): gross $0.1188, fees $0.0328, **net +$0.086 over 6 months (+0.86% on the account)**.
  - Using the representative 2.5%/yr yield: a $10 account holding a $3 hedge for a full year collects ≈$0.075 gross, ≈$0.059 net of one round trip — **about six cents a year**. The trade is *technically* feasible at $10; as a route to $100k it is a rounding error. At 2.5%/yr on deployed capital, doubling the account takes ~28 years.
- Honest caveat: the "held the whole window" estimate assumes the hedge is opened once and never flipped or rebalanced. In practice funding flips sign (SOL was negative 44% of the time), and any re-entry pays the 0.55% round trip again — one extra round trip wipes out ~4–13 months of funding income at these yields.

## 4. What would change the verdicts

- A lower spot minimum (Gate-wide $3 is the floor; nothing in the live spec suggests a lower tier) or a different venue with a $1 spot minimum would make $1 feasible in principle — but the funding-per-settlement vs fee math would still make it pointless (see §3).
- Maker fills on the perp leg (rebate instead of 0.075% taker) cut the round-trip fee to 0.38% of N and the BTC break-even to ~34 days. It does not change the $1 verdict or the $10 earnings by more than a cent.
- Higher leverage lowers the minimum account ($4.17 at 3x) but trades liquidation distance for it; below ~$4 there is no version of this trade on Gate at any leverage, because the $3 spot minimum plus its 0.2% fee alone is $3.01.

## 5. Reverse leg (long perp + short spot when funding is negative)

**Tested? No — the reverse leg was NOT tested, and cannot be recommended from public data alone. Reasons:**

1. **Spot margin borrowing exists as a product for all 24 coins** (live `margin/currency_pairs`: all 24 pairs `status: 1`, leverage 4x–20x, min borrow $1 quote). So the *mechanism* is available. But availability ≠ priced.
2. **Borrow cost could not be established per coin from any public endpoint.** `GET /margin/uni/interest_rate` requires signed auth headers (returns `MISSING_REQUIRED_HEADER` unauthenticated); Gate's loan-info web page is a JS shell with no server-rendered table; the contracts endpoint's `interest_rate` field (0.03% on every perp contract) is the *futures* rate, not the spot-margin borrow rate. Do not confuse the two.
3. **What could be established (secondary published sources, 2026-11-27/28):**
   - BTC borrow: Gate's published loan-info table (via search) shows base **0.000047%/hour ≈ 0.42%/yr**; an independent aggregator (Coinclass, updated 2026-11-27) shows Gate BTC at **0.0003%/day ≈ 0.11%/yr**. The two disagree by ~4x — treat BTC borrow as a **range 0.11–0.42%/yr**, not a point estimate.
   - ETH borrow: both sources agree — Gate loan-info **0.000228%/hour ≈ 2.00%/yr**; Coinclass **0.0053%/day ≈ 1.93%/yr**. ETH borrow ≈ **2%/yr**, and it is *not* negligible next to ETH's funding yield (2.81%/yr gross).
   - The other 22 coins: **no borrow rate found anywhere public.** Unpriced.
4. **Back-of-envelope on the two priced coins (negative-funding periods only):** mean |negative funding| over the window was BTC 0.00203%/8h, ETH 0.00308%/8h. Borrow cost per 8h: BTC 0.00038%/8h (at 0.42%/yr) vs ETH 0.00182%/8h (at 2.00%/yr). So *during* negative-funding stretches the reverse leg would have netted roughly +0.00165%/8h (BTC) and +0.00126%/8h (ETH) before fees — positive but thin, and only while funding stays negative (BTC negative 17% of settlements, ETH 23%). Each flip between normal and reverse legs costs the 0.55% round trip, which at these rates needs ~330–440 negative settlements just to pay for one flip. The reverse leg only makes sense on *sustained* negative funding (days, not one settlement), and that regime was rare for BTC/ETH in this window. SOL (negative 44% of settlements) and PEPE (mean |neg| 0.00900%/8h, the largest) are the interesting reverse-leg candidates — and precisely the two with **no borrow rate available**, so they are untested.
5. **Additional reverse-leg risks not present in the normal leg:** the borrowed coin must be bought back — if price rises, the margin short loses and can liquidate (margin leverage 4–20x, maintenance unknown from public data); borrow rates reset hourly and can spike when the coin is in demand (exactly when funding is most negative); interest is deducted immediately, hourly, whether or not funding pays.

**Bottom line on the reverse leg:** product available for all 24 coins, cost established only for BTC (≈0.11–0.42%/yr, sources disagree) and ETH (≈2%/yr, sources agree), untested for the other 22. No reverse-leg backtest was run because the borrow-cost input does not exist publicly per coin. **Do not assume free spot borrowing — it is not free, and for ETH it eats ~70% of the gross funding yield.** To test it properly needs either an authenticated Gate account (to read live borrow rates) or a venue that publishes per-coin borrow rates publicly.

## 6. Assumptions (all stated)

- Leverage 1x isolated on the short perp (primary); 3x shown as sensitivity. No cross-margin benefit assumed (spot holdings do not collateralise the futures account).
- Fees are VIP0 taker from live specs: spot 0.2% each way, perp 0.075% each way. No GT/fee-point discounts, no VIP tier.
- Funding history window 1 Jun–27 Nov 2026 (536 settlements; the funding endpoint caps lookback at 180 days — the window is 179 days, just inside the cap). Past funding does not predict future funding.
- Hedge notional equal on both legs; no rebalancing, no flips, no partial closes.
- Prices/mark prices as fetched 2026-11-28 ~03:15 WIB; minimums are in USD notional at those prices and move with price (BTC's $5.97 perp minimum is ~$5.97 only while BTC is ~$59.7k).
- No minimum transfer/balance requirement between Gate spot and futures accounts was found in public docs — assumed none; flag for verification at execution time.
- No lookahead: all funding statistics are computed over settlements that had already occurred at fetch time; no future information used.

## 7. Headline answers (for the coordinator)

- **Minimum feasible account: $6.17 at 1x** (any of 21 spot-bound coins); $4.17 at 3x. Per-coin: UNI $9.94, BTC $12.28, LINK $19.26 (1x).
- **$1 account: NOT feasible** — blocker is Gate's $3.00 spot minimum order (single leg alone exceeds $1). Feasible from $6.17 (1x).
- **$10 account: FEASIBLE for 22/24 coins at 1x** (not BTC/LINK; BTC fits at 3x, LINK at no sane leverage). Expected earnings are ~$0.02–$0.09 over the 6-month window (≈2.5%/yr on notional) — feasible, but economically trivial; SOL's funding over the same window would not even have covered fees.
- **Reverse leg: UNTESTED** — margin borrowing exists for all 24 coins but per-coin borrow cost is only established for BTC (0.11–0.42%/yr, sources disagree) and ETH (~2%/yr); the most attractive reverse-leg coins (SOL, PEPE) have no public borrow rate. Do not assume free borrowing.

## Appendix — raw data

Live fetch 2026-11-28, `~/workspace/gate-scanner/research/phase8-funding/` (this report). Source endpoints: `GET /futures/usdt/contracts`, `GET /futures/usdt/tickers`, `GET /futures/usdt/funding_rate?contract=X&from=1780272000&to=1795689600&limit=1000`, `GET /spot/currency_pairs`, `GET /spot/tickers`, `GET /margin/currency_pairs`. Funding window verified: first settlement 1780272001 (2026-06-01 00:00 UTC), last 1795680000 (2026-11-27 00:00 UTC), 536 rows per coin. Borrow-rate sources: gate.com/loan-info table via search (BTC 0.000047%/h, ETH 0.000228%/h) and coinclass.com/margin-fee (2026-11-27: Gate BTC 0.0003%/day, ETH 0.0053%/day).
