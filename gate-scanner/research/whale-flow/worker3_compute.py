"""Worker 3 (retry): whale-flow rules (c) extreme and (d) persistent.
Reads proxy_15m/1h.csv.gz, fixed definitions, chronological, no lookahead.
Outputs worker3_extreme_persistent.json/.md in the same directory.
"""
import json, math
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path.home() / "workspace/gate-scanner/research/whale-flow"
W = {"15m": 672, "1h": 720}
END = {"15m": "2026-11-26 23:00:00", "1h": "2026-11-26 21:00:00"}
FEE = 0.0015
SL, TP = -0.01, 0.015

def trailing_pctile_4sum(s: np.ndarray, w: int) -> np.ndarray:
    """Percentile of S[t] vs strictly prior W values of S, mean-tie method.
    Returns array same length, NaN where fewer than W prior S values exist.
    S itself is the 4-bar rolling sum (NaN for first 3 rows)."""
    n = len(s)
    out = np.full(n, np.nan)
    # windows of S: sliding_window_view(S, w)[i] = S[i:i+w], prior window for t=i+w
    if n <= w:
        return out
    from numpy.lib.stride_tricks import sliding_window_view
    win = sliding_window_view(s, w)[:-1]  # rows i=0..n-w-1; row i -> t=i+w (max t=n-1)
    # valid t: t >= w and S[t] not NaN (t>=3 automatically since w>>3)
    # process in chunks over rows i = 0..n-w
    CH = 8192
    for start in range(0, win.shape[0], CH):
        chunk = win[start:start + CH]          # (m, w) prior S values
        t_idx = np.arange(start, start + chunk.shape[0]) + w
        x = s[t_idx]
        valid = ~np.isnan(x) & ~np.isnan(chunk).any(axis=1)
        if not valid.any():
            continue
        c = chunk[valid]
        xv = x[valid]
        lt = (c < xv[:, None]).sum(axis=1)
        eq = (c == xv[:, None]).sum(axis=1)
        out[t_idx[valid]] = (lt + 0.5 * eq) / w
    return out

def analyse_tf(tf: str, path: Path):
    w = W[tf]
    df = pd.read_csv(path, parse_dates=["ts"])
    df = df[(df["ts"] >= "2024-09-01") & (df["ts"] <= END[tf])].copy()
    df = df.sort_values(["coin", "ts"]).reset_index(drop=True)
    df["ts"] = pd.to_datetime(df["ts"], utc=True)

    # forward returns on consecutive RETAINED rows, per coin
    g = df.groupby("coin", sort=False)
    close = df["close"]
    for k in (1, 2, 3, 4):
        df[f"r{k}"] = g["close"].shift(-k).values / close.values - 1.0
    # split cutoff: 70th percentile of pooled retained timestamps
    ts_sorted = np.sort(df["ts"].values)
    cutoff = pd.Timestamp(ts_sorted[int(0.70 * len(ts_sorted))])
    # base rates pooled per horizon
    base = {}
    for h in (1, 4):
        r = df[f"r{h}"].values
        m = ~np.isnan(r)
        base[h] = {"Pup": float(np.mean(r[m] > 0)), "Pdown": float(np.mean(r[m] < 0)),
                   "n": int(m.sum()), "Pzero": float(np.mean(r[m] == 0))}
    # ---- signals (per coin, chronological) ----
    sig = {}  # variant -> int8 array (+1 long, -1 short, 0 none)
    imb = df["imbalance"].values
    pct = df["imb_pctile"].values
    coin_arr = df["coin"].values
    # (c) extreme
    sig["c-follow"] = np.where((pct >= 0.99), 1, np.where((pct <= 0.01), -1, 0)).astype(np.int8)
    sig["c-fade"] = np.where((pct <= 0.01), 1, np.where((pct >= 0.99), -1, 0)).astype(np.int8)
    # (d) D1: 3 consecutive retained bars, same sign, each |imb|>=0.2
    buy = (imb >= 0.2).astype(np.int8)
    sell = (imb <= -0.2).astype(np.int8)
    # rolling 3-sum per coin, resetting at coin boundaries: use pandas groupby rolling via shift within coin
    df["_buy"] = buy; df["_sell"] = sell
    b3 = g["_buy"].transform(lambda s: s.rolling(3, min_periods=3).sum()).values
    s3 = g["_sell"].transform(lambda s: s.rolling(3, min_periods=3).sum()).values
    d1_dir = np.where(b3 == 3, 1, np.where(s3 == 3, -1, 0)).astype(np.int8)
    sig["D1-follow"] = d1_dir
    sig["D1-fade"] = (-d1_dir).astype(np.int8)
    # (d) D2: 4-bar cumulative imbalance, trailing percentile of the sum
    df["_imb"] = imb
    s4 = g["_imb"].transform(lambda s: s.rolling(4, min_periods=4).sum()).values
    d2_pct = np.full(len(df), np.nan)
    for coin, idx in df.groupby("coin", sort=False).groups.items():
        idx = np.asarray(sorted(idx))
        d2_pct[idx] = trailing_pctile_4sum(s4[idx], w)
    df["d2_pct"] = d2_pct
    sig["D2-follow"] = np.where(d2_pct >= 0.90, 1, np.where(d2_pct <= 0.10, -1, 0)).astype(np.int8)
    sig["D2-fade"] = np.where(d2_pct <= 0.10, 1, np.where(d2_pct >= 0.90, -1, 0)).astype(np.int8)

    ts = df["ts"].values
    out = {"timeframe": tf, "W": w, "common_window": ["2024-09-01", END[tf][:10]],
           "retained_rows": int(len(df)), "coins": sorted(df["coin"].unique().tolist()),
           "split_cutoff_utc": str(cutoff), "base_rates": base, "variants": {}}
    # per-coin base rates per horizon (for per-coin diffs)
    coin_base = {}
    for coin, sub in df.groupby("coin"):
        coin_base[coin] = {}
        for h in (1, 4):
            r = sub[f"r{h}"].values; m = ~np.isnan(r)
            coin_base[coin][h] = {"Pup": float(np.mean(r[m] > 0)) if m.any() else float("nan"),
                                  "Pdown": float(np.mean(r[m] < 0)) if m.any() else float("nan")}

    for name, d in sig.items():
        v = {"raw_signals_long": int(np.sum(d == 1)), "raw_signals_short": int(np.sum(d == -1)),
             "raw_signals_total": int(np.sum(d != 0)), "horizons": {}, "pnl_4bar": None}
        for h in (1, 4):
            r = df[f"r{h}"].values
            valid = (d != 0) & ~np.isnan(r)
            cell = direction_cell(d, r, valid, base[h], coin_arr, coin_base, h, ts, cutoff, df, h)
            v["horizons"][str(h)] = cell
        v["pnl_4bar"] = pnl(d, df, ts)
        out["variants"][name] = v
    return out

def hit_stats(d, r, mask, pup, pdown):
    """mask: signals with return available. Returns dict with pooled + per-side."""
    n = int(mask.sum())
    if n == 0:
        return {"n": 0, "hit_rate": None, "base_pooled": None, "diff_pooled": None,
                "long": {"n": 0, "hit_rate": None, "base": pup, "diff": None},
                "short": {"n": 0, "hit_rate": None, "base": pdown, "diff": None}}
    dd = d[mask]; rr = r[mask]
    hit = ((dd == 1) & (rr > 0)) | ((dd == -1) & (rr < 0))
    hr = float(hit.mean())
    res = {"n": n, "hit_rate": hr}
    out = {}
    for side, sgn, b in (("long", 1, pup), ("short", -1, pdown)):
        m = dd == sgn
        nn = int(m.sum())
        if nn:
            h = float(hit[m].mean())
            out[side] = {"n": nn, "hit_rate": h, "base": b, "diff": h - b}
        else:
            out[side] = {"n": 0, "hit_rate": None, "base": b, "diff": None}
    nl, ns = out["long"]["n"], out["short"]["n"]
    base_pool = (nl * pup + ns * pdown) / n if n else None
    res.update(out)
    res["base_pooled"] = base_pool
    res["diff_pooled"] = hr - base_pool if base_pool is not None else None
    return res

def direction_cell(d, r, valid, base_h, coin_arr, coin_base, h, ts, cutoff, df, horizon):
    cell = hit_stats(d, r, valid, base_h["Pup"], base_h["Pdown"])
    # split-sample: base recomputed within each half's all-bars universe
    for label, half_mask_all in (("first70", ts <= cutoff), ("last30", ts > cutoff)):
        # base within half
        rr_all = r[half_mask_all]; mm = ~np.isnan(rr_all)
        pup_h = float(np.mean(rr_all[mm] > 0)) if mm.any() else None
        pdown_h = float(np.mean(rr_all[mm] < 0)) if mm.any() else None
        cell[label] = hit_stats(d, r, valid & half_mask_all, pup_h, pdown_h)
    # per-coin agreement (diff vs that coin's own base, weighted by side mix)
    per_coin = {}
    beat = lose = tie = 0
    for coin in sorted(coin_base):
        m = valid & (coin_arr == coin)
        cb = coin_base[coin][horizon]
        st = hit_stats(d, r, m, cb["Pup"], cb["Pdown"])
        per_coin[coin] = st
        if st["n"] == 0 or st["diff_pooled"] is None:
            continue
        if st["diff_pooled"] > 0: beat += 1
        elif st["diff_pooled"] < 0: lose += 1
        else: tie += 1
    ranked = sorted(((c, s) for c, s in per_coin.items()
                     if s["n"] >= 100 and s["diff_pooled"] is not None),
                    key=lambda kv: kv[1]["diff_pooled"])
    cell["per_coin"] = per_coin
    cell["per_coin_summary"] = {
        "coins_beat_base": beat, "coins_lose_to_base": lose, "coins_tie": tie,
        "best_coin": {"coin": ranked[-1][0], "diff": ranked[-1][1]["diff_pooled"],
                      "hit_rate": ranked[-1][1]["hit_rate"], "n": ranked[-1][1]["n"]} if ranked else None,
        "worst_coin": {"coin": ranked[0][0], "diff": ranked[0][1]["diff_pooled"],
                       "hit_rate": ranked[0][1]["hit_rate"], "n": ranked[0][1]["n"]} if ranked else None,
        "best_worst_min_n": 100}
    return cell

def pnl(d, df, ts):
    r = np.column_stack([df[f"r{k}"].values for k in (1, 2, 3, 4)])  # (n,4)
    valid = (d != 0) & ~np.isnan(r).any(axis=1)
    dd = d[valid]; rr = r[valid]; tt = ts[valid]; cc = df["coin"].values[valid]
    n = len(dd)
    if n == 0:
        return {"trades": 0}
    # exit: first bar k where SL or TP hits (on close return), else k=4
    sl_hit = np.where(dd[:, None] == 1, rr <= SL, rr >= -SL)   # long: ret<=-1%; short: ret>=+1%
    tp_hit = np.where(dd[:, None] == 1, rr >= TP, rr <= -TP)
    hit = sl_hit | tp_hit
    has_hit = hit.any(axis=1)
    first = np.where(has_hit, hit.argmax(axis=1), 3)
    exit_ret = rr[np.arange(n), first]
    gross = dd * exit_ret
    net = gross - FEE
    win = net > 0
    # Equity curve: FIXED STAKE per trade (uniform backtest). Additive cumulative
    # net return, starting at 0 (percentage points of one stake). Full-equity
    # compounding is meaningless here: with up to 362k overlapping signals at a
    # negative mean per trade it saturates at -100% for every variant, so it is
    # reported only as a secondary note. Max drawdown = worst peak-to-trough
    # drop of the additive cumulative curve, in pp of stake.
    order = np.lexsort((cc, tt))
    net_sorted = net[order]
    cum = np.concatenate([[0.0], np.cumsum(net_sorted)])
    peak = np.maximum.accumulate(cum)
    max_dd_pp = float((cum - peak).min() * 100)
    comp = float((np.prod(1.0 + net_sorted) - 1.0) * 100)
    return {"trades": int(n),
            "win_rate": float(win.mean()),
            "wins": int(win.sum()), "losses": int((~win).sum()),
            "net_per_trade_pct": float(net.mean() * 100),
            "net_per_trade_median_pct": float(np.median(net) * 100),
            "total_net_pct_sum": float(net.sum() * 100),
            "compounded_total_pct_note": comp,
            "final_equity_additive_pp": float(cum[-1] * 100),
            "max_drawdown_pp_of_stake": max_dd_pp,
            "max_drawdown_note": "Additive fixed-stake equity curve (cumulated per-trade net %, start 0); max DD is worst peak-to-trough drop in pp of one stake. Compounded full-equity total shown separately and saturates near -100% for all variants given the large trade counts at negative mean per trade.",
            "exit_breakdown": {"stop_loss": int(np.sum(has_hit & sl_hit[np.arange(n), first])),
                               "take_profit": int(np.sum(has_hit & tp_hit[np.arange(n), first])),
                               "held_to_4bars": int(np.sum(~has_hit))},
            "note": "Entry at signal-bar close; SL -1.0% / TP +1.5% checked on closes of next 4 bars (first hit wins); else exit at 4th-bar close; 0.15% round-trip fees; equity curve is additive fixed-stake (cumulated per-trade net %, trades ordered by ts then coin); signals lacking 4 forward closes excluded."}

def main():
    results = {}
    for tf, fname in (("15m", "proxy_15m.csv.gz"), ("1h", "proxy_1h.csv.gz")):
        print(f"=== {tf} ===", flush=True)
        results[tf] = analyse_tf(tf, BASE / fname)
        print(f"done {tf}", flush=True)
    out = {"method": ("Signals at close of signal bar; forward returns on consecutive RETAINED rows; "
                      "imb_pctile filtered notna for rule (c); D2 trailing percentile of 4-bar imbalance sum "
                      "over strictly prior W bars (672 15m / 720 1h), mean-tie method; D1 = 3 consecutive "
                      "retained bars same sign each |imb|>=0.2; common window 2024-09-01..2026-11-26; "
                      "hit = return sign matches traded direction (r==0 counts as miss); "
                      "base = pooled P(up)/P(down) for that TF/horizon; pooled diff uses side-weighted base; "
                      "per-coin diff uses that coin's own base; split cutoff = 70th pctile of pooled retained ts."),
           "results": results}
    (BASE / "worker3_extreme_persistent.json").write_text(json.dumps(out, indent=2))
    print("JSON written")

if __name__ == "__main__":
    main()
