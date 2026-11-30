# KRAKEN RWA coverage

Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). Cutoff: candles with `t < 2026-11-28T00:00:00Z`. One file per series: `rwa-data/kraken/<BASE>_<spot|perp>/candles_1h.csv` with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).

- Series with data: **2** ({'spot': 2}), distinct underlyings: 2
- Total 1h rows: **1,430**
- Types: {'metals': 2}
- Earliest first candle: 2026-10-29T05:00:00Z; latest last candle: 2026-11-27T23:00:00Z (all series end 2026-11-27T23:00:00Z unless noted)

## Method
- Discovery: `GET /0/public/AssetPairs` (1,436 pairs) and
  `GET /0/public/Assets` (864 assets) on 2026-11-28.
- Candles: `GET /0/public/OHLC?pair=…&interval=60`, one call per pair.
  Bars labelled by OPEN time; `t` is epoch seconds (UTC); `v` =
  base-currency volume (OHLC column 7).

## Limitation - 720-bar cap
Kraken's public OHLC returns at most the last 720 committed 1h bars
(~30 days) whatever `since` is given - verified with since=2020, 2023 and
2026-10-29, all returning 2026-10-29T05:00Z onwards. So Kraken 1h history
here covers only 2026-10-29 to 2026-11-27 (715 rows). Earlier 1h history
is not obtainable from Kraken's public API.

## xStocks: listed but NOT in the public API
Kraken DOES list tokenized stocks (xStocks): its support pages (updated
2026-11-11) state 131 assets - 100 stocks, 27 ETFs, 4 specialist assets
(e.g. `AAPLx`, `TSLAx`, `NVDAx`, `SPYx`, `QQQx`, `GLDx`), plus xStocks
perps on 10 names. But NONE of them appear in the public REST API:
`AssetPairs` and `Assets` contain no `*x` asset, and
`OHLC?pair=AAPLxUSD` returns `EGeneral:Invalid arguments`. xStocks live
in Kraken's app / a separate product surface that the public API does not
expose, so no xStocks candles could be downloaded. The only RWA assets
downloadable from Kraken's public API are the gold tokens below.
`XAUTUSDT` also exists as a pair but was not downloaded (USD pair is the
primary; `PAXGUSDT` does not exist - PAXG trades vs USD/EUR/ETH/XBT only).

## Checked and NOT found / excluded
- No tokenized stocks/ETFs/indices via public REST (see above).
- No other commodity/treasury tokens in AssetPairs.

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
| PAXG | metals | spot | PAXGUSD | 2026-10-29T05:00:00Z | 2026-11-27T23:00:00Z | 715 | 0 |
| XAUT | metals | spot | XAUTUSD | 2026-10-29T05:00:00Z | 2026-11-27T23:00:00Z | 715 | 0 |

