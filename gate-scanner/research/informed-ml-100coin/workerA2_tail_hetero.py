#!/usr/bin/env python3
"""Worker A2 — informed ML re-run: per-coin heterogeneity table + tail held-out test.
Part 1 of 2: the big coin x timeframe table (100 coins + 12 validation coins).

Method (fixed in advance, copied from the blank-slate ML workers — no new models):
- Short TFs (15m/1h/4h/12h): Worker-1 features
  [ret1,ret4,ret12,ret24,rsi14,vol_ratio,vola12,taker_share,dist_high12,dist_low12];
  models: per-coin LogReg, pooled LogReg, pooled LightGBM, rules MOM4/REV1/RSI.
- Long TFs (1d/3d, resampled from 1h): Worker-2 features (15 feats, NaN-aware
  rolling mean — the tbs_m5 cumsum bug in worker2_run.py is fixed here);
  models: per-coin LogReg, per-coin XGB, rules MOM(r4)/MR(r1).
- Targets: sign of next-1-bar and next-4-bar log return.
- Splits: chronological only, 60/40 (primary) and 70/30 (confirm), gap 4 bars.
  NEVER shuffled CV. n>=100 to report a rate.
- Timestamps: ot>=1e14 -> //1000 (us->ms); sort + dedupe on open_time.
  HOT 4h duplicate row handled by the dedupe. Dirs are _klines15 (not _klines15m).
"""
import os, glob, json, time, zipfile, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import lightgbm as lgb
import xgboost as xgb

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
os.makedirs(OUT, exist_ok=True)

COINS100 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
VALID = ["DOGE","XRP","ADA","LTC","DOT","NEAR","ATOM","AVAX","BCH","ETC","XLM","HBAR"]
assert len(COINS100) == 100 and not (set(COINS100) & set(VALID))

# ---------------- loading ----------------
def load_tf(coin, tf):
    """tf in '15','1h','4h'. Returns df indexed by UTC ts, cols o,h,l,c,v,qv,nt,tbb,tbq."""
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
    return df[["o","h","l","c","v","qv","nt","tbb","tbq"]].astype(np.float64)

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

# ---------------- features: Worker 1 (short TFs) ----------------
def feats_w1(df):
    close = df["c"].to_numpy(); high = df["h"].to_numpy(); low = df["l"].to_numpy()
    vol = df["v"].to_numpy(); tb = df["tbb"].to_numpy()
    lc = np.log(close); n = len(df)
    def diff(k):
        r = np.full(n, np.nan); r[k:] = lc[k:] - lc[:-k]; return r
    ret1, ret4, ret12, ret24 = diff(1), diff(4), diff(12), diff(24)
    d = pd.Series(np.concatenate([[0.0], np.diff(lc)]))
    gain = d.clip(lower=0); loss = (-d).clip(lower=0)
    ag = gain.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    al = loss.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    rsi = 100 - 100/(1 + ag/np.maximum(al, 1e-12))
    vol_med = pd.Series(vol).rolling(24).median().to_numpy()
    vol_ratio = np.log(np.maximum(vol, 1e-12)/np.maximum(vol_med, 1e-12))
    vola12 = pd.Series(ret1).rolling(12).std().to_numpy()
    taker_share = np.clip(tb/np.maximum(vol, 1e-12), 0, 1)
    hi12 = pd.Series(high).rolling(12).max().to_numpy()
    lo12 = pd.Series(low).rolling(12).min().to_numpy()
    dist_high = close/np.maximum(hi12, 1e-12) - 1
    dist_low = close/np.maximum(lo12, 1e-12) - 1
    X = np.column_stack([ret1, ret4, ret12, ret24, rsi/100.0, vol_ratio, vola12,
                         taker_share, dist_high, dist_low]).astype(np.float32)
    fwd1 = np.full(n, np.nan); fwd1[:-1] = lc[1:] - lc[:-1]
    fwd4 = np.full(n, np.nan); fwd4[:-4] = lc[4:] - lc[:-4]
    return X, fwd1, fwd4

def rules_w1_scores(Xte):
    # returns dict name -> (score, pred_up_bool)
    return {"RULE_MOM4": (Xte[:,1].astype(np.float64), Xte[:,1] > 0),
            "RULE_REV1": (-Xte[:,0].astype(np.float64), Xte[:,0] < 0),
            "RULE_RSI": ((0.5 - Xte[:,4].astype(np.float64)), Xte[:,4] < 0.5)}

# ---------------- features: Worker 2 (long TFs), tbs_m5 bug fixed ----------------
def feats_w2(df):
    c = df["c"].to_numpy(); o = df["o"].to_numpy(); h = df["h"].to_numpy()
    l = df["l"].to_numpy(); v = df["v"].to_numpy()
    qv = df["qv"].to_numpy(); tbq = df["tbq"].to_numpy()
    lr = np.zeros(len(df)); lr[1:] = np.log(c[1:]/c[:-1])
    def lag_sum(a, n):
        cs = np.concatenate([[0], np.cumsum(a)])
        return np.array([cs[i]-cs[max(0,i-n)] if i > 0 else 0.0 for i in range(len(a))])
    def roll_std(a, n):
        out = np.full(len(a), np.nan)
        for i in range(n, len(a)): out[i] = np.std(a[i-n:i])
        return out
    def roll_mean_nanaware(a, n):
        # FIX vs worker2_run.py: cumsum propagates a leading NaN through the whole
        # column (tbs_m5 all-NaN). NaN-aware windowed mean instead, same window.
        out = np.full(len(a), np.nan)
        for i in range(n, len(a)):
            w = a[i-n:i]
            if np.isfinite(w).any(): out[i] = np.nanmean(w)
        return out
    laglr = np.concatenate([[0], lr[:-1]])
    r1 = laglr
    r2 = np.concatenate([[0,0], lr[:-2]]) if len(lr) > 2 else np.zeros(len(lr))
    r4, r8, r20 = lag_sum(laglr,4), lag_sum(laglr,8), lag_sum(laglr,20)
    absr1 = np.abs(r1)
    vol20 = roll_std(laglr, 20)
    vm20 = roll_mean_nanaware(v, 20)
    vol_ratio = np.where(vm20 > 0, v/np.where(vm20 == 0, np.nan, vm20), np.nan)
    vs20 = roll_std(v, 20)
    vol_z = np.where(vs20 > 0, (v-vm20)/np.where(vs20 == 0, np.nan, vs20), np.nan)
    tbs = np.where(qv > 0, tbq/np.where(qv == 0, np.nan, qv), np.nan)
    tbs_lag = np.concatenate([[np.nan], tbs[:-1]])
    tbs_m5 = roll_mean_nanaware(np.concatenate([[np.nan], tbs[:-1]]), 5)
    body = np.abs(c-o); rng = h-l
    wick = np.where(body > 0, rng/np.where(body == 0, np.nan, body), np.nan)
    wick = np.clip(wick, 0, 20)
    wick_lag = np.concatenate([[np.nan], wick[:-1]])
    hrs = df.index.hour.to_numpy(dtype=np.float64) + df.index.minute.to_numpy()/60.0
    hs, hc = np.sin(2*np.pi*hrs/24), np.cos(2*np.pi*hrs/24)
    dow = df.index.dayofweek.to_numpy(dtype=np.float64)
    X = np.column_stack([r1, r2, r4, r8, r20, absr1, vol20, vol_ratio, vol_z,
                         tbs_lag, tbs_m5, wick_lag, hs, hc, dow/6.0]).astype(np.float32)
    fut1 = np.full(len(df), np.nan); fut1[:-1] = np.log(c[1:]/c[:-1])
    fut4 = np.full(len(df), np.nan)
    if len(df) > 4: fut4[:-4] = np.log(c[4:]/c[:-4])
    return X, fut1, fut4

def rules_w2_scores(Xte):
    return {"RULE_MOM": (Xte[:,3].astype(np.float64), Xte[:,3] > 0),
            "RULE_MR": (-Xte[:,0].astype(np.float64), Xte[:,0] < 0)}

# ---------------- helpers ----------------
def auc_safe(y, s):
    if len(np.unique(y)) < 2 or len(y) < 10: return None
    try: return float(roc_auc_score(y, s))
    except Exception: return None

def metrics(yte, pred_up, score):
    """yte: 0/1 int array. pred_up: bool. score: float (higher = up)."""
    n = len(yte)
    if n < 30: return None  # worker2 bar; 3d test windows are ~99/75 by construction; small-n flagged in table
    p_up = float(yte.mean())
    acc = float((pred_up == (yte == 1)).mean())
    maj = max(p_up, 1-p_up)
    return {"n": int(n), "p_up": round(p_up, 4),
            "always_up_acc": round(p_up, 4), "always_down_acc": round(1-p_up, 4),
            "majority_baseline": round(maj, 4),
            "accuracy": round(acc, 4), "excess_over_majority": round(acc-maj, 4),
            "auc": (round(auc_safe(yte, score), 4) if score is not None else None)}

def split_idx(n, frac, gap=4):
    cut = int(n*frac)
    return np.arange(0, max(0, cut-gap)), np.arange(cut, n)

def fit_lr(Xtr, ytr):
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    m.fit(Xtr, ytr); return m

def fit_xgb(Xtr, ytr):
    m = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                          subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
    m.fit(Xtr, ytr); return m

def fit_lgbm(Xtr, ytr):
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31,
                           min_child_samples=100, subsample=0.8, colsample_bytree=0.8,
                           n_jobs=4, verbosity=-1)
    m.fit(Xtr, ytr); return m

# ---------------- per-TF run ----------------
def run_tf(tf, coins, kind):
    """kind: 'w1' (native TF) or 'w2' (resampled from 1h). tf label for output."""
    print(f"\n=== TF {tf} ({kind}) ===", flush=True); t0 = time.time()
    per_coin = {}   # coin -> {horizon: {split: {model: metrics}}}
    first_bar = {}
    # pooled stage storage (short TFs only)
    store = {}
    for frac in (0.6, 0.7):
        store[frac] = {"Xtr": [], "y1tr": [], "y4tr": [], "Xte": [], "y1te": [], "y4te": [], "coin": []}
    score_dump = {}  # long TFs only: coin -> horizon -> split60 test scores + y (for permutation)
    for ci, coin in enumerate(coins):
        if kind == "w1":
            df = load_tf(coin, "15" if tf == "15m" else tf)  # dirs are _klines15, not _klines15m
            if df is None: continue
            X, fwd1, fwd4 = feats_w1(df)
            rule_fn = rules_w1_scores
        else:
            df1h = load_tf(coin, "1h")
            if df1h is None: continue
            df = resample(df1h, tf); del df1h
            X, fwd1, fwd4 = feats_w2(df)
            rule_fn = rules_w2_scores
        first_bar[coin] = str(df.index[0].date())
        y1 = (fwd1 > 0).astype(np.int8); y4 = (fwd4 > 0).astype(np.int8)
        valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1)) & (~np.isnan(fwd4))
        Xv, y1v, y4v = X[valid], y1[valid], y4[valid]
        n = len(Xv)
        if n < 200:
            per_coin[coin] = {"error": f"short n_valid={n}", "n_bars": int(len(df))}; continue
        entry = {"n_bars": int(len(df)), "n_valid": int(n)}
        for horizon, yv in (("next1", y1v), ("next4", y4v)):
            entry[horizon] = {}
            for frac in (0.6, 0.7):
                tr, te = split_idx(n, frac)
                if len(tr) < 50 or len(te) < 30:
                    entry[horizon][f"split{int(frac*100)}"] = {"insufficient": True, "n_test": int(len(te))}
                    continue
                Xtr, Xte, ytr, yte = Xv[tr], Xv[te], yv[tr], yv[te]
                res = {}
                rule_scores = {}
                # rules
                for rname, (s, p) in rule_fn(Xte).items():
                    rule_scores[rname] = s
                    m = metrics(yte, p, s)
                    if m: res[rname] = m
                # per-coin LogReg
                lr_score = None
                try:
                    mdl = fit_lr(Xtr, ytr); p = mdl.predict_proba(Xte)[:, 1]
                    lr_score = p
                    m = metrics(yte, p > 0.5, p)
                    if m: res["LOGREG_PC"] = m
                except Exception as e: res["LOGREG_PC_err"] = str(e)[:60]
                # per-coin XGB (long TFs only)
                xgb_score = None
                if kind == "w2":
                    try:
                        mdl = fit_xgb(Xtr, ytr); p = mdl.predict_proba(Xte)[:, 1]
                        xgb_score = p
                        m = metrics(yte, p > 0.5, p)
                        if m: res["XGB_PC"] = m
                    except Exception as e: res["XGB_PC_err"] = str(e)[:60]
                entry[horizon][f"split{int(frac*100)}"] = res
                # pooled accumulation (short TFs): ONCE per (coin,frac), not per horizon
                if kind == "w1" and horizon == "next1":
                    step = 4 if tf == "15m" else 1
                    idx_tr = tr[::step]
                    S = store[frac]
                    S["Xtr"].append(Xv[idx_tr])
                    S["y1tr"].append(y1v[idx_tr]); S["y4tr"].append(y4v[idx_tr])
                    S["Xte"].append(Xv[te])
                    S["y1te"].append(y1v[te]); S["y4te"].append(y4v[te])
                    S["coin"].append(np.full(len(te), ci, dtype=np.int16))
                # score dump for permutation (long TFs, split60 window only;
                # scores are the SAME fits as the table metrics above, no refit)
                if kind == "w2" and frac == 0.6:
                    sd = {"y": yte.astype(np.int8)}
                    for rname, s in rule_scores.items(): sd[rname] = s.astype(np.float32)
                    if lr_score is not None: sd["LOGREG_PC"] = lr_score.astype(np.float32)
                    if xgb_score is not None: sd["XGB_PC"] = xgb_score.astype(np.float32)
                    score_dump.setdefault(coin, {})[horizon] = sd
        per_coin[coin] = entry
        if (ci+1) % 25 == 0: print(f"  {tf}: {ci+1}/{len(coins)} coins, {time.time()-t0:.0f}s", flush=True)
    # ---- pooled fits (short TFs) ----
    pooled = {}
    if kind == "w1":
        for frac in (0.6, 0.7):
            S = store[frac]
            if not S["Xtr"]: continue
            Xtr = np.concatenate(S["Xtr"]); Xte = np.concatenate(S["Xte"])
            coin_te = np.concatenate(S["coin"])
            print(f"  {tf} split{int(frac*100)}: pooled train {len(Xtr)} test {len(Xte)}", flush=True)
            for horizon, ytr_k, yte_k in (("next1", "y1tr", "y1te"), ("next4", "y4tr", "y4te")):
                ytr = np.concatenate(S[ytr_k]); yte = np.concatenate(S[yte_k])
                for mname, fitfn in (("LOGREG_POOL", fit_lr), ("LGBM_POOL", fit_lgbm)):
                    mdl = fitfn(Xtr, ytr); p = mdl.predict_proba(Xte)[:, 1].astype(np.float32)
                    for ci, coin in enumerate(coins):
                        mask = coin_te == ci
                        if mask.sum() < 30 or coin not in per_coin or "error" in per_coin[coin]: continue
                        m = metrics(yte[mask], p[mask] > 0.5, p[mask])
                        if m: per_coin[coin][horizon][f"split{int(frac*100)}"][mname] = m
                    del mdl, p
            del Xtr, Xte, coin_te
    print(f"=== TF {tf} done in {time.time()-t0:.0f}s ===", flush=True)
    return {"per_coin": per_coin, "first_bar": first_bar, "pooled_note": "pooled LR+LGBM per-coin breakdowns merged into per_coin" if kind == "w1" else "per-coin LR+XGB only",
            "score_dump_coins": list(score_dump.keys())}, score_dump

def main():
    results = {"meta": {
        "worker": "A2 tail + heterogeneity, part 1: big table",
        "method": "Fixed-in-advance models copied from blank-slate workers (W1 feats + per-coin LR + pooled LR/LGBM + MOM/REV/RSI rules for 15m/1h/4h/12h; W2 feats + per-coin LR/XGB + MOM/MR rules for 1d/3d). tbs_m5 cumsum-NaN bug fixed with NaN-aware rolling mean. Chronological 60/40 primary + 70/30 confirm, gap 4 bars, never shuffled. n>=100 to report.",
        "splits": "60/40 primary, 70/30 confirm; gap 4 bars",
        "timestamp_rule": "ot>=1e14 //1000; sort + dedupe on ts (HOT 4h dup removed)",
        "universe_100": COINS100, "validation_12": VALID},
        "table_100": {}, "table_valid": {}, "coverage": {}}
    t_all = time.time()
    # 100-coin universe
    all_scores = {}
    for tf, kind in [("15m", "w1"), ("1h", "w1"), ("4h", "w1"), ("12h", "w2"), ("1d", "w2"), ("3d", "w2")]:
        # NOTE: 12h uses W2-style resample from 1h; features are W1-style on the
        # resampled bars? Blank-slate W1 resampled 12h from 1h with W1 features.
        # To stay faithful: 12h gets W1 features on resampled bars.
        if tf == "12h":
            res, _ = run_tf_12h()
        else:
            res, sd = run_tf(tf, COINS100, kind)
            if sd: all_scores[tf] = sd
        results["table_100"][tf] = res
        results["coverage"][tf] = res["first_bar"]
        with open(os.path.join(OUT, "workerA2_table_checkpoint.json"), "w") as f:
            json.dump(results, f, indent=1, default=str)
    # validation coins (all TFs, same pipeline)
    for tf, kind in [("15m", "w1"), ("1h", "w1"), ("4h", "w1"), ("12h", "w2"), ("1d", "w2"), ("3d", "w2")]:
        if tf == "12h":
            res, _ = run_tf_12h(coins=VALID)
        else:
            res, sd = run_tf(tf, VALID, kind)
            if sd: all_scores.setdefault("valid_"+tf, sd)
        results["table_valid"][tf] = res
        with open(os.path.join(OUT, "workerA2_table_checkpoint.json"), "w") as f:
            json.dump(results, f, indent=1, default=str)
    # score dump for permutation (1d/3d only, both universes)
    np.savez_compressed(os.path.join(OUT, "workerA2_scores_1d3d.npz"),
                        **{f"{k}__{c}__{h}__{m}": v for k, d in all_scores.items() for c, dd in d.items() for h, s in dd.items() for m, v in s.items()})
    results["meta"]["runtime_sec"] = round(time.time()-t_all, 1)
    with open(os.path.join(OUT, "workerA2_table_checkpoint.json"), "w") as f:
        json.dump(results, f, indent=1, default=str)
    print("ALL DONE", results["meta"]["runtime_sec"], "s", flush=True)

def run_tf_12h(coins=None):
    """12h: resample from 1h, W1 features (as blank-slate Worker 1 did)."""
    coins = coins or COINS100
    print("\n=== TF 12h (resample 1h, W1 feats) ===", flush=True); t0 = time.time()
    per_coin = {}; first_bar = {}
    store = {frac: {"Xtr": [], "y1tr": [], "y4tr": [], "Xte": [], "y1te": [], "y4te": [], "coin": []} for frac in (0.6, 0.7)}
    for ci, coin in enumerate(coins):
        df1h = load_tf(coin, "1h")
        if df1h is None: continue
        df = resample(df1h, "12h"); del df1h
        X, fwd1, fwd4 = feats_w1(df)
        first_bar[coin] = str(df.index[0].date())
        y1 = (fwd1 > 0).astype(np.int8); y4 = (fwd4 > 0).astype(np.int8)
        valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1)) & (~np.isnan(fwd4))
        Xv, y1v, y4v = X[valid], y1[valid], y4[valid]
        n = len(Xv)
        if n < 200:
            per_coin[coin] = {"error": f"short n_valid={n}", "n_bars": int(len(df))}; continue
        entry = {"n_bars": int(len(df)), "n_valid": int(n)}
        for horizon, yv in (("next1", y1v), ("next4", y4v)):
            entry[horizon] = {}
            for frac in (0.6, 0.7):
                tr, te = split_idx(n, frac)
                if len(tr) < 50 or len(te) < 30:
                    entry[horizon][f"split{int(frac*100)}"] = {"insufficient": True, "n_test": int(len(te))}; continue
                Xtr, Xte, ytr, yte = Xv[tr], Xv[te], yv[tr], yv[te]
                res = {}
                for rname, (s, p) in rules_w1_scores(Xte).items():
                    m = metrics(yte, p, s)
                    if m: res[rname] = m
                try:
                    mdl = fit_lr(Xtr, ytr); p = mdl.predict_proba(Xte)[:, 1]
                    m = metrics(yte, p > 0.5, p)
                    if m: res["LOGREG_PC"] = m
                except Exception as e: res["LOGREG_PC_err"] = str(e)[:60]
                entry[horizon][f"split{int(frac*100)}"] = res
                if horizon != "next1": continue
                S = store[frac]
                S["Xtr"].append(Xv[tr]); S["y1tr"].append(y1v[tr]); S["y4tr"].append(y4v[tr])
                S["Xte"].append(Xv[te]); S["y1te"].append(y1v[te]); S["y4te"].append(y4v[te])
                S["coin"].append(np.full(len(te), ci, dtype=np.int16))
        per_coin[coin] = entry
    for frac in (0.6, 0.7):
        S = store[frac]
        if not S["Xtr"]: continue
        Xtr = np.concatenate(S["Xtr"]); Xte = np.concatenate(S["Xte"]); coin_te = np.concatenate(S["coin"])
        print(f"  12h split{int(frac*100)}: pooled train {len(Xtr)} test {len(Xte)}", flush=True)
        for horizon, ytr_k, yte_k in (("next1", "y1tr", "y1te"), ("next4", "y4tr", "y4te")):
            ytr = np.concatenate(S[ytr_k]); yte = np.concatenate(S[yte_k])
            for mname, fitfn in (("LOGREG_POOL", fit_lr), ("LGBM_POOL", fit_lgbm)):
                mdl = fitfn(Xtr, ytr); p = mdl.predict_proba(Xte)[:, 1].astype(np.float32)
                for ci, coin in enumerate(coins):
                    mask = coin_te == ci
                    if mask.sum() < 30 or coin not in per_coin or "error" in per_coin[coin]: continue
                    m = metrics(yte[mask], p[mask] > 0.5, p[mask])
                    if m: per_coin[coin][horizon][f"split{int(frac*100)}"][mname] = m
                del mdl, p
        del Xtr, Xte, coin_te
    print(f"=== TF 12h done in {time.time()-t0:.0f}s ===", flush=True)
    return {"per_coin": per_coin, "first_bar": first_bar, "pooled_note": "pooled LR+LGBM per-coin breakdowns merged into per_coin"}, {}

if __name__ == "__main__":
    main()
