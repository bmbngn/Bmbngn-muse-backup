#!/usr/bin/env python3
"""Stage 1: discover + download traditional RWA 1h candles from CEXs OTHER
than Gate and Binance (siblings cover those).

Venues:
  - OKX: spot xStocks (X<BASE>-USDT) + USDT-margined stock perps (<BASE>-USDT-SWAP)
  - Bitget: USDT-margined stock/index perps (<BASE>USDT, incl. <BASE>STOCKUSDT family)
  - KuCoin: USDT-margined stock perps (<BASE>USDTM)
  - Kraken: spot PAXG/XAUT only (xStocks are listed per Kraken support - 131
    assets - but NOT exposed via the public REST API: AssetPairs/Assets/OHLC
    have no AAPLx etc.; OHLC?pair=AAPLxUSD -> EGeneral:Invalid arguments)
  - Bybit: UNREACHABLE from this VM (CloudFront country block on
    api.bybit.com and api.bytick.com) - recorded, not downloaded.

Universe rule: base must be in the Gate RWA set (stocks/indices/metals/
commodities/forex from contracts.json, the sibling's universe) OR in the
MANUAL_ADDITIONS below (verified well-known stocks/ETFs/indices missing from
Gate's list). Excluded everywhere: USDC/USDT stablecoin pairs, BITO/IBIT
(BTC ETFs, same exclusion as the Gate script), SPX (SPX6900 memecoin ~$0.27
on every venue, NOT the S&P 500 index), ONDO (platform token), plain crypto
tickers that collide with stock tickers (DIAUSDT, XCH, XDP, ...).

Bars: 1h, bar OPEN time as epoch seconds, columns t,o,h,l,c,v (same format
as the Binance sibling: <venue>/<BASE>_spot|candles_1h.csv). Keep t <
2026-11-28T00:00Z. Paging (all verified live 2026-11-28): OKX backward via
`after` cursor (`before` alone is ignored) - NOTE OKX retains only ~60 days
of 1h candles (verified: XAU, listed Apr 2025, and AAPL both start exactly
2026-09-29T06:00Z, 1434 rows; earlier 1h history is not retrievable via the
public candles/history-candles endpoints); Bitget via HISTORY-candles
(limit 200, bars selected by close <= endTime, cursor = first open ts) -
the regular /candles endpoint silently drops the pre-Oct-28 segment for
old endTimes, so it must not be used for backfill; KuCoin futures forward
in 190h windows (200 rows/call cap, earliest-first, from/to in ms,
intermittent 400302 geo-block retried); Kraken OHLC returns at most the
last 720 committed 1h bars (~30 days) whatever `since` is given.
Resume-safe via .done markers.
"""
import csv, json, os, subprocess, sys, time
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CUTOFF = 1795824000          # 2026-11-28 00:00 UTC
FLOOR = 1420070400           # 2015-01-01, paging stops when empty anyway
LOG = os.path.join(BASE_DIR, "download_other_cex.log")

def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as f:
        f.write(msg + "\n")

def fetch_json(url, timeout=60, retries=2):
    for attempt in range(retries + 1):
        try:
            out = subprocess.run(["curl", "-sSf", "--max-time", str(timeout), url],
                                 capture_output=True, timeout=timeout + 10)
            out.check_returncode()
            return json.loads(out.stdout.decode("utf-8"))
        except Exception as e:
            if attempt == retries:
                raise RuntimeError(f"fetch failed {url}: {e}")
            time.sleep(2 * (attempt + 1))

def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# ---------------- universe ----------------
contracts = json.load(open(os.path.join(BASE_DIR, "contracts.json")))
GATE_RWA = {c["name"].replace("_USDT", "") for c in contracts
            if c.get("contract_type") in ("stocks", "indices", "metals", "commodities", "forex")}
GATE_TYPE = {c["name"].replace("_USDT", ""): c.get("contract_type") for c in contracts
             if c.get("contract_type") in ("stocks", "indices", "metals", "commodities", "forex")}
EXCLUDE = {"USDC", "USDT", "BITO", "IBIT", "SPX", "USDEX"}

# Verified well-known traditional assets NOT in Gate's RWA set.
# *_UNVERIFIED: only ever seen inside OKX's stock family (X-spot + swap agree
# on price, never listed as a plain crypto spot pair) - downloaded, flagged.
MANUAL = {
    "AEHR": "stocks", "AMC": "stocks", "BB": "stocks", "CRWD": "stocks",
    "ON": "stocks", "OSCR": "stocks", "POET": "stocks", "RIOT": "stocks",
    "SIMO": "stocks", "TQQQ": "indices", "USO": "commodities",
    "US100": "indices", "US500": "indices", "JP225": "indices",
    "SP500": "indices", "DIA": "indices", "STX": "stocks", "NOK": "stocks",
    "RTX": "stocks", "CVX": "stocks", "C": "stocks", "T": "stocks",
    "DASH": "stocks", "ACN": "stocks",
    "FLY": "stocks?", "FWDI": "stocks?", "LYTE": "stocks?", "QNT": "stocks?",
}
MANUAL_OKX_SPOT = {"AEHR", "AMC", "BB", "CRWD", "ON", "OSCR", "POET", "RIOT",
                   "SIMO", "TQQQ", "USO", "FLY", "FWDI", "LYTE", "QNT"}
MANUAL_OKX_SWAP = MANUAL_OKX_SPOT | {"US100", "US500", "JP225"}
MANUAL_BITGET = {"SP500", "JP225"}   # plain <BASE>USDT
# Bitget <BASE>STOCKUSDT family -> underlying base
BITGET_STOCK_FAMILY = {"ACN": "ACNSTOCK", "STX": "STXSTOCK", "NOK": "NOKSTOCK",
                       "QNT": "QNTSTOCK", "RTX": "RTXSTOCK", "BB": "BBSTOCK",
                       "DIA": "DIASTOCK", "CVX": "CVXSTOCK", "C": "CSTOCK",
                       "T": "TSTOCK", "DASH": "DASHSTOCK"}
# NOTE: USDESTOCKUSDT exists on Bitget but USDE is Ethena's synthetic dollar
# (crypto) - excluded. DIAUSDT/SPXUSDT on Bitget are crypto (DIA oracle token
# ~$0.12, SPX6900 ~$0.27) - excluded; the real ones are DIASTOCK/SP500.

def rwa_type(base):
    if base in GATE_TYPE:
        return GATE_TYPE[base]
    return MANUAL.get(base, "stocks?")

def load_json(name):
    return json.load(open(os.path.join(BASE_DIR, name)))

okx_spot = load_json("okx_spot.json")["data"]
okx_swap = load_json("okx_swap.json")["data"]
bitget_fut = load_json("bitget_fut.json")["data"]
kucoin_fut = load_json("kucoin_fut.json")["data"]
kraken_pairs = load_json("kraken_pairs.json")["result"]

# ---------------- build instrument lists ----------------
def build():
    uni = {}
    # OKX spot: X<BASE>-USDT (xStocks), + PAXG/XAUT spot
    spot_by_base = {}
    for x in okx_spot:
        spot_by_base.setdefault(x["baseCcy"], []).append(x)
    okx_spot_bases = {b[1:] for b in spot_by_base if b.startswith("X") and len(b) > 1}
    for base in sorted((GATE_RWA & okx_spot_bases) | MANUAL_OKX_SPOT):
        if base in EXCLUDE:
            continue
        cands = spot_by_base.get("X" + base, [])
        inst = next((c for c in cands if c["quoteCcy"] == "USDT"), None) or \
               (cands[0] if cands else None)
        if inst:
            uni.setdefault(("okx", base, "spot"), inst["instId"])
    for base in ("PAXG", "XAUT"):
        inst = next((c for c in okx_spot if c["baseCcy"] == base and c["quoteCcy"] == "USDT"), None)
        if inst:
            uni.setdefault(("okx", base, "spot"), inst["instId"])
    # OKX swap: <BASE>-USDT-SWAP
    swap_bases = {x["instId"].split("-")[0] for x in okx_swap}
    for base in sorted((GATE_RWA & swap_bases) | MANUAL_OKX_SWAP):
        if base in EXCLUDE:
            continue
        uni.setdefault(("okx", base, "perp"), f"{base}-USDT-SWAP")
    # Bitget futures: <BASE>USDT
    def bg_base(s):
        return s[:-4] if s.endswith("USDT") else s
    bg_bases = {bg_base(t["symbol"]) for t in bitget_fut}
    for base in sorted((GATE_RWA & bg_bases) | MANUAL_BITGET):
        if base in EXCLUDE:
            continue
        uni.setdefault(("bitget", base, "perp"), f"{base}USDT")
    for base, fam in BITGET_STOCK_FAMILY.items():
        uni.setdefault(("bitget", base, "perp"), f"{fam}USDT")
    # KuCoin futures: <BASE>USDTM
    kc_bases = {c.get("baseCurrency", "") for c in kucoin_fut}
    for base in sorted(GATE_RWA & kc_bases):
        if base in EXCLUDE:
            continue
        uni.setdefault(("kucoin", base, "perp"), f"{base}USDTM")
    # Kraken spot: PAXG/XAUT vs USD and USDT where the pair exists
    for key, v in kraken_pairs.items():
        if v["base"] in ("PAXG", "XAUT") and v["quote"] in ("ZUSD", "USDT"):
            quote = "USD" if v["quote"] == "ZUSD" else "USDT"
            uni.setdefault(("kraken", v["base"], "spot"), f"{v['base']}{quote}")
    return uni

# ---------------- downloaders ----------------
def fetch_page(url, ok, timeout=60, retries=3):
    """Fetch JSON; retry on transport error OR venue error code. `ok(d)` True
    means the payload is a usable (possibly empty) page."""
    last_err = None
    for attempt in range(retries + 1):
        try:
            d = fetch_json(url, timeout=timeout, retries=0)
            if ok(d):
                return d
            last_err = RuntimeError(f"venue error payload: {str(d)[:200]}")
        except Exception as e:
            last_err = e
        time.sleep(2 * (attempt + 1))
    raise last_err

def dl_okx(inst_id):
    # OKX `after` = backward cursor: returns newest-first candles with
    # ts < after. (`before` alone is ignored by the API - verified.)
    rows = {}
    after = CUTOFF * 1000
    while True:
        url = (f"https://www.okx.com/api/v5/market/candles?instId={inst_id}"
               f"&bar=1H&after={after}&limit=300")
        d = fetch_page(url, lambda x: x.get("code") == "0")
        data = d.get("data", [])
        if not data:
            break
        for r in data:
            t = int(r[0]) // 1000
            if t < CUTOFF and t >= FLOOR:
                rows[t] = (r[1], r[2], r[3], r[4], r[5])
        after = int(data[-1][0])  # oldest (exclusive cursor)
        if len(data) < 300:
            break
        time.sleep(0.12)
    return rows

def dl_bitget(symbol):
    # Use the HISTORY candles endpoint (limit max 200): the regular
    # /candles endpoint has a windowing quirk - for endTime before ~Nov 10
    # it returns only data from Oct 28 06:00 onward, silently dropping the
    # Sep 29-Oct 28 segment (verified: Nov 9 page pinned at Oct 28, Nov 10
    # page reaches Sep 29; history endpoint pages cleanly past it, 0 close
    # mismatches vs regular in overlap). history-candles selects bars by
    # CLOSE time <= endTime, so the next cursor is exactly the first open
    # ts of the previous page (no -1ms, else a 1h gap appears).
    rows = {}
    end = CUTOFF * 1000
    while True:
        url = ("https://api.bitget.com/api/v2/mix/market/history-candles"
               f"?symbol={symbol}&productType=USDT-FUTURES&granularity=1H"
               f"&endTime={end}&limit=200")
        d = fetch_page(url, lambda x: x.get("code") == "00000")
        data = d.get("data") or []
        if not data:
            break
        for r in data:
            t = int(r[0]) // 1000
            if t < CUTOFF and t >= FLOOR:
                rows[t] = (r[1], r[2], r[3], r[4], r[5])
        end = int(data[0][0])  # first open ts; bars close <= endTime
        if len(data) < 200:
            break
        time.sleep(0.10)
    return rows

def dl_kucoin(symbol):
    # KuCoin futures kline: cap 200 rows/call, earliest-first within the
    # from/to window; from/to are MILLISECONDS. A wide first probe returns
    # the earliest 200 rows, i.e. the listing date - forward-page 190h
    # windows from there (paging from 2015 would waste ~500 empty calls).
    # (Also: the API intermittently returns code 400302 "IP from restricted
    # area" - fetch_page retries those.)
    rows = {}
    end_ms = CUTOFF * 1000
    url0 = ("https://api-futures.kucoin.com/api/v1/kline/query"
            f"?symbol={symbol}&granularity=60&from={FLOOR * 1000}&to={end_ms}")
    d = fetch_page(url0, lambda x: x.get("code") == "200000")
    data = d.get("data", [])
    if not data:
        return rows
    for r in data:
        t = int(r[0]) // 1000
        if t < CUTOFF and t >= FLOOR:
            rows[t] = (str(r[1]), str(r[2]), str(r[3]), str(r[4]), str(r[5]))
    if len(data) < 200:
        return rows
    start_ms = int(data[-1][0]) + 3600 * 1000
    time.sleep(0.15)
    while start_ms < end_ms:
        win_end = min(start_ms + 190 * 3600 * 1000, end_ms)
        url = ("https://api-futures.kucoin.com/api/v1/kline/query"
               f"?symbol={symbol}&granularity=60&from={start_ms}&to={win_end}")
        d = fetch_page(url, lambda x: x.get("code") == "200000")
        data = d.get("data", [])
        for r in data:
            t = int(r[0]) // 1000
            if t < CUTOFF and t >= FLOOR:
                rows[t] = (str(r[1]), str(r[2]), str(r[3]), str(r[4]), str(r[5]))
        if not data:
            start_ms = win_end
            continue
        start_ms = int(data[-1][0]) + 3600 * 1000  # last returned + 1h
        if len(data) < 200:
            start_ms = win_end
        time.sleep(0.15)
    return rows

def dl_kraken(pair):
    # Kraken public OHLC returns at most the last 720 committed 1h bars
    # (window clamps to [now-720h, now] whatever `since` is given) - verified
    # with since=2020/2023/2026-10-29, all returned Oct 29-Nov 28 2026.
    # So Kraken 1h history is ~30 days max via the public API. One call.
    url = f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60&since=0"
    d = fetch_page(url, lambda x: not x.get("error"))
    res = d.get("result", {})
    rows = {}
    for r in res.get(pair, []):
        t = int(r[0])
        if t < CUTOFF and t >= FLOOR:
            rows[t] = (str(r[1]), str(r[2]), str(r[3]), str(r[4]), str(r[6]))
    time.sleep(0.5)
    return rows

DL = {"okx": dl_okx, "bitget": dl_bitget, "kucoin": dl_kucoin, "kraken": dl_kraken}

# ---------------- main ----------------
def main():
    only = sys.argv[1:] or None  # optional venue filter, e.g. okx bitget
    shard = None
    if only:
        rest = []
        for a in only:
            if a.startswith("--shard="):
                i, n = a[len("--shard="):].split("/")
                shard = (int(i), int(n))
            else:
                rest.append(a)
        only = rest or None
    uni = build()
    log(f"Universe: {len(uni)} instrument series")
    by_venue = {}
    for k in sorted(uni):
        by_venue.setdefault(k[0], []).append(k)
    for v, ks in sorted(by_venue.items()):
        log(f"  {v}: {len(ks)} series "
            f"({len(set(k[1] for k in ks))} distinct underlyings)")
    summary_path = os.path.join(BASE_DIR, "other-cex-download-summary.json")
    if only and len(only) == 1:
        # Per-venue summary when run in parallel (avoids clobbering the
        # shared file); merge afterwards.
        suffix = f"-{only[0]}"
        if shard:
            suffix += f"-shard{shard[0]}"
        summary_path = os.path.join(
            BASE_DIR, f"other-cex-download-summary{suffix}.json")
    summary = json.load(open(summary_path)) if os.path.exists(summary_path) else {}
    total = len(uni)
    for i, (venue, base, kind) in enumerate(sorted(uni)):
        if only and venue not in only:
            continue
        if shard and (i % shard[1]) != shard[0]:
            continue
        inst = uni[(venue, base, kind)]
        key = f"{venue}|{base}|{kind}|{inst}"
        out_dir = os.path.join(BASE_DIR, venue, f"{base}_{kind}")
        os.makedirs(out_dir, exist_ok=True)
        csv_path = os.path.join(out_dir, "candles_1h.csv")
        done_marker = os.path.join(out_dir, ".done")
        if os.path.exists(done_marker) and os.path.exists(csv_path):
            log(f"[{i+1}/{total}] {venue} {base} {kind} {inst} skip (done)")
            continue
        try:
            rows = DL[venue](inst)
        except Exception as e:
            log(f"[{i+1}/{total}] {venue} {base} {kind} {inst} FAILED: {e}")
            summary[key] = {"venue": venue, "base": base, "kind": kind,
                            "instrument": inst, "type": rwa_type(base),
                            "status": f"failed: {e}", "rows": 0}
            time.sleep(1)
            continue
        ts_sorted = sorted(rows)
        with open(csv_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t", "o", "h", "l", "c", "v"])
            for t in ts_sorted:
                o, h, l, c, v = rows[t]
                w.writerow([t, o, h, l, c, v])
        missing = 0
        for a, b in zip(ts_sorted, ts_sorted[1:]):
            gap = (b - a) // 3600 - 1
            if gap > 0:
                missing += gap
        first = iso(ts_sorted[0]) if ts_sorted else None
        last = iso(ts_sorted[-1]) if ts_sorted else None
        summary[key] = {"venue": venue, "base": base, "kind": kind,
                        "instrument": inst, "type": rwa_type(base),
                        "status": "ok" if ts_sorted else "no_candles",
                        "first": first, "last": last,
                        "rows": len(ts_sorted), "missing_hours": missing}
        with open(done_marker, "w") as f:
            f.write(f"rows={len(ts_sorted)}\n")
        log(f"[{i+1}/{total}] {venue} {base} {kind} {inst} "
            f"rows={len(ts_sorted)} first={first} last={last} missing_h={missing}")
        json.dump(summary, open(summary_path, "w"), indent=2)
    json.dump(summary, open(summary_path, "w"), indent=2)
    log("DONE")

if __name__ == "__main__":
    main()
