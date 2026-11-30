import json, re
# holders_v2.log lines: "SYM host N" or "SYM host ERR"
eth, errs = {}, []
for line in open('holders_v2.log'):
    p = line.split()
    if len(p) < 3: continue
    sym, host = p[0], p[1]
    if p[2] == 'ERR':
        errs.append((sym, host)); continue
    try:
        n = int(p[2].replace(',', ''))
    except ValueError:
        errs.append((sym, host)); continue
    eth.setdefault(sym, {})[host] = n
json.dump(eth, open('holders_eth.json', 'w'), indent=1)
print("symbols with ETH counts:", len(eth), "| errors:", len(errs))
top = sorted(((s, max(v.values()), list(v.keys())) for s, v in eth.items()), key=lambda x: -x[1])
for s, n, hosts in top[:25]:
    print(f"  {s:10s} {n:9d} {hosts}")
