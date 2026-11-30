"""DECISION TEST: HAR-sigma stop vs v10 vol-scaled stop (test-4 design).

Fixed before running:
- Entry: 1h close above prior 20-period high (LONG) / below prior 20-period low
  (SHORT). Entry price = signal candle close. No dedup (same as test 4).
- Outcome window: next 24 1h candles. Adverse excursion from wicks.
  Survival = excursion < SL distance.
- R-race: TP at +1.0R / +1.5R / +2.5R vs SL at -1R; same-candle rule: stop
  checked first (matches the confidence-sweep convention). EV at 1.5R =
  1.5*p - (1-p) in R units.
- v3 = max(1.5*ATR(14h), p90 adverse 1h wick 72h + 0.5*ATR), floor 0.5%.
  Exact scanner formulas; ATR = Wilder's, p90 wick = (close-low)/close LONG,
  (high-close)/close SHORT, index min(len-1, int(0.90*len)).
- v10 = v3 * vol_factor, vol_factor = clip(max(own_ratio, market_ratio), 1.0, 2.5),
  market_ratio = mean of BTC/ETH/BNB own ratios. Imported from gate_scan.py.
  NO round-number nudge, NO v9 OB stop in this test (pure vol-scaling vs HAR-sigma).
- HAR stop = k * sigma_hat_HAR(entry UTC day). sigma_hat is the HAR forecast dated
  the entry's day (made at the previous UTC midnight from data through the prior
  day) — available at any hour of that day, no leakage.
- k CALIBRATION (clean OOS): first 60 OOS days (2026-02-06 -> 2026-04-06): k chosen
  so median(SL_HAR) = median(SL_v10) across calibration entries, pooled 6 coins.
  Frozen; EVALUATION on remaining OOS days (2026-04-07 -> 2026-11-25).
- Also: k-grid survival on evaluation days, fixed-distance survival (1/1.5/2/2.5%)
  for reference, and the >=3%-move hit-rate test (top-quartile HAR forecast-sigma
  days vs base rate, Wilson 95% CI).
"""
import os, sys, json
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner"))
from gate_scan import vol_ratio, vol_factor  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
MAJORS = ["BTC", "ETH", "BNB"]
OOS_START = pd.Timestamp("2026-02-06")
CAL_END = pd.Timestamp("2026-04-06")


def load_1h(coin):
    from load_rv import load_bars
    df = load_bars(coin, "1h")
    df = df.set_index("ts").sort_index()
    return df


def atr_pct(h, l, c, price, period=14):
    trs = []
    for i in range(1, len(h)):
        trs.append(max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])))
    if not trs:
        return 0.0
    a = sum(trs[-period:]) / min(period, len(trs))
    return a / price * 100 if price else 0.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)


def build_entries(coin, bars, har_fc, market_ratios):
    """Return DataFrame of breakout entries with all stop distances."""
    h = bars["high"].values; l = bars["low"].values; c = bars["close"].values
    ts = bars.index
    rows = []
    for i in range(720, len(bars) - 24):
        hi20 = h[i - 20:i].max(); lo20 = l[i - 20:i].min()
        entry = c[i]
        if c[i] > hi20:
            side = 1
        elif c[i] < lo20:
            side = -1
        else:
            continue
        # v3
        a = atr_pct(h[i - 30:i + 1], l[i - 30:i + 1], c[i - 30:i + 1], entry)
        if side == -1:
            wicks = sorted((h[j] - c[j]) / c[j] * 100 for j in range(i - 72, i))
        else:
            wicks = sorted((c[j] - l[j]) / c[j] * 100 for j in range(i - 72, i))
        p90 = wicks[min(len(wicks) - 1, int(0.90 * len(wicks)))] if wicks else 0.0
        sl_v3 = max(1.5 * a, p90 + 0.5 * a, 0.5)
        # v10
        own = vol_ratio([float(x) for x in c[max(0, i - 721):i + 1]])
        mkt = market_ratios.get(ts[i])
        vf = vol_factor(own, mkt)
        sl_v10 = sl_v3 * vf
        # HAR forecast for this UTC day (forecast dated `day`, made at prev midnight)
        day = ts[i].normalize().tz_localize(None)
        sig = har_fc.get(day)
        if sig is None or np.isnan(sig):
            continue
        # outcome over next 24 candles
        nxt_h, nxt_l = h[i + 1:i + 25], l[i + 1:i + 25]
        if side == 1:
            adv = (entry - nxt_l.min()) / entry * 100
            up = (nxt_h.max() - entry) / entry * 100
        else:
            adv = (nxt_h.max() - entry) / entry * 100
            up = (entry - nxt_l.min()) / entry * 100
        rows.append({
            "ts": ts[i], "date": day, "side": side, "entry": entry,
            "sl_v3": sl_v3, "sl_v10": sl_v10, "vol_factor": vf,
            "sigma_har": sig, "adv": adv, "fav": up,
            # per-candle extremes for the R-race (stop checked first within a candle)
            "adv_path": None, "fav_path": None,
        })
        # store paths for the race (recompute cheaply below from bars instead)
        rows[-1]["_i"] = i
    return pd.DataFrame(rows)


def race(df, bars, r_tp, sl_col):
    """Hit rate of +r_tp*R before -1R over the next 24 candles (stop first in-candle)."""
    h = bars["high"].values; l = bars["low"].values
    hits, n = 0, 0
    for _, row in df.iterrows():
        i = int(row["_i"]); entry = row["entry"]; side = int(row["side"])
        R = row[sl_col] / 100.0
        hit = False
        for j in range(i + 1, i + 25):
            if side == 1:
                sl_hit = l[j] <= entry * (1 - R)
                tp_hit = h[j] >= entry * (1 + r_tp * R)
            else:
                sl_hit = h[j] >= entry * (1 + R)
                tp_hit = l[j] <= entry * (1 - r_tp * R)
            if sl_hit:
                break
            if tp_hit:
                hit = True
                break
        hits += int(hit); n += 1
    return hits / n if n else float("nan"), n


def summarise(df, label):
    out = {"label": label, "n": len(df)}
    for col in ["sl_v3", "sl_v10", "sl_har"]:
        if col not in df:
            continue
        surv = (df["adv"] < df[col]).mean()
        lo, hi = wilson(int((df["adv"] < df[col]).sum()), len(df))
        out[f"surv_{col}"] = (float(surv), (float(lo), float(hi)))
        out[f"med_{col}"] = float(df[col].median())
    return out


if __name__ == "__main__":
    # load bars + HAR forecasts
    bars = {c: load_1h(c) for c in COINS}
    har_fc = {}
    for c in COINS:
        f = pd.read_csv(os.path.join(HERE, f"har_forecasts_{c}.csv"), parse_dates=["date"])
        har_fc[c] = dict(zip(f["date"].dt.tz_localize(None).dt.normalize(), f["har"]))
    # market ratios per timestamp (BTC/ETH/BNB own ratios, aligned on 1h grid)
    closes = {c: bars[c]["close"].values for c in COINS}
    idx = bars["BTC"].index
    market_ratios = {}
    # compute own ratio series per major once (rolling via the imported function is
    # O(n*722); use pandas rolling equivalent: mean|simple ret| 24h / median 720h)
    ratio_series = {}
    for c in MAJORS:
        cl = bars[c]["close"]
        r = cl.pct_change().abs()
        ratio_series[c] = r.rolling(24).mean() / r.rolling(720).median()
    mkt = pd.concat([ratio_series[c] for c in MAJORS], axis=1).mean(axis=1)
    market_ratios = dict(zip(idx, mkt.values))

    all_entries = {}
    for c in COINS:
        df = build_entries(c, bars[c], har_fc[c], market_ratios)
        df["coin"] = c
        all_entries[c] = df
        print(f"{c}: {len(df)} entries "
              f"({df['date'].min().date()} -> {df['date'].max().date()})")
        df.to_csv(os.path.join(HERE, f"stop_entries_{c}.csv"), index=False)

    pooled = pd.concat(all_entries.values(), ignore_index=True)
    cal = pooled[pooled["date"] <= CAL_END]
    ev = pooled[pooled["date"] > CAL_END]
    print(f"\nCalibration entries (<= {CAL_END.date()}): n={len(cal)}")
    k = float(cal["sl_v10"].median() / cal["sigma_har"].median())
    print(f"k = median(sl_v10)/median(sigma_har) = {cal['sl_v10'].median():.3f} / "
          f"{cal['sigma_har'].median():.3f} = {k:.3f}")
    pooled["sl_har"] = k * pooled["sigma_har"]
    ev = pooled[pooled["date"] > CAL_END].copy()
    cal = pooled[pooled["date"] <= CAL_END].copy()

    print(f"\nEVALUATION (>{CAL_END.date()}): n={len(ev)}")
    for c in COINS + ["POOLED"]:
        d = ev if c == "POOLED" else ev[ev["coin"] == c]
        s = summarise(d, c)
        print(f"  {c:6s} n={s['n']:4d} | v3 surv {s['surv_sl_v3'][0]:.3f} "
              f"[{s['surv_sl_v3'][1][0]:.3f},{s['surv_sl_v3'][1][1]:.3f}] med {s['med_sl_v3']:.2f}% | "
              f"v10 surv {s['surv_sl_v10'][0]:.3f} [{s['surv_sl_v10'][1][0]:.3f},{s['surv_sl_v10'][1][1]:.3f}] med {s['med_sl_v10']:.2f}% | "
              f"HAR(k={k:.2f}) surv {s['surv_sl_har'][0]:.3f} [{s['surv_sl_har'][1][0]:.3f},{s['surv_sl_har'][1][1]:.3f}] med {s['med_sl_har']:.2f}%")

    print("\nR-multiple race (evaluation days, TP1=1.5R, EV=1.5p-(1-p)):")
    for c in COINS + ["POOLED"]:
        if c == "POOLED":
            d = ev
            b = None
        else:
            d = all_entries[c]; d = d[d["date"] > CAL_END].copy(); d["sl_har"] = k * d["sigma_har"]
            b = bars[c]
        line = f"  {c:6s} n={len(d):4d} | "
        for col, bb in [("sl_v3", b), ("sl_v10", b), ("sl_har", b)]:
            # race needs per-coin bars; pooled handled by concatenating per-coin results
            pass
        print(line, end="")
        if c == "POOLED":
            # aggregate per-coin races
            agg = {}
            for col in ["sl_v3", "sl_v10", "sl_har"]:
                hits = ns = 0
                for cc in COINS:
                    dd = all_entries[cc]; dd = dd[dd["date"] > CAL_END].copy()
                    dd["sl_har"] = k * dd["sigma_har"]
                    p, n = race(dd, bars[cc], 1.5, col)
                    hits += p * n; ns += n
                p = hits / ns
                agg[col] = p
                print(f"{col} 1.5R {p:.3f} EV {1.5*p-(1-p):+.3f} | ", end="")
            print()
        else:
            for col in ["sl_v3", "sl_v10", "sl_har"]:
                p, n = race(d, b, 1.5, col)
                print(f"{col} 1.5R {p:.3f} EV {1.5*p-(1-p):+.3f} | ", end="")
            print()

    print("\nk-grid survival (evaluation days, pooled):")
    for kk in [1.0, 1.5, 2.0, 2.5, 3.0]:
        sl = kk * ev["sigma_har"]
        surv = (ev["adv"] < sl).mean()
        print(f"  k={kk:.1f} med stop {sl.median():.2f}% survival {surv:.3f} (n={len(ev)})")
    print("\nFixed-distance survival (evaluation days, pooled, for reference):")
    for dist in [1.0, 1.5, 2.0, 2.5]:
        print(f"  {dist:.1f}% stop survival {(ev['adv'] < dist).mean():.3f}")

    # >=3% move hit-rate test
    print("\nP(|next-day close-to-close move| >= 3%) on top-quartile HAR forecast-sigma days:")
    for c in COINS + ["POOLED"]:
        if c == "POOLED":
            frames = []
            for cc in COINS:
                f = pd.read_csv(os.path.join(HERE, f"har_forecasts_{cc}.csv"), parse_dates=["date"])
                d = pd.read_csv(os.path.join(HERE, f"daily_{cc}.csv"), index_col=0, parse_dates=True)
                f["ret_next"] = d["ret"].reindex(f["date"]).values
                frames.append(f)
            f = pd.concat(frames)
        else:
            f = pd.read_csv(os.path.join(HERE, f"har_forecasts_{c}.csv"), parse_dates=["date"])
            d = pd.read_csv(os.path.join(HERE, f"daily_{c}.csv"), index_col=0, parse_dates=True)
            f["ret_next"] = d["ret"].reindex(f["date"]).values
        f = f.dropna(subset=["ret_next"])
        base = (f["ret_next"].abs() >= 3).mean()
        q = f["har"].quantile(0.75)
        top = f[f["har"] >= q]
        hit = (top["ret_next"].abs() >= 3).mean()
        lo, hi = wilson(int((top["ret_next"].abs() >= 3).sum()), len(top))
        print(f"  {c:6s} base {base:.3f} (n={len(f)}) | top-quartile forecast {hit:.3f} "
              f"[{lo:.3f},{hi:.3f}] (n={len(top)})")

    json.dump({"k": k, "n_cal": int(len(cal)), "n_eval": int(len(ev))},
              open(os.path.join(HERE, "stop_test_k.json"), "w"), indent=2)
