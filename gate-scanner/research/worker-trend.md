# Worker results — Tests 3 & 8: trend / momentum on Binance BTCUSDT

**Data:** 1h candles, 19,224 candles, 16 Sep 2024 00:00 UTC – 25 Nov 2026 23:00 UTC
(Binance BTCUSDT spot, `/tmp/btc_klines/*.zip`). Timestamps normalized per the
brief (values ≥ 1e14 treated as µs, divided by 1e6, else ms → s). All hour-of-day
references WIB (UTC+7). Script: `worker_trend_tests.py` in this directory.
Split-sample: first 70% (16 Sep 2024 – 30 Mar 2026, n≈13,456 candles) vs last 30%
(30 Mar 2026 – 25 Nov 2026).

**Honesty note:** per the brief, a claimed rate needs n ≥ 100. Cells below that are
reported as inconclusive, not as findings.

---

## TEST 3 — Momentum continuation (1h candles)

### Definitions (stated before results)

- **Trigger candle move** = (close − open) / open of that 1h candle, in %.
- **Next-1h return** = (C[i+1] − C[i]) / C[i] — close-to-close, *not* the next
  candle's body move. **Next-3h return** = (C[i+3] − C[i]) / C[i], same basis.
- **Hit** = next window moves in the *same direction* as the trigger candle
  (up after an up candle, down after a down candle).
- **Mean return** is signed *in the trigger direction* (positive = continuation
  paid on average).
- **3-consecutive test:** three 1h candles in a row with the same body direction
  (all closes > opens, or all closes < opens). Direction is by candle body, not
  by close-to-close. Caveat: triggers overlap — a run of 5 up candles produces
  3 triggers — so n overstates the number of *independent* events.
- Base rates (unconditional, all windows): next-1h up **50.2%** / down 49.8%
  (n=19,223), mean +0.001%; next-3h up **50.5%** / down 49.5% (n=19,221),
  mean +0.004%. Median |1h move| is 0.202%.

### 3a — After a single 1h candle with |move| ≥ threshold

| trigger | n | next-1h hit | next-1h mean | next-3h hit | next-3h mean |
|---|---|---|---|---|---|
| ≥1% UP | 426 | 48.8% | +0.025% | 48.6% | −0.027% |
| ≥1% DOWN | 452 | 43.6% | −0.056% | 44.0% | −0.110% |
| ≥2% UP | 67 | 47.8% | +0.149% | 49.3% | +0.188% |
| ≥2% DOWN | 70 | 37.1% | −0.179% | 45.7% | −0.053% |
| ≥3% UP | 13 | 23.1% | −0.158% | 38.5% | −0.222% |
| ≥3% DOWN | 16 | 18.8% | −0.512% | 37.5% | −0.104% |

Split-sample (hit rate / mean, first 70% vs last 30%):

| trigger | next-1h 70% | next-1h 30% | next-3h 70% | next-3h 30% |
|---|---|---|---|---|
| ≥1% UP | 50.2% (n=325) / +0.026% | 44.6% (n=101) / +0.022% | 48.6% / −0.016% | 48.5% / −0.064% |
| ≥1% DOWN | 42.8% (n=362) / −0.060% | 46.7% (n=90) / −0.041% | 43.6% / −0.089% | 45.6% / −0.194% |
| ≥2% UP | 44.9% (n=49) / +0.186% | 55.6% (n=18) / +0.047% | 49.0% / +0.322% | 50.0% / −0.177% |
| ≥2% DOWN | 36.8% (n=57) / −0.152% | 38.5% (n=13) / −0.298% | 49.1% / +0.043% | 30.8% (n=13) / −0.475% |
| ≥3% UP | 37.5% (n=8) / +0.186% | 0.0% (n=5) / −0.709% | 62.5% (n=8) / +0.461% | 0.0% (n=5) / −1.315% |
| ≥3% DOWN | 15.4% (n=13) / −0.525% | 33.3% (n=3) / −0.457% | 38.5% (n=13) / +0.050% | 33.3% (n=3) / −0.771% |

**Reading:**
- The only cells with n ≥ 100 are the ≥1% ones (n=426 up, 452 down). Both show
  **no continuation — if anything mild reversal**: next-1h hit 48.8% (up) and
  43.6% (down) vs ~50% base; next-3h 48.6% / 44.0% vs ~50% base. Mean returns
  in the trigger direction are ~zero or negative at 3h (−0.027% up, −0.110%
  down). The down side is consistently weaker than the up side in both halves.
- The ≥2% and ≥3% cells are **inconclusive (n = 13–70, below the n ≥ 100 bar)**.
  Their low hit rates (e.g. 37.1% next-1h after a ≥2% down candle, 18.8% after
  a ≥3% down candle) point the same way — reversal, not continuation — but
  must not be quoted as rates; the split-sample halves flip sign and are
  n=3–18. Big 1h moves are rare: only 4.6% of candles move ≥1%, 0.7% ≥2%,
  0.2% ≥3%.

### 3b — After 3 consecutive same-direction 1h candles

| trigger | n | median 3-candle cum. move | next-1h hit | next-1h mean | next-3h hit | next-3h mean |
|---|---|---|---|---|---|---|
| 3× UP | 2,162 | +0.70% | 45.1% | −0.019% | 44.4% | −0.024% |
| 3× DOWN | 2,085 | −0.73% | 44.9% | −0.023% | 45.6% | −0.029% |

Split-sample: 3× UP next-1h 46.2% (n=1,542) → 42.4% (n=620); next-3h
46.2% → 40.0%. 3× DOWN next-1h 45.0% (n=1,446) → 44.9% (n=639); next-3h
46.0% → 44.8%. Direction and magnitude are consistent across both halves.

**Reading:** with n > 2,000 per side, this is the best-powered cell in the test
and it says **3-in-a-row does not continue — it mildly reverses**. Same-direction
hit rates of ~45% sit ~5 points *below* the ~50% base rate at both horizons,
and the mean return in the trigger direction is slightly negative
(−0.02% to −0.03%). The effect is small in money terms (a few bps per event)
but it is the opposite sign to a momentum-chasing rule. Note the triggers are
small moves (median cumulative +0.70% / −0.73% over 3h) — this is "three green
hours in a row", not a strong trend.

### Test 3 headline

**No momentum continuation at the 1h scale on BTC spot; if anything, mild
mean reversion.** The adequately powered cells (≥1% single candle, 3× runs)
all land at 44–49% same-direction vs a ~50% base, with ~zero or negative mean
continuation returns, consistent across the 70/30 split. The ≥2%/≥3% cells
lean the same way but are too small (n=13–70) to claim.

**Scanner implication — no change, and a warning:** do *not* add a
"chase the last 1–3 strong hours" momentum input to the scanner; the evidence
says that direction is, if anything, a fade. If anything, a 3-green-hours
signal would argue for *delaying* a long entry, but at ~45% vs 50% the edge
is too thin to build a rule on — leave the ML as is.

---

## TEST 8 — Daily trend persistence

### Definitions (stated before results)

- **Daily candles built from the 1h data, WIB calendar days** (a WIB day =
  07:00 WIB–07:00 WIB = 00:00–24:00 UTC shifted; in practice grouped by the
  WIB date of each 1h candle). Daily return = (day close − day open) / day open.
- 802 WIB days, 16 Sep 2024 – 26 Nov 2026. Edge caveat: the first day
  (16 Sep 2024) starts at 07:00 WIB and the last day (26 Nov 2026) ends at
  06:00 WIB, so 2 of 802 days are partial — negligible.
- **Robustness check:** the same analysis was re-run on UTC calendar days
  (801 days); results agree (see below), so the conclusion does not depend on
  the day boundary.
- Base rates: daily mean +0.027%, median +0.054%, sd 2.195%, 51.1% up days
  (n=802). Unconditional next-day % up 51.2% (n=801).

### Autocorrelation of daily returns

| lag | autocorr (WIB days) | n pairs | autocorr (UTC days) |
|---|---|---|---|
| 1 | +0.023 | 801 | −0.024 |
| 2 | −0.006 | 800 | +0.008 |
| 3 | +0.006 | 799 | −0.021 |
| 4 | −0.017 | 798 | +0.016 |
| 5 | +0.055 | 797 | +0.016 |

Split-sample lag-1 autocorr (WIB): first 70% **+0.012** (n=561), last 30%
**+0.054** (n=241).

**Reading:** daily-return autocorrelation is **essentially zero at every lag
1–5** (all |r| ≤ 0.055, and the sign flips between WIB and UTC day definitions
at lag 1). There is no detectable daily trend persistence in the return series
itself.

### After a ±3% day — next-day return

| trigger | n | next-day mean | next-day median | % up next day |
|---|---|---|---|---|
| after +3% day (WIB) | 69 | +0.268% | −0.114% | 47.8% |
| after −3% day (WIB) | 62 | −0.577% | −0.490% | 43.5% |
| after +3% day (UTC) | 59 | −0.084% | −0.229% | 47.5% |
| after −3% day (UTC) | 58 | −0.435% | −0.400% | 37.9% |

Split-sample (WIB): after +3% — first 70% n=53, mean +0.464%, median +0.235%,
%up 50.9%; last 30% n=16, mean −0.379%, median −0.813%, %up 37.5%.
After −3% — first 70% n=43, mean −0.323%, median −0.265%, %up 46.5%;
last 30% n=19, mean −1.151%, median −0.898%, %up 36.8%.
±3% days are uncommon: 8.7% of days ≥ +3% (n=70), 7.7% ≤ −3% (n=62).

**Reading:** both cells are **below the n ≥ 100 bar (n=62–69), so inconclusive
as claimed rates** — but the pattern is consistent across both day definitions
and both split halves, which is worth noting rather than claiming:
- After a **−3% day**, the next day is down more often than base (43.5% up vs
  51.2% base; 37.9% on UTC days) with a negative mean (−0.58% WIB / −0.44%
  UTC) and negative median. Downside continuation is the one place in this
  test where a persistence signal shows up, in every cut.
- After a **+3% day**, the next day is *not* up more often than base
  (47.8% up vs 51.2% base); the positive mean (+0.27% WIB) is driven by a few
  large up days while the median is negative (−0.11%), and the UTC-day mean is
  negative (−0.08%). No upside persistence.
- The split halves agree in direction for the −3% cell but the last-30% halves
  are n=16–19 — do not quote them alone.

### Test 8 headline

**No daily trend persistence in general (autocorr ≈ 0 at lags 1–5), with one
unproven hint: after a −3% day the next day leans down (43.5% up vs 51.2%
base, mean −0.58%), but n=62 is below the claim bar, so this is a lead to
test on more data, not a finding.** Upside persistence after +3% days is
absent.

**Scanner implication — no change to the ML's 24h-direction premise, but no
support for it either.** The ML's ~55–60% direction accuracy cannot be
explained by raw daily autocorrelation — there is effectively none (lag-1
r ≈ +0.02). If the ML really hits 55–60%, the edge must come from its
features (levels, funding, structure, cross-exchange inputs), not from
"yesterday went up, so today goes up". That is consistent with the scanner's
design, but it means: (a) do not add a naive "prior-day return" momentum
feature expecting it to help — it is ~zero on its own; (b) the one candidate
worth a follow-up test is a *downside-only* feature (after a −3% day, next-day
down lean) — but only if a larger sample or a pooled cross-asset check clears
n ≥ 100 with the same sign; as it stands, do not add it.
