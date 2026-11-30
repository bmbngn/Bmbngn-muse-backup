#!/usr/bin/env python3
"""Analyse the 20 holder lists: overlap, concentration, blocked-dev cross-check."""
import json, os, glob
from collections import Counter, defaultdict

BASE = "/home/hatch/workspace/paper-scanner/detective-2026-11-23"
top20 = json.load(open(f"{BASE}/top20_final.json"))
blocked = json.load(open("/home/hatch/workspace/paper-scanner/blocked-devs.json"))
blocked_l = {k.lower(): v for k, v in blocked.items()}

tokens = []  # (name, token, fdv, [(addr, value, is_contract)])
for f in sorted(glob.glob(f"{BASE}/holders/*.json")):
    d = json.load(open(f))
    items = (d.get("data") or {}).get("items") or []
    items += ((d.get("page2") or {}).get("items") or [])
    holders = []
    for it in items:
        addr = (it.get("address") or {}).get("hash", "").lower()
        holders.append((addr, int(it.get("value") or 0),
                        bool((it.get("address") or {}).get("is_contract"))))
    tokens.append((d["name"], d["token"], d["fdv"], holders))

print(f"tokens with holder data: {len(tokens)}")
for name, tok, fdv, h in tokens:
    total = sum(v for _, v, _ in h)
    top1 = max(h, key=lambda x: x[1]) if h else (None, 0, False)
    print(f"  {name:22s} holders={len(h):3d} top1={top1[1]/total*100 if total else 0:5.1f}% "
          f"{'CONTRACT' if top1[2] else 'EOA     '} top10={sum(v for _,v,_ in sorted(h,key=lambda x:-x[1])[:10])/total*100 if total else 0:5.1f}%")

# overlap: wallet -> set of token names + total share
wallet_tokens = defaultdict(set)
wallet_share = defaultdict(float)
wallet_contract = {}
for name, tok, fdv, h in tokens:
    total = sum(v for _, v, _ in h) or 1
    for addr, val, is_c in h:
        wallet_tokens[addr].add(name)
        wallet_share[addr] += val / total * 100
        wallet_contract[addr] = is_c
multi = {a: ts for a, ts in wallet_tokens.items() if len(ts) >= 2}
print(f"\nunique wallets in top-100s: {len(wallet_tokens)}; in >=2 memes: {len(multi)}; >=3: {sum(1 for ts in multi.values() if len(ts)>=3)}; >=5: {sum(1 for ts in multi.values() if len(ts)>=5)}")
print("\nTOP OVERLAPPING WALLETS (count, total share %, contract?, in blocked list?):")
for a, ts in sorted(multi.items(), key=lambda kv: (-len(kv[1]), -wallet_share[kv[0]]))[:30]:
    print(f"  {a}  n={len(ts)} share={wallet_share[a]:.1f}% {'CONTRACT' if wallet_contract[a] else 'EOA'} "
          f"blocked={a in blocked_l} tokens={sorted(ts)}")

print("\nBLOCKED-DEV OVERLAP (any wallet in top-100s that is a known rug dev):")
found = 0
for a, ts in wallet_tokens.items():
    if a in blocked_l:
        found += 1
        print(f"  {a} in {sorted(ts)} reason={blocked_l[a].get('reason')} count={blocked_l[a].get('count')}")
print("  total blocked devs appearing:", found, "of", len(blocked))

# save structured results for the report
out = {
    "tokens": [{"name": n, "token": t, "fdv": f, "holders": len(h),
                "top1_pct": (max(h, key=lambda x: x[1])[1] / sum(v for _, v, _ in h) * 100 if h else 0)}
               for n, t, f, h in tokens],
    "overlap_top30": [{"wallet": a, "n_memes": len(ts), "share_pct": round(wallet_share[a], 2),
                       "is_contract": wallet_contract[a], "blocked": a in blocked_l,
                       "tokens": sorted(ts)}
                      for a, ts in sorted(multi.items(), key=lambda kv: (-len(kv[1]), -wallet_share[kv[0]]))[:30]],
    "blocked_overlap": [{"wallet": a, "tokens": sorted(ts), "reason": blocked_l[a].get("reason")}
                        for a, ts in wallet_tokens.items() if a in blocked_l],
    "unique_wallets": len(wallet_tokens),
    "multi_count": len(multi),
}
json.dump(out, open(f"{BASE}/analysis.json", "w"), indent=1)
print("\nanalysis.json saved")
