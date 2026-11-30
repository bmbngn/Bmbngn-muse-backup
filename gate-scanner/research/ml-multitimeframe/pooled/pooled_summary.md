# Pooled multi-timeframe ML — uniform recomputation (6 coins)

One protocol applied identically to every coin and to the pooled frame, so the headline table is apples-to-apples. **PRIMARY = chronological forward check** (train first 70% of the timeline, test last 30%). Shuffled 5-fold OOF is SECONDARY and labelled inflated throughout: rows t/t+1 share 23/24h of the forward window and h4 features are constant over 4h blocks, so random folds leak near-duplicates across the boundary (per-coin shuffled dir24 bests 0.748–0.769 collapse to 0.518–0.552 chronologically).

Models: LogReg C=1.0 on StandardScaler; HGB max_depth=3, max_iter=200, lr=0.1, **random_state=0** (workers left it unset — see the jitter finding in §5). CIs: Wilson 95% (acc), Hanley–McNeil 95% (AUC). Single test window (Apr–Nov 2026); CIs are within-window and understate regime uncertainty.

## 1. Verification — what the files actually contain

| coin | n | first → last (UTC) | last-ts verdict | nulls | dup ts |
|---|---|---|---|---|---|
| pepe | 18794 | 2024-10-01 04:00 → 2026-11-25 00:00 | **CLEAN (1h-long tail, genuine labels)** | 0 | 0 |
| sol | 18836 | 2024-10-01 04:00 → 2026-11-24 23:00 | **CLEAN** | 0 | 0 |
| link | 18860 | 2024-10-01 04:00 → 2026-11-25 23:00 | **BUGGY (contradicts its own summary)** | 24 | 0 |
| btc | 18861 | 2024-10-01 04:00 → 2026-11-26 00:00 | **BUGGY (contradicts its own summary)** | 24 | 0 |
| eth | 18837 | 2024-10-01 03:00 → 2026-11-24 23:00 | **CLEAN** | 0 | 0 |
| bnb | 18836 | 2024-10-01 04:00 → 2026-11-24 23:00 | **CLEAN** | 0 | 0 |

Common window (inner join on timestamp): **n = 18793**, 2024-10-01 04:00:00+00:00 → 2026-11-24 23:00:00+00:00 UTC, 785 distinct days. All six files carry the fixed 27 features (m15_/h1_/h4_ × mom6, mom24, rsi14, pctb, atr_ratio, dist_ma, vol_ratio, vol_regime, ret1), zero duplicate timestamps.

**Label-bug verdicts (the headline finding of the verification):**
- **LINK — BUGGY, 24 rows.** Ends 2026-11-25 23:00 UTC; the final 24 rows (2026-11-25 00:00–23:00) have `ret24 = NaN` but `dir24 = big_up = big_down = 0` — fabricated 'down' labels from the boolean-comparison bug. Its summary claims a clean window ending 2026-11-24 23:00 with n = 18,860, but the file's n = 18,860 *includes* the 24 fabricated rows. Worker numbers were computed on the buggy frame (24/18,860 = 0.13% of rows, 24/5,658 = 0.42% of its chrono test window).
- **BTC — BUGGY, 24 rows.** Ends 2026-11-26 00:00 UTC. The row at 2026-11-25 00:00 is genuine (ret24 = +0.0105; BTC raw 1h extends to the 2026-11-26 00:00 close), but the final 24 rows (2026-11-25 01:00 → 2026-11-26 00:00) have `ret24 = NaN` with all three labels forced to 0. Its summary likewise claims the last 24h were dropped; the file says otherwise. Same effect size as LINK (0.13% of rows, 0.42% of test).
- **PEPE — CLEAN, but 1h long.** Ends 2026-11-25 00:00 UTC with zero NaN `ret24` anywhere; the last row carries a genuine ret24 = +0.0087, dir24 = 1. No fabricated labels. The 1 extra row drops out in the join.
- **SOL / ETH / BNB — CLEAN.** End 2026-11-24 23:00 UTC, zero nulls. (ETH and BNB were fixed by their workers, as briefed.)
- **PEPE gap (separate discrepancy):** the PEPE frame lacks 43 hourly rows 2026-08-16 07:00 → 2026-08-19 10:00 UTC (scattered hours) that all five other coins have — consistent with its summary note that 173 infinite `m15_vol_regime` values were set to NaN and dropped. Those 43 timestamps drop out of every coin in the inner join (0.23% of rows, in the test window). ETH also starts one hour earlier (2024-10-01 03:00); that row drops out too.
- **Effect size of the bug where present:** 24 rows of ~18,850 (0.13%), all at the series end, all forced label 0. It cannot move any AUC by more than ~0.005 — but LINK's and BTC's worker numbers (and their 'clean' claims) are technically computed on buggy frames. The uniform recomputation below excludes all fabricated rows via the inner join.

## 2. Headline table — chronological forward check (PRIMARY)

Per-coin n = 18,793 on the common window; train 13,155 (2024-10-01 04:00 → 2026-04-02 06:00 UTC), test 5,638 (2026-04-02 07:00 → 2026-11-24 23:00 UTC).

### PEPE — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **all|hgb** | 0.531 | 0.537 [0.522, 0.552] | 0.535 | h4|hgb 0.528 | all|hgb 0.537 |
| big_up | **h4|hgb** | 0.800 | 0.569 [0.549, 0.588] | 0.818 | h4|hgb 0.569 | h1+h4|hgb 0.561 |
| big_down | **m15|hgb** | 0.806 | 0.593 [0.574, 0.612] | 0.806 | m15|hgb 0.593 | m15+h1|hgb 0.573 |
Best hit rate (dir24 model, chrono test): h4|hgb pooled 0.203 (+1.46pp vs blended base 0.188)
Best shuffled-OOF (SECONDARY, inflated): dir24 h4|hgb AUC 0.749, big_up h4|hgb AUC 0.784, big_down h4|hgb AUC 0.767

### SOL — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **m15+h1|hgb** | 0.512 | 0.518 [0.503, 0.533] | 0.510 | h1|hgb 0.518 | m15+h1|hgb 0.518 |
| big_up | **h1+h4|logreg** | 0.882 | 0.638 [0.614, 0.662] | 0.882 | h1|logreg 0.596 | h1+h4|logreg 0.638 |
| big_down | **m15|hgb** | 0.862 | 0.561 [0.539, 0.583] | 0.862 | m15|hgb 0.561 | all|hgb 0.559 |
Best hit rate (dir24 model, chrono test): h1+h4|logreg pooled 0.143 (+1.50pp vs blended base 0.128)
Best shuffled-OOF (SECONDARY, inflated): dir24 h4|hgb AUC 0.752, big_up h1+h4|hgb AUC 0.795, big_down h4|hgb AUC 0.795

### LINK — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **h4|hgb** | 0.540 | 0.552 [0.537, 0.567] | 0.506 | h4|hgb 0.552 | h1+h4|hgb 0.546 |
| big_up | **h4|logreg** | 0.857 | 0.564 [0.542, 0.586] | 0.857 | h4|logreg 0.564 | m15+h4|logreg 0.553 |
| big_down | **h1+h4|hgb** | 0.840 | 0.596 [0.574, 0.617] | 0.849 | m15|hgb 0.591 | h1+h4|hgb 0.596 |
Best hit rate (dir24 model, chrono test): all|hgb pooled 0.169 (+2.24pp vs blended base 0.147)
Best shuffled-OOF (SECONDARY, inflated): dir24 h4|hgb AUC 0.769, big_up h4|hgb AUC 0.791, big_down h4|hgb AUC 0.800

### BTC — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **m15|hgb** | 0.530 | 0.549 [0.534, 0.564] | 0.505 | m15|hgb 0.549 | all|hgb 0.529 |
| big_up | **m15|hgb** | 0.943 | 0.593 [0.559, 0.626] | 0.943 | m15|hgb 0.593 | m15+h4|hgb 0.550 |
| big_down | **m15+h4|logreg** | 0.942 | 0.656 [0.623, 0.689] | 0.942 | h4|logreg 0.642 | m15+h4|logreg 0.656 |
Best hit rate (dir24 model, chrono test): all|hgb pooled 0.062 (+0.43pp vs blended base 0.058)
Best shuffled-OOF (SECONDARY, inflated): dir24 h4|hgb AUC 0.752, big_up h1+h4|hgb AUC 0.882, big_down h4|hgb AUC 0.873

### ETH — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **all|logreg** | 0.537 | 0.547 [0.532, 0.562] | 0.502 | m15|hgb 0.540 | all|logreg 0.547 |
| big_up | **all|logreg** | 0.915 | 0.614 [0.586, 0.641] | 0.913 | h1|hgb 0.612 | all|logreg 0.614 |
| big_down | **m15|hgb** | 0.892 | 0.575 [0.550, 0.600] | 0.892 | m15|hgb 0.575 | h1+h4|hgb 0.568 |
Best hit rate (dir24 model, chrono test): all|logreg pooled 0.107 (+0.93pp vs blended base 0.097)
Best shuffled-OOF (SECONDARY, inflated): dir24 h1+h4|hgb AUC 0.748, big_up h4|hgb AUC 0.839, big_down h4|hgb AUC 0.809

### BNB — best chronological cell per target (test n=5638)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **h4|logreg** | 0.536 | 0.538 [0.523, 0.553] | 0.521 | h4|logreg 0.538 | m15+h1|logreg 0.536 |
| big_up | **h1|logreg** | 0.949 | 0.656 [0.621, 0.692] | 0.949 | h1|logreg 0.656 | m15+h1|logreg 0.634 |
| big_down | **h4|logreg** | 0.935 | 0.695 [0.664, 0.726] | 0.935 | h4|logreg 0.695 | h1+h4|logreg 0.693 |
Best hit rate (dir24 model, chrono test): h4|logreg pooled 0.060 (+0.23pp vs blended base 0.058)
Best shuffled-OOF (SECONDARY, inflated): dir24 h1+h4|hgb AUC 0.753, big_up h4|hgb AUC 0.849, big_down h1+h4|hgb AUC 0.855

### POOLED — best chronological cell per target (test n=33828)
| target | best (set, model) | acc | AUC [95% CI] | test baseline | best single | best combined |
|---|---|---|---|---|---|---|
| dir24 | **h1+h4|hgb** | 0.538 | 0.548 [0.542, 0.554] | 0.504 | h4|hgb 0.539 | h1+h4|hgb 0.548 |
| big_up | **m15+h1|hgb** | 0.893 | 0.644 [0.634, 0.655] | 0.893 | m15|hgb 0.627 | m15+h1|hgb 0.644 |
| big_down | **m15|hgb** | 0.881 | 0.663 [0.654, 0.673] | 0.881 | m15|hgb 0.663 | all|hgb 0.653 |
Best hit rate (dir24 model, chrono test): h1+h4|hgb pooled 0.124 (+1.17pp vs blended base 0.113)
Best shuffled-OOF (SECONDARY, inflated): dir24 h1+h4|hgb AUC 0.650, big_up h1+h4|hgb AUC 0.731, big_down h1+h4|hgb AUC 0.726

Pooled: n = 112,758 rows (6 × 18,793), train 78,930, test 33,828, split by time exactly as per-coin. **Effective independent n is ~785 days (~549 train / ~237 test)** — rows across coins at the same timestamp share the market regime, so pooled row-n overstates independent information and pooled CIs are too narrow (lower bounds only). Pooled shuffled OOF has an extra leak on top of the temporal one: same-timestamp rows from different coins can land in different folds.

## 3. The four answers

### (i) Does any feature set beat the 1h-only baseline out-of-sample?

| coin | best combined (dir24 AUC) | h1-only best AUC | gap | best absolute dir24 AUC |
|---|---|---|---|---|
| pepe | all|hgb 0.537 | 0.522 | +0.015 | 0.537 (all|hgb) |
| sol | m15+h1|hgb 0.518 | 0.518 | +0.001 | 0.518 (m15+h1|hgb) |
| link | h1+h4|hgb 0.546 | 0.503 | +0.043 | 0.552 (h4|hgb) |
| btc | all|hgb 0.529 | 0.497 | +0.033 | 0.549 (m15|hgb) |
| eth | all|logreg 0.547 | 0.522 | +0.025 | 0.547 (all|logreg) |
| bnb | m15+h1|logreg 0.536 | 0.538 | -0.001 | 0.538 (h4|logreg) |
| pooled | h1+h4|hgb 0.548 | 0.520 | +0.029 | 0.548 (h1+h4|hgb) |

**Answer: no, not meaningfully.** No meaningful beat anywhere. Nominal combined-vs-h1 gaps on dir24 are +0.043 (LINK), +0.032 (BTC), +0.029 (pooled), +0.025 (ETH), +0.015 (PEPE), +0.001 (SOL), -0.001 (BNB) — and every best absolute AUC is 0.518-0.552, i.e. barely above chance. The gaps are driven by h1-only sitting AT or BELOW chance (0.47-0.54) rather than combined sets succeeding; no combined set reaches a usable level on any coin.

### (ii) Does multi-timeframe beat the best single timeframe?

| coin | best combined − best single (dir24 AUC) | best combined | best single |
|---|---|---|---|
| pepe | +0.009 | all|hgb | h4|hgb |
| sol | +0.001 | m15+h1|hgb | h1|hgb |
| link | -0.006 | h1+h4|hgb | h4|hgb |
| btc | -0.020 | all|hgb | m15|hgb |
| eth | +0.007 | all|logreg | m15|hgb |
| bnb | -0.002 | m15+h1|logreg | h4|logreg |
| pooled | +0.009 | h1+h4|hgb | h4|hgb |

**Answer: no.** No. On dir24 the best combined set beats the best single timeframe by +0.009 (PEPE), +0.001 (SOL), -0.006 (LINK), -0.020 (BTC), +0.007 (ETH), -0.002 (BNB), +0.009 (pooled) — all inside noise (HGB seed jitter alone is +/-0.02-0.03). On big_up/big_down the largest combined-vs-single gaps are also <=+0.017 (pooled big_up +0.017; per-coin best +0.014 BTC big_down). Multi-timeframe does not beat the best single timeframe anywhere.

### (iii) Does PEPE (meme) behave differently?

**Answer: no.** PEPE does NOT behave differently in any way that matters. Its dir24 best AUC 0.537 ranks 5th of 6 (LINK 0.552, BTC 0.549, ETH 0.547, BNB 0.538, PEPE 0.537, SOL 0.518) — mid-pack, not higher. Its big_up best 0.569 and big_down best 0.593 are also mid/low. Its best sets (dir24 all|HGB, big_up h4|HGB, big_down m15|HGB) are the same HGB-led mix as the other coins; no distinct best timeframe. What IS different is volatility: PEPE big_up 22.0% / big_down 26.0% base rates vs BTC 7.8%/7.1% — so its hit-rate base is higher (test blended 18.8% vs BTC 5.8%), but its best hit-rate lift over base (+1.46pp) is ordinary (others +0.23 to +2.24pp). Higher volatility, same unpredictability.

| coin | dir24 best AUC | big_up best AUC | big_down best AUC | big_up base | big_down base |
|---|---|---|---|---|---|
| pepe | 0.537 (all|hgb) | 0.569 (h4|hgb) | 0.593 (m15|hgb) | 22.0% | 26.0% |
| sol | 0.518 (m15+h1|hgb) | 0.638 (h1+h4|logreg) | 0.561 (m15|hgb) | 18.1% | 19.2% |
| link | 0.552 (h4|hgb) | 0.564 (h4|logreg) | 0.596 (h1+h4|hgb) | 19.9% | 20.7% |
| btc | 0.549 (m15|hgb) | 0.593 (m15|hgb) | 0.656 (m15+h4|logreg) | 7.8% | 7.1% |
| eth | 0.547 (all|logreg) | 0.614 (all|logreg) | 0.575 (m15|hgb) | 14.3% | 15.1% |
| bnb | 0.538 (h4|logreg) | 0.656 (h1|logreg) | 0.695 (h4|logreg) | 8.4% | 8.7% |

### (iv) Pooled across coins, same three questions

**Answer:** Pooled, the same three answers: (i) combined beats h1-only nominally (dir24 h1+h4|HGB 0.548 vs h1|HGB 0.520, +0.029) but only because h1-only is at chance; (ii) combined beats the best single TF by +0.009 (dir24), +0.017 (big_up), -0.010 (big_down) — noise; (iii) the pooled model does not find a PEPE-like subgroup edge — within-coin AUCs of the pooled dir24 model are 0.515-0.586, same band as the per-coin models. Pooled dir24 best AUC 0.548 [0.542, 0.554] is still ~chance.

- Pooled dir24 best: **h1+h4|HGB, acc 0.538, AUC 0.548 [0.542, 0.554]**, test baseline 0.504. Pooled big_up best: **m15+h1|HGB, AUC 0.644 [0.634, 0.655]**, acc 0.893 = baseline. Pooled big_down best: **m15|HGB, AUC 0.663 [0.654, 0.673]**, acc 0.881 = baseline.
- Pooled best hit-rate lift: **+1.17pp** (h1+h4|HGB, 12.44% vs 11.27% blended base). Per-coin best lifts: PEPE +1.46pp, SOL +1.50pp, LINK +2.24pp, BTC +0.43pp, ETH +0.93pp, BNB +0.23pp — all from the best-of-14-cells pick on one test window, and none of them turns the direction model into a big-move picker.

## 4. Big_down ranking signal — reconciled

| coin | best LogReg big_down AUC [95% CI] | best HGB big_down AUC | LogReg range (7 cells) |
|---|---|---|---|
| pepe | m15|logreg 0.576 [0.557, 0.595] | m15|hgb 0.593 | 0.520–0.576 |
| sol | h4|logreg 0.517 [0.495, 0.539] | m15|hgb 0.561 | 0.472–0.517 |
| link | h1+h4|logreg 0.519 [0.497, 0.540] | h1+h4|hgb 0.596 | 0.498–0.519 |
| btc | m15+h4|logreg 0.656 [0.623, 0.689] | m15|hgb 0.624 | 0.594–0.656 |
| eth | m15+h1|logreg 0.553 [0.528, 0.578] | m15|hgb 0.575 | 0.515–0.553 |
| bnb | h4|logreg 0.695 [0.664, 0.726] | m15|hgb 0.650 | 0.554–0.695 |

The BTC/BNB downside signal is REAL but COIN-SPECIFIC and RANKING-ONLY. Per-coin LogReg big_down: BTC best 0.656 [0.623, 0.689] (all 7 LogReg cells 0.594-0.656), BNB best 0.695 [0.664, 0.726] — CIs far above 0.5, LogReg is deterministic (no seed jitter), and the signal survives the chronological split. But it does NOT generalize: the other four coins' best LogReg big_down AUCs are 0.517-0.576, and the pooled LogReg big_down best is only 0.559. The pooled HGB 0.663 is NOT that signal: a coin-base-rate-only predictor (no features at all) already scores 0.629 pooled, and the pooled HGB model's mean within-coin AUC is 0.622 — i.e. ~0.04 of the pooled 0.663 is composition (PEPE's 26% down-rate vs BTC's 7%). And it does NOT beat base on HIT RATE: the best pooled hit-rate lift is +1.17pp (12.44% vs 11.27% blended base); at the 0.5 threshold the big-move models predict the majority class almost always (accuracy = baseline 0.88 on big_down, 0.89 on big_up), so ranking signal does not convert into a usable classifier or a direction model that picks big moves.

Composition diagnostic (pooled model scored within each coin, test window):

| pooled model | pooled AUC | mean within-coin AUC | coin-base-rate-only AUC (no features) |
|---|---|---|---|
| big_down|m15|hgb | 0.663 | 0.622 | 0.629 |
| big_down|m15+h4|logreg | 0.550 | 0.574 | 0.629 |
| big_up|m15+h1|hgb | 0.644 | 0.589 | 0.636 |
| dir24|h1+h4|hgb | 0.548 | 0.547 | 0.518 |

Per-coin test AUCs of the pooled big_down m15|HGB model: PEPE 0.581, SOL 0.605, LINK 0.604, BTC 0.649, ETH 0.597, BNB 0.694 — the pooled model does reproduce the BTC/BNB downside ranking within-coin, but its pooled 0.663 is flattered by ~0.04 of composition.

## 5. Cross-check vs the six workers' reported numbers

| coin | cells compared | mean \|ΔAUC\| | max \|ΔAUC\| | >0.02 | >0.03 |
|---|---|---|---|---|---|
| pepe | 24 | 0.0038 | 0.0186 | 0 | 0 |
| sol | 42 | 0.0068 | 0.0293 | 4 | 0 |
| link | 42 | 0.0057 | 0.0199 | 0 | 0 |
| btc | 42 | 0.0082 | 0.0328 | 8 | 1 |
| eth | 42 | 0.0065 | 0.0212 | 2 | 0 |
| bnb | 42 | 0.0101 | 0.0471 | 7 | 4 |

234 chrono cells compared (PEPE 24 — its worker ran the chrono check on only 4 of 7 sets; the other five coins 42 each). Mean |ΔAUC| 0.004-0.010 per coin; no LogReg cell diverges by more than 0.021. Every larger divergence is an HGB cell, and the BNB probe proves the cause: HistGradientBoosting with unset random_state (auto early stopping on a random 10% validation split) swings 0.486-0.540 AUC on one fixed cell (BNB big_up h1|HGB, 8 seeds). The workers' '±0.001-0.01 HGB jitter' notes understate it — on weak big-move cells the jitter band is ~±0.02-0.03. No material unexplained discrepancy: no worker conclusion changes. Two caveats: (1) PEPE's worker never ran chrono on m15 / m15+h4 / h1+h4 — its reported best chrono big_down 0.577 (m15+h1|HGB) misses the uniform best m15|HGB 0.593; (2) LINK's and BTC's worker numbers were computed on frames containing the 24 fabricated-label rows (0.13% of rows, all in the chrono test window) — effect on any AUC is <0.005, but their summaries incorrectly claim the frames were clean.

Worst cells per coin (all HGB — the jitter model):
- **pepe**: dir24 h4|hgb worker 0.547 vs recomputed 0.528 (Δ -0.019); big_down all|hgb worker 0.545 vs recomputed 0.563 (Δ +0.017); big_down h1|hgb worker 0.542 vs recomputed 0.556 (Δ +0.013)
- **sol**: big_down all|hgb worker 0.529 vs recomputed 0.559 (Δ +0.029); big_down m15+h1|hgb worker 0.502 vs recomputed 0.528 (Δ +0.026); big_up m15+h4|hgb worker 0.535 vs recomputed 0.512 (Δ -0.023)
- **link**: big_down m15+h4|hgb worker 0.615 vs recomputed 0.595 (Δ -0.020); big_up all|hgb worker 0.555 vs recomputed 0.535 (Δ -0.019); big_down m15+h1|hgb worker 0.565 vs recomputed 0.548 (Δ -0.018)
- **btc**: big_up all|hgb worker 0.564 vs recomputed 0.531 (Δ -0.033); big_down m15+h4|hgb worker 0.603 vs recomputed 0.575 (Δ -0.028); dir24 m15|hgb worker 0.523 vs recomputed 0.549 (Δ +0.026)
- **eth**: big_down m15+h4|hgb worker 0.568 vs recomputed 0.547 (Δ -0.021); big_up h4|hgb worker 0.554 vs recomputed 0.534 (Δ -0.021); big_up all|hgb worker 0.607 vs recomputed 0.588 (Δ -0.019)
- **bnb**: big_up h1|hgb worker 0.488 vs recomputed 0.535 (Δ +0.047); big_up m15|hgb worker 0.523 vs recomputed 0.564 (Δ +0.040); big_up h4|hgb worker 0.486 vs recomputed 0.519 (Δ +0.033)

## 6. Bottom line

- 24h direction from these 27 features: **no usable edge on any coin, and none pooled** (best honest AUCs 0.518–0.552 per coin, 0.548 pooled).
- Multi-timeframe does not beat the best single timeframe anywhere (all gaps ≤ +0.009 on dir24; ≤ +0.017 on any target).
- PEPE is not more predictable than the majors — only more volatile.
- The one surviving signal is **downside ranking on BTC/BNB (LogReg big_down 0.656 / 0.695, deterministic, CI far above 0.5)** — coin-specific, ranking-only, and it does not beat base on hit rate. It is a follow-up candidate (second window / threshold work), not a trade.
- No scanner changes proposed. Proposals only, per brief.

## Files

- `pooled_results.json` — this report in structured form (verification, common window, full per-coin × set × model × target chrono + shuffled tables, hit rates, four answers, big_down reconciliation, cross-check)
- `pooled_results_raw.json` — raw uniform-recomputation output
- `verification.json` — Step 1 verification table
- `crosscheck_workers.json` — worker-vs-recomputed cell diffs (234 cells)
- `pooled_composition.json` — pooled composition diagnostic
- `verify_files.py`, `recompute_uniform.py`, `crosscheck_and_diag.py`, `probe_bnb_hgb_jitter.py`, `build_outputs.py` — scripts
- `checkpoints/chrono_{coin,pooled}.json` — per-dataset checkpoints
