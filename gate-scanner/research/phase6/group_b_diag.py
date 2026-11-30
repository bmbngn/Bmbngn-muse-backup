#!/usr/bin/env python3
"""Diagnostic: (A) rerun the S1 loop on the Phase 2 DAILY grid using the
group_b.py code path — must reproduce Phase 2's 42 signals if the code is
faithful; (B) rerun on the 3-slot grid with per-month counters (acc, ml_ok,
conf>=68 count, survivors of each gate) to explain the 11-signal result.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
from bakeoff import *  # noqa
import gate_scan as gmod

HERE = os.path.dirname(os.path.abspath(__file__))
UTC = timezone.utc
FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo", "ret5",
           "ret1", "vol_ratio", "atr_ratio"]
LAST_SLOT = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import lightgbm as lgb

def make_models():
    return [("xgb", lambda: xgb.XGBClassifier(n_estimators=120, max_depth=3,
        learning_rate=0.08, subsample=0.9, eval_metric="logloss", n_jobs=2)),
            ("lgb", lambda: lgb.LGBMClassifier(n_estimators=120, max_depth=3,
        learning_rate=0.08, subsample=0.9, verbose=-1, n_jobs=2)),
            ("logreg", lambda: make_pipeline(StandardScaler(),
        LogisticRegression(max_iter=500, C=0.5)))]

def ens_fit_predict(models, Xtr, ytr, Xte):
    ps, fitted = [], []
    for _n, make in models:
        m = make(); m.fit(Xtr, ytr); fitted.append(m)
        ps.append(m.predict_proba(Xte)[:, 1])
    return np.mean(ps, axis=0), fitted

def ens_predict(fitted, Xte):
    return np.mean([m.predict_proba(Xte)[:, 1] for m in fitted], axis=0)

MONTHS = []
d = datetime(2025, 7, 1, tzinfo=UTC)
while d <= datetime(2026, 11, 1, tzinfo=UTC):
    MONTHS.append(d); d = (d.replace(day=1) + timedelta(days=32)).replace(day=1)

def run_s1(SLOTF, SLOTIDX, SLOTDT, SVOL, SMKT, y_next_fn, sl_tp_fn, label):
    SIG = []
    stats = []  # (coin, month, acc, ml_ok, n_js, n_conf68, n_exp, n_ratio, n_ev, n_bias, n_sig)
    for coin in COINS:
        F = SLOTF[coin]
        Xall = F[FEATS10].to_numpy(dtype=float)
        dates = list(F["slot_dt"])
        prev_fitted, prev_js = None, None
        jun = [j for j in range(len(F)) if datetime(2025, 6, 1, tzinfo=UTC) <= dates[j] < datetime(2025, 7, 1, tzinfo=UTC)]
        wtr = [j for j in range(len(F)) if dates[j] < datetime(2025, 6, 1, tzinfo=UTC)
               and not np.isnan(Xall[j]).any()]
        if wtr and jun:
            _, prev_fitted = ens_fit_predict(make_models(), Xall[wtr],
                np.array([y_next_fn(coin, j) for j in wtr]), Xall[jun])
            prev_js = jun
        for mi, mstart in enumerate(MONTHS):
            mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
            js = [j for j in range(len(F)) if mstart <= dates[j] < mend]
            if not js:
                continue
            ml_ok = True; acc = float("nan")
            if prev_fitted is not None and prev_js:
                Xp = Xall[prev_js]; yp = np.array([y_next_fn(coin, j) for j in prev_js])
                pp = ens_predict(prev_fitted, Xp)
                acc = float(np.mean((pp > 0.5).astype(int) == yp))
                ml_ok = acc >= 0.50
            tr = [j for j in range(len(F)) if dates[j] < mstart - timedelta(days=2)]
            tr = [j for j in tr if not np.isnan(Xall[j]).any()]
            Xtr = Xall[tr]; ytr = np.array([y_next_fn(coin, j) for j in tr])
            _, fitted = ens_fit_predict(make_models(), Xtr, ytr, Xall[js])
            p = ens_predict(fitted, Xall[js])
            prev_fitted, prev_js = fitted, js
            c68 = cexp = crat = cev = cbias = nsig = 0
            for k, j in enumerate(js):
                if np.isnan(Xall[j]).any():
                    continue
                if not ml_ok:
                    continue
                slot_dt = dates[j]
                if slot_dt < START or slot_dt > LAST_SLOT:
                    continue
                i = int(SLOTIDX[coin][j]); entry = float(H1[coin]["c"][i])
                p_long = float(p[k])
                f = F.iloc[j]
                long_s = short_s = 0.0
                mean24 = float(np.mean(H1[coin]["c"][max(0, i - 23):i + 1]))
                if entry >= mean24: long_s += 15
                else: short_s += 15
                if f["rsi"] > 55: long_s += 20
                elif f["rsi"] < 45: short_s += 20
                else: long_s += 10; short_s += 10
                long_s += 7; short_s += 7
                long_s += min(35.0, p_long * 35); short_s += min(35.0, (1 - p_long) * 35)
                side = "LONG" if long_s >= short_s else "SHORT"
                conf = max(long_s, short_s)
                if conf < 68:
                    continue
                c68 += 1
                sl_dist, exp_move, tp1, tp2, tp3, ob_used = sl_tp_fn(coin, j, side)
                if exp_move < 1.5:
                    continue
                cexp += 1
                if exp_move / max(sl_dist, 1e-9) < 1.0:
                    continue
                crat += 1
                p_dir = p_long if side == "LONG" else 1 - p_long
                ev = p_dir * exp_move - (1 - p_dir) * sl_dist
                if ev <= 0:
                    continue
                cev += 1
                r30 = float(f["ret30"])
                bias = "LONG" if r30 > 0.05 else ("SHORT" if r30 < -0.05 else "NEUTRAL")
                if bias != "NEUTRAL" and side != bias:
                    continue
                cbias += 1
                sl = entry * (1 - (1 if side == "LONG" else -1) * sl_dist / 100)
                gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
                SIG.append({"coin": coin, "entry_ts": int(slot_dt.timestamp() * 1000),
                    "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": side,
                    "kind": "ladder", "reason": reason, "pnl_gross": gross,
                    "strength": conf, "entry_idx": i, "exit_idx": ei,
                    "sl_dist": sl_dist, "exp_move": exp_move, "ob_used": ob_used,
                    "p_long": p_long, "conf": conf})
                nsig += 1
            stats.append((coin, mstart.strftime("%Y-%m"), None if acc != acc else round(acc, 3),
                          bool(ml_ok), len(js), c68, cexp, crat, cev, cbias, nsig))
    print(f"[{label}] total signals: {len(SIG)}", flush=True)
    return SIG, stats

# ---- Part A: daily grid from bakeoff's own tables
SLOTF_A, SLOTIDX_A, SLOTDT_A = {}, {}, {}
for coin in COINS:
    F = FEAT[coin].copy()
    F["slot_dt"] = F["date"]
    SLOTF_A[coin] = F
    SLOTIDX_A[coin] = EIDX[coin]
    SLOTDT_A[coin] = list(F["date"])
SVOL_A = VOL; SMKT_A = MKT

def y_next_daily(coin, j):
    i = int(EIDX[coin][j])
    return 1 if H1[coin]["c"][i + 24] > H1[coin]["c"][i] else 0

def sl_tp_daily(coin, j, side):
    return sl_tp_levels(coin, j, side)

SIG_A, stats_A = run_s1(SLOTF_A, SLOTIDX_A, SLOTDT_A, SVOL_A, SMKT_A,
                        y_next_daily, sl_tp_daily, "DAILY-GRID")
p2 = json.load(open("/home/hatch/workspace/gate-scanner/research/strategy-bakeoff/signals_s1.json"))
key = lambda s: (s["coin"], s["entry_idx"], s["side"])
print("Phase2 signals:", len(p2), " diag-daily signals:", len(SIG_A))
print("set match:", set(map(key, p2)) == set(map(key, SIG_A)))
print("in Phase2 not diag:", sorted(set(map(key, p2)) - set(map(key, SIG_A)))[:10])
print("in diag not Phase2:", sorted(set(map(key, SIG_A)) - set(map(key, p2)))[:10])
print("DAILY ml_ok=False coin-months:", sum(1 for r in stats_A if not r[3]), "/", len(stats_A))
json.dump(SIG_A, open(os.path.join(HERE, "signals_s1_daily_diag.json"), "w"))
json.dump(stats_A, open(os.path.join(HERE, "stats_daily_diag.json"), "w"))

# ---- Part B: 3-slot grid with counters (rebuild slot tables as group_b.py)
SLOT_DEFS = [(21, 15, 20), (6, 15, 5), (14, 0, 13)]
def build_slots(coin):
    t = H1[coin]["t"]
    feats_full = hourly_features(coin)
    rows = []
    d = datetime(2024, 9, 1, tzinfo=UTC)
    end = datetime(2026, 11, 25, tzinfo=UTC)
    while d <= end:
        for hh, mm, bar_h in SLOT_DEFS:
            slot = d.replace(hour=hh, minute=mm)
            bar_dt = d.replace(hour=bar_h, minute=0)
            target = ms(bar_dt)
            i = int(np.searchsorted(t, target))
            if i < len(t) and t[i] == target:
                rows.append((slot, i))
        d += timedelta(days=1)
    slot_dt = [r[0] for r in rows]
    eidx = np.array([r[1] for r in rows], dtype=int)
    F = feats_full.iloc[eidx].reset_index(drop=True)
    F["slot_dt"] = slot_dt; F["idx"] = eidx; F["close"] = H1[coin]["c"][eidx]
    del feats_full
    return F, eidx, slot_dt

print("Building 3-slot tables ...", flush=True)
SLOTF_B, SLOTIDX_B, SLOTDT_B = {}, {}, {}
for coin in COINS:
    SLOTF_B[coin], SLOTIDX_B[coin], SLOTDT_B[coin] = build_slots(coin)
SVOL_B = {}
for coin in COINS:
    c = H1[coin]["c"]
    SVOL_B[coin] = np.array([vol_ratio_np(c[max(0, i - 999):i + 1]) for i in SLOTIDX_B[coin]])
SMKT_B = np.array([float(np.mean([SVOL_B[k][j] for k in ("BTC", "ETH", "BNB")]))
                   for j in range(len(SLOTDT_B["BTC"]))])

def y_next_slot(coin, j):
    i = int(SLOTIDX_B[coin][j])
    return 1 if H1[coin]["c"][i + 24] > H1[coin]["c"][i] else 0

def sl_tp_slot(coin, j, side):
    i = int(SLOTIDX_B[coin][j]); d = H1[coin]; c = d["c"]; entry = float(c[i])
    f = SLOTF_B[coin].iloc[j]
    atr_pct = float(f["atr_pct"]); atr = atr_pct / 100 * entry
    if side == "LONG":
        wicks = np.sort((c[max(0, i - 71):i + 1] - d["l"][max(0, i - 71):i + 1]) / c[max(0, i - 71):i + 1] * 100)
    else:
        wicks = np.sort((d["h"][max(0, i - 71):i + 1] - c[max(0, i - 71):i + 1]) / c[max(0, i - 71):i + 1] * 100)
    p90 = float(wicks[min(len(wicks) - 1, int(0.90 * len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    vf = gmod.vol_factor(float(SVOL_B[coin][j]), float(SMKT_B[j]))
    sl_dist = sl_v3 * vf
    s = c[max(24, i - 719):i + 1] / c[max(0, i - 743):i - 23] - 1
    if side == "LONG":
        dd = np.sort(s[s > 0]); exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    else:
        dd = np.sort(-s[s < 0]); exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    ob_used = False
    try:
        h4 = []
        for b in range(max(0, i - 999), i + 1, 4):
            seg = slice(b, min(b + 4, i + 1))
            if seg.stop - seg.start < 4:
                continue
            h4.append({"t": int(d["t"][b]), "o": float(d["o"][b]),
                       "h": float(np.max(d["h"][seg])), "l": float(np.min(d["l"][seg])),
                       "c": float(d["c"][seg.stop - 1]), "v": float(np.sum(d["v"][seg]))})
        direction = 1 if side == "LONG" else -1
        wick_sl = entry * (1 - direction * sl_dist / 100)
        ob_cand, ob_zone = gmod.ob_stop_for(side, entry, wick_sl, h4, atr)
        final_sl, ob_used, _gap = gmod.apply_ob_stop(side, entry, wick_sl, ob_cand, ob_zone, exp_move, 1.0)
        sl_dist = abs(final_sl / entry - 1) * 100
    except Exception:
        pass
    R = sl_dist
    if side == "LONG":
        tp1 = entry * (1 + 1.5 * R / 100); tp2 = entry * (1 + 2.5 * R / 100)
        tp3 = entry * (1 + max(exp_move, 2.5 * R) / 100)
    else:
        tp1 = entry * (1 - 1.5 * R / 100); tp2 = entry * (1 - 2.5 * R / 100)
        tp3 = entry * (1 - max(exp_move, 2.5 * R) / 100)
    return sl_dist, exp_move, tp1, tp2, tp3, ob_used

SIG_B, stats_B = run_s1(SLOTF_B, SLOTIDX_B, SLOTDT_B, SVOL_B, SMKT_B,
                        y_next_slot, sl_tp_slot, "3SLOT-GRID")
print("3SLOT ml_ok=False coin-months:", sum(1 for r in stats_B if not r[3]), "/", len(stats_B))
print("3SLOT total conf>=68 (summed over coin-months):", sum(r[5] for r in stats_B))
print("3SLOT total after exp/ratio/EV/bias:", sum(r[6] for r in stats_B), sum(r[7] for r in stats_B), sum(r[8] for r in stats_B), sum(r[9] for r in stats_B))
print("DAILY total conf>=68:", sum(r[5] for r in stats_A))
print("DAILY ml_ok=False coin-months:", sum(1 for r in stats_A if not r[3]), "/", len(stats_A))
# per-month totals for 3slot
from collections import defaultdict
bym = defaultdict(lambda: [0, 0, 0])
for r in stats_B:
    bym[r[1]][0] += 0 if r[3] else 1
    bym[r[1]][1] += r[5]
    bym[r[1]][2] += r[10]
for m in sorted(bym):
    print(f"3SLOT {m}: ml_off_coins={bym[m][0]} conf68={bym[m][1]} signals={bym[m][2]}")
json.dump(stats_B, open(os.path.join(HERE, "stats_3slot_diag.json"), "w"))
print("DIAG DONE", flush=True)
