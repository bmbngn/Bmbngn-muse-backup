# Birth test: would the paper-trading stage-2 have blocked the top-30 Robinhood survivors at birth?

Date: 2026-11-23. Paper-only research — no code or rules were changed.
Top 30 Robinhood memes by FDV (from `detective-2026-11-23/top30/top30_by_fdv.json`,
GeckoTerminal trending pools, tokenized stocks / wrapped BTC / stablecoins excluded).
Question per token: at age 5–30 min after its pool was created, would the CURRENT
stage-2 (`stage2_check()` in `paper_trade.py`) have PASSED it or BLOCKED it, and on what?

## Method — what is historical vs proxied

- **Pool creation:** Dexscreener `pairCreatedAt`, earliest Robinhood pair per token. Historical.
- **Birth distribution:** Blockscout Etherscan-compatible `tokentx` with `contractaddress`,
  `startblock` = block of the token's first-ever transfer, `sort=asc`, all transfers from
  token inception up to pool creation + 30 min. Net balances in that span = holdings at
  +30 min. Historical, on-chain. (v1 bug fixed mid-run: a window starting at pool creation
  misses the mint and pre-pool distribution — MOW came back with 1 transfer and Top1 0.0%.
  The rerun counts from inception.)
- **Top1% denominator:** minted supply (sum of mint transfers from 0x0 up to +30 min), NOT
  current total supply — later burns (PONS 33% burned, VOLT 70% burned) and later mints
  (FABLES is mintable) distort the current-supply figure.
- **Top1 exclusions (live rule since 2026-11-23 21:07 WIB):** the top holder is picked AFTER
  excluding the burn/dead addresses, the Uniswap V4 PoolManager, and the token's own pool
  contract. The 50% line is unchanged. Both the raw and the excluded Top1 are shown.
- **Creator:** GoPlus `creator_address` NOW (proxy, not birth). Creator share at birth is
  measured on-chain (creator's net balance in the window / minted supply). Cross-checked
  against `blocked-devs.json` (68 devs).
- **T1 honeypot/blacklist/tax:** GoPlus NOW (proxy — GoPlus had no data at birth on Robinhood).
- **T4 copycat:** Dexscreener search now; an older bigger same-ticker pair counts only if its
  `pairCreatedAt` predates this token's pool creation. Its FDV is current (proxy).
- **Catch gate (T0):** only partially recoverable — first-hour MC from GeckoTerminal hourly
  OHLCV close x minted supply; buys/sells counts are not recoverable historically. The
  verdicts below are stage-2 verdicts; the gate section notes where T0 itself would have
  filtered the token before stage-2 ever ran.

## Headline

- **PASS 20 / BLOCK 9 / UNKNOWN 1** — applying the rules as specified in the task
  (including T3 creator-holds >5% as a block).
- **Under the strict letter of the live code: PASS 24 / BLOCK 5 / UNKNOWN 1.** The live
  Robinhood T3 does NOT block on creator-holds (GoPlus `creator_percent` is warning-only
  there — it was spuriously 1.0 on ATLAS). The 4 tokens blocked only on measured creator
  share (ORBIO 10.0%, WTH 5.7%, ROBINCAT 31.5%, BANDAR 5.2%) would PASS live today.
  They are evidence about a possible future rule, not current blocks.
- **Blockscout Top1 >50% (excluded) as first blocking reason: 2 tokens** — TIBBIR (99.99%)
  and Claude (100.0%). Three more exceed 50% excluded Top1 but block earlier on
  holder_count <3: MOW (100%), FABLES (72.73%), VOLT (100%).
- **Zero** blocked on T1 (no honeypot/blacklist/tax>3% in the GoPlus proxy), **zero** on
  T4 copycat, **zero** creator hits on the blocked-dev list.

## Per-token table

| # | Token | FDV now | Pool created | Birth Top1 excl (raw) | Top holder at birth | Birth holders | Creator share | Creator on blocked list? | Verdict | Confidence |
|---|-------|---------|--------------|----------------------|---------------------|---------------|---------------|--------------------------|---------|------------|
| 1 | MOW | $183.5M | 2026-10-02 | 100.0% (100.0%) | creator | 1 | 100.0% | False | **BLOCK** T2_holder_count_1_<3 | high |
| 2 | TIBBIR | $125.5M | 2026-09-29 | 99.99% (99.99%) | 0x0a87548ff1 | 3 | 0.0% | False | **BLOCK** T2_blockscout_Top1_100.0%_>50%_excl | high |
| 3 | PONS | $62.8M | 2026-07-13 | 3.9% (16.45%) | 0xf89f3858bc | 174 | 0.38% | False | **PASS**  | medium |
| 4 | CASHCAT | $41.8M | 2026-06-18 | 2.0% (59.93%) | creator | 28 | 2.0% | False | **PASS**  | high |
| 5 | RYFT | $20.2M | 2026-11-03 | 36.49% (36.49%) | 0xa062ddeb0c | 159 | 0.0% | False | **PASS**  | medium |
| 6 | NET | $18.2M | 2026-07-16 | 0.0% (None%) | - | 0 | 0.0% | None | **UNKNOWN** no transfers in first 30 min window | high |
| 7 | AI | $17.8M | 2026-07-14 | 2.48% (57.25%) | 0xfbff675b12 | 83 | 0.0% | False | **PASS**  | medium |
| 8 | ORBIO | $12.3M | 2026-09-01 | 10.0% (17.57%) | creator | 148 | 10.0% | False | **BLOCK** T3_creator_holds_10.0%_>5% | medium |
| 9 | HOOKR | $9.9M | 2026-08-06 | 3.14% (86.04%) | 0x95422cf421 | 12 | 0.0% | False | **PASS**  | high |
| 10 | WALLET | $9.5M | 2026-07-10 | 2.0% (36.32%) | 0x04e41931aa | 154 | 0.0% | False | **PASS**  | medium |
| 11 | Claude | $5.6M | 2026-11-06 | 100.0% (100.0%) | 0x0d3d619ed8 | 3 | 0.0% | False | **BLOCK** T2_blockscout_Top1_100.0%_>50%_excl | high |
| 12 | Index | $4.3M | 2026-07-03 | 3.26% (24.43%) | 0x02be1f715c | 59 | 0.0% | False | **PASS**  | high |
| 13 | PRIORS | $3.3M | 2026-09-19 | 8.16% (13.78%) | 0x267444d099 | 181 | 0.0% | False | **PASS**  | medium |
| 14 | TORCH | $3.1M | 2026-10-10 | 1.93% (48.39%) | 0x6a6fbeadd8 | 131 | 0.0% | False | **PASS**  | medium |
| 15 | FABLES | $3.1M | 2026-10-20 | 72.73% (72.73%) | 0xc1d5adc963 | 2 | 0.0% | False | **BLOCK** T2_holder_count_2_<3 | high |
| 16 | MEME | $2.6M | 2026-09-03 | 3.06% (52.64%) | 0xe33b9840a5 | 66 | 0.0% | False | **PASS**  | medium |
| 17 | VRAX | $2.4M | 2026-09-29 | 8.16% (15.95%) | 0x267444d099 | 147 | 0.0% | False | **PASS**  | medium |
| 18 | DELTA | $2.3M | 2026-07-31 | 10.0% (40.55%) | 0xd0f7d8c6e9 | 110 | 0.0% | False | **PASS**  | high |
| 19 | BONER | $2.3M | 2026-08-20 | 2.11% (79.91%) | 0x6e78b70c21 | 36 | 0.0% | False | **PASS**  | medium |
| 20 | PIPEDOG | $2.2M | 2026-07-28 | 2.38% (31.92%) | 0x4c8ff71b1c | 380 | 0.0% | False | **PASS**  | medium |
| 21 | VOLT | $2.1M | 2026-09-18 | 100.0% (100.0%) | 0x507ed75ac4 | 1 | 0.0% | False | **BLOCK** T2_holder_count_1_<3 | high |
| 22 | FRONG | $2.0M | 2026-07-30 | 8.23% (28.42%) | 0x9c8ff2cb10 | 158 | 0.0% | False | **PASS**  | medium |
| 23 | WTH | $1.8M | 2026-08-04 | 5.66% (48.53%) | creator | 39 | 5.66% | False | **BLOCK** T3_creator_holds_5.7%_>5% | high |
| 24 | FOBO | $1.1M | 2026-10-26 | 5.0% (78.77%) | 0x51d217ecf7 | 81 | 0.0% | False | **PASS**  | high |
| 25 | ROBINCAT | $0.9M | 2026-08-31 | 31.47% (31.47%) | creator | 196 | 31.47% | False | **BLOCK** T3_creator_holds_31.5%_>5% | medium |
| 26 | BANDAR | $0.9M | 2026-11-09 | 5.22% (93.45%) | creator | 3 | 5.22% | False | **BLOCK** T3_creator_holds_5.2%_>5% | high |
| 27 | HARMONIC | $0.9M | 2026-08-29 | 49.1% (49.1%) | 0xad556fd8df | 56 | 0.0% | False | **PASS**  | medium |
| 28 | RAETO | $0.8M | 2026-10-12 | 8.16% (13.46%) | 0x267444d099 | 209 | 0.0% | False | **PASS**  | medium |
| 29 | musebook | $0.6M | 2026-09-16 | 15.0% (37.45%) | 0x91a2dae969 | 101 | 0.0% | False | **PASS**  | medium |
| 30 | CHUMP | $0.5M | 2026-07-31 | 0.5% (78.89%) | 0x447f434053 | 45 | 0.0% | False | **PASS**  | high |

## Breakdown by blocking rule (first reason, task-spec framing)

- T2 holder_count <3: **3** — MOW (1 holder, creator held 100%), FABLES (2), VOLT (1).
- T2 Blockscout Top1 >50% (excluded): **2** — TIBBIR (99.99%, deployer/vesting contract), Claude (100.0%, single EOA).
- T3 creator holds >5% (measured on-chain): **4** — ORBIO (10.0%), WTH (5.7%), ROBINCAT (31.5%), BANDAR (5.2%). In each case the creator IS the top holder. Warning-only in the live Robinhood T3 — see headline.
- T1 honeypot/blacklist/tax: **0**. T4 copycat: **0**. T2 GoPlus Top1 >15% EOA: **0** (no survivor's top holder at birth was an EOA over 15% except Claude's 100% EOA, which the Blockscout rule catches first).

## The exclusions fix, validated

Seven tokens flipped from BLOCK to PASS once the PoolManager / pool contract / burn
addresses are excluded from Top1 — every one of them because the raw top holder WAS the
infrastructure: CASHCAT 59.93% -> 2.0% (own pool), AI 57.25% -> 2.48% (PoolManager),
HOOKR 86.04% -> 3.14% (PoolManager), MEME 52.64% -> 3.06% (PoolManager), BONER 79.91% ->
2.11% (PoolManager), FOBO 78.77% -> 5.0% (PoolManager), CHUMP 78.89% -> 0.5% (own pool).
Without the exclusions, 7 of the top 30 survivors — including CASHCAT ($41.8M) and HOOKR
($9.9M) — would have blocked at birth on a number that measured the AMM, not a holder.
The exclusions are the single most valuable correction in this test.

## The 80% threshold question (from the blocked-token rescan)

Birth Top1% (excluded) across the 29 known tokens: 25 sit below 50%, 5 sit at 72.73% or
above (MOW 100%, TIBBIR 99.99%, Claude 100%, FABLES 72.73%, VOLT 100%). **No survivor
sits in the 50–72% band at birth.** An 80% line would have blocked exactly the same
survivors at birth as the 50% line (FABLES blocks on holder_count either way). So the
birth test does NOT support loosening 50% -> 80%: among survivors the two lines are
identical. The rescan's 50–77% false positives were measured hours after the block, in a
different population (blocked tokens, mostly non-survivors that pumped briefly) — the two
findings do not contradict each other, they describe different populations.

## Catch gate (partial)

First-hour MC estimates recovered for 25/30; 20 at/above the $20k T0 floor, 5 below it
(HOOKR, WALLET, Claude, DELTA, CHUMP — T0 itself would have filtered those before stage-2
ever ran), 5 missing (MOW, CASHCAT, NET, AI, BANDAR — no usable OHLCV). Buys/sells and
h1 volume counts are not recoverable historically, so the gate verdict is partial.
Related: MOW, VOLT and FABLES had almost no transfers at all in their first 30 minutes
(1, 2 and 3 transfers from inception) — the scanner likely would not have caught them that
early anyway, so their stage-2 BLOCK verdicts are partly academic.

## Conclusion

The current rules, with the exclusions, would have let **20 of the top 30 survivors**
through at birth (24 under the strict live code) and blocked 9 (5 strict). The blocks
that remain are extreme concentration, not borderline calls: a single holder at 99–100%
(TIBBIR, Claude), one holder total (MOW, VOLT), two holders (FABLES), or a creator
holding 5–31% (ORBIO, WTH, ROBINCAT, BANDAR — warning-only live). The rule set does not
systematically exclude survivors at birth; the exclusions fix was the difference between
blocking 7 survivors and blocking none of them on Top1. Two things would still have cost
us: the T3 creator rule, if it were ever enforced on Robinhood with measured data, would
block 4 more survivors — evidence AGAINST adding it; and the T0 gate itself would have
filtered at least 5 survivors for being too small in their first hour.

## Limits (read before quoting any number)

- **16 of 30 transfer windows hit the 10-page (1,000-transfer) cap** and are medium
  confidence: the earliest 1,000 transfers are complete, later ones in the window are
  missing, so holder counts are understated and a late-arriving big buyer could be
  missed. Top1 is likely still right (pool/deployer appear in the earliest transfers).
- **NET is UNKNOWN:** its first-ever token transfer is dated a day AFTER its earliest
  Dexscreener pair — the pool existed before any token movement, or the earliest pair
  is not the original pool. Either way there is no birth distribution to judge.
- **GoPlus T1/T3 fields are current proxies**, not birth data — GoPlus had no data at birth
  on Robinhood. A token clean now could have been a honeypot then, and vice versa.
- **Copycat FDV is current**, not at-birth; an older pair that is bigger now may not have
  been bigger then.
- **Top1 `is_contract` is current** (holders list now), not at birth; contract-creation
  timing was not checked per holder.
- **Survivorship bias is the whole test:** it answers 'would we have blocked the winners',
  not 'would we have caught them' — most survivors were below the T0 gate or had no
  early volume, and the test says nothing about the far larger population of tokens that
  died. Do not use it to claim the rules are safe in general.
- **V4 pools:** transfers to the PoolManager are visible in tokentx, so V4 birth
  distributions ARE reconstructed here — the earlier detective limit (poolId event logs)
  applied to per-pool earliest-buyer analysis, not to holder reconstruction.

Raw data: `birth-test-top30.json` (per-token records), scripts `birth_test.py`,
`birth_test_recompute.py`, logs `birth-test-run.log`, `birth-test-run2.log`,
`birth-test-recompute.log`.
