# Contract v2 change log — multi-source audit applied (2026-11-29)

**Basis:** `v2-conditions-v1.json` (612 conditions) → `v2-conditions.json` v2 (724 conditions).
**Audit:** `v2-multisource-audit.json` + `.md` — 119 omissions across 70 patterns, 8 contradictions.
**Rule applied (John, 2026-11-29 10:35 WIB):** combine conditions from multiple sources when they do not contradict; attribute each to who set it; show contradictions, do not merge them silently.
**Script:** `v2-conditions/apply_multisource_audit_v2.py` (NOT idempotent — asserts 612 conditions on load; re-run only from the v1 backups).
**Backups:** `v2-conditions-v1.json`, `v2-conditions-checklist-v1.json` (same directory).

**Note on a bug found and fixed during this run:** the first run applied bundle splits before promotions, so A11's split (index 5 → 2 items) shifted the scallop condition from index 6 to 7 and the promotion landed on the wrong condition (tall candle wrongly set `testable=untestable`; scallop left unpromoted). The script was fixed (promotions run BEFORE splits) and re-run from the v1 backups. All counts below are from the corrected run. The retest worker should use only the corrected files.

## Headline counts (v1 → v2)

| Metric | v1 | v2 | Change |
|---|---|---|---|
| Total conditions | 612 | **724** | +112 net |
| Gates / factors | 234 / 378 | **242 / 482** | +8 / +104 |
| New condition texts | — | **147** | 137 `in_main` + 7 `separate` + 3 `untestable` |
| In-place promotions (same text, flags fixed) | — | **13** | 5 L2 fixes + 8 bundle promotions |
| `applies:true` + `testable:in_main` | 264 | **413** | +149 |
| `applies:true` + `separate` | 73 | 80 | +7 |
| `applies:true` + `untestable` | 77 | 46 | −31 |
| `applies:false` + `in_main` | 34 | 27 | −7 |
| `applies:false` + `untestable` | 157 | 151 | −6 |
| Patterns with a textbook checklist | 89 | **99** | +10 (only C12 stays checklist-free) |
| Checklist entries | 184 | **320** | +136 |
| Checklist implementable / not | 76 / 108 | **220 / 100** | +144 / −8 |
| Contradictions recorded | 0 (A15/A18 only in doc §7) | **14 entries across 12 patterns** | +14 |
| `set_by` totals | Bulkowski 401, Nison 211 | **Bulkowski 516, Nison 207, "Common trading practice" 1** | Nison −4 = the 4 L2 fixes re-attributed to Bulkowski + B02 L4 re-attributed to Common practice, offset by 1 new Nison condition (B21 not-a-doji) |
| Conditions with stable ids | 0 | **724/724** (`{PID}-C{n}`, 1-based in final order) | |
| `conditions_by_setter` | absent | **present on all 100 patterns** | |

## Audit reconciliation (119 omissions, exact)

- **98 entries produced new condition texts: 147 texts** — 98 first items + 49 extra single-item conditions (see "Extras beyond the audit" below; the audit counted each multi-item bundle as 1).
- **21 entries produced no new text:**
  - **7 recorded as contradiction variants instead of main-checklist conditions:** A15 retrace, A18 retrace, B06 retrace, B07 retrace, B07 yearly-low, B19 bear-market regime, B16 day-3 variant.
  - **1 not added:** A06 bundle (3 mirror-inferred tidbits — see "Not added").
  - **5 L2 fixes** (modified existing conditions, 0 new texts): B06, B14, B19, B20, A07.
  - **8 in-place promotions** (same text, flags fixed): A05 yearly-low, A11 scallop, C07 yearly-low, C15 retrace, C16 retrace, C37 retrace, C38 retrace, C39 primary-trend, C40 retrace — counted as 8 entries (C40's yearly-low was a split, i.e. a new text, not a promotion).
- **8 audit contradictions** all recorded; **6 extra contradiction entries** added beyond the audit's 8 (B07 retrace, C35 ×2, B16 day-3, A15, A18 — A15/A18 were pre-recorded in doc §7, now also in JSON). Total **14 entries across 12 patterns**.

## Not added (with reason)

| Pattern | Item | Reason |
|---|---|---|
| A06 Falling Three Methods | 3 mirror-inferred tidbits (primary-trend gate, tall shadows, volume clue) | **Page fetched 2026-11-29: it has NO "Three Trading Tidbits" section at all** (like B15 Concealing Baby Swallow). The B14 mirror does not hold. Recorded in `unadded_audit_items`. L2 stays `applies:false`. |
| C12 Rickshaw Man | Yearly-low tidbit (verified live: "yearly-low usually best", p.628) | **Deliberately not added per task rule 6** — C12 stays the one checklist-free pattern; coordinator to decide whether to promote (same precedent would apply). Recorded in `unadded_audit_items`. |
| S14 Three Inside Down | Yearly-HIGH tidbit (audit's B10 mirror) | **Mirror was wrong** — live page says yearly-LOW best (p.741), not yearly-high. No yearly-high tidbit exists for S14; the verified yearly-low + tall + retrace were added instead. |
| B02 Hammer | "Trade white bodied hammers" (p.353) | Already present as B02-S1; not re-added. |
| B11 / B12 / B17 / A07 / A17 | "Select tall candles" tidbits | Already in the old-test shape via LONG; not re-added as separate conditions (audit counted only the other items for these patterns). |

## Verification of the 5 mirror-inferred + 2 unverified-page omissions

All 7 were checked against thepatternsite.com before adding (browser search snippets + live page fetch where needed). **Result: 6 verified, 1 failed (A06, above).** The 2 "unverified-page" items were S14 (yearly-low, verified — mirror corrected) and S16 (Mat Hold, verified — single page covers the bullish form; no separate bearish page exists; day-2 close leg and post-completion reversal added as stated mirrors of the verified bullish-form guideline/tidbit). A10, A12, A21, C35 all verified on their own pages.

## L2 fixes (5/5)

Each Bulkowski page states verbatim "Volume gives performance clues". All five now `applies:true`, `testable:in_main`, factor, proxy `V[i] > median(V[i-20..i-1])`, `set_by=Bulkowski` — exactly as S10/S13/C03/C12/C17/C32 already had it. **B06, B14, B19, B20, A07.**

## Contradictions recorded (14 entries, 12 patterns)

Main WITH checklist unchanged in every case (no side favoured). Each entry has topic, side_a/side_b (source + wording), variant_test proposal, variant_test_feasible.

| Pattern | Topic | Variant test feasible? |
|---|---|---|
| A08 | Evening Doji Star: which breakout performs best (up vs down)? | **No** — main test already reports both directions; no variant needed |
| A15 | Advance Block: retrace in a downtrend, or reversal after an uptrend? | Yes |
| A18 | Stick Sandwich: retrace in an uptrend, or reversal after a downtrend? | Yes |
| B02 | Hammer confirmation: required or not? (Nison: no confirmation needed; common practice: confirm) | Yes — attribution fix only: L4 `set_by` changed Nison → "Common trading practice"; L4 stays separate |
| B06 | Three White Soldiers: reversal or continuation (retrace)? | Yes |
| B07 | Inverted Hammer near yearly low: reversal or continuation? | Yes |
| B07 | Inverted Hammer: retrace in an uptrend, or reversal after a downtrend? | Yes |
| B12 | Kicker: prior trend required or not? (Nison L1 gate vs Bulkowski "none required") | Yes |
| B13 | Tweezer Bottom: does candle size matter? (Nison "not part of definition" vs Bulkowski "select tall") | Yes |
| B16 | Mat Hold day 3: strictly descending closes, or any colour? | Yes |
| B19 | Three-Line Strike (bullish): which market regime? (Nison uptrend vs Bulkowski bear market) | Yes |
| B20 | Ladder Bottom 4th candle: long upper shadow or any upper shadow? | Yes |
| C35 | White Inverted Hammer near yearly low: reversal or continuation? | Yes |
| C35 | White Inverted Hammer: retrace in an uptrend, or reversal after a downtrend? | Yes |

## No-checklist patterns (rule 6)

**10 gained a checklist:** A04, A05, C11, C17, C18, C19, C20, C29, C30, C31 — each now `has_textbook_checklist=true` with a `checklist_summary` and new `with_specific` entries. C17 also gains `with_layers ["L2"]` (volume clue); the other nine gain layers `[]` (their tidbits are SPECIFIC-only).
**C12 Rickshaw Man stays checklist-free** (`has_textbook_checklist=false`) — its only testable tidbit is the yearly-low one recorded as unadded above; promoting it is a coordinator decision.

## Extras beyond the audit's 119 (49 extra single-item conditions)

The audit counted each multi-item bundle as 1 entry; splitting bundles and live-page verification surfaced the individual tidbits. By pattern (extra texts = new texts − audit entries producing texts):

- **A01 +2** (southern-doji shadow + yearly-high), **A02 +1** (tall), **A03 +1** (shadow), **A04 +2** (yearly-high + EMA50), **A16 +1** (tall), **A10 +1** (scallop), **A12 +1** (tall), **S14 +1** (retrace), **S16 +1** (post-completion dip)
- **B01 +1** (tall), **B03 +1** (tall), **B04 +1** (upper-bound leg), **B05 +1** (same-price rule), **B09 +1** (duration), **B10 +2** (tall + same-price), **B11 +1** (tall), **B14 +1** (middle-volume), **B16 +1** (post-completion dip), **B21 +2** (tall + not-a-doji)
- **C04 +1** (tall), **C08/C09/C10 +1 each** (tall), **C17 +1** (yearly-high), **C18 +1** (yearly-high), **C22 +2** (yearly-high + scallop — audit had marked C22 PASS), **C23/C24/C25/C26/C27/C28 +1 each** (tall or yearly split), **C31 +1** (upward-breakout reversal), **C32 +1** (recovery), **C35 +1** (not-a-doji), **C37/C38/C39 +1 each** (yearly split)

## Proxy conventions used for promotions (contract §1 precedents)

- Yearly-low: "Pattern low sits within the lowest third of the prior 365-day high-low range." Yearly-high mirrored.
- 50-bar trend: "C[i-1] >/< C[i-51] (50-bar trend up/down, L1 close-to-close form)".
- Retrace (primary-UP + local-DOWN): "C[i-1] > C[i-51] … while the 10-bar trend is down (L1 down leg)"; mirrored for primary-DOWN.
- 50-bar EMA: "C[i] < EMA50 of closes (50-bar exponential moving average)".
- L2 volume: "V[i] > median(V[i-20..i-1])".
- Tall pattern height: "max(H[range]) − min(L[range]) > median(R[i-20..i-1])"; single-candle tall: "R[i] > median(R[i-20..i-1])"; tall shadow: "U[i] > median upper shadow of prior 20 bars"; combined shadow: "U[i]+W[i] > median combined shadow of prior 20 bars".
- **Notation:** contract §1 uses W for lower shadow; the audit wrote D. This file uses W.
- **Strength:** yearly/tall/shadow/EMA/retrace/primary = factor ("perform best" / "tend to" / "select" wording, contract §3). Identification-guideline legs = gate (B04 upper bound, B14 primary-trend + days 2&4 black, B16 day-2 close, B07/B21/C35/S16 not-a-doji). B05/B10 "tops or bottoms can be same price but not both" = factor, "record, do not gate" (near-vacuous in crypto).
- **"Select tall candles" where already in shape via LONG:** the condition restates the LONG rule as a checklist factor with `already_in_old_test=true`.
- **Post-pattern items are `testable:separate` (not in WITH):** B08 body-colour × breakout split; B16 post-completion dip; B19 wait-3-days; C28 next-day lower close; C31 upward-breakout reversal; C32 uptrend/down-breakout/quick-recovery.
- **Genuinely untestable items stay `testable:untestable`:** scallops (A10, A11, C22); C29 gap confirmation; B20 "use candle color as entry signal" and A21 "support/resistance zones" are `untestable_conditions` strings, not SPECIFICs.
- **B17 tension flagged:** its yearly-high continuation tidbit was added as a main factor although the v1 coordinator brief says location doesn't apply to continuations — flagged in the condition notes; coordinator to confirm.
- **B21 retrace judgement:** B21's primary-trend tidbit was added to MAIN WITH (primary-UP + local-DOWN is compatible with L1 — the local DOWN is the L1 downtrend itself, same construction as B01/B03/B10/B11) and B21 is NOT in the task's rule-3 other-way list; B07's identical-shaped retrace went to contradiction per explicit rule 3.
- **C16 note:** only the retrace mirror promoted; no yearly-third mirror added (no separate Bulkowski Matching High page exists).
- **B05 NOT-both proxy corrected:** the audit's i-1/i-2 indices were wrong for the 2-candle pattern; proxy is "NOT (O[i]==O[i-1] AND C[i]==C[i-1])" (B10's i-2/i-1 indices were correct).
- **B09 duration proxy:** "20-bar high occurred within the last 10 bars: max(H[i-10..i-1]) == max(H[i-20..i-1])" (coordinator-defined).
- **A10 4–6-week duration proxy:** "C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20–30 bars ago)" (coordinator-defined).

## Checklist regeneration

`v2-conditions-checklist.json` was regenerated from the v2 contract by importing `specific_rule` + `OVERRIDES` from `v2-conditions/build_checklist.py`. Checklist S-codes were preserved (new SPECIFICs appended/split in place, no pre-existing code shifted). **27 pre-existing codes changed, all intended bundle promotions** (implementable false→true with a new proxy rule): C04-S4, C07-S2, C08-S3, C09-S2, C10-S2, C15-S3, C16-S2, C21-S3, C22-S2, C23-S2, C24-S2, C25-S2, C26-S3, C27-S3, C28-S2, C32-S3, C33-S2, C34-S2, C36-S3, C37-S2, C37-S3, C38-S2, C38-S3, C39-S3, C39-S4, C40-S3, C40-S4. **0 pre-existing codes missing.** The A01/A03 magnitude-leg special case was neutralised ONLY for new codes (pre-existing A01-S1/A03-S1 rules kept byte-for-byte).

## Retest-affected patterns (for the retest worker)

All **70 audit-flagged patterns** (62 OMISSION + 8 BOTH) have updated checklists, **plus C22** as a 71st changed pattern (extra promotion beyond audit; audit had marked it PASS). 69 patterns have changed condition lists (67 with new condition texts, plus A05 and C16 with in-place promotions only). A06 (unadded record only) and A18 (contradiction record only) changed without any condition-list change; C12's contract changed only by the unadded record. The full per-pattern detail is below.

## Per-pattern detail (added conditions, promotions, contradictions, unadded items)

### A01 Doji (standard) — checklist: True, layers ['L3'], specific 5
  + [A01-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Southern doji: doji that appear within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, p.260).
  + [A01-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i]+W[i] > median combined shadow of prior 20 bars
    Southern doji: shadows taller than the median outperform (Bulkowski, p.261).
  + [A01-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Southern doji: within a third of the yearly high tend to act as reversals (Bulkowski, p.262).
### A02 Gravestone Doji — checklist: True, layers ['L3'], specific 2
  + [A02-C5] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Gravestone doji candles that appear within a third of the yearly low perform best (Bulkowski trading tidbit).
  + [A02-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=R[i] > median(R[i-20..i-1])
    Gravestone doji candles taller than the median move about 50% farther after the breakout than shorter ones (Bulkowski trading tidbit).
### A03 Spinning Top — checklist: True, layers ['L3'], specific 4
  + [A03-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i]+W[i] > median combined shadow of prior 20 bars
    White spinning tops with shadows taller than the median outperform shorter ones (Bulkowski trading tidbit).
  + [A03-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Spinning tops within a third of the yearly low perform best (Bulkowski trading tidbit).
### A04 White Marubozu — checklist: True, layers [], specific 3
  + [A04-C5] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    White marubozu candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.547-549).
  + [A04-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    White marubozu patterns within a third of the yearly high act as continuations most often (Bulkowski trading tidbit, pp.547-549).
  + [A04-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    Breakouts below the 50-trading-day moving average tend to work best (Bulkowski trading tidbit, pp.547-549).
### A05 Black Marubozu — checklist: True, layers [], specific 1
  ~ PROMOTED [A05-C5] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Black marubozu candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.506-507).
### A06 Falling Three Methods — checklist: True, layers ['L1'], specific 2
  - NOT ADDED: Trade only when the primary trend is down (mirror of B14). — Page fetched 2026-11-29: it has NO 'Three Trading Tidbits' section at all (like B15 Concealing Baby Swallow). The B14 mirror does not hold. The identi
  - NOT ADDED: Tall shadows on the last candle outperform (mirror of B14). — Page fetched 2026-11-29: no tidbits section; the condition is not stated on the page.
  - NOT ADDED: 'Volume gives performance clues' (mirror of B14). — Page fetched 2026-11-29: no tidbits section and no volume statement on the page. L2 stays applies:false.
### A07 Morning Doji Star — checklist: True, layers ['L1', 'L2'], specific 3
  + [A07-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Morning doji star candles that appear within a third of the yearly high tend to act as reversals most often (Bulkowski, pp.594-595).
  ~ PROMOTED [A07-C2] L2 set_by=Bulkowski applies=True testable=in_main proxy=V[i] > median(V[i-20..i-1])
    Volume of the completion candle exceeds the median volume of the prior 20 bars.
### A08 Evening Doji Star — checklist: True, layers ['L1'], specific 3
  + [A08-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Evening doji stars within a third of the yearly low tend to act as reversals most often (Bulkowski, p.332).
  ! CONTRADICTION: Evening Doji Star: which breakout performs best? (feasible=False)
### A09 Upside Tasuki Gap — checklist: True, layers ['L1'], specific 3
  + [A09-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Upside Tasuki gap candles that appear within a third of the yearly low usually perform best (Bulkowski, p.890).
### A10 Downside Tasuki Gap — checklist: True, layers ['L1'], specific 5
  + [A10-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Downside Tasuki gap candles that appear within a third of the yearly low perform best (Bulkowski, p.301).
  + [A10-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)
    A 4 to 6 week downward move with a downside Tasuki gap is likely to see a reversal (Bulkowski, p.304).
  + [A10-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=untestable proxy=None
    Look for the downside Tasuki gap to form as part of an inverted and ascending scallop (Bulkowski, p.304).
### A11 Homing Pigeon — checklist: True, layers ['L1'], specific 4
  + [A11-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Homing pigeon candles that appear within a third of the yearly low perform best (Bulkowski trading tidbit, pp.421-422).
  + [A11-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-1] >= 2x median body of prior 20 bars (LONG; the tall mother candle)
    Select tall candles for the best performance (Bulkowski trading tidbit, pp.421-422).
  ~ PROMOTED [A11-C8] SPECIFIC set_by=Bulkowski applies=True testable=untestable proxy=None
    Reversals from homing pigeons occur on the right of an inverted and ascending scallop (Bulkowski trading tidbit, pp.422-423).
### A12 Two Crows — checklist: True, layers ['L1'], specific 5
  + [A12-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Two crows candles that appear within a third of the yearly low perform best (Bulkowski, p.856).
  + [A12-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, pp.856-857).
  + [A12-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    Trade the two crows in an upward retrace of the primary down trend (Bulkowski, p.858).
### A15 Advance Block — checklist: True, layers ['L1'], specific 3
  + [A15-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the advancing candles)
    Select tall candles for the best performance (Bulkowski trading tidbit, pp.101-103).
  ! CONTRADICTION: Advance Block: retrace in a downtrend, or reversal after an uptrend? (feasible=True)
### A16 Deliberation (Stalled) — checklist: True, layers ['L1'], specific 4
  + [A16-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Deliberation candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.195-198).
  + [A16-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the deliberation candles)
    Select tall candles for the best performance (Bulkowski trading tidbit, pp.195-198).
  + [A16-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Deliberations within a third of the yearly high act as continuations most often (Bulkowski trading tidbit, pp.195-198).
### A17 Bearish Separating Lines — checklist: True, layers ['L1'], specific 3
  + [A17-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish separating lines candles that appear within a third of the yearly low perform best (Bulkowski, p.644).
### A18 Stick Sandwich — checklist: True, layers ['L1'], specific 1
  ! CONTRADICTION: Stick Sandwich: retrace in an uptrend, or reversal after a downtrend? (feasible=True)
### A21 Bullish Doji Star — checklist: True, layers ['L1'], specific 4
  + [A21-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish doji star candles that appear within a third of the yearly low perform best (Bulkowski, p.279).
  + [A21-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-1] >= 2x median body of prior 20 bars (LONG; the tall black first candle)
    Select tall candles (Bulkowski, p.279).
### B01 Bullish Engulfing — checklist: True, layers ['L1', 'L2', 'L3'], specific 4
  + [B01-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish engulfing candles that appear within a third of the yearly low perform best (Bulkowski, p.320).
  + [B01-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising primary trend (Bulkowski, p.322).
### B02 Hammer — checklist: True, layers ['L1', 'L3'], specific 3
  + [B02-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Hammers that appear within a third of the yearly low perform best (Bulkowski, p.351).
  + [B02-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Hammers within a third of the yearly high frequently act as reversals (Bulkowski, p.353).
  ! CONTRADICTION: Hammer confirmation: required or not? (feasible=True)
### B03 Morning Star — checklist: True, layers ['L1', 'L3'], specific 4
  + [B03-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Morning stars that appear within a third of the yearly low perform best (Bulkowski, p.601).
  + [B03-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Look for the morning star to appear in a downward retrace of the primary uptrend (Bulkowski, p.603).
### B04 Piercing Line — checklist: True, layers ['L1', 'L2', 'L3'], specific 5
  + [B04-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Piercing patterns that appear within a third of the yearly low perform best (Bulkowski, p.619).
  + [B04-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)
    Avoid trading piercing patterns when the primary trend is downward (Bulkowski, pp.620-621).
  + [B04-C9] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=C[i] < O[i-1]
    Identification: the white candle must close BETWEEN the midpoint and the opening price of the black candle — a close above the black candle's open is an engulfing, not a piercing (Bulkowski, identification guidelines).
### B05 Bullish Harami — checklist: True, layers ['L1', 'L3'], specific 5
  + [B05-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish harami that appear within a third of the yearly low perform best (Bulkowski, p.385).
  + [B05-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Trade bullish harami as part of a downward reversal in an up trend (Bulkowski, pp.387-388).
  + [B05-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=NOT (O[i]==O[i-1] AND C[i]==C[i-1])
    Shape nuance: the tops or bottoms of the two bodies can be the same price, but not both (Bulkowski, identification guidelines).
### B06 Three White Soldiers — checklist: True, layers ['L1', 'L2', 'L3'], specific 3
  + [B06-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Three white soldiers within a third of the yearly high frequently act as reversals (Bulkowski, p.800).
  ~ PROMOTED [B06-C2] L2 set_by=Bulkowski applies=True testable=in_main proxy=V[i] > median(V[i-20..i-1])
    Volume of the completion candle exceeds the median volume of the prior 20 bars.
  ! CONTRADICTION: Three White Soldiers: reversal or continuation? (feasible=True)
### B07 Inverted Hammer — checklist: True, layers ['L1', 'L3'], specific 3
  + [B07-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Inverted hammer candles with tall shadows often perform well (Bulkowski, pp.359-360).
  + [B07-C7] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=B[i] > 0.10 x R[i]
    Identification: the second candle cannot be a doji (Bulkowski, identification guidelines).
  ! CONTRADICTION: Inverted Hammer near the yearly low: reversal or continuation? (feasible=True)
  ! CONTRADICTION: Inverted Hammer: retrace in an uptrend, or reversal after a decline? (feasible=True)
### B08 Dragonfly Doji — checklist: True, layers ['L2', 'L3'], specific 1
  + [B08-C5] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=None
    For those dragonfly doji in which the opening and closing prices are different, white bodies perform best after upward breakouts, and those with black bodies outperform after downward breakouts (Bulkowski, p.207).
### B09 Bullish Abandoned Baby — checklist: True, layers ['L1', 'L3'], specific 4
  + [B09-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Abandoned babies that appear within a third of the yearly low perform best after an upward breakout (Bulkowski, p.83; small-sample caveat — Bulkowski found few).
  + [B09-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-10..i-1]) == max(H[i-20..i-1]) (the 20-bar high occurred within the last 10 bars)
    Abandoned babies form at the end of short down trends (Bulkowski, pp.84-86) — a trend-DURATION qualifier on L1.
### B10 Three Inside Up — checklist: True, layers ['L1', 'L3'], specific 5
  + [B10-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Three inside up candles that appear within a third of the yearly low perform best (Bulkowski, p.750).
  + [B10-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Three inside up patterns within a third of the yearly high tend to act as reversals most often (Bulkowski, p.753).
  + [B10-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Trade the three inside up during a downward retracement of the primary uptrend (Bulkowski, p.752).
  + [B10-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])
    Shape nuance (Morris config): the tops or bottoms of the two bodies can be the same price, but not both (Bulkowski, identification guidelines).
### B11 Three Outside Up — checklist: True, layers ['L1', 'L2', 'L3'], specific 3
  + [B11-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Three outside up candles that appear within a third of the yearly low perform best (Bulkowski, p.785).
  + [B11-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    For the best performance, look for the pattern in a downward retracement of the upward price trend (Bulkowski, pp.786-787).
### B12 Bullish Kicker — checklist: True, layers ['L1', 'L2'], specific 3
  + [B12-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    Breakouts below the 50-trading day moving average result in the best performance (Bulkowski, p.457).
  ! CONTRADICTION: Kicker: prior trend required or not? (feasible=True)
### B13 Tweezer Bottom — checklist: True, layers ['L1', 'L3'], specific 3
  + [B13-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Tweezer bottoms that appear within a third of the yearly low perform best (Bulkowski, p.832).
  + [B13-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Tweezer bottoms within a third of the yearly high tend to act as reversals most often (Bulkowski, p.834).
  ! CONTRADICTION: Tweezer Bottom: does candle size matter? (feasible=True)
### B14 Rising Three Methods — checklist: True, layers ['L1', 'L2'], specific 7
  + [B14-C8] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)
    Trade this candle only when the primary trend is up (Bulkowski, p.638).
  + [B14-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Tall shadows on the last candle tend to outperform (Bulkowski, p.637).
  + [B14-C10] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=C[i-3]<O[i-3] AND C[i-1]<O[i-1] (days 2 and 4 black); day 3 any colour (no leg)
    Shape: Bulkowski's config has candles 2 and 4 black, day 3 any colour (Bulkowski, identification guidelines).
  + [B14-C11] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]
    Volume pattern: volume during the three middle candles is typically LOWER than the first candle's volume (Bulkowski, pp.637-638).
  ~ PROMOTED [B14-C2] L2 set_by=Bulkowski applies=True testable=in_main proxy=V[i] > median(V[i-20..i-1])
    Volume of the completion candle exceeds the median volume of the prior 20 bars.
### B16 Mat Hold (bullish) — checklist: True, layers ['L1'], specific 6
  + [B16-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])
    Mat hold candles taller than the median show price that moves farther than those shorter than the median (Bulkowski, p.556).
  + [B16-C9] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=C[i-3] > C[i-4]
    Identification: the second candle is a small black candle with a HIGHER close than day 1 (Bulkowski, identification guidelines).
  + [B16-C10] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=Measure C[i+1..i+3] dip after completion (separate test)
    After the mat hold completes, expect a price reversal — a short dip right after the 5th candle before the eventual upward breakout (Bulkowski, pp.554, 558).
  ! CONTRADICTION: Mat Hold day 3: strictly descending closes, or any colour? (feasible=True)
### B17 Bullish Separating Lines — checklist: True, layers ['L1'], specific 3
  + [B17-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Bullish separating lines within a third of the yearly high tend to act as continuations (Bulkowski, pp.656-657).
### B18 Bullish Belt Hold — checklist: True, layers ['L1', 'L3'], specific 4
  + [B18-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Belt holds that appear within a third of the yearly low perform best (Bulkowski, p.130).
  + [B18-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=R[i] > median(R[i-20..i-1])
    Belt hold candles taller than the median have post-breakout performance significantly better (Bulkowski, p.131).
  + [B18-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Tall upper shadows outperform (Bulkowski, p.131).
### B19 Three-Line Strike (bullish) — checklist: True, layers ['L1', 'L2'], specific 3
  + [B19-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=Hold 3 bars after a downward breakout before exiting (separate test)
    After a downward breakout from a bullish three-line strike in an uptrend, wait 3 days before selling (Bulkowski, p.770).
  ~ PROMOTED [B19-C2] L2 set_by=Bulkowski applies=True testable=in_main proxy=V[i] > median(V[i-20..i-1])
    Volume of the completion candle exceeds the median volume of the prior 20 bars.
  ! CONTRADICTION: Three-Line Strike (bullish): which market regime? (feasible=True)
### B20 Ladder Bottom — checklist: True, layers ['L1', 'L2', 'L3'], specific 4
  + [B20-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])
    Ladder bottom candles taller than the median show price that moves farther after the breakout (Bulkowski, pp.462-463).
  ~ PROMOTED [B20-C2] L2 set_by=Bulkowski applies=True testable=in_main proxy=V[i] > median(V[i-20..i-1])
    Volume of the completion candle exceeds the median volume of the prior 20 bars.
  ! CONTRADICTION: Ladder Bottom 4th candle: long upper shadow or any upper shadow? (feasible=True)
### B21 Meeting Lines — checklist: True, layers ['L1', 'L3'], specific 6
  + [B21-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Meeting lines that appear within a third of the yearly low perform best (Bulkowski, p.582).
  + [B21-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range AND C[i-1] > C[i-51] (bull-market regime, 50-bar trend up)
    Reversals occur most often within a third of the yearly high in a bull market (Bulkowski, p.585).
  + [B21-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Trade in the direction of the breakout when it agrees with the primary trend (Bulkowski, pp.583-584).
  + [B21-C10] SPECIFIC set_by=Nison strength=gate applies=True testable=in_main proxy=B[i] > 0.10 x R[i]
    Identification (Nison/therighttrader): the 2nd candle is a real body, not a doji.
### C04 Unique Three River Bottom — checklist: True, layers ['L1', 'L3'], specific 6
  + [C04-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Unique three-river bottom candles within a third of the yearly low act as continuations most often (Bulkowski, Encyclopedia of Candlestick Charts, p.867).
  + [C04-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-2] >= 2x median body of prior 20 bars (LONG; the tall black first candle)
    Select tall candles for the best performance (Bulkowski, p.864).
  + [C04-C10] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)
    Trade a downward breakout from the candle in a downward primary trend (Bulkowski, p.866).
### C07 On-Neck Pattern — checklist: True, layers ['L1'], specific 2
  + [C07-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    On-neck candles within a third of the yearly low perform best; on-neck continuations occur most often within a third of the yearly low (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).
### C08 In-Neck Pattern — checklist: True, layers ['L1'], specific 4
  + [C08-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    In-neck candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).
  + [C08-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)
    Trade in-neck candles in a falling price trend for best results (Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).
### C09 Bullish Harami Cross — checklist: True, layers ['L1', 'L3'], specific 3
  + [C09-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish harami cross candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.403-406).
  + [C09-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-1] >= 2x median body of prior 20 bars (LONG)
    Select tall candles for the best performance (Bulkowski, pp.403-406).
### C10 Bearish Harami Cross — checklist: True, layers ['L1', 'L3'], specific 3
  + [C10-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish harami cross candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.394-397).
  + [C10-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-1] >= 2x median body of prior 20 bars (LONG)
    Select tall candles for the best performance (Bulkowski, pp.394-397).
### C11 Long-Legged Doji — checklist: True, layers [], specific 3
  + [C11-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Long-legged doji candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts).
  + [C11-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i]+W[i] > median combined shadow of prior 20 bars
    Long-legged doji shadows taller than the median show price moving 50% farther after the breakout (Bulkowski, Encyclopedia of Candlestick Charts).
### C12 Rickshaw Man — checklist: False, layers [], specific 0
  - NOT ADDED: Rickshaw man candles within a third of the yearly low usually perform best (Bulkowski, pp.628-630). — Task rule 6: only C12 stays checklist-free (audit PASS verdict). The yearly-low tidbit is testable under the S1 proxy, but per the task rule C12 keeps
### C15 Matching Low — checklist: True, layers ['L1', 'L3'], specific 4
  + [C15-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Matching low candles that appear within a third of the yearly low perform best; matching lows within a third of the yearly low act as continuations most often (Bulkowski, pp.564-567).
  ~ PROMOTED [C15-C7] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Bulkowski trading tidbit: trade the matching low as part of a downward retracement in an upward price trend — the best setup is a retracement, not a p
### C16 Matching High — checklist: True, layers ['L1', 'L3'], specific 2
  ~ PROMOTED [C16-C6] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    Mirror of the Matching Low tidbit: best setup is an upward retracement in a downward primary trend (Bulkowski, Matching Low pp.564-567, mirrored).
### C17 Opening White Marubozu — checklist: True, layers ['L2'], specific 3
  + [C17-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Opening white marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.539-541).
  + [C17-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Opening white marubozu within a third of the yearly high frequently act as continuations (Bulkowski, Encyclopedia of Candlestick Charts, pp.539-541).
### C18 Closing White Marubozu — checklist: True, layers [], specific 4
  + [C18-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Closing white marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.523-525).
  + [C18-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=R[i] > median(R[i-20..i-1])
    Closing white marubozu candles taller than the median show price moving about 50% farther after the breakout (Bulkowski, pp.523-525).
  + [C18-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Closing white marubozu within a third of the yearly high tend to act as continuations (Bulkowski, pp.523-525).
### C19 Opening Black Marubozu — checklist: True, layers [], specific 3
  + [C19-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Opening black marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.531-534).
  + [C19-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    If price breaks out below the 50-trading-day exponential moving average from an opening black marubozu, price tends to outperform (Bulkowski, pp.531-534).
### C20 Closing Black Marubozu — checklist: True, layers [], specific 3
  + [C20-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Closing black marubozu candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.515-517).
  + [C20-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Closing black marubozu candles with tall upper shadows outperform (Bulkowski, pp.515-517).
### C21 Upside Gap Three Methods — checklist: True, layers ['L1'], specific 4
  + [C21-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Upside gap three methods candles within a third of the yearly low act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.873-876).
  + [C21-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-2] and B[i-1] >= 2x median body of prior 20 bars (LONG; the two tall white candles)
    Select tall candles for the best performance (Bulkowski, pp.873-876).
### C22 Downside Gap Three Methods — checklist: True, layers ['L1'], specific 3
  + [C22-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Downside gap three methods candles within a third of the yearly high act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.294-296).
  + [C22-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=untestable proxy=None
    Look for the downside gap three methods pattern near the end of an inverted and ascending scallop (Bulkowski, p.294).
### C23 Bullish Tri-Star — checklist: True, layers ['L1', 'L3'], specific 4
  + [C23-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Bullish tri-star candles within a third of the yearly high tend to act as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, pp.823-825).
  + [C23-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, pp.823-824).
  + [C23-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    For the best performance look for the bullish tri-star as part of a downward retracement in an upward price trend (Bulkowski, p.825).
### C24 Bearish Tri-Star — checklist: True, layers ['L1', 'L3'], specific 4
  + [C24-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish tri-star candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.814-816).
  + [C24-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, pp.814-816).
  + [C24-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    For best performance trade the bearish tri-star in an upward retrace of the primary downtrend (Bulkowski, pp.814-816).
### C25 Bullish Side-by-Side White Lines — checklist: True, layers ['L1'], specific 4
  + [C25-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish side-by-side white lines candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.688-690).
  + [C25-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, pp.688-690).
  + [C25-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Bullish side-by-side white lines within a third of the yearly high tend to act as continuations (Bulkowski, pp.688-690).
### C26 Bearish Side-by-Side White Lines — checklist: True, layers ['L1'], specific 5
  + [C26-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Bearish side-by-side white lines candles with tall upper shadows perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.679-682).
  + [C26-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, pp.679-682).
  + [C26-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish side-by-side white lines within a third of the yearly low tend to act as continuations most often (Bulkowski, pp.679-682).
### C27 Two Black Gapping Candles — checklist: True, layers ['L1'], specific 5
  + [C27-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Two black gapping candles that appear within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.848-850).
  + [C27-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])
    Select tall candles for the best performance (Bulkowski, p.848).
  + [C27-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)
    For the best performance, trade the two black gapping candles when the primary trend is downward (Bulkowski, p.850).
### C28 Bearish Meeting Lines — checklist: True, layers ['L1', 'L3'], specific 4
  + [C28-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish meeting lines candles that appear within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.573-576).
  + [C28-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range AND C[i-1] < C[i-51] (bear-market regime, 50-bar trend down)
    Bearish meeting lines in a bear market within a third of the yearly high act as continuations most often (Bulkowski, pp.573-576).
  + [C28-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=C[i+1] < C[i] (separate test)
    A lower close the day after the bearish meeting lines candle completes suggests a reversal 67% to 70% of the time (Bulkowski, p.575).
### C29 High-Wave Candle — checklist: True, layers [], specific 4
  + [C29-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    High-wave candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.412-414).
  + [C29-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    Breakouts below the 50-trading-day moving average tend to outperform (Bulkowski, pp.412-414).
  + [C29-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=untestable proxy=None
    High-wave candles confirmed by an opening gap tend to perform best (Bulkowski, pp.412-414).
### C30 Long White Line — checklist: True, layers [], specific 4
  + [C30-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Long white line candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.499-501).
  + [C30-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=R[i] > median(R[i-20..i-1])
    Long white line candles taller than the median show price moving almost twice as far after the breakout (Bulkowski, pp.499-501).
  + [C30-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    Breakouts below the 50-trading-day moving average tend to outperform (Bulkowski, pp.499-501).
### C31 Long Black Line — checklist: True, layers [], specific 3
  + [C31-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Long black line candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.490-493).
  + [C31-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=None
    Upward breakouts that reverse an existing downtrend tend to do well (Bulkowski, pp.490-493).
### C32 Three Identical Crows — checklist: True, layers ['L1', 'L2', 'L3'], specific 4
  + [C32-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i] < EMA50 of closes (50-bar exponential moving average)
    Breakouts below the 50-trading-day moving average lead to the best performance in most, but not all, market conditions and breakout directions (Bulkowski, p.433).
  + [C32-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=None
    In an uptrend leading to the identical three crows pattern, expect a downward breakout but a quick recovery (Bulkowski, p.432).
### C33 White Hammer — checklist: True, layers ['L1', 'L3'], specific 3
  + [C33-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Hammers within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.351-353).
  + [C33-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Hammers within a third of the yearly high frequently act as reversals (Bulkowski, pp.351-353).
### C34 Black Hammer — checklist: True, layers ['L1', 'L3'], specific 3
  + [C34-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Black hammers within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.351-353, as for the hammer generally).
  + [C34-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern high sits within the highest third of the prior 365-day high-low range.
    Black hammers within a third of the yearly high frequently act as reversals (Bulkowski, pp.351-353).
### C35 White Inverted Hammer — checklist: True, layers ['L1', 'L3'], specific 4
  + [C35-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=U[i] > median upper shadow of prior 20 bars
    Inverted hammer candles with tall shadows often perform well (Bulkowski, pp.359-360).
  + [C35-C8] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=B[i] > 0.10 x R[i]
    Identification: the second candle cannot be a doji (Bulkowski, identification guidelines).
  ! CONTRADICTION: White Inverted Hammer near the yearly low: reversal or continuation? (feasible=True)
  ! CONTRADICTION: White Inverted Hammer: retrace in an uptrend, or reversal after a decline? (feasible=True)
### C36 Black Shooting Star — checklist: True, layers ['L1', 'L3'], specific 4
  + [C36-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Black shooting star candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.663-665).
  + [C36-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    For best performance select black shooting stars as part of an upward retracement in a downward price trend (Bulkowski, pp.663-665).
### C37 Bullish Engulfing — Long — checklist: True, layers ['L1', 'L3'], specific 4
  + [C37-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bullish engulfing (long) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.320-321).
  + [C37-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i] >= 2x median body of prior 20 bars (LONG)
    Select tall candles for the best performance (Bulkowski, pp.320-321).
  ~ PROMOTED [C37-C6] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)
    Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in a rising (upward primary) trend for the b
### C38 Bearish Engulfing — Long — checklist: True, layers ['L1', 'L3'], specific 4
  + [C38-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Bearish engulfing (long) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, p.311).
  + [C38-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i] >= 2x median body of prior 20 bars (LONG)
    Select tall candles for the best performance (Bulkowski, p.311).
  ~ PROMOTED [C38-C6] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    Trade upward retracements in a downward price trend (Bulkowski, Encyclopedia of Candlestick Charts, p.313) — the mirror of the bullish engulfing prima
### C39 Piercing Line — Deep — checklist: True, layers ['L1', 'L3'], specific 5
  + [C39-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Piercing line (deep) candles within a third of the yearly low perform best (Bulkowski, Encyclopedia of Candlestick Charts, p.619).
  + [C39-C9] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i] >= 2x median body of prior 20 bars (LONG)
    Select tall candles for the best performance (Bulkowski, p.619).
  ~ PROMOTED [C39-C7] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)
    Avoid trading piercing patterns when the primary trend is downward (Bulkowski, Encyclopedia of Candlestick Charts, pp.620-621) — best as a retracement
### C40 Dark Cloud Cover — Deep — checklist: True, layers ['L1', 'L3'], specific 4
  + [C40-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Dark cloud cover (deep) candles within a third of the yearly low perform best; reversals occur most often within a third of the yearly low (Bulkowski, Encyclopedia of Candlestick Charts, pp.185-188).
  ~ PROMOTED [C40-C7] SPECIFIC set_by=Bulkowski applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    Best setup: the pattern appears as an upward retrace of a downward primary trend, then breaks out downward and rejoins the primary trend (Bulkowski, D
### S14 Three Inside Down — checklist: True, layers ['L1'], specific 4
  + [S14-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=Pattern low sits within the lowest third of the prior 365-day high-low range.
    Three inside down candles that appear within a third of the yearly low perform best (Bulkowski, p.741).
  + [S14-C7] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=B[i-2] >= 2x median body of prior 20 bars (LONG; the tall white first candle)
    Select tall candles for the best performance (Bulkowski, p.742).
  + [S14-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
    Look for the three inside down candlestick as an upward retracement in a downward price trend for the best performance (Bulkowski, p.743).
### S16 Bearish Mat Hold — checklist: True, layers ['L1'], specific 4
  + [S16-C6] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=in_main proxy=max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])
    Bearish mat hold candles taller than the median show price that moves farther than those shorter than the median (Bulkowski, p.556, bullish-form page).
  + [S16-C7] SPECIFIC set_by=Bulkowski strength=gate applies=True testable=in_main proxy=C[i-3] < C[i-4]
    Identification (mirror of the bullish form): the second candle is a small white candle with a LOWER close than day 1 (Bulkowski, identification guidelines, bullish form).
  + [S16-C8] SPECIFIC set_by=Bulkowski strength=factor applies=True testable=separate proxy=Measure C[i+1..i+3] bounce after completion (separate test)
    After the bearish mat hold completes, expect a price reversal — a short bounce right after the 5th candle before the eventual downward breakout (Bulkowski, pp.554, 558, bullish-form page, mirrored).
END
