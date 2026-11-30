#!/usr/bin/env python3
"""Fetch holders page 2 (ranks 51-100) for each token using the saved
next_page_params, via the Blockscout helper's surrogate fetch."""
import json, glob, os, sys, urllib.parse
sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.blockscout/bin")
import blockscout_v2

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23"
for f in sorted(glob.glob(f"{BASE}/holders/*.json")):
    d = json.load(open(f))
    npp = (d.get("data") or {}).get("next_page_params")
    if not npp:
        print(d["name"], "no page 2")
        continue
    if "page2" in d:
        print(d["name"], "page 2 already saved")
        continue
    url = (f"https://api.blockscout.com/4663/api/v2/tokens/{d['token']}/holders"
           f"?page_size=50&value={npp['value']}&address_hash={npp['address_hash']}")
    data = blockscout_v2.fetch(url)
    d["page2"] = data
    json.dump(d, open(f, "w"), indent=1)
    print(d["name"], "page2 items:", len((data or {}).get("items") or []))
print("done")
