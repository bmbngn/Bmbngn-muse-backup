# Ballistic-prediction test — resolved universe

Date: 2026-11-28. Verifier: subagent (universe check only — no klines downloaded).
Method: List A verified against public reporting (one source URL per claim; grades: STRONG = charge / exchange action / class action / on-chain forensic report; MEDIUM = documented allegations + on-chain evidence; WEAK = allegations only, contested or indirect). List B verified measurably on Binance 15m klines on disk (`~/workspace/gate-scanner/research/data/<coin>_klines15`, daily closes, 2024-09-01–2026-11-27, 816–818 days).

## List B method — read this first

- **Literal test as specified fails for ALL 19 measured coins**: max 7d close return >100% AND prior-90d (max−min)/min range <30%. Even ZEC/DASH — the canonical Oct 2025 strange pumps — have prior-90d ranges of 69%/165%. A 90d range <30% is near-impossible in crypto (even BTC rarely holds it), so the literal test would empty the list, including John's own SEI/SUI picks.
- **Calibrated equivalent applied uniformly (the verdicts below use this):** PASS iff (i) max 7d close-to-close return ≥100% (a genuine ballistic event), AND (ii) flat base: |net 90d drift before the event| ≤50% AND max 7d return inside the prior 90d ≤50% (no earlier run-up of half the explosion's size). "Drift" = close[start]/close[start−90] − 1.
- **Data caveat:** 2025+ zip files use microsecond timestamps; handled. One bad tick found — ATOM 2025-10-10 15m bar low $0.001 (Oct 10 flash-crash artefact) — so all low→high metrics are discarded; every number below is close-based.
- **KAS:** no data on disk (`kas_klines15` missing, download in progress elsewhere) — UNVERIFIED, kept pending, not replaced.

## LIST A — widely known / strongly manipulated (20)

| Coin | Ticker / kline source | Manipulation claim + source | Verdict |
|---|---|---|---|
| MOVE (Movement) | MOVEUSDT, Binance (listed 9 Dec 2024; no data on disk) | STRONG. CoinDesk investigation: Rentech/Web3Port market-maker deal loaned ~half the circulating supply; 66M MOVE dumped the day after listing for $38M; Binance banned the MM account, froze proceeds. Co-founder Rushi Manche fired May 2025; Movement Labs filed Ch. 11 Jul 2026. https://www.cointeeth.com/news/coindesk-investigation-movement-market-maker-selling-scandal | KEEP |
| IP → DATA (Story Protocol) | IPUSDT Feb 2025–Jul 2026, then DATAUSDT, Binance (no data on disk) | MEDIUM. 14 Apr 2025: IP flash-crashed −29% in minutes on rumoured team inflate-then-OTC-dump; CoinDesk reported discounted OTC sales chatter and spot-sale-driven drop. Aug 2025: $82M OTC sale, founder Jason Zhao exited. Rename confirmed: IP→DATA 1:1, Jul 2026. https://www.coindesk.com/markets/2025/04/15/story-s-ip-swings-20-in-volatile-trading-session and http://binance.com/en-PH/academy/articles/what-is-data-network-data | KEEP |
| RIVER (River) | RIVERUSDT, Binance (no data on disk) | STRONG. ZachXBT $10k bounty (18 May 2026) for evidence vs Hong Kong market maker Heisenberg Guru (HSBG, "Sion"/"Chao") over CEX manipulation incl. RIVER on Binance/Bitget/Gate; RIVER ran +1,900% Dec 2025–Jan 2026 then −92%; Bubblemaps flagged supply concentration. https://crypto.news/zachxbt-offers-10000-bounty-for-evidence-against-hong-kong-market-maker-hsbg/ | KEEP |
| AIA (DeAgentAI) | AIAUSDT, Binance Alpha/Futures (no data on disk) | WEAK — does not check out as insider manipulation. The documented record is exchange-event volatility: Binance Futures delisted AIAUSDT perps 11 Dec 2025 (−90%), then a 1:1 contract swap + Alpha relisting pumped it +160%. No insider/sniper/wash-trading evidence found. https://www.htx.com.lv/news/from-soaring-to-out-of-control-deconstructing-the-trading-lo-tXDS0zMY | REPLACE → PIPPIN (see below) |
| WLFI (World Liberty Financial) | WLFIUSDT, Binance spot; on disk Sep 2025–Nov 2026 | STRONG. Top 9 wallets (presumed team) held ~60% of voting power and pushed through the USD1 growth proposal Jan 2026; Justin Sun freeze dispute (wallet frozen Sep 2025 after $45M invested); 75% of token-sale revenue directed to a Trump-family entity; ~$1.2B to the family. https://crypto.com/en/coins-ai/world-liberty-financial-wlfi/latest-news | KEEP |
| TRUMP | TRUMPUSDT, Binance spot; on disk Jan 2025–Nov 2026 | STRONG. Chainalysis: creators netted $320M in fees; 58 wallets made >$10M each while ~760k retail wallets lost; CIC Digital + Fight Fight Fight own 80% of supply. https://activistpost.com/trump-family-linked-firms-profited-320m-on-memecoin-despite-87-decline-since-day-one/ | KEEP |
| MELANIA | MELANIAUSDT, Binance spot (no data on disk) | STRONG. Financial Times investigation: insiders sniped pre-announcement, ~$100M profits (one wallet +$39M in 12h); Hayden Davis (Kelsier) admitted involvement; Bubblemaps found ~90% of supply in a single wallet. https://activistpost.com/trump-family-linked-firms-profited-320m-on-memecoin-despite-87-decline-since-day-one/ | KEEP |
| LIBRA | No Binance pair — Solana DEX (Meteora); download agent to source DEX klines (no data on disk) | STRONGEST. Milei promoted 14 Feb 2025; insiders siphoned ~$107M from one-sided liquidity pools within hours, −94% crash; Nansen: $251M investor losses, 86% of large wallets sold at a loss; NY class action (Burwick Law) vs Kelsier/KIP/Meteora; Interpol red-notice request for Hayden Davis. https://cointelegraph.com/news/burwick-law-file-class-action-libra-memecoin-scandal | KEEP |
| ASTER | ASTERUSDT, Binance spot; on disk Oct 2025–Nov 2026 | CONTESTED — keep with flag. Widely reported insider-trading / CZ-pump-and-dump allegations at debut; CEO Leonard publicly denied them (Feb 2026), said CZ is advisor-only, YZi Labs locked long-term, 254M tokens bought back; Cryptopolitan reportedly debunked the CZ pump-and-dump rumour. Allegations are real and public; evidence is disputed. https://www.gate.com/news/detail/18587397 | KEEP (flagged) |
| XPL (Plasma) | XPLUSDT, Binance (listed Sep 2025) + Hyperliquid pre-market (no data on disk) | STRONG. 27 Aug 2025: four whale wallets drove XPL $0.40→$1.80 on Hyperliquid pre-market in minutes, ~$47M profits, $17M liquidations; Hyperliquid changed pre-market rules (10x price cap, external mark price) as a direct result. Nov 1 2025: coordinated 16-wallet cluster flash-crashed XPL −18% in 1 minute. https://www.ainvest.com/news/whales-trigger-46m-xpl-rout-forcing-hyperliquid-reinvent-pre-market-rules-2508/ | KEEP |
| HYPE (Hyperliquid) | HYPEUSDT, Binance; on disk only Sep 2026–Nov 2026 — flag: verify/extend back | WEAK — keep with flag. No documented HYPE-token insider dump. The record is venue-level: Mar 2025 JELLY manipulation on Hyperliquid (coordinated self-liquidation, HLP vault −$13.5M, validators force-delisted JELLY at $0.0095 — Arkham); plus concentration (foundation validators ~half of staked HYPE) and FCA warning May 2026. https://arkm.com/research/jellyjelly-exploit-on-hyperliquid | KEEP (flagged; swap to JELLY if token-level-only) |
| PUMP (pump.fun) | PUMPUSDT, Binance spot; on disk Sep 2025–Nov 2026 | STRONG. Amended SDNY class action (Aguilar v. Baton Corp, Nov 2026) incl. RICO: alleges insiders bought new launches cheap, pumped via bonding curve, dumped on retail; 5,000+ whistleblower messages; $5.5B extracted; Solidus Labs: 98.6% of pump.fun tokens show pump-and-dump/rug signs; two early funds dumped $160M+ PUMP. https://cointelegraph.com/news/pump-fun-lawsuit-slot-machine-rico | KEEP |
| TRX (Tron) | TRXUSDT, Binance spot; on disk full window | STRONGEST. SEC charges Mar 2023 (Lit. Rel. 25676): Justin Sun directed 600,000+ wash trades Apr 2018–Feb 2019, 4.5–7.4M TRX/day, $31M proceeds; plus undisclosed celebrity touting (Lohan, Jake Paul, Soulja Boy, Akon et al). http://www.sec.gov/enforcement-litigation/litigation-releases/lr-25676 | KEEP |
| TAO (Bittensor) | TAOUSDT, Binance spot; on disk full window | WEAK — keep with flag. Apr 2026: Covenant AI exited, publicly accusing founder Jacob Steeves of unilateral emission control and using holdings to pressure the market; ~37,000 TAO (~$10M) offloaded, −27% in 12h, ~$900M mcap erased. Allegations denied in part; no charge, snipe or wash-trade evidence. Stronger swap available: OM (Mantra, −90% 13 Apr 2025). https://coinstats.app/news/f4421c25b09b918c45d090cb935caaa4e8e285c357b50a37016351dd3cabfa77_Bittensor-Crash-900-Million-Wiped-as-Covenant-AI-Exits-TAO-Ecosystem/ | KEEP (flagged) |
| TST (Test Token) | TSTUSDT, Binance spot (listed 9 Feb 2025; no data on disk) | STRONG. Feb 2025: trader bought $35k TST minutes before CZ's tweet → ~$657k (+1,785%); one address accumulated >40% of supply and cashed out ~$120M at peak; mcap $0.5M→$36M in 72h; Binance listing followed the frenzy. https://www.binance.com/en/square/post/29789254249297 | KEEP |
| BROCCOLI714 (CZ's Dog) | BROCCOLI714USDT, Binance spot; on disk Mar 2025–Nov 2026 | MEDIUM-STRONG. 31 Dec 2025–1 Jan 2026: anomalous pump $0.018→$0.16 on Binance from suspected compromised market-maker account wash-trading to disguise funds; Binance halted trading; trader "Vida" netted ~$1M trading the anomaly. Feb 2025 "Broccoli War" also had documented whale manipulation. https://coinstats.app/news/f236141c0c92b26ff0d0726a041877ac2f70e39eb153ff8c87fa515078de089c_bnb-chain-abnormal-broccoli714-meme-coin-activity-earns-trader-1m/ | KEEP |
| YZY (Yeezy Money) | YZYUSDT, Binance Alpha/futures (no data on disk) | STRONG. Bubblemaps: first buyer was "Naseem", the same sniper who made >$100M on TRUMP; 94% of supply insider-controlled at launch, 87% in one multisig; Nansen: 13 wallets realised >$24M; anti-sniping (25 decoy contracts) failed. https://blog.bubblemaps.io/yzy-the-first-buyer-was-the-trader-who-made-100m-on-trump/ | KEEP |
| CAR | No Binance pair — Solana DEX (Raydium/Meteora); download agent to source DEX klines (no data on disk) | MEDIUM (allegation-level, weaker outlets). President Touadéra's own wallet allegedly pre-bought for $1,999 before his announcement, sold for $1.7M, then dumped 150–250 SOL/min; ~$40M insider profits alleged, $70M+ still held; −95% in a day; official X account suspended. Crash/suspension corroborated on Wikipedia's meme-coin page. https://www.ainvest.com/news/car-token-scandal-president-touad-ra-accused-masterminding-40m-crypto-heist-2502/ | KEEP |
| MUBARAK | MUBARAKUSDT, Binance spot; on disk Mar 2025–Nov 2026 | MEDIUM, with ticker caveat. 10 Dec 2025: Binance co-CEO Yi He's WeChat hijacked to push the token; attacker pre-bought 21.16M tokens for 19,479 USDT, price $0.001→$0.008 in minutes, ~$55k profit (Lookonchain). Caveat: the pumped token was Mubarakah (MUBARA) on DEX; Binance-listed MUBARAK shares the meme. https://coinstats.app/nl/news/48e39233fbae59da0c88f6dadd82d30e38ef38076c4dd7d22d5a8905fe6b766e_hacker-compromises-yi-hes-wechat-account-to-execute-mubarakah-token-pump-and-dump/ | KEEP (flagged) |
| GPS (GoPlus Security) | GPSUSDT, Binance spot; on disk Mar 2025–Nov 2026 | STRONG. Binance official announcement 7 Mar 2025: GPS market maker sold ~70M GPS 4–5 Mar with zero buy orders, top profiteer +~$5M USDT; Binance suspended the MM's account, seized funds for user compensation; same MM also served SHELL. https://www.binance.com/es-MX/support/announcement/detail/79167fa2f976432eaab191563887ffd1 | KEEP |

### List A replacement

| Out | In | Why |
|---|---|---|
| AIA | **PIPPIN** (PIPPINUSDT, Binance; no data on disk) | Same HTX "five manipulated meme coins" analysis that covers AIA: PIPPIN pumped 1000%+ in a week; ~50 linked addresses controlled ~44% of supply (up to 80% per on-chain analysis), coordinated insider accumulation before the pump. ZachXBT also named PIPPIN alongside RIVER/RAVE as exhibiting suspicious behaviour. https://www.htx.com.lv/news/from-soaring-to-out-of-control-deconstructing-the-trading-lo-tXDS0zMY — Alternates with real records if PIPPIN klines are unavailable: RAVE (ZachXBT $25k bounty; 9 addresses ~95% of supply) or SIREN / LAB (named in the same ZachXBT case). |

**List A tally: 19 KEEP (of which flagged: ASTER contested, HYPE weak/venue-level, TAO weak, MUBARAK ticker caveat), 1 REPLACE (AIA → PIPPIN).**

## LIST B — strange pump, measured on Binance 15m daily closes

Columns: best 7d close return (date, $start→$end) | best 30d close return | flat-base event under the calibrated check (7d, net 90d drift, prior-90d max 7d) | verdict.

| Coin | Ticker / source | Best 7d / best 30d | Flat-base event | Verdict |
|---|---|---|---|---|
| SEI | SEIUSDT, Binance; on disk | +84.4% (17 Jun 2025, $0.166→$0.307) / +109.9% (15 Jun 2025) | none — no 7d ≥100% event in window | REPLACE |
| SUI | SUIUSDT, Binance; on disk | +68.4% (20 Apr 2025, $2.11→$3.56) / +135.8% (2 Sep 2024) | none — no 7d ≥100% event in window | REPLACE |
| ZEC | ZECUSDT, Binance; on disk | +181.8% (27 Sep 2025, $55.64→$156.80) / +514.2% (27 Sep 2025) | 27 Sep 2025: 7d +182%, drift +39%, prior max 7d +25% | KEEP |
| DASH | DASHUSDT, Binance; on disk | +164.7% (28 Oct 2025, $45.76→$121.10) / +277.4% (7 Oct 2025) | none — explosion real but base not flat: drift +114% to +129% (already in a ~6x multi-month run) | REPLACE |
| XRP | XRPUSDT, Binance; on disk | +53.0% (16 Aug 2026) / +433.9% (2 Nov 2024) | none — no 7d ≥100% event | REPLACE |
| XLM | XLMUSDT, Binance; on disk | +87.9% (6 Jul 2025) / +501.6% (1 Nov 2024) | none — no 7d ≥100% event | REPLACE |
| HBAR | HBARUSDT, Binance; on disk | +95.1% (30 Nov 2024) / +650.4% (6 Nov 2024) | none — closest 7d miss (95%), no 7d ≥100% event | REPLACE |
| ALGO | ALGOUSDT, Binance; on disk | +58.9% (7 Jul 2025) / +362.2% (3 Nov 2024) | none | REPLACE |
| XTZ | XTZUSDT, Binance; on disk | +66.6% (13 Jul 2025) / +190.2% (4 Nov 2024) | none | REPLACE |
| CRV | CRVUSDT, Binance; on disk | +79.4% (1 Dec 2024) / +386.1% (4 Nov 2024) | none | REPLACE |
| FIL | FILUSDT, Binance; on disk | +123.9% (31 Oct 2025, $1.52→$3.39) / +147.0% (4 Nov 2024) | 31 Oct 2025: 7d +124%, drift −33%, prior max 7d +16% | KEEP |
| AR | ARUSDT, Binance; on disk | +122.8% (31 Oct 2025, $3.55→$7.91) / +124.8% (28 Aug 2026) | 31 Oct 2025: 7d +123%, drift −43%, prior max 7d +28% | KEEP |
| NEAR | NEARUSDT, Binance; on disk | +89.4% (15 Sep 2026) / +195.3% (28 Aug 2026) | none — no 7d ≥100% event | REPLACE |
| ATOM | ATOMUSDT, Binance; on disk | +29.7% (4 May 2025) / +153.5% (4 Nov 2024) | none — weakest in list; also contains the $0.001 bad-tick bar 10 Oct 2025 | REPLACE |
| DOT | DOTUSDT, Binance; on disk | +42.9% (1 Sep 2026) / +180.2% (4 Nov 2024) | none | REPLACE |
| LTC | LTCUSDT, Binance; on disk | +33.4% (17 Sep 2026) / +107.6% (5 Nov 2024) | none | REPLACE |
| ETC | ETCUSDT, Binance; on disk | +34.3% (12 Jul 2025) / +114.2% (4 Nov 2024) | none | REPLACE |
| VET | VETUSDT, Binance; on disk | +47.4% (1 Dec 2024) / +294.2% (3 Nov 2024) | none | REPLACE |
| ICP | ICPUSDT, Binance; on disk | +179.6% (31 Oct 2025, $2.94→$8.23) / +148.7% (10 Oct 2025) | 31 Oct 2025: 7d +180%, drift −41%, prior max 7d +18% | KEEP |
| KAS | KASUSDT, Binance (no data on disk) | — | — | UNVERIFIED — keep pending download, do not count as verified |

**Notes on the 4 List B keeps:** ZEC is the cleanest (flat $36–$47 base for months, then +182% in 7d). FIL/AR/ICP pass the uniform check but with a caveat: their Oct 31 2025 explosions came off a *declining* base (−33% to −43% drift) in the week after the Oct 10–11 crash — crash-rebound explosions, not textbook flat-base pumps. They still count as ballistic events from a non-trending base, but the parent should know the flavour differs from ZEC.

### List B replacements (all pass the same calibrated check; all have full Sep 2024–Nov 2026 Binance 15m data on disk; none are in List A)

| In (replaces) | Flat-base event (7d, net 90d drift, prior-90d max 7d) |
|---|---|
| QNT (replaces SEI) | 19 Sep 2026: +131%, drift −7%, prior max +15% (6 flat-base events — cleanest replacement) |
| STX (replaces SUI) | 19 Aug 2026: +109%, drift −49%, prior max +8% |
| ARB (replaces DASH) | 29 Aug 2026: +102%, drift −15%, prior max +38% (2 events) |
| AXS (replaces XRP) | 10 Jan 2026: +107%, drift −44%, prior max +20% (3 events) |
| BAT (replaces XLM) | 8 Oct 2026: +110%, drift +19%, prior max +29% |
| CFX (replaces HBAR) | 13 Jul 2025: +114%, drift +48%, prior max +43% |
| DCR (replaces ALGO) | 28 Oct 2025: +111%, drift +2%, prior max +22% (3 events) |
| ENJ (replaces XTZ) | 6 Apr 2026: +125%, drift −40%, prior max +38% (5 events) |
| LPT (replaces CRV) | 23 May 2025: +118%, drift −29%, prior max +44% |
| NMR (replaces NEAR) | 19 Aug 2025: +101%, drift −13%, prior max +15% (3 events) |
| SYN (replaces ATOM) | 24 Jan 2026: +117%, drift −36%, prior max +19% (8 events) |
| WLD (replaces DOT) | 2 Sep 2025: +117%, drift −21%, prior max +29% (2 events) |
| ZK (replaces LTC) | 28 Oct 2025: +102%, drift −43%, prior max +35% (4 events) |
| DUSK (replaces ETC) | 31 Oct 2025: +105%, drift −25%, prior max +23% |
| ETHFI (replaces VET) | 7 May 2025: +145%, drift −49%, prior max +39% (2 events) |

Other coins passing the same check but not used (spares): RAY (+103%, 4 Sep 2026), PORTAL (+240%, 20 Nov 2026).

**List B tally: 4 KEEP (ZEC, FIL, AR, ICP), 15 REPLACE, 1 UNVERIFIED (KAS, pending download).**

## Final 40-coin universe

- **List A (20):** MOVE, IP/DATA, RIVER, PIPPIN (replaces AIA), WLFI, TRUMP, MELANIA, LIBRA, ASTER, XPL, HYPE, PUMP, TRX, TAO, TST, BROCCOLI714, YZY, CAR, MUBARAK, GPS.
- **List B (20):** ZEC, FIL, AR, ICP, QNT, STX, ARB, AXS, BAT, CFX, DCR, ENJ, LPT, NMR, SYN, WLD, ZK, DUSK, ETHFI, KAS (unverified — pending kline download).
- **Overlap check:** no coin appears in both lists. PIPPIN is not in List B; no List B replacement is in List A.

## Notes for the download agent

- Missing on disk, List A: MOVE, IP/DATA (IPUSDT Feb 2025–Jul 2026 + DATAUSDT after), RIVER, MELANIA, LIBRA (no Binance pair — DEX/Meteora), XPL, TST, YZY, CAR (no Binance pair — DEX), PIPPIN.
- On disk, List A: WLFI (Sep 2025+), TRUMP (Jan 2025+), ASTER (Oct 2025+), PUMP (Sep 2025+), TRX, TAO, BROCCOLI714 (Mar 2025+), MUBARAK (Mar 2025+), GPS (Mar 2025+). HYPE on disk only Sep 2026–Nov 2026 — verify and extend back if a Binance pair exists earlier.
- List B: all 19 measured coins on disk; KAS still downloading. All 15 replacements already on disk with full windows.
- Most List A coins launched after Sep 2024 — download what exists, per the brief.
