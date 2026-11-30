"""Blank-slate Worker 2 — direction 1d/3d, magnitude (all TFs), per-coin heterogeneity.
Fresh instance: analysis from raw Binance klines ONLY. No prior reports/memory read.
Data: ~/workspace/gate-scanner/research/data/  (per-coin zips, monthly + Nov daily)
"""
import os, glob, json, zipfile, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import xgboost as xgb

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate-ml-100coin")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
IGNORE = {"DOGE","XRP","ADA","LTC","DOT","NEAR","ATOM","AVAX","BCH","ETC","XLM","HBAR"}

def dname(c): return c.lower()

def load_tf(coin, tf):
    """tf in 15,1h,4h. Returns df indexed by UTC datetime, cols o,h,l,c,v,qv,nt,tbb,tbq."""
    d = os.path.join(DATA, f"{dname(coin)}_klines{tf}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    if not files: return None
    frames = []
    for f in files:
        try: z = zipfile.ZipFile(f)
        except Exception: continue
        for name in z.namelist():
            if not name.endswith(".csv"): continue
            try:
                df = pd.read_csv(z.open(name), header=None, usecols=[0,1,2,3,4,5,6,7,8,9,10])
            except Exception: continue
            frames.append(df)
    if not frames: return None
    df = pd.concat(frames, ignore_index=True)
    df.columns = ["ot","o","h","l","c","v","ct","qv","nt","tbb","tbq"]
    ot = df["ot"].to_numpy(dtype=np.int64)
    ot = np.where(ot >= 10**14, ot//1000, ot)  # us -> ms
    df["ts"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df.sort_values("ts").drop_duplicates("ts")
    df = df.set_index("ts")
    return df[["o","h","l","c","v","qv","nt","tbb","tbq"]].astype(np.float32)

def resample(df1h, kind):
    """kind: 12h, 1d, 3d from 1h."""
    df = df1h.copy()
    if kind == "12h":
        key = df.index.floor("12h")
    elif kind == "1d":
        key = df.index.floor("D")
    elif kind == "3d":
        days = (df.index.normalize() - pd.Timestamp("2024-09-01", tz="UTC")).days
        key = pd.Timestamp("2024-09-01", tz="UTC") + pd.to_timedelta((days//3)*3, unit="D")
    else: raise ValueError(kind)
    g = df.groupby(key)
    out = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(),
                        "c": g["c"].last(), "v": g["v"].sum(), "qv": g["qv"].sum(),
                        "nt": g["nt"].sum(), "tbb": g["tbb"].sum(), "tbq": g["tbq"].sum()})
    out.index.name = "ts"
    # drop last bucket if it may be incomplete (only if it is the global last timestamp bucket)
    return out

def make_features(df):
    """Features from closed bars only (all lags). Returns X (float32), y dict, index."""
    c = df["c"].to_numpy(dtype=np.float64)
    o = df["o"].to_numpy(dtype=np.float64); h = df["h"].to_numpy(dtype=np.float64)
    l = df["l"].to_numpy(dtype=np.float64); v = df["v"].to_numpy(dtype=np.float64)
    qv = df["qv"].to_numpy(dtype=np.float64); tbq = df["tbq"].to_numpy(dtype=np.float64)
    lr = np.zeros(len(df)); lr[1:] = np.log(c[1:]/c[:-1])
    def lag_sum(a, n):
        s = np.zeros(len(a)); cs = np.concatenate([[0], np.cumsum(a)])
        for i in range(len(a)):
            lo = max(0, i-n); s[i] = cs[i]-cs[lo] if i>0 else 0.0
        return s
    def roll_std(a, n):
        out = np.full(len(a), np.nan)
        for i in range(n, len(a)): out[i] = np.std(a[i-n:i])
        return out
    def roll_mean(a, n):
        out = np.full(len(a), np.nan)
        cs = np.concatenate([[0], np.cumsum(a)])
        for i in range(n, len(a)): out[i] = (cs[i]-cs[i-n])/n
        return out
    r1 = np.concatenate([[0], lr[:-1]])          # last closed bar return
    r2 = np.concatenate([[0,0], lr[:-2]]) if len(lr)>2 else np.zeros(len(lr))
    r4 = lag_sum(np.concatenate([[0], lr[:-1]]), 4)
    r8 = lag_sum(np.concatenate([[0], lr[:-1]]), 8)
    r20 = lag_sum(np.concatenate([[0], lr[:-1]]), 20)
    absr1 = np.abs(r1)
    vol20 = roll_std(np.concatenate([[0], lr[:-1]]), 20)
    vm20 = roll_mean(v, 20)
    vol_ratio = np.where(vm20>0, v/np.where(vm20==0, np.nan, vm20), np.nan)
    # volume z vs rolling 20
    vs20 = roll_std(v, 20)
    vol_z = np.where(vs20>0, (v-vm20)/np.where(vs20==0, np.nan, vs20), np.nan)
    tbs = np.where(qv>0, tbq/np.where(qv==0, np.nan, qv), np.nan)
    tbs_lag = np.concatenate([[np.nan], tbs[:-1]])
    tbs_m5 = roll_mean(np.concatenate([[np.nan], tbs[:-1]]), 5)
    body = np.abs(c-o); rng = h-l
    wick = np.where(body>0, rng/np.where(body==0, np.nan, body), np.nan)
    wick = np.clip(wick, 0, 20)
    wick_lag = np.concatenate([[np.nan], wick[:-1]])
    hrs = df.index.hour.to_numpy(dtype=np.float64) + df.index.minute.to_numpy()/60.0
    hs, hc = np.sin(2*np.pi*hrs/24), np.cos(2*np.pi*hrs/24)
    dow = df.index.dayofweek.to_numpy(dtype=np.float64)
    X = np.column_stack([r1, r2, r4, r8, r20, absr1, vol20, vol_ratio, vol_z,
                         tbs_lag, tbs_m5, wick_lag, hs, hc, dow/6.0]).astype(np.float32)
    # targets: next-1 and next-4 bar log returns (from close t to close t+k)
    fut1 = np.full(len(df), np.nan); fut1[:-1] = np.log(c[1:]/c[:-1])
    fut4 = np.full(len(df), np.nan)
    if len(df) > 4: fut4[:-4] = np.log(c[4:]/c[:-4])
    # rolling vol baseline for magnitude (vol20 at t)
    return X, {"fut1": fut1, "fut4": fut4, "vol20": vol20, "lr": lr}, df.index

FEATS = ["r1","r2","r4","r8","r20","absr1","vol20","vol_ratio","vol_z","tbs_lag","tbs_m5","wick_lag","hour_sin","hour_cos","dow"]

def chrono_split(n, frac=0.6, gap=4):
    cut = int(n*frac)
    tr = np.arange(0, cut-gap); te = np.arange(cut, n)
    return tr, te

def auc_safe(y, p):
    if len(np.unique(y)) < 2 or len(y) < 10: return None
    try: return float(roc_auc_score(y, p))
    except Exception: return None

def eval_dir(X, ydir, frac=0.6):
    """y dir: 0/1 array with NaN mask handled outside. Returns dict of model metrics on test."""
    n = len(ydir)
    tr, te = chrono_split(n, frac)
    ok_tr = ~np.isnan(X[tr]).any(axis=1); ok_te = ~np.isnan(X[te]).any(axis=1)
    tr_i, te_i = tr[ok_tr], te[ok_te]
    if len(tr_i) < 100 or len(te_i) < 30: return {"n_train": int(len(tr_i)), "n_test": int(len(te_i)), "insufficient": True}
    Xtr, Xte = X[tr_i], X[te_i]; ytr, yte = ydir[tr_i], ydir[te_i]
    base = float(max(yte.mean(), 1-yte.mean()))
    res = {"n_train": int(len(tr_i)), "n_test": int(len(te_i)), "base_rate": base,
           "up_rate_test": float(yte.mean())}
    # LR
    try:
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
        m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:,1]
        res["lr_auc"] = auc_safe(yte, p); res["lr_hit"] = float(((p>0.5)==yte).mean())
    except Exception as e: res["lr_err"] = str(e)[:80]
    # XGB
    try:
        m = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                              subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
        m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:,1]
        res["xgb_auc"] = auc_safe(yte, p); res["xgb_hit"] = float(((p>0.5)==yte).mean())
    except Exception as e: res["xgb_err"] = str(e)[:80]
    # Rules: momentum (r4>0 -> up), mean-reversion (r1<0 -> up)
    res["rule_mom_hit"] = float(((X[te_i,3]>0)==yte).mean())
    res["rule_mr_hit"] = float(((X[te_i,0]<0)==yte).mean())
    res["rule_mom_auc"] = auc_safe(yte, X[te_i,3])
    res["rule_mr_auc"] = auc_safe(yte, -X[te_i,0])
    return res

def eval_mag(X, fut, vol20, frac=0.6):
    """fut: future log returns array. Returns R2 / big-move AUC for XGB-reg, Ridge, vol baseline."""
    mag = np.abs(fut)
    n = len(fut); tr, te = chrono_split(n, frac)
    mask = ~np.isnan(mag) & ~np.isnan(X).any(axis=1)
    tr_i = tr[mask[tr]]; te_i = te[mask[te]]
    if len(tr_i) < 100 or len(te_i) < 30: return {"n_train": int(len(tr_i)), "n_test": int(len(te_i)), "insufficient": True}
    Xtr, Xte = X[tr_i], X[te_i]; ytr, yte = mag[tr_i], mag[te_i]
    thr = float(np.quantile(ytr, 0.75)); big_te = (yte > thr).astype(int)
    res = {"n_train": int(len(tr_i)), "n_test": int(len(te_i)), "thr75_train": thr,
           "mean_abs_test": float(yte.mean()), "big_rate_test": float(big_te.mean())}
    def r2(yp):
        ss = float(np.sum((yte-yp)**2)); st = float(np.sum((yte-yte.mean())**2))
        return float(1-ss/st) if st>0 else None
    # XGB regressor
    try:
        m = xgb.XGBRegressor(n_estimators=150, max_depth=3, learning_rate=0.05,
                             subsample=0.8, colsample_bytree=0.8, n_jobs=2)
        m.fit(Xtr, ytr); yp = m.predict(Xte)
        res["xgb_r2"] = r2(yp); res["xgb_big_auc"] = auc_safe(big_te, yp)
        # predicted-big lift: top-quartile predicted mag
        q = np.quantile(yp, 0.75); sel = yp >= q
        res["xgb_predbig_rate"] = float(big_te[sel].mean()) if sel.sum()>0 else None
        res["xgb_predbig_mean_abs"] = float(yte[sel].mean()) if sel.sum()>0 else None
        res["xgb_predbig_n"] = int(sel.sum())
        # direction conditional on predicted big vs unconditional big
        fut_te = fut[te_i]
        res["p_up_given_predbig"] = float((fut_te[sel]>0).mean()) if sel.sum()>10 else None
        res["p_up_given_big"] = float((fut_te[big_te==1]>0).mean()) if (big_te==1).sum()>10 else None
        res["p_up_all_test"] = float((fut_te>0).mean())
    except Exception as e: res["xgb_err"] = str(e)[:80]
    # Ridge
    try:
        m = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        m.fit(Xtr, ytr); yp = m.predict(Xte)
        res["ridge_r2"] = r2(yp); res["ridge_big_auc"] = auc_safe(big_te, yp)
    except Exception as e: res["ridge_err"] = str(e)[:80]
    # vol baseline: vol20 predicts magnitude
    v_te = vol20[te_i]; v_tr = vol20[tr_i]
    ok = ~np.isnan(v_te)
    if ok.sum() > 30:
        res["vol_r2"] = r2(np.where(np.isnan(v_te), yte.mean(), v_te))
        res["vol_big_auc"] = auc_safe(big_te[ok], v_te[ok])
    return res

def hetero_stats(df, X, lr):
    """Per-coin descriptive stats on a raw TF df."""
    vol = float(np.std(lr[1:])) if len(lr)>2 else None
    ac1 = float(np.corrcoef(lr[1:-1], lr[2:])[0,1]) if len(lr)>10 else None
    med_qv = float(np.median(df["qv"].to_numpy(dtype=np.float64)))
    o = df["o"].to_numpy(dtype=np.float64); c = df["c"].to_numpy(dtype=np.float64)
    h = df["h"].to_numpy(dtype=np.float64); l = df["l"].to_numpy(dtype=np.float64)
    body = np.abs(c-o); rng = h-l
    wbr = float(np.median(np.where(body>1e-12, rng/np.where(body==0, np.nan, body), np.nan)))
    ext5 = float((np.abs(lr) > np.log(1.05)).mean())
    ext2 = float((np.abs(lr) > np.log(1.02)).mean())
    # volume spike with no follow-through: top-5% volume bars, next-bar |ret| below median
    v = df["v"].to_numpy(dtype=np.float64)
    thr = np.quantile(v, 0.95)
    spike = v[:-1] > thr
    if spike.sum() > 20:
        nxt = np.abs(lr[1:])[spike[:-1] if len(spike)==len(lr)-1 else spike]
        no_follow = float((np.abs(lr[1:])[spike] < np.median(np.abs(lr[1:]))).mean()) if spike.sum()>0 else None
    else: no_follow = None
    return {"vol_per_bar": vol, "autocorr_lag1": ac1, "median_quote_vol": med_qv,
            "wick_body_median": wbr, "extreme_gt5pct": ext5, "extreme_gt2pct": ext2,
            "vol_spike_no_follow": no_follow, "first_bar": str(df.index[0].date()), "n_bars": int(len(df))}

results = {"method": "Fresh instance. Data ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/ (Sep 2024-Oct 2026 monthly + Nov 2026 daily). No memory, no prior reports, no other files read. Chronological 60/40 splits (gap 4 bars), closed-bar features only.",
           "universe_n": len(COINS), "coins": COINS,
           "direction_1d": {}, "direction_3d": {}, "direction_pooled": {},
           "magnitude": {}, "heterogeneity": {}}

# ---------- PART 1: direction 1d / 3d (from 1h) ----------
pooled = {}
for tf_name, kind in [("1d","1d"), ("3d","3d")]:
    X_all, y1_all, y4_all, per = [], [], [], {}
    for coin in COINS:
        df1h = load_tf(coin, "1h")
        if df1h is None or len(df1h) < 50:
            per[coin] = {"error": "no/insufficient 1h data", "n_1h": 0 if df1h is None else len(df1h)}; continue
        df = resample(df1h, kind)
        X, tgt, idx = make_features(df)
        y1 = (tgt["fut1"] > 0).astype(float); y1[np.isnan(tgt["fut1"])] = np.nan
        y4 = (tgt["fut4"] > 0).astype(float); y4[np.isnan(tgt["fut4"])] = np.nan
        valid = ~np.isnan(X).any(axis=1)
        per[coin] = {"n_bars": int(len(df)), "first_bar": str(df.index[0].date()), "last_bar": str(df.index[-1].date())}
        for horizon, y in [("next1", y1), ("next4", y4)]:
            m = ~np.isnan(y) & valid
            r = eval_dir(X[m], y[m], frac=0.6)
            per[coin][horizon] = r
            # second chronological split (70/30) for verification of flagged cells
            r2 = eval_dir(X[m], y[m], frac=0.7)
            per[coin][horizon+"_split70"] = {"n_test": r2.get("n_test"), "lr_auc": r2.get("lr_auc"),
                "xgb_auc": r2.get("xgb_auc"), "lr_hit": r2.get("lr_hit"), "xgb_hit": r2.get("xgb_hit"),
                "rule_mom_hit": r2.get("rule_mom_hit"), "rule_mr_hit": r2.get("rule_mr_hit"),
                "base_rate": r2.get("base_rate")}
        # pooled accumulation (valid rows only, y1)
        m = ~np.isnan(y1) & valid
        X_all.append(X[m]); y1_all.append(y1[m]); y4_all.append(y4[m])
        print(f"{tf_name} {coin}: n={len(df)} done", flush=True)
    results[f"direction_{tf_name}"] = per
    # pooled fit
    Xa = np.concatenate(X_all); y1a = np.concatenate(y1_all); y4a = np.concatenate(y4_all)
    pooled[tf_name] = {}
    for horizon, y in [("next1", y1a), ("next4", y4a)]:
        pooled[tf_name][horizon] = eval_dir(Xa, y, frac=0.6)
    print(f"POOLED {tf_name} done", flush=True)
results["direction_pooled"] = pooled
with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
    json.dump(results, f, indent=1, default=str)
print("PART 1 DONE", flush=True)

# ---------- PART 2: magnitude, all TFs ----------
mag = {}
for tf in ["15", "1h", "4h", "12h", "1d", "3d"]:
    per = {}; agg = {"xgb_pred": [], "xgb_true": [], "xgb_big": [], "fut": [], "vol_pred": [], "vol_true": []}
    for coin in COINS:
        if tf in ("12h","1d","3d"):
            df1h = load_tf(coin, "1h")
            if df1h is None: continue
            df = resample(df1h, tf)
        else:
            df = load_tf(coin, tf)
            if df is None: continue
        X, tgt, idx = make_features(df)
        valid = ~np.isnan(X).any(axis=1)
        entry = {"n_bars": int(len(df))}
        for horizon, fut in [("next1", tgt["fut1"]), ("next4", tgt["fut4"])]:
            m = ~np.isnan(fut) & valid
            r = eval_mag(X[m], fut[m], tgt["vol20"][m], frac=0.6)
            entry[horizon] = r
        per[coin] = entry
        print(f"mag {tf} {coin} done", flush=True)
    mag[tf] = per
    with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
        json.dump(results | {"magnitude": mag}, f, indent=1, default=str)
results["magnitude"] = mag
print("PART 2 DONE", flush=True)

# ---------- PART 3: heterogeneity (15m + 1h descriptives + best direction AUC) ----------
het = {}
for coin in COINS:
    entry = {}
    for tf in ["15", "1h"]:
        df = load_tf(coin, tf)
        if df is None: entry[tf] = {"error": "no data"}; continue
        X, tgt, idx = make_features(df)
        st = hetero_stats(df, X, tgt["lr"])
        valid = ~np.isnan(X).any(axis=1)
        y1 = (tgt["fut1"] > 0).astype(float); y1[np.isnan(tgt["fut1"])] = np.nan
        m = ~np.isnan(y1) & valid
        r = eval_dir(X[m], y1[m], frac=0.6)
        st["dir_next1"] = r
        entry[tf] = st
    het[coin] = entry
    print(f"het {coin} done", flush=True)
results["heterogeneity"] = het
with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
    json.dump(results, f, indent=1, default=str)
print("ALL DONE", flush=True)
