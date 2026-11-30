"""Worker 3 — SHARP-DROP BOUNCE test, blank-slate, raw Binance klines only.
Definitions fixed BEFORE running:
- Drop: close[t]/close[t-k]-1 <= -thr, thr in {2,3,5,10}%, k in {1,4,24} bars.
- Single-bar crash: k=1, thr=3% (one bar down >=3%).
- Slow slide: drop over 4 bars >=3% AND no single bar in those 4 down >=2%.
- Bounce: (a) P(next-1-bar return > 0), P(next-4-bar return > 0);
  (b) mean next-4-bar return; (c) P(close[t+4] recovers >=50% of the drop).
- Volume: drop-window volume sum, percentile-ranked within coin x timeframe;
  high = top tercile, low = bottom tercile.
- Base rate: P(up) over ALL bars of that coin x timeframe.
- Split-sample: first 70% / last 30% chronological, for strong cells.
- Mirror: rises >= +2/+3/+5% over 1/4/24 bars, P(down next).
- Trade check: strongest cell, buy at close[t], hold 4 bars, 0.15% round-trip fee.
Timestamps: ms in Sep-Dec 2024, us from Jan 2025 -> divide by 1000 if >= 1e14.
12h/1d resampled from 1h (12h aligned 00:00/12:00 UTC, 1d 00:00 UTC).
"""
import os, json, zipfile, glob
import numpy as np

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate-ml-100coin")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
IGNORE = {"DOGE","XRP","ADA","LTC","DOT","NEAR","ATOM","AVAX","BCH","ETC","XLM","HBAR"}
THRS = [0.02, 0.03, 0.05, 0.10]
WINDOWS = [1, 4, 24]
TFS_NATIVE = ["15m", "1h", "4h"]

def load_tf(coin, tf):
    """Return (ts_ms int64, close float32, volume float32) sorted, deduped."""
    suffix = {"15m": "15", "1h": "1h", "4h": "4h"}[tf]
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    zips = sorted(glob.glob(os.path.join(d, "*.zip")))
    ts, cl, vo = [], [], []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = zf.read(name).decode()
                arr = np.loadtxt(__import__("io").StringIO(raw), delimiter=",", dtype=np.float64,
                                 usecols=(0, 4, 5))
                t = arr[:, 0]
                t = np.where(t >= 1e14, t / 1000.0, t)
                ts.append(t.astype(np.int64)); cl.append(arr[:, 1].astype(np.float32))
                vo.append(arr[:, 2].astype(np.float32))
    if not ts:
        return None
    ts = np.concatenate(ts); cl = np.concatenate(cl); vo = np.concatenate(vo)
    order = np.argsort(ts, kind="stable")
    ts, cl, vo = ts[order], cl[order], vo[order]
    _, uniq = np.unique(ts, return_index=True)
    uniq = np.sort(uniq)
    return ts[uniq], cl[uniq], vo[uniq]

def resample(ts_ms, cl, vo, bars_per):
    """Resample 1h bars into 12h/1d. ts in ms; groups aligned to UTC midnight."""
    secs = ts_ms // 1000
    gid = secs // (3600 * bars_per)
    # group boundaries
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
    n = len(starts)
    o = np.empty(n, np.float32); h = np.empty(n, np.float32)
    l = np.empty(n, np.float32); c = np.empty(n, np.float32)
    v = np.empty(n, np.float32); t = np.empty(n, np.int64)
    for i, (s, e) in enumerate(zip(starts, ends)):
        o[i] = cl[s]; c[i] = cl[e - 1]
        h[i] = cl[s:e].max() if False else 0  # placeholder replaced below
    return None  # replaced by vectorised version below

def resample2(ts_ms, op, hi, lo, cl, vo, bars_per):
    secs = ts_ms // 1000
    gid = secs // (3600 * bars_per)
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
    n = len(starts)
    out_o = op[starts]; out_c = cl[ends - 1]; out_t = ts_ms[starts]
    out_h = np.empty(n, np.float32); out_l = np.empty(n, np.float32)
    out_v = np.empty(n, np.float32)
    # max/min/sum per group via np.maximum.at style loop over groups is slow in py;
    # use pandas-free approach: cumulative trick not trivial; groups are small (<=24),
    # loop in python over ~800 groups for 12h / ~800 for 1d per coin -> fine.
    for i, (s, e) in enumerate(zip(starts, ends)):
        out_h[i] = hi[s:e].max(); out_l[i] = lo[s:e].min(); out_v[i] = vo[s:e].sum()
    return out_t, out_o, out_h, out_l, out_c, out_v

def load_1h_full(coin):
    d = os.path.join(DATA, f"{coin.lower()}_klines1h")
    zips = sorted(glob.glob(os.path.join(d, "*.zip")))
    ts, op, hi, lo, cl, vo = [], [], [], [], [], []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = zf.read(name).decode()
                arr = np.loadtxt(__import__("io").StringIO(raw), delimiter=",", dtype=np.float64,
                                 usecols=(0, 1, 2, 3, 4, 5))
                t = arr[:, 0]
                t = np.where(t >= 1e14, t / 1000.0, t)
                ts.append(t.astype(np.int64)); op.append(arr[:, 1].astype(np.float32))
                hi.append(arr[:, 2].astype(np.float32)); lo.append(arr[:, 3].astype(np.float32))
                cl.append(arr[:, 4].astype(np.float32)); vo.append(arr[:, 5].astype(np.float32))
    if not ts:
        return None
    ts = np.concatenate(ts); op = np.concatenate(op); hi = np.concatenate(hi)
    lo = np.concatenate(lo); cl = np.concatenate(cl); vo = np.concatenate(vo)
    order = np.argsort(ts, kind="stable")
    ts, op, hi, lo, cl, vo = ts[order], op[order], hi[order], lo[order], cl[order], vo[order]
    _, uniq = np.unique(ts, return_index=True)
    uniq = np.sort(uniq)
    return ts[uniq], op[uniq], hi[uniq], lo[uniq], cl[uniq], vo[uniq]

def cell_stats(mask, r1, r4, drop_mag):
    """mask: bool array over valid indices. r1/r4 next returns aligned to same index.
    drop_mag: positive magnitude of the drop (for 50% recovery)."""
    n = int(mask.sum())
    if n == 0:
        return {"n": 0, "p_up1": None, "p_up4": None, "mean_r4": None, "p_rec50": None}
    idx = np.where(mask)[0]
    up1 = float((r1[idx] > 0).mean()); up4 = float((r4[idx] > 0).mean())
    mr4 = float(r4[idx].mean())
    rec = (r4[idx] / drop_mag[idx]) >= 0.5
    return {"n": n, "p_up1": round(up1, 4), "p_up4": round(up4, 4),
            "mean_r4": round(mr4, 5), "p_rec50": round(float(rec.mean()), 4)}

def analyze_series(cl, vo):
    """cl, vo float32 arrays. Returns dict of pooled-accumulator pieces + base rates."""
    N = len(cl)
    # next returns, valid where t+4 < N
    valid = np.zeros(N, dtype=bool); valid[:-4] = True
    r1 = np.full(N, np.nan, np.float32); r4 = np.full(N, np.nan, np.float32)
    r1[:-1] = cl[1:] / cl[:-1] - 1
    r4[:-4] = cl[4:] / cl[:-4] - 1
    base = {"n": int(valid.sum()),
            "p_up1": round(float((r1[valid] > 0).mean()), 4),
            "p_up4": round(float((r4[valid] > 0).mean()), 4),
            "mean_r4": round(float(r4[valid].mean()), 5),
            "mean_r1": round(float(r1[valid].mean()), 5)}
    out = {"base": base, "cells": {}, "speed": {}, "volume": {}, "mirror": {}}
    # volume percentile of drop-window sums, per window k
    vol_pct = {}
    for k in WINDOWS:
        cs = np.concatenate([[0.0], np.cumsum(vo.astype(np.float64))])
        wsum = cs[k:] - cs[:-k]  # length N-k, wsum[i] = vol over bars i..i+k-1; drop ending at t uses bars t-k+1..t
        # align: for index t, window sum = wsum[t-k+1]
        full = np.full(N, np.nan); full[k - 1:] = wsum
        ranks = np.argsort(np.argsort(full[~np.isnan(full)]))
        pct = np.full(N, np.nan)
        idx = np.where(~np.isnan(full))[0]
        pct[idx] = (ranks + 1) / len(idx)
        vol_pct[k] = pct
    for k in WINDOWS:
        drop = np.full(N, np.nan, np.float32)
        drop[k:] = cl[k:] / cl[:-k] - 1
        drop_mag = np.abs(drop)
        for thr in THRS:
            key = f"drop{int(thr*100)}_w{k}"
            mask = valid & (drop <= -thr)
            out["cells"][key] = cell_stats(mask, r1, r4, drop_mag)
            # split sample for later (store masks compactly as indices)
            out["cells"][key]["_idx"] = np.where(mask)[0].astype(np.int32)
            # volume split (only for this cell)
            pct = vol_pct[k]
            hi_m = mask & (pct >= 2 / 3); lo_m = mask & (pct <= 1 / 3)
            out["volume"].setdefault(key, {})["high_vol"] = cell_stats(hi_m, r1, r4, drop_mag)
            out["volume"][key]["low_vol"] = cell_stats(lo_m, r1, r4, drop_mag)
            # mirror: rise
            mkey = f"rise{int(thr*100)}_w{k}"
            mmask = valid & (drop >= thr)
            ms = cell_stats(mmask, r1, r4, drop_mag)
            out["mirror"][mkey] = {"n": ms["n"],
                "p_down1": round(1 - ms["p_up1"], 4) if ms["p_up1"] is not None else None,
                "p_down4": round(1 - ms["p_up4"], 4) if ms["p_up4"] is not None else None,
                "mean_r4": ms["mean_r4"]}
        # speed variants for thr=3%, k=4 and k=1
        if k == 4:
            # single-bar returns inside last 4 bars: bar rets r_bar[t-3..t]
            bar_ret = np.full(N, np.nan, np.float32); bar_ret[1:] = cl[1:] / cl[:-1] - 1
            br = np.where(np.isnan(bar_ret), np.inf, bar_ret)
            worst_single = np.minimum(np.minimum(br[3:], br[2:-1]),
                                      np.minimum(br[1:-2], br[0:-3]))
            ws = np.full(N, np.nan, np.float32); ws[3:] = worst_single
            worst_single = ws
            crash = valid & (drop <= -0.03) & (worst_single <= -0.03)
            slide = valid & (drop <= -0.03) & (worst_single > -0.02)
            out["speed"]["crash_3pct_w4"] = cell_stats(crash, r1, r4, drop_mag)
            out["speed"]["slide_3pct_w4"] = cell_stats(slide, r1, r4, drop_mag)
            out["speed"]["crash_3pct_w4"]["_idx"] = np.where(crash)[0].astype(np.int32)
            out["speed"]["slide_3pct_w4"]["_idx"] = np.where(slide)[0].astype(np.int32)
        if k == 1:
            out["speed"]["singlebar_3pct"] = out["cells"]["drop3_w1"]
    return out, r1, r4

def split_stats(idxs, r1, r4, drop_mag_all, N):
    """idxs: indices of events; split by chronological 70/30 of the FULL series."""
    if len(idxs) == 0:
        return {"first70": {"n": 0}, "last30": {"n": 0}}
    cut = int(N * 0.7)
    a = idxs[idxs < cut]; b = idxs[idxs >= cut]
    def s(ix):
        if len(ix) == 0:
            return {"n": 0, "p_up1": None, "p_up4": None, "mean_r4": None, "p_rec50": None}
        return {"n": int(len(ix)), "p_up1": round(float((r1[ix] > 0).mean()), 4),
                "p_up4": round(float((r4[ix] > 0).mean()), 4),
                "mean_r4": round(float(r4[ix].mean()), 5),
                "p_rec50": round(float(((r4[ix] / drop_mag_all[ix]) >= 0.5).mean()), 4)}
    return {"first70": s(a), "last30": s(b)}

# ---------- main ----------
pooled = {}   # tf -> cellkey -> accumulators
per_coin = {} # coin -> tf -> {base, cells, speed, volume, mirror}
first_bar = {}
all_tfs = ["15m", "1h", "4h", "12h", "1d"]

def acc_init():
    return {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0,
            "n1": 0, "up1_n": 0}  # n1 unused

pooled_cells = {tf: {} for tf in all_tfs}
pooled_speed = {tf: {} for tf in all_tfs}
pooled_vol = {tf: {} for tf in all_tfs}
pooled_mirror = {tf: {} for tf in all_tfs}
pooled_base = {tf: {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "sum_r1": 0.0} for tf in all_tfs}
# for split-sample of pooled strong cells we need per-event r1/r4/drop across coins:
# store pooled event arrays per tf per cell (only for cells, memory ok: total events modest)
pooled_events = {tf: {} for tf in all_tfs}
pooled_events_N = {tf: 0 for tf in all_tfs}  # total bars for cut (approx: use max coin N? use per-coin cuts instead)
# simpler split: per-coin split then aggregate counts
split_acc = {tf: {} for tf in all_tfs}

for ci, coin in enumerate(COINS):
    per_coin[coin] = {}
    # native TFs
    series = {}
    for tf in TFS_NATIVE:
        s = load_tf(coin, tf)
        if s is None:
            continue
        ts, cl, vo = s
        series[tf] = (ts, cl, vo)
        if ci == 0 or coin not in first_bar:
            pass
        first_bar.setdefault(coin, {})[tf] = int(ts[0])
    # 12h / 1d from 1h
    if "1h" in series:
        h = load_1h_full(coin)
        if h is not None:
            ts, op, hi, lo, cl, vo = h
            for bp, tf in [(12, "12h"), (24, "1d")]:
                t2, o2, h2, l2, c2, v2 = resample2(ts, op, hi, lo, cl, vo, bp)
                series[tf] = (t2, c2, v2)
                first_bar.setdefault(coin, {})[tf] = int(t2[0])
    for tf, (ts, cl, vo) in series.items():
        N = len(cl)
        res, r1, r4 = analyze_series(cl, vo)
        per_coin[coin][tf] = {"n_bars": N,
                              "first_bar": int(ts[0]),
                              "base": res["base"],
                              "cells": {k: {kk: vv for kk, vv in v.items() if kk != "_idx"}
                                        for k, v in res["cells"].items()},
                              "speed": {k: {kk: vv for kk, vv in v.items() if kk != "_idx"}
                                        for k, v in res["speed"].items()},
                              "volume": res["volume"],
                              "mirror": res["mirror"]}
        # pooled accumulation
        b = pooled_base[tf]
        b["n"] += res["base"]["n"]
        b["up1"] += int(round(res["base"]["p_up1"] * res["base"]["n"]))
        b["up4"] += int(round(res["base"]["p_up4"] * res["base"]["n"]))
        b["sum_r4"] += res["base"]["mean_r4"] * res["base"]["n"]
        b["sum_r1"] += res["base"]["mean_r1"] * res["base"]["n"]
        drop_mag_all = np.abs(np.concatenate([[np.nan], cl[1:] / cl[:-1] - 1]))  # not used for splits
        # drop magnitude per k for split calc: recompute inside split via r4/drop
        for key, st in res["cells"].items():
            idxs = st.get("_idx")
            acc = pooled_cells[tf].setdefault(key, {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0})
            acc["n"] += st["n"]
            if st["n"]:
                acc["up1"] += int(round(st["p_up1"] * st["n"]))
                acc["up4"] += int(round(st["p_up4"] * st["n"]))
                acc["sum_r4"] += st["mean_r4"] * st["n"]
                acc["rec50"] += int(round(st["p_rec50"] * st["n"]))
            # split-sample pooled: per-coin 70/30 cut
            if idxs is not None and len(idxs):
                k = int(key.split("_w")[1])
                dropk = np.full(N, np.nan, np.float32); dropk[k:] = cl[k:] / cl[:-k] - 1
                dm = np.abs(dropk)
                sp = split_stats(idxs, r1, r4, dm, N)
                sa = split_acc[tf].setdefault(key, {"f70": {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0},
                                                       "l30": {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0}})
                for part, dest in [("first70", "f70"), ("last30", "l30")]:
                    s = sp[part]
                    d = sa[dest]
                    d["n"] += s["n"]
                    if s["n"]:
                        d["up1"] += int(round(s["p_up1"] * s["n"]))
                        d["up4"] += int(round(s["p_up4"] * s["n"]))
                        d["sum_r4"] += s["mean_r4"] * s["n"]
                        d["rec50"] += int(round(s["p_rec50"] * s["n"]))
        for key, st in res["speed"].items():
            if key == "singlebar_3pct":
                continue
            acc = pooled_speed[tf].setdefault(key, {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0})
            acc["n"] += st["n"]
            if st["n"]:
                acc["up1"] += int(round(st["p_up1"] * st["n"]))
                acc["up4"] += int(round(st["p_up4"] * st["n"]))
                acc["sum_r4"] += st["mean_r4"] * st["n"]
                acc["rec50"] += int(round(st["p_rec50"] * st["n"]))
            idxs = st.get("_idx")
            if idxs is not None and len(idxs):
                dropk = np.full(N, np.nan, np.float32); dropk[4:] = cl[4:] / cl[:-4] - 1
                dm = np.abs(dropk)
                sp = split_stats(idxs, r1, r4, dm, N)
                sa = split_acc[tf].setdefault(key, {"f70": {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0},
                                                       "l30": {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0}})
                for part, dest in [("first70", "f70"), ("last30", "l30")]:
                    s = sp[part]; d = sa[dest]
                    d["n"] += s["n"]
                    if s["n"]:
                        d["up1"] += int(round(s["p_up1"] * s["n"]))
                        d["up4"] += int(round(s["p_up4"] * s["n"]))
                        d["sum_r4"] += s["mean_r4"] * s["n"]
                        d["rec50"] += int(round(s["p_rec50"] * s["n"]))
        for key, vd in res["volume"].items():
            for vk, st in vd.items():
                acc = pooled_vol[tf].setdefault(key, {}).setdefault(vk, {"n": 0, "up1": 0, "up4": 0, "sum_r4": 0.0, "rec50": 0})
                acc["n"] += st["n"]
                if st["n"]:
                    acc["up1"] += int(round(st["p_up1"] * st["n"]))
                    acc["up4"] += int(round(st["p_up4"] * st["n"]))
                    acc["sum_r4"] += st["mean_r4"] * st["n"]
                    acc["rec50"] += int(round(st["p_rec50"] * st["n"]))
        for key, st in res["mirror"].items():
            acc = pooled_mirror[tf].setdefault(key, {"n": 0, "down1": 0, "down4": 0, "sum_r4": 0.0})
            acc["n"] += st["n"]
            if st["n"]:
                acc["down1"] += int(round(st["p_down1"] * st["n"]))
                acc["down4"] += int(round(st["p_down4"] * st["n"]))
                acc["sum_r4"] += st["mean_r4"] * st["n"]
    print(f"done {ci+1}/100 {coin}", flush=True)

def fin(acc):
    n = acc["n"]
    if n == 0:
        return {"n": 0, "p_up1": None, "p_up4": None, "mean_r4": None, "p_rec50": None}
    return {"n": n, "p_up1": round(acc["up1"] / n, 4), "p_up4": round(acc["up4"] / n, 4),
            "mean_r4": round(acc["sum_r4"] / n, 5), "p_rec50": round(acc["rec50"] / n, 4)}

def fin_split(sa):
    out = {}
    for dest, label in [("f70", "first70"), ("l30", "last30")]:
        d = sa[dest]; n = d["n"]
        out[label] = {"n": n, "p_up1": round(d["up1"] / n, 4) if n else None,
                      "p_up4": round(d["up4"] / n, 4) if n else None,
                      "mean_r4": round(d["sum_r4"] / n, 5) if n else None,
                      "p_rec50": round(d["rec50"] / n, 4) if n else None}
    return out

pooled_out = {}
for tf in all_tfs:
    b = pooled_base[tf]
    base = {"n": b["n"], "p_up1": round(b["up1"] / b["n"], 4) if b["n"] else None,
            "p_up4": round(b["up4"] / b["n"], 4) if b["n"] else None,
            "mean_r4": round(b["sum_r4"] / b["n"], 5) if b["n"] else None,
            "mean_r1": round(b["sum_r1"] / b["n"], 5) if b["n"] else None}
    cells = {k: fin(v) for k, v in pooled_cells[tf].items()}
    # attach split-sample for every cell (cheap, already computed)
    splits = {}
    for k, sa in split_acc[tf].items():
        splits[k] = fin_split(sa)
    pooled_out[tf] = {"base": base, "cells": cells, "split_sample": splits,
                      "speed": {k: fin(v) for k, v in pooled_speed[tf].items()},
                      "volume": {k: {vk: fin(vv) for vk, vv in vd.items()} for k, vd in pooled_vol[tf].items()},
                      "mirror": {k: {"n": v["n"],
                                      "p_down1": round(v["down1"] / v["n"], 4) if v["n"] else None,
                                      "p_down4": round(v["down4"] / v["n"], 4) if v["n"] else None,
                                      "mean_r4": round(v["sum_r4"] / v["n"], 5) if v["n"] else None}
                                 for k, v in pooled_mirror[tf].items()}}

# strongest pooled bounce cell (by p_up4 minus base p_up4, n>=100, prefer mean_r4 too)
best = None
for tf in all_tfs:
    base4 = pooled_out[tf]["base"]["p_up4"]
    for key, st in pooled_out[tf]["cells"].items():
        if st["n"] and st["n"] >= 100:
            edge = st["p_up4"] - base4
            if best is None or edge > best["edge"]:
                best = {"tf": tf, "cell": key, "edge": round(edge, 4), **st,
                        "base_p_up4": base4, "base_p_up1": pooled_out[tf]["base"]["p_up1"]}
# trade check on strongest cell
tc = None
net_win = None
if best:
    st = best
    # focused re-pass: exact per-trade net win rate P(next-4-bar ret > 0.15% fee)
    _thr = float(best["cell"].split("_")[0].replace("drop", "")) / 100.0
    _k = int(best["cell"].split("_w")[1])
    _tf = best["tf"]
    _r4s = []
    for coin in COINS:
        if _tf in ("12h", "1d"):
            h = load_1h_full(coin)
            if h is None:
                continue
            ts, op, hi, lo, cl, vo = h
            _t, _o, _h, _l, c2, _v = resample2(ts, op, hi, lo, cl, vo, 12 if _tf == "12h" else 24)
            cl = c2
        else:
            s = load_tf(coin, _tf)
            if s is None:
                continue
            cl = s[1]
        N = len(cl)
        if N <= _k + 4:
            continue
        drop = np.full(N, np.nan, np.float32); drop[_k:] = cl[_k:] / cl[:-_k] - 1
        r4 = np.full(N, np.nan, np.float32); r4[:-4] = cl[4:] / cl[:-4] - 1
        mask = np.zeros(N, dtype=bool); mask[:-4] = True
        mask &= (drop <= -_thr)
        _r4s.append(r4[mask])
    if _r4s:
        _all = np.concatenate(_r4s)
        net_win = round(float((_all > 0.0015).mean()), 4)
    tc = {"tf": best["tf"], "cell": best["cell"], "n": st["n"],
          "mean_gross_r4": st["mean_r4"],
          "mean_net_r4_after_0.15pct_fee": round(st["mean_r4"] - 0.0015, 5),
          "win_rate_gross": st["p_up4"],
          "win_rate_net_beats_fee": net_win,
          "survives_fees": (st["mean_r4"] - 0.0015) > 0}

# per-coin ranking for strongest cell
rank = []
for coin in COINS:
    d = per_coin.get(coin, {}).get(best["tf"], {})
    st = d.get("cells", {}).get(best["cell"])
    if st and st["n"] and st["n"] >= 5:
        rank.append({"coin": coin, "n": st["n"], "p_up4": st["p_up4"],
                     "p_up1": st["p_up1"], "mean_r4": st["mean_r4"], "p_rec50": st["p_rec50"]})
rank.sort(key=lambda x: x["p_up4"], reverse=True)

result = {
    "method": "Blank-slate Worker 3. Data ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/ "
              "(Sep 2024-Nov 2026, monthly + daily zips). No prior reports, memory, or conclusions were read or used. "
              "Timestamps normalised: /1000 when >=1e14 (us->ms). Sorted + deduped on open_time. "
              "12h/1d resampled from 1h (12h aligned 00:00/12:00 UTC, 1d 00:00 UTC). "
              "Universe 100 coins as assigned; 12 validation dirs ignored. "
              "Drop = close[t]/close[t-k]-1 <= -thr, thr 2/3/5/10%, k 1/4/24 bars. "
              "Bounce: P(next-1-bar ret>0), P(next-4-bar ret>0), mean next-4-bar ret, "
              "P(close[t+4] recovers >=50% of drop). n>=100 to report a pooled rate. "
              "Split-sample = first 70% / last 30% chronological per coin, then pooled. "
              "Volume: drop-window volume sum, percentile within coin x timeframe; high=top tercile, low=bottom tercile. "
              "Fees in trade check: 0.15% round-trip, no leverage.",
    "universe_n": len(COINS),
    "first_bar_ms": first_bar,
    "pooled": pooled_out,
    "per_coin": per_coin,
    "strongest_cell": best,
    "strongest_cell_split": pooled_out[best["tf"]]["split_sample"].get(best["cell"]) if best else None,
    "strongest_cell_coin_ranking": rank,
    "trade_check_strongest_cell": tc,
}
with open(os.path.join(OUT, "worker3_bounce.json"), "w") as f:
    json.dump(result, f)
print("BEST:", json.dumps(best, indent=2))
print("TRADE CHECK:", json.dumps(tc, indent=2))
print("RANK top5:", json.dumps(rank[:5], indent=2))
print("RANK bottom5:", json.dumps(rank[-5:], indent=2))
print("wrote worker3_bounce.json")
