"""Worker 2: rules (a) follow-the-flow and (b) fade-the-flow at top decile.
Chronological, no lookahead (imb_pctile already trailing-only).
Forward returns use consecutive RETAINED rows per coin.
Common window 2024-09-01 -> 2026-11-26 UTC (15m end 23:00, 1h end 21:00 per definitions).
Hit: LONG hit if r>0, SHORT hit if r<0 (r==0 = miss).
P&L: TP/SL evaluated on closes of next 4 bars only (no intrabar H/L in data);
exit at first breaching close, realised return = that close's return (not clipped
to TP/SL level); if no breach, exit at 4th bar close. Minus 0.15% round-trip fees.
Equity curve: cumulative sum of per-trade net returns, trades sorted by (ts, coin).
"""
import json, gzip
import numpy as np
import pandas as pd

BASE = "/home/hatch/workspace/gate-scanner/research/whale-flow"
COINS = ["BTC","ETH","BNB","SOL","PEPE","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
END = {"15m": pd.Timestamp("2026-11-26 23:00", tz="UTC"),
       "1h": pd.Timestamp("2026-11-26 21:00", tz="UTC")}
START = pd.Timestamp("2024-09-01", tz="UTC")
FEE = 0.0015; SL = -0.01; TP = 0.015

def load(tf):
    f = f"{BASE}/proxy_{tf}.csv.gz"
    df = pd.read_csv(f, parse_dates=["ts"])
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    df = df[(df["ts"] >= START) & (df["ts"] <= END[tf])].copy()
    df = df.sort_values(["coin", "ts"]).reset_index(drop=True)
    # forward returns from consecutive retained rows
    df["close_next1"] = df.groupby("coin")["close"].shift(-1)
    df["close_next4"] = df.groupby("coin")["close"].shift(-4)
    df["r1"] = df["close_next1"] / df["close"] - 1
    df["r4"] = df["close_next4"] / df["close"] - 1
    # next 4 closes for P&L path
    for k in (1, 2, 3, 4):
        df[f"c{k}"] = df.groupby("coin")["close"].shift(-k)
    df = df[df["imb_pctile"].notna()].copy()
    return df

def side_stats(sub, rcol, direction, base_pop):
    """direction +1 LONG, -1 SHORT. base_pop = population P(up) if LONG else P(down)."""
    n = len(sub)
    if n == 0:
        return {"n": 0, "hit_rate": None, "base": None, "diff": None}
    r = sub[rcol].values
    hits = (r > 0) if direction == 1 else (r < 0)
    hit = float(hits.mean())
    return {"n": int(n), "hit_rate": round(hit, 6), "base": round(float(base_pop), 6),
            "diff": round(hit - float(base_pop), 6)}

def pooled_stats(sub_long, sub_short, rcol, base_up, base_down):
    """Pooled hit rate; pooled base = (nL*P_up + nS*P_down)/(nL+nS) using POPULATION bases."""
    n = len(sub_long) + len(sub_short)
    if n == 0:
        return {"n": 0, "hit_rate": None, "base": None, "diff": None}
    hl = (sub_long[rcol].values > 0).sum() if len(sub_long) else 0
    hs = (sub_short[rcol].values < 0).sum() if len(sub_short) else 0
    hit = (hl + hs) / n
    base = (len(sub_long) * base_up + len(sub_short) * base_down) / n
    return {"n": int(n), "hit_rate": round(hit, 6), "base": round(base, 6),
            "diff": round(hit - base, 6)}

def pnl(sub_long, sub_short):
    """Uniform P&L on 4-bar setup. Returns dict. sub_* must have c1..c4, close."""
    trades = []  # (ts, coin, net_ret)
    for sub, direction in ((sub_long, 1), (sub_short, -1)):
        if len(sub) == 0:
            continue
        closes = sub[["c1", "c2", "c3", "c4"]].values
        entry = sub["close"].values
        rets = closes / entry[:, None] - 1.0  # close-to-close per bar
        # signed return for the traded direction
        srets = rets * direction
        # exit: first bar where sret >= TP or sret <= SL ; else bar 4
        hit_tp = srets >= TP
        hit_sl = srets <= SL
        breach = hit_tp | hit_sl
        has_breach = breach.any(axis=1)
        first = np.where(has_breach, breach.argmax(axis=1), 3)
        gross = srets[np.arange(len(sub)), first]
        net = gross - FEE
        for ts, coin, nr, gr in zip(sub["ts"].values, sub["coin"].values, net, gross):
            trades.append((str(ts), str(coin), float(nr), float(gr)))
    if not trades:
        return {"trades": 0, "win_rate": None, "net_pnl_per_trade": None,
                "total_net_pnl": None, "max_drawdown": None}
    tdf = pd.DataFrame(trades, columns=["ts", "coin", "net", "gross"])
    tdf["ts"] = pd.to_datetime(tdf["ts"], utc=True)
    tdf = tdf.sort_values(["ts", "coin"]).reset_index(drop=True)
    net = tdf["net"].values
    wins = (net > 0).sum()
    eq = np.concatenate([[0.0], np.cumsum(net)])
    peak = np.maximum.accumulate(eq)
    dd = float((peak - eq).min() * -1) if False else float(np.max(peak - eq))
    # max drawdown as positive magnitude
    return {"trades": int(len(tdf)), "win_rate": round(float(wins / len(tdf)), 6),
            "net_pnl_per_trade": round(float(net.mean()), 6),
            "total_net_pnl": round(float(net.sum()), 6),
            "max_drawdown": round(dd, 6),
            "gross_pnl_per_trade": round(float(tdf["gross"].mean()), 6)}

results = {}
per_coin_detail = {}

for tf in ("15m", "1h"):
    df = load(tf)
    # base rates pooled (all retained bars with forward return available)
    bases = {}
    for rcol in ("r1", "r4"):
        v = df[rcol].dropna().values
        bases[rcol] = {"n": int(len(v)), "P_up": round(float((v > 0).mean()), 6),
                       "P_down": round(float((v < 0).mean()), 6),
                       "P_flat": round(float((v == 0).mean()), 6)}
    results[tf] = {"retained_rows_after_pctile_filter": int(len(df)),
                   "base_rates": bases}
    # global 70/30 time split: cutoff at 70th percentile of retained-bar timestamps
    cutoff = df["ts"].quantile(0.70)
    results[tf]["split_cutoff_ts"] = str(cutoff)
    for rule, (long_cond, short_cond) in {
        "follow": (df["imb_pctile"] >= 0.90, df["imb_pctile"] <= 0.10),
        "fade": (df["imb_pctile"] <= 0.10, df["imb_pctile"] >= 0.90),
    }.items():
        # NOTE: long_cond/short_cond built on df before rule loop; recompute per rule below
        pass
    # redo cleanly per rule
    for rule in ("follow", "fade"):
        if rule == "follow":
            is_long = df["imb_pctile"] >= 0.90
            is_short = df["imb_pctile"] <= 0.10
        else:
            is_long = df["imb_pctile"] <= 0.10
            is_short = df["imb_pctile"] >= 0.90
        results[tf][rule] = {}
        for horizon, rcol in (("1bar", "r1"), ("4bar", "r4")):
            valid = df[rcol].notna()
            L = df[is_long & valid]
            S = df[is_short & valid]
            # population bases for this horizon (all retained bars with forward return)
            pop = df[rcol].dropna().values
            pop_up, pop_down = float((pop > 0).mean()), float((pop < 0).mean())
            cell = {
                "LONG": side_stats(L, rcol, 1, pop_up),
                "SHORT": side_stats(S, rcol, -1, pop_down),
                "POOLED": pooled_stats(L, S, rcol, pop_up, pop_down),
            }
            # split-sample: base recomputed within each half
            split = {}
            for half, mask_half in (("first70", df["ts"] < cutoff),
                                    ("last30", df["ts"] >= cutoff)):
                Lh = L[L["ts"] < cutoff] if half == "first70" else L[L["ts"] >= cutoff]
                Sh = S[S["ts"] < cutoff] if half == "first70" else S[S["ts"] >= cutoff]
                # population bases within this half (all bars in the half)
                pop_h = df[(df["ts"] < cutoff) if half == "first70" else (df["ts"] >= cutoff)][rcol].dropna().values
                pop_up_h, pop_down_h = float((pop_h > 0).mean()), float((pop_h < 0).mean())
                split[half] = {
                    "LONG": side_stats(Lh, rcol, 1, pop_up_h),
                    "SHORT": side_stats(Sh, rcol, -1, pop_down_h),
                    "POOLED": pooled_stats(Lh, Sh, rcol, pop_up_h, pop_down_h),
                }
            cell["split_sample"] = split
            # per-coin agreement: per-coin hit-minus-base (base = that coin's own P(up)/P(down))
            pc = []
            for coin in COINS:
                Lc = L[L["coin"] == coin]
                Sc = S[S["coin"] == coin]
                pop_c = df[(df["coin"] == coin)][rcol].dropna().values
                pop_up_c, pop_down_c = float((pop_c > 0).mean()), float((pop_c < 0).mean())
                pl = pooled_stats(Lc, Sc, rcol, pop_up_c, pop_down_c)
                pc.append({"coin": coin, "n": pl["n"], "hit_rate": pl["hit_rate"],
                           "base": pl["base"], "diff": pl["diff"],
                           "n_long": int(len(Lc)), "n_short": int(len(Sc))})
            beat = sum(1 for x in pc if x["diff"] is not None and x["diff"] > 0)
            lose = sum(1 for x in pc if x["diff"] is not None and x["diff"] < 0)
            tie = sum(1 for x in pc if x["diff"] is not None and x["diff"] == 0)
            ranked = sorted([x for x in pc if x["diff"] is not None],
                            key=lambda x: x["diff"])
            cell["per_coin"] = {"coins_beat_base": beat, "coins_lose_to_base": lose,
                                "coins_tie": tie, "best": ranked[-1], "worst": ranked[0],
                                "detail": pc}
            results[tf][rule][horizon] = cell
        # P&L on 4-bar setup only
        valid4 = df["r4"].notna() & df["c4"].notna()
        L4 = df[is_long & valid4]
        S4 = df[is_short & valid4]
        results[tf][rule]["pnl_4bar"] = pnl(L4, S4)
        results[tf][rule]["pnl_4bar"]["n_long_signals"] = int(len(L4))
        results[tf][rule]["pnl_4bar"]["n_short_signals"] = int(len(S4))

with open(f"{BASE}/worker2_follow_fade.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print(json.dumps({tf: {r: {h: results[tf][r][h]["POOLED"]
                           for h in ("1bar", "4bar")}
                        for r in ("follow", "fade")}
                  for tf in ("15m", "1h")}, indent=2))
print(json.dumps({tf: {r: results[tf][r]["pnl_4bar"] for r in ("follow", "fade")}
                  for tf in ("15m", "1h")}, indent=2))
print("split cutoffs:", {tf: results[tf]["split_cutoff_ts"] for tf in results})
print("base rates:", {tf: results[tf]["base_rates"] for tf in results})
