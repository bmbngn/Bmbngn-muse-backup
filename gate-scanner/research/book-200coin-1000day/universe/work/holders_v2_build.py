import json
cg500 = {r['id']: r for r in json.load(open('cg_top500.json'))}
cglist = json.load(open('cg_list.json'))
existing = set(json.load(open('../existing-100.json')))
trading = set(json.load(open('binance_trading_usdt_bases.json')))
cat1 = {'XRP','DOGE','ADA','XLM','BCH','NEAR','LTC','AVAX','HBAR','DOT','ZRO','FF','ETC','SENT','RAY','ATOM','NEXO','ZAMA','STX','APT','XPL'}
cat3 = {'YFI','BMT','MAGIC','DIA','ZEN','BEAMX','REZ','FORM','PLUME','IO','AIXBT','XVG','SPK'}
excluded = existing | cat1 | cat3
STABLES = set('''USDT USDC USDS USDE DAI USD1 RLUSD USDG USDY PYUSD USYC USDF USDD BFUSD OUSD USDGO
GHO USTB USD0 EURC TUSD SOFID YLDS REUSD FDUSD APXUSD FRAX USX USAT A7A5 EURCV AUSD GUSD
CRVUSD APYUSD JPYSC UUSD FRXUSD USD3 USDAI USDAT JPYC USDA CGUSD FEUSD LISUSD TRUSD USDX
USD.INFRA AVUSD THBILL STAC NOPAL ACRED ONYC JAAA EUTBL USTBL SAFO EURSAFO OUSG BUIDL MGLO
XAUT PAXG KAU KAG GGBR BGBTC FIGR_HELOC NVDAB NVDAX SOXLB CRCLB SPCXB STRCX CRCLX MSTRX
GOOGLB QQQX SPYX SPCXX MUB CASH ALFW U WBTC WETH STETH WSTETH WEETH WSOL WBETH RETH CBETH'''.split())
# symbol -> candidate cg ids (all coins)
from collections import defaultdict
sym2ids = defaultdict(list)
for c in cglist:
    sym2ids[c['symbol'].upper()].append(c['id'])
def resolve(sym):
    ids = sym2ids.get(sym, [])
    if not ids: return None, 'no-cg-entry'
    if len(ids) == 1: return ids[0], None
    # prefer id in top500
    for i in ids:
        if i in cg500: return i, None
    return None, f"collision:{','.join(ids)}"
byid = {c['id']: c for c in cglist}
rows = []  # (symbol, chain, addr)
unres = []
for b in sorted(trading - excluded - STABLES):
    cid, why = resolve(b)
    if cid is None:
        unres.append((b, why)); continue
    plats = byid[cid].get('platforms') or {}
    got = False
    for slug, host in (('ethereum','etherscan.io'), ('binance-smart-chain','bscscan.com')):
        addr = plats.get(slug)
        if addr:
            rows.append((b, host, addr)); got = True
    if not got:
        unres.append((b, 'no-eth-bsc-contract'))
print(f"phase1 rows: {len(rows)}; unresolved: {len(unres)}")
json.dump(rows, open('holders_v2_rows.json','w'))
json.dump(unres, open('holders_v2_unres.json','w'), indent=1)
for b, why in unres:
    print("UNRES", b, why)
