# Worker A — BTC/ETH/BNB: magnitude + direction from vol, prior returns, volume, range

**Question (John):** after certain criteria, does a coin have a big move in the next 24h AND a certain direction?
**Scope:** tests 1, 2, 3, 4, 7, 8. Proposals only — no scanner change implemented.
**Data:** Binance 1h klines, 19,224 hourly candles per coin, 16 Sep 2024 – 25 Nov 2026, 801 UTC calendar days per coin.
All hours/days in **UTC** (WIB = UTC+7 not used; day boundaries are UTC midnight).
**Method:** pure Python stdlib only (`csv`, `zipfile`, `statistics`, `math`, `json`).
Script: `worker_bigmv_a.py`; raw numbers: `worker-bigmv-a-results.json` (same directory).

## Fixed definitions (set before seeing results)

- Next-24h return (rolling) = `C[t+24]/C[t]-1` on the 1h series; each hour `t` is a sample.
- Big move = |24h return| ≥ 3%. Also reported: ≥ 2%, ≥ 5%, and ≥ 2× the coin's median |24h move|.
- Realised vol (24h) = mean |1h return| over the trailing 24 hourly returns ending at `t`.
  Top quartile = vol ≥ 75th percentile of that coin's vol distribution (BTC 0.376%/h, ETH 0.551%/h, BNB 0.441%/h).
  Median |24h move|: BTC 1.16%, ETH 1.71%, BNB 1.29%.
- Day = UTC calendar day resampled from 1h (O = first hour's open, H/L = extremes, C = last hour's close, V = summed volume).
  Daily return = day close / prior day close − 1. Daily range = (H−L)/C.
- Test 7 volume spike: daily volume / trailing-30-day median daily volume (prior 30 days, excl. today);
  top decile = ratio ≥ 90th percentile (BTC 1.83×, ETH 1.89×, BNB 2.21×).
- Test 8 NR7: today's daily range ≤ every range in the trailing 7 days including today (equality counts).
- Split-sample: chronological first 70% / last 30% (cut ≈ late Mar 2026). Every rate below shows it.
- Honesty rule applied: n < 100 per cell = "inconclusive", never a finding.

## Headline (one line per test)

| Test | Verdict |
|---|---|
| 1. Top-quartile vol → magnitude | **YES, strong and stable.** Pooled big-move 31.1% vs 20.5% base; holds in both halves and in the non-overlapping check. |
| 2. Top-quartile vol → direction | **NO.** Pooled 50.0% up vs 51.3% base — a coin flip. Split halves even flip sign (53.7% / 41.5%). Magnitude is not direction. |
| 3. Prior-day ±3%/±5% → direction | **NO stable edge.** Pooled after −3%: 46.1% up (n=241) vs 51.2% base — a weak reversal lean, both halves below 50%, but only ~5pp and ~1.6σ. After +3%: 45.9% up, split unstable (50.9% / 34.3%). ±5% cells are n<100 pooled except +5% (n=105, 40.0% up, split unstable). |
| 4. 2-/3-day runs → direction | **NO.** Continuation and reversal both ≈ base. Best cell, 3 down days → 55.1% up pooled (n=276), is only ~4pp above base. |
| 7. Volume spike → magnitude + direction | **Magnitude YES, direction NO.** Pooled big-next-day 35.9% vs 19.8% base, split-stable. Direction 49.6% up — coin flip. |
| 8. NR7 → magnitude + direction | **Magnitude NO — opposite of the textbook claim.** NR7 days are followed by FEWER big moves: pooled 14.2% vs 19.8% base, below base in both halves and on all 3 coins. Direction 52.5% up — nothing. |

## Test 1 — Vol regime → magnitude (rolling 24h windows)

P(next 24h is a big move | top-quartile trailing 24h vol). Base = same rate over all hours.

| Coin | Big ≥3% (cond / base) | Big ≥2% | Big ≥5% | ≥2× median | n (cond) |
|---|---|---|---|---|---|
| BTC | **24.2% / 14.9%** | 40.6 / 29.1 | 9.2 / 4.4 | 34.5 / 23.4 | 4,794 |
| ETH | **39.1% / 29.2%** | 56.3 / 44.5 | 18.8 / 12.8 | 33.3 / 24.4 | 4,794 |
| BNB | **29.9% / 17.2%** | 47.1 / 32.1 | 13.2 / 6.0 | 36.3 / 22.3 | 4,794 |
| **Pooled** | **31.1% / 20.5%** | 48.0 / 35.3 | 13.7 / 7.7 | 34.7 / 23.4 | 14,382 |

Split-sample (≥3% cut): BTC 24.5% / 23.5%; ETH 38.5% / 40.5%; BNB 31.1% / 27.2%; pooled 31.7% / 29.5%.
Within-half lift vs that half's base: discovery +8.7pp (31.7 vs 23.0), validation +15.0pp (29.5 vs 14.5) — the lift survives a much quieter validation window.

**Non-overlapping robustness check** (every 24th hour only, same quartile threshold):

| Coin | Big ≥3% (cond / base) | n (cond) |
|---|---|---|
| BTC | 25.9% / 15.3% | 201 |
| ETH | 35.2% / 28.8% | 210 |
| BNB | 28.2% / 16.4% | 209 |
| **Pooled** | **29.8% / 20.2%** | 620 |

Same story without overlapping windows. **This is the one clean magnitude finding in the batch.**

## Test 2 — Vol regime → direction (the "magnitude is not direction" test)

P(next 24h up | top-quartile vol). Base = P(up) over all hours.

| Coin | P(up \| top-q vol) | Base P(up) | Split 70% / 30% | n |
|---|---|---|---|---|
| BTC | 51.5% | 51.2% | 54.6% / 44.4% | 4,794 |
| ETH | 49.2% | 50.6% | 51.8% / 43.3% | 4,794 |
| BNB | 49.2% | 52.1% | 52.8% / 41.0% | 4,794 |
| **Pooled** | **50.0%** | **51.3%** | **53.7% / 41.5%** | 14,382 |

Non-overlapping check, pooled: 49.5% up vs 50.8% base (n=620); split 53.7% / 39.8%.
**Verdict: no direction edge. Expectation confirmed — high vol says "big move coming", never which way.**
Note the split flip: all three coins are slightly up-leaning after high vol in discovery and clearly down-leaning in validation (41–44% up). That is not a tradeable signal — it is evidence the direction component is regime noise. Do not build a direction rule on vol.

## Test 3 — Prior-day return → next-day direction

P(next day up | prior calendar day return beyond threshold). Day base: P(up next day) = 51.2% pooled (BTC 50.1%, ETH 50.9%, BNB 52.8%; n=800/coin).

| Condition | BTC | ETH | BNB | Pooled |
|---|---|---|---|---|
| +3% day → up | 47.5% (n=59, inconcl.) | 45.9% (n=109) | 44.6% (n=65, inconcl.) | **45.9% (n=233)**, split 50.9 / 34.3 |
| −3% day → up | 37.9% (n=58, inconcl.) | 47.8% (n=115) | 50.0% (n=68, inconcl.) | **46.1% (n=241)**, split 45.2 / 47.9 |
| +5% day → up | 42.1% (n=19, inconcl.) | 44.1% (n=59, inconcl.) | 29.6% (n=27, inconcl.) | **40.0% (n=105)**, split 43.8 / 31.2 |
| −5% day → up | 35.7% (n=14, inconcl.) | 51.1% (n=47, inconcl.) | 54.2% (n=24, inconcl.) | **49.4% (n=85, inconcl.)** |

Magnitude side-note (pooled, P(next day big ≥3%)): after −3% days 30.3% vs 19.8% base; after +3% days 25.8%; after +5% 26.7%; after −5% 35.3% (n=85, inconclusive). Big days cluster after big days — consistent with test 1, not a direction signal.

**Open question from prior work — recheck:** the earlier batch reported ETH after −3% days = 44.4% up (n=124) and BNB = 48.1%. My UTC-calendar-day definitions give ETH 47.8% (n=115) and BNB 50.0% (n=68). The n's differ, so the earlier run used a different day definition (likely WIB days or a different window) — the two are **not directly comparable** and neither overturns the other. On my definitions, pooled after −3% = 46.1% up vs 51.2% base: a weak reversal lean (~5pp, ~1.6σ, both halves below 50%) — suggestive, not proven. After +3% the pooled 45.9% looks similar but its split is unstable (discovery ≈ base, validation 34.3% on n=70), so I do not claim it.

## Test 4 — Run length → next-day direction

P(next day up | last 2 / 3 calendar days all same direction). Day base P(up) = 51.2% pooled.

| Condition | BTC | ETH | BNB | Pooled (split 70% / 30%) |
|---|---|---|---|---|
| 2 up days → up | 44.2% (n=197) | 47.7% (n=199) | 49.8% (n=227) | **47.4% (n=623)**, 49.5 / 42.2 |
| 2 down days → up | 49.0% (n=196) | 53.8% (n=186) | 51.1% (n=184) | **51.2% (n=566)**, 51.0 / 51.8 |
| 3 up days → up | 47.1% (n=87, inconcl.) | 52.6% (n=95, inconcl.) | 48.7% (n=113) | **49.5% (n=295)**, 51.0 / 46.1 |
| 3 down days → up | 56.0% (n=100) | 54.7% (n=86, inconcl.) | 54.4% (n=90, inconcl.) | **55.1% (n=276)**, 53.9 / 57.8 |

**Verdict: no edge.** After 2 up days the pooled 47.4% hints at reversal but the validation half (42.2%) does all the work and discovery is ≈ base. After 2 down days it is exactly base (51.2%). After 3 down days, 55.1% up is the most consistent cell (both halves above base) but only ~4pp above base with SE ≈ 3pp — a weak lean at best, not a rule. No continuation signal anywhere: up-runs never continue above base.

## Test 7 — Volume spike → magnitude + direction

Top-decile daily volume day (ratio to trailing 30-day median). Day base: P(next day big ≥3%) = 19.8% pooled; P(up) = 51.2%.

| Coin | P(next day big ≥3%) cond / base | P(next day up) cond / base | Split big (70% / 30%) | n |
|---|---|---|---|---|
| BTC | 30.8% / 14.6% | 47.4% / 50.1% | 25.9 / 41.7 | 78 (inconcl. per-coin) |
| ETH | 48.7% / 28.0% | 55.1% / 50.9% | 53.7 / 37.5 | 78 (inconcl. per-coin) |
| BNB | 28.2% / 16.6% | 46.2% / 52.8% | 25.9 / 33.3 | 78 (inconcl. per-coin) |
| **Pooled** | **35.9% / 19.8%** | **49.6% / 51.2%** | **34.4 / 39.4** | **234** |

**Verdict: magnitude YES (second clean finding), direction NO.** A top-decile volume day nearly doubles the chance of a ≥3% next day, and the lift is split-stable pooled. Direction is a coin flip (49.6% vs 51.2% base).

## Test 8 — Narrow-range day (NR7) → magnitude + direction

Today's daily range narrowest in the trailing 7 days. Day base: P(next day big ≥3%) = 19.8% pooled; P(up) = 51.2%.

| Coin | P(next day big ≥3%) cond / base | P(next day up) cond / base | Split big (70% / 30%) | n |
|---|---|---|---|---|
| BTC | 11.2% / 14.6% | 47.2% / 50.1% | 13.8 / 5.3 | 125 |
| ETH | 18.4% / 28.0% | 59.2% / 50.9% | 21.8 / 10.5 | 125 |
| BNB | 13.0% / 16.6% | 51.2% / 52.8% | 15.1 / 8.1 | 123 |
| **Pooled** | **14.2% / 19.8%** | **52.5% / 51.2%** | **16.9 / 8.0** | **373** |

**Verdict: the textbook NR7 expansion claim FAILS on this window — NR7 days are followed by fewer big moves, not more** (below base on all three coins and in both halves). Direction is nothing (52.5% vs 51.2% base). What NR7 actually predicts here is a quiet next day. (ETH's 59.2% up is n=125 with a 54.0/71.1 split — unstable, not claimed.)

## Caveats a reader must not skip

1. **Base rates drifted hard across the split.** Pooled rolling big-move base: 23.0% (discovery) → 14.5% (validation); day base 22.4% → 13.6%. The Apr–Nov 2026 window was much quieter. Absolute rates are not comparable across halves — only conditional-vs-base *within* each half. Tests 1 and 7 pass that check; the direction cells mostly do not.
2. **Rolling windows overlap.** Test 1/2 rolling n=19,176 per coin counts overlapping 24h windows; effective independent n is far smaller. The non-overlapping (every-24th-hour) check reproduces test 1, which is why it is claimed.
3. **Multiple comparisons.** ~40 cells were examined; a couple of 2–3σ-looking cells (e.g. pooled +3% validation 34.3% up, n=70) are expected by chance alone. Nothing direction-side survives both halves, so nothing direction-side is claimed.
4. **Prior −3%-day numbers differ from mine** (ETH 44.4%/n=124 vs my 47.8%/n=115; BNB 48.1% vs my 50.0%/n=68) — different day definitions; see test 3. Do not quote them as one series.
5. **Direction after high vol / big days leans down in the validation window only** (test 2 pooled 41.5% up; test 3 +3% validation 34.3% up). Flagged as an open question for a follow-up worker, not a finding: it contradicts discovery and could be a 2026-regime artefact.

## Proposals only (no scanner change made)

1. **Magnitude sizing is the usable output.** Top-quartile trailing vol (≈ +10pp big-move lift, pooled 31% vs 20%) and top-decile volume days (≈ +16pp, 36% vs 20%) both predict *that* a big 24h move is coming. If the scanner ever sizes positions or widens stops by expected move, these are the two inputs with evidence. Neither says which way.
2. **Do not add any direction rule from prior returns, run length, vol, volume, or NR7.** Every direction cell is ≈50%, split-unstable, or both. The scanner's ML + monthly-bias direction remains unproven by this batch — same as before, not worse.
3. **NR7 should not be used as an expansion/breakout trigger** on these coins in this window; if anything it marks quiet. Drop it from any breakout logic unless a follow-up finds the opposite on another window.
4. **Follow-up worth one worker:** the validation-window-only down-lean after high-vol / +3% days (test 2: 41.5% up; test 3 +3%: 34.3% up, Apr–Nov 2026). Test it on a fresh window or on 15m data before anyone believes it.

## Files

- `~/workspace/gate-scanner/research/worker_bigmv_a.py` — stdlib-only script (loader + all 8 tests + pooled)
- `~/workspace/gate-scanner/research/worker-bigmv-a-results.json` — full numbers (rates, n, splits)
- `~/workspace/gate-scanner/research/worker-bigmv-a.md` — this write-up
