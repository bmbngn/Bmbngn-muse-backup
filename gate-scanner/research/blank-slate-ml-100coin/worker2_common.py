"""Shared helpers for Blank-slate Worker 2 (vectorized features; NaN-safe)."""
import os, glob, zipfile, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import xgboost as xgb

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate-ml-100coin")
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]

def load_tf(coin, tf):
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    if not files: return None
    frames = []
    for f in files:
        try: z = zipfile.ZipFile(f)
        except Exception: continue
        for name in z.namelist():
            if not name.endswith(".csv"): continue
            try: frames.append(pd.read_csv(z.open(name), header=None, usecols=[0,1,2,3,4,5,6,7,8,9,10]))
            except Exception: continue
    if not frames: return None
    df = pd.concat(frames, ignore_index=True)
    df.columns = ["ot","o","h","l","c","v","ct","qv","nt","tbb","tbq"]
    ot = df["ot"].to_numpy(dtype=np.int64)
    ot = np.where(ot >= 10**14, ot//1000, ot)
    df["ts"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df.sort_values("ts").drop_duplicates("ts").set_index("ts")
    return df[["o","h","l","c","v","qv","nt","tbb","tbq"]].astype(np.float32)

def resample(df1h, kind):
    df = df1h.copy()
    if kind == "12h": key = df.index.floor("12h")
    elif kind == "1d": key = df.index.floor("D")
    elif kind == "3d":
        days = (df.index.normalize() - pd.Timestamp("2024-09-01", tz="UTC")).days
        key = pd.Timestamp("2024-09-01", tz="UTC") + pd.to_timedelta((days//3)*3, unit="D")
    else: raise ValueError(kind)
    g = df.groupby(key)
    return pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(),
                         "c": g["c"].last(), "v": g["v"].sum(), "qv": g["qv"].sum(),
                         "nt": g["nt"].sum(), "tbb": g["tbb"].sum(), "tbq": g["tbq"].sum()})

def make_features(df):
    idx = df.index
    c = df["c"].to_numpy(dtype=np.float64); o = df["o"].to_numpy(dtype=np.float64)
    h = df["h"].to_numpy(dtype=np.float64); l = df["l"].to_numpy(dtype=np.float64)
    v = df["v"].to_numpy(dtype=np.float64); qv = df["qv"].to_numpy(dtype=np.float64)
    tbq = df["tbq"].to_numpy(dtype=np.float64)
    logc = np.log(c)
    lr_s = pd.Series(np.concatenate([[np.nan], np.diff(logc)]), index=idx)
    prev = lr_s.shift(1)
    r1 = prev; r2 = lr_s.shift(2)
    r4 = prev.rolling(4).sum(); r8 = prev.rolling(8).sum(); r20 = prev.rolling(20).sum()
    vol20 = prev.rolling(20).std()
    v_s = pd.Series(v, index=idx)
    vm20 = v_s.rolling(20).mean(); vs20 = v_s.rolling(20).std()
    vol_ratio = v_s / vm20; vol_z = (v_s - vm20) / vs20
    tbs = pd.Series(np.where(qv > 0, tbq / np.where(qv == 0, np.nan, qv), np.nan), index=idx)
    tbs_lag = tbs.shift(1); tbs_m5 = tbs_lag.rolling(5).mean()
    body = np.abs(c - o); rng = h - l
    wick = pd.Series(np.where(body > 0, rng / np.where(body == 0, np.nan, body), np.nan), index=idx).clip(0, 20)
    wick_lag = wick.shift(1)
    hrs = idx.hour.to_numpy(dtype=np.float64) + idx.minute.to_numpy(dtype=np.float64)/60.0
    hs, hc = np.sin(2*np.pi*hrs/24), np.cos(2*np.pi*hrs/24)
    dow = idx.dayofweek.to_numpy(dtype=np.float64)/6.0
    cols = [r1, r2, r4, r8, r20, prev.abs(), vol20, vol_ratio, vol_z, tbs_lag, tbs_m5, wick_lag]
    X = np.column_stack([np.asarray(s, dtype=np.float64) for s in cols] + [hs, hc, dow]).astype(np.float32)
    cs = pd.Series(c, index=idx)
    fut1 = np.log(cs.shift(-1) / cs).to_numpy(dtype=np.float64)
    fut4 = np.log(cs.shift(-4) / cs).to_numpy(dtype=np.float64)
    return X, {"fut1": fut1, "fut4": fut4, "vol20": vol20.to_numpy(dtype=np.float64),
               "lr": lr_s.to_numpy(dtype=np.float64)}, idx

def auc_safe(y, p):
    if len(np.unique(y)) < 2 or len(y) < 10: return None
    try: return float(roc_auc_score(y, p))
    except Exception: return None

def _split(n, frac, gap=4):
    cut = int(n*frac)
    return np.arange(0, max(0, cut-gap)), np.arange(cut, n)

def eval_dir(X, ydir, frac=0.6):
    m = ~np.isnan(ydir) & ~np.isnan(X).any(axis=1)
    X, ydir = X[m], ydir[m]
    n = len(ydir)
    tr, te = _split(n, frac)
    if len(tr) < 100 or len(te) < 30:
        return {"n_train": int(len(tr)), "n_test": int(len(te)), "insufficient": True}
    Xtr, Xte = X[tr], X[te]; ytr, yte = ydir[tr], ydir[te]
    res = {"n_train": int(len(tr)), "n_test": int(len(te)),
           "base_rate": float(max(yte.mean(), 1-yte.mean())), "up_rate_test": float(yte.mean())}
    try:
        mod = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
        mod.fit(Xtr, ytr); p = mod.predict_proba(Xte)[:, 1]
        res["lr_auc"] = auc_safe(yte, p); res["lr_hit"] = float(((p > 0.5) == yte).mean())
    except Exception as e: res["lr_err"] = str(e)[:80]
    try:
        mod = xgb.XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05,
                                subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
        mod.fit(Xtr, ytr); p = mod.predict_proba(Xte)[:, 1]
        res["xgb_auc"] = auc_safe(yte, p); res["xgb_hit"] = float(((p > 0.5) == yte).mean())
    except Exception as e: res["xgb_err"] = str(e)[:80]
    res["rule_mom_hit"] = float(((X[te, 3] > 0) == yte).mean())
    res["rule_mr_hit"] = float(((X[te, 0] < 0) == yte).mean())
    res["rule_mom_auc"] = auc_safe(yte, X[te, 3])
    res["rule_mr_auc"] = auc_safe(yte, -X[te, 0])
    return res

def eval_mag(X, fut, vol20, frac=0.6):
    mag = np.abs(fut)
    m = ~np.isnan(mag) & ~np.isnan(X).any(axis=1)
    X, mag, fut, vol20 = X[m], mag[m], fut[m], vol20[m]
    n = len(mag)
    tr, te = _split(n, frac)
    if len(tr) < 100 or len(te) < 30:
        return {"n_train": int(len(tr)), "n_test": int(len(te)), "insufficient": True}
    Xtr, Xte = X[tr], X[te]; ytr, yte = mag[tr], mag[te]
    thr = float(np.quantile(ytr, 0.75)); big_te = (yte > thr).astype(int)
    res = {"n_train": int(len(tr)), "n_test": int(len(te)), "thr75_train": thr,
           "mean_abs_test": float(yte.mean()), "big_rate_test": float(big_te.mean())}
    def r2(yp):
        ss = float(np.sum((yte-yp)**2)); st = float(np.sum((yte-yte.mean())**2))
        return float(1-ss/st) if st > 0 else None
    try:
        mod = xgb.XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.05,
                               subsample=0.8, colsample_bytree=0.8, n_jobs=2)
        mod.fit(Xtr, ytr); yp = mod.predict(Xte)
        res["xgb_r2"] = r2(yp); res["xgb_big_auc"] = auc_safe(big_te, yp)
        q = np.quantile(yp, 0.75); sel = yp >= q
        res["xgb_predbig_rate"] = float(big_te[sel].mean()) if sel.sum() > 0 else None
        res["xgb_predbig_mean_abs"] = float(yte[sel].mean()) if sel.sum() > 0 else None
        res["xgb_predbig_n"] = int(sel.sum())
        fut_te = fut[te]
        res["p_up_given_predbig"] = float((fut_te[sel] > 0).mean()) if sel.sum() > 10 else None
        res["p_up_given_big"] = float((fut_te[big_te == 1] > 0).mean()) if (big_te == 1).sum() > 10 else None
        res["p_up_all_test"] = float((fut_te > 0).mean())
    except Exception as e: res["xgb_err"] = str(e)[:80]
    try:
        mod = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        mod.fit(Xtr, ytr); yp = mod.predict(Xte)
        res["ridge_r2"] = r2(yp); res["ridge_big_auc"] = auc_safe(big_te, yp)
    except Exception as e: res["ridge_err"] = str(e)[:80]
    v_te = vol20[te]
    ok = ~np.isnan(v_te)
    if ok.sum() > 30:
        res["vol_r2"] = r2(np.where(np.isnan(v_te), yte.mean(), v_te))
        res["vol_big_auc"] = auc_safe(big_te[ok], v_te[ok])
    return res

def hetero_stats(df, lr):
    vol = float(np.nanstd(lr[1:])) if len(lr) > 2 else None
    ac1 = float(np.corrcoef(lr[1:-1], lr[2:])[0, 1]) if len(lr) > 10 else None
    med_qv = float(np.median(df["qv"].to_numpy(dtype=np.float64)))
    o = df["o"].to_numpy(dtype=np.float64); c = df["c"].to_numpy(dtype=np.float64)
    h = df["h"].to_numpy(dtype=np.float64); l = df["l"].to_numpy(dtype=np.float64)
    body = np.abs(c-o); rng = h-l
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(body > 1e-12, rng / np.where(body == 0, np.nan, body), np.nan)
    wbr = float(np.nanmedian(ratio))
    ext5 = float((np.abs(lr) > np.log(1.05)).mean()); ext2 = float((np.abs(lr) > np.log(1.02)).mean())
    v = df["v"].to_numpy(dtype=np.float64)
    thr = np.quantile(v, 0.95)
    spike = v[:-1] > thr
    nxt_abs = np.abs(lr[1:])
    no_follow = float((nxt_abs[spike] < np.median(nxt_abs)).mean()) if spike.sum() > 20 else None
    return {"vol_per_bar": vol, "autocorr_lag1": ac1, "median_quote_vol": med_qv,
            "wick_body_median": wbr, "extreme_gt5pct": ext5, "extreme_gt2pct": ext2,
            "vol_spike_no_follow": no_follow, "first_bar": str(df.index[0].date()),
            "last_bar": str(df.index[-1].date()), "n_bars": int(len(df))}
