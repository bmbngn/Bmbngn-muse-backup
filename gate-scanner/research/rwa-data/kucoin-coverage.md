# KUCOIN RWA coverage

Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). Cutoff: candles with `t < 2026-11-28T00:00:00Z`. One file per series: `rwa-data/kucoin/<BASE>_<spot|perp>/candles_1h.csv` with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).

- Series with data: **189** ({'perp': 189}), distinct underlyings: 189
- Total 1h rows: **682,008**
- Types: {'stocks': 182, 'commodities': 2, 'metals': 5}
- Earliest first candle: 2024-08-05T01:00:00Z; latest last candle: 2026-11-27T23:00:00Z (all series end 2026-11-27T23:00:00Z unless noted)

## Method
- Discovery: `GET /api/v1/symbols` (spot, 973 symbols) and
  `GET /api/v1/contracts/active` (futures, 730 contracts) on 2026-11-28.
- Spot has no tokenized stocks - only `PAXG-USDT` / `XAUT-USDT`
  (other Gate-set matches on spot, e.g. `CAT-USDT`, `ADI-USDT`, `RIO-USDT`,
  are crypto tokens, not stocks - excluded).
- Futures perps are `<BASE>USDTM` (USDT-margined).
- Candles: `GET /api/v1/kline/query?symbol=…&granularity=60&from=<ms>&to=<ms>`,
  forward paging in 190h windows. The endpoint caps at 200 rows/call,
  earliest-first within the window; `from`/`to` are MILLISECONDS.
  Bars labelled by OPEN time; `t` is epoch seconds (UTC); `v` =
  base-currency volume.
- History reach: KuCoin stock perps go back to Mar-May 2026 for early names
  (e.g. AMZN first 2026-03-19, AAPL 2026-04-06). No retention cap was hit.
- Gaps: KuCoin series show scattered missing hours (see `missing_h` column,
  typically 10-150h over the full history), unlike OKX/Bitget (0 almost
  everywhere). These look like brief trading halts/outages, not download
  errors - every window was fetched and the missing hours are interior gaps.
  The ML worker should treat KuCoin gaps as missing data, not zeros.

## Checked and NOT found / excluded
- No tokenized-stock SPOT on KuCoin (only PAXG/XAUT spot).
- `SPXUSDTM` ($0.2713) is the SPX6900 memecoin - excluded. No `SP500` /
  `US100` / `JP225` index perps on KuCoin futures.
- `USDCUSDTM` (stablecoin), `BITO`/`IBIT` (BTC ETFs), `USDEXUSDTM`
  (stablecoin) excluded.
- The KuCoin futures API intermittently returns code 400302
  ("Your IP is from restricted area") - observed once during probing.
  The downloader retries such calls (up to 3 attempts with backoff); no
  series was lost to it (0 failures in the final run).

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
| AAOI | stocks | perp | AAOIUSDTM | 2026-05-18T09:00:00Z | 2026-11-27T23:00:00Z | 4646 | 1 |
| AAPL | stocks | perp | AAPLUSDTM | 2026-04-06T14:00:00Z | 2026-11-27T23:00:00Z | 5580 | 70 |
| ADBE | stocks | perp | ADBEUSDTM | 2026-06-11T09:00:00Z | 2026-11-27T23:00:00Z | 4066 | 5 |
| AGPU | stocks | perp | AGPUUSDTM | 2026-09-23T09:00:00Z | 2026-11-27T23:00:00Z | 1575 | 0 |
| ALAB | stocks | perp | ALABUSDTM | 2026-06-16T10:00:00Z | 2026-11-27T23:00:00Z | 3950 | 0 |
| AMAT | stocks | perp | AMATUSDTM | 2026-06-08T10:00:00Z | 2026-11-27T23:00:00Z | 4142 | 0 |
| AMD | stocks | perp | AMDUSDTM | 2026-04-23T09:00:00Z | 2026-11-27T23:00:00Z | 5224 | 23 |
| AMZN | stocks | perp | AMZNUSDTM | 2026-03-19T09:00:00Z | 2026-11-27T23:00:00Z | 6026 | 61 |
| ANT | stocks | perp | ANTUSDTM | 2026-11-17T10:00:00Z | 2026-11-27T23:00:00Z | 254 | 0 |
| APLD | stocks | perp | APLDUSDTM | 2026-05-22T09:00:00Z | 2026-11-27T23:00:00Z | 4523 | 28 |
| APP | stocks | perp | APPUSDTM | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1119 | 0 |
| ARM | stocks | perp | ARMUSDTM | 2026-05-05T09:00:00Z | 2026-11-27T23:00:00Z | 4890 | 69 |
| ASML | stocks | perp | ASMLUSDTM | 2026-05-20T09:00:00Z | 2026-11-27T23:00:00Z | 4576 | 23 |
| ASTS | stocks | perp | ASTSUSDTM | 2026-05-22T09:00:00Z | 2026-11-27T23:00:00Z | 4548 | 3 |
| AVGO | stocks | perp | AVGOUSDTM | 2026-04-20T14:00:00Z | 2026-11-27T23:00:00Z | 5247 | 67 |
| AXTI | stocks | perp | AXTIUSDTM | 2026-06-08T10:00:00Z | 2026-11-27T23:00:00Z | 4134 | 8 |
| BABA | stocks | perp | BABAUSDTM | 2026-04-20T14:00:00Z | 2026-11-27T23:00:00Z | 5294 | 20 |
| BE | stocks | perp | BEUSDTM | 2026-05-22T09:00:00Z | 2026-11-27T23:00:00Z | 4543 | 8 |
| BMNR | stocks | perp | BMNRUSDTM | 2026-04-28T11:00:00Z | 2026-11-27T23:00:00Z | 5104 | 21 |
| BOT | stocks | perp | BOTUSDTM | 2026-07-10T09:00:00Z | 2026-11-27T23:00:00Z | 3367 | 8 |
| BRKB | stocks | perp | BRKBUSDTM | 2026-05-18T14:00:00Z | 2026-11-27T23:00:00Z | 4507 | 135 |
| BSP | stocks | perp | BSPUSDTM | 2026-07-06T09:00:00Z | 2026-11-27T23:00:00Z | 3420 | 51 |
| BWET | stocks | perp | BWETUSDTM | 2026-10-05T09:00:00Z | 2026-11-27T23:00:00Z | 1286 | 1 |
| BX | stocks | perp | BXUSDTM | 2026-06-08T10:00:00Z | 2026-11-27T23:00:00Z | 4135 | 7 |
| BYD | stocks | perp | BYDUSDTM | 2026-09-09T03:00:00Z | 2026-11-27T23:00:00Z | 1899 | 18 |
| BZ | commodities | perp | BZUSDTM | 2026-03-31T10:00:00Z | 2026-11-27T23:00:00Z | 5796 | 2 |
| CBRS | stocks | perp | CBRSUSDTM | 2026-05-15T07:00:00Z | 2026-11-27T23:00:00Z | 4658 | 63 |
| CIEN | stocks | perp | CIENUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3745 | 14 |
| CL | commodities | perp | CLUSDTM | 2026-03-27T10:00:00Z | 2026-11-27T23:00:00Z | 5894 | 0 |
| COHR | stocks | perp | COHRUSDTM | 2026-05-13T10:00:00Z | 2026-11-27T23:00:00Z | 4756 | 10 |
| COIN | stocks | perp | COINUSDTM | 2026-03-18T09:00:00Z | 2026-11-27T23:00:00Z | 5928 | 183 |
| COST | stocks | perp | COSTUSDTM | 2026-04-28T11:00:00Z | 2026-11-27T23:00:00Z | 5102 | 23 |
| CRCL | stocks | perp | CRCLUSDTM | 2026-03-18T09:00:00Z | 2026-11-27T23:00:00Z | 6089 | 22 |
| CRDO | stocks | perp | CRDOUSDTM | 2026-06-08T10:00:00Z | 2026-11-27T23:00:00Z | 4134 | 8 |
| CRM | stocks | perp | CRMUSDTM | 2026-06-03T10:00:00Z | 2026-11-27T23:00:00Z | 4239 | 23 |
| CRWV | stocks | perp | CRWVUSDTM | 2026-04-23T09:00:00Z | 2026-11-27T23:00:00Z | 5243 | 4 |
| CSCO | stocks | perp | CSCOUSDTM | 2026-05-15T14:00:00Z | 2026-11-27T23:00:00Z | 4712 | 2 |
| CSOPSAMSUNG2L | stocks | perp | CSOPSAMSUNG2LUSDTM | 2026-09-24T10:00:00Z | 2026-11-27T23:00:00Z | 1549 | 1 |
| CSOPSKHYNIX2L | stocks | perp | CSOPSKHYNIX2LUSDTM | 2026-09-24T10:00:00Z | 2026-11-27T23:00:00Z | 1550 | 0 |
| CYPH | stocks | perp | CYPHUSDTM | 2026-09-23T09:00:00Z | 2026-11-27T23:00:00Z | 1575 | 0 |
| DELL | stocks | perp | DELLUSDTM | 2026-05-29T09:00:00Z | 2026-11-27T22:00:00Z | 4369 | 13 |
| DIS | stocks | perp | DISUSDTM | 2026-05-15T14:00:00Z | 2026-11-27T23:00:00Z | 4703 | 11 |
| DJT | stocks | perp | DJTUSDTM | 2026-11-13T09:00:00Z | 2026-11-27T23:00:00Z | 351 | 0 |
| DKNG | stocks | perp | DKNGUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4077 | 18 |
| DRAM | stocks | perp | DRAMUSDTM | 2026-05-11T09:00:00Z | 2026-11-27T23:00:00Z | 4806 | 9 |
| EBAY | stocks | perp | EBAYUSDTM | 2026-11-13T09:00:00Z | 2026-11-27T23:00:00Z | 351 | 0 |
| EWJ | stocks | perp | EWJUSDTM | 2026-03-20T09:00:00Z | 2026-11-27T23:00:00Z | 5972 | 91 |
| EWY | stocks | perp | EWYUSDTM | 2026-03-20T09:00:00Z | 2026-11-27T23:00:00Z | 6037 | 26 |
| EWZ | stocks | perp | EWZUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4082 | 13 |
| EWZS | stocks | perp | EWZSUSDTM | 2026-11-25T09:00:00Z | 2026-11-27T23:00:00Z | 63 | 0 |
| FLEX | stocks | perp | FLEXUSDTM | 2026-11-13T09:00:00Z | 2026-11-27T23:00:00Z | 351 | 0 |
| FLNC | stocks | perp | FLNCUSDTM | 2026-05-18T14:00:00Z | 2026-11-27T23:00:00Z | 4425 | 217 |
| GDX | stocks | perp | GDXUSDTM | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 687 | 0 |
| GEV | stocks | perp | GEVUSDTM | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 759 | 0 |
| GIGADEV | stocks | perp | GIGADEVUSDTM | 2026-08-04T09:00:00Z | 2026-11-27T23:00:00Z | 2757 | 18 |
| GLW | stocks | perp | GLWUSDTM | 2026-05-18T09:00:00Z | 2026-11-27T23:00:00Z | 4633 | 14 |
| GME | stocks | perp | GMEUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4091 | 4 |
| GOOGL | stocks | perp | GOOGLUSDTM | 2026-03-26T14:00:00Z | 2026-11-27T23:00:00Z | 5864 | 50 |
| GPRO | stocks | perp | GPROUSDTM | 2026-09-07T09:00:00Z | 2026-11-27T23:00:00Z | 1930 | 29 |
| GS | stocks | perp | GSUSDTM | 2026-10-21T09:00:00Z | 2026-11-27T23:00:00Z | 898 | 5 |
| HANMI | stocks | perp | HANMIUSDTM | 2026-08-19T09:00:00Z | 2026-11-27T23:00:00Z | 2398 | 17 |
| HD | stocks | perp | HDUSDTM | 2026-05-15T14:00:00Z | 2026-11-27T23:00:00Z | 4604 | 110 |
| HIMS | stocks | perp | HIMSUSDTM | 2026-05-11T09:00:00Z | 2026-11-27T23:00:00Z | 4787 | 28 |
| HOOD | stocks | perp | HOODUSDTM | 2026-03-18T09:00:00Z | 2026-11-27T23:00:00Z | 6090 | 21 |
| HPE | stocks | perp | HPEUSDTM | 2026-06-03T10:00:00Z | 2026-11-27T23:00:00Z | 4257 | 5 |
| HYUNDAI | stocks | perp | HYUNDAIUSDTM | 2026-06-04T03:00:00Z | 2026-11-27T23:00:00Z | 4237 | 8 |
| IBM | stocks | perp | IBMUSDTM | 2026-05-28T03:00:00Z | 2026-11-27T23:00:00Z | 4394 | 19 |
| INFQ | stocks | perp | INFQUSDTM | 2026-05-28T03:00:00Z | 2026-11-27T23:00:00Z | 4340 | 73 |
| INTC | stocks | perp | INTCUSDTM | 2026-03-19T09:00:00Z | 2026-11-27T23:00:00Z | 6014 | 73 |
| INTW | stocks | perp | INTWUSDTM | 2026-07-31T09:00:00Z | 2026-11-27T23:00:00Z | 2863 | 8 |
| IONQ | stocks | perp | IONQUSDTM | 2026-09-07T09:00:00Z | 2026-11-27T23:00:00Z | 1949 | 10 |
| IREN | stocks | perp | IRENUSDTM | 2026-06-03T10:00:00Z | 2026-11-27T23:00:00Z | 4254 | 8 |
| IWM | stocks | perp | IWMUSDTM | 2026-06-08T10:00:00Z | 2026-11-27T23:00:00Z | 4136 | 6 |
| JPM | stocks | perp | JPMUSDTM | 2026-05-18T14:00:00Z | 2026-11-27T23:00:00Z | 4592 | 50 |
| KIOXIA | stocks | perp | KIOXIAUSDTM | 2026-07-06T09:00:00Z | 2026-11-27T23:00:00Z | 3439 | 32 |
| KLAC | stocks | perp | KLACUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3756 | 3 |
| KO | stocks | perp | KOUSDTM | 2026-08-19T09:00:00Z | 2026-11-27T23:00:00Z | 2340 | 75 |
| KORU | stocks | perp | KORUUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3687 | 72 |
| KSTR | stocks | perp | KSTRUSDTM | 2026-07-10T09:00:00Z | 2026-11-27T23:00:00Z | 3360 | 15 |
| KUAISHOU | stocks | perp | KUAISHOUUSDTM | 2026-09-01T03:00:00Z | 2026-11-27T23:00:00Z | 2098 | 11 |
| LITE | stocks | perp | LITEUSDTM | 2026-05-08T09:00:00Z | 2026-11-27T23:00:00Z | 4789 | 98 |
| LLY | stocks | perp | LLYUSDTM | 2026-04-28T11:00:00Z | 2026-11-27T23:00:00Z | 5077 | 48 |
| LRCX | stocks | perp | LRCXUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3703 | 56 |
| LUNR | stocks | perp | LUNRUSDTM | 2026-06-01T09:00:00Z | 2026-11-27T23:00:00Z | 4310 | 1 |
| MARA | stocks | perp | MARAUSDTM | 2026-09-07T09:00:00Z | 2026-11-27T23:00:00Z | 1959 | 0 |
| MCD | stocks | perp | MCDUSDTM | 2026-05-18T09:00:00Z | 2026-11-27T23:00:00Z | 4632 | 15 |
| MEITUAN | stocks | perp | MEITUANUSDTM | 2026-09-07T09:00:00Z | 2026-11-27T23:00:00Z | 1954 | 5 |
| META | stocks | perp | METAUSDTM | 2026-03-26T14:00:00Z | 2026-11-27T23:00:00Z | 5864 | 50 |
| MINIMAX | stocks | perp | MINIMAXUSDTM | 2026-07-22T03:00:00Z | 2026-11-27T23:00:00Z | 3077 | 16 |
| MOONSHOT | stocks | perp | MOONSHOTUSDTM | 2026-09-23T03:00:00Z | 2026-11-27T23:00:00Z | 1581 | 0 |
| MP | stocks | perp | MPUSDTM | 2026-05-28T09:00:00Z | 2026-11-27T23:00:00Z | 4397 | 10 |
| MRNA | stocks | perp | MRNAUSDTM | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1119 | 0 |
| MRVL | stocks | perp | MRVLUSDTM | 2026-05-12T11:00:00Z | 2026-11-27T23:00:00Z | 4757 | 32 |
| MSFT | stocks | perp | MSFTUSDTM | 2026-04-15T09:00:00Z | 2026-11-27T23:00:00Z | 5269 | 170 |
| MSTR | stocks | perp | MSTRUSDTM | 2026-03-13T09:00:00Z | 2026-11-27T23:00:00Z | 6195 | 36 |
| MSTU | stocks | perp | MSTUUSDTM | 2026-10-21T09:00:00Z | 2026-11-27T23:00:00Z | 903 | 0 |
| MU | stocks | perp | MUUSDTM | 2026-04-07T13:00:00Z | 2026-11-27T23:00:00Z | 5593 | 34 |
| MUU | stocks | perp | MUUUSDTM | 2026-07-17T09:00:00Z | 2026-11-27T23:00:00Z | 3206 | 1 |
| MVLL | stocks | perp | MVLLUSDTM | 2026-06-30T09:00:00Z | 2026-11-27T23:00:00Z | 3614 | 1 |
| NAVER | stocks | perp | NAVERUSDTM | 2026-11-19T09:00:00Z | 2026-11-27T23:00:00Z | 207 | 0 |
| NBIS | stocks | perp | NBISUSDTM | 2026-05-19T09:00:00Z | 2026-11-27T23:00:00Z | 4584 | 39 |
| NET | stocks | perp | NETUSDTM | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 758 | 1 |
| NFLX | stocks | perp | NFLXUSDTM | 2026-04-20T14:00:00Z | 2026-11-27T23:00:00Z | 5228 | 86 |
| NKE | stocks | perp | NKEUSDTM | 2026-10-05T09:00:00Z | 2026-11-27T23:00:00Z | 1214 | 73 |
| NOK | stocks | perp | NOKUSDTM | 2026-05-28T03:00:00Z | 2026-11-27T23:00:00Z | 4347 | 66 |
| NOW | stocks | perp | NOWUSDTM | 2026-06-03T10:00:00Z | 2026-11-27T23:00:00Z | 4261 | 1 |
| NVDA | stocks | perp | NVDAUSDTM | 2026-03-26T14:00:00Z | 2026-11-27T23:00:00Z | 5874 | 40 |
| NVDL | stocks | perp | NVDLUSDTM | 2026-11-10T09:00:00Z | 2026-11-27T23:00:00Z | 423 | 0 |
| NVO | stocks | perp | NVOUSDTM | 2026-06-02T03:00:00Z | 2026-11-27T23:00:00Z | 4272 | 21 |
| OKLO | stocks | perp | OKLOUSDTM | 2026-05-20T09:00:00Z | 2026-11-27T23:00:00Z | 4495 | 104 |
| ONDS | stocks | perp | ONDSUSDTM | 2026-06-03T10:00:00Z | 2026-11-27T23:00:00Z | 4001 | 261 |
| OPENAI | stocks | perp | OPENAIUSDTM | 2026-05-28T09:00:00Z | 2026-11-27T23:00:00Z | 4143 | 264 |
| ORCL | stocks | perp | ORCLUSDTM | 2026-04-15T09:00:00Z | 2026-11-27T23:00:00Z | 5356 | 83 |
| OURA | stocks | perp | OURAUSDTM | 2026-09-23T09:00:00Z | 2026-11-27T23:00:00Z | 1551 | 24 |
| PANW | stocks | perp | PANWUSDTM | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 759 | 0 |
| PAXG | metals | perp | PAXGUSDTM | 2024-08-05T01:00:00Z | 2026-11-27T23:00:00Z | 19178 | 1101 |
| PAYP | stocks | perp | PAYPUSDTM | 2026-03-23T14:00:00Z | 2026-11-27T23:00:00Z | 5862 | 124 |
| PDD | stocks | perp | PDDUSDTM | 2026-09-07T09:00:00Z | 2026-11-27T23:00:00Z | 1958 | 1 |
| PENG | stocks | perp | PENGUSDTM | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| PFE | stocks | perp | PFEUSDTM | 2026-11-10T09:00:00Z | 2026-11-27T23:00:00Z | 423 | 0 |
| PLTR | stocks | perp | PLTRUSDTM | 2026-03-19T09:00:00Z | 2026-11-27T23:00:00Z | 5952 | 135 |
| POPMART | stocks | perp | POPMARTUSDTM | 2026-07-23T06:00:00Z | 2026-11-27T23:00:00Z | 2975 | 91 |
| PURR | stocks | perp | PURRUSDTM | 2026-11-10T09:00:00Z | 2026-11-27T23:00:00Z | 423 | 0 |
| PYPL | stocks | perp | PYPLUSDTM | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 742 | 17 |
| QCOM | stocks | perp | QCOMUSDTM | 2026-05-07T03:00:00Z | 2026-11-27T23:00:00Z | 4877 | 40 |
| QNTX | stocks | perp | QNTXUSDTM | 2026-05-29T09:00:00Z | 2026-11-27T23:00:00Z | 4373 | 10 |
| QQQ | stocks | perp | QQQUSDTM | 2026-04-06T14:00:00Z | 2026-11-27T23:00:00Z | 5610 | 40 |
| RAM | stocks | perp | RAMUSDTM | 2026-07-06T09:00:00Z | 2026-11-27T23:00:00Z | 3460 | 11 |
| RDDT | stocks | perp | RDDTUSDTM | 2026-05-20T09:00:00Z | 2026-11-27T23:00:00Z | 4545 | 54 |
| RDW | stocks | perp | RDWUSDTM | 2026-05-28T09:00:00Z | 2026-11-27T23:00:00Z | 4357 | 50 |
| RIVN | stocks | perp | RIVNUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4048 | 47 |
| RKLB | stocks | perp | RKLBUSDTM | 2026-05-12T11:00:00Z | 2026-11-27T23:00:00Z | 4729 | 60 |
| RUM | stocks | perp | RUMUSDTM | 2026-11-13T09:00:00Z | 2026-11-27T23:00:00Z | 351 | 0 |
| SAMSUNG | stocks | perp | SAMSUNGUSDTM | 2026-06-04T03:00:00Z | 2026-11-27T23:00:00Z | 4241 | 4 |
| SAMSUNGEM | stocks | perp | SAMSUNGEMUSDTM | 2026-08-19T09:00:00Z | 2026-11-27T23:00:00Z | 2375 | 40 |
| SECZ | stocks | perp | SECZUSDTM | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| SHAZ | stocks | perp | SHAZUSDTM | 2026-07-27T06:00:00Z | 2026-11-27T23:00:00Z | 2968 | 2 |
| SHOP | stocks | perp | SHOPUSDTM | 2026-11-25T09:00:00Z | 2026-11-27T23:00:00Z | 63 | 0 |
| SKDD | stocks | perp | SKDDUSDTM | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| SKHY | stocks | perp | SKHYUSDTM | 2026-07-13T09:00:00Z | 2026-11-27T23:00:00Z | 3302 | 1 |
| SKHYNIX | stocks | perp | SKHYNIXUSDTM | 2026-06-04T03:00:00Z | 2026-11-27T23:00:00Z | 4245 | 0 |
| SKUU | stocks | perp | SKUUUSDTM | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1113 | 6 |
| SMCI | stocks | perp | SMCIUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3736 | 23 |
| SMH | stocks | perp | SMHUSDTM | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| SNDK | stocks | perp | SNDKUSDTM | 2026-04-07T13:00:00Z | 2026-11-27T23:00:00Z | 5587 | 40 |
| SNOW | stocks | perp | SNOWUSDTM | 2026-11-10T09:00:00Z | 2026-11-27T23:00:00Z | 423 | 0 |
| SNXX | stocks | perp | SNXXUSDTM | 2026-07-10T09:00:00Z | 2026-11-27T23:00:00Z | 3372 | 3 |
| SOFI | stocks | perp | SOFIUSDTM | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1119 | 0 |
| SONY | stocks | perp | SONYUSDTM | 2026-06-24T09:00:00Z | 2026-11-27T23:00:00Z | 3661 | 98 |
| SOXL | stocks | perp | SOXLUSDTM | 2026-05-15T14:00:00Z | 2026-11-27T23:00:00Z | 4714 | 0 |
| SOXS | stocks | perp | SOXSUSDTM | 2026-05-19T09:00:00Z | 2026-11-27T23:00:00Z | 4464 | 159 |
| SOXX | stocks | perp | SOXXUSDTM | 2026-11-19T09:00:00Z | 2026-11-27T23:00:00Z | 207 | 0 |
| SPCX | stocks | perp | SPCXUSDTM | 2026-05-27T08:00:00Z | 2026-11-27T23:00:00Z | 4429 | 3 |
| SPY | stocks | perp | SPYUSDTM | 2026-04-06T14:00:00Z | 2026-11-27T23:00:00Z | 5632 | 18 |
| SQQQ | stocks | perp | SQQQUSDTM | 2026-05-19T09:00:00Z | 2026-11-27T23:00:00Z | 4613 | 10 |
| STRC | stocks | perp | STRCUSDTM | 2026-06-30T09:00:00Z | 2026-11-27T23:00:00Z | 3612 | 3 |
| TEM | stocks | perp | TEMUSDTM | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 686 | 1 |
| TENCENT | stocks | perp | TENCENTUSDTM | 2026-07-23T06:00:00Z | 2026-11-27T23:00:00Z | 3052 | 14 |
| TENCENTHKD | stocks | perp | TENCENTHKDUSDTM | 2026-07-27T06:00:00Z | 2026-11-27T23:00:00Z | 2906 | 64 |
| TER | stocks | perp | TERUSDTM | 2026-06-16T10:00:00Z | 2026-11-27T23:00:00Z | 3946 | 4 |
| TMF | stocks | perp | TMFUSDTM | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1118 | 1 |
| TSLA | stocks | perp | TSLAUSDTM | 2026-03-13T09:00:00Z | 2026-11-27T23:00:00Z | 6089 | 142 |
| TSLL | stocks | perp | TSLLUSDTM | 2026-11-10T09:00:00Z | 2026-11-27T23:00:00Z | 423 | 0 |
| TSM | stocks | perp | TSMUSDTM | 2026-04-06T14:00:00Z | 2026-11-27T23:00:00Z | 5583 | 67 |
| TTWO | stocks | perp | TTWOUSDTM | 2026-07-06T09:00:00Z | 2026-11-27T23:00:00Z | 3471 | 0 |
| TWST | stocks | perp | TWSTUSDTM | 2026-11-13T09:00:00Z | 2026-11-27T23:00:00Z | 351 | 0 |
| TXN | stocks | perp | TXNUSDTM | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 759 | 0 |
| TZA | stocks | perp | TZAUSDTM | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 687 | 0 |
| UBER | stocks | perp | UBERUSDTM | 2026-05-15T14:00:00Z | 2026-11-27T23:00:00Z | 4620 | 94 |
| URNM | stocks | perp | URNMUSDTM | 2026-10-21T09:00:00Z | 2026-11-27T23:00:00Z | 895 | 8 |
| USAR | stocks | perp | USARUSDTM | 2026-05-05T09:00:00Z | 2026-11-27T23:00:00Z | 4914 | 45 |
| UVXY | stocks | perp | UVXYUSDTM | 2026-06-11T09:00:00Z | 2026-11-27T23:00:00Z | 4051 | 20 |
| V | stocks | perp | VUSDTM | 2026-05-18T14:00:00Z | 2026-11-27T23:00:00Z | 4641 | 1 |
| VRT | stocks | perp | VRTUSDTM | 2026-05-22T09:00:00Z | 2026-11-27T23:00:00Z | 4536 | 15 |
| VST | stocks | perp | VSTUSDTM | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| WDC | stocks | perp | WDCUSDTM | 2026-05-12T11:00:00Z | 2026-11-27T23:00:00Z | 4675 | 114 |
| WEN | stocks | perp | WENUSDTM | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 687 | 0 |
| WMT | stocks | perp | WMTUSDTM | 2026-05-18T14:00:00Z | 2026-11-27T23:00:00Z | 4640 | 2 |
| XAG | metals | perp | XAGUSDTM | 2026-01-15T12:00:00Z | 2026-11-27T23:00:00Z | 7562 | 34 |
| XAUT | metals | perp | XAUTUSDTM | 2025-12-11T11:00:00Z | 2026-11-27T23:00:00Z | 8433 | 4 |
| XIAOMIHKD | stocks | perp | XIAOMIHKDUSDTM | 2026-07-27T06:00:00Z | 2026-11-27T23:00:00Z | 2954 | 16 |
| XLE | stocks | perp | XLEUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4071 | 24 |
| XOM | stocks | perp | XOMUSDTM | 2026-05-19T09:00:00Z | 2026-11-27T23:00:00Z | 4579 | 44 |
| XPD | metals | perp | XPDUSDTM | 2026-01-30T10:00:00Z | 2026-11-27T23:00:00Z | 6488 | 750 |
| XPT | metals | perp | XPTUSDTM | 2026-01-30T10:00:00Z | 2026-11-27T23:00:00Z | 6903 | 335 |
| ZCSH | stocks | perp | ZCSHUSDTM | 2026-11-19T09:00:00Z | 2026-11-27T23:00:00Z | 207 | 0 |
| ZHIPU | stocks | perp | ZHIPUUSDTM | 2026-07-22T03:00:00Z | 2026-11-27T23:00:00Z | 3072 | 21 |
| ZHONGJI | stocks | perp | ZHONGJIUSDTM | 2026-08-14T09:00:00Z | 2026-11-27T23:00:00Z | 2522 | 13 |
| ZM | stocks | perp | ZMUSDTM | 2026-06-10T09:00:00Z | 2026-11-27T23:00:00Z | 4095 | 0 |

