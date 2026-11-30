#!/usr/bin/env python3
"""B21 chapter patcher: patches B01-B21 chapters (except B15 control) with
v2.1 tables, v2.1 checklist text, contradiction/variant paragraphs, and
updated winner/loser captions from the (possibly replaced) charts.
All condition text comes from the contract file (v2-conditions.json) and the
checklist file — nothing is paraphrased from memory. Variant numbers come
from results_v2_variants.json at render time.
Rebuilt 2026-11-29 after a VM restart wiped /tmp; lives in the goal's
hidden_files/v2-charts/ so it survives restarts."""
import sys, os, json, re

CHARTS = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
sys.path.insert(0, CHARTS)
import b21lib

CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
TABLES = json.load(open(os.path.join(HIDDEN, "v2-results", "v2-chapter-tables-v2.json")))["patterns"]
TABLES_V1 = json.load(open(os.path.join(HIDDEN, "v2-results", "v2-chapter-tables.json")))["patterns"]
VARIANTS = json.load(open(os.path.join(HIDDEN, "v2-results", "results_v2_variants.json")))["variants"]
MANIFEST = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.json")))}
ORIG_MAN = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.orig.json")))}
POOL2 = json.load(open(os.path.join(HIDDEN, "v2-results", "results_v2_pooled.json")))["patterns"]
POOL21 = json.load(open(os.path.join(HIDDEN, "v2-results", "results_v2p1_pooled.json")))["patterns"]
CH_DIR = os.path.join(HIDDEN, "v2-manuscript", "chapters")
BANNED = ["scanner", "$100k", "100k", "Gate.io", "Binance", "25/100/124/76 coins",
          "25 coins", "100 coins", "124 coins", "76 coins"]
TF_ORDER = ["15m", "1h", "4h", "12h", "1d", "3d"]
TF_LABEL = {"15m": "15-minute", "1h": "1-hour", "4h": "4-hour", "12h": "12-hour",
            "1d": "daily", "3d": "3-day"}
PIDS = [f"B{i:02d}" for i in range(1, 22)]
V21_PIDS = ["B02", "B10", "B13", "B21"]

def conds(pid):
    out = []
    for i, c in enumerate(CONTRACT[pid]["conditions"]):
        out.append({"num": i + 1, "id": c["id"], "layer": c["layer"], "text": c["condition"],
                    "setter": c["set_by"], "strength": c["strength"],
                    "testable": c["testable"], "applies": c["applies"]})
    return out

def spec_map(pid):
    """Checklist S-code -> contract condition (positional among SPECIFICs)."""
    specs = [c for c in conds(pid) if c["layer"] == "SPECIFIC"]
    assert len(specs) == len(CHECKLIST[pid]["with_specific"]), pid
    return {f"{pid}-S{k+1}": specs[k] for k in range(len(specs))}

def layer_cond(pid, layer):
    for c in conds(pid):
        if c["layer"] == layer:
            return c
    return None

def in_main_count(pid):
    return len(CHECKLIST[pid]["with_layers"]) + sum(
        1 for s in CHECKLIST[pid]["with_specific"] if s["implementable"])

def compress_ranges(nums):
    nums = sorted(nums)
    out, start, prev = [], nums[0], nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            out.append((start, prev)); start = prev = n
    out.append((start, prev))
    return ", ".join(f"{a}–{b}" if a != b else f"{a}" for a, b in out)

def clean_phrase(text):
    """Caption-length phrase from a contract condition text: strip
    parentheticals and trailing formulas, first sentence, cap length."""
    t = re.sub(r"\([^)]*\)", "", text).strip()
    t = t.split(":")[0].strip()
    t = t.split(".")[0].strip()
    if len(t) > 110:
        cut = t.find(", ", 50)
        if cut > 0:
            t = t[:cut]
    t = re.sub(r"\s+", " ", t).strip(" .")
    return t[0].lower() + t[1:] if t else t

def short_phrase(pid, tag):
    if tag in ("L1", "L2", "L3", "L4"):
        c = layer_cond(pid, tag)
        return clean_phrase(c["text"]) if c else tag
    sm = spec_map(pid)
    if tag in sm:
        return clean_phrase(sm[tag]["text"])
    return tag

def cond_status(pid, c, cs):
    """In-main status, with the CHECKLIST as the authority for specifics
    (the contract's testable flag is stale for v2.1 variant arms)."""
    if not c["applies"]:
        return "not_applicable"
    if c["layer"] in ("L1", "L2", "L3", "L4"):
        if c["layer"] in CHECKLIST[pid]["with_layers"]:
            return "in_main"
        if c["testable"] == "separate":
            return "separate"
        return "untestable"
    specs = [x for x in cs if x["layer"] == "SPECIFIC"]
    idx = specs.index(c)
    s = CHECKLIST[pid]["with_specific"][idx]
    if s["implementable"]:
        return "in_main"
    if "variant" in (s.get("reason_if_not") or "").lower():
        return "variant_only"
    return "untestable"

def status_note(pid, c, cs):
    st = cond_status(pid, c, cs)
    if st == "not_applicable":
        return "; does not apply to this pattern"
    if st == "separate":
        return "; tested separately, not in the WITH test"
    if st == "variant_only":
        return "; tested as a variant arm only, not in the WITH test"
    if st == "untestable":
        return "; not testable as written"
    return ""

LAYER_NAMES = {"L1": "prior-trend", "L2": "volume", "L3": "location", "L4": "confirmation"}

def layer_status_line(pid, layer):
    cs = conds(pid)
    c = layer_cond(pid, layer)
    if c is None:
        return None
    st = cond_status(pid, c, cs)
    name = LAYER_NAMES[layer]
    if st == "not_applicable":
        if layer == "L1":
            return "No prior-trend condition applies to this pattern: the textbook sets no requirement about the trend before it."
        if layer == "L2":
            return "Volume is not part of the textbook checklist for this pattern: no volume condition was found in the sources checked."
        if layer == "L3":
            return "No location condition applies to this pattern: the textbook sets no requirement about where it forms."
        return "No separate confirmation condition applies: the final candle of the pattern is itself the confirmation."
    if st == "in_main":
        return f"The {name} condition (condition {c['num']}) is part of the WITH test below."
    if st == "separate":
        return f"The {name} condition (condition {c['num']}) is tested separately, not in the WITH test below."
    if st == "variant_only":
        return f"The {name} condition (condition {c['num']}) is tested as a variant arm only, not in the WITH test below."
    return f"The {name} condition (condition {c['num']}) could not be tested as written."

def vwin(pid, arm):
    g = VARIANTS[pid]["arms"][arm]["pooled"]["global"]
    w = None if g["win"] is None else round(g["win"] * 100, 2)
    return w, g["n_minus_ties"], round(g["base"] * 100, 2)

# ------------------------------------------------------- disagreement notes
def disagree(pid):
    if pid == "B02":
        w, n, b = vwin("B02", "bearish_hammer_at_high")
        return ("The sources disagree twice on the hammer. First, on confirmation: Nison says a hammer does not need confirmation, while common trading practice says to wait for the next candle to close above the hammer high before acting. The confirmation condition is therefore tested separately, not in the WITH test, and it is not Nison's requirement — no source was verified that would let it be credited to Bigalow. Second, on the yearly high: Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — hammers within a third of the yearly high frequently act as reversals — was tested as a separate variant arm entering short. It won "
                f"{w:.2f}% of the time it fell (n={n:,}) against a base rate of {b:.2f}% for falling, so the reversal reading loses and the yearly-low reading stands.")
    if pid == "B06":
        wr, nr, br = vwin("B06", "long_reversal")
        ws, ns, bs = vwin("B06", "short_retrace_pure")
        return ("The textbook label says bullish reversal after a decline, but Bulkowski's tidbit says to look for three white soldiers that appear as an upward retrace in a downward price trend — and to expect the downtrend to continue. Both readings were tested. As a reversal, entering long, the full checklist won "
                f"{wr:.2f}% (n={nr}) against a base rate of {br:.2f}%. As a retrace, entering short only when the 50-bar trend is down, it won {ws:.2f}% of the time it fell (n={ns}) against a base rate of {bs:.2f}% for falling. The retrace reading wins on the larger sample, but the reversal arm has only {nr} cases, so neither reading is claimable; the WITH test above keeps the reversal reading.")
    if pid == "B07":
        wr, nr, br = vwin("B07", "yearlylow_reversal")
        wc, nc, bc = vwin("B07", "yearlylow_continuation")
        wv, nv, bv = vwin("B07", "retrace_variant")
        wfull, nfull, _ = vwin("B07", "retrace_reversal")
        return ("The textbook label says bullish reversal after a decline, but Bulkowski says inverted hammers within a third of the yearly low often act as continuations — and, separately, that they should be picked as part of a downward retrace in an existing uptrend. Both disagreements were tested. On the yearly low, the reversal reading won "
                f"{wr:.2f}% (n={nr:,}) against a base rate of {br:.2f}%, while the continuation reading won {wc:.2f}% of the time it fell (n={nc:,}) against {bc:.2f}% — the reversal reading wins. On the retrace, the retrace arm won {wv:.2f}% (n={nv:,}) against the reversal WITH figure of {wfull:.2f}% (n={nfull:,}) — the reversal reading beats the retrace reading too.")
    if pid == "B10":
        w, n, b = vwin("B10", "bearish_three_inside_up_at_high")
        return ("Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — three inside up patterns within a third of the yearly high tend to act as reversals most often — was tested as a separate variant arm entering short. It won "
                f"{w:.2f}% of the time it fell (n={n}) against a base rate of {b:.2f}% for falling, so the reversal reading loses; the sample is thin, but it points the same way as the main test.")
    if pid == "B12":
        wt, nt, bt = vwin("B12", "with_trend")
        wn, nn, _ = vwin("B12", "no_trend")
        return ("Nison requires a downtrend first; Bulkowski's identification guidelines say no trend is required. Both were tested, and it is a dead heat: with the trend gate the full checklist won "
                f"{wt:.2f}% (n={nt:,}), without it {wn:.2f}% (n={nn:,}) — a difference of {abs(wt-wn):.2f} percentage points. The trend requirement neither helps nor hurts, so the WITH test above keeps it.")
    if pid == "B13":
        wd, nd, bd = vwin("B13", "definition")
        wt, nt, _ = vwin("B13", "tall_selection")
        wh, nh, bh = vwin("B13", "bearish_tweezer_bottom_at_high")
        return ("The sources disagree twice on the tweezer bottom. First, on size: Nison says colour and size are not part of the definition, while Bulkowski says to select tall candles for the best performance. Both were tested and both are untestable — the definition arm has "
                f"{nd} cases ({wd:.2f}% up) and the tall arm {nt} case ({wt:.2f}% up) — so the WITH test above does not filter on size. Second, on the yearly high: Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — tweezer bottoms within a third of the yearly high tend to act as reversals — was tested as a separate variant arm entering short. It won {wh:.2f}% of the time it fell (n={nh:,}) against a base rate of {bh:.2f}% for falling, so the reversal reading loses.")
    if pid == "B16":
        ws, ns, _ = vwin("B16", "strict_descending")
        wa, na, _ = vwin("B16", "any_colour_day3")
        return ("The contract and the old test require the middle candles to close strictly lower one after another; Bulkowski's identification guidelines say day 3 is any colour. Both forms were tested and both are untestable — the strict form has "
                f"{ns} case ({ws:.2f}% up) and the any-colour form {na} cases ({wa:.2f}% up) — so the WITH test above keeps the strict form.")
    if pid == "B19":
        wu, nu, bu = vwin("B19", "uptrend")
        wb, nb, _ = vwin("B19", "bear_market")
        return ("Nison requires an advance before the pattern; Bulkowski says to trade tall bullish three-line strikes in a bear market for the best performance. Both regimes were tested. In an uptrend the full checklist won "
                f"{wu:.2f}% (n={nu}), in a bear market {wb:.2f}% (n={nb}). The bear market looks better by {wb-wu:.2f} percentage points, but on {nb} cases that is not claimable, so the WITH test above keeps the uptrend.")
    if pid == "B20":
        wl, nl, bl = vwin("B20", "long_shadow")
        wa, na, _ = vwin("B20", "any_shadow")
        return ("Nison requires a long upper shadow on the fourth candle; Bulkowski requires an upper shadow but explicitly does not require it to be tall. Both were tested and there is no difference: the long-shadow arm won "
                f"{wl:.2f}% (n={nl:,}) and the any-shadow arm {wa:.2f}% (n={na:,}), both below the base rate of {bl:.2f}%. No threshold for 'long' is stated in the sources, so the long arm uses the contract's own proxy — the fourth candle's upper shadow above the median upper shadow of the prior 20 bars.")
    if pid == "B21":
        w, n, b = vwin("B21", "bearish_meeting_lines_at_high")
        return ("Bulkowski's yearly-low reading stays in the main WITH test, but his yearly-high reading — reversals occur most often within a third of the yearly high in a bull market — was tested as a separate variant arm entering short. It has a single case, which went up, so it won "
                f"{w:.2f}% of the time it fell (n={n}) against a base rate of {b:.2f}% for falling. That is untestable, and the one case weakly favours the retrace reading over the reversal reading.")
    return None

# ------------------------------------------------------- checklist section
def render_checklist(pid, old_test_para):
    cs = conds(pid)
    setters = []
    for c in cs:
        if c["setter"] not in setters:
            setters.append(c["setter"])
    cbs = CONTRACT[pid]["conditions_by_setter"]
    group_parts = []
    for s in setters:
        nums = [c["num"] for c in cs if c["setter"] == s]
        group_parts.append(f"{s} set condition{'s' if len(nums) > 1 else ''} {compress_ranges(nums)}")
    lines = ["### The checklist", "",
             "Before this pattern counts, the textbooks say the following must also be true. Each item is marked Gate — the textbook states it as required — or Factor — the textbook states it helps, without making it a requirement.",
             "",
             "The conditions come from " + ("; ".join(group_parts)) + ".",
             ""]
    for c in cs:
        lines.append(f"- **{c['text']}** ({c['strength'].capitalize()}, {c['setter']}{status_note(pid, c, cs)})")
    lines.append("")
    n_in = in_main_count(pid)
    lines.append(f"The WITH test below uses the full combined non-contradictory checklist: the shape plus all {n_in} in-main conditions above, all required at once.")
    if CONTRACT[pid].get("contradictions"):
        lines.append("Where the sources disagreed, the WITH test follows the side recorded in the main checklist above, and the other side is tested as a separate variant arm (see the note below).")
    lines.append("")
    for layer in ("L1", "L2", "L3", "L4"):
        s = layer_status_line(pid, layer)
        if s:
            lines.append(s)
    lines.append("")
    # untestable wording: contract's untestable_conditions first, then any
    # non-implementable specific not already covered by those items.
    sm = spec_map(pid)
    covered = " ".join(CONTRACT[pid].get("untestable_conditions") or []).lower()
    untest = list(CONTRACT[pid].get("untestable_conditions") or [])
    variant_notes = []
    for s in CHECKLIST[pid]["with_specific"]:
        if s["implementable"]:
            continue
        phrase = clean_phrase(sm[s["code"]]["text"])
        reason = (s.get("reason_if_not") or "no binary threshold stated in the sources checked").rstrip(".")
        if "variant" in reason.lower():
            reason = reason.replace(" (see contract variant_arms)", "")
            variant_notes.append(f"'{phrase}' is not part of the WITH test — {reason}.")
        elif phrase.lower()[:40] not in covered:
            untest.append(f"'{phrase}' — {reason}")
    if untest:
        lines.append("Some textbook wording could not be tested at all: " + "; ".join(u.rstrip(".") for u in untest) + ".")
        lines.append("")
    for vn in variant_notes:
        lines.append(vn)
        lines.append("")
    if old_test_para:
        lines.append(old_test_para)
        lines.append("")
    d = disagree(pid)
    if d:
        lines.append("**Where the sources disagree.** " + d)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

# ------------------------------------------------------- table block
def fmt_pct(v):
    return "—" if v is None else f"{v:.2f}%"

def render_table(pid):
    cells = TABLES[pid]["cells"]
    rows = [("I", "Pooled", "All coins", "I_pooled_global_without", "II_pooled_global_full")]
    roman = {"15m": "II", "1h": "III", "4h": "IV", "12h": "V", "1d": "VI", "3d": "VII"}
    for tf in TF_ORDER:
        rows.append((roman[tf], tf, "All coins", f"{tf}_global_without", f"{tf}_global_full"))
        rows.append(("", tf, "Bitcoin only", f"{tf}_btc_without", f"{tf}_btc_full"))
    out = ["| Row | Timeframe | Scope | Without win% | Without base% | Without n | With win% | With base% | With n |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r, tf, scope, wk, fk in rows:
        w, f = cells[wk], cells[fk]
        out.append(f"| {r} | {tf} | {scope} | {fmt_pct(w['win_pct'])} | {w['base_pct']:.2f}% | {w['n']} | {fmt_pct(f['win_pct'])} | {f['base_pct']:.2f}% | {f['n']} |")
    out.append("")
    g = TABLES[pid]["gates_note"]["pooled_with_gates"]["global"]
    out.append(f"For reference, the pooled figure using only the gate conditions was {g['win_pct']:.2f}% (base {g['base_pct']:.2f}%, n={g['n']}).")
    out.append("")
    # thin cells, table order
    thin = []
    order = [("Pooled", "All coins", "Without", "I_pooled_global_without"),
             ("Pooled", "All coins", "With", "II_pooled_global_full")]
    for tf in TF_ORDER:
        order += [(tf, "All coins", "Without", f"{tf}_global_without"),
                  (tf, "All coins", "With", f"{tf}_global_full"),
                  (tf, "Bitcoin only", "Without", f"{tf}_btc_without"),
                  (tf, "Bitcoin only", "With", f"{tf}_btc_full")]
    for tf, scope, arm, key in order:
        if cells[key]["n"] < 100:
            thin.append(f"{tf} {scope} {arm} (n={cells[key]['n']})")
    if thin:
        out.append("Cells with n below 100 are not claimable: " + "; ".join(thin) + ".")
    else:
        out.append("No cell in the table rests on fewer than 100 cases, so every row above can be read at face value.")
    out.append("")
    pw, pf = cells["I_pooled_global_without"], cells["II_pooled_global_full"]
    d = pf["win_pct"] - pw["win_pct"] if (pf["win_pct"] is not None and pw["win_pct"] is not None) else None
    base = pf["base_pct"]
    verb = "helped" if d is not None and d > 0 else ("hurt" if d is not None and d < 0 else "left unchanged")
    ab = "above" if (pf["win_pct"] is not None and pf["win_pct"] >= base) else "below"
    dz = abs(pf["win_pct"] - base) if pf["win_pct"] is not None else 0
    if pf["win_pct"] is None:
        out.append(f"Pooled across all coins, the full checklist has no cases at all (n={pf['n']}), so there is no pooled WITH figure to compare — the table above is the evidence, and no claim can rest on it.")
    else:
        out.append(f"Pooled across all coins, the full checklist won {pf['win_pct']:.2f}%, against {pw['win_pct']:.2f}% without it — a difference of {d:+.2f} percentage points — and against a base rate of {base:.2f}%. So the checklist {verb} pooled, and with the checklist the pattern sat {dz:.2f} percentage points {ab} the base rate.")
    beats, trails, nocase = [], [], []
    for tf in TF_ORDER:
        w, f = cells[f"{tf}_global_without"], cells[f"{tf}_global_full"]
        if f["win_pct"] is None:
            nocase.append(tf)
        elif f["win_pct"] > w["win_pct"]:
            beats.append(f"{tf} (+{f['win_pct']-w['win_pct']:.2f}pp, n={f['n']})")
        elif f["win_pct"] < w["win_pct"]:
            trails.append(f"{tf} ({f['win_pct']-w['win_pct']:.2f}pp, n={f['n']})")
    beat_s = ", ".join(beats) if beats else "none"
    trail_s = ", ".join(trails) if trails else "none"
    s = f"Across timeframes (all coins), WITH beat WITHOUT at {beat_s}, and trailed at {trail_s}."
    if nocase:
        s += f" At {', '.join(nocase)} there were no WITH cases."
    out.append(s)
    n = pf["n"]
    if pf["win_pct"] is None or n < 100:
        out.append(f"With only {n} pooled WITH cases the pattern is nearly untestable: the table above is the evidence, and no claim can rest on it.")
    elif d is not None and abs(d) < 1:
        size = "large" if n >= 1000 else "small"
        out.append(f"With {n:,} pooled WITH cases the sample is {size}, but the difference is under a point, so the honest reading is that the checklist changes almost nothing here — and the pattern still sits {ab} the base rate with the checklist.")
    elif d is not None and d >= 1 and pf["win_pct"] >= base:
        out.append(f"With {n:,} pooled WITH cases the checklist gives a small edge here: WITH beats WITHOUT by {d:.2f} points and sits above the base rate — but the edge is thin, and the pooled row double-counts one move at up to six timeframes.")
    elif d is not None and d >= 1:
        out.append(f"With {n:,} pooled WITH cases the checklist helps, by {d:.2f} points — but WITH still sits below the base rate, so following the checklist is better than ignoring it and still worse than guessing up every time.")
    elif d is not None and d <= -1 and pf["win_pct"] < base:
        out.append(f"With {n:,} pooled WITH cases the checklist hurts here: WITH trails WITHOUT by {abs(d):.2f} points and sits below the base rate.")
    elif d is not None and d <= -1:
        out.append(f"With {n:,} pooled WITH cases the checklist hurts, by {abs(d):.2f} points — though WITH still sits above the base rate.")
    if pid == "B17":
        d15 = cells["15m_global_full"]["win_pct"] - cells["15m_global_without"]["win_pct"]
        d1h = cells["1h_global_full"]["win_pct"] - cells["1h_global_without"]["win_pct"]
        small = [tf for tf in ("4h", "12h", "1d", "3d") if cells[f"{tf}_global_full"]["n"] <= 15]
        out.append(f"The pooled gain rests mostly on the 15-minute timeframe ({d15:+.2f}pp); the 1-hour arm got worse with the checklist ({d1h:+.2f}pp), and the {', '.join(small)} arms have 15 or fewer WITH cases each.")
    return "\n".join(out) + "\n"

# ------------------------------------------------------- examples block
def render_examples(pid):
    m = MANIFEST[pid]
    pool = POOL21 if pid in V21_PIDS else POOL2
    lines = ["### Three real examples", ""]
    for slot, label in (("winner1", "winner 1"), ("winner2", "winner 2")):
        e = m.get(slot)
        if e is None:
            f = pool[pid]["pooled"]["global"]["full"]
            nn, pos = f["n_minus_ties"], f["pos"]
            lines.append(f"No winning example with the full checklist exists in the data: the checklist leaves only {nn} pooled WITH case{'s' if nn != 1 else ''}, of which {pos} rose over the next four candles. The chart is omitted rather than invented; the table above is the evidence.")
            lines.append("")
            continue
        phrases = ", ".join(short_phrase(pid, t) for t in e.get("conditions_met", []))
        lines.append(f"![{pid} {label}](../v2-charts/{pid}/{slot}.png)")
        lines.append(f"*{e['coin']}, {e['tf']} candles, {e['date_utc']} UTC. Checklist met: {phrases}. Price rose +{e['outcome_4bar_pct']:.2f}% over the next four candles.*")
        lines.append("")
    e = m.get("loser")
    if e is not None:
        phrases = ", ".join(short_phrase(pid, t) for t in e.get("conditions_failed", []))
        lines.append(f"![{pid} loser](../v2-charts/{pid}/loser.png)")
        lines.append(f"*{e['coin']}, {e['tf']} candles, {e['date_utc']} UTC. Checklist not met — failed: {phrases}. Price fell {e['outcome_4bar_pct']:.2f}% over the next four candles.*")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

# ------------------------------------------------------- caveats + main
def patch_caveats(text, pid):
    cells = TABLES[pid]["cells"]
    pf = cells["II_pooled_global_full"]
    new_head = (f"The table's headline is the pooled WITH figure: {pf['win_pct']:.2f}% "
                f"against a base rate of {pf['base_pct']:.2f}% (n={pf['n']}).")
    text2, n1 = re.subn(r"The table's headline is the pooled WITH figure: [\d.]+% against a base rate of [\d.]+% \(n=\d+\)\.",
                        new_head, text)
    assert n1 == 1, f"{pid}: headline bullet not found"
    thin_tfs = [tf for tf in TF_ORDER if cells[f"{tf}_global_full"]["n"] < 100]
    if not thin_tfs:
        new_thin = ("- The WITH rows at every timeframe rest on at least 100 cases, but most Bitcoin-only cells are far smaller "
                    "— do not read the Bitcoin-only rows as evidence on their own.")
    elif len(thin_tfs) == 6:
        new_thin = ("- Small samples: the WITH rows at every timeframe rest on fewer than 100 cases, and most Bitcoin-only cells "
                    "are smaller still. Do not read a single timeframe's percentage as evidence on its own.")
    else:
        new_thin = (f"- Small samples: the WITH rows at {', '.join(thin_tfs)} each rest on fewer than 100 cases, and most "
                    "Bitcoin-only cells are smaller still. Do not read a single timeframe's percentage as evidence on its own.")
    text2, n2 = re.subn(r"^- (The WITH rows at every timeframe rest on at least 100 cases|Small samples: the WITH rows at .+? each rest on fewer than 100 cases|Small samples: the WITH rows at every timeframe rest on fewer than 100 cases).*$",
                        new_thin, text2, flags=re.M)
    assert n2 == 1, f"{pid}: thin-sample bullet not found"
    if CONTRACT[pid].get("contradictions"):
        text2, n3 = re.subn(r"^- No definition discrepancy was recorded for this pattern beyond the untestable items above\..*$",
                            "- The sources disagree on this pattern — see the note in the checklist section above. The disagreement is part of the result, not a footnote to it.",
                            text2, flags=re.M)
        if n3 != 1:
            print(f"  NOTE {pid}: discrepancy bullet not found (n3={n3}) — check manually")
    return text2

def extract_old_test(text):
    m = re.search(r"### The checklist\n(.*?)\n### Without vs with the checklist", text, flags=re.S)
    if not m:
        return None
    section = m.group(1)
    for para in section.split("\n\n"):
        if "old test" in para.lower() or "earlier shape-only test" in para.lower():
            return para.strip()
    return None

def patch_chapter(pid, dry_run=False):
    path = os.path.join(CH_DIR, f"{pid}.md")
    text = open(path).read()
    before_wc = len(text.split())
    old_para = extract_old_test(text)
    assert old_para, f"{pid}: old-test paragraph not found"
    # checklist section
    new_text, n = re.subn(r"### The checklist\n.*?\n(?=### Without vs with the checklist)",
                          render_checklist(pid, old_para) + "\n", text, flags=re.S)
    assert n == 1, f"{pid}: checklist section replace failed"
    text = new_text
    # table block
    new_text, n = re.subn(r"\| Row \|.*?\n(?=### Why traders believe it)",
                          render_table(pid) + "\n", text, flags=re.S)
    assert n == 1, f"{pid}: table block replace failed"
    text = new_text
    # examples block
    new_text, n = re.subn(r"### Three real examples\n.*?\n(?=### Caveats)",
                          render_examples(pid) + "\n", text, flags=re.S)
    assert n == 1, f"{pid}: examples block replace failed"
    text = new_text
    # caveats
    text = patch_caveats(text, pid)
    # banned words
    low = text.lower()
    for b in BANNED:
        assert b.lower() not in low, f"{pid}: banned word present: {b!r}"
    after_wc = len(text.split())
    if not dry_run:
        open(path, "w").write(text)
    return before_wc, after_wc

def main():
    dry = "--dry-run" in sys.argv
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--pattern="):
            only = a.split("=", 1)[1]
    report = {}
    for pid in PIDS:
        if only and pid != only:
            continue
        if pid == "B15":
            if MANIFEST["B15"] == ORIG_MAN["B15"]:
                print("B15: skipped (control, charts unchanged)")
                report["B15"] = {"skipped": True}
                continue
            print("B15: charts changed — patching")
        try:
            bw, aw = patch_chapter(pid, dry_run=dry)
            print(f"{pid}: {'DRY-RUN ' if dry else ''}patched {bw} -> {aw} words")
            report[pid] = {"before_wc": bw, "after_wc": aw}
        except Exception as e:
            print(f"{pid}: FAILED — {e}")
            report[pid] = {"error": str(e)}
    if not dry:
        json.dump(report, open(os.path.join(CHARTS, "b21_patch_report.json"), "w"), indent=1)
        tot = sum(r.get("after_wc", 0) for r in report.values())
        print(f"TOTAL patched words: {tot}")

if __name__ == "__main__":
    main()
