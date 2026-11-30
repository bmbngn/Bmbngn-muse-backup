"""Worker B1 — trade-test STRATEGY S1 (Crash Bounce), rules FROZEN per brief.
Fresh instance, raw candle data only. No prior reports/memory read.

Rules (frozen):
- 4h bars. Signal at close of a 4h bar if close >=10% below previous 4h bar close.
- Buy at signal bar close (fill at close, zero slippage).
- Exit at close of 4th 4h bar after entry (16h hold). No stop, no target.
- One position per coin; skip signal while holding that coin.
- Sizing 2% of current equity per trade. Max 5 concurrent. If >5 signals at same
  bar close, take 5 with largest % drop; tie-break alphabetical by symbol.
- Fees 0.15% round trip (0.075% entry, 0.075% exit) on notional.
- Kill-switch: equity < $8.00 at any bar close -> liquidate open positions at that
  bar's closes (with exit fee) and stop trading entirely; rest sits in cash.
- Window 1 Sep 2024 -> 25 Nov 2026. Initial capital $10. Warmup 2 bars.

Accounting decisions (stated, not in brief):
- Entry fee: units = notional*(1-0.00075)/entry_price. Exit: proceeds =
  units*exit_price*(1-0.00075). Net trade return = proceeds/notional - 1.
- Simultaneous entries at one bar close share one equity snapshot taken after
  that bar's exits, marked at current closes (notional = 0.02 * that equity).
- Trades entered so late their 4th-bar exit falls past the window are liquidated
  at the last available bar close in-window (with exit fee) and counted as trades.
- Daily equity = cash + sum(units * latest close <= day end UTC). Max DD computed
  on the daily equity series.
- Second half = entries with entry time >= 2025-07-01 00:00 UTC; second-half
  equity base = daily equity at 2025-06-30 (last close <= 2025-07-01 00:00 UTC).
- Controls use the same fee model: (1-0.00075)^2 round trip.
"""
import csv, io, json, zipfile, glob, os
from datetime import datetime, timezone, timedelta
from collections import defaultdict

DATA = "/home/hatch/workspace/gate-scanner/research/data"
OUTDIR = "/home/hatch/workspace/gate-scanner/research/blank-slate-ml-100coin"

UNIVERSE = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
"ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX",
"ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY",
"NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC",
"BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET",
"FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA",
"COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX",
"XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]

WIN_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)  # open_time < this
HALF_START_MS = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
FEE_HALF = 0.00075
BAR_MS = 4 * 3600 * 1000

def load_coin(coin):
    d = os.path.join(DATA, coin.lower() + "_klines4h")
    assert os.path.isdir(d), f"missing dir {d}"
    rows = {}  # open_time_ms -> close
    nfiles = 0
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        nfiles += 1
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                text = z.read(name).decode()
                for line in text.splitlines():
                    if not line.strip():
                        continue
                    parts = line.split(",")
                    ot = int(parts[0])
                    if ot >= 10**14:
                        ot //= 1000
                    if ot < WIN_START_MS or ot >= WIN_END_MS:
                        continue
                    close = float(parts[4])
                    rows[ot] = close  # dedupe on open_time (last wins; HOT dup identical)
    bars = sorted(rows.items())  # (open_ms, close)
    closes = [(ot + BAR_MS - 1, c) for ot, c in bars]  # (close_time_ms, close)
    return bars, closes, nfiles

def main():
    # Load coin by coin
    coin_bars = {}   # coin -> list[(open_ms, close)]
    coin_closes = {} # coin -> list[(close_ms, close)]
    load_stats = {}
    for coin in UNIVERSE:
        bars, closes, nf = load_coin(coin)
        coin_bars[coin] = bars
        coin_closes[coin] = closes
        load_stats[coin] = {"bars": len(bars), "files": nf,
                            "first_open": bars[0][0] if bars else None,
                            "last_open": bars[-1][0] if bars else None}
    print(f"loaded {len(UNIVERSE)} coins, total bars={sum(v['bars'] for v in load_stats.values())}")

    # Precompute signals per coin: list of dicts indexed by bar position
    # signal at bar i (i>=1): drop = close[i]/close[i-1]-1 <= -0.10
    signals = {}  # coin -> {close_ms: (bar_idx, drop)}
    for coin in UNIVERSE:
        bars = coin_bars[coin]
        sig = {}
        for i in range(1, len(bars)):
            prev, cur = bars[i-1][1], bars[i][1]
            drop = cur / prev - 1.0
            if drop <= -0.10:
                ct = bars[i][0] + BAR_MS - 1
                sig[ct] = (i, drop)
        signals[coin] = sig

    # Global timeline: unique close times
    all_ct = sorted({ct for coin in UNIVERSE for ct in signals[coin]} |
                    {ct for coin in UNIVERSE for ct, _ in coin_closes[coin]})
    # Map close_time -> {coin: close} for marking
    close_at = defaultdict(dict)
    for coin in UNIVERSE:
        for ct, c in coin_closes[coin]:
            close_at[ct][coin] = c
    # Exit lookup: for coin, bar idx -> close time
    bar_close_time = {}  # coin -> list of close_ms aligned with bars
    for coin in UNIVERSE:
        bar_close_time[coin] = [ot + BAR_MS - 1 for ot, _ in coin_bars[coin]]

    cash = 10.0
    positions = {}  # coin -> {entry_idx, entry_price, entry_ct, exit_ct, units, notional}
    latest = {}     # coin -> latest close <= current time
    trades = []     # completed trades
    cap_skipped = 0
    hold_skipped = 0
    total_signals = 0
    stopped = False
    kill_time = None
    equity_snap = []  # (close_ms, equity) after each bar close processed

    def equity_now():
        eq = cash
        for coin, p in positions.items():
            px = latest.get(coin, p["entry_price"])
            eq += p["units"] * px
        return eq

    for ct in all_ct:
        # update latest closes
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        # 1) exits due at this close
        due = [c for c, p in positions.items() if p["exit_ct"] == ct]
        for coin in due:
            p = positions.pop(coin)
            exit_px = latest[coin]
            proceeds = p["units"] * exit_px * (1 - FEE_HALF)
            cash += proceeds
            trades.append({"coin": coin, "entry_time_ms": p["entry_ct"],
                           "exit_time_ms": ct, "entry_price": p["entry_price"],
                           "exit_price": exit_px, "notional": p["notional"],
                           "proceeds": proceeds,
                           "net_return": proceeds / p["notional"] - 1.0,
                           "forced": False})
        # 2) entries
        if not stopped:
            cands = []
            for coin in UNIVERSE:
                sig = signals[coin].get(ct)
                if sig is None:
                    continue
                total_signals += 1
                if coin in positions:
                    hold_skipped += 1
                    continue
                cands.append((coin, sig[1]))
            slots = 5 - len(positions)
            if len(cands) > slots:
                # rank: largest drop first (most negative), tie alphabetical
                cands_sorted = sorted(cands, key=lambda x: (x[1], x[0]))
                taken = cands_sorted[:max(slots, 0)]
                cap_skipped += len(cands) - len(taken)
            else:
                taken = cands
            if taken:
                eq = equity_now()
                for coin, drop in taken:
                    idx, _ = signals[coin][ct]
                    entry_px = latest[coin]
                    notional = 0.02 * eq
                    units = notional * (1 - FEE_HALF) / entry_px
                    if idx + 4 < len(coin_bars[coin]):
                        exit_ct = bar_close_time[coin][idx + 4]
                    else:
                        exit_ct = bar_close_time[coin][-1]
                    positions[coin] = {"entry_idx": idx, "entry_price": entry_px,
                                       "entry_ct": ct, "exit_ct": exit_ct,
                                       "units": units, "notional": notional}
                    cash -= notional
        # 3) kill-switch check (mark-to-market at this bar close)
        eq = equity_now()
        equity_snap.append((ct, eq))
        if not stopped and eq < 8.00:
            stopped = True
            kill_time = ct
            # liquidate all open positions at this bar's closes
            for coin, p in list(positions.items()):
                exit_px = latest.get(coin, p["entry_price"])
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"],
                               "exit_time_ms": ct, "entry_price": p["entry_price"],
                               "exit_price": exit_px, "notional": p["notional"],
                               "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "forced": True})
                del positions[coin]
            eq = equity_now()
            equity_snap[-1] = (ct, eq)

    # Liquidate any open positions at window end (last close)
    final_ct = all_ct[-1]
    for coin, p in list(positions.items()):
        exit_px = latest.get(coin, p["entry_price"])
        proceeds = p["units"] * exit_px * (1 - FEE_HALF)
        cash += proceeds
        trades.append({"coin": coin, "entry_time_ms": p["entry_ct"],
                       "exit_time_ms": final_ct, "entry_price": p["entry_price"],
                       "exit_price": exit_px, "notional": p["notional"],
                       "proceeds": proceeds,
                       "net_return": proceeds / p["notional"] - 1.0,
                       "forced": True})
        del positions[coin]
    final_equity = cash
    print(f"trades={len(trades)} cap_skipped={cap_skipped} hold_skipped={hold_skipped} "
          f"signals={total_signals} stopped={stopped} kill_time={kill_time} final={final_equity:.4f}")

    # Daily equity curve: for each UTC day, last snapshot <= day end
    def dt(ms):
        return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    days = []
    d0 = datetime(2024, 9, 1, tzinfo=timezone.utc)
    d1 = datetime(2026, 11, 25, tzinfo=timezone.utc)
    day = d0
    # snapshots are (ct, eq) sorted by ct; pointer walk
    import bisect
    snap_times = [t for t, _ in equity_snap]
    snap_eqs = [e for _, e in equity_snap]
    curve = []
    while day <= d1:
        day_end_ms = int((day + timedelta(days=1)).timestamp() * 1000) - 1
        i = bisect.bisect_right(snap_times, day_end_ms) - 1
        eq = snap_eqs[i] if i >= 0 else 10.0
        # after window-end liquidation, equity = final cash from last day onward
        if day == d1:
            eq = final_equity
        curve.append({"date": day.strftime("%Y-%m-%d"), "equity": round(eq, 6)})
        day += timedelta(days=1)
    # equity at 1 Jul 2025 = curve value for 2025-06-30
    eq_jul1 = next(c["equity"] for c in curve if c["date"] == "2025-06-30")

    def stats(tr_list):
        if not tr_list:
            return {"n": 0, "win_rate": None, "mean_net_return": None,
                    "worst": None, "best": None, "total_pnl": 0.0}
        rets = [t["net_return"] for t in tr_list]
        wins = sum(1 for r in rets if r > 0)
        return {"n": len(tr_list), "win_rate": wins / len(tr_list),
                "mean_net_return": sum(rets) / len(rets),
                "worst": min(rets), "best": max(rets),
                "total_pnl": sum(t["proceeds"] - t["notional"] for t in tr_list),
                "worst_trade": min(tr_list, key=lambda t: t["net_return"]),
                "best_trade": max(tr_list, key=lambda t: t["net_return"])}

    full = stats(trades)
    second = stats([t for t in trades if t["entry_time_ms"] >= HALF_START_MS])
    # max drawdown on daily curve
    peak = -1e18; mdd = 0.0; mdd_peak_d = None; mdd_trough_d = None
    for c in curve:
        if c["equity"] > peak:
            peak = c["equity"]; peak_d = c["date"]
        dd = c["equity"] / peak - 1.0
        if dd < mdd:
            mdd = dd; mdd_peak_d = peak_d; mdd_trough_d = c["date"]

    # ---- Controls ----
    def last_close_le(coin, t_ms):
        bars = coin_bars[coin]
        # binary search on open times: last bar with close_time <= t
        import bisect as bs
        opens = [o for o, _ in bars]
        i = bs.bisect_right(opens, t_ms - BAR_MS + 1) - 1
        if i < 0:
            return None
        return bars[i][1]

    # (a) BTC buy-and-hold
    btc_bars = coin_bars["BTC"]
    btc_entry = btc_bars[0][1]
    btc_final = btc_bars[-1][1]
    btc_jul1 = last_close_le("BTC", HALF_START_MS)
    btc_full = 10.0 * (1 - FEE_HALF) ** 2 * btc_final / btc_entry
    btc_eq_jul1 = 10.0 * (1 - FEE_HALF) * btc_jul1 / btc_entry
    btc_second_ret = btc_full / btc_eq_jul1 - 1.0

    # (b) Equal-weight 100 coins
    ew_final = 0.0; ew_jul1 = 0.0; ew_detail = {}
    for coin in UNIVERSE:
        bars = coin_bars[coin]
        first = bars[0][1]; last = bars[-1][1]
        ew_final += 0.10 * (1 - FEE_HALF) ** 2 * last / first
        pj = last_close_le(coin, HALF_START_MS)
        if pj is None:
            ew_jul1 += 0.10  # not yet listed: cash
        else:
            ew_jul1 += 0.10 * (1 - FEE_HALF) * pj / first
        ew_detail[coin] = {"first_close": first, "last_close": last,
                           "first_open": dt(bars[0][0]).strftime("%Y-%m-%d"),
                           "final_value": 0.10 * (1 - FEE_HALF) ** 2 * last / first}
    ew_second_ret = ew_final / ew_jul1 - 1.0

    def ser_trade(t):
        return {"coin": t["coin"],
                "entry": dt(t["entry_time_ms"]).strftime("%Y-%m-%d %H:%M"),
                "exit": dt(t["exit_time_ms"]).strftime("%Y-%m-%d %H:%M"),
                "entry_price": t["entry_price"], "exit_price": t["exit_price"],
                "notional": round(t["notional"], 6), "proceeds": round(t["proceeds"], 6),
                "net_return": round(t["net_return"], 6), "forced_exit": t["forced"]}

    result = {
        "strategy": "S1 Crash Bounce (frozen)",
        "data": "Binance 4h klines, ~/workspace/gate-scanner/research/data, 100 coins, "
                "1 Sep 2024 - 25 Nov 2026, timestamps normalized us->ms, deduped on open_time",
        "isolation": "Used ONLY the candle data above plus the frozen spec in the brief. "
                     "Did not read MEMORY.md, ~/workspace/goals/, prior reports, or any other "
                     "worker's files in blank-slate-ml-100coin/.",
        "assumptions": [
            "Fill at signal bar close, zero slippage.",
            "Entry fee: units = notional*(1-0.00075)/entry_price; exit proceeds = units*exit_price*(1-0.00075).",
            "Simultaneous entries at one bar close share one equity snapshot (after that bar's exits).",
            "Trades whose 4th-bar exit falls past the window are liquidated at the last in-window close (forced=True).",
            "Kill-switch: if mark-to-market equity < $8.00 at a bar close, liquidate all open positions at that close and stop (never triggered if stopped=false).",
            "Second half = entries with entry time >= 2025-07-01 00:00 UTC; second-half base equity = daily equity 2025-06-30.",
            "Max drawdown computed on the daily equity series.",
            "Controls use the same (1-0.00075)^2 round-trip fee model."
        ],
        "initial_capital": 10.0,
        "final_capital_full": round(final_equity, 4),
        "return_full_pct": round((final_equity / 10.0 - 1) * 100, 2),
        "equity_2025_07_01": round(eq_jul1, 4),
        "final_capital_second_half": round(final_equity, 4),
        "return_second_half_pct": round((final_equity / eq_jul1 - 1) * 100, 2),
        "max_drawdown_pct": round(mdd * 100, 2),
        "max_drawdown_peak_date": mdd_peak_d,
        "max_drawdown_trough_date": mdd_trough_d,
        "trades_full": full["n"],
        "trades_second_half": second["n"],
        "win_rate_full": round(full["win_rate"], 4) if full["win_rate"] is not None else None,
        "win_rate_second_half": round(second["win_rate"], 4) if second["win_rate"] is not None else None,
        "mean_net_return_per_trade_full": round(full["mean_net_return"], 6) if full["mean_net_return"] is not None else None,
        "mean_net_return_per_trade_second_half": round(second["mean_net_return"], 6) if second["mean_net_return"] is not None else None,
        "worst_trade_net_return": round(full["worst"], 6) if full["worst"] is not None else None,
        "worst_trade": ser_trade(full["worst_trade"]) if full.get("worst_trade") else None,
        "best_trade_net_return": round(full["best"], 6) if full["best"] is not None else None,
        "best_trade": ser_trade(full["best_trade"]) if full.get("best_trade") else None,
        "total_pnl_full": round(full["total_pnl"], 4),
        "total_signals": total_signals,
        "signals_skipped_5cap": cap_skipped,
        "signals_skipped_already_holding": hold_skipped,
        "kill_switch_triggered": stopped,
        "kill_switch_time": dt(kill_time).strftime("%Y-%m-%d %H:%M") if kill_time else None,
        "controls": {
            "btc_buy_hold": {
                "entry_close": btc_entry, "entry_date": dt(btc_bars[0][0]).strftime("%Y-%m-%d"),
                "final_close": btc_final,
                "final_capital_full": round(btc_full, 4),
                "return_full_pct": round((btc_full / 10 - 1) * 100, 2),
                "equity_2025_07_01": round(btc_eq_jul1, 4),
                "return_second_half_pct": round(btc_second_ret * 100, 2)
            },
            "equal_weight_100": {
                "final_capital_full": round(ew_final, 4),
                "return_full_pct": round((ew_final / 10 - 1) * 100, 2),
                "equity_2025_07_01": round(ew_jul1, 4),
                "return_second_half_pct": round(ew_second_ret * 100, 2)
            }
        },
        "equity_curve_daily": curve,
        "trades": [ser_trade(t) for t in trades],
        "load_stats": {c: {"bars": s["bars"],
                           "first": dt(s["first_open"]).strftime("%Y-%m-%d") if s["first_open"] else None,
                           "last": dt(s["last_open"]).strftime("%Y-%m-%d") if s["last_open"] else None}
                       for c, s in load_stats.items()},
    }
    with open(os.path.join(OUTDIR, "workerB1_s1.json"), "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: result[k] for k in [
        "final_capital_full", "return_full_pct", "equity_2025_07_01",
        "return_second_half_pct", "max_drawdown_pct", "trades_full",
        "trades_second_half", "win_rate_full", "win_rate_second_half",
        "mean_net_return_per_trade_full", "mean_net_return_per_trade_second_half",
        "worst_trade_net_return", "signals_skipped_5cap", "kill_switch_triggered"]}, indent=2))
    print("controls:", json.dumps(result["controls"], indent=2))
    return result

if __name__ == "__main__":
    main()
