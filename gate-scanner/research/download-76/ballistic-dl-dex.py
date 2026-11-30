#!/usr/bin/env python3
"""Ballistic DEX download, final plan for LIBRA / YZY / CAR (no Binance pair,
no Gate spot pair, no other free CEX pair found — see manifest for the full
list of venues tried).

Two layers per coin:
 (a) 15m OHLCV from GeckoTerminal (free, no key) -> {coin}_klines15/.
     Free API only serves the past 180 days, so this covers ~2026-06-01 ->
     2026-11-27 only. Bars exist only where trades happened (no zero-volume
     filler); gaps = no trades in that 15m window.
 (b) 1h close-only bars from CoinGecko market_chart/range (free, no key)
     -> {coin}_klines1h/. Free API only serves the past 365 days, so this
     covers 2025-11-28 -> 2026-11-27 in 90-day chunks (hourly granularity).
     OHLC is approximated as O=H=L=C=sampled hourly price (CoinGecko
     returns point samples, not true OHLC); volume is the per-point volume
     as reported. THE FEB 2025 LIBRA/CAR PUMPS AND THE AUG 2025 YZY PUMP
     ARE NOT IN ANY FREE REACHABLE HISTORY — both layers start after them.

Pools (verified via GeckoTerminal pool endpoint + Dexscreener pair check):
  LIBRA solana_DywR4cjNLhPy1dV9tBShpCbXoAAq3LN3Wajj9Gw64co9 (Raydium LIBRA/SOL, created 2025-02-14T22:02:29Z)
  YZY   solana_DQ9weJhfiU4iL5LUoeshDrm5KxDHCMiSbnnKJz7buMcf (Meteora YZY/USDC, created 2025-08-17T14:06:00Z)
  CAR   solana_Bx5pAzBqbuYH5yT93XCoShDka6d6vz9AzBddG7zE9syh (Raydium CAR/SOL, created 2025-02-09T22:29:29Z)
CoinGecko ids: libra-5 (mint Bo9jh3wsmcC2AjakLWzNmKJ3SgtZmXEcSaW7L2FAvUsU),
yzy (mint DrZ26cKJDksVRWib3DVVsjo9eeXccc7hKhDJviiYEEZY),
central-african-republic-meme (mint 7oBYdEhV4GkXC19ZfgAvXpJWp2Rn9pm1Bx2cVNxFpump,
== Dexscreener pair base mint)."""
import os, urllib.request, urllib.error, json, zipfile, io, time
from datetime import datetime, timezone
from collections import defaultdict

OUT = os.path.expanduser("~/workspace/gate-scanner/research/data")
END_15M_MS = 1795823100000  # 2026-11-27 23:45 UTC
END_1H_MS = 1795820400000   # 2026-11-27 23:00 UTC
COINS = {
    "LIBRA": {"pool": "DywR4cjNLhPy1dV9tBShpCbXoAAq3LN3Wajj9Gw64co9",
              "created": 1739570549, "cg": "libra-5"},
    "YZY":   {"pool": "DQ9weJhfiU4iL5LUoeshDrm5KxDHCMiSbnnKJz7buMcf",
              "created": 1755441960, "cg": "yzy"},
    "CAR":   {"pool": "Bx5pAzBqbuYH5yT93XCoShDka6d6vz9AzBddG7zE9syh",
              "created": 1739140169, "cg": "central-african-republic-meme"},
}
# 90-day chunks inside the CoinGecko 365-day window (2025-11-28 -> 2026-11-28).
# All spans <=90d so granularity stays hourly (a >90d span flips to daily).
CHUNKS = [
    (1764288000, 1772064000),  # 2025-11-28 -> 2026-02-26
    (1772064000, 1779840000),  # 2026-02-26 -> 2026-05-27
    (1779840000, 1787616000),  # 2026-05-27 -> 2026-08-25
    (1787616000, 1795392000),  # 2026-08-25 -> 2026-11-23
    (1795392000, 1795824000),  # 2026-11-23 -> 2026-11-28
]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0",
                                              "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def write_zips(sym, interval, groups):
    """groups: {key(YYYY-MM or YYYY-MM-DD): [csv lines]}.
    Dir suffix follows the existing layout: 15m bars live in _klines15
    (NOT _klines15m); 1h bars in _klines1h. File names keep -15m- / -1h-."""
    suffix = "15" if interval == "15m" else interval
    d = os.path.join(OUT, f"{sym.lower()}_klines{suffix}")
    os.makedirs(d, exist_ok=True)
    for key in sorted(groups):
        fn = f"{sym}USDT-{interval}-{key}.zip"
        inner = f"{sym}USDT-{interval}-{key}.csv"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(inner, ("\n".join(groups[key]) + "\n").encode())
        with open(os.path.join(d, fn), "wb") as f:
            f.write(buf.getvalue())
    print(f"  wrote {len(groups)} zips to {d}", flush=True)

for sym, cfg in COINS.items():
    # ---- (a) GeckoTerminal 15m, page back to pool creation ----
    print(f"{sym} (a) GeckoTerminal 15m", flush=True)
    bars = {}
    before = None
    calls = 0
    wall = None
    while True:
        url = (f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{cfg['pool']}"
               f"/ohlcv/minute?aggregate=15&limit=1000"
               + (f"&before_timestamp={before}" if before else ""))
        try:
            d = get(url)
        except urllib.error.HTTPError as e:
            if e.code == 401:
                wall = before
                print(f"  180-day free wall hit at before={datetime.fromtimestamp(before, tz=timezone.utc) if before else 'now'} (HTTP 401); stopping paging", flush=True)
                break
            raise
        calls += 1
        rows = d["data"]["attributes"]["ohlcv_list"]
        if not rows:
            break
        new = 0
        for ts, o, h, l, c, v in rows:
            if ts not in bars:
                bars[ts] = [o, h, l, c, v]
                new += 1
        oldest = min(ts for ts, *_ in rows)
        print(f"  call {calls}: {len(rows)} rows, oldest "
              f"{datetime.fromtimestamp(oldest, tz=timezone.utc)}, new {new}, total {len(bars)}", flush=True)
        if new == 0 or oldest <= cfg["created"]:
            break
        before = oldest
        time.sleep(2.2)
    # volume reconciliation vs pool h24 (using actual now, not newest bar)
    try:
        p = get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{cfg['pool']}")
        vol24 = float(p["data"]["attributes"].get("volume_usd", {}).get("h24") or 0)
        now = int(time.time())
        s24 = sum(v for ts, (_, _, _, _, v) in bars.items() if ts > now - 86400)
        print(f"  volume check (now-based): sum(last 24h bars)={s24:.4f} vs pool volume_usd.h24={vol24:.4f}", flush=True)
    except Exception as e:
        print(f"  volume check failed: {e}", flush=True)
    kept = sorted(ts for ts in bars if ts * 1000 <= END_15M_MS)
    print(f"  kept {len(kept)} 15m bars, first {datetime.fromtimestamp(kept[0], tz=timezone.utc)} "
          f"last {datetime.fromtimestamp(kept[-1], tz=timezone.utc)}", flush=True)
    groups = defaultdict(list)
    for ts in kept:
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        key = dt.strftime("%Y-%m") if dt < datetime(2026, 11, 1, tzinfo=timezone.utc) else dt.strftime("%Y-%m-%d")
        o, h, l, c, v = bars[ts]
        ms = ts * 1000
        groups[key].append(f"{ms},{o:.8f},{h:.8f},{l:.8f},{c:.8f},{v:.8f},{ms + 899999},0,0,0,0,0")
    write_zips(sym, "15m", groups)

    # ---- (b) CoinGecko hourly, 90-day range chunks ----
    print(f"{sym} (b) CoinGecko 1h ({cfg['cg']})", flush=True)
    pts = {}   # ts_ms -> (price, volume)
    for frm, to in CHUNKS:
        d = get(f"https://api.coingecko.com/api/v3/coins/{cfg['cg']}/market_chart/range"
                f"?vs_currency=usd&from={frm}&to={to}")
        pr, vo = d["prices"], d.get("total_volumes", [])
        volmap = {t: v for t, v in vo}
        if len(pr) > 1:
            spacings = sorted({(pr[i + 1][0] - pr[i][0]) // 1000 for i in range(len(pr) - 1)})
            print(f"  chunk {datetime.fromtimestamp(frm, tz=timezone.utc).date()}->{datetime.fromtimestamp(to, tz=timezone.utc).date()}: "
                  f"{len(pr)} pts, spacings(s) {spacings[:4]}", flush=True)
        for t, price in pr:
            if t not in pts:
                pts[t] = (price, volmap.get(t, 0))
        time.sleep(7)
    kept1h = sorted(t for t in pts if t <= END_1H_MS)
    print(f"  kept {len(kept1h)} 1h pts, first {datetime.fromtimestamp(kept1h[0] // 1000, tz=timezone.utc)} "
          f"last {datetime.fromtimestamp(kept1h[-1] // 1000, tz=timezone.utc)}", flush=True)
    groups = defaultdict(list)
    for t in kept1h:
        dt = datetime.fromtimestamp(t // 1000, tz=timezone.utc)
        key = dt.strftime("%Y-%m") if dt < datetime(2026, 11, 1, tzinfo=timezone.utc) else dt.strftime("%Y-%m-%d")
        price, vol = pts[t]
        ms = (t // 1000) * 1000
        groups[key].append(f"{ms},{price:.8f},{price:.8f},{price:.8f},{price:.8f},{vol:.8f},{ms + 3599999},0,0,0,0,0")
    write_zips(sym, "1h", groups)

print("done")
