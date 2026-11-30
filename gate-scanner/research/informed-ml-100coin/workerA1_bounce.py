"""Worker A1 — informed ML re-run: does the downside/crash bounce generalise,
and can the concurrency problem be solved?

INFORMED: prior reports under ~/workspace/gate-scanner/research/*.md were read
(blank-slate-ml-100coin-2026-11-28.md Q5, blank-slate-3-strategies-2026-11-28.md S1).

Data: Binance klines zips in ~/workspace/gate-scanner/research/data/, 100 coins,
15m/1h/4h native, 12h/1d/3d resampled from 1h, Sep 2024-25 Nov 2026.
Timestamps: ms Sep-Dec 2024, us from Jan 2025 -> /1000 when >=1e14. Dedupe on open_time.
Directories are _klines15 (not _klines15m). Listing starts recorded per coin, not gaps.
Chronological splits only, never shuffled CV. No lookahead: signal known only at
the close of the drop bar. n>=100 to report a rate.

Definitions:
- Drop over k bars: close[t]/close[t-k]-1 <= -thr, thr in {2,3,5,10,15,20}%, k in {1,4,24}.
- Speed: k=1 single-bar; k=4 / k=24 cumulative. Crash-led vs slide split for k=4,24
  at thr 5%/10%: crash-led if the worst single bar in the window accounts for >=50%
  of the total drop, else slide.
- Bounce: P(next-1-bar ret>0), P(next-4-bar ret>0), mean next-4-bar ret,
  P(close[t+4] recovers >=50% of the drop). Base rate = same stats over ALL bars
  of that timeframe (pooled, valid bars only).
- Mirror: rises >= thr over k bars, P(down next 1/4 bars), mean next-4-bar ret.
- Trade tests (4h, single bar down >=10%): $10 from 1 Sep 2024, 0.15% round-trip
  fees (0.075% per leg), fill at close, ZERO slippage (stated assumption),
  warmup 2 bars, kill-switch liquidate + stop if equity < $8.00 at a bar close.
  Stop variant: stop price = low of the signal (crash) bar * 0.98; if any later
  hold bar's low <= stop price, exit at the stop price on that bar.
"""
import os, json, zipfile, glob, io, bisect, math
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
THRS = [0.02, 0.03, 0.05, 0.10, 0.15, 0.20]
KS = [1, 4, 24]
WIN_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)
HALF_MS = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
FEE_HALF = 0.00075
BAR4H_MS = 4 * 3600 * 1000

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")

# ---------------- loading ----------------
def load_native(coin, suffix):
    """suffix in {'15','1h','4h'} -> (ts_ms, open, high, low, close, vol) sorted, deduped."""
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    if not os.path.isdir(d):
        return None
    frames = []
    for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = zf.read(name)
                try:
                    df = pd.read_csv(io.BytesIO(raw), header=None, usecols=[0, 1, 2, 3, 4, 5])
                except Exception:
                    continue
                frames.append(df)
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    t = df.iloc[:, 0].to_numpy(np.float64)
    t = np.where(t >= 1e14, t / 1000.0, t).astype(np.int64)
    arr = df.iloc[:, 1:6].to_numpy(np.float64)
    order = np.argsort(t, kind="stable")
    t, arr = t[order], arr[order]
    _, uniq = np.unique(t, return_index=True)
    uniq = np.sort(uniq)
    return t[uniq], arr[uniq, 0], arr[uniq, 1], arr[uniq, 2], arr[uniq, 3], arr[uniq, 4]

def resample_from_1h(ts, op, hi, lo, cl, vo, bars_per):
    secs = ts // 1000
    gid = secs // (3600 * bars_per)
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
    n = len(starts)
    out_t = ts[starts]; out_o = op[starts]; out_c = cl[ends - 1]
    out_h = np.empty(n); out_l = np.empty(n); out_v = np.empty(n)
    for i, (s, e) in enumerate(zip(starts, ends)):
        out_h[i] = hi[s:e].max(); out_l[i] = lo[s:e].min(); out_v[i] = vo[s:e].sum()
    return out_t, out_o, out_h, out_l, out_c, out_v

# ---------------- grid stats ----------------
def cell_from_mask(mask, r1, r4, drop_mag):
    n = int(mask.sum())
    if n == 0:
        return {"n": 0, "p_up1": None, "p_up4": None, "mean_r4": None, "p_rec50": None,
                "_raw": (0, 0, 0.0, 0)}
    idx = np.where(mask)[0]
    return {"n": n,
            "p_up1": round(float((r1[idx] > 0).mean()), 4) if n >= 100 else None,
            "p_up4": round(float((r4[idx] > 0).mean()), 4) if n >= 100 else None,
            "mean_r4": round(float(r4[idx].mean()), 5) if n >= 100 else None,
            "p_rec50": round(float(((r4[idx] / drop_mag[idx]) >= 0.5).mean()), 4) if n >= 100 else None,
            "_raw": (int((r1[idx] > 0).sum()), int((r4[idx] > 0).sum()),
                     float(r4[idx].sum()), int(((r4[idx] / drop_mag[idx]) >= 0.5).sum()))}

def analyze_series(cl):
    """Returns pooled-accumulator dict + base + per-coin cell dict (raw counts kept)."""
    N = len(cl)
    valid = np.zeros(N, dtype=bool); valid[:-4] = True
    r1 = np.full(N, np.nan); r4 = np.full(N, np.nan)
    r1[:-1] = cl[1:] / cl[:-1] - 1
    r4[:-4] = cl[4:] / cl[:-4] - 1
    base = {"n": int(valid.sum()),
            "p_up1": round(float((r1[valid] > 0).mean()), 4),
            "p_up4": round(float((r4[valid] > 0).mean()), 4),
            "mean_r4": round(float(r4[valid].mean()), 5),
            "mean_r1": round(float(r1[valid].mean()), 5),
            "_raw": (int((r1[valid] > 0).sum()), int((r4[valid] > 0).sum()),
                     float(r4[valid].sum()), float(r1[valid].sum()))}
    bar_ret = np.full(N, np.nan); bar_ret[1:] = cl[1:] / cl[:-1] - 1
    br = np.where(np.isnan(bar_ret), np.inf, bar_ret)
    cells, speed, mirror = {}, {}, {}
    for k in KS:
        drop = np.full(N, np.nan); drop[k:] = cl[k:] / cl[:-k] - 1
        drop_mag = np.abs(drop)
        # worst single bar inside each k-window ending at t
        worst = np.full(N, np.nan)
        if k == 1:
            worst = bar_ret.copy()
        elif N >= k:
            w = np.lib.stride_tricks.sliding_window_view(br, k)  # windows starting at i
            worst[k - 1:] = w.min(axis=1)
        for thr in THRS:
            key = f"drop{int(thr*100)}_w{k}"
            mask = valid & (drop <= -thr)
            cells[key] = cell_from_mask(mask, r1, r4, drop_mag)
            mkey = f"rise{int(thr*100)}_w{k}"
            mmask = valid & (drop >= thr)
            ms = cell_from_mask(mmask, r1, r4, drop_mag)
            mirror[mkey] = {"n": ms["n"],
                            "p_down1": (round(1 - ms["_raw"][0] / ms["n"], 4) if ms["n"] >= 100 else None),
                            "p_down4": (round(1 - ms["_raw"][1] / ms["n"], 4) if ms["n"] >= 100 else None),
                            "mean_r4": ms["mean_r4"],
                            "_raw": ms["_raw"]}
            if k in (4, 24) and thr in (0.05, 0.10):
                # crash-led: worst single bar >= 50% of total drop; slide: otherwise
                crash_led = mask & (worst <= 0.5 * drop)  # drop negative; 0.5*drop is the half-way level
                slide = mask & (worst > 0.5 * drop)
                speed[f"{key}_crashled"] = cell_from_mask(crash_led, r1, r4, drop_mag)
                speed[f"{key}_slide"] = cell_from_mask(slide, r1, r4, drop_mag)
    return {"base": base, "cells": cells, "speed": speed, "mirror": mirror,
            "r1": r1, "r4": r4, "valid": valid}

def fin_acc(acc):
    n = acc["n"]
    if n == 0:
        return {"n": 0, "p_up1": None, "p_up4": None, "mean_r4": None, "p_rec50": None}
    rep = n >= 100
    return {"n": n,
            "p_up1": round(acc["up1"] / n, 4) if rep else None,
            "p_up4": round(acc["up4"] / n, 4) if rep else None,
            "mean_r4": round(acc["sum_r4"] / n, 5) if rep else None,
            "p_rec50": round(acc["rec50"] / n, 4) if rep else None}

def acc_add(acc, st):
    acc["n"] += st["n"]
    if st["n"] and "_raw" in st:
        u1, u4, s4, rc = st["_raw"]
        acc["up1"] += u1; acc["up4"] += u4; acc["sum_r4"] += s4; acc["rec50"] += rc

def wilson(p, n, z=1.96):
    if n == 0:
        return (None, None)
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - m) / d, 4), round((c + m) / d, 4))

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
pooled_cells = {tf: defaultdict(lambda: {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0}) for tf in TFS}
pooled_speed = {tf: defaultdict(lambda: {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0}) for tf in TFS}
pooled_mirror = {tf: defaultdict(lambda: {"n": 0, "down1": 0, "down4": 0, "sum_r4": 0.0}) for tf in TFS}
pooled_base = {tf: {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "sum_r1": 0.0} for tf in TFS}
coverage = {}
# events for fade analysis: strong cells only: (ts, up4, r4, up1)
STRONG = [("4h", "drop10_w1"), ("4h", "drop15_w1"), ("4h", "drop20_w1"),
          ("12h", "drop10_w1"), ("1h", "drop10_w1"), ("4h", "drop10_w4"),
          ("1h", "drop15_w1"), ("12h", "drop15_w1"), ("4h", "drop5_w1")]
strong_events = {(tf, k): [] for tf, k in STRONG}
# 4h series kept for trade tests
series4h = {}   # coin -> (ts, op, hi, lo, cl, vo)
first_bar_1h = {}

for ci, coin in enumerate(COINS):
    h1 = load_native(coin, "1h")
    if h1 is not None:
        ts1, op1, hi1, lo1, cl1, vo1 = h1
        first_bar_1h[coin] = dt(int(ts1[0]))
    else:
        ts1 = op1 = hi1 = lo1 = cl1 = vo1 = None
    s4 = load_native(coin, "4h")
    if s4 is not None:
        series4h[coin] = s4
    s15 = load_native(coin, "15")
    series = {}
    if s15 is not None:
        series["15m"] = s15[4]
    if h1 is not None:
        series["1h"] = cl1
    if s4 is not None:
        series["4h"] = s4[4]
    if h1 is not None:
        for bp, tf in [(12, "12h"), (24, "1d"), (72, "3d")]:
            _, _, _, _, c2, _ = resample_from_1h(ts1, op1, hi1, lo1, cl1, vo1, bp)
            series[tf] = c2
    # need timestamps per tf for strong-event dating: recompute ts for resampled TFs
    ts_map = {}
    if s15 is not None:
        ts_map["15m"] = s15[0]
    if h1 is not None:
        ts_map["1h"] = ts1
    if s4 is not None:
        ts_map["4h"] = s4[0]
    if h1 is not None:
        for bp, tf in [(12, "12h"), (24, "1d"), (72, "3d")]:
            t2, _, _, _, _, _ = resample_from_1h(ts1, op1, hi1, lo1, cl1, vo1, bp)
            ts_map[tf] = t2
    coverage[coin] = {"first_1h": first_bar_1h.get(coin),
                      "first_4h": dt(int(s4[0][0])) if s4 is not None else None,
                      "bars": {tf: len(series[tf]) for tf in series}}
    for tf, cl in series.items():
        res = analyze_series(cl)
        b = pooled_base[tf]
        u1, u4, s4v, s1v = res["base"]["_raw"]
        b["n"] += res["base"]["n"]; b["up1"] += u1; b["up4"] += u4
        b["sum_r4"] += s4v; b["sum_r1"] += s1v
        for key, st in res["cells"].items():
            acc_add(pooled_cells[tf][key], st)
        for key, st in res["speed"].items():
            acc_add(pooled_speed[tf][key], st)
        for key, st in res["mirror"].items():
            a = pooled_mirror[tf][key]
            a["n"] += st["n"]
            if st["n"]:
                a["down1"] += st["n"] - st["_raw"][0]
                a["down4"] += st["n"] - st["_raw"][1]
                a["sum_r4"] += st["_raw"][2]
        # strong-cell events for fade
        for (stf, skey) in STRONG:
            if stf != tf:
                continue
            thr = int(skey.split("drop")[1].split("_")[0]) / 100.0
            k = int(skey.split("_w")[1])
            N = len(cl)
            drop = np.full(N, np.nan); drop[k:] = cl[k:] / cl[:-k] - 1
            r4 = res["r4"]; r1 = res["r1"]; valid = res["valid"]
            mask = valid & (drop <= -thr)
            idx = np.where(mask)[0]
            ts = ts_map[tf]
            for i in idx:
                strong_events[(tf, skey)].append((int(ts[i]), bool(r4[i] > 0), float(r4[i]), bool(r1[i] > 0)))
    print(f"grid done {ci+1}/100 {coin}", flush=True)

pooled_out = {}
for tf in TFS:
    b = pooled_base[tf]
    base = {"n": b["n"], "p_up1": round(b["up1"] / b["n"], 4), "p_up4": round(b["up4"] / b["n"], 4),
            "mean_r4": round(b["sum_r4"] / b["n"], 5), "mean_r1": round(b["sum_r1"] / b["n"], 5)}
    pooled_out[tf] = {
        "base": base,
        "cells": {k: fin_acc(v) for k, v in sorted(pooled_cells[tf].items())},
        "speed": {k: fin_acc(v) for k, v in sorted(pooled_speed[tf].items())},
        "mirror": {k: {"n": v["n"],
                       "p_down1": round(v["down1"] / v["n"], 4) if v["n"] >= 100 else None,
                       "p_down4": round(v["down4"] / v["n"], 4) if v["n"] >= 100 else None,
                       "mean_r4": round(v["sum_r4"] / v["n"], 5) if v["n"] >= 100 else None}
                  for k, v in sorted(pooled_mirror[tf].items())},
    }

# ---------------- FADE ----------------
def split_stats(events, cut_ms):
    a = [e for e in events if e[0] < cut_ms]
    b = [e for e in events if e[0] >= cut_ms]
    def s(ev):
        n = len(ev)
        if n == 0:
            return {"n": 0, "p_up4": None, "mean_r4": None, "p_up1": None, "ci95_p_up4": [None, None]}
        p = sum(1 for e in ev if e[1]) / n
        return {"n": n, "p_up4": round(p, 4), "mean_r4": round(sum(e[2] for e in ev) / n, 5),
                "p_up1": round(sum(1 for e in ev if e[3]) / n, 4), "ci95_p_up4": list(wilson(p, n))}
    return {"first_half_to_2025-07-01": s(a), "second_half_from_2025-07-01": s(b)}

def rolling_windows(events):
    """6-month windows, 1-month step, Sep 2024 -> Jun 2026 starts."""
    out = []
    starts = []
    y, m = 2024, 9
    while (y, m) <= (2026, 6):
        starts.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    for (y, m) in starts:
        s = int(datetime(y, m, 1, tzinfo=timezone.utc).timestamp() * 1000)
        ey, em = (y, m + 6) if m <= 6 else (y + 1, m - 6)
        e = int(datetime(ey, em, 1, tzinfo=timezone.utc).timestamp() * 1000)
        ev = [x for x in events if s <= x[0] < e]
        n = len(ev)
        if n == 0:
            out.append({"window": f"{y}-{m:02d} to {ey}-{em:02d}", "n": 0, "p_up4": None,
                        "mean_r4": None, "ci95_p_up4": [None, None]})
            continue
        p = sum(1 for x in ev if x[1]) / n
        out.append({"window": f"{y}-{m:02d} to {ey}-{em:02d}", "n": n, "p_up4": round(p, 4),
                    "mean_r4": round(sum(x[2] for x in ev) / n, 5), "ci95_p_up4": list(wilson(p, n))})
    return out

# 70/30 chronological split per coin already approximated globally: use event timestamps,
# cut at 70% of the time span per coin is not available here; use global 70th pctile of
# event count ordered by time (pooled chronological split, documented as such).
def split_7030(events):
    ev = sorted(events)
    cut = int(len(ev) * 0.7)
    def s(part):
        n = len(part)
        if n == 0:
            return {"n": 0, "p_up4": None, "mean_r4": None, "ci95_p_up4": [None, None]}
        p = sum(1 for e in part if e[1]) / n
        return {"n": n, "p_up4": round(p, 4), "mean_r4": round(sum(e[2] for e in part) / n, 5),
                "ci95_p_up4": list(wilson(p, n))}
    return {"first70_pct_of_events_chronological": s(ev[:cut]),
            "last30_pct_of_events_chronological": s(ev[cut:])}

fade = {}
for key, events in strong_events.items():
    tf, cell = key
    ev = sorted(events)
    fade[f"{tf} {cell}"] = {
        "n_total": len(ev),
        "halves_calendar": split_stats(ev, HALF_MS),
        "split_70_30_pooled_chronological": split_7030(ev),
        "rolling_6m_windows": rolling_windows(ev),
        "recent_last6m_Jun2026-Nov2026": None,
    }
    # recent window: last 6 months of data (25 May 2026 - 25 Nov 2026)
    s = int(datetime(2026, 5, 25, tzinfo=timezone.utc).timestamp() * 1000)
    rec = [e for e in ev if e[0] >= s]
    n = len(rec)
    if n:
        p = sum(1 for e in rec if e[1]) / n
        fade[f"{tf} {cell}"]["recent_last6m_Jun2026-Nov2026"] = {
            "n": n, "p_up4": round(p, 4), "mean_r4": round(sum(e[2] for e in rec) / n, 5),
            "ci95_p_up4": list(wilson(p, n))}

# ---------------- TRADE TESTS (4h >=10% single-bar) ----------------
# Build per-coin bars (window-filtered), signals, lows.
coin_bars = {}   # coin -> list of (open_ms, close) in window
coin_lows = {}   # coin -> list of lows aligned with bars
coin_close_ms = {}  # coin -> list of close_ms aligned with bars
for coin, s in series4h.items():
    ts, op, hi, lo, cl, vo = s
    bars = [(int(t), float(c)) for t, c in zip(ts, cl) if WIN_START_MS <= int(t) < WIN_END_MS]
    lows = [float(l) for t, l in zip(ts, lo) if WIN_START_MS <= int(t) < WIN_END_MS]
    coin_bars[coin] = bars
    coin_lows[coin] = lows
    coin_close_ms[coin] = [ot + BAR4H_MS - 1 for ot, _ in bars]

signals = {}  # coin -> {close_ms: (idx, drop, crash_low)}
for coin in COINS:
    bars = coin_bars.get(coin, [])
    sig = {}
    for i in range(1, len(bars)):
        drop = bars[i][1] / bars[i - 1][1] - 1.0
        if drop <= -0.10:
            ct = coin_close_ms[coin][i]
            sig[ct] = (i, drop, coin_lows[coin][i])
    signals[coin] = sig

# global signal list sorted by (time, drop asc, coin)
global_sigs = []
for coin in COINS:
    for ct, (idx, drop, low) in signals[coin].items():
        global_sigs.append((ct, coin, idx, drop, low))
global_sigs.sort(key=lambda x: (x[0], x[3], x[1]))
global_times = [g[0] for g in global_sigs]
WINDOW16H = 16 * 3600 * 1000

# prior-signal buckets (diagnostic, unconditional forward returns, no cap)
# forward 4-bar return per signal
fwd = {}  # (coin, ct) -> net return gross
for coin in COINS:
    bars = coin_bars.get(coin, [])
    for ct, (idx, drop, low) in signals[coin].items():
        if idx + 4 < len(bars):
            fwd[(coin, ct)] = bars[idx + 4][1] / bars[idx][1] - 1 - 0.0015
buckets = {"0_prior": [], "1-5_prior": [], "6+_prior": []}
for (ct, coin, idx, drop, low) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H)
    hi = bisect.bisect_left(global_times, ct)  # strictly earlier
    n_prior = hi - lo
    r = fwd.get((coin, ct))
    if r is None:
        continue
    key = "0_prior" if n_prior == 0 else ("1-5_prior" if n_prior <= 5 else "6+_prior")
    buckets[key].append(r)
prior_buckets = {}
for k, v in buckets.items():
    prior_buckets[k] = {"n": len(v),
                        "mean_net_r4": round(sum(v) / len(v), 5) if v else None,
                        "p_up_net": round(sum(1 for x in v if x > 0) / len(v), 4) if v else None}

# cluster assignment for variant (b): cluster = run of signals with gaps <=16h
cluster_rank = {}  # (coin, ct) -> rank within cluster (0-based)
prev_t = None; rank = 0
for (ct, coin, idx, drop, low) in global_sigs:
    if prev_t is None or ct - prev_t > WINDOW16H:
        rank = 0
    else:
        rank += 1
    cluster_rank[(coin, ct)] = rank
    prev_t = ct

# later-only flag for variant (c)
later_only = {}  # (coin, ct) -> bool: >=1 prior signal (any coin) in last 16h, strictly earlier
for (ct, coin, idx, drop, low) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H)
    hi = bisect.bisect_left(global_times, ct)
    later_only[(coin, ct)] = (hi - lo) >= 1

all_ct = sorted({ct for coin in COINS for ct in coin_close_ms.get(coin, [])})
close_at = defaultdict(dict)
for coin in COINS:
    for ct, c in zip(coin_close_ms.get(coin, []), [b[1] for b in coin_bars.get(coin, [])]):
        close_at[ct][coin] = c
bar_idx_at = {}  # coin -> {close_ms: idx}
for coin in COINS:
    bar_idx_at[coin] = {ct: i for i, ct in enumerate(coin_close_ms.get(coin, []))}

def run_backtest(name, variant, use_stop, size_first=0.01):
    """variant in {'ref5cap','nocap','queue','later','scalein'}.
    ref5cap: 2% sizing, cap 5, largest-drop-first (S1 replication).
    queue: take only cluster rank 1 or 2 (2nd/3rd signal of a cluster).
    later: take only signals with >=1 prior signal in last 16h.
    scalein: 1% first leg; +1% per same-coin re-signal while holding (max 3 legs);
             exit all at 4 bars after first entry.
    use_stop: stop at crash-low*0.98, exit at stop price on breach bar.
    """
    size = 0.02 if variant == "ref5cap" else size_first
    cap = 5 if variant == "ref5cap" else None
    cash = 10.0
    positions = {}  # coin -> dict(units, notional, entry_ct, entry_idx, exit_ct, stop_px, legs, entry_price)
    latest = {}
    trades = []
    n_signals = 0; n_skipped_cap = 0; n_skipped_hold = 0; n_skipped_rule = 0; n_adds = 0
    stopped = False; kill_time = None
    equity_snap = []

    def equity_now():
        eq = cash
        for coin, p in positions.items():
            eq += p["units"] * latest.get(coin, p["entry_price"])
        return eq

    for ct in all_ct:
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        # 1) stop checks + exits due at this close
        for coin in list(positions.keys()):
            p = positions[coin]
            cur_idx = bar_idx_at[coin].get(ct)
            if cur_idx is None:
                continue
            exited = False
            if use_stop and p["stop_px"] is not None and cur_idx > p["entry_idx"]:
                seg = coin_lows[coin][p["entry_idx"] + 1: cur_idx + 1]
                if seg and min(seg) <= p["stop_px"]:
                    proceeds = p["units"] * p["stop_px"] * (1 - FEE_HALF)
                    cash += proceeds
                    trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
                                   "entry_price": p["entry_price"], "exit_price": p["stop_px"],
                                   "notional": p["notional"], "proceeds": proceeds,
                                   "net_return": proceeds / p["notional"] - 1.0,
                                   "legs": p["legs"], "exit_kind": "stop"})
                    del positions[coin]
                    exited = True
            if not exited and p["exit_ct"] == ct:
                exit_px = latest[coin]
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "legs": p["legs"], "exit_kind": "time"})
                del positions[coin]
        # 2) entries
        if not stopped:
            cands = []
            for coin in COINS:
                sig = signals[coin].get(ct)
                if sig is None:
                    continue
                n_signals += 1
                idx, drop, low = sig
                if variant == "queue" and cluster_rank[(coin, ct)] not in (1, 2):
                    n_skipped_rule += 1
                    continue
                if variant == "later" and not later_only[(coin, ct)]:
                    n_skipped_rule += 1
                    continue
                if coin in positions:
                    if variant == "scalein" and positions[coin]["legs"] < 3:
                        # scale-in add
                        eq = equity_now()
                        notional = size * eq
                        units = notional * (1 - FEE_HALF) / latest[coin]
                        positions[coin]["units"] += units
                        positions[coin]["notional"] += notional
                        positions[coin]["legs"] += 1
                        cash -= notional
                        n_adds += 1
                    else:
                        n_skipped_hold += 1
                    continue
                cands.append((coin, idx, drop, low))
            if cands:
                if cap is not None and len(cands) > cap - len(positions):
                    cands_sorted = sorted(cands, key=lambda x: (x[2], x[0]))
                    taken = cands_sorted[:max(cap - len(positions), 0)]
                    n_skipped_cap += len(cands) - len(taken)
                else:
                    taken = cands
                if taken:
                    eq = equity_now()
                    for coin, idx, drop, low in taken:
                        entry_px = latest[coin]
                        notional = size * eq
                        units = notional * (1 - FEE_HALF) / entry_px
                        if idx + 4 < len(coin_bars[coin]):
                            exit_ct = coin_close_ms[coin][idx + 4]
                        else:
                            exit_ct = coin_close_ms[coin][-1]
                        positions[coin] = {"entry_idx": idx, "entry_price": entry_px,
                                           "entry_ct": ct, "exit_ct": exit_ct,
                                           "units": units, "notional": notional, "legs": 1,
                                           "stop_px": low * 0.98 if use_stop else None}
                        cash -= notional
        # 3) kill-switch
        eq = equity_now()
        equity_snap.append((ct, eq))
        if not stopped and eq < 8.00:
            stopped = True; kill_time = ct
            for coin, p in list(positions.items()):
                exit_px = latest.get(coin, p["entry_price"])
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "legs": p["legs"], "exit_kind": "kill"})
                del positions[coin]
            equity_snap[-1] = (ct, equity_now())
    # liquidate leftovers at window end
    for coin, p in list(positions.items()):
        exit_px = latest.get(coin, p["entry_price"])
        proceeds = p["units"] * exit_px * (1 - FEE_HALF)
        cash += proceeds
        trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": all_ct[-1],
                       "entry_price": p["entry_price"], "exit_price": exit_px,
                       "notional": p["notional"], "proceeds": proceeds,
                       "net_return": proceeds / p["notional"] - 1.0,
                       "legs": p["legs"], "exit_kind": "forced_end"})
        del positions[coin]
    final_equity = cash
    # daily equity curve + max DD
    snap_times = [t for t, _ in equity_snap]; snap_eqs = [e for _, e in equity_snap]
    curve = []
    day = datetime(2024, 9, 1, tzinfo=timezone.utc)
    d1 = datetime(2026, 11, 25, tzinfo=timezone.utc)
    while day <= d1:
        day_end_ms = int((day + timedelta(days=1)).timestamp() * 1000) - 1
        i = bisect.bisect_right(snap_times, day_end_ms) - 1
        eq = snap_eqs[i] if i >= 0 else 10.0
        if day == d1:
            eq = final_equity
        curve.append({"date": day.strftime("%Y-%m-%d"), "equity": round(eq, 6)})
        day += timedelta(days=1)
    peak = -1e18; mdd = 0.0; pk_d = tr_d = None
    for c in curve:
        if c["equity"] > peak:
            peak = c["equity"]; pk_d = c["date"]
        dd = c["equity"] / peak - 1.0
        if dd < mdd:
            mdd = dd; tr_d = c["date"]
    rets = [t["net_return"] for t in trades]
    n_stop = sum(1 for t in trades if t["exit_kind"] == "stop")
    out = {"variant": name, "stop": use_stop,
           "final_capital": round(final_equity, 4),
           "return_pct": round((final_equity / 10 - 1) * 100, 2),
           "max_drawdown_pct": round(mdd * 100, 2),
           "max_drawdown_peak_date": pk_d, "max_drawdown_trough_date": tr_d,
           "trades": len(trades),
           "win_rate": round(sum(1 for r in rets if r > 0) / len(rets), 4) if rets else None,
           "mean_net_per_trade": round(sum(rets) / len(rets), 5) if rets else None,
           "worst_trade": round(min(rets), 4) if rets else None,
           "best_trade": round(max(rets), 4) if rets else None,
           "total_pnl": round(sum(t["proceeds"] - t["notional"] for t in trades), 4),
           "signals_seen": n_signals, "skipped_cap": n_skipped_cap,
           "skipped_holding": n_skipped_hold, "skipped_rule": n_skipped_rule,
           "scalein_adds": n_adds, "stop_exits": n_stop,
           "kill_switch_triggered": stopped,
           "kill_switch_time": dt(kill_time) if kill_time else None,
           "equity_curve_daily": curve}
    print(name, "stop" if use_stop else "nostop", out["final_capital"], "DD", out["max_drawdown_pct"],
          "trades", out["trades"], "win", out["win_rate"], "mean", out["mean_net_per_trade"], flush=True)
    return out

trade_tests = {}
trade_tests["ref_S1_2pct_cap5"] = run_backtest("ref_S1_2pct_cap5", "ref5cap", False)
trade_tests["a_nocap_1pct"] = run_backtest("a_nocap_1pct", "nocap", False)
trade_tests["a_nocap_1pct_stop"] = run_backtest("a_nocap_1pct", "nocap", True)
trade_tests["b_queue_2nd3rd_1pct"] = run_backtest("b_queue_2nd3rd_1pct", "queue", False)
trade_tests["b_queue_2nd3rd_1pct_stop"] = run_backtest("b_queue_2nd3rd_1pct", "queue", True)
trade_tests["c_later_only_1pct"] = run_backtest("c_later_only_1pct", "later", False)
trade_tests["c_later_only_1pct_stop"] = run_backtest("c_later_only_1pct", "later", True)
trade_tests["d_scalein_1pct"] = run_backtest("d_scalein_1pct", "scalein", False)
trade_tests["d_scalein_1pct_stop"] = run_backtest("d_scalein_1pct", "scalein", True)

# unconditional signal stats (no cap, all 664-ish signals)
all_fwd = list(fwd.values())
uncond = {"n_signals_total": len(global_sigs), "n_with_forward_4bars": len(all_fwd),
          "mean_net_r4_all_signals": round(sum(all_fwd) / len(all_fwd), 5) if all_fwd else None,
          "p_up_net_all_signals": round(sum(1 for x in all_fwd if x > 0) / len(all_fwd), 4) if all_fwd else None}

result = {
    "method": "Worker A1 informed re-run. Read blank-slate Q5 + S1 reports first. "
              "Binance klines, 100 coins, Sep 2024-25 Nov 2026. Timestamps /1000 when >=1e14, "
              "sorted + deduped on open_time. 12h/1d/3d resampled from 1h (aligned UTC midnight; "
              "3d = 72h groups). Directories _klines15. Chronological splits only, no lookahead. "
              "n>=100 to report a rate (cells below that show n only, rates null). "
              "Drop = close[t]/close[t-k]-1 <= -thr. Recovery = close[t+4] recovers >=50% of drop. "
              "Crash-led (speed split): worst single bar in window accounts for >=50% of the drop; "
              "else slide. Trade tests: 4h single-bar >=10% drop, $10, 1 Sep 2024, 0.15% round-trip "
              "fees, fill at close, ZERO slippage, warmup 2 bars, kill-switch equity<$8.00. "
              "Stop = crash-bar low * 0.98, exit at stop price if any later hold bar low breaches it.",
    "universe_n": len(COINS),
    "coverage_first_bar": coverage,
    "pooled_grid": pooled_out,
    "fade": fade,
    "prior_signal_buckets_unconditional": prior_buckets,
    "unconditional_all_signals": uncond,
    "trade_tests": trade_tests,
}
with open(os.path.join(OUT, "workerA1_bounce.json"), "w") as f:
    json.dump(result, f)
print("WROTE workerA1_bounce.json")
print("UNCOND:", json.dumps(uncond))
print("PRIOR BUCKETS:", json.dumps(prior_buckets))
