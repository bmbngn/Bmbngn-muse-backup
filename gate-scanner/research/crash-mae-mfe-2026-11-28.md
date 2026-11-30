# Crash MAE/MFE — how far does it fall before it bounces, how high does the bounce go?

**Date:** 2026-11-28. **Question (John, 2026-11-28 ~18:18 WIB):** on the new
21.5M-bar dataset, for every crash that fulfils our S1 bounce algorithm, how
much further does price fall on average before it bounces (for a stop-loss),
and how high does the bounce go (for a take-profit)?

## Read this first — the context the numbers sit in

**The book report already re-tested S1 on this same data and it COLLAPSED:**
80.7% up in discovery → 56.4% in verification, $18.91 → $10.90 at 1% sizing,
and its discovery success was two single days. **This analysis is descriptive
only — it measures the shape of the moves. It must NOT be presented as
reviving the rule or as a working SL/TP system. No stop or target derived
here makes S1 an edge.** The live bounce watch rule is unchanged.

## 0. What was done

- **Dataset:** the 200-coin / 1000-day set, 2024-03-01 → 2026-11-27.
  **Bars actually used: 999,694 4h bars across 200 coins** (read from the
  files with the book's own loader, `blank_slate_ml.load_coin_tf`). The book
  reports 999,695 — a 1-bar difference, immaterial, likely a counting
  difference in its table. Total crash bars (single 4h bar down ≥10% vs the
  previous close): **2,081**. Events with a full 16h hold available: 2,081.
- **Event, PRIMARY — the live crash watch's rule (per-coin priors):** a 4h
  bar down ≥10% vs the previous close, AND ≥1 prior such crash bar in the
  4 bars before it (16h window). Entry = the crash bar's close. **n = 195.**
  First legs (0 priors) are a comparison row only (n = 1,886).
- **Event, SECONDARY — the book's A1/H2 definition (global priors):** the
  same crash bar, but priors = crash signals from **any** coin in the prior
  16h. **n = 1,317.** The watch and the book count priors differently — this
  is stated here, not hidden, and it turns out to matter (see §5).
- **Hold:** the next 4 bars (16h). MAE = lowest low in the hold, as % below
  entry. MFE = highest high in the hold, as % above entry. Realised return =
  close 4 bars after entry vs entry. No fees, no slippage in MAE/MFE.
- **Validation:** the global definition reproduces the book's H2 counts —
  verification later-legs **582 vs 582 exact**; discovery **735 vs 734**
  (one event, 0.14%). Discovery close-up rate 80.7% reproduced exactly;
  discovery mean return +10.57% vs the book's +10.58% gross. Alignment
  confirmed; the 1-event gap moves no reported number.
- **Splits:** discovery ≤ 2025-06-30 vs verification ≥ 2025-07-01 (the
  book's calendar split); original-100 vs new-100 (authoritative lists);
  2026 vs older.
- Scripts: `research/crash_mae_mfe.py`, `research/crash_mae_mfe_joint.py`.
  Results: `research/crash-mae-mfe-results.json`,
  `research/crash-mae-mfe-joint.json`. Read-only on the book data; the
  watch, the book report and the expansion output were not touched.

## 1. The direct answer (S1, per-coin priors — the watch's rule, n = 195)

| | Mean | Median | p25 | p75 | p90 |
|---|---:|---:|---:|---:|---:|
| **MAE — how much further it falls** | **−10.99%** | **−7.14%** | −15.11% | −3.53% | −2.08% |
| **MFE — how high the bounce goes** | **+16.35%** | **+12.39%** | +6.55% | +23.82% | +32.84% |
| Realised 16h-close return (reference) | +2.49% | +2.04% | — | — | — |

So: after the crash bar closes, price falls **a further ~11% on average
(~7% at the median)** before the 16h hold ends, and at its best it bounces
**~16% above entry on average (~12% at the median)**. But the bounce is
mostly given back — the 16h close is only +2.49% on average, up 54.9% of
the time. And the fall comes first, almost always: **97.9% of events dip
below entry in the very first hold bar**, 98.5% dip below entry at some
point in the hold, and only 59.0% close the first hold bar above entry.

The distribution is wide: a quarter of events fall 15%+ further (MAE p25
−15.11%), and a quarter bounce 24%+ (MFE p75 +23.82%). There is no tight
"typical" drawdown to hide a stop behind.

## 2. Candidate stop / take-profit hit rates (marginal — read §3 before using)

Share of the 195 S1 events whose MAE goes beyond each stop level, and whose
MFE reaches each target level, within 16h:

| Stop | % stopped out | | Target | % reached |
|---|---:|---|---:|---:|
| −2% | 90.3% | | +1% | 95.9% |
| −3% | 82.1% | | +2% | 93.3% |
| −5% | 62.1% | | +3% | 90.8% |
| −8% | 47.7% | | +5% | 82.6% |
| −10% | 38.5% | | +8% | 69.7% |
| −15% | 25.6% | | +10% | 57.9% |

A −5% stop would have cut 62% of trades. A +5% target would have been
reached 83% of the time. Both numbers are true — and together they are
misleading, because the stop usually fires first. That is §3.

## 3. The honest table — which fires first, stop or target?

Bar-by-bar over the 4 hold bars: the first level touched wins. If one 4h
bar touches both levels, order is unknowable from OHLC — counted as
STOPPED first (conservative for a long) and reported as "ambiguous".
Mean outcome is gross (before the 0.15% round-trip fee); a trade held to
the close scores its 16h-close return.

**S1, per-coin priors, pooled (n = 195):**

| Pair | Stop first | Target first | Neither | Ambiguous* | Mean outcome |
|---|---:|---:|---:|---:|---:|
| SL −3% / TP +3% | 66.7% | 33.3% | 0.0% | 45.1% | −1.00% |
| SL −5% / TP +3% | 45.6% | 53.8% | 0.5% | 27.2% | −0.67% |
| SL −5% / TP +5% | 49.2% | 50.3% | 0.5% | 19.0% | **+0.05%** |
| SL −8% / TP +5% | 33.8% | 64.6% | 1.5% | 9.2% | +0.49% |
| SL −10% / TP +5% | 26.7% | 69.7% | 3.6% | 6.2% | +0.69% |
| SL −5% / TP +8% | 51.8% | 44.1% | 4.1% | 10.8% | +1.03% |
| SL −8% / TP +8% | 37.9% | 54.9% | 7.2% | 5.1% | +1.37% |
| SL −10% / TP +10% | 32.3% | 50.3% | 17.4% | 1.5% | +1.78% |

\* Ambiguous = share of events where one bar touched both levels and was
counted as stopped. For tight pairs (SL −3/TP +3) nearly half the outcomes
depend on intrabar ordering we cannot see — those numbers are
assumption-dependent. Wide pairs are clean (1.5% ambiguous at −10/+10).

**The same pairs in verification only (n = 116) — every pair loses:**

| Pair | Stop first | Target first | Mean outcome |
|---|---:|---:|---:|
| SL −3% / TP +3% | 69.8% | 30.2% | −1.19% |
| SL −5% / TP +3% | 55.2% | 44.0% | −1.45% |
| SL −5% / TP +5% | 59.5% | 39.7% | −1.00% |
| SL −8% / TP +5% | 41.4% | 56.0% | −0.57% |
| SL −10% / TP +5% | 34.5% | 60.3% | −0.61% |
| SL −5% / TP +8% | 62.9% | 33.6% | −0.36% |
| SL −8% / TP +8% | 47.4% | 44.8% | −0.23% |
| SL −10% / TP +10% | 42.2% | 38.8% | −0.59% |

The best pooled pair (SL −10% / TP +10%, +1.78% gross) is
discovery-driven and still loses in verification (−0.59%). **No stop/target
pair rescues S1 in verification.** Net of fees every verification pair is
further underwater. This is the same kill as the book's, seen from the
SL/TP side.

## 4. Splits — does the profile hold on the fresh coins?

**MAE / MFE shape, S1 per-coin (mean / median):**

| Split | n | MAE mean / median | MFE mean / median | Close mean | % up |
|---|---:|---:|---:|---:|---:|
| Original-100 | 75 | −11.18% / −7.12% | +18.05% / +13.75% | +4.41% | 61.3% |
| **New-100 (fresh coins)** | **120** | **−10.87% / −7.35%** | **+15.28% / +11.53%** | **+1.29%** | **50.8%** |
| Discovery ≤2025-06-30 | 79 | −7.02% / −4.37% | +21.72% / +18.97% | +12.65% | 82.3% |
| Verification ≥2025-07-01 | 116 | −13.69% / −10.53% | +12.69% / +8.73% | −4.43% | 36.2% |
| 2026 | 70 | −13.69% / −9.32% | +13.19% / +8.36% | −4.00% | 40.0% |
| Older (<2026) | 125 | −9.48% / −5.83% | +18.12% / +14.57% | +6.13% | 63.2% |

The MAE/MFE **shape holds on the fresh coins**: new-100 falls a further
−10.87% mean / −7.35% median and bounces +15.28% / +11.53% — nearly the
same as original-100 (−11.18% / −7.12% and +18.05% / +13.75%). What does
NOT hold is the outcome: new-100 closes +1.29% on average (median +0.07%,
50.8% up) vs +4.41% for the original coins. Same shape, worse ending.

The discovery→verification collapse is in the shape too, not just the
outcome: verification events fall almost twice as far further (MAE mean
−13.69% vs −7.02%) and bounce less (MFE mean +12.69% vs +21.72%). The
2026 split says the same thing (MAE −13.69%, close −4.00%). The profile
is not stable over time — it decayed with the rule.

**First legs, for comparison (per-coin, n = 1,886):** MAE mean −6.60% /
median −4.46%; MFE mean +11.63% / median +8.80%; close mean +4.50% /
median +3.37%, 66.3% up. On the watch's own rule, **first legs fall less
far, bounce less high at the extreme, and end better than later legs**
(+4.50% vs +2.49% mean, 66.3% vs 54.9% up). With SL −5% / TP +5%, first
legs score +0.51% mean vs +0.05% for later legs. The later-legs filter —
the heart of S1 — makes the per-coin trade *worse*, not better.

## 5. The mechanism — why the two definitions disagree

Under the **global** definition (any coin crashing in the last 16h), later
legs DO beat first legs: MAE mean −5.94% vs −8.84%, MFE +13.81% vs +9.07%,
close +6.38% vs +0.75%, 69.9% vs 57.2% up (n = 1,317 vs 764). The
"later-legs edge" exists only when priors are counted across the whole
market. Per-coin, it inverts.

That is the mechanism: S1's apparent edge was never about a coin crashing
twice. It was about **market-wide crash days bouncing together**. The
clustering proves it — 49% of all global later-legs events sit on five
dates (2025-10-10: 159, 2025-02-03: 133, 2024-12-20: 129, 2024-03-05:
115, 2024-04-12: 109). A coin crashing on its own, even for the second
time in 16h, does not bounce better than a first leg — it falls further
first and ends worse.

Related: per-coin priors can only be 1–4 (four bars in the window), so the
book's 6+ bucket (283 events, 96.5% up, two dates) is structurally
impossible under the watch's rule — it exists only under the global
definition. The watch never fires on a "6+ priors" setup.

## 6. Plain verdict

- After an S1 crash, price falls a further **~11% on average (~7%
  median)** before the 16h hold ends, and bounces **~16% above entry on
  average (~12% median)** at its best — but gives most of it back
  (+2.5% at the close, 55% up). In verification it is worse on every
  number: −13.7% further down, +12.7% bounce, −4.4% at the close.
- A stop has nowhere cheap to hide: −5% gets hit 62% of the time, −10%
  still 39%, −15% still 26%. A +5% target is reached 83% of the time —
  but the stop fires first about half the time at SL −5% / TP +5%, and
  the pair averages +0.05% gross, −1.00% in verification.
- **No SL/TP pair makes S1 profitable in verification.** The best pooled
  pair (+1.78% gross at SL −10% / TP +10%) loses in verification
  (−0.59%). The shape holds on fresh coins, the outcome does not.
- The later-legs filter does not help on the watch's own rule: first legs
  end better (+4.50% vs +2.49%). Whatever S1 was, it was market-wide
  crash days, not per-coin repetition — and that is exactly what the
  book's autopsy already showed.

## 7. Limitations

- 4h OHLC only: intrabar ordering is unknowable, so tight SL/TP pairs
  (especially −3/+3, 45% ambiguous) depend on the conservative
  stop-first assumption; wide pairs are nearly clean.
- MAE/MFE are gross, before fees (0.15% round trip) and slippage; the
  joint means are gross too.
- Events overlap and cluster: 195 per-coin events over 105 dates, and
  global events concentrate on five dates — the pooled means are not 195
  (or 1,317) independent observations.
- n = 195 for the watch's rule is small; split n's (75/120, 79/116) are
  smaller still. Treat split differences of a few points as noise; the
  discovery→verification collapse is not noise, it is the same kill the
  book found.
- The RED hole (2025-03-06, 1 missing 4h bar) is treated as missing, as
  in the book; it touches at most a handful of events.
