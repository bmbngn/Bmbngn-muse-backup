#!/usr/bin/env python3
"""Train ML on the sweep points: can any learnable combination of the
scanner's own features predict which hypothetical trades win?

Data: replay/sweep_results.jsonl (150 rows, full_out + outcome) and
ml150/rerun50.jsonl (the original 50 points re-run through the same
sweep harness so they carry full_out too). Report n=150 and n=200
SEPARATELY.

Targets: primary win_gross (blended P&L > 0 over 24h at the scanner's
levels); secondary direction_right.

Models (all stratified 5-fold CV, repeated 3x with different seeds;
never report in-sample accuracy as evidence):
  (a) regularized logistic regression (StandardScaler + LogReg C=1.0)
  (b) HistGradientBoosting (max_depth=2) and RandomForest
      (max_depth=3, min_samples_leaf=5)
  (c) interpretable weight search over 6 components (ML direction,
      anchor freshness, reversal, RSI fade, ratio, vol): grid
      w in {0, 0.5, 1.0} per component, scored by CV AUC, evaluated
      with NESTED CV (inner 4-fold picks the combo, outer fold
      measures it) so the reported number is not selection-optimistic.
      The full-data best combo is also reported, clearly labelled
      optimistic.

Metrics per model: out-of-sample accuracy, AUC, top-decile win rate
(by out-of-sample predicted probability), each with n and Wilson CI.
Baselines: majority-class accuracy, AUC 0.5, confidence-as-predictor
(AUC of the scanner's own confidence, top-decile by confidence).

Also: in-sample (train-on-all) accuracy/AUC in a labelled overfit-gap
section, and the sample-size math for proving a 60% accuracy.

Feature handling: numeric median-fill, boolean 0-fill, ob_distance
fill 5.0 + has_ob flag, expectancy median-fill. Constants in replay
(funding_pct=0, oi_change=0, crowd=neutral, spread=0, depth=None)
are DROPPED and listed. Imputation/scaling live inside sklearn
Pipelines so nothing leaks across CV folds.

Outputs: ml150/results.json (all numbers) + stdout summary.
"""
import json
import math
import os
import sys
from collections import Counter

import numpy as np
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = os.path.dirname(HERE)
SWEEP150 = os.path.join(REPLAY, "sweep_results.jsonl")
RERUN50 = os.path.join(HERE, "rerun50.jsonl")
OUT_JSON = os.path.join(HERE, "results.json")

SEEDS = [0, 1, 2]
Z95 = 1.96


# ---------------------------------------------------------------- features
def _bool(v):
    return 1 if v else 0


def featurize(rec):
    """One feature dict per sweep row (from full_out + top-level fields).
    Returns (features dict, weight-search components dict)."""
    f = rec["full_out"]
    side_long = 1 if rec["side"] == "LONG" else 0
    bias = f.get("monthly_bias")
    bias_num = {"LONG": 1, "SHORT": -1}.get(bias, 0)
    ml_p = f.get("ml_p_long")
    ml_agree = ml_p if side_long else (1 - ml_p if ml_p is not None else None)
    N = f.get("N")
    sig = f.get("reversal_signals") or {}
    pct_b = sig.get("pct_b")
    price = f.get("price")
    p24 = f.get("p24h")
    mom24 = None
    if price is not None and p24:
        mom24 = (price - p24) / p24 * 100.0
    ob_x = f.get("ob_distance_x_exp")

    feats = {
        # identity / alignment
        "side_long": side_long,
        "bias_num": bias_num,
        "bias_agrees": 1 if bias == rec["side"] else 0,
        # ML
        "ml_agree": ml_agree,
        "ml_accuracy": f.get("ml_accuracy"),
        "ml_acc_minus_base": (f.get("ml_accuracy") - f.get("ml_baseline"))
        if f.get("ml_accuracy") is not None and f.get("ml_baseline") is not None
        else None,
        "ml_beats_baseline": _bool(f.get("ml_beats_baseline")),
        "ml_edge_ok": _bool(f.get("ml_edge_ok")),
        # momentum / oscillators
        "rsi14": f.get("rsi14"),
        "pct_b": pct_b,
        "mom24": mom24,
        # expectancy / ratio
        "exp_sl_ratio": f.get("exp_sl_ratio"),
        "expected_net_move_pct": f.get("expected_net_move_pct"),
        "expected_24h_move_pct": f.get("expected_24h_move_pct"),
        "median_24h_move_pct": f.get("median_24h_move_pct"),
        "expectancy_pct": f.get("expectancy_pct"),
        # anchor
        "N": N,
        "fresh24": 1 if (N is not None and N <= 24) else 0,
        "fresh72": 1 if (N is not None and N <= 72) else 0,
        "stale": 1 if (N is not None and N > 168) or f.get("no_anchor") else 0,
        "no_anchor": _bool(f.get("no_anchor")),
        "anchor_stale_block": _bool(f.get("anchor_stale_block")),
        # reversal (side-relative: score counts evidence AGAINST the trade)
        "reversal_score": f.get("reversal_score"),
        "rsi_divergence": _bool(sig.get("rsi_divergence")),
        "structure_break": _bool(sig.get("structure_break")),
        "volume_climax": _bool(sig.get("volume_climax")),
        "pct_b_extreme": _bool(sig.get("pct_b_extreme")),
        # FVGs
        "fvg1h_count": f.get("fvg1h_count"),
        "fvg4h_count": f.get("fvg4h_count"),
        "has_fvg1h_bull": 1 if f.get("fvg1h_bull_below") is not None else 0,
        "has_fvg1h_bear": 1 if f.get("fvg1h_bear_above") is not None else 0,
        "has_fvg4h_bull": 1 if f.get("fvg4h_bull_below") is not None else 0,
        "has_fvg4h_bear": 1 if f.get("fvg4h_bear_above") is not None else 0,
        # order blocks
        "has_ob": 0 if ob_x is None else 1,
        "ob_distance_x_exp": ob_x if ob_x is not None else 5.0,
        "ob_gap_flag": _bool(f.get("ob_gap_flag")),
        "ob_stop_used": _bool(f.get("ob_stop_used")),
        # vol regime
        "vol_ratio_own": f.get("vol_ratio_own"),
        "vol_ratio_mkt": f.get("vol_ratio_mkt"),
        "vol_factor": f.get("vol_factor"),
        # levels / risk
        "vwap_dist_pct": f.get("vwap_dist_pct"),
        "atr_pct": f.get("atr_pct"),
        "sl_dist_pct": f.get("sl_dist_pct"),
        "sl_dist_pct_v3": f.get("sl_dist_pct_v3"),
        "max_wick_72h_pct": f.get("max_wick_72h_pct"),
        "p90_wick_72h_pct": f.get("p90_wick_72h_pct"),
        # warnings
        "hunt_risk": _bool(f.get("hunt_risk")),
        "late_block": _bool(f.get("late_block")),
        "bounce_risk": _bool(f.get("bounce_risk")),
        "sl_inside_supply": _bool(f.get("sl_inside_supply")),
        "tp_demand_warning": _bool(f.get("tp_demand_warning")),
        "reversal_block": _bool(f.get("reversal_block")),
        "reversal_warning": _bool(f.get("reversal_warning")),
        # the score itself (ALL set only)
        "confidence": rec.get("confidence"),
    }

    # --- weight-search components: each in [-1, +1], + = evidence FOR a win
    rsi = f.get("rsi14")
    if rsi is None:
        c_rsi = 0.0
    elif side_long:
        c_rsi = max(-1.0, min(1.0, (50.0 - rsi) / 50.0))  # oversold favours LONG
    else:
        c_rsi = max(-1.0, min(1.0, (rsi - 50.0) / 50.0))  # overbought favours SHORT
    if N is None or f.get("no_anchor"):
        c_fresh = -1.0
    elif N <= 24:
        c_fresh = 1.0
    elif N <= 72:
        c_fresh = 0.5
    elif N <= 168:
        c_fresh = 0.0
    else:
        c_fresh = -1.0
    ratio = f.get("exp_sl_ratio")
    c_ratio = max(-1.0, min(1.0, (ratio - 1.0))) if ratio is not None else 0.0
    vf = f.get("vol_factor")
    c_vol = max(0.0, min(1.0, (vf - 1.0) / 1.5)) if vf is not None else 0.0
    rs = f.get("reversal_score") or 0
    comps = {
        "ml": (2 * ml_agree - 1) if ml_agree is not None else 0.0,
        "fresh": c_fresh,
        "rev": -rs / 5.0,          # reversal evidence argues AGAINST the trade
        "rsi": c_rsi,
        "ratio": c_ratio,
        "vol": c_vol,
    }
    return feats, comps


# ---------------------------------------------------------------- helpers
def wilson(k, n, z=Z95):
    """Wilson 95% CI for k/n. Returns (lo, hi) as fractions."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def top_decile_win_rate(probs, y):
    """Win rate of the top 10% by predicted probability."""
    n = len(y)
    k = max(1, int(round(n * 0.10)))
    order = np.argsort(-np.asarray(probs))
    top = order[:k]
    wins = int(np.asarray(y)[top].sum())
    return k, wins, wins / k, wilson(wins, k)


def n_for_accuracy(p=0.60, null=0.50, alpha=0.05, power=0.80, two_sided=False):
    """n to prove accuracy p vs null, normal approximation."""
    za = stats.norm.ppf(1 - alpha / (2 if two_sided else 1))
    zb = stats.norm.ppf(power)
    return math.ceil((za + zb) ** 2 * p * (1 - p) / (p - null) ** 2)


def n_for_wilson_lb(obs=0.90, lb=0.80, z=Z95):
    """Smallest n whose Wilson lower bound at observed rate obs is >= lb."""
    for n in range(1, 5000):
        lo, _ = wilson(round(obs * n), n, z)
        if lo >= lb:
            return n
    return None


# ---------------------------------------------------------------- data
def load(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def build_matrix(rows, feature_names):
    X, y_win, y_dir = [], [], []
    comps_list = []
    for r in rows:
        feats, comps = featurize(r)
        X.append([feats[name] for name in feature_names])
        o = r.get("outcome") or {}
        y_win.append(1 if o.get("win_gross") else 0)
        y_dir.append(1 if o.get("direction_right") else 0)
        comps_list.append([comps[k] for k in COMP_KEYS])
    return (np.array(X, dtype=float), np.array(y_win), np.array(y_dir),
            np.array(comps_list, dtype=float))


COMP_KEYS = ["ml", "fresh", "rev", "rsi", "ratio", "vol"]
ALL_FEATURES = [
    "side_long", "bias_num", "bias_agrees",
    "ml_agree", "ml_accuracy", "ml_acc_minus_base", "ml_beats_baseline",
    "ml_edge_ok", "rsi14", "pct_b", "mom24",
    "exp_sl_ratio", "expected_net_move_pct", "expected_24h_move_pct",
    "median_24h_move_pct", "expectancy_pct",
    "N", "fresh24", "fresh72", "stale", "no_anchor", "anchor_stale_block",
    "reversal_score", "rsi_divergence", "structure_break", "volume_climax",
    "pct_b_extreme", "fvg1h_count", "fvg4h_count",
    "has_fvg1h_bull", "has_fvg1h_bear", "has_fvg4h_bull", "has_fvg4h_bear",
    "has_ob", "ob_distance_x_exp", "ob_gap_flag", "ob_stop_used",
    "vol_ratio_own", "vol_ratio_mkt", "vol_factor",
    "vwap_dist_pct", "atr_pct", "sl_dist_pct", "sl_dist_pct_v3",
    "max_wick_72h_pct", "p90_wick_72h_pct",
    "hunt_risk", "late_block", "bounce_risk", "sl_inside_supply",
    "tp_demand_warning", "reversal_block", "reversal_warning",
]
NOCONF_FEATURES = list(ALL_FEATURES)
ALL_FEATURES_PLUS_CONF = list(ALL_FEATURES) + ["confidence"]


def make_models():
    return {
        "logreg": Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("sc", StandardScaler()),
            ("m", LogisticRegression(C=1.0, max_iter=2000, random_state=0)),
        ]),
        "hgb": Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("m", HistGradientBoostingClassifier(
                max_depth=2, learning_rate=0.05, max_iter=100,
                l2_regularization=1.0, random_state=0)),
        ]),
        "rf": Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("m", RandomForestClassifier(
                n_estimators=300, max_depth=3, min_samples_leaf=5,
                random_state=0, n_jobs=1)),
        ]),
    }


def cv_eval(X, y, models, label):
    """Repeated stratified 5-fold CV. Returns dict of metrics per model,
    using pooled out-of-sample probabilities (mean prob across repeats)."""
    out = {}
    for name, model in models.items():
        probs_reps, accs, aucs = [], [], []
        for rs in SEEDS:
            skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=rs)
            p = cross_val_predict(model, X, y, cv=skf, method="predict_proba")[:, 1]
            probs_reps.append(p)
            accs.append(float(((p >= 0.5).astype(int) == y).mean()))
            aucs.append(float(roc_auc_score(y, p)))
        pooled = np.mean(probs_reps, axis=0)
        acc = float(((pooled >= 0.5).astype(int) == y).mean())
        auc = float(roc_auc_score(y, pooled))
        k, wins, rate, ci = top_decile_win_rate(pooled, y)
        out[name] = {
            "acc_pooled": acc, "auc_pooled": auc,
            "acc_mean": float(np.mean(accs)), "acc_sd": float(np.std(accs)),
            "auc_mean": float(np.mean(aucs)), "auc_sd": float(np.std(aucs)),
            "top_decile": {"n": k, "wins": wins, "rate": rate,
                           "ci": [ci[0], ci[1]]},
            "n": len(y), "base_rate": float(y.mean()),
        }
        print(f"  [{label}] {name}: CV acc {acc:.3f} (rep mean "
              f"{np.mean(accs):.3f}±{np.std(accs):.3f})  AUC {auc:.3f} "
              f"(mean {np.mean(aucs):.3f}±{np.std(aucs):.3f})  top-decile "
              f"{wins}/{k} = {rate:.1%} CI [{ci[0]:.2f},{ci[1]:.2f}]",
              flush=True)
    return out


def insample_eval(X, y, models, label):
    out = {}
    for name, model in models.items():
        model.fit(X, y)
        p = model.predict_proba(X)[:, 1]
        out[name] = {
            "acc": float(((p >= 0.5).astype(int) == y).mean()),
            "auc": float(roc_auc_score(y, p)),
        }
        print(f"  [{label}] {name} IN-SAMPLE: acc "
              f"{out[name]['acc']:.3f}  AUC {out[name]['auc']:.3f}",
              flush=True)
    return out


def confidence_baseline(X_conf, y, label):
    """The scanner's own confidence as a predictor (no training)."""
    auc = float(roc_auc_score(y, X_conf))
    k, wins, rate, ci = top_decile_win_rate(X_conf, y)
    rho, pval = stats.spearmanr(X_conf, y)
    print(f"  [{label}] CONFIDENCE baseline: AUC {auc:.3f}  Spearman "
          f"{rho:+.3f} (p={pval:.2f})  top-decile {wins}/{k} = {rate:.1%} "
          f"CI [{ci[0]:.2f},{ci[1]:.2f}]", flush=True)
    return {"auc": auc, "spearman": float(rho), "spearman_p": float(pval),
            "top_decile": {"n": k, "wins": wins, "rate": rate,
                           "ci": [ci[0], ci[1]]}}


# ------------------------------------------------------- weight search
def grid_combos():
    """All weight vectors w in {0, 0.5, 1}^6 (729)."""
    import itertools
    return [np.array(w, dtype=float)
            for w in itertools.product([0.0, 0.5, 1.0], repeat=6)]


def nested_weight_search(C, y, label):
    """Nested CV: inner 4-fold picks the best weight combo by AUC,
    outer fold measures it. Each row gets one out-of-sample score per
    repeat (3 repeats); metrics use the per-row MEAN score, so n is
    the number of rows, not rows x repeats."""
    combos = grid_combos()
    n = len(y)
    scores = np.zeros((3, n))
    selected = []
    for ri, rs in enumerate(SEEDS):
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=rs)
        for tr_idx, te_idx in skf.split(C, y):
            Ctr, ytr = C[tr_idx], y[tr_idx]
            # inner 4-fold: pick combo by mean AUC
            inner = StratifiedKFold(n_splits=4, shuffle=True, random_state=rs)
            best_w, best_auc = None, -1.0
            for w in combos:
                s_tr = Ctr @ w
                aucs = []
                for itr, iva in inner.split(Ctr, ytr):
                    if len(np.unique(ytr[iva])) < 2:
                        continue
                    aucs.append(roc_auc_score(ytr[iva], s_tr[iva]))
                m = float(np.mean(aucs)) if aucs else -1.0
                if m > best_auc:
                    best_auc, best_w = m, w
            selected.append(best_w.tolist())
            scores[ri, te_idx] = C[te_idx] @ best_w
    mean_score = scores.mean(axis=0)
    auc = float(roc_auc_score(y, mean_score))
    acc = float(((mean_score > 0).astype(int) == y).mean())
    k, wins, rate, ci = top_decile_win_rate(mean_score, y)
    print(f"  [{label}] WEIGHT-SEARCH nested CV: AUC {auc:.3f}  acc(>0) "
          f"{acc:.3f}  top-decile {wins}/{k} = {rate:.1%} "
          f"CI [{ci[0]:.2f},{ci[1]:.2f}] (n={n} rows)", flush=True)
    wsel = Counter(tuple(w) for w in selected)
    top_w = wsel.most_common(3)
    print(f"    most-selected weights: "
          + "; ".join(f"{dict(zip(COMP_KEYS, w))} x{c}"
                      for w, c in top_w), flush=True)
    return {"auc": auc, "acc": acc,
            "top_decile": {"n": k, "wins": wins, "rate": rate,
                           "ci": [ci[0], ci[1]]},
            "selected_weights": selected,
            "most_selected": [
                {"weights": dict(zip(COMP_KEYS, list(w))), "count": c}
                for w, c in top_w]}


def full_grid_best(C, y, label):
    """Best combo by 5-fold CV AUC on ALL data — labelled optimistic
    (selection on the same data it is scored on)."""
    combos = grid_combos()
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    best = None
    for w in combos:
        s = C @ w
        aucs = []
        for tr, te in skf.split(C, y):
            if len(np.unique(y[te])) < 2:
                continue
            aucs.append(roc_auc_score(y[te], s[te]))
        m = float(np.mean(aucs))
        if best is None or m > best[0]:
            best = (m, w)
    auc_cv, w = best
    s = C @ w
    acc = float(((s > 0).astype(int) == y).mean())
    k, wins, rate, ci = top_decile_win_rate(s, y)
    print(f"  [{label}] WEIGHT-SEARCH full-grid best (OPTIMISTIC): "
          f"CV AUC {auc_cv:.3f}  acc(>0) {acc:.3f}  top-decile {wins}/{k} "
          f"= {rate:.1%} CI [{ci[0]:.2f},{ci[1]:.2f}]  "
          f"w={dict(zip(COMP_KEYS, w.tolist()))}", flush=True)
    return {"cv_auc": auc_cv, "acc": acc,
            "top_decile": {"n": k, "wins": wins, "rate": rate,
                           "ci": [ci[0], ci[1]]},
            "weights": dict(zip(COMP_KEYS, w.tolist()))}


# ---------------------------------------------------------------- main
def run_set(rows, label):
    print(f"\n===== {label}: n={len(rows)} =====", flush=True)
    X_all, y_win, y_dir, C = build_matrix(rows, ALL_FEATURES_PLUS_CONF)
    X_nc, _, _, _ = build_matrix(rows, NOCONF_FEATURES)
    X_allf, _, _, _ = build_matrix(rows, ALL_FEATURES_PLUS_CONF)
    conf = X_all[:, ALL_FEATURES_PLUS_CONF.index("confidence")]
    res = {"label": label, "n": len(rows),
           "win_rate": float(y_win.mean()),
           "win_rate_ci": list(wilson(int(y_win.sum()), len(y_win))),
           "dir_rate": float(y_dir.mean())}
    print(f"  win rate {y_win.mean():.1%} (n={len(y_win)}), "
          f"direction rate {y_dir.mean():.1%}", flush=True)

    print("  -- confidence baseline (win) --", flush=True)
    res["conf_baseline_win"] = confidence_baseline(conf, y_win, label)
    print("  -- (a)/(b) models, ALL features incl. confidence (win) --",
          flush=True)
    res["models_all_win"] = cv_eval(X_allf, y_win, make_models(), label)
    print("  -- (a)/(b) models, NO-confidence features (win) --", flush=True)
    res["models_noconf_win"] = cv_eval(X_nc, y_win, make_models(), label)
    print("  -- (a)/(b) models, NO-confidence features (direction) --",
          flush=True)
    res["models_noconf_dir"] = cv_eval(X_nc, y_dir, make_models(), label)
    print("  -- in-sample (overfit gap), NO-confidence (win) --", flush=True)
    res["insample_noconf_win"] = insample_eval(X_nc, y_win, make_models(),
                                               label)
    print("  -- (c) weight search, nested CV (win) --", flush=True)
    res["weight_nested_win"] = nested_weight_search(C, y_win, label)
    print("  -- (c) weight search, full-grid best (OPTIMISTIC) (win) --",
          flush=True)
    res["weight_full_best_win"] = full_grid_best(C, y_win, label)

    # permutation importance, CV-averaged AUC drop, NO-confidence set
    print("  -- permutation importance (CV-averaged AUC drop, win) --",
          flush=True)
    res["perm_importance"] = {}
    for name, model in make_models().items():
        drops = {fn: [] for fn in NOCONF_FEATURES}
        rng = np.random.default_rng(0)
        for rs in SEEDS:
            skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=rs)
            for tr_idx, te_idx in skf.split(X_nc, y_win):
                model.fit(X_nc[tr_idx], y_win[tr_idx])
                p0 = model.predict_proba(X_nc[te_idx])[:, 1]
                base = roc_auc_score(y_win[te_idx], p0)
                for j, fn in enumerate(NOCONF_FEATURES):
                    Xp = X_nc[te_idx].copy()
                    Xp[:, j] = rng.permutation(Xp[:, j])
                    d = base - roc_auc_score(
                        y_win[te_idx],
                        model.predict_proba(Xp)[:, 1])
                    drops[fn].append(float(d))
        res["perm_importance"][name] = {
            fn: float(np.mean(v)) for fn, v in drops.items()}
        top = sorted(res["perm_importance"][name].items(),
                     key=lambda kv: -kv[1])[:8]
        print(f"    {name} top: " + ", ".join(
            f"{k} {v:+.3f}" for k, v in top), flush=True)
    return res


def main():
    rows150 = load(SWEEP150)
    rows50 = load(RERUN50)
    print(f"Loaded 150-set: {len(rows150)} rows, "
          f"50-rerun: {len(rows50)} rows", flush=True)
    # overlap + determinism checks
    keys150 = {(r["coin"], r["idx"]) for r in rows150}
    keys50 = {(r["coin"], r["idx"]) for r in rows50}
    print(f"Overlap between sets: {len(keys150 & keys50)} (must be 0)",
          flush=True)
    orig50 = load(os.path.join(REPLAY, "replay_results.jsonl"))
    orig = {(r["coin"], r["idx"]): r for r in orig50}
    same_conf = same_levels = 0
    for r in rows50:
        o = orig.get((r["coin"], r["idx"]))
        if o is None:
            continue
        if abs(o["confidence"] - r["confidence"]) < 1e-9:
            same_conf += 1
        if (abs(o["sl"] - r["sl"]) < 1e-9 and abs(o["tp1"] - r["tp1"]) < 1e-9):
            same_levels += 1
    print(f"Re-run determinism vs original 50: conf identical "
          f"{same_conf}/{len(rows50)}, SL/TP1 identical "
          f"{same_levels}/{len(rows50)}", flush=True)
    wins50_new = sum(1 for r in rows50
                     if r.get("outcome") and r["outcome"].get("win_gross"))
    # NOTE: outcomes_50.jsonl (not replay_results.jsonl, which has no
    # outcome key) holds the original 50 outcomes. Verified 2026-11-27:
    # win agreement 50/50, blended P&L identical 50/50, 26/26 wins.
    old_outcomes = load(os.path.join(REPLAY, "outcomes_50.jsonl"))
    wins50_old = sum(1 for r in old_outcomes
                     if r.get("outcome") and r["outcome"].get("win_gross"))
    print(f"Re-run wins: {wins50_new}/50 (original outcomes_50: "
          f"{wins50_old}/50)", flush=True)

    results = {
        "n150": run_set(rows150, "n=150 (sweep points as instructed)"),
        "n200": run_set(rows150 + rows50, "n=200 (150 + 50 re-run)"),
    }
    results["sample_size"] = {
        "n_for_60pct_acc_one_sided": n_for_accuracy(0.60, 0.50, 0.05, 0.80, False),
        "n_for_60pct_acc_two_sided": n_for_accuracy(0.60, 0.50, 0.05, 0.80, True),
        "n_for_90pct_bucket_wilson_lb80": n_for_wilson_lb(0.90, 0.80),
        "n_for_90pct_bucket_wilson_lb85": n_for_wilson_lb(0.90, 0.85),
        "n_for_60pct_bucket_wilson_lb50": n_for_wilson_lb(0.60, 0.50),
    }
    print("\nSample-size math:", results["sample_size"], flush=True)
    with open(OUT_JSON, "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    print(f"\nWrote {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
