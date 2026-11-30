# Worker 3 — Random category (10 coins) + Binance availability check

**Date:** 28 Nov 2026 · **Worker:** 3 of 3 · **Scope:** selection and verification only — no klines downloaded.

## Final 10 random coins

| # | Symbol | CG rank | Name | Binance USDT spot | Earliest monthly 1h klines | Coverage to Sep 2024? |
|---|--------|---------|------|-------------------|----------------------------|------------------------|
| 1 | SUN | 130 | Sun Token | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |
| 2 | 2Z | 251 | DoubleZero | YES — TRADING | 2025-10 | No — listed Oct 2025 (13 mo) |
| 3 | PROS | 252 | Pharos | YES — status BREAK | 2024-09, last file 2025-04 | Partial — delisted ~May 2025 (8 mo) |
| 4 | S | 207 | Sonic | YES — TRADING | 2025-01 | No — listed Jan 2025 (22 mo) |
| 5 | POL | 76 | POL (ex-MATIC) | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |
| 6 | TRUMP | 137 | Official Trump | YES — TRADING | 2025-01 | No — launched Jan 2025 (22 mo) |
| 7 | PYTH | 111 | Pyth Network | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |
| 8 | TWT | 205 | Trust Wallet | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |
| 9 | BONK | 155 | Bonk | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |
| 10 | ENA | 54 | Ethena | YES — TRADING | 2024-09 | Yes, full (26/26 mo) |

Machine-readable version: `worker3-random-binance.json` (same directory).

**Coverage summary:** 6 of 10 have full continuous monthly 1h klines Sep 2024–Oct 2026. 2Z, S and TRUMP start at their listing dates (Oct 2025, Jan 2025, Jan 2025) — expected, they did not exist / were not listed earlier. **PROS is the problem case:** its pair is on status BREAK and monthly files stop after 2025-04, i.e. it was delisted ~May 2025. If the dataset requires full-window coverage, replace PROS with the next reserve draw, **JUP** (draw 18, rank 77, JUPUSDT TRADING — verified). All 10 files series checked were continuous month-to-month with no gaps.

## Universe definition

**Universe = all coins in the CoinGecko top 300 by market cap as of 28 Nov 2026, excluding (a) the 36 coins already in the dataset and (b) stablecoins, fiat/gold-pegged tokens, wrapped/pegged tokens, and tokenized stocks / ETFs / funds / private credit.**

- Source: CoinGecko `/api/v3/coins/markets` (no key), `vs_currency=usd`, `order=market_cap_desc`, pages 1–2, fetched 28 Nov 2026 (BTC ~$59,703 at fetch). Top 300 taken by `market_cap_rank` 1–300.
- Excluded as already-in-dataset (36): 1:BTC, 2:ETH, 4:BNB, 6:XRP, 7:SOL, 12:DOGE, 15:LINK, 18:ADA, 20:XLM, 22:BCH, 23:NEAR, 24:LTC, 27:AVAX, 28:UNI, 35:HBAR, 37:TAO, 40:QNT, 51:PEPE, 53:AAVE, 65:DOT, 70:ETC, 78:ARB, 79:RENDER, 85:ATOM, 88:INJ, 102:FIL, 124:FET, 141:STRK, 150:PENDLE, 173:OP, 181:AR, 193:THETA, 221:AXS, 240:SAND, 267:IMX
- Excluded as pegged / tokenized (93): 3:USDT (tether), 5:USDC (usd-coin), 9:FIGR_HELOC (figure-heloc), 17:USDS (usds), 19:USDE (ethena-usde), 21:DAI (dai), 26:XAUT (tether-gold), 29:USD1 (usd1-wlfi), 31:RLUSD (ripple-usd), 33:USDG (global-dollar), 34:USDY (ondo-us-dollar-yield), 36:PYUSD (paypal-usd), 38:USYC (hashnote-usyc), 41:EURSAFO (spiko-amundi-overnight-swap-fund-eur), 46:USDF (falcon-finance), 48:PAXG (pax-gold), 49:U (united-stables), 50:BUIDL (blackrock-usd-institutional-digital-liquidity-fund), 52:USDD (usdd), 56:BFUSD (bfusd), 69:OUSD (open-usd), 71:USDGO (usdgo), 83:GHO (gho), 86:USTB (superstate-short-duration-us-government-securities-fund-ustb), 90:JAAA (janus-henderson-anemoy-aaa-clo-fund), 93:USD0 (usual-usd), 95:EURC (euro-coin), 97:TUSD (true-usd), 99:EUTBL (eutbl), 110:SOFID (sofiusd), 113:YLDS (ylds), 118:REUSD (re-protocol-reusd), 120:KAU (kinesis-gold), 121:OUSG (ousg), 129:FDUSD (first-digital-usd), 131:APXUSD (apxusd), 135:SAFO (safo), 144:MGLO (midas-fasanara-global-open), 145:PC0000031 (tradable-na-rent-financing-platform-sstn), 147:FRAX (frax), 151:NVDAB (nvidia-bstocks), 152:USX (usx), 156:USAT (usa), 162:EURCV (societe-generale-forge-eurcv), 167:USTBL (spiko-us-t-bills-money-market-fund), 172:PC0000033 (tradable-apac-diversified-finance-provider-sstn), 174:KAG (kinesis-silver), 175:USDAI (usdai), 179:AUSD (agora-dollar), 180:GUSD (gusd), 191:CRVUSD (crvusd), 194:CASH (cash-4), 195:PC0000097 (tradable-latam-fintech-sstn), 196:APYUSD (apyusd), 197:NVDAX (nvidia-xstock), 202:JPYSC (jpysc), 208:SOXLB (semicon-bull-3x-etf-bstocks-tokenized-stock), 209:USDF (astherus-usdf), 211:THBILL (theo-short-duration-us-treasury-fund), 214:CRCLB (circle-internet-group-bstock), 216:SPCXB (spacex-bstocks-tokenized-stock), 218:PC0000023 (tradable-singapore-fintech-ssl-2), 219:ALFW (alpha-bulgaria-warrants), 225:PC0000085 (tradable-latam-middle-market-lender-sstl), 228:NOPAL (nest-blackopal-liquidstone-ii-vault), 229:USD3 (3jane-usd3), 233:STAC (securitize-tokenized-aaa-clo-fund), 234:PC0000015 (tradable-na-third-party-online-merchant-sstn), 238:STRCX (strategy-pp-variable-xstock), 242:PC0000077 (tradable-singapore-fintech-ssl), 244:CRCLX (circle-xstock), 243:UUSD (unity-usd), 253:FRXUSD (frax-usd), 256:ONYC (onyc), 257:USD.INFRA (usd-infra), 260:AVUSD (avant-usd), 265:MSTRX (microstrategy-xstock), 270:BGBTC (bitget-wrapped-btc), 271:GOOGLB (alphabet-bstocks-tokenized-stock), 272:USDX (axis-usd), 273:USDAT (saturn-dollar), 274:JPYC (jpycoin), 277:QQQX (nasdaq-xstock), 279:PC0000019 (tradable-north-america-pos-lender-sstn), 281:SPCXX (spacex-xstocks), 282:SPYX (sp500-xstock), 284:PC0000101 (na-post-settlement-legal-financing-receivables), 285:USDA (usda-3), 286:ACRED (apollo-diversified-credit-securitize-fund), 287:CGUSD (cygnus-finance-global-usd), 293:FEUSD (felix-feusd), 294:GGBR (goldfish-gold), 297:MUB (micron-technology-bstock), 298:LISUSD (helio-protocol-hay)
- **Universe size: 171 coins.** WLFI (rank 63) was inside the universe (it is not one of the 36 and is not pegged) and was not drawn.
- Judgement calls: STABLE (rank 105, id `stable-2`) was KEPT — it is the gas token of the Stable L1 chain, not a stablecoin; its name only matches the keyword. OHM (rank 149) was KEPT — it floats, it is not pegged to $1. FIGR_HELOC and ALFW (tokenized loans / warrants) were EXCLUDED as tokenized real-world assets.
- Full universe (rank:symbol, in market-cap order): 8:TRX, 10:HYPE, 11:ZEC, 13:LEO, 14:XMR, 16:WBT, 25:CC, 30:GRAM, 32:SUI, 39:SHIB, 42:CRO, 43:M, 44:OKB, 45:BTW, 47:RAIN, 54:ENA, 55:ONDO, 57:VVV, 58:ASTER, 59:HTX, 60:SKY, 61:MNT, 62:JST, 63:WLFI, 64:MORPHO, 66:ICP, 67:PIEVERSE, 68:BGB, 72:WLD, 73:PUMP, 74:KCS, 75:NIGHT, 76:POL, 77:JUP, 80:KAS, 81:ALGO, 82:GT, 84:PEARL, 87:LIT, 89:NEXO, 91:PI, 92:CAKE, 94:XDC, 96:STX, 98:BDX, 100:DASH, 101:币安人生, 103:A7A5, 104:FLR, 105:STABLE, 106:ETHFI, 107:ZRO, 108:VET, 109:DRV, 111:PYTH, 112:HASH, 114:RAY, 115:FF, 116:APT, 117:TIA, 119:KITE, 122:APEPE, 123:AERO, 125:BTT, 126:BSV, 127:CRV, 128:PENGU, 130:SUN, 132:UB, 133:GRASS, 134:MON, 136:SEI, 137:TRUMP, 138:SPX, 139:XTZ, 140:LUNC, 142:VIRTUAL, 143:XPL, 146:GNO, 148:OZO, 149:OHM, 153:BP, 154:LDO, 155:BONK, 157:BTSE, 158:KAIA, 159:RUNE, 160:BEAM, 161:DCR, 163:GRT, 164:COMP, 165:CFX, 166:NFT, 168:KOGE, 169:SHFL, 170:SENT, 171:ZBCN, 176:FLOKI, 177:JASMY, 178:IOTA, 182:GOMINING, 183:CARDS, 184:ENS, 185:AKT, 186:KMNO, 187:CAP, 188:GEOD, 189:ZAMA, 190:WIF, 192:DGAI, 198:JTO, 199:MX, 200:BORG, 201:Q, 203:VSN, 204:FLUID, 205:TWT, 206:COCO, 207:S, 210:XCN, 212:SOSO, 213:BR, 215:AUTO, 217:TRAC, 220:EIGEN, 222:MANA, 223:MET, 224:BAT, 226:SN51, 227:A, 230:NEO, 231:ANVL, 232:O, 235:CVX, 236:BC, 237:XEC, 239:AWE, 241:RLB, 245:B, 246:CHZ, 247:GLM, 248:ULTIMA, 250:AIOZ, 249:DBR, 251:2Z, 252:PROS, 254:GENIUS, 255:GMX, 258:YZY, 259:AERO, 261:RAIL, 262:SFP, 263:EDGE, 264:PROM, 266:NPC, 268:SNX, 269:SOON, 275:1INCH, 276:SYRUP, 278:FARTCOIN, 280:RSR, 283:SUPER, 288:NES, 289:OZA, 290:PLUME, 291:ORCA, 292:ICNT, 295:CRX, 296:DIEM, 299:ATH, 300:MWC

## Seed and draw method (reproducible)

- **Seed: 20261128.** Python `random.Random(20261128)`, `rng.shuffle()` applied to the universe list in market-cap-rank order (rank 1 → 300, after exclusions), then take the shuffled order from the top.
- Equivalent code:
```python
import json, random
universe = [...]  # 171 coins, market-cap-rank order, after the exclusions above
rng = random.Random(20261128)
order = list(universe)
rng.shuffle(order)
picks = order[:10]      # draws 1-10
reserve = order[10:]    # replacements taken in order
```
- First 20 draws of the shuffled order:

| Draw | CG rank | Symbol | Name |
|------|---------|--------|------|
| 1 | 295 | CRX | NUMA-X |
| 2 | 98 | BDX | Beldex |
| 3 | 130 | SUN | Sun Token |
| 4 | 168 | KOGE | KOGE |
| 5 | 251 | 2Z | DoubleZero |
| 6 | 252 | PROS | Pharos |
| 7 | 91 | PI | Pi Network |
| 8 | 207 | S | Sonic |
| 9 | 76 | POL | POL (ex-MATIC) |
| 10 | 241 | RLB | Rollbit Coin |
| 11 | 137 | TRUMP | Official Trump |
| 12 | 201 | Q | Quack AI |
| 13 | 111 | PYTH | Pyth Network |
| 14 | 300 | MWC | MimbleWimbleCoin |
| 15 | 205 | TWT | Trust Wallet |
| 16 | 155 | BONK | Bonk |
| 17 | 54 | ENA | Ethena |
| 18 | 77 | JUP | Jupiter |
| 19 | 258 | YZY | YZY |
| 20 | 230 | NEO | NEO |

## Replacements (Binance pair missing)

Rule: a drawn coin with no Binance USDT spot pair is replaced by the next draw in the shuffled order; skipped draws are recorded.

| Failed draw | Reason | Replacement (next valid draw) |
|-------------|--------|-------------------------------|
| 1 — CRX (rank 295, NUMA-X) | No pair: exchangeInfo `-1121 Invalid symbol` | Draw 11 — TRUMP |
| 2 — BDX (rank 98, Beldex) | No pair: `-1121 Invalid symbol` | Draw 13 — PYTH |
| 4 — KOGE (rank 168, KOGE) | No pair: `-1121 Invalid symbol` | Draw 15 — TWT |
| 7 — PI (rank 91, Pi Network) | No pair: `-1121 Invalid symbol` | Draw 16 — BONK |
| 10 — RLB (rank 241, Rollbit Coin) | No pair: `-1121 Invalid symbol` | Draw 17 — ENA |

Also skipped while walking the reserve (no pair): draw 12 — Q (Quack AI), draw 14 — MWC (MimbleWimbleCoin). Draws 18+ (JUP, NEO, GNO, KMNO, RSR…) were verified as reserve only; JUP is the next replacement if PROS is dropped.

## Binance check method

- **Pair existence:** `https://data-api.binance.vision/api/v3/exchangeInfo?symbol={SYMBOL}USDT`. `api.binance.com` is geo-blocked from this VM (HTTP 451, "restricted location"), but the `data-api.binance.vision` host returns the same payload and works (control: BTCUSDT → 200). A pair counts as existing only if exchangeInfo returns the symbol with a status; `-1121 Invalid symbol` = no pair.
- **Earliest data:** HEAD probes of `https://data.binance.vision/data/spot/monthly/klines/{SYMBOL}USDT/1h/{SYMBOL}USDT-1h-YYYY-MM.zip` for every month 2024-09 → 2026-10 (260 probes). Control: BTCUSDT 2025-10 / 2026-10 → 200; FAKEUSDT → 404, so 200 = file exists, 404 = no file. (Note: the directory-listing URL `.../1h/` returns 404 for every symbol including BTC, so it cannot be used as a check — only direct file probes are valid.)
- **Per-coin earliest/latest monthly file** (all series continuous, no gaps):
  - SUN 2024-09 → 2026-10 · 2Z 2025-10 → 2026-10 · PROS 2024-09 → 2025-04 · S 2025-01 → 2026-10 · POL 2024-09 → 2026-10 · TRUMP 2025-01 → 2026-10 · PYTH 2024-09 → 2026-10 · TWT 2024-09 → 2026-10 · BONK 2024-09 → 2026-10 · ENA 2024-09 → 2026-10

## Caveats for the coordinator

1. **PROS (Pharos)** — pair status BREAK, klines end Apr 2025. Either accept 8 months of data or swap in JUP (draw 18, verified TRADING). Recommend the swap if the study needs a uniform window.
2. **2Z / S / TRUMP** start at listing (Oct 2025 / Jan 2025 / Jan 2025). That is a listing-date limit, not missing data.
3. **Seed sensitivity:** the shuffle was run on the corrected universe (171 coins). An earlier run on a 175-coin universe (before 4 missed pegged/tokenized ids — SAFO, EUTBL, FIGR_HELOC, ALFW — were caught in audit and removed) gave different draws; that run is void and its draws (DBR, HTX, STX, NIGHT, MET, AUTO, FLUID, NEXO, NEO, GRAM…) must not be used. The numbers in this file are from the corrected 171-coin universe only.
4. No klines were downloaded — selection and verification only, per instructions.
