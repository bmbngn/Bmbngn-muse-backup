#!/usr/bin/env python3
"""What did today's blocked tokens do? For every pool blocked by stage-2 on
2026-11-22, fetch its current GeckoTerminal state + hourly OHLCV and compute
the peak multiple reached AFTER the block, versus the MC at block time.
Writes blocked-check-2026-11-22.json next to this script."""
import json, time, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/paper-scanner"
LOG = f"{BASE}/paper-trades.jsonl"
OUT = f"{BASE}/blocked-check-2026-11-22.json"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-blocked-check/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

rows = [json.loads(l) for l in open(LOG)]
blocked = {}
for r in rows:
    if r.get("type") != "PAPER_BLOCKED_STAGE2":
        continue
    if not r.get("ts_utc", "").startswith("2026-11-22"):
        continue
    p = r["pool"]
    if p not in blocked:
        blocked[p] = r

print(f"{len(blocked)} unique blocked pools today")
results = []
for i, (pool, r) in enumerate(sorted(blocked.items())):
    net, addr = pool.split("_", 1)
    block_ts = datetime.fromisoformat(r["ts_utc"].replace("Z", "+00:00")).timestamp()
    entry_mc = r.get("entry_mc")
    rec = {"pool": pool, "name": r.get("name"), "network": net,
           "reason": (r.get("reasons") or ["?"])[0],
           "blocked_utc": r["ts_utc"], "entry_mc": entry_mc}
    try:
        d = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{addr}")
        a = d["data"]["attributes"]
        rec["fdv_now"] = a.get("fdv_usd")
        rec["reserve_now"] = a.get("reserve_in_usd")
        rec["h24_pct"] = a.get("price_change_percentage", {}).get("h24")
        rec["now_vs_block"] = (a.get("fdv_usd") or 0) / entry_mc if entry_mc else None
    except Exception as e:
        rec["pool_error"] = str(e)
    time.sleep(2.2)
    try:
        o = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{addr}/ohlcv/hour?aggregate=1&limit=48&currency=USD")
        candles = o["data"]["attributes"]["ohlcv_list"]
        # baseline: candle containing block time, else first candle after it
        base = None
        for c in candles:
            if c[0] <= block_ts:
                base = c
        if base is None and candles:
            base = candles[0]
        if base:
            base_open = base[1]
            peak = max(c[2] for c in candles if c[0] >= base[0])
            rec["peak_x"] = peak / base_open if base_open else None
            rec["peak_price"] = peak
            rec["base_price"] = base_open
    except Exception as e:
        rec["ohlcv_error"] = str(e)
    time.sleep(2.2)
    results.append(rec)
    print(f"[{i+1}/{len(blocked)}] {r.get('name')} {rec['reason']} peak_x={rec.get('peak_x')} now_vs_block={rec.get('now_vs_block')}")

json.dump({"checked_utc": datetime.now(timezone.utc).isoformat(), "results": results},
          open(OUT, "w"), indent=1)

peaks = [r["peak_x"] for r in results if r.get("peak_x")]
nowv = [r["now_vs_block"] for r in results if r.get("now_vs_block") is not None]
print("\n=== SUMMARY ===")
print(f"pools checked: {len(results)}")
print(f"with peak data: {len(peaks)}")
if peaks:
    print(f"max peak_x: {max(peaks):.2f}")
    print(f"peaked >=2x: {sum(1 for x in peaks if x >= 2)}  >=3.5x: {sum(1 for x in peaks if x >= 3.5)}  >=5x: {sum(1 for x in peaks if x >= 5)}")
print(f"now >= block MC: {sum(1 for x in nowv if x >= 1)} of {len(nowv)}")
print(f"now < 10% of block MC (dead/rugged): {sum(1 for x in nowv if x < 0.1)} of {len(nowv)}")
top = sorted([r for r in results if r.get('peak_x')], key=lambda r: -r['peak_x'])[:8]
print("top peaks:")
for r in top:
    print(f"  {r['peak_x']:.2f}x  {r['name']} ({r['network']}) {r['reason']} now_vs_block={r.get('now_vs_block')}")
