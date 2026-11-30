#!/usr/bin/env python3
"""Generate ml_features/FEATURES.md from the conditions contract, the
checklist, and the extraction manifest (actual term columns used).

Per pattern it lists:
  (a) every shape-only feature,
  (b) every shape+terms feature with its source condition (layer + set_by),
  (c) every checklist condition EXCLUDED from the ML, with its reason.
L4 confirmation is excluded from both feature sets (uses candle i+1).
NEUT patterns (A01, A03, C11, C12, C29) are excluded from the ML entirely.
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEAT = os.path.join(HERE, "ml_features")
sys.path.insert(0, HERE)
import v2lib

# The contract files were updated by the multi-source audit AFTER this
# run's extraction finished (03:54:40 UTC). Attribution below uses the
# frozen at-run copies (md5s match the extraction manifest exactly).
CONTRACT = {p["id"]: p for p in json.load(
    open(os.path.join(FEAT, "contract_at_run_v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(
    open(os.path.join(FEAT, "contract_at_run_checklist.json")))}
MANIFEST = json.load(open(os.path.join(FEAT, "manifest.json")))

DIR_PIDS = [p for p in v2lib.PIDS if v2lib.PCLASS[p] != "NEUT"]
SHAPE_COLS = MANIFEST["files"]["B01_15m"]["shape_cols"]

SHAPE_MEANING = {
    "s_body_frac0": "completion candle body / range",
    "s_up_frac0": "completion candle upper shadow / range",
    "s_lo_frac0": "completion candle lower shadow / range",
    "s_close_pos0": "completion close position inside its high-low range",
    "s_body_rel0": "log completion body / median body of prior 20 bars",
    "s_range_rel0": "log completion range / median range of prior 20 bars",
    "s_body_frac1": "prior candle body / range",
    "s_body_ratio_01": "log completion body / prior candle body",
    "s_range_ratio_01": "log completion range / prior candle range",
    "s_body_frac2": "second-prior candle body / range",
    "s_span_range_rel": "log pattern span (max high - min low) / median range",
    "s_span_move": "pattern drift (completion close - first candle close) / span range",
    "s_bull_frac": "fraction of pattern-span candles that closed up",
    "s_body_ratio_12": "log prior candle body / second-prior candle body",
    "s_gap01": "open gap completion vs prior close, / prior range",
    "s_gap12": "open gap prior vs second-prior close, / second-prior range",
    "s_body_rel1": "log prior candle body / median body of prior 20 bars",
    "s_signed_body0": "completion signed body (close-open) / range",
}

LAYER_TEXT = {
    "L1": "prior sustained trend (5-bar and 10-bar closes in the trend direction, 10-bar move >= 0.5x median 10-bar |move|)",
    "L2": "completion volume above the median volume of the prior 20 bars",
    "L3": "pattern extreme within 2% of the 20-bar extreme (low-based for reversals up, high-based for reversals down)",
}

def short(text, n=160):
    text = (text or "").replace("\n", " ")
    return text if len(text) <= n else text[:n - 1] + "..."

def main():
    lines = []
    lines.append("# ML features — shape-only vs shape + final terms")
    lines.append("")
    lines.append(f"Contract md5: `{MANIFEST['contract_md5']}` — "
                 f"checklist md5: `{MANIFEST['checklist_md5']}`")
    lines.append("Dataset: 200 coins, 1000 days (1 Mar 2024–27 Nov 2026), "
                 "timeframes 15m, 1h, 4h, 12h, 1d, 3d.")
    lines.append("Outcome (both feature sets): sign of the close 4 bars after "
                 "completion vs the completion close; ties excluded.")
    lines.append("")
    lines.append("## Rules that apply to every pattern")
    lines.append("")
    lines.append("- **(a) SHAPE-ONLY** — the 18 `s_*` columns below, computed from "
                 "the pattern's own candles only (completion candle + 2 preceding "
                 "candles + span aggregates). No trend, no volume, no 20-bar-extreme "
                 "distance, no confirmation. Medians used only as normalisation.")
    lines.append("- **(b) SHAPE + FINAL TERMS** — (a) plus, for each implementable "
                 "in-main checklist condition, one binary flag (the exact retest "
                 "rule) and its underlying continuous value.")
    lines.append("- **L4 confirmation is EXCLUDED from both sets** — it uses candle "
                 "i+1; a separate L4 test covers it.")
    lines.append("- **NEUT patterns (A01, A03, C11, C12, C29) are EXCLUDED from the "
                 "ML** — no direction to predict.")
    lines.append("- **Patterns with `has_textbook_checklist=false` have no term "
                 "features**: (b) == (a) for them by construction.")
    lines.append("- Continuous values are clipped to [-20, 20]; missing history "
                 "reads as 0 with its flag at 0. Log-ratios use natural log.")
    lines.append("")
    lines.append("## (a) Shape-only features (all 95 directional patterns)")
    lines.append("")
    for c in SHAPE_COLS:
        lines.append(f"- `{c}` — {SHAPE_MEANING[c]}")
    lines.append("")
    lines.append("## Per-pattern term features and exclusions")
    lines.append("")
    for pid in DIR_PIDS:
        p = CONTRACT[pid]
        chk = CHECKLIST[pid]
        lines.append(f"### {pid} — {p['name']} ({p['class']}, {p['direction']})")
        lines.append("")
        # term columns actually used (from manifest, pooled across TFs:
        # take the first TF file that has term cols)
        tcols = []
        for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
            e = MANIFEST["files"].get(f"{pid}_{tf}")
            if e and e.get("term_cols"):
                tcols = e["term_cols"]
                break
        if not chk["has_textbook_checklist"]:
            lines.append("- No textbook checklist: **no term features**; "
                         "feature set (b) is identical to (a).")
        elif not tcols:
            lines.append("- No term features recorded (no occurrences in any "
                         "timeframe, or term columns empty).")
        else:
            lines.append(f"- Term columns ({len(tcols)}): "
                         + ", ".join(f"`{c}`" for c in tcols))
        lines.append("")
        # source conditions for the used layers/specifics
        conds = {c["layer"]: c for c in p["conditions"]
                 if c["layer"] in ("L1", "L2", "L3") and c["testable"] == "in_main"
                 and c["applies"]}
        specs = [c for c in p["conditions"] if c["layer"] == "SPECIFIC"]
        if chk["has_textbook_checklist"]:
            for layer in ("L1", "L2", "L3"):
                if layer in v2lib.LAYERS[pid]:
                    c = conds.get(layer)
                    if c:
                        lines.append(f"- {layer} — set by **{c['set_by']}**, "
                                     f"strength {c['strength']}: "
                                     f"{short(c['condition'])} "
                                     f"(proxy: `{short(c.get('proxy') or '', 120)}`)")
            for i, s in enumerate(chk["with_specific"]):
                if not s["implementable"]:
                    continue
                src = specs[i] if i < len(specs) else None
                by = src["set_by"] if src else "?"
                st = src["strength"] if src else "?"
                lines.append(f"- {s['code']} — set by **{by}**, strength {st}: "
                             f"{short(s['rule'])}")
        # exclusions
        excl = []
        for c in p["conditions"]:
            if c["layer"] == "L4":
                excl.append(f"L4 ({c['set_by']}): excluded — uses candle i+1 "
                            f"(separate L4 test). \"{short(c['condition'], 110)}\"")
            elif c["testable"] == "untestable":
                excl.append(f"{c['layer']} ({c['set_by']}): recorded untestable "
                            f"in the contract. \"{short(c['condition'], 110)}\"")
            elif c["testable"] == "separate":
                excl.append(f"{c['layer']} ({c['set_by']}): separate test, "
                            f"not an in-main feature. \"{short(c['condition'], 110)}\"")
            elif not c["applies"]:
                excl.append(f"{c['layer']} ({c['set_by']}): does not apply to "
                            f"this pattern. \"{short(c['condition'], 110)}\"")
        for s in chk["with_specific"]:
            if not s["implementable"]:
                excl.append(f"{s['code']}: not implementable — "
                            f"{s['reason_if_not']}")
        # contract SPECIFIC entries beyond the checklist list (dropped tidbits)
        if len(specs) > len(chk["with_specific"]):
            for extra in specs[len(chk["with_specific"]):]:
                excl.append(f"SPECIFIC (extra, {extra['set_by']}): dropped — "
                            f"beyond the checklist list (yearly tidbit / "
                            f"duplicate). \"{short(extra['condition'], 110)}\"")
        if excl:
            lines.append("- **Excluded from the ML:**")
            for e in excl:
                lines.append(f"  - {e}")
        lines.append("")
    path = os.path.join(FEAT, "FEATURES.md")
    open(path, "w").write("\n".join(lines))
    print(f"wrote {path} ({len(lines)} lines)")

if __name__ == "__main__":
    main()
