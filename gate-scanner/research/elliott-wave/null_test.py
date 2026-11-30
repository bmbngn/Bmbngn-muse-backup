#!/usr/bin/env python3
"""Elliott Wave — null controls (pre-declared in the report plan, not tuning).

C1. Shuffled-bar null: shuffle whole bars (preserves each bar's OHLC shape and
    the volatility distribution, destroys all temporal structure), rerun the
    IDENTICAL detector + T2/T4. Any rate the shuffled data also shows is a
    detector/selection artifact, not Elliott structure. 5 seeds.
C2. Swing-extreme control (real data): correction-direction rate after EVERY
    fractal swing high/low, not just impulse-ending ones. If swing extremes
    alone match the impulse rate, the wave COUNT adds nothing.
C3. Non-impulse-window control (real data): 6-swing windows that FAIL a
    structural rule (wave-3-shortest or wave-4-overlap) — same shape, no
    valid wave count. Same correction-direction test.
C4. Directional mean return after impulses (return in the predicted correction
    direction, not the raw signed return).
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elliott_wave import load, swings, find_impulses, correction_test, COINS, TFS, FWD, OUT

def shuffle_bars(df, seed):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(df))
    return df.iloc[idx].reset_index(drop=True)

def t2_stats(recs):
    if not recs:
        return float("nan"), float("nan")
    w3 = np.array([im["w3share"] for _, im, _ in recs])
    longest = float(np.mean([im["w3longest"] for _, im, _ in recs]))
    return float(w3.mean()), longest

def main():
    log = open(os.path.join(OUT, "null.log"), "w")
    def say(s):
        print(s); log.write(s + "\n"); log.flush()

    # ---- C1: shuffled-bar null ----
    for tf in TFS:
        for seed in range(5):
            recs = []
            for coin in COINS:
                df = load(coin, tf)
                dfs = shuffle_bars(df, seed * 100 + hash(coin) % 97)
                sw = swings(dfs["h"].to_numpy(), dfs["l"].to_numpy())
                imps = find_impulses(sw)
                for im in imps:
                    recs.append((coin, im, dfs))
            m, lg = t2_stats(recs)
            acc, base, n, mr, bm = correction_test(recs, tf)
            say(f"C1 {tf} seed={seed}: shuffled impulses n={len(recs)} "
                f"w3_share={m:.3f} w3_longest={lg:.3f} T4acc={acc:.3f} base={base:.3f} n4={n}")
            # free memory
            del recs

    # ---- C2/C3/C4 on real data ----
    for tf in TFS:
        fwd = FWD[tf]
        all_recs = []
        ext_correct = ext_n = 0
        nonimp_correct = nonimp_n = 0
        dir_rets = []
        for coin in COINS:
            df = load(coin, tf)
            cl = df["c"].to_numpy()
            n = len(df)
            sw = swings(df["h"].to_numpy(), df["l"].to_numpy())
            imps = find_impulses(sw)
            for im in imps:
                all_recs.append((coin, im, df))
                comp = im["comp"]
                if comp + fwd < n:
                    ret = cl[comp + fwd] / cl[comp] - 1
                    dir_rets.append(-ret if im["dir"] == 1 else ret)
            # C2: every swing extreme (use the swing bar +2 confirmation, same as impulses)
            for (b, typ, price) in sw:
                comp = b + 2
                if comp + fwd >= n:
                    continue
                ret = cl[comp + fwd] / cl[comp] - 1
                # swing high -> expect down; swing low -> expect up
                if (typ == 1 and ret < 0) or (typ == -1 and ret > 0):
                    ext_correct += 1
                ext_n += 1
            # C3: 6-swing windows failing a structural rule
            for j in range(len(sw) - 5):
                w = sw[j:j + 6]
                types = [s[1] for s in w]
                if types == [-1, 1, -1, 1, -1, 1]:
                    d = 1
                elif types == [1, -1, 1, -1, 1, -1]:
                    d = -1
                else:
                    continue
                p = [s[2] for s in w]
                if d == 1:
                    L0, H1, L2, H3, L4, H5 = p
                    ok_shape = H3 > H1 and H5 > H3 and L2 > L0 and L4 > L2
                    len1, len3, len5 = H1 - L0, H3 - L2, H5 - L4
                    fails = (not ok_shape) or len3 < min(len1, len5) or not (L4 > H1)
                else:
                    H0, L1, H2, L3, H4, L5 = p
                    ok_shape = L3 < L1 and L5 < L3 and H2 < H0 and H4 < H2
                    len1, len3, len5 = H0 - L1, H2 - L3, H4 - L5
                    fails = (not ok_shape) or len3 < min(len1, len5) or not (H4 < L1)
                if not fails:
                    continue  # this one IS an impulse
                comp = w[-1][0] + 2
                if comp + fwd >= n:
                    continue
                ret = cl[comp + fwd] / cl[comp] - 1
                if (d == 1 and ret < 0) or (d == -1 and ret > 0):
                    nonimp_correct += 1
                nonimp_n += 1
        acc, base, n4, mr, bm = correction_test(all_recs, tf)
        say(f"C2 {tf}: swing-extreme control n={ext_n} correction_rate={ext_correct/max(ext_n,1):.3f} "
            f"(vs impulse T4 acc={acc:.3f} n={n4})")
        say(f"C3 {tf}: non-impulse-window control n={nonimp_n} correction_rate={nonimp_correct/max(nonimp_n,1):.3f}")
        say(f"C4 {tf}: mean 24h return IN predicted correction direction = "
            f"{np.mean(dir_rets)*100:.3f}% (n={len(dir_rets)}, median={np.median(dir_rets)*100:.3f}%)")
    say("DONE")
    log.close()

if __name__ == "__main__":
    main()
