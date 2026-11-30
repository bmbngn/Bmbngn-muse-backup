#!/usr/bin/env python3
"""Verify 18 candidate picks: Binance USDT perp exists (TV scanner universe)
+ spot 24h quote volume (data-api.binance.vision) + Sep-2024 spot klines
history on data.binance.vision (all 3 intervals)."""
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/hatch/workspace/binance-scanner")
from tv_client import fetch_universe

PICKS = {
 "AI":      ["TAOUSDT", "RENDERUSDT", "FETUSDT"],
 "Gaming":  ["AXSUSDT", "SANDUSDT", "IMXUSDT"],
 "Layer-2": ["ARBUSDT", "OPUSDT", "STRKUSDT"],
 "RWA":     ["ONDOUSDT", "OMUSDT", "PENDLEUSDT"],
 "DePIN":   ["FILUSDT", "ARUSDT", "HNTUSDT"],
 "DeFi":    ["UNIUSDT", "AAVEUSDT", "INJUSDT"],
}
BACKUPS = {"AI": ["WLDUSDT","GRTUSDT"], "Gaming": ["MANAUSDT","GALAUSDT"], "Layer-2": ["ZROUSDT","MNTUSDT"],
           "RWA": ["MKRUSDT","CFGUSDT"], "DePIN": ["IOTXUSDT","THETAUSDT"], "DeFi": ["CRVUSDT","LDOUSDT"]}

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

tickers = fetch_universe()
perp_vol = {t["contract"]: t["quote24h"] for t in tickers}
print(f"TV universe: {len(tickers)} Binance USDT perps")

def spot_vol(symbol):
    try:
        d = get_json(f"https://data-api.binance.vision/api/v3/ticker/24hr?symbol={symbol}")
        return float(d["quoteVolume"])
    except Exception as e:
        return None

def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return 200
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR:{e}"

BASE = "https://data.binance.vision/data/spot/monthly/klines"
def hist(symbol):
    return {iv: head(f"{BASE}/{symbol}/{iv}/{symbol}-{iv}-2024-09.zip") for iv in ("15m", "1h", "4h")}

all_syms = [s for v in PICKS.values() for s in v] + [s for v in BACKUPS.values() for s in v]
with ThreadPoolExecutor(max_workers=8) as ex:
    hist_res = dict(zip(all_syms, ex.map(hist, all_syms)))
    spot_res = dict(zip(all_syms, ex.map(spot_vol, all_syms)))

out = {}
print(f"{'category':16s} {'symbol':12s} {'perp':5s} {'perp24h $M':>10s} {'spot24h $M':>10s}  Sep2024 15m/1h/4h")
for cat, syms in list(PICKS.items()) + [(k+" (bkp)", v) for k, v in BACKUPS.items()]:
    for s in syms:
        pv = perp_vol.get(s); sv = spot_res[s]; h = hist_res[s]
        out[s] = {"category": cat, "perp": s in perp_vol, "perp_vol24h_usd": pv,
                  "spot_vol24h_usd": sv, "sep2024": h}
        print(f"{cat:16s} {s:12s} {str(s in perp_vol):5s} {pv/1e6 if pv else 0:10.1f} {sv/1e6 if sv else 0:10.1f}  {h['15m']}/{h['1h']}/{h['4h']}")
json.dump(out, open("picks_verification.json", "w"), indent=1)
print("saved picks_verification.json")
