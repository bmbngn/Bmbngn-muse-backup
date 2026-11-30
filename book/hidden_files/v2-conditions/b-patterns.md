# B-patterns (B01–B21) — textbook conditions for book v2

Slice: Groww bullish B01–B21 only. Sources checked by web search (2026-11-29): Steve Nison,
*Japanese Candlestick Charting Techniques* (1991) and *Beyond Candlesticks* (1994); Thomas
Bulkowski, *Encyclopedia of Candlestick Charts* (2008) / thepatternsite.com; Groww
candlestick-patterns list; TA-Lib function pages where noted. Secondary summaries that
attribute a rule to Nison/Bulkowski are cited as such in the JSON notes.

## Rule applied (John's 2026-11-29 clarification)

A "term/condition" is a **gating checklist** (like the FVG checklist: liquidity swept,
displacement, break of structure, FVG inside the move, entry at the CE, stop beyond the
sweep). The WITH test is shape + the FULL checklist; WITHOUT is shape alone.

- Standard layers L1–L3 are **operational proxies only**: a layer is applied ONLY where
  the textbook actually states the underlying concept for that pattern
  (downtrend → L1; "on rising volume" → L2; "at support" → L3). If the textbook states
  no such concept, the layer is NOT applied (recorded as `applies: false`).
- L4 (confirmation candle i+1) is recorded but kept **separate** — it is not part of the
  main with/without test. Where a pattern's own final candle IS the confirmation
  (B03, B09, B10, B11, B14, B16, B17, B20), L4 is recorded as not applying.
- No condition was invented. Where a source states no exact threshold, the JSON says so
  and uses only the coordinator's pre-registered proxy. Untestable conditions are listed
  in `untestable_conditions`, not dropped and not re-proxied.

## Per-pattern condition counts

| ID | Pattern | Conditions in JSON | Textbook-specific beyond L1–L3? | has_textbook_checklist |
|---|---|---|---|---|
| B01 | Bullish Engulfing | 6 | Yes — small-first/large-second bodies; engulfing >1 body stronger | true |
| B02 | Hammer | 5 | Yes — white body stronger; longer lower shadow / smaller body = more significant | true |
| B03 | Morning Star | 6 | Yes — star gaps below first body; third body gaps above star; close past midpoint | true |
| B04 | Piercing Line | 6 | Yes — gap-down open (stocks); deeper penetration = stronger | true |
| B05 | Bullish Harami | 6 | Yes — second-candle colour not decisive; doji second = harami cross, more significant | true |
| B06 | Three White Soldiers | 6 | Yes — short upper shadows; bodies similar/growing, shrinking third = warning | true |
| B07 | Inverted Hammer | 5 | Yes — Bulkowski: preceding tall black candle required | true |
| B08 | Dragonfly Doji | 4 | No SPECIFIC beyond L1–L3 (its checklist IS volume + location + confirmation) | true |
| B09 | Bullish Abandoned Baby | 6 | Yes — gaps on both sides of the doji; third candle closes above first open | true |
| B10 | Three Inside Up | 5 | Yes — third candle closes above first open (Bulkowski wording vs first-open wording disagree — both recorded) | true |
| B11 | Three Outside Up | 5 | Yes — third candle closes higher than the engulfing candle | true |
| B12 | Bullish Kicker | 6 | Yes — both candles marubozu/near-marubozu; gap must not be filled | true |
| B13 | Tweezer Bottom | 5 | Yes — colour/body size NOT part of the definition; >2 candles may share the low | true |
| B14 | Rising Three Methods | 7 | Yes — middle candles wholly inside first range; final close above first close/high (close-vs-high disagree) | true |
| B15 | Concealing Baby Swallow | 7 | Yes — first two candles black marubozu; third trades into prior body; fourth engulfs third incl. shadows | true |
| B16 | Mat Hold (bullish) | 7 | Yes — second body gaps above first body; middle bodies hold above first body's middle; fifth closes above reaction highs | true |
| B17 | Bullish Separating Lines | 6 | Yes — same open; second candle must be a bullish belt hold (opens on its low) | true |
| B18 | Bullish Belt Hold | 5 | Yes — longer candle = more significant; more important if not seen for a while | true |
| B19 | Three-Line Strike (bullish) | 6 | Yes — strike opens above third close, closes below first open; first three open inside prior bodies | true |
| B20 | Ladder Bottom | 7 | Yes — fourth candle long upper shadow; fifth opens above fourth body; staircase opens | true |
| B21 | Meeting Lines | 6 | Yes — second candle gaps down then closes at first close; must NOT penetrate first-body midpoint | true |

**Counts:** 21/21 patterns have a textbook checklist (`has_textbook_checklist: true`).
**0 patterns have NO textbook condition beyond the standard layers** — i.e. there is no
pattern in B01–B21 whose WITH column would simply equal its WITHOUT column. The closest
is B08 Dragonfly Doji, which has no SPECIFIC entry beyond L1–L3, but its checklist
(volume + at/near support + confirmation close above the high) is still a real textbook
checklist, so it counts as having one.

**Textbook-specific condition beyond L1–L3:** 20 of 21 patterns (all except B08).

## Layer application summary (after the clarification revision)

- **L1 sustained trend:** applies to 20/21. Does NOT apply to B08 — Bulkowski requires
  NO trend for the dragonfly doji; the old test imposed a 5-bar DOWN trend that the
  textbook does not require (recorded as a discrepancy in the JSON).
- **L2 volume:** applies to **5/21 — B01** (heavy volume on engulfing candle), **B04**
  (high volume on second candle), **B08** (above-average volume on doji/confirmation candle),
  **B11** (via the engulfing leg), **B12** (significant volume increase in the gapped-up candle).
  For the other 16 no volume condition was found in the sources checked, so L2 was
  NOT applied to them.
- **L3 location (at support / at the low):** applies to 15/21 reversals
  (B01–B11, B13, B18, B20, B21). Does NOT apply to B12 and B15 (no support
  condition found) and is not applicable to the four continuations (B14, B16, B17, B19).
- **L4 confirmation (separate):** applies to 12/21 (B01, B02, B04, B05, B06, B07, B08,
  B12, B13, B15, B19, B21). It does NOT apply
  where the pattern's own final candle is the confirmation: B03, B09, B10, B11, B14,
  B16, B17, B18, B20 (B18: no specific next-candle rule found).

## Patterns where a textbook condition is untestable

- **Gap legs (structurally impossible in crypto, open == prior close):** B03 (star gaps),
  B04 (gap-down open), B09 (gaps both sides of the doji), B12 (gap between bodies),
  B15 (third-candle gap down), B16 (second-body gap up), B21 (second-candle gap down).
  Also B06 (gap-up open excluded) and B17 (same-open leg is vacuous in crypto).
  All are listed in `untestable_conditions`; the old test's ADAPTED forms are noted, and
  no new proxy was invented for them.
- **"At a support / tested level" beyond the L3 proxy:** B01, B02, B04, B05, B08, B13,
  B18, B21 (and the harami leg of B10). Which named level counts is not specified in
  the sources checked — L3 (within 2% of the 20-bar low) is the coordinator's proxy.
- **B15 / B19 source disagreements (not untestable, but the chapter must report both
  sides):** B15 Bulkowski found it continued downward 75% of the time (rank 101/103),
  contradicting the bullish label; B19 Nison reads it as bullish continuation while
  Bulkowski's data found it more often a reversal. B10/B14 have close-vs-high wording
  disagreements on the confirming candle, both recorded.
- **B18 recency:** "more important if they have not appeared for a while" — no threshold
  stated; not tested.

## What the old test already met (per pattern, in JSON `old_test_met`)

In every case the old test had shape + the 5-bar trend where the trend column required
it (except B01, which had no trend filter, and B08, where the trend was imposed without
textbook support). It had **no** volume, **no** location, **no** 10-bar trend/magnitude,
and **no** confirmation in any pattern. In addition, the old test was missing these
textbook shape legs (recorded as SPECIFIC, `already_in_old_test: false`): B07 preceding
tall black candle; B12 marubozu / unfilled gap; B15 marubozu first two + shadows-included
engulf; B16 gap + above-midpoint floor; B17 belt-hold second candle; B19 strike-open and
opens-inside-prior-bodies; B20 fourth-candle long upper shadow + fifth-candle
open-above-fourth-body + staircase opens; B06 body-size progression.

## Files

- JSON: `~/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions/b-patterns.json`
- This summary: `~/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions/b-patterns.md`
- Build script (regenerates the JSON): `~/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions/build_b.py`
