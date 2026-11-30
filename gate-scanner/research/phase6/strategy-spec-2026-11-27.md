# Phase 6 — Selected-strategies bake-off: strategy specification — 2026-11-27

**Status:** design only. No backtest run, no scanner changes.
**Author:** DESIGN worker. **Date:** 2026-11-27.
**Framework (pinned, same as Phase 2 unless a strategy below says otherwise):**
1x, $1 per strategy in separate accounts, 10% of equity per position, ladder
(max 1 concurrent below $2, +1 per doubling, cap 6), 0.15% round-trip fees,
3 decision slots/day (04:15 / 13:15 / 21:00 WIB), 24 coins only,
1 Jul 2025 → 25 Nov 2026 (Sep 2024–Jun 2025 warmup/training only),
chronological, no lookahead. Paper trade only.

**Strategies in this bake-off (13):** S1 current scanner (control) + top-3
survivors S4, S5, S8 (§1) + 6 new N1–N6 (§2) + 3 weighted variants W-A/W-B/W-C (§3).

**Sources read for this spec (all verified from disk):**
`strategy-bakeoff-2026-11-27.md` (Phase 2), `phase4-leverage-2026-11-27.md`
(Phase 4), `phase3-validation-2026-11-27.md` (Phase 3),
`ml-multitimeframe-2026-11-27.md`, `mdpi-multitimeframe-2026-11-27.md`,
`ml-150-2026-11-27.md`, `har-rv-2026-11-27.md`, `flores-harness-2026-11-27.md`,
`big-move-direction-2026-11-26.md` (tests 5 and 11, cited in §3),
`gate_scan.py` (S1 score, stops, ladder — read, not modified).

---

## 1. Verified top-3 survivor pick

### 1.1 Rule (as briefed)

Top 3 by **combined 1x + 20x final net capital**, among **survivors** only.
Survivors = strategies **not** closed by Phase 3 and **not** burned-out at 20x
(all 3 lives burned in Phase 4). S1 is the control and is not eligible for
the top-3 slots. Combined sum = Phase 2 final net (1x) + Phase 4 final net
(20x, surviving life's final; $0 if all 3 lives burned), both read from the
reports on disk and recomputed below.

### 1.2 Exclusions (verified)

| Strategy | Excluded because |
|---|---|
| S2 COT trio | Phase 3 closed: fresh-data AUC 0.496, net Sharpe −1.02, −26.3% on data it never saw; edge dead before the Sep 2026 freeze. |
| S3 OKX OI | Phase 3 closed: 0.627 AUC was a 16-hour lookahead artefact (OKX 1D OI bars timestamped 16:00 UTC); leakage-free AUC 0.527 (OKX lagged) / 0.472 (1,144 days Gate OI). |
| S6 mom24 fade | Phase 4: 3/3 lives burned (dead by 1 Feb 2026). |
| S7 downside ranking | Phase 4: 3/3 lives burned (dead by 20 Nov 2025). |
| S10 Kitron | Phase 4: 3/3 lives burned (dead by 15 Aug 2026). |
| S1 control | Not eligible for top-3 slots (it is the control). Shown for reference only. |

### 1.3 Arithmetic (recomputed from the two bake-off tables)

| Strategy | Phase 2 (1x) | Phase 4 (20x) | Combined | Eligible? |
|---|---|---|---|---|
| S5 triple-sweep fade | $0.9793 | $2.1036 | **$3.0829** | yes — rank 1 |
| S4 channel-breakout fade | $0.9919 | $1.2904 | **$2.2823** | yes — rank 2 |
| S3 OKX OI | $0.9957 | $1.1031 | $2.0988 | **NO — closed (Phase 3)** |
| S8 wider stops (W80) | $0.9885 | $0.9646 | **$1.9531** | yes — rank 3 |
| S9 TP1 at 1.0R | $0.9835 | $0.7301 | $1.7136 | yes — rank 4 |
| S1 control | $0.9839 | $0.7011 | $1.6850 | no — control |
| S6 mom24 fade | $0.8938 | $0.00 | $0.8938 | no — burned out |
| S2 COT trio | $0.8236 | $0.00 | $0.8236 | no — closed + burned out |
| S7 downside ranking | $0.8107 | $0.00 | $0.8107 | no — burned out |
| S10 Kitron | $0.0044 | $0.00 | $0.0044 | no — burned out |

### 1.4 Pick — CONFIRMED as expected

**Top 3 survivors: S4 channel-breakout fade, S5 triple-sweep fade, S8 wider
stops (W80).** S9 is first alternate ($1.7136).

**Two caveats the backtest workers must carry, not hide:**
1. **The S3 exclusion decides the third slot.** If S3 had not been closed by
   Phase 3, its combined $2.0988 would beat S8's $1.9531 and take rank 3.
   S8 is in only because S3's signal was proven to be a lookahead artefact.
   The pick is correct under the rule; it is not robust to re-admitting S3.
2. **The combined sum flatters S4 and S5.** Their 20x finals each cost a
   burned second $1 life: return on deployed capital is S4 −35.5%
   ($1.2904 out on $2.00 in) and S5 +5.2% ($2.1036 on $2.00, after an 80.7%
   max drawdown). The rule as briefed uses final net capital, so the pick
   stands — but the Phase 6 report must show return-on-deployed alongside
   final capital for S4/S5, as Phase 4 did.
3. S8 at 20x is not a wider-stops strategy: all 42 of its stops were
   tightened by the 20x SL cap (Phase 4). Its Phase 6 run is 1x, where the
   W80 stop is real (per-coin 80%-survival distances from warmup only,
   `w80.json` in the Phase 2 bake-off folder).

### 1.5 Survivor definitions (unchanged from Phase 2 — implement from the Phase 2 report + code)

- **S1 control:** per-coin ensemble (XGB 120 trees depth 3 + LightGBM +
  LogReg, 10 price features, monthly expanding refits, walk-forward accuracy
  gate ≥50% or ML off that month). Tier-1 gates: confidence ≥68, expected
  directional 24h move ≥1.5%, exp/SL ≥1.0, EV >0, monthly bias agrees or
  neutral. Stops v3 wick + v9 OB + v10 vol-scaled. Ladder TP1 1.5R 40% /
  TP2 2.5R 35% / TP3-or-time-stop 25%. Decision slots 04:15/13:15/21:00 WIB
  (Phase 2 used a daily midnight grid as a stated adaptation; Phase 6 uses
  the 3 slots, per the framework — workers must state which grid they used
  if they deviate). Funding-neutral.
- **S4 channel fade:** `channel_test.detect()` on 1h (2-bar fractals, 3+3
  swings, least-squares lines). Fade at breakout-bar close, stop = breakout
  extreme + 0.5×ATR14, TP1 = 1.0R full exit, else stop, else 24-bar close.
  Phase 2: 206 breakouts, 189 traded, win 54.5%, gross $1.0204 / net $0.9919.
- **S5 triple sweep:** 15m sweeps (wick beyond prior-20 swing high/low,
  close back inside) on category triples (7 triples; PEPE/SOL/LINK excluded
  — no triple partners), same-hour arm only (last-sweep bars span ≤3 bars),
  fade, race +1.5% before −1% over 96×15m bars, timeout = 0R. Phase 2:
  9,801 signals, 1,658 traded, gross $1.2490 / net $0.9793.
- **S8 W80:** identical entries to S1 (same 33 trades in Phase 2), SL
  replaced by the per-coin 80%-survival distance computed on warmup only
  (Sep 2024–Jun 2025; BTC 3.18% / ETH 4.67% / BNB 3.46% / PEPE 8.56% /
  SOL 5.13% / LINK 6.30%, alts 5.5–8.5% — reuse `w80.json`, do not recompute
  on the test window). Same ladder exits as S1 otherwise.

---

## 2. Six new strategies (N1–N6)

### 2.0 Evidence base — what is actually allowed, and how strong it is

All six are built only from components measured in the reports below.
**Every ML component below is at or near chance for 24h direction
(AUC 0.52–0.55). None is a proven edge.** All six are therefore
**EXPLORATORY**; N3 and N4 carry an additional WEAK flag (see their sections).
No strategy below uses OKX OI, COT, tweets, or candlestick/pattern features
as a direction input (all excluded per brief).

| Component | Evidence (honest number only) | Source |
|---|---|---|
| **A. Multi-TF ML (h1+h4 / HGB)** | Pooled dir24 AUC **0.548** [0.542, 0.554], acc 0.538 vs 0.504 baseline; per-coin best 0.518–0.552. Combined beats best single TF by only +0.009 pooled. 4h features dominate importance (vol_regime, dist_ma, %B, ATR ratio, mom24); 15m features near-zero everywhere. Shuffled 0.75–0.78 is leakage. | ml-multitimeframe |
| **B. MDPI pipeline (37 feats, XGB/LogReg)** | Best honest purged AUC **0.534** (XGB, y24) / LogReg y_sltp 0.529–0.531, vs paper's 0.6087. Net DSR 0.000–0.001. Event backtest gross +54% XGB but net −98% at p≥0.7/≤0.3, SL 1% / TP 2% — **do NOT copy that event rule** (turnover kills it). Unshifted HTF candles inflate AUC +0.13 to +0.24 — as-of join is mandatory. | mdpi-multitimeframe |
| **C. ML-150 HGB** | HGB AUC **0.551** on n=200 (0.572 on n=150), acc 0.545; top features %B, RSI14, vol ratios, exp_sl_ratio. BUT n=150–200 only, majors only, unstable across sets (RF 0.594→0.491, LogReg 0.537→0.420 when 50 points added). Direction target AUC 0.39–0.48 (below chance). | ml-150 |
| **D. HAR magnitude (Log-HAR)** | Pooled OOS RMSE **1.051pp** (Log-HAR) vs yesterday-only 1.211pp (−10.7% pooled; −13.8% BTC). Top-quartile forecast-σ days: P(≥3% move) **33.6% vs 22.9% base**. **Magnitude ONLY — never a direction signal.** HAR-σ stop LOSES to v10 (52.1% vs 58.1% survival at matched width) — HAR must NOT set stops. Validated use: sizing / vol filter only. HAR+unexpected volume: null (−0.4%). | har-rv |
| **E. Scanner ensemble (Flores)** | Purged AUC **0.524–0.529**, accuracy never beats majority baseline on any coin, net DSR 0.001 (N=50) / 0.000 (N≥200). Shuffled 0.609 is leakage. | flores-harness |
| **F. BTC/BNB downside ranking** | big_down LogReg AUC **0.656 (BTC) / 0.696 (BNB)** in the multi-TF chronological test, ranking-only (accuracy at baseline, no hit-rate lift) — **but collapsed to 0.539/0.511 on fresh data** (Phase 2 S7 / Track B fresh test), and S7 generalised to 24 coins lost 19% at 1x and burned all 3 lives at 20x. Any use must be FLAGGED weak/exploratory and restricted to BTC/BNB. | ml-multitimeframe; strategy-bakeoff (S7) |
| **G. Survivor patterns (S4/S5/S8 mechanics)** | S4 gross $1.0204 (189 trades, win 54.5%); S5 gross $1.2490 (1,658 trades, win 43.8%); S8 W80 distances (warmup-only). Used below only as entry/exit mechanics combined with an ML component — never standalone (that would just re-run S4/S5/S8). | strategy-bakeoff |

### 2.0.1 Cross-cutting implementation rules for N1–N6

- **Universe / extrapolation warning.** Components A, B, D, F were measured
  on **6 coins only** (BTC/ETH/BNB/PEPE/SOL/LINK). The Phase 6 universe is
  24 coins, and 15m/1h/4h klines exist for all 24 in
  `~/workspace/gate-scanner/research/data/`, so every feature below is
  computable for all 24 with the same code. Workers MUST: (a) train pooled
  across all 24 coins (monthly expanding refits, purge 48h — train rows
  t ≤ refit date − 48h), (b) **report the 6-coin subset result alongside
  the 24-coin pooled result** for every N strategy, so the validated subset
  stays visible and the 24-coin extension is honestly labelled extrapolation.
- **Model refits:** monthly expanding refits on rows ending ≥2 days before
  the refit month (same purge rule as Phase 2 S1). No shuffled CV anywhere;
  no in-sample or shuffled number may be reported as evidence.
- **Decision slots:** 04:15/13:15/21:00 WIB; signals use closed bars only as
  of the slot. One open position per coin at a time; ladder and fees per the
  pinned framework unless a strategy states otherwise.
- **Stops:** v3 wick + v10 vol-scaled stops (exact `gate_scan.py` formulas:
  v3 = max(1.5×ATR14%, p90 adverse 1h wick 72h + 0.5×ATR, 0.5%);
  vol_factor = clip(max(own 24h/30d ratio, market BTC/ETH/BNB mean ratio),
  1.0, 2.5)) apply to every N strategy **except** where its section states a
  different stop (N2/N6 use the S4 stop; N3 adds a v10 cap to a close exit).
  v9 OB stops: apply only where stated (N1, N4, N5 use the S1 ladder incl.
  v9; N2, N3, N6 do not — their exits are defined in full below).
- **RAM note:** precompute each feature frame ONCE and share it across the
  N strategies that use it (MDPI 37-feat frames, multi-TF 27-feat frames,
  HAR daily forecasts). Do not hold 15m + 1h + 4h frames for all 24 coins
  in memory at once; build per coin, cache to disk (npz/pkl), free before
  the next coin. Heaviest: N1/N2/N5 (monthly pooled HGB/XGB refits);
  lightest: N3 (2 coins). See §4.

---

### N1 — Multi-TF HGB + HAR sizing ("MTF-HGB-HAR")

- **Components:** A (multi-TF HGB dir24) + D (HAR magnitude as sizing + vol gate).
- **Signal:** pooled HGB (max_depth=3, max_iter=200, lr=0.1, fixed
  random_state=0) on the 27 multi-TF features (9 per timeframe — mom6,
  mom24, rsi14, pctb, atr_ratio, dist_ma, vol_ratio, vol_regime, ret1 — on
  15m/1h/4h; 4h bars count only after close, asof-merged backward onto the
  1h grid), target dir24 (close[t+24h] > close[t]). Monthly expanding
  refits, purge 48h. Trade LONG if p ≥ 0.60, SHORT if p ≤ 0.40, at the
  decision slots. (Thresholds follow the S2/S3 convention; the measured
  best cell is h1+h4/HGB — workers use the full 27-feature set as in the
  report's "all three" set, and report the h1+h4-only variant as a
  sensitivity line if cheap, not as a second strategy.)
- **HAR gate (magnitude only):** compute Log-HAR daily σ̂ per coin
  (250-day rolling window — see note below — refit daily, forecast made at
  previous midnight, available all day). Skip the trade if σ̂ is in the
  **bottom quartile** of that coin's trailing-90-day σ̂ distribution
  (quiet days: P(≥3% move) is at/below base, nothing to win).
- **HAR sizing:** position = 10% of equity × size_factor, where
  size_factor = clip(median σ̂ trailing 30d / σ̂_t, 0.5, 2.0). Size rises
  when forecast vol is low relative to its own recent median, falls when
  high — i.e. size ∝ 1/σ̂, capped so notional stays within 5–20% of equity.
  HAR never sets the stop and never picks direction.
- **Exits:** S1 ladder exactly (TP1 1.5R 40% / TP2 2.5R 35% /
  TP3-or-time-stop 25%, 24h time stop, v3+v10 stops + v9 OB where
  affordable at the 1.0 ratio bar).
- **Why this combination:** the best measured dir24 AUC (0.548) paired with
  the only validated magnitude model, used in its only validated role
  (sizing/filter). Tests whether sizing by forecast vol rescues a
  near-chance direction model.
- **HAR window note:** the HAR report used a 500-day rolling window, but
  Sep 2024–Jun 2025 warmup is only ~300 days, so a 500-day window cannot
  produce forecasts at the 1 Jul 2025 start. Use the report's validated
  **250-day rolling** robustness variant instead (pooled RMSE −15.6% vs
  yesterday-only; Log-HAR −18.6%). First forecast available ~May 2025.
  State this adaptation in the Phase 6 report; do not silently use a
  shorter unvalidated window.

### N2 — MDPI XGB filter on the channel fade ("MDPI-XGB + S4 fade")

- **Components:** B (MDPI XGB y24) + G (S4 channel-fade entry/exit mechanics).
- **Signal:** S4 fade entries exactly as Phase 2 (`channel_test.detect()`
  on 1h; fade at breakout-bar close). Take the fade **only if** the MDPI
  XGB (200 trees, depth 6, lr 0.1, subsample 0.9; 37 price-agnostic features
  across 15m/4h/1d/3d with honest as-of join — each timeframe indexed by bar
  CLOSE time, `merge_asof(backward)`; monthly expanding refits, purge 48h)
  agrees with the fade direction at p ≥ 0.55 for that direction (p_long ≥
  0.55 for a long fade, p_long ≤ 0.45 for a short fade). If MDPI disagrees
  or is neutral, skip — no trade.
- **Exits:** S4 exactly — stop = breakout extreme + 0.5×ATR14, TP1 = 1.0R
  full exit, else stop, else 24-bar close. No v10 scaling, no v9 OB, no
  ladder split (S4 is a full-exit strategy).
- **Sizing:** flat 10% of equity (no HAR sizing — isolates the MDPI filter).
- **Why this combination:** S4 has the best Phase 2 gross edge among
  survivors ($1.0204, win 54.5%) and MDPI-XGB is the second-best honest
  AUC (0.534). Tests whether a second, independent near-chance model
  filtering a pattern entry beats either alone. Note the MDPI event
  backtest's −98% net is NOT this strategy: that rule traded p≥0.7/≤0.3
  with SL 1%/TP 2% at high turnover; N2 trades only on S4 breakouts
  (~200 signals in-window) with S4 exits.

### N3 — Downside-rank shorts + HAR magnitude gate ("Downside-HAR shorts") — ⚠️ WEAK / EXPLORATORY

- **Components:** F (BTC/BNB downside ranking) + D (HAR magnitude gate).
- **Universe restriction (deliberate, evidence-bound): BTC and BNB ONLY.**
  The ranking signal was measured only on BTC/BNB (0.656/0.696); it
  collapsed on fresh data (0.539/0.511) and its 24-coin generalisation (S7)
  lost 19% at 1x and burned all 3 lives at 20x. Extending it to 24 coins
  again would repeat S7, not test anything new. Workers report BTC/BNB
  only; do not pool with the other 22 coins.
- **Signal:** per-coin LogReg (StandardScaler, C=1.0) on the scanner's 10
  price features, target big_down (next-24h ≤ −3%), monthly expanding
  refits, purge 48h. SHORT only, only when the coin's predicted big_down
  probability is in the **top decile** of its training-window predicted
  probabilities (same cutoff rule as Phase 2 S7). No longs.
- **HAR gate:** take the short only if that coin-day's Log-HAR forecast σ̂
  is in the **top half** of its trailing-90-day distribution (big-move days
  are where a downside-rank signal can pay; pooled P(≥3%) 33.6% top-quartile
  vs 22.9% base).
- **Exits:** 24h close (S7's exit, kept to isolate the signal) **plus** a
  v10 stop as a loss cap (v3×vol_factor, same formulas as §2.0.1; if the
  stop triggers first, exit there). No ladder split, no TP (the signal is a
  ranking, not a target — a TP would invent precision it does not have).
- **Sizing:** flat 10% of equity.
- **FLAG:** weakest direction evidence of the six. Fresh-data AUC
  0.539/0.511 is chance; the multi-TF 0.656/0.696 did not survive fresh
  data. If N3 loses, it confirms the collapse; if it wins, the win is on
  n≈2 coins and must be reported with its trade count, not as a general
  downside edge.

### N4 — ML-150 HGB filter on S1 signals + MDPI agreement ("Sweep-point HGB + MDPI") — ⚠️ WEAK / EXPLORATORY

- **Components:** C (ML-150 HGB win-probability) + B (MDPI XGB agreement) +
  S1 entries (the filter applies to S1 signals; S1 itself is the base).
- **Signal:** start from the S1 Tier-1 signals (reuse
  `signals_s1.json` from the Phase 2 bake-off folder — 42 signals in-window;
  do NOT regenerate S1 signals). Trade a signal **only if BOTH**:
  (a) the ML-150 HGB (max_depth/iter/lr as in `ml-150/train.py`; 54 scanner
  features incl. %B, RSI14, vol ratios, exp_sl_ratio; trained on the
  n=200 sweep points — the n=150 set plus the 50 re-run points — with
  repeated stratified 5-fold CV for the reported AUC, final model fit on
  all 200 for scoring) predicts win probability ≥ 0.50 for that signal; and
  (b) MDPI XGB y24 agrees with the signal direction at p ≥ 0.55
  (p_long ≥ 0.55 for LONG, ≤ 0.45 for SHORT).
  If either fails, skip. Direction and side come from S1, never from the
  filters.
- **Exits / sizing:** S1 ladder exactly (TP1 1.5R 40% / TP2 2.5R 35% /
  TP3-or-time-stop 25%, v3+v10+v9 stops). Flat 10% of equity.
- **FLAG — most evidence-light of the six, by design:** ML-150 rests on
  n=150–200 majors-only sweep points (random moments, not actionable
  setups; setup rate 0/200), its ranking flips when 50 points are added
  (RF 0.594→0.491), and the filter leaves only ~10–20 expected trades from
  42 S1 signals — small-n by construction. Report N4 with its trade count
  prominent; a "win" on <20 trades proves nothing. Included because the
  brief requires 6 combinations from the highest-scoring components and
  this is the only defensible use of the ML-150 component (as a filter on
  real signals, never as a standalone entry rule).

### N5 — Dual-model agreement ("Ensemble + MDPI agreement")

- **Components:** E (scanner ensemble, Flores) + B (MDPI XGB y24).
- **Signal:** at each decision slot, per coin, compute BOTH models on
  closed bars only: (i) scanner ensemble soft vote p_ens (XGB 120 trees
  depth 3 + LightGBM + LogReg, 10 price features 1h, monthly expanding
  refits, purge 48h); (ii) MDPI XGB p_mdpi (37 features, as in N2).
  Trade LONG only if p_ens ≥ 0.60 **and** p_mdpi ≥ 0.60; SHORT only if
  p_ens ≤ 0.40 **and** p_mdpi ≤ 0.40. No S/R, structure, funding, or tier
  gates — this is a pure two-model agreement test, deliberately without
  the S1 score, so agreement itself is what is measured.
- **Exits:** S1 ladder exactly (TP1 1.5R 40% / TP2 2.5R 35% /
  TP3-or-time-stop 25%, v3+v10 stops + v9 OB where affordable).
- **Sizing:** flat 10% of equity.
- **Why this combination:** the two best-documented near-chance models
  (0.524–0.529 and 0.534 purged AUC) with different feature sets (10
  1h price features vs 37 multi-timeframe indicator features). If two
  independent coin flips agreeing beat either alone, it shows here; if
  agreement just halves the trade count without improving win rate, that
  is the result. Report the agreement rate and the single-model
  counterfactual trade counts (how many signals each model alone would
  have given) so the filter's cost is visible.

### N6 — HAR magnitude gate + channel fade + W80 stops ("Magnitude fade")

- **Components:** D (HAR magnitude gate) + G (S4 fade entry) + G (S8 W80 stops).
- **Signal:** S4 fade entries exactly as Phase 2, taken **only on days
  where that coin's Log-HAR forecast σ̂ is in the top quartile** of its
  trailing-90-day distribution (the magnitude flag: pooled P(≥3% move)
  33.6% vs 22.9% base — fade targets are 1.0R, so volatile days are where
  the race is winnable). No direction model is used at all — this is the
  no-ML control among the six: pattern + magnitude only.
- **Exits:** S4 race (TP1 = 1.0R full exit, else stop, else 24-bar close)
  but with the stop replaced by the **W80 distance** (warmup-only per-coin
  80%-survival distance from `w80.json`, same values as S8) instead of
  S4's breakout-extreme + 0.5×ATR stop. R is therefore measured off the
  W80 stop: TP1 = entry ± 1.0 × W80 distance in the fade direction.
- **Sizing:** flat 10% of equity (HAR used as gate only, to isolate the
  gate from the sizing effect tested in N1).
- **Why this combination:** pairs the two non-ML components that each
  survived their own test in some form (S4's fade race; HAR's magnitude
  flag; W80's survival gain) with no direction model anywhere. If N6
  matches or beats the ML-carrying N strategies, the lesson is that the ML
  components add nothing over pattern + magnitude.

### 2.1 New-strategy summary (one line each, for the coordinator)

| # | Name | Components | Sizing input |
|---|---|---|---|
| N1 | Multi-TF HGB + HAR sizing | A multi-TF HGB dir24 + D HAR (gate + sizing) | 10% × clip(median σ̂₃₀/σ̂_t, 0.5, 2.0); skip bottom-quartile σ̂ days |
| N2 | MDPI-XGB + S4 fade | B MDPI XGB y24 + G S4 fade mechanics | Flat 10%; MDPI agreement (p≥0.55) gates S4 entries |
| N3 ⚠️ | Downside-HAR shorts (BTC/BNB only) | F downside ranking + D HAR top-half gate | Flat 10%; shorts only, top-decile big_down prob |
| N4 ⚠️ | Sweep-point HGB + MDPI (S1 filter) | C ML-150 HGB + B MDPI agreement, on S1 signals | Flat 10%; both filters must pass (~10–20 trades expected) |
| N5 | Ensemble + MDPI agreement | E scanner ensemble + B MDPI XGB | Flat 10%; both p≥0.60 / ≤0.40 required |
| N6 | Magnitude fade | D HAR top-quartile gate + G S4 fade + G W80 stops | Flat 10%; HAR gate only, no direction model |

---

## 3. Three weighted variants of S1 (W-A, W-B, W-C)

### 3.0 Current S1 score — verified from `gate_scan.py` (read 2026-11-27)

The confidence score is a 100-point weighted sum, computed per side
(LONG/SHORT), winner takes its total as confidence:

| Component | Weight | Code rule (verbatim substance) |
|---|---|---|
| ML ensemble | **35** | `min(35, p_long×35)` to LONG, `min(35, (1−p_long)×35)` to SHORT — only if walk-forward accuracy ≥ 50% (`ml_edge_ok`); otherwise ML weight is NOT applied and confidence caps at 65. |
| S/R reaction | **30** | +30 to the side the monthly level supports (price ≥ support → LONG; price ≤ resistance → SHORT); else +15 to the VWAP side. |
| Structure (MSS/FVG) | **20** | RSI-driven: RSI > 55 → +20 LONG; RSI < 45 → +20 SHORT; else +10 each side. |
| Funding / OI | **15** | OI rising + funding ≤ 0.05% → +15 LONG (mirror for SHORT); else +7 each side. |
| Funding guardrail | −15pp (separate) | LONG vs funding > +0.05% (or SHORT vs < −0.05%) subtracts 15pp from confidence after scoring. NOT part of the 100 points. |
| Anchor cap | cap (separate) | No anchor, or anchor age N > 168h, caps confidence at 67.9% (stale block). NOT part of the 100 points. |

Other S1 elements are **unchanged in all three variants** unless stated:
Tier-1 gates (conf ≥ 68, exp ≥ 1.5%, exp/SL ≥ 1.0, EV > 0, bias agrees or
neutral), stops (v3 + v9 OB + v10), ladder exits, decision slots, funding
guardrail, anchor cap, and the cap-65 rule when ML is off. **The ML
ensemble inside (XGB+LGBM+LogReg soft vote, 10 features, monthly refits)
is unchanged in all three variants — no variant alters the ensemble's own
weights or features.** Each variant changes only the score function.

### 3.1 Evidence the reweighting must respect

- **ML ranks direction the wrong way (univariate):** big-move-direction
  test 11 — every ML feature rank-orders next-24h direction the wrong way
  (all top−bottom spreads negative). The multivariate ensemble is no
  better: purged AUC 0.524–0.529, accuracy never beats baseline, net DSR
  ~0 (Flores). ML-150 direction AUC 0.39–0.48 (below chance). → **ML
  weight down in every variant that touches weights.**
- **Monthly S/R bias is at base rate:** test 5 — bias predicts direction
  50.5% (n=685) vs 51.2% base; on big days 51.1%. The bias *gate* is
  unproven; the 30-point S/R *reaction* component is a different rule
  (price vs level), but it rests on the same monthly levels, so a cut to
  S/R is justified and an increase is not.
- **RSI / %B are the least-useless features:** ML-150 permutation importance
  puts %B and RSI14 at the top on both sets and all three models (drops
  only +0.02–0.05 AUC — tiny and unstable, but the only features that rank
  first twice). → **structure weight up** is the only increase with any
  (weak) support.
- **Anchor freshness and sweep+HTF are unweighted in the score today:**
  freshness exists only as a hard cap (N > 168h → 67.9%); sweep/channel
  signals (S4/S5 — the top survivors) are not in the score at all. ML-150's
  weight search gave freshness weight 0 in both sets (nested CV) — so
  adding a freshness *score* is a hypothesis, not a measured win, and must
  be labelled as such where used (W-C). The pattern component has stronger
  standing: S4/S5 are the two best combined-capital survivors.
- **Funding-OI 15% rests partly on an artefact:** its OI half uses OI
  change; Phase 3 proved the OKX OI signal was a timestamp artefact
  (leakage-free AUC 0.527/0.472). Gate OI history exists (1,144 days) but
  was never shown to predict direction either (Gate OI AUC 0.472). No
  variant may increase the funding-OI weight; W-B removes it outright.

### 3.2 W-A — weight ratio only (components unchanged)

| Component | Current | **W-A** |
|---|---|---|
| ML ensemble | 35 | **20** |
| S/R reaction | 30 | **25** |
| Structure (RSI/mom) | 20 | **40** |
| Funding / OI | 15 | **15** |
| **Total** | 100 | **100** |

- **What changed:** ratios only. ML 35→20 (wrong-way univariate ranks;
  purged AUC 0.524–0.529; DSR ~0 — the largest weight sat on the weakest
  input). S/R 30→25 (bias 50.5% vs 51.2% base — trim, don't remove; the
  reaction rule is not the bias rule). Structure 20→40 (RSI/%B are the only
  features topping ML-150 importance on both sets). Funding/OI unchanged
  at 15 (no evidence either way; its OI half is suspect but the funding
  half and the separate −15pp guardrail are untouched).
- **Mechanics kept:** cap-65 rule when ML is off (max rules-only score is
  now 25+40+15 = 80, so the 65 cap still binds and Tier-1 ≥68 still needs
  ML — state this; do not silently let rules-only setups pass). Funding
  guardrail −15pp, anchor cap 67.9%, Tier-1 gates, stops, ladder all
  unchanged. ML ensemble itself unchanged.

### 3.3 W-B — components only (weights unchanged: 35 / 30 / 20 / 15)

| Slot (weight) | Current component | **W-B component** |
|---|---|---|
| 35 | ML ensemble | **ML ensemble (unchanged)** |
| 30 | S/R reaction | **S/R reaction (unchanged)** |
| 20 | Structure (RSI/mom) | **Structure (unchanged)** |
| 15 | Funding / OI | **Downside ranking (NEW)** |

- **What changed:** one component swapped, weights identical. The 15-point
  funding/OI slot is replaced by a **downside-ranking** slot: per-coin
  big_down LogReg (10 price features, monthly refits, purge 48h — same
  model as N3/S7). Scoring per side: if the coin's big_down probability is
  in the **top decile** of its training-window distribution → +15 to SHORT
  (downside evidence supports the short side); if in the **bottom decile**
  → +15 to LONG; otherwise +7 to each side (mirrors the current funding/OI
  fallback split). The funding **guardrail** (−15pp) stays exactly as is —
  only the 15-point scored component is replaced; funding is not scored
  anymore.
- **FLAG:** the replacement component failed fresh validation
  (0.539/0.511, S7 burned all 3 lives at 20x). W-B is exploratory: it tests
  whether downside-rank *inside* the S1 score (as a 15% tilt, not a
  standalone short rule) behaves differently from S7's standalone use.
  Workers must report W-B's BTC/BNB-only subset alongside the pooled
  result, as for N3.
- **Mechanics kept:** everything else identical to S1, including cap-65
  when ML is off and the anchor cap. ML ensemble unchanged.

### 3.4 W-C — both (new weights AND new components)

| Slot | Current | **W-C** |
|---|---|---|
| ML ensemble | 35 | **15** |
| S/R reaction | 30 | **20** |
| Structure (RSI/mom) | 20 | **25** |
| Funding / OI | 15 | **0 — removed** |
| Downside ranking | — (not present) | **15** (same scoring rule as W-B §3.3) |
| Pattern agreement (sweep + HTF) | — (not present) | **15** (see below) |
| HAR magnitude boost | — (not present) | **+10 to winning side only, post-side** (see below) |
| **Directional total** | 100 | **90 (+10 boost = 100 max)** |

- **Pattern agreement (+15, NEW):** +15 to the side that a pattern signal
  agrees with in the last 24h — a channel-breakout fade signal (S4
  detector, fade direction) or a triple-sweep signal (S5 detector,
  same-hour arm, fade direction) in the trade's direction. No agreeing
  pattern signal → +0 (no fallback split — absence of a pattern is neutral,
  not evidence). If both a fade-long and fade-short signal fired in 24h
  (opposite directions), score +0 for both sides. This is the component
  with the strongest standing of the new ones: S4/S5 are the top-2
  combined-capital survivors.
- **HAR magnitude boost (+10, NEW, post-side):** after the side is chosen,
  if that coin-day's Log-HAR forecast σ̂ is in the **top quartile** of its
  trailing-90-day distribution, add +10 to the winning side's confidence
  (magnitude makes a directional call worth more; HAR never picks the
  side). Cap total confidence at 100. Bottom three quartiles: +0.
  (HAR window: 250-day rolling Log-HAR, as in N1 §2.0.1 note.)
- **Anchor freshness — NOT added as a score:** considered and rejected as
  a scored component. ML-150's nested-CV weight search gave freshness
  weight 0 on both sets, and freshness already acts as a hard cap
  (N > 168h → 67.9%). Adding points for it would double-count the cap
  with no measured support. The cap stays unchanged. Workers: do not add a
  freshness score to W-C.
- **Weights rationale:** ML 35→15 (steepest cut — wrong-way ranks + DSR ~0;
  kept at 15, not 0, so the ensemble still gates Tier-1 via the cap-65
  rule and EV). S/R 30→20 (bias at base rate). Structure 20→25 (RSI/%B
  least-useless). Funding/OI removed (OI artefact; funding kept only as
  the separate guardrail). Downside-rank 15 (W-B's swap, kept). Pattern 15
  (top survivors' signals, previously unweighted).
- **Mechanics kept:** cap-65 when ML off (max without ML = 20+25+15+15 =
  75 + possible +10 HAR boost = 85, so the 65 cap still binds — state
  this). Funding guardrail −15pp, anchor cap 67.9%, Tier-1 gates, stops,
  ladder unchanged. ML ensemble itself unchanged.

### 3.5 Variant summary (one line each)

| # | Name | What changed | New weights |
|---|---|---|---|
| W-A | Ratio-only reweight | Ratios only: ML↓, S/R↓, structure↑; funding/OI unchanged; components identical | ML 20 / S/R 25 / structure 40 / funding-OI 15 |
| W-B | Component swap only | Funding/OI 15% → downside-ranking 15% (top/bottom-decile big_down prob); weights identical | ML 35 / S/R 30 / structure 20 / downside-rank 15 |
| W-C | Both | ML↓, S/R↓, structure↑, funding/OI removed, downside-rank 15 added, pattern-agreement 15 added, HAR top-quartile +10 boost to winning side | ML 15 / S/R 20 / structure 25 / downside-rank 15 / pattern 15 / HAR boost +10 (max 100) |

---

## 4. Implementation notes for the backtest workers

1. **Shared precomputation (RAM is tight — do this first).** Build once,
   cache to disk, reuse across strategies: (a) MDPI 37-feature frames per
   coin (`mdpi-pipeline/features.py` — reuse verbatim, incl. the as-of
   join; assert the shifted-vs-unshifted check on one coin before trusting
   any MDPI AUC); (b) multi-TF 27-feature frames per coin
   (`ml-multitimeframe` feature definitions); (c) Log-HAR daily forecasts
   per coin (250-day rolling, `har-rv/har.py`); (d) S4 breakout list per
   coin (`channel_test.detect()`); (e) W80 distances (`w80.json` — reuse,
   do not recompute on test data). Process per coin, write cache, free
   memory before the next coin. **Heaviest:** N1 (pooled HGB monthly refits
   on 27 feats × 24 coins), N2/N5 (MDPI frames + XGB refits). **Lightest:**
   N3 (2 coins), N4 (reuses `signals_s1.json`, no signal regeneration).
   N5's dual-model refits roughly double N1's model cost — run it after N1
   reuses the ensemble predictions if the harness allows caching OOS
   probabilities per model per month.
2. **Do not re-derive thresholds from the test window.** All thresholds
   above (p ≥ 0.60/≤ 0.40, top-decile cutoffs from *training* windows,
   HAR quartiles from *trailing-90-day* distributions, W80 from warmup
   only) are fixed before the test window or computed from trailing data
   only. Any threshold tuned on Jul 2025–Nov 2026 is lookahead — flag it
   if found.
3. **Report per strategy (minimum):** final net capital, gross, trades,
   win rate (net), max DD, skipped count, plus: 6-coin subset final (N1,
   N2, N4, N5, W-B, W-C — the ML components' validated universe),
   BTC/BNB-only final (N3, W-B downside component), agreement/filter
   pass rates (N2: % of S4 signals passing MDPI; N4: % of 42 S1 signals
   passing both filters; N5: agreement rate + single-model counterfactual
   counts), and for S4/S5 return-on-deployed alongside final capital.
4. **Known non-issues (do not re-litigate):** S3/S2 are closed — no worker
   should re-run them as controls. Funding is neutral outside Jun–Nov 2026
   (Gate funding wall) — state it, as Phase 4 did. Spot klines, not perps,
   throughout (funding-neutral by construction except where noted).
5. **What this spec deliberately does NOT include:** leverage (Phase 6 is
   the 1x framework; Phase 4 already answered 20x), COT/tweets/candlestick
   features, OKX OI in any form, a HAR-based stop, the MDPI event rule
   (p≥0.7/≤0.3, SL 1%/TP 2%), Kitron-style 15m every-bar trading, and any
   change to the live scanner.

---

## 5. Deliverable checklist (for the coordinator)

- [x] §1: top-3 pick verified with arithmetic (S5 $3.0829, S4 $2.2823,
  S8 $1.9531; S9 first alternate $1.7136; S3 $2.0988 excluded by Phase 3
  closure — the exclusion decides the third slot).
- [x] §2: N1–N6, each combining 2+ allowed components, each with signal
  definition, thresholds, stops, exits, sizing, data/timeframe, and slots.
  N3 and N4 flagged WEAK/exploratory; all six flagged exploratory (no
  component exceeds AUC 0.55 honest).
- [x] §3: W-A (ratio only), W-B (components only), W-C (both), with exact
  weights, component definitions, and evidence justification per change.
  ML ensemble unchanged in all three (stated explicitly).
- [x] §4: implementability notes incl. RAM, shared precomputation, and
  the 6-coin-extrapolation reporting requirement.
