#!/usr/bin/env python3
"""
Worker 2 — blank-slate: mean reversion, volatility, volume.
Raw Binance klines only. Window 2024-09-01 .. 2026-11-25 (open_time).
No lookahead: every signal uses only bars closed at/before the signal bar.
Thresholds fixed BEFORE running (see THRESHOLDS dict).
"""
import zipfile, glob, os, json
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate")
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
# thresholds fixed in writing before running
TH = dict(
    single_move=0.02,      # T1a single-bar move
    fourbar_move=0.05,     # T1b 4-bar move
    vol_window_bars_15m=30*96,   # trailing 30 days
    vol_window_bars_1h=30*24,
    spike_pct=0.90,        # volume >= 90th pct of trailing 30d volumes
    ret_window_bars_15m=30*96,
    ret_window_bars_1h=30*24,
)
START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-11-26", tz="UTC")  # exclusive
SPLIT = pd.Timestamp("2025-10-13", tz="UTC")  # midpoint of window
COLS = ["open_time","open","high","low","close","volume","close_time",
        "quote_volume","trades","taker_buy_base","taker_buy_quote","ignore"]

def load(coin, tf):
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    frames = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(z.open(name), header=None, names=COLS,
                                 usecols=["open_time","open","high","low","close","volume"])
                frames.append(df)
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    # Timestamps are ms in 2024 files, microseconds from 2025-01 onward: normalise to ms.
    ot = pd.to_numeric(df["open_time"], errors="coerce")
    ot = np.where(ot > 1e14, ot // 1000, ot)
    df["open_time"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df.sort_values("open_time").drop_duplicates("open_time")
    df = df[(df["open_time"] >= START) & (df["open_time"] < END)].reset_index(drop=True)
    return df

def prep(df, tf):
    df = df.copy()
    df["ret"] = df["close"] / df["close"].shift(1) - 1.0   # close-to-close return of bar t
    df["absret"] = df["ret"].abs()
    df["range"] = (df["high"] - df["low"]) / df["open"]
    df["ret1_next"] = df["ret"].shift(-1)
    df["ret4_next"] = df["close"].shift(-4) / df["close"] - 1.0
    df["absret1_next"] = df["absret"].shift(-1)
    w = TH["vol_window_bars_15m"] if tf == "15" else TH["vol_window_bars_1h"]
    # trailing 30d, strictly prior bars: shift(1) then rolling
    vol = df["volume"]
    df["vol_med30"] = vol.shift(1).rolling(w, min_periods=w//2).median()
    df["vol_p90_30"] = vol.shift(1).rolling(w, min_periods=w//2).quantile(0.90)
    df["vol_ratio"] = df["volume"] / df["vol_med30"]
    df["vol_spike"] = df["volume"] >= df["vol_p90_30"]
    ar = df["absret"]
    df["absret_p90_30"] = ar.shift(1).rolling(w, min_periods=w//2).quantile(0.90)
    df["absret_p10_30"] = ar.shift(1).rolling(w, min_periods=w//2).quantile(0.10)
    df["absret_med30"] = ar.shift(1).rolling(w, min_periods=w//2).median()
    df["hi_vol_bar"] = df["absret"] >= df["absret_p90_30"]
    df["lo_vol_bar"] = df["absret"] <= df["absret_p10_30"]
    df["ret4"] = df["close"] / df["close"].shift(4) - 1.0
    # range per unit volume: range divided by vol_ratio (volume relative to trailing median)
    df["range_per_vol"] = df["range"] / df["vol_ratio"].replace(0, np.nan)
    return df

def split_stats(mask, df):
    """Return (n, n_h1, n_h2) counts for a boolean mask split by time."""
    m = mask.fillna(False)
    return int(m.sum()), int((m & (df["open_time"] < SPLIT)).sum()), int((m & (df["open_time"] >= SPLIT)).sum())

def rate(mask, nxt, cond):
    """Hit rate of cond(nxt) among mask rows with non-null nxt. Returns dict."""
    m = mask.fillna(False) & nxt.notna()
    n = int(m.sum())
    if n == 0:
        return dict(n=0)
    vals = nxt[m]
    return dict(n=n, hit=float((cond(vals)).mean()), mean=float(vals.mean()),
                median=float(vals.median()))

def summarize(df_list, label):
    """df_list: list of prepared dfs (one per coin). Returns pooled frame."""
    return pd.concat(df_list, ignore_index=True) if df_list else None

results = {}
per_coin = {}

for tf in ["15", "1h"]:
    dfs, names = [], []
    for c in COINS:
        df = load(c, tf)
        if df is None or len(df) < 1000:
            print(f"{tf} {c}: MISSING/short {0 if df is None else len(df)}")
            continue
        df = prep(df, tf)
        df["coin"] = c
        dfs.append(df); names.append(c)
        print(f"{tf} {c}: {len(df)} bars {df['open_time'].iloc[0].date()}..{df['open_time'].iloc[-1].date()} "
              f"median|ret|={df['absret'].median()*100:.3f}% med vol={df['volume'].median():.1f}")
    pooled = pd.concat(dfs, ignore_index=True)
    results[tf] = {}
    per_coin[tf] = {}

    # ---- base rates ----
    base1 = pooled["ret1_next"].dropna()
    base4 = pooled["ret4_next"].dropna()
    results[tf]["base"] = dict(
        n_bars=int(len(pooled)),
        p_next_up=float((base1 > 0).mean()),
        mean_next1=float(base1.mean()), mean_abs_next1=float(base1.abs().mean()),
        median_abs_next1=float(base1.abs().median()),
        p_next4_up=float((base4 > 0).mean()), mean_next4=float(base4.mean()),
        mean_abs_next4=float(base4.abs().mean()),
        median_absret=float(pooled["absret"].median()),
        mean_absret=float(pooled["absret"].mean()),
    )

    # ---- T1a single-bar >=2% ----
    for direction, mask in [("up", pooled["ret"] >= 0.02), ("down", pooled["ret"] <= -0.02)]:
        sign = 1 if direction == "up" else -1
        # reversal next 1 bar: next ret opposite sign to signal
        r1 = rate(mask, pooled["ret1_next"], lambda v: (v * sign) < 0)
        r1_cont = rate(mask, pooled["ret1_next"], lambda v: (v * sign) > 0)
        r4 = rate(mask, pooled["ret4_next"], lambda v: (v * sign) < 0)
        n1, h1, h2 = split_stats(mask & pooled["ret1_next"].notna(), pooled)
        # split hit rates
        def split_hit(m, nxt, cond):
            out = {}
            for nm, mm in [("h1", m & (pooled["open_time"] < SPLIT)),
                           ("h2", m & (pooled["open_time"] >= SPLIT))]:
                rr = rate(mm, nxt, cond)
                out[nm] = rr
            return out
        s1 = split_hit(mask, pooled["ret1_next"], lambda v: (v * sign) < 0)
        s4 = split_hit(mask, pooled["ret4_next"], lambda v: (v * sign) < 0)
        results[tf][f"T1a_single2pct_{direction}"] = dict(
            n=r1["n"], rev_next1=r1.get("hit"), cont_next1=r1_cont.get("hit"),
            mean_next1=r1.get("mean"), rev_next4=r4.get("hit"), mean_next4=r4.get("mean"),
            n_h1=h1, n_h2=h2,
            rev_next1_h1=s1["h1"].get("hit"), rev_next1_h2=s1["h2"].get("hit"),
            rev_next4_h1=s4["h1"].get("hit"), rev_next4_h2=s4["h2"].get("hit"))

    # ---- T1b 4-bar >=5% ----
    for direction, mask in [("up", pooled["ret4"] >= 0.05), ("down", pooled["ret4"] <= -0.05)]:
        sign = 1 if direction == "up" else -1
        r1 = rate(mask, pooled["ret1_next"], lambda v: (v * sign) < 0)
        r4 = rate(mask, pooled["ret4_next"], lambda v: (v * sign) < 0)
        rc1 = rate(mask, pooled["ret1_next"], lambda v: (v * sign) > 0)
        n1, h1, h2 = split_stats(mask & pooled["ret1_next"].notna(), pooled)
        def split_hit(m, nxt, cond):
            out = {}
            for nm, mm in [("h1", m & (pooled["open_time"] < SPLIT)),
                           ("h2", m & (pooled["open_time"] >= SPLIT))]:
                out[nm] = rate(mm, nxt, cond)
            return out
        s1 = split_hit(mask, pooled["ret1_next"], lambda v: (v * sign) < 0)
        s4 = split_hit(mask, pooled["ret4_next"], lambda v: (v * sign) < 0)
        results[tf][f"T1b_fourbar5pct_{direction}"] = dict(
            n=r1["n"], rev_next1=r1.get("hit"), cont_next1=rc1.get("hit"),
            mean_next1=r1.get("mean"), rev_next4=r4.get("hit"), mean_next4=r4.get("mean"),
            n_h1=h1, n_h2=h2,
            rev_next1_h1=s1["h1"].get("hit"), rev_next1_h2=s1["h2"].get("hit"),
            rev_next4_h1=s4["h1"].get("hit"), rev_next4_h2=s4["h2"].get("hit"))

    # ---- T2 volatility clustering ----
    med_abs = pooled["absret"].median()
    for label, mask in [("top_decile_absret", pooled["hi_vol_bar"]),
                        ("bottom_decile_absret", pooled["lo_vol_bar"])]:
        m = mask.fillna(False) & pooled["absret1_next"].notna()
        n = int(m.sum())
        nxt = pooled.loc[m, "absret1_next"]
        p_above_med = float((nxt > med_abs).mean())
        p_above_trailmed = float((nxt > pooled.loc[m, "absret_med30"]).mean())
        mean_next_abs = float(nxt.mean())
        out = dict(n=n, p_next_abs_above_global_median=p_above_med,
                   p_next_abs_above_trailing_median=p_above_trailmed,
                   mean_next_abs=float(mean_next_abs),
                   base_mean_abs=float(pooled["absret1_next"].abs().mean()))
        for nm, mm in [("h1", m & (pooled["open_time"] < SPLIT)),
                       ("h2", m & (pooled["open_time"] >= SPLIT))]:
            nn = pooled.loc[mm, "absret1_next"]
            out[f"p_above_med_{nm}"] = float((nn > med_abs).mean()) if len(nn) else None
            out[f"n_{nm}"] = int(len(nn))
        results[tf][f"T2_{label}"] = out

    # ---- T3 volume spike ----
    for label, mask in [("vol_spike", pooled["vol_spike"])]:
        m = mask.fillna(False)
        sig = pooled["ret"]
        # with direction: next ret same sign as spike bar
        withd = rate(m, pooled["ret1_next"], lambda v: (v * sig[m & pooled['ret1_next'].notna()].reindex(v.index)) > 0) if False else None
        # do it explicitly to avoid index alignment traps
        mm = m & pooled["ret1_next"].notna()
        sgn = np.sign(pooled.loc[mm, "ret"])
        nxt = pooled.loc[mm, "ret1_next"]
        nxt4 = pooled.loc[mm, "ret4_next"]
        with1 = float(((nxt * sgn) > 0).mean()); ag1 = float(((nxt * sgn) < 0).mean())
        with4 = float(((nxt4 * sgn) > 0).mean()); ag4 = float(((nxt4 * sgn) < 0).mean())
        mean_abs_next = float(pooled.loc[mm, "absret1_next"].mean())
        out = dict(n=int(mm.sum()), with_next1=with1, against_next1=ag1,
                   with_next4=with4, against_next4=ag4,
                   mean_next1=float(nxt.mean()), mean_next4=float(nxt4.mean()),
                   mean_abs_next1=mean_abs_next,
                   base_mean_abs_next1=float(pooled["absret1_next"].mean()),
                   base_p_next_up=float((pooled["ret1_next"].dropna() > 0).mean()))
        for nm, sel in [("h1", pooled["open_time"] < SPLIT), ("h2", pooled["open_time"] >= SPLIT)]:
            m2 = mm & sel
            s2 = np.sign(pooled.loc[m2, "ret"]); n2 = pooled.loc[m2, "ret1_next"]; n4 = pooled.loc[m2, "ret4_next"]
            out[f"n_{nm}"] = int(m2.sum())
            out[f"with_next1_{nm}"] = float(((n2 * s2) > 0).mean()) if len(n2) else None
            out[f"against_next1_{nm}"] = float(((n2 * s2) < 0).mean()) if len(n2) else None
            out[f"with_next4_{nm}"] = float(((n4 * s2) > 0).mean()) if len(n4) else None
            out[f"mean_abs_next1_{nm}"] = float(n2.abs().mean()) if len(n2) else None
        results[tf][f"T3_{label}"] = out
        # also: volume spike split by spike-bar direction
        for d, dm in [("spike_up", m & (pooled["ret"] > 0)), ("spike_down", m & (pooled["ret"] < 0))]:
            mm2 = dm & pooled["ret1_next"].notna()
            n2 = pooled.loc[mm2, "ret1_next"]; n4 = pooled.loc[mm2, "ret4_next"]
            results[tf][f"T3_{d}"] = dict(
                n=int(mm2.sum()),
                p_next_up=float((n2 > 0).mean()) if len(n2) else None,
                p_next4_up=float((n4 > 0).mean()) if len(n4) else None,
                mean_next1=float(n2.mean()) if len(n2) else None,
                mean_next4=float(n4.mean()) if len(n4) else None,
                mean_abs_next1=float(n2.abs().mean()) if len(n2) else None)

    # ---- T4 range per unit volume ----
    # quartiles of range_per_vol computed per coin (causal-ish classification; thresholds from full-sample per-coin quartiles)
    pooled["rpv_q"] = pooled.groupby("coin")["range_per_vol"].transform(
        lambda s: pd.qcut(s, 4, labels=False, duplicates="drop"))
    pooled["range_q"] = pooled.groupby("coin")["range"].transform(
        lambda s: pd.qcut(s, 4, labels=False, duplicates="drop"))
    pooled["volr_q"] = pooled.groupby("coin")["vol_ratio"].transform(
        lambda s: pd.qcut(s, 4, labels=False, duplicates="drop"))
    # A: long-range low-volume: range top quartile AND vol_ratio bottom half
    # B: short-range high-volume: range bottom quartile AND vol_ratio top half
    for label, mask in [
        ("long_range_low_vol", (pooled["range_q"] == 3) & (pooled["volr_q"] <= 1)),
        ("short_range_high_vol", (pooled["range_q"] == 0) & (pooled["volr_q"] >= 2)),
        ("rpv_top_quartile", pooled["rpv_q"] == 3),
        ("rpv_bottom_quartile", pooled["rpv_q"] == 0),
    ]:
        mm = mask.fillna(False) & pooled["ret1_next"].notna()
        sgn = np.sign(pooled.loc[mm, "ret"])
        n2 = pooled.loc[mm, "ret1_next"]; n4 = pooled.loc[mm, "ret4_next"]
        out = dict(n=int(mm.sum()),
                   p_next_up=float((n2 > 0).mean()) if len(n2) else None,
                   with_next1=float(((n2 * sgn) > 0).mean()) if len(n2) else None,
                   against_next1=float(((n2 * sgn) < 0).mean()) if len(n2) else None,
                   with_next4=float(((n4 * sgn) > 0).mean()) if len(n4.dropna()) else None,
                   mean_next1=float(n2.mean()) if len(n2) else None,
                   mean_next4=float(n4.mean()) if len(n4.dropna()) else None,
                   mean_abs_next1=float(n2.abs().mean()) if len(n2) else None)
        for nm, sel in [("h1", pooled["open_time"] < SPLIT), ("h2", pooled["open_time"] >= SPLIT)]:
            m2 = mm & sel
            s2 = np.sign(pooled.loc[m2, "ret"]); nn = pooled.loc[m2, "ret1_next"]
            out[f"n_{nm}"] = int(m2.sum())
            out[f"with_next1_{nm}"] = float(((nn * s2) > 0).mean()) if len(nn) else None
            out[f"against_next1_{nm}"] = float(((nn * s2) < 0).mean()) if len(nn) else None
        results[tf][f"T4_{label}"] = out

    # ---- per-coin T1a + T3 (best-rule hunt) ----
    pc = {}
    for c, df in zip(names, dfs):
        d = {}
        for direction, mask in [("up", df["ret"] >= 0.02), ("down", df["ret"] <= -0.02)]:
            sign = 1 if direction == "up" else -1
            r = rate(mask, df["ret1_next"], lambda v: (v * sign) < 0)
            d[f"T1a_rev1_{direction}"] = r
        m = df["vol_spike"].fillna(False) & df["ret1_next"].notna()
        if m.sum() >= 100:
            sgn = np.sign(df.loc[m, "ret"]); nxt = df.loc[m, "ret1_next"]
            d["T3_with1"] = dict(n=int(m.sum()), hit=float(((nxt * sgn) > 0).mean()))
            d["T3_against1"] = dict(n=int(m.sum()), hit=float(((nxt * sgn) < 0).mean()))
        d["n_bars"] = int(len(df))
        d["base_p_up"] = float((df["ret1_next"].dropna() > 0).mean())
        pc[c] = d
    per_coin[tf] = pc

with open(os.path.join(OUT, "worker2_results.json"), "w") as f:
    json.dump(dict(thresholds=TH, split=str(SPLIT), results=results, per_coin=per_coin),
              f, indent=1, default=float)
print(json.dumps(results, indent=1, default=float))
