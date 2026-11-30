#!/usr/bin/env python3
"""Ballistic-prediction ML test — 2026-11-28.

Universe: 37 coins (List A manipulated vs List B strange-pump), LIBRA/YZY/CAR
EXCLUDED (defining pumps outside all free reachable history; post-crash data only).
Data: ~/workspace/gate-scanner/research/data/<coin>_klines15/ (15m Binance klines;
MELANIA, KAS, RIVER, PIPPIN, IP are Binance FUTURES series, rest spot; IP ends
2026-06-28; HYPE only Sep-Nov 2026).
Event (FIXED before modelling): primary = close rises >=50% within next 7 days;
secondary = close rises >=100% within next 30 days. Labels from daily closes
(last 15m close of each UTC day). Features point-in-time only, no lookahead.
Models: logistic regression + XGBoost on the primary event (same setup repeated
for the secondary). Evaluation: (1) time split train <=2025-06-30 / test after,
with purge of train rows whose label window overlaps the test start;
(2) leave-coins-out (5-fold GroupKFold over coins, seed fixed).
Threshold: fixed BEFORE looking at test results — the threshold giving a 10%
predicted-positive rate on train. Base rate + majority baseline always shown.
"""
import glob
import json
import os
import zipfile

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import auc, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

SEED = 42
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/ballistic-ml-results.json")

LIST_A = ["move", "ip", "river", "pippin", "wlfi", "trump", "melania", "aster",
          "xpl", "hype", "pump", "trx", "tao", "tst", "broccoli714", "mubarak", "gps"]
LIST_B = ["zec", "fil", "ar", "icp", "qnt", "stx", "arb", "axs", "bat", "cfx",
          "dcr", "enj", "lpt", "nmr", "syn", "wld", "zk", "dusk", "ethfi", "kas"]
COINS = LIST_A + LIST_B
LIST_OF = {c: "A" for c in LIST_A} | {c: "B" for c in LIST_B}
FUTURES = {"melania", "kas", "river", "pippin", "ip"}


def load_daily(coin):
    """15m zips -> daily closes (last 15m close per UTC day) + daily volume."""
    d = os.path.join(DATA, f"{coin}_klines15")
    frames = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = z.read(name).decode()
                df = pd.read_csv(
                    pd.io.common.StringIO(raw), header=None,
                    usecols=[0, 4, 5],
                    names=["open_time", "close", "volume"])
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    ts = df["open_time"].astype(np.int64)
    # timestamps: ms Sep-Dec 2024, microseconds Jan 2025+; normalise to ms
    ts = np.where(ts >= 10**14, ts // 1000, ts)
    df["ts"] = pd.to_datetime(ts, unit="ms", utc=True)
    df = df.sort_values("ts").drop_duplicates("ts")
    df["date"] = df["ts"].dt.floor("D")
    daily = df.groupby("date").agg(close=("close", "last"),
                                   volume=("volume", "sum")).reset_index()
    daily["coin"] = coin
    return daily


def build_features(daily):
    """Point-in-time features from daily closes/volume only (no lookahead)."""
    daily = daily.sort_values("date").reset_index(drop=True)
    c = daily["close"]
    v = daily["volume"]
    hi90 = c.rolling(90).max()
    lo90 = c.rolling(90).min()
    hi7 = c.rolling(7).max()
    lo7 = c.rolling(7).min()
    rng7 = (hi7 - lo7) / lo7
    rng90 = (hi90 - lo90) / lo90
    out = pd.DataFrame({
        "date": daily["date"],
        "coin": daily["coin"],
        "close": c,
        # volatility compression: recent 7d range vs 90d range
        "vol_compression": rng7 / rng90,
        # volume dry-up: recent 7d mean volume vs 90d mean
        "vol_dryup": v.rolling(7).mean() / v.rolling(90).mean(),
        # distance from recent highs/lows
        "dist_90d_high": c / hi90 - 1.0,
        "dist_90d_low": c / lo90 - 1.0,
        # momentum
        "ret_7d": c / c.shift(7) - 1.0,
        "ret_30d": c / c.shift(30) - 1.0,
        # time since listing (days since first bar)
        "days_since_listing": (daily["date"] - daily["date"].iloc[0]).dt.days,
        "list_A": 1 if LIST_OF[daily["coin"].iloc[0]] == "A" else 0,
    })
    # Labels: max close over next N days vs today's close (forward-looking by
    # construction — that is the target, not a feature).
    # CAREFUL: shift(-k).rolling(k).max() at row t = max(close[t+1..t+k]).
    # shift(-1) would be WRONG here — it would include 6 PAST closes in the
    # "future" max and label recent crashes as events.
    fut7 = c.shift(-7).rolling(7).max()    # max close over days t+1..t+7
    fut30 = c.shift(-30).rolling(30).max()  # max close over days t+1..t+30
    out["y7"] = (fut7 >= 1.5 * c).astype("Int64")
    out["y30"] = (fut30 >= 2.0 * c).astype("Int64")
    # Need 90d history for features and a full forward window for the label.
    out = out.dropna(subset=["vol_compression", "vol_dryup", "dist_90d_high",
                             "dist_90d_low", "ret_7d", "ret_30d", "y7", "y30"])
    return out


FEATURES = ["vol_compression", "vol_dryup", "dist_90d_high", "dist_90d_low",
            "ret_7d", "ret_30d", "days_since_listing", "list_A"]


def threshold_10pct(model, X_train):
    """Threshold giving a 10% predicted-positive rate on TRAIN (fixed before
    looking at any test result)."""
    p = model.predict_proba(X_train)[:, 1]
    return float(np.quantile(p, 0.90))


def eval_block(name, y_true, p, thr):
    y_true = np.asarray(y_true)
    pred = (np.asarray(p) >= thr).astype(int)
    base = float(y_true.mean())
    n_pos = int(y_true.sum())
    try:
        a = float(roc_auc_score(y_true, p)) if n_pos > 0 and n_pos < len(y_true) else None
    except ValueError:
        a = None
    return {
        "n": int(len(y_true)), "n_pos": n_pos, "base_rate": base,
        "majority_acc": float(max(base, 1 - base)),
        "auc": a, "threshold": thr,
        "precision": float(precision_score(y_true, pred, zero_division=0)),
        "recall": float(recall_score(y_true, pred, zero_division=0)),
        "n_predicted_pos": int(pred.sum()),
    }


def run_target(df, target, split_date="2025-06-30", horizon_days=7):
    """Time split (with purge) + leave-coins-out for one target."""
    X = df[FEATURES].values
    y = df[target].astype(int).values
    groups = df["coin"].values
    dates = df["date"]

    # --- (1) TIME SPLIT: train <= 2025-06-30, test after; purge train rows
    # whose label window (horizon_days) overlaps the test start.
    test_start = pd.Timestamp(split_date, tz="UTC") + pd.Timedelta(days=1)
    train_mask = dates <= pd.Timestamp(split_date, tz="UTC")
    purge_cut = test_start - pd.Timedelta(days=horizon_days)
    train_mask = train_mask & (dates < purge_cut)
    test_mask = dates >= test_start
    Xtr, ytr = X[train_mask], y[train_mask]
    Xte, yte = X[test_mask], y[test_mask]
    train_coins = sorted(df.loc[train_mask, "coin"].unique())
    test_coins = sorted(df.loc[test_mask, "coin"].unique())

    models = {
        "logreg": make_pipeline(StandardScaler(),
                                LogisticRegression(max_iter=2000, random_state=SEED)),
        "xgboost": XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                                 subsample=0.8, colsample_bytree=0.8,
                                 eval_metric="logloss", random_state=SEED),
    }
    res = {"target": target, "split_date": split_date, "purge_days": horizon_days,
           "train_n": int(len(ytr)), "train_pos": int(ytr.sum()),
           "train_base_rate": float(ytr.mean()) if len(ytr) else None,
           "train_coins": train_coins, "test_coins": test_coins,
           "n_train_rows_purged": int(((dates <= pd.Timestamp(split_date, tz="UTC"))
                                       & (dates >= purge_cut)).sum())}
    time_res = {}
    for mname, model in models.items():
        model.fit(Xtr, ytr)
        thr = threshold_10pct(model, Xtr)
        pte = model.predict_proba(Xte)[:, 1]
        time_res[mname] = eval_block("time", yte, pte, thr)
        # per-list breakdown on the test set
        per_list = {}
        dte = df[test_mask].reset_index(drop=True)
        for lst in ("A", "B"):
            m = (dte["list_A"] == (1 if lst == "A" else 0)).values
            if m.sum() > 0 and yte[m].sum() > 0 and yte[m].sum() < m.sum():
                per_list[lst] = eval_block(f"time-{lst}", yte[m], pte[m], thr)
            else:
                per_list[lst] = {"n": int(m.sum()), "n_pos": int(yte[m].sum()),
                                 "base_rate": float(yte[m].mean()) if m.sum() else None,
                                 "auc": None, "note": "no events or no non-events"}
        time_res[mname]["per_list"] = per_list
    res["time_split"] = time_res

    # --- (2) LEAVE-COINS-OUT: 5-fold GroupKFold over coins, pooled OOF preds.
    gkf = GroupKFold(n_splits=5)
    lco = {}
    for mname, model in models.items():
        oof_m = np.full(len(y), np.nan)
        for tr_idx, te_idx in gkf.split(X, y, groups):
            # fresh instance each fold
            if mname == "logreg":
                m = make_pipeline(StandardScaler(),
                                  LogisticRegression(max_iter=2000, random_state=SEED))
            else:
                m = XGBClassifier(
                    n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8,
                    colsample_bytree=0.8, eval_metric="logloss", random_state=SEED)
            m.fit(X[tr_idx], y[tr_idx])
            oof_m[te_idx] = m.predict_proba(X[te_idx])[:, 1]
        # threshold from full-train 10% rule (fixed before test use; here use
        # the pooled OOF distribution's 90th pct as the train-equivalent)
        thr_oof = float(np.quantile(oof_m, 0.90))
        lco[mname] = eval_block("lco", y, oof_m, thr_oof)
        per_list = {}
        for lst in ("A", "B"):
            m = (df["list_A"].values == (1 if lst == "A" else 0))
            per_list[lst] = eval_block(f"lco-{lst}", y[m], oof_m[m], thr_oof)
        lco[mname]["per_list"] = per_list
        lco[mname]["oof_threshold_note"] = ("threshold = 90th pct of pooled OOF "
                                            "scores (train-equivalent 10% rule)")
    res["leave_coins_out"] = lco
    return res


def univariate(df, target):
    """Single-feature AUC (signed; >0.5 means higher feature -> more events)."""
    y = df[target].astype(int).values
    out = []
    for f in FEATURES:
        x = df[f].values
        try:
            a = float(roc_auc_score(y, x))
        except ValueError:
            a = None
        out.append({"feature": f, "auc": a,
                    "abs_dev_from_chance": abs(a - 0.5) if a is not None else None})
    return sorted(out, key=lambda r: (r["abs_dev_from_chance"] or 0), reverse=True)


def main():
    all_frames, coverage = [], {}
    for coin in COINS:
        daily = load_daily(coin)
        coverage[coin] = {
            "list": LIST_OF[coin], "venue": "futures" if coin in FUTURES else "spot",
            "first_bar": str(daily["date"].iloc[0].date()),
            "last_bar": str(daily["date"].iloc[-1].date()),
            "n_days": int(len(daily)),
        }
        all_frames.append(build_features(daily))
    df = pd.concat(all_frames, ignore_index=True)
    print("rows per coin after 90d-history + full-label-window requirement:")
    for coin in COINS:
        sub = df[df["coin"] == coin]
        print(f"  {coin}: {len(sub)} rows, y7 events {int(sub['y7'].sum()) if len(sub) else 0}, "
              f"y30 events {int(sub['y30'].sum()) if len(sub) else 0}")
    print(f"rows: {len(df)}  coins: {df['coin'].nunique()}  "
          f"date range {df['date'].min().date()} .. {df['date'].max().date()}")
    print(f"primary base rate (full sample): {df['y7'].mean():.4f} "
          f"({int(df['y7'].sum())}/{len(df)})")
    print(f"secondary base rate (full sample): {df['y30'].mean():.4f} "
          f"({int(df['y30'].sum())}/{len(df)})")
    for lst in ("A", "B"):
        sub = df[df["list_A"] == (1 if lst == "A" else 0)]
        print(f"list {lst}: rows {len(sub)}, y7 base {sub['y7'].mean():.4f} "
              f"({int(sub['y7'].sum())}), y30 base {sub['y30'].mean():.4f} "
              f"({int(sub['y30'].sum())})")

    results = {"coverage": coverage,
               "n_rows": int(len(df)),
               "n_coins": int(df["coin"].nunique()),
               "date_range": [str(df["date"].min().date()), str(df["date"].max().date())],
               "full_base_rate_y7": float(df["y7"].mean()),
               "full_base_rate_y30": float(df["y30"].mean()),
               "primary": run_target(df, "y7", horizon_days=7),
               "secondary": run_target(df, "y30", horizon_days=30),
               "univariate_y7": univariate(df, "y7"),
               "univariate_y30": univariate(df, "y30")}
    with open(OUT, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(json.dumps({"primary_time": results["primary"]["time_split"],
                      "primary_lco": results["primary"]["leave_coins_out"]}, indent=2))
    print(json.dumps({"secondary_time": results["secondary"]["time_split"],
                      "secondary_lco": results["secondary"]["leave_coins_out"]}, indent=2))
    print("univariate y7:", results["univariate_y7"])
    print("univariate y30:", results["univariate_y30"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
