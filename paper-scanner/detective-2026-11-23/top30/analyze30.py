#!/usr/bin/env python3
"""Overlap analysis: top 30 Robinhood memes, top 200 holders each.
Outputs top30/analysis30.json with raw + cleaned rankings and per-wallet detail."""
import json, os
from collections import defaultdict

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23/top30"
HOLD = f"{BASE}/holders"
INFO = json.load(open(f"{BASE}/token_info30.json"))
TOP30 = json.load(open(f"{BASE}/top30_by_fdv.json"))
BLOCKED = json.load(open("/home/hatch/workspace/paper-scanner/blocked-devs.json"))

POOLMANAGER = "0x8366a39cc670b4001a1121b8f6a443a643e40951"
BURN = "0x000000000000000000000000000000000000dead"
KNOWN_ROUTER = "0x00000000cf1cd5867be5d90b99a6ebd683bc031c"  # router/protocol contract from top-20 work
INFRA = {POOLMANAGER, BURN, KNOWN_ROUTER}

wallets = defaultdict(lambda: {"tokens": {}, "is_contract": None})
token_order = sorted(TOP30.items(), key=lambda kv: -kv[1]["fdv"])
for rank, (t, v) in enumerate(token_order, 1):
    name = v["name"].split(" / ")[0]
    total = INFO.get(t, {}).get("total_supply")
    total = int(total) if total else None
    fname = None
    for f in os.listdir(HOLD):
        d = json.load(open(os.path.join(HOLD, f)))
        if d.get("token", "").lower() == t.lower():
            fname = os.path.join(HOLD, f)
            break
    if not fname:
        print(f"WARN: no holder file for {name}")
        continue
    d = json.load(open(fname))
    seen = set()
    for page in d.get("pages", []):
        for it in page:
            addr = (it.get("address") or {}).get("hash", "").lower()
            if not addr or addr in seen:
                continue
            seen.add(addr)
            val = int(it.get("value") or 0)
            share = (val / total * 100.0) if total else None
            w = wallets[addr]
            w["tokens"][name] = {"share_pct": share, "rank_in_token": len(seen),
                                 "value": str(val)}
            if w["is_contract"] is None:
                w["is_contract"] = bool((it.get("address") or {}).get("is_contract"))

rows = []
for addr, w in wallets.items():
    rows.append({
        "address": addr,
        "count": len(w["tokens"]),
        "is_contract": w["is_contract"],
        "tokens": w["tokens"],
        "total_share_pct": sum(x["share_pct"] for x in w["tokens"].values()
                               if x["share_pct"] is not None),
        "in_blocked_devs": addr in BLOCKED,
    })
rows.sort(key=lambda r: (-r["count"], -r["total_share_pct"]))
clean = [r for r in rows if r["address"] not in INFRA]

print(f"unique wallets in top-200 lists: {len(rows)}")
print(f"total slots: {sum(len(w['tokens']) for w in wallets.values())}")
print(f"in >=2: {sum(1 for r in rows if r['count']>=2)}  >=3: {sum(1 for r in rows if r['count']>=3)}  >=5: {sum(1 for r in rows if r['count']>=5)}  >=10: {sum(1 for r in rows if r['count']>=10)}")
print("blocked-dev overlap:", [r["address"] for r in rows if r["in_blocked_devs"]])
print("\nTOP 15 RAW:")
for r in rows[:15]:
    print(f"  {r['count']:2d} memes  {r['address']}  contract={r['is_contract']}  total_share={r['total_share_pct']:.2f}%  {sorted(r['tokens'])}")
print("\nTOP 15 CLEANED (excl PoolManager, burn, known router):")
for r in clean[:15]:
    print(f"  {r['count']:2d} memes  {r['address']}  contract={r['is_contract']}  total_share={r['total_share_pct']:.2f}%  {sorted(r['tokens'])}")

json.dump({"unique_wallets": len(rows),
           "rows": rows,
           "clean_rows": clean},
          open(f"{BASE}/analysis30.json", "w"), indent=1)
print("\nsaved analysis30.json")
