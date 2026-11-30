#!/usr/bin/env python3
"""Track F2 — trading-books claim tests.
Tests classic book claims on Binance spot klines (1h/4h/15m), pooled across
coins, chronological split-half (first 70% / last 30%) consistency, n>=100 bar,
base rates shown, 0.15% round-trip fee where a trade is implied.
No scanner changes. Measurement only.
Protocol per model_validation_harness: chronological splits, base rates,
fixed definitions before running, fees before any return claim.
"""
import json, math, os, zipfile, glob
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/track-f")
os.makedirs(OUT, exist_ok=True)
FEE = 0.0015  # round-trip
RNG = np.random.default_rng(7)
LOG = open(os.path.join(OUT, "books_test.log"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n"); LOG.flush()

COINS_6 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]

def discover_coins():
    dirs = sorted(glob.glob(os.path.join(DATA, "*_klines1h")))
    coins = [os.path.basename(d).split("_")[0].lower() for d in dirs]
    return coins

def load(coin, tf):
    """Load monthly Binance klines zips -> DataFrame with ot,o,h,l,c,v (UTC ms)."""
    pat = os.path.join(DATA, f"{coin}_klines{tf.replace('15m', '15')}", "*.zip")
    files = sorted(glob.glob(pat))
    frames = []
    for f in files:
        try:
            with zipfile.ZipFile(f) as z:
                name = z.namelist()[0]
                df = pd.read_csv(z.open(name), header=None,
                                 usecols=[0, 1, 2, 3, 4, 5],
                                 names=["ot", "o", "h", "l", "c", "v"])
                frames.append(df)
        except Exception as e:
            log(f"  WARN skip {f}: {e}")
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates("ot").sort_values("ot").reset_index(drop=True)
    # normalise timestamp unit: some monthly files store microseconds
    ot = df["ot"].to_numpy(dtype=np.int64)
    ot = np.where(ot > 10**14, ot // 1000, ot)
    df["ot"] = ot
    df = df[(df["ot"] >= 1_700_000_000_000) & (df["ot"] <= 1_800_000_000_000)]
    df["ts"] = pd.to_datetime(df["ot"], unit="ms", utc=True)
    return df

def ci(p, n):
    if n == 0:
        return (float("nan"), float("nan"))
    se = math.sqrt(p * (1 - p) / n)
    return (max(0, p - 1.96 * se), min(1, p + 1.96 * se))

def z2(p1, n1, p0, n0):
    if n1 == 0 or n0 == 0:
        return float("nan")
    p = (p1 * n1 + p0 * n0) / (n1 + n0)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n0))
    return (p1 - p0) / se if se > 0 else float("nan")

def split_mask(ts, frac=0.7):
    cut = ts.iloc[0] + (ts.iloc[-1] - ts.iloc[0]) * frac
    return ts <= cut  # True = first 70%

def dir_test(name, events):
    """events: list of dicts {up: bool, half: 'A'|'B', ret: float|None}.
    Returns summary dict; prints full + halves."""
    if not events:
        return {"n": 0}
    ups = np.array([e["up"] for e in events], dtype=float)
    n = len(ups); p = float(ups.mean())
    lo, hi = ci(p, n)
    out = {"n": n, "up_rate": round(p, 4), "ci95": [round(lo, 4), round(hi, 4)]}
    rets = [e["ret"] for e in events if e.get("ret") is not None]
    if rets:
        out["mean_ret_pct"] = round(float(np.mean(rets)) * 100, 3)
        out["mean_ret_net_fee_pct"] = round((float(np.mean(rets)) - FEE) * 100, 3)
    for half in ("A", "B"):
        sub = [e for e in events if e["half"] == half]
        if sub:
            u2 = np.array([e["up"] for e in sub], dtype=float)
            out[f"half{half}_n"] = len(sub)
            out[f"half{half}_up"] = round(float(u2.mean()), 4)
    log(f"{name}: n={n} up={p:.3f} CI[{lo:.3f},{hi:.3f}] halves A={out.get('halfA_up')} (n={out.get('halfA_n')}) B={out.get('halfB_up')} (n={out.get('halfB_n')})"
        + (f" mean_ret={out.get('mean_ret_pct')}% net={out.get('mean_ret_net_fee_pct')}%" if rets else ""))
    return out

results = {}
coins = discover_coins()
log(f"coins discovered: {len(coins)} {coins}")
log(f"6-coin core present: {all(c in coins for c in [c.lower() for c in COINS_6])}")

# ---------------- load 4h + 1h + 15m per coin (one coin at a time) ----------------
data4, data1, data15 = {}, {}, {}
for c in coins:
    d4 = load(c, "4h"); d1 = load(c, "1h")
    if d4 is None or len(d4) < 1000:
        log(f"SKIP {c}: 4h bars={0 if d4 is None else len(d4)}")
        continue
    data4[c] = d4; data1[c] = d1
    log(f"{c}: 4h={len(d4)} 1h={0 if d1 is None else len(d1)} span {d4['ts'].iloc[0].date()}..{d4['ts'].iloc[-1].date()}")
log(f"usable coins: {len(data4)}")

# ================= T1: new-high breakout (Livermore pivotal points / O'Neil new highs) ==
for label, lb, horizon in [("T1_4h_20d", 120, 6), ("T1_1h_7d", 168, 24)]:
    tf = "4h" if label.startswith("T1_4h") else "1h"
    src = data4 if tf == "4h" else data1
    ev, base_ev = [], []
    for c, df in src.items():
        if df is None or len(df) < lb + horizon + 10:
            continue
        cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float)
        ts = df["ts"]
        halfA = split_mask(ts)
        prev_hi = pd.Series(hi).rolling(lb).max().shift(1).to_numpy()
        for i in range(lb, len(df) - horizon):
            base_ev.append({"up": bool(cl[i + horizon] > cl[i]),
                            "half": "A" if halfA.iloc[i] else "B", "ret": None})
            if cl[i] > prev_hi[i]:
                ev.append({"up": bool(cl[i + horizon] > cl[i]),
                           "half": "A" if halfA.iloc[i] else "B",
                           "ret": (cl[i + horizon] - cl[i]) / cl[i]})
    b = dir_test(label + "_BASE_24h_up", base_ev)
    r = dir_test(label + "_breakout_next24h_up", ev)
    r["base_up_rate"] = b["up_rate"]; r["base_n"] = b["n"]
    r["z_vs_base"] = round(z2(r["up_rate"], r["n"], b["up_rate"], b["n"]), 2)
    log(f"  {label}: z vs base = {r['z_vs_base']}")
    results[label] = r

# ============ T1b: Darvas box — breakout from a TIGHT range (box) vs wide range =====
ev_tight, ev_wide = [], []
for c, df in data4.items():
    cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float); lo = df["l"].to_numpy(float)
    ts = df["ts"]; halfA = split_mask(ts)
    lb = 60
    prev_hi = pd.Series(hi).rolling(lb).max().shift(1).to_numpy()
    width = pd.Series(hi).rolling(lb).max().to_numpy() - pd.Series(lo).rolling(lb).min().to_numpy()
    med_w = pd.Series(width).rolling(240).median().to_numpy()
    for i in range(240, len(df) - 6):
        if cl[i] > prev_hi[i] and not np.isnan(med_w[i]) and med_w[i] > 0:
            e = {"up": bool(cl[i + 6] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl[i + 6] - cl[i]) / cl[i]}
            (ev_tight if width[i] < med_w[i] else ev_wide).append(e)
rt = dir_test("T1b_Darvas_tight_box_breakout", ev_tight)
rw = dir_test("T1b_Darvas_wide_range_breakout", ev_wide)
rt["z_vs_wide"] = round(z2(rt["up_rate"], rt["n"], rw["up_rate"], rw["n"]), 2)
results["T1b_tight"] = rt; results["T1b_wide"] = rw

# ============ T1c: Minervini/SEPA-ish — new high AND within 25% of 52wk high =====
ev_sepa, ev_plain = [], []
for c, df in data4.items():
    cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float)
    ts = df["ts"]; halfA = split_mask(ts)
    prev_hi20 = pd.Series(hi).rolling(120).max().shift(1).to_numpy()
    hi52 = pd.Series(hi).rolling(2190).max().shift(1).to_numpy()
    for i in range(2190, len(df) - 6):
        if cl[i] > prev_hi20[i]:
            e = {"up": bool(cl[i + 6] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl[i + 6] - cl[i]) / cl[i]}
            (ev_sepa if cl[i] >= 0.75 * hi52[i] else ev_plain).append(e)
rs = dir_test("T1c_SEPA_newhigh_within25pct_52wkhigh", ev_sepa)
rp = dir_test("T1c_SEPA_newhigh_far_below_52wkhigh", ev_plain)
results["T1c_sepa"] = rs; results["T1c_far"] = rp

# ================= T2: volume-confirmed breakout (Murphy / O'Neil) =================
ev_hv, ev_lv = [], []
for c, df in data4.items():
    cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float); v = df["v"].to_numpy(float)
    ts = df["ts"]; halfA = split_mask(ts)
    prev_hi = pd.Series(hi).rolling(120).max().shift(1).to_numpy()
    med_v = pd.Series(v).rolling(20).median().shift(1).to_numpy()
    for i in range(120, len(df) - 6):
        if cl[i] > prev_hi[i] and not np.isnan(med_v[i]) and med_v[i] > 0:
            ratio = v[i] / med_v[i]
            e = {"up": bool(cl[i + 6] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl[i + 6] - cl[i]) / cl[i]}
            if ratio >= 1.5:
                ev_hv.append(e)
            elif ratio <= 1.0:
                ev_lv.append(e)
rh = dir_test("T2_breakout_vol_ge1.5x", ev_hv)
rl = dir_test("T2_breakout_vol_le1.0x", ev_lv)
rh["z_vs_lowvol"] = round(z2(rh["up_rate"], rh["n"], rl["up_rate"], rl["n"]), 2)
results["T2_highvol"] = rh; results["T2_lowvol"] = rl

# ================= T5: trend filter / MA (Murphy) =================
ev_trend, ev_notrend, base5 = [], [], []
for c, df in data4.items():
    cl = df["c"].to_numpy(float); ts = df["ts"]; halfA = split_mask(ts)
    ma200 = pd.Series(cl).rolling(200).mean().to_numpy()
    ma200_prev = pd.Series(ma200).shift(24).to_numpy()
    for i in range(224, len(df) - 6):
        e = {"up": bool(cl[i + 6] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
             "ret": (cl[i + 6] - cl[i]) / cl[i]}
        base5.append(e)
        if cl[i] > ma200[i] and ma200[i] > ma200_prev[i]:
            ev_trend.append(e)
        else:
            ev_notrend.append(e)
b5 = dir_test("T5_BASE_24h_up", base5)
r5 = dir_test("T5_above_rising_MA200_next24h_up", ev_trend)
r5n = dir_test("T5_not_above_rising_MA200_next24h_up", ev_notrend)
r5["base_up_rate"] = b5["up_rate"]; r5["z_vs_base"] = round(z2(r5["up_rate"], r5["n"], b5["up_rate"], b5["n"]), 2)
results["T5_trend"] = r5; results["T5_notrend"] = r5n

# ---- T5b: golden/death cross on 1h (50/200) ----
ev_gc, ev_dc = [], []
for c, df in data1.items():
    if df is None:
        continue
    cl = df["c"].to_numpy(float); ts = df["ts"]; halfA = split_mask(ts)
    ma50 = pd.Series(cl).rolling(50).mean().to_numpy()
    ma200 = pd.Series(cl).rolling(200).mean().to_numpy()
    diff = ma50 - ma200
    for i in range(201, len(df) - 24):
        if diff[i - 1] <= 0 < diff[i]:
            ev_gc.append({"up": bool(cl[i + 24] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
                          "ret": (cl[i + 24] - cl[i]) / cl[i]})
        elif diff[i - 1] >= 0 > diff[i]:
            ev_dc.append({"up": bool(cl[i + 24] < cl[i]), "half": "A" if halfA.iloc[i] else "B",
                          "ret": (cl[i] - cl[i + 24]) / cl[i]})
rg = dir_test("T5b_golden_cross_1h_next24h_up", ev_gc)
rd = dir_test("T5b_death_cross_1h_next24h_down", ev_dc)
results["T5b_golden"] = rg; results["T5b_death"] = rd

# ================= T3: Turtle system S1+S2 (Faith) — 4h bars =================
def atr_wilder(h, l, c, n=120):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    tr = np.concatenate([[h[0] - l[0]], tr])
    out = np.full(len(c), np.nan)
    out[n - 1] = np.nanmean(tr[:n])
    for i in range(n, len(c)):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out

def turtle_backtest(df, entry_lb, exit_lb, risk, fee=FEE):
    """Single-unit, close-based entries, 2N stop, channel exit. Returns trades list of dicts."""
    cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float); lo = df["l"].to_numpy(float)
    N = atr_wilder(hi, lo, cl, 120)
    prev_hi = pd.Series(hi).rolling(entry_lb).max().shift(1).to_numpy()
    prev_lo = pd.Series(lo).rolling(entry_lb).min().shift(1).to_numpy()
    exit_hi = pd.Series(hi).rolling(exit_lb).max().shift(1).to_numpy()
    exit_lo = pd.Series(lo).rolling(exit_lb).min().shift(1).to_numpy()
    trades, pos = [], None
    start = max(entry_lb, exit_lb, 130)
    for i in range(start, len(df)):
        if pos is None:
            if not np.isnan(prev_hi[i]) and cl[i] > prev_hi[i]:
                pos = {"dir": 1, "entry": cl[i], "N": N[i], "i0": i}
            elif not np.isnan(prev_lo[i]) and cl[i] < prev_lo[i]:
                pos = {"dir": -1, "entry": cl[i], "N": N[i], "i0": i}
        else:
            d = pos["dir"]; entry = pos["entry"]; n = pos["N"]
            stop_px = entry - d * 2 * n
            stopped = (lo[i] <= stop_px) if d == 1 else (hi[i] >= stop_px)
            if stopped:
                exit_px = stop_px; why = "stop"
            elif d == 1 and not np.isnan(exit_lo[i]) and cl[i] < exit_lo[i]:
                exit_px = cl[i]; why = "channel"
            elif d == -1 and not np.isnan(exit_hi[i]) and cl[i] > exit_hi[i]:
                exit_px = cl[i]; why = "channel"
            else:
                continue
            gross_R = d * (exit_px - entry) / (2 * n)
            fee_R = fee * entry / (2 * n)  # fee as fraction of risk
            trades.append({"dir": d, "R": gross_R - fee_R, "gross_R": gross_R,
                           "i0": pos["i0"], "i1": i, "why": why,
                           "ts": str(df["ts"].iloc[i].date())})
            pos = None
    return trades

def turtle_summary(name, all_trades, risk):
    """all_trades: {coin: [trades]}. Equity per coin starts 1.0, fixed-fractional risk."""
    flat = [t for ts in all_trades.values() for t in ts]
    if not flat:
        return {"n": 0}
    Rs = np.array([t["R"] for t in flat])
    wins = Rs[Rs > 0]; losses = Rs[Rs <= 0]
    eq_final, dds = [], []
    for coin, ts in all_trades.items():
        eq, peak, mdd = 1.0, 1.0, 0.0
        for t in ts:
            eq *= (1 + risk * t["R"])
            peak = max(peak, eq); mdd = max(mdd, (peak - eq) / peak)
        eq_final.append(eq); dds.append(mdd)
    stop_n = sum(1 for t in flat if t["why"] == "stop")
    out = {"n": len(flat), "win_rate": round(float((Rs > 0).mean()), 3),
           "total_R": round(float(Rs.sum()), 1),
           "mean_R": round(float(Rs.mean()), 3),
           "median_final_equity_per_coin": round(float(np.median(eq_final)), 3),
           "mean_final_equity_per_coin": round(float(np.mean(eq_final)), 3),
           "median_maxDD": round(float(np.median(dds)), 3),
           "stop_share": round(stop_n / len(flat), 3)}
    # halves by exit date
    mid = "2026-03-01"
    for half, sel in (("A", lambda t: t["ts"] < mid), ("B", lambda t: t["ts"] >= mid)):
        sub = [t for t in flat if sel(t)]
        if sub:
            R2 = np.array([t["R"] for t in sub])
            out[f"half{half}_n"] = len(sub)
            out[f"half{half}_total_R"] = round(float(R2.sum()), 1)
            out[f"half{half}_win"] = round(float((R2 > 0).mean()), 3)
    log(f"{name} risk={risk}: n={out['n']} win={out['win_rate']} totalR={out['total_R']} "
        f"medEq={out['median_final_equity_per_coin']} meanEq={out['mean_final_equity_per_coin']} "
        f"medDD={out['median_maxDD']} halves R A={out.get('halfA_total_R')} B={out.get('halfB_total_R')}")
    return out

turtle_trades = {}
for risk in (0.01, 0.02, 0.05):
    for sysname, elb, xlb in (("S1", 120, 60), ("S2", 330, 120)):
        all_t = {}
        for c, df in data4.items():
            all_t[c] = turtle_backtest(df, elb, xlb, risk)
        key = f"T3_Turtle_{sysname}_risk{int(risk*100)}pct"
        results[key] = turtle_summary(key, all_t, risk)
        if risk == 0.02 and sysname == "S1":
            turtle_trades = all_t
            with open(os.path.join(OUT, "turtle_s1_trades.json"), "w") as f:
                json.dump(all_t, f)

# ================= T4: random entries + Turtle S1 exits (entry control) =================
if turtle_trades:
    rand_totals = []
    for seed in range(20):
        rng = np.random.default_rng(1000 + seed)
        tot_R = 0.0; n_tr = 0
        for c, df in data4.items():
            n_target = len(turtle_trades[c])
            if n_target == 0:
                continue
            idx = rng.choice(np.arange(130, len(df) - 10), size=n_target, replace=False)
            # reuse turtle machinery with forced entries: simulate via trades on random entries
            cl = df["c"].to_numpy(float); hi = df["h"].to_numpy(float); lo = df["l"].to_numpy(float)
            N = atr_wilder(hi, lo, cl, 120)
            exit_hi = pd.Series(hi).rolling(60).max().shift(1).to_numpy()
            exit_lo = pd.Series(lo).rolling(60).min().shift(1).to_numpy()
            for i0 in sorted(idx):
                d = 1 if rng.random() < 0.5 else -1
                entry = cl[i0]; n = N[i0]
                if np.isnan(n) or n <= 0:
                    continue
                stop_px = entry - d * 2 * n
                done = False
                for i in range(i0 + 1, len(df)):
                    stopped = (lo[i] <= stop_px) if d == 1 else (hi[i] >= stop_px)
                    if stopped:
                        exit_px = stop_px; done = True
                    elif d == 1 and not np.isnan(exit_lo[i]) and cl[i] < exit_lo[i]:
                        exit_px = cl[i]; done = True
                    elif d == -1 and not np.isnan(exit_hi[i]) and cl[i] > exit_hi[i]:
                        exit_px = cl[i]; done = True
                    if done:
                        tot_R += d * (exit_px - entry) / (2 * n) - FEE * entry / (2 * n)
                        n_tr += 1
                        break
        rand_totals.append((tot_R, n_tr))
    arr = np.array([t[0] for t in rand_totals])
    t3r = results["T3_Turtle_S1_risk2pct"]["total_R"]
    results["T4_random_entry_S1exits"] = {
        "seeds": 20, "mean_total_R": round(float(arr.mean()), 1),
        "sd_total_R": round(float(arr.std()), 1),
        "min_total_R": round(float(arr.min()), 1), "max_total_R": round(float(arr.max()), 1),
        "turtle_S1_total_R": t3r,
        "turtle_z_vs_random": round(float((t3r - arr.mean()) / arr.std()), 2) if arr.std() > 0 else None,
        "mean_trades_per_seed": int(np.mean([t[1] for t in rand_totals])),
    }
    log(f"T4 random entries (20 seeds): mean totalR={arr.mean():.1f} sd={arr.std():.1f} "
        f"range [{arr.min():.1f},{arr.max():.1f}] vs Turtle S1 {t3r}")

# ================= T6: Triple Screen conditional (Elder) =================
def rsi(close, n=14):
    d = pd.Series(close).diff()
    g = d.clip(lower=0); l = -d.clip(upper=0)
    ag = g.ewm(alpha=1 / n, adjust=False).mean()
    al = l.ewm(alpha=1 / n, adjust=False).mean()
    rs = ag / al.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).to_numpy()

def macd_hist(close, fast=12, slow=26, sig=9):
    s = pd.Series(close)
    macd = s.ewm(span=fast, adjust=False).mean() - s.ewm(span=slow, adjust=False).mean()
    return (macd - macd.ewm(span=sig, adjust=False).mean()).to_numpy()

ev_ts_long, ev_rsi_long, ev_ts_short, ev_rsi_short = [], [], [], []
for c in coins:
    d1 = data1.get(c); d4 = data4.get(c)
    if d1 is None or d4 is None:
        continue
    r = rsi(d1["c"].to_numpy(float))
    mh = macd_hist(d4["c"].to_numpy(float))
    # AS-OF join: a 4h bar counts only once it has CLOSED (open+4h <= 1h close).
    # Using the in-progress 4h bar's final close would leak up to 3h of future price.
    t4_close = (d4["ts"] + pd.Timedelta(hours=4)).to_numpy()
    t1_close = (d1["ts"] + pd.Timedelta(hours=1)).to_numpy()
    idx4 = np.searchsorted(t4_close, t1_close, side="right") - 1
    idx4 = np.clip(idx4, 1, len(mh) - 1)
    mh_at = mh[idx4]; mh_prev = mh[np.clip(idx4 - 1, 0, len(mh) - 1)]
    cl1 = d1["c"].to_numpy(float); ts1 = d1["ts"]; halfA = split_mask(ts1)
    for i in range(30, len(d1) - 24):
        if np.isnan(r[i]):
            continue
        up24 = bool(cl1[i + 24] > cl1[i])
        if r[i] < 30:
            e = {"up": up24, "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl1[i + 24] - cl1[i]) / cl1[i]}
            ev_rsi_long.append(e)
            if mh_at[i] > mh_prev[i]:
                ev_ts_long.append(e)
        if r[i] > 70:
            e = {"up": not up24, "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl1[i] - cl1[i + 24]) / cl1[i]}
            ev_rsi_short.append(e)
            if mh_at[i] < mh_prev[i]:
                ev_ts_short.append(e)
r6l = dir_test("T6_TripleScreen_RSIlt30_MACDhist_rising_long", ev_ts_long)
r6lc = dir_test("T6_control_all_RSIlt30_long", ev_rsi_long)
r6s = dir_test("T6_TripleScreen_RSIgt70_MACDhist_falling_short", ev_ts_short)
r6sc = dir_test("T6_control_all_RSIgt70_short", ev_rsi_short)
for k, v in (("T6_long", r6l), ("T6_long_ctrl", r6lc), ("T6_short", r6s), ("T6_short_ctrl", r6sc)):
    results[k] = v
if r6l["n"] and r6lc["n"]:
    r6l["z_vs_control"] = round(z2(r6l["up_rate"], r6l["n"], r6lc["up_rate"], r6lc["n"]), 2)
if r6s["n"] and r6sc["n"]:
    r6s["z_vs_control"] = round(z2(r6s["up_rate"], r6s["n"], r6sc["up_rate"], r6sc["n"]), 2)
log(f"  T6 long z vs control={r6l.get('z_vs_control')} short z vs control={r6s.get('z_vs_control')}")

# ================= T7: VWAP (Aziz) — 15m, daily reset =================
ev_above, ev_below, base7 = [], [], []
for c in coins:
    d15 = load(c, "15m")
    if d15 is None or len(d15) < 5000:
        log(f"  T7 skip {c}: 15m bars={0 if d15 is None else len(d15)}")
        continue
    cl = d15["c"].to_numpy(float); hi = d15["h"].to_numpy(float)
    lo = d15["l"].to_numpy(float); v = d15["v"].to_numpy(float)
    day = d15["ts"].dt.date.to_numpy()
    tp = (hi + lo + cl) / 3
    vwap = np.full(len(d15), np.nan)
    start = 0
    for i in range(1, len(d15) + 1):
        if i == len(d15) or day[i] != day[start]:
            seg = slice(start, i)
            cv = np.cumsum(v[seg]); cpv = np.cumsum(tp[seg] * v[seg])
            vwap[seg] = cpv / np.maximum(cv, 1e-12)
            start = i
    ts = d15["ts"]; halfA = split_mask(ts)
    for i in range(100, len(d15) - 4):
        if np.isnan(vwap[i]):
            continue
        up1h = bool(cl[i + 4] > cl[i])
        e = {"up": up1h, "half": "A" if halfA.iloc[i] else "B",
             "ret": (cl[i + 4] - cl[i]) / cl[i]}
        base7.append(e)
        (ev_above if cl[i] > vwap[i] else ev_below).append(e)
b7 = dir_test("T7_BASE_next1h_up_15m", base7)
r7a = dir_test("T7_above_VWAP_next1h_up", ev_above)
r7b = dir_test("T7_below_VWAP_next1h_down", [{**e, "up": not e["up"]} for e in ev_below])
if b7.get("n") and r7a.get("n"):
    r7a["base_up_rate"] = b7["up_rate"]; r7a["z_vs_base"] = round(z2(r7a["up_rate"], r7a["n"], b7["up_rate"], b7["n"]), 2)
if r7b.get("n"):
    r7b["z_vs_50"] = round(z2(r7b["up_rate"], r7b["n"], 0.5, r7b["n"]), 2)
results["T7_above"] = r7a; results["T7_below"] = r7b

# ================= T9: engulfing + trend filter (Nison + Murphy) =================
ev_eng, ev_eng_trend = [], []
for c, df in data1.items():
    if df is None:
        continue
    o = df["o"].to_numpy(float); cl = df["c"].to_numpy(float)
    ts = df["ts"]; halfA = split_mask(ts)
    ma20 = pd.Series(cl).rolling(20).mean().to_numpy()
    for i in range(21, len(df) - 24):
        prev_red = cl[i - 1] < o[i - 1]
        bull_eng = prev_red and cl[i] > o[i] and o[i] < cl[i - 1] and cl[i] > o[i - 1]
        if bull_eng:
            e = {"up": bool(cl[i + 24] > cl[i]), "half": "A" if halfA.iloc[i] else "B",
                 "ret": (cl[i + 24] - cl[i]) / cl[i]}
            ev_eng.append(e)
            if cl[i] > ma20[i]:
                ev_eng_trend.append(e)
r9 = dir_test("T9_bullish_engulfing_next24h_up", ev_eng)
r9t = dir_test("T9_bullish_engulfing_above_MA20_next24h_up", ev_eng_trend)
if r9t["n"] and r9["n"]:
    r9t["z_vs_engulfing_alone"] = round(z2(r9t["up_rate"], r9t["n"], r["up_rate"] if False else r9["up_rate"], r9["n"]), 2)
results["T9_engulfing"] = r9; results["T9_engulfing_trend"] = r9t

# ================= T8: ruin bootstrap on Turtle S1 R-multiples (Elder 2%/6%, sizing) =====
if turtle_trades:
    Rs = np.array([t["R"] for ts in turtle_trades.values() for t in ts], dtype=float)
    wins = Rs[Rs > 0]; losses = -Rs[Rs <= 0]
    p = float((Rs > 0).mean())
    avg_w = float(wins.mean()) if len(wins) else 0.0
    avg_l = float(losses.mean()) if len(losses) else 1.0
    b = avg_w / avg_l if avg_l > 0 else 0.0
    kelly = p - (1 - p) / b if b > 0 else 0.0
    out8 = {"n_trades": len(Rs), "win_rate": round(p, 3), "avg_win_R": round(avg_w, 2),
            "avg_loss_R": round(avg_l, 2), "payoff_b": round(b, 2),
            "kelly_fraction_of_risk_unit": round(float(kelly), 3),
            "kelly_note": "Kelly here is in units of the 2N-risk unit: f* x (2N risk) of equity"}
    for risk in (0.01, 0.02, 0.05, 0.10):
        rng = np.random.default_rng(7)
        finals, ruins = [], 0
        for _ in range(5000):
            sample = rng.choice(Rs, size=200, replace=True)
            eq = 1.0
            for R in sample:
                eq *= (1 + risk * R)
                if eq <= 0:
                    eq = 0.0; break
            finals.append(eq)
            if eq < 0.5:
                ruins += 1
        finals = np.array(finals)
        out8[f"risk{int(risk*100)}pct_ruin_lt50pct"] = round(ruins / 5000, 3)
        out8[f"risk{int(risk*100)}pct_median_final"] = round(float(np.median(finals)), 2)
        out8[f"risk{int(risk*100)}pct_p5_final"] = round(float(np.percentile(finals, 5)), 2)
        log(f"T8 risk {int(risk*100)}%: ruin(<50%)={ruins/5000:.3f} median final={np.median(finals):.2f} p5={np.percentile(finals,5):.2f}")
    log(f"T8 Kelly f*={kelly:.3f} (risk units), win={p:.3f} avgW={avg_w:.2f}R avgL={avg_l:.2f}R")
    results["T8_ruin_bootstrap"] = out8

with open(os.path.join(OUT, "results.json"), "w") as f:
    json.dump(results, f, indent=1)
log("DONE. results -> " + os.path.join(OUT, "results.json"))
LOG.close()
