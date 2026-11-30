"""STEP 2 — Uniform recomputation across the six multi-timeframe ML coins.

One script, one protocol, applied identically to every coin and to the pooled
frame, so the headline table is apples-to-apples:
- Common window: inner join on timestamp (n=18,793, 2024-10-01 04:00 ->
  2026-11-24 23:00 UTC). This also drops LINK's and BTC's 24 fabricated-label
  rows (ret24=NaN, labels forced 0) and PEPE's 1 extra tail row.
- Feature sets: m15, h1, h4, m15+h1, m15+h4, h1+h4, all (9/9/9/18/18/18/27).
- Models: LogReg C=1.0 on StandardScaler (max_iter=1000, same optimum as the
  workers' default-100 runs); HGB max_depth=3, max_iter=200, lr=0.1,
  random_state=0 (workers left random_state unset, so their HGB numbers
  wobble ~+/-0.01 AUC run to run via the auto early-stopping split; fixing
  the seed removes that jitter from the comparison).
- Targets: dir24, big_up, big_down.
- PRIMARY: chronological forward check, train first 70% of timeline, test
  last 30%. SECONDARY: shuffled 5-fold OOF, single seed 0 (workers used
  3 seeds pooled; single-seed OOF agrees within ~0.002 — the shuffled
  numbers are labelled inflated either way).
- CIs: Wilson 95% for accuracy; Hanley-McNeil 95% for AUC (analytic,
  deterministic; bootstrap would add only Monte-Carlo noise here).
- Hit rates: from the dir24 model's chronological test predictions
  (prob>=0.5): P(ret24>=+3% | pred UP), P(ret24<=-3% | pred DOWN), pooled
  weighted, vs test-window base rates.
- Pooled: all six coins concatenated on the common window; chronological
  split by TIME (first 70% of the timeline). Rows across coins at the same
  timestamp are correlated, so pooled n overstates independent information;
  effective independent-day n is also reported.

Checkpoints per dataset to pooled/checkpoints/ so a restart resumes.
Single-threaded sklearn (OMP/OPENBLAS/MKL_NUM_THREADS=1 in the shell).
"""
import json, os, sys, time, gc
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score

BASE = "/home/hatch/workspace/gate-scanner/research/ml-multitimeframe"
OUT = os.path.join(BASE, "pooled")
CKPT = os.path.join(OUT, "checkpoints")
os.makedirs(CKPT, exist_ok=True)

COINS = ["pepe", "sol", "link", "btc", "eth", "bnb"]
TS_COL = {"pepe": "timestamp_utc", "sol": "timestamp", "link": "timestamp_utc",
          "btc": "close_time", "eth": "timestamp", "bnb": "timestamp_utc"}
FEATS9 = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
          "vol_ratio", "vol_regime", "ret1"]
SETS = {
    "m15": [f"m15_{f}" for f in FEATS9],
    "h1": [f"h1_{f}" for f in FEATS9],
    "h4": [f"h4_{f}" for f in FEATS9],
    "m15+h1": [f"m15_{f}" for f in FEATS9] + [f"h1_{f}" for f in FEATS9],
    "m15+h4": [f"m15_{f}" for f in FEATS9] + [f"h4_{f}" for f in FEATS9],
    "h1+h4": [f"h1_{f}" for f in FEATS9] + [f"h4_{f}" for f in FEATS9],
    "all": [f"{tf}_{f}" for tf in ("m15", "h1", "h4") for f in FEATS9],
}
TARGETS = ["dir24", "big_up", "big_down"]


def wilson(p, n, z=1.959964):
    if n == 0:
        return [None, None]
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [float(max(0.0, (c - m) / d)), float(min(1.0, (c + m) / d))]


def auc_hm_ci(auc, n1, n0, z=1.959964):
    """Hanley-McNeil SE for AUC."""
    if n1 == 0 or n0 == 0 or auc is None:
        return [None, None]
    a = float(auc)
    q1 = a / (2 - a) if a < 1 else 1.0
    q2 = 2 * a * a / (1 + a) if a > 0 else 0.0
    var = (a * (1 - a) + (n1 - 1) * (q1 - a * a) + (n0 - 1) * (q2 - a * a)) / (n1 * n0)
    se = np.sqrt(max(var, 0.0))
    return [float(max(0.0, a - z * se)), float(min(1.0, a + z * se))]


def metrics(y_true, proba):
    y_true = np.asarray(y_true)
    pred = (proba >= 0.5).astype(int)
    acc = float(accuracy_score(y_true, pred))
    n1 = int(y_true.sum()); n0 = int(len(y_true) - n1)
    auc = float(roc_auc_score(y_true, proba)) if (n1 > 0 and n0 > 0) else None
    return {
        "acc": acc, "acc_ci95": wilson(acc, len(y_true)),
        "auc": auc, "auc_ci95": auc_hm_ci(auc, n1, n0),
        "n": int(len(y_true)), "n_pos": n1, "n_neg": n0,
        "majority_baseline": float(max(n1, n0) / len(y_true)),
    }


def make_model(name):
    if name == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1, random_state=0)


def run_dataset(name, X, ydict, ret24, ts):
    """X: (n,27) float32 aligned to SETS['all']; ydict: target->int array;
    ret24: float array; ts: pd.DatetimeIndex. Returns dict of results."""
    n = len(ts)
    cut = int(0.7 * n)
    tr = np.arange(cut); te = np.arange(cut, n)
    res = {
        "dataset": name, "n": n, "n_train": int(cut), "n_test": int(n - cut),
        "train_first": str(ts[0]), "train_last": str(ts[cut - 1]),
        "test_first": str(ts[cut]), "test_last": str(ts[-1]),
        "chrono": {}, "shuffled_oof": {}, "hit_rates_chrono": {},
    }
    cols = SETS["all"]
    col_idx = {c: i for i, c in enumerate(cols)}
    for tgt in TARGETS:
        y = ydict[tgt]
        res["chrono"][tgt] = {}
        res["shuffled_oof"][tgt] = {}
        for sname, scols in SETS.items():
            idx = [col_idx[c] for c in scols]
            Xs = X[:, idx]
            for mname in ("logreg", "hgb"):
                # --- chronological (primary) ---
                m = make_model(mname)
                m.fit(Xs[tr], y[tr])
                p_te = m.predict_proba(Xs[te])[:, 1]
                res["chrono"][tgt][f"{sname}|{mname}"] = metrics(y[te], p_te)
                # --- shuffled 5-fold OOF, seed 0 (secondary, inflated) ---
                oof = np.zeros(n, dtype=float)
                skf = StratifiedKFold(5, shuffle=True, random_state=0)
                for ftr, fte in skf.split(Xs, y):
                    mm = make_model(mname)
                    mm.fit(Xs[ftr], y[ftr])
                    oof[fte] = mm.predict_proba(Xs[fte])[:, 1]
                res["shuffled_oof"][tgt][f"{sname}|{mname}"] = metrics(y, oof)
                del m, mm
            gc.collect()
        print(f"  [{name}] {tgt} done  ({time.strftime('%H:%M:%S')})", flush=True)
    # --- hit rates from dir24 chronological test predictions ---
    y = ydict["dir24"]
    r_te = ret24[te]
    base_up = float((r_te >= 0.03).mean()); base_dn = float((r_te <= -0.03).mean())
    res["hit_rates_chrono"]["test_base_rates"] = {
        "P_ret24_ge_+3pct": base_up, "P_ret24_le_-3pct": base_dn,
        "blended": float((base_up + base_dn) / 2), "n_test": int(len(te))}
    for sname, scols in SETS.items():
        idx = [col_idx[c] for c in scols]
        Xs = X[:, idx]
        res["hit_rates_chrono"][sname] = {}
        for mname in ("logreg", "hgb"):
            m = make_model(mname)
            m.fit(Xs[tr], y[tr])
            p_te = m.predict_proba(Xs[te])[:, 1]
            pred_up = p_te >= 0.5
            n_up = int(pred_up.sum()); n_dn = int((~pred_up).sum())
            hit_up = float((r_te[pred_up] >= 0.03).mean()) if n_up else None
            hit_dn = float((r_te[~pred_up] <= -0.03).mean()) if n_dn else None
            pooled = None
            if n_up and n_dn:
                pooled = float((n_up * hit_up + n_dn * hit_dn) / (n_up + n_dn))
            res["hit_rates_chrono"][sname][mname] = {
                "n_pred_up": n_up, "n_pred_down": n_dn,
                "hit_up": hit_up, "hit_down": hit_dn, "pooled": pooled,
                "pooled_vs_blended_base_pp": (None if pooled is None
                    else float((pooled - (base_up + base_dn) / 2) * 100)),
            }
            del m
        gc.collect()
    return res


def load_coin(coin):
    df = pd.read_csv(os.path.join(BASE, coin, f"features_{coin}.csv.gz"),
                     parse_dates=[TS_COL[coin]])
    df = df.rename(columns={TS_COL[coin]: "ts"})
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    return df


def main():
    t0 = time.time()
    # --- load all coins, align to common window (inner join on ts) ---
    frames = {}
    for coin in COINS:
        frames[coin] = load_coin(coin)
        print(f"loaded {coin}: {len(frames[coin])} rows", flush=True)
    common = set(frames[COINS[0]]["ts"])
    for coin in COINS[1:]:
        common &= set(frames[coin]["ts"])
    common = pd.DatetimeIndex(sorted(common))
    print(f"common window n={len(common)} {common[0]} -> {common[-1]}", flush=True)
    n_days = len(set(common.date))
    print(f"distinct calendar days in common window: {n_days}", flush=True)

    per_coin = {}
    pooled_X, pooled_y, pooled_ret = [], {t: [] for t in TARGETS}, []
    for coin in COINS:
        df = frames[coin].set_index("ts").loc[common].sort_index()
        assert len(df) == len(common), (coin, len(df))
        X = df[SETS["all"]].to_numpy(dtype=np.float32)
        ydict = {t: df[t].to_numpy(dtype=np.int8) for t in TARGETS}
        ret24 = df["ret24"].to_numpy(dtype=np.float32)
        assert not np.isnan(X).any() and not np.isnan(ret24).any(), coin
        per_coin[coin] = {
            "n_common": int(len(df)),
            "class_balance_common": {t: float(ydict[t].mean()) for t in TARGETS},
        }
        pooled_X.append(X)
        for t in TARGETS:
            pooled_y[t].append(ydict[t])
        pooled_ret.append(ret24)
        del df, frames[coin]
        gc.collect()

    all_results = {"common_window": {
        "n": int(len(common)), "first": str(common[0]), "last": str(common[-1]),
        "distinct_days": int(n_days),
        "per_coin": per_coin,
    }}
    # --- per-coin uniform recomputation ---
    for i, coin in enumerate(COINS):
        ck = os.path.join(CKPT, f"chrono_{coin}.json")
        if os.path.exists(ck):
            print(f"[{coin}] checkpoint exists, loading", flush=True)
            res = json.load(open(ck))
        else:
            print(f"[{coin}] running ({i+1}/6)...", flush=True)
            df = load_coin(coin).set_index("ts").loc[common].sort_index()
            X = df[SETS["all"]].to_numpy(dtype=np.float32)
            ydict = {t: df[t].to_numpy(dtype=np.int8) for t in TARGETS}
            ret24 = df["ret24"].to_numpy(dtype=np.float32)
            res = run_dataset(coin, X, ydict, ret24, common)
            json.dump(res, open(ck, "w"), indent=1)
            del df, X, ydict, ret24
            gc.collect()
        all_results[coin] = res
        print(f"[{coin}] done in {time.time()-t0:.0f}s total", flush=True)

    # --- pooled ---
    ck = os.path.join(CKPT, "chrono_pooled.json")
    if os.path.exists(ck):
        print("[pooled] checkpoint exists, loading", flush=True)
        pooled_res = json.load(open(ck))
    else:
        print("[pooled] running...", flush=True)
        Xp = np.concatenate(pooled_X, axis=0)
        yp = {t: np.concatenate(pooled_y[t]) for t in TARGETS}
        rp = np.concatenate(pooled_ret)
        # pooled timestamps repeat each coin's common window, sorted by time
        tsp = pd.DatetimeIndex(np.tile(common.values, 6))
        order = np.argsort(tsp.values, kind="stable")
        Xp, rp, tsp = Xp[order], rp[order], tsp[order]
        yp = {t: yp[t][order] for t in TARGETS}
        cut = int(0.7 * len(tsp))
        pooled_res = run_dataset("pooled", Xp, yp, rp, tsp)
        pooled_res["pooled_notes"] = {
            "n_rows": int(len(tsp)),
            "n_coins": 6,
            "rows_per_coin": int(len(common)),
            "distinct_days_total": int(n_days),
            "distinct_days_train": int(len(set(tsp[:cut].date))),
            "distinct_days_test": int(len(set(tsp[cut:].date))),
            "correlation_caveat": ("Rows across coins at the same timestamp are "
                "correlated (shared market regime), so pooled n=112,758 overstates "
                "independent information. Effective independent n is ~785 days "
                "total (~550 train / ~235 test). Pooled CIs use row n and are "
                "therefore too narrow; treat them as lower bounds on uncertainty."),
        }
        json.dump(pooled_res, open(ck, "w"), indent=1)
        del Xp, yp, rp
        gc.collect()
    all_results["pooled"] = pooled_res
    json.dump(all_results, open(os.path.join(OUT, "pooled_results_raw.json"), "w"), indent=1)
    print(f"ALL DONE in {(time.time()-t0)/60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
