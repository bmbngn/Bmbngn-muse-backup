"""Door 1a — Later-legs crash bounce on FRESH COINS (held-out test).

Frozen rule, verbatim from workerB1_s1_design.md / informed-3-strategies-2026-11-28.md
(S1, A1 variant (c)). NOTHING below was tuned for these coins; the engine is B1's
workerB1_s1.py with only the coin list, output dir, and EW-control size changed.

Rule: 4h single-bar drop <= -10% vs previous close, tradeable ONLY if >=1 prior
such signal (any coin, strictly earlier timestamp) in the last 16h (close-time in
[t-16h, t)). Buy at signal-bar close, zero slippage. 1% of equity per trade,
no concurrent cap, one position per coin, hold exactly 4 bars (16h), exit at close.
No stop / no target in the main run. Fees 0.15% round trip (0.075%/leg). $10 from
1 Sep 2024 to 25 Nov 2026. Kill-switch: equity < $8.00 at a bar close.
Second half: standalone $10 run over signals with close-time on/after 1 Jul 2025,
priors counted from the full global signal history.

Data: Binance klines zips in ~/workspace/gate-scanner/research/data/, 25 fresh coins.
Timestamps /1000 when >=1e14 (us->ms), sorted, deduped on open_time.
"""
import os, json, zipfile, glob, io, bisect
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1a")
os.makedirs(OUT, exist_ok=True)

# Fresh coins: next-ranked by FDV after the 16 used in the 76-coin download.
# Source: CoinGecko coins/markets fdv_desc, fetched 28 Nov 2026 ~04:16 UTC.
# Walked down FDV order skipping in-100 coins, 12 validation coins, non-tradables,
# no-Binance-USDT-pair coins, and coins whose Sep-2024 4h monthly zip 404s
# (no full klines history). First 25 passing, in FDV order. See selection.json.
COINS = ["ZRO", "RAY", "NEXO", "STX", "APT", "TIA", "SEI", "XTZ", "LDO", "JTO",
         "RUNE", "CFX", "IOTA", "JASMY", "WIF", "SUPER", "CVX", "DEXE", "XEC",
         "GLM", "PROM", "NMR", "ZEN", "IO", "GALA"]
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
    secs = ts // 1000
    gid = secs // 86400
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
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
    coverage[coin] = {"first_4h": dt(int(ts[0])), "last_4h": dt(int(ts[-1])),
                      "bars_total": int(len(ts)),
                      "bars_in_window": int(((ts >= WIN_START_MS) & (ts < WIN_END_MS)).sum())}
    keep = (ts >= WIN_START_MS) & (ts < WIN_END_MS)
    series4h[coin] = (ts[keep], op[keep], hi[keep], lo[keep], cl[keep], vo[keep])
    print(f"loaded {coin}: {keep.sum()} 4h bars in window, first {dt(int(ts[keep][0]))}", flush=True)

coin_bars = {}
coin_lows = {}
coin_close_ms = {}
for coin, (ts, op, hi, lo, cl, vo) in series4h.items():
    coin_bars[coin] = [(int(t), float(c)) for t, c in zip(ts, cl)]
    coin_lows[coin] = [float(x) for x in lo]
    coin_close_ms[coin] = [int(t) + BAR4H_MS - 1 for t in ts]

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
print(f"total signals (4h >=10% single-bar): {len(global_sigs)}")

def n_priors(ct):
    lo = bisect.bisect_left(global_times, ct - WINDOW16H_MS)
    hi = bisect.bisect_left(global_times, ct)  # strictly earlier
    return hi - lo

later_only = {}
for (ct, coin, idx, drop, low) in global_sigs:
    later_only[(coin, ct)] = True  # DIAGNOSTIC (a): filter OFF, all signals tradeable
n_first_legs = sum(1 for v in later_only.values() if not v)
print(f"first legs (0 priors in 16h, skipped by rule): {n_first_legs}; later legs: {len(global_sigs) - n_first_legs}")

# ---- raw cell numbers: unconditional forward 4-bar returns by prior bucket ----
# forward return exists only if idx+4 < len(bars) (same convention as B1/A1).
fwd = {}   # (coin, ct) -> gross forward 4-bar return
for coin in COINS:
    bars = coin_bars.get(coin, [])
    for ct, (idx, drop, low) in signals[coin].items():
        if idx + 4 < len(bars):
            fwd[(coin, ct)] = bars[idx + 4][1] / bars[idx][1] - 1.0

def bucket_stats(keys_returns):
    v = keys_returns
    if not v:
        return {"n": 0, "mean_gross_r4": None, "mean_net_r4": None,
                "p_up_gross": None, "p_up_net": None}
    net = [x - 0.0015 for x in v]
    return {"n": len(v),
            "mean_gross_r4": round(sum(v) / len(v), 5),
            "mean_net_r4": round(sum(net) / len(net), 5),
            "p_up_gross": round(sum(1 for x in v if x > 0) / len(v), 4),
            "p_up_net": round(sum(1 for x in net if x > 0) / len(net), 4)}

# B1 bucketing (0 / 1-5 / 6+) and A1 rank bucketing (0 / 1-4 / 5+), full window + halves.
def cells_for(subset_sigs, label):
    b_b1 = {"0_prior": [], "1-5_prior": [], "6+_prior": []}
    b_a1 = {"0_prior": [], "1-4_prior": [], "5+_prior": []}
    all_r, later_r, first_r = [], [], []
    for (ct, coin, idx, drop, low) in subset_sigs:
        r = fwd.get((coin, ct))
        if r is None:
            continue
        npr = n_priors(ct)
        all_r.append(r)
        (later_r if npr >= 1 else first_r).append(r)
        b_b1["0_prior" if npr == 0 else ("1-5_prior" if npr <= 5 else "6+_prior")].append(r)
        b_a1["0_prior" if npr == 0 else ("1-4_prior" if npr <= 4 else "5+_prior")].append(r)
    return {label: {"all_signals": bucket_stats(all_r),
                    "first_legs_0_prior": bucket_stats(first_r),
                    "later_legs_ge1_prior": bucket_stats(later_r),
                    "buckets_B1_0_1-5_6+": {k: bucket_stats(v) for k, v in b_b1.items()},
                    "buckets_A1_0_1-4_5+": {k: bucket_stats(v) for k, v in b_a1.items()}}}

full_cells = cells_for(global_sigs, "full_window_2024-09-01_to_2026-11-25")
half1_sigs = [g for g in global_sigs if g[0] < HALF_MS]
half2_sigs = [g for g in global_sigs if g[0] >= HALF_MS]
cells_h1 = cells_for(half1_sigs, "first_half_2024-09-01_to_2025-06-30")
cells_h2 = cells_for(half2_sigs, "second_half_2025-07-01_to_2026-11-25")
# base rate: P(up next 4 bars) over ALL 4h bars (not just crash bars), full window
base_up = []
for coin in COINS:
    bars = coin_bars.get(coin, [])
    for i in range(len(bars) - 4):
        base_up.append(bars[i + 4][1] / bars[i][1] - 1.0)
base_rate = {"n_bars": len(base_up),
             "p_up_next4_gross": round(sum(1 for x in base_up if x > 0) / len(base_up), 4),
             "mean_next4_gross": round(sum(base_up) / len(base_up), 5)}
print("cells full:", json.dumps(full_cells))
print("cells H2:", json.dumps(cells_h2))
print("base rate:", json.dumps(base_rate))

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
            equity_snap.append((ct, 10.0))
            continue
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
                                       "units": units, "notional": notional,
                                       "stop_px": low * 0.98 if use_stop else None}
                    cash -= notional
                peak_concurrent = max(peak_concurrent, len(positions))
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


main = run_backtest("a_all_signals_1pct", use_stop=False)
main_stop = run_backtest("a_all_signals_1pct_stop", use_stop=True)
second = run_backtest("a_all_signals_1pct_second_half", use_stop=False, start_ms=HALF_MS)
second_stop = run_backtest("a_all_signals_1pct_second_half_stop", use_stop=True, start_ms=HALF_MS)

curve_main = {c["date"]: c["equity"] for c in main["equity_curve_daily"]}
eq_20250630 = curve_main.get("2025-06-30")
eq_20250701 = curve_main.get("2025-07-01")
segment = None
if eq_20250630:
    segment = {"equity_2025-06-30_close": eq_20250630,
               "equity_2025-07-01_close": eq_20250701,
               "second_half_return_from_2025-06-30_close_pct": round((main["final_capital"] / eq_20250630 - 1) * 100, 2),
               "second_half_return_from_2025-07-01_close_pct": round((main["final_capital"] / eq_20250701 - 1) * 100, 2) if eq_20250701 else None}

# ---------------- controls (daily-close convention, B1) ----------------
daily1d = {}
for coin in COINS:
    h1 = load_native(coin, "1h")
    if h1 is None:
        continue
    ts, op, hi, lo, cl, vo = h1
    daily1d[coin] = resample_1d_from_1h(ts, op, hi, lo, cl, vo)


def control(coin, entry_open_ms):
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
    btc_h1 = load_native("BTC", "1h")
    btc_daily = resample_1d_from_1h(*btc_h1) if btc_h1 else None
    btc = None
    if btc_daily is not None:
        opens, closes = btc_daily
        idx_entry = np.searchsorted(opens, entry_open_ms)
        idx_exit = np.searchsorted(opens, EXIT_LAST_OPEN_MS, side="right") - 1
        btc = {"entry_price": float(closes[idx_entry]), "entry_date": dt(int(opens[idx_entry])),
               "exit_price": float(closes[idx_exit]), "exit_date": dt(int(opens[idx_exit]))}
    btc_final = round(10.0 * btc["exit_price"] / btc["entry_price"] * (1 - 0.0015), 4) if btc else None
    per = 10.0 / len(COINS)
    ew_final = 0.0
    ew_detail = {}
    for coin in COINS:
        c = control(coin, entry_open_ms)
        if c is None:
            ew_final += per
            ew_detail[coin] = {"status": "never_listed_in_window", "contribution": round(per, 4)}
        else:
            contrib = per * c["exit_price"] / c["entry_price"] * (1 - 0.0015)
            ew_final += contrib
            ew_detail[coin] = {"status": "held", "entry_date": c["entry_date"],
                               "entry_price": c["entry_price"], "exit_date": c["exit_date"],
                               "exit_price": c["exit_price"], "contribution": round(contrib, 4)}
    return {"label": label,
            "btc_entry_price": btc["entry_price"], "btc_entry_date": btc["entry_date"],
            "btc_exit_price": btc["exit_price"], "btc_exit_date": btc["exit_date"],
            "btc_final_capital": btc_final,
            "btc_return_pct": round((btc_final / 10 - 1) * 100, 2),
            "ew25_final_capital": round(ew_final, 4),
            "ew25_return_pct": round((ew_final / 10 - 1) * 100, 2),
            "ew25_per_coin": ew_detail}


controls_full = bh_controls(WIN_START_MS, "full window 2024-09-01 to 2026-11-25")
controls_half = bh_controls(HALF_MS, "second half 2025-07-01 to 2026-11-25")
print("controls full:", controls_full["btc_final_capital"], controls_full["ew25_final_capital"])
print("controls half:", controls_half["btc_final_capital"], controls_half["ew25_final_capital"])

result = {
    "method": "DIAGNOSTIC variant (a) — same engine, later-legs filter OFF (all signals). NOT the frozen rule; for comparison only, to isolate the filter contribution on fresh coins. Frozen S1 later-legs crash bounce, engine adapted "
              "from workerB1_s1.py (only coin list, output dir, EW-control size changed). "
              "4h single-bar drop <= -10%, tradeable only if >=1 prior such signal (any coin, "
              "strictly earlier timestamp) in the last 16h. 1% of equity per trade, no cap, "
              "one position per coin, hold exactly 4 bars, exit at close. Fees 0.15% round trip "
              "(0.075%/leg). Fill at close, ZERO slippage. $10, 1 Sep 2024-25 Nov 2026. "
              "Kill-switch equity < $8.00 at a bar close. Stop sensitivity (secondary run only): "
              "stop = crash-bar low * 0.98. Timestamps /1000 when >=1e14, sorted + deduped. "
              "Controls: daily-close convention, 1d resampled from 1h, 0.15% fee; EW = $10/25 per coin.",
    "in_sample_reference_B1_S1_100coins": {"final_capital": 13.6564, "max_drawdown_pct": -0.90,
                                           "trades": 371, "win_rate": 0.7709, "mean_net_per_trade": 0.0893,
                                           "second_half_standalone": 10.43, "second_half_mean_net_per_trade": 0.0257,
                                           "second_half_win_rate": 0.6726, "second_half_trades": 168},
    "universe_n": len(COINS),
    "coins": COINS,
    "coverage_first_4h_bar": coverage,
    "signals_total_4h_ge10pct_single_bar": len(global_sigs),
    "first_legs_skipped": n_first_legs,
    "later_legs": len(global_sigs) - n_first_legs,
    "base_rate_all_4h_bars": base_rate,
    "cells_full_window": full_cells,
    "cells_first_half": cells_h1,
    "cells_second_half": cells_h2,
    "main_full_window": main,
    "main_stop_sensitivity_secondary": main_stop,
    "second_half_standalone_10usd": second,
    "second_half_stop_sensitivity_secondary": second_stop,
    "second_half_as_continuation_of_main_run": segment,
    "controls_full_window": controls_full,
    "controls_second_half": controls_half,
}
with open(os.path.join(OUT, "door1a_diagnostic_variant_a.json"), "w") as f:
    json.dump(result, f)
print("WROTE door1a_test.json")
print("MAIN:", main["final_capital"], main["max_drawdown_pct"], main["trades"], main["win_rate"], main["mean_net_per_trade"])
print("STOP:", main_stop["final_capital"], main_stop["max_drawdown_pct"], main_stop["trades"], main_stop["win_rate"], main_stop["mean_net_per_trade"])
print("2ND HALF:", second["final_capital"], second["max_drawdown_pct"], second["trades"], second["win_rate"], second["mean_net_per_trade"])
print("SEGMENT:", json.dumps(segment))
