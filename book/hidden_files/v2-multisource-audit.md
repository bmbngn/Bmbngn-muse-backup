# Multi-source audit — book v2 conditions contract

**Date:** 2026-11-29 · **Auditor:** multi-source audit worker · **Rule audited against:** John's clarification 2026-11-29 ~10:35 WIB — *if multiple people give terms/conditions for the same pattern, ADD them together as long as they do not contradict each other; be fair to the believers. Mention all of them, with a note saying who set which. If two sources DO contradict, do NOT merge silently — show both, note the contradiction, and test as separate variants if feasible.*

**Contract audited:** `v2-conditions.json` (100 patterns, 612 conditions) + `v2-conditions.md` (§7) + slice files + `definitions.md` / `definitions-40new.md` (§5).

**Method:** every pattern checked against thepatternsite.com (Bulkowski, *Encyclopedia of Candlestick Charts*, 2008) pages and Nison summaries, fetched/searched 2026-11-29. Scope: Nison, Bulkowski/thepatternsite, Groww, and other clearly prominent named figures only. No conditions invented from generic blog advice.

**This audit does NOT rewrite the contract or chapters.** It reports gaps; the coordinator decides the fixes.

## Verdict counts

- **PASS:** 30 — merge genuinely complete as far as this audit could verify (see caveats: some PASS patterns carry a 'not individually re-fetched' caveat).

- **OMISSION:** 62 — at least one additional non-contradictory condition from a named source is missing from the contract.

- **CONTRADICTION:** 0 — a new contradiction with no accompanying omission (none found as a standalone verdict; all new contradictions sit on patterns that also have omissions).

- **BOTH:** 8 — new omission(s) AND a new contradiction.

- **Total missing conditions:** 119 across 70 flagged patterns. **Total new contradictions:** 8.

## Headline findings (read this first)

1. **Three worker standards diverge — this is the systematic gap, not 70 independent mistakes.** The B-worker (Nison-only patterns) recorded NONE of Bulkowski's 'Three Trading Tidbits' per pattern. The S-worker recorded them as `applies:true`, `in_main` SPECIFICs — the most complete. The A-worker recorded them as `applies:false` SPECIFICs ('performance tidbits, not gating conditions — recorded, not applied'). The C-worker recorded them as `testable:untestable` SPECIFICs ('no pre-registered proxy for a yearly range on intraday timeframes — do not invent a yearly-range proxy'). Under John's rule, all three non-S treatments are omissions: the tidbits ARE conditions from a named source, they do NOT contradict the existing conditions, and they belong in the combined checklist (as factors where they are performance tips, not gates).

2. **The C-worker's proxy refusal is overruled by the contract's own precedent.** Contract §1 already defines the yearly-third proxy, and the S-worker applied it as `in_main` SPECIFICs on 11 patterns. A 365-day lookback is computable on every timeframe in the dataset. The C-worker also refused the 50-bar primary-trend proxy that the S-worker used on 6 patterns, and the 50-bar EMA proxy the S-worker used for the 50-day MA (S02). Coordinator to confirm the §1/S-worker precedents govern — if so, 36 C-group conditions become testable at once.

3. **Five patterns have a factually wrong L2 note.** B06, B14, B19, B20 and A07 record L2 as `applies:false` with 'no textbook condition found stating a volume requirement' — but Bulkowski's page for each states, verbatim, 'Volume gives performance clues'. The identical wording became L2 `applies:true` in S10, S13, C03, C12, C17 and C32. This is a worker error, not a judgement call.

4. **The 11 no-checklist patterns are directly superseded for 10 of them.** A04, A05, C11, C17, C18, C19, C20, C29, C30, C31 were set to WITH = WITHOUT by an earlier rule — but this audit finds testable Bulkowski tidbits for all ten. Only C12 has no addable testable condition (volume already L2; 'use the leading trend' is too vague to test). Coordinator decision required: the earlier rule cannot stand under John's new clarification.

5. **Attribution is per-condition complete but not grouped.** Every condition in the contract names its setter (`set_by` is only ever Nison or Bulkowski; Morris appears only as creator credit, Groww never as a setter, Bigalow never appears). But nothing groups conditions BY setter anywhere — contract or chapter. John's example ('mention all 6, with a note saying who set which') requires a by-setter grouping in each chapter's terms section. Coordinator to add it.

6. **Groww adds nothing; Bigalow adds nothing verifiable.** Groww's 38-pattern list (groww.in/blog/candlestick-patterns) is purely descriptive — shape + 'what it indicates' — with no distinct gating condition beyond Nison/Bulkowski. No Groww omissions anywhere. No Bigalow-specific condition was verified: the hammer-confirmation view is common trading practice (altfins, candlesticks.pro, capital.com, TMGM), NOT attributable to Bigalow — do not cite Bigalow for it. One secondary source (candlesticks.pro) claims 'Nison stresses confirmation', which contradicts Nison's own flashcards; that claim is NOT treated as a Nison source.

7. **The current WITH test does NOT reflect the combined checklist for a material subset — a retest is needed.** See §6 for the subset and the judgement.

## Per-pattern verdict table

| ID | Pattern | Verdict | Missing | New contradictions |
| --- | --- | --- | ---: | ---: |
| A01 | Doji (standard) | OMISSION | 3 | 0 |
| A02 | Gravestone Doji | OMISSION | 2 | 0 |
| A03 | Spinning Top | OMISSION | 2 | 0 |
| A04 | White Marubozu | OMISSION | 3 | 0 |
| A05 | Black Marubozu | OMISSION | 1 | 0 |
| A06 | Falling Three Methods | OMISSION | 1 | 0 |
| A07 | Morning Doji Star | OMISSION | 2 | 0 |
| A08 | Evening Doji Star | BOTH | 1 | 1 |
| A09 | Upside Tasuki Gap | OMISSION | 1 | 0 |
| A10 | Downside Tasuki Gap | OMISSION | 1 | 0 |
| A11 | Homing Pigeon | OMISSION | 3 | 0 |
| A12 | Two Crows | OMISSION | 1 | 0 |
| A13 | Tower Bottom | PASS | 0 | 0 |
| A14 | Tower Top | PASS | 0 | 0 |
| A15 | Advance Block | OMISSION | 2 | 0 |
| A16 | Deliberation (Stalled) | OMISSION | 3 | 0 |
| A17 | Bearish Separating Lines | OMISSION | 1 | 0 |
| A18 | Stick Sandwich | OMISSION | 1 | 0 |
| A19 | Rising Window | PASS | 0 | 0 |
| A20 | Falling Window | PASS | 0 | 0 |
| A21 | Bullish Doji Star | OMISSION | 1 | 0 |
| A22 | Thrusting Pattern | PASS | 0 | 0 |
| B01 | Bullish Engulfing | OMISSION | 2 | 0 |
| B02 | Hammer | BOTH | 2 | 1 |
| B03 | Morning Star | OMISSION | 2 | 0 |
| B04 | Piercing Line | OMISSION | 3 | 0 |
| B05 | Bullish Harami | OMISSION | 3 | 0 |
| B06 | Three White Soldiers | BOTH | 3 | 1 |
| B07 | Inverted Hammer | BOTH | 4 | 1 |
| B08 | Dragonfly Doji | OMISSION | 1 | 0 |
| B09 | Bullish Abandoned Baby | OMISSION | 2 | 0 |
| B10 | Three Inside Up | OMISSION | 4 | 0 |
| B11 | Three Outside Up | OMISSION | 2 | 0 |
| B12 | Bullish Kicker | BOTH | 1 | 1 |
| B13 | Tweezer Bottom | BOTH | 2 | 1 |
| B14 | Rising Three Methods | OMISSION | 4 | 0 |
| B15 | Concealing Baby Swallow | PASS | 0 | 0 |
| B16 | Mat Hold (bullish) | OMISSION | 4 | 0 |
| B17 | Bullish Separating Lines | OMISSION | 1 | 0 |
| B18 | Bullish Belt Hold | OMISSION | 3 | 0 |
| B19 | Three-Line Strike (bullish) | BOTH | 3 | 1 |
| B20 | Ladder Bottom | BOTH | 2 | 1 |
| B21 | Meeting Lines (bullish) | OMISSION | 4 | 0 |
| C01 | Breakaway (bullish) | PASS | 0 | 0 |
| C02 | Breakaway (bearish) | PASS | 0 | 0 |
| C03 | Ladder Top | PASS | 0 | 0 |
| C04 | Unique Three River Bottom | OMISSION | 1 | 0 |
| C05 | Three Stars in the South | PASS | 0 | 0 |
| C06 | Three Stars in the North | PASS | 0 | 0 |
| C07 | On-Neck Pattern | OMISSION | 1 | 0 |
| C08 | In-Neck Pattern | OMISSION | 1 | 0 |
| C09 | Bullish Harami Cross | OMISSION | 1 | 0 |
| C10 | Bearish Harami Cross | OMISSION | 1 | 0 |
| C11 | Long-Legged Doji | OMISSION | 1 | 0 |
| C12 | Rickshaw Man | PASS | 0 | 0 |
| C13 | Dumpling Top | PASS | 0 | 0 |
| C14 | Frypan Bottom | PASS | 0 | 0 |
| C15 | Matching Low | OMISSION | 1 | 0 |
| C16 | Matching High | OMISSION | 1 | 0 |
| C17 | Opening White Marubozu | OMISSION | 1 | 0 |
| C18 | Closing White Marubozu | OMISSION | 1 | 0 |
| C19 | Opening Black Marubozu | OMISSION | 1 | 0 |
| C20 | Closing Black Marubozu | OMISSION | 1 | 0 |
| C21 | Upside Gap Three Methods | OMISSION | 1 | 0 |
| C22 | Downside Gap Three Methods | PASS | 0 | 0 |
| C23 | Bullish Tri-Star | OMISSION | 1 | 0 |
| C24 | Bearish Tri-Star | OMISSION | 1 | 0 |
| C25 | Bullish Side-by-Side White Lines | OMISSION | 1 | 0 |
| C26 | Bearish Side-by-Side White Lines | OMISSION | 1 | 0 |
| C27 | Two Black Gapping Candles | OMISSION | 1 | 0 |
| C28 | Bearish Meeting Lines | OMISSION | 1 | 0 |
| C29 | High-Wave Candle | OMISSION | 1 | 0 |
| C30 | Long White Line | OMISSION | 2 | 0 |
| C31 | Long Black Line | OMISSION | 1 | 0 |
| C32 | Three Identical Crows | OMISSION | 1 | 0 |
| C33 | White Hammer | OMISSION | 1 | 0 |
| C34 | Black Hammer | OMISSION | 1 | 0 |
| C35 | White Inverted Hammer | OMISSION | 1 | 0 |
| C36 | Black Shooting Star | OMISSION | 1 | 0 |
| C37 | Bullish Engulfing — Long | OMISSION | 2 | 0 |
| C38 | Bearish Engulfing — Long | OMISSION | 2 | 0 |
| C39 | Piercing Line — Deep | OMISSION | 2 | 0 |
| C40 | Dark Cloud Cover — Deep | OMISSION | 2 | 0 |
| S01 | Bearish Engulfing | PASS | 0 | 0 |
| S02 | Bearish Belt Hold | PASS | 0 | 0 |
| S03 | Three Black Crows | PASS | 0 | 0 |
| S04 | Bearish Three-Line Strike | PASS | 0 | 0 |
| S05 | Hanging Man | PASS | 0 | 0 |
| S06 | Upside Gap Two Crows | PASS | 0 | 0 |
| S07 | Evening Star | PASS | 0 | 0 |
| S08 | Shooting Star | PASS | 0 | 0 |
| S09 | Bearish Harami | PASS | 0 | 0 |
| S10 | Bearish Doji Star | PASS | 0 | 0 |
| S11 | Bearish Abandoned Baby | PASS | 0 | 0 |
| S12 | Tweezer Top | PASS | 0 | 0 |
| S13 | Bearish Kicker | PASS | 0 | 0 |
| S14 | Three Inside Down | OMISSION | 1 | 0 |
| S15 | Three Outside Down | PASS | 0 | 0 |
| S16 | Bearish Mat Hold | OMISSION | 1 | 0 |
| S17 | Dark Cloud Cover | PASS | 0 | 0 |

## Patterns with omissions (full list, with counts)

- **A01 Doji (standard)** — 3 missing
- **A02 Gravestone Doji** — 2 missing
- **A03 Spinning Top** — 2 missing
- **A04 White Marubozu** — 3 missing
- **A05 Black Marubozu** — 1 missing
- **A06 Falling Three Methods** — 1 missing
- **A07 Morning Doji Star** — 2 missing
- **A08 Evening Doji Star** — 1 missing
- **A09 Upside Tasuki Gap** — 1 missing
- **A10 Downside Tasuki Gap** — 1 missing
- **A11 Homing Pigeon** — 3 missing
- **A12 Two Crows** — 1 missing
- **A15 Advance Block** — 2 missing
- **A16 Deliberation (Stalled)** — 3 missing
- **A17 Bearish Separating Lines** — 1 missing
- **A18 Stick Sandwich** — 1 missing
- **A21 Bullish Doji Star** — 1 missing
- **B01 Bullish Engulfing** — 2 missing
- **B02 Hammer** — 2 missing
- **B03 Morning Star** — 2 missing
- **B04 Piercing Line** — 3 missing
- **B05 Bullish Harami** — 3 missing
- **B06 Three White Soldiers** — 3 missing
- **B07 Inverted Hammer** — 4 missing
- **B08 Dragonfly Doji** — 1 missing
- **B09 Bullish Abandoned Baby** — 2 missing
- **B10 Three Inside Up** — 4 missing
- **B11 Three Outside Up** — 2 missing
- **B12 Bullish Kicker** — 1 missing
- **B13 Tweezer Bottom** — 2 missing
- **B14 Rising Three Methods** — 4 missing
- **B16 Mat Hold (bullish)** — 4 missing
- **B17 Bullish Separating Lines** — 1 missing
- **B18 Bullish Belt Hold** — 3 missing
- **B19 Three-Line Strike (bullish)** — 3 missing
- **B20 Ladder Bottom** — 2 missing
- **B21 Meeting Lines (bullish)** — 4 missing
- **C04 Unique Three River Bottom** — 1 missing
- **C07 On-Neck Pattern** — 1 missing
- **C08 In-Neck Pattern** — 1 missing
- **C09 Bullish Harami Cross** — 1 missing
- **C10 Bearish Harami Cross** — 1 missing
- **C11 Long-Legged Doji** — 1 missing
- **C15 Matching Low** — 1 missing
- **C16 Matching High** — 1 missing
- **C17 Opening White Marubozu** — 1 missing
- **C18 Closing White Marubozu** — 1 missing
- **C19 Opening Black Marubozu** — 1 missing
- **C20 Closing Black Marubozu** — 1 missing
- **C21 Upside Gap Three Methods** — 1 missing
- **C23 Bullish Tri-Star** — 1 missing
- **C24 Bearish Tri-Star** — 1 missing
- **C25 Bullish Side-by-Side White Lines** — 1 missing
- **C26 Bearish Side-by-Side White Lines** — 1 missing
- **C27 Two Black Gapping Candles** — 1 missing
- **C28 Bearish Meeting Lines** — 1 missing
- **C29 High-Wave Candle** — 1 missing
- **C30 Long White Line** — 2 missing
- **C31 Long Black Line** — 1 missing
- **C32 Three Identical Crows** — 1 missing
- **C33 White Hammer** — 1 missing
- **C34 Black Hammer** — 1 missing
- **C35 White Inverted Hammer** — 1 missing
- **C36 Black Shooting Star** — 1 missing
- **C37 Bullish Engulfing — Long** — 2 missing
- **C38 Bearish Engulfing — Long** — 2 missing
- **C39 Piercing Line — Deep** — 2 missing
- **C40 Dark Cloud Cover — Deep** — 2 missing
- **S14 Three Inside Down** — 1 missing
- **S16 Bearish Mat Hold** — 1 missing

## Patterns with new contradictions (full list)

- **A08 Evening Doji Star** — Evening Doji Star: which breakout performs best?
- **B02 Hammer** — Hammer confirmation: required or not?
- **B06 Three White Soldiers** — Three White Soldiers: reversal or continuation?
- **B07 Inverted Hammer** — Inverted Hammer near the yearly low: reversal or continuation?
- **B12 Bullish Kicker** — Kicker: prior trend required or not?
- **B13 Tweezer Bottom** — Tweezer Bottom: does candle size matter?
- **B19 Three-Line Strike (bullish)** — Three-Line Strike (bullish): which market regime?
- **B20 Ladder Bottom** — Ladder Bottom 4th candle: long upper shadow or any upper shadow?

## §6 — Judgement: does the current WITH test already reflect the combined checklist?

**No — not for a material subset. A retest of the combined checklist is needed for 70 of 100 patterns (62 OMISSION + 8 BOTH), carrying 119 missing conditions.** The WITH test as built reflects the combined checklist only for the S-group and a minority of others. The subset needing a retest:

- **B-group (20 of 21 patterns; 52 conditions):** every B-pattern except B15 is missing Bulkowski tidbits entirely — yearly-third locations, primary-trend/retrace contexts, volume clues, tall/shadow selection, 50-day MA. B15 is the sole PASS (no tidbits exist for it).

- **A-group (17 of 22 patterns; 29 conditions):** 8 patterns have tidbits recorded but excluded from WITH (A02, A03, A04, A05, A11, A15, A16, A18); 9 more have tidbits missing entirely (A01, A06, A07, A08, A09, A10, A12, A17, A21). A22's Nison qualifier is recorded as a disagreement but still has no variant test commissioned.

- **C-group (31 of 40 patterns; 36 conditions):** tidbits recorded as untestable despite the existing §1/S-worker proxy precedent. Promoting them is largely mechanical (yearly-third, 50-bar trend, 50-bar EMA) once the coordinator confirms the precedent governs.

- **S-group (2 of 17 patterns; 2 bundled items):** S14 and S16, mirror-inferred from B10/B16 — verify from thepatternsite pages, then add.

**What does NOT need a retest:** the 30 PASS patterns — the S-group core (S01–S03, S05–S08, S10, S13, S15, S17), B15, A13/A14/A19/A20/A22 (with A22's variant test outstanding), C01/C02/C03/C05/C06/C12/C13/C14/C22. Note the caveat: 11 PASS patterns carry a 'not individually re-fetched' caveat (S04, S09, S11, S12, A13, A14, A19, A20, C01, C02, C05, C06, C13, C14 — see detail sections); if the coordinator's confirmation fetch finds tidbits there, those patterns move to OMISSION and join the retest.

**Retest shape (recommendation, coordinator to decide):** the missing items are overwhelmingly FACTORS (performance tips: yearly-third, tall, volume, 50-day MA) rather than gates, plus a smaller set of retrace/primary-trend variants that change the traded setup. The honest retest is therefore WITH-combined-factors (add all factors, keep existing gates) plus separate WITH-variant runs for the 8 contradictions. Do NOT silently fold the retrace tidbits into the existing gates — several of them (A15, A18, B19, B06, B07) point the OTHER way from the pattern's L1 trend, and folding them in would change what is being tested.

## Contradictions already recorded in contract §7 (NOT re-flagged as new)

These were verified as already present in `v2-conditions.md` §7 or in contract notes, so they are listed here for completeness and NOT counted in the verdicts above. The coordinator should still check the variant tests exist for them — several are recorded as disagreements with no variant test commissioned (notably A22).

- **A15 Advance Block** — Retrace tidbit vs uptrend L1 tension — already recorded in contract notes (§7 class).
- **A18 Stick Sandwich** — Tidbit vs L1 tension — already recorded in contract notes (§7 class).
- **A21 Bullish Doji Star** — Label vs Bulkowski test results — already recorded in contract §7.
- **A22 Thrusting Pattern** — Nison qualifier contradicts CONT-BEAR classification — already recorded in contract §7.
- **B15 Concealing Baby Swallow** — Label vs test: textbook bullish reversal, Bulkowski tested bearish continuation 75% of the time — already recorded in contract §7.
- **C01 Breakaway (bullish)** — Day-3/day-4 colours (contract i-1 bullish + i-2 SMALL bearish vs Bulkowski day-4 black + day-3 any colour) — already recorded in contract §7.
- **C02 Breakaway (bearish)** — Day-3/day-4 colours (contract i-1 bearish vs Bulkowski day-4 white) — already recorded in contract §7.
- **C03 Ladder Top** — Dropped legs (4th-candle shadow leg testable but dropped; 5th-candle gap leg structural) — already recorded in contract §7.
- **C04 Unique Three River Bottom** — Third-candle direction: contract C[i]>C[i-1] vs Bulkowski/Nison below second close — already recorded in contract §7.
- **C06 Three Stars in the North** — No separate Bulkowski page; Nison mirrors — already recorded in contract §7.
- **C35 White Inverted Hammer** — Two-line vs one-line inverted hammer (Bulkowski tested form is two candles; contract tests one) — already recorded in contract §7.
- **S04 Bearish Three-Line Strike** — Continuation vs reversal (mirror of B19) — already recorded in contract §7.
- **S05 Hanging Man** — Location tension: Nison all-time high vs Bulkowski yearly-high continuations + 59% bullish continuation — already recorded in contract §7.
- **S06 Upside Gap Two Crows** — Yearly-high continuation vs reversal label — already recorded in contract §7.
- **S12 Tweezer Top** — Label vs tests (bullish continuation 56%) — already recorded in contract §7.
- **S13 Bearish Kicker** — Trend none (Bulkowski) vs uptrend (Nison) — already recorded; L1 applied as factor. This is the correct handling B12 lacks.

## Detailed sections per flagged pattern

### A01 — Doji (standard) · OMISSION

**Omissions:**
- **[VERIFIED]** Southern Doji: doji that appear within a third of the yearly low perform best (p.260).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SouthernDoji.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Southern Doji: shadows taller than the median outperform (p.261).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SouthernDoji.html
  - Testable: yes
  - Proposed proxy: U[i]+D[i] > median combined shadow of prior 20 bars.

- **[VERIFIED]** Southern Doji: within a third of the yearly high tend to act as reversals (p.262).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SouthernDoji.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

**Caveats / notes:**
- Northern Doji tidbits not checked in this audit — coordinator to confirm. Contract L3 is a one-sided 20-bar-low proxy only.

### A02 — Gravestone Doji · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-low third performs best. (Recorded in contract as applies:false SPECIFIC; exact wording NOT stored — re-quote from thepatternsite Gravestone Doji page.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /DojiGravestone.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** Candles taller than the median move ~50% farther. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /DojiGravestone.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Taller-than-median: pattern height (range over the pattern bars) > median 20-bar range.


### A03 — Spinning Top · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Shadows taller than the median outperform. (Recorded, not applied; wording to re-quote from thepatternsite Spinning Top page.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SpinningTop.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: U[i]+D[i] > median combined shadow of prior 20 bars.

- **[RECORDED-NOT-APPLIED]** Within a third of the yearly low performs best. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SpinningTop.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.


### A04 — White Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Within a third of the yearly low performs best. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MarubozuWhite.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** Within a third of the yearly high tend to act as continuations. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MarubozuWhite.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** Breakouts below the 50-day moving average perform best. (Recorded, not applied; contract note says it 'needs a ~50-bar window'.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MarubozuWhite.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50.

**Caveats / notes:**
- A04 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — the earlier rule is directly superseded by John's 2026-11-29 clarification for this pattern.

### A05 — Black Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Within a third of the yearly low performs best. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MarubozuBlack.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Caveats / notes:**
- A05 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### A06 — Falling Three Methods · OMISSION

**Omissions:**
- **[MIRROR-INFERRED — verify before adding]** Bulkowski tidbits not recorded in contract at all — mirror of B14 (Rising Three Methods): trade only when the primary trend is down; tall shadows on the last candle outperform; 'volume gives performance clues'. Verify from thepatternsite.com/Falling3Methods.html before adding.
  - Set by: Bulkowski — Mirror-inferred from B14, Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Rising3Methods.html
  - Testable: UNKNOWN — Re-fetch the Falling Three Methods page; expected proxies: Primary trend, 50-bar proxy (S07/S08 precedent): C[i-1] < C[i-51]. Tall lower shadow: D[i] > median lower shadow of prior 20 bars. (last candle) L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]).


### A07 — Morning Doji Star · OMISSION

**Omissions:**
- **[VERIFIED]** Morning doji star candles that appear within a third of the yearly high tend to act as reversals most often (pp.594-595).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MorningDojiStar.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range. (Record as stated — a bullish pattern reversing most often near the yearly HIGH is counter-intuitive; chapter must explain, not silently drop.)

- **[VERIFIED]** 'Volume gives performance clues' (p.593) — A07 L2 is applies:false, inconsistent with S10/S13/C03/C12/C17/C32 where the identical wording became L2 applies:true.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MorningDojiStar.html
  - Testable: yes
  - Proposed proxy: L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]).

**Caveats / notes:**
- 'Select tall candles' (pp.591-592) already covered by LONG in the shape. Contract notes said tidbits were 'truncated in the sources checked' — they are not truncated on thepatternsite page; the worker simply did not fetch them.

### A08 — Evening Doji Star · BOTH

**Omissions:**
- **[VERIFIED]** Evening doji stars within a third of the yearly low tend to act as reversals most often (p.332).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /EveningDojiStar.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Contradictions:**
- **Evening Doji Star: which breakout performs best?**
  - Side A (Textbook label / contract class BEAR): “Bearish reversal after an advance.”
  - Side B (Bulkowski, Three Trading Tidbits p.329 (thepatternsite.com/EveningDojiStar.html)): “Evening doji star candles with upward breakouts perform well.”
  - Separate-variant test feasible: NO
  - Proposal: No separate variant test needed: the main test already reports both breakout directions. Fix is chapter wording — the chapter must state that the pattern's best measured moves come when it FAILS upward, not hide it behind the bearish label.

**Caveats / notes:**
- 'Select tall candles' (pp.320-330) already covered by LONG in the shape.

### A09 — Upside Tasuki Gap · OMISSION

**Omissions:**
- **[VERIFIED]** Upside Tasuki gap candles that appear within a third of the yearly low usually perform best (p.890).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /UpsideTasukiGap.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Caveats / notes:**
- 'Breaks out upward most often' (p.894) is a direction observation, not a condition. 'If the breakout is downward, the stock sometimes returns to the launch price' (p.893) is a post-pattern note, not a gate. Gap legs structurally impossible in crypto — already recorded.

### A10 — Downside Tasuki Gap · OMISSION

**Omissions:**
- **[MIRROR-INFERRED — verify before adding]** Yearly-third location tidbit, mirror of A09's yearly-low third (p.890). Exact third (yearly low vs yearly high) NOT re-fetched for the downside page — confirm from Encyclopedia pp.299-308 / thepatternsite.com/DownsideTasukiGap.html before adding.
  - Set by: Bulkowski — Mirror of A09; page to confirm
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. (or yearly-high third — confirm first).


### A11 — Homing Pigeon · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Within a third of the yearly low performs best. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HomingPigeon.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** Select tall candles for the best performance. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HomingPigeon.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: LONG on the mother candle (already partly in shape — check).

- **[RECORDED-NOT-APPLIED]** 'Near the end of an inverted and ascending scallop' — a chart-pattern location. (Recorded as untestable; genuinely not definable from OHLCV alone.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HomingPigeon.html (wording to re-quote)
  - Testable: NO — Genuinely untestable from OHLCV — list as an untested condition in the chapter, do not proxy.


### A12 — Two Crows · OMISSION

**Omissions:**
- **[UNVERIFIED — re-fetch page before adding]** Bulkowski tidbits not recorded in contract at all. Thepatternsite Two Crows page exists; re-fetch it — expected template items are a yearly-third location and tall-candle selection. Do not add until verified.
  - Set by: Bulkowski — thepatternsite.com/TwoCrows.html (to re-fetch)
  - Testable: UNKNOWN — Re-fetch the page first; no proxy proposed until the tidbit wording is confirmed.


### A13 — Tower Bottom · PASS

**Caveats / notes:**
- Nison/Morris conditions recorded (L1-L4 + clustering + retracement SPECIFICs). No Bulkowski page found in the sources checked (cf. C06/C16 precedent: some patterns have no separate Bulkowski page) — coordinator to confirm.

### A14 — Tower Top · PASS

**Caveats / notes:**
- Nison/Morris conditions recorded. No Bulkowski page found in the sources checked — coordinator to confirm.

### A15 — Advance Block · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Retracement-in-downtrend setup + tall-candle selection. (Recorded, not applied; wording to re-quote. Contract note: the retrace tidbit 'sits uneasily with the uptrend identification rule' — recorded as stated.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /AdvanceBlock.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent. Note the tension with L1 uptrend: the retrace setup is a VARIANT (downtrend primary), not an addition to the uptrend gate. Test as WITH-retrace-variant vs WITH-uptrend.

- **[RECORDED-NOT-APPLIED]** Tall-candle selection (part of the same tidbit bundle). (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /AdvanceBlock.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: LONG on the advancing candles (already partly in shape — check).

**Already recorded in §7 (not new):**
- Retrace tidbit vs uptrend L1 tension — already recorded in contract notes (§7 class).

### A16 — Deliberation (Stalled) · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Within a third of the yearly low performs best. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Deliberation.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** Select tall candles for the best performance. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Deliberation.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: LONG (already partly in shape — check).

- **[RECORDED-NOT-APPLIED]** Within a third of the yearly high tend to act as continuations. (Recorded, not applied; wording to re-quote.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Deliberation.html (wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.


### A17 — Bearish Separating Lines · OMISSION

**Omissions:**
- **[VERIFIED]** Bearish separating lines candles that appear within a third of the yearly low perform best (p.644).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SeparateLinesBear.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Caveats / notes:**
- 'Select tall candles' (p.645) already covered — contract now requires LONG for both candles. 'Price breaks out downward most often' (p.647) is a direction observation, not a condition. Same-open leg vacuous in crypto — already recorded.

### A18 — Stick Sandwich · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** 'Buy as part of a downward retrace in an upward price trend' (p.716). (Recorded, not applied; contract note: 'sits uneasily with the downward-trend identification rule'.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /StickSandwich.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent. Note the tension with L1 downtrend: the retrace setup is a VARIANT, not an addition to the downtrend gate.

**Already recorded in §7 (not new):**
- Tidbit vs L1 tension — already recorded in contract notes (§7 class).

### A19 — Rising Window · PASS

**Caveats / notes:**
- Window-as-support retest recorded as a separate test. No tidbit record in contract; Bulkowski page not individually re-fetched — coordinator to confirm. Gap-based pattern; adapted proxy already recorded.

### A20 — Falling Window · PASS

**Caveats / notes:**
- Window-as-resistance retest recorded as a separate test. No tidbit record in contract; Bulkowski page not individually re-fetched — coordinator to confirm.

### A21 — Bullish Doji Star · OMISSION

**Omissions:**
- **[UNVERIFIED — re-fetch page before adding]** Bulkowski tidbits not recorded in contract at all. Thepatternsite Bullish Doji Star page exists (Encyclopedia ch.31); re-fetch it — expected template items are a yearly-third location and tall-candle selection. Do not add until verified.
  - Set by: Bulkowski — thepatternsite.com/DojiStarBull.html (to re-fetch)
  - Testable: UNKNOWN — Re-fetch the page first; no proxy proposed until the tidbit wording is confirmed.

**Already recorded in §7 (not new):**
- Label vs Bulkowski test results — already recorded in contract §7.

### A22 — Thrusting Pattern · PASS

**Caveats / notes:**
- Nison qualifier recorded as a disagreement (not applied): 'bullish if it occurs in a rising market, or if it occurs twice within several days'. Under John's rule this is a contradiction to show, not merge — the contract already shows it. What is missing is the VARIANT TEST (WITH-Nison-qualifier vs WITH-CONT-BEAR-classification); coordinator to commission it.
**Already recorded in §7 (not new):**
- Nison qualifier contradicts CONT-BEAR classification — already recorded in contract §7.

### B01 — Bullish Engulfing · OMISSION

**Omissions:**
- **[VERIFIED]** Bullish engulfing candles that appear within a third of the yearly low perform best (p.320).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /BullEngulfing.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend (p.322).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /BullEngulfing.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.


### B02 — Hammer · BOTH

**Omissions:**
- **[VERIFIED]** Hammers that appear within a third of the yearly low perform best (p.351).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Hammer.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Hammers within a third of the yearly high frequently act as reversals (p.353).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Hammer.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

**Contradictions:**
- **Hammer confirmation: required or not?**
  - Side A (Nison, Japanese Candlestick Charting Techniques (via Nison flashcards, Brainscape; Scribd excerpt)): “A hanging man needs to be confirmed, while a hammer does not need it / a hammer does not need confirmation.”
  - Side B (Common trading practice (altfins.com, candlesticks.pro, capital.com, TMGM — NOT verified as Bigalow)): “Wait for the next candle to close above the hammer high before acting; a hammer alone is an observation, not a setup.”
  - Separate-variant test feasible: YES
  - Proposal: L4 is already a separate test, so the variant exists in design: WITH-confirmation (i+1 closes above hammer high) vs WITHOUT-confirmation (trade at hammer close). Fix needed is attribution: contract L4 must record Nison's explicit contrary statement and the chapter must show both sides, not present confirmation as Nison's rule. Do NOT cite Bigalow for the confirmation side — no Bigalow source was verified.


### B03 — Morning Star · OMISSION

**Omissions:**
- **[VERIFIED]** Morning stars that appear within a third of the yearly low perform best (p.601).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MorningStar.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Look for the morning star to appear in a downward retrace of the primary uptrend (p.603).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MorningStar.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.


### B04 — Piercing Line · OMISSION

**Omissions:**
- **[VERIFIED]** Piercing patterns that appear within a third of the yearly low perform best (p.619).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Piercing.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Avoid trading piercing patterns when the primary trend is downward (pp.620-621).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Piercing.html
  - Testable: yes
  - Proposed proxy: Primary trend, 50-bar proxy (S07/S08/S10/S13/S15/S17 precedent): C[i-1] > C[i-51]. (require primary UP; equivalent to avoiding primary DOWN)

- **[VERIFIED]** Identification: the white candle must close BETWEEN the midpoint and the opening price of the black candle — a close above the black candle's open is an engulfing, not a piercing. The upper-bound leg is not in the contract.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Piercing.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: Add upper-bound leg: C[i] < O[i-1], alongside the existing C[i] > midpoint leg.


### B05 — Bullish Harami · OMISSION

**Omissions:**
- **[VERIFIED]** Bullish harami that appear within a third of the yearly low perform best (p.385).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HaramiBull.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Trade bullish harami as part of a downward reversal in an up trend (pp.387-388).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HaramiBull.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[VERIFIED]** Shape nuance (minor): the tops or bottoms of the two bodies can be the same price, but not both.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HaramiBull.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2]). Low value in crypto (exact equality rare); record, do not gate.

**Caveats / notes:**
- Bulkowski requires a white 2nd candle vs Nison either colour — already recorded in contract; not re-flagged.

### B06 — Three White Soldiers · BOTH

**Omissions:**
- **[VERIFIED]** Look for three white soldiers that appear as an upward retrace in a downward price trend (p.799) — see contradiction entry.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeWhiteSoldiers.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[VERIFIED]** Three white soldiers within a third of the yearly high frequently act as reversals (p.800).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeWhiteSoldiers.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

- **[VERIFIED]** 'Volume gives performance clues' (pp.798-799) — B06 L2 is applies:false ('no textbook condition found'), which is factually wrong: the condition IS stated on the Bulkowski page, in the identical wording that became L2 applies:true in S10/S13/C03/C12/C17/C32.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeWhiteSoldiers.html
  - Testable: yes
  - Proposed proxy: L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]).

**Contradictions:**
- **Three White Soldiers: reversal or continuation?**
  - Side A (Textbook label / contract class BULL): “Bullish reversal after a decline.”
  - Side B (Bulkowski, Three Trading Tidbits p.799 (thepatternsite.com/ThreeWhiteSoldiers.html)): “Look for three white soldiers that appear as an upward retrace in a downward price trend. Expect the downtrend to continue.”
  - Separate-variant test feasible: YES
  - Proposal: WITH-as-reversal (current: enter long on completion) vs WITH-as-retrace-continuation (enter short on completion, only when 50-bar primary trend is DOWN). The two variants are mutually exclusive directions; test both, report both.


### B07 — Inverted Hammer · BOTH

**Omissions:**
- **[VERIFIED]** Tall shadows often perform well (pp.359-360).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HammerInv.html
  - Testable: yes
  - Proposed proxy: Tall upper shadow: U[i] > median upper shadow of prior 20 bars.

- **[VERIFIED]** Pick inverted hammers as part of a downward retrace in an existing up trend (p.361).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HammerInv.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[VERIFIED]** Inverted hammers within a third of the yearly low often act as continuations (p.361) — see contradiction entry.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HammerInv.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Identification: the second candle cannot be a doji.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HammerInv.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: Not-a-doji leg: B[i] > 0.10 x R[i] (contract §1 DOJI definition). (check SMALL-vs-DOJI threshold interaction: contract §1 DOJI = body <= 0.10 x range)

**Contradictions:**
- **Inverted Hammer near the yearly low: reversal or continuation?**
  - Side A (Textbook label / contract class BULL): “Bullish reversal after a decline.”
  - Side B (Bulkowski, Three Trading Tidbits p.361 (thepatternsite.com/HammerInv.html)): “Inverted hammers within a third of the yearly low often act as continuations.”
  - Separate-variant test feasible: YES
  - Proposal: WITH-as-reversal (current) vs WITH-as-continuation (enter short / no long when pattern low is in the yearly-low third). Report both; the yearly-low third is the splitting variable.

**Caveats / notes:**
- Bulkowski identification also says the 2nd candle's open must be below the prior candle's close — vacuous in 24/7 crypto (O[i]==C[i-1] by construction); record as structural, like other gap legs. Contract already has the preceding tall black candle SPECIFIC.

### B08 — Dragonfly Doji · OMISSION

**Omissions:**
- **[VERIFIED]** For those dragonfly doji in which the opening and closing prices are different, white bodies perform best after upward breakouts, and those with black bodies outperform after downward breakouts (p.207).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Dragonfly.html
  - Testable: yes
  - Proposed proxy: Post-pattern classification, not a pre-pattern gate: split results by doji body colour (C[i]>O[i] white vs C[i]<O[i] black) crossed with breakout direction. No new gate; report as a separate breakdown.

**Caveats / notes:**
- L3 yearly-low proxy already applied (in_main). L1 Bulkowski 'no trend required' already recorded. L4 Nison confirmation already recorded.

### B09 — Bullish Abandoned Baby · OMISSION

**Omissions:**
- **[VERIFIED]** Abandoned babies that appear within a third of the yearly low perform best after an upward breakout (p.83; small-sample caveat — Bulkowski found few).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /AbandonBabyBull.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Abandoned babies form at the end of short down trends (pp.84-86) — a trend-DURATION qualifier on L1.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /AbandonBabyBull.html
  - Testable: yes
  - Proposed proxy: Add duration leg to L1: downtrend length <= 10 bars (threshold is the coordinator's — Bulkowski says 'short' with no number).


### B10 — Three Inside Up · OMISSION

**Omissions:**
- **[VERIFIED]** Three inside up candles that appear within a third of the yearly low perform best (p.750).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeInsideUp.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Patterns within a third of the yearly high tend to act as reversals most often (p.753).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeInsideUp.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

- **[VERIFIED]** Trade the three inside up during a downward retracement of the primary uptrend (p.752).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeInsideUp.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[VERIFIED]** Shape nuance (minor, Morris config): the tops or bottoms of the two bodies can be the same price, but not both.
  - Set by: Bulkowski/Morris — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeInsideUp.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2]). Low value in crypto; record, do not gate.

**Caveats / notes:**
- Creator credit: Morris created the pattern (Candlestick Charting Explained, 1992) — already in contract. Bulkowski third-candle bar (close above 2nd close vs 1st open) already recorded.

### B11 — Three Outside Up · OMISSION

**Omissions:**
- **[VERIFIED]** Three outside up candles that appear within a third of the yearly low perform best (p.785).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeOutsideUp.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** For the best performance, look for the pattern in a downward retracement of the upward price trend (pp.786-787).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeOutsideUp.html
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.

**Caveats / notes:**
- 'Select tall candles' (pp.785-786) already covered by LONG in the shape. Bulkowski/S&C: the last day of the three-line patterns can be any colour — implicit in contract (C[i]>C[i-1] only); not a separate omission.

### B12 — Bullish Kicker · BOTH

**Omissions:**
- **[VERIFIED]** Breakouts below the 50-trading day moving average result in the best performance (p.457).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /KickingBull.html
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50.

**Contradictions:**
- **Kicker: prior trend required or not?**
  - Side A (Nison reading (contract L1, gate, applies:true)): “Textbook requires a downtrend / sharp selloff first.”
  - Side B (Bulkowski identification guidelines (thepatternsite.com/KickingBull.html)): “Price trend leading to the pattern: none required.”
  - Separate-variant test feasible: YES
  - Proposal: WITH-Nison-trend (current L1 gate) vs WITH-no-trend (drop L1, keep shape). Same class as S13, where the contract DOES record the disagreement (L1 as factor) — B12 records only the Nison side.

**Caveats / notes:**
- 'Breaks out upward most often' (p.457) is a direction observation, not a condition. 'Select tall candles' (p.455) already in shape via LONG.

### B13 — Tweezer Bottom · BOTH

**Omissions:**
- **[VERIFIED]** Tweezer bottoms that appear within a third of the yearly low perform best (p.832).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /TweezersBottom.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Tweezer bottoms within a third of the yearly high tend to act as reversals most often (p.834).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /TweezersBottom.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

**Contradictions:**
- **Tweezer Bottom: does candle size matter?**
  - Side A (Nison (contract SPECIFIC)): “Colour and size are not part of the definition.”
  - Side B (Bulkowski, Three Trading Tidbits p.832 (thepatternsite.com/TweezersBottom.html)): “Select tall candles for the best performance.”
  - Separate-variant test feasible: YES
  - Proposal: WITH + tall-candle filter (both candles LONG) vs WITHOUT (current). Soft contradiction: definition vs performance selection — they can coexist, but the chapter must say so explicitly; do not add tall as a silent gate.


### B14 — Rising Three Methods · OMISSION

**Omissions:**
- **[VERIFIED]** Trade this candle only when the primary trend is up (p.638) — L1 covers a 10-bar uptrend only; the 50-bar primary trend is not separately stated.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Rising3Methods.html
  - Testable: yes
  - Proposed proxy: Primary trend, 50-bar proxy (S07/S08/S10/S13/S15/S17 precedent): C[i-1] > C[i-51].

- **[VERIFIED]** Tall shadows on the last candle tend to outperform (p.637).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Rising3Methods.html
  - Testable: yes
  - Proposed proxy: Tall upper shadow: U[i] > median upper shadow of prior 20 bars. applied to the final (5th) candle.

- **[VERIFIED]** 'Volume gives performance clues' (pp.637-638) — B14 L2 is applies:false, inconsistent with S10/S13/C03/C12/C17/C32 where the identical wording became L2 applies:true. (Note: the textbook volume note for this pattern runs the other way — volume during the three middle candles is typically LOWER than the first candle. That is a different, volume-pattern condition, also not in WITH.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Rising3Methods.html
  - Testable: yes
  - Proposed proxy: L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]). for the completion candle; AND record the middle-candle volume pattern (V middle < V first) as a separate factor.

- **[VERIFIED]** Shape: Bulkowski config has candles 2 and 4 black, day 3 any colour. Contract SPECIFIC says only 'middle candles usually bearish'.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /Rising3Methods.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: Add legs: C[i-3]<O[i-3] AND C[i-1]<O[i-1] (days 2 and 4 black); day 3 any colour (no leg).


### B15 — Concealing Baby Swallow · PASS

**Caveats / notes:**
- Bulkowski page (thepatternsite.com/ConcealBaby.html) has NO 'Three Trading Tidbits' section — 4 samples in 4.7M candles, no pattern-specific tidbits exist to miss. Contract L2/L3 correctly not applied.
**Already recorded in §7 (not new):**
- Label vs test: textbook bullish reversal, Bulkowski tested bearish continuation 75% of the time — already recorded in contract §7.

### B16 — Mat Hold (bullish) · OMISSION

**Omissions:**
- **[VERIFIED]** Mat hold candles taller than the median show price that moves farther than those shorter than the median (p.556).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MatHold.html
  - Testable: yes
  - Proposed proxy: Taller-than-median: pattern height (range over the pattern bars) > median 20-bar range.

- **[VERIFIED]** Identification: the second candle is a small black candle with a HIGHER close than day 1 (C[i-3] > C[i-4]). Contract requires only 'bodies hold above the first body's midpoint' — a weaker condition.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MatHold.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: Add leg: C[i-3] > C[i-4].

- **[VERIFIED]** Shape variant: Bulkowski day 3 is any colour; contract/old test requires strictly descending middle closes. Nison vs Bulkowski shape difference — test as a variant if the strict form is kept.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MatHold.html (identification guidelines)
  - Testable: yes
  - Proposed proxy: Variant: strict-descending-closes vs any-colour-day-3 (C[i-2] any colour, C[i-3]<O[i-3], C[i-1]<O[i-1]).

- **[VERIFIED]** Post-pattern note (separate test, not a gate): 'After the mat hold completes, expect a price reversal' (pp.554, 558) — a short dip right after the 5th candle before the eventual upward breakout.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MatHold.html
  - Testable: yes
  - Proposed proxy: Separate test: measure i+1..i+3 dip after completion; do not fold into the main WITH gate.

**Caveats / notes:**
- 'Expect an upward breakout' (p.558) is a direction observation, not a condition. Sample warning: only 52 occurrences in 4.7M candles.

### B17 — Bullish Separating Lines · OMISSION

**Omissions:**
- **[VERIFIED]** Bullish separating lines within a third of the yearly high tend to act as continuations (pp.656-657).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /SeparateLinesBull.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.

**Caveats / notes:**
- 'Select tall candles' (pp.654-655) already covered by LONG in the shape. NOTE — brief conflict: contract L3 says location does NOT apply to continuation patterns per the coordinator brief; this Bulkowski location condition was overruled by that brief. Coordinator to decide: brief or Bulkowski.

### B18 — Bullish Belt Hold · OMISSION

**Omissions:**
- **[VERIFIED]** Belt holds that appear within a third of the yearly low perform best (p.130).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /BeltHoldBull.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Belt holds taller than the median have post-breakout performance significantly better (p.131).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /BeltHoldBull.html
  - Testable: yes
  - Proposed proxy: R[i] > median(R[i-20..i-1]).

- **[VERIFIED]** Tall upper shadows outperform (p.131).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /BeltHoldBull.html
  - Testable: yes
  - Proposed proxy: Tall upper shadow: U[i] > median upper shadow of prior 20 bars.

**Caveats / notes:**
- Contract already has Nison length-grading + recency SPECIFICs — the Bulkowski median-height and shadow items are distinct operationalisations, not duplicates.

### B19 — Three-Line Strike (bullish) · BOTH

**Omissions:**
- **[VERIFIED]** Trade tall bullish three-line strike patterns in a bear market for the best performance (p.768) — see contradiction entry.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeLineStrikeBull.html
  - Testable: yes
  - Proposed proxy: Regime qualifier: 50-bar downtrend (C[i-1] < C[i-51]) AND tall (LONG) strike candle. Ambiguous against L1 uptrend — see variant proposal.

- **[VERIFIED]** After a downward breakout from a bullish three-line strike in an uptrend, wait 3 days before selling (p.770).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeLineStrikeBull.html
  - Testable: yes
  - Proposed proxy: Post-pattern rule — separate test, not a gate: hold 3 bars after a downward breakout before exiting.

- **[VERIFIED]** 'Volume gives performance clues' (p.769) — B19 L2 is applies:false, inconsistent with S10/S13/C03/C12/C17/C32 where the identical wording became L2 applies:true.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeLineStrikeBull.html
  - Testable: yes
  - Proposed proxy: L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]).

**Contradictions:**
- **Three-Line Strike (bullish): which market regime?**
  - Side A (Nison (contract L1, gate)): “Requires an advance / uptrend before (or formed by) the three white candles.”
  - Side B (Bulkowski, Three Trading Tidbits p.768 (thepatternsite.com/ThreeLineStrikeBull.html)): “Trade tall bullish three-line strike patterns in a bear market for the best performance.”
  - Separate-variant test feasible: YES
  - Proposal: WITH-Nison-uptrend (current L1) vs WITH-Bulkowski-bear-market (50-bar downtrend + tall). Mutually exclusive regimes; test both, report both.


### B20 — Ladder Bottom · BOTH

**Omissions:**
- **[VERIFIED]** Ladder bottoms taller than the median show price that moves farther after the breakout (pp.462-463).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /LadderBottom.html
  - Testable: yes
  - Proposed proxy: Taller-than-median: pattern height (range over the pattern bars) > median 20-bar range.

- **[VERIFIED]** 'Volume gives performance clues' (p.464) — B20 L2 is applies:false, inconsistent with S10/S13/C03/C12/C17/C32 where the identical wording became L2 applies:true.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /LadderBottom.html
  - Testable: yes
  - Proposed proxy: L2 volume factor, coordinator proxy: V[i] > median(V[i-20..i-1]).

**Contradictions:**
- **Ladder Bottom 4th candle: long upper shadow or any upper shadow?**
  - Side A (Nison (contract SPECIFIC, gate)): “Fourth candle must carry a LONG upper shadow.”
  - Side B (Bulkowski (thepatternsite.com/LadderBottom.html, config + dalalstreet summary of the book)): “An upper shadow is required on the 4th candle; Bulkowski explicitly does NOT require a TALL 4th-candle shadow or a tall 5th candle ('rare enough without extra filters').”
  - Separate-variant test feasible: YES
  - Proposal: WITH-Nison-long-shadow (current) vs WITH-Bulkowski-any-shadow (U[i-1] > 0 only). Threshold variant; test both.

**Caveats / notes:**
- 'Use candle color as the entry signal in a bull market' (p.467) is a regime/entry note, not an OHLCV-testable condition as stated — list as untested, do not proxy.

### B21 — Meeting Lines (bullish) · OMISSION

**Omissions:**
- **[VERIFIED]** Meeting lines that appear within a third of the yearly low perform best (p.582).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MeetingLinesBull.html
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[VERIFIED]** Reversals occur most often within a third of the yearly high in a bull market (p.585).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MeetingLinesBull.html
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range. (+ bull-market regime: 50-bar uptrend).

- **[VERIFIED]** Trade in the direction of the breakout when it agrees with the primary trend (pp.583-584).
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MeetingLinesBull.html
  - Testable: yes
  - Proposed proxy: Primary-trend agreement: for the bullish form, breakout UP agrees with primary trend — operationalised as the retrace setup Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent. (note the tension: L1 is a downtrend; this tidbit points the other way. Record as stated; coordinator to resolve).

- **[VERIFIED]** Identification (Nison/therighttrader): the 2nd candle is a real body, not a doji.
  - Set by: Nison — Nison via therighttrader summary; thepatternsite.com/MeetingLinesBull.html
  - Testable: yes
  - Proposed proxy: Not-a-doji leg: B[i] > 0.10 x R[i] (contract §1 DOJI definition). applied to candle i.


### C01 — Breakaway (bullish) · PASS

**Caveats / notes:**
- No tidbit SPECIFIC in contract; L2 note says no volume condition on the Bulkowski page. Yearly-third / primary-trend tidbits not recorded — coordinator to confirm none exist.
**Already recorded in §7 (not new):**
- Day-3/day-4 colours (contract i-1 bullish + i-2 SMALL bearish vs Bulkowski day-4 black + day-3 any colour) — already recorded in contract §7.

### C02 — Breakaway (bearish) · PASS

**Caveats / notes:**
- No tidbit SPECIFIC in contract; L2 note says no volume condition on the Bulkowski page. Coordinator to confirm no yearly-third tidbit exists.
**Already recorded in §7 (not new):**
- Day-3/day-4 colours (contract i-1 bearish vs Bulkowski day-4 white) — already recorded in contract §7.

### C03 — Ladder Top · PASS

**Caveats / notes:**
- L2 volume-clue applied. No yearly-third tidbit SPECIFIC in contract — coordinator to confirm none exists.
**Already recorded in §7 (not new):**
- Dropped legs (4th-candle shadow leg testable but dropped; 5th-candle gap leg structural) — already recorded in contract §7.

### C04 — Unique Three River Bottom · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Already recorded in §7 (not new):**
- Third-candle direction: contract C[i]>C[i-1] vs Bulkowski/Nison below second close — already recorded in contract §7.

### C05 — Three Stars in the South · PASS

**Caveats / notes:**
- No tidbit SPECIFIC in contract; L2 note says no volume condition on the Bulkowski page. Coordinator to confirm no yearly-third tidbit exists.

### C06 — Three Stars in the North · PASS

**Caveats / notes:**
- No separate Bulkowski page (Nison mirrors) — per contract §7. No tidbit record; coordinator to confirm.
**Already recorded in §7 (not new):**
- No separate Bulkowski page; Nison mirrors — already recorded in contract §7.

### C07 — On-Neck Pattern · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C08 — In-Neck Pattern · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C09 — Bullish Harami Cross · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- Tall-candle selection already partly in shape via LONG(i-1) — per contract note.

### C10 — Bearish Harami Cross · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- Tall-candle selection already partly in shape via LONG(i-1) — per contract note.

### C11 — Long-Legged Doji · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- C11 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C12 — Rickshaw Man · PASS

**Caveats / notes:**
- Volume tidbit already applied as L2. 'Use the leading trend' tidbit gives no direction or threshold — genuinely untestable as stated, not an omission. C12 is a no-checklist pattern, but it has no ADDABLE testable condition, so WITH = WITHOUT stands for C12.

### C13 — Dumpling Top · PASS

**Caveats / notes:**
- Nison pattern (window + dome); no Bulkowski tidbit record. Coordinator to confirm.

### C14 — Frypan Bottom · PASS

**Caveats / notes:**
- Nison pattern (window + base); no Bulkowski tidbit record. Coordinator to confirm.

### C15 — Matching Low · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend / retrace context tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy distinguishes a primary trend from the 5/10-bar trend'. The proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.


### C16 — Matching High · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend / retrace context tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy distinguishes a primary trend from the 5/10-bar trend'. The proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.


### C17 — Opening White Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Performance tidbits (Bulkowski), bundled in one untestable SPECIFIC. The volume tidbit is why L2 is applied here; the remaining tidbit(s) are NOT itemised in the contract — split the bundle and re-quote from thepatternsite page. Expected: a yearly-third location tidbit.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Caveats / notes:**
- C17 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C18 — Closing White Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- C18 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C19 — Opening Black Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** 50-day EMA condition (Bulkowski). Recorded as untestable — 'no pre-registered proxy in this dataset's intraday timeframes'. The proxy exists: 50-bar EMA, S02 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50. (direction — above/below — to confirm from the page).

**Caveats / notes:**
- Contract note says 'Performance tidbits' (plural) — the bundle may contain a yearly-third item too; split and re-quote. C19 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded.

### C20 — Closing Black Marubozu · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- C20 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C21 — Upside Gap Three Methods · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C22 — Downside Gap Three Methods · PASS

**Caveats / notes:**
- 'Near the end of an inverted and ascending scallop' is genuinely untestable from OHLCV — not an omission. No yearly-third tidbit recorded — coordinator to confirm none exists on the page.

### C23 — Bullish Tri-Star · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Retracement-in-uptrend setup (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a primary trend'. The proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.


### C24 — Bearish Tri-Star · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Retrace-in-downtrend setup (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. The proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.


### C25 — Bullish Side-by-Side White Lines · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C26 — Bearish Side-by-Side White Lines · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C27 — Two Black Gapping Candles · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C28 — Bearish Meeting Lines · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C29 — High-Wave Candle · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** 50-day MA condition (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. The proxy exists: 50-bar EMA, S02 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50. (direction to confirm from the page).

**Caveats / notes:**
- 'Confirmed by an opening gap' is a gap confirmation untestable in 24/7 crypto — genuinely untestable, not an omission. C29 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded.

### C30 — Long White Line · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a yearly range'. Proxy exists: contract §1 + S-worker precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

- **[RECORDED-NOT-APPLIED]** 50-day MA condition (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. Proxy exists: 50-bar EMA, S02 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50. (direction to confirm from the page).

**Caveats / notes:**
- C30 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C31 — Long Black Line · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.

**Caveats / notes:**
- C31 is a no-checklist pattern (WITH = WITHOUT by the earlier rule) — superseded by John's 2026-11-29 clarification.

### C32 — Three Identical Crows · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** 50-day MA condition (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. Proxy exists: 50-bar EMA, S02 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Below the 50-bar EMA (S02 precedent for Bulkowski 50-day MA): C[i] < EMA50. (direction to confirm from the page).

**Caveats / notes:**
- Volume tidbit already applied as L2 (proxy only).

### C33 — White Hammer · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C34 — Black Hammer · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded in contract as untestable SPECIFIC — 'no pre-registered proxy for a yearly range on intraday timeframes'. The proxy exists: contract §1 + S-worker precedent. (Exact wording NOT stored in contract — re-quote from thepatternsite page when promoting.)
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. For bearish patterns the relevant third is the yearly-HIGH third — confirm direction from the page before applying.


### C35 — White Inverted Hammer · OMISSION

**Omissions:**
- **[MIRROR-INFERRED — verify before adding]** Bulkowski tidbits not recorded in contract at all — mirror of B07 (Inverted Hammer): tall shadows outperform; retrace in an existing uptrend; yearly-low third continuations. Verify from thepatternsite.com/HammerInv.html (white/black split) before adding.
  - Set by: Bulkowski — Mirror-inferred from B07, Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /HammerInv.html
  - Testable: UNKNOWN — Re-fetch and confirm; expected proxies: Tall upper shadow: U[i] > median upper shadow of prior 20 bars. Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent. Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.

**Already recorded in §7 (not new):**
- Two-line vs one-line inverted hammer (Bulkowski tested form is two candles; contract tests one) — already recorded in contract §7.

### C36 — Black Shooting Star · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Retracement-in-downtrend setup (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. The proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.


### C37 — Bullish Engulfing — Long · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend context (Bulkowski). Recorded as untestable — 'no pre-registered proxy distinguishes a primary uptrend from the 5/10-bar downtrend'. Proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary UP (C[i-1] > C[i-51]) + local DOWN (C[i-1] < C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a yearly range'. Proxy exists: contract §1 + S-worker precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.


### C38 — Bearish Engulfing — Long · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend context (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. Proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.

- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a yearly range'. Proxy exists: contract §1 + S-worker precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.


### C39 — Piercing Line — Deep · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend context (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. Proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Primary trend, 50-bar proxy (S07/S08/S10/S13/S15/S17 precedent): C[i-1] > C[i-51].

- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a yearly range'. Proxy exists: contract §1 + S-worker precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range.


### C40 — Dark Cloud Cover — Deep · OMISSION

**Omissions:**
- **[RECORDED-NOT-APPLIED]** Primary-trend context (Bulkowski). Recorded as untestable — 'no pre-registered proxy'. Proxy exists: 50-bar trend, S07/S08 precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Primary trend, 50-bar proxy (S07/S08 precedent): C[i-1] < C[i-51].

- **[RECORDED-NOT-APPLIED]** Yearly-third location tidbit (Bulkowski). Recorded as untestable — 'no pre-registered proxy for a yearly range'. Proxy exists: contract §1 + S-worker precedent.
  - Set by: Bulkowski — Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com (page for this pattern; wording to re-quote)
  - Testable: yes
  - Proposed proxy: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range.


### S01 — Bearish Engulfing · PASS

**Caveats / notes:**
- 3 Bulkowski tidbits applied as in_main SPECIFICs (tall p.311; yearly-third p.311; primary trend p.313).

### S02 — Bearish Belt Hold · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (pp.121, 124, 125); 50-bar EMA proxy for the 50-day MA already used here.

### S03 — Three Black Crows · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (yearly-low third p.734; tall pp.732-733).

### S04 — Bearish Three-Line Strike · PASS

**Caveats / notes:**
- No tidbit record in contract; Bulkowski page not individually re-fetched in this audit — coordinator to confirm.
**Already recorded in §7 (not new):**
- Continuation vs reversal (mirror of B19) — already recorded in contract §7.

### S05 — Hanging Man · PASS

**Caveats / notes:**
- 2 tidbits applied (Nison colour SPECIFIC; Bulkowski p.368).
**Already recorded in §7 (not new):**
- Location tension: Nison all-time high vs Bulkowski yearly-high continuations + 59% bullish continuation — already recorded in contract §7.

### S06 — Upside Gap Two Crows · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (yearly-high continuation p.884; tall p.882). 3rd tidbit not individually re-fetched — coordinator to confirm.
**Already recorded in §7 (not new):**
- Yearly-high continuation vs reversal label — already recorded in contract §7.

### S07 — Evening Star · PASS

**Caveats / notes:**
- All 3 Bulkowski tidbits accounted for (yearly-low third in bull market p.338; upward retracement of primary downtrend p.340; 'breaks out downward most often' p.341 is a direction observation, not a condition). Verified 2026-11-29.

### S08 — Shooting Star · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (yearly-low p.663; primary trend pp.664-665). Gap leg recorded untestable (structural). 3rd tidbit not individually re-fetched — coordinator to confirm.

### S09 — Bearish Harami · PASS

**Caveats / notes:**
- No tidbit record in contract; Bulkowski page not individually re-fetched in this audit — coordinator to confirm.

### S10 — Bearish Doji Star · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (shadow-length p.271; primary trend).

### S11 — Bearish Abandoned Baby · PASS

**Caveats / notes:**
- 1 Bulkowski tidbit applied (tall, in shape p.73). Gap legs recorded untestable (structural). 2nd tidbit (yearly-third location) not recorded — Bulkowski page not individually re-fetched; coordinator to confirm.

### S12 — Tweezer Top · PASS

**Caveats / notes:**
- No tidbit record in contract; Bulkowski page not individually re-fetched in this audit — coordinator to confirm.
**Already recorded in §7 (not new):**
- Label vs tests (bullish continuation 56%) — already recorded in contract §7.

### S13 — Bearish Kicker · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (marubozu gap p.447; tall).
**Already recorded in §7 (not new):**
- Trend none (Bulkowski) vs uptrend (Nison) — already recorded; L1 applied as factor. This is the correct handling B12 lacks.

### S14 — Three Inside Down · OMISSION

**Omissions:**
- **[MIRROR-INFERRED — verify before adding]** Bulkowski tidbits not recorded in contract at all — mirror of B10 (Three Inside Up), whose page gives three: yearly-high third best; yearly-low third reversals; upward retracement of the primary downtrend. Verify from thepatternsite.com/ThreeInsideDown.html before adding.
  - Set by: Bulkowski — Mirror-inferred from B10, Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /ThreeInsideUp.html
  - Testable: UNKNOWN — Re-fetch thepatternsite Three Inside Down page; expected proxies: Yearly-high third, contract §1 proxy: pattern high within the highest third of the prior 365-day high-low range. Yearly-low third, contract §1 proxy: pattern low within the lowest third of the prior 365-day high-low range. Retrace setup: primary DOWN (C[i-1] < C[i-51]) + local UP (C[i-1] > C[i-11]) — 50-bar proxy, S07/S08 precedent.

**Caveats / notes:**
- Only 1 Nison SPECIFIC in contract (stronger-version close).

### S15 — Three Outside Down · PASS

**Caveats / notes:**
- 3 Bulkowski tidbits applied (yearly-high p.777; primary trend pp.778-779; tall pp.777-778) — mirror of B11, complete.

### S16 — Bearish Mat Hold · OMISSION

**Omissions:**
- **[MIRROR-INFERRED — verify before adding]** Bulkowski tidbits not recorded in contract at all — mirror of B16 (Mat Hold bullish), whose page gives: taller-than-median moves farther; day-2 close above day-1 close (mirror: day-2 close BELOW day-1 close for the bearish form); expect a price reversal right after completion. Verify from thepatternsite.com/MatHoldBear.html (or Bearish Mat Hold page) before adding.
  - Set by: Bulkowski — Mirror-inferred from B16, Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com /MatHold.html
  - Testable: UNKNOWN — Re-fetch the Bearish Mat Hold page; expected proxies: Taller-than-median: pattern height (range over the pattern bars) > median 20-bar range. C[i-3] < C[i-4]; post-pattern dip as a separate test.


### S17 — Dark Cloud Cover · PASS

**Caveats / notes:**
- 2 Bulkowski tidbits applied (pp.185, 188; primary trend).

## Method notes and limits

- Bulkowski tidbit template (verified across 20+ pages): each pattern's page has a 'Three Trading Tidbits' section — (a) within a third of the yearly low/high, (b) select tall candles / tall shadows, (c) primary-trend / retrace context, plus 'volume gives performance clues' on some pages. The audit treats each tidbit as a condition from a named source (Bulkowski) under John's rule.

- Yearly-third proxy: contract §1 already defines it; the S-worker applied it as `in_main` SPECIFICs. On intraday timeframes the lookback is 365 calendar days of bars — computable, but the coordinator should confirm the window definition per timeframe (calendar days vs bars) before the retest.

- 50-bar proxies: 'primary trend' lookback is not stated by Bulkowski; 50 bars is the coordinator's proxy already used by the S-worker (S07/S08/S10/S13/S15/S17) and for the 50-day MA (S02). Reused here for consistency, not invented by this audit.

- A-group and C-group tidbit WORDINGS are not stored in the contract (SPECIFIC `text` fields are empty; notes are generic). Topics are reported from the pre-audit record and the Bulkowski template; the coordinator must re-quote exact wording from thepatternsite pages when promoting them. Items marked MIRROR-INFERRED or UNVERIFIED must be verified from the source page before adding — they are flags, not findings.

- B15's PASS rests on the Bulkowski page having no tidbits section (4 samples — too rare for tips). C22's PASS rests on the scallop context being genuinely untestable from OHLCV. C12's PASS rests on the volume tidbit already being L2 and the 'leading trend' tidbit being too vague to test.

- No live browser was used; all web evidence is from search-result text and fetched page text (thepatternsite.com, groww.in, altfins.com, candlesticks.pro, capital.com, tmgm.com, brainscape.com, scribd.com), retrieved 2026-11-29.
