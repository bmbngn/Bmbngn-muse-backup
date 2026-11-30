"""STEP 3b + STEP 4 helpers.
(a) Cross-check: parse each worker's chronological table from results_{coin}.json
    (schemas differ per worker) and diff vs the uniform recomputation.
(b) Pooled composition diagnostic: retrain the pooled-best cells, score the
    pooled model WITHIN each coin on the test window, and compare against a
    coin-base-rate-only predictor (train-window per-coin positive rate).
    If pooled AUC >> mean within-coin AUC, the pooled number is composition
    (between-coin base-rate differences), not within-coin ranking.
"""
import json, os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

BASE = "/home/hatch/workspace/gate-scanner/research/ml-multitimeframe"
OUT = os.path.join(BASE, "pooled")
SET_NORM = {"m15_only": "m15", "h1_only": "h1", "h4_only": "h4",
            "m15_h1": "m15+h1", "m15_h4": "m15+h4", "h1_h4": "h1+h4",
            "m15": "m15", "h1": "h1", "h4": "h4",
            "m15+h1": "m15+h1", "m15+h4": "m15+h4", "h1+h4": "h1+h4",
            "all": "all"}


def worker_chrono(coin):
    # BTC keeps its chrono table in the separate chrono_btc.json
    if coin == "btc":
        d = json.load(open(os.path.join(BASE, "btc", "chrono_btc.json")))
        cont = d["chronological"]
        out = {}
        for key, c in cont.items():
            s, t, m = key.split("|")
            out[(t, SET_NORM[s], m)] = {
                "auc": float(c["auc_chrono"]), "acc": float(c["acc_chrono"])}
        return out, f"parsed {len(out)} cells (chrono_btc.json)"
    d = json.load(open(os.path.join(BASE, coin, f"results_{coin}.json")))
    out = {}
    # find the chrono container: try known keys
    cont = None
    for k in ("chrono_forward_check", "chronological_forward_check",
              "chronological"):
        if k in d:
            cont = d[k]
            break
    if cont is None:
        return None, f"no chrono container found; top keys {list(d.keys())}"
    if isinstance(cont, dict) and "cells" not in cont and "table" not in cont:
        # ETH shape: dict keyed "set|target|model" -> cell
        for key, c in cont.items():
            try:
                s, t, m = key.split("|")
            except ValueError:
                continue
            if "auc" in c:
                out[(t, SET_NORM[s], m)] = {
                    "auc": float(c["auc"]),
                    "acc": float(c["acc"]) if "acc" in c else None}
        return out, f"parsed {len(out)} cells (keyed dict)"
    cells = cont.get("cells", cont.get("table"))
    if cells is None:
        return None, f"chrono container keys {list(cont.keys())}"
    items = cells.values() if isinstance(cells, dict) else cells
    for c in items:
        s = SET_NORM.get(c.get("set") or c.get("feature_set"))
        t = c.get("target")
        m = c.get("model")
        auc = c.get("chrono_auc", c.get("chrono_test_auc", c.get("auc")))
        acc = c.get("chrono_acc", c.get("chrono_test_acc", c.get("acc")))
        if s and t and m and auc is not None:
            out[(t, s, m)] = {"auc": float(auc), "acc": float(acc) if acc is not None else None}
    return out, f"parsed {len(out)} cells"


def main():
    rec = json.load(open(os.path.join(OUT, "pooled_results_raw.json")))
    cross = {}
    for coin in ["pepe", "sol", "link", "btc", "eth", "bnb"]:
        w, note = worker_chrono(coin)
        print(f"{coin}: {note}")
        if w is None:
            cross[coin] = {"error": note}
            continue
        rows = []
        for (t, s, m), v in sorted(w.items()):
            key = f"{s}|{m}"
            r = rec[coin]["chrono"][t].get(key)
            if r is None:
                continue
            rows.append({
                "target": t, "set": s, "model": m,
                "worker_auc": v["auc"], "worker_acc": v["acc"],
                "recomputed_auc": r["auc"], "recomputed_acc": r["acc"],
                "d_auc": round(r["auc"] - v["auc"], 4),
                "d_acc": (round(r["acc"] - v["acc"], 4)
                          if v["acc"] is not None else None),
            })
        da = np.array([abs(x["d_auc"]) for x in rows])
        cross[coin] = {
            "n_cells_compared": len(rows),
            "mean_abs_d_auc": float(da.mean()),
            "max_abs_d_auc": float(da.max()),
            "n_cells_gt_0.02": int((da > 0.02).sum()),
            "n_cells_gt_0.03": int((da > 0.03).sum()),
            "cells": rows,
        }
        print(f"  {len(rows)} cells, mean|dAUC|={da.mean():.4f} max={da.max():.4f} "
              f">0.02: {(da > 0.02).sum()}, >0.03: {(da > 0.03).sum()}")
    json.dump(cross, open(os.path.join(OUT, "crosscheck_workers.json"), "w"), indent=1)

    # ---- (b) pooled composition diagnostic ----
    TS_COL = {"pepe": "timestamp_utc", "sol": "timestamp", "link": "timestamp_utc",
              "btc": "close_time", "eth": "timestamp", "bnb": "timestamp_utc"}
    COINS = ["pepe", "sol", "link", "btc", "eth", "bnb"]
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
    common_n = rec["common_window"]["n"]
    common = pd.DatetimeIndex(sorted(set(
        pd.to_datetime(pd.read_csv(os.path.join(BASE, "pepe", "features_pepe.csv.gz"),
                                   usecols=["timestamp_utc"])["timestamp_utc"], utc=True)) &
        set(pd.to_datetime(pd.read_csv(os.path.join(BASE, "sol", "features_sol.csv.gz"),
                                       usecols=["timestamp"])["timestamp"], utc=True)) &
        set(pd.to_datetime(pd.read_csv(os.path.join(BASE, "link", "features_link.csv.gz"),
                                       usecols=["timestamp_utc"])["timestamp_utc"], utc=True)) &
        set(pd.to_datetime(pd.read_csv(os.path.join(BASE, "btc", "features_btc.csv.gz"),
                                       usecols=["close_time"])["close_time"], utc=True)) &
        set(pd.to_datetime(pd.read_csv(os.path.join(BASE, "eth", "features_eth.csv.gz"),
                                       usecols=["timestamp"])["timestamp"], utc=True)) &
        set(pd.to_datetime(pd.read_csv(os.path.join(BASE, "bnb", "features_bnb.csv.gz"),
                                       usecols=["timestamp_utc"])["timestamp_utc"], utc=True))))
    assert len(common) == common_n
    Xs, ys, coins_arr = [], {t: [] for t in ("dir24", "big_up", "big_down")}, []
    for coin in COINS:
        df = pd.read_csv(os.path.join(BASE, coin, f"features_{coin}.csv.gz"),
                         parse_dates=[TS_COL[coin]])
        df = df.rename(columns={TS_COL[coin]: "ts"})
        df["ts"] = pd.to_datetime(df["ts"], utc=True)
        df = df.set_index("ts").loc[common].sort_index()
        Xs.append(df[SETS["all"]].to_numpy(dtype=np.float32))
        for t in ys:
            ys[t].append(df[t].to_numpy(dtype=np.int8))
        coins_arr.append(np.full(len(df), coin))
    X = np.concatenate(Xs); coins_arr = np.concatenate(coins_arr)
    y = {t: np.concatenate(ys[t]) for t in ys}
    ts = pd.DatetimeIndex(np.tile(common.values, 6))
    order = np.argsort(ts.values, kind="stable")
    X, ts, coins_arr = X[order], ts[order], coins_arr[order]
    y = {t: y[t][order] for t in y}
    cut = int(0.7 * len(ts))
    tr, te = np.arange(cut), np.arange(cut, len(ts))

    def make_model(name):
        if name == "logreg":
            return make_pipeline(StandardScaler(),
                                 LogisticRegression(C=1.0, max_iter=1000))
        return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                              learning_rate=0.1, random_state=0)

    diag = {}
    for tgt, sname, mname in [("big_down", "m15", "hgb"),
                              ("big_down", "m15+h4", "logreg"),
                              ("big_up", "m15+h1", "hgb"),
                              ("dir24", "h1+h4", "hgb")]:
        idx = [SETS["all"].index(c) for c in SETS[sname]]
        m = make_model(mname)
        m.fit(X[tr][:, idx], y[tgt][tr])
        p = m.predict_proba(X[te][:, idx])[:, 1]
        yte = y[tgt][te]
        pooled_auc = float(roc_auc_score(yte, p))
        per_coin = {}
        for coin in COINS:
            mask = coins_arr[te] == coin
            per_coin[coin] = round(float(roc_auc_score(yte[mask], p[mask])), 4)
        # coin-base-rate-only predictor: train-window positive rate per coin
        base = {}
        for coin in COINS:
            base[coin] = float(y[tgt][tr][coins_arr[tr] == coin].mean())
        p_base = np.array([base[c] for c in coins_arr[te]])
        base_auc = float(roc_auc_score(yte, p_base))
        diag[f"{tgt}|{sname}|{mname}"] = {
            "pooled_auc_replicated": round(pooled_auc, 4),
            "per_coin_test_auc": per_coin,
            "mean_within_coin_auc": round(float(np.mean(list(per_coin.values()))), 4),
            "coin_base_rate_only_auc": round(base_auc, 4),
            "train_base_rates": {c: round(v, 4) for c, v in base.items()},
        }
        print(f"{tgt}|{sname}|{mname}: pooled={pooled_auc:.4f} "
              f"mean-within-coin={np.mean(list(per_coin.values())):.4f} "
              f"base-rate-only={base_auc:.4f} per-coin={per_coin}")
    json.dump(diag, open(os.path.join(OUT, "pooled_composition.json"), "w"), indent=2)
    print("wrote crosscheck_workers.json + pooled_composition.json")


if __name__ == "__main__":
    main()
