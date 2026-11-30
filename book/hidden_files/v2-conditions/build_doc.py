"""Generate v2-conditions.md (the human-readable contract) from the merged
contract and the checklist. Tables are generated from the JSON so the
counts cannot drift from the files; the prose sections are the
reconciliation decisions."""
import json, pathlib, collections

BASE = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files"
M = json.load(open(BASE / "v2-conditions.json"))
C = json.load(open(BASE / "v2-conditions-checklist.json"))
CHK = {e["id"]: e for e in C}

gates = collections.Counter()
factors = collections.Counter()
for p in M["patterns"]:
    g = p["id"][0]
    for c in p["conditions"]:
        (gates if c["strength"] == "gate" else factors)[g] += 1
        (gates if c["strength"] == "gate" else factors)["ALL"] += 1

def layer_counts(layer):
    return sum(1 for p in M["patterns"] for c in p["conditions"]
               if c["layer"] == layer and c["applies"])

rows = []
for p in M["patterns"]:
    g = sum(1 for c in p["conditions"] if c["strength"] == "gate")
    f = sum(1 for c in p["conditions"] if c["strength"] == "factor")
    e = CHK[p["id"]]
    layers = ",".join(e["with_layers"]) if e["with_layers"] else "—"
    rows.append(f"| {p['id']} | {p['name']} | {'yes' if p['has_textbook_checklist'] else 'NO'} | {layers} | {g} | {f} |")

untestable = []
for p in M["patterns"]:
    for u in p.get("untestable_conditions", []):
        untestable.append(f"- **{p['id']} {p['name']}**: {u}")

n_conf_sep = sum(1 for e in C if e["confirmation_separate"])
n_neut = sum(1 for e in C if e["neut"])
n_with_layers = sum(1 for e in C if e["with_layers"])
impl = sum(1 for e in C for s in e["with_specific"] if s["implementable"])
notimpl = sum(1 for e in C for s in e["with_specific"] if not s["implementable"])

doc = f"""# Book v2 — conditions contract (Phase A reconciliation)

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
  the closing chapter, for {n_conf_sep} patterns (`confirmation_separate: true`).
- **NEUT patterns** ({n_neut}: A01, A03, C11, C12, C29) have direction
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
  Applies to {layer_counts("L1")} patterns. (NEUT patterns have no L1; B08/A02
  have none required by Bulkowski, so L1 is not applied there; S13 applies
  under the Nison reading — see §6.)
- **L2 — volume.** `V[i] > median(V[i-20..i-1])` (completion-candle volume
  above the median volume of the prior 20 bars). The textbook never states a
  volume number; this is the coordinator's proxy. Applies to
  {layer_counts("L2")} patterns. **No L2 item anywhere is tagged `gate`**
  (§3): every volume condition in the sources is stated as a clue or a
  factor, never as a requirement.
- **L3 — location (reversal extreme).** Bullish: pattern low within 2% of
  the 20-bar low, `L[i] <= min(L[i-20..i-1]) * 1.02`. Bearish: pattern high
  within 2% of the 20-bar high, `H[i] >= max(H[i-20..i-1]) * 0.98`.
  The textbook states "at support/resistance" / "at a level that matters"
  with no distance; the 20-bar/2% form is the coordinator's proxy. Applies
  to {layer_counts("L3")} patterns. Not applied to continuations, neutrals,
  or single long/marubozu lines.
- **L4 — confirmation, SEPARATE.** `C[i+1]` closes in the pattern
  direction beyond the completion close: `C[i+1] > C[i]` (bullish),
  `C[i+1] < C[i]` (bearish). Applies to {layer_counts("L4")} patterns.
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

Totals over all 612 conditions: **{gates["ALL"]} gates, {factors["ALL"]} factors.**

| Group | Gates | Factors |
|-------|-------|---------|
| B (B01–B21) | {gates["B"]} | {factors["B"]} |
| S (S01–S17) | {gates["S"]} | {factors["S"]} |
| A (A01–A22) | {gates["A"]} | {factors["A"]} |
| C (C01–C40) | {gates["C"]} | {factors["C"]} |
| **Total** | **{gates["ALL"]}** | **{factors["ALL"]}** |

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
""" + "\n".join(rows) + f"""

## 5. No-checklist patterns (11) — WITH equals WITHOUT

A04 White Marubozu, A05 Black Marubozu, C11 Long-Legged Doji, C12 Rickshaw
Man, C17 Opening White Marubozu, C18 Closing White Marubozu, C19 Opening
Black Marubozu, C20 Closing Black Marubozu, C29 High-Wave Candle, C30 Long
White Line, C31 Long Black Line. Each chapter must say so explicitly. Their
SPECIFIC entries in the JSON are Bulkowski performance tidbits and shape
clarifications only — no gating condition. (A04/A05's only applying condition
is the general Bulkowski breakout L4, which is a separate-test item, not a
main-test gate.)

## 6. Untestable conditions ({len(untestable)} entries across {sum(1 for p in M["patterns"] if p.get("untestable_conditions"))} patterns)

None of these was dropped. The dominant cause is 24/7 crypto structure:
gaps and opens below/above the prior range are impossible because open ==
prior close by construction; the old test's adapted replacements are already
in the shape and are not re-listed as new conditions.

""" + "\n".join(untestable) + """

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
"""

open(BASE / "v2-conditions.md", "w").write(doc)
print(f"wrote v2-conditions.md: {len(doc)} chars, {len(rows)} table rows, "
      f"{len(untestable)} untestable entries, conf_sep={n_conf_sep}, neut={n_neut}, "
      f"with_specific impl={impl} not={notimpl}")
