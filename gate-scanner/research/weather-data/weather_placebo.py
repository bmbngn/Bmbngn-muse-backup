#!/usr/bin/env python3
"""Weather placebo test: does NY / London daily weather predict next-day crypto returns?

Design (frozen before looking at results):
- Features: daily weather for New York (NOAA GHCN, Central Park USW00094728) and
  London (Open-Meteo archive), 2024-01-01..2026-11-28.
- Target: next-day return (close_{d+1} / close_d - 1) per coin, from 15m Binance
  klines (daily close = last 15m bar of the UTC day). Weather day d predicts
  return day d+1: a 1-day lag, no lookahead.
- Universe: the 100-coin ML list (24 original + 76 in download-76/final-76.json).
- Split: train 2024-2025, test held-out 2026. NEVER shuffled CV (leakage).
- Two layers: (a) Pearson/Spearman correlations per weather variable vs
  next-day return, pooled row-level AND day-level (mean return across coins,
  the honest unit because weather is a day-level variable); (b) LogReg +
  XGBoost predicting up/down on the pooled rows, pooled AUC + day-level AUC.
- Bar: pooled AUC > 0.53 AND a correlation surviving Bonferroni (0.05/16)
  before anything is called signal. Expected: null.

Caveats recorded in the code, not hidden:
- NY GHCN daily values are LOCAL-time days; London Open-Meteo is UTC days.
  A NY local day d ends 05:00 UTC on d+1, so the first 5h of return day d+1
  overlap the NY weather window. Lag-2 correlations are computed as a
  robustness check (no overlap at all).
- Timestamp units in the klines change mid-history (ms Sep-Dec 2024, us from
  Jan 2025): normalise by //1000 when >= 1e14.
- Rows are not independent (100 coins share each day); day-level n (~1,060)
  is the honest sample size for weather, which is a day-level variable.

Usage: ~/workspace/gate-scanner/venv/bin/python weather_placebo.py
Outputs: daily_closes.csv, panel.csv, results.json in the same directory.
"""
import json
import os
import zipfile
from datetime import date

import numpy as np
import pandas as pd
from scipy import stats

DATA_DIR = "/home/hatch/workspace/gate-scanner/research/data"
FINAL76 = "/home/hatch/workspace/gate-scanner/research/download-76/final-76.json"
WDIR = "/home/hatch/workspace/gate-scanner/research/weather-data"

ORIG24 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
          "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
          "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]


def universe():
    coins = list(ORIG24)
    with open(FINAL76) as fh:
        coins += [x["symbol"] for x in json.load(fh)]
    assert len(set(coins)) == 100, f"universe is {len(set(coins))}, not 100"
    return sorted(set(coins))


def parse_ghcn_ny(path, start="2024-01-01", end="2026-11-28"):
    """Parse NOAA GHCN .dly for Central Park (USW00094728) into daily weather.
    Units: TMAX/TMIN in 0.1 C, PRCP in 0.1 mm, SNOW in mm, AWND in 0.1 m/s.
    Returns a DataFrame indexed by date with Open-Meteo-style column names."""
    want = {"TMAX", "TMIN", "PRCP", "SNOW", "AWND"}
    rows = {e: {} for e in want}  # element -> {date: value}
    with open(path) as fh:
        for line in fh:
            year = int(line[11:15])
            if year < 2024 or year > 2026:
                continue
            month = int(line[15:17])
            elem = line[17:21]
            if elem not in want:
                continue
            for day in range(1, 32):
                off = 21 + (day - 1) * 8
                raw = line[off:off + 5].strip()
                if not raw:
                    continue
                try:
                    v = int(raw)
                except ValueError:
                    continue
                if v == -9999:
                    continue
                try:
                    d = date(year, month, day)
                except ValueError:
                    continue
                rows[elem][d] = v
    idx = pd.date_range(start, end, freq="D")
    df = pd.DataFrame(index=idx)
    df["ny_tmax"] = pd.Series({pd.Timestamp(k): v / 10.0 for k, v in rows["TMAX"].items()})
    df["ny_tmin"] = pd.Series({pd.Timestamp(k): v / 10.0 for k, v in rows["TMIN"].items()})
    df["ny_tmean"] = (df["ny_tmax"] + df["ny_tmin"]) / 2
    df["ny_prcp"] = pd.Series({pd.Timestamp(k): v / 10.0 for k, v in rows["PRCP"].items()})
    df["ny_snow"] = pd.Series({pd.Timestamp(k): float(v) for k, v in rows["SNOW"].items()})
    df["ny_wind"] = pd.Series({pd.Timestamp(k): v / 10.0 * 3.6 for k, v in rows["AWND"].items()})
    return df


def load_london(path):
    df = pd.read_csv(path, skiprows=3)
    df["time"] = pd.to_datetime(df["time"])
    df = df.set_index("time").sort_index()
    rename = {
        "temperature_2m_max (°C)": "lon_tmax",
        "temperature_2m_min (°C)": "lon_tmin",
        "temperature_2m_mean (°C)": "lon_tmean",
        "precipitation_sum (mm)": "lon_prcp",
        "rain_sum (mm)": "lon_rain",
        "snowfall_sum (cm)": "lon_snow",
        "wind_speed_10m_max (km/h)": "lon_wind",
        "relative_humidity_2m_mean (%)": "lon_humidity",
        "cloud_cover_mean (%)": "lon_cloud",
        "sunshine_duration (s)": "lon_sunshine",
    }
    df = df.rename(columns=rename)
    return df[list(rename.values())]


def daily_closes(coin_dir):
    """Daily UTC closes from all zips in a coin's _klines15 dir.
    Returns a Series indexed by date (UTC) of the last 15m close of the day."""
    frames = []
    for fn in sorted(os.listdir(coin_dir)):
        if not fn.endswith(".zip"):
            continue
        zpath = os.path.join(coin_dir, fn)
        with zipfile.ZipFile(zpath) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(zf.open(name), header=None, usecols=[0, 4])
                frames.append(df)
    if not frames:
        return pd.Series(dtype=float)
    allb = pd.concat(frames, ignore_index=True)
    t = allb.iloc[:, 0].astype(np.int64)
    t = np.where(t >= 10**14, t // 1000, t)  # us -> ms from Jan 2025
    dt = pd.to_datetime(t, unit="ms", utc=True)
    closes = allb.iloc[:, 1].astype(float).values  # usecols=[0,4] -> 2 cols
    s = pd.Series(closes, index=dt)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    daily = s.groupby(s.index.date).last()
    daily.index = pd.to_datetime(daily.index)
    return daily


def main():
    print("== universe ==")
    coins = universe()
    # map upper symbol -> _klines15 dir
    dirmap = {}
    for name in os.listdir(DATA_DIR):
        if name.endswith("_klines15"):
            dirmap[name[:-len("_klines15")].upper()] = os.path.join(DATA_DIR, name)
    missing = [c for c in coins if c not in dirmap]
    print(f"universe: {len(coins)} coins, no kline dir: {missing}")

    print("== weather ==")
    ny = parse_ghcn_ny(os.path.join(WDIR, "new-york-ghcn.dly"))
    lon = load_london(os.path.join(WDIR, "london.csv"))
    weather = lon.join(ny, how="outer")
    print(f"weather rows: {len(weather)} ({weather.index[0].date()}..{weather.index[-1].date()})")
    print("weather NaNs:\n", weather.isna().sum().to_dict())

    print("== daily closes ==")
    all_daily = {}
    coverage = []
    for c in coins:
        if c not in dirmap:
            continue
        dc = daily_closes(dirmap[c])
        if len(dc) == 0:
            coverage.append((c, None, None, 0))
            continue
        all_daily[c] = dc
        coverage.append((c, str(dc.index[0].date()), str(dc.index[-1].date()), len(dc)))
    cov = pd.DataFrame(coverage, columns=["coin", "first", "last", "days"])
    print(f"coins with data: {len(all_daily)}")
    print(f"daily-close days: min {cov['days'].min()}, median {cov['days'].median()}, max {cov['days'].max()}")
    print("shortest coverage:\n", cov.nsmallest(8, "days").to_string(index=False))
    print("latest last-date:", cov["last"].max(), "| earliest first-date:", cov["first"].min())
    daily_df = pd.DataFrame(all_daily)
    daily_df.to_csv(os.path.join(WDIR, "daily_closes.csv"))
    cov.to_csv(os.path.join(WDIR, "coverage.csv"), index=False)

    print("== panel: weather(d) -> return(d+1) ==")
    rets = daily_df.sort_index().pct_change()  # return on date d vs close d-1
    feats = weather.copy()
    panel_rows = []
    for d, wrow in feats.iterrows():
        rd = d + pd.Timedelta(days=1)
        if rd not in rets.index:
            continue
        r = rets.loc[rd]
        for c in all_daily:
            rv = r.get(c, np.nan)
            if pd.isna(rv):
                continue
            row = {"coin": c, "weather_date": d, "return_date": rd, "ret": rv,
                   "up": 1 if rv > 0 else 0}
            row.update(wrow.to_dict())
            panel_rows.append(row)
    panel = pd.DataFrame(panel_rows)
    panel.to_csv(os.path.join(WDIR, "panel.csv"), index=False)
    print(f"panel rows: {len(panel)}, days: {panel['weather_date'].nunique()}, "
          f"return dates {panel['return_date'].min().date()}..{panel['return_date'].max().date()}")
    print(f"up share overall: {panel['up'].mean():.4f}")

    feat_cols = [c for c in panel.columns
                 if c.startswith("lon_") or c.startswith("ny_")]
    print(f"features ({len(feat_cols)}): {feat_cols}")

    # ---- (a) correlations: pooled row-level and day-level (mean return) ----
    day_mean = panel.groupby("weather_date")["ret"].mean().rename("mean_ret")
    day_up = panel.groupby("weather_date")["ret"].apply(lambda s: 1 if s.mean() > 0 else 0)
    wday = weather.loc[day_mean.index]
    n_days = len(day_mean)
    print(f"\n== correlations (day-level n={n_days}; pooled rows n={len(panel)}) ==")
    print("Bonferroni threshold for 16 tests: 0.05/16 = 0.0031")
    corr_rows = []
    for f in feat_cols:
        x_day = wday[f].values
        y_day = day_mean.values
        mask = ~np.isnan(x_day)
        rp, pp = stats.pearsonr(x_day[mask], y_day[mask])
        rs, ps = stats.spearmanr(x_day[mask], y_day[mask])
        # pooled row-level
        xp = panel[f].values
        yp = panel["ret"].values
        m2 = ~np.isnan(xp)
        rpp, ppp = stats.pearsonr(xp[m2], yp[m2])
        # lag-2 robustness (weather d-1 -> return d+1): shift weather by one more day
        wlag2 = weather[f].shift(1).loc[day_mean.index].values
        m3 = ~np.isnan(wlag2)
        rp2, pp2 = stats.pearsonr(wlag2[m3], y_day[m3])
        corr_rows.append({"feature": f, "day_pearson_r": rp, "day_pearson_p": pp,
                          "day_spearman_r": rs, "day_spearman_p": ps,
                          "pooled_pearson_r": rpp, "pooled_pearson_p": ppp,
                          "lag2_day_pearson_r": rp2, "lag2_day_pearson_p": pp2,
                          "n_days": int(mask.sum())})
        print(f"{f:14s} day r={rp:+.4f} p={pp:.4g} | spearman r={rs:+.4f} p={ps:.4g} "
              f"| pooled r={rpp:+.4f} p={ppp:.3g} | lag2 r={rp2:+.4f} p={pp2:.4g}")
    corr_df = pd.DataFrame(corr_rows)
    corr_df.to_csv(os.path.join(WDIR, "correlations.csv"), index=False)

    # ---- (b) ML: train 2024-2025, test held-out 2026 ----
    # Drop rows with missing weather (NY GHCN has 6-11 gap days); the
    # correlation layer above used pairwise masks instead, so it keeps them.
    n_before_ml = len(panel)
    panel = panel.dropna(subset=feat_cols).reset_index(drop=True)
    print(f"\nML rows after dropping {n_before_ml - len(panel)} rows with missing "
          f"weather (NY GHCN gaps): {len(panel)}")
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score, accuracy_score
    from sklearn.preprocessing import StandardScaler
    from xgboost import XGBClassifier

    panel = panel.sort_values("return_date")
    train = panel[panel["return_date"] < "2026-01-01"].copy()
    test = panel[panel["return_date"] >= "2026-01-01"].copy()
    print(f"\n== ML (train {len(train)} rows, {train['return_date'].nunique()} days; "
          f"test {len(test)} rows, {test['return_date'].nunique()} days) ==")
    print(f"test up share (majority baseline): {test['up'].mean():.4f}")
    Xtr, ytr = train[feat_cols].values, train["up"].values
    Xte, yte = test[feat_cols].values, test["up"].values
    scaler = StandardScaler().fit(Xtr)  # fit on train only
    Xtr_s, Xte_s = scaler.transform(Xtr), scaler.transform(Xte)

    results = {"n_train_rows": len(train), "n_test_rows": len(test),
               "n_test_days": int(test["return_date"].nunique()),
               "test_up_share": float(test["up"].mean()),
               "correlations": corr_rows}
    for name, model, use_scaled in [
        ("logreg", LogisticRegression(max_iter=1000, C=1.0, random_state=42), True),
        ("xgboost", XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                                  subsample=0.8, colsample_bytree=0.8, random_state=42,
                                  eval_metric="logloss"), False),
    ]:
        model.fit(Xtr_s if use_scaled else Xtr, ytr)
        p_tr = model.predict_proba(Xtr_s if use_scaled else Xtr)[:, 1]
        p_te = model.predict_proba(Xte_s if use_scaled else Xte)[:, 1]
        auc_tr = roc_auc_score(ytr, p_tr)
        auc_te = roc_auc_score(yte, p_te)
        acc_te = accuracy_score(yte, p_te > 0.5)
        # day-level AUC: mean predicted prob per day vs mean-return direction
        tdf = test[["return_date"]].copy()
        tdf["p"] = p_te
        tdf["day_up"] = tdf["return_date"].map(day_up)
        day_pred = tdf.groupby("return_date")["p"].mean()
        day_lab = tdf.groupby("return_date")["day_up"].first()
        auc_day = roc_auc_score(day_lab, day_pred)
        # bootstrap CI for pooled test AUC (resample days, not rows)
        rng = np.random.default_rng(42)
        days = np.array(sorted(test["return_date"].unique()))
        day_to_idx = {d: np.where(test["return_date"].values == d)[0]
                      for d in days}
        boots = []
        for _ in range(200):
            samp = rng.choice(days, size=len(days), replace=True)
            idx = np.concatenate([day_to_idx[d] for d in samp])
            if len(np.unique(yte[idx])) < 2:
                continue
            boots.append(roc_auc_score(yte[idx], p_te[idx]))
        lo, hi = np.percentile(boots, [2.5, 97.5])
        print(f"{name}: train AUC {auc_tr:.4f} (in-sample) | test pooled AUC {auc_te:.4f} "
              f"95% CI [{lo:.4f}, {hi:.4f}] | test acc {acc_te:.4f} vs majority "
              f"{max(test['up'].mean(), 1 - test['up'].mean()):.4f} | day-level AUC {auc_day:.4f}")
        results[name] = {"train_auc": float(auc_tr), "test_pooled_auc": float(auc_te),
                         "test_pooled_auc_ci95": [float(lo), float(hi)],
                         "test_acc": float(acc_te), "test_day_auc": float(auc_day)}
        # feature importance for xgboost
        if name == "xgboost":
            imp = sorted(zip(feat_cols, model.feature_importances_),
                         key=lambda kv: -kv[1])
            print("  xgboost top features:", [(f, round(float(v), 3)) for f, v in imp[:5]])

    with open(os.path.join(WDIR, "results.json"), "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    print("\nWrote daily_closes.csv, panel.csv, correlations.csv, coverage.csv, results.json")


if __name__ == "__main__":
    main()
