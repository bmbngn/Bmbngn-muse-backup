# Worker A3 — Combinations + new signals (informed ML re-run, 100 coins)

Date: 2026-11-28. Worker A3. INFORMED: prior reports read before running
(blank-slate-ml-100coin Q1/Q2/Q5, blank-slate-3-strategies, phase8-funding-basis,
volume-only, whale-flow, synthesis).

## 0. Status of this file

**RULES AND HYPOTHESES BELOW WERE FIXED IN WRITING BEFORE ANY COMBINATION OR NEW
SIGNAL WAS RUN.** Results sections (§3, §5) were filled in only after the script
`workerA3_combos_new.py` ran. Nothing in the rules was changed after seeing a result.
One diagnostic (uncapped bounce) is labelled as such and is not one of the five
required combinations.

## 1. Data and method (all tests)

- Binance klines, `~/workspace/gate-scanner/research/data/`, 100 coins, 4h bars
  (15m/1h only where a prior component was defined there — none of the combos use
  them; all combos run on 4h so the components share one engine and one timeline).
  Window 1 Sep 2024 → 25 Nov 2026. Timestamps normalised (÷1000 when ≥10¹⁴),
  sorted, deduped on open_time (HOT 4h duplicate removed).
- Columns used per 4h bar: close, quote volume, taker-buy quote volume.
  `buy_share = taker_buy_quote / quote_volume`.
- Fees 0.15% round trip (0.075% each side) wherever a trade is costed.
  Chronological evaluation only. n≥100 to report a pooled rate.
- Harness bar (as briefed): chronological, purged/walk-forward where applicable,
  net of 0.15% fees, net DSR > 0 and purged AUC > 0.53 where applicable.
- Trade engine (shared by C0, Ca–Ce and the diagnostic): $10 start unless stated,
  fill at signal-bar close, zero slippage, hold exactly 4 bars (16h), exit at close,
  one position per coin, sizing 2% of current equity per trade, max 5 concurrent
  (priority stated per combo), kill-switch: stop trading entirely if
  mark-to-market equity < $8.00 at a bar close (open positions liquidated at that
  close, exit fee paid). Trades whose 4th-bar exit falls past the window are
  liquidated at the last in-window close. DSR computed from the daily equity
  curve (Lopez de Prado deflated Sharpe, trials K = 7 tested trade systems,
  T = number of daily returns).

## 2. Q1 — COMBINATIONS (rules fixed before running)

Components, as measured in the prior reports (all net of 0.15% fees unless noted):
- **Bounce (B):** single 4h bar down ≥10% vs previous close → long, hold 4 bars.
  Pooled cell: n=664, P(up next 4) 64.9% vs base 47.6%, mean +4.96% gross /
  +4.81% net per signal. As a trade test (S1, 2% sizing, max 5 concurrent):
  $10 → $10.2507 (+2.51%), max DD −6.76%, 358 trades, 49.16% win — the cap
  neutered it (259 signals cap-skipped; cap-skipped signals averaged ~+11%).
- **Magnitude (M):** big-move AUC ~0.70–0.72 at 15m/1h, rolling volatility alone
  0.66–0.69; direction adds nothing on big moves. Not monetisable from klines
  (straddle pays premium/spread/decay not in the data).
- **Volume-spike fade (V):** top-decile volume bar, fade the bar, 15m: +3.19pp
  (52.60% vs 49.42% base), worth ~+0.03% gross/trade vs 0.15% fee; best net
  −0.1191%/trade. 4h analogue used here (see C0f): a 4h bar with quote volume
  ≥2× trailing-30d median and |bar return| ≥2%, trade against the bar, hold 4.
- **Whale-flow fade (W):** fade top-decile taker imbalance, 15m 1-bar +1.52pp,
  worth ~+0.03% gross/trade; net −0.141%/trade.
- **Basis (F):** long spot + short perp, pooled net +0.65%/yr at 0.38% round trip
  (24 coins, 1 Jun–27 Nov 2026), hedge max DD 0.17%; $10 earns cents/year.

### C0 — components re-run in the shared engine (baselines for comparison)
- **C0-B bounce alone:** exactly S1 (2% sizing, max 5, largest-drop-first).
  Warmup 2 bars.
- **C0-F fade alone:** 4h vol-spike fade as defined above (2% sizing, max 5,
  largest-|return|-first). Warmup 180 bars (30d trailing median needs history).

### (a) Ca — bounce + magnitude filter
**Rule (fixed):** take the bounce long ONLY when the coin is in a high-volatility
regime at the crash bar: trailing 20-bar (4h) standard deviation of bar returns,
computed over bars t−20..t−1 (crash bar excluded), is ABOVE the median of that
same 20-bar std over the trailing 180 bars. Otherwise skip the signal.
Sizing/cap/hold/fees as C0-B. Warmup 200 bars.
**Rationale:** magnitude is the one genuinely predictable quantity; if the bounce
edge lives in high-vol regimes (crashes cluster where vol is already elevated),
filtering to them should raise the per-trade mean. If instead the bounce is a
pure overshoot effect independent of regime, the filter only cuts n and the
trade test should come out worse.
**Diagnostic (not part of the rule):** also report the cell split for crash bars
with |drop| ≥15% vs 10–15%, to see whether bigger drops bounce more at 4h
(the Part A monotonicity claim).

### (b) Cb — bounce + volume-fade agreement
**Rule (fixed):** take the bounce long ONLY when the crash bar is ALSO a volume
spike: crash-bar quote volume ≥2× the trailing-30d (180-bar) median quote volume
for that coin. Otherwise skip.
Sizing/cap/hold/fees as C0-B. Warmup 180 bars.
**Rationale:** the volume-spike fade says spike bars reverse; the bounce says
≥10% down bars reverse. A bar that is both should reverse hardest — if the two
small effects stack. If volume is uninformative for single-bar drops (Part A Q5
said exactly that: "crash bars are high-volume by construction"), the filter
should add nothing and the trade test should underperform C0-B on fewer trades.

### (c) Cc — fade + bounce as a combined portfolio
**Rule (fixed):** one portfolio, shared capital and shared 5-concurrent cap.
Two signal types, both 2% of equity, hold 4 bars, fees as C0:
- bounce longs (C0-B signals), priority 1, largest-drop-first;
- vol-spike fades (C0-F signals, both directions), priority 2,
  largest-|return|-first, only if a slot remains after bounce signals.
One position per coin (a coin cannot hold both at once; bounce wins the coin).
Warmup 180 bars.
**Rationale:** the two signals are near-uncorrelated in timing (bounce is rare,
~664 signals; fade is common) so the portfolio diversifies across many more
trades; the question is whether adding a slightly-negative-EV fade sleeve to a
slightly-positive bounce sleeve helps or hurts the total. The honest prior is
that it hurts (adding a losing sleeve to a winning one), and the test is whether
the diversification / higher trade count compensates.

### (d) Cd — basis as safe core + bounce as satellite
**Rule (fixed):** 80% of capital ($8.00) in the basis hedge, 20% ($2.00) in the
bounce satellite. Basis leg: equal-weight across the coins with Gate funding
data (see §5d), held 2 Jun–28 Nov 2026 (the 179-day fetchable window; before
2 Jun 2026 the $8 sits in cash), earning the pooled net funding yield measured
in §5d (rate-based net ≈ gross − 0.38% round trip amortised over the window),
hedge max DD taken as the Phase 8 pooled 0.17%. Satellite leg: C0-B bounce
rules run standalone on $2.00 starting capital (2% of satellite equity per
trade, max 5 concurrent, kill-switch at satellite equity $1.60 = 80% of $2).
Blended final = basis-leg final + satellite-leg final. Blended max DD reported
from the combined daily equity series (basis leg marked daily from cumulative
funding accrual; satellite from its engine curve).
**Rationale:** the only positive-EV, low-risk component is the basis; the only
positive-mean directional component is the bounce. The blend tests whether the
combination beats either leg alone on return-per-unit-drawdown. The honest
prior: the basis leg contributes ~$0.02–0.03 over the window, so the blend is
essentially the satellite scaled down — it cannot beat the bounce alone in
absolute dollars, only in risk-adjusted terms.

### (e) Ce — triple agreement: bounce + volume spike + whale-flow fade
**Rule (fixed):** take the bounce long ONLY when the crash bar satisfies BOTH:
(i) quote volume ≥2× trailing-30d median (as Cb), AND (ii) taker-buy share of
the crash bar ≤0.40 (net taker selling — the whale-flow fade direction: strong
one-sided selling reverses). Otherwise skip.
Sizing/cap/hold/fees as C0-B. Warmup 180 bars.
**Rationale:** three independent small effects (overshoot bounce + spike reversal
+ flow reversal) pointing the same way (long). If mean reversion is one
underlying phenomenon counted three times, the filter adds nothing but n-loss;
if the three carry independent information, the filtered cell should show a
higher P(up next 4) and mean return than any single filter. Cell stats are
reported before the trade test so the stacking claim can be judged directly.

### Diagnostic (not a combination): C0-B uncapped
Bounce alone with max concurrent raised from 5 to 50 (same 2% sizing). Part B
showed the 5-cap is what neutered S1; this one number quantifies the cap cost
in the shared engine. It is NOT counted as beating the bar — it is a
concurrency-regime check, and holding up to 50 concurrent crash positions is a
different (much riskier) strategy.

## 3. Q1 — RESULTS

Engine validation first: **C0-B replicates Part B's S1 exactly** — $10.2507,
+2.51%, max DD −6.76%, 358 trades, 49.16% win, 664 signals seen. Same engine,
same rules, same numbers to the cent, so all comparisons below are
apples-to-apples. Pooled 4h base rates (this run): P(up next 4) 47.61%,
mean next-4 return −0.01% (n=445,523 bars).

### 3.1 Filter cells (diagnostics — what the filters actually select)

| Filter on the 4h ≥10% crash bar (n=664, 64.91% / +4.96% gross) | n | P(up next 4) | Mean next-4 (net) |
|---|---|---|---|
| All crash bars | 664 | 64.91% | +4.96% (+4.81%) |
| High-vol regime (Ca filter) | 486 | 67.49% | +5.53% (+5.38%) |
| Low-vol regime | 178 | 57.87% | +3.41% (+3.26%) |
| Volume spike ≥2× median (Cb filter) | 579 | 64.94% | +4.97% (+4.82%) |
| No volume spike | 85 | 64.71% | +4.87% (+4.72%) |
| Triple: spike + buy_share ≤0.40 (Ce filter) | 13 | 61.54% | +5.74% (+5.59%) |
| Spike but buy_share >0.40 | 566 | 65.02% | +4.96% (+4.81%) |
| Drop ≥15% (diagnostic only) | 209 | 80.86% | +9.19% (+9.04%) |
| Drop 10–15% (diagnostic only) | 455 | 57.58% | +3.02% (+2.87%) |
| Buy_share ≤0.40 alone | 14 | 64.29% | +6.77% (+6.62%) |

Two readings that matter: (1) the high-vol filter genuinely separates —
+5.53% vs +3.41% mean, +9.6pp on hit rate; (2) the volume filter separates
**nothing** — 87% of crash bars are already volume spikes, and spike vs
no-spike cells are identical (64.9% vs 64.7%). The whale leg is nearly
non-existent as a filter: only 14 of 664 crash bars have buy_share ≤0.40
(verified: crash-bar buy_share median 0.474, mean 0.474 — crash bars are
near-balanced in taker flow, not seller-dominated; only 2.1% ≤0.40).
The ≥15% split is the strongest cell in the whole exercise and was NOT a
pre-registered rule — it is a candidate for follow-up, not a claim.

The 4h fade cell (C0-F's signal, both sleeves): n=38,324, signed win rate
52.03%, mean signed return −0.00% gross. Split by sleeve: **long sleeve
(fade down bars) +0.286% gross/trade; short sleeve (fade up bars) −0.276%**.
The fade is a downside-only phenomenon at 4h — fading up bars loses, exactly
the asymmetry Part A found for bounces. The 15m fade edge (+3.19pp) does NOT
reproduce at 4h in this form.

### 3.2 Trade tests ($10, 1 Sep 2024 → 25 Nov 2026, 2% sizing, max 5 concurrent, kill-switch $8.00)

| System | Final | Return | Max DD | Trades | Win | Mean net/trade | DSR | Sharpe (ann.) | Kill-switch |
|---|---|---|---|---|---|---|---|---|---|
| **C0-B bounce alone** | $10.2507 | +2.51% | −6.76% | 358 | 49.16% | +0.373% | 0.180 | 0.31 | no |
| **C0-F fade alone (4h)** | $7.9831 | −20.17% | −21.53% | 4,965 | 53.13% | −0.218% | 0.001 | −1.05 | **YES, 23 Sep 2026** |
| **(a) Ca bounce + high-vol** | **$10.6228** | **+6.23%** | **−4.66%** | 268 | 51.12% | **+1.16%** | 0.414 | 0.71 | no |
| **(b) Cb bounce + vol spike** | $10.4155 | +4.16% | −5.13% | 310 | 49.35% | +0.686% | 0.280 | 0.51 | no |
| **(c) Cc bounce + fade portfolio** | $7.9779 | −20.22% | −21.66% | 4,967 | 53.11% | −0.219% | 0.001 | −1.05 | **YES, 23 Sep 2026** |
| **(d) Cd basis core + bounce satellite** | $10.0630 | +0.63% | −1.38%* | — | — | — | — | — | no |
| **(e) Ce triple agreement** | $10.1457 | +1.46% | −0.32% | 13 | 53.85% | +5.58% | 0.892† | 1.14† | no |
| DIAG bounce uncapped (max 50) | $15.0501 | +50.50% | −4.87% | 541 | 61.37% | +4.16% | 0.935 | 1.05 | no |

\* Blended max DD is approximate (basis daily path mixes 4h/8h funding accrual — see §3.3).
† Ce's DSR/Sharpe are meaningless at n=13 trades; quoted only for completeness.

**Per combination, against its components:**

- **(a) Ca — the best combination, and the only one that clearly beats its
  component.** $10.6228 vs $10.2507 for bounce alone (+3.7pp more return,
  max DD −4.66% vs −6.76%, mean net/trade 3.1× the bounce alone). The cell
  supports it (high-vol +5.53% vs low-vol +3.41%). **But it does not beat
  the harness bar:** DSR 0.414 — only a 41% posterior probability the true
  Sharpe is positive after deflating for 7 trials. The conventional bar is
  DSR > 0.95. Ca is the best combination found and still not proven.
- **(b) Cb — beats bounce alone in the trade test ($10.4155) but the cell
  says the filter adds nothing** (64.94% vs 64.71%, +4.97% vs +4.87%).
  The trade-test gain comes from taking 310 trades instead of 358 under the
  same 5-cap — different cap sampling, not a better signal. Do not credit
  volume for this. DSR 0.280.
- **(c) Cc — fails catastrophically.** The portfolio is dominated by the
  losing fade sleeve (4,609 fade trades vs 358 bounce trades) and hits the
  kill-switch on 23 Sep 2026 at $7.98. Adding a negative-EV sleeve to a
  positive one did exactly what the honest prior predicted. The bounce
  priority rule could not save it because the fade fires ~100× as often
  (≈4,600 fade trades against at most 358 bounce trades).
- **(d) Cd — the blend earns less than the bounce alone, with less
  drawdown.** Basis leg: $8.00 → $8.0129 (+$0.013 over the 179-day window at
  the pooled 100-coin net +0.33%/yr). Satellite: $2.00 → $2.0501 (same
  +2.51% as C0-B, scaled). Blended $10.0630 (+0.63%, max DD −1.38%
  approx). It does not beat the bounce alone in dollars — the basis leg
  contributes one cent — only in risk-adjusted terms, and only because 80%
  of the capital sat in a near-zero-return hedge (and in cash before Jun
  2026, when no funding data exists). The basis is a safe core that pays
  nothing at this size, as Phase 8 already showed.
- **(e) Ce — untestable.** The filter fires 13 times in 26 months because
  crash bars are not taker-seller-dominated (median buy_share 0.474).
  $10.1457 on 13 trades proves nothing either way. The interesting finding
  is the negative one: the whale-flow fade and the crash bounce barely
  overlap, so they cannot stack.

**Diagnostic — the cap is the whole story for the bounce.** Uncapped (max 50
concurrent, same 2% sizing): **$15.0501 (+50.50%), max DD −4.87%, 541
trades, 61.37% win, mean net +4.16%/trade, DSR 0.935, Sharpe 1.05.** It
takes 541 of 664 signals and earns close to the cell mean (+4.81% net).
This confirms Part B's diagnosis exactly, in the shared engine. But it is a
diagnostic, not a combination: holding up to 50 concurrent crash positions
(100% of equity deployed in crash clusters) is a different, much riskier
strategy; DSR 0.935 is still below the 0.95 bar; parameters (≥10%, 4-bar
hold) are in-sample; events cluster so effective n ≪ 541; zero slippage is
assumed at the close of −10% bars. It is the strongest number in the whole
informed re-run and still not a proven edge.

### 3.3 Q1 verdict

**Best combination: (a) bounce + high-vol regime filter — $10.6228 (+6.23%),
max DD −4.66%, 268 trades, 51.12% win, mean net +1.16%/trade, DSR 0.414 —
vs its component bounce alone $10.2507 (+2.51%, DD −6.76%, DSR 0.180).**
It beats the component on return, drawdown and per-trade mean, and the cell
supports the filter. It does **not** beat the harness bar (DSR 0.414 ≪ 0.95).
No combination beats the bar. The honest summary: combinations help at the
margin (Ca, Cb) or hurt badly (Cc); none turns a marginal edge into a proven
one; the largest gain in the exercise comes from removing the concurrency
cap, not from combining signals.

## 4. Q2 — NEW SIGNALS (hypotheses fixed before running)

### (a) N-a — cross-coin crash effects
**Hypothesis (fixed):** a crash in BTC predicts a bounce in altcoins — if crashes
are market-wide and mean reversion is a market phenomenon, alts should bounce
after a BTC crash almost as much as after their own crash; if the bounce is
coin-specific overshoot, alts should bounce only after their OWN crash and a BTC
crash should predict nothing (or continuation) in alts.
**Test (fixed):** events = 4h bars where BTC single-bar return ≤ −10% (also
≤ −5% as a larger-n variant). For each event, pooled next-4-bar return of all
other 99 coins (each alt equally weighted, measured from the same bar close).
Report n (events × alts), P(up), mean return, vs (i) alt unconditional base
P(up next 4), (ii) BTC's own bounce after its own crash, (iii) alt bounce after
alt's own ≥10% crash. Reverse check: alt crash (any coin ≥10% down) → BTC
next-4-bar return. n≥100 required; events cluster, so effective n is smaller —
stated, not hidden.

### (b) N-b — category effects
**Hypothesis (fixed):** meme coins behave differently from the rest — more
violent, more mean-reverting — because their crashes are retail-driven
overshoots; L1/major coins should bounce least (their crashes are more
information-driven). DeFi/gaming/AI sit in between.
**Test (fixed):** group the 100 coins by CoinGecko category (fetched live at run
time; bucket rule: first matching category in order Meme → Gaming → AI →
DeFi → Layer-1 → Other; full mapping in the JSON). Per bucket, on 4h bars:
bounce cell (single-bar drop ≥10%: n, P(up next 4), mean next-4 return),
unconditional base P(up next 4), and mean |bar return| (wildness). Buckets with
bounce n<100 are reported but not claimed. No per-bucket trade test — the
question is whether any bucket differs, not whether a bucket trades.

### (c) N-c — listing-age effects
**Hypothesis (fixed):** newly-listed coins behave differently in their first
months — wilder (higher |bar return|), weaker bounce (their crashes are
sell-the-news / unlock-driven and keep falling) — than the same coins later and
than old coins in the same calendar window.
**Test (fixed):** "new" = first 4h bar after 1 Sep 2024 (listing starts recorded
per coin; not gaps). For each new coin, split its history into first 90 days
after listing vs after day 90. Pooled across new coins: mean |bar return|,
bounce cell (n, P(up next 4), mean), base P(up next 4), in each half. Control:
old coins (listed before Sep 2024) over the same calendar dates as the new
coins' first-90-day windows (pooled). If bounce n<100 in the first-90-day pool,
report n and do not claim.

### (d) N-d — funding on the 100 coins
**Hypothesis (fixed):** the basis yield is higher on the new coins than the
+0.65%/yr pooled on the 24 — newer / smaller coins have higher funding (more
speculative long demand) and the 24-coin pool was dragged down by four
catastrophic losers (SAND, QNT, POLYX, INJ).
**Test (fixed):** same method as Phase 8 (Gate public funding history,
`GET /api/v4/futures/usdt/funding_rate`, 179-day window ending 28 Nov 2026 —
the 180-day wall has moved since Phase 8, so Jun 1 is no longer fetchable).
Reuse Phase 8's 24-coin files for the old coins; fetch the 76 new coins.
Per coin: n settlements, mean rate, gross annualised = mean × settlements/day
× 365 (4h-settling coins use 6/day). Pooled equal-weight gross for new-76 vs
old-24; net ≈ gross − 0.38% round trip amortised over 179 days (= gross −
0.78pp), rate-based (no price weighting — stated limitation vs Phase 8's
price-weighted +0.65%/yr). Coins with no Gate perp reported as no-contract.
Small fetch only: one call per coin, limit=1000.

### (e) N-e — crash breadth (own candidate)
**Hypothesis (fixed):** idiosyncratic crashes bounce more than market-wide
crashes. A single coin crashing ≥10% while the market is calm is an overshoot;
ten coins crashing in the same 4h bar is systematic selling that continues.
**Test (fixed):** at each 4h bar close, breadth = number of coins with
single-bar return ≤ −10% in that bar. Bounce events (own-coin ≥10% drop)
split by breadth of their bar: 1, 2–4, 5–9, ≥10. Report per bucket n,
P(up next 4), mean next-4 return, vs the pooled bounce cell. If the ≥10 bucket
bounces materially less than the breadth-1 bucket, breadth is a real filter
(and a candidate combination for later work — NOT retrofitted into §2, which
is already frozen).

## 5. Q2 — RESULTS

### (a) N-a — cross-coin crash effects: BTC barely crashes, and the test mostly fails to fire

- **BTC never fell ≥10% in a single 4h bar in the whole window** (0 events;
  BTC's worst 4h bar was −5.42%). The ≥10% leg of the test cannot run at all.
- BTC ≥5% variant: **4 events only.** Alts after those 4 bars: P(up next 4)
  76.5%, mean +6.75% (n=341 alt-observations, but effective n=4 events —
  unclaimable, reported for completeness).
- Reverse — alt crash (any coin ≥10% down) → BTC next 4 bars: n=664 events
  (clustered into ~300 distinct bars), P(up) 54.1% vs BTC's own unconditional
  base 50.9% (+3.1pp), mean +1.37% vs BTC base mean +0.02%. Weak and
  clustered — no cross-coin edge demonstrated.
- Alt own-crash bounce for comparison: 64.9% / +4.96% (n=664).
- **Verdict: hypothesis untestable as stated at the ≥10% level (BTC never
  does it), and the ≥5% variant is 4 events. No cross-coin signal found.
  The bounce is coin-specific as far as this data can say.**

### (b) N-b — category effects: the hypothesis is REVERSED — memes bounce least, L1 bounces most

Categories from CoinGecko (98/100 coins; AWE→AI and BROCCOLI714→Meme assigned
manually — no CoinGecko id found for either). Bucket rule as fixed in §4.
Bases are unconditional P(up next 4 bars) over ALL 4h bars in the bucket.

| Bucket | Coins | Mean \|bar\| | Base P(up4) | Bounce n | Bounce P(up4) | Bounce mean (net) |
|---|---|---|---|---|---|---|
| Meme | 16 | 1.63% | 46.69% | 169 | 54.44% | +1.20% (+1.05%) |
| Gaming | 6 | 1.52% | 46.95% | 56 | 64.29% | +9.19% (+9.04%) |
| AI | 11 | 1.55% | 46.70% | 59 | 72.88% | +7.00% (+6.85%) |
| DeFi | 28 | 1.39% | 48.07% | 137 | 67.88% | +5.37% (+5.22%) |
| Layer-1 | 22 | 1.34% | 48.36% | 113 | 71.68% | +7.80% (+7.65%) |
| Other | 17 | 1.44% | 47.46% | 130 | 66.15% | +4.20% (+4.05%) |
| Pooled | 100 | — | 47.61% | 664 | 64.91% | +4.96% (+4.81%) |

- Memes ARE the wildest (mean |bar| 1.63% vs L1 1.34%) but they bounce
  **least**: 54.4% / +1.20% vs pooled 64.9% / +4.96% — the only bucket
  below the pooled bounce rate by a wide margin. Layer-1 bounces most
  (71.7% / +7.80%). Meme-vs-L1 gap is ~17pp on hit rate (≈3σ given
  n=169/113) — a real difference, in the opposite direction from the
  hypothesis. Interpretation: meme crashes are more often the start of
  something worse (their crashes are information — the trade is over),
  while major-coin crashes are overshoots that revert.
- Gaming (n=56) and AI (n=59) bounce means look large (+9.19%, +7.00%)
  but n<100 — not claimable, reported only.
- **Verdict: category matters, but backwards from the hypothesis. No bucket
  is a standalone trade (best claimable cell is L1 at 71.7%/+7.80%, n=113 —
  a candidate for a follow-up trade test, not a claim).**

### (c) N-c — listing-age effects: new coins are wilder and bounce less, but under-powered

26 coins first traded after 1 Sep 2024 (listing starts recorded per coin).

| Group | Bars | Mean \|bar\| | Bounce n | Bounce P(up4) | Bounce mean |
|---|---|---|---|---|---|
| New coins, first 90 days | 13,850 | **2.08%** | 79 | 50.63% | +1.12% |
| New coins, after day 90 | 69,743 | 1.54% | 129 | 58.91% | −0.06% |
| Old coins, same calendar windows | 1,026,824 | 1.49% | 1,639 | 71.38% | +6.92% |

- Wildness: confirmed — new coins' first 90 days average 2.08% |bar| vs
  1.49% for old coins in the same calendar windows.
- Bounce: new coins bounce less in their first 90 days (50.6% vs 71.4%
  same-calendar old coins) and still less after day 90 (58.9%). But
  bounce n=79 in the first-90-day pool is below the n≥100 rule, and the
  comparison is confounded by calendar regime (the bounce edge fades over
  time; new listings cluster in later, weaker-bounce periods).
- **Verdict: directionally as hypothesised, but not proven — n=79 and a
  calendar confound. Suggestive, not a signal.**

### (d) N-d — funding on the 100 coins: new coins pay LESS, not more — hypothesis rejected

Gate public funding history, 179-day window 2 Jun–28 Nov 2026 (the 180-day
wall moved since Phase 8). 90 of 100 coins have a Gate perp; 10 do not
(WIN, PORTAL, SYN, DODO, GNO, DCR, BROCCOLI714, ATM, 1MBABYDOGE, HOT).
29 coins settle every 4h (6/day); the rest every 8h (3/day). 27 four-hour
coins initially hit the 1,000-record limit and were repaired with a paginated
second fetch (AERO repaired in a second pass); no coin is truncated now.
Rate-based method (gross = mean rate × settlements/day × 365; net = gross −
0.38% round trip amortised over 179 days = gross − 0.78pp). NOT
price-weighted like Phase 8's pooled +0.65%/yr — the old-24 comparison below
uses the same rate-based method on both sides (old-24 rate-based: +0.54%/yr
net, vs Phase 8's price-weighted +0.65%/yr — consistent).

| Pool | Coins w/ data | Gross ann. (eq-wt) | Net ann. (eq-wt) | Median net | Net-positive |
|---|---|---|---|---|---|
| New 76 | 66 | +1.03%/yr | **+0.25%/yr** | +2.62%/yr | 49/66 |
| Old 24 | 24 | +1.31%/yr | **+0.54%/yr** | +2.00%/yr | 20/24 |
| All 100 | 90 | +1.10%/yr | **+0.33%/yr** | +2.54%/yr | 69/90 |

- Best: MUBARAK +17.65%/yr net; SFP +10.33%; BANANAS31 +9.48%.
  Worst: RIF −67.57%/yr; SAND −32.19%; JST −22.40%; RSR −13.59%.
  The pooled number is dragged down by a few catastrophic funding losers,
  exactly as in Phase 8 — the median coin earns +2.5%/yr but a passive
  equal-weight hold earns +0.33%.
- **Verdict: hypothesis REJECTED. The new coins yield less (+0.25%/yr)
  than the old 24 (+0.54%/yr), not more. The 100-coin basis trade pays
  +0.33%/yr net — even less than the 24-coin pool. No new funding edge.**

### (e) N-e — crash breadth: hypothesis INVERTED, and it rides six bars

| Breadth (coins crashing ≥10% in the same 4h bar) | Bounce n | P(up next 4) | Mean next-4 |
|---|---|---|---|
| 1 (idiosyncratic) | 254 | 51.18% | +0.54% |
| 2–4 | 117 | 47.86% | −0.62% |
| 5–9 | 11 | 54.55% | +1.54% |
| ≥10 (market-wide) | 282 | **84.75%** | **+11.40%** |
| Pooled | 664 | 64.91% | +4.96% |

- The pattern is the opposite of the hypothesis: idiosyncratic crashes
  barely bounce (51.2% / +0.54% — no edge at all), while market-wide
  crashes bounce hardest (84.8% / +11.40%).
- **But the ≥10 bucket is six bars:** 2025-10-10 20:00 UTC (86 coins),
  2025-02-03 00:00 (71), 2024-12-20 08:00 (68), 2024-12-09 20:00 (23),
  2025-01-19 20:00 (22), 2024-12-10 12:00 (12) — 282 events from 6
  systemic crash bars. Effective n=6, not 282. The "edge" is the statement
  that the three biggest market-wide crash bars in the window were followed
  by sharp bounces — true, and untradeable as a filter (you cannot know in
  advance that a crash bar is one of the six, and there are only six).
- Breadth 2–4 actually bounces WORSE than breadth 1 (47.9% / −0.62%).
- **Verdict: hypothesis rejected as stated. Breadth does not filter the
  bounce the way hypothesised; the ≥10 result is a six-bar artefact. NOT
  retrofitted into §2 (which was already frozen). A genuine follow-up would
  be: trade ONLY breadth-1 crashes? No — breadth 1 has no edge either
  (51.2%). Breadth kills the bounce as a standalone signal for
  idiosyncratic crashes and concentrates it in six systemic bars.**

## 6. Verdict

**Best combination: (a) bounce + high-vol regime — $10.6228 (+6.23%), max DD
−4.66%, 268 trades, 51.12% win, mean net +1.16%/trade, DSR 0.414 — vs bounce
alone $10.2507 (+2.51%, DD −6.76%, DSR 0.180). It is the best combination
found and it does not beat the harness bar (DSR 0.414 ≪ 0.95). No combination
beats the bar.**

**New signals: one real difference found, in the wrong direction from the
hypothesis — category: memes bounce least (54.4% / +1.20%, n=169) while
Layer-1 bounces most (71.7% / +7.80%, n=113).** Everything else was
negative, untestable, or an artefact: BTC never crashes ≥10% in a 4h bar
(N-a untestable); new-coin bounce is suggestive but n=79 with a calendar
confound (N-c); new-coin funding pays less, not more (N-d, +0.25% vs
+0.54%/yr); breadth inverts the hypothesis on six bars (N-e). The fade +
bounce portfolio (Cc) hit the kill-switch; the triple-agreement filter (Ce)
fires 13 times because crash bars are not taker-seller-dominated. The single
largest number in the exercise is the uncapped-bounce diagnostic ($15.05,
+50.5%, DSR 0.935) — it confirms the 5-concurrent cap, not a combination,
neutered S1, and it still sits below the 0.95 DSR bar.

**One-line verdict: the high-vol-filtered bounce is the best combination
($10.62 vs $10.25 bounce alone) but unproven (DSR 0.41); the only new
signal is that memes bounce least and majors bounce most; nothing here beats
the harness bar.**

### Bugs found and fixed during this task (all in the JSON, pre-patch file kept as `.bak-prepatch`)

1. Main run's N-b "base" rates were computed on crash bars only (mask bug)
   — discarded; patch recomputes unconditional bases.
2. Main run's CoinGecko loop died on WLD (id `worldcoin` is a 404; correct
   id is `worldcoin-wld`) — 69/100 categories were manual fallbacks. Patch
   re-fetched with per-coin error handling: 98/100 from CoinGecko, 2 manual
   (AWE→AI, BROCCOLI714→Meme, no CoinGecko id found).
3. AERO's funding file was truncated at the 1,000-record limit (fetched
   after the first repair pass ran) — repaired in the patch pass; no coin is
   truncated now.
4. Main run's Cd basis final used a cumulative-mean funding path that mixes
   4h- and 8h-settling coins — final recomputed from the pooled net
   annualised yield ($8.0129 vs $7.9970); blended max DD remains approximate.

## 7. Files

- `workerA3_combos_new.py` (this analysis), `workerA3_combos_new.json` (all numbers),
  `workerA3_combos_new.md` (this file).
- Funding fetch: `workerA3_funding100.py`, raw files `funding100/funding_<COIN>_USDT.json`
  (72 new coins ok, 4 no Gate perp), `funding100/fetch_summary.json`.
- Patch (category re-fetch, N-b base fix, AERO repair, Cd recompute):
  `workerA3_patch.py`, `workerA3_patch.log`; pre-patch JSON kept as
  `workerA3_combos_new.json.bak-prepatch`.
- Category map: in the JSON (`categories`).
- Run logs: `workerA3_run.log`, `funding100.log`.
