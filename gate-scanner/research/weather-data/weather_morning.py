#!/usr/bin/env python3
"""Morning-only cloud cover addendum to the weather placebo test.

Retries the true mood test (Hirshleifer & Shumway 2003 used MORNING sunshine):
mean cloud cover 06:00-12:00 local vs the SAME day's mean crypto return.
The earlier attempt failed on HTTP 429 because two separate hourly-archive
calls were made; this retry makes ONE batched call for both cities
(latitude=40.71,51.50 & longitude=-74.01,-0.12, timezone=auto) — it returned
HTTP 200 on the first try.

Design (frozen before looking at results):
- Target: same-day mean return across the 100-coin ML universe (daily closes
  from daily_closes.csv, return on date d vs close d-1), identical to the
  same-day addendum. Day-level is the honest unit (n ~ 817 days).
- Features: morning mean cloud cover 06:00-12:00 local, New York and London.
- Tests: Pearson + Spearman per city vs same-day mean return, day-level.
  Bonferroni: 2 new tests on top of the 16 in the same-day addendum, so the
  bar is 0.05/18 = 0.0028. Saunders-style decile comparison per city
  (cloudiest mornings vs clearest mornings, Welch t-test). Pooled row-level
  Pearson shown only to demonstrate the fallacy again.
- Tradability caveat: morning weather IS knowable before the close, but the
  return measured is the FULL day's return (including the morning move
  before any noon entry could act), so a same-day correlation still isn't a
  clean trading signal — intraday data would be needed to test a noon-entry
  trade.

Usage: ~/workspace/gate-scanner/venv/bin/python weather_morning.py
Outputs: morning_cloud.csv, morning_results.json in the same directory.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/weather-data")
import weather_placebo as wp

WDIR = "/home/hatch/workspace/gate-scanner/research/weather-data"


def morning_cloud(json_path):
    """Mean cloud cover 06:00-12:00 local (hours 06..11) per day per city.

    timezone=auto returns each location in its own local time, so the hour
    labels are local hours directly. DST is handled by the API.
    Returns a DataFrame indexed by date with ny_morning_cloud /
    lon_morning_cloud columns.
    """
    with open(json_path) as fh:
        data = json.load(fh)
    out = {}
    for entry in data:
        tz = entry["timezone"]
        col = "ny_morning_cloud" if "New_York" in tz else "lon_morning_cloud"
        times = pd.to_datetime(entry["hourly"]["time"])
        vals = pd.Series(entry["hourly"]["cloud_cover"], index=times)
        morning = vals[(vals.index.hour >= 6) & (vals.index.hour < 12)]
        daily = morning.groupby(morning.index.date).mean()
        daily.index = pd.to_datetime(daily.index)
        out[col] = daily
        n_days = len(daily)
        n_missing = int(daily.isna().sum())
        print(f"{tz}: {n_days} days, morning hours/day "
              f"{len(morning) / max(n_days, 1):.1f}, missing daily means: {n_missing}")
    df = pd.DataFrame(out).sort_index()
    return df


def main():
    coins = wp.universe()
    print("== universe ==", len(coins), "coins")

    daily = pd.read_csv(f"{WDIR}/daily_closes.csv", index_col=0, parse_dates=True)
    daily = daily[[c for c in coins if c in daily.columns]]
    rets = daily.sort_index().pct_change()
    mean_ret = rets.mean(axis=1, skipna=True)
    day = pd.DataFrame({"mean_ret": mean_ret})
    print(f"return days: {len(day)} ({day.index[0].date()}..{day.index[-1].date()}), "
          f"mean daily return: {day['mean_ret'].mean():+.4%}")

    mc = morning_cloud(f"{WDIR}/morning_cloud_hourly.json")
    mc.to_csv(f"{WDIR}/morning_cloud.csv")
    print(f"morning cloud: {len(mc)} days "
          f"({mc.index[0].date()}..{mc.index[-1].date()})")

    frame = day.join(mc, how="inner")
    frame = frame[frame["mean_ret"].notna()]
    print(f"morning frame: {len(frame)} days "
          f"({frame.index[0].date()}..{frame.index[-1].date()})")

    # ---- (a) correlations, day-level (honest) + pooled row-level (fallacy demo) ----
    bonf = 0.05 / 18  # 16 same-day tests + 2 morning tests
    print(f"\n== morning cloud-cover correlations (day-level n={len(frame)}; "
          f"Bonferroni 0.05/18 = {bonf:.4f}) ==")
    corr_rows = []
    for f in ["ny_morning_cloud", "lon_morning_cloud"]:
        x = frame[f].values
        y = frame["mean_ret"].values
        mask = ~np.isnan(x) & ~np.isnan(y)
        rp, pp = stats.pearsonr(x[mask], y[mask])
        rs, ps = stats.spearmanr(x[mask], y[mask])
        rets_f = rets.loc[frame.index]
        xp = np.repeat(x, rets_f.shape[1])
        yp = rets_f.values.flatten(order="C")
        m2 = ~np.isnan(xp) & ~np.isnan(yp)
        rpp, ppp = stats.pearsonr(xp[m2], yp[m2])
        corr_rows.append({"feature": f, "day_pearson_r": float(rp),
                          "day_pearson_p": float(pp), "day_spearman_r": float(rs),
                          "day_spearman_p": float(ps),
                          "pooled_pearson_r": float(rpp),
                          "pooled_pearson_p": float(ppp),
                          "n_days": int(mask.sum())})
        flag = " <-- SURVIVES BONFERRONI" if pp < bonf else ""
        print(f"{f:18s} day r={rp:+.4f} p={pp:.4g} | spearman r={rs:+.4f} p={ps:.4g} "
              f"| pooled r={rpp:+.4f} p={ppp:.3g}{flag}")

    # ---- (b) Saunders-style decile comparison per city ----
    print("\n== decile comparison (mean same-day return) ==")
    decile_rows = []
    for f, label in [("lon_morning_cloud", "London morning cloud cover"),
                     ("ny_morning_cloud", "New York morning cloud cover")]:
        s = frame[f].dropna()
        lo = s[s <= s.quantile(0.10)]   # clearest mornings
        hi = s[s >= s.quantile(0.90)]   # cloudiest mornings
        r_lo = frame.loc[lo.index, "mean_ret"]
        r_hi = frame.loc[hi.index, "mean_ret"]
        t, p = stats.ttest_ind(r_hi, r_lo, equal_var=False)
        decile_rows.append({"variable": label,
                            "clearest_decile_mean_ret": float(r_lo.mean()),
                            "cloudiest_decile_mean_ret": float(r_hi.mean()),
                            "diff_cloudiest_minus_clearest": float(r_hi.mean() - r_lo.mean()),
                            "welch_t": float(t), "welch_p": float(p),
                            "n_clearest": len(r_lo), "n_cloudiest": len(r_hi)})
        print(f"{label}: clearest (n={len(r_lo)}) mean ret {r_lo.mean():+.4%} | "
              f"cloudiest (n={len(r_hi)}) mean ret {r_hi.mean():+.4%} | "
              f"diff {r_hi.mean() - r_lo.mean():+.4%} | Welch t={t:+.2f} p={p:.4g}")

    results = {"n_days": len(frame), "n_features": 2,
               "bonferroni_threshold": bonf,
               "bonferroni_note": "0.05/18: 16 same-day tests + 2 morning tests",
               "mean_daily_return": float(frame["mean_ret"].mean()),
               "up_day_share": float((frame["mean_ret"] > 0).mean()),
               "correlations": corr_rows, "deciles": decile_rows,
               "fetch": "one batched Open-Meteo archive call, both cities, "
                        "hourly cloud_cover, timezone=auto, HTTP 200 first try"}
    with open(f"{WDIR}/morning_results.json", "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    print("\nWrote morning_cloud.csv, morning_results.json")

    n_survive = sum(1 for r in corr_rows if r["day_pearson_p"] < bonf)
    best = min(corr_rows, key=lambda r: r["day_pearson_p"])
    print(f"\nSUMMARY: {n_survive}/2 morning correlations survive Bonferroni; "
          f"best is {best['feature']} r={best['day_pearson_r']:+.4f} "
          f"p={best['day_pearson_p']:.4g}")


if __name__ == "__main__":
    main()
