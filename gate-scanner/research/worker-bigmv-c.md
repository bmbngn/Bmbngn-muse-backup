# Worker C — Tests 9, 10, 11: intraday carry, the combo, ML-feature deciles

**Question (John):** after certain criteria, does a coin have a big move in the next 24h AND a certain direction?
**Answer in one line:** No. On big-move days (|24h return| ≥ 3%) every direction signal tested is at or below a coin flip, and adding a high-vol regime makes three of the four worse. The scanner's ML + monthly-bias direction remains unproven. The only consistent patterns in the data point the *opposite* way (momentum reverses; RSI extremes continue), and both are hypotheses for fresh-data validation, not findings to trade on.

**Files:** script `worker_c_bigmv.py`, results `worker-c-results.json`, 2%/5% cuts `worker-c-cuts.json` (all in `~/workspace/gate-scanner/research/`). Pure stdlib only (csv/zipfile/statistics/math/bisect); `combo_lib.py` was read but NOT reused (it imports numpy, forbidden here). No scanner file touched, no live scan run.

## Data & fixed definitions

- Binance 1h klines, 19,224 hourly candles per coin, 16 Sep 2024 – 25 Nov 2026. All hours **UTC** (WIB = UTC+7). open_time normalised: ≥1e14 → µs/1e6, else ms/1e3. 799 complete UTC days per coin.
- Day = UTC calendar day. Daily OHLC resampled from 1h. Day return = close(23:00 candle)/close(prev 23:00 candle) − 1.
- Big move = |24h return| ≥ 3%; 2% and 5% cuts reported where n allows.
- Realised vol (24h) = mean |1h return| over trailing 24h. High-vol regime = trailing-24h realised vol in the top quartile **for that coin** (threshold from the full sample — a mild lookahead in the threshold only, stated here, not in the signal timing).
- Split-sample: first 70% of observations by time = discovery, last 30% = holdout. **n ≥ 100 required for any claimed rate; smaller cells are "inconclusive".**
- Base rates: % up day BTC 51.7 / ETH 52.2 / BNB 54.7 / pooled 52.9. % big-move day (≥3%) BTC 15.3 / ETH 30.2 / BNB 18.1 / pooled 21.2. % up rest-of-day BTC 51.3 / ETH 50.4 / BNB 51.3. % big rest-of-day BTC 13.3 / ETH 27.9 / BNB 16.0.

### Definition choices where the brief was ambiguous (fixed before running)

- **Test 9:** first-4h = close at 04:00 / close at 00:00 − 1 (C[03:00 candle]/C[prev 23:00 candle]); rest = C[23:00]/C[03:00] − 1; full day = C[23:00]/C[prev 23:00] − 1.
- **Test 10 (a)(b)(c):** signal known at 00:00 UTC of day D, target = day D return. (a) yesterday's return ≥ +3% → UP, ≤ −3% → DOWN. (b) daily RSI(14) as of yesterday's close, simple-average method copied from `gate_scan.rsi()`; <30 → UP, >70 → DOWN. (c) monthly bias — see below. **(d):** signal known at 04:00, target = **rest-of-day** return (04:00–24:00), big-move judged on that rest-of-day return; its high-vol regime is trailing 24h ending 04:00, the others' ending 00:00.
- **Test 10 (c) monthly bias:** monthly candles from daily OHLC; 3-bar fractal swings exactly as `gate_scan.monthly_levels()` (high > both neighbours → R, low < both neighbours → S). A level is usable only once the confirming month (i+1) has fully closed, i.e. from the 1st of month i+2 — no lookahead. price_ref = yesterday's daily close. *Broken* = any daily close since the level became usable crossed it (S: close < level; R: close > level); if several are broken, the most recently broken decides (S broken → DOWN, R broken → UP). If none broken: nearest level within 5% of price_ref decides (S below price → UP, R above price → DOWN); no level within 5% → no signal. **Note:** this is the task's class definition, not the scanner's live rule — the scanner uses the most-recently-*touched* anchor (within 0.35%) and LONG if S-held or R-broken. Counts: monthly levels found BTC 11, ETH 8, BNB 11; signal present on BTC 556/799, ETH 474/799, BNB 504/799 days.
- **Test 11:** at each hour t (n=18,456/coin after 720h ATR-median + 24h warm-up): mom24 = C[t]/C[t−24]−1; RSI(14) on 1h closes (`gate_scan.rsi` method, sliding last-14 diffs); ATR ratio = ATR(14h)/median ATR(14h) over trailing 720h; dist24 = (C[t]−low24)/(high24−low24), high/low over trailing 24 candles incl. t. Target = next-24h return sign (C[t+24]/C[t]−1). Deciles by feature value, equal n.
- **Pooled split caveat:** pooled rows are the three coins' days sorted by date; the pooled 70/30 split is by that pooled order. Per-coin splits are the primary read.

---

## Test 9 — First-4h move → rest-of-day direction

Hit = rest-of-day sign matches first-4h sign. Base rate: rest-of-day up 51.3% (BTC) / 50.4% (ETH) / 51.3% (BNB).

| Cell | BTC | ETH | BNB | Pooled |
|---|---|---|---|---|
| P(rest up \| first4 up) | 50.2% (n=418; disc 48.8, hold 53.8) | 49.1% (n=434; 48.6 / 50.4) | 51.1% (n=427; 50.3 / 52.9) | **50.1% (n=1279; 49.2 / 52.4)** |
| P(rest down \| first4 down) | 47.5% (n=381; 48.8 / 44.7) | 47.9% (n=365; 50.0 / 43.7) | 48.4% (n=372; 48.6 / 47.9) | **47.9% (n=1118; 49.1 / 45.5)** |
| \|first4\| ≥ 1%: rest up \| up | 59.5% (n=74; 56.7 / 71.4, hold n=14) | 47.6% (n=143; 44.1 / 64.0) | 43.8% (n=105; 42.5 / 50.0) | 49.1% (n=322; 46.4 / 61.4) |
| \|first4\| ≥ 1%: rest down \| down | 45.1% (n=71; 47.9 / 39.1) | 51.6% (n=124; 52.8 / 48.6) | 44.3% (n=88; 41.7 / 50.0) | 47.7% (n=283; 48.2 / 46.5) |

**Verdict: no carry. The morning move does not carry the rest of the day — pooled 50.1%/47.9% vs ~51%/49% base rates, and the magnitude filter does not fix it (49.1%/47.7% pooled).** The BTC ≥1% up cell (59.5%) is n=74 with a holdout of n=14 and is contradicted by ETH/BNB — inconclusive, do not chase.

Secondary table — first-4h vs **full-day** direction (reported because asked, but it is NOT a signal):

| Cell | BTC | ETH | BNB | Pooled |
|---|---|---|---|---|
| P(full up \| first4 up) | 63.6% (n=418) | 63.1% (n=434) | 68.1% (n=427) | 65.0% (n=1279) |
| P(full down \| first4 down) | 61.4% (n=381) | 60.8% (n=365) | 60.8% (n=372) | 61.0% (n=1118) |
| \|first4\| ≥ 1%: full up \| up | 78.4% (n=74) | 70.6% (n=143) | 73.3% (n=105) | 73.3% (n=322) |
| \|first4\| ≥ 1%: full down \| down | 74.6% (n=71) | 71.8% (n=124) | 69.3% (n=88) | 71.7% (n=283) |

**This is mechanical, not predictive:** the first 4h are part of the full day, so a positive first-4h arithmetically tilts the full-day sign. The clean test is rest-of-day (above) and it is a coin flip. Do not quote the full-day numbers as an edge.

---

## Test 10 — COMBO: direction signal × high-vol regime, on big-move days only

Signals: (a) prior-day return ±3%; (b) daily RSI(14) <30/>70; (c) monthly bias (above); (d) first-4h sign (target = rest-of-day). Hit = predicted sign == target sign. **Primary universe: big-move days only, |target| ≥ 3%.**

### 10a. Big-move days (≥3%) — standalone vs joint (signal + top-quartile realised vol)

| Signal | BTC alone → joint | ETH alone → joint | BNB alone → joint | Pooled alone → joint |
|---|---|---|---|---|
| (a) prior-day | 48.1% (n=27) → 45.0% (n=20) | 53.5% (n=86) → 49.0% (n=49) | 60.0% (n=40) → 58.6% (n=29) | **54.2% (n=153; disc 51.6 / hold 65.5, n=29) → 51.0% (n=98; 48.1 / 64.7, n=17)** |
| (b) RSI extremes | 45.7% (n=35) → 28.6% (n=21) | 38.6% (n=57) → 34.4% (n=32) | 44.1% (n=34) → 57.1% (n=21) | **42.1% (n=126; 43.2 / 39.5) → 39.2% (n=74; 41.1 / 33.3)** |
| (c) monthly bias | 38.9% (n=72) → 41.4% (n=29) | 45.2% (n=135) → 54.5% (n=44) | 43.8% (n=89) → 50.0% (n=38) | **43.2% (n=296; 47.3 / 36.1) → 49.5% (n=111; 50.0 / 48.0)** |
| (d) first-4h | 49.1% (n=106) → 46.0% (n=50) | 47.5% (n=223) → 38.6% (n=83) | 53.9% (n=128) → 48.4% (n=62) | **49.7% (n=457; 48.2 / 55.8, n=86) → 43.6% (n=195; 44.6 / 35.0, n=20)** |

**Verdict: no candidate works on big-move days, and the joint version beats the standalone version for exactly one candidate (c, monthly bias) — and only from 43.2% to 49.5%, still below a coin flip.** High vol hurts (a) 54.2→51.0, (b) 42.1→39.2, (d) 49.7→43.6 pooled.

**Best candidate by holdout standalone rate: none qualifies.** The instruction was to pick by last-30% standalone rate; every holdout cell on big-move days has n < 100 except (c) pooled (36.1%, n=108) Nominally "best" holdout is (a) at 65.5% but n=29 — **inconclusive by the stated rule, not a pick.** No combo is recommended for the scanner on this evidence.

Two consistent negative findings (hypotheses only — they are the *inverse* of the tested signal, not a validated edge):
- **(b) RSI extremes are anti-predictive on big-move days:** pooled 42.1% (n=126, disc 43.2 / hold 39.5), and below 50% on all three coins (BTC 45.7, ETH 38.6, BNB 44.1). Fading the RSI signal would be 57.9% pooled on big days — but on ALL days (b) is 49.7% pooled, so the anti-predictiveness exists only in the big-move subset and needs fresh-data validation before anyone tests the inverse.
- **(c) Monthly bias is anti-predictive on big-move days:** pooled 43.2% (n=296, disc 47.3 / hold 36.1), below 50% on all three coins. This is the scanner's bias input. On all days it is 48.9% pooled — again, the wrong-way result is concentrated on big-move days.

### 10b. Secondary — all days (not just big-move)

| Signal | BTC alone → joint | ETH alone → joint | BNB alone → joint | Pooled alone → joint |
|---|---|---|---|---|
| (a) prior-day | 51.2% (n=123) → 47.4% (n=76) | 46.5% (n=241) → 42.5% (n=113) | 42.8% (n=145) → 44.6% (n=83) | **46.6% (n=509; 47.4 / 43.5) → 44.5% (n=272; 45.1 / 41.7)** |
| (b) RSI extremes | 50.2% (n=201) → 41.4% (n=70) | 48.3% (n=211) → 47.3% (n=74) | 50.6% (n=172) → 49.3% (n=67) | **49.7% (n=584; 47.9 / 53.0) → 46.0% (n=211; 45.1 / 49.0)** |
| (c) monthly bias | 48.0% (n=556) → 52.7% (n=110) | 47.0% (n=474) → 52.3% (n=88) | 51.6% (n=504) → 55.3% (n=114) | **48.9% (n=1534; 50.7 / 46.8) → 53.5% (n=312; 54.5 / 51.1)** |
| (d) first-4h | 48.9% (n=799) → 46.7% (n=199) | 48.6% (n=799) → 49.5% (n=200) | 50.0% (n=796) → 47.2% (n=199) | **49.2% (n=2394; 49.3 / 49.0) → 47.8% (n=598; 48.8 / 41.5)** |

On all days the only joint improvement is (c): 48.9% → 53.5% pooled (disc 54.5 / hold 51.1, n=312) — a ~4.6pt lift that is consistent across coins (BTC 48.0→52.7, ETH 47.0→52.3, BNB 51.6→55.3) but small, and it does **not** survive the big-move filter (49.5%, still <50%). Not a scanner change; at most a candidate for the parallel worker's monthly-bias re-test.

### 10c. 2% and 5% big-move cuts (pooled; per-coin in `worker-c-cuts.json`)

| Cut | (a) alone → joint | (b) alone → joint | (c) alone → joint | (d) alone → joint |
|---|---|---|---|---|
| ≥2% pooled | 46.7% (n=229) → 45.8% (n=144) | 49.1% (n=222) → 44.9% (n=107) | 47.5% (n=516) → 52.9% (n=155) | 49.4% (n=765) → 45.6% (n=274) |
| ≥5% pooled | 58.6% (n=70) → 60.4% (n=48) | 39.3% (n=56) → 38.5% (n=39) | 38.3% (n=115; disc 45.0 / hold 22.9) → 40.0% (n=55) | 50.6% (n=176) → 42.0% (n=81) |

Nothing at 2% beats a coin flip except (c) joint at 52.9% (n=155, hold n=31 — inconclusive). At 5% every cell is n < 100 except (c) alone (38.3%, n=115 — wrong-way) and (d) alone (50.6%, n=176 — coin flip); (a) at 58.6% is n=70, **inconclusive**. Per-coin 5% cells are tiny and wild (BTC (c) alone 15.0% n=20; BNB (a) alone 76.9% n=13) — noise, not signal.

---

## Test 11 — ML-feature deciles vs next-24h direction

n ≈ 18,456 hours/coin, 55,368 pooled. Overall % up next-24h: BTC 51.2, ETH 51.4, BNB 51.9, pooled ~51.5. Top-decile minus bottom-decile % up (all / disc / hold):

| Feature | BTC | ETH | BNB | Pooled |
|---|---|---|---|---|
| mom24 | −6.3 / −5.3 / −9.8 | −4.5 / −3.2 / −10.1 | −11.4 / −13.5 / −4.1 | **−7.4 / −7.4 / −7.5** |
| RSI(14) 1h | +0.8 / +1.5 / −1.4 | −3.7 / −0.3 / −11.2 | −6.7 / −8.2 / −3.3 | **−3.0 / −2.0 / −5.4** |
| ATR ratio | −0.7 / +4.3 / −10.8 | −8.2 / −8.7 / −6.9 | −9.1 / −8.5 / −10.7 | **−5.7 / −3.5 / −10.4** |
| dist to 24h hi/lo | −3.5 / −4.6 / −1.2 | −4.9 / −3.9 / −7.6 | −2.7 / −3.8 / −0.0 | **−3.5 / −4.0 / −2.2** |

**Verdict: no feature rank-orders next-24h direction in the direction the scanner assumes. Every top-minus-bottom spread is negative — the highest feature values are *less* likely to be up tomorrow.**

Pooled decile % up (D1 → D10): mom24 52.1, 54.1, 53.1, 51.5, 52.8, 51.4, 52.2, 51.4, **47.2, 44.8**; RSI 52.5, 52.6, 52.6, 53.3, 51.5, 50.4, 51.3, 48.4, 48.7, 49.5; ATR ratio 56.9, 51.8, 51.9, 50.7, 52.3, 48.2, 49.4, 47.5, 50.6, 51.3; dist 52.2, 52.6, 53.2, 52.5, 51.7, 51.7, 49.6, 49.2, 49.3, 48.7. Mean next-24h return by pooled decile is flat (±0.12%) for every feature — the %up differences are small-move frequency effects, not large moves.

The one pattern with structure is **mom24**: D1–D8 flat (~51–54% up), then a cliff at D9/D10 (47.2% / 44.8% pooled), present on all three coins (BTC D10 45.8, ETH D9 42.2 / D10 45.9, BNB D10 44.7) and split-consistent pooled (−7.4 disc / −7.5 hold). I.e. **strong 24h momentum reverses over the next 24h** — the opposite of momentum continuation. RSI and dist show a mild version of the same tilt (high values → slightly less likely up); ATR ratio is non-monotonic (pooled D1 56.9% up is the outlier, D6–D8 dip to ~48%, D10 back to 51.3%) — no usable ordering, and its per-coin top-bottom signs flip between discovery and holdout on BTC (+4.3 / −10.8).

Full per-coin decile tables (n, mean ret24, %up, disc/hold %up) are in `worker-c-results.json` under `coins/<SYM>/test11` and `pooled/test11`.

---

## Proposals only (no scanner change made)

1. **Do not add any of (a)–(d), alone or with high-vol, as a direction input.** On the universe John asked about (big-move days) all four are ≤54% standalone pooled and three of four get worse with high vol. Monthly bias — the scanner's existing bias input — is 43.2% on big-move days pooled (n=296) and 36.1% in holdout: the direction the scanner currently leans is, on this evidence, the wrong way on exactly the days that matter.
2. **The two leads worth a fresh-data test (not a build):** (i) *mom24 reversal* — fade the top mom24 decile / short after extreme 24h runs, next-24h; (ii) *faded RSI extremes* — trade against daily RSI <30/>70 on big-move days (57.9% pooled as the inverse). Both need validation on data outside 16 Sep 2024 – 25 Nov 2026 (or a pre-registered holdout within it) before any scanner discussion, because both were found by looking at the same data that would "confirm" them.
3. **Re-test monthly bias with the scanner's own anchor-touch definition** (most-recently-touched level, 0.35% tolerance) rather than the task's nearest-level classes — the two definitions disagree on which level decides, and the parallel worker's result plus this one should be compared before concluding the bias input is wrong-way rather than mis-implemented here.
4. **Do not use first-4h vs full-day direction as evidence of carry** — it is overlap, not prediction. Any future intraday-carry test must use rest-of-day (or a forward window starting after the signal) as the target.
5. **If direction is ever re-tested, test the inverse of the ML features** (high mom24/RSI/dist → DOWN) rather than the assumed continuation direction — the deciles say the ranking exists, it just points down.
