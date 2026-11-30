# Book v2 — reconciled summary (pooled across 15m / 1h / 4h / 12h / 1d / 3d)

Reconciliation of the six v2 retest files. Every number below was recomputed from counts (pos / (n − ties)); stored win% values were cross-checked, not copied. All rates are fractions unless shown with a % sign.

## Pooled double-counting caveat

A pooled number sums the same market move counted at up to six resolutions (15m, 1h, 4h, 12h, 1d, 3d). Pooled n is therefore NOT six independent samples: it is a summary across resolutions, not independent evidence. A pooled edge that exists at only one timeframe, or that is driven by the high-n short timeframes, must not be read as six confirmations of one effect.

## 1. Normalization + validation

- Scale trap confirmed and normalized: 15m / 1h / 1d / 3d store win_pct / base_pct / up_pct / down_pct as fractions (0–1); 4h / 12h store them as percentages (0–100). All output files use fractions; chapter-table cells use percentages with 2 decimals.
- All six files: 100 patterns each, coins == 200, identical pattern-id sets and coin lists.
- Monotonicity violations (WITH-FULL n ≤ WITH-GATES n ≤ WITHOUT n, per pattern/TF/scope, n and n_occ): **0**.
- win% recompute violations (|stored − pos/(n−ties)| > 1e-6): **0**.
- pos vs up/down-count violations: **0**; up/down-pct recompute violations: **0**; n sanity violations: **0**.
- No-checklist patterns where WITH-GATES ≠ WITHOUT (n/pos/ties): **0** (expected 0 — gates equal without by construction for the 11 no-checklist patterns).

### B01 global WITHOUT win% — normalization proof (vs old full-window values)

| TF | v2 WITHOUT win% | old full-window | diff |
|---|---|---|---|
| 15m | 47.10% | ~47.1% | -0.0000 |
| 1h | 47.30% | ~47.3% | -0.0000 |
| 4h | 46.95% | ~47.0% | -0.0005 |
| 12h | 45.32% | ~45.3% | +0.0002 |
| 1d | 41.25% | ~41.3% | -0.0005 |
| 3d | 40.24% | ~40.2% | +0.0004 |

## 2. WITHOUT spot-check vs old full-window results

Match = |v2 WITHOUT win% − old pooled win%| ≤ 0.5pp. Old win% = stored pos_4bar where present; recomputed from counts (positives_4bar / (n_4bar − ties_4bar), else direction up/down counts) where pos_4bar is null. For NEUT patterns the compared quantity is the up% (old up_4bar vs v2 up_pct).

| TF | scope | match /100 | mismatch | no old value |
|---|---|---|---|---|
| 15m | global | 100 | 0 | 0 |
| 15m | btc | 92 | 0 | 8 |
| 1h | global | 100 | 0 | 0 |
| 1h | btc | 86 | 0 | 14 |
| 4h | global | 92 | 4 | 4 |
| 4h | btc | 80 | 3 | 17 |
| 12h | global | 93 | 1 | 6 |
| 12h | btc | 65 | 12 | 23 |
| 1d | global | 77 | 12 | 11 |
| 1d | btc | 61 | 7 | 32 |
| 3d | global | 7 | 78 | 15 |
| 3d | btc | 8 | 50 | 42 |

### Accepted causes of mismatch (v2 numbers stand — do NOT 'fix' them)

(a) **i≥24 / 20-bar contiguity start (phase-9 §1).** v2lib starts completions at i≥24 with 20-bar contiguity; the old 1d / 3d / 4h / 12h workers counted from i≥0. Small-n swings only — this is why the 1d/3d/4h/12h mismatch counts are dominated by rare patterns (B09, B14, B16, B21, S04, S11, C26, etc., mostly n<100 in the old files).

(b) **3d bucket anchor.** Old 3d is epoch-aligned (335 bars per coin); v2lib is window-anchored (334 complete buckets). Systematic 3d divergence: the 3d WITHOUT n_occ is lower in v2 for nearly every pattern (e.g. B01: old n=5,015 vs v2 n_occ=4,575), and the 3d global spot-check matches only 7/100. The big 3d swings sit on small-n patterns (old n_4bar: C05 74, C22 34, C18 115, C04 173, A21 367), so they are the anchor change (plus cause (a)) moving a handful of completions, not a different dataset.

(c) **CORRECTED OLD BUG — B14 / B16 detector leg (old 4h/12h worker wrong, v2 correct).** The old 4h/12h worker used i−4 BEARISH for Rising Three Methods (B14) and Mat Hold (B16); definitions.md says the i−4 leg is LONG(i−4) BULLISH. v2lib (worker_15m.detect, bull(c4,o4)) implements the definition correctly, so the v2 B14/B16 WITHOUT numbers SUPERSEDE the old ones. Old B14/B16 4h/12h WITHOUT win% values are wrong and must not be quoted in the book.

### Mismatching patterns (v2 win%, old win%, v2−old in pp)

- **12h btc** (12): B01 47.94% vs 48.73% (-0.79pp); C37 52.56% vs 53.16% (-0.60pp); B17 47.71% vs 49.11% (-1.40pp); C18 40.00% vs 50.00% (-10.00pp); C29 40.56% vs 41.38% (-0.82pp); A03 46.49% vs 47.10% (-0.61pp); S12 52.63% vs 51.02% (+1.61pp); C12 50.00% vs 51.56% (-1.56pp); C11 47.73% vs 48.89% (-1.16pp); C17 71.43% vs 75.00% (-3.57pp); A01 40.36% vs 41.41% (-1.05pp); A08 64.52% vs 65.62% (-1.11pp)
- **12h global** (1): C18 49.77% vs 50.38% (-0.61pp)
- **1d btc** (7): S05 50.00% vs 52.94% (-2.94pp); S07 42.42% vs 44.12% (-1.69pp); A07 33.33% vs 38.46% (-5.13pp); B17 47.06% vs 46.15% (+0.90pp); S12 46.81% vs 48.98% (-2.17pp); B13 55.56% vs 54.35% (+1.21pp); B03 40.48% vs 41.86% (-1.38pp)
- **1d global** (12): S05 56.18% vs 56.80% (-0.62pp); A07 41.78% vs 42.39% (-0.61pp); C23 44.90% vs 46.00% (-1.10pp); C18 40.69% vs 41.27% (-0.57pp); B11 44.56% vs 45.32% (-0.76pp); C13 58.18% vs 59.65% (-1.47pp); S03 68.75% vs 66.67% (+2.08pp); C24 63.64% vs 64.71% (-1.07pp); C06 51.94% vs 51.16% (+0.78pp); C12 41.40% vs 41.93% (-0.53pp); C07 57.39% vs 56.82% (+0.57pp); C05 52.31% vs 51.54% (+0.77pp)
- **3d btc** (50): C30 69.23% vs 48.39% (+20.84pp); B01 64.00% vs 46.88% (+17.13pp); C19 50.00% vs 100.00% (-50.00pp); S05 42.86% vs 40.00% (+2.86pp); S07 60.00% vs 30.00% (+30.00pp); C37 80.00% vs 61.54% (+18.46pp); A07 100.00% vs 66.67% (+33.33pp); C36 25.00% vs 100.00% (-75.00pp); S09 0.00% vs 33.33% (-33.33pp); C34 0.00% vs 25.00% (-25.00pp); B17 50.00% vs 39.13% (+10.87pp); S17 100.00% vs 66.67% (+33.33pp); B07 71.43% vs 16.67% (+54.76pp); C08 66.67% vs 60.00% (+6.67pp); C35 100.00% vs 33.33% (+66.67pp); C29 50.00% vs 52.27% (-2.27pp); C38 52.63% vs 57.14% (-4.51pp); C09 50.00% vs 100.00% (-50.00pp); C39 60.00% vs 75.00% (-15.00pp); S12 55.00% vs 42.86% (+12.14pp); A20 62.50% vs 45.45% (+17.05pp); B11 83.33% vs 50.00% (+33.33pp); A19 81.82% vs 57.14% (+24.68pp); C27 33.33% vs 66.67% (-33.33pp); A09 0.00% vs 100.00% (-100.00pp); S10 33.33% vs 100.00% (-66.67pp); C33 0.00% vs 16.67% (-16.67pp); B13 60.00% vs 58.82% (+1.18pp); B03 60.00% vs 25.00% (+35.00pp); C15 0.00% vs 100.00% (-100.00pp); B10 50.00% vs 100.00% (-50.00pp); A18 50.00% vs 0.00% (+50.00pp); C10 0.00% vs 100.00% (-100.00pp); A22 37.50% vs 60.00% (-22.50pp); B05 40.00% vs 33.33% (+6.67pp); A21 50.00% vs 100.00% (-50.00pp); C12 20.00% vs 30.00% (-10.00pp); C11 20.00% vs 37.50% (-17.50pp); C17 100.00% vs 0.00% (+100.00pp); S02 0.00% vs 100.00% (-100.00pp); A01 50.00% vs 42.86% (+7.14pp); A10 33.33% vs 75.00% (-41.67pp); B02 0.00% vs 20.00% (-20.00pp); S13 100.00% vs 0.00% (+100.00pp); C31 52.94% vs 51.61% (+1.33pp); A17 47.37% vs 29.41% (+17.96pp); S01 53.66% vs 38.71% (+14.95pp); B12 100.00% vs 66.67% (+33.33pp); C40 100.00% vs 50.00% (+50.00pp); A08 100.00% vs 50.00% (+50.00pp)
- **3d global** (78): A13 26.67% vs 30.43% (-3.77pp); A05 36.71% vs 33.33% (+3.38pp); C30 41.94% vs 43.69% (-1.75pp); B01 40.24% vs 42.53% (-2.28pp); C19 50.25% vs 48.78% (+1.47pp); S05 58.26% vs 55.14% (+3.11pp); C37 42.53% vs 50.48% (-7.95pp); A07 38.29% vs 35.04% (+3.25pp); C36 60.52% vs 63.10% (-2.58pp); S14 60.48% vs 49.83% (+10.64pp); B17 39.00% vs 44.17% (-5.18pp); S17 61.86% vs 70.03% (-8.17pp); B07 40.64% vs 39.53% (+1.11pp); C23 41.67% vs 52.63% (-10.96pp); C08 54.30% vs 65.57% (-11.27pp); A04 41.49% vs 55.97% (-14.49pp); A14 53.06% vs 62.26% (-9.20pp); C35 41.53% vs 40.02% (+1.51pp); S08 60.08% vs 63.96% (-3.88pp); C18 29.51% vs 61.74% (-32.23pp); C03 59.26% vs 51.85% (+7.41pp); C21 35.38% vs 31.15% (+4.24pp); C29 39.61% vs 38.29% (+1.31pp); C38 61.58% vs 63.88% (-2.30pp); C09 48.64% vs 35.89% (+12.75pp); C39 42.17% vs 53.44% (-11.27pp); S15 57.27% vs 49.70% (+7.57pp); A03 39.66% vs 38.14% (+1.52pp); A02 51.76% vs 63.79% (-12.03pp); C04 71.71% vs 46.20% (+25.51pp); S12 62.57% vs 64.26% (-1.69pp); C22 67.39% vs 55.88% (+11.51pp); C28 100.00% vs 75.00% (+25.00pp); A16 47.09% vs 52.23% (-5.14pp); A20 50.22% vs 41.21% (+9.01pp); B11 44.05% vs 40.88% (+3.17pp); A19 41.49% vs 42.95% (-1.46pp); C27 61.33% vs 60.07% (+1.26pp); A12 58.42% vs 57.30% (+1.12pp); C13 53.85% vs 64.29% (-10.44pp); C20 45.56% vs 38.89% (+6.67pp); B04 42.53% vs 51.66% (-9.13pp); A09 44.19% vs 42.81% (+1.38pp); S10 56.77% vs 58.64% (-1.87pp); C33 38.02% vs 42.57% (-4.55pp); B13 38.10% vs 41.02% (-2.92pp); B03 39.26% vs 36.33% (+2.93pp); C15 46.85% vs 35.06% (+11.79pp); B10 49.64% vs 54.85% (-5.22pp); A18 52.52% vs 39.83% (+12.69pp); S03 50.00% vs 75.00% (-25.00pp); C10 57.14% vs 53.72% (+3.42pp); A11 0.00% vs 33.33% (-33.33pp); A22 55.77% vs 66.71% (-10.93pp); C24 61.54% vs 40.00% (+21.54pp); C06 50.00% vs 70.27% (-20.27pp); S06 57.82% vs 61.74% (-3.92pp); B05 50.63% vs 40.98% (+9.65pp); A21 63.13% vs 40.98% (+22.15pp); C12 39.47% vs 36.75% (+2.72pp); C11 39.86% vs 37.19% (+2.67pp); C17 43.97% vs 46.15% (-2.19pp); S02 55.03% vs 70.75% (-15.73pp); A01 39.86% vs 38.39% (+1.47pp); A10 50.42% vs 53.52% (-3.10pp); B02 37.42% vs 38.88% (-1.46pp); S13 66.75% vs 73.80% (-7.05pp); C31 58.90% vs 55.43% (+3.47pp); S01 59.41% vs 58.59% (+0.82pp); B12 45.21% vs 54.27% (-9.06pp); C07 38.55% vs 45.45% (-6.90pp); C05 62.71% vs 24.32% (+38.39pp); C40 65.62% vs 70.50% (-4.87pp); B15 0.00% vs 75.00% (-75.00pp); B08 33.73% vs 38.86% (-5.12pp); B18 46.24% vs 42.65% (+3.59pp); C14 62.50% vs 16.67% (+45.83pp); A08 57.43% vs 60.86% (-3.42pp)
- **4h btc** (3): A07 50.00% vs 49.12% (+0.88pp); C34 58.97% vs 60.00% (-1.03pp); B02 50.53% vs 51.04% (-0.52pp)
- **4h global** (4): B16 42.86% vs 100.00% (-57.14pp); C03 57.80% vs 58.51% (-0.72pp); C24 51.03% vs 51.64% (-0.61pp); B19 38.89% vs 36.84% (+2.05pp)

## 3. Headline counts

Non-NEUT patterns only (95). Delta = WITH win% − WITHOUT win% (pooled global). 'Too little data' = pooled WITH n−ties < 100. 'Zero' = pooled WITH n == 0.

| Arm vs WITHOUT (pooled) | improve ≥ +2pp | worsen ≤ −2pp | too little data | zero n | judged (n−ties ≥ 100) |
|---|---|---|---|---|---|
| WITH-FULL | 1 | 5 | 6 | 3 | 86 |
| WITH-GATES | 3 | 2 | 6 | 1 | 88 |

### Per-TF counts (WITH-FULL vs WITHOUT, global, non-NEUT, full n−ties ≥ 100)

| TF | improve ≥ +2pp | worsen ≤ −2pp | thin (n−ties<100) | zero n | workers' reported | match |
|---|---|---|---|---|---|---|
| 15m | 2 | 4 | 7 | 3 | 2/4 | YES |
| 1h | 5 | 4 | 17 | 4 | 5/4 | YES |
| 4h | 13 | 4 | 15 | 9 | 13/4 | YES |
| 12h | 15 | 14 | 17 | 15 | 15/14 | YES |
| 1d | 8 | 17 | 22 | 18 | 8/17 | YES |
| 3d | 10 | 7 | 36 | 24 | 10/7 | YES |

## 4. Ranked summary — directional patterns by pooled WITH-FULL edge

Edge = pooled WITH-FULL win% − pooled base% (global scope). n = pooled n−ties. Per-TF WITH-FULL n shows where the data is thin. 'n<100, not claimable' flags pooled WITH-FULL n−ties < 100.

| Rank | Pattern | Pooled WITHOUT win% / base / n | Pooled WITH-FULL win% / base / n | Pooled WITH-GATES win% / n | Δ FULL−WITHOUT (pp) | Edge FULL−base (pp) | Per-TF WITH-FULL n (15m/1h/4h/12h/1d/3d) |
|---|---|---|---|---|---|---|---|
| 1 | C26 Bearish Side-by-Side White Lines | 60.74% / 50.95% / 163 | 61.63% / 50.95% / 86 ⚠ n<100, not claimable | 61.63% / 86 | +0.89 | +10.67 | 85/1/0/0/0/0 |
| 2 | A15 Advance Block | 57.60% / 50.95% / 125 | 60.24% / 50.95% / 83 ⚠ n<100, not claimable | 60.24% / 83 | +2.64 | +9.29 | 66/12/5/0/0/0 |
| 3 | S04 Bearish Three-Line Strike | 58.52% / 50.95% / 270 | 58.12% / 50.95% / 191 | 58.12% / 191 | -0.40 | +7.16 | 144/41/4/1/0/1 |
| 4 | C15 Matching Low | 52.28% / 49.05% / 187,827 | 54.18% / 49.05% / 60,395 | 54.10% / 63,703 | +1.89 | +5.13 | 44837/11064/2994/930/488/82 |
| 5 | A11 Homing Pigeon | 52.69% / 49.05% / 17,100 | 53.58% / 49.05% / 11,494 | 53.58% / 11,494 | +0.89 | +4.53 | 9948/1332/167/25/20/2 |
| 6 | B07 Inverted Hammer | 51.46% / 49.05% / 731,983 | 53.46% / 49.05% / 77,677 | 53.46% / 77,677 | +2.00 | +4.41 | 62121/12630/2104/548/229/45 |
| 7 | C06 Three Stars in the North | 54.50% / 50.95% / 8,826 | 55.25% / 50.95% / 5,622 | 55.25% / 5,622 | +0.75 | +4.29 | 3840/1285/385/78/28/6 |
| 8 | A16 Deliberation (Stalled) | 54.64% / 50.95% / 47,229 | 54.94% / 50.95% / 40,082 | 54.94% / 40,082 | +0.31 | +3.99 | 27275/8873/2488/869/419/158 |
| 9 | C16 Matching High | 53.73% / 50.95% / 179,555 | 54.69% / 50.95% / 57,701 | 54.74% / 60,984 | +0.96 | +3.73 | 43891/10317/2465/646/306/76 |
| 10 | S05 Hanging Man | 53.67% / 50.95% / 683,665 | 54.47% / 50.95% / 33,093 | 53.93% / 386,802 | +0.81 | +3.52 | 25604/6337/900/194/49/9 |
| 11 | B05 Bullish Harami | 51.04% / 49.05% / 273,181 | 52.41% / 49.05% / 13,863 | 51.95% / 199,315 | +1.36 | +3.36 | 9327/3152/897/265/187/35 |
| 12 | B15 Concealing Baby Swallow | 51.39% / 49.05% / 2,483 | 52.40% / 49.05% / 250 | 52.40% / 250 | +1.01 | +3.35 | 232/18/0/0/0/0 |
| 13 | A21 Bullish Doji Star | 51.39% / 49.05% / 159,689 | 52.38% / 49.05% / 112,183 | 52.38% / 112,183 | +0.98 | +3.33 | 79684/22916/6137/2064/1141/241 |
| 14 | C10 Bearish Harami Cross | 53.07% / 50.95% / 159,941 | 54.10% / 50.95% / 43,125 | 54.10% / 43,125 | +1.03 | +3.15 | 37225/5042/654/159/34/11 |
| 15 | B19 Three-Line Strike (bullish) | 51.01% / 49.05% / 396 | 52.05% / 49.05% / 317 | 52.05% / 317 | +1.04 | +3.00 | 257/40/16/3/1/0 |
| 16 | C09 Bullish Harami Cross | 51.26% / 49.05% / 167,823 | 52.03% / 49.05% / 47,590 | 52.03% / 47,590 | +0.78 | +2.99 | 40062/6203/963/256/95/11 |
| 17 | A18 Stick Sandwich | 51.23% / 49.05% / 161,935 | 51.89% / 49.05% / 95,881 | 51.89% / 95,881 | +0.66 | +2.85 | 66054/20666/5745/1943/1170/303 |
| 18 | B14 Rising Three Methods | 48.53% / 49.05% / 68 | 51.61% / 49.05% / 31 ⚠ n<100, not claimable | 51.61% / 31 | +3.08 | +2.57 | 28/2/1/0/0/0 |
| 19 | S09 Bearish Harami | 52.75% / 50.95% / 264,353 | 53.45% / 50.95% / 187,268 | 53.45% / 187,268 | +0.71 | +2.50 | 137999/35846/8569/2955/1439/460 |
| 20 | C34 Black Hammer | 50.55% / 49.05% / 343,699 | 51.44% / 49.05% / 196,080 | 51.19% / 211,014 | +0.89 | +2.40 | 143865/38898/8628/2819/1439/431 |
| 21 | A06 Falling Three Methods | 44.29% / 50.95% / 70 | 52.78% / 50.95% / 36 ⚠ n<100, not claimable | 52.78% / 36 | +8.49 | +1.82 | 29/4/3/0/0/0 |
| 22 | C35 White Inverted Hammer | 49.68% / 49.05% / 325,363 | 50.72% / 49.05% / 160,813 | 50.72% / 160,813 | +1.05 | +1.68 | 125188/29682/4475/951/428/89 |
| 23 | C04 Unique Three River Bottom | 50.63% / 49.05% / 31,333 | 50.27% / 49.05% / 1,279 | 50.27% / 1,279 | -0.36 | +1.23 | 1019/212/37/7/4/0 |
| 24 | B10 Three Inside Up | 48.79% / 49.05% / 107,432 | 50.02% / 49.05% / 52,367 | 50.07% / 65,561 | +1.23 | +0.97 | 43965/7756/576/64/6/0 |
| 25 | S10 Bearish Doji Star | 52.58% / 50.95% / 155,466 | 51.91% / 50.95% / 10,730 | 52.48% / 62,482 | -0.67 | +0.96 | 7530/2243/610/174/145/28 |
| 26 | B13 Tweezer Bottom | 48.85% / 49.05% / 1,069,740 | 49.94% / 49.05% / 612,566 | 49.74% / 683,707 | +1.09 | +0.90 | 458364/118080/25691/6906/2992/533 |
| 27 | S15 Three Outside Down | 50.04% / 50.95% / 229,705 | 51.85% / 50.95% / 6,866 | 49.87% / 118,971 | +1.81 | +0.90 | 4228/1622/560/206/154/96 |
| 28 | B02 Hammer | 49.16% / 49.05% / 779,523 | 49.90% / 49.05% / 177,224 | 49.84% / 472,056 | +0.74 | +0.86 | 132646/34191/7278/1907/961/241 |
| 29 | C33 White Hammer | 49.09% / 49.05% / 310,920 | 49.90% / 49.05% / 177,224 | 49.74% / 193,545 | +0.81 | +0.86 | 132646/34191/7278/1907/961/241 |
| 30 | C39 Piercing Line — Deep | 48.86% / 49.05% / 301,206 | 49.83% / 49.05% / 197,026 | 49.83% / 197,026 | +0.97 | +0.78 | 154809/33798/6421/1398/547/53 |
| 31 | C24 Bearish Tri-Star | 51.30% / 50.95% / 5,657 | 51.60% / 50.95% / 312 | 52.45% / 2,673 | +0.30 | +0.65 | 288/24/0/0/0/0 |
| 32 | B04 Piercing Line | 49.30% / 49.05% / 491,108 | 49.61% / 49.05% / 214,577 | 50.14% / 348,382 | +0.31 | +0.57 | 165887/38606/7416/1751/814/103 |
| 33 | S12 Tweezer Top | 51.03% / 50.95% / 1,043,276 | 51.48% / 50.95% / 651,857 | 51.48% / 651,857 | +0.45 | +0.53 | 473680/131231/32160/9369/4341/1076 |
| 34 | C28 Bearish Meeting Lines | 51.45% / 50.95% / 2,513 | 51.27% / 50.95% / 1,613 | 51.27% / 1,613 | -0.18 | +0.32 | 1530/72/8/0/3/0 |
| 35 | S17 Dark Cloud Cover | 50.90% / 50.95% / 164,029 | 51.23% / 50.95% / 10,938 | 51.66% / 115,807 | +0.34 | +0.28 | 6836/2723/921/257/112/89 |
| 36 | C40 Dark Cloud Cover — Deep | 50.61% / 50.95% / 89,974 | 51.20% / 50.95% / 59,420 | 51.20% / 59,420 | +0.59 | +0.25 | 43106/12301/2906/719/298/90 |
| 37 | B12 Bullish Kicker | 48.51% / 49.05% / 144,499 | 49.29% / 49.05% / 75,427 | 49.40% / 100,742 | +0.78 | +0.24 | 55700/14498/3690/1010/410/119 |
| 38 | S14 Three Inside Down | 50.69% / 50.95% / 109,092 | 51.20% / 50.95% / 66,180 | 51.20% / 66,180 | +0.50 | +0.24 | 48218/12644/3399/1109/602/208 |
| 39 | A12 Two Crows | 50.53% / 50.95% / 68,731 | 50.92% / 50.95% / 48,018 | 50.92% / 48,018 | +0.39 | -0.03 | 31709/11403/3200/1027/550/129 |
| 40 | C36 Black Shooting Star | 50.47% / 50.95% / 304,537 | 50.78% / 50.95% / 164,168 | 50.78% / 164,168 | +0.31 | -0.17 | 126458/30048/5762/1305/480/115 |
| 41 | S03 Three Black Crows | 52.68% / 50.95% / 2,479 | 50.63% / 50.95% / 476 | 55.39% / 1,641 | -2.05 | -0.32 | 430/46/0/0/0/0 |
| 42 | B08 Dragonfly Doji | 47.17% / 49.05% / 181,457 | 48.60% / 49.05% / 76,868 | 47.17% / 181,457 | +1.43 | -0.45 | 65340/9340/1481/370/295/42 |
| 43 | S08 Shooting Star | 50.95% / 50.95% / 759,070 | 50.26% / 50.95% / 78,395 | 51.55% / 444,308 | -0.70 | -0.70 | 62265/12370/2509/740/368/143 |
| 44 | B21 Meeting Lines | 49.14% / 49.05% / 2,428 | 48.29% / 49.05% / 1,611 | 49.37% / 1,675 | -0.84 | -0.75 | 1535/70/5/1/0/0 |
| 45 | C03 Ladder Top | 51.24% / 50.95% / 7,053 | 50.12% / 50.95% / 4,433 | 49.89% / 5,165 | -1.12 | -0.83 | 3537/735/113/36/8/4 |
| 46 | C17 Opening White Marubozu | 48.14% / 49.05% / 134,429 | 48.14% / 49.05% / 134,429 | 48.14% / 134,429 | +0.00 | -0.91 | 103834/23984/4909/1086/500/116 |
| 47 | C32 Three Identical Crows | 58.64% / 50.95% / 191 | 50.00% / 50.95% / 4 ⚠ n<100, not claimable | 66.67% / 6 | -8.64 | -0.95 | 4/0/0/0/0/0 |
| 48 | S16 Bearish Mat Hold | 48.44% / 50.95% / 289 | 50.00% / 50.95% / 172 | 50.00% / 172 | +1.56 | -0.95 | 88/45/22/2/14/1 |
| 49 | B03 Morning Star | 47.43% / 49.05% / 777,543 | 48.06% / 49.05% / 398,099 | 48.11% / 463,877 | +0.63 | -0.99 | 301729/77757/14672/2861/860/220 |
| 50 | A07 Morning Doji Star | 47.32% / 49.05% / 251,996 | 48.06% / 49.05% / 149,645 | 48.06% / 149,645 | +0.73 | -0.99 | 106637/30166/8066/2930/1395/451 |
| 51 | C38 Bearish Engulfing — Long | 48.67% / 50.95% / 674,392 | 49.88% / 50.95% / 225,620 | 49.88% / 225,620 | +1.21 | -1.07 | 170059/43646/9077/2036/678/124 |
| 52 | C22 Downside Gap Three Methods | 50.85% / 50.95% / 30,004 | 49.88% / 50.95% / 23,925 | 49.88% / 23,925 | -0.98 | -1.08 | 19115/3573/754/390/62/31 |
| 53 | B01 Bullish Engulfing | 47.02% / 49.05% / 1,518,053 | 47.97% / 49.05% / 128,975 | 48.45% / 559,703 | +0.95 | -1.08 | 95817/25971/5686/982/400/119 |
| 54 | C37 Bullish Engulfing — Long | 46.38% / 49.05% / 688,655 | 47.95% / 49.05% / 241,898 | 47.95% / 241,898 | +1.57 | -1.09 | 183694/46346/9368/1779/585/126 |
| 55 | A08 Evening Doji Star | 49.50% / 50.95% / 244,393 | 49.78% / 50.95% / 140,832 | 49.78% / 140,832 | +0.28 | -1.17 | 101661/27930/7378/2366/1133/364 |
| 56 | A14 Tower Top | 48.87% / 50.95% / 13,869 | 49.71% / 50.95% / 9,135 | 49.71% / 9,135 | +0.84 | -1.24 | 6081/2082/582/219/131/40 |
| 57 | A13 Tower Bottom | 46.30% / 49.05% / 14,051 | 47.40% / 49.05% / 9,160 | 47.40% / 9,160 | +1.11 | -1.64 | 6106/2124/608/231/80/11 |
| 58 | C18 Closing White Marubozu | 47.36% / 49.05% / 91,978 | 47.36% / 49.05% / 91,978 | 47.36% / 91,978 | +0.00 | -1.68 | 71844/15850/3202/643/317/122 |
| 59 | B18 Bullish Belt Hold | 46.42% / 49.05% / 386,798 | 47.21% / 49.05% / 213,043 | 47.43% / 236,492 | +0.78 | -1.84 | 181871/26761/3638/654/103/16 |
| 60 | C21 Upside Gap Three Methods | 47.75% / 49.05% / 30,702 | 47.15% / 49.05% / 22,940 | 47.15% / 22,940 | -0.60 | -1.90 | 17745/3893/893/214/138/57 |
| 61 | A10 Downside Tasuki Gap | 49.70% / 50.95% / 191,538 | 49.05% / 50.95% / 161,169 | 49.05% / 161,169 | -0.65 | -1.91 | 115226/33747/7870/2952/1197/177 |
| 62 | B11 Three Outside Up | 46.94% / 49.05% / 228,583 | 47.10% / 49.05% / 42,314 | 47.54% / 123,621 | +0.16 | -1.95 | 33589/7548/1022/124/29/2 |
| 63 | S01 Bearish Engulfing | 49.33% / 50.95% / 1,509,507 | 48.96% / 50.95% / 21,971 | 50.44% / 524,663 | -0.37 | -1.99 | 15592/4673/1294/299/77/36 |
| 64 | C19 Opening Black Marubozu | 48.92% / 50.95% / 138,440 | 48.92% / 50.95% / 138,440 | 48.92% / 138,440 | +0.00 | -2.03 | 106199/25395/4780/1255/608/203 |
| 65 | A02 Gravestone Doji | 48.95% / 50.95% / 176,781 | 48.92% / 50.95% / 157,950 | 48.95% / 176,781 | -0.03 | -2.03 | 139508/15437/2185/568/180/72 |
| 66 | S07 Evening Star | 49.68% / 50.95% / 758,281 | 48.90% / 50.95% / 75,838 | 49.87% / 439,606 | -0.78 | -2.05 | 50255/17464/4944/1744/989/442 |
| 67 | S06 Upside Gap Two Crows | 50.14% / 50.95% / 91,300 | 48.75% / 50.95% / 1,323 | 50.55% / 63,262 | -1.39 | -2.20 | 843/291/90/42/34/23 |
| 68 | S11 Bearish Abandoned Baby | 48.67% / 50.95% / 450 | 48.57% / 50.95% / 245 | 48.57% / 245 | -0.10 | -2.38 | 229/16/0/0/0/0 |
| 69 | C20 Closing Black Marubozu | 48.36% / 50.95% / 85,013 | 48.36% / 50.95% / 85,013 | 48.36% / 85,013 | +0.00 | -2.60 | 66176/15152/2640/716/239/90 |
| 70 | A22 Thrusting Pattern | 49.15% / 50.95% / 521,745 | 48.30% / 50.95% / 381,489 | 48.30% / 381,489 | -0.85 | -2.65 | 259280/84509/23795/8928/3931/1046 |
| 71 | C07 On-Neck Pattern | 49.09% / 50.95% / 27,497 | 48.14% / 50.95% / 18,953 | 48.14% / 18,953 | -0.95 | -2.81 | 13681/3758/1073/263/129/49 |
| 72 | S13 Bearish Kicker | 50.49% / 50.95% / 145,780 | 48.14% / 50.95% / 4,188 | 47.76% / 9,564 | -2.35 | -2.82 | 3586/443/144/11/3/1 |
| 73 | B09 Bullish Abandoned Baby | 42.40% / 49.05% / 526 | 46.10% / 49.05% / 282 | 46.10% / 295 | +3.70 | -2.95 | 271/11/0/0/0/0 |
| 74 | A09 Upside Tasuki Gap | 46.26% / 49.05% / 192,377 | 45.94% / 49.05% / 161,844 | 45.94% / 161,844 | -0.32 | -3.11 | 116064/32716/8379/2694/1453/538 |
| 75 | C08 In-Neck Pattern | 48.69% / 50.95% / 198,071 | 47.81% / 50.95% / 145,591 | 47.81% / 145,591 | -0.89 | -3.15 | 92977/35139/10719/4318/1904/534 |
| 76 | C14 Frypan Bottom | 45.40% / 49.05% / 5,647 | 45.72% / 49.05% / 3,143 | 46.62% / 3,565 | +0.32 | -3.32 | 2380/649/94/19/1/0 |
| 77 | C31 Long Black Line | 47.63% / 50.95% / 2,906,168 | 47.63% / 50.95% / 2,906,168 | 47.63% / 2,906,168 | +0.00 | -3.33 | 2142803/546561/140765/47336/22119/6584 |
| 78 | B20 Ladder Bottom | 45.78% / 49.05% / 6,392 | 45.68% / 49.05% / 4,932 | 46.20% / 5,736 | -0.09 | -3.36 | 3961/820/113/37/1/0 |
| 79 | C30 Long White Line | 45.68% / 49.05% / 2,859,486 | 45.68% / 49.05% / 2,859,486 | 45.68% / 2,859,486 | +0.00 | -3.37 | 2130272/531400/132889/40597/18772/5556 |
| 80 | C23 Bullish Tri-Star | 51.29% / 49.05% / 5,839 | 45.57% / 49.05% / 305 | 52.15% / 2,786 | -5.72 | -3.47 | 276/24/4/1/0/0 |
| 81 | C13 Dumpling Top | 47.19% / 50.95% / 5,539 | 47.35% / 50.95% / 3,001 | 47.98% / 3,520 | +0.16 | -3.60 | 2257/617/102/20/5/0 |
| 82 | B06 Three White Soldiers | 46.00% / 49.05% / 1,989 | 45.41% / 49.05% / 447 | 48.86% / 1,228 | -0.59 | -3.63 | 414/31/2/0/0/0 |
| 83 | B16 Mat Hold (bullish) | 42.96% / 49.05% / 284 | 45.31% / 49.05% / 64 ⚠ n<100, not claimable | 45.31% / 64 | +2.35 | -3.73 | 39/17/2/6/0/0 |
| 84 | B17 Bullish Separating Lines | 46.08% / 49.05% / 931,112 | 45.27% / 49.05% / 61,325 | 45.27% / 61,325 | -0.81 | -3.77 | 50805/8966/1322/167/55/10 |
| 85 | C25 Bullish Side-by-Side White Lines | 45.56% / 49.05% / 59,762 | 45.25% / 49.05% / 49,905 | 45.25% / 49,905 | -0.31 | -3.80 | 35382/10219/2914/875/362/153 |
| 86 | A19 Rising Window | 44.74% / 49.05% / 756,081 | 44.50% / 49.05% / 487,922 | 44.50% / 487,922 | -0.24 | -4.54 | 358264/92805/24433/7872/3389/1159 |
| 87 | A04 White Marubozu | 44.36% / 49.05% / 848,335 | 44.36% / 49.05% / 848,335 | 44.36% / 848,335 | +0.00 | -4.69 | 773373/67147/6388/911/422/94 |
| 88 | A05 Black Marubozu | 46.04% / 50.95% / 876,281 | 46.04% / 50.95% / 876,281 | 46.04% / 876,281 | +0.00 | -4.91 | 798270/70079/6338/1119/396/79 |
| 89 | S02 Bearish Belt Hold | 48.14% / 50.95% / 368,847 | 45.57% / 50.95% / 47,168 | 48.78% / 214,452 | -2.57 | -5.38 | 40531/5571/940/88/29/9 |
| 90 | C27 Two Black Gapping Candles | 45.98% / 50.95% / 276,092 | 45.02% / 50.95% / 199,987 | 45.02% / 199,987 | -0.96 | -5.93 | 146046/38391/10031/3390/1839/290 |
| 91 | A17 Bearish Separating Lines | 48.44% / 50.95% / 990,493 | 45.00% / 50.95% / 27,673 | 45.00% / 27,673 | -3.44 | -5.95 | 20804/5186/1273/266/111/33 |
| 92 | A20 Falling Window | 45.73% / 50.95% / 804,718 | 44.97% / 50.95% / 526,950 | 44.97% / 526,950 | -0.75 | -5.98 | 382900/101390/27613/9667/4412/968 |
| 93 | C01 Breakaway (bullish) | 45.83% / 49.05% / 4,449 | n/a / 49.05% / 0 ⚠ n<100, not claimable | 45.99% / 2,168 | n/a | n/a | 0/0/0/0/0/0 |
| 94 | C02 Breakaway (bearish) | 49.10% / 50.95% / 4,291 | n/a / 50.95% / 0 ⚠ n<100, not claimable | 49.92% / 1,997 | n/a | n/a | 0/0/0/0/0/0 |
| 95 | C05 Three Stars in the South | 54.21% / 49.05% / 9,598 | n/a / 49.05% / 0 ⚠ n<100, not claimable | n/a / 0 | n/a | n/a | 0/0/0/0/0/0 |

### NEUT patterns (listed separately — NOT ranked with directional patterns)

Edge shown as |P(up) − base up%| for WITH-FULL pooled global. No win% exists for NEUT patterns.

| Pattern | Pooled WITHOUT up% / base up% / n | Pooled WITH-FULL up% / base up% / n | Pooled WITH-GATES up% / n | |Δ up%| FULL−WITHOUT (pp) | |P(up)−base| FULL (pp) |
|---|---|---|---|---|---|
| C12 Rickshaw Man | 48.88% / 49.05% / 758,362 | 48.88% / 49.05% / 758,362 | 48.88% / 758,362 | 0.00 | 0.17 |
| C29 High-Wave Candle | 48.92% / 49.05% / 2,850,579 | 48.92% / 49.05% / 2,850,579 | 48.92% / 2,850,579 | 0.00 | 0.13 |
| C11 Long-Legged Doji | 48.95% / 49.05% / 663,145 | 48.95% / 49.05% / 663,145 | 48.95% / 663,145 | 0.00 | 0.09 |
| A03 Spinning Top | 48.88% / 49.05% / 5,793,673 | 48.97% / 49.05% / 4,170,027 | 48.88% / 5,793,673 | 0.09 | 0.08 |
| A01 Doji (standard) | 48.98% / 49.05% / 2,909,151 | 49.08% / 49.05% / 2,077,698 | 48.98% / 2,909,151 | 0.10 | 0.03 |

## 5. Top 10 / bottom 10 by pooled WITH-FULL edge (global, directional)

### Top 10

Note: the top two pooled edges (C26 +10.67pp, A15 +9.29pp) both rest on pooled WITH-FULL n−ties < 100 (86 and 83) and are flagged 'not claimable' in the ranked table. The largest-n positive edge is C15 Matching Low (+5.13pp, n=60,395), followed by B07 Inverted Hammer (+4.41pp, n=77,677).

| Pattern | Edge (pp) | WITH-FULL win% | base% | pooled WITH-FULL n−ties | Δ vs WITHOUT (pp) |
|---|---|---|---|---|---|
| C26 Bearish Side-by-Side White Lines | +10.67 | 61.63% | 50.95% | 86 | +0.89 |
| A15 Advance Block | +9.29 | 60.24% | 50.95% | 83 | +2.64 |
| S04 Bearish Three-Line Strike | +7.16 | 58.12% | 50.95% | 191 | -0.40 |
| C15 Matching Low | +5.13 | 54.18% | 49.05% | 60,395 | +1.89 |
| A11 Homing Pigeon | +4.53 | 53.58% | 49.05% | 11,494 | +0.89 |
| B07 Inverted Hammer | +4.41 | 53.46% | 49.05% | 77,677 | +2.00 |
| C06 Three Stars in the North | +4.29 | 55.25% | 50.95% | 5,622 | +0.75 |
| A16 Deliberation (Stalled) | +3.99 | 54.94% | 50.95% | 40,082 | +0.31 |
| C16 Matching High | +3.73 | 54.69% | 50.95% | 57,701 | +0.96 |
| S05 Hanging Man | +3.52 | 54.47% | 50.95% | 33,093 | +0.81 |

### Bottom 10

| Pattern | Edge (pp) | WITH-FULL win% | base% | pooled WITH-FULL n−ties | Δ vs WITHOUT (pp) |
|---|---|---|---|---|---|
| B16 Mat Hold (bullish) | -3.73 | 45.31% | 49.05% | 64 | +2.35 |
| B17 Bullish Separating Lines | -3.77 | 45.27% | 49.05% | 61,325 | -0.81 |
| C25 Bullish Side-by-Side White Lines | -3.80 | 45.25% | 49.05% | 49,905 | -0.31 |
| A19 Rising Window | -4.54 | 44.50% | 49.05% | 487,922 | -0.24 |
| A04 White Marubozu | -4.69 | 44.36% | 49.05% | 848,335 | +0.00 |
| A05 Black Marubozu | -4.91 | 46.04% | 50.95% | 876,281 | +0.00 |
| S02 Bearish Belt Hold | -5.38 | 45.57% | 50.95% | 47,168 | -2.57 |
| C27 Two Black Gapping Candles | -5.93 | 45.02% | 50.95% | 199,987 | -0.96 |
| A17 Bearish Separating Lines | -5.95 | 45.00% | 50.95% | 27,673 | -3.44 |
| A20 Falling Window | -5.98 | 44.97% | 50.95% | 526,950 | -0.75 |

Patterns with no pooled WITH-FULL data at all (edge undefined, excluded from the bottom 10 above): C01 Breakaway (bullish), C02 Breakaway (bearish), C05 Three Stars in the South.

## 6. Files

- `v2-pooled.json` — pooled + per-TF numbers, all rates as fractions, counts alongside every rate.
- `v2-chapter-tables.json` — per-pattern chapter tables (cells I–VI + 4 cells × 6 TFs), rates as percentages with 2 decimals, n = n−ties, plus a pooled WITH-GATES note per pattern.
- `v2-ranked-summary.md` — this file.
