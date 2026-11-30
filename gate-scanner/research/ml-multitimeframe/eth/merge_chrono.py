"""Merge chronological (primary) + diagnostics into results_eth.json."""
import json

OUT = "/home/hatch/workspace/gate-scanner/research/ml-multitimeframe/eth/"
res = json.load(open(OUT + "results_eth.json"))
chrono = json.load(open(OUT + "chronological_eth.json"))
diag = json.load(open(OUT + "diagnostics_eth.json"))

res["primary_result"] = {
    "which": "chronological_70_30",
    "why": "Shuffled StratifiedKFold inflates results on this data: rows t "
           "and t+1 share 23/24h of the forward window, and h4 features are "
           "constant over 4h blocks, so random folds put near-duplicates "
           "across the train/test boundary (PEPE worker found the same: "
           "h4/HGB dir24 shuffled AUC 0.747 vs chronological 0.535). The "
           "chronological split (train first 70pct, test last 30pct) is the "
           "honest forward test and is reported as PRIMARY. Shuffled-KFold "
           "numbers are kept as secondary for comparability.",
}
res["chronological"] = chrono["chronological"]
res["chronological_method"] = chrono["method"]
res["chronological_test_window"] = {
    "first": chrono["test_first_timestamp_utc"],
    "last": chrono["test_last_timestamp_utc"],
    "n_train": chrono["n_train"],
    "n_test": chrono["n_test"],
}
res["best_chronological_dir24_cell"] = chrono["best_chronological_dir24_cell"]
res["overfit_gap_chain_best_chrono_cell"] = chrono[
    "overfit_gap_chain_best_chrono_cell"]
best_chrono = {}
for t in ["dir24", "big_up", "big_down"]:
    rows = [v for v in chrono["chronological"].values() if v["target"] == t]
    best_chrono[t] = max(rows, key=lambda v: v["auc"])
res["best_chronological_per_target"] = best_chrono
best_shuf = {}
for t in ["dir24", "big_up", "big_down"]:
    rows = [v for v in res["results"].values() if v["target"] == t]
    best_shuf[t] = max(rows, key=lambda v: v["auc_pooled"])
res["best_shuffled_per_target_SECONDARY"] = best_shuf
res["robustness_diagnostics"] = diag

json.dump(res, open(OUT + "results_eth.json", "w"), indent=2)
print("merged. keys:", list(res.keys()))
print("best chrono per target:")
for t, v in best_chrono.items():
    print(f"  {t}: {v['set']}|{v['model']} acc {v['acc']:.4f} auc {v['auc']:.4f} base {v['baseline_majority_acc_test']:.4f}")
print("best shuffled per target (SECONDARY):")
for t, v in best_shuf.items():
    print(f"  {t}: {v['set']}|{v['model']} acc {v['acc_pooled']:.4f} auc {v['auc_pooled']:.4f} base {v['baseline_majority_acc']:.4f}")
print("shuffled h1-only dir24:",
      {k: round(v['auc_pooled'], 4) for k, v in res['results'].items()
       if v['set'] == 'h1' and v['target'] == 'dir24'})
print("effective_n:", res["effective_n"], "| balances:", res["class_balances"])
print("overfit gap (best shuffled cell):", res["overfit_gap_best_cell"])
