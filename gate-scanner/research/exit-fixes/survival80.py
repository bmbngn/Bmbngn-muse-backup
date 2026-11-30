#!/usr/bin/env python3
"""80%-survival stop distances, test-4 method (worker_stops.py).

Momentum entry: LONG when close[i] > max(high[i-20:i]); SHORT when
close[i] < min(low[i-20:i]). Entry price = close[i]. Adverse excursion
= worst low (LONG) / worst high (SHORT) over next 24 1h candles, in %.
Report the distance at which 80% of entries survive (sorted
excursion at index int(0.80*n)), plus survival at 1/1.5/2/2.5% and
the median excursion. Runs BTC/ETH/BNB first as a reproduction check
(published: 2.78 / 4.25 / 3.08), then PEPE/SOL/LINK.

Vectorised with float32; one coin at a time; peak RAM ~50 MB.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from load_data import load_coin_np

OUT = os.path.join(HERE, "survival80.json")


def adverse_excursions(t, o, h, l, c):
    n = len(c)
    # momentum entries, vectorised
    hi20 = np.full(n, np.nan, dtype=np.float32)
    lo20 = np.full(n, np.nan, dtype=np.float32)
    # rolling max/min of prior 20 highs/lows (excluding i)
    from numpy.lib.stride_tricks import sliding_window_view
    hw = sliding_window_view(h, 20)  # hw[k] = h[k..k+19]
    lw = sliding_window_view(l, 20)
    # entry at i uses window ending at i-1: hw[i-20] covers h[i-20..i-1]
    hi20[20:n] = hw[:-1].max(axis=1) if False else hw[: n - 20].max(axis=1)
    lo20[20:n] = lw[: n - 20].min(axis=1)
    is_long = c > hi20
    is_short = c < lo20
    idx = np.where((is_long | is_short) & (np.arange(n) >= 72) &
                   (np.arange(n) <= n - 25))[0]
    d = np.where(is_long[idx], 1, -1).astype(np.int8)
    entry = c[idx]
    # worst adverse over next 24 candles, vectorised
    lw24 = sliding_window_view(l, 24)  # lw24[k] = l[k..k+23]
    hw24 = sliding_window_view(h, 24)
    # window i+1..i+24 starts at k = i+1
    worst_low = lw24[idx + 1].min(axis=1)
    worst_high = hw24[idx + 1].max(axis=1)
    exc = np.where(d == 1, (entry - worst_low) / entry * 100,
                   (worst_high - entry) / entry * 100).astype(np.float32)
    return idx, d, exc


def main():
    results = {}
    for coin in ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]:
        t, o, h, l, c = load_coin_np(coin)
        idx, d, exc = adverse_excursions(t, o, h, l, c)
        sx = np.sort(exc)
        n = len(exc)
        d80 = float(sx[int(0.80 * n)])
        d90 = float(sx[int(0.90 * n)])
        rec = {
            "coin": coin, "n_entries": int(n),
            "n_long": int((d == 1).sum()), "n_short": int((d == -1).sum()),
            "median_excursion_pct": round(float(np.median(exc)), 2),
            "dist_80pct_survival": round(d80, 2),
            "dist_90pct_survival": round(d90, 2),
            "survival_at_1.0": round(float((exc <= 1.0).mean() * 100), 1),
            "survival_at_1.5": round(float((exc <= 1.5).mean() * 100), 1),
            "survival_at_2.0": round(float((exc <= 2.0).mean() * 100), 1),
            "survival_at_2.5": round(float((exc <= 2.5).mean() * 100), 1),
            "bars": int(len(c)),
        }
        results[coin] = rec
        print(f"{coin}: n={n} (L {rec['n_long']}/S {rec['n_short']}) "
              f"median exc {rec['median_excursion_pct']:.2f}%  "
              f"80% dist {d80:.2f}%  90% {d90:.2f}%  "
              f"surv 1/1.5/2/2.5% = {rec['survival_at_1.0']}/"
              f"{rec['survival_at_1.5']}/{rec['survival_at_2.0']}/"
              f"{rec['survival_at_2.5']}%", flush=True)
        del t, o, h, l, c, exc, sx
    with open(OUT, "w") as fh:
        json.dump(results, fh, indent=1)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
