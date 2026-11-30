# Ballistic prediction — download coverage manifest

Date: 2026-11-28. All times UTC. Download window: listing date → 2026-11-27
(last complete day). All free, no keys, no spending.

Scripts: `download-76/ballistic-dl.py` (Binance Vision),
`download-76/ballistic-dl-dex.py` (GeckoTerminal + CoinGecko),
`download-76/ballistic-verify.py` → `download-76/ballistic-verify.json`,
download log `download-76/ballistic-dl-log.json` (343 files, 45 pre-listing
404s, 0 failures).

Layout matches the existing dataset: `research/data/{coin}_klines15/` with
`{SYM}USDT-15m-YYYY-MM.zip` (monthly, Sep 2024–Oct 2026) and
`{SYM}USDT-15m-YYYY-MM-DD.zip` (daily, Nov 2026), 12-column Binance CSV,
no header. Timestamps stored verbatim from source (ms in older files,
microseconds in newer Binance files); readers must normalise by dividing
by 1000 when the value is >= 1e14, as with the existing data.

## Coverage table (15m unless noted)

| Coin | Source | First bar | Last bar | Bars | Files | Gaps |
|---|---|---|---|---|---|---|
| MOVE | Binance spot MOVEUSDT | 2024-12-09 12:00 | 2026-11-27 23:45 | 68,976 | 50 | 0 |
| XPL | Binance spot XPLUSDT | 2025-09-25 13:00 | 2026-11-27 23:45 | 41,132 | 41 | 0 |
| TST | Binance spot TSTUSDT | 2025-02-09 11:00 | 2026-11-27 23:45 | 63,028 | 48 | 0 |
| MELANIA | Binance futures MELANIAUSDT (no spot exists) | 2025-01-20 09:30 | 2026-11-26 23:45 | 64,858 | 48 | 0 |
| KAS | Binance futures KASUSDT (no spot exists) | 2024-09-01 00:00 | 2026-11-26 23:45 | 78,432 | 52 | 0 |
| RIVER | Binance futures RIVERUSDT (no spot exists) | 2025-10-17 14:45 | 2026-11-26 23:45 | 38,917 | 39 | 0 |
| PIPPIN | Binance futures PIPPINUSDT (no spot exists) | 2025-01-24 10:15 | 2026-11-26 23:45 | 64,471 | 48 | 0 |
| IP | Binance futures IPUSDT (no spot exists) | 2025-02-13 17:00 | 2026-06-28 09:00 | 47,969 | 17 | 0 |
| LIBRA | GeckoTerminal 15m (see below) | 2026-05-11 00:15 | 2026-11-27 17:00 | 1,444 | 30 | 1,108 ranges / 17,824 missing bars |
| LIBRA | CoinGecko 1h, close-only (see below) | 2025-11-28 00:00 | 2026-11-27 23:00 | 7,961 | 38 | 84 ranges / 799 missing bars |
| YZY | GeckoTerminal 15m (see below) | 2026-05-08 14:45 | 2026-11-27 23:15 | 6,061 | 33 | 3,258 ranges / 13,462 missing bars |
| YZY | CoinGecko 1h, close-only (see below) | 2025-11-28 00:00 | 2026-11-27 23:00 | 8,760 | 39 | 0 (complete hourly) |
| CAR | GeckoTerminal 15m (see below) | 2026-05-08 17:30 | 2026-11-27 21:00 | 3,129 | 33 | 2,386 ranges / 16,374 missing bars |
| CAR | CoinGecko 1h, close-only (see below) | 2025-11-28 00:00 | 2026-11-27 23:00 | 8,758 | 39 | 1 range / 2 missing bars |
| HYPE | Already on disk (Binance spot, NOT re-downloaded) | 2026-09-24 11:00 | 2026-11-27 23:45 | 6,196 | 29 | 0 |

No coin is fully unavailable. The three partial coins (LIBRA, YZY, CAR) are
the only ones with restricted coverage — see "The three Solana coins".

## Notes per coin

- **MOVE / XPL / TST** — plain Binance spot, full history from listing,
  zero gaps. MOVE first bar 2024-12-09 12:00, XPL 2025-09-25 13:00,
  TST 2025-02-09 11:00.
- **MELANIA / KAS / RIVER / PIPPIN** — Binance has NO spot market for any of
  these (spot monthly zips 404 for every month); all four are perpetuals
  only, so the series is Binance futures UM klines. Same 15m bars, same
  12-column format. Futures Vision CSVs carry a header row, which was
  stripped on repack so stored files match the spot layout exactly.
  Futures daily zips lag spot by a day: the Nov-27 daily zip was still 404
  at download time (rechecked), so futures series end 2026-11-26 23:45
  while spot series end 2026-11-27 23:45.
- **PIPPIN** (added 2026-11-28, replacing AIA): no Binance spot; Binance
  futures from 2025-01-24 10:15. Gate spot was not needed — a Binance pair
  (perp) exists. Alternates RAVE / SIREN / LAB were not needed (all three
  also have no Binance spot, only perps).
- **AIA** — REMOVED from the download list by the universe-verification
  update (no real manipulation record). Nothing downloaded for AIA.
- **IP — the DATA rename premise is wrong for Binance/Gate, corrected
  here.** There is no IPUSDT spot on Binance (404 every month) and no
  DATAUSDT series for Story on either venue:
  - `DATAUSDT` spot on Binance is the OLD Streamr DATA token
    (~$0.03 → $0.005), delisted mid-Feb 2026 — a different asset, NOT
    spliced in.
  - Gate `DATA_USDT` is also Streamr ("DATA Network"), not Story.
  - Binance IPUSDT futures traded 2025-02-13 17:00 → 2026-06-28 09:00
    (last live bar, close $0.3105). After that the market is dead:
    Jun-28 09:15 onward every bar is flat $0.3105 with zero volume, and
    Jul–Oct monthly files are 100% flat filler. The flat tail was
    EXCLUDED (June file truncated at the last live bar; Jul–Oct files not
    stored). So the IP series ends 2026-06-28 09:00 — no post-rename
    continuation exists on any venue checked. If the test needs Story
    after Jun 2026 it needs another venue (not Binance/Gate).
- **HYPE** — already on disk, verified: 6,196 bars, 2026-09-24 11:00 →
  2026-11-27 23:45, zero gaps. Binance spot history really does start
  Sep 2026 (spot listing); left as-is per instructions, no other exchange
  attempted. Short coverage is real, not a download failure.

## The three Solana coins (LIBRA / YZY / CAR) — PARTIAL, events out of reach

No Binance pair (spot or futures) and no Gate spot pair for any of the
three (Gate: LIBRA invalid currency, YZY delisted, CAR invalid; Gate
futures: none for LIBRA/CAR, YZY perp in delisting). Other free venues
checked and empty: OKX, KuCoin, HTX, LBank, Bitget, MEXC, Phemex
(no listings); Bybit geo-blocked (403); BingX lists YZY/CAR in its
symbols list but its kline endpoint returns "symbol is not found"
(effectively delisted); CoinEx 503 / BitMart connection failed from this
VM (inconclusive, low odds). Dexscreener has no public history endpoint.

What was obtained, per coin (two layers each):

1. **GeckoTerminal 15m OHLCV** (free, no key) in `{coin}_klines15/`:
   pools verified by creation date and token identity —
   LIBRA Raydium LIBRA/SOL `DywR4cjNLhPy1dV9tBShpCbXoAAq3LN3Wajj9Gw64co9`
   (created 2025-02-14T22:02:29Z, Milei launch night),
   YZY Meteora YZY/USDC `DQ9weJhfiU4iL5LUoeshDrm5KxDHCMiSbnnKJz7buMcf`
   (created 2025-08-17), CAR Raydium CAR/SOL
   `Bx5pAzBqbuYH5yT93XCoShDka6d6vz9AzBddG7zE9syh` (created
   2025-02-09T22:29:29Z, CAR launch night).
   Free API serves only the past ~180 days (HTTP 401 beyond it), so 15m
   starts 2026-05-08/11. Bars exist ONLY where trades happened — gaps
   mean no trades in that 15m window, not missing data (LIBRA/CAR are
   nearly dead now; YZY trades sporadically). Stored in Binance 12-col
   format; quote volume / trade count / taker volumes are 0 (unavailable
   from GeckoTerminal). Volume (USD) reconciles exactly against the pool's
   reported h24 volume for LIBRA (1.2984 = 1.2984) and YZY (5439.1160 =
   5439.1160); CAR sums to 60.74 vs reported 96.52 (unresolved minor
   discrepancy, ~37% — prices cross-check fine, see below).
2. **CoinGecko 1h, close-only** (free, no key) in `{coin}_klines1h/`:
   ids `libra-5` (mint `Bo9jh3wsmcC2AjakLWzNmKJ3SgtZmXEcSaW7L2FAvUsU`,
   the Milei mint), `yzy` (mint
   `DrZ26cKJDksVRWib3DVVsjo9eeXccc7hKhDJviiYEEZY`), and
   `central-african-republic-meme` (mint
   `7oBYdEhV4GkXC19ZfgAvXpJWp2Rn9pm1Bx2cVNxFpump`, verified identical to
   the Dexscreener pair's base mint). Free API serves only the past 365
   days, so 1h starts 2025-11-28. Fetched in ≤90-day `market_chart/range`
   chunks (a >90-day span flips granularity to daily). OHLC is
   approximated as O=H=L=C=sampled hourly price (CoinGecko returns point
   samples, not true OHLC); volume is the per-point volume as reported.
   File names are `{SYM}USDT-1h-YYYY-MM.zip` / daily Nov zips.

   Cross-source price check (last bars): LIBRA 15m $0.002428 vs 1h
   $0.002410; YZY $0.2886 vs $0.2939; CAR $0.001517 vs $0.001507 —
   agree within ~1–2%.

   **Warning for the test: the actual ballistic events are NOT in any
   free reachable history.** LIBRA's Feb 2025 pump, CAR's Feb 2025 pump
   and YZY's Aug 2025 pump all predate both free windows (180d / 365d).
   These three coins contribute only post-crash, mostly flat data — as
   positive "manipulated" examples their events are missing. Consider
   dropping them or treating them as post-event controls. Full 15m
   history would need a paid GeckoTerminal/CoinGecko plan or keyed
   on-chain reconstruction — not done (free-only brief).

## Verification performed

- `ballistic-verify.py`: per coin per timeframe — bar counts, first/last
  bar, open_time continuity at the exact step. Binance 8 coins: zero
  gaps, zero step breaks. DEX 15m gaps are trade-absence (see above);
  DEX 1h gaps are CoinGecko sampling gaps on thin coins (LIBRA 84
  ranges / 799 missing hours; CAR 1 range / 2 hours; YZY complete).
- Cross-checked first bars against listing dates (MOVE Dec 2024, TST Feb
  2025, MELANIA Jan 2025, PIPPIN Jan 2025, RIVER Oct 2025, XPL Sep 2025,
  KAS full window from Sep 2024, IP Feb 2025).
- Spot vs futures end-date asymmetry (Nov 27 vs Nov 26) is a publication
  lag, not a gap: futures Nov-27 daily zips 404 at download time.
