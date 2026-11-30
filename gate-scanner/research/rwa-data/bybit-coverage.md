# BYBIT RWA coverage

Downloaded 2026-11-28 (stage 1: discovery + download only, no ML). Cutoff: candles with `t < 2026-11-28T00:00:00Z`. One file per series: `rwa-data/bybit/<BASE>_<spot|perp>/candles_1h.csv` with columns `t,o,h,l,c,v` (`t` = bar-open epoch seconds, UTC).

- Series with data: **0** ({}), distinct underlyings: 0
- Total 1h rows: **0**
- Types: {}

## Method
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

## Per-asset coverage

| base | type | kind | instrument | first candle | last candle | rows | missing_h |
|---|---|---|---|---|---|---|---|
| - | - | - | - | - | - | 0 | - |

