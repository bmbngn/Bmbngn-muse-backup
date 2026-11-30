# Binance RWA coverage — TradingView download

Downloaded 2026-11-28 (UTC 05:20–05:33) by the Binance RWA worker (stage 1: discovery + download only, no ML).
Source: TradingView scanner + raw websocket (`tv_client.py` protocol). Binance's own API is geo-blocked from this VM (HTTP 451 on `fapi.binance.com` / `api.binance.com`, re-verified 2026-11-28) and was NOT used.

## Headline

- **325 symbol-files, 0 failures, 1,060,301 hourly candles** (826,176 perp + 234,125 spot).
- **250 Binance USDT perpetual contracts** (TradFi perps) + **75 Binance spot pairs** (73 bStocks + PAXG/XAUT).
- **250 distinct traditional assets** (QNT spot and QNTX perp are both Quantinuum; PAXG/XAUT appear in both venues).
- Every file ends at the **2026-11-27 23:00 UTC** candle (last full hour of 2026-11-27). All timestamps UTC, columns `t,o,h,l,c,v` (`t` = candle-open unix seconds).
- 160/325 files have zero missing hours in-range; worst file has 34 missing hours (PATH perp). Total missing hours in-range: 668 of ~1,061,000 expected (~0.06%).

## Breakdown by category (perps, Atlas underlying class)

| Category | Count | Notes |
|---|---:|---|
| US / international equities & ETFs (perp) | 235 | Stocks + ETFs incl. leveraged/inverse ETFs (SOXL, TQQQ, SQQQ, AMDL, SKUU, NVDL…), index ETFs (SPY, QQQ, IWM, DIA-equivalents are absent — see exclusions), country ETFs (EWJ/EWZ/EWT/EWY/EWZS), sector ETFs (SMH, SOXX, XLE, XBI, GDX, URNM, IGV, BITO, IBIT) |
| Commodities (perp) | 8 | XAU gold, XAG silver, XPT platinum, XPD palladium, COPPER, CL WTI, BZ Brent, NATGAS |
| Pre-IPO / pre-market equities (perp) | 4 | OPENAI, MOONSHOT, OURA, PREDICT |
| FX (perp) | 1 | USDBRL (USD/BRL) |
| Tokenized gold (perp) | 2 | PAXG, XAUT — Atlas classes these crypto, but they are tokenized physical gold |
| bStocks spot | 73 | Binance tokenized US stocks/ETFs, 1:1 share-backed, ticker + `B` suffix (e.g. TSLAB) |
| Tokenized gold (spot) | 2 | PAXGUSDT, XAUTUSDT |

Note: the 235 'equity' perps include Asian listings (TENCENT, SAMSUNG, SKHYNIX, KODEX200, NAVER, CXMT, HK0700/HK0992/HK1810/HK1888/HK0625 quanto contracts, HYUNDAI, LGELECTRONICS, KUAISHOU, MEITUAN, POPMART, HANMI) and pre-IPO names that later listed (SPCX SpaceX, QNTX Quantinuum, ANT Ant Group).

## File layout

```
research/rwa-data/binance/<BASE>_<venue>/candles_1h.csv   # e.g. TSLA_perp, TSLA_spot, PAXG_spot
research/rwa-data/binance/coverage.json                  # machine-readable per-asset coverage
research/rwa-data/binance/download_log.jsonl             # per-asset download log
research/rwa-data/binance-coverage.md                    # this file
```
Spot files use the bStock pair (`<TICKER>BUSDT`, e.g. `TSLABUSDT`); perp files use `<TICKER>USDT.P` on TradingView.

## What was checked and NOT found
- **No tokenized US Treasury / money-market tokens on Binance spot or perps.** Checked for USYC, USDY, OUSG, TBILL, STBT, BUIDL, USYC-style tickers and for treasury/bond ETFs — none listed. The only treasury exposure is via leveraged bond ETFs (TMF, TBT) as perps. (Binance integrated USYC/cUSDO/BUIDL as collateral in 2025, but they are not tradable Binance listings.)
- **No tokenized stocks from the 2021 program.** Binance's 2021 stock tokens (TSLA, COIN, MSTR, AAPL, MSFT) were delisted in 2021; the current listings are the new 2026 programs (TradFi perps from Dec 2025, bStocks from Jun 2026), not a continuation.
- **No silver/platinum tokenized spot** (only perps XAG/XPT/XPD); no tokenized oil/gas spot (only perps CL/BZ/NATGAS). Spot commodities are gold only (PAXG, XAUT).
- **No Dow Jones ETF perp.** DIAUSDT(.P) on Binance is the crypto DIA token (close $0.116), not the Dow ETF — excluded. No DJIA/NDX index perps exist.
- **No SPX (S&P 500 index) perp.** SPXUSDT(.P) is the crypto SPX6900 token (close $0.27), not the S&P 500 — excluded. The S&P 500 exposure is via SPY/QQQ perps and SPYB/QQQB spot.
- **No STX (Seagate) perp under `STX`.** STXUSDT(.P) is the crypto Stacks token; Seagate trades as the `STXX` perp and `STXB` spot — both included.
- **ANTHROPIC perp delisted.** It was in Binance's catalogue but disappeared as of ~2026-11-23 (per the CoinRebate catalogue check); TradingView carries no ANTHROPICUSDT.P. OPENAI perp is still live.
- **ONDO excluded by design.** ONDO is an RWA-platform governance token, not a tokenized traditional asset. ONDOUSDT.P exists but was not downloaded.
- **No XAUT/PAXG in the Atlas RWA list.** Atlas classifies them crypto; they were added manually as tokenized gold (both venues) because the task explicitly asked to check spot for PAXG.
- **Two Atlas 'index' contracts excluded as non-traditional:** `ALL` ($0.45, cannot be Allstate ~$200 — unverifiable index, likely a crypto index) and `BTCDOM` (Bitcoin dominance index — crypto, not traditional).
- **No leveraged/inverse single-stock ETFs beyond the ones listed** (AMDL, INTW, MUU, MVLL, SNXX, NVDL, TSLL, MSTU, SKUU, SKDD, CSOPSAMSUNG2L, CSOPSKHYNIX2L) — the full set found is whatever Atlas lists as live; nothing else turned up in the 2,252-symbol TradingView Binance scan.
- **Treasury/bond spot: none.** No tokenized T-bill spot pair exists on Binance.

## Method
1. Full Binance universe pulled from the TradingView scanner (`scanner.tradingview.com/crypto/scan`, exchange=BINANCE): 2,252 symbols, spot + perps.
2. Perp universe cross-checked against the aperiodic Atlas Binance-futures catalogue (raw JSON, fetched 2026-11-28), which classifies Binance's own contract types: 251 live RWA contracts (236 equities, 8 commodities, 1 FX, 2 indices, 4 pre-IPO). All 250 unique Atlas RWA symbols are present on TradingView; minus ALL + BTCDOM (excluded above) plus PAXG/XAUT perps = 250 perps downloaded.
3. Spot universe = Binance's official bStock list (68 tokens, web3.binance.com eligible-tokens page, Aug 2026) + 5 added 2026-11-25 (ARTY, FRHCB, IBITB, IGVB, SOXXB, per Binance's 25 Nov notice) + PAXG/XAUT = 75 spot pairs. Every bStock price was cross-checked against its perp close (they match to <0.5%); ambiguous tickers (ANT, BNC, BOT, RAM, PENG, VRT, SKUU, BWET, PAYP, LYTE, ZCSH, NOW, STXX, KSTR, etc.) were verified individually against Binance announcements / Finnhub / the Atlas classification before inclusion.
4. Candles: 1h, full history per symbol, via `tv_client.py` websocket + `request_more_data` paging (verified: 1,000-bar initial + 5,000-bar pages; TSLA history starts exactly at its 28 Jan 2026 listing). Retry once per asset on failure; 0 failures.

## Limitations the ML worker must know
- **TradingView anonymous websocket caps history at ~7,950 1h bars (~331 days, back to 2026-01-01).** Verified with BTCUSDT: even a 2017 asset stops at 2026-01-01. Only gold is affected here: PAXG spot/perp and XAU perp start 2026-01-01 (XAU perp listed Dec 2025, so ~1 month of Dec-2025 history is missing; PAXG spot has years of pre-2026 history that this route cannot reach). Every other asset's file is complete from its listing date. If pre-2026 gold history is needed, use another source (e.g. Gate's PAXG/XAUT, or a gold price series).
- **Perps are derivatives, not the asset.** TradFi perps are USDT-settled, 24/7, with funding every 8h and dividend adjustments via special funding; weekends/holidays price off Binance's own order book (order-book EWMA mode) with mark-to-index caps (±5% equities weekdays, ±3% weekends; ±3% commodities). Off-hours prints are Binance's, not the underlying market's — this is exactly the session effect the ML test is about, but it means off-hours 'prices' partly reflect Binance's own book.
- **bStocks spot trades 24/7 on Binance but is backed 1:1 by shares held in custody; redemptions back to shares happen only in market hours.** Spot bStock prices track the underlying via oracles.
- **Two perps launched on the last day of the window** (XIAOMI, HK1888, listed 2026-11-27 02:30 UTC) — only 22 candles each; too short for ML, kept for completeness.
- **ANT perp history is only ~11 days** (equity ANT launched 2026-11-17; Atlas's 2021-12-27 date belongs to the crypto ANT capture, not this contract).
- **Small in-range gaps (0–34 missing hours)** occur on some contracts (exchange halts/maintenance); the largest is PATH perp (34h). Treat gaps as missing, do not forward-fill blindly across them for session analysis.
- **No funding/OI/LSR data** — TradingView does not provide it (same as the Binance scanner's known limitation).

## Per-asset coverage

First/last are the first/last 1h candle in the file (UTC). 'Gaps' = missing whole hours between first and last candle. 'Listed' = Atlas first-capture date (Binance listing, where known).

### Venue: Binance perp

| Base | TV symbol | First candle | Last candle | Rows | Gaps |
|---|---|---|---|---:|---:|
| AAOI | BINANCE:AAOIUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| AAPL | BINANCE:AAPLUSDT.P | 2026-04-06 | 2026-11-27 | 5651 | 0 |
| ABBV | BINANCE:ABBVUSDT.P | 2026-10-26 | 2026-11-27 | 775 | 8 |
| ACN | BINANCE:ACNUSDT.P | 2026-09-29 | 2026-11-27 | 1429 | 2 |
| ADBE | BINANCE:ADBEUSDT.P | 2026-06-11 | 2026-11-27 | 4071 | 0 |
| AGPU | BINANCE:AGPUUSDT.P | 2026-09-18 | 2026-11-27 | 1693 | 2 |
| AKAM | BINANCE:AKAMUSDT.P | 2026-10-06 | 2026-11-27 | 1256 | 7 |
| ALAB | BINANCE:ALABUSDT.P | 2026-06-22 | 2026-11-27 | 3803 | 0 |
| AMAT | BINANCE:AMATUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| AMC | BINANCE:AMCUSDT.P | 2026-09-18 | 2026-11-27 | 1693 | 2 |
| AMDL | BINANCE:AMDLUSDT.P | 2026-11-20 | 2026-11-27 | 183 | 0 |
| AMD | BINANCE:AMDUSDT.P | 2026-05-06 | 2026-11-27 | 4931 | 0 |
| AMGN | BINANCE:AMGNUSDT.P | 2026-10-29 | 2026-11-27 | 707 | 3 |
| AMZN | BINANCE:AMZNUSDT.P | 2026-02-09 | 2026-11-27 | 6994 | 0 |
| ANET | BINANCE:ANETUSDT.P | 2026-09-18 | 2026-11-27 | 1688 | 7 |
| ANT | BINANCE:ANTUSDT.P | 2026-11-17 | 2026-11-27 | 254 | 0 |
| APLD | BINANCE:APLDUSDT.P | 2026-09-18 | 2026-11-27 | 1692 | 3 |
| APP | BINANCE:APPUSDT.P | 2026-07-10 | 2026-11-27 | 3374 | 2 |
| ARM | BINANCE:ARMUSDT.P | 2026-05-26 | 2026-11-27 | 4451 | 0 |
| ARTY | BINANCE:ARTYUSDT.P | 2026-11-18 | 2026-11-27 | 230 | 1 |
| ASML | BINANCE:ASMLUSDT.P | 2026-06-11 | 2026-11-27 | 4070 | 1 |
| ASTS | BINANCE:ASTSUSDT.P | 2026-06-01 | 2026-11-27 | 4307 | 0 |
| AVGO | BINANCE:AVGOUSDT.P | 2026-04-20 | 2026-11-27 | 5315 | 0 |
| AXTI | BINANCE:AXTIUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| BABA | BINANCE:BABAUSDT.P | 2026-04-20 | 2026-11-27 | 5315 | 0 |
| BAC | BINANCE:BACUSDT.P | 2026-10-21 | 2026-11-27 | 903 | 0 |
| BBX | BINANCE:BBXUSDT.P | 2026-06-01 | 2026-11-27 | 4306 | 1 |
| BE | BINANCE:BEUSDT.P | 2026-05-26 | 2026-11-27 | 4451 | 0 |
| BITO | BINANCE:BITOUSDT.P | 2026-07-27 | 2026-11-27 | 2958 | 5 |
| BMNR | BINANCE:BMNRUSDT.P | 2026-06-11 | 2026-11-27 | 4071 | 0 |
| BNC | BINANCE:BNCUSDT.P | 2026-07-09 | 2026-11-27 | 3393 | 1 |
| BOT | BINANCE:BOTUSDT.P | 2026-07-09 | 2026-11-27 | 3394 | 0 |
| BRKB | BINANCE:BRKBUSDT.P | 2026-05-18 | 2026-11-27 | 4642 | 1 |
| BSP | BINANCE:BSPUSDT.P | 2026-07-02 | 2026-11-27 | 3565 | 2 |
| BWET | BINANCE:BWETUSDT.P | 2026-09-29 | 2026-11-27 | 1431 | 0 |
| BX | BINANCE:BXUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| BYD | BINANCE:BYDUSDT.P | 2026-09-07 | 2026-11-27 | 1963 | 3 |
| BZ | BINANCE:BZUSDT.P | 2026-04-01 | 2026-11-27 | 5775 | 0 |
| CAT | BINANCE:CATUSDT.P | 2026-07-02 | 2026-11-27 | 3565 | 2 |
| CBRS | BINANCE:CBRSUSDT.P | 2026-05-19 | 2026-11-27 | 4623 | 0 |
| CCJ | BINANCE:CCJUSDT.P | 2026-11-18 | 2026-11-27 | 230 | 1 |
| CEG | BINANCE:CEGUSDT.P | 2026-10-21 | 2026-11-27 | 892 | 11 |
| CIEN | BINANCE:CIENUSDT.P | 2026-06-22 | 2026-11-27 | 3794 | 9 |
| CL | BINANCE:CLUSDT.P | 2026-04-01 | 2026-11-27 | 5775 | 0 |
| COHR | BINANCE:COHRUSDT.P | 2026-05-26 | 2026-11-27 | 4451 | 0 |
| COIN | BINANCE:COINUSDT.P | 2026-02-09 | 2026-11-27 | 6993 | 0 |
| COPPER | BINANCE:COPPERUSDT.P | 2026-03-06 | 2026-11-27 | 6399 | 0 |
| COST | BINANCE:COSTUSDT.P | 2026-06-09 | 2026-11-27 | 4117 | 2 |
| CRCL | BINANCE:CRCLUSDT.P | 2026-02-09 | 2026-11-27 | 6994 | 0 |
| CRDO | BINANCE:CRDOUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| CRML | BINANCE:CRMLUSDT.P | 2026-09-29 | 2026-11-27 | 1427 | 4 |
| CRM | BINANCE:CRMUSDT.P | 2026-06-03 | 2026-11-27 | 4262 | 1 |
| CRWD | BINANCE:CRWDUSDT.P | 2026-06-08 | 2026-11-27 | 4130 | 13 |
| CRWV | BINANCE:CRWVUSDT.P | 2026-05-18 | 2026-11-27 | 4643 | 0 |
| CSCO | BINANCE:CSCOUSDT.P | 2026-05-15 | 2026-11-27 | 4714 | 1 |
| CSOPSAMSUNG2L | BINANCE:CSOPSAMSUNG2LUSDT.P | 2026-08-11 | 2026-11-27 | 2614 | 0 |
| CSOPSKHYNIX2L | BINANCE:CSOPSKHYNIX2LUSDT.P | 2026-08-11 | 2026-11-27 | 2614 | 0 |
| CVNA | BINANCE:CVNAUSDT.P | 2026-09-28 | 2026-11-27 | 1451 | 4 |
| CXMT | BINANCE:CXMTUSDT.P | 2026-08-18 | 2026-11-27 | 2443 | 0 |
| CYPH | BINANCE:CYPHUSDT.P | 2026-09-18 | 2026-11-27 | 1695 | 0 |
| DDOG | BINANCE:DDOGUSDT.P | 2026-09-02 | 2026-11-27 | 2076 | 2 |
| DELL | BINANCE:DELLUSDT.P | 2026-06-03 | 2026-11-27 | 4263 | 0 |
| DIS | BINANCE:DISUSDT.P | 2026-05-15 | 2026-11-27 | 4711 | 4 |
| DJT | BINANCE:DJTUSDT.P | 2026-08-25 | 2026-11-27 | 2271 | 0 |
| DKNG | BINANCE:DKNGUSDT.P | 2026-06-10 | 2026-11-27 | 4094 | 1 |
| DRAM | BINANCE:DRAMUSDT.P | 2026-05-18 | 2026-11-27 | 4642 | 0 |
| EBAY | BINANCE:EBAYUSDT.P | 2026-06-09 | 2026-11-27 | 4115 | 4 |
| EIDO | BINANCE:EIDOUSDT.P | 2026-10-26 | 2026-11-27 | 780 | 3 |
| EQT | BINANCE:EQTUSDT.P | 2026-10-26 | 2026-11-27 | 780 | 3 |
| ETN | BINANCE:ETNUSDT.P | 2026-11-18 | 2026-11-27 | 230 | 1 |
| EWJ | BINANCE:EWJUSDT.P | 2026-03-19 | 2026-11-27 | 6082 | 1 |
| EWT | BINANCE:EWTUSDT.P | 2026-06-01 | 2026-11-27 | 4305 | 2 |
| EWY | BINANCE:EWYUSDT.P | 2026-03-16 | 2026-11-27 | 6155 | 0 |
| EWZS | BINANCE:EWZSUSDT.P | 2026-10-29 | 2026-11-27 | 710 | 0 |
| EWZ | BINANCE:EWZUSDT.P | 2026-06-10 | 2026-11-27 | 4094 | 1 |
| FLEX | BINANCE:FLEXUSDT.P | 2026-07-02 | 2026-11-27 | 3557 | 10 |
| FLNC | BINANCE:FLNCUSDT.P | 2026-05-18 | 2026-11-27 | 4643 | 0 |
| FRHC | BINANCE:FRHCUSDT.P | 2026-11-12 | 2026-11-27 | 375 | 0 |
| FWDI | BINANCE:FWDIUSDT.P | 2026-07-09 | 2026-11-27 | 3394 | 0 |
| GDX | BINANCE:GDXUSDT.P | 2026-08-17 | 2026-11-27 | 2447 | 12 |
| GEV | BINANCE:GEVUSDT.P | 2026-07-10 | 2026-11-27 | 3374 | 2 |
| GIGADEV | BINANCE:GIGADEVUSDT.P | 2026-08-03 | 2026-11-27 | 2802 | 1 |
| GLW | BINANCE:GLWUSDT.P | 2026-06-11 | 2026-11-27 | 4071 | 0 |
| GME | BINANCE:GMEUSDT.P | 2026-06-10 | 2026-11-27 | 4090 | 5 |
| GOOGL | BINANCE:GOOGLUSDT.P | 2026-03-26 | 2026-11-27 | 5914 | 0 |
| GPRO | BINANCE:GPROUSDT.P | 2026-09-03 | 2026-11-27 | 2050 | 1 |
| GS | BINANCE:GSUSDT.P | 2026-07-29 | 2026-11-27 | 2912 | 7 |
| GTLB | BINANCE:GTLBUSDT.P | 2026-09-02 | 2026-11-27 | 2068 | 10 |
| HANMI | BINANCE:HANMIUSDT.P | 2026-08-14 | 2026-11-27 | 2537 | 5 |
| HD | BINANCE:HDUSDT.P | 2026-05-15 | 2026-11-27 | 4712 | 3 |
| HIMS | BINANCE:HIMSUSDT.P | 2026-06-09 | 2026-11-27 | 4117 | 2 |
| HK0625 | BINANCE:HK0625USDT.P | 2026-09-01 | 2026-11-27 | 2098 | 12 |
| HK0700 | BINANCE:HK0700USDT.P | 2026-07-22 | 2026-11-27 | 3092 | 1 |
| HK0992 | BINANCE:HK0992USDT.P | 2026-09-07 | 2026-11-27 | 1956 | 10 |
| HK1810 | BINANCE:HK1810USDT.P | 2026-07-22 | 2026-11-27 | 3093 | 0 |
| HK1888 | BINANCE:HK1888USDT.P | 2026-11-27 | 2026-11-27 | 22 | 0 |
| HOOD | BINANCE:HOODUSDT.P | 2026-02-02 | 2026-11-27 | 7162 | 0 |
| HPE | BINANCE:HPEUSDT.P | 2026-06-08 | 2026-11-27 | 4143 | 0 |
| HUT | BINANCE:HUTUSDT.P | 2026-09-18 | 2026-11-27 | 1693 | 2 |
| HYUNDAI | BINANCE:HYUNDAIUSDT.P | 2026-06-02 | 2026-11-27 | 4291 | 2 |
| IBIT | BINANCE:IBITUSDT.P | 2026-11-18 | 2026-11-27 | 231 | 0 |
| IBKR | BINANCE:IBKRUSDT.P | 2026-10-21 | 2026-11-27 | 903 | 0 |
| IBM | BINANCE:IBMUSDT.P | 2026-06-03 | 2026-11-27 | 4263 | 0 |
| IGV | BINANCE:IGVUSDT.P | 2026-11-18 | 2026-11-27 | 231 | 0 |
| INTC | BINANCE:INTCUSDT.P | 2026-02-02 | 2026-11-27 | 7162 | 0 |
| INTW | BINANCE:INTWUSDT.P | 2026-07-09 | 2026-11-27 | 3394 | 0 |
| IONQ | BINANCE:IONQUSDT.P | 2026-08-28 | 2026-11-27 | 2199 | 0 |
| IREN | BINANCE:IRENUSDT.P | 2026-06-03 | 2026-11-27 | 4263 | 0 |
| IWM | BINANCE:IWMUSDT.P | 2026-06-08 | 2026-11-27 | 4142 | 1 |
| JNJ | BINANCE:JNJUSDT.P | 2026-11-20 | 2026-11-27 | 183 | 0 |
| JPM | BINANCE:JPMUSDT.P | 2026-05-18 | 2026-11-27 | 4642 | 1 |
| KLAC | BINANCE:KLACUSDT.P | 2026-06-22 | 2026-11-27 | 3801 | 2 |
| KODEX200 | BINANCE:KODEX200USDT.P | 2026-08-14 | 2026-11-27 | 2530 | 12 |
| KORU | BINANCE:KORUUSDT.P | 2026-06-22 | 2026-11-27 | 3795 | 8 |
| KO | BINANCE:KOUSDT.P | 2026-08-06 | 2026-11-27 | 2727 | 0 |
| KSTR | BINANCE:KSTRUSDT.P | 2026-07-02 | 2026-11-27 | 3565 | 2 |
| KUAISHOU | BINANCE:KUAISHOUUSDT.P | 2026-08-11 | 2026-11-27 | 2613 | 1 |
| LGELECTRONICS | BINANCE:LGELECTRONICSUSDT.P | 2026-08-14 | 2026-11-27 | 2537 | 5 |
| LITE | BINANCE:LITEUSDT.P | 2026-05-15 | 2026-11-27 | 4715 | 0 |
| LLY | BINANCE:LLYUSDT.P | 2026-06-01 | 2026-11-27 | 4307 | 0 |
| LRCX | BINANCE:LRCXUSDT.P | 2026-06-22 | 2026-11-27 | 3803 | 0 |
| LYTE | BINANCE:LYTEUSDT.P | 2026-08-17 | 2026-11-27 | 2453 | 6 |
| MARA | BINANCE:MARAUSDT.P | 2026-08-28 | 2026-11-27 | 2196 | 3 |
| MCD | BINANCE:MCDUSDT.P | 2026-10-06 | 2026-11-27 | 1263 | 0 |
| MDB | BINANCE:MDBUSDT.P | 2026-09-02 | 2026-11-27 | 2068 | 10 |
| MDT | BINANCE:MDTUSDT.P | 2026-10-21 | 2026-11-27 | 902 | 1 |
| MEITUAN | BINANCE:MEITUANUSDT.P | 2026-08-11 | 2026-11-27 | 2607 | 7 |
| MELI | BINANCE:MELIUSDT.P | 2026-10-29 | 2026-11-27 | 708 | 2 |
| META | BINANCE:METAUSDT.P | 2026-03-26 | 2026-11-27 | 5914 | 0 |
| MINIMAX | BINANCE:MINIMAXUSDT.P | 2026-07-17 | 2026-11-27 | 3213 | 0 |
| MOONSHOT | BINANCE:MOONSHOTUSDT.P | 2026-09-22 | 2026-11-27 | 1598 | 2 |
| MP | BINANCE:MPUSDT.P | 2026-09-29 | 2026-11-27 | 1427 | 4 |
| MRK | BINANCE:MRKUSDT.P | 2026-08-28 | 2026-11-27 | 2179 | 20 |
| MRNA | BINANCE:MRNAUSDT.P | 2026-08-25 | 2026-11-27 | 2271 | 0 |
| MRVL | BINANCE:MRVLUSDT.P | 2026-05-15 | 2026-11-27 | 4714 | 0 |
| MSFT | BINANCE:MSFTUSDT.P | 2026-04-20 | 2026-11-27 | 5315 | 0 |
| MSTR | BINANCE:MSTRUSDT.P | 2026-02-09 | 2026-11-27 | 6994 | 0 |
| MSTU | BINANCE:MSTUUSDT.P | 2026-10-12 | 2026-11-27 | 1119 | 0 |
| MUU | BINANCE:MUUUSDT.P | 2026-07-16 | 2026-11-27 | 3231 | 0 |
| MU | BINANCE:MUUSDT.P | 2026-04-07 | 2026-11-27 | 5627 | 0 |
| MVLL | BINANCE:MVLLUSDT.P | 2026-06-29 | 2026-11-27 | 3635 | 0 |
| NATGAS | BINANCE:NATGASUSDT.P | 2026-04-01 | 2026-11-27 | 5775 | 0 |
| NAVER | BINANCE:NAVERUSDT.P | 2026-08-14 | 2026-11-27 | 2520 | 22 |
| NBIS | BINANCE:NBISUSDT.P | 2026-05-26 | 2026-11-27 | 4451 | 0 |
| NET | BINANCE:NETUSDT.P | 2026-08-17 | 2026-11-27 | 2457 | 2 |
| NFLX | BINANCE:NFLXUSDT.P | 2026-06-09 | 2026-11-27 | 4119 | 0 |
| NIO | BINANCE:NIOUSDT.P | 2026-11-20 | 2026-11-27 | 183 | 0 |
| NKE | BINANCE:NKEUSDT.P | 2026-09-29 | 2026-11-27 | 1430 | 1 |
| NOK | BINANCE:NOKUSDT.P | 2026-06-01 | 2026-11-27 | 4307 | 0 |
| NOW | BINANCE:NOWUSDT.P | 2026-06-03 | 2026-11-27 | 4263 | 0 |
| NU | BINANCE:NUUSDT.P | 2026-11-12 | 2026-11-27 | 375 | 0 |
| NVDA | BINANCE:NVDAUSDT.P | 2026-03-26 | 2026-11-27 | 5914 | 0 |
| NVDL | BINANCE:NVDLUSDT.P | 2026-09-02 | 2026-11-27 | 2076 | 2 |
| NVO | BINANCE:NVOUSDT.P | 2026-06-01 | 2026-11-27 | 4306 | 1 |
| OKLO | BINANCE:OKLOUSDT.P | 2026-09-28 | 2026-11-27 | 1453 | 2 |
| ONDS | BINANCE:ONDSUSDT.P | 2026-06-03 | 2026-11-27 | 4262 | 1 |
| OPENAI | BINANCE:OPENAIUSDT.P | 2026-05-26 | 2026-11-27 | 4456 | 0 |
| ORCL | BINANCE:ORCLUSDT.P | 2026-05-15 | 2026-11-27 | 4715 | 0 |
| OURA | BINANCE:OURAUSDT.P | 2026-09-23 | 2026-11-27 | 1566 | 10 |
| OXY | BINANCE:OXYUSDT.P | 2026-10-29 | 2026-11-27 | 710 | 0 |
| PANW | BINANCE:PANWUSDT.P | 2026-07-21 | 2026-11-27 | 3107 | 4 |
| PATH | BINANCE:PATHUSDT.P | 2026-09-18 | 2026-11-27 | 1661 | 34 |
| PAXG | BINANCE:PAXGUSDT.P | 2026-01-01 | 2026-11-27 | 7944 | 0 |
| PAYP | BINANCE:PAYPUSDT.P | 2026-03-23 | 2026-11-27 | 5982 | 4 |
| PDD | BINANCE:PDDUSDT.P | 2026-08-28 | 2026-11-27 | 2197 | 2 |
| PENG | BINANCE:PENGUSDT.P | 2026-07-21 | 2026-11-27 | 3110 | 1 |
| PFE | BINANCE:PFEUSDT.P | 2026-10-29 | 2026-11-27 | 710 | 0 |
| PLTR | BINANCE:PLTRUSDT.P | 2026-02-09 | 2026-11-27 | 6993 | 0 |
| POPMART | BINANCE:POPMARTUSDT.P | 2026-07-23 | 2026-11-27 | 3063 | 7 |
| PREDICT | BINANCE:PREDICTUSDT.P | 2026-10-25 | 2026-11-27 | 808 | 0 |
| PYPL | BINANCE:PYPLUSDT.P | 2026-07-29 | 2026-11-27 | 2911 | 8 |
| QCOM | BINANCE:QCOMUSDT.P | 2026-05-06 | 2026-11-27 | 4931 | 0 |
| QNTX | BINANCE:QNTXUSDT.P | 2026-05-29 | 2026-11-27 | 4384 | 0 |
| QQQ | BINANCE:QQQUSDT.P | 2026-04-06 | 2026-11-27 | 5651 | 0 |
| RAM | BINANCE:RAMUSDT.P | 2026-08-25 | 2026-11-27 | 2271 | 0 |
| RDDT | BINANCE:RDDTUSDT.P | 2026-08-06 | 2026-11-27 | 2727 | 0 |
| RDW | BINANCE:RDWUSDT.P | 2026-10-12 | 2026-11-27 | 1119 | 0 |
| RIVN | BINANCE:RIVNUSDT.P | 2026-06-10 | 2026-11-27 | 4091 | 4 |
| RKLB | BINANCE:RKLBUSDT.P | 2026-05-18 | 2026-11-27 | 4642 | 0 |
| RUM | BINANCE:RUMUSDT.P | 2026-09-28 | 2026-11-27 | 1449 | 6 |
| SAMSUNGEM | BINANCE:SAMSUNGEMUSDT.P | 2026-08-14 | 2026-11-27 | 2529 | 13 |
| SAMSUNG | BINANCE:SAMSUNGUSDT.P | 2026-06-02 | 2026-11-27 | 4293 | 0 |
| SECZ | BINANCE:SECZUSDT.P | 2026-09-29 | 2026-11-27 | 1431 | 0 |
| SHAZ | BINANCE:SHAZUSDT.P | 2026-07-21 | 2026-11-27 | 3111 | 0 |
| SHOP | BINANCE:SHOPUSDT.P | 2026-08-17 | 2026-11-27 | 2452 | 7 |
| SKDD | BINANCE:SKDDUSDT.P | 2026-08-25 | 2026-11-27 | 2271 | 0 |
| SKHYNIX | BINANCE:SKHYNIXUSDT.P | 2026-06-02 | 2026-11-27 | 4293 | 0 |
| SKHY | BINANCE:SKHYUSDT.P | 2026-07-10 | 2026-11-27 | 3369 | 0 |
| SKUU | BINANCE:SKUUUSDT.P | 2026-08-25 | 2026-11-27 | 2271 | 0 |
| SMCI | BINANCE:SMCIUSDT.P | 2026-06-22 | 2026-11-27 | 3802 | 1 |
| SMH | BINANCE:SMHUSDT.P | 2026-07-29 | 2026-11-27 | 2915 | 4 |
| SMR | BINANCE:SMRUSDT.P | 2026-10-29 | 2026-11-27 | 709 | 1 |
| SNDK | BINANCE:SNDKUSDT.P | 2026-04-07 | 2026-11-27 | 5627 | 0 |
| SNOW | BINANCE:SNOWUSDT.P | 2026-07-10 | 2026-11-27 | 3373 | 3 |
| SNPS | BINANCE:SNPSUSDT.P | 2026-10-12 | 2026-11-27 | 1107 | 12 |
| SNXX | BINANCE:SNXXUSDT.P | 2026-07-09 | 2026-11-27 | 3394 | 0 |
| SOFI | BINANCE:SOFIUSDT.P | 2026-07-21 | 2026-11-27 | 3107 | 4 |
| SONY | BINANCE:SONYUSDT.P | 2026-06-22 | 2026-11-27 | 3799 | 3 |
| SOXL | BINANCE:SOXLUSDT.P | 2026-05-15 | 2026-11-27 | 4714 | 0 |
| SOXS | BINANCE:SOXSUSDT.P | 2026-07-16 | 2026-11-27 | 3231 | 0 |
| SOXX | BINANCE:SOXXUSDT.P | 2026-11-18 | 2026-11-27 | 231 | 0 |
| SPCX | BINANCE:SPCXUSDT.P | 2026-05-21 | 2026-11-27 | 4580 | 0 |
| SPY | BINANCE:SPYUSDT.P | 2026-04-06 | 2026-11-27 | 5651 | 0 |
| SQQQ | BINANCE:SQQQUSDT.P | 2026-06-29 | 2026-11-27 | 3635 | 0 |
| STM | BINANCE:STMUSDT.P | 2026-10-26 | 2026-11-27 | 777 | 6 |
| STRC | BINANCE:STRCUSDT.P | 2026-07-02 | 2026-11-27 | 3567 | 0 |
| STXX | BINANCE:STXXUSDT.P | 2026-06-11 | 2026-11-27 | 4071 | 0 |
| TBT | BINANCE:TBTUSDT.P | 2026-07-27 | 2026-11-27 | 2955 | 8 |
| TEAM | BINANCE:TEAMUSDT.P | 2026-09-02 | 2026-11-27 | 2074 | 4 |
| TEM | BINANCE:TEMUSDT.P | 2026-08-28 | 2026-11-27 | 2197 | 2 |
| TENCENT | BINANCE:TENCENTUSDT.P | 2026-07-22 | 2026-11-27 | 3093 | 0 |
| TER | BINANCE:TERUSDT.P | 2026-07-02 | 2026-11-27 | 3564 | 3 |
| TMF | BINANCE:TMFUSDT.P | 2026-07-27 | 2026-11-27 | 2956 | 7 |
| TQQQ | BINANCE:TQQQUSDT.P | 2026-06-29 | 2026-11-27 | 3635 | 0 |
| TSLA | BINANCE:TSLAUSDT.P | 2026-01-28 | 2026-11-27 | 7282 | 0 |
| TSLL | BINANCE:TSLLUSDT.P | 2026-09-02 | 2026-11-27 | 2073 | 5 |
| TSM | BINANCE:TSMUSDT.P | 2026-04-06 | 2026-11-27 | 5650 | 0 |
| TTWO | BINANCE:TTWOUSDT.P | 2026-07-02 | 2026-11-27 | 3559 | 8 |
| TWST | BINANCE:TWSTUSDT.P | 2026-09-28 | 2026-11-27 | 1450 | 5 |
| TXN | BINANCE:TXNUSDT.P | 2026-07-02 | 2026-11-27 | 3554 | 13 |
| TZA | BINANCE:TZAUSDT.P | 2026-07-16 | 2026-11-27 | 3228 | 3 |
| UBER | BINANCE:UBERUSDT.P | 2026-05-15 | 2026-11-27 | 4714 | 1 |
| UNH | BINANCE:UNHUSDT.P | 2026-09-29 | 2026-11-27 | 1420 | 11 |
| UNITREE | BINANCE:UNITREEUSDT.P | 2026-08-19 | 2026-11-27 | 2422 | 0 |
| URNM | BINANCE:URNMUSDT.P | 2026-06-09 | 2026-11-27 | 4117 | 2 |
| USAR | BINANCE:USARUSDT.P | 2026-05-06 | 2026-11-27 | 4931 | 0 |
| USDBRL | BINANCE:USDBRLUSDT.P | 2026-09-21 | 2026-11-27 | 1615 | 3 |
| USDEX | BINANCE:USDEXUSDT.P | 2026-10-06 | 2026-11-27 | 1263 | 0 |
| UVXY | BINANCE:UVXYUSDT.P | 2026-06-11 | 2026-11-27 | 4069 | 2 |
| VKTX | BINANCE:VKTXUSDT.P | 2026-10-06 | 2026-11-27 | 1254 | 9 |
| VRT | BINANCE:VRTUSDT.P | 2026-07-10 | 2026-11-27 | 3371 | 5 |
| VST | BINANCE:VSTUSDT.P | 2026-08-17 | 2026-11-27 | 2459 | 0 |
| V | BINANCE:VUSDT.P | 2026-05-18 | 2026-11-27 | 4643 | 0 |
| WDC | BINANCE:WDCUSDT.P | 2026-05-26 | 2026-11-27 | 4451 | 0 |
| WEN | BINANCE:WENUSDT.P | 2026-07-09 | 2026-11-27 | 3393 | 1 |
| WMT | BINANCE:WMTUSDT.P | 2026-05-18 | 2026-11-27 | 4642 | 1 |
| XAG | BINANCE:XAGUSDT.P | 2026-01-07 | 2026-11-27 | 7790 | 0 |
| XAUT | BINANCE:XAUTUSDT.P | 2026-03-26 | 2026-11-27 | 5914 | 0 |
| XAU | BINANCE:XAUUSDT.P | 2026-01-01 | 2026-11-27 | 7944 | 0 |
| XBI | BINANCE:XBIUSDT.P | 2026-07-09 | 2026-11-27 | 3378 | 16 |
| XIAOMI | BINANCE:XIAOMIUSDT.P | 2026-11-27 | 2026-11-27 | 22 | 0 |
| XLE | BINANCE:XLEUSDT.P | 2026-06-10 | 2026-11-27 | 4094 | 1 |
| XOM | BINANCE:XOMUSDT.P | 2026-09-28 | 2026-11-27 | 1454 | 1 |
| XPD | BINANCE:XPDUSDT.P | 2026-01-30 | 2026-11-27 | 7238 | 0 |
| XPT | BINANCE:XPTUSDT.P | 2026-01-30 | 2026-11-27 | 7238 | 0 |
| ZCSH | BINANCE:ZCSHUSDT.P | 2026-10-12 | 2026-11-27 | 1119 | 0 |
| ZHIPU | BINANCE:ZHIPUUSDT.P | 2026-07-17 | 2026-11-27 | 3213 | 0 |
| ZHONGJI | BINANCE:ZHONGJIUSDT.P | 2026-08-14 | 2026-11-27 | 2542 | 0 |
| ZM | BINANCE:ZMUSDT.P | 2026-06-10 | 2026-11-27 | 4090 | 5 |
| ZS | BINANCE:ZSUSDT.P | 2026-09-02 | 2026-11-27 | 2071 | 7 |

### Venue: Binance spot

| Base | TV symbol | First candle | Last candle | Rows | Gaps |
|---|---|---|---|---:|---:|
| AAOI | BINANCE:AAOIBUSDT | 2026-07-15 | 2026-11-27 | 3249 | 2 |
| AAPL | BINANCE:AAPLBUSDT | 2026-07-29 | 2026-11-27 | 2916 | 0 |
| ALAB | BINANCE:ALABBUSDT | 2026-08-05 | 2026-11-27 | 2747 | 1 |
| AMAT | BINANCE:AMATBUSDT | 2026-07-29 | 2026-11-27 | 2914 | 2 |
| AMD | BINANCE:AMDBUSDT | 2026-06-23 | 2026-11-27 | 3778 | 1 |
| AMZN | BINANCE:AMZNBUSDT | 2026-07-29 | 2026-11-27 | 2915 | 1 |
| ARM | BINANCE:ARMBUSDT | 2026-07-15 | 2026-11-27 | 3248 | 3 |
| ARTY | BINANCE:ARTYBUSDT | 2026-11-25 | 2026-11-27 | 60 | 0 |
| ASML | BINANCE:ASMLBUSDT | 2026-08-05 | 2026-11-27 | 2746 | 2 |
| ASTS | BINANCE:ASTSBUSDT | 2026-08-05 | 2026-11-27 | 2745 | 3 |
| AVGO | BINANCE:AVGOBUSDT | 2026-07-15 | 2026-11-27 | 3250 | 1 |
| AXTI | BINANCE:AXTIBUSDT | 2026-07-22 | 2026-11-27 | 3082 | 1 |
| BABA | BINANCE:BABABUSDT | 2026-07-15 | 2026-11-27 | 3250 | 1 |
| BE | BINANCE:BEBUSDT | 2026-07-29 | 2026-11-27 | 2915 | 1 |
| BMNR | BINANCE:BMNRBUSDT | 2026-08-05 | 2026-11-27 | 2747 | 1 |
| CBRS | BINANCE:CBRSBUSDT | 2026-07-07 | 2026-11-27 | 3441 | 2 |
| COHR | BINANCE:COHRBUSDT | 2026-08-05 | 2026-11-27 | 2748 | 0 |
| COIN | BINANCE:COINBUSDT | 2026-07-07 | 2026-11-27 | 3442 | 1 |
| CRCL | BINANCE:CRCLBUSDT | 2026-06-11 | 2026-11-27 | 4062 | 0 |
| CRDO | BINANCE:CRDOBUSDT | 2026-08-05 | 2026-11-27 | 2745 | 3 |
| CRWV | BINANCE:CRWVBUSDT | 2026-07-22 | 2026-11-27 | 3082 | 1 |
| DELL | BINANCE:DELLBUSDT | 2026-07-29 | 2026-11-27 | 2914 | 2 |
| DJT | BINANCE:DJTBUSDT | 2026-08-26 | 2026-11-27 | 2244 | 0 |
| DRAM | BINANCE:DRAMBUSDT | 2026-07-07 | 2026-11-27 | 3443 | 0 |
| EWY | BINANCE:EWYBUSDT | 2026-06-23 | 2026-11-27 | 3775 | 4 |
| FLNC | BINANCE:FLNCBUSDT | 2026-07-29 | 2026-11-27 | 2916 | 0 |
| FRHC | BINANCE:FRHCBUSDT | 2026-11-25 | 2026-11-27 | 59 | 1 |
| GLW | BINANCE:GLWBUSDT | 2026-07-07 | 2026-11-27 | 3443 | 0 |
| GME | BINANCE:GMEBUSDT | 2026-08-12 | 2026-11-27 | 2580 | 0 |
| GOOGL | BINANCE:GOOGLBUSDT | 2026-07-07 | 2026-11-27 | 3443 | 0 |
| GS | BINANCE:GSBUSDT | 2026-07-29 | 2026-11-27 | 2913 | 3 |
| HOOD | BINANCE:HOODBUSDT | 2026-07-15 | 2026-11-27 | 3251 | 0 |
| IBIT | BINANCE:IBITBUSDT | 2026-11-25 | 2026-11-27 | 59 | 1 |
| IBM | BINANCE:IBMBUSDT | 2026-07-15 | 2026-11-27 | 3247 | 4 |
| IGV | BINANCE:IGVBUSDT | 2026-11-25 | 2026-11-27 | 60 | 0 |
| INTC | BINANCE:INTCBUSDT | 2026-06-23 | 2026-11-27 | 3779 | 0 |
| INTW | BINANCE:INTWBUSDT | 2026-07-22 | 2026-11-27 | 3083 | 0 |
| IREN | BINANCE:IRENBUSDT | 2026-08-05 | 2026-11-27 | 2747 | 1 |
| KORU | BINANCE:KORUBUSDT | 2026-07-22 | 2026-11-27 | 3083 | 0 |
| LITE | BINANCE:LITEBUSDT | 2026-06-30 | 2026-11-27 | 3610 | 1 |
| META | BINANCE:METABUSDT | 2026-06-30 | 2026-11-27 | 3610 | 1 |
| MRVL | BINANCE:MRVLBUSDT | 2026-07-15 | 2026-11-27 | 3249 | 2 |
| MSFT | BINANCE:MSFTBUSDT | 2026-06-30 | 2026-11-27 | 3609 | 2 |
| MSTR | BINANCE:MSTRBUSDT | 2026-06-23 | 2026-11-27 | 3779 | 0 |
| MUU | BINANCE:MUUBUSDT | 2026-07-22 | 2026-11-27 | 3083 | 0 |
| MU | BINANCE:MUBUSDT | 2026-06-11 | 2026-11-27 | 4063 | 0 |
| MVLL | BINANCE:MVLLBUSDT | 2026-07-22 | 2026-11-27 | 3082 | 1 |
| NBIS | BINANCE:NBISBUSDT | 2026-07-07 | 2026-11-27 | 3442 | 1 |
| NFLX | BINANCE:NFLXBUSDT | 2026-08-05 | 2026-11-27 | 2746 | 2 |
| NOK | BINANCE:NOKBUSDT | 2026-07-15 | 2026-11-27 | 3250 | 1 |
| NVDA | BINANCE:NVDABUSDT | 2026-06-11 | 2026-11-27 | 4062 | 0 |
| ORCL | BINANCE:ORCLBUSDT | 2026-07-22 | 2026-11-27 | 3082 | 1 |
| PAXG | BINANCE:PAXGUSDT | 2026-01-01 | 2026-11-27 | 7944 | 0 |
| PLTR | BINANCE:PLTRBUSDT | 2026-06-30 | 2026-11-27 | 3609 | 2 |
| PYPL | BINANCE:PYPLBUSDT | 2026-07-29 | 2026-11-27 | 2915 | 1 |
| QCOM | BINANCE:QCOMBUSDT | 2026-07-07 | 2026-11-27 | 3441 | 2 |
| QNT | BINANCE:QNTBUSDT | 2026-07-22 | 2026-11-27 | 3080 | 3 |
| QQQ | BINANCE:QQQBUSDT | 2026-06-30 | 2026-11-27 | 3611 | 0 |
| RKLB | BINANCE:RKLBBUSDT | 2026-07-15 | 2026-11-27 | 3248 | 3 |
| SKHY | BINANCE:SKHYBUSDT | 2026-07-13 | 2026-11-27 | 3299 | 0 |
| SMCI | BINANCE:SMCIBUSDT | 2026-08-05 | 2026-11-27 | 2746 | 2 |
| SMH | BINANCE:SMHBUSDT | 2026-07-29 | 2026-11-27 | 2915 | 1 |
| SNDK | BINANCE:SNDKBUSDT | 2026-06-11 | 2026-11-27 | 4048 | 14 |
| SNXX | BINANCE:SNXXBUSDT | 2026-07-22 | 2026-11-27 | 3083 | 0 |
| SOXL | BINANCE:SOXLBUSDT | 2026-07-07 | 2026-11-27 | 3443 | 0 |
| SOXS | BINANCE:SOXSBUSDT | 2026-07-29 | 2026-11-27 | 2915 | 1 |
| SOXX | BINANCE:SOXXBUSDT | 2026-11-25 | 2026-11-27 | 60 | 0 |
| SPCX | BINANCE:SPCXBUSDT | 2026-06-12 | 2026-11-27 | 4039 | 0 |
| SPY | BINANCE:SPYBUSDT | 2026-07-07 | 2026-11-27 | 3443 | 0 |
| TQQQ | BINANCE:TQQQBUSDT | 2026-07-22 | 2026-11-27 | 3083 | 0 |
| TSLA | BINANCE:TSLABUSDT | 2026-06-11 | 2026-11-27 | 4062 | 0 |
| TSM | BINANCE:TSMBUSDT | 2026-07-15 | 2026-11-27 | 3250 | 1 |
| USAR | BINANCE:USARBUSDT | 2026-08-05 | 2026-11-27 | 2748 | 0 |
| WDC | BINANCE:WDCBUSDT | 2026-07-07 | 2026-11-27 | 3441 | 2 |
| XAUT | BINANCE:XAUTUSDT | 2026-03-26 | 2026-11-27 | 5914 | 0 |
