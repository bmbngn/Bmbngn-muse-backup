#!/usr/bin/env python3
"""Supplementary checks for the RWA report:
1. Fix + rerun tracking analysis (tz-naive underlying index bug in main script).
2. KR200 / H100 cross-venue price-level inspection.
3. November regime: market-wide daily returns + SPY (Yahoo) to explain high-AUC folds.
4. Net-of-fees daily strategy from the Gate direction model (harness DSR check).
"""
import json, math, os
import numpy as np
import pandas as pd
import rwa_analysis as ra

BASE = ra.BASE
series = ra.load_all()
uni = ra.build_universe(series)
main = uni["main_universe"]
yahoo = json.load(open(os.path.join(BASE, "yahoo_underlying.json")))

# ---- 1. tracking, fixed tz handling
def tracking_fixed(series, main, yahoo):
    rows = []
    for tk, data in yahoo.items():
        if not isinstance(data, list) or tk not in main:
            continue
        df = series.get(("gate", tk, "perp"))
        if df is None:
            continue
        und = pd.DataFrame(data)
        und["date"] = pd.to_datetime(und["date"])
        und = und.set_index("date")
        tok1600, tok0900 = {}, {}
        for t, row in df.iterrows():
            nt = t.tz_convert(ra.NY)
            if nt.hour == 15:
                tok1600[nt.date()] = row["c"]
            if nt.hour == 8:
                tok0900[nt.date()] = row["c"]
        recs = []
        for d, c1600 in sorted(tok1600.items()):
            dd = pd.Timestamp(d)
            if dd in und.index:
                u = und.loc[dd]
                recs.append({"date": str(dd.date()), "tok1600": c1600,
                             "und_close": u["c"], "und_open": u["o"]})
        if len(recs) < 10:
            continue
        r = pd.DataFrame(recs)
        r["tok_ret"] = np.log(r["tok1600"]).diff()
        r["und_ret"] = np.log(r["und_close"]).diff()
        r["premium"] = r["tok1600"] / r["und_close"] - 1
        gaps = []
        for i in range(len(r) - 1):
            d0 = pd.Timestamp(r.iloc[i]["date"]).date()
            d1 = pd.Timestamp(r.iloc[i+1]["date"]).date()
            if (d1 - d0).days > 3 or d1 not in tok0900:
                continue
            over = math.log(tok0900[d1] / r.iloc[i]["tok1600"])
            gap = math.log(r.iloc[i+1]["und_open"] / r.iloc[i]["und_close"])
            gaps.append({"overnight_tok": over, "gap_und": gap,
                         "und_next_intraday": math.log(r.iloc[i+1]["und_close"] / r.iloc[i+1]["und_open"])})
        g = pd.DataFrame(gaps)
        g = g[np.abs(g["overnight_tok"]) < 0.10]
        rec = {"ticker": tk, "n_days": len(r),
               "corr_daily_ret": float(r["tok_ret"].corr(r["und_ret"])),
               "premium_mean_pct": float(r["premium"].mean() * 100),
               "premium_std_pct": float(r["premium"].std() * 100)}
        if len(g) > 10:
            rec.update({"n_gaps": len(g),
                        "corr_overnight_gap": float(g["overnight_tok"].corr(g["gap_und"])),
                        "corr_overnight_next_intraday_und": float(g["overnight_tok"].corr(g["und_next_intraday"])),
                        "corr_gap_next_intraday_und": float(g["gap_und"].corr(g["und_next_intraday"]))})
        rows.append(rec)
    return rows

trk = tracking_fixed(series, main, yahoo)
print("TRACKING n =", len(trk))
for t in trk:
    print(t)

# ---- 2. KR200 / H100 levels
for b in ("KR200", "H100", "SNDK"):
    print(f"--- {b} last close per venue ---")
    for (v, bb, k), df in series.items():
        if bb == b and k == "perp":
            print(f"  {v:8s} last={df['c'].iloc[-1]:.4f} first={df['c'].iloc[0]:.4f} rows={len(df)} "
                  f"median_c={df['c'].median():.2f}")
    # KR200/H100: check the ratio gate/bitget over common window
    if b in ("KR200", "H100"):
        g = series.get(("gate", b, "perp"))
        bg = series.get(("bitget", b, "perp"))
        if g is not None and bg is not None:
            j = pd.DataFrame({"gate": g["c"], "bitget": bg["c"]}).dropna()
            print("  gate/bitget price ratio median:", float((j["gate"] / j["bitget"]).median()),
                  " at 2026-11-27:", float((j["gate"] / j["bitget"]).iloc[-1]))

# ---- 3. November regime
spy = pd.DataFrame(yahoo["SPY"])
spy["date"] = pd.to_datetime(spy["date"])
spy["ret"] = np.log(spy["c"]).diff()
print("--- SPY daily log rets Nov 2026 ---")
print(spy[spy["date"] >= "2026-11-01"][["date", "ret"]].to_string(index=False))
# universe-wide mean daily return (Gate, midnight-to-midnight)
rets = []
for b in main:
    df = series.get(("gate", b, "perp"))
    if df is None:
        continue
    c = df["c"].astype(float)
    mid = c[c.index.hour == 0]
    r = np.log(mid).diff()
    rets.append(r.rename(b))
M = pd.concat(rets, axis=1)
daily_mean = M.mean(axis=1)
print("--- universe mean daily log ret (Gate midnights) ---")
print(daily_mean["2026-11-01":"2026-11-27"].round(4).to_string())
print("Nov 1-27 mean daily:", float(daily_mean["2026-11-01":"2026-11-27"].mean()),
      " Oct mean daily:", float(daily_mean["2026-10-01":"2026-10-31"].mean()))
print("Nov 15-21 mean daily:", float(daily_mean["2026-11-15":"2026-11-21"].mean()),
      " Nov 22-27 mean daily:", float(daily_mean["2026-11-22":"2026-11-27"].mean()))

# ---- 4. net-of-fees strategy from Gate direction model
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
df = ra.build_ml_rows(series, main, "gate")
feats = ["r1", "r4", "r24", "r168", "r720", "vol_ratio", "vol24", "dist_hi", "dist_lo", "rsi"]
tr = df[df["t"] < "2026-10-30"]
te = df[df["t"] >= "2026-11-01"].copy()
m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=1.0))
m.fit(tr[feats], tr["y"])
te["p"] = m.predict_proba(te[feats])[:, 1]
te["pos"] = np.where(te["p"] > 0.5, 1, -1)
# daily strategy: equal weight across assets with a prediction that day, hold 24h
strat = te.groupby("t").apply(lambda g: float(np.mean(g["pos"] * g["labret"])), include_groups=False)
strat_net = strat - 0.0015  # 0.15% per daily round trip
def sharpe(x):
    x = np.asarray(x, dtype=float)
    return float(x.mean() / x.std() * math.sqrt(252)) if x.std() > 0 else 0.0
def dsr_value(sh, n_days, trials, skew, kurt):
    """Bailey & Lopez de Prado Deflated Sharpe; null = expected max SR over `trials`
    independent strategies. Returns a probability (DSR); >0.95 is the usual bar."""
    from statistics import NormalDist
    nd = NormalDist()
    sr0 = math.sqrt(1 / (n_days - 1)) * nd.inv_cdf(1 - 1 / trials)
    denom = math.sqrt(max(1e-9, 1 - skew * sh + (kurt - 1) / 4 * sh ** 2))
    z = (sh - sr0) * math.sqrt(n_days - 1) / denom
    return float(nd.cdf(z)), float(sr0)
gross_sh = sharpe(strat); net_sh = sharpe(strat_net)
print("STRATEGY daily: n_days", len(strat), "gross Sharpe", round(gross_sh, 3),
      "net Sharpe (0.15% fee)", round(net_sh, 3),
      "mean daily net ret %", round(float(strat_net.mean() * 100), 4),
      "total net ret Nov %", round(float(strat_net.sum() * 100), 2))
print("DSR inputs: n_days", len(strat_net), "skew", round(float(pd.Series(strat_net).skew()), 3),
      "excess kurt", round(float(pd.Series(strat_net).kurtosis()), 3))
sk = float(pd.Series(strat_net).skew()); ku = float(pd.Series(strat_net).kurtosis())
for trials in (50, 200):
    d, sr0 = dsr_value(net_sh, len(strat_net), trials, sk, ku)
    print(f"DSR net, {trials} trials: {d:.3f} (null max SR {sr0:.2f})")

json.dump({"tracking": trk}, open(os.path.join(BASE, "rwa_supplement.json"), "w"), indent=1, default=str)
print("WROTE rwa_supplement.json")
