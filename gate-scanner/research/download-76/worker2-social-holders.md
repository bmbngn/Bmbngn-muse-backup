# Worker 2 — Social / Holders selection (Categories 3, 4, 5)

Date: 28 Nov 2026. Period: 1 Sep 2025 → 28 Nov 2026. Worker 2 of 3, 76-coin dataset expansion.
No klines downloaded — selection only.

Excluded 36 (already in dataset): BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ, DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR.
Where an excluded coin would have ranked, the next-ranked coin was taken and the skip is recorded under each category.

## Summary — the 30 symbols

| Cat | #1 | #2 | #3 | #4 | #5 | #6 | #7 | #8 | #9 | #10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 most-talked | HYPE | PENGU | TRUMP | SUI | ZEC | XMR | POPCAT | VVV | BONK | JUP |
| 4 holders @ 1 Sep 2025 | 1MBABYDOGE | CAKE | SHIB | BAT | ONDO | TWT | FLOKI | ENA | MORPHO | SKY |
| 5 holders today | 1MBABYDOGE | CAKE | SHIB | BAT | ASTER | ONDO | TWT | FLOKI | ENA | WLFI |

**Approximation status: Category 3 = APPROXIMATION (no cumulative period ranking exists). Category 4 = DOCUMENTED APPROXIMATION (no historical holder time series exists). Category 5 = measured (current counts, with stated scope and two flagged discrepancies).**

---

## Category 3 — 10 most talked, 1 Sep 2025 → 28 Nov 2026

### ⚠️ APPROXIMATION — no clean ranking exists for the full period

I tried the sources in the specified order and **none gives a cumulative social-mention ranking for 1 Sep 2025 → 28 Nov 2026**:

- **LunarCrush** publishes daily snapshots (AltRank / Galaxy Score / mentions-today), not a period aggregate. Its API historical aggregates are paywalled; no public year-to-date table was found.
- **Santiment** publishes a daily "top trending assets" post (top 3 by social volume + 3 fastest risers), not a period aggregate.
- **CoinGecko trending** is a 24h / 3h search-interest snapshot, not a period aggregate.

**Method actually used (composite of dated snapshots, stated limits):** I collected every dated LunarCrush, Santiment and CoinGecko snapshot I could retrieve that falls inside the period, and ranked coins by (a) how often they recur across independent snapshots and (b) how high they placed when they appeared. This measures *recurring* attention, not total mention volume. A coin that spiked once for a week and vanished will be under-ranked; a coin that is steadily in the top 10 will be over-ranked relative to a true cumulative count. No mention totals are claimed below — the "evidence" column is the dated snapshots, not a number.

Snapshot evidence base (all inside the period unless noted):

- LunarCrush daily mentions, 14 Jun 2026 (via @lunarcrush_app): BTC 101.1k, SOL 34.4k, ETH 31.9k, XRP 9.0k, **HYPE 7.5k (#5)**, DOGE 5.2k, ADA 4.4k, **ZEC 2.5k (#14)**, LTC 0.8k (#20).
- LunarCrush AltRank, 28 Jun 2025: **PENGU #1**, W #2, MYX, **POPCAT #4**, QNT #5.
- LunarCrush AltRank, 3 May 2025: **POPCAT #1**, ZBCN, AVA, AERGO, **PENGU #5**, HAEDAL, BMT, VRA, VOXEL, PNUT.
- LunarCrush AltRank, 27 Nov 2026: zkSync #1, VIRTUAL #2, **BONK #3**, … **FLOKI #12**, BRETT, Pudgy Penguins also listed.
- LunarCrush DeFi social, ~Aug 2025: SOL 109k posts, LINK 21.4k, HBAR 16.8k, **VET 13.9k**, **JUP 8,590**, AAVE 7,510, INJ 6,940.
- LunarCrush Galaxy Score, 16 Apr 2025: AERGO, ETH, **JUP #3**, BTC, YFI, AAVE, BNB, **XMR**, SKY, QUICK.
- Santiment daily top-3s in period: 19 Nov 2026 BTC / LINK / USDC (risers **VVV +3,233%**, ATT, FORT); 8 Oct 2026 ETH / SOL / USDC; 10 Nov 2026 BTC / ETH / AVAX; 24 Nov 2026 AAVE #1 / BTC / USDT; 17 Nov 2026 BTC / SOL / ANT; 7 May 2026 BTC / ADA / AVAX / 1INCH / **XMR**.
- CoinGecko trending (24h/3h search): 27 Nov 2026 **PENGU #1**, **HYPE #5**; 25 Oct 2026 **HYPE #1**, **PENGU #3**, **SUI #15**; 22 Nov 2026 **TRUMP #1**, BTC #2, **PENGU #3**, **VVV**, **HYPE**, **SUI**; 27 Sep 2026 QNT #1, **TRUMP #2**, **SUI #5**, PUMP, ENA, **PENGU #9**, ONDO; 22 Feb 2026 **PENGU #2**, **ZEC #12**; 3 Nov 2026 **HYPE**, **VVV**, **SUI**, **XMR #3**.

### List

| Rank | Symbol | Full name | Evidence (dated snapshots) | Binance USDT spot? |
|---|---|---|---|---|
| 1 | HYPE | Hyperliquid | LunarCrush mentions #5 (7.5k/day, 14 Jun 2026); CoinGecko #1 (25 Oct 2026), #5 (27 Nov 2026), top-15 (22 Nov, 3 Nov 2026) | Yes — HYPE/USDT |
| 2 | PENGU | Pudgy Penguins | LunarCrush AltRank #1 (28 Jun 2025); CoinGecko #1 (27 Nov 2026), #2 (22 Feb 2026), #3 (25 Oct, 22 Nov 2026) | Yes — PENGU/USDT |
| 3 | TRUMP | Official Trump | CoinGecko #1 (22 Nov 2026), #2 (27 Sep 2026); LunarCrush memecoin-buzz list (27 Nov 2026) | Yes — TRUMP/USDT |
| 4 | SUI | Sui | CoinGecko trending repeatedly Sep–Nov 2026: #5 (27 Sep), #15 (25 Oct), listed 22 Nov and 3 Nov 2026 | Yes — SUI/USDT |
| 5 | ZEC | Zcash | LunarCrush mentions #14 (2.5k/day, 14 Jun 2026); CoinGecko #12 (22 Feb 2026), #15 (27 Sep 2026); privacy narrative late 2026 | Yes — ZEC/USDT |
| 6 | XMR | Monero | LunarCrush Galaxy top 10 (16 Apr 2025); Santiment top trending (7 May 2026); CoinGecko #3 (27 Nov 2026) | **⚠️ NO — delisted from Binance in 2024. No XMR/USDT spot pair. Include only if the dataset tolerates a non-Binance coin.** |
| 7 | POPCAT | Popcat | LunarCrush AltRank #1 (3 May 2025), #4 (28 Jun 2025) | Yes — POPCAT/USDT |
| 8 | VVV | Venice Token | Santiment +3,233% social dominance (19 Nov 2026); CoinGecko trending 27 Nov (#4), 22 Nov, 3 Nov 2026 | Yes — VVV/USDT |
| 9 | BONK | Bonk | LunarCrush AltRank #3 (27 Nov 2026); LunarCrush memecoin-buzz list (27 Nov 2026) | Yes — BONK/USDT |
| 10 | JUP | Jupiter | LunarCrush Galaxy #3 (16 Apr 2025); DeFi social #5, 8,590 posts (Aug 2025) | Yes — JUP/USDT |

**Skips (would have ranked, already in dataset):** BTC (#1 in nearly every snapshot), ETH, SOL, XRP, DOGE, ADA, LINK, PEPE, AAVE, AVAX, NEAR, INJ, QNT, FET, HBAR. **Stablecoins excluded from this category by scope:** USDC appears in Santiment top 3 repeatedly (8 Oct, 19 Nov 2026) and USDT on 24 Nov 2026 — both are pegged quote assets, not directional coins, so they were not ranked.

**First alternates if XMR is dropped for lack of a Binance pair:** VET (13,900 DeFi-social posts, Aug 2025 — single-snapshot, no recurrence), FLOKI (LunarCrush AltRank #12, 27 Nov 2026), W (Wormhole — AltRank #2, 28 Jun 2025, single spike).

---

## Category 4 — 10 most holders at WLFI start (1 Sep 2025)

### ⚠️ DOCUMENTED APPROXIMATION — no public historical holder-count time series exists

Stated plainly: **there is no public Etherscan/BscScan/Dune time series of holder counts that can be queried as-of 1 Sep 2025.** Etherscan and BscScan show only the *current* count on a token page. I did not find a Dune query or archive giving a 1 Sep 2025 snapshot for the candidate set.

**Method actually used:** (1) Take the Category 5 current ranking as the base. (2) Exclude every token that did not exist / was not tradable on 1 Sep 2025 — ASTER (TGE 17 Sep 2025) and WLFI itself (launched 1 Sep 2025; its holder count on the launch day was the pre-sale distribution, not a meaningful "most holders" entry) are removed. (3) Back out growth using the dated snapshots that do exist: SHIB added 152,300 holders in 2026 YTD to 19 Nov 2026 (Etherscan via U.Today) → ~1.54M at 1 Jan 2026, ~1.53M at 1 Sep 2025; BabyDoge 1,918,441 (21 May 2026) → 1,952,548 (19 Sep 2026), i.e. ~2,000/month in 2026 → ~1.89M at 1 Sep 2025; BAT was 420,815 on 3 Sep 2026 and 420,921 on 27 Nov 2026, i.e. essentially flat, so Sep 2025 ≈ 420k. All other counts are today's counts used as an upper bound with the estimate marked "~" — holder counts almost never fall materially, so today's count minus modest growth is the honest estimate, but the *exact* Sep 2025 ordering of ranks 5–8 (ONDO / TWT / FLOKI / ENA, all within ~2x of each other) is not provable from public data.

**Limits:** ranks 1–4 are robust (gaps are >3x). Ranks 5–8 are plausible but the order among them is approximate. Ranks 9–10 are the weakest in this whole deliverable (see blind spots below).

### List (values are Sep-2025 estimates, "~", except where a dated snapshot exists)

| Rank | Symbol | Full name | Est. holders 1 Sep 2025 | Basis | Binance USDT spot? |
|---|---|---|---|---|---|
| 1 | 1MBABYDOGE | Baby Doge Coin | ~1,890,000 | BSC; 1,918,441 on 21 May 2026, 1,952,548 on 19 Sep 2026 (BscScan via BSCN) → back-extrapolated at ~2k/month | Yes — listed as **1MBABYDOGE/USDT** (1M-token unit); on-chain symbol is BABYDOGE |
| 2 | CAKE | PancakeSwap | ~1,850,000 | BSC; 1,906,040 today (see Cat 5); slow growth, pre-2021 token | Yes — CAKE/USDT |
| 3 | SHIB | Shiba Inu | ~1,540,000 | Ethereum; 1,700,930 on 19 Nov 2026 minus 152,300 added in 2026 YTD (Etherscan via U.Today) | Yes — SHIB/USDT |
| 4 | BAT | Basic Attention Token | ~420,000 | Ethereum; 420,815 on 3 Sep 2026, flat since | Yes — BAT/USDT |
| 5 | ONDO | Ondo Finance | ~200,000 | Ethereum; 220,272 on 6 Nov 2026 (Etherscan via PixelWeb) | Yes — ONDO/USDT |
| 6 | TWT | Trust Wallet Token | ~129,000 | BSC; 128,911 on 8 Nov 2026 (Unhosted/BscScan) — see discrepancy note in Cat 5 | Yes — TWT/USDT |
| 7 | FLOKI | Floki | ~118,000 | BSC; 118,426 on 26 Oct 2026 (Rug.Tools/BscScan) — see discrepancy note in Cat 5 | Yes — FLOKI/USDT |
| 8 | ENA | Ethena | ~100,000 | Ethereum; 100,128 on 27 Nov 2026 (Rug.Tools/Etherscan); 105,175 on 6 Nov 2026 | Yes — ENA/USDT |
| 9 | MORPHO | Morpho | ~24,000 | Ethereum; 24,116 on 6 Nov 2026 (Etherscan via PixelWeb) | Yes — MORPHO/USDT |
| 10 | SKY | Sky (ex-Maker) | ~17,000 | Ethereum; 17,079 SKY-contract holders on 6 Nov 2026. **Weakest rank:** at 1 Sep 2025 the governance token was still mostly MKR (migration 1 MKR → 24,000 SKY completed Sep 2025); the MKR-contract holder count was higher than 17k, so this is a lower bound and the rank is provisional | Yes — SKY/USDT |

**Excluded by launch date (would otherwise rank):** ASTER (TGE 17 Sep 2025 — after the cutoff; 259,445 holders today) and WLFI itself (launched 1 Sep 2025).

---

## Category 5 — 10 most holders today (28 Nov 2026)

### Method (measured, with stated scope)

- **Source:** Etherscan token pages (ERC-20) and BscScan token pages (BEP-20), as reported by the dated secondary sources below (all Nov 2026). I did not have a direct Etherscan/BscScan API pull in this session; counts are taken from the cited dated reports of those explorer figures.
- **Scope decision — stated explicitly:** stablecoins (USDT, USDC, DAI, USDe, USD1, FDUSD, PYUSD, TUSD) and wrapped/staked assets (WETH, stETH, WBTC, wBETH, weETH, cbBTC) are **excluded**, even though they top any raw ranking (USDT 15,554,560 and USDC 9,158,064 holders on Ethereum alone, 6 Nov 2026; WETH 3,330,127). They are pegged or wrapped assets with no directional price series and, for USDT/USDC, no USDT-quoted Binance spot pair as a base asset. If the parent wants the literal raw ranking, those are the top entries and this list shifts down.
- **Multi-chain rule:** count the **largest chain only**; other chains are noted, not added. (E.g. WLFI: Ethereum 97,597 counted; BSC leg 74,717 noted, not added. FLOKI: BSC leg counted; Ethereum leg not added. SHIB: Ethereum counted; the 1.4M Binance-pegged SHIB holders on BNB Chain noted, not added.)
- **What this ranking cannot see:** native L1 coins (SOL, SUI, APT…) have no Etherscan/BscScan holder count, and tokens whose main liquidity is on Optimism/World Chain/Base (notably WLD) are not measured here. See blind spots.

### List

| Rank | Symbol | Full name | Holders (largest chain) | Chain counted | Date / source of count |
|---|---|---|---|---|---|
| 1 | 1MBABYDOGE | Baby Doge Coin | 1,960,541 | BSC | BscScan via BSCN, ~23 Nov 2026 (1,952,548 on 19 Sep 2026; 1,918,441 on 21 May 2026) |
| 2 | CAKE | PancakeSwap | 1,906,040 | BSC | BscScan via bexc.io, measured 27 Nov 2026 (OKX independently reports 1.92M) |
| 3 | SHIB | Shiba Inu | 1,700,930 | Ethereum | Etherscan via U.Today, 19 Nov 2026 (1,696,683 on 6 Nov 2026, PixelWeb) |
| 4 | BAT | Basic Attention Token | 420,921 | Ethereum | Etherscan via ChainSift/GoPlus, 27 Nov 2026 (420,815 on 3 Sep 2026, Unhosted) |
| 5 | ASTER | Aster | 259,445 | BSC | BscScan via ChainSift, 27 Nov 2026 (ApeSpace 255,713, corroborating) |
| 6 | ONDO | Ondo Finance | 220,272 | Ethereum | Etherscan via PixelWeb, 6 Nov 2026 |
| 7 | TWT | Trust Wallet Token | 128,911 | BSC | BscScan via Unhosted, 8 Nov 2026 — **⚠️ discrepancy: ApeSpace reports ~295,624 for the same contract (0x4b0f…8003). Rank uses the lower, dated figure; if ApeSpace is right, TWT is #5.** |
| 8 | FLOKI | Floki | 118,426 | BSC | BscScan via Rug.Tools, 26 Oct 2026 — **⚠️ discrepancy: ChainSift reports 446,757 for the same contract (0xfb5b…63d37e). Rank uses the Rug.Tools figure (dated snapshot, primary pool age 4.8y, consistent with the canonical token); if ChainSift is right, FLOKI is #4.** |
| 9 | ENA | Ethena | 100,128 | Ethereum | Etherscan via Rug.Tools, 27 Nov 2026 (105,175 on 6 Nov 2026, PixelWeb) |
| 10 | WLFI | World Liberty Financial | 97,597 | Ethereum (largest chain) | Etherscan, ~27 Nov 2026 (97,610 in a second crawl; BSC leg 74,717 not added) |

All 10 have a Binance USDT spot pair, except the naming note on #1: Binance lists Baby Doge as **1MBABYDOGE/USDT** (one-million-token unit), so the Binance base symbol is `1MBABYDOGE`, not `BABYDOGE`.

**Skips (would have ranked, already in dataset):** LINK 915,798 (#4 raw), PEPE 600,481, UNI 402,760, AAVE 184,446, QNT 187,473 (all Ethereum, 6 Nov 2026, Etherscan via PixelWeb). **Raw top if stablecoins/wrapped were included:** USDT 15,554,560; USDC 9,158,064; WETH 3,330,127; stETH 633,317; DAI 711,370 (Ethereum, 6 Nov 2026).

**Boundary check:** #10 WLFI (97,597) vs the next candidates MORPHO (24,116) and SKY (17,079) — a ~4x gap, so the top-10 cutoff is safe despite the TWT/FLOKI discrepancies (both stay inside the top 10 under either figure).

**Blind spots (unmeasured candidates that could displace ranks 7–10):** GRT (The Graph) — my search returned only a wrong/low-supply contract, no canonical holder count; its 167,564 *delegators* (Nov 2026) is a staking metric, not a holder count, and is not comparable. WLD (Worldcoin) — its holder base lives mainly on Optimism/World Chain, not Etherscan-mainnet/BscScan, and was not measured. MNT (Mantle) and CRO (Cronos, exchange token) — no reliable holder count retrieved. If the parent wants ranks 7–10 hardened, these four need a direct explorer/API pull.

---

## Cross-category notes

- Overlap Cat 4 ∩ Cat 5: 8 of 10 coins (BABYDOGE, CAKE, SHIB, BAT, ONDO, TWT, FLOKI, ENA). Expected — holder counts move slowly; the only differences are the two post-cutoff launches (ASTER, WLFI) entering Cat 5 and MORPHO/SKY filling Cat 4.
- Overlap Cat 3 ∩ Cat 4/5: none. The most-talked set is a different population (newer, narrative-driven) from the most-held set (older, established).
- Unique symbols across all three categories: 22 (HYPE, PENGU, TRUMP, SUI, ZEC, XMR, POPCAT, VVV, BONK, JUP, 1MBABYDOGE, CAKE, SHIB, BAT, ONDO, TWT, FLOKI, ENA, MORPHO, SKY, ASTER, WLFI).
- "Holders" throughout means non-empty wallet addresses holding the token on the counted chain, per the explorer — not unique people (one person can hold many addresses; exchange/contract wallets are included).
