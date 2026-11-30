#!/usr/bin/env python3
"""Track C fetch: free public sources only, no key, no signup, no payment.
Sources (all verified live 2026-11-27 before this script ran):
 1. OKX public REST: funding-rate-history (8h) + rubik OI history (1d), 6 coins.
 2. Binance Vision bulk zips: fundingRate monthly, 6 coins (fapi REST is 451-blocked).
 3. CoinMetrics Community API: BTC/ETH on-chain daily (AdrActCnt, TxCnt, TxTfrCnt,
    CapMVRVCur, FlowInExUSD, FlowOutExUSD, SplyExNtv, HashRate).
 4. Blockchain.com Charts API: BTC n-unique-addresses, hash-rate, transactions-per-second.
 5. alternative.me Fear & Greed: full daily history, no key.
 6. DefiLlama stablecoins: total circulating USD daily.
 7. ByKaranteli CC0 GitHub: premium-daily.csv (Coinbase premium, since 2017),
    cot-weekly.csv (CFTC COT, since 2018). Live API needs a free account key -> NOT used.
 8. OKX liquidation-orders probe (expected recent-only; recorded, not relied on).
Blocked / not fetched (evidence in fetch_log.json + report):
 - Binance fapi (funding/OI/long-short/taker, REST): HTTP 451 geo-block.
 - Bybit API: HTTP 403. Deribit public API: HTTP 503 x2. Farside HTML: HTTP 403 /
   connection reset via curl (readable only via browser text fetch, not machine-fetchable).
 - CoinGlass API: paid ($29+/mo). Glassnode/CryptoQuant/Santiment/CoinGecko:
   free key requires signup -> excluded by task constraints. Google Trends:
   pytrends archived + 429-prone; official API alpha waitlist; managed
   alternatives need a signup/key -> excluded.
"""
import json, os, time, zipfile, io, urllib.request, urllib.error

OUT = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
RAW = os.path.join(OUT, "raw")
os.makedirs(RAW, exist_ok=True)
LOG = {"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "calls": []}

def get(url, headers=None, timeout=15, retries=3):
    h = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-bot contact:none"}
    if headers: h.update(headers)
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if i == retries - 1: return e.code, b""
            time.sleep(2 * (i + 1))
        except Exception:
            if i == retries - 1: return 0, b""
            time.sleep(2 * (i + 1))
    return 0, b""

def save(name, data):
    p = os.path.join(RAW, name)
    with open(p, "wb") as f: f.write(data)
    return p, len(data)

def note(source, status, detail):
    LOG["calls"].append({"source": source, "status": status, "detail": detail})
    print(f"[{status}] {source}: {detail}", flush=True)

COINS_OKX = {"BTC": "BTC-USDT-SWAP", "ETH": "ETH-USDT-SWAP", "BNB": "BNB-USDT-SWAP",
             "PEPE": "PEPE-USDT-SWAP", "SOL": "SOL-USDT-SWAP", "LINK": "LINK-USDT-SWAP"}
START_MS = 1725148800000  # 2024-09-01 UTC
END_MS = 1795718400000    # 2026-11-27 UTC

# --- 1. OKX funding history (paginate backwards with `before`) ---
for coin, inst in COINS_OKX.items():
    rows, before, ncall = [], None, 0
    for _pg in range(40):
        url = f"https://www.okx.com/api/v5/public/funding-rate-history?instId={inst}&limit=100"
        if before: url += f"&after={before}"
        st, body = get(url); ncall += 1
        if st != 200:
            note(f"okx-funding-{coin}", "FAIL", f"HTTP {st} after {ncall} calls"); break
        d = json.loads(body)
        if d.get("code") != "0" or not d.get("data"):
            note(f"okx-funding-{coin}", "FAIL", f"code={d.get('code')} calls={ncall}"); break
        rows.extend(d["data"])
        oldest = min(int(r["fundingTime"]) for r in d["data"])
        if oldest <= START_MS or len(d["data"]) < 100: break
        before = oldest - 1
        time.sleep(0.35)
    rows = [r for r in rows if int(r["fundingTime"]) >= START_MS]
    p, n = save(f"okx_funding_{coin}.json", json.dumps(rows).encode())
    note(f"okx-funding-{coin}", "OK", f"{len(rows)} funding points {n}B calls={ncall} -> {os.path.basename(p)}")

# --- 2. OKX OI history daily (rubik; paginate backwards with `before`) ---
for coin, inst in COINS_OKX.items():
    rows, before, ncall = [], None, 0
    for _pg in range(15):
        url = (f"https://www.okx.com/api/v5/rubik/stat/contracts/open-interest-history"
               f"?instId={inst}&period=1D&limit=100")
        if before: url += f"&after={before}"
        st, body = get(url); ncall += 1
        if st != 200:
            note(f"okx-oi-{coin}", "FAIL", f"HTTP {st} after {ncall} calls"); break
        d = json.loads(body)
        if d.get("code") != "0" or not d.get("data"):
            note(f"okx-oi-{coin}", "FAIL", f"code={d.get('code')} calls={ncall}"); break
        rows.extend(d["data"])
        oldest = min(int(r[0]) for r in d["data"])
        if oldest <= START_MS or len(d["data"]) < 100: break
        before = oldest - 1
        time.sleep(0.35)
    rows = [r for r in rows if int(r[0]) >= START_MS]
    p, n = save(f"okx_oi_{coin}.json", json.dumps(rows).encode())
    note(f"okx-oi-{coin}", "OK", f"{len(rows)} daily OI points {n}B calls={ncall}")

# --- 3. Binance Vision fundingRate monthly zips ---
MONTHS = []
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if (y == 2024 and m < 9) or (y == 2026 and m > 11): continue
        MONTHS.append(f"{y}-{m:02d}")
for coin in COINS_OKX:
    allrows, ok, miss = [], 0, 0
    for ym in MONTHS:
        url = (f"https://data.binance.vision/data/futures/um/monthly/fundingRate/"
               f"{coin}USDT/{coin}USDT-fundingRate-{ym}.zip")
        st, body = get(url)
        if st != 200 or not body:
            miss += 1; continue
        try:
            z = zipfile.ZipFile(io.BytesIO(body))
            txt = z.read(z.namelist()[0]).decode()
            lines = txt.strip().split("\n")[1:]
            allrows.extend(lines); ok += 1
        except Exception as e:
            miss += 1
        time.sleep(0.1)
    p, n = save(f"binance_vision_funding_{coin}.csv",
                ("\n".join(allrows)).encode())
    note(f"vision-funding-{coin}", "OK" if ok else "FAIL",
         f"{len(allrows)} rows from {ok}/{len(MONTHS)} monthly zips, miss={miss}")

# --- 4. CoinMetrics Community (BTC/ETH) ---
METRICS = "AdrActCnt,TxCnt,TxTfrCnt,CapMVRVCur,FlowInExUSD,FlowOutExUSD,SplyExNtv,HashRate"
for asset in ("btc", "eth"):
    url = (f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
           f"?assets={asset}&metrics={METRICS}&frequency=1d"
           f"&start_time=2024-09-01T00:00:00Z&end_time=2026-11-27T00:00:00Z&page_size=10000")
    st, body = get(url)
    if st == 200 and body:
        p, n = save(f"coinmetrics_{asset}.json", body)
        d = json.loads(body)
        note(f"coinmetrics-{asset}", "OK", f"{len(d.get('data', []))} rows {n}B")
    else:
        note(f"coinmetrics-{asset}", "FAIL", f"HTTP {st}")
    time.sleep(1.0)

# --- 5. Blockchain.com charts (BTC) ---
for chart in ("n-unique-addresses", "hash-rate", "transactions-per-second", "n-transactions"):
    url = f"https://api.blockchain.info/charts/{chart}?timespan=all&format=json"
    st, body = get(url)
    if st == 200 and body:
        p, n = save(f"blockchain_{chart}.json", body)
        d = json.loads(body)
        note(f"blockchain-{chart}", "OK", f"{len(d.get('values', []))} points {n}B")
    else:
        note(f"blockchain-{chart}", "FAIL", f"HTTP {st}")
    time.sleep(0.5)

# --- 6. Fear & Greed full history ---
st, body = get("https://api.alternative.me/fng/?limit=0")
if st == 200 and body:
    p, n = save("fear_greed.json", body)
    d = json.loads(body)
    note("fear-greed", "OK", f"{len(d.get('data', []))} daily rows {n}B")
else:
    note("fear-greed", "FAIL", f"HTTP {st}")

# --- 7. DefiLlama stablecoins total ---
st, body = get("https://stablecoins.llama.fi/stablecoincharts/all")
if st == 200 and body:
    p, n = save("defillama_stablecoins.json", body)
    d = json.loads(body)
    note("defillama-stablecoins", "OK", f"{len(d)} daily rows {n}B")
else:
    note("defillama-stablecoins", "FAIL", f"HTTP {st}")

# --- 8. ByKaranteli CC0 files ---
for f in ("premium-daily.csv", "cot-weekly.csv", "liquidations-daily.csv",
          "daily-symbols.csv", "venue-markets-daily.csv"):
    url = f"https://raw.githubusercontent.com/bykarantelicom/crypto-datasets/main/data/{f}"
    st, body = get(url)
    if st == 200 and body:
        p, n = save(f"bykaranteli_{f}", body)
        note(f"bykaranteli-{f}", "OK", f"{n}B, {body.decode(errors='ignore').count(chr(10))} lines")
    else:
        note(f"bykaranteli-{f}", "FAIL", f"HTTP {st}")

# --- 9. OKX liquidation probe (recent-only expected) ---
st, body = get("https://www.okx.com/api/v5/public/liquidation-orders?instType=SWAP&instId=BTC-USDT-SWAP&limit=5")
note("okx-liquidation-probe", "OK" if st == 200 else "FAIL",
     f"HTTP {st} body={body[:200]!r}")

LOG["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
with open(os.path.join(OUT, "fetch_log.json"), "w") as f:
    json.dump(LOG, f, indent=2)
print("DONE")
