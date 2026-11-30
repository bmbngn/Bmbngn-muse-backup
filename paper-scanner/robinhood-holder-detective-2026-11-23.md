# Robinhood Holder Detective Work — 2026-11-23

Paper trading context: BSC + Robinhood only, paper-only, no real trade.
Question: who holds the top Robinhood memes, are the holders insiders/devs,
and does any of it give the scanner a usable signal?

Method: top 20 Robinhood meme tokens ranked by **FDV** (GeckoTerminal
trending_pools, 3 pages, deduped, tokenized stocks NVDA/ANT and wrapped
cbBTC excluded; 2026-11-23 ~20:40 WIB). For each token, top 100 holders
via Blockscout `holders` (page 1 + page 2, 50 each) — 2,000 holder slots.
True percentages are share of **total supply** (from the Blockscout token
endpoint), not share of the top-100 sum. Raw data:
`~/workspace/paper-scanner/detective-2026-11-23/` (holders/, token_info.json,
analysis.json, earliest_*.json, wallet_*.json).

## 1. Top 20 Robinhood memes by FDV

| # | Token | Address | FDV | 24h vol | Holders | True Top1 | True Top10 |
|---|-------|---------|-----|---------|---------|-----------|------------|
| 1 | MOW | 0x0b7c6c138dc75622f4200d157b13fb93e6bd94fa | $186.8M | $6.0M | 13,329 | 10.0% | 13.1% |
| 2 | TIBBIR | 0x4db7374e966097be94c6680d49156d580f097bbf | $125.6M | $45.7K | 4,758 | 41.2% | 51.2% |
| 3 | PONS | 0x39dbed3a2bd333467115de45665cc57f813c4571 | $63.0M | $840K | 105,517 | 33.1% | 54.8% |
| 4 | CASHCAT | 0x020bfc650a365f8bb26819deaabf3e21291018b4 | $41.3M | $1.24M | 114,521 | 12.1% | 38.6% |
| 5 | RYFT | 0xb0007d59fe4050a1636c2fa19038973d16481337 | $20.2M | $22.5K | 1,952 | 52.6% | 93.9% |
| 6 | NET | 0xca9c78dd337a67f6e0077f65f5e9218719d30edf | $18.2M | $159K | 11,285 | 75.4% | 87.9% |
| 7 | AI | 0x2e8c31162b855a2ffa90f6f8634643ad6f111e18 | $17.5M | $130K | 59,949 | 5.5% | 20.4% |
| 8 | ORBIO | 0xaa07a0e9209e16ac99708c3ec70159c6ef3128a3 | $12.6M | $122K | 16,394 | 27.9% | 53.9% |
| 9 | HOOKR | 0x18e674231a58c239dc7daedcffe15ec3a24cff5c | $9.6M | $239K | 10,506 | 4.2% | 19.7% |
| 10 | WALLET | 0x0339f5459fc690ac85f1782e15782a151b4a9e1b | $9.5M | $37.7K | 10,029 | 7.6% | 26.4% |
| 11 | Claude | 0xf3dd8ff1f7982c2eb34f3424ec2f256c0c81c982 | $5.6M | $2.0K | 3,291 | 100.0% | 100.0% |
| 12 | PRIORS | 0xedbf91223639800bcd5756815caf908df3b890be | $3.4M | $120K | 5,302 | 13.2% | 34.1% |
| 13 | TORCH | 0x000050e18ffa3f8f7ad170eb9cef160eb3ed1111 | $3.2M | $65.0K | 4,136 | 20.1% | 43.7% |
| 14 | FABLES | 0xb63d07cef74be747231d601bb2faa6b252c68106 | $3.1M | $28.8K | 4,661 | 62.3% | 82.4% |
| 15 | MEME | 0x385f4f8ae47651ce5f58f5265395a669f8281e18 | $2.6M | $43.9K | 28,440 | 13.0% | 36.3% |
| 16 | VRAX | 0x94641b97010608c3827fb058074889f19868ff33 | $2.4M | $89.4K | 7,195 | 8.2% | 30.0% |
| 17 | DELTA | 0xe8ffd7e24187f72afb08d75b1bb13088a989a791 | $2.3M | $23.3K | 16,981 | 10.0% | 31.4% |
| 18 | BONER | 0x98096d17e191b3da1d5f99a6d7b3584351b11e18 | $2.3M | $75.3K | 21,755 | 10.3% | 28.8% |
| 19 | PIPEDOG | 0x5cb6f181081301b44905f3ae15419112ecabd8a6 | $2.2M | $28.0K | 8,863 | 45.5% | 52.4% |
| 20 | VOLT | 0x5d102d1e69e77591d486aa4f663b3645151bbdf6 | $2.1M | $10.8K | 2,841 | 70.2% | 90.6% |

## 2. Who is the Top1 holder? (the classification that matters)

| Token | Top1 | Who it is |
|-------|------|-----------|
| MOW 10.0% | 0x8366a39c… | **Uniswap V4 PoolManager** — the AMM itself |
| TIBBIR 41.2% | 0x0a87548f… | contract, also the sender of TIBBIR's earliest transfers — likely deployer/vesting contract |
| PONS 33.1% | 0x0000…dEaD | **burn address** — not a holder |
| CASHCAT 12.1% | 0x1d48963d… | EOA whale |
| RYFT 52.6% | 0x548129a5… | unidentified contract |
| NET 75.4% | 0xB078cc30… | unidentified contract |
| AI 5.5% | 0x8366a39c… | PoolManager |
| ORBIO 27.9% | 0xE0710011… | unidentified contract |
| HOOKR 4.2% | 0x8366a39c… | PoolManager |
| WALLET 7.6% | 0x9501A20B… | the token's own pool/pair contract (liquidity) |
| Claude 100.0% | 0xC36EA743… | **one EOA holds 99.99% of supply** (see §3) |
| PRIORS 13.2% | 0x8366a39c… | PoolManager |
| TORCH 20.1% | 0x8366a39c… | PoolManager |
| FABLES 62.3% | 0xc1d5aDc9… | unidentified contract |
| MEME 13.0% | 0x8366a39c… | PoolManager |
| VRAX 8.2% | 0x267444d0… | hyperactive trader wallet (see §5) |
| DELTA 10.0% | 0xD0f7d8c6… | unidentified contract |
| BONER 10.3% | 0x8366a39c… | PoolManager |
| PIPEDOG 45.5% | 0xB7f10f74… | the token's own pool/pair contract (liquidity) |
| VOLT 70.2% | 0x0000…dEaD | **burn address** — not a holder |

Findings:
- **The PoolManager is the Top1 holder of 7 of the 20 tokens** (MOW, AI,
  HOOKR, PRIORS, TORCH, MEME, BONER). Uniswap V4 keeps pool reserves inside
  the singleton PoolManager contract, so it shows up as a big "holder" of
  every V4 token. It is infrastructure, not an insider. Any Top1 metric
  that does not exclude it is measuring the AMM.
- **Burned supply counts as Top1 for PONS (33.1%) and VOLT (70.2%).**
  Dead tokens are not a dump risk.
- **High Top1 is normal even among survivors.** NET 75.4%, FABLES 62.3%,
  RYFT 52.6% are all top-20 tokens by FDV. Concentration alone does not
  predict death on Robinhood.
- **Unidentified contract Top1s** (TIBBIR 41.2%, RYFT 52.6%, NET 75.4%,
  ORBIO 27.9%, FABLES 62.3%, DELTA 10.0%) cannot be judged from
  `is_contract` alone — a locker/vesting contract and a dev-controlled
  contract look identical in this data. CUMROCKET's rug Top1 (59.6%) was
  exactly this kind of unidentified contract.

## 3. Claude: one wallet holds 99.99% of the supply

Claude (FDV $5.6M, 3,291 holders) — top holder 0xC36EA743fbF89624E67A43A1387D563b136fB8db,
an EOA, holds 99,992,730,677,036,599,146,114,938,730 raw units of a
100,000,000,000,000,000,000,000,000,000 total supply = **99.99%**.
Second holder holds 0.0019%. Verified live against the token endpoint and
the holders list; not a units error (18 decimals, both sides raw).
The holder is **not** the GoPlus creator (creator 0xD3f2cC1731b7Fd17f28798835C2E02f0a1839A94,
creator% 0.0, honeypot 0). The $5.6M FDV is priced off a ~0.007% float.
**Strong evidence of extreme concentration; intent unknown** — could be an
undistributed treasury, a vesting wallet, or a dev holding everything.
Either way, Claude is effectively a one-holder token.

## 4. Overlap: wallets holding multiple top-20 memes

2,000 holder slots, 1,853 unique wallets. 95 wallets are in ≥2 memes,
20 in ≥3, 5 in ≥5.

| Wallet | Memes | Type | Note |
|--------|-------|------|------|
| 0x8366a39cc670b4001a1121b8f6a443a643e40951 | 19 | contract | **PoolManager** — the AMM, not a holder (see §2) |
| 0x000000000000000000000000000000000000dead | 8 | burn | dead address, burned supply |
| 0x2dbaf98620ac5bbe3441f756feff82702d095b1a | 8 | EOA | ~1% each; 16 distinct tokens in last 100 txs — diversified holder |
| 0xde52c75041371b5e08d8a50b82c63734850628c1 | 5 | EOA | **93 distinct tokens in last 100 txs** — hyperactive trader/bot |
| 0x00000000cf1cd5867be5d90b99a6ebd683bc031c | 5 | contract | 50 distinct tokens in last 100 txs — likely a router/protocol contract |
| 0x73d8bd54f7cf5fab43fe4ef40a62d390644946db | 4 | contract | only AI, AMC, CASHCAT, PONS — concentrated in the biggest survivors |
| 0x0d0707963952f2fba59dd06f2b425ace40b492fe | 4 | EOA | BONER, CASHCAT, PIPEDOG, PONS |
| 0x267444d099b10fb5ed7c3cc7b7c767adca574952 | 3 | contract | **53 distinct tokens in last 100 txs**; also #1 holder of VRAX (8.2%) |
| 0x0a6ebed0155edb4b21d92ad02897a626cd90119e | 3 | contract | DELTA, PONS, VRAX |
| 0x577236e8deb97c36d2c7f6b1690429fb4944c044 | 3 | EOA | AI, BONER, HOOKR |

No other wallet is in more than 3 memes. The overlap is dominated by
infrastructure (PoolManager, burn) plus two hyperactive traders and a
handful of diversified holders. **There is no hidden cabal of wallets
holding all 20 memes.** The strongest real overlap signal is 0x73d8bd54…
(4 memes, all top survivors, nothing else in its last 100 txs) — a whale
with conviction, not a dev.

## 5. Serial launchers / hyperactive wallets (last-100-tx distinct-token count)

| Wallet | Distinct tokens (last 100 txs) | Read |
|--------|-------------------------------|------|
| 0xde52c75041371b5e08d8a50b82c63734850628c1 | 93 | touches nearly everything — bot / high-frequency trader, not a launcher (no creation signal) |
| 0x267444d099b10fb5ed7c3cc7b7c767adca574952 | 53 | same pattern; also VRAX #1 holder |
| 0x00000000cf1cd5867be5d90b99a6ebd683bc031c | 50 | contract moving 50 tokens — router/protocol contract, not a person |
| 0x2dbaf98620ac5bbe3441f756feff82702d095b1a | 16 | diversified holder |
| 0x73d8bd54f7cf5fab43fe4ef40a62d390644946db | 4 | concentrated survivor whale |
| 0x8366a39cc670b4001a1121b8f6a443a643e40951 | 0 token transfers | PoolManager moves tokens via internal accounting, not ERC-20 transfers |

No wallet in this set shows a serial-launcher pattern (creating token
after token). The hyperactive ones are traders/bots, not deployers.

## 6. Blocked-dev overlap: zero

**0 of the 65 known rug devs in `blocked-devs.json` appear in any top-100
holder list of any top-20 meme.** The devs who rugged are not holding the
survivors. The blocked-dev list and the survivor holder set are disjoint.

## 7. Earliest holders — first buyers vs insiders

- **CASHCAT (V2 pool):** first pool tx is the deployer seeding 0.5 WETH.
  First minute: small retail-sized buys (9.3k, 46.4k CASHCAT) — plus one
  early seller, 0xd5ade6ae…, who sold 20,874 CASHCAT for 0.067 WETH in the
  pool's first minute, i.e. held tokens **before the pool opened** — a
  pre-launch holder dumping immediately (insider or deployer-linked;
  circumstantial, medium evidence).
- **PONS (V2 pool):** the first 15 pool transfers are all one wallet,
  0x84d0f74d21a89f86b67e9a38d8559d0b4e10f12d, seeding PONS + USDG
  liquidity repeatedly. The deployer alone opened the pool; no retail
  buys in the earliest transfers.
- **MOW / TIBBIR (V4 pools):** earliest-buyer analysis not possible this
  way — V4 pools have no address of their own, reserves sit in the
  PoolManager, and per-pool earliest transfers need event-log filtering
  by poolId (not done here). TIBBIR's earliest token transfers are all
  from 0x0a87548f… (its 41.2% Top1 contract) to the token contract — the
  deployer-side distribution.
- Overall: earliest activity is deployer seeding + small early buyers;
  no evidence of a coordinated insider-buying ring, but the CASHCAT
  pre-launch seller is the one concrete insider-flavoured finding.

## 8. What this means for the trading scanner

1. **Exclude infrastructure from Top1 before judging it.** The current
   Blockscout T2 (block Top1 >50%) would block VOLT (Top1 = burn address,
   70.2%) and would treat the PoolManager as a holder on V4 tokens.
   Fix: exclude the dead address, the PoolManager
   (0x8366a39cc670b4001a1121b8f6a443a643e40951), and the token's own pool
   contract from the Top1 calculation. This is a precision fix, not a
   threshold change.
2. **Top1% alone is a weak survival signal on Robinhood.** NET (75.4%),
   FABLES (62.3%), RYFT (52.6%) are top-20 survivors with Top1 above the
   50% block line. The discriminator is not the percentage but **who**
   holds it — dev contract vs locker vs burn vs AMM — and this data cannot
   tell a locker from a dev contract. The CUMROCKET rug (Top1 59.6%
   unidentified contract) and the NET/FABLES survivors (Top1 62–75%
   unidentified contracts) are indistinguishable by the fields we have.
3. **No holder-overlap signal worth adding.** The only wallet in 19/20
   memes is the AMM. Real multi-meme holders are 2–8 tokens, mostly bots
   or diversified holders. An overlap flag would mostly fire on
   infrastructure and bots.
4. **Claude-class concentration is the one cheap, strong check.**
   A single EOA holding >90% of supply is a different beast from a 55%
   contract Top1 — but note CUMROCKET's rug Top1 was also a contract at
   59.6%, so a >90% EOA rule would not have caught it either. It is a
   useful extra warning, not a replacement for Top1>50%.

## 9. Limits and evidence strength

- Holders are a **snapshot** (2026-11-23 ~21:00 WIB), not history. A wallet
  holding a meme now may have bought late; a wallet that sold is invisible.
- "Top1% of supply" uses the live total supply; burned supply inflates
  the dead address's share and must be excluded.
- Contract identity (locker vs dev-controlled) cannot be determined from
  `is_contract` or the holders list alone; that needs contract-code or
  creation-tx inspection, not done here.
- Earliest-buyer work covers V2 pools only (PONS, CASHCAT); V4 pools
  (MOW, TIBBIR, AI, HOOKR, etc.) need poolId event filtering.
- A wallet holding many memes could be a fund, a bot, or an exchange hot
  wallet — overlap alone is **weak** evidence of insider status. The
  flags rated strong above are: PoolManager identity (verified contract
  name), burn address, Claude 99.99% (verified arithmetic), zero
  blocked-dev overlap. Everything about intent (insider, dev-linked) is
  medium or weak and is labelled as such.
