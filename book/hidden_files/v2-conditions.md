# Book v2 — conditions contract (Phase A reconciliation)

**Status:** merged contract for the v2 retest. 100 patterns in order B01–B21,
S01–S17, A01–A22, C01–C40. Sources: the four verified slices
(`v2-conditions/b-patterns.json`, `s-patterns.json`, `a-patterns.json`,
`c-patterns.json`), the 60-pattern shape contract
(`~/workspace/gate-scanner/research/phase9/definitions.md`) and the 40-pattern
shape contract
(`~/workspace/gate-scanner/research/book-200coin-1000day/patterns/definitions-40new.md`).
No condition, threshold or quote was invented in the merge; no shape
definition was changed. Machine-readable contract: `v2-conditions.json`.
Retest checklist: `v2-conditions-checklist.json`. Generators:
`v2-conditions/merge_v2.py`, `v2-conditions/build_checklist.py`.

**Contract v2 (2026-11-29):** the multi-source audit (`v2-multisource-audit.json`,
119 omissions across 70 patterns, 8 contradictions) was applied by
`v2-conditions/apply_multisource_audit_v2.py` — see §10. Totals now **724
conditions** (242 gates / 482 factors), **413** applying `in_main`, **99**
patterns with a checklist (only C12 stays checklist-free), checklist **320
entries, 220 implementable / 100 not**. v1 files backed up as
`v2-conditions-v1.json` / `v2-conditions-checklist-v1.json`. Full change log:
`v2-conditions-v2-changes.md`.

## 1. What WITH means

- **WITHOUT** = the contracted shape alone (as the old test ran it, including
  its adapted gap legs and its 5-bar trend where the contract required one).
- **WITH** = shape + every condition with `applies: true` and
  `testable: in_main` — the standard layers in §2 plus the SPECIFIC items in
  `v2-conditions-checklist.json` whose `implementable` is true. A SPECIFIC
  item with `implementable: false` is recorded in the checklist with its
  reason and is NOT silently replaced by a different rule.
- **Strength does not change WITH membership.** Every applies/in_main
  condition is in WITH whether it is tagged `gate` or `factor`. Strength
  only labels how the textbook states it (§3); the closing chapter tests
  WITH-gates-only vs WITH-full-checklist (§8).
- **L4 is never in WITH.** Confirmation (candle i+1) is a separate test in
  the closing chapter, for 71 patterns (`confirmation_separate: true`).
- **NEUT patterns** (5: A01, A03, C11, C12, C29) have direction
  `"none"`. Their `with_layers` apply for context (A01/A03: L3; C11/C12/C29:
  none — no checklist), and the outcome is P(up)/P(down), not a win rate.
- **No-checklist patterns (11)** have `with_layers: []` and
  `with_specific: []`: WITH equals WITHOUT for them, by John's rule. Note
  C12 and C17 record an L2 item as `applies: true` in their slices
  (Bulkowski's "volume gives performance clues" proxy); that item is a
  performance clue, not a gate, and the no-checklist rule overrides it —
  WITH = WITHOUT for C12/C17 as well.
- **Conventions used when writing exact rules** (stated here, not hidden):
  `i` is the completion candle; `O[first candle]` / `C[first candle]` refer
  to the first candle of the pattern as defined in the shape contracts.
  `LONG` = body >= 2x the median body of the prior 20 bars; `DOJI` = body
  <= 0.10x range; `B[k]` = |O[k]-C[k]|; `U[k]`/`W[k]` = upper/lower shadow.
  The 50-bar "primary trend" proxy (S01/S07/S08/S10/S15/S17) uses the L1
  close-to-close form: `C[i-1] < C[i-51]` for a 50-bar downtrend.
  The yearly-low/high proxies use the prior 365 days of bars within the
  1000-day window. B06-S1 reads "bodies similar in size or growing" as the
  named warning only — third body does not shrink (`B[i] >= B[i-1]`); no
  tolerance for "similar" is stated, so it is not separately tested.

## 2. Standard layers L1–L4 (exact proxy formulas)

- **L1 — prior trend.** 5-bar AND 10-bar trend in the pattern's direction,
  plus a magnitude leg:
  `C[i-1] < C[i-6] AND C[i-1] < C[i-11]` (downtrend) or
  `C[i-1] > C[i-6] AND C[i-1] > C[i-11]` (uptrend), and
  `|C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|` for that
  coin/timeframe. The textbook states only the direction; the 10-bar window
  and the 0.5x magnitude leg are the coordinator's operational proxy.
  Applies to 85 patterns. (NEUT patterns have no L1; B08/A02
  have none required by Bulkowski, so L1 is not applied there; S13 applies
  under the Nison reading — see §6.)
- **L2 — volume.** `V[i] > median(V[i-20..i-1])` (completion-candle volume
  above the median volume of the prior 20 bars). The textbook never states a
  volume number; this is the coordinator's proxy. Applies to
  13 patterns. **No L2 item anywhere is tagged `gate`**
  (§3): every volume condition in the sources is stated as a clue or a
  factor, never as a requirement.
- **L3 — location (reversal extreme).** Bullish: pattern low within 2% of
  the 20-bar low, `L[i] <= min(L[i-20..i-1]) * 1.02`. Bearish: pattern high
  within 2% of the 20-bar high, `H[i] >= max(H[i-20..i-1]) * 0.98`.
  The textbook states "at support/resistance" / "at a level that matters"
  with no distance; the 20-bar/2% form is the coordinator's proxy. Applies
  to 47 patterns. Not applied to continuations, neutrals,
  or single long/marubozu lines.
- **L4 — confirmation, SEPARATE.** `C[i+1]` closes in the pattern
  direction beyond the completion close: `C[i+1] > C[i]` (bullish),
  `C[i+1] < C[i]` (bearish). Applies to 67 patterns.
  **Reason L4 is separate and not in the main WITH test:** it uses candle
  i+1, so folding it into a C[i]-based outcome would mechanically inflate
  the with-condition win% — the entry trigger (i+1 close) would be part of
  the outcome window it is supposed to predict. It is tested on its own in
  the closing chapter as an entry trigger. Note the textbook confirmation is
  usually stricter than the proxy — a close above the top / below the bottom
  of the whole pattern, not merely beyond the completion close; the
  difference is recorded per pattern in the JSON notes.

## 3. Strength tag (`gate` vs `factor`)

Rule recorded in the contract: `gate` if the notes/source wording states the
condition as required/necessary ("must", "requires", "only counts when",
"confirmation required", "needs", or — for an L1/L4 that applies — an
identification-guideline trend / a confirmation definition); `factor` if it
states it as increasing effectiveness or carrying more weight ("factor
increasing effectiveness", "carries more weight", "performs best",
"performance clue/tidbit", "stronger when", "warning", "tends to", "most
often", "select tall candles", …). A condition that does not apply is never
a gate. Where sources disagree on whether a requirement exists at all (one
case: S13 L1), it is tagged `factor` — never upgrade a factor to a gate.
Where the wording is genuinely ambiguous, it is tagged `factor` and counted
below as an ambiguous fallback.

Totals over all 612 conditions: **234 gates, 378 factors.**

| Group | Gates | Factors |
|-------|-------|---------|
| B (B01–B21) | 51 | 71 |
| S (S01–S17) | 27 | 70 |
| A (A01–A22) | 38 | 97 |
| C (C01–C40) | 118 | 140 |
| **Total** | **234** | **378** |

Tagging reasons: 146 gates by identification-guideline/confirmation
requirement (L1/L4 that apply), 88 gates by a gate phrase in the source
wording, 88 factors by a factor phrase, 198 factors because the condition
does not apply, 91 factors by ambiguous fallback, 1 factor by disputed
requirement (S13 L1). All 234 gates are conditions with `applies: true`;
no `applies: false` condition is tagged `gate`. By layer (applies=true):
L1 84 gates / 1 factor (S13, disputed); L2 0 gates / 13 factors; L3 20
gates / 27 factors; L4 62 gates / 5 factors; SPECIFIC 68 gates / 134 factors.

## 4. Per-pattern checklist summary

Gate/factor counts are over all conditions recorded for the pattern
(including conditions that do not apply, which are always `factor`).
`Layers` is `with_layers` from the checklist file.

| ID | Name | Checklist? | Layers | Gates | Factors |
|----|------|------------|--------|-------|---------|
| B01 | Bullish Engulfing | yes | L1,L2,L3 | 2 | 4 |
| B02 | Hammer | yes | L1,L3 | 2 | 3 |
| B03 | Morning Star | yes | L1,L3 | 2 | 4 |
| B04 | Piercing Line | yes | L1,L2,L3 | 2 | 4 |
| B05 | Bullish Harami | yes | L1,L3 | 2 | 4 |
| B06 | Three White Soldiers | yes | L1,L3 | 2 | 4 |
| B07 | Inverted Hammer | yes | L1,L3 | 4 | 1 |
| B08 | Dragonfly Doji | yes | L2,L3 | 1 | 3 |
| B09 | Bullish Abandoned Baby | yes | L1,L3 | 2 | 4 |
| B10 | Three Inside Up | yes | L1,L3 | 2 | 3 |
| B11 | Three Outside Up | yes | L1,L2,L3 | 1 | 4 |
| B12 | Bullish Kicker | yes | L1,L2 | 3 | 3 |
| B13 | Tweezer Bottom | yes | L1,L3 | 3 | 2 |
| B14 | Rising Three Methods | yes | L1 | 4 | 3 |
| B15 | Concealing Baby Swallow | yes | L1 | 4 | 3 |
| B16 | Mat Hold (bullish) | yes | L1 | 3 | 4 |
| B17 | Bullish Separating Lines | yes | L1 | 2 | 4 |
| B18 | Bullish Belt Hold | yes | L1,L3 | 1 | 4 |
| B19 | Three-Line Strike (bullish) | yes | L1 | 3 | 3 |
| B20 | Ladder Bottom | yes | L1,L3 | 4 | 3 |
| B21 | Meeting Lines | yes | L1,L3 | 2 | 4 |
| S01 | Bearish Engulfing | yes | L1,L2,L3 | 2 | 5 |
| S02 | Bearish Belt Hold | yes | L1,L3 | 2 | 4 |
| S03 | Three Black Crows | yes | L1,L3 | 2 | 4 |
| S04 | Bearish Three-Line Strike | yes | L1 | 2 | 2 |
| S05 | Hanging Man | yes | L1,L3 | 2 | 4 |
| S06 | Upside Gap Two Crows | yes | L1 | 1 | 5 |
| S07 | Evening Star | yes | L1 | 1 | 5 |
| S08 | Shooting Star | yes | L1,L3 | 2 | 5 |
| S09 | Bearish Harami | yes | L1 | 1 | 3 |
| S10 | Bearish Doji Star | yes | L1,L2 | 2 | 4 |
| S11 | Bearish Abandoned Baby | yes | L1 | 1 | 5 |
| S12 | Tweezer Top | yes | L1 | 2 | 2 |
| S13 | Bearish Kicker | yes | L1,L2 | 1 | 5 |
| S14 | Three Inside Down | yes | L1 | 2 | 3 |
| S15 | Three Outside Down | yes | L1 | 1 | 6 |
| S16 | Bearish Mat Hold | yes | L1 | 1 | 4 |
| S17 | Dark Cloud Cover | yes | L1,L2 | 2 | 4 |
| A01 | Doji (standard) | yes | L3 | 1 | 5 |
| A02 | Gravestone Doji | yes | L3 | 1 | 4 |
| A03 | Spinning Top | yes | L3 | 0 | 7 |
| A04 | White Marubozu | NO | — | 1 | 4 |
| A05 | Black Marubozu | NO | — | 1 | 4 |
| A06 | Falling Three Methods | yes | L1 | 3 | 3 |
| A07 | Morning Doji Star | yes | L1 | 2 | 4 |
| A08 | Evening Doji Star | yes | L1 | 2 | 4 |
| A09 | Upside Tasuki Gap | yes | L1 | 1 | 5 |
| A10 | Downside Tasuki Gap | yes | L1 | 1 | 5 |
| A11 | Homing Pigeon | yes | L1 | 2 | 5 |
| A12 | Two Crows | yes | L1 | 3 | 3 |
| A13 | Tower Bottom | yes | L1 | 2 | 4 |
| A14 | Tower Top | yes | L1 | 2 | 4 |
| A15 | Advance Block | yes | L1 | 2 | 5 |
| A16 | Deliberation (Stalled) | yes | L1 | 2 | 4 |
| A17 | Bearish Separating Lines | yes | L1 | 2 | 4 |
| A18 | Stick Sandwich | yes | L1 | 2 | 4 |
| A19 | Rising Window | yes | L1 | 2 | 5 |
| A20 | Falling Window | yes | L1 | 2 | 5 |
| A21 | Bullish Doji Star | yes | L1 | 2 | 4 |
| A22 | Thrusting Pattern | yes | L1 | 2 | 5 |
| C01 | Breakaway (bullish) | yes | L1,L3 | 4 | 3 |
| C02 | Breakaway (bearish) | yes | L1,L3 | 3 | 3 |
| C03 | Ladder Top | yes | L1,L2,L3 | 4 | 2 |
| C04 | Unique Three River Bottom | yes | L1,L3 | 5 | 3 |
| C05 | Three Stars in the South | yes | L1,L3 | 5 | 2 |
| C06 | Three Stars in the North | yes | L1,L3 | 6 | 1 |
| C07 | On-Neck Pattern | yes | L1 | 3 | 3 |
| C08 | In-Neck Pattern | yes | L1 | 3 | 4 |
| C09 | Bullish Harami Cross | yes | L1,L3 | 4 | 2 |
| C10 | Bearish Harami Cross | yes | L1,L3 | 4 | 2 |
| C11 | Long-Legged Doji | NO | — | 0 | 6 |
| C12 | Rickshaw Man | NO | — | 1 | 5 |
| C13 | Dumpling Top | yes | L1,L3 | 3 | 3 |
| C14 | Frypan Bottom | yes | L1,L3 | 3 | 3 |
| C15 | Matching Low | yes | L1,L3 | 4 | 3 |
| C16 | Matching High | yes | L1,L3 | 3 | 3 |
| C17 | Opening White Marubozu | NO | — | 2 | 4 |
| C18 | Closing White Marubozu | NO | — | 2 | 4 |
| C19 | Opening Black Marubozu | NO | — | 2 | 4 |
| C20 | Closing Black Marubozu | NO | — | 2 | 4 |
| C21 | Upside Gap Three Methods | yes | L1 | 4 | 3 |
| C22 | Downside Gap Three Methods | yes | L1 | 3 | 3 |
| C23 | Bullish Tri-Star | yes | L1,L3 | 3 | 3 |
| C24 | Bearish Tri-Star | yes | L1,L3 | 3 | 3 |
| C25 | Bullish Side-by-Side White Lines | yes | L1 | 2 | 4 |
| C26 | Bearish Side-by-Side White Lines | yes | L1 | 3 | 4 |
| C27 | Two Black Gapping Candles | yes | L1 | 3 | 4 |
| C28 | Bearish Meeting Lines | yes | L1,L3 | 2 | 4 |
| C29 | High-Wave Candle | NO | — | 1 | 5 |
| C30 | Long White Line | NO | — | 1 | 5 |
| C31 | Long Black Line | NO | — | 1 | 5 |
| C32 | Three Identical Crows | yes | L1,L2,L3 | 5 | 2 |
| C33 | White Hammer | yes | L1,L3 | 2 | 4 |
| C34 | Black Hammer | yes | L1,L3 | 2 | 4 |
| C35 | White Inverted Hammer | yes | L1,L3 | 3 | 3 |
| C36 | Black Shooting Star | yes | L1,L3 | 3 | 4 |
| C37 | Bullish Engulfing — Long | yes | L1,L3 | 3 | 4 |
| C38 | Bearish Engulfing — Long | yes | L1,L3 | 3 | 4 |
| C39 | Piercing Line — Deep | yes | L1,L3 | 4 | 4 |
| C40 | Dark Cloud Cover — Deep | yes | L1,L3 | 4 | 4 |

## 5. No-checklist patterns (11) — WITH equals WITHOUT

A04 White Marubozu, A05 Black Marubozu, C11 Long-Legged Doji, C12 Rickshaw
Man, C17 Opening White Marubozu, C18 Closing White Marubozu, C19 Opening
Black Marubozu, C20 Closing Black Marubozu, C29 High-Wave Candle, C30 Long
White Line, C31 Long Black Line. Each chapter must say so explicitly. Their
SPECIFIC entries in the JSON are Bulkowski performance tidbits and shape
clarifications only — no gating condition. (A04/A05's only applying condition
is the general Bulkowski breakout L4, which is a separate-test item, not a
main-test gate.)

## 6. Untestable conditions (93 entries across 67 patterns)

None of these was dropped. The dominant cause is 24/7 crypto structure:
gaps and opens below/above the prior range are impossible because open ==
prior close by construction; the old test's adapted replacements are already
in the shape and are not re-listed as new conditions.

- **B01 Bullish Engulfing**: 'At a known support level' beyond the L3 proxy (which named support level, trendline or prior low is not specified in the sources checked).
- **B02 Hammer**: 'At a support level / swing low' beyond the L3 proxy (which level counts as support is not specified).
- **B03 Morning Star**: Gap legs (star gaps below first body; third body gaps above star) — structurally impossible in crypto, no proxy invented.
- **B03 Morning Star**: 'At a level' beyond the L3 proxy (which level is not specified).
- **B04 Piercing Line**: Gap-down open (strict) — structurally impossible in crypto.
- **B04 Piercing Line**: 'Near key support levels' beyond the L3 proxy (which level is not specified).
- **B05 Bullish Harami**: 'At a tested level' beyond the L3 proxy (which level is not specified).
- **B06 Three White Soldiers**: Gap-up-open exclusion — structurally vacuous in crypto (opens equal prior closes by construction).
- **B07 Inverted Hammer**: 'At a low / support' beyond the L3 proxy (which level is not specified).
- **B08 Dragonfly Doji**: 'Near the yearly low / at a support level' beyond the L3 proxy (which level is not specified).
- **B09 Bullish Abandoned Baby**: Gap legs on both sides of the doji — structurally impossible in crypto (adapted form already used in the old test).
- **B10 Three Inside Up**: 'At a tested level' (harami leg) beyond the L3 proxy (which level is not specified).
- **B11 Three Outside Up**: 'At support' beyond the L3 proxy (which level is not specified).
- **B12 Bullish Kicker**: Strict gap between the bodies — structurally impossible in crypto (adapted form already used in the old test).
- **B12 Bullish Kicker**: 'Magnified in the overbought/oversold area' — no price-level proxy exists; not tested.
- **B13 Tweezer Bottom**: 'Where a level already exists' beyond the L3 proxy (which level counts is not specified).
- **B15 Concealing Baby Swallow**: Gap-down open of the third candle — structurally impossible in crypto (adapted form already used in the old test).
- **B16 Mat Hold (bullish)**: Gap-up of the second body — structurally impossible in crypto.
- **B16 Mat Hold (bullish)**: Exact floor of the pullback is stated two ways in sources checked (above the middle of the first body vs above the first candle's low) — disagreement recorded, no threshold invented.
- **B17 Bullish Separating Lines**: Same-open leg — vacuous in crypto (open equals prior close by construction).
- **B18 Bullish Belt Hold**: 'At a low price area' beyond the L3 proxy (which area counts is not specified).
- **B18 Bullish Belt Hold**: 'Has not appeared for a while' (recency) — no threshold stated in sources checked; not tested.
- **B19 Three-Line Strike (bullish)**: Whether the strike is a continuation (Nison) or a reversal (Bulkowski's data) — a source disagreement on the pattern's direction, not a testable condition; the chapter must report both.
- **B21 Meeting Lines**: Gap-down open of the second candle — structurally impossible in crypto.
- **B21 Meeting Lines**: 'After a long move into a level' beyond the L3 proxy (which level is not specified).
- **S01 Bearish Engulfing**: 'At a known resistance level' beyond the L3 20-bar-high proxy (Nison-derived guides) — no OHLCV definition of a 'known' level is stated; L3 is the proxy, not the thing itself.
- **S02 Bearish Belt Hold**: 'At a known resistance level' beyond the L3 proxy — no OHLCV definition of a 'known' level is stated in the textbook sources; L3 is the proxy.
- **S02 Bearish Belt Hold**: The 'prevailing (longer-term) trend' in Bulkowski's best setup (top of a retrace against the prevailing downtrend) has no textbook lookback stated; the 50-bar proxy in the SPECIFIC items is the coordinator's.
- **S03 Three Black Crows**: 'At a high price area' (Nison) beyond the L3 proxy — no OHLCV definition of the area is stated; L3 is the proxy.
- **S03 Three Black Crows**: Bulkowski's third tidbit ('look for an upward breakout from the three black crows', p.734) describes a setup where the pattern is followed by an UPWARD breakout in an upward primary trend — it contradicts the bearish-reversal label and is a trading-selection note, not a checklist gate; recorded here, not applied.
- **S05 Hanging Man**: 'Preferably at an all-time high' (Nison) — 'all-time' has no bounded lookback in the source; L3 (20-bar high) is the proxy.
- **S06 Upside Gap Two Crows**: The gap legs (second candle's body gapping above the first candle's body; third candle opening above the second candle's open) are structurally impossible in 24/7 crypto, where open == prior close; the old test's adapted form replaces the gap-up with H(i-1) > H(i-2). The strict textbook form is untestable in crypto.
- **S07 Evening Star**: 'At a high' / at resistance beyond the L3 proxy — no textbook resistance threshold is stated for this pattern in the sources checked, so L3 was not applied.
- **S07 Evening Star**: The star's gap legs (small body gapping above the bodies of both adjacent candles) are structurally impossible in 24/7 crypto; the old test drops the gaps and keeps the small middle body. The strict textbook form is untestable in crypto.
- **S08 Shooting Star**: 'Ideal shooting star gaps up from the prior body' (Nison) — strict gap impossible in 24/7 crypto; untestable in adapted form.
- **S08 Shooting Star**: 'At resistance' beyond the L3 proxy — no OHLCV definition of a 'known' resistance level is stated; L3 is the proxy.
- **S09 Bearish Harami**: 'At a known resistance level' — stated only in non-textbook trading guides, not in Nison/Bulkowski/Groww sources checked; no textbook resistance condition exists for this pattern, so L3 was not applied.
- **S10 Bearish Doji Star**: Bulkowski's volume tip ('Volume gives performance clues', p.270) states no direction or threshold — the L2 threshold is the coordinator's proxy, not Bulkowski's.
- **S10 Bearish Doji Star**: The gap leg (doji body gapping above the first candle's body) is structurally impossible in 24/7 crypto; the old test's adapted form replaces it with H(i) > H(i-1) (doji extends above the prior high). The strict textbook form is untestable in crypto.
- **S11 Bearish Abandoned Baby**: Strict gap legs (doji's shadows fully above the first candle's high; third candle's upper shadow below the doji's low) are structurally impossible in 24/7 crypto; the old test's adapted form replaces them with range offsets.
- **S12 Tweezer Top**: 'At a known resistance level' beyond the shared high itself — the shared high IS the level; no separate textbook resistance condition was found in the sources checked.
- **S13 Bearish Kicker**: The gap leg (black marubozu gapping down below the white marubozu, no overlap) is structurally impossible in 24/7 crypto; the old test's adapted form drops it and keeps only C[i] < O[i-1]. The strict textbook form is untestable in crypto.
- **S13 Bearish Kicker**: Bulkowski's volume tip ('Volume gives performance clues', p.448) states no direction or threshold — the L2 threshold is the coordinator's proxy, not Bulkowski's.
- **S14 Three Inside Down**: 'At a prior high / key level' — stated only in non-textbook terminals and guides, not in Nison/Bulkowski/Groww sources checked; no textbook location condition exists for this pattern, so L3 was not applied.
- **S16 Bearish Mat Hold**: The falling-window gap after candle one (Nison's mat-hold tell) is structurally impossible in 24/7 crypto; the old test's adapted form omits it, so the old test cannot separate Mat Hold from Falling Three Methods on this leg.
- **S17 Dark Cloud Cover**: 'At or near known resistance' — stated only in non-textbook guides, not in Nison/Bulkowski/Groww sources checked; no textbook resistance condition exists for this pattern, so L3 was not applied.
- **S17 Dark Cloud Cover**: The gap-up open leg (second candle opening above the first candle's high) is structurally impossible in 24/7 crypto; the old test's adapted form replaces it with H(i) > H(i-1). The strict textbook form is untestable in crypto.
- **S17 Dark Cloud Cover**: 'The deeper the close into the first body, the stronger the signal' (Nison-derived guides) is a gradient with no stated threshold, so no gate was built from it.
- **A07 Morning Doji Star**: Gap legs (doji gaps below the first body; third body gaps above the doji) — structurally impossible in crypto, no proxy invented.
- **A08 Evening Doji Star**: Gap legs (doji gaps above the first body; third body gaps below the doji) — structurally impossible in crypto, no proxy invented.
- **A09 Upside Tasuki Gap**: Gap between the shadows of the first two candles (Bulkowski) — structurally impossible in crypto, no proxy invented.
- **A10 Downside Tasuki Gap**: Gap between the shadows of the first two candles (Bulkowski) — structurally impossible in crypto, no proxy invented.
- **A11 Homing Pigeon**: 'Reversals occur on the right of an inverted and ascending scallop' (Bulkowski tidbit) — a chart-pattern context, not definable from OHLCV alone.
- **A12 Two Crows**: Gap of the second black body above the prior body (Bulkowski) — structurally impossible in crypto; the old test used the adapted high-above-high leg.
- **A13 Tower Bottom**: How far the final white candle must retrace the first black candle ('closes near the first open' / 'rebuilds a large part') — no numeric threshold stated in sources checked.
- **A13 Tower Bottom**: The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated.
- **A14 Tower Top**: How far the final black candle must retrace the first white candle ('closes near the first open' / 'erases most of the rise') — no numeric threshold stated in sources checked.
- **A14 Tower Top**: The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated.
- **A17 Bearish Separating Lines**: Common opening price of the two candles (Bulkowski) — vacuous in crypto (open equals prior close by construction); the only testable form is the strict version (first candle a doji).
- **A19 Rising Window**: Strict gap: yesterday's high below today's low (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.
- **A19 Rising Window**: Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked.
- **A20 Falling Window**: Strict gap: first candle's low above the next bar's high (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.
- **A20 Falling Window**: Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked.
- **A21 Bullish Doji Star**: Doji body gaps below the prior body (Bulkowski/Nison) — structurally impossible in crypto; the old test used the adapted below-prior-low leg.
- **A22 Thrusting Pattern**: White candle opens below the prior low (Bulkowski/Nison gap-open leg) — structurally impossible in crypto; the old test dropped it.
- **C01 Breakaway (bullish)**: Textbook gap down between candles 1 and 2 (O[i-3] < L[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C01 Breakaway (bullish)**: Fifth-candle recovery depth ('closes within the gap') — qualitative in textbook; contract midpoint is an operationalisation, not a textbook threshold.
- **C02 Breakaway (bearish)**: Textbook gap up between candles 1 and 2 (O[i-3] > H[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C02 Breakaway (bearish)**: Fifth-candle recovery depth — qualitative in textbook; contract midpoint is an operationalisation.
- **C03 Ladder Top**: Fifth-candle gap open above/below the prior body — structurally impossible in 24/7 crypto (open == prior close).
- **C04 Unique Three River Bottom**: Third-candle 'below the second close' leg as stated is testable, but the contract's opposite leg means the textbook pattern was not what was tested — listed here as a discrepancy, not a dropped condition.
- **C06 Three Stars in the North**: Bulkowski has no separate 'Three Stars in the North' page on thepatternsite.com; the pattern is documented as Nison's mirror of the South pattern. No Bulkowski-specific condition was found for the North form — the checklist above is the Nison mirror.
- **C07 On-Neck Pattern**: Second candle opens below the first candle's low — structurally impossible in 24/7 crypto (open == prior close).
- **C08 In-Neck Pattern**: Second candle opens below the first candle's low — structurally impossible in 24/7 crypto.
- **C08 In-Neck Pattern**: 'Just into the body' — no textbook threshold; contract's 25% cap is an operationalisation.
- **C13 Dumpling Top**: Textbook downside window (gap down from the dome) — structurally impossible in 24/7 crypto; adapted 'closes below the cluster' replacement already in shape.
- **C13 Dumpling Top**: Number of candles in the dome — Nison states no fixed count; the contract's 3 small candles is an operationalisation.
- **C14 Frypan Bottom**: Textbook upside window (gap up from the base) — structurally impossible in 24/7 crypto; adapted 'closes above the cluster' replacement already in shape.
- **C14 Frypan Bottom**: Number of candles in the base — Nison states no fixed count.
- **C16 Matching High**: No separate Bulkowski 'Matching High' page was found; the checklist is the mirror of the Matching Low page, per the definitions file's Nison+Bulkowski source mapping.
- **C21 Upside Gap Three Methods**: Textbook gap between the two white candles, including shadows — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C22 Downside Gap Three Methods**: Textbook gap between the two black candles, including shadows — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C22 Downside Gap Three Methods**: 'Near the end of an inverted and ascending scallop' — no pre-registered proxy.
- **C25 Bullish Side-by-Side White Lines**: Textbook gap between the first candle and the last two — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C25 Bullish Side-by-Side White Lines**: Textbook 'same open' leg for the last two candles — vacuous in crypto (O[i] == C[i-1]); adapted replacement already in shape.
- **C26 Bearish Side-by-Side White Lines**: Textbook gap-down leg — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C26 Bearish Side-by-Side White Lines**: Textbook 'similar opening prices' leg — vacuous in crypto (O[i] == C[i-1]); adapted replacement already in shape.
- **C27 Two Black Gapping Candles**: Textbook gap before the two black candles — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C29 High-Wave Candle**: 'Confirmed by an opening gap' (Bulkowski tidbit) — a gap confirmation, structurally impossible in 24/7 crypto.
- **C32 Three Identical Crows**: Open-at-prior-close legs (|O-C| <= 0.1*B) — near-vacuous in 24/7 crypto (O == prior C by construction); kept verbatim in the contract, binding content is the low-close legs.
- **C35 White Inverted Hammer**: Bulkowski's first line of the two-line inverted hammer (tall black candle before the inverted hammer) — not in the contract shape; the contract tests the single-candle form only.
- **C39 Piercing Line — Deep**: White candle opens below the black candle's low — structurally impossible in 24/7 crypto (open == prior close).
- **C40 Dark Cloud Cover — Deep**: Black candle opens above the prior high — structurally impossible in 24/7 crypto (open == prior close). Adapted H(i) > H(i-1) leg already in shape.

## 7. Definition discrepancies — shape unchanged, stated in the chapter

For every item below the decision is the same: **the contracted shape is
unchanged; the discrepancy is stated in the pattern's chapter; the WITH
test follows the reading named here.**

- **C04 Unique Three River Bottom — direct contradiction.** Contract requires
  the third candle to close ABOVE the second close (`C[i] > C[i-1]`);
  Bulkowski and Nison require it to stay BELOW the second close/body. WITH
  follows the contracted shape; the textbook leg (C04-S2) is
  implementable=false and cannot be applied. The old test tested a different
  third candle from the textbook pattern. Also the contract lacks
  Bulkowski's harami-body leg for candle 2 (added as a checklist item,
  C04-S1).
- **C35 White Inverted Hammer — two candles vs one.** Bulkowski's tested
  inverted hammer is a TWO-line pattern (tall black candle, then the
  inverted-hammer candle); the contract tests the single candle only. WITH
  follows the contract; the chapter states the preceding tall black candle
  was not tested.
- **C27 Two Black Gapping Candles — two lines vs three.** Bulkowski counts
  it as two lines (gap + two black candles); the contract adds a preceding
  LONG candle. Bulkowski also requires the second black candle to have a
  LOWER HIGH; the contract requires a lower close/low instead (added as a
  checklist item, C27-S2). WITH follows the contract.
- **C30 Long White Line / C31 Long Black Line — threshold and class.**
  Bulkowski requires a body 3x the average body height over 2–3 weeks; the
  contract's LONG is 2x the median body over 20 bars (a looser threshold).
  Bulkowski's theoretical performance is continuation (58%/53%), while the
  contract classes them BULL/BEAR. WITH follows the contract LONG; the
  chapter states Bulkowski's 3x threshold and continuation reading.
- **C17–C20 Marubozu variants — class.** Bulkowski's theoretical performance
  is continuation for all four, while the contract classes them
  BULL/BULL/BEAR/BEAR; Bulkowski states no prior trend for any of them.
  WITH follows the contract class; the chapter states the continuation
  reading. (All four have no textbook checklist — §5.)
- **C37 Bullish Engulfing — Long / C38 Bearish Engulfing — Long — trend.**
  Bulkowski's identification guidelines state a prior trend (down for
  bullish, up for bearish); the contract sets trend=none, so the old test
  applied no trend filter. WITH follows Bulkowski here: L1 applies and is
  entirely NEW vs the old test. The chapter states the contract had no
  trend filter.
- **B08 Dragonfly Doji — trend.** Bulkowski requires NO trend; the old test
  IMPOSED a 5-bar DOWN trend that the textbook does not require. L1 is NOT
  applied; WITH drops the old trend filter. The chapter states this.
- **B15 Concealing Baby Swallow — label vs tests.** Bulkowski found it
  continued downward 75% of the time (rank 101/103), contradicting the
  bullish label. Shape unchanged; the chapter states Bulkowski's result.
- **B19 Three-Line Strike (bullish) — continuation vs reversal.** Nison
  reads it as bullish continuation; Bulkowski's data found it more often a
  reversal. Shape unchanged; the chapter states both.
- **S04 Bearish Three-Line Strike — continuation vs reversal.** Textbook
  class is bearish continuation; Bulkowski's tests show the falling version
  reversing 84% of the time. Shape unchanged; the chapter states both.
- **S05 Hanging Man — location tension.** Nison wants it at a high
  (preferably an all-time high); Bulkowski finds hanging men within a third
  of the yearly HIGH tend to act as continuations, and the shape overall is
  a bullish continuation 59% of the time. WITH follows Nison's high location
  (L3); the chapter states Bulkowski's finding.
- **S06 Upside Gap Two Crows — location tension.** Bulkowski's tip says near
  the yearly high the pattern acts as a CONTINUATION (of the uptrend), not a
  reversal — the opposite of the textbook label. Shape unchanged; the
  chapter states this.
- **S12 Tweezer Top — label vs tests.** Textbook bearish reversal, but
  Bulkowski's tests show bullish continuation 56% of the time. Shape
  unchanged; the chapter states this.
- **S13 Bearish Kicker — trend.** Bulkowski: "price trend leading to the
  pattern: None required"; Nison-derived guides require an advance first
  ("there must be something to reverse"). The old test imposed UP, following
  the Nison reading; WITH follows Nison (L1 applies, tagged `factor` as a
  disputed requirement). The chapter states Bulkowski's reading.
- **A02 Gravestone Doji — trend.** Bulkowski's identification guidelines
  state NO trend required; Nison reads it as a bearish signal at market
  tops (after a rise). The old test IMPOSED a 5-bar UP trend. L1 is NOT
  applied; L3 (at resistance/top) applies. WITH drops the old UP trend.
  The chapter states both readings.
- **A10 Downside Tasuki Gap — label vs tests.** Textbook bearish
  continuation; Bulkowski's tests show a bullish reversal 54% of the time.
  Shape unchanged; the chapter states this.
- **A11 Homing Pigeon — label vs tests.** Textbook bullish reversal;
  Bulkowski's tests show a bearish continuation 56% of the time. Shape
  unchanged; the chapter states this.
- **A21 Bullish Doji Star — label vs tests.** Textbook bullish reversal;
  Bulkowski's tests show a bearish continuation 64% of the time. Shape
  unchanged; the chapter states this.
- **A22 Thrusting Pattern — label vs tests, plus qualifier.** Textbook
  bearish continuation; Bulkowski's tests show a bullish reversal 57%.
  Nison's qualifier (bullish in a rising market, or when it occurs twice
  within several days) contradicts the CONT-BEAR classification as tested
  and is recorded, not applied. Shape unchanged; the chapter states all
  three.
- **B10 Three Inside Up — third-candle bar.** Bulkowski (as cited in
  secondary sources) states the third candle closes above the SECOND
  candle's close; other summaries state above the FIRST candle's open. The
  old test used the stricter first-open form (`C[i] > O[i-2]`). WITH follows
  the first-open form; the chapter states the alternative.
- **B14 Rising Three Methods — final-candle bar.** Nison: final candle
  closes above the first candle's CLOSE; some summaries state above the
  first candle's HIGH. The old test used the stricter above-high form
  (`C[i] > H(i-4)`). WITH follows Nison's close form (`C[i] > C[i-4]`);
  the chapter states the stricter old-test form.
- **B16 Mat Hold (bullish) — fifth-candle bar.** Textbook: fifth candle
  closes above the reaction highs; the old test required above the FIRST
  high (`C[i] > H(i-4)`), which is stricter. The shape keeps the stricter
  close; the chapter states the textbook's lower bar.
- **A06 Falling Three Methods — final-candle bar.** Bulkowski: final candle
  closes below the first candle's CLOSE; the old test required below its LOW
  (`C[i] < L(i-4)`), which is stricter. WITH follows Bulkowski's close form
  (`C[i] < C[i-4]`); the chapter states the stricter old-test form.
- **A15 Advance Block — "and/or" vs "and".** Bulkowski/TA-Lib: "progressively
  smaller bodies AND/OR lengthening upper shadows"; the old test required
  BOTH. WITH follows the textbook "and/or" (A15-S2); the chapter states the
  old test was stricter. (The retracement-in-downtrend tidbit sits uneasily
  with the uptrend identification rule; recorded, not applied.)
- **C01 Breakaway (bullish) / C02 Breakaway (bearish) — day-3/day-4
  colours.** Bulkowski: C01 day 4 black with a lower close, day 3 any colour;
  C02 days 3 and 4 both white with higher closes. The contract has C01 i-1
  bullish and C02 i-1 bearish — the opposite day-4 colours. WITH follows
  Bulkowski's colours as checklist items (C01-S3, C02-S2); the shape is
  unchanged. The chapter states the difference.
- **C03 Ladder Top — dropped legs.** Bulkowski's ladder has a 4th candle
  with an upper shadow (mirror: lower shadow for the top) and a 5th candle
  that gaps open above/below the prior body; the contract has a SMALL 4th
  candle and a LONG 5th with no gap leg. The gap leg is untestable in crypto;
  the shadow leg has no stated threshold and is not applied. The chapter
  states both.
- **C09 Bullish Harami Cross / C10 Bearish Harami Cross — containment
  scope.** Bulkowski's doji containment is within the prior day's HIGH–LOW
  range (shadows included); the contract requires the doji BODY inside the
  prior BODY (stricter on body, looser on shadows). WITH applies Bulkowski's
  range test as a checklist item (C09-S1, C10-S1); the shape keeps the body
  test. The chapter states the difference.
- **C21 Upside Gap Three Methods — fill test scope.** Bulkowski's
  third-candle fill test uses shadows (opens above the second day's lower
  shadow, low below the first day's upper shadow); the contract uses bodies.
  WITH applies Bulkowski's shadow test (C21-S2); the shape keeps the body
  test. The chapter states the difference.
- **C23 Bullish Tri-Star / C24 Bearish Tri-Star — middle-doji test.**
  Bulkowski's test is on doji BODIES (below/above the other two); the
  contract tests middle LOW/HIGH. WITH applies Bulkowski's body test
  (C23-S1, C24-S1); the shape keeps the low/high test. The chapter states
  the difference.
- **C26 Bearish Side-by-Side White Lines — missing leg.** Bulkowski requires
  both white candles' closes to remain below the black candle's body; the
  contract does not have this leg. WITH applies it (C26-S1). The chapter
  states it was missing from the old test.
- **C32 Three Identical Crows — missing leg.** Bulkowski's example is three
  opening black marubozu candles (no upper shadows); the contract has no
  no-upper-shadow leg. WITH applies it (C32-S1). The chapter states this.
  (Bulkowski explicitly does NOT impose a similar-size restriction; none was
  added.)
- **B05 Bullish Harami — colour.** The old test required a bullish second
  candle (`C[i]>O[i]`), which is stricter than Nison (either colour counts).
  The shape is unchanged; the chapter states Nison's looser reading.
- **S03 Three Black Crows — third tidbit.** Bulkowski's third tidbit ("look
  for an upward breakout from the three black crows") describes the pattern
  followed by an UPWARD breakout — it contradicts the bearish-reversal label
  and is a trading-selection note, not a checklist gate; recorded, not
  applied. The chapter states it.
- **S07 Evening Star — census note.** The definitions file records that the
  census star counts are not reproducible from the published trigger
  definition — the census used a stricter star definition that is not on
  file. The chapter states this.
- **C06 Three Stars in the North / C16 Matching High — no separate Bulkowski
  page.** C06 is documented as Nison's mirror of the South pattern; C16 is
  the mirror of the Matching Low page. The checklists above are the mirrors.
  The chapter states this.
- **A07 Morning Doji Star / A08 Evening Doji Star — confirmation attribution.**
  Nison's "confirmation during the next session" statement in the sources
  checked belongs to the two-candle doji star, not to the three-candle
  morning/evening doji star — recorded, not applied as L4. The chapter
  states this.
- **A18 Stick Sandwich — tidbit vs identification rule.** Bulkowski's tidbit
  ("buy as part of a downward retrace in an upward price trend") sits
  uneasily with the downward-trend identification rule; recorded as stated,
  not applied. The chapter states this.
- **Threshold operationalisations (not textbook numbers).** C08 "just into
  the body" (contract's 25%-of-body cap); C13/C14 dome/base candle count
  (contract's 3 small candles; Nison states no fixed count); C01/C02
  fifth-candle recovery depth (contract's midpoint); C28 "near" closes
  (contract's |C[i]-C[i-1]| <= 0.1x body). Each is the contract's number,
  recorded in the JSON notes, and the chapter states it where it applies.

## 8. A-count resolution

The A worker reported **17** patterns with a SPECIFIC entry the old test did
not already contain; a direct count of SPECIFIC + `applies: true` gives **19**.
Both counts are correct — they count different things. The 2
difference-makers are:

- **A11 Homing Pigeon** — its applying SPECIFIC (tall black first candle,
  small black second candle inside the first body, `B(i) <= 0.5x B(i-1)`)
  was already in the old test (`already_in_old_test: true`), so it drops out
  of the "new" count.
- **A18 Stick Sandwich** — its applying SPECIFIC (black, white, black with
  matching first/third closes, `|C[i]-C[i-2]| <= 0.1x B(i-2)`) was already
  in the old test (`already_in_old_test: true`), so it drops out of the "new"
  count.

19 patterns have an applying SPECIFIC; 17 of those have at least one that is
new vs the old test. The 17: A01, A03, A06, A07, A08, A09, A10, A12, A13,
A14, A15, A16, A17, A19, A20, A21, A22. (A02, A04, A05 have no applying
SPECIFIC at all.)

## 9. Reconciliation note — B-vs-A standard difference, resolved by the strength tag

The B and A workers applied the standard layers differently. The B worker
applied L2/L3 where the textbook states the underlying concept as a
**weighting factor** — e.g. B01 heavy volume on the engulfing candle is
"a factor increasing effectiveness", B01/B02/B04 at-support is "carries more
weight" — while the A worker applied a layer **only where the textbook states
it as a gate** (an identification-guideline requirement or a stated
must/requirement), recording performance wordings as non-applying SPECIFIC
tidbits instead (e.g. A11/A16 yearly-low tidbits are `applies: false`).

Neither slice was rewritten: both are kept exactly as verified, and the
difference is resolved by the **strength tag** (§3). Every condition now
carries `strength: "gate" | "factor"`, tagged from the source wording, never
upgraded from factor to gate. The practical consequence is visible in the
counts: B's L2/L3 items are overwhelmingly `factor` (B01 L2/L3, B02 L3, B04
L2/L3, B08 L2/L3, B11 L2, B12 L2), while A's applying L1/L4 items are
overwhelmingly `gate`. Across all 100 patterns, L2 has **0 gates** — no
volume condition anywhere is stated as a requirement — and L3 splits 20
gates / 27 factors.

The closing chapter tests **WITH-gates-only vs WITH-full-checklist**: the
full checklist is shape + every applies/in_main condition (gates and
factors); the gates-only variant drops the `factor` items. That split is
exactly where the B-vs-A difference lives, so the retest itself will show
whether the textbook's weighting factors add anything over its hard gates —
instead of the merge having to pick a side in advance.

## 10. Contract v2 — multi-source audit applied (2026-11-29)

(The task asked for this note as a §8; §8 and §9 already exist — A-count
resolution and the B-vs-A reconciliation note — so the v2 note is §10.)

**Combining rule (John, 2026-11-29 10:35 WIB):** combine conditions from
multiple sources when they do not contradict; attribute each to who set it
(`set_by` on every condition, plus a per-pattern `conditions_by_setter`
summary mapping setter → condition ids); show contradictions, do not merge
them silently.

**What changed (v1 → v2):** 612 → **724 conditions** (242 gates / 482
factors); 147 new condition texts (137 `in_main` + 7 `separate` + 3
`untestable`); 13 in-place promotions (5 L2 fixes + 8 bundle promotions);
applying `in_main` 264 → **413**; patterns with a checklist 89 → **99**
(only C12 stays checklist-free); checklist 184 → **320 entries**
(220 implementable / 100 not). Every condition now has a stable id
(`{PID}-C{n}`).

**Audit reconciliation:** of the 119 omissions, 98 produced new texts (147
texts — the audit counted each multi-item bundle as 1; splitting bundles and
live-page verification surfaced 49 extra single-item conditions) and 21
produced no new text: 7 recorded as contradiction variants, 1 not added
(A06 — its page has no tidbits section at all, verified by fetch), 5 L2
fixes, 8 in-place promotions. One extra pattern changed beyond the audit:
C22 (audit had marked it PASS; its yearly-high tidbit was added from the
live page). Full detail: `v2-conditions-v2-changes.md`.

**L2 fixes (5):** B06, B14, B19, B20, A07 — each Bulkowski page states
verbatim "Volume gives performance clues"; all now `applies:true` with the
standard L2 proxy, as S10/S13/C03/C12/C17/C32 already had it.

**Contradictions recorded (14 entries, 12 patterns):** A08, A15, A18, B02,
B06, B07 (×2), B12, B13, B16, B19, B20, C35 (×2). Each is a per-pattern
`contradictions` array (topic, side_a/side_b with source + wording, variant
test proposal, variant_test_feasible). The main WITH checklist was NOT
changed to favour either side in any of them. A08 needs no variant (the main
test already reports both breakout directions). B02's fix is attribution
only (L4 `set_by` → "Common trading practice"; L4 stays separate).

**No-checklist changes:** A04, A05, C11, C17, C18, C19, C20, C29, C30, C31
now HAVE a checklist. C12 stays checklist-free — its only testable tidbit
(yearly-low, verified live) is recorded in `unadded_audit_items`; promoting
it is a coordinator decision.

**Not added:** A06's 3 mirror-inferred tidbits (page has no tidbits section)
and C12's yearly-low tidbit (rule above). Both are recorded in the contract
as `unadded_audit_items` with reasons.

**Retest scope:** the 70 audit-flagged patterns + C22 = **71 patterns**
with updated checklists. The retest worker should use the corrected v2 files
only (an earlier run had an A11 index-shift bug — promotions applied after
splits — which was fixed by re-running from the v1 backups; see the change
log).

## 11. Contract v2.1 — dual-yearly fix (2026-11-29)

The v2 retest exposed a real logic error in the combined checklist: **13
patterns carry BOTH a yearly-low factor and a yearly-high factor, and
WITH-FULL ANDed them — but a pattern cannot sit in both thirds of the
yearly range at once**, so pooled WITH n collapsed to 0–20 for those
patterns (e.g. B13: 612,566 → 3). ANDing two alternative regimes is wrong.
v2.1 fixes the logic; no other condition changed. Backups of the v2 files:
`v2-conditions-v2.json`, `v2-conditions-checklist-v2.json`. Full change
note: `v2-results/v2-dual-yearly-fix.md`.

**Classification rule.** Each yearly pair was classified by reading the
exact tidbit wordings in the contract + audit, against the pattern's tested
direction:
- **OR (same direction):** both tidbits predict the tested direction — the
  pattern works when it sits in EITHER notable yearly position. The two
  conditions form one location check (`regime_group: yearly_pair`,
  `pair_logic: or` on both conditions in the contract and the checklist,
  plus a `yearly_pair_rule` on the checklist entry): pass if EITHER third
  holds. Applies to **A04, C17, C18, C25, C28** — in each, the yearly-high
  tidbit says "act as continuations (most often)", and a continuation
  points the tested way (up for the bullish patterns; down for C28, whose
  high arm carries its bear-market leg, so continuation in a bear market
  is down).
- **VARIANT (opposite direction):** the yearly-high tidbit points against
  the tested direction. Only the direction-consistent (yearly-low) tidbit
  stays in main WITH; the high tidbit moves to the pattern's
  `contradictions` array AND a new `variant_arms` entry (wording, source,
  variant-test proposal), and the checklist marks it `implementable: false`
  with a v2.1 reason. The variant arm is base WITH (all non-yearly
  conditions) + the yearly-high third, tested in the opposite direction.
  Applies to **B02, B10, B13, B21, C33, C34, A16**. For the six bullish
  patterns the high tidbit says "frequently / tend to act as reversals
  (most often)" — a bullish pattern at the yearly high reverses the
  uptrend down. B21's wording ("Reversals occur most often within a third
  of the yearly high in a bull market", p.585) is ambiguous — it admits a
  retrace-up reading — so it takes the conservative treatment (variant,
  not OR); the variant arm itself adjudicates. For A16 (BEAR, tested down)
  the high tidbit says "act as continuations most often" — deliberation
  follows an uptrend, so continuation is up, opposite to tested down.
- **NEUT arms (A01):** no direction to resolve by. Neither yearly tidbit
  is in main WITH; the two thirds are separate regime arms
  (`yearly_low_arm`, `yearly_high_arm` in `variant_arms`), each reporting
  P(up)/P(down).

**C23 not fixed.** C23 (Bullish Tri-Star) has only ONE yearly condition
(yearly-high, "tend to act as reversals most often"); its v2 WITH n = 0
has a different cause — the conjunction L1 downtrend gate + L3 20-bar-low
gate + tall-range + retrace-in-uptrend + yearly-high — diagnosed
leg-by-leg in the change note. No fix was forced.

**Re-run scope (v2.1):** the 13 patterns only, all 6 timeframes, global +
BTC, arms WITH-FULL-v2.1 and WITH-GATES-v2.1; WITHOUT copied from v2.
WITH-GATES is unchanged by the fix (every yearly specific is a factor, so
no gate-strength condition moved) — verified cell-by-cell in the run log.
Variant arms (9) are appended to `results_v2_variants.json`, never
overwriting the existing v2 arms. v2.1 results live in
`results_v2p1_{tf}.json` / `results_v2p1_pooled.json`; the v2 result files
are untouched. Chapter tables (`v2-chapter-tables-v2.json`) have only the
13 patterns' WITH cells overwritten with v2.1 numbers.

**Warning for future workers — do NOT use `v2lib.with_mask` for v2.1.**
`v2lib` predates the yearly rules: it has no implementation for the v2-new
yearly specifics, so `with_mask` silently SKIPS them (records them in
`NOT_IMPLEMENTED`) and returns a WITH that ignores location entirely —
verified live on BTC 15m: A04 `with_mask` gives n = 1,924 vs the correct
v2.1 n_occ = 355, B02 gives 794 vs 221. It also knows nothing about the
`yearly_pair` OR-group. Any future re-run of the 13 patterns must use
`retest_v2p1.py`'s `cond_entries` / `base_no_yearly` (or extend `v2lib`
explicitly with a regime-group implementation); `v2lib.with_mask` will
silently reproduce neither v2 nor v2.1.
