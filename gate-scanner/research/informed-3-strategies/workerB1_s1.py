"""Worker B1 — S1 later-legs crash bounce, independent replication of A1 variant (c).

Rules frozen in workerB1_s1_design.md BEFORE this script was run. Do not tune.
Independently written engine; conventions intentionally identical to A1 so the
replication is meaningful (same signal definition, same 16h strictly-earlier prior
window, same per-bar ordering, same fee/snapshot/kill-switch conventions).

Strategy: 4h single-bar drop <= -10%, ONLY if >=1 prior such signal (any coin,
strictly earlier timestamp) in the last 16h. 1% of equity per trade, no concurrent
cap, one position per coin, hold exactly 4 bars, exit at close. Fees 0.15% round
trip (0.075%/leg). Fill at close, zero slippage (stated assumption). $10 from
1 Sep 2024 to 25 Nov 2026. Kill-switch: stop if equity < $8.00 at a bar close.
Stop sensitivity (separate run): stop = crash-bar low * 0.98.

Data: Binance klines zips in ~/workspace/gate-scanner/research/data/, 100 coins.
Timestamps /1000 when >=1e14 (us->ms), sorted, deduped on open_time.
"""
import os, json, zipfile, glob, io, bisect
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-3-strategies")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
         "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA", "UNI", "AAVE", "INJ", "HYPE", "TRX", "ZEC", "SUI", "ASTER",
         "WLFI", "ONDO", "WLD", "SHIB", "PUMP", "JUP", "MORPHO", "ENA", "KITE", "SKY", "NIGHT", "JST", "DASH", "AWE", "WIN",
         "DUSK", "PORTAL", "SYN", "GPS", "DODO", "MUBARAK", "LUNC", "BANANAS31", "GNO", "DCR", "CAKE", "SUN", "RIF",
         "BROCCOLI714", "ATM", "GMX", "PENGU", "TRUMP", "VET", "FLOKI", "W", "BONK", "ZK", "VIRTUAL", "PNUT", "HAEDAL",
         "1MBABYDOGE", "LPT", "BAT", "TWT", "MANA", "COMP", "ZRX", "EIGEN", "SFP", "GRT", "ENJ", "SUSHI", "1INCH", "HOT",
         "CRV", "ETHFI", "CHZ", "SNX", "XVS", "ENS", "2Z", "S", "POL", "PYTH", "NEO", "KMNO", "RSR", "AERO", "ICP", "ALGO"]
WIN_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)
HALF_MS = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
EXIT_LAST_OPEN_MS = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp() * 1000)
FEE_HALF = 0.00075
BAR4H_MS = 4 * 3600 * 1000
WINDOW16H_MS = 16 * 3600 * 1000
SIZE = 0.01


def dt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def load_native(coin, suffix):
    """Native klines: returns (ts_ms, open, high, low, close, vol), sorted, deduped."""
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


def resample_1d_from_1h(ts, op, hi, lo, cl, vo):
    """1d bars aligned to UTC midnight (gid = epoch seconds // 86400)."""
    secs = ts // 1000
    gid = secs // 86400
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
    n = len(starts)
    out_t = ts[starts]
    out_c = cl[ends - 1]
    return out_t, out_c


# ---------------- load 4h, window-filter, signals ----------------
series4h = {}
coverage = {}
for coin in COINS:
    s = load_native(coin, "4h")
    if s is None:
        coverage[coin] = {"first_4h": None, "bars_in_window": 0}
        continue
    ts, op, hi, lo, cl, vo = s
    coverage[coin] = {"first_4h": dt(int(ts[0])), "bars_in_window": int(((ts >= WIN_START_MS) & (ts < WIN_END_MS)).sum())}
    keep = (ts >= WIN_START_MS) & (ts < WIN_END_MS)
    series4h[coin] = (ts[keep], op[keep], hi[keep], lo[keep], cl[keep], vo[keep])
    print(f"loaded {coin}: {keep.sum()} 4h bars in window, first {dt(int(ts[keep][0]))}", flush=True)

coin_bars = {}       # coin -> list of (open_ms, close)
coin_lows = {}       # coin -> list of lows
coin_close_ms = {}   # coin -> list of close_ms (open + 4h - 1ms)
for coin, (ts, op, hi, lo, cl, vo) in series4h.items():
    coin_bars[coin] = [(int(t), float(c)) for t, c in zip(ts, cl)]
    coin_lows[coin] = [float(x) for x in lo]
    coin_close_ms[coin] = [int(t) + BAR4H_MS - 1 for t in ts]

signals = {}  # coin -> {close_ms: (idx, drop, crash_low)}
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
print(f"total signals (4h >=10% single-bar): {len(global_sigs)}")

# later-legs flag: >=1 prior signal (any coin, strictly earlier ts) in last 16h
later_only = {}
for (ct, coin, idx, drop, low) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H_MS)
    hi = bisect.bisect_left(global_times, ct)  # strictly earlier
    later_only[(coin, ct)] = (hi - lo) >= 1
n_first_legs = sum(1 for v in later_only.values() if not v)
print(f"first legs (0 priors in 16h, skipped by rule): {n_first_legs}; later legs: {len(global_sigs) - n_first_legs}")

# diagnostic: unconditional forward 4-bar net returns by prior bucket
fwd = {}
for coin in COINS:
    bars = coin_bars.get(coin, [])
    for ct, (idx, drop, low) in signals[coin].items():
        if idx + 4 < len(bars):
            fwd[(coin, ct)] = bars[idx + 4][1] / bars[idx][1] - 1 - 0.0015
buckets = {"0_prior": [], "1-5_prior": [], "6+_prior": []}
for (ct, coin, idx, drop, low) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H_MS)
    hi = bisect.bisect_left(global_times, ct)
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
print("prior buckets:", json.dumps(prior_buckets))

all_ct = sorted({ct for coin in COINS for ct in coin_close_ms.get(coin, [])})
close_at = defaultdict(dict)
for coin in COINS:
    for ct, (_, c) in zip(coin_close_ms.get(coin, []), coin_bars.get(coin, [])):
        close_at[ct][coin] = c
bar_idx_at = {coin: {ct: i for i, ct in enumerate(coin_close_ms.get(coin, []))} for coin in COINS}


def daily_curve(equity_snap, final_equity, start_day, end_day):
    snap_times = [t for t, _ in equity_snap]
    snap_eqs = [e for _, e in equity_snap]
    curve = []
    day = start_day
    while day <= end_day:
        day_end_ms = int((day + timedelta(days=1)).timestamp() * 1000) - 1
        i = bisect.bisect_right(snap_times, day_end_ms) - 1
        eq = snap_eqs[i] if i >= 0 else 10.0
        if day == end_day:
            eq = final_equity
        curve.append({"date": day.strftime("%Y-%m-%d"), "equity": round(eq, 6)})
        day += timedelta(days=1)
    return curve


def max_dd_from_curve(curve):
    peak = -1e18
    mdd = 0.0
    pk_d = tr_d = None
    for c in curve:
        if c["equity"] > peak:
            peak = c["equity"]
            pk_d = c["date"]
        dd = c["equity"] / peak - 1.0
        if dd < mdd:
            mdd = dd
            tr_d = c["date"]
    return round(mdd * 100, 2), pk_d, tr_d


def run_backtest(name, use_stop, start_ms=WIN_START_MS):
    """Later-legs-only S1. start_ms: only enter signals with close-time >= start_ms
    (second-half run); priors still counted from the full global signal history."""
    cash = 10.0
    positions = {}
    latest = {}
    trades = []
    n_signals = 0
    n_skipped_rule = 0
    n_skipped_hold = 0
    stopped = False
    kill_time = None
    equity_snap = []
    peak_concurrent = 0

    def equity_now():
        eq = cash
        for coin, p in positions.items():
            eq += p["units"] * latest.get(coin, p["entry_price"])
        return eq

    for ct in all_ct:
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        if ct < start_ms:
            # before the run's start: no positions can exist; still record snaps
            # so the daily curve is well-defined (equity stays $10).
            equity_snap.append((ct, 10.0))
            continue
        # 1) stop checks + time exits due at this close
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
                                   "legs": 1, "exit_kind": "stop"})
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
                               "legs": 1, "exit_kind": "time"})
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
                if not later_only[(coin, ct)]:
                    n_skipped_rule += 1
                    continue
                if coin in positions:
                    n_skipped_hold += 1
                    continue
                cands.append((coin, idx, drop, low))
            if cands:
                eq = equity_now()  # single snapshot per bar close, before entries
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
                                       "units": units, "notional": notional,
                                       "stop_px": low * 0.98 if use_stop else None}
                    cash -= notional
                peak_concurrent = max(peak_concurrent, len(positions))
        # 3) kill-switch
        eq = equity_now()
        equity_snap.append((ct, eq))
        if not stopped and eq < 8.00:
            stopped = True
            kill_time = ct
            for coin, p in list(positions.items()):
                exit_px = latest.get(coin, p["entry_price"])
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "legs": 1, "exit_kind": "kill"})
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
                       "legs": 1, "exit_kind": "forced_end"})
        del positions[coin]
    final_equity = cash
    start_day = datetime.fromtimestamp(start_ms / 1000, tz=timezone.utc).date()
    # daily curve anchored at the run start (pre-start days are flat $10 in the snap list,
    # but the curve is reported from the run's start day for the second-half run).
    curve = daily_curve([(t, e) for (t, e) in equity_snap if t >= start_ms - BAR4H_MS],
                        final_equity,
                        datetime(2024, 9, 1, tzinfo=timezone.utc) if start_ms == WIN_START_MS else datetime(2025, 7, 1, tzinfo=timezone.utc),
                        datetime(2026, 11, 25, tzinfo=timezone.utc))
    mdd, pk_d, tr_d = max_dd_from_curve(curve)
    rets = [t["net_return"] for t in trades]
    out = {"variant": name, "stop": use_stop,
           "window": ("2024-09-01 to 2026-11-25" if start_ms == WIN_START_MS else "2025-07-01 to 2026-11-25"),
           "final_capital": round(final_equity, 4),
           "return_pct": round((final_equity / 10 - 1) * 100, 2),
           "max_drawdown_pct": mdd,
           "max_drawdown_peak_date": pk_d, "max_drawdown_trough_date": tr_d,
           "trades": len(trades),
           "win_rate": round(sum(1 for r in rets if r > 0) / len(rets), 4) if rets else None,
           "mean_net_per_trade": round(sum(rets) / len(rets), 5) if rets else None,
           "worst_trade": round(min(rets), 4) if rets else None,
           "best_trade": round(max(rets), 4) if rets else None,
           "total_pnl": round(sum(t["proceeds"] - t["notional"] for t in trades), 4),
           "signals_seen": n_signals, "skipped_rule_first_legs": n_skipped_rule,
           "skipped_holding": n_skipped_hold,
           "stop_exits": sum(1 for t in trades if t["exit_kind"] == "stop"),
           "forced_end_exits": sum(1 for t in trades if t["exit_kind"] == "forced_end"),
           "kill_switch_triggered": stopped,
           "kill_switch_time": dt(kill_time) if kill_time else None,
           "peak_concurrent_positions": peak_concurrent,
           "equity_curve_daily": curve,
           "trades_detail": trades}
    print(name, "stop" if use_stop else "nostop", out["final_capital"], "DD", out["max_drawdown_pct"],
          "trades", out["trades"], "win", out["win_rate"], "mean", out["mean_net_per_trade"], flush=True)
    return out


main = run_backtest("c_later_only_1pct", use_stop=False)
main_stop = run_backtest("c_later_only_1pct_stop", use_stop=True)
second = run_backtest("c_later_only_1pct_second_half", use_stop=False, start_ms=HALF_MS)
second_stop = run_backtest("c_later_only_1pct_second_half_stop", use_stop=True, start_ms=HALF_MS)

# main-run equity at the half boundary (continuation view of the second half)
curve_main = {c["date"]: c["equity"] for c in main["equity_curve_daily"]}
eq_20250630 = curve_main.get("2025-06-30")
eq_20250701 = curve_main.get("2025-07-01")
segment = None
if eq_20250630:
    segment = {"equity_2025-06-30_close": eq_20250630,
               "equity_2025-07-01_close": eq_20250701,
               "second_half_return_from_2025-06-30_close_pct": round((main["final_capital"] / eq_20250630 - 1) * 100, 2),
               "second_half_return_from_2025-07-01_close_pct": round((main["final_capital"] / eq_20250701 - 1) * 100, 2) if eq_20250701 else None}

# ---------------- controls (daily-close convention) ----------------
daily1d = {}  # coin -> (open_ms array, close array)
for coin in COINS:
    h1 = load_native(coin, "1h")
    if h1 is None:
        continue
    ts, op, hi, lo, cl, vo = h1
    daily1d[coin] = resample_1d_from_1h(ts, op, hi, lo, cl, vo)


def control(coin, entry_open_ms):
    """(entry_price, entry_date, exit_price, exit_date) or None."""
    if coin not in daily1d:
        return None
    opens, closes = daily1d[coin]
    idx_entry = np.searchsorted(opens, entry_open_ms)
    if idx_entry >= len(opens):
        return None
    idx_exit = np.searchsorted(opens, EXIT_LAST_OPEN_MS, side="right") - 1
    if idx_exit < idx_entry:
        idx_exit = idx_entry
    return {"entry_price": float(closes[idx_entry]), "entry_date": dt(int(opens[idx_entry])),
            "exit_price": float(closes[idx_exit]), "exit_date": dt(int(opens[idx_exit]))}


def bh_controls(entry_open_ms, label):
    btc = control("BTC", entry_open_ms)
    # Headline controls charge the same 0.15% round-trip fee as the strategies:
    # verified 2026-11-28 — 60458.01/57301.86 x $10 = $10.5508 gross, x 0.9985 =
    # $10.5350, exactly the blank-slate headline; EW $7.3344 x 0.9985 = $7.3234 likewise.
    btc_final = round(10.0 * btc["exit_price"] / btc["entry_price"] * (1 - 0.0015), 4) if btc else None
    ew_final = 0.0
    ew_detail = {}
    for coin in COINS:
        c = control(coin, entry_open_ms)
        if c is None:
            ew_final += 0.10  # never listed in window: cash stays idle
            ew_detail[coin] = {"status": "never_listed_in_window", "contribution": 0.10}
        else:
            contrib = 0.10 * c["exit_price"] / c["entry_price"] * (1 - 0.0015)
            ew_final += contrib
            ew_detail[coin] = {"status": "held", "entry_date": c["entry_date"],
                               "entry_price": c["entry_price"], "exit_date": c["exit_date"],
                               "exit_price": c["exit_price"], "contribution": round(contrib, 4)}
    return {"label": label,
            "btc_entry_price": btc["entry_price"], "btc_entry_date": btc["entry_date"],
            "btc_exit_price": btc["exit_price"], "btc_exit_date": btc["exit_date"],
            "btc_final_capital": btc_final,
            "btc_return_pct": round((btc_final / 10 - 1) * 100, 2),
            "ew100_final_capital": round(ew_final, 4),
            "ew100_return_pct": round((ew_final / 10 - 1) * 100, 2),
            "ew100_per_coin": ew_detail}


controls_full = bh_controls(WIN_START_MS, "full window 2024-09-01 to 2026-11-25")
controls_half = bh_controls(HALF_MS, "second half 2025-07-01 to 2026-11-25")
print("controls full:", controls_full["btc_final_capital"], controls_full["ew100_final_capital"])
print("controls half:", controls_half["btc_final_capital"], controls_half["ew100_final_capital"])

all_fwd = list(fwd.values())
result = {
    "method": "Worker B1, informed. Independent replication of A1 variant (c) later-legs-only "
              "crash bounce. Rules frozen in workerB1_s1_design.md before any backtest. "
              "4h single-bar drop <= -10%, tradeable only if >=1 prior such signal (any coin, "
              "strictly earlier timestamp) in the last 16h. 1% of equity per trade, no cap, "
              "one position per coin, hold exactly 4 bars, exit at close. Fees 0.15% round trip "
              "(0.075%/leg). Fill at close, ZERO slippage. $10, 1 Sep 2024-25 Nov 2026. "
              "Kill-switch equity < $8.00 at a bar close. Stop sensitivity: stop = crash-bar "
              "low * 0.98, exit at stop price if any later hold bar low breaches it. "
              "Timestamps /1000 when >=1e14, sorted + deduped on open_time. "
              "Controls: daily-close convention, 1d resampled from 1h aligned UTC midnight, "
              "buy first 1d close on/after entry date, sell last 1d close on/before 2026-11-25, "
              "0.15% round-trip fee charged (verified: this reproduces the blank-slate headline "
              "controls BTC $10.5350 / EW100 $7.3234 exactly); EW100 $0.10/coin, unlisted-at-entry "
              "coins buy at first available 1d close.",
    "a1_reference_variant_c": {"final_capital": 13.6564, "max_drawdown_pct": -0.90, "trades": 371,
                               "win_rate": 0.7709, "mean_net_per_trade": 0.0893,
                               "stop_variant_final_capital": 13.5337},
    "universe_n": len(COINS),
    "coverage_first_4h_bar": coverage,
    "signals_total_4h_ge10pct_single_bar": len(global_sigs),
    "first_legs_skipped": n_first_legs,
    "later_legs": len(global_sigs) - n_first_legs,
    "prior_signal_buckets_unconditional": prior_buckets,
    "unconditional_all_signals": {"n_signals_total": len(global_sigs),
                                  "n_with_forward_4bars": len(all_fwd),
                                  "mean_net_r4_all_signals": round(sum(all_fwd) / len(all_fwd), 5) if all_fwd else None,
                                  "p_up_net_all_signals": round(sum(1 for x in all_fwd if x > 0) / len(all_fwd), 4) if all_fwd else None},
    "main_full_window": main,
    "main_stop_sensitivity": main_stop,
    "second_half_standalone_10usd": second,
    "second_half_stop_sensitivity": second_stop,
    "second_half_as_continuation_of_main_run": segment,
    "controls_full_window": controls_full,
    "controls_second_half": controls_half,
}
with open(os.path.join(OUT, "workerB1_s1.json"), "w") as f:
    json.dump(result, f)
print("WROTE workerB1_s1.json")
print("MAIN:", main["final_capital"], main["max_drawdown_pct"], main["trades"], main["win_rate"], main["mean_net_per_trade"])
print("STOP:", main_stop["final_capital"], main_stop["max_drawdown_pct"], main_stop["trades"], main_stop["win_rate"], main_stop["mean_net_per_trade"])
print("2ND HALF:", second["final_capital"], second["max_drawdown_pct"], second["trades"], second["win_rate"], second["mean_net_per_trade"])
print("SEGMENT:", json.dumps(segment))
