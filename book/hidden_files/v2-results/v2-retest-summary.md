# v2 retest summary — combined multi-source checklist (contract v2)

Date: 2026-11-29. Retest worker run: 200 coins, 1 Mar 2024 – 27 Nov 2026,
6 timeframes (15m, 1h, 4h, 12h, 1d, 3d), global + single-coin scope,
outcome = sign of close 4 bars after completion, ties excluded,
base = unconditional P(direction) in the same window/scope.
WITH-FULL-v2 = shape + **all** in-main v2 conditions (ANDed);
WITH-GATES-v2 = shape + gate-strength in-main conditions only.
WITHOUT is copied from the v1 result files, recomputed from raw counts
(the old 4h/12h files store percentages; nothing was copied at face value).
All rates in the JSON outputs are fractions (0–1); chapter-table cells are
percentages, as in v1. Pooled numbers sum the 6 timeframes, so one market
move is counted at up to 6 resolutions — a summary, not independent evidence.

## Headline (pooled, global)

72 patterns retested (70 audit-flagged + C22 + C12 promoted). Of the 67
directional patterns, 44 have enough data to judge (pooled WITH n ≥ 100 in
both v1 and v2); the other 23 are too thin, and 5 patterns are direction-free
(A01, A03, C11, C12, C29 — judged on their up/down split, not a win rate).

- **Improve ≥ +2pp vs v1-WITH: 1 of the 70 audit-flagged patterns** (1 of 72
  retested). **Worse ≤ −2pp: 5. Within ±2pp: 37** (38 of 72). **Too little
  data: 23.** Direction-free: 4 of the 70 (5 of 72).
- Median pooled delta across the 44 classifiable patterns: **−0.15pp**
  (mean −0.29pp). The combined checklist, as ANDed, does not systematically
  help: 9 of the 44 beat their base by ≥ +2pp under v2, vs 10 under v1;
  16 beat their base at all under v2, vs 17 under v1.
- The only clear improvement is **B17** (+4.05pp, see below) — and even it
  only reaches 49.32% against a 49.05% base, i.e. +0.27pp above base.

## The 5 biggest v2-vs-v1 moves (pooled, global, win rate)

Improvements (only one clears +2pp):

| Pattern | v1 win (n) | v2 win (n) | Delta | Base |
|---|---|---|---|---|
| B17 Bullish Separating Lines | 45.27% (61,325) | 49.32% (659) | **+4.05pp** | 49.05% |
| C22 Downside Gap Three Methods | 49.88% (23,925) | 51.64% (213) | +1.77pp | 50.95% |
| C30 Long White Line | 45.68% (2,859,486) | 47.26% (510,972) | +1.58pp | 49.05% |
| C07 On-Neck Pattern | 48.14% (18,953) | 49.52% (9,879) | +1.38pp | 50.95% |
| B12 Bullish Kicker | 49.29% (75,427) | 50.38% (53,195) | +1.09pp | 49.05% |

Worsenings:

| Pattern | v1 win (n) | v2 win (n) | Delta | Base |
|---|---|---|---|---|
| C39 Piercing Line — Deep | 49.83% (197,026) | 46.38% (20,133) | **−3.45pp** | 49.05% |
| B05 Bullish Harami | 52.41% (13,863) | 49.09% (1,265) | **−3.31pp** | 49.05% |
| C15 Matching Low | 54.18% (60,395) | 51.84% (8,058) | **−2.34pp** | 49.05% |
| C40 Dark Cloud Cover — Deep | 51.20% (59,420) | 49.13% (7,500) | **−2.07pp** | 50.95% |
| C37 Bullish Engulfing — Long | 47.95% (241,898) | 45.94% (32,153) | **−2.01pp** | 49.05% |

B17's gain is driven by 15m (44.96% → 50.38%, n 530); its 1h arm got
worse (46.64% → 44.55%, n 101) and 4h/12h/1d arms have n ≤ 15, so the
pooled gain rests on one timeframe. C22's +1.77pp is on n = 213 — real but
small. C30 is the largest-n gainer (+1.58pp on n = 510,972) and still sits
below its base.

## Per-timeframe improve / worse counts (global WITH-FULL, v2 n ≥ 100)

| TF | Improve ≥ +2pp | Worse ≤ −2pp | Too thin / other (directional) |
|---|---|---|---|
| 15m | 3 | 7 | 23 |
| 1h | 9 | 5 | 25 |
| 4h | 6 | 8 | 32 |
| 12h | 7 | 6 | 38 |
| 1d | 6 | 5 | 45 |
| 3d | 0 | 1 | 60 |

No timeframe shows a consistent gain; 1h looks best (9 vs 5) and 15m worst
(3 vs 7), but the counts are small and the per-TF winners are not the same
patterns, so this reads as noise around a flat result, not a timeframe effect.

## Why so many patterns went thin: the dual-location trap

The single biggest mechanical effect of the combined checklist is that **13
patterns now carry both a yearly-low factor and a yearly-high factor**
(A01, A04, A16, B02, B10, B13, B21, C17, C18, C25, C28, C33, C34). ANDed,
both can hold only when the pattern's own range spans at least a third of
the prior 365-day range — almost never true. Their pooled WITH counts
collapse to 0–20 occurrences (from v1 pooled n of 1,611 to 612,566):

- Pooled WITH n = 0: A04 (v1 n 848,335), B02 (177,224), B10 (52,367),
  B21 (1,611), C18 (91,978), C28 (1,613), C33 (177,224).
- Pooled WITH n ≤ 20: A01 (10, from 2,077,698), A16 (18), B13 (3, from
  612,566), C17 (2, from 134,429), C25 (20), C34 (4).

Per timeframe the picture is the same: on 15m, 12 patterns have WITH n = 0;
on 3d, 26 do. Two further patterns collapse without the dual-location
mechanism (C23: pooled n 0, from 305 — L3 gate + tall + retrace +
yearly-high together; B06: pooled n 4, from 447). The chapter must not
present these as "the checklist made the pattern worse": under AND
semantics the checklist makes them **untestable**, because the two location
tidbits describe opposite ends of the yearly range and were never meant to
hold at once. Whether they should be tested as separate regimes (low-third
arm vs high-third arm) instead of one ANDed arm is a coordinator decision;
as specified, WITH-FULL ANDs them.

Direction-free patterns (up% v1 → v2, pooled): A01 49.08% → 30.00% but on
n = 10 (meaningless); A03 48.97% → 48.89% (n 1,783,130); C11 48.95% →
48.86% (n 346,508); C12 48.88% → 48.76% (n 460,361); C29 48.92% → 50.09%
(n 860,951). Apart from A01's collapse, the yearly additions move the
direction-free splits by at most ~1pp.

## Contradiction-variant results

All variant arms are pooled global + per-TF, win% vs base, in
`results_v2_variants.json`. Definitions are recorded per arm in that file.

**B06 Three White Soldiers (reversal vs retrace/continuation).** The
reversal arm (WITH-FULL, long) has n = 4 pooled (25.0% up vs 49.05% base)
and the swapped retrace arm (WITH minus L1 plus the retrace leg, short)
has n = 1 (100% down) — neither is usable. The only arm with data is the
pure retrace arm (shape + retrace leg only, short): 56.4% down vs 50.95%
base on n = 172, driven by 15m (55.7%, n = 140). Verdict: no reliable
conclusion; the retrace direction looks better than the reversal direction
on the only arm with data, but n = 172 pooled is thin.

**B07 Inverted Hammer near the yearly low (reversal vs continuation).**
Same occurrences (WITH-FULL + yearly-low third, n = 34,406): the reversal
reading wins 53.05% up vs 49.05% base, the continuation reading 46.95%
down vs 50.95% base. Reversal wins pooled and on 15m/1h/12h/1d/3d; only
4h flips (47.7% up, so continuation 52.3% down there, n = 1,302).
Verdict: reversal side wins.

**B07 Inverted Hammer (retrace vs reversal after a decline).** Reversal
(WITH-FULL) 52.63% up (n = 59,468) vs retrace variant (L1 swapped for
primary-up + local-down) 51.08% up (n = 18,715); both beat the 49.05%
base. Verdict: reversal side wins, narrowly (−1.55pp for the retrace
reading); the retrace reading works too, it is just not better.

**B12 Bullish Kicker (prior trend required or not).** With the downtrend
gate 50.38% up (n = 53,195) vs without any trend requirement 50.24% up
(n = 59,472), base 49.05%. Verdict: dead heat (+0.14pp) — the trend gate
makes no difference.

**B19 Three-Line Strike (uptrend vs bear market).** Uptrend (WITH-FULL)
52.84% up (n = 299) vs bear-market variant (50-bar downtrend + tall
strike candle) 58.33% up (n = 84), base 49.05%. Verdict: the bear-market
arm looks better by 5.5pp but on 84 occurrences — not claimable.

**B20 Ladder Bottom (long 4th-candle upper shadow vs any shadow).** Long
shadow 45.77% up (n = 3,063) vs any shadow (upper shadow > 0) 45.91% up
(n = 3,463), base 49.05%. Verdict: shadow length makes no difference;
both arms lose to base. Note: no threshold for "long" is stated in the
sources, so the long-shadow arm uses the contract's own tall-shadow proxy
(4th-candle upper shadow above the median upper shadow of the prior 20
bars); WITH-FULL itself enforces no shadow leg on the 4th candle.

**B13 Tweezer Bottom (definition vs tall-candle selection).** Definition
arm (WITH-FULL, no size filter) n = 3 pooled (33.3% up); tall-selection
arm (both candles LONG) n = 1 (0.0% up). Verdict: untestable — the
definition-vs-selection question cannot be answered because WITH-FULL
itself collapsed (dual-location pattern: yearly-low + yearly-high factors).
This is definition vs performance selection, and the two can coexist; the
data simply cannot separate them here.

**B16 Mat Hold (day 3 strictly descending vs any colour).** Strict arm
(WITH-FULL) n = 1 pooled (0.0% up); any-colour-day-3 arm (day-3 black leg
and descending-closes legs dropped, days 2 and 4 stay black) n = 9
(44.44% up vs 49.05% base). Verdict: untestable — both arms have almost
no data.

**A15 Advance Block (retrace in a downtrend vs reversal after an
uptrend).** Uptrend arm (WITH-FULL, down) n = 9 (55.56% down vs 50.95%
base); retrace arm n = 1 (0.0% down). Verdict: untestable.

**A18 Stick Sandwich (retrace in an uptrend vs reversal after a
downtrend).** Downtrend arm (WITH-FULL, up) 51.89% (n = 95,881) vs
retrace arm (L1 swapped for primary-up + local-down) 50.43%
(n = 38,217), base 49.05%. Verdict: reversal side wins narrowly
(−1.46pp for the retrace reading); both arms beat base.

**C35 White Inverted Hammer near the yearly low (reversal vs
continuation).** Same occurrences (WITH-FULL + yearly-low third,
n = 86,213): reversal 51.18% up vs 49.05% base, continuation 48.82% down
vs 50.95% base. Verdict: reversal side wins pooled, but not on every
timeframe (continuation wins on 4h, 12h and 3d).

**C35 White Inverted Hammer (retrace vs reversal after a decline).**
Reversal (WITH-FULL) 50.72% up (n = 149,195) vs retrace variant 50.34%
up (n = 57,008), base 49.05%. Verdict: dead heat (−0.38pp) — no
difference between the readings.

**B02 / A08: no variant run.** B02's contradiction is attribution-only
(the confirmation side was re-attributed to common practice; L4 stays
separate) and the confirmation test already exists as the separate L4
test. A08's main test already reports both breakout directions, so no
separate variant is needed.

## Verification

- **A06 / A18 unchanged: verified.** Both patterns changed only via
  records (A06: unadded items only; A18: contradiction record only), and
  their v2 WITH numbers are identical to v1 on all 24 cells each
  (6 timeframes × global/single-coin × WITH-FULL/WITH-GATES: n_occ, n,
  ties and pos all match exactly).
- **WITHOUT recomputation: exact.** Recomputing WITHOUT from the raw
  shapes reproduces the old files' win rates with max absolute difference
  0 across all 72 patterns × 6 timeframes × 2 scopes; pooled WITHOUT in
  `results_v2_pooled.json` is identical to v1.
- **Monotonicity: 0 violations.** WITH-FULL n ≤ WITH-GATES n ≤ WITHOUT n
  everywhere (per timeframe, scope and pattern).
- **Volume: clean.** No coin/timeframe failed the volume check, so no
  L2 fail-closed path was triggered.
- **C12 promotion (Step 0a): done.** The yearly-low tidbit was added as
  condition C12-C7 in `v2-conditions.json` and C12-S1 in
  `v2-conditions-checklist.json` (proxy: pattern low within the lowest
  third of the prior 365-day range, per contract §1), `has_textbook_
  checklist` set true, and C12 is now in the retest set. Its WITH is
  shape + the yearly-low factor only: the contract's L2 volume layer was
  **not** added (the checklist `with_layers` stayed empty, exactly as in
  v1, where C12's WITH equalled its shape), so the promotion isolates the
  yearly-low effect. Result: up 48.88% → 48.76% pooled (n 758,362 →
  460,361) — the yearly-low factor barely moves the split. No pattern
  stays checklist-free.
- **B17 (Step 0b):** the yearly-high continuation tidbit stayed in main
  WITH as a factor, as confirmed; B17 is the one clear v2 improvement
  (+4.05pp pooled, n = 659).
- **B21 / B07 retraces (Step 0c):** B21's retrace stayed in main WITH
  (B21-S5); B07's identical-shaped retrace stayed a contradiction variant
  only. B21's pooled WITH is n = 0 anyway (dual-location pattern), so its
  retrace leg cannot be judged from this run.

## Chapter-table diff note (`v2-chapter-tables-v2.json`)

Same schema as `v2-chapter-tables.json`, WITH (full) cells replaced by v2
numbers for the 72 retested patterns; untouched patterns keep v1 numbers.
**297 of 936 full cells changed by ≥ 2pp** (72 patterns × 13 full cells:
pooled + 6 timeframes × global/single-coin). Of those, only **85 have
v2 n ≥ 100**; the other 212 are thin cells (mostly the collapsed
dual-location patterns and 3d arms), where a 20–70pp swing is one or two
occurrences — e.g. C15 3d global full 71.95% → 0.0%, C08 1d single-coin
full 33.33% → 100%. **18 pooled-full cells changed by ≥ 2pp**, of which
the meaningful ones (n ≥ 100) are B17 +4.05pp, B09 +3.18pp, C24 +3.09pp,
B05 −3.31pp, C39 −3.45pp, C15 −2.34pp, C40 −2.07pp, C37 −2.01pp; the rest
are thin (A16 +33.95pp on n = 18, B16 −45.31pp on n = 1, S16 −50.00pp on
n = 4, B06 −20.41pp on n = 4, B13 −16.61pp on n = 3, C25 −18.93pp on
n = 19, B14 −11.61pp on n = 5, C26 +9.80pp on n = 21, A15 −4.68pp on
n = 9, A01 −19.08pp on n = 10).

## Method notes for the coordinator

- Strengths were matched from contract SPECIFIC to checklist rule by proxy
  text, not by index (matters for C12, whose new S1 maps to contract
  C12-C7, not C12-C5). All 189 implementable specifics in the retest set
  were implemented (44 reused verbatim from v1, 145 new v2 rules:
  yearly-third, 50-bar trend, retrace, EMA50, tall-candle / tall-shadow /
  combined-shadow, LONG lags, duration, NOT-both, and similar proxies).
  Layer source is the checklist `with_layers`, which matches the
  contract's in-main layers for every pattern except C12 (see above).
- Yearly-third specifics require 365 days of history (i ≥ N365 bars), so
  their WITH cells are empty for the first 365 days of the window by
  construction; on 3d that leaves only ~212 usable bars per coin.
- Variant trend-swap arms keep all non-L1 WITH conditions and replace
  only the L1 leg, except B06's pure-retrace sensitivity arm (shape +
  retrace leg only) and B20's shadow arms (WITH-FULL plus the shadow leg,
  since WITH-FULL enforces no shadow leg there).
- Files: `results_v2_{15m,1h,4h,12h,1d,3d}.json`,
  `results_v2_pooled.json`, `results_v2_variants.json`,
  `v2-chapter-tables-v2.json`, plus scripts `retest_v2.py`,
  `retest_v2_write.py`, counts `retest_v2_counts.pkl`, run log
  `retest_v2_runlog.json` and `retest_v2.log`.

## v2.1 dual-yearly fix

Date: 2026-11-29. Contract v2.1 (`contract_version: "2.1"`, §11 of
`v2-conditions.md`). The v2 AND of a yearly-low factor and a yearly-high
factor was a logic error: a pattern cannot sit in both thirds of the yearly
range at once, so pooled WITH n collapsed to 0–20 for 13 patterns. v2.1
re-runs those 13 patterns only (all 6 timeframes, global + BTC,
WITH-FULL-v2.1 / WITH-GATES-v2.1; WITHOUT copied from v2). Full change
note: `v2-dual-yearly-fix.md`; scripts `retest_v2p1.py`,
`retest_v2p1_write.py`; counts `retest_v2p1_counts.pkl`; run log
`retest_v2p1_runlog.json`; results `results_v2p1_{tf}.json`,
`results_v2p1_pooled.json`. Verification: WITHOUT recomputed from shapes
matches v2 exactly (0 mismatches); WITH-GATES-v2.1 is identical to
WITH-GATES-v2 on every cell (0 differing — every yearly specific is a
factor); monotonicity 0 violations; volume clean.

Per-pattern classification (OR = both tidbits predict the tested direction,
so the location check is low-third OR high-third; VARIANT = the yearly-high
tidbit points the opposite way, so only the yearly-low tidbit stays in main
WITH and the high tidbit becomes a variant arm tested in the opposite
direction; NEUT-arms = A01 is direction-free, two separate regime arms):

| Pattern | Fix | v2 WITH n_occ (pooled) | v2.1 WITH n_occ (pooled) | v2.1 WITH win% | WITHOUT win% | Base |
|---|---|---|---|---|---|---|
| A01 Doji (standard) | NEUT-arms | 10 | 1,791,653 | up 49.17% | up 48.98% | up 49.05% |
| A04 White Marubozu | OR | 0 | 318,085 | 46.27% | 44.36% | 49.05% |
| A16 Deliberation (Stalled) | VARIANT | 18 | 2,649 | 59.79% | 54.64% | 50.95% |
| B02 Hammer | VARIANT | 0 | 99,065 | 50.01% | 49.16% | 49.05% |
| B10 Three Inside Up | VARIANT | 0 | 7,184 | 49.20% | 48.79% | 49.05% |
| B13 Tweezer Bottom | VARIANT | 3 | 348,640 | 49.69% | 48.85% | 49.05% |
| B21 Meeting Lines | VARIANT | 0 | 345 | 47.55% | 49.14% | 49.05% |
| C17 Opening White Marubozu | OR | 2 | 42,999 | 46.06% | 48.14% | 49.05% |
| C18 Closing White Marubozu | OR | 0 | 34,745 | 46.05% | 47.36% | 49.05% |
| C25 Side-by-Side White Lines | OR | 20 | 29,251 | 45.58% | 45.56% | 49.05% |
| C28 Bearish Meeting Lines | OR | 0 | 1,801 | 51.36% | 51.45% | 50.95% |
| C33 White Hammer | VARIANT | 0 | 99,065 | 50.01% | 49.09% | 49.05% |
| C34 Black Hammer | VARIANT | 4 | 113,400 | 51.12% | 50.55% | 49.05% |

The fix restores testability but does not create an edge: only A16 clears
+2pp above base with n ≥ 100 (59.79%, n = 2,579; but WITHOUT is already
54.64%, so the shape does most of the work), and C34 only marginally
(51.12% vs 50.55% WITHOUT). B02 and C33 have identical v2.1 numbers (same
WITH mask). B21 (n = 345) and C28 (n = 1,801) stay thin, both with BTC
n = 0. Chapter tables (`v2-chapter-tables-v2.json`): only these 13
patterns' WITH-full cells overwritten (169 cells, 134 changed value, 35
still null in both versions); everything else verified byte-identical.

Variant arms (pooled, global; appended to `results_v2_variants.json`,
existing v2 arms untouched):

- **B02 / C33 hammer at the yearly high (short):** 48.37% down vs 50.95%
  base (n = 2,084 each; identical masks). The reversal reading loses —
  hammers at the yearly high go up more often than the base down rate.
- **B10 three inside up at the yearly high (short):** 48.61% down vs
  50.95% base (n = 216). Reversal reading loses; thin.
- **B13 tweezer bottom at the yearly high (short):** 49.43% down vs
  50.95% base (n = 8,210). Reversal reading loses.
- **C34 black hammer at the yearly high (short):** 48.69% down vs 50.95%
  base (n = 2,200). Reversal reading loses.
- **A16 deliberation at the yearly high (long, continuation):** 37.11% up
  vs 49.05% base (n = 98; P(down) 62.89%). The continuation reading fails
  badly — deliberations at the yearly high still go down.
- **B21 meeting lines at the yearly high (short):** n = 1 (0.00% down).
  Untestable; the wording ("Reversals occur most often within a third of
  the yearly high in a bull market") is ambiguous and took the conservative
  variant treatment — one occurrence cannot adjudicate it.
- **A01 yearly-low arm:** P(up) 48.98% vs base 49.05% (n = 1,076,513).
  **A01 yearly-high arm:** P(up) 49.32% vs base 49.05% (n = 20,486). No
  location effect for doji.

C23 (Bullish Tri-Star) was NOT fixed: it has only one yearly condition
(yearly-high), so its v2 WITH n = 0 has a different cause. Leg-by-leg
diagnosis (pooled global n_occ): shape 6,495 → +L1 3,480 → +L3 3,128 →
+S1 344 → +S2 (yearly-high) 0. Only 61 shapes sit at the yearly high at
all; dropping S2 alone restores 77 occurrences, dropping any other single
leg restores at most 3. The yearly-high location is nearly incompatible
with the rest of the checklist (sustained downtrend + 20-bar low +
middle-doji-body-below). No fix forced — C23 stays WITH n = 0, and the
chapter should say the checklist as specified is untestable for this
pattern, not that the pattern fails.
