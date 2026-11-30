#!/usr/bin/env python3
"""Follow-up detective work:
1. token info (total_supply, holders_count) for all 20 -> true Top1% of supply.
2. earliest 100 transfers (sort=asc) for top-4 tokens -> first buyers.
3. tokentx + token-transfers for the top overlapping wallets -> what are they?
All via blockscout_v2.fetch (surrogate credential)."""
import json, sys
sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.blockscout/bin")
import blockscout_v2

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23"
top20 = json.load(open(f"{BASE}/top20_final.json"))

# 1. token info
infos = {}
for t, v in top20.items():
    try:
        d = blockscout_v2.fetch(f"https://api.blockscout.com/4663/api/v2/tokens/{t}")
        infos[t] = {"name": v["name"], "total_supply": d.get("total_supply"),
                    "holders_count": d.get("holders_count"), "decimals": d.get("decimals"),
                    "type": d.get("type")}
        print(f"{v['name']:22s} supply={d.get('total_supply')} holders={d.get('holders_count')} type={d.get('type')}")
    except Exception as e:
        print(v["name"], "token info error:", e)
json.dump(infos, open(f"{BASE}/token_info.json", "w"), indent=1)

# 2. earliest transfers for top 4 by FDV
ranked = sorted(top20.items(), key=lambda kv: -kv[1]["fdv"])[:4]
for t, v in ranked:
    try:
        d = blockscout_v2.fetch(
            f"https://api.blockscout.com/v2/api?chain_id=4663&module=account&action=tokentx"
            f"&address={t}&sort=asc&page=1&offset=100")
        items = d.get("result") or []
        json.dump({"token": t, "name": v["name"], "items": items},
                  open(f"{BASE}/earliest_{v['name'].split(' / ')[0]}.json", "w"), indent=1)
        print(f"{v['name']}: earliest transfers fetched: {len(items)}")
        for it in items[:5]:
            print("   ", it.get("timeStamp"), it.get("from"), "->", it.get("to"), it.get("value"))
    except Exception as e:
        print(v["name"], "earliest error:", e)

# 3. top overlapping wallets: what are they?
wallets = [
    "0x8366a39cc670b4001a1121b8f6a443a643e40951",  # in 19/20, contract
    "0x2dbaf98620ac5bbe3441f756feff82702d095b1a",  # in 8/20, EOA
    "0xde52c75041371b5e08d8a50b82c63734850628c1",  # in 5/20, EOA
    "0x00000000cf1cd5867be5d90b99a6ebd683bc031c",  # in 5/20, contract
    "0x73d8bd54f7cf5fab43fe4ef40a62d390644946db",  # in 4/20, contract
    "0x267444d099b10fb5ed7c3cc7b7c767adca574952",  # in 3/20, contract, 34.5% share
]
for w in wallets:
    try:
        tx = blockscout_v2.fetch(
            f"https://api.blockscout.com/v2/api?chain_id=4663&module=account&action=tokentx"
            f"&address={w}&sort=desc&page=1&offset=100")
        items = tx.get("result") or []
        toks = sorted({(it.get("tokenAddress") or "").lower() for it in items})
        json.dump({"wallet": w, "tokentx": items},
                  open(f"{BASE}/wallet_{w[:10]}.json", "w"), indent=1)
        print(f"{w}: tokentx {len(items)} in last 100, distinct tokens moved: {len(toks)}")
        print("   sample tokens:", toks[:8])
    except Exception as e:
        print(w, "tokentx error:", e)
print("done")
