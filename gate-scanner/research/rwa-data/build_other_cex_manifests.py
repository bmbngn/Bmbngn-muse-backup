#!/usr/bin/env python3
"""Build one coverage manifest per venue from the merged download summaries.

Reads other-cex-download-summary*.json (venue + shard files), merges them,
and writes <venue>-coverage.md under rwa-data/ for okx, bitget, kucoin,
kraken and bybit. Also writes other-cex-download-summary.json (merged).
"""
import glob, json, os
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

VENUE_NOTES = {
"okx": """## Method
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
""",
"bitget": """## Method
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
""",
"kucoin": """## Method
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
""",
"kraken": """## Method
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
""",
"bybit": """## Method
- Discovery attempted: `GET /v5/market/instruments-info?category=spot`
  and `?category=linear`, plus `/v5/market/time`, on 2026-11-28.

## Status: API UNREACHABLE from this VM (geo-blocked)
Every call to `api.bybit.com` and the alternate host `api.bytick.com`
returns the same CloudFront error (HTTP 200 body):
`{"error": "The Amazon CloudFront distribution is configured to block
access from your country"}`. This affects all public market-data endpoints
(instruments, klines, tickers, server time) - it is a country-level block
on the VM's egress IP, not a per-endpoint or auth issue (no key is needed
for these endpoints). Retried with a browser User-Agent - same result.
No Bybit data could be discovered or downloaded from this VM. Per the task
brief the venue was recorded as unavailable and skipped, not fought.

## What is known (not verified from this VM)
Bybit is publicly known to list xStocks spot tokens and stock perps, but
that could not be verified or downloaded here. A worker running from a
non-blocked network (or the parent agent via a live browser) could retry:
`GET https://api.bybit.com/v5/market/instruments-info?category=spot&limit=1000`
and `?category=linear&limit=1000`, then
`GET /v5/market/kline?category=linear&symbol=…&interval=60&limit=1000`
with `start`/`end` paging. No Bybit rows exist in this dataset.

## Checked and NOT found / excluded
- Nothing could be checked: the entire public API is blocked from this VM.
""",
}

SPLITS_NOTE = """## Known abrupt price-level changes (splits / redefinitions)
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
"""

def main():
    merged = {}
    for path in sorted(glob.glob(os.path.join(BASE_DIR, "other-cex-download-summary*.json"))):
        try:
            data = json.load(open(path))
        except Exception as e:
            print(f"skip {path}: {e}")
            continue
        merged.update(data)
    json.dump(merged, open(os.path.join(BASE_DIR, "other-cex-download-summary.json"), "w"), indent=2)
    print(f"merged {len(merged)} series")
    by_venue = {}
    for key, v in merged.items():
        by_venue.setdefault(v["venue"], []).append(v)
    for venue in ("okx", "bitget", "kucoin", "kraken", "bybit"):
        rows = sorted(by_venue.get(venue, []),
                      key=lambda r: (r["base"], r["kind"], r["instrument"]))
        ok = [r for r in rows if r["status"].startswith("ok")]
        failed = [r for r in rows if r["status"].startswith("failed")]
        nocand = [r for r in rows if r["status"] == "no_candles"]
        total_rows = sum(r["rows"] for r in ok)
        kinds = Counter(r["kind"] for r in ok)
        types = Counter(r["type"] for r in ok)
        lines = []
        lines.append(f"# {venue.upper()} RWA coverage")
        lines.append("")
        lines.append(f"Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). "
                     f"Cutoff: candles with `t < 2026-11-28T00:00:00Z`. "
                     f"One file per series: `rwa-data/{venue}/<BASE>_<spot|perp>/candles_1h.csv` "
                     f"with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).")
        lines.append("")
        lines.append(f"- Series with data: **{len(ok)}** "
                     f"({dict(kinds)}), distinct underlyings: "
                     f"{len(set(r['base'] for r in ok))}")
        lines.append(f"- Total 1h rows: **{total_rows:,}**")
        lines.append(f"- Types: {dict(types)}")
        if ok:
            firsts = [r["first"] for r in ok if r["first"]]
            lasts = [r["last"] for r in ok if r["last"]]
            lines.append(f"- Earliest first candle: {min(firsts)}; "
                         f"latest last candle: {max(lasts)} "
                         f"(all series end 2026-11-27T23:00:00Z unless noted)")
        if nocand:
            lines.append(f"- No candles returned: {len(nocand)} "
                         f"({', '.join(r['instrument'] for r in nocand)})")
        if failed:
            lines.append(f"- FAILED downloads: {len(failed)}")
            for r in failed:
                lines.append(f"  - {r['instrument']}: {r['status']}")
        lines.append("")
        lines.append(VENUE_NOTES[venue].strip())
        lines.append("")
        if venue != "bybit":
            lines.append(SPLITS_NOTE.strip())
            lines.append("")
        lines.append("## Per-asset coverage")
        lines.append("")
        lines.append("| base | type | kind | instrument | first candle | last candle | rows | missing_h |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in rows:
            lines.append(f"| {r['base']} | {r['type']} | {r['kind']} | {r['instrument']} | "
                         f"{r.get('first') or '-'} | {r.get('last') or '-'} | "
                         f"{r['rows']} | {r.get('missing_hours', '-')} |")
        if not rows:
            lines.append("| - | - | - | - | - | - | 0 | - |")
        lines.append("")
        out = os.path.join(BASE_DIR, f"{venue}-coverage.md")
        open(out, "w").write("\n".join(lines) + "\n")
        print(f"wrote {out}: {len(ok)} ok, {len(failed)} failed, {len(nocand)} no_candles")

if __name__ == "__main__":
    main()
