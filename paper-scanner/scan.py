#!/usr/bin/env python3
"""Paper-only BSC new-pairs scanner for John's $0.41 -> $10 test (3-4 days).
No trades, no wallet, no keys. Reads only GeckoTerminal public new-pools API.
Rules (from Strategy B, 2026-11-17 chat): liquidity/reserve > $10k, age > 1h,
buys happening in last hour, volume h1 > $0. Paper entry is hypothetical only.
Holders / honeypot checks are NOT in this API - flagged as manual check before
any real trade would ever be considered."""
import json, urllib.request, datetime, sys
URL="https://api.geckoterminal.com/api/v2/networks/bsc/new_pools?page=1"
req=urllib.request.Request(URL, headers={"User-Agent":"Muse-paper-scanner/1.0","Accept":"application/json"})
with urllib.request.urlopen(req, timeout=20) as r:
    data=json.load(r)
now=datetime.datetime.now(datetime.timezone.utc)
rows=[]
for p in data.get("data",[]):
    a=p["attributes"]
    created=datetime.datetime.fromisoformat(a["pool_created_at"].replace("Z","+00:00"))
    age_min=(now-created).total_seconds()/60
    rows.append({
        "pool": p["id"], "name": a["name"], "dex": p["relationships"]["dex"]["data"]["id"],
        "created_at_utc": a["pool_created_at"], "age_min": round(age_min,1),
        "fdv_usd": float(a["fdv_usd"] or 0), "reserve_usd": float(a["reserve_in_usd"] or 0),
        "volume_h1_usd": float(a["volume_usd"]["h1"] or 0),
        "buys_h1": int(a["transactions"]["h1"]["buys"] or 0),
        "sells_h1": int(a["transactions"]["h1"]["sells"] or 0),
        "price_change_h1_pct": float(a["price_change_percentage"]["h1"] or 0),
        "price_usd": a["base_token_price_usd"],
    })
# Pass = reserve >10000 AND age >60min AND buys_h1>=1 AND volume_h1>0
passed=[r for r in rows if r["reserve_usd"]>10000 and r["age_min"]>60 and r["buys_h1"]>=1 and r["volume_h1_usd"]>0]
out={"scanned_at_utc": now.isoformat(), "scanned_at_wib": (now+datetime.timedelta(hours=7)).isoformat(),
     "source": URL, "pools_returned": len(rows), "passed": passed, "all": rows}
print(json.dumps(out, indent=2))
with open("/home/hatch/workspace/paper-scanner/last-scan.json","w") as f: json.dump(out,f,indent=2)
