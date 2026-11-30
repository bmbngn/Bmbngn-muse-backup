# C-patterns conditions — v2 (C01–C40)

Sources checked 2026-11-29: Thomas Bulkowski, *Encyclopedia of Candlestick Charts* via thepatternsite.com pattern pages; Steve Nison, *Japanese Candlestick Charting Techniques* (AnyFlip excerpt + secondary summaries: therighttrader.com, synapsetrading.com, patternswizard.com, Leavitt Brothers, StockCharts via patternswizard.com); TA-Lib function pages (CDLONNECK, CDLINNECK, CDL3STARSINSOUTH).

## Rule applied (John's 2026-11-29 clarification)

A pattern's 'terms' are a gating checklist, like the FVG checklist (liquidity swept, displacement, break of structure, fair value gap, entry at the CE, stop beyond the sweep): the pattern alone is not enough. L1–L3 are operational proxies applied ONLY where the textbook states the underlying concept for that pattern. Bulkowski 'performs best' tidbits are recorded in the JSON as SPECIFIC conditions but are NOT gating checklist items — they are performance observations, and the yearly-low/high and 50-day-MA tidbits have no pre-registered proxy, so they are recorded as untestable rather than invented into a proxy. `has_textbook_checklist: false` means the chapter must say so explicitly and the WITH column equals the WITHOUT column for that pattern.

## Headline counts

- Patterns with a textbook gating checklist: **31/40**
- Patterns with NO textbook checklist (shape-only in the textbook): **9/40** — C11, C12, C17, C18, C19, C20, C29, C30, C31
- Patterns with at least one textbook-specific (SPECIFIC) condition beyond L1–L3: **40/40** (all 40 — but for the 9 shape-only patterns the SPECIFIC entries are performance tidbits / shape clarifications only, not gates)
- L1 (sustained trend) applies: 31/40 — only where Bulkowski/Nison identification guidelines state a prior trend direction
- L2 (volume) applies: 4/40 — C03, C12, C17, C32 only (Bulkowski states 'volume gives performance clues' for these; no direction/threshold is stated on any page, so the >median-prior-20 form is a proxy, not a textbook threshold)
- L3 (location) applies: 24/40 — directional reversals only, per Nison's general location rule (pattern must form at support/resistance); not applied to continuations, neutrals, or the single long/marubozu lines, whose textbook performance is continuation
- L4 (confirmation candle) applies: 37/40 — all except the 3 NEUT patterns; recorded as separate (closing-chapter entry trigger, not part of the main with/without test). Note: Bulkowski's textbook confirmation is a close above the top / below the bottom of the whole pattern, not merely beyond the completion close — the difference is noted per pattern in the JSON.
- Total untestable-condition entries: 28 across 20 patterns

## Per-pattern table

| ID | Name | Conds | Checklist? | Checklist summary |
|---|---|---|---|---|
| C01 | Breakaway (bullish) | 7 | Yes | Checklist: downtrend + gap down between first two bodies + fifth candle closes inside that gap (gap untestable in 24/7 crypto; adapted replacement already in shape). |
| C02 | Breakaway (bearish) | 6 | Yes | Checklist: uptrend + gap up between first two bodies + fifth candle closes inside that gap (gap untestable in 24/7 crypto; adapted replacement already in shape). |
| C03 | Ladder Top | 6 | Yes | Checklist: uptrend + three tall white candles + hammer-like fourth candle + long black fifth candle opening below the fourth body. |
| C04 | Unique Three River Bottom | 8 | Yes | Checklist: downtrend + long black candle + black harami body with a new low + short white third candle closing BELOW the second close (contract has it closing above — see discrepancy). |
| C05 | Three Stars in the South | 7 | Yes | Checklist: downtrend + tall black candle with long lower shadow + smaller second candle with higher low + third candle a small black marubozu inside the second candle's range. |
| C06 | Three Stars in the North | 7 | Yes | Checklist: uptrend + long white candle with long upper shadow + smaller second candle inside the first with a lower high + small third white candle with almost no shadows inside the second. |
| C07 | On-Neck Pattern | 6 | Yes | Checklist: downtrend + tall black candle + second candle opens below the first low and closes at that low. |
| C08 | In-Neck Pattern | 7 | Yes | Checklist: downtrend + tall black candle + second candle opens below the first low and closes just into the first body. |
| C09 | Bullish Harami Cross | 6 | Yes | Checklist: downtrend + tall black candle + doji inside the prior candle. |
| C10 | Bearish Harami Cross | 6 | Yes | Checklist: uptrend + tall white candle + doji inside the prior candle (including shadows). |
| C11 | Long-Legged Doji | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None'; indecision). |
| C12 | Rickshaw Man | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; indecision). |
| C13 | Dumpling Top | 6 | Yes | Checklist: advance + dome of small bodies + downside window (gap down) confirming the top (window untestable in 24/7 crypto; adapted close-below-cluster already in shape). |
| C14 | Frypan Bottom | 6 | Yes | Checklist: decline + concave base of small bodies + upside window (gap up) confirming the bottom (window untestable in 24/7 crypto; adapted close-above-cluster already in shape). |
| C15 | Matching Low | 7 | Yes | Checklist: downtrend + tall first black candle + second black candle closing at the same price as the first (the matching close is the support). |
| C16 | Matching High | 6 | Yes | Checklist: uptrend + tall first white candle + second white candle closing at the same price as the first (the matching close is the resistance). |
| C17 | Opening White Marubozu | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation). |
| C18 | Closing White Marubozu | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation). |
| C19 | Opening Black Marubozu | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None'; theoretical performance: continuation). |
| C20 | Closing Black Marubozu | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation). |
| C21 | Upside Gap Three Methods | 7 | Yes | Checklist: uptrend + two tall white candles + gap between them including shadows + third candle fills the gap (gap untestable in 24/7 crypto; adapted close-beyond-prior-high already in shape). |
| C22 | Downside Gap Three Methods | 6 | Yes | Checklist: downtrend + two long black candles + gap between them (shadows do not overlap) + white candle closing the gap (gap untestable in 24/7 crypto; adapted close-below-prior-low already in shape). |
| C23 | Bullish Tri-Star | 6 | Yes | Checklist: downtrend + three doji + middle doji below the other two. |
| C24 | Bearish Tri-Star | 6 | Yes | Checklist: uptrend + three doji + middle doji above the other two. |
| C25 | Bullish Side-by-Side White Lines | 6 | Yes | Checklist: uptrend + three white candles + last two similar-sized bodies opening near each other above the first candle's body (gap + same-open untestable/vacuous in crypto; adapted similar closes/lows already in shape). |
| C26 | Bearish Side-by-Side White Lines | 7 | Yes | Checklist: downtrend + black candle + two white candles of similar size and similar opens, both closing below the black candle's body (gap + same-open untestable/vacuous in crypto; adapted similar closes already in shape). |
| C27 | Two Black Gapping Candles | 7 | Yes | Checklist: downtrend + gap + two black candles, second with a lower high (gap untestable in 24/7 crypto; adapted close-below-prior-low already in shape). |
| C28 | Bearish Meeting Lines | 6 | Yes | Checklist: uptrend + tall white candle + tall black candle + closes near each other. |
| C29 | High-Wave Candle | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; indecision). |
| C30 | Long White Line | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation). |
| C31 | Long Black Line | 6 | NO — shape-only | No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation). |
| C32 | Three Identical Crows | 7 | Yes | Checklist: uptrend + three tall black candles + each opens near the prior close + each closes near its low (open legs near-vacuous in crypto; binding content is the low closes). |
| C33 | White Hammer | 6 | Yes | Checklist: downtrend + hammer shape + WHITE body (Bulkowski: trade white-bodied hammers for best performance). |
| C34 | Black Hammer | 6 | Yes | Checklist: downtrend + hammer shape + BLACK body (the weaker hammer colour per Nison/Bulkowski). |
| C35 | White Inverted Hammer | 6 | Yes | Checklist: downtrend + inverted-hammer shape + WHITE body (white is the canonically stronger colour for this shape). |
| C36 | Black Shooting Star | 7 | Yes | Checklist: uptrend + shooting-star shape + BLACK body (black is the canonically stronger colour for this shape). |
| C37 | Bullish Engulfing — Long | 7 | Yes | Checklist: downtrend (Bulkowski identification guidelines — contract trend=none, so this is NEW vs the old test) + engulfing bodies + LONG second candle. |
| C38 | Bearish Engulfing — Long | 7 | Yes | Checklist: uptrend (Bulkowski identification guidelines — contract trend=none, so this is NEW vs the old test) + engulfing bodies + LONG second candle. |
| C39 | Piercing Line — Deep | 8 | Yes | Checklist: downtrend + long black candle + white candle closing past 75% of the black body (deep penetration is itself the textbook condition). |
| C40 | Dark Cloud Cover — Deep | 8 | Yes | Checklist: uptrend + tall white candle + black candle closing past 75% down the white body (deep penetration is itself the textbook condition). |

## Patterns with NO textbook condition beyond the standard layers (as a gate)

These 9 have `has_textbook_checklist: false`. Their SPECIFIC entries in the JSON are Bulkowski performance tidbits only (e.g. 'within a third of the yearly low performs best', 'shadows taller than the median move farther', 'select tall candles') plus shape clarifications — no gating condition. Do NOT invent a checklist for them; the chapter says so explicitly and WITH = WITHOUT.

- **C11 Long-Legged Doji** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None'; indecision).
- **C12 Rickshaw Man** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; indecision).
- **C17 Opening White Marubozu** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation).
- **C18 Closing White Marubozu** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation).
- **C19 Opening Black Marubozu** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None'; theoretical performance: continuation).
- **C20 Closing Black Marubozu** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation).
- **C29 High-Wave Candle** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; indecision).
- **C30 Long White Line** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation).
- **C31 Long Black Line** — No textbook checklist found in sources checked — pattern is presented as shape-only (Bulkowski: price trend 'None required'; theoretical performance: continuation).

## Patterns where a textbook condition is untestable

All of these are listed in full in each pattern's `untestable_conditions` in the JSON. The dominant cause is 24/7 crypto structure: gaps and opens below/above the prior range are impossible because open == prior close by construction.

- **C01 Breakaway (bullish)** (2):
  - Textbook gap down between candles 1 and 2 (O[i-3] < L[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape.
  - Fifth-candle recovery depth ('closes within the gap') — qualitative in textbook; contract midpoint is an operationalisation, not a textbook threshold.
- **C02 Breakaway (bearish)** (2):
  - Textbook gap up between candles 1 and 2 (O[i-3] > H[i-4]) — structurally impossible in 24/7 crypto; adapted replacement already in shape.
  - Fifth-candle recovery depth — qualitative in textbook; contract midpoint is an operationalisation.
- **C03 Ladder Top** (1):
  - Fifth-candle gap open above/below the prior body — structurally impossible in 24/7 crypto (open == prior close).
- **C04 Unique Three River Bottom** (1):
  - Third-candle 'below the second close' leg as stated is testable, but the contract's opposite leg means the textbook pattern was not what was tested — listed here as a discrepancy, not a dropped condition.
- **C06 Three Stars in the North** (1):
  - Bulkowski has no separate 'Three Stars in the North' page on thepatternsite.com; the pattern is documented as Nison's mirror of the South pattern. No Bulkowski-specific condition was found for the North form — the checklist above is the Nison mirror.
- **C07 On-Neck Pattern** (1):
  - Second candle opens below the first candle's low — structurally impossible in 24/7 crypto (open == prior close).
- **C08 In-Neck Pattern** (2):
  - Second candle opens below the first candle's low — structurally impossible in 24/7 crypto.
  - 'Just into the body' — no textbook threshold; contract's 25% cap is an operationalisation.
- **C13 Dumpling Top** (2):
  - Textbook downside window (gap down from the dome) — structurally impossible in 24/7 crypto; adapted 'closes below the cluster' replacement already in shape.
  - Number of candles in the dome — Nison states no fixed count; the contract's 3 small candles is an operationalisation.
- **C14 Frypan Bottom** (2):
  - Textbook upside window (gap up from the base) — structurally impossible in 24/7 crypto; adapted 'closes above the cluster' replacement already in shape.
  - Number of candles in the base — Nison states no fixed count.
- **C16 Matching High** (1):
  - No separate Bulkowski 'Matching High' page was found; the checklist is the mirror of the Matching Low page, per the definitions file's Nison+Bulkowski source mapping.
- **C21 Upside Gap Three Methods** (1):
  - Textbook gap between the two white candles, including shadows — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C22 Downside Gap Three Methods** (2):
  - Textbook gap between the two black candles, including shadows — structurally impossible in 24/7 crypto; adapted replacement already in shape.
  - 'Near the end of an inverted and ascending scallop' — no pre-registered proxy.
- **C25 Bullish Side-by-Side White Lines** (2):
  - Textbook gap between the first candle and the last two — structurally impossible in 24/7 crypto; adapted replacement already in shape.
  - Textbook 'same open' leg for the last two candles — vacuous in crypto (O[i] == C[i-1]); adapted replacement already in shape.
- **C26 Bearish Side-by-Side White Lines** (2):
  - Textbook gap-down leg — structurally impossible in 24/7 crypto; adapted replacement already in shape.
  - Textbook 'similar opening prices' leg — vacuous in crypto (O[i] == C[i-1]); adapted replacement already in shape.
- **C27 Two Black Gapping Candles** (1):
  - Textbook gap before the two black candles — structurally impossible in 24/7 crypto; adapted replacement already in shape.
- **C29 High-Wave Candle** (1):
  - 'Confirmed by an opening gap' (Bulkowski tidbit) — a gap confirmation, structurally impossible in 24/7 crypto.
- **C32 Three Identical Crows** (1):
  - Open-at-prior-close legs (|O-C| <= 0.1*B) — near-vacuous in 24/7 crypto (O == prior C by construction); kept verbatim in the contract, binding content is the low-close legs.
- **C35 White Inverted Hammer** (1):
  - Bulkowski's first line of the two-line inverted hammer (tall black candle before the inverted hammer) — not in the contract shape; the contract tests the single-candle form only.
- **C39 Piercing Line — Deep** (1):
  - White candle opens below the black candle's low — structurally impossible in 24/7 crypto (open == prior close).
- **C40 Dark Cloud Cover — Deep** (1):
  - Black candle opens above the prior high — structurally impossible in 24/7 crypto (open == prior close). Adapted H(i) > H(i-1) leg already in shape.

## ADAPTED-gap patterns (9)

C01, C02, C13, C14, C21, C22, C25, C26, C27: the textbook gap leg is untestable in 24/7 crypto and the adapted replacement was already in the shape (see definitions-40new.md §2). The gap itself is recorded as untestable in the JSON for each; the adapted leg is NOT re-listed as a new condition. C25/C26 additionally have a vacuous 'same open' leg (open == prior close by construction). C32's open legs are near-vacuous for the same reason (not labelled ADAPTED in the definitions file, but recorded as untestable).

## Discrepancies the coordinator must see (contract shape vs textbook)

- **C04 Unique Three River Bottom — DIRECT CONTRADICTION:** contract requires the third candle to close ABOVE the second candle's close (C[i] > C[i-1]); Bulkowski and Nison require it to stay BELOW the second candle's close/body. The old test tested a different third candle from the textbook pattern. Also the contract lacks Bulkowski's harami-body leg for candle 2.
- **C03 Ladder Top:** Bulkowski's ladder has a 4th candle with an upper shadow and a 5th candle that gaps open above/below the prior body; the contract has a SMALL 4th candle and a LONG 5th with no gap leg.
- **C35 White Inverted Hammer:** Bulkowski's inverted hammer is a TWO-line pattern (tall black candle, then the inverted-hammer candle); the contract tests the single candle only.
- **C27 Two Black Gapping Candles:** Bulkowski counts it as TWO lines (gap + two black candles); the contract is three candles (adds a preceding LONG candle). Bulkowski also requires the second black candle to have a LOWER HIGH; the contract requires lower close/low instead.
- **C37/C38 Engulfing — Long:** Bulkowski's identification guidelines state a prior trend (down for bullish, up for bearish); the contract sets trend=none, so the old test applied no trend filter. L1 is entirely NEW for these two.
- **C30/C31 Long White/Black Line:** Bulkowski requires a body 3x the average body height over 2–3 weeks; the contract's LONG is 2x the median body over 20 bars — a looser threshold. Bulkowski's theoretical performance is continuation (58%/53%), while the contract classes them BULL/BEAR.
- **C17–C20 Marubozu variants:** Bulkowski's theoretical performance is continuation for all four, while the contract classes them BULL/BULL/BEAR/BEAR; Bulkowski states no prior trend for any of them.
- **C09/C10 Harami Cross:** Bulkowski's doji containment is within the prior day's HIGH–LOW range (shadows included); the contract requires the doji body inside the prior body — stricter on body, looser on shadows.
- **C23/C24 Tri-Star:** Bulkowski's middle-doji test is on doji BODIES (below/above the other two); the contract tests middle LOW/HIGH.
- **C21 Gap Three Methods:** Bulkowski's third-candle fill test uses shadows (opens above the second day's lower shadow, low below the first day's upper shadow); the contract uses bodies.
- **C07/C08 On/In-Neck, C39 Piercing, C40 Dark Cloud:** the textbook second candle opens below/above the prior low/high — structurally impossible in crypto (open == prior close). The contract already adapted these legs out; they are recorded as untestable, not silently dropped.
- **C26 Bearish Side-by-Side White Lines:** Bulkowski requires both white candles' closes to remain below the black candle's body — a leg the contract does not have.
- **C32 Three Identical Crows:** Bulkowski's example is three opening black marubozu candles (no upper shadows); the contract has no no-upper-shadow leg.

## Old-test coverage (summary)

The old test had shape + 5-bar trend where the trend column required it, and nothing else. So for every pattern with a checklist, L1's 10-bar/magnitude parts, L2, L3 and L4 are all NEW vs the old test (L1's 5-bar direction was already present where the contract required a trend). The exceptions are C37/C38, where even L1's direction is new (contract trend=none), and the 9 shape-only patterns, where the textbook itself adds no gate — their WITH column equals their WITHOUT column. Per-pattern detail is in each entry's `old_test_met` string in the JSON.
