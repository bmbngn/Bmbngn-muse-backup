# Informed ML — 200 coins, 1000 days (M-INFORMED)

**Date:** 2026-11-28 · **Worker:** M-INFORMED · **Data:** Binance Vision klines only,
`~/workspace/gate-scanner/research/data/`, 200 coins, 2024-03-01–2026-11-27
(~21.55M bars). **Read first:** `blank-slate-ml.md` / `.json` (same dataset,
verdict null, one real but untradable fact: 15m mean reversion, LightGBM 0.554,
REV1 0.533, loses net of fees at a 1-bar hold), `informed-ml-100coin-2026-11-28.md`
(100-coin informed ML — hypotheses/methods only), and the validation-harness skill.

## Verdict (read this first)

**0 of 5 hypotheses survived. Nothing here changes any live behaviour.**

| # | Hypothesis | Verdict |
|---|---|---|
| H1 | 15m mean reversion pays at longer holds (4-bar / 24h), incl. top-decile only | **FAILED** — signal decays with hold; every 1-bar and 4-bar variant nets −0.07 to −0.14%/trade; the 24h hold's small positive net is drift at chance AUC |
| H2 | Crash bounce, later-legs rule (S1) survives on 200 coins with a purged split | **FAILED** — kill confirmed at 3x the data; the discovery edge was two crash days |
| H3 | 15m effect replicates per-coin / is not a tick-grid artefact | **FAILED as an edge** — not a BTTC artefact (strict clean refit 0.549), but concentrated in stale/tick coins (broad clean refit 0.534); no coin beats the majority base by a tradeable margin |
| H4 | Some regime (BTC high-vol / trending) clears the bar | **FAILED** — high-vol/ranging rank slightly better, but net is negative in every regime |
| H5 | Top pattern flags + ML lift a timeframe above the bar | **FAILED** — lift ≤ +0.007 AUC, net still ≈ −0.14%/trade |

## Method

**Same harness as blank-slate, same code.** Loader/features/fits reused from
`blank_slate_ml.py` (10 price/volume features, closed bars only; seed 42).
Splits chronological only, per coin: **A** = train first 60% / test last 40%;
**B** = train first 40% / test 40–70% (verification). Purge + embargo:
train ends (horizon + 48h) bars before test starts (193 bars at 15m).
Bar: pooled purged AUC > 0.53 on **both** splits **and** mean net/trade > 0,
n ≥ 100. Fees 0.15% round-trip per trade. DSR per the harness skill
(midnight-UTC grid, ±1 held 24h, equal weight, net 0.15%/day).

**H1/H4/H5 note on labels:** each hold horizon gets its own label
(`yH = sign(fwdH)`). An early version of this script reused the y1 label for
all holds (which made hold-4/96 AUCs identical to hold-1); the bug was caught
from the log, fixed, and the run repeated — all numbers below use
horizon-specific labels. AUCs reproduced identically across the repeated runs
(e.g. LGBM split-A y1 0.5537 in every run), so the results are deterministic
given seed 42. Runtime of the final run: 1,003 s.

**H2 rule (A1's S1, verbatim):** 4h single-bar drop ≤ −10%
(`close[t]/close[t−1]−1`), later-legs = ≥1 prior signal from any coin in the
prior 16h (strictly earlier timestamps), hold 4 bars, 1% sizing, no cap, fill
at close, zero slippage. Calendar split: discovery ≤ 2025-06-30,
verification ≥ 2025-07-01. Secondary pre-stated cells: 4h ≥15% w1,
1h ≥15% w1, 12h ≥10% w1.

**H3 artefact rules (pre-stated):** broad = distinct closes < 1,000 **or**
>10% zero 15m returns; strict = distinct closes < 1,000 only (the BTTC-style
tick grid).

**H4 regimes (BTC only, thresholds from the train portion):** 30d BTC vol =
2880-bar rolling std of BTC 15m log returns (train median 0.00253);
trending = |BTC 30d log return| > 10%, else ranging. Both series use closes
≤ bar *i* only.

**H5 pattern flags (pre-picked from `patterns/results_15m.json` by 15m
up_1bar excess, ties-excluded in that census):** A05 Black Marubozu, A04 White
Marubozu, A20 Falling Window, S02 Bearish Belt Hold, C27 Two Black Gapping
Candles, C31 Long Black Line, B18 Bullish Belt Hold, B08 Dragonfly Doji,
C05 Three Stars in the South, C22 Downside Gap Three Methods. Flags computed
with the pattern workers' own `detect` code (phase9 `worker_15m.detect` +
`worker_pt1.detect40`) on closed bar *i* only — same timing as the base
features, no lookahead.

## H1 — 15m mean reversion at longer holds: FAILED

Holding longer dilutes the signal; it does not rescue it. AUC falls
monotonically with hold on both splits, and the 1-bar/4-bar economics stay
negative everywhere, including the top confidence decile.

### Pooled, split A (test n ≈ 6.40M rows) / split B (n ≈ 4.80M)

| Model | Hold | AUC A | AUC B | Hit A / base | Mean net %/trade A | Mean net %/trade B |
|---|---|---|---|---|---|---|
| LightGBM | 1 bar | 0.554 | 0.538 | 0.567 / 0.568 | −0.141 | −0.142 |
| LightGBM | 4 bars (1h) | 0.541 | 0.529 | 0.547 / 0.545 | −0.132 | −0.137 |
| LightGBM | 96 bars (24h) | 0.512 | 0.501 | 0.542 / 0.547 | **+0.045** | **+0.012** |
| LogReg | 1 bar | 0.536 | 0.529 | 0.567 / 0.568 | −0.141 | −0.144 |
| LogReg | 4 bars | 0.533 | 0.524 | 0.546 / 0.545 | −0.132 | −0.138 |
| LogReg | 96 bars | 0.516 | 0.502 | 0.544 / 0.547 | +0.060 | +0.020 |
| REV1 rule | 1 bar | 0.533 | 0.530 | 0.539 / 0.568 | −0.134 | −0.136 |
| REV1 rule | 4 bars | 0.524 | 0.522 | 0.527 / 0.545 | −0.128 | −0.132 |
| REV1 rule | 96 bars | 0.507 | 0.505 | 0.510 / 0.547 | −0.115 | −0.121 |

Top-confidence-decile only (LightGBM, split A / B): 1-bar hit 0.677/0.621,
net −0.094%/−0.111%; 4-bar hit 0.625/0.584, net −0.075%/−0.096%;
24h hit 0.568/0.527, net +0.070%/+0.019% (AUC 0.529/0.516 — below the bar
on B). The confidence filter helps the hit rate at every hold, exactly as in
blank-slate, and still loses money at 1-bar and 4-bar holds.

**The 24h-hold positive net is drift, not direction skill.** At the 96-bar
hold the LightGBM hit rate (0.542) is *below* the majority base (0.547) and
the AUC is 0.512/0.501 — chance. The +0.045%/+0.012% comes from return
magnitude asymmetry (up-days run larger than down-days in the test window),
not from ranking up vs down. The clean daily test confirms it:

**DSR — 24h-hold LightGBM, split A, midnight-UTC grid (399 days, median
169 coins/day):** net mean +0.108%/day, net Sharpe 0.756 annualised, net
total +33.0% — but **DSR at 50 trials 0.071, at 200 trials 0.025**
(P(false positive) 92.9% / 97.5%). Fails, same as blank-slate's 1h DSR.
Gross Sharpe looks tradeable; fees plus multiple-testing correction kill it.

## H2 — Crash bounce, later-legs: FAILED (kill confirmed at 3x the data)

4h ≥10% w1, later-legs (≥1 prior in 16h), hold 4 bars, net of 0.15%.
Base rate for reference: P(up next 4 bars) over all 4h bars ≈ 47.6%
(A1's figure on the 100-coin universe).

| Window | Bucket | n | P(up next 4) | Mean net %/trade |
|---|---|---|---|---|
| Discovery ≤2025-06-30 | all | 1,222 | 0.742 | +6.95 |
| Discovery | first legs (0 prior) | 488 | 0.646 | +1.72 |
| Discovery | 1–5 prior | 451 | 0.707 | +7.09 |
| Discovery | **6+ prior** | **283** | **0.965** | **+15.75** |
| Discovery | later (≥1 prior) | 734 | 0.807 | +10.43 |
| **Verification ≥2025-07-01** | **all** | **857** | **0.524** | **+0.19** |
| Verification | first legs | 275 | 0.440 | −1.41 |
| Verification | 1–5 prior | 561 | 0.563 | +0.95 |
| Verification | **6+ prior** | **21** | **0.571** | **+0.69** |
| Verification | later (≥1 prior) | 582 | 0.564 | +0.94 |
| Full window | later (≥1 prior) | 1,316 | 0.699 | +6.23 |

**Trade sim, later-legs only, 1% sizing, no cap, from $10, zero slippage:**
discovery $18.91 (694 trades) → verification **$10.90** (526 trades);
full window $20.61 (1,220 trades). The verification leg earns +9% over
~17 months before slippage — the rule as stated does not survive.

**Why the discovery number was a mirage — the 6+ bucket is two days.**
Recomputed by date: the 304 six-or-more-prior events in the full window fall
on 17 distinct dates, and the discovery 283 are dominated by **2025-02-03
(133 events) and 2024-03-05 (110 events)**, plus 2024-12-10 (28). Two
market-wide crash days — not a repeatable "later legs" mechanism. In the
verification window there are only 21 such events in 17 months, at 57.1%.
The prior held-out test on fresh coins killed the rule; this 200-coin
calendar split kills it again, and now we know the mechanism: the rule's
in-sample edge lived on two dates.

**One pocket that did *not* collapse (secondary cell, follow-up candidate,
not a survival claim): 4h ≥15% w1, later-legs** — verification P(up) 0.788,
mean net **+5.34%** (n = 193), vs first legs 0.423 / −2.77% (n = 123);
discovery later-legs was 0.952 / +14.93% (n = 42, small). The deeper-drop
cell holds up better than the ≥10% cell, and the later-vs-first gap survives
in verification — but n = 193 clustered events is not a held-out proof, and
it was a secondary cell. It needs its own genuinely held-out test before
any sizing above paper. The other secondary cells faded too: 1h ≥15% w1
later-legs verification 0.665 / +2.27% (n = 167); 12h ≥10% w1 later-legs
verification 0.566 / +1.43% (n = 686).

## H3 — Per-coin heterogeneity / tick-grid artefact: FAILED as an edge

**The pooled 15m effect is NOT a BTTC artefact — but it lives in the stale
coins.** Strict tick-grid set (distinct closes < 1,000): only **BTTC (183)
and NEXO**. Clean refit excluding just those two, split A: LightGBM AUC
**0.549** (n = 6,318,986), LogReg 0.533 — the effect survives. Broad set
(distinct < 1,000 **or** >10% zero 15m returns): **57 coins** — including
TRX (14.5% zero returns), AR, PEPE, SHIB, THETA, RUNE. Clean refit
excluding all 57, split A: LightGBM **0.534**, LogReg 0.528; masked split-B
scoring on non-broad coins: LightGBM 0.528. So the 15m mean reversion is
real on the clean universe too, but materially weaker once the low-price /
stale-quote coins are out — and it still loses −0.14%/trade at a 1-bar hold
in every variant.

**Per-coin split-B replication (per-coin LogReg, 15m y1; blank-slate top 24
+ BTC/ETH/BNB/ASTER/GTC/BTTC):** 23 of 27 selected coins keep AUC > 0.53 on
split B — the weak pooled effect is widespread. But hit rate vs the majority
base is the honest test, and almost nobody passes it:

| Coin | AUC A | AUC B | Hit B | Base B | Hit − base |
|---|---|---|---|---|---|
| BTTC | 0.876 | 0.795 | 0.769 | 0.780 | −1.1pp |
| GTC | 0.622 | 0.587 | 0.666 | 0.667 | −0.1pp |
| ASTER | 0.566 | 0.574 | 0.636 | 0.633 | +0.3pp |
| NEXO | 0.590 | 0.572 | 0.579 | 0.570 | +0.9pp |
| BANK | 0.600 | 0.562 | 0.610 | 0.610 | 0.0pp |
| DODO | 0.563 | 0.564 | 0.630 | 0.636 | −0.7pp |
| **ETH** | 0.544 | 0.543 | 0.533 | 0.507 | **+2.5pp** |
| **BTC** | 0.539 | 0.539 | 0.527 | 0.502 | **+2.5pp** |
| AMP | 0.577 | 0.550 | 0.543 | 0.536 | +0.7pp |
| PEPE | 0.559 | 0.547 | 0.566 | 0.566 | 0.0pp |

BTTC/GTC replicate their sky-high AUCs on split B (0.795/0.587) and still
never beat always-predicting-down — tick-grid artefacts, confirmed twice.
The largest genuine hit-rate excesses are ETH and BTC at +2.5pp with
AUC ≈ 0.54 — a real but tiny ranking edge that at a 1-bar hold is worth
far less than the 0.15% fee (pooled net −0.14%/trade). No coin replicates
with a tradeable edge. Full per-coin table (all 200 coins, distinct closes,
zero-return share, first/last bar) is in `informed-ml.json`
(`per_coin_stats_15m`); split-A per-coin AUCs are in `blank-slate-ml.json`.

## H4 — Regimes: FAILED

15m LightGBM, y1 AUC / mean net % per trade, split A / split B. No regime
clears the bar with net > 0.

| Regime | AUC A | AUC B | Net 1-bar A / B | Net 4-bar A / B | Net 24h A / B |
|---|---|---|---|---|---|
| High BTC vol | 0.559 | 0.545 | −0.138 / −0.138 | −0.127 / −0.125 | +0.029 / −0.038 |
| Low BTC vol | 0.552 | 0.536 | −0.142 / −0.144 | −0.133 / −0.141 | +0.051 / +0.029 |
| BTC trending | 0.551 | 0.538 | −0.140 / −0.140 | −0.127 / −0.128 | +0.047 / +0.116 |
| BTC ranging | 0.555 | 0.538 | −0.142 / −0.143 | −0.135 / −0.141 | +0.043 / −0.039 |
| Trend up | 0.550 | 0.534 | −0.145 / −0.140 | −0.148 / −0.125 | −0.358 / +0.053 |
| Trend down | 0.553 | 0.542 | −0.137 / −0.141 | −0.116 / −0.131 | +0.264 / +0.181 |

The ranking edge is marginally stronger in high-vol (REV1 rule: 0.540
high-vol vs 0.530 low-vol, split A) and ranging regimes, but the difference
is ~0.01 AUC and every 1-bar/4-bar net is −0.12 to −0.15%. The 24h-hold
nets in BTC-downtrend regimes (+0.26%/+0.18%) are the same drift artefact
as H1 (overall 24h AUC is chance) and are not a regime edge — no 24h AUC
was computed per regime, so do not quote them as signal.

## H5 — Pattern + ML: FAILED

Adding the 10 top pattern flags to the 10 base features:

| Model | Split | AUC y1 base → pattern | AUC y4 base → pattern | Net 1-bar % pattern |
|---|---|---|---|---|
| LogReg | A | 0.536 → 0.543 (+0.007) | 0.533 → 0.536 | −0.142 |
| LogReg | B | 0.529 → 0.533 (+0.004) | 0.524 → 0.527 | −0.144 |
| LightGBM | A | 0.554 → 0.556 (+0.002) | 0.541 → 0.541 | −0.142 |
| LightGBM | B | 0.538 → 0.540 (+0.002) | 0.529 → 0.529 | −0.142 |

Lift is below the pre-stated +0.01 bar for both model families on both
splits, and net/trade is unchanged. The patterns are the REV1 signal
repackaged: a Black Marubozu *is* a big down bar. Single-flag check
(split A test, ties included — the honest basis, since a trade cannot
exclude zero-return bars): A05 Black Marubozu fires 400,519 times,
P(up next bar) 0.455 vs base 0.432 (+2.3pp, vs +7.6pp ties-excluded in the
pattern census); A04 White Marubozu 0.325 vs 0.432 (−10.7pp); B08 Dragonfly
Doji 0.326; C31 Long Black Line 0.487 (n = 781,552); C05 Three Stars in the
South 0.530 but n = 1,792 in test. The census excesses shrink by roughly
two-thirds once ties are counted, because pattern bars are followed by fewer
exactly-zero bars. C05/C22/S02 add nothing beyond ret1.

## Caveats (read before quoting any number)

1. **Effective n is days, not rows.** Test spans ≈ 400 days; rows overlap in
   calendar time and coins correlate. Split-B replication is the honest check.
2. **Per-coin splits are proportional, not calendar-aligned** (each coin's
   test window is its own last 40% / 40–70%); the H2 calendar split is
   calendar-aligned and is the stronger design.
3. **H1/H4/H5 "net" at 4-bar and 96-bar holds** is mean per-signal net
   (overlapping holds), not a portfolio return; the DSR is the clean
   portfolio test and it fails.
4. **H2 trade sim assumes zero slippage** across up to ~100 simultaneous
   crash positions on the big days — the least realistic assumption, and it
   flatters the discovery leg most.
5. **H2 verification window (Jul 2025–Nov 2026) contains fewer market-wide
   crashes** than discovery; the fade could partly be crash-regime scarcity
   rather than pure decay — but the rule cannot be traded on crashes that do
   not happen, and first legs went *below* base in verification (44.0%).
6. **The 4h ≥15% pocket (H2)** is a secondary cell with n = 193 clustered
   verification events; it is a follow-up candidate, not a surviving rule.
7. **H4 trend_down 24h nets** are reported for completeness; no per-regime
   24h AUC was computed and the pooled 24h AUC is chance — do not use them
   as evidence of a regime edge.
8. **Pattern single-flag hit rates here (ties included) are not directly
   comparable to the pattern census rates (ties excluded)** — see H5.

## Files

- `informed-ml.json` — full results: H1 per-split/model/hold (AUC, hit,
  base, net, top-decile), H1 DSR, H2 bucket tables + trade sims for all four
  cells, H3 artefact lists + clean refits + per-coin split-B table +
  per-coin 15m stats for all 200 coins, H4 per-regime tables, H5
  pattern+ML vs base + single-pattern flags, verdicts, cluster note.
- `informed-ml.md` — this report.
- `informed_ml.py` — the run (seed 42; gate-venv Python).

## Bottom line for the book

Five informed ideas, five failures — and the failures are informative, not
empty. Longer holds do not rescue 15m mean reversion, they dilute it
(AUC 0.55 → 0.51 at 24h). The later-legs crash bounce, the strongest
informed finding on 100 coins, dies on 200 coins because its entire edge
was two crash days (3 Feb 2025, 5 Mar 2024). The 15m effect is not a
BTTC artefact, but it is concentrated in stale low-price coins and no
single coin converts it into a hit-rate edge. No BTC regime and no candle
pattern lifts anything above the bar. The one thread left hanging is the
4h ≥15% later-legs pocket (verification +5.34%/trade, n = 193) — the only
cell in this whole run whose verification leg still looks alive.
