#!/usr/bin/env python3
"""Fetch top-200 holders (4 pages x 50) for each top-30 Robinhood meme.
Reuses existing pages 1-2 for the previous top 20; fetches pages 3-4 for
them and pages 1-4 for the 10 new tokens. Pagination via next_page_params
(value + address_hash), as in fetch_page2.py. Saves to top30/holders/.
Also fetches token info (total_supply, holders_count) for new tokens."""
import json, os, sys, time
sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.blockscout/bin")
import blockscout_v2

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23"
TOP30 = json.load(open(f"{BASE}/top30/top30_by_fdv.json"))
OLD = f"{BASE}/holders"
OUT = f"{BASE}/top30/holders"
os.makedirs(OUT, exist_ok=True)

def fetch_page(token, npp=None):
    url = (f"https://api.blockscout.com/4663/api/v2/tokens/{token}/holders"
           f"?page_size=50")
    if npp:
        url += f"&value={npp['value']}&address_hash={npp['address_hash']}"
    return blockscout_v2.fetch(url)

def token_info(token):
    out = blockscout_v2.fetch(f"https://api.blockscout.com/4663/api/v2/tokens/{token}")
    return out

info = {}
old_info = json.load(open(f"{BASE}/token_info.json"))
for t, v in old_info.items():
    info[t] = v

for i, (t, v) in enumerate(sorted(TOP30.items(), key=lambda kv: -kv[1]["fdv"]), 1):
    name = v["name"].split(" / ")[0].replace(" ", "_")
    out = f"{OUT}/{i:02d}_{name}.json"
    pages = []
    # reuse old pages 1-2 ONLY when matched by token address (ranks shift
    # when a new token enters the top 30; filename prefixes are unreliable)
    old_file = None
    for f in os.listdir(OLD):
        d = json.load(open(os.path.join(OLD, f)))
        if d.get("token", "").lower() == t.lower():
            old_file = os.path.join(OLD, f)
            break
    if old_file:
        d = json.load(open(old_file))
        p1 = (d.get("data") or {}).get("items") or []
        p2 = (d.get("page2") or {}).get("items") or []
        npp2 = (d.get("page2") or {}).get("next_page_params")
        pages = [p1, p2]
        last_npp = npp2
        print(f"[{i}/30] {v['name']}: reusing pages 1-2 ({len(p1)+len(p2)} holders)")
    else:
        last_npp = None
    while len(pages) < 4:
        data = fetch_page(t, last_npp)
        items = (data or {}).get("items") or []
        if not items:
            print(f"[{i}/30] {v['name']}: page {len(pages)+1} empty, stopping")
            break
        pages.append(items)
        last_npp = (data or {}).get("next_page_params")
        print(f"[{i}/30] {v['name']}: page {len(pages)} -> {len(items)} holders (total {sum(len(p) for p in pages)})")
        if not last_npp:
            break
        time.sleep(0.6)
    if t not in info:
        ti = token_info(t)
        info[t] = {"name": v["name"], "total_supply": ti.get("total_supply"),
                   "holders_count": ti.get("holders_count"), "decimals": ti.get("decimals"),
                   "type": ti.get("type")}
        time.sleep(0.6)
    json.dump({"token": t, "name": v["name"], "fdv": v["fdv"], "pages": pages},
              open(out, "w"), indent=1)
json.dump(info, open(f"{BASE}/top30/token_info30.json", "w"), indent=1)
print("done")
