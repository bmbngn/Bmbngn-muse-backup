# Phase 9 worker — 1h timeframe

Script: `worker_1h.py` (vectorised numpy, per-coin processing).
Results: `results_1h.json` (schema per definitions.md §5).

## Data

- 24 coins, 1h Binance-vision klines, Sep 2024 – Nov 2026.
- Bars per coin: BTC/ETH/BNB/PEPE/SOL/LINK **19,584** each (2024-09-01 00:00 → 2026-11-25 23:00 UTC);
  the other 18 coins **19,608** each (same start, through **2026-11-26 23:00 UTC** — one extra day in the
  loader output). Total **470,424** bars. The JSON `window` field says 2024-09-01–2026-11-25;
  the extra 24 bars/coin (0.12%) are immaterial and were kept for consistency with the shared loader.
- Global base rates (ties excluded): **P(up) 4-bar = 48.99%** (n=470,352), **P(up) 1-bar = 49.47%**
  (n=470,424). Per-coin P(up) 4-bar ranges 47.6% (STRK) – 51.5% (BNB).

## open == prev-close check

- Exact-float mismatches `open[i] != close[i-1]`: **8,472–14,117 per coin (~43–72% of bars)** — NOT ~0.
  But these are tick-rounding dust, not real gaps: median |relative diff| on BTC mismatches is
  **1.2e-07** (one cent on a ~$59k price); only 285/19,583 BTC bars differ by >1e-6 relative.
- Strict-gap bars (`open[i] > high[i-1]` or `open[i] < low[i-1]`): **9–843 per coin** (BTC 9, ETH 15,
  BNB 32; worst POLYX 843 = 4.3%, IMX 526, AXS 394 — low-priced coins where one tick is large
  relative to price). So literal gaps are structurally ~absent, as the contract expects; the
  small residual is tick noise.
- `strict_gap_n` was therefore **measured directly per pattern** (adapted occurrences that also
  satisfy the textbook gap leg) instead of asserted as 0: B09 0, S11 0, B12 0, S13 0, B15 n/a,
  S06 49, S10 56, S17 108, A09 50, A10 51, A12 40, A19 200, A20 184, A21 51 (global, out of
  n=1,785–16,020). All ≤3.1% of their adapted counts — the adapted definitions do the work.
- Separating Lines strict version (i-1 DOJI + direction leg): B17 **1,044**, A17 **1,091** globally
  (vs adapted n=20,519 / 21,480). Recorded in each pattern's `notes`.

## Cross-check vs the 15m census (BTC)

| pattern | 1h (this worker) | 15m census (definitions.md §4) | 15m re-run from `trigger.py` |
|---|---|---|---|
| Shooting Star S08 | 514 (2.62%) | 2,062 (2.68%) | 2,104 (2.69%) |
| Hanging Man S05 | 482 (2.46%) | 1,903 (2.47%) | 1,936 (2.47%) |
| Hammer B02 | 509 (2.60%) | 2,050 (2.67%) | 2,091 (2.67%) |
| Inverted Hammer B07 | 362 (1.85%) | 1,821 (2.37%) | 1,862 (2.38%) |
| Morning Star B03 | 726 (3.71%) | 569 (0.74%) | 2,675 (3.41%) |

Four of five match within ~2%. **Morning Star does NOT reproduce the quoted 0.74%.**
Re-check done: my B03 detector is a verbatim transcription of the contract rule and reproduces
`trigger.py:patterns_15m` exactly on both timeframes (726 on 1h by both implementations;
2,675 on 15m by the census code itself). The 0.74% figure in §4 does not follow from the cited
code — the closest variant, Morning *Doji* Star (DOJI middle instead of SMALL), gives 732 (0.93%)
on 15m, near the quoted 569. The discrepancy is in the contract's §4 quoted number, not in this
worker's detector; B03 was run exactly as defined. All other detectors were additionally verified
against an independent brute-force Python loop on BTC/ETH (B01, S01, A01, B04, B05, B12, B18,
B14/B16, B19, S04, S11, A06/S16) — counts and up/down splits match exactly.

## Results — global 1h, 4-bar primary (positive rate − base rate)

Base: P(up)=48.99% for BULL/CONT-BULL; P(down)=51.01% for BEAR/CONT-BEAR.
Ranking below is restricted to **n≥100** (claimable rates). No directional pattern clears +5pp.

### Top 5 (n≥100)

| rank | pattern | class | n | pos 4-bar | pos − base | pos 1-bar |
|---|---|---|---|---|---|---|
| 1 | B12 Bullish Kicker | BULL | 2,698 | 52.02% | **+3.03pp** | 48.84% |
| 2 | B04 Piercing Line | BULL | 8,757 | 52.02% | **+3.03pp** | 49.85% |
| 3 | S09 Bearish Harami | BEAR | 4,313 | 53.80% | **+2.78pp** | 51.92% |
| 4 | B10 Three Inside Up | BULL | 2,071 | 51.32% | **+2.34pp** | 50.82% |
| 5 | B07 Inverted Hammer | BULL | 11,900 | 50.89% | **+1.90pp** | 51.75% |

### Bottom 5 (n≥100)

| rank | pattern | class | n | pos 4-bar | pos − base | pos 1-bar |
|---|---|---|---|---|---|---|
| 1 | A20 Falling Window (PROXY) | CONT-BEAR | 16,020 | 46.82% | **−4.19pp** | 43.90% |
| 2 | A19 Rising Window (PROXY) | CONT-BULL | 15,660 | 46.18% | **−2.81pp** | 45.05% |
| 3 | A12 Two Crows | BEAR | 1,785 | 48.30% | **−2.72pp** | 45.23% |
| 4 | A05 Black Marubozu | BEAR | 4,447 | 48.37% | **−2.64pp** | 44.59% |
| 5 | A04 White Marubozu | BULL | 4,355 | 46.66% | **−2.33pp** | 44.15% |

Note the bottom is dominated by *continuation* proxies and marubozu — i.e. strong-momentum
candles at 1h weakly **reverse** over the next 4h rather than continue (the 1-bar numbers are
even more negative, −5 to −6.6pp). The top is all small +2–3pp effects.

### Patterns with (positive − base) ≥ +5pp and n≥100

**None, globally.** The largest positive diffs at n<100 are unclaimable noise:
B09 +51.01pp (n=1), A15 +48.99pp (n=2), S16 +23.99pp (n=12), A11 +6.90pp (n=35).
Per-coin cells do fire the split-sample trigger (57 cells, e.g. BNB B18 +9.80pp n=212,
BTC A18 +8.89pp n=143, BTC B11 +8.45pp n=100) — with 60 patterns × 24 coins = 1,440 cells,
that count is consistent with multiple-comparison noise, and none of them is a global claim.
Their first-70%/last-30% splits are in `results_1h.json`; no global cell fired the trigger,
so no global `split_4bar` is populated.

### NEUT patterns (no "positive"; P(up)/P(down) vs base 48.99%/51.01%)

- A01 Doji: n=50,918, P(up) 48.74% / P(down) 51.26% — indistinguishable from base.
- A03 Spinning Top: n=111,911, P(up) 48.69% / P(down) 51.31% — indistinguishable from base.

### Rare / extinct patterns (global n)

- **n = 0:** B19 Three-Line Strike (bullish), S11 Bearish Abandoned Baby, A06 Falling Three Methods.
- n ≤ 12: B14 Rising Three Methods (1), B09 Bullish Abandoned Baby (1), A15 Advance Block (2),
  S03 Three Black Crows (5), B06 Three White Soldiers (7), S04 Bearish Three-Line Strike (7),
  B16 Mat Hold (9), B21 Meeting Lines (9), S16 Bearish Mat Hold (12).
- The whole multi-candle "methods / mat-hold / three-line-strike / abandoned-baby" family is
  essentially extinct at 1h — verified by brute-force loop, not a detector bug. The patterns
  that do occur in volume are the 1–3 candle shapes (engulfing, harami, stars, tweezers,
  separating lines, windows, doji/spinning top).

## Implementation notes (judgment calls, all inside the contract)

- `LONG` median uses `np.median` (mean of two middle values for even n=20), as written in §0.
- `SMALL`/`DOJI` and all `x*R` thresholds carry the `R>0` guard from §0.
- B15: "i long bearish engulfing" read as requiring `LONG(i)` + bearish + the stated engulfing
  inequalities. A11: "(small bearish)" read as requiring `SMALL(i)` in addition to
  `B(i) ≤ 0.5·B(i-1)`. S06/A12: "small bearish" read as `SMALL(i-1)` + bearish.
- Evaluation starts at index 25 for every pattern (so `LONG(i-4)` and trend context are defined);
  outcomes use closes after `i` only — no lookahead.
- Per-coin cells are computed for all 24 coins, not just BTC/ETH/BNB.
