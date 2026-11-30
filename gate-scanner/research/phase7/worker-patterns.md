# Phase 7 worker — pattern-trigger event lists (T11, T13, T17, H29)

**Worker:** strategies 2–4 (pattern triggers). **Date:** 2026-11-28.
**Status:** all four triggers implemented exactly as written in the prior batches. **No trigger was dropped.**
Paper trade only; no real money; no scanner changes.

## Files produced

| File | Events |
|---|---|
| `events_t11.jsonl` | 1,082 (all SHORT) |
| `events_t13.jsonl` | 545 (all SHORT) |
| `events_t17.jsonl` | 451 (all SHORT) |
| `events_h29.jsonl` | 904 (451 SHORT + 453 LONG) |
| `dropped_degenerate.jsonl` | 20 rows dropped, TP/SL ≤ 0 (see below) |
| `build_events.py` | generator (this worker's code) |
| `verify_events.py` + `verify_events.log` | independent verification + spot-checks |
| `build_events.log`, `build_meta.json` | build log, per-coin cutoffs/counts/SL stats |

Schema (exact, one JSON object per line): `{"ts", "coin", "side", "entry", "sl", "tp1", "tp2", "tp3", "lev"}`.
`ts` = UTC ISO of the triggering 15m candle's CLOSE (e.g. `2025-07-01T14:45:00Z`).
`entry` = that candle's close. `lev` is always 20.

## Definitions — VERBATIM from the prior batches

Atomic conditions, quoted verbatim from `trigger-bigmove/trigger.py` (which reuses `combo30/combo30.py`):

- **PB (bearish pattern):** "shooting star or hanging man after uptrend (C[i-1]>C[i-6])". Shapes (census defs): "shooting/inverted hammer: upper wick >= 2x body, lower wick <= body, body <= range/3. Hammer/hanging man: mirror (lower wick >= 2x body, upper <= body, body <= range/3)."
- **SW_B / SW_U (sweep):** "15m sweep — wick beyond prior-20 swing high/low, close back inside (H[i] > max H[i-20:i] and C[i] < that max; mirror for lows)."
- **RSI_B:** "Wilder RSI(14) on 15m closes > 70".
- **MOMREV_B (mom-reversal):** "24h return (close vs 96 bars ago) in the top decile of that coin's discovery distribution -> fade the move."
- **VOLREG (hot vol):** "mean |1h return| over the last 24h in the top quartile of that coin's discovery distribution."
- **FRESH:** "monthly-anchor age N <= 24h. N = hours since price last touched a monthly swing level within 0.35% (scanner's rule: levels = calendar-month swing highs/lows, fractal; a level dated month M is usable only from the start of month M+2; N capped at 1000h, no touch -> N=1000)."
- **BIAS_B / BIAS_U (monthly bias):** "monthly bias (from the nearest-touched level: S holding or R broken = LONG; S broken or R holding = SHORT; no level = NEUTRAL) agrees with the trade side."

Trigger conjunctions, verbatim from `trigger.py`'s `TRIG` dict and `combo30.py`'s `H` dict:

- **T11 — SHORT:** `FRESH & BIAS_B & PB` — "fresh anchor + bias SHORT + bearish pattern". Continuation direction (trade SHORT, the pattern/bias direction). Prior batch (majors only): best reportable pair — holdout P(24h ≥3% down) = 11.0%, n=118, EV 0.52%, base 7.9% inside the CI, i.e. not significant.
- **T13 — SHORT:** `MOMREV_B & RSI_B & VOLREG` — "mom-reversal (top-decile 24h) + RSI>70 + hot vol". Continuation direction (SHORT, fading the extended move). Prior batch: holdout P(24h ≥3%) = 26.9%, **n=26**, EV 1.26% — **EXPLORATORY, small-n**.
- **T17 — SHORT:** `SW_B & FRESH & VOLREG` — "sweep high + fresh anchor + hot vol". Continuation direction (SHORT). Prior batch: holdout P(24h ≥3%) = 17.9%, **n=39**, EV 0.85% — **EXPLORATORY, small-n** (the only small-n candidate whose discovery rate, 22.6%, was close to its holdout rate).
- **H29 — REVERSAL, both sides:** from `combo30.py`, `H29: sweep & fresh anchor & top-quartile vol`, direction **reversal**. Verbatim side rule from the code: bear leg `SW_B & FRESH & VOLREG → SHORT`; bull leg `SW_U & FRESH & VOLREG → LONG`. I.e. a sweep of the highs is faded SHORT, a sweep of the lows is faded LONG — the trade goes *against* the sweep, which is the reversal hypothesis (combo-30 report: "sweep + fresh anchor + hot market", holdout race win 42.1%, **n=309 bars but only 70 distinct coin-days**, pooled 40.4% vs ~35% base — **EXPLORATORY, reversal hypothesis, small effective-n**).

**Note for the engine worker — H29 SHORT ≡ T17:** the H29 bear leg is the *same conjunction* as T17 (`SW_B & FRESH & VOLREG → SHORT`). Verified: the 451 H29 SHORT rows are byte-identical (as JSON, sorted) to the 451 T17 rows. H29's only new content vs T17 is its 453 LONG rows. Do not double-count H29 SHORT and T17 as independent strategies.

## Data, window, and the one cutoff adaptation

- **Coins (24):** BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ. 15m / 1h / 4h Binance klines from `~/workspace/gate-scanner/research/data/<coin>_klines{15,1h,4h}/`. All 24 series start 2024-09-01, zero 15m gaps on every coin.
- **Trading window:** 1 Jul 2025 00:00 UTC → 25 Nov 2026 00:00 UTC (event `ts` in `[2025-07-01T00:00:00Z, 2026-11-25T00:00:00Z)`). Sep 2024–Jun 2025 is warmup only. Old six end 25 Nov 2026 23:45 UTC, the 18 alts end 26 Nov — truncation to 25 Nov applied as specified.
- **Dedupe:** 96 bars (24h) per (coin, trigger, side), exactly as `trigger.py`'s `collect_events`. Raw (no-dedupe) fire counts in-window: T11 4,514; T13 4,512; T17 1,845; H29 3,799 (SHORT 1,845 + LONG 1,954). Deduped pre-drop: T11 1,088; T13 545; T17 458; H29 911 (458 SHORT + 453 LONG).
- **Cutoff adaptation (the only definitional deviation, stated plainly):** the prior batches computed the MOMREV deciles and the VOLREG top-quartile cutoff from their *discovery period* (first 70% of bars). Those cutoffs cannot be reused here — they were majors-only and the discovery window overlaps the Phase 7 trading window. Instead each coin's cutoffs are computed from the **warmup only (Sep 2024–Jun 2025, before the trading window)**, per coin, same quantile definitions (mom24 10th/90th percentile; VOLREG 75th percentile of mean |1h return| last 24h). No trading-window data enters any cutoff, so there is no lookahead. Per-coin cutoffs:

| Coin | mom24 lo (%) | mom24 hi (%) | VOLREG cut (%) |
|---|---:|---:|---:|
| BTC | -2.47 | 3.18 | 0.4151 |
| ETH | -4.17 | 4.34 | 0.6197 |
| BNB | -2.77 | 2.87 | 0.4725 |
| PEPE | -7.10 | 7.87 | 1.1555 |
| SOL | -4.82 | 5.48 | 0.7543 |
| LINK | -5.64 | 6.22 | 0.8896 |
| TAO | -6.78 | 8.75 | 1.1662 |
| RENDER | -6.57 | 7.20 | 1.0437 |
| FET | -6.75 | 7.54 | 1.0632 |
| AXS | -5.97 | 5.36 | 0.8498 |
| SAND | -5.94 | 6.04 | 0.8969 |
| IMX | -6.84 | 6.64 | 1.0158 |
| ARB | -6.24 | 6.44 | 0.9300 |
| OP | -6.59 | 6.44 | 0.9841 |
| STRK | -6.78 | 6.46 | 1.0317 |
| PENDLE | -6.74 | 7.49 | 1.0724 |
| QNT | -5.02 | 6.05 | 0.8677 |
| POLYX | -6.02 | 5.65 | 0.9138 |
| FIL | -5.42 | 5.39 | 0.8361 |
| AR | -7.07 | 6.95 | 1.0652 |
| THETA | -6.32 | 6.64 | 0.9890 |
| UNI | -5.99 | 6.51 | 0.9662 |
| AAVE | -5.87 | 7.35 | 1.0026 |
| INJ | -6.72 | 7.19 | 1.0408 |

- **No lookahead:** at each 15m candle, every input uses only data with close time ≤ that candle's close (15m features trailing; RSI/MOM trailing; 1h/4h/daily inputs use only completed candles; monthly levels dated month M usable only from month M+2, so a usable level was fully determined before it could be touched). Monthly levels come from the imported `gate_scan.monthly_levels`; anchor N/bias follow combo30's 15m-touch computation verbatim.
- **VALID bars:** index ≥ 200 (history for RSI/MOM/SMA-era features) and close inside the trading window.

## How each trigger's SL is derived (scanner formula, no per-trigger stop)

No trigger has its own natural stop in the prior batches — all four use the **scanner's stop formula**, imported from `gate_scan.py`. Steps, in scanner order, per event (entry = triggering 15m close; all 1h inputs are the last 1,000 1h candles with close ≤ the trigger close; 4h inputs are completed 4h candles only):

1. **v3 wick SL:** `sl_v3 = max(1.5 × ATR(14h)%, p90 adverse 1h wick of last 72h + 0.5 × ATR%, 0.5%)`, adverse wick = (high−close)/close for SHORT, (close−low)/close for LONG. `ATR` is `gate_scan.atr` on the 1h candles.
2. **v10 vol scaling:** `sl_dist = sl_v3 × vol_factor(own_ratio, market_ratio)`, `vol_factor` = `clip(max(own, market), 1.0, 2.5)`. Own ratio = `gate_scan.vol_ratio` on the coin's 1h closes; market ratio = mean `vol_ratio` of BTC/ETH/BNB 1h closes at the same timestamp (scanner's `main()` definition).
3. **Round-number nudge** (scanner verbatim): step 1 / 25 / 500 by price; SHORT pushes the SL beyond the next round number above it (+0.25%) if within 0.5%, LONG mirrors below.
4. **v9 order-block stop:** `gate_scan.apply_ob_stop` with the Tier-1 ratio bar (1.0 — Phase 7 has no volume-rank tiering, so the scanner's base tier applies). OB candidate from `ob_stop_for`'s selection rule (SHORT: nearest unmitigated bearish OB with zone high above entry, SL = OB high + 0.1×ATR; LONG mirrored). The OB list itself is an incremental replay of `gate_scan.order_blocks` (same creation/mitigation rules), verified **exactly equal** to `order_blocks` at n4 = 500 / 1500 / 3000 / 4896 on BTC (19/19, 26/26, 34/34, 34/34 live OBs) — done because calling `order_blocks` per event is O(n²); the rules are identical, only the evaluation is incremental.
5. **TPs from the FINAL stop distance:** `TP1 = entry ± 1.5 × SLdist`, `TP2 = entry ± 2.5 × SLdist`, `TP3 = gate_scan.tp3_level(entry, direction, exp_move, SLdist, swing)` where `exp_move` = the scanner's directional median 24h move (last 30d of 1h closes, direction-only; fallback median absolute 24h move, 90d, if < 50 directional moves) and `swing` = `gate_scan.prior_daily_swing` (most recent confirmed daily swing beyond TP2, capped at 1.5× TP2 distance).
6. **Net move for the OB affordability decision** = `max(0, dir_move − 0.15%)` — fee only. Live spread and funding are not in kline data, so they are 0 here (scanner subtracts them live); stated so the engine worker knows the OB decision is fee-only.
7. **Leverage is always 20** per the Phase 7 spec — this overrides the scanner's leverage formula `min(20, floor(15/sl_dist))`.

SL/TP outcomes in the lists (post-drop): mean SL distance T11 5.11%, T13 7.53%, T17 9.34%, H29 9.67% (medians 3.77 / 7.04 / 8.19 / 8.31%; maxima 38.5 / 28.1 / 40.0 / 58.5%). Stops are wide because these triggers select hot-vol regimes (mean vol factor 1.79 / 2.18 / 2.32 / 2.32, often at the 2.5 cap) and alts have large ATRs — that is the scanner formula's own output, not a per-trigger adjustment. OB stop used rarely (T11 12/1,082; T13 0; T17 0; H29 1) — usually the OB candidate exists but is unaffordable at the Tier-1 ratio bar, so the wick stop stands with `ob_gap_flag` set (T11 796/1,082; T13 243/545; T17 248/451; H29 396/904). `ob_gap_flag` is **not** in the output schema; it is reported here only so the wide-stop pattern is understood. TP3 sources: mostly `tp2` or the prior daily swing (`swing_low` for SHORTs, `swing_high` for LONGs); `p24h` only 2× (T11).

## Dropped degenerate rows (20) — rule, not re-pricing

20 deduped events were dropped because the scanner stop made a TP (or SL) ≤ 0 — a price at or below zero, which cannot be traded at any price. All 20 are SHORTs with SL distance 40.8–59.0% (TP2 = entry × (1 − 2.5 × SLdist) < 0), all timestamped **2025-10-10T22:00Z – 2025-10-11T09:15Z** — the genuine 10 Oct 2025 crash. Verified real, not a data error: THETA's 21:00 UTC 1h candle (O 0.612, H 0.748, L 0.20, C 0.453) is confirmed by its 15m bars (L 0.20 at 21:15, H 0.748 at 21:30); ATR(14) spiked to 14.78% and the vol factor hit the 2.5 cap, giving a 55% stop. The SL/TP computation was **not** changed for these rows — they were removed, and saved verbatim (plus `sl_dist_pct` and `drop_reason`) in `dropped_degenerate.jsonl` for audit. Dropped per trigger: T11 6, T13 0, T17 7, H29 7 (all H29 drops are SHORT rows).

Rows with wide-but-positive stops (SLdist up to 58.5% on a LONG, TPs positive) were **kept** — the engine can price them; only physically impossible rows were removed. No Tier-ratio or confidence gate was applied: the task did not specify one, and applying the scanner's ratio bar would have removed most events (mean SLdist 5–10% vs typical net moves of a few %).

## Event counts (final files)

| Trigger | Total | SHORT | LONG |
|---|---:|---:|---:|
| T11 | 1,082 | 1,082 | 0 |
| T13 | 545 | 545 | 0 |
| T17 | 451 | 451 | 0 |
| H29 | 904 | 451 | 453 |

Per coin (final files):

| Coin | T11 | T13 | T17 | H29 (S/L) |
|---|---:|---:|---:|---:|
| BTC | 80 | 25 | 26 | 54 (26/28) |
| ETH | 38 | 27 | 12 | 26 (12/14) |
| BNB | 61 | 27 | 22 | 47 (22/25) |
| PEPE | 86 | 12 | 17 | 33 (17/16) |
| SOL | 69 | 14 | 30 | 58 (30/28) |
| LINK | 44 | 16 | 15 | 30 (15/15) |
| TAO | 51 | 15 | 17 | 37 (17/20) |
| RENDER | 33 | 20 | 13 | 27 (13/14) |
| FET | 20 | 23 | 15 | 30 (15/15) |
| AXS | 34 | 31 | 14 | 37 (14/23) |
| SAND | 17 | 16 | 8 | 16 (8/8) |
| IMX | 45 | 27 | 23 | 44 (23/21) |
| ARB | 69 | 26 | 39 | 78 (39/39) |
| OP | 44 | 21 | 18 | 35 (18/17) |
| STRK | 64 | 39 | 38 | 79 (38/41) |
| PENDLE | 60 | 20 | 15 | 29 (15/14) |
| QNT | 13 | 29 | 9 | 19 (9/10) |
| POLYX | 24 | 17 | 8 | 14 (8/6) |
| FIL | 13 | 33 | 11 | 22 (11/11) |
| AR | 29 | 28 | 19 | 36 (19/17) |
| THETA | 64 | 12 | 20 | 37 (20/17) |
| UNI | 16 | 28 | 14 | 26 (14/12) |
| AAVE | 77 | 13 | 18 | 34 (18/16) |
| INJ | 31 | 26 | 30 | 56 (30/26) |

## Verification

`verify_events.py` (independent code path — plain-loop recomputation from the raw klines, not the vectorised build code) passes fully:

- **Schema:** exact key order, `lev == 20`, all `ts` in the trading window, SL on the correct side of entry, TP1/TP2 equal to entry ± 1.5×/2.5× SLdist to float precision, TP3 at or beyond TP2 in the trade direction, every `entry` equals the raw 15m close at that timestamp, no duplicate (coin, ts, side), ≥ 96-bar gap between consecutive events per (coin, side), files sorted by ts.
- **H29 SHORT == T17:** confirmed identical as sorted JSON rows.
- **Hand spot-checks, 12/12 pass** (3 per trigger; first, middle, last event of each file; H29 picks include 2 LONGs + 1 SHORT). Each check recomputed the candle shape, sweep, Wilder RSI(14), 24h momentum vs the warmup cutoff, hot-vol vs the warmup cutoff, and the nearest monthly anchor (N, kind, level) + bias from the raw data. Examples (full detail in `verify_events.log`):
  - T11 OP SHORT 2025-07-01T14:45Z, entry 0.541: shooting star (upper 0.002 ≥ 2×body 0.001, lower 0, body ≤ range/3, uptrend), nearest anchor S 0.545 touched at N=0.0h, bias SHORT (S, C 0.541 < 0.545 → SHORT by the nearest-level rule: S broken = SHORT).
  - T11 PEPE SHORT 2026-06-07T14:15Z: shooting star, anchor S 2.79e-06, N=4.5h, bias SHORT.
  - T13 UNI SHORT 2025-07-02T16:45Z, entry 7.39: RSI 76.3 (> 70), mom24 +6.58% (> hi cut 6.51%), vol24 1.0113% (> cut 0.9662%).
  - T13 BTC SHORT 2026-03-01T02:45Z: RSI 70.1, mom24 +3.20% (> hi cut 3.18%), vol24 0.6735% (> cut 0.4151%).
  - T17 BNB SHORT 2025-07-17T14:00Z, entry 720.03: sweep high (H 722.42 > prior-20 max 721.80, C 720.03 < max), anchor R 697.73, N=20.75h, vol24 0.4876% (> cut 0.4725%).
  - T17 BTC SHORT 2026-11-24T12:45Z: sweep high (H 60642.8 > prior-20 max 60564, C < max), anchor S 60000, N=0.0h, vol24 0.5944% (> cut 0.4151%).
  - H29 BTC LONG 2025-07-11T16:15Z, entry 116831: sweep low (L 116605 < prior-20 min 116725, C > min), anchor R 111980, N=23.75h, vol24 0.4446% (> cut 0.4151%).
  - H29 TAO LONG 2026-03-24T11:30Z: sweep low (L 299.7 < prior-20 min 302.5), anchor S 287.5, N=12.0h, vol24 1.4910% (> cut 1.1662%).
  - H29 PEPE LONG 2026-11-24T12:45Z: sweep low (L 3.43e-06 < prior-20 min 3.44e-06), anchor S 3.63e-06, N=20.0h, vol24 1.1754% (> cut 1.1555%).

One verification subtlety worth knowing: on huge-range bars (e.g. crash bars) a single 15m candle can sweep **both** the prior-20 high and the prior-20 low, so H29 can fire a SHORT and a LONG on the same (coin, ts). Both rows are kept (they are different trades, deduped per side); the uniqueness check is on (coin, ts, side).

## Flags for the engine worker / parent

1. **T13, T17, H29 are EXPLORATORY small-n** (prior batch, majors only): T13 holdout n=26, T17 n=39, H29 holdout n=309 bars but only 70 distinct coin-days and a reversal hypothesis. The 24-coin counts here (T13 545, T17 451, H29 904) are the bigger sample the prior batch asked for — but they are still the same unproven triggers, now on alts.
2. **H29 SHORT duplicates T17 exactly** — treat them as one strategy tested twice, not two independent results.
3. **Stops are wide** (median SLdist 3.8–8.3%, p90 9.5–15.7%) because the triggers select hot-vol regimes and the scanner's vol factor is usually 1.8–2.3×. At 20× leverage the engine's sizing/lives logic will matter more than usual; a 40% stop on a SHORT is nearly untradeable in practice even though its TPs are positive (kept per the drop rule above).
4. **OB stop almost never binds** (13/2,982 events) — the lists are effectively wick-stop + vol-scaling trades, with the stop usually sitting below/above the nearest supply/demand (ob_gap). If the engine wants the OB-aware variant, it is not in these files; it would need the OB candidate per event, which the schema does not carry.
5. **No lookahead, fixed definitions, no scanner changes.** The only judgement calls, all stated above: warmup-only cutoffs (instead of the prior batches' discovery-period cutoffs), Tier-1 ratio bar for the OB decision, fee-only net move (no spread/funding in kline data), `lev = 20` per spec, and dropping 20 physically impossible (TP/SL ≤ 0) rows with the originals preserved in `dropped_degenerate.jsonl`.
