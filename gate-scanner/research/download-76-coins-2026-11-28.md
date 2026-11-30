# Download 76 more coins — item 7 of the queue

**Result: 76/76 coins downloaded. 7,006,094 new bars. Zero coins failed, zero in-coverage gaps.** Combined dataset is now 100 coins, ~10.71M bars. Full per-coin table in the appendix.

## 1. The final 76 (by category)

| Category | n | Coins |
|---|---|---|
| 1. Top FDV | 16 | HYPE, TRX, ZEC, SUI, ASTER, WLFI, ONDO, WLD, SHIB, PUMP, JUP, MORPHO, ENA, KITE, SKY, NIGHT |
| 2. Highest gain, WLFI launch → today | 20 | JST, DASH, AWE, WIN, DUSK, PORTAL, SYN, GPS, DODO, MUBARAK, LUNC, BANANAS31, GNO, DCR, CAKE, SUN, RIF, BROCCOLI714, ATM, GMX |
| 3. Most talked in the period | 10 | PENGU, TRUMP, VET, FLOKI, W, BONK, ZK, VIRTUAL, PNUT, HAEDAL |
| 4. Most holders at WLFI start (1 Sep 2025) | 10 | 1MBABYDOGE, LPT, BAT, TWT, MANA, COMP, ZRX, EIGEN, SFP, GRT |
| 5. Most holders today | 10 | ENJ, SUSHI, 1INCH, HOT, CRV, ETHFI, CHZ, SNX, XVS, ENS |
| 6. Random (seeded) | 10 | 2Z, S, POL, PYTH, NEO, KMNO, RSR, AERO, ICP, ALGO |

Every final coin has a verified Binance USDT spot pair in TRADING status. Every coin's data start is recorded (full Sep-2024 unless a listing date is stated).

## 2. Method and source per category

- **Cat 1 (top FDV):** CoinGecko API `coins/markets`, read 28 Nov 2026 ~05:30 WIB (data as of 27 Nov 22:24 UTC). Rows re-sorted locally (the API's `fdv_desc` order is not strictly FDV-sorted). Stablecoins, gold tokens and tokenised-fund/yield-USD tokens excluded as non-tradable.
- **Cat 2 (highest gain, 1 Sep 2025 → 28 Nov 2026):** return = CoinGecko price 27 Nov 22:24 UTC ÷ 1 Sep 2025 daily close. **Source problem, documented:** CoinGecko/CoinPaprika free tiers block history older than 365 days (401/402 for 1 Sep 2025); CryptoCompare and GeckoTerminal OHLCV need keys; Bybit 403s from this VM; CoinGecko coin pages 403 the text fetcher. Fallback: single daily reference closes only (no OHLCV series downloaded) — Yahoo Finance chart API, cross-validated against Gate.io / KuCoin / Coinbase / MEXC single-day closes. 12 Yahoo ticker collisions were rejected (e.g. Yahoo's ARB is "ARbit", its SKY is Skycoin). The repair worker then computed returns from Binance klines for all 531 TRADING USDT pairs and extended down that ranking (13/17 cross-checked against Yahoo within 0.5pp). **Bear-window caveat: only 6 of the final 20 are positive** (JST +319% down to GMX −40.4%) — among Binance-paired coins the "top 20 gainers" are mostly least-bad losers.
- **Cat 3 (most talked): APPROXIMATION.** No source gives a cumulative mention ranking for the full period — LunarCrush, Santiment and CoinGecko publish only daily snapshots. Ranked by recurrence × placement across all dated snapshots retrievable inside the period. It measures recurring attention, not total mention volume; no mention totals are claimed.
- **Cat 4 (most holders at WLFI start): DOCUMENTED APPROXIMATION.** No public historical holder-count time series exists. Method: today's counts as base, exclude tokens not yet launched on 1 Sep 2025, back out growth from dated snapshots. Ranks 1–4 robust; ranks 5–8 approximate; ranks 9–10 weakest. The repair worker then found worker 2's holder ranking was **incomplete, not just deduped**: live counts (GoPlus, contracts verified via CoinGecko, Etherscan spot-checks) show many tokens above worker 2's #10 cutoff that were never measured (LPT, MANA, COMP, EIGEN, GRT, SUSHI, 1INCH, HOT, CRV). Cat 4 was rebuilt accordingly; its Sep-2025 order remains approximate.
- **Cat 5 (most holders today):** measured current counts, largest-chain-only rule (a token on multiple chains counts its largest chain only). Stablecoins and wrapped/staked assets excluded despite topping any raw ranking (USDT 15.55M, USDC 9.16M, WETH 3.33M holders on Ethereum). Cat 5 was fully rebuilt by the repair worker after dedup claimed all of worker 2's 10.
- **Cat 6 (random):** seeded random selection over a defined universe — CoinGecko top 300 by market cap as of 28 Nov 2026, minus the 36 existing coins, minus 93 stablecoins / pegged / wrapped / tokenised-stock-ETF-fund-credit tokens → 171 coins. Seed 20261128, Python `random.Random(20261128)` + `shuffle()` over the universe in market-cap-rank order. Reproducible; the full universe, seed and draw order are in `worker3-random-binance.md`.

## 3. Overlaps and replacements (audit trail)

Dedup rule: a coin in multiple categories is kept once; precedence Cat 1 → Cat 6, the first category keeps it and later categories take their next-ranked coin (random: next reserve draw). Every overlap and replacement:

- **XMR** — in Cats 1, 2 and 3, but has NO Binance USDT pair (delisted 2024). Dropped from all three; Cat 3 replaced with VET.
- **Cat 1: 10 of 16 needed replacement, not 8.** No-pair: WBT, LEO, XMR, BTW, M, CC, PIEVERSE, PEARL, plus CRO (found by the repair worker, −1121). Replacement queue yielded only 4 usable (ONDO, WLD, SHIB, PUMP — SOON/RAIN/STABLE/MNT/OKB no pair, LIT on BREAK status), so the FDV ranking was extended with a fresh CoinGecko pull: JUP, MORPHO, ENA, KITE, SKY, NIGHT.
- **GRAM (Toncoin, renamed 15 Jun 2026): replaced.** GRAMUSDT is TRADING but its klines start Jul 2026 (monthly zips 404 through Jun 2026); TONUSDT has Sep-2024 history but the rename breaks the series, so the two were NOT merged.
- **Cat 2: only 4 of the top 20 have Binance pairs** (ZEC, JST, DASH, HYPE). All five unresolved candidates (CARDS, BC, RNT, ANVL, CC) have no Binance pair — none inserts. The final 20 were built by extending down the Binance-klines return ranking.
- **Worker 2 pair flags were wrong for POPCAT and VVV** (both −1121); Cat 3 replaced them with FLOKI and W, and backfilled ZK/VIRTUAL/PNUT/HAEDAL for HYPE/SUI/ZEC/JUP lost to Cat 1.
- **Worker 2's holder ranking was incomplete** (see §2, Cat 4). Cat 5 was rebuilt from scratch as ENJ, SUSHI, 1INCH, HOT, CRV, ETHFI, CHZ, SNX, XVS, ENS. BREAK-status coins (MBOX, BSW, LRC, STORJ, ALPACA, DENT, OCEAN, GHST) were excluded from the backfill pool despite high holder counts.
- **Cat 6:** PROS replaced (delisted, data ends Apr 2025) via reserve walk — JUP was claimed by Cat 1 and YZY has no pair, so NEO took the slot. SUN/TRUMP/TWT/BONK/ENA/CHZ were claimed by earlier categories; replacements in draw order: NEO, KMNO, RSR, AERO, ICP, ALGO.
- **Two holder-count discrepancies** (flagged by worker 2, corroborated live by the repair worker): TWT ~303k (not 128,911) and FLOKI ~447k (not 118,426) — both stay inside the top 10 under either figure.
- **Residual risks:** Cat 2's tail is negative (see §2); Cat 4's Sep-2025 order is approximate; SNX's holder count is second-hand (OKX 88.03K / Phantom ETH leg 85,523 — Etherscan's page would not load for that proxy contract, GoPlus returns nothing); Cat 5 #10 ENS (66,495) vs ANKR (62,813) is a ~6% gap.

## 4. Download method

- Source: Binance Vision (`data.binance.vision`), public spot klines. Monthly zips Sep 2024 → Oct 2026 + daily zips 1–25 Nov 2026. Timeframes 15m, 1h, 4h.
- Storage: `~/workspace/gate-scanner/research/data/{coinlower}_klines15/` (note: `15`, not `15m`), `_klines1h/`, `_klines4h/` — same layout and file format as the existing 36 coins, zips stored verbatim as downloaded.
- **12h bars do not exist natively — resampled from 1h** (12 × 1h, aligned 00:00/12:00 UTC) into `{coinlower}_klines12h/`, same zip layout, ms timestamps. First 12h bucket is partial for coins listed mid-bucket (noted per coin in the manifests).
- The existing 24 coins were NOT re-downloaded.
- Incidents during download: transient connection failures under parallel load (710 files lost in one worker's first pass, recovered by retry with backoff); two runtime restarts mid-run (resumed cleanly via exists-skip); Binance Vision throttles to ~20 s/request at times. Final state: 0 failed, 0 corrupt.

## 5. Verification — totals

| Timeframe | New bars |
|---|---:|
| 15m | 5,254,558 |
| 1h | 1,313,641 |
| 4h | 328,420 |
| 12h (resampled) | 109,475 |
| **Total new** | **7,006,094** |

Expected full-window per coin: 15m 78,336 · 1h 19,584 · 4h 4,896 · 12h 1,632 (= 104,448; ×76 = 7,938,048). Actual is 88% of that — the shortfall is entirely coins listed after Sep 2024 (see appendix for each coin's start date). **Zero in-coverage gaps** — `open_time` continuity checked per coin per timeframe; all 404s are pre-listing months. All 76 coins end 25 Nov 2026.

Combined dataset: original 24 coins 2,469,852 bars (Phase 1) + 12 Phase-10 coins ~1,233,792 + new 7,006,094 = **~10,709,738 bars across 100 coins**.

## 6. Coins that could not be downloaded

None of the final 76. Coins dropped during selection (with reason): XMR, WBT, LEO, BTW, M, CC, PIEVERSE, PEARL, CRO (no Binance USDT pair); GRAM (klines start Jul 2026, rename breaks series); PROS (delisted, data ends Apr 2025); POPCAT, VVV (no pair — worker 2's flags were wrong); DIEM, DRV, BR, ARIA, Q, JELLYJELLY, OZO, VELVET, RAIL, GEOD, QRL, SN51, ELG, CARDS, BC, RNT, ANVL (top gainers with no Binance pair).

## 7. Technical notes for downstream readers (ML stages)

- **Timestamp units change mid-history.** Sep–Dec 2024 files use milliseconds; files from Jan 2025 onward use microseconds (16 digits). Stored zips are byte-identical to Binance's. Any reader MUST normalize (÷1000 when the value is ≥10¹⁴) — a naive reader sees year-58871 bars. All 12h resamples are already normalized to ms.
- **HOT 4h has one duplicate row.** The source file `HOTUSDT-4h-2026-06.zip` contains the 2026-06-17 00:00 UTC bar twice, byte-identical (Binance-side). Zip kept as-downloaded; consumers must dedupe on `open_time`. HOT 4h = 4,897 bars vs 4,896 expected.
- **Directory naming is `_klines15`, not `_klines15m`.** Two workers initially wrote `_klines15m` and fixed it; verify the suffix before reading.
- **Listing-date starts are not gaps.** 25+ coins start after Sep 2024 (e.g. HYPE 2026-09-24, AERO 2026-07-17, 2Z 2025-10-02, NIGHT 2026-03-11, KITE 2025-11-03). Per-coin start dates are in the appendix and in the manifests.

## 8. Source files

- Selection: `download-76/worker1-fdv-gainers.{md,json}`, `worker2-social-holders.{md,json}`, `worker3-random-binance.{md,json}`, `reconciliation.{md}`, `final-76.json`
- Download: `download-76/dl1-manifest.json`, `dl2-manifest.json`, `dl3-manifest.json` (+ notes and scripts in the same dir)
- Data: `~/workspace/gate-scanner/research/data/{coin}_klines{15,1h,4h,12h}/`

## Appendix — per-coin bar counts and coverage

| Category | Coin | Start | End | 15m | 1h | 4h | 12h | Gaps |
|---|---|---|---|---:|---:|---:|---:|---|
| top-fdv | ASTER | 2025-10-06 | 2026-11-25 | 39,888 | 9,972 | 2,493 | 831 | - |
| top-fdv | ENA | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | HYPE | 2026-09-24 | 2026-11-25 | 6,004 | 1,501 | 376 | 126 | - |
| top-fdv | JUP | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | KITE | 2025-11-03 | 2026-11-25 | 37,196 | 9,299 | 2,325 | 775 | - |
| top-fdv | MORPHO | 2025-10-03 | 2026-11-25 | 40,164 | 10,041 | 2,511 | 837 | - |
| top-fdv | NIGHT | 2026-03-11 | 2026-11-25 | 24,898 | 6,225 | 1,557 | 519 | - |
| top-fdv | ONDO | 2025-04-11 | 2026-11-25 | 56,968 | 14,242 | 3,561 | 1,187 | - |
| top-fdv | PUMP | 2025-09-11 | 2026-11-25 | 42,286 | 10,572 | 2,643 | 881 | - |
| top-fdv | SHIB | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | SKY | 2025-09-17 | 2026-11-25 | 41,728 | 10,432 | 2,608 | 870 | - |
| top-fdv | SUI | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | TRX | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | WLD | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-fdv | WLFI | 2025-09-01 | 2026-11-25 | 43,244 | 10,811 | 2,703 | 901 | - |
| top-fdv | ZEC | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | ATM | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | AWE | 2025-05-21 | 2026-11-25 | 53,152 | 13,288 | 3,322 | 1,107 | - |
| top-gainer | BANANAS31 | 2025-03-27 | 2026-11-25 | 58,380 | 14,595 | 3,649 | 1,216 | - |
| top-gainer | BROCCOLI714 | 2025-03-27 | 2026-11-25 | 58,380 | 14,595 | 3,649 | 1,216 | - |
| top-gainer | CAKE | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | DASH | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | DCR | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | DODO | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | DUSK | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | GMX | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | GNO | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | GPS | 2025-03-04 | 2026-11-25 | 60,620 | 15,155 | 3,789 | 1,262 | - |
| top-gainer | JST | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | LUNC | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | MUBARAK | 2025-03-27 | 2026-11-25 | 58,380 | 14,595 | 3,649 | 1,216 | - |
| top-gainer | PORTAL | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | RIF | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | SUN | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | SYN | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| top-gainer | WIN | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| most-talked | BONK | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| most-talked | FLOKI | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| most-talked | HAEDAL | 2025-05-21 | 2026-11-25 | 53,124 | 13,281 | 3,321 | 1,107 | - |
| most-talked | PENGU | 2024-12-17 | 2026-11-25 | 68,008 | 17,002 | 4,251 | 1,417 | - |
| most-talked | PNUT | 2024-11-11 | 2026-11-25 | 71,480 | 17,870 | 4,468 | 1,490 | - |
| most-talked | TRUMP | 2025-01-19 | 2026-11-25 | 64,862 | 16,216 | 4,054 | 1,352 | - |
| most-talked | VET | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| most-talked | VIRTUAL | 2025-04-11 | 2026-11-25 | 56,968 | 14,242 | 3,561 | 1,187 | - |
| most-talked | W | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| most-talked | ZK | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | 1MBABYDOGE | 2024-09-16 | 2026-11-25 | 76,856 | 19,214 | 4,804 | 1,601 | - |
| holders-wlfi-start | BAT | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | COMP | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | EIGEN | 2024-10-01 | 2026-11-25 | 75,436 | 18,859 | 4,715 | 1,572 | - |
| holders-wlfi-start | GRT | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | LPT | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | MANA | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | SFP | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | TWT | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-wlfi-start | ZRX | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | 1INCH | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | CHZ | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | CRV | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | ENJ | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | ENS | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | ETHFI | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | HOT | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,897 | 1,632 | 4h: {'after': '2026-06-17 00:00', 'note': 'overlap/short step 0ms'}; 4h: 1 duplicate open_time values |
| holders-today | SNX | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | SUSHI | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| holders-today | XVS | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | 2Z | 2025-10-02 | 2026-11-25 | 40,268 | 10,067 | 2,517 | 839 | - |
| random | AERO | 2026-07-17 | 2026-11-25 | 12,608 | 3,152 | 788 | 263 | - |
| random | ALGO | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | ICP | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | KMNO | 2025-05-06 | 2026-11-25 | 54,564 | 13,641 | 3,411 | 1,137 | - |
| random | NEO | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | POL | 2024-09-13 | 2026-11-25 | 77,144 | 19,286 | 4,822 | 1,608 | - |
| random | PYTH | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | RSR | 2024-09-01 | 2026-11-25 | 78,336 | 19,584 | 4,896 | 1,632 | - |
| random | S | 2025-01-16 | 2026-11-25 | 65,152 | 16,288 | 4,072 | 1,358 | - |
| **Total (76 coins)** | | | | **5,254,558** | **1,313,641** | **328,420** | **109,475** | |
