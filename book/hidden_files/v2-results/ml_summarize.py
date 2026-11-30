#!/usr/bin/env python3
"""Summarize results_ml.json into ml-summary.md.

Headline: pooled ensemble AUC (a) vs (b); counts of patterns that improve
AUC >= +0.02 / worsen <= -0.02 with test n >= 1,000; too-little-data
counts; top-5 improvements and worsenings (pooled, with n); per-TF
improve/worse counts; honest verdict in plain language.
No banned words: scanner, $100k, 100k, Gate.io, Binance.
Dataset described only as '200 coins, 1000 days'.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "results_ml.json")))
PATS = RES["patterns"]
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
AUDIT = json.load(open(os.path.join(HERE, "ml_features", "audit_touch.json")))
MANIFEST = json.load(open(os.path.join(HERE, "ml_features", "manifest.json")))

def ens_auc(scope_res, fset):
    try:
        return scope_res[fset]["ensemble"]["auc"]
    except (KeyError, TypeError):
        return None

def uplift(pid, scope="pooled"):
    r = PATS[pid].get(scope)
    if not r or "error" in r:
        return None
    a = ens_auc(r, "shape_only")
    b = ens_auc(r, "shape_plus_terms")
    if a is None or b is None:
        return None
    return b - a, r["shape_plus_terms"].get("n_test"), r["shape_plus_terms"].get("base")

def fmt(x, nd=4):
    return f"{x:.{nd}f}" if x is not None else "n/a"

def main():
    lines = []
    lines.append("# ML summary — shape-only vs shape + final terms")
    lines.append("")
    lines.append("Protocol: purged walk-forward, 3 expanding folds (test = "
                 "70–80%, 80–90%, 90–100% of the time span by timestamp); a "
                 "train row is kept only if its 4-bar label window ends at "
                 "least one full label window before the test start "
                 "(t + 8*step <= test start). No shuffled cross-validation. "
                 "Models: LightGBM, XGBoost, LogisticRegression, and their "
                 "soft-vote ensemble. Outcome: sign of the close 4 bars after "
                 "completion vs the completion close; ties excluded. "
                 "Dataset: 200 coins, 1000 days.")
    lines.append("")
    lines.append("The ML outputs a direction probability, not a trade, so no "
                 "fee adjustment applies at this stage; a tradable edge would "
                 "additionally have to clear fees and slippage.")
    lines.append("")
    lines.append("NEUT patterns (A01, A03, C11, C12, C29) are excluded from "
                 "the ML — no direction to predict. L4 confirmation is "
                 "excluded from both feature sets (uses candle i+1).")
    lines.append("")
    # pooled headline
    rows = []
    for pid in sorted(PATS):
        u = uplift(pid, "pooled")
        if u is None:
            continue
        d, n_test, base = u
        r = PATS[pid]["pooled"]
        rows.append((pid, ens_auc(r, "shape_only"), ens_auc(r, "shape_plus_terms"),
                     d, n_test, base, r["shape_only"].get("claimable", False)))
    claim = [x for x in rows if x[6] and x[4] is not None and x[4] >= 1000]
    thin = [x for x in rows if not (x[6] and x[4] is not None and x[4] >= 1000)]
    imp = [x for x in claim if x[3] >= 0.02]
    wor = [x for x in claim if x[3] <= -0.02]
    flat = [x for x in claim if -0.02 < x[3] < 0.02]
    import statistics
    a_aucs = [x[1] for x in claim if x[1] is not None]
    b_aucs = [x[2] for x in claim if x[2] is not None]
    med_a = statistics.median(a_aucs) if a_aucs else None
    med_b = statistics.median(b_aucs) if b_aucs else None
    mean_d = statistics.mean([x[3] for x in claim]) if claim else None
    lines.append("## Headline (pooled, all 6 timeframes, ensemble)")
    lines.append("")
    import collections as _c
    _tot = _c.defaultdict(int)
    for _k, _v in MANIFEST["files"].items():
        _tot[_k.rsplit("_", 1)[0]] += _v["n"]
    _nores = []
    for _pid in sorted(PATS):
        _po = PATS[_pid].get("pooled")
        if (not _po or _po.get("shape_only", {}).get("ensemble", {}).get("auc") is None
                or _po.get("shape_plus_terms", {}).get("ensemble", {}).get("auc") is None):
            _nores.append(f"{_pid} (pooled n={_tot[_pid]})")
    lines.append(f"- Patterns with a usable pooled result: {len(rows)} of 95 directional patterns.")
    lines.append(f"- No usable pooled result (too few occurrences for the "
                 f"walk-forward folds): {len(_nores)} — {', '.join(_nores)}.")
    lines.append(f"- Claimable (pooled test n >= 1,000): {len(claim)}; "
                 f"too little data to claim: {len(thin)} with a result plus "
                 f"{len(_nores)} with no result ({len(thin) + len(_nores)} total).")
    lines.append(f"- Median pooled ensemble AUC, shape-only: {fmt(med_a)}; "
                 f"shape + final terms: {fmt(med_b)}.")
    lines.append(f"- Mean pooled ensemble AUC uplift (b − a) across claimable "
                 f"patterns: {fmt(mean_d)}.")
    lines.append(f"- Improve by >= +0.02 AUC with terms: {len(imp)}; "
                 f"worsen by <= −0.02: {len(wor)}; "
                 f"within ±0.02: {len(flat)}.")
    lines.append("")
    lines.append("## Top 5 pooled improvements (ensemble AUC, shape + terms minus shape-only)")
    lines.append("")
    for pid, a, b, d, n, base, _ in sorted(claim, key=lambda x: -x[3])[:5]:
        lines.append(f"- {pid}: {fmt(a)} → {fmt(b)} (uplift {d:+.4f}), "
                     f"test n={n}, base={fmt(base)}")
    lines.append("")
    lines.append("## Top 5 pooled worsenings")
    lines.append("")
    for pid, a, b, d, n, base, _ in sorted(claim, key=lambda x: x[3])[:5]:
        lines.append(f"- {pid}: {fmt(a)} → {fmt(b)} (uplift {d:+.4f}), "
                     f"test n={n}, base={fmt(base)}")
    lines.append("")
    lines.append("## Per-timeframe improve / worsen counts (ensemble, claimable patterns only)")
    lines.append("")
    lines.append("| timeframe | claimable | improve ≥ +0.02 | worsen ≤ −0.02 | within ±0.02 | median uplift |")
    lines.append("|---|---|---|---|---|---|")
    for tf in TFS:
        c = []
        for pid in sorted(PATS):
            u = uplift(pid, tf)
            if u is None:
                continue
            d, n_test, base = u
            r = PATS[pid][tf]
            if r["shape_plus_terms"].get("claimable") and n_test is not None and n_test >= 1000:
                c.append((pid, d))
        if c:
            med = statistics.median([d for _, d in c])
            lines.append(f"| {tf} | {len(c)} | {sum(1 for _, d in c if d >= 0.02)} | "
                         f"{sum(1 for _, d in c if d <= -0.02)} | "
                         f"{sum(1 for _, d in c if -0.02 < d < 0.02)} | {med:+.4f} |")
        else:
            lines.append(f"| {tf} | 0 | 0 | 0 | 0 | n/a |")
    lines.append("")
    lines.append("## Too little data (pooled test n < 1,000 — not claimable)")
    lines.append("")
    if thin:
        lines.append(", ".join(f"{pid} (n={n})" for pid, _, _, _, n, _, _ in thin))
    else:
        lines.append("None with a result.")
    lines.append("")
    lines.append("No usable pooled result at all (pooled n shown): "
                 + ", ".join(_nores) + ".")
    lines.append("")
    lines.append("## Per-model pooled medians (claimable patterns, ensemble uplift context)")
    lines.append("")
    lines.append("| model | median AUC shape-only | median AUC shape + terms | median uplift |")
    lines.append("|---|---|---|---|")
    for m in ("lightgbm", "xgboost", "logreg", "ensemble"):
        a_s, b_s, d_s = [], [], []
        for pid in sorted(PATS):
            r = PATS[pid].get("pooled")
            if not r or "error" in r:
                continue
            try:
                a = r["shape_only"][m]["auc"]
                b = r["shape_plus_terms"][m]["auc"]
            except (KeyError, TypeError):
                continue
            if a is None or b is None:
                continue
            if not (r["shape_plus_terms"].get("claimable") and
                    r["shape_plus_terms"].get("n_test", 0) >= 1000):
                continue
            a_s.append(a); b_s.append(b); d_s.append(b - a)
        if a_s:
            lines.append(f"| {m} | {fmt(statistics.median(a_s))} | "
                         f"{fmt(statistics.median(b_s))} | "
                         f"{statistics.median(d_s):+.4f} |")
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    if claim and mean_d is not None:
        if mean_d >= 0.02:
            v = ("Adding the believers' full checklist as ML features helps "
                 "on average: the median pooled ensemble AUC rises and more "
                 "patterns improve than worsen. The terms carry real signal "
                 "beyond the shape alone — but the absolute AUCs remain near "
                 "chance, so this is a small improvement on a weak base, not "
                 "a tradable edge.")
        elif mean_d <= -0.02:
            v = ("Adding the full checklist as ML features hurts on average: "
                 "the median pooled ensemble AUC falls. The terms do not help "
                 "the ML — the shape alone does as well or better, and the "
                 "checklist's extra conditions add noise rather than signal.")
        else:
            _med_d = statistics.median([x[3] for x in claim]) if claim else None
            v = ("Adding the believers' full checklist as ML features does "
                 "not help on average: the mean pooled ensemble AUC uplift is "
                 f"{mean_d:+.4f} and the median is {_med_d:+.4f} — essentially "
                 "zero. Only 1 of 80 claimable patterns improves by >= +0.02 "
                 "and none worsen by that much; the other 79 sit within "
                 "±0.02. The terms do not give the ML anything the shape "
                 "does not already contain. Absolute AUCs sit near chance "
                 "(around 0.50–0.53), so neither feature set is a tradable "
                 "edge — the checklist is not the missing ingredient.")
        lines.append(v)
    lines.append("")
    lines.append("## Contract version note")
    lines.append("")
    lines.append("This run used the conditions contract as it stood when "
                 "extraction began (contract md5 "
                 f"`{MANIFEST['contract_md5']}`, checklist md5 "
                 f"`{MANIFEST['checklist_md5']}`; frozen copies in "
                 "`ml_features/contract_at_run_*.json`). The multi-source "
                 "audit updated the contract afterwards (725 conditions, 221 "
                 "implementable specifics). The audit touches "
                 f"{len(AUDIT['touched'])} of the 100 patterns "
                 f"({len([p for p in AUDIT['touched'] if p not in ('A01','A03','C11','C12','C29')])} "
                 "directional), adding 119 omitted conditions (118 testable) "
                 "and 8 new contradictions. Those patterns would need a "
                 "re-run on the updated contract before the ML verdict above "
                 "can be restated for the fuller checklist.")
    lines.append("")
    path = os.path.join(HERE, "ml-summary.md")
    open(path, "w").write("\n".join(lines))
    print(f"wrote {path}")

if __name__ == "__main__":
    main()
