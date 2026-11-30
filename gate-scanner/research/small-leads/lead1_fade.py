#!/usr/bin/env python3
"""LEAD 1 — 1h channel-breakout fade as a trade (Track B, 2026-11-27).

FIXED DEFINITIONS (written before running):
- Events: 1h channel breakouts from channel-test/channel_events.json — the
  same detector (D1-D3 of channel-test-2026-11-27.md): 2-bar fractals, 3+3
  swings, least-squares lines, frozen at formation. 69 breakouts, 1h, 6 coins.
- OOS slice: breakout bar timestamp >= 2026-04-02 00:00 UTC (last ~30% of the
  2024-09-01..2026-11-25 window). The channel test's own split-sample put 16
  of 69 breakouts in this slice; the fade direction was discovered on the
  FULL window, so this slice is the closest thing to a holdout available and
  n is small — reported as-is, n>=100 rule NOT met for the OOS slice.
- Trade: enter at the CLOSE of the breakout bar, OPPOSITE the breakout
  direction (fade). Stop = breakout bar's extreme + 0.5 x ATR(14) beyond it:
  upside breakout (fade SHORT): stop = high[bar] + 0.5*ATR14[bar];
  downside breakout (fade LONG): stop = low[bar] - 0.5*ATR14[bar].
  R = |entry - stop| / entry. TP1 = 1.0R, TP2 = 1.5R in the fade direction.
- Exit: first of stop / TP hit on bars bar+1 .. bar+24 (1h bars, H/L);
  same-bar stop+TP tie -> nearer level to that bar's open is hit first
  (same tie rule as the combo-30 race). If neither by bar+24, exit at the
  close of bar+24 (timeout). Events with <24 bars of forward data are
  dropped and counted.
- Fees: 0.15% round-trip subtracted from every completed trade's return.
- Hit rate = TP reached before stop (timeouts count as non-wins, included in
  EV). EV = mean net return per trade. Blended P&L = sum of net returns.
- Bases: (a) 50% coin flip; (b) OOS-slice fade-direction 24h-close base =
  P(close moves opposite the breakout over 24h) on all VALID 1h bars in the
  slice — computed directly, not assumed.
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, wilson, z_two_prop, atr14, FEE_RT
from datetime import datetime, timezone

OUT = os.path.expanduser("~/workspace/gate-scanner/research/small-leads")
EVENTS = json.load(open(os.path.expanduser(
    "~/workspace/gate-scanner/research/channel-test/channel_events.json")))
OOS_START = datetime(2026, 4, 2, tzinfo=timezone.utc).timestamp()
COINS = ["btc", "eth", "bnb", "pepe", "sol", "link"]


def run_trade(o, h, l, c, i, fade_dir, tp_mult):
    """fade_dir +1 long / -1 short. Returns (net_ret, outcome) where outcome
    in {'tp','stop','timeout'}."""
    atr = ATR[i]
    entry = c[i]
    if fade_dir == 1:
        stop = l[i] - 0.5 * atr
        r = (entry - stop) / entry
        tp = entry * (1 + tp_mult * r)
        for k in range(1, 25):
            j = i + k
            hit_stop = l[j] <= stop
            hit_tp = h[j] >= tp
            if hit_stop and hit_tp:
                # nearer level to the bar's open first
                if abs(o[j] - stop) < abs(o[j] - tp):
                    return (stop / entry - 1 - FEE_RT, "stop")
                return (tp / entry - 1 - FEE_RT, "tp")
            if hit_stop:
                return (stop / entry - 1 - FEE_RT, "stop")
            if hit_tp:
                return (tp / entry - 1 - FEE_RT, "tp")
        return (c[i + 24] / entry - 1 - FEE_RT, "timeout")
    else:
        stop = h[i] + 0.5 * atr
        r = (stop - entry) / entry
        tp = entry * (1 - tp_mult * r)
        for k in range(1, 25):
            j = i + k
            hit_stop = h[j] >= stop
            hit_tp = l[j] <= tp
            if hit_stop and hit_tp:
                if abs(o[j] - stop) < abs(o[j] - tp):
                    return (1 - stop / entry - FEE_RT, "stop")
                return (1 - tp / entry - FEE_RT, "tp")
            if hit_stop:
                return (1 - stop / entry - FEE_RT, "stop")
            if hit_tp:
                return (1 - tp / entry - FEE_RT, "tp")
        return (1 - c[i + 24] / entry - FEE_RT, "timeout")


results = {}
for coin in COINS:
    T, O, H, L, C, V = load(coin, "1h")
    globals()["ATR"] = atr14(H, L, C)
    n = len(C)
    # fade-direction 24h-close base on all bars with full forward window
    dn = np.zeros(n, bool)
    dn[:n - 24] = C[24:] < C[:n - 24]
    up = np.zeros(n, bool)
    up[:n - 24] = C[24:] > C[:n - 24]
    brs = [b for b in EVENTS["breakouts"]
           if b["coin"] == coin and b["tf"] == "1h"]
    per = {"coin": coin, "n_bars": n, "events": []}
    for b in brs:
        i = b["bar"]
        if i + 24 >= n:
            per["events"].append({"bar": i, "dropped": True})
            continue
        fade = -b["dir"]  # breakout dir +1 up / -1 down; fade opposite
        row = {"bar": i, "coin": coin, "t": datetime.fromtimestamp(T[i], timezone.utc).isoformat(),
               "brk_dir": b["dir"], "oos": bool(T[i] >= OOS_START),
               "entry": float(C[i]), "atr": float(ATR[i])}
        for tp in (1.0, 1.5):
            ret, oc = run_trade(O, H, L, C, i, fade, tp)
            row[f"tp{tp}"] = {"net_ret": ret, "outcome": oc}
        # 24h-close fade direction correct?
        row["dir_ok"] = bool((dn[i] if fade == 1 else up[i]))
        per["events"].append(row)
    results[coin] = per
    print(f"{coin}: {len(brs)} breakouts, dropped "
          f"{sum(1 for e in per['events'] if e.get('dropped'))}", flush=True)

json.dump(results, open(f"{OUT}/lead1_fade_events.json", "w"), indent=1)


def summarise(rows, label):
    rows = [r for r in rows if not r.get("dropped")]
    n = len(rows)
    if n == 0:
        return {"label": label, "n": 0}
    out = {"label": label, "n": n,
           "dir_ok": sum(r["dir_ok"] for r in rows) / n,
           "dir_ci": list(wilson(sum(r["dir_ok"] for r in rows), n))}
    for tp in ("tp1.0", "tp1.5"):
        wins = sum(1 for r in rows if r[tp]["outcome"] == "tp")
        stops = sum(1 for r in rows if r[tp]["outcome"] == "stop")
        tos = sum(1 for r in rows if r[tp]["outcome"] == "timeout")
        rets = [r[tp]["net_ret"] for r in rows]
        out[tp] = {"hit": wins / n, "hit_ci": list(wilson(wins, n)),
                   "stops": stops, "timeouts": tos,
                   "ev_net": float(np.mean(rets)),
                   "ev_net_pp": float(np.mean(rets) * 100),
                   "blended_net_pp": float(np.sum(rets) * 100),
                   "median_net_pp": float(np.median(rets) * 100)}
    return out


all_rows = [r for c in results.values() for r in c["events"]]
oos_rows = [r for r in all_rows if r.get("oos")]
disc_rows = [r for r in all_rows if not r.get("oos") and not r.get("dropped")]
summary = {
    "oos": summarise(oos_rows, "OOS last-30% (>=2026-04-02)"),
    "disc": summarise(disc_rows, "discovery first-70%"),
    "full": summarise(all_rows, "full window"),
}
# fade-direction 24h-close base in OOS slice, all bars (per coin pooled)
bases = {}
for coin in COINS:
    T, O, H, L, C, V = load(coin, "1h")
    n = len(C)
    m = (T >= OOS_START) & (np.arange(n) < n - 24)
    # base: P(close down) and P(close up) over 24h in slice
    bases[coin] = {"n_slice": int(m.sum()),
                   "p_up24": float(np.mean(C[24:][m[:n - 24]] > C[:n - 24][m[:n - 24]])) if m[:n - 24].sum() else float("nan"),
                   "p_dn24": float(np.mean(C[24:][m[:n - 24]] < C[:n - 24][m[:n - 24]])) if m[:n - 24].sum() else float("nan")}
summary["oos_close_base"] = bases
# pooled fade-direction base: for each OOS breakout, the base is P(close moves
# opposite ITS breakout dir); pool across events using per-coin slice rates
num = den = 0
for r in oos_rows:
    b = bases[r["coin"]]
    # fade LONG (after downside breakout) wins directionally if close UP;
    # fade SHORT (after upside breakout) wins if close DOWN.
    p = b["p_up24"] if r["brk_dir"] == -1 else b["p_dn24"]
    num += p
    den += 1
summary["oos_fade_dir_base"] = num / den if den else float("nan")
json.dump(summary, open(f"{OUT}/lead1_fade_summary.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
