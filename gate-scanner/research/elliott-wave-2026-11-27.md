# Elliott Wave mechanical backtest — 2026-11-27

**Verdict: NO. The mechanical version of Elliott Wave does not backtest on our data.
Every apparent regularity the detector finds, a driftless random walk with the
same volatility produces too — including "wave 3 is longest". The wave count
adds nothing over any swing extreme, Fibonacci levels hold no better than
random levels at matched depth, and the 24h correction call pays ~0% on 1h.**

## Fixed definitions (written before running — not tuned to results)

- **D1. Swing:** 2-bar fractal, exactly as the scanner's `prior_daily_swing`
  (`~/workspace/gate-scanner/gate_scan.py`): swing high = high strictly above
  the highs of the 2 bars before AND after; mirror for lows. A swing is
  confirmed at the close of the 2nd bar after it, so an impulse "completes"
  at the confirmation bar of its last swing.
- **D2. Alternation:** swings in time order; two consecutive swings of the same
  type collapse to the more extreme one (higher high / lower low).
- **D3. Bullish 5-wave impulse** = 6 consecutive alternating swings
  L0,H1,L2,H3,L4,H5 with higher highs (H3>H1, H5>H3), higher lows (L2>L0,
  L4>L2), and the theory's structural rules, all strict, no tolerance, on
  swing prices:
  - wave 2 must not retrace 100% of wave 1: L2 > L0;
  - wave 3 must not be the shortest of 1/3/5: len3 >= min(len1, len5), where
    len = swing-to-swing price distance;
  - wave 4 must not overlap wave 1's territory: L4 > H1.
  Bearish = mirror. Each 6-swing window counts once at completion. Windows
  overlap by construction — the counts below are window counts, not
  independent events (effective n is much smaller; see Limitations).
- **D4. Fibonacci levels** (from the THEORY, not fitted): retracements 0.382 /
  0.50 / 0.618 of a completed leg; wave-3 extension 1.618x wave 1.
- **D5. Retracement "hold":** leg = full impulse L0→H5 (bullish). A level is
  TESTED only if price reaches it within 24h of completion (low <= level×1.002,
  mirror bearish). HOLD = after the touch bar, price rises >=1% from the level
  (high >= level×1.01) BEFORE falling a further 1% below it (low <= level×0.99),
  first event wins, within the same 24h window. Unresolved (neither threshold
  hit) is reported separately. Base rate: identical test at random levels
  0.25 / 0.45 / 0.75, plus one shuffled level per impulse ~ U(0.2, 0.8), seed 42.
- **D6. Correction test:** after a completed impulse, direction over the next
  24h (24 bars on 1h, 6 bars on 4h): bullish impulse predicts close down,
  bearish predicts close up. Base rate = same-direction rate over ALL bars.
- **D7. Split-sample:** first 70% / last 30% of the sample period (chronological).
  n>=100 required before any rate is claimed.

**Pre-declared sensitivity S1:** same impulse rules but every wave leg >=0.5%
price move on 1h / >=1.0% on 4h (noise filter, as practitioners do not count
sub-noise wiggles as waves).

**Controls added after the first pass (not tuning — they test whether the
headline numbers need Elliott at all):**
- **C1. Shuffled-bar null:** whole bars shuffled (preserves each bar's OHLC
  shape and the volatility distribution, destroys temporal structure), identical
  detector, 5 seeds.
- **C2. Swing-extreme control:** correction-direction rate after EVERY fractal
  swing high/low, not just impulse-ending ones.
- **C3. Non-impulse-window control:** 6-swing windows that FAIL a structural
  rule — same shape, no valid wave count.
- **C4. Directional mean return** after impulses (return in the predicted
  correction direction).
- **GBM null:** driftless random walk with each coin's own hourly volatility
  and real intraday bar shapes, identical detector, 5 seeds. This is the
  decisive null for T2: it preserves "trends by chance" while containing
  zero Elliott structure.

## Data

BTC/ETH/BNB/PEPE/SOL/LINK, 1h and 4h, 2024-09-01 – 2026-11-25 (27 months),
from `~/workspace/gate-scanner/research/data/` — folders verified first
(`btc_klines1h`, `btc_klines4h`, …; the earlier `btc_klines15m` vs
`btc_klines15` suffix bug did not recur). Per coin/TF: 19,584 bars (1h),
4,896 bars (4h). No NaNs in any OHLC column; timestamps normalised per file
(microseconds >=1e14 divided by 1e6, else milliseconds by 1e3). No new
downloads. Code: `~/workspace/gate-scanner/research/elliott-wave/`
(`elliott_wave.py`, `null_test.py`, `gbm_null.py`, `run.log`, `null.log`,
`gbm_null.log`, `summary.json`).

## Test 1 — Frequency: clean 5-wave impulses DO occur, but so do they in noise

| coin | 1h / month | 4h / month |
|------|-----------|-----------|
| BTC  | 5.48 (148) | 1.30 (35) |
| ETH  | 4.81 (130) | 1.30 (35) |
| BNB  | 5.63 (152) | 1.07 (29) |
| PEPE | 3.63 (98)  | 1.04 (28) |
| SOL  | 6.11 (165) | 1.19 (32) |
| LINK | 4.96 (134) | 1.11 (30) |
| **pooled** | **827 total, ~5.1/coin/month** | **189 total, ~1.2/coin/month** |

S1 (min leg size) barely changes anything (BTC 1h 148→141, SOL 165→164):
the legs passing the structural rules are already >0.5% — the noise filter
is not what is doing the work, the structural rules are. Frequency is NOT
the failure: clean impulses occur about weekly per coin on 1h. But the GBM
null produces **more** impulses than real data (1h: 1,010–1,049 per 5-seed run
vs 827 real; 4h: 250–267 vs 189 real), and the shuffled-bar null produces
15–28 per run. So "impulses occur" is not evidence of Elliott structure —
a random walk makes them more often than our market does.

## Test 2 — Wave-3-longest: APPARENTLY confirms the theory; the null kills it

| | n | wave-3 share mean (median, p10–p90) | wave 3 longest |
|---|---|---|---|
| 1h pooled | 827 | 0.435 (0.434, 0.314–0.559) | **67.8%** |
| 1h first 70% | 604 | 0.436 | 68.9% |
| 1h last 30% | 223 | 0.432 | 65.0% |
| 4h pooled | 189 | 0.431 (0.432, 0.311–0.555) | **65.1%** |
| 4h first 70% | 143 | 0.433 | 65.7% |
| 4h last 30% | 46 | 0.425 | 63.0% |

Wave 3 is never the shortest (0% — that is enforced by rule D3, a sanity
check, not a finding). Against the naive iid baseline — for three random
lengths, P(longest | not shortest) = 50% — 65–68% looks like real support
for the theory's "wave 3 is usually the longest" claim, and it is stable
across the split-sample. **But the GBM null destroys it:** a driftless random
walk with the same volatility gives wave-3 share 0.418–0.434 and wave-3
longest **66.9–71.8% (1h) and 66.9–69.2% (4h)** across 5 seeds — real data
(67.8% / 65.1%) sits *below* the random-walk mean (70.4% / 68.0%). The
"wave 3 is longest" regularity is a mechanical artifact of the detector's
own filters (monotonic-extremes + not-shortest rules select windows whose
middle leg is long) plus the fact that trending stretches have long middle
legs. It is a property of any trending random walk, not of Elliott structure.
**Test 2: FAIL against the proper null.**

## Test 3 — Fibonacci retracement holds: NO — hold rate is a depth artifact

Touch-and-bounce hold rate (of resolved tests), 1h pooled (n=827 impulses):

| levels | tested | holds | hold rate |
|---|---|---|---|
| Fib 0.382 / 0.50 / 0.618 | 1,395 | 1,035 | **78.1%** |
| Random 0.25 / 0.45 / 0.75 | 1,513 | 1,025 | 70.8% |
| Shuffled U(0.2, 0.8) | 473 | 317 | 69.8% |

78.1% vs 70.8% looks like a +7.3pp Fib edge — until the per-level breakdown:

| level | hold rate | | level | hold rate |
|---|---|---|---|---|
| Fib 0.382 | 74.6% (603 tested) | | Random 0.25 | 60.9% (756) |
| Fib 0.50  | 80.5% (458) | | Random 0.45 | 78.9% (516) |
| Fib 0.618 | 81.3% (334) | | Random 0.75 | 86.4% (241) |

Hold rate rises monotonically with retracement DEPTH for both Fib and random
levels (60.9% → 86.4% as depth goes 0.25 → 0.75). Deeper levels are reached
only after a bigger fall, and after a bigger fall a 1% bounce is more likely —
that is mean reversion after a large move, not level memory. **At matched
depth, Fib levels hold no better than random ones:** 0.50 Fib 80.5% vs 0.45
random 78.9%; 0.618 Fib 81.3% vs 0.75 random 86.4% (random higher); 0.382 Fib
74.6% vs 0.45 random 78.9% (random higher). The aggregate gap is fully
explained by the shallow 0.25 random level dragging the random average down.
The 4h picture is the same (Fib 87.4% vs random 73.9% aggregate; per level
0.382: 82.5%, 0.50: 93.0%, 0.618: 91.7% vs random 0.25: 64.7%, 0.45: 88.2%,
0.75: 94.1% — again depth, not Fibonacci; 4h n=193 tested is below the
n>=100-per-claim bar for the aggregate and tiny per level).

Note also the absolute rates (~70–78%) are meaningless on their own: they
measure "price wiggles ±1% within 24h", which happens most of the time — the
random-level base rate IS ~70%. **Test 3: FAIL. Fibonacci numbers carry no
information beyond retracement depth.**

## Test 4 — 5-wave completion → correction: NO tradable signal

| | n | correction accuracy | base rate | mean 24h return in predicted direction |
|---|---|---|---|---|
| 1h pooled | 825 | 53.5% | 49.8% | **−0.019%** (median +0.246%) |
| 1h first 70% | 604 | 51.8% | 49.8% | −0.256% raw |
| 1h last 30% | 221 | 57.9% | 49.9% | −0.126% raw |
| 4h pooled | 189 | 58.2% | 49.6% | +0.664% (median +0.352%) |
| 4h first 70% | 143 | 58.7% | 49.6% | |
| 4h last 30% | 46 | 56.5% | 49.8% | |

The 1h accuracy edge (+3.7pp) pays exactly nothing: the mean return in the
predicted direction is −0.019% — wins are small, losses are big, accuracy
without magnitude is worthless. The 4h numbers look better (+8.6pp, +0.66%
mean) but fail every control:

- **C2 swing-extreme control:** after EVERY fractal swing high/low (no wave
  count at all), the correction-direction rate is 50.3% (1h, n=23,341) and
  51.9% (4h, n=5,958).
- **C3 non-impulse-window control:** 6-swing windows FAILING a structural
  rule score 50.2% (1h, n=22,486) and 51.7% (4h, n=5,739).
- **GBM null:** a random walk scores T4 accuracy 49.3–52.7% (1h) and
  48.8–56.4% (4h) across seeds — real 1h 53.5% is at the top edge of the
  null range, real 4h 58.2% just above it, with n=189 and heavily overlapping
  windows (effective n far below 189; nominal z≈1.5, and that is before any
  multiple-comparison discount across 2 timeframes × 5 tests).

The wave count adds ~0–3pp over "any swing extreme" on 1h and ~6pp on 4h,
neither significant once window overlap is accounted for. **Test 4: FAIL —
no reliable correction signal, and no money in it on 1h even at face value.**

## Test 5 — Wave count as a feature: NOT RUN (moot)

Per the task design, test 5 runs only if tests 1–4 show something non-null.
They do not (test 1 frequency is matched/exceeded by a random walk; tests 2–4
fail against their nulls). Running it would be fishing in a null result.

## Limitations (stated plainly)

- A mechanical detector is NOT what Elliott practitioners do. Practitioners
  relabel waves after the fact, use higher-degree context, and apply
  judgement this test deliberately excludes. **This failure falsifies the
  mechanical version, not every analyst's judgement** — but that judgement is
  unfalsifiable in its usual form, which is exactly why the test was
  mechanical or nothing.
- Overlapping windows: the 827 (1h) / 189 (4h) impulses share swings and
  24h forward windows, so effective sample sizes are much smaller than n
  and nominal standard errors understate uncertainty. Every "marginal"
  result above should be read with that discount.
- Fixed 2-bar fractals on 1h/4h only. A different fractal window or degree
  (e.g. daily waves) is a different test; the definitions were fixed in
  advance and not varied, so this report says nothing about those variants —
  and varying them after seeing these results would be tuning.
- The 1.618x wave-3 extension (D4) was recorded in the code but not tested
  as a separate claim, since tests 2–4 already fail; wave-3 length relative
  to waves 1 and 5 is fully described by the test-2 distribution (median
  share 0.434, i.e. wave 3 is typically ~1.5x the mean of waves 1 and 5,
  p10–p90 ratio ~0.9–2.5x — again matched by the GBM null).

## Bottom line

| Test | Result |
|---|---|
| 1. Frequency | Occurs ~5/coin/month (1h), ~1.2 (4h) — but a random walk makes MORE |
| 2. Wave-3-longest | 67.8% / 65.1% — GBM null gives 66.9–71.8% / 66.9–69.2%. Artifact. |
| 3. Fib holds | 78.1% vs 70.8% random — fully explained by depth; matched-depth Fib ≤ random |
| 4. Correction call | 53.5% / 58.2% vs ~49.7% base — pays −0.02% mean on 1h; controls match it |
| 5. Wave count as feature | Not run — moot |

**No scanner changes, no trading — measurement only, as tasked. Nothing here
warrants either. Elliott Wave, in the only falsifiable (mechanical) form,
does not backtest on our data: it is a pattern the eye finds in any trending
random walk.**
