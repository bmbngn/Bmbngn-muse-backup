# Synthesis — what changed, and how to look forward

Written 2026-11-28 by Muse, after items 1–4 of the research queue (trading challenge, volume-only, whale-flow, 60 patterns on 1d/3d) and everything before them. Every number below was verified against its report on disk.

## 1. What we believed before any study (Nov 2026)

- The scanner's premise: monthly support/resistance + an ML ensemble (GRU + XGBoost) + funding/OI confluence can predict the next 24h direction at 68%+ confidence, and 20x leverage amplifies a real edge.
- Candlesticks, Elliott Wave, channels, ICT, RSI, volume and whale flow were all assumed to carry signal worth trading.
- A small account could compound to $100k by directional trading.

## 2. What each line of work found

| Line | Verdict in one line | Key number |
|---|---|---|
| Scanner ML | At chance. Shuffled CV manufactures a fake edge. | Purged AUC 0.524–0.529; shuffled 0.609; net DSR ~0; gross +25% → net −32% after fees |
| Literature (top 3) | 0-for-3 in tradable terms | Flores harness failed, MDPI failed, HAR-RV replicates as a forecaster but loses the stop test (52.1% vs 58.1% survival) |
| Guo spillovers | Does not replicate as a tradable edge | Lagged corr +0.011; net −23.43%/day at 5-min rebalance |
| Elliott Wave / channels | Both fail under fixed definitions | Random walk makes MORE clean 5-wave impulses; 1h channel-breakout continuation only 34.8% |
| Bake-offs (1x and 20x) | No strategy ends above $1 net | S1 control $0.9839 (1x) / $0.7011 (20x); 20x accelerates losses; 0 liquidations |
| Triggers, 48h and 3h | Same coin flip, more trades, more fees | 3h: TIME_STOP is the modal exit (76.4%); full ladder 2.2% |
| Funding / basis | Pays almost nothing pooled; the hedge itself is remarkably safe | Net +0.65%/yr; hedge max DD 0.17%; $1 infeasible; $10 earns cents; filters make it worse (best −3.21%/yr) |
| Candlesticks, 60 patterns | None survive — not on 15m/1h/4h/12h, not on 1d/3d | Famous names −1.7pp to +0.9pp at 15m; Hammer/Morning Star are ANTI-predictive at 1d/3d |
| Volume-only | Magnitude yes, direction no | Top-decile volume → big move 3.6× more likely; fade +3.19pp but −0.1191%/trade; straddle −0.150%/trade |
| Whale-flow | Small reversal, fee-killed; real whale trades also zero | Fade +1.52pp but −0.141%/trade; whale corr +0.003 (n=705) |
| Trading challenge ($10, informed) | Best design = one basis hold; survival yes, riches no | $10.1669 (+1.67%); believable EV $10.02–$10.12; $100k in ~3,900 years at that rate |
| Follow-ups | Both closed | Funding filter loses; Bearish Harami collapses on fresh data (+6.40pp → +0.89pp) |

## 3. What survives — the honest inventory

1. **The basis hedge is the only positive-EV, low-risk thing found.** Long spot + short perp, delta-neutral, collects funding. Safe (0.17% max drawdown) and slightly positive (+0.65%/yr pooled). But it needs at least $6.17 to run at all, and at $10 it earns cents a year. It is a savings account, not a trading strategy.
2. **Magnitude is predictable; direction is not.** Volatility and volume both predict how big the next move is (3–3.6× lift). Neither predicts which way. The straddle that should monetise magnitude loses exactly the fee, twice.
3. **Two small mean-reversion effects are real — and too small to trade.** Fading a volume spike (+3.2pp) and fading whale flow (+1.5pp) are both split-stable and work on all 24 coins. Each is worth about +0.03% gross per trade against a 0.15% fee. They would need fees roughly 5–7× lower to break even.
4. **Fees are the whole game.** At 0.15% retail round-trip, a coin flip loses. At 0.02% or with rebates, the same coin flip can win. Every edge we found dies in the 0.15% gap.
5. **Risk math.** 1% risk per trade → ~8% chance of ruin; 10% risk → ~96%. Kelly on every tested system is negative — the optimal bet size is zero. Leverage does not create an edge; it accelerates the absence of one.
6. **Method.** Three things manufacture fake edges and must never be trusted again: shuffled cross-validation (+0.083 AUC of nothing), in-sample pattern selection (Harami +6.4pp → +0.9pp on fresh data), and pooled averages that hide per-coin differences. The harness bar stands: purged AUC > 0.53 AND net DSR > 0, or it is not believed.

## 4. What would change the verdict (the open doors)

- **A per-coin pocket above 60%.** The pooled null could be hiding a coin that works at one timeframe. That is exactly what the 100-coin ML work (items 8–9) is for — per-coin, every timeframe, not just 12h. If a cell clears 60% it must still survive fresh-data validation before being believed (Harami lesson).
- **A fee-structure change.** If retail fees ever fall to pro levels, the two fade effects become marginally tradeable. Re-test then, not before.
- **A genuinely new data source.** Everything price-only has been exhausted. What has not been tested at scale: order-book depth, full funding/OI history, on-chain flows. The two leads here both died (OKX OI was a lookahead artefact; COT failed on fresh data; tweets hurt), so a new source starts guilty until proven innocent.
- **The blank-slate challenge (item 6).** A fresh instance, never shown our conclusions, designing from the data alone. If it finds something different from the basis trade — better or worse — that tells us whether our knowledge helped or hurt.

## 5. How to look forward

- **Stop researching directional price-only trading at retail fees.** That line is closed. Every method in it has been tested to the harness bar and failed. More effort there is repeating the same null with new names.
- **The scanner's honest role is a monitor, not a money-maker.** Keep the three daily scans (free, read-only) for what they are — a structured view of the market — and stop expecting them to pay.
- **The $100k path is not through trading $10.** The evidence says the best trading design earns ~$0.10–$0.17 on $10 over two years. The live path to money is the free make.fun bounties (volume-based, already running) — that is where the effort belongs. The basis trade is the only trading path, and it only matters with real size.
- **The last open door is the 100-coin work.** If it finds a per-coin pocket above 60% at any timeframe, that becomes the next test — fresh data, trade test with fees, harness bar. If it finds nothing, the directional question is closed for good and the answer is the one in section 3.

## Addendum — 2026-11-28, after the blank-slate challenge (item 6)

The blank-slate instance, given only the candle data and none of our conclusions, found a directional edge the informed work missed: a long-only downside bounce on 15m bars — buy after a ≥5% fall over 4 bars (1 hour), hold 4 more bars, −5% stop — **$13.37 from $10 (+33.7%) full window, $12.48 (+24.8%) second half, max drawdown −7.02%**. The edge itself (n=2,831, next-4-bar up 60.6% vs 47.6% base, +13.0pp, split-stable 60.6%/60.5%) is the strongest directional signal in the whole archive, and it survived fees, a stop, and a 5-position cap. Caveats: the −5%/4-bar parameters were chosen from this same data (in-sample selection — the Harami lesson applies); stops are assumed to fill exactly at the stop price; the 902 trades cluster in crash hours (correlation 0.66, not 902 independent bets). Section 5's "stop researching directional price-only trading" is therefore qualified, not withdrawn: the line is narrowed to short-horizon mean reversion after sharp drops. The 100-coin ML work (items 8–9) must test whether this edge generalizes across coins and timeframes, and the informed 3-strategy test (9b) should include a downside-bounce variant.
