#!/usr/bin/env python3
"""Crash MAE/MFE — for every S1-fulfilling 4h crash on the 200-coin/1000-day
dataset, how much further does price fall before it bounces (MAE, for SL)
and how high does the bounce go (MFE, for TP), over the 16h hold.

DESCRIPTIVE ONLY. The book re-test already killed S1 on this data
(80.7% up discovery -> 56.4% verification; discovery success was two
single days). No stop or target derived here revives the rule.

Event (PRIMARY — the live crash watch's rule, per-coin priors):
  crash bar i: close[i] <= 0.90 * close[i-1]
  priors: crash bars among the 4 bars before i (indices i-4..i-1, j>=1)
  S1 actionable: priors >= 1. First legs (priors == 0) = comparison only.
Event (SECONDARY — the book's A1/H2 definition, global priors):
  priors: crash signals (ANY coin) with timestamp in [t-16h, t).
  The book's H2 used this definition; its counts (discovery later-legs
  n=734, verification n=582) are reproduced here as a validation check.
  The watch and the book count priors differently — stated, not hidden.

Hold: next 4 bars (i+1..i+4), 16h. Entry = close[i].
  MAE = min(low[i+1..i+4]) / close[i] - 1   (negative %)
  MFE = max(high[i+1..i+4]) / close[i] - 1  (positive %)
  close_ret = close[i+4]/close[i] - 1
Events need i+4 < len (full hold available).
"""
import os, sys, json, bisect
import numpy as np
sys.path.insert(0, os.path.expanduser(
    "~/workspace/gate-scanner/research/book-200coin-1000day/ml"))
from blank_slate_ml import load_coin_tf, UNIVERSE

BASE = os.path.expanduser("~/workspace/gate-scanner/research")
OUT_JSON = os.path.join(BASE, "crash-mae-mfe-results.json")

CUT_MS = int(1751328000 * 1000)  # 2025-07-01 00:00 UTC
Y2026_MS = int(1767225600 * 1000)  # 2026-01-01 00:00 UTC
WINDOW16H = 16 * 3600 * 1000
SL_LEVELS = [-2, -3, -5, -8, -10, -15]
TP_LEVELS = [1, 2, 3, 5, 8, 10]


def main():
    orig = set(json.load(open(os.path.join(
        BASE, "book-200coin-1000day/universe/existing-100.json"))))
    new100 = set(x["symbol"] for x in json.load(open(os.path.join(
        BASE, "book-200coin-1000day/universe/universe-100new.json"))))
    assert len(UNIVERSE) == 200 and len(orig) == 100 and len(new100) == 100

    # --- load all 4h series, count bars actually used
    series = {}
    total_bars = 0
    for coin in UNIVERSE:
        df = load_coin_tf(coin, "4h")
        if df is None or len(df) < 10:
            print(f"WARN no/short 4h series: {coin}", flush=True)
            continue
        series[coin] = (
            df["open_time"].to_numpy(np.int64),
            df["close"].to_numpy(np.float64),
            df["high"].to_numpy(np.float64),
            df["low"].to_numpy(np.float64),
        )
        total_bars += len(df)
    print(f"coins loaded: {len(series)} / 200, 4h bars used: {total_bars}",
          flush=True)

    # --- crash bars per coin; global pooled signal timestamps
    crash_idx = {}
    all_sig_ts = []
    for coin, (ts, cl, hi, lo) in series.items():
        idx = np.where(cl[1:] <= 0.90 * cl[:-1])[0] + 1
        crash_idx[coin] = idx
        all_sig_ts.extend(int(ts[i]) for i in idx)
    all_sig_ts.sort()
    print(f"total crash bars (>=10% single 4h bar): {len(all_sig_ts)}",
          flush=True)

    # --- build events
    events = []
    for coin, (ts, cl, hi, lo) in series.items():
        idx = crash_idx[coin]
        crash_set = set(int(i) for i in idx)
        for i in idx:
            if i + 4 >= len(cl):
                continue  # full 16h hold not available
            entry = cl[i]
            # per-coin priors: crash bars in the 4 bars before i
            priors_pc = sum(1 for j in range(max(1, i - 4), i)
                            if j in crash_set)
            t = int(ts[i])
            lo_i = bisect.bisect_left(all_sig_ts, t - WINDOW16H)
            hi_i = bisect.bisect_left(all_sig_ts, t)
            priors_glob = hi_i - lo_i
            hold_lo = lo[i + 1:i + 5]
            hold_hi = hi[i + 1:i + 5]
            mae = float(np.min(hold_lo) / entry - 1) * 100
            mfe = float(np.max(hold_hi) / entry - 1) * 100
            events.append({
                "coin": coin, "ts": t, "group": "orig100" if coin in orig else "new100",
                "window": "discovery" if t < CUT_MS else "verification",
                "recent": "2026" if t >= Y2026_MS else "older",
                "drop_pct": round(float(cl[i] / cl[i - 1] - 1) * 100, 2),
                "priors_pc": priors_pc, "priors_glob": priors_glob,
                "mae_pct": round(mae, 4), "mfe_pct": round(mfe, 4),
                "close_ret_pct": round(float(cl[i + 4] / entry - 1) * 100, 4),
                "fell_bar1": bool(lo[i + 1] < entry),
                "close_up_bar1": bool(cl[i + 1] > entry),
            })
    print(f"events with full 16h hold: {len(events)}", flush=True)

    def stats(evs):
        if not evs:
            return {"n": 0}
        mae = np.array([e["mae_pct"] for e in evs])
        mfe = np.array([e["mfe_pct"] for e in evs])
        cr = np.array([e["close_ret_pct"] for e in evs])
        def pct(a, q):
            return round(float(np.percentile(a, q)), 2)
        return {
            "n": len(evs),
            "mae_mean": round(float(np.mean(mae)), 2),
            "mae_median": round(float(np.median(mae)), 2),
            "mae_p25": pct(mae, 25), "mae_p75": pct(mae, 75),
            "mae_p90": pct(mae, 90),
            "mfe_mean": round(float(np.mean(mfe)), 2),
            "mfe_median": round(float(np.median(mfe)), 2),
            "mfe_p25": pct(mfe, 25), "mfe_p75": pct(mfe, 75),
            "mfe_p90": pct(mfe, 90),
            "close_ret_mean": round(float(np.mean(cr)), 2),
            "close_ret_median": round(float(np.median(cr)), 2),
            "pct_close_up": round(float(np.mean(cr > 0)) * 100, 1),
            "pct_fell_bar1": round(float(np.mean([e["fell_bar1"] for e in evs])) * 100, 1),
            "pct_mae_below_entry": round(float(np.mean(mae < 0)) * 100, 1),
            "pct_close_up_bar1": round(float(np.mean([e["close_up_bar1"] for e in evs])) * 100, 1),
            "sl_hit_pct": {str(s): round(float(np.mean(mae < s)) * 100, 1)
                           for s in SL_LEVELS},
            "tp_hit_pct": {str(t): round(float(np.mean(mfe >= t)) * 100, 1)
                           for t in TP_LEVELS},
        }

    def split(evs, key, values):
        return {v: stats([e for e in evs if e[key] == v]) for v in values}

    s1_pc = [e for e in events if e["priors_pc"] >= 1]
    first_pc = [e for e in events if e["priors_pc"] == 0]
    s1_glob = [e for e in events if e["priors_glob"] >= 1]
    first_glob = [e for e in events if e["priors_glob"] == 0]

    res = {
        "bars_4h_used": total_bars,
        "coins_loaded": len(series),
        "total_crash_bars": len(all_sig_ts),
        "events_full_hold": len(events),
        "primary_per_coin_priors": {
            "s1_all": stats(s1_pc),
            "first_legs_comparison": stats(first_pc),
            "by_group": split(s1_pc, "group", ["orig100", "new100"]),
            "by_window": split(s1_pc, "window", ["discovery", "verification"]),
            "by_recent": split(s1_pc, "recent", ["2026", "older"]),
            "by_priors_bucket": {
                "1-5_priors": stats([e for e in s1_pc if 1 <= e["priors_pc"] <= 5]),
                "6+_priors": stats([e for e in s1_pc if e["priors_pc"] >= 6]),
            },
        },
        "secondary_global_priors_book_A1": {
            "s1_all": stats(s1_glob),
            "first_legs_comparison": stats(first_glob),
            "by_window": split(s1_glob, "window", ["discovery", "verification"]),
            "by_group": split(s1_glob, "group", ["orig100", "new100"]),
            "validation_vs_book_H2": {
                "discovery_later_legs_n_book": 734,
                "verification_later_legs_n_book": 582,
                "discovery_later_legs_n_here": len([e for e in s1_glob if e["window"] == "discovery"]),
                "verification_later_legs_n_here": len([e for e in s1_glob if e["window"] == "verification"]),
            },
        },
    }

    # clustering: distinct dates + top dates for S1 (per-coin) events
    from collections import Counter
    import datetime as dt
    dates = Counter(dt.datetime.fromtimestamp(e["ts"] / 1000, dt.timezone.utc)
                    .strftime("%Y-%m-%d") for e in s1_pc)
    res["clustering_per_coin_s1"] = {
        "distinct_dates": len(dates),
        "top_dates": dates.most_common(8),
    }
    dates_g = Counter(dt.datetime.fromtimestamp(e["ts"] / 1000, dt.timezone.utc)
                      .strftime("%Y-%m-%d") for e in s1_glob)
    res["clustering_global_s1"] = {
        "distinct_dates": len(dates_g),
        "top_dates": dates_g.most_common(8),
    }

    with open(OUT_JSON, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: res[k] for k in
                      ("bars_4h_used", "total_crash_bars", "events_full_hold")},
                     indent=1))
    print("S1 per-coin pooled:", json.dumps(res["primary_per_coin_priors"]["s1_all"], indent=1))
    print("S1 global pooled:", json.dumps(res["secondary_global_priors_book_A1"]["s1_all"], indent=1))
    print("validation:", json.dumps(res["secondary_global_priors_book_A1"]["validation_vs_book_H2"], indent=1))
    print("wrote", OUT_JSON, flush=True)


if __name__ == "__main__":
    main()
