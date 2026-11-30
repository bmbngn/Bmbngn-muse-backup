#!/usr/bin/env python3
"""Track C stage 2: add premium / COT / CoinMetrics / Blockchain.com / OKX-Nov fill.
Reads panel_stage1.csv (price baseline + Vision funding + F&G + stablecoins).
Outputs panel_daily.csv, panel_btceth.csv, panel_short.csv + panel_manifest.json.
"""
import json, os
import numpy as np
import pandas as pd

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
RAW = os.path.join(ND, "raw")
MAN = json.load(open(os.path.join(ND, "panel_manifest_stage1.json")))
panel = pd.read_csv(os.path.join(ND, "panel_stage1.csv"), parse_dates=["date"])
panel = panel.sort_values(["coin", "date"]).reset_index(drop=True)

# ---- Nov-2026 funding fill from OKX (Vision monthly zips end 2026-10-31;
# Vision daily zips for Nov returned nothing on 2026-11-27; OKX 8h funding is
# the same concept on another venue; fill is flagged here and in the report) ----
for c in ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]:
    okx = json.load(open(os.path.join(RAW, f"okx_funding_{c}.json")))
    od = pd.DataFrame({"date": pd.to_datetime([int(r["fundingTime"]) for r in okx], unit="ms").normalize(),
                       "rate": [float(r["fundingRate"]) for r in okx]})
    od = od[od["date"] >= "2026-11-01"].groupby("date")["rate"].mean()
    mask = (panel["coin"] == c) & (panel["date"] >= "2026-11-01") & panel["fund_mean"].isna()
    fill = panel.loc[mask, "date"].map(od)
    panel.loc[mask, "fund_mean"] = fill.values
    MAN[f"okx_nov_fill_{c}"] = {"filled_days": int(fill.notna().sum())}
panel["fund_z30"] = panel.groupby("coin")["fund_mean"].transform(
    lambda s: (s - s.rolling(30).mean()) / s.rolling(30).std())
panel["fund_chg1"] = panel.groupby("coin")["fund_mean"].transform(lambda s: s - s.shift(1))

# ---- Coinbase premium (ByKaranteli, close-based, day t, no lag) ----
prem = pd.read_csv(os.path.join(RAW, "bykaranteli_premium-daily.csv"), parse_dates=["date"])
prem = prem.sort_values(["symbol", "date"])
for sym, col in (("BTC", "prem_btc"), ("ETH", "prem_eth")):
    s = prem[prem["symbol"] == sym].set_index("date")["premium_pct"]
    panel[col] = panel["date"].map(s)
    panel[col + "_chg1"] = panel.groupby("coin")[col].transform(lambda x: x - x.shift(1))
MAN["premium"] = {"rows": len(prem), "first": str(prem.date.min().date()),
                  "last": str(prem.date.max().date()),
                  "symbols": sorted(prem.symbol.unique().tolist())}

# ---- COT weekly (ByKaranteli): ratio features, 7d lag + ffill ----
cot = pd.read_csv(os.path.join(RAW, "bykaranteli_cot-weekly.csv"), parse_dates=["report_date"])
cot = cot.sort_values("report_date")
print("COT markets:", cot[["market_code", "market_name"]].drop_duplicates().to_dict("records"))
print("COT range:", cot.report_date.min(), cot.report_date.max(), "rows:", len(cot))
cot_btc = cot[cot["market_code"] == 133741].copy()
cot_btc["hf_ratio"] = (cot_btc["hedge_fund_long"] - cot_btc["hedge_fund_short"]) / (
    cot_btc["hedge_fund_long"] + cot_btc["hedge_fund_short"]).replace(0, np.nan)
cot_btc["inst_ratio"] = (cot_btc["institutional_long"] - cot_btc["institutional_short"]) / (
    cot_btc["institutional_long"] + cot_btc["institutional_short"]).replace(0, np.nan)
cot_btc["oi_chg"] = cot_btc["open_interest"] / cot_btc["open_interest"].shift(1) - 1
cot_btc = cot_btc.rename(columns={"report_date": "date"})
# 7-day publication lag, then forward-fill to daily
cot_d = cot_btc.set_index("date")[["hf_ratio", "inst_ratio", "oi_chg"]]
cot_d.index = cot_d.index + pd.Timedelta(days=7)
all_days = pd.date_range("2024-09-01", "2026-11-26", freq="D")
cot_d = cot_d.reindex(all_days).ffill()
cot_d.index.name = "date"
panel = panel.merge(cot_d.rename(columns={"hf_ratio": "cot_hf", "inst_ratio": "cot_inst",
                                          "oi_chg": "cot_oi_chg"}).reset_index(),
                    on="date", how="left")
MAN["cot"] = {"rows": len(cot_btc), "first": str(cot_btc.date.min().date()),
              "last": str(cot_btc.date.max().date())}

# ---- CoinMetrics on-chain (BTC/ETH), lagged 1d for publication lag ----
CM_NUM = ["AdrActCnt", "TxCnt", "TxTfrCnt", "CapMVRVCur", "FlowInExUSD", "FlowOutExUSD",
          "SplyExNtv", "HashRate"]
cm_frames = []
for asset, coin in (("btc", "BTC"), ("eth", "ETH")):
    d = json.load(open(os.path.join(RAW, f"coinmetrics_{asset}.json")))["data"]
    df = pd.DataFrame(d)
    df["date"] = pd.to_datetime(df["time"], utc=True).dt.tz_localize(None).dt.normalize()
    for m in CM_NUM:
        df[m] = pd.to_numeric(df[m], errors="coerce")
    df["coin"] = coin
    df = df.sort_values("date")
    df["netflow_usd"] = (df["FlowInExUSD"] - df["FlowOutExUSD"]) / 1e9
    df["adr_chg1"] = df["AdrActCnt"] / df["AdrActCnt"].shift(1) - 1
    df["adr_chg7"] = df["AdrActCnt"] / df["AdrActCnt"].shift(7) - 1
    df["tx_chg1"] = df["TxCnt"] / df["TxCnt"].shift(1) - 1
    df["mvrv_chg1"] = df["CapMVRVCur"] - df["CapMVRVCur"].shift(1)
    df["splyex_chg7"] = df["SplyExNtv"] / df["SplyExNtv"].shift(7) - 1
    for col in ["adr_chg1", "adr_chg7", "tx_chg1", "CapMVRVCur", "mvrv_chg1",
                "netflow_usd", "splyex_chg7"]:
        df[col + "_lag1"] = df[col].shift(1)
    cm_frames.append(df[["date", "coin", "adr_chg1_lag1", "adr_chg7_lag1", "tx_chg1_lag1",
                         "CapMVRVCur_lag1", "mvrv_chg1_lag1", "netflow_usd_lag1",
                         "splyex_chg7_lag1"]])
cm = pd.concat(cm_frames, ignore_index=True)
panel = panel.merge(cm, on=["date", "coin"], how="left")
MAN["coinmetrics"] = {"rows": len(cm), "coins": ["BTC", "ETH"]}

# ---- Blockchain.com (BTC only, asof join, lagged 1d) ----
def bc_series(fname, col):
    d = json.load(open(os.path.join(RAW, fname)))
    s = pd.DataFrame(d["values"]).rename(columns={"x": "ts", "y": col})
    s["date"] = pd.to_datetime(s["ts"], unit="s").dt.normalize().astype("datetime64[ns]")
    s = s.sort_values("date").drop_duplicates("date")
    s[col + "_chg1"] = s[col] / s[col].shift(1) - 1
    s[col + "_chg7"] = s[col] / s[col].shift(7) - 1
    return s[["date", col + "_chg1", col + "_chg7"]]
bc = bc_series("blockchain_n-unique-addresses.json", "bc_addr")
bc = bc.merge(bc_series("blockchain_hash-rate.json", "bc_hash"), on="date", how="outer")
bc = bc.merge(bc_series("blockchain_transactions-per-second.json", "bc_tps"), on="date", how="outer")
bc = bc.sort_values("date")
btc = panel[panel["coin"] == "BTC"].sort_values("date").copy()
btc = pd.merge_asof(btc, bc, on="date", direction="backward")
for col in ["bc_addr_chg1", "bc_addr_chg7", "bc_hash_chg1", "bc_tps_chg1"]:
    btc[col + "_lag1"] = btc[col].shift(1)
panel = panel.drop(columns=[c for c in panel.columns if c.startswith("bc_")], errors="ignore")
panel = pd.concat([panel[panel["coin"] != "BTC"], btc], ignore_index=True).sort_values(["coin", "date"]).reset_index(drop=True)
MAN["blockchain"] = {"series_points": {f: len(json.load(open(os.path.join(RAW, f)))["values"])
                     for f in ["blockchain_n-unique-addresses.json", "blockchain_hash-rate.json",
                               "blockchain_transactions-per-second.json"]}}

# ---- OKX short-window panel (OI + funding, ~100d) ----
oi_frames = []
for c in ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]:
    d = json.load(open(os.path.join(RAW, f"okx_oi_{c}.json")))
    od = pd.DataFrame(d, columns=["ts", "oi", "oi_ccy", "oi_usd"])
    od["date"] = pd.to_datetime(od["ts"].astype(int), unit="ms").dt.normalize()
    od["coin"] = c
    od["oi_usd"] = od["oi_usd"].astype(float)
    od = od.drop_duplicates("date").sort_values("date")
    od["oi_chg1"] = od["oi_usd"] / od["oi_usd"].shift(1) - 1
    od["oi_chg7"] = od["oi_usd"] / od["oi_usd"].shift(7) - 1
    oi_frames.append(od[["date", "coin", "oi_usd", "oi_chg1", "oi_chg7"]])
oi = pd.concat(oi_frames, ignore_index=True)
short = panel.merge(oi, on=["date", "coin"], how="inner")
# OKX funding daily mean (short window)
of_frames = []
for c in ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]:
    d = json.load(open(os.path.join(RAW, f"okx_funding_{c}.json")))
    od = pd.DataFrame({"date": pd.to_datetime([int(r["fundingTime"]) for r in d], unit="ms").normalize(),
                       "rate": [float(r["fundingRate"]) for r in d]})
    od = od.groupby("date")["rate"].mean().rename("okx_fund").reset_index()
    od["coin"] = c
    of_frames.append(od)
short = short.merge(pd.concat(of_frames, ignore_index=True), on=["date", "coin"], how="left")
short.to_csv(os.path.join(ND, "panel_short.csv"), index=False)
MAN["okx_short"] = {"rows": len(short), "dates": [str(short.date.min().date()), str(short.date.max().date())],
                    "coins": sorted(short.coin.unique().tolist())}

panel.to_csv(os.path.join(ND, "panel_daily.csv"), index=False)
btceth = panel[panel["coin"].isin(["BTC", "ETH"])].copy()
btceth.to_csv(os.path.join(ND, "panel_btceth.csv"), index=False)
with open(os.path.join(ND, "panel_manifest.json"), "w") as f:
    json.dump(MAN, f, indent=2, default=str)
print("PANEL rows:", len(panel), "dates:", panel.date.min(), "->", panel.date.max())
for col in ["fund_mean", "fng_lag1", "stable_chg1_lag1", "prem_btc", "cot_hf",
            "adr_chg1_lag1", "bc_addr_chg1_lag1"]:
    print(f"  {col}: non-null {panel[col].notna().sum()}/{len(panel)}")
print("SHORT rows:", len(short), short.date.min(), "->", short.date.max())
print("BTCETH rows:", len(btceth))
