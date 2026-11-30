# Informed ML — 200 FULL-COVERAGE coins, 1000 days (M-INFORMED full-window)

**Date:** 2026-11-28 · **Worker:** M-INFORMED full-window · **Data:** Binance Vision klines only,
200 full-coverage coins, 2024-03-03–2026-11-27. Universe: 124 old-coverage coins
from `~/workspace/gate-scanner/research/data/` + 76 new full-window coins from
`book-200coin-fullwindow/data/` (selection `fullwindow-76.json`). **No other coin used.**
**Read first:** `blank-slate-ml.md` / `.json` (same dataset, verdict null, one real but
untradable fact: 15m mean reversion, LightGBM 0.562, REV1 0.540, loses net of fees
at a 1-bar hold), the book's `informed-ml.md` (mixed-coverage 200, 0/5 survived),
and the validation-harness skill.

## Verdict (read this first)

**0 of 5 hypotheses survived. The follow-up candidate FAILS outright — no
held-out test needed. Nothing here changes any live behaviour.**

| # | Hypothesis | Verdict |
|---|---|---|
| H1 | 15m mean reversion pays at longer holds (4-bar / 24h), incl. top-decile only | **FAILED** — signal decays with hold; every 1-bar and 4-bar variant nets −0.06 to −0.14%/trade; the 24h hold's small positive net is drift at chance AUC |
| H2 | Crash bounce, later-legs rule (S1) survives on full-window coins | **FAILED** — kill confirmed harder: discovery sim $24.65 → verification $10.88; the 6+ bucket is two crash days again |
| H2 candidate | **4h ≥15% later legs** (book's one follow-up candidate: verification 0.788 / +5.34%, n=193) | **FAILED OUTRIGHT** — verification later-legs 0.468 / **−3.09%** (n=62); first legs beat later legs (0.708 / +4.08%). No held-out test needed: it fails on this data, now. |
| H3 | 15m effect replicates per-coin / is not a tick-grid artefact | **FAILED as an edge** — not a BTTC artefact (strict clean refit 0.557), but concentrated in stale/tick coins (broad clean refit 0.537); no coin beats the majority base by a tradeable margin |
| H4 | Some regime (BTC high-vol / trending) clears the bar | **FAILED** — the ranking edge exists in *every* regime at ~0.54–0.56, no regime is special, and net is negative in every regime at 1-bar/4-bar holds |
| H5 | Top pattern flags + ML lift a timeframe above the bar | **FAILED** — lift ≤ +0.008 AUC, net still ≈ −0.14%/trade |

## Method

**Same harness as blank-slate, same code.** Loader/features/fits reused from
the full-window `blank_slate_ml.py` (10 price/volume features, closed bars only;
seed 42). Splits chronological only, per coin: **A** = train first 60% / test last 40%;
**B** = train first 40% / test 40–70% (verification). Purge + embargo:
train ends (horizon + 48h) bars before test starts (193 bars at 15m).
Bar: pooled purged AUC > 0.53 on **both** splits **and** mean net/trade > 0,
n ≥ 100. Fees 0.15% round-trip per trade. DSR per the harness skill
(midnight-UTC grid, ±1 held 24h, equal weight, net 0.15%/day).

**H1/H4/H5 note on labels:** each hold horizon gets its own label
(`yH = sign(fwdH)`).

**H2 rule (A1's S1, verbatim):** 4h single-bar drop ≤ −10%
(`close[t]/close[t−1]−1`), later-legs = ≥1 prior signal from any coin in the
prior 16h (strictly earlier timestamps), hold 4 bars, 1% sizing, no cap, fill
at close, zero slippage. Calendar split: discovery ≤ 2025-06-30,
verification ≥ 2025-07-01. Secondary pre-stated cells: 4h ≥15% w1 (the
follow-up candidate), 1h ≥15% w1, 12h ≥10% w1.

**H3 artefact rules (pre-stated):** broad = distinct closes < 1,000 **or**
>10% zero 15m returns (80 coins on this universe); strict = distinct closes
< 1,000 only (BTTC, NEXO).

**H4 regimes (BTC only, thresholds from the train portion):** 30d BTC vol =
2880-bar rolling std of BTC 15m log returns (train median 0.00252);
trending = |BTC 30d log return| > 10%, else ranging. Both series use closes
≤ bar *i* only.

**H5 pattern flags (pre-picked from the book's `patterns/results_15m.json` by 15m
up_1bar excess — NOT re-picked on this data):** A05 Black Marubozu, A04 White
Marubozu, A20 Falling Window, S02 Bearish Belt Hold, C27 Two Black Gapping
Candles, C31 Long Black Line, B18 Bullish Belt Hold, B08 Dragonfly Doji,
C05 Three Stars in the South, C22 Downside Gap Three Methods. Flags computed
with the pattern workers' own `detect` code (phase9 `worker_15m.detect` +
`worker_pt1.detect40`) on closed bar *i* only — same timing as the base
features, no lookahead.

**Run notes:** the first run died silently (no traceback, process gone) during
the H3 clean refit — memory: stage-1 store + H5 second-pass arrays + refit
arrays all resident on a ~6 GB shared cell. The second run died the same way
during the H5 fits. Fixed by freeing arrays that are never read again
(`teA_pat`/`teB_pat` after stage 1; store X arrays after the H1 base fits —
H4's REV1 score already lives in `predA["REV1_score"]`) and adding checkpoint
saves after H1, H5, H3 and H4. The final run finished in 1,203 s and
reproduced the first two runs' H1/H5 numbers exactly (e.g. LGBM split-A y1
0.5617043716917824 in every run), so the results are deterministic given
seed 42. Nothing about the method or the hypotheses changed — only memory
management and checkpointing.

## H1 — 15m mean reversion at longer holds: FAILED

Holding longer dilutes the signal; it does not rescue it. AUC falls
monotonically with hold on both splits, and the 1-bar/4-bar economics stay
negative everywhere, including the top confidence decile.

### Pooled, split A (test n ≈ 7.68M rows) / split B (n ≈ 5.76M)

| Model | Hold | AUC A | AUC B | Hit A / base | Mean net %/trade A | Mean net %/trade B |
|---|---|---|---|---|---|---|
| LightGBM | 1 bar | 0.562 | 0.539 | 0.579 / 0.581 | −0.140 | −0.143 |
| LightGBM | 4 bars (1h) | 0.546 | 0.528 | 0.553 / 0.552 | −0.129 | −0.137 |
| LightGBM | 96 bars (24h) | 0.515 | 0.501 | 0.545 / 0.551 | **+0.078** | **+0.009** |
| LogReg | 1 bar | 0.541 | 0.530 | 0.578 / 0.581 | −0.140 | −0.145 |
| LogReg | 4 bars | 0.537 | 0.524 | 0.552 / 0.552 | −0.132 | −0.139 |
| LogReg | 96 bars | 0.516 | 0.498 | 0.547 / 0.551 | +0.078 | −0.003 |
| REV1 rule | 1 bar | 0.540 | 0.533 | 0.549 / 0.581 | −0.129 | −0.135 |
| REV1 rule | 4 bars | 0.530 | 0.523 | 0.534 / 0.552 | −0.123 | −0.131 |
| REV1 rule | 96 bars | 0.509 | 0.505 | 0.513 / 0.551 | −0.101 | −0.119 |

Top-confidence-decile only (LightGBM, split A / B): 1-bar hit 0.702/0.621,
net −0.083%/−0.109%; 4-bar hit 0.642/0.584, net −0.059%/−0.089%;
24h hit 0.576/0.524, net +0.162%/+0.088% (AUC 0.528/0.516 — below the bar
on B). The confidence filter helps the hit rate at every hold, exactly as in
blank-slate, and still loses money at 1-bar and 4-bar holds.

**The 24h-hold positive net is drift, not direction skill.** At the 96-bar
hold the LightGBM hit rate (0.545) is *below* the majority base (0.551) and
the AUC is 0.515/0.501 — chance. The +0.078%/+0.009% comes from return
magnitude asymmetry (up-days run larger than down-days in the test window),
not from ranking up vs down. The clean daily test confirms it:

**DSR — 24h-hold LightGBM, split A, midnight-UTC grid (398 days, median
200 coins/day):** net mean +0.124%/day, net Sharpe 0.915 annualised, net
total +43.5% — but **DSR at 50 trials 0.097, at 200 trials 0.037**
(P(false positive) 90.4% / 96.3%). Fails, same as blank-slate's 1h DSR.
Gross Sharpe looks tradeable; fees plus multiple-testing correction kill it.

## H2 — Crash bounce, later-legs: FAILED (kill confirmed harder)

4h ≥10% w1, later-legs (≥1 prior in 16h), hold 4 bars, net of 0.15%.

| Window | Bucket | n | P(up next 4) | Mean net %/trade |
|---|---|---|---|---|
| Discovery ≤2025-06-30 | all | 1,675 | 0.761 | +6.65 |
| Discovery | first legs (0 prior) | 598 | 0.570 | +0.27 |
| Discovery | 1–5 prior | 670 | 0.794 | +7.30 |
| Discovery | **6+ prior** | **407** | **0.985** | **+14.97** |
| Discovery | later (≥1 prior) | 1,077 | 0.866 | +10.20 |
| **Verification ≥2025-07-01** | **all** | **790** | **0.548** | **+1.00** |
| Verification | first legs | 235 | 0.426 | +0.12 |
| Verification | 1–5 prior | 519 | 0.607 | +1.56 |
| Verification | **6+ prior** | **36** | **0.500** | **−1.36** |
| Verification | later (≥1 prior) | 555 | 0.600 | +1.37 |
| Full window | later (≥1 prior) | 1,632 | 0.776 | +7.20 |

**Trade sim, later-legs only, 1% sizing, no cap, from $10, zero slippage:**
discovery **$24.65** (1,036 trades) → verification **$10.88** (512 trades);
full window $26.82 (1,548 trades). The verification leg earns +8.8% over
~17 months before slippage — the rule as stated does not survive. The
discovery leg is even bigger than the book's ($18.91) and the verification
leg is the same ($10.90): full coverage made the mirage brighter and the
kill identical.

**Why the discovery number was a mirage — the 6+ bucket is two days,
again, worse.** The 443 six-or-more-prior events in the full window fall
on 23 distinct dates, and the discovery 407 are dominated by **2025-02-03
(179 events) and 2024-03-05 (173 events)**, plus 2024-12-10 (43). **86% of
the discovery 6+ bucket is two market-wide crash days** — not a repeatable
"later legs" mechanism. In the verification window there are only 36 such
events in 17 months, at 50.0% — a coin flip. The prior held-out test on
fresh coins killed the rule; this full-window calendar split kills it again,
and now we know the mechanism twice over: the rule's in-sample edge lived
on two dates.

### The follow-up candidate FAILS OUTRIGHT: 4h ≥15% w1, later-legs

The book's one surviving pocket — verification P(up) 0.788, mean net
**+5.34%** (n = 193) — does **not** survive on full-window coins only:

| Window | Bucket | n | P(up next 4) | Mean net %/trade |
|---|---|---|---|---|
| Discovery ≤2025-06-30 | later (≥1 prior) | 152 | 0.987 | +18.40 |
| Discovery | first legs | 188 | 0.793 | +5.40 |
| **Verification ≥2025-07-01** | **later (≥1 prior)** | **62** | **0.468** | **−3.09** |
| **Verification** | **first legs** | **267** | **0.708** | **+4.08** |
| Full window | later (≥1 prior) | 214 | 0.836 | +12.18 |

The later-legs filter **reverses** in verification: later legs (0.468) do
*worse* than first legs (0.708) — the exact opposite of the book's pattern,
and the opposite of what the rule claims. The 6+ bucket has a single event
in verification. The candidate was *stronger* in discovery here than in the
book (0.987 / +18.40% vs 0.952 / +14.93%) and then fully reversed — the
signature of a clustered-events artefact, not a mechanism. **Verdict: FAILED
outright on full-window coins. It does not need a held-out test — it has
already failed on this data.** (For the record: the other secondary cells
faded too — 1h ≥15% w1 later-legs verification 0.491 / −1.01%, n = 53;
12h ≥10% w1 later-legs verification 0.609 / +2.61%, n = 624, but first legs
beat later legs there too, 0.667 / +4.25%, so the filter adds nothing.)

## H3 — Per-coin heterogeneity / tick-grid artefact: FAILED as an edge

**The pooled 15m effect is NOT a BTTC artefact — but it lives in the stale
coins.** Strict tick-grid set (distinct closes < 1,000): only **BTTC (183)
and NEXO (978)**. Clean refit excluding just those two, split A: LightGBM AUC
**0.557** (vs 0.562 all-coins), LogReg 0.539 — the effect survives. Broad set
(distinct < 1,000 **or** >10% zero 15m returns): **80 coins** — including
TRX, AR, PEPE, SHIB, THETA, RUNE. Clean refit excluding all 80, split A:
LightGBM **0.537**, LogReg 0.531; masked split-A scoring on non-broad coins
(model trained on all coins): LightGBM 0.540, split B 0.528. So the 15m mean
reversion is real on the clean universe too, but materially weaker once the
low-price / stale-quote coins are out — and it still loses −0.14%/trade at
a 1-bar hold in every variant.

**Per-coin split-B replication (per-coin LogReg, 15m y1; blank-slate top 24
+ BTC/ETH/BNB/GTC/BTTC):** 23 of 27 selected coins keep AUC > 0.53 on
split B — the weak pooled effect is widespread. But hit rate vs the majority
base is the honest test, and almost nobody passes it:

| Coin | AUC A | AUC B | Hit B | Base B | Hit − base |
|---|---|---|---|---|---|
| BTTC | 0.876 | 0.795 | 0.768 | 0.779 | −1.1pp |
| GTC | 0.621 | 0.586 | 0.666 | 0.667 | −0.1pp |
| NEXO | 0.590 | 0.572 | 0.579 | 0.570 | +0.9pp |
| RAD | 0.627 | 0.570 | 0.634 | 0.634 | −0.1pp |
| FTT | 0.577 | 0.557 | 0.540 | 0.515 | **+2.5pp** |
| **ETH** | 0.544 | 0.543 | 0.532 | 0.507 | **+2.5pp** |
| **BTC** | 0.539 | 0.539 | 0.527 | 0.502 | **+2.5pp** |
| TFUEL | 0.571 | 0.552 | 0.543 | 0.529 | +1.4pp |
| AMP | 0.577 | 0.550 | 0.544 | 0.536 | +0.8pp |
| BNB | 0.530 | 0.525 | 0.513 | 0.504 | +0.9pp |

BTTC/GTC replicate their sky-high AUCs on split B (0.795/0.586) and still
never beat the majority class — tick-grid artefacts, confirmed twice.
The largest genuine hit-rate excesses are BTC, ETH and FTT at +2.5pp with
AUC ≈ 0.54 — a real but tiny ranking edge that at a 1-bar hold is worth
far less than the 0.15% fee (pooled net −0.14%/trade). No coin replicates
with a tradeable edge. Full per-coin table (all 200 coins, distinct closes,
zero-return share, first/last bar) is in `informed-ml.json`
(`per_coin_stats_15m`); split-A per-coin AUCs are in `blank-slate-ml.json`.
(ASTER was dropped from this spot-check list — it is not in the
full-window universe.)

## H4 — Regimes: FAILED

15m LightGBM, y1 AUC / mean net % per trade, split A / split B. The ranking
edge exists in *every* regime — no regime is special — and net is negative
in every regime at 1-bar and 4-bar holds.

| Regime | AUC A | AUC B | Net 1-bar A / B | Net 4-bar A / B | Net 24h A / B |
|---|---|---|---|---|---|
| High BTC vol | 0.564 | 0.546 | −0.137 / −0.140 | −0.125 / −0.127 | +0.052 / −0.135 |
| Low BTC vol | 0.561 | 0.537 | −0.141 / −0.144 | −0.131 / −0.140 | +0.089 / +0.052 |
| BTC trending | 0.559 | 0.538 | −0.138 / −0.140 | −0.124 / −0.126 | +0.079 / +0.161 |
| BTC ranging | 0.564 | 0.539 | −0.141 / −0.144 | −0.133 / −0.142 | +0.076 / −0.060 |
| Trend up | 0.560 | 0.533 | −0.143 / −0.139 | −0.145 / −0.119 | −0.337 / +0.145 |
| Trend down | 0.559 | 0.543 | −0.136 / −0.141 | −0.115 / −0.136 | +0.271 / +0.183 |

The ranking edge is marginally stronger in high-vol (REV1 rule: 0.545
high-vol vs 0.538 low-vol, split A) and ranging regimes, but the difference
is ~0.01 AUC and every 1-bar/4-bar net is −0.12 to −0.15%. The 24h-hold
nets in BTC-downtrend regimes (+0.27%/+0.18%) are the same drift artefact
as H1 (overall 24h AUC is chance) and are not a regime edge — no 24h AUC
was computed per regime, so do not quote them as signal.

## H5 — Pattern + ML: FAILED

Adding the 10 top pattern flags to the 10 base features:

| Model | Split | AUC y1 base → pattern | AUC y4 base → pattern | Net 1-bar % pattern |
|---|---|---|---|---|
| LogReg | A | 0.541 → 0.549 (+0.008) | 0.537 → 0.540 | −0.140 |
| LogReg | B | 0.530 → 0.535 (+0.005) | 0.524 → 0.527 | −0.144 |
| LightGBM | A | 0.562 → 0.565 (+0.003) | 0.546 → 0.547 | −0.140 |
| LightGBM | B | 0.539 → 0.541 (+0.002) | 0.528 → 0.529 | −0.143 |

Lift is below the pre-stated +0.01 bar for both model families on both
splits, and net/trade is unchanged. The patterns are the REV1 signal
repackaged: a Black Marubozu *is* a big down bar. Single-flag check
(split A test, ties included — the honest basis, since a trade cannot
exclude zero-return bars; base P(up next bar) = 0.419): A05 Black Marubozu
fires 593,240 times, P(up next bar) 0.453 (+3.4pp); A04 White Marubozu
0.305 (−11.4pp — a white marubozu predicts *down* next bar, i.e. reversal);
B08 Dragonfly Doji 0.302; C31 Long Black Line 0.481 (n = 968,313);
C05 Three Stars in the South 0.525 but n = 1,817 in test; C22 Downside Gap
Three Methods 0.360. The census excesses shrink once ties are counted,
because pattern bars are followed by fewer exactly-zero bars. C05/C22/S02
add nothing beyond ret1.

## Comparison vs the book's mixed-coverage 200 (informed)

| | Book (mixed coverage) | Full-window (200 full-coverage) |
|---|---|---|
| H1 LGBM hold1/4/96 AUC A | 0.554 / 0.541 / 0.512 | 0.562 / 0.546 / 0.515 |
| H1 LGBM hold1/4/96 AUC B | 0.538 / 0.529 / 0.501 | 0.539 / 0.528 / 0.501 |
| H1 DSR net N=50 | 0.071 | 0.097 |
| H2 later-legs sim disc → ver | $18.91 → $10.90 | **$24.65 → $10.88** |
| H2 6+ bucket, discovery | 283 events, 2 dates | 407 events, **86% on 2 dates** |
| H2 6+ bucket, verification | 21 events, 0.571 | 36 events, 0.500 |
| **4h ≥15% later, verification** | **0.788 / +5.34% (n=193)** | **0.468 / −3.09% (n=62) — FAILS** |
| H3 strict clean refit LGBM | 0.549 | 0.557 |
| H3 broad clean refit LGBM | 0.534 | 0.537 |
| H3 per-coin B, AUC > 0.53 | 23/27 | 23/27 |
| H4 best regime AUC A / B | ~0.559 / 0.545 (high-vol) | 0.564 / 0.546 (high-vol) |
| H5 lift, LogReg / LGBM (A) | +0.007 / +0.002 | +0.008 / +0.003 |

**Does the null hold on full-window coins only? Yes — and the one open
thread the book left is now closed.** 0/5 hypotheses survived on the book's
data and 0/5 survive here; every number moved by ~0.01 AUC or less in the
same direction. The single most consequential difference is the candidate:
the book's 4h ≥15% later-legs pocket (verification +5.34%) was the only cell
in the whole informed run whose verification leg still looked alive — on
full-window coins it reverses sign (later legs *underperform* first legs in
verification). Full coverage did not rescue any hypothesis; it killed the
last one.

## Caveats (read before quoting any number)

1. **Effective n is days, not rows.** Test spans ≈ 398 days; rows overlap in
   calendar time and coins correlate. Split-B replication is the honest check.
2. **Per-coin splits are proportional, not calendar-aligned** (each coin's
   test window is its own last 40% / 40–70%); on this full-coverage universe
   every coin shares the same 2024-03-03 start, so the windows are in fact
   calendar-aligned here. The H2 calendar split is calendar-aligned and is
   the stronger design.
3. **H1/H4/H5 "net" at 4-bar and 96-bar holds** is mean per-signal net
   (overlapping holds), not a portfolio return; the DSR is the clean
   portfolio test and it fails.
4. **H2 trade sim assumes zero slippage** across up to ~180 simultaneous
   crash positions on the big days — the least realistic assumption, and it
   flatters the discovery leg most.
5. **H2 verification window (Jul 2025–Nov 2026) contains fewer market-wide
   crashes** than discovery; the fade could partly be crash-regime scarcity
   rather than pure decay — but the rule cannot be traded on crashes that do
   not happen, and first legs went *below* base in verification (42.6% at
   4h ≥10%).
6. **The 4h ≥15% verification cell (n = 62 later-legs)** is small — but the
   verdict does not rest on its size: the later-vs-first gap *reversed*
   (0.468 vs 0.708), and the 6+ mechanism has one event in verification.
   A small-n cell that reverses is a failure, not an inconclusive.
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
- `informed_ml.py` — the run (seed 42).
- `blank_slate_ml.py` — blank-slate run reused as the loader/feature library.
- `informed_ml.log`, `informed_ml2.log`, `informed_ml3.log` — run logs
  (runs 1–2 died silently from memory pressure; run 3 finished after the
  memory fix — see Method / Run notes).
- `venv/` — Python venv used (sklearn 1.9.1, LightGBM 4.7.0, XGBoost 3.4.1).

## Bottom line for the book

Five informed ideas, five failures — and the failures are informative, not
empty. Longer holds do not rescue 15m mean reversion, they dilute it
(AUC 0.56 → 0.51 at 24h). The later-legs crash bounce, the strongest
informed finding on 100 coins, dies harder on 200 full-coverage coins
because its entire edge was two crash days (3 Feb 2025, 5 Mar 2024) — and
this time we also learn the book's last open thread was a mirage too: the
4h ≥15% later-legs pocket, the only cell whose verification leg still
looked alive, reverses on full-window coins (0.468 vs first legs 0.708).
The 15m effect is not a BTTC artefact, but it is concentrated in stale
low-price coins and no single coin converts it into a hit-rate edge. No BTC
regime and no candle pattern lifts anything above the bar. There is no
thread left hanging from this run.
