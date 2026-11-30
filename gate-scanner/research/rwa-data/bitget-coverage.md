# BITGET RWA coverage

Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). Cutoff: candles with `t < 2026-11-28T00:00:00Z`. One file per series: `rwa-data/bitget/<BASE>_<spot|perp>/candles_1h.csv` with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).

- Series with data: **342** ({'perp': 342}), distinct underlyings: 342
- Total 1h rows: **1,294,967**
- Types: {'stocks': 324, 'indices': 6, 'commodities': 2, 'forex': 3, 'metals': 6, 'stocks?': 1}
- Earliest first candle: 2024-06-29T08:00:00Z; latest last candle: 2026-11-27T23:00:00Z (all series end 2026-11-27T23:00:00Z unless noted)

## Method
- Discovery: `GET /api/v2/mix/market/tickers?productType=USDT-FUTURES`
  (902 contracts) on 2026-11-28. Spot (`/api/v2/spot/market/tickers`,
  3,654 tickers) has no tokenized stocks - only `PAXGUSDT` / `XAUTUSDT`.
- Perps are `<BASE>USDT`, plus a `<BASE>STOCKUSDT` family that exists
  precisely to disambiguate stock perps from same-ticker crypto tokens
  (e.g. `DIASTOCKUSDT` = Dow Jones DIA ETF at $507.48 vs `DIAUSDT` = DIA
  oracle token at $0.1171; `ACNSTOCKUSDT` = Accenture, `CSTOCKUSDT` =
  Citigroup, `TSTOCKUSDT` = AT&T, `DASHSTOCKUSDT` = DoorDash).
- Candles: `GET /api/v2/mix/market/history-candles?symbol=…&granularity=1H
  &endTime=<ms>&limit=200`, backward paging with cursor = first open ts
  of the previous page (history-candles selects bars by CLOSE time <=
  endTime). Bars labelled by OPEN time; `t` is epoch seconds (UTC);
  `v` = base-currency volume.
- The regular `/api/v2/mix/market/candles` endpoint MUST NOT be used for
  backfill: for endTime before ~2026-11-10 it silently returns only data
  from 2026-10-28T06:00 onward, dropping the Sep 29-Oct 28 segment
  (verified on AAPL/TSLA/NVDA/SPY: Nov 9 page pinned at Oct 28, Nov 10 page
  reaches Sep 29; history-candles pages cleanly past it, 0 close mismatches
  vs regular in overlap). All files here were downloaded with
  history-candles only.
- History reach: Bitget stock perps go back to Feb-Jun 2026 for the early
  names (e.g. AVGO first 2026-02-11, AAL 2026-06-29); most names start
  Sep-Oct 2026. No retention cap was hit (oldest first candle found is
  2026-02-11).

## Checked and NOT found / excluded
- No tokenized-stock SPOT on Bitget (only PAXG/XAUT spot).
- `SPXUSDT` ($0.2709) is the SPX6900 memecoin - excluded; the S&P 500 index
  perp is `SP500USDT` ($7,305.10) - included. `DIAUSDT` ($0.1171) is the DIA
  crypto token - excluded; use `DIASTOCKUSDT`.
- `USDCUSDT` (stablecoin), `BITO`/`IBIT` (BTC ETFs) excluded.
  `USDESTOCKUSDT` ($3.988) excluded: USDE is Ethena's synthetic dollar
  (crypto), not a stock, despite the STOCK suffix.
- `QNTSTOCKUSDT` included but flagged `stocks?`: QNT appears as a stock on
  three venues (OKX XQNT + swap, Bitget QNTSTOCK) at the same ~$34 price,
  but no independently verifiable listed company with ticker QNT was found.

## Known abrupt price-level changes (splits / redefinitions)
A systematic scan of all 979 series (max single-hour move, max gap, overall
price range) flagged 20 series. All but one are REAL underlying events,
visible identically on Gate's own data too - corporate actions (splits /
reverse splits) or genuine single-hour moves, NOT download errors. The ML
worker must handle them (a -92% hour is a split, not a crash).
- 2026-07-13/15: KORU ~20x down ($430-483 -> ~$21-23), MUU ~20x down
  ($747 -> ~$37), SOXS ~10x up ($4.3 -> ~$43). KuCoin shows Jul 13,
  Bitget/OKX/Gate show Jul 15 - venue application dates differ ~2 days.
- 2026-08-24: MSTU ~10x up ($2.74 -> ~$26).
- 2026-09-28/29: KIOXIA ~3x down ($343 -> ~$111-115).
- 2026-10-29: INTW -34% in one hour ($17.7 -> $11.8, identical on
  Gate/OKX/Bitget - a real underlying move, not a clean split ratio).
- 2026-07-27: SNXX -20% in one hour ($15.3 -> $12.3, identical on
  Gate/Bitget/KuCoin).
- 2026-11-19/20: SNDK ~8x down ($711-803 -> ~$89-92).
- 2026-11-17: ANT symbol REDEFINED (not a split): Bitget $1,259.78 ->
  $97.35 in one hour; KuCoin's earlier segment was the Aragon crypto token
  ($5-9, Nov 2023-Mar 2024) followed by a 23,114h gap. Gate's ANT starts
  2026-11-16 and OKX's XANT starts 2026-11-19, both at ~$97-100. The
  Bitget and KuCoin ANT files were TRUNCATED to rows >= 2026-11-17T10:00:00Z
  (254 rows each); the pre-redefinition segments were a different asset and
  are not the ANT stock. (Status `ok-truncated` in the summary.)

## Per-asset coverage

| base | type | kind | instrument | first candle | last candle | rows | missing_h |
|---|---|---|---|---|---|---|---|
| AAL | stocks | perp | AALUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| AAOI | stocks | perp | AAOIUSDT | 2026-04-22T05:00:00Z | 2026-11-27T23:00:00Z | 5275 | 0 |
| AAPL | stocks | perp | AAPLUSDT | 2025-08-26T10:00:00Z | 2026-11-27T23:00:00Z | 11006 | 0 |
| AAPU | stocks | perp | AAPUUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| ABBV | stocks | perp | ABBVUSDT | 2026-10-21T14:00:00Z | 2026-11-27T23:00:00Z | 898 | 0 |
| ABNB | stocks | perp | ABNBUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| ACN | stocks | perp | ACNSTOCKUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| ADBE | stocks | perp | ADBEUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| ADI | stocks | perp | ADIUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| AGPU | stocks | perp | AGPUUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| AKAM | stocks | perp | AKAMUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| ALAB | stocks | perp | ALABUSDT | 2026-06-18T13:00:00Z | 2026-11-27T23:00:00Z | 3899 | 0 |
| AMAT | stocks | perp | AMATUSDT | 2026-04-15T07:00:00Z | 2026-11-27T23:00:00Z | 5441 | 0 |
| AMD | stocks | perp | AMDUSDT | 2026-04-15T07:00:00Z | 2026-11-27T23:00:00Z | 5441 | 0 |
| AMDL | stocks | perp | AMDLUSDT | 2026-11-20T12:00:00Z | 2026-11-27T23:00:00Z | 180 | 0 |
| AMGN | stocks | perp | AMGNUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| AMKR | stocks | perp | AMKRUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| AMZN | stocks | perp | AMZNUSDT | 2025-08-26T10:00:00Z | 2026-11-27T23:00:00Z | 11006 | 0 |
| AMZU | stocks | perp | AMZUUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| ANET | stocks | perp | ANETUSDT | 2026-08-13T11:00:00Z | 2026-11-27T23:00:00Z | 2557 | 0 |
| ANT | stocks | perp | ANTUSDT | 2026-11-17T10:00:00Z | 2026-11-27T23:00:00Z | 254 | 0 |
| APD | stocks | perp | APDUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| APLD | stocks | perp | APLDUSDT | 2026-04-28T07:00:00Z | 2026-11-27T23:00:00Z | 5129 | 0 |
| APP | stocks | perp | APPUSDT | 2025-09-09T09:00:00Z | 2026-11-27T23:00:00Z | 10671 | 0 |
| ARM | stocks | perp | ARMUSDT | 2025-09-08T09:00:00Z | 2026-11-27T23:00:00Z | 10695 | 0 |
| ARTY | stocks | perp | ARTYUSDT | 2026-11-18T15:00:00Z | 2026-11-27T23:00:00Z | 225 | 0 |
| ASML | stocks | perp | ASMLUSDT | 2025-09-08T09:00:00Z | 2026-11-27T23:00:00Z | 10695 | 0 |
| ASTS | stocks | perp | ASTSUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| ASX | stocks | perp | ASXUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| AVGO | stocks | perp | AVGOUSDT | 2026-02-11T13:00:00Z | 2026-11-27T23:00:00Z | 6947 | 0 |
| AXTI | stocks | perp | AXTIUSDT | 2026-05-11T07:00:00Z | 2026-11-27T23:00:00Z | 4817 | 0 |
| B200 | indices | perp | B200USDT | 2026-09-08T04:00:00Z | 2026-11-27T23:00:00Z | 1940 | 0 |
| BA | stocks | perp | BAUSDT | 2026-04-09T08:00:00Z | 2026-11-27T23:00:00Z | 5584 | 0 |
| BABA | stocks | perp | BABAUSDT | 2025-09-08T09:00:00Z | 2026-11-27T23:00:00Z | 10695 | 0 |
| BAC | stocks | perp | BACUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| BB | stocks | perp | BBSTOCKUSDT | 2026-06-04T07:00:00Z | 2026-11-27T23:00:00Z | 4241 | 0 |
| BE | stocks | perp | BEUSDT | 2026-04-22T05:00:00Z | 2026-11-27T23:00:00Z | 5275 | 0 |
| BHP | stocks | perp | BHPUSDT | 2026-09-09T11:00:00Z | 2026-11-27T23:00:00Z | 1909 | 0 |
| BIDU | stocks | perp | BIDUUSDT | 2026-11-27T15:00:00Z | 2026-11-27T23:00:00Z | 9 | 0 |
| BKNG | stocks | perp | BKNGUSDT | 2026-08-04T10:00:00Z | 2026-11-27T23:00:00Z | 2774 | 0 |
| BLSH | stocks | perp | BLSHUSDT | 2026-09-21T13:00:00Z | 2026-11-27T23:00:00Z | 1619 | 0 |
| BMNR | stocks | perp | BMNRUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| BOT | stocks | perp | BOTUSDT | 2026-07-13T11:00:00Z | 2026-11-27T23:00:00Z | 3301 | 0 |
| BOTZ | stocks | perp | BOTZUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| BRKB | stocks | perp | BRKBUSDT | 2026-05-26T10:00:00Z | 2026-11-27T23:00:00Z | 4454 | 0 |
| BSP | stocks | perp | BSPUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| BUD | stocks | perp | BUDUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| BWET | stocks | perp | BWETUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| BX | stocks | perp | BXUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| BYD | stocks | perp | BYDUSDT | 2026-09-08T03:00:00Z | 2026-11-27T23:00:00Z | 1941 | 0 |
| BZ | commodities | perp | BZUSDT | 2026-04-01T10:00:00Z | 2026-11-27T23:00:00Z | 5774 | 0 |
| C | stocks | perp | CSTOCKUSDT | 2026-10-19T14:00:00Z | 2026-11-27T23:00:00Z | 946 | 0 |
| CAT | stocks | perp | CATUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| CBRS | stocks | perp | CBRSUSDT | 2026-05-12T06:00:00Z | 2026-11-27T23:00:00Z | 4794 | 0 |
| CCJ | stocks | perp | CCJUSDT | 2026-11-18T15:00:00Z | 2026-11-27T23:00:00Z | 225 | 0 |
| CCL | stocks | perp | CCLUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| CEG | stocks | perp | CEGUSDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| CGNX | stocks | perp | CGNXUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| CIEN | stocks | perp | CIENUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| CL | commodities | perp | CLUSDT | 2026-03-16T07:00:00Z | 2026-11-27T23:00:00Z | 6161 | 0 |
| CLS | stocks | perp | CLSUSDT | 2026-10-28T14:00:00Z | 2026-11-27T23:00:00Z | 730 | 0 |
| CLSK | stocks | perp | CLSKUSDT | 2026-09-17T09:00:00Z | 2026-11-27T23:00:00Z | 1719 | 0 |
| CMCSA | stocks | perp | CMCSAUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| COHR | stocks | perp | COHRUSDT | 2026-04-22T05:00:00Z | 2026-11-27T23:00:00Z | 5275 | 0 |
| COIN | stocks | perp | COINUSDT | 2025-08-27T08:00:00Z | 2026-11-27T23:00:00Z | 10984 | 0 |
| CONL | stocks | perp | CONLUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| COP | stocks | perp | COPUSDT | 2026-03-12T06:00:00Z | 2026-11-27T23:00:00Z | 6258 | 0 |
| CORZ | stocks | perp | CORZUSDT | 2026-09-21T13:00:00Z | 2026-11-27T23:00:00Z | 1619 | 0 |
| COST | stocks | perp | COSTUSDT | 2026-03-02T09:00:00Z | 2026-11-27T23:00:00Z | 6495 | 0 |
| CPNG | stocks | perp | CPNGUSDT | 2026-07-16T14:00:00Z | 2026-11-27T23:00:00Z | 3226 | 0 |
| CRCL | stocks | perp | CRCLUSDT | 2025-08-19T04:00:00Z | 2026-11-27T23:00:00Z | 11180 | 0 |
| CRDO | stocks | perp | CRDOUSDT | 2026-04-28T07:00:00Z | 2026-11-27T23:00:00Z | 5129 | 0 |
| CRM | stocks | perp | CRMUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| CRML | stocks | perp | CRMLUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| CRWV | stocks | perp | CRWVUSDT | 2026-04-28T07:00:00Z | 2026-11-27T23:00:00Z | 5129 | 0 |
| CSCO | stocks | perp | CSCOUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| CSX | stocks | perp | CSXUSDT | 2026-10-23T14:00:00Z | 2026-11-27T23:00:00Z | 850 | 0 |
| CVNA | stocks | perp | CVNAUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| CVX | stocks | perp | CVXSTOCKUSDT | 2026-09-15T12:00:00Z | 2026-11-27T23:00:00Z | 1764 | 0 |
| CXMT | stocks | perp | CXMTUSDT | 2026-08-17T07:00:00Z | 2026-11-27T23:00:00Z | 2465 | 0 |
| CYPH | stocks | perp | CYPHUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| DASH | stocks | perp | DASHSTOCKUSDT | 2026-10-28T14:00:00Z | 2026-11-27T23:00:00Z | 730 | 0 |
| DDOG | stocks | perp | DDOGUSDT | 2026-08-10T12:00:00Z | 2026-11-27T23:00:00Z | 2628 | 0 |
| DELL | stocks | perp | DELLUSDT | 2026-05-29T08:00:00Z | 2026-11-27T23:00:00Z | 4384 | 0 |
| DHR | stocks | perp | DHRUSDT | 2026-10-22T14:00:00Z | 2026-11-27T23:00:00Z | 874 | 0 |
| DIA | indices | perp | DIASTOCKUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| DIS | stocks | perp | DISUSDT | 2026-11-25T14:00:00Z | 2026-11-27T23:00:00Z | 58 | 0 |
| DJT | stocks | perp | DJTUSDT | 2026-08-25T09:00:00Z | 2026-11-27T23:00:00Z | 2271 | 0 |
| DKNG | stocks | perp | DKNGUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| DRAM | stocks | perp | DRAMUSDT | 2026-05-11T07:00:00Z | 2026-11-27T23:00:00Z | 4817 | 0 |
| EBAY | stocks | perp | EBAYUSDT | 2026-10-21T14:00:00Z | 2026-11-27T23:00:00Z | 898 | 0 |
| EIDO | stocks | perp | EIDOUSDT | 2026-10-26T12:00:00Z | 2026-11-27T23:00:00Z | 780 | 0 |
| EQT | stocks | perp | EQTUSDT | 2026-10-26T12:00:00Z | 2026-11-27T23:00:00Z | 780 | 0 |
| ETN | stocks | perp | ETNUSDT | 2026-05-13T07:00:00Z | 2026-11-27T23:00:00Z | 4769 | 0 |
| EURUSD | forex | perp | EURUSDUSDT | 2026-09-09T07:00:00Z | 2026-11-27T23:00:00Z | 1913 | 0 |
| EWJ | stocks | perp | EWJUSDT | 2026-03-17T07:00:00Z | 2026-11-27T23:00:00Z | 6137 | 0 |
| EWT | stocks | perp | EWTUSDT | 2026-03-25T07:00:00Z | 2026-11-27T23:00:00Z | 5945 | 0 |
| EWY | stocks | perp | EWYUSDT | 2026-03-17T07:00:00Z | 2026-11-27T23:00:00Z | 6137 | 0 |
| EWZ | stocks | perp | EWZUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| EWZS | stocks | perp | EWZSUSDT | 2026-10-29T14:00:00Z | 2026-11-27T23:00:00Z | 706 | 0 |
| FASTRETAILING | stocks | perp | FASTRETAILINGUSDT | 2026-10-15T03:00:00Z | 2026-11-27T23:00:00Z | 1053 | 0 |
| FCX | stocks | perp | FCXUSDT | 2026-09-09T11:00:00Z | 2026-11-27T23:00:00Z | 1909 | 0 |
| FISV | stocks | perp | FISVUSDT | 2026-11-04T14:00:00Z | 2026-11-27T23:00:00Z | 562 | 0 |
| FLEX | stocks | perp | FLEXUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| FLNC | stocks | perp | FLNCUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| FOXA | stocks | perp | FOXAUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| FRHC | stocks | perp | FRHCUSDT | 2026-11-12T09:00:00Z | 2026-11-27T23:00:00Z | 375 | 0 |
| FTNT | stocks | perp | FTNTUSDT | 2026-10-29T14:00:00Z | 2026-11-27T23:00:00Z | 706 | 0 |
| GBPUSD | forex | perp | GBPUSDUSDT | 2026-09-09T07:00:00Z | 2026-11-27T23:00:00Z | 1913 | 0 |
| GDX | stocks | perp | GDXUSDT | 2026-08-17T11:00:00Z | 2026-11-27T23:00:00Z | 2461 | 0 |
| GE | stocks | perp | GEUSDT | 2025-09-09T09:00:00Z | 2026-11-27T23:00:00Z | 10671 | 0 |
| GEV | stocks | perp | GEVUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| GFS | stocks | perp | GFSUSDT | 2026-08-04T06:00:00Z | 2026-11-27T23:00:00Z | 2778 | 0 |
| GGLL | stocks | perp | GGLLUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| GILD | stocks | perp | GILDUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| GLW | stocks | perp | GLWUSDT | 2026-06-10T11:00:00Z | 2026-11-27T23:00:00Z | 4093 | 0 |
| GME | stocks | perp | GMEUSDT | 2025-09-10T10:00:00Z | 2026-11-27T23:00:00Z | 10646 | 0 |
| GNRC | stocks | perp | GNRCUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| GOOGL | stocks | perp | GOOGLUSDT | 2025-08-26T10:00:00Z | 2026-11-27T23:00:00Z | 11006 | 0 |
| GPRO | stocks | perp | GPROUSDT | 2026-09-03T14:00:00Z | 2026-11-27T23:00:00Z | 2050 | 0 |
| GS | stocks | perp | GSUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| GTLB | stocks | perp | GTLBUSDT | 2026-09-02T12:00:00Z | 2026-11-27T23:00:00Z | 2076 | 0 |
| H100 | indices | perp | H100USDT | 2026-09-08T04:00:00Z | 2026-11-27T23:00:00Z | 1940 | 0 |
| HANMI | stocks | perp | HANMIUSDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| HD | stocks | perp | HDUSDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| HLT | stocks | perp | HLTUSDT | 2026-10-21T14:00:00Z | 2026-11-27T23:00:00Z | 898 | 0 |
| HOOD | stocks | perp | HOODUSDT | 2025-08-27T08:00:00Z | 2026-11-27T23:00:00Z | 10984 | 0 |
| HPE | stocks | perp | HPEUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| HUT | stocks | perp | HUTUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| HYUNDAI | stocks | perp | HYUNDAIUSDT | 2026-06-02T06:00:00Z | 2026-11-27T23:00:00Z | 4290 | 0 |
| IBB | stocks | perp | IBBUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| IBKR | stocks | perp | IBKRUSDT | 2026-10-21T14:00:00Z | 2026-11-27T23:00:00Z | 898 | 0 |
| IBM | stocks | perp | IBMUSDT | 2026-06-01T12:00:00Z | 2026-11-27T23:00:00Z | 4308 | 0 |
| IGV | stocks | perp | IGVUSDT | 2026-11-18T15:00:00Z | 2026-11-27T23:00:00Z | 225 | 0 |
| INFQ | stocks | perp | INFQUSDT | 2026-05-13T07:00:00Z | 2026-11-27T23:00:00Z | 4769 | 0 |
| INTC | stocks | perp | INTCUSDT | 2025-09-08T09:00:00Z | 2026-11-27T23:00:00Z | 10695 | 0 |
| INTW | stocks | perp | INTWUSDT | 2026-07-13T11:00:00Z | 2026-11-27T23:00:00Z | 3301 | 0 |
| IONQ | stocks | perp | IONQUSDT | 2026-04-22T05:00:00Z | 2026-11-27T23:00:00Z | 5275 | 0 |
| IREN | stocks | perp | IRENUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| ISRG | stocks | perp | ISRGUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| ITUB | stocks | perp | ITUBUSDT | 2026-10-28T14:00:00Z | 2026-11-27T23:00:00Z | 730 | 0 |
| IWM | stocks | perp | IWMUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| JD | stocks | perp | JDUSDT | 2025-10-28T11:00:00Z | 2026-11-27T23:00:00Z | 9493 | 0 |
| JEPQ | stocks | perp | JEPQUSDT | 2026-09-21T13:00:00Z | 2026-11-27T23:00:00Z | 1619 | 0 |
| JIO | stocks | perp | JIOUSDT | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| JMKE | stocks | perp | JMKEUSDT | 2026-07-31T11:00:00Z | 2026-11-27T23:00:00Z | 2869 | 0 |
| JNJ | stocks | perp | JNJUSDT | 2026-11-20T11:00:00Z | 2026-11-27T23:00:00Z | 181 | 0 |
| JP225 | indices | perp | JP225USDT | 2026-08-24T09:00:00Z | 2026-11-27T23:00:00Z | 2295 | 0 |
| JPM | stocks | perp | JPMUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| KIOXIA | stocks | perp | KIOXIAUSDT | 2026-06-05T04:00:00Z | 2026-11-27T23:00:00Z | 4220 | 0 |
| KLAC | stocks | perp | KLACUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| KMB | stocks | perp | KMBUSDT | 2026-11-05T15:00:00Z | 2026-11-27T23:00:00Z | 537 | 0 |
| KO | stocks | perp | KOUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| KORU | stocks | perp | KORUUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| KR200 | indices | perp | KR200USDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| KSTR | stocks | perp | KSTRUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| KUAISHOU | stocks | perp | KUAISHOUUSDT | 2026-07-14T05:00:00Z | 2026-11-27T23:00:00Z | 3283 | 0 |
| KWEB | stocks | perp | KWEBUSDT | 2026-03-25T07:00:00Z | 2026-11-27T23:00:00Z | 5945 | 0 |
| LEN | stocks | perp | LENUSDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| LGELECTRONICS | stocks | perp | LGELECTRONICSUSDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| LIN | stocks | perp | LINUSDT | 2026-06-22T13:00:00Z | 2026-11-27T23:00:00Z | 3803 | 0 |
| LITE | stocks | perp | LITEUSDT | 2026-04-15T07:00:00Z | 2026-11-27T23:00:00Z | 5441 | 0 |
| LLY | stocks | perp | LLYUSDT | 2025-11-11T10:00:00Z | 2026-11-27T23:00:00Z | 9158 | 0 |
| LMT | stocks | perp | LMTUSDT | 2026-06-01T12:00:00Z | 2026-11-27T23:00:00Z | 4308 | 0 |
| LNG | stocks | perp | LNGUSDT | 2026-11-02T15:00:00Z | 2026-11-27T23:00:00Z | 609 | 0 |
| LRCX | stocks | perp | LRCXUSDT | 2026-06-18T13:00:00Z | 2026-11-27T23:00:00Z | 3899 | 0 |
| MAR | stocks | perp | MARUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| MARA | stocks | perp | MARAUSDT | 2026-08-26T09:00:00Z | 2026-11-27T23:00:00Z | 2247 | 0 |
| MCD | stocks | perp | MCDUSDT | 2025-08-26T10:00:00Z | 2026-11-27T23:00:00Z | 11006 | 0 |
| MDB | stocks | perp | MDBUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| MDT | stocks | perp | MDTUSDT | 2026-10-19T14:00:00Z | 2026-11-27T23:00:00Z | 946 | 0 |
| MEITUAN | stocks | perp | MEITUANUSDT | 2026-07-02T06:00:00Z | 2026-11-27T23:00:00Z | 3570 | 0 |
| MELI | stocks | perp | MELIUSDT | 2026-08-10T12:00:00Z | 2026-11-27T23:00:00Z | 2628 | 0 |
| META | stocks | perp | METAUSDT | 2025-08-26T10:00:00Z | 2026-11-27T23:00:00Z | 11006 | 0 |
| METU | stocks | perp | METUUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| MINIMAX | stocks | perp | MINIMAXUSDT | 2026-06-24T08:00:00Z | 2026-11-27T23:00:00Z | 3760 | 0 |
| MINIMAXHKD | stocks | perp | MINIMAXHKDUSDT | 2026-07-21T06:00:00Z | 2026-11-27T23:00:00Z | 3114 | 0 |
| MO | stocks | perp | MOUSDT | 2026-11-02T15:00:00Z | 2026-11-27T23:00:00Z | 609 | 0 |
| MOONSHOT | stocks | perp | MOONSHOTUSDT | 2026-08-07T11:00:00Z | 2026-11-27T23:00:00Z | 2701 | 0 |
| MP | stocks | perp | MPUSDT | 2026-04-28T07:00:00Z | 2026-11-27T23:00:00Z | 5129 | 0 |
| MRK | stocks | perp | MRKUSDT | 2026-08-20T08:00:00Z | 2026-11-27T23:00:00Z | 2392 | 0 |
| MRNA | stocks | perp | MRNAUSDT | 2026-08-20T08:00:00Z | 2026-11-27T23:00:00Z | 2392 | 0 |
| MRVL | stocks | perp | MRVLUSDT | 2025-09-10T08:00:00Z | 2026-11-27T23:00:00Z | 10648 | 0 |
| MS | stocks | perp | MSUSDT | 2026-11-05T15:00:00Z | 2026-11-27T23:00:00Z | 537 | 0 |
| MSCI | stocks | perp | MSCIUSDT | 2026-10-21T14:00:00Z | 2026-11-27T23:00:00Z | 898 | 0 |
| MSFT | stocks | perp | MSFTUSDT | 2025-09-22T10:00:00Z | 2026-11-27T23:00:00Z | 10358 | 0 |
| MSFU | stocks | perp | MSFUUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| MSTR | stocks | perp | MSTRUSDT | 2025-08-27T08:00:00Z | 2026-11-27T23:00:00Z | 10984 | 0 |
| MSTU | stocks | perp | MSTUUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| MU | stocks | perp | MUUSDT | 2026-02-11T13:00:00Z | 2026-11-27T23:00:00Z | 6947 | 0 |
| MUFG | stocks | perp | MUFGUSDT | 2026-07-16T14:00:00Z | 2026-11-27T23:00:00Z | 3226 | 0 |
| MUU | stocks | perp | MUUUSDT | 2026-06-18T13:00:00Z | 2026-11-27T23:00:00Z | 3899 | 0 |
| MVLL | stocks | perp | MVLLUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| NANYA | stocks | perp | NANYAUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| NAVER | stocks | perp | NAVERUSDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| NBIS | stocks | perp | NBISUSDT | 2026-04-22T05:00:00Z | 2026-11-27T23:00:00Z | 5275 | 0 |
| NEM | stocks | perp | NEMUSDT | 2026-11-18T15:00:00Z | 2026-11-27T23:00:00Z | 225 | 0 |
| NET | stocks | perp | NETUSDT | 2026-08-17T11:00:00Z | 2026-11-27T23:00:00Z | 2461 | 0 |
| NFLX | stocks | perp | NFLXUSDT | 2026-04-08T10:00:00Z | 2026-11-27T23:00:00Z | 5606 | 0 |
| NIO | stocks | perp | NIOUSDT | 2026-05-11T07:00:00Z | 2026-11-27T23:00:00Z | 4817 | 0 |
| NKE | stocks | perp | NKEUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| NOC | stocks | perp | NOCUSDT | 2026-06-01T12:00:00Z | 2026-11-27T23:00:00Z | 4308 | 0 |
| NOK | stocks | perp | NOKSTOCKUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| NOW | stocks | perp | NOWUSDT | 2026-06-01T12:00:00Z | 2026-11-27T23:00:00Z | 4308 | 0 |
| NU | stocks | perp | NUUSDT | 2026-10-28T14:00:00Z | 2026-11-27T23:00:00Z | 730 | 0 |
| NVDA | stocks | perp | NVDAUSDT | 2025-08-19T04:00:00Z | 2026-11-27T23:00:00Z | 11180 | 0 |
| NVDL | stocks | perp | NVDLUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| NVO | stocks | perp | NVOUSDT | 2026-11-25T14:00:00Z | 2026-11-27T23:00:00Z | 58 | 0 |
| OKLO | stocks | perp | OKLOUSDT | 2026-04-28T07:00:00Z | 2026-11-27T23:00:00Z | 5129 | 0 |
| OKTA | stocks | perp | OKTAUSDT | 2026-08-28T11:00:00Z | 2026-11-27T23:00:00Z | 2197 | 0 |
| ONDS | stocks | perp | ONDSUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| OPENAI | stocks | perp | OPENAIUSDT | 2026-05-26T10:00:00Z | 2026-11-27T23:00:00Z | 4454 | 0 |
| ORCL | stocks | perp | ORCLUSDT | 2025-09-09T09:00:00Z | 2026-11-27T23:00:00Z | 10671 | 0 |
| OURA | stocks | perp | OURAUSDT | 2026-09-22T12:00:00Z | 2026-11-27T23:00:00Z | 1596 | 0 |
| OUST | stocks | perp | OUSTUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| OXY | stocks | perp | OXYUSDT | 2026-03-12T06:00:00Z | 2026-11-27T23:00:00Z | 6258 | 0 |
| PANW | stocks | perp | PANWUSDT | 2026-05-26T10:00:00Z | 2026-11-27T23:00:00Z | 4454 | 0 |
| PATH | stocks | perp | PATHUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| PAXG | metals | perp | PAXGUSDT | 2024-06-29T08:00:00Z | 2026-11-27T23:00:00Z | 21160 | 0 |
| PBR | stocks | perp | PBRUSDT | 2026-10-28T14:00:00Z | 2026-11-27T23:00:00Z | 730 | 0 |
| PDD | stocks | perp | PDDUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| PENG | stocks | perp | PENGUSDT | 2026-07-22T11:00:00Z | 2026-11-27T23:00:00Z | 3085 | 0 |
| PEP | stocks | perp | PEPUSDT | 2026-08-04T10:00:00Z | 2026-11-27T23:00:00Z | 2774 | 0 |
| PFE | stocks | perp | PFEUSDT | 2026-10-29T14:00:00Z | 2026-11-27T23:00:00Z | 706 | 0 |
| PG | stocks | perp | PGUSDT | 2026-10-23T14:00:00Z | 2026-11-27T23:00:00Z | 850 | 0 |
| PLTR | stocks | perp | PLTRUSDT | 2025-09-09T09:00:00Z | 2026-11-27T23:00:00Z | 10671 | 0 |
| POLYMARKET | stocks | perp | POLYMARKETUSDT | 2026-09-23T13:00:00Z | 2026-11-27T23:00:00Z | 1571 | 0 |
| POPMART | stocks | perp | POPMARTUSDT | 2026-07-02T06:00:00Z | 2026-11-27T23:00:00Z | 3570 | 0 |
| PURR | stocks | perp | PURRUSDT | 2026-08-26T11:00:00Z | 2026-11-27T23:00:00Z | 2245 | 0 |
| PYPL | stocks | perp | PYPLUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| QCOM | stocks | perp | QCOMUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| QLD | stocks | perp | QLDUSDT | 2026-09-17T09:00:00Z | 2026-11-27T23:00:00Z | 1719 | 0 |
| QNT | stocks? | perp | QNTSTOCKUSDT | 2026-05-29T08:00:00Z | 2026-11-27T23:00:00Z | 4384 | 0 |
| QQQ | stocks | perp | QQQUSDT | 2025-10-28T11:00:00Z | 2026-11-27T23:00:00Z | 9493 | 0 |
| RAM | stocks | perp | RAMUSDT | 2026-06-25T12:00:00Z | 2026-11-27T23:00:00Z | 3732 | 0 |
| RDDT | stocks | perp | RDDTUSDT | 2025-10-28T11:00:00Z | 2026-11-27T23:00:00Z | 9493 | 0 |
| RDW | stocks | perp | RDWUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| RIO | stocks | perp | RIOUSDT | 2026-09-09T11:00:00Z | 2026-11-27T23:00:00Z | 1909 | 0 |
| RIVN | stocks | perp | RIVNUSDT | 2026-11-25T14:00:00Z | 2026-11-27T23:00:00Z | 58 | 0 |
| RKLB | stocks | perp | RKLBUSDT | 2026-04-09T08:00:00Z | 2026-11-27T23:00:00Z | 5584 | 0 |
| ROK | stocks | perp | ROKUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| RTX | stocks | perp | RTXSTOCKUSDT | 2026-06-01T12:00:00Z | 2026-11-27T23:00:00Z | 4308 | 0 |
| RUM | stocks | perp | RUMUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| SAMSUNG | stocks | perp | SAMSUNGUSDT | 2026-06-02T06:00:00Z | 2026-11-27T23:00:00Z | 4290 | 0 |
| SAMSUNGEM | stocks | perp | SAMSUNGEMUSDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| SBUX | stocks | perp | SBUXUSDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| SDGR | stocks | perp | SDGRUSDT | 2026-09-18T14:00:00Z | 2026-11-27T23:00:00Z | 1690 | 0 |
| SECZ | stocks | perp | SECZUSDT | 2026-09-21T13:00:00Z | 2026-11-27T23:00:00Z | 1619 | 0 |
| SHAZ | stocks | perp | SHAZUSDT | 2026-07-22T11:00:00Z | 2026-11-27T23:00:00Z | 3085 | 0 |
| SHEIN | stocks | perp | SHEINUSDT | 2026-08-27T10:00:00Z | 2026-11-27T23:00:00Z | 2222 | 0 |
| SHOP | stocks | perp | SHOPUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| SKDD | stocks | perp | SKDDUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| SKHY | stocks | perp | SKHYUSDT | 2026-07-02T08:00:00Z | 2026-11-27T23:00:00Z | 3568 | 0 |
| SKHYNIX | stocks | perp | SKHYNIXUSDT | 2026-06-02T06:00:00Z | 2026-11-27T23:00:00Z | 4290 | 0 |
| SKUU | stocks | perp | SKUUUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| SMCI | stocks | perp | SMCIUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| SMH | stocks | perp | SMHUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| SMIC | stocks | perp | SMICUSDT | 2026-07-02T06:00:00Z | 2026-11-27T23:00:00Z | 3570 | 0 |
| SMR | stocks | perp | SMRUSDT | 2026-06-04T07:00:00Z | 2026-11-27T23:00:00Z | 4241 | 0 |
| SNDK | stocks | perp | SNDKUSDT | 2026-04-15T07:00:00Z | 2026-11-27T23:00:00Z | 5441 | 0 |
| SNOW | stocks | perp | SNOWUSDT | 2026-05-28T09:00:00Z | 2026-11-27T23:00:00Z | 4407 | 0 |
| SNPS | stocks | perp | SNPSUSDT | 2026-10-12T14:00:00Z | 2026-11-27T23:00:00Z | 1114 | 0 |
| SNXX | stocks | perp | SNXXUSDT | 2026-07-13T11:00:00Z | 2026-11-27T23:00:00Z | 3301 | 0 |
| SOFI | stocks | perp | SOFIUSDT | 2026-07-22T11:00:00Z | 2026-11-27T23:00:00Z | 3085 | 0 |
| SOFTBANK | stocks | perp | SOFTBANKUSDT | 2026-09-07T07:00:00Z | 2026-11-27T23:00:00Z | 1961 | 0 |
| SONY | stocks | perp | SONYUSDT | 2026-06-24T10:00:00Z | 2026-11-27T23:00:00Z | 3758 | 0 |
| SOXL | stocks | perp | SOXLUSDT | 2026-04-09T08:00:00Z | 2026-11-27T23:00:00Z | 5584 | 0 |
| SOXS | stocks | perp | SOXSUSDT | 2026-04-09T08:00:00Z | 2026-11-27T23:00:00Z | 5584 | 0 |
| SOXX | stocks | perp | SOXXUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| SP500 | indices | perp | SP500USDT | 2026-05-22T06:00:00Z | 2026-11-27T23:00:00Z | 4554 | 0 |
| SPCH | stocks | perp | SPCHUSDT | 2026-08-04T10:00:00Z | 2026-11-27T23:00:00Z | 2774 | 0 |
| SPCX | stocks | perp | SPCXUSDT | 2026-06-09T08:00:00Z | 2026-11-27T23:00:00Z | 4120 | 0 |
| SPOT | stocks | perp | SPOTUSDT | 2026-10-23T14:00:00Z | 2026-11-27T23:00:00Z | 850 | 0 |
| SPY | stocks | perp | SPYUSDT | 2026-02-11T13:00:00Z | 2026-11-27T23:00:00Z | 6947 | 0 |
| SQQQ | stocks | perp | SQQQUSDT | 2026-03-31T07:00:00Z | 2026-11-27T23:00:00Z | 5801 | 0 |
| SSPC | stocks | perp | SSPCUSDT | 2026-08-04T10:00:00Z | 2026-11-27T23:00:00Z | 2774 | 0 |
| STM | stocks | perp | STMUSDT | 2026-10-26T12:00:00Z | 2026-11-27T23:00:00Z | 780 | 0 |
| STRC | stocks | perp | STRCUSDT | 2026-06-29T09:00:00Z | 2026-11-27T23:00:00Z | 3639 | 0 |
| STX | stocks | perp | STXSTOCKUSDT | 2026-04-15T07:00:00Z | 2026-11-27T23:00:00Z | 5441 | 0 |
| T | stocks | perp | TSTOCKUSDT | 2026-10-22T14:00:00Z | 2026-11-27T23:00:00Z | 874 | 0 |
| TAIYOYUDEN | stocks | perp | TAIYOYUDENUSDT | 2026-10-13T07:00:00Z | 2026-11-27T23:00:00Z | 1097 | 0 |
| TBT | stocks | perp | TBTUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| TEAM | stocks | perp | TEAMUSDT | 2026-09-02T12:00:00Z | 2026-11-27T23:00:00Z | 2076 | 0 |
| TEM | stocks | perp | TEMUSDT | 2026-08-20T08:00:00Z | 2026-11-27T23:00:00Z | 2392 | 0 |
| TENCENT | stocks | perp | TENCENTUSDT | 2026-07-02T06:00:00Z | 2026-11-27T23:00:00Z | 3570 | 0 |
| TENCENTHKD | stocks | perp | TENCENTHKDUSDT | 2026-07-22T06:00:00Z | 2026-11-27T23:00:00Z | 3090 | 0 |
| TER | stocks | perp | TERUSDT | 2026-06-18T13:00:00Z | 2026-11-27T23:00:00Z | 3899 | 0 |
| TLT | stocks | perp | TLTUSDT | 2026-09-21T13:00:00Z | 2026-11-27T23:00:00Z | 1619 | 0 |
| TM | stocks | perp | TMUSDT | 2026-07-16T14:00:00Z | 2026-11-27T23:00:00Z | 3226 | 0 |
| TMF | stocks | perp | TMFUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| TSEM | stocks | perp | TSEMUSDT | 2026-06-10T11:00:00Z | 2026-11-27T23:00:00Z | 4093 | 0 |
| TSLA | stocks | perp | TSLAUSDT | 2025-08-19T04:00:00Z | 2026-11-27T23:00:00Z | 11180 | 0 |
| TSLL | stocks | perp | TSLLUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| TSM | stocks | perp | TSMUSDT | 2026-03-02T09:00:00Z | 2026-11-27T23:00:00Z | 6495 | 0 |
| TTWO | stocks | perp | TTWOUSDT | 2026-07-06T14:00:00Z | 2026-11-27T23:00:00Z | 3466 | 0 |
| TWASX | stocks | perp | TWASXUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| TWDELTA | stocks | perp | TWDELTAUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| TWLO | stocks | perp | TWLOUSDT | 2026-06-08T11:00:00Z | 2026-11-27T23:00:00Z | 4141 | 0 |
| TWST | stocks | perp | TWSTUSDT | 2026-09-30T11:00:00Z | 2026-11-27T23:00:00Z | 1405 | 0 |
| TWUMC | stocks | perp | TWUMCUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| TXN | stocks | perp | TXNUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| TZA | stocks | perp | TZAUSDT | 2026-07-20T15:00:00Z | 2026-11-27T23:00:00Z | 3129 | 0 |
| UBER | stocks | perp | UBERUSDT | 2026-08-10T12:00:00Z | 2026-11-27T23:00:00Z | 2628 | 0 |
| UNH | stocks | perp | UNHUSDT | 2025-11-11T10:00:00Z | 2026-11-27T23:00:00Z | 9158 | 0 |
| UNITREE | stocks | perp | UNITREEUSDT | 2026-08-19T06:00:00Z | 2026-11-27T23:00:00Z | 2418 | 0 |
| URNM | stocks | perp | URNMUSDT | 2026-09-23T13:00:00Z | 2026-11-27T23:00:00Z | 1571 | 0 |
| USAR | stocks | perp | USARUSDT | 2026-05-11T07:00:00Z | 2026-11-27T23:00:00Z | 4817 | 0 |
| USDBRL | forex | perp | USDBRLUSDT | 2026-09-21T14:00:00Z | 2026-11-27T23:00:00Z | 1618 | 0 |
| UVXY | stocks | perp | UVXYUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| V | stocks | perp | VUSDT | 2026-06-15T14:00:00Z | 2026-11-27T23:00:00Z | 3970 | 0 |
| VALE | stocks | perp | VALEUSDT | 2026-09-09T11:00:00Z | 2026-11-27T23:00:00Z | 1909 | 0 |
| VKTX | stocks | perp | VKTXUSDT | 2026-10-06T15:00:00Z | 2026-11-27T23:00:00Z | 1257 | 0 |
| VLO | stocks | perp | VLOUSDT | 2026-10-19T14:00:00Z | 2026-11-27T23:00:00Z | 946 | 0 |
| VOO | stocks | perp | VOOUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| VRT | stocks | perp | VRTUSDT | 2026-05-13T07:00:00Z | 2026-11-27T23:00:00Z | 4769 | 0 |
| VST | stocks | perp | VSTUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| WDC | stocks | perp | WDCUSDT | 2026-05-19T08:00:00Z | 2026-11-27T23:00:00Z | 4624 | 0 |
| WEN | stocks | perp | WENUSDT | 2026-06-29T13:00:00Z | 2026-11-27T23:00:00Z | 3635 | 0 |
| WINBOND | stocks | perp | WINBONDUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| WMT | stocks | perp | WMTUSDT | 2026-03-02T09:00:00Z | 2026-11-27T23:00:00Z | 6495 | 0 |
| XAG | metals | perp | XAGUSDT | 2026-01-07T10:00:00Z | 2026-11-27T23:00:00Z | 7790 | 0 |
| XAU | metals | perp | XAUUSDT | 2025-12-13T06:00:00Z | 2026-11-27T23:00:00Z | 8394 | 0 |
| XAUT | metals | perp | XAUTUSDT | 2025-04-03T12:00:00Z | 2026-11-27T23:00:00Z | 14484 | 0 |
| XBI | stocks | perp | XBIUSDT | 2026-07-13T11:00:00Z | 2026-11-27T23:00:00Z | 3301 | 0 |
| XIAOMI | stocks | perp | XIAOMIUSDT | 2026-07-02T06:00:00Z | 2026-11-27T23:00:00Z | 3570 | 0 |
| XIAOMIHKD | stocks | perp | XIAOMIHKDUSDT | 2026-07-22T06:00:00Z | 2026-11-27T23:00:00Z | 3090 | 0 |
| XLE | stocks | perp | XLEUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| XLF | stocks | perp | XLFUSDT | 2026-11-27T15:00:00Z | 2026-11-27T23:00:00Z | 9 | 0 |
| XLK | stocks | perp | XLKUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| XLU | stocks | perp | XLUUSDT | 2026-06-16T13:00:00Z | 2026-11-27T23:00:00Z | 3947 | 0 |
| XLV | stocks | perp | XLVUSDT | 2026-07-28T14:00:00Z | 2026-11-27T23:00:00Z | 2938 | 0 |
| XOM | stocks | perp | XOMUSDT | 2026-03-12T06:00:00Z | 2026-11-27T23:00:00Z | 6258 | 0 |
| XP | stocks | perp | XPUSDT | 2026-10-06T15:00:00Z | 2026-11-27T23:00:00Z | 1257 | 0 |
| XPD | metals | perp | XPDUSDT | 2026-01-30T11:00:00Z | 2026-11-27T23:00:00Z | 7237 | 0 |
| XPT | metals | perp | XPTUSDT | 2026-01-30T11:00:00Z | 2026-11-27T23:00:00Z | 7237 | 0 |
| YAGEO | stocks | perp | YAGEOUSDT | 2026-10-19T03:00:00Z | 2026-11-27T23:00:00Z | 957 | 0 |
| ZCSH | stocks | perp | ZCSHUSDT | 2026-10-12T14:00:00Z | 2026-11-27T23:00:00Z | 1114 | 0 |
| ZHIPU | stocks | perp | ZHIPUUSDT | 2026-06-24T08:00:00Z | 2026-11-27T23:00:00Z | 3760 | 0 |
| ZHIPUHKD | stocks | perp | ZHIPUHKDUSDT | 2026-07-22T06:00:00Z | 2026-11-27T23:00:00Z | 3090 | 0 |
| ZHONGJI | stocks | perp | ZHONGJIUSDT | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2535 | 0 |
| ZM | stocks | perp | ZMUSDT | 2026-08-03T12:00:00Z | 2026-11-27T23:00:00Z | 2796 | 0 |
| ZS | stocks | perp | ZSUSDT | 2026-09-02T12:00:00Z | 2026-11-27T23:00:00Z | 2076 | 0 |

