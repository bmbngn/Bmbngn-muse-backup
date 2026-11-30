"""Worker 4 (retry) — Stage 2 aggTrades spot check.
Window: 2026-11-19 00:00 UTC -> 2026-11-25 23:45 UTC (7 days, 672 x 15m bars/coin).
Coins: BTCUSDT, PEPEUSDT spot aggTrades from data.binance.vision (daily zips).
Whale (primary): single aggTrade notional >= $100,000.
Whale (alt): notional >= 10x coin median trade notional (median from 1-in-50 systematic sample).
is_buyer_maker=True  => buyer was maker => taker SOLD. Taker buy = NOT is_buyer_maker.
No lookahead: flow aggregated within bar t only; forward returns from bar t close.
"""
import zipfile, io, json, math
import numpy as np
import pandas as pd

DAYS = ["2026-11-19","2026-11-20","2026-11-21","2026-11-22","2026-11-23","2026-11-24","2026-11-25"]
SYMS = {"BTCUSDT": "BTC", "PEPEUSDT": "PEPE"}
WIN_START = pd.Timestamp("2026-11-19 00:00:00", tz="UTC")
WIN_END = pd.Timestamp("2026-11-26 00:00:00", tz="UTC")  # exclusive
COLS = ["agg_id","price","qty","first_id","last_id","ts","is_buyer_maker","is_best_match"]
PRIMARY = 100_000.0

def bar_floor(ts_us):
    # ts in microseconds -> 15m bar start (epoch seconds // 900 * 900)
    sec = ts_us // 1_000_000
    return (sec // 900) * 900

results = {}
per_bar_rows = []  # one row per bar per coin per threshold set

for sym, coin in SYMS.items():
    total_trades = 0
    total_notional = 0.0
    sample_notional = []  # 1-in-50 systematic sample for median
    # Pass 1: totals + sampled notionals + $100k per-bar aggregates
    bars100 = {}  # bar_epoch -> [buy_not, sell_not, buy_n, sell_n, trades, notional]
    for d in DAYS:
        zpath = f"/tmp/whale4/{sym}-aggTrades-{d}.zip"
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as f:
                # read in chunks; no header in file
                for chunk in pd.read_csv(f, header=None, names=COLS,
                                         usecols=["price","qty","ts","is_buyer_maker"],
                                         dtype={"price": np.float64, "qty": np.float64,
                                                "ts": np.int64, "is_buyer_maker": bool},
                                         chunksize=500_000):
                    notional = (chunk["price"] * chunk["qty"]).to_numpy()
                    buy = (~chunk["is_buyer_maker"]).to_numpy()
                    total_trades += len(chunk)
                    total_notional += float(notional.sum())
                    sample_notional.append(notional[::50])
                    # $100k whale mask
                    w = notional >= PRIMARY
                    if w.any():
                        bars = (chunk["ts"].to_numpy() // 1_000_000 // 900) * 900
                        wb = bars[w]; wn = notional[w]; wbuy = buy[w]
                        # aggregate via pandas groupby on the whale subset only
                        dfw = pd.DataFrame({"bar": wb, "not": wn, "buy": wbuy})
                        g = dfw.groupby("bar").apply(
                            lambda g_: pd.Series({
                                "w_buy_not": g_.loc[g_["buy"], "not"].sum(),
                                "w_sell_not": g_.loc[~g_["buy"], "not"].sum(),
                                "w_buy_n": int(g_["buy"].sum()),
                                "w_sell_n": int((~g_["buy"]).sum())}))
                        for b, r in g.iterrows():
                            e = bars100.setdefault(int(b), [0.0,0.0,0,0,0,0.0])
                            e[0] += float(r["w_buy_not"]); e[1] += float(r["w_sell_not"])
                            e[2] += int(r["w_buy_n"]); e[3] += int(r["w_sell_n"])
                    # per-bar totals (all trades) for every bar touched
                    bars_all = (chunk["ts"].to_numpy() // 1_000_000 // 900) * 900
                    dfa = pd.DataFrame({"bar": bars_all, "not": notional})
                    ga = dfa.groupby("bar")["not"].agg(["sum","count"])
                    for b, r in ga.iterrows():
                        e = bars100.setdefault(int(b), [0.0,0.0,0,0,0,0.0])
                        e[4] += int(r["count"]); e[5] += float(r["sum"])
    sample = np.concatenate(sample_notional)
    med = float(np.median(sample))
    alt_thr = 10.0 * med
    # Pass 2: alt-threshold per-bar aggregates
    bars_alt = {}
    for d in DAYS:
        zpath = f"/tmp/whale4/{sym}-aggTrades-{d}.zip"
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as f:
                for chunk in pd.read_csv(f, header=None, names=COLS,
                                         usecols=["price","qty","ts","is_buyer_maker"],
                                         dtype={"price": np.float64, "qty": np.float64,
                                                "ts": np.int64, "is_buyer_maker": bool},
                                         chunksize=500_000):
                    notional = (chunk["price"] * chunk["qty"]).to_numpy()
                    buy = (~chunk["is_buyer_maker"]).to_numpy()
                    w = notional >= alt_thr
                    if not w.any():
                        continue
                    bars = (chunk["ts"].to_numpy() // 1_000_000 // 900) * 900
                    dfw = pd.DataFrame({"bar": bars[w], "not": notional[w], "buy": buy[w]})
                    g = dfw.groupby("bar").apply(
                        lambda g_: pd.Series({
                            "w_buy_not": g_.loc[g_["buy"], "not"].sum(),
                            "w_sell_not": g_.loc[~g_["buy"], "not"].sum(),
                            "w_buy_n": int(g_["buy"].sum()),
                            "w_sell_n": int((~g_["buy"]).sum())}))
                    for b, r in g.iterrows():
                        e = bars_alt.setdefault(int(b), [0.0,0.0,0,0])
                        e[0] += float(r["w_buy_not"]); e[1] += float(r["w_sell_not"])
                        e[2] += int(r["w_buy_n"]); e[3] += int(r["w_sell_n"])
    # Build per-bar frame over the full 672-bar grid
    grid = pd.date_range(WIN_START, WIN_END - pd.Timedelta(minutes=15), freq="15min", tz="UTC")
    grid_epoch = (grid.astype(np.int64) // 10**9).to_numpy()
    w_buy_not100 = np.array([bars100.get(int(b), [0,0,0,0,0,0])[0] for b in grid_epoch])
    w_sell_not100 = np.array([bars100.get(int(b), [0,0,0,0,0,0])[1] for b in grid_epoch])
    w_n100 = np.array([bars100.get(int(b), [0,0,0,0,0,0])[2] + bars100.get(int(b), [0,0,0,0,0,0])[3] for b in grid_epoch])
    w_buy_alt = np.array([bars_alt.get(int(b), [0,0,0,0])[0] for b in grid_epoch])
    w_sell_alt = np.array([bars_alt.get(int(b), [0,0,0,0])[1] for b in grid_epoch])
    w_n_alt = np.array([bars_alt.get(int(b), [0,0,0,0])[2] + bars_alt.get(int(b), [0,0,0,0])[3] for b in grid_epoch])
    trades = np.array([bars100.get(int(b), [0,0,0,0,0,0])[4] for b in grid_epoch])
    bar_not = np.array([bars100.get(int(b), [0,0,0,0,0,0])[5] for b in grid_epoch])
    tot100 = w_buy_not100 + w_sell_not100
    tot_alt = w_buy_alt + w_sell_alt
    df = pd.DataFrame({
        "coin": coin, "ts": grid,
        "trades": trades, "bar_notional": bar_not,
        "w100_buy": w_buy_not100, "w100_sell": w_sell_not100, "w100_n": w_n100,
        "walt_buy": w_buy_alt, "walt_sell": w_sell_alt, "walt_n": w_n_alt,
    })
    df["w100_imb"] = np.where(tot100 > 0, (w_buy_not100 - w_sell_not100) / np.where(tot100 > 0, tot100, 1), np.nan)
    df["walt_imb"] = np.where(tot_alt > 0, (w_buy_alt - w_sell_alt) / np.where(tot_alt > 0, tot_alt, 1), np.nan)
    per_bar_rows.append(df)
    results[coin] = {
        "total_trades": int(total_trades),
        "total_notional_usd": float(total_notional),
        "median_trade_notional_usd_sampled_1in50": med,
        "sample_n": int(len(sample)),
        "alt_threshold_usd_10x_median": float(alt_thr),
        "whale100_trades": int(w_n100.sum()),
        "whale100_buy_trades": int(sum(bars100.get(int(b), [0,0,0,0,0,0])[2] for b in grid_epoch)),
        "whale100_sell_trades": int(sum(bars100.get(int(b), [0,0,0,0,0,0])[3] for b in grid_epoch)),
        "whale100_notional_usd": float(tot100.sum()),
        "whale100_buy_notional_usd": float(w_buy_not100.sum()),
        "whale100_sell_notional_usd": float(w_sell_not100.sum()),
        "whale100_share_of_total_notional": float(tot100.sum() / total_notional),
        "whale_alt_trades": int(w_n_alt.sum()),
        "whale_alt_notional_usd": float(tot_alt.sum()),
        "whale_alt_share_of_total_notional": float(tot_alt.sum() / total_notional),
        "bars_with_whale100": int((tot100 > 0).sum()),
        "bars_with_whale_alt": int((tot_alt > 0).sum()),
        "bars_total_grid": int(len(grid)),
        "bars_with_any_trade": int((trades > 0).sum()),
        "mean_trades_per_bar": float(trades.mean()),
        "median_whale100_trades_per_bar_with_whale": float(np.median(w_n100[tot100 > 0])) if (tot100 > 0).any() else None,
    }
    print(f"{coin}: trades={total_trades:,} notional=${total_notional:,.0f} median=${med:,.2f} alt_thr=${alt_thr:,.0f} "
          f"whale100 n={int(w_n100.sum()):,} (${tot100.sum():,.0f}, {100*tot100.sum()/total_notional:.1f}%) "
          f"alt n={int(w_n_alt.sum()):,} (${tot_alt.sum():,.0f}) bars_w100={(tot100>0).sum()}/672", flush=True)

whale = pd.concat(per_bar_rows, ignore_index=True)
whale.to_csv("/tmp/whale4/whale_bars.csv", index=False)

# ---- Proxy + forward returns on the same bars ----
proxy = pd.read_csv("/home/hatch/workspace/gate-scanner/research/whale-flow/proxy_15m.csv.gz",
                    usecols=["coin", "ts", "close", "imbalance"], parse_dates=["ts"])
proxy["ts"] = pd.to_datetime(proxy["ts"], utc=True)
proxy = proxy[(proxy["coin"].isin(["BTC", "PEPE"])) &
              (proxy["ts"] >= WIN_START) & (proxy["ts"] < WIN_END)].copy()
proxy = proxy.sort_values(["coin", "ts"])
# forward returns from consecutive retained rows within coin (per definitions §5)
proxy["close_next1"] = proxy.groupby("coin")["close"].shift(-1)
proxy["close_next4"] = proxy.groupby("coin")["close"].shift(-4)
proxy["r1"] = proxy["close_next1"] / proxy["close"] - 1
proxy["r4"] = proxy["close_next4"] / proxy["close"] - 1
proxy["base_up_r1"] = (proxy["r1"] > 0)
proxy["base_up_r4"] = (proxy["r4"] > 0)

m = whale.merge(proxy, on=["coin", "ts"], how="inner")
m.to_csv("/tmp/whale4/merged.csv", index=False)
print(f"merged bars: {len(m)} (BTC {(m['coin']=='BTC').sum()}, PEPE {(m['coin']=='PEPE').sum()})")

def corr(a, b):
    d = pd.DataFrame({"a": a, "b": b}).dropna()
    return (float(d["a"].corr(d["b"], method="pearson")), int(len(d)))

def decile_test(df, imb_col, ret_col, label):
    d = df.dropna(subset=[imb_col, ret_col]).copy()
    if len(d) < 100:
        return {"label": label, "n_total": int(len(d)), "note": "n<100, skipped"}
    thr = d[imb_col].quantile(0.90)
    top = d[d[imb_col] >= thr]
    bot = d[d[imb_col] <= d[imb_col].quantile(0.10)]
    base = float((d[ret_col] > 0).mean())
    return {"label": label, "n_total": int(len(d)), "thr90": float(thr),
            "top_n": int(len(top)), "top_follow_hit": float((top[ret_col] > 0).mean()),
            "top_fade_hit": float((top[ret_col] < 0).mean()),
            "bot_n": int(len(bot)), "bot_follow_hit": float((bot[ret_col] > 0).mean()),
            "bot_fade_hit": float((bot[ret_col] < 0).mean()),
            "base_up_rate": base}

out = {"window": ["2026-11-19", "2026-11-25"], "coins": results, "merged_bars": int(len(m)),
       "proxy_bars_in_window": {c: int((proxy["coin"] == c).sum()) for c in ["BTC", "PEPE"]}}
tests = {}
for coin in ["BTC", "PEPE", "POOLED"]:
    d = m if coin == "POOLED" else m[m["coin"] == coin]
    t = {}
    t["n_bars"] = int(len(d))
    t["n_whale100_defined"] = int(d["w100_imb"].notna().sum())
    t["n_whale_alt_defined"] = int(d["walt_imb"].notna().sum())
    t["corr_w100_imb_r1"], t["n_corr_w100_r1"] = corr(d["w100_imb"], d["r1"])
    t["corr_w100_imb_r4"], t["n_corr_w100_r4"] = corr(d["w100_imb"], d["r4"])
    t["corr_walt_imb_r1"], t["n_corr_walt_r1"] = corr(d["walt_imb"], d["r1"])
    t["corr_walt_imb_r4"], t["n_corr_walt_r4"] = corr(d["walt_imb"], d["r4"])
    t["corr_proxy_imb_r1"], t["n_corr_proxy_r1"] = corr(d["imbalance"], d["r1"])
    t["corr_proxy_imb_r4"], t["n_corr_proxy_r4"] = corr(d["imbalance"], d["r4"])
    t["corr_w100_vs_proxy"], t["n_corr_w100_proxy"] = corr(d["w100_imb"], d["imbalance"])
    t["corr_walt_vs_proxy"], t["n_corr_walt_proxy"] = corr(d["walt_imb"], d["imbalance"])
    t["corr_abs_w100_abs_r1"], _ = corr(d["w100_imb"].abs(), d["r1"].abs())
    t["corr_abs_proxy_abs_r1"], _ = corr(d["imbalance"].abs(), d["r1"].abs())
    t["base_up_r1"] = float((d["r1"] > 0).mean()) if d["r1"].notna().any() else None
    t["base_up_r4"] = float((d["r4"] > 0).mean()) if d["r4"].notna().any() else None
    t["decile_w100_r1"] = decile_test(d, "w100_imb", "r1", "whale100_top_decile_r1")
    t["decile_proxy_r1"] = decile_test(d, "imbalance", "r1", "proxy_top_decile_r1")
    t["decile_w100_r4"] = decile_test(d, "w100_imb", "r4", "whale100_top_decile_r4")
    t["decile_proxy_r4"] = decile_test(d, "imbalance", "r4", "proxy_top_decile_r4")
    tests[coin] = t
out["tests"] = tests
print(json.dumps(tests, indent=1, default=float))
with open("/tmp/whale4/results_draft.json", "w") as f:
    json.dump(out, f, indent=1, default=float)
print("DONE")
