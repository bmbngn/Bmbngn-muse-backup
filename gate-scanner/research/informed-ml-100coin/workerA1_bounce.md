# Worker A1 — Does the crash bounce generalise, and can the concurrency problem be solved?

Date: 2026-11-28. Informed ML re-run, 100-coin dataset.

## What I was asked

Two questions from the blank-slate findings (Part A Q5, Part B S1):

1. Does the downside/crash bounce generalise across timeframes, drop sizes and speeds?
2. Can the concurrency problem be solved — the 5-concurrent cap destroyed the S1 edge
   because it fills on a crash's first leg and blocks the later legs near the bottom?

## Method

- **Informed.** I read `blank-slate-ml-100coin-2026-11-28.md` (Q5) and
  `blank-slate-3-strategies-2026-11-28.md` (S1) first, as instructed.
- **Data.** Binance klines in `~/workspace/gate-scanner/research/data/`, 100 coins,
  Sep 2024 – 25 Nov 2026. Native 15m / 1h / 4h; 12h / 1d / 3d resampled from 1h
  (aligned to UTC midnight; 3d = 72h groups). Timestamps normalised (÷1000 when
  ≥10¹⁴, µs→ms), sorted, deduped on open_time (HOT 4h duplicate removed).
  Directories are `_klines15`, not `_klines15m`.
- **Coverage.** Most coins start 1 Sep 2024. Latest listing starts: HYPE 24 Sep 2026,
  AERO 17 Jul 2026, NIGHT 11 Mar 2026, KITE 3 Nov 2025, ASTER 6 Oct 2025,
  MORPHO 3 Oct 2025. Listing starts are recorded per coin in the JSON, not treated
  as gaps. Bar counts (BTC): 15m 78,432; 1h 19,608; 4h 4,902; 12h 1,634; 1d 817; 3d 273.
- **Definitions.** Drop over k bars: close[t]/close[t−k]−1 ≤ −thr, thr ∈ {2,3,5,10,15,20}%,
  k ∈ {1,4,24}. Bounce: P(up next 1 bar), P(up next 4 bars), mean next-4-bar return,
  P(close[t+4] recovers ≥50% of the drop). Base rate = same stats over ALL bars of
  that timeframe, pooled. **n≥100 to report a rate** (cells below that show n only).
  Chronological splits only, never shuffled CV. No lookahead: the signal is known
  only at the close of the drop bar.
- **Speed split.** Crash-led vs slide, for k=4/24 at thr 5%/10%: crash-led if the
  worst single bar in the window accounts for ≥50% of the total drop, else slide.
- **Trade tests.** 4h single-bar drop ≥10%, $10 from 1 Sep 2024, 0.15% round-trip fees
  (0.075% per leg), fill at close, **zero slippage** (stated assumption), warmup 2 bars,
  kill-switch: liquidate everything and stop if equity < $8.00 at a bar close
  (never fired in any variant). Stop variant: stop price = low of the signal
  (crash) bar × 0.98; if any later hold bar's low breaches it, exit at the stop price.
- **Reproduction checks (both exact).** The pooled grid reproduces worker 3's
  strongest cell exactly — 4h ≥10% w1: n=664, P(up next 4) 64.9%, mean +4.96%,
  net +4.81% after fees. The reference S1 backtest reproduces worker B1 exactly —
  $10.2507, 358 trades, 259 cap-skipped, 47 holding-skipped, max DD −6.76%.
  The engine is therefore the same engine that produced the claims being tested.

## 1. Generalisation grid — the bounce is real, narrow, and timeframe-bound

**Headline: the bounce generalises across 15m → 12h for violent single-bar drops,
gets monotonically stronger with drop size, and dies completely at 1d/3d.**
Small drops (2–5%) and slow 24-bar slides barely bounce anywhere (+0–5pp over base,
mean +0.02–0.2%). On 1d, 24-bar drops *continue down* (P(up next 4) 42–43% vs base
44.8%, mean −0.5 to −0.8%). On 3d, *every* drop cell is at or below base — the bounce
does not exist at 3d, in either direction of the next 4 bars (12 days).

### Strongest generalising cells (n≥100, ranked by mean next-4-bar return)

| Cell | n | P(up next 1) | P(up next 4) | Base P(up4) | Excess | Mean next-4 | P(rec ≥50%) |
|---|---|---|---|---|---|---|---|
| 15m drop ≥15% w1 | 115 | 84.4% | **86.1%** | 47.1% | +39.0pp | **+23.69%** | 67.8% |
| 15m drop ≥20% w4 | 310 | 69.7% | 79.4% | 47.1% | +32.2pp | +11.10% | 25.2% |
| 12h drop ≥20% w1 | 110 | 78.2% | 79.1% | 46.8% | +32.3pp | +9.84% | 36.4% |
| 4h drop ≥15% w1 | 209 | 67.9% | **80.9%** | 47.6% | +33.3pp | **+9.19%** | 36.8% |
| 1d drop ≥20% w1 | 157 | 56.1% | 77.1% | 44.8% | +32.3pp | +8.81% | 35.7% |
| 15m drop ≥10% w1 | 294 | 54.4% | 54.1% | 47.1% | +7.0pp | +7.57% | 34.7% |
| 12h drop ≥15% w1 | 260 | 68.1% | 64.6% | 46.8% | +17.8pp | +6.15% | 32.3% |
| 4h drop ≥10% w1 | 664 | 61.6% | 64.9% | 47.6% | +17.3pp | +4.96% | 35.2% |
| 1h drop ≥15% w4 | 859 | 57.2% | 70.0% | 47.8% | +22.2pp | +3.47% | 18.0% |
| 12h drop ≥10% w1 | 1,299 | 59.1% | 60.1% | 46.8% | +13.3pp | +3.29% | 33.8% |
| 1h drop ≥10% w1 | 405 | 48.4% | 62.7% | 47.8% | +14.9pp | +1.44% | 21.2% |

Three cautions on the top rows. (1) The 15m ≥15% w1 cell (n=115, +23.69%) is a
small-n tail: a handful of −15% 15-minute bars on small coins with violent
snap-backs; the mean rides a fat right tail (median is far lower) and the fill
assumption (buy at the close of a −15% 15m bar, zero slippage) is the least
credible in the whole grid. (2) 4h ≥20% w1 has n=89 — below the reporting bar —
but is consistent with the ≥15% cell, so the monotonic size pattern, not the
single number, is the claim. (3) All these cells' events cluster in a few
market-wide crashes, so effective n is much smaller than nominal n; no
confidence interval here should be read as if the events were independent.

### Full grid — drops (P(up next 4) / mean next-4 / P(rec ≥50%); base P(up4) in header)

**15m** (base P(up4) 47.1%, mean 0.00%; n bars 7,136,526)

| Drop | w1 (single bar) | w4 (4 bars) | w24 (24 bars) |
|---|---|---|---|
| ≥2% | n=33,919; 53.9% / +0.27% / 28.7% | n=211,395; 53.1% / +0.14% / 18.8% | n=1,103,279; 50.2% / +0.02% / 6.9% |
| ≥3% | n=10,471; 54.2% / +0.40% / 26.9% | n=74,662; 55.2% / +0.25% / 16.6% | n=598,282; 50.7% / +0.03% / 4.9% |
| ≥5% | n=2,162; 50.3% / +0.32% / 24.7% | n=15,582; 56.2% / +0.40% / 13.3% | n=197,938; 50.6% / +0.05% / 3.2% |
| ≥10% | n=294; 54.1% / +7.57% / 34.7% | n=1,776; 59.1% / +1.83% / 12.4% | n=21,090; 54.6% / +0.49% / 3.0% |
| ≥15% | n=115; 86.1% / +23.69% / 67.8% | n=617; 66.9% / +4.90% / 16.7% | n=5,392; 56.0% / +1.37% / 3.3% |
| ≥20% | n=87 (rates withheld, n<100) | n=310; 79.4% / +11.10% / 25.2% | n=2,559; 58.3% / +2.36% / 4.1% |

**1h** (base P(up4) 47.8%, mean −0.00%)

| Drop | w1 | w4 | w24 |
|---|---|---|---|
| ≥2% | n=54,130; 52.3% / +0.22% / 30.9% | n=205,894; 50.9% / +0.04% / 21.6% | n=558,352; 50.3% / +0.03% / 11.4% |
| ≥3% | n=19,060; 52.8% / +0.28% / 27.9% | n=101,294; 52.0% / +0.08% / 18.4% | n=414,475; 50.8% / +0.05% / 8.7% |
| ≥5% | n=4,046; 52.0% / +0.19% / 23.5% | n=29,300; 52.7% / +0.21% / 15.3% | n=217,403; 51.8% / +0.08% / 5.6% |
| ≥10% | n=405; 62.7% / +1.44% / 21.2% | n=2,737; 60.4% / +1.64% / 15.8% | n=43,671; 54.7% / +0.34% / 3.2% |
| ≥15% | n=125; 61.6% / +1.95% / 17.6% | n=859; 70.0% / +3.47% / 18.0% | n=11,501; 56.5% / +0.80% / 3.1% |
| ≥20% | n=58 (withheld) | n=355; 68.5% / +3.18% / 9.6% | n=4,061; 60.8% / +1.70% / 3.3% |

**4h** (base P(up4) 47.6%, mean −0.01%)

| Drop | w1 | w4 | w24 |
|---|---|---|---|
| ≥2% | n=51,452; 49.3% / +0.05% / 32.7% | n=118,849; 49.6% / +0.02% / 27.0% | n=194,297; 49.6% / +0.03% / 14.8% |
| ≥3% | n=25,595; 50.0% / +0.16% / 30.2% | n=81,943; 50.0% / +0.06% / 24.4% | n=170,403; 49.9% / +0.05% / 12.8% |
| ≥5% | n=7,179; 51.4% / +0.58% / 28.5% | n=37,270; 50.7% / +0.18% / 20.9% | n=128,212; 50.3% / +0.10% / 9.9% |
| ≥10% | n=664; 64.9% / +4.96% / 35.2% | n=5,844; 54.6% / +1.22% / 20.8% | n=56,683; 52.3% / +0.38% / 6.0% |
| ≥15% | n=209; 80.9% / +9.19% / 36.8% | n=1,272; 56.6% / +2.56% / 22.9% | n=21,876; 55.4% / +0.91% / 5.1% |
| ≥20% | n=89 (withheld) | n=504; 58.7% / +3.37% / 21.6% | n=7,915; 57.1% / +1.68% / 5.8% |

**12h** (base P(up4) 46.8%, mean −0.03%)

| Drop | w1 | w4 | w24 |
|---|---|---|---|
| ≥2% | n=34,241; 47.8% / +0.03% / 34.3% | n=55,575; 50.2% / +0.20% / 28.4% | n=74,763; 47.3% / −0.11% / 15.3% |
| ≥3% | n=21,753; 48.2% / +0.13% / 32.2% | n=45,798; 51.0% / +0.31% / 26.9% | n=70,534; 47.5% / −0.09% / 14.1% |
| ≥5% | n=9,117; 51.2% / +0.62% / 30.5% | n=29,811; 52.8% / +0.57% / 24.1% | n=61,849; 47.7% / −0.08% / 12.0% |
| ≥10% | n=1,299; 60.1% / +3.29% / 33.8% | n=9,100; 56.4% / +1.38% / 17.9% | n=41,847; 48.8% / +0.06% / 8.4% |
| ≥15% | n=260; 64.6% / +6.15% / 32.3% | n=2,882; 63.7% / +3.27% / 18.2% | n=25,578; 50.5% / +0.24% / 6.4% |
| ≥20% | n=110; 79.1% / +9.84% / 36.4% | n=1,038; 73.0% / +6.03% / 22.8% | n=14,256; 51.8% / +0.48% / 4.8% |

**1d** (base P(up4) 44.8%, mean −0.07%)

| Drop | w1 | w4 | w24 |
|---|---|---|---|
| ≥2% | n=23,448; 47.6% / +0.33% / 35.9% | n=32,339; 46.0% / +0.18% / 28.2% | n=39,594; 43.5% / −0.49% / 16.2% |
| ≥3% | n=17,438; 47.8% / +0.43% / 34.3% | n=28,445; 45.9% / +0.21% / 26.7% | n=38,112; 43.4% / −0.51% / 15.4% |
| ≥5% | n=8,842; 47.1% / +0.30% / 29.7% | n=21,467; 46.1% / +0.25% / 24.2% | n=34,976; 43.1% / −0.58% / 13.5% |
| ≥10% | n=1,877; 52.1% / +1.29% / 25.8% | n=9,754; 47.5% / +0.47% / 18.9% | n=27,532; 42.5% / −0.72% / 10.1% |
| ≥15% | n=502; 63.4% / +4.29% / 30.1% | n=3,763; 50.4% / +0.71% / 16.0% | n=20,823; 42.5% / −0.78% / 7.5% |
| ≥20% | n=157; 77.1% / +8.81% / 35.7% | n=1,350; 52.4% / +0.90% / 13.1% | n=14,769; 43.3% / −0.66% / 5.9% |

**3d** (base P(up4) 43.0%, mean −0.17%) — **no bounce anywhere**

| Drop | w1 | w4 | w24 |
|---|---|---|---|
| ≥2% | n=9,966; 43.1% / −0.00% / 33.3% | n=12,147; 41.7% / −1.23% / 25.5% | n=12,633; 42.4% / −0.83% / 15.9% |
| ≥3% | n=8,544; 43.4% / +0.11% / 32.6% | n=11,406; 41.4% / −1.32% / 24.4% | n=12,400; 42.3% / −0.84% / 15.3% |
| ≥5% | n=6,158; 43.9% / +0.30% / 30.7% | n=9,989; 41.1% / −1.48% / 22.5% | n=11,920; 42.3% / −0.87% / 14.5% |
| ≥10% | n=2,478; 44.4% / −0.19% / 25.0% | n=6,711; 41.3% / −1.52% / 18.9% | n=10,648; 42.4% / −0.90% / 12.7% |
| ≥15% | n=964; 42.5% / −0.82% / 19.6% | n=4,078; 44.0% / −0.84% / 16.7% | n=9,480; 42.0% / −0.98% / 11.0% |
| ≥20% | n=309; 46.0% / −2.22% / 14.6% | n=2,334; 46.5% / +0.12% / 15.3% | n=8,295; 41.7% / −1.00% / 9.4% |

Patterns that hold across the grid:

- **Size monotonicity (single-bar drops):** at every timeframe ≤12h, P(up4) and mean
  return rise monotonically with drop size (4h w1: 49.3% → 50.0% → 51.4% →
  64.9% → 80.9% for 2/3/5/10/15%). The jump concentrates at ≥10% — small drops
  are noise, violent drops are the signal.
- **Speed:** single-bar crashes beat multi-bar slides of the same total size at
  every timeframe ≤12h (e.g. 4h ≥10%: w1 64.9% / +4.96% vs w4 54.6% / +1.22% vs
  w24 52.3% / +0.38%; 12h ≥10%: 60.1% / +3.29% vs 56.4% / +1.38% vs 48.8% /
  +0.06%). A 10% drop spread over 24 bars is barely a signal at all.
- **Crash-led vs slide (within 4- and 24-bar windows):** mostly a small effect, and
  it flips sign by timeframe — the one clean exception is **1d, where slides bounce
  and crash-led drops continue**: 1d ≥10% w4 slide 56.1% / +1.96% vs crash-led
  44.8% / −0.00%; 1d ≥5% w4 slide 55.7% / +1.85% vs crash-led 44.1% / −0.09%.
  On 4h ≥10% w4 the slide also beats crash-led (58.8% / +1.51% vs 52.7% / +1.09%).
  Worker 3's "single-bar beats slides" holds for the w1-vs-w4 comparison, but
  *within* a 4-bar window the gradual leg is the better bounce — consistent with
  the later-legs story in §3 (the slide's last bar is nearer the bottom).

| Speed split (P(up4) / mean) | 15m | 1h | 4h | 12h | 1d | 3d |
|---|---|---|---|---|---|---|
| ≥10% w4 crash-led | 59.8% / +2.06% (n=1,473) | 61.3% / +1.69% (n=2,106) | 52.7% / +1.09% (n=4,030) | 56.5% / +1.44% (n=6,745) | 44.8% / −0.00% (n=7,408) | 41.2% / −1.58% (n=5,717) |
| ≥10% w4 slide | 55.8% / +0.67% (n=303) | 57.2% / +1.45% (n=631) | 58.8% / +1.51% (n=1,814) | 56.2% / +1.19% (n=2,355) | 56.1% / +1.96% (n=2,346) | 42.0% / −1.20% (n=994) |
| ≥10% w24 crash-led | 55.5% / +1.08% (n=6,606) | 54.7% / +0.49% (n=10,270) | 51.5% / +0.49% (n=17,814) | 47.7% / −0.00% (n=18,753) | 40.0% / −1.11% (n=14,776) | 41.0% / −0.99% (n=6,494) |
| ≥10% w24 slide | 54.2% / +0.23% (n=14,484) | 54.7% / +0.30% (n=33,401) | 52.7% / +0.33% (n=38,869) | 49.8% / +0.10% (n=23,094) | 45.3% / −0.27% (n=12,756) | 44.5% / −0.77% (n=4,154) |
| ≥5% w4 crash-led | 56.7% / +0.48% (n=10,682) | 52.9% / +0.22% (n=20,863) | 51.6% / +0.29% (n=27,956) | 52.2% / +0.50% (n=23,598) | 44.1% / −0.09% (n=17,759) | 40.9% / −1.50% (n=8,884) |
| ≥5% w4 slide | 55.1% / +0.23% (n=4,900) | 52.1% / +0.20% (n=8,437) | 48.2% / −0.14% (n=9,314) | 54.8% / +0.85% (n=6,213) | 55.7% / +1.85% (n=3,708) | 42.1% / −1.37% (n=1,105) |

## 2. The fade — real in magnitude, partial in rate, and not a smooth decay

Worker 3: 4h ≥10% w1 was 67.6% / +5.80% first 70% → 55.0% / +1.82% last 30%.
My independent cut (pooled chronological 70/30 by event order) agrees:
**68.5% / +6.52% (n=464) → 56.5% / +1.34% (n=200)**. Calendar halves agree too:
first half (to 1 Jul 2025) **70.2% / +9.12% (n=302)** → second half **60.5% / +1.49%
(n=362)**. So the fade is not an artefact of one split — but the rolling
6-month windows show it is **not a smooth decay either**:

**4h ≥10% w1, rolling 6-month windows (P(up4), Wilson 95% CI):**

| Window | n | P(up4) | Mean | 95% CI |
|---|---|---|---|---|
| 2024-09 – 2025-03 | 251 | 75.3% | +10.93% | [69.6%, 80.2%] |
| 2024-10 – 2025-04 | 266 | 72.2% | +10.19% | [66.5%, 77.2%] |
| 2024-11 – 2025-05 | 279 | 71.7% | +9.76% | [66.1%, 76.7%] |
| 2024-12 – 2025-06 | 280 | 70.0% | +9.10% | [64.4%, 75.1%] |
| 2025-01 – 2025-07 | 168 | 70.2% | +8.17% | [62.9%, 76.6%] |
| 2025-02 – 2025-08 | 148 | 68.2% | +8.10% | [60.4%, 75.2%] |
| 2025-03 – 2025-09 | 69 | 37.7% | −3.05% | [27.2%, 49.5%] |
| 2025-04 – 2025-10 | 63 | 44.4% | −2.85% | [32.9%, 56.7%] |
| 2025-05 – 2025-11 | 151 | 68.2% | +1.68% | [60.4%, 75.1%] |
| 2025-06 – 2025-12 | 181 | 62.4% | +1.34% | [55.2%, 69.2%] |
| 2025-07 – 2026-01 | 189 | 63.0% | +1.20% | [55.9%, 69.5%] |
| 2025-08 – 2026-02 | 182 | 67.0% | +2.46% | [59.9%, 73.5%] |
| 2025-09 – 2026-03 | 188 | 67.0% | +2.34% | [60.0%, 73.3%] |
| 2025-10 – 2026-04 | 185 | 68.1% | +2.59% | [61.1%, 74.4%] |
| 2025-11 – 2026-05 | 97 | 48.5% | +0.14% | [38.8%, 58.3%] |
| 2025-12 – 2026-06 | 60 | 55.0% | +2.72% | [42.5%, 66.9%] |
| 2026-01 – 2026-07 | 78 | 51.3% | +3.07% | [40.4%, 62.1%] |
| 2026-02 – 2026-08 | 89 | 52.8% | +2.89% | [42.5%, 62.9%] |
| 2026-03 – 2026-09 | 101 | 53.5% | +2.59% | [43.8%, 62.9%] |
| 2026-04 – 2026-10 | 105 | 51.4% | +1.87% | [42.0%, 60.8%] |
| 2026-05 – 2026-11 | 123 | 57.7% | +2.13% | [48.9%, 66.1%] |
| 2026-06 – 2026-12* | 126 | 60.3% | +1.43% | [51.6%, 68.4%] |

\* Last window runs to 25 Nov 2026 (data end); labelled to Dec by construction.

Reading the fade:

- **The rate faded from ~70–75% to ~51–60%, and the mean collapsed from
  +9–11% to +1.5–3%.** Both halves of that statement are real: the early
  windows' CIs ([69.6%, 80.2%]) do not overlap the 2026 windows' ([42–63%]
  for most of 2026). The mean fell by ~4× even where the rate only fell ~15pp —
  the bounce still happens, but the *size* of the bounce shrank: fewer fat-tail
  snap-backs, more small +1–2% recoveries.
- **It is not monotone.** Two windows (Mar–Sep and Apr–Oct 2025) fall to
  37.7% / 44.4% with *negative* means — a genuine dead pocket, but on small n
  (69, 63: crash events were scarce in that stretch) — and the rate then
  *recovers* to 62–68% for May 2025 – Apr 2026 before softening again in 2026.
  A smooth "edge decaying to zero" story does not fit; a regime story
  (edge strong in crash-dense periods, weak in quiet/grinding periods) fits better.
- **Recent window (25 May – 25 Nov 2026): n=127, P(up4) 60.6%, 95% CI
  [51.9%, 68.7%], mean +2.53%.** The CI's lower bound (51.9%) is still above
  the 47.6% base rate, so the recent edge is positive but small — and the CI
  is overstated: events cluster (one crash = dozens of signals), so the
  effective n is far below 127 and the true interval is wider. Treat "still
  positive" as likely, "still 60%" as not established.
- **The same pattern holds for the stronger cells.** 4h ≥15% w1: first half
  91.4% / +18.11% (n=70) → second half 75.5% / +4.69% (n=139); recent 6m
  70.6%, CI [53.8%, 83.2%], mean +9.24% (n=34 — wide CI, but the mean held up
  better than the ≥10% cell). 1h ≥10% w1: 69.7% / +1.73% → 59.3% / +1.31%;
  recent 6m 62.6%, CI [52.4%, 71.9%], mean +1.80% (n=91).
- **The exception that proves the regime story: 12h ≥10% w1 did NOT fade on
  halves** — 57.5% / +2.58% (n=683) → 63.0% / +4.06% (n=616), 70/30 flat
  (60.3% → 59.7%) — **but it faded hard in the last 6 months**: recent 6m
  47.6%, CI [40.6%, 54.7%], mean +1.53% (n=189). The 12h fade is recent and
  sharp (windows Mar–Nov 2026: 48.4%, 47.3%, 45.7%, 47.3%), while the 4h fade
  is older and partial. Different timeframes faded on different schedules —
  again, regime, not a single decaying edge.
- **Control cell (4h ≥5% w1) shows no fade at all:** halves 49.8% → 52.7%,
  70/30 49.9% → 55.0%, recent 6m 57.6% (n=1,378). The fade is specific to the
  violent-drop cells, not a data-wide drift.

**Verdict on the fade: real, but it is a fade to a smaller positive edge, not to
zero — for the 4h ≥10% cell. Rate ~70% → ~55–60%, mean +9% → +1.5–2.5%.
The 12h ≥10% cell faded to zero only in the last ~6 months. Any sizing must
use the recent-window mean (+1.5–2.5%), not the full-sample +4.96%.**

## 3. The concurrency problem — solved, three ways; the queue needs care

### The mechanism, confirmed and sharpened

Unconditional (all 664 signals, no cap): mean net **+4.81%**, P(up net) 64.2% —
exactly worker 3's number. Split by prior signals (any coin) in the last 16h:

| Prior signals in last 16h | n | Mean net next-4 | P(up net) |
|---|---|---|---|
| 0 (first leg) | 266 | −0.50% | 47.0% |
| 1–5 | 380 | **+8.68%** | **76.3%** |
| 6+ | 18 | +1.67% | 61.1% |

(Compare Part B's +6.66% / 75.3% for 1–5 priors: same direction, slightly
stronger here — the difference is the window convention; Part B counted priors
including same-timestamp companions, I count strictly-earlier timestamps.
Either way, first legs are coin flips and later legs carry the edge.)

By cluster rank (signals counted sequentially; 195 clusters, 664 signals):

| Cluster rank | n | Mean net | P(up) |
|---|---|---|---|
| 0 (first signal of cluster) | 195 | +0.61% | 52.3% |
| 1 | 72 | −0.93% | 44.4% |
| 2 | 42 | −2.13% | 42.9% |
| 3 | 21 | −1.26% | 47.6% |
| 4 | 15 | +6.07% | 60.0% |
| 5+ | 319 | **+9.93%** | **79.9%** |

The edge lives in the *deep* legs: 319 of 664 signals (48%) sit at rank 5+,
and they average +9.93%. Ranks 1–3 are *negative*. The 5-cap's crime is now
precise: it takes ranks 0–4 (mean ≈ −0.3%) and blocks rank 5+ (mean +9.93%).

### Trade tests — 4h ≥10% single-bar, $10, 1% sizing unless stated, hold 4 bars

| Variant | Stop | Final | Return | Max DD | Trades | Win | Mean net/trade | Worst | Best |
|---|---|---|---|---|---|---|---|---|---|
| ref S1 (2%, cap 5) | no | $10.2507 | +2.51% | −6.76% | 358 | 49.2% | +0.37% | −44.1% | +139.7% |
| **(a) no cap, 1%** | no | **$13.4151** | +34.15% | −2.49% | 616 | 64.8% | +5.08% | −44.1% | +139.7% |
| (a) no cap, 1% | yes | $13.3412 | +33.41% | −2.72% | 653 | 51.8% | +4.72% | −19.5% | +139.7% |
| (b) queue, ranks 1–2 (signal-count) | no | $9.8701 | −1.30% | −2.64% | 112 | 44.6% | −1.16% | −35.6% | +60.1% |
| (b) queue, ranks 1–2 (signal-count) | yes | $9.9944 | −0.06% | −1.51% | 114 | 31.6% | −0.04% | −11.7% | +60.1% |
| **(b2) queue, distinct-time ranks 1–2** | no | **$11.9525** | +19.52% | −0.91% | 276 | 73.9% | +6.83% | −35.6% | +60.1% |
| **(b4) queue, distinct-time ranks ≥3** | no | **$11.4623** | +14.62% | −1.15% | 102 | 85.3% | **+14.31%** | −33.8% | +58.3% |
| **(c) later legs only (≥1 prior in 16h)** | no | **$13.6564** | **+36.56%** | **−0.90%** | 371 | **77.1%** | +8.93% | −35.6% | +60.1% |
| (c) later legs only | yes | $13.5337 | +35.34% | −0.93% | 391 | 66.0% | +8.24% | −19.5% | +60.1% |
| (d) scale-in (1% + 1%/leg, max 3) | no | $13.4403 | +34.40% | −2.80% | 616 | 65.8% | +5.55% | −34.4% | +139.7% |
| (d) scale-in | yes | $13.2766 | +32.77% | −2.70% | 653 | 51.8% | +4.69% | −19.1% | +139.7% |

Kill-switch never fired in any variant. Skipped-by-rule: (b) 550, (b2) 380,
(b4) 550, (c) 266, (d) 0 (48 scale-in adds; same-coin re-signals while holding
are rare, which is why (d) ≈ (a) + $0.03).

### What each variant means

- **(a) No cap, 1% per trade — works.** $10 → $13.42 (+34.2%), max DD only
  −2.49%, 616 trades. The "risk" the cap was managing never materialises at
  1% sizing: the worst cluster drawdown is 2.5% because losers are small and
  the edge is broad. The cap was the problem, not the concurrency. Note the
  exposure this implies: during a market-wide crash, dozens of 1% positions
  can be open at once (peak concurrent positions were in the 30s–40s) — the
  backtest assumes all of them fill at close with zero slippage, which is the
  least realistic part of this result (see caveats).
- **(b) Queue — fails as first specified, works when fixed.** As I first
  implemented it (rank counted per signal), "2nd/3rd of a cluster" mostly
  means *another coin crashing at the same bar close* as the first — still a
  first leg (ranks 1–2 average −0.9% / −2.1%) — and it *excludes* the rank-5+
  legs that carry the edge. Result: $9.87, the only losing no-stop variant.
  Re-tested with **distinct-timestamp** clusters (310 distinct signal-times,
  195 clusters; addendum script `workerA1_bounce_addendum.py`), the queue
  works: (b2) 2nd/3rd signal-*times* → $11.95 (+19.5%, 276 trades, win 73.9%);
  (b4) 3rd+ signal-times → $11.46 (+14.6%, only 102 trades but win 85.3% and
  +14.31%/trade — the highest per-trade edge in the whole study). The queue
  idea is sound; the original implementation counted the wrong thing.
- **(c) Later legs only — best overall.** Enter only when ≥1 prior signal
  (any coin, strictly earlier) occurred in the last 16h: $10 → **$13.66
  (+36.6%)**, max DD **−0.90%**, 371 trades, win 77.1%, mean **+8.93%**/trade.
  It takes every later leg (ranks 1+ by distinct time, including the deep
  rank-5+ legs) and skips all 266 first legs (which average −0.50%). It beats
  (a) on final capital *and* on drawdown, with fewer trades — the cleanest
  regime. It is also the most selective: it trades only during crash cascades,
  ~14 trades/month.
- **(d) Scale-in — no added value.** 1% on the first leg + 1% per same-coin
  re-signal while holding (max 3 legs): $13.44 vs (a)'s $13.42. Only 48 adds
  fired in 26 months — a coin rarely prints a second −10% 4h bar while the
  first position is still held — so the mechanism barely engages. Worst trade
  improves (−34.4% vs −44.1%) because adds average the entry down, but that
  is 48 observations of luck as much as design. Not worth the complexity.
- **The stop (crash low − 2%) — costs a little return, buys tail protection,
  in every variant.** Final capital falls slightly ((a) $13.42 → $13.34;
  (c) $13.66 → $13.53), win rate falls sharply ((a) 64.8% → 51.8%;
  (c) 77.1% → 66.0%) because 250 of 653 (a) / 111 of 391 (c) positions stop
  out and would mostly have recovered by bar +4 — the bounce often dips
  further before it bounces. But worst trade improves from −44.1% to −19.5%
  in every variant (the RIF Jul 2026 −44% trade is stopped), and max DD is
  roughly unchanged. Verdict: the stop is *insurance, not alpha* — take it if
  the −44% single-trade tail is unacceptable, skip it if maximising expected
  value; at 1% sizing the tail costs at most 0.44% of equity per trade either way.

### So the concurrency problem is solved — with a caveat that matters

Yes: **drop the cap, or filter to later legs, and the edge survives.** The
best regime is (c) later-legs-only at 1%: $13.66, −0.90% max DD. Even plain
no-cap (a) makes $13.42. The cap was destroying ~$3.17 of the $3.42 (a) makes
over the S1 reference — 93% of the edge was cap-skipped.

The caveat: all of this is *in-sample on the same window the edge was found
in*, and the fade (§2) says the recent-window mean is +1.5–2.5%, not +4.96%.
If the recent regime persists, (c)'s forward mean/trade is roughly +2–3%,
not +8.93% — still positive, but $13.66 over 26 months becomes more like
$11–12. And the zero-slippage fill at the close of a −10% bar, repeated
across 30–40 simultaneous positions in a crash, is the assumption most likely
to break in live trading. The right next step is a genuinely held-out test
(fresh window, or the same rules on the 24-coin original set vs the 76 new
coins) before any sizing above 1%.

## 4. Mirror — sharp rises (brief)

Same grid, rises ≥ thr over k bars: P(down next 4) / mean next-4 return.
Asymmetry confirmed: **downside crashes mean-revert ~+5%; upside spikes
fade ~−1% at best, and often keep rising in mean terms.**

| Rise (single bar, w1) | 15m | 1h | 4h | 12h | 1d | 3d |
|---|---|---|---|---|---|---|
| ≥10%: P(down4) / mean | 58.4% / −0.09% (n=527) | 60.6% / −1.12% (n=763) | 59.1% / **+0.24%** (n=1,417) | 59.2% / +0.14% (n=2,127) | 59.8% / +0.39% (n=2,480) | 55.7% / +1.88% (n=2,415) |
| ≥15%: P(down4) / mean | 51.6% / −0.83% (n=217) | 61.8% / −1.81% (n=262) | 61.5% / −0.57% (n=467) | 63.8% / −0.79% (n=788) | 59.2% / +0.86% (n=904) | 55.4% / +3.42% (n=1,180) |
| ≥20%: P(down4) / mean | 46.6% / −1.37% (n=133) | 66.4% / −2.80% (n=116) | 60.7% / −0.27% (n=224) | 64.4% / −0.48% (n=357) | 60.5% / +0.99% (n=451) | 58.2% / +4.75% (n=620) |

- Best fade cell: **1h rise ≥10% w1** — P(down4) 60.6% vs base 52.2%, but mean
  only −1.12%; 1h rise ≥20% w1: P(down4) 66.4%, mean −2.80% (n=116).
- **4h rise ≥10%: P(down4) 59.1% yet mean +0.24%** (reproduces worker 3) —
  frequent small pullbacks, a few further moonshots dominate the mean. Shorting
  the spike wins often and loses on average: not a trade.
- **3d rises keep rising in mean** (+1.9% to +4.8% across sizes) despite
  P(down4) 55–58% — the mirror image of the 3d drop result (drops keep falling).
  At 3d, *both* directions continue in mean terms: momentum, not reversion.
- Small rises (2–5%) fade ~54–57% everywhere with means ≈ 0.00% — noise.

## Caveats (binding)

1. **Clustering / non-independence.** Crash signals arrive in bursts (195
   clusters for 664 signals; a few market-wide crashes contribute most of the
   n). All rates, CIs and backtest returns overstate precision. Wilson CIs
   assume independence and are optimistic; the true uncertainty is wider.
2. **In-sample.** The grid, the fade splits and the trade tests all use the
   same Sep 2024 – Nov 2026 window the edge was discovered in. The (c) regime
   was *designed* from the same data it is tested on (prior-signal buckets).
   A held-out window is required before believing $13.66.
3. **Zero slippage at the close of a −10% bar**, repeated across up to ~40
   simultaneous positions, is the least realistic assumption — especially for
   the 15m ≥15% cell (+23.69% mean), where the fill is least credible.
   Real fills would eat an unknown share of the edge; the 4h cells are the
   most fillable of the strong cells.
4. **Multiple testing.** The grid tests 108 drop cells + 108 mirror cells +
   12 speed splits. The strongest small-n cells (15m ≥15% w1, n=115) are
   the most likely to be partly luck; the 4h ≥10% / ≥15% and 12h ≥10% cells
   (n=209–1,299) are the robust core.
5. **The fade is a fact about the past window, not a forecast.** The rolling
   windows show regime pockets, not a monotone decay; the edge could
   strengthen again in the next crash-dense period — or stay at +1.5–2.5%.
6. **Trade-test accounting.** Entries share one equity snapshot per bar close
   (after that bar's exits); trades entered so late their 4th-bar exit falls
   past the window are liquidated at the last in-window close; stop exits use
   the stop price (not the bar close) and pay the exit fee. No leverage.
   Sizing is a fixed % of current equity per trade, so compounding is
   included in final capital.

## Answers, in one paragraph each

- **Strongest generalising cells:** 4h single-bar ≥15% (n=209, 80.9% up next
  4, +9.19% mean, base 47.6%) and ≥10% (n=664, 64.9%, +4.96%); 12h ≥20%
  (n=110, 79.1%, +9.84%) and ≥10% (n=1,299, 60.1%, +3.29%); 1h ≥15% over
  4 bars (n=859, 70.0%, +3.47%); 15m ≥15% single bar (n=115, 86.1%,
  +23.69% — small-n, least fillable). The pattern is monotone in size and
  strongest for single-bar crashes; it vanishes at 1d for multi-bar drops
  and entirely at 3d.
- **Is the fade real?** Yes in magnitude, partial in rate, and regime-shaped,
  not a smooth decay. 4h ≥10%: rate 70–75% → 51–60%, mean +9–11% →
  +1.5–2.5%; recent 6m (25 May–25 Nov 2026) n=127, 60.6%, 95% CI
  [51.9%, 68.7%], mean +2.53% — still above base, but small. 12h ≥10%
  showed no fade on halves, then faded to ~47% in the last 6 months.
- **Which concurrency regime works best?** (c) later-legs-only, 1% per trade,
  no cap: **$13.6564 (+36.6%), max DD −0.90%, 371 trades, 77.1% win,
  +8.93% mean net/trade.** Runner-up: (a) no cap, 1%: $13.4151, −2.49% DD.
  The queue works only with distinct-timestamp clusters (b2: $11.95;
  b4: $11.46 at +14.31%/trade). Scale-in adds nothing ($13.44). The stop
  costs ~$0.07–0.16 of final capital but caps the worst trade at −19.5%
  (from −44.1%).
- **One-line verdict:** the violent-crash bounce is real but faded to a
  smaller positive edge (recent mean +1.5–2.5%, not +5%), it dies at 1d/3d —
  and the concurrency problem is solved by taking the later legs, not the
  first: later-legs-only turns S1's $10.25 into $13.66 at a −0.90% drawdown.

## Outputs

- `workerA1_bounce.md` — this file
- `workerA1_bounce.json` — all numbers (grid, speed, mirror, fade incl. all
  rolling windows, prior buckets, cluster ranks, all 11 trade tests with
  daily equity curves, per-coin coverage starts)
- `workerA1_bounce.py` — grid + fade + trade tests (single script)
- `workerA1_bounce_addendum.py` / `workerA1_bounce_addendum.json` — distinct-
  timestamp queue re-test (b2/b4); results merged into `workerA1_bounce.json`
