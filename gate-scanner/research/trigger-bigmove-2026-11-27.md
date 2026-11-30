# Trigger × big move: when 3–4 conditions align, does a big move follow?

**Date:** 2026-11-27. **Data:** Binance 15m klines, BTC/ETH/BNB, 16 Sep 2024 – 25 Nov 2026, 76,896 bars per coin (aligned grid, common UTC stamps). **Question (user's):** if a set of things happens (a, b, c…) in one direction, does price have a higher chance of a BIG move in that direction over the next 1–2 hours or up to 24 hours — so instead of scanning a fixed 200 coins, we scan for coins fulfilling the set?

**Direct answer: NO, not with any trigger that fires often enough to scan on.** The best (trigger, direction) pair with a reportable sample is T11 continuation — fresh anchor + bias SHORT + bearish pattern, SHORT: P(24h ≥3% down) = 11.0% on holdout vs a 7.9% base (+3.1pp), EV 0.52% — and the base rate sits inside its confidence interval, so even that is not significant. Every trigger with a bigger-looking edge has n = 9–39 on holdout, or stopped firing entirely. The trigger-scan idea is **not supported** by this data.

## Fixed definitions (written before testing)

- **20 triggers**, each a conjunction of 3–4 conditions from the combo-30 atomic pool (patterns, sweep, IFVG, %B, RSI, vol regime, volume spike, fresh anchor, monthly bias, 4h break, SMA200, mom-reversal, prior-day move, NR7), all aligned in ONE direction; 10 LONG + 10 SHORT. Trigger list with justifications in §Trigger list.
- **Event grid:** aligned 15m bars. **Dedupe:** after a trigger fires for a coin, the next 96 bars (24h) are skipped for that coin+trigger, so outcome windows never overlap. (Combo-30 did not dedupe; here n is honest — with a 96-bar gap, distinct coin-days = n.) Raw fire counts (no dedupe) are reported separately as scan frequency.
- **Outcomes per event** (from the trigger bar's close): directional return r_dir = C[i+h]/C[i]−1 for LONG, −(C[i+h]/C[i]−1) for SHORT, at horizons 1h (4 bars), 2h (8), 24h (96). P(r_dir ≥ thr) for thr = 2%, 3%, 5%; mean and median r_dir. **Primary headline: 24h ≥3%. Secondary: 2h ≥2%.**
- **Two arms per trigger (user refinement):** continuation (big move in the trigger's direction) AND reversal (big move in the opposite direction), same events, one code path. The "best trigger" is the best (trigger, direction) pair by holdout EV.
- **Expected value:** EV = P(24h ≥3% in that direction | trigger) × mean move among the big moves (conditional mean), on the HOLDOUT. That product is the expected directional payoff attributable to big moves. The alternative product P × mean-over-all-events is also reported (EV_alt) — it is near zero everywhere (best +0.22%), because the mean move over all events is ~±0.2–1.0%.
- **Split:** first 70% of bars = discovery, last 30% = holdout (split 2026-03-30 16:45 UTC). **n≥100 per period cell** to headline a rate; smaller cells are shown with n and flagged insufficient.
- **Base rates:** same quantities unconditionally over all VALID bars, per direction / horizon / threshold / period. A trigger "works" only if it beats its own-direction base on the HOLDOUT.

## Base rates (unconditional, VALID bars)

Pooled (n = 229,800 bar-coins):

| Horizon | ≥2% LONG | ≥2% SHORT | ≥3% LONG | ≥3% SHORT | ≥5% LONG | ≥5% SHORT |
|---|---|---|---|---|---|---|
| 1h | 0.6% | 0.7% | 0.2% | 0.2% | 0.0% | 0.0% |
| 2h | 1.5% | 1.7% | 0.5% | 0.5% | 0.1% | 0.1% |
| 24h | 17.3% | 17.8% | 10.3% | 10.3% | 4.0% | 3.8% |

Holdout bases are lower (quieter regime, Mar–Nov 2026): 24h ≥3% LONG 6.7%, SHORT 7.9%; 24h ≥2% LONG 12.5%, SHORT 15.5%; 2h ≥2% LONG 1.0%, SHORT 0.9%; 1h ≥2% LONG 0.3%, SHORT 0.3%. Pooled 24h either-direction ≥3% = 20.5%, exactly matching the big-move batch — the base computation cross-checks.

Two facts that frame everything: a ≥2% move in ONE hour happens 0.6–0.7% of the time unconditionally — the 1–2h big-move idea starts from a near-zero base. And the holdout period is quieter than discovery, so discovery rates flatter every trigger.

## Ranking: all 40 (trigger, direction) pairs by holdout EV (n≥100 only)

Only 4 of the 40 pairs have holdout n≥100. The rest cannot be ranked — their EVs are shown in the per-trigger table with n.

| Rank | Pair | Effective direction | Holdout EV | P(24h≥3%) holdout | Base | Lift | Cond-mean big | Mean 24h | n |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **T11_cont** | SHORT | **0.52%** | 11.0% [6.6, 17.9] | 7.9% | +3.1pp | 4.68% | +0.17% | 118 |
| 2 | T01_rev | SHORT | 0.38% | 6.8% [3.8, 11.7] | 7.9% | −1.1pp | 5.56% | +0.30% | 162 |
| 3 | T11_rev | LONG | 0.30% | 6.8% [3.5, 12.8] | 6.7% | +0.0pp | 4.41% | −0.17% | 118 |
| 4 | T01_cont | LONG | 0.29% | 6.2% [3.4, 11.0] | 6.7% | −0.6pp | 4.67% | −0.30% | 162 |

**Best pair: T11 continuation** — fresh anchor (N≤24h) + monthly bias SHORT + bearish pattern (shooting star / hanging man after uptrend), trading SHORT. Discovery 14.7% (n=68), holdout 11.0% (13/118, CI [6.6, 17.9]), pooled 12.4%. The +3.1pp lift over base is the largest among reportable pairs — but the base (7.9%) lies inside the interval, so it is **not statistically significant**. Its EV of 0.52% per trigger event is small in absolute terms, and the median 24h move is −0.22%: the typical event loses a little; the EV comes from the rare big moves (13 of 118). T01_rev and T01_cont are below their bases; T11_rev is exactly at base. None of the four is a signal.

## Per-trigger table (both arms; P(24h ≥3%) disc / hold / pool, EV holdout, mean 24h holdout)

n is deduped events per period (disc / hold / pool). Cells with holdout n<100 are insufficient — shown, not headlined. Freq = raw bars where the conjunction holds, per coin per month.

| Trigger | Direction | Freq /coin/mo | CONT P(24h≥3%) d/h/p (n) | CONT EVh | REV P(24h≥3%) d/h/p (n) | REV EVh |
|---|---|---|---|---|---|---|
| T01 fresh anchor + bias LONG + pattern | LONG | 17.57 | 9.5 / 6.2 / 7.2 (74/162/236) | 0.29% | 16.2 / 6.8 / 9.7 | 0.38% |
| T02 sweep low + HTF low + hot vol | LONG | 18.75 | 20.9 / 16.0 / 20.2 (163/25/188) | 0.65% | 12.3 / 20.0 / 13.3 | 1.07% |
| T03 mom-rev + RSI<30 + hot vol | LONG | 18.38 | 24.8 / 0.0 / 21.4 (161/26/187) | — | 14.3 / 15.4 / 14.4 | 0.73% |
| T04 pattern + %B<0.05 + vol spike | LONG | 1.10 | 20.3 / 100.0 / 23.0 (59/2/61) | 4.15%† | 5.1 / 0.0 / 4.9 | — |
| T05 break up + sweep low + RSI<30 | LONG | 0.22 | 25.0 / 0.0 / 18.2 (8/3/11) | — | 12.5 / 0.0 / 9.1 | — |
| T06 prior-day ≤−3% + hot vol + pattern | LONG | 12.38 | 20.7 / 8.7 / 19.0 (135/23/158) | 0.32% | 21.5 / 17.4 / 20.9 | 0.74% |
| T07 sweep low + fresh anchor + hot vol | LONG | 4.06 | 18.2 / 2.4 / 9.5 (33/41/74) | 0.07% | 30.3 / 9.8 / 18.9 | 0.50% |
| T08 fresh anchor + bias LONG + RSI<30 | LONG | 4.10 | 12.5 / 10.9 / 11.4 (24/55/79) | 0.45% | 25.0 / 10.9 / 15.2 | 0.54% |
| T09 NR7 + pattern + hot vol | LONG | 2.47 | 20.0 / — / 20.0 (45/0/45) | — | 17.8 / — / 17.8 | — |
| T10 pattern + SMA200 + hot vol + climax vol | LONG | 1.89 | 13.5 / 7.7 / 12.8 (96/13/109) | 0.43% | 19.8 / 7.7 / 18.3 | 0.27% |
| T11 fresh anchor + bias SHORT + pattern | SHORT | 9.22 | 14.7 / 11.0 / 12.4 (68/118/186) | 0.52% | 2.9 / 6.8 / 5.4 | 0.30% |
| T12 sweep high + HTF high + hot vol | SHORT | 19.90 | 15.1 / 0.0 / 13.0 (139/23/162) | — | 11.5 / 13.0 / 11.7 | 0.70% |
| T13 mom-rev + RSI>70 + hot vol | SHORT | 18.04 | 15.1 / 26.9 / 17.0 (139/26/165) | 1.26% | 13.7 / 15.4 / 13.9 | 0.81% |
| T14 pattern + %B>0.95 + vol spike | SHORT | 0.99 | 21.4 / — / 21.4 (56/0/56) | — | 16.1 / — / 16.1 | — |
| T15 break down + sweep high + RSI>70 | SHORT | 0.15 | 0.0 / 0.0 / 0.0 (5/5/10) | — | 0.0 / 0.0 / 0.0 | — |
| T16 prior-day ≥+3% + hot vol + pattern | SHORT | 5.39 | 15.0 / 4.8 / 13.2 (100/21/121) | 0.26% | 16.0 / 19.0 / 16.5 | 0.95% |
| T17 sweep high + fresh anchor + hot vol | SHORT | 3.11 | 22.6 / 17.9 / 20.0 (31/39/70) | 0.85% | 3.2 / 7.7 / 5.7 | 0.31% |
| T18 fresh anchor + bias SHORT + RSI>70 | SHORT | 2.74 | 3.8 / 5.6 / 4.8 (26/36/62) | 0.35% | 11.5 / 11.1 / 11.3 | 0.43% |
| T19 NR7 + pattern + hot vol | SHORT | 1.48 | 24.3 / 0.0 / 23.7 (37/1/38) | — | 13.5 / 0.0 / 13.2 | — |
| T20 pattern + below SMA200 + hot vol + climax vol | SHORT | 1.36 | 24.7 / 22.2 / 24.4 (81/9/90) | 1.05% | 14.8 / 0.0 / 13.3 | — |

† T04 continuation holdout "100.0%" is 2 of 2 events — pure noise, listed only so it is not mistaken for a finding.

Small-n candidates worth watching (not trading): **T13 continuation** (mom-reversal SHORT, 26.9% holdout, n=26, CI [13.7, 46.1], EV 1.26%, mean 24h +0.61%) and **T17 continuation** (sweep + fresh anchor SHORT, 17.9% holdout, n=39, CI [9.0, 32.7], EV 0.85%, mean 24h +1.02%, and the only small-n candidate whose discovery rate 22.6% is close to its holdout rate). Both need a bigger sample — on alts, or a longer window — before they mean anything. **T02 reversal** (20.0%, n=25, EV 1.07%) and **T16 reversal** (19.0%, n=21, EV 0.95%) are the same story on the reversal side.

## Discovery collapses (the holdout kills most triggers)

Continuation-arm P(24h ≥3%), discovery → holdout: T03 24.8% → 0.0% (n=26), T12 15.1% → 0.0% (n=23), T07 18.2% → 2.4%, T16 15.0% → 4.8%, T06 20.7% → 8.7%, T02 20.9% → 16.0%. Only T13 went the other way (15.1% → 26.9%, n=26) and T11 held roughly (14.7% → 11.0%). The pattern is the same as every prior batch: discovery rates flatter triggers that do not survive fresh data — partly regime (holdout base is lower), mostly no real edge.

## Reversal beats continuation — but only at small n

On holdout P(24h ≥3%), the reversal arm beats the continuation arm for 8 of 20 triggers (T01, T02, T03, T06, T07, T12, T16, T18); continuation wins for 5 (T04, T11, T13, T17, T20); 2 tie (T08, T10); 3 are 0–0 (T05, T15, T19); 2 have no holdout events (T09, T14). This is the same direction as the earlier findings (momentum reverses; the scanner's own logic leans wrong on direction — combo-30 H11 45.1%, H13 48.1%) — but every reversal win sits at holdout n = 21–55, so none is claimable. It is a hint for where to look next, not a rule.

## The 1–2 hour arm: no trigger produces fast big moves

Base P(≥2% in a fixed direction): 1h 0.6–0.7%, 2h 1.5–1.7%. Among pairs with holdout n≥100, the best 2h ≥2% cells are 0.0–0.8% and 1h ≥2% cells are all 0.0%. The largest 2h numbers anywhere are 12.0% (T02 cont, n=25), 11.5% (T03 cont, n=26), 11.1% (T20 cont, n=9) — all tiny-n. A ≥2% move in 1–2 hours is a tail event, and no 3–4 condition set in this pool lifts it measurably. The user's 1–2h window does not work on majors; the 24h window is the only one with enough base rate to test.

## Frequency and the scan design

Raw firing frequency (bars where the conjunction holds, per coin per month): frequent triggers T12 19.9, T02 18.8, T03 18.4, T13 18.0, T01 17.6, T06 12.4, T11 9.2 — but deduped to ~2–3 usable events per coin per month each, and none of them beats base on holdout. Rare triggers T05 0.22, T15 0.15, T04 1.10, T14 0.99, T20 1.36, T19 1.48 fire less than ~1.5× per coin per month; **T09 and T14 had ZERO holdout events** — they simply stopped firing after March 2026. A scan built on rare triggers would sit idle for months; a scan built on frequent ones would trade noise. No trigger is both frequent AND ahead of base on holdout — that is why the trigger-scan idea is not supported on this data.

## Trigger list (conditions, direction, justification)

Definitions are the combo-30 atomic conditions verbatim (15m patterns with trend filter; 15m RSI(14); Bollinger %B(20,2σ); prior-20 swing sweep with close back inside; IFVG; HTF = within 0.5% of 4h swing high/low from last 12 completed 4h candles; FRESH = monthly-anchor age N ≤ 24h, scanner rule; BIAS = monthly bias agrees with side; BRK = 4h structure break vs previous 6 4h candles; VOLREG = mean |1h return| last 24h in top quartile of discovery distribution; VOLSPIKE = prior completed UTC day's volume in top decile; SMA200 on 15m closes; MOMREV = 24h return in top/bottom discovery decile, faded; DAY3 = |prior UTC day return| ≥ 3%; NR7 = prior day narrowest range of last 7).

| ID | Direction | Conditions | Why test it |
|---|---|---|---|
| T01 | LONG | FRESH + BIAS_U + bullish pattern | scanner logic + fresh anchor |
| T02 | LONG | sweep low (12-bar) + HTF low + hot vol | sweep+HTF best single part (54.0%); hot vol = magnitude |
| T03 | LONG | mom-reversal + RSI<30 + hot vol | top-decile momentum reverses |
| T04 | LONG | pattern + %B<0.05 + volume spike | pattern+%B+near-level was most robust combo |
| T05 | LONG | 4h break up + sweep low + RSI<30 | break + sweep-against fade |
| T06 | LONG | prior day ≤−3% + hot vol + pattern | after −3% day, fade needs the pattern |
| T07 | LONG | sweep low + fresh anchor + hot vol | combo-30 H29 (42.1% holdout race) |
| T08 | LONG | fresh anchor + bias LONG + RSI<30 | fresh anchor + exhaustion in bias direction |
| T09 | LONG | NR7 + pattern + hot vol | NR7 alone marks quiet — pattern+vol is the test |
| T10 | LONG | pattern + above SMA200 + hot vol + climax vol | H26 was best holdout race (45.1%) |
| T11 | SHORT | FRESH + BIAS_B + bearish pattern | mirror of T01, short side |
| T12 | SHORT | sweep high + HTF high + hot vol | mirror of T02 |
| T13 | SHORT | mom-reversal + RSI>70 + hot vol | mirror of T03 |
| T14 | SHORT | pattern + %B>0.95 + volume spike | mirror of T04 |
| T15 | SHORT | 4h break down + sweep high + RSI>70 | mirror of T05 |
| T16 | SHORT | prior day ≥+3% + hot vol + pattern | mirror of T06 |
| T17 | SHORT | sweep high + fresh anchor + hot vol | mirror of T07 |
| T18 | SHORT | fresh anchor + bias SHORT + RSI>70 | mirror of T08 |
| T19 | SHORT | NR7 + pattern + hot vol | mirror of T09 |
| T20 | SHORT | pattern + below SMA200 + hot vol + climax vol | mirror of T10 |

## Limits (honest)

- **Majors-only** (BTC/ETH/BNB). Live setups come almost entirely from alts; a trigger that fails here could work on alts, and the trigger-scan idea is most plausible on alts — this batch cannot test that (no alt data downloaded).
- **No ML read in the triggers** (per brief — pattern/indicator conditions only). The ML-150 training runs separately on the sweep points.
- **Holdout is one regime** (Mar–Nov 2026, quieter: 24h ≥3% base 6.7/7.9% vs 10.3% pooled). Discovery/holdout differences mix regime change with true overfitting.
- **Deduped n is small.** Only T01 and T11 reach n≥100 on holdout; 16 of 40 arms have holdout n ≤ 26. Wilson CIs are shown; with overlapping 24h windows removed by dedupe, the remaining events are near-independent (≥24h apart per coin), so the CIs are honest, unlike combo-30's.
- **15m vs 1h choices:** patterns/sweeps/IFVG are 15m-native (combo-30 definitions); RSI/%B/mom are 15m-native too. The scanner's own RSI is 1h. A 1h-native version of the same triggers could differ slightly.
- **EV is not trading P&L.** It is the expected big-move payoff per trigger event, gross of fees/spread/slippage and without a stop-loss. A real trade would pay the full adverse move when the big move goes the other way.

## Cross-check: ML-150 training (separate batch, same day)

A parallel ML batch trained logreg / random forest / gradient boosting + a nested-CV weight search on the 150 sweep points (full components) plus the 50 re-run (n=200), to find any learnable combination of the scanner's features. **Verdict: none beats the current score out-of-sample.** Best n=150 RandomForest 59.3% acc, AUC 0.594 — the same model falls to AUC 0.491 (below chance) on n=200; best n=200 HistGradientBoosting 54.5% acc, AUC 0.551, vs a 57.3% majority-class baseline. The confidence score's own top-decile win rate (60% on both sets) beats every model's top decile. And the overfit gap is the whole story: gradient boosting fits training data at 90.0% acc / 0.959 AUC in-sample and collapses to 57.3% / 0.572 out-of-sample. That batch and this one agree: on majors, with these features, there is no learnable trigger or combination that separates winners from losers above noise. Full file: `~/workspace/gate-scanner/research/ml-150-2026-11-27.md`.

## Files

- Report: `~/workspace/gate-scanner/research/trigger-bigmove-2026-11-27.md` (this file)
- Stage 1 (features + continuation arm): `~/workspace/gate-scanner/research/trigger-bigmove/trigger.py`, `trigger_results.json`, `trigger_run.log`
- Stage 2 (both arms + EV ranking): `~/workspace/gate-scanner/research/trigger-bigmove/analyze_two_arm.py`, `two_arm_results.json`
- Base feature engine reused from `~/workspace/gate-scanner/research/combo30/combo30.py` (definitions identical to combo-30)

No scanner changes made — proposals only, as instructed.
