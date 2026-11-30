# A-patterns (A01–A22) — textbook conditions

Sources checked for every pattern: Steve Nison, *Japanese Candlestick Charting Techniques* (1991);
Thomas Bulkowski, *Encyclopedia of Candlestick Charts* (2008) / thepatternsite.com pattern pages
(identification guidelines, summaries, and "Three Trading Tidbits" where the page text was visible).
Secondary summaries (therighttrader, synapsetrading, TrendSpider, INO/Nison formation sheets) were used
only where a Nison/Bulkowski statement was being paraphrased, and are flagged as such in the JSON notes.
No condition, number, or quote was invented: where a source states no threshold, the JSON says so.

## Contract applied (per John's 2026-11-29 09:07 clarification)

A "term" is a **gating checklist** (FVG-style: the pattern alone is not enough, it only counts when the
accompanying conditions are ALL present). The WITH test is shape + the full checklist; WITHOUT is shape alone.
- **L1–L3 are operational proxies only.** A layer is applied ONLY where the textbook states the underlying
  concept for that pattern (prior trend → L1; rising volume → L2; at support/resistance → L3). If the
  textbook states no such concept, the layer is marked `applies: false` with the reason in `notes`.
- **L4 (confirmation candle)** is recorded but `testable: separate` — it is tested in the closing chapter,
  not in the main with/without test. Where the pattern's own final candle IS the confirmation
  (e.g. A06 fifth candle, A07/A08 third candle, A09/A10 third candle, A13/A14 final candle, A15/A16,
  A17 second candle), L4 is marked not-applicable with that reason.
- **Bulkowski "trading tidbits" are performance clues, not gates.** Items such as "within a third of the
  yearly low perform best" or "select tall candles" are recorded as SPECIFIC entries with `applies: false`,
  never promoted into the checklist.
- **Untestable conditions are listed, not dropped.** Gap legs that are structurally impossible in 24/7
  crypto (open == prior close) and conditions with no stated threshold are in `untestable_conditions`.

## Headline counts

- 22 patterns, all in `a-patterns.json`.
- **20 have a textbook checklist** (`has_textbook_checklist: true`); **2 do not: A04 White Marubozu and
  A05 Black Marubozu** — Bulkowski states "no trend required" for both, and the only other textbook items
  (yearly-low/high tidbits, 50-day moving average) are performance clues, not gates. For A04/A05 the WITH
  column equals the WITHOUT column, with that note in the chapter.
- **17 patterns have a textbook-specific condition beyond L1–L3** (a SPECIFIC entry with `applies: true`
  that the old test did not already contain): A01, A03, A06, A07, A08, A09, A10, A12, A13, A14, A15, A16,
  A17, A19, A20, A21, A22. (This count includes gap legs, extra shape legs the old test omitted, and the
  window-as-support/resistance retest rules; A02, A04, A05, A11, A18 have no such entry.)
- **L1 (sustained trend) applies to 17 patterns** (A06–A22 except none); it does NOT apply to A01/A03
  (NEUT — no trend condition, per brief), A02 (Bulkowski: "none required" — see below), or A04/A05
  (Bulkowski: "none required"). In every case where L1 applies, the old test met only the 5-bar leg;
  the 10-bar window and the magnitude leg are NEW for all 17.
- **L2 (volume) applies to 0 patterns.** No Nison/Bulkowski volume gate was found in sources checked for
  any A-pattern. (Bulkowski's only volume remark found is the A03 tidbit "volume gives performance clues",
  with no threshold — recorded, not applied. Secondary sources mention volume on the third candle for
  A07/A08, but that is not a Nison/Bulkowski gate.)
- **L3 (location) applies to 3 patterns only: A01, A02, A03** (the doji family — "at a level / at
  resistance / at support" is stated as a condition of the signal). Everywhere else the textbook either
  states no location gate or only a performance tidbit (e.g. A11/A16 yearly-low tidbits).
- **L4 (confirmation) applies to 8 patterns:** A02, A04, A05, A11, A12, A18, A21, A22 (plus the NEUT
  resolution rules for A01/A03, recorded as SPECIFIC/separate, not L4). It does NOT apply where the
  pattern's final candle is itself the confirmation (A06, A07, A08, A09, A10, A13, A14, A15, A16, A17)
  or where the textbook condition is a later retest rather than an i+1 close (A19, A20).

## Per-pattern condition counts (conditions array length; applies=true count in brackets)

| ID | Pattern | Conds | Applies | Checklist? | Notes |
|----|---------|-------|---------|------------|-------|
| A01 | Doji (standard) | 6 | 3 | yes | NEUT. L1/L4 n/a per brief; context + resolution recorded as SPECIFIC. |
| A02 | Gravestone Doji | 5 | 2 | yes | Bulkowski: no trend required — old test IMPOSED a 5-bar UP trend. Disagreement with Nison ("at market tops") recorded. |
| A03 | Spinning Top | 7 | 3 | yes | NEUT. L1/L4 n/a per brief; context + resolution recorded as SPECIFIC. |
| A04 | White Marubozu | 5 | 1 | **NO** | Shape-only. Only L4 (general Bulkowski breakout) applies. |
| A05 | Black Marubozu | 5 | 1 | **NO** | Shape-only. Only L4 (general Bulkowski breakout) applies. |
| A06 | Falling Three Methods | 6 | 3 | yes | 5th candle is the confirmation; final-close rule in old test is stricter than Bulkowski's. |
| A07 | Morning Doji Star | 6 | 3 | yes | Gap legs untestable (crypto). |
| A08 | Evening Doji Star | 6 | 3 | yes | Gap legs untestable (crypto). |
| A09 | Upside Tasuki Gap | 6 | 3 | yes | Shadow-gap leg untestable (crypto). |
| A10 | Downside Tasuki Gap | 6 | 3 | yes | Shadow-gap leg untestable (crypto). Bulkowski tests contradict the label (bullish reversal 54%). |
| A11 | Homing Pigeon | 7 | 3 | yes | "Inverted ascending scallop" tidbit untestable. Bulkowski tests contradict the label (bearish continuation 56%). |
| A12 | Two Crows | 6 | 4 | yes | Gap leg untestable (crypto; old test used adapted high-above-high leg). |
| A13 | Tower Bottom | 6 | 3 | yes | No Bulkowski page found; retracement threshold unstated (untestable as stated). |
| A14 | Tower Top | 6 | 3 | yes | Mirror of A13. |
| A15 | Advance Block | 7 | 3 | yes | Open-inside leg was NOT in old test (vacuous in crypto); old test is stricter than textbook "and/or". |
| A16 | Deliberation (Stalled) | 6 | 2 | yes | Staircase + open-near-close legs were NOT in old test. |
| A17 | Bearish Separating Lines | 6 | 3 | yes | Same-open leg vacuous in crypto. |
| A18 | Stick Sandwich | 6 | 3 | yes | Matching closes are themselves the level; L3 not separately applied. |
| A19 | Rising Window | 7 | 4 | yes | **Adapted proxy** — strict gap impossible in crypto; gap type + window-as-support untestable / separate. |
| A20 | Falling Window | 7 | 4 | yes | **Adapted proxy** — mirror of A19. |
| A21 | Bullish Doji Star | 6 | 4 | yes | Gap leg untestable (crypto; old test used adapted below-prior-low leg). Bulkowski tests contradict the label (bearish continuation 64%). |
| A22 | Thrusting Pattern | 7 | 4 | yes | Gap-open leg untestable (crypto). Nison qualifier (bullish in a rising market / twice in several days) recorded as a disagreement. |

## Patterns where the textbook condition is untestable (incl. NEUT handling)

- **Gap legs, structurally impossible in 24/7 crypto** (open == prior close): A07, A08, A09, A10, A12,
  A19, A20, A21, A22 (gap-open leg), plus A17 (same-open leg is vacuous rather than impossible).
  A19/A20 are adapted proxies by definition — the strict gap was never tested and cannot be.
- **No numeric threshold stated:** A13/A14 (how far the final candle must retrace the first candle —
  "closes near the first open"); A19/A20 (gap-type classification needs congestion context).
- **Chart-pattern context, not OHLCV-definable:** A11 ("reversals on the right of an inverted and
  ascending scallop").
- **NEUT patterns (A01, A03):** no directional L1 or L4. Their checklist is context + resolution:
  after an extended move / a run, at a level, resolved by the next candle closing beyond the
  pattern's high or low. That resolution is recorded as a SPECIFIC entry with `testable: separate`,
  not as L4. No volume gate was found for either.

## Disagreements recorded (both sides kept)

- A02: Nison (bearish at market tops, after a rise) vs Bulkowski (identification guidelines: no trend required).
- A10: textbook bearish continuation vs Bulkowski tests (bullish reversal 54%).
- A11: textbook bullish reversal vs Bulkowski tests (bearish continuation 56%).
- A15: old test requires BOTH shrinking bodies AND long upper shadows; Bulkowski/TA-Lib say "and/or".
- A18: Bulkowski tidbit ("buy as part of a downward retrace in an upward trend") sits uneasily with the
  downward-trend identification rule.
- A21: textbook bullish reversal vs Bulkowski tests (bearish continuation 64%).
- A22: textbook bearish continuation vs Bulkowski tests (bullish reversal 57%); plus Nison's qualifier
  that thrusting is bullish in a rising market or when it occurs twice within several days.
- A06: Bulkowski's final close is below the first candle's *close*; the old test required below its *low*.
- A07/A08: Nison's "confirmation during the next session" statement in sources checked belongs to the
  two-candle doji star, not to the three-candle morning/evening doji star — recorded, not applied as L4.

## Files

- `a-patterns.json` — the machine-readable deliverable (group A, 22 patterns).
- `build_a.py` — the generator script that produced it (reproducible; re-run to regenerate).
