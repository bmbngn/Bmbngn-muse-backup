# Alts dataset — diverse 24-coin historical dataset (Track D, rescoped)

**Date:** 2026-11-27 · **Status:** DONE — all 24 coins verified, zero gaps, zero NaNs
**Scope:** replaces the cancelled 200-coin plan (token cost). 18 new coins + the 6 we already had.
**No scanner changes, no trading — data work only.**

## 1. The 24-coin list

Data source for all 24: Binance **spot** klines from `data.binance.vision` (same source/format as the
existing six, so the new coins are directly comparable). Selection criterion was **Binance USDT
perpetual** liquidity (verified live 2026-11-27 via the TradingView scanner universe: 767 USDT perps)
plus klines history back to Sep 2024. Perp 24h volumes below are from that same 2026-11-27 check.

| Category | Coins (new) | Why this category (one line) |
|---|---|---|
| Majors (existing) | BTC, ETH, BNB | The majors the model already trains on; the baseline everything else is measured against. |
| Meme (existing) | PEPE | The purest sentiment-driven coin; the launch-scanner/radar world in miniature. |
| Layer-1 (existing) | SOL | High-beta L1, the chain most new runners launch on. |
| DeFi/oracle (existing) | LINK | DeFi bellwether + oracle; bridges the majors and the alt categories. |
| **AI** | **TAO, RENDER, FET** | The scanner's setups increasingly come from AI narratives; these are the three largest AI perps with full history. |
| **Gaming** | **AXS, SAND, IMX** | Gaming tokens are a recurring scanner category with distinct boom-bust cycles; the original liquid gaming perps. |
| **Layer-2** | **ARB, OP, STRK** | L2s are the highest-beta majors-adjacent group; the three largest L2 perps. |
| **RWA** | **PENDLE, QNT, POLYX** | Tokenised-asset coins behave differently again (TradFi-news driven); thinnest Binance category — see substitutions. |
| **DePIN** | **FIL, AR, THETA** | Physical-infra tokens move on a different cycle (network/hardware growth, not pure speculation). |
| **DeFi** | **UNI, AAVE, INJ** | The scanner's bread-and-butter alt category; the three most liquid DeFi perps. |

### Per-coin detail (new 18)

| Coin | Category | Perp 24h vol, 2026-11-27 | First bar | Last bar |
|---|---|---|---|---|
| TAO | AI | $23.5M | 2024-09-01 | 2026-11-26 23:45 UTC |
| RENDER | AI | $3.0M | 2024-09-01 | 2026-11-26 23:45 UTC |
| FET | AI | $20.4M | 2024-09-01 | 2026-11-26 23:45 UTC |
| AXS | Gaming | $1.4M | 2024-09-01 | 2026-11-26 23:45 UTC |
| SAND | Gaming | $3.8M | 2024-09-01 | 2026-11-26 23:45 UTC |
| IMX | Gaming | $0.6M | 2024-09-01 | 2026-11-26 23:45 UTC |
| ARB | Layer-2 | $17.2M | 2024-09-01 | 2026-11-26 23:45 UTC |
| OP | Layer-2 | $6.5M | 2024-09-01 | 2026-11-26 23:45 UTC |
| STRK | Layer-2 | $4.5M | 2024-09-01 | 2026-11-26 23:45 UTC |
| PENDLE | RWA | $3.2M | 2024-09-01 | 2026-11-26 23:45 UTC |
| QNT | RWA | $10.1M | 2024-09-01 | 2026-11-26 23:45 UTC |
| POLYX | RWA | $0.6M | 2024-09-01 | 2026-11-26 23:45 UTC |
| FIL | DePIN | $16.9M | 2024-09-01 | 2026-11-26 23:45 UTC |
| AR | DePIN | $1.6M | 2024-09-01 | 2026-11-26 23:45 UTC |
| THETA | DePIN | $1.2M | 2024-09-01 | 2026-11-26 23:45 UTC |
| UNI | DeFi | $67.7M | 2024-09-01 | 2026-11-26 23:45 UTC |
| AAVE | DeFi | $27.6M | 2024-09-01 | 2026-11-26 23:45 UTC |
| INJ | DeFi | $24.3M | 2024-09-01 | 2026-11-26 23:45 UTC |

Existing six (verified present, not re-downloaded): BTC ($4,638.9M perp 24h), ETH ($2,779.2M),
BNB ($86.1M), SOL ($481.3M), LINK ($47.1M); PEPE perp 24h not in the 2026-11-27 partial snapshot
but verified a liquid perp with full history in earlier batches. All six run 2024-09-01 →
2026-11-25 23:45 UTC (one day behind the new coins — they were downloaded in earlier batches;
see §4 note).

### Substitutions (3) — all recorded, none silent

| Slot | Original pick | Why it failed | Replacement |
|---|---|---|---|
| RWA #2 | ONDO | Perp exists ($10.9M/24h) but Binance spot klines on data.binance.vision only start **2025-04** — no Sep 2024 history. | **QNT** — perp $10.1M/24h, full history from 2024-09-01. Quant/Overledger is tokenisation/interop infra, the closest liquid RWA-adjacent perp with full history. |
| RWA #3 | OM (MANTRA) | **Perp delisted** from Binance (not in the 767-perp TV universe); spot still trades but the selection rule is perp liquidity. | **POLYX** — perp $0.6M/24h, full history from 2024-09-01. Thin — flagged, not hidden: it is the only remaining RWA perp on Binance with full Sep 2024 history (MKR perp also delisted; CFG klines start 2026-03; XDC/TRADE have no Binance perp). |
| DePIN #3 | HNT | **Gone from Binance entirely** — no perp, and spot klines 404 for Sep 2024 (delisted). | **THETA** — perp $1.2M/24h, full history from 2024-09-01. Decentralised video/edge compute, a genuine DePIN name, and 3× the perp volume of the other backup (IOTX $0.2M). LPT ($0.4M, full history) is the next backup if THETA is ever questioned. |

Rejected backups, for the record: CFG (perp yes, klines start 2026-03), MKR (perp delisted),
XDC/TRADE (no Binance perp, no klines), AKT (perp yes, no Binance spot klines at all),
MNT (no Binance perp, no klines).

## 2. What was downloaded

- **18 new coins × 3 intervals (15m, 1h, 4h)** = 54 coin-interval series.
- **2,808 zip files** downloaded (26 monthly Sep 2024–Oct 2026 + 26 daily Nov 1–26, 2026, per interval).
  The 6 existing coins were verified present (51 files each per interval) and **not** re-downloaded.
- Source: `https://data.binance.vision/data/spot/{monthly|daily}/klines/<SYMBOL>/<iv>/…`
  (host is `data.binance.vision`, not `data-api.binance.vision`).
- The only failures: **54× HTTP 404, all the same files — the Nov 27 daily zips** (one per coin per
  interval). Binance publishes a day's daily zip the next day, so Nov 27 did not exist yet at
  download time (2026-11-27 ~16:30 WIB). Re-running `download_alts.py` picks them up — the script
  skips existing files, so it is safe to re-run any time.

Storage: `~/workspace/gate-scanner/research/data/{coin}_klines{15,1h,4h}/` (durable, never /tmp).

## 3. Verification manifest

Verified with `verify_alts.py` (reads every zip, one file at a time, light RAM): timestamps
normalised per file — some 2025 files store `open_time` in **microseconds**, the rest in
milliseconds; both units were seen and normalised to ms. Monotonicity, expected step
(900s / 3600s / 14400s), duplicates, NaN/Inf in OHLCV, and malformed rows all checked.

| Interval | Bars (24 coins) | Gaps (missing bars) | Dupes | NaN rows | Bad rows |
|---|---|---|---|---|---|
| 15m | **1,881,792** | 0 | 0 | 0 | 0 |
| 1h | 470,448 | 0 | 0 | 0 | 0 |
| 4h | 117,612 | 0 | 0 | 0 | 0 |
| **All** | **2,469,852** | **0** | **0** | **0** | **0** |

Per-coin bars (identical for every coin in its group, because all series are gap-free):
- New 18: 15m **78,432** · 1h **19,608** · 4h **4,902** each (2024-09-01 → 2026-11-26).
- Existing 6: 15m **78,336** · 1h **19,584** · 4h **4,896** each (2024-09-01 → 2026-11-25).
- The 15m total **1,881,792 is inside the ~2M candle ceiling** (the ceiling counts 15m only;
  1h/4h are on top, as specified). The earlier estimate of ~466k 15m bars for the six checks out
  (6 × 78,336 = 470,016).

Full per-coin manifest: `manifest.json` alongside this report (coin, category, interval, files,
bars, gaps, dupes, NaN/bad rows, timestamp units seen, first/last bar UTC).

## 4. Costs

| Item | Value |
|---|---|
| Download time | **912 s (~15 min)**, 2026-11-27 ~16:28–16:44 WIB — finished well before the 20:30–22:30 live-scan pause window, so no pause was needed |
| Files downloaded | 2,808 zips (18 coins × 156) |
| Download size / disk used (new 18) | **~83 MB** on disk (85,196 KB zipped) |
| Whole research data dir now | 402 MB (mostly the six majors' 1m data from earlier batches) |
| Free disk before → after | 140 GB → 140 GB (`df -h`, 150 GB volume, never near the 5 GB stop line) |
| Verification time | ~34 s for all 24 coins × 3 intervals |

## 5. What this unlocks

- **Training on diverse categories, not just majors.** Every model so far (ML-150, MDPI pipeline,
  Flores harness, HAR-RV, channel test) trained and tested on 6 coins that are 3 majors + a meme +
  an L1 + an oracle. The live scanners' setups come from alts across many categories. A model that
  only ever saw BTC/ETH/BNB behaviour has never been asked whether its signal survives on a gaming
  token in a dead market or an RWA coin on TradFi news. Now it can be asked — 4× the coins, 6
  categories, same 26-month window.
- **Category-level behaviour differences, measured not assumed.** With 3 coins per category we can
  finally split results by category: does the 1h breakout fade hold on gaming but not on L2s? Is
  vol-scaling (v10) calibrated right for thin RWA names like POLYX vs liquid DeFi like UNI? Is the
  Flores-harness verdict (ensemble ≈ chance) a majors artefact or universal? Each category is its
  own falsification test.
- **A broader universe for future walk-forwards.** 24 coins × 26 months gives ~1.88M 15m bars —
  enough to run purged walk-forwards per category and pooled, with honest out-of-sample slices
  (e.g. train on 4 categories, test on the other 2) that the 6-coin set could never support.
- **Cheap to extend.** The pipeline is resumable per coin/month (`download_alts.py`,
  `verify_alts.py`); adding a 25th coin or topping up Nov 27+ is one command. Volume is inside
  the candles; Google Trends and other new data are Track C's job and do not count toward the
  ~2M ceiling.

## 6. Notes / caveats

- **Spot klines, perp selection.** The data is Binance spot klines (the only thing
  data.binance.vision serves, and what the existing six use); coins were *selected* for liquid
  USDT perps. Spot-vs-perp basis is not in the data — same limitation as the existing six.
- **Thin tail.** POLYX ($0.6M perp 24h) and IMX ($0.6M) are the thinnest names; they are in the
  set because their categories have no more-liquid alternative with full history. Any
  category-level result driven by POLYX alone should be treated as one thin coin, not "RWA".
- **One-day lag on the old six.** Existing coins end Nov 25, new coins Nov 26. Top up the six
  with `download_link.py`-style daily zips (Nov 26–27) before any pooled run that needs a common
  end date — or just truncate everything to Nov 25.
- **Nov 27 daily zips** (54 files) do not exist yet; re-run `download_alts.py` after Nov 28 to
  collect them, then re-run `verify_alts.py`.

## Files

- `~/workspace/gate-scanner/research/alts-dataset/alts-dataset-2026-11-27.md` — this report
- `~/workspace/gate-scanner/research/alts-dataset/download_alts.py` — downloader (resumable)
- `~/workspace/gate-scanner/research/alts-dataset/verify_alts.py` — verifier (timestamps, gaps, NaNs)
- `~/workspace/gate-scanner/research/alts-dataset/verify_picks.py`, `check_subs.py`, `check_rwa2.py` — pick verification (perp + history checks)
- `~/workspace/gate-scanner/research/alts-dataset/picks_verification.json` — raw pick-check results
- `~/workspace/gate-scanner/research/alts-dataset/download_log.json` — per-coin download log
- `~/workspace/gate-scanner/research/alts-dataset/manifest.json` — full 72-series verification manifest
- `~/workspace/gate-scanner/research/data/{tao,render,fet,axs,sand,imx,arb,op,strk,pendle,qnt,polyx,fil,ar,theta,uni,aave,inj}_klines{15,1h,4h}/` — the zips
