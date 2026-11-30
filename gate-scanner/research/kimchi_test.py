#!/usr/bin/env python3
"""Kimchi premium test — John's question 2026-11-28.

Premium(t) = Upbit KRW-BTC close / (Coinbase BTC-USD close * USDKRW) - 1,
all closes aligned on UTC date. Forward returns start t+1 (no peeking).
Verdict bar: same harness as weather/ballistic — ML AUC >= 0.53 on a
purged time split, correlations day-level with Bonferroni.
Sources (all free, no keys): Upbit public candles, Coinbase public
candles, FRED DEXKOUS (USD/KRW fixing, weekdays only -> ffill).
"""
import json, math, os, sys, time, urllib.request
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd

OUT = os.path.expanduser("~/workspace/gate-scanner/research/kimchi-data")
os.makedirs(OUT, exist_ok=True)

def get_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kimchi-test/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))

def get_text(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kimchi-test/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))

# --- Upbit daily candles, paginated backwards (200/call) ---
def upbit_daily(market, start, end):
    rows = []
    to = end.isoformat() + "T00:00:00Z"
    while True:
        url = (f"https://api.upbit.com/v1/candles/days?market={market}"
               f"&count=200&to={to}")
        batch = get_json(url)
        if not batch:
            break
        rows.extend(batch)
        first = batch[-1]["candle_date_time_utc"][:10]
        if date.fromisoformat(first) <= start:
            break
        to = batch[-1]["candle_date_time_utc"]
        time.sleep(0.15)
    df = pd.DataFrame([{"date": pd.to_datetime(r["candle_date_time_utc"]).date(),
                        "close": float(r["trade_price"])} for r in rows])
    df = df[(df["date"] >= start) & (df["date"] <= end)].drop_duplicates("date").sort_values("date")
    return df

# --- Coinbase daily candles, 300/call ---
def coinbase_daily(product, start, end):
    rows = []
    cur = start
    while cur <= end:
        nxt = min(cur + timedelta(days=299), end)
        url = (f"https://api.exchange.coinbase.com/products/{product}/candles"
               f"?granularity=86400&start={cur.isoformat()}T00:00:00Z"
               f"&end={nxt.isoformat()}T00:00:00Z")
        batch = get_json(url)
        for c in batch:  # [time, low, high, open, close, volume]
            rows.append({"date": datetime.fromtimestamp(c[0], tz=timezone.utc).date(),
                         "close": float(c[4])})
        cur = nxt + timedelta(days=1)
        time.sleep(0.15)
    df = pd.DataFrame(rows).drop_duplicates("date").sort_values("date")
    return df

START = date(2018, 1, 1)
END = date(2026, 11, 27)

UP_CACHE = f"{OUT}/upbit_btc_raw.csv"
CB_CACHE = f"{OUT}/cb_btc_raw.csv"
if os.path.exists(UP_CACHE) and os.path.exists(CB_CACHE):
    up_btc = pd.read_csv(UP_CACHE, parse_dates=["date"])
    up_btc["date"] = up_btc["date"].dt.date
    cb_btc = pd.read_csv(CB_CACHE, parse_dates=["date"])
    cb_btc["date"] = cb_btc["date"].dt.date
    print(f"loaded cached price series: Upbit {len(up_btc)}, Coinbase {len(cb_btc)}", flush=True)
else:
    print("Fetching Upbit KRW-BTC ...", flush=True)
    up_btc = upbit_daily("KRW-BTC", START, END)
    print(f"  {len(up_btc)} days {up_btc['date'].min()}..{up_btc['date'].max()}", flush=True)
    up_btc.to_csv(UP_CACHE, index=False)
    print("Fetching Coinbase BTC-USD ...", flush=True)
    cb_btc = coinbase_daily("BTC-USD", START, END)
    print(f"  {len(cb_btc)} days", flush=True)
    cb_btc.to_csv(CB_CACHE, index=False)
print("Fetching FX USD/KRW (Frankfurter/ECB, FRED fallback) ...", flush=True)
try:
    fx_json = get_json(f"https://api.frankfurter.app/{START.isoformat()}..{END.isoformat()}?from=USD&to=KRW")
    fx = pd.DataFrame([{"date": date.fromisoformat(d), "usdkRW": r["KRW"]}
                       for d, r in sorted(fx_json["rates"].items())])
    print(f"  Frankfurter: {len(fx)} fixings", flush=True)
except Exception as e:
    print(f"  Frankfurter failed ({e}), trying FRED ...", flush=True)
    fx_txt = get_text("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS")
    fx = pd.read_csv(pd.io.common.StringIO(fx_txt), parse_dates=["observation_date"])
    fx = fx.rename(columns={"observation_date": "date", "DEXKOUS": "usdkRW"})
    fx["date"] = fx["date"].dt.date
    fx = fx[fx["usdkRW"] != "."]
    fx["usdkRW"] = fx["usdkRW"].astype(float)
    print(f"  FRED: {len(fx)} fixings", flush=True)

df = (up_btc.rename(columns={"close": "upbit_krw"})
      .merge(cb_btc.rename(columns={"close": "cb_usd"}), on="date", how="inner"))
full = pd.DataFrame({"date": pd.date_range(START, END, freq="D").date})
df = full.merge(df, on="date", how="left").ffill()  # weekends: Upbit trades daily, Coinbase too; ffill only fills gaps
df = df.merge(fx, on="date", how="left").ffill()
df["premium"] = df["upbit_krw"] / (df["cb_usd"] * df["usdkRW"]) - 1
df.to_csv(f"{OUT}/btc_premium_daily.csv", index=False)
print(f"premium rows: {len(df)}, missing: {df['premium'].isna().sum()}")
print(f"premium mean {df['premium'].mean():.4f} median {df['premium'].median():.4f} "
      f"min {df['premium'].min():.4f} max {df['premium'].max():.4f}")
print(f"current (2026-11-27): {df.iloc[-1]['premium']:.4%}")
print(f"days >=10%: {(df['premium'] >= 0.10).sum()}, >=5%: {(df['premium'] >= 0.05).sum()}")

# --- USDT decomposition ---
print("Fetching Upbit KRW-USDT + Coinbase USDT-USD ...", flush=True)
up_usdt = upbit_daily("KRW-USDT", START, END)
cb_usdt = coinbase_daily("USDT-USD", START, END)
u = (up_usdt.rename(columns={"close": "upbit_krw"})
     .merge(cb_usdt.rename(columns={"close": "cb_usd"}), on="date", how="inner"))
u = full.merge(u, on="date", how="left").ffill().merge(fx, on="date", how="left").ffill()
u["usdt_premium"] = u["upbit_krw"] / (u["cb_usd"] * u["usdkRW"]) - 1
u.to_csv(f"{OUT}/usdt_premium_daily.csv", index=False)
m = df[["date", "premium"]].merge(u[["date", "usdt_premium"]], on="date")
print(f"USDT premium mean {m['usdt_premium'].mean():.4f} median {m['usdt_premium'].median():.4f}")
print(f"corr BTC premium vs USDT premium: {m['premium'].corr(m['usdt_premium']):.4f}")
print(f"mean |BTC prem - USDT prem|: {(m['premium'] - m['usdt_premium']).abs().mean():.4f}")

# --- Alt sample: average premium, last 365d ---
for sym in ["ETH", "XRP", "SOL", "DOGE"]:
    try:
        up = upbit_daily(f"KRW-{sym}", date(2025, 11, 27), END)
        cb = coinbase_daily(f"{sym}-USD", date(2025, 11, 27), END)
        a = (up.rename(columns={"close": "upbit_krw"})
             .merge(cb.rename(columns={"close": "cb_usd"}), on="date", how="inner"))
        a = a.merge(fx, on="date", how="left").ffill()
        a["premium"] = a["upbit_krw"] / (a["cb_usd"] * a["usdkRW"]) - 1
        print(f"{sym}: n={len(a)} avg premium last 365d {a['premium'].mean():.2%} "
              f"median {a['premium'].median():.2%}")
    except Exception as e:
        print(f"{sym}: FAILED {e}")

# --- Forward-return tests (BTC) ---
df["ret1"] = df["cb_usd"].pct_change(-1).shift(-1) * -1  # placeholder, recompute cleanly below
df["ret1"] = df["cb_usd"].shift(-1) / df["cb_usd"] - 1
for h in (7, 30, 90):
    df[f"ret{h}"] = df["cb_usd"].shift(-h) / df["cb_usd"] - 1
df["prem_chg_7d"] = df["premium"] - df["premium"].shift(7)
df["prem_pctile_90d"] = df["premium"].rolling(90).rank(pct=True)

from scipy.stats import pearsonr
print("\nCorrelation premium(t) vs forward BTC return (day-level n):")
for h in (1, 7, 30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"])
    r, p = pearsonr(s["premium"], s[f"ret{h}"])
    print(f"  {h}d: r={r:+.4f} p={p:.4g} n={len(s)}")

print("\nMania band >=10% forward returns (mean, n):")
for h in (7, 30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"])
    mania = s[s["premium"] >= 0.10]
    base = s
    print(f"  {h}d: mania {mania[f'ret{h}'].mean():+.2%} (n={len(mania)}) vs all {base[f'ret{h}'].mean():+.2%}")
    mid = mania["date"].median()
    old = mania[mania["date"] <= pd.Timestamp("2022-06-30").date()]
    new = mania[mania["date"] > pd.Timestamp("2022-06-30").date()]
    print(f"       older half {old[f'ret{h}'].mean():+.2%} (n={len(old)}) vs newer half {new[f'ret{h}'].mean():+.2%} (n={len(new)})")

print("\nMania band >=5% forward returns:")
for h in (30, 90):
    s = df.dropna(subset=["premium", f"ret{h}"])
    mania = s[s["premium"] >= 0.05]
    print(f"  {h}d: {mania[f'ret{h}'].mean():+.2%} (n={len(mania)}) vs all {s[f'ret{h}'].mean():+.2%}")

# --- ML direction test: does premium predict next-30d up? ---
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

ml = df.dropna(subset=["premium", "prem_chg_7d", "prem_pctile_90d", "ret30"]).copy()
ml["y"] = (ml["ret30"] > 0).astype(int)
X = ml[["premium", "prem_chg_7d", "prem_pctile_90d"]].values
y = ml["y"].values
cut = pd.Timestamp("2025-01-01").date()
tr = ml["date"] < cut
te = ~tr
# purge: drop 30d around the cut so no train label overlaps test features
purge = (ml["date"] >= cut - timedelta(days=30)) & (ml["date"] < cut)
tr = tr & ~purge
sc = StandardScaler().fit(X[tr])
lr = LogisticRegression(max_iter=1000).fit(sc.transform(X[tr]), y[tr])
xgb = XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, eval_metric="logloss").fit(X[tr], y[tr])
for name, pred in (("LogReg", lr.predict_proba(sc.transform(X[te]))[:, 1]),
                   ("XGBoost", xgb.predict_proba(X[te])[:, 1])):
    auc = roc_auc_score(y[te], pred)
    print(f"ML {name}: test AUC {auc:.4f} (train n={tr.sum()}, test n={te.sum()}, "
          f"base up-rate {y[te].mean():.3f}) — bar 0.53")
print("DONE")
