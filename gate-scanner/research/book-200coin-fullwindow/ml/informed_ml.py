#!/usr/bin/env python3
"""M-INFORMED full-window — informed ML on the 200 FULL-COVERAGE coins only
(2024-03-03..2026-11-27). Same 5 pre-stated hypotheses as the book's informed
worker, re-tested on full-window coins only; plus the book's follow-up
candidate 4h >=15% later legs (already a secondary H2 cell: 4h_drop15_w1).
Harness: chronological splits A/B, purge gap horizon+48h, AUC bar 0.53, n>=100,
fees 0.15%. Pattern picks PAT_IDS are the book's pre-chosen top-10 (NOT re-picked
on this data). ASTER removed from H3 spot-check list (not in this universe).
Pre-stated hypotheses (no fishing):
 H1 15m mean reversion at longer holds: REV1 / pooled LogReg / pooled LightGBM
     (y1 signal) evaluated at 1-bar, 4-bar, 96-bar (24h) holds, all trades and
     top-confidence-decile only, net of 0.15% round-trip. Splits A + B.
 H2 Crash bounce later-legs (A1 S1 rule: 4h single-bar drop <= -10%, >=1 prior
     signal any coin in prior 16h, hold 4 bars, 1% sizing, no cap): re-test on
     200 coins with calendar halves (<=2025-06-30 discovery / >=2025-07-01
     verification) + full window. Secondary cells: 4h >=15% w1, 1h >=15% w1,
     12h >=10% w1.
 H3 Per-coin heterogeneity + tick-grid artefact sensitivity: per-coin 15m y1
     LogReg split-B replication for blank-slate top coins; ex-artefact pooled
     AUC (artefact pre-defined: <1000 distinct closes OR >10% zero 15m returns).
 H4 Regimes from BTC only (thresholds from train portion): high/low BTC 30d vol
     (median split), BTC trending (|30d ret|>10%) vs ranging. 15m LGBM y1 AUC
     + net at 1/4/96-bar holds per regime, split A test (+B for AUC y1).
 H5 Pattern+ML: top-10 pattern flags by 15m up_1bar excess in
     patterns/results_15m.json (pre-picked below, n>=5000 except C05 n=5330)
     added to the 10 base features; pooled LogReg/LGBM y1 AUC split A+B vs base.
Harness: chronological splits only, purge gap = horizon+48h bars (192 bars at
15m = 48h), AUC bar 0.53, n>=100, fees 0.15%, DSR where a strategy is claimed.
Loader/features/fits reused from blank_slate_ml.py (same code, same seed 42).
Pattern flags reused from phase9 worker_15m.detect (PAT60) and
patterns/worker_pt1.detect40 (C01-C40) — closed bar i only, no lookahead.
"""
import os, sys, json, math, time, bisect, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/ml"))
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/phase9"))
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-1000day/patterns"))
import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis
from sklearn.metrics import roc_auc_score
from blank_slate_ml import (load_coin_tf, add_features, fit_logreg, fit_lgbm,
                            auc_or_none, deflated_sharpe, UNIVERSE, FEATS)
import worker_15m as W15
from worker_pt1 import detect40

SEED = 42
OUT = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/ml")
FEE = 0.0015
PAT_IDS = ["A05", "A04", "A20", "S02", "C27", "C31", "B18", "B08", "C05", "C22"]
PAT_NAMES = {"A05": "Black Marubozu", "A04": "White Marubozu", "A20": "Falling Window",
             "S02": "Bearish Belt Hold", "C27": "Two Black Gapping Candles",
             "C31": "Long Black Line", "B18": "Bullish Belt Hold",
             "B08": "Dragonfly Doji", "C05": "Three Stars in the South",
             "C22": "Downside Gap Three Methods"}
RES = {"worker": "M-INFORMED full-window", "date": "2026-11-28", "seed": SEED, "fee_roundtrip": FEE,
       "universe": "200 FULL-COVERAGE coins only (124 old + 76 new, 2024-03-03..2026-11-27)",
       "harness": "chronological splits A (train 60% / test last 40%) and B (train 40% / test 40-70%), purge gap horizon+48h bars, AUC bar 0.53, n>=100",
       "hypotheses": {}}
t0 = time.time()

def wilson(p, n, z=1.96):
    if n == 0: return [None, None]
    d = 1 + z*z/n; c = p + z*z/(2*n); m = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [round((c-m)/d, 4), round((c+m)/d, 4)]

def eval_hold(y, p, fwd, base_p=None):
    """AUC/hit/base/mean net per trade for a hold horizon. p may be None (rule)."""
    out = {"n": int(len(y))}
    if len(y) < 100 or len(np.unique(y)) < 2:
        out.update({"auc": None, "hit": None, "base": None, "mean_net_pct": None,
                    "mean_gross_pct": None, "win_rate_net": None})
        return out
    out["auc"] = auc_or_none(y, p) if p is not None else None
    if p is not None:
        pos = np.where(p > 0.5, 1.0, -1.0)
        out["hit"] = round(float(np.mean((p > 0.5).astype(np.int8) == y)), 4)
    else:
        pos = None
    out["base"] = round(float(max(np.mean(y == 1), np.mean(y == 0))), 4)
    if pos is not None and fwd is not None:
        gross = pos * fwd; net = gross - FEE
        out["mean_gross_pct"] = round(float(np.mean(gross))*100, 4)
        out["mean_net_pct"] = round(float(np.mean(net))*100, 4)
        out["win_rate_net"] = round(float(np.mean(net > 0)), 4)
    return out

def top_decile_eval(y, p, fwd):
    conf = np.abs(p - 0.5)
    thr = np.quantile(conf, 0.9)
    m = conf >= thr
    if m.sum() < 100: return {"n": 0, "conf_min": round(float(thr), 4)}
    pos = np.where(p[m] > 0.5, 1.0, -1.0)
    gross = pos * fwd[m]; net = gross - FEE
    return {"n": int(m.sum()), "conf_min": round(float(thr), 4),
            "hit": round(float(np.mean((p[m] > 0.5).astype(np.int8) == y[m])), 4),
            "base": round(float(max(np.mean(y[m] == 1), np.mean(y[m] == 0))), 4),
            "auc": auc_or_none(y[m], p[m]),
            "mean_gross_pct": round(float(np.mean(gross))*100, 4),
            "mean_net_pct": round(float(np.mean(net))*100, 4),
            "win_rate_net": round(float(np.mean(net > 0)), 4)}

# ================= STAGE 1: 15m pooled pass =================
print("STAGE 1: 15m load+features+patterns", flush=True)
GAP = 193  # 1-bar horizon + 48h embargo at 15m
store = {"trA_X": [], "trA_y": [], "teA_X": [], "teA_y": [], "teA_f1": [], "teA_f4": [],
         "teA_f96": [], "teA_ts": [], "teA_coin": [], "teA_pat": [],
         "trB_X": [], "trB_y": [], "teB_X": [], "teB_y": [], "teB_f1": [], "teB_f4": [],
         "teB_f96": [], "teB_ts": [], "teB_coin": [], "teB_pat": []}
per_coin_stats = {}
btc_closes = None; btc_ts = None
for ci, coin in enumerate(UNIVERSE):
    d = load_coin_tf(coin, "15m")
    if d is None or len(d) < 300:
        continue
    X, lc = add_features(d)
    close = d["close"].to_numpy(np.float64)
    ts_ms = d["open_time"].to_numpy(np.int64)
    n_all = len(d)
    # pattern flags (closed bar i only), valid idx>=24 with 20-bar contiguity
    O = d["open"].to_numpy(np.float64); H = d["high"].to_numpy(np.float64)
    L = d["low"].to_numpy(np.float64); Cc = close
    idx = np.arange(24, n_all)
    valid_pat = (ts_ms[idx] - ts_ms[idx-20] == 20*15*60*1000)
    idxv = idx[valid_pat]
    det = {}
    try:
        det.update(W15.detect(O, H, L, Cc, idxv))
    except Exception as e:
        print(f"  {coin} W15.detect failed: {e}", flush=True)
    try:
        det.update(detect40(O, H, L, Cc, idxv))
    except Exception as e:
        print(f"  {coin} detect40 failed: {e}", flush=True)
    pat = np.zeros((n_all, len(PAT_IDS)), dtype=np.float32)
    for j, pid in enumerate(PAT_IDS):
        if pid in det:
            pat[idxv[det[pid]], j] = 1.0
    # forwards
    def fwd(H):
        f = np.full(n_all, np.nan); f[:-H] = lc[H:] - lc[:-H]; return f
    f1, f4, f96 = fwd(1), fwd(4), fwd(96)
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(f1))
    Xv, patv = X[valid], pat[valid]
    y1v = (f1[valid] > 0).astype(np.int8)
    f1v, f4v, f96v = f1[valid], f4[valid], f96[valid]
    tsv = ts_ms[valid]
    n = len(Xv)
    # per-coin artefact stats on full series
    ret1_full = np.diff(lc)
    per_coin_stats[coin] = {
        "n_bars": int(n_all), "distinct_closes": int(len(np.unique(close))),
        "zero_ret_share_15m": round(float(np.mean(ret1_full == 0)), 4),
        "median_close": float(np.median(close)),
        "first_bar": str(pd.to_datetime(ts_ms[0], unit="ms", utc=True).date()),
        "last_bar": str(pd.to_datetime(ts_ms[-1], unit="ms", utc=True).date())}
    if coin == "BTC":
        btc_closes = close.copy(); btc_ts = ts_ms.copy()
    # splits
    cutA = int(n*0.6); cutB0 = int(n*0.4); cutB1 = int(n*0.7)
    trA = np.arange(0, max(0, cutA-GAP), 4)
    store["trA_X"].append(Xv[trA]); store["trA_y"].append(y1v[trA])
    sl = slice(cutA, None)
    for k, arr in (("teA_X", Xv[sl]), ("teA_y", y1v[sl]), ("teA_f1", f1v[sl]),
                   ("teA_f4", f4v[sl]), ("teA_f96", f96v[sl]), ("teA_ts", tsv[sl]),
                   ("teA_pat", patv[sl])):
        store[k].append(arr)
    store["teA_coin"].append(np.full(n-cutA, ci, dtype=np.int16))
    trB = np.arange(0, max(0, cutB0-GAP), 4)
    store["trB_X"].append(Xv[trB]); store["trB_y"].append(y1v[trB])
    slB = slice(cutB0, cutB1)
    for k, arr in (("teB_X", Xv[slB]), ("teB_y", y1v[slB]), ("teB_f1", f1v[slB]),
                   ("teB_f4", f4v[slB]), ("teB_f96", f96v[slB]), ("teB_ts", tsv[slB]),
                   ("teB_pat", patv[slB])):
        store[k].append(arr)
    store["teB_coin"].append(np.full(cutB1-cutB0, ci, dtype=np.int16))
    del d, X, pat
    if (ci+1) % 50 == 0:
        print(f"  loaded {ci+1}/200  {time.time()-t0:.0f}s", flush=True)
for k in store:
    store[k] = np.concatenate(store[k]) if store[k] else np.array([])
print(f"stage1 loaded: trainA {len(store['trA_y'])} testA {len(store['teA_y'])} "
      f"trainB {len(store['trB_y'])} testB {len(store['teB_y'])}  {time.time()-t0:.0f}s", flush=True)
# memory: teA_pat/teB_pat are never read after stage 1 (H5 recomputes patterns
# from scratch); drop them now (~0.5 GB) before the fits.
import gc as _gc
store.pop("teA_pat", None); store.pop("teB_pat", None)
_gc.collect()

# artefact coins (pre-defined broad rule)
artefact = [c for c, s in per_coin_stats.items()
            if s["distinct_closes"] < 1000 or s["zero_ret_share_15m"] > 0.10]
RES["h3_artefact"] = {"rule": "distinct_closes < 1000 OR zero_ret_share_15m > 0.10",
                      "n_artefact_coins": len(artefact), "coins": sorted(artefact)}
print("artefact coins:", artefact, flush=True)
# artefact definitions: broad (pre-stated) + strict (BTTC-style tick grid only)
strict_artefact = [c for c, s in per_coin_stats.items() if s["distinct_closes"] < 1000]
RES["h3_artefact"]["strict_rule"] = "distinct_closes < 1000 only"
RES["h3_artefact"]["n_strict_artefact_coins"] = len(strict_artefact)
RES["h3_artefact"]["strict_coins"] = sorted(strict_artefact)
print("strict artefact coins:", strict_artefact, flush=True)
RES["per_coin_stats_15m"] = per_coin_stats

def fit_eval(Xtr, ytr, Xte, yte, fwd_map, pat_tr=None, pat_te=None, tag=""):
    """Fit LogReg+LGBM on y1, evaluate holds 1/4/96 + top decile. Returns dict + preds."""
    out = {}
    preds = {}
    Xtr2 = np.hstack([Xtr, pat_tr]) if pat_tr is not None else Xtr
    Xte2 = np.hstack([Xte, pat_te]) if pat_te is not None else Xte
    for name, fn in (("LOGREG", fit_logreg), ("LGBM", fit_lgbm)):
        m = fn(Xtr2, ytr)
        p = m.predict_proba(Xte2)[:, 1].astype(np.float32)
        preds[name] = p
        d = {}
        for H, fwd in fwd_map.items():
            ok = ~np.isnan(fwd)
            yH = (fwd[ok] > 0).astype(np.int8)  # horizon-specific label (NOT y1)
            d[f"hold{H}"] = eval_hold(yH, p[ok], fwd[ok])
            d[f"hold{H}_topdecile"] = top_decile_eval(yH, p[ok], fwd[ok])
        out[name] = d
        print(f"  {tag} {name} AUC y1={d['hold1']['auc']} y4={d['hold4']['auc']} y96={d['hold96']['auc']}", flush=True)
        del m
    # REV1 rule: p_rule = 1 if ret1<0 (predict up), else 0; score = -ret1
    rule_p = (Xte[:, 0] < 0).astype(np.float32)  # ret1 is feat 0
    rule_s = -Xte[:, 0]
    d = {}
    for H, fwd in fwd_map.items():
        ok = ~np.isnan(fwd)
        yH = (fwd[ok] > 0).astype(np.int8)
        dd = eval_hold(yH, rule_p[ok], fwd[ok])
        dd["auc"] = auc_or_none(yH, rule_s[ok])
        d[f"hold{H}"] = dd
    out["RULE_REV1"] = d
    preds["REV1_score"] = rule_s
    print(f"  {tag} REV1 AUC y1={d['hold1']['auc']} y4={d['hold4']['auc']} y96={d['hold96']['auc']}", flush=True)
    return out, preds

fwdA = {"1": store["teA_f1"], "4": store["teA_f4"], "96": store["teA_f96"]}
fwdB = {"1": store["teB_f1"], "4": store["teB_f4"], "96": store["teB_f96"]}
print("H1/H5 split A fits", flush=True)
h1A, predA = fit_eval(store["trA_X"], store["trA_y"], store["teA_X"], store["teA_y"], fwdA, tag="A-base")
print("H1/H5 split B fits", flush=True)
h1B, predB = fit_eval(store["trB_X"], store["trB_y"], store["teB_X"], store["teB_y"], fwdB, tag="B-base")
RES["hypotheses"]["H1_longer_holds"] = {"split_A": h1A, "split_B": h1B}
# memory: store X arrays are never read after the base fits (H4's REV1 score
# already lives in predA["REV1_score"]); drop them (~0.7 GB) before H5.
for _k in ("trA_X", "teA_X", "trB_X", "teB_X"):
    store.pop(_k, None)
_gc.collect()
with open(os.path.join(OUT, "informed-ml.json"), "w") as _f:
    json.dump(RES, _f)
print("checkpoint saved (H1 done, store X freed)", flush=True)

print("H5 pattern+ML fits (second pass below)", flush=True)

# ---- H5 done properly: second light pass, 15m, patterns + base, subsampled train ----
print("H5 second pass (train patterns)", flush=True)
trA_Xp, trA_yp, teA_Xp = [], [], []
trB_Xp, trB_yp, teB_Xp = [], [], []
for ci, coin in enumerate(UNIVERSE):
    d = load_coin_tf(coin, "15m")
    if d is None or len(d) < 300: continue
    X, lc = add_features(d)
    close = d["close"].to_numpy(np.float64); ts_ms = d["open_time"].to_numpy(np.int64)
    n_all = len(d)
    O = d["open"].to_numpy(np.float64); H = d["high"].to_numpy(np.float64)
    L = d["low"].to_numpy(np.float64)
    idx = np.arange(24, n_all)
    valid_pat = (ts_ms[idx] - ts_ms[idx-20] == 20*15*60*1000)
    idxv = idx[valid_pat]
    det = {}
    try: det.update(W15.detect(O, H, L, close, idxv))
    except Exception: pass
    try: det.update(detect40(O, H, L, close, idxv))
    except Exception: pass
    pat = np.zeros((n_all, len(PAT_IDS)), dtype=np.float32)
    for j, pid in enumerate(PAT_IDS):
        if pid in det: pat[idxv[det[pid]], j] = 1.0
    f1 = np.full(n_all, np.nan); f1[:-1] = lc[1:] - lc[:-1]
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(f1))
    Xv, patv = X[valid], pat[valid]
    yv = (f1[valid] > 0).astype(np.int8)
    n = len(Xv)
    cutA = int(n*0.6); cutB0 = int(n*0.4); cutB1 = int(n*0.7)
    trA = np.arange(0, max(0, cutA-GAP), 4)
    trA_Xp.append(np.hstack([Xv[trA], patv[trA]])); trA_yp.append(yv[trA])
    teA_Xp.append(np.hstack([Xv[cutA:], patv[cutA:]]))
    trB = np.arange(0, max(0, cutB0-GAP), 4)
    trB_Xp.append(np.hstack([Xv[trB], patv[trB]])); trB_yp.append(yv[trB])
    teB_Xp.append(np.hstack([Xv[cutB0:cutB1], patv[cutB0:cutB1]]))
    del d, X, pat
    if (ci+1) % 100 == 0: print(f"  h5 pass {ci+1}/200 {time.time()-t0:.0f}s", flush=True)
XtrA_p = np.concatenate(trA_Xp); ytrA_p = np.concatenate(trA_yp); XteA_p = np.concatenate(teA_Xp)
XtrB_p = np.concatenate(trB_Xp); ytrB_p = np.concatenate(trB_yp); XteB_p = np.concatenate(teB_Xp)
h5 = {}
for tag, Xtr, ytr, Xte, yte, fwd in (("A", XtrA_p, ytrA_p, XteA_p, store["teA_y"], fwdA),
                                    ("B", XtrB_p, ytrB_p, XteB_p, store["teB_y"], fwdB)):
    h5[tag] = {}
    for name, fn in (("LOGREG", fit_logreg), ("LGBM", fit_lgbm)):
        m = fn(Xtr, ytr); p = m.predict_proba(Xte)[:, 1].astype(np.float32)
        d = {}
        for H, fw in fwd.items():
            ok = ~np.isnan(fw)
            yH = (fw[ok] > 0).astype(np.int8)
            d[f"hold{H}"] = eval_hold(yH, p[ok], fw[ok])
            d[f"hold{H}_topdecile"] = top_decile_eval(yH, p[ok], fw[ok])
        h5[tag][name] = d
        print(f"  H5 {tag} {name} AUC y1={d['hold1']['auc']} y4={d['hold4']['auc']} y96={d['hold96']['auc']}", flush=True)
        del m
    # single-pattern AUCs (test A only, y1): pattern flag as score, signed by class
    if tag == "A":
        sp = {}
        for j, pid in enumerate(PAT_IDS):
            s = XteA_p[:, 10+j]
            if s.sum() >= 100:
                sp[pid] = {"name": PAT_NAMES[pid], "n_fires": int(s.sum()),
                           "auc_up": auc_or_none(store["teA_y"], s),
                           "auc_down": auc_or_none(store["teA_y"], -s),
                           "hit_up_next1": round(float(np.mean(store["teA_y"][s > 0.5] == 1)), 4),
                           "base_up": round(float(np.mean(store["teA_y"] == 1)), 4)}
        h5["single_pattern_testA_y1"] = sp
RES["hypotheses"]["H5_pattern_plus_ML"] = {"patterns": PAT_IDS, "pattern_names": PAT_NAMES,
    "note": "flags computed on closed bar i only (same timing as base features); pattern picks pre-chosen by 15m up_1bar excess in patterns/results_15m.json",
    "results": h5,
    "base_comparison": {"split_A": h1A, "split_B": h1B}}

# ---- memory: free the H5 second-pass arrays + pattern columns (OOM kill guard) ----
# The first full run died (no traceback, process gone) during the H3 clean refit
# with stage-1 store + H5 pass arrays + refit arrays all resident. Free ~2 GB here.
import gc as _gc
for _n in ("XtrA_p", "ytrA_p", "XteA_p", "XtrB_p", "ytrB_p", "XteB_p",
           "trA_Xp", "trA_yp", "teA_Xp", "trB_Xp", "trB_yp", "teB_Xp"):
    if _n in dir():
        del globals()[_n]
for _k in ("teA_pat", "teB_pat"):
    store.pop(_k, None)
_gc.collect()
with open(os.path.join(OUT, "informed-ml.json"), "w") as _f:
    json.dump(RES, _f)
print("checkpoint saved (H1/H5 done, H5 arrays freed)", flush=True)

# ---- H3 ex-artefact pooled ----
print("H3 ex-artefact pooled", flush=True)
art_idx = {UNIVERSE.index(c) for c in artefact if c in UNIVERSE}
keepA = ~np.isin(store["teA_coin"], list(art_idx))
keepB = ~np.isin(store["teB_coin"], list(art_idx))
# train mask needs coin ids for train rows: rebuild quickly from per-coin counts is not
# stored; approximate by refitting on full train but evaluating ex-artefact test only,
# AND a clean refit using only non-artefact coins via a fresh subsample is too costly.
# Clean approach: train rows were appended per coin in order with every-4th sampling;
# instead refit ex-artefact using test-mask evaluation of the full-train model (leak-free
# for the test coins: artefact coins' train rows do not leak into non-artefact test rows
# except through shared model weights — that is the pooled model, reported as such).
h3 = {"note": "ex-artefact evaluation uses pooled models trained on all coins (shared weights) but scored only on non-artefact test rows; plus a clean refit below",
      "n_test_rows_ex_artefact_A": int(keepA.sum()), "n_test_rows_ex_artefact_B": int(keepB.sum())}
for name, p in (("LOGREG", predA["LOGREG"]), ("LGBM", predA["LGBM"])):
    h3[f"A_{name}_ex_artefact"] = eval_hold(store["teA_y"][keepA], p[keepA], store["teA_f1"][keepA])
for name, p in (("LOGREG", predB["LOGREG"]), ("LGBM", predB["LGBM"])):
    h3[f"B_{name}_ex_artefact"] = eval_hold(store["teB_y"][keepB], p[keepB], store["teB_f1"][keepB])
# clean refits: train only non-artefact coins — strict set (primary) and broad set
for excl_name, excl in (("strict", set(strict_artefact)), ("broad", set(artefact))):
    print(f"H3 clean refit (non-{excl_name}-artefact coins only)", flush=True)
    trX, trY, teX, teY, teF = [], [], [], [], []
    for ci, coin in enumerate(UNIVERSE):
        if coin in excl: continue
        d = load_coin_tf(coin, "15m")
        if d is None or len(d) < 300: continue
        X, lc = add_features(d)
        f1 = np.full(len(d), np.nan); f1[:-1] = lc[1:] - lc[:-1]
        valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(f1))
        Xv = X[valid]; yv = (f1[valid] > 0).astype(np.int8); f1v = f1[valid]
        n = len(Xv); cutA = int(n*0.6)
        tr = np.arange(0, max(0, cutA-GAP), 4)
        trX.append(Xv[tr]); trY.append(yv[tr]); teX.append(Xv[cutA:]); teY.append(yv[cutA:]); teF.append(f1v[cutA:])
        del d, X
    Xtr_c = np.concatenate(trX); ytr_c = np.concatenate(trY)
    Xte_c = np.concatenate(teX); yte_c = np.concatenate(teY); fte_c = np.concatenate(teF)
    for name, fn in (("LOGREG", fit_logreg), ("LGBM", fit_lgbm)):
        m = fn(Xtr_c, ytr_c); p = m.predict_proba(Xte_c)[:, 1].astype(np.float32)
        h3[f"A_{name}_clean_refit_ex_{excl_name}_artefact"] = eval_hold(yte_c, p, fte_c)
        print(f"  H3 clean {excl_name} {name} AUC={h3[f'A_{name}_clean_refit_ex_{excl_name}_artefact']['auc']} n_test={len(yte_c)}", flush=True)
        del m
    del Xtr_c, ytr_c, Xte_c, yte_c, fte_c
    _gc.collect()
RES["hypotheses"]["H3_heterogeneity_artefact"] = h3

# ---- H3 per-coin split-B replication (blank-slate top coins) ----
print("H3 per-coin split B", flush=True)
bs = json.load(open(os.path.join(OUT, "blank-slate-ml.json")))
pcA = bs.get("per_coin", {}).get("15m", {})
top = []
for coin, d in pcA.items():
    cell = (d.get("y1") or {}).get("LOGREG_PC_A") or {}
    if cell.get("auc") is not None and cell.get("n", 0) >= 100:
        top.append((coin, cell["auc"], cell.get("n"), cell.get("hit_rate")))
top.sort(key=lambda x: -x[1])
sel = [c for c, _, _, _ in top[:24]] + ["BTC", "ETH", "BNB", "GTC", "BTTC"]
sel = list(dict.fromkeys(sel))
RES["hypotheses"]["H3_heterogeneity_artefact"]["blank_slate_top24_splitA"] = [
    {"coin": c, "auc_A": a, "n_A": n, "hit_A": h} for c, a, n, h in top[:24]]
percoinB = {}
for coin in sel:
    d = load_coin_tf(coin, "15m")
    if d is None or len(d) < 300: continue
    X, lc = add_features(d)
    f1 = np.full(len(d), np.nan); f1[:-1] = lc[1:] - lc[:-1]
    valid = (~np.isnan(X).any(axis=1)) & (~np.isnan(f1))
    Xv = X[valid]; yv = (f1[valid] > 0).astype(np.int8)
    n = len(Xv); c0 = int(n*0.4); c1 = int(n*0.7)
    tr = np.arange(0, max(0, c0-GAP))
    if len(tr) < 500 or (c1-c0) < 100: continue
    m = fit_logreg(Xv[tr], yv[tr])
    p = m.predict_proba(Xv[c0:c1])[:, 1]
    yte = yv[c0:c1]
    percoinB[coin] = {"auc_B": auc_or_none(yte, p),
                      "hit_B": round(float(np.mean((p > 0.5).astype(np.int8) == yte)), 4),
                      "base_B": round(float(max(np.mean(yte == 1), np.mean(yte == 0))), 4),
                      "n_B": int(len(yte)),
                      "auc_A_blankslate": next((a for c, a, _, _ in top if c == coin), None)}
    del m, d, X
RES["hypotheses"]["H3_heterogeneity_artefact"]["per_coin_splitB_logreg_15m_y1"] = percoinB
print("per-coin B done", flush=True)
with open(os.path.join(OUT, "informed-ml.json"), "w") as _f:
    json.dump(RES, _f)
print("checkpoint saved (H3 done)", flush=True)

# ---- H4 regimes (BTC only, thresholds from train) ----
print("H4 regimes", flush=True)
if btc_closes is not None:
    blc = np.log(np.maximum(btc_closes, 1e-12))
    bret = np.concatenate([[0.0], np.diff(blc)])
    vol30 = pd.Series(bret).rolling(2880).std().to_numpy()  # 30d at 15m
    ret30 = np.full(len(blc), np.nan)
    ret30[2880:] = blc[2880:] - blc[:-2880]
    # thresholds from BTC bars before split-A test start (approx: first 60% of BTC series)
    cut_btc = int(len(blc)*0.6)
    vol_med = float(np.nanmedian(vol30[:cut_btc]))
    def regime_of(ts_arr):
        # align BTC vol/ret30 to arbitrary timestamps via searchsorted (BTC ts sorted)
        pos = np.searchsorted(btc_ts, ts_arr) - 1
        pos = np.clip(pos, 0, len(blc)-1)
        v = vol30[pos]; r = ret30[pos]
        return v, r
    h4 = {"vol_median_train": vol_med, "trend_threshold_abs30d_ret": 0.10,
          "note": "vol30 = 2880-bar rolling std of BTC 15m log returns; ret30 = BTC 30d log return; both use closes <= bar i only"}
    for split, yte, p, fwd1, fwd4, fwd96, ts_arr in (
            ("A", store["teA_y"], predA["LGBM"], store["teA_f1"], store["teA_f4"], store["teA_f96"], store["teA_ts"]),
            ("B", store["teB_y"], predB["LGBM"], store["teB_f1"], store["teB_f4"], store["teB_f96"], store["teB_ts"])):
        v, r = regime_of(ts_arr)
        regs = {"high_vol": v > vol_med, "low_vol": v <= vol_med,
                "trending": np.abs(r) > 0.10, "ranging": np.abs(r) <= 0.10,
                "trend_up": r > 0.10, "trend_down": r < -0.10}
        h4[split] = {}
        for rname, mask in regs.items():
            ok = mask & ~np.isnan(v)
            if ok.sum() < 100: continue
            d = {"n": int(ok.sum()),
                 "auc_y1": auc_or_none(yte[ok], p[ok]),
                 "hit_y1": round(float(np.mean((p[ok] > 0.5).astype(np.int8) == yte[ok])), 4),
                 "base_y1": round(float(max(np.mean(yte[ok] == 1), np.mean(yte[ok] == 0))), 4)}
            for H, fw in (("1", fwd1), ("4", fwd4), ("96", fwd96)):
                o2 = ok & ~np.isnan(fw)
                if o2.sum() >= 100:
                    pos = np.where(p[o2] > 0.5, 1.0, -1.0)
                    net = pos*fw[o2] - FEE
                    d[f"mean_net_pct_hold{H}"] = round(float(np.mean(net))*100, 4)
            h4[split][rname] = d
        # REV1 rule AUC per regime (split A only, cheap)
        if split == "A":
            rule_s = predA["REV1_score"]  # saved by fit_eval; store X freed after H1
            h4["A_REV1_by_regime"] = {}
            for rname, mask in regs.items():
                ok = mask & ~np.isnan(v)
                if ok.sum() >= 100:
                    h4["A_REV1_by_regime"][rname] = {"n": int(ok.sum()),
                        "auc_y1": auc_or_none(store["teA_y"][ok], rule_s[ok])}
    RES["hypotheses"]["H4_regimes"] = h4
print("H4 done", flush=True)
with open(os.path.join(OUT, "informed-ml.json"), "w") as _f:
    json.dump(RES, _f)
print("checkpoint saved (H4 done)", flush=True)

# ---- DSR for H1 24h-hold LGBM (midnight UTC grid, split A test) ----
print("DSR H1 24h hold", flush=True)
try:
    df = pd.DataFrame({"coin": store["teA_coin"], "ts": pd.to_datetime(store["teA_ts"], unit="ms", utc=True),
                       "p": predA["LGBM"], "fwdH": store["teA_f96"]})
    df = df[df["ts"].dt.hour == 0]
    df["date"] = df["ts"].dt.date
    df["pos"] = np.where(df["p"] > 0.5, 1.0, -1.0)
    df["ret"] = df["pos"]*df["fwdH"]
    per = {}
    for c, g in df.groupby("coin"):
        per[int(c)] = g.drop_duplicates("date").set_index("date")["ret"]
    dates = sorted(set().union(*[set(s.index) for s in per.values()]))
    rows = []
    for dt in dates:
        vals = [per[c].get(dt, np.nan) for c in per]
        vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
        if len(vals) >= 4: rows.append((dt, float(np.mean(vals)), len(vals)))
    port = pd.DataFrame(rows, columns=["date", "ret", "n_coins"]).set_index("date")
    dsr = {}
    for label, s in (("gross", port["ret"]), ("net_0.15pct", port["ret"]-FEE)):
        r = s.to_numpy(dtype=float); T = len(r)
        sr = float(r.mean()/r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        sk = float(skew(r)); ku = float(kurtosis(r, fisher=False))
        dsr[label] = {"T_days": T, "mean_daily_pct": round(float(r.mean()*100), 4),
                      "SR_daily": round(sr, 4), "SR_annualised": round(sr*math.sqrt(365), 3),
                      "total_return_pct": round(float((np.prod(1+r)-1)*100), 2),
                      "median_coins_per_day": int(port["n_coins"].median()),
                      "DSR_by_N": {str(N): deflated_sharpe(sr, T, sk, ku, N) for N in (1, 10, 50, 200, 1000)}}
    RES["hypotheses"]["H1_longer_holds"]["DSR_24h_hold_LGBM_splitA"] = dsr
    print("DSR:", dsr["net_0.15pct"], flush=True)
except Exception as e:
    RES["hypotheses"]["H1_longer_holds"]["DSR_24h_hold_LGBM_splitA"] = {"error": str(e)}
    print("DSR failed:", e, flush=True)

# free stage-1 arrays before crash pass
del store, predA, predB
import gc; gc.collect()

# ================= STAGE 2: crash bounce (H2) =================
print("STAGE 2: crash bounce", flush=True)
CUT_MS = int(pd.Timestamp("2025-07-01", tz="UTC").timestamp()*1000)
WINDOW16H = 16*3600*1000

def load_close_series(coin, tf):
    d = load_coin_tf(coin, tf)
    if d is None or len(d) < 100: return None
    return (d["open_time"].to_numpy(np.int64), d["close"].to_numpy(np.float64),
            d["low"].to_numpy(np.float64))

def crash_events(tf, thr, w=1):
    """Return list of (ts_ms, coin, drop, fwd4_logret_or_None, fwd4_simple) for single-bar
    (w=1) drops <= -thr. fwd4 = close[t+4]/close[t]-1 (simple), log for AUC-style."""
    per_coin = {}
    all_sig = []  # (ts, coin)
    for coin in UNIVERSE:
        s = load_close_series(coin, tf)
        if s is None: continue
        ts, cl, lo = s
        lc = np.log(np.maximum(cl, 1e-12))
        drop = np.full(len(cl), np.nan); drop[w:] = cl[w:]/cl[:-w] - 1
        idx = np.where(drop <= -thr)[0]
        evs = []
        for i in idx:
            f4 = float(cl[i+4]/cl[i]-1) if i+4 < len(cl) else None
            f1 = float(cl[i+1]/cl[i]-1) if i+1 < len(cl) else None
            evs.append((int(ts[i]), coin, float(drop[i]), f4, f1))
            all_sig.append((int(ts[i]), coin))
        per_coin[coin] = evs
    all_sig.sort()
    times = [t for t, _ in all_sig]
    out = []
    for coin, evs in per_coin.items():
        for (t, c, dr, f4, f1) in evs:
            lo_i = bisect.bisect_left(times, t - WINDOW16H)
            hi_i = bisect.bisect_left(times, t)
            n_prior = hi_i - lo_i
            out.append({"ts": t, "coin": c, "drop": dr, "fwd4": f4, "fwd1": f1,
                        "n_prior_16h": int(n_prior),
                        "later": bool(n_prior >= 1),
                        "bucket": "0_prior" if n_prior == 0 else ("1-5_prior" if n_prior <= 5 else "6+_prior")})
    return out

def bucket_stats(evs, label):
    res = {}
    for name, filt in (("all", lambda e: True),
                       ("0_prior_first_legs", lambda e: e["bucket"] == "0_prior"),
                       ("1-5_prior", lambda e: e["bucket"] == "1-5_prior"),
                       ("6+_prior", lambda e: e["bucket"] == "6+_prior"),
                       ("later_ge1_prior", lambda e: e["later"])):
        sub = [e for e in evs if filt(e) and e["fwd4"] is not None]
        n = len(sub)
        if n == 0:
            res[name] = {"n": 0}; continue
        r4 = np.array([e["fwd4"] for e in sub]); net = r4 - FEE
        p_up = float(np.mean(r4 > 0))
        res[name] = {"n": n, "p_up_next4": round(p_up, 4),
                     "ci95_p_up": wilson(p_up, n),
                     "mean_fwd4_pct": round(float(np.mean(r4))*100, 4),
                     "mean_net_pct": round(float(np.mean(net))*100, 4),
                     "win_rate_net": round(float(np.mean(net > 0)), 4),
                     "median_drop_pct": round(float(np.median([e["drop"] for e in sub]))*100, 2)}
    return {label: res}

def trade_sim(evs, size=0.01, start_cash=10.0):
    """Chronological 1%-per-trade sim, later-legs only, hold 4 bars, no cap.
    Needs closes to exit: re-derive exits from stored fwd4 (exit price ratio known).
    Equity path approximated event-by-event: entry notional = size * equity at entry;
    exit proceeds = notional * (1+fwd4) * (1-FEE) approx (fee on round trip)."""
    evs = sorted([e for e in evs if e["later"] and e["fwd4"] is not None], key=lambda e: e["ts"])
    cash = start_cash; open_pos = []  # (exit_ts, proceeds_factor, notional)
    # process in time order; exits happen at signal_time + 4 bars — we don't know bar
    # duration per event here, so settle positions whose exit index passed: use fwd4
    # directly at entry by scheduling exit after 4 bars of that coin's TF — approximate
    # by settling all open positions before processing events >24h later is wrong.
    # Simpler exact-enough accounting: positions are independent, no shared cap, so
    # final capital = start * prod over trades of (1 + size * net_r) is NOT exact with
    # concurrent positions (equity at entry varies). Use sequential compounding in
    # time order with positions settled at their exit time approximated by ts + 4*bar_ms.
    return None  # replaced by proper sim below using closes

h2 = {"rule": "4h single-bar drop <= -10% (close[t]/close[t-1]-1), later = >=1 prior signal (any coin) in prior 16h, hold 4 bars, fee 0.15%",
      "note": "Priors count distinct signal timestamps strictly earlier within 16h (A1 definition). Calendar split: discovery <=2025-06-30, verification >=2025-07-01."}
for tf, thr, tag in (("4h", 0.10, "4h_drop10_w1"), ("4h", 0.15, "4h_drop15_w1"),
                     ("1h", 0.15, "1h_drop15_w1"), ("12h", 0.10, "12h_drop10_w1")):
    evs = crash_events(tf, thr, w=1)
    print(f"  {tag}: {len(evs)} events", flush=True)
    disc = [e for e in evs if e["ts"] < CUT_MS]
    ver = [e for e in evs if e["ts"] >= CUT_MS]
    cell = {}
    cell.update(bucket_stats(evs, "full_window"))
    cell.update(bucket_stats(disc, "discovery_to_2025-06-30"))
    cell.update(bucket_stats(ver, "verification_from_2025-07-01"))
    h2[tag] = cell
    # trade sim for the primary cell only (4h drop10, later-only, 1%)
    if tag == "4h_drop10_w1":
        # proper sim with closes: reload 4h closes into dict for exit prices
        closes = {}
        for coin in UNIVERSE:
            s = load_close_series(coin, "4h")
            if s is not None:
                closes[coin] = {int(t): float(c) for t, c in zip(s[0], s[1])}
        bar_ms = {"4h": 4*3600*1000}[tf]
        for window_name, evs_w in (("full", evs), ("discovery", disc), ("verification", ver)):
            evs_s = sorted([e for e in evs_w if e["later"] and e["fwd4"] is not None], key=lambda e: e["ts"])
            cash = 10.0; held = {}  # coin -> (units, exit_ts, entry_notional)
            trades = 0; wins = 0; rets = []
            # walk events in time order, settling positions whose exit time passed
            def settle(now_ts, cash, held):
                done = [c for c, (_, xt, _) in held.items() if xt <= now_ts]
                for c in done:
                    units, xt, notional = held.pop(c)
                    px = closes[c].get(xt)
                    if px is None: continue
                    cash += units*px
                return cash
            for e in evs_s:
                cash = settle(e["ts"], cash, held)
                if e["coin"] in held: continue
                # equity = cash + marked held positions
                eq = cash + sum(u*closes[c].get(e["ts"], 0.0) for c, (u, xt, _) in held.items())
                notional = 0.01*eq  # 1% sizing
                entry_px = closes[e["coin"]].get(e["ts"])
                if entry_px is None or entry_px <= 0: continue
                units = notional/entry_px
                cash -= notional*(1+FEE)  # pay fee on entry leg (0.15% round trip approx: half here)
                # NOTE: fee charged once at entry in this sim (0.15% round-trip total);
                # exit proceeds unadjusted. Equivalent to net = fwd4 - 0.15% per trade.
                exit_ts = e["ts"] + 4*bar_ms
                held[e["coin"]] = (units, exit_ts, notional)
                trades += 1
            cash = settle(10**18, cash, held)
            # final equity: cash + remaining held marked at last close (should be none after settle-all)
            final_eq = cash
            # recompute trade-level stats from fwd4
            rr = np.array([e["fwd4"] for e in evs_s]) - FEE
            h2["trade_sim_later_only_1pct_no_cap"] = h2.get("trade_sim_later_only_1pct_no_cap", {})
            h2["trade_sim_later_only_1pct_no_cap"][window_name] = {
                "final_capital_from_10": round(float(final_eq), 4),
                "trades": int(trades), "n_signals": len(evs_s),
                "win_rate_net": round(float(np.mean(rr > 0)), 4) if len(rr) else None,
                "mean_net_pct_per_trade": round(float(np.mean(rr))*100, 4) if len(rr) else None}
            print(f"  sim {window_name}: final ${final_eq:.4f} trades={trades}", flush=True)
RES["hypotheses"]["H2_crash_bounce_later_legs"] = h2

# ---- verdicts ----
def verdict(aucA, aucB, netA):
    if aucA is not None and aucB is not None and aucA > 0.53 and aucB > 0.53 and netA is not None and netA > 0:
        return "SURVIVED"
    return "FAILED"
h1 = RES["hypotheses"]["H1_longer_holds"]
RES["verdicts"] = {
    "H1_15m_reversion_longer_holds": {
        "LGBM_hold4_topdecile": verdict(h1["split_A"]["LGBM"]["hold4_topdecile"].get("auc"), h1["split_B"]["LGBM"]["hold4_topdecile"].get("auc"), h1["split_A"]["LGBM"]["hold4_topdecile"].get("mean_net_pct")),
        "LGBM_hold96_all": verdict(h1["split_A"]["LGBM"]["hold96"].get("auc"), h1["split_B"]["LGBM"]["hold96"].get("auc"), h1["split_A"]["LGBM"]["hold96"].get("mean_net_pct")),
        "LGBM_hold96_topdecile": verdict(h1["split_A"]["LGBM"]["hold96_topdecile"].get("auc"), h1["split_B"]["LGBM"]["hold96_topdecile"].get("auc"), h1["split_A"]["LGBM"]["hold96_topdecile"].get("mean_net_pct")),
        "REV1_hold4": verdict(h1["split_A"]["RULE_REV1"]["hold4"].get("auc"), h1["split_B"]["RULE_REV1"]["hold4"].get("auc"), h1["split_A"]["RULE_REV1"]["hold4"].get("mean_net_pct")),
        "REV1_hold96": verdict(h1["split_A"]["RULE_REV1"]["hold96"].get("auc"), h1["split_B"]["RULE_REV1"]["hold96"].get("auc"), h1["split_A"]["RULE_REV1"]["hold96"].get("mean_net_pct")),
        "rule": "SURVIVED requires AUC>0.53 on BOTH splits AND mean net/trade > 0"},
    "H2_crash_bounce_later_legs": "see H2 tables: later-legs mean net + P(up) in verification window vs discovery; SURVIVED only if verification mean net > 0 with n>=100 and P(up) above base",
    "H3_artefact": "see clean-refit ex-artefact AUCs and per-coin split-B replication",
    "H4_regimes": "see per-regime AUCs: SURVIVED only if some regime clears 0.53 on both splits with net>0",
    "H5_pattern_plus_ML": "see H5 vs base AUCs: SURVIVED only if pattern model clears 0.53 on both splits AND beats base by >0.01 AUC with net>0",
}
RES["runtime_seconds"] = round(time.time()-t0, 1)
with open(os.path.join(OUT, "informed-ml.json"), "w") as f:
    json.dump(RES, f, indent=1)
print(f"INFORMED DONE {time.time()-t0:.0f}s", flush=True)
