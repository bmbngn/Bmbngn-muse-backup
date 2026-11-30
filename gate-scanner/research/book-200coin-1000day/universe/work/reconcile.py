#!/usr/bin/env python3
"""Reconcile Cats 1-6 into the final 100. Run after cat2_returns.json and
holders_eth.json + holders_bsc.log exist."""
import json, re, os, sys

W = os.path.dirname(os.path.abspath(__file__))
U = os.path.dirname(W)

def load(p):
    with open(os.path.join(W, p)) as f:
        return json.load(f)

existing = set(load('../existing-100.json'))
trading = set(load('binance_trading_usdt_bases.json'))

CAT1 = ['XRP','DOGE','ADA','XLM','BCH','NEAR','LTC','AVAX','HBAR','DOT','ZRO','FF','ETC','SENT','RAY','ATOM','NEXO','ZAMA','STX','APT','XPL']
CAT1_FDV = {'XRP':4,'DOGE':17,'ADA':22,'XLM':24,'BCH':29,'NEAR':31,'LTC':35,'AVAX':37,'HBAR':44,'DOT':79,'ZRO':82,'FF':87,'ETC':90,'SENT':95,'RAY':106,'ATOM':111,'NEXO':113,'ZAMA':114,'STX':125,'APT':129,'XPL':132}
CAT3 = ['YFI','BMT','MAGIC','DIA','ZEN','BEAMX','REZ','FORM','PLUME','IO','AIXBT','XVG','SPK']
CAT3_PTS = {'YFI':22,'BMT':11,'MAGIC':10,'DIA':10,'ZEN':9,'BEAMX':8,'REZ':8,'FORM':7,'PLUME':7,'IO':6,'AIXBT':6,'XVG':5,'SPK':4}

STABLES = set('''USDT USDC USDS USDE DAI USD1 RLUSD USDG USDY PYUSD USYC USDF USDD BFUSD OUSD USDGO
GHO USTB USD0 EURC TUSD SOFID YLDS REUSD FDUSD APXUSD FRAX USX USAT A7A5 EURCV AUSD GUSD
CRVUSD APYUSD JPYSC UUSD FRXUSD USD3 USDAI USDAT JPYC USDA CGUSD FEUSD LISUSD TRUSD USDX
USD.INFRA AVUSD THBILL STAC NOPAL ACRED ONYC JAAA EUTBL USTBL SAFO EURSAFO OUSG BUIDL MGLO
XAUT PAXG KAU KAG GGBR BGBTC FIGR_HELOC NVDAB NVDAX SOXLB CRCLB SPCXB STRCX CRCLX MSTRX
GOOGLB QQQX SPYX SPCXX MUB CASH ALFW U WBTC WETH STETH WSTETH WEETH WSOL WBETH RETH CBETH
EUR XUSD RWUSD EURI KGST BNSOL'''.split())
# Tokenised stocks/ETFs: CoinGecko name-based set (bstock/xstock/tokenized
# stock/ETF, 3,188 symbols) MINUS verified crypto collisions on Binance
# (first 1d candle proves the Binance pair is the crypto):
# DIA/CFX/CVX/GMX/GTC/IOTX/RPL/STRK first bar 2024-03-03; RED 2025-02-28
# (RedStone); F 2025-10-25 at $0.022 (SynFutures, not Ford);
# OPEN 2025-09-08 (OpenLedger; Opendoor bStock would be OPENB, not listed);
# RE 2026-06-18 at $0.44 (Re Protocol; Eni stock is ~EUR 15).
# Conversely MUB (2026-06-11), NUB (2026-11-18, $12.10 = Nu Holdings),
# ZMB (2026-09-30, $90.94 = Zoom) confirmed tokenised by first-bar date.
TOKENISED = set(load('tokenised_symbols.json').keys()) - \
    {'DIA', 'CFX', 'CVX', 'GMX', 'GTC', 'F', 'IOTX', 'RPL', 'STRK', 'RED', 'OPEN', 'RE'}
EXCL = STABLES | TOKENISED

audit = []

# ---------- Cat 2 ----------
cat2 = load('cat2_returns.json')
missing = [b for b in trading if b not in cat2]
print(f"cat2: {len(cat2)} measured, {len(missing)} TRADING pairs missing: {missing[:10]}")
ranked2 = sorted(
    ((s, v['ret'], v['first_date'], v['bars']) for s, v in cat2.items() if v.get('ret') is not None),
    key=lambda x: -x[1])
cat2_final, cat2_skipped = [], []
for s, ret, fd, bars in ranked2:
    if s in existing:
        cat2_skipped.append((s, 'existing-100')); continue
    if s in CAT1:
        cat2_skipped.append((s, 'claimed-by-cat1')); continue
    if s in CAT3:
        cat2_skipped.append((s, 'claimed-by-cat3')); continue
    if s in EXCL:
        cat2_skipped.append((s, 'stable/pegged/wrapped/RWA/tokenised')); continue
    if s == 'GRAM':
        cat2_skipped.append((s, 'renamed-coin-short-history')); continue
    if s in ('币安人生', '牛来'):
        cat2_skipped.append((s, 'non-ascii-pair-symbol')); continue
    cat2_final.append({'symbol': s, 'ret': ret, 'first_date': fd, 'bars': bars})
    if len(cat2_final) == 26:
        break
print("CAT2 final (26):")
for c in cat2_final:
    print(f"  {c['symbol']:12s} ret={c['ret']:+.2%} first={c['first_date']} bars={c['bars']}")
print("CAT2 skipped above cut:", [s for s, _ in cat2_skipped])

# ---------- Holders ----------
eth = load('holders_eth.json')  # sym -> {host: n}
bsc = {}
for line in open(os.path.join(W, 'holders_bsc.log')):
    p = line.split()
    if len(p) == 3 and p[1] == 'bsc' and p[2] != 'ERR':
        try: bsc[p[0]] = int(p[2].replace(',', ''))
        except ValueError: pass
# phase 2: other EVM chains (Polygon/Arbitrum/Base/Optimism/…)
p2 = {}
p2log = os.path.join(W, 'holders_p2.log')
if os.path.exists(p2log):
    for line in open(p2log):
        p = line.split()
        if len(p) == 3 and p[2] != 'ERR':
            try: p2.setdefault(p[0], {})[p[1]] = int(p[2].replace(',', ''))
            except ValueError: pass
# unified largest-chain
unified = {}
for sym in set(eth) | set(bsc) | set(p2):
    legs = {}
    for host, n in eth.get(sym, {}).items():
        legs['ETH' if 'etherscan' in host else host] = n
    if sym in bsc:
        legs['BSC'] = bsc[sym]
    for ch, n in p2.get(sym, {}).items():
        legs['ch' + ch] = n
    ch, n = max(legs.items(), key=lambda kv: kv[1])
    unified[sym] = {'holders': n, 'chain': ch, 'legs': legs}
# add same-day repair-worker figures for tokens we could not measure (flagged)
print(f"holders measured: {len(unified)} symbols (ETH legs: {len(eth)}, BSC legs: {len(bsc)})")
rank_h = sorted(unified.items(), key=lambda kv: -kv[1]['holders'])
print("top 40 holders (eligible pool):")
for s, v in rank_h[:40]:
    flags = []
    if s in existing: flags.append('EXIST100')
    if s in CAT1: flags.append('CAT1')
    if s in CAT3: flags.append('CAT3')
    if s in STABLES: flags.append('STABLE')
    print(f"  {s:10s} {v['holders']:9d} {v['chain']:4s} {' '.join(flags)}")

def holder_eligible(s):
    return (s not in existing and s not in CAT1 and s not in CAT3 and s not in EXCL
            and s in trading and s not in ('GRAM', '币安人生', '牛来'))

cat4_final, cat5_pool = [], []
for s, v in rank_h:
    if not holder_eligible(s):
        continue
    fd = cat2.get(s, {}).get('first_date')
    pre_window = fd is not None and fd <= '2024-03-03'
    if pre_window and len(cat4_final) < 13:
        cat4_final.append({'symbol': s, 'holders': v['holders'], 'chain': v['chain'], 'first_date': fd})
    else:
        cat5_pool.append({'symbol': s, 'holders': v['holders'], 'chain': v['chain'], 'first_date': fd})
cat5_final = cat5_pool[:13]
print("CAT4 final (13):", [(c['symbol'], c['holders']) for c in cat4_final])
print("CAT5 final (13):", [(c['symbol'], c['holders']) for c in cat5_final])

# ---------- Cat 6 ----------
order = load('cat6_draw_order.json')
claimed = set(existing) | set(CAT1) | set(CAT3) | {c['symbol'] for c in cat2_final} \
    | {c['symbol'] for c in cat4_final} | {c['symbol'] for c in cat5_final}
cat6_final, cat6_skipped = [], []
for s in order:
    if len(cat6_final) == 14:
        break
    if s in claimed:
        cat6_skipped.append((s, 'claimed-by-earlier-category')); continue
    if s not in trading:
        cat6_skipped.append((s, 'no-trading-pair-or-break')); continue
    if s in EXCL:
        cat6_skipped.append((s, 'stable/pegged/wrapped/RWA/tokenised')); continue
    if s in ('GRAM', '币安人生', '牛来'):
        cat6_skipped.append((s, 'renamed/non-ascii')); continue
    cat6_final.append({'symbol': s})
    claimed.add(s)
print("CAT6 final (14):", [c['symbol'] for c in cat6_final])
print("CAT6 skipped:", cat6_skipped)

# ---------- Assemble + verify ----------
final = []
for s in CAT1:
    final.append({'symbol': s, 'category': 'top-fdv', 'fdv_rank': CAT1_FDV[s], 'pair': s + 'USDT'})
for c in cat2_final:
    final.append({'symbol': c['symbol'], 'category': 'top-gainer', 'return_1000d': round(c['ret'], 4),
                  'first_date': c['first_date'], 'pair': c['symbol'] + 'USDT'})
for s in CAT3:
    final.append({'symbol': s, 'category': 'most-talked', 'talk_points': CAT3_PTS[s], 'pair': s + 'USDT'})
for c in cat4_final:
    final.append({'symbol': c['symbol'], 'category': 'holders-at-window-start', 'holders': c['holders'],
                  'holders_chain': c['chain'], 'first_date': c['first_date'], 'pair': c['symbol'] + 'USDT'})
for c in cat5_final:
    final.append({'symbol': c['symbol'], 'category': 'holders-today', 'holders': c['holders'],
                  'holders_chain': c['chain'], 'pair': c['symbol'] + 'USDT'})
for c in cat6_final:
    final.append({'symbol': c['symbol'], 'category': 'random-seed-20261128', 'pair': c['symbol'] + 'USDT'})

print("TOTAL:", len(final))
syms = [f['symbol'] for f in final]
assert len(syms) == len(set(syms)), "DUPLICATES: " + str([s for s in syms if syms.count(s) > 1])
assert not (set(syms) & existing), "OVERLAP WITH EXISTING 100"
assert all(s in trading for s in syms), "NON-TRADING: " + str([s for s in syms if s not in trading])
assert not (set(syms) & EXCL), "STABLE/TOKENISED IN LIST"
from collections import Counter
print("counts:", Counter(f['category'] for f in final))
json.dump(final, open(os.path.join(U, 'universe-100new.json'), 'w'), indent=1)
print("wrote universe-100new.json")
# audit trail
json.dump({'cat2_skipped': cat2_skipped, 'cat6_skipped': cat6_skipped,
           'cat2_missing_pairs': missing},
          open(os.path.join(W, 'reconciliation_audit.json'), 'w'), indent=1)
print("wrote work/reconciliation_audit.json")
