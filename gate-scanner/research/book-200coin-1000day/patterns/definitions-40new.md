# Book expansion — 40 NEW candlestick patterns: FIXED DEFINITIONS

**This file is the contract for the 40 new patterns (C01–C40).** It extends
`~/workspace/gate-scanner/research/phase9/definitions.md` (the 60-pattern
contract). Every worker implements exactly these rules. No worker may change
a threshold, add a trend filter, or "improve" a definition mid-run. If a
rule is unimplementable, report it and drop the pattern — do not improvise.

**Scope note (worker P0, definitions only):** no pattern was tested here.
No counts, no rates, no code were produced. This file is definitions only,
for a later testing worker.

## 0. Primitives and conventions — BY REFERENCE to phase 9 §0

All of phase 9 `definitions.md` §0 applies unchanged, and is NOT
re-defined here:

- Per candle `i`: body `B=|C-O|`, range `R=H-L`, upper wick `U=H-max(O,C)`,
  lower wick `W=min(O,C)-L`. Bullish: `C>O`. Bearish: `C<O`.
- `LONG(k)`: `B[k] >= 2 * median(B of the 20 candles before k)`.
- `SMALL(k)`: `B[k] <= R[k]/3`.
- `DOJI(k)`: `B[k] <= 0.10 * R[k]` and `R[k] > 0`.
- Trend at completion candle `i`: `UP(i)` iff `C[i-1] > C[i-6]`;
  `DOWN(i)` iff `C[i-1] < C[i-6]`.
- A pattern "completes" at candle `i` = its LAST candle. All conditions
  use candles with index `<= i` only (no lookahead). `LONG(k)` reads the
  20 candles before `k`, all `<= i` — that is history, not lookahead.
- Multi-candle patterns overlap freely; each pattern is evaluated
  independently.
- `eps`: `1e-12` relative guards; a zero-range candle (`R==0`) satisfies
  no shape rule that divides by `R` (guard `R>0`). Rules below that use
  `R` in a denominator or as a `0.x*R` threshold require `R>0` on every
  candle the threshold touches.
- Amendment v2 (phase 9 §2a) applies: engulfing / open-inside-body legs
  use `<=`, not `<`. This binds C37/C38 (engulfing legs, copied verbatim
  from B01/S01 in their v2 form) and C32 (open-at-prior-close legs are
  stated as `|O-C| <= 0.1*B` tolerances, not strict `<`).

## 1. Outcome and base rate — BY REFERENCE to phase 9 §1

The testing worker uses phase 9 §1 unchanged: primary outcome sign of
`C[i+4] - C[i]`, secondary sign of `C[i+1] - C[i]`, ties excluded from
numerator and denominator, positive per direction class (`BULL` /
`CONT-BULL` → up; `BEAR` / `CONT-BEAR` → down; `NEUT` → report `P(up)`
and `P(down)` separately, no "positive"), base rate = unconditional
`P(up)` over the same forward window/scope, `n>=100` rule, split-sample
(first-70% / last-30%) for (positive − base) >= 5pp AND n>=100.

## 2. Gap patterns — structural note (phase 9 §2 applies)

Crypto trades 24/7; in Binance klines `open[i]` is (up to one-tick
quantization) exactly `close[i-1]`. A strict stock-market gap —
`open[i] > high[i-1]` or `open[i] < low[i-1]` — is structurally
impossible. The testing worker MUST measure this first (count bars
where `open[i] != close[i-1]`, per coin/timeframe) and report
`strict_gap_n = 0` (or one-tick dust) for the gap patterns below.

**ADAPTED patterns in this set (9):** C01, C02 (breakaway gap leg),
C13, C14 (dumpling/frypan gap leg), C21, C22 (gap-three-methods gap
leg), C25, C26 (side-by-side gap leg + same-open leg), C27 (gapping
candles gap leg). Each carries an ADAPTED crypto definition that keeps
the pattern's economic content (a strong move in the trend direction,
then a counter candle trading into the prior range) without requiring a
literal gap. The adapted definition is what gets counted and scored.
Label these `ADAPTED` in the results. All other 31 patterns need no
adaptation; their `adapted` flag is `false`.

Two non-gap vacuity notes (NOT labelled ADAPTED — no gap is involved,
but the leg is near-automatic in crypto and the worker should know):
- C32 (Three Identical Crows): the "opens at prior close" legs are
  near-vacuous in crypto (`O==prev C` by construction). The binding
  content is the low-close legs. See C32.
- C25/C26: the textbook "same open" leg is vacuous in crypto
  (`O[i]==C[i-1]`); the ADAPTED definition replaces it with
  similar closes/lows. See C25/C26 (these ARE labelled ADAPTED, for
  the gap leg; the same-open replacement is part of the same adaptation).

## 3. Summary table — the 40 new patterns

Format: `ID | name | n | class | trend | adapted`. Rule text is in §4.

| ID | name | n | class | trend | adapted |
|---|---|---|---|---|---|
| C01 | Breakaway (bullish) | 5 | BULL | DOWN(i) | YES |
| C02 | Breakaway (bearish) | 5 | BEAR | UP(i) | YES |
| C03 | Ladder Top | 5 | BEAR | UP(i) | no |
| C04 | Unique Three River Bottom | 3 | BULL | DOWN(i) | no |
| C05 | Three Stars in the South | 3 | BULL | DOWN(i) | no |
| C06 | Three Stars in the North | 3 | BEAR | UP(i) | no |
| C07 | On-Neck Pattern | 2 | CONT-BEAR | DOWN(i) | no |
| C08 | In-Neck Pattern | 2 | CONT-BEAR | DOWN(i) | no |
| C09 | Bullish Harami Cross | 2 | BULL | DOWN(i) | no |
| C10 | Bearish Harami Cross | 2 | BEAR | UP(i) | no |
| C11 | Long-Legged Doji | 1 | NEUT | none | no |
| C12 | Rickshaw Man | 1 | NEUT | none | no |
| C13 | Dumpling Top | 5 | BEAR | UP(i) | YES |
| C14 | Frypan Bottom | 5 | BULL | DOWN(i) | YES |
| C15 | Matching Low | 2 | BULL | DOWN(i) | no |
| C16 | Matching High | 2 | BEAR | UP(i) | no |
| C17 | Opening White Marubozu | 1 | BULL | none | no |
| C18 | Closing White Marubozu | 1 | BULL | none | no |
| C19 | Opening Black Marubozu | 1 | BEAR | none | no |
| C20 | Closing Black Marubozu | 1 | BEAR | none | no |
| C21 | Upside Gap Three Methods | 3 | CONT-BULL | UP(i) | YES |
| C22 | Downside Gap Three Methods | 3 | CONT-BEAR | DOWN(i) | YES |
| C23 | Bullish Tri-Star | 3 | BULL | DOWN(i) | no |
| C24 | Bearish Tri-Star | 3 | BEAR | UP(i) | no |
| C25 | Bullish Side-by-Side White Lines | 3 | CONT-BULL | UP(i) | YES |
| C26 | Bearish Side-by-Side White Lines | 3 | CONT-BEAR | DOWN(i) | YES |
| C27 | Two Black Gapping Candles | 3 | CONT-BEAR | DOWN(i) | YES |
| C28 | Bearish Meeting Lines | 2 | BEAR | UP(i) | no |
| C29 | High-Wave Candle | 1 | NEUT | none | no |
| C30 | Long White Line | 1 | BULL | none | no |
| C31 | Long Black Line | 1 | BEAR | none | no |
| C32 | Three Identical Crows | 3 | BEAR | UP(i) | no |
| C33 | White Hammer | 1 | BULL | DOWN(i) | no |
| C34 | Black Hammer | 1 | BULL | DOWN(i) | no |
| C35 | White Inverted Hammer | 1 | BULL | DOWN(i) | no |
| C36 | Black Shooting Star | 1 | BEAR | UP(i) | no |
| C37 | Bullish Engulfing — Long | 2 | BULL | none | no |
| C38 | Bearish Engulfing — Long | 2 | BEAR | none | no |
| C39 | Piercing Line — Deep | 2 | BULL | DOWN(i) | no |
| C40 | Dark Cloud Cover — Deep | 2 | BEAR | UP(i) | no |

Class tally: BULL 15, BEAR 15, CONT-BULL 2, CONT-BEAR 5, NEUT 3. Total 40.

## 4. Definitions (one section per pattern)

`med20(k)` = median body of the 20 candles before `k` (as in phase 9 §0).
All indices are relative to completion candle `i`. Where a rule says
"body inside [a,b]", implement as `min(O,C) >= a` AND `max(O,C) <= b`.

### C01 — Breakaway (bullish) | 5 candles | BULL | DOWN(i) | ADAPTED
- `LONG(i-4)` bearish: `C[i-4] < O[i-4]`.
- `i-3` bearish, `C[i-3] < C[i-4]`, `L[i-3] < L[i-4]`.
  ADAPTED gap-down leg: the textbook gap down (`O[i-3] < L[i-4]`) is
  impossible in crypto; "extends below the prior low" is the adapted
  content. `strict_gap_n = 0`.
- `i-2` bearish, `SMALL(i-2)`, `C[i-2] < C[i-3]`.
- `i-1` bullish: `C[i-1] > O[i-1]`.
- `i` `LONG(i)` bullish, `C[i] > (O[i-4] + C[i-4]) / 2` (closes above
  the midpoint of the first candle's body — recovers at least half the
  breakaway).
- UNCERTAINTY (flagged, not resolved): Nison's breakaway description is
  qualitative about how far the fifth candle must recover; the
  midpoint-of-first-body threshold is this contract's operationalisation.
  If it never fires, that threshold — not the pattern family — is the
  first suspect.

### C02 — Breakaway (bearish) | 5 candles | BEAR | UP(i) | ADAPTED
Mirror of C01.
- `LONG(i-4)` bullish: `C[i-4] > O[i-4]`.
- `i-3` bullish, `C[i-3] > C[i-4]`, `H[i-3] > H[i-4]`. ADAPTED gap-up
  leg (textbook `O[i-3] > H[i-4]` impossible). `strict_gap_n = 0`.
- `i-2` bullish, `SMALL(i-2)`, `C[i-2] > C[i-3]`.
- `i-1` bearish: `C[i-1] < O[i-1]`.
- `i` `LONG(i)` bearish, `C[i] < (O[i-4] + C[i-4]) / 2`.
- Same midpoint operationalisation uncertainty as C01.

### C03 — Ladder Top | 5 candles | BEAR | UP(i)
Bearish mirror of B20 (Ladder Bottom). B20 covers the bullish version
only; this is the distinct mirror, not a duplicate.
- `LONG` bullish for `i-4`, `i-3`, `i-2` (each `C > O` and `LONG`).
- `SMALL(i-1)`, either colour.
- `LONG(i)` bearish: `C[i] < O[i]` and `LONG(i)`.

### C04 — Unique Three River Bottom | 3 candles | BULL | DOWN(i)
- `LONG(i-2)` bearish: `C[i-2] < O[i-2]`.
- `i-1` bearish, `L[i-1] < L[i-2]` (new low), `W(i-1) >= B(i-1)`
  (long lower shadow — hammer-like second candle). No `SMALL`
  requirement on `i-1` (Nison's second candle is a black candle with a
  long lower shadow, not necessarily small-bodied).
- `i` `SMALL(i)` bullish: `C[i] > O[i]`; `C[i] > C[i-1]` (close above
  the second candle's close); `L[i] >= L[i-1]` (the low holds).
- UNCERTAINTY (flagged): the `L[i] >= L[i-1]` ("low holds") leg is this
  contract's operationalisation of Nison's "small white body near the
  low"; Nison's text does not state it as a hard inequality. If it
  never fires, that leg is the first suspect.

### C05 — Three Stars in the South | 3 candles | BULL | DOWN(i)
- `LONG(i-2)` bearish.
- `i-1` bearish, `L[i-1] < L[i-2]` (new low), body inside the first
  candle's range: `O[i-1] >= L[i-2]`, `C[i-1] >= L[i-2]`,
  `H[i-1] <= H[i-2]`.
- `i` bearish, `SMALL(i)`, `L[i] > L[i-1]` (higher low), body inside
  the second candle's range: `O[i] >= L[i-1]`, `C[i] >= L[i-1]`,
  `O[i] <= H[i-1]`, `C[i] <= H[i-1]`.

### C06 — Three Stars in the North | 3 candles | BEAR | UP(i)
Mirror of C05.
- `LONG(i-2)` bullish.
- `i-1` bullish, `H[i-1] > H[i-2]` (new high), body inside the first
  candle's range: `O[i-1] <= H[i-2]`, `C[i-1] <= H[i-2]`,
  `L[i-1] >= L[i-2]`.
- `i` bullish, `SMALL(i)`, `H[i] < H[i-1]` (lower high), body inside
  the second candle's range: `O[i] <= H[i-1]`, `C[i] <= H[i-1]`,
  `O[i] >= L[i-1]`, `C[i] >= L[i-1]`.

### C07 — On-Neck Pattern | 2 candles | CONT-BEAR | DOWN(i)
- `LONG(i-1)` bearish.
- `i` `SMALL(i)` bullish, closing at the prior candle's low ("on the
  neck"): `|C[i] - L[i-1]| <= 0.1 * R(i-1)`, `R(i-1) > 0`.
- Distinct from C08 (close just inside the body) and from A22
  Thrusting (close anywhere below the midpoint): here the close is AT
  the prior low, i.e. below the prior close.

### C08 — In-Neck Pattern | 2 candles | CONT-BEAR | DOWN(i)
- `LONG(i-1)` bearish.
- `i` `SMALL(i)` bullish, closing just inside the prior body:
  `C[i-1] < C[i] <= C[i-1] + 0.25 * B(i-1)` (penetration at most 25%
  of the prior body).
- OVERLAP NOTE: C08 is a strict subset of A22 (Thrusting), which
  allows any close between the prior close and the midpoint. The two
  must be scored separately; do NOT merge. The subset relation is a
  validation check: `n(C08) <= n(A22)` on every timeframe/scope.

### C09 — Bullish Harami Cross | 2 candles | BULL | DOWN(i)
- `LONG(i-1)` bearish.
- `DOJI(i)`, with the doji body inside the prior body:
  `min(O[i], C[i]) >= C[i-1]` AND `max(O[i], C[i]) <= O[i-1]`.
- Strict subset of B05 (Bullish Harami), which allows any small
  non-doji body: `n(C09) <= n(B05)`. The doji (vs merely small) is the
  whole distinction — do not relax it to `SMALL`.

### C10 — Bearish Harami Cross | 2 candles | BEAR | UP(i)
Mirror of C09.
- `LONG(i-1)` bullish.
- `DOJI(i)`, body inside the prior body: `min(O[i], C[i]) >= O[i-1]`
  AND `max(O[i], C[i]) <= C[i-1]`.
- Strict subset of S09 (Bearish Harami): `n(C10) <= n(S09)`.

### C11 — Long-Legged Doji | 1 candle | NEUT | none
- `DOJI(i)`, `U(i) >= 0.4 * R(i)`, `W(i) >= 0.4 * R(i)`, `R(i) > 0`
  (both wicks long — at least 40% of the range each).
- Report `P(up)` and `P(down)` separately (NEUT, per §1). Subset of
  A01 (standard Doji): `n(C11) <= n(A01)`.

### C12 — Rickshaw Man | 1 candle | NEUT | none
- `DOJI(i)`, `U(i) >= 0.35 * R(i)`, `W(i) >= 0.35 * R(i)`,
  body centred in the range:
  `|(O[i] + C[i]) / 2 - (H[i] + L[i]) / 2| <= 0.1 * R(i)`, `R(i) > 0`.
- Report `P(up)` and `P(down)` separately (NEUT, per §1).
- OVERLAP NOTE: C12 is a subset of C11 except at the boundary
  (0.35 vs 0.40 wick thresholds plus the centring leg); expect
  `n(C12)` close to but not necessarily `<= n(C11)` — check, do not
  assume. Both are subsets of A01.

### C13 — Dumpling Top | 5 candles | BEAR | UP(i) | ADAPTED
- `LONG(i-4)` bullish.
- `i-3`, `i-2`, `i-1` each `SMALL`, any colour; their closes clustered:
  `max(C[i-3], C[i-2], C[i-1]) - min(C[i-3], C[i-2], C[i-1]) <= 0.4 * R(i-4)`,
  `R(i-4) > 0`.
- Rounded top: the middle high is the peak: `H[i-2] >= H[i-3]` AND
  `H[i-2] >= H[i-1]`.
- `i` `LONG(i)` bearish, `C[i] < min(C[i-3], C[i-2], C[i-1])`
  (closes below the whole small-body cluster).
  ADAPTED gap-down leg: the textbook long black candle gaps down from
  the small bodies; the gap is replaced by "closes below the cluster".
  `strict_gap_n = 0`.
- OVERLAP NOTE vs A14 (Tower Top): Tower Top has the same 5-candle
  skeleton but NO arc condition and NO breakout-close condition. A
  Dumpling Top is therefore a subset of Tower Top EXCEPT that C13
  allows any-colour middle candles while A14 also allows any-colour
  small bodies — check `n(C13) <= n(A14)`; if it fails, the
  implementation is wrong.

### C14 — Frypan Bottom | 5 candles | BULL | DOWN(i) | ADAPTED
Mirror of C13.
- `LONG(i-4)` bearish.
- `i-3`, `i-2`, `i-1` each `SMALL`, any colour; closes clustered:
  `max(C[i-3], C[i-2], C[i-1]) - min(C[i-3], C[i-2], C[i-1]) <= 0.4 * R(i-4)`,
  `R(i-4) > 0`.
- Rounded bottom: the middle low is the trough: `L[i-2] <= L[i-3]`
  AND `L[i-2] <= L[i-1]`.
- `i` `LONG(i)` bullish, `C[i] > max(C[i-3], C[i-2], C[i-1])`.
  ADAPTED gap-up leg (textbook gap up replaced by "closes above the
  cluster"). `strict_gap_n = 0`.
- OVERLAP NOTE vs A13 (Tower Bottom): same subset relation as C13/A14;
  check `n(C14) <= n(A13)`.

### C15 — Matching Low | 2 candles | BULL | DOWN(i)
- Both bearish: `C[i-1] < O[i-1]`, `C[i] < O[i]`.
- Equal closes: `|C[i] - C[i-1]| <= 0.1 * B(i-1)`, `B(i-1) > 0`.
- `L[i] <= L[i-1]` (second candle reaches at least as low).
- Distinct from A18 (Stick Sandwich: 3 candles, bearish-bullish-
  bearish) and from B21 (Meeting Lines: LONG + LONG, opposite colours,
  equal closes). Matching Low is 2 candles, same colour, no LONG
  requirement.

### C16 — Matching High | 2 candles | BEAR | UP(i)
Mirror of C15.
- Both bullish: `C[i-1] > O[i-1]`, `C[i] > O[i]`.
- Equal closes: `|C[i] - C[i-1]| <= 0.1 * B(i-1)`, `B(i-1) > 0`.
- `H[i] >= H[i-1]` (second candle reaches at least as high).

### C17 — Opening White Marubozu | 1 candle | BULL | none
- `C[i] > O[i]`, `B(i) >= 0.9 * R(i)`, `R(i) > 0`.
- No lower shadow (opens at the low): `O(i) - L(i) <= 0.05 * R(i)`.
- Has an upper shadow (does NOT close at the high):
  `H(i) - C(i) >= 0.05 * R(i)`.
- Essentially disjoint from A04 (White Marubozu, `B >= 0.95*R` with
  both shadows ~0): a candle meeting C17 with `B >= 0.95*R` would need
  `U + W <= 0.05*R` while `U >= 0.05*R` and `W <= 0.05*R`, i.e. only
  the exact boundary. Do not merge with A04.

### C18 — Closing White Marubozu | 1 candle | BULL | none
- `C[i] > O[i]`, `B(i) >= 0.9 * R(i)`, `R(i) > 0`.
- No upper shadow (closes at the high): `H(i) - C(i) <= 0.05 * R(i)`.
- Has a lower shadow (does NOT open at the low):
  `O(i) - L(i) >= 0.05 * R(i)`.

### C19 — Opening Black Marubozu | 1 candle | BEAR | none
- `C[i] < O[i]`, `B(i) >= 0.9 * R(i)`, `R(i) > 0`.
- No upper shadow (opens at the high): `H(i) - O(i) <= 0.05 * R(i)`.
- Has a lower shadow (does NOT close at the low):
  `C(i) - L(i) >= 0.05 * R(i)`.

### C20 — Closing Black Marubozu | 1 candle | BEAR | none
- `C[i] < O[i]`, `B(i) >= 0.9 * R(i)`, `R(i) > 0`.
- No lower shadow (closes at the low): `C(i) - L(i) <= 0.05 * R(i)`.
- Has an upper shadow (does NOT open at the high):
  `H(i) - O(i) >= 0.05 * R(i)`.

### C21 — Upside Gap Three Methods | 3 candles | CONT-BULL | UP(i) | ADAPTED
- `LONG(i-2)` bullish.
- `LONG(i-1)` bullish, `C[i-1] > H[i-2]` (ADAPTED gap-up leg:
  textbook `O[i-1] > H[i-2]` is impossible; "closes beyond the prior
  high" is the adapted content). `strict_gap_n = 0`.
- `i` bearish, opening inside the second body and closing inside the
  first body: `O[i] >= O[i-1]` AND `O[i] <= C[i-1]`; `C[i] >= O[i-2]`
  AND `C[i] <= C[i-2]`.

### C22 — Downside Gap Three Methods | 3 candles | CONT-BEAR | DOWN(i) | ADAPTED
Mirror of C21.
- `LONG(i-2)` bearish.
- `LONG(i-1)` bearish, `C[i-1] < L[i-2]` (ADAPTED gap-down leg).
  `strict_gap_n = 0`.
- `i` bullish, opening inside the second body and closing inside the
  first body: `O[i] <= O[i-1]` AND `O[i] >= C[i-1]`; `C[i] <= O[i-2]`
  AND `C[i] >= C[i-2]`.

### C23 — Bullish Tri-Star | 3 candles | BULL | DOWN(i)
- `DOJI(i-2)`, `DOJI(i-1)`, `DOJI(i)` (three consecutive doji).
- Middle doji lowest: `L[i-1] < L[i-2]` AND `L[i-1] < L[i]`.
- Distinct from A07 (Morning Doji Star: long + doji + long) — Tri-Star
  is three doji with no LONG candles.

### C24 — Bearish Tri-Star | 3 candles | BEAR | UP(i)
Mirror of C23.
- `DOJI(i-2)`, `DOJI(i-1)`, `DOJI(i)`.
- Middle doji highest: `H[i-1] > H[i-2]` AND `H[i-1] > H[i]`.

### C25 — Bullish Side-by-Side White Lines | 3 candles | CONT-BULL | UP(i) | ADAPTED
- `LONG(i-2)` bullish.
- `i-1` `LONG(i-1)` bullish, `C[i-1] > H[i-2]` (ADAPTED gap-up leg:
  textbook `O[i-1] > H[i-2]` impossible). `strict_gap_n = 0`.
- `i` bullish, side by side with `i-1` at a similar level:
  `|C[i] - C[i-1]| <= 0.25 * R(i-1)`, `L[i] >= L[i-1] - 0.1 * R(i-1)`,
  `R(i-1) > 0`.
- The textbook "same open" leg is vacuous in crypto (`O[i] == C[i-1]`
  by construction, so "O[i] == O[i-1]" would just demand `i-1` be a
  doji) and is NOT used; similar closes/lows are the adapted content.

### C26 — Bearish Side-by-Side White Lines | 3 candles | CONT-BEAR | DOWN(i) | ADAPTED
Mirror of C25 (two white lines in a downtrend = bearish continuation).
- `LONG(i-2)` bearish.
- `i-1` bullish, `C[i-1] < L[i-2]` (ADAPTED gap-down leg).
  `strict_gap_n = 0`.
- `i` bullish, side by side with `i-1`: `|C[i] - C[i-1]| <= 0.25 * R(i-1)`,
  `H[i] <= H[i-1] + 0.1 * R(i-1)`, `R(i-1) > 0`.
- Same "same open" vacuity note as C25.

### C27 — Two Black Gapping Candles | 3 candles | CONT-BEAR | DOWN(i) | ADAPTED
- `LONG(i-2)` bearish.
- `i-1` bearish, `C[i-1] < L[i-2]` (ADAPTED gap-down leg: textbook
  `O[i-1] < L[i-2]` impossible). `strict_gap_n = 0`.
- `i` bearish, `C[i] < C[i-1]`, `L[i] < L[i-1]` (second gap-down
  candle makes a lower close and a lower low).
- Distinct from A10 (Downside Tasuki Gap: third candle is bullish) and
  from S03 (Three Black Crows: opens inside prior bodies, no
  below-prior-low closes).

### C28 — Bearish Meeting Lines | 2 candles | BEAR | UP(i)
Bearish mirror of B21 (Meeting Lines). B21 covers the bullish version
only; this is the distinct mirror, not a duplicate.
- `LONG(i-1)` bullish; `LONG(i)` bearish;
  `|C[i] - C[i-1]| <= 0.1 * B(i-1)`, `B(i-1) > 0`.
- NOTE: Meeting Lines use the same CLOSE, which is meaningful in
  crypto — unlike Separating Lines (B17/A17), whose "same open" leg is
  vacuous. No adaptation needed.

### C29 — High-Wave Candle | 1 candle | NEUT | none
- `SMALL(i)`, `U(i) >= 2 * max(B(i), eps)`,
  `W(i) >= 2 * max(B(i), eps)`.
- Report `P(up)` and `P(down)` separately (NEUT, per §1).
- Strict subset of A03 (Spinning Top: `U >= B`, `W >= B`):
  `n(C29) <= n(A03)`. The 2x (vs 1x) wick multiple is the whole
  distinction.

### C30 — Long White Line | 1 candle | BULL | none
- `LONG(i)`, `C[i] > O[i]`.
- UNCERTAINTY (flagged): this is the weakest definition in the set —
  a single LONG bullish candle with no trend, wick, or follow-through
  condition. It is included because Bulkowski lists the long white
  line as a pattern in its own right, but expect a very large `n` and
  a rate at base. If the testing worker finds it degenerate (e.g. it
  fires on a large fraction of all bars), report that rather than
  redefining it.

### C31 — Long Black Line | 1 candle | BEAR | none
- `LONG(i)`, `C[i] < O[i]`.
- Same weakness flag as C30 (mirror).

### C32 — Three Identical Crows | 3 candles | BEAR | UP(i)
- `C < O` for `i-2`, `i-1`, `i`; each `LONG`.
- Opens at the prior close: `|O[i-1] - C[i-2]| <= 0.1 * B(i-2)` AND
  `|O[i] - C[i-1]| <= 0.1 * B(i-1)`, `B(i-2) > 0`, `B(i-1) > 0`.
  VACUITY NOTE: in crypto `O[k] == C[k-1]` by construction, so these
  legs are near-automatic; they are kept verbatim (not dropped) so the
  definition stays faithful to Bulkowski, but the binding content in
  crypto is the next leg.
- Each closes in the lower 10% of its range: `C[k] - L[k] <= 0.1 * R[k]`
  for `k = i-2, i-1, i`, `R[k] > 0`.
- Closes descending: `C[i-1] < C[i-2]`, `C[i] < C[i-1]`.
- Distinct from S03 (Three Black Crows): S03 requires opens inside
  the prior body and `U <= B` per candle; C32 requires closes in the
  lower 10% of the range and does NOT require `U <= B`. Neither is a
  subset of the other — check the overlap, do not assume it.

### C33 — White Hammer | 1 candle | BULL | DOWN(i)
- `SMALL(i)`, `W(i) >= 2 * max(B(i), eps)`, `U(i) <= B(i)`,
  `C[i] > O[i]` (white body).
- Colour partition of B02 (Hammer, colour-blind in phase 9):
  `n(C33) + n(C34) = n(B02)` on every timeframe/scope. If the sum does
  not match B02 exactly, the implementation is wrong.

### C34 — Black Hammer | 1 candle | BULL | DOWN(i)
- `SMALL(i)`, `W(i) >= 2 * max(B(i), eps)`, `U(i) <= B(i)`,
  `C[i] < O[i]` (black body).
- Colour partition of B02 with C33 (see C33). A black hammer is still
  classed BULL (Nison: hammer colour matters less than shape; the
  black version is the weaker of the two — the test, not the
  definition, decides whether that weakness shows).

### C35 — White Inverted Hammer | 1 candle | BULL | DOWN(i)
- `SMALL(i)`, `U(i) >= 2 * max(B(i), eps)`, `W(i) <= B(i)`,
  `C[i] > O[i]` (white body).
- Colour partition of B07 (Inverted Hammer, colour-blind in phase 9)
  with its unpicked mirror (Black Inverted Hammer, see §6): C35 alone
  does NOT sum to B07; the worker must NOT expect
  `n(C35) = n(B07)`.

### C36 — Black Shooting Star | 1 candle | BEAR | UP(i)
- `SMALL(i)`, `U(i) >= 2 * max(B(i), eps)`, `W(i) <= B(i)`,
  `C[i] < O[i]` (black body).
- Colour partition of S08 (Shooting Star, colour-blind in phase 9)
  with its unpicked mirror (White Shooting Star, see §6): C36 alone
  does NOT sum to S08.

### C37 — Bullish Engulfing — Long | 2 candles | BULL | none
- B01 conditions verbatim (v2 `<=` form) PLUS a LONG second candle:
  `C[i-1] < O[i-1]`, `C[i] > O[i]`, `O[i] <= C[i-1]`,
  `C[i] > O[i-1]`, `LONG(i)`.
- Strict subset of B01: `n(C37) <= n(B01)`.

### C38 — Bearish Engulfing — Long | 2 candles | BEAR | none
- S01 conditions verbatim (v2 `>=` form) PLUS a LONG second candle:
  `C[i-1] > O[i-1]`, `C[i] < O[i]`, `O[i] >= C[i-1]`,
  `C[i] < O[i-1]`, `LONG(i)`.
- Strict subset of S01: `n(C38) <= n(S01)`.

### C39 — Piercing Line — Deep | 2 candles | BULL | DOWN(i)
- B04 conditions with penetration past 75% of the prior body:
  `LONG(i-1)` bearish, `C[i] > O[i]`,
  `C[i] > C[i-1] + 0.75 * B(i-1)`.
- The 75% leg implies the B04 midpoint leg (`C[i] > midpoint`), so
  the midpoint is NOT listed separately — it is redundant, not dropped.
- Strict subset of B04: `n(C39) <= n(B04)`. (B04's ADAPTED note —
  strict "opens below prev close" dropped — carries over unchanged.)

### C40 — Dark Cloud Cover — Deep | 2 candles | BEAR | UP(i)
- S17 conditions with penetration past 75% down the prior body:
  `LONG(i-1)` bullish, `C[i] < O[i]`, `H(i) > H(i-1)` (ADAPTED
  "opens above prior high", as in S17),
  `C[i] < O[i-1] + 0.25 * B(i-1)`.
- The 75% leg implies the S17 midpoint leg (`C[i] < midpoint`), so
  the midpoint is NOT listed separately — redundant, not dropped.
- Strict subset of S17: `n(C40) <= n(S17)`.

## 5. Source mapping

`Nison` = Steve Nison, *Japanese Candlestick Charting Techniques* (and
the Bulkowski/Nison canon as summarised in standard references).
`Bulkowski` = Thomas Bulkowski, *Encyclopedia of Chart Patterns* /
candlestick reference (thepatternsite.com). `Groww` = the Groww
candlestick-patterns list used for the phase-9 38 (none of the 40 come
from Groww — all 40 are canon additions beyond that list).

| ID | name | source |
|---|---|---|
| C01 | Breakaway (bullish) | Nison + Bulkowski |
| C02 | Breakaway (bearish) | Nison + Bulkowski |
| C03 | Ladder Top | Nison + Bulkowski |
| C04 | Unique Three River Bottom | Nison |
| C05 | Three Stars in the South | Nison + Bulkowski |
| C06 | Three Stars in the North | Nison + Bulkowski |
| C07 | On-Neck Pattern | Nison + Bulkowski |
| C08 | In-Neck Pattern | Nison + Bulkowski |
| C09 | Bullish Harami Cross | Nison + Bulkowski |
| C10 | Bearish Harami Cross | Nison + Bulkowski |
| C11 | Long-Legged Doji | Nison + Bulkowski |
| C12 | Rickshaw Man | Nison + Bulkowski |
| C13 | Dumpling Top | Nison + Bulkowski |
| C14 | Frypan Bottom | Nison + Bulkowski |
| C15 | Matching Low | Nison + Bulkowski |
| C16 | Matching High | Nison + Bulkowski |
| C17 | Opening White Marubozu | Nison + Bulkowski |
| C18 | Closing White Marubozu | Nison + Bulkowski |
| C19 | Opening Black Marubozu | Nison + Bulkowski |
| C20 | Closing Black Marubozu | Nison + Bulkowski |
| C21 | Upside Gap Three Methods | Nison + Bulkowski |
| C22 | Downside Gap Three Methods | Nison + Bulkowski |
| C23 | Bullish Tri-Star | Nison + Bulkowski |
| C24 | Bearish Tri-Star | Nison + Bulkowski |
| C25 | Bullish Side-by-Side White Lines | Nison + Bulkowski |
| C26 | Bearish Side-by-Side White Lines | Nison + Bulkowski |
| C27 | Two Black Gapping Candles | Nison |
| C28 | Bearish Meeting Lines | Nison |
| C29 | High-Wave Candle | Nison + Bulkowski |
| C30 | Long White Line | Bulkowski |
| C31 | Long Black Line | Bulkowski |
| C32 | Three Identical Crows | Bulkowski |
| C33 | White Hammer | Bulkowski (colour significance) + Nison |
| C34 | Black Hammer | Bulkowski (colour significance) + Nison |
| C35 | White Inverted Hammer | Bulkowski (colour significance) + Nison |
| C36 | Black Shooting Star | Bulkowski (colour significance) + Nison |
| C37 | Bullish Engulfing — Long | Bulkowski |
| C38 | Bearish Engulfing — Long | Bulkowski |
| C39 | Piercing Line — Deep | Nison (deep penetration) + Bulkowski |
| C40 | Dark Cloud Cover — Deep | Nison (deep penetration) + Bulkowski |

## 6. Candidates considered and DROPPED (with reasons)

Dropped as duplicates of the existing 60 (checked against the full
list in §7):
- **Concealed / Concealing Baby Swallow** — duplicate of B15
  (Concealing Baby Swallow). Same pattern, spelling variant only.
- **Stalled Pattern** — same pattern as A16 (Deliberation (Stalled)).
  A16 already covers it under its alias.
- **Morning Doji Star / Evening Doji Star** — A07 / A08.
- **Bullish / Bearish Abandoned Baby (variants)** — B09 / S11. No
  canonical variant distinct from the phase-9 definitions exists.
- **Upside / Downside Tasuki Gap (variants)** — A09 / A10.
- **Bullish / Bearish Kicker (variants)** — B12 / S13.
- **Bullish / Bearish Belt Hold** — B18 / S02.
- **Stick Sandwich** — A18.
- **Homing Pigeon** — A11.
- **Tweezer Top / Tweezer Bottom** — S12 / B13.
- **Tower Top / Tower Bottom** — A14 / A13.
- **Bullish / Bearish Separating Lines** — B17 / A17.
- **Rising / Falling Window** — A19 / A20.
- **Bullish / Bearish Doji Star** — A21 / S10.
- **Dragonfly Doji / Gravestone Doji** — B08 / A02.
- **Doji (standard) / Spinning Top** — A01 / A03.
- **White / Black Marubozu (full)** — A04 / A05. (Opening/Closing
  Marubozu, C17–C20, are the distinct one-shadow variants.)
- **Upside Gap Two Crows / Two Crows** — S06 / A12.
- **Rising / Falling Three Methods, Mat Hold (both)** — B14 / A06 /
  B16 / S16.
- **Three-Line Strike (both)** — B19 / S04.
- **Advance Block** — A15.
- **Thrusting Pattern** — A22. (In-Neck, C08, is kept as a strict
  subset with a 25% penetration cap — different rule, not a re-listing.)
- **Three White Soldiers / Three Black Crows** — B06 / S03.
- **Counterattack Lines (both)** — synonym of Meeting Lines (B21 /
  C28) in Nison/Bulkowski: two long opposite candles, second closing
  at the first's close. A separate entry would double-count the same
  rule. Dropped, not redefined.
- **Three White Soldiers — relaxed / identical-soldiers variant** —
  no canonical distinct soldiers variant exists beyond B06. (The
  crows side HAS a canonical distinct variant — Three Identical Crows,
  C32 — but the canon lists no mirror "identical soldiers" entry;
  inventing one would not be a canon pattern.) Dropped rather than
  invented.
- **Hammer / Hanging Man (generic), Shooting Star / Inverted Hammer
  (generic)** — B02 / S05 / S08 / B07. Colour splits C33–C36 are the
  distinct variants; the generic forms stay in the 60.

Dropped as unimplementable / out of scope for a fixed-n definition:
- **Three Mountains / Three Rivers, Rounding Bottom / Top** — larger
  chart structures with no fixed candle count and no exact body/wick
  rule in the canon. Cannot be written as a fixed-n contract without
  inventing thresholds. Dropped.
- **Four-Price Doji** — requires `R == 0` (O=H=L=C). The §0 DOJI
  primitive requires `R > 0`, and a zero-range candle satisfies no
  shape rule under the contract. Expected n ≈ 0 at every timeframe.
  Dropped rather than carving an exception into §0.
- **Hikkake Pattern** — not in the Nison/Bulkowski canon; its textbook
  form needs an inside bar plus a confirmation bar AFTER completion
  (lookahead). Dropped.
- **White / Black Hanging Man, Black Inverted Hammer, White Shooting
  Star** (the other four colour splits) — valid partitions of S05 /
  B07 / S08, but the set is capped at 40 and only the four splits
  C33–C36 were picked (the canonically stronger colour for each shape:
  white hammer / white inverted hammer, black hammer as the weaker
  hammer, black shooting star). The other four are documented here as
  available alternates if the coordinator wants a full 8-split set in
  a future round — they are NOT in this contract and must NOT be
  scored as part of the 40.

## 7. Verification checklist (worker P0, definitions only)

Checked against all 60 existing patterns (from
`phase9/definitions.md`, confirmed against
`phase9-candlesticks-2026-11-28.md` and
`patterns-1d-3d-2026-11-28.md`):
B01 Bullish Engulfing, B02 Hammer, B03 Morning Star, B04 Piercing
Line, B05 Bullish Harami, B06 Three White Soldiers, B07 Inverted
Hammer, B08 Dragonfly Doji, B09 Bullish Abandoned Baby, B10 Three
Inside Up, B11 Three Outside Up, B12 Bullish Kicker, B13 Tweezer
Bottom, B14 Rising Three Methods, B15 Concealing Baby Swallow, B16
Mat Hold (bullish), B17 Bullish Separating Lines, B18 Bullish Belt
Hold, B19 Three-Line Strike (bullish), B20 Ladder Bottom, B21 Meeting
Lines, S01 Bearish Engulfing, S02 Bearish Belt Hold, S03 Three Black
Crows, S04 Bearish Three-Line Strike, S05 Hanging Man, S06 Upside Gap
Two Crows, S07 Evening Star, S08 Shooting Star, S09 Bearish Harami,
S10 Bearish Doji Star, S11 Bearish Abandoned Baby, S12 Tweezer Top,
S13 Bearish Kicker, S14 Three Inside Down, S15 Three Outside Down,
S16 Bearish Mat Hold, S17 Dark Cloud Cover, A01 Doji (standard), A02
Gravestone Doji, A03 Spinning Top, A04 White Marubozu, A05 Black
Marubozu, A06 Falling Three Methods, A07 Morning Doji Star, A08
Evening Doji Star, A09 Upside Tasuki Gap, A10 Downside Tasuki Gap,
A11 Homing Pigeon, A12 Two Crows, A13 Tower Bottom, A14 Tower Top,
A15 Advance Block, A16 Deliberation (Stalled), A17 Bearish Separating
Lines, A18 Stick Sandwich, A19 Rising Window, A20 Falling Window,
A21 Bullish Doji Star, A22 Thrusting Pattern.

- **Count: exactly 40** (C01–C40, IDs sequential, no gaps).
- **All 40 names distinct** from the 60 above (verified by exact-name
  comparison; the closest calls are documented in §6 and in the
  per-pattern notes: C03 is the mirror of B20, C28 the mirror of B21,
  C08 a strict subset of A22, C09/C10 strict subsets of B05/S09,
  C13/C14 arc+breakout variants of A14/A13, C32 a non-subset
  variant of S03, C33–C36 colour partitions of B02/B07/S08, C37–C40
  strict subsets of B01/S01/B04/S17 — none shares a name or a rule
  with any of the 60).
- **Only §0 primitives used:** `LONG` / `SMALL` / `DOJI`, `B`, `R`,
  `U`, `W`, `O/H/L/C`, `UP(i)` / `DOWN(i)`, `med20`, `eps`. No volume,
  no indicator, no external series. Every rule references candles
  `<= i` only (max lookback `i-4`; `LONG` reads 20 candles before its
  own index, all `<= i`).
- **Every gap-dependent pattern has an ADAPTED definition:** C01, C02,
  C13, C14, C21, C22, C25, C26, C27 (9 patterns) — each states the
  textbook gap leg, why it is impossible, and the adapted replacement,
  and requires `strict_gap_n` to be reported.
- **Subset/partition validation checks for the testing worker**
  (must hold on every timeframe/scope; a violation means the
  implementation is wrong, not the definition):
  `n(C08) <= n(A22)`; `n(C09) <= n(B05)`; `n(C10) <= n(S09)`;
  `n(C11) <= n(A01)`; `n(C12) <= n(A01)`; `n(C13) <= n(A14)`;
  `n(C14) <= n(A13)`; `n(C29) <= n(A03)`;
  `n(C33) + n(C34) = n(B02)` (exact partition);
  `n(C37) <= n(B01)`; `n(C38) <= n(S01)`; `n(C39) <= n(B04)`;
  `n(C40) <= n(S17)`.
- **Uncertainties the testing worker must NOT silently resolve**
  (flagged in §4, repeated here): C01/C02 fifth-candle midpoint
  recovery threshold (operationalisation of qualitative text); C04
  "low holds" leg (`L[i] >= L[i-1]`); C30/C31 single-LONG-candle
  weakness (expect large n, rate at base); C32 open legs near-vacuous
  in crypto (binding content is the low closes). If any of these
  patterns never fires, report the count (0) and the suspect leg —
  do not loosen the definition to make it fire.

## 8. Output schema (testing worker)

Mirror phase 9 §5, with IDs C01–C40 in place of B/S/A IDs and this
file as the definitions contract. Results file:
`~/workspace/gate-scanner/research/book-200coin-1000day/patterns/results_<tf>.json`
with the same shape as `phase9/results_<tf>.json` (`adapted` per
pattern from §3, `strict_gap_n` for the 9 ADAPTED patterns), plus a
short write-up `worker_<tf>.md` (bar counts, the open==prev-close
check, top 5 / bottom 5 by (positive rate − base rate) with n, any
pattern with (positive − base) >= 5pp and n>=100, and the §7
subset/partition validation results).
