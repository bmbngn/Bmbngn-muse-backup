#!/usr/bin/env python3
"""Signal generation + simulation for the Phase 2 bake-off. Run with the venv python."""
import json, math, os, sys
import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bakeoff import *  # noqa: F401,F403  (data, features, exits, simulator)

UTC = timezone.utc
FEATS10 = ["rsi","atr_pct","mom24","mom72","dist_hi","dist_lo","ret5","ret1",
           "vol_ratio","atr_ratio"]
MKT8 = ["fng_lag1","fng_chg1_lag1","fng_chg7_lag1","stable_chg1_lag1",
        "stable_chg7_lag1","cot_hf","cot_inst","cot_oi_chg"]
SUM = {}

def dstr(dt): return dt.strftime("%Y-%m-%d")

def y_next(coin, j):
    i = int(EIDX[coin][j])
    return 1 if H1[coin]["c"][i+24] > H1[coin]["c"][i] else 0

def run_strategy(sid, signals):
    trades, curve, summ = simulate(signals, fee=FEE)
    gross = simulate_gross(signals)
    summ["final_gross"] = gross
    summ["final_net"] = summ["final_net"]
    summ["mean_pnl_net_pct"] = float(np.mean([t["pnl_net"] for t in trades])) if trades else 0.0
    summ["total_fees_pct_of_start"] = None
    save_trades(sid, trades)
    with open(os.path.join(OUT, f"equity_{sid}.csv"), "w") as fh:
        fh.write("date,equity_net\n")
        for dt, eq in curve:
            fh.write(f"{dt},{eq:.6f}\n")
    SUM[sid] = summ
    print(f"[{sid}] n={summ['n']} win={summ['win_rate']:.1%} final_net=${summ['final_net']:.4f} "
          f"final_gross=${gross:.4f} maxDD={summ['max_dd_pct']:.1f}% skipped={summ['skipped']}", flush=True)
    return summ

# ------------------------------------------------------------- W80 stops
print("Computing W80 80%-survival stops (warmup Sep 2024-Jun 2025) ...", flush=True)
W80 = {}
for coin in COINS:
    d = H1[coin]; c, h, l = d["c"], d["h"], d["l"]
    hi20 = pd.Series(h).rolling(20).max().shift(1).to_numpy()
    lo20 = pd.Series(l).rolling(20).min().shift(1).to_numpy()
    exc = []
    warm = (d["t"] >= ms(datetime(2024,9,1,tzinfo=UTC))) & (d["t"] < ms(datetime(2025,7,1,tzinfo=UTC)))
    idxs = np.where(warm)[0]
    for i in idxs:
        if i+24 >= len(c) or np.isnan(hi20[i]) or np.isnan(lo20[i]): continue
        if c[i] > hi20[i]:      # momentum long
            exc.append((c[i]-np.min(l[i+1:i+25]))/c[i]*100)
        elif c[i] < lo20[i]:    # momentum short
            exc.append((np.max(h[i+1:i+25])-c[i])/c[i]*100)
    W80[coin] = float(np.percentile(exc, 80)) if len(exc) >= 100 else float("nan")
    print(f"  {coin}: W80={W80[coin]:.2f}% (n={len(exc)})", flush=True)
json.dump(W80, open(os.path.join(OUT, "w80.json"), "w"), indent=1)

# ------------------------------------------------------------- S1 control ML
print("S1: monthly ensemble refits (per coin) ...", flush=True)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import lightgbm as lgb

def make_models():
    ms_ = []
    ms_.append(("xgb", lambda: xgb.XGBClassifier(n_estimators=120, max_depth=3,
        learning_rate=0.08, subsample=0.9, eval_metric="logloss", n_jobs=2)))
    ms_.append(("lgb", lambda: lgb.LGBMClassifier(n_estimators=120, max_depth=3,
        learning_rate=0.08, subsample=0.9, verbose=-1, n_jobs=2)))
    ms_.append(("logreg", lambda: make_pipeline(StandardScaler(),
        LogisticRegression(max_iter=500, C=0.5))))
    return ms_

def ens_fit_predict(models, Xtr, ytr, Xte):
    ps = []
    fitted = []
    for _n, make in models:
        m = make(); m.fit(Xtr, ytr); fitted.append(m)
        ps.append(m.predict_proba(Xte)[:, 1])
    return np.mean(ps, axis=0), fitted

def ens_predict(fitted, Xte):
    ps = [m.predict_proba(Xte)[:, 1] for m in fitted]
    return np.mean(ps, axis=0)

MONTHS = []
d = datetime(2025,7,1,tzinfo=UTC)
while d <= datetime(2026,11,1,tzinfo=UTC):
    MONTHS.append(d); d = (d.replace(day=1) + timedelta(days=32)).replace(day=1)

SIG1 = []   # control signals (with levels)
for coin in COINS:
    F = FEAT[coin]
    Xall = F[FEATS10].to_numpy(dtype=float)
    # training-row mask per month is by date
    dates = pd.to_datetime(F["date"])
    # Warmup gate for Jul 2025: model trained on rows < 2025-06-01, evaluated
    # on June 2025 daily rows (labels known, no overlap with July predictions).
    prev_fitted, prev_js = None, None
    jun = [j for j in range(len(F)) if datetime(2025,6,1,tzinfo=UTC) <= F["date"].iloc[j] < datetime(2025,7,1,tzinfo=UTC)]
    wtr = [j for j in range(len(F)) if F["date"].iloc[j] < datetime(2025,6,1,tzinfo=UTC)
           and not np.isnan(Xall[j]).any()]
    if wtr and jun:
        _, prev_fitted = ens_fit_predict(make_models(), Xall[wtr],
            np.array([y_next(coin, j) for j in wtr]), Xall[jun])
        prev_js = jun
    for mi, mstart in enumerate(MONTHS):
        mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
        js = [j for j in range(len(F)) if mstart <= F["date"].iloc[j] < mend]
        if not js: continue
        # accuracy gate: prev model on prev month's days
        ml_ok = True
        if prev_fitted is not None and prev_js:
            Xp = Xall[prev_js]; yp = np.array([y_next(coin, j) for j in prev_js])
            pp = ens_predict(prev_fitted, Xp)
            acc = float(np.mean((pp > 0.5).astype(int) == yp))
            ml_ok = acc >= 0.50
        else:
            acc = float("nan")
        # refit on rows with entry date < mstart - 2d
        tr = [j for j in range(len(F)) if F["date"].iloc[j] < mstart - timedelta(days=2)]
        tr = [j for j in tr if not np.isnan(Xall[j]).any()]
        Xtr = Xall[tr]; ytr = np.array([y_next(coin, j) for j in tr])
        _, fitted = ens_fit_predict(make_models(), Xtr, ytr, Xall[js])
        p = ens_predict(fitted, Xall[js])
        prev_fitted, prev_js = fitted, js
        for k, j in enumerate(js):
            if np.isnan(Xall[j]).any():
                continue
            if not ml_ok:
                continue  # conf caps at 65 without ML -> no Tier-1 pass
            i = int(EIDX[coin][j]); entry = float(H1[coin]["c"][i])
            p_long = float(p[k])
            # rule scores (funding-neutral, no anchor gate — see report)
            f = F.iloc[j]
            long_s = short_s = 0.0
            mean24 = float(np.mean(H1[coin]["c"][max(0,i-23):i+1]))
            if entry >= mean24: long_s += 15
            else: short_s += 15
            if f["rsi"] > 55: long_s += 20
            elif f["rsi"] < 45: short_s += 20
            else: long_s += 10; short_s += 10
            long_s += 7; short_s += 7
            long_s += min(35.0, p_long*35); short_s += min(35.0, (1-p_long)*35)
            side = "LONG" if long_s >= short_s else "SHORT"
            conf = max(long_s, short_s)
            if conf < 68: continue
            sl_dist, exp_move, tp1, tp2, tp3, ob_used = sl_tp_levels(coin, j, side)
            if exp_move < 1.5: continue
            if exp_move / max(sl_dist, 1e-9) < 1.0: continue
            p_dir = p_long if side == "LONG" else 1 - p_long
            ev = p_dir*exp_move - (1-p_dir)*sl_dist
            if ev <= 0: continue
            # monthly bias: 30d return sign, +/-5% band, else NEUTRAL
            r30 = float(f["ret30"])
            bias = "LONG" if r30 > 0.05 else ("SHORT" if r30 < -0.05 else "NEUTRAL")
            if bias != "NEUTRAL" and side != bias: continue
            sl = entry*(1 - (1 if side == "LONG" else -1)*sl_dist/100)
            gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
            SIG1.append({"coin": coin, "entry_ts": int(H1[coin]["t"][i]),
                "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": side,
                "kind": "ladder", "reason": reason, "pnl_gross": gross,
                "strength": conf, "entry_idx": i, "exit_idx": ei,
                "sl_dist": sl_dist, "exp_move": exp_move, "ob_used": ob_used,
                "p_long": p_long, "conf": conf})
    print(f"  S1 {coin}: {sum(1 for s in SIG1 if s['coin']==coin)} signals so far", flush=True)
print(f"S1 total signals: {len(SIG1)}", flush=True)
json.dump([{k: (v if not isinstance(v, (np.floating, np.integer)) else float(v))
            for k, v in s.items()} for s in SIG1],
          open(os.path.join(OUT, "signals_s1.json"), "w"))

# S8: same entries, W80 stops; S9: same entries, TP1 at 1.0R
def rebuild_ladder(sig, sl_dist=None, tp1_mult=1.5):
    coin, i, side = sig["coin"], sig["entry_idx"], sig["side"]
    entry = sig["entry_px"]; R = sl_dist if sl_dist is not None else sig["sl_dist"]
    direction = 1 if side == "LONG" else -1
    sl = entry*(1 - direction*R/100)
    tp1 = entry*(1 + direction*tp1_mult*R/100)
    tp2 = entry*(1 + direction*2.5*R/100)
    tp3 = entry*(1 + direction*max(sig["exp_move"], 2.5*R)/100)
    gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
    s = dict(sig); s.update({"pnl_gross": gross, "reason": reason,
        "exit_ts": int(H1[coin]["t"][ei]), "exit_idx": ei, "sl_dist": R})
    return s

SIG8 = [rebuild_ladder(s, sl_dist=W80[s["coin"]]) for s in SIG1]
SIG9 = [rebuild_ladder(s, tp1_mult=1.0) for s in SIG1]

run_strategy("s1_control", SIG1)
run_strategy("s8_w80", SIG8)
run_strategy("s9_tp1_1r", SIG9)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
print("Stage 1 (S1/S8/S9) done.", flush=True)

# ------------------------------------------------------------- S2 COT trio
print("S2: COT+F&G+stablecoins pooled LogReg ...", flush=True)
panel = pd.read_csv("/home/hatch/workspace/gate-scanner/research/new-data/panel_daily.csv")
mkt = panel.drop_duplicates("date").set_index("date")[MKT8].sort_index().ffill()
mkt_idx = {d: mkt.loc[d].to_numpy(dtype=float) for d in mkt.index}
SIG2 = []
for mi, mstart in enumerate(MONTHS):
    mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
    tr_rows, tr_y = [], []
    for coin in COINS:
        F = FEAT[coin]
        for j in range(len(F)):
            if F["date"].iloc[j] >= mstart - timedelta(days=2): continue
            ds = dstr(F["date"].iloc[j])
            if ds not in mkt_idx: continue
            x = np.concatenate([F[FEATS10].iloc[j].to_numpy(dtype=float), mkt_idx[ds]])
            if np.isnan(x).any(): continue
            tr_rows.append(x); tr_y.append(y_next(coin, j))
    Xtr = np.array(tr_rows); ytr = np.array(tr_y)
    from sklearn.linear_model import LogisticRegression as _LR
    from sklearn.pipeline import make_pipeline as _mp
    from sklearn.preprocessing import StandardScaler as _SS
    mdl = _mp(_SS(), _LR(max_iter=500, C=1.0)); mdl.fit(Xtr, ytr)
    for coin in COINS:
        F = FEAT[coin]
        for j in range(len(F)):
            if not (mstart <= F["date"].iloc[j] < mend): continue
            ds = dstr(F["date"].iloc[j])
            if ds not in mkt_idx: continue
            x = np.concatenate([F[FEATS10].iloc[j].to_numpy(dtype=float), mkt_idx[ds]])
            if np.isnan(x).any(): continue
            p = float(mdl.predict_proba(x.reshape(1, -1))[0, 1])
            if p >= 0.60: side = "LONG"
            elif p <= 0.40: side = "SHORT"
            else: continue
            i = int(EIDX[coin][j]); entry = float(H1[coin]["c"][i])
            gross, net, reason, ei = exit_close_hold(coin, i, side)
            SIG2.append({"coin": coin, "entry_ts": int(H1[coin]["t"][i]),
                "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": side,
                "kind": "close24", "reason": reason, "pnl_gross": gross,
                "strength": abs(p-0.5), "entry_idx": i, "exit_idx": ei, "p_long": p})
print(f"S2 signals: {len(SIG2)}", flush=True)
run_strategy("s2_cot_trio", SIG2)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

# ------------------------------------------------------------- S3 OKX OI
print("S3: OKX OI-change LogReg (fit <=2026-10-06, trade after) ...", flush=True)
ps = pd.read_csv("/home/hatch/workspace/gate-scanner/research/new-data/panel_short.csv")
ps["date"] = pd.to_datetime(ps["date"])
fit = ps[ps["date"] <= "2026-10-06"].dropna(subset=["oi_chg1", "y"])
from sklearn.linear_model import LogisticRegression as _LR2
from sklearn.pipeline import make_pipeline as _mp2
from sklearn.preprocessing import StandardScaler as _SS2
mdl3 = _mp2(_SS2(), _LR2(max_iter=500, C=1.0))
mdl3.fit(fit[["oi_chg1"]].to_numpy(dtype=float), fit["y"].to_numpy(dtype=int))
print(f"  S3 fit n={len(fit)}, coef sign: oi_chg1 -> {'LONG' if mdl3[-1].coef_[0][0] > 0 else 'SHORT'} "
      f"(coef {mdl3[-1].coef_[0][0]:.3f})", flush=True)
SIG3 = []
trade = ps[ps["date"] > "2026-10-06"]
for _, r in trade.iterrows():
    coin = r["coin"]
    if coin not in COINS: continue
    if pd.isna(r["oi_chg1"]): continue
    p = float(mdl3.predict_proba(np.array([[r["oi_chg1"]]]))[0, 1])
    if p >= 0.60: side = "LONG"
    elif p <= 0.40: side = "SHORT"
    else: continue
    F = FEAT[coin]
    jj = np.where(pd.to_datetime(F["date"]).dt.date == r["date"].date())[0]
    if len(jj) == 0: continue
    j = int(jj[0]); i = int(EIDX[coin][j]); entry = float(H1[coin]["c"][i])
    sl_dist, exp_move, tp1, tp2, tp3, ob_used = sl_tp_levels(coin, j, side)
    sl = entry*(1 - (1 if side == "LONG" else -1)*sl_dist/100)
    gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
    SIG3.append({"coin": coin, "entry_ts": int(H1[coin]["t"][i]),
        "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": side,
        "kind": "ladder", "reason": reason, "pnl_gross": gross,
        "strength": abs(p-0.5), "entry_idx": i, "exit_idx": ei, "p_long": p})
print(f"S3 signals: {len(SIG3)}", flush=True)
run_strategy("s3_okx_oi", SIG3)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

# ------------------------------------------------------------- S7 downside ranker
print("S7: per-coin big-down LogReg, top-decile shorts ...", flush=True)
from sklearn.linear_model import LogisticRegression as _LR3
from sklearn.pipeline import make_pipeline as _mp3
from sklearn.preprocessing import StandardScaler as _SS3
SIG7 = []
for coin in COINS:
    F = FEAT[coin]; Xall = F[FEATS10].to_numpy(dtype=float)
    def big_down(j):
        i = int(EIDX[coin][j])
        return 1 if H1[coin]["c"][i+24]/H1[coin]["c"][i]-1 <= -0.03 else 0
    for mi, mstart in enumerate(MONTHS):
        mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
        js = [j for j in range(len(F)) if mstart <= F["date"].iloc[j] < mend]
        if not js: continue
        tr = [j for j in range(len(F)) if F["date"].iloc[j] < mstart - timedelta(days=2)
              and not np.isnan(Xall[j]).any()]
        if len(tr) < 100: continue
        mdl7 = _mp3(_SS3(), _LR3(max_iter=500, C=1.0))
        mdl7.fit(Xall[tr], np.array([big_down(j) for j in tr]))
        cutoff = float(np.percentile(mdl7.predict_proba(Xall[tr])[:, 1], 90))
        for j in js:
            if np.isnan(Xall[j]).any(): continue
            p = float(mdl7.predict_proba(Xall[j].reshape(1, -1))[0, 1])
            if p < cutoff: continue
            i = int(EIDX[coin][j]); entry = float(H1[coin]["c"][i])
            gross, net, reason, ei = exit_close_hold(coin, i, "SHORT")
            SIG7.append({"coin": coin, "entry_ts": int(H1[coin]["t"][i]),
                "exit_ts": int(H1[coin]["t"][ei]), "entry_px": entry, "side": "SHORT",
                "kind": "close24", "reason": reason, "pnl_gross": gross,
                "strength": p, "entry_idx": i, "exit_idx": ei, "p_down": p})
print(f"S7 signals: {len(SIG7)}", flush=True)
run_strategy("s7_downside_rank", SIG7)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

# ------------------------------------------------------------- S4 channel fade
print("S4: channel-breakout fade (detect() on 1h, all 24 coins) ...", flush=True)
import channel_test as ct
def hourly_atr(coin):
    d = H1[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    tr = pd.concat([(h-l), (h-c.shift(1)).abs(), (l-c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/14, adjust=False).mean().to_numpy()
SIG4 = []
for coin in COINS:
    d = H1[coin]
    df = pd.DataFrame({"o": d["o"], "h": d["h"], "l": d["l"], "c": d["c"], "v": d["v"]})
    _ch, _tch, bos = ct.detect(df, "1h")
    atr = hourly_atr(coin)
    for bo in bos:
        b = int(bo["bar"])
        if b+24 >= len(d["c"]): continue
        if d["t"][b] < ms(START) or d["t"][b] > ms(LAST_ENTRY): continue
        fade = "SHORT" if bo["dir"] == 1 else "LONG"
        entry = float(d["c"][b]); a = float(atr[b])
        if fade == "SHORT":
            stop = float(d["h"][b]) + 0.5*a; R = (stop-entry)/entry
            tp = entry*(1 - 1.0*R)
        else:
            stop = float(d["l"][b]) - 0.5*a; R = (entry-stop)/entry
            tp = entry*(1 + 1.0*R)
        if R <= 0: continue
        # lead1 run_trade logic: TP1 1.0R full exit, else stop, else bar+24 close
        gross = None; reason = "TIMEOUT"; ei = min(b+24, len(d["c"])-1)
        for k in range(b+1, min(b+25, len(d["c"]))):
            if fade == "SHORT":
                hs = d["h"][k] >= stop; ht = d["l"][k] <= tp
            else:
                hs = d["l"][k] <= stop; ht = d["h"][k] >= tp
            if hs and ht:
                gross = (-R*100 if abs(d["o"][k]-stop) < abs(d["o"][k]-tp) else R*100)
                reason = "SL" if abs(d["o"][k]-stop) < abs(d["o"][k]-tp) else "TP1"
                ei = k; break
            if hs:
                gross = -R*100; reason = "SL"; ei = k; break
            if ht:
                gross = R*100; reason = "TP1"; ei = k; break
        if gross is None:
            r = (float(d["c"][ei])/entry - 1) if fade == "LONG" else (1 - float(d["c"][ei])/entry)
            gross = r*100; reason = "TIMEOUT"
        SIG4.append({"coin": coin, "entry_ts": int(d["t"][b]),
            "exit_ts": int(d["t"][ei]), "entry_px": entry, "side": fade,
            "kind": "fade_tp1", "reason": reason, "pnl_gross": gross,
            "strength": R, "entry_idx": b, "exit_idx": ei})
    print(f"  S4 {coin}: breakouts={len(bos)}, signals so far={len(SIG4)}", flush=True)
print(f"S4 signals: {len(SIG4)}", flush=True)
run_strategy("s4_channel_fade", SIG4)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

# ------------------------------------------------------------- S6 mom24 fade
print("S6: mom24 decile fade (cutoffs from 2024) ...", flush=True)
SIG6 = []
for coin in COINS:
    d = H1[coin]; c = d["c"]
    # 2024 daily mom24 values
    m24_2024 = []
    dd = datetime(2024,9,1,tzinfo=UTC)
    while dd <= datetime(2024,12,31,tzinfo=UTC):
        target = ms(dd) - 3600*1000
        i = int(np.searchsorted(d["t"], target))
        if i < len(d["t"]) and d["t"][i] == target and i >= 24:
            m24_2024.append(c[i]/c[i-24]-1)
        dd += timedelta(days=1)
    d1, d10 = np.percentile(m24_2024, 10), np.percentile(m24_2024, 90)
    F = FEAT[coin]
    for j in range(len(F)):
        if F["date"].iloc[j] < START: continue  # warmup rows are not tradable
        m = float(F["mom24"].iloc[j])
        if m >= d10: side = "SHORT"
        elif m <= d1: side = "LONG"
        else: continue
        i = int(EIDX[coin][j])
        g, _n, reason, ei = exit_race(coin, i, side, bars=24, win=1.5, lose=1.0)
        SIG6.append({"coin": coin, "entry_ts": int(d["t"][i]),
            "exit_ts": int(d["t"][ei]), "entry_px": float(c[i]), "side": side,
            "kind": "race24h", "reason": reason, "pnl_gross": g,
            "strength": abs(m), "entry_idx": i, "exit_idx": ei})
print(f"S6 signals: {len(SIG6)}", flush=True)
run_strategy("s6_mom24_fade", SIG6)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
print("Stage 2 (S2/S3/S7/S4/S6) done.", flush=True)

# ------------------------------------------------------------- S5 triple sweep
print("S5: triple-sweep fade, same-hour arm, category triples (15m) ...", flush=True)
M15 = {}
for coin in COINS:
    M15[coin] = load_15m(coin)
def sweep_events(coin):
    d = M15[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    hi20 = h.rolling(20).max().shift(1); lo20 = l.rolling(20).min().shift(1)
    lows = ((l < lo20) & (c > lo20)).to_numpy()
    highs = ((h > hi20) & (c < hi20)).to_numpy()
    return {"long": np.where(lows)[0], "short": np.where(highs)[0]}  # fade direction
def race_15m(coin, i, side, bars=96, win=1.5, lose=1.0):
    d = M15[coin]; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    up = entry*(1+win/100) if direction == 1 else entry*(1+lose/100)
    dn = entry*(1-lose/100) if direction == 1 else entry*(1-win/100)
    for j in range(1, bars+1):
        k = i+j
        if k >= len(d["c"]): break
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hu, hd = hi >= up, lo <= dn
        if hu and hd:
            g = (win if abs(o-up) < abs(o-dn) else -lose) if direction == 1 else \
                (-lose if abs(o-up) < abs(o-dn) else win)
            return g, "WIN" if g > 0 else "LOSS", k
        if hu:
            g = win if direction == 1 else -lose
            return g, "WIN" if g > 0 else "LOSS", k
        if hd:
            g = -lose if direction == 1 else win
            return g, "WIN" if g > 0 else "LOSS", k
    return 0.0, "TIMEOUT", min(i+bars, len(d["c"])-1)
SIG5 = []
SW = {coin: sweep_events(coin) for coin in COINS}
t0, t1 = ms(START), ms(LAST_ENTRY)
for triple in TRIPLES:
    for fade in ("long", "short"):
        ev = [SW[c][fade] for c in triple]
        # restrict coin0 events to window
        times0 = M15[triple[0]]["t"]
        seen = set()
        for a in ev[0]:
            if not (t0 <= times0[a] <= t1): continue
            if a+96 >= len(M15[triple[0]]["c"]): continue
            lasts = []
            ok = True
            for ci in range(3):
                arr = ev[ci]
                lo = np.searchsorted(arr, a); hi = np.searchsorted(arr, a+12)
                if hi <= lo: ok = False; break
                lasts.append(int(arr[hi-1]))
            if not ok: continue
            if max(lasts) - min(lasts) > 3: continue  # same-hour arm only
            key = tuple(lasts)
            if key in seen: continue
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
del SW
# NOTE: M15 stays loaded for S10, then freed.

# ------------------------------------------------------------- S10 Kitron 15m fade
print("S10: Kitron 15-min mean reversion, fade every bar ...", flush=True)
master_t = M15["BTC"]["t"]
j0 = int(np.searchsorted(master_t, t0)); j1 = int(np.searchsorted(master_t, ms(datetime(2026,11,26,tzinfo=UTC))))
# per-coin log returns aligned to master grid (timestamps identical across coins)
RETS = {}
for coin in COINS:
    c = M15[coin]["c"]
    idx = np.searchsorted(M15[coin]["t"], master_t)
    idx = np.clip(idx, 0, len(c)-1)
    cc = c[idx]
    RETS[coin] = np.log(cc[1:]/cc[:-1])  # RETS[j] = return of bar j+1 vs j
    # align: bar index b (master) return r[b] = log(c[b]/c[b-1]); use RETS shifted
# trade at bar b uses prev return r[b-1], holds bar b: pnl = -sign(r[b-1]) * r[b]
cash = 1.0
tr_pnl = []  # (master_idx, coin_idx, pnl_net_pct)
tr_coin = []
eq_curve10 = []
cur_day = datetime(2025,7,1,tzinfo=UTC)
n_tr = 0; n_win = 0
stop_early = False; stop_bar = None
for b in range(j0+1, j1):
    # snapshot midnights
    while cur_day is not None and ms(cur_day) <= int(master_t[b]):
        eq_curve10.append((cur_day.isoformat(), cash))
        cur_day = cur_day + timedelta(days=1)
        if cur_day > datetime(2026,11,26,tzinfo=UTC): cur_day = None
    prev = np.array([RETS[coin][b-2] if b-2 >= 0 else 0.0 for coin in COINS])  # r[b-1]
    nxt = np.array([RETS[coin][b-1] for coin in COINS])  # r[b]
    mp = max_pos(cash)
    order = np.argsort(-np.abs(prev))[:mp]
    tot = 0.0
    for ci in order:
        if prev[ci] == 0 or np.isnan(prev[ci]) or np.isnan(nxt[ci]): continue
        pnl_g = -np.sign(prev[ci])*nxt[ci]*100
        pnl_n = pnl_g - FEE
        tot += 0.10 * pnl_n/100
        tr_pnl.append(pnl_n); tr_coin.append(ci); n_tr += 1
        if pnl_n > 0: n_win += 1
    cash *= (1 + tot)
    if cash < 1e-4:
        print(f"  S10 capital < $0.0001 at bar {b} "
              f"({datetime.fromtimestamp(master_t[b]/1000, UTC):%Y-%m-%d}); stopping.", flush=True)
        stop_early = True; stop_bar = b; break
eqs = np.array([e for _, e in eq_curve10]) if eq_curve10 else np.array([1.0])
peak = np.maximum.accumulate(eqs)
dd10 = float(np.max((peak-eqs)/peak)*100) if len(eqs) else 0.0
# gross capital: same fills without fee (recompute quickly from stored pnls:
# gross pnl = net pnl + FEE; but sizes compound differently — approximate by
# replaying with gross pnls in the same order is not stored per timestamp;
# instead report gross as sum-based estimate: rerun is cheap enough? No —
# store per-trade gross in tr_pnl_gross below is not kept. Use net-based
# approximation flag: gross computed from mean gross pnl per trade applied
# to the same trade count with same sizing path is invalid; so compute the
# gross run by re-running the loop with fee=0 only if net run took <60s.
# Simpler honest approach: gross final = cash path with fee added back per
# trade at 10% size is path-dependent; we re-run the loop with FEE=0.
cash_g = 1.0
gross_end = (stop_bar + 1) if stop_early else j1
for b in range(j0+1, gross_end):
    prev = np.array([RETS[coin][b-2] if b-2 >= 0 else 0.0 for coin in COINS])
    nxt = np.array([RETS[coin][b-1] for coin in COINS])
    mp = max_pos(cash_g)
    order = np.argsort(-np.abs(prev))[:mp]
    tot = 0.0
    for ci in order:
        if prev[ci] == 0 or np.isnan(prev[ci]) or np.isnan(nxt[ci]): continue
        pnl_g = -np.sign(prev[ci])*nxt[ci]*100
        tot += 0.10 * pnl_g/100
    cash_g *= (1 + tot)
    if cash_g < 1e-4: break
SUM["s10_kitron"] = {"n": n_tr, "wins": n_win,
    "win_rate": n_win/n_tr if n_tr else 0.0, "max_dd_pct": dd10,
    "skipped": 0, "final_net": float(cash), "final_gross": float(cash_g),
    "mean_pnl_net_pct": float(np.mean(tr_pnl)) if tr_pnl else 0.0,
    "equity_curve": eq_curve10, "stopped_early": stop_early}
np.savez_compressed(os.path.join(OUT, "trades_s10_kitron.npz"),
    pnl_net_pct=np.array(tr_pnl), coin_idx=np.array(tr_coin))
with open(os.path.join(OUT, "equity_s10_kitron.csv"), "w") as fh:
    fh.write("date,equity_net\n")
    for dt, eq in eq_curve10: fh.write(f"{dt},{eq:.6f}\n")
print(f"[s10_kitron] n={n_tr} win={n_win/n_tr if n_tr else 0:.1%} final_net=${cash:.4f} "
      f"final_gross=${cash_g:.4f} maxDD={dd10:.1f}%", flush=True)
json.dump(SUM, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
del M15, RETS
print("All stages done.", flush=True)
