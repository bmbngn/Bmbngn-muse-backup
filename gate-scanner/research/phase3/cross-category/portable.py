#!/usr/bin/env python3
"""Phase 3 Job 2(a) — portable logics per category (S4 channel fade + mom24).

MEASUREMENT ONLY. No scanner changes, no trading.

S4: exact Track B lead1 implementation (small-leads/lead1_fade.py):
  channel_test.detect() on 1h, fade at breakout-bar close opposite the
  breakout direction, stop = breakout extreme + 0.5x ATR14 (simple mean TR,
  common.atr14), TP1 = 1.0R full exit, else stop, else close at bar+24.
  Fee 0.15% round-trip on every trade. Full window Sep 2024-Nov 25 2026
  (events with <24 bars forward dropped). NOTE: the bake-off S4 used a
  Wilder (EWMA) ATR where lead1 uses the simple ATR14; lead1 is the Phase 1
  source, so simple ATR14 is used here and the difference is stated.
mom24: exact Track B lead4 implementation (small-leads/lead4_mom24.py):
  mom24 = C[t]/C[t-24]-1 on 1h; per-coin decile cutoffs from 2024 only
  (2024-09-01..2024-12-31); test 2025-01-01..2026-11-25; D10 (top decile)
  fade SHORT race -1.5% before +1% over 24x1h bars, D1 LONG race mirrored;
  %up next 24h vs base %up. Hourly grid (lead4), not the bake-off daily grid.
Both are per-coin computations aggregated by category afterwards.
"""
import json, math, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/small-leads"))
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/channel-test"))
from common import load, wilson, atr14, FEE_RT
import channel_test as ct

OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase3/cross-category")
os.makedirs(OUT, exist_ok=True)

GROUPS = {
    "AI": ["TAO", "RENDER", "FET"],
    "Gaming": ["AXS", "SAND", "IMX"],
    "L2": ["ARB", "OP", "STRK"],
    "RWA": ["PENDLE", "QNT", "POLYX"],
    "DePIN": ["FIL", "AR", "THETA"],
    "DeFi": ["UNI", "AAVE", "INJ"],
    "Originals": ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"],
}
CAT = {c: g for g, cs in GROUPS.items() for c in cs}
COINS = [c for cs in GROUPS.values() for c in cs]
END = pd.Timestamp("2026-11-25 23:59", tz="UTC")
TEST_START = pd.Timestamp("2025-01-01", tz="UTC")
TRAIN_END = pd.Timestamp("2025-01-01", tz="UTC")

def log(*a):
    print(*a, flush=True)

# ---------------------------------------------------------------- S4
def run_trade(O, H, L, C, ATR, i, fade_dir, tp_mult=1.0):
    atr = ATR[i]; entry = C[i]
    if fade_dir == 1:
        stop = L[i] - 0.5 * atr; r = (entry - stop) / entry
        tp = entry * (1 + tp_mult * r)
        for k in range(1, 25):
            j = i + k
            hs = L[j] <= stop; ht = H[j] >= tp
            if hs and ht:
                return ((stop / entry - 1 - FEE_RT, "stop") if abs(O[j] - stop) < abs(O[j] - tp)
                        else (tp / entry - 1 - FEE_RT, "tp"))
            if hs: return (stop / entry - 1 - FEE_RT, "stop")
            if ht: return (tp / entry - 1 - FEE_RT, "tp")
        return (C[i + 24] / entry - 1 - FEE_RT, "timeout")
    stop = H[i] + 0.5 * atr; r = (stop - entry) / entry
    tp = entry * (1 - tp_mult * r)
    for k in range(1, 25):
        j = i + k
        hs = H[j] >= stop; ht = L[j] <= tp
        if hs and ht:
            return ((1 - stop / entry - FEE_RT, "stop") if abs(O[j] - stop) < abs(O[j] - tp)
                    else (1 - tp / entry - FEE_RT, "tp"))
        if hs: return (1 - stop / entry - FEE_RT, "stop")
        if ht: return (1 - tp / entry - FEE_RT, "tp")
    return (1 - C[i + 24] / entry - FEE_RT, "timeout")

def s4_coin(coin):
    T, O, H, L, C, V = load(coin.lower(), "1h")
    t = pd.to_datetime(T, unit="s", utc=True)
    keep = t <= END
    T, O, H, L, C = T[keep], O[keep], H[keep], L[keep], C[keep]
    t = t[keep]
    n = len(C)
    df = pd.DataFrame({"o": O, "h": H, "l": L, "c": C, "v": V[keep] if len(V) == len(keep) else V[:n]})
    _ch, _tch, bos = ct.detect(df, "1h")
    ATR = atr14(H, L, C)
    # fade-direction 24h-close base over all valid bars (full window)
    valid = np.arange(n) < n - 24
    p_up = float(np.mean(C[24:][valid[:n - 24]] > C[:n - 24][valid[:n - 24]]))
    p_dn = float(np.mean(C[24:][valid[:n - 24]] < C[:n - 24][valid[:n - 24]]))
    rows = []
    for bo in bos:
        i = int(bo["bar"])
        if i + 24 >= n:
            continue
        fade = -bo["dir"]
        ret, oc = run_trade(O, H, L, C, ATR, i, fade, 1.0)
        dir_ok = bool((C[i + 24] < C[i]) if fade == -1 else (C[i + 24] > C[i]))
        base = p_dn if fade == -1 else p_up
        rows.append({"coin": coin, "bar": i, "t": str(t[i]), "brk_dir": int(bo["dir"]),
                     "fade": int(fade), "dir_ok": dir_ok, "dir_base": base,
                     "outcome": oc, "net_ret": float(ret)})
    return {"coin": coin, "n_bars": int(n), "n_breakouts": len(bos),
            "n_traded": len(rows), "p_up24": p_up, "p_dn24": p_dn, "events": rows}

def summarise_s4(rows, label):
    rows = [r for r in rows]
    n = len(rows)
    if n == 0:
        return {"label": label, "n": 0}
    k_dir = sum(r["dir_ok"] for r in rows)
    wins = sum(1 for r in rows if r["outcome"] == "tp")
    stops = sum(1 for r in rows if r["outcome"] == "stop")
    tos = sum(1 for r in rows if r["outcome"] == "timeout")
    rets = [r["net_ret"] for r in rows]
    return {"label": label, "n": n,
            "dir_ok_rate": k_dir / n, "dir_ok_ci": list(wilson(k_dir, n)),
            "dir_base_pooled": float(np.mean([r["dir_base"] for r in rows])),
            "tp1_hit": wins / n, "tp1_hit_ci": list(wilson(wins, n)),
            "stops": stops, "timeouts": tos,
            "ev_net_pp": float(np.mean(rets) * 100),
            "median_net_pp": float(np.median(rets) * 100)}

# ---------------------------------------------------------------- mom24
def race_1h(O, H, L, C):
    n = len(C); INF = 10 ** 9
    tpL = C * 1.015; slL = C * 0.99; tpS = C * 0.985; slS = C * 1.01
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
    jL = np.clip(np.arange(n) + np.where(idx_tpL == INF, 0, idx_tpL), 0, n - 1)
    tieL = (idx_tpL != INF) & (idx_tpL == idx_slL)
    tp_firstL = np.abs(O[jL] - tpL) < np.abs(O[jL] - slL)
    jS = np.clip(np.arange(n) + np.where(idx_tpS == INF, 0, idx_tpS), 0, n - 1)
    tieS = (idx_tpS != INF) & (idx_tpS == idx_slS)
    tp_firstS = np.abs(O[jS] - tpS) < np.abs(O[jS] - slS)
    winL = (idx_tpL < idx_slL) | (tieL & tp_firstL)
    winS = (idx_tpS < idx_slS) | (tieS & tp_firstS)
    toL = (idx_tpL == INF) & (idx_slL == INF)
    toS = (idx_tpS == INF) & (idx_slS == INF)
    return winL, winS, toL, toS

def mom24_coin(coin):
    T, O, H, L, C, V = load(coin.lower(), "1h")
    t = pd.to_datetime(T, unit="s", utc=True)
    keep = t <= END
    T, O, H, L, C = T[keep], O[keep], H[keep], L[keep], C[keep]
    t = t[keep]; n = len(C)
    mom24 = np.full(n, np.nan); mom24[24:] = C[24:] / C[:-24] - 1
    ret24 = np.full(n, np.nan); ret24[:n - 24] = C[24:] / C[:n - 24] - 1
    winL, winS, toL, toS = race_1h(O, H, L, C)
    valid = np.isfinite(mom24) & np.isfinite(ret24) & (np.arange(n) < n - 24)
    tr = valid & (t < TRAIN_END)
    te = valid & (t >= TEST_START)
    edges = np.quantile(mom24[tr], np.arange(0.1, 1.0, 0.1))
    dec = np.digitize(mom24, edges)
    up = ret24 > 0
    out = {"coin": coin, "n_train": int(tr.sum()), "n_test": int(te.sum()),
           "base_up": float(up[te].mean()),
           "base_long_race": float(winL[te].mean()),
           "base_short_race": float(winS[te].mean())}
    prof = []
    for d in range(10):
        m = te & (dec == d)
        prof.append({"decile": d + 1, "n": int(m.sum()),
                     "pct_up": float(up[m].mean()) if m.sum() else float("nan"),
                     "mean_ret24_pp": float(np.mean(ret24[m]) * 100) if m.sum() else float("nan"),
                     "days": int(pd.Series(t[m]).dt.date.nunique()) if m.sum() else 0})
    out["profile"] = prof
    for d, name, win, to in ((9, "D10_short", winS, toS), (0, "D1_long", winL, toL)):
        m = te & (dec == d); k = int(win[m].sum()); nn = int(m.sum())
        ev = (1.5 * k - 1.0 * (nn - k - int(to[m].sum()))) / nn - FEE_RT / 0.01 if nn else float("nan")
        out[name] = {"n": nn, "race": k / nn if nn else float("nan"),
                     "race_ci": list(wilson(k, nn)), "timeouts": int(to[m].sum()),
                     "ev_R_net": float(ev),
                     "days": int(pd.Series(t[m]).dt.date.nunique()) if nn else 0}
    return out

def main():
    s4, m24 = {}, {}
    for coin in COINS:
        s4[coin] = s4_coin(coin)
        log(f"S4 {coin}: breakouts={s4[coin]['n_breakouts']} traded={s4[coin]['n_traded']}")
        m24[coin] = mom24_coin(coin)
        log(f"mom24 {coin}: test_n={m24[coin]['n_test']} D10_n={m24[coin]['D10_short']['n']} "
            f"D10_race={m24[coin]['D10_short']['race']:.3f} base_short={m24[coin]['base_short_race']:.3f}")
    # aggregate by category
    by_cat = {}
    for g, coins in GROUPS.items():
        rows = [r for c in coins for r in s4[c]["events"]]
        s = summarise_s4(rows, g)
        # mom24 pooled per category (recompute pooled rates from per-coin profiles)
        d10_n = sum(m24[c]["D10_short"]["n"] for c in coins)
        d10_k = sum(round(m24[c]["D10_short"]["race"] * m24[c]["D10_short"]["n"]) for c in coins)
        d1_n = sum(m24[c]["D1_long"]["n"] for c in coins)
        d1_k = sum(round(m24[c]["D1_long"]["race"] * m24[c]["D1_long"]["n"]) for c in coins)
        prof10 = [m24[c]["profile"][9] for c in coins]
        prof1 = [m24[c]["profile"][0] for c in coins]
        n10 = sum(p["n"] for p in prof10)
        n1 = sum(p["n"] for p in prof1)
        up10 = sum(p["pct_up"] * p["n"] for p in prof10) / n10 if n10 else float("nan")
        up1 = sum(p["pct_up"] * p["n"] for p in prof1) / n1 if n1 else float("nan")
        nte = sum(m24[c]["n_test"] for c in coins)
        base_up = sum(m24[c]["base_up"] * m24[c]["n_test"] for c in coins) / nte
        base_sr = sum(m24[c]["base_short_race"] * m24[c]["n_test"] for c in coins) / nte
        base_lr = sum(m24[c]["base_long_race"] * m24[c]["n_test"] for c in coins) / nte
        by_cat[g] = {
            "s4": s,
            "mom24": {
                "D10_n": d10_n, "D10_pct_up": up10, "base_up": base_up,
                "D10_short_race": d10_k / d10_n if d10_n else float("nan"),
                "D10_short_race_ci": list(wilson(d10_k, d10_n)) if d10_n else [float("nan")] * 2,
                "base_short_race": base_sr,
                "D1_n": d1_n, "D1_pct_up": up1,
                "D1_long_race": d1_k / d1_n if d1_n else float("nan"),
                "D1_long_race_ci": list(wilson(d1_k, d1_n)) if d1_n else [float("nan")] * 2,
                "base_long_race": base_lr,
                "test_n": nte,
            },
        }
        log(f"== {g}: S4 n={s.get('n')} dir_ok={s.get('dir_ok_rate')} base={s.get('dir_base_pooled')} "
            f"tp1={s.get('tp1_hit')} ev_pp={s.get('ev_net_pp')} | "
            f"mom24 D10 %up={up10:.3f} vs base {base_up:.3f}, D10 short race={d10_k / d10_n if d10_n else float('nan'):.3f} "
            f"vs base {base_sr:.3f}")
    pooled_rows = [r for c in COINS for r in s4[c]["events"]]
    pooled = summarise_s4(pooled_rows, "POOLED-24")
    log(f"== POOLED S4: {pooled}")
    res = {"groups": GROUPS, "s4_per_coin": s4, "mom24_per_coin": m24,
           "by_category": by_cat, "s4_pooled": pooled,
           "notes": ["S4 lead1 exact (simple ATR14); bake-off used Wilder ATR.",
                     "mom24 lead4 exact, hourly grid, 2024 cutoffs, test 2025-01-01..2026-11-25.",
                     "S4 window full Sep 2024..Nov 25 2026; events with <24 bars forward dropped."]}
    json.dump(res, open(os.path.join(OUT, "portable_results.json"), "w"), indent=1, default=str)
    log("saved portable_results.json")

if __name__ == "__main__":
    main()
