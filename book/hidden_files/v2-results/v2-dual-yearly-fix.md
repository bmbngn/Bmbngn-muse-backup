# v2.1 dual-yearly fix — change note

Date: 2026-11-29. Contract v2.1 (`contract_version: "2.1"`).
Backups of the v2 files: `v2-conditions-v2.json`, `v2-conditions-checklist-v2.json`
(in `hidden_files/`). Contract §11 records this fix.

## The bug

The v2 retest exposed a real logic error in the combined checklist: 13 patterns
now carry BOTH a yearly-low factor and a yearly-high factor, and WITH-FULL
ANDed them — but a pattern cannot sit in both thirds of the yearly range at
once, so pooled WITH n collapsed to 0–20 for those patterns (e.g. B13:
612,566 → 3). ANDing two alternative regimes is wrong.

The two yearly thirds are mutually exclusive by construction: the pattern's
own low sits in the lowest third of the prior 365-day range, or its high
sits in the highest third — almost never both (both hold only when the
pattern's own range spans at least a third of the yearly range).

## Classification (Step 1)

Each pair was classified by reading the exact tidbit wordings in the contract
(+ the multi-source audit, which corroborates the low-side wording for
B02/B10/B13/B21/A01/A04/A16; for C17/C18/C25/C28/C33/C34 the audit recorded
only the yearly-low item and the high tidbit was an EXTRA split verified
against the live page) against the pattern's tested direction.

- **OR (same direction):** both tidbits predict the tested direction — the
  pattern works when it sits in EITHER notable yearly position.
- **VARIANT (opposite direction):** the yearly-high tidbit points against
  the tested direction — it becomes a separate variant arm, tested in the
  opposite direction.
- **NEUT-arms:** A01 is direction-free, so the pair cannot be resolved by
  direction — two separate regime arms.

Bulkowski semantics used throughout: for a reversal pattern, "act as
reversals" at the yearly high means it reverses the prevailing (up) move
— down; "act as continuations" means the prior trend continues — for a
bullish pattern that is up, for a bearish reversal pattern (which follows
an uptrend) that is also up, and for C28's bear-market arm that is down.

### OR — 5 patterns

| Pattern | Tested dir | Yearly-low tidbit | Yearly-high tidbit | Why OR |
|---|---|---|---|---|
| A04 White Marubozu | up | "White marubozu candles within a third of the yearly low perform best" (pp.547-549) | "White marubozu patterns within a third of the yearly high act as continuations most often" (pp.547-549) | Continuation of a white marubozu = price keeps rising = up. Both predict up. |
| C17 Opening White Marubozu | up | "Opening white marubozu candles within a third of the yearly low perform best" (pp.539-541) | "Opening white marubozu within a third of the yearly high frequently act as continuations" (pp.539-541) | Continuation = up. Both predict up. |
| C18 Closing White Marubozu | up | "Closing white marubozu candles within a third of the yearly low perform best" (pp.523-525) | "Closing white marubozu within a third of the yearly high tend to act as continuations" (pp.523-525) | Continuation = up. Both predict up. |
| C25 Bullish Side-by-Side White Lines | up | "Bullish side-by-side white lines candles within a third of the yearly low perform best" (pp.688-690) | "Bullish side-by-side white lines within a third of the yearly high tend to act as continuations" (pp.688-690) | Continuation of the uptrend = up. Both predict up. |
| C28 Bearish Meeting Lines | down | "Bearish meeting lines candles that appear within a third of the yearly low perform best" (pp.573-576) | "Bearish meeting lines in a bear market within a third of the yearly high act as continuations most often" (pp.573-576) | Continuation in a bear market = down. Both predict down. The high arm carries its bear-market leg (C[i-1] < C[i-51]) inside the OR arm. |

### VARIANT — 7 patterns

| Pattern | Tested dir | Yearly-low tidbit (kept in main WITH) | Yearly-high tidbit (→ variant arm) | Why VARIANT |
|---|---|---|---|---|
| B02 Hammer | up | "Hammers that appear within a third of the yearly low perform best" (p.351) | "Hammers within a third of the yearly high frequently act as reversals" (p.353) → `bearish_hammer_at_high`, tested down | A hammer at the top reverses the uptrend down, opposite to tested up. |
| B10 Three Inside Up | up | "Three inside up candles that appear within a third of the yearly low perform best" (p.750) | "Three inside up patterns within a third of the yearly high tend to act as reversals most often" (p.753) → `bearish_three_inside_up_at_high`, tested down | Same "act as reversals" wording family as B02; reversal at the high = down. |
| B13 Tweezer Bottom | up | "Tweezer bottoms that appear within a third of the yearly low perform best" (p.832) | "Tweezer bottoms within a third of the yearly high tend to act as reversals most often" (p.834) → `bearish_tweezer_bottom_at_high`, tested down | Same wording family as B02; reversal at the high = down. |
| B21 Meeting Lines | up | "Meeting lines that appear within a third of the yearly low perform best" (p.582) | "Reversals occur most often within a third of the yearly high in a bull market" (p.585) → `bearish_meeting_lines_at_high`, tested down | **AMBIGUOUS — conservative treatment.** "Reversals occur" (not "act as reversals") admits a retrace-up reading: a bullish reversal after a pullback near the high in a bull market. Per the task rule (ambiguous → variant, not OR), it is a variant. The variant arm itself adjudicates: if the at-high arm goes up more than down, the OR/retrace reading was right. The high arm carries its bull-market leg (C[i-1] > C[i-51]). |
| C33 White Hammer | up | "Hammers within a third of the yearly low perform best" (pp.351-353) | "Hammers within a third of the yearly high frequently act as reversals" (pp.351-353) → `bearish_white_hammer_at_high`, tested down | Same as B02. |
| C34 Black Hammer | up | "Black hammers within a third of the yearly low perform best" (pp.351-353) | "Black hammers within a third of the yearly high frequently act as reversals" (pp.351-353) → `bearish_black_hammer_at_high`, tested down | Same as B02. |
| A16 Deliberation (Stalled) | down | "Deliberation candles within a third of the yearly low perform best" (pp.195-198) | "Deliberations within a third of the yearly high act as continuations most often" (pp.195-198) → `bullish_deliberation_at_high`, tested up | Deliberation follows an uptrend (L1 up); continuation = the uptrend continues = up, opposite to tested down. |

### NEUT-arms — 1 pattern

| Pattern | Yearly-low tidbit | Yearly-high tidbit | Treatment |
|---|---|---|---|
| A01 Doji (standard) | "Southern doji: doji that appear within a third of the yearly low perform best" (p.260) | "Southern doji: within a third of the yearly high tend to act as reversals" (p.262) | No direction to resolve by ("perform best" for a direction-free doji; "reversals" with no stated direction). Two separate regime arms — `yearly_low_arm` and `yearly_high_arm`, each reporting P(up)/P(down). Neither is in main WITH. |

### C23 — NOT fixed (different cause)

C23 (Bullish Tri-Star) has only ONE yearly condition (C23-C6 / C23-S2:
"Bullish tri-star candles within a third of the yearly high tend to act as
reversals most often", pp.823-825). Its v2 WITH n = 0 is NOT a dual-yearly
AND problem, so no fix was forced. Cause (diagnosed leg-by-leg, § Results):
the conjunction L1 downtrend gate + L3 20-bar-low gate + S1 middle-doji-body-
below + S3 tall-range + S4 retrace-in-uptrend + S2 yearly-high. A tri-star
at the yearly high after a sustained downtrend, with its low at the 20-bar
low, is vanishingly rare — see the leave-one-out counts below.

## Contract edits (Step 2, v2.1)

- Top-level `"contract_version": "2.1"` in `v2-conditions.json`. No other
  condition changed in substance.
- **OR patterns (A04, C17, C18, C25, C28):** both yearly conditions carry
  `"regime_group": "yearly_pair", "pair_logic": "or"` (contract + checklist),
  and the checklist entry carries a `yearly_pair_rule`: the location check
  passes if EITHER yearly condition holds (with any regime leg the rule
  itself carries). The rest of the WITH checklist is unchanged. A
  `yearly_pair: {logic: "or", ...}` record sits on the pattern in the
  contract.
- **VARIANT patterns (B02, B10, B13, B21, C33, C34, A16):** only the
  direction-consistent (yearly-low) tidbit stays in main WITH. The
  opposite-direction tidbit moved to the pattern's `contradictions` array
  (topic + side_a/side_b with source + wording + variant-test proposal)
  AND a new `variant_arms` entry (arm name, condition id, wording, source,
  direction, definition, variant test). The checklist marks it
  `implementable: false` with a v2.1 reason (rule text kept, plus a
  `variant_arm` pointer). The contract condition carries
  `v2_1_status: "variant_only"`.
- **A01:** both yearly conditions moved to `variant_arms` (`yearly_low_arm`,
  `yearly_high_arm`, direction `none`) + a `contradictions` entry; both
  checklist entries are `implementable: false` with a v2.1 reason. Main
  WITH has no yearly factor.
- Verification: parsed diff of v2 vs v2.1 touches exactly the 13 patterns
  in both files (plus the top-level version marker); `v2-conditions.md`
  §11 records the fix.

## Re-run (Step 3)

Worker: `retest_v2p1.py` (imports `v2lib`, does not modify it; reuses the
v2 rule parser + outcome/base/pooling rules from `retest_v2.py`). Scope:
the 13 patterns only, all 6 timeframes, 200 coins, 2024-03-01–2026-11-27,
global + BTC, arms WITH-FULL-v2.1 and WITH-GATES-v2.1. WITHOUT copied from
the v2 files (and recomputed from shapes as a verification — must match v2
exactly). Variant arms: base WITH (all non-yearly conditions) + the one
yearly rule, in the opposite direction (A01 arms: direction `none`,
P(up)/P(down)).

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

Verification (from `retest_v2p1_runlog.json`):

- WITHOUT recomputation vs v2 files: **0 mismatches** (all 13 patterns ×
  6 timeframes × 2 scopes, n_occ/n/ties/up/down all exact).
- WITH-GATES-v2.1 vs WITH-GATES-v2: **0 differing cells** (expected — every
  yearly specific is a factor, so no gate-strength condition moved).
- Monotonicity (WITH-FULL n ≤ WITH-GATES n ≤ WITHOUT n): **0 violations**.
- Volume: **clean** — no coin/timeframe failed the volume check.
- Elapsed: 2,271s for the 13 patterns + 9 variant arms + C23 diagnostic
  (15m dominates: 1,121s; 1h 360s; 4h 224s; 12h 198s; 1d 196s; 3d 172s).
  One service restart killed the first run at 15m 50/200; the rerun used
  per-TF checkpoints (`retest_v2p1_partial.pkl`) and completed all 6 TFs.

## Results (Step 4)

### Pooled WITH n, v2 → v2.1 (global, n_occ) and new pooled WITH win% vs WITHOUT

| Pattern | Fix | v2 WITH n_occ | v2.1 WITH n_occ | v2.1 WITH win% | WITHOUT win% | Base | Verdict |
|---|---|---|---|---|---|---|---|
| A01 Doji (standard) | NEUT-arms | 10 | 1,791,653 | up 49.17% | up 48.98% | up 49.05% | No location effect: main WITH (no yearly factor) sits on base. |
| A04 White Marubozu | OR | 0 | 318,085 | 46.27% | 44.36% | 49.05% | OR helps vs WITHOUT (+1.91pp) but still −2.78pp below base. |
| A16 Deliberation | VARIANT | 18 | 2,649 | **59.79%** | 54.64% | 50.95% | The one clear gainer: +8.84pp above base, +5.15pp vs WITHOUT. But WITHOUT is already 54.64% — the shape does most of the work; per-TF 56–74% (15m 59.96% n=1,650; 1h 56.22%; 4h 62.56%; 12h 61.34%; 1d 73.33% n=60; 3d 73.68% n=19). BTC n=2, useless. |
| B02 Hammer | VARIANT | 0 | 99,065 | 50.01% | 49.16% | 49.05% | +0.96pp above base, +0.85pp vs WITHOUT. Nothing. |
| B10 Three Inside Up | VARIANT | 0 | 7,184 | 49.20% | 48.79% | 49.05% | +0.15pp above base. Nothing. |
| B13 Tweezer Bottom | VARIANT | 3 | 348,640 | 49.69% | 48.85% | 49.05% | +0.64pp above base, +0.84pp vs WITHOUT. Nothing. |
| B21 Meeting Lines | VARIANT | 0 | 345 | 47.55% | 49.14% | 49.05% | Worse than WITHOUT, and thin (n=286; mostly 15m). BTC n=0. |
| C17 Opening White Marubozu | OR | 2 | 42,999 | 46.06% | 48.14% | 49.05% | Worse than WITHOUT (−2.08pp), below base. |
| C18 Closing White Marubozu | OR | 0 | 34,745 | 46.05% | 47.36% | 49.05% | Worse than WITHOUT (−1.31pp), below base. |
| C25 Side-by-Side White Lines | OR | 20 | 29,251 | 45.58% | 45.56% | 49.05% | OR changes nothing (+0.02pp vs WITHOUT), still below base. |
| C28 Bearish Meeting Lines | OR | 0 | 1,801 | 51.36% | 51.45% | 50.95% | No gain vs WITHOUT (−0.09pp), thin (n=1,511). BTC n=0. |
| C33 White Hammer | VARIANT | 0 | 99,065 | 50.01% | 49.09% | 49.05% | Identical to B02 (same WITH mask: white-body hammer + L1 + L3 + yearly-low). +0.96pp above base. |
| C34 Black Hammer | VARIANT | 4 | 113,400 | 51.12% | 50.55% | 49.05% | +2.07pp above base, but only +0.57pp vs WITHOUT. Marginal. |

Notes: B02 and C33 have identical v2.1 WITH numbers (same mask — the
white-body rule makes B02's WITH equal C33's; their variant arms are
identical too). Every fixed pattern except B21/C28 now has n ≥ 1,500
pooled; B21 (345) and C28 (1,801) stay thin, and both have BTC n = 0.
The fix restores testability but does not create an edge: only A16 clears
+2pp above base with n ≥ 100, and C34 only marginally — the same flat
picture as the v2 headline.

### Variant arms (pooled, global)

- **B02 `bearish_hammer_at_high`** (down): n=2,084, **48.37% down vs
  50.95% base** (P(up) 51.63%). Verdict: the reversal reading LOSES —
  hammers at the yearly high go up more often than the base down rate;
  Bulkowski's "frequently act as reversals" does not hold in this data.
  BTC n=209, 42.58% down.
- **B10 `bearish_three_inside_up_at_high`** (down): n=216, **48.61% down
  vs 50.95% base** (P(up) 51.39%). Verdict: reversal reading loses; thin.
- **B13 `bearish_tweezer_bottom_at_high`** (down): n=8,210, **49.43%
  down vs 50.95% base** (P(up) 50.57%). Verdict: reversal reading loses
  (best-powered of the hammer-family arms, still below base). BTC n=808,
  43.32% down.
- **B21 `bearish_meeting_lines_at_high`** (down): n=1, **0.00% down**
  (the single occurrence went up). Verdict: untestable — one occurrence
  cannot adjudicate the ambiguous wording; it weakly favours the
  retrace-up (OR) reading, but n=1 is nothing.
- **C33 `bearish_white_hammer_at_high`** (down): n=2,084, **48.37% down
  vs 50.95% base**. Verdict: identical to B02 (same mask); reversal
  reading loses.
- **C34 `bearish_black_hammer_at_high`** (down): n=2,200, **48.69% down
  vs 50.95% base** (P(up) 51.31%). Verdict: reversal reading loses.
- **A16 `bullish_deliberation_at_high`** (up): n=98, **37.11% up vs
  49.05% base** (P(down) 62.89%). Verdict: the continuation reading FAILS
  badly — deliberations at the yearly high still go down nearly
  two-thirds of the time; they act as reversals (the tested direction)
  even at the high. Thin (n=97) but the direction is unambiguous.
- **A01 `yearly_low_arm`** (P(up)/P(down)): n_occ=1,076,513, **P(up) 48.98%
  vs base 49.05%**. Verdict: no location effect.
- **A01 `yearly_high_arm`** (P(up)/P(down)): n_occ=20,486, **P(up) 49.32%
  vs base 49.05%**. Verdict: no location effect; the high arm is also far
  thinner than the low arm (doji cluster at yearly lows, not highs).

### C23 diagnosis (global n_occ per TF)

C23 has ONE yearly condition (yearly-high S2), so its v2 WITH n = 0 is
not the dual-yearly bug. Leg-by-leg counts (shape & each leg alone,
cumulative AND, leave-one-out):

| TF | shape | +L1 | +L3 | +S1 | +S2 (yr-high) | +S3 | +S4 | cum L1→L3→S1 | cum +S2 | LOO drop S2 | full |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 15m | 5,025 | 2,706 | 4,486 | 605 | 41 | 4,097 | 1,160 | 310 | 0 | 70 | 0 |
| 1h | 1,044 | 545 | 698 | 65 | 12 | 825 | 214 | 29 | 0 | 7 | 0 |
| 4h | 264 | 134 | 114 | 8 | 5 | 226 | 43 | 4 | 0 | 0 | 0 |
| 12h | 86 | 52 | 19 | 2 | 2 | 62 | 18 | 1 | 0 | 0 | 0 |
| 1d | 51 | 29 | 13 | 0 | 0 | 42 | 11 | 0 | 0 | 0 | 0 |
| 3d | 25 | 14 | 0 | 0 | 1 | 21 | 3 | 0 | 0 | 0 | 0 |
| **Pooled** | **6,495** | **3,480** | **5,330** | **680** | **61** | **5,273** | **1,449** | **344** | **0** | **77** | **0** |

The binding leg is **S2, the yearly-high third**: only 61 of 6,495 shapes
sit at the yearly high at all, and none of the 344 occurrences surviving
L1+L3+S1 is among them (cum_thru_S2 = 0 on every TF). Dropping S2 alone
restores 77 occurrences (70 on 15m); dropping any other single leg
restores at most 3. Cause: a tri-star at the yearly high after a sustained
downtrend, with its low at the 20-bar low (L3) and the middle doji's body
below the other two (S1), is vanishingly rare — the yearly-high location
is nearly incompatible with the rest of the checklist. No fix forced:
the yearly-high tidbit is the only yearly condition, and removing it
would be deleting a textbook condition to manufacture n, not fixing a
logic error. C23 stays WITH n = 0; the chapter should say the checklist
as specified is untestable for this pattern, not that the pattern fails.

### Patterns whose WITH n is still 0 after the fix

- **None of the 13 fixed patterns**: the smallest pooled WITH n_occ is
  B21 at 345 (global), and B21/C28 have BTC n_occ = 0. Per-TF, 35 of the
  169 overwritten chapter-table cells are still null in both v2 and v2.1
  (thin BTC/3d cells where v2.1 n is also 0 — e.g. B21 BTC on every TF,
  C28 BTC on every TF, A16 BTC except 15m).
- **C23 (not fixed)**: WITH n_occ = 0 pooled and on every TF, for the
  reason diagnosed above — the yearly-high leg, not a dual-yearly AND.

## Files

- `retest_v2p1.py`, `retest_v2p1_write.py`, `retest_v2p1_counts.pkl`,
  `retest_v2p1_runlog.json`, `retest_v2p1_stats.json`,
  `retest_v2p1.log` — this run.
- `results_v2p1_{15m,1h,4h,12h,1d,3d}.json`, `results_v2p1_pooled.json` —
  v2.1 numbers for the 13 patterns (WITHOUT copied from v2). The v2 result
  files are untouched.
- `results_v2_variants.json` — 9 v2.1 arms APPENDED (B13's v2
  definition/tall-selection arms kept as run on the collapsed v2 WITH).
- `v2-chapter-tables-v2.json` — only the 13 patterns' WITH-full cells
  overwritten with v2.1 numbers (13 patterns × 13 cells = 169 cells);
  all other cells verified unchanged against the pre-write snapshot.
- `v2-retest-summary.md` — § "v2.1 dual-yearly fix" appended.
