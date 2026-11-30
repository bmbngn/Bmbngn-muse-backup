"""LINK: merge chrono check into results_link.json + permutation importance
for the chronological-best dir24 cell (m15_h4 / hgb)."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score

OUT = Path.home() / "workspace/gate-scanner/research/ml-multitimeframe/link"

results = json.load(open(OUT / "results_link.json"))
chrono = json.load(open(OUT / "chrono_link.json"))
cmap = {(r["feature_set"], r["target"], r["model"]): r for r in chrono["table"]}

# merge chrono + in-sample into the main (shuffled) table
for row in results["table"]:
    c = cmap[(row["feature_set"], row["target"], row["model"])]
    row["chrono_test_acc"] = c["chrono_test_acc"]
    row["chrono_test_auc"] = c["chrono_test_auc"]
    row["insample_train_acc"] = c["insample_train_acc"]
    row["insample_train_auc"] = c["insample_train_auc"]
    row["majority_baseline_acc_test"] = c["majority_baseline_acc_test"]

results["chronological_forward_check"] = chrono

# best cell per target by CHRONOLOGICAL test AUC (primary honest criterion)
best_chrono = {}
for tgt in ("dir24", "big_up", "big_down"):
    cand = [r for r in results["table"] if r["target"] == tgt]
    b = max(cand, key=lambda r: r["chrono_test_auc"])
    best_chrono[tgt] = {k: b[k] for k in (
        "feature_set", "model", "n_features", "chrono_test_acc", "chrono_test_auc",
        "acc", "auc", "insample_train_acc", "insample_train_auc",
        "majority_baseline_acc", "majority_baseline_acc_test")}
results["best_cell_chronological"] = best_chrono

# overfit-gap chain for the headline (shuffled-best) dir24 cell
sh = next(r for r in results["table"]
          if r["feature_set"] == "h4_only" and r["target"] == "dir24" and r["model"] == "hgb")
results["overfit_gap_chain"] = {
    "cell": "h4_only / hgb / dir24 (best by shuffled OOF AUC)",
    "insample_train_auc": sh["insample_train_auc"],
    "insample_train_acc": sh["insample_train_acc"],
    "shuffled_oof_auc": sh["auc"],
    "shuffled_oof_acc": sh["acc"],
    "chrono_test_auc": sh["chrono_test_auc"],
    "chrono_test_acc": sh["chrono_test_acc"],
    "note": "In-sample (train on first 70%, scored on same 70%) 0.845 -> shuffled 5-fold OOF "
            "0.778 -> chronological last-30% holdout 0.539. The shuffled number is inflated by "
            "temporal overlap: rows t and t+1 share 23/24h of the forward window and h4 features "
            "are constant over 4h blocks, so random folds put near-duplicates across the "
            "train/test boundary. The chronological number is the honest one.",
}
# same chain for the chronological-best dir24 cell
bc = best_chrono["dir24"]
results["overfit_gap_chain_chrono_best_dir24"] = {
    "cell": f"{bc['feature_set']} / {bc['model']} / dir24 (best by chronological test AUC)",
    "insample_train_auc": bc["insample_train_auc"],
    "insample_train_acc": bc["insample_train_acc"],
    "shuffled_oof_auc": bc["auc"],
    "shuffled_oof_acc": bc["acc"],
    "chrono_test_auc": bc["chrono_test_auc"],
    "chrono_test_acc": bc["chrono_test_acc"],
}

# determinism note: HGB early stopping (auto, n_train>10000) uses a random
# validation split, so repeat runs wobble ~+-0.01 AUC. The overfit_gap_best_cell
# chrono value (0.5492, first run) vs chrono table (0.5387, second run) is that wobble.
results["method_notes"] = results.get("method_notes", {})
results["method_notes"]["hgb_nondeterminism"] = (
    "HistGradientBoostingClassifier was run with the specified params and all other defaults, "
    "including early_stopping='auto', which activates for n_train>10000 and splits a random 10% "
    "validation set (random_state unset). Repeat runs of the same cell therefore wobble ~+-0.01 AUC. "
    "E.g. h4_only/hgb/dir24 chronological test AUC was 0.5492 in the first run (overfit_gap_best_cell) "
    "and 0.5387 in the chrono-table run. No conclusion in this report depends on a gap that small."
)
results["method_notes"]["chronological_is_primary"] = (
    "Shuffled StratifiedKFold OOF numbers are reported as specified, but they are NOT the honest "
    "estimate for this task: 1h-sampled rows with a 24h forward horizon overlap 23/24h with their "
    "neighbours, and h4 features are constant over 4h blocks, so random folds leak near-duplicates "
    "across the train/test boundary. The chronological 70/30 forward check is the primary result; "
    "the shuffled numbers are secondary."
)

# permutation importance for the chronological-best dir24 cell (m15_h4 / hgb)
df = pd.read_csv(OUT / "features_link.csv.gz")
cols = [f"m15_{s}" for s in ("mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma", "vol_ratio", "vol_regime", "ret1")] + \
       [f"h4_{s}" for s in ("mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma", "vol_ratio", "vol_regime", "ret1")]
X = df[cols].to_numpy(dtype=np.float64)
y = df["dir24"].to_numpy(dtype=int)
split = int(0.7 * len(df))
model = HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.1)
model.fit(X[:split], y[:split])
print("chrono-best dir24 cell test AUC:", roc_auc_score(y[split:], model.predict_proba(X[split:])[:, 1]), flush=True)
pi = permutation_importance(model, X[split:], y[split:], n_repeats=5,
                            random_state=0, scoring="roc_auc", n_jobs=1)
order = np.argsort(-pi.importances_mean)
imps = [{"feature": cols[i], "mean_auc_drop": float(pi.importances_mean[i]),
         "sd": float(pi.importances_std[i])} for i in order]
results["permutation_importance_chrono_best_dir24"] = {
    "feature_set": "m15_h4", "model": "hgb", "target": "dir24",
    "method": "permutation_importance, model trained on first 70% chronological, scored on last 30% "
              "chronological, scoring=roc_auc, n_repeats=5, random_state=0",
    "top10": imps[:10], "all": imps,
}

with open(OUT / "results_link.json", "w") as f:
    json.dump(results, f, indent=2)
print("merged + saved results_link.json", flush=True)
print("best chrono per target:")
for tgt, b in best_chrono.items():
    print(f"  {tgt}: {b['feature_set']} / {b['model']} chrono AUC {b['chrono_test_auc']:.4f} "
          f"acc {b['chrono_test_acc']:.4f} (shuffled AUC {b['auc']:.4f})")
print("chrono-best dir24 top10:", [(i['feature'], round(i['mean_auc_drop'], 4)) for i in imps[:10]])
