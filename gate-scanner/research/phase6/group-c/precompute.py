#!/usr/bin/env python3
"""Phase 6 group C — shared precompute (paper trade only).

Builds once, caches to disk, reused by N1-N6:
  per coin: 1h OHLCV (npz), scanner-10 hourly features (npz),
            multi-TF 27 features on 1h grid (npz),
            MDPI 37 features honest as-of join on 1h grid (npz),
            Log-HAR 250d daily sigma forecasts (npz),
            S4 channel breakouts (json),
  plus: slot grid (WIB dates -> UTC slot ms -> per-coin entry bar idx).

Slot rule (stated adaptation): slots 04:15/13:15/21:00 WIB =
21:15/06:15/14:00 UTC. Entry bar = last 1h bar whose CLOSE time is
<= slot time (21:00 / 06:00 / 13:00 UTC bars; for the 14:00 UTC slot
the 13:00-14:00 bar closes exactly at 14:00 and counts as closed).
Entry price = that bar's close. Exits run over the next 24 1h bars.

Run: ~/workspace/gate-scanner/venv/bin/python precompute.py [--coins BTC,ETH]
"""
import argparse, glob, io, json, math, os, sys, time, zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/mdpi-pipeline")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/har-rv")
import features as mdpi_f  # noqa: E402  (indicators, asof_join, load_klines, resample_tf)

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
DATA = "/home/hatch/workspace/gate-scanner/research/data"
UTC = timezone.utc
WIB = timezone(timedelta(hours=7))

COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
         "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
         "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
SIX = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
START = datetime(2025, 7, 1, tzinfo=UTC)
LAST_SLOT_WIB_DATE = datetime(2026, 11, 24, tzinfo=WIB).date()
FIRST_SLOT_WIB_DATE = datetime(2025, 7, 1, tzinfo=WIB).date()


def log(*a):
    print(*a, flush=True)


def ms(dt):
    return int(dt.timestamp() * 1000)


# ------------------------------------------------------------------ loaders
def load_1h(coin):
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines1h")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                first = txt.readline()
                has_header = not first.split(",")[0].strip().lstrip("-").isdigit()
                lines = ([first] if not has_header else []) + txt.readlines()
                for line in lines:
                    p = line.strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10**14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[5]))
    ts = sorted(rows)
    a = np.array([rows[t] for t in ts], dtype=np.float64)
    return {"t": np.array(ts, dtype=np.int64), "o": a[:, 0], "h": a[:, 1],
            "l": a[:, 2], "c": a[:, 3], "v": a[:, 4]}


# ------------------------------------------------------- scanner 10 features
def hourly_features(d):
    """Same 17 columns as Phase 2 bakeoff.hourly_features (Wilder RSI14,
    Wilder ATR14). Returns DataFrame indexed by 1h bar position."""
    c = pd.Series(d["c"]); h = pd.Series(d["h"]); l = pd.Series(d["l"])
    v = pd.Series(d["v"])
    delta = c.diff()
    gain = delta.clip(lower=0); loss = -delta.clip(upper=0)
    ag = gain.ewm(alpha=1 / 14, adjust=False).mean()
    al = loss.ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + ag / al.replace(0, np.nan))
    tr = pd.concat([(h - l), (h - c.shift(1)).abs(),
                    (l - c.shift(1)).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean()
    atr_pct = atr / c * 100
    mom24 = c / c.shift(24) - 1; mom72 = c / c.shift(72) - 1
    hi24 = h.rolling(24).max(); lo24 = l.rolling(24).min()
    dist_hi = c / hi24 - 1; dist_lo = c / lo24 - 1
    ret5 = c / c.shift(5) - 1; ret1 = c / c.shift(1) - 1
    vol_ratio = v / v.rolling(20).mean()
    atr_ratio = atr / atr.rolling(30).mean()
    ret3 = c / c.shift(72) - 1; ret7 = c / c.shift(168) - 1
    ret30 = c / c.shift(720) - 1
    ma7 = c / c.rolling(168).mean() - 1; ma30 = c / c.rolling(720).mean() - 1
    dlogvol = np.log(v.replace(0, np.nan)).diff()
    ret24 = c / c.shift(24) - 1
    return pd.DataFrame({"rsi": rsi, "atr_pct": atr_pct, "mom24": mom24,
                         "mom72": mom72, "dist_hi": dist_hi, "dist_lo": dist_lo,
                         "ret5": ret5, "ret1": ret1, "vol_ratio": vol_ratio,
                         "atr_ratio": atr_ratio, "ret3": ret3, "ret7": ret7,
                         "ret30": ret30, "ma7": ma7, "ma30": ma30,
                         "dlogvol": dlogvol, "ret24": ret24})


FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo",
           "ret5", "ret1", "vol_ratio", "atr_ratio"]


# ------------------------------------------------------- multi-TF 27 features
def wilder_rsi(close, n=14):
    d = close.diff()
    gain = d.clip(lower=0); loss = (-d).clip(lower=0)
    ag = gain.ewm(alpha=1 / n, adjust=False).mean()
    al = loss.ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + ag / al)


def atr_wilder(close, high, low, n=14):
    prev = close.shift(1)
    tr = pd.concat([high - low, (high - prev).abs(),
                    (low - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def tf_features(df, prefix):
    """Verbatim from ml-multitimeframe/btc/train_btc.py."""
    close, high, low, vol = df["close"], df["high"], df["low"], df["volume"]
    sma20 = close.rolling(20).mean()
    sd20 = close.rolling(20).std()
    a = atr_wilder(close, high, low, 14)
    atr_c = a / close
    ret = close / close.shift(1) - 1
    feats = pd.DataFrame(index=df.index)
    feats[f"{prefix}_mom6"] = close / close.shift(6) - 1
    feats[f"{prefix}_mom24"] = close / close.shift(24) - 1
    feats[f"{prefix}_rsi14"] = wilder_rsi(close, 14)
    feats[f"{prefix}_pctb"] = (close - (sma20 - 2 * sd20)) / (
        (sma20 + 2 * sd20) - (sma20 - 2 * sd20))
    feats[f"{prefix}_atr_ratio"] = atr_c / atr_c.rolling(30).median()
    sma50 = close.rolling(50).mean()
    feats[f"{prefix}_dist_ma"] = (close - sma50) / sma50
    feats[f"{prefix}_vol_ratio"] = vol / vol.rolling(30).median()
    feats[f"{prefix}_vol_regime"] = (ret.abs().rolling(24).mean() /
                                     ret.abs().rolling(180).median())
    feats[f"{prefix}_ret1"] = ret
    feats["close_time"] = df["close_time"]
    return feats


MTF_COLS = [f"{p}_{f}" for p in ("m15", "h1", "h4") for f in
            ("mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
             "vol_ratio", "vol_regime", "ret1")]


def build_mtf(coin):
    dfs = {}
    for tf, d in [("15m", f"{coin.lower()}_klines15"),
                  ("1h", f"{coin.lower()}_klines1h"),
                  ("4h", f"{coin.lower()}_klines4h")]:
        dfs[tf] = mdpi_f.load_klines(coin, tf)
    grid = pd.DataFrame({"close_time": dfs["1h"]["close_time"]})
    grid = grid.sort_values("close_time").reset_index(drop=True)
    for tf, prefix in [("15m", "m15"), ("1h", "h1"), ("4h", "h4")]:
        f = tf_features(dfs[tf], prefix).sort_values("close_time")
        grid = pd.merge_asof(grid.sort_values("close_time"), f,
                             on="close_time", direction="backward")
    close_1h = dfs["1h"][["close_time", "close"]].rename(
        columns={"close": "close_1h"})
    grid = grid.merge(close_1h, on="close_time", how="left")
    X = grid[MTF_COLS].to_numpy(dtype=np.float32)
    times = (pd.to_datetime(grid["close_time"], utc=True).to_numpy()
             .astype("datetime64[ms]").astype(np.int64))
    return {"times_ms": times,
            "close": grid["close_1h"].to_numpy(dtype=np.float32),
            "X": X, "cols": MTF_COLS}


# ------------------------------------------------------- MDPI 37 features (lean honest only)
MDPI_COLS = [f"{k}_{c}" for k in ("15m", "4h", "1d", "3d") for c in
             ("rsi", "stoch_rsi", "pct_b", "bandwidth", "adx", "di_diff",
              "ema20", "ema50", "atr")] + ["m15_vol_ratio"]


def build_mdpi(coin):
    df1h = mdpi_f.load_klines(coin, "1h")
    df15 = mdpi_f.load_klines(coin, "15m")
    df4h = mdpi_f.load_klines(coin, "4h")
    df1d = mdpi_f.resample_tf(df1h, "1D")
    df3d = mdpi_f.resample_tf(df1h, "3D")
    tf_frames = {"15m": df15, "4h": df4h, "1d": df1d, "3d": df3d}
    grid = df1h["close_time"]
    n = len(df1h)
    X = pd.DataFrame()
    for key in ("15m", "4h", "1d", "3d"):
        ind = mdpi_f.indicators(tf_frames[key])
        cols = ["rsi", "stoch_rsi", "pct_b", "bandwidth", "adx", "di_diff",
                "ema20", "ema50", "atr"]
        f = mdpi_f.asof_join(grid, ind.assign(
            close_time=tf_frames[key]["close_time"]), "close_time", cols)
        for c in cols:
            X[f"{key}_{c}"] = f[c]
    vol15 = mdpi_f.indicators(df15)[["vol_ratio"]]
    vol15_h = mdpi_f.asof_join(grid, vol15.assign(
        close_time=df15["close_time"]), "close_time", ["vol_ratio"])
    X["m15_vol_ratio"] = vol15_h["vol_ratio"]
    close = df1h["close"].to_numpy(dtype=np.float64)
    ret24 = np.full(n, np.nan)
    ret24[:-24] = close[24:] / close[:-24] - 1
    y24 = (ret24 > 0).astype(np.int8)
    valid = X.notna().all(axis=1).to_numpy()
    first = int(np.argmax(valid))
    idx = np.arange(first, n - 24)
    times = (pd.to_datetime(grid.iloc[idx], utc=True).to_numpy()
             .astype("datetime64[ms]").astype(np.int64))
    return {"times_ms": times,
            "close": close[idx].astype(np.float32),
            "X": X.iloc[idx].to_numpy(dtype=np.float32),
            "y24": y24[idx], "ret24": ret24[idx].astype(np.float32),
            "warmup_first": str(grid.iloc[first]), "cols": MDPI_COLS,
            "n_1h": n}


def mdpi_join_check(coin):
    """Spot-check the as-of join on one coin: 4h RSI at a fixed timestamp
    must equal the indicator computed from 4h bars closing <= t."""
    df4h = mdpi_f.load_klines(coin, "4h")
    ind = mdpi_f.indicators(df4h)
    t0 = pd.Timestamp("2026-01-15 12:00", tz="UTC")
    sub = ind[df4h["close_time"] <= t0]
    # indicators() already returns rsi scaled to 0-1; do NOT divide again.
    expect = float(sub["rsi"].iloc[-1])
    fr = np.load(os.path.join(CACHE, f"mdpi_{coin}.npz"), allow_pickle=True)
    times = fr["times_ms"]
    j = int(np.searchsorted(times, int(t0.timestamp() * 1000)))
    got = float(fr["X"][j, MDPI_COLS.index("4h_rsi")])
    log(f"  MDPI join check {coin} @ {t0}: frame 4h_rsi={got:.6f} "
        f"recomputed={expect:.6f} diff={abs(got - expect):.2e}")
    assert abs(got - expect) < 1e-5, "MDPI as-of join mismatch!"
    return True


# ------------------------------------------------------- HAR daily RV + Log-HAR
COLS12 = ["open_time", "open", "high", "low", "close", "volume",
          "close_time", "quote_volume", "trades", "taker_buy_base",
          "taker_buy_quote", "ignore"]


def load_bars_15m(coin):
    frames = []
    for f in sorted(glob.glob(os.path.join(
            DATA, f"{coin.lower()}_klines15", "*.zip"))):
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(z.read(name)), header=None,
                                 names=COLS12)
                if df["open_time"].median() > 1e14:
                    df["open_time"] = (df["open_time"] // 1000).astype("int64")
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(subset="open_time").sort_values("open_time")
    df["ts"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    return df[["ts", "close", "volume"]]


def daily_rv15(coin):
    df = load_bars_15m(coin).copy()
    df["date"] = df["ts"].dt.date
    df["lr"] = np.log(df["close"] / df["close"].shift(1))
    df["prev_date"] = df["date"].shift(1)
    df.loc[df["date"] != df["prev_date"], "lr"] = np.nan
    g = df.groupby("date")
    out = pd.DataFrame({"n_bars": g.size(),
                        "rv_var": g["lr"].apply(lambda s: np.nansum(s ** 2)),
                        "close": g["close"].last()})
    out = out[out["n_bars"] >= 90]
    out["rv"] = np.sqrt(out["rv_var"]) * 100.0
    out.index = pd.to_datetime(out.index)
    return out["rv"]


def loghar_forecasts(coin, window=250):
    """Mirror har-rv/har.py run_coin Log-HAR with WINDOW=250 (the spec's
    validated robustness variant; 500d cannot start by 1 Jul 2025).
    Forecast for day D uses design rows up to day D-1 (made at previous
    midnight). Returns (dates, sigma_hat) for forecast days."""
    rv = daily_rv15(coin)
    dates = rv.index
    r = rv.to_numpy(dtype=float)
    n = len(r)
    X = pd.DataFrame({"rv_d": r,
                      "rv_w": pd.Series(r).rolling(5).mean().to_numpy(),
                      "rv_m": pd.Series(r).rolling(22).mean().to_numpy()})
    y = pd.Series(r).shift(-1).to_numpy()  # y[i] = RV[i+1]
    start = window + 22
    fdates, fc = [], []
    for t in range(start, n - 1):
        Xtr = X.iloc[t - window:t].to_numpy(dtype=float)
        ytr = y[t - window:t]
        ok = ~np.isnan(Xtr).any(axis=1) & ~np.isnan(ytr)
        Xtr, ytr = Xtr[ok], ytr[ok]
        if len(Xtr) < 100:
            continue
        lXtr = np.log(np.maximum(Xtr, 1e-6))
        lytr = np.log(np.maximum(ytr, 1e-6))
        Xd = np.column_stack([np.ones(len(lXtr)), lXtr])
        beta, *_ = np.linalg.lstsq(Xd, lytr, rcond=None)
        xt = X.iloc[t].to_numpy(dtype=float)
        if np.isnan(xt).any():
            continue
        f = float(np.exp(np.dot(np.r_[1.0, np.log(np.maximum(xt, 1e-6))], beta)))
        fdates.append(dates[t + 1])
        fc.append(max(f, 0.05))
    return fdates, np.array(fc, dtype=float), dates[0], dates[-1]


# ------------------------------------------------------- S4 breakouts
def build_s4(coin, d1h):
    import channel_test as ct
    df = pd.DataFrame({"o": d1h["o"], "h": d1h["h"], "l": d1h["l"],
                       "c": d1h["c"], "v": d1h["v"]})
    _ch, _tch, bos = ct.detect(df, "1h")
    out = []
    for bo in bos:
        out.append({"bar": int(bo["bar"]), "dir": int(bo["dir"]),
                    "ts_ms": int(d1h["t"][int(bo["bar"])])})
    return out


def hourly_atr14(d1h):
    h = pd.Series(d1h["h"]); l = pd.Series(d1h["l"]); c = pd.Series(d1h["c"])
    tr = pd.concat([(h - l), (h - c.shift(1)).abs(),
                    (l - c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()


# ------------------------------------------------------- slot grid
def build_slots(d1h_by_coin):
    """Slots per WIB date 2025-07-01..2026-11-24: (slot_ms_utc, {coin: entry_idx}).
    Entry bar = last 1h bar with close_time <= slot."""
    slots = []
    d = FIRST_SLOT_WIB_DATE
    close_ms = {c: d1h_by_coin[c]["t"] + 3600000 for c in COINS}
    while d <= LAST_SLOT_WIB_DATE:
        for hh, mm in ((4, 15), (13, 15), (21, 0)):
            slot_wib = datetime(d.year, d.month, d.day, hh, mm, tzinfo=WIB)
            slot_ms = ms(slot_wib.astimezone(UTC))
            ent = {}
            for c in COINS:
                j = int(np.searchsorted(close_ms[c], slot_ms, side="right")) - 1
                ent[c] = j
            slots.append({"slot_ms": slot_ms,
                          "slot_wib": slot_wib.isoformat(), "entry": ent})
        d += timedelta(days=1)
    return slots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", default=",".join(COINS))
    ap.add_argument("--skip-mdpi-check", action="store_true")
    args = ap.parse_args()
    coins = args.coins.split(",") if args.coins else COINS
    os.makedirs(CACHE, exist_ok=True)
    t00 = time.time()
    H1 = {}
    for coin in coins:
        t0 = time.time()
        d1h = load_1h(coin)
        H1[coin] = d1h
        np.savez_compressed(os.path.join(CACHE, f"h1_{coin}.npz"),
                            t=d1h["t"], o=d1h["o"], h=d1h["h"], l=d1h["l"],
                            c=d1h["c"], v=d1h["v"])
        log(f"{coin}: 1h {len(d1h['t'])} bars "
            f"{datetime.fromtimestamp(d1h['t'][0]/1000, UTC):%Y-%m-%d} -> "
            f"{datetime.fromtimestamp(d1h['t'][-1]/1000, UTC):%Y-%m-%d %H:%M} "
            f"({time.time()-t0:.0f}s)")
        # scanner-10 hourly features
        F = hourly_features(d1h)
        np.savez_compressed(os.path.join(CACHE, f"feat10_{coin}.npz"),
                            X10=F[FEATS10].to_numpy(dtype=np.float32),
                            atr_pct=F["atr_pct"].to_numpy(dtype=np.float32),
                            mom24=F["mom24"].to_numpy(dtype=np.float32),
                            cols=np.array(FEATS10))
        # multi-TF 27
        mtf = build_mtf(coin)
        np.savez_compressed(os.path.join(CACHE, f"mtf_{coin}.npz"),
                            times_ms=mtf["times_ms"], close=mtf["close"],
                            X=mtf["X"])
        log(f"  {coin}: mtf rows={len(mtf['times_ms'])} "
            f"first={datetime.fromtimestamp(mtf['times_ms'][0]/1000, UTC):%Y-%m-%d} "
            f"nan_rows={int(np.isnan(mtf['X']).any(axis=1).sum())}")
        # MDPI 37 (lean honest only)
        md = build_mdpi(coin)
        np.savez_compressed(os.path.join(CACHE, f"mdpi_{coin}.npz"),
                            times_ms=md["times_ms"], close=md["close"],
                            X=md["X"], y24=md["y24"], ret24=md["ret24"])
        log(f"  {coin}: mdpi rows={len(md['times_ms'])} warmup={md['warmup_first']} "
            f"y24_pos={float(md['y24'].mean()):.3f}")
        # HAR Log-HAR 250d
        fdates, fc, d0, d1 = loghar_forecasts(coin)
        np.savez_compressed(os.path.join(CACHE, f"har_{coin}.npz"),
                            dates=np.array([int(x.timestamp()) for x in fdates]),
                            sigma=np.array(fc, dtype=np.float32))
        log(f"  {coin}: HAR forecasts n={len(fc)} "
            f"{fdates[0].date() if fdates else None} -> "
            f"{fdates[-1].date() if fdates else None} "
            f"(daily RV {d0.date()} -> {d1.date()})")
        # S4 breakouts + ATR14
        bos = build_s4(coin, d1h)
        atr = hourly_atr14(d1h)
        np.savez_compressed(os.path.join(CACHE, f"s4_{coin}.npz"),
                            atr14=atr.astype(np.float32))
        with open(os.path.join(CACHE, f"s4_{coin}.json"), "w") as fh:
            json.dump(bos, fh)
        inw = sum(1 for b in bos if ms(START) <= b["ts_ms"] <= ms(
            datetime(2026, 11, 24, 14, 0, tzinfo=UTC)))
        log(f"  {coin}: S4 breakouts={len(bos)} in-window={inw} "
            f"({time.time()-t0:.0f}s total)")
        del H1[coin]
    if set(coins) == set(COINS):
        # slot grid needs all coins' 1h timestamps
        H1all = {}
        for coin in COINS:
            z = np.load(os.path.join(CACHE, f"h1_{coin}.npz"))
            H1all[coin] = {"t": z["t"]}
        slots = build_slots(H1all)
        with open(os.path.join(CACHE, "slots.json"), "w") as fh:
            json.dump(slots, fh)
        log(f"slots: {len(slots)} (3/day x "
            f"{(LAST_SLOT_WIB_DATE - FIRST_SLOT_WIB_DATE).days + 1} days)")
        # verify entry bars land on the expected UTC hours
        from collections import Counter
        hrs = Counter()
        for s in slots:
            for c in ("BTC", "ETH"):
                j = s["entry"][c]
                ct = H1all[c]["t"][j] + 3600000
                hrs[datetime.fromtimestamp(ct / 1000, UTC).hour] += 1
        log(f"entry-bar close hours (BTC/ETH): {dict(hrs)}")
    if not args.skip_mdpi_check and "BTC" in coins:
        mdpi_join_check("BTC")
    log(f"precompute done in {time.time()-t00:.0f}s")


if __name__ == "__main__":
    main()
