#!/usr/bin/env python3
"""LEAD 4 — mom24 reversal validation (Track B).

FIXED DEFINITIONS (written before running):
- mom24 (worker-C test-11 definition): at each 1h bar t,
  mom24 = C[t]/C[t-24] - 1 (1h closes). Target = next-24h return
  C[t+24]/C[t] - 1 (sign) and the fade race (below).
- Decile cutoffs: PER COIN, trained on 2024 data only
  (2024-09-01 .. 2024-12-31, after 24h warm-up). Decile edges = the
  10/20/.../90th percentiles of that coin's 2024 mom24 values. Test =
  2025-01-01 .. 2026-11-25. No test data enters the cutoffs.
- Groups: MAJORS = BTC/ETH/BNB (discovery coins), ALTS = PEPE/SOL/LINK
  (fresh coins). Report per group and pooled, per coin.
- Outcomes for D10 (top decile, strongest 24h momentum — the lead):
  (a) % up next 24h vs base %up (all test bars); the lead predicts D10
      %up < base (reversal = next-24h DOWN more often).
  (b) fade race: SHORT D10 bars; win = -1.5% before +1% over the next
      24 x 1h bars (H/L of the 1h bars), same-bar tie -> nearer level to
      the bar's open first; timeout (neither within 24 bars) counts as a
      loss. Base = SHORT race win rate over ALL test bars on the 1h grid.
  Secondary symmetry check: D1 (bottom decile) LONG race vs long-race base.
- Also report: D10 mean next-24h return, D10 n, distinct days in D10
  (effective n — hourly rows overlap), and the full decile %up profile
  for the pooled test (to check the D9/D10 cliff reproduces).
- Split-sample inside test: 2025 vs 2026, to check stability.
- Harness rules: chronological split (2024 train / 2025-26 test), n>=100,
  base rates shown, fees 0.15% round-trip applied to the race EV
  (win +1.5R, loss -1R, timeout 0R, R=1%).
"""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, wilson, z_two_prop, FEE_RT

OUT = os.path.expanduser("~/workspace/gate-scanner/research/small-leads")
MAJORS = ["btc", "eth", "bnb"]
ALTS = ["pepe", "sol", "link"]
TRAIN_END = pd.Timestamp("2025-01-01", tz="UTC")
TEST_END = pd.Timestamp("2026-11-26", tz="UTC")


def race_1h(O, H, L, C):
    """1h-grid version of the combo race: +1.5% before -1% (long) and
    -1.5% before +1% (short) over the next 24 bars."""
    n = len(C)
    INF = 10 ** 9
    tpL = C * 1.015; slL = C * 0.99
    tpS = C * 0.985; slS = C * 1.01
    idx_tpL = np.full(n, INF); idx_slL = np.full(n, INF)
    idx_tpS = np.full(n, INF); idx_slS = np.full(n, INF)
    for k in range(1, 25):
        m = n - k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= tpL[:m]
        idx_tpL[hit & (idx_tpL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= slL[:m]
        idx_slL[hit & (idx_slL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= tpS[:m]
        idx_tpS[hit & (idx_tpS == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= slS[:m]
        idx_slS[hit & (idx_slS == INF)] = k
    jL = np.arange(n) + np.where(idx_tpL == INF, 0, idx_tpL)
    jL = np.clip(jL, 0, n - 1)
    tieL = (idx_tpL != INF) & (idx_tpL == idx_slL)
    tp_firstL = np.abs(O[jL] - tpL) < np.abs(O[jL] - slL)
    jS = np.arange(n) + np.where(idx_tpS == INF, 0, idx_tpS)
    jS = np.clip(jS, 0, n - 1)
    tieS = (idx_tpS != INF) & (idx_tpS == idx_slS)
    tp_firstS = np.abs(O[jS] - tpS) < np.abs(O[jS] - slS)
    winL = (idx_tpL < idx_slL) | (tieL & tp_firstL)
    winS = (idx_tpS < idx_slS) | (tieS & tp_firstS)
    toL = (idx_tpL == INF) & (idx_slL == INF)
    toS = (idx_tpS == INF) & (idx_slS == INF)
    return winL, winS, toL, toS


def per_coin(coin):
    T, O, H, L, C, V = load(coin, "1h")
    t = pd.to_datetime(T, unit="s", utc=True)
    n = len(C)
    mom24 = np.full(n, np.nan)
    mom24[24:] = C[24:] / C[:-24] - 1
    ret24 = np.full(n, np.nan)
    ret24[:n - 24] = C[24:] / C[:n - 24] - 1
    winL, winS, toL, toS = race_1h(O, H, L, C)
    valid = np.isfinite(mom24) & np.isfinite(ret24) & (np.arange(n) < n - 24)
    tr = valid & (t < TRAIN_END)
    te = valid & (t >= TRAIN_END) & (t < TEST_END)
    edges = np.quantile(mom24[tr], np.arange(0.1, 1.0, 0.1))
    dec = np.digitize(mom24, edges)  # 0..9
    out = {"coin": coin, "n_train": int(tr.sum()), "n_test": int(te.sum()),
           "edges": [float(e) for e in edges]}
    # base rates on test bars
    up = ret24 > 0
    out["base_up"] = float(up[te].mean())
    out["base_long_race"] = float(winL[te].mean())
    out["base_short_race"] = float(winS[te].mean())
    out["base_n"] = int(te.sum())
    # decile profile (pooled decile %up + D10/D1 race)
    prof = []
    for d in range(10):
        m = te & (dec == d)
        prof.append({"decile": d + 1, "n": int(m.sum()),
                     "pct_up": float(up[m].mean()) if m.sum() else float("nan"),
                     "mean_ret24_pp": float(np.mean(ret24[m]) * 100) if m.sum() else float("nan"),
                     "days": int(pd.Series(t[m]).dt.date.nunique()) if m.sum() else 0})
    out["profile"] = prof
    for d, name, win, to in ((9, "D10_short", winS, toS), (0, "D1_long", winL, toL)):
        m = te & (dec == d)
        k = int(win[m].sum())
        nn = int(m.sum())
        # EV in R: win +1.5R, loss -1R, timeout 0R, fee 0.15R
        ev = (1.5 * k - 1.0 * (nn - k - int(to[m].sum()))) / nn - FEE_RT / 0.01 if nn else float("nan")
        out[name] = {"n": nn, "race": k / nn if nn else float("nan"),
                     "race_ci": list(wilson(k, nn)),
                     "timeouts": int(to[m].sum()),
                     "ev_R_net": float(ev),
                     "days": int(pd.Series(t[m]).dt.date.nunique()) if nn else 0}
    # D10 split-sample inside test: 2025 vs 2026
    for lbl, sm in (("2025", te & (t < pd.Timestamp("2026-01-01", tz="UTC"))),
                    ("2026", te & (t >= pd.Timestamp("2026-01-01", tz="UTC")))):
        m = sm & (dec == 9)
        k = int(winS[m].sum())
        nn = int(m.sum())
        out[f"D10_short_{lbl}"] = {"n": nn, "race": k / nn if nn else float("nan"),
                                   "pct_up": float(up[m].mean()) if nn else float("nan")}
    return out


res = {}
for c in MAJORS + ALTS:
    res[c] = per_coin(c)
    d = res[c]
    print(f"{c}: n_test={d['n_test']} base_up={d['base_up']:.3f} "
          f"base_short_race={d['base_short_race']:.3f} "
          f"D10 %up={d['profile'][9]['pct_up']:.3f} (n={d['profile'][9]['n']}) "
          f"D10 short race={d['D10_short']['race']:.3f} "
          f"EV={d['D10_short']['ev_R_net']:+.3f}R", flush=True)


def pool(coins, label):
    # pooled across coins: recompute from per-coin profiles is insufficient
    # for race (need joint n); approximate by summing counts stored.
    tot = {"label": label}
    for key in ("D10_short", "D1_long"):
        nn = sum(res[c][key]["n"] for c in coins)
        wins = sum(round(res[c][key]["race"] * res[c][key]["n"]) for c in coins)
        tot[key] = {"n": nn, "race": wins / nn,
                    "race_ci": list(wilson(wins, nn)),
                    "ev_R_net": float(np.mean([res[c][key]["ev_R_net"]
                                               for c in coins]))}
    # pooled %up in D10 and base
    nn = sum(res[c]["profile"][9]["n"] for c in coins)
    ups = sum(round(res[c]["profile"][9]["pct_up"] * res[c]["profile"][9]["n"])
              for c in coins)
    tot["D10_pct_up"] = ups / nn
    tot["D10_n"] = nn
    bn = sum(res[c]["base_n"] for c in coins)
    bups = sum(round(res[c]["base_up"] * res[c]["base_n"]) for c in coins)
    tot["base_up"] = bups / bn
    tot["base_n"] = bn
    z, p = z_two_prop(ups, nn, bups, bn)
    tot["D10_up_vs_base_z"] = z
    tot["D10_up_vs_base_p"] = p
    # pooled D10 race vs pooled short-race base
    bwins = sum(round(res[c]["base_short_race"] * res[c]["base_n"]) for c in coins)
    d10_wins = sum(round(res[c]["D10_short"]["race"] * res[c]["D10_short"]["n"])
                   for c in coins)
    d10_n = sum(res[c]["D10_short"]["n"] for c in coins)
    z2, p2 = z_two_prop(d10_wins, d10_n, bwins, bn)
    tot["D10_race_vs_base_z"] = z2
    tot["D10_race_vs_base_p"] = p2
    print(f"POOLED {label}: D10 %up={tot['D10_pct_up']:.3f} vs base "
          f"{tot['base_up']:.3f} (z={z:.2f} p={p:.3f}) | D10 short race="
          f"{tot['D10_short']['race']:.3f} vs base "
          f"{bwins/bn:.3f} (z={z2:.2f} p={p2:.3f})", flush=True)
    return tot


res["pooled_majors"] = pool(MAJORS, "majors BTC/ETH/BNB")
res["pooled_alts"] = pool(ALTS, "alts PEPE/SOL/LINK")
res["pooled_all"] = pool(MAJORS + ALTS, "all six")
json.dump(res, open(f"{OUT}/lead4_mom24_summary.json", "w"), indent=1)
