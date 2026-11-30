"""Load klines zips -> daily RV (15m and 1h), daily log-volume, daily close-to-close returns.

UTC calendar days. RV_t = sqrt(sum of squared intraday log-returns within day t).
Require >=90/96 15m bars or >=22/24 1h bars, else the day is dropped (NaN).
Volume = sum of base-asset volume within the day (log).
"""
import glob, zipfile, io, os
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
COLS = ["open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_volume", "trades",
        "taker_buy_base", "taker_buy_quote", "ignore"]


def load_bars(coin, interval):
    pattern = os.path.join(DATA, f"{coin.lower()}_klines{interval}", "*.zip")
    files = sorted(glob.glob(pattern))
    frames = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(z.read(name)), header=None, names=COLS)
                # per-file unit: some zips store open_time in MICROseconds (16 digits)
                if df["open_time"].median() > 1e14:
                    df["open_time"] = (df["open_time"] // 1000).astype("int64")
                frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(subset="open_time").sort_values("open_time")
    df["ts"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    return df[["ts", "open", "high", "low", "close", "volume", "taker_buy_base"]]


def daily_rv(df, bars_per_day, min_bars):
    """Daily RV from intraday log returns. Returns DataFrame indexed by UTC date."""
    df = df.copy()
    df["date"] = df["ts"].dt.date
    df["lr"] = np.log(df["close"] / df["close"].shift(1))
    # drop the return that crosses a day boundary (first bar of each day uses prev day close)
    df["prev_date"] = df["date"].shift(1)
    df.loc[df["date"] != df["prev_date"], "lr"] = np.nan
    g = df.groupby("date")
    out = pd.DataFrame({
        "n_bars": g.size(),
        "rv_var": g["lr"].apply(lambda s: np.nansum(s ** 2)),
        "mabs": g["lr"].apply(lambda s: np.nanmean(np.abs(s))),
        "log_volume": np.log(g["volume"].sum()),
        "close": g["close"].last(),
        "open": g["open"].first(),
    })
    out = out[out["n_bars"] >= min_bars]
    out["rv"] = np.sqrt(out["rv_var"]) * 100.0  # daily vol in percent
    out["ret"] = np.log(out["close"] / out["close"].shift(1)) * 100.0  # close-to-close, %
    out.index = pd.to_datetime(out.index)
    return out


def build(coin):
    b15 = load_bars(coin, "15")
    b1h = load_bars(coin, "1h")
    d15 = daily_rv(b15, 96, 90)
    d1h = daily_rv(b1h, 24, 22)
    d = pd.DataFrame({
        "rv15": d15["rv"], "rv1h": d1h["rv"],
        "mabs1h": d1h["mabs"],
        "log_volume": d15["log_volume"], "ret": d15["ret"],
        "close": d15["close"],
    })
    d = d.dropna(subset=["rv15", "rv1h"])
    return d


if __name__ == "__main__":
    for c in COINS:
        d = build(c)
        print(f"{c}: {len(d)} days {d.index[0].date()} -> {d.index[-1].date()} | "
              f"rv15 mean {d['rv15'].mean():.2f}% med {d['rv15'].median():.2f}% max {d['rv15'].max():.2f}% | "
              f"rv1h mean {d['rv1h'].mean():.2f}% | |ret| mean {d['ret'].abs().mean():.2f}%")
        d.to_csv(os.path.join(os.path.dirname(__file__), f"daily_{c}.csv"))
