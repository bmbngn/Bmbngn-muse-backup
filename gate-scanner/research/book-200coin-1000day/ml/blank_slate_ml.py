#!/usr/bin/env python3
"""M-BLANK — blank-slate directional ML, 200 coins, 1000 days (2024-03-01..2026-11-27).
Fresh from raw Binance Vision klines ONLY. Did NOT read any prior ML/report .md/.json.
Loader/feature code adapted from blank-slate-ml-100coin/worker1_direction.py (code only).

Design
- Features (price/volume only, closed bars only): ret1/ret4/ret12/ret24 log returns,
  RSI14, log vol / rolling-24 median, rolling-12 return std, taker-buy share,
  distance to rolling-12 high/low. No funding, no external data.
- Targets: y1 = sign(next 1-bar log return); y24h = sign(next 24h log return)
  (H bars: 15m=96, 1h=24, 4h=6, 12h=2, 1d=1, 3d=1).
- Splits (chronological, per coin): A train first 60% / test last 40%;
  B train first 40% / test 40-70% (verification split).
  Purge + embargo: train ends (horizon + 48h) bars before test starts.
- Models: per-coin LogisticRegression (split A), pooled LogReg + pooled LightGBM
  (splits A+B), pooled XGBoost on 1h split A only, plus MOM/REV/RSI rules.
- Net of fees: direction trade held to horizon, gross = pos * fwd return, net = gross - 0.15%.
- DSR: daily 00:00 UTC grid from 1h split-A pooled models, +/-1 held 24h,
  equal weight, min 4 coins/day, net 0.15%/day. Bailey-Lopez de Prado DSR.
- AUC bar 0.53; bootstrap 95% CI on pooled split-A AUC (200 resamples, <=30k rows).
"""
import os, json, time, math, zipfile, glob, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import lightgbm as lgb
import xgboost as xgb

SEED = 42
DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/ml")
os.makedirs(OUT, exist_ok=True)
FEE = 0.0015
BAR_HOURS = {"15m": 0.25, "1h": 1.0, "4h": 4.0, "12h": 12.0, "1d": 24.0, "3d": 72.0}
H_BARS = {"15m": 96, "1h": 24, "4h": 6, "12h": 2, "1d": 1, "3d": 1}  # bars in 24h
FEATS = ["ret1", "ret4", "ret12", "ret24", "rsi14", "vol_ratio", "vola12",
         "taker_share", "dist_high12", "dist_low12"]

def load_universe():
    a = json.load(open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json")))
    b = json.load(open(os.path.expanduser(
        "~/workspace/gate-scanner/research/book-200coin-1000day/universe/universe-100new.json")))
    new = [x["symbol"] for x in b]
    assert len(a) == 100 and len(new) == 100 and not (set(a) & set(new))
    return a + new

UNIVERSE = load_universe()
COLS = ["open_time", "open", "high", "low", "close", "volume", "taker_buy_base"]

def load_coin_tf(coin, tf):
    suffix = "15" if tf == "15m" else tf
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    if not files:
        return None
    parts = []
    for f in files:
        try:
            with zipfile.ZipFile(f) as z:
                for name in z.namelist():
                    if name.endswith(".csv"):
                        parts.append(pd.read_csv(z.open(name), header=None, usecols=[0, 1, 2, 3, 4, 5, 9],
                                                 names=COLS))
        except Exception:
            continue
    if not parts:
        return None
    df = pd.concat(parts, ignore_index=True)
    ot = df["open_time"].to_numpy(dtype=np.int64)
    ot = np.where(ot >= 10**14, ot // 1000, ot)  # us -> ms (Jan 2025 onward)
    df["open_time"] = ot
    df = df.sort_values("open_time").drop_duplicates("open_time").reset_index(drop=True)
    ts = pd.to_datetime(df["open_time"].to_numpy(), unit="ms", utc=True)
    df = df[(ts >= pd.Timestamp("2024-03-01", tz="UTC")) &
            (ts < pd.Timestamp("2026-11-28", tz="UTC"))].reset_index(drop=True)
    df["ts"] = pd.to_datetime(df["open_time"].to_numpy(), unit="ms", utc=True)
    return df

def add_features(df):
    close = df["close"].to_numpy(np.float64)
    high = df["high"].to_numpy(np.float64)
    low = df["low"].to_numpy(np.float64)
    vol = df["volume"].to_numpy(np.float64)
    tb = df["taker_buy_base"].to_numpy(np.float64)
    lc = np.log(np.maximum(close, 1e-12))
    n = len(df)
    def diff(k):
        r = np.full(n, np.nan); r[k:] = lc[k:] - lc[:-k]; return r
    ret1, ret4, ret12, ret24 = diff(1), diff(4), diff(12), diff(24)
    d = pd.Series(np.concatenate([[0.0], np.diff(lc)]))
    gain = d.clip(lower=0); loss = (-d).clip(lower=0)
    ag = gain.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    al = loss.ewm(alpha=1/14, adjust=False).mean().to_numpy()
    rsi = 100 - 100/(1 + ag/np.maximum(al, 1e-12))
    vol_s = pd.Series(vol)
    vol_med = vol_s.rolling(24).median().to_numpy()
    vol_ratio = np.log(np.maximum(vol, 1e-12)/np.maximum(vol_med, 1e-12))
    vola12 = pd.Series(ret1).rolling(12).std().to_numpy()
    taker_share = np.clip(tb/np.maximum(vol, 1e-12), 0, 1)
    hi12 = pd.Series(high).rolling(12).max().to_numpy()
    lo12 = pd.Series(low).rolling(12).min().to_numpy()
    dist_high = close/np.maximum(hi12, 1e-12) - 1
    dist_low = close/np.maximum(lo12, 1e-12) - 1
    X = np.column_stack([ret1, ret4, ret12, ret24, rsi/100.0, vol_ratio, vola12,
                         taker_share, dist_high, dist_low]).astype(np.float32)
    return X, lc

def auc_or_none(y, s):
    if len(y) < 100 or len(np.unique(y)) < 2:
        return None
    try:
        return float(roc_auc_score(y, s))
    except Exception:
        return None

def auc_ci(y, s, n_boot=200, cap=30000, seed=SEED):
    """Bootstrap 95% CI for AUC on a capped subsample (deterministic seed)."""
    if len(y) < 200 or len(np.unique(y)) < 2:
        return None
    rng = np.random.default_rng(seed)
    if len(y) > cap:
        idx = rng.choice(len(y), size=cap, replace=False)
        y, s = y[idx], s[idx]
    aucs = []
    n = len(y)
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        try:
            aucs.append(roc_auc_score(y[idx], s[idx]))
        except Exception:
            pass
    if len(aucs) < 50:
        return None
    lo, hi = np.quantile(aucs, [0.025, 0.975])
    return [round(float(lo), 4), round(float(hi), 4)]

def net_stats(pos, fwd):
    gross = pos * fwd
    net = gross - FEE
    return {"n_trades": int(len(net)), "mean_net_pct": round(float(np.mean(net))*100, 4),
            "mean_gross_pct": round(float(np.mean(gross))*100, 4),
            "win_rate_net": round(float(np.mean(net > 0)), 4),
            "total_net_pct": round(float(np.sum(net))*100, 2)}

def fit_logreg(Xtr, ytr):
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    m.fit(Xtr, ytr); return m

def fit_lgbm(Xtr, ytr):
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31,
                           min_child_samples=100, subsample=0.8, colsample_bytree=0.8,
                           n_jobs=2, verbosity=-1, random_state=SEED)
    m.fit(Xtr, ytr); return m

def fit_xgb(Xtr, ytr):
    m = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                          subsample=0.8, colsample_bytree=0.8, n_jobs=2,
                          tree_method="hist", eval_metric="logloss", random_state=SEED)
    m.fit(Xtr, ytr); return m

def deflated_sharpe(sr, T, sk, ku, N):
    gamma = 0.5772156649
    var_sr = (1 - sk*sr + (ku-1)/4*sr*sr)/(T-1)
    sd_sr = math.sqrt(max(var_sr, 1e-12))
    if N <= 1:
        sr0 = 0.0
    else:
        z_N = norm.ppf(1-1/N); z_Ne = norm.ppf(1-1/(N*math.e))
        sr0 = sd_sr*((1-gamma)*z_N + gamma*z_Ne)
    dsr = float(norm.cdf((sr-sr0)/sd_sr))
    return {"SR_daily": round(float(sr), 4), "SR_annualised": round(float(sr*math.sqrt(365)), 3),
            "T_days": int(T), "skew": round(float(sk), 3), "kurtosis": round(float(ku), 3),
            "N_trials": int(N), "SR0_daily": round(float(sr0), 4),
            "DSR": round(dsr, 4), "P_false_positive": round(float(1-dsr), 4)}

RESULTS = {"meta": {}, "pooled": {}, "per_coin": {}, "dsr": {}, "above_bar": {},
           "first_bar": {}, "missing": [], "majors": {}}

def gap_bars(tf, horizon):
    emb = math.ceil(48.0 / BAR_HOURS[tf])
    return horizon + emb

def run_tf(tf):
    print(f"\n=== TF {tf} ===", flush=True)
    t0 = time.time()
    H = H_BARS[tf]
    RESULTS["pooled"][tf] = {}
    RESULTS["per_coin"][tf] = {}
    store = {sp: {"Xtr1": [], "y1tr": [], "XtrH": [], "yHtr": [], "Xte": [], "y1te": [], "yHte": [],
                  "coin": [], "fwdH": [], "ts_te": []}
             for sp in ("A", "B")}
    first_bar = {}
    step_tr = 4 if tf == "15m" else 1  # 15m train subsample: every 4th row (documented)
    for ci, coin in enumerate(UNIVERSE):
        df = load_coin_tf(coin, tf)
        if df is None or len(df) < 300:
            RESULTS["missing"].append((coin, tf, f"n={0 if df is None else len(df)}"))
            continue
        first_bar[coin] = str(df["ts"].iloc[0].date())
        X, lc = add_features(df)
        ts = df["ts"].to_numpy()
        n_all = len(df)
        fwd1 = np.full(n_all, np.nan); fwd1[:-1] = lc[1:] - lc[:-1]
        fwdH = np.full(n_all, np.nan); fwdH[:-H] = lc[H:] - lc[:-H]
        valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(fwd1)) & (~np.isnan(fwdH))
        Xv, y1v, yHv = X[valid], (fwd1[valid] > 0).astype(np.int8), (fwdH[valid] > 0).astype(np.int8)
        fwd1v, fwdHv, tsv = fwd1[valid], fwdH[valid], ts[valid]
        n = len(Xv)
        if n < 300:
            RESULTS["missing"].append((coin, tf, f"valid n={n}")); continue
        RESULTS["per_coin"][tf][coin] = {}
        # splits with purge+embargo (gap depends on target horizon)
        for tgt, yv, hz in (("y1", y1v, 1), ("y24h", yHv, H)):
            g = gap_bars(tf, hz)
            cutA, cutB_tr, cutB_te0, cutB_te1 = int(n*0.60), int(n*0.40), int(n*0.40), int(n*0.70)
            splits = {"A": (slice(0, max(0, cutA-g)), slice(cutA, n)),
                      "B": (slice(0, max(0, cutB_tr-g)), slice(cutB_te0, cutB_te1))}
            for sp, (sl_tr, sl_te) in splits.items():
                if sp == "A":
                    # per-coin LogReg, split A only
                    try:
                        m = fit_logreg(Xv[sl_tr], yv[sl_tr])
                        p = m.predict_proba(Xv[sl_te])[:, 1]
                        RESULTS["per_coin"][tf][coin].setdefault(tgt, {})["LOGREG_PC_A"] = {
                            "auc": auc_or_none(yv[sl_te], p),
                            "hit_rate": round(float(np.mean((p > 0.5).astype(np.int8) == yv[sl_te])), 4) if len(yv[sl_te]) >= 100 else None,
                            "base_rate": round(float(max(yv[sl_te].mean(), 1-yv[sl_te].mean())), 4),
                            "n": int(len(yv[sl_te]))}
                    except Exception as e:
                        print(f"  logreg-pc fail {coin} {tf} {tgt}: {e}", flush=True)
                # accumulate pooled store (Xtr is per-target: purge gap depends on horizon)
                S = store[sp]
                idx_tr = np.arange(sl_tr.start, sl_tr.stop, step_tr)
                if tgt == "y1":
                    S["Xtr1"].append(Xv[idx_tr])
                    S["y1tr"].append(yv[idx_tr]); S["y1te"].append(yv[sl_te])
                    S["Xte"].append(Xv[sl_te])
                    S["coin"].append(np.full(sl_te.stop-sl_te.start, ci, dtype=np.int16))
                    S["fwdH"].append(fwdHv[sl_te])
                    S["ts_te"].append(tsv[sl_te])
                else:
                    S["XtrH"].append(Xv[idx_tr])
                    S["yHtr"].append(yv[idx_tr]); S["yHte"].append(yv[sl_te])
        del df
        if (ci+1) % 50 == 0:
            print(f"  {tf}: {ci+1}/200 coins, {time.time()-t0:.0f}s", flush=True)
    RESULTS["first_bar"][tf] = first_bar
    # ---- pooled fits ----
    for sp in ("A", "B"):
        S = store[sp]
        if not S["Xtr1"]:
            continue
        Xte = np.concatenate(S["Xte"])
        coin_te = np.concatenate(S["coin"]); fwdH_te = np.concatenate(S["fwdH"])
        ts_te = np.concatenate(S["ts_te"])
        print(f"  {tf} split {sp}: pooled train {len(np.concatenate(S['Xtr1']))} test {len(Xte)}", flush=True)
        for tgt, xtr_k, ytr_k, yte_k in (("y1", "Xtr1", "y1tr", "y1te"), ("y24h", "XtrH", "yHtr", "yHte")):
            Xtr = np.concatenate(S[xtr_k])
            ytr = np.concatenate(S[ytr_k]); yte = np.concatenate(S[yte_k])
            RESULTS["pooled"][tf].setdefault(tgt, {})[sp] = {}
            models = [("LOGREG_POOL", fit_logreg), ("LGBM_POOL", fit_lgbm)]
            if tf == "1h" and sp == "A":
                models.append(("XGB_POOL", fit_xgb))
            for mname, fitfn in models:
                m = fitfn(Xtr, ytr)
                p = m.predict_proba(Xte)[:, 1].astype(np.float32)
                pred = (p > 0.5).astype(np.int8)
                d = {"auc": auc_or_none(yte, p),
                     "hit_rate": round(float(np.mean(pred == yte)), 4) if len(yte) >= 100 else None,
                     "base_rate": round(float(max(yte.mean(), 1-yte.mean())), 4),
                     "n": int(len(yte)),
                     "n_days_test": int((ts_te.max()-ts_te.min())/np.timedelta64(1, "D")) if len(ts_te) else None}
                if sp == "A":
                    d["auc_ci95"] = auc_ci(yte, p)
                    d["net"] = net_stats(np.where(pred == 1, 1.0, -1.0), fwdH_te.astype(np.float64))
                    # feature importance (LogReg coefs / LGBM gain)
                    try:
                        if mname == "LOGREG_POOL":
                            co = m.steps[-1][1].coef_[0]
                            order = np.argsort(-np.abs(co))
                            d["top_features"] = [(FEATS[i], round(float(co[i]), 4)) for i in order[:5]]
                        elif mname == "LGBM_POOL":
                            imp = m.booster_.feature_importance(importance_type="gain")
                            order = np.argsort(-imp)
                            d["top_features"] = [(FEATS[i], round(float(imp[i]), 1)) for i in order[:5]]
                    except Exception:
                        pass
                RESULTS["pooled"][tf][tgt][sp][mname] = d
                # per-coin breakdown of pooled models (split A only, to bound size)
                if sp == "A":
                    for ci2, coin in enumerate(UNIVERSE):
                        mask = coin_te == ci2
                        if mask.sum() < 100:
                            continue
                        RESULTS["per_coin"][tf].setdefault(coin, {}).setdefault(tgt, {})[f"{mname}_A"] = {
                            "auc": auc_or_none(yte[mask], p[mask]),
                            "hit_rate": round(float(np.mean(pred[mask] == yte[mask])), 4),
                            "base_rate": round(float(max(yte[mask].mean(), 1-yte[mask].mean())), 4),
                            "n": int(mask.sum())}
                # stash 1h split-A pooled predictions for DSR (midnight grid, y24h target)
                if tf == "1h" and sp == "A" and tgt == "y24h":
                    np.savez_compressed(os.path.join(OUT, f"dsr_1h_{mname}.npz"),
                                        p=p, coin=coin_te, ts=ts_te.astype("datetime64[ms]").astype(np.int64),
                                        fwdH=fwdH_te)
                del m, p, pred
            # rules (pooled, both splits; net on A)
            for rname, col, sgn in (("MOM4", 1, 1), ("REV1", 0, -1), ("RSI", 4, -1)):
                if rname == "RSI":
                    s = (0.5 - Xte[:, col].astype(np.float64))
                else:
                    s = sgn * Xte[:, col].astype(np.float64)
                pred = (s > 0).astype(np.int8)
                rd = {"auc": auc_or_none(yte, s),
                      "hit_rate": round(float(np.mean(pred == yte)), 4) if len(yte) >= 100 else None,
                      "base_rate": round(float(max(yte.mean(), 1-yte.mean())), 4),
                      "n": int(len(yte))}
                if sp == "A":
                    rd["net"] = net_stats(np.where(pred == 1, 1.0, -1.0), fwdH_te.astype(np.float64))
                RESULTS["pooled"][tf][tgt][sp][f"RULE_{rname}"] = rd
        del Xtr, Xte, coin_te, fwdH_te, ts_te
    print(f"=== TF {tf} done in {time.time()-t0:.0f}s ===", flush=True)
    with open(os.path.join(OUT, "blank-slate-ml.json"), "w") as f:
        json.dump(RESULTS, f)
    print("checkpoint saved", flush=True)

def dsr_from_npz(path, mname):
    z = np.load(path)
    p, coin, ts_ms, fwdH = z["p"], z["coin"], z["ts"], z["fwdH"]
    ts = pd.to_datetime(ts_ms, unit="ms", utc=True)
    df = pd.DataFrame({"coin": coin, "ts": ts, "p": p, "fwdH": fwdH})
    df = df[df["ts"].dt.hour == 0]  # 00:00 UTC bars only
    df["date"] = df["ts"].dt.date
    df["pos"] = np.where(df["p"] > 0.5, 1.0, -1.0)
    df["ret"] = df["pos"] * df["fwdH"]
    per_coin = {}
    for c, g in df.groupby("coin"):
        per_coin[int(c)] = g.drop_duplicates("date").set_index("date")["ret"]
    dates = sorted(set().union(*[set(s.index) for s in per_coin.values()]))
    rows = []
    for dt in dates:
        vals = [per_coin[c].get(dt, np.nan) for c in per_coin]
        vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
        if len(vals) >= 4:
            rows.append((dt, float(np.mean(vals)), len(vals)))
    port = pd.DataFrame(rows, columns=["date", "ret", "n_coins"]).set_index("date")
    out = {}
    for label, s in (("gross", port["ret"]), ("net_0.15pct", port["ret"] - FEE)):
        r = s.to_numpy(dtype=float)
        T = len(r)
        sr = float(r.mean()/r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        sk = float(skew(r)); ku = float(kurtosis(r, fisher=False))
        out[label] = {"T_days": T, "mean_daily_pct": round(float(r.mean()*100), 4),
                      "std_daily_pct": round(float(r.std(ddof=1)*100), 4),
                      "SR_daily": round(sr, 4), "SR_annualised": round(sr*math.sqrt(365), 3),
                      "total_return_pct": round(float((np.prod(1+r)-1)*100), 2),
                      "median_coins_per_day": int(port["n_coins"].median()),
                      "DSR_by_N": {str(N): deflated_sharpe(sr, T, sk, ku, N)
                                   for N in (1, 10, 50, 200, 1000)}}
    # BTC-only (coin index of BTC in UNIVERSE)
    btc_idx = UNIVERSE.index("BTC")
    if btc_idx in per_coin:
        r = per_coin[btc_idx].to_numpy(dtype=float) - FEE
        sr = float(r.mean()/r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        out["BTC_only_net"] = {"T_days": len(r), "SR_daily": round(sr, 4),
                               "SR_annualised": round(sr*math.sqrt(365), 3),
                               "DSR_by_N": {str(N): deflated_sharpe(sr, len(r), float(skew(r)),
                                            float(kurtosis(r, fisher=False)), N)
                                            for N in (1, 10, 50, 200, 1000)}}
    return out

def above_bar_counts():
    out = {}
    for tf in RESULTS["pooled"]:
        for tgt in ("y1", "y24h"):
            cells = []
            for coin in UNIVERSE:
                d = RESULTS["per_coin"].get(tf, {}).get(coin, {}).get(tgt, {}).get("LOGREG_PC_A")
                if d and d.get("auc") is not None and d.get("n", 0) >= 100:
                    cells.append((coin, d["auc"], d["n"], d["hit_rate"]))
            n53 = sum(1 for _, a, _, _ in cells if a > 0.53)
            n55 = sum(1 for _, a, _, _ in cells if a > 0.55)
            n60hit = sum(1 for _, _, _, h in cells if h is not None and h > 0.60)
            cells_sorted = sorted(cells, key=lambda x: -x[1])
            out[f"{tf}_{tgt}"] = {"n_cells": len(cells), "n_auc_gt_0.53": n53,
                                  "n_auc_gt_0.55": n55, "n_hit_gt_0.60": n60hit,
                                  "expected_gt_0.53_under_null_approx": round(len(cells)*0.5, 1),
                                  "top5": [{"coin": c, "auc": round(a, 4), "n": n, "hit": h}
                                           for c, a, n, h in cells_sorted[:5]],
                                  "bottom5": [{"coin": c, "auc": round(a, 4), "n": n, "hit": h}
                                              for c, a, n, h in cells_sorted[-5:]]}
    return out

def majors_table():
    out = {}
    for coin in ("BTC", "ETH", "BNB"):
        out[coin] = {}
        for tf in RESULTS["pooled"]:
            out[coin][tf] = {}
            for tgt in ("y1", "y24h"):
                d = RESULTS["per_coin"].get(tf, {}).get(coin, {}).get(tgt, {}).get("LOGREG_PC_A") or {}
                out[coin][tf][tgt] = {"auc": d.get("auc"), "hit": d.get("hit_rate"), "n": d.get("n")}
    return out

def main():
    t0 = time.time()
    RESULTS["meta"] = {
        "worker": "M-BLANK blank-slate ML, 200 coins, 2024-03-01..2026-11-27",
        "isolation": "Fresh from Binance Vision klines only. Did NOT read any prior ML/report .md/.json.",
        "features": FEATS,
        "targets": "y1 = sign(next 1-bar log return); y24h = sign(next 24h log return)",
        "models": ["LogisticRegression per-coin (A) + pooled (A,B)", "LightGBM pooled (A,B)",
                   "XGBoost pooled (1h A only)", "RULE_MOM4/REV1/RSI"],
        "splits": "A train first 60% / test last 40%; B train first 40% / test 40-70%. Chronological only.",
        "purge_embargo": "train ends (horizon + 48h) bars before test start; 15m train subsampled every 4th row",
        "fees": "0.15% round-trip per held position",
        "auc_bar": 0.53, "seed": SEED,
        "universe_n": len(UNIVERSE),
    }
    for tf in ("1h", "4h", "1d", "12h", "3d", "15m"):
        run_tf(tf)
    print("\n=== DSR (1h, split A, midnight grid, 24h hold) ===", flush=True)
    for mname in ("LOGREG_POOL", "LGBM_POOL"):
        path = os.path.join(OUT, f"dsr_1h_{mname}.npz")
        if os.path.exists(path):
            RESULTS["dsr"][mname] = dsr_from_npz(path, mname)
            print(mname, json.dumps(RESULTS["dsr"][mname]["net_0.15pct"]["DSR_by_N"]["50"]), flush=True)
    RESULTS["above_bar"] = above_bar_counts()
    RESULTS["majors"] = majors_table()
    RESULTS["meta"]["runtime_sec"] = round(time.time()-t0, 1)
    with open(os.path.join(OUT, "blank-slate-ml.json"), "w") as f:
        json.dump(RESULTS, f)
    print("ALL DONE", RESULTS["meta"]["runtime_sec"], "s", flush=True)

if __name__ == "__main__":
    main()
