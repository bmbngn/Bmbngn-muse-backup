#!/usr/bin/env python3
"""Finalize the v2.1 ML re-run: verify coverage, compute the combined
pooled headline over all 95 directional patterns (v2.1-based where
re-run, v1-based where unchanged), inject it into results_ml_v2.json,
and write ml-summary-v2.md.

Headline definitions (same as the first run's summary):
  - claimable = pooled test n >= 1,000.
  - improve = ensemble AUC (b2) - (a) >= +0.02; worsen <= -0.02.
  - (a) = shape-only (copied from the first run); (b2) = shape + v1 terms
    + NEW v2.1 terms. For the 29 unchanged patterns (b2) is the v1 (b).
"""
import json, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = json.load(open(os.path.join(HERE, "results_ml.json")))
V2_PATH = os.path.join(HERE, "results_ml_v2.json")
V2 = json.load(open(V2_PATH))

RERUN = V2["rerun_patterns"]
UNCHANGED = V2["unchanged_patterns"]
ALL95 = sorted(set(RERUN) | set(UNCHANGED))
assert len(ALL95) == 95, len(ALL95)

def pooled(pid, src):
    """(auc_a, auc_b, n_test, claimable, base) for the pooled scope, or None."""
    pats = src["patterns"]
    if pid not in pats or "pooled" not in pats[pid]:
        return None
    sc = pats[pid]["pooled"]
    if "error" in sc:
        return None
    a = sc.get("shape_only") or {}
    b = sc.get("shape_plus_terms") or {}
    ea, eb = a.get("ensemble"), b.get("ensemble")
    if not ea or not eb or ea.get("auc") is None or eb.get("auc") is None:
        return None
    return (ea["auc"], eb["auc"], b.get("n_test"), bool(b.get("claimable")),
            b.get("base"))

def b2_patterns():
    """pid -> pooled tuple using v2.1-based (b2) where re-run, v1 (b) where unchanged."""
    out = {}
    for pid in ALL95:
        src = V2 if pid in RERUN else V1
        out[pid] = pooled(pid, src)
    return out

def stats(rows):
    """rows: [(pid, auc_a, auc_b, n, claimable, base)] -> headline dict."""
    usable = [r for r in rows if r[1] is not None]
    claim = [r for r in usable if r[4]]
    thin = [r for r in usable if not r[4]]
    missing = [r[0] for r in rows if r[1] is None]
    up = [r[2] - r[1] for r in claim]
    imp = [r for r in claim if r[2] - r[1] >= 0.02]
    wor = [r for r in claim if r[2] - r[1] <= -0.02]
    within = [r for r in claim if -0.02 < r[2] - r[1] < 0.02]
    return {
        "n_patterns": len(rows),
        "usable_pooled": len(usable),
        "no_usable_pooled_result": sorted(missing),
        "claimable": len(claim),
        "too_little_data": len(thin) + len(missing),
        "too_little_data_list": sorted([r[0] for r in thin] + missing),
        "median_auc_shape_only": statistics.median([r[1] for r in claim]) if claim else None,
        "median_auc_shape_plus_terms": statistics.median([r[2] for r in claim]) if claim else None,
        "mean_uplift_claimable": statistics.mean(up) if up else None,
        "median_uplift_claimable": statistics.median(up) if up else None,
        "improve_ge_0.02": len(imp),
        "improve_list": sorted([(r[0], round(r[2] - r[1], 4), r[3]) for r in imp]),
        "worsen_le_-0.02": len(wor),
        "worsen_list": sorted([(r[0], round(r[2] - r[1], 4), r[3]) for r in wor]),
        "within_0.02": len(within),
    }

def top_lists(rows, k=5):
    claim = [r for r in rows if r[1] is not None and r[4]]
    srt = sorted(claim, key=lambda r: r[2] - r[1], reverse=True)
    return ([(r[0], round(r[1], 4), round(r[2], 4), round(r[2] - r[1], 4), r[3])
             for r in srt[:k]],
            [(r[0], round(r[1], 4), round(r[2], 4), round(r[2] - r[1], 4), r[3])
             for r in srt[-k:]][::-1])

def per_tf_stats(pids, src_map):
    """src_map: pid -> results dict. Returns {tf: counts} for ensemble."""
    out = {}
    for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
        claim = []
        for pid in pids:
            src = src_map[pid]
            pats = src["patterns"]
            if pid not in pats or tf not in pats[pid]:
                continue
            sc = pats[pid][tf]
            if "error" in sc:
                continue
            a, b = sc.get("shape_only") or {}, sc.get("shape_plus_terms") or {}
            ea, eb = a.get("ensemble"), b.get("ensemble")
            if not ea or not eb or ea.get("auc") is None or eb.get("auc") is None:
                continue
            if not b.get("claimable"):
                continue
            claim.append((pid, ea["auc"], eb["auc"]))
        ups = [eb - ea for _, ea, eb in claim]
        out[tf] = {"claimable": len(claim),
                   "improve": sum(1 for u in ups if u >= 0.02),
                   "worsen": sum(1 for u in ups if u <= -0.02),
                   "within": sum(1 for u in ups if -0.02 < u < 0.02),
                   "median_uplift": round(statistics.median(ups), 4) if ups else None}
    return out

def per_model_medians(pids, src_map):
    out = {}
    for model in ["lightgbm", "xgboost", "logreg", "ensemble"]:
        a_list, b_list = [], []
        for pid in pids:
            src = src_map[pid]
            pats = src["patterns"]
            if pid not in pats or "pooled" not in pats[pid]:
                continue
            sc = pats[pid]["pooled"]
            if "error" in sc:
                continue
            a, b = sc.get("shape_only") or {}, sc.get("shape_plus_terms") or {}
            if not b.get("claimable"):
                continue
            ma, mb = a.get(model) or {}, b.get(model) or {}
            if ma.get("auc") is None or mb.get("auc") is None:
                continue
            a_list.append(ma["auc"]); b_list.append(mb["auc"])
        if a_list:
            ups = [y - x for x, y in zip(a_list, b_list)]
            out[model] = {"median_auc_shape_only": round(statistics.median(a_list), 4),
                          "median_auc_shape_plus_terms": round(statistics.median(b_list), 4),
                          "median_uplift": round(statistics.median(ups), 4)}
    return out

def main():
    # coverage check
    missing_scopes = {}
    for pid in RERUN:
        have = set(V2["patterns"].get(pid, {}))
        want = {"pooled", "15m", "1h", "4h", "12h", "1d", "3d"}
        if have != want:
            missing_scopes[pid] = sorted(want - have)
    print("patterns with incomplete scopes:", missing_scopes or "none")

    b2 = b2_patterns()
    # rows as (pid, auc_a, auc_b, n, claimable, base)
    def norm(pid):
        t = b2[pid]
        if t is None:
            return (pid, None, None, None, None, None)
        return (pid, t[0], t[1], t[2], t[3], t[4])
    rows66 = [norm(p) for p in RERUN]
    rows95 = [norm(p) for p in ALL95]
    h66 = stats(rows66)
    h95 = stats(rows95)
    top66_imp, top66_wor = top_lists(rows66)
    top95_imp, top95_wor = top_lists(rows95)

    src_map = {pid: (V2 if pid in RERUN else V1) for pid in ALL95}
    tf66 = per_tf_stats(RERUN, src_map)
    tf95 = per_tf_stats(ALL95, src_map)
    pm66 = per_model_medians(RERUN, src_map)
    pm95 = per_model_medians(ALL95, src_map)

    headline = {"rerun_66": h66, "combined_95": h95,
                "top5_improvements_rerun_66": top66_imp,
                "top5_worsenings_rerun_66": top66_wor,
                "top5_improvements_combined_95": top95_imp,
                "top5_worsenings_combined_95": top95_wor,
                "per_timeframe_rerun_66": tf66,
                "per_timeframe_combined_95": tf95,
                "per_model_pooled_medians_rerun_66": pm66,
                "per_model_pooled_medians_combined_95": pm95}
    V2["combined_pooled_headline"] = headline
    json.dump(V2, open(V2_PATH, "w"), indent=1)
    print("combined headline written into results_ml_v2.json")

    def fmt(x):
        return f"{x:.4f}" if isinstance(x, float) else str(x)

    md = []
    md.append("# ML summary v2.1 — shape-only vs shape + v1 terms + NEW v2.1 terms")
    md.append("")
    md.append("Protocol: purged walk-forward, 3 expanding folds (test = 70–80%, 80–90%, "
              "90–100% of the time span by timestamp); a train row is kept only if its "
              "4-bar label window ends at least one full label window before the test "
              "start (t + 8*step <= test start). No shuffled cross-validation. Models: "
              "LightGBM, XGBoost, LogisticRegression, and their soft-vote ensemble. "
              "Outcome: sign of the close 4 bars after completion vs the completion "
              "close; ties excluded. Dataset: 200 coins, 1000 days.")
    md.append("")
    md.append("The ML outputs a direction probability, not a trade, so no fee adjustment "
              "applies at this stage; a tradable edge would additionally have to clear "
              "fees and slippage.")
    md.append("")
    md.append("NEUT patterns (A01, A03, C11, C12, C29) are excluded from the ML — no "
              "direction to predict. L4 confirmation is excluded from both feature sets "
              "(uses candle i+1).")
    md.append("")
    md.append("This re-run covers the 66 directional patterns the multi-source audit "
              "touched. Feature set (b2) = v1 shape features + v1 term features + NEW "
              "v2.1 term features (one flag + underlying continuous value per new "
              "implementable in-main v2.1 condition; yearly OR-pairs as two separate "
              "features; variant-only yearly tidbits excluded). Shape-only (a) numbers "
              "are copied from the first run, not recomputed. Three re-run patterns "
              "(A06, A18, B08) gained no new implementable in-main v2.1 condition, so "
              "(b2) == (b) for them and their first-run numbers are carried over. The "
              "29 directional patterns the audit passed keep their first-run results; "
              "the combined 95-pattern headline below uses v2.1-based numbers where "
              "re-run and first-run numbers where unchanged.")
    md.append("")
    md.append("## Headline (pooled, all 6 timeframes, ensemble) — the 66 re-run patterns")
    md.append("")
    md.append(f"- Patterns with a usable pooled result: {h66['usable_pooled']} of 66.")
    md.append(f"- No usable pooled result (too few occurrences for the walk-forward folds): "
              f"{len(h66['no_usable_pooled_result'])}" +
              (f" — {', '.join(h66['no_usable_pooled_result'])}" if h66['no_usable_pooled_result'] else "."))
    md.append(f"- Claimable (pooled test n >= 1,000): {h66['claimable']}; too little data "
              f"to claim: {h66['too_little_data']} with a result or no result.")
    md.append(f"- Median pooled ensemble AUC, shape-only: {fmt(h66['median_auc_shape_only'])}; "
              f"shape + v2.1 terms: {fmt(h66['median_auc_shape_plus_terms'])}.")
    md.append(f"- Mean pooled ensemble AUC uplift (b2 − a) across claimable patterns: "
              f"{fmt(h66['mean_uplift_claimable'])}; median uplift: {fmt(h66['median_uplift_claimable'])}.")
    md.append(f"- Improve by >= +0.02 AUC with the fuller checklist: {h66['improve_ge_0.02']}; "
              f"worsen by <= −0.02: {h66['worsen_le_-0.02']}; within ±0.02: {h66['within_0.02']}.")
    md.append("")
    md.append("## Headline (pooled, ensemble) — all 95 directional patterns combined")
    md.append("")
    md.append(f"- Patterns with a usable pooled result: {h95['usable_pooled']} of 95.")
    md.append(f"- Claimable (pooled test n >= 1,000): {h95['claimable']}; too little data "
              f"to claim: {h95['too_little_data']}.")
    md.append(f"- Median pooled ensemble AUC, shape-only: {fmt(h95['median_auc_shape_only'])}; "
              f"shape + fuller checklist: {fmt(h95['median_auc_shape_plus_terms'])}.")
    md.append(f"- Mean pooled ensemble AUC uplift (b2 − a) across claimable patterns: "
              f"{fmt(h95['mean_uplift_claimable'])}; median uplift: {fmt(h95['median_uplift_claimable'])}.")
    md.append(f"- Improve by >= +0.02 AUC: {h95['improve_ge_0.02']}; worsen by <= −0.02: "
              f"{h95['worsen_le_-0.02']}; within ±0.02: {h95['within_0.02']}.")
    md.append("")
    md.append("## Top 5 pooled improvements, re-run 66 (ensemble AUC, b2 minus shape-only)")
    md.append("")
    for pid, a, b, u, n in top66_imp:
        md.append(f"- {pid}: {a:.4f} → {b:.4f} (uplift {u:+.4f}), test n={n}")
    md.append("")
    md.append("## Top 5 pooled worsenings, re-run 66")
    md.append("")
    for pid, a, b, u, n in top66_wor:
        md.append(f"- {pid}: {a:.4f} → {b:.4f} (uplift {u:+.4f}), test n={n}")
    md.append("")
    md.append("## Top 5 pooled improvements, all 95 combined")
    md.append("")
    for pid, a, b, u, n in top95_imp:
        md.append(f"- {pid}: {a:.4f} → {b:.4f} (uplift {u:+.4f}), test n={n}")
    md.append("")
    md.append("## Top 5 pooled worsenings, all 95 combined")
    md.append("")
    for pid, a, b, u, n in top95_wor:
        md.append(f"- {pid}: {a:.4f} → {b:.4f} (uplift {u:+.4f}), test n={n}")
    md.append("")
    md.append("## Per-timeframe improve / worsen counts (ensemble, claimable patterns only)")
    md.append("")
    md.append("Re-run 66:")
    md.append("")
    md.append("| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |")
    md.append("|---|---|---|---|---|---|")
    for tf, d in tf66.items():
        mu = f"{d['median_uplift']:+.4f}" if d['median_uplift'] is not None else "—"
        md.append(f"| {tf} | {d['claimable']} | {d['improve']} | {d['worsen']} | {d['within']} | {mu} |")
    md.append("")
    md.append("All 95 combined:")
    md.append("")
    md.append("| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |")
    md.append("|---|---|---|---|---|---|")
    for tf, d in tf95.items():
        mu = f"{d['median_uplift']:+.4f}" if d['median_uplift'] is not None else "—"
        md.append(f"| {tf} | {d['claimable']} | {d['improve']} | {d['worsen']} | {d['within']} | {mu} |")
    md.append("")
    md.append("## Too little data (pooled test n < 1,000 — not claimable), re-run 66")
    md.append("")
    md.append(", ".join(h66['too_little_data_list']) if h66['too_little_data_list'] else "None.")
    md.append("")
    md.append("## Per-model pooled medians (claimable patterns)")
    md.append("")
    md.append("| model | median AUC shape-only | median AUC shape + fuller terms | median uplift |")
    md.append("|---|---|---|---|")
    for model, d in pm95.items():
        md.append(f"| {model} | {d['median_auc_shape_only']:.4f} | {d['median_auc_shape_plus_terms']:.4f} | {d['median_uplift']:+.4f} |")
    md.append("")
    md.append("## Verdict")
    md.append("")
    if h66['mean_uplift_claimable'] is not None and abs(h66['mean_uplift_claimable']) < 0.01 \
       and h66['improve_ge_0.02'] <= 2 and h66['worsen_le_-0.02'] <= 2:
        md.append("Adding the fuller v2.1 checklist as ML features does not change the "
                  "first run's verdict: the mean pooled ensemble AUC uplift across "
                  f"claimable re-run patterns is {h66['mean_uplift_claimable']:+.4f} "
                  f"(median {h66['median_uplift_claimable']:+.4f}), essentially zero. "
                  f"Only {h66['improve_ge_0.02']} of {h66['claimable']} claimable patterns "
                  f"improve by >= +0.02 and {h66['worsen_le_-0.02']} worsen by that much; "
                  f"the other {h66['within_0.02']} sit within ±0.02. The fuller checklist "
                  "does not give the ML anything the shape and the v1 terms do not already "
                  "contain. Absolute AUCs sit near chance (around 0.50–0.53), so neither "
                  "feature set is a tradable edge — the checklist is not the missing ingredient.")
    else:
        md.append(f"The fuller v2.1 checklist moves the needle by "
                  f"{h66['mean_uplift_claimable']:+.4f} mean pooled ensemble AUC uplift "
                  f"(median {h66['median_uplift_claimable']:+.4f}) across claimable re-run "
                  f"patterns: {h66['improve_ge_0.02']} improve by >= +0.02, "
                  f"{h66['worsen_le_-0.02']} worsen by <= −0.02, {h66['within_0.02']} within "
                  f"±0.02. Absolute AUCs still sit near chance (around 0.50–0.53), so "
                  f"neither feature set is a tradable edge on its own.")
    md.append("")
    md.append("## Per-pattern feature lists")
    md.append("")
    md.append("See `ml_features_v2/FEATURES-v2.md` for every re-run pattern: each NEW "
              "v2.1 term feature with its source condition (layer + setter), the full "
              "(b2) term column list, and every v2.1 condition excluded from the ML "
              "with its reason. The first run's per-pattern lists are in "
              "`ml_features/FEATURES.md`. New feature columns are in "
              "`ml_features_v2/{pattern}_{timeframe}.npz` (`X_new`, `new_cols`), "
              "row-aligned to the v1 tables (timestamps verified equal).")
    md.append("")
    open(os.path.join(HERE, "ml-summary-v2.md"), "w").write("\n".join(md))
    print("ml-summary-v2.md written")
    print(json.dumps({"rerun_66": h66, "combined_95": h95}, indent=1))

if __name__ == "__main__":
    main()
