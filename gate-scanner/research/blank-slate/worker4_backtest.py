#!/usr/bin/env python3
"""Worker 4 backtest — frozen design from design.md (written before any run).

Rules (frozen):
- Long only, 15m bars. Entry at close of bar t if close(t)/close(t-4)-1 <= -5%.
- Stop -5% from entry (checked on bar lows, stop-first incl. on time-stop bar).
- No target. Time-stop: exit at close of bar t+4.
- Risk 0.5% of equity/trade, stop 5% -> notional = 10% of equity, floored at
  the coin's Gate minimum notional; skip if 5% x notional > 2% of equity.
- Max 5 open positions; signals taken alphabetically when slots are scarce.
- No re-entry while a position in that coin is open.
- Fees 0.15% round trip (0.075% of notional each side). Leverage 1x.
- Kill-switch: equity <= $5.00 at any trade close -> liquidate all, halt.
- Universe (18): BNB, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK,
  PENDLE, QNT, POLYX, FIL, AR, THETA, AAVE, INJ.
- Window: 1 Sep 2024 -> 25 Nov 2026. Start $10.
"""
import glob
import json
import os
import zipfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate")

COINS_24 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
            "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
            "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
UNIVERSE = ["BNB", "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
            "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA", "AAVE", "INJ"]
# Gate USDT-perp minimum notionals (USD), worker 3 §4c, fetched 2026-11-28.
MIN_NOTIONAL = {"BNB": 0.55, "TAO": 1.86, "RENDER": 1.40, "FET": 0.13,
                "AXS": 0.06, "SAND": 0.03, "IMX": 0.09, "ARB": 0.11, "OP": 0.07,
                "STRK": 0.03, "PENDLE": 1.21, "QNT": 1.47, "POLYX": 0.27,
                "FIL": 0.01, "AR": 0.23, "THETA": 0.14, "AAVE": 0.95, "INJ": 0.63}
FEE = 0.00075          # per side
STOP = 0.05            # stop distance from entry
HOLD_BARS = 4          # time-stop
RISK = 0.005           # 0.5% of equity per trade
NOTIONAL_FRAC = RISK / STOP   # 10% of equity
MAX_POS = 5
KILL_EQUITY = 5.00
START_EQUITY = 10.00


def load_coin(symbol):
    """Load 15m klines for one coin; return DataFrame indexed by ms timestamp."""
    folder = os.path.join(DATA, f"{symbol.lower()}_klines15")
    frames = []
    for zpath in sorted(glob.glob(os.path.join(folder, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(z.open(name), header=None,
                                 usecols=[0, 2, 3, 4],
                                 names=["ts", "high", "low", "close"])
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    # Timestamps: ms in 2024 files, microseconds from Jan 2025. Normalise.
    ts = df["ts"].to_numpy(dtype=np.int64)
    ts = np.where(ts > 10**14, ts // 1000, ts)
    df["ts"] = ts
    df = df.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    return df


def main():
    print("Loading 15m data for 24 coins ...", flush=True)
    data = {}
    for c in COINS_24:
        df = load_coin(c)
        data[c] = df
        print(f"  {c}: {len(df)} bars, {datetime.fromtimestamp(df['ts'].iloc[0]/1000, tz=timezone.utc)}"
              f" -> {datetime.fromtimestamp(df['ts'].iloc[-1]/1000, tz=timezone.utc)}", flush=True)
    # Alignment check: identical timestamps across all coins.
    ref_ts = data["BTC"]["ts"].to_numpy()
    for c in COINS_24:
        assert len(data[c]) == len(ref_ts), f"{c} bar count {len(data[c])} != BTC {len(ref_ts)}"
        assert (data[c]["ts"].to_numpy() == ref_ts).all(), f"{c} timestamps misaligned"
    n = len(ref_ts)
    # Task window ends 25 Nov 2026: first 78,336 bars = 2024-09-01 00:00 ->
    # 2026-11-25 23:45 UTC. The files carry one extra day (26 Nov); truncate.
    assert n >= 78336, f"expected >=78336 bars, got {n}"
    n = 78336
    ref_ts = ref_ts[:n]
    for c in COINS_24:
        data[c] = data[c].iloc[:n]
    assert str(pd.to_datetime(ref_ts[-1], unit="ms", utc=True)) == "2026-11-25 23:45:00+00:00", \
        f"last bar {pd.to_datetime(ref_ts[-1], unit='ms', utc=True)}"
    times = pd.to_datetime(ref_ts, unit="ms", utc=True)
    closes = {c: data[c]["close"].to_numpy(dtype=float) for c in COINS_24}
    lows = {c: data[c]["low"].to_numpy(dtype=float) for c in UNIVERSE}

    # Precompute signals per universe coin: close[t]/close[t-4]-1 <= -5%, t>=4.
    signals = {}
    for c in UNIVERSE:
        cl = closes[c]
        ret4 = cl[4:] / cl[:-4] - 1.0
        sig = np.zeros(n, dtype=bool)
        sig[4:] = ret4 <= -0.05
        signals[c] = sig
    print(f"Raw signals (18-coin universe): {sum(int(s.sum()) for s in signals.values())}",
          flush=True)
    for c in UNIVERSE:
        print(f"  {c}: {int(signals[c].sum())}", flush=True)

    def run(start_idx, label):
        cash = START_EQUITY
        # open positions: coin -> dict(entry, entry_idx, notional)
        open_pos = {}
        trades = []
        skipped_held = 0
        skipped_cap = 0
        skipped_cap_midloop = 0  # diagnostic: signals passed over when cap filled mid-bar
        categorized = set()  # diagnostic: (coin, bar) of every signal accounted for
        skipped_risk = 0
        skipped_cash = 0
        equity_curve = np.full(n, np.nan)
        kill_fired = False
        kill_idx = None

        def equity_now(i):
            eq = cash
            for coin, p in open_pos.items():
                eq += p["notional"] * closes[coin][i] / p["entry"]
            return eq

        for i in range(start_idx, n):
            # 1. Exits first (stop check, then time-stop). Stop wins ties.
            closed_this_bar = False
            for coin in list(open_pos.keys()):
                p = open_pos[coin]
                stop_price = p["entry"] * (1 - STOP)
                exit_price = None
                reason = None
                if lows[coin][i] <= stop_price:
                    exit_price, reason = stop_price, "stop"
                elif i == p["entry_idx"] + HOLD_BARS:
                    exit_price, reason = closes[coin][i], "time"
                if exit_price is not None:
                    closed_this_bar = True
                    exit_notional = p["notional"] * exit_price / p["entry"]
                    fee_out = FEE * exit_notional
                    cash += exit_notional - fee_out
                    pnl_net = (exit_notional - p["notional"]
                               - p["fee_in"] - fee_out)
                    trades.append({
                        "coin": coin,
                        "entry_idx": p["entry_idx"],
                        "entry_time": str(times[p["entry_idx"]]),
                        "entry": p["entry"],
                        "exit_idx": i,
                        "exit_time": str(times[i]),
                        "exit": exit_price,
                        "reason": reason,
                        "notional": p["notional"],
                        "pnl_net": pnl_net,
                        "ret_notional": pnl_net / p["notional"],
                    })
                    del open_pos[coin]
            # 2. Kill-switch check after trade closes only (per frozen design §5).
            eq = equity_now(i)
            if closed_this_bar and eq <= KILL_EQUITY:
                # Liquidate anything still open at this bar's close, then halt.
                for coin in list(open_pos.keys()):
                    p = open_pos[coin]
                    exit_price = closes[coin][i]
                    exit_notional = p["notional"] * exit_price / p["entry"]
                    fee_out = FEE * exit_notional
                    cash += exit_notional - fee_out
                    pnl_net = (exit_notional - p["notional"]
                               - p["fee_in"] - fee_out)
                    trades.append({
                        "coin": coin,
                        "entry_idx": p["entry_idx"],
                        "entry_time": str(times[p["entry_idx"]]),
                        "entry": p["entry"],
                        "exit_idx": i,
                        "exit_time": str(times[i]),
                        "exit": exit_price,
                        "reason": "kill-switch",
                        "notional": p["notional"],
                        "pnl_net": pnl_net,
                        "ret_notional": pnl_net / p["notional"],
                    })
                    del open_pos[coin]
                kill_fired = True
                kill_idx = i
                equity_curve[i] = cash
                break
            # 3. New entries, alphabetical order.
            if len(open_pos) < MAX_POS:
                eq = equity_now(i)
                for coin in sorted(UNIVERSE):
                    if len(open_pos) >= MAX_POS:
                        if signals[coin][i] and coin not in open_pos:
                            skipped_cap_midloop += 1
                            categorized.add((coin, i))
                        elif signals[coin][i]:
                            skipped_held += 1
                            categorized.add((coin, i))
                        continue
                    if not signals[coin][i]:
                        continue
                    if coin in open_pos:
                        skipped_held += 1
                        categorized.add((coin, i))
                        continue
                    notional = max(NOTIONAL_FRAC * eq, MIN_NOTIONAL[coin])
                    if STOP * notional > 0.02 * eq:
                        skipped_risk += 1
                        categorized.add((coin, i))
                        continue
                    fee_in = FEE * notional
                    if cash < notional + fee_in:
                        skipped_cash += 1
                        categorized.add((coin, i))
                        continue
                    cash -= notional + fee_in
                    categorized.add((coin, i))
                    open_pos[coin] = {"entry": closes[coin][i], "entry_idx": i,
                                      "notional": notional, "fee_in": fee_in}
            else:
                # Count signals that arrived while at cap (for the record).
                for coin in UNIVERSE:
                    if signals[coin][i] and coin not in open_pos:
                        skipped_cap += 1
                        categorized.add((coin, i))
                    elif signals[coin][i]:
                        skipped_held += 1  # held coin signalling again while at cap
                        categorized.add((coin, i))
            equity_curve[i] = equity_now(i)

        # Liquidate any position still open at data end.
        last = kill_idx if kill_fired else n - 1
        if open_pos:
            for coin in list(open_pos.keys()):
                p = open_pos[coin]
                exit_price = closes[coin][last]
                exit_notional = p["notional"] * exit_price / p["entry"]
                fee_out = FEE * exit_notional
                cash += exit_notional - fee_out
                pnl_net = (exit_notional - p["notional"] - p["fee_in"] - fee_out)
                trades.append({
                    "coin": coin,
                    "entry_idx": p["entry_idx"],
                    "entry_time": str(times[p["entry_idx"]]),
                    "entry": p["entry"],
                    "exit_idx": last,
                    "exit_time": str(times[last]),
                    "exit": exit_price,
                    "reason": "data-end",
                    "notional": p["notional"],
                    "pnl_net": pnl_net,
                    "ret_notional": pnl_net / p["notional"],
                })
                del open_pos[coin]
        final_equity = cash
        # Diagnostic: every raw signal in [start_idx, last] must be categorized.
        all_sig = {(c, int(i)) for c in UNIVERSE
                   for i in np.where(signals[c][start_idx:last + 1])[0] + start_idx}
        uncategorized = sorted(all_sig - categorized)[:10]
        res_extra = {
            "signals_raw_in_range": len(all_sig),
            "signals_categorized": len(categorized),
            "signals_uncategorized": len(all_sig) - len(categorized),
            "uncategorized_sample": [(c, str(times[i])) for c, i in uncategorized],
        }
        curve = equity_curve[start_idx:last + 1]
        curve = curve[~np.isnan(curve)]
        peak = np.maximum.accumulate(curve)
        dd = curve / peak - 1.0
        max_dd = float(dd.min()) if len(dd) else 0.0
        wins = sum(1 for t in trades if t["pnl_net"] > 0)
        stops = sum(1 for t in trades if t["reason"] == "stop")
        times_ = sum(1 for t in trades if t["reason"] == "time")
        fees = sum(t["notional"] * FEE for t in trades) + sum(
            t["notional"] * (t["exit"] / t["entry"]) * FEE for t in trades)
        res = {
            "label": label,
            "start_time": str(times[start_idx]),
            "end_time": str(times[last]),
            "final_equity": round(final_equity, 4),
            "return_pct": round((final_equity / START_EQUITY - 1) * 100, 2),
            "max_drawdown_pct": round(max_dd * 100, 2),
            "trades": len(trades),
            "wins": wins,
            "win_rate_pct": round(100 * wins / len(trades), 2) if trades else None,
            "stop_exits": stops,
            "time_exits": times_,
            "kill_switch_fired": kill_fired,
            "kill_time": str(times[kill_idx]) if kill_fired else None,
            "skipped_held": skipped_held,
            "skipped_cap": skipped_cap,
            "skipped_cap_midloop": skipped_cap_midloop,
            "skipped_risk_valve": skipped_risk,
            "skipped_cash": skipped_cash,
            "total_fees_usd": round(fees, 4),
            "avg_pnl_per_trade_usd": round(
                sum(t["pnl_net"] for t in trades) / len(trades), 5) if trades else None,
            "avg_ret_per_trade_pct_notional": round(
                100 * sum(t["ret_notional"] for t in trades) / len(trades), 4) if trades else None,
        }
        res.update(res_extra)
        return res, trades, curve, times[start_idx:last + 1]

    # Full window: first tradeable bar is index 4.
    full, full_trades, full_curve, full_times = run(4, "full Sep 2024-Nov 2026")
    # Second half: fresh $10 from 1 Jul 2025.
    jul1 = int(np.searchsorted(ref_ts, np.int64(
        pd.Timestamp("2025-07-01", tz="UTC").value // 10**6)))
    second, second_trades, second_curve, second_times = run(jul1, "second half Jul 2025-Nov 2026")

    # Controls (buy-and-hold, $10 start, gross of fees — one round trip only).
    def bh(coins, start_idx, end_idx):
        total = 0.0
        per = {}
        for c in coins:
            alloc = START_EQUITY / len(coins)
            final = alloc * closes[c][end_idx] / closes[c][start_idx]
            per[c] = round(final, 4)
            total += final
        return round(total, 4), per

    bh_btc_full, _ = bh(["BTC"], 0, n - 1)
    bh_ew_full, bh_ew_per = bh(COINS_24, 0, n - 1)
    bh_btc_2h, _ = bh(["BTC"], jul1, n - 1)
    bh_ew_2h, _ = bh(COINS_24, jul1, n - 1)

    out = {
        "strategy": full,
        "strategy_second_half": second,
        "controls_full_window": {
            "buy_hold_BTC_10usd": bh_btc_full,
            "buy_hold_equal_weight_24_10usd": bh_ew_full,
            "buy_hold_equal_weight_24_per_coin_final_usd": bh_ew_per,
        },
        "controls_second_half": {
            "buy_hold_BTC_10usd": bh_btc_2h,
            "buy_hold_equal_weight_24_10usd": bh_ew_2h,
        },
        "notes": {
            "first_close_ts": str(times[0]),
            "last_close_ts": str(times[-1]),
            "bars_per_coin": n,
            "second_half_start_idx": jul1,
            "second_half_start_time": str(times[jul1]),
        },
    }
    with open(os.path.join(OUT, "worker4-backtest-results.json"), "w") as f:
        json.dump(out, f, indent=2)
    pd.DataFrame(full_trades).to_csv(os.path.join(OUT, "worker4-trades-full.csv"), index=False)
    pd.DataFrame(second_trades).to_csv(os.path.join(OUT, "worker4-trades-second-half.csv"), index=False)
    pd.DataFrame({"time": full_times.astype(str),
                  "equity": full_curve}).to_csv(
        os.path.join(OUT, "worker4-equity-full.csv"), index=False)
    pd.DataFrame({"time": second_times.astype(str),
                  "equity": second_curve}).to_csv(
        os.path.join(OUT, "worker4-equity-second-half.csv"), index=False)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
