# Binance Futures Scanner (via TradingView)

Port of the Gate.io futures scanner (`gate-futures-scanner` skill) to
Binance USDT perps. Same algorithm, different exchange and data source.
Read the Gate skill first — everything about tiers, stops, targets,
the recheck and the anchor block is shared and lives in
`~/workspace/gate-scanner/gate_scan.py`, imported, never copied.

## Why TradingView

Binance's own API is geo-blocked from this VM (US IP, HTTP 451 on
`fapi.binance.com` and `api.binance.com`, verified 2026-11-25).
TradingView answers fine from here, and it carries Binance data.

## Run the scan

- Run from the Gate venv Python so XGBoost and LightGBM are available:
  `~/workspace/gate-scanner/venv/bin/python ~/workspace/binance-scanner/binance_scan.py --top 25`
- Use `--top 3` for a quick check. Use `--cascade` for the tiered
  cascade (same tiers as Gate). `--session {morning,evening,auto}`,
  `--prev <path>`, `--no-recheck`, `--resume` and `--out` mean the
  same as on Gate.
- Never present a setup without running the scanner first in that same
  conversation. Never invent a price, volume, funding rate, confidence
  or target. Every number must come from the scanner output or a live
  TradingView response you checked.
- RAM rule: never run a live scan while a Gate cron scan is running
  (check `ps` for `gate_scan.py` and the newest Gate `scan-*.json`
  `partial` flag first).

## Data source: TradingView (tv_client.py)

- Universe: POST `https://scanner.tradingview.com/crypto/scan` with
  `{"symbols":{"query":{"types":[]}},"columns":["name","close","volume","bid","ask"],"filter":[{"left":"exchange","operation":"equal","right":"BINANCE"}],"sort":{"sortBy":"volume","sortOrder":"desc"},"range":[start,start+1000]}`,
  paged until `totalCount` (2,245 rows, 2026-11-25). The `volume`
  column is BASE volume — rank by `close * volume` (quote volume).
  A naive base-volume sort puts 1000SATS ($260K/day) above BTC
  ($2.27B/day). Keep only symbols matching `BINANCE:*.P` whose base
  ends in `USDT` (drops spot symbols and USDC perps). Contract names
  are Binance-style (`XRPUSDT`, no underscore), so the recheck book is
  separate from Gate's (`XRP_USDT`) by construction.
- 7-day volume: sum over 7 daily candles of `close * volume` (quote),
  for the top 50 by 24h quote volume first (same shortcut as Gate),
  then ranks 51-100 / 101-200 only if the cascade reaches them.
- Candles: raw websocket `wss://data.tradingview.com/socket.io/websocket`,
  anonymous token. The `tvdatafeed` library is dead upstream (gone from
  PyPI and GitHub), so `tv_client.py` is a raw client. Protocol:
  `set_auth_token ["unauthorized_user_token"]`, `chart_create_session
  [cs_id, ""]`, `resolve_symbol [cs_id, "sds_sym_1",
  "BINANCE:SYMBOL"]`, `create_series [cs_id, "sds_1", "s1",
  "sds_sym_1", INTERVAL, n_bars]`. Gotchas: INTERVAL MUST be a string
  (`"60"`, `"240"`, `"1D"`, `"1W"`, `"1M"`, `"1"` — an int gets
  `critical_error: invalid parameters`); candles arrive in
  `timescale_update` under `p[1]["sds_1"]["s"]`, each
  `{"i":..,"v":[t,o,h,l,c,v]}`; heartbeats arrive framed as
  `~m~4~m~~h~N` and must be echoed or the server drops the connection
  on long scans; series ends on `series_completed`. One connection is
  reused for the whole scan, one chart session per request. 1000x1h
  bars in one request takes ~0.7s. Prices match Gate (XRP $0.9186
  both, 2026-11-25).
- Monthly candles are NATIVE (`1M`) — Gate's `1M` is invalid and Gate
  resamples from daily. `monthly_levels()` is fed the native monthly
  candles directly (grouping by calendar month is a no-op on them).
- Live price is the last 1m close; spread comes from the scanner
  `bid`/`ask` columns.

## What TradingView does NOT give (funding/OI neutral by design)

- The scanner returns null for `funding_rate`, `open_interest`,
  `long_short_ratio` and `turnover`. Funding, OI, LSR and depth are
  UNAVAILABLE. They are neutral, never faked: `funding_pct=0.0`,
  `funding_cost_24h_pct=0.0`, `oi_change_24h_pct=0.0`,
  `funding_hist=[]`, the funding guardrail never fires, the v5
  funding-percentile signal is False, the 15% funding/OI confidence
  weight falls to the neutral 7/7 split (oi=0 and funding=0 match
  neither branch), and the crowd is fixed at score 0 / `crowd_mixed`
  with the note "TradingView has no Binance LSR/depth — crowd unknown".
  Every result and the JSON top level record `source="binance-tv"` and
  `funding_available=false`, so no downstream reader mistakes the
  zeros for measured values. A live funding hunt was already done and
  closed: CoinGecko derivatives tickers 404 (Pro-only), Binance vision
  funding zips 404 on every path variant, Coinglass/Coinalyze need API
  keys (signup). Do not hunt funding again without a new lead.
- Leverage: TV gives no max leverage — contract cap is 20x, same as
  the Gate scanner's own cap (`lev = min(20, floor(15/SL%))`).

## What is shared with Gate (imported from gate_scan.py)

- `TIERS` (Tier 1 ranks 1-25: conf>=68%, exp>=1.5%, ratio>=1.0;
  Tier 2 ranks 26-50: conf>=75%, exp>=3.0%, ratio>=1.25, 7d vol>=$50M,
  spread<=0.05%; Tier 3 ranks 51-100: conf>=80%, exp>=5.0%,
  ratio>=1.5, 7d vol>=$20M, spread<=0.05%; Tier 4 ranks 101-200: flat
  Tier 2 bar, 7d vol>=$10M, spread<=0.05%). Cascade stops at the first
  tier with >=1 actionable.
- `anchor_cap`: N>168h caps confidence at 67.9% (hard block, John's go
  2026-11-24). JSON records `anchor_stale_block`.
- `tp3_level` + `prior_daily_swing`: TP3 = prior daily swing high/low
  beyond TP2 when within 1.5x the TP2 distance, else further of the
  24h target / TP2.
- SL = max(1.5x ATR14, p90 adverse 1h wick 72h + 0.5x ATR14) + the
  round-number nudge; TP1 1.5R, TP2 2.5R; `hunt_risk` warns when the
  worst 72h wick exceeds the SL. v10 adaptive vol-scaled stops
  (2026-11-26, John's go; shared helpers `vol_ratio` / `vol_factor`
  live in gate_scan.py, called from this scanner's own scan_contract):
  right after the v3 wick SL and BEFORE the nudge and the v9 OB logic,
  the SL distance is multiplied by clip(max(own 24h/30d vol ratio,
  market-wide BTC/ETH/BNB mean ratio), 1.0, 2.5). Floor 1.0, cap 2.5,
  magnitude only. JSON records `sl_dist_pct_v3`, `vol_ratio_own`,
  `vol_ratio_mkt`, `vol_factor`.
- v9 order-block stops (2026-11-25, John's go; shared helpers live in
  gate_scan.py, called from this scanner's own scan_contract): an
  order block is the last counter-trend 4h candle before a displaced
  move (body >= 1.2x median body of the previous 20 candles), zone =
  that candle's high-low, live only while no later candle CLOSES
  through it. Right after the wick SL is computed, the stop moves
  beyond the nearest unmitigated block (SHORT: block high + 0.1x ATR;
  LONG mirrored) but ONLY if the ratio with the wider stop still
  clears the tier bar; otherwise the wick SL stays and `ob_gap_flag`
  is set. If the wick SL is already beyond the block, nothing changes,
  no flag. Lateness gauge: `ob_distance_pct` (entry to near edge of
  the block, % of entry; 0 inside the zone, None with no block) and
  `ob_distance_x_exp` (distance / expected net move); over 4.0 the
  fresh setup is blocked outright (`late_block`) — fresh setups only,
  never carried positions or the recheck. JSON records `ob_stop_used`,
  `ob_zone`, `ob_gap_flag`, `ob_sl`, `wick_sl`, `ob_distance_pct`,
  `ob_distance_x_exp`, `late_block`. Live-verified 2026-11-25
  ~22:35 WIB: XRP fresh entries blocked as late (4.9x), HYPE fresh
  entries not late (1.4x, gap flagged), a 13:15-style HYPE entry at
  $59.33 takes the block stop $60.80 and passes. 23 unit tests pass
  (`~/workspace/gate-scanner/tests/test_ob_v9.py`).
- `ml_direction`: ensemble `ens-xgb+lgb+logreg`, soft vote, walk-forward
  accuracy; ML weight only when accuracy >=50%, else confidence caps
  at 65. No GRU (same reasons as Gate).
- `reversal_signals` (v5): five 4h signals, hard block only when the
  structure break is true AND score >=2. The funding-percentile signal
  is always False here (no funding history) — the other four still run.
- `recheck_verdict` (v6/v7): same verdicts (SL_HIT, TP3_HIT,
  CLOSE_HARD, CLOSE_EXPIRED, HOLD, HOLD_WEAK morning-only,
  CLOSE_WEAK evening-only, EXTEND_24H once at the time stop, NOT_SCANNED),
  same session rule (only the 21:00 scan decides on weakness), same
  24h time stop with `entered_utc` / `time_stop_utc`, same checkpoint /
  resume with `--out`. JSON shape matches Gate's, plus
  `source` / `funding_available`. Evening split (2026-11-26, John's yes):
  the 21:00 job runs Tier 1 only (`--top 25`, no `--cascade`) and reports
  ~21:05; a second cron `binance-futures-scan-evening-deep` (21:20) waits
  for Tier 1 to finish, then runs `--cascade --resume --no-recheck` on the
  same `--out` file for Tiers 2-4 (only if Tier 1 gave 0 actionable).
  `--resume` now also loads the previous run's `recheck` verdicts, so the
  `--no-recheck` deep run cannot wipe the Tier 1 run's decisions.
  v11 (2026-11-28, John's go): the morning (04:15) and midday (13:15)
  scans are Tier 1 only (25 contracts, no `--cascade`) — 31 of 32
  actionable setups in the scanners' history came from Tier 1, and the
  deep tiers scanned 1,015 Gate contracts for zero actionable (Binance
  deep tiers: 353 contracts, one setup, which lost).
- Monthly S/R is bias only (support holding / resistance broken = LONG,
  support broken / resistance holding = SHORT, no anchor = NEUTRAL;
  v11: counter-trend is a WARNING (`monthly_bias_warning`), not a
  block — monthly bias points the right way for the next 24h 50.5%
  of the time vs a 51.2% base (n=685), i.e. chance; a carried position
  no longer hard-closes on a bias flip either). Structure from 4h
  FVGs (250 candles) + 1h FVGs; the three FVG warnings are
  display-only. v11 signal E (shared `reversal_signals`): volume
  climax ONLY — the hammer / shooting-star shape is gone (60-pattern
  census: Hammer and Shooting Star are coin flips at 15m and
  anti-predictive at 1d/3d; the volume spike itself is real,
  top-decile fade +3.19pp). E fires when the highest-volume 4h candle
  in the last 72h is at or above the 99th percentile of 4h volume over
  the 250 bars (top ~1%, median guard so flat volume cannot fire it).

## Present the result

- Give the scan time in UTC, the contracts scanned, the count with a
  fresh monthly touch under 72 hours and the count of actionable setups.
- Rank actionable setups by confidence, highest first, with contract,
  7-day volume, monthly anchor and `N`, live 1-minute price, 24-hour
  target, confidence, side and leverage.
- Give one detailed execution plan per actionable setup with entry, stop
  loss, TP1, TP2 and TP3, and the ML model name with its measured
  accuracy next to each confidence number. Say funding and OI are
  unavailable from TradingView (not zero by measurement) wherever a
  funding/OI number would normally appear.
- End with the limits that apply to that run: source Binance via
  TradingView, the top-50 shortcut, native monthly candles, no GRU,
  funding/OI/LSR/depth unavailable, crowd unknown.
- If nothing passes, say so. Do not force a pick to fill the table.
- The scanner is read-only; never trade.
