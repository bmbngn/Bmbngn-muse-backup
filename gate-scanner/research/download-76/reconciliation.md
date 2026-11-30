# Reconciliation — 76-coin dataset expansion (download-ready list)

Repair worker. Date: 28 Nov 2026. Selection/repair only — **no klines downloaded**.
Inputs: `worker1-fdv-gainers.md/.json`, `worker2-social-holders.md/.json`, `worker3-random-binance.md/.json`.
Outputs: this file + `final-76.json` (76 entries, machine-readable).

**Result: all six categories filled to target — 16 / 20 / 10 / 10 / 10 / 10 = 76 unique coins.**
Every final coin has a verified Binance USDT spot pair in **TRADING** status
(`data-api.binance.vision` `exchangeInfo`; `api.binance.com` is geo-blocked with HTTP 451
from this VM, the vision host is the working equivalent).
Every final coin's Binance data start is recorded (first daily candle / monthly-zip probe):
full Sep-2024 coverage unless a listing date is stated.

## Method notes (what was actually verified, and how)

- **Pair check:** `GET https://data-api.binance.vision/api/v3/exchangeInfo?symbol={SYM}USDT`.
  200 + `status: TRADING` = pair exists and is downloadable. `-1121 Invalid symbol` = no pair.
  `status: BREAK` = pair exists but is halted/delisted — **treated as no pair** (XMR, LIT, BTT,
  BEAM, AUTO, PROS, MBOX, BSW, LRC, STORJ, ALPACA, DENT, OCEAN, GHST, FUN, ANT, REN, OXT).
- **History start:** first daily candle from `api/v3/klines?interval=1d&startTime=2024-01-01&limit=1`,
  cross-checked with HEAD probes of the monthly zip
  `data/spot/monthly/klines/{SYM}USDT/1h/{SYM}USDT-1h-YYYY-MM.zip`.
  "Full Sep-2024 data" below means the first candle is on/before 1 Jan 2024
  (i.e. the series predates the window) — Sep-2024 monthly zips were spot-probed
  (TRX, ZEC, POL, 1MBABYDOGE: 200).
- **Gainers:** returns computed from Binance daily klines themselves — 1 Sep 2025 close ÷
  27 Nov 2026 close — for **all 531 Binance USDT TRADING pairs** (347 with a 1 Sep 2025 candle;
  the rest listed after 1 Sep 2025 and are excluded from the gainers ranking, per worker 1's rule).
  Yahoo Finance chart API was then used as the worker-1 cross-check for the finalists:
  13 of 17 Yahoo-available finalists agree with Binance within 0.5pp; the other 4
  (PORTAL, SYN, BROCCOLI714, GMX) have no Yahoo series (404) and stand on Binance klines.
  One self-caught error during the scan: my first run used epoch 1764201600000 for
  "27 Nov" — that is **27 Nov 2025**, not 2026 (correct: 1795737600000). That run was
  discarded and re-run; the corrected scan reproduces worker 1 exactly
  (ZEC +1692%, JST +319%, DASH +57%).
- **FDV extension:** fresh CoinGecko `coins/markets?order=fdv_desc` pull, 28 Nov 2026
  (data timestamp 27 Nov 22:40 UTC, vs worker 1's 22:24 — same ordering), re-sorted by FDV,
  same exclusions (excluded-36, stablecoins, gold, tokenised funds).
- **Holders:** worker 2's Cat 4/5 ranking was **incomplete** (see §4) and was rebuilt with
  live holder counts: GoPlus `token_security` `holder_count` (contracts verified against
  CoinGecko `platforms`), spot-checked against Etherscan token pages
  (LPT 1,764,971; MANA 276,193 — GoPlus within ~1%), plus OKX/ApeSpace/Phantom where
  GoPlus returned nothing. Scope kept as worker 2's: largest chain only (ETH or BSC),
  stablecoins/wrapped excluded, native-L1 coins unmeasured.
- **Random reserve:** worker 3's shuffle reproduced exactly from the 171-coin universe in
  his file (`random.Random(20261128)`; first 20 draws match his file). Full reserve order
  from draw 21: GNO, KMNO, RSR, MX, ANVL, AERO, BC, CHZ, BSV, VVV, KCS, ICP, ALGO, DGAI,
  DASH, SNX, VET, DBR, ASTER, PROM, MON, HYPE, JTO, BEAM, KAS, …

## Final list (grouped by category)

### Category 1 — Top FDV (16)

| # | Symbol | FDV | Binance | Data start |
|---:|---|---|---|---|
| 1 | HYPE | $60.29B | TRADING | 2026-09-24 (Binance spot listing) |
| 2 | TRX | $28.59B | TRADING | full Sep-2024 |
| 3 | ZEC | $12.38B | TRADING | full Sep-2024 |
| 4 | SUI | $6.69B | TRADING | full Sep-2024 |
| 5 | ASTER | $3.91B | TRADING | 2025-10-06 |
| 6 | WLFI | $3.56B | TRADING | 2025-09-01 |
| 7 | ONDO | $2.86B | TRADING | 2025-04-11 (Binance series starts Apr 2025) |
| 8 | WLD | $2.45B | TRADING | full Sep-2024 |
| 9 | SHIB | $2.16B | TRADING | full Sep-2024 |
| 10 | PUMP | $2.11B | TRADING | 2025-09-11 |
| 11 | JUP | $1.69B | TRADING | 2024-01-31 |
| 12 | MORPHO | $1.63B | TRADING | 2025-10-03 |
| 13 | ENA | $1.56B | TRADING | 2024-04-02 |
| 14 | KITE | $1.39B | TRADING | 2025-11-03 |
| 15 | SKY | $1.24B | TRADING | 2025-09-17 |
| 16 | NIGHT | $1.20B | TRADING | 2026-03-11 |

### Category 2 — Top gainers, 1 Sep 2025 → 27 Nov 2026 (20)

Returns are Binance kline closes (Yahoo cross-check in brackets; "n/a" = no Yahoo series).
**Note the bear window: only 6 of the 20 are positive.** The "top 20" among Binance-paired
coins is mostly least-bad losers — that is what the data says, not a selection error.

| # | Symbol | Return | Data start |
|---:|---|---:|---|
| 1 | JST | +318.9% [+319.2%] | full Sep-2024 |
| 2 | DASH | +56.7% [+56.6%] | full Sep-2024 |
| 3 | AWE | +10.8% [+11.2%] | 2025-05-21 |
| 4 | WIN | +1.8% [+2.1%] | full Sep-2024 |
| 5 | DUSK | +1.6% [+2.1%] | full Sep-2024 |
| 6 | PORTAL | +0.2% [n/a; worker 1 Gate −1%] | 2024-02-29 |
| 7 | SYN | −2.6% [n/a] | full Sep-2024 |
| 8 | GPS | −4.7% [−4.7%] | 2025-03-04 |
| 9 | DODO | −6.2% [−6.3%] | full Sep-2024 |
| 10 | MUBARAK | −16.1% [−16.0%] | 2025-03-27 |
| 11 | LUNC | −23.2% [−23.4%] | full Sep-2024 |
| 12 | BANANAS31 | −24.3% [−24.2%] | 2025-03-27 |
| 13 | GNO | −31.8% [−32.0%] | full Sep-2024 |
| 14 | DCR | −34.5% [−34.1%] | full Sep-2024 |
| 15 | CAKE | −35.0% [−34.9%] | full Sep-2024 |
| 16 | SUN | −35.2% [−35.2%] | full Sep-2024 |
| 17 | RIF | −36.3% [−36.7%] | full Sep-2024 |
| 18 | BROCCOLI714 | −38.9% [n/a] | 2025-03-27 |
| 19 | ATM | −39.8% [−39.8%] | full Sep-2024 |
| 20 | GMX | −40.4% [n/a] | full Sep-2024 |

For the record, the Binance-paired ranking above this list is: ZEC +1691.7%, JST, DASH,
HYPE +47.8% (Gate 1-Sep close $43.127 → Binance 27-Nov close $63.72; Binance spot
listing 2026-09-24, so no Binance 1-Sep candle), QNT +46.0% and NEAR +29.6%
(both excluded-36), then AWE. ZEC/HYPE/TRX (−10.8%) are in the raw top 20 but are
claimed by Category 1 under precedence.

### Category 3 — Most talked (10)

| # | Symbol | Basis |
|---:|---|---|
| 1 | PENGU | LunarCrush AltRank #1 (28 Jun 2025); CoinGecko #1 (27 Nov 2026) |
| 2 | TRUMP | CoinGecko #1 (22 Nov 2026), #2 (27 Sep 2026) |
| 3 | VET | Worker-2 alternate #1 (13,900 DeFi-social posts, Aug 2025); replaces XMR |
| 4 | FLOKI | Worker-2 alternate #2 (AltRank #12, 27 Nov 2026); replaces POPCAT |
| 5 | W | Worker-2 alternate #3 (AltRank #2, 28 Jun 2025); replaces VVV |
| 6 | BONK | LunarCrush AltRank #3 (27 Nov 2026) |
| 7 | ZK | Backfill: AltRank #1 (27 Nov 2026) |
| 8 | VIRTUAL | Backfill: AltRank #2 (27 Nov 2026) |
| 9 | PNUT | Backfill: AltRank top-10 (3 May 2025) |
| 10 | HAEDAL | Backfill: AltRank top-10 (3 May 2025) |

All 10 Binance TRADING. First candles: PENGU 2024-12-17, TRUMP 2025-01-19, VET/FLOKI/
BONK full Sep-2024, W 2024-04-03, ZK 2024-06-17, VIRTUAL 2025-04-11, PNUT 2024-11-11,
HAEDAL 2025-05-21.

### Category 4 — Most holders at WLFI start, 1 Sep 2025 (10)

Order is by today's holder count (worker 2's documented proxy — no historical series exists;
all listed coins existed on 1 Sep 2025; ASTER/WLFI excluded by launch date in any case).

| # | Symbol | Holders (largest chain) | Chain |
|---:|---|---:|---|
| 1 | 1MBABYDOGE | ~1,963,980 (GoPlus) | BSC |
| 2 | LPT | 1,764,971 (Etherscan) | ETH |
| 3 | BAT | ~420,960 (GoPlus) | ETH |
| 4 | TWT | ~303,428 (GoPlus) | BSC |
| 5 | MANA | 276,193 (Etherscan) | ETH |
| 6 | COMP | ~221,109 (GoPlus) | ETH |
| 7 | ZRX | ~188,448 (GoPlus) | ETH |
| 8 | EIGEN | ~184,047 (GoPlus) | ETH |
| 9 | SFP | ~177,503 (GoPlus) | BSC |
| 10 | GRT | ~174,367 (GoPlus) | ETH |

First candles: 1MBABYDOGE 2024-09-16, EIGEN 2024-10-01, all others full Sep-2024.

### Category 5 — Most holders today, 28 Nov 2026 (10)

| # | Symbol | Holders (largest chain) | Chain |
|---:|---|---:|---|
| 1 | ENJ | ~151,308 (GoPlus) | ETH |
| 2 | SUSHI | ~122,223 (GoPlus) | ETH |
| 3 | 1INCH | ~111,929 (GoPlus) | ETH |
| 4 | HOT | ~110,604 (GoPlus; ApeSpace 110,497; OKX 110.48K) | ETH |
| 5 | CRV | ~102,881 (GoPlus) | ETH |
| 6 | ETHFI | ~93,459 (GoPlus) | ETH |
| 7 | CHZ | ~91,923 (GoPlus) | ETH |
| 8 | SNX | ~85,500–88,000 (OKX 88.03K; Phantom ETH leg 85,523) | ETH |
| 9 | XVS | ~78,845 (GoPlus) | BSC |
| 10 | ENS | ~66,495 (GoPlus) | ETH |

Next below the cut: ANKR 62,813, LDO 62,603. First candles: ETHFI 2024-03-18,
all others full Sep-2024.

### Category 6 — Random (10, draw order)

| # | Symbol | Draw | Data start |
|---:|---|---|---|
| 1 | 2Z | 5 | 2025-10-02 |
| 2 | S | 8 | 2025-01-16 |
| 3 | POL | 9 | 2024-09-13 (Sep-2024 zip exists, partial month) |
| 4 | PYTH | 13 | 2024-02-02 |
| 5 | NEO | reserve 20 | full Sep-2024 |
| 6 | KMNO | reserve 22 | 2025-05-06 |
| 7 | RSR | reserve 23 | full Sep-2024 |
| 8 | AERO | reserve 26 | 2026-07-17 |
| 9 | ICP | reserve 32 | full Sep-2024 |
| 10 | ALGO | reserve 33 | full Sep-2024 |

Seed 20261128, universe 171 coins (worker 3). AERO note: the universe contains two
AERO tickers (Aerodrome Finance, mkt-cap rank 123; Aero, rank 259); Binance AEROUSDT
is Aerodrome Finance.

## Job 1 — FDV repair (Category 1)

Worker 1's 16, re-checked 28 Nov 2026:

- **Kept (TRADING pair):** HYPE, TRX, ZEC, SUI, ASTER, WLFI (6).
- **Dropped, no pair (−1121):** WBT, BTW, LEO, M, PIEVERSE, PEARL, CC (7).
- **Dropped, pair BREAK (delisted/halted):** XMR (1).
- **Dropped, pair exists but history broken:** GRAM — GRAMUSDT is TRADING, but monthly
  klines start **2026-07** (404 for 2024-09, 2025-06, 2026-06; 200 for 2026-07 and
  2026-10; first daily candle 2026-07-02). Toncoin was renamed Gram 15 Jun 2026;
  TONUSDT history exists back to Sep 2024 (monthly zip 200, first candle 2024-08-08),
  but the symbol change breaks the series — **not merged**, GRAM replaced per instructions.
- **Correction to the task brief:** the brief lists 8 no-pair coins, but **CRO is a 9th**:
  CROUSDT returns −1121 too (worker 1 had flagged it "not found — verify"; verified: no pair).
  So 10 of the 16 slots had to be filled, not 9.
- **Replacement queue applied in order:** ONDO ✓ TRADING, SOON ✗ −1121, RAIN ✗ −1121,
  LIT ✗ BREAK, STABLE ✗ −1121, WLD ✓ TRADING, MNT ✗ −1121, SHIB ✓ TRADING,
  PUMP ✓ TRADING, OKB ✗ −1121. **Only 4 usable — queue exhausted, still 6 short.**
- **FDV extension (fresh CoinGecko pull, same exclusions, in FDV order):**
  JUP $1.69B ✓, MORPHO $1.63B ✓, ENA $1.56B ✓, KITE $1.39B ✓ (BGB ✗ −1121,
  HTX ✗ −1121 skipped in between), SKY $1.24B ✓, NIGHT $1.20B ✓. That fills the 16.
  Next in line, unused: JST $1.18B, ICP $1.11B.

## Job 2 — Gainers repair (Category 2)

- **Paired in worker 1's top 20:** only ZEC, JST, DASH, HYPE (4). All other 16: −1121.
- **Replacements AWE / WIN / DUSK:** all TRADING ✓ (+10.8% / +1.8% / +1.6% on Binance klines).
  ICNT, KOGE (next in worker 1's ranking): −1121, no pair.
- **Unresolved candidates, resolved from Binance klines:** CARDS, BC, RNT, ANVL, CC —
  **all five have no Binance USDT pair (−1121)**, so none can be resolved from Binance
  klines and none enters. (CC was already bounded by worker 1 at roughly −17%..+26%,
  most likely below the cut-off.)
- **Extension:** full Binance-paired return ranking computed from klines (all 531 TRADING
  USDT pairs; 347 with a 1 Sep 2025 candle). Below DUSK the ranking continues:
  PORTAL +0.2%, SYN −2.6%, GPS −4.7%, DODO −6.2%, TRX −10.8%, MUBARAK −16.1%,
  LUNC −23.2%, BANANAS31 −24.3%, GNO −31.8%, DCR −34.5%, CAKE −35.0%, SUN −35.2%,
  RIF −36.3%, BROCCOLI714 −38.9%, ATM −39.8%, GMX −40.4%. Yahoo cross-checks agree
  within 0.5pp where a Yahoo series exists (13 coins); PORTAL/SYN/BROCCOLI714/GMX have
  no Yahoo series. PAXG +4.2% and stablecoins (~0%) were excluded as gold/pegged, per
  worker 1's rules; QNT +46.0% and NEAR +29.6% rank above AWE but are excluded-36.
- **Result: 20 Binance-paired gainers found** — the category IS filled, but honestly:
  in this bear window the 20th-best Binance-paired return is −40.4%. No category
  failed to fill.

## Job 3 — Dedup across all six categories (precedence Cat 1 → 2 → 3 → 4 → 5 → 6)

Applied mechanically; every overlap and replacement:

| Coin | Was in | Kept in | Displaced from | Backfill that replaced it |
|---|---|---|---|---|
| HYPE | Cat 1, 2, 3 | Cat 1 | Cat 2 (#4 by return), Cat 3 (#1) | Cat 2: BROCCOLI714; Cat 3: ZK |
| ZEC | Cat 1, 2, 3 | Cat 1 | Cat 2 (#1), Cat 3 (#5) | Cat 2: ATM; Cat 3: VIRTUAL |
| WBT | Cat 1, 2 | — (no pair) | both | — |
| XMR | Cat 1, 2, 3 | — (BREAK) | all three | Cat 3: VET |
| TRX | Cat 1, 2 | Cat 1 | Cat 2 (#12) | Cat 2: GMX |
| SUI | Cat 1, 3 | Cat 1 | Cat 3 (#4) | Cat 3: PNUT |
| ASTER | Cat 1, 5 | Cat 1 | Cat 5 (#5) | Cat 5: ENJ (via rebuild, §4) |
| WLFI | Cat 1, 5 | Cat 1 | Cat 5 (#10) | Cat 5: SUSHI (via rebuild) |
| ONDO | Cat 1 repl., 4, 5 | Cat 1 | Cat 4 (#5), Cat 5 (#6) | Cat 4: LPT; Cat 5: 1INCH |
| SHIB | Cat 1 repl., 4, 5 | Cat 1 | Cat 4 (#3), Cat 5 (#3) | Cat 4: MANA; Cat 5: HOT |
| WLD | Cat 1 repl. | Cat 1 | — | — |
| PUMP | Cat 1 repl. | Cat 1 | — | — |
| JUP | Cat 1 ext., 3, 6-reserve | Cat 1 | Cat 3 (#10), Cat 6 reserve | Cat 3: HAEDAL; Cat 6: NEO |
| MORPHO | Cat 1 ext., 4 | Cat 1 | Cat 4 (#9) | Cat 4: COMP |
| ENA | Cat 1 ext., 4, 5, 6 | Cat 1 | Cat 4 (#8), Cat 5 (#9), Cat 6 | Cat 4: ZRX; Cat 5: CRV; Cat 6: KMNO |
| SKY | Cat 1 ext., 4 | Cat 1 | Cat 4 (#10) | Cat 4: EIGEN |
| KITE, NIGHT | Cat 1 ext. | Cat 1 | — | — |
| CAKE | Cat 2, 4, 5 | Cat 2 | Cat 4 (#2), Cat 5 (#2) | Cat 4: SFP; Cat 5: ETHFI |
| SUN | Cat 2, 6 | Cat 2 | Cat 6 | Cat 6: RSR |
| TRUMP | Cat 3, 6 | Cat 3 | Cat 6 | Cat 6: AERO |
| TWT | Cat 4, 5, 6 | Cat 4 | Cat 5 (#7), Cat 6 | Cat 5: CHZ; Cat 6: ICP |
| BONK | Cat 3, 6 | Cat 3 | Cat 6 | Cat 6: ALGO |
| FLOKI | Cat 3 alt., 4, 5 | Cat 3 | Cat 4 (#7), Cat 5 (#8) | Cat 4: GRT; Cat 5: SNX |
| PROS | Cat 6 | — (BREAK, klines end Apr 2025) | Cat 6 | Cat 6: NEO (reserve 20; JUP reserve 18 claimed by Cat 1, YZY reserve 19 no pair) |
| CHZ | Cat 5, 6-reserve | Cat 5 | Cat 6 reserve | Cat 6: ALGO (reserve 33) |
| GNO | Cat 2, 6-reserve | Cat 2 | Cat 6 reserve | — (reserve walk skipped it) |
| DASH | Cat 2, 6-reserve | Cat 2 | Cat 6 reserve | — (reserve walk skipped it) |
| VET | Cat 3, 6-reserve | Cat 3 | Cat 6 reserve | — (reserve walk skipped it) |

**Cat 6 reserve walk in full** (replacements taken in draw order, skipping no-pair and
already-claimed draws): 18 JUP (Cat 1 — skip), 19 YZY (−1121 — skip), 20 NEO ✓,
21 GNO (Cat 2 — skip), 22 KMNO ✓, 23 RSR ✓, 24 MX (−1121 — skip), 25 ANVL (−1121 — skip),
26 AERO ✓, 27 BC (−1121 — skip), 28 CHZ (Cat 5 — skip), 29 BSV (−1121 — skip),
30 VVV (−1121 — skip), 31 KCS (−1121 — skip), 32 ICP ✓, 33 ALGO ✓.
Six replacements: NEO, KMNO, RSR, AERO, ICP, ALGO.

**Cat 3 extra correction:** worker 2's pair flags for POPCAT and VVV were wrong —
POPCATUSDT and VVVUSDT both return −1121. Only XMR was flagged by worker 2 as
no-pair; POPCAT/VVV are additional no-pair drops, replaced by FLOKI/W (worker 2's
alternates #2/#3).

## §4 — Worker 2's holder ranking was incomplete (correction, not just dedup)

Worker 2's Cat 5 top 10 (WLFI #10 at 97,597, "4x gap" to MORPHO) is **not** the true
top 10. Live holder counts (GoPlus, contracts verified via CoinGecko; Etherscan
spot-checks) show many non-excluded, Binance-paired tokens above 97,597 that worker 2
never measured: LPT ~1.76M, MANA ~276k, COMP ~221k, EIGEN ~184k, GRT ~174k,
SUSHI ~122k, 1INCH ~112k, HOT ~111k, STORJ ~105k, CRV ~103k — plus BSC tokens
FLOKI ~447k and TWT ~303k, whose **high** figures (ChainSift 446,757; ApeSpace ~295,624)
worker 2 flagged as discrepancies but ranked on the low figures (118,426 / 128,911).
GoPlus live corroborates the high figures for both. Controls match worker 2 closely
(SHIB 1.71M, BAT 420,960, ONDO 225,919, MORPHO 24,557, SKY 18,046), so the method is
sound — worker 2's candidate set was just too narrow. Categories 4 and 5 above are
therefore **rebuilt from the corrected ranking**, not merely deduped:

Corrected holder ranking (today, largest chain, non-excluded, non-pegged):
1MBABYDOGE 1.96M, CAKE 1.91M, LPT 1.76M, SHIB 1.71M, FLOKI 447k, BAT 421k, TWT 303k,
MANA 276k, ASTER 259k, ONDO 226k, COMP 221k, MBOX 203k (BREAK — excluded from download),
ZRX 188k, EIGEN 184k, SFP 178k, GRT 174k, BSW 168k (BREAK), LRC 159k (BREAK),
ENJ 151k, SUSHI 122k, 1INCH 112k, HOT 111k, ENA 109k, STORJ 105k (BREAK),
CRV 103k, WLFI 98k, ETHFI 93k, CHZ 92k, SNX ~86k, ALPACA 82k (BREAK), XVS 79k,
DENT 74k (BREAK), ENS 66k, ANKR 63k, LDO 63k, CVC 61k, TKO 54k, YFI 53k, BAL 49k,
POWR 50k, NMR 42k, OCEAN 36k (BREAK), BAND 35k, SKL 30k, RSR 29k, RLC 27k,
ZRO 27k, UMA 26k, MORPHO 25k, API3 24k, CELR 23k, GNO 20k, CTSI 18k, SKY 18k,
KNC 17k, TRB 13k, GHST 9k (BREAK).

Consequences: Cat 4 keeps only 1MBABYDOGE, BAT, TWT and backfills LPT, MANA, COMP, ZRX,
EIGEN, SFP, GRT. Cat 5 keeps **none** of worker 2's 10 (all claimed by Cats 1–4) and is
rebuilt as ENJ, SUSHI, 1INCH, HOT, CRV, ETHFI, CHZ, SNX, XVS, ENS.
BREAK-status coins were excluded from the backfill pool even where their holder count
would rank (MBOX, BSW, LRC, STORJ, ALPACA, DENT, OCEAN, GHST).

## Binance pair-check results (all coins checked in this repair)

- **TRADING (final 76):** HYPE, TRX, ZEC, SUI, ASTER, WLFI, ONDO, WLD, SHIB, PUMP, JUP,
  MORPHO, ENA, KITE, SKY, NIGHT, JST, DASH, AWE, WIN, DUSK, PORTAL, SYN, GPS, DODO,
  MUBARAK, LUNC, BANANAS31, GNO, DCR, CAKE, SUN, RIF, BROCCOLI714, ATM, GMX, PENGU,
  TRUMP, VET, FLOKI, W, BONK, ZK, VIRTUAL, PNUT, HAEDAL, 1MBABYDOGE, LPT, BAT, TWT,
  MANA, COMP, ZRX, EIGEN, SFP, GRT, ENJ, SUSHI, 1INCH, HOT, CRV, ETHFI, CHZ, SNX,
  XVS, ENS, 2Z, S, POL, PYTH, NEO, KMNO, RSR, AERO, ICP, ALGO.
- **−1121 Invalid symbol (no pair):** WBT, BTW, LEO, M, CRO, PIEVERSE, PEARL, CC, SOON,
  RAIN, STABLE, MNT, OKB, DIEM, VVV, DRV, BR, ARIA, Q, JELLYJELLY, OZO, VELVET, RAIL,
  GEOD, QRL, SN51, ELG, ICNT, KOGE, CARDS, BC, RNT, ANVL, POPCAT, YZY, MX, BSV, KCS,
  DBR, DGAI, KAS, BGB, HTX, XCN, SOSO, FARTCOIN, CRX, MWC, B, MON, UB, XDC, CAP, PI,
  NFT, FLUID, O.
- **BREAK (pair exists, halted/delisted — treated as no pair):** XMR, LIT, PROS, BTT,
  BEAM, AUTO, MBOX, BSW, LRC, STORJ, ALPACA, DENT, OCEAN, GHST, FUN, ANT, REN, OXT,
  AERGO, VOXEL.
- **Worker-2 pair claims corrected:** POPCAT (claimed YES, actually −1121),
  VVV (claimed YES, actually −1121). Worker-1 CRO flag confirmed: −1121.

## Caveats and residual risks (for the coordinator)

1. **Category 2 is mostly losers.** The Binance-paired top 20 by 1-Sep-2025→27-Nov-2026
   return runs from +318.9% down to −40.4%; only 6 are positive. If the study wants
   "top gainers" to mean "positive returns only", it cannot be filled to 20 from
   Binance-paired coins — 7 positive exists (ZEC, JST, DASH, HYPE, AWE, WIN, DUSK;
   plus PAXG +4.2% if gold is admitted and QNT/NEAR if the excluded-36 are admitted).
2. **Category 4 ordering is approximate** (worker 2's method): no historical holder
   series exists, so 1-Sep-2025 order is proxied by today's counts. Ranks 1–4 gaps are
   large; ranks 5–10 (MANA/COMP/ZRX/EIGEN/SFP/GRT, 174k–276k) could reorder slightly.
   TWT's Sep-2025 figure is uncertain (today 303k; worker 2's Sep-2025 estimate 129k
   used the low count — the high count is corroborated live, but its Sep-2025 value
   was not directly measured).
3. **SNX holder count is second-hand.** Etherscan's ETH token page would not load for
   the SNX proxy contract (repeated fetches returned an unrelated page) and GoPlus
   returns no result for it; the ~85.5–88k figure is OKX (88.03K) + Phantom ETH leg
   (85,523). Both place SNX between CHZ (91,923) and XVS (78,845), so the rank is
   robust to the source choice. The OP leg (~45k) is a separate deployment and was
   not added (largest-chain-only rule).
4. **Category 5 tail is tight-ish:** ENS #10 (66,495) vs ANKR (62,813) and LDO (62,603)
   — a ~6% gap; a recount on another day could swap #10. POWR (49,673), CTSI (18,146),
   CELR (23,446) were checked and do not threaten the cut.
5. **Listing-date starts, not Sep-2024, for:** HYPE (2026-09-24), AERO (2026-07-17),
   NIGHT (2026-03-11), KITE (2025-11-03), MORPHO (2025-10-03), ASTER (2025-10-06),
   2Z (2025-10-02), SKY (2025-09-17), PUMP (2025-09-11), WLFI (2025-09-01),
   ONDO (2025-04-11 — Binance series starts Apr 2025; no Sep-2024 monthly zip),
   EIGEN (2024-10-01), PENGU (2024-12-17), TRUMP (2025-01-19), S (2025-01-16),
   GPS (2025-03-04), MUBARAK/BANANAS31/BROCCOLI714 (2025-03-27), KMNO (2025-05-06),
   AWE/HAEDAL (2025-05-21), VIRTUAL (2025-04-11), ZK (2024-06-17), PNUT (2024-11-11),
   W (2024-04-03), ENA (2024-04-02), ETHFI (2024-03-18), JUP (2024-01-31),
   PYTH (2024-02-02), PORTAL (2024-02-29), POL (2024-09-13), 1MBABYDOGE (2024-09-16).
   POL and 1MBABYDOGE Sep-2024 monthly zips exist (partial months).
6. **GRAM/TON:** do not merge. TONUSDT has Sep-2024 history; GRAMUSDT starts Jul 2026.
   GRAM is excluded from the final list; TON is not in it either (it is not top-16 FDV
   under the GRAM ticker, and merging would fabricate a continuous series).
7. **AERO ticker collision:** two different tokens share the ticker AERO in worker 3's
   universe (Aerodrome Finance and Aero). Binance AEROUSDT is Aerodrome Finance;
   the download must use that contract, not Aero's.
8. **No category failed to fill.** All six reached target (16/20/10/10/10/10, 76 unique).

## Files

- `final-76.json` — the 76, in the task's schema
  (`symbol`, `category`, `rank`, `note`; categories `top-fdv` / `top-gainer` /
  `most-talked` / `holders-wlfi-start` / `holders-today` / `random`).
- This file — full audit trail. Working notes (FDV pull, gainer scan, holder counts,
  first-candle probes) were ephemeral (`/tmp/fdv300.json`, `/tmp/gainer_scan.json`,
  `/tmp/holders_eth.json`, `/tmp/first_candles.json`, `/tmp/random_order.json`).
