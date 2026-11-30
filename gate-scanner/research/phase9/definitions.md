# Phase 9 — 60 candlestick patterns: FIXED DEFINITIONS

**This file is the contract.** Every worker implements exactly these rules.
No worker may change a threshold, add a trend filter, or "improve" a
definition mid-run. If a rule is unimplementable, report it and drop the
pattern — do not improvise.

## 0. Primitives and conventions

Per candle `i` (arrays O,H,L,C, V unused): body `B=|C-O|`, range `R=H-L`,
upper wick `U=H-max(O,C)`, lower wick `W=min(O,C)-L`.
Bullish candle: `C>O`. Bearish candle: `C<O`.

- `LONG(k)`: `B[k] >= 2 * median(B of the 20 candles before k)`. (Scale-free "long body".)
- `SMALL(k)`: `B[k] <= R[k]/3`. (Census convention.)
- `DOJI(k)`: `B[k] <= 0.10 * R[k]` and `R[k] > 0`.
- Trend context (where a rule requires it) is evaluated at the **completion
  candle `i`**: `UP(i)` iff `C[i-1] > C[i-6]`; `DOWN(i)` iff `C[i-1] < C[i-6]`.
  This is exactly the census convention (`trigger-bigmove/trigger.py`).
- A pattern "completes" at candle `i` = its LAST candle. All conditions use
  candles with index `<= i` only (no lookahead).
- Multi-candle patterns overlap freely; each pattern is evaluated
  independently. A candle may complete several patterns at once.
- `eps`: use `1e-12` relative guards; a zero-range candle (`R==0`) satisfies
  no shape rule that divides by `R` (guard `R>0`).

## 1. Outcome and base rate (fixed before running)

- **Primary outcome**: sign of `C[i+4] - C[i]` (close 4 bars after completion
  vs close of the completion candle). Up if `> 0`, down if `< 0`, tie
  (exactly 0) counts as NEITHER (excluded from both numerator and
  denominator of the positive rate, but counted in `n_ties`).
- **Secondary outcome**: sign of `C[i+1] - C[i]`.
- **Positive result** per pattern direction class:
  - `BULL` (bullish reversal): positive = up.
  - `BEAR` (bearish reversal): positive = down.
  - `CONT-BULL` (bullish continuation): positive = up.
  - `CONT-BEAR` (bearish continuation): positive = down.
  - `NEUT` (doji, spinning top — predicts indecision, not direction):
    report `P(up)` and `P(down)` separately; there is no "positive".
- **Base rate** (every cell): unconditional `P(up)` over the same forward
  window (4-bar and 1-bar) on the same timeframe/scope. For a BEAR pattern
  the comparable base is `P(down) = 1 - P(up)` (ties excluded the same way).
- **Occurrences with no outcome**: patterns completing in the last 4 bars
  (or last 1 bar) have no primary (or secondary) outcome — they count in
  `n` (occurrences) but not in the outcome denominators. Report `n`,
  `n_4bar`, `n_1bar` separately.
- **n>=100 rule**: below 100 occurrences, report the count and NO rate claim.
- **Split-sample**: for any pattern with (positive rate - base rate) >= 5pp
  AND n>=100, report first-70% / last-30% (by time) positive rates too.

## 2. Gap patterns — structural note (READ THIS)

Crypto trades 24/7. In Binance klines `open[i]` is (up to data noise) exactly
`close[i-1]`. Therefore a strict stock-market gap — `open[i] > high[i-1]`
(gap up) or `open[i] < low[i-1]` (gap down) — is **structurally impossible**.
Every worker MUST measure this first: count bars where
`open[i] != close[i-1]` (exact float equality) per coin/timeframe and report
it. If (as expected) that count is ~0, then:

- The **strict-gap count is 0 by construction** for: Rising/Falling Window,
  Upside/Downside Tasuki Gap, Bullish/Bearish Abandoned Baby,
  Bullish/Bearish Kicker, Upside Gap Two Crows, Bearish/Bullish Doji Star
  (gap leg), Dark Cloud Cover (gap leg), Separating Lines (same-open leg).
  Report `strict_gap_n = 0` with the one-line explanation. A zero here is a
  finding about crypto market structure, not a pattern failure.
- Each gap pattern below carries an **ADAPTED** crypto definition that keeps
  the pattern's economic content (a strong move in the trend direction, then
  a counter candle trading into the prior range) without requiring a literal
  gap. The adapted definition is what gets counted and scored. Label gap
  patterns `ADAPTED` in the results.

## 2a. AMENDMENT v2 (2026-11-28, coordinator-issued — verified by direct test)

Two corrections to the contract above, both verified by running the code on
BTC 15m (see `/tmp/ms_check.py`, `/tmp/ms_check2.py`):

1. **Engulfing / open-inside-body legs use `<=`, not `<`.** In Binance
   klines `open[i]` equals `close[i-1]` up to one-tick quantization, so a
   strict `<` on the open leg turns it into a one-tick lottery: strict
   bullish engulfing counts 2,089 vs loose (<=) 7,499 on BTC 15m, and the
   census reported 7,363 — the census used the loose form (window-adjusted
   loose = 7,361, matches within 0.3%). The affected rules are B01, S01
   (engulfing open leg), B11, S15 (engulfing leg inside Three Outside),
   B06, S03 (open-inside-prior-body legs: inclusive bounds `[O,C]`, not
   open interval `(O,C)`). All workers MUST use `<=` for these legs.
   Rationale: the standard definition is "the body completely engulfs the
   prior body" — bodies sharing an endpoint still engulf.
2. **§4 gate for B03/S07 (Morning/Evening Star 569/570) is STRUCK.**
   The census star counts are NOT reproducible from the published
   `trigger.py` function (verbatim: 2,675/2,721 on BTC 15m; 2,621/2,663 on
   the census window). Tested variants (+LONG first candle: 493/434; +LONG
   + close-above-open: 173/152; DOJI middle: 732) — none recovers 569/570.
   The census used a stricter star definition that is not on file. B03/S07
   keep the contract definition (trigger.py version) and are reported as
   measured. The remaining §4 validations stand, with the window note:
   the census window is the FIRST 76,896 bars (ends ~2026-11-10); the
   current data has 78,336 bars. Compare counts window-adjusted (×0.9816)
   or truncated to the first 76,896 bars.

Format: `ID | name | class | trend | rule` (rule uses candles `i-4..i`).
`LONG/SMALL/DOJI` as in section 0. `med20(k)` = median body of 20 candles
before `k`.

### Groww bullish (21)
| ID | name | class | trend | rule |
|---|---|---|---|---|
| B01 | Bullish Engulfing | BULL | none | `C[i-1]<O[i-1]`, `C[i]>O[i]`, `O[i]<=C[i-1]`, `C[i]>O[i-1]` (v2: `<=` — see §2a) |
| B02 | Hammer | BULL | DOWN(i) | `SMALL(i)`, `W(i)>=2*max(B(i),eps)`, `U(i)<=B(i)` |
| B03 | Morning Star | BULL | DOWN(i) | `C[i-2]<O[i-2]`, `SMALL(i-1)`, `C[i]>O[i]`, `C[i]>(O[i-2]+C[i-2])/2` |
| B04 | Piercing Line | BULL | DOWN(i) | `LONG(i-1)` bearish, `C[i]>O[i]`, `C[i]>(O[i-1]+C[i-1])/2`. ADAPTED: strict "opens below prev close" dropped (open==prev close in crypto) |
| B05 | Bullish Harami | BULL | DOWN(i) | `LONG(i-1)` bearish, `C[i]>O[i]`, `O[i]>C[i-1]`, `C[i]<O[i-1]`, `B(i)<B(i-1)` |
| B06 | Three White Soldiers | BULL | DOWN(i) | `C>O` for i-2,i-1,i; each `LONG`; `O[i-1]` in `[O[i-2],C[i-2]]`, `O[i]` in `[O[i-1],C[i-1]]` (v2: inclusive bounds — see §2a); `C[i-1]>C[i-2]`, `C[i]>C[i-1]`; each `U<=B` |
| B07 | Inverted Hammer | BULL | DOWN(i) | `SMALL(i)`, `U(i)>=2*max(B(i),eps)`, `W(i)<=B(i)` |
| B08 | Dragonfly Doji | BULL | DOWN(i) | `DOJI(i)`, `W(i)>=0.5*R(i)`, `U(i)<=0.1*R(i)` |
| B09 | Bullish Abandoned Baby | BULL | DOWN(i) | `LONG(i-2)` bearish; `DOJI(i-1)` with `H(i-1)<=L(i-2)+0.25*R(i-2)`; `LONG(i)` bullish with `L(i)>=H(i-1)` and `C[i]>O[i-2]`. ADAPTED (gap legs). strict_gap_n=0 |
| B10 | Three Inside Up | BULL | DOWN(i) | `LONG(i-2)` bearish; `C[i-1]>O[i-1]`, `C[i-1]>(O[i-2]+C[i-2])/2`; `C[i]>O[i]`, `C[i]>O[i-2]` |
| B11 | Three Outside Up | BULL | DOWN(i) | `C[i-2]<O[i-2]`; i-1 bullish engulfing i-2 (`O[i-1]<=C[i-2]`, `C[i-1]>O[i-2]` — v2 `<=`, see §2a); `C[i]>O[i]`, `C[i]>C[i-1]` |
| B12 | Bullish Kicker | BULL | DOWN(i) | `LONG(i-1)` bearish; `LONG(i)` bullish; `C[i]>O[i-1]`; `B(i)>=B(i-1)`. ADAPTED (gap leg dropped) |
| B13 | Tweezer Bottom | BULL | DOWN(i) | `C[i-1]<O[i-1]`, `C[i]>O[i]`, `\|L[i]-L[i-1]\|<=0.1*R(i-1)` |
| B14 | Rising Three Methods | CONT-BULL | UP(i) | `LONG(i-4)` bullish; i-3,i-2,i-1 bearish with `H<H(i-4)` and `L>L(i-4)`; `LONG(i)` bullish with `C[i]>H(i-4)`; middle closes NOT strictly descending (see Mat Hold partition) |
| B15 | Concealing Baby Swallow | BULL | DOWN(i) | `LONG(i-3)`,`LONG(i-2)` bearish; `SMALL(i-1)` with `L(i-1)<L(i-2)` (ADAPTED gap-down); i long bearish engulfing body(i-1): `O[i]>max(O[i-1],C[i-1])`, `C[i]<min(O[i-1],C[i-1])` |
| B16 | Mat Hold (bullish) | CONT-BULL | UP(i) | Same as B14 but middle closes STRICTLY descending: `C[i-3]>C[i-2]>C[i-1]`. Partition: B14 = not strictly descending, B16 = strictly descending |
| B17 | Bullish Separating Lines | CONT-BULL | UP(i) | `C[i-1]<O[i-1]`; `C[i]>O[i]`; `C[i]>O[i-1]`. ADAPTED: "same open" is vacuous in crypto (O[i]==C[i-1]); strict version = i-1 DOJI and `C[i]>O[i]` — report strict count separately |
| B18 | Bullish Belt Hold | BULL | DOWN(i) | `LONG(i)` bullish; `O(i)-L(i)<=0.1*R(i)`; `H(i)-C(i)<=0.1*R(i)` |
| B19 | Three-Line Strike (bullish) | CONT-BULL | UP(i) | i-3,i-2,i-1 `LONG` bullish; i `LONG` bearish with `C[i]<O[i-3]`. ADAPTED (gap leg dropped) |
| B20 | Ladder Bottom | BULL | DOWN(i) | `LONG` bearish i-4,i-3,i-2; `SMALL(i-1)` either color; `LONG(i)` bullish |
| B21 | Meeting Lines | BULL | DOWN(i) | `LONG(i-1)` bearish; `LONG(i)` bullish; `\|C[i]-C[i-1]\|<=0.1*B(i-1)` |

### Groww bearish (17)
| ID | name | class | trend | rule |
|---|---|---|---|---|
| S01 | Bearish Engulfing | BEAR | none | `C[i-1]>O[i-1]`, `C[i]<O[i]`, `O[i]>=C[i-1]`, `C[i]<O[i-1]` (v2: `>=` — see §2a) |
| S02 | Bearish Belt Hold | BEAR | UP(i) | `LONG(i)` bearish; `H(i)-O(i)<=0.1*R(i)`; `C(i)-L(i)<=0.1*R(i)` |
| S03 | Three Black Crows | BEAR | UP(i) | `C<O` for i-2,i-1,i; each `LONG`; `O[i-1]` in `[C[i-2],O[i-2]]`, `O[i]` in `[C[i-1],O[i-1]]` (v2: inclusive bounds — see §2a); `C[i-1]<C[i-2]`, `C[i]<C[i-1]`; each `U<=B` |
| S04 | Bearish Three-Line Strike | CONT-BEAR | DOWN(i) | i-3,i-2,i-1 `LONG` bearish; i `LONG` bullish with `C[i]>O[i-3]`. ADAPTED (gap leg dropped) |
| S05 | Hanging Man | BEAR | UP(i) | `SMALL(i)`, `W(i)>=2*max(B(i),eps)`, `U(i)<=B(i)` |
| S06 | Upside Gap Two Crows | BEAR | UP(i) | `LONG(i-2)` bullish; i-1 small bearish with `H(i-1)>H(i-2)` (ADAPTED gap-up) and `C[i-1]<O[i-1]`; i bearish with `C[i]<C[i-1]`. strict_gap_n=0 |
| S07 | Evening Star | BEAR | UP(i) | `C[i-2]>O[i-2]`, `SMALL(i-1)`, `C[i]<O[i]`, `C[i]<(O[i-2]+C[i-2])/2` |
| S08 | Shooting Star | BEAR | UP(i) | `SMALL(i)`, `U(i)>=2*max(B(i),eps)`, `W(i)<=B(i)` |
| S09 | Bearish Harami | BEAR | UP(i) | `LONG(i-1)` bullish, `C[i]<O[i]`, `O[i]<C[i-1]`, `C[i]>O[i-1]`, `B(i)<B(i-1)` |
| S10 | Bearish Doji Star | BEAR | UP(i) | `LONG(i-1)` bullish; `DOJI(i)` with `H(i)>H(i-1)` (ADAPTED gap-up). strict_gap_n=0 |
| S11 | Bearish Abandoned Baby | BEAR | UP(i) | Mirror of B09: `LONG(i-2)` bullish; `DOJI(i-1)` with `L(i-1)>=H(i-2)-0.25*R(i-2)`; `LONG(i)` bearish with `H(i)<=L(i-1)` and `C[i]<O[i-2]`. ADAPTED. strict_gap_n=0 |
| S12 | Tweezer Top | BEAR | UP(i) | `C[i-1]>O[i-1]`, `C[i]<O[i]`, `\|H[i]-H[i-1]\|<=0.1*R(i-1)` |
| S13 | Bearish Kicker | BEAR | UP(i) | `LONG(i-1)` bullish; `LONG(i)` bearish; `C[i]<O[i-1]`; `B(i)>=B(i-1)`. ADAPTED |
| S14 | Three Inside Down | BEAR | UP(i) | `LONG(i-2)` bullish; `C[i-1]<O[i-1]`, `C[i-1]<(O[i-2]+C[i-2])/2`; `C[i]<O[i]`, `C[i]<O[i-2]` |
| S15 | Three Outside Down | BEAR | UP(i) | `C[i-2]>O[i-2]`; i-1 bearish engulfing i-2 (`O[i-1]>=C[i-2]`, `C[i-1]<O[i-2]` — v2 `>=`, see §2a); `C[i]<O[i]`, `C[i]<C[i-1]` |
| S16 | Bearish Mat Hold | CONT-BEAR | DOWN(i) | Mirror of B16: `LONG(i-4)` bearish; i-3,i-2,i-1 bullish inside range(i-4); `LONG(i)` bearish with `C[i]<L(i-4)`; middle closes STRICTLY ascending. (Falling Three Methods = same but middle closes NOT strictly ascending — see A06) |
| S17 | Dark Cloud Cover | BEAR | UP(i) | `LONG(i-1)` bullish; `C[i]<O[i]`; `H(i)>H(i-1)` (ADAPTED "opens above prior high"); `C[i]<(O[i-1]+C[i-1])/2`. strict_gap_n=0 |

### Additions — most-cited (22)
| ID | name | class | trend | rule |
|---|---|---|---|---|
| A01 | Doji (standard) | NEUT | none | `DOJI(i)`. Report P(up) and P(down) separately |
| A02 | Gravestone Doji | BEAR | UP(i) | `DOJI(i)`, `U(i)>=0.5*R(i)`, `W(i)<=0.1*R(i)` |
| A03 | Spinning Top | NEUT | none | `SMALL(i)`, `U(i)>=B(i)`, `W(i)>=B(i)`. Report P(up) and P(down) separately |
| A04 | White Marubozu | BULL | none | `C[i]>O[i]`, `B(i)>=0.95*R(i)` |
| A05 | Black Marubozu | BEAR | none | `C[i]<O[i]`, `B(i)>=0.95*R(i)` |
| A06 | Falling Three Methods | CONT-BEAR | DOWN(i) | Mirror of B14: `LONG(i-4)` bearish; i-3,i-2,i-1 bullish inside range(i-4); `LONG(i)` bearish with `C[i]<L(i-4)`; middle closes NOT strictly ascending (partition vs S16) |
| A07 | Morning Doji Star | BULL | DOWN(i) | Like B03 but `DOJI(i-1)` instead of SMALL(i-1) |
| A08 | Evening Doji Star | BEAR | UP(i) | Like S07 but `DOJI(i-1)` instead of SMALL(i-1) |
| A09 | Upside Tasuki Gap | CONT-BULL | UP(i) | `LONG(i-2)` bullish; `LONG(i-1)` bullish; i bearish with `O[i-2]<C[i]<C[i-1]`. ADAPTED (gap leg). strict_gap_n=0 |
| A10 | Downside Tasuki Gap | CONT-BEAR | DOWN(i) | Mirror of A09: `LONG` bearish i-2,i-1; i bullish with `C[i-1]<C[i]<O[i-2]`. ADAPTED. strict_gap_n=0 |
| A11 | Homing Pigeon | BULL | DOWN(i) | `LONG(i-1)` bearish; `C[i]<O[i]` (small bearish) with `O[i]<O[i-1]`, `C[i]>C[i-1]`, `B(i)<=0.5*B(i-1)` |
| A12 | Two Crows | BEAR | UP(i) | `LONG(i-2)` bullish; i-1 small bearish with `H(i-1)>H(i-2)` (ADAPTED gap-up); i bearish with `C[i]<C[i-1]` and `C[i]>O[i-2]`. strict_gap_n=0 |
| A13 | Tower Bottom | BULL | DOWN(i) | `LONG(i-4)` bearish; i-3,i-2,i-1 `SMALL` bodies with closes within `0.3*R(i-4)` of each other (max-min close `<=0.3*R(i-4)`); `LONG(i)` bullish |
| A14 | Tower Top | BEAR | UP(i) | Mirror of A13 |
| A15 | Advance Block | BEAR | UP(i) | Three bullish candles; each `B>=0.5*R`; bodies strictly decreasing `B(i-2)>B(i-1)>B(i)`; each `U>=0.5*B` |
| A16 | Deliberation (Stalled) | BEAR | UP(i) | i-2,i-1 `LONG` bullish; i `SMALL` bullish with `U(i)>=B(i)` |
| A17 | Bearish Separating Lines | CONT-BEAR | DOWN(i) | `C[i-1]>O[i-1]`; `C[i]<O[i]`; `C[i]<O[i-1]`. ADAPTED (same-open vacuous; strict version = i-1 DOJI — report strict count separately) |
| A18 | Stick Sandwich | BULL | DOWN(i) | `C[i-2]<O[i-2]`; `C[i-1]>O[i-1]`; `C[i]<O[i]`; `\|C[i]-C[i-2]\|<=0.1*B(i-2)` |
| A19 | Rising Window | CONT-BULL | UP(i) | ADAPTED PROXY (not the textbook pattern): `C[i-1]>O[i-1]`; `LONG(i)` bullish with `C[i]>H(i-1)` (close extends beyond prior high). strict_gap_n=0 (structural). Label PROXY in results |
| A20 | Falling Window | CONT-BEAR | DOWN(i) | ADAPTED PROXY: `C[i-1]<O[i-1]`; `LONG(i)` bearish with `C[i]<L(i-1)`. strict_gap_n=0. Label PROXY |
| A21 | Bullish Doji Star | BULL | DOWN(i) | `LONG(i-1)` bearish; `DOJI(i)` with `L(i)<L(i-1)` (ADAPTED gap-down: doji extends below prior low). strict_gap_n=0 |
| A22 | Thrusting Pattern | CONT-BEAR | DOWN(i) | `LONG(i-1)` bearish; `C[i]>O[i]`; `C[i-1]<C[i]<(O[i-1]+C[i-1])/2` |

## 4. Census validation (15m worker only)

On BTC 15m (76,896 candles, Sep 2024–Nov 2026) the 2026-11-26 reversal
census reported (definitions verbatim from `trigger.py` `patterns_15m`):
shooting star 2,062 (2.68%), hanging man 1,903 (2.47%), hammer 2,050
(2.67%), inverted hammer 1,821 (2.37%), morning star 569 (0.74%),
evening star 570 (0.74%), bullish engulfing 7,363 (9.58%), bearish
engulfing 7,414 (9.64%), doji 6,365 (8.3%). The 15m worker MUST reproduce
S08, S05, B02, B07 counts within ±2% (window-adjusted ×0.9816, or
truncated to the first 76,896 bars — the census window ends ~2026-11-10,
current data has 78,336 bars), B01/S01 within ±2% using the LOOSE (<=)
engulfing form (§2a), and doji A01 within ±10%. **B03/S07 gate STRUCK —
see §2a.** If a count is off by more than that, the implementation is
wrong — stop and fix, do not proceed.

## 5. Output schema (all workers)

`~/workspace/gate-scanner/research/phase9/results_<tf>.json`:
```json
{
  "timeframe": "15m",
  "window": ["2024-09-01", "2026-11-25"],
  "coins": ["BTC", "ETH", ... 24 coins ...],
  "bars_per_coin": {"BTC": 76896, "...": N},
  "open_eq_prev_close_mismatches": {"BTC": 0, "...": N},
  "base_rates": {"global": {"up_4bar": p, "up_1bar": p, "n_4bar": N, "n_1bar": N},
                 "per_coin": {"BTC": {"up_4bar": p, "up_1bar": p, ...}, "...": {}}},
  "patterns": {
    "<ID>": {"name": "...", "class": "BULL|BEAR|NEUT|CONT-BULL|CONT-BEAR",
      "adapted": false,
      "global": {"n": N, "n_4bar": N, "pos_4bar": p, "ties_4bar": t,
                 "n_1bar": N, "pos_1bar": p, "ties_1bar": t,
                 "split_4bar": {"first70": p, "last30": p} or null,
                 "up_4bar": p, "down_4bar": p},
      "per_coin": {"BTC": {...same shape...}, "ETH": {...}, "BNB": {...}, "...": {...}},
      "strict_gap_n": 0,
      "notes": "..."}
  }
}
```
For NEUT patterns report `up_4bar`/`down_4bar` (and 1-bar) instead of
`pos_*`. For other classes `pos_*` is the positive rate per section 1 and
`up_4bar`/`down_4bar` may be omitted. `split_4bar` only when the section-1
trigger fires (else null).

Plus a short write-up `~/workspace/gate-scanner/research/phase9/worker_<tf>.md`:
bar counts, the open==prev-close check, census-validation numbers (15m),
top 5 / bottom 5 patterns by (positive rate − base rate) with n, and any
pattern with (positive − base) >= 5pp and n>=100.
