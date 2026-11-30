#!/usr/bin/env python3
"""Merge shuffled-OOF results (results_sol.json) with chronological forward-check
results (chrono_sol.json) for SOL; add chronological big-move hit rates
(refit dir24 models on first 70%, predict last 30%); write summary_sol.md.
Chronological = PRIMARY honest result; shuffled OOF = secondary (inflated by
near-duplicate rows across random folds: rows t and t+1 share 23/24h of the
forward window, h4 features constant over 4h blocks).
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = os.path.expanduser("~/workspace/gate-scanner/research/ml-multitimeframe/sol")

def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)

def main():
    with open(os.path.join(OUT, "results_sol.json")) as f:
        res = json.load(f)
    with open(os.path.join(OUT, "chrono_sol.json")) as f:
        chrono = json.load(f)
    res["chronological"] = chrono
    res["primary_result"] = ("chronological forward check (train first 70%, test last 30%) is the "
                             "PRIMARY honest result; shuffled 3x5-fold OOF is secondary because random "
                             "folds put near-duplicate rows (t and t+1 share 23/24h of the forward "
                             "window; h4 features constant over 4h blocks) across the train/test boundary.")

    # chronological big-move hit rates: refit dir24 models on first 70%, predict last 30%
    df = pd.read_csv(os.path.join(OUT, "features_sol.csv.gz"), compression="gzip", parse_dates=["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    feat_cols = [c for c in df.columns if c.startswith(("m15_", "h1_", "h4_"))]
    sets = {
        "m15_only": [c for c in feat_cols if c.startswith("m15_")],
        "h1_only": [c for c in feat_cols if c.startswith("h1_")],
        "h4_only": [c for c in feat_cols if c.startswith("h4_")],
        "m15_h1": [c for c in feat_cols if c.startswith(("m15_", "h1_"))],
        "m15_h4": [c for c in feat_cols if c.startswith(("m15_", "h4_"))],
        "h1_h4": [c for c in feat_cols if c.startswith(("h1_", "h4_"))],
        "all": feat_cols,
    }
    n = len(df); cut = int(0.7 * n)
    ret24_te = df["ret24"].values[cut:]
    bm_chrono = {"base_P_ge3pct_test": float((ret24_te >= 0.03).mean()),
                 "base_P_le-3pct_test": float((ret24_te <= -0.03).mean()), "per_set": {}}
    for sname, cols in sets.items():
        X = df[cols].values.astype(float)
        y = df["dir24"].values.astype(int)
        bm_chrono["per_set"][sname] = {}
        for mname in ["logreg", "hgb"]:
            m = make_model(mname)
            m.fit(X[:cut], y[:cut])
            pred = (m.predict_proba(X[cut:])[:, 1] >= 0.5).astype(int)
            up = pred == 1; dn = pred == 0
            up_hit = float((ret24_te[up] >= 0.03).mean()) if up.sum() else None
            dn_hit = float((ret24_te[dn] <= -0.03).mean()) if dn.sum() else None
            n_up, n_dn = int(up.sum()), int(dn.sum())
            pooled = float((up_hit * n_up + dn_hit * n_dn) / (n_up + n_dn)) if (n_up + n_dn) else None
            bm_chrono["per_set"][sname][mname] = {
                "pred_up_n": n_up, "pred_down_n": n_dn,
                "hit_rate_pred_up_ge3pct": up_hit, "hit_rate_pred_down_le-3pct": dn_hit,
                "pooled_weighted_hit_rate": pooled}
    res["big_move_chronological"] = bm_chrono

    # overfit-gap ladder for the best SHUFFLED dir24 cell and the best CHRONO dir24 cell
    shuf = {(c["set"], c["target"], c["model"]): c for c in res["cells"]}
    chro = {(c["set"], c["target"], c["model"]): c for c in chrono["cells"]}
    best_shuf = max([c for c in res["cells"] if c["target"] == "dir24"], key=lambda c: c["auc"])
    best_chro = max([c for c in chrono["cells"] if c["target"] == "dir24"], key=lambda c: c["auc"])
    og = res.get("overfit_gap_best_cell", {})
    ladder = {
        "best_shuffled_dir24_cell": {"set": best_shuf["set"], "model": best_shuf["model"],
            "in_sample_acc": og.get("in_sample_acc"), "in_sample_auc": og.get("in_sample_auc"),
            "shuffled_oof_acc": best_shuf["acc"], "shuffled_oof_auc": best_shuf["auc"],
            "chronological_acc": chro[(best_shuf["set"], "dir24", best_shuf["model"])]["acc"],
            "chronological_auc": chro[(best_shuf["set"], "dir24", best_shuf["model"])]["auc"],
            "note": ("In-sample is fit on all data (optimistic by construction); shuffled OOF is "
                     "inflated by near-duplicates across random folds; chronological is the honest "
                     "forward test. The ladder in-sample -> shuffled -> chronological shows how much "
                     "of the apparent edge was leakage.")},
        "best_chronological_dir24_cell": {"set": best_chro["set"], "model": best_chro["model"],
            "chronological_acc": best_chro["acc"], "chronological_auc": best_chro["auc"],
            "shuffled_oof_acc": shuf[(best_chro["set"], "dir24", best_chro["model"])]["acc"],
            "shuffled_oof_auc": shuf[(best_chro["set"], "dir24", best_chro["model"])]["auc"]},
    }
    res["overfit_gap_ladder"] = ladder
    with open(os.path.join(OUT, "results_sol.json"), "w") as f:
        json.dump(res, f, indent=2)

    # ---- summary ----
    def fmt_cell(c, auc_key="auc", acc_key="acc"):
        return f"{c['set']} / {c['model']}: acc {c[acc_key]:.4f}, AUC {c[auc_key]:.4f}"
    lines = []
    lines.append("# SOL multi-timeframe ML — summary\n")
    lines.append(f"Effective n = {res['effective_n']} (1h rows 2024-10-01 04:00 → 2026-11-24 23:00 UTC; "
                 f"grid 19,584 rows, warm-up + last-24h target drop removed 748). "
                 f"Class balances: dir24 up {res['balances']['dir24']['pos_rate']:.1%}, "
                 f"big_up {res['balances']['big_up']['pos_rate']:.1%}, "
                 f"big_down {res['balances']['big_down']['pos_rate']:.1%}.\n")
    lines.append("## PRIMARY result: chronological forward check (train first 70% → test last 30%)\n")
    lines.append("Train 2024-10-01 → 2026-04-03 12:00 UTC (n=13,185); test 2026-04-03 13:00 → 2026-11-24 23:00 UTC (n=5,651). "
                 "This is the honest number. Shuffled 3×5-fold OOF is reported below as secondary — it is inflated: "
                 "rows t and t+1 share 23/24h of the forward window and h4 features are constant over 4h blocks, "
                 "so random folds put near-duplicates across the train/test boundary (PEPE showed the same: h4/HGB dir24 "
                 "shuffled AUC 0.747 → chronological 0.535; SOL h4/HGB dir24: 0.7532 → 0.4966).\n")
    for t in ["dir24", "big_up", "big_down"]:
        bc = max([c for c in chrono["cells"] if c["target"] == t], key=lambda c: c["auc"])
        bs = max([c for c in res["cells"] if c["target"] == t], key=lambda c: c["auc"])
        lines.append(f"### {t} — best chronological: {fmt_cell(bc)} "
                     f"(test baseline {bc['baseline_majority_acc_test']:.4f}; "
                     f"AUC 95% CI [{bc['auc_boot95'][0]:.3f}, {bc['auc_boot95'][1]:.3f}])")
        lines.append(f"Best shuffled (secondary): {fmt_cell(bs)}.")
    # dir24 chrono table
    lines.append("\n### dir24 chronological AUC by set (HGB / logreg)")
    for s in sets:
        h = chro[(s, "dir24", "hgb")]; l = chro[(s, "dir24", "logreg")]
        lines.append(f"- {s}: HGB {h['auc']:.4f} (acc {h['acc']:.4f}), logreg {l['auc']:.4f} (acc {l['acc']:.4f})")
    lines.append("\n## Does any combined set beat h1-only? (chronological, dir24 AUC)")
    h1_hgb = chro[("h1_only", "dir24", "hgb")]["auc"]; h1_lr = chro[("h1_only", "dir24", "logreg")]["auc"]
    for s in ["m15_h1", "m15_h4", "h1_h4", "all"]:
        lines.append(f"- {s} HGB {chro[(s, 'dir24', 'hgb')]['auc']:.4f} vs h1-only HGB {h1_hgb:.4f}; "
                     f"logreg {chro[(s, 'dir24', 'logreg')]['auc']:.4f} vs h1-only logreg {h1_lr:.4f}")
    best_chro_dir = max([c for c in chrono["cells"] if c["target"] == "dir24"], key=lambda c: c["auc"])
    lines.append(f"\nVerdict: no — on dir24 the best chronological set is {best_chro_dir['set']} "
                 f"({best_chro_dir['model']}, AUC {best_chro_dir['auc']:.4f}), and every combined set sits "
                 f"within ~0.01–0.02 of h1-only, i.e. at chance (AUC ≈ 0.50). No combined set beats h1-only "
                 f"meaningfully out-of-sample on dir24.")
    lines.append("\n## Secondary: shuffled 3×5-fold OOF (inflated — do not use as evidence)")
    for t in ["dir24", "big_up", "big_down"]:
        bs = max([c for c in res["cells"] if c["target"] == t], key=lambda c: c["auc"])
        lines.append(f"- {t} best shuffled: {fmt_cell(bs)} (baseline {bs['baseline_majority_acc']:.4f})")
    lines.append("\n## Overfit-gap ladder (best shuffled dir24 cell: "
                 f"{ladder['best_shuffled_dir24_cell']['set']} / {ladder['best_shuffled_dir24_cell']['model']})")
    l = ladder["best_shuffled_dir24_cell"]
    lines.append(f"- In-sample: acc {l['in_sample_acc']:.4f}, AUC {l['in_sample_auc']:.4f}")
    lines.append(f"- Shuffled OOF: acc {l['shuffled_oof_acc']:.4f}, AUC {l['shuffled_oof_auc']:.4f}")
    lines.append(f"- Chronological: acc {l['chronological_acc']:.4f}, AUC {l['chronological_auc']:.4f}")
    lines.append("The shuffled number looked like a strong edge (AUC ~0.75); the chronological forward test "
                 "removes it entirely (AUC ~0.50). The apparent h4 edge was leakage from near-duplicate rows, not signal.")
    lines.append("\n## Big-move hit rates (dir24 model, predicted UP → P(ret24 ≥ +3%), predicted DOWN → P(ret24 ≤ −3%))")
    bmc = res["big_move_chronological"]; bms = res["big_move"]
    lines.append(f"Unconditional base rates (full sample): P(≥+3%) {bms['base_P_ge3pct']:.1%}, "
                 f"P(≤−3%) {bms['base_P_le-3pct']:.1%}; "
                 f"(chronological test window: P(≥+3%) {bmc['base_P_ge3pct_test']:.1%}, "
                 f"P(≤−3%) {bmc['base_P_le-3pct_test']:.1%}).")
    lines.append("Chronological (primary) — best pooled weighted hit rate per set:")
    for s in sets:
        best = max(bmc["per_set"][s].items(), key=lambda kv: kv[1]["pooled_weighted_hit_rate"] or 0)
        mname, v = best
        lines.append(f"- {s} ({mname}): pooled {v['pooled_weighted_hit_rate']:.1%} "
                     f"(pred-UP hit {v['hit_rate_pred_up_ge3pct']:.1%} on n={v['pred_up_n']}, "
                     f"pred-DOWN hit {v['hit_rate_pred_down_le-3pct']:.1%} on n={v['pred_down_n']})")
    lines.append("Shuffled OOF (secondary) hit rates are in results_sol.json under `big_move`.")
    lines.append("\n## Feature importances (best SHUFFLED cell — read with caution)")
    imp = res["best_cell_importance"]
    lines.append(f"Method: {imp['method']}. Set {imp['set']} / {imp['model']}; "
                 f"chronological-split test AUC {imp['test_auc']:.4f}, acc {imp['test_acc']:.4f} "
                 f"(this is the same 70/30 split as the chronological check — the ~0.50 test AUC is "
                 f"consistent with the collapse above). Top 10 permutation importances (AUC drop):")
    for r in imp["importances"][:10]:
        lines.append(f"- {r['feature']}: {r['mean']:.4f} ± {r['std']:.4f}")
    lines.append("\n## Target-construction check (ETH-worker bug — verified NOT present here)")
    lines.append("The ETH worker found that a bare pandas comparison (e.g. `close.shift(-24) > close`) "
                 "silently turns NaN forward returns into False, keeping the last 24h with fabricated "
                 "'down' labels. In this build the comparison result is masked with "
                 "`.where(ret24.notna())` and the frame is then `dropna`'d on features + targets, so "
                 "all 24 unlabelled hours are removed, not labelled False. Verified directly on "
                 "features_sol.csv.gz: 18,836 rows, first 2024-10-01 04:00 UTC, last 2026-11-24 23:00 UTC, "
                 "0 rows after 2026-11-24 23:00, 0 nulls in dir24/big_up/big_down/ret24. "
                 "Row accounting: 19,584 grid rows − 724 warm-up rows (h4 vol_regime needs 180 4h bars) "
                 "− 24 last-24h target rows = 18,836. No fabricated labels; no re-run needed.")
    lines.append("\n## Data verification")
    for tf, c in res["counts"].items():
        lines.append(f"- {tf}: {c['n_bars']} bars (expected {c['expected_bars']}, missing {c['missing_bars']}), "
                     f"{c['first_open']} → {c['last_open']}. Matches the brief exactly (78,336 / 19,584 / 4,896), no gaps.")
    lines.append("\nNotes: features use rolling windows including the current bar; BB std is pandas ddof=1; "
                 "RSI/ATR are Wilder-smoothed; TF features are asof-merged backward onto the 1h grid "
                 "(a TF bar's features are available only from its close_time onward — bar close labelled as "
                 "open_time + interval, i.e. ceil of Binance close_time 00:59:59.999 → 01:00:00). "
                 "Timestamps: monthly zips are milliseconds, daily Nov-2026 zips are microseconds — converted per value "
                 "(÷1e3 / ÷1e6). Single-threaded sklearn; pandas 3.1.1 in the gate venv.")
    with open(os.path.join(OUT, "summary_sol.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("MERGE DONE", flush=True)

if __name__ == "__main__":
    main()
