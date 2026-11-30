#!/usr/bin/env python3
"""Worker B2 — Strategy S2: High-Vol Later-Legs Bounce (informed 3-strategies, item 9b).

Rules FROZEN in workerB2_s2_design.md BEFORE this script ran. Do not tune.
Engine: A1's run_backtest structure (workerA1_bounce.py) adopted unchanged,
plus A3's high-vol filter implemented exactly as in workerA3_combos_new.py:
  std20[t] = rolling(20) sample std of bar returns over t-20..t-1 (shift(1),
  crash bar excluded); med_std[t] = rolling(180) median of std20;
  high-vol iff std20[t] > med_std[t]. Warmup 200 bars/coin for S2.
S1 comparison: same engine, crash + later-legs only, warmup 2 bars, 1% sizing.
Controls: daily-close convention (first 1d close on/after 1 Sep 2024), 1d
resampled from 1h aligned to UTC midnight (A1's resampling).
"""
import os, json, zipfile, glob, io, bisect, math
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from statistics import NormalDist
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-3-strategies")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
WIN_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)
HALF_START_MS = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
BAR4H_MS = 4 * 3600 * 1000
FEE_HALF = 0.00075
ND = NormalDist()

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")

# ---------------- loading (A1 load_native) ----------------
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
                raw = zf.read(name)
                try:
                    df = pd.read_csv(io.BytesIO(raw), header=None, usecols=[0, 1, 2, 3, 4, 5])
                except Exception:
                    continue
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

def resample_from_1h(ts, op, hi, lo, cl, vo, bars_per):
    secs = ts // 1000
    gid = secs // (3600 * bars_per)
    _, starts = np.unique(gid, return_index=True)
    starts = np.sort(starts)
    ends = np.append(starts[1:], len(cl))
    n = len(starts)
    out_t = ts[starts]; out_o = op[starts]; out_c = cl[ends - 1]
    out_h = np.empty(n); out_l = np.empty(n); out_v = np.empty(n)
    for i, (s, e) in enumerate(zip(starts, ends)):
        out_h[i] = hi[s:e].max(); out_l[i] = lo[s:e].min(); out_v[i] = vo[s:e].sum()
    return out_t, out_o, out_h, out_l, out_c, out_v

print("loading 4h ...", flush=True)
series4h = {}
coverage = {}
for coin in COINS:
    s4 = load_native(coin, "4h")
    assert s4 is not None, coin
    series4h[coin] = s4
    coverage[coin] = {"first_4h": dt(int(s4[0][0])), "bars_4h_total": len(s4[0])}

# ---------------- high-vol regime, EXACTLY as A3 ----------------
# A3: bar_ret = close.pct_change(); br = bar_ret with NaN->0;
# std20 = br.rolling(20, min_periods=20).std().shift(1);
# med_std = Series(std20).rolling(180, min_periods=180).median();
# highvol = std20 > med_std. Computed on the window-filtered series.
highvol = {}   # coin -> bool array aligned with window-filtered bars
coin_bars = {}      # coin -> list of (open_ms, close)
coin_close_ms = {}  # coin -> list of close_ms
for coin, s in series4h.items():
    ts, op, hi, lo, cl, vo = s
    bars = [(int(t), float(c)) for t, c in zip(ts, cl) if WIN_START_MS <= int(t) < WIN_END_MS]
    coin_bars[coin] = bars
    coin_close_ms[coin] = [ot + BAR4H_MS - 1 for ot, _ in bars]
    closes = pd.Series([c for _, c in bars], dtype=np.float64)
    bar_ret = closes.pct_change().values
    br = pd.Series(np.where(np.isnan(bar_ret), 0.0, bar_ret))
    std20 = br.rolling(20, min_periods=20).std().shift(1).values
    med_std = pd.Series(std20).rolling(180, min_periods=180).median().values
    hv = std20 > med_std  # NaN comparisons -> False
    highvol[coin] = hv
    coverage[coin]["bars_4h_in_window"] = len(bars)
    coverage[coin]["first_highvol_valid_bar_idx"] = int(np.where(~np.isnan(med_std))[0][0]) if np.any(~np.isnan(med_std)) else None

# ---------------- signals + later-legs flag (A1 conventions) ----------------
signals = {}  # coin -> {close_ms: (idx, drop)}
for coin in COINS:
    bars = coin_bars.get(coin, [])
    sig = {}
    for i in range(1, len(bars)):
        drop = bars[i][1] / bars[i - 1][1] - 1.0
        if drop <= -0.10:
            sig[coin_close_ms[coin][i]] = (i, drop)
    signals[coin] = sig

global_sigs = []
for coin in COINS:
    for ct, (idx, drop) in signals[coin].items():
        global_sigs.append((ct, coin, idx, drop))
global_sigs.sort(key=lambda x: (x[0], x[3], x[1]))
global_times = [g[0] for g in global_sigs]
WINDOW16H = 16 * 3600 * 1000

later_only = {}
for (ct, coin, idx, drop) in global_sigs:
    lo = bisect.bisect_left(global_times, ct - WINDOW16H)
    hi = bisect.bisect_left(global_times, ct)  # strictly earlier
    later_only[(coin, ct)] = (hi - lo) >= 1

# ---------------- diagnostic cells (unconditional forward returns) ----------------
def cell_stats(mask_fn, label):
    vals = []
    for coin in COINS:
        bars = coin_bars[coin]
        for ct, (idx, drop) in signals[coin].items():
            if idx + 4 < len(bars) and mask_fn(coin, ct, idx):
                vals.append(bars[idx + 4][1] / bars[idx][1] - 1 - 0.0015)
    a = np.array(vals)
    return {"label": label, "n": int(len(a)),
            "p_up_net": round(float((a > 0).mean()), 4) if len(a) else None,
            "mean_net_r4": round(float(a.mean()), 5) if len(a) else None,
            "mean_gross_r4": round(float(a.mean()) + 0.0015, 5) if len(a) else None}

diag_cells = {
    "all_crash_signals": cell_stats(lambda c, ct, i: True, "all >=10% 4h crash signals"),
    "later_legs_only": cell_stats(lambda c, ct, i: later_only[(c, ct)], "later legs (>=1 prior in 16h)"),
    "first_legs_only": cell_stats(lambda c, ct, i: not later_only[(c, ct)], "first legs (0 priors in 16h)"),
    "s2_filtered_later_and_highvol": cell_stats(
        lambda c, ct, i: later_only[(c, ct)] and bool(highvol[c][i]),
        "S2 signals: later legs AND high-vol regime"),
    "later_legs_lowvol": cell_stats(
        lambda c, ct, i: later_only[(c, ct)] and not bool(highvol[c][i]),
        "later legs but LOW-vol regime (skipped by S2 filter)"),
    "later_legs_warmup_skipped": cell_stats(
        lambda c, ct, i: later_only[(c, ct)] and i < 199,
        "later legs before 200-bar warmup (skipped by S2 warmup)"),
}
print("DIAG CELLS:", json.dumps(diag_cells, indent=1), flush=True)

# ---------------- shared engine (A1 run_backtest structure) ----------------
all_ct = sorted({ct for coin in COINS for ct in coin_close_ms.get(coin, [])})
close_at = defaultdict(dict)
for coin in COINS:
    for ct, c in zip(coin_close_ms.get(coin, []), [b[1] for b in coin_bars.get(coin, [])]):
        close_at[ct][coin] = c
bar_idx_at = {coin: {ct: i for i, ct in enumerate(coin_close_ms.get(coin, []))} for coin in COINS}

def dsr_from_daily_curve(curve):
    eqs = np.array([c["equity"] for c in curve], dtype=float)
    rets = np.diff(eqs) / eqs[:-1]
    rets = rets[np.isfinite(rets)]
    if len(rets) <= 30 or rets.std(ddof=1) == 0:
        return None, None
    mu, sd = rets.mean(), rets.std(ddof=1)
    sr = mu / sd
    sharpe_ann = sr * math.sqrt(365)
    m3 = ((rets - mu) ** 3).mean() / sd ** 3
    m4 = ((rets - mu) ** 4).mean() / sd ** 4
    exk = m4 - 3
    T = len(rets)
    var_sr = max((1 - m3 * sr + exk / 4 * sr ** 2) / (T - 1), 1e-12)
    K = 7
    g = 0.5772156649
    z = (1 - g) * ND.inv_cdf(1 - 1 / K) + g * ND.inv_cdf(1 - 1 / (K * math.e))
    sr0 = math.sqrt(var_sr) * z
    dsr = ND.cdf((sr - sr0) / math.sqrt(var_sr))
    return round(float(dsr), 4), round(float(sharpe_ann), 3)

def run_backtest(name, use_highvol_filter, warmup_bars):
    """use_highvol_filter: True = S2, False = S1 (later-legs only).
    warmup_bars: 200 for S2 (high-vol needs it), 2 for S1 (A1 warmup)."""
    size = 0.01
    cash = 10.0
    positions = {}
    latest = {}
    trades = []
    n_signals = 0
    n_skip_warmup = 0; n_skip_later = 0; n_skip_highvol = 0; n_skip_hold = 0
    stopped = False; kill_time = None
    equity_snap = []

    def equity_now():
        eq = cash
        for coin, p in positions.items():
            eq += p["units"] * latest.get(coin, p["entry_price"])
        return eq

    for ct in all_ct:
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        # 1) exits due at this close
        for coin in list(positions.keys()):
            p = positions[coin]
            if p["exit_ct"] == ct:
                exit_px = latest[coin]
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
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
                idx, drop = sig
                if idx < warmup_bars:
                    n_skip_warmup += 1
                    continue
                if not later_only[(coin, ct)]:
                    n_skip_later += 1
                    continue
                if use_highvol_filter and not bool(highvol[coin][idx]):
                    n_skip_highvol += 1
                    continue
                if coin in positions:
                    n_skip_hold += 1
                    continue
                cands.append((coin, idx, drop))
            if cands:
                eq = equity_now()
                for coin, idx, drop in cands:
                    entry_px = latest[coin]
                    notional = size * eq
                    units = notional * (1 - FEE_HALF) / entry_px
                    if idx + 4 < len(coin_bars[coin]):
                        exit_ct = coin_close_ms[coin][idx + 4]
                    else:
                        exit_ct = coin_close_ms[coin][-1]
                    positions[coin] = {"entry_idx": idx, "entry_price": entry_px,
                                       "entry_ct": ct, "exit_ct": exit_ct,
                                       "units": units, "notional": notional}
                    cash -= notional
        # 3) kill-switch
        eq = equity_now()
        equity_snap.append((ct, eq))
        if not stopped and eq < 8.00:
            stopped = True; kill_time = ct
            for coin, p in list(positions.items()):
                exit_px = latest.get(coin, p["entry_price"])
                proceeds = p["units"] * exit_px * (1 - FEE_HALF)
                cash += proceeds
                trades.append({"coin": coin, "entry_time_ms": p["entry_ct"], "exit_time_ms": ct,
                               "entry_price": p["entry_price"], "exit_price": exit_px,
                               "notional": p["notional"], "proceeds": proceeds,
                               "net_return": proceeds / p["notional"] - 1.0,
                               "exit_kind": "kill"})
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
                       "exit_kind": "forced_end"})
        del positions[coin]
    final_equity = cash
    # daily equity curve (A1 method)
    snap_times = [t for t, _ in equity_snap]; snap_eqs = [e for _, e in equity_snap]
    curve = []
    day = datetime(2024, 9, 1, tzinfo=timezone.utc)
    d1 = datetime(2026, 11, 25, tzinfo=timezone.utc)
    while day <= d1:
        day_end_ms = int((day + timedelta(days=1)).timestamp() * 1000) - 1
        i = bisect.bisect_right(snap_times, day_end_ms) - 1
        eq = snap_eqs[i] if i >= 0 else 10.0
        if day == d1:
            eq = final_equity
        curve.append({"date": day.strftime("%Y-%m-%d"), "equity": round(eq, 6)})
        day += timedelta(days=1)
    peak = -1e18; mdd = 0.0; pk_d = tr_d = None
    for c in curve:
        if c["equity"] > peak:
            peak = c["equity"]; pk_d = c["date"]
        dd = c["equity"] / peak - 1.0
        if dd < mdd:
            mdd = dd; tr_d = c["date"]
    # second half: equity at end of 2025-06-30 -> final; trades entered >= 2025-07-01
    curve_by_date = {c["date"]: c["equity"] for c in curve}
    eq_h1_end = curve_by_date["2025-06-30"]
    h2_trades = [t for t in trades if t["entry_time_ms"] >= HALF_START_MS]
    h2_rets = [t["net_return"] for t in h2_trades]
    # 2H drawdown: daily curve from 2025-06-30, peak starts at eq_h1_end
    peak2 = eq_h1_end; mdd2 = 0.0; pk2 = tr2 = "2025-06-30"
    for c in curve:
        if c["date"] < "2025-06-30":
            continue
        if c["equity"] > peak2:
            peak2 = c["equity"]; pk2 = c["date"]
        dd = c["equity"] / peak2 - 1.0
        if dd < mdd2:
            mdd2 = dd; tr2 = c["date"]
    dsr, sharpe_ann = dsr_from_daily_curve(curve)
    rets = [t["net_return"] for t in trades]
    # per-coin PnL
    per_coin = {}
    for t in trades:
        per_coin[t["coin"]] = per_coin.get(t["coin"], 0.0) + (t["proceeds"] - t["notional"])
    out = {"strategy": name,
           "final_capital": round(final_equity, 4),
           "return_pct": round((final_equity / 10 - 1) * 100, 2),
           "max_drawdown_pct": round(mdd * 100, 2),
           "max_drawdown_peak_date": pk_d, "max_drawdown_trough_date": tr_d,
           "trades": len(trades),
           "win_rate": round(sum(1 for r in rets if r > 0) / len(rets), 4) if rets else None,
           "mean_net_per_trade": round(sum(rets) / len(rets), 5) if rets else None,
           "worst_trade": round(min(rets), 4) if rets else None,
           "best_trade": round(max(rets), 4) if rets else None,
           "total_pnl": round(sum(t["proceeds"] - t["notional"] for t in trades), 4),
           "signals_seen": n_signals,
           "skipped_warmup": n_skip_warmup, "skipped_later_legs_rule": n_skip_later,
           "skipped_highvol_filter": n_skip_highvol, "skipped_holding": n_skip_hold,
           "kill_switch_triggered": stopped,
           "kill_switch_time": dt(kill_time) if kill_time else None,
           "dsr_K7": dsr, "sharpe_ann_daily": sharpe_ann,
           "second_half": {
               "equity_2025_06_30": round(eq_h1_end, 4),
               "final_capital": round(final_equity, 4),
               "return_pct": round((final_equity / eq_h1_end - 1) * 100, 2),
               "max_drawdown_pct": round(mdd2 * 100, 2),
               "max_drawdown_peak_date": pk2, "max_drawdown_trough_date": tr2,
               "trades": len(h2_trades),
               "win_rate": round(sum(1 for r in h2_rets if r > 0) / len(h2_rets), 4) if h2_rets else None,
               "mean_net_per_trade": round(sum(h2_rets) / len(h2_rets), 5) if h2_rets else None,
           },
           "per_coin_pnl": {k: round(v, 4) for k, v in sorted(per_coin.items(), key=lambda kv: -kv[1])},
           "equity_curve_daily": curve}
    print(name, out["final_capital"], "DD", out["max_drawdown_pct"], "trades", out["trades"],
          "win", out["win_rate"], "mean", out["mean_net_per_trade"],
          "2H", out["second_half"]["equity_2025_06_30"], "->", out["final_capital"],
          f"({out['second_half']['return_pct']}%)", "DSR", dsr, flush=True)
    return out, trades

s1, trades_s1 = run_backtest("S1_later_legs_only_1pct_nocap", use_highvol_filter=False, warmup_bars=1)
# NOTE (replication fix, documented in workerB2_s2.md): A1's docstring says
# "warmup 2 bars" but its code enforces no warmup beyond a signal needing a
# prior bar (signals start at bar index 1). Enforcing idx>=2 skipped 5 signals
# A1 trades and gave $13.7028 instead of $13.6564. warmup_bars=1 reproduces
# A1's code exactly. S2's warmup (200) is unchanged.
s1w, trades_s1w = run_backtest("S1_later_legs_only_1pct_nocap_warmup200_DIAG",
                               use_highvol_filter=False, warmup_bars=200)
s2, trades_s2 = run_backtest("S2_highvol_later_legs_1pct_nocap", use_highvol_filter=True, warmup_bars=200)

# ---------------- controls: daily-close convention ----------------
print("loading 1h for daily controls ...", flush=True)
def daily_control(coin):
    h1 = load_native(coin, "1h")
    if h1 is None:
        return None
    ts, op, hi, lo, cl, vo = h1
    t2, _, _, _, c2, _ = resample_from_1h(ts, op, hi, lo, cl, vo, 24)
    # 1d bars: open_time = UTC midnight; close price = last 1h close of that day.
    # Keep bars with open_time in window; buy at first close on/after WIN_START.
    return t2, c2

def control_btc():
    t2, c2 = daily_control("BTC")
    # first 1d close on/after 1 Sep 2024: bar open >= Sep 1 00:00 UTC
    idx0 = int(np.searchsorted(t2, WIN_START_MS))
    buy = float(c2[idx0])
    # last 1d close on/before 25 Nov 2026: last bar with open < Nov 26 00:00
    idx1 = int(np.searchsorted(t2, WIN_END_MS)) - 1
    sell = float(c2[idx1])
    # 2H start = last 1d close BEFORE 1 Jul 2025 (30 Jun close), matching the
    # strategies' 2H start equity (daily-curve value at end of 30 Jun 2025)
    # and the blank-slate Part B control convention.
    idxh = int(np.searchsorted(t2, HALF_START_MS)) - 1
    buy_h = float(c2[idxh])
    return {"buy_date": dt(int(t2[idx0])), "buy_price": round(buy, 2),
            "sell_date": dt(int(t2[idx1])), "sell_price": round(sell, 2),
            "final_capital_full": round(10 * sell / buy, 4),
            "return_pct_full": round((sell / buy - 1) * 100, 2),
            "second_half": {"start_date": dt(int(t2[idxh])), "start_price": round(buy_h, 2),
                            "final_capital": round(10 * sell / buy_h, 4),
                            "return_pct": round((sell / buy_h - 1) * 100, 2),
                            "start_equity_on_10_at_half": round(10 * buy_h / buy, 4)}}

def control_ew100():
    total_full = 0.0
    total_half = 0.0  # value at end of a $10 EW portfolio started Jul 1 2025 (fresh $10)
    start_eq_half = 0.0  # value at Jul 1 of the Sep-1 portfolio, for the sub-period return
    per_coin = {}
    for coin in COINS:
        d = daily_control(coin)
        if d is None:
            continue
        t2, c2 = d
        idx0 = int(np.searchsorted(t2, WIN_START_MS))
        if idx0 >= len(t2):
            continue
        buy = float(c2[idx0])
        idx1 = int(np.searchsorted(t2, WIN_END_MS)) - 1
        sell = float(c2[idx1])
        total_full += 0.10 * sell / buy
        idxh = int(np.searchsorted(t2, HALF_START_MS)) - 1  # 30 Jun 2025 close
        if idxh < len(t2):
            buy_h = float(c2[idxh])
            total_half += 0.10 * sell / buy_h
            start_eq_half += 0.10 * buy_h / buy
        per_coin[coin] = {"buy_date": dt(int(t2[idx0])), "buy_price": round(buy, 4),
                          "sell_price": round(sell, 4)}
    return {"final_capital_full": round(total_full, 4),
            "return_pct_full": round((total_full / 10 - 1) * 100, 2),
            "second_half": {"start_equity_on_10_at_half": round(start_eq_half, 4),
                            "final_capital_from_half_start_equity": round(total_full, 4),
                            "return_pct_subperiod": round((total_full / start_eq_half - 1) * 100, 2) if start_eq_half else None,
                            "fresh_10_at_half_final": round(total_half, 4),
                            "fresh_10_at_half_return_pct": round((total_half / 10 - 1) * 100, 2)},
            "per_coin": per_coin}

controls = {"btc_buy_hold_daily_close": control_btc(),
            "ew100_buy_hold_daily_close": control_ew100()}
print("CONTROLS:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "per_coin"}
                                for k, v in controls.items()}, indent=1), flush=True)

# ---------------- assemble ----------------
result = {
    "worker": "B2 — S2 High-Vol Later-Legs Bounce (informed 3-strategies, item 9b)",
    "date": "2026-11-28",
    "design_file": "workerB2_s2_design.md (rules frozen before this script ran)",
    "data": "Binance 4h klines, 100 coins, 2024-09-01 to 2026-11-25. Timestamps /1000 when >=1e14, sorted, deduped on open_time. Directories _klines15.",
    "coverage_first_bar": coverage,
    "n_crash_signals_total": len(global_sigs),
    "n_later_legs_signals": sum(1 for v in later_only.values() if v),
    "n_first_legs_signals": sum(1 for v in later_only.values() if not v),
    "diagnostic_cells": diag_cells,
    "s1_later_legs_only": s1,
    "s1_later_legs_only_warmup200_diagnostic": s1w,
    "s2_highvol_later_legs": s2,
    "comparison": {
        "s2_minus_s1_final_capital": round(s2["final_capital"] - s1["final_capital"], 4),
        "s2_minus_s1_return_pp": round(s2["return_pct"] - s1["return_pct"], 2),
        "s2_minus_s1_max_dd_pp": round(s2["max_drawdown_pct"] - s1["max_drawdown_pct"], 2),
        "s2_minus_s1_trades": s2["trades"] - s1["trades"],
        "s2_minus_s1_mean_net_per_trade_pp": round((s2["mean_net_per_trade"] - s1["mean_net_per_trade"]) * 100, 3),
        "s2_minus_s1_second_half_return_pp": round(s2["second_half"]["return_pct"] - s1["second_half"]["return_pct"], 2),
    },
    "warmup_decomposition_diagnostic": {
        "note": "S2 (warmup 200 + high-vol filter) vs S1-warmup200 (warmup 200, no filter) isolates the filter from the warmup: filter effect = S2 minus S1-warmup200; warmup effect = S1-warmup200 minus S1.",
        "s1_warmup200_final_capital": s1w["final_capital"],
        "filter_effect_final_capital": round(s2["final_capital"] - s1w["final_capital"], 4),
        "warmup_effect_final_capital": round(s1w["final_capital"] - s1["final_capital"], 4),
        "filter_effect_mean_net_per_trade_pp": round((s2["mean_net_per_trade"] - s1w["mean_net_per_trade"]) * 100, 3),
    },
    "controls": controls,
    "a1_replication_check": {
        "a1_variant_c_reported": {"final_capital": 13.6564, "max_drawdown_pct": -0.90,
                                  "trades": 371, "win_rate": 0.771, "mean_net_per_trade": 0.0893},
        "my_s1": {"final_capital": s1["final_capital"], "max_drawdown_pct": s1["max_drawdown_pct"],
                  "trades": s1["trades"], "win_rate": s1["win_rate"],
                  "mean_net_per_trade": s1["mean_net_per_trade"]},
    },
    "caveats": [
        "Zero slippage at bar closes assumed throughout; crash-bar fills across up to ~40 simultaneous positions would slip in live trading.",
        "In-sample on the discovery window: later-legs rule and high-vol filter were both designed from this same window. Second half is a fade check, not a holdout.",
        "Crash signals cluster in a few market-wide bars; effective independent n is far below nominal n.",
        "S2 warmup (200 bars/coin) skips Sep-Oct 2024 signals; S1 warmup is 1 bar (A1's code enforces no warmup beyond a signal needing a prior bar, despite its docstring saying 'warmup 2 bars' — see workerB2_s2.md §6). The S2-vs-S1 difference therefore includes the warmup difference as well as the filter — see the warmup decomposition.",
        "DSR: Lopez de Prado deflated Sharpe on daily equity returns, K=7 trials, as in A3.",
    ],
}
with open(os.path.join(OUT, "workerB2_s2.json"), "w") as f:
    json.dump(result, f, indent=2)
print("WROTE workerB2_s2.json")
