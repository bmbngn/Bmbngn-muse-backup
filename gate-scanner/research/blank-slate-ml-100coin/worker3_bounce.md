# Worker 3 — Sharp-Drop Bounce Test (blank-slate, 100 coins)

**Isolation statement:** This analysis used ONLY the raw Binance klines zips in
`~/workspace/gate-scanner/research/data/` (Sep 2024 – 25 Nov 2026). No memory file,
prior report, goal file, or earlier conclusion was read or used. All findings below
come from this data alone. Script: `worker3_bounce.py`; full tables: `worker3_bounce.json`.

**Data:** 100 coins, 15m 7,136,926 bars / 1h 1,784,233 / 4h 446,067 / 12h 148,697
( resampled from 1h, 00:00/12:00 UTC) / 1d 74,357 (resampled from 1h). Timestamps
normalised (÷1000 when ≥10¹⁴, µs→ms), sorted, deduped on open_time. First-bar dates
vary by listing (2024-09-01 for the originals, up to 2026-09-24 for the latest
listings); listing-date starts are not gaps. The 12 validation dirs were ignored.

**Definitions (fixed before running):** Drop = close[t]/close[t−k]−1 ≤ −thr, thr ∈
{2,3,5,10}%, k ∈ {1,4,24} bars. Bounce = (a) P(next-1-bar ret > 0), P(next-4-bar
ret > 0); (b) mean next-4-bar return; (c) P(close[t+4] recovers ≥50% of the drop).
Base rate = P(up) over all bars of that timeframe. Single-bar crash = one bar down
≥3%; slow slide = 4-bar drop ≥3% with no single bar down ≥2%. Volume = drop-window
volume sum, percentile-ranked within coin × timeframe (high = top tercile,
low = bottom tercile). Split-sample = first 70% / last 30% chronological per coin,
then pooled. Rates reported only for pooled n ≥ 100.

## Verdict

**Yes — sharp drops bounce, but only the violent, single-bar kind, and the edge
is fading in the recent window.** A single bar down ≥10% is followed by an up move
over the next 4 bars about 60–65% of the time (vs ~47% base), with a large mean
gain. Smaller drops (2–5%) and slow multi-bar slides barely bounce at all
(+2–5pp, mean +0.02–0.2% — fee-sized). On the daily timeframe, slow 24-bar drops
actually *continue* down. The mirror image is much weaker: sharp rises pull back
in sign but barely in magnitude.

## Strongest pooled cell

**4h, single bar down ≥10% (drop10_w1): n = 664, P(up next 4 bars) = 64.9% vs base
47.6% (+17.3pp), P(up next 1 bar) = 61.6% vs 47.8%, mean next-4-bar return +4.96%,
P(recover ≥50% of the drop) = 35.2%.**
Split-sample: first 70% n=524, P(up4)=67.6%, mean +5.80%; last 30% n=140,
P(up4)=55.0%, mean +1.82%. Still positive in the recent window, but much weaker —
treat the full-window +4.96% as an upper bound, not a forecast.

Runner-up cells (same ≥10% single-bar pattern): 12h n=1,300, 60.2% vs 46.8%,
mean +3.28% (split 62.1%/+3.58% → 49.5%/+1.71% — sign edge nearly gone lately);
1h n=405, 62.7% vs 47.8%, mean +1.44% (split 64.6% → 57.6%); 15m n=294, 54.1%
vs 47.1%, mean +7.57% (fat-tailed: high mean, modest hit rate).

## Pooled tables (P(up next 4 bars) vs base; mean next-4-bar return)

Base P(up4): 15m 47.1%, 1h 47.8%, 4h 47.6%, 12h 46.8%, 1d 44.8%.

| cell | 15m | 1h | 4h | 12h | 1d |
|---|---|---|---|---|---|
| drop2_w1 (n) | 53.9% / +0.27% (33,893) | 52.3% / +0.22% (54,108) | 49.2% / +0.05% (51,443) | 47.8% / +0.03% (34,232) | 47.6% / +0.33% (23,443) |
| drop3_w1 | 54.2% / +0.40% (10,469) | 52.9% / +0.29% (19,054) | 50.0% / +0.16% (25,587) | 48.2% / +0.13% (21,749) | 47.8% / +0.43% (17,438) |
| drop5_w1 | 50.3% / +0.32% (2,162) | 51.9% / +0.19% (4,048) | 51.4% / +0.58% (7,183) | 51.2% / +0.62% (9,116) | 47.1% / +0.30% (8,845) |
| **drop10_w1** | **54.1% / +7.57% (294)** | **62.7% / +1.44% (405)** | **64.9% / +4.96% (664)** | **60.2% / +3.28% (1,300)** | **52.0% / +1.29% (1,877)** |
| drop2_w4 | 53.1% / +0.14% (211,284) | 50.9% / +0.03% (205,821) | 49.6% / +0.02% (118,820) | 50.2% / +0.20% (55,569) | 46.0% / +0.18% (32,338) |
| drop3_w4 | 55.2% / +0.25% (74,637) | 51.9% / +0.08% (101,274) | 50.0% / +0.06% (81,935) | 51.0% / +0.31% (45,795) | 45.9% / +0.21% (28,446) |
| drop5_w4 | 56.2% / +0.40% (15,590) | 52.7% / +0.21% (29,307) | 50.7% / +0.18% (37,272) | 52.8% / +0.57% (29,814) | 46.1% / +0.25% (21,471) |
| drop10_w4 | 59.1% / +1.83% (1,776) | 60.4% / +1.63% (2,738) | 54.6% / +1.23% (5,849) | 56.4% / +1.38% (9,103) | 47.5% / +0.47% (9,757) |
| drop2_w24 | 50.2% / +0.02% (1,102,956) | 50.2% / +0.03% (558,258) | 49.6% / +0.03% (194,281) | 47.3% / −0.11% (74,759) | 43.5% / −0.49% (39,593) |
| drop3_w24 | 50.7% / +0.03% (598,149) | 50.8% / +0.05% (414,418) | 49.9% / +0.05% (170,392) | 47.5% / −0.09% (70,532) | 43.4% / −0.51% (38,111) |
| drop5_w24 | 50.6% / +0.04% (197,977) | 51.8% / +0.08% (217,443) | 50.3% / +0.10% (128,220) | 47.7% / −0.08% (61,852) | 43.1% / −0.58% (34,976) |
| drop10_w24 | 54.6% / +0.49% (21,101) | 54.7% / +0.34% (43,691) | 52.3% / +0.38% (56,708) | 48.8% / +0.06% (41,853) | 42.5% / −0.72% (27,534) |

## How it varies

- **By drop size (monotonic at w1, every timeframe):** bigger single-bar drops
  bounce more. 4h w1: 2% → 49.2%, 3% → 50.0%, 5% → 51.4%, 10% → 64.9%.
  The jump is concentrated at ≥10%, not gradual.
- **By timeframe:** the ≥10% single-bar edge peaks at 4h (+17.3pp), then 1h
  (+14.9pp), 12h (+13.3pp), 1d (+7.3pp), 15m (+6.9pp). The 15m mean (+7.57%)
  is the largest but its hit rate is the lowest of the group — a few enormous
  bounces, not a reliable rate.
- **By drop speed (crash vs slide, ≥3% over 4 bars, P(up4) / mean):**
  15m crash 54.9%/+0.28% vs slide 54.9%/+0.18% (tie); 1h crash 52.5%/+0.15% vs
  slide 50.2%/−0.03%; 4h crash 51.3%/+0.21% vs slide 47.9%/−0.19%;
  12h crash 50.9%/+0.33% vs slide 52.1%/+0.24% (n=1,604, noisy); 1d crash
  45.4%/+0.13% vs slide 61.0%/+2.87% (n=292, noisy). Net: single-bar crashes
  bounce slightly more than slow slides on 1h/4h; no clean speed effect elsewhere.
- **By volume:** mostly uninformative for single-bar drops — a crash bar is
  high-volume by construction, so the low-volume bucket is empty (n=0 for
  drop10_w1 on 15m/1h/4h/12h). For 4-bar drops, high-volume drops bounce a
  little more on 15m/1h/4h/12h (e.g. 4h drop3_w4: high 50.7%/+0.23% vs low
  48.4%/−0.15%; 12h drop3_w4: high 53.1%/+0.76% vs low 48.8%/−0.03%), but the
  pattern reverses on 1d. Weak, inconsistent — volume does not separate the
  bounce.
- **By coin (strongest cell, 4h drop10_w1, n≥5 per coin):** per-coin n is tiny
  (5–29), so rankings are noise-dominated. Top: AR 5/5, ENS 6/6, ALGO 5/5,
  RSR 8/9, DUSK 7/8. Bottom: AWE 1/5, ASTER 1/5, WIN 2/8, XVS 2/6,
  1MBABYDOGE 3/8. The largest-n coins: SYN 18/26 (69.2%, mean +6.64%),
  BANANAS31 14/29 (48.3%, mean −4.01%), GPS 11/25 (44.0%, mean −1.24%),
  PNUT 11/22 (50.0%), PORTAL 10/22 (45.5%). No coin dominates; the pooled edge
  is broad, not a single-coin artefact — but no coin is individually proven
  either (best large-n coin is SYN at n=26).
- **By window:** single-bar (w1) ≥10% ≫ 4-bar ≥10% ≫ 24-bar ≥10%. Slow
  24-bar drops on 1d *continue* (P(up4) 42.5% vs base 44.8%, mean −0.72%).

## Mirror image — sharp rises and pullbacks

Rises pull back in sign but far less in magnitude than drops bounce. Best mirror
cell: 1h single bar up ≥10%: n=764, P(down next 4 bars)=60.6% vs base 52.2%
(+8.4pp), mean next-4-bar return −1.14%. 4h rise10_w1: n=1,417, P(down4)=59.1%
vs 52.4% (+6.8pp) but mean next-4-bar return is **+0.24%** (positive — the
pullback is frequent but small, while a few further moonshots dominate the mean).
15m rise10_w4: P(down4)=59.5%, mean −0.41%. Small rises (2–3%) pull back only
+1–3pp over base. Asymmetry: downside crashes mean-revert ~+5% on 4h; upside
spikes mean-revert ~−1% at best. The bounce is a downside phenomenon.

## Trade check — strongest cell (4h, single bar −10%, hold 4 bars, 1x)

n=664 trades, mean gross +4.96%/trade, **mean net after 0.15% round-trip fees
+4.81%/trade**, gross win rate 64.9%, net win rate (return > 0.15% fee) 64.2%.
**It survives fees easily — fees are 3% of the mean gain.** Caveats that matter
more than fees: (1) execution is assumed at the close of the crash bar with zero
slippage — a −10% 4h bar is exactly when slippage and spread are worst;
(2) events cluster in market crashes, so the 664 trades are far from
independent (effective n is much smaller; the naive z ≈ 8.9 overstates
confidence); (3) the edge decays in the last 30% of the sample (+5.80% →
+1.82% mean); (4) frequency is low — 664 events / 26 months / 100 coins ≈
0.25 signals per coin per month; (5) only 35% of bounces recover half the drop,
so most wins are partial rebounds, and the mean is carried by a fat right tail.
No stop-loss was modelled; a stop would cut both the tail wins and the
further-crash losses.

## One-line verdict

Sharp drops do bounce — but only violent single-bar crashes (≥10%, best on 4h),
where the bounce is large (+4.96% mean, 64.9% hit rate, net +4.81% after fees)
yet fading in the recent window; ordinary 2–5% drops and slow slides barely
bounce at all.
