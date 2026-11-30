#!/usr/bin/env python3
"""Generate FEATURES-v2.md: per re-run pattern, every NEW v2.1 term feature
with its source condition (layer + set_by), and every v2.1 condition
EXCLUDED from the ML with its reason.

Sources: v2.1 checklist + v2.1 contract (set_by/strength via proxy match,
index fallback) + v1 term columns from the v1 npz tables + the new
columns from ml_extract_v2.SPECS.
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
FEAT = os.path.join(HERE, "ml_features")
sys.path.insert(0, HERE)
import ml_extract_v2 as X2

V21 = X2.V21
V1 = X2.V1
CONT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
RERUN = X2.RERUN
ZERO_NEW = set(X2.ZERO_NEW)

def set_by_strength(pid, layer, code, rule):
    """(set_by, strength, condition_id) for one checklist item."""
    conds = CONT[pid]["conditions"]
    if layer in ("L1", "L2", "L3"):
        for c in conds:
            if c["layer"] == layer:
                return c["set_by"], c.get("strength"), c.get("id")
        return "?", "?", None
    # SPECIFIC: exact proxy match, else index fallback (S_n -> n-th SPECIFIC)
    for c in conds:
        if c["layer"] == "SPECIFIC" and c.get("proxy") == rule:
            return c["set_by"], c.get("strength"), c.get("id")
    specs = [c for c in conds if c["layer"] == "SPECIFIC"]
    n = int(code.split("-S")[1]) - 1
    if 0 <= n < len(specs):
        c = specs[n]
        return c["set_by"], c.get("strength"), c.get("id")
    return "?", "?", None

def v1_term_cols(pid):
    # ground truth: first available TF npz for the pattern
    for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
        fn = os.path.join(FEAT, f"{pid}_{tf}.npz")
        if os.path.exists(fn):
            return [str(x) for x in np.load(fn)["term_cols"]]
    return []

def exclusions(pid):
    """[(tag, set_by, reason)] for every v2.1 contract condition that is
    NOT an ML feature in b2 (layers + implementable specifics)."""
    out = []
    v21 = V21[pid]
    conds = CONT[pid]["conditions"]
    in_layers = set(v21["with_layers"])
    impl_specs = {s["code"]: s for s in v21["with_specific"] if s["implementable"]}
    # (a) L4 -- always excluded (uses candle i+1)
    for c in conds:
        if c["layer"] == "L4":
            out.append((f"L4 ({c['set_by']})",
                        "excluded — uses candle i+1 (separate confirmation test). "
                        f"\"{c['condition'][:160]}\""))
    # (b) non-implementable checklist specifics (incl. variant-only yearly)
    for s in v21["with_specific"]:
        if s["implementable"]:
            continue
        sb, _, _ = set_by_strength(pid, "SPECIFIC", s["code"], s.get("rule"))
        reason = s.get("reason_if_not") or ""
        if s.get("variant_arm"):
            reason = (f"opposite-direction tidbit — separate variant arm "
                      f"'{s['variant_arm']}', NOT a feature. {reason}")
        out.append((f"{s['code']} ({sb})", reason))
    # (c) contract L1/L2/L3 not in-main, and contract SPECIFICs not in the
    # checklist at all (recorded untestable / does not apply)
    chk_rules = {s.get("rule") for s in v21["with_specific"]}
    for c in conds:
        if c["layer"] == "L4":
            continue
        if c["layer"] in ("L1", "L2", "L3"):
            if c["layer"] in in_layers:
                continue
            why = ("does not apply to this pattern" if not c["applies"]
                   else f"recorded {c['testable']} in the contract")
            out.append((f"{c['layer']} ({c['set_by']})",
                        f"{why}. \"{c['condition'][:160]}\""))
        elif c["layer"] == "SPECIFIC":
            if c.get("proxy") in chk_rules:
                continue
            # Same condition under a different proxy wording (e.g. B02-C5
            # vs checklist B02-S1): match by index -- the n-th SPECIFIC in
            # contract order is checklist S_n. If that code is in the
            # checklist at all, it is already a feature or covered by (b).
            specs = [x for x in conds if x["layer"] == "SPECIFIC"]
            idx = specs.index(c) + 1
            if f"{pid}-S{idx}" in {s["code"] for s in v21["with_specific"]}:
                continue
            # a contract-only (untestable) specific
            why = ("does not apply to this pattern" if not c["applies"]
                   else f"recorded {c['testable']} in the contract")
            out.append((f"{c.get('id')} SPECIFIC ({c['set_by']})",
                        f"{why}. \"{(c.get('proxy') or c['condition'])[:160]}\""))
    # dedupe by tag, keep first
    seen, ded = set(), []
    for tag, reason in out:
        if tag in seen:
            continue
        seen.add(tag)
        ded.append((tag, reason))
    return ded

def yearly_note(pid):
    v21 = V21[pid]
    pairs = [s["code"] for s in v21["with_specific"]
             if s.get("regime_group") == "yearly_pair" and s["implementable"]]
    var = [s for s in v21["with_specific"]
           if not s["implementable"] and s.get("variant_arm")]
    notes = []
    if pairs:
        notes.append(
            "Yearly OR-pair: " + ", ".join(pairs) + " are encoded as SEPARATE "
            "features (one flag + continuous value each); the ML learns the OR "
            "itself. They are NOT ANDed or ORed into one feature.")
    if var:
        for s in var:
            notes.append(
                f"Variant: {s['code']} is the opposite-direction yearly tidbit "
                f"(variant arm '{s['variant_arm']}'), NOT a feature. Only the "
                f"direction-consistent yearly tidbit is a feature.")
    return notes

lines = []
lines.append("# ML features v2.1 — NEW term features (re-run patterns)")
lines.append("")
lines.append("Contract v2.1 (725 conditions); checklist v2.1. First-run (v1) feature "
             "lists live in `ml_features/FEATURES.md` and are NOT repeated in full "
             "here except as the retained v1 column list per pattern.")
lines.append("")
lines.append("## Rules that apply to every re-run pattern")
lines.append("")
lines.append("- **(b2) SHAPE + v1 TERMS + NEW v2.1 TERMS** — v1 shape features "
             "(18 `s_*` columns) + v1 term features (unchanged, retained verbatim) "
             "+ one binary flag per NEW implementable in-main v2.1 condition NOT "
             "already in the v1 feature set, plus its underlying continuous value.")
lines.append("- **L4 confirmation is EXCLUDED from both sets** — it uses candle i+1; "
             "a separate test covers it.")
lines.append("- **NEUT patterns (A01, A03, C11, C12, C29) are EXCLUDED from the ML** "
             "— no direction to predict.")
lines.append("- **Yearly OR-pairs** (A04, C17, C18, C25, C28): both yearly flags are "
             "separate features; the ML learns the OR itself.")
lines.append("- **Variant patterns** (B02, B10, B13, B21, C33, C34, A16): only the "
             "direction-consistent yearly tidbit is a feature; the opposite-direction "
             "tidbit is a separate variant arm, NOT a feature.")
lines.append("- Continuous values are clipped to [-20, 20]; missing history reads as 0 "
             "with its flag at 0. Log-ratios use natural log.")
lines.append("- Three re-run patterns gained NO new implementable in-main v2.1 condition, "
             "so (b2) == (b) for them by construction and their first-run numbers are "
             "carried over: **A06, A18, B08** (see their sections).")
lines.append("")

for pid in RERUN:
    v21 = V21[pid]
    name = v21["name"]
    lines.append(f"### {pid} — {name} ({v21['class']}, {v21['direction']})")
    lines.append("")
    v1cols = v1_term_cols(pid)
    if pid in ZERO_NEW:
        lines.append(f"- New v2.1 term columns (0): none — (b2) == (b) for this pattern.")
        lines.append(f"- Retained v1 term columns ({len(v1cols)}): " +
                     (", ".join(f"`{c}`" for c in v1cols) if v1cols else "none"))
    else:
        new_cols, _ = X2.SPECS[pid]
        lines.append(f"- New v2.1 term columns ({len(new_cols)}): " +
                     ", ".join(f"`{c}`" for c in new_cols))
        lines.append("")
        # per-new-feature source
        for layer in sorted(set(v21["with_layers"]) - set(V1[pid]["with_layers"])):
            sb, st, _ = set_by_strength(pid, layer, None, None)
            lines.append(f"- {layer} — set by **{sb}**, strength {st}: "
                         f"`L2_flag`, `L2_vol_ratio` (volume of the completion "
                         f"candle vs the median volume of the prior 20 bars).")
        s1 = {s["code"] for s in V1[pid]["with_specific"] if s["implementable"]}
        for s in v21["with_specific"]:
            if not s["implementable"] or s["code"] in s1:
                continue
            sb, st, _ = set_by_strength(pid, "SPECIFIC", s["code"], s["rule"])
            ccols = X2._cont_colnames(s["rule"], s["code"])
            lines.append(f"- {s['code']} — set by **{sb}**, strength {st}: "
                         f"`{s['code']}_flag`" +
                         (", " + ", ".join(f"`{c}`" for c in ccols) if ccols else "") +
                         f". Rule: \"{s['rule']}\"")
        lines.append("")
        lines.append(f"- Full (b2) term columns ({len(v1cols) + len(new_cols)}): v1 "
                     f"({len(v1cols)}) + new ({len(new_cols)}).")
    for n in yearly_note(pid):
        lines.append(f"- {n}")
    lines.append("")
    lines.append("- **Excluded from the ML:**")
    for tag, reason in exclusions(pid):
        lines.append(f"  - {tag}: {reason}")
    lines.append("")

open(os.path.join(HERE, "ml_features_v2", "FEATURES-v2.md"), "w").write("\n".join(lines))
print(f"FEATURES-v2.md written: {len(lines)} lines, {len(RERUN)} patterns")
