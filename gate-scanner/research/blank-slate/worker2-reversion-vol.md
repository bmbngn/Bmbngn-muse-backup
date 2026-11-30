# Worker 2 — Mean reversion, volatility, volume (blank-slate)

**Data only:** Binance klines from `~/workspace/gate-scanner/research/data/`, 24 coins
(BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK,
PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ), 15m and 1h bars,
window 2024-09-01 → 2025-11-25 (open_time). No other input was read.
Coverage: 78,336 bars/coin on 15m (1,880,064 pooled), 19,584 bars/coin on 1h
(470,016 pooled). No gaps found in any coin.

**Data quirk found:** `open_time` is in milliseconds in the 2024 files and in
microseconds from 2025-01 onward. The loader normalises µs → ms (values > 1e14
divided by 1000); verified by the clean 78,336/19,584 bar counts per coin.

**No lookahead:** every signal uses only bars closed at/before the signal bar.
Entry is at the signal bar's close; "next 1-bar" = bar t+1, "next 4-bar" =
close(t+4)/close(t) − 1. Returns are close-to-close. Trailing 30-day
medians/percentiles for Tests 2–3 use only prior bars (`shift(1)` + rolling).

**Split:** first half = 2024-09-01 → 2025-10-12, second half = 2025-10-13 →
2026-11-25 (window midpoint). Rates are only reported for n ≥ 100 (per task).

## Thresholds (fixed before running)

- T1a: single-bar close-to-close move ≥ +2% (up) / ≤ −2% (down).
- T1b: 4-bar move ≥ +5% / ≤ −5% (close(t)/close(t−4) − 1).
- T2: top/bottom decile |return| = ≥ 90th / ≤ 10th percentile of the trailing
  30-day |return| distribution (15m: 2,880 bars; 1h: 720 bars), strictly prior bars.
- T3: volume spike = bar volume ≥ 90th percentile of trailing 30-day volumes.
- T4: range = (high − low)/open; range-per-unit-volume = range / (volume /
  trailing-30d median volume). Quartiles computed per coin. "Long-range low-vol"
  = range top quartile AND volume-ratio bottom half; "short-range high-vol" =
  range bottom quartile AND volume-ratio top half.

## Base rates (pooled, all bars)

| | 15m | 1h |
|---|---|---|
| n bars | 1,880,064 | 470,016 |
| P(next 1-bar up) | 46.05% | 47.64% |
| P(next 1-bar down) | 46.98% | 48.66% |
| P(next 1-bar exactly 0) | 6.97% | 3.69% |
| P(next 4-bar up) | 47.55% | 48.03% |
| mean \|next 1-bar ret\| | 0.35% | 0.69% |
| median \|bar ret\| | 0.24% | 0.47% |

Note the base up-rate is below 50% on both timeframes (7.0% of 15m bars close
exactly unchanged — stale closes, mostly small coins). **Every hit rate below
is judged against the matching directional base rate, not 50%.** "Reversal"
after an up move means next bar down (base 46.98% / 48.66%); after a down move
it means next bar up (base 46.05% / 47.64%).

## Test 1 — Mean reversion

### T1a: single-bar move ≥ 2%

| TF | Signal | n | Reversal next 1 bar (vs base) | Mean next 1 bar | Reversal next 4 bars (vs base) | Mean next 4 bars | Rev-1 split H1 / H2 | Rev-4 split H1 / H2 |
|---|---|---|---|---|---|---|---|---|
| 15m | up ≥ +2% | 7,607 | **51.91%** (base 46.98%, z=8.6) | **+0.05%** | 53.12% (base 48.68%) | −0.01% | 50.29% / 53.56% | 50.26% / 56.01% |
| 15m | down ≤ −2% | 6,507 | **53.19%** (base 46.05%, z=11.6) | **+0.06%** | 55.69% (base 47.55%) | **+0.35%** | 54.96% / 51.09% | 57.97% / 53.00% |
| 1h | up ≥ +2% | 13,347 | **52.24%** (base 48.66%, z=8.3) | **+0.05%** | 50.98% (base 50.03%) | +0.16% | 52.24% / 52.23% | 49.44% / 52.97% |
| 1h | down ≤ −2% | 12,621 | **55.93%** (base 47.64%, z=18.6) | **+0.13%** | 52.73% (base 48.03%) | +0.21% | 58.25% / 52.84% | 54.30% / 50.65% |

**Reading:** in hit-rate terms, reversion exists in *both* directions (every
cell beats its base, z = 8–19). But in money terms it is one-sided: after a
down bar the mean next return is positive (+0.06% 15m, +0.13% 1h — buying the
dip earns), while after an up bar the mean next return is *also* positive
(+0.05% both TFs — shorting the spike loses on average). Median next return
after an up bar is negative (−0.09% 15m, −0.11% 1h): the typical next bar does
reverse, but up-continuations are fatter than down-reversals, so the mean
favours continuation. **Only the downside bounce pays.**

### T1b: 4-bar move ≥ 5%

| TF | Signal | n | Reversal next 1 bar (vs base) | Mean next 1 bar | Reversal next 4 bars (vs base) | Mean next 4 bars | Rev-1 split H1 / H2 | Rev-4 split H1 / H2 |
|---|---|---|---|---|---|---|---|---|
| 15m | up ≥ +5% | 3,757 | 51.77% (base 46.98%, z=5.9) | −0.00% | 50.39% (base 48.68%) | +0.21% | 51.21% / 52.35% | 47.64% / 53.21% |
| 15m | down ≤ −5% | 2,831 | **56.13%** (base 46.05%, z=10.8) | **+0.16%** | **60.58%** (base 47.55%, z=13.9) | **+0.52%** | 55.47% / 56.88% | **60.64% / 60.51%** |
| 1h | up ≥ +5% | 7,276 | 53.15% (base 48.66%, z=7.7) | +0.05% | 51.75% (base 50.03%) | +0.21% | 52.61% / 53.83% | 48.39% / 56.03% |
| 1h | down ≤ −5% | 6,593 | 51.84% (base 47.64%, z=6.8) | +0.06% | 53.59% (base 48.03%, z=9.0) | +0.27% | 52.77% / 50.68% | 52.36% / 55.11% |

**Strongest rule in this area: 15m, 4-bar move ≤ −5% → long, hold 4 bars
(1h).** n=2,831; next-4-bar up 60.58% vs 47.55% base (+13.0pp, z=13.9);
mean +0.52%, median +0.57%, t(mean)=5.9, sd 4.74%. Split is almost identical
in both halves (60.64% / 60.51% for the 4-bar reversal; 55.47% / 56.88% for
the 1-bar reversal) — the most stable signal found. Next-1-bar version:
56.13% vs 46.05%, mean +0.16%, median +0.28%, t(mean)=1.7 (mean not
significant at 1 bar; the payoff is in the 4-bar hold).

Per-coin, 15m 4-bar ≤ −5% → next-4-bar up (n ≥ 100 only):

| Coin | n | Hit | Mean next 4 bars |
|---|---|---|---|
| UNI | 116 | 68.1% | +0.70% |
| FIL | 156 | 64.7% | +1.20% |
| RENDER | 130 | 64.6% | +0.90% |
| AR | 184 | 62.0% | +0.66% |
| ARB | 144 | 61.1% | +0.26% |
| TAO | 124 | 60.5% | +0.24% |
| OP | 138 | 60.1% | +0.24% |
| FET | 135 | 60.0% | +0.62% |
| STRK | 258 | 59.3% | +0.26% |
| PENDLE | 112 | 58.0% | +0.49% |
| THETA | 120 | 58.3% | +0.23% |
| IMX | 125 | 57.6% | +0.34% |
| PEPE | 200 | 57.5% | +0.36% |
| INJ | 135 | 57.0% | +0.16% |
| AXS | 147 | 55.8% | +0.33% |
| SAND | 134 | 54.5% | +0.34% |
| POLYX | 132 | 50.0% | +0.23% |

Below n=100 (do not use as a rate): LINK 68.4% (n=79), SOL 71.1% (n=38),
QNT 65.6% (n=93), AAVE 65.1% (n=86), ETH 88.0% (n=25), BNB 80.0% (n=15),
BTC 100% (n=5). **The majors almost never print a 4-bar −5% move on 15m —
this is an altcoin signal in practice.**

Second-best rule, broadest per-coin support: **1h, single bar ≤ −2% → long
1 bar.** n=12,621; next-bar up 55.93% vs 47.64% base (z=18.6); mean +0.13%,
median +0.22%, t(mean)=7.1. Every one of the 24 coins is above base
(range 52.7% INJ → 62.5% BNB, 62.0% BTC on n=71). Split H1 58.25% / H2 52.84%
— both above base, but weaker in H2.

## Test 2 — Volatility clustering (REAL, directionless)

| TF | Signal | n | P(next \|ret\| > median) vs 50% | Mean next \|ret\| vs base | Split H1 / H2 |
|---|---|---|---|---|---|
| 15m | top-decile \|ret\| bar | 192,404 | **65.75%** | **0.56% vs 0.35% (1.6×)** | 67.98% / 63.62% |
| 15m | bottom-decile \|ret\| bar | 220,902 | 46.33% | 0.30% vs 0.35% (0.86×) | 49.06% / 44.28% |
| 1h | top-decile \|ret\| bar | 48,472 | **64.03%** | **1.05% vs 0.69% (1.5×)** | 66.15% / 61.98% |
| 1h | bottom-decile \|ret\| bar | 48,523 | 45.49% | 0.59% vs 0.69% (0.86×) | 49.10% / 42.27% |

Same result against the trailing-30d median (67.50% / 65.67%). This is the
largest and most stable effect in the whole area: **big bars are followed by
big bars, calm bars by calm bars**, on both timeframes and in both halves.
It predicts magnitude only, not direction — a volatility/sizing edge, not a
directional trade. The bottom-decile calming effect is much weaker (46% vs
50%) and fades in H2.

## Test 3 — Volume spike (magnitude yes, direction no)

Spike = volume ≥ 90th percentile of trailing 30-day volumes.

| TF | n | Trade WITH spike dir., next 1 bar | Trade AGAINST, next 1 bar | WITH next 4 bars | AGAINST next 4 bars | Mean next \|ret\| vs base | WITH split H1 / H2 |
|---|---|---|---|---|---|---|---|
| 15m | 197,070 | 44.26% | 48.72% | 44.96% | 49.77% | **0.60% vs 0.35% (1.7×)** | 45.29% / 43.22% |
| 1h | 50,339 | 45.41% | 50.75% | 46.85% | 50.28% | **1.13% vs 0.69% (1.6×)** | 44.95% / 45.88% |

Split by spike direction (15m): after a spike-UP bar, P(next up) = 45.60%
vs base 46.05% — no continuation at all. After a spike-DOWN bar, P(next up)
= 50.10% vs base 46.05% (+4.1pp) — that is just the Test-1 downside bounce,
not a volume effect. On 1h the same pattern (spike-up 46.30% vs 47.64%;
spike-down 51.50% vs 47.64%). **Volume spikes predict a bigger next move,
not its direction; the slight "against" lean is fully explained by the
downside-reversion + volatility-clustering effects. No independent volume
directional edge.**

## Test 4 — Candle length vs volume (NO EDGE)

| TF | Group | n | WITH bar dir., next 1 bar | AGAINST, next 1 bar | Mean next 1 bar | Mean next \|ret\| |
|---|---|---|---|---|---|---|
| 15m | long-range, low-vol | 60,864 | 44.27% | 48.81% | +0.01% | 0.42% |
| 15m | short-range, high-vol | 81,330 | 38.43% | 41.08% | −0.00% | 0.24% |
| 15m | range-per-vol top quartile | 461,071 | 42.01% | 45.74% | −0.00% | 0.32% |
| 15m | range-per-vol bottom quartile | 461,079 | 41.35% | 45.01% | +0.00% | 0.39% |
| 1h | long-range, low-vol | 13,344 | 46.07% | 50.89% | +0.03% | 0.85% |
| 1h | short-range, high-vol | 18,217 | 42.68% | 45.59% | +0.00% | 0.49% |
| 1h | range-per-vol top quartile | 115,335 | 44.93% | 48.77% | −0.00% | 0.65% |
| 1h | range-per-vol bottom quartile | 115,339 | 44.36% | 48.04% | +0.00% | 0.76% |

Range-per-unit-volume quartiles are indistinguishable on direction (top vs
bottom quartile: with-rates 42.0% vs 41.4% on 15m, 44.9% vs 44.4% on 1h;
mean next return 0.00% in all four). Long-range/low-vol vs short-range/
high-vol differ only in next-bar *magnitude* (0.42% vs 0.24% on 15m) — that
is range persistence, i.e. Test 2 again, not a direction signal. The
"against > with" gap in every row is the base-rate asymmetry (P(down) >
P(up)) plus the downside bounce, not a range/volume interaction. (Oddity:
short-range/high-vol bars on 15m have ~20% exactly-zero next bars, vs 7%
overall — stale closes cluster in quiet regimes; it does not create a
directional edge.)

## Bottom line

**Yes, there is an edge in this area — but only on the downside, and only
gross of costs.**

1. **Best directional rule — 15m, 4-bar move ≤ −5%, long, hold 4 bars (1h):**
   n=2,831; next-4-bar up 60.6% vs 47.6% base (+13.0pp, z=13.9); mean
   +0.52%, median +0.57% per trade; split H1 60.6% / H2 60.5% (most stable
   signal found). Altcoins only in practice (BTC n=5, ETH n=25, BNB n=15);
   best n≥100 coins: UNI 68.1%, FIL 64.7%, RENDER 64.6%, AR 62.0%.
2. **Broadest rule — 1h, single bar ≤ −2%, long 1 bar:** n=12,621; next-bar
   up 55.9% vs 47.6% base (z=18.6); mean +0.13%, median +0.22%; all 24 coins
   above base (52.7%–62.5%); split H1 58.3% / H2 52.8%.
3. **Upside mean reversion does NOT pay:** after ≥ +2% / ≥ +5% moves the
   reversal hit rate beats base (51.9–53.2%), but the mean next return stays
   ≥ 0 (+0.05% after +2%), so shorting the spike loses on average —
   continuations are fatter than reversals.
4. **Volatility clustering is the strongest effect here, but directionless:**
   after a top-decile |return| bar, P(next |ret| > median) = 65.8% (15m) /
   64.0% (1h) vs 50%, mean next |ret| 1.6×/1.5× base, stable in both halves.
   Use for sizing/volatility targeting, not direction.
5. **Volume spikes: magnitude only** (next |ret| 1.7×/1.6× base), no
   independent directional edge; the "against" lean is the downside bounce.
6. **Range-per-unit-volume: no edge.** Top vs bottom quartile are identical
   on direction and mean return.

**Caveats:** all returns are gross — no fees, slippage, or spread were
modelled, so net tradability of the +0.13%/+0.52% gross means is unproven;
the 4-bar signals overlap/cluster in volatile periods, so effective
independent n is smaller than 2,831 and the z-scores are overstated;
per-coin rates with n < 100 (notably all three majors on the 15m 4-bar rule)
are not reportable. No edge was found for shorting upside spikes, for
trading with volume spikes, or for any range-per-volume rule.

## Files

- `worker2.py` — main script (all four tests, pooled + per-coin)
- `worker2_followup.py` — base rates with zeros, z-scores/t-stats, per-coin tables
- `worker2_results.json` — full pooled + per-coin numbers
- `worker2_followup.json` — follow-up numbers (z, t, medians, per-coin)
- `worker2_pooled.csv` — compact pooled summary
- `worker2_log.txt` — run log
