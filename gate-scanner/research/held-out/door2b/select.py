#!/usr/bin/env python3
"""Door 2b selection: seeded random draw of fresh Binance USDT pairs.
Universe: all Binance spot USDT pairs in TRADING status (exchangeInfo, live
2026-11-28), minus the 100-coin universe, minus the 12 A2 validation coins,
minus top-60 FDV coins (live CoinGecko markets pull, FDV-sorted), minus
stablecoins / pegged / wrapped / leveraged tokens and digit-prefixed pairs.
Seed: 20261128 (same seed family as the Cat-6 draw, new task).
Full-history check: Sep-2024 monthly 1h zip must exist on Binance Vision.
"""
import json, random, urllib.request, urllib.error, os

OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door2b")
os.makedirs(OUT, exist_ok=True)

COINS100 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
VALID12 = ["DOGE","XRP","ADA","LTC","DOT","NEAR","ATOM","AVAX","BCH","ETC","XLM","HBAR"]
STABLE_WRAPPED = {"USDT","USDC","FDUSD","TUSD","DAI","USDP","USD1","USDJ","USDD","WBTC","WETH","STETH","WBETH","BNSOL","WEETH","RETH","CBETH","SUSDE","USDE","EURI","EUR","AEUR","XUSD","BFUSD","LDUSDT"}
SEED = 20261128

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

ex = get_json("https://data-api.binance.vision/api/v3/exchangeInfo")  # api.binance.com 451s from this VM; data-api works
usdt = sorted({s["baseAsset"] for s in ex["symbols"]
               if s["quoteAsset"] == "USDT" and s["status"] == "TRADING"
               and s.get("isSpotTradingAllowed", True)})
print("USDT TRADING spot pairs:", len(usdt))

# CoinGecko top FDV: markets, market_cap_desc order, sort locally by FDV desc
rows = []
for page in (1, 2):
    rows += get_json(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}&sparkline=false")
rows = [r for r in rows if r.get("fully_diluted_valuation")]
rows.sort(key=lambda r: -r["fully_diluted_valuation"])
top60 = [r["symbol"].upper() for r in rows[:60]]
print("Top-60 FDV (live CoinGecko, sorted by FDV desc):", top60)
top60_detail = [{"rank_fdv": i+1, "symbol": r["symbol"].upper(), "name": r["name"],
                 "fdv": r["fully_diluted_valuation"]} for i, r in enumerate(rows[:60])]

excluded = {}
def exclude(sym, why):
    excluded.setdefault(why, []).append(sym)

eligible = []
for sym in usdt:
    if sym in COINS100:
        exclude(sym, "in_100_coin_universe"); continue
    if sym in VALID12:
        exclude(sym, "a2_validation_12"); continue
    if sym in top60:
        exclude(sym, "top60_fdv"); continue
    if sym in STABLE_WRAPPED:
        exclude(sym, "stable_pegged_wrapped"); continue
    if sym[0].isdigit():
        exclude(sym, "digit_prefixed_pair"); continue
    if sym.endswith(("UP", "DOWN", "BULL", "BEAR")):
        exclude(sym, "leveraged_token"); continue
    eligible.append(sym)

print("Eligible universe:", len(eligible))
rng = random.Random(SEED)
draw = eligible[:]  # already sorted alphabetically
rng.shuffle(draw)
print("Draw order (first 20):", draw[:20])

# Full-history check: Sep-2024 monthly 1h zip exists on Binance Vision
def has_sep2024(sym):
    url = f"https://data.binance.vision/data/spot/monthly/klines/{sym}USDT/1h/{sym}USDT-1h-2024-09.zip"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        return False
    except Exception as e:
        return f"error:{e}"

checked = []
selected, reserves = [], []
for sym in draw:
    ok = has_sep2024(sym)
    checked.append({"symbol": sym, "sep2024_1h_exists": ok})
    if ok is True and len(selected) < 10:
        selected.append(sym)
    elif ok is True:
        reserves.append(sym)
    if len(selected) == 10 and len(reserves) >= 5:
        break
print("Selected 10:", selected)
print("Reserves:", reserves)
print("Checked (draw order, until 10+5 found):", checked)

result = {
    "seed": SEED,
    "universe": "all Binance spot USDT pairs in TRADING status via data-api.binance.vision/api/v3/exchangeInfo (api.binance.com returns 451 from this VM), live 2026-11-28",
    "n_usdt_trading_pairs": len(usdt),
    "top60_fdv_source": "CoinGecko coins/markets, live 2026-11-28, sorted locally by fully_diluted_valuation desc",
    "top60_fdv": top60_detail,
    "exclusions": {k: sorted(v) for k, v in excluded.items()},
    "n_eligible": len(eligible),
    "eligible_universe_sorted": eligible,
    "draw_order_first_30": draw[:30],
    "history_check_draw_order": checked,
    "selected_10": selected,
    "reserves": reserves,
}
with open(os.path.join(OUT, "selection.json"), "w") as f:
    json.dump(result, f, indent=1)
print("wrote selection.json")
