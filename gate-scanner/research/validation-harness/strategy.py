#!/usr/bin/env python3
"""Strategy returns + Deflated Sharpe Ratio from protocol B OOS predictions.

Daily grid: the 00:00 UTC bar of each test day; position +1 if p>0.5 else -1,
held 24h; coin daily return = pos * ret24. Portfolio = equal weight across
coins with a prediction that day (require >=4 of 6). Net subtracts 0.15% per
daily position (one round-trip per 24h hold); gross also reported.
DSR per Bailey & Lopez de Prado (2014). BTC-only DSR as single-asset headline.
"""
import os, json, math
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
import harness as H

OUT = H.OUT
COINS = H.COINS
FEE = 0.0015  # 0.15% round-trip per daily position

def deflated_sharpe(sr, T, sk, ku, N):
    gamma = 0.5772156649
    var_sr = (1 - sk * sr + (ku - 1) / 4 * sr * sr) / (T - 1)
    sd_sr = math.sqrt(var_sr)
    if N <= 1:
        # The BLP max-statistic approximation is degenerate at N=1
        # (Phi^-1(0) = -inf). With a single trial there is no selection bias,
        # so the expected max Sharpe under the null is its mean, 0.
        sr0 = 0.0
    else:
        z_N = norm.ppf(1 - 1 / N)
        z_Ne = norm.ppf(1 - 1 / (N * math.e))
        sr0 = sd_sr * ((1 - gamma) * z_N + gamma * z_Ne)
    dsr = float(norm.cdf((sr - sr0) / sd_sr))
    return {"SR_daily": float(sr), "SR_annualised": float(sr * math.sqrt(365)),
            "T_days": int(T), "skew": float(sk), "kurtosis": float(ku),
            "N_trials": int(N), "SR0_daily": float(sr0),
            "DSR": dsr, "P_false_positive": float(1 - dsr)}

def daily_series(variant, frames):
    """Per-coin daily (date -> return) dicts from OOS B predictions."""
    z = np.load(os.path.join(OUT, f"oos_B_{variant}.npz"))
    per_coin = {}
    for coin in COINS:
        fr = frames[coin]
        idx = z[f"{coin}_idx"]; p = z[f"{coin}_p"]
        times = fr["times"].iloc[idx].reset_index(drop=True)
        ret24 = fr["ret24"].iloc[idx].reset_index(drop=True)
        pos = np.where(p > 0.5, 1.0, -1.0)
        d = pd.DataFrame({"time": times, "ret": pos * ret24.to_numpy()})
        d = d[d["time"].dt.hour == 0]  # 00:00 UTC bars only
        d = d.groupby(d["time"].dt.date)["ret"].first()
        per_coin[coin] = d
    return per_coin

def portfolio(per_coin, min_coins=4):
    dates = sorted(set().union(*[set(s.index) for s in per_coin.values()]))
    rows = []
    for dt in dates:
        vals = [per_coin[c].get(dt, np.nan) for c in COINS]
        vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
        if len(vals) >= min_coins:
            rows.append((dt, float(np.mean(vals)), len(vals)))
    return pd.DataFrame(rows, columns=["date", "ret", "n_coins"]).set_index("date")

def summarise_series(name, gross, net):
    out = {}
    for label, s in (("gross", gross), ("net_0.15pct", net)):
        r = s.to_numpy(dtype=float)
        T = len(r)
        sr = float(r.mean() / r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        sk = float(skew(r)); ku = float(kurtosis(r, fisher=False))
        out[label] = {
            "T_days": T, "mean_daily_pct": float(r.mean() * 100),
            "std_daily_pct": float(r.std(ddof=1) * 100),
            "SR_daily": sr, "SR_annualised": sr * math.sqrt(365),
            "total_return_pct": float((np.prod(1 + r) - 1) * 100),
            "skew": sk, "kurtosis": ku,
            "DSR_by_N": {str(N): deflated_sharpe(sr, T, sk, ku, N)
                         for N in (1, 10, 50, 200, 1000)},
        }
    return out

def main():
    frames = {}
    for coin in COINS:
        df = H.load_klines(coin)
        X, y, ret24, times, closes = H.scanner_features(df)
        frames[coin] = {"X": X, "y": y, "ret24": ret24, "times": times, "close": closes}
    results = {}
    for variant in ("naive", "purge24"):
        per_coin = daily_series(variant, frames)
        port = portfolio(per_coin)
        gross = port["ret"]
        net = gross - FEE
        results[f"portfolio_B_{variant}"] = summarise_series(variant, gross, net)
        print(f"== portfolio B/{variant}: T={len(gross)} days, "
              f"mean={gross.mean()*100:.3f}%/day gross, {net.mean()*100:.3f}%/day net, "
              f"SR_ann gross={gross.mean()/gross.std(ddof=1)*math.sqrt(365):.3f}, "
              f"net={net.mean()/net.std(ddof=1)*math.sqrt(365):.3f}")
        for N in (1, 10, 50, 200, 1000):
            d = results[f"portfolio_B_{variant}"]["net_0.15pct"]["DSR_by_N"][str(N)]
            print(f"   net DSR N={N}: {d['DSR']:.4f} (SR0={d['SR0_daily']:.4f}, "
                  f"P_fp={d['P_false_positive']:.4f})")
        # BTC-only headline (purged variant only matters, but report both)
        btc = per_coin["BTC"]
        r = btc.to_numpy(dtype=float) - FEE
        sr = float(r.mean() / r.std(ddof=1))
        results[f"BTC_only_B_{variant}"] = {
            "T_days": len(r), "SR_daily": sr, "SR_annualised": sr * math.sqrt(365),
            "DSR_by_N": {str(N): deflated_sharpe(sr, len(r), float(skew(r)),
                          float(kurtosis(r, fisher=False)), N)
                         for N in (1, 10, 50, 200, 1000)}}
        d50 = results[f"BTC_only_B_{variant}"]["DSR_by_N"]["50"]
        print(f"   BTC-only B/{variant}: T={len(r)} SR_ann={sr*math.sqrt(365):.3f} "
              f"DSR(N=50)={d50['DSR']:.4f}")
    with open(os.path.join(OUT, "strategy_dsr.json"), "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    print("saved strategy_dsr.json")

if __name__ == "__main__":
    main()
