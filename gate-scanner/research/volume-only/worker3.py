#!/usr/bin/env python3
"""Worker 3 — VOLUME TREND, MAGNITUDE REPLICATION, STRADDLE feasibility.
Volume-only test, 24 coins, Sep 2024 - Nov 2026, Binance vision klines.

FIXED DEFINITIONS (written before results):
- Primary volume measure: QUOTE VOLUME (USDT), col 7 of Binance kline CSV.
- Signal bar t: a closed bar. Direction d = sign(close - open); doji (close==open) skipped.
- (e) VOLUME TREND: slope of log quote volume over the last N bars ending at t
  (OLS slope on log qvol, bars t-N+1..t, inclusive). Rising: slope > 0. Falling:
  slope < 0. Tested N=8 and N=24 at 15m, N=24 at 1h. Both arms trade IN the
  direction of the signal bar. Entry at close(t).
  Primary outcome: sign of return over NEXT 4 BARS (close(t+4)/close(t)-1).
  Secondary: next 1 bar. Base rate = unconditional P(up) per timeframe.
  P&L frame: SL = 1.5x signal-bar range, TP = 2x SL (= 3x range), time-stop 4
  bars, 0.15% round-trip fees. Range = (high-low)/close(t). Same-bar SL/TP
  touch resolves SL first (conservative). Time-stop exit at close(t+4).
- (2) MAGNITUDE: top-decile volume bar = quote volume in the top decile of the
  trailing 30 days (2880 bars at 15m, 720 at 1h, window ending at t inclusive;
  requires a full 30d window, so Sep 2024 is warmup). "Big" = |ret next 4 bars|
  >= 3% (sensitivity >= 2%, >= 5%). Reverse check: P(up | big move follows a
  volume spike) vs 50%.
- (3) STRADDLE (15m only): on a top-decile volume bar open BOTH a long and a
  short at close(t), 1 unit notional each (pair notional = 2). Each leg: stop at
  1.5x signal-bar range, TP at 3x signal-bar range on the winning leg, both legs
  closed at the 4-bar horizon. Fees 0.15% round trip PER LEG. Net per trade
  reported as % of pair notional (sum of leg nets / 2).
- Honesty: chronological, no lookahead (all signals use bars <= t only), n>=100
  to report a rate, split-sample first 70% / last 30% chronological per coin.
"""
import json, os, zipfile
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUTDIR = os.path.expanduser("~/workspace/gate-scanner/research/volume-only")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET", "AXS",
         "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR",
         "THETA", "UNI", "AAVE", "INJ"]
FEES = 0.0015
START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-12-01", tz="UTC")  # exclusive; data ends Nov 2026
HORIZON = 4

def load_coin(coin, tf):
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    frames = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".zip"):
            continue
        with zipfile.ZipFile(os.path.join(d, fn)) as z:
            with z.open(z.namelist()[0]) as f:
                frames.append(pd.read_csv(
                    f, header=None, usecols=[0, 1, 2, 3, 4, 7],
                    names=["ts", "open", "high", "low", "close", "qvol"]))
    df = pd.concat(frames, ignore_index=True)
    # Timestamps are ms in monthly zips but MICROSECONDS in the daily Nov-2026
    # zips; normalise per-frame on the raw integer before converting.
    ts = df["ts"].astype(np.int64)
    ts = np.where(ts > 10**14, ts // 1000, ts)
    df["ts"] = ts
    # safety: drop anything outside the plausible window in raw ms
    df = df[(df["ts"] >= 1725148800000) & (df["ts"] < 1796100000000)]
    df["ts"] = pd.to_datetime(df["ts"], unit="ms", utc=True)
    df = df[(df["ts"] >= START) & (df["ts"] < END)]
    df = df.sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
    return df

def rolling_slope(logv, N):
    """OLS slope of logv over trailing N bars ending at each index."""
    n = len(logv)
    x = np.arange(N, dtype=float)
    xm = x.mean(); sxx = ((x - xm) ** 2).sum()
    w = x - xm  # sums to 0
    y = np.asarray(logv, dtype=float)
    conv = np.convolve(y, w[::-1], mode="valid")
    out = np.full(n, np.nan)
    out[N - 1:] = conv / sxx
    return out

def simulate_leg(close, high, low, idx, entry, sl_d, tp_d, direction):
    """Vectorised single-leg simulation for signal indices idx.
    Returns (net_ret array, outcome array of 'TP'/'SL'/'TIME').
    SL/TP same-bar touch -> SL first (conservative)."""
    m = len(idx)
    net = np.full(m, np.nan)
    out = np.full(m, "", dtype=object)
    sl_p = entry * (1 - direction * sl_d)
    tp_p = entry * (1 + direction * tp_d)
    first_sl = np.full(m, 99, dtype=int)
    first_tp = np.full(m, 99, dtype=int)
    for k in range(1, HORIZON + 1):
        lo = low[idx + k]; hi = high[idx + k]
        if direction > 0:
            sl_hit = lo <= sl_p; tp_hit = hi >= tp_p
        else:
            sl_hit = hi >= sl_p; tp_hit = lo <= tp_p
        first_sl = np.where(sl_hit & (first_sl == 99), k, first_sl)
        first_tp = np.where(tp_hit & (first_tp == 99), k, first_tp)
    is_sl = (first_sl < 99) & (first_sl <= first_tp)
    is_tp = (first_tp < 99) & (first_tp < first_sl)
    is_time = ~(is_sl | is_tp)
    net[is_sl] = -sl_d[is_sl] - FEES
    net[is_tp] = tp_d[is_tp] - FEES
    net[is_time] = (close[idx[is_time] + HORIZON] / entry[is_time] - 1) * direction - FEES
    out[is_sl] = "SL"; out[is_tp] = "TP"; out[is_time] = "TIME"
    return net, out

def run():
    results = {"definitions": {
        "volume_measure": "quote volume (USDT), Binance kline col 7",
        "trend": "OLS slope of log quote volume over last N bars ending at signal close; rising slope>0, falling slope<0; trade in signal-bar direction; entry signal close",
        "trend_N": {"15m": [8, 24], "1h": [24]},
        "magnitude_top_decile": "quote volume >= 90th pct of trailing 30d (2880 bars 15m / 720 bars 1h), window ending at signal bar inclusive",
        "big": "|return next 4 bars| >= 3% (sensitivities >=2%, >=5%)",
        "straddle": "both long+short at signal close, 1 unit each; leg SL 1.5x signal range, leg TP 3x signal range, both closed at 4-bar horizon; 0.15% fees per leg; net as % of pair notional",
        "pnl_frame": "SL 1.5x signal-bar range, TP 2x SL, time-stop 4 bars, 0.15% round-trip fees, same-bar SL/TP touch resolves SL first",
        "fees": FEES, "window": "2024-09-01 to 2026-11-30"},
        "trend": {}, "magnitude": {}, "straddle": {}, "meta": {}}

    data = {}
    for tf in ("15", "1h"):
        for c in COINS:
            data[(c, tf)] = load_coin(c, tf)
    n15 = sum(len(data[(c, "15")]) for c in COINS)
    n1h = sum(len(data[(c, "1h")]) for c in COINS)
    results["meta"] = {
        "coins": COINS, "n_coins": len(COINS),
        "bars_15m_total": int(n15), "bars_1h_total": int(n1h),
        "date_range_15m": [str(min(data[(c, "15")]["ts"].min() for c in COINS)),
                           str(max(data[(c, "15")]["ts"].max() for c in COINS))],
        "date_range_1h": [str(min(data[(c, "1h")]["ts"].min() for c in COINS)),
                          str(max(data[(c, "1h")]["ts"].max() for c in COINS))],
        "bars_per_coin_15m": {c: int(len(data[(c, "15")])) for c in COINS},
        "bars_per_coin_1h": {c: int(len(data[(c, "1h")])) for c in COINS},
    }
    print("loaded", n15, "15m bars,", n1h, "1h bars", flush=True)

    # ================= (e) VOLUME TREND =================
    for tf, Ns in (("15", [8, 24]), ("1h", [24])):
        for N in Ns:
            key = f"{tf}m_N{N}" if tf == "15" else f"1h_N{N}"
            arms = {"rising": [], "falling": []}
            base_n4, base_up4, base_n1, base_up1 = 0, 0.0, 0, 0.0
            for c in COINS:
                df = data[(c, tf)]
                close = df["close"].values.astype(float)
                op = df["open"].values.astype(float)
                high = df["high"].values.astype(float)
                low = df["low"].values.astype(float)
                n = len(df)
                logv = np.log(np.maximum(df["qvol"].values.astype(float), 1e-12))
                slope = rolling_slope(logv, N)
                ret4 = np.full(n, np.nan); ret1 = np.full(n, np.nan)
                ret4[:n - 4] = close[4:] / close[:n - 4] - 1
                ret1[:n - 1] = close[1:] / close[:n - 1] - 1
                sig_dir = np.sign(close - op)
                # base rates
                v4 = ~np.isnan(ret4); v1 = ~np.isnan(ret1)
                base_n4 += int(v4.sum()); base_up4 += float((ret4[v4] > 0).sum())
                base_n1 += int(v1.sum()); base_up1 += float((ret1[v1] > 0).sum())
                valid = np.arange(N - 1, n - 4)
                valid = valid[(sig_dir[valid] != 0) & ~np.isnan(slope[valid])
                              & ~np.isnan(ret4[valid])]
                if len(valid) == 0:
                    continue
                entry = close[valid]
                rng = (high[valid] - low[valid]) / entry
                sl_d, tp_d = 1.5 * rng, 3.0 * rng
                d = sig_dir[valid].astype(int)
                # simulate per direction group (vectorised)
                net = np.full(len(valid), np.nan)
                out = np.full(len(valid), "", dtype=object)
                for direction in (1, -1):
                    m = d == direction
                    if not m.any():
                        continue
                    nm, om = simulate_leg(close, high, low, valid[m], entry[m],
                                          sl_d[m], tp_d[m], direction)
                    net[m] = nm; out[m] = om
                split_cut = int(n * 0.70)
                is_last30 = valid >= split_cut
                ok4 = (np.sign(ret4[valid]) == d).astype(int)
                ok1 = (np.sign(ret1[valid]) == d).astype(int)
                for arm_name, mask in (("rising", slope[valid] > 0),
                                       ("falling", slope[valid] < 0)):
                    for split, sm in (("all", np.ones(len(valid), bool)),
                                      ("first70", ~is_last30),
                                      ("last30", is_last30)):
                        mm = mask & sm
                        if not mm.any():
                            continue
                        arms[arm_name].append({
                            "split": split, "n": int(mm.sum()),
                            "hit4_n": int(ok4[mm].sum()),
                            "hit1_n": int(ok1[mm].sum()),
                            "pnl": net[mm].tolist(),
                            "outcomes": out[mm].tolist()})
            entry_out = {"base_P_up_next4": base_up4 / base_n4,
                         "base_P_up_next1": base_up1 / base_n1,
                         "base_n_next4": base_n4, "base_n_next1": base_n1,
                         "arms": {}}
            for arm_name, chunks in arms.items():
                entry_out["arms"][arm_name] = {}
                for split in ("all", "first70", "last30"):
                    cc = [x for x in chunks if x["split"] == split]
                    nn = sum(x["n"] for x in cc)
                    dd = {"n": nn}
                    if nn >= 100:
                        dd["hit_next4"] = sum(x["hit4_n"] for x in cc) / nn
                        dd["hit_next1"] = sum(x["hit1_n"] for x in cc) / nn
                    else:
                        dd["hit_next4"] = None; dd["hit_next1"] = None
                        dd["note"] = "n<100: no rate claim"
                    pnls = np.array([p for x in cc for p in x["pnl"] if p is not None])
                    outs = [o for x in cc for o in x["outcomes"]]
                    dd["pnl_trades"] = int(len(pnls))
                    if len(pnls):
                        dd["mean_net_per_trade"] = float(pnls.mean())
                        dd["total_net"] = float(pnls.sum())
                        dd["win_rate_TP"] = float(np.mean([o == "TP" for o in outs]))
                        dd["sl_rate"] = float(np.mean([o == "SL" for o in outs]))
                        dd["time_rate"] = float(np.mean([o == "TIME" for o in outs]))
                        eq = np.concatenate([[1.0], 1.0 + np.cumsum(pnls)])
                        dd["max_drawdown"] = float(
                            np.max(np.maximum.accumulate(eq) - eq))
                    entry_out["arms"][arm_name][split] = dd
            results["trend"][key] = entry_out
            print("trend done", key, flush=True)

    # ================= (2) MAGNITUDE REPLICATION =================
    for tf, win in (("15", 2880), ("1h", 720)):
        pooled = {"all": [], "first70": [], "last30": []}
        per_coin = {}
        for c in COINS:
            df = data[(c, tf)]
            close = df["close"].values.astype(float)
            qvol = df["qvol"].values.astype(float)
            n = len(df)
            ret4 = np.full(n, np.nan)
            ret4[:n - 4] = close[4:] / close[:n - 4] - 1
            thr = pd.Series(qvol).rolling(win, min_periods=win).quantile(0.9).values
            is_top = qvol >= thr
            split_cut = int(n * 0.70)
            idx = np.arange(win - 1, n - 4)
            idx = idx[~np.isnan(ret4[idx])]
            rows = [(bool(is_top[i]), float(ret4[i]),
                     "first70" if i < split_cut else "last30") for i in idx]
            per_coin[c] = rows
            for split in ("all", "first70", "last30"):
                rr = rows if split == "all" else [r for r in rows if r[2] == split]
                pooled[split].extend(rr)

        def mag_stats(rows):
            top = [r[1] for r in rows if r[0]]
            allr = [r[1] for r in rows]
            d = {"n_total": len(rows), "n_topdecile": len(top)}
            for thr_pct, lbl in ((0.02, "ge2"), (0.03, "ge3"), (0.05, "ge5")):
                d[f"P_big_{lbl}_given_top"] = (float(np.mean([abs(x) >= thr_pct for x in top]))
                                               if len(top) >= 100 else None)
                d[f"P_big_{lbl}_base"] = (float(np.mean([abs(x) >= thr_pct for x in allr]))
                                          if len(allr) >= 100 else None)
            big_top = [x for x in top if abs(x) >= 0.03]
            d["n_big_after_spike_ge3"] = len(big_top)
            d["P_up_given_big_after_spike"] = (float(np.mean([x > 0 for x in big_top]))
                                               if len(big_top) >= 100 else None)
            d["P_up_given_top"] = (float(np.mean([x > 0 for x in top]))
                                   if len(top) >= 100 else None)
            return d

        entry = {"pooled": {s: mag_stats(pooled[s]) for s in ("all", "first70", "last30")},
                 "per_coin": {c: mag_stats(per_coin[c]) for c in ("BTC", "ETH", "BNB")},
                 "per_coin_ge3_all": {}}
        for c in COINS:
            s = mag_stats(per_coin[c])
            entry["per_coin_ge3_all"][c] = {
                "n_topdecile": s["n_topdecile"],
                "P_big_ge3_given_top": s["P_big_ge3_given_top"],
                "P_big_ge3_base": s["P_big_ge3_base"],
                "P_up_given_top": s["P_up_given_top"]}
        results["magnitude"][tf] = entry
        print("magnitude done", tf, flush=True)

    # ================= (3) STRADDLE 15m =================
    strad = {"all": [], "first70": [], "last30": []}
    for c in COINS:
        df = data[(c, "15")]
        close = df["close"].values.astype(float)
        high = df["high"].values.astype(float)
        low = df["low"].values.astype(float)
        qvol = df["qvol"].values.astype(float)
        n = len(df)
        thr = pd.Series(qvol).rolling(2880, min_periods=2880).quantile(0.9).values
        is_top = qvol >= thr
        idx = np.arange(2879, n - 4)
        idx = idx[is_top[idx]]
        if len(idx) == 0:
            continue
        entry = close[idx]
        rng = (high[idx] - low[idx]) / entry
        sl_d, tp_d = 1.5 * rng, 3.0 * rng
        net_l, out_l = simulate_leg(close, high, low, idx, entry, sl_d, tp_d, 1)
        net_s, out_s = simulate_leg(close, high, low, idx, entry, sl_d, tp_d, -1)
        pair_net = (net_l + net_s) / 2.0
        split_cut = int(n * 0.70)
        for k, i in enumerate(idx):
            r = {"pair_net": float(pair_net[k]), "long_out": out_l[k],
                 "short_out": out_s[k], "long_ret": float(net_l[k]),
                 "short_ret": float(net_s[k]), "range_pct": float(rng[k])}
            split = "first70" if i < split_cut else "last30"
            strad[split].append(r); strad["all"].append(r)
        print("straddle coin done", c, len(idx), flush=True)
    s_out = {}
    for split in ("all", "first70", "last30"):
        rr = strad[split]
        d = {"n_trades": len(rr)}
        if rr:
            pnls = np.array([r["pair_net"] for r in rr])
            d["mean_net_per_trade_pair_notional"] = float(pnls.mean())
            d["total_net_pair_notional"] = float(pnls.sum())
            d["median_net_per_trade"] = float(np.median(pnls))
            d["win_rate_pair_net_positive"] = float(np.mean(pnls > 0))
            eq = np.concatenate([[1.0], 1.0 + np.cumsum(pnls)])
            d["max_drawdown"] = float(np.max(np.maximum.accumulate(eq) - eq))
            d["both_legs_SL"] = float(np.mean([(r["long_out"] == "SL" and r["short_out"] == "SL") for r in rr]))
            d["one_leg_TP"] = float(np.mean([(r["long_out"] == "TP") ^ (r["short_out"] == "TP") for r in rr]))
            d["both_legs_TP"] = float(np.mean([(r["long_out"] == "TP" and r["short_out"] == "TP") for r in rr]))
            d["one_TP_one_SL"] = float(np.mean([((r["long_out"] == "TP" and r["short_out"] == "SL") or (r["long_out"] == "SL" and r["short_out"] == "TP")) for r in rr]))
            d["mean_signal_range_pct"] = float(np.mean([r["range_pct"] for r in rr]))
            d["mean_long_leg_ret"] = float(np.mean([r["long_ret"] for r in rr]))
            d["mean_short_leg_ret"] = float(np.mean([r["short_ret"] for r in rr]))
            rb = d["mean_signal_range_pct"]
            d["breakeven_TP_plus_SL_rate_clean_case"] = float((3 * rb + 2 * FEES) / (4.5 * rb)) if rb > 0 else None
            d["breakeven_signal_range_for_TP_SL_outcome"] = float(2 * FEES / 1.5)
        s_out[split] = d
    results["straddle"] = s_out

    with open(os.path.join(OUTDIR, "worker3-trend-magnitude.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("WROTE", os.path.join(OUTDIR, "worker3-trend-magnitude.json"))

if __name__ == "__main__":
    run()
