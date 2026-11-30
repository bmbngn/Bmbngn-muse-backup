#!/usr/bin/env python3
"""Analyse the confidence sweep: bucket 200 reads by scanner confidence
and score each bucket's hypothetical-trade win rate.

Inputs:
  outcomes_50.jsonl   — the 50 reused reads (seed 20261126) + outcome
  sweep_results.jsonl — the 150 new reads (seed 20261127) + outcome
Win = blended gross P&L > 0 (blended_pnl_pct). The net-of-fees win
rate (blended_pnl_net_pct > 0) is computed as a sensitivity.
TP1-before-SL = TP1 banked before any SL hit (evaluate() ends the
trade on SL, so tp1_hit is exactly that). Direction-right = 24h close
in the predicted direction.

Buckets: <50, 50-60, 60-68, 68-75, 75-85, 85+.
Wilson 95% CI on every rate. Trend check: bucket win rates in order,
plus Spearman correlation between confidence and win (binary) with a
normal-approximation p-value.

Writes confidence_analysis.json and prints the bucket table.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
Z = 1.959964  # 95%

BUCKETS = [("<50", None, 50), ("50-60", 50, 60), ("60-68", 60, 68),
           ("68-75", 68, 75), ("75-85", 75, 85), ("85+", 85, None)]


def wilson(k, n, z=Z):
    """Wilson score interval for k successes in n trials."""
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def bucket_of(conf):
    for name, lo, hi in BUCKETS:
        if (lo is None or conf >= lo) and (hi is None or conf < hi):
            return name
    return "?"


def spearman(xs, ys):
    """Spearman rho between two equal-length lists + normal-approx p."""
    n = len(xs)

    def ranks(v):
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r

    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) *
                    sum((b - my) ** 2 for b in ry))
    rho = num / den if den else 0.0
    z = rho * math.sqrt(n - 1)
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return rho, p


def n_for_wilson_lower(p_obs, lower_target):
    """Smallest n such that the Wilson lower bound is >= lower_target
    when the observed rate is p_obs (k = round(p_obs * n) wins)."""
    for n in range(1, 2001):
        k = round(p_obs * n)
        lo, _ = wilson(k, n)
        if lo is not None and lo >= lower_target:
            return n, k, lo
    return None, None, None


def main():
    rows = []
    for line in open(os.path.join(HERE, "outcomes_50.jsonl")):
        if line.strip():
            r = json.loads(line)
            rows.append({"source": "first50", "coin": r["coin"],
                         "idx": r["idx"], "ts_wib": r["ts_wib"],
                         "confidence": r["confidence"], "side": r["side"],
                         "actionable": r["actionable"],
                         "outcome": r["outcome"]})
    for line in open(os.path.join(HERE, "sweep_results.jsonl")):
        if line.strip():
            r = json.loads(line)
            rows.append({"source": "sweep150", "coin": r["coin"],
                         "idx": r["idx"], "ts_wib": r["ts_wib"],
                         "confidence": r["confidence"], "side": r["side"],
                         "actionable": r["actionable"],
                         "outcome": r["outcome"]})
    rows = [r for r in rows if r["outcome"] is not None]
    print(f"Reads with outcomes: {len(rows)} "
          f"({sum(1 for r in rows if r['source'] == 'first50')} first50 + "
          f"{sum(1 for r in rows if r['source'] == 'sweep150')} sweep150)")
    print(f"Actionable reads: {sum(1 for r in rows if r['actionable'])}")
    confs = [r["confidence"] for r in rows]
    print(f"Confidence: mean {sum(confs)/len(confs):.1f}, "
          f"min {min(confs)}, max {max(confs)}, "
          f">=68: {sum(1 for c in confs if c >= 68)}, "
          f">=75: {sum(1 for c in confs if c >= 75)}, "
          f">=85: {sum(1 for c in confs if c >= 85)}")

    table = []
    for name, lo, hi in BUCKETS:
        b = [r for r in rows if bucket_of(r["confidence"]) == name]
        n = len(b)
        wins = sum(1 for r in b if r["outcome"]["win_gross"])
        wins_net = sum(1 for r in b if r["outcome"]["win_net"])
        tp1 = sum(1 for r in b if r["outcome"]["tp1_hit"])
        drr = sum(1 for r in b if r["outcome"]["direction_right"])
        wr_lo, wr_hi = wilson(wins, n)
        tp1_lo, tp1_hi = wilson(tp1, n)
        dr_lo, dr_hi = wilson(drr, n)
        mean_pnl = (sum(r["outcome"]["blended_pnl_pct"] for r in b) / n
                    if n else None)
        table.append({"bucket": name, "n": n, "wins": wins,
                      "win_rate": wins / n if n else None,
                      "win_ci": [wr_lo, wr_hi],
                      "win_rate_net": wins_net / n if n else None,
                      "tp1_before_sl": tp1 / n if n else None,
                      "tp1_ci": [tp1_lo, tp1_hi],
                      "direction_right": drr / n if n else None,
                      "direction_ci": [dr_lo, dr_hi],
                      "mean_blended_pnl_pct": mean_pnl})
    print()
    print(f"{'bucket':>6} {'n':>4} {'win%':>7} {'Wilson 95% CI':>17} "
          f"{'win% net':>8} {'TP1<SL':>7} {'dir%':>6} {'meanPnL%':>8}")
    for t in table:
        n = t["n"]
        if n == 0:
            print(f"{t['bucket']:>6} {n:>4}   --")
            continue
        lo, hi = t["win_ci"]
        print(f"{t['bucket']:>6} {n:>4} {t['win_rate']*100:6.1f}% "
              f"[{lo*100:5.1f}%, {hi*100:5.1f}%] "
              f"{t['win_rate_net']*100:7.1f}% "
              f"{t['tp1_before_sl']*100:6.1f}% "
              f"{t['direction_right']*100:5.1f}% "
              f"{t['mean_blended_pnl_pct']:+7.2f}%")

    # Overall + trend
    n = len(rows)
    wins = sum(1 for r in rows if r["outcome"]["win_gross"])
    o_lo, o_hi = wilson(wins, n)
    rho, p = spearman([r["confidence"] for r in rows],
                      [1 if r["outcome"]["win_gross"] else 0 for r in rows])
    conf_w = [r["confidence"] for r in rows
              if r["outcome"]["win_gross"]]
    conf_l = [r["confidence"] for r in rows
              if not r["outcome"]["win_gross"]]
    print()
    print(f"Overall win rate: {wins}/{n} = {wins/n:.1%} "
          f"Wilson 95% CI [{o_lo*100:.1f}%, {o_hi*100:.1f}%]")
    print(f"Mean confidence of wins: {sum(conf_w)/len(conf_w):.1f} "
          f"(n={len(conf_w)}); of losses: {sum(conf_l)/len(conf_l):.1f} "
          f"(n={len(conf_l)})")
    print(f"Spearman(conf, win): rho={rho:+.3f}, p={p:.3f}")
    rates = [(t["bucket"], t["win_rate"]) for t in table if t["n"] > 0]
    mono = all(rates[i][1] <= rates[i + 1][1]
               for i in range(len(rates) - 1))
    print(f"Win rate monotone rising across non-empty buckets: {mono}")

    # Direct answer: minimum bucket with >=90% win rate
    passing = [t for t in table
               if t["n"] > 0 and t["win_rate"] is not None
               and t["win_rate"] >= 0.90]
    if passing:
        best = passing[0]
        answer = (f"minimum confidence {best['bucket']} "
                  f"(win {best['wins']}/{best['n']} = "
                  f"{best['win_rate']:.1%}, CI "
                  f"[{best['win_ci'][0]*100:.1f}%, "
                  f"{best['win_ci'][1]*100:.1f}%])")
    else:
        best = max((t for t in table if t["n"] > 0),
                   key=lambda t: t["win_rate"])
        answer = (f"NONE reaches 90%; best bucket {best['bucket']} "
                  f"({best['wins']}/{best['n']} = {best['win_rate']:.1%}, "
                  f"CI [{best['win_ci'][0]*100:.1f}%, "
                  f"{best['win_ci'][1]*100:.1f}%])")
    print(f"DIRECT ANSWER: {answer}")

    # What n would a tight 90% claim need?
    for target in (0.80, 0.85):
        nn, kk, lo = n_for_wilson_lower(0.90, target)
        print(f"For a 90% observed win rate to have Wilson lower bound "
              f">={target*100:.0f}%: n={nn} ({kk}/{nn} wins, "
              f"lower bound {lo*100:.1f}%)")
    n_pm5 = math.ceil(Z * Z * 0.9 * 0.1 / 0.05 ** 2)
    print(f"Normal-approx n for +/-5pp half-width at p=0.90: {n_pm5}")

    # Actionable-only subset (for reference; expected tiny)
    act = [r for r in rows if r["actionable"]]
    if act:
        aw = sum(1 for r in act if r["outcome"]["win_gross"])
        print(f"Actionable-only: {aw}/{len(act)} wins")
    out = {"n": n, "overall_wins": wins,
           "overall_win_rate": wins / n,
           "overall_win_ci": [o_lo, o_hi],
           "spearman_rho": rho, "spearman_p": p,
           "monotone_rising": mono,
           "direct_answer": answer,
           "buckets": table}
    with open(os.path.join(HERE, "confidence_analysis.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("Wrote confidence_analysis.json")


if __name__ == "__main__":
    main()
