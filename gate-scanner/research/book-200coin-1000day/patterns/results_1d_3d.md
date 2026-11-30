# PT-3 — 100 candlestick patterns on 1d and 3d (200 coins, 2024-03-01–2026-11-27)

## Method

- **Contract:** `phase9/definitions.md` + `patch_v2.md` (Amendment v2: engulfing / open-inside-body legs use `<=`) for the 60 existing patterns (B01–B21, S01–S17, A01–A22), plus `book-200coin-1000day/patterns/definitions-40new.md` for C01–C40. §0 primitives only (LONG/SMALL/DOJI, B/R/U/W, UP/DOWN trend at completion candle); completion = last candle; no lookahead.
- **Data:** 1h Binance klines from `research/data/` (`{coinlower}_klines1h/`), deduped on open_time, timestamps normalised (ms ÷1000 when ≥1e14), restricted to 2024-03-01 00:00 UTC ≤ open < 2024-11-28 00:00 UTC, then resampled. **1d:** calendar-day buckets 00:00 UTC. **3d:** epoch-aligned 72h buckets. Partial first/last buckets kept (listed per coin in the JSON `partial_buckets`). The 25 extra `data/` prefixes not in the 200-coin universe were ignored. `~/workspace/gate-scanner/research/rwa-data/` was not touched.
- **Outcome:** PRIMARY = sign of C[i+4]−C[i] (next 4 bars); SECONDARY = sign of C[i+1]−C[i]. Ties count as neither. Positive per direction class: BULL/CONT-BULL = up; BEAR/CONT-BEAR = down; NEUT = P(up) and P(down) reported separately, no positive. Base rate = unconditional P(up) (or P(down) for BEAR) over the same forward window on the same timeframe/scope.
- **n≥100 rule:** below 100 occurrences only n is reported — no rate claim. In the JSONs, per-coin cells with n<100 still carry their raw counts; the rates there are not claims. Split-sample (first-70% / last-30% by time) only where (positive − base) ≥ 5pp AND n≥100.
- **Gap patterns:** all gap patterns use the ADAPTED definitions (strict stock-market gaps are structurally impossible in 24/7 crypto). `strict_gap_n` in the JSONs = bars where open[i] != close[i-1] (global per TF, per the task definition). Literal gaps beyond the prior bar's range are counted separately as a diagnostic (see below).
- **Multiple testing:** 100 patterns × 2 timeframes here (600+ cells across all 6 timeframes). Counts of cells clearing +5pp are recorded below for the coordinator's Bonferroni/false-discovery note. **No single cell here is claimed as an edge.**

## Coverage and market-structure checks

| TF | resampled bars (200 coins) | BTC bars | base up 4-bar | base up 1-bar | open≠prev-close bars | literal gaps (open beyond prior H/L) |
|---|---|---|---|---|---|---|
| 1d | 166,652 | 1002 | 44.2% (n=165,052) | 47.1% (n=164,903) | 98,963 | 205 |
| 3d | 55,754 | 335 | 41.2% (n=54,780) | 45.3% (n=55,216) | 33,116 | 29 |

- **Base rates are below 50% at both TFs** (1d: 44.2% up over 4 bars; 3d: 41.2%) — the window is net-down at these horizons, so every BEAR positive rate is measured against a high P(down) base (55.8% at 1d, 58.8% at 3d) and every BULL rate against a low P(up) base. A BULL pattern at 50% is already ~+6pp over base at 1d; read the diffs, not the raw rates.
- **open ≠ prev close is the norm, not the exception:** 98,963 of ~166k 1d transitions (59%) and 33,116 of ~55k 3d transitions (60%) differ — but the median |diff| is one tick (per patch_v2's 1h/4h/12h finding). Literal gaps beyond the prior bar's high/low are rare: 205 bars at 1d, 29 at 3d across all 200 coins. The 'gaps ~absent in crypto' conclusion stands, with the one-tick nuance.
- **RED source hole:** RED's 1h data has partial days 2025-02-28 (14 bars, listing day) and 2025-03-06 (17 bars — the source hole). These propagate into resampled bars as partial buckets, treated as missing data, never fabricated. RED 1d partial buckets: 2; 3d partial buckets: 3 (the extra one is the window-end bucket).
- **Partial buckets:** 1d — BTC has none (1002 complete days); only coins listed mid-window or with holes have partials (e.g. HYPE: 64 bars, listed late). 3d — BTC has 2 partial buckets: the first (2024-02-29 bucket, only Mar 1–2 in-window) and the last (2026-11-27 bucket, 1 day in-window).
- **Short-history coins:** fewest bars at 1d — HYPE 64, AERO 133, RE 162, OPG 189, GENIUS 189, AIGENSYN 197. Per-coin n for these coins is small by construction; pooled n is what carries weight.

## Subset / partition validation (§7 of definitions-40new + phase-9 relations)

All 12 subset relations hold on both TFs (global n): C08≤A22, C09≤B05, C10≤S09, C11≤A01, C12≤A01, C13≤A14, C14≤A13, C29≤A03, C37≤B01, C38≤S01, C39≤B04, C40≤S17. **One apparent exception, explained, not a bug:** C33+C34 trails B02 by 40 (1d) / 8 (3d). C33/C34 require C>O / C<O; B02 does not. The gap is exactly the zero-body hammers (C==O, neither white nor black) — verified per coin: gap == zero-body B02 count on every coin, no unexplained remainder. The definitions file's 'exact partition' expectation implicitly assumes no zero-body hammers; at 1d/3d there are 40 / 8 of them pooled.

## 1d — summary

- Bars: 166,652 pooled; base up 4-bar 44.2%, base up 1-bar 47.1% (base down 4-bar 55.8%).
- **Patterns with n<100: 26/100** — no rate claims for these. **n=0: 10** — B09, B14, B16, B21, S11, A06, A15, C01, C02, C26.
- **4-bar cells clearing +5pp with n≥100: 5/100** (of 74 patterns with n≥100).

### 1d — top 10 by (positive rate − base), 4-bar, n≥100

| ID | pattern | class | n | pos 4-bar | base | diff |
|---|---|---|---|---|---|---|
| B18 | Bullish Belt Hold | BULL | 1,061 | 53.7% | 44.2% | +9.5pp |
| C17 | Opening White Marubozu | BULL | 422 | 52.4% | 44.2% | +8.2pp |
| A10 | Downside Tasuki Gap | CONT-BEAR | 1,158 | 62.5% | 55.8% | +6.7pp |
| A04 | White Marubozu | BULL | 349 | 50.9% | 44.2% | +6.7pp |
| A14 | Tower Top | BEAR | 158 | 61.4% | 55.8% | +5.6pp |
| S12 | Tweezer Top | BEAR | 7,013 | 60.7% | 55.8% | +4.9pp |
| C07 | On-Neck Pattern | CONT-BEAR | 167 | 59.9% | 55.8% | +4.1pp |
| C25 | Bullish Side-by-Side White Lines | CONT-BULL | 392 | 48.2% | 44.2% | +4.0pp |
| S14 | Three Inside Down | BEAR | 824 | 59.8% | 55.8% | +4.0pp |
| A22 | Thrusting Pattern | CONT-BEAR | 4,314 | 59.7% | 55.8% | +3.9pp |

### 1d — bottom 5 by (positive rate − base), 4-bar, n≥100

| ID | pattern | class | n | pos 4-bar | base | diff |
|---|---|---|---|---|---|---|
| A02 | Gravestone Doji | BEAR | 377 | 48.4% | 55.8% | -7.4pp |
| A20 | Falling Window | CONT-BEAR | 5,287 | 48.1% | 55.8% | -7.7pp |
| B10 | Three Inside Up | BULL | 447 | 35.3% | 44.2% | -8.9pp |
| A05 | Black Marubozu | BEAR | 357 | 46.6% | 55.8% | -9.2pp |
| A13 | Tower Bottom | BULL | 101 | 31.7% | 44.2% | -12.5pp |

### 1d — every ≥+5pp cell (4-bar, n≥100) with split-sample

| ID | pattern | n | pos 4-bar | base | diff | split first-70% | split last-30% |
|---|---|---|---|---|---|---|---|
| B18 | Bullish Belt Hold | 1,061 | 53.7% | 44.2% | +9.5pp | 50.3% (n=743) | 61.6% (n=318) |
| C17 | Opening White Marubozu | 422 | 52.4% | 44.2% | +8.2pp | 53.9% (n=293) | 48.8% (n=126) |
| A10 | Downside Tasuki Gap | 1,158 | 62.5% | 55.8% | +6.7pp | 60.7% (n=810) | 66.8% (n=347) |
| A04 | White Marubozu | 349 | 50.9% | 44.2% | +6.7pp | 49.6% (n=243) | 54.3% (n=104) |
| A14 | Tower Top | 158 | 61.4% | 55.8% | +5.6pp | 64.9% (n=111) | 53.2% (n=47) |

### 1d — 1-bar ≥+5pp cells (n≥100, secondary outcome, for reference only)

| ID | pattern | n | pos 1-bar | base 1-bar | diff |
|---|---|---|---|---|---|
| A14 | Tower Top | 158 | 63.1% | 52.9% | +10.2pp |
| C06 | Three Stars in the North | 112 | 62.5% | 52.9% | +9.6pp |
| C18 | Closing White Marubozu | 273 | 54.3% | 47.1% | +7.2pp |
| B18 | Bullish Belt Hold | 1,061 | 53.8% | 47.1% | +6.7pp |
| A04 | White Marubozu | 349 | 53.6% | 47.1% | +6.5pp |
| A10 | Downside Tasuki Gap | 1,158 | 59.2% | 52.9% | +6.3pp |
| C10 | Bearish Harami Cross | 541 | 58.4% | 52.9% | +5.5pp |
| C17 | Opening White Marubozu | 422 | 52.3% | 47.1% | +5.2pp |

### 1d — NEUT patterns (P(up) / P(down), 4-bar)

| ID | pattern | n | P(up) 4-bar | P(down) 4-bar | base up |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 18,327 | 42.8% | 57.2% | 44.2% |
| A03 | Spinning Top | 41,052 | 43.3% | 56.7% | 44.2% |
| C11 | Long-Legged Doji | 4,174 | 41.1% | 58.9% | 44.2% |
| C12 | Rickshaw Man | 5,528 | 41.5% | 58.5% | 44.2% |
| C29 | High-Wave Candle | 23,424 | 42.7% | 57.3% | 44.2% |

### 1d — patterns that never fired (n=0)

B09, B14, B16, B21, S11, A06, A15, C01, C02, C26. Notes: C01/C02 Breakaway never fire at either TF — the flagged suspect is the fifth-candle midpoint-recovery leg (definitions-40new §4 uncertainty), not the family; the definition was NOT loosened. B14/B16/A06 (Rising/Falling Three Methods, Mat Hold) and B09/S11 (Abandoned Baby) need 5-candle / gap-adapted structures that essentially never complete at 1d/3d. B21 Meeting Lines is zero at both TFs (C28 fires, n=4 at 1d, n=3 at 3d — n only, no rate). A15 Advance Block is zero at both TFs. B06/S04/S16 fire a handful of times at 1d (n=3/1/19) and zero at 3d; S03 fires rarely at both (n=14/3).

### 1d — per-coin n for the ≥+5pp cells (BTC / ETH / BNB + top coin; n only, no rate claims — all per-coin n <100)

| ID | pattern | BTC n | ETH n | BNB n | top coin (n) |
|---|---|---|---|---|---|
| B18 | Bullish Belt Hold | 3 | 6 | 6 | GMX (12) |
| C17 | Opening White Marubozu | 1 | 3 | 5 | TRX (10) |
| A10 | Downside Tasuki Gap | 9 | 12 | 13 | ATM (14) |
| A04 | White Marubozu | 4 | 0 | 2 | BTTC (43) |
| A14 | Tower Top | 0 | 0 | 2 | DOT (5) |

## 3d — summary

- Bars: 55,754 pooled; base up 4-bar 41.2%, base up 1-bar 45.3% (base down 4-bar 58.8%).
- **Patterns with n<100: 35/100** — no rate claims for these. **n=0: 13** — B06, B09, B14, B16, B21, S04, S11, S16, A06, A15, C01, C02, C26.
- **4-bar cells clearing +5pp with n≥100: 12/100** (of 65 patterns with n≥100).

### 3d — top 10 by (positive rate − base), 4-bar, n≥100

| ID | pattern | class | n | pos 4-bar | base | diff |
|---|---|---|---|---|---|---|
| A04 | White Marubozu | BULL | 126 | 54.1% | 41.2% | +12.9pp |
| B12 | Bullish Kicker | BULL | 277 | 53.8% | 41.2% | +12.6pp |
| C39 | Piercing Line — Deep | BULL | 466 | 53.4% | 41.2% | +12.2pp |
| C25 | Bullish Side-by-Side White Lines | CONT-BULL | 186 | 50.0% | 41.2% | +8.8pp |
| C37 | Bullish Engulfing — Long | BULL | 1,357 | 49.9% | 41.2% | +8.7pp |
| B10 | Three Inside Up | BULL | 160 | 49.7% | 41.2% | +8.5pp |
| B04 | Piercing Line | BULL | 772 | 49.7% | 41.2% | +8.5pp |
| S13 | Bearish Kicker | BEAR | 383 | 67.2% | 58.8% | +8.4pp |
| S17 | Dark Cloud Cover | BEAR | 334 | 66.5% | 58.8% | +7.6pp |
| C40 | Dark Cloud Cover — Deep | BEAR | 204 | 66.2% | 58.8% | +7.3pp |

### 3d — bottom 5 by (positive rate − base), 4-bar, n≥100

| ID | pattern | class | n | pos 4-bar | base | diff |
|---|---|---|---|---|---|---|
| S15 | Three Outside Down | BEAR | 733 | 49.0% | 58.8% | -9.8pp |
| S14 | Three Inside Down | BEAR | 291 | 47.9% | 58.8% | -10.9pp |
| A16 | Deliberation (Stalled) | BEAR | 207 | 47.6% | 58.8% | -11.3pp |
| C19 | Opening Black Marubozu | BEAR | 125 | 47.5% | 58.8% | -11.3pp |
| A20 | Falling Window | CONT-BEAR | 1,564 | 41.3% | 58.8% | -17.6pp |

### 3d — every ≥+5pp cell (4-bar, n≥100) with split-sample

| ID | pattern | n | pos 4-bar | base | diff | split first-70% | split last-30% |
|---|---|---|---|---|---|---|---|
| A04 | White Marubozu | 126 | 54.1% | 41.2% | +12.9pp | 51.7% (n=87) | 60.0% (n=37) |
| B12 | Bullish Kicker | 277 | 53.8% | 41.2% | +12.6pp | 48.7% (n=193) | 65.9% (n=83) |
| C39 | Piercing Line — Deep | 466 | 53.4% | 41.2% | +12.2pp | 51.2% (n=324) | 58.4% (n=139) |
| C25 | Bullish Side-by-Side White Lines | 186 | 50.0% | 41.2% | +8.8pp | 41.5% (n=130) | 69.6% (n=56) |
| C37 | Bullish Engulfing — Long | 1,357 | 49.9% | 41.2% | +8.7pp | 47.5% (n=946) | 55.4% (n=406) |
| B10 | Three Inside Up | 160 | 49.7% | 41.2% | +8.5pp | 51.8% (n=110) | 44.7% (n=47) |
| B04 | Piercing Line | 772 | 49.7% | 41.2% | +8.5pp | 49.5% (n=534) | 50.0% (n=229) |
| S13 | Bearish Kicker | 383 | 67.2% | 58.8% | +8.4pp | 72.9% (n=268) | 53.9% (n=115) |
| S17 | Dark Cloud Cover | 334 | 66.5% | 58.8% | +7.6pp | 75.8% (n=232) | 45.0% (n=100) |
| C40 | Dark Cloud Cover — Deep | 204 | 66.2% | 58.8% | +7.3pp | 77.6% (n=143) | 39.3% (n=61) |
| A21 | Bullish Doji Star | 290 | 48.0% | 41.2% | +6.8pp | 49.0% (n=192) | 45.8% (n=83) |
| S02 | Bearish Belt Hold | 287 | 64.9% | 58.8% | +6.1pp | 70.4% (n=201) | 52.3% (n=86) |

### 3d — 1-bar ≥+5pp cells (n≥100, secondary outcome, for reference only)

| ID | pattern | n | pos 1-bar | base 1-bar | diff |
|---|---|---|---|---|---|
| A10 | Downside Tasuki Gap | 355 | 75.2% | 54.7% | +20.5pp |
| A22 | Thrusting Pattern | 1,407 | 72.9% | 54.7% | +18.2pp |
| A18 | Stick Sandwich | 787 | 61.1% | 45.3% | +15.8pp |
| C08 | In-Neck Pattern | 600 | 67.9% | 54.7% | +13.2pp |
| C04 | Unique Three River Bottom | 128 | 58.3% | 45.3% | +13.0pp |
| S14 | Three Inside Down | 291 | 65.3% | 54.7% | +10.6pp |
| B12 | Bullish Kicker | 277 | 55.6% | 45.3% | +10.3pp |
| C37 | Bullish Engulfing — Long | 1,357 | 53.5% | 45.3% | +8.2pp |
| C36 | Black Shooting Star | 701 | 61.4% | 54.7% | +6.7pp |
| C39 | Piercing Line — Deep | 466 | 51.8% | 45.3% | +6.6pp |
| A12 | Two Crows | 184 | 60.9% | 54.7% | +6.2pp |

### 3d — NEUT patterns (P(up) / P(down), 4-bar)

| ID | pattern | n | P(up) 4-bar | P(down) 4-bar | base up |
|---|---|---|---|---|---|
| A01 | Doji (standard) | 6,403 | 39.1% | 60.9% | 41.2% |
| A03 | Spinning Top | 13,577 | 39.2% | 60.8% | 41.2% |
| C11 | Long-Legged Doji | 1,351 | 39.4% | 60.6% | 41.2% |
| C12 | Rickshaw Man | 1,750 | 38.7% | 61.3% | 41.2% |
| C29 | High-Wave Candle | 7,837 | 39.3% | 60.7% | 41.2% |

### 3d — patterns that never fired (n=0)

B06, B09, B14, B16, B21, S04, S11, S16, A06, A15, C01, C02, C26. Notes: C01/C02 Breakaway never fire at either TF — the flagged suspect is the fifth-candle midpoint-recovery leg (definitions-40new §4 uncertainty), not the family; the definition was NOT loosened. B14/B16/A06 (Rising/Falling Three Methods, Mat Hold) and B09/S11 (Abandoned Baby) need 5-candle / gap-adapted structures that essentially never complete at 1d/3d. B21 Meeting Lines and A15 Advance Block are also zero at 3d (as at 1d); C28 fires, n=3 — n only, no rate. B06/S04/S16 fire a handful of times at 1d (n=3/1/19) and zero at 3d; S03 fires rarely at both (n=14/3).

### 3d — per-coin n for the ≥+5pp cells (BTC / ETH / BNB + top coin; n only, no rate claims — all per-coin n <100)

| ID | pattern | BTC n | ETH n | BNB n | top coin (n) |
|---|---|---|---|---|---|
| A04 | White Marubozu | 1 | 0 | 1 | BTTC (8) |
| B12 | Bullish Kicker | 3 | 1 | 1 | LUNC (5) |
| C39 | Piercing Line — Deep | 4 | 2 | 2 | NEXO (8) |
| C25 | Bullish Side-by-Side White Lines | 1 | 2 | 1 | ZEC (5) |
| C37 | Bullish Engulfing — Long | 13 | 6 | 7 | PROM (15) |
| B10 | Three Inside Up | 1 | 1 | 2 | ASR (6) |
| B04 | Piercing Line | 5 | 6 | 3 | QNT (11) |
| S13 | Bearish Kicker | 1 | 1 | 4 | GPS (6) |
| S17 | Dark Cloud Cover | 3 | 2 | 2 | GMX (6) |
| C40 | Dark Cloud Cover — Deep | 2 | 2 | 1 | ENS (5) |
| A21 | Bullish Doji Star | 1 | 0 | 0 | AAVE (5) |
| S02 | Bearish Belt Hold | 1 | 0 | 2 | DUSK (6) |

## Multiple-testing note (for the coordinator)

- This worker: 100 patterns × 2 TFs = 200 pooled 4-bar cells. Clearing +5pp with n≥100: **5 at 1d, 12 at 3d — 17/200 (8.5%)**.
- Under a null of no signal, with ~74 (1d) / ~65 (3d) patterns at n≥100, a +5pp clearance is a weak bar: at n≈150 the standard error of a rate near 50% is ~4pp, so +5pp is barely over 1σ. The split-samples do not rescue them: several 'winners' flip or fade in the last 30% (1d C17: 53.9% → 48.8%; A14: 64.9% → 53.2%; 3d S17: 75.8% → 45.0%; C40: 77.6% → 39.3%; S13: 72.9% → 53.9%; B10: 51.8% → 44.7%). The ones that hold up in both halves (1d B18, A10; 3d A04, B12, C39) are still single cells out of 200 — Bonferroni at α=0.05 over 200 cells needs p≈0.00025, which none of these approaches (a +9.5pp diff at n=1,061 is roughly p≈0.001–0.01 uncorrected, before accounting for the 600+ cells across all six timeframes). **No edge is claimed.**
- Strongest *negative* signal in the set: A20 Falling Window is anti-predictive at both TFs (1d −7.7pp, n=5,287; 3d −17.6pp, n=1,564) — after a 'falling window' the price goes UP more often than base, the opposite of the textbook continuation. That is a pattern-failure finding, not a trade (it would need its own held-out test, and the 1-bar/4-bar split was not run for negative diffs).
- C30/C31 (single LONG candle) behave almost exactly as flagged in definitions-40new: very large n, rates near base (1d C30: n=16,327, pos 41.5% vs base 44.2%; C31: n=18,151, pos 55.4% vs base 55.8%; 3d C30: n=5,140, +2.0pp; C31: n=5,673, −4.2pp). Degenerate as expected, reported not redefined.

## Files

- `results_1d.json`, `results_3d.json` — per-pattern pooled + per-coin (BTC/ETH/BNB + top coin) cells, base rates, split-samples, strict_gap_n, bars/partial buckets per coin. Worker script: `worker_1d_3d.py` (log: `worker_1d_3d.log`).
- Headline numbers in this file were generated from the JSONs by script (`/tmp/gen_md.py`), not hand-copied.
