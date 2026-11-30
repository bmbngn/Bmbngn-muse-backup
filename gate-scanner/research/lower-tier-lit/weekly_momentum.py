"""TEST 2 — Liu & Tsyvinski (2021) weekly time-series momentum + Grobys et al.
(2025) falsification update.

Paper claims:
- Liu & Tsyvinski (BTC Jan 2011-May 2018): 1-SD rise in this week's return
  predicts +3.30% next-week return; regression coeff on weekly return 0.20 at
  1w rising to 1.62 at 8w (cumulative future return), R2 0.04 at 1w -> 0.02 at
  8w; top-tercile weeks average 8.01%/wk next week (t=4.30) vs bottom tercile
  1.10% (t=0.92); top-quintile 11.22% vs bottom 2.60%.
- Grobys update (30 large caps, Jan 2016-Dec 2023, 416 weekly obs):
  full-sample TSMOM 0.90%/wk NOT significant; pre-Jul 2020 1.74%/wk (10%
  only); post-Jul 2020 NEGATIVE, not significant; after trimming the single
  largest outlier 1.51%/wk (t=2.63); vol-scaled momentum 1.86%/wk (5% sig.)
  on an 8-week vol window.

Fixed definitions (set before running):
- Weeks: Monday 00:00 UTC to Sunday 23:59 UTC, close = last 1h close of the
  week. Weekly return = log( close_w / close_{w-1} ) * 100 (%).
- Window: Sep 2024 - Nov 2026, entirely post-Jul-2020 regime. ~113 weeks.
  Per coin n ~112; pooled 6 coins ~672 obs, BUT coins share the market factor
  so the effective n is far smaller — both are reported, and the pooled
  regression also gets a market-factor control (pooled regression of next-week
  return on own prior-week return AND the equal-weight market prior-week
  return) plus a per-coin demeaned variant.
- Tests per coin + pooled:
  (a) predictive regression r_{t+1} = a + b*r_t (1w), and cumulative
      r_{t+1..t+k} on r_t for k = 2, 4, 8 (paper's horizons), HAC SEs (NW, 4 lags).
  (b) tercile sort on r_t: mean next-week return by tercile (pooled + per coin).
  (c) long-top/short-bottom weekly portfolio: each week long the 2 coins with
      highest prior-week return, short the 2 lowest, equal weight, hold 1 week.
      Gross and net of 0.15% round-trip per leg per rebalance (turnover
      measured, not assumed: a leg that stays in the portfolio pays no new
      cost; a changed leg pays 0.15%).
  (d) vol-scaled momentum (Grobys): signal = r_t / rolling 8w std(r); same
      tercile + portfolio treatment.
  (e) power check: daily analogue (1-day return -> next-day return), n ~800
      per coin, same regressions — the daily test is the powered one; if the
      weekly test is null AND the daily test is null/negative, momentum is
      dead at every horizon we can power.
- Split: first half vs second half of weeks (stability, not leakage guard —
  no fitted parameters except OLS coefficients).
- Outlier trim variant for the portfolio: drop the single largest |weekly|
  return week (Grobys' trim) and report both.
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from common import COINS, load_closes, ols_hac

OUT = os.path.dirname(__file__)


def weekly_returns(coin):
    """Weekly log returns (%) from 1h closes, Monday-anchored weeks."""
    closes = load_closes(coin, "1h")
    # resample to weekly close: last close with timestamp in that Mon-Sun week
    wk = closes.resample("W-MON", label="left", closed="left").last()
    # W-MON labels by the Monday; require a full week (>= 100 of 168 1h bars)
    counts = closes.resample("W-MON", label="left", closed="left").size()
    wk = wk[counts >= 100]
    r = np.log(wk / wk.shift(1)) * 100.0
    return r.dropna()


def daily_returns(coin):
    closes = load_closes(coin, "1h")
    d = closes.resample("D").last()
    counts = closes.resample("D").size()
    d = d[counts >= 20]
    r = np.log(d / d.shift(1)) * 100.0
    return r.dropna()


def cum_future_regressions(r):
    """Paper-style: cumulative future k-week return on current-week return."""
    r = np.asarray(r, dtype=float)
    out = {}
    for k in [1, 2, 4, 8]:
        # future cumulative return over weeks t+1..t+k
        fut = np.array([r[i + 1:i + 1 + k].sum() if i + 1 + k <= len(r) else np.nan
                        for i in range(len(r))])
        cur = r.copy()
        m = np.isfinite(fut) & np.isfinite(cur)
        # use non-overlapping-ish: HAC with lags = k handles overlap
        res = ols_hac(cur[m], fut[m], lags=max(4, k))
        res["horizon_weeks"] = k
        out[f"k{k}"] = res
    return out


def tercile_table(r):
    r = np.asarray(r, dtype=float)
    cur, nxt = r[:-1], r[1:]
    qs = np.quantile(cur, [1 / 3, 2 / 3])
    out = []
    for i, (lo, hi) in enumerate([(-np.inf, qs[0]), (qs[0], qs[1]), (qs[1], np.inf)]):
        sel = (cur >= lo) & (cur < hi if i < 2 else cur <= hi)
        n = int(sel.sum())
        m = nxt[sel]
        se = m.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
        out.append({"tercile": i + 1, "n": n,
                    "mean_next_wk_ret_pct": float(m.mean()),
                    "se": float(se), "t_vs_0": float(m.mean() / se) if se else np.nan})
    return out


def portfolio(weekly_df, vol_scaled=False, trim_outlier=False):
    """Long top-2 / short bottom-2 by prior-week return (or vol-scaled signal).

    weekly_df: DataFrame weeks x coins of weekly returns (%).
    Returns dict with weekly portfolio returns and stats.
    """
    df = weekly_df.copy()
    if trim_outlier:
        # drop the single week with the largest |equal-weight market return|
        mkt = df.mean(axis=1)
        df = df.drop(index=mkt.abs().idxmax())
    rets = df.to_numpy(dtype=float)
    coins = list(df.columns)
    if vol_scaled:
        sig = np.full_like(rets, np.nan)
        for j in range(rets.shape[1]):
            s = pd.Series(rets[:, j])
            vol = s.rolling(8).std()
            sig[:, j] = rets[:, j] / vol.to_numpy()
    else:
        sig = rets
    port, turnover_legs = [], []
    prev_long = prev_short = None
    for t in range(1, len(df)):
        s = sig[t - 1]
        if not np.all(np.isfinite(s)):
            continue
        order = np.argsort(s)
        long_idx, short_idx = order[-2:], order[:2]
        # next-week returns
        nxt = rets[t]
        if not np.all(np.isfinite(nxt)):
            continue
        gross = 0.5 * nxt[long_idx].mean() - 0.5 * nxt[short_idx].mean()
        # Cost accounting (explicit): gross is the return on $1 of capital
        # deployed as $0.50 long total + $0.50 short total, so each of the 4
        # legs is $0.25 of capital. A changed leg = one exit + one entry =
        # one 0.15% round-trip on its $0.25 notional = 0.0375% of capital.
        cur_long, cur_short = set(long_idx), set(short_idx)
        if prev_long is None:
            changed = 4  # first week: enter all 4 legs
        else:
            changed = len(cur_long - prev_long) + len(cur_short - prev_short)
        cost = changed * 0.15 * 0.25  # percent of capital
        port.append((gross, gross - cost, changed))
        prev_long, prev_short = cur_long, cur_short
    arr = np.array(port)
    gross_wk, net_wk = arr[:, 0], arr[:, 1]
    n = len(gross_wk)
    def stats(x):
        se = x.std(ddof=1) / np.sqrt(n)
        return {"mean_wk_pct": float(x.mean()), "se": float(se),
                "t": float(x.mean() / se), "sharpe_ann": float(x.mean() / x.std(ddof=1) * np.sqrt(52)),
                "n_weeks": n}
    return {"gross": stats(gross_wk), "net_0.15pct_per_leg_change": stats(net_wk),
            "mean_legs_changed_per_week": float(arr[:, 2].mean()),
            "weekly_gross": [float(v) for v in gross_wk],
            "weekly_net": [float(v) for v in net_wk]}


def main():
    weekly = {}
    daily = {}
    for coin in COINS:
        w = weekly_returns(coin)
        d = daily_returns(coin)
        weekly[coin] = w
        daily[coin] = d
        print(f"{coin}: {len(w)} weeks {w.index[0].date()}->{w.index[-1].date()} | "
              f"{len(d)} days", flush=True)
    wdf = pd.DataFrame(weekly)
    ddf = pd.DataFrame(daily)
    print(f"pooled weeks: {len(wdf)} rows x {len(wdf.columns)} coins = "
          f"{int(wdf.notna().sum().sum())} obs; pooled days: {len(ddf)} x 6 = "
          f"{int(ddf.notna().sum().sum())} obs", flush=True)

    res = {"window": f"{wdf.index[0].date()} -> {wdf.index[-1].date()}",
           "n_weeks": len(wdf), "n_days": len(ddf)}

    # --- (a) per-coin + pooled weekly regressions, horizons 1/2/4/8w
    res["weekly_cum_regressions"] = {}
    for coin in COINS:
        res["weekly_cum_regressions"][coin] = cum_future_regressions(weekly[coin].to_numpy())
    # pooled: stack all coins (no demeaning first, then demeaned)
    pooled_r = np.concatenate([weekly[c].to_numpy() for c in COINS])
    res["weekly_cum_regressions"]["POOLED"] = cum_future_regressions(pooled_r)
    # demeaned per coin (removes coin mean return)
    pooled_dm = np.concatenate([(weekly[c] - weekly[c].mean()).to_numpy() for c in COINS])
    res["weekly_cum_regressions"]["POOLED_demeaned"] = cum_future_regressions(pooled_dm)
    # market-factor control: next-week return on own prior week + market prior week
    mkt = wdf.mean(axis=1).to_numpy()
    own_next, own_cur, mkt_cur = [], [], []
    for c in COINS:
        r = weekly[c].to_numpy()
        own_next.append(r[1:]); own_cur.append(r[:-1]); mkt_cur.append(mkt[:-1])
    own_next = np.concatenate(own_next); own_cur = np.concatenate(own_cur)
    mkt_cur = np.concatenate(mkt_cur)
    X = np.column_stack([np.ones(len(own_next)), own_cur, mkt_cur])
    beta, *_ = np.linalg.lstsq(X, own_next, rcond=None)
    resid = own_next - X @ beta
    # HAC SEs
    XtX_inv = np.linalg.inv(X.T @ X)
    S = X.T @ (X * resid[:, None] ** 2)
    for L in range(1, 5):
        wgt = 1 - L / 5
        g = (X[:-L] * resid[:-L, None]).T @ (X[L:] * resid[L:, None])
        S = S + wgt * (g + g.T)
    cov = XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    res["pooled_market_control"] = {
        "n": len(own_next), "beta_own_prior_wk": float(beta[1]),
        "se": float(se[1]), "t": float(beta[1] / se[1]),
        "beta_mkt_prior_wk": float(beta[2]), "se_mkt": float(se[2]),
        "t_mkt": float(beta[2] / se[2])}

    # --- (b) tercile sorts
    res["terciles"] = {c: tercile_table(weekly[c].to_numpy()) for c in COINS}
    res["terciles"]["POOLED"] = tercile_table(pooled_r)

    # --- (c) long-top/short-bottom portfolios
    res["portfolio_raw"] = portfolio(wdf, vol_scaled=False)
    res["portfolio_raw_trimmed"] = portfolio(wdf, vol_scaled=False, trim_outlier=True)
    res["portfolio_volscaled"] = portfolio(wdf, vol_scaled=True)
    res["portfolio_volscaled_trimmed"] = portfolio(wdf, vol_scaled=True, trim_outlier=True)

    # --- (e) daily analogue (powered test)
    res["daily_regressions"] = {}
    for coin in COINS:
        r = daily[coin].to_numpy()
        res["daily_regressions"][coin] = ols_hac(r[:-1], r[1:], lags=4)
    pooled_d = np.concatenate([daily[c].to_numpy() for c in COINS])
    res["daily_regressions"]["POOLED"] = ols_hac(pooled_d[:-1], pooled_d[1:], lags=4)
    # daily terciles pooled
    res["daily_terciles_pooled"] = tercile_table(pooled_d)

    # --- split-half stability (weekly 1w regression)
    half = len(wdf) // 2
    for name, sl in [("first_half_weeks", slice(0, half)), ("second_half_weeks", slice(half, None))]:
        pr = np.concatenate([weekly[c].to_numpy()[sl] for c in COINS])
        res[f"weekly_1w_{name}"] = ols_hac(pr[:-1], pr[1:], lags=4)

    with open(os.path.join(OUT, "weekly_momentum_results.json"), "w") as f:
        json.dump(res, f, indent=2)
    # headline prints
    p1 = res["weekly_cum_regressions"]["POOLED"]["k1"]
    print(f"POOLED weekly 1w: beta={p1['beta']:+.3f} se={p1['se_beta']:.3f} t={p1['t_beta']:+.2f} R2={p1['r2']:.4f} n={p1['n']}", flush=True)
    mc = res["pooled_market_control"]
    print(f"POOLED market-control: beta_own={mc['beta_own_prior_wk']:+.3f} (t={mc['t']:+.2f}) beta_mkt={mc['beta_mkt_prior_wk']:+.3f} (t={mc['t_mkt']:+.2f})", flush=True)
    pf = res["portfolio_raw"]
    print(f"PORTFOLIO raw: gross {pf['gross']['mean_wk_pct']:+.3f}%/wk (t={pf['gross']['t']:+.2f}) net {pf['net_0.15pct_per_leg_change']['mean_wk_pct']:+.3f}%/wk (t={pf['net_0.15pct_per_leg_change']['t']:+.2f}) legs_changed/wk={pf['mean_legs_changed_per_week']:.2f}", flush=True)
    pfv = res["portfolio_volscaled"]
    print(f"PORTFOLIO vol-scaled: gross {pfv['gross']['mean_wk_pct']:+.3f}%/wk (t={pfv['gross']['t']:+.2f}) net {pfv['net_0.15pct_per_leg_change']['mean_wk_pct']:+.3f}%/wk", flush=True)
    dp = res["daily_regressions"]["POOLED"]
    print(f"POOLED daily 1d: beta={dp['beta']:+.3f} se={dp['se_beta']:.3f} t={dp['t_beta']:+.2f} R2={dp['r2']:.4f} n={dp['n']}", flush=True)
    print("saved weekly_momentum_results.json")


if __name__ == "__main__":
    main()
