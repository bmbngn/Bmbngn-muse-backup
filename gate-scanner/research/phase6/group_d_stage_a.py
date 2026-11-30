#!/usr/bin/env python3
"""Phase 6 group D — stage A: per-coin base quantities, cached to disk.
For each of the 24 coins, on the 3-slot/day grid (04:15/13:15/21:00 WIB):
  * slot entry bars (last CLOSED 1h bar as of the slot: 20:00/05:00/13:00 UTC),
  * 10 scanner ML features at slot bars,
  * monthly ensemble (XGB+LGBM+LogReg soft vote) p_long, monthly expanding
    refits, purge 48h, walk-forward accuracy gate on the previous month,
  * downside-rank LogReg p_down + train p10/p90 cutoffs (same refit rule),
  * monthly S/R anchor as-of the slot (gate_scan.monthly_levels logic on
    monthly OHLC built from 1h bars up to the entry bar): N, kind, level,
    anchored VWAP, monthly bias,
  * Log-HAR (250-day rolling) forecast sigma for the coin-day + top-quartile
    flag vs trailing-90-day forecast distribution,
  * S4 channel-breakout fade signal times, S5 triple-sweep signal times.
Paper only. Run: venv python group_d_stage_a.py [COIN ...]
"""
import glob, io, json, math, os, sys, zipfile
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bakeoff as B  # noqa: E402  (loads 1h, daily feats, VOL, MKT)
import gate_scan as g  # noqa: E402
import channel_test as ct  # noqa: E402
from har_util import daily_rv15_from_15m, loghar_forecasts  # noqa: E402

UTC = timezone.utc
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)
FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo", "ret5",
           "ret1", "vol_ratio", "atr_ratio"]
COINS = B.COINS
START_WIB = datetime(2025, 7, 1, tzinfo=UTC)  # WIB date >= 2025-07-01
WARM_WIB = datetime(2024, 9, 1, tzinfo=UTC)
LAST_WIB = datetime(2026, 11, 24, tzinfo=UTC)
MS = 1000


def ms(dt):
    return int(dt.timestamp() * 1000)


def slot_rows(coin):
    """Slot rows from WIB 2024-09-01 to 2026-11-24. Returns dict of arrays.
    Slot (WIB date W, 04:15) = UTC (W-1) 21:15, entry bar (W-1) 20:00 UTC.
    Slot (W, 13:15) = UTC W 06:15, entry bar W 05:00 UTC.
    Slot (W, 21:00) = UTC W 14:00, entry bar W 13:00 UTC.
    Entry bar = last 1h bar CLOSED as of the slot."""
    t = B.H1[coin]["t"]
    rows = []  # (slot_utc_dt, entry_bar_idx)
    d = WARM_WIB
    while d <= LAST_WIB:
        for utc_dt, bar_hour in (
                (d - timedelta(days=1) + timedelta(hours=21, minutes=15), 20),
                (d + timedelta(hours=6, minutes=15), 5),
                (d + timedelta(hours=14), 13)):
            bar_dt = utc_dt.replace(minute=0, second=0, microsecond=0)
            # bar open time: 20:00 on (W-1), 05:00 / 13:00 on W
            bar_dt = bar_dt.replace(hour=bar_hour)
            i = int(np.searchsorted(t, ms(bar_dt)))
            if i < len(t) and t[i] == ms(bar_dt):
                rows.append((utc_dt, i))
        d += timedelta(days=1)
    slot_utc = np.array([ms(r[0]) for r in rows], dtype=np.int64)
    entry_idx = np.array([r[1] for r in rows], dtype=np.int64)
    wib_date = np.array([(datetime.fromtimestamp(s / 1000, UTC)
                          + timedelta(hours=7)).date().isoformat()
                         for s in slot_utc])
    utc_date = np.array([datetime.fromtimestamp(s / 1000, UTC).date().isoformat()
                         for s in slot_utc])
    bar_date = np.array([datetime.fromtimestamp(int(B.H1[coin]["t"][i]) / 1000,
                                                UTC).date().isoformat()
                         for i in entry_idx])
    return {"slot_utc": slot_utc, "entry_idx": entry_idx,
            "wib_date": wib_date, "utc_date": utc_date, "bar_date": bar_date}


def monthly_starts():
    out = []
    d = datetime(2025, 7, 1, tzinfo=UTC)
    while d <= datetime(2026, 11, 1, tzinfo=UTC):
        out.append(d)
        d = (d.replace(day=1) + timedelta(days=32)).replace(day=1)
    return out


MONTHS = monthly_starts()


def make_models():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    import xgboost as xgb
    import lightgbm as lgb
    return [
        ("xgb", lambda: xgb.XGBClassifier(n_estimators=120, max_depth=3,
         learning_rate=0.08, subsample=0.9, eval_metric="logloss", n_jobs=2)),
        ("lgb", lambda: lgb.LGBMClassifier(n_estimators=120, max_depth=3,
         learning_rate=0.08, subsample=0.9, verbose=-1, n_jobs=2)),
        ("logreg", lambda: make_pipeline(StandardScaler(),
         LogisticRegression(max_iter=500, C=0.5))),
    ]


def ens_fit_predict(models, Xtr, ytr, Xte):
    ps, fitted = [], []
    for _n, make in models:
        m = make()
        m.fit(Xtr, ytr)
        fitted.append(m)
        ps.append(m.predict_proba(Xte)[:, 1])
    return np.mean(ps, axis=0), fitted


def ens_predict(fitted, Xte):
    return np.mean([m.predict_proba(Xte)[:, 1] for m in fitted], axis=0)


def compute_anchor(coin, entry_idx):
    """Monthly S/R anchor as-of each slot row. Returns (N, kind_code, lvl,
    vwap, bias_code) arrays. kind: 0 none, 1 S, 2 R. bias: 0 NEUTRAL,
    1 LONG, -1 SHORT. Mirrors gate_scan.scan_contract S/R + anchor logic,
    with monthly OHLC built from 1h bars up to the entry bar only."""
    d = B.H1[coin]
    t, o, h, l, c, v = d["t"], d["o"], d["h"], d["l"], d["c"], d["v"]
    n = len(t)
    # month key per bar (UTC year, month)
    dt = pd.to_datetime(t, unit="ms", utc=True)
    ym = dt.year * 12 + (dt.month - 1)
    months = np.unique(ym)
    mpos = {m: k for k, m in enumerate(months)}
    # running (within-month) high/low, close-as-of per bar
    df = pd.DataFrame({"ym": ym, "h": h, "l": l, "c": c})
    df["run_h"] = df.groupby("ym")["h"].cummax()
    df["run_l"] = df.groupby("ym")["l"].cummin()
    run_h, run_l = df["run_h"].to_numpy(), df["run_l"].to_numpy()
    # month bar ranges
    m_start, m_end = {}, {}
    for m in months:
        idx = np.where(ym == m)[0]
        m_start[m], m_end[m] = int(idx[0]), int(idx[-1]) + 1
    nslots = len(entry_idx)
    # per-slot month H/L as-of (nslots x nmonths), NaN where month not started
    Hm = np.full((nslots, len(months)), np.nan)
    Lm = np.full((nslots, len(months)), np.nan)
    for k, m in enumerate(months):
        a, b = m_start[m], m_end[m]
        j = np.clip(entry_idx, a, b - 1)
        started = entry_idx >= a
        Hm[started, k] = run_h[j[started]]
        Lm[started, k] = run_l[j[started]]
    # levels per slot row: swing months (needs prev+next month present)
    lvl_kind, lvl_price = [], []  # per row lists
    for r in range(nslots):
        ks = np.where(~np.isnan(Hm[r]))[0]
        kinds, prices = [], []
        for pos in range(1, len(ks) - 1):
            k0, k1, k2 = ks[pos - 1], ks[pos], ks[pos + 1]
            if Hm[r, k1] > Hm[r, k0] and Hm[r, k1] > Hm[r, k2]:
                kinds.append(2)
                prices.append(float(Hm[r, k1]))
            if Lm[r, k1] < Lm[r, k0] and Lm[r, k1] < Lm[r, k2]:
                kinds.append(1)
                prices.append(float(Lm[r, k1]))
        lvl_kind.append(kinds)
        lvl_price.append(prices)
    # distinct levels across all rows -> touch index arrays
    distinct = {}
    for kinds, prices in zip(lvl_kind, lvl_price):
        for kd, pr in zip(kinds, prices):
            distinct[(kd, round(pr, 10))] = pr
    touch_last = {}  # (kind, price) -> last-touch bar idx per slot row
    for (kd, prk), pr in distinct.items():
        touch = np.where((l <= pr * 1.0035) & (h >= pr * 0.9965))[0]
        pos = np.searchsorted(touch, entry_idx, side="right") - 1
        last = np.where(pos >= 0, touch[np.maximum(pos, 0)], -1)
        touch_last[(kd, prk)] = last
    # anchored VWAP cumsums
    tp = (h + l + c) / 3.0
    cum_tpv = np.cumsum(tp * v)
    cum_v = np.cumsum(v)

    def vwap(a, b):
        # VWAP over bars [a, b] inclusive
        tv = cum_tpv[b] - (cum_tpv[a - 1] if a > 0 else 0.0)
        vv = cum_v[b] - (cum_v[a - 1] if a > 0 else 0.0)
        return float(tv / vv) if vv else float(c[b])

    N = np.full(nslots, 1000, dtype=np.int64)
    K = np.zeros(nslots, dtype=np.int64)
    LV = np.full(nslots, np.nan)
    VW = np.zeros(nslots)
    BIAS = np.zeros(nslots, dtype=np.int64)
    for r in range(nslots):
        i = int(entry_idx[r])
        price = float(c[i])
        best_n, best_k, best_p, best_tb = 1001, 0, np.nan, -1
        for kd, pr in zip(lvl_kind[r], lvl_price[r]):
            last = int(touch_last[(kd, round(pr, 10))][r])
            if last < 0 or last < i - 999:
                continue
            nn = max(3, i - last)
            if nn < best_n:
                best_n, best_k, best_p, best_tb = nn, kd, pr, last
        if best_k:
            N[r], K[r], LV[r] = best_n, best_k, best_p
            VW[r] = vwap(best_tb, i)
            if (best_k == 1 and price >= best_p) or (best_k == 2 and price > best_p):
                BIAS[r] = 1
            else:
                BIAS[r] = -1
        else:
            VW[r] = vwap(max(0, i - 999), i)
            BIAS[r] = 0
    return N, K, LV, VW, BIAS


def main():
    coins = sys.argv[1:] or COINS
    for coin in coins:
        out_path = os.path.join(CACHE, f"{coin}.npz")
        if os.path.exists(out_path):
            print(f"[{coin}] cache exists, skip", flush=True)
            continue
        print(f"[{coin}] slots ...", flush=True)
        S = slot_rows(coin)
        ei = S["entry_idx"]
        n = len(ei)
        # features at slot bars
        F = B.hourly_features(coin).iloc[ei].reset_index(drop=True)
        Xall = F[FEATS10].to_numpy(dtype=float)
        close = B.H1[coin]["c"][ei]
        rsi = F["rsi"].to_numpy(dtype=float)
        atr_pct = F["atr_pct"].to_numpy(dtype=float)
        ret30 = F["ret30"].to_numpy(dtype=float)

        def y_next(j):
            i = int(ei[j])
            return 1 if B.H1[coin]["c"][i + 24] > B.H1[coin]["c"][i] else 0

        def big_down(j):
            i = int(ei[j])
            return 1 if B.H1[coin]["c"][i + 24] / B.H1[coin]["c"][i] - 1 <= -0.03 else 0

        slot_dt = pd.to_datetime(S["slot_utc"], unit="ms", utc=True)
        p_long = np.full(n, np.nan)
        ml_ok = np.zeros(n, dtype=bool)
        p_down = np.full(n, np.nan)
        down_lo = np.full(n, np.nan)
        down_hi = np.full(n, np.nan)
        # June 2025 gate model (train < 2025-06-01, eval June slot rows)
        jun = [j for j in range(n)
               if datetime(2025, 6, 1, tzinfo=UTC) <= slot_dt[j]
               < datetime(2025, 7, 1, tzinfo=UTC)]
        wtr = [j for j in range(n) if slot_dt[j] < datetime(2025, 6, 1, tzinfo=UTC)
               and not np.isnan(Xall[j]).any()]
        prev_fitted, prev_js = None, None
        if wtr and jun:
            _, prev_fitted = ens_fit_predict(make_models(), Xall[wtr],
                np.array([y_next(j) for j in wtr]), Xall[jun])
            prev_js = jun
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        for mstart in MONTHS:
            mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
            js = [j for j in range(n) if mstart <= slot_dt[j] < mend]
            if not js:
                continue
            ok = True
            if prev_fitted is not None and prev_js:
                pp = ens_predict(prev_fitted, Xall[prev_js])
                yp = np.array([y_next(j) for j in prev_js])
                ok = float(np.mean((pp > 0.5).astype(int) == yp)) >= 0.50
            tr = [j for j in range(n)
                  if slot_dt[j] < mstart - timedelta(days=2)
                  and not np.isnan(Xall[j]).any()]
            Xtr = Xall[tr]
            ytr = np.array([y_next(j) for j in tr])
            _, fitted = ens_fit_predict(make_models(), Xtr, ytr, Xall[js])
            p_long[js] = ens_predict(fitted, Xall[js])
            ml_ok[js] = ok
            prev_fitted, prev_js = fitted, js
            # downside-rank LogReg, same refit rule
            if len(tr) >= 100:
                mdl = make_pipeline(StandardScaler(),
                                    LogisticRegression(max_iter=500, C=1.0))
                mdl.fit(Xtr, np.array([big_down(j) for j in tr]))
                ptr = mdl.predict_proba(Xtr)[:, 1]
                lo, hi = float(np.percentile(ptr, 10)), float(np.percentile(ptr, 90))
                jj = [j for j in js if not np.isnan(Xall[j]).any()]
                p_down[jj] = mdl.predict_proba(Xall[jj])[:, 1]
                down_lo[jj] = lo
                down_hi[jj] = hi
        print(f"[{coin}] ML/downside done "
              f"(p_long nan={int(np.isnan(p_long).sum())}, "
              f"ml_ok months={int(ml_ok.sum())}/{n})", flush=True)
        # anchor
        print(f"[{coin}] anchor ...", flush=True)
        N, K, LV, VW, BIAS = compute_anchor(coin, ei)
        fresh = ((N <= 168) & (K != 0)).sum()
        print(f"[{coin}] anchor done: fresh-anchor rows={fresh}/{n}", flush=True)
        # HAR (250-day Log-HAR on 15m RV)
        print(f"[{coin}] HAR ...", flush=True)
        m15 = B.load_15m(coin)
        drv = daily_rv15_from_15m(m15)
        # S5 sweep events (15m, fade direction): cached as bar indices; the
        # triple assembly runs in stage B.
        h15 = pd.Series(m15["h"]); l15 = pd.Series(m15["l"]); c15 = pd.Series(m15["c"])
        hi20 = h15.rolling(20).max().shift(1); lo20 = l15.rolling(20).min().shift(1)
        s5ev_long = np.where(((l15 < lo20) & (c15 > lo20)).to_numpy())[0].astype(np.int64)
        s5ev_short = np.where(((h15 > hi20) & (c15 < hi20)).to_numpy())[0].astype(np.int64)
        m15_t = m15["t"].astype(np.int64)
        del m15
        fidx, fval = loghar_forecasts(drv["rv"].values, window=250)
        fdates = drv.index[fidx]
        fmap = {d.date().isoformat(): float(v) for d, v in zip(fdates, fval)}
        farr = np.array([fmap.get(d, np.nan) for d in S["bar_date"]])
        fhist = pd.Series(fval, index=pd.to_datetime(fdates))
        har_topq = np.zeros(n, dtype=bool)
        for r in range(n):
            d0 = pd.to_datetime(S["bar_date"][r])
            hist = fhist[(fhist.index < d0) & (fhist.index >= d0 - pd.Timedelta(days=90))]
            if len(hist) >= 30 and not np.isnan(farr[r]):
                har_topq[r] = farr[r] >= np.percentile(hist.values, 75)
        print(f"[{coin}] HAR done: forecasts={len(fval)}, topq rows="
              f"{int(har_topq.sum())}/{n}", flush=True)
        # S4 pattern signals
        print(f"[{coin}] S4 ...", flush=True)
        d1 = B.H1[coin]
        df1 = pd.DataFrame({"o": d1["o"], "h": d1["h"], "l": d1["l"],
                            "c": d1["c"], "v": d1["v"]})
        _ch, _tch, bos = ct.detect(df1, "1h")
        s4_long = np.array([int(d1["t"][int(bo["bar"])]) + 3600 * 1000
                            for bo in bos if bo["dir"] == -1], dtype=np.int64)
        s4_short = np.array([int(d1["t"][int(bo["bar"])]) + 3600 * 1000
                             for bo in bos if bo["dir"] == 1], dtype=np.int64)
        print(f"[{coin}] S4 done: breakouts={len(bos)}", flush=True)
        np.savez_compressed(out_path,
            slot_utc=S["slot_utc"], entry_idx=ei, close=close, rsi=rsi,
            atr_pct=atr_pct, ret30=ret30, p_long=p_long, ml_ok=ml_ok,
            p_down=p_down, down_lo=down_lo, down_hi=down_hi,
            anchor_N=N, anchor_K=K, anchor_LV=LV, anchor_VW=VW, bias=BIAS,
            har_sigma=farr, har_topq=har_topq,
            s4_long=np.sort(s4_long), s4_short=np.sort(s4_short),
            s5ev_long=s5ev_long, s5ev_short=s5ev_short, m15_t=m15_t)
        print(f"[{coin}] cached -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
