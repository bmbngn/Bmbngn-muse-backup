#!/usr/bin/env python3
"""Phase 7 prep: per-coin data + frozen ML ensemble.

For each coin: load 1h + 15m klines, resample daily/4h (completed
buckets only), build the vectorised ML feature matrix, validate it
against a direct transcription of gate_scan.ml_direction's feature loop
on random warmup rows, train the frozen ensemble on warmup rows whose
24h-ahead label also closes inside warmup, batch-predict p_long for
every 1h candle, and save prep/<coin>.npz + prep/<coin>_model.pkl.

Usage: prep.py [--coins BTC ETH ...] [--check-features]
"""
import argparse
import json
import os
import pickle
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

HERE = os.path.dirname(os.path.abspath(__file__))


def prep_coin(coin, check_features=True):
    t0 = time.time()
    t1, o, h, l, c, v = C.load_klines(coin, "1h")
    t15, o15, h15, l15, c15, v15 = C.load_klines(coin, "15")
    td, od, hd, ld, cd, vd = C.resample_ohlcv(t1, o, h, l, c, v, 24 * 3600_000)
    t4, o4, h4, l4, c4, v4 = C.resample_ohlcv(t1, o, h, l, c, v, 4 * 3600_000)
    X = C.ml_features(o, h, l, c, v)
    vr = C.vol_ratio_series(c)
    # True-range / ATR(14) absolute, RSI(14), 24h signed returns
    tr = np.empty(len(c))
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - c[:-1]),
                                np.abs(l[1:] - c[:-1])])
    atr14 = C._roll_mean(tr, 14)
    ret24 = np.full(len(c), np.nan)
    ret24[24:] = c[24:] / c[:-24] - 1
    ret24 *= 100.0

    # --- feature-equivalence check vs the slow transcription
    feat_maxdiff = None
    if check_features:
        rng = np.random.RandomState(7)
        warm_idx = np.where((t1 >= C.WARMUP_START_MS) & (t1 < C.TRADE_START_MS))[0]
        sample = rng.choice(warm_idx[warm_idx >= 200], size=8, replace=False)
        diffs = []
        for i in sample:
            slow = np.array(C.slow_feature_row(o, h, l, c, v, int(i)))
            fast = X[i]
            diffs.append(np.max(np.abs(slow - fast)))
        feat_maxdiff = float(max(diffs))

    # --- frozen ensemble on warmup
    warm = np.where((t1 >= C.WARMUP_START_MS) & (t1 < C.TRADE_START_MS))[0]
    # training rows: i in warmup, i >= 72, label close i+24 also < trade start
    train_idx = [i for i in warm if i >= 72 and t1[i + 24] < C.TRADE_START_MS]
    Xtr = X[train_idx]
    ytr = (c[np.array(train_idx) + 24] > c[np.array(train_idx)]).astype(int)
    assert np.isfinite(Xtr).all(), f"{coin}: non-finite training features"
    models, acc, base, name = C.train_frozen(Xtr, ytr)
    # batch p_long for every valid row
    valid = ~np.isnan(X[:, 0])
    p_long = np.full(len(c), np.nan)
    p_long[valid] = C.ensemble_proba(models, X[valid])

    os.makedirs(C.PREP, exist_ok=True)
    np.savez_compressed(
        os.path.join(C.PREP, f"{coin}.npz"),
        t1=t1, o=o, h=h, l=l, c=c, v=v,
        t15=t15, o15=o15, h15=h15, l15=l15, c15=c15, v15=v15,
        td=td, od=od, hd=hd, ld=ld, cd=cd, vd=vd,
        t4=t4, o4=o4, h4=h4, l4=l4, c4=c4, v4=v4,
        X=X, p_long=p_long, vol_ratio=vr, atr14=atr14, ret24=ret24)
    with open(os.path.join(C.PREP, f"{coin}_model.pkl"), "wb") as fh:
        pickle.dump({"models": models, "acc": acc, "base": base,
                     "name": name, "n_train": len(train_idx),
                     "train_idx": np.array(train_idx)}, fh)
    meta = {"coin": coin, "n_1h": int(len(c)), "n_15m": int(len(c15)),
            "n_daily": int(len(td)), "n_4h": int(len(t4)),
            "n_train": int(len(train_idx)),
            "frozen_acc": acc, "frozen_base": base, "model": name,
            "feat_maxdiff": feat_maxdiff,
            "ml_edge_ok": bool(acc is not None and acc >= 0.50),
            "prep_seconds": round(time.time() - t0, 1)}
    with open(os.path.join(C.PREP, f"{coin}_meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    print(f"{coin}: train={len(train_idx)} acc={acc:.4f} base={base:.4f} "
          f"edge_ok={meta['ml_edge_ok']} feat_maxdiff={feat_maxdiff:.2e} "
          f"({meta['prep_seconds']}s)", flush=True)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", nargs="*", default=C.COINS)
    ap.add_argument("--no-check", action="store_true")
    args = ap.parse_args()
    metas = {}
    for coin in args.coins:
        metas[coin] = prep_coin(coin, check_features=not args.no_check)
    with open(os.path.join(HERE, "prep_summary.json"), "w") as fh:
        json.dump(metas, fh, indent=1)
    print("prep done:", {k: round(m["frozen_acc"], 4) for k, m in metas.items()})


if __name__ == "__main__":
    main()
