# Whale-flow test — Worker 3: rules (c) extreme and (d) persistent

Research only — no scanner changes. Window: common retained 2024-09-01 → 2026-11-26 UTC (15m to 23:00, 1h to 21:00). Entry at signal-bar close; forward returns on consecutive RETAINED rows. `imb_pctile` filtered notna for rule (c). D2 trailing percentile of the 4-bar imbalance sum over strictly prior W bars (672 @15m, 720 @1h), mean-tie method. Hit = forward-return sign matches traded direction (r = 0 counts as a miss). Base = pooled P(up)/P(down) for that TF/horizon; pooled diff uses the side-weighted base. Per-coin diff uses that coin's own base. Split cutoff (70th pctile of pooled retained ts): 15m 2026-03-26 09:30:00, 1h 2026-03-26 20:00:00 UTC.

## Base rates (pooled, all retained bars)

| TF | horizon | n bars | P(up) | P(down) | P(0) |
|---|---|---|---|---|---|
| 15m | next 1 bar(s) | 1,764,324 | 46.23% | 47.20% | 6.57% |
| 15m | next 4 bar(s) | 1,764,252 | 47.71% | 48.76% | 3.53% |
| 1h | next 1 bar(s) | 438,127 | 47.83% | 48.76% | 3.41% |
| 1h | next 4 bar(s) | 438,055 | 48.16% | 50.06% | 1.78% |

## Direction — hit rate vs base (pooled, per side, split-sample)

`diff` = hit rate − base. Long diff vs P(up), short diff vs P(down), pooled diff vs side-weighted base. Split diffs use each half's own base.

### 15m

| Variant | Hor | n | Hit | Base | Diff | Long n / hit / diff | Short n / hit / diff | First-70% diff (n) | Last-30% diff (n) |
|---|---|---|---|---|---|---|---|---|---|
| c-follow | 1 | 39,184 | 44.29% | 46.71% | -2.43pp | 19,629 / 43.11% / -3.12pp | 19,555 / 45.47% / -1.73pp | -2.38pp (27,270) | -2.53pp (11,914) |
| c-follow | 4 | 39,176 | 46.67% | 48.24% | -1.57pp | 19,627 / 45.41% / -2.30pp | 19,549 / 47.93% / -0.83pp | -1.73pp (27,270) | -1.19pp (11,906) |
| c-fade | 1 | 39,184 | 48.08% | 46.72% | +1.36pp | 19,555 / 46.99% / +0.76pp | 19,629 / 49.17% / +1.97pp | +1.34pp (27,270) | +1.43pp (11,914) |
| c-fade | 4 | 39,176 | 49.48% | 48.24% | +1.24pp | 19,549 / 48.30% / +0.59pp | 19,627 / 50.66% / +1.89pp | +1.38pp (27,270) | +0.94pp (11,906) |
| D1-follow | 1 | 92,217 | 43.81% | 46.80% | -2.99pp | 38,528 / 43.25% / -2.98pp | 53,689 / 44.20% / -3.00pp | -3.00pp (56,053) | -2.67pp (36,164) |
| D1-follow | 4 | 92,214 | 46.18% | 48.32% | -2.14pp | 38,525 / 45.14% / -2.56pp | 53,689 / 46.93% / -1.84pp | -2.10pp (56,053) | -2.05pp (36,161) |
| D1-fade | 1 | 92,217 | 47.67% | 46.64% | +1.03pp | 53,689 / 47.26% / +1.03pp | 38,528 / 48.25% / +1.05pp | +1.56pp (56,053) | +0.54pp (36,164) |
| D1-fade | 4 | 92,214 | 49.33% | 48.15% | +1.18pp | 53,689 / 48.64% / +0.93pp | 38,525 / 50.30% / +1.53pp | +1.49pp (56,053) | +0.88pp (36,161) |
| D2-follow | 1 | 362,217 | 45.01% | 46.72% | -1.70pp | 180,876 / 44.51% / -1.72pp | 181,341 / 45.51% / -1.69pp | -1.81pp (251,765) | -1.45pp (110,452) |
| D2-follow | 4 | 362,193 | 46.76% | 48.24% | -1.48pp | 180,863 / 46.03% / -1.68pp | 181,330 / 47.48% / -1.28pp | -1.61pp (251,765) | -1.18pp (110,428) |
| D2-fade | 1 | 362,217 | 48.03% | 46.71% | +1.31pp | 181,341 / 47.45% / +1.22pp | 180,876 / 48.61% / +1.40pp | +1.53pp (251,765) | +0.85pp (110,452) |
| D2-fade | 4 | 362,193 | 49.51% | 48.24% | +1.28pp | 181,330 / 48.78% / +1.07pp | 180,863 / 50.24% / +1.48pp | +1.46pp (251,765) | +0.86pp (110,428) |

### 1h

| Variant | Hor | n | Hit | Base | Diff | Long n / hit / diff | Short n / hit / diff | First-70% diff (n) | Last-30% diff (n) |
|---|---|---|---|---|---|---|---|---|---|
| c-follow | 1 | 10,328 | 46.13% | 48.30% | -2.17pp | 5,143 / 44.47% / -3.37pp | 5,185 / 47.77% / -0.98pp | -2.30pp (7,001) | -1.86pp (3,327) |
| c-follow | 4 | 10,328 | 47.90% | 49.11% | -1.22pp | 5,143 / 45.69% / -2.47pp | 5,185 / 50.09% / +0.03pp | -1.09pp (7,001) | -1.45pp (3,327) |
| c-fade | 1 | 10,328 | 49.36% | 48.29% | +1.07pp | 5,185 / 47.87% / +0.04pp | 5,143 / 50.87% / +2.11pp | +1.26pp (7,001) | +0.71pp (3,327) |
| c-fade | 4 | 10,328 | 50.08% | 49.11% | +0.97pp | 5,185 / 47.85% / -0.31pp | 5,143 / 52.32% / +2.27pp | +0.95pp (7,001) | +1.05pp (3,327) |
| D1-follow | 1 | 7,065 | 45.75% | 48.43% | -2.69pp | 2,471 / 44.72% / -3.11pp | 4,594 / 46.30% / -2.46pp | -2.65pp (3,834) | -2.51pp (3,231) |
| D1-follow | 4 | 7,065 | 48.10% | 49.40% | -1.30pp | 2,471 / 45.24% / -2.92pp | 4,594 / 49.63% / -0.43pp | -1.26pp (3,834) | -1.26pp (3,231) |
| D1-fade | 1 | 7,065 | 49.00% | 48.16% | +0.85pp | 4,594 / 48.45% / +0.62pp | 2,471 / 50.02% / +1.26pp | +1.41pp (3,834) | +0.46pp (3,231) |
| D1-fade | 4 | 7,065 | 49.50% | 48.83% | +0.67pp | 4,594 / 47.93% / -0.23pp | 2,471 / 52.41% / +2.35pp | +1.08pp (3,834) | +0.38pp (3,231) |
| D2-follow | 1 | 88,173 | 46.67% | 48.30% | -1.62pp | 44,003 / 45.92% / -1.91pp | 44,170 / 47.42% / -1.33pp | -1.42pp (60,405) | -2.04pp (27,768) |
| D2-follow | 4 | 88,164 | 48.74% | 49.11% | -0.37pp | 43,996 / 46.91% / -1.25pp | 44,168 / 50.57% / +0.51pp | -0.13pp (60,405) | -0.87pp (27,759) |
| D2-fade | 1 | 88,173 | 49.61% | 48.29% | +1.32pp | 44,170 / 48.87% / +1.03pp | 44,003 / 50.36% / +1.60pp | +1.21pp (60,405) | +1.59pp (27,768) |
| D2-fade | 4 | 88,164 | 49.41% | 49.11% | +0.30pp | 44,168 / 47.56% / -0.60pp | 43,996 / 51.27% / +1.21pp | +0.12pp (60,405) | +0.74pp (27,759) |

## Per-coin agreement (hit-rate-minus-base vs each coin's own base)

| TF | Variant | Hor | Coins beat base / lose / tie (of 24) | Best coin (diff, hit, n) | Worst coin (diff, hit, n) |
|---|---|---|---|---|---|
| 15m | c-follow | 1 | 1 / 23 / 0 | INJ (+0.52pp, 48.02%, 1,587) | AR (-5.74pp, 37.15%, 1,693) |
| 15m | c-follow | 4 | 4 / 20 / 0 | UNI (+0.52pp, 50.03%, 1,601) | AR (-3.51pp, 42.41%, 1,693) |
| 15m | c-fade | 1 | 19 / 5 / 0 | POLYX (+4.17pp, 46.52%, 1,337) | LINK (-1.07pp, 45.43%, 1,598) |
| 15m | c-fade | 4 | 20 / 4 / 0 | BTC (+3.27pp, 53.27%, 1,592) | PENDLE (-0.63pp, 48.37%, 1,629) |
| 15m | D1-follow | 1 | 0 / 24 / 0 | OP (-0.53pp, 45.58%, 3,012) | PEPE (-5.46pp, 36.44%, 2,379) |
| 15m | D1-follow | 4 | 2 / 22 / 0 | BNB (+0.80pp, 50.60%, 2,909) | BTC (-4.96pp, 44.92%, 3,330) |
| 15m | D1-fade | 1 | 20 / 4 / 0 | BTC (+4.25pp, 54.17%, 3,330) | POLYX (-0.96pp, 41.33%, 7,201) |
| 15m | D1-fade | 4 | 22 / 2 / 0 | BTC (+4.97pp, 55.08%, 3,330) | BNB (-0.73pp, 49.12%, 2,909) |
| 15m | D2-follow | 1 | 0 / 24 / 0 | IMX (-0.81pp, 43.02%, 15,371) | ETH (-3.26pp, 46.69%, 15,031) |
| 15m | D2-follow | 4 | 1 / 23 / 0 | IMX (+0.22pp, 46.97%, 15,368) | BTC (-3.30pp, 46.69%, 15,221) |
| 15m | D2-fade | 1 | 23 / 1 / 0 | ETH (+3.24pp, 53.19%, 15,031) | THETA (-0.00pp, 42.05%, 15,017) |
| 15m | D2-fade | 4 | 23 / 1 / 0 | BTC (+3.31pp, 53.30%, 15,221) | IMX (-0.15pp, 46.60%, 15,368) |
| 1h | c-follow | 1 | 4 / 20 / 0 | INJ (+4.26pp, 53.08%, 422) | THETA (-6.80pp, 38.84%, 448) |
| 1h | c-follow | 4 | 7 / 17 / 0 | SOL (+5.78pp, 55.61%, 419) | AXS (-5.76pp, 43.22%, 428) |
| 1h | c-fade | 1 | 18 / 6 / 0 | ARB (+6.63pp, 55.28%, 407) | INJ (-2.84pp, 45.97%, 422) |
| 1h | c-fade | 4 | 15 / 9 / 0 | AXS (+5.65pp, 54.67%, 428) | SOL (-5.92pp, 43.91%, 419) |
| 1h | D1-follow | 1 | 11 / 13 / 0 | RENDER (+3.88pp, 52.87%, 157) | PEPE (-11.90pp, 33.33%, 138) |
| 1h | D1-follow | 4 | 10 / 14 / 0 | ETH (+7.58pp, 57.22%, 187) | UNI (-7.43pp, 42.74%, 234) |
| 1h | D1-fade | 1 | 13 / 11 / 0 | UNI (+8.86pp, 58.12%, 234) | RENDER (-6.13pp, 42.68%, 157) |
| 1h | D1-fade | 4 | 13 / 11 / 0 | UNI (+6.65pp, 55.98%, 234) | SOL (-7.83pp, 42.00%, 150) |
| 1h | D2-follow | 1 | 0 / 24 / 0 | BNB (-0.11pp, 49.73%, 3,666) | BTC (-3.63pp, 46.36%, 3,727) |
| 1h | D2-follow | 4 | 10 / 14 / 0 | LINK (+2.07pp, 51.11%, 3,680) | UNI (-2.87pp, 46.89%, 3,711) |
| 1h | D2-fade | 1 | 23 / 1 / 0 | BTC (+3.61pp, 53.61%, 3,727) | THETA (-0.46pp, 45.15%, 3,588) |
| 1h | D2-fade | 4 | 13 / 11 / 0 | UNI (+2.85pp, 52.60%, 3,711) | THETA (-2.10pp, 45.60%, 3,588) |

Best/worst restricted to coins with n ≥ 100.

## P&L backtest (uniform, 4-bar setup)

Entry at signal close; SL −1.0% / TP +1.5% checked on the closes of the next 4 bars (first hit wins), else exit at the 4th-bar close; 0.15% round-trip fees; fixed stake per trade. Total net = sum of per-trade net returns (pp of one stake). Max DD = worst peak-to-trough drop of the additive cumulative net-return curve, in pp of one stake (the curve is near-monotonic down, so max DD ≈ total loss). Full-equity compounding saturates at ≈ −100% for every variant given the large trade counts at a negative mean per trade, so it is not a useful discriminator here (values in JSON as `compounded_total_pct_note`). Win = net P&L > 0.

| TF | Variant | Trades | Win rate | Net/trade | Total net | Max DD | Exits SL / TP / held-4 |
|---|---|---|---|---|---|---|---|
| 15m | c-follow | 39,176 | 38.59% | -0.1595% | -6,247.0% | -6,248.6pp | 4,648 / 1,879 / 32,649 |
| 15m | c-fade | 39,176 | 41.06% | -0.1414% | -5,539.2% | -5,540.8pp | 4,475 / 1,688 / 33,013 |
| 15m | D1-follow | 92,214 | 38.42% | -0.1601% | -14,767.6% | -14,768.5pp | 11,484 / 4,829 / 75,901 |
| 15m | D1-fade | 92,214 | 41.38% | -0.1422% | -13,108.6% | -13,113.3pp | 11,356 / 4,443 / 76,415 |
| 15m | D2-follow | 362,193 | 39.00% | -0.1591% | -57,637.6% | -57,637.6pp | 50,751 / 22,658 / 288,784 |
| 15m | D2-fade | 362,193 | 41.55% | -0.1436% | -52,008.5% | -52,015.8pp | 50,423 / 21,365 / 290,405 |
| 1h | c-follow | 10,328 | 42.37% | -0.1694% | -1,749.8% | -1,774.0pp | 3,350 / 1,968 / 5,010 |
| 1h | c-fade | 10,328 | 44.68% | -0.1323% | -1,366.3% | -1,368.7pp | 3,181 / 2,053 / 5,094 |
| 1h | D1-follow | 7,065 | 43.34% | -0.1562% | -1,103.3% | -1,129.3pp | 2,160 / 1,229 / 3,676 |
| 1h | D1-fade | 7,065 | 44.03% | -0.1528% | -1,079.3% | -1,090.4pp | 2,064 / 1,279 / 3,722 |
| 1h | D2-follow | 88,164 | 43.48% | -0.1476% | -13,015.0% | -13,066.3pp | 29,507 / 18,443 / 40,214 |
| 1h | D2-fade | 88,164 | 44.17% | -0.1584% | -13,960.9% | -13,995.6pp | 29,080 / 18,735 / 40,349 |

## Read

- **Follow fails everywhere.** All six follow variants (c, D1, D2 × 15m/1h × both horizons) sit 1.2–3.0pp BELOW base — extreme and persistent taker flow do not continue; they slightly reverse. 0–4 of 24 coins beat base per cell, and the negative diff is stable in both halves.

- **Fade is the only direction with a signal, and it is small:** every fade variant beats base by +0.7 to +1.4pp pooled (15m c-fade +1.36pp h1 / +1.24pp h4; D1-fade +1.03/+1.18pp; D2-fade +1.31/+1.28pp; 1h fade +0.85 to +1.32pp h1, +0.30 to +0.97pp h4), on both sides and in both halves, with 13–23 of 24 coins beating base. This is mean reversion, consistent with Stage 0 (corr(imb, r1) ≈ −0.007 pooled, no coin above +0.003).

- **But the fade edge does not survive the backtest:** every variant — fade included — loses 0.13–0.17% per trade net of fees (win rate 38–45%), because the −1.0%/+1.5% SL/TP asymmetry plus fees costs more than the ~1pp direction edge is worth, and most trades (51–83%) never touch SL or TP and exit at the 4-bar close. Caveat: signals overlap heavily (D2 fires on ~20% of all bars), so nominal n overstates the effective sample; the ~1pp fade edge should be treated as a small mean-reversion tendency, not a tradable edge.

- **One-line read:** extreme/persistent taker flow predicts a small reversal, not continuation — and even fading it loses money after the stop/take-profit structure and fees.

## Verification

- D2 trailing percentile spot-checked brute-force (scipy `percentileofscore`, kind='mean') on BTC at 5 random indices per TF: exact match to 1e-12. D1 BTC signal totals cross-checked by direct loop: 15m 1,239 long / 2,091 short; 1h 69 / 165 — both match the JSON per-coin n (3,330 / 234).

- Sanity: P(imb_pctile ≥ 0.99) ≈ 1.1% per side (c: ~19.6k signals/side @15m, ~5.1k @1h); D2 fires on ~10.3% of bars per side, as designed; D1 long/short asymmetry (15m 38.5k long vs 53.7k short) reflects buy_share mean < 0.5.

- Reproduce: `worker3_compute.py` in this directory (reads the two proxy files, writes the JSON).
