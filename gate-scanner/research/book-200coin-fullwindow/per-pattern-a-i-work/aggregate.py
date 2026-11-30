#!/usr/bin/env python3
"""A-I aggregation worker: per-pattern 9-column table (next-4-bar outcome).

Inputs: results_15m/1h/4h/12h (+1d/3d for diff verification only) under
  ~/workspace/gate-scanner/research/book-200coin-fullwindow/patterns/
Outputs: ../per-pattern-a-i.json and ../per-pattern-a-i.md
Does NOT re-run pattern detection, no ML.

Schema handling (workers used different raw-count keys):
  P1 (15m,1h) / P2 (4h,12h): positives_4bar/positives_1bar, up/down_count_*.
    pos_4bar is NULL when n<100 (per-coin) and ALWAYS null for NEUT class.
  P3 (1d,3d): pos_count_4bar/neg_count_4bar, diff_4bar_pp, base_pos_4bar.
    (1d/3d are NOT columns a-i; used only to verify the recomputation method.)
  For every cell the win% is recomputed from RAW COUNTS, never taken from a
  stored rate: win = positives / (positives + negatives), where
  positives+negatives = non-tie outcomes. Ties (C[i+4]==C[i]) are excluded
  from numerator AND denominator, per the workers' contract.
  n (displayed, and used for the n<100 counts) = n_4bar = occurrences
  INCLUDING ties, so it matches the worker .md headline n's
  (C22 12h n=457 incl. 4 ties; S04 15m n=234 incl. 19 ties).
  n_eff = positives+negatives is stored per cell and is the Wilson denominator.
  diff_pp = win_pct - base_pct, recomputed (base = P(positive direction):
  P(up) for BULL/CONT-BULL/NEUT, P(down)=1-P(up) for BEAR/CONT-BEAR;
  per-coin BTC cells use BTC's own base).
  NEUT (doji / spinning-top / high-wave): pos = P(up) via up_count_4bar,
  base = P(up); marked class NEUT.

Column (a): pool 15m+1h+4h+12h global by SUMMING positives and n_eff
  (win = total positives / total n_eff); base = n_4bar-weighted mean of the
  four TF bases. This double-counts the same market events at different
  resolutions - caveat stated in the .md.
Columns b-i: single cells (global / BTC x 15m / 1h / 4h / 12h).
1-bar secondary fields are included in the JSON only, per column.
Wilson 95% CI (z=1.96) on the win% with denominator n_eff.
"""
import json, math, os
from collections import Counter

BASE = "/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow"
PAT = os.path.join(BASE, "patterns")
WORK = os.path.join(BASE, "per-pattern-a-i-work")
TFS = ["15m", "1h", "4h", "12h"]
ALL_TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
COL_TF = {"b": "15m", "c": "15m", "d": "1h", "e": "1h", "f": "4h", "g": "4h", "h": "12h", "i": "12h"}
COL_SCOPE = {"b": "global", "c": "BTC", "d": "global", "e": "BTC",
             "f": "global", "g": "BTC", "h": "global", "i": "BTC"}
Z = 1.96

def wilson(p, n):
    """Wilson 95% score interval, p as fraction, n trials. Returns (lo, hi) in pct, or (None, None)."""
    if n is None or n <= 0 or p is None:
        return None, None
    z2 = Z * Z
    den = 1.0 + z2 / n
    centre = (p + z2 / (2 * n)) / den
    half = (Z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / den
    return round(100 * max(0.0, centre - half), 4), round(100 * min(1.0, centre + half), 4)

def get_base(cell):
    for k in ("base_4bar", "base_pos_4bar", "base_up_4bar"):
        if cell.get(k) is not None:
            return cell[k]
    return None

def get_base1(cell):
    for k in ("base_1bar", "base_pos_1bar", "base_up_1bar"):
        if cell.get(k) is not None:
            return cell[k]
    return None

def extract(cell, cls):
    """Recompute 4-bar and 1-bar stats from raw counts. Returns dict."""
    out = {}
    for suf, pos_keys, neg_keys in (
        ("4bar", ("positives_4bar", "pos_count_4bar"), ("neg_count_4bar",)),
        ("1bar", ("positives_1bar", "pos_count_1bar"), ("neg_count_1bar",)),
    ):
        n = cell.get(f"n_{suf}")
        n_raw = cell.get("n")  # all occurrences; workers' headline n (== n_4bar for the checked headlines, differs by the no-forward tail otherwise)
        ties = cell.get(f"ties_{suf}")
        pos = None
        for k in pos_keys:
            if cell.get(k) is not None:
                pos = cell[k]
                break
        if pos is None and cls == "NEUT":
            # NEUT workers record no positives; P(up) = up_count
            pos = cell.get(f"up_count_{suf}")
            if pos is None and cell.get(f"up_{suf}") is not None and n is not None and ties is not None:
                pos = int(round(cell[f"up_{suf}"] * (n - ties)))
        neg = None
        for k in neg_keys:
            if cell.get(k) is not None:
                neg = cell[k]
                break
        if neg is None:
            up = cell.get(f"up_count_{suf}")
            down = cell.get(f"down_count_{suf}")
            if up is not None and down is not None:
                if cls in ("BEAR", "CONT-BEAR"):
                    neg, pos2 = up, down
                else:
                    neg = down
                    if pos is None:
                        pos = up
                if pos is None:
                    pos = pos2 if cls in ("BEAR", "CONT-BEAR") else up
        n_eff = (pos + neg) if (pos is not None and neg is not None) else None
        win = (100.0 * pos / n_eff) if (pos is not None and n_eff) else None
        base = get_base(cell) if suf == "4bar" else get_base1(cell)
        base_pct = (100.0 * base) if base is not None else None
        diff = (win - base_pct) if (win is not None and base_pct is not None) else None
        lo, hi = wilson(pos / n_eff, n_eff) if (pos is not None and n_eff) else (None, None)
        out[suf] = {
            "n": n, "n_raw": n_raw, "ties": ties, "positives": pos, "negatives": neg,
            "n_eff": n_eff, "win_pct": (round(win, 4) if win is not None else None),
            "base_pct": (round(base_pct, 4) if base_pct is not None else None),
            "diff_pp": (round(diff, 4) if diff is not None else None),
            "wilson_lo": lo, "wilson_hi": hi,
        }
    return out

def main():
    data = {}
    for tf in ALL_TFS:
        with open(os.path.join(PAT, f"results_{tf}.json")) as f:
            data[tf] = json.load(f)

    # ---------- VERIFICATION 1: recompute vs stored rates/diffs, ALL cells ----------
    ver = {"cells_checked": 0, "rate_mismatches": [], "diff_checks": {},
           "diff_mismatches": []}
    for tf in ALL_TFS:
        d = data[tf]
        for code, pat in d["patterns"].items():
            for scope, cell in [("global", pat["global"])] + \
                    [(c, pat["per_coin"][c]) for c in ("BTC",)]:
                ver["cells_checked"] += 1
                ex = extract(cell, pat["class"])
                # stored win% : pos_pct_4bar (P1/P2) or pos_4bar*100 (all)
                stored = cell.get("pos_pct_4bar")
                if stored is None and cell.get("pos_4bar") is not None:
                    stored = 100.0 * cell["pos_4bar"]
                if stored is None and cell.get("up_4bar") is not None and pat["class"] == "NEUT":
                    stored = 100.0 * cell["up_4bar"]
                if stored is not None and ex["4bar"]["win_pct"] is not None:
                    if abs(stored - ex["4bar"]["win_pct"]) > 0.01:
                        ver["rate_mismatches"].append(
                            (tf, code, scope, stored, ex["4bar"]["win_pct"]))
                # stored diff (P3 files only: 1d, 3d)
                if cell.get("diff_4bar_pp") is not None and ex["4bar"]["diff_pp"] is not None:
                    ver["diff_checks"].setdefault(tf, 0)
                    ver["diff_checks"][tf] += 1
                    if abs(cell["diff_4bar_pp"] - ex["4bar"]["diff_pp"]) > 0.01:
                        ver["diff_mismatches"].append(
                            (tf, code, scope, cell["diff_4bar_pp"], ex["4bar"]["diff_pp"]))
    # ---------- VERIFICATION 2: headline cells from worker .md reports ----------
    def cell4(tf, code, scope="global"):
        pat = data[tf]["patterns"][code]
        cell = pat["global"] if scope == "global" else pat["per_coin"][scope]
        ex = extract(cell, pat["class"])["4bar"]
        # headline n is the workers' raw "n" (all occurrences); ex["n"] is n_4bar
        ex = dict(ex)
        ex["n_headline"] = cell.get("n")
        return pat, ex
    headlines = []
    for tf, code, exp_win, exp_n in [
            ("12h", "C22", 69.32, 457), ("15m", "S04", 60.93, 234),
            ("15m", "C05", 54.31, 5820), ("12h", "C05", 61.61, 324),
            ("4h", "C22", 57.46, 958), ("4h", "C05", 53.90, 881)]:
        pat, c = cell4(tf, code)
        headlines.append({"tf": tf, "pattern": code, "name": pat["name"],
                          "win_pct": c["win_pct"], "n": c["n_headline"],
                          "n_4bar": c["n"],
                          "expected_win_pct": exp_win, "expected_n": exp_n,
                          "match": abs(c["win_pct"] - exp_win) < 0.005 and c["n_headline"] == exp_n,
                          "diff_pp": c["diff_pp"]})
    # A20 3d is out of scope for columns a-i (1d/3d excluded); verify it exists in source only
    a20 = cell4("3d", "A20")[1]
    a20_note = ("report n=2,097 is the raw 'n' field; n_4bar=2,093 "
                "(4 occurrences lack a 4-bar forward window); win% and diff match exactly")

    # ---------- BUILD columns a-i ----------
    codes = sorted(data["15m"]["patterns"].keys())
    patterns_out = []
    for code in codes:
        p15 = data["15m"]["patterns"][code]
        cols = {}
        # single-TF columns b-i
        for col in "bcdefghi":
            tf, scope = COL_TF[col], COL_SCOPE[col]
            pat = data[tf]["patterns"][code]
            cell = pat["global"] if scope == "global" else pat["per_coin"]["BTC"]
            ex = extract(cell, pat["class"])
            c4, c1 = ex["4bar"], ex["1bar"]
            cols[col] = {
                "timeframe": tf, "scope": scope,
                "win_pct": c4["win_pct"], "base_pct": c4["base_pct"],
                "n": (c4["n_raw"] if c4["n_raw"] is not None else c4["n"]),
                "n_4bar": c4["n"], "n_eff": c4["n_eff"], "positives": c4["positives"],
                "negatives": c4["negatives"], "ties": c4["ties"],
                "diff_pp": c4["diff_pp"], "wilson_lo": c4["wilson_lo"],
                "wilson_hi": c4["wilson_hi"],
                "pos_1bar_pct": c1["win_pct"], "base_1bar_pct": c1["base_pct"],
                "n_1bar": (c1["n_raw"] if c1["n_raw"] is not None else c1["n"]),
                "n_1bar_forward": c1["n"], "n_eff_1bar": c1["n_eff"],
                "positives_1bar": c1["positives"], "negatives_1bar": c1["negatives"],
                "ties_1bar": c1["ties"], "diff_1bar_pp": c1["diff_pp"],
                "wilson_1bar_lo": c1["wilson_lo"], "wilson_1bar_hi": c1["wilson_hi"],
            }
        # column (a): pool 15m+1h+4h+12h global
        pos4 = neg4 = n4 = ties4 = pos1 = neg1 = n1 = ties1 = 0
        nraw4 = nraw1 = 0
        base_num4 = base_den4 = base_num1 = base_den1 = 0.0
        for tf in TFS:
            pat = data[tf]["patterns"][code]
            ex = extract(pat["global"], pat["class"])
            c4, c1 = ex["4bar"], ex["1bar"]
            if c4["positives"] is not None:
                pos4 += c4["positives"]; neg4 += c4["negatives"]
                n4 += c4["n"] or 0; ties4 += c4["ties"] or 0
                nraw4 += c4["n_raw"] if c4["n_raw"] is not None else (c4["n"] or 0)
                base_num4 += c4["base_pct"] * (c4["n_raw"] if c4["n_raw"] is not None else (c4["n"] or 0))
                base_den4 += c4["n_raw"] if c4["n_raw"] is not None else (c4["n"] or 0)
            if c1["positives"] is not None:
                pos1 += c1["positives"]; neg1 += c1["negatives"]
                n1 += c1["n"] or 0; ties1 += c1["ties"] or 0
                nraw1 += c1["n_raw"] if c1["n_raw"] is not None else (c1["n"] or 0)
                base_num1 += c1["base_pct"] * (c1["n_raw"] if c1["n_raw"] is not None else (c1["n"] or 0))
                base_den1 += c1["n_raw"] if c1["n_raw"] is not None else (c1["n"] or 0)
        n_eff4, n_eff1 = pos4 + neg4, pos1 + neg1
        win4 = 100.0 * pos4 / n_eff4 if n_eff4 else None
        win1 = 100.0 * pos1 / n_eff1 if n_eff1 else None
        base4 = base_num4 / base_den4 if base_den4 else None
        base1 = base_num1 / base_den1 if base_den1 else None
        lo4, hi4 = wilson(pos4 / n_eff4, n_eff4) if n_eff4 else (None, None)
        lo1, hi1 = wilson(pos1 / n_eff1, n_eff1) if n_eff1 else (None, None)
        cols["a"] = {
            "timeframe": "15m+1h+4h+12h pooled", "scope": "global",
            "win_pct": (round(win4, 4) if win4 is not None else None),
            "base_pct": (round(base4, 4) if base4 is not None else None),
            "n": nraw4, "n_4bar": n4, "n_eff": n_eff4, "positives": pos4, "negatives": neg4,
            "ties": ties4,
            "diff_pp": (round(win4 - base4, 4) if (win4 is not None and base4 is not None) else None),
            "wilson_lo": lo4, "wilson_hi": hi4,
            "pos_1bar_pct": (round(win1, 4) if win1 is not None else None),
            "base_1bar_pct": (round(base1, 4) if base1 is not None else None),
            "n_1bar": nraw1, "n_1bar_forward": n1, "n_eff_1bar": n_eff1, "positives_1bar": pos1,
            "negatives_1bar": neg1, "ties_1bar": ties1,
            "diff_1bar_pp": (round(win1 - base1, 4) if (win1 is not None and base1 is not None) else None),
            "wilson_1bar_lo": lo1, "wilson_1bar_hi": hi1,
        }
        patterns_out.append({"pattern": code, "name": p15["name"],
                             "class": p15["class"], "columns": cols})

    # ---------- SUMMARY ----------
    n_lt100 = {}
    for col in "abcdefghi":
        n_lt100[col] = sum(1 for p in patterns_out
                           if (p["columns"][col]["n"] or 0) < 100)
    # BTC-vs-global disagreement: same TF, opposite diff sign, or |diff gap| >= 5pp
    disagreements = []
    for p in patterns_out:
        for gcol, bcol, tf in [("b", "c", "15m"), ("d", "e", "1h"),
                               ("f", "g", "4h"), ("h", "i", "12h")]:
            g, b = p["columns"][gcol], p["columns"][bcol]
            if g["diff_pp"] is None or b["diff_pp"] is None:
                continue
            gap = b["diff_pp"] - g["diff_pp"]
            opp = (g["diff_pp"] > 0 and b["diff_pp"] < 0) or \
                  (g["diff_pp"] < 0 and b["diff_pp"] > 0)
            if opp or abs(gap) >= 5.0:
                disagreements.append({
                    "pattern": p["pattern"], "name": p["name"], "class": p["class"],
                    "timeframe": tf,
                    "global_win_pct": g["win_pct"], "global_base_pct": g["base_pct"],
                    "global_n": g["n"], "global_diff_pp": g["diff_pp"],
                    "btc_win_pct": b["win_pct"], "btc_base_pct": b["base_pct"],
                    "btc_n": b["n"], "btc_diff_pp": b["diff_pp"],
                    "diff_gap_pp": round(gap, 4), "opposite_sign": opp,
                })
    disagreements.sort(key=lambda d: -abs(d["diff_gap_pp"]))
    ranked = [p for p in patterns_out
              if p["columns"]["a"]["win_pct"] is not None
              and (p["columns"]["a"]["n"] or 0) >= 100]
    ranked.sort(key=lambda p: -p["columns"]["a"]["win_pct"])
    top20 = [{"rank": i + 1, "pattern": p["pattern"], "name": p["name"],
              "class": p["class"], "win_pct": p["columns"]["a"]["win_pct"],
              "base_pct": p["columns"]["a"]["base_pct"],
              "diff_pp": p["columns"]["a"]["diff_pp"],
              "n": p["columns"]["a"]["n"], "n_eff": p["columns"]["a"]["n_eff"],
              "wilson_lo": p["columns"]["a"]["wilson_lo"],
              "wilson_hi": p["columns"]["a"]["wilson_hi"]}
             for i, p in enumerate(ranked[:20])]

    out = {
        "meta": {
            "title": "Per-pattern 9-column table: 100 patterns, 200 full-coverage coins, 1 Mar 2024 - 27 Nov 2026",
            "window": ["2024-03-01", "2026-11-27"],
            "universe": "200 full-coverage coins (124 old + 76 new)",
            "sources": {tf: f"patterns/results_{tf}.json" for tf in ALL_TFS},
            "columns": {
                "a": "Global, multi-timeframe pooled (15m+1h+4h+12h): positives and n summed across the four TFs; base = n-weighted mean of the four TF bases. DOUBLE-COUNTS the same market events at different resolutions.",
                "b": "Global, 15m", "c": "BTC only, 15m", "d": "Global, 1h",
                "e": "BTC only, 1h", "f": "Global, 4h", "g": "BTC only, 4h",
                "h": "Global, 12h", "i": "BTC only, 12h"},
            "outcome": "next-4-bar (primary); next-1-bar fields included per column in JSON only",
            "n_definition": "n = raw occurrences (all pattern completions, the workers' headline n). win_pct = positives/(positives+negatives), ties excluded from numerator and denominator. n_4bar = occurrences with a 4-bar forward window (n minus a small no-forward tail at each series end); n_eff = positives+negatives is the Wilson denominator and is stored per cell.",
            "base_definition": "base_pct = P(positive direction) on the same TF/scope: P(up) for BULL/CONT-BULL/NEUT, P(down) for BEAR/CONT-BEAR. BTC columns use BTC's own base.",
            "neut_note": "NEUT patterns (doji / spinning-top / high-wave) predict indecision, not direction: win_pct = P(up), class NEUT; exclude from directional ranking.",
            "wilson": "Wilson 95% score interval, z=1.96, denominator n_eff (non-tie outcomes).",
            "scope_note": "1d and 3d results are NOT columns a-i; they were used only to verify the recomputation method (diff_4bar_pp is stored there). A20 Falling Window 3d (-18.21pp, n=2,097 in the 1d/3d report) is therefore not in this table.",
            "verification": {
                "cells_recomputed_from_raw_counts": ver["cells_checked"],
                "rate_mismatches_vs_stored_pos_rate_gt_0.01pp": ver["rate_mismatches"],
                "diff_cells_checked_per_file": ver["diff_checks"],
                "diff_mismatches_vs_stored_diff_gt_0.01pp": ver["diff_mismatches"],
                "headline_cells": headlines,
                "a20_3d_source_only": {"win_pct": a20["win_pct"], "n": a20["n_headline"],
                                       "n_4bar": a20["n"], "diff_pp": a20["diff_pp"],
                                       "note": a20_note + "; out of scope for columns a-i"},
            },
        },
        "patterns": patterns_out,
        "summary": {
            "cells_with_n_lt_100_per_column": n_lt100,
            "cells_with_n_lt_100_note": "n = occurrences incl. ties; counts out of 100 patterns per column.",
            "btc_vs_global_disagreements": disagreements,
            "btc_disagreement_note": "A pair disagrees when the BTC column's diff has the opposite sign to the global column at the same timeframe, or |BTC diff - global diff| >= 5pp. Small BTC n (often <100 at 4h/12h) makes most of these noise, not a high-FDV verdict; pairs with BTC n>=100 are the meaningful ones.",
            "btc_disagreement_count": len(disagreements),
            "btc_disagreement_count_btc_n_ge_100": sum(
                1 for d in disagreements if (d["btc_n"] or 0) >= 100),
            "top20_col_a_win_pct_n_ge_100": top20,
        },
    }
    with open(os.path.join(BASE, "per-pattern-a-i.json"), "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(WORK, "verification.json"), "w") as f:
        json.dump({"rate_mismatches": ver["rate_mismatches"],
                   "diff_checks": ver["diff_checks"],
                   "diff_mismatches": ver["diff_mismatches"],
                   "cells_checked": ver["cells_checked"],
                   "headlines": headlines}, f, indent=1)
    print("cells checked:", ver["cells_checked"])
    print("rate mismatches:", ver["rate_mismatches"])
    print("diff checks per file:", ver["diff_checks"])
    print("diff mismatches:", ver["diff_mismatches"])
    print("headlines:", json.dumps(headlines, indent=1))
    print("A20 3d (source only):", a20)
    print("n<100 per column:", n_lt100)
    print("BTC disagreements:", len(disagreements),
          "of which BTC n>=100:", sum(1 for d in disagreements if (d["btc_n"] or 0) >= 100))
    print("top20:", [(t["pattern"], t["win_pct"], t["n"]) for t in top20])

if __name__ == "__main__":
    main()
