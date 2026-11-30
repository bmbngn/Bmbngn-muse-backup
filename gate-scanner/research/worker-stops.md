# Worker results — Tests 4 & 9: stop distance and R-multiple hit rates

Batch: 10-test batch on Binance BTC candle data. This file covers **tests 4 and 9 only**.
Script: [`worker_stops.py`](sandbox://workspace/gate-scanner/research/worker_stops.py)
Data: Binance BTCUSDT spot 1h candles, `/tmp/btc_klines/*.zip` — **19,224 candles, 16 Sep 2024 00:00 UTC – 25 Nov 2026 23:00 UTC, zero non-1h gaps** (timestamp normalisation applied: values ≥ 1e14 divided by 1e6, else by 1e3). All times WIB for the split boundary. 15m data was not needed — both tests are specified on 1h candles.

## Definitions used (stated before results)

**Momentum entry (identical for both tests):** LONG when `close[i] > max(high[i-20:i])` (prior 20-period high, current candle excluded); SHORT when `close[i] < min(low[i-20:i])`. Entry price = `close[i]`. **Every** qualifying candle is an entry — windows overlap, so the 1,793 entries are correlated samples, not 1,793 independent trades (effective independent n is lower). Forward window = next 24 1h candles (`i+1 .. i+24`).

**Scanner SL (R), read from `gate_scan.py`:** ATR(14h) = mean of the last 14 true ranges, `TR = max(h−l, |h−c_prev|, |l−c_prev|)` (simple mean, exactly as coded in `gate_scan.atr`). `atr_pct = ATR / close[i] × 100`. p90 wick = 90th-percentile adverse 1h wick over the last 72 candles incl. candle i (`(c−l)/c` for LONG, `(h−c)/c` for SHORT, sorted index `int(0.90×72)=64`). `sl_dist_pct = max(1.5×atr_pct, p90_wick + 0.5×atr_pct, 0.5)`. **This is the base wick stop only** — before the round-number nudge (≤ ~0.75% wider, occasional) and before the v9 order-block stop (needs 4h data, applied only if affordable; no live case has used one yet). R is therefore the scanner's ATR/wick stop, not its final SL.

**Test 4 — adverse excursion:** worst low (LONG) / worst high (SHORT) over the next 24 1h candles, as % from entry. Survival at stop d% = share of entries with excursion ≤ d%.

**Test 9 — R race:** within the next 24 1h candles, which touches first — +kR favourable (high for LONG / low for SHORT) or −1R adverse — checked on **1h candles**. Same-candle both-touch is counted as a STOP loss (conservative, stop-first); the count is reported. Entries reaching neither in 24h are "neither". Expectancy (as specified) = `hit_rate × k − (1 − hit_rate) × 1`, in R units — this charges every "neither" as a full −1R loss, which is harsh, so the expectancy with neither counted as 0 (time-stop breakeven) is also reported.

**Base rate:** the same quantities from a RANDOM 1h candle with a random direction (50/50), same R formula, same 24h window, n = 2,000 (seed 42).

**Split-sample:** entries with candle index < 70% of N (before **30 Mar 2026 16:00 UTC / 23:00 WIB**) vs ≥ 70% (after).

---

## TEST 4 — Optimal stop distance

**n = 1,793 entries (LONG 920, SHORT 873).**

| Stop distance | Survival (entries staying within it, 24h) |
|---|---|
| 1.0% | **39.4%** (707/1,793) |
| 1.5% | **55.3%** (991/1,793) |
| 2.0% | **66.8%** (1,198/1,793) |
| 2.5% | **76.0%** (1,362/1,793) |

- **Scanner's own SL: median 0.97%** (p10 0.61%, p90 1.59%, range 0.50–3.59%). Only **38.8% of entries survive it (695/1,793)** — i.e. the scanner's SL sits at the **39th percentile** of the adverse-excursion distribution. Median adverse excursion is **1.31%**, larger than the median stop (0.97%): the stop is tighter than the median noise move.
- SL leg binding: p90-wick leg binds 60.2% of the time, 1.5×ATR leg 39.8%.
- Distances for higher survival: **80% → 2.78%, 90% → 3.80%, 95% → 4.88%**. (Adverse excursion p90 3.80%, p95 4.88%.)
- **Base rate (random entry):** median excursion 1.16%; survival 44.8% / 60.2% / 69.7% / 77.8% at 1 / 1.5 / 2 / 2.5%; scanner-SL survival 44.8%. **Breakout entries survive WORSE than random entries at every distance** — buying a 20-period-high breakout means entering after a run, and the pullback against you is larger than from a random candle. The momentum entry is adverse-selected for pullbacks.
- **Split-sample (stable):** first 70% n=1,291 — scanner-SL survival 38.5%, survival 37.8 / 53.1 / 65.1 / 73.7% at 1 / 1.5 / 2 / 2.5%; last 30% n=502 — scanner-SL survival 39.4%, survival 43.6 / 60.8 / 71.1 / 81.9%. Same story in both halves (last 30% slightly calmer: median SL 0.85% vs 1.02%, median excursion 1.15% vs 1.36%).
- LONG vs SHORT: scanner-SL survival 39.5% (LONG, n=920) vs 38.0% (SHORT, n=873) — no material difference.

**What it means for the Gate/Binance scanner:** the scanner's stop is far too tight for a raw breakout entry — it would be stopped out ~61% of the time within 24h by noise alone, and the p90-wick design ("survive 9 of 10 recent hourly spikes") does not deliver that on the forward window because the forward excursion is a 24-candle minimum, not a single hourly wick. **Concrete improvement:** do not trust the current SL distance on breakout-style entries; either widen the stop toward ~2.5–2.8% (≈76–80% survival) and accept the lower leverage / worse ratio that implies, or keep the tight stop only where the scanner's other filters (monthly S/R anchor, ML, confidence tiers) demonstrably add edge — the raw breakout entry on its own has none (see Test 9). Note the trade-off honestly: a 2.8% stop at the scanner's 15/SL% leverage rule cuts leverage from ~15x to ~5x and needs a ~4.2% move just to reach TP1 1.5R.

---

## TEST 9 — R-multiple hit rates (same Test-4 entry, R = scanner SL)

**n = 1,793 per target (1h touch checks, stop-first on same-candle both-touch).** Same-candle both-touch counts are tiny (9 at 1.0R, 4 at 1.5R, 1 at 2.0R, 0 above) — they do not move any result.

| Target (vs −1R) | Hit rate | SL-first | Neither (24h) | Expectancy (specified: neither = −1R) | Expectancy (neither = 0) |
|---|---|---|---|---|---|
| **+1.0R** | **47.1%** (844/1,793) | 47.7% | 5.2% | **−0.059R** | −0.007R |
| **+1.5R (TP1)** | **36.3%** (651/1,793) | 54.2% | 9.5% | **−0.092R** | **+0.003R** |
| **+2.0R** | **26.7%** (479/1,793) | 57.6% | 15.7% | **−0.199R** | −0.041R |
| **+2.5R (TP2)** | **20.7%** (371/1,793) | 59.3% | 20.0% | **−0.276R** | −0.076R |
| **+3.0R** | **16.2%** (291/1,793) | 60.0% | 23.8% | **−0.351R** | −0.113R |

- **Verdict, plainly: TP1 1.5R does NOT hold up as a profitable target on the raw breakout entry, and TP2 2.5R is clearly worse.** Breakeven hit rates are 40% at 1.5R and 28.6% at 2.5R; observed 36.3% and 20.7% fall short of both. **The best expectancy of any multiple tested is +1.0R** (−0.059R specified / −0.007R with neither=0 — essentially breakeven), and even it is negative. Expectancy falls monotonically as the target rises: every step from 1.0R → 3.0R loses more. No multiple tested is profitable.
- **Base rate (random entry, n=2,000):** +1.5R hit 34.9% (EV −0.128R), +2.5R hit 18.1% (EV −0.365R). The breakout entry beats random by only +1.4pp at 1.5R and +2.6pp at 2.5R — a negligible edge that does not survive costs.
- **Split-sample (stable):** +1.5R hit 36.3% first 70% (n=1,291) vs 36.5% last 30% (n=502); +2.5R hit 21.0% vs 19.9%. No regime change; the negative EV is not a first-half artefact.
- LONG vs SHORT: +1.5R hit 33.0% LONG (n=920, EV −0.174R) vs 39.7% SHORT (n=873, EV −0.006R); +2.5R hit 18.0% LONG vs 23.5% SHORT. Shorts do somewhat better — consistent with BTC's 24h downside skew in this window — but neither side is profitable at TP2.
- **Costs make it worse:** the scanner's own net-move math charges 0.15% round-trip taker fees. With median R = 0.97%, that is ≈0.15R per round trip, which turns even the neither=0 breakeven at 1.5R (+0.003R) into roughly −0.15R. Funding (3 settlements/24h) is on top for perps.

**What it means for the Gate/Binance scanner:** **no change to the TP ladder on this evidence alone — but no validation either.** The scanner's edge, if it has one, must come from its other filters (monthly S/R anchor, ML direction, confidence tiers, 21:00 timing), because the raw momentum entry + ATR stop + 1.5R/2.5R ladder is a breakeven-to-losing system on BTC spot 1h data. Concrete implications: (1) do not loosen TP2 or chase higher multiples — expectancy gets worse with distance, so a "let winners run to 3R" change would lose more; (2) if anything, the data favour banking earlier — +1.0R has the least-negative expectancy — but that is a breakeven target, not a fix, and it would need the scanner's filters to supply the missing edge; (3) any claim that TP1/TP2 are validated must be re-tested on the scanner's *filtered* setups (tier-passing only), not on raw breakouts — this test says the ladder alone carries no edge.
