#!/usr/bin/env python3
"""Phase 6 group B — S1 control + S4/S5/S8 survivors, 1x, $1 each, 10% size,
0.15% round-trip fees, 24 coins, 1 Jul 2025 -> 25 Nov 2026.

GRID CHANGE vs Phase 2 (the one framework change):
  S1/S8: decision grid is 3 slots/day — 04:15 / 13:15 / 21:00 WIB
  (= 21:15 / 06:15 / 14:00 UTC). Entry bar = last fully closed 1h bar
  before the slot (20:00 / 05:00 / 13:00 UTC bar); entry price = that
  bar's close; entry_ts = slot time. No lookahead: the 13:00 UTC bar
  closes exactly at the 14:00 UTC (21:00 WIB) slot; the other two bars
  closed 15 min before their slots. Everything else in S1/S8 is verbatim
  Phase 2 (10 features, per-coin XGB+LGBM+LogReg ensemble, monthly
  expanding refits with 48h purge, walk-forward accuracy gate >=50%,
  Tier-1 gates, v3+v10+v9 stops, ladder TP1 1.5R 40% / TP2 2.5R 35% /
  TP3-or-time-stop 25%, same simulator).
  Tradable slots: entry_ts in [2025-07-01 00:00 UTC, 2026-11-24 14:00 UTC]
  (last slot 21:00 WIB 24 Nov 2026, so every 24h exit completes inside
  the data, which ends 25 Nov 2026 23:00 UTC for the 6 old coins).

  S4/S5: event-driven by definition — S4 fades at breakout-bar close,
  S5 fades at 15m sweep events. Phase 2 never put them on a daily grid,
  so the grid change does not apply to them; they are rerun verbatim
  from the Phase 2 code as a reproducibility check (identical signals
  expected). Any difference vs Phase 2 for S4/S5 would be a bug.

Run: ~/workspace/gate-scanner/venv/bin/python group_b.py
Outputs: trades_*.csv, equity_*.csv, summary.json in this folder.
"""
import glob, io, json, math, os, sys, zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
from bakeoff import *  # noqa: F401,F403  (H1, COINS, TRIPLES, FEE, START, END,
                       #  load_15m, exit_ladder, simulate, simulate_gross, ms, g)
import gate_scan as gmod

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
UTC = timezone.utc
FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo", "ret5",
           "ret1", "vol_ratio", "atr_ratio"]
LAST_SLOT = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)  # 21:00 WIB 24 Nov 2026
W80 = json.load(open("/home/hatch/workspace/gate-scanner/research/strategy-bakeoff/w80.json"))
SUM = {}

# ---------------------------------------------------------------- slot grid
# (slot UTC time, entry-bar UTC hour) — 04:15 WIB = 21:15 UTC prev day, etc.
SLOT_DEFS = [(21, 15, 20), (6, 15, 5), (14, 0, 13)]

def build_slots(coin):
    """Slot table for one coin: slot_dt, entry_idx, sampled hourly features."""
    t = H1[coin]["t"]
    feats_full = hourly_features(coin)  # full hourly frame, sampled below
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
    F["slot_dt"] = slot_dt
    F["idx"] = eidx
    F["close"] = H1[coin]["c"][eidx]
    del feats_full
    return F, eidx, slot_dt

print("Building slot tables (3/day, Sep 2024 -> Nov 2026) ...", flush=True)
SLOTF, SLOTIDX, SLOTDT = {}, {}, {}
for coin in COINS:
    SLOTF[coin], SLOTIDX[coin], SLOTDT[coin] = build_slots(coin)
    print(f"  {coin}: {len(SLOTDT[coin])} slots", flush=True)
NSLOT = len(SLOTDT["BTC"])
assert all(len(SLOTDT[c]) == NSLOT for c in COINS), "slot counts differ across coins"
assert all(SLOTDT[c] == SLOTDT["BTC"] for c in COINS), "slot times differ across coins"
SLOT_LIST = SLOTDT["BTC"]
print(f"  aligned: {NSLOT} slots, {SLOT_LIST[0]} -> {SLOT_LIST[-1]}", flush=True)

# per-slot vol ratios + market ratio (same vol_ratio_np as Phase 2)
print("Computing per-slot vol ratios ...", flush=True)
SVOL = {}
for coin in COINS:
    c = H1[coin]["c"]
    vr = [vol_ratio_np(c[max(0, i - 999):i + 1]) for i in SLOTIDX[coin]]
    SVOL[coin] = np.array(vr)
    print(f"  {coin} vol done", flush=True)
SMKT = np.array([float(np.mean([SVOL[k][j] for k in ("BTC", "ETH", "BNB")]))
                 for j in range(NSLOT)])
# SVOL kept: 24 x ~2500 float64 = <0.5 MB

def sl_tp_levels_slot(coin, j, side):
    """bakeoff.sl_tp_levels, but on the slot grid (j = slot ordinal)."""
    i = int(SLOTIDX[coin][j]); d = H1[coin]; c = d["c"]; entry = float(c[i])
    f = SLOTF[coin].iloc[j]
    atr_pct = float(f["atr_pct"]); atr = atr_pct / 100 * entry
    if side == "LONG":
        wicks = np.sort((c[max(0, i - 71):i + 1] - d["l"][max(0, i - 71):i + 1])
                        / c[max(0, i - 71):i + 1] * 100)
    else:
        wicks = np.sort((d["h"][max(0, i - 71):i + 1] - c[max(0, i - 71):i + 1])
                        / c[max(0, i - 71):i + 1] * 100)
    p90 = float(wicks[min(len(wicks) - 1, int(0.90 * len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    vf = gmod.vol_factor(float(SVOL[coin][j]), float(SMKT[j]))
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
        final_sl, ob_used, _gap = gmod.apply_ob_stop(side, entry, wick_sl, ob_cand,
                                                     ob_zone, exp_move, 1.0)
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

def y_next_slot(coin, j):
    i = int(SLOTIDX[coin][j])
    return 1 if H1[coin]["c"][i + 24] > H1[coin]["c"][i] else 0

def save_trades(sid, trades):
    path = os.path.join(OUT, f"trades_{sid}.csv")
    with open(path, "w") as fh:
        fh.write("coin,entry_date,entry_px,side,kind,reason,exit_date,pnl_gross_pct,pnl_net_pct,size_usd\n")
        for t in trades:
            fh.write(f"{t['coin']},{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['entry_px']:.8g},{t['side']},{t.get('kind','')},{t.get('reason','')},"
                     f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['pnl_gross']:.4f},{t['pnl_net']:.4f},{t['size']:.6f}\n")
    return path

def verify_identity(sid, trades, final_net):
    s = sum(t["size"] * t["pnl_net"] / 100 for t in trades)
    diff = s - (final_net - 1.0)
    print(f"  [{sid}] identity: sum(size*pnl_net)={s:.6f} final-1={final_net-1:.6f} diff={diff:.6f}",
          flush=True)
    return diff

def run_strategy(sid, signals):
    trades, curve, summ = simulate(signals, fee=FEE)
    gross = simulate_gross(signals)
    summ["final_gross"] = gross
    summ["mean_pnl_net_pct"] = float(np.mean([t["pnl_net"] for t in trades])) if trades else 0.0
    summ["identity_diff"] = verify_identity(sid, trades, summ["final_net"])
    save_trades(sid, trades)
    with open(os.path.join(OUT, f"equity_{sid}.csv"), "w") as fh:
        fh.write("date,equity_net\n")
        for dt, eq in curve:
            fh.write(f"{dt},{eq:.6f}\n")
    SUM[sid] = {k: v for k, v in summ.items() if k != "equity_curve"}
    print(f"[{sid}] n={summ['n']} win={summ['win_rate']:.1%} final_net=${summ['final_net']:.4f} "
          f"final_gross=${gross:.4f} maxDD={summ['max_dd_pct']:.1f}% skipped={summ['skipped']}",
          flush=True)
    return summ

# ---------------------------------------------------------------- S1 (slots)
print("S1: monthly ensemble refits on slot grid (per coin) ...", flush=True)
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

SIG1 = []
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
            np.array([y_next_slot(coin, j) for j in wtr]), Xall[jun])
        prev_js = jun
    for mi, mstart in enumerate(MONTHS):
        mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
        js = [j for j in range(len(F)) if mstart <= dates[j] < mend]
        if not js:
            continue
        ml_ok = True
        if prev_fitted is not None and prev_js:
            Xp = Xall[prev_js]; yp = np.array([y_next_slot(coin, j) for j in prev_js])
            pp = ens_predict(prev_fitted, Xp)
            acc = float(np.mean((pp > 0.5).astype(int) == yp))
            ml_ok = acc >= 0.50
        tr = [j for j in range(len(F)) if dates[j] < mstart - timedelta(days=2)]
        tr = [j for j in tr if not np.isnan(Xall[j]).any()]
        Xtr = Xall[tr]; ytr = np.array([y_next_slot(coin, j) for j in tr])
        _, fitted = ens_fit_predict(make_models(), Xtr, ytr, Xall[js])
        p = ens_predict(fitted, Xall[js])
        prev_fitted, prev_js = fitted, js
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
            sl_dist, exp_move, tp1, tp2, tp3, ob_used = sl_tp_levels_slot(coin, j, side)
            if exp_move < 1.5:
                continue
            if exp_move / max(sl_dist, 1e-9) < 1.0:
                continue
            p_dir = p_long if side == "LONG" else 1 - p_long
            ev = p_dir * exp_move - (1 - p_dir) * sl_dist
            if ev <= 0:
                continue
            r30 = float(f["ret30"])
            bias = "LONG" if r30 > 0.05 else ("SHORT" if r30 < -0.05 else "NEUTRAL")
            if bias != "NEUTRAL" and side != bias:
                continue
            sl = entry * (1 - (1 if side == "LONG" else -1) * sl_dist / 100)
            gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
            SIG1.append({"coin": coin, "entry_ts": int(slot_dt.timestamp() * 1000),
                "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": side,
                "kind": "ladder", "reason": reason, "pnl_gross": gross,
                "strength": conf, "entry_idx": i, "exit_idx": ei,
                "sl_dist": sl_dist, "exp_move": exp_move, "ob_used": ob_used,
                "p_long": p_long, "conf": conf})
    print(f"  S1 {coin}: {sum(1 for s in SIG1 if s['coin'] == coin)} signals so far", flush=True)
print(f"S1 total signals (3-slot grid): {len(SIG1)}", flush=True)
json.dump([{k: (v if not isinstance(v, (np.floating, np.integer)) else float(v))
            for k, v in s.items()} for s in SIG1],
          open(os.path.join(OUT, "signals_s1.json"), "w"))

def rebuild_ladder(sig, sl_dist=None, tp1_mult=1.5):
    coin, i, side = sig["coin"], sig["entry_idx"], sig["side"]
    entry = sig["entry_px"]; R = sl_dist if sl_dist is not None else sig["sl_dist"]
    direction = 1 if side == "LONG" else -1
    sl = entry * (1 - direction * R / 100)
    tp1 = entry * (1 + direction * tp1_mult * R / 100)
    tp2 = entry * (1 + direction * 2.5 * R / 100)
    tp3 = entry * (1 + direction * max(sig["exp_move"], 2.5 * R) / 100)
    gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
    s = dict(sig); s.update({"pnl_gross": gross, "reason": reason,
        "exit_ts": int(H1[coin]["t"][ei]), "exit_idx": ei, "sl_dist": R})
    return s

SIG8 = [rebuild_ladder(s, sl_dist=W80[s["coin"]]) for s in SIG1]
run_strategy("s1_control", SIG1)
run_strategy("s8_w80", SIG8)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
print("Stage 1 (S1/S8, 3-slot grid) done.", flush=True)

# ---------------------------------------------------------------- S4 (verbatim Phase 2)
print("S4: channel-breakout fade (verbatim Phase 2, event-driven) ...", flush=True)
import channel_test as ct
def hourly_atr(coin):
    d = H1[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    tr = pd.concat([(h - l), (h - c.shift(1)).abs(), (l - c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
SIG4 = []
for coin in COINS:
    d = H1[coin]
    df = pd.DataFrame({"o": d["o"], "h": d["h"], "l": d["l"], "c": d["c"], "v": d["v"]})
    _ch, _tch, bos = ct.detect(df, "1h")
    atr = hourly_atr(coin)
    for bo in bos:
        b = int(bo["bar"])
        if b + 24 >= len(d["c"]):
            continue
        if d["t"][b] < ms(START) or d["t"][b] > ms(LAST_ENTRY):
            continue
        fade = "SHORT" if bo["dir"] == 1 else "LONG"
        entry = float(d["c"][b]); a = float(atr[b])
        if fade == "SHORT":
            stop = float(d["h"][b]) + 0.5 * a; R = (stop - entry) / entry
        else:
            stop = float(d["l"][b]) - 0.5 * a; R = (entry - stop) / entry
        if R <= 0:
            continue
        gross = None; reason = "TIMEOUT"; ei = min(b + 24, len(d["c"]) - 1)
        for k in range(b + 1, min(b + 25, len(d["c"]))):
            if fade == "SHORT":
                hs = d["h"][k] >= stop; ht = d["l"][k] <= entry * (1 - 1.0 * R)
            else:
                hs = d["l"][k] <= stop; ht = d["h"][k] >= entry * (1 + 1.0 * R)
            tp = entry * (1 - 1.0 * R) if fade == "SHORT" else entry * (1 + 1.0 * R)
            if hs and ht:
                gross = (-R * 100 if abs(d["o"][k] - stop) < abs(d["o"][k] - tp) else R * 100)
                reason = "SL" if abs(d["o"][k] - stop) < abs(d["o"][k] - tp) else "TP1"
                ei = k; break
            if hs:
                gross = -R * 100; reason = "SL"; ei = k; break
            if ht:
                gross = R * 100; reason = "TP1"; ei = k; break
        if gross is None:
            r = (float(d["c"][ei]) / entry - 1) if fade == "LONG" else (1 - float(d["c"][ei]) / entry)
            gross = r * 100; reason = "TIMEOUT"
        SIG4.append({"coin": coin, "entry_ts": int(d["t"][b]),
            "exit_ts": int(d["t"][ei]), "entry_px": entry, "side": fade,
            "kind": "fade_tp1", "reason": reason, "pnl_gross": gross,
            "strength": R, "entry_idx": b, "exit_idx": ei})
    print(f"  S4 {coin}: breakouts={len(bos)}, signals so far={len(SIG4)}", flush=True)
print(f"S4 signals: {len(SIG4)}", flush=True)
run_strategy("s4_channel_fade", SIG4)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

# ---------------------------------------------------------------- S5 (verbatim Phase 2)
print("S5: triple-sweep fade (verbatim Phase 2, 15m event-driven) ...", flush=True)
M15 = {}
for coin in COINS:
    M15[coin] = load_15m(coin)
def sweep_events(coin):
    d = M15[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    hi20 = h.rolling(20).max().shift(1); lo20 = l.rolling(20).min().shift(1)
    lows = ((l < lo20) & (c > lo20)).to_numpy()
    highs = ((h > hi20) & (c < hi20)).to_numpy()
    return {"long": np.where(lows)[0], "short": np.where(highs)[0]}
def race_15m(coin, i, side, bars=96, win=1.5, lose=1.0):
    d = M15[coin]; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    up = entry * (1 + win / 100) if direction == 1 else entry * (1 + lose / 100)
    dn = entry * (1 - lose / 100) if direction == 1 else entry * (1 - win / 100)
    for j in range(1, bars + 1):
        k = i + j
        if k >= len(d["c"]):
            break
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hu, hd = hi >= up, lo <= dn
        if hu and hd:
            g = (win if abs(o - up) < abs(o - dn) else -lose) if direction == 1 else \
                (-lose if abs(o - up) < abs(o - dn) else win)
            return g, "WIN" if g > 0 else "LOSS", k
        if hu:
            g = win if direction == 1 else -lose
            return g, "WIN" if g > 0 else "LOSS", k
        if hd:
            g = -lose if direction == 1 else win
            return g, "WIN" if g > 0 else "LOSS", k
    return 0.0, "TIMEOUT", min(i + bars, len(d["c"]) - 1)
SIG5 = []
SW = {coin: sweep_events(coin) for coin in COINS}
t0, t1 = ms(START), ms(LAST_ENTRY)
for triple in TRIPLES:
    for fade in ("long", "short"):
        ev = [SW[c][fade] for c in triple]
        times0 = M15[triple[0]]["t"]
        seen = set()
        for a in ev[0]:
            if not (t0 <= times0[a] <= t1):
                continue
            if a + 96 >= len(M15[triple[0]]["c"]):
                continue
            lasts = []
            ok = True
            for ci in range(3):
                arr = ev[ci]
                lo = np.searchsorted(arr, a); hi = np.searchsorted(arr, a + 12)
                if hi <= lo:
                    ok = False; break
                lasts.append(int(arr[hi - 1]))
            if not ok:
                continue
            if max(lasts) - min(lasts) > 3:
                continue
            key = tuple(lasts)
            if key in seen:
                continue
            seen.add(key)
            for ci, coin in enumerate(triple):
                b = lasts[ci]; d = M15[coin]
                g, reason, ei = race_15m(coin, b, "LONG" if fade == "long" else "SHORT")
                SIG5.append({"coin": coin, "entry_ts": int(d["t"][b]),
                    "exit_ts": int(d["t"][ei]), "entry_px": float(d["c"][b]),
                    "side": "LONG" if fade == "long" else "SHORT",
                    "kind": "race15m", "reason": reason, "pnl_gross": g,
                    "strength": 1.0, "entry_idx": b, "exit_idx": ei})
    print(f"  S5 {triple}: signals so far={len(SIG5)}", flush=True)
print(f"S5 signals: {len(SIG5)}", flush=True)
run_strategy("s5_triple_sweep", SIG5)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
del SW, M15
print("All stages done.", flush=True)
