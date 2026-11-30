#!/usr/bin/env python3
"""Blank-slate ML Worker 1 — DIRECTION prediction, 15m/1h/4h/12h.
Fresh instance: analysis from raw Binance klines ONLY.
Data: ~/workspace/gate-scanner/research/data/  (per-coin zipped monthly CSVs)
No other source used. No MEMORY.md, no prior reports, no goal files read.
"""
import os, json, time, zipfile, glob, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, accuracy_score
import lightgbm as lgb

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate-ml-100coin")
os.makedirs(OUT, exist_ok=True)

UNIVERSE = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
IGNORE = {"DOGE","XRP","ADA","LTC","DOT","NEAR","ATOM","AVAX","BCH","ETC","XLM","HBAR"}
assert not (set(UNIVERSE) & IGNORE)
assert len(UNIVERSE) == 100

COLS = ["open_time","open","high","low","close","volume","close_time","quote_volume",
        "num_trades","taker_buy_base","taker_buy_quote","ignore"]
FEATS = ["ret1","ret4","ret12","ret24","rsi14","vol_ratio","vola12","taker_share","dist_high12","dist_low12"]
FEE = 0.0015  # 0.15% round-trip
STOP, TARGET = -0.01, 0.02  # fixed stop/target for net-of-fees trade simulation

def load_coin_tf(coin, tf):
    """tf in 15m,1h,4h (label). Dir suffix is 15 (NOT 15m), 1h, 4h. Returns DataFrame or None."""
    suffix = "15" if tf == "15m" else tf
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    if not files:
        return None
    parts = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if name.endswith(".csv"):
                    parts.append(pd.read_csv(z.open(name), header=None, names=COLS,
                                             usecols=["open_time","open","high","low","close","volume","taker_buy_base"]))
    df = pd.concat(parts, ignore_index=True)
    ot = df["open_time"].to_numpy(dtype=np.int64)
    ot = np.where(ot >= 10**14, ot // 1000, ot)  # us -> ms
    df["open_time"] = ot
    df = df.sort_values("open_time").drop_duplicates("open_time").reset_index(drop=True)
    return df

def resample_12h(df1h):
    idx = pd.to_datetime(df1h["open_time"].to_numpy(), unit="ms", utc=True)
    d = df1h.set_index(idx)
    r = pd.DataFrame({
        "open": d["open"].resample("12h").first(),
        "high": d["high"].resample("12h").max(),
        "low": d["low"].resample("12h").min(),
        "close": d["close"].resample("12h").last(),
        "volume": d["volume"].resample("12h").sum(),
        "taker_buy_base": d["taker_buy_base"].resample("12h").sum(),
    }).dropna().reset_index()
    r["open_time"] = r["index"].to_numpy().astype("datetime64[ms]").astype(np.int64)
    return r[["open_time","open","high","low","close","volume","taker_buy_base"]]

def add_features(df):
    close = df["close"].to_numpy(np.float64)
    high = df["high"].to_numpy(np.float64)
    low = df["low"].to_numpy(np.float64)
    vol = df["volume"].to_numpy(np.float64)
    tb = df["taker_buy_base"].to_numpy(np.float64)
    lc = np.log(close)
    n = len(df)
    def diff(k):
        r = np.full(n, np.nan); r[k:] = lc[k:] - lc[:-k]; return r
    ret1, ret4, ret12, ret24 = diff(1), diff(4), diff(12), diff(24)
    # RSI 14 (Wilder via ewm)
    d = pd.Series(np.concatenate([[0.0], np.diff(lc)]))
    gain = d.clip(lower=0); loss = (-d).clip(lower=0)
    ag = gain.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    al = loss.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    rs = ag / np.maximum(al, 1e-12)
    rsi = 100 - 100/(1+rs)
    vol_s = pd.Series(vol)
    vol_med = vol_s.rolling(24).median().to_numpy()
    vol_ratio = np.log(np.maximum(vol, 1e-12) / np.maximum(vol_med, 1e-12))
    vola12 = pd.Series(ret1).rolling(12).std().to_numpy()
    taker_share = np.clip(tb / np.maximum(vol, 1e-12), 0, 1)
    hi12 = pd.Series(high).rolling(12).max().to_numpy()
    lo12 = pd.Series(low).rolling(12).min().to_numpy()
    dist_high = close/np.maximum(hi12, 1e-12) - 1
    dist_low = close/np.maximum(lo12, 1e-12) - 1
    X = np.column_stack([ret1, ret4, ret12, ret24, rsi/100.0, vol_ratio, vola12,
                         taker_share, dist_high, dist_low]).astype(np.float32)
    # forward returns / excursions
    fwd1 = np.full(n, np.nan); fwd1[:-1] = lc[1:] - lc[:-1]
    fwd4 = np.full(n, np.nan); fwd4[:-4] = lc[4:] - lc[:-4]
    def fwd_minmax(arr, H):
        # min/max of arr[i+1..i+H] relative to close[i]
        from numpy.lib.stride_tricks import sliding_window_view
        pad = np.concatenate([arr[1:], [np.nan]*H])
        w = sliding_window_view(pad, H)[:n]
        with np.errstate(all="ignore"):
            out_min = np.nanmin(w, axis=1) / close - 1
            out_max = np.nanmax(w, axis=1) / close - 1
        return out_min.astype(np.float32), out_max.astype(np.float32)
    lo_min1, hi_max1 = fwd_minmax(low, 1)
    lo_min4, hi_max4 = fwd_minmax(low, 4)
    hi_min1, hi_max1b = fwd_minmax(high, 1)
    hi_min4, hi_max4b = fwd_minmax(high, 4)
    y1 = (fwd1 > 0).astype(np.int8)
    y4 = (fwd4 > 0).astype(np.int8)
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1)) & (~np.isnan(fwd4))
    return X, y1, y4, fwd1.astype(np.float32), fwd4.astype(np.float32), \
        lo_min1, hi_max1b, lo_min4, hi_max4b, valid

def auc_or_nan(y, s):
    if len(np.unique(y)) < 2 or len(y) < 100:
        return None
    try:
        return float(roc_auc_score(y, s))
    except Exception:
        return None

def hit(y, pred):
    return float(np.mean(np.asarray(pred) == y)) if len(y) >= 100 else None

def net_fee_stats(y_true_dir, pred_dir, fwd_ret, lo_min, hi_max):
    """Trade: long if pred up, short if pred down. Hold horizon; stop -1% / target +2%
    (stop-first). Gross = signed realised return; net = gross - 0.15% fee."""
    pred_dir = np.asarray(pred_dir)  # +1 long, -1 short
    gross = np.empty(len(pred_dir), dtype=np.float64)
    adv = np.where(pred_dir > 0, lo_min, -hi_max)   # adverse excursion (negative number)
    fav = np.where(pred_dir > 0, hi_max, -lo_min)   # favourable excursion
    stop_hit = adv <= STOP
    tgt_hit = (~stop_hit) & (fav >= TARGET)
    gross = np.where(stop_hit, STOP, np.where(tgt_hit, TARGET, pred_dir * fwd_ret))
    net = gross - FEE
    return {"n_trades": int(len(net)), "mean_net_per_trade": float(np.mean(net)),
            "mean_gross_per_trade": float(np.mean(gross)),
            "win_rate_net": float(np.mean(net > 0)),
            "total_net": float(np.sum(net)), "stop_hit_rate": float(np.mean(stop_hit)),
            "target_hit_rate": float(np.mean(tgt_hit))}

def fit_logreg(Xtr, ytr):
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    m.fit(Xtr, ytr)
    return m

def fit_lgbm(Xtr, ytr):
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31,
                           min_child_samples=100, subsample=0.8, colsample_bytree=0.8,
                           n_jobs=4, verbosity=-1)
    m.fit(Xtr, ytr)
    return m

RESULTS = {"meta": {}, "pooled": {}, "per_coin": {}, "best_per_cell": [],
           "above_60": [], "net_fees": [], "first_bar": {}, "missing": []}
RULES = {"MOM4": 1, "REV1": 2, "RSI": 3}  # score column index in X: ret4=1, ret1=0, rsi=4

def run_tf(tf):
    print(f"\n=== TF {tf} ===", flush=True)
    t0 = time.time()
    pooled = {"pooled": {}, "per_coin": {}}
    RESULTS["pooled"][tf] = {}
    RESULTS["per_coin"][tf] = {}
    # storage for pooled fit
    store = {"A": {"Xtr": [], "y1tr": [], "y4tr": [], "Xte": [], "y1te": [], "y4te": [],
                   "coin": [], "fwd1": [], "fwd4": [], "lo1": [], "hi1": [], "lo4": [], "hi4": []},
             "B": {"Xtr": [], "y1tr": [], "y4tr": [], "Xte": [], "y1te": [], "y4te": [],
                   "coin": [], "fwd1": [], "fwd4": [], "lo1": [], "hi1": [], "lo4": [], "hi4": []}}
    percoin_logreg_proba = {}  # (coin,target) -> testA proba (aligned with store A Xte rows of that coin)
    percoin_rows = {}  # coin -> (sliceA_start, sliceA_end) filled later
    coin_first = {}
    for ci, coin in enumerate(UNIVERSE):
        if tf == "12h":
            df1 = load_coin_tf(coin, "1h")
            if df1 is None:
                RESULTS["missing"].append((coin, tf)); continue
            df = resample_12h(df1)
            del df1
        else:
            df = load_coin_tf(coin, tf)
            if df is None:
                RESULTS["missing"].append((coin, tf)); continue
        coin_first[coin] = str(pd.to_datetime(int(df["open_time"].iloc[0]), unit="ms", utc=True).date())
        X, y1, y4, fwd1, fwd4, lo1, hi1, lo4, hi4, valid = add_features(df)
        del df
        X, y1, y4 = X[valid], y1[valid], y4[valid]
        fwd1, fwd4, lo1, hi1, lo4, hi4 = fwd1[valid], fwd4[valid], lo1[valid], hi1[valid], lo4[valid], hi4[valid]
        n = len(X)
        if n < 500:
            RESULTS["missing"].append((coin, tf, f"short n={n}")); continue
        nA = int(n * 0.70); nB_tr = int(n * 0.50); nB_te0, nB_te1 = nB_tr, int(n * 0.80)
        slA_tr, slA_te = slice(0, nA), slice(nA, n)
        slB_tr, slB_te = slice(0, nB_tr), slice(nB_te0, nB_te1)
        RESULTS["per_coin"][tf].setdefault(coin, {})
        # ---- rules, both splits, both targets ----
        for tgt, y in (("y1", y1), ("y4", y4)):
            for split, sl_tr, sl_te in (("A", slA_tr, slA_te), ("B", slB_tr, slB_te)):
                yte = y[sl_te]
                for rname, col, sgn in (("MOM4", 1, 1), ("REV1", 0, -1), ("RSI", 4, -1)):
                    s = sgn * X[sl_te, col].astype(np.float64)
                    pred = (s > 0).astype(np.int8)
                    # RSI rule: score -rsi, pred up if rsi<50 -> s>0 iff rsi<0.5 scaled... rsi col is rsi/100, -rsi>0 never; fix: use (0.5 - rsi)
                    if rname == "RSI":
                        s = (0.5 - X[sl_te, col].astype(np.float64))
                        pred = (s > 0).astype(np.int8)
                    RESULTS["per_coin"][tf][coin].setdefault(tgt, {})[f"RULE_{rname}_{split}"] = {
                        "auc": auc_or_nan(yte, s), "hit_rate": hit(yte, pred),
                        "base_rate": float(np.mean(yte)), "n": int(len(yte))}
        # ---- per-coin LogReg, split A only ----
        for tgt, y in (("y1", y1), ("y4", y4)):
            try:
                m = fit_logreg(X[slA_tr], y[slA_tr])
                p = m.predict_proba(X[slA_te])[:, 1]
                pred = (p > 0.5).astype(np.int8)
                RESULTS["per_coin"][tf][coin].setdefault(tgt, {})["LOGREG_PC_A"] = {
                    "auc": auc_or_nan(y1[slA_te] if tgt == "y1" else y4[slA_te], p),
                    "hit_rate": hit(y1[slA_te] if tgt == "y1" else y4[slA_te], pred),
                    "base_rate": float(np.mean(y1[slA_te] if tgt == "y1" else y4[slA_te])),
                    "n": int(n - nA)}
                percoin_logreg_proba[(coin, tgt)] = p.astype(np.float32)
            except Exception as e:
                print(f"  logreg fail {coin} {tf} {tgt}: {e}", flush=True)
        # ---- accumulate pooled stores (cap 15m train to ~every 4th row) ----
        step_tr = 4 if (tf == "15m") else 1
        for split, sl_tr, sl_te in (("A", slA_tr, slA_te), ("B", slB_tr, slB_te)):
            S = store[split]
            idx_tr = np.arange(sl_tr.start, sl_tr.stop, step_tr)
            S["Xtr"].append(X[idx_tr]); S["y1tr"].append(y1[idx_tr]); S["y4tr"].append(y4[idx_tr])
            S["Xte"].append(X[sl_te]); S["y1te"].append(y1[sl_te]); S["y4te"].append(y4[sl_te])
            S["coin"].append(np.full(sl_te.stop - sl_te.start, ci, dtype=np.int16))
            S["fwd1"].append(fwd1[sl_te]); S["fwd4"].append(fwd4[sl_te])
            S["lo1"].append(lo1[sl_te]); S["hi1"].append(hi1[sl_te])
            S["lo4"].append(lo4[sl_te]); S["hi4"].append(hi4[sl_te])
        if (ci + 1) % 25 == 0:
            print(f"  {tf}: {ci+1}/100 coins, {time.time()-t0:.0f}s", flush=True)
    RESULTS["first_bar"][tf] = coin_first
    # ---- pooled fits ----
    for split in ("A", "B"):
        S = store[split]
        if not S["Xtr"]:
            print(f"  {tf} split {split}: NO pooled rows (all coins skipped?)", flush=True)
            continue
        Xtr = np.concatenate(S["Xtr"]); y1tr = np.concatenate(S["y1tr"]); y4tr = np.concatenate(S["y4tr"])
        Xte = np.concatenate(S["Xte"]); y1te = np.concatenate(S["y1te"]); y4te = np.concatenate(S["y4te"])
        coin_te = np.concatenate(S["coin"])
        fwd = {"y1": np.concatenate(S["fwd1"]), "y4": np.concatenate(S["fwd4"])}
        lo = {"y1": np.concatenate(S["lo1"]), "y4": np.concatenate(S["lo4"])}
        hi = {"y1": np.concatenate(S["hi1"]), "y4": np.concatenate(S["hi4"])}
        print(f"  {tf} split {split}: pooled train {len(Xtr)} test {len(Xte)}", flush=True)
        for tgt, ytr, yte in (("y1", y1tr, y1te), ("y4", y4tr, y4te)):
            RESULTS["pooled"][tf].setdefault(tgt, {})[split] = {}
            for mname, fitfn in (("LOGREG_POOL", fit_logreg), ("LGBM_POOL", fit_lgbm)):
                m = fitfn(Xtr, ytr)
                p = m.predict_proba(Xte)[:, 1].astype(np.float32)
                pred = (p > 0.5).astype(np.int8)
                d = {"auc": auc_or_nan(yte, p), "hit_rate": hit(yte, pred),
                     "base_rate": float(np.mean(yte)), "n": int(len(yte))}
                RESULTS["pooled"][tf][tgt][split][mname] = d
                # per-coin breakdown for pooled models
                for ci, coin in enumerate(UNIVERSE):
                    mask = coin_te == ci
                    if mask.sum() < 100:
                        continue
                    RESULTS["per_coin"][tf].setdefault(coin, {}).setdefault(tgt, {})[f"{mname}_{split}"] = {
                        "auc": auc_or_nan(yte[mask], p[mask]), "hit_rate": hit(yte[mask], pred[mask]),
                        "base_rate": float(np.mean(yte[mask])), "n": int(mask.sum())}
                # net-of-fees (split A only, to bound compute)
                if split == "A":
                    nf = net_fee_stats(yte, np.where(pred == 1, 1, -1),
                                       fwd[tgt].astype(np.float64), lo[tgt].astype(np.float64), hi[tgt].astype(np.float64))
                    RESULTS["net_fees"].append({"timeframe": tf, "target": tgt, "split": split,
                                                "model": mname, **nf})
                    RESULTS["pooled"][tf][tgt][split][mname]["net"] = nf
                del m, p, pred
            # rules pooled (split A and B) + net fees for best rule on A
            for rname, col, sgn in (("MOM4", 1, 1), ("REV1", 0, -1), ("RSI", 4, -1)):
                if rname == "RSI":
                    s = (0.5 - Xte[:, col].astype(np.float64))
                else:
                    s = sgn * Xte[:, col].astype(np.float64)
                pred = (s > 0).astype(np.int8)
                RESULTS["pooled"][tf][tgt][split][f"RULE_{rname}"] = {
                    "auc": auc_or_nan(yte, s), "hit_rate": hit(yte, pred),
                    "base_rate": float(np.mean(yte)), "n": int(len(yte))}
                if split == "A":
                    nf = net_fee_stats(yte, np.where(pred == 1, 1, -1),
                                       fwd[tgt].astype(np.float64), lo[tgt].astype(np.float64), hi[tgt].astype(np.float64))
                    RESULTS["net_fees"].append({"timeframe": tf, "target": tgt, "split": split,
                                                "model": f"RULE_{rname}", **nf})
            # per-coin LogReg net fees (split A): need aligned proba per coin
            if split == "A":
                p_pc = np.zeros(len(Xte), dtype=np.float32)
                off = 0
                for ci, coin in enumerate(UNIVERSE):
                    msk_n = int((coin_te == ci).sum())
                    key = (coin, tgt)
                    if key in percoin_logreg_proba and msk_n == len(percoin_logreg_proba[key]):
                        idx = np.where(coin_te == ci)[0]
                        p_pc[idx] = percoin_logreg_proba[key]
                    off += msk_n
                pred_pc = (p_pc > 0.5).astype(np.int8)
                # only where proba was actually filled (coins present); rows with p=0.5 default are rare/missing
                nf = net_fee_stats(yte, np.where(pred_pc == 1, 1, -1),
                                   fwd[tgt].astype(np.float64), lo[tgt].astype(np.float64), hi[tgt].astype(np.float64))
                RESULTS["net_fees"].append({"timeframe": tf, "target": tgt, "split": split,
                                            "model": "LOGREG_PC", **nf})
        # free pooled arrays
        del Xtr, y1tr, y4tr, Xte, y1te, y4te, coin_te
    print(f"=== TF {tf} done in {time.time()-t0:.0f}s ===", flush=True)
    with open(os.path.join(OUT, "worker1_direction.json"), "w") as f:
        json.dump(RESULTS, f)
    print("checkpoint saved", flush=True)

def best_per_cell_and_flags():
    """Best accuracy per coin x TF cell (split A), both targets; flag >60%."""
    for tf in ("15m", "1h", "4h", "12h"):
        for tgt in ("y1", "y4"):
            for coin in UNIVERSE:
                cands = []
                d = RESULTS["per_coin"].get(tf, {}).get(coin, {}).get(tgt, {})
                for k, v in d.items():
                    if k.endswith("_A") and v.get("hit_rate") is not None and v.get("n", 0) >= 100:
                        cands.append((v["hit_rate"], k, v))
                if not cands:
                    continue
                cands.sort(reverse=True)
                best_hit, best_model, best_v = cands[0]
                # second-split accuracy for same model family
                bkey = best_model.replace("_A", "_B")
                b2 = d.get(bkey, {})
                row = {"coin": coin, "timeframe": tf, "target": tgt, "best_model": best_model,
                       "accuracy": round(best_hit, 4), "base_rate": round(best_v["base_rate"], 4),
                       "n": best_v["n"], "auc": best_v.get("auc"),
                       "splitB_accuracy": (round(b2["hit_rate"], 4) if b2.get("hit_rate") is not None else None),
                       "splitB_n": b2.get("n"), "splitB_model": bkey if b2 else None,
                       "above_60": bool(best_hit > 0.60)}
                RESULTS["best_per_cell"].append(row)
                if best_hit > 0.60:
                    RESULTS["above_60"].append(row)
    RESULTS["above_60"].sort(key=lambda r: -r["accuracy"])

def verify_flagged_cells():
    """Re-check every >60% cell's winning model on split B with a fresh fit where needed.
    Pooled-model and rule split-B numbers already exist in per_coin (suffix _B).
    Per-coin LogReg needs a fresh split-B fit: do it here for flagged LOGREG_PC cells."""
    todo = [r for r in RESULTS["above_60"] if r["best_model"] == "LOGREG_PC_A"]
    if not todo:
        return
    print(f"Verifying {len(todo)} flagged per-coin LogReg cells on split B...", flush=True)
    for r in todo:
        coin, tf, tgt = r["coin"], r["timeframe"], r["target"]
        try:
            if tf == "12h":
                df = resample_12h(load_coin_tf(coin, "1h"))
            else:
                df = load_coin_tf(coin, tf)
            X, y1b, y4b, f1, f4, lo1, hi1, lo4, hi4, valid = add_features(df)
            del df
            X = X[valid]
            y = (y1b if tgt == "y1" else y4b)[valid]
            n = len(X); nB_tr = int(n*0.50); te = slice(nB_tr, int(n*0.80))
            m = fit_logreg(X[:nB_tr], y[:nB_tr])
            p = m.predict_proba(X[te])[:, 1]
            r["splitB_accuracy_verified"] = round(float(np.mean((p > 0.5).astype(np.int8) == y[te])), 4)
            r["splitB_auc_verified"] = auc_or_nan(y[te], p)
            r["holds_on_splitB"] = bool(r["splitB_accuracy_verified"] > 0.60)
        except Exception as e:
            r["splitB_verify_error"] = str(e)
            print(f"  verify fail {r}: {e}", flush=True)

def main():
    t0 = time.time()
    RESULTS["meta"] = {
        "worker": "worker1_direction",
        "data": "Binance klines zips under ~/workspace/gate-scanner/research/data/ only (Sep 2024-Nov 2026); 100-coin universe as briefed; 12h resampled from 1h (12x1h, 00:00/12:00 UTC)",
        "isolation": "Fresh instance. Used ONLY the candle data above. Did NOT read MEMORY.md, any prior research report, or any goal file.",
        "features": FEATS,
        "targets": "sign of next-1-bar log return (y1); sign of next-4-bar log return (y4)",
        "models": ["LogisticRegression (per-coin + pooled)", "LightGBM (pooled)", "RULE_MOM4 (ret4>0)", "RULE_REV1 (ret1<0)", "RULE_RSI (rsi<50)"],
        "splits": "A: train first 70%, test last 30%. B: train first 50%, test 50-80%. Chronological only, never shuffled.",
        "fees": "0.15% round-trip; stop -1% / target +2% (stop-first) over the holding horizon",
        "timestamp_rule": "open_time >=1e14 divided by 1000 (us->ms); sorted + deduped on open_time",
    }
    for tf in ("15m", "1h", "4h", "12h"):
        run_tf(tf)
    best_per_cell_and_flags()
    verify_flagged_cells()
    RESULTS["meta"]["runtime_sec"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "worker1_direction.json"), "w") as f:
        json.dump(RESULTS, f)
    print("ALL DONE", RESULTS["meta"]["runtime_sec"], "s; above-60 cells:", len(RESULTS["above_60"]), flush=True)

if __name__ == "__main__":
    main()
