#!/usr/bin/env python3
"""Run find_replacement for every failed winner slot, with exclusions."""
import sys, os, json
WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
from find_replacement import find

HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
MAN = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-charts/manifest-a.json")))}
VER = json.load(open(os.path.join(WORK, "verify_a.json")))
OUT = os.path.join(WORK, "replacements.json")

res = {}
if os.path.exists(OUT):
    try:
        res = json.load(open(OUT))
    except Exception:
        res = {}

failed = []
for pid in sorted(VER):
    for slot in ("winner1", "winner2"):
        if VER[pid][slot]["verdict"] != "KEEP":
            failed.append((pid, slot))
print(f"failed slots: {len(failed)}", flush=True)

for pid, slot in failed:
    if pid in res and slot in res[pid]:
        print(f"{pid} {slot}: already done, skip", flush=True)
        continue
    excl = set()
    for s in ("winner1", "winner2", "loser"):
        e = MAN[pid][s]
        excl.add((e["coin"], e["tf"], e["date_utc"]))
    # exclude the other winner's replacement if already found
    other = "winner2" if slot == "winner1" else "winner1"
    if pid in res and other in res[pid] and res[pid][other]:
        r = res[pid][other]
        excl.add((r["coin"], r["tf"], r["date_utc"]))
    print(f"--- searching {pid} {slot} (excl {len(excl)})", flush=True)
    best = find(pid, slot, excl)
    res.setdefault(pid, {})[slot] = best
    json.dump(res, open(OUT, "w"), indent=1)
    print(f"--- {pid} {slot}: {'FOUND ' + str(best['coin']) + ' ' + best['tf'] + ' ' + best['date_utc'] if best else 'NONE'}", flush=True)

print("DONE " + OUT, flush=True)
