"""TEST 1 — Kitron & Wengrowicz (2026), 15-min mean reversion replication.

Paper claim (arXiv:2608.21888): 90% of 183 Binance pairs reverse out-of-sample;
class-mean AUC gap +0.031 as designed, +0.011 (95% CI [+0.008, +0.014]) under
most conservative accounting; gross edge peaks near 1.3 bp/trade vs 5 bp
round-trip cost — real, detectable, not tradable. Signal lives in signs, not
magnitudes; reversal concentrates after aggressive taker flow (not testable
here — taker-buy volume IS in our klines, so we proxy flow intensity with
|prev return| magnitude and, separately, taker-buy imbalance where available).

Fixed definitions (set before running):
- r_t = log return of bar t, in percent (bp = r * 100).
- Predictor: sign(r_t). Target: sign(r_{t+1}).
- Reversal rate = P(sign(r_{t+1}) != sign(r_t)) among bars where both nonzero.
- Strategy return per trade = -sign(r_t) * r_{t+1} (fade the previous bar),
  entered at close of bar t, exited at close of bar t+1. Gross bp/trade =
  mean * 100. No position sizing, no filter — the paper's headline test.
- Costs: (a) paper's 5 bp round-trip; (b) scanner conservative 0.15% = 15 bp;
  (c) realistic Binance spot taker 0.10%/side = 20 bp round-trip. Spread
  excluded (would only worsen net).
- Horizons: 15m (paper) and 1h (our scanner's horizon; paper says effect
  decays within hours).
- Splits: full sample + first half vs second half (frozen-holdout style: the
  rule has NO fitted parameters, so splits are a stability check, not a
  leakage guard). Permutation null: shuffle target signs 500x, AUC gap.
- AUC: predictor score = -sign(r_t) (fade) vs y = 1[r_{t+1} > 0]; AUC gap =
  AUC - 0.5. Mann-Whitney, no sklearn.
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from common import (COINS, load_closes, log_returns, binom_ci,
                    auc_mannwhitney)

OUT = os.path.dirname(__file__)
rng = np.random.default_rng(20261127)


def reversal_stats(r):
    """r: Series of log returns in percent. Returns dict of stats."""
    r = r.dropna().to_numpy(dtype=float)
    prev, nxt = r[:-1], r[1:]
    m = (prev != 0) & (nxt != 0)
    prev, nxt = prev[m], nxt[m]
    n = len(prev)
    rev = (np.sign(prev) != np.sign(nxt))
    rev_rate = rev.mean()
    lo, hi = binom_ci(int(rev.sum()), n)
    # strategy return per trade in bp: fade prev sign, hold one bar
    strat_bp = (-np.sign(prev) * nxt) * 100.0
    # lag-1 autocorrelation (magnitudes, for context)
    ac1 = np.corrcoef(prev, nxt)[0, 1] if n > 2 else np.nan
    # AUC: score = -sign(prev) predicts y = nxt>0
    score = -np.sign(prev)
    y = (nxt > 0).astype(int)
    auc = auc_mannwhitney(score, y)
    # permutation null for AUC gap (shuffle y)
    perms = []
    for _ in range(500):
        perms.append(auc_mannwhitney(score, rng.permutation(y)))
    perms = np.array(perms)
    # mean strategy return CI (t)
    se = strat_bp.std(ddof=1) / np.sqrt(n)
    return {
        "n": n,
        "reversal_rate": float(rev_rate),
        "reversal_ci95": [float(lo), float(hi)],
        "reversal_z_vs_50": float((rev_rate - 0.5) / np.sqrt(0.25 / n)),
        "lag1_autocorr": float(ac1),
        "auc": float(auc),
        "auc_gap": float(auc - 0.5),
        "auc_perm_mean": float(perms.mean()),
        "auc_perm_p95": float(np.percentile(perms, 95)),
        "auc_perm_p99": float(np.percentile(perms, 99)),
        "gross_bp_per_trade": float(strat_bp.mean()),
        "gross_bp_se": float(se),
        "gross_bp_ci95": [float(strat_bp.mean() - 1.96 * se),
                          float(strat_bp.mean() + 1.96 * se)],
        "gross_bp_t": float(strat_bp.mean() / se),
        "win_rate_fade": float((strat_bp > 0).mean()),
        "net_bp_5bp_cost": float(strat_bp.mean() - 5.0),
        "net_bp_15bp_cost": float(strat_bp.mean() - 15.0),
        "net_bp_20bp_cost": float(strat_bp.mean() - 20.0),
    }


def magnitude_conditioning(r):
    """Does the fade edge grow with |prev return|? Quintiles of |r_t|."""
    r = r.dropna().to_numpy(dtype=float)
    prev, nxt = r[:-1], r[1:]
    m = (prev != 0) & (nxt != 0)
    prev, nxt = prev[m], nxt[m]
    strat_bp = (-np.sign(prev) * nxt) * 100.0
    qs = np.quantile(np.abs(prev), [0, .2, .4, .6, .8, 1.0])
    out = []
    for i in range(5):
        sel = (np.abs(prev) >= qs[i]) & (np.abs(prev) <= qs[i + 1] if i == 4
                                         else np.abs(prev) < qs[i + 1])
        if sel.sum() < 50:
            continue
        out.append({
            "quintile": i + 1,
            "abs_prev_pct_range": [float(qs[i]), float(qs[i + 1])],
            "n": int(sel.sum()),
            "reversal_rate": float((np.sign(prev[sel]) != np.sign(nxt[sel])).mean()),
            "gross_bp_per_trade": float(strat_bp[sel].mean()),
        })
    return out


def run(interval):
    results = {}
    pooled_prev, pooled_nxt = [], []
    for coin in COINS:
        closes = load_closes(coin, interval)
        r = log_returns(closes)
        stats = reversal_stats(r)
        stats["bars"] = int(len(closes))
        stats["first_bar"] = str(closes.index[0])
        stats["last_bar"] = str(closes.index[-1])
        stats["magnitude_quintiles"] = magnitude_conditioning(r)
        # split halves (chronological)
        mid = len(r) // 2
        stats["first_half"] = reversal_stats(r.iloc[:mid])
        stats["second_half"] = reversal_stats(r.iloc[mid:])
        results[coin] = stats
        rv = r.dropna().to_numpy(dtype=float)
        pooled_prev.append(rv[:-1])
        pooled_nxt.append(rv[1:])
        print(f"{interval} {coin}: n={stats['n']:,} rev={stats['reversal_rate']:.4f} "
              f"auc_gap={stats['auc_gap']:+.4f} gross={stats['gross_bp_per_trade']:+.2f}bp "
              f"(t={stats['gross_bp_t']:+.2f}) net15={stats['net_bp_15bp_cost']:+.2f}bp", flush=True)
        del closes, r
    prev = np.concatenate(pooled_prev)
    nxt = np.concatenate(pooled_nxt)
    # pooled computed directly below (no fake-series shortcut)
    m = (prev != 0) & (nxt != 0)
    prev, nxt = prev[m], nxt[m]
    n = len(prev)
    rev = (np.sign(prev) != np.sign(nxt))
    lo, hi = binom_ci(int(rev.sum()), n)
    strat_bp = (-np.sign(prev) * nxt) * 100.0
    se = strat_bp.std(ddof=1) / np.sqrt(n)
    score = -np.sign(prev)
    y = (nxt > 0).astype(int)
    auc = auc_mannwhitney(score, y)
    perms = np.array([auc_mannwhitney(score, rng.permutation(y)) for _ in range(500)])
    pooled = {
        "n": n,
        "reversal_rate": float(rev.mean()),
        "reversal_ci95": [float(lo), float(hi)],
        "reversal_z_vs_50": float((rev.mean() - 0.5) / np.sqrt(0.25 / n)),
        "lag1_autocorr": float(np.corrcoef(prev, nxt)[0, 1]),
        "auc": float(auc),
        "auc_gap": float(auc - 0.5),
        "auc_perm_mean": float(perms.mean()),
        "auc_perm_p95": float(np.percentile(perms, 95)),
        "auc_perm_p99": float(np.percentile(perms, 99)),
        "gross_bp_per_trade": float(strat_bp.mean()),
        "gross_bp_se": float(se),
        "gross_bp_ci95": [float(strat_bp.mean() - 1.96 * se),
                          float(strat_bp.mean() + 1.96 * se)],
        "gross_bp_t": float(strat_bp.mean() / se),
        "win_rate_fade": float((strat_bp > 0).mean()),
        "net_bp_5bp_cost": float(strat_bp.mean() - 5.0),
        "net_bp_15bp_cost": float(strat_bp.mean() - 15.0),
        "net_bp_20bp_cost": float(strat_bp.mean() - 20.0),
    }
    results["POOLED"] = pooled
    print(f"{interval} POOLED: n={n:,} rev={pooled['reversal_rate']:.4f} "
          f"auc_gap={pooled['auc_gap']:+.4f} gross={pooled['gross_bp_per_trade']:+.2f}bp "
          f"(t={pooled['gross_bp_t']:+.2f}) net5={pooled['net_bp_5bp_cost']:+.2f} "
          f"net15={pooled['net_bp_15bp_cost']:+.2f} net20={pooled['net_bp_20bp_cost']:+.2f}", flush=True)
    return results


if __name__ == "__main__":
    out = {}
    for interval in ["15", "1h"]:
        out[interval] = run(interval)
    with open(os.path.join(OUT, "kitron_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("saved kitron_results.json")
