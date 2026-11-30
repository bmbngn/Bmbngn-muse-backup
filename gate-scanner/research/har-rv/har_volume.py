"""Secondary: HAR + unexpected volume (shortlist #6 / Conlon et al. 2024).

Design (fixed before running):
- Daily log-volume (sum of 15m base volume within the UTC day).
- Expected volume: AR(2) on log-volume, OLS, expanding window, refit daily.
  Unexpected volume UV_t = residual at day t (uses only data through t).
- HAR+UV: RV_{t+1} = c + b_d*RV_t + b_w*RV_w + b_m*RV_m + g*UV_t + e.
  Same OOS design as har.py: 500-day rolling OLS, refit daily, OOS 2026-02-06+.
- Pre-registered bar (from the notes): wins only if it beats plain HAR by >5%
  RMSE on >=2 of 6 coins. Also report the Balcilar check: does volume predict
  the SIGNED next-day return? (expect no).
"""
import os
import numpy as np
import pandas as pd
from har import design, ols_fit_predict, dm_test, mz_r2, COINS, WINDOW, RV_COL, HERE


def run_coin(coin, window=WINDOW):
    df = pd.read_csv(os.path.join(HERE, f"daily_{coin}.csv"), index_col=0, parse_dates=True)
    X, y = design(df)
    rv = df[RV_COL].values
    lv = df["log_volume"].values
    ret = df["ret"].values
    n = len(df)
    start = window + 22
    fc_har, fc_uv, actual, actual_ret = [], [], [], []
    for t in range(start, n - 1):
        Xtr = X.iloc[t - window:t].values
        ytr = y.iloc[t - window:t].values
        ok = ~np.isnan(Xtr).any(axis=1) & ~np.isnan(ytr)
        Xtr, ytr = Xtr[ok], ytr[ok]
        xt = X.iloc[t].values
        f_har, _ = ols_fit_predict(Xtr, ytr, xt)
        fc_har.append(max(f_har, 0.05))
        # unexpected volume at day t: AR(2) on log-volume, expanding fit on [2, t]
        lv_tr = lv[2:t + 1]
        A = np.column_stack([np.ones(len(lv_tr) - 2), lv_tr[:-2], lv_tr[1:-1]])
        b = lv_tr[2:]
        beta, *_ = np.linalg.lstsq(A, b, rcond=None)
        uv_t = lv[t] - float(np.dot([1.0, lv[t - 2], lv[t - 1]], beta))
        # HAR+UV: add UV as 4th regressor. AR(2) params fit on log-volume through
        # day t (train data only — the generated-regressor standard); UV for train
        # rows and for today use those same params. UV uses volume only, never
        # the return target, so no target leakage.
        w0 = t - window
        lv_w = lv[2:t + 1]
        Aw = np.column_stack([np.ones(len(lv_w) - 2), lv_w[:-2], lv_w[1:-1]])
        bw = lv_w[2:]
        bw_beta, *_ = np.linalg.lstsq(Aw, bw, rcond=None)
        def uv(i):
            return lv[i] - float(np.dot([1.0, lv[i - 2], lv[i - 1]], bw_beta))
        uv_tr = np.array([uv(i) for i in range(t - window, t)])
        Xuv_tr = np.column_stack([Xtr, uv_tr])
        ok2 = ok & ~np.isnan(uv_tr)
        Xuv_tr, ytr2 = Xuv_tr[ok2], ytr[ok2]
        f_uv, _ = ols_fit_predict(Xuv_tr, ytr2, np.r_[xt, uv_t])
        fc_uv.append(max(f_uv, 0.05))
        actual.append(rv[t + 1])
        actual_ret.append(ret[t + 1])
    return pd.DataFrame({"date": df.index[start + 1:n], "actual": actual,
                         "har": fc_har, "har_uv": fc_uv, "ret_next": actual_ret})


if __name__ == "__main__":
    print("HAR vs HAR+unexpected-volume, OOS 500-day rolling (n=293/coin)")
    for c in COINS:
        out = run_coin(c)
        out.to_csv(os.path.join(HERE, f"har_uv_forecasts_{c}.csv"), index=False)
        y = out["actual"].values
        rh = np.sqrt(np.mean((y - out["har"].values) ** 2))
        ru = np.sqrt(np.mean((y - out["har_uv"].values) ** 2))
        stat, p = dm_test(y - out["har"].values, y - out["har_uv"].values)
        print(f"  {c:5s} HAR RMSE {rh:.3f} | HAR+UV RMSE {ru:.3f} | "
              f"change {(ru/rh-1)*100:+.1f}% | DM {stat:+.2f} (p={p:.3f})")
        # Balcilar check: unexpected volume vs signed next-day return
        uv_ret_corr = np.corrcoef(out["har_uv"].values - out["har"].values, out["ret_next"].values)[0, 1]
        print(f"       Balcilar check: corr(HAR+UV - HAR forecast, signed next-day ret) = {uv_ret_corr:+.3f}")
    # pooled
    rows = []
    for c in COINS:
        o = pd.read_csv(os.path.join(HERE, f"har_uv_forecasts_{c}.csv"))
        rows.append(o)
    pooled = pd.concat(rows)
    y = pooled["actual"].values
    rh = np.sqrt(np.mean((y - pooled["har"].values) ** 2))
    ru = np.sqrt(np.mean((y - pooled["har_uv"].values) ** 2))
    print(f"\nPOOLED: HAR RMSE {rh:.3f} | HAR+UV RMSE {ru:.3f} | change {(ru/rh-1)*100:+.1f}%")
