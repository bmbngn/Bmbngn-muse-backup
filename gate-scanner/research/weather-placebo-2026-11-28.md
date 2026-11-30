# Weather placebo test — does NY / London weather predict crypto prices?

**Date:** 2026-11-28
**Question (John's, just for fun):** does the weather in New York and London predict crypto prices?
**Verdict: NO. Null result, exactly as expected — and a null here is the honest, correct outcome.** The weather does not predict next-day crypto returns, by any test we ran. A "signal" in this setup would have been overfitting until proven otherwise; none appeared.

## Data

**Weather — New York (40.71, −74.01) and London (51.50, −0.12), daily, 2024-01-01 to 2026-11-28 (1,063 days).**
- London: Open-Meteo Archive API, 10 variables (temp max/min/mean, precipitation, rain, snowfall, max wind, humidity, cloud cover, sunshine duration). 0 missing values.
- New York: Open-Meteo hit its **daily API request limit** on the shared IP (London got through, NY didn't — retried, same error). Fell back to **NOAA GHCN-Daily, Central Park station USW00094728** (free, no key), 6 variables (temp max/min/mean, precipitation, snowfall, mean wind → km/h). 6 days missing temp/precip/snow, 11 days missing wind — those rows were dropped for the ML part (497 of 74,433 panel rows).
- NY GHCN days are **local-time** days; London is UTC. A NY local day ends 05:00 UTC the next day, so the first 5 hours of the return day overlap the NY weather window. The lag-2 check (below) removes even that overlap — same null.

**Crypto — the 100-coin ML universe** (24 original + 76 in `download-76/final-76.json`), daily closes built from the 15m Binance klines in `research/data/*_klines15` (last 15m bar of each UTC day). Timestamp units change mid-history (ms Sep–Dec 2024, µs from Jan 2025) — normalised by ÷1000 when ≥ 1e14. Spot-checked: BTC close 2024-09-01 = $57,301.86 (correct).
- Coverage: 818 days (2024-09-01 to 2026-11-27 — the klines start Sep 2024, so "since 2024" effectively means Sep 2024 onward for the panel). All 100 coins have data; newest listings are shortest (HYPE 65 days from 2026-09-24, AERO 134, NIGHT 262).
- Panel: weather day *d* → return day *d+1* (1-day lag, no lookahead). **74,433 rows, 817 days**, return dates 2024-09-02 to 2026-11-27. Up-days 47.4%.

## Method (frozen before looking at results)

- Two layers: (a) Pearson + Spearman correlation per weather variable vs next-day return, **pooled row-level AND day-level** (mean return across coins that day — the honest unit, because weather is a day-level variable); (b) logistic regression + XGBoost predicting up/down, **time split only** — train 2024–2025, test held-out 2026. Never shuffled CV (that is how fake edges are born). Scaler fit on train only. Seeds fixed.
- Bar for "signal": pooled AUC > 0.53 (the harness bar) AND a correlation surviving Bonferroni (0.05/16 = 0.0031).
- Robustness: lag-2 correlations (weather *d−1* → return *d+1*, zero overlap with the NY local-time window) and day-level AUC (mean predicted probability per day vs that day's mean-return direction).

## Results

### Correlations — day level (n = 817 days; the honest numbers)

| Variable | day r | day p | Spearman r | p | Lag-2 r | Lag-2 p |
|---|---|---|---|---|---|---|
| NY min temp | +0.071 | 0.043 | +0.071 | 0.044 | +0.072 | 0.039 |
| NY mean temp | +0.069 | 0.049 | +0.069 | 0.050 | +0.064 | 0.067 |
| NY max temp | +0.066 | 0.060 | +0.065 | 0.065 | +0.056 | 0.112 |
| London humidity | −0.059 | 0.093 | −0.061 | 0.080 | −0.065 | 0.062 |
| London sunshine | +0.046 | 0.189 | +0.045 | 0.199 | +0.036 | 0.311 |
| London rain | −0.021 | 0.542 | −0.018 | 0.617 | −0.067 | 0.054 |
| everything else | |r| ≤ 0.043 | p ≥ 0.22 | | | |

**Nothing survives Bonferroni (0.0031).** The two p < 0.05 values (NY min/mean temp) are what chance produces: with 16 tests you expect ~0.8 false positives at p < 0.05, and we see 2 — and neither holds up as an effect (|r| ≈ 0.07 explains 0.5% of variance). Lag-2 says the same thing.

**The row-count fallacy, demonstrated live:** the pooled row-level p-values look spectacular — NY min temp p = 5.5e-40, London humidity p = 7.4e-28 — because 74,433 rows share only 817 days. Rows are not independent; days are. The day-level p-values (0.04, 0.09) are the honest ones. This is exactly why the harness says to count effective sample size in days, not rows.

### ML — train 2024–2025 (41,868 rows, 486 days), test held-out 2026 (32,068 rows, 326 days)

| Model | Train AUC | Test pooled AUC | 95% CI (day-bootstrap) | Test acc | Majority baseline | Day-level AUC |
|---|---|---|---|---|---|---|
| Logistic regression | 0.5830 (in-sample) | **0.4939** | [0.4555, 0.5352] | 0.5080 | 0.5380 | 0.5107 |
| XGBoost | 0.8612 (in-sample) | **0.4940** | [0.4579, 0.5307] | 0.4912 | 0.5380 | 0.4947 |

- Both AUCs sit on 0.50 and **below the 0.53 harness bar**; both CIs include 0.50. Both models are **worse than the majority baseline** (predicting "down" every day scores 53.8%).
- XGBoost's train AUC 0.8612 → test 0.4940 is a textbook overfit gap: the model memorised training weather patterns that do not generalise. Its top "features" (NY snow, NY max temp, London humidity) are the same variables whose day-level correlations are null.

## Verdict

**Weather in New York and London does not predict next-day crypto returns.** No correlation survives multiple-testing correction, no model beats chance on held-out 2026, and the one apparently strong signal (pooled p = 1e-40) is a sample-size illusion from counting rows instead of days. The pipeline itself works — it caught the overfit gap and the row-count fallacy cleanly — which is a useful validation of the harness methodology, not of weather.

No follow-ups. This was a fun test; the answer is no, and it stays no.

## Files

- `research/weather-data/weather_placebo.py` — the full pipeline (re-runnable)
- `research/weather-data/london.csv` — London, Open-Meteo archive (raw)
- `research/weather-data/new-york-ghcn.dly` — NY, NOAA GHCN-Daily raw (Central Park)
- `research/weather-data/new-york.csv` — NY, parsed from the GHCN file
- `research/weather-data/daily_closes.csv` — 818 days × 100 coins
- `research/weather-data/panel.csv` — 74,433 rows, weather(d) → return(d+1)
- `research/weather-data/correlations.csv`, `coverage.csv`, `results.json`

---

## Same-day addendum (2026-11-28)

**Question:** the lagged test above asks whether weather *predicts* crypto. The anecdote (Steve Nison's rain story, Saunders 1993, Hirshleifer & Shumway 2003) is a different claim: weather *on the day* moves traders' mood, so same-day returns are worse when it rains. This addendum tests that version directly: weather day *d* vs crypto return day *d*.

**Method:** same 100 coins, same daily closes. Target is the same-day mean return across coins (day-level, n = 817 days, 2024-09-02..2026-11-27; mean daily return +0.0058%, up-days 51.8%). Same 16 variables, Pearson + Spearman, Bonferroni 0.05/16 = 0.0031. Plus the Saunders-style comparisons: cloudiest vs sunniest decile days, and rainy vs dry days. Script: `research/weather-data/weather_sameday.py`.

**Morning-only test — not done.** The true mood test is morning cloud cover (06:00–12:00 local), which is knowable before the close. It needs the Open-Meteo hourly archive, but the shared IP hit the daily request limit (HTTP 429 for both London and New York, 2026-11-28) — the same limit that forced the NY daily fallback in the main test. It was tried once and not retried. So this addendum is the full-day same-day test only.

### Same-day correlations (day-level, n = 817)

| Variable | Pearson r | p | Spearman r | p |
|---|---|---|---|---|
| London cloud cover | +0.0119 | 0.734 | +0.0194 | 0.579 |
| London sunshine duration | +0.0162 | 0.643 | −0.0006 | 0.986 |
| London rain | −0.0281 | 0.422 | −0.0253 | 0.470 |
| NY max temp | +0.0709 | 0.043 | +0.0621 | 0.077 |
| NY mean temp | +0.0695 | 0.048 | +0.0581 | 0.098 |
| NY min temp | +0.0665 | 0.058 | +0.0552 | 0.116 |

(Full 16-variable table in `research/weather-data/sameday_correlations.csv`.)

**0/16 survive Bonferroni.** The best is NY max temp again — the same variable as in the lagged test, the same size (r ≈ +0.07), the same failure (p = 0.043 vs the 0.0031 bar; Spearman weaker at 0.077). It is the same non-signal seen from the other side of the lag.

**The Hirshleifer & Shumway variables are dead zero.** London cloud cover r = +0.0119, p = 0.73 — and the sign is *wrong* versus Saunders (more cloud, slightly *higher* returns). Sunshine r = +0.0162, p = 0.64, Spearman −0.0006, p = 0.99. In stocks, sunshine was the strongest weather variable in the literature; in crypto it is nothing.

**Deciles (Saunders-style):** cloudiest decile of London days averaged −0.19% vs sunniest decile −0.35% — a +0.16pp difference in the *wrong* direction (cloudy days did better), Welch p = 0.80. Sunshine top decile −0.05% vs bottom decile −0.44%, +0.39pp in the expected direction, p = 0.50. Neither is close to significant.

**Rain vs dry (the anecdote, tested directly):** London wet days −0.07% vs dry days +0.10% (diff −0.17pp, p = 0.52) — the anecdote's direction, not significant. New York precip: wet days +0.23% vs dry −0.11% (diff +0.35pp, p = 0.22) — the *opposite* direction. The two cities disagree with each other, which is what noise looks like.

**The row-count fallacy, again:** pooled row-level p-values are spectacular once more (NY max temp p = 1.77e-39) while the honest day-level p is 0.043. Same illusion, same cause: 74,433 rows share 817 days.

### Caveats

- **Timezone:** London is GMT/BST, near-aligned with UTC crypto days. New York GHCN days are local-time days — a NY local day covers 05:00 UTC on day *d* to 05:00 UTC on *d*+1, so ~19h of it falls inside UTC return day *d* and 5h inside *d*+1. Same-day alignment is exact for London and approximate (79% overlap) for NY. This fuzziness cuts against NY, not for it — and London, the clean city, is the nullest.
- **Tradability:** a same-day correlation on daily data is **not** a trading signal — the full day's weather is not knowable before the close. Only a morning-only effect could in principle be traded intraday, and daily closes cannot test intraday timing. The morning test was retried batched and is now done — see the morning-only addendum below; it is null too.
- **Why the mechanism doesn't transfer:** Saunders' story needs traders physically in one place, looking out one window, in a bad mood together. Crypto trades 24/7, globally, with no floor. The mood story has no window to look out of.

### Verdict — same-day

**Null too.** Same-day weather does not move crypto returns either: no correlation survives Bonferroni, the exact Hirshleifer & Shumway variables (cloud cover, sunshine) are zero with the cloud sign backwards, the decile and rain-vs-dry comparisons are insignificant and disagree across cities. Lagged: null. Same-day: null. The Nison rain anecdote is a real story about a physical trading floor — and crypto doesn't have one.

## Morning-only addendum (2026-11-28, batched retry)

The same-day addendum left one gap: the true mood test is **morning** cloud cover (06:00–12:00 local), which is knowable before the close — Hirshleifer & Shumway used morning sunshine. The first attempt failed because two separate hourly-archive calls were made and the shared IP hit Open-Meteo's daily limit (HTTP 429). The retry made **one batched call for both cities** (`latitude=40.71,51.50 & longitude=-74.01,-0.12`, `hourly=cloud_cover`, `timezone=auto`) and returned **HTTP 200 on the first try** — 1,063 days per city, 25,512 hours each, zero missing values.

### Method

Morning mean cloud cover 06:00–12:00 local (hours 06–11), per day per city; `timezone=auto` returns each location in its own local time, DST handled by the API. Target is the same as the same-day addendum: same-day mean return across the 100 coins, day-level (n = 817 days, 2024-09-02..2026-11-27). Bonferroni bar: 2 new tests on top of the 16 already run, so **0.05/18 = 0.0028**.

Alignment is cleaner here than in the daily same-day test: morning local maps entirely inside the same UTC return day for both cities (NY 06:00–12:00 EST = 11:00–17:00 UTC, EDT = 10:00–16:00 UTC; London 06:00–12:00 GMT/BST = 05:00–12:00 UTC).

### Results — morning cloud cover vs same-day return

| City | Pearson r | Pearson p | Spearman r | Spearman p |
|---|---|---|---|---|
| New York morning cloud | −0.0001 | 0.9974 | +0.0100 | 0.7752 |
| London morning cloud | +0.0264 | 0.4504 | +0.0350 | 0.3170 |

**0/2 survive Bonferroni (0.0028).** New York's morning correlation is literally zero (r = −0.0001, p = 0.997). London's is small, null, and the wrong sign versus Saunders — cloudier mornings, slightly *higher* returns. The pooled row-level number again looks deceptively "significant" (London pooled r = +0.0154, p = 2.74e-05) against a day-level p of 0.45 — the same row-count fallacy, milder this time.

### Deciles — cloudiest mornings vs clearest mornings (Saunders-style)

| City | Clearest mornings | Cloudiest mornings | Diff (cloudiest − clearest) | Welch p |
|---|---|---|---|---|
| London | −0.43% (n=83) | +0.11% (n=158) | +0.54pp | 0.257 |
| New York | +0.04% (n=85) | +0.20% (n=138) | +0.16pp | 0.774 |

Both diffs point the *wrong* way versus the mood story (cloudy mornings did better, not worse) and neither is significant. Note the groups are larger than a clean 10% because cloud cover ties at 0% and 100% — many mornings are fully clear or fully overcast, so the quantile cutoffs pull in every tied day. The clearest London mornings averaging −0.43% — the worst group in the table — is the opposite of what Saunders found in stocks.

### Tradability

Morning weather *is* knowable before the close, so this is the closest the daily data gets to a tradable test — but it still isn't a clean one: the return measured is the **full day's** return, including the morning move before any noon entry could act. Testing an actual noon-entry trade would need intraday prices. What this test does settle is the mood claim itself: morning cloud cover does not line up with the day's crypto returns at all.

### Verdict — morning-only

**Null three times over.** Lagged: null. Same-day: null. Morning-only — the true mood test, batched into one call so it dodged the rate limit — null, with New York at exactly zero. The Nison rain story is real, and the Saunders/Hirshleifer & Shumway effect is real in stocks. In crypto it is nothing, on any lag, on any day-part.

Files: `research/weather-data/morning_cloud_hourly.json` (raw batched hourly response), `research/weather-data/morning_cloud.csv` (daily 06:00–12:00 means), `research/weather-data/weather_morning.py` (pipeline), `research/weather-data/morning_results.json`.
