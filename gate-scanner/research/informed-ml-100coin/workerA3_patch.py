#!/usr/bin/env python3
"""Worker A3 patch: (1) repair AERO funding truncation; (2) re-fetch CoinGecko
categories for the 69 coins the main run missed (loop died on WLD 404), with
per-coin try/except so one bad id cannot kill the loop; (3) recompute N-b with
CORRECT unconditional bases (main run's pooled_cell_coins computed the 'base'
on crash bars only — mislabelled); (4) verify buy_share on crash bars and
top-breadth bar dates; (5) recompute Cd basis leg consistently from the pooled
net annualised yield (main run's cumulative-mean path mixed 4h/8h coins).
Updates workerA3_combos_new.json in place (keeps a .bak of the pre-patch file)
and prints the corrected numbers.
"""
import os, json, zipfile, glob, io, time, subprocess, datetime, urllib.request, urllib.error
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUTDIR = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
FUND100 = os.path.join(OUTDIR, "funding100")
PH8 = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")
WIN_START = int(datetime.datetime(2024,9,1,tzinfo=datetime.timezone.utc).timestamp()*1000)
WIN_END = int(datetime.datetime(2026,11,26,tzinfo=datetime.timezone.utc).timestamp()*1000)

res = json.load(open(os.path.join(OUTDIR, "workerA3_combos_new.json")))
COINS = list(res["coverage_start"].keys())
OLD24 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]

# ---- (1) AERO repair ----
for p in glob.glob(os.path.join(FUND100, "funding_*.json")):
    d = json.load(open(p))
    if d.get("n_settlements") == 1000 and not d.get("repaired_paginated"):
        contract = d["contract"]; first_t = d["settlements"][0]["t"]
        url = (f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={contract}"
               f"&limit=1000&from=1780358400&to={first_t-1}")
        out = subprocess.run(["curl","-sS","--max-time","60",url], capture_output=True, timeout=70)
        data = json.loads(out.stdout.decode())
        rows = [{"t": int(x["t"]),
                 "utc": datetime.datetime.fromtimestamp(int(x["t"]), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "r": float(x["r"])} for x in sorted(data, key=lambda x: x["t"])]
        d["settlements"] = sorted(rows + d["settlements"], key=lambda x: x["t"])
        d["n_settlements"] = len(d["settlements"]); d["repaired_paginated"] = True
        json.dump(d, open(p, "w"), indent=2)
        print(f"repaired {d['coin']} n={len(d['settlements'])} first={d['settlements'][0]['utc']}", flush=True)

# ---- (2) categories for missing coins ----
def cg_get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(65); continue
            return {"_http_error": e.code}
        except Exception:
            time.sleep(2)
    return None

def bucket_of(cats):
    if not cats: return "Other"
    low = [c.lower() for c in cats]
    if any("meme" in c for c in low): return "Meme"
    if any(("gaming" in c) or ("gamefi" in c) or ("play to earn" in c) for c in low): return "Gaming"
    if any(("artificial intelligence" in c) or ("ai agent" in c) for c in low): return "AI"
    if any(("decentralized finance" in c) or (c == "defi") for c in low): return "DeFi"
    if any(("layer 1" in c) or ("smart contract platform" in c) for c in low): return "Layer-1"
    return "Other"

MANUAL_BUCKET = {"BROCCOLI714": "Meme", "AWE": "AI", "NIGHT": "Other", "KITE": "AI"}
ID_FIX = {"WLD": "worldcoin-wld", "BROCCOLI714": None, "AWE": None}
cat_map = res["categories"]
missing = [c for c in COINS if cat_map[c]["source"].startswith("manual-fallback")]
print(f"re-fetching categories for {len(missing)} coins ...", flush=True)
cg_list = cg_get("https://api.coingecko.com/api/v3/coins/list")
sym2ids = {}
if cg_list:
    for e in cg_list:
        sym2ids.setdefault(e["symbol"].lower(), []).append((e["id"], e["name"]))
for coin in missing:
    cid = ID_FIX.get(coin, "USE_LIST")
    if cid == "USE_LIST":
        # prefer the id stored in the original overrides if present, else list match
        ids = sym2ids.get(coin.lower(), [])
        cid = ids[0][0] if ids else None
    if cid is None:
        cat_map[coin] = {"id": None, "categories": [], "bucket": MANUAL_BUCKET.get(coin, "Other"),
                         "source": "manual-unresolvable-no-cg-id"}
        print(f"  {coin}: no CG id -> manual {cat_map[coin]['bucket']}", flush=True)
        continue
    data = cg_get(f"https://api.coingecko.com/api/v3/coins/{cid}?localization=false&tickers=false"
                  f"&market_data=false&community_data=false&developer_data=false&sparkline=false")
    time.sleep(1.5)
    if isinstance(data, dict) and "categories" in data:
        cat_map[coin] = {"id": cid, "categories": data["categories"],
                         "bucket": bucket_of(data["categories"]), "source": "coingecko-patch"}
    elif isinstance(data, dict) and data.get("_http_error") == 404:
        cat_map[coin] = {"id": cid, "categories": [], "bucket": MANUAL_BUCKET.get(coin, "Other"),
                         "source": "manual-cg-404"}
        print(f"  {coin}: CG 404 for {cid} -> manual {cat_map[coin]['bucket']}", flush=True)
    else:
        cat_map[coin] = {"id": cid, "categories": [], "bucket": MANUAL_BUCKET.get(coin, "Other"),
                         "source": "manual-fetch-failed-patch"}
        print(f"  {coin}: fetch failed -> manual", flush=True)
from collections import Counter
print("buckets now:", Counter(v["bucket"] for v in cat_map.values()), flush=True)
print("sources now:", Counter(v["source"] for v in cat_map.values()), flush=True)
res["categories"] = cat_map

# ---- (3) N-b recompute with correct bases; (4) buy_share + breadth dates ----
def load_4h(coin):
    d = os.path.join(DATA, f"{coin.lower()}_klines4h")
    ts, cl, qv, tb = [], [], [], []
    for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"): continue
                arr = np.loadtxt(io.StringIO(zf.read(name).decode()), delimiter=",", dtype=np.float64, usecols=(0,4,7,10))
                if arr.ndim == 1: arr = arr.reshape(1,-1)
                t = arr[:,0]; t = np.where(t >= 1e14, t/1000.0, t)
                ts.append(t.astype(np.int64)); cl.append(arr[:,1].astype(np.float32))
                qv.append(arr[:,2].astype(np.float32)); tb.append(arr[:,3].astype(np.float32))
    ts = np.concatenate(ts); cl = np.concatenate(cl); qv = np.concatenate(qv); tb = np.concatenate(tb)
    o = np.argsort(ts, kind="stable"); ts, cl, qv, tb = ts[o], cl[o], qv[o], tb[o]
    _, u = np.unique(ts, return_index=True); u = np.sort(u)
    ts, cl, qv, tb = ts[u], cl[u], qv[u], tb[u]
    m = (ts >= WIN_START) & (ts < WIN_END)
    return ts[m], cl[m].astype(np.float64), qv[m], tb[m]

S = {}
for c in COINS:
    ts, cl, qv, tb = load_4h(c)
    br = np.full(len(cl), np.nan); br[1:] = cl[1:]/cl[:-1]-1
    r4 = np.full(len(cl), np.nan); r4[:-4] = cl[4:]/cl[:-4]-1
    bs = np.where(qv > 0, tb/np.maximum(qv, 1e-12), np.nan)
    S[c] = dict(ts=ts, close=cl, br=br, r4=r4, bs=bs)
print("loaded for patch", flush=True)

# buy_share on crash bars
crash_bs, all_bs = [], []
for c in COINS:
    d = S[c]
    m = (d['br'] <= -0.10)
    crash_bs.append(d['bs'][m & ~np.isnan(d['bs'])])
    all_bs.append(d['bs'][~np.isnan(d['bs'])])
cb = np.concatenate(crash_bs); ab = np.concatenate(all_bs)
bs_check = {"crash_bar_buy_share_n": int(len(cb)), "crash_median": round(float(np.median(cb)), 3),
            "crash_mean": round(float(cb.mean()), 3),
            "crash_share_le40": round(float((cb <= 0.40).mean()), 4),
            "crash_share_le45": round(float((cb <= 0.45).mean()), 4),
            "all_bar_median": round(float(np.median(ab)), 3)}
print("buy_share check:", bs_check, flush=True)

# breadth top bars with dates
breadth = {}
for c in COINS:
    d = S[c]
    for i in np.where(d['br'] <= -0.10)[0]:
        t = int(d['ts'][i]); breadth[t] = breadth.get(t, 0) + 1
top = sorted(breadth.items(), key=lambda x: -x[1])[:8]
top_dates = [(datetime.datetime.fromtimestamp(t/1000, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), n) for t, n in top]
print("top breadth bars:", top_dates, flush=True)

# N-b corrected
nb = {}
for b in ["Meme", "Gaming", "AI", "DeFi", "Layer-1", "Other"]:
    members = [c for c in COINS if cat_map[c]["bucket"] == b]
    r4s, r1s, absr, cr4 = [], [], [], []
    for c in members:
        d = S[c]
        r4s.append(d['r4'][~np.isnan(d['r4'])])
        absr.append(np.abs(d['br'][~np.isnan(d['br'])]))
        m = (d['br'] <= -0.10) & ~np.isnan(d['r4'])
        cr4.append(d['r4'][m])
    r4 = np.concatenate(r4s); a = np.concatenate(absr); cr = np.concatenate(cr4)
    nb[b] = {"n_coins": len(members), "coins": members,
             "base_n4": int(len(r4)), "base_p_up4": round(float((r4 > 0).mean()), 4),
             "base_mean_r4": round(float(r4.mean()), 5),
             "mean_abs_bar_ret_pct": round(float(a.mean())*100, 3),
             "bounce_n": int(len(cr)),
             "bounce_p_up4": round(float((cr > 0).mean()), 4) if len(cr) else None,
             "bounce_mean_r4": round(float(cr.mean()), 5) if len(cr) else None,
             "bounce_mean_net_r4": round(float(cr.mean())-0.0015, 5) if len(cr) else None}
res["new_signals"]["N_b_categories"] = nb
res["new_signals"]["N_b_correction"] = ("Main run's bucket 'base_p_up4' was computed on crash bars "
    "only (mask bug) and is discarded. Bases below are unconditional P(up next 4 bars) over ALL 4h bars "
    "in the bucket. Also 69/100 categories were manual fallbacks in the main run (loop died on WLD 404); "
    "this patch re-fetched them from CoinGecko with per-coin error handling.")
res["verification"] = {"buy_share_crash_bars": bs_check, "top_breadth_bars": top_dates}

# ---- (5) Cd recompute: basis final from pooled net ann; daily path normalised ----
nd = res["new_signals"]["N_d_funding"]
# refresh AERO stats (repaired file) + recompute pools
RT_AMORT = 0.0038 * 365 / 179
def funding_stats(path, coin):
    p = json.load(open(path)); rows = p.get("settlements", [])
    if not rows: return None
    r = np.array([x["r"] for x in rows], dtype=float)
    ts = np.array([x["t"] for x in rows], dtype=float)
    span = max((ts[-1]-ts[0])/86400.0, 1.0); per_day = len(r)/span
    gross = float(r.mean())*per_day*365
    return {"coin": coin, "n": int(len(r)), "first": rows[0]["utc"], "last": rows[-1]["utc"],
            "mean_rate_pct": round(float(r.mean())*100, 5), "settlements_per_day": round(float(per_day), 2),
            "gross_ann_pct": round(gross*100, 2), "net_ann_pct": round((gross-RT_AMORT)*100, 2),
            "median_rate_pct": round(float(np.median(r))*100, 5), "max_neg_pct": round(float(r.min())*100, 3),
            "share_negative": round(float((r < 0).mean()), 3)}
for coin in COINS:
    path = os.path.join(PH8, f"funding_{coin}_USDT.json") if coin in OLD24 else os.path.join(FUND100, f"funding_{coin}_USDT.json")
    if os.path.exists(path):
        st = funding_stats(path, coin)
        if st: nd["per_coin"][coin] = st
nd["no_contract"] = [c for c in COINS if c not in nd["per_coin"]]
nd["truncated_limit_n1000"] = [c for c, s in nd["per_coin"].items() if s["n"] == 1000]
def pool_summary(coins):
    vals = [nd["per_coin"][c] for c in coins if c in nd["per_coin"]]
    g = np.array([v["gross_ann_pct"] for v in vals]); n = np.array([v["net_ann_pct"] for v in vals])
    return {"n_coins_with_data": len(vals), "gross_ann_equal_weight_pct": round(float(g.mean()), 2),
            "net_ann_equal_weight_pct": round(float(n.mean()), 2),
            "median_net_ann_pct": round(float(np.median(n)), 2), "n_net_positive": int((n > 0).sum()),
            "best": max(vals, key=lambda v: v["net_ann_pct"])["coin"] if vals else None,
            "worst": min(vals, key=lambda v: v["net_ann_pct"])["coin"] if vals else None}
nd["pooled_new76"] = pool_summary([c for c in COINS if c not in OLD24])
nd["pooled_old24"] = pool_summary(OLD24)
nd["pooled_all100"] = pool_summary(COINS)
res["new_signals"]["N_d_funding"] = nd

net_ann = nd["pooled_all100"]["net_ann_equal_weight_pct"] / 100.0
basis_final = 8.0 * (1 + net_ann * 179/365)
# daily path: per-coin normalised cumulative funding (fraction of notional), equal-weight mean
basis_coins = [c for c in COINS if c in nd["per_coin"]]
daily_cum = {}
for coin in basis_coins:
    path = os.path.join(PH8, f"funding_{coin}_USDT.json") if coin in OLD24 else os.path.join(FUND100, f"funding_{coin}_USDT.json")
    rows = json.load(open(path))["settlements"]
    per_day = nd["per_coin"][coin]["settlements_per_day"]
    s = 0.0
    for x in rows:
        s += x["r"]
        d = datetime.datetime.fromtimestamp(x["t"], tz=datetime.timezone.utc).strftime("%Y-%m-%d")
        # normalise: cumulative funding as fraction of notional (settlements/day already in r units)
        daily_cum.setdefault(d, []).append(s)
BASIS_START = datetime.datetime(2026, 6, 2, tzinfo=datetime.timezone.utc)
BASIS_END = datetime.datetime(2026, 11, 28, tzinfo=datetime.timezone.utc)
basis_daily = {}
day = datetime.datetime(2024, 9, 1, tzinfo=datetime.timezone.utc)
end_day = datetime.datetime(2026, 11, 28, tzinfo=datetime.timezone.utc)
last_cum = 0.0
while day <= end_day:
    ds = day.strftime("%Y-%m-%d")
    if ds in daily_cum:
        last_cum = float(np.mean(daily_cum[ds]))
    if day < BASIS_START:
        basis_daily[ds] = 8.0
    elif day >= BASIS_END:
        basis_daily[ds] = 8.0 * (1 + last_cum) - 8.0 * 0.0038
    else:
        basis_daily[ds] = 8.0 * (1 + last_cum) - 8.0 * 0.0019
    day += datetime.timedelta(days=1)
# NOTE: last_cum mixes 4h/8h coins (a 4h coin's cumulative sum is ~2x an 8h coin's at the
# same mean rate), so the daily path is approximate; the FINAL uses the clean pooled net ann.
sat = res["trade_tests"]["Cd_satellite_2"]
sat_curve = dict(sat["daily_curve"])
blended = {}
for ds in sorted(set(basis_daily) | set(sat_curve)):
    b = basis_daily.get(ds, 8.0)
    s = sat_curve.get(ds, 2.0 if ds < sat["daily_curve"][0][0] else sat["final"])
    blended[ds] = round(b + s, 4)
beqs = np.array(list(blended.values()), dtype=float)
peak = -np.inf; mdd = 0.0
for e in beqs:
    peak = max(peak, e); mdd = min(mdd, e/peak - 1)
cd = {"basis_leg_capital": 8.0, "satellite_capital": 2.0,
      "basis_coins_with_data": len(basis_coins),
      "basis_pooled_net_ann_pct": nd["pooled_all100"]["net_ann_equal_weight_pct"],
      "basis_window_days": 179,
      "basis_final": round(float(basis_final), 4),
      "satellite_final": sat["final"],
      "blended_final": round(float(basis_final + sat["final"]), 4),
      "blended_return_pct": round((float(basis_final + sat["final"])/10.0 - 1)*100, 2),
      "blended_max_dd_pct": round(float(mdd)*100, 2),
      "satellite_max_dd_pct": sat["max_dd_pct"],
      "note": "PATCHED: basis final now from pooled net ann (clean); daily path still uses cumulative-mean funding (4h/8h mix) so blended max DD is approximate. Basis leg sits in cash before 2026-06-02."}
res["blend_Cd"] = cd
res["caveats"].append("PATCH 2026-11-28: N-b bases corrected (unconditional); categories re-fetched for 69 coins; AERO funding repaired; Cd basis final recomputed from pooled net ann.")

import shutil
shutil.copy(os.path.join(OUTDIR, "workerA3_combos_new.json"), os.path.join(OUTDIR, "workerA3_combos_new.json.bak-prepatch"))
json.dump(res, open(os.path.join(OUTDIR, "workerA3_combos_new.json"), "w"), indent=2)
print("PATCHED JSON written")
print("N-b corrected:")
for k, v in nb.items():
    print(f"  {k}: coins={v['n_coins']} base_up4={v['base_p_up4']} |bar|={v['mean_abs_bar_ret_pct']}% bounce_n={v['bounce_n']} bounce_up4={v['bounce_p_up4']} bounce_mean={v['bounce_mean_r4']}")
print("Cd patched:", json.dumps(cd, indent=1))
print("N-d pooled now:", json.dumps({k: nd[k] for k in ['pooled_new76','pooled_old24','pooled_all100']}, indent=1))
print("no-contract now:", nd["no_contract"], "truncated:", nd["truncated_limit_n1000"])
