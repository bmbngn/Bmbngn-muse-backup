#!/usr/bin/env python3
"""GBM null: simulate a driftless random walk with each coin's own hourly
volatility and real intraday bar shapes, rerun the IDENTICAL detector + T2/T4.
If a pure random walk also yields w3-longest ~68% and T4 acc ~58%, those
numbers are detector/trend artifacts, not Elliott structure. 5 seeds."""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elliott_wave import load, swings, find_impulses, correction_test, COINS, TFS, OUT

def gbm_bars(df, seed):
    rng = np.random.default_rng(seed)
    cl = df["c"].to_numpy()
    lr = np.diff(np.log(cl))
    sig = float(np.std(lr))
    n = len(df)
    # intraday shape: (high-max(o,c))/c and (min(o,c)-low)/c from real bars
    up = (df["h"].to_numpy() - np.maximum(df["o"].to_numpy(), cl)) / cl
    dn = (np.minimum(df["o"].to_numpy(), cl) - df["l"].to_numpy()) / cl
    up = np.clip(up, 0, None); dn = np.clip(dn, 0, None)
    sim_lr = rng.normal(0, sig, n)
    sim_c = cl[0] * np.exp(np.cumsum(sim_lr))
    sim_o = np.empty(n); sim_o[0] = cl[0]; sim_o[1:] = sim_c[:-1]
    iu = rng.integers(0, n, n); idn = rng.integers(0, n, n)
    sim_h = np.maximum(sim_o, sim_c) * (1 + up[iu])
    sim_l = np.minimum(sim_o, sim_c) * (1 - dn[idn])
    return pd.DataFrame({"t": df["t"], "o": sim_o, "h": sim_h, "l": sim_l, "c": sim_c})

def main():
    log = open(os.path.join(OUT, "gbm_null.log"), "w")
    def say(s):
        print(s); log.write(s + "\n"); log.flush()
    for tf in TFS:
        for seed in range(5):
            recs = []
            for coin in COINS:
                df = load(coin, tf)
                sim = gbm_bars(df, seed * 1000 + abs(hash(coin)) % 997)
                sw = swings(sim["h"].to_numpy(), sim["l"].to_numpy())
                for im in find_impulses(sw):
                    recs.append((coin, im, sim))
            if recs:
                w3 = float(np.mean([im["w3longest"] for _, im, _ in recs]))
                share = float(np.mean([im["w3share"] for _, im, _ in recs]))
                acc, base, n4, mr, bm = correction_test(recs, tf)
                say(f"GBM {tf} seed={seed}: n={len(recs)} w3_share={share:.3f} "
                    f"w3_longest={w3:.3f} T4acc={acc:.3f} base={base:.3f} n4={n4}")
            else:
                say(f"GBM {tf} seed={seed}: n=0")
    say("DONE")
    log.close()

if __name__ == "__main__":
    main()
