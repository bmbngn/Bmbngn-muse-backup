# Worker results — Tests 5 & 6: entry-hour edge and regime split

**Data:** Binance BTCUSDT spot. 1h candles: 19,224, 15m candles: 76,896, 16 Sep 2024 – 25 Nov 2026.
Timestamp normalisation applied as specified: open_time ≥ 1e14 divided by 1e6 (microseconds), else by 1e3.
All hours WIB (UTC+7). Script: `worker_hours_regimes.py` (same directory).

**Honesty rule applied throughout:** a claimed rate needs n ≥ 100; rates with n < 100 are shown for
completeness but never claimed as an edge. Standard errors are binomial SEs.

---

## TEST 5 — Entry-hour edge (1h 20-period breakout, next-24h outcome)

### Definitions (stated before results)

- **Signal, at the close of 1h candle i (i ≥ 20):** long if `close[i] > max(high[i-20 … i-1])`,
  short if `close[i] < min(low[i-20 … i-1])` — i.e. a close beyond the prior 20 candles' extreme.
- **Entry hour:** WIB hour of the signal candle's **close** (= open hour + 1), the hour a trader/scanner
  acting on the close would actually enter. (A 21:00 WIB scan therefore uses the candle closing at 21:00.)
- **Outcome, over the next 24 1h candles:** hit if price reaches **+1.5% in the signal direction before
  −1% against**, judged on candle highs/lows. If both levels are touched inside the same 1h candle,
  order is unknowable — counted as a **miss** and tallied separately (only 6 such cases in 1,800).
- **No de-duplication in the headline numbers** — every signal candle is an event, so overlapping
  24h windows exist; a deduplicated sensitivity check (first signal per direction per 24h) is reported below.
- Base rate = the overall hit rate across all hours (the comparison is hour-vs-hour, not vs 50%:
  the +1.5%/−1% payoff is asymmetric, so the unconditional hit rate is not expected to be 50%).

### Headline result

| | n | hit rate |
|---|---|---|
| **All signals** | **1,800** | **34.2%** |
| Long | 927 | 31.9% |
| Short | 873 | 36.7% |
| Deduped (24h gap, per direction) | 655 | 32.7% |

The deduped rate (32.7%) is within noise of the headline rate, so overlapping windows are not driving the result.

### Hit rate by entry WIB hour (close hour)

| Hour | n | Hit % | SE (pp) | 95% CI |
|---|---|---|---|---|
| 00 | 100 | 34.0 | 4.7 | 24.7–43.3 |
| 01 | 102 | 26.5 | 4.4 | 17.9–35.0 |
| 02 | 89 | 30.3 | 4.9 | 20.8–39.9 |
| 03 | 75 | 32.0 | 5.4 | 21.4–42.6 |
| 04 | 64 | 26.6 | 5.5 | 15.7–37.4 |
| 05 | 49 | 16.3 | 5.3 | 6.0–26.7 |
| 06 | 61 | 32.8 | 6.0 | 21.0–44.6 |
| 07 | 52 | 42.3 | 6.9 | 28.9–55.7 |
| 08 | 58 | 32.8 | 6.2 | 20.7–44.8 |
| 09 | 68 | 39.7 | 5.9 | 28.1–51.3 |
| 10 | 64 | 45.3 | 6.2 | 33.1–57.5 |
| 11 | 54 | 50.0 | 6.8 | 36.7–63.3 |
| 12 | 51 | 35.3 | 6.7 | 22.2–48.4 |
| 13 | 39 | 30.8 | 7.4 | 16.3–45.3 |
| 14 | 57 | 29.8 | 6.1 | 17.9–41.7 |
| 15 | 49 | 36.7 | 6.9 | 23.2–50.2 |
| 16 | 69 | 36.2 | 5.8 | 24.9–47.6 |
| 17 | 58 | 27.6 | 5.9 | 16.1–39.1 |
| 18 | 53 | 41.5 | 6.8 | 28.2–54.8 |
| 19 | 65 | 38.5 | 6.0 | 26.6–50.3 |
| 20 | 84 | 39.3 | 5.3 | 28.8–49.7 |
| **21** | **136** | **33.1** | **4.0** | **25.2–41.0** |
| **22** | **167** | **33.5** | **3.7** | **26.4–40.7** |
| 23 | 136 | 35.3 | 4.1 | 27.3–43.3 |

### Do 21:00 / 22:00 outperform?

**No.** 21:00 hits 33.1% (n=136) and 22:00 hits 33.5% (n=167), both *below* the 34.2% overall
rate and indistinguishable from the other hours (two-proportion z vs all other hours: 21:00 z = −0.29,
p ≈ 0.77; 22:00 z = −0.20, p ≈ 0.84). The highest-looking hours (11:00 at 50.0%, 10:00 at 45.3%)
have n = 54 and 64 — below the n ≥ 100 bar, with 95% CIs that comfortably include the overall rate —
so no hour-of-day edge is claimed for them either. Every hour's CI overlaps the overall rate.

### Split-sample (first 70% vs last 30% of 1h candles) — 21:00 / 22:00

| Hour | First 70% | Last 30% |
|---|---|---|
| 21:00 | 33.0% (n=88, SE 5.0pp) | 33.3% (n=48, SE 6.8pp) |
| 22:00 | 32.8% (n=119, SE 4.3pp) | 35.4% (n=48, SE 6.9pp) |
| All hours | 35.1% (n=1,298) | 31.9% (n=502) |

The 21:00/22:00 rates are stable across halves (33% in both) and stable vs the overall rate in both
halves. Note the per-half n for 21:00/22:00 falls below 100, so the halves are consistency checks only,
not standalone claims.

### What it means for the Gate/Binance scanner

**No change.** The 21:00 scan slot is justified by volume/move (the earlier volume study), not by a
better hit rate for breakout entries at that hour — this test finds no entry-hour edge at 21:00 or
22:00 for this signal, and no hour at all with a defensible edge. Do not add an hour filter or an
hour-based confidence boost to breakout setups. (Also worth noting for position sizing: the signal
itself only wins 34% of the time on a +1.5%/−1% touch race, so any use of it needs the payoff
asymmetry, not a high win rate.)

---

## TEST 6 — Regime split for reversal patterns

### Definitions (stated before results)

- **Regime:** **simple 200-period MA (SMA) on 1h closes**. For a 15m candle at time t, regime uses the
  last *completed* 1h candle (close time ≤ t): "above" if that 1h close > SMA200, "below" if < SMA200.
  Fully causal. Distribution over 15m candles: above 37,776 (49.1%), below 38,320 (49.8%),
  unknown 800 (first 200 1h candles, no SMA yet).
- **Patterns, exactly as in the earlier work:**
  - (a) **Shooting star** (from `/tmp/btc_patterns.py`): upper wick ≥ 2× body, lower wick ≤ body,
    body ≤ range/3, after an uptrend (close[i−1] > close[i−6]). Predicted direction: down.
  - (b) **Bearish engulfing** (same source): prior candle red, current red, current body covers prior
    body. Predicted direction: down.
  - (c) **FULL IFVG + liquidity sweep + HTF level** (copied exactly from `/tmp/btc_ifvg.py`): 4h candles
    UTC-aligned from the 15m data; HTF level = highest high / lowest low of the last 12 completed 4h
    candles (48h); "at the level" = within 0.5%; sweep = a 15m candle wicking beyond the prior-20-candle
    swing high/low and closing back inside; IFVG = an FVG whose far edge is closed through within 20
    candles; full setup = inversion + sweep within the 12 candles before it + inversion within 0.5% of
    the HTF level; events separated by ≥ 12 candles per side.
- **Outcome for all three:** price moves in the pattern's predicted direction over the next **12 15m
  candles (3h)** — close[i+12] vs close[i]. For the IFVG setup this is its 3h direction outcome from
  the earlier work.
- **Base rates for comparison:** overall (unconditional) rate per pattern, and the unconditional rate of
  "down over next 3h after an uptrend" = 51.0% (n=38,724) — i.e. a shooting star's 51% is exactly what
  you get from *any* candle after an uptrend, with no pattern at all.

### Results

| Pattern | Regime | n | Dir-3h % | SE (pp) |
|---|---|---|---|---|
| **(a) Shooting star** | overall | 2,062 | 51.0 | 1.1 |
| | above SMA200 | 1,070 | 53.1 | 1.5 |
| | below SMA200 | 970 | 48.8 | 1.6 |
| **(b) Bearish engulfing** | overall | 7,414 | 47.8 | 0.6 |
| | above SMA200 | 3,721 | 48.8 | 0.8 |
| | below SMA200 | 3,603 | 46.8 | 0.8 |
| **(c) FULL IFVG+sweep+HTF** | overall | 432 | 50.7 | 2.4 |
| | above SMA200 | 235 | 48.9 | 3.3 |
| | below SMA200 | 193 | 53.4 | 3.6 |

### Split-sample (first 70% vs last 30% of 15m candles), per regime

| Pattern / regime | First 70% | Last 30% |
|---|---|---|
| (a) Shooting star, above | 52.4% (n=762, SE 1.8pp) | 54.9% (n=308, SE 2.8pp) |
| (a) Shooting star, below | 46.8% (n=634, SE 2.0pp) | 52.4% (n=336, SE 2.7pp) |
| (b) Bearish engulfing, above | 49.4% (n=2,699, SE 1.0pp) | 47.2% (n=1,022, SE 1.6pp) |
| (b) Bearish engulfing, below | 46.5% (n=2,447, SE 1.0pp) | 47.6% (n=1,156, SE 1.5pp) |
| (c) IFVG full, above | 46.4% (n=166, SE 3.9pp) | 55.1% (n=69, SE 6.0pp) |
| (c) IFVG full, below | 50.0% (n=128, SE 4.4pp) | **60.0% (n=65, SE 6.1pp)** |

### Does any pattern flip to >60% in one regime?

**No — plainly.** The best regime cell is the IFVG setup below SMA200 at 53.4% (n=193), and the
shooting star above SMA200 at 53.1% (n=1,070). Both are ~3pp above 50% with SEs of 1.5–3.6pp,
i.e. within ~1–2 SE of a coin flip and far from 60%. The one cell that reads 60.0% — IFVG below
SMA200 in the last 30% — has **n=65, below the n ≥ 100 bar**, SE 6.1pp, and its first-70% counterpart
is 50.0% (n=128); it is noise, not a regime flip, and is not claimed. Bearish engulfing stays
*below* 50% in both regimes. Split-samples are consistent with the full-sample numbers (no regime
shows a large, stable lift in both halves).

Note the (a) result also confirms the earlier finding in a different way: the shooting star's 51.0%
overall equals the 51.0% base rate of "down over 3h after any uptrend candle" — the pattern adds
nothing over the trend condition alone, in either regime.

### What it means for the Gate/Binance scanner

**No change.** Do not add a regime filter (1h close vs SMA200) to reversal-pattern logic, and do not
promote the IFVG setup on the basis of a regime split — no pattern reaches 60% in either regime,
and the IFVG setup's headline 50.7% (n=432, matching the earlier work) is a coin flip with or without
the regime split. Reversal patterns remain unusable as standalone scanner signals in this data.

---

## Caveats

- Test 5 uses 1h candles for touch checks, so intra-candle ordering is invisible (6 ambiguous cases,
  counted as misses); a 15m touch check would resolve those but would not change any conclusion at n=1,800.
- Test 5 signals are not deduplicated in the headline numbers; the deduplicated sensitivity (32.7%, n=655)
  agrees, so overlap is not material.
- Test 6 regime uses the last completed 1h candle at each 15m timestamp; a 15m candle inside an hour
  therefore inherits the regime of the previous hour's close — the intended causal reading.
- All rates are in-sample over the full 26-month window; split-samples are reported where n allows.
