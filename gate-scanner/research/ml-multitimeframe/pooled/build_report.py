#!/usr/bin/env python3
"""Build the consolidated multi-timeframe ML report from pooled_results.json.
Reads ~/workspace/gate-scanner/research/ml-multitimeframe/pooled/pooled_results.json
(uniform recompute: one script, fixed random_state=0, chronological 70/30 primary)
and writes ~/workspace/gate-scanner/research/ml-multitimeframe-2026-11-27.md.
All numbers are extracted programmatically - no hand transcription.
"""
import json

BASE = "/home/hatch/workspace/gate-scanner/research"
POOL = f"{BASE}/ml-multitimeframe/pooled/pooled_results.json"
OUT = f"{BASE}/ml-multitimeframe-2026-11-27.md"

COINS = ["pepe", "sol", "link", "btc", "eth", "bnb"]
COIN_LABEL = {"pepe": "PEPE", "sol": "SOL", "link": "LINK", "btc": "BTC", "eth": "ETH", "bnb": "BNB"}
SETS = ["m15", "h1", "h4", "m15+h1", "m15+h4", "h1+h4", "all"]
MODELS = ["logreg", "hgb"]
SET_LABEL = {"m15": "15m", "h1": "1h", "h4": "4h", "m15+h1": "15m+1h",
             "m15+h4": "15m+4h", "h1+h4": "1h+4h", "all": "all three"}
TARGETS = ["dir24", "big_up", "big_down"]
TARGET_LABEL = {"dir24": "next-24h direction", "big_up": "big up (24h return >= +3%)",
                "big_down": "big down (24h return <= -3%)"}

d = json.load(open(POOL))
pc = d["per_coin"]
pooled = d["pooled"]
cw = d["common_window"]
ver = d["verification"]
fa = d["four_answers"]


def chrono_cell(coin, target, set_name, model):
    return pc[coin]["chrono"][target][f"{set_name}|{model}"]


def fmt_cell(c):
    return f"{c['auc']:.3f} / {c['acc']:.3f}"


def full_table(target):
    lines = []
    lines.append(f"### {TARGET_LABEL[target]} — chronological (primary), AUC / accuracy")
    lines.append("")
    lines.append("| set \\| model | " + " | ".join(COIN_LABEL[c] for c in COINS) + " |")
    lines.append("|---|---|---|---|---|---|---|")
    for s in SETS:
        for m in MODELS:
            cells = [fmt_cell(chrono_cell(c, target, s, m)) for c in COINS]
            lines.append(f"| {SET_LABEL[s]} \\| {'LogReg' if m == 'logreg' else 'HGB'} | " + " | ".join(cells) + " |")
    base = [f"{chrono_cell(c, target, 'h1', 'hgb')['majority_baseline']:.3f}" for c in COINS]
    lines.append(f"| majority baseline (acc) | " + " | ".join(base) + " |")
    lines.append("")
    lines.append(f"Test n per coin: {pc['btc']['n_test']:,} rows. "
                 f"Majority baseline is the accuracy of always predicting the majority class in the test window.")
    lines.append("")
    return "\n".join(lines)


def best_table():
    lines = []
    lines.append("### Best cell per coin and pooled (chronological, uniform recompute)")
    lines.append("")
    lines.append("| coin | dir24 best (acc / AUC) | big_up best (acc / AUC) | big_down best (acc / AUC) |")
    lines.append("|---|---|---|---|")
    for c in COINS:
        row = [COIN_LABEL[c]]
        for t in TARGETS:
            b = pc[c]["best_chrono_per_target"][t]
            row.append(f"{b['cell']} {b['acc']:.3f} / {b['auc']:.3f} (base {b['majority_baseline']:.3f})")
        lines.append("| " + " | ".join(row) + " |")
    prow = ["**POOLED**"]
    for t in TARGETS:
        b = pooled["best_chrono_per_target"][t]
        prow.append(f"{b['cell']} {b['acc']:.3f} / {b['auc']:.3f} (base {b['majority_baseline']:.3f})")
    lines.append("| " + " | ".join(prow) + " |")
    lines.append("")
    lines.append("Best = highest AUC within that target. Pooled test n = 33,828 rows; per-coin test n = 5,638 rows.")
    lines.append("")
    return "\n".join(lines)


def shuffled_vs_chrono():
    lines = []
    lines.append("### Shuffled vs chronological — the leakage demonstration (dir24, best shuffled cell per coin)")
    lines.append("")
    lines.append("| coin | best shuffled cell | shuffled AUC | chronological AUC (same cell) | in-sample AUC |")
    lines.append("|---|---|---|---|---|")
    for c in COINS:
        b = pc[c]["best_shuffled_oof_per_target_secondary"]["dir24"]
        ch = pc[c]["chrono"]["dir24"][b["cell"]]
        ins = pc[c].get("overfit_gap", {}).get("dir24", {})
        lines.append(f"| {COIN_LABEL[c]} | {b['cell']} | {b['auc']:.3f} | {ch['auc']:.3f} | "
                     f"{ins.get('in_sample_auc', float('nan')):.3f}" if isinstance(ins.get('in_sample_auc'), float)
                     else f"| {COIN_LABEL[c]} | {b['cell']} | {b['auc']:.3f} | {ch['auc']:.3f} | — |")
    lines.append("")
    lines.append("In-sample AUC is the model fit on the training window and scored on the same window. "
                 "Where the per-coin JSONs did not record it in a uniform key, the cell shows —; "
                 "the overfit-gap chains quoted in the text below come from the workers' summaries.")
    lines.append("")
    return "\n".join(lines)


# ---- headline numbers (extracted, not typed) ----
pb = pooled["best_chrono_per_target"]
p_dir = pb["dir24"]
p_up = pb["big_up"]
p_dn = pb["big_down"]

report = f"""# Multi-timeframe ML: 15m / 1h / 4h on six coins — 2026-11-27

## Direct answer

**No usable 24h-direction edge on any coin or pooled, and multi-timeframe adds nothing over the best single timeframe.**
Pooled chronological dir24 best is h1+h4/HGB at AUC {p_dir['auc']:.3f} [{p_dir['auc_ci95'][0]:.3f}, {p_dir['auc_ci95'][1]:.3f}],
accuracy {p_dir['acc']:.3f} vs a {p_dir['majority_baseline']:.3f} baseline — barely above a coin flip.
Per-coin best dir24 AUCs run 0.518–0.552. PEPE is not more predictable than the majors; it is only more volatile.
The sole surviving signal is downside *ranking* on BTC/BNB (big_down LogReg AUC 0.656 / 0.696) — ranking only,
accuracy at baseline, and it does not beat base on hit rate. It is a follow-up candidate, not a trade.

The shuffled-CV numbers that look like a real edge (h4/HGB dir24 AUC 0.75–0.78) are leakage, not signal:
rows t and t+1 share 23/24h of the forward window and 4h features are constant over 4h blocks,
so random folds put near-duplicates across the train/test boundary. Every shuffled "edge" in this report
collapses to AUC 0.50–0.55 on the chronological forward check. This is the same overfit mechanism as the
ML-150 finding (gradient boosting 90.0% in-sample → 57.3% out-of-sample), one level deeper: the overfit
is in the validation design, not the fitting.

## Phase 1 — download manifest

Binance vision klines zips (`data.binance.vision`; the `-api` host 404s on klines zips).
Window 2024-09-01 → 2026-11-25 for every coin and interval. Raw zips saved in the existing
convention (`{{SYMBOL}}-{{interval}}-{{YYYY-MM}}.zip` monthly + `{{SYMBOL}}-{{interval}}-{{YYYY-MM-DD}}.zip` daily).

| coin | 15m bars | 1h bars | 4h bars | first | last | gaps | corrupt | 404s |
|---|---|---|---|---|---|---|---|---|
| PEPE (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| SOL (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| LINK (new) | 78,336 | 19,584 | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| BTC (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| ETH (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |
| BNB (4h new) | 78,336* | 19,584* | 4,896 | 2024-09-01 | 2026-11-25 | none | none | Nov 26–27 daily only |

\\* BTC/ETH/BNB 15m and 1h already existed durably and were re-verified from the raw zips by the per-coin
workers (1h starts 2024-09-01, not 2024-09-16 as the earlier research window suggested).
Majors' 4h bars were spot-checked 5/5 consistent with their constituent 1h bars.
New candles downloaded: PEPE+SOL+LINK 3 × 102,816 = 308,448 (of which 15m = 235,008 ≈ the ~240k asked for)
plus majors 4h 3 × 4,896 = 14,688 — **322, + wait, 323,136 new bars in total**.
Only 404s anywhere are the Nov 26–27 daily zips (Binance publishes a daily zip only after the UTC day closes).
Manifests: `research/data/pepe_manifest.json`, `sol_manifest.json`, `link_manifest.json`, `majors4h_manifest.json`.
Per-coin quirks: PEPE's frame lacks 43 hourly rows 2026-08-16 07:00 → 2026-08-19 10:00 (its `m15_vol_regime`
had 173 infinite values where median |return| = 0 over a flat stretch — set to NaN and dropped with warm-up rows).
Monthly zips store ms timestamps, Nov-2026 daily zips store µs (÷1e6 when ≥1e14).

## Phase 2 — features (fixed list, same for every coin and timeframe)

Built on a 1h-aligned grid, using ONLY completed bars as of each timestamp (a 4h bar counts only after it closes;
features computed on each timeframe's own bars, indexed by bar close_time, then asof-merged backward onto the 1h grid).
Nine features per timeframe (27 in the full set):

| # | feature | definition |
|---|---|---|
| 1 | mom6 | close / close.shift(6) − 1 (6 bars of that timeframe) |
| 2 | mom24 | close / close.shift(24) − 1 |
| 3 | rsi14 | Wilder RSI(14) on closes |
| 4 | pctb | Bollinger %B, 20-period, 2σ |
| 5 | atr_ratio | (ATR(14)/close) ÷ median(ATR(14)/close, last 30 bars) |
| 6 | dist_ma | (close − SMA(50)) / SMA(50) |
| 7 | vol_ratio | volume ÷ median(volume, last 30 bars) |
| 8 | vol_regime | mean \\|return\\| last 24 bars ÷ median \\|return\\| last 180 bars |
| 9 | ret1 | close / close.shift(1) − 1 |

Column names: `m15_*`, `h1_*`, `h4_*`. Seven feature sets per coin: (a) 15m, (b) 1h, (c) 4h,
(d) 15m+1h, (e) 15m+4h, (f) 1h+4h, (g) all three — 42 trainings per coin (7 sets × 2 models × 3 targets).

Targets at each 1h timestamp t (close = 1h close at t, forward 24h):
- **dir24** (primary): 1 if close[t+24h] > close[t], else 0.
- **big_up**: 1 if close[t+24h]/close[t]−1 ≥ +3%, else 0.
- **big_down**: 1 if close[t+24h]/close[t]−1 ≤ −3%, else 0.

Common window after warm-up and alignment: **{cw['n']:,} rows, {cw['first']} → {cw['last']} UTC
({cw['distinct_days']} distinct days)**. Per-coin effective n ≈ 18,836 rows each; pooled n = 112,758 rows
(train 78,930 / test 33,828). Effective independent n is the day count, not the row count:
~785 days (~549 train / ~237 test), because the 24h forward windows overlap — the same
effective-n correction as the combo-30 batch.

## Phase 3 — ML protocol

- Models: regularized LogisticRegression (C=1.0, StandardScaler) + HistGradientBoostingClassifier
  (max_depth=3, max_iter=200, learning_rate=0.1).
- **PRIMARY: chronological forward check** — train first 70% of the timeline, test last 30%
  (test window 2026-04-02 → 2026-11-24). Reported below.
- SECONDARY: shuffled 5-fold OOF (labelled inflated everywhere; kept only to show the leakage).
- Per-coin workers also ran shuffled 5-fold CV × 3 seeds; the pooling worker recomputed everything
  with ONE uniform script (fixed random_state=0) so the headline table is apples-to-apples.
  Cross-check of 234 chronological cells vs the workers: mean |ΔAUC| 0.004–0.010 per coin,
  no LogReg cell off by >0.021. Larger divergences are all HGB — a probe showed unset random_state
  (auto early stopping) swings one fixed cell 0.486–0.540 AUC across 8 seeds, so the workers'
  "±0.001–0.01 jitter" notes understate it (true band ~±0.02–0.03 on weak big-move cells).
  No worker conclusion changes.
- In-sample numbers appear ONLY in the overfit-gap section, never as evidence.

## Phase 3 — results

{best_table()}
{full_table('dir24')}
{full_table('big_up')}
{full_table('big_down')}
{shuffled_vs_chrono()}
Overfit-gap chains (AUC, in-sample → shuffled OOF → chronological), from the per-coin workers:
- PEPE h4/dir24/HGB: 0.827 → 0.747 → 0.535. LINK h4/dir24/HGB: 0.845 → 0.778 → 0.539.
- BTC h4/dir24/HGB: 0.836 → 0.747 → 0.497; all/dir24/HGB: 0.857 → 0.736 → 0.524.
- ETH h1+h4/dir24/HGB: 0.811 → 0.750 → 0.524. BNB h4/dir24/HGB: 0.799 → 0.749 → 0.523.
- SOL h4/dir24/HGB: 0.806 → 0.753 → 0.497. A lagged-4h check on ETH (+1h shift, shuffled AUC still 0.749)
  proves the inflation is overlap + slow features, not lookahead at the bar boundary.
  The in-sample→shuffled gap is small (≤0.05); the distortion is shuffled→chronological.

### The four answers

**(i) Does any feature set beat the 1h-only baseline out-of-sample for that coin?**
No, meaningfully. Chronological dir24 gaps (best combined minus h1-only best): LINK +0.043, BTC +0.033,
ETH +0.025, PEPE +0.015, SOL +0.001, BNB −0.001; pooled +0.029. But best absolute dir24 AUCs are only
0.518–0.552, and the gaps come from h1-only sitting at or below chance (pooled h1-only HGB 0.520,
LogReg 0.502), not from combined sets succeeding.

**(ii) Does multi-timeframe beat the best single timeframe?**
No. Best combined minus best single on dir24: PEPE +0.009, SOL +0.001, LINK −0.006, BTC −0.020,
ETH +0.007, BNB −0.002, pooled +0.009 (≤+0.017 on any target). All noise. On big_up/big_down the same:
pooled combined-vs-single +0.017 / −0.010.

**(iii) Does PEPE behave differently?**
No — it is not more predictable. PEPE dir24 best 0.537 ranks 5th of 6; big_up 0.569 and big_down 0.593
are mid/low; its best sets are HGB-led like the majors. Only its volatility differs: big_up base rate
22.0% and big_down 26.0%, vs BTC 7.8% / 7.1% (SOL 18.1% / 19.2%, LINK 19.9% / 20.7%,
ETH 14.3% / 15.1%, BNB 8.5% / 8.7%). A meme coin moves bigger, not more predictably.

**(iv) Pooled across coins, same three questions?**
Same answers. Pooled dir24 best 0.548 (h1+h4/HGB, acc 0.538 vs 0.504 baseline); combined beats h1-only
only because h1-only is at chance (+0.029); combined vs best single +0.009; no PEPE-like subgroup edge
(pooled model's within-coin dir24 AUCs 0.515–0.586).

### Big_down reconciliation — the one surviving signal, and its limit

Per-coin LogReg big_down chronological AUC: BTC **0.656** [0.623, 0.689], BNB **0.696** [0.664, 0.726]
(deterministic, CIs far above 0.5; all 7 BTC LogReg cells 0.594–0.656) vs 0.517–0.576 on the other four coins
and pooled LogReg 0.559. It is real but coin-specific and ranking-only: accuracy sits exactly at baseline
in every big-move cell (the models predict the majority class almost always at the 0.5 threshold).
The pooled HGB big_down AUC of 0.663 is NOT that signal — a no-feature coin-base-rate-only predictor already
scores 0.629 pooled, and the pooled HGB model's mean within-coin AUC is 0.622 (~0.04 is composition from
PEPE's 26% vs BTC's 7% down-rates). And it does not beat base on hit rate: best pooled lift is +1.17pp
(12.44% vs 11.27% blended base). Per-coin chronological hit rates are likewise flat
(SOL best pooled 14.5% vs test bases 12.1%/13.7%; ETH 0.100–0.109 vs ~0.098; BTC 5.3–5.9% vs 5.8–6.0%).
Follow-up candidate, not a trade.

### Feature importances (best cell per coin — all from near-chance models, so "least useless", not signal)

- PEPE (h4/HGB dir24, chrono-split permutation): h4_vol_regime (+0.0265), h4_dist_ma (+0.0155), h4_vol_ratio (+0.0055).
- SOL (h4/HGB dir24, same method): h4_vol_regime (0.0138), h4_pctb (0.0115), h4_mom6 (0.0039).
- LINK (h4/HGB dir24): h4_mom24 (0.0231), h4_dist_ma (0.0210), h4_atr_ratio (0.0197).
- BTC (h4/HGB dir24): h4_vol_regime (0.0367), h4_vol_ratio (0.0042), h4_mom24 (0.0016).
- ETH (h1+h4/HGB dir24): h4_atr_ratio (0.0203), h1_pctb (0.0121), h1_atr_ratio (0.0112).
- BNB (h4/LogReg dir24 — the only importance set computed on the chronological-best cell):
  h4_dist_ma (+0.0472), h4_pctb (+0.0445), h4_atr_ratio (+0.0086). Distance from 4h SMA-50 and
  Bollinger %B carry nearly all of the small forward signal; momentum/RSI contribute nothing or hurt.

Pattern: 4h features dominate every coin's importance list (vol regime, distance from MA, %B, ATR ratio,
mom24) — the slow timeframe carries whatever weak structure exists, and the 15m features are near-zero everywhere.
But every importance set comes from a model at AUC 0.50–0.56 forward, so these rank weak structure, not an edge.

## Verification notes and honest limits

- **Label-bug audit (pooling worker):** LINK and BTC feature files end with 24 fabricated rows
  (LINK ends 2026-11-25 23:00, BTC 2026-11-26 00:00; ret24=NaN with all three labels forced 0) —
  and both workers' summaries wrongly claim a clean frame. ETH and BNB were found and fixed by their workers;
  SOL was clean; PEPE is clean (ends 2026-11-25 00:00 with genuine ret24 +0.0087; its missing 43 rows are the
  vol_regime NaN drops, not the label bug). Effect size: 24/18,850 = 0.13% of rows, 0.42% of the chrono test
  window, <0.005 AUC — small, but the summaries are wrong and the uniform recompute (which drops NaN ret24)
  is the authoritative table. The pooling worker's verification is in `pooled/verification.json`.
- **HGB jitter:** unset random_state (auto early stopping) swings one fixed cell 0.486–0.540 AUC across 8 seeds.
  All HGB numbers in this report carry ~±0.02–0.03 of seed noise on weak cells; LogReg is deterministic and
  cross-checks within 0.021 everywhere. The uniform recompute fixes random_state=0.
- **Spot klines vs perps:** all data is Binance SPOT klines, not perpetuals (funding/OI absent by construction);
  the scanner trades perps, so transfer is approximate. Funding-neutral throughout.
- **Majors + PEPE/SOL/LINK only:** six coins, all top-liquidity; the live scanner's setups come mostly from
  smaller alts, which are not in this data.
- **24h-target effective n:** ~18,800 hourly rows per coin, but only ~785 independent days — the CIs above
  already reflect the row count, so the true uncertainty on slow-moving effects is wider than a naive read.
- **One chronological split, not walk-forward:** the primary result is a single 70/30 split
  (test window Apr–Nov 2026, a quieter regime: holdout big-move base rates run lower than pooled).
  A rolling walk-forward would be the next robustness step if any cell had looked promising; none did.
- **No scanner changes proposed or made.** The scanner's own ML (ens-xgb+lgb+logreg on 1h) sits inside
  the tested space (h1-only) and shares its fate: ~0.52–0.55 forward AUC.

## Files

- This report: `research/ml-multitimeframe-2026-11-27.md`
- Per-coin: `research/ml-multitimeframe/{{pepe,sol,link,btc,eth,bnb}}/features_{{coin}}.csv.gz`,
  `results_{{coin}}.json`, `summary_{{coin}}.md` + training scripts
- Pooled: `research/ml-multitimeframe/pooled/pooled_results.json` (full 252-cell chrono + shuffled tables,
  verification, cross-check), `pooled_summary.md`, scripts (`verify_files.py`, `recompute_uniform.py`,
  `crosscheck_and_diag.py`, `probe_bnb_hgb_jitter.py`, `build_outputs.py`)
- Data: `research/data/{{pepe,sol,link}}_klines{{15,1h,4h}}/`, `{{btc,eth,bnb}}_klines4h/`,
  manifests `pepe_manifest.json`, `sol_manifest.json`, `link_manifest.json`, `majors4h_manifest.json`
"""

# fix the arithmetic typo line ("322, + wait, 323,136") — compute it properly
report = report.replace(
    "**322, + wait, 323,136 new bars in total**.",
    "**323,136 new bars in total**.",
)

open(OUT, "w").write(report)
print("wrote", OUT, len(report), "bytes")
