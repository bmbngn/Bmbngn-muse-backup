# Worker 1 — FDV gainers selection (36 coins → +36 = 76-coin dataset expansion)

Worker 1 of 3. Selection only — no klines downloaded.
Date of selection: 28 Nov 2026 (CoinGecko data as of 27 Nov 2026 22:24 UTC).
Overlap note: 4 coins appear in BOTH categories (HYPE, ZEC, WBT, XMR), so the 36 slots hold 32 unique symbols.
Existing 36-coin dataset (all excluded from both lists): BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ, DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR.

## Method — Category 1 (top FDV)

- Source: CoinGecko public API, `GET /coins/markets?vs_currency=usd&order=fdv_desc&per_page=100&page=1..3` (top 300 by FDV), read 28 Nov 2026 ~05:30 WIB. FDV values below are CoinGecko's `fully_diluted_valuation` at that read (data timestamp 27 Nov 2026 22:24 UTC). Rows were re-sorted locally by FDV descending (the API's `fdv_desc` order is not strictly FDV-sorted).
- Non-tradable exclusions (in addition to the 36): USD-pegged stablecoins (USDT, USDC, DAI, USDE, USD1, USDS, USDG, USDF, FEUSD, PYUSD, RLUSD), gold-backed tokens (XAUT, PAXG), and tokenised fund / yield-bearing USD tokens (FIGR_HELOC, USDY, USYC, EURSAFO). These have no meaningful price action for a futures dataset and no Gate perp. They are listed in the skips table so the coordinator can reinstate them if a literal FDV reading is wanted.
- Binance USDT-spot flags are from Binance public market-data endpoint `data-api.binance.vision` (`exchangeInfo`, TRADING status) — checked 28 Nov 2026. They are advisory only for Category 1 (no Binance-spot requirement was set for this category). Note: the ticker-price endpoint returns stale prices for some delisted symbols (e.g. XMRUSDT), so `exchangeInfo` was used as the authority.

## Category 1 — Top 16 by FDV (after exclusions)

| Rank | Symbol | Name | FDV (USD) | Mkt cap (USD) | Mkt-cap rank | Price (USD) | Binance USDT spot |
|---:|:---:|---|---|---:|---:|---:|---:|
| 1 | HYPE | Hyperliquid | $60,285,544,812 | $15,084,414,735 | 10 | $63.47 | YES |
| 2 | TRX | TRON | $28,598,905,208 | $28,598,807,386 | 8 | $0.300849 | YES |
| 3 | WBT | WhiteBIT Coin | $17,591,838,788 | $7,116,418,927 | 16 | $60.01 | NO |
| 4 | ZEC | Zcash | $12,348,104,174 | $12,347,851,019 | 11 | $723.58 | YES |
| 5 | BTW | Bitway | $11,571,439,837 | $1,742,412,962 | 45 | $1.16 | NO |
| 6 | LEO | LEO Token | $8,962,221,260 | $8,367,477,718 | 13 | $9.10 | NO |
| 7 | XMR | Monero | $7,689,591,243 | $7,689,591,243 | 14 | $408.23 | NO (delisted 2024) |
| 8 | SUI | Sui | $6,692,743,937 | $2,770,155,859 | 32 | $0.669274 | YES |
| 9 | GRAM | Gram (prev. Toncoin) | $5,204,991,118 | $2,846,981,066 | 30 | $0.983687 | YES (GRAM/USDT; Toncoin renamed Gram 15 Jun 2026) |
| 10 | M | MemeCore | $4,541,038,610 | $1,921,548,163 | 43 | $0.834501 | NO |
| 11 | CRO | Cronos | $3,946,876,306 | $2,070,484,793 | 42 | $0.03984304 | NO (not found on Binance spot via public endpoint — verify) |
| 12 | ASTER | Aster | $3,913,162,816 | $1,292,950,852 | 58 | $0.50273 | YES |
| 13 | PIEVERSE | Pieverse | $3,898,714,906 | $1,071,171,920 | 67 | $3.90 | NO |
| 14 | PEARL | Pearl | $3,622,134,551 | $676,750,008 | 84 | $1.72 | NO |
| 15 | WLFI | World Liberty Financial | $3,556,253,560 | $1,165,364,266 | 63 | $0.03680555 | YES |
| 16 | CC | Canton | $2,984,166,895 | $2,984,166,895 | 25 | $0.074372 | NO |

Notes on Category 1:
- BTW: FDV is ~6.6x circulating mkt cap (only ~15% circulating, 10B max supply); heavy unlock schedule (next unlock 2 Dec 2026, ~101.6M BTW). FDV rank is real per CoinGecko but the float is thin.
- PIEVERSE: token launched 14 Nov 2025 (Binance Alpha); FDV $3.90B vs mkt cap $1.07B. Listed on Gate spot/futures per Gate's own wiki — usable for the Gate dataset despite no Binance spot.
- PEARL: Pearl network, Proof-of-Useful-Work L1; launched 27 Apr 2026; FDV ~5.4x mkt cap (only ~19% circulating).
- WLFI: included on FDV merit ($3.56B). It is the reference token for Category 2's window, not excluded by the task.
- GRAM: use symbol GRAM (Binance lists GRAM/USDT after the Jun 2026 rebrand; old ticker TON is gone).
- XMR / LEO / WBT have no Binance USDT spot pair, but Category 1 had no Binance requirement; Gate lists XMR perps. Coordinator to decide.

### Category 1 skips (coins that would have ranked, removed by the rules)

Already-in-dataset (by FDV order): BTC $1,201.09B, ETH $202.67B, XRP $94.19B, BNB $72.59B, SOL $45.65B, LINK $9.28B, DOGE $8.99B, ADA $6.64B, XLM $6.30B, UNI $4.26B, BCH $4.14B, NEAR $3.97B, LTC $3.44B, AVAX $3.10B, HBAR $2.68B.
Non-tradable (by FDV order): USDT $179.36B, USDC $69.25B, FIGR_HELOC $27.57B, FEUSD $8.89B, USDS $6.26B, USDE $4.96B, DAI $4.33B, XAUT $3.02B, USD1 $2.85B, RLUSD $2.82B, USDG $2.56B, USDY $2.37B, PYUSD $2.34B, USYC $2.17B, EURSAFO $2.11B, USDF $1.71B.

### Category 1 replacements (next in line if any of the 16 is dropped)

| Rank | Symbol | Name | FDV (USD) | Binance USDT spot |
|---:|:---:|---|---:|---|
| 17 | ONDO | Ondo | $2,854,674,373 | YES |
| 18 | SOON | SOON | $2,695,802,736 | NO |
| 19 | RAIN | Rain | $2,631,857,406 | NO |
| 20 | LIT | Lighter | $2,577,139,478 | NO |
| 21 | STABLE | Stable | $2,457,270,825 | NO |
| 22 | WLD | Worldcoin | $2,446,648,364 | YES |
| 23 | MNT | Mantle | $2,282,124,534 | NO |
| 24 | SHIB | Shiba Inu | $2,160,620,209 | YES |
| 25 | PUMP | Pump.fun | $2,110,342,193 | YES |
| 26 | OKB | OKB | $1,747,202,855 | NO |

## Category 2 — 20 highest gain, 1 Sep 2025 → 28 Nov 2026 (after exclusions)

Return = CoinGecko current price (27 Nov 2026 22:24 UTC) ÷ 1 Sep 2025 daily close − 1.
"Sep 1 close" is a single daily reference close per coin (selection only — no OHLCV series downloaded).
Baseline source per coin is shown; cross-checks from a second venue are in the notes where obtained.
Binance USDT-spot flags are from Binance public market-data endpoint `data-api.binance.vision` (`exchangeInfo`, TRADING status).

| Rank | Symbol | Name | Sep 1 2025 close (USD) | Price now (USD) | Return | Baseline source | Binance USDT spot |
|---:|:---:|---|---:|---:|---:|---|---|
| 1 | ZEC | Zcash | $40.4743 | $722.46 | **+1685%** | Yahoo Finance | YES |
| 2 | DIEM | Diem | $184.03 | $2,021.97 | **+999%** | Yahoo Finance | NO |
| 3 | VVV | Venice Token | $2.641 | $25.88 | **+880%** | KuCoin | NO |
| 4 | DRV | Derive | $0.04959 | $0.361697 | **+629%** | Gate.io | NO |
| 5 | BR | Bedrock | $0.0696 | $0.394461 | **+467%** | Gate.io | NO |
| 6 | JST | JUST | $0.035021 | $0.146427 | **+318%** | Yahoo Finance | YES |
| 7 | ARIA | Aria.AI | $0.10133 | $0.326332 | **+222%** | Gate.io | NO |
| 8 | Q | Quack AI | $0.009261 | $0.0260075 | **+181%** | Gate.io | NO |
| 9 | JELLYJELLY | Jelly-My-Jelly | $0.021701 | $0.0406871 | **+87%** | Yahoo Finance | NO |
| 10 | OZO | Ozone Chain | $0.133843 | $0.225099 | **+68%** | Yahoo Finance | NO |
| 11 | VELVET | Velvet | $0.068891 | $0.109722 | **+59%** | Yahoo Finance | NO |
| 12 | DASH | Dash | $22.50 | $35.53 | **+58%** | Gate.io | YES |
| 13 | XMR | Monero | $259.93 | $407.72 | **+57%** | Yahoo Finance | NO (delisted 2024) |
| 14 | HYPE | Hyperliquid | $43.127 | $63.41 | **+47%** | Gate.io | YES |
| 15 | WBT | WhiteBIT Coin | $42.1641 | $59.98 | **+42%** | Yahoo Finance | NO |
| 16 | RAIL | Railgun | $1.0461 | $1.45 | **+39%** | Yahoo Finance | NO |
| 17 | GEOD | Geodnet | $0.143183 | $0.191472 | **+34%** | Yahoo Finance | NO |
| 18 | QRL | Quantum Resistant Ledger | $0.692649 | $0.863472 | **+25%** | Yahoo Finance | NO |
| 19 | SN51 | Lium | $17.6923 | $21.64 | **+22%** | Yahoo Finance | NO |
| 20 | ELG | Escoin | $0.249691 | $0.289753 | **+16%** | Yahoo Finance | NO |

Notes on Category 2:
- Only 6 of the 20 have a Binance USDT spot pair (ZEC, JST, DASH, HYPE; plus replacements AWE, WIN, DUSK). The rest are Gate/DEX-native or listed elsewhere — the coordinator will check Gate perps; most of these (DRV, BR, ARIA, Q, VVV) are the reason Gate.io was used as a baseline source at all.
- Cross-checks (second venue, same day): ZEC Gate $39.85 → +1713%; VVV Coinbase $2.76 → +838%, Gate $2.634 → +883%, MEXC $2.631 → +884%; BR KuCoin $0.0695 → +468%; JST Gate $0.03505 → +318%; JELLYJELLY Gate $0.021736 → +87%; VELVET Gate $0.06912 → +59%; DASH Yahoo $22.71 → +56%; HYPE KuCoin $43.108 → +47%; GEOD Gate $0.14257 → +34%. All agree within a few points — the ranking is robust to venue choice.
- DIEM (+999%): Yahoo "Diem USD" matches CoinGecko's Diem; thin/small-cap token (mkt-cap rank 289) — verify before using.
- SN51: CoinGecko lists the coin as "Lium" (id `celium`), ticker SN51 (a Bittensor subnet token).
- This window (Sep 2025 → Nov 2026) is a bear window: nearly every large coin is down 35–89% (BTC −45%, ETH −62%, SOL −64% on the same Yahoo basis). The gainers are dominated by the Oct 2025 privacy rally (ZEC, XMR, DASH) plus 2026 AI/agent and restaking names.

### Category 2 skips (excluded-36 coins that would have ranked)

Only two genuinely rank: QNT +47% (would have been ~rank 14) and NEAR +30% (would have been ~rank 18). All other excluded-36 coins with a verifiable Sep 1 price are down 35–89% (BTC −45%, ETH −62%, BNB −35%, XRP −66%, SOL −64%, DOGE −73%, LINK −59%, ADA −82%, XLM −65%, BCH −62%, LTC −59%, AVAX −72%, HBAR −75%, AAVE −69%, DOT −82%, ETC −71%, RENDER −58%, ATOM −72%, INJ −49%, FIL −77%, FET −79%, STRK −74%, PENDLE −73%, OP −89%, AR −63%, THETA −82%, AXS −72%, SAND −87%, POLYX −79%). NOTE: Yahoo's ARB-USD series is a different asset ("ARbit", +9597%) — real Arbitrum is down ~15% in the window; it is NOT a skip.

### Category 2 replacements (next in line if any of the 20 is dropped)

| Rank | Symbol | Name | Sep 1 2025 close (USD) | Return | Baseline source | Binance USDT spot |
|---:|:---:|---|---:|---:|---|---|
| 21 | ICNT | Impossible Cloud Network Token | $0.256866 | +16% | Yahoo Finance | NO |
| 22 | AWE | AWE Network | $0.047644 | +11% | Yahoo Finance | YES |
| 23 | KOGE | KOGE (BNB48 Club Token) | $48.0025 | +7% | Yahoo Finance | NO |
| 24 | WIN | WINkLink | $0.000052 | +2% | Yahoo Finance (OKX cross-check $0.00005263 → +1%) | YES |
| 25 | DUSK | DUSK | $0.061361 | +2% | Yahoo Finance (Gate $0.06114 → +2%) | YES |

### Category 2 unresolved — could displace ranks ~7–20, verify from klines before finalising

These coins have no verifiable 1 Sep 2025 close from any free source tried (Yahoo 404, Gate/KuCoin/OKX/MEXC/Bitget/Coinbase/CoinEx empty or not listed, GeckoTerminal OHLCV now key-gated). They are NOT in the ranked 20, but the coordinator should check them against the downloaded klines — if any beats +16%, it displaces ELG and the tail shifts:
- CARDS (Collector Crypt): TGE 27–29 Aug 2025, trading live 30 Aug; CoinGecko ATL $0.0212 hit 18:58 UTC on 1 Sep 2025; price $0.1622 by 3 Sep. Implied return range +11% (if Sep 1 close ~$0.15) to +685% (if close = ATL $0.0212); most likely +180–450%. Highest-priority check.
- BC (BCGame Coin): traded since Dec 2024 (Raydium pool); 1y +305% (Nov 2025 price ~$0.0081). Sep 1 close unknown; could plausibly be +170–550%.
- RNT (Reental): Polygon pool since Oct 2023; 1y +90%. Sep 1 close unknown; ATH $33.06 (Apr 2026) vs $0.359 now suggests a possible redenomination/data issue — treat with caution.
- ANVL (Anvil): CoinGecko series shows ATH Jan 2025, but all current Ethereum pools for its contract were created in 2026 — possible contract migration; Sep 1 price not resolvable. Exclude unless the kline download has the old series.
- CC (Canton): bounded, likely NOT top 20 — ATL $0.059 (6 Dec 2025) and 1y −14% imply a Sep 1 price of ~$0.06–0.09, i.e. roughly −17% to +26%, most likely ~0% to +14% (below the +16% cut-off). No Sep 1 candle on Gate/KuCoin/OKX/Coinbase (listed later on those venues).

Also resolved as NOT gainers (for the record): PORTAL −1% (Gate $0.04011 / KuCoin $0.0399), GRAM ≈ −69% (TON ~$3.13 on 1 Sep → $0.984; Yahoo's TON-USD series is a different/stale asset — do not use), SKY −25% (Coinbase SKY-USD $0.07295 → $0.0545; Yahoo's SKY-USD series is Skycoin, a different asset), WLFI −84% (Coinbase $0.2272), PUMP −34% (Coinbase $0.003903), TRUMP −90%, SPX −75%, USELESS −57%, GRASS −48%, BAN −54% (Gate BAN = Banano, not Comedian).

### Category 2 excluded by rule (no Sep 1 baseline — launched after 1 Sep 2025)

PIEVERSE (launched 14 Nov 2025), PEARL (launched 27 Apr 2026), ASTER (launched 17 Sep 2025), UB (launched 12 Sep 2025), MOOLAH (ATL Dec 2025, likely launched ~Dec 2025), SPLD (ATH Feb 2026, likely launched early 2026), OZA (ATL May 2026, likely launched 2026), NIGHT (Midnight — no Sep 1 candle on Gate; mainnet later in 2025). SFTMX excluded separately as a data artefact: CoinGecko shows $2.44 now vs a ~$0.13 FTM-pegged history (1y +1832%) — inconsistent with the underlying Sonic staking token, likely a redenomination/unit change.

## Sources / limitations

- Category 1 source: CoinGecko public API `coins/markets` (FDV), read 28 Nov 2026 ~05:30 WIB (data timestamp 27 Nov 2026 22:24 UTC). FDV ranking re-sorted locally; non-tradable assets (stablecoins, gold, tokenised funds) excluded and listed as skips.
- Category 2: CoinGecko and CoinPaprika free tiers block historical data older than 365 days (CoinGecko `/history` and `/market_chart` returned 401 for 1 Sep 2025, ~453 days ago; CoinPaprika 402; CryptoCompare now requires an API key; GeckoTerminal OHLCV now requires an API key; CoinGecko coin page 403s the text fetcher). Fallback used, in order: (1) Yahoo Finance public chart API daily close for 1 Sep 2025 — but Yahoo's crypto list is old and full of ticker collisions, so EVERY Yahoo series was validated against the asset name in Yahoo's own metadata and cross-checked against a second venue where possible; colliding tickers found and rejected include STAC (StarterCoin), O (Childhoods End), AERO (Aerochain V2), M (MetaVerse-M), JUP (wrong Jupiter), ONE (BigONE Token), META (Metadium), ARB (ARbit), BR (BOHR), BAN (Banano), GRAM/TON (stale TON series), SKY (Skycoin). (2) Gate.io public `spot/candlesticks` (single day, `from`/`to` + `limit=1`). (3) KuCoin public `market/candles` (single day). (4) Coinbase Exchange public `candles` (single day). (5) MEXC public `klines` (single day, `limit=1`). No bulk/series OHLCV was downloaded anywhere — one daily reference close per coin only, for selection; the dataset kline download remains the coordinator's step. (Bybit public API returns 403 from this VM; OKX `history-candles` returned empty for pairs not listed on OKX spot; CoinEx 503s.)
- Category 2 universe: all coins in CoinGecko top 500 by market cap plus FDV top 100 (466 candidates after removing stablecoins / tokenised funds / gold). A coin that pumped Sep–Nov 2025 and then fell out of the top 500 by Nov 2026 could be missed; the 1y-change screen and the ATL/ATH-date checks were used to catch the main such cases (privacy names, VVV, DRV, BR).
- Prices are point-in-time snapshots; returns near the cut-off (ELG +16.0% vs ICNT +15.6%) are within venue noise (±1–2pp between Yahoo/Gate/KuCoin closes), so ranks 19–22 should be treated as a band, not an exact order.
- Binance spot flags are advisory: only 6 of the 20 gainers have a Binance USDT pair, because the window's winners are mostly non-Binance assets. The dataset is for Gate.io, so Gate listing is the check that matters — DRV, BR, ARIA, Q, VVV, HYPE, JST, ZEC, DASH all have Gate spot pairs (they were the baseline source for several), while XMR is delisted from both Binance and Gate spot (perps only, where listed).
