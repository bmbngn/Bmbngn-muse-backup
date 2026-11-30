# OKX RWA coverage

Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). Cutoff: candles with `t < 2026-11-28T00:00:00Z`. One file per series: `rwa-data/okx/<BASE>_<spot|perp>/candles_1h.csv` with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).

- Series with data: **446** ({'perp': 248, 'spot': 198}), distinct underlyings: 251
- Total 1h rows: **535,963**
- Types: {'stocks': 419, 'commodities': 5, 'stocks?': 8, 'indices': 7, 'metals': 7}
- Earliest first candle: 2026-09-29T06:00:00Z; latest last candle: 2026-11-27T23:00:00Z (all series end 2026-11-27T23:00:00Z unless noted)

## Method
- Discovery: `GET /api/v5/public/instruments?instType=SPOT` (1,250 instruments,
  500 bases) and `?instType=SWAP` (554 instruments) on 2026-11-28, plus
  `GET /api/v5/market/tickers` for spot and swap (price-consistency check).
- Spot xStocks are listed as `X<BASE>-USDT` (e.g. `XAAPL-USDT`); USDT pairs
  downloaded. Gold tokens `PAXG-USDT` / `XAUT-USDT` are plain spot (not X-prefixed).
  USDC pairs exist for 40 X* names; they were skipped as duplicates of the
  USDT pairs (same underlying, same venue).
- Perps are `<BASE>-USDT-SWAP` (USDT-margined).
- Candles: `GET /api/v5/market/candles?instId=…&bar=1H&after=<ms>&limit=300`,
  backward paging via the `after` cursor. (`before` alone is ignored by the
  API - verified.) Bars are labelled by OPEN time; `t` in the CSVs is the
  open time as epoch seconds (UTC). Spot `v` = base-currency volume;
  swap `v` = number of contracts.
- Price check (2026-11-28 tickers): swap last vs spot `X<base>` last agree
  within ~0.1% for every major name (e.g. AAPL 359.39 vs 359.25, TSLA 399.28
  vs 398.99, NVDA 148.73 vs 148.66), confirming spot and perp track the same
  underlyings.

## Limitation - 60-day 1h retention
OKX's public candles/history-candles endpoints only serve roughly the last
60 days (~1,440 hourly bars). Verified: `XAU-USDT-SWAP` (listed Apr 2025)
and `AAPL-USDT-SWAP` (listed Mar 2026) both start at exactly
2026-09-29T06:00:00Z with 1,434 rows, and `after=` cursors older than
~2026-09-29 return empty even for BTC (listed 2018). So "first candle" below
is the first RETRIEVABLE 1h candle, not the listing date, for any instrument
listed before 2026-09-29. Earlier 1h history is not obtainable from OKX's
public API. Daily bars would go further back but were out of scope (1h only).

## Checked and NOT found / excluded
- No other RWA spot besides the xStocks family + PAXG/XAUT: OKX spot has no
  tokenized stocks under plain tickers (no `AAPL-USDT`, `TSLA-USDT`, … spot).
- `SPX-USDT-SWAP` last $0.271 is the SPX6900 memecoin, NOT the S&P 500 index
  - excluded. `DIA` as a plain swap does not exist; the Dow ETF is only
  reachable on Bitget as `DIASTOCKUSDT`.
- `USDC-USDT-SWAP` (stablecoin pair) and `BITO`/`IBIT` (BTC ETFs, same
  exclusion as the Gate downloader) excluded. `ONDO-USDT-SWAP` is the Ondo
  platform token - excluded (not a tokenized asset).
- Single-letter swaps `A/F/S/O/W/H` and `AT/BARD/CASHCAT/SPACE/CHIP` price
  at crypto-token levels ($0.002-$0.69), not stocks - excluded. (`V`
  at $429.83 is Visa and IS included.)
- `XCH` (Chia) and `XDP` spot tokens have no swap counterpart and are crypto
  - excluded. `XFLY`/`XFWDI`/`XLYTE`/`XQNT` are included but flagged
  `stocks?` (see table): they appear ONLY inside OKX's stock family
  (X-spot + matching swap, prices agreeing) and never as plain crypto spot,
  but the underlying company could not be independently verified.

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
| AAOI | stocks | perp | AAOI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AAOI | stocks | spot | XAAOI-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AAPL | stocks | perp | AAPL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AAPL | stocks | spot | XAAPL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ABBV | stocks | perp | ABBV-USDT-SWAP | 2026-10-22T09:00:00Z | 2026-11-27T23:00:00Z | 879 | 0 |
| ABBV | stocks | spot | XABBV-USDT | 2026-11-10T08:00:00Z | 2026-11-27T23:00:00Z | 424 | 0 |
| ACN | stocks | perp | ACN-USDT-SWAP | 2026-10-02T09:00:00Z | 2026-11-27T23:00:00Z | 1359 | 0 |
| ACN | stocks | spot | XACN-USDT | 2026-10-23T07:00:00Z | 2026-11-27T23:00:00Z | 857 | 0 |
| ADBE | stocks | perp | ADBE-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ADBE | stocks | spot | XADBE-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ADI | stocks | perp | ADI-USDT-SWAP | 2026-11-02T11:00:00Z | 2026-11-27T23:00:00Z | 613 | 0 |
| ADI | stocks | spot | XADI-USDT | 2026-11-11T07:00:00Z | 2026-11-27T23:00:00Z | 401 | 0 |
| AEHR | stocks | perp | AEHR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AEHR | stocks | spot | XAEHR-USDT | 2026-10-09T10:00:00Z | 2026-11-27T23:00:00Z | 1190 | 0 |
| AGPU | stocks | perp | AGPU-USDT-SWAP | 2026-11-24T09:00:00Z | 2026-11-27T23:00:00Z | 87 | 0 |
| ALAB | stocks | perp | ALAB-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ALAB | stocks | spot | XALAB-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMAT | stocks | perp | AMAT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMAT | stocks | spot | XAMAT-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMC | stocks | perp | AMC-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMC | stocks | spot | XAMC-USDT | 2026-10-12T07:00:00Z | 2026-11-27T23:00:00Z | 1121 | 0 |
| AMD | stocks | perp | AMD-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMD | stocks | spot | XAMD-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMDL | stocks | perp | AMDL-USDT-SWAP | 2026-11-24T09:00:00Z | 2026-11-27T23:00:00Z | 87 | 0 |
| AMGN | stocks | perp | AMGN-USDT-SWAP | 2026-10-22T09:00:00Z | 2026-11-27T23:00:00Z | 879 | 0 |
| AMGN | stocks | spot | XAMGN-USDT | 2026-11-11T07:00:00Z | 2026-11-27T23:00:00Z | 401 | 0 |
| AMZN | stocks | perp | AMZN-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AMZN | stocks | spot | XAMZN-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ANT | stocks | spot | XANT-USDT | 2026-11-19T19:00:00Z | 2026-11-27T23:00:00Z | 197 | 0 |
| APLD | stocks | perp | APLD-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| APLD | stocks | spot | XAPLD-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| APP | stocks | perp | APP-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| APP | stocks | spot | XAPP-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ARM | stocks | perp | ARM-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ARM | stocks | spot | XARM-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ASML | stocks | perp | ASML-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ASML | stocks | spot | XASML-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ASTS | stocks | perp | ASTS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ASTS | stocks | spot | XASTS-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AVGO | stocks | perp | AVGO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AVGO | stocks | spot | XAVGO-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AXTI | stocks | perp | AXTI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| AXTI | stocks | spot | XAXTI-USDT | 2026-10-23T07:00:00Z | 2026-11-27T23:00:00Z | 857 | 0 |
| BAC | stocks | perp | BAC-USDT-SWAP | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| BAC | stocks | spot | XBAC-USDT | 2026-11-11T08:00:00Z | 2026-11-27T23:00:00Z | 400 | 0 |
| BB | stocks | perp | BB-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BB | stocks | spot | XBB-USDT | 2026-10-12T08:00:00Z | 2026-11-27T23:00:00Z | 1120 | 0 |
| BE | stocks | perp | BE-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BE | stocks | spot | XBE-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BIDU | stocks | perp | BIDU-USDT-SWAP | 2026-10-30T08:00:00Z | 2026-11-27T23:00:00Z | 688 | 0 |
| BIDU | stocks | spot | XBIDU-USDT | 2026-11-11T08:00:00Z | 2026-11-27T23:00:00Z | 400 | 0 |
| BMNR | stocks | perp | BMNR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BMNR | stocks | spot | XBMNR-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BOT | stocks | perp | BOT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BOT | stocks | spot | XBOT-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BRKB | stocks | perp | BRKB-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BRKB | stocks | spot | XBRKB-USDT | 2026-10-09T09:00:00Z | 2026-11-27T23:00:00Z | 1191 | 0 |
| BSP | stocks | perp | BSP-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BSP | stocks | spot | XBSP-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BWET | stocks | perp | BWET-USDT-SWAP | 2026-10-02T10:00:00Z | 2026-11-27T23:00:00Z | 1358 | 0 |
| BWET | stocks | spot | XBWET-USDT | 2026-11-18T08:00:00Z | 2026-11-27T23:00:00Z | 232 | 0 |
| BX | stocks | perp | BX-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BX | stocks | spot | XBX-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| BZ | commodities | perp | BZ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CBRS | stocks | perp | CBRS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CBRS | stocks | spot | XCBRS-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CEG | stocks | perp | CEG-USDT-SWAP | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| CEG | stocks | spot | XCEG-USDT | 2026-11-12T07:00:00Z | 2026-11-27T23:00:00Z | 377 | 0 |
| CGNX | stocks | perp | CGNX-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CGNX | stocks | spot | XCGNX-USDT | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1119 | 0 |
| CIEN | stocks | perp | CIEN-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CIEN | stocks | spot | XCIEN-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CL | commodities | perp | CL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COHR | stocks | perp | COHR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COHR | stocks | spot | XCOHR-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COIN | stocks | perp | COIN-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COIN | stocks | spot | XCOIN-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COST | stocks | perp | COST-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| COST | stocks | spot | XCOST-USDT | 2026-10-23T08:00:00Z | 2026-11-27T23:00:00Z | 856 | 0 |
| CRCL | stocks | perp | CRCL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRCL | stocks | spot | XCRCL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRDO | stocks | perp | CRDO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRDO | stocks | spot | XCRDO-USDT | 2026-10-09T10:00:00Z | 2026-11-27T23:00:00Z | 1190 | 0 |
| CRM | stocks | perp | CRM-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRM | stocks | spot | XCRM-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRML | stocks | perp | CRML-USDT-SWAP | 2026-10-20T09:00:00Z | 2026-11-27T23:00:00Z | 927 | 0 |
| CRWD | stocks | perp | CRWD-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRWD | stocks | spot | XCRWD-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRWV | stocks | perp | CRWV-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CRWV | stocks | spot | XCRWV-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CSCO | stocks | perp | CSCO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CSCO | stocks | spot | XCSCO-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CSOPSAMSUNG2L | stocks | perp | CSOPSAMSUNG2L-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CSOPSKHYNIX2L | stocks | perp | CSOPSKHYNIX2L-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CVNA | stocks | perp | CVNA-USDT-SWAP | 2026-10-20T09:00:00Z | 2026-11-27T23:00:00Z | 927 | 0 |
| CVNA | stocks | spot | XCVNA-USDT | 2026-11-12T07:00:00Z | 2026-11-27T23:00:00Z | 377 | 0 |
| CXMT | stocks | perp | CXMT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CYPH | stocks | perp | CYPH-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| CYPH | stocks | spot | XCYPH-USDT | 2026-11-18T08:00:00Z | 2026-11-27T23:00:00Z | 232 | 0 |
| DDOG | stocks | perp | DDOG-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DDOG | stocks | spot | XDDOG-USDT | 2026-10-23T08:00:00Z | 2026-11-27T23:00:00Z | 856 | 0 |
| DELL | stocks | perp | DELL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DELL | stocks | spot | XDELL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DJT | stocks | perp | DJT-USDT-SWAP | 2026-11-24T09:00:00Z | 2026-11-27T23:00:00Z | 87 | 0 |
| DKNG | stocks | perp | DKNG-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DKNG | stocks | spot | XDKNG-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DRAM | stocks | perp | DRAM-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| DRAM | stocks | spot | XDRAM-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EIDO | stocks | perp | EIDO-USDT-SWAP | 2026-11-06T09:00:00Z | 2026-11-27T23:00:00Z | 519 | 0 |
| EWJ | stocks | perp | EWJ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EWJ | stocks | spot | XEWJ-USDT | 2026-10-14T08:00:00Z | 2026-11-27T23:00:00Z | 1072 | 0 |
| EWT | stocks | perp | EWT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EWT | stocks | spot | XEWT-USDT | 2026-10-14T08:00:00Z | 2026-11-27T23:00:00Z | 1072 | 0 |
| EWY | stocks | perp | EWY-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EWY | stocks | spot | XEWY-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EWZ | stocks | perp | EWZ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| EWZ | stocks | spot | XEWZ-USDT | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| EWZS | stocks | perp | EWZS-USDT-SWAP | 2026-11-06T09:00:00Z | 2026-11-27T23:00:00Z | 519 | 0 |
| FLEX | stocks | perp | FLEX-USDT-SWAP | 2026-11-02T11:00:00Z | 2026-11-27T23:00:00Z | 613 | 0 |
| FLEX | stocks | spot | XFLEX-USDT | 2026-11-12T08:00:00Z | 2026-11-27T23:00:00Z | 376 | 0 |
| FLNC | stocks | perp | FLNC-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| FLNC | stocks | spot | XFLNC-USDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| FLY | stocks? | perp | FLY-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| FLY | stocks? | spot | XFLY-USDT | 2026-10-12T09:00:00Z | 2026-11-27T23:00:00Z | 1119 | 0 |
| FWDI | stocks? | perp | FWDI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| FWDI | stocks? | spot | XFWDI-USDT | 2026-10-12T10:00:00Z | 2026-11-27T23:00:00Z | 1118 | 0 |
| GE | stocks | perp | GE-USDT-SWAP | 2026-10-22T08:00:00Z | 2026-11-27T23:00:00Z | 880 | 0 |
| GE | stocks | spot | XGE-USDT | 2026-11-12T08:00:00Z | 2026-11-27T23:00:00Z | 376 | 0 |
| GEV | stocks | perp | GEV-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GEV | stocks | spot | XGEV-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GIGADEV | stocks | perp | GIGADEV-USDT-SWAP | 2026-10-30T07:00:00Z | 2026-11-27T23:00:00Z | 689 | 0 |
| GILD | stocks | perp | GILD-USDT-SWAP | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 687 | 0 |
| GILD | stocks | spot | XGILD-USDT | 2026-11-13T07:00:00Z | 2026-11-27T23:00:00Z | 353 | 0 |
| GLW | stocks | perp | GLW-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GLW | stocks | spot | XGLW-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GME | stocks | perp | GME-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GME | stocks | spot | XGME-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GOOGL | stocks | perp | GOOGL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GOOGL | stocks | spot | XGOOGL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GPRO | stocks | perp | GPRO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GPRO | stocks | spot | XGPRO-USDT | 2026-10-09T12:00:00Z | 2026-11-27T23:00:00Z | 1188 | 0 |
| GS | stocks | perp | GS-USDT-SWAP | 2026-10-16T09:00:00Z | 2026-11-27T23:00:00Z | 1023 | 0 |
| GS | stocks | spot | XGS-USDT | 2026-10-23T09:00:00Z | 2026-11-27T23:00:00Z | 855 | 0 |
| GTLB | stocks | perp | GTLB-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| GTLB | stocks | spot | XGTLB-USDT | 2026-10-23T09:00:00Z | 2026-11-27T23:00:00Z | 855 | 0 |
| H100 | indices | perp | H100-USDT-SWAP | 2026-10-02T09:00:00Z | 2026-11-27T23:00:00Z | 1359 | 0 |
| HANMI | stocks | perp | HANMI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HIMS | stocks | perp | HIMS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HIMS | stocks | spot | XHIMS-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HOOD | stocks | perp | HOOD-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HOOD | stocks | spot | XHOOD-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HPE | stocks | perp | HPE-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HPE | stocks | spot | XHPE-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HUT | stocks | perp | HUT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| HUT | stocks | spot | XHUT-USDT | 2026-10-23T10:00:00Z | 2026-11-27T23:00:00Z | 854 | 0 |
| HYUNDAI | stocks | perp | HYUNDAI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IBKR | stocks | perp | IBKR-USDT-SWAP | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| IBKR | stocks | spot | XIBKR-USDT | 2026-11-13T07:00:00Z | 2026-11-27T23:00:00Z | 353 | 0 |
| IBM | stocks | perp | IBM-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IBM | stocks | spot | XIBM-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| INFQ | stocks | perp | INFQ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| INFQ | stocks | spot | XINFQ-USDT | 2026-10-12T10:00:00Z | 2026-11-27T23:00:00Z | 1118 | 0 |
| INTC | stocks | perp | INTC-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| INTC | stocks | spot | XINTC-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| INTW | stocks | perp | INTW-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| INTW | stocks | spot | XINTW-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IONQ | stocks | perp | IONQ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IONQ | stocks | spot | XIONQ-USDT | 2026-10-12T08:00:00Z | 2026-11-27T23:00:00Z | 1120 | 0 |
| IREN | stocks | perp | IREN-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IREN | stocks | spot | XIREN-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ISRG | stocks | perp | ISRG-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ISRG | stocks | spot | XISRG-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IWM | stocks | perp | IWM-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| IWM | stocks | spot | XIWM-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| JD | stocks | perp | JD-USDT-SWAP | 2026-11-25T09:00:00Z | 2026-11-27T23:00:00Z | 63 | 0 |
| JNJ | stocks | perp | JNJ-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| JNJ | stocks | spot | XJNJ-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| JP225 | indices | perp | JP225-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| JPM | stocks | perp | JPM-USDT-SWAP | 2026-10-16T09:00:00Z | 2026-11-27T23:00:00Z | 1023 | 0 |
| JPM | stocks | spot | XJPM-USDT | 2026-10-23T10:00:00Z | 2026-11-27T23:00:00Z | 854 | 0 |
| KIOXIA | stocks | perp | KIOXIA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KLAC | stocks | perp | KLAC-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KLAC | stocks | spot | XKLAC-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KO | stocks | perp | KO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KO | stocks | spot | XKO-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KORU | stocks | perp | KORU-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KORU | stocks | spot | XKORU-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KR200 | indices | perp | KR200-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KSTR | stocks | perp | KSTR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| KSTR | stocks | spot | XKSTR-USDT | 2026-11-19T08:00:00Z | 2026-11-27T23:00:00Z | 208 | 0 |
| KUAISHOU | stocks | perp | KUAISHOU-USDT-SWAP | 2026-11-25T06:00:00Z | 2026-11-27T23:00:00Z | 66 | 0 |
| KWEB | stocks | perp | KWEB-USDT-SWAP | 2026-11-24T09:00:00Z | 2026-11-27T23:00:00Z | 87 | 0 |
| LGELECTRONICS | stocks | perp | LGELECTRONICS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LITE | stocks | perp | LITE-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LITE | stocks | spot | XLITE-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LLY | stocks | perp | LLY-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LLY | stocks | spot | XLLY-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LRCX | stocks | perp | LRCX-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LRCX | stocks | spot | XLRCX-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LUNR | stocks | perp | LUNR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LUNR | stocks | spot | XLUNR-USDT | 2026-10-13T07:00:00Z | 2026-11-27T23:00:00Z | 1097 | 0 |
| LYTE | stocks? | perp | LYTE-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| LYTE | stocks? | spot | XLYTE-USDT | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| MARA | stocks | perp | MARA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MARA | stocks | spot | XMARA-USDT | 2026-10-26T07:00:00Z | 2026-11-27T23:00:00Z | 785 | 0 |
| MCD | stocks | perp | MCD-USDT-SWAP | 2026-10-16T09:00:00Z | 2026-11-27T23:00:00Z | 1023 | 0 |
| MCD | stocks | spot | XMCD-USDT | 2026-10-26T07:00:00Z | 2026-11-27T23:00:00Z | 785 | 0 |
| MEITUAN | stocks | perp | MEITUAN-USDT-SWAP | 2026-11-25T06:00:00Z | 2026-11-27T23:00:00Z | 66 | 0 |
| MELI | stocks | perp | MELI-USDT-SWAP | 2026-11-02T12:00:00Z | 2026-11-27T23:00:00Z | 612 | 0 |
| META | stocks | perp | META-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| META | stocks | spot | XMETA-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MINIMAX | stocks | perp | MINIMAX-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MINIMAX | stocks | spot | XMINIMAX-USDT | 2026-11-19T07:00:00Z | 2026-11-27T23:00:00Z | 209 | 0 |
| MOONSHOT | stocks | perp | MOONSHOT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MP | stocks | perp | MP-USDT-SWAP | 2026-10-20T09:00:00Z | 2026-11-27T23:00:00Z | 927 | 0 |
| MP | stocks | spot | XMP-USDT | 2026-11-13T08:00:00Z | 2026-11-27T23:00:00Z | 352 | 0 |
| MPWR | stocks | perp | MPWR-USDT-SWAP | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| MPWR | stocks | spot | XMPWR-USDT | 2026-11-13T08:00:00Z | 2026-11-27T23:00:00Z | 352 | 0 |
| MRK | stocks | perp | MRK-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MRK | stocks | spot | XMRK-USDT | 2026-10-26T08:00:00Z | 2026-11-27T23:00:00Z | 784 | 0 |
| MRNA | stocks | perp | MRNA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MRNA | stocks | spot | XMRNA-USDT | 2026-10-26T08:00:00Z | 2026-11-27T23:00:00Z | 784 | 0 |
| MRVL | stocks | perp | MRVL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MRVL | stocks | spot | XMRVL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSFT | stocks | perp | MSFT-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSFT | stocks | spot | XMSFT-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSTR | stocks | perp | MSTR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSTR | stocks | spot | XMSTR-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSTU | stocks | perp | MSTU-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MSTU | stocks | spot | XMSTU-USDT | 2026-11-19T08:00:00Z | 2026-11-27T23:00:00Z | 208 | 0 |
| MU | stocks | perp | MU-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MU | stocks | spot | XMU-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MUU | stocks | perp | MUU-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MUU | stocks | spot | XMUU-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MVLL | stocks | perp | MVLL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| MVLL | stocks | spot | XMVLL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NAVER | stocks | perp | NAVER-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NBIS | stocks | perp | NBIS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NBIS | stocks | spot | XNBIS-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NET | stocks | perp | NET-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NET | stocks | spot | XNET-USDT | 2026-10-26T09:00:00Z | 2026-11-27T23:00:00Z | 783 | 0 |
| NFLX | stocks | perp | NFLX-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NFLX | stocks | spot | XNFLX-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NG | commodities | perp | NG-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NKE | stocks | perp | NKE-USDT-SWAP | 2026-10-02T10:00:00Z | 2026-11-27T23:00:00Z | 1358 | 0 |
| NKE | stocks | spot | XNKE-USDT | 2026-10-26T09:00:00Z | 2026-11-27T23:00:00Z | 783 | 0 |
| NOK | stocks | perp | NOK-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NOW | stocks | perp | NOW-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NOW | stocks | spot | XNOW-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NVDA | stocks | perp | NVDA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NVDA | stocks | spot | XNVDA-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NVDL | stocks | perp | NVDL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| NVDL | stocks | spot | XNVDL-USDT | 2026-11-10T07:00:00Z | 2026-11-27T23:00:00Z | 425 | 0 |
| NVO | stocks | perp | NVO-USDT-SWAP | 2026-10-22T09:00:00Z | 2026-11-27T23:00:00Z | 879 | 0 |
| NVO | stocks | spot | XNVO-USDT | 2026-11-17T07:00:00Z | 2026-11-27T23:00:00Z | 257 | 0 |
| OKLO | stocks | perp | OKLO-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OKLO | stocks | spot | XOKLO-USDT | 2026-10-26T10:00:00Z | 2026-11-27T23:00:00Z | 782 | 0 |
| OKTA | stocks | perp | OKTA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OKTA | stocks | spot | XOKTA-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ON | stocks | perp | ON-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ON | stocks | spot | XON-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ONDS | stocks | perp | ONDS-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ONDS | stocks | spot | XONDS-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OPENAI | stocks | perp | OPENAI-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ORCL | stocks | perp | ORCL-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| ORCL | stocks | spot | XORCL-USDT | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OSCR | stocks | perp | OSCR-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OSCR | stocks | spot | XOSCR-USDT | 2026-10-13T07:00:00Z | 2026-11-27T23:00:00Z | 1097 | 0 |
| OURA | stocks | perp | OURA-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OUST | stocks | perp | OUST-USDT-SWAP | 2026-09-29T06:00:00Z | 2026-11-27T23:00:00Z | 1434 | 0 |
| OUST | stocks | spot | XOUST-USDT | 2026-10-09T11:00:00Z | 2026-11-27T23:00:00Z | 1189 | 0 |
| OXY | stocks | perp | OXY-USDT-SWAP | 2026-11-04T08:00:00Z | 2026-11-27T23:00:00Z | 568 | 0 |
| PANW | stocks | perp | PANW-USDT-SWAP | 2026-10-22T09:00:00Z | 2026-11-27T23:00:00Z | 879 | 0 |
| PANW | stocks | spot | XPANW-USDT | 2026-11-17T07:00:00Z | 2026-11-27T23:00:00Z | 257 | 0 |
| PAXG | metals | spot | PAXG-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PDD | stocks | perp | PDD-USDT-SWAP | 2026-10-30T08:00:00Z | 2026-11-27T23:00:00Z | 688 | 0 |
| PDD | stocks | spot | XPDD-USDT | 2026-11-17T08:00:00Z | 2026-11-27T23:00:00Z | 256 | 0 |
| PENG | stocks | perp | PENG-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PENG | stocks | spot | XPENG-USDT | 2026-10-13T08:00:00Z | 2026-11-27T23:00:00Z | 1096 | 0 |
| PEP | stocks | perp | PEP-USDT-SWAP | 2026-11-02T12:00:00Z | 2026-11-27T23:00:00Z | 612 | 0 |
| PEP | stocks | spot | XPEP-USDT | 2026-11-17T08:00:00Z | 2026-11-27T23:00:00Z | 256 | 0 |
| PFE | stocks | perp | PFE-USDT-SWAP | 2026-10-30T09:00:00Z | 2026-11-27T23:00:00Z | 687 | 0 |
| PFE | stocks | spot | XPFE-USDT | 2026-11-18T07:00:00Z | 2026-11-27T23:00:00Z | 233 | 0 |
| PLTR | stocks | perp | PLTR-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PLTR | stocks | spot | XPLTR-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| POET | stocks | perp | POET-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| POET | stocks | spot | XPOET-USDT | 2026-10-09T12:00:00Z | 2026-11-27T23:00:00Z | 1188 | 0 |
| POPMART | stocks | perp | POPMART-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| POPMART | stocks | spot | XPOPMART-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PURR | stocks | perp | PURR-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PURR | stocks | spot | XPURR-USDT | 2026-10-13T08:00:00Z | 2026-11-27T23:00:00Z | 1096 | 0 |
| PYPL | stocks | perp | PYPL-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| PYPL | stocks | spot | XPYPL-USDT | 2026-10-26T10:00:00Z | 2026-11-27T23:00:00Z | 782 | 0 |
| QCOM | stocks | perp | QCOM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| QCOM | stocks | spot | XQCOM-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| QNT | stocks? | perp | QNT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| QNT | stocks? | spot | XQNT-USDT | 2026-10-12T07:00:00Z | 2026-11-27T23:00:00Z | 1121 | 0 |
| QQQ | stocks | perp | QQQ-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| QQQ | stocks | spot | XQQQ-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RAM | stocks | perp | RAM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RAM | stocks | spot | XRAM-USDT | 2026-10-14T10:00:00Z | 2026-11-27T23:00:00Z | 1070 | 0 |
| RDDT | stocks | perp | RDDT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RDDT | stocks | spot | XRDDT-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RDW | stocks | perp | RDW-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RDW | stocks | spot | XRDW-USDT | 2026-10-13T09:00:00Z | 2026-11-27T23:00:00Z | 1095 | 0 |
| RIOT | stocks | perp | RIOT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RIOT | stocks | spot | XRIOT-USDT | 2026-10-27T07:00:00Z | 2026-11-27T23:00:00Z | 761 | 0 |
| RIVN | stocks | perp | RIVN-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RIVN | stocks | spot | XRIVN-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RKLB | stocks | perp | RKLB-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RKLB | stocks | spot | XRKLB-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ROK | stocks | perp | ROK-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ROK | stocks | spot | XROK-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| RUM | stocks | perp | RUM-USDT-SWAP | 2026-10-20T09:00:00Z | 2026-11-27T23:00:00Z | 927 | 0 |
| SAMSUNG | stocks | perp | SAMSUNG-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SECZ | stocks | perp | SECZ-USDT-SWAP | 2026-10-02T10:00:00Z | 2026-11-27T23:00:00Z | 1358 | 0 |
| SECZ | stocks | spot | XSECZ-USDT | 2026-11-19T09:00:00Z | 2026-11-27T23:00:00Z | 207 | 0 |
| SHAZ | stocks | perp | SHAZ-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHAZ | stocks | spot | XSHAZ-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHEIN | stocks | perp | SHEIN-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHEIN | stocks | spot | XSHEIN-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHLD | stocks | perp | SHLD-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHLD | stocks | spot | XSHLD-USDT | 2026-10-15T07:00:00Z | 2026-11-27T23:00:00Z | 1049 | 0 |
| SHOP | stocks | perp | SHOP-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SHOP | stocks | spot | XSHOP-USDT | 2026-10-13T09:00:00Z | 2026-11-27T23:00:00Z | 1095 | 0 |
| SIMO | stocks | perp | SIMO-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SIMO | stocks | spot | XSIMO-USDT | 2026-10-13T10:00:00Z | 2026-11-27T23:00:00Z | 1094 | 0 |
| SKDD | stocks | perp | SKDD-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SKDD | stocks | spot | XSKDD-USDT | 2026-11-10T07:00:00Z | 2026-11-27T23:00:00Z | 425 | 0 |
| SKHY | stocks | perp | SKHY-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SKHY | stocks | spot | XSKHY-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SKHYNIX | stocks | perp | SKHYNIX-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SKUU | stocks | perp | SKUU-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SKUU | stocks | spot | XSKUU-USDT | 2026-11-10T08:00:00Z | 2026-11-27T23:00:00Z | 424 | 0 |
| SMCI | stocks | perp | SMCI-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SMCI | stocks | spot | XSMCI-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SMH | stocks | perp | SMH-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SMH | stocks | spot | XSMH-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SMR | stocks | perp | SMR-USDT-SWAP | 2026-11-04T08:00:00Z | 2026-11-27T23:00:00Z | 568 | 0 |
| SNDK | stocks | perp | SNDK-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SNDK | stocks | spot | XSNDK-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SNOW | stocks | perp | SNOW-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SNOW | stocks | spot | XSNOW-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SNXX | stocks | perp | SNXX-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SNXX | stocks | spot | XSNXX-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SOFI | stocks | perp | SOFI-USDT-SWAP | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| SOFI | stocks | spot | XSOFI-USDT | 2026-10-27T07:00:00Z | 2026-11-27T23:00:00Z | 761 | 0 |
| SOFTBANK | stocks | perp | SOFTBANK-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SONY | stocks | perp | SONY-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SONY | stocks | spot | XSONY-USDT | 2026-10-13T10:00:00Z | 2026-11-27T23:00:00Z | 1094 | 0 |
| SOXL | stocks | perp | SOXL-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SOXL | stocks | spot | XSOXL-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SOXS | stocks | perp | SOXS-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SOXS | stocks | spot | XSOXS-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SOXX | stocks | perp | SOXX-USDT-SWAP | 2026-11-18T09:00:00Z | 2026-11-27T23:00:00Z | 231 | 0 |
| SPCH | stocks | perp | SPCH-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SPCH | stocks | spot | XSPCH-USDT | 2026-10-14T10:00:00Z | 2026-11-27T23:00:00Z | 1070 | 0 |
| SPCX | stocks | perp | SPCX-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SPCX | stocks | spot | XSPCX-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SPY | stocks | perp | SPY-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SPY | stocks | spot | XSPY-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SQQQ | stocks | perp | SQQQ-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| SQQQ | stocks | spot | XSQQQ-USDT | 2026-10-15T07:00:00Z | 2026-11-27T23:00:00Z | 1049 | 0 |
| SSPC | stocks | perp | SSPC-USDT-SWAP | 2026-11-18T09:00:00Z | 2026-11-27T23:00:00Z | 231 | 0 |
| STRC | stocks | perp | STRC-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| STRC | stocks | spot | XSTRC-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TEAM | stocks | perp | TEAM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TEAM | stocks | spot | XTEAM-USDT | 2026-10-27T08:00:00Z | 2026-11-27T23:00:00Z | 760 | 0 |
| TEM | stocks | perp | TEM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TEM | stocks | spot | XTEM-USDT | 2026-10-27T08:00:00Z | 2026-11-27T23:00:00Z | 760 | 0 |
| TENCENT | stocks | perp | TENCENT-USDT-SWAP | 2026-11-25T06:00:00Z | 2026-11-27T23:00:00Z | 66 | 0 |
| TER | stocks | perp | TER-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TER | stocks | spot | XTER-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TLT | stocks | perp | TLT-USDT-SWAP | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| TLT | stocks | spot | XTLT-USDT | 2026-11-19T09:00:00Z | 2026-11-27T23:00:00Z | 207 | 0 |
| TMF | stocks | perp | TMF-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TMF | stocks | spot | XTMF-USDT | 2026-10-15T08:00:00Z | 2026-11-27T23:00:00Z | 1048 | 0 |
| TQQQ | indices | perp | TQQQ-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TQQQ | indices | spot | XTQQQ-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSEM | stocks | perp | TSEM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSEM | stocks | spot | XTSEM-USDT | 2026-10-14T07:00:00Z | 2026-11-27T23:00:00Z | 1073 | 0 |
| TSLA | stocks | perp | TSLA-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSLA | stocks | spot | XTSLA-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSLL | stocks | perp | TSLL-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSLL | stocks | spot | XTSLL-USDT | 2026-10-15T08:00:00Z | 2026-11-27T23:00:00Z | 1048 | 0 |
| TSM | stocks | perp | TSM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TSM | stocks | spot | XTSM-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TTMI | stocks | perp | TTMI-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TTMI | stocks | spot | XTTMI-USDT | 2026-10-14T07:00:00Z | 2026-11-27T23:00:00Z | 1073 | 0 |
| TTWO | stocks | perp | TTWO-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TTWO | stocks | spot | XTTWO-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TWLO | stocks | perp | TWLO-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TWLO | stocks | spot | XTWLO-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| TWST | stocks | perp | TWST-USDT-SWAP | 2026-10-20T10:00:00Z | 2026-11-27T23:00:00Z | 926 | 0 |
| TWST | stocks | spot | XTWST-USDT | 2026-11-18T07:00:00Z | 2026-11-27T23:00:00Z | 233 | 0 |
| TXN | stocks | perp | TXN-USDT-SWAP | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| TXN | stocks | spot | XTXN-USDT | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 759 | 0 |
| UMC | stocks | perp | UMC-USDT-SWAP | 2026-11-02T12:00:00Z | 2026-11-27T23:00:00Z | 612 | 0 |
| UNH | stocks | perp | UNH-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| UNH | stocks | spot | XUNH-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| UNITREE | stocks | perp | UNITREE-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| URNM | stocks | perp | URNM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| URNM | stocks | spot | XURNM-USDT | 2026-10-15T09:00:00Z | 2026-11-27T23:00:00Z | 1047 | 0 |
| US100 | indices | perp | US100-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| US500 | indices | perp | US500-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| USAR | stocks | perp | USAR-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| USAR | stocks | spot | XUSAR-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| USO | commodities | perp | USO-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| USO | commodities | spot | XUSO-USDT | 2026-10-15T09:00:00Z | 2026-11-27T23:00:00Z | 1047 | 0 |
| UVXY | stocks | perp | UVXY-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| UVXY | stocks | spot | XUVXY-USDT | 2026-10-15T10:00:00Z | 2026-11-27T23:00:00Z | 1046 | 0 |
| V | stocks | perp | V-USDT-SWAP | 2026-10-16T09:00:00Z | 2026-11-27T23:00:00Z | 1023 | 0 |
| V | stocks | spot | XV-USDT | 2026-10-27T09:00:00Z | 2026-11-27T23:00:00Z | 759 | 0 |
| VICR | stocks | perp | VICR-USDT-SWAP | 2026-10-14T09:00:00Z | 2026-11-27T23:00:00Z | 1071 | 0 |
| VICR | stocks | spot | XVICR-USDT | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| VRT | stocks | perp | VRT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| VRT | stocks | spot | XVRT-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| VST | stocks | perp | VST-USDT-SWAP | 2026-10-22T08:00:00Z | 2026-11-27T23:00:00Z | 880 | 0 |
| WDC | stocks | perp | WDC-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| WDC | stocks | spot | XWDC-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| WEN | stocks | perp | WEN-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| WEN | stocks | spot | XWEN-USDT | 2026-10-09T09:00:00Z | 2026-11-27T23:00:00Z | 1191 | 0 |
| WMT | stocks | perp | WMT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| WMT | stocks | spot | XWMT-USDT | 2026-10-27T10:00:00Z | 2026-11-27T23:00:00Z | 758 | 0 |
| WUXIBIO | stocks | perp | WUXIBIO-USDT-SWAP | 2026-10-30T07:00:00Z | 2026-11-27T23:00:00Z | 689 | 0 |
| XAG | metals | perp | XAG-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XAU | metals | perp | XAU-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XAUT | metals | spot | XAUT-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XBI | stocks | perp | XBI-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XBI | stocks | spot | XXBI-USDT | 2026-10-15T10:00:00Z | 2026-11-27T23:00:00Z | 1046 | 0 |
| XCU | metals | perp | XCU-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XIAOMI | stocks | perp | XIAOMI-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XIAOMI | stocks | spot | XXIAOMI-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XLE | stocks | perp | XLE-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XLE | stocks | spot | XXLE-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XLF | stocks | perp | XLF-USDT-SWAP | 2026-11-18T09:00:00Z | 2026-11-27T23:00:00Z | 231 | 0 |
| XLV | stocks | perp | XLV-USDT-SWAP | 2026-11-06T09:00:00Z | 2026-11-27T23:00:00Z | 519 | 0 |
| XOM | stocks | perp | XOM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XOM | stocks | spot | XXOM-USDT | 2026-10-27T11:00:00Z | 2026-11-27T23:00:00Z | 757 | 0 |
| XPD | metals | perp | XPD-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| XPT | metals | perp | XPT-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ZHIPU | stocks | perp | ZHIPU-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ZHONGJI | stocks | perp | ZHONGJI-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ZHONGJI | stocks | spot | XZHONGJI-USDT | 2026-11-19T07:00:00Z | 2026-11-27T23:00:00Z | 209 | 0 |
| ZM | stocks | perp | ZM-USDT-SWAP | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |
| ZM | stocks | spot | XZM-USDT | 2026-09-29T07:00:00Z | 2026-11-27T23:00:00Z | 1433 | 0 |

