# Informed ML re-run on the 100-coin dataset — Part A

Date: 2026-11-28. Coordinator + 3 workers (A1 bounce, A2 tail/heterogeneity, A3 combinations/new signals). This run is INFORMED, unlike the blank-slate runs: it read all prior reports, including `blank-slate-ml-100coin-2026-11-28.md`, `blank-slate-3-strategies-2026-11-28.md`, `blank-slate-challenge-2026-11-28.md`, `phase8-funding-basis-2026-11-28.md`, `volume-only-2026-11-28.md`, `whale-flow-2026-11-28.md`, and `synthesis-2026-11-28.md`, plus `~/MEMORY.md`. Every finding below states what it used and what it tested.

## Method and data

- Universe: 100 coins (24 originals + 76 new), Binance klines in `~/workspace/gate-scanner/research/data/`, 15m/1h/4h/12h (12h resampled from 1h), Sep 2024 – 25 Nov 2026. 12 validation coins on disk (DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR) were used only as genuinely held-out coins in Q2.
- Technical notes (verified, same as the blank-slate run): timestamps normalised (÷1000 when ≥10¹⁴, µs→ms); HOT 4h has one duplicate row (deduped); directories are `_klines15`, not `_klines15m`; listing-date starts recorded per coin and are not gaps.
- Harness rules throughout: chronological splits only (never shuffled CV), walk-forward/purged evaluation, AUC and net-of-fees performance (0.15% round-trip), n≥100 to report a rate, no lookahead. The harness bar is purged AUC > 0.53 AND net DSR > 0 (DSR posterior > 0.95 used as the strong bar in A3's trade tests).

## Q1 — Does the downside/crash bounce generalise? (Worker A1)

Yes — bigger and faster drops bounce more, at every timeframe up to 12h; it dies at 1d/3d; and it has faded to a smaller positive edge in the recent window.

**Strongest cells (P(up next 4 bars), single-bar drops unless noted):**

| Cell | n | P(up next 4) | Base | Mean next-4 return | P(recover ≥50%) |
|---|---|---|---|---|---|
| 15m ≥15% w1 | 115 | 86.1% | 47.6% | +23.69% | — |
| 4h ≥15% w1 | 209 | 80.9% | 47.6% | +9.19% | 36.8% |
| 12h ≥20% w1 | 110 | 79.1% | 46.8% | +9.84% | — |
| 1d ≥20% w1 | 157 | 77.1% | 44.8% | +8.81% | 35.7% |
| 1h ≥15% w4 | 859 | 70.0% | 47.6% | +3.47% | — |
| 4h ≥10% w1 | 664 | 64.9% | 47.6% | +4.96% | 35.2% |
| 12h ≥10% w1 | 1,299 | 60.1% | 46.8% | +3.29% | — |

The pattern is monotone in drop size and strongest for single-bar crashes at every timeframe ≤12h. Small drops (2–5%) and 24-bar slides barely bounce. The bounce dies at 1d for multi-bar drops (42–43% vs 44.8% base — continuation) and entirely at 3d (every cell at/below base 43.0%). The 15m ≥15% cell is the largest number in the grid but the least fillable (small n, violent bars).

**Is the fade real? Yes in magnitude, partial in rate, regime-shaped not a smooth decay.** 4h ≥10%: first 70% 68.5%/+6.52% → last 30% 56.5%/+1.34% (independent of worker 3's cut, which gave 67.6%→55.0%); calendar halves 70.2%/+9.12% → 60.5%/+1.49%. Rolling 6-month windows: ~75%/+11% early, a dead pocket Mar–Oct 2025 (37.7%/44.4%, small n), recovery to 62–68% through Apr 2026, then 51–60% in 2026. Recent 6 months (25 May – 25 Nov 2026): n=127, 60.6%, Wilson 95% CI [51.9%, 68.7%], mean +2.53% — still above the 47.6% base, but the CI overstates precision (events cluster). 12h ≥10% showed no fade on halves (57.5%→63.0%) but collapsed to 47.6% in the last 6 months. Sizing must use the recent mean (+1.5–2.5%), not the +4.96% headline.

**The concurrency problem is solved — by taking the later legs, not the first.** Mechanism sharpened: first legs (0 prior signals in 16h) average −0.50% (n=266); 1–5 priors +8.68% (n=380, P(up) 76.3%); cluster rank 5+ +9.93% (n=319). The 5-concurrent cap takes ranks 0–4 (mean ≈ −0.3%) and blocks rank 5+.

| Regime (4h ≥10% w1, 1% sizing, hold 4 bars) | Final capital | Max DD | Trades | Win rate | Mean net/trade |
|---|---|---|---|---|---|
| (c) Later-legs-only (≥1 prior in 16h), no cap | **$13.6564** | −0.90% | 371 | 77.1% | +8.93% |
| (a) No cap, 1% | $13.4151 | −2.49% | 616 | 64.8% | +5.08% |
| (b2) Queue, ranks 1–2 (distinct timestamps) | $11.95 | — | 276 | 73.9% | — |
| (b4) Queue, ranks ≥3 | $11.46 | — | 102 | 85.3% | +14.31% |
| (d) Scale-in | $13.44 | — | — | — | — |
| Reference: blank-slate S1 (5-cap) | $10.2507 | −6.76% | 358 | 49.2% | +0.37% |

The first queue implementation (b) failed ($9.87) because counting signals sequentially makes "2nd/3rd" mean same-bar companions of the first leg; re-tested with distinct-timestamp clusters it works (b2/b4 above). A stop (crash low −2%) costs ~$0.07–0.16 final capital and much win rate in every variant (positions stop out then recover by bar+4), but caps the worst trade at −19.5% (from −44.1%, RIF Jul 2026) — insurance, not alpha. Kill-switch never fired.

**Mirror (sharp rises): asymmetry confirmed.** Best fade is 1h rise ≥10% (P(down next 4) 60.6%, mean only −1.12%); 4h rise ≥10% has P(down next 4) 59.1% but mean +0.24% (wins often, loses on average). At 3d, rises keep rising in mean (+1.9% to +4.8%): momentum, not reversion.

**Caveat (A1's own):** everything is in-sample on the discovery window — the later-legs rule was designed from the same buckets it is tested on. Zero-slippage fills across up to ~40 simultaneous crash positions is the least realistic assumption. A genuinely held-out test is needed before sizing above 1%.

## Q2 — Is the 9-cell tail real? (Worker A2)

**No. It collapses.** It replicates on the same data, but it is fully explained by the broad weak 3d signal plus small-n noise.

- Replication: 8 of 9 AUC cells + the PUMP rule replicate (ETH 3d 0.681/0.654 vs 0.692/0.639; PUMP 1d mean-reversion acc 0.608/0.632 vs 0.605/0.627). SFP 3d XGB fails (0.575/0.581 here vs 0.654/0.623 blank-slate — XGB seed randomness flips marginal tail cells).
- Genuinely held-out coins: 8/192 validation cells (4.2%) hit AUC ≥0.60 on both splits vs 32/1,432 (2.2%) on the 100 — the tail appears on fresh coins at a *higher* rate, and 5 of 8 are the plain 3d momentum rule. The AUC tail is generic; the tradeable accuracy tail (0 validation cells with any excess) does not exist.
- Calibration (the decisive test): a naive label-permutation null says 52 observed vs 27 expected (p≈0) — but that null kills the genuine broad weak 3d signal (pooled 3d AUC ≈0.52–0.55), so it is the wrong null. Conditioning on each family's median AUC with Hanley–McNeil SEs and the observed split correlation: **expected 36.9 vs observed 32** on the 100, and 4.2 vs 8 on validation. The tail is exactly what the broad 3d signal + n≈100 noise predicts.
- ETHFI 3d specifically: AUC 0.647/0.692, stable across test halves (0.661/0.648), not outlier-driven (dropping the 10 biggest bars → 0.628), coefficients are mean-reversion (absr1 −0.87, wick −0.78), no listing quirk (data from Sep 2024), no signal at ETHFI 1d/4h/12h — but ETH 3d LR is itself 0.681, so ETHFI rides a shared 3d factor, nothing ETHFI-specific. The middle third (Apr–Aug 2026) spikes to 0.842, which is where most of the AUC lives.
- Caveats: A2's 70/30 confirm window is nested inside its 60/40 test window, so "both splits" is weaker than blank-slate Worker 1's 50–80% window — the validation coins and the analytic calibration carry the weight. Sub-pattern worth a footnote: the 1d next-4 LR family has observed 3 vs expected 0.21 (ONDO/GNO/2Z) but 0 vs 0.0 on validation, so it does not replicate.

## Q3 — Per-coin heterogeneity: every cell above 60%, with baselines (Worker A2)

Full table: 1,156 coin×timeframe cells (best of per-coin LogReg/LGBM/XGB/rules, 60/40 and 70/30 splits). **75 raw >60%, 33 with excess >0.5pp over the majority baseline, 48 >60% on both splits, 17 >60% with excess on both splits.** On the 12 validation coins (144 cells): 3 raw >60%, **0** with any excess. The complete table (every cell with n, P(up), always-up/always-down baseline, excess) is in `informed-ml-100coin/workerA2_tail_hetero.json`.

**Top 5 cells by raw accuracy (60→70 splits):**

| Cell | Model | Acc 60→70 | n | P(up) | Majority baseline | Excess 60→70 |
|---|---|---|---|---|---|---|
| XVS 15m next-1 | per-coin LogReg | 70.0%→70.6% | 31,324 | 0.299 | 70.1% | −0.1pp → +0.0pp |
| TRUMP 3d next-4 | per-coin LogReg | 68.8%→66.7% | 80 | 0.263 | 73.8% | −5.0pp → −5.0pp |
| JST 3d next-4 | per-coin LogReg | 68.7%→80.0% | 99 | 0.828 | 82.8% | −14.1pp → −2.7pp |
| WIN 3d next-4 | momentum rule | 68.0%→65.3% | 100 | 0.580 | 58.0% | +10.0pp → −6.7pp |
| TRUMP 3d next-1 | per-coin LogReg | 67.5%→65.0% | 80 | 0.350 | 65.0% | +2.5pp → +1.7pp |

The raw-accuracy top 5 is a base-rate artefact, as in blank-slate Q4: 3 of 5 lose to always predicting the majority class. The only large-n cell with a real excess is **ASTER 12h next-4 LogReg (n=322/241, accuracy 64.9–68.3%, excess +10.4 to +12.7pp, AUC 0.64–0.74)** — the sole cell surviving all four splits and both test halves. Everything else is a single small-n 3d cell (PENDLE 1d momentum and TRX 3d momentum are the most split-stable of those, but small edges).

**Manipulation-prone vs signal coins.** Most erratic: BROCCOLI714 (lag-1 autocorrelation −0.264, highest 1h vol), SYN (2.07% extreme bars), BANANAS31, MUBARAK, PNUT. But wildness does **not** predict failure: correlations of wildness vs best AUC are −0.09 to +0.13 — wild coins fail no more than calm ones. Fails everywhere (best LR/XGB AUC ≤0.52): only AERO (0.516, ~4 months of history). Blank-slate's HYPE/SKY/WIN call does not replicate exactly under an LR/XGB-only max (HYPE 0.587, WIN 0.556, SKY 0.534) — a definitional difference; on the excess criterion all three have zero both-split cells. Signal-bearing: only ASTER 12h next-4, above.

## Q4 — Combinations: does anything beat the bar where each alone fails? (Worker A3)

No. Best combination improves on its components but does not beat the harness bar.

| Combination | Final capital | Max DD | Trades | Win rate | Mean net/trade | DSR |
|---|---|---|---|---|---|---|
| (a) Bounce + high-vol regime filter | **$10.6228** | −4.66% | 268 | 51.12% | +1.16% | 0.414 |
| (b) Bounce + volume-spike filter | $10.4155 | −5.13% | 310 | 49.35% | +0.686% | 0.280 |
| (c) Fade + bounce portfolio | $7.9779 | −21.66% | 4,967 | 53.11% | −0.219% | 0.001 |
| (d) Basis core + bounce satellite | $10.0630 | −1.38%* | — | — | — | — |
| (e) Triple agreement | $10.1457 | −0.32% | 13 | 53.85% | +5.58% | 0.892† |
| Diagnostic: uncapped bounce | $15.0501 | −4.87% | 541 | 61.37% | +4.16% | 0.935 |
| Reference: bounce alone (S1, 5-cap) | $10.2507 | −6.76% | 358 | 49.16% | +0.373% | 0.180 |

\* approximate. † 13 trades — untestable.

- (a) is the best combination: high-vol crashes bounce 67.5%/+5.53% vs low-vol 57.9%/+3.41%, and the trade test beats bounce alone by +3.7pp of return. But DSR 0.414 is far below the 0.95 bar — unproven.
- (b) beats bounce alone in the trade test, but its cell shows volume adds nothing (64.9% vs 64.7%) — the gain is cap-sampling, not signal.
- (c) loses and its kill-switch fired 23 Sep 2026: the losing fade sleeve (~4,600 trades) dominates the ≤358 bounce trades.
- (d): basis leg contributes $0.01; the satellite is the same +2.51% as S1, scaled. Blended +0.63%.
- (e): 13 trades proves nothing either way — crash bars are near-balanced in taker flow (median buy_share 0.474; only 2.1% ≤0.40).
- The diagnostic matters more than any combination: uncapped bounce ($15.0501, DSR 0.935) confirms the 5-concurrent cap — not signal combination — neutered S1. It is still below the 0.95 DSR bar. A3's engine validated by replicating Part B's S1 to the cent.

## Q5 — New signals in the 100 coins (Worker A3)

- **Category — the one real finding, reversed from hypothesis: memes bounce least (54.4% / +1.20% mean, n=169, base 46.7%) while Layer-1 bounces most (71.7% / +7.80%, n=113, base 48.4%)**, pooled 64.9%/+4.96%. Gaming/AI look large (+9.2%/+7.0%) but n=56/59 <100, not claimable. The meme-vs-L1 gap is ~17pp on hit rate (≈3σ given the ns).
- Cross-coin: BTC never fell ≥10% in a single 4h bar (worst −5.42%); the ≥5% variant is 4 events only. Reverse alt-crash→BTC: 54.1% vs BTC's own base 50.9% — weak, clustered. Untestable as stated.
- Listing-age: new coins are wilder in their first 90 days (2.08% vs 1.49% mean |bar|) and bounce less (50.6% vs 71.4% same-calendar old coins) — but bounce n=79 <100 with a calendar confound. Suggestive only.
- Funding on 100 coins: hypothesis rejected — new 76 coins pay +0.25%/yr net vs old 24 +0.54%/yr (rate-based); all-100 +0.33%/yr, 90/100 coins have a Gate perp, 10 do not. Worst: RIF −67.6%/yr.
- Breadth: hypothesis inverted — idiosyncratic crashes (breadth 1) barely bounce (51.2%/+0.54%), market-wide crashes (breadth ≥10) bounce 84.8%/+11.40% — but that bucket is 6 bars (10 Oct 2025: 86 coins; 3 Feb 2025: 71; 20 Dec 2024: 68). Artefact, not a filter.
- Follow-up candidates (not claims): the ≥15% drop cell (80.9%/+9.19%, n=209) and the L1 bounce cell (71.7%/+7.80%, n=113) are the two strongest untested cells in this work.

## Reconciliation

- A1's grid reproduces worker 3's 4h ≥10% cell exactly (n=664, 64.9%, +4.96%, net +4.81%) and its reference S1 backtest reproduces B1 exactly ($10.2507, 358 trades, 259 cap-skipped).
- A3's engine replicates Part B's S1 to the cent.
- A2's SFP 3d XGB non-replication (0.575/0.581 vs 0.654/0.623) is XGB seed randomness on a marginal tail cell — it strengthens, not weakens, the tail-collapse verdict.
- A2's nested-split caveat stands: its 70/30 confirm window sits inside its 60/40 test window, so "both splits" is weaker than blank-slate Worker 1's 50–80% window; the validation coins and the analytic calibration carry the weight of Q2.
- A3 found and fixed four bugs mid-task, documented in §6 of its report (N-b base rates computed on crash bars only; the CoinGecko category loop died on a WLD 404 leaving 69/100 categories as fallbacks — re-fetched, 98/100 now from CoinGecko; AERO funding truncated at the 1,000-record limit — repaired; Cd basis final recomputed from pooled net annualised).
- A2's runtime restarted once mid-run, killing the part-2 process before it wrote anything; reran from intact part-1 checkpoints with a faster AUC; no data was lost.

## One-line verdict

**The crash bounce generalises (bigger and faster drops bounce more, it dies at 1d/3d, and it has faded to a +1.5–2.5% recent mean) and its concurrency problem is solved by taking the later legs ($13.66 at −0.90% drawdown) — but the 9-cell tail collapses (fully explained by the broad weak 3d signal plus small-n noise; only ASTER 12h next-4 survives every check) and no combination beats the harness bar (best DSR 0.414; uncapped bounce 0.935, still below 0.95).**

## Worker outputs

- `informed-ml-100coin/workerA1_bounce.{json,md,py}` (+ `workerA1_bounce_addendum.py`) — bounce generalisation
- `informed-ml-100coin/workerA2_tail_hetero.{json,md,py}` (+ `workerA2_part2.py`, `workerA2_calibration.py`, `a2venv/`) — tail held-out + heterogeneity (complete 1,156-cell table in the JSON)
- `informed-ml-100coin/workerA3_combos_new.{json,md,py}` (+ `workerA3_funding100.py`, `funding100/`) — combinations + new signals
