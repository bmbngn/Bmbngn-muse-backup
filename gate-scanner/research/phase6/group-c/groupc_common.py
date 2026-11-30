#!/usr/bin/env python3
"""Phase 6 group C — shared engine: cache loaders, slot stops/exits,
simulator with per-signal sizing. Paper trade only.

Conventions (from the spec + Phase 2 bakeoff, stated here):
- Slots 04:15/13:15/21:00 WIB; entry bar = last 1h bar closed as of slot.
- Stops v3 wick + v10 vol-scaled + v9 OB exactly as Phase 2 bakeoff
  sl_tp_levels (incl. its index-aligned 4h buckets for the OB scan).
- Ladder exits = Phase 2 exit_ladder (SL checked before TPs in a bar).
- Fees 0.15% round-trip per trade, charged once (pnl_net = pnl_gross - 0.15).
- Simulator: $1 start, size = size_frac of equity at entry (default 0.10),
  max concurrent = 1 below $2, +1 per doubling, cap 6; one open per coin.
  Daily equity curve is MTM at 23:00 UTC (differs from Phase 2's
  notional approximation; stated in the report).
"""
import glob, json, math, os, sys
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as g  # noqa: E402  (vol_factor, ob_stop_for, apply_ob_stop)

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
OUT = os.path.join(HERE, "out")
UTC = timezone.utc
WIB = timezone(timedelta(hours=7))
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
         "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
         "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
SIX = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
FEE = 0.15
START = datetime(2025, 7, 1, tzinfo=UTC)
LAST_ENTRY_UTC = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
W80 = json.load(open("/home/hatch/workspace/gate-scanner/research/"
                     "strategy-bakeoff/w80.json"))


def ms(dt):
    return int(dt.timestamp() * 1000)


# ------------------------------------------------------------------ loaders
def load_h1(coin):
    z = np.load(os.path.join(CACHE, f"h1_{coin}.npz"))
    return {"t": z["t"], "o": z["o"], "h": z["h"], "l": z["l"],
            "c": z["c"], "v": z["v"]}


def load_feat10(coin):
    z = np.load(os.path.join(CACHE, f"feat10_{coin}.npz"), allow_pickle=True)
    return {"X10": z["X10"], "atr_pct": z["atr_pct"],
            "mom24": z["mom24"], "cols": list(z["cols"])}


def load_mtf(coin):
    z = np.load(os.path.join(CACHE, f"mtf_{coin}.npz"))
    return {"times_ms": z["times_ms"], "close": z["close"], "X": z["X"]}


def load_mdpi(coin):
    z = np.load(os.path.join(CACHE, f"mdpi_{coin}.npz"))
    return {"times_ms": z["times_ms"], "close": z["close"], "X": z["X"],
            "y24": z["y24"], "ret24": z["ret24"]}


def load_har(coin):
    """Returns (dates_unix_s, sigma_hat) — forecast for date d made at end of d-1."""
    z = np.load(os.path.join(CACHE, f"har_{coin}.npz"))
    return z["dates"], z["sigma"]


def load_s4(coin):
    bos = json.load(open(os.path.join(CACHE, f"s4_{coin}.json")))
    z = np.load(os.path.join(CACHE, f"s4_{coin}.npz"))
    return bos, z["atr14"]


def load_slots():
    return json.load(open(os.path.join(CACHE, "slots.json")))


def h1_idx_of_time(d1h, ts_ms):
    """1h bar index whose close_time is ts_ms (close_time = open + 3600s)."""
    return int(np.searchsorted(d1h["t"] + 3600000, ts_ms, side="right")) - 1


def dir24_labels(d1h, times_ms):
    """dir24 label (close[i+24] > close[i]) for rows at close-times times_ms.
    Returns int8 array with -1 where the label is unknowable (past data end)."""
    close_times = d1h["t"] + 3600000
    idx = np.searchsorted(close_times, np.asarray(times_ms), side="left")
    idx = np.clip(idx, 0, len(d1h["c"]) - 1)
    ok = (idx + 24 < len(d1h["c"])) & (close_times[idx] == np.asarray(times_ms))
    y = np.full(len(times_ms), -1, dtype=np.int8)
    y[ok] = (d1h["c"][idx[ok] + 24] > d1h["c"][idx[ok]]).astype(np.int8)
    return y, idx


def ret24_arr(d1h, times_ms):
    close_times = d1h["t"] + 3600000
    idx = np.searchsorted(close_times, np.asarray(times_ms), side="left")
    idx = np.clip(idx, 0, len(d1h["c"]) - 1)
    ok = (idx + 24 < len(d1h["c"])) & (close_times[idx] == np.asarray(times_ms))
    r = np.full(len(times_ms), np.nan)
    r[ok] = d1h["c"][idx[ok] + 24] / d1h["c"][idx[ok]] - 1
    return r, idx


# ------------------------------------------------------------------ vol ratios
def vol_ratio_series(d1h):
    """Per-bar vol ratio (mean|1h ret| 24h / median|1h ret| 720h), bakeoff
    vol_ratio_np semantics, vectorised."""
    c = pd.Series(d1h["c"])
    ar = (c / c.shift(1) - 1).abs()
    recent = ar.rolling(24, min_periods=24).mean()
    base = ar.rolling(720, min_periods=1).median()
    ratio = np.array(recent / base, dtype=float, copy=True)
    ratio[~np.isfinite(ratio)] = 1.0
    return ratio


def market_ratio_at(slot_ms, vol_by_coin, d1h_by_coin):
    """Mean BTC/ETH/BNB vol ratio at the slot (each at its own entry bar)."""
    rs = []
    for coin in ("BTC", "ETH", "BNB"):
        d = d1h_by_coin[coin]
        i = int(np.searchsorted(d["t"] + 3600000, slot_ms, side="right")) - 1
        rs.append(float(vol_by_coin[coin][i]))
    return float(np.mean(rs))


# ------------------------------------------------------------------ stops (v3+v10+v9, Phase 2 exact)
def sl_tp_slot(coin, i, side, d1h, atr_pct_i, vol_own, vol_mkt, apply_ob=True):
    """(sl_dist_pct, exp_move_pct, tp1, tp2, tp3, ob_used, sl_price).
    i = 1h entry bar index. Mirrors bakeoff.sl_tp_levels. apply_ob=False
    skips the v9 OB step (N3's stop is v3 x v10 only)."""
    d = d1h; c = d["c"]; entry = float(c[i])
    atr_pct = float(atr_pct_i)
    if side == "LONG":
        wicks = np.sort((c[max(0, i - 71):i + 1] - d["l"][max(0, i - 71):i + 1]) /
                        c[max(0, i - 71):i + 1] * 100)
    else:
        wicks = np.sort((d["h"][max(0, i - 71):i + 1] - c[max(0, i - 71):i + 1]) /
                        c[max(0, i - 71):i + 1] * 100)
    p90 = float(wicks[min(len(wicks) - 1, int(0.90 * len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    vf = g.vol_factor(float(vol_own), float(vol_mkt))
    sl_dist = sl_v3 * vf
    s = c[max(24, i - 719):i + 1] / c[max(0, i - 743):i - 23] - 1
    if side == "LONG":
        dd = np.sort(s[s > 0])
        exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    else:
        dd = np.sort(-s[s < 0])
        exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    ob_used = False
    if apply_ob:
        try:
            h4 = []
            for b in range(max(0, i - 999), i + 1, 4):
                seg = slice(b, min(b + 4, i + 1))
                if seg.stop - seg.start < 4:
                    continue
                h4.append({"t": int(d["t"][b]), "o": float(d["o"][b]),
                           "h": float(np.max(d["h"][seg])),
                           "l": float(np.min(d["l"][seg])),
                           "c": float(d["c"][seg.stop - 1]),
                           "v": float(np.sum(d["v"][seg]))})
            direction = 1 if side == "LONG" else -1
            atr = atr_pct / 100 * entry
            wick_sl = entry * (1 - direction * sl_dist / 100)
            ob_cand, ob_zone = g.ob_stop_for(side, entry, wick_sl, h4, atr)
            final_sl, ob_used, _gap = g.apply_ob_stop(
                side, entry, wick_sl, ob_cand, ob_zone, exp_move, 1.0)
            sl_dist = abs(final_sl / entry - 1) * 100
        except Exception:
            pass
    R = sl_dist
    direction = 1 if side == "LONG" else -1
    sl = entry * (1 - direction * R / 100)
    tp1 = entry * (1 + direction * 1.5 * R / 100)
    tp2 = entry * (1 + direction * 2.5 * R / 100)
    tp3 = entry * (1 + direction * max(exp_move, 2.5 * R) / 100)
    return sl_dist, exp_move, tp1, tp2, tp3, ob_used, sl


# ------------------------------------------------------------------ exits
def exit_ladder(d1h, i, side, sl, tp1, tp2, tp3):
    """Phase 2 bakeoff.exit_ladder. Returns (gross%, reason, exit_idx)."""
    d = d1h; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1

    def leg(px):
        return (px / entry - 1) if direction == 1 else (1 - px / entry)

    remaining, pnl = 1.0, 0.0
    b1 = b2 = b3 = False
    reason = "TIME_STOP"
    ei = min(i + 24, len(d["c"]) - 1)
    for j in range(1, 25):
        k = i + j
        if k >= len(d["c"]):
            break
        lo, hi = d["l"][k], d["h"][k]
        sl_hit = (lo <= sl) if direction == 1 else (hi >= sl)
        if sl_hit:
            pnl += remaining * leg(sl); remaining = 0.0
            reason = "SL"; ei = k; break
        if not b1 and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            pnl += 0.40 * leg(tp1); remaining -= 0.40; b1 = True; reason = "TP1"
        if b1 and not b2 and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            pnl += 0.35 * leg(tp2); remaining -= 0.35; b2 = True; reason = "TP2"
        if b1 and b2 and not b3 and ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            pnl += 0.25 * leg(tp3); remaining -= 0.25; b3 = True
            reason = "TP3"; ei = k; break
    if remaining > 0:
        pnl += remaining * leg(float(d["c"][ei]))
        reason = "TIME_STOP" if reason == "TIME_STOP" else reason + "+TIME"
    return pnl * 100, reason, ei


def exit_close_with_stop(d1h, i, side, sl_dist_pct):
    """N3 exit: 24h close, with a v10 stop as a loss cap (stop checked first
    each bar, like the ladder). Returns (gross%, reason, exit_idx)."""
    d = d1h; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    sl = entry * (1 - direction * sl_dist_pct / 100)
    ei = min(i + 24, len(d["c"]) - 1)
    for j in range(1, 25):
        k = i + j
        if k >= len(d["c"]):
            break
        lo, hi = d["l"][k], d["h"][k]
        if (lo <= sl) if direction == 1 else (hi >= sl):
            r = (sl / entry - 1) if direction == 1 else (1 - sl / entry)
            return r * 100, "SL", k
    r = (float(d["c"][ei]) / entry - 1) if direction == 1 else (1 - float(d["c"][ei]) / entry)
    return r * 100, "CLOSE24", ei


def exit_s4_race(d1h, i, side, stop_px, tp_px):
    """S4-style race: TP (1.0R) full exit vs stop vs bar+24 close.
    Tie within a bar -> nearer level to the bar's open first (Phase 2 S4).
    Returns (gross%, reason, exit_idx)."""
    d = d1h; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    R = abs(tp_px / entry - 1) * 100  # TP distance == 1R by construction
    ei = min(i + 24, len(d["c"]) - 1)
    for k in range(i + 1, min(i + 25, len(d["c"]))):
        if direction == 1:
            hs = d["l"][k] <= stop_px; ht = d["h"][k] >= tp_px
        else:
            hs = d["h"][k] >= stop_px; ht = d["l"][k] <= tp_px
        if hs and ht:
            sl_first = abs(d["o"][k] - stop_px) < abs(d["o"][k] - tp_px)
            return (-R if sl_first else R), ("SL" if sl_first else "TP1"), k
        if hs:
            return -R, "SL", k
        if ht:
            return R, "TP1", k
    r = (float(d["c"][ei]) / entry - 1) if direction == 1 else (1 - float(d["c"][ei]) / entry)
    return r * 100, "TIMEOUT", ei


# ------------------------------------------------------------------ HAR gate helpers
def har_sigma_for_day(dates_s, sigma, day_start_s):
    """sigma_hat forecast for the UTC day starting at day_start_s (unix s).
    Returns None if no forecast exists for that day."""
    j = int(np.searchsorted(dates_s, day_start_s))
    if j < len(dates_s) and int(dates_s[j]) == int(day_start_s):
        return float(sigma[j])
    return None


def har_trailing_stats(dates_s, sigma, day_start_s, q=90, med=30):
    """Trailing-q-day sigma distribution (forecasts strictly before the day)
    and trailing-med-day median. Returns (trailing_array, median) or (None, None)
    if fewer than 30 trailing values exist."""
    j = int(np.searchsorted(dates_s, day_start_s))
    trail = sigma[max(0, j - q):j]
    if len(trail) < 30:
        return None, None
    med_arr = sigma[max(0, j - med):j]
    return trail, float(np.median(med_arr))


# ------------------------------------------------------------------ simulator
def max_pos(equity):
    if equity < 2:
        return 1
    return min(6, 1 + int(math.floor(math.log2(equity))))


def simulate(signals, d1h_by_coin, fee=FEE, size_default=0.10):
    """signals: dicts with coin, entry_ts, exit_ts, entry_px, side,
    pnl_gross, reason, kind, strength, entry_idx, exit_idx, and optional
    size_frac. Returns (trades, curve[(iso_date, equity)], summary).
    Curve: daily MTM snapshots at 23:00 UTC."""
    sigs = sorted(signals, key=lambda s: (s["entry_ts"], -s.get("strength", 0)))
    cash = 1.0
    opens = []
    trades = []
    skipped = 0

    def settle(upto_ts):
        nonlocal cash
        keep = []
        for o in opens:
            if o["exit_ts"] <= upto_ts:
                cash += o["size"] * (1 + o["pnl_net"] / 100)
                trades.append(o)
            else:
                keep.append(o)
        return keep

    def mtm_equity(ts_ms):
        eq = cash
        for o in opens:
            d = d1h_by_coin[o["coin"]]
            k = int(np.searchsorted(d["t"], ts_ms, side="right")) - 1
            k = min(max(k, 0), len(d["c"]) - 1)
            px = float(d["c"][k])
            r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
            eq += o["size"] * (1 + r)
        return eq

    cur_day = datetime(2025, 7, 1, tzinfo=UTC)
    end_day = datetime(2026, 11, 26, tzinfo=UTC)
    curve = []
    for s in sigs:
        while cur_day <= end_day and ms(cur_day) + 23 * 3600 * 1000 <= s["entry_ts"]:
            snap = ms(cur_day) + 23 * 3600 * 1000
            opens[:] = settle(snap)
            curve.append((cur_day.date().isoformat(), mtm_equity(snap)))
            cur_day += timedelta(days=1)
        opens[:] = settle(s["entry_ts"])
        equity = cash + sum(o["size"] for o in opens)
        if len(opens) >= max_pos(equity) or any(o["coin"] == s["coin"] for o in opens):
            skipped += 1
            continue
        sf = float(s.get("size_frac", size_default))
        size = sf * equity
        o = dict(s)
        o["size"] = size
        o["pnl_net"] = o["pnl_gross"] - fee
        opens.append(o)
        cash -= size
    while cur_day <= end_day:
        snap = ms(cur_day) + 23 * 3600 * 1000
        opens[:] = settle(snap)
        curve.append((cur_day.date().isoformat(), mtm_equity(snap)))
        cur_day += timedelta(days=1)
    for o in opens:  # exits past data end: MTM at last close (should not happen)
        d = d1h_by_coin[o["coin"]]
        px = float(d["c"][-1])
        r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
        o = dict(o)
        o["pnl_gross"] = r * 100
        o["pnl_net"] = r * 100 - fee
        o["reason"] = (o.get("reason", "") or "") + "+TRUNCATED"
        cash += o["size"] * (1 + o["pnl_net"] / 100)
        trades.append(o)
    seen = {}
    for dt, eq in curve:
        seen[dt] = eq
    curve = sorted(seen.items())
    eqs = np.array([e for _, e in curve]) if curve else np.array([1.0])
    peak = np.maximum.accumulate(eqs)
    dd = float(np.max((peak - eqs) / peak) * 100) if len(eqs) else 0.0
    wins = sum(1 for t in trades if t["pnl_net"] > 0)
    # accounting identity: sum of per-trade net $ P&L must equal final - 1
    pnl_sum = float(sum(t["size"] * t["pnl_net"] / 100 for t in trades))
    return trades, curve, {
        "n": len(trades), "wins": wins,
        "win_rate": wins / len(trades) if trades else 0.0,
        "max_dd_pct": dd, "skipped": skipped, "final_net": float(cash),
        "pnl_sum_usd": pnl_sum,
        "identity_err": float(cash - 1.0 - pnl_sum),
        "equity_curve": curve}


def run_strategy(sid, signals, d1h_by_coin, fee=FEE):
    """Simulate net + gross, save trades/equity CSVs, return summary dict."""
    trades, curve, summ = simulate(signals, d1h_by_coin, fee=fee)
    _t2, _c2, summ_g = simulate(signals, d1h_by_coin, fee=0.0)
    summ["final_gross"] = summ_g["final_net"]
    summ["mean_pnl_net_pct"] = float(np.mean([t["pnl_net"] for t in trades])) if trades else 0.0
    with open(os.path.join(OUT, f"trades_{sid}.csv"), "w") as fh:
        fh.write("coin,entry_date,entry_px,side,kind,reason,exit_date,"
                 "pnl_gross_pct,pnl_net_pct,size_usd,size_frac\n")
        for t in trades:
            fh.write(f"{t['coin']},{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['entry_px']:.8g},{t['side']},{t.get('kind','')},{t.get('reason','')},"
                     f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['pnl_gross']:.4f},{t['pnl_net']:.4f},{t['size']:.6f},"
                     f"{t.get('size_frac', 0.10):.4f}\n")
    with open(os.path.join(OUT, f"equity_{sid}.csv"), "w") as fh:
        fh.write("date,equity_net\n")
        for dt, eq in curve:
            fh.write(f"{dt},{eq:.6f}\n")
    print(f"[{sid}] n={summ['n']} win={summ['win_rate']:.1%} "
          f"final_net=${summ['final_net']:.4f} final_gross=${summ['final_gross']:.4f} "
          f"maxDD={summ['max_dd_pct']:.2f}% skipped={summ['skipped']} "
          f"identity_err={summ['identity_err']:.2e}", flush=True)
    return summ
