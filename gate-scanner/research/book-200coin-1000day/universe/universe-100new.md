# Universe: 100 NEW coins for the 200-coin / 1000-day book expansion

**Date:** 2026-11-28. **Window:** 2024-03-03 → 2026-11-27 (1000 days).
**Worker:** U1 (universe selection). **Status:** FINAL — all 6 categories
complete, verified 2026-11-28 ~14:00 WIB. Counts 21/26/13/13/13/14 = 100.

## 0. The existing 100 — and a premise correction

The task brief said the existing 100 coins are "exactly the coin names in
that dir listing" (`~/workspace/gate-scanner/research/data/`). That is
**not true**: the dir contains **154 coin dirs**, not 100. The authoritative
100-coin dataset is documented in two independent sources that agree
exactly:

- `blank-slate-challenge-2026-11-28.md` §"Data used": the original 24
  (BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB,
  OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ);
- `download-76/final-76.json` (76 coins) + `blank-slate-ml-100coin/worker2_common.py`
  `COINS` (100 entries, identical set).

`existing-100.json` in this directory is that authoritative 100, verified
against `worker2_common.py` (100/100 match). The **54 extra dirs** in
`data/` are leftovers from other research (ballistic test etc.) and are NOT
part of the 100-coin dataset: ADA, ADX, APT, ATOM, AVAX, BCH, BEL, BICO,
CAR, CFX, CTSI, CVX, DEXE, DOGE, DOT, ETC, GALA, GLM, HBAR, IO, IOTA, IP,
JASMY, JTO, KAS, LDO, LIBRA, LTC, MBL, MELANIA, MOVE, NEAR, NEXO, NMR,
PIPPIN, PROM, RAY, RIVER, RUNE, SEI, STEEM, STX, SUPER, TIA, TST, WIF,
XEC, XLM, XPL, XRP, XTZ, YZY, ZEN, ZRO. Several of them ARE selected as
"new" coins below (they are new to the dataset); the download worker must
**extend, not skip** them — every coin in the 200 needs extension back to
2024-03-03 anyway, since the existing 100 only reach Sep 2024.

**Exclusion list used for selection = the authoritative 100**
(`existing-100.json`). All 100 new coins were verified against the live
Binance exchangeInfo (see §6).

## 1. Category sizes

The brief's base sizes (16/20/10/10/10/10 = 76) were scaled by 100/76 to
fill exactly 100: **Cat 1: 21, Cat 2: 26, Cat 3: 13, Cat 4: 13, Cat 5: 13,
Cat 6: 14**. (Cat 3 yielded only 22 eligible coins, so 13 fits; Cat 6
drawn to 14.)

Dedup rule (as in the 76-report): first category keeps a coin; later
categories take the next-ranked coin / next reserve draw. Precedence
Cat 1 → Cat 6.

## 2. Cat 1 — Top FDV (21)

Source: CoinGecko `coins/markets` (vs USD, market-cap order, 500 rows),
fetched 2026-11-28 ~13:15 WIB, re-sorted locally by
`fully_diluted_valuation` (the API's `fdv_desc` order is not strictly
FDV-sorted). Excluded: stablecoins / pegged / wrapped / gold /
tokenised-stock-ETF-fund-credit tokens, existing-100 coins, coins with no
Binance USDT spot pair in TRADING status, GRAM (see below).

| # | Coin | FDV rank | FDV ($B) | Note |
|---:|---|---|---:|---|
| 1 | XRP | 4 | 94.51 | |
| 2 | DOGE | 17 | 8.91 | |
| 3 | ADA | 22 | 6.55 | |
| 4 | XLM | 24 | 6.21 | |
| 5 | BCH | 29 | 4.15 | |
| 6 | NEAR | 31 | 3.95 | |
| 7 | LTC | 35 | 3.44 | |
| 8 | AVAX | 37 | 3.08 | |
| 9 | HBAR | 44 | 2.65 | |
| 10 | DOT | 79 | 1.12 | |
| 11 | ZRO | 82 | 1.09 | LayerZero |
| 12 | FF | 87 | 0.98 | Falcon Finance governance token (its stablecoin is USDf, a different token — verified via CoinGecko categories: DEX/DeFi, not a stablecoin) |
| 13 | ETC | 90 | 0.92 | |
| 14 | SENT | 95 | 0.83 | Sentient (AI) |
| 15 | RAY | 106 | 0.71 | Raydium |
| 16 | ATOM | 111 | 0.65 | |
| 17 | NEXO | 113 | 0.62 | |
| 18 | ZAMA | 114 | 0.62 | Zama (FHE) |
| 19 | STX | 125 | 0.49 | Stacks |
| 20 | APT | 129 | 0.46 | Aptos |
| 21 | XPL | 132 | 0.45 | Plasma (native token, not a stablecoin) |

Reserves in FDV order (if a pick is later dropped): TIA (137, $0.40B),
SEI (139, $0.38B), MEGA (141, $0.38B), XTZ (181, $0.25B), GENIUS (184,
$0.24B), ESP (186, $0.24B), LDO (188, $0.23B), JTO (192, $0.23B).

Drops / replacements in Cat 1:
- USDT, USDC, USDS, USDE, DAI, USD1, RLUSD, USDG, USDY, USYC, PYUSD,
  USDF, USDD, BFUSD, FDUSD, TUSD, GHO, USD0, EURC, SOFID, REUSD, YLDS,
  APXUSD, FRAX, OUSD, USDGO, EUTBL, USTB, JAAA, SAFO, EURSAFO, OUSG,
  BUIDL, MGLO, PC0000031 and other Tradable/credit tokens — stablecoins /
  yield-USD / tokenised funds, excluded as non-tradable per the brief.
- XAUT, PAXG, KAU — gold/silver-pegged, excluded.
- FIGR_HELOC — tokenised HELOC (RWA), excluded.
- SPLD (FDV #11, $25.73B) and ADI (FDV #20, $7.18B) — no Binance USDT
  spot pair; excluded (SPLD's FDV/mcap ratio ~1000x also looks like a
  low-float artefact, but the pair check alone excludes it).
- WBT, BTW, LEO, M, CC, PIEVERSE, PEARL, CRO, SOON, RAIN, STABLE, MNT,
  OKB, LIT (BREAK), VVV — no TRADING Binance USDT pair (same as the
  76-report).
- GRAM (FDV #25, $5.13B) — **dropped**: Binance GRAMUSDT is TRADING but
  its klines start Jul 2026 (the Toncoin→Gram rename of 15 Jun 2026
  breaks the series), and TONUSDT is now BREAK, so no merge is possible.
  Same call as the 76-report. Next-ranked XPL took the slot.
- 币安人生 (FDV #130, $0.45B, "BinanceLife") — **dropped**: its Binance
  pair symbol is literally `币安人生USDT` (non-ASCII base asset). The
  downloader and the `{coinlower}_klines15/` layout assume ASCII symbols;
  a CJK symbol risks broken Vision zip URLs and loader paths. Documented
  operational exclusion; XPL (FDV #132) took the slot instead.
- CHIP (FDV #176, "USD.AI") — not used; identity unclear (USD.AI project
  token), would need a check before use as a reserve.

## 3. Cat 2 — Highest gain over the window (26)

Method: Binance daily klines (`data-api.binance.vision`, the public Vision
API — `api.binance.com` is 451 geo-blocked from this VM), 1d bars
2024-03-03 → 2026-11-27 (limit 1000), for all 531 TRADING USDT spot
pairs. Return = last close ÷ first close − 1; first close is the first
available bar on/after 2024-03-03, so coins listed after window start are
measured from their Binance listing (start date recorded per coin).

**Bear-window caveat (same as the 76-report, worse over 1000 days):**
the 1000-day window covers a full bear leg; expect the "top 26 gainers"
to include many losers (least-bad losers) and only a handful of positive
returns. The ranking is what it is — no positive-only filter was applied,
because that would leave the category unfillable.

**Outcome — the caveat came true, hard.** 531 pairs measured, 0 missing.
Median 1000-day return across all 531: **−86.0%**. Only **51 of 531**
coins are positive over the window, and of those only 9 are eligible
crypto — and every one of them is already taken: ZEC +2,227.7% (existing
100), JST +274.2% (existing), TRX +113.9% (existing), KITE +80.6%
(existing), ZAMA +60.0% (claimed Cat 1), XRP +51.3% (claimed Cat 1),
SUN +25.1% (existing), QNT +19.4% (existing), RAY +9.2% (claimed Cat 1),
NIGHT +4.4% (existing). The other 41 positives are tokenised stocks/ETFs
(APPB, MRNAB, PLTRB, GMEB, UVXYB, WENB, MSFTB, SKDDB, LLYB, IBMB, SQQQB,
PDDB, EWZSB, METAB, AMZNB, AMCB, EWZB, NUB, BRKBB, MELIB, CRWDB, AAPLB,
ARTYB, SOXXB, IGVB, TMFB, IWMB, EWJB, PYPLB), gold/stablecoins (PAXG,
EUR, USDS, USDC, XUSD, USD1, U, BFUSD, USDE) or the non-ASCII
币安人生 (+219.8%, excluded — see below). **No eligible crypto coin is
positive over the 1000-day window; the best eligible return is ESP
−5.45%.** Cat 2 is therefore a "least-bad losers" list, stated plainly.
238 of the 531 coins have a full 1000 bars (listed by window start);
the rest are measured from their Binance listing date.

| # | Coin | Return | First bar | Bars | Note |
|---:|---|---:|---|---:|---|
| 1 | ESP | −5.45% | 2026-02-12 | 289 | Espresso (shared sequencer) |
| 2 | OPG | −18.99% | 2026-05-22 | 190 | OpenGradient (AI) |
| 3 | RE | −51.94% | 2026-06-18 | 163 | Re Protocol (not Eni stock — first bar $0.44) |
| 4 | MET | −53.24% | 2025-11-13 | 380 | Meteora (Solana DLMM) |
| 5 | CHIP | −55.01% | 2026-04-21 | 221 | USD.AI governance token (its stablecoin is USDai; CG cats: Stablecoin Issuer + Governance — same logic as ENA/FF, eligible) |
| 6 | GENIUS | −56.26% | 2026-05-22 | 190 | Genius |
| 7 | PROM | −58.02% | 2024-03-03 | 1000 | Prom |
| 8 | 1000CHEEMS | −59.95% | 2025-02-09 | 657 | Cheems (1000x unit) |
| 9 | AIGENSYN | −61.31% | 2026-05-14 | 198 | Gensyn (AI compute; Binance Seed tag) |
| 10 | REQ | −67.01% | 2024-03-03 | 1000 | Request |
| 11 | SYRUP | −68.29% | 2025-05-06 | 571 | Maple (Syrup) |
| 12 | OG | −68.90% | 2024-03-03 | 1000 | OG Fan Token |
| 13 | AVA | −69.23% | 2024-03-03 | 1000 | Travala |
| 14 | BANK | −69.24% | 2025-11-13 | 380 | Lorenzo Protocol (Binance listing 13 Nov 2025 — not Bankless DAO) |
| 15 | CFG | −69.52% | 2026-03-16 | 257 | Centrifuge |
| 16 | TUT | −72.20% | 2025-03-27 | 611 | Tutorial |
| 17 | KAT | −72.47% | 2026-03-18 | 255 | Katana |
| 18 | RED | −74.03% | 2025-02-28 | 638 | RedStone |
| 19 | ALLO | −74.63% | 2025-11-11 | 382 | Allora (AI) |
| 20 | AT | −74.64% | 2025-11-27 | 366 | Apro (oracle) |
| 21 | BNT | −75.83% | 2024-03-03 | 1000 | Bancor |
| 22 | SOMI | −75.92% | 2025-09-02 | 452 | Somnia |
| 23 | MEGA | −76.04% | 2026-04-30 | 212 | MegaETH (also a Cat 1 reserve — claimed here first) |
| 24 | CVX | −76.37% | 2024-03-03 | 1000 | Convex |
| 25 | ASR | −78.07% | 2024-03-03 | 1000 | AS Roma Fan Token |
| 26 | BTTC | −78.32% | 2024-03-03 | 1000 | BitTorrent Chain |

Drops / replacements in Cat 2 (all above the cut, skipped in order):
- Existing-100: ZEC, JST, TRX, KITE, BNB, SUN, QNT, NIGHT.
- Claimed by Cat 1: ZAMA, XRP, RAY, SENT.
- Tokenised stocks/ETFs (130 of the 531 Binance bases — see below):
  APPB, MRNAB, PLTRB, GMEB, UVXYB, WENB, MSFTB, SKDDB, LLYB, IBMB,
  SQQQB, PDDB, EWZSB, METAB, AMZNB, AMCB, EWZB, NUB, BRKBB, MELIB,
  CRWDB, AAPLB, ARTYB, SOXXB, IGVB, TMFB, IWMB, EWJB, PYPLB, IBITB,
  TSLAB, ZMB, JPMB, ADBEB, KSTRB, SPYB, QCOMB, BEB, BSPB, ANTB, FRHCB,
  EWTB, MDBB, SMHB, GEVB, ORCLB, DELLB, TSMB, GSB, NFLXB, CRMB, AMDB,
  VSTB, AVGOB, ASMLB, SPCXB, SMCIB, MSTRB, SKHYB, BABAB, BMNRB, BOTB,
  GOOGLB, SOXSB, NVDAB, AMATB, TQQQB, COHRB, EWYB, MRVLB, AXTIB, RKLBB,
  NOKB, HPEB, COINB, MUB, ALABB, DRAMB, STXB, ARMB, QNTB, AGPUB, LITEB,
  SECZB, RDDTB, PENGB, CRCLB, HOODB, BNCB, GLWB, WDCB, HIMSB, CBRSB,
  CRWVB, CRDOB, SKUUB, CYPHB, FWDIB, FLNCB, INTCB, GPROB, DJTB, ASTSB,
  USARB, AAOIB, IRENB, SHAZB, MUUB, KMNO, USDEB, MVLLB, KORUB.
- Stablecoins / pegged / gold / wrapped / staked: PAXG, EUR, XUSD, RWUSD,
  EURI, KGST, USDS, USDC, USD1, U, BFUSD, USDE, RLUSD, TUSD, FDUSD,
  WBTC, BNSOL (Binance Staked SOL — liquid-staked), WBETH, XAUT.
  **Five of these were caught only by identity checks after the first
  reconciliation run** (EUR = Binance EUR stablecoin, XUSD = StraitsX/
  Overnight USD stablecoin, RWUSD = USD stablecoin, EURI = Eurite EUR
  stablecoin, KGST = Kyrgyz Som stablecoin) — the first run's Cat 2 top
  5 were all fiat-pegged tokens. Detection aid: a |1000d return| < 3%
  is the peg signature — all 28 coins with |ret| < 3% are stables or
  tokenised stocks/ETFs, none are crypto. BNSOL was caught the same way.
- Non-ASCII pair symbols: 币安人生 (+219.8%, would have ranked #3) and
  牛来 (−38.5%, would have ranked #8) — excluded as operational
  non-ASCII (same reason as Cat 1). Their klines were still fetched
  (percent-encoded URLs) so the ranking record is complete.
- GRAM — rename, excluded (same as Cat 1).

**Tokenised-stock contamination (major find).** The provisional top-35
gainers were ALL Binance tokenised stocks/ETFs (the "B" family). A
name-match sweep of the full CoinGecko coin list (`bstock`/`xstock`/
`tokenized stock`/`tokenised stock`/`tokenized etf`/`tokenised etf`)
produced 3,188 symbols (`work/tokenised_symbols.json`); **130 of the 531
Binance TRADING bases are tokenised** and were excluded from ALL
categories. Verified crypto collisions (carve-outs, proven by first 1d
candle): DIA, CFX, CVX, GMX, GTC, IOTX, RPL, STRK (all first bar
2024-03-03), RED (2025-02-28, RedStone), F (2025-10-25 at $0.022 =
SynFutures, not Ford), OPEN (2025-09-08, OpenLedger; Opendoor bStock
would be OPENB, which is NOT listed), RE (2026-06-18 at $0.44 = Re
Protocol; Eni stock is ~EUR 15). Confirmed tokenised by first-bar date:
MUB (2026-06-11, $998.52), NUB (2026-11-18, $12.10 = Nu Holdings),
ZMB (2026-09-30, $90.94 = Zoom).

Fetch note: two CJK symbols (币安人生, 牛来) failed in the bulk `curl`+
`xargs` run (raw CJK in the query string); fetched individually with
percent-encoded URLs (325 and 80 bars). Raw files in `work/cat2_raw/`
(531/531); computed returns in `work/cat2_returns.json`.

## 4. Cat 3 — Most talked in the window (13)

**DOCUMENTED APPROXIMATION** (same as the 76-report): no source publishes
a cumulative mention ranking for a 1000-day window. Ranked by recurrence
× placement across 25 dated snapshots retrievable inside the window:
LunarCrush Galaxy Score / AltRank / daily-mentions top-10 lists and
Santiment trending top-6/top-3 lists (plus one Mudrex Nov-2026 roundup),
spanning 2024-10-23 → 2026-11-24. Score: rank 1 = 10 pts … rank 10 = 1
pt per snapshot; ties broken by number of appearances, then by earlier
first snapshot. This measures recurring attention, not total mention
volume; no mention totals are claimed. Two Nov-16-2024 Galaxy lists
disagree with each other (different orderings reported by different
outlets for the same date) — both were kept and the conflict is noted;
the outcome is robust to dropping either.

| # | Coin | Pts | Appearances | Note |
|---:|---|---:|---:|---|
| 1 | YFI | 22 | 4 | Yearn — top-10 in Oct 2024, Apr 2025, Nov 2026 Galaxy lists |
| 2 | BMT | 11 | 2 | Bubblemaps — Mar + Oct 2025 |
| 3 | MAGIC | 10 | 1 | Treasure — Galaxy #1, Dec 2025 |
| 4 | DIA | 10 | 1 | DIA — Galaxy #1, Mar 2026 |
| 5 | ZEN | 9 | 1 | Horizen — Galaxy #2, Nov 2025 |
| 6 | BEAMX | 8 | 1 | Beam (BEAM itself is BREAK; BEAMX is the current ticker) |
| 7 | REZ | 8 | 1 | Renzo — Galaxy #3, Mar 2026 |
| 8 | FORM | 7 | 1 | Four (ex-BinaryX) — Galaxy #4, Oct 2025 |
| 9 | PLUME | 7 | 1 | Plume — Galaxy #4, Dec 2025 |
| 10 | IO | 6 | 1 | io.net — Galaxy #5, Oct 2025 |
| 11 | AIXBT | 6 | 1 | aixbt — Galaxy #5, Nov 2025 |
| 12 | XVG | 5 | 1 | Verge — Galaxy #6, Nov 2025 |
| 13 | SPK | 4 | 1 | Spark — Galaxy #7, Jun 2025; tie with JTO (4 pts / 1 app.) broken by earlier snapshot (27 Jun 2025 vs 28 Jun 2025) |

Reserves: JTO (4 pts), LUMIA (3), BERA (3), HIVE (3), LUNA (2), KERNEL
(2), BARD (2), SAGA (1), BAND (1).

Why so many famous talked-about coins are absent: the tally's top is
dominated by BTC/ETH/SOL/AAVE (existing 100) and by Cat 1 coins
(DOGE/XRP/ADA/NEXO/DOT/RAY/XLM/AVAX/NEAR/LTC — all claimed by Cat 1).
A second large group is **no longer Binance-paired**: AERGO, QUICK,
VOXEL, EPIC, DENT, FXS, PERP, OMNI, BSW, REI, BNX, MLN, YFII, BIFI are
all BREAK; POPCAT, VVV, FARTCOIN, KAS, CAMP, BBL, CQT, SQT, FORT, MYX,
CLANKER, UFD, KENDU and others have no USDT spot pair at all (FARTCOIN
is perps-only). XMR is BREAK; GME/MSTR are stocks, excluded; USDT/USDC/
FRAX are stables, excluded.

## 5. Cat 4 — Most holders at window start 2024-03-03 (13)

**DOCUMENTED APPROXIMATION** (same as the 76-report): no public
historical holder-count series exists. Method: rank by today's holder
counts (largest chain only) among tokens listed on Binance by
2024-03-03 (first 1d candle ≤ 2024-03-03 — a conservative existence
test; a token that existed off-Binance but listed later is wrongly
excluded, never wrongly included). Ranks are therefore today's order
among old tokens, not a true Mar-2024 order; gaps at the top are large,
the tail can reorder.

Measurement (28 Nov 2026, 247 symbols with counts): ETH legs via
Etherscan token pages (curl + grep "Holders: N" — 112 symbols, 0
errors); BSC legs via GoPlus single-address calls (187 rows, 0 errors;
GoPlus batch returns only the first address and its ETH endpoint is
down, see §8); other EVM chains (Polygon/Arbitrum/Base/Optimism/
Avalanche/Gnosis/Fantom) via GoPlus singles (106 rows). Largest-chain-
only rule; stables/wrapped/pegged/tokenised excluded despite topping
any raw ranking (QQQB 327,205 — ETF; SPYB, TSLAB, AAPLB, GMEB, BNCB —
tokenised; GRAM 120,029 — rename; 币安人生 119,814 — non-ASCII).
GALA and APE were never measured by the 76-report's repair worker —
new catches at #1 and #2.

| # | Coin | Holders | Chain | Note |
|---:|---|---:|---|---|
| 1 | GALA | 208,627 | ETH | |
| 2 | APE | 186,243 | ETH | |
| 3 | MAV | 159,667 | Base | BaseScan cross-check 28 Nov 2026: 159,097 — confirmed |
| 4 | AMP | 102,135 | ETH | |
| 5 | JASMY | 101,815 | ETH | |
| 6 | ID | 94,009 | BSC | SPACE ID |
| 7 | GTC | 86,843 | ETH | Gitcoin |
| 8 | GMT | 86,220 | BSC | STEPN |
| 9 | C98 | 81,095 | BSC | Coin98 |
| 10 | ONE | 80,176 | BSC | ⚠️ Binance-pegged BSC leg; native chain is Harmony (unmeasurable by this method) — count is the pegged leg, flagged |
| 11 | AXL | 74,929 | Base | BaseScan cross-check 28 Nov 2026: 74,973 — confirmed |
| 12 | TLM | 73,654 | BSC | Alien Worlds |
| 13 | LDO | 64,550 | ETH | Lido |

Next below the cut: ANKR 62,374 (ETH), SLP 62,345 (ETH), CVC 61,321
(ETH) — all three enter Cat 5 instead (see §6). ZIL 59,302 (BSC) is the
same pegged-leg caveat as ONE (native chain Zilliqa, unmeasurable).

**Residual risks / limitations:** (a) today's order among old tokens,
not Mar-2024 order — stated in the method; (b) non-EVM tokens are
generally unmeasurable by this method (native chains of ONE/ZIL/HBAR/
etc. have no holder-count API used here); (c) the largest-chain-only
rule understates multi-chain totals (e.g. GALA also has large BSC +
GalaChain legs) — consistent with the 76-report's method; (d) GoPlus
single-address counts are one measurement each, but the three largest
Base figures were independently confirmed on BaseScan (see §6 note).

## 6. Cat 5 — Most holders today (13)

Method: measured current holder counts, largest-chain-only rule.
Stablecoins and wrapped/staked/pegged assets excluded despite topping
any raw ranking. Sources: Etherscan token pages (curl + grep, works);
BscScan blocks curl (403) so BSC legs come from GoPlus single-address
calls (its batch endpoint currently returns only the first address, and
its ETH endpoint returns `code 5000 system error` — both verified live
2026-11-28; see §8). Base figures cross-checked against the 76-report's
repair-worker ranking measured the same day (28 Nov 2026). **The three
largest Base-leg figures were independently confirmed on BaseScan token
pages, crawled 2026-11-28 06:46 UTC: SXT 365,560 (GoPlus 364,996),
MAV 159,097 (GoPlus 159,667), AXL 74,973 (GoPlus 74,929) — all within
0.4%.** Fresh measurements supersede the 76-report repair-worker's
same-day ranking (ANKR 62,813, LDO 62,603, CVC ~61k, TKO 54k, YFI 53k,
BAL 49k, POWR 50k, NMR 42k, BAND 35k, SKL 30k, RLC 27k, ZRO 27k,
UMA 26k, API3 24k, CELR 23k, CTSI 18k, KNC 17k, TRB 13k) where they
differ — differences are small (holder counts drift by hours/days) and
the ranking order is unchanged at the top.

| # | Coin | Holders | Chain | Note |
|---:|---|---:|---|---|
| 1 | SXT | 364,996 | Base | Space and Time — BaseScan 365,560, confirmed |
| 2 | PARTI | 161,775 | BSC | Particle Network |
| 3 | LISTA | 144,577 | BSC | Lista DAO |
| 4 | WCT | 133,768 | Optimism | WalletConnect Token |
| 5 | ZBT | 119,660 | BSC | ZEROBASE |
| 6 | SAHARA | 117,729 | BSC | Sahara AI |
| 7 | ANIME | 102,132 | Arbitrum | Animecoin |
| 8 | CGPT | 75,769 | BSC | ChainGPT |
| 9 | MITO | 70,870 | BSC | Mitosis |
| 10 | TURBO | 70,031 | ETH | Turbo |
| 11 | ANKR | 62,374 | ETH | |
| 12 | SLP | 62,345 | ETH | Smooth Love Potion |
| 13 | CVC | 61,321 | ETH | Civic |

Excluded from the raw ranking before the cut: QQQB 327,205 (ETF),
BNCB 132,100 / SPYB 118,212 / TSLAB 81,812 / AAPLB 69,795 / GMEB
65,108 (tokenised stocks), GRAM 120,029 (rename), 币安人生 119,814 and
牛来 62,504 (non-ASCII pair symbols). Next below the cut: ZIL 59,302
(BSC pegged leg — native Zilliqa unmeasurable), TKO 53,597, ILV 53,150,
ALT 52,184, BLUR 51,367.

Note on pool construction: the first candidate pool wrongly used only
the CoinGecko top-500 (ANKR/CVC/BAL/BAND/TKO etc. fell below rank 500
in the bear market). The pool was rebuilt from the full CoinGecko list
(21,218 coins) with manual resolution of symbol collisions for
plausible high-holder tokens (BAND→band-protocol, BEL→bella-protocol,
GTC→gitcoin, RARE→superrare, ALICE, ALT, AGLD, ANIME, AUCTION, MASK,
PEOPLE, PIXEL, RPL, SLP, THE, WOO, HOLO, ID, IQ, MEME, METIS, NEIRO,
SCR, SHELL, CYBER, ZBT, LISTA, PARTI, SAHARA, MITO, CGPT, TLM, C98,
MAV, GMT, TKO, DEXE, STO). Files: `work/holders_v2_rows.json`,
`work/holders_p2_rows.json`, `work/holders_eth.json`.

## 7. Cat 6 — Seeded random (14)

Universe: CoinGecko top 300 by market cap as of 28 Nov 2026, minus the
existing 100, minus 96 stablecoins / pegged / wrapped / tokenised-stock-
ETF-fund-credit tokens → **126 coins**. Seed `20261128`, Python
`random.Random(20261128)` + `shuffle()` over the universe in
market-cap-rank order. Draw in shuffled order; skip coins claimed by
Cats 1–5, no-pair/BREAK/delisted coins, GRAM (rename) and 币安人生
(non-ASCII); record every skip. Full universe, seed and draw order in
`work/cat6_universe.json` and `work/cat6_draw_order.json`.

Draw order (first 40): M, AIOZ, NEAR, ZAMA, DRV, RLB, NXM, FLUID, JASMY,
KAS, KOGE, FARTCOIN, LTC, OZA, CARDS, VVV, LDO, MET, DOT, EDGE, AKT,
STABLE, BDX, DBR, OKB, NEXO, PEARL, RAY, COCO, SOSO, SUPER, LIT, XEC,
CFX, IOTA, 币安人生, PROS, HBAR, SHFL, OZO. (NEAR/ZAMA/LTC/DOT/RAY/NEXO/
HBAR are Cat 1 picks and will be skipped as claimed; KAS/KOGE/FARTCOIN/
CARDS/VVV/STABLE/OKB/PEARL/SOSO/LIT/PROS/SHFL/OZO are no-pair or BREAK
and will be skipped; M/AIOZ/RLB/NXM/FLUID/JASMY/DRV/OZA/MET/DOT… —
final walk after Cats 2/4/5 are set.)

**Final walk (after Cats 2/4/5 set) — 14 picked:**

| # | Coin | Draw position | Note |
|---:|---|---:|---|
| 1 | SUPER | 31 | SuperVerse |
| 2 | XEC | 33 | eCash |
| 3 | CFX | 34 | Conflux (crypto carve-out — verified, not a tokenised stock) |
| 4 | IOTA | 35 | |
| 5 | XTZ | 36 | Tezos (Cat 1 reserve — not picked there, available) |
| 6 | ORCA | 37 | Orca |
| 7 | A | 38 | Vaulta (ex-EOS) |
| 8 | RUNE | 39 | THORChain |
| 9 | GLM | 40 | Golem |
| 10 | WIF | 41 | dogwifhat |
| 11 | SEI | 42 | Sei (Cat 1 reserve — available) |
| 12 | JTO | 43 | Jito (Cat 3 reserve — available) |
| 13 | KAIA | 44 | Kaia |
| 14 | TIA | 45 | Celestia (Cat 1 reserve — available; CVX was drawn here first but Cat 2 claimed it, so the walk continued to TIA) |

Skips in the walk (draw order, reason): M, AIOZ, DRV, RLB, NXM, FLUID,
KAS, KOGE, FARTCOIN, OZA, CARDS, VVV, EDGE, AKT, STABLE, BDX, DBR, OKB,
PEARL, COCO, SOSO, LIT, PROS, SHFL, OZO, MWC, LEO, CC, HTX, KNTQ,
GRASS, ULTIMA, Q, NFT, AUTO, FLR, WBT, YZY, KCS, APEPE, BP, BEAM, NPC,
GOMINING, ANVL, PI, GEOD, BTT, PIEVERSE, RAIN, XMR, SPX, B, GT, HASH,
VSN, MNT, DGAI, BR, MON, DIEM, BTW, CAP, TRAC, NES, XDC, BTSE, BGB,
BORG, CRX, O, XCN, RAIL, ZBCN — no TRADING Binance USDT spot pair or
BREAK; NEAR, ZAMA, LTC, DOT, NEXO, RAY, HBAR, STX, ETC, XRP, XLM, XPL,
AVAX, ADA, FF, SENT, BCH, ATOM, APT, ZRO — claimed by Cat 1; JASMY,
LDO — claimed by Cat 4; MET, SYRUP, GENIUS, PROM, CVX — claimed by
Cat 2; 币安人生 — non-ASCII pair symbol. Full skip list with reasons in
`work/reconciliation_audit.json` (`cat6_skipped`).

## 8. Infrastructure notes / pitfalls hit live

- `api.binance.com` is 451 geo-blocked from this VM; `data-api.binance.vision`
  works for both exchangeInfo and klines.
- Python `urllib` threaded fetches to Binance Vision fail with HTTP 400
  on every request (verified: identical code works standalone; threaded
  urllib gets 400s). `curl` works. Cat 2 was re-run as `curl` + `xargs -P3`.
  Root cause unknown (proxy interaction under concurrency suspected).
- The shared egress proxy is heavily loaded (other workers — RWA test
  etc. — hitting Bitget/KuCoin/Gate concurrently); per-request latency
  ~6–7 s even for 188-byte responses. Cat 2 (531 pairs) and the holder
  crawl are slow for that reason, not for payload size.
- GoPlus `token_security`: ETH chain (1) returns `{"code":5000,"message":
  "system error"}` consistently on 2026-11-28; BSC chain (56) works for
  single addresses but a batch returns only the first address's data
  (verified: batch of 5 → only TWT; batch of 2 → only CAKE; single FLOKI
  → 447,017, matching the 76-report). Holder work therefore uses
  Etherscan pages for ETH and GoPlus singles for BSC.
- BscScan blocks curl with 403 (Cloudflare); Etherscan does not.
- CoinGecko free tier: `/coins/markets` and `/coins/list` work without a
  key; `/coins/{id}` detail calls are rate-limited (~1 per 10 s is safe).
  History >365d is blocked — not needed here (Cat 2 uses Binance klines).
- CoinGecko symbol collisions are common in the full coin list (e.g.
  AERO = Aerodrome vs Aero; BAND = Band Protocol vs bandforband-fun).
  Resolved per-token against the markets data / known ids; see §5/§6
  working files.
- Timestamp note for the downloader (from the 76-report): Binance zips
  switch ms→µs in Jan 2025; normalise. 12h bars are resampled from 1h.
- CJK pair symbols (币安人生, 牛来) fail unencoded in a query string;
  percent-encode (`%E5%B8%81%E5%AE%89%E4%BA%BA%E7%94%9FUSDT`,
  `%E7%89%9B%E6%9D%A5USDT`). Both were fetched this way (325 / 80 bars).
- Reconciliation bug caught live: the first run left 牛来 in both Cat 2
  and Cat 5 (its non-ASCII skip was applied to 币安人生 only) and let
  five fiat-pegged tokens into Cat 2's top 5. Fixed by adding 牛来 to
  the non-ASCII exclusion everywhere and EUR/XUSD/RWUSD/EURI/KGST +
  BNSOL to the exclusion set; the second run passed all asserts.
- `pkill -f <pattern>` matches the exec shell's own command line if the
  pattern appears in it — it killed the worker's own shell once
  (SIGTERM, exit 15). Kill background jobs by PID, not pattern.
- Background jobs launched with nohup/setsid report "output did not
  close within two seconds" / drain-timeout errors but keep running —
  check the log files, don't restart them.

## 9. Final list (100)

Machine-readable: `universe-100new.json` (symbol, category, Binance
pair, per-coin return / first-date / holders / FDV rank as applicable).
All 100 verified TRADING on Binance USDT spot per live exchangeInfo
2026-11-28; no overlap with `existing-100.json`; no stable / wrapped /
pegged / RWA-fund / tokenised-stock token; counts 21/26/13/13/13/14.

**Cat 1 — Top FDV (21):** XRP, DOGE, ADA, XLM, BCH, NEAR, LTC, AVAX,
HBAR, DOT, ZRO, FF, ETC, SENT, RAY, ATOM, NEXO, ZAMA, STX, APT, XPL.

**Cat 2 — Highest gain over window (26):** ESP, OPG, RE, MET, CHIP,
GENIUS, PROM, 1000CHEEMS, AIGENSYN, REQ, SYRUP, OG, AVA, BANK, CFG,
TUT, KAT, RED, ALLO, AT, BNT, SOMI, MEGA, CVX, ASR, BTTC.

**Cat 3 — Most talked (13):** YFI, BMT, MAGIC, DIA, ZEN, BEAMX, REZ,
FORM, PLUME, IO, AIXBT, XVG, SPK.

**Cat 4 — Most holders at window start (13):** GALA, APE, MAV, AMP,
JASMY, ID, GTC, GMT, C98, ONE, AXL, TLM, LDO.

**Cat 5 — Most holders today (13):** SXT, PARTI, LISTA, WCT, ZBT,
SAHARA, ANIME, CGPT, MITO, TURBO, ANKR, SLP, CVC.

**Cat 6 — Seeded random, seed 20261128 (14):** SUPER, XEC, CFX, IOTA,
XTZ, ORCA, A, RUNE, GLM, WIF, SEI, JTO, KAIA, TIA.

**Audit trail (full detail in `work/reconciliation_audit.json`):**
- Reconciliation script `work/reconcile.py` merges Cats 1–6 with
  precedence Cat 1 → Cat 6, applies the exclusion set (stables/pegged/
  wrapped/tokenised/RWA + non-ASCII + GRAM), and asserts: total 100,
  no duplicates, no overlap with existing-100, every pair TRADING in
  live exchangeInfo, none in the exclusion set. All asserts passed on
  the final run (second run; the first run caught the 牛来 duplicate
  and the five fiat-pegged tokens in Cat 2 — see §8).
- Cross-category claims: Cat 1 claims ZAMA/XRP/RAY/SENT (would have
  ranked in Cat 2); Cat 2 claims MEGA (Cat 1 reserve), CVX (drawn in
  Cat 6 first), MET/SYRUP/GENIUS/PROM (drawn in Cat 6); Cat 4 claims
  JASMY/LDO (drawn in Cat 6); Cat 3's reserves JTO and Cat 1's reserves
  TIA/SEI/XTZ are picked by Cat 6 (not claimed earlier). Cat 3 reserves
  LUMIA/BERA/HIVE/LUNA/KERNEL/BARD/SAGA/BAND and Cat 1 reserves
  GENIUS/ESP (claimed by Cat 2) were not needed.
- Overlap with the 54 extra `data/` dirs (not part of the 100-coin
  dataset, §0): 36 of the 100 new coins have a `data/` dir already
  (ADA, APT, ATOM, AVAX, BCH, CFX, CVX, DOGE, DOT, ETC, GALA, GLM,
  HBAR, IO, IOTA, JASMY, JTO, LDO, LTC, NEAR, NEXO, PROM, RAY, RUNE,
  SEI, STX, SUPER, TIA, WIF, XEC, XLM, XPL, XRP, XTZ, ZEN, ZRO) —
  the download worker must **extend** these back to 2024-03-03, not
  skip them (their existing bars start Sep 2024 at earliest).

## 10. Verification checklist (completed 2026-11-28 ~14:00 WIB)

- [x] All 100 have a Binance USDT spot pair in TRADING status (live
  exchangeInfo, 2026-11-28; `work/binance_trading_usdt_bases.json`,
  531 bases; Cat 2 klines fetched for all 531).
- [x] No overlap with `existing-100.json` (asserted in reconcile.py;
  0 overlaps).
- [x] No stable / wrapped / pegged / RWA-fund token in the list
  (identity-checked per coin; 130 tokenised bases + ~60 stable/pegged/
  wrapped symbols excluded; peg-signature check |ret| < 3% clean).
- [x] Category counts sum to 100 (21/26/13/13/13/14).
- [x] `universe-100new.json` written with symbol, category, Binance pair
  symbol and listing/start note per coin.
