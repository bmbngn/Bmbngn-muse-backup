# Phase 3 Job 1(b) — OKX open-interest signal: fresh validation + free-OI hunt

**Date:** 2026-11-27. **Verdict: FAILS.**

The 0.627 single-feature AUC does **not** validate. It is a lookahead artefact:
OKX's daily OI bars are timestamped at 16:00 UTC (UTC+8 days) and hold the
**end-of-period** OI value, so the feature built from them contains 16 hours of
the very day whose return it predicts. Remove the lookahead and the signal
collapses to chance (lagged OKX AUC 0.527); test it leakage-free on Gate's
1,144-day OI history and it is **below** chance (AUC 0.472 over 405 test days).
No scanner change. Full numbers: `okx_oi_results.json`.

## 1. The leakage (the finding that decides this job)

Panel convention (Track C): row date `t`, prediction at 00:00 UTC `t+1`,
label = close `t+1` / close `t` − 1, i.e. label window
**[00:00 UTC t+1, 00:00 UTC t+2]**.

OKX rubik 1D bars:

- Timestamps are **16:00 UTC** (00:00 UTC+8): newest bar in every fetch is
  `2026-11-26 16:00 UTC`; a 1D bar starting 00:00 UTC would be `00:00`.
- The bar value is the **end-of-period** OI, not the start. Three proofs:
  1. The 1D bar `ts=2026-11-25 16:00 UTC` has oiUsd **1,940,027,288.41**,
     exactly equal to the 1H bar `ts=2026-11-26 15:00 UTC`
     (1,940,027,288.4135072) — the last hour of that 1D bar's period.
  2. The newest 1D bar's value **moved +0.088%** between Track C's fetch
     (2026-11-27 09:30 UTC: 1,978,992,405) and my re-fetch (1,980,731,488).
     A completed bar cannot move; this one is live.
  3. Live OI (`/public/open-interest`, 1,979,971,537) ≈ last 1H bar
     (1,981,174,394), not any 1D bar — 1H bars are live values too.
- `build_panel2.py` maps `ts → date` by normalising, so the bar starting
  `t 16:00 UTC` becomes "date `t`", while its value is OI at **`t+1` 16:00 UTC**.

Consequence: `oi_chg1(t) = OI(t+1 16:00)/OI(t 16:00) − 1` spans
**[t 16:00, t+1 16:00]**, overlapping the label window
**[t+1 00:00, t+2 00:00]** by **16 hours — two-thirds of the feature window**.
OI and price move together intraday (positions open as price moves), so the
feature peeks at the outcome. This is the harness skill's exact leakage case:
a higher-timeframe feature not shifted to candles closed before prediction time.

## 2. Reproduction of the original result (sanity check — passes)

Same protocol as Track C `logreg_single` (StandardScaler + LogReg C=0.5,
expanding folds 0.5–0.9, train ends ≥2d before test start):

- Single-feature `oi_chg1` walk-forward: **AUC 0.6266** [row-CI 0.564, 0.682],
  day-block CI [0.525, 0.721], n=270 rows / 45 test days, acc 0.578 vs
  majority 0.530; p≥0.60/≤0.40 rule: 64 trades, 73.4% hit. Reproduces 0.627.
- Original fitted model (first-fold train 2026-08-20→10-05): **coef +0.485**
  (task brief says +0.488; 282 fitted rows — 288 in-window rows minus the 6
  NaN `oi_chg1` values on 19 Aug, the first day), intercept +0.250,
  scaler mean 0.0056 / scale 0.0686.

## 3. Fresh-day validation (as specified — unclaimable on its own)

Only one new complete day exists since the test window: **2026-11-25**
(n=6 rows, 1 day). Labels from Binance Vision daily closes for 2026-11-26
(same construction as har-rv: the 11-25 closes match har-rv exactly for all
6 coins). Original (leaky) model:

| coin | oi_chg1 | p | position | y (11-26 close) | ret |
|------|---------|---|----------|-----------------|-----|
| BTC | +0.0532 | 0.642 | LONG | 1 | +0.20% |
| LINK | +0.0646 | 0.661 | LONG | 1 | +2.45% |
| BNB | +0.0045 | 0.560 | NONE | 1 | +0.03% |
| ETH | −0.0021 | 0.549 | NONE | 0 | −0.17% |
| PEPE | −0.0352 | 0.490 | NONE | 0 | −0.29% |
| SOL | −0.0554 | 0.455 | NONE | 1 | +0.79% |

2 trades, 2 hits — but n=2 trades on 1 day is **unclaimable**, stated plainly.
The leakage-free (lagged) model on the same day: all p 0.51–0.57, **0 trades**.

Pending: **2026-11-26** predictions from the leaky model are 5 LONGs
(ETH 0.685, BNB 0.616, PEPE 0.754, SOL 0.684, LINK 0.621; BTC 0.589 NONE);
the lagged model says NONE on all 6. Labels need the 2026-11-27 close,
available 28 Nov — check then; a 5-LONG day that "hits" would be leakage
working as usual, not evidence.

## 4. Split robustness (labelled as such — NOT fresh data)

Within the same ~100-day OKX window, same LogReg, same p-rule:

- Fit 1st half → test 2nd half (19 Aug–6 Oct → 7 Oct–24 Nov):
  **AUC 0.6217** [row 0.560, 0.680], day-block [0.519, 0.710], n=294/49d,
  rule 71 trades, 69.0% hit.
- Fit 2nd half → test 1st half: **AUC 0.6008** [row 0.547, 0.667],
  day-block [0.504, 0.693], n=288/48d, rule 84 trades, 66.7% hit.

The leaky feature survives both splits — as expected, because the lookahead
is present in **both** halves. Split-robustness cannot validate a leaked
feature; it only shows the artefact is stable within the window.
Lagged-feature split (fit 1st → test 2nd): **AUC 0.5313**.

## 5. Leakage-free retests — the signal fails

**A. Lagged OKX feature** (feature for date `t` = `oi_chg1(t−1)`, i.e. OI
change ending 16:00 UTC `t`, 8h before the label window starts; same
walk-forward): **AUC 0.5267** [row 0.456, 0.594], day-block [0.413, 0.636],
n=270/45d, acc 0.478 (below majority 0.552), rule trades only 2. The fitted
lagged coef is **−0.134** (vs +0.485 leaky) — sign flips.

**B. Gate long window** (the hunt's payoff — see §6). Gate 1d rows are
timestamped 00:00 UTC and verified equal to the 5m OI at 23:55 the same day
(3 days checked exactly, e.g. 2026-11-26: 3,684,285,151.3 both), i.e. a row
dated `D` is OI at end of day `D` (00:00 UTC `D+1`) — known exactly at the
prediction time for row `D`, so `chg(D)=row(D)/row(D−1)−1` is leakage-free.
Panel: Gate OI + har-rv closes (2024-09-01→2026-11-25) + Vision 2026-11-26
close; 4,902 rows / 817 days, 0 gaps. Same LogReg walk-forward:

- **AUC 0.4717** [row 0.448, 0.493], day-block [0.428, 0.516],
  n=2,430 test rows / 405 test days, acc 0.470 vs majority 0.524.
  Per-coin AUCs: BNB 0.484, BTC 0.475, ETH 0.461, LINK 0.463, PEPE 0.472,
  SOL 0.476 — **all six below 0.5** (mildly contrarian, like funding's
  0.466–0.474 singles in Track C). The p-rule makes **0 trades**
  (no p ever reaches 0.60/0.40) — no DSR to compute; AUC alone fails the bar.
- Per-fold AUCs: 0.501 / 0.457 / 0.498 / 0.455 / **0.575** — four of five
  folds at or below chance; only the last fold (6 Sep–25 Nov 2026, overlapping
  the OKX window) is above 0.5. The recent-window strength is a one-regime
  blip, not a durable edge.
- Gate on the **same Aug–Nov 2026 window** as OKX: AUC 0.5837
  [row 0.511, 0.649], day-block **[0.496, 0.688]** — lower bound below 0.50,
  and per-fold AUCs swing 0.468–0.694 (0.694 / 0.468 / 0.485 / 0.633 / 0.690):
  small-sample instability in one regime. Does not pass the harness bar
  (day-block lower bound < 0.53) even there.
- Venue correlations (overlap window): Gate chg vs OKX leaky chg **0.111**,
  Gate chg vs OKX lagged chg **0.505**, OKX leaky vs lagged **−0.057**
  (daily OI changes are ~uncorrelated day-to-day).

## 6. Hunt for more free OI history (free only; no payment/signup/key)

| Source | Reachable | Longest free history |
|--------|-----------|----------------------|
| **Gate.io `contract_stats` 1d** | **YES — longest found** | **1,144 days: 2023-10-11→2026-11-27** (limit=1500/2000; limit=1000 gives 1,000d; 0 gaps; all 6 coins). `from`/`to` with past windows → HTTP 400; limit alone controls depth; default limit 30. |
| OKX rubik OI 1D | yes, hard-capped | 100 days: 2026-08-19→2026-11-26. limit=300 still 100 rows; `before`/`after` pagination returns 0 new rows; 1H also capped at 100 rows (~4.2 days). Server-side 100-row cap, pagination ignored. Re-fetch today: same 100 days, no new day (next bar closes 16:00 UTC). |
| OKX rubik OI 1H | yes | 100 rows only (~4.2 days) — cannot extend the window. |
| Bybit v5 `/market/open-interest` | NO | CloudFront geo-block: "configured to block access from your country". |
| Bitget | current-only | Current-OI endpoint works (no key); history endpoint → HTTP 40404 URL NOT FOUND (v2, both variants); v1 decommissioned (code 30032). |
| Binance Vision | NO OI dataset | No open-interest dataset in the futures monthly archive (Phase 1 S3-listing confirmation; my re-listing attempt returned an empty body, inconclusive alone). fapi + spot REST both HTTP 451 geo-blocked from this VM (spot re-confirmed today); Vision daily klines zips still work and were used for closes. |
| Deribit | reachable again (HTTP 200; was 503 in Phase 1) | No public historical perps-OI endpoint exists (only current book summaries + funding history); BTC/ETH options only — cannot supply the series. |
| ByKaranteli `daily-symbols.csv` | yes | 50 days, 2026-07-23→2026-09-10 (frozen). Binance perps OI 24h change; shorter than OKX and timestamp convention unknown — not pursued. |
| CoinGlass | paid only | Excluded by task constraints. |

The Phase 1 claim "no free OI history longer than ~100 days" is **overturned**:
Gate.io gives 1,144 days free, no key — it was never probed for OI history in
Phase 1 (only `contract_stats` limit=288 for the 24h change). The Gate series
is what makes the decisive test in §5 possible. (Its testable span is capped
at Sep 2024 by our price panel, not by the OI data.)

## 7. Verdict

**FAILS.** The OKX OI signal does not validate:

- The 0.627 AUC is explained by a 16-hour lookahead in the OKX 1D bar
  construction (proven three ways in §1).
- Leakage-free OKX (lagged): AUC 0.527, coef sign flips to −0.134.
- Leakage-free Gate, 405 test days: AUC 0.472, all six coins below 0.5.
- Fresh-day n is 1 day / 6 rows (2/2 leaky-model trades) — unclaimable, and
  the lagged model takes no position that day.
- The bake-off S3 result ($0.9957, 32 trades) was a 7-week coin flip built
  on the same leaked feature; it is not evidence either.

Follow-ups: (a) check the pending 2026-11-26 predictions against the
2026-11-27 close on 28 Nov (expectation: leaky 5-LONG day is uninformative);
(b) Gate's 1,144-day OI series is now fetched for all 6 coins and is the
standing free source for any future OI question — but the direction test on
it is already done and null; (c) the same UTC+8 end-of-period audit should be
applied to the OKX *funding* daily means in the panel before anyone reuses
them (funding singles were 0.468, so no artefact is suspected there, but the
construction shares the timestamp mapping).

## Files

- `analyze_okx_oi.py` — main analysis (repro, original fit, fresh day,
  splits, lagged test, Gate long test, venue correlations).
- `supplement.py` — per-fold Gate AUCs + lagged-model fresh/pending days.
- `okx_oi_results.json` — all numbers above, incl. `hunt` and `supplement`.
- `okx_oi_supplement.json` — per-fold tables + lagged predictions.
- `raw/gate_oi_1d_{BTC,ETH,BNB,PEPE,SOL,LINK}.json` — Gate 1d OI, limit=1000
  (2024-03-03→2026-11-27); `raw/okx_oi_fresh_{...}.json` — OKX OI re-fetch
  2026-11-27; `raw/gate_5m_BTC.json` — 5m rows used for the timestamp proof.
- `venv/` — Python venv (sklearn 1.9.1, scipy, pandas) — system python has
  no sklearn. Rerun: `./venv/bin/python analyze_okx_oi.py`.
