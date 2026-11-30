"""Build v2-conditions-checklist.json from the merged contract.

Rules (see v2-conditions.md):
- with_layers: L1/L2/L3 with applies=true and testable=in_main. L4 is
  separate, never in with_layers.
- with_specific: SPECIFIC conditions with applies=true, only for patterns
  with has_textbook_checklist=true. No-checklist patterns get [] / [].
- A SPECIFIC entry gets implementable=true ONLY if an exact OHLCV rule
  (price/volume, candles <= i) can be written without inventing a
  threshold: (a) the slice gives a proxy formula, (b) the slice notes give
  an explicit formula, or (c) the condition states an exact comparison
  transcribable as-is. Otherwise implementable=false with a reason.
  Open legs that require O[k] strictly above/below the prior close are
  impossible in 24/7 crypto (open == prior close) -> false. Open legs
  that are vacuous (always true in crypto) do not block the binding leg.
- confirmation_separate: true if an L4 condition applies, or a SPECIFIC
  resolution condition is testable=separate.
- neut: direction == "none".
"""
import json, pathlib, re

BASE = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files"
MERGED = json.load(open(BASE / "v2-conditions.json"))
OUT = BASE / "v2-conditions-checklist.json"

# --- whitelist transcriptions: exact comparison stated in the condition ---
# (role-based: "first candle" = the pattern's first candle, completion = i)
TRANSCRIBE = [
    ("closes above the first candle's open", "C[i] > O[first candle]"),
    ("close above the first candle's open", "C[i] > O[first candle]"),
    ("closes below the first candle's open", "C[i] < O[first candle]"),
    ("close below the first candle's open", "C[i] < O[first candle]"),
    ("closes above the second candle's close", "C[i] > C[second candle]"),
    ("closes below the second candle's close", "C[i] < C[second candle]"),
    ("closes higher than the engulfing candle's close", "C[i] > C[i-1]"),
    ("third candle closes higher", "C[i] > C[i-1]"),
    ("second candle is a doji", "body(i) <= 0.10x range(i) (DOJI as defined in the shape contract)"),
    ("preceding tall black candle", "Candle i-1 is LONG (body >= 2x median body of prior 20 bars) and bearish (C[i-1] < O[i-1])"),
    ("first candle is a tall white candle", "Candle i-1 is LONG (body >= 2x median body of prior 20 bars) and bullish (C[i-1] > O[i-1])"),
    ("second is a tall black candle", "Candle i is LONG (body >= 2x median body of prior 20 bars) and bearish (C[i] < O[i])"),
    ("long second candle", "B[i] >= 2x median body of prior 20 bars (LONG as defined in the shape contract)"),
    ("second candle long", "B[i] >= 2x median body of prior 20 bars (LONG as defined in the shape contract)"),
    ("lower high", "H[i] < H[i-1]"),
]
# NOTE: "white body"/"black body" and "above/below the midpoint" were REMOVED
# from this whitelist: they misfired on counterfactual and colour-mention
# clauses (A22-S2, C04-S3, C06-S1/S2, C40-S1). Those entries are handled by
# explicit overrides below instead.

# Manual overrides applied after the heuristics (code -> (rule, implementable, reason)).
# Each was reviewed against the slice entry it corrects: the heuristics
# mis-extracted note fragments, matched a counterfactual clause, or missed a
# direct transcription. No threshold in any override is invented: every
# number comes from the slice (a stated proxy, a quoted old-test formula, or
# a percentage stated in the condition itself, e.g. 75%).
_OVERRIDES = {
    # --- B group ---
    "B01-S2": ("body(i) completely covers the real bodies of both i-1 and i-2 "
               "(min/max of body(i) outside min/max of each prior body)", True, None),
    "B02-S1": ("C[i] > O[i] (white body is the stronger form; the long-shadow / small-body "
               "grading is already in the shape thresholds)", True, None),
    "B03-S2": ("C[i] > midpoint of first candle's body", True, None),
    "B03-S2": ("C[i] > midpoint of first candle's body", True, None),
    "B05-S1": (None, False, "States a non-restriction (either colour counts); it removes a filter "
               "rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape."),
    "B06-S1": ("B[i] >= B[i-1] (third body does not shrink vs the second; the named warning sign). "
               "No tolerance is stated for 'similar in size', so that phrasing is not separately tested.", True, None),
    "B09-S2": ("LONG(i) and bullish, C[i] > O[i-2]", True, None),
    "B10-S1": ("C[i] > O[i-2] (old test; Bulkowski's alternative reading is C[i] > C[i-1] — see discrepancies)", True, None),
    "B11-S1": ("C[i] > C[i-1]", True, None),
    "B12-S1": (None, False, "No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg "
               "is a gap leg, impossible in 24/7 crypto."),
    "B14-S1": ("H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k (wholly inside the first candle's high-low range)", True, None),
    "B14-S2": ("C[i] > C[i-4] (close above the first candle's close, Nison; the old test's stricter "
               "C[i] > H[i-4] already implies it)", True, None),
    "B15-S3": ("O[i] >= H[i-1] and C[i] <= L[i-1] (fourth candle engulfs the third candle including its shadows)", True, None),
    "B16-S2": ("min(O[k],C[k]) >= midpoint of first candle's body for each middle (reaction) candle k", True, None),
    "B17-S1": ("O[i] = L[i] (second candle opens on its low, i.e. a bullish belt hold) and "
               "B[i] >= 2x median body of prior 20 bars (LONG)", True, None),
    "B19-S1": (None, False, "Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], "
               "impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test."),
    # --- S group: 50-bar retracement proxy, operationalised in the L1 close-to-close form ---
    "S01-S3": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S07-S2": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S08-S3": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S10-S2": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S15-S2": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S17-S2": ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)", True, None),
    "S02-S2": ("C[i] < EMA50 of closes (50-bar exponential moving average)", True, None),
    "S14-S1": ("C[i] < O[i-2]", True, None),
    # --- A group ---
    "A06-S1": ("H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k; C[i] < C[i-4] (Bulkowski; "
               "the old test's stricter C[i] < L[i-4] already implies it)", True, None),
    "A07-S2": ("C[i] > midpoint of first candle's body", True, None),
    "A08-S2": ("C[i] < midpoint of first candle's body", True, None),
    "A09-S2": ("O[i-2] < C[i] < C[i-1] (body terms, already in old test; textbook states it in shadow/gap terms)", True, None),
    "A10-S2": ("C[i-1] < C[i] < O[i-2] (body terms, already in old test; textbook states it in shadow/gap terms)", True, None),
    "A11-S1": ("LONG(i-1) bearish; body(i) inside body(i-1) with B(i) <= 0.5x B(i-1)", True, None),
    "A12-S2": ("C[i] < C[i-1] and C[i] > O[i-2] (already in old test; the open-inside-second-body leg is vacuous in crypto)", True, None),
    "A13-S1": ("Closes of the middle candles lie within 0.3x the first candle's range of each other "
               "(already in the old test; the textbook adds no fixed middle-candle count)", True, None),
    "A14-S1": ("Closes of the middle candles lie within 0.3x the first candle's range of each other "
               "(already in the old test; the textbook adds no fixed middle-candle count)", True, None),
    "A15-S2": ("Bodies strictly decreasing (B[i] < B[i-1] < B[i-2]) OR upper shadows lengthening "
               "(U[i] > U[i-1] > U[i-2]); the old test required both", True, None),
    "A16-S1": (None, False, "Bundles exact legs (each candle closes higher than the previous) with 'opens near "
               "the second day's close', for which no threshold is stated; no single exact rule covers the whole condition."),
    "A17-S2": ("B[i-1] LONG and C[i-1] > O[i-1]; B[i] LONG and C[i] < O[i]", True, None),
    "A18-S1": ("Bearish, bullish, bearish with |C[i]-C[i-2]| <= 0.1x B[i-2]", True, None),
    "A22-S2": ("C[i-1] < C[i] < midpoint of first candle's body", True, None),
    # --- C group ---
    "C01-S3": ("C[i-2] < C[i-3] (day 3, any colour, lower close) and C[i-1] < O[i-1] with C[i-1] < C[i-2] "
               "(day 4 black, lower close) — Bulkowski's guideline, which the contract's day-3/day-4 colours differ from", True, None),
    "C02-S2": ("C[i-2] > O[i-2] with C[i-2] > C[i-3] and C[i-1] > O[i-1] with C[i-1] > C[i-2] "
               "(days 3 and 4 both white with higher closes) — Bulkowski's example, which the contract's day-4 colour differs from", True, None),
    "C04-S1": ("Body(i-1) inside body(i-2) and L[i-1] < L[i-2] (second candle's body rests inside the first body, "
               "its lower shadow below the first day's low)", True, None),
    "C04-S2": (None, False, "Direct contradiction with the contracted shape (contract requires C[i] > C[i-1]; "
               "Bulkowski/Nison require the third candle to stay BELOW the second close); cannot be applied as a WITH rule — recorded as a discrepancy for the chapter."),
    "C04-S3": ("L[i] >= L[i-1] (third candle's low stays above the low of candle 2; the new bottom is not retested)", True, None),
    "C05-S2": ("O[i] = H[i] and C[i] = L[i] (small black marubozu: open is the high, close is the low) with "
               "H[i] <= H[i-1] and L[i] >= L[i-1] (inside the second day's range)", True, None),
    "C06-S1": (None, False, "No threshold stated for 'long upper shadow' / 'little or no lower shadow'; no rule invented."),
    "C06-S2": (None, False, "No threshold stated for 'almost no shadows'; no rule invented."),
    "C09-S1": ("H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range, shadows included — "
               "Bulkowski's test; the contract uses body-inside-body instead, see discrepancies)", True, None),
    "C10-S1": ("H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range, shadows included — "
               "Bulkowski's test; the contract uses body-inside-body instead, see discrepancies)", True, None),
    "C15-S1": ("B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body' as translated in S01/S03/S06)", True, None),
    "C15-S2": (None, False, "Equal-close leg already in the shape; the new content is a non-restriction (the low need not match) — no new OHLCV rule."),
    "C16-S1": ("B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body') — the close-match leg is already in the shape", True, None),
    "C21-S2": ("O[i] > L[i-1] and L[i] < H[i-2] (Bulkowski's shadow fill test; the contract uses the stricter body test instead, see discrepancies)", True, None),
    "C23-S1": ("max(O[i-1],C[i-1]) < min(O[i-2],C[i-2]) and max(O[i-1],C[i-1]) < min(O[i],C[i]) "
               "(middle doji's body below the other two bodies)", True, None),
    "C24-S1": ("min(O[i-1],C[i-1]) > max(O[i-2],C[i-2]) and min(O[i-1],C[i-1]) > max(O[i],C[i]) "
               "(middle doji's body above the other two bodies)", True, None),
    "C26-S1": ("C[i-1] < C[i-2] and C[i] < C[i-2] (both white candles' closes remain below the black candle's body)", True, None),
    "C32-S1": ("U[k] = 0 (no upper shadow) with B[k] LONG and bearish for k = i-2, i-1, i (three opening black marubozu)", True, None),
    "C33-S1": ("C[i] > O[i]", True, None),
    "C34-S1": ("C[i] < O[i]", True, None),
    "C35-S2": ("C[i] > O[i]", True, None),
    "C36-S2": ("C[i] < O[i]", True, None),
    "C37-S1": (None, False, "Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule."),
    "C38-S1": (None, False, "Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule."),
    "C39-S1": ("C[i] >= C[first candle] + 0.75*B[first candle] (white candle closes at least 75% up the black body; "
               "the contract's deep variant — Bulkowski requires only above the midpoint)", True, None),
    "C40-S1": ("C[i] <= C[first candle] - 0.75*B[first candle] (black candle closes at least 75% down the white body; "
               "the contract's deep variant — Bulkowski requires only below the midpoint)", True, None),
}
OVERRIDES = _OVERRIDES


def extract_formula_from_notes(notes):
    """Pull explicit OHLCV formulas out of the notes text, if any."""
    if not notes:
        return None
    # sentences containing a price/body symbol with a comparison
    sents = re.split(r"(?<=[.)])\s+", notes)
    hits = []
    for s in sents:
        if re.search(r"(C\[|O\[|B\(|L\(|H\(|U\(|W\(|midpoint|EMA)", s) and re.search(r"(>=|<=|>|<|=)", s):
            # drop sentences that merely say a leg was NOT in the old test
            if "was not in the old test" in s.lower() or "not in old test" in s.lower():
                continue
            hits.append(s.strip().strip("()"))
    if hits:
        return "; ".join(hits)
    return None


def untestable_reason(cond, notes):
    t = ((cond or "") + " " + (notes or "")).lower()
    if "structurally impossible" in t or "gap" in t:
        return "Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented."
    if "yearly" in t:
        return "No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate."
    if "scallop" in t or "chart-pattern" in t:
        return "Chart-pattern context, not definable from OHLCV alone."
    if "no numeric threshold" in t or "no threshold stated" in t or "qualitative" in t:
        return "No numeric threshold stated in sources checked; no rule invented."
    if "vacuous" in t:
        return "Vacuous in 24/7 crypto (open == prior close); no binding content as stated."
    return "Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated."


def specific_rule(p, cond):
    """Return (rule_or_None, implementable, reason_or_None)."""
    notes = cond.get("notes") or ""
    text = cond.get("condition") or ""
    low = (text + " " + notes).lower()

    if cond["testable"] == "separate":
        return None, False, "Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i."
    if cond["testable"] == "untestable":
        # A19/A20 carry an adapted proxy, but the SPECIFIC condition itself
        # is the strict gap: already in the shape, not a new WITH rule.
        if p["id"] in ("A19", "A20"):
            return None, False, "Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule."
        return None, False, untestable_reason(text, notes)
    # in_main from here
    if "opens above" in low or "opens below" in low or "opens at or above" in low \
            or "opens at or below" in low or "gap-up open" in low or "gap-down open" in low:
        return None, False, "Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close)."
    proxy = cond.get("proxy")
    if proxy:
        if p["id"] in ("A01", "A03"):
            return ("|C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move| (either direction; "
                    "the L1 magnitude leg without the direction leg)"), True, None
        return proxy, True, None
    formula = extract_formula_from_notes(notes)
    if formula:
        return formula, True, None
    # whitelist transcriptions, only for single-comparison conditions
    for phrase, rule in TRANSCRIBE:
        if rule and phrase in low:
            # skip bundled gradings that also carry unquantified comparisons
            if ("more significant" in low or "more bullish" in low or "stronger" in low) and "doji" not in phrase:
                continue
            return rule, True, None
    if "no binary threshold" in low or "graded strength" in low or "no threshold stated" in low:
        return None, False, "No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented."
    if "not part of the definition" in low:
        return None, False, "States what is NOT part of the definition; no positive OHLCV rule to apply."
    if "opens inside" in low or "opens within the body" in low:
        return None, False, "Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition."
    return None, False, "No exact OHLCV rule stated in sources checked; no rule invented."


def main():
    out = []
    n_impl = n_not = 0
    for p in MERGED["patterns"]:
        has = p["has_textbook_checklist"]
        if has:
            layers = [c["layer"] for c in p["conditions"]
                      if c["layer"] in ("L1", "L2", "L3") and c["applies"] and c["testable"] == "in_main"]
            spec_entries = [c for c in p["conditions"] if c["layer"] == "SPECIFIC" and c["applies"]]
        else:
            layers, spec_entries = [], []
        with_specific = []
        for n, c in enumerate(spec_entries, start=1):
            code = f"{p['id']}-S{n}"
            rule, impl, reason = specific_rule(p, c)
            if code in OVERRIDES:
                rule, impl, reason = OVERRIDES[code]
            with_specific.append({"code": code, "rule": rule if impl else None,
                                  "implementable": impl,
                                  "reason_if_not": None if impl else reason})
            if impl:
                n_impl += 1
            else:
                n_not += 1
        conf_sep = any(c["layer"] == "L4" and c["applies"] for c in p["conditions"]) or \
            any(c["layer"] == "SPECIFIC" and c["applies"] and c["testable"] == "separate" for c in p["conditions"])
        out.append({"id": p["id"], "name": p["name"], "class": p["class"],
                    "direction": p["direction"], "neut": p["direction"] == "none",
                    "has_textbook_checklist": has, "with_layers": layers,
                    "with_specific": with_specific, "confirmation_separate": conf_sep})
    json.dump(out, open(OUT, "w"), indent=2, ensure_ascii=False)
    print(f"checklist written: {len(out)} patterns; with_specific implementable={n_impl} not-implementable={n_not}")
    # sanity: no-checklist patterns must have empty layers/specific
    for e in out:
        if not e["has_textbook_checklist"]:
            assert e["with_layers"] == [] and e["with_specific"] == [], e["id"]
    print("no-checklist patterns (11) all have with_layers=[] and with_specific=[]: OK")


if __name__ == "__main__":
    main()
