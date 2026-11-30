# Phase 3 Job 2(b) — Per-category bake-off (S1 / S3 / S4 / S8) — 2026-11-27

**Paper trade only. No real money, no scanner changes.**

## Verdict: FLAT EVERYWHERE

No category drives the bake-off result. All 25 cells finish within **$0.984–$1.011**
on a $1 start (±1.6%) over 17 months — every cell is a rounding error away from
breakeven, and the spread across cells is fully consistent with noise at these
sample sizes. The best cell (S8 Originals, $1.0110) is +1.1% on **8 trades**;
the worst (S8 DeFi, $0.9844) is −1.6% on **8 trades**. Nothing here is an edge,
in any category, for any of the four strategies.

## Method (matches the bake-off exactly)

- Window 1 Jul 2025 → 25 Nov 2026 (new coins truncated to Nov 25, as in the bake-off).
- Each category run is its own **$1 sub-account**: 10% positions, same parallel-trade
  ladder (1 concurrent below $2, +1 per doubling, cap 6), 0.15% round-trip fees,
  daily midnight-UTC grid unless the strategy is intraday by definition.
- S1 signals reused verbatim from `signals_s1.json` (42 signals — no ML refit).
  S8 rebuilt from the same 42 entries with `w80.json` stops via `exit_ladder`.
- S4 signals regenerated with the exact `bakeoff_run.py` block
  (`channel_test.detect()` on 1h + lead-1 fade logic): **206 signals, exactly the
  bake-off's 206**.
- S3: OI data exists **only for the Originals 6**, so S3 has an Originals row only.
  Its universe *is* the pooled S3 universe, so the Originals cell is the pooled
  run by construction (verified by re-simulating the 32 traded rows: $0.9957).
- Categories: AI TAO/RENDER/FET; Gaming AXS/SAND/IMX; Layer-2 ARB/OP/STRK;
  RWA PENDLE/QNT/POLYX; DePIN FIL/AR/THETA; DeFi UNI/AAVE/INJ;
  Originals BTC/ETH/BNB/PEPE/SOL/LINK.

## Cross-check vs published bake-off (pooled recomputation)

| Strategy | Recomputed net | Published net | Diff | n | Gross |
|---|---|---|---|---|---|
| S1 control | $0.9839 | $0.9839 | +0.0000 | 33 vs 33 | $0.9888 vs $0.9888 |
| S8 W80 | $0.9885 | $0.9885 | +0.0000 | 33 vs 33 | $0.9934 vs $0.9934 |
| S4 channel fade | $0.9919 | $0.9919 | +0.0000 | 189 vs 189 | $1.0204 vs $1.0204 |
| S3 OKX OI | $0.9957 | $0.9957 | −0.0000 | 32 vs 32 | $1.0005 vs $1.0005 |

All four pooled runs reproduce the published figures to 4 decimals (S3 via a
traded-rows-only replay — valid because pooled-traded signals never overlap, so
replaying only them reproduces the same fills).

## Per-category table (final capital NET, $1 start per cell)

| Category | S1 control | S3 OKX OI | S4 channel fade | S8 W80 |
|---|---|---|---|---|
| AI | $1.0022 · n=8 · 50% · DD 0.7% | — | $0.9919 · n=27 · 48% · DD 1.3% | $1.0062 · n=8 · 62% · DD 0.2% |
| Gaming | $0.9986 · n=2 · 50% · DD 0.3% | — | $0.9961 · n=26 · 50% · DD 0.6% | $0.9983 · n=2 · 50% · DD 0.4% |
| Layer-2 | $0.9962 · n=2 · 0% · DD 0.4% | — | $0.9965 · n=30 · 50% · DD 1.0% | $0.9997 · n=2 · 50% · DD 0.3% |
| RWA | $0.9990 · n=5 · 40% · DD 0.6% | — | $0.9884 · n=24 · 38% · DD 1.3% | $1.0059 · n=5 · 60% · DD 0.8% |
| DePIN | $0.9997 · n=8 · 38% · DD 0.5% | — | $1.0039 · n=30 · 63% · DD 0.6% | $1.0008 · n=8 · 62% · DD 0.6% |
| DeFi | $0.9906 · n=8 · 25% · DD 1.0% | — | $1.0030 · n=28 · 61% · DD 1.2% | $0.9844 · n=8 · 38% · DD 1.7% |
| Originals | $1.0010 · n=8 · 50% · DD 0.3% | $0.9957 · n=32 · 47% · DD 3.2% | $1.0073 · n=39 · 62% · DD 0.6% | $1.0110 · n=8 · 62% · DD 0.1% |
| **Pooled (published)** | **$0.9839** | **$0.9957** | **$0.9919** | **$0.9885** |

Signals per cell: S1/S8 AI 9, Gaming 2, L2 2, RWA 5, DePIN 8, DeFi 8, Originals 8
(42 total; per-category ladder skipped only 1 signal, in AI, vs 9 skipped pooled).
S4 signals per cell: AI 27, Gaming 26, L2 31, RWA 24, DePIN 30, DeFi 28,
Originals 40 (206 total; per-category ladder skipped only 2, vs 17 pooled).

## Why the pooled finals sit below every per-category cell (not a category effect)

A reader will notice pooled S1 ($0.9839) is below its worst cell (DeFi $0.9906).
That is arithmetic, not a finding: each $1 sub-account takes only ~1/7 of the
trades, so its deviation from $1 is ~1/7 of the pooled deviation. Check:
S1's 42 signals sum to ≈ −14.3% net pnl; pooled log-return ≈ 0.10 × (−16.2%)
over its 33 traded ≈ −1.6% → $0.984 ✓; mean cell log-return ≈ (1/7) × 0.10 ×
(−14.3%) ≈ −0.2% → $0.998 ✓ (observed mean cell $0.9982). Same identity holds
for S4 (mean cell $0.9982, pooled $0.9919). Do not read the gap as "categories
beat pooled" — the cells are slices of the same losing trade set.

The ladder-skip effect itself is small and sign-inconsistent: S1's 9 pooled-skipped
signals sum to +1.89% net (≈ +0.19pp of capital at 10% size — the ladder cost S1
~0.2pp); S4's 17 pooled-skipped signals sum to −6.58% net (≈ +0.66pp — the ladder
*helped* S4). Neither changes any conclusion.

## Per-coin inside the standout cells (is it one coin?)

- **S8 Originals $1.0110 (best cell): no single coin.** LINK $1.0059 (n=3),
  PEPE $1.0040 (n=2), ETH $1.0019 (n=2), SOL $0.9992 (n=1). The gain is spread
  across coins, and +1.1% on 8 trades is noise either way.
- **S4 Originals $1.0073: mostly PEPE, still noise.** PEPE $1.0072 (n=8, 75% win);
  the other five Originals are $0.997–$1.002. One coin, +0.7%, 8 trades — not a
  category story.
- **S8 DeFi $0.9844 (worst cell): one coin, a loss.** INJ $0.9863 (n=7 of the
  cell's 8 trades); UNI $0.9981 (n=1). Same for S1 DeFi $0.9906 (INJ $0.9930,
  n=7). The worst cells are INJ cells, not DeFi cells — and a −1.4% INJ loss on
  7 trades is not a shortable insight either.
- **S3 Originals $0.9957: PEPE is the strategy.** PEPE $0.9931 on 19 of the 32
  trades (59%); BTC $1.0008 (n=4), ETH $0.9983 (n=6), BNB $1.0046 (n=1),
  SOL $0.9969 (n=1), LINK $1.0021 (n=1). S3 is a 7-week, 32-trade PEPE-heavy
  coin flip that landed $0.004 below breakeven.
- **Other per-coin extremes (all noise-scale):** S1 FIL +0.96% (n=4) vs THETA
  −0.98% (n=4) inside the same DePIN cell — the two coins cancel; S8 POLYX
  +1.08% (n=3); S4 AR +0.47% (n=11, 82% win) vs QNT −0.52% (n=8, 25% win).
  No coin exceeds ±1.4% in any strategy.

## Caveats

- **S1/S8 cells are too small to claim anything:** n=2–8 per cell. A 0% win rate
  (S1 Layer-2) is 0-for-2; a 62% win rate (S8 Originals) is 5-for-8. The task's
  own warning stands — report the n, claim nothing.
- **S4 is the only strategy with usable per-cell n (24–39),** and its spread
  ($0.9884–$1.0073, 1.9pp) is within ~2 standard errors of flat: per-trade
  σ ≈ 1%, so a 30-trade cell at 10% size has SE ≈ 0.55% on final capital.
- Max drawdowns are tiny everywhere (0.1–1.7% except S3's 3.2% on its
  concentrated PEPE run) — because no cell ever makes or loses real money.
- S3 has no per-category variation to test by construction (Originals only).

## Files

- `~/workspace/gate-scanner/research/phase3/per-category/percat.py` — run script
  (reuses `bakeoff.py` engine; S4 block copied verbatim from `bakeoff_run.py`)
- `~/workspace/gate-scanner/research/phase3/per-category/per_category_results.json` —
  all cells, per-coin runs, and the pooled cross-check
- `~/workspace/gate-scanner/research/phase3/per-category/signals_s4_regen.json` —
  regenerated S4 signal list (206, matches bake-off count)
- `~/workspace/gate-scanner/research/phase3/per-category/trades_<strategy>_<category>.csv` —
  per-cell trade lists (22 files)
- `~/workspace/gate-scanner/research/phase3/per-category/percat.log` — run log
- `~/workspace/gate-scanner/research/phase3/per-category/per-category-bakeoff-2026-11-27.md` — this report

Note: an early version of `percat.py` wrote its outputs into the bake-off folder
(`from bakeoff import *` rebinds `HERE`); the files were moved to this folder,
the bake-off folder verified clean of strays, and the script patched
(`OUTDIR` set before the import, `HERE = OUTDIR` after it). No bake-off source
or stored output was modified.
