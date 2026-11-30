"""Structure-TP backtest (research only, no scanner changes).

Universe: top 15 contracts by 7d volume from scan-2026-11-23-2100.json.
Data: Gate.io public daily candles, limit 110 (~Aug 5 - Nov 23, 2026).
Warm-up 20 days -> 90 scored days per contract (1350 day-observations).

NO LOOKAHEAD: every level is computed from completed prior days plus the
scored day's own open. Outcome uses that day's high/close only.

Candidates (LONG side; mirror for SHORT):
  A1/A2/A3  open + 0.5 / 1.0 / 1.5 x ATR(14)  (ATR = mean of last 14 daily TRs)
  B1        most recent confirmed 2-bar fractal swing high above the open
            (a swing high on day d needs d+2 closes to confirm, so at the
            open of day i only d <= i-3 count)
  B2        prior day's high
  C1/C2     Fib 1.272 / 1.618 extensions of the prior 10-day range:
            H = max high, L = min low of prior 10 days;
            levels H + 0.272*(H-L), H + 0.618*(H-L)
  D         Bollinger upper band: SMA20 of prior 20 closes + 2x population std
  BASE3/5   fixed +3% / +5% from the open (today's ~1.5R / ~2.5R)

Outcome per scored day (level must be above the open to count):
  reached      = day high >= level
  reversed     = reached AND day close <  level  (closed back below after touching)
  blew through = reached AND day close >= level
  banked rate  = reached AND reversed, as a share of ALL valid days
                 (days where exiting at the level captured the move)

Split adjustment: a forward split shows as an overnight gap-down, so if
open_j / close_{j-1} < 0.6 the day is treated as a split and every earlier
candle is rescaled by that ratio. (SNDK did an 8-for-1 split on Nov 20,
2026; expect a factor ~0.125.) Any adjustment is logged.
"""
import json
import math
import os
import statistics
import sys

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as gs

OUT_DIR = "/home/hatch/workspace/gate-scanner/tp_research"
os.makedirs(OUT_DIR, exist_ok=True)

SCAN_FILE = ("/home/hatch/workspace/goals/gate-io-futures-scanner-twice-daily/"
             "hidden_files/scan-2026-11-23-2100.json")
LIMIT = 110
WARMUP = 20  # days of history before the first scored day


def load_top15():
    d = json.load(open(SCAN_FILE))
    res = sorted(d["results"], key=lambda r: r["vol7d_usd"], reverse=True)[:15]
    return [r["contract"] for r in res]


def split_adjust(candles):
    """Detect splits. Two shapes:
    (a) overnight split: open gaps down >40% vs the prior close;
        rescale every earlier candle by open/prev_close.
    (b) intraday split (SNDK 8-for-1, Nov 20 2026): the split lands
        mid-session, so the open is still at the old scale (open ~=
        prev close) but the close collapses >40% below the open while
        the day's low is already at the new scale. Rescaling would
        invent a factor, so instead the split day is recorded and any
        scored day whose 20-day computation window contains it is
        EXCLUDED (its ATR/Bollinger/Fib/swing inputs mix two price
        scales). Returns (candles, overnight_adjustments, split_day_indices)."""
    adj = []
    out = list(candles)
    split_days = []
    for j in range(1, len(out)):
        prev_c = gs.f(out[j - 1]["c"])
        o = gs.f(out[j]["o"])
        cl = gs.f(out[j]["c"])
        if prev_c and o and o / prev_c < 0.6:
            factor = o / prev_c
            for k in range(j):
                for key in ("o", "h", "l", "c"):
                    out[k][key] = gs.f(out[k][key]) * factor
            adj.append({"index": j, "date_ts": out[j]["t"], "factor": factor,
                        "prev_close": prev_c, "open": o})
        elif prev_c and o and cl and cl / o < 0.6 and abs(o / prev_c - 1) < 0.05:
            # intraday split: open at old scale, close collapsed to new scale
            split_days.append(j)
    return out, adj, split_days


def tr(prev_close, h, l, c):
    if prev_close is None:
        return h - l
    return max(h - l, abs(h - prev_close), abs(l - prev_close))


def fractal_swing_highs(highs):
    """Indices d where highs[d] is a 2-bar fractal swing high:
    higher than the highs of the 2 days before and the 2 days after."""
    out = []
    for d in range(2, len(highs) - 2):
        h = highs[d]
        if h > highs[d - 1] and h > highs[d - 2] and h > highs[d + 1] and h > highs[d + 2]:
            out.append(d)
    return out


def run():
    contracts = load_top15()
    print("Top 15:", contracts, flush=True)
    all_rows = []
    adjustments = {}
    per_contract = {}

    for contract in contracts:
        raw = gs.candles(contract, "1d", LIMIT)
        raw = sorted(raw, key=lambda x: gs.f(x["t"]))
        candles, adj, split_days = split_adjust(raw)
        if adj:
            adjustments[contract] = adj
            print(f"  {contract}: split-adjusted x{adj[0]['factor']:.4f} "
                  f"at index {adj[0]['index']}", flush=True)
        if split_days:
            adjustments[contract] = adjustments.get(contract, []) + [
                {"intraday_split_index": j, "date_ts": candles[j]["t"],
                 "open": gs.f(candles[j]["o"]), "close": gs.f(candles[j]["c"])}
                for j in split_days]
            print(f"  {contract}: intraday split day(s) at index {split_days} "
                  f"- scored days whose 20d window contains them are excluded",
                  flush=True)
        o = [gs.f(x["o"]) for x in candles]
        h = [gs.f(x["h"]) for x in candles]
        l = [gs.f(x["l"]) for x in candles]
        c = [gs.f(x["c"]) for x in candles]
        n = len(candles)
        swings = fractal_swing_highs(h)
        rows = []
        excluded_split = 0
        for i in range(WARMUP, n):
            # skip scored days whose 20-day computation window contains
            # an intraday split day (mixed price scales)
            if any(i - 20 <= j <= i for j in split_days):
                excluded_split += 1
                continue
            op = o[i]
            # ATR(14) from the 14 completed days before i
            trs = [tr(c[j - 1], h[j], l[j], c[j]) for j in range(i - 14, i)]
            atr = sum(trs) / 14.0
            # Bollinger upper from prior 20 closes
            closes20 = c[i - 20:i]
            sma20 = sum(closes20) / 20.0
            sd20 = statistics.pstdev(closes20)
            bb_up = sma20 + 2 * sd20
            # most recent confirmed swing high above the open
            # (confirmed at close of d+2, so d <= i-3)
            confirmed = [d for d in swings if d <= i - 3]
            swing_hi = None
            for d in reversed(confirmed):
                if h[d] > op:
                    swing_hi = h[d]
                    break
            # Fib: prior 10-day range
            h10 = max(h[i - 10:i])
            l10 = min(l[i - 10:i])
            fib127 = h10 + 0.272 * (h10 - l10)
            fib162 = h10 + 0.618 * (h10 - l10)
            levels = {
                "ATR0.5": op + 0.5 * atr,
                "ATR1.0": op + 1.0 * atr,
                "ATR1.5": op + 1.5 * atr,
                "SwingHigh": swing_hi,
                "PrevDayHigh": h[i - 1],
                "Fib1.272": fib127,
                "Fib1.618": fib162,
                "BollUpper": bb_up,
                "Fixed3pct": op * 1.03,
                "Fixed5pct": op * 1.05,
            }
            row = {"contract": contract, "index": i, "ts": candles[i]["t"],
                   "open": op, "high": h[i], "close": c[i], "atr_pct": atr / op * 100}
            for name, lvl in levels.items():
                if lvl is None or lvl <= op:
                    row[name] = None
                    continue
                row[name] = {
                    "level": lvl,
                    "dist_pct": (lvl / op - 1) * 100,
                    "reached": h[i] >= lvl,
                    "reversed": (h[i] >= lvl) and (c[i] < lvl),
                    "blew": (h[i] >= lvl) and (c[i] >= lvl),
                    "close_vs_level_pct": (c[i] / lvl - 1) * 100,
                }
            rows.append(row)
        per_contract[contract] = rows
        all_rows.extend(rows)
        print(f"  {contract}: {len(rows)} scored days"
              + (f" ({excluded_split} excluded: split-contaminated window)"
                 if excluded_split else ""), flush=True)

    names = ["ATR0.5", "ATR1.0", "ATR1.5", "SwingHigh", "PrevDayHigh",
             "Fib1.272", "Fib1.618", "BollUpper", "Fixed3pct", "Fixed5pct"]
    stats = {}
    for name in names:
        valid = [r for r in all_rows if r.get(name)]
        reached = [r for r in valid if r[name]["reached"]]
        reversed_ = [r for r in valid if r[name]["reversed"]]
        blew = [r for r in valid if r[name]["blew"]]
        dists = sorted(r[name]["dist_pct"] for r in valid)
        def med(xs):
            return statistics.median(xs) if xs else None
        stats[name] = {
            "n_valid": len(valid),
            "n_reached": len(reached),
            "reach_rate": len(reached) / len(valid) if valid else None,
            "n_reversed": len(reversed_),
            "reversal_rate_given_reached": len(reversed_) / len(reached) if reached else None,
            "n_blew": len(blew),
            "blow_rate_given_reached": len(blew) / len(reached) if reached else None,
            "banked_rate": len(reversed_) / len(valid) if valid else None,
            "median_dist_pct": med(dists),
            "p25_dist_pct": dists[len(dists) // 4] if dists else None,
            "p75_dist_pct": dists[(3 * len(dists)) // 4] if dists else None,
            "median_close_vs_level_when_reversed_pct": med([r[name]["close_vs_level_pct"] for r in reversed_]),
            "median_close_vs_level_when_blew_pct": med([r[name]["close_vs_level_pct"] for r in blew]),
        }
        # per-contract reach rates, to check one-contract dominance
        by_c = {}
        for contract in contracts:
            v = [r for r in per_contract[contract] if r.get(name)]
            rr = [r for r in v if r[name]["reached"]]
            by_c[contract] = {"n": len(v),
                              "reach": len(rr) / len(v) if v else None}
        stats[name]["per_contract"] = by_c

    # typical TP1 distance from the scanner's own history (actionable setups)
    import glob
    tp1_dists, tp2_dists = [], []
    for f in sorted(glob.glob("/home/hatch/workspace/goals/gate-io-futures-scanner-twice-daily/hidden_files/scan-*.json")):
        dd = json.load(open(f))
        for r in dd["results"]:
            if r.get("actionable"):
                tp1_dists.append(abs(r["tp1"] / r["price"] - 1) * 100)
                tp2_dists.append(abs(r["tp2"] / r["price"] - 1) * 100)
    history = {
        "n_actionable": len(tp1_dists),
        "median_tp1_dist_pct": statistics.median(tp1_dists) if tp1_dists else None,
        "median_tp2_dist_pct": statistics.median(tp2_dists) if tp2_dists else None,
        "tp1_dists_pct": sorted(tp1_dists),
        "tp2_dists_pct": sorted(tp2_dists),
    }

    out = {
        "generated_utc": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(),
        "contracts": contracts,
        "candles_limit": LIMIT,
        "warmup_days": WARMUP,
        "scored_days_per_contract": {k: len(v) for k, v in per_contract.items()},
        "total_scored_days": len(all_rows),
        "split_adjustments": adjustments,
        "split_note": ("SNDK did an 8-for-1 split on Nov 20, 2026, landing "
                       "mid-session (open $750 pre-split scale, close $81 "
                       "post-split). Gate's candles are NOT split-adjusted, "
                       "so SNDK scored days Nov 20-23 are excluded; its "
                       "earlier 86 scored days are internally consistent "
                       "pre-split prices and are kept."),
        "candidate_stats": stats,
        "scanner_history_tp_distances": history,
        "rows": all_rows,
    }
    with open(os.path.join(OUT_DIR, "numbers.json"), "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    print("\nSaved numbers.json", flush=True)
    for name in names:
        s = stats[name]
        print(f"{name:12s} n={s['n_valid']:4d} reach={s['reach_rate']:.3f} "
              f"rev|reach={s['reversal_rate_given_reached']} "
              f"banked={s['banked_rate']:.3f} medDist={s['median_dist_pct']:.2f}%", flush=True)
    print("history median TP1 dist:", history["median_tp1_dist_pct"],
          "TP2:", history["median_tp2_dist_pct"], flush=True)
    return out


if __name__ == "__main__":
    run()
