"""Apply the multi-source audit (2026-11-29) to the v2 conditions contract.

Produces contract v2 from v1 (backed up as v2-conditions-v1.json /
v2-conditions-checklist-v1.json before this script runs).

Rules applied (parent task 2026-11-29):
 1. Mirror-inferred (5) + unverified-page (2) omissions verified against
    thepatternsite.com before adding. A06 FAILS verification (page has no
    tidbits section) -> NOT added, recorded in unadded_audit_items.
 2. Recorded-not-applied (52) promoted with contract S1 precedents
    (yearly-third, 50-bar trend, 50-bar EMA). Bundles split into single
    conditions; every sub-item preserved (in_main / separate / untestable).
 3. Retrace tidbits pointing the other way (A15, A18, B19, B06, B07, + C35
    as the B07 analogue) go to the contradictions array, NOT main WITH.
 4. Five wrong L2 notes fixed (B06, B14, B19, B20, A07).
 5. Contradictions (audit 8 + A15/A18 + B07-retrace + C35 x2 + B16 day-3)
    recorded with both sides + variant-test proposal.
 6. No-checklist patterns: 10 of 11 gain a checklist; only C12 stays.
 7. conditions_by_setter per pattern; stable ids PID-C<n> on every condition.
 8. Checklist regenerated from the updated contract (same builder rules).
 9. No existing condition dropped; no existing proxy/strength changed
    except the 5 L2 fixes (+ B02 L4 attribution fix per the audit).
"""
import copy
import json
import pathlib
import sys

BASE = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files"
sys.path.insert(0, str(BASE / "v2-conditions"))
from build_checklist import specific_rule, OVERRIDES  # noqa: E402

contract = json.load(open(BASE / "v2-conditions.json"))
old_checklist = json.load(open(BASE / "v2-conditions-checklist.json"))
pats = {p["id"]: p for p in contract["patterns"]}
assert len(contract["patterns"]) == 100
assert sum(len(p["conditions"]) for p in contract["patterns"]) == 612, "v1 must have 612 conditions"

# ---- proxy constants (contract S1 precedents) ----
YL = "Pattern low sits within the lowest third of the prior 365-day high-low range."
YH = "Pattern high sits within the highest third of the prior 365-day high-low range."
EMA50_BELOW = "C[i] < EMA50 of closes (50-bar exponential moving average)"
RET_UP = ("C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while "
          "the 10-bar trend is down (L1 down leg)")
RET_DOWN = ("C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while "
            "the 10-bar trend is up (L1 up leg)")
PRIM_UP = "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)"
PRIM_DOWN = "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)"
VOL = "V[i] > median(V[i-20..i-1])"
BULK = "Bulkowski, Encyclopedia of Candlestick Charts (2008), via thepatternsite.com"


def C(layer, condition, set_by, applies, testable, proxy, notes, strength,
      already=False):
    return {"layer": layer, "condition": condition, "set_by": set_by,
            "applies": applies, "testable": testable, "proxy": proxy,
            "already_in_old_test": already, "notes": notes,
            "strength": strength}


def cond_by_layer(p, layer):
    for c in p["conditions"]:
        if c["layer"] == layer:
            return c
    raise KeyError(layer)


# =====================================================================
# 4. L2 FIXES (5) - page states verbatim "Volume gives performance clues"
# =====================================================================
L2_FIXES = {
    "B06": ("ThreeWhiteSoldiers.html", "pp.798-799"),
    "B14": ("Rising3Methods.html", "pp.637-638"),
    "B19": ("ThreeLineStrikeBull.html", "p.769"),
    "B20": ("LadderBottom.html", "p.464"),
    "A07": ("MorningDojiStar.html", "p.593"),
}
for pid, (page, pages) in L2_FIXES.items():
    l2 = cond_by_layer(pats[pid], "L2")
    assert l2["applies"] is False, pid
    l2["applies"] = True
    l2["testable"] = "in_main"
    l2["proxy"] = VOL
    l2["set_by"] = "Bulkowski"
    l2["strength"] = "factor"
    extra = ""
    if pid == "B14":
        extra = (" NOTE: the book's volume pattern for this pattern runs the other "
                 "way — volume during the three middle candles is typically LOWER "
                 "than the first candle; that is recorded as a separate SPECIFIC "
                 "factor (middle-candle volume below first-candle volume).")
    l2["notes"] = (
        "CORRECTED v2 (multi-source audit): Bulkowski's page states verbatim "
        f"'Volume gives performance clues' ({pages}, {BULK} /{page}). The v1 note "
        "('no textbook condition found stating a volume requirement') was factually "
        "wrong; the identical wording is L2 applies:true in S10/S13/C03/C12/C17/C32. "
        "L2 is a factor, never a gate (contract S3); the coordinator proxy "
        "V[i] > median(V[i-20..i-1]) is used, as in S10/S13." + extra)

# =====================================================================
# 5 (part). B02 L4 ATTRIBUTION FIX - Nison says a hammer needs NO confirmation
# =====================================================================
b02l4 = cond_by_layer(pats["B02"], "L4")
b02l4["set_by"] = "Common trading practice"
b02l4["notes"] = (
    "ATTRIBUTION CORRECTED v2 (multi-source audit): Nison states a hammer does NOT "
    "need confirmation ('A hanging man needs to be confirmed, while a hammer does "
    "not need it' — Nison, Japanese Candlestick Charting Techniques, via Nison "
    "flashcards, Brainscape; Scribd excerpt). The confirmation rule (wait for the "
    "next candle to close above the hammer high) is common trading practice "
    "(altfins.com, candlesticks.pro, capital.com, TMGM) — NOT verified as Bigalow; "
    "do not cite Bigalow for it. L4 stays a separate test; the chapter must show "
    "both sides (see contradictions array). Original v1 note: Nison/Bulkowski "
    "summaries: wait for follow-through — a close above the second candle's high, "
    "or a third up close (which is Three Outside Up, B11).")

# =====================================================================
# Helpers for the split/promote tables
# =====================================================================
def yearly_low(text, pages, extra_note=""):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", YL,
             f"Bulkowski trading tidbit ({pages}); promoted v2 from recorded-not-applied "
             "untestable SPECIFIC under John's 2026-11-29 combining rule, using the "
             "contract S1 yearly-third proxy (S-worker precedent). Strength factor: "
             "'perform best' wording (contract S3)." + extra_note, "factor")


def yearly_high(text, pages, proxy=YH, extra_note=""):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", proxy,
             f"Bulkowski trading tidbit ({pages}); promoted v2 from recorded-not-applied "
             "untestable SPECIFIC under John's 2026-11-29 combining rule, using the "
             "contract S1 yearly-third proxy (S-worker precedent). Strength factor: "
             "'tend to / most often' wording (contract S3)." + extra_note, "factor")


def tall_pattern(text, pages, candle_range, extra_note=""):
    proxy = (f"max(H[{candle_range}]) - min(L[{candle_range}]) > "
             "median(R[i-20..i-1])")
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", proxy,
             f"Bulkowski trading tidbit ({pages}); promoted v2 under John's 2026-11-29 "
             "combining rule. Proxy: pattern height (range over the pattern bars) above "
             "the median 20-bar range — the taller-than-median proxy used for A02/B16/B18. "
             "Strength factor: 'select tall' wording (contract S3)." + extra_note, "factor")


def tall_single(text, pages, extra_note=""):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main",
             "R[i] > median(R[i-20..i-1])",
             f"Bulkowski trading tidbit ({pages}); promoted v2 under John's 2026-11-29 "
             "combining rule. Proxy: completion-candle range above the median 20-bar "
             "range (single-candle form of the taller-than-median proxy). Strength factor."
             + extra_note, "factor")


def tall_long(text, pages, proxy, extra_note=""):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", proxy,
             f"Bulkowski trading tidbit ({pages}); promoted v2 under John's 2026-11-29 "
             "combining rule. 'Select tall candles' is already in the old-test shape via "
             "LONG, so this condition restates the shape rule as a checklist factor rather "
             "than adding a new filter." + extra_note, "factor", already=True)


def retrace(text, pages, proxy, extra_note=""):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", proxy,
             f"Bulkowski trading tidbit ({pages}); promoted v2 from recorded-not-applied "
             "untestable SPECIFIC under John's 2026-11-29 combining rule, using the 50-bar "
             "primary-trend proxy (S07/S08 precedent). Strength factor: selection wording, "
             "not a requirement (contract S3)." + extra_note, "factor")


def ema50(text, pages):
    return C("SPECIFIC", text, "Bulkowski", True, "in_main", EMA50_BELOW,
             f"Bulkowski trading tidbit ({pages}); promoted v2 from recorded-not-applied "
             "untestable SPECIFIC under John's 2026-11-29 combining rule, using the 50-bar "
             "EMA proxy (S02 precedent for Bulkowski's 50-day MA). Strength factor: "
             "'tend to outperform / best performance' wording (contract S3).", "factor")


# =====================================================================
# 2. SPLITS: replace a bundled recorded-not-applied SPECIFIC (by index)
#    with single-item conditions. Every sub-item is preserved.
#    PROMOTE: 1 -> 1 in-place promotion (same wording, applies/testable fixed).
# =====================================================================
SPLITS = {
    # ---- A group (applies:false bundles) ----
    "A02": {4: [
        yearly_low("Gravestone doji candles that appear within a third of the yearly low "
                   "perform best (Bulkowski trading tidbit).",
                   "thepatternsite.com/DojiGravestone.html"),
        tall_single("Gravestone doji candles taller than the median move about 50% farther "
                    "after the breakout than shorter ones (Bulkowski trading tidbit).",
                    "thepatternsite.com/DojiGravestone.html"),
    ]},
    "A03": {6: [
        C("SPECIFIC", "White spinning tops with shadows taller than the median outperform "
                      "shorter ones (Bulkowski trading tidbit).", "Bulkowski", True, "in_main",
          "U[i]+W[i] > median combined shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/SpinningTop.html); promoted v2 from "
          "recorded-not-applied SPECIFIC under John's 2026-11-29 combining rule. Proxy: "
          "combined upper+lower shadow above the median combined shadow of the prior 20 bars. "
          "Strength factor.", "factor"),
        yearly_low("Spinning tops within a third of the yearly low perform best "
                   "(Bulkowski trading tidbit).",
                   "thepatternsite.com/SpinningTop.html"),
    ]},
    "A04": {4: [
        yearly_low("White marubozu candles within a third of the yearly low perform best "
                   "(Bulkowski trading tidbit, pp.547-549).",
                   "thepatternsite.com/MarubozuWhite.html, pp.547-549"),
        yearly_high("White marubozu patterns within a third of the yearly high act as "
                    "continuations most often (Bulkowski trading tidbit, pp.547-549).",
                    "thepatternsite.com/MarubozuWhite.html, pp.547-549"),
        ema50("Breakouts below the 50-trading-day moving average tend to work best "
              "(Bulkowski trading tidbit, pp.547-549).",
              "thepatternsite.com/MarubozuWhite.html, pp.547-549"),
    ]},
    "A05": {4: [
        yearly_low("Black marubozu candles within a third of the yearly low perform best "
                   "(Bulkowski trading tidbit, pp.506-507).",
                   "thepatternsite.com/MarubozuBlack.html, pp.506-507"),
    ]},
    "A11": {5: [
        yearly_low("Homing pigeon candles that appear within a third of the yearly low "
                   "perform best (Bulkowski trading tidbit, pp.421-422).",
                   "thepatternsite.com/HomingPigeon.html, pp.421-422"),
        tall_long("Select tall candles for the best performance (Bulkowski trading tidbit, "
                  "pp.421-422).", "thepatternsite.com/HomingPigeon.html, pp.421-422",
                  "B[i-1] >= 2x median body of prior 20 bars (LONG; the tall mother candle)"),
    ]},
    "A15": {6: [
        tall_long("Select tall candles for the best performance (Bulkowski trading tidbit, "
                  "pp.101-103).", "thepatternsite.com/AdvanceBlock.html, pp.101-103",
                  "B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the "
                  "advancing candles)",
                  extra_note=" The retrace half of this bundle ('look for them in an upward "
                  "retracement of a downward price trend') is NOT folded into the main "
                  "checklist: it contradicts the L1 uptrend and is recorded as a "
                  "contradiction/variant entry instead (see contradictions array)."),
    ]},
    "A16": {5: [
        yearly_low("Deliberation candles within a third of the yearly low perform best "
                   "(Bulkowski trading tidbit, pp.195-198).",
                   "thepatternsite.com/Deliberation.html, pp.195-198"),
        tall_long("Select tall candles for the best performance (Bulkowski trading tidbit, "
                  "pp.195-198).", "thepatternsite.com/Deliberation.html, pp.195-198",
                  "B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the "
                  "deliberation candles)"),
        yearly_high("Deliberations within a third of the yearly high act as continuations "
                    "most often (Bulkowski trading tidbit, pp.195-198).",
                    "thepatternsite.com/Deliberation.html, pp.195-198"),
    ]},
    # ---- C group (applies:true, untestable bundles) ----
    "C04": {7: [
        yearly_low("Unique three-river bottom candles within a third of the yearly low act as "
                   "continuations most often (Bulkowski, Encyclopedia of Candlestick Charts, "
                   "p.867).", "thepatternsite.com/Unique3RiverBottom.html, p.867"),
        tall_long("Select tall candles for the best performance (Bulkowski, p.864).",
                  "thepatternsite.com/Unique3RiverBottom.html, p.864",
                  "B[i-2] >= 2x median body of prior 20 bars (LONG; the tall black first candle)",
                  extra_note=" EXTRA found during v2 verification (live page fetch 2026-11-29): "
                  "this tidbit was in the page's Three Trading Tidbits but not in the audit's "
                  "count for C04."),
        retrace("Trade a downward breakout from the candle in a downward primary trend "
                "(Bulkowski, p.866).", "thepatternsite.com/Unique3RiverBottom.html, p.866",
                PRIM_DOWN,
                extra_note=" EXTRA found during v2 verification (live page fetch 2026-11-29): "
                "third tidbit on the page, not in the audit's count for C04. The pre-pattern "
                "content is the primary downtrend; the breakout direction is post-pattern."),
    ]},
    "C07": {5: [
        yearly_low("On-neck candles within a third of the yearly low perform best; on-neck "
                   "continuations occur most often within a third of the yearly low "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.438-440).",
                   "thepatternsite.com (On-Neck page), pp.438-440",
                   extra_note=" Both wordings are the same location filter (yearly-low third), "
                   "so they form one condition."),
    ]},
    "C08": {6: [
        yearly_low("In-neck candles within a third of the yearly low perform best (Bulkowski, "
                   "Encyclopedia of Candlestick Charts, pp.438-440).",
                   "thepatternsite.com (In-Neck page), pp.438-440"),
        retrace("Trade in-neck candles in a falling price trend for best results (Bulkowski, "
                "Encyclopedia of Candlestick Charts, pp.438-440).",
                "thepatternsite.com (In-Neck page), pp.438-440", PRIM_DOWN,
                extra_note=" EXTRA split beyond the audit's count for C08 (audit counted only the "
                "yearly-third item): the falling-trend leg is a distinct testable condition in "
                "the same bundle."),
    ]},
    "C09": {5: [
        yearly_low("Bullish harami cross candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.403-406).",
                   "thepatternsite.com (Bullish Harami Cross page), pp.403-406"),
        tall_long("Select tall candles for the best performance (Bulkowski, pp.403-406).",
                  "thepatternsite.com (Bullish Harami Cross page), pp.403-406",
                  "B[i-1] >= 2x median body of prior 20 bars (LONG)",
                  extra_note=" EXTRA split beyond the audit's count for C09 (audit counted only the "
                  "yearly-third item)."),
    ]},
    "C10": {5: [
        yearly_low("Bearish harami cross candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.394-397).",
                   "thepatternsite.com (Bearish Harami Cross page), pp.394-397"),
        tall_long("Select tall candles for the best performance (Bulkowski, pp.394-397).",
                  "thepatternsite.com (Bearish Harami Cross page), pp.394-397",
                  "B[i-1] >= 2x median body of prior 20 bars (LONG)",
                  extra_note=" EXTRA split beyond the audit's count for C10 (audit counted only the "
                  "yearly-third item)."),
    ]},
    "C11": {5: [
        yearly_low("Long-legged doji candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts).",
                   "thepatternsite.com (Long-Legged Doji page)",
                   extra_note=" C11 gains a checklist in v2 (no-checklist rule superseded by "
                   "John's 2026-11-29 clarification)."),
        C("SPECIFIC", "Long-legged doji shadows taller than the median show price moving 50% "
                      "farther after the breakout (Bulkowski, Encyclopedia of Candlestick Charts).",
          "Bulkowski", True, "in_main", "U[i]+W[i] > median combined shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com Long-Legged Doji page); promoted v2 "
          "under John's 2026-11-29 combining rule. Proxy: combined upper+lower shadow above "
          "the median combined shadow of the prior 20 bars. Strength factor. EXTRA split "
          "beyond the audit's count for C11 (audit counted only the yearly-third item).",
          "factor"),
    ]},
    "C17": {5: [
        yearly_low("Opening white marubozu candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, pp.539-541).",
                   "thepatternsite.com/OpenWhiteMarubozu.html, pp.539-541",
                   extra_note=" C17 gains a checklist in v2 (no-checklist rule superseded). The "
                   "volume tidbit in this bundle is already L2; it is not duplicated here."),
        yearly_high("Opening white marubozu within a third of the yearly high frequently act "
                    "as continuations (Bulkowski, Encyclopedia of Candlestick Charts, "
                    "pp.539-541).",
                    "thepatternsite.com/OpenWhiteMarubozu.html, pp.539-541",
                    extra_note=" C17 gains a checklist in v2 (no-checklist rule superseded)."),
    ]},
    "C18": {5: [
        yearly_low("Closing white marubozu candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, pp.523-525).",
                   "thepatternsite.com/ClosingWhiteMarubozu.html, pp.523-525",
                   extra_note=" C18 gains a checklist in v2 (no-checklist rule superseded)."),
        tall_single("Closing white marubozu candles taller than the median show price moving "
                    "about 50% farther after the breakout (Bulkowski, pp.523-525).",
                    "thepatternsite.com/ClosingWhiteMarubozu.html, pp.523-525",
                    extra_note=" C18 gains a checklist in v2."),
        yearly_high("Closing white marubozu within a third of the yearly high tend to act as "
                    "continuations (Bulkowski, pp.523-525).",
                    "thepatternsite.com/ClosingWhiteMarubozu.html, pp.523-525",
                    extra_note=" C18 gains a checklist in v2."),
    ]},
    "C19": {5: [
        yearly_low("Opening black marubozu candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, pp.531-534).",
                   "thepatternsite.com (Opening Black Marubozu page), pp.531-534",
                   extra_note=" C19 gains a checklist in v2 (no-checklist rule superseded)."),
        ema50("If price breaks out below the 50-trading-day exponential moving average from "
              "an opening black marubozu, price tends to outperform (Bulkowski, "
              "pp.531-534).",
              "thepatternsite.com (Opening Black Marubozu page), pp.531-534"),
    ]},
    "C20": {5: [
        yearly_low("Closing black marubozu candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, pp.515-517).",
                   "thepatternsite.com (Closing Black Marubozu page), pp.515-517",
                   extra_note=" C20 gains a checklist in v2 (no-checklist rule superseded)."),
        C("SPECIFIC", "Closing black marubozu candles with tall upper shadows outperform "
                      "(Bulkowski, pp.515-517).", "Bulkowski", True, "in_main",
          "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com Closing Black Marubozu page, "
          "pp.515-517); promoted v2 under John's 2026-11-29 combining rule. Proxy: upper "
          "shadow above the median upper shadow of the prior 20 bars. Strength factor. "
          "C20 gains a checklist in v2.", "factor"),
    ]},
    "C21": {6: [
        yearly_low("Upside gap three methods candles within a third of the yearly low act as "
                   "reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, "
                   "pp.873-876).", "thepatternsite.com/UpGap3Methods.html, pp.873-876"),
        tall_long("Select tall candles for the best performance (Bulkowski, pp.873-876).",
                  "thepatternsite.com/UpGap3Methods.html, pp.873-876",
                  "B[i-2] and B[i-1] >= 2x median body of prior 20 bars (LONG; the two tall "
                  "white candles)",
                  extra_note=" EXTRA split beyond the audit's count for C21 (audit counted only the "
                  "yearly-third item)."),
    ]},
    "C22": {5: [
        yearly_high("Downside gap three methods candles within a third of the yearly high act "
                    "as reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, "
                    "pp.294-296).", "thepatternsite.com/DownGap3Methods.html, pp.294-296",
                    extra_note=" EXTRA promotion beyond the audit (audit marked C22 PASS, saying no "
                    "yearly-third tidbit was recorded — but this tidbit WAS in the contract as "
                    "untestable SPECIFIC C22[5]; verified against the live page 2026-11-29)."),
        C("SPECIFIC", "Look for the downside gap three methods pattern near the end of an "
                      "inverted and ascending scallop (Bulkowski, p.294).", "Bulkowski", True,
          "untestable", None,
          "Bulkowski trading tidbit; a chart-pattern context, not definable from OHLCV alone — "
          "recorded, not applied. Preserved verbatim from the v1 bundle (split, not dropped).",
          "factor"),
    ]},
    "C23": {5: [
        yearly_high("Bullish tri-star candles within a third of the yearly high tend to act as "
                    "reversals most often (Bulkowski, Encyclopedia of Candlestick Charts, "
                    "pp.823-825).", "thepatternsite.com/TriStarBull.html, pp.823-825",
                    extra_note=" EXTRA split beyond the audit's count for C23 (audit counted only "
                    "the retrace item); verified against the live page 2026-11-29."),
        tall_pattern("Select tall candles for the best performance (Bulkowski, pp.823-824).",
                     "thepatternsite.com/TriStarBull.html, pp.823-824", "i-2..i",
                     extra_note=" EXTRA split beyond the audit's count for C23."),
        retrace("For the best performance look for the bullish tri-star as part of a downward "
                "retracement in an upward price trend (Bulkowski, p.825).",
                "thepatternsite.com/TriStarBull.html, p.825", RET_UP),
    ]},
    "C24": {5: [
        yearly_low("Bearish tri-star candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.814-816).",
                   "thepatternsite.com (Bearish Tri-Star page), pp.814-816",
                   extra_note=" EXTRA split beyond the audit's count for C24 (audit counted only "
                   "the retrace item); the bundle wording is the record."),
        tall_pattern("Select tall candles for the best performance (Bulkowski, pp.814-816).",
                     "thepatternsite.com (Bearish Tri-Star page), pp.814-816", "i-2..i",
                     extra_note=" EXTRA split beyond the audit's count for C24."),
        retrace("For best performance trade the bearish tri-star in an upward retrace of the "
                "primary downtrend (Bulkowski, pp.814-816).",
                "thepatternsite.com (Bearish Tri-Star page), pp.814-816", RET_DOWN),
    ]},
    "C25": {5: [
        yearly_low("Bullish side-by-side white lines candles within a third of the yearly low "
                   "perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.688-690).",
                   "thepatternsite.com (Bullish Side-by-Side White Lines page), pp.688-690"),
        tall_pattern("Select tall candles for the best performance (Bulkowski, pp.688-690).",
                     "thepatternsite.com (Bullish Side-by-Side White Lines page), pp.688-690",
                     "i-2..i",
                     extra_note=" EXTRA split beyond the audit's count for C25 (audit counted only "
                     "the yearly-third item)."),
        yearly_high("Bullish side-by-side white lines within a third of the yearly high tend "
                    "to act as continuations (Bulkowski, pp.688-690).",
                    "thepatternsite.com (Bullish Side-by-Side White Lines page), pp.688-690",
                    extra_note=" EXTRA split beyond the audit's count for C25."),
    ]},
    "C26": {6: [
        C("SPECIFIC", "Bearish side-by-side white lines candles with tall upper shadows "
                      "perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.679-682).",
          "Bulkowski", True, "in_main", "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com Bearish Side-by-Side White Lines page, "
          "pp.679-682); promoted v2 under John's 2026-11-29 combining rule. Strength factor. "
          "EXTRA split beyond the audit's count for C26 (audit counted only the yearly-third "
          "item).", "factor"),
        tall_pattern("Select tall candles for the best performance (Bulkowski, pp.679-682).",
                     "thepatternsite.com (Bearish Side-by-Side White Lines page), pp.679-682",
                     "i-2..i",
                     extra_note=" EXTRA split beyond the audit's count for C26."),
        yearly_low("Bearish side-by-side white lines within a third of the yearly low tend to "
                   "act as continuations most often (Bulkowski, pp.679-682).",
                   "thepatternsite.com (Bearish Side-by-Side White Lines page), pp.679-682"),
    ]},
    "C27": {6: [
        yearly_low("Two black gapping candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.848-850).",
                   "thepatternsite.com/TwoBlackGapping.html, pp.848-850",
                   extra_note=" Verified against the live page 2026-11-29."),
        tall_pattern("Select tall candles for the best performance (Bulkowski, p.848).",
                     "thepatternsite.com/TwoBlackGapping.html, p.848", "i-2..i",
                     extra_note=" EXTRA split beyond the audit's count for C27 (audit counted only "
                     "the yearly-third item)."),
        retrace("For the best performance, trade the two black gapping candles when the "
                "primary trend is downward (Bulkowski, p.850).",
                "thepatternsite.com/TwoBlackGapping.html, p.850", PRIM_DOWN,
                extra_note=" EXTRA split beyond the audit's count for C27."),
    ]},
    "C28": {5: [
        yearly_low("Bearish meeting lines candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, Encyclopedia of Candlestick Charts, pp.573-576).",
                   "thepatternsite.com/MeetingLinesBear.html, pp.573-576",
                   extra_note=" Verified against the live page 2026-11-29."),
        yearly_high("Bearish meeting lines in a bear market within a third of the yearly high "
                    "act as continuations most often (Bulkowski, pp.573-576).",
                    "thepatternsite.com/MeetingLinesBear.html, pp.573-576",
                    proxy="Pattern high sits within the highest third of the prior 365-day "
                          "high-low range AND C[i-1] < C[i-51] (bear-market regime, 50-bar "
                          "trend down)",
                    extra_note=" EXTRA split beyond the audit's count for C28 (audit counted only "
                    "the yearly-third item). The 'trade in the direction of the breakout' "
                    "advice in the same bundle is a breakout-direction note, not a pre-pattern "
                    "filter; it is not a separate condition."),
    ]},
    "C29": {5: [
        yearly_low("High-wave candles within a third of the yearly low perform best (Bulkowski, "
                   "Encyclopedia of Candlestick Charts, pp.412-414).",
                   "thepatternsite.com (High-Wave Candle page), pp.412-414",
                   extra_note=" C29 gains a checklist in v2 (no-checklist rule superseded)."),
        ema50("Breakouts below the 50-trading-day moving average tend to outperform "
              "(Bulkowski, pp.412-414).",
              "thepatternsite.com (High-Wave Candle page), pp.412-414"),
        C("SPECIFIC", "High-wave candles confirmed by an opening gap tend to perform best "
                      "(Bulkowski, pp.412-414).", "Bulkowski", True, "untestable", None,
          "Bulkowski trading tidbit; a gap confirmation, structurally impossible in 24/7 "
          "crypto (open == prior close) — recorded, not applied. Preserved verbatim from the "
          "v1 bundle (split, not dropped). C29 gains a checklist in v2.", "factor"),
    ]},
    "C30": {5: [
        yearly_low("Long white line candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.499-501).",
                   "thepatternsite.com (Long White Line page), pp.499-501",
                   extra_note=" C30 gains a checklist in v2 (no-checklist rule superseded)."),
        tall_single("Long white line candles taller than the median show price moving almost "
                    "twice as far after the breakout (Bulkowski, pp.499-501).",
                    "thepatternsite.com (Long White Line page), pp.499-501",
                    extra_note=" C30 gains a checklist in v2."),
        ema50("Breakouts below the 50-trading-day moving average tend to outperform "
              "(Bulkowski, pp.499-501).",
              "thepatternsite.com (Long White Line page), pp.499-501"),
    ]},
    "C31": {5: [
        yearly_low("Long black line candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.490-493).",
                   "thepatternsite.com (Long Black Line page), pp.490-493",
                   extra_note=" C31 gains a checklist in v2 (no-checklist rule superseded)."),
        C("SPECIFIC", "Upward breakouts that reverse an existing downtrend tend to do well "
                      "(Bulkowski, pp.490-493).", "Bulkowski", True, "separate", None,
          "Bulkowski trading tidbit; a post-pattern breakout-direction observation. The main "
          "test already reports both breakout directions, so this is a separate breakdown, "
          "not a WITH gate. EXTRA split beyond the audit's count for C31 (audit counted only "
          "the yearly-third item). C31 gains a checklist in v2.", "factor"),
    ]},
    "C32": {6: [
        ema50("Breakouts below the 50-trading-day moving average lead to the best performance "
              "in most, but not all, market conditions and breakout directions (Bulkowski, "
              "p.433).", "thepatternsite.com/Identical3Crows.html, p.433"),
        C("SPECIFIC", "In an uptrend leading to the identical three crows pattern, expect a "
                      "downward breakout but a quick recovery (Bulkowski, p.432).", "Bulkowski",
          True, "separate", None,
          "Bulkowski trading tidbit; a post-pattern direction observation (downward breakout, "
          "then a quick recovery). Separate test, not a WITH gate. The volume tidbit in the "
          "same bundle is already L2; it is not duplicated here. Verified against the live "
          "page 2026-11-29.", "factor"),
    ]},
    "C33": {5: [
        yearly_low("Hammers within a third of the yearly low perform best (Bulkowski, "
                   "Encyclopedia of Candlestick Charts, pp.351-353).",
                   "thepatternsite.com/Hammer.html, pp.351-353",
                   extra_note=" EXTRA split beyond the audit's count for C33 (audit counted only "
                   "the yearly-third item; the bundle holds both thirds)."),
        yearly_high("Hammers within a third of the yearly high frequently act as reversals "
                    "(Bulkowski, pp.351-353).",
                    "thepatternsite.com/Hammer.html, pp.351-353",
                    extra_note=" EXTRA split beyond the audit's count for C33."),
    ]},
    "C34": {5: [
        yearly_low("Black hammers within a third of the yearly low perform best (Bulkowski, "
                   "Encyclopedia of Candlestick Charts, pp.351-353, as for the hammer "
                   "generally).", "thepatternsite.com/Hammer.html, pp.351-353",
                   extra_note=" EXTRA split beyond the audit's count for C34 (audit counted only "
                   "the yearly-third item; the bundle holds both thirds)."),
        yearly_high("Black hammers within a third of the yearly high frequently act as "
                    "reversals (Bulkowski, pp.351-353).",
                    "thepatternsite.com/Hammer.html, pp.351-353",
                    extra_note=" EXTRA split beyond the audit's count for C34."),
    ]},
    "C36": {6: [
        yearly_low("Black shooting star candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.663-665).",
                   "thepatternsite.com (Black Shooting Star page), pp.663-665",
                   extra_note=" EXTRA split beyond the audit's count for C36 (audit counted only "
                   "the retrace item)."),
        retrace("For best performance select black shooting stars as part of an upward "
                "retracement in a downward price trend (Bulkowski, pp.663-665).",
                "thepatternsite.com (Black Shooting Star page), pp.663-665", RET_DOWN),
    ]},
    "C37": {6: [
        yearly_low("Bullish engulfing (long) candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, pp.320-321).",
                   "thepatternsite.com/BullEngulfing.html, pp.320-321"),
        tall_long("Select tall candles for the best performance (Bulkowski, pp.320-321).",
                  "thepatternsite.com/BullEngulfing.html, pp.320-321",
                  "B[i] >= 2x median body of prior 20 bars (LONG)",
                  extra_note=" EXTRA split beyond the audit's count for C37 (audit counted the "
                  "retrace + yearly-third items; the tall leg is already in the shape via "
                  "LONG(i))."),
    ]},
    "C38": {6: [
        yearly_low("Bearish engulfing (long) candles within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, p.311).",
                   "thepatternsite.com/BullEngulfing.html (bearish mirror), p.311"),
        tall_long("Select tall candles for the best performance (Bulkowski, p.311).",
                  "thepatternsite.com/BullEngulfing.html (bearish mirror), p.311",
                  "B[i] >= 2x median body of prior 20 bars (LONG)",
                  extra_note=" EXTRA split beyond the audit's count for C38 (audit counted the "
                  "retrace + yearly-third items; the tall leg is already in the shape via "
                  "LONG(i))."),
    ]},
    "C39": {7: [
        yearly_low("Piercing line (deep) candles within a third of the yearly low perform best "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, p.619).",
                   "thepatternsite.com/Piercing.html, p.619"),
        tall_long("Select tall candles for the best performance (Bulkowski, p.619).",
                  "thepatternsite.com/Piercing.html, p.619",
                  "B[i] >= 2x median body of prior 20 bars (LONG)",
                  extra_note=" EXTRA split beyond the audit's count for C39 (audit counted the "
                  "primary-trend + yearly-third items; the tall leg is already in the shape "
                  "via LONG(i))."),
    ]},
    "C40": {7: [
        yearly_low("Dark cloud cover (deep) candles within a third of the yearly low perform "
                   "best; reversals occur most often within a third of the yearly low "
                   "(Bulkowski, Encyclopedia of Candlestick Charts, pp.185-188).",
                   "thepatternsite.com (Dark Cloud Cover page), pp.185-188",
                   extra_note=" Both wordings are the same location filter (yearly-low third), so "
                   "they form one condition. 'Breaks out downward most often' in the same bundle "
                   "is a direction observation, not a condition."),
    ]},
}

# In-place 1 -> 1 promotions (same wording, applies/testable/proxy fixed).
PROMOTE = {
    "A05": {4: ("in_main", None, "Promoted v2: applies:true (was applies:false, recorded-not-applied). "
              "A05 gains a checklist in v2 (no-checklist rule superseded).")},
    "A11": {6: ("untestable", None, "Promoted v2: applies:true (was applies:false). Still untestable: "
              "a chart-pattern context, not definable from OHLCV alone — recorded, not applied.")},
    "C07": {5: ("in_main", YL, "Promoted v2: yearly-third proxy applied (contract S1 / S-worker precedent).")},
    "C15": {6: ("in_main", RET_UP, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08 precedent).")},
    "C16": {5: ("in_main", RET_DOWN, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08 precedent). "
              "Mirror of the Matching Low tidbit; no separate Bulkowski page exists for Matching High.")},
    "C37": {5: ("in_main", RET_UP, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08 precedent).")},
    "C38": {5: ("in_main", RET_DOWN, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08 precedent).")},
    "C39": {6: ("in_main", PRIM_UP, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08/S10/S13/S15/S17 "
              "precedent): require primary UP, i.e. avoid trading when the primary trend is downward.")},
    "C40": {6: ("in_main", RET_DOWN, "Promoted v2: 50-bar primary-trend proxy applied (S07/S08 precedent).")},
}
for pid, idxmap in PROMOTE.items():
    p = pats[pid]
    for idx, (testable, proxy, note) in idxmap.items():
        c = p["conditions"][idx]
        c["applies"] = True
        c["testable"] = testable
        if proxy is not None:
            c["proxy"] = proxy
        c["notes"] = c.get("notes", "") + " [v2] " + note
# NOTE: PROMOTE runs BEFORE SPLITS on purpose — SPLITS shifts later indices
# (A11: split at 5 moves the scallop from 6 to 7), so promotions must use v1 indices.
for pid, idxmap in SPLITS.items():
    p = pats[pid]
    for idx in sorted(idxmap, reverse=True):
        old = p["conditions"][idx]
        assert old["layer"] == "SPECIFIC", (pid, idx)
        p["conditions"][idx:idx + 1] = idxmap[idx]

# =====================================================================
# 2 (continued). APPENDS: verified omissions with no existing entry.
# =====================================================================
APPENDS = {
    "A01": [
        yearly_low("Southern doji: doji that appear within a third of the yearly low perform "
                   "best (Bulkowski, Encyclopedia of Candlestick Charts, p.260).",
                   "thepatternsite.com/SouthernDoji.html, p.260"),
        C("SPECIFIC", "Southern doji: shadows taller than the median outperform (Bulkowski, p.261).",
          "Bulkowski", True, "in_main", "U[i]+W[i] > median combined shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/SouthernDoji.html, p.261); added v2 "
          "(audit VERIFIED). Proxy: combined upper+lower shadow above the median combined "
          "shadow of the prior 20 bars. Strength factor.", "factor"),
        yearly_high("Southern doji: within a third of the yearly high tend to act as reversals "
                    "(Bulkowski, p.262).", "thepatternsite.com/SouthernDoji.html, p.262"),
    ],
    "A07": [
        yearly_high("Morning doji star candles that appear within a third of the yearly high "
                    "tend to act as reversals most often (Bulkowski, pp.594-595).",
                    "thepatternsite.com/MorningDojiStar.html, pp.594-595",
                    extra_note=" Recorded as stated — a bullish pattern reversing most often near "
                    "the yearly HIGH is counter-intuitive; the chapter must explain, not silently "
                    "drop it. Verified against the live page 2026-11-29. ('Select tall candles', "
                    "pp.591-592, is already in the shape via LONG.)"),
    ],
    "A08": [
        yearly_low("Evening doji stars within a third of the yearly low tend to act as reversals "
                   "most often (Bulkowski, p.332).",
                   "thepatternsite.com/EveningDojiStar.html, p.332"),
    ],
    "A09": [
        yearly_low("Upside Tasuki gap candles that appear within a third of the yearly low "
                   "usually perform best (Bulkowski, p.890).",
                   "thepatternsite.com/UpsideTasukiGap.html, p.890"),
    ],
    "A10": [
        yearly_low("Downside Tasuki gap candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, p.301).",
                   "thepatternsite.com/DownsideTasukiGap.html, p.301",
                   extra_note=" VERIFIED against the live page 2026-11-29 (audit mirror-inferred "
                   "as yearly-low; confirmed yearly-LOW, not yearly-high)."),
        C("SPECIFIC", "A 4 to 6 week downward move with a downside Tasuki gap is likely to see a "
                      "reversal (Bulkowski, p.304).", "Bulkowski", True, "in_main",
          "C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)",
          "Bulkowski trading tidbit (thepatternsite.com/DownsideTasukiGap.html, p.304); added v2 "
          "after live-page verification 2026-11-29. Proxy is the coordinator's: 4-6 weeks on daily "
          "bars is 20-30 trading days, so the decline began 20-30 bars ago. Strength factor.",
          "factor"),
        C("SPECIFIC", "Look for the downside Tasuki gap to form as part of an inverted and "
                      "ascending scallop (Bulkowski, p.304).", "Bulkowski", True, "untestable",
          None,
          "Bulkowski trading tidbit (thepatternsite.com/DownsideTasukiGap.html, p.304); added v2 "
          "after live-page verification 2026-11-29. A chart-pattern context, not definable from "
          "OHLCV alone — recorded, not applied.", "factor"),
    ],
    "A12": [
        yearly_low("Two crows candles that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.856).", "thepatternsite.com/TwoCrows.html, p.856",
                   extra_note=" VERIFIED against the live page 2026-11-29 (audit unverified-page)."),
        tall_pattern("Select tall candles for the best performance (Bulkowski, pp.856-857).",
                     "thepatternsite.com/TwoCrows.html, pp.856-857", "i-2..i"),
        retrace("Trade the two crows in an upward retrace of the primary down trend "
                "(Bulkowski, p.858).", "thepatternsite.com/TwoCrows.html, p.858", RET_DOWN),
    ],
    "A17": [
        yearly_low("Bearish separating lines candles that appear within a third of the yearly "
                   "low perform best (Bulkowski, p.644).",
                   "thepatternsite.com/SeparateLinesBear.html, p.644"),
    ],
    "A21": [
        yearly_low("Bullish doji star candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, p.279).",
                   "thepatternsite.com/DojiStarBull.html, p.279",
                   extra_note=" VERIFIED against the live page 2026-11-29 (audit unverified-page)."),
        tall_long("Select tall candles (Bulkowski, p.279).",
                  "thepatternsite.com/DojiStarBull.html, p.279",
                  "B[i-1] >= 2x median body of prior 20 bars (LONG; the tall black first candle)"),
    ],
    "B01": [
        yearly_low("Bullish engulfing candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, p.320).",
                   "thepatternsite.com/BullEngulfing.html, p.320"),
        retrace("Avoid bullish engulfing candles that appear in a downward primary trend; trade "
                "them as a downward retrace in a rising primary trend (Bulkowski, p.322).",
                "thepatternsite.com/BullEngulfing.html, p.322", RET_UP),
    ],
    "B02": [
        yearly_low("Hammers that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.351).", "thepatternsite.com/Hammer.html, p.351",
                   extra_note=" Verified against the live page 2026-11-29. (The third tidbit, "
                   "'Trade white bodied hammers', p.353, is already B02-S1.)"),
        yearly_high("Hammers within a third of the yearly high frequently act as reversals "
                    "(Bulkowski, p.353).", "thepatternsite.com/Hammer.html, p.353"),
    ],
    "B03": [
        yearly_low("Morning stars that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.601).", "thepatternsite.com/MorningStar.html, p.601"),
        retrace("Look for the morning star to appear in a downward retrace of the primary "
                "uptrend (Bulkowski, p.603).",
                "thepatternsite.com/MorningStar.html, p.603", RET_UP),
    ],
    "B04": [
        yearly_low("Piercing patterns that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.619).", "thepatternsite.com/Piercing.html, p.619"),
        retrace("Avoid trading piercing patterns when the primary trend is downward "
                "(Bulkowski, pp.620-621).", "thepatternsite.com/Piercing.html, pp.620-621",
                PRIM_UP),
        C("SPECIFIC", "Identification: the white candle must close BETWEEN the midpoint and the "
                      "opening price of the black candle — a close above the black candle's open "
                      "is an engulfing, not a piercing (Bulkowski, identification guidelines).",
          "Bulkowski", True, "in_main", "C[i] < O[i-1]",
          "Bulkowski identification guideline (thepatternsite.com/Piercing.html); added v2 "
          "(audit VERIFIED). The upper-bound leg was not in the contract; the existing "
          "C[i] > midpoint leg is kept. Strength gate: identification-guideline requirement "
          "(contract S3).", "gate"),
    ],
    "B05": [
        yearly_low("Bullish harami that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.385).", "thepatternsite.com/HaramiBull.html, p.385"),
        retrace("Trade bullish harami as part of a downward reversal in an up trend "
                "(Bulkowski, pp.387-388).", "thepatternsite.com/HaramiBull.html, pp.387-388",
                RET_UP),
        C("SPECIFIC", "Shape nuance: the tops or bottoms of the two bodies can be the same price, "
                      "but not both (Bulkowski, identification guidelines).", "Bulkowski", True,
          "in_main", "NOT (O[i]==O[i-1] AND C[i]==C[i-1])",
          "Bulkowski identification guideline (thepatternsite.com/HaramiBull.html); added v2 "
          "(audit VERIFIED). Record, do not gate: exact equality is rare in crypto, so this leg "
          "is near-vacuous there. Strength factor. NOTE: the audit's proxy used indices i-1/i-2; "
          "corrected here to the pattern's two candles (i-1 first, i second).", "factor"),
    ],
    "B06": [
        yearly_high("Three white soldiers within a third of the yearly high frequently act as "
                    "reversals (Bulkowski, p.800).",
                    "thepatternsite.com/ThreeWhiteSoldiers.html, p.800",
                    extra_note=" Verified against the live page 2026-11-29. The retrace tidbit "
                    "(p.799) is NOT folded into the main checklist: it contradicts the L1 "
                    "downtrend and is recorded as a contradiction/variant entry instead."),
    ],
    "B07": [
        C("SPECIFIC", "Inverted hammer candles with tall shadows often perform well (Bulkowski, "
                      "pp.359-360).", "Bulkowski", True, "in_main",
          "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/HammerInv.html, pp.359-360); added v2 "
          "(audit VERIFIED). Proxy: upper shadow above the median upper shadow of the prior 20 "
          "bars. Strength factor.", "factor"),
        C("SPECIFIC", "Identification: the second candle cannot be a doji (Bulkowski, "
                      "identification guidelines).", "Bulkowski", True, "in_main",
          "B[i] > 0.10 x R[i]",
          "Bulkowski identification guideline (thepatternsite.com/HammerInv.html); added v2 "
          "(audit VERIFIED). Proxy uses the contract S1 DOJI definition (body <= 0.10x range). "
          "Strength gate: identification-guideline requirement (contract S3). (The second "
          "guideline leg — the 2nd candle's open below the prior close — is vacuous in 24/7 "
          "crypto and is not a separate condition.)", "gate"),
    ],
    "B08": [
        C("SPECIFIC", "For those dragonfly doji in which the opening and closing prices are "
                      "different, white bodies perform best after upward breakouts, and those with "
                      "black bodies outperform after downward breakouts (Bulkowski, p.207).",
          "Bulkowski", True, "separate", None,
          "Bulkowski trading tidbit (thepatternsite.com/Dragonfly.html, p.207); added v2 (audit "
          "VERIFIED). Post-pattern classification, not a pre-pattern gate: split results by doji "
          "body colour (C[i]>O[i] white vs C[i]<O[i] black) crossed with breakout direction. "
          "Separate test, not a WITH gate.", "factor"),
    ],
    "B09": [
        yearly_low("Abandoned babies that appear within a third of the yearly low perform best "
                   "after an upward breakout (Bulkowski, p.83; small-sample caveat — Bulkowski "
                   "found few).", "thepatternsite.com/AbandonBabyBull.html, p.83"),
        C("SPECIFIC", "Abandoned babies form at the end of short down trends (Bulkowski, "
                      "pp.84-86) — a trend-DURATION qualifier on L1.", "Bulkowski", True,
          "in_main",
          "max(H[i-10..i-1]) == max(H[i-20..i-1]) (the 20-bar high occurred within the last "
          "10 bars)",
          "Bulkowski (thepatternsite.com/AbandonBabyBull.html, pp.84-86); added v2 (audit "
          "VERIFIED). Proxy is the coordinator's: Bulkowski says 'short' with no number, so the "
          "20-bar high occurring within the last 10 bars operationalises a short downtrend. "
          "Strength factor.", "factor"),
    ],
    "B10": [
        yearly_low("Three inside up candles that appear within a third of the yearly low perform "
                   "best (Bulkowski, p.750).",
                   "thepatternsite.com/ThreeInsideUp.html, p.750"),
        yearly_high("Three inside up patterns within a third of the yearly high tend to act as "
                    "reversals most often (Bulkowski, p.753).",
                    "thepatternsite.com/ThreeInsideUp.html, p.753"),
        retrace("Trade the three inside up during a downward retracement of the primary "
                "uptrend (Bulkowski, p.752).",
                "thepatternsite.com/ThreeInsideUp.html, p.752", RET_UP),
        C("SPECIFIC", "Shape nuance (Morris config): the tops or bottoms of the two bodies can be "
                      "the same price, but not both (Bulkowski, identification guidelines).",
          "Bulkowski", True, "in_main", "NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])",
          "Bulkowski/Morris identification guideline (thepatternsite.com/ThreeInsideUp.html); "
          "added v2 (audit VERIFIED). The harami pair is candles i-2/i-1. Record, do not gate: "
          "exact equality is rare in crypto. Strength factor.", "factor"),
    ],
    "B11": [
        yearly_low("Three outside up candles that appear within a third of the yearly low perform "
                   "best (Bulkowski, p.785).",
                   "thepatternsite.com/ThreeOutsideUp.html, p.785"),
        retrace("For the best performance, look for the pattern in a downward retracement of the "
                "upward price trend (Bulkowski, pp.786-787).",
                "thepatternsite.com/ThreeOutsideUp.html, pp.786-787", RET_UP,
                extra_note=" ('Select tall candles', pp.785-786, is already in the shape via LONG.)"),
    ],
    "B12": [
        ema50("Breakouts below the 50-trading day moving average result in the best performance "
              "(Bulkowski, p.457).", "thepatternsite.com/KickingBull.html, p.457"),
    ],
    "B13": [
        yearly_low("Tweezer bottoms that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.832).", "thepatternsite.com/TweezersBottom.html, p.832"),
        yearly_high("Tweezer bottoms within a third of the yearly high tend to act as reversals "
                    "most often (Bulkowski, p.834).",
                    "thepatternsite.com/TweezersBottom.html, p.834",
                    extra_note=" The tall-candle tidbit (p.832) is NOT folded into the main "
                    "checklist: Nison's definition says size is not part of the definition, so it "
                    "is recorded as a contradiction/variant entry instead."),
    ],
    "B14": [
        C("SPECIFIC", "Trade this candle only when the primary trend is up (Bulkowski, p.638).",
          "Bulkowski", True, "in_main", PRIM_UP,
          "Bulkowski (thepatternsite.com/Rising3Methods.html, p.638); added v2 (audit VERIFIED). "
          "L1 covers a 10-bar uptrend only; this is the separate 50-bar primary-trend leg. "
          "Strength gate: 'trade only when' wording (contract S3).", "gate"),
        C("SPECIFIC", "Tall shadows on the last candle tend to outperform (Bulkowski, p.637).",
          "Bulkowski", True, "in_main", "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/Rising3Methods.html, p.637); added v2 "
          "(audit VERIFIED). Proxy: upper shadow of the final (5th) candle above the median "
          "upper shadow of the prior 20 bars. Strength factor.", "factor"),
        C("SPECIFIC", "Shape: Bulkowski's config has candles 2 and 4 black, day 3 any colour "
                      "(Bulkowski, identification guidelines).", "Bulkowski", True, "in_main",
          "C[i-3]<O[i-3] AND C[i-1]<O[i-1] (days 2 and 4 black); day 3 any colour (no leg)",
          "Bulkowski identification guideline (thepatternsite.com/Rising3Methods.html); added v2 "
          "(audit VERIFIED). The contract SPECIFIC said only 'middle candles usually bearish'. "
          "Strength gate: identification-guideline requirement (contract S3).", "gate"),
        C("SPECIFIC", "Volume pattern: volume during the three middle candles is typically LOWER "
                      "than the first candle's volume (Bulkowski, pp.637-638).", "Bulkowski", True,
          "in_main", "V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]",
          "Bulkowski volume pattern noted in the audit's B14 L2 item (thepatternsite.com/ "
          "Rising3Methods.html, pp.637-638); added v2 as a separate factor alongside the L2 fix. "
          "Strength factor.", "factor"),
    ],
    "B16": [
        tall_pattern("Mat hold candles taller than the median show price that moves farther than "
                     "those shorter than the median (Bulkowski, p.556).",
                     "thepatternsite.com/MatHold.html, p.556", "i-4..i"),
        C("SPECIFIC", "Identification: the second candle is a small black candle with a HIGHER "
                      "close than day 1 (Bulkowski, identification guidelines).", "Bulkowski",
          True, "in_main", "C[i-3] > C[i-4]",
          "Bulkowski identification guideline (thepatternsite.com/MatHold.html); added v2 (audit "
          "VERIFIED). The contract required only 'bodies hold above the first body's midpoint' — "
          "a weaker condition. Strength gate: identification-guideline requirement (contract S3).",
          "gate"),
        C("SPECIFIC", "After the mat hold completes, expect a price reversal — a short dip right "
                      "after the 5th candle before the eventual upward breakout (Bulkowski, "
                      "pp.554, 558).", "Bulkowski", True, "separate",
          "Measure C[i+1..i+3] dip after completion (separate test)",
          "Bulkowski trading tidbit (thepatternsite.com/MatHold.html, pp.554, 558); added v2 "
          "(audit VERIFIED). Post-pattern note — separate test, not a WITH gate. (Sample warning: "
          "only 52 occurrences in 4.7M candles.)", "factor"),
    ],
    "B17": [
        yearly_high("Bullish separating lines within a third of the yearly high tend to act as "
                    "continuations (Bulkowski, pp.656-657).",
                    "thepatternsite.com/SeparateLinesBull.html, pp.656-657",
                    extra_note=" TENSION (audit-flagged, coordinator to confirm): the v1 coordinator "
                    "brief said location does not apply to continuation patterns, which is why L3 "
                    "is not applied to B17. This Bulkowski location tidbit is added under John's "
                    "2026-11-29 combining rule (named source, non-contradictory with any existing "
                    "condition); if the brief is to stand over Bulkowski, remove this condition. "
                    "('Select tall candles', pp.654-655, is already in the shape via LONG.)"),
    ],
    "B18": [
        yearly_low("Belt holds that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.130).", "thepatternsite.com/BeltHoldBull.html, p.130",
                   extra_note=" Verified against the live page 2026-11-29."),
        tall_single("Belt hold candles taller than the median have post-breakout performance "
                    "significantly better (Bulkowski, p.131).",
                    "thepatternsite.com/BeltHoldBull.html, p.131"),
        C("SPECIFIC", "Tall upper shadows outperform (Bulkowski, p.131).", "Bulkowski", True,
          "in_main", "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/BeltHoldBull.html, p.131); added v2 "
          "(audit VERIFIED). Strength factor.", "factor"),
    ],
    "B19": [
        C("SPECIFIC", "After a downward breakout from a bullish three-line strike in an uptrend, "
                      "wait 3 days before selling (Bulkowski, p.770).", "Bulkowski", True,
          "separate", "Hold 3 bars after a downward breakout before exiting (separate test)",
          "Bulkowski trading tidbit (thepatternsite.com/ThreeLineStrikeBull.html, p.770); added "
          "v2 (audit VERIFIED). Post-pattern rule — separate test, not a WITH gate. (The "
          "bear-market regime tidbit, p.768, is NOT folded into the main checklist: it "
          "contradicts the L1 uptrend and is recorded as a contradiction/variant entry.)",
          "factor"),
    ],
    "B20": [
        tall_pattern("Ladder bottom candles taller than the median show price that moves farther "
                     "after the breakout (Bulkowski, pp.462-463).",
                     "thepatternsite.com/LadderBottom.html, pp.462-463", "i-4..i"),
    ],
    "B21": [
        yearly_low("Meeting lines that appear within a third of the yearly low perform best "
                   "(Bulkowski, p.582).", "thepatternsite.com/MeetingLinesBull.html, p.582",
                   extra_note=" Verified against the live page 2026-11-29."),
        yearly_high("Reversals occur most often within a third of the yearly high in a bull "
                    "market (Bulkowski, p.585).",
                    "thepatternsite.com/MeetingLinesBull.html, p.585",
                    proxy="Pattern high sits within the highest third of the prior 365-day "
                          "high-low range AND C[i-1] > C[i-51] (bull-market regime, 50-bar "
                          "trend up)"),
        retrace("Trade in the direction of the breakout when it agrees with the primary trend "
                "(Bulkowski, pp.583-584).",
                "thepatternsite.com/MeetingLinesBull.html, pp.583-584", RET_UP,
                extra_note=" Audit note: 'L1 is a downtrend; this tidbit points the other way. "
                "Record as stated; coordinator to resolve.' Added to the main checklist because "
                "the retrace setup (primary UP + local DOWN) is COMPATIBLE with L1: the local "
                "DOWN leg is the L1 downtrend itself — the same construction as B01/B03/B10/B11. "
                "It is not in the rule-3 other-way list (A15, A18, B19, B06, B07)."),
        C("SPECIFIC", "Identification (Nison/therighttrader): the 2nd candle is a real body, not "
                      "a doji.", "Nison", True, "in_main", "B[i] > 0.10 x R[i]",
          "Nison identification rule via therighttrader summary; thepatternsite.com/ "
          "MeetingLinesBull.html. Added v2 (audit VERIFIED). Proxy uses the contract S1 DOJI "
          "definition (body <= 0.10x range). Strength gate: identification-guideline requirement "
          "(contract S3).", "gate"),
    ],
    "C15": [
        yearly_low("Matching low candles that appear within a third of the yearly low perform "
                   "best; matching lows within a third of the yearly low act as continuations "
                   "most often (Bulkowski, pp.564-567).",
                   "thepatternsite.com/MatchingLow.html, pp.564-567",
                   extra_note=" EXTRA found during v2 verification (live page fetch 2026-11-29): "
                   "the page's tidbits 1-2, not in the audit's count for C15 (audit counted only "
                   "the retrace item). Both wordings are the same location filter (yearly-low "
                   "third), so they form one condition."),
    ],
    "C28": [
        C("SPECIFIC", "A lower close the day after the bearish meeting lines candle completes "
                      "suggests a reversal 67% to 70% of the time (Bulkowski, p.575).",
          "Bulkowski", True, "separate", "C[i+1] < C[i] (separate test)",
          "Bulkowski trading tidbit (thepatternsite.com/MeetingLinesBear.html, p.575); added v2 "
          "after live-page verification 2026-11-29. Post-pattern confirmation — separate test, "
          "not a WITH gate. EXTRA beyond the audit's count for C28.", "factor"),
    ],
    "C35": [
        C("SPECIFIC", "Inverted hammer candles with tall shadows often perform well (Bulkowski, "
                      "pp.359-360).", "Bulkowski", True, "in_main",
          "U[i] > median upper shadow of prior 20 bars",
          "Bulkowski trading tidbit (thepatternsite.com/HammerInv.html, pp.359-360); added v2 "
          "after live-page verification 2026-11-29 (audit mirror-inferred from B07; the page "
          "covers the inverted hammer generally — white/black are colour splits of the same "
          "page). Strength factor. (The retrace + yearly-low tidbits on the same page are NOT "
          "folded into the main checklist: they point the other way from the L1 downtrend and "
          "are recorded as contradiction/variant entries, mirroring B07.)", "factor"),
        C("SPECIFIC", "Identification: the second candle cannot be a doji (Bulkowski, "
                      "identification guidelines).", "Bulkowski", True, "in_main",
          "B[i] > 0.10 x R[i]",
          "Bulkowski identification guideline (thepatternsite.com/HammerInv.html); added v2 after "
          "live-page verification 2026-11-29. For the single-candle contract form this is the "
          "completion candle itself not being a doji. Proxy uses the contract S1 DOJI definition. "
          "Strength gate.", "gate"),
    ],
    "S14": [
        yearly_low("Three inside down candles that appear within a third of the yearly low "
                   "perform best (Bulkowski, p.741).",
                   "thepatternsite.com/ThreeInsideDown.html, p.741",
                   extra_note=" VERIFIED against the live page 2026-11-29. NOTE: the audit's "
                   "mirror inference was WRONG here — B10's page has a yearly-HIGH reversals "
                   "tidbit, but the Three Inside Down page has yearly-LOW best + tall + retrace "
                   "instead. No yearly-high tidbit exists for S14; none was added."),
        tall_long("Select tall candles for the best performance (Bulkowski, p.742).",
                  "thepatternsite.com/ThreeInsideDown.html, p.742",
                  "B[i-2] >= 2x median body of prior 20 bars (LONG; the tall white first candle)"),
        retrace("Look for the three inside down candlestick as an upward retracement in a "
                "downward price trend for the best performance (Bulkowski, p.743).",
                "thepatternsite.com/ThreeInsideDown.html, p.743", RET_DOWN),
    ],
    "S16": [
        tall_pattern("Bearish mat hold candles taller than the median show price that moves "
                     "farther than those shorter than the median (Bulkowski, p.556, bullish-form "
                     "page).", "thepatternsite.com/MatHold.html, p.556", "i-4..i",
                     extra_note=" VERIFIED against the live page 2026-11-29: thepatternsite has a "
                     "single Mat Hold page (bullish form); no separate bearish page exists. The "
                     "taller-than-median tidbit is on that page and applies to the form "
                     "generally."),
        C("SPECIFIC", "Identification (mirror of the bullish form): the second candle is a small "
                      "white candle with a LOWER close than day 1 (Bulkowski, identification "
                      "guidelines, bullish form).", "Bulkowski", True, "in_main",
          "C[i-3] < C[i-4]",
          "Mirror of the verified MatHold.html guideline ('The next day a small black candle has "
          "a higher close', bullish form); the bearish form is the colour-mirror (small white, "
          "lower close). Added v2 after live-page verification 2026-11-29; mirror status is "
          "stated here, not hidden. Strength gate: identification-guideline requirement.",
          "gate"),
        C("SPECIFIC", "After the bearish mat hold completes, expect a price reversal — a short "
                      "bounce right after the 5th candle before the eventual downward breakout "
                      "(Bulkowski, pp.554, 558, bullish-form page, mirrored).", "Bulkowski", True,
          "separate", "Measure C[i+1..i+3] bounce after completion (separate test)",
          "Mirror of the verified MatHold.html tidbit ('After the mat hold completes, expect a "
          "price reversal', pp.554, 558). Post-pattern note — separate test, not a WITH gate. "
          "Mirror status stated, not hidden.", "factor"),
    ],
}
for pid, new_conds in APPENDS.items():
    pats[pid]["conditions"].extend(new_conds)

# A18: keep the recorded retrace as-is, but point its notes at the contradiction entry.
a18 = pats["A18"]["conditions"][5]
a18["notes"] += (" [v2] Recorded as a contradiction/variant entry (see contradictions array); "
                 "NOT folded into the main WITH checklist — it contradicts the L1 downtrend.")

# Untestable-condition strings preserved as untestable_conditions entries (not SPECIFICs).
pats["B20"]["untestable_conditions"].append(
    "'Use candle color as the entry signal in a bull market' (Bulkowski, p.467) — a regime/entry "
    "note, not an OHLCV-testable condition as stated; listed as untested, no proxy invented.")
pats["A21"]["untestable_conditions"].append(
    "'Support and resistance zones are important to the bullish doji star' (Bulkowski, p.281) — "
    "no zone is specified; beyond the L3 proxy, not tested.")

# =====================================================================
# 5. CONTRADICTIONS (audit 8 + A15/A18 retrace + B07 retrace + C35 x2 + B16 day-3)
#    Main WITH is NOT changed to favour either side.
# =====================================================================
def contra(topic, sa_src, sa_word, sb_src, sb_word, feasible, proposal):
    return {"topic": topic,
            "side_a": {"source": sa_src, "wording": sa_word},
            "side_b": {"source": sb_src, "wording": sb_word},
            "variant_test_feasible": feasible,
            "variant_test": proposal}


CONTRADICTIONS = {
    "A08": [contra(
        "Evening Doji Star: which breakout performs best?",
        "Textbook label / contract class BEAR", "Bearish reversal after an advance.",
        "Bulkowski, Three Trading Tidbits p.329 (thepatternsite.com/EveningDojiStar.html)",
        "Evening doji star candles with upward breakouts perform well.",
        False,
        "No separate variant test needed: the main test already reports both breakout "
        "directions. Fix is chapter wording — the chapter must state that the pattern's best "
        "measured moves come when it FAILS upward, not hide it behind the bearish label.")],
    "B02": [contra(
        "Hammer confirmation: required or not?",
        "Nison, Japanese Candlestick Charting Techniques (via Nison flashcards, Brainscape; "
        "Scribd excerpt)",
        "A hanging man needs to be confirmed, while a hammer does not need it / a hammer does "
        "not need confirmation.",
        "Common trading practice (altfins.com, candlesticks.pro, capital.com, TMGM — NOT "
        "verified as Bigalow)",
        "Wait for the next candle to close above the hammer high before acting; a hammer alone "
        "is an observation, not a setup.",
        True,
        "L4 is already a separate test, so the variant exists in design: WITH-confirmation "
        "(i+1 closes above hammer high) vs WITHOUT-confirmation (trade at hammer close). Fix "
        "needed is attribution: contract L4 now records Nison's explicit contrary statement and "
        "the chapter must show both sides, not present confirmation as Nison's rule. Do NOT cite "
        "Bigalow for the confirmation side — no Bigalow source was verified.")],
    "B06": [contra(
        "Three White Soldiers: reversal or continuation?",
        "Textbook label / contract class BULL", "Bullish reversal after a decline.",
        "Bulkowski, Three Trading Tidbits p.799 (thepatternsite.com/ThreeWhiteSoldiers.html)",
        "Look for three white soldiers that appear as an upward retrace in a downward price "
        "trend. Expect the downtrend to continue.",
        True,
        "WITH-as-reversal (current: enter long on completion) vs WITH-as-retrace-continuation "
        "(enter short on completion, only when 50-bar primary trend is DOWN: C[i-1] < C[i-51] "
        "AND local up C[i-1] > C[i-11]). The two variants are mutually exclusive directions; "
        "test both, report both. The retrace tidbit is recorded here ONLY, not in main WITH.")],
    "B07": [contra(
        "Inverted Hammer near the yearly low: reversal or continuation?",
        "Textbook label / contract class BULL", "Bullish reversal after a decline.",
        "Bulkowski, Three Trading Tidbits p.361 (thepatternsite.com/HammerInv.html)",
        "Inverted hammers within a third of the yearly low often act as continuations.",
        True,
        "WITH-as-reversal (current) vs WITH-as-continuation (enter short / no long when pattern "
        "low is in the yearly-low third). Report both; the yearly-low third is the splitting "
        "variable. The yearly-low tidbit is recorded here ONLY, not in main WITH."),
        contra(
        "Inverted Hammer: retrace in an uptrend, or reversal after a decline?",
        "Textbook label / contract L1 (downtrend)", "Bullish reversal after a decline (L1: "
        "prior downtrend).",
        "Bulkowski, Three Trading Tidbits p.361 (thepatternsite.com/HammerInv.html)",
        "Pick inverted hammers as part of a downward retrace in an existing up trend.",
        True,
        "WITH-as-reversal (current L1 downtrend) vs WITH-as-retrace (primary UP "
        "C[i-1] > C[i-51] + local DOWN C[i-1] < C[i-11]). The retrace tidbit is recorded here "
        "ONLY, not in main WITH (rule-3 other-way tidbit).")],
    "B12": [contra(
        "Kicker: prior trend required or not?",
        "Nison reading (contract L1, gate, applies:true)",
        "Textbook requires a downtrend / sharp selloff first.",
        "Bulkowski identification guidelines (thepatternsite.com/KickingBull.html)",
        "Price trend leading to the pattern: none required.",
        True,
        "WITH-Nison-trend (current L1 gate) vs WITH-no-trend (drop L1, keep shape). Same class "
        "as S13, where the contract DOES record the disagreement (L1 as factor) — B12 records "
        "only the Nison side in main WITH; the Bulkowski side is recorded here.")],
    "B13": [contra(
        "Tweezer Bottom: does candle size matter?",
        "Nison (contract SPECIFIC)", "Colour and size are not part of the definition.",
        "Bulkowski, Three Trading Tidbits p.832 (thepatternsite.com/TweezersBottom.html)",
        "Select tall candles for the best performance.",
        True,
        "WITH + tall-candle filter (both candles LONG) vs WITHOUT (current). Soft contradiction: "
        "definition vs performance selection — they can coexist, but the chapter must say so "
        "explicitly; do not add tall as a silent gate. The tall tidbit is recorded here ONLY, "
        "not in main WITH.")],
    "B19": [contra(
        "Three-Line Strike (bullish): which market regime?",
        "Nison (contract L1, gate)",
        "Requires an advance / uptrend before (or formed by) the three white candles.",
        "Bulkowski, Three Trading Tidbits p.768 (thepatternsite.com/ThreeLineStrikeBull.html)",
        "Trade tall bullish three-line strike patterns in a bear market for the best performance.",
        True,
        "WITH-Nison-uptrend (current L1) vs WITH-Bulkowski-bear-market (50-bar downtrend "
        "C[i-1] < C[i-51] + tall strike candle LONG). Mutually exclusive regimes; test both, "
        "report both. The bear-market tidbit is recorded here ONLY, not in main WITH.")],
    "B20": [contra(
        "Ladder Bottom 4th candle: long upper shadow or any upper shadow?",
        "Nison (contract SPECIFIC, gate)", "Fourth candle must carry a LONG upper shadow.",
        "Bulkowski (thepatternsite.com/LadderBottom.html, config + dalalstreet summary of the book)",
        "An upper shadow is required on the 4th candle; Bulkowski explicitly does NOT require a "
        "TALL 4th-candle shadow or a tall 5th candle ('rare enough without extra filters').",
        True,
        "WITH-Nison-long-shadow (current) vs WITH-Bulkowski-any-shadow (U[i-1] > 0 only). "
        "Threshold variant; test both.")],
    "A15": [contra(
        "Advance Block: retrace in a downtrend, or reversal after an uptrend?",
        "Textbook label / contract L1 (uptrend)",
        "Bullish reversal after an advance (L1: prior uptrend).",
        "Bulkowski, Three Trading Tidbits pp.101-103 (thepatternsite.com/AdvanceBlock.html)",
        "For advance blocks that signal a reversal, look for them in an upward retracement of a "
        "downward price trend.",
        True,
        "WITH-uptrend (current L1) vs WITH-retrace-variant (primary DOWN C[i-1] < C[i-51] + "
        "local UP C[i-1] > C[i-11]). Already recorded in contract S7 notes; now also a JSON "
        "contradiction entry with a variant proposal. The retrace tidbit is recorded here ONLY, "
        "not in main WITH.")],
    "A18": [contra(
        "Stick Sandwich: retrace in an uptrend, or reversal after a downtrend?",
        "Textbook label / contract L1 (downtrend)",
        "Bullish reversal after a decline (L1: prior downtrend).",
        "Bulkowski, Three Trading Tidbits p.716 (thepatternsite.com/StickSandwich.html)",
        "Buy the stick sandwich as part of a downward retrace in an upward price trend.",
        True,
        "WITH-downtrend (current L1) vs WITH-retrace-variant (primary UP C[i-1] > C[i-51] + "
        "local DOWN C[i-1] < C[i-11]). Already recorded in contract S7 notes; now also a JSON "
        "contradiction entry with a variant proposal. The retrace tidbit is recorded here ONLY, "
        "not in main WITH.")],
    "C35": [contra(
        "White Inverted Hammer near the yearly low: reversal or continuation?",
        "Textbook label / contract class BULL", "Bullish reversal after a decline.",
        "Bulkowski, Three Trading Tidbits p.361 (thepatternsite.com/HammerInv.html)",
        "Inverted hammers within a third of the yearly low often act as continuations.",
        True,
        "WITH-as-reversal (current) vs WITH-as-continuation (enter short / no long when pattern "
        "low is in the yearly-low third). Mirror of the B07 contradiction — same page, same "
        "tidbit; C35 is the white colour-split of the inverted hammer. Recorded here ONLY, not "
        "in main WITH."),
        contra(
        "White Inverted Hammer: retrace in an uptrend, or reversal after a decline?",
        "Textbook label / contract L1 (downtrend)", "Bullish reversal after a decline (L1: "
        "prior downtrend).",
        "Bulkowski, Three Trading Tidbits p.361 (thepatternsite.com/HammerInv.html)",
        "Pick inverted hammers as part of a downward retrace in an existing up trend.",
        True,
        "WITH-as-reversal (current L1 downtrend) vs WITH-as-retrace (primary UP "
        "C[i-1] > C[i-51] + local DOWN C[i-1] < C[i-11]). Mirror of the B07 retrace variant. "
        "Recorded here ONLY, not in main WITH.")],
    "B16": [contra(
        "Mat Hold day 3: strictly descending closes, or any colour?",
        "Contract / old test (strict form)",
        "Middle candles strictly descending in close (contract/old-test form).",
        "Bulkowski, identification guidelines (thepatternsite.com/MatHold.html)",
        "Day 3 is any colour; contract/old test requires strictly descending middle closes.",
        True,
        "WITH-strict-descending (current shape) vs WITH-any-colour-day-3 (C[i-2] any colour, "
        "C[i-3]<O[i-3], C[i-1]<O[i-1]). Nison-vs-Bulkowski shape difference flagged by the audit; "
        "test as a variant if the strict form is kept. Extra contradiction beyond the audit's 8.")],
}
for pid, entries in CONTRADICTIONS.items():
    pats[pid]["contradictions"] = entries

# =====================================================================
# 1 (part) + 6. UNADDED items + no-checklist flips
# =====================================================================
pats["A06"]["unadded_audit_items"] = [
    {"item": "Trade only when the primary trend is down (mirror of B14).",
     "source": "Audit mirror-inference from B14 (Rising Three Methods); page to confirm was "
               "thepatternsite.com/Falling3Methods.html.",
     "reason_not_added": "Page fetched 2026-11-29: it has NO 'Three Trading Tidbits' section at "
                         "all (like B15 Concealing Baby Swallow). The B14 mirror does not hold. "
                         "The identification guideline ('Price trend leading to the pattern: "
                         "Downward') is already L1."},
    {"item": "Tall shadows on the last candle outperform (mirror of B14).",
     "source": "Audit mirror-inference from B14.",
     "reason_not_added": "Page fetched 2026-11-29: no tidbits section; the condition is not stated "
                         "on the page."},
    {"item": "'Volume gives performance clues' (mirror of B14).",
     "source": "Audit mirror-inference from B14.",
     "reason_not_added": "Page fetched 2026-11-29: no tidbits section and no volume statement on "
                         "the page. L2 stays applies:false."},
]
pats["C12"]["unadded_audit_items"] = [
    {"item": "Rickshaw man candles within a third of the yearly low usually perform best "
             "(Bulkowski, pp.628-630).",
     "source": "Contract bundle C12[5]; verified against the live page "
               "(thepatternsite.com/RickshawMan.html) 2026-11-29.",
     "reason_not_added": "Task rule 6: only C12 stays checklist-free (audit PASS verdict). The "
                         "yearly-low tidbit is testable under the S1 proxy, but per the task rule "
                         "C12 keeps has_textbook_checklist=false and WITH = WITHOUT. Coordinator to "
                         "decide whether to promote it — the same precedent that promoted the "
                         "other yearly-third tidbits would apply."},
]

NEW_CHECKLIST_SUMMARIES = {
    "A04": "Checklist (v2): within a third of the yearly low performs best + within a third of "
           "the yearly high acts as continuation + breakouts below the 50-bar EMA work best; "
           "confirm with a close above the pattern top (separate test).",
    "A05": "Checklist (v2): within a third of the yearly low performs best; confirm with a close "
           "below the pattern bottom (separate test).",
    "C11": "Checklist (v2): within a third of the yearly low performs best + shadows taller than "
           "the median move 50% farther; no confirmation test (NEUT).",
    "C17": "Checklist (v2): volume above the 20-bar median (L2) + within a third of the yearly "
           "low performs best + within a third of the yearly high acts as continuation; confirm "
           "with a close above the pattern top (separate test).",
    "C18": "Checklist (v2): within a third of the yearly low performs best + taller than the "
           "median moves ~50% farther + within a third of the yearly high acts as continuation; "
           "confirm with a close above the pattern top (separate test).",
    "C19": "Checklist (v2): within a third of the yearly low performs best + breakouts below the "
           "50-bar EMA outperform; confirm with a close below the pattern bottom (separate test).",
    "C20": "Checklist (v2): within a third of the yearly low performs best + tall upper shadows "
           "outperform; confirm with a close below the pattern bottom (separate test).",
    "C29": "Checklist (v2): within a third of the yearly low performs best + breakouts below the "
           "50-bar EMA outperform; no confirmation test (NEUT).",
    "C30": "Checklist (v2): within a third of the yearly low performs best + taller than the "
           "median moves almost twice as far + breakouts below the 50-bar EMA outperform; "
           "confirm with a close above the pattern top (separate test).",
    "C31": "Checklist (v2): within a third of the yearly low performs best (+ upward breakouts "
           "that reverse a downtrend do well — separate breakdown); confirm with a close below "
           "the pattern bottom (separate test).",
}
for pid, summary in NEW_CHECKLIST_SUMMARIES.items():
    p = pats[pid]
    assert p["has_textbook_checklist"] is False, pid
    p["has_textbook_checklist"] = True
    p["checklist_summary"] = summary

# =====================================================================
# 7. Stable ids + conditions_by_setter
# =====================================================================
for p in contract["patterns"]:
    for n, c in enumerate(p["conditions"], start=1):
        c["id"] = f"{p['id']}-C{n}"
    by_setter = {}
    for c in p["conditions"]:
        by_setter.setdefault(c["set_by"], []).append(c["id"])
    p["conditions_by_setter"] = by_setter

# =====================================================================
# 8. Regenerate the checklist from the updated contract (builder rules).
# =====================================================================
NEW_OVERRIDES = dict(OVERRIDES)
# New applies:true in_main SPECIFICs get rule = their exact proxy.
# (Needed because build_checklist's A01/A03 special case would otherwise
#  return the L1 magnitude leg for any proxied SPECIFIC in A01/A03.)
new_checklist = []
n_impl = n_not = 0
old_codes = {e["id"]: {s["code"] for s in e["with_specific"]} for e in old_checklist}
for p in contract["patterns"]:
    has = p["has_textbook_checklist"]
    if has:
        layers = [c["layer"] for c in p["conditions"]
                  if c["layer"] in ("L1", "L2", "L3") and c["applies"]
                  and c["testable"] == "in_main"]
        spec_entries = [c for c in p["conditions"]
                        if c["layer"] == "SPECIFIC" and c["applies"]]
    else:
        layers, spec_entries = [], []
    with_specific = []
    for n, c in enumerate(spec_entries, start=1):
        code = f"{p['id']}-S{n}"
        rule, impl, reason = specific_rule(p, c)
        if code in NEW_OVERRIDES:
            rule, impl, reason = NEW_OVERRIDES[code]
        elif code not in old_codes.get(p["id"], set()) and impl and c.get("proxy"):
            # NEW code only: rule = its exact proxy. (Pre-existing codes keep
            # their v1 rule byte-for-byte, including the A01/A03 magnitude-leg
            # special case in build_checklist.)
            rule = c["proxy"]
        with_specific.append({"code": code, "rule": rule if impl else None,
                              "implementable": impl,
                              "reason_if_not": None if impl else reason})
        if impl:
            n_impl += 1
        else:
            n_not += 1
    conf_sep = any(c["layer"] == "L4" and c["applies"] for c in p["conditions"]) or \
        any(c["layer"] == "SPECIFIC" and c["applies"] and c["testable"] == "separate"
            for c in p["conditions"])
    new_checklist.append({"id": p["id"], "name": p["name"], "class": p["class"],
                          "direction": p["direction"],
                          "neut": p["direction"] == "none",
                          "has_textbook_checklist": has, "with_layers": layers,
                          "with_specific": with_specific,
                          "confirmation_separate": conf_sep})

json.dump(contract, open(BASE / "v2-conditions.json", "w"), indent=2, ensure_ascii=False)
json.dump(new_checklist, open(BASE / "v2-conditions-checklist.json", "w"), indent=2,
          ensure_ascii=False)

# =====================================================================
# Verification
# =====================================================================
from collections import Counter
total = sum(len(p["conditions"]) for p in contract["patterns"])
print("total conditions v2:", total, "(v1 612)")
print("gates/factors:", Counter(c["strength"] for p in contract["patterns"]
                                for c in p["conditions"]))
print("applies/testable:", Counter((c["applies"], c["testable"])
                                   for p in contract["patterns"]
                                   for c in p["conditions"]))
print("patterns with contradictions:", sum(1 for p in contract["patterns"]
                                           if "contradictions" in p),
      "entries:", sum(len(p.get("contradictions", [])) for p in contract["patterns"]))
print("patterns with checklist:", sum(1 for e in new_checklist
                                      if e["has_textbook_checklist"]))
print("checklist entries:", sum(len(e["with_specific"]) for e in new_checklist),
      "implementable:", n_impl, "not:", n_not)
print("patterns with unadded items:", [p["id"] for p in contract["patterns"]
                                       if "unadded_audit_items" in p])
# Stability: every v1 checklist code must keep the same rule.
old_map = {e["id"]: {s["code"]: s for s in e["with_specific"]} for e in old_checklist}
new_map = {e["id"]: {s["code"]: s for s in e["with_specific"]} for e in new_checklist}
changed, missing = [], []
for pid, codes in old_map.items():
    for code, s in codes.items():
        ns = new_map[pid].get(code)
        if ns is None:
            missing.append(code)
        elif (ns["rule"], ns["implementable"]) != (s["rule"], s["implementable"]):
            changed.append((code, s, ns))
print("pre-existing checklist codes changed:", changed)
print("pre-existing checklist codes missing:", missing)
# No condition text dropped: every v1 condition text must still exist verbatim,
# EXCEPT the bundled texts replaced by splits (their sub-wordings live on as
# new single-item condition texts).
v1 = json.load(open(BASE / "v2-conditions-v1.json"))
v1_texts = Counter(c["condition"] for p in v1["patterns"] for c in p["conditions"])
v2_texts = Counter(c["condition"] for p in contract["patterns"] for c in p["conditions"])
v1pats = {p["id"]: p for p in v1["patterns"]}
expected_dropped = Counter()
for pid, idxmap in SPLITS.items():
    for idx in idxmap:
        expected_dropped[v1pats[pid]["conditions"][idx]["condition"]] += 1
dropped = {t: n for t, n in v1_texts.items() if v2_texts.get(t, 0) < n}
unexpected = {t: (n, expected_dropped.get(t, 0)) for t, n in dropped.items()
              if v2_texts.get(t, 0) + expected_dropped.get(t, 0) < n}
print("v1 condition texts replaced by splits (expected):", len(dropped))
print("UNEXPECTED drops (should be {}):", unexpected)
# ids unique per pattern
for p in contract["patterns"]:
    ids = [c["id"] for c in p["conditions"]]
    assert len(ids) == len(set(ids)), p["id"]
    assert set(p["conditions_by_setter"].keys()) == {c["set_by"] for c in p["conditions"]}
print("ids unique + conditions_by_setter consistent: OK")
