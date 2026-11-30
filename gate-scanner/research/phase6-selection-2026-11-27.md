# Phase 6 — Selected-strategies bake-off — 2026-11-27

**Paper trade only. No real money, no scanner changes.** 13 strategies: S1 current
algorithm (control) + top 3 survivors (S4, S5, S8) + 6 new ML combinations
(N1–N6) + 3 weighted variants of S1 (W-A, W-B, W-C). Framework is the Phase 2
baseline: 1x, $1 per strategy in separate accounts, 10% of equity per position,
ladder 1 concurrent below $2 (+1 per doubling, cap 6), 0.15% round-trip fees,
3 decision slots/day (04:15/13:15/21:00 WIB), 24-coin universe only, window
1 Jul 2025 → 25 Nov 2026 (Sep 2024–Jun 2025 warmup only). Chronological, no
lookahead, no shuffled anything.

**Headline: no challenger beats the current algorithm by more than noise, and
nothing ends meaningfully above $1 net.** Best ML combination N3 finishes
$1.0137 but is noise (z +0.97) and entirely BTC-driven on a flagged-weak
component. Best reweighting W-C finishes $0.9965, ~1σ above the control.
The control itself is implementation-sensitive (see §1) — it spans
$0.964–$1.020 depending on which faithful S1 implementation is used — so any
challenger inside that band is noise by construction.

## 1. The control is two numbers — read this first

Two independent workers implemented "S1 on the 3-slot grid" and got different
results, for a documented reason — not a bug in either:

| Implementation | Final net | Trades | Win rate | Max DD | What it is |
|---|---|---|---|---|---|
| **S1-D (live rules) — PRIMARY CONTROL** | **$0.9643** | 138 | 35.5% | 5.85% | `gate_scan.py` as it runs: monthly S/R from klines, anchor bias gate, anchor cap 67.9% applied |
| S1-B (Phase 2 adaptations) — sensitivity | $1.0196 | 8 | 75.0% | 0.1% | Phase 2's proxies: VWAP-side S/R only, 30d-return ±5% bias proxy, NO anchor cap |
| S1 Phase 2 (daily grid, adaptations) | $0.9839 | 33 | 36.4% | 2.03% | The Phase 2 number, for reference |

Why they differ: on the 3-slot grid, B's confidence gate starves — conf≥68
candidates fall 120 → 40 despite 3× the decision points, because training on
3× overlapping slot rows makes ensemble probabilities tamer, so p_long rarely
reaches the extremes needed for conf≥68 (funnel: 40 → 33 pass exp → 12 pass
exp/SL → 12 pass EV → 11 signals → 8 trades). D's live monthly levels score
the 30%-weighted S/R component much higher, so conf≥68 is reached far more
often (138 trades; gate failures: conf<68 33,391 incl. 2,717 anchor-cap kills,
exp<1.5% 345, exp/SL<1.0 1,090, EV≤0 107, monthly-bias block 4). B verified
its code by rerunning the daily grid and reproducing Phase 2's 42 signals
exactly (set match, zero differences), so both implementations are faithful
to their stated definition — the difference IS the definition.

**Ranking decision:** the 13-row table below ranks against **S1-D ($0.9643)**
as the primary control, because it is the algorithm as it actually runs, on
n=138 rather than n=8. S1-B is shown as a sensitivity row. The W variants
were scored against D's implementation (internally consistent); the N
strategies were noise-tested by Group C against Phase 2's $0.9839 — both
comparisons are reported below. Net effect of the choice: no conclusion
changes, because every challenger sits inside the $0.964–$1.020 control band.

## 2. Ranked results (final capital NET, 24-coin)

Control for this table: S1-D live-rules $0.9643. "vs control" is final minus
$0.9643; "vs P2" is final minus Phase 2's $0.9839.

| Rank | Strategy | Final NET | Trades | Win rate | Max DD | vs control | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **N3** Downside-HAR shorts (BTC/BNB) ⚠️ | **$1.0137** | 90 | 52.2% | 3.55% | +$0.049 | Noise (z +0.97 vs P2); entirely BTC (+0.712%/trade, 39) vs BNB (−0.269%/trade, 51); flagged weak |
| 2 | **S8** W80 wider stops | **$1.0115** | 8 | 50.0% | 0.2% | +$0.047 | n=8 — same caveat as S1-B; wider stops flip two S1 winners into losers |
| 3 | **N4** Sweep-point HGB + MDPI (S1 filter) ⚠️ | **$0.9984** | 2 | 0.0% | 0.16% | +$0.034 | n=2, no inference; 6-coin 0 trades ($1.0000); filter trained in-sample in time |
| 4 | **N6** Magnitude fade (no ML) | **$0.9984** | 31 | 54.8% | 4.13% | +$0.034 | 6-coin $1.0210 (12 trades); no direction model at all |
| 5 | **W-C** Both (reweighted + components) | **$0.9965** | 46 | 45.7% | 1.98% | +$0.032 | ~1σ vs control; best win rate / lowest DD of the variants |
| 6 | **N2** MDPI-XGB + S4 fade | **$0.9962** | 75 | 53.3% | 1.84% | +$0.032 | Noise (z +0.85 vs P2); 6-coin $0.9962 (7 trades) |
| 7 | **S4** Channel-breakout fade | **$0.9919** | 189 | 54.5% | 3.1% | +$0.028 | Identical to Phase 2 (event-driven, grid N/A) |
| 8 | **S5** Triple-sweep fade | **$0.9793** | 1,658 | 43.8% | 5.5% | +$0.015 | Identical to Phase 2 (event-driven, grid N/A) |
| 9 | **S1-D (control, live rules)** | **$0.9643** | 138 | 35.5% | 5.85% | — | Primary control |
| 10 | **W-A** Ratio only | **$0.9605** | 266 | 38.7% | 8.27% | −$0.004 | Gained 377 / lost 13 signals vs S1-D; near-superset, still loses |
| 11 | **W-B** Components only | **$0.9370** | 157 | 34.4% | 8.43% | −$0.027 | Downside-rank swap hurts |
| 12 | **N1** Multi-TF HGB + HAR sizing | **$0.8075** | 480 | 44.2% | 23.44% | −$0.157 | 6-coin $0.9091; HAR sizing helped +$0.0094 vs flat 10% but cannot fix coin-flip direction |
| 13 | **N5** Ensemble + MDPI agreement | **$0.7689** | 145 | 41.4% | 24.37% | −$0.195 | Significantly worse than control (z −2.22 vs P2); agreement only 3.2% — the two models' thresholds mean different things |

Sensitivity rows (NOT in the 13):
- S1-B (Phase 2 adaptations, 3-slot grid): $1.0196, 8 trades, 75.0%, DD 0.1%.
- S1 Phase 2 (daily grid, adaptations): $0.9839, 33 trades, 36.4%, DD 2.03%.

Gross finals (before fees) for the new strategies: N1 $0.8603, N2 $1.0074,
N3 $1.0275, N4 $0.9987, N5 $0.7859, N6 $1.0031 (24-coin). Only N2/N3/N6 end
above $1 gross, and by 0.3–2.8% over 17 months.

## 3. Top-3 survivor verification (design worker, both tables re-read)

Rule: top 3 by combined 1x+20x final net capital among survivors (not closed
by Phase 3, not burned-out at 20x; S1 ineligible). Combined sums:
S5 $0.9793+$2.1036 = **$3.0829 (rank 1)**; S4 $0.9919+$1.2904 = **$2.2823
(rank 2)**; S3 $0.9957+$1.1031 = $2.0988 — **excluded (Phase 3 artefact)**;
S8 $0.9885+$0.9646 = **$1.9531 (rank 3)**; S9 $0.9835+$0.7301 = $1.7136
(first alternate). **Pick confirmed: S4, S5, S8.** Two caveats: (1) the S3
exclusion decides the third slot — unclosed, S3's $2.0988 would displace S8;
(2) the sum flatters S4/S5, whose 20x finals each cost a burned second $1
life — return on deployed capital: S4 −35.5%, S5 +5.2%.

## 4. The 6 new combinations — what they were and why they failed

All exploratory by construction (no component exceeds honest AUC 0.55).
Full definitions in the spec
([strategy-spec-2026-11-27.md](sandbox://workspace/gate-scanner/research/phase6/strategy-spec-2026-11-27.md)).

- **N1 Multi-TF HGB + HAR sizing** ($0.8075): h1+h4/HGB dir24 + HAR sizing
  (10% × clip(median σ̂₃₀/σ̂_t, 0.5, 2.0), skip bottom-quartile σ̂ days).
  Worst of the new six. HAR sizing helped vs flat 10% (+$0.0094, DD
  24.62%→23.44%) but cannot fix a coin-flip direction model.
- **N2 MDPI-XGB + S4 fade** ($0.9962): MDPI XGB gates S4 entries
  (p≥0.55). Noise vs control. 6-coin subset: $0.9962 on 7 trades.
- **N3 Downside-HAR shorts, BTC/BNB only** ($1.0137) ⚠️: the best finisher,
  but the lead is entirely BTC and the component collapsed on fresh data
  (0.539/0.511) — this is the flagged fresh-data collapse expressing itself,
  not a downside edge.
- **N4 Sweep-point HGB + MDPI filter** ($0.9984) ⚠️: 2 trades only. The two
  filters are nearly independent (12/42 HGB pass × 10/42 MDPI pass → 2 pass
  both, vs ~10–20 expected), and the filter was trained on sweep points
  spanning the test window (in-sample in time) on BTC/ETH/BNB only.
- **N5 Ensemble + MDPI agreement** ($0.7689): significantly worse than
  control. Agreement is 3.2% because the thresholds mean different things
  per model: MDPI-XGB probs are extreme (54% of rows outside [0.40, 0.60])
  while the ensemble's are shrunk near 0.5 (2% outside). Two near-chance
  models agreeing does not make an edge.
- **N6 Magnitude fade, no ML** ($0.9984): HAR top-quartile gate + S4 fade +
  W80 stops, no direction model at all. Roughly breaks even — the no-ML
  strategy ties or beats the ML-carrying N1/N5.

**Components re-measure at chance under Phase 6's protocol** (pooled
24 coins, monthly expanding refits, 48h purge): MTF-HGB AUC 0.507, MDPI-XGB
0.512 (0.499 on its validated 6 coins), ensemble 0.523 — all with accuracy
*below* the majority baseline. The source reports' 0.53–0.55 AUCs (6 coins,
single 70/30 split) do not reproduce.

## 5. The 3 weighted variants — what changed and what it did

Current S1 confidence: 35% ML / 30% S/R / 20% structure / 15% funding-OI.
ML ensemble unchanged in all three; cap-65-when-ML-off, funding guardrail,
anchor cap, Tier-1 gates, stops and ladder unchanged.

- **W-A ratio only** — ML 20 / S/R 25 / structure 40 / funding-OI 15
  ($0.9605, 266 trades): ML cut (wrong-way univariate ranks, DSR ~0), S/R
  trimmed (bias 50.5% vs 51.2% base), structure raised (RSI/%B top ML-150
  importance). Gained 377 signals, lost 13 — almost a superset of S1 — and
  still finishes below the control. More trades is not more edge.
- **W-B components only** — ML 35 / S/R 30 / structure 20 / downside-rank 15
  ($0.9370, 157 trades): funding-OI slot replaced by downside-ranking
  (top-decile → +15 SHORT, bottom-decile → +15 LONG). Hurts. The
  downside component's fresh-data collapse shows up as a cost, not a gain.
- **W-C both** — ML 15 / S/R 20 / structure 25 / downside-rank 15 /
  pattern-agreement 15 / HAR top-quartile +10 boost (max 100), funding-OI
  removed ($0.9965, 46 trades): best variant — highest win rate (45.7%)
  and lowest drawdown (1.98%) — but +$0.032 vs the control is ~1σ
  (1σ final-capital SE ≈ $0.021; win-rate edge z = 1.23 on n=46), and it
  gained only 14 signals while losing 221 vs S1-D. A stricter filter that
  trades less and loses less, not an edge.

## 6. Verdict

- **Best ML combination (N3, $1.0137): does NOT beat S1 by more than noise**
  (z +0.97 vs the Phase 2 control; +$0.049 vs the live-rules control, driven
  entirely by BTC on a flagged-weak component). Best non-flagged combination
  (N2/N6, ~$0.996–0.998) is noise.
- **Best reweighting (W-C, $0.9965): does NOT beat S1 by more than noise**
  (+$0.032 vs the live-rules control, ~1σ; +$0.0126 vs the Phase 2 control,
  <1σ).
- **No combination or reweighting helps.** The two ML-carrying combinations
  with real trade counts (N1, N5) lose the most; the no-ML combination (N6)
  roughly breaks even; the reweightings trade the control's 35.5% win rate
  for 34–46% at the cost of either many more trades (W-A) or far fewer
  (W-C), with no net gain.
- The control's own implementation sensitivity ($0.964–$1.020) is itself a
  finding: S1's 17-month result moves by $0.056 and from 8 to 138 trades
  depending on whether the S/R-bias machinery uses Phase 2's proxies or the
  live rules. Any future comparison must name its S1 implementation.

## 7. Methods, verification, files

- Framework: as §0. S4/S5 are event-driven by definition (breakout-bar
  close / 15m sweeps) — Phase 2 never put them on a daily grid, so the grid
  change does not apply; Group B reproduced Phase 2 exactly (trade lists
  byte-identical on sorted diff, equity curves identical).
- Verification: accounting identity Σ(size×pnl_net) = final − $1 holds to
  ≤1.6e-15 per strategy in Groups C and D, and exactly 0.000000 for all four
  Group B strategies. Group D: Log-HAR reproduces the published BTC 500-day
  forecasts exactly (max err 0.0); anchor computation matches brute-force
  recomputation on 6 sampled rows. Group C: trade CSV row counts equal
  reported n; equity-curve finals match; S4 cross-check (206 breakouts =
  Phase 2's count) passes. One defect found and fixed mid-run (Group D):
  the Jul-1 04:15 WIB slot fell before the UTC month grid (24 rows, p_long
  NaN); patched with July's own refitted models — re-run changed no headline
  number. Group C flagged the Jun 29–30 prediction hole, found and patched.
- Known limitations: Group B's S1/S8 run on n=8 (see §1); N4's filter is
  in-sample in time; N3 is BTC/BNB only by design; Group C's MTM equity
  curve vs Phase 2's notional approximation (noted, immaterial at these
  sizes); funding guardrail is a no-op in Groups C/D (no funding/OI data in
  spot klines); W-C's HAR boost is applied before the cap-65/anchor caps so
  the caps still bind (spec §5.3). None of these changes the ranking: the
  top 8 strategies sit within $0.049 of each other, and the bottom 2 lose
  by 19–23%.
- Files: spec
  ([strategy-spec-2026-11-27.md](sandbox://workspace/gate-scanner/research/phase6/strategy-spec-2026-11-27.md)),
  Group B
  ([group-b-control-survivors-2026-11-27.md](sandbox://workspace/gate-scanner/research/phase6/group-b-control-survivors-2026-11-27.md)),
  Group C
  ([group-c-new-combinations-2026-11-27.md](sandbox://workspace/gate-scanner/research/phase6/group-c-new-combinations-2026-11-27.md)),
  Group D
  ([group-d-weighted-variants-2026-11-27.md](sandbox://workspace/gate-scanner/research/phase6/group-d-weighted-variants-2026-11-27.md)),
  trade lists, equity curves, signal records and code alongside in
  `~/workspace/gate-scanner/research/phase6/`.
