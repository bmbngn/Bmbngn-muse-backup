#!/usr/bin/env python3
"""Exit-fixes re-simulation on the 200 sweep points (Track A).

Re-simulates every one of the 200 random scanner reads (50 first50 +
150 sweep150, BTC/ETH/BNB, Sep 2024-Nov 2026 1h data) with variant
SL/TP ladders, using replay.evaluate()'s exit logic exactly (SL
checked first within a candle, TP1 40% / TP2 35% / TP3-or-time-stop
25%, 24h horizon, 1h touch checks). MEASUREMENT ONLY.

Fixed definitions (written before running):
  * Entry price = recorded scanner price at the point; side as recorded.
  * R0 = exact recorded stop distance |sl/price-1|*100 (v3/v10 stop).
  * BASE: R0, TP1=1.5R, TP2=2.5R, TP3 as recorded.
  * W80:  R = per-coin 80%-survival distance (BTC 2.78 / ETH 4.25 /
    BNB 3.08, from survival80.py reproduction of test 4), TP1=1.5R,
    TP2=2.5R, TP3 = max(exp_move, 2.5R) unless swing (kept).
  * W200: R = 2.0% flat, same TP multiples.
  * W250: R = 2.5% flat, same TP multiples.
  * T10:  R = R0, TP1 = 1.0R, TP2 = 2.5R, TP3 as BASE.
  * Cxx:  best wider-stop variant x TP1 = 1.0R (computed for each W).
  * TP3 rule: if recorded tp3_source is swing_high/swing_low the
    recorded swing price is kept (it is a price level, not an R
    multiple); otherwise TP3 = price*(1+dir*max(exp_move_pct, 2.5R)/100),
    i.e. tp3_level()'s p24h/tp2 branch.
  * Fees: 0.15% round-trip per trade, subtracted from blended P&L %.
  * EV in R (net) = mean over trades of (blended_pnl_pct - 0.15)/R.
    Breakeven for a kR target alone is 1/(1+k) before fees.
  * Stop survival = share of trades where the stop level is NEVER
    touched in the 24h window (test-4 definition: adverse excursion
    never reaches the stop). SL-before-any-TP (sl_hit_first) is
    reported alongside for reference.
  * Split-sample: first 70% vs last 30% by timestamp (chronological).

Validation: BASE recomputed from recorded levels must reproduce the
recorded blended_pnl_pct exactly for all 200 points before any
variant number is trusted.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = "/home/hatch/workspace/gate-scanner/research/replay"
sys.path.insert(0, HERE)
from load_data import load_coin_np

Z = 1.959964
FEE_PCT = 0.15
D80 = {"BTC": 2.78, "ETH": 4.25, "BNB": 3.08}  # survival80.py repro


def wilson(k, n, z=Z):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def evaluate_np(price, side, sl, tp1, tp2, tp3, h, l, c, idx):
    """Mirror of replay.evaluate() on numpy arrays. Returns dict.

    sl_hit_first: SL was the FIRST event (matches replay.evaluate's
    sl_hit_first = events[0] == 'SL'). sl_hit_any: the stop level was
    touched at any point in the 24h window (the test-4 survival
    definition: adverse excursion never reaches the stop). Stop
    survival reported in this track = 1 - sl_hit_any.
    """
    direction = 1 if side == "LONG" else -1

    def leg(exit_price):
        return (exit_price / price - 1) if direction == 1 else (1 - exit_price / price)

    remaining = 1.0
    pnl = 0.0
    sl_first = False
    sl_any = False
    tp1_hit = tp2_hit = tp3_hit = False
    first_event = None
    for j in range(1, 25):
        lo, hi = float(l[idx + j]), float(h[idx + j])
        sl_hit = (lo <= sl) if direction == 1 else (hi >= sl)
        if sl_hit:
            pnl += remaining * leg(sl)
            remaining = 0.0
            sl_any = True
            if first_event is None:
                first_event = "SL"
                sl_first = True
            break
        if not tp1_hit and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            pnl += 0.40 * leg(tp1)
            remaining -= 0.40
            tp1_hit = True
            if first_event is None:
                first_event = "TP1"
        if tp1_hit and not tp2_hit and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            pnl += 0.35 * leg(tp2)
            remaining -= 0.35
            tp2_hit = True
            if first_event is None:
                first_event = "TP2"
        if tp1_hit and tp2_hit and not tp3_hit and ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            pnl += 0.25 * leg(tp3)
            remaining -= 0.25
            tp3_hit = True
            if first_event is None:
                first_event = "TP3"
            break
    close24 = float(c[idx + 24])
    if remaining > 0:
        pnl += remaining * leg(close24)
        if first_event is None:
            first_event = "TIME_STOP"
    pnl_pct = pnl * 100
    dir_right = ((close24 - price) * direction) > 0
    return {"blended_pnl_pct": round(pnl_pct, 3),
            "blended_pnl_net_pct": round(pnl_pct - FEE_PCT, 3),
            "sl_hit_first": sl_first, "sl_hit_any": sl_any,
            "tp1_hit": tp1_hit,
            "tp2_hit": tp2_hit, "tp3_hit": tp3_hit,
            "direction_right": dir_right,
            "win_gross": pnl_pct > 0, "win_net": (pnl_pct - FEE_PCT) > 0,
            "first_event": first_event}


def levels(price, side, R, tp1_mult, exp_move, tp3_source, tp3_rec):
    d = 1 if side == "LONG" else -1
    sl = price * (1 - d * R / 100)
    tp1 = price * (1 + d * tp1_mult * R / 100)
    tp2 = price * (1 + d * 2.5 * R / 100)
    if tp3_source in ("swing_high", "swing_low"):
        tp3 = tp3_rec
    else:
        tp3 = price * (1 + d * max(exp_move, 2.5 * R) / 100)
    return sl, tp1, tp2, tp3


def load_points():
    pts = []
    res = {}
    for line in open(os.path.join(REPLAY, "replay_results.jsonl")):
        if line.strip():
            r = json.loads(line)
            res[r["point"]] = r
    for line in open(os.path.join(REPLAY, "outcomes_50.jsonl")):
        if line.strip():
            r = json.loads(line)
            base = res[r["point"]]
            pts.append({"source": "first50", "coin": r["coin"], "idx": r["idx"],
                        "ts_wib": r["ts_wib"], "side": r["side"],
                        "confidence": r["confidence"],
                        "actionable": r["actionable"],
                        "price": base["price"], "sl": base["sl"],
                        "tp1": base["tp1"], "tp2": base["tp2"],
                        "tp3": base["tp3"], "tp3_source": base["tp3_source"],
                        "exp_move_pct": base["exp_move_pct"],
                        "sl_dist_pct": base["sl_dist_pct"],
                        "outcome_rec": r["outcome"]})
    for line in open(os.path.join(REPLAY, "sweep_results.jsonl")):
        if line.strip():
            r = json.loads(line)
            pts.append({"source": "sweep150", "coin": r["coin"], "idx": r["idx"],
                        "ts_wib": r["ts_wib"], "side": r["side"],
                        "confidence": r["confidence"],
                        "actionable": r["actionable"],
                        "price": r["price"], "sl": r["sl"],
                        "tp1": r["tp1"], "tp2": r["tp2"],
                        "tp3": r["tp3"], "tp3_source": r["tp3_source"],
                        "exp_move_pct": r["exp_move_pct"],
                        "sl_dist_pct": r["sl_dist_pct"],
                        "outcome_rec": r["outcome"]})
    pts.sort(key=lambda p: p["ts_wib"])
    return pts


def summarise(name, rows):
    """rows: list of (outcome dict, R_pct).

    stop_survival = share of trades where the stop level was NEVER
    touched in the 24h window (test-4 definition: adverse excursion
    never reaches the stop). sl_hit_first (SL before any TP banked)
    is reported alongside for reference.
    """
    n = len(rows)
    sl_any = sum(1 for o, _ in rows if o["sl_hit_any"])
    sl_first = sum(1 for o, _ in rows if o["sl_hit_first"])
    tp1 = sum(1 for o, _ in rows if o["tp1_hit"])
    tp2 = sum(1 for o, _ in rows if o["tp2_hit"])
    tp3 = sum(1 for o, _ in rows if o["tp3_hit"])
    wg = sum(1 for o, _ in rows if o["win_gross"])
    wn = sum(1 for o, _ in rows if o["win_net"])
    pnl = [o["blended_pnl_pct"] for o, _ in rows]
    pnl_net = [o["blended_pnl_net_pct"] for o, _ in rows]
    ev_r_gross = [o["blended_pnl_pct"] / R for o, R in rows]
    ev_r_net = [(o["blended_pnl_pct"] - FEE_PCT) / R for o, R in rows]
    mean = lambda v: sum(v) / len(v)
    return {
        "variant": name, "n": n,
        "stop_survival_pct": round(100 * (1 - sl_any / n), 1),
        "stop_survival_ci": [round(100 * x, 1) for x in wilson(n - sl_any, n)],
        "sl_hit_any_pct": round(100 * sl_any / n, 1),
        "sl_hit_first_pct": round(100 * sl_first / n, 1),
        "tp1_hit_pct": round(100 * tp1 / n, 1),
        "tp1_ci": [round(100 * x, 1) for x in wilson(tp1, n)],
        "tp2_hit_pct": round(100 * tp2 / n, 1),
        "tp2_ci": [round(100 * x, 1) for x in wilson(tp2, n)],
        "tp3_hit_pct": round(100 * tp3 / n, 1),
        "win_pct_gross": round(100 * wg / n, 1),
        "win_pct_net": round(100 * wn / n, 1),
        "mean_blended_pnl_pct_gross": round(mean(pnl), 3),
        "mean_blended_pnl_pct_net": round(mean(pnl_net), 3),
        "ladder_ev_R_gross": round(mean(ev_r_gross), 3),
        "ladder_ev_R_net": round(mean(ev_r_net), 3),
        "median_blended_pnl_pct_net": round(float(np.median(pnl_net)), 3),
    }


def main():
    pts = load_points()
    print(f"Points: {len(pts)} "
          f"({sum(1 for p in pts if p['source']=='first50')} first50 + "
          f"{sum(1 for p in pts if p['source']=='sweep150')} sweep150)")
    print(f"Actionable: {sum(1 for p in pts if p['actionable'])} "
          f"(random reads; only {sum(1 for p in pts if p['actionable'])} "
          f"pass Tier 1)")
    data = {}
    for coin in ("BTC", "ETH", "BNB"):
        t, o, h, l, c = load_coin_np(coin)
        data[coin] = (h, l, c)
        print(f"  {coin}: {len(c)} 1h bars", flush=True)

    # ---- baseline validation against recorded outcomes ----
    bad = 0
    for p in pts:
        h, l, c = data[p["coin"]]
        out = evaluate_np(p["price"], p["side"], p["sl"], p["tp1"],
                          p["tp2"], p["tp3"], h, l, c, p["idx"])
        if abs(out["blended_pnl_pct"] - p["outcome_rec"]["blended_pnl_pct"]) > 0.0015:
            bad += 1
            if bad <= 5:
                print(f"  MISMATCH {p['coin']} {p['ts_wib']}: "
                      f"recomputed {out['blended_pnl_pct']} vs recorded "
                      f"{p['outcome_rec']['blended_pnl_pct']}")
    print(f"Baseline validation: {len(pts)-bad}/{len(pts)} exact "
          f"(blended P&L within 0.0015pp)")
    assert bad == 0, "baseline does not reproduce recorded outcomes"

    # ---- variants ----
    variants = {}

    def run_variant(name, R_fn, tp1_mult):
        rows = []
        for p in pts:
            R = R_fn(p)
            sl, tp1, tp2, tp3 = levels(p["price"], p["side"], R, tp1_mult,
                                      p["exp_move_pct"], p["tp3_source"],
                                      p["tp3"])
            h, l, c = data[p["coin"]]
            out = evaluate_np(p["price"], p["side"], sl, tp1, tp2, tp3,
                              h, l, c, p["idx"])
            rows.append((out, R, p))
        variants[name] = rows
        return rows

    R0 = lambda p: abs(p["sl"] / p["price"] - 1) * 100
    run_variant("BASE", R0, 1.5)
    run_variant("W80", lambda p: D80[p["coin"]], 1.5)
    run_variant("W200", lambda p: 2.0, 1.5)
    run_variant("W250", lambda p: 2.5, 1.5)
    run_variant("T10", R0, 1.0)
    run_variant("C_W80_T10", lambda p: D80[p["coin"]], 1.0)
    run_variant("C_W200_T10", lambda p: 2.0, 1.0)
    run_variant("C_W250_T10", lambda p: 2.5, 1.0)

    # ---- report ----
    summary = {}
    for name, rows in variants.items():
        s = summarise(name, [(o, R) for o, R, _ in rows])
        summary[name] = s
        # split-sample (chronological 70/30)
        n70 = int(len(rows) * 0.7)
        s70 = summarise(name + " [first70%]", [(o, R) for o, R, _ in rows[:n70]])
        s30 = summarise(name + " [last30%]", [(o, R) for o, R, _ in rows[n70:]])
        s["split_first70_ladder_ev_R_net"] = s70["ladder_ev_R_net"]
        s["split_last30_ladder_ev_R_net"] = s30["ladder_ev_R_net"]
        s["split_first70_stop_survival"] = s70["stop_survival_pct"]
        s["split_last30_stop_survival"] = s30["stop_survival_pct"]
        s["split_first70_tp1"] = s70["tp1_hit_pct"]
        s["split_last30_tp1"] = s30["tp1_hit_pct"]
        print(f"\n{name}: n={s['n']} stop-survival {s['stop_survival_pct']}% "
              f"CI {s['stop_survival_ci']} | TP1 {s['tp1_hit_pct']}% "
              f"CI {s['tp1_ci']} | TP2 {s['tp2_hit_pct']}% | "
              f"win net {s['win_pct_net']}% | mean PnL net "
              f"{s['mean_blended_pnl_pct_net']:+.3f}% | "
              f"ladder EV net {s['ladder_ev_R_net']:+.3f}R "
              f"(gross {s['ladder_ev_R_gross']:+.3f}R) | "
              f"split EV net 70/30: {s70['ladder_ev_R_net']:+.3f} / "
              f"{s30['ladder_ev_R_net']:+.3f}R")
    # per-coin for BASE and best combined
    best_w = max(("W80", "W200", "W250"),
                 key=lambda v: summary[v]["ladder_ev_R_net"])
    print(f"\nBest wider-stop variant by ladder EV net: {best_w} "
          f"({summary[best_w]['ladder_ev_R_net']:+.3f}R)")
    for name in ("BASE", best_w, "T10", f"C_{best_w}_T10"):
        print(f"\n-- {name} per coin --")
        for coin in ("BTC", "ETH", "BNB"):
            rows = [(o, R) for o, R, p in variants[name] if p["coin"] == coin]
            s = summarise(f"{name}/{coin}", rows)
            print(f"  {coin}: n={s['n']} surv {s['stop_survival_pct']}% "
                  f"TP1 {s['tp1_hit_pct']}% TP2 {s['tp2_hit_pct']}% "
                  f"win-net {s['win_pct_net']}% meanPnL-net "
                  f"{s['mean_blended_pnl_pct_net']:+.3f}% "
                  f"EV-net {s['ladder_ev_R_net']:+.3f}R")
    # per-coin detail saved too
    per_coin = {}
    for name, rows in variants.items():
        per_coin[name] = {}
        for coin in ("BTC", "ETH", "BNB"):
            per_coin[name][coin] = summarise(
                f"{name}/{coin}",
                [(o, R) for o, R, p in rows if p["coin"] == coin])
    summary["best_wider_stop_variant"] = best_w
    out_path = os.path.join(HERE, "exit_sim_results.json")
    with open(out_path, "w") as fh:
        json.dump({"summary": summary, "per_coin": per_coin,
                   "n_points": len(pts),
                   "actionable_points": sum(1 for p in pts if p["actionable"]),
                   "d80": D80, "fee_pct": FEE_PCT}, fh, indent=1)
    # raw per-point outcomes per variant for audit
    with open(os.path.join(HERE, "exit_sim_outcomes.jsonl"), "w") as fh:
        for name, rows in variants.items():
            for o, R, p in rows:
                fh.write(json.dumps({"variant": name, "coin": p["coin"],
                                     "idx": p["idx"], "ts_wib": p["ts_wib"],
                                     "side": p["side"], "R_pct": round(R, 4),
                                     "outcome": o}) + "\n")
    print(f"\nWrote {out_path} + exit_sim_outcomes.jsonl")


if __name__ == "__main__":
    main()
