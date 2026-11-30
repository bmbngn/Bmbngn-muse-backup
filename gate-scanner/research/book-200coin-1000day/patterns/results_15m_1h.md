# PT-1 results — 100 patterns (60 phase-9 + 40 new) on 15m and 1h

**Worker:** PT-1 (timeframes 15m + 1h). **Window:** 2024-03-01 to 2026-11-27. **Universe:** 200 coins (existing-100 + universe-100new). **Contract:** `phase9/definitions.md` + `patch_v2.md` (Amendment v2, `<=` engulfing/open-inside-body legs) + `book-200coin-1000day/patterns/definitions-40new.md` (C01–C40). Script: `worker_pt1.py` (60-pattern detector reused verbatim from census-validated `phase9/worker_15m.py`; C01–C40 implemented in `detect40`).

## Method (fixed, per contract)

- Outcome: **primary** sign of `C[i+4]-C[i]`; **secondary** sign of `C[i+1]-C[i]`. Ties count as neither (excluded from numerator and denominator). Positive per direction class: BULL/CONT-BULL = up, BEAR/CONT-BEAR = down, NEUT = report P(up)/P(down), no positive.
- Base rate: unconditional P(up) (or P(down) for BEAR) over the same forward window on the same timeframe/scope.
- **n≥100 rule:** below 100 occurrences only n is reported, no rate.
- Split-sample: first-70% / last-30% (by time, pooled) only where (positive − base) ≥ 5pp AND n≥100.
- Completion validity: a pattern completing at bar `i` counts only if `t[i]-t[i-20] == 20*step` (covers LONG med20, trend `C[i-1]` vs `C[i-6]`, 5-candle lookback); an outcome at horizon h counts only if `t[i+h]-t[i] == h*step`. This drops any completion/outcome crossing a time gap instead of fabricating bars.
- Gap patterns use the ADAPTED definitions. `strict_gap_n` = pooled count of bars where `open[i] != close[i-1]` (per the task definition); `strict_gap_literal_n` = pooled count of literal strict gaps (`open[i] > high[i-1]` or `open[i] < low[i-1]`). Both are reported per gap pattern in the JSONs.

## 15m — summary

- Bars pooled: **15,994,668** across 200 coins (min 6,196, max 96,192). Base rates: P(up) 4-bar **0.4906** (n=15,993,864), 1-bar **0.4934** (n=15,994,467).
- `open[i] != close[i-1]` mismatches pooled: **9,526,817** (59.6% of transitions). Literal strict gaps pooled: **979,637**. Spot check (BTC, LPT 15m): median |open − prev close| among literal-gap bars = 1 tick, 0 of them exceed 1% of price — the 'gaps' are one-tick dust past a 1-tick-range prior bar, not real gaps. The 'no gaps in crypto' conclusion stands.
- Time gaps found: **RED only — last bar before gap opens 2025-03-06 08:45 UTC, next opens 16:00 UTC**. RED's genuine source hole (2025-03-06 09:00–15:00 UTC opens) is the only gap in either timeframe; completions/outcomes crossing it were excluded by the contiguity rule, never fabricated.
- Rate-bearing 4-bar cells (n≥100, non-NEUT): **91** of 95. Cells clearing +5pp (4-bar): **3**. Cells clearing +5pp (1-bar): **5**.

### 15m — top 10 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|
| S04 | Bearish Three-Line Strike | CONT-BEAR | 156 | 0.5800 | +0.0706 | 0.6222 | +0.1157 |
| C26 | Bearish Side-by-Side White Lines | CONT-BEAR | 102 | 0.5800 | +0.0706 | 0.6022 | +0.0956 |
| C05 | Three Stars in the South | BULL | 5,330 | 0.5435 | +0.0529 | 0.5744 | +0.0810 |
| B15 | Concealing Baby Swallow | BULL | 1,522 | 0.5274 | +0.0368 | 0.5507 | +0.0573 |
| A16 | Deliberation (Stalled) | BEAR | 28,908 | 0.5461 | +0.0367 | 0.5296 | +0.0230 |
| A11 | Homing Pigeon | BULL | 10,007 | 0.5246 | +0.0340 | 0.5124 | +0.0190 |
| C15 | Matching Low | BULL | 121,152 | 0.5214 | +0.0308 | 0.5229 | +0.0294 |
| C16 | Matching High | BEAR | 114,382 | 0.5394 | +0.0300 | 0.5391 | +0.0325 |
| B19 | Three-Line Strike (bullish) | CONT-BULL | 234 | 0.5202 | +0.0296 | 0.5498 | +0.0563 |
| C23 | Bullish Tri-Star | BULL | 3,886 | 0.5195 | +0.0289 | 0.5134 | +0.0200 |

### 15m — bottom 5 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|
| B09 | Bullish Abandoned Baby | BULL | 387 | 0.3684 | -0.1222 | 0.4491 | -0.0443 |
| A20 | Falling Window | CONT-BEAR | 499,683 | 0.4554 | -0.0540 | 0.4426 | -0.0639 |
| S11 | Bearish Abandoned Baby | BEAR | 348 | 0.4577 | -0.0517 | 0.4433 | -0.0633 |
| C27 | Two Black Gapping Candles | CONT-BEAR | 176,454 | 0.4580 | -0.0514 | 0.4522 | -0.0544 |
| B06 | Three White Soldiers | BULL | 1,296 | 0.4406 | -0.0500 | 0.4302 | -0.0632 |

### 15m — NEUT patterns (P(up) / P(down), 4-bar)

| ID | Pattern | n | P(up) | P(down) | base P(up) |
|---|---|---:|---:|---:|---:|
| A01 | Doji (standard) | 1,902,482 | 0.4899 | 0.5101 | 0.4906 |
| A03 | Spinning Top | 3,670,186 | 0.4895 | 0.5105 | 0.4906 |
| C11 | Long-Legged Doji | 432,089 | 0.4894 | 0.5106 | 0.4906 |
| C12 | Rickshaw Man | 485,585 | 0.4892 | 0.5108 | 0.4906 |
| C29 | High-Wave Candle | 1,752,605 | 0.4898 | 0.5102 | 0.4906 |

## 1h — summary

- Bars pooled: **3,998,671** across 200 coins (min 1,549, max 24,048). Base rates: P(up) 4-bar **0.4865** (n=3,997,867), 1-bar **0.4913** (n=3,998,470).
- `open[i] != close[i-1]` mismatches pooled: **2,378,813** (59.5% of transitions). Literal strict gaps pooled: **79,874**. Spot check (BTC, LPT 15m): median |open − prev close| among literal-gap bars = 1 tick, 0 of them exceed 1% of price — the 'gaps' are one-tick dust past a 1-tick-range prior bar, not real gaps. The 'no gaps in crypto' conclusion stands.
- Time gaps found: **RED only — last bar before gap opens 2025-03-06 08:00 UTC, next opens 16:00 UTC**. RED's genuine source hole (2025-03-06 09:00–15:00 UTC opens) is the only gap in either timeframe; completions/outcomes crossing it were excluded by the contiguity rule, never fabricated.
- Rate-bearing 4-bar cells (n≥100, non-NEUT): **82** of 95. Cells clearing +5pp (4-bar): **0**. Cells clearing +5pp (1-bar): **1**.

### 1h — top 10 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|
| B06 | Three White Soldiers | BULL | 231 | 0.5330 | +0.0466 | 0.4706 | -0.0207 |
| C05 | Three Stars in the South | BULL | 2,238 | 0.5238 | +0.0373 | 0.5195 | +0.0282 |
| C06 | Three Stars in the North | BEAR | 1,922 | 0.5469 | +0.0334 | 0.5169 | +0.0082 |
| A11 | Homing Pigeon | BULL | 1,258 | 0.5155 | +0.0290 | 0.5253 | +0.0340 |
| C04 | Unique Three River Bottom | BULL | 6,751 | 0.5092 | +0.0227 | 0.5130 | +0.0217 |
| C15 | Matching Low | BULL | 29,047 | 0.5079 | +0.0215 | 0.5132 | +0.0219 |
| B07 | Inverted Hammer | BULL | 109,504 | 0.5078 | +0.0213 | 0.5220 | +0.0307 |
| A18 | Stick Sandwich | BULL | 29,482 | 0.5073 | +0.0208 | 0.5073 | +0.0160 |
| A16 | Deliberation (Stalled) | BEAR | 9,112 | 0.5328 | +0.0193 | 0.5470 | +0.0383 |
| S05 | Hanging Man | BEAR | 98,939 | 0.5322 | +0.0187 | 0.5396 | +0.0309 |

### 1h — bottom 5 by (positive 4-bar rate − base)

| ID | Pattern | Class | n | pos 4-bar | diff | pos 1-bar | diff 1-bar |
|---|---|---|---:|---:|---:|---:|---:|
| C13 | Dumpling Top | BEAR | 1,048 | 0.4605 | -0.0531 | 0.5531 | +0.0444 |
| B20 | Ladder Bottom | BULL | 876 | 0.4406 | -0.0459 | 0.4958 | +0.0045 |
| A20 | Falling Window | CONT-BEAR | 134,957 | 0.4695 | -0.0440 | 0.4417 | -0.0670 |
| A05 | Black Marubozu | BEAR | 53,044 | 0.4728 | -0.0408 | 0.4379 | -0.0708 |
| A04 | White Marubozu | BULL | 50,727 | 0.4473 | -0.0392 | 0.4167 | -0.0746 |

### 1h — NEUT patterns (P(up) / P(down), 4-bar)

| ID | Pattern | n | P(up) | P(down) | base P(up) |
|---|---|---:|---:|---:|---:|
| A01 | Doji (standard) | 450,611 | 0.4853 | 0.5147 | 0.4865 |
| A03 | Spinning Top | 951,395 | 0.4840 | 0.5160 | 0.4865 |
| C11 | Long-Legged Doji | 103,446 | 0.4814 | 0.5186 | 0.4865 |
| C12 | Rickshaw Man | 125,043 | 0.4810 | 0.5190 | 0.4865 |
| C29 | High-Wave Candle | 524,500 | 0.4843 | 0.5157 | 0.4865 |

## Every ≥ +5pp cell (4-bar primary) with split-sample

### 15m: 3 cell(s)

- **S04 Bearish Three-Line Strike** (CONT-BEAR): n=156, pos 4-bar **0.5800** vs base 0.5094 (**+0.0706**), pos 1-bar 0.6222 (diff +0.1157). Binomial z vs base ≈ 1.7 (n_non-tie=150, nominal p ≈ 0.084 two-sided, BEFORE any multiple-testing correction). Split-sample 4-bar: first-70% **0.6058**, last-30% **0.5217**.
  Per-coin (n<100 everywhere, so rates withheld per the n≥100 rule): BTC n=1, ETH n=0, BNB n=0, top coin AWE n=8. The pooled n is spread thinly across coins — no single coin carries the result.
- **C26 Bearish Side-by-Side White Lines** (CONT-BEAR): n=102, pos 4-bar **0.5800** vs base 0.5094 (**+0.0706**), pos 1-bar 0.6022 (diff +0.0956). Binomial z vs base ≈ 1.4 (n_non-tie=100, nominal p ≈ 0.16 two-sided, BEFORE any multiple-testing correction). Split-sample 4-bar: first-70% **0.5652**, last-30% **0.6129**.
  Per-coin (n<100 everywhere, so rates withheld per the n≥100 rule): BTC n=0, ETH n=0, BNB n=0, top coin GNO n=8. The pooled n is spread thinly across coins — no single coin carries the result.
- **C05 Three Stars in the South** (BULL): n=5,330, pos 4-bar **0.5435** vs base 0.4906 (**+0.0529**), pos 1-bar 0.5744 (diff +0.0810). Binomial z vs base ≈ 7.6 (n_non-tie=5,211, nominal p ≈ 2.3e-14 two-sided, BEFORE any multiple-testing correction). Split-sample 4-bar: first-70% **0.5523**, last-30% **0.5226**.
  Per-coin (n<100 everywhere, so rates withheld per the n≥100 rule): BTC n=42, ETH n=56, BNB n=49, top coin SUI n=59. The pooled n is spread thinly across coins — no single coin carries the result.

### 1h: 0 cell(s)

None. Best 4-bar cell on this timeframe is below +5pp (see top-10 table above).

## Multiple testing — read this before claiming anything

- Cells tested for the +5pp claim: 100 patterns × 2 timeframes = **200** 4-bar cells (91 rate-bearing on 15m, 82 on 1h after the n≥100 / non-NEUT filter; 173 rate-bearing cells in total).
- Cells clearing +5pp on the 4-bar primary: **3 of 200 (15m only), 0 on 1h**.
- Two of the three (S04 n=156, C26 n=102) sit just above the n=100 floor, where the binomial standard error of a ~50% rate is ≈ 5pp — a +5pp reading there is ~1 standard error, i.e. noise-level. Their splits do not hold up cleanly either (S04 fades 60.6% → 52.2%; C26's last-30% is 61.3% but on ~30 occurrences).
- The one large-n clearer, **C05 Three Stars in the South (15m, n=5,330, +5.29pp, z≈7.7 nominal)**, does NOT replicate at the same strength on 1h (+3.73pp, n=2,238, below the +5pp bar) and fades in the split (55.2% first-70% → 52.3% last-30%). A nominal z that survives a Bonferroni correction on paper still does not survive the cross-timeframe + split-sample check. **No edge is claimed from any single cell.** The coordinator's Bonferroni / false-discovery note should treat the 3 clearers as the expected tail of 173 noisy cells, not as three discoveries.
- NEUT patterns are all at base: every doji/spinning-top/high-wave variant has P(up) within 0.15pp of base on 15m and within 0.55pp on 1h, on n up to 3.67M. Indecision predicts nothing about direction at either horizon.

## Small-n patterns (n<100 pooled — count only, no rate claim)

- **15m**: B14 Rising Three Methods (n=45), A06 Falling Three Methods (n=38), A15 Advance Block (n=99), C32 Three Identical Crows (n=99)
- **1h**: B09 Bullish Abandoned Baby (n=18), B14 Rising Three Methods (n=9), B16 Mat Hold (bullish) (n=54), B19 Three-Line Strike (bullish) (n=43), B21 Meeting Lines (n=75), S04 Bearish Three-Line Strike (n=42), S11 Bearish Abandoned Baby (n=15), S16 Bearish Mat Hold (n=61), A06 Falling Three Methods (n=8), A15 Advance Block (n=18), C26 Bearish Side-by-Side White Lines (n=5), C28 Bearish Meeting Lines (n=75), C32 Three Identical Crows (n=27)
- Notes: B06/S03 (Three White Soldiers / Three Black Crows) are rare even with the v2 `<=` legs (15m n=1,296/1,510; 1h n=231/356) — the triple-LONG + stepping + wick conditions bind, as the phase-9 patch already found. C32 Three Identical Crows is rare (15m n=99, 1h n=27) despite its near-vacuous open legs — the low-close (bottom-10%-of-range) legs bind. C30/C31 behave exactly as the definitions file warned: huge n (15m 1.84M/1.85M, ~11.5% of all bars each) with positive rates BELOW base (C30 pos 0.4580 vs base up 0.4906; C31 pos 0.4761 vs base down 0.5094) — a single LONG candle with no trend or follow-through condition predicts nothing. No pattern fired 0 times on either timeframe.

## Validation performed

1. **Census (§4) on BTC 15m, first 76,896 bars from 2024-09-16:** S08 2,061 vs 2,062 (−0.05%), S05 1,902 vs 1,903 (−0.05%), B02 2,048 vs 2,050 (−0.10%), B07 1,821 vs 1,821 (0.00%), B01 7,359 vs 7,363 (−0.05%), S01 7,404 vs 7,414 (−0.13%), A01 6,520 vs 6,365 (+2.44%) — all within tolerance (±2%, A01 ±10%). B03/S07 gate struck per Amendment v2, as in phase 9.
2. **Subset/partition checks (§7 of definitions-40new), pooled, both TFs:** all 12 hold EXCEPT the C33+C34 = B02 exact partition. Measured: 15m C33+C34 = 414,064 vs B02 = 507,719 (gap 93,655); 1h 111,326 vs 117,995 (gap 6,669). The gap is **entirely** zero-body candles (C==O, U==0, W>0 — e.g. BTC bar O=H=C=107,237.53, L=107,237.52) that satisfy colour-blind B02 but are neither white nor black. Verified per coin (BTC gap 5, BNB 12, LPT 274, C98 1,380 — all exactly the C==O count). The §7 claim is wrong as written, not the implementation: the written rules were followed exactly. The gap concentrates in low-price coins where 1-tick granularity makes O==H==C common (C98: 1,380 of 3,265 B02). All other subset checks pass on both TFs (C08≤A22, C09≤B05, C10≤S09, C11≤A01, C12≤A01, C13≤A14, C14≤A13, C29≤A03, C37≤B01, C38≤S01, C39≤B04, C40≤S17). C12 (n=485,585) > C11 (n=432,089) on 15m, as the definitions note allows (0.35 vs 0.40 wick thresholds plus the centring leg).
3. **Independent spot check (hand-rolled loop implementation, no detector reuse), BTC 15m, full window:** C05 n=42 (JSON: 42); B01 n_4bar=9,264, pos 4-bar 0.4841 (JSON: 9,264, 0.4841). Exact match.
4. **n≥100 rule enforced in the JSONs:** every pooled cell with n<100 has null rates; verified programmatically (0 violations on either TF). Per-coin BTC/ETH/BNB cells likewise null rates when that coin's n<100.
5. **RED hole:** only time gap in either TF. 15m: last bar before gap opens 2025-03-06 08:45 UTC, next opens 16:00 UTC; 1h: 08:00 → 16:00 UTC. Consistent with the stated 09:00–15:00 UTC hole (opens). Contiguity rule excluded affected completions/outcomes; nothing was fabricated. All other 199 coins have zero time gaps on both TFs.

## Files

- `results_15m.json`, `results_1h.json` — per pattern: direction class, adapted flag, global cell (n, n_4bar, n_1bar, pos/up/down 4-bar and 1-bar, ties, split_4bar where triggered), per-coin sub-table (BTC, ETH, BNB + top coin by n), strict_gap_n / strict_gap_literal_n / strict_separating_lines_n, notes; plus global and per-coin base rates, bars per coin, mismatch counts, time gaps.
- `worker_pt1.py` — the run script (log: `worker_pt1.log`).
- Sibling files `results_12h.json`, `results_1d.json`, `results_3d.json`, `results_4h.json` in this directory are other workers' outputs, not PT-1's.

