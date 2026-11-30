#!/usr/bin/env python3
"""Pull top-100 holders for each of the top-20 Robinhood memes (by FDV).
Saves one raw JSON per token under detective-2026-11-23/holders/."""
import json, subprocess, sys, os

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23"
HELPER = "/home/hatch/workspace/custom-connectors/custom.blockscout/bin/blockscout_v2.py"

top20 = json.load(open(f"{BASE}/top20_by_fdv.json"))
# final 20: drop tokenized stocks NVDA + ANT, backfill with PIPEDOG + VOLT
DROP = {"0xc3e24cefe40ea0a87fec278db817843dab1d5111",  # NVDA tokenized stock
        "0xbbb6c29bcc3a1028a2b54310df73f4f7a3bcb373"}  # ANT tokenized stock
ranked = sorted(top20.items(), key=lambda kv: -kv[1]["fdv"])
final = [(t, v) for t, v in ranked if t not in DROP]
# backfill from trending_all ranks 21-23
allc = json.load(open(f"{BASE}/trending_all.json"))
for t, v in sorted(allc.items(), key=lambda kv: -kv[1]["fdv"]):
    if len(final) >= 20:
        break
    if t not in dict(final) and t not in DROP and v["name"].split(" / ")[0] not in ("cbBTC",):
        final.append((t, v))
final = final[:20]
json.dump({t: v for t, v in final}, open(f"{BASE}/top20_final.json", "w"), indent=1)
print("final 20:")
for i, (t, v) in enumerate(final, 1):
    print(f" {i:2d}. {v['name']:24s} fdv ${v['fdv']:,.0f}")

os.makedirs(f"{BASE}/holders", exist_ok=True)
for i, (t, v) in enumerate(final, 1):
    out = f"{BASE}/holders/{i:02d}_{v['name'].split(' / ')[0].replace(' ','_')}.json"
    if os.path.exists(out):
        print(f"[{i}/20] {v['name']} already fetched, skipping")
        continue
    r = subprocess.run([sys.executable, HELPER, "holders", "--chainid", "4663",
                        "--address", t, "--page-size", "100"],
                       capture_output=True, text=True, timeout=120)
    try:
        data = json.loads(r.stdout) if r.stdout.strip() else {}
    except Exception:
        data = {"parse_error": r.stdout[:300], "stderr": r.stderr[:300]}
    json.dump({"token": t, "name": v["name"], "fdv": v["fdv"],
               "data": data}, open(out, "w"), indent=1)
    n = len((data.get("items") or []))
    print(f"[{i}/20] {v['name']}: {n} holders saved")
print("done")
