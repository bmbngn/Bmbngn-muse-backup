#!/usr/bin/env python3
"""Generate the Phase 9 consolidated report from reconcile.json."""
import json
P9 = '/home/hatch/workspace/gate-scanner/research/phase9'
R = json.load(open(f'{P9}/reconcile.json'))

BASE = {'15m': 0.4941, '1h': 0.4899, '4h': 0.4846, '12h': 0.4744}
TFS = ['15m', '1h', '4h', '12h']

def fmt_diff(d):
    return f"{d:+.2f}" if d is not None else "—"

def fmt_pos(p):
    return f"{p:.3f}" if p is not None else "—"

def global_table():
    lines = []
    lines.append("| ID | Pattern | Class | 15m n | 15m pos | 15m diff | 1h n | 1h pos | 1h diff | 4h n | 4h pos | 4h diff | 12h n | 12h pos | 12h diff |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    order = sorted(R['patterns'], key=lambda p: (
        0 if R['patterns'][p]['class'] in ('BULL', 'BEAR') else 1, p))
    # keep Groww order: B01..B21, S01..S17, A01..A22 — sort by id prefix group
    def key(pid):
        if pid.startswith('B'):
            return (0, int(pid[1:]))
        if pid.startswith('S'):
            return (1, int(pid[1:]))
        return (2, int(pid[1:]))
    for pid in sorted(R['patterns'], key=key):
        e = R['patterns'][pid]
        row = [pid, e['name'], e['class']]
        for tf in TFS:
            c = e['cells'][tf]
            row += [str(c['n']), fmt_pos(c['pos_4bar']), fmt_diff(c['diff_pp'])]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)

def btc_table():
    lines = []
    lines.append("| ID | Pattern | 15m n | 15m pos | 15m diff | 1h n | 1h pos | 1h diff | 4h n | 4h pos | 4h diff | 12h n | 12h pos | 12h diff |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    def key(pid):
        if pid.startswith('B'):
            return (0, int(pid[1:]))
        if pid.startswith('S'):
            return (1, int(pid[1:]))
        return (2, int(pid[1:]))
    for pid in sorted(R['patterns'], key=key):
        e = R['patterns'][pid]
        row = [pid, e['name']]
        for tf in TFS:
            c = e['per_coin']['BTC'][tf]
            row += [str(c['n']), fmt_pos(c['pos_4bar']), fmt_diff(c['diff_pp'])]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)

report = f"""# Phase 9 — 60 candlestick patterns on real data

**Verdict: no pattern survives all 8 cuts. Not one of the 60 patterns
predicts direction above a coin flip on our data — not the 38 from Groww,
not the 22 most-cited additions. The famous names are coin flips at the
timeframe with the most data (15m), and every cell that looks strong is
contradicted by the same pattern measured at another timeframe, by its
per-coin breakdown, or by its own split-sample.**

## Method (fixed before running)

- **Patterns:** 38 from Groww (`groww.in/blog/candlestick-patterns`, fetched
  2026-11-28) + 22 most-cited additions (Nison/Bulkowski canon). Detection
  rules fixed in writing in `phase9/definitions.md` (body/wick ratios,
  `LONG` = body >= 2x median of prior 20 bodies, `SMALL` = body <= range/3,
  doji = body <= 10% of range, trend = close[i-1] vs close[i-6] exactly as
  the 2026-11-26 reversal census).
- **Data:** Binance klines, 24 coins, Sep 2024–Nov 2026. 15m: 1,847,232 bars
  (15m worker used a Sep-16 start to reproduce the census window exactly);
  1h: 470,448 bars; 4h: 117,612 bars; 12h: 39,120 bars resampled from 1h
  (aligned 00:00/12:00 UTC, zero bars trimmed).
- **Outcome (pre-registered):** primary = sign of return over the NEXT 4
  BARS on the pattern's timeframe; secondary = next 1 bar. Positive =
  the move the pattern's own definition predicts (bullish -> up, bearish
  -> down, continuation -> trend direction; doji/spinning top report P(up)
  and P(down) separately). Every cell is judged against the base rate
  (unconditional P(up) on that timeframe/scope).
- **Rules:** n>=100 to claim a rate; split-sample first-70%/last-30% for
  anything >= +5pp; no lookahead; no scanner changes.
- **Base rates (global, P(up) 4-bar):** 15m 49.41%, 1h 48.99%, 4h 48.46%,
  12h 47.44%. (Bearish patterns compare against P(down) = 1 - P(up).)

## The 60x8 table — GLOBAL scope (pooled across all 24 coins)

`pos` = positive rate over the next 4 bars. `diff` = pos − base rate, in
percentage points. `n` = occurrences. Cells with n<100 carry no rate claim
(the pos is shown for completeness but the diff is not claimable).

{global_table()}

## The 60x8 table — PER-COIN scope (BTC, the user's example)

Same layout for BTC alone. ETH, BNB and the other 21 coins are in
`reconcile.json` and `results_<tf>.json` (full per-coin data for all 24).

{btc_table()}

## Ranked lists (global, 4-bar primary, n>=100)

### 15m — best +5.59pp, and it fails its own split
Top 5: B15 Concealing Baby Swallow **+5.59pp** (n=142 — split 49.0% first
70% / 69.0% last 30%: the whole edge comes from 42 late occurrences),
A16 Deliberation +2.98pp (n=3,372), A18 Stick Sandwich +2.53pp
(n=12,474), A21 Bullish Doji Star +2.35pp (n=11,720), B05 Bullish Harami
+2.00pp (n=18,042).
Bottom 5: A20 Falling Window −5.30pp (n=58,593), B20 Ladder Bottom −6.06pp
(n=447), S03 Three Black Crows −6.07pp (n=163), B06 Three White Soldiers
−8.89pp (n=161), B21 Meeting Lines −10.13pp (n=101).

### 1h — nothing reaches +5pp
Top 5: B12 Bullish Kicker +3.03pp (n=2,698), B04 Piercing Line +3.03pp
(n=8,757), S09 Bearish Harami +2.78pp (n=4,313), B10 Three Inside Up
+2.34pp (n=2,071), B07 Inverted Hammer +1.90pp (n=11,900).
Bottom 5: A04 White Marubozu −2.33pp, A05 Black Marubozu −2.64pp,
A12 Two Crows −2.72pp, A19 Rising Window −2.81pp, A20 Falling Window
−4.19pp (n=16,020).

### 4h — one qualifier, contradicted everywhere else
Top 5: S14 Three Inside Down **+7.36pp** (n=552 — split 60.6% / 54.9% vs
base 51.54%, both halves above base), S17 Dark Cloud Cover +4.63pp
(n=912), S09 Bearish Harami +4.15pp (n=983), A16 Deliberation +4.01pp
(n=315), S13 Bearish Kicker +3.85pp (n=755).
Bottom 5: B10 Three Inside Up −3.67pp, A17 Bearish Separating Lines
−3.68pp, S02 Bearish Belt Hold −4.32pp, A09 Upside Tasuki Gap −4.90pp,
A05 Black Marubozu −8.40pp (n=411).

### 12h — eleven qualifiers, all small-n, all contradicted
Top 5: S02 Bearish Belt Hold **+17.25pp** (n=255 — split 75.3% / 57.1%),
B08 Dragonfly Doji +10.59pp (n=112), S07 Evening Star +6.59pp (n=1,518),
S09 Bearish Harami +6.40pp (n=350), A08 Evening Doji Star +5.83pp
(n=455). Six more at +5.01 to +5.79pp (A18, A02, S08, A12, B02, S10).
Bottom 5: A17 Bearish Separating Lines −2.85pp, B17 Bullish Separating
Lines −3.07pp, A22 Thrusting −4.30pp, A20 Falling Window −7.90pp,
A16 Deliberation −9.57pp (n=116).

## Does anything survive all 8 cuts? No.

A pattern survives only if it beats its base rate with n>=100 AND
split-sample stability AND consistency across timeframes. The tally:

- **>= +5pp at n>=100 (global, 4-bar):** 15m: 1 (B15). 1h: 0. 4h: 1
  (S14). 12h: 11. **No pattern reaches +5pp on more than one timeframe.**
- **B15 (15m, +5.59pp, n=142):** fails split-sample — first 70% is
  49.0%, below base; the edge is 42 late occurrences. Per-coin n's are
  single digits everywhere (BTC 6, ETH 6, BNB 9). Not a finding.
- **S14 (4h, +7.36pp, n=552):** split-stable (60.6% / 54.9%), but its
  own other timeframes read −0.3pp (15m), +0.9pp (1h), −0.7pp (12h), and
  its per-coin 4h cells disagree violently — BTC −14.5pp (n=26), ETH
  −4.9pp (n=27), BNB +33.1pp (n=26). The global edge is pooled noise
  from tiny cells, not a signal any coin carries.
- **The 12h eleven:** every one reads ~0 or negative at 15m/1h/4h
  (e.g. S02: −1.6pp / −0.9pp / −4.3pp at the other timeframes;
  S07: −0.7 / −2.0 / +1.2; B08: −1.1 / +0.2 / −3.4). The 12h timeframe
  has the fewest bars (1,630/coin) and the noisiest cells; the "edges"
  live exactly where n is smallest. Four of the eleven also fail their
  own split (A18 flips sign, A02's edge is entirely in the last 30%,
  B02 and S10 fall below base in the last 30%).
- **The most consistent pattern in the set is S09 Bearish Harami:**
  +1.7pp (15m, n=17,336), +2.8pp (1h, n=4,313), +4.2pp (4h, n=983),
  +6.4pp (12h, n=350) — positive at all four timeframes, split-stable
  at 12h (54.7% / 68.9%). But the magnitudes are 2–6pp on a direction
  call, the per-coin cells disagree (15m: BTC +2.8, ETH +5.4, BNB −0.7;
  1h: BTC −3.5, ETH +7.3, BNB +7.5), and a ~52% direction call does not
  survive the +1.5%/−1% race and 0.15% fees (direction ≠ trade — the
  combo-30 lesson). It is the single follow-up candidate, not a finding:
  it needs fresh-data validation before anyone trades on it.
- **Per-coin extremes are multiple-comparison noise:** 32 of 696
  BTC/ETH/BNB cells show |diff| >= 5pp at n>=100 — exactly the rate
  chance produces across that many cells (the 1h worker found the same:
  57 split cells firing across 1,440 per-coin cells).
- **NEUT patterns are dead-on base everywhere:** Doji P(up) vs base:
  −0.23pp (15m, n=211,793), −0.24pp (1h), −0.80pp (4h), −0.25pp (12h).
  Spinning Top: −0.22 / −0.30 / −0.55 / −0.34pp. Indecision candles
  predict indecision — i.e. nothing.

## The famous names are coin flips

At 15m, the timeframe with the most data (1.85M bars), the patterns
everyone trades: Bullish Engulfing −1.55pp (n=126,109), Bearish Engulfing
−1.66pp (n=124,494), Morning Star −1.31pp (n=58,470), Evening Star
−0.73pp (n=57,127), Shooting Star +0.88pp (n=54,810), Hammer +0.83pp
(n=56,722), Hammer's mirror Hanging Man and the Doji family all within
±1pp of base. This agrees with the 2026-11-26 reversal census (8 of
these patterns, all 48–52%) and extends it to all 60 patterns and all
four timeframes.

## The extinct family

The strict 5-candle patterns essentially never occur in 26 months of
crypto data (total global n across all four timeframes): Falling Three
Methods 3, Rising Three Methods 4, Advance Block 11, Three-Line Strike
(bullish) 18, Bearish Three-Line Strike 18, Bearish Abandoned Baby 26,
Bullish Abandoned Baby 30, Bearish Mat Hold 32, Mat Hold (bullish) 38.
Three White Soldiers / Three Black Crows total 199/200 — rare, and they
read −8.89pp / −6.07pp at 15m (they reverse, they don't continue). The
`LONG` = 2x-median-body requirement for three consecutive candles is
what kills them, not the open leg.

## Gap patterns — crypto has no gaps

Crypto trades 24/7, so literal gaps (open beyond the prior candle's
high/low) are ~absent, and the measured counts are one-tick dust:
- 15m: exact open==prev-close fails on 53.8% of bars, but median |diff|
  is 0.0 and median nonzero relative diff ~1.2e-7. Literal strict gaps
  30,666 up / 30,938 down pooled (1.7%) — but BTC is 83/77 (0.11%); the
  pooled count is tick dust in low-priced coins (POLYX, QNT, THETA, IMX,
  SAND, AXS). No economic gap: even the largest relative jump (STRK
  +17.8%) opens inside the prior candle's range.
- 1h: strict-gap bars 9–843/coin; per-pattern strict_gap_n 40–200
  (<=3.1% of adapted n); B09/S11/B12/S13 = 0.
- 4h: literal strict-gap inequality holds on 386/117,576 bars (0.33%),
  all <=1 stored-price tick — zero genuine gaps.
- 12h: 0 gap-up bars on every coin; 0 gap-down except QNT with 4.
The adapted definitions (a long candle extending beyond the prior
candle's range, etc.) are what the gap patterns were actually scored on,
and they score at base like everything else. The one exception to note:
B06/S03 were n=0 under strict `<` on the open-inside-body leg and stay
~zero under `<=` (4h: 4/5 occurrences) — the triple-LONG requirement,
not the gap, is what makes soldiers/crows extinct.

## Secondary outcome (next 1 bar)

Same story. No pattern is >= +5pp on 1-bar at more than one timeframe.
Best 1-bar cells: 15m B15 +4.18pp (n=142, same unstable pattern), 1h
A14 +5.10pp (n=343), 4h S05 Hanging Man +6.52pp (n=2,409 — but its
4-bar primary is ~0 everywhere), 12h S02 +15.44pp (n=255, same small-n
cell). A next-1-bar blip that doesn't persist to 4 bars is
microstructure, not a signal.

## Method notes and caveats

- **Amendment v2 (definitions.md §2a, verified by direct test):** the
  engulfing / open-inside-body legs use `<=`, not `<`. Strict `<` counts
  only 2,089 bullish engulfings on BTC 15m vs 7,499 loose — the census
  reported 7,363 (loose, window-adjusted, matches within 0.3%). Strict
  `<` turned the leg into a one-tick lottery because open == prior close
  in Binance klines. `patch_v2.py` recomputed B01/S01/B06/S03/B11/S15
  for 1h/4h/12h (originals in `results_<tf>_v1.json`); the 15m worker
  implemented v2 natively. Positive rates barely moved under the patch
  (e.g. 4h B01 47.4% -> 47.5%) — the strict subsample was unbiased,
  just smaller.
- **Morning/Evening Star census figures (569/570) do not reproduce.**
  The verbatim `trigger.py` function gives 2,675/2,721 on BTC 15m
  (2,621/2,663 on the census window); tested variants (+LONG first
  candle: 493/434; +LONG + close-above-open: 173/152; DOJI middle: 732)
  — none recovers 569/570. The census used a stricter star definition
  not on file. B03/S07 keep the contract definition; the §4 gate for
  them was struck. All other census validations pass within 0.13%
  (shooting star 2,061/2,062, hanging man 1,902/1,903, hammer
  2,048/2,050, inverted hammer 1,821/1,821, engulfings 7,359/7,363 and
  7,404/7,414, doji 6,520/6,365).
- **Window note:** the 15m worker used a Sep-16 start (trigger.py
  START) to reproduce the census window exactly (76,896 BTC bars); the
  other three workers used Sep-1. The 15-day difference is 1.9% of bars
  and changes no verdict.
- **Multiple comparisons:** 60 patterns x 4 timeframes = 240 global
  cells (plus 5,760 per-coin cells). At that many looks, a handful of
  +5pp cells is what chance produces — which is exactly what the 12h
  timeframe shows. The 1-bar secondary was not multiplicity-corrected
  either.
- **What this test does NOT cover:** patterns conditioned on volume,
  on support/resistance, or on multi-timeframe confirmation (pattern on
  15m + trend on 4h, etc.) were not tested — each pattern was scored
  alone, on its own timeframe, exactly as the blog presents it.

## Files

- This report: `phase9-candlesticks-2026-11-28.md`
- Definitions (contract): `phase9/definitions.md` (+ Amendment v2, §2a)
- Results: `phase9/results_15m.json`, `results_1h.json`,
  `results_4h.json`, `results_12h.json` (pre-patch originals:
  `results_<tf>_v1.json`)
- Reconciliation: `phase9/reconcile.py`, `phase9/reconcile.json`
- Patch: `phase9/patch_v2.py`, `phase9/patch_v2.md`
- Worker write-ups: `phase9/worker_15m.md`, `worker_1h.md`,
  `worker_4h.md`, `worker_12h.md`
"""
open(f'{P9}/phase9-candlesticks-2026-11-28.md', 'w').write(
    report.replace('{global_table()}', global_table()).replace('{btc_table()}', btc_table()))
print("wrote phase9-candlesticks-2026-11-28.md")
import os
print(os.path.getsize(f'{P9}/phase9-candlesticks-2026-11-28.md'), "bytes")
