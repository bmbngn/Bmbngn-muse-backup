# Exit fixes #2 (wider stops) and #3 (TP1 at 1.0R) — research test — 2026-11-27

**MEASUREMENT ONLY — no scanner changes, no trading.** Re-simulates the
200 sweep points and the live historical actionable setups with variant
SL/TP ladders, using the scanner's own exit logic. Harness rules apply:
chronological split-sample reported, n≥100 for claimed rates on the
200-point set, base rates stated, fees 0.15% round-trip before any
profitability claim, fixed definitions written before running.

## Direct answer

**Neither fix turns the ladder EV positive net of fees. Both fail.**

| fix | headline (200 pts, n=200) | ladder EV net | pass? |
|---|---|---|---|
| Wider stops — best variant W80 (per-coin 80%-survival) | stop survival 86.0% (vs 65.0% BASE) | **−0.013R** ± 0.050, 95% CI [−0.112, +0.085] | **FAIL** — closest to zero, still negative; split-sample sign flips (−0.040 / +0.048); and on live setups it is the *worst* variant (−0.369R) |
| TP1 at 1.0R | TP1 hit 33.0% (breakeven 50% before fees) | **−0.090R** ± 0.064, 95% CI [−0.215, +0.035] | **FAIL** — hit rate far below breakeven; EV barely better than BASE (−0.106R) |
| Combined (W80 × TP1 1.0R) | survival 86.0%, TP1 21.5% | **−0.014R** ± 0.048, 95% CI [−0.108, +0.080] | **FAIL** — no better than W80 alone |

BASE ladder (current v3/v10 stop, TP1 1.5R / TP2 2.5R / TP3-or-time-stop,
40/35/25): EV net **−0.106R** ± 0.068, mean blended P&L net −0.066%/trade.
Every variant's 95% CI straddles zero and every point estimate is
negative — on 200 random reads there is no exit variant here that
makes the ladder profitable net of fees.

## Fixed definitions (written before running)

- **Points:** the 200 sweep points (50 first50 seed 20261126 + 150
  sweep150 seed 20261127), BTC/ETH/BNB 1h Binance spot, Sep 2024–Nov
  2026. **These are majors-only random reads, NOT tier-passing
  setups: 0/200 pass Tier 1, direction-right 48.5%** — a coin flip
  with the scanner's levels attached. Everything below is the exit's
  behaviour on random direction, which is exactly the right
  population for isolating the exit (the entry contributes ~nothing).
- **Entry:** recorded scanner price/side at the point. **R0** = exact
  recorded stop distance |sl/price−1|×100 (the v10 vol-scaled stop
  after OB/round-number nudges; median 1.99%, mean 2.62%, p75 3.06%).
- **Exit logic:** `replay.evaluate()` exactly — SL checked first
  within a 1h candle (conservative tie rule), TP1 banks 40%, TP2 35%,
  TP3-or-time-stop 25%, 24h horizon, 1h touch checks.
- **Variants:** BASE = R0, TP1 1.5R, TP2 2.5R, TP3 as recorded.
  W80 = per-coin 80%-survival R (BTC 2.78 / ETH 4.25 / BNB 3.08),
  same multiples. W200 = R 2.0% flat. W250 = R 2.5% flat. T10 = R0,
  TP1 1.0R, TP2 2.5R. C_* = each wider-stop variant × TP1 1.0R.
  TP3: swing_high/swing_low levels kept as recorded (price levels,
  not R multiples); otherwise TP3 = max(exp_move_pct, 2.5R), i.e.
  `tp3_level()`'s p24h/tp2 branch.
- **Fees:** 0.15% round-trip subtracted from blended P&L % per trade.
  **Ladder EV (R, net)** = mean over trades of
  (blended_pnl_pct − 0.15)/R. Breakeven for a kR target alone is
  1/(1+k) before fees (1.0R → 50%, 1.5R → 40%, 2.5R → 28.6%).
- **Stop survival** = share of trades where the stop level is NEVER
  touched in the 24h window (test-4 definition: adverse excursion
  never reaches the stop). SL-before-any-TP (`sl_hit_first`) is
  reported alongside — the two differ on trades that bank TP1/TP2
  and then reverse into the stop.
- **Split-sample** = first 70% vs last 30% by timestamp (chronological).
- **Validation:** the BASE re-simulation reproduces the recorded
  outcomes exactly — **200/200 blended P&L within 0.0015pp** — before
  any variant number was trusted.
- **DSR note:** no Deflated Sharpe is computed here. The 200 points
  are overlapping random reads, not a daily purged-OOS strategy
  return series, so a Sharpe/DSR on them would be meaningless; the
  ladder EV net with its SE/CI is the judge, as the task specified.

## 80%-survival distances (test-4 method)

Momentum entry (1h close above prior-20 high / below prior-20 low),
adverse excursion over next 24 1h candles, distance at which 80% of
entries survive. Reproduction check first — BTC/ETH/BNB reproduce the
published test-4 values (2.78/4.25/3.08) to within 0.04pp, and
survival at 1/1.5/2/2.5% matches within 0.4pp, so the method is the
same one.

| coin | 80% dist | 90% dist | median excursion | n entries | survival 1/1.5/2/2.5% |
|---|---|---|---|---|---|
| BTC | **2.78%** (repro 2.79) | 3.81% | 1.31% | 1,830 | 39.4 / 55.2 / 66.8 / 75.9% |
| ETH | **4.25%** (repro 4.29) | 5.92% | 1.98% | 1,595 | 28.0 / 39.9 / 50.3 / 59.0% |
| BNB | **3.08%** (repro 3.08) | 4.30% | 1.43% | 1,931 | 36.5 / 52.1 / 63.8 / 73.0% |
| PEPE | **7.17%** | 9.86% | 3.59% | 1,473 | 15.0 / 22.7 / 30.3 / 37.2% |
| SOL | **4.64%** | 6.42% | 2.22% | 1,876 | 25.2 / 36.7 / 46.6 / 54.7% |
| LINK | **5.56%** | 7.45% | 2.66% | 1,813 | 20.7 / 31.8 / 40.8 / 48.4% |

Live-setup coins (same method, downloaded Binance spot 1h):
XRP 4.34% (n=1,797), NEAR 6.58% (n=2,069), UNI 6.32% (n=1,845),
INIT 8.57% (n=1,338), PYTH 6.82% (n=1,974), HYPE 5.71%
(**n=145, short history — Binance spot HYPE only since 2026-09-24**,
flagged, still above the n≥100 claim bar but only just).
ETH/SOL recomputed on the downloaded data: 4.30%/4.67% vs 4.29%/4.64%
above — the download matches the archive exactly (overlap check on
ETH/SOL: 19,584 shared bars, max |close diff| = 0.000000).

Note the scale: an 80%-survival stop on PEPE is 7.17% and on INIT
8.57% — at the scanner's 15/SL% leverage rule that is ~2x leverage
and a −1R loss of −7 to −9% of notional. Widening to 80% survival is
expensive in loss size, which is exactly what the live check shows.

## Test 1 — wider stops (200 points)

| variant | stop survival [95% CI] | TP1 hit [95% CI] | TP2 hit | win% net | mean PnL net | ladder EV net [95% CI] | split EV net 70/30 |
|---|---|---|---|---|---|---|---|
| BASE (v10 stop) | 65.0% [58.2, 71.3] | 18.0% [13.3, 23.9] | 8.5% | 41.0% | −0.066% | **−0.106R** [−0.239, +0.027] | −0.083 / −0.160 |
| W80 (2.78/4.25/3.08) | **86.0%** [80.5, 90.1] | 10.0% [6.6, 14.9] | 2.5% | 46.0% | −0.062% | **−0.013R** [−0.112, +0.085] | −0.040 / +0.048 |
| W200 (2.0% flat) | 63.0% [56.1, 69.4] | 22.5% [17.3, 28.8] | 12.0% | 42.0% | −0.069% | −0.034R [−0.180, +0.112] | −0.046 / −0.008 |
| W250 (2.5% flat) | 73.0% [66.5, 78.7] | 17.5% [12.9, 23.4] | 6.0% | 42.5% | −0.103% | −0.041R [−0.166, +0.084] | −0.054 / −0.010 |

Reading it:

- **W80 buys survival (+21pp) and the best EV (−0.013R vs −0.106R),
  but the mechanism is not more winners — it is fewer losers that
  become drifters.** First-event mix: BASE = SL 65 / TP1 36 /
  TIME_STOP 99; W80 = SL 27 / TP1 20 / **TIME_STOP 153**. The wider
  stop means 42 fewer trades ever touch the stop (70 → 28), and
  those trades mostly drift to the time stop (+54) rather than
  banking TP1 (TP1 hits fall 36 → 20), because TP1 is now
  1.5×2.78–4.25% = 4.2–6.4% away — rarely reached in 24h (TP1 hit
  falls 18% → 10%, TP2 8.5% → 2.5%). The 76.5% of trades that drift
  to the time stop close wherever the 24h close happens to be, which
  on random direction is ~breakeven in R terms — hence EV ≈ 0, not
  positive.
- **W80 overshoots its own target on this population:** 86% survival
  vs the 80% the distances were calibrated for, because the distances
  were calibrated on momentum-breakout entries (test 4), which are
  wilder than random reads. On the live tier-passing setups (below),
  W80 survival is only 50.0% — the calibration population matters.
- **Flat 2.0% ≈ the median v10 stop (1.99%)**, so W200 barely moves
  survival (63% vs 65%) — it is mostly a reshuffle, and its EV
  (−0.034R) is within noise of BASE. Flat 2.5% helps survival
  (+8pp) but TP2 halves (6.0%) and EV stays −0.041R.
- **Split-sample:** no variant is stable — W80's EV flips sign
  (−0.040 first 70% / +0.048 last 30%), and every other variant is
  negative in both halves. Nothing here is a robust positive.

Per-coin (BASE vs W80 vs T10 vs C_W80_T10, EV net): BTC −0.140 /
−0.027 / −0.138 / −0.012R; ETH −0.129 / −0.054 / −0.115 / −0.044R;
BNB −0.035 / **+0.057** / −0.001 / +0.024R. Only BNB/W80 is positive
per-coin (n=57, SE ~0.09R — noise).

## Test 2 — TP1 at 1.0R (200 points)

| variant | stop survival | TP1 hit [95% CI] | TP2 hit | win% net | mean PnL net | ladder EV net [95% CI] | split EV net 70/30 |
|---|---|---|---|---|---|---|---|
| BASE (TP1 1.5R) | 65.0% | 18.0% | 8.5% | 41.0% | −0.066% | −0.106R [−0.239, +0.027] | −0.083 / −0.160 |
| T10 (TP1 1.0R) | 65.0% | **33.0%** [26.9, 39.8] | 8.5% | 42.0% | −0.034% | **−0.090R** [−0.215, +0.035] | −0.074 / −0.127 |

TP1-at-1.0R nearly doubles the TP1 hit rate (18% → 33%) but the
breakeven for a 1.0R target is **50% before fees** — 33% is far below
it, and the 95% CI [26.9%, 39.8%] excludes 50% by a wide margin.
Banking earlier banks *smaller* wins (1.0R instead of 1.5R on the
40% leg) while the 60% that misses TP1 still eats the full −1R stop
or drifts — so EV improves only from −0.106R to −0.090R, still
negative in both split halves. Test 9's +1.0R hit rates (47–49% on
breakout entries) do not transfer to random reads (33%) — the
breakout population was direction-selected; this one is not.

## Test 3 — combined (200 points)

| variant | stop survival | TP1 hit | TP2 hit | win% net | mean PnL net | ladder EV net [95% CI] | split EV net 70/30 |
|---|---|---|---|---|---|---|---|
| C_W80_T10 | 86.0% | 21.5% [16.4, 27.7] | 2.5% | 46.5% | −0.061% | **−0.014R** [−0.108, +0.080] | −0.045 / +0.060 |
| C_W200_T10 | 63.0% | 37.0% [30.6, 43.9] | 12.0% | 42.5% | −0.063% | −0.032R [−0.168, +0.104] | −0.043 / −0.006 |
| C_W250_T10 | 73.0% | 30.0% [24.1, 36.7] | 6.0% | 44.0% | −0.092% | −0.037R [−0.153, +0.079] | −0.056 / +0.009 |

Best combined is W80 × TP1 1.0R at −0.014R — **no better than W80
alone (−0.013R)**. The two fixes do not stack: the wider stop pushes
TP1 (even at 1.0R = 2.78–4.25% away) out of 24h reach, so the
earlier-TP1 benefit mostly evaporates (TP1 21.5% vs 33.0% for T10 at
the tight stop). C_W200_T10 has the highest TP1 hit (37.0%) but its
EV (−0.032R) is worse than W80's, because its stop still gets hit
63%→37% of the time at full −1R.

## Live historical setups check (small-n — report honestly)

35 actionable records → 21 unique within-book → **18 unique
cross-book setups** (same coin+side, first-seen within 24h across
books = one setup; re-reports are the scanner re-reporting a carried
position). Of the 18: **8 simulated** (complete 24h window in
Binance spot 1h), 5 excluded for no Binance spot data (INTC,
SKHYNIX ×2, SNDK, SOXL, XAG — Gate tokenised stocks/commodities),
3 excluded because their 24h window runs past now (SOL-binance
Nov 26 22:04, XRP-binance Nov 26 22:05, PYTH Nov 27 06:41 — as of
Nov 27 ~09:30 UTC), one of the three (PYTH) is Tier 4. So the live check is
n=8, 7 of them Tier 1 (INIT is Tier 4).

| setup | side | conf | R0 | BASE gross (net) | first event | direction |
|---|---|---|---|---|---|---|
| UNI 2026-11-23 06:21 | LONG | 76.9 | 2.25% | +4.72% (+4.58%) | TP1 | right |
| ETH 2026-11-24 06:14 | SHORT | 73.5 | 1.76% | +2.46% (+2.31%) | TP1 | right |
| XRP 2026-11-24 14:02 | SHORT | 84.4 | 1.74% | +2.40% (+2.25%) | TP1 | right |
| HYPE 2026-11-25 06:18 | SHORT | 95.5 | 1.90% | +2.33% (+2.18%) | TP1* | wrong |
| SOL 2026-11-25 06:15 | SHORT | 70.8 | 1.87% | +0.00% (−0.15%) | TP1* | wrong |
| XRP 2026-11-25 14:02 | SHORT | 82.0 | 1.60% | −1.60% (−1.75%) | SL | wrong |
| NEAR 2026-11-25 13:59 | SHORT | 84.7 | 2.53% | −2.53% (−2.68%) | SL | wrong |
| INIT 2026-11-25 22:52 | SHORT | 82.0 | 3.63% | −3.63% (−3.78%) | SL | wrong |

\* HYPE/SOL banked TP1 first, then the remaining 60% stopped out —
net still positive/zero. (Under the old sl_hit_first flag these two
counted as stop-outs; under the test-4 "stop never touched"
definition they count as stop touches — 5 of 8 live trades touch
the stop at some point, hence 37.5% survival.) Direction-right 3/8.
Stop survival 37.5% (3/8) — **not 65%**: live tier-passing setups
behave like test 4's breakout entries (38–40% survival), not like
random reads. That reconciles the two numbers: the scanner's stop
sits at the ~38th percentile on the entries it actually takes.

| variant (n=8) | stop survival | TP1 hit | TP2 hit | win% net | mean PnL net | ladder EV net [95% CI] |
|---|---|---|---|---|---|---|
| BASE | 37.5% | 62.5% | 25.0% | 50.0% | +0.369% | **+0.313R** [−0.573, +1.200] |
| W80 | 50.0% | 12.5% | 0.0% | 37.5% | −2.435% | **−0.369R** [−0.930, +0.193] |
| W200 | 37.5% | 50.0% | 25.0% | 50.0% | +0.542% | +0.271R [−0.595, +1.138] |
| W250 | 37.5% | 50.0% | 12.5% | 37.5% | +0.217% | +0.087R [−0.717, +0.890] |
| T10 | 37.5% | 62.5% | 25.0% | 50.0% | +0.131% | +0.188R [−0.635, +1.012] |
| C_W80_T10 | 50.0% | 12.5% | 0.0% | 37.5% | −2.593% | −0.394R [−0.929, +0.142] |
| C_W200_T10 | 37.5% | **87.5%** | 25.0% | 50.0% | +0.726% | +0.363R [−0.311, +1.037] |
| C_W250_T10 | 37.5% | 62.5% | 12.5% | 37.5% | −0.024% | −0.010R [−0.772, +0.753] |

Read the live check as **no evidence either way, with one warning**:
BASE's +0.313R has SE 0.452R (95% CI [−0.573, +1.200]) — it is
4 wins / 4 losses with one trade (UNI +4.72%) contributing more
than the total mean P&L. No variant is distinguishable from BASE at
n=8; every CI spans zero by a wide margin. The one thing that does
show up even at n=8 is W80's failure mode: the 80%-survival stops
(4.3–8.6% on these coins) turn −1R losses into −4 to −9% losses
(INIT −3.63% becomes −8.57% at W80), while TP1 at 1.5× that distance
(6.5–12.9%) is never reached in 24h (TP1 12.5%, TP2 0%) — mean PnL
net collapses to −2.435%/trade. On live setups the wider stop does
not buy survival (50% vs 37.5%, +1 trade) and pays for it in loss
size. C_W200_T10's +0.363R is the best live point estimate, but its
CI [−0.311, +1.037] overlaps BASE's completely — noise, not a lead.
One nuance worth recording: C_W200_T10's SL-*first* rate is only
12.5% (1/8) — but its stop survival is still 37.5%, because two
more trades touch the stop *after* banking TP1. "Stopped out first"
and "stop never touched" are different numbers on a ladder, and the
test-4 survival definition (never touched) is the one used
throughout this report.

## Verdict

- **#2 wider stops: FAIL.** Best variant W80 improves the 200-point
  ladder EV from −0.106R to −0.013R — an improvement, but still
  negative, split-unstable, and achieved by converting stops into
  time-stop drifts (76.5% of trades) rather than by winning more.
  On live setups it is the worst variant (−0.369R net, −2.435%
  mean P&L) because the loss size scales with the stop. The
  80%-survival distances themselves are real and reproduced
  (BTC 2.78 / ETH 4.25 / BNB 3.08; PEPE 7.17 / SOL 4.64 / LINK 5.56)
  — but buying 80% survival costs more in loss size than it returns
  in saved trades, at least on random direction. No wider-stop
  variant is recommended for the scanner.
- **#3 TP1 at 1.0R: FAIL.** TP1 hit 33.0% vs the 50% breakeven (CI
  [26.9%, 39.8%] excludes 50%); EV −0.090R vs BASE −0.106R — a
  trivial gain, negative in both split halves. Banking earlier at
  1.0R does not fix a ladder whose direction is ~a coin flip; it
  just banks smaller wins.
- **Combined: FAIL.** Best combined (W80 × 1.0R) is −0.014R — no
  better than W80 alone. The fixes do not stack.
- **Net: the exit is not where the edge is lost, and it is not where
  it can be recovered on this evidence.** On random reads the ladder
  loses −0.106R/trade net; the best exit tweak recovers ~0.09R of
  that and stops at ≈0. The binding constraint remains direction
  (48.5% right on random reads; 3/8 on the live eight) — consistent
  with the Flores harness verdict that 24h direction on price-only
  data is at chance. Any further exit work should start from a
  population where direction is actually right more often than not,
  or from a different exit shape (e.g. trailing/time-based exits were
  not tested here).

## Limitations

- 200 points are majors-only random reads (BTC/ETH/BNB), 0 actionable
  — they isolate the exit, but they are not tier-passing setups and
  not alts, where live setups actually come from. The live check
  (n=8) points the same way for W80 (worse, not better) but cannot
  confirm or refute anything at that n.
- Spot 1h klines, funding-neutral; perps + funding untested. 1h
  touch checks with the conservative SL-first tie rule understate
  TP1 hits slightly vs true intra-candle order (unknowable from 1h
  bars) — the bias applies equally to all variants.
- TP3 swing levels kept as recorded; a wider stop does not move the
  swing, which is the honest treatment (the swing is a price level),
  but it means TP3 is sometimes *closer* than 2.5R under W80.
- Live setups use entered_utc (else scan_utc) as entry and the
  recorded live price; the forward window starts at the next 1h
  candle — a ~0–60 min approximation of the true entry.
- Overlapping 24h windows in the 200 points (random draws share
  history) — effective independent n is below 200; the reported SEs
  are therefore optimistic, which only strengthens the FAIL verdicts
  (the CIs already straddle zero).

## Files

- `exit-fixes-2026-11-27.md` — this report
- `exit_sim.py` — 200-point re-simulation (numpy evaluator mirroring
  `replay.evaluate`; BASE validated 200/200 exact vs recorded outcomes)
- `exit_sim_results.json` / `exit_sim_outcomes.jsonl` — variant
  summaries (incl. EV SE/CI, per-coin, split-sample) and per-point outcomes
- `exit_sim_run.log`
- `survival80.py` / `survival80.json` — 80%-survival distances,
  test-4 method (BTC/ETH/BNB reproduce published values)
- `live_setups_extract.py` / `live_setups.json` — 35 records → 21
  within-book → 18 cross-book unique setups
- `download_live_data.py` / `download_live_nov.py` — Binance-vision
  monthly (Sep 2024–Oct 2026) + daily Nov 2026 1h zips
- `live_data/` — downloaded klines (ETH/SOL/XRP/HYPE/NEAR/UNI/INIT/PYTH)
- `live_sim.py` / `live_sim_results.json` / `live_sim_run.log` —
  live-setup re-simulation (n=8 complete)
- `live_survival80.json` — 80% distances for the live coins
- `load_data.py` — shared float32 zip loader
