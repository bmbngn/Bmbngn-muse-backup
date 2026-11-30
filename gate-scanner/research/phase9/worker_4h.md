# Phase 9 worker — 4h timeframe

## Data
- Window: Sep 2024 – Nov 2026, Binance-vision klines via `common.load_klines(coin, "4h")`.
- Bars per coin: **117,612 pooled**. BTC/ETH/BNB/PEPE/SOL/LINK: 4,896 each; TAO/RENDER/FET/AXS/SAND/IMX/ARB/OP/STRK/PENDLE/QNT/POLYX/FIL/AR/THETA/UNI/AAVE/INJ: 4,902 each. All bar-to-bar time steps are exactly 14,400,000 ms (no gaps).
- Base rates (global, pooled): P(up) 4-bar **48.46%** (n=116,513), P(up) 1-bar **48.87%** (n=115,360). For BEAR patterns the comparable base is P(down) 4-bar = 51.54%.

## Open == prev-close check (definitions §2)
- Exact float equality `open[i] != close[i-1]`: **63,034 / 117,612 bars mismatch (53.6%)** — BTC 2,320/4,895; ETH 2,427; QNT 3,434 (worst); AAVE 3,493.
- This is **CSV price quantization, not real gaps**: median |open − prev close| is 0, p90 ≤ ~0.1%, max 0.63%. Low-priced coins are quoted to $0.01 in the source CSVs, so one tick = 0.4–0.6% (e.g. AR at $1.59: a 1-cent open/close difference = 0.63%). BTC's only "gap" is 0.00065% (one cent on $103k).
- Literal strict-gap inequality `O[i] > H[i-1]` or `O[i] < L[i-1]`: **386 / 117,576 bars (0.33%; 233 up, 153 down)**, max size 0.63%, every one within one stored-price tick. **Zero genuine gaps.** `strict_gap_n = 0` in the JSON records that structural fact; the literal 386 count is documented in each gap pattern's `notes` field.
- Separating-lines strict variants (i-1 DOJI): B17 strict n=2,770 pooled (BTC 146, ETH 139, BNB 119); A17 strict n=3,205 pooled (BTC 110, ETH 128, BNB 121).

## Census cross-check (BTC 4h vs 15m census rates)
| pattern | BTC 4h | 15m census | ratio |
|---|---|---|---|
| Shooting Star (S08) | 2.25% (110) | 2.68% | 0.84× |
| Hanging Man (S05) | 2.12% (104) | 2.47% | 0.86× |
| Hammer (B02) | 3.13% (153) | 2.67% | 1.17× |
| Inverted Hammer (B07) | 1.33% (65) | 2.37% | 0.56× |
| Morning Star (B03) | **3.43% (168)** | 0.74% | **4.6×** |

Morning Star is the only one outside the 3× band, so I re-checked the detector before proceeding. **The detector is correct — the 0.74% census figure does not reproduce:**
- I ran the census function from `trigger-bigmove/trigger.py` `patterns_15m` **verbatim** on BTC 4h: it returns exactly my numbers (ss 110, hm 104, ham 153, ih 65, ms 168).
- The same verbatim function on BTC 15m (78,336 bars, dataset now 1,440 bars longer than the census's 76,896) reproduces the other four census counts within ~2% (ss 2,104 vs 2,062; hm 1,936 vs 1,903; ham 2,091 vs 2,050; ih 1,862 vs 1,821) — but gives Morning Star **2,675 (3.41%)**, not 569 (0.74%).
- Leg decomposition is nearly identical across timeframes (bearish i-2 ~50%, small i-1 32–38%, bull-above-mid ~36%, downtrend ~49%; joint 3.41% @15m, 3.71% @1h, 3.43% @4h). Morning Star is genuinely a ~3.4% pattern; the 0.74% in definitions.md §4 cannot be reproduced from the published census function at any timeframe (closest variants: DOJI-middle 732 = 0.93%, LONG(i-2) 503 = 0.64%).
- **Flag for the coordinator / 15m worker:** the §4 ±2% gate for B03 (and S07, same 569/570 pair) cannot pass with the verbatim census function. No definition was changed here; B03/S07 are implemented exactly as written in definitions.md.

## Top 5 / bottom 5 by (positive rate − base rate), global 4h, 4-bar primary
Base: BULL/CONT-BULL vs P(up)=48.46%; BEAR/CONT-BEAR vs P(down)=51.54%. NEUT patterns (A01, A03) have no positive rate and are excluded from this ranking.

Top 5, all n (note the first three are unclaimable, n<100):
1. A15 Advance Block — +48.46pp, n=1 (pos 100%, meaningless)
2. B15 Concealing Baby Swallow — +26.54pp, n=8
3. S16 Bearish Mat Hold — +23.46pp, n=4
4. A13 Tower Bottom — +8.99pp, n=94 (just under the n≥100 bar)
5. **S14 Three Inside Down — +7.36pp, n=552, pos 58.90%** ← only claimable one

Top 5 with n≥100:
1. **S14 Three Inside Down — +7.36pp, n=552, pos 58.90%**
2. S17 Dark Cloud Cover — +4.63pp, n=912, pos 56.17%
3. S09 Bearish Harami — +4.15pp, n=983, pos 55.69%
4. A16 Deliberation (Stalled) — +4.01pp, n=315, pos 55.56%
5. S13 Bearish Kicker — +3.85pp, n=755, pos 55.39%

Bottom 5 with n≥100:
1. A05 Black Marubozu — −8.40pp, n=411, pos 43.14% (a BEAR pattern that goes *up* more often than base)
2. A09 Upside Tasuki Gap — −4.90pp, n=1,053, pos 43.56%
3. S02 Bearish Belt Hold — −4.32pp, n=942, pos 47.22%
4. A17 Bearish Separating Lines — −3.68pp, n=5,737, pos 47.86%
5. B10 Three Inside Up — −3.67pp, n=452, pos 44.79%

## Patterns with (positive − base) ≥ 5pp AND n≥100
- **Exactly one: S14 Three Inside Down, +7.36pp, n=552, pos 58.90% vs base 51.54%.** Split-sample: first 70% 60.63%, last 30% 54.88% — above base in both halves. (Its mirror, B10 Three Inside Up, is −3.67pp — the edge is one-sided, not a symmetric inside pattern.)
- Near-misses: A13 Tower Bottom +8.99pp but n=94 (no claim per the n≥100 rule); S17 +4.63pp, S09 +4.15pp, A16 +4.01pp.
- 1-bar secondary: best claimable is S05 Hanging Man +6.52pp at n=2,409 (pos 57.65% vs 1-bar base down 51.13%); B12 Bullish Kicker +5.90pp at n=686.

## NEUT patterns (no positive rate)
- A01 Doji: n=12,932, P(up) 4-bar 47.66% vs base 48.46% (−0.8pp); P(down) 52.34%.
- A03 Spinning Top: n=29,343, P(up) 4-bar 47.91% vs base 48.46% (−0.5pp). Both are base-rate noise, as expected for indecision patterns.

## Zero / near-zero occurrence patterns (reported honestly, definitions NOT loosened)
Eight patterns have n=0 pooled over 117,612 bars; nine more have n<100.
- **B06 Three White Soldiers (0) and S03 Three Black Crows (0): structural, not a bug.** Relaxed check: 3 consecutive LONG same-direction candles occur 386× (bull) / 274× (bear); adding U≤B leaves 294×. The killer is the open-inside-prior-body leg: in crypto O[i] ≈ C[i-1] sits exactly *at* the edge of the prior body, so the strict "open strictly inside prior body" inequality fails (except on tick noise). Same boundary effect as the gap leg.
- **B09 / S11 Abandoned Baby (0 each): structural.** Relaxed (LONG + DOJI + LONG, no range legs): 218× pooled. The binding leg `L(i) ≥ H(i-1)` requires candle i to sit entirely above the doji — a gap leg, impossible when O[i]=C[i-1]≤H(i-1).
- **B14 / B16 Rising Three Methods / Mat Hold (0), S04 (0), A06 Falling Three Methods (0): genuine rarity.** Even the relaxed B14 (LONG + 3 inside-range bearish + LONG breakout, no close-partition) is 0 pooled; relaxed S16 is 5 (full definition 4). Five-candle LONG-gated structures barely occur in ~4,900 4h bars per coin.
- Other n<100: A15 (1), B19 (2), B21 (2), S16 (4), B15 (8), A11 (8), B20 (21), A14 (89), A13 (94).

## Files
- `results_4h.json` — full schema (§5): global + per-coin (all 24) cells for all 60 patterns, base rates, bar counts, mismatch counts.
- `worker_4h.py` — the implementation (definitions.md verbatim).
- `worker_4h_aux.json`, `worker_4h_strict.json` — cross-check and strict-count evidence.
