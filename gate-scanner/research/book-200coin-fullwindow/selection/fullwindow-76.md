# Full-window selection: 76 NEW coins with full 1000-day history

**Date:** 2026-11-28 (all fetches UTC; WIB = UTC+7). **Worker:** SELECTION (step 1–2 only).
**Window:** 2024-03-01 → 2026-11-27 (1000 days; hard gate: first 15m bar on/before 2024-03-03).
**Status:** FINAL — 76/76 selected, all verified. No padding was needed: the eligible pool is 106 coins.

## 0. Result at a glance

| Category | n | Coins |
|---|---:|---|
| 1. Top FDV | 16 | DEXE, NMR, EGLD, ARKM, QTUM, DYDX, GAS, FTT, CELO, TFUEL, ACH, ORDI, MINA, KSM, EDU, DGB |
| 2. Highest gain, 1000d | 20 | XNO, ADX, PHA, STEEM, QKC, PUNDIX, ONG, ARK, KNC, T, ONT, MTL, TRB, PEOPLE, ARPA, POWR, PORTO, MBL, LAZIO, ALPINE |
| 3. Most talked | 3 | HIVE, LUNA, BAND |
| 4. Most holders at window start | 10 | MEME, JOE, ZIL, TKO, ILV, XAI, ALT, BLUR, WOO, ALICE |
| 5. Most holders today | 10 | AI, OGN, QI, AUDIO, SPELL, CYBER, SKL, RLC, COTI, UMA |
| 6. Seeded random (seed 20261128) | 10 | DYM, ASTR, API3, MOVR, CELR, RAD, MANTA, GLMR, ACE, SC |
| Reserve fill (random walk, for Cat 3 shortfall) | 7 | BEL, FLUX, IOTX, LSK, 1000SATS, CTSI, FLOW |
| **Total** | **76** | |

Machine-readable: `fullwindow-76.json` (symbol, pair, category, first_bar_date, evidence per coin).
Work files: `selection/work/` (see §9).

## 1. Cross-check: the 124 full-window coins in the existing 200

Recomputed independently from `~/workspace/gate-scanner/research/data/{coinlower}_klines15/`
(first zip's first row, last zip's last row; ms/µs normalised). **Result: exactly 124 full,
76 partial — identical to the coordinator's count, zero discrepancies.** The 124:

1INCH, AAVE, ADA, ALGO, AMP, ANKR, APE, APT, AR, ARB, ASR, ATM, ATOM, AVA, AVAX, AXL,
AXS, BAT, BCH, BEAMX, BNB, BNT, BONK, BTC, BTTC, C98, CAKE, CFX, CHZ, COMP, CRV, CVC,
CVX, DASH, DCR, DIA, DODO, DOGE, DOT, DUSK, ENJ, ENS, ETC, ETH, FET, FIL, FLOKI, GALA,
GLM, GMT, GMX, GNO, GRT, GTC, HBAR, HOT, ICP, ID, IMX, INJ, IOTA, JASMY, JST, JTO, JUP,
LDO, LINK, LPT, LTC, LUNC, MAGIC, MANA, MAV, NEAR, NEO, NEXO, OG, ONE, OP, PENDLE,
PEPE, POLYX, PORTAL, PROM, PYTH, QNT, RAY, REQ, RIF, RSR, RUNE, SAND, SEI, SFP, SHIB,
SLP, SNX, SOL, STRK, STX, SUI, SUN, SUPER, SUSHI, SYN, THETA, TIA, TLM, TRX, TWT, UNI,
VET, WIN, WLD, XEC, XLM, XRP, XTZ, XVG, XVS, YFI, ZEC, ZEN, ZRX.

The 76 partial (for reference — none re-selected): 1000CHEEMS, 1MBABYDOGE, 2Z, A, AERO,
AIGENSYN, AIXBT, ALLO, ANIME, ASTER, AT, AWE, BANANAS31, BANK, BMT, BROCCOLI714, CFG,
CGPT, CHIP, EIGEN, ENA, ESP, ETHFI, FF, FORM, GENIUS, GPS, HAEDAL, HYPE, IO, KAIA, KAT,
KITE, KMNO, LISTA, MEGA, MET, MITO, MORPHO, MUBARAK, NIGHT, ONDO, OPG, ORCA, PARTI,
PENGU, PLUME, PNUT, POL, PUMP, RE, RED, RENDER, REZ, S, SAHARA, SENT, SKY, SOMI, SPK,
SXT, SYRUP, TAO, TRUMP, TURBO, TUT, VIRTUAL, W, WCT, WIF, WLFI, XPL, ZAMA, ZBT, ZK, ZRO.
(Note RENDER and TAO are partial: their Binance USDT pairs list after 2024-03-03.)

## 2. Eligible pool construction (106 coins)

Step 1 — live pair enumeration. `data-api.binance.vision/api/v3/exchangeInfo`
(`api.binance.com` is 451 geo-blocked from this VM, as before; Vision works):
**531 USDT spot pairs in TRADING status**, 2026-11-28 ~11:23 UTC
(`work/binance_trading_usdt_bases.json`; non-ASCII bases: 币安人生, 牛来 — excluded as before).

Step 2 — full-history gate. First 1d bar from the prior worker's same-day Vision klines
fetch (`book-200coin-1000day/universe/work/cat2_returns.json`, 531/531 pairs, fetched
2026-11-28 ~06:44 UTC): **238 pairs have first_date 2024-03-03 with 1000 bars to
2026-11-27**. The other 293 pairs list later.

Step 3 — exclude the existing 200. 238 − 124 already-in-200 = **114 candidates**.

Step 4 — stable/pegged/wrapped exclusions among the 114 (8): EUR, FDUSD (stablecoins),
PAXG (gold-pegged), TUSD, USDC, USTC (stablecoins), WBETH, WBTC (wrapped/staked).
No tokenised-stock/ETF base survives to this step (the "B" family all list after Mar 2024
or are already in the 200); no RWA-platform governance token is in the 114 (ONDO is
already in the 200; CFG lists 2026). **Eligible pool = 106.**

The 106 (alphabetical): 1000SATS, ACE, ACH, ACM, ADX, AGLD, AI, ALICE, ALPINE, ALT,
API3, ARK, ARKM, ARPA, ASTR, AUCTION, AUDIO, BAND, BAR, BEL, BICO, BLUR, CELO, CELR,
CHR, CITY, CKB, COTI, CTK, CTSI, CYBER, DEXE, DGB, DYDX, DYM, EDU, EGLD, FIDA, FLOW,
FLUX, FTT, GAS, GLMR, GNS, HIVE, ILV, IOST, IOTX, IQ, JOE, JUV, KAVA, KNC, KSM, LAZIO,
LQTY, LSK, LUNA, MANTA, MASK, MBL, MEME, MINA, MOVR, MTL, NMR, OGN, ONG, ONT, ORDI,
OSMO, PEOPLE, PHA, PIXEL, PORTO, POWR, PSG, PUNDIX, QI, QKC, QTUM, RAD, RARE, RLC,
RONIN, ROSE, RPL, RVN, SANTOS, SC, SKL, SPELL, SSV, STEEM, T, TFUEL, TKO, TRB, UMA,
VTHO, WAXP, WOO, XAI, XNO, YGG, ZIL.

Excluded-counts summary: 531 TRADING bases → 238 full-history → 114 not in the 200 →
106 after stable/wrapped exclusions. 293 bases fail the history gate; 124 full-history
coins are already in the 200.

## 3. Cat 1 — Top FDV (16)

Source: CoinGecko `coins/markets` by id for **all 106 eligible coins**
(`work/cg_eligible_markets.json`, fetched 2026-11-28 ~11:25 UTC; ids resolved from the
full CG list with manual collision resolution — `work/cg_idmap_eligible.json`; all 106
rows returned, no symbol mismatches except GNS whose CG symbol is `gains`).
Re-sorted locally by `fully_diluted_valuation`.

Method note / deviation from the prior top-500-only walk: the bear market has pushed
most of the pool below CG mcap rank 500 (BLUR 736, FLOW 657, KAVA 549, …), and FDV
does not follow mcap rank — ACH (FDV $54.8M) sits below mcap-500 yet inside the top 16
by FDV. Restricting to the top 500 would have missed it. Fetching FDV for the whole
106-coin pool is the correct ranking here and is what was done.

| # | Coin | FDV ($M) | CG mcap rank | Note |
|---:|---|---:|---:|---|
| 1 | DEXE | 101.38 | 480 | |
| 2 | NMR | 74.80 | 379 | |
| 3 | EGLD | 69.66 | 311 | |
| 4 | ARKM | 68.73 | 381 | |
| 5 | QTUM | 66.75 | 325 | |
| 6 | DYDX | 65.63 | 355 | |
| 7 | GAS | 61.11 | 341 | |
| 8 | FTT | 60.46 | — | FTX token (bankrupt exchange). TRADING on Binance, plain crypto by the exclusion rules — kept, flagged. CG reports mcap 0.0 / no rank for FTT (data quirk); FDV is reported and used. |
| 9 | CELO | 58.59 | 492 | |
| 10 | TFUEL | 54.99 | 364 | |
| 11 | ACH | 54.79 | — | Alchemy Pay. CG reports mcap 0.0 / no rank (glitch, same as FTT); FDV $54.79M is consistent with price × total supply. Kept, flagged. |
| 12 | ORDI | 53.58 | 367 | |
| 13 | MINA | 52.08 | 371 | |
| 14 | KSM | 48.27 | 397 | |
| 15 | EDU | 47.54 | 452 | |
| 16 | DGB | 45.93 | 413 | |

Reserves (FDV order): ONG $43.75M (rank 607), VTHO $43.60M (430), ROSE $43.24M (496),
T $43.06M (432), ALT $42.70M (511), CKB $41.05M (458).

## 4. Cat 2 — Highest gain over the 1000-day window (20)

Method: same as the 100-new selection — Binance daily klines via Vision, return =
last close ÷ first close − 1 over 2024-03-03 → 2026-11-27, from the prior worker's
same-day 531-pair fetch (`cat2_returns.json`). Restricted to the eligible pool, so
every return here is a true 1000-day return (first bar 2024-03-03, 1000 bars).

**The bear-window caveat is now absolute: median eligible-pool return is −94.3%,
ZERO of the 106 coins is positive over the window, best is NMR −78.7%, worst DYM
−99.81%.** Every positive 1000-day coin is already in the 200 (ZEC, JST, TRX, …).
Cat 2 is therefore a "least-bad losers" list, stated plainly; no positive-only filter
was applied because it would leave the category empty.

| # | Coin | Return | # | Coin | Return |
|---:|---|---:|---:|---|---:|
| 1 | XNO | −80.48% | 11 | ONT | −88.53% |
| 2 | ADX | −81.73% | 12 | MTL | −88.66% |
| 3 | PHA | −82.66% | 13 | TRB | −88.81% |
| 4 | STEEM | −84.67% | 14 | PEOPLE | −89.29% |
| 5 | QKC | −84.92% | 15 | ARPA | −89.30% |
| 6 | PUNDIX | −86.18% | 16 | POWR | −89.40% |
| 7 | ONG | −86.35% | 17 | PORTO | −89.51% |
| 8 | ARK | −86.47% | 18 | MBL | −89.78% |
| 9 | KNC | −88.00% | 19 | LAZIO | −89.89% |
| 10 | T | −88.51% | 20 | ALPINE | −89.94% |

Skipped above the cut (claimed by Cat 1, precedence Cat 1 → Cat 6): NMR (−78.71%),
DGB (−82.08%), DEXE (−83.49%), QTUM (−84.66%), GAS (−86.74%), ACH (−87.05%).
Next reserves: BEL −90.37%, AUCTION −90.63%, RAD −91.08%, VTHO −91.19%.

## 5. Cat 3 — Most talked in the window (3 of 10 — SHORTFALL)

**DOCUMENTED APPROXIMATION** (same as the 76-report and 100-new report): no source
publishes a cumulative mention ranking for a 1000-day window. Reused the prior
worker's tally (`cat3_tally.json`, 25 dated snapshots 2024-10-23 → 2026-11-24:
LunarCrush Galaxy/AltRank/daily-mentions top-10s and Santiment trending top-6/top-3s
plus one Mudrex Nov-2026 roundup). Score: rank 1 = 10 pts … rank 10 = 1 pt per
snapshot; ties by appearances, then earlier first snapshot. Restricted to the
eligible pool.

**Only 3 eligible coins score at all:** HIVE 3 pts (1 appearance), LUNA 2 pts (1),
BAND 1 pt (1). Every other snapshot entry is already in the 200 (BTC/ETH/SOL/AAVE/
DOGE/XRP/…), lists after Mar 2024, or has no Binance USDT pair. **Shortfall: 7.**
Per the brief, the 7 are filled from the seeded-random reserve walk (§8); they are
labelled `random-seed-20261128` with a reserve-fill note in the JSON. No snapshot
was invented and no score was fabricated to fill the category.

## 6. Cat 4 — Most holders at window start (10) & Cat 5 — Most holders today (10)

**DOCUMENTED APPROXIMATION for Cat 4** (same as before): no public historical
holder-count series exists. Method: today's holder counts (largest chain only) among
tokens with first bar ≤ 2024-03-03. Ranks are today's order among old tokens, not a
true Mar-2024 order.

**Collapse note (new, forced by the full-history gate):** in the prior selections
Cat 4 and Cat 5 differed because Cat 5 included coins listed after window start.
Here both categories are measured on the same eligible pool with the same
"today's counts" data, so they are the same ranking. Cat 4 takes ranks 1–10,
Cat 5 takes ranks 11–20 of that one ranking. This is stated, not hidden.

Measurement: merged two same-day sources — the prior worker's measurements
(2026-11-28 ~06:30 UTC: Etherscan token pages for ETH legs, GoPlus single-address
calls for BSC/other-EVM legs) plus 18 fresh GoPlus singles + 3 fresh Etherscan pages
measured by this worker (2026-11-28 ~11:20–11:28 UTC). 73 of 106 eligible coins have
at least one measured leg; 33 are unmeasurable by this method (see §7).
`work/holders_merged_final.json`, `work/holders_ranked.json`.

| Rank | Coin | Holders | Chain | Category | Note |
|---:|---|---:|---|---|---|
| 1 | MEME | 737,390 | ETH | Cat 4 | Fresh Etherscan, confirmed twice (737,390 both fetches). Memecoin's airdrop-era holder base. |
| 2 | JOE | 151,356 | Avalanche | Cat 4 | Fresh GoPlus; also 52,558 BSC, 52,011 Arbitrum. |
| 3 | ZIL | 59,302 | BSC | Cat 4 | ⚠️ Binance-pegged BSC leg; native Zilliqa unmeasurable — same caveat as ONE in the 100-new report. |
| 4 | TKO | 53,597 | BSC | Cat 4 | |
| 5 | ILV | 53,150 | ETH | Cat 4 | |
| 6 | XAI | 52,247 | Arbitrum | Cat 4 | Fresh GoPlus. |
| 7 | ALT | 52,184 | ETH | Cat 4 | |
| 8 | BLUR | 51,367 | ETH | Cat 4 | |
| 9 | WOO | 49,807 | Arbitrum | Cat 4 | |
| 10 | ALICE | 46,187 | BSC | Cat 4 | (POWR 49,661 skipped — Cat 2; DEXE 48,386 skipped — Cat 1) |
| 11 | AI | 46,117 | BSC | Cat 5 | Fresh GoPlus. |
| 12 | OGN | 42,941 | ETH | Cat 5 | |
| 13 | QI | 39,603 | Avalanche | Cat 5 | Fresh GoPlus. |
| 14 | AUDIO | 38,130 | ETH | Cat 5 | |
| 15 | SPELL | 36,655 | ETH | Cat 5 | |
| 16 | CYBER | 30,174 | BSC | Cat 5 | (NMR/ARKM/ACH skipped — Cat 1; PHA skipped — Cat 2; BAND skipped — Cat 3; FTT skipped — Cat 1) |
| 17 | SKL | 29,923 | ETH | Cat 5 | |
| 18 | RLC | 27,182 | ETH | Cat 5 | |
| 19 | COTI | 26,156 | ETH | Cat 5 | |
| 20 | UMA | 25,484 | ETH | Cat 5 | |

Next below the cut: IOTX 24,636 (ETH, fresh), API3 23,776, CELR 23,419, YGG 23,264,
GNS 20,486 (Polygon, fresh), ACE 19,318 (BSC, fresh).

## 7. Holder-measurement gaps (honest limitations)

33 of 106 eligible coins have NO measured leg. All are native-chain tokens whose home
chain has no holder-count source in this method, or whose chain is unsupported by
GoPlus/Etherscan-family explorers:

- Native L1/L2 chains, no EVM holder API used here: ARK, CKB, DGB, DYM, EGLD, FLOW,
  GAS, HIVE, KSM, LUNA, MINA, MOVR/GLMR (native gas tokens; the Base addresses CG lists
  are bridged representations, not counted), OSMO, QTUM, RVN, SC, STEEM, TFUEL, VTHO,
  XNO, ORDI (BRC-20), 1000SATS (BRC-20 unit token), RONIN (Ronin chain).
- Migrated off Ethereum (CG lists no EVM contract any more; the traded token is the
  migrated one, so legacy ERC20 legs were NOT counted): DYDX (dydx-chain/Cosmos),
  MTL (Metal L2), MBL (Ontology), CTK (no EVM platform listed).
- GoPlus unsupported chains (verified live, code 2022 "main chain is not supported"):
  Chiliz (88) — fan tokens ACM/BAR/CITY/JUV/PSG (their Base legs were measured: 4/2/1/2/298
  holders, negligible; their Chiliz home legs are unknown and could in principle reorder
  the holder ranking — flagged, not guessed); Celo (42220) — CELO unmeasurable (Celoscan
  blocks curl with 403).
- ONG/ONT: Ontology native; no EVM leg in CG platforms.

Consequence: the Cat 4/5 ranking is complete only over EVM-measurable coins. A hidden
large holder base (e.g. CELO on Celo, DYDX on dydx-chain, fan tokens on Chiliz) could
in principle displace a tail pick. The top of the ranking is robust (MEME's 737k and
JOE's 151k dwarf the gaps' plausible range except CELO/Chiliz, which are flagged).

## 8. Cat 6 — Seeded random (10) + reserve fill (7)

**Adaptation, documented:** the prior method defined the random universe as CoinGecko
top 300 by market cap. Here **CG top-300 ∩ eligible pool is EMPTY** — the
highest-ranked eligible coin is EGLD at mcap rank 311 (the 200-universe swallowed all
of the top 300). A top-300 universe would yield zero picks. The universe is therefore
defined as **the full eligible pool (106 coins) in market-cap-rank order** (CG ranks
from the ids fetch, 2026-11-28 ~11:25 UTC; the three rank-less coins — 1000SATS, ACH,
FTT, all CG mcap 0.0 / no rank — are ordered last by market cap desc, then symbol).
Seed `20261128`, Python `random.Random(20261128)` + `shuffle()`, walk in shuffled
order skipping Cat 1–5 claims. Full universe (mcap order) and full draw order:
`work/cat6_universe_draw.json`.

Draw order (first 50): MBL, JOE, GAS, FTT, ONG, ADX, DYM, KSM, ZIL, ARKM, ASTR, SPELL,
XAI, PEOPLE, API3, SKL, QI, KNC, MOVR, CELR, ONT, RAD, MANTA, OGN, TKO, GLMR, POWR,
ACE, CYBER, SC, AI, DGB, CELO, BEL, COTI, FLUX, IOTX, LSK, EGLD, 1000SATS, CTSI,
FLOW, MINA, SANTOS, TFUEL, PORTO, IQ, PSG, CHR, EDU.

Walk (skipping claimed): DYM (7), ASTR (11), API3 (15), MOVR (19), CELR (20), RAD (22),
MANTA (23), GLMR (26), ACE (28), SC (30) → **Cat 6 (10)**; continuing: BEL (34), FLUX
(36), IOTX (37), LSK (38), 1000SATS (40), CTSI (41), FLOW (42) → **reserve fill for
the Cat 3 shortfall (7)**.

Skips in the walk (draw position, reason): MBL/JOE/GAS/FTT/ONG/ADX/KSM/ZIL/ARKM/SPELL/
XAI/PEOPLE/SKL/QI/KNC/ONT/TKO/POWR/CYBER/AI/DGB/CELO/COTI/EGLD/MINA/TFUEL/PORTO/EDU —
claimed by Cats 1–5. No no-pair/BREAK skips: every eligible coin is TRADING by
construction.

## 9. Verification (all passed)

- [x] 76 coins, no duplicates, no overlap with the existing 200 (asserted in code).
- [x] Every pick is a TRADING USDT spot pair in live exchangeInfo (2026-11-28 ~11:23 UTC).
- [x] First-bar gate verified at file level, not just from a listing-date claim: for
      every pick, the Binance Vision **daily 15m zip for 2024-03-03** returns HTTP 200
      (`work/verify_daily_20240303.log`, 76/76, checked 2026-11-28 11:29 UTC), and the
      1d klines record first_date 2024-03-03 with 1000 bars to 2026-11-27.
- [x] Category counts sum to 76: 16 + 20 + 3 + 10 + 10 + 10 + 7 (reserve fill).
- [x] No stable / wrapped / pegged / gold / tokenised-stock / RWA-fund token in the list.
- [x] 1000SATS flagged: a BTC satoshi unit token (BRC-20 Ordinals), not a stablecoin;
      kept under the same logic as 1000CHEEMS in the prior selection.
- [x] FTT flagged: FTX token, bankrupt exchange, kept under the stated exclusion rules.

## 10. Work files

Under `~/workspace/gate-scanner/research/book-200coin-fullwindow/selection/`:

- `fullwindow-76.json` — the 76 + counts + method notes.
- `fullwindow-76.md` — this report.
- `work/recount-200.json` — independent first/last-15m-bar recount of the existing 200.
- `work/eligible_pool.json` — the 106-coin eligible pool.
- `work/binance_trading_usdt_bases.json`, `work/exchangeInfo.json` — live pair list.
- `work/cg_top500.json`, `work/cg_eligible_markets.json`, `work/cg_eligible_fdv.json`,
  `work/cg_idmap_eligible.json` — CoinGecko FDV/mcap data.
- `work/cat2_eligible_ranked.json` — 1000-day returns for the eligible pool.
- `work/cat3_eligible_ranked.json` — talk tally restricted to the eligible pool.
- `work/holders_merged_final.json`, `work/holders_ranked.json`,
  `work/holders_fresh_goplus.log`, `work/holders_fresh_eth.log` — holder measurements.
- `work/cat6_universe_draw.json` — random universe (mcap order) + full draw order.
- `work/verify_daily_20240303.log` — per-coin first-bar zip checks.
- `work/picks_draft.json`, `work/picks_by_cat.json`, `work/recount.py` — reconciliation.

## 11. Sources and fetch dates (2026-11-28, UTC)

- Binance Vision exchangeInfo: ~11:23. Binance Vision daily-15m-zip HEAD checks: 11:29.
- CoinGecko `coins/markets` (top 500 + by-id for the 106): ~11:10–11:25; `coins/{id}`
  detail (9 ids): ~11:15–11:20.
- Reused same-day prior-worker sources: `cat2_returns.json` (1d klines, 531 pairs, ~06:44),
  `cat3_tally.json` (25 snapshots, ~06:11), holder prior measurements (~06:30–06:44).
- Fresh holder measurements by this worker: GoPlus singles ~11:20, Etherscan pages ~11:28.
- No keys, no spending, no klines downloaded beyond first-bar existence checks.
- Did not touch `research/rwa-data/` or any other running work's files.
