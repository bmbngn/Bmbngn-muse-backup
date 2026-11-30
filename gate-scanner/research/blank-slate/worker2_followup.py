#!/usr/bin/env python3
"""Follow-up: base rates incl. zeros, per-coin breakdown of the down-reversion
signals, z-scores / t-stats, median next returns. Same loader as worker2.py."""
import zipfile, glob, os, json
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-11-26", tz="UTC")
SPLIT = pd.Timestamp("2025-10-13", tz="UTC")
COLS = ["open_time","open","high","low","close","volume","close_time",
        "quote_volume","trades","taker_buy_base","taker_buy_quote","ignore"]

def load(coin, tf):
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    frames = []
    for zf in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if name.endswith(".csv"):
                    frames.append(pd.read_csv(z.open(name), header=None, names=COLS,
                                              usecols=["open_time","open","high","low","close","volume"]))
    df = pd.concat(frames, ignore_index=True)
    ot = pd.to_numeric(df["open_time"], errors="coerce")
    ot = np.where(ot > 1e14, ot // 1000, ot)
    df["open_time"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df.sort_values("open_time").drop_duplicates("open_time")
    return df[(df["open_time"] >= START) & (df["open_time"] < END)].reset_index(drop=True)

def prep(df):
    df = df.copy()
    df["ret"] = df["close"] / df["close"].shift(1) - 1.0
    df["ret1_next"] = df["ret"].shift(-1)
    df["ret4_next"] = df["close"].shift(-4) / df["close"] - 1.0
    df["ret4"] = df["close"] / df["close"].shift(4) - 1.0
    return df

def z_rate(hit, base, n):
    se = np.sqrt(base * (1 - base) / n)
    return (hit - base) / se

out = {}
for tf in ["15", "1h"]:
    dfs = {}
    for c in COINS:
        dfs[c] = prep(load(c, tf))
    pooled = pd.concat([d.assign(coin=c) for c, d in dfs.items()], ignore_index=True)
    n1 = pooled["ret1_next"].dropna()
    base = dict(p_up=float((n1 > 0).mean()), p_down=float((n1 < 0).mean()),
                p_zero=float((n1 == 0).mean()),
                p4_up=float((pooled["ret4_next"].dropna() > 0).mean()),
                p4_down=float((pooled["ret4_next"].dropna() < 0).mean()))
    out[tf] = {"base_full": base, "per_coin": {}}
    print(f"== {tf} base: P(next up)={base['p_up']:.4f} P(next down)={base['p_down']:.4f} "
          f"P(zero)={base['p_zero']:.4f} P(next4 up)={base['p4_up']:.4f} P(next4 down)={base['p4_down']:.4f}")
    # pooled key signals with z-scores and medians
    for label, mask, nxt_col, cond, base_p in [
        ("T1b_down_15m_rev1", pooled["ret4"] <= -0.05, "ret1_next", "up", base["p_up"]),
        ("T1b_down_rev4", pooled["ret4"] <= -0.05, "ret4_next", "up", base["p4_up"]),
        ("T1a_down_rev1", pooled["ret"] <= -0.02, "ret1_next", "up", base["p_up"]),
        ("T1a_up_rev1", pooled["ret"] >= 0.02, "ret1_next", "down", base["p_down"]),
        ("T1b_up_rev1", pooled["ret4"] >= 0.05, "ret1_next", "down", base["p_down"]),
    ]:
        m = mask.fillna(False) & pooled[nxt_col].notna()
        v = pooled.loc[m, nxt_col]
        hit = float(((v > 0) if cond == "up" else (v < 0)).mean())
        print(f"  {label}: n={int(m.sum())} hit={hit:.4f} base={base_p:.4f} "
              f"z={z_rate(hit, base_p, int(m.sum())):.1f} mean={v.mean()*100:+.3f}% "
              f"median={v.median()*100:+.3f}% sd={v.std()*100:.3f}% "
              f"t_mean={v.mean()/(v.std()/np.sqrt(len(v))):.1f}")
    # per-coin down-reversion
    for c, df in dfs.items():
        row = {}
        for label, mask, nxt_col, base_p in [
            ("T1b_down_rev1", df["ret4"] <= -0.05, "ret1_next", base["p_up"]),
            ("T1b_down_rev4", df["ret4"] <= -0.05, "ret4_next", base["p4_up"]),
            ("T1a_down_rev1", df["ret"] <= -0.02, "ret1_next", base["p_up"]),
        ]:
            m = mask.fillna(False) & df[nxt_col].notna()
            v = df.loc[m, nxt_col]
            n = int(m.sum())
            row[label] = dict(n=n,
                              hit=float((v > 0).mean()) if n else None,
                              mean=float(v.mean()) if n else None,
                              z=float(z_rate(float((v > 0).mean()), base_p, n)) if n >= 100 else None)
        out[tf]["per_coin"][c] = row
        r = row
        print(f"  {c}: T1b-down rev1 n={r['T1b_down_rev1']['n']} hit={r['T1b_down_rev1']['hit']} "
              f"mean={r['T1b_down_rev1']['mean']} | rev4 n={r['T1b_down_rev4']['n']} "
              f"hit={r['T1b_down_rev4']['hit']} mean={r['T1b_down_rev4']['mean']} | "
              f"T1a-down rev1 n={r['T1a_down_rev1']['n']} hit={r['T1a_down_rev1']['hit']}")

json.dump(out, open(os.path.expanduser("~/workspace/gate-scanner/research/blank-slate/worker2_followup.json"), "w"),
          indent=1, default=float)
