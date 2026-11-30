"""Worker 2 Part 3 rerun (fixed hetero_stats indexing). Loads existing JSON, adds heterogeneity."""
import os, glob, json, zipfile, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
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

def make_features(df):
    c = df["c"].to_numpy(dtype=np.float64); o = df["o"].to_numpy(dtype=np.float64)
    h = df["h"].to_numpy(dtype=np.float64); l = df["l"].to_numpy(dtype=np.float64)
    v = df["v"].to_numpy(dtype=np.float64); qv = df["qv"].to_numpy(dtype=np.float64)
    tbq = df["tbq"].to_numpy(dtype=np.float64)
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
        out = np.full(len(a), np.nan); cs = np.concatenate([[0], np.cumsum(a)])
        for i in range(n, len(a)): out[i] = (cs[i]-cs[i-n])/n
        return out
    prev = np.concatenate([[0], lr[:-1]])
    r1 = prev; r2 = np.concatenate([[0,0], lr[:-2]]) if len(lr)>2 else np.zeros(len(lr))
    r4 = lag_sum(prev,4); r8 = lag_sum(prev,8); r20 = lag_sum(prev,20)
    vol20 = roll_std(prev,20); vm20 = roll_mean(v,20)
    vol_ratio = np.where(vm20>0, v/np.where(vm20==0, np.nan, vm20), np.nan)
    vs20 = roll_std(v,20); vol_z = np.where(vs20>0, (v-vm20)/np.where(vs20==0, np.nan, vs20), np.nan)
    tbs = np.where(qv>0, tbq/np.where(qv==0, np.nan, qv), np.nan)
    tbs_lag = np.concatenate([[np.nan], tbs[:-1]]); tbs_m5 = roll_mean(np.concatenate([[np.nan], tbs[:-1]]),5)
    body = np.abs(c-o); rng = h-l
    wick = np.clip(np.where(body>0, rng/np.where(body==0, np.nan, body), np.nan), 0, 20)
    wick_lag = np.concatenate([[np.nan], wick[:-1]])
    hrs = df.index.hour.to_numpy(dtype=np.float64) + df.index.minute.to_numpy()/60.0
    hs, hc = np.sin(2*np.pi*hrs/24), np.cos(2*np.pi*hrs/24)
    dow = df.index.dayofweek.to_numpy(dtype=np.float64)
    X = np.column_stack([r1,r2,r4,r8,r20,np.abs(r1),vol20,vol_ratio,vol_z,tbs_lag,tbs_m5,wick_lag,hs,hc,dow/6.0]).astype(np.float32)
    fut1 = np.full(len(df), np.nan); fut1[:-1] = np.log(c[1:]/c[:-1])
    return X, {"fut1": fut1, "lr": lr}, df.index

def auc_safe(y, p):
    if len(np.unique(y)) < 2 or len(y) < 10: return None
    try: return float(roc_auc_score(y, p))
    except Exception: return None

def eval_dir(X, ydir, frac=0.6):
    n = len(ydir); cut = int(n*frac)
    tr = np.arange(0, cut-4); te = np.arange(cut, n)
    ok_tr = ~np.isnan(X[tr]).any(axis=1); ok_te = ~np.isnan(X[te]).any(axis=1)
    tr_i, te_i = tr[ok_tr], te[ok_te]
    if len(tr_i) < 100 or len(te_i) < 30:
        return {"n_train": int(len(tr_i)), "n_test": int(len(te_i)), "insufficient": True}
    Xtr, Xte = X[tr_i], X[te_i]; ytr, yte = ydir[tr_i], ydir[te_i]
    res = {"n_train": int(len(tr_i)), "n_test": int(len(te_i)),
           "base_rate": float(max(yte.mean(), 1-yte.mean())), "up_rate_test": float(yte.mean())}
    try:
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
        m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:,1]
        res["lr_auc"] = auc_safe(yte, p); res["lr_hit"] = float(((p>0.5)==yte).mean())
    except Exception as e: res["lr_err"] = str(e)[:80]
    try:
        m = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                              subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
        m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:,1]
        res["xgb_auc"] = auc_safe(yte, p); res["xgb_hit"] = float(((p>0.5)==yte).mean())
    except Exception as e: res["xgb_err"] = str(e)[:80]
    res["rule_mom_hit"] = float(((X[te_i,3]>0)==yte).mean())
    res["rule_mr_hit"] = float(((X[te_i,0]<0)==yte).mean())
    res["rule_mom_auc"] = auc_safe(yte, X[te_i,3]); res["rule_mr_auc"] = auc_safe(yte, -X[te_i,0])
    return res

def hetero_stats(df, lr):
    vol = float(np.std(lr[1:])) if len(lr)>2 else None
    ac1 = float(np.corrcoef(lr[1:-1], lr[2:])[0,1]) if len(lr)>10 else None
    med_qv = float(np.median(df["qv"].to_numpy(dtype=np.float64)))
    o = df["o"].to_numpy(dtype=np.float64); c = df["c"].to_numpy(dtype=np.float64)
    h = df["h"].to_numpy(dtype=np.float64); l = df["l"].to_numpy(dtype=np.float64)
    body = np.abs(c-o); rng = h-l
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(body>1e-12, rng/np.where(body==0, np.nan, body), np.nan)
    wbr = float(np.nanmedian(ratio))
    ext5 = float((np.abs(lr) > np.log(1.05)).mean()); ext2 = float((np.abs(lr) > np.log(1.02)).mean())
    v = df["v"].to_numpy(dtype=np.float64)
    thr = np.quantile(v, 0.95)
    spike = v[:-1] > thr            # length n-1, aligns with next-bar returns lr[1:]
    nxt_abs = np.abs(lr[1:])        # length n-1
    no_follow = float((nxt_abs[spike] < np.median(nxt_abs)).mean()) if spike.sum() > 20 else None
    return {"vol_per_bar": vol, "autocorr_lag1": ac1, "median_quote_vol": med_qv,
            "wick_body_median": wbr, "extreme_gt5pct": ext5, "extreme_gt2pct": ext2,
            "vol_spike_no_follow": no_follow, "first_bar": str(df.index[0].date()),
            "last_bar": str(df.index[-1].date()), "n_bars": int(len(df))}

with open(os.path.join(OUT, "worker2_longtf_magnitude.json")) as f:
    results = json.load(f)
het = results.get("heterogeneity", {}) or {}
for coin in COINS:
    if coin in het and het[coin].get("15") and "dir_next1" in het[coin].get("15", {}):
        print(f"het {coin} skipped (done)", flush=True); continue
    entry = {}
    for tf in ["15", "1h"]:
        df = load_tf(coin, tf)
        if df is None: entry[tf] = {"error": "no data"}; continue
        X, tgt, idx = make_features(df)
        st = hetero_stats(df, tgt["lr"])
        valid = ~np.isnan(X).any(axis=1)
        y1 = (tgt["fut1"] > 0).astype(float); y1[np.isnan(tgt["fut1"])] = np.nan
        m = ~np.isnan(y1) & valid
        st["dir_next1"] = eval_dir(X[m], y1[m], frac=0.6)
        entry[tf] = st
    het[coin] = entry
    print(f"het {coin} done", flush=True)
    with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
        json.dump(results | {"heterogeneity": het}, f, indent=1, default=str)
results["heterogeneity"] = het
with open(os.path.join(OUT, "worker2_longtf_magnitude.json"), "w") as f:
    json.dump(results, f, indent=1, default=str)
print("PART 3 DONE", flush=True)
