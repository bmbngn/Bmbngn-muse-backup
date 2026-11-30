# Robinhood Holder Overlap — Top 30 by FDV, Top 200 Holders Each
## 2026-11-23

Paper trading context: BSC + Robinhood only, paper-only, no real trade.
Follow-up to the top-20 / top-100 detective work
(`robinhood-holder-detective-2026-11-23.md`): same question, wider net —
top 30 tokens by FDV, top 200 holders each (~6,000 slots), find the wallets
that appear in multiple lists.

Method: top 30 by FDV from GeckoTerminal trending pools, live 2026-11-23
~21:00 WIB (tokenized stocks NVDA/ANT and wrapped cbBTC excluded, deduped
by base token). Holders via Blockscout `holders`, 4 pages x 50 per token.
Shares are % of **total supply** (Blockscout token endpoint). Raw data:
`~/workspace/paper-scanner/detective-2026-11-23/top30/` (holders/,
top30_by_fdv.json, token_info30.json, analysis30.json, wallet_*.json).

## 1. Top 30 Robinhood memes by FDV (live, 2026-11-23 ~21:00 WIB)

| # | Token | FDV | Holders | Top1 (true, % of supply) |
|---|-------|-----|---------|--------------------------|
| 1 | MOW | $183.5M | 13,329 | 10.0% PoolManager |
| 2 | TIBBIR | $125.5M | 4,758 | 41.2% deployer contract |
| 3 | PONS | $62.8M | 105,517 | 33.1% burn |
| 4 | CASHCAT | $41.8M | 114,521 | 12.1% EOA whale |
| 5 | RYFT | $20.2M | 1,952 | 52.6% contract |
| 6 | NET | $18.2M | 11,285 | 75.4% contract |
| 7 | AI | $17.8M | 59,949 | 5.5% PoolManager |
| 8 | ORBIO | $12.3M | 16,394 | 27.9% contract |
| 9 | HOOKR | $9.9M | 10,506 | 4.2% PoolManager |
| 10 | WALLET | $9.5M | 10,029 | 7.6% pool contract |
| 11 | Claude | $5.6M | 3,291 | 100.0% one EOA (99.99%) |
| 12 | Index | $4.3M | — | 3.6% PoolManager |
| 13 | PRIORS | $3.3M | 5,302 | 13.2% PoolManager |
| 14 | TORCH | $3.1M | 4,136 | 20.1% PoolManager |
| 15 | FABLES | $3.1M | 4,661 | 62.3% contract |
| 16 | MEME | $2.6M | 28,440 | 13.0% PoolManager |
| 17 | VRAX | $2.4M | 7,195 | 8.2% PonsV2LaunchLocker |
| 18 | DELTA | $2.3M | 16,981 | 10.0% contract |
| 19 | BONER | $2.3M | 21,755 | 10.3% PoolManager |
| 20 | PIPEDOG | $2.2M | 8,863 | 45.5% pool contract |
| 21 | VOLT | $2.1M | 2,841 | 70.2% burn |
| 22 | FRONG | $2.0M | — | 11.7% PoolManager |
| 23 | WTH | $1.8M | — | 28.7% PoolManager |
| 24 | FOBO | $1.1M | — | 70.1% PoolManager |
| 25 | ROBINCAT | $0.91M | — | 8.2% PonsV2LaunchLocker |
| 26 | BANDAR | $0.91M | — | 89.6% PoolManager |
| 27 | HARMONIC | $0.87M | — | 10.4% burn |
| 28 | RAETO | $0.75M | — | 8.2% PonsV2LaunchLocker |
| 29 | musebook | $0.61M | — | 26.2% PoolManager |
| 30 | CHUMP | $0.50M | — | (Top1 not PoolManager; see §3) |

New vs the top 20: **Index** ($4.3M, rank 12) plus FRONG, WTH, FOBO,
ROBINCAT, BANDAR, HARMONIC, RAETO, musebook, CHUMP. "Index" is a
meme/index token paired with WETH, kept in (not a tokenized stock).
BANDAR has only 96 holders total, so its top-200 list is 96 slots.

## 2. Overlap: 5,896 slots, 5,359 unique wallets

- In ≥2 lists: 360 wallets. In ≥3: 80. In ≥4: 28. In ≥5: 14. In ≥10: 4.
- **Blocked-dev overlap: zero again.** 0 of the 65 known rug devs in
  `blocked-devs.json` appear in any top-200 list of any top-30 meme.

### Raw top 5 (infrastructure dominates, as before)

| Wallet | Memes | What it is |
|--------|-------|------------|
| 0x8366a39c… PoolManager | 29/30 | Uniswap V4 PoolManager — the AMM |
| 0x2dbaf986… | 14 | EOA diversified holder (see §3) |
| 0x0000…dEaD burn | 13 | dead address |
| 0x00000000cf1cd586… | 13 | router/protocol contract (50 tokens/100 txs in prior work) |
| 0x267444d0… | 7 | **PonsV2LaunchLocker** (see §4) |

### Top 10 overlapping wallets, infrastructure excluded

| # | Wallet | Memes | Type | Total share | Distinct tokens (last 100 txs) | Read |
|---|--------|-------|------|-------------|-------------------------------|------|
| 1 | 0x2dbaf98620ac5bbe3441f756feff82702d095b1a | 14 | EOA | 11.65% | 13 | Diversified holder, ~0.1–3% each; biggest positions DELTA 3.15%, Index 2.33%, FRONG 1.71%. A fund-like whale accumulating survivors. **Medium.** |
| 2 | 0x267444d099b10fb5ed7c3cc7b7c767adca574952 | 7 | contract | 49.47% | 53 | **PonsV2LaunchLocker** (verified contract name) — the Pons V2 launchpad locker. Holds exactly 8.16% of ORBIO, PRIORS, VRAX, ROBINCAT, HARMONIC, RAETO. Infrastructure, not an insider. **Strong.** |
| 3 | 0x0d0707963952f2fba59dd06f2b425ace40b492fe | 6 | EOA | 12.13% | 11 | Diversified holder; musebook 8.2%, CASHCAT 2.17%. **Weak–medium.** |
| 4 | 0x1da8de8e3db06b20442c256ddd00beea0e35a704 | 6 | EOA | 6.00% | 45 | Active trader; musebook 4.45% is its largest. **Weak.** |
| 5 | 0x65b0141486541fd041ecc3e9dec797c5529b4474 | 6 | EOA | 4.07% | 28 | Active trader; CASHCAT 2.04%. **Weak.** |
| 6 | 0x1eed165c712ced0d66ca025dd185ba668dc859f6 | 6 | contract | 0.92% | 29 | Contract, tiny shares (~0.1–0.2% each), no name on Blockscout. Looks like another router/protocol contract. **Weak.** |
| 7 | 0x3a9a176a45948bc1586528412feaeded4be47185 | 5 | EOA | 14.84% | 5 | Only 5 tokens in its last 100 txs: musebook 7.42%, CHUMP 5.32%, BONER 1.18%, MEME 0.72%, AI 0.21%. Concentrated in small memes — the most holder-like of the new names. **Medium.** |
| 8 | 0xde52c75041371b5e08d8a50b82c63734850628c1 | 5 | EOA | 6.07% | 93 | Hyperactive trader/bot (known from top-20 work). ~1% each of PONS, CASHCAT, AI, MEME, BONER. **Weak as insider; strong as bot.** |
| 9 | 0xdbcc96bcada067864902aad14e029fe7c422f147 | 5 | contract | 1.84% | 36 | Contract, small shares, no name. Active trader/router-like. **Weak.** |
| 10 | 0x4123ffc81579e38dfff74b75d8bdf21c41e62237 | 5 | EOA | 1.18% | 60 | Hyperactive trader; tiny shares. **Weak.** |

Also of note (rank 12 cleaned, 4 memes): **0x73d8bd54…** — an
ERC1967Proxy contract holding only AI, CASHCAT, MEME, PONS (4 tokens in
its last 100 txs, 10.40% total share). A proxy/upgradeable contract
whale concentrated exclusively in the biggest survivors. Same read as in
the top-20 work: conviction, not dev activity. **Medium.**

No wallet in the top 10 shows a serial-launcher pattern. High
distinct-token counts (45–93) mean trading breadth — bots and active
traders. Low counts with big shares (0x3a9a176a: 5 tokens; 0x73d8bd54:
4 tokens) mean concentrated holders. Neither pattern is dev activity:
creating tokens would show as deployments, and tokentx here measures
transfers, not creations.

## 3. What the wider net found that top-20 / top-100 missed

1. **0x2dbaf986 went from 8 to 14 memes.** The most diversified real
   holder on the chain: ~0.1–3% of 14 of the top 30. Still no creation
   signal — a holder, not a launcher.
2. **The locker is identified.** 0x267444d0 is PonsV2LaunchLocker, holding
   an identical **8.16%** of six tokens (ORBIO, PRIORS, VRAX, ROBINCAT,
   HARMONIC, RAETO) and Top1 of three of them (VRAX, ROBINCAT, RAETO).
   A fixed 8.16% locker allocation across Pons V2 launches. It is
   infrastructure — and it is exactly the kind of contract a Top1 rule
   must not mistake for a dev.
3. **PoolManager is Top1 of 13 of the 30 tokens** (was 7/20), including
   two above the 50% block line: **FOBO 70.1%** and **BANDAR 89.6%**.
   The current Blockscout T2 (block Top1 >50%) would false-block both
   today if the PoolManager is not excluded. Excluding it is not
   optional, it is the single most valuable precision fix in this data.
4. **Small-token whales surfaced in ranks 101–200.** musebook and CHUMP
   (FDV $0.5–0.6M) have concentrated holders invisible at top-100 depth
   for the big tokens (0x3a9a176a: musebook 7.42%, CHUMP 5.32%;
   0x0d070796: musebook 8.2%; 0x1da8de8e: musebook 4.45%).
5. **No new cabal, no dev overlap, no launcher.** The wider net found
   more of the same kinds of wallets (diversified holders, bots,
   routers, lockers) — not a new category.

## 4. Verdict: holder overlap is still noise as a scanner signal

- The overlap ranking is dominated by infrastructure (PoolManager 29/30,
  burn 13/30, router 13/30, PonsV2LaunchLocker 7/30). Strip those out
  and the remainder is diversified holders, hyperactive traders, and
  two concentrated survivor whales. None of it predicts which newborn
  token will survive — it describes who holds the tokens that already
  survived (survivorship bias, same as the top-20 work).
- The actionable output is precision, not a new signal:
  (a) exclude the PoolManager, the burn address, and the token's own
  pool contract from the Top1 calculation — FOBO (70.1%) and BANDAR
  (89.6%) prove the current rule false-blocks on V4 reserves;
  (b) a known-locker allowlist would help (PonsV2LaunchLocker at a
  fixed 8.16% is benign by construction), though it sits below 50%
  anyway;
  (c) the Claude-class check stands: a single EOA >90% of supply is a
  different beast from a 55% contract Top1 — useful extra warning, not
  a replacement for Top1>50%.
- The one human-ish signal that keeps reappearing — concentrated whales
  holding only the biggest survivors (0x73d8bd54 proxy; 0x3a9a176a in
  small memes) — is a "who already won" signal. It cannot be turned
  into an entry filter for 10-minute-old tokens, because at entry age
  those wallets have not bought yet.

## 5. Limits and evidence strength

- Holders are a **snapshot** (2026-11-23 ~21:00 WIB), not history.
  Sellers are invisible; a wallet in many lists may have bought late.
- Contract identity from `is_contract` + Blockscout name only:
  PonsV2LaunchLocker and the PoolManager are **strong** identifications
  (verified contract names). Router/protocol reads for unnamed contracts
  are **weak–medium** inference from tx patterns.
- "Distinct tokens in last 100 txs" measures trading breadth, not
  deployments — it separates bots/traders from concentrated holders,
  it does not prove or disprove launcher status.
- A data-quality note: the first fetch run reused the wrong token's
  pages 1–2 for 9 tokens (rank shift after Index entered at #12);
  those 9 were deleted and re-fetched cleanly, and every file was
  verified against the original holder files (page-1 top holder match).
  All 30 files now hold 200 holders each, except BANDAR (96 total).
- Overlap alone is **weak** evidence of insider status for any wallet.
  Nothing in this data proves coordination between the overlapping
  wallets.
