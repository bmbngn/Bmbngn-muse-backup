import json, time, urllib.request, urllib.parse

CHAIN = {'ethereum':'1','binance-smart-chain':'56','polygon-pos':'137','arbitrum-one':'42161',
         'optimistic-ethereum':'10','base':'8453','avalanche':'43114','xdai':'100','fantom':'250',
         'linea':'59144','scroll':'534352','blast':'81457','zksync':'324','mantle':'5000',
         'celo':'42220','moonbeam':'1284','cronos':'25','kava':'2222','harmony-shard-0':'1666600000'}
cg500 = json.load(open('cg_top500.json'))
cglist = {c['id']: c for c in json.load(open('cg_list.json'))}
existing = set(json.load(open('../existing-100.json')))
trading = set(json.load(open('binance_trading_usdt_bases.json')))
cat1 = {'XRP','DOGE','ADA','XLM','BCH','NEAR','LTC','AVAX','HBAR','DOT','ZRO','FF','ETC','SENT','RAY','ATOM','NEXO','ZAMA','STX','APT','XPL'}
cat3 = {'YFI','BMT','MAGIC','DIA','ZEN','BEAMX','REZ','FORM','PLUME','IO','AIXBT','XVG','SPK'}
excluded = existing | cat1 | cat3
# symbol -> cg id (top500); on collision keep best mcap rank
sym2id = {}
for r in cg500:
    s = r['symbol'].upper()
    if s not in sym2id or r['market_cap_rank'] < sym2id[s][1]:
        sym2id[s] = (r['id'], r['market_cap_rank'])
# candidates: TRADING, not excluded, in top500, has >=1 supported EVM platform
cands = {}  # symbol -> {chain_id: address}
noevm = []
for b in sorted(trading - excluded):
    if b not in sym2id:
        noevm.append((b, 'not-in-cg-top500'))
        continue
    cid = sym2id[b][0]
    plats = cglist.get(cid, {}).get('platforms', {}) or {}
    addrs = {}
    for slug, addr in plats.items():
        if slug in CHAIN and addr:
            addrs[CHAIN[slug]] = addr.lower()
    if not addrs:
        noevm.append((b, 'no-supported-evm-contract'))
    else:
        cands[b] = addrs
print(f"candidates with EVM contracts: {len(cands)}; unmeasurable: {len(noevm)}")
json.dump(noevm, open('holders_unmeasurable.json','w'), indent=1)
json.dump(cands, open('holders_candidates.json','w'), indent=1)
# GoPlus batch per chain
by_chain = {}
for sym, addrs in cands.items():
    for ch, addr in addrs.items():
        by_chain.setdefault(ch, []).append((sym, addr))
results = {}  # sym -> {chain: count}
for ch, items in sorted(by_chain.items()):
    for i in range(0, len(items), 40):
        batch = items[i:i+40]
        addrs = ','.join(a for _, a in batch)
        url = f"https://api.gopluslabs.io/api/v1/token_security/{ch}?contract_addresses={addrs}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except Exception as e:
            print(f"chain {ch} batch {i}: ERROR {e}", flush=True); time.sleep(5); continue
        res = data.get('result', {}) or {}
        for sym, addr in batch:
            info = res.get(addr.lower()) or res.get(addr)
            if info and info.get('holder_count') is not None:
                try: hc = int(info['holder_count'])
                except Exception: hc = None
                if hc is not None:
                    results.setdefault(sym, {})[ch] = hc
        time.sleep(1.2)
    print(f"chain {ch}: {len(items)} addrs queried", flush=True)
json.dump(results, open('holders_counts.json','w'), indent=1)
# largest-chain ranking
rank = []
for sym, per in results.items():
    ch, hc = max(per.items(), key=lambda kv: kv[1])
    rank.append((sym, hc, ch))
rank.sort(key=lambda x: -x[1])
print("measured:", len(rank))
for sym, hc, ch in rank[:40]:
    print(f"  {sym:10s} {hc:9d} chain {ch}")
