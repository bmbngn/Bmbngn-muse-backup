#!/usr/bin/env python3
"""Same-day addendum to the weather placebo test: morning/same-day weather
vs THAT day's crypto return. Tests the mood story (Nison's rain anecdote,
Saunders 1993, Hirshleifer & Shumway 2003) directly, rather than prediction.

Design (frozen before looking at results):
- Target: same-day mean return across the 100-coin ML universe (daily closes
  from daily_closes.csv, return on date d vs close d-1). Day-level is the
  honest unit (n ~ 817 days, not 74,433 rows — the row-count fallacy from
  the lagged test applies here too).
- Features: same-day London weather (Open-Meteo daily, incl. cloud cover
  and sunshine duration — the exact Hirshleifer & Shumway variables) and
  New York weather (NOAA GHCN Central Park: temp, precip, snow, wind).
- Tests: Pearson + Spearman per variable vs same-day mean return, day-level,
  Bonferroni 0.05/16 = 0.0031. Saunders-style decile comparison (cloudiest
  vs sunniest days; rainy vs dry days). Pooled row-level Pearson shown only
  to demonstrate the fallacy again.
- Morning-only cloud cover (06:00-12:00 local) was attempted via the
  Open-Meteo hourly archive, but the shared IP hit the daily request limit
  (HTTP 429 for both cities, 2026-11-28) — NOT attempted again, and the
  morning test is therefore NOT in this addendum.

Caveats, stated plainly:
- NY GHCN days are LOCAL-time days; crypto returns are UTC days. A NY local
  day d (00:00-24:00 EST) covers 05:00 UTC d to 05:00 UTC d+1, so ~19h of
  it falls inside UTC return day d and 5h inside d+1. London is GMT/BST,
  near-aligned with UTC. Same-day alignment is therefore exact for London
  and approximate (79% overlap) for NY.
- A same-day correlation on daily data is NOT a trading signal: the full
  day's weather is not knowable before the close. Only a morning-only
  effect could in principle be traded intraday, and daily closes cannot
  test intraday timing.

Usage: ~/workspace/gate-scanner/venv/bin/python weather_sameday.py
Outputs: sameday_correlations.csv, sameday_results.json in the same directory.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/weather-data")
import weather_placebo as wp

WDIR = "/home/hatch/workspace/gate-scanner/research/weather-data"


def main():
    coins = wp.universe()
    print("== universe ==", len(coins), "coins")

    daily = pd.read_csv(f"{WDIR}/daily_closes.csv", index_col=0, parse_dates=True)
    daily = daily[[c for c in coins if c in daily.columns]]
    print(f"daily closes: {len(daily)} days "
          f"({daily.index[0].date()}..{daily.index[-1].date()}), {daily.shape[1]} coins")

    rets = daily.sort_index().pct_change()
    mean_ret = rets.mean(axis=1, skipna=True)
    n_coins = rets.notna().sum(axis=1)
    day = pd.DataFrame({"mean_ret": mean_ret, "n_coins": n_coins})
    print(f"return days: {len(day)}, median coins/day: {int(day['n_coins'].median())}, "
          f"mean daily return: {day['mean_ret'].mean():+.4%}, up-days: "
          f"{(day['mean_ret'] > 0).mean():.1%}")

    lon = wp.load_london(f"{WDIR}/london.csv")
    ny = pd.read_csv(f"{WDIR}/new-york.csv", index_col=0, parse_dates=True)
    weather = lon.join(ny, how="outer")
    print(f"weather: {len(weather)} days "
          f"({weather.index[0].date()}..{weather.index[-1].date()})")

    feat_cols = [c for c in weather.columns
                 if c.startswith("lon_") or c.startswith("ny_")]
    print(f"features ({len(feat_cols)}): {feat_cols}")

    frame = day.join(weather, how="inner")
    frame = frame[frame["mean_ret"].notna()]  # first return day is NaN (no prior close)
    print(f"same-day frame: {len(frame)} days "
          f"({frame.index[0].date()}..{frame.index[-1].date()})")

    # ---- (a) correlations, day-level (honest) + pooled row-level (fallacy demo) ----
    n_tests = len(feat_cols)
    bonf = 0.05 / n_tests
    print(f"\n== same-day correlations (day-level n={len(frame)}; Bonferroni 0.05/{n_tests} = {bonf:.4f}) ==")
    corr_rows = []
    for f in feat_cols:
        x = frame[f].values
        y = frame["mean_ret"].values
        mask = ~np.isnan(x) & ~np.isnan(y)
        rp, pp = stats.pearsonr(x[mask], y[mask])
        rs, ps = stats.spearmanr(x[mask], y[mask])
        # pooled row-level: every coin-day shares the day's weather.
        # rets aligned to frame dates, flattened row-major (date-major) to
        # match np.repeat of the day's weather across coins.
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
        print(f"{f:14s} day r={rp:+.4f} p={pp:.4g} | spearman r={rs:+.4f} p={ps:.4g} "
              f"| pooled r={rpp:+.4f} p={ppp:.3g}{flag}")
    corr_df = pd.DataFrame(corr_rows)
    corr_df.to_csv(f"{WDIR}/sameday_correlations.csv", index=False)

    # ---- (b) Saunders-style decile comparison: cloudiest vs sunniest days ----
    print("\n== decile comparison (mean same-day return) ==")
    decile_rows = []
    for f, label in [("lon_cloud", "London cloud cover"),
                     ("lon_sunshine", "London sunshine duration")]:
        s = frame[f].dropna()
        lo = s[s <= s.quantile(0.10)]
        hi = s[s >= s.quantile(0.90)]
        r_lo = frame.loc[lo.index, "mean_ret"]
        r_hi = frame.loc[hi.index, "mean_ret"]
        t, p = stats.ttest_ind(r_hi, r_lo, equal_var=False)
        decile_rows.append({"variable": label, "bottom_decile_mean_ret": float(r_lo.mean()),
                            "top_decile_mean_ret": float(r_hi.mean()),
                            "diff_top_minus_bottom": float(r_hi.mean() - r_lo.mean()),
                            "welch_t": float(t), "welch_p": float(p),
                            "n_bottom": len(r_lo), "n_top": len(r_hi)})
        print(f"{label}: bottom decile (n={len(r_lo)}) mean ret {r_lo.mean():+.4%} | "
              f"top decile (n={len(r_hi)}) mean ret {r_hi.mean():+.4%} | "
              f"diff {r_hi.mean() - r_lo.mean():+.4%} | Welch t={t:+.2f} p={p:.4g}")

    # ---- (c) rainy vs dry days: the anecdote, tested directly ----
    print("\n== rainy vs dry days (mean same-day return) ==")
    rain_rows = []
    for f, label in [("lon_rain", "London rain"), ("ny_prcp", "New York precip")]:
        s = frame[f].dropna()
        wet = frame.loc[s[s > 0].index, "mean_ret"]
        dry = frame.loc[s[s == 0].index, "mean_ret"]
        t, p = stats.ttest_ind(wet, dry, equal_var=False)
        rain_rows.append({"variable": label, "wet_days": len(wet),
                          "wet_mean_ret": float(wet.mean()), "dry_days": len(dry),
                          "dry_mean_ret": float(dry.mean()),
                          "diff_wet_minus_dry": float(wet.mean() - dry.mean()),
                          "welch_t": float(t), "welch_p": float(p)})
        print(f"{label}: wet days (n={len(wet)}) mean ret {wet.mean():+.4%} | "
              f"dry days (n={len(dry)}) mean ret {dry.mean():+.4%} | "
              f"diff {wet.mean() - dry.mean():+.4%} | Welch t={t:+.2f} p={p:.4g}")

    results = {"n_days": len(frame), "n_features": n_tests,
               "bonferroni_threshold": bonf,
               "mean_daily_return": float(frame["mean_ret"].mean()),
               "up_day_share": float((frame["mean_ret"] > 0).mean()),
               "correlations": corr_rows, "deciles": decile_rows,
               "rain_vs_dry": rain_rows,
               "morning_hourly_attempted": True,
               "morning_hourly_status": "HTTP 429 daily limit on shared IP for both cities; not retried"}
    with open(f"{WDIR}/sameday_results.json", "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    print("\nWrote sameday_correlations.csv, sameday_results.json")

    n_survive = sum(1 for r in corr_rows if r["day_pearson_p"] < bonf)
    best = min(corr_rows, key=lambda r: r["day_pearson_p"])
    print(f"\nSUMMARY: {n_survive}/{n_tests} day-level correlations survive Bonferroni; "
          f"best is {best['feature']} r={best['day_pearson_r']:+.4f} "
          f"p={best['day_pearson_p']:.4g}")


if __name__ == "__main__":
    main()
