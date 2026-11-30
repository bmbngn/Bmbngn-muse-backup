"""Reconciliation merge for book v2 conditions (Phase A).

Reads the four verified slices (b/s/a/c-patterns.json), adds a "strength"
tag to every condition, merges into one 100-pattern contract
(v2-conditions.json), and builds the retest checklist
(v2-conditions-checklist.json).

Strength rule (recorded in v2-conditions.md):
  "gate"   if the notes/source wording states the condition as
           required/necessary ("must", "requires", "only counts when",
           "confirmation required", "needs", or — for L1/L4 that apply —
           an identification-guideline trend / a confirmation definition).
  "factor" if it states it as increasing effectiveness or carrying more
           weight ("factor increasing effectiveness", "carries more
           weight", "performs best", "performance clue/tidbit",
           "stronger when", ...), or if the condition is absent / not
           stated in the textbook, or if the wording is genuinely
           ambiguous (never upgrade a factor to a gate).

Precedence: does-not-apply  >  disputed requirement  >  factor phrase
           >  L1/L4-applies gate  >  gate phrase  >  ambiguous fallback (factor).

Strength does NOT change WITH membership: WITH = shape + every condition
with applies=true and testable=in_main, whatever its strength. Strength
only labels; the closing chapter tests WITH-gates-only vs
WITH-full-checklist.

Checklist rules (v2-conditions-checklist.json):
  with_layers  = L1/L2/L3 with applies=true and testable=in_main
                 (L4 is separate, never in with_layers).
  with_specific = SPECIFIC conditions with applies=true, for patterns
                 with has_textbook_checklist=true only. Each entry has an
                 exact OHLCV rule (candles <= i) or implementable=false
                 with a reason. NO rule is improvised: a rule is written
                 only if (a) the slice gives a proxy, (b) the slice notes
                 give an explicit formula, or (c) the condition states an
                 exact comparison transcribable without a new threshold.
  confirmation_separate = true if an L4 condition applies, or a SPECIFIC
                 resolution condition is testable=separate.
  neut = direction == "none".
"""
import json, pathlib, re, collections

BASE = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files"
SRC = BASE / "v2-conditions"
OUT = BASE / "v2-conditions.json"
CHECK = BASE / "v2-conditions-checklist.json"

ORDER = ["b-patterns.json", "s-patterns.json", "a-patterns.json", "c-patterns.json"]

FACTOR_PHRASES = [
    "perform best", "performs best", "performance clue", "performance tidbit",
    "performance tip", "performance observation", "performance tidbits",
    "carries more weight", "carries more meaning", "more weight", "more meaning",
    "factor increasing", "increasing effectiveness", "more powerful",
    "more significant", "more bullish", "more bearish", "stronger when",
    "stronger than", "graded strength", "grading", "warning sign", "warning",
    "tends to", "tend to", "most often", "outperform", "best performance",
    "select tall", "volume gives performance clues", "not a gating",
    "not gating", "not a gate", "trading tidbit", "tidbit",
    "performance tips, not", "performance tidbit, not",
]
GATE_PHRASES = [
    "require", "must", "needs", "confirmation required", "only counts",
    "only worth", "necessary", "is itself the confirmation", "is the confirmation",
    "confirmation is", "must be",
]
# Only these two phrases mark a requirement as DISPUTED when the condition
# still applies under the other source's reading (e.g. S13, A02-style split).
DISPUTED_PHRASES = ["none required", "no trend required"]


def classify(cond):
    """Return (strength, reason_category)."""
    notes = (cond.get("notes") or "").lower()
    condtext = (cond.get("condition") or "").lower()
    text = notes + " " + condtext
    # A condition that does not apply is never a gate in the checklist:
    # its textbook status is "no condition found" / "not a gate" / "not applied".
    if not cond["applies"]:
        return "factor", "does-not-apply (no textbook gate for this pattern)"
    if any(p in notes for p in DISPUTED_PHRASES):
        return "factor", "disputed requirement (sources disagree; never upgrade)"
    if any(p in text for p in FACTOR_PHRASES):
        return "factor", "factor-phrase-in-source-wording"
    if cond["layer"] in ("L1", "L4"):
        return "gate", "applies: identification-guideline/confirmation requirement"
    if any(p in text for p in GATE_PHRASES):
        return "gate", "gate-phrase-in-source-wording"
    return "factor", "ambiguous-fallback (never upgrade a factor to a gate)"


def main():
    patterns = []
    for fname in ORDER:
        data = json.load(open(SRC / fname))
        patterns.extend(data["patterns"])

    stats = collections.Counter()
    reason_stats = collections.Counter()
    for p in patterns:
        for c in p["conditions"]:
            s, why = classify(c)
            c["strength"] = s
            stats[(p["id"][:1], s)] += 1
            stats[("ALL", s)] += 1
            reason_stats[(s, why)] += 1
            if not c["applies"]:
                stats[("not-applies", s)] += 1

    merged = {"patterns": patterns}
    json.dump(merged, open(OUT, "w"), indent=2, ensure_ascii=False)

    # ---- validation ----
    expected = [f"B{i:02d}" for i in range(1, 22)] + [f"S{i:02d}" for i in range(1, 18)] \
        + [f"A{i:02d}" for i in range(1, 23)] + [f"C{i:02d}" for i in range(1, 41)]
    ids = [p["id"] for p in patterns]
    assert ids == expected, f"ID order mismatch: {[x for x, y in zip(ids, expected) if x != y][:5]}"
    req_pat = ["id", "name", "class", "direction", "description", "description_source",
               "conditions", "untestable_conditions", "old_test_met",
               "has_textbook_checklist", "checklist_summary"]
    req_cond = ["layer", "set_by", "applies", "testable", "proxy",
                "already_in_old_test", "notes", "strength"]
    for p in patterns:
        for f in req_pat:
            assert f in p, f"{p['id']} missing {f}"
        assert p["conditions"], f"{p['id']} no conditions"
        for c in p["conditions"]:
            for f in req_cond:
                assert f in c, f"{p['id']} condition missing {f}"
            assert c["layer"] in ("L1", "L2", "L3", "L4", "SPECIFIC")
            assert c["testable"] in ("in_main", "separate", "untestable")
            assert c["strength"] in ("gate", "factor")
    print("VALIDATION OK: 100 patterns, IDs in order B01-B21 S01-S17 A01-A22 C01-C40, no gaps/duplicates")
    print("  required pattern fields present for all 100; required condition fields (+strength) present for all",
          sum(len(p["conditions"]) for p in patterns), "conditions")
    for g in ["B", "S", "A", "C", "ALL"]:
        print(f"  group {g}: gates={stats[(g,'gate')]} factors={stats[(g,'factor')]}")
    print("  strength reasons:", dict(reason_stats))
    json.dump({"stats": {f"{k[0]}:{k[1]}": v for k, v in sorted(stats.items())},
               "reasons": {f"{k[0]}:{k[1]}": v for k, v in sorted(reason_stats.items())}},
              open("/tmp/merge_stats.json", "w"), indent=2)
    return patterns


if __name__ == "__main__":
    main()
