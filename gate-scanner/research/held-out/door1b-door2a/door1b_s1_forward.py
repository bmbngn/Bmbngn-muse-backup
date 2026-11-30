#!/usr/bin/env python3
"""DOOR 1b — S1 later-legs crash bounce, FORWARD test on 26-27 Nov 2026 data.

Frozen rule, verbatim from workerB1_s1_design.md (B1) / A1 variant (c):
  4h single-bar drop <= -10% vs previous close, tradeable ONLY if >=1 prior
  such signal (any coin, strictly earlier timestamp) in the last 16h.
  1% of equity per trade, no concurrent cap, one position per coin,
  hold exactly 4 bars (16h), exit at close. Fees 0.15% round trip
  (0.075%/leg). Fill at close, zero slippage. Kill-switch equity < $8.00.
  Equity snapshot once per bar close, after exits, before entries.

Forward window: fresh $10, entries only for signals with close-time
(open + 4h - 1ms) >= 2026-11-26 00:00 UTC, i.e. bars opening on/after
26 Nov 00:00 UTC. Priors counted from the FULL global signal history
(pre-26-Nov signals count — same convention as B1's second-half run).
Data on disk ends with the 27 Nov 20:00 UTC 4h bar (close 28 Nov 00:00);
28 Nov daily zips are 404 on Binance Vision (not published yet).
Positions entered so late that bar i+4 does not exist are liquidated at
the last in-window close (forced-end exit, B1 convention).

Also included: a replication check — the original-window run
(1 Sep 2024 -> 25 Nov 2026) on the extended data, which must reproduce
B1's $13.6564 / 371 trades if the new files did not corrupt anything.
"""
import os, json, zipfile, glob, io, bisect
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1b-door2a")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
         "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA", "UNI", "AAVE", "INJ", "HYPE", "TRX", "ZEC", "SUI", "ASTER",
         "WLFI", "ONDO", "WLD", "SHIB", "PUMP", "JUP", "MORPHO", "ENA", "KITE", "SKY", "NIGHT", "JST", "DASH", "AWE", "WIN",
         "DUSK", "PORTAL", "SYN", "GPS", "DODO", "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "PENGU", "TRUMP", "VET", "FLOKI", "W", "BONK", "ZK", "VIRTUAL", "PNUT", "HAEDAL",
         "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA", "COMP", "ZRX", "EIGEN", "SFP", "GRT", "ENJ", "SUSHI", "1INCH", "HOT",
         "CRV", "ETHFI", "CHZ", "SNX", "XVS", "ENS", "2Z", "S", "POL", "PYTH", "NEO", "KMNO", "RSR", "AERO", "ICP", "ALGO"]
FWD_START_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)
ORIG_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
ORIG_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)  # original window end (exclusive)
FEE_HALF = 0.00075
BAR4H_MS = 4 * 3600 * 1000
WINDOW16H_MS = 16 * 3600 * 1000
SIZE = 0.01


def dt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def load_native(coin, suffix):
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    if not os.path.isdir(d):
        return None
    frames = []
    for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(zf.read(name)), header=None, usecols=[0, 1, 2, 3, 4, 5])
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


# ---------------- load ALL 4h bars (no window filter; window applied in the runs) ----------------
series4h = {}
for coin in COINS:
    s = load_native(coin, "4h")
    if s is None:
        continue
    ts, op, hi, lo, cl, vo = s
    series4h[coin] = (ts, op, hi, lo, cl, vo)

coin_bars = {}
coin_lows = {}
coin_close_ms = {}
for coin, (ts, op, hi, lo, cl, vo) in series4h.items():
    coin_bars[coin] = [(int(t), float(c)) for t, c in zip(ts, cl)]
    coin_lows[coin] = [float(x) for x in lo]
    coin_close_ms[coin] = [int(t) + BAR4H_MS - 1 for t in ts]

last_bar_open = max(ts[-1] for ts, *_ in series4h.values())
last_bar_close = max(cm[-1] for cm in coin_close_ms.values())
print(f"4h data: last bar open {dt(int(last_bar_open))}, last close {dt(int(last_bar_close))}")
print(f"coins loaded: {len(series4h)}")

signals = {}
for coin in COINS:
    bars = coin_bars.get(coin, [])
    sig = {}
    for i in range(1, len(bars)):
        drop = bars[i][1] / bars[i - 1][1] - 1.0
        if drop <= -0.10:
            sig[coin_close_ms[coin][i]] = (i, drop, coin_lows[coin][i])
    signals[coin] = sig

global_sigs = []
for coin in COINS:
    for ct, (idx, drop, low) in signals[coin].items():
        global_sigs.append((ct, coin, idx, drop, low))
global_sigs.sort(key=lambda x: (x[0], x[3], x[1]))
global_times = [g[0] for g in global_sigs]
print(f"total signals (4h >=10% single-bar, all history): {len(global_sigs)}")

later_only = {}
for (ct, coin, idx, drop, low) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H_MS)
    hi = bisect.bisect_left(global_times, ct)  # strictly earlier
    later_only[(coin, ct)] = (hi - lo) >= 1

all_ct = sorted({ct for coin in COINS for ct in coin_close_ms.get(coin, [])})
close_at = defaultdict(dict)
for coin in COINS:
    for ct, (_, c) in zip(coin_close_ms.get(coin, []), coin_bars.get(coin, [])):
        close_at[ct][coin] = c
bar_idx_at = {coin: {ct: i for i, ct in enumerate(coin_close_ms.get(coin, []))} for coin in COINS}


def run_backtest(name, start_ms, end_ms=None):
    """Later-legs-only S1 from start_ms; entries only for signals with
    close-time >= start_ms; priors from full global history. end_ms caps
    entries/exits (None = run to the last bar on disk)."""
    cash = 10.0
    positions = {}
    latest = {}
    trades = []
    n_signals = 0
    n_skipped_rule = 0
    n_skipped_hold = 0
    stopped = False
    kill_time = None
    peak_concurrent = 0
    fwd_signals_detail = []

    def equity_now():
        eq = cash
        for coin, p in positions.items():
            eq += p["units"] * latest.get(coin, p["entry_price"])
        return eq

    for ct in all_ct:
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        if end_ms is not None and ct >= end_ms:
            break
        if ct < start_ms:
            continue
        # 1) stop checks + time exits due at this close (no stop in main rule)
        for coin in list(positions.keys()):
            p = positions[coin]
            if p["exit_ct"] == ct:
                exit_px = latest[coin]
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time": dt(p["entry_ct"]), "exit_time": dt(ct),
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "exit_kind": "time"})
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
                n_prior = bisect.bisect_left(global_times, ct) - bisect.bisect_left(global_times, ct - WINDOW16H_MS)
                fwd_signals_detail.append({"coin": coin, "signal_close": dt(ct),
                                           "drop_pct": round(drop * 100, 2),
                                           "n_priors_16h": n_prior,
                                           "later_leg": bool(later_only[(coin, ct)])})
                if not later_only[(coin, ct)]:
                    n_skipped_rule += 1
                    continue
                if coin in positions:
                    n_skipped_hold += 1
                    continue
                cands.append((coin, idx, drop, low))
            if cands:
                eq = equity_now()
                for coin, idx, drop, low in cands:
                    entry_px = latest[coin]
                    notional = SIZE * eq
                    units = notional * (1 - FEE_HALF) / entry_px
                    if idx + 4 < len(coin_bars[coin]):
                        exit_ct = coin_close_ms[coin][idx + 4]
                    else:
                        exit_ct = coin_close_ms[coin][-1]
                    positions[coin] = {"entry_idx": idx, "entry_price": entry_px,
                                       "entry_ct": ct, "exit_ct": exit_ct,
                                       "units": units, "notional": notional}
                    cash -= notional
                peak_concurrent = max(peak_concurrent, len(positions))
        # 3) kill-switch
        eq = equity_now()
        if not stopped and eq < 8.00:
            stopped = True
            kill_time = ct
            for coin, p in list(positions.items()):
                exit_px = latest.get(coin, p["entry_price"])
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time": dt(p["entry_ct"]), "exit_time": dt(ct),
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "exit_kind": "kill"})
                del positions[coin]
    # liquidate leftovers at window end
    for coin, p in list(positions.items()):
        exit_px = latest.get(coin, p["entry_price"])
        proceeds = p["units"] * exit_px * (1 - FEE_HALF)
        cash += proceeds
        trades.append({"coin": coin, "entry_time": dt(p["entry_ct"]), "exit_time": dt(all_ct[-1]),
                       "entry_price": p["entry_price"], "exit_price": exit_px,
                       "notional": p["notional"], "proceeds": proceeds,
                       "net_return": proceeds / p["notional"] - 1.0,
                       "exit_kind": "forced_end"})
        del positions[coin]
    rets = [t["net_return"] for t in trades]
    out = {"variant": name,
           "final_capital": round(cash, 4),
           "return_pct": round((cash / 10 - 1) * 100, 2),
           "trades": len(trades),
           "wins_count": sum(1 for r in rets if r > 0),
           "losses_count": sum(1 for r in rets if r <= 0),
           "mean_net_per_trade": round(sum(rets) / len(rets), 5) if rets else None,
           "worst_trade": round(min(rets), 4) if rets else None,
           "best_trade": round(max(rets), 4) if rets else None,
           "signals_seen": n_signals,
           "skipped_rule_first_legs": n_skipped_rule,
           "skipped_holding": n_skipped_hold,
           "forced_end_exits": sum(1 for t in trades if t["exit_kind"] == "forced_end"),
           "kill_switch_triggered": stopped,
           "kill_switch_time": dt(kill_time) if kill_time else None,
           "peak_concurrent_positions": peak_concurrent,
           "signals_detail": fwd_signals_detail,
           "trades_detail": trades}
    print(name, "final", out["final_capital"], "trades", out["trades"],
          "signals", n_signals, "first-legs-skipped", n_skipped_rule, flush=True)
    return out


# Replication check: original window on the extended data (must match B1).
repl = run_backtest("replication_original_window_2024-09-01_to_2026-11-25",
                    start_ms=ORIG_START_MS, end_ms=ORIG_END_MS)
# Forward test: fresh $10 from 26 Nov 2026 to the last bar on disk.
fwd = run_backtest("forward_2026-11-26_to_last_bar", start_ms=FWD_START_MS)

# Forward-window signal counts (all signals, incl. first legs) for the report.
fwd_all = [g for g in global_sigs if g[0] >= FWD_START_MS]
fwd_first_legs = sum(1 for (ct, coin, idx, drop, low) in fwd_all if not later_only[(coin, ct)])

result = {
    "method": "DOOR 1b forward test. Frozen S1 rule from workerB1_s1_design.md "
              "(A1 variant (c)): 4h single-bar drop <= -10%, tradeable only if >=1 "
              "prior such signal (any coin, strictly earlier ts) in the last 16h; "
              "1% of equity per trade, no concurrent cap, one position per coin, "
              "hold exactly 4 bars, exit at close; 0.15% round-trip fees "
              "(0.075%/leg); fill at close, zero slippage; kill-switch equity < $8. "
              "Forward run: fresh $10, entries only for signals with close-time >= "
              "2026-11-26 00:00 UTC; priors from full global signal history "
              "(B1 second-half convention). Positions whose i+4 exit bar does not "
              "exist are liquidated at the last in-window close (forced-end, B1 "
              "convention). NO rule was changed, tuned, or re-derived.",
    "data": {"location": "~/workspace/gate-scanner/research/data/ "
                         "(daily zips 2026-11-26 and 2026-11-27 added per coin/interval; "
                         "2026-11-28 daily zips 404 on Binance Vision — not published yet)",
             "forward_window_bars": "4h bars opening 2026-11-26 00:00 UTC through "
                                    "2026-11-27 20:00 UTC (last close 2026-11-28 00:00 UTC)",
             "last_4h_bar_open": dt(int(last_bar_open)),
             "last_4h_bar_close": dt(int(last_bar_close)),
             "coins_with_4h_data": len(series4h),
             "total_signals_all_history": len(global_sigs),
             "forward_signals_all": len(fwd_all),
             "forward_first_legs": fwd_first_legs,
             "forward_later_legs": len(fwd_all) - fwd_first_legs},
    "replication_check_original_window": {
        "b1_reference": {"final_capital": 13.6564, "trades": 371, "win_rate": 0.7709,
                         "max_drawdown_pct": -0.90},
        "this_run": {"final_capital": repl["final_capital"], "trades": repl["trades"],
                     "wins": repl["wins_count"],
                     "signals_seen": repl["signals_seen"],
                     "skipped_first_legs": repl["skipped_rule_first_legs"],
                     "skipped_holding": repl["skipped_holding"]},
        "note": "Replication run uses the extended data but entries/exits capped "
                "at the original window end (26 Nov 2026 00:00 UTC); small "
                "differences vs B1 would come only from exit-bar availability at "
                "the window edge."},
    "forward": fwd,
}
with open(os.path.join(OUT, "door1b_s1_forward.json"), "w") as f:
    json.dump(result, f, indent=1)
print(json.dumps({"replication": repl["final_capital"], "replication_trades": repl["trades"],
                  "forward_final": fwd["final_capital"], "forward_trades": fwd["trades"],
                  "forward_signals": fwd["signals_seen"]}, indent=1))
print("WROTE door1b_s1_forward.json")
