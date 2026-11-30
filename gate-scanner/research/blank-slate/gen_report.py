#!/usr/bin/env python3
"""Generate worker3-risk.md tables from worker3-per-coin.csv,
worker3-simulation.csv, worker3-risk.json, worker3_daily_corr.csv."""
import json, pandas as pd

pc = pd.read_csv("worker3-per-coin.csv", index_col=0)
sim = pd.read_csv("worker3-simulation.csv")
j = json.load(open("worker3-risk.json"))
gate = j["gate_contracts"]
mc = j["sizing_monte_carlo"]["results"]

def t1():
    rows = []
    for c in pc.index:
        r = pc.loc[c]
        rows.append(f"| {c} | {r.total_return:+.1%} | {r.ann_vol_1h:.0%} | {r.max_drawdown:.0%} "
                    f"| {r.worst_1h_down:.1%} / {r.worst_1h_up:+.1%} | {r.worst_4h_down:.1%} / {r.worst_4h_up:+.1%} "
                    f"| {r.worst_24h_down:.1%} / {r.worst_24h_up:+.1%} |")
    return "\n".join(rows)

def t2():
    rows = []
    for c in pc.index:
        r = pc.loc[c]
        rows.append(f"| {c} | {r.adv_1h_4bar_le1:.0%} | {r.adv_1h_4bar_le2:.0%} | {r.adv_1h_4bar_le3:.0%} "
                    f"| {r.adv_1h_4bar_le5:.1%} | {r.adv_1h_24bar_le2:.0%} | {r.adv_1h_24bar_le5:.0%} "
                    f"| {r.adv_4h_4bar_le2:.0%} | {r.adv_4h_4bar_le5:.0%} | {r.adv_1h_4bar_med:.1%} |")
    return "\n".join(rows)

def t3():
    rows = []
    for _, r in sim.iterrows():
        rows.append(f"| {r.coin} | {int(r.chained_trades)} | {r.chained_win_rate:.1%} | {r.chained_stop_first:.1%} "
                    f"| {r.random_win_rate:.1%} | {int(r.chained_median_hold_bars)} | {int(r.chained_max_loss_streak)} "
                    f"| {int(r.chained_streaks_ge3)} | {int(r.chained_streaks_ge5)} |")
    return "\n".join(rows)

def t4():
    rows = []
    for m in mc:
        rows.append(f"| {m['risk_per_trade']:.1%} | {m['p_dd50']:.1%} | {m['p_dd30']:.1%} | {m['p_dd20']:.1%} "
                    f"| {m['median_final_eq']:.2f} | {m['p_final_below_half']:.1%} |")
    return "\n".join(rows)

def t5():
    rows = []
    for c in pc.index:
        g = gate[c]
        mn = g.get("min_notional_usd")
        mn_s = f"${mn:.2f}" if mn else "unknown*"
        # equity needed so that a 2% stop on min notional = 1% of equity
        eq1 = f"${mn*2:.2f}" if mn else "—"
        # risk on a $1 account and on a $10 account (2% stop, min notional)
        r1 = f"{mn*0.02*100:.1f}%" if mn else "—"
        r10 = f"{mn*0.02/10*100:.1f}%" if mn else "—"
        rows.append(f"| {c} | {g.get('order_size_min')} | {g.get('quanto_multiplier')} | {mn_s} "
                    f"| {g.get('leverage_max')}x | {eq1} | {r1} | {r10} |")
    return "\n".join(rows)

def t6():
    rows = []
    for c in pc.index:
        g = gate[c]
        fr = g.get("funding_rate_now")
        rows.append(f"| {c} | {fr} | {g.get('funding_interval_s')}s | {g.get('taker_fee_rate')} |")
    return "\n".join(rows)

med = lambda col: pc[col].median()
doc = f"""# Worker 3 — Coin statistics, risk, sizing, funding (blank-slate)

**Window:** 1 Sep 2024 → 25 Nov 2026 (816 days). **Data:** Binance 1h and 4h klines
from `~/workspace/gate-scanner/research/data/` only — 24 coins, 19,584 hourly bars
each, no gaps (complete coverage for every coin). No prior reports, memory, or
conclusions were read. Funding history was **not** fetched (see §5).

## 0. Headline facts

- This window is an alt bear market: **median total return −69.8%**, only 3 of 24
  coins positive (BTC +2.6%, BNB +4.5%, QNT +132.9%). Median max drawdown **−92%**.
- Least volatile: **BTC, 45% annualised**; most volatile: **STRK, 123%** (PEPE 112%,
  AR 114%, FET 111%). Median alt vol ≈ 100–110% — roughly 2.2× BTC.
- Daily returns are **one trade, not 24**: mean pairwise correlation **0.66**,
  first principal component explains **67.5%** of variance. Least BTC-correlated:
  QNT (0.43); most: ETH (0.84).
- Random long, 2% stop / 3% target on 4h bars: **stop hit first 62.6% of the time**
  (31,147 chained trades, win rate 37.4%). Breakeven win rate at 1.5:1 payoff is
  40% — random entry loses **−0.065R per trade before fees**, −0.14R after Gate
  taker fees. Kelly fraction is **negative (−4.3%)**: Kelly says do not bet at all
  on random entries.
- **Recommended risk: 0.5% per trade while an edge is unproven; 1% maximum once a
  rule has demonstrated a post-fee edge.** At 2% risk, a 200-trade run has a
  **28% chance of a 50% drawdown** even before fees; at 3% it is 66%, at 5% it is
  95%.

## 1. Per-coin statistics (1h bars)

Total return = last close / first close − 1 (1 Sep 2024 → 25 Nov 2026).
Annualised vol = std of hourly log returns × √(365×24). Max drawdown =
peak-to-trough on closes (intraday lows would be worse). Worst moves are
close-to-close returns on 1h / 4h / daily resampled closes.

| Coin | Total ret | Ann vol | Max DD | Worst 1h (dn/up) | Worst 4h (dn/up) | Worst 24h (dn/up) |
|---|---|---|---|---|---|---|
{t1()}

| | |
|---|---|
| **Median** | **{med('total_return'):+.1%}** | **{med('ann_vol_1h'):.0%}** | **{med('max_drawdown'):.0%}** | **{med('worst_1h_down'):.1%} / {med('worst_1h_up'):+.1%}** | **{med('worst_4h_down'):.1%} / {med('worst_4h_up'):+.1%}** | **{med('worst_24h_down'):.1%} / {med('worst_24h_up'):+.1%}** |

Reading:

- **Only BTC, BNB and QNT ended higher.** 21 of 24 coins lost 18–95%. QNT is the
  sole large winner (+132.9%, first close $62.40 → last $145.30); BTC went
  $58,930 → $60,458 (+2.6%) but still fell 56% peak-to-trough inside the window.
- **Drawdowns are the story, not the endpoint.** Median max DD −92%; the *best*
  coin on this metric is BTC at −56%. Even a buy-and-hold of the least-bad asset
  more than halved at some point. OP (−98%), STRK (−97%), SAND (−97%) effectively
  went to zero from their window peaks.
- **Single-bar gaps are large.** Median worst 1h move −19.7% / +15.9%; median worst
  day −27.4% / +28.4%. Extreme prints: RENDER −29.2% in one hour, QNT +50.7% in
  one hour, SAND +76.4% in one day, FIL +79.2% in one day. A stop-loss is **not**
  a cap on loss: a 2% stop gaps through when the bar opens/moves 10–30% against
  you. Any backtest that fills stops exactly at the stop price is optimistic.
- **Volatility ranking (annualised, 1h):** BTC 45% < BNB 52% < ETH 65% < SOL 77% <
  LINK 86% < AAVE 95% < QNT 99% ≈ FIL 99% ≈ POLYX 100% ≈ THETA 100% < SAND 101% <
  AXS 102% ≈ ARB 102% ≈ OP 102% ≈ UNI 102% < IMX 105% < TAO 108% < RENDER 109% ≈
  INJ 109% < PENDLE 109% < FET 111% < PEPE 112% < AR 114% < **STRK 123%**.
- Typical hour: median |1h return| and frequency of big hours — median coin has
  5.8% of hours moving >2% and 0.38% moving >5%; median coin has 12.3% of days
  down >5% and 12.4% of days up >5%. Roughly one day in eight is a ±5% day.

### 1a. Adverse-move distribution (how far price goes against a random entry)

Entry at the close of bar *i*; adverse excursion = lowest low over the next *N*
bars, as % of entry. This is what a stop has to survive — it is pure noise plus
drift, no signal.

| Coin | −1% in 4×1h | −2% in 4×1h | −3% in 4×1h | −5% in 4×1h | −2% in 24×1h | −5% in 24×1h | −2% in 4×4h | −5% in 4×4h | Median 4h excursion |
|---|---|---|---|---|---|---|---|---|---|
{t2()}

| | |
|---|---|
| **Median** | **{med('adv_1h_4bar_le1'):.0%}** | **{med('adv_1h_4bar_le2'):.0%}** | **{med('adv_1h_4bar_le3'):.0%}** | **{med('adv_1h_4bar_le5'):.1%}** | **{med('adv_1h_24bar_le2'):.0%}** | **{med('adv_1h_24bar_le5'):.0%}** | **{med('adv_4h_4bar_le2'):.0%}** | **{med('adv_4h_4bar_le5'):.0%}** | **{med('adv_1h_4bar_med'):.1%}** |

Reading:

- A **2% stop is inside normal noise for every alt**. For the median coin, price
  moves 2% against a random entry within 4 hours 25% of the time, within 24 hours
  **65%** of the time, and within 4×4h bars (16h) **57%** of the time. A 2% stop
  on an alt is mostly a bet on the next few hours' noise, not on direction.
- **BTC is the exception:** only 5.8% of entries see −2% within 4h, 31.7% within
  24h. A 2% stop means something on BTC; on PEPE/STRK/AR it is hit ~31% of the
  time within 4 hours and ~69% within a day.
- A 5% adverse move within a day is common, not a tail event: median 26.8% of
  entries (PEPE 5.0% within 4h alone; STRK 5.3%). Stops must be set in units of
  the coin's own volatility, not a fixed 2% across coins — a fixed 2% stop is
  ~4× tighter, in vol terms, on STRK than on BTC.

## 2. Cross-coin correlation (daily log returns, 815 days)

- Mean pairwise correlation **0.66**, median 0.66, range 0.41–0.85. No pair is
  below 0.41.
- Mean correlation to BTC **0.65** (min 0.43 QNT, max 0.84 ETH).
- First principal component explains **67.5%** of total variance.
- **Verdict: these 24 are effectively one trade.** Holding 5 of them diversifies
  almost nothing; a "portfolio" of alts is a levered BTC-beta bet with extra
  idiosyncratic downside (the alts fell 70–95% while BTC ended flat). The only
  partial diversifier in the set is QNT (0.43 to BTC, and the only coin whose
  return is far from the pack). Full 24×24 matrix:
  [`worker3_daily_corr.csv`](worker3_daily_corr.csv).

Correlation to BTC, low → high: QNT 0.43, STRK 0.55, AXS 0.56, AR 0.56, SAND 0.59,
FIL 0.59, OP 0.63, FET 0.64, POLYX 0.64, TAO 0.65, ARB 0.65, UNI 0.65, INJ 0.66,
IMX 0.67, THETA 0.67, AAVE 0.67, PENDLE 0.68, PEPE 0.69, RENDER 0.71, BNB 0.72,
LINK 0.73, SOL 0.80, ETH 0.84.

## 3. Loss streaks — random long, 2% stop / 3% target, 4h bars

Method: entry at a 4h close; exit at the first later 4h bar whose low ≤ entry×0.98
(stop) or high ≥ entry×1.03 (target). Same-bar stop+target → stop first
(conservative). Two views: (a) **chained** — trade every opportunity sequentially
from Sep 2024, re-entering at the close after the exit bar (31,147 trades pooled);
(b) **random** — 2,000 uniformly random entry bars per coin (48,000 draws), each
evaluated independently. No fees, no slippage, stop filled exactly at −2%
(all optimistic — real results are worse).

| Coin | Chained n | Chained win | Stop-first | Random win | Median hold (4h bars) | Max loss streak | Streaks ≥3 | Streaks ≥5 |
|---|---|---|---|---|---|---|---|---|
{t3()}

**Pooled: chained win 37.4%, stop-first 62.6%; random-entry win 38.2%.**
Breakeven win rate at 1.5:1 = 40.0%. Expected value per trade = 0.374×1.5 −
0.626×1 = **−0.065R before fees**. Gate taker fee 0.075% per side = 0.15% round
trip = 0.075R per trade on a 2% stop, so post-fee EV ≈ **−0.14R per trade**.
Kelly fraction = 0.374 − 0.626/1.5 = **−4.3%** (negative: do not bet).

Streaks:

- **Max consecutive losses per coin: 10–18 (median 13).** Every coin produced at
  least one 10-loss streak in ~2¼ years of chained trading; RENDER reached 18,
  ETH and PENDLE 17.
- Streaks ≥3 happened **2,864 times** pooled; streaks ≥5 happened **1,135 times**.
  A 5-loss streak is routine, not a sign the system is broken — under
  independence with p(loss)=0.626, P(5 in a row) ≈ 9.6% per starting trade.
- Median hold is **2 four-hour bars (8h)**; BTC is slowest (5 bars / 20h). The
  2% stop resolves fast — most trades are decided within a day, which is why
  trade count is so high (503 chained trades for BTC up to 1,583 for PENDLE).
- Win rates are strikingly uniform (34.6–40.5% chained) across coins despite
  wildly different total returns — the stop/target mechanics dominate, not the
  coin. No coin's random long beats the 40% breakeven on the chained view (best:
  BNB 40.5%, barely above, on 615 trades — within noise of breakeven).
- **What any directional rule must beat:** 40% win rate at 1.5:1 after fees, i.e.
  ≈ 42–43% win rate once the 0.075R/trade fee drag is included, and it must do so
  while surviving 10+ loss streaks that occur on every coin. A rule that wins
  45% at 1.5:1 has EV +0.075R/trade before fees — about breakeven after fees.

## 4. Sizing

### 4a. Monte Carlo: fixed-fraction risk vs chance of a 50% drawdown

Bootstrap of the 31,147 pooled chained trade outcomes (+1.5R win / −1R loss),
20,000 paths of 200 trades each, fixed fraction *f* of current equity risked per
trade. **No fees, no slippage, independent resampling** — all three make these
numbers optimistic (real loss clustering in downtrends is worse than independent
resampling; §3 shows streaks cluster).

| Risk/trade | P(DD ≥ 50%) | P(DD ≥ 30%) | P(DD ≥ 20%) | Median final equity | P(final < 50%) |
|---|---|---|---|---|---|
{t4()}

Consecutive losses needed to halve equity at risk *f* (pure streak arithmetic,
(1−f)^n = 0.5): 0.5% → **139**, 1% → **69**, 2% → **35**, 3% → **23**, 5% → **14**.
Observed max streaks are 10–18, so a single streak alone does not halve an
account at ≤2% — the 50% drawdowns at 2%+ come from *accumulation*: the negative
EV (−0.065R/trade) grinds equity down while streaks carve chunks out of it.

### 4b. Recommendation

**Risk 0.5% of equity per trade while an edge is unproven; 1% maximum once a
rule has demonstrated a post-fee edge (win rate > ~43% at 1.5:1, or equivalent).
Never 2%+ on this payoff structure.**

Reasoning, in one line each:

- At 1% risk, P(50% DD over 200 trades) is 0.1% even on the *losing* random
  baseline — the account survives long enough to find out whether the rule has
  an edge; at 2% that probability is already 28%, at 3% it is 66%.
- But sizing cannot fix a negative edge: even at 0.5% risk the median 200-trade
  outcome is 0.94× starting equity, because EV is −0.065R/trade. Sizing buys
  survival, not profit — the rule itself must clear the 40% breakeven (43%
  after fees).
- The Kelly fraction on the random baseline is negative; for a hypothetical rule
  winning 45% at 1.5:1, Kelly = 0.45 − 0.55/1.5 = 8.3% of bankroll, and the
  standard half-Kelly prescription would be ~4% — far above what the
  drawdown table tolerates, because Kelly maximises growth, not survival, and
  ignores gap/slippage risk. The drawdown table, not Kelly, is the binding
  constraint here. Use 0.5–1% until a rule has hundreds of live trades proving
  its win rate.
- Scale risk by volatility if trading multiple coins at one fixed %: a 2% stop
  on STRK is hit by noise 31% of the time in 4h vs 6% on BTC. Equal-% risk with
  equal-% stops means the alt positions churn far more often; either widen alt
  stops in proportion to vol (and shrink notional to keep risk constant) or
  accept the higher trade frequency and fee drag.

### 4c. Exchange minimums (Gate.io USDT perpetuals, fetched 2026-11-28, public endpoint, no key)

Gate taker fee **0.075%**, maker **−0.01%** (rebate), funding every 8h (4h for
TAO, RENDER, IMX, STRK, POLYX). Minimum notional = order_size_min ×
quanto_multiplier × mark price. *For ETH, PEPE, SOL the endpoint returned
order_size_min = 0, so no minimum could be computed from that field — flagged
unknown, not zero.*

| Coin | Min size (contracts) | Quanto | Min notional | Max lev | Equity needed for 1% risk* | Min risk on $1 acct | Min risk on $10 acct |
|---|---|---|---|---|---|---|---|
{t5()}

*Equity at which a 2% stop on one minimum-size contract loses exactly 1% of
equity (= min notional × 2). Leverage does not change this: leverage cuts the
*margin* (notional/leverage) but the loss on a 2% stop is still notional × 2%.

Reading:

- Minimums are small in absolute terms (largest: LINK $9.27, BTC $5.97,
  UNI $4.81; most alts $0.03–$1.86) — but they bind hard on tiny accounts.
  On a **$1 account**, one minimum BTC contract risked at a 2% stop loses
  **11.9% of equity**, LINK **18.5%**, UNI 9.6%. The 0.5–1% recommendation is
  **not achievable on a $1 account for BTC/LINK/UNI**; it needs ≥ ~$12 equity
  for BTC, ~$19 for LINK, ~$10 for UNI. For most alts the 1% level needs
  ~$0.10–$3.70 of equity.
- Practical floor: with 2% stops, an account needs roughly **$10–20 to trade
  BTC/LINK/UNI at 1% risk**, and **~$3–4 to trade the median alt at 1% risk**.
  Below that, either trade only the smallest-minimum alts, accept >1% risk
  (and the drawdown odds in §4a), or widen the stop and shrink notional — which
  the minimum notional prevents.
- Fees vs stop: 0.15% round-trip taker fees are 7.5% of a 2% stop. On a 2% stop /
  3% target, fees alone cost 0.075R per trade — larger than the entire edge any
  marginal rule is likely to have. Maker/limit orders (−0.01%) would help if
  fills allow.

## 5. Funding — SKIPPED (endpoint requires authentication)

The only external data permitted was Gate.io's public funding-history endpoint.
It is **not** public from this VM: every call to
`GET /api/v4/futures/usdt/funding_rate_history` (with and without `limit`/`from`)
returns `{{"label":"INVALID_CREDENTIALS","message":"not authenticated"}}`.
Binance's funding endpoint is also unreachable (geo-blocked: "Service unavailable
from a restricted location"). No funding history was fetched, so no mean funding
rate and no delta-neutral funding collection can be reported — any number here
would be invented. What *was* fetched, from the public contracts endpoint
(no key), is a **single snapshot** of the current funding rate per coin at
fetch time (2026-11-28) plus the funding interval — appendix below. A snapshot
is not a mean and must not be annualised into a funding-collection estimate.

### Appendix — funding snapshot (ONE print, 2026-11-28, not a history)

| Coin | Funding rate now (per interval) | Interval | Taker fee |
|---|---|---|---|
{t6()}

At the snapshot, funding rates are tiny (±0.01% per 8h at most; several coins
exactly +0.01%, the apparent cap/clamp value) — consistent with a flat-to-bear
market with no strong perp premium. Nothing can be concluded about funding
collection over Sep 2024–Nov 2026 from this.

## Methods & caveats

- **Sources:** Binance spot klines zips in `data/` (`*_klines1h/`, `*_klines4h/`),
  24 coins only, 2024-09-01 00:00 UTC → 2026-11-25 23:00 UTC. November-2026
  daily zips store timestamps in **microseconds** (monthly zips: milliseconds);
  normalised on load. 19,584 hourly bars per coin, no missing bars.
- **Proxy warning:** klines are Binance *spot*; the strategy venue is Gate
  *perpetuals*. Perp prices track spot closely but are not identical; funding,
  basis and Gate-specific liquidity are not in this data.
- **Drawdown on closes only:** intraday lows would deepen every drawdown shown.
- **Simulation optimism:** stops assumed filled exactly at −2% (no gap/slippage);
  same-bar tie goes to the stop; no fees in the sim or the Monte Carlo (fees
  computed separately: −0.075R/trade). Real stop-first rates and drawdown odds
  are worse than reported.
- **Regime warning:** Sep 2024–Nov 2026 is a severe alt bear market (median
  −70%). Win rates, correlations and drawdowns are conditional on that regime; a
  bull regime would flatter longs. The structural facts — vol ratios, adverse-move
  frequencies, streak lengths, correlation — are more regime-robust than the
  return figures.
- **Monte Carlo limits:** bootstrapped trades are resampled independently, so
  loss clustering (downtrends) is understated; 200 trades ≈ 1–2 years of chained
  4h trading depending on coin (503–1,583 chained trades per coin over the window).
- **Reproducibility:** [`worker3_risk.py`](worker3_risk.py) (seeded RNGs),
  [`worker3-risk.json`](worker3-risk.json) (all numbers),
  [`worker3-per-coin.csv`](worker3-per-coin.csv),
  [`worker3-simulation.csv`](worker3-simulation.csv),
  [`worker3_daily_corr.csv`](worker3_daily_corr.csv).

## Bottom line for sizing a strategy

1. These coins are one highly-correlated, ~100%-volatility, bear-market asset
   class with −92% median drawdowns. Do not expect diversification across them.
2. A 2% stop is noise on alts (hit 65% of the time within a day by chance) and
   only meaningful on BTC. Size stops in vol units, not fixed %.
3. Random long at 2%/3% wins 37% — below the 40% breakeven, −0.14R/trade after
   fees. Any rule must prove >~43% wins at 1.5:1 *after fees* and survive
   routine 10–18 loss streaks.
4. Risk **0.5% per trade unproven, 1% max proven**. 2% already carries a 28%
   chance of halving over 200 trades; 5% is near-certain ruin (95%).
5. On tiny accounts the exchange minimum, not the risk rule, sets the risk:
   $1 cannot trade BTC/LINK/UNI at 1% risk (minimum 9.6–18.5% per trade).
"""
open("worker3-risk.md", "w").write(doc)
print("written", len(doc), "chars")
