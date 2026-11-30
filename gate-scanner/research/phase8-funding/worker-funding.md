# Phase 8 — Worker A: Funding data + yield distribution

**Track:** funding-rate history only (worker A). No basis, no backtest, no scanner changes.
**Date fetched:** 2026-11-27 ~20:16–20:21 UTC (2026-11-28 ~03:16–03:21 WIB).
**Source:** Gate.io public API, no key. Endpoint `GET /api/v4/futures/usdt/funding_rate?contract=<X>&limit=1000&from=<A>&to=<B>` — the same endpoint `gate_scan.py` uses (`/funding_rate?contract=...&limit=30`), with `from`/`to` added for history. Transport: curl first, urllib fallback (same pattern as `fetch()` in `gate_scan.py`).

## Funding window (explicit, no extrapolation)

- **Window: 2026-06-01 00:00 UTC → 2026-11-27 16:00 UTC** (8h coins) / **20:00 UTC** (4h coins). 180 days.
- **The 180-day wall is real and server-enforced:** `from` more than 180 days before `to` returns HTTP 400 `{"label":"INVALID_PARAM_VALUE","message":"from time exceeds 180-day limit"}`. Verified by probing. Funding before 2026-06-01 is **not available** from this endpoint, so the funding window is shorter than the Jul 2025–Nov 2026 Phase 7 window and **must not be extrapolated backwards**.
- Without `from`/`to`, the endpoint returns only the last ~30 days (~90 settlements); `from`/`to` is what unlocks the full 180 days.
- No lookahead: every rate is used only at/after its own settlement timestamp. Settlement timestamps are 00:00/08:00/16:00 UTC (8h coins) with occasional ±1–3 s jitter; 00:00/04:00/08:00/12:00/16:00/20:00 UTC (4h coins).

## Formula

Annualized gross funding yield of holding the delta-neutral hedge continuously
(long spot + short perp, collecting funding when positive, paying when negative):

```
annualized gross yield = mean funding rate per settlement × settlements/day × 365
```

**Correction to the task's stated formula (flagged, not silently applied):** the task
states `mean × 3 settlements/day × 365`. That is correct for the 19 coins on an **8-hour**
funding interval, but **5 coins settle every 4 hours (6/day)** — confirmed via
`/futures/usdt/contracts/<X>` (`funding_interval`: 14400 vs 28800). Applying ×3 to them
would understate their yield by exactly half (e.g. IMX would read +4.29% instead of
+8.57%). The table below uses the correct per-coin settlements/day; `stats.json` also
carries an `ann_pct_task_formula` column (×3 for all) so the difference is auditable.
Gross means before any costs: no trading fees, no borrow/spot-holding cost, no
slippage — worker C's net-yield work must subtract those.

## Coverage: 24 of 24 coins have usable funding data

No coin in the universe lacks a Gate perp or funding history. All 24 returned a
complete, gap-free series over the full 180-day window (verified: no duplicate
timestamps, no interval gap > interval+10 s in any coin).

| Coin | Settlements | Interval |
|---|---|---|
| 19 coins (BTC, ETH, BNB, PEPE, SOL, LINK, FET, AXS, SAND, ARB, OP, PENDLE, QNT, FIL, AR, THETA, UNI, AAVE, INJ) | 540 each | 8h, 3/day |
| 5 coins (TAO, RENDER, IMX, STRK, POLYX) | 1,080 each | 4h, 6/day |

- **Total settlements collected: 15,660** (19×540 + 5×1,080).
- The 4h coins needed a two-chunk fetch: `limit=1000` caps one call at ~166 days at
  6/day, so Jun 1–Jun 14 was fetched separately and merged/deduped by timestamp
  (80 extra settlements each; merged files note this in their `note` field).
- Coins with **no** missing data: all 24. Nothing delisted, nothing without a perp.

## Per-coin table

Rates are in % per settlement. Annualized gross yield = mean × settlements/day × 365.
Sorted by annualized gross yield, descending.

| Coin | Settlements | Mean rate | Median | p10 | p90 | Max + | Max − | % positive | Ann. gross yield |
|---|---|---|---|---|---|---|---|---|---|
| IMX_USDT | 1,080 (4h) | +0.00391% | +0.00500% | +0.00500% | +0.00500% | +0.0164% | −0.0489% | 93.4% | **+8.57%** |
| THETA_USDT | 540 (8h) | +0.00760% | +0.01000% | +0.00228% | +0.01000% | +0.0100% | −0.0447% | 91.1% | **+8.32%** |
| AR_USDT | 540 (8h) | +0.00739% | +0.01000% | +0.00032% | +0.01000% | +0.0100% | −0.0360% | 90.0% | **+8.09%** |
| AXS_USDT | 540 (8h) | +0.00470% | +0.01000% | −0.00755% | +0.01000% | +0.0100% | −0.2318% | 83.9% | **+5.15%** |
| PENDLE_USDT | 540 (8h) | +0.00432% | +0.00805% | −0.00613% | +0.01000% | +0.0100% | −0.0349% | 74.8% | **+4.73%** |
| TAO_USDT | 1,080 (4h) | +0.00208% | +0.00470% | −0.00380% | +0.00500% | +0.0050% | −0.0213% | 74.5% | +4.56% |
| BTC_USDT | 540 (8h) | +0.00371% | +0.00361% | −0.00110% | +0.00951% | +0.0100% | −0.0085% | 83.1% | +4.06% |
| LINK_USDT | 540 (8h) | +0.00365% | +0.00405% | −0.00321% | +0.01000% | +0.0100% | −0.0145% | 73.9% | +4.00% |
| BNB_USDT | 540 (8h) | +0.00354% | +0.00405% | −0.00400% | +0.01000% | +0.0100% | −0.0243% | 70.6% | +3.87% |
| RENDER_USDT | 1,080 (4h) | +0.00172% | +0.00500% | −0.00620% | +0.00500% | +0.0050% | −0.0303% | 75.0% | +3.77% |
| UNI_USDT | 540 (8h) | +0.00310% | +0.00415% | −0.00602% | +0.01000% | +0.0100% | −0.0275% | 70.2% | +3.40% |
| ETH_USDT | 540 (8h) | +0.00258% | +0.00270% | −0.00280% | +0.00790% | +0.0100% | −0.0164% | 76.1% | +2.82% |
| AAVE_USDT | 540 (8h) | +0.00248% | +0.00255% | −0.00491% | +0.01000% | +0.0100% | −0.0347% | 68.1% | +2.72% |
| FET_USDT | 540 (8h) | +0.00230% | +0.01000% | −0.01282% | +0.01000% | +0.0100% | −0.1417% | 73.3% | +2.52% |
| PEPE_USDT | 540 (8h) | +0.00214% | +0.00530% | −0.01101% | +0.01000% | +0.0100% | −0.0811% | 67.2% | +2.34% |
| FIL_USDT | 540 (8h) | +0.00171% | +0.00320% | −0.00892% | +0.01000% | +0.0100% | −0.0393% | 65.4% | +1.87% |
| STRK_USDT | 1,080 (4h) | +0.00070% | +0.00360% | −0.00760% | +0.00500% | +0.0097% | −0.0343% | 65.5% | +1.54% |
| ARB_USDT | 540 (8h) | +0.00107% | +0.00180% | −0.00904% | +0.01000% | +0.0100% | −0.0253% | 59.1% | +1.18% |
| OP_USDT | 540 (8h) | +0.00088% | +0.00405% | −0.01441% | +0.01000% | +0.0100% | −0.0539% | 62.2% | +0.96% |
| SOL_USDT | 540 (8h) | +0.00081% | +0.00085% | −0.00620% | +0.00980% | +0.0100% | −0.0375% | 56.3% | +0.89% |
| INJ_USDT | 540 (8h) | −0.00094% | +0.00130% | −0.01551% | +0.01000% | +0.0100% | −0.1093% | 54.1% | **−1.03%** |
| QNT_USDT | 540 (8h) | −0.00192% | +0.00760% | −0.02083% | +0.01000% | +0.0100% | −0.3191% | 64.1% | **−2.10%** |
| POLYX_USDT | 1,080 (4h) | −0.00432% | +0.00500% | −0.01662% | +0.00500% | +0.0367% | −0.9091% | 76.4% | **−9.47%** |
| SAND_USDT | 540 (8h) | −0.02864% | +0.00060% | −0.07600% | +0.01000% | +0.0100% | −1.1022% | 50.6% | **−31.36%** |

- 20 of 24 coins have a positive mean; 4 are negative (INJ, QNT, POLYX, SAND).
- Median funding is positive on **all 24** coins — the negative means are entirely a
  left-tail story (see below), not a typical-settlement story.

## Top 5 / bottom 3 by annualized gross yield

- **Top 5:** IMX_USDT **+8.57%**, THETA_USDT **+8.32%**, AR_USDT **+8.09%**,
  AXS_USDT **+5.15%**, PENDLE_USDT **+4.73%**.
- **Bottom 3:** SAND_USDT **−31.36%**, POLYX_USDT **−9.47%**, QNT_USDT **−2.10%**.
- Reference majors: BTC +4.06%, ETH +2.82%, BNB +3.87%, SOL +0.89%.

## Three structural findings (for workers B/C and the coordinator)

1. **The upside is capped; the ceiling is 10.95%/yr for every coin.** The largest
   positive print on every 8h coin is exactly +0.0100% per settlement and on every 4h
   coin exactly +0.0050% (IMX +0.0164% and POLYX +0.0367% / STRK +0.0097% are the only
   exceptions — single prints above the usual cap). A large share of settlements sit
   exactly at the cap: IMX 90.1%, THETA 84.3%, AR 82.0%, AXS 74.6%, POLYX 70.2%,
   RENDER 57.8%, FET 52.6%. So max gross = 0.01% × 3 × 365 = 0.005% × 6 × 365 =
   **10.95%/yr**, and the top 3 coins are already at 74–78% of that ceiling. There is
   almost no headroom above the leaders — the yield distribution is compressed
   against the cap, not spread out.
2. **The downside is uncapped and dominates the losers.** Max negative prints:
   SAND −1.1022% in one settlement (110× the positive cap), POLYX −0.9091%,
   QNT −0.3191%, AXS −0.2318%. Worst clusters: SAND 2026-10-18 08:00 UTC (−1.10%),
   2026-10-02 16:00 (−0.99%), 2026-10-03 00:00 (−0.71%); POLYX 2026-10-25 12:00
   (−0.91%); QNT 2026-10-05 00:00 (−0.32%). Tail concentration: SAND's 5 worst
   settlements are 23.6% of all its negative funding; excluding just its 5 worst
   prints its annualized yield improves from −31.36% to −23.07% — still deeply
   negative, so this is not one outlier, it is a fat left tail. QNT is the purest
   tail case: ex-worst-5 its annualized yield goes from −2.10% to −0.02% (breakeven).
   A continuous hold pays these prints in full; any selective/conditional version
   of the trade lives or dies on avoiding them.
3. **October 2026 was the only negative month.** Pooled mean funding per settlement
   by month: Jun +0.00042%, Jul +0.00238%, Aug +0.00246%, Sep +0.00318%,
   **Oct −0.00343%**, Nov +0.00098% (Nov is a partial month to Nov 27). The
   SAND/POLYX/QNT blowouts all sit in Sep–Oct. A 180-day mean therefore mixes a
   benign Jun–Sep with a hostile Oct; the "annualized" figures assume Oct-like
   months recur at their 180-day frequency.

## Files

- `~/workspace/gate-scanner/research/phase8-funding/funding_<COIN>.json` — one per
  coin (24 files). Each is a payload dict: `contract`, `from`/`to` (unix + UTC),
  `fetched_utc`, `endpoint`, `n_settlements`, and `settlements` as
  `[{t, utc, r}]` with `t` unix seconds and `r` the funding rate as a fraction
  (e.g. 0.0001 = +0.01% per settlement). 4h-coin files carry a `note` on the
  two-chunk merge.
- `~/workspace/gate-scanner/research/phase8-funding/stats.json` — the full
  per-coin statistics behind the table above (mean, median, p10/p90, max+/max−,
  % positive/negative/zero, both annualizations, monthly means).
- `~/workspace/gate-scanner/research/phase8-funding/fetch_funding.py` — the fetch
  script (curl-first, `from`/`to` windowed, 180-day wall).

## Process note: filename collision with worker B

Worker B's script (`worker-basis-fetch.py`, running in parallel) writes raw funding
lists to the **same filenames** (`funding_<COIN>.json`) in this directory. Mid-run it
overwrote 15 of my files, including all three of BTC/ETH/BNB and the merged 4h-coin
files; its own STRK file was incomplete (1,000 vs 1,080 settlements — missing
Jun 1–Jun 14). I re-fetched all 24 coins after worker B's funding stage finished
and verified the final on-disk files: correct counts (540 / 1,080), correct ranges,
no duplicates, no gaps. The data in this report comes from those verified final
files, cross-checked against my pre-collision stats. **Recommendation to the
coordinator:** workers sharing a directory should not write the same filenames —
worker B's raw lists and my payload dicts are the same underlying data, but the
overwrite destroyed my metadata wrapper mid-run and briefly left an incomplete
STRK file in place.
