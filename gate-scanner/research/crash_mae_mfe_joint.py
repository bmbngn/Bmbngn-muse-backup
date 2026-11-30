#!/usr/bin/env python3
"""Joint SL/TP outcomes for S1 crash-bounce events.

The marginal SL/TP hit-rate tables overstate a system: a stop usually
fires BEFORE the bounce (98% of events dip below entry), so the joint
outcome — which fires first, stop or target, bar by bar — is the honest
answer. Within a single 4h bar, if both the stop level (low) and the
target level (high) are touched, order is unknowable from OHLC: counted
as STOPPED first (conservative for a long) and reported separately as
ambiguous bars.

Pairs tested (SL, TP) in %: (-3,+3), (-5,+3), (-5,+5), (-8,+5),
(-10,+5), (-5,+8), (-8,+8), (-10,+10).
"""
import os, sys, json, bisect
import numpy as np
sys.path.insert(0, os.path.expanduser(
    "~/workspace/gate-scanner/research/book-200coin-1000day/ml"))
from blank_slate_ml import load_coin_tf, UNIVERSE

BASE = os.path.expanduser("~/workspace/gate-scanner/research")
CUT_MS = 1751328000 * 1000
Y2026_MS = 1767225600 * 1000
W16 = 16 * 3600 * 1000
PAIRS = [(-3, 3), (-5, 3), (-5, 5), (-8, 5), (-10, 5), (-5, 8),
         (-8, 8), (-10, 10)]


def main():
    orig = set(json.load(open(os.path.join(
        BASE, "book-200coin-1000day/universe/existing-100.json"))))
    series = {}
    for coin in UNIVERSE:
        df = load_coin_tf(coin, "4h")
        if df is None or len(df) < 10:
            continue
        series[coin] = (
            df["open_time"].to_numpy(np.int64),
            df["close"].to_numpy(np.float64),
            df["high"].to_numpy(np.float64),
            df["low"].to_numpy(np.float64),
        )
    crash_idx, all_sig = {}, []
    for coin, (ts, cl, hi, lo) in series.items():
        idx = np.where(cl[1:] <= 0.90 * cl[:-1])[0] + 1
        crash_idx[coin] = idx
        all_sig.extend(int(ts[i]) for i in idx)
    all_sig.sort()

    events = []
    for coin, (ts, cl, hi, lo) in series.items():
        crash_set = set(int(i) for i in crash_idx[coin])
        for i in crash_idx[coin]:
            if i + 4 >= len(cl):
                continue
            entry = cl[i]
            priors_pc = sum(1 for j in range(max(1, i - 4), i)
                            if j in crash_set)
            t = int(ts[i])
            priors_glob = (bisect.bisect_left(all_sig, t) -
                           bisect.bisect_left(all_sig, t - W16))
            events.append({
                "coin": coin, "ts": t,
                "group": "orig100" if coin in orig else "new100",
                "window": "discovery" if t < CUT_MS else "verification",
                "recent": "2026" if t >= Y2026_MS else "older",
                "priors_pc": priors_pc, "priors_glob": priors_glob,
                "entry": entry,
                "hold_lo": lo[i + 1:i + 5].copy(),
                "hold_hi": hi[i + 1:i + 5].copy(),
                "close_ret": float(cl[i + 4] / entry - 1) * 100,
            })

    def joint(evs, sl, tp):
        n = len(evs)
        if n == 0:
            return {"n": 0}
        stop_first = tp_first = neither = ambig = 0
        outcomes = []
        for e in evs:
            entry = e["entry"]
            sl_px = entry * (1 + sl / 100.0)
            tp_px = entry * (1 + tp / 100.0)
            res, out = None, None
            for k in range(4):
                lo_b, hi_b = e["hold_lo"][k], e["hold_hi"][k]
                hit_sl = lo_b <= sl_px
                hit_tp = hi_b >= tp_px
                if hit_sl and hit_tp:
                    ambig += 1
                    res, out = "stop", sl  # conservative: stop first
                    break
                if hit_sl:
                    res, out = "stop", sl
                    break
                if hit_tp:
                    res, out = "tp", tp
                    break
            if res is None:
                res, out = "neither", e["close_ret"]
            if res == "stop":
                stop_first += 1
            elif res == "tp":
                tp_first += 1
            else:
                neither += 1
            outcomes.append(out)
        return {
            "n": n,
            "pct_stop_first": round(stop_first / n * 100, 1),
            "pct_tp_first": round(tp_first / n * 100, 1),
            "pct_neither_held_to_close": round(neither / n * 100, 1),
            "pct_ambiguous_same_bar_counted_as_stop": round(ambig / n * 100, 1),
            "mean_outcome_pct_gross": round(float(np.mean(outcomes)), 2),
            "median_outcome_pct_gross": round(float(np.median(outcomes)), 2),
        }

    s1_pc = [e for e in events if e["priors_pc"] >= 1]
    first_pc = [e for e in events if e["priors_pc"] == 0]
    s1_glob = [e for e in events if e["priors_glob"] >= 1]

    res = {}
    for name, evs in (
        ("s1_per_coin_pooled", s1_pc),
        ("s1_per_coin_discovery", [e for e in s1_pc if e["window"] == "discovery"]),
        ("s1_per_coin_verification", [e for e in s1_pc if e["window"] == "verification"]),
        ("s1_per_coin_new100", [e for e in s1_pc if e["group"] == "new100"]),
        ("s1_per_coin_orig100", [e for e in s1_pc if e["group"] == "orig100"]),
        ("first_legs_per_coin", first_pc),
        ("s1_global_pooled", s1_glob),
        ("s1_global_verification", [e for e in s1_glob if e["window"] == "verification"]),
    ):
        res[name] = {f"SL{sl}/TP{tp}": joint(evs, sl, tp) for sl, tp in PAIRS}

    with open(os.path.join(BASE, "crash-mae-mfe-joint.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
