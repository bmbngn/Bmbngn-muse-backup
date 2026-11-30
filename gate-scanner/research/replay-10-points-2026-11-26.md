# 10-point replay of the futures scanner — spot check, 2026-11-26

**Bottom line: 0 setups in 10 random points, and 0 setups in the 50-point extension. There is no win rate to report — the sample produced nothing to score.**

## Method

- Seed: `random.Random(20261126)`, coin drawn first, then index per coin. Valid range 1000 ≤ idx ≤ N−25.
- Data: durable Binance-vision 1h candles, `~/workspace/gate-scanner/research/data/{btc,eth,bnb}_klines1h/`. Loaded: **19,584 candles per coin, 1 Sep 2024 07:00 WIB → 26 Nov 2026 06:00 WIB** (the brief said 19,224 — the zips cover full months, so the loader sees more rows).
- Harness: `~/workspace/gate-scanner/research/replay/replay.py` (one process, ML libs loaded once). It imports the REAL scanner code (`gate_scan.scan_contract`) with a monkeypatched data layer: 1h candles sliced to end at the chosen timestamp; 4h and daily candles resampled from that 1h slice (incomplete trailing bucket dropped); monthly levels from the real `monthly_levels()`. `gate_scan.fetch` patched to always raise, so funding history, OI, LSR and depth fall back to the scanner's own neutral defaults — funding-neutral, exactly like the Binance scanner. v10 market vol computed from the three majors' sliced closes at that timestamp and passed as `market_ratio`. Tick inputs: last sliced 1h close as mark/live price, leverage max 20, spread 0, 7d volume = sum of close×volume over 7 resampled daily candles. Tier 1 bar only (conf ≥68%, exp ≥1.5%, ratio ≥1.0).
- No lookahead anywhere: ML trains only on closes before the timestamp; anchor search, ATR, wicks, FVGs and order blocks all use only candles ending at the timestamp. Data calls: candles=200, fetch=150 (all raised = no network).
- Outcome evaluation (`evaluate()` in replay.py) was coded but never ran: no setup was ever produced, so there was nothing to score over the next 24h.

## The 10 points (seed 20261126)

| # | Coin | Timestamp (WIB) | Side | Conf | Exp % | Ratio | Verdict |
|---|------|-----------------|------|------|-------|-------|---------|
| 1 | ETH | 2026-06-12 08:00 | LONG | 45.6 | 1.07 | 0.36 | No — conf, exp, ratio; bias LONG vs SHORT |
| 2 | BTC | 2025-01-31 14:00 | SHORT | 27.0 | 1.37 | 0.81 | No — conf, exp, ratio; no anchor |
| 3 | ETH | 2025-12-30 08:00 | SHORT | 57.3 | — | 0.89 | No — conf, ratio; bias SHORT vs LONG; anchor stale N=925h |
| 4 | BNB | 2025-08-16 01:00 | SHORT | 69.8 | 1.72 | 0.78 | No — ratio; bias SHORT vs LONG |
| 5 | BNB | 2025-11-19 04:00 | SHORT | 52.4 | — | 0.55 | No — conf, ratio; anchor stale N=877h; reversal block |
| 6 | BTC | 2026-04-23 04:00 | LONG | 88.7 | 1.37 | 0.66 | No — exp, ratio |
| 7 | ETH | 2025-09-14 08:00 | SHORT | 57.0 | — | 1.20 | No — conf; anchor stale N=486h |
| 8 | BNB | 2025-04-06 05:00 | SHORT | 62.8 | 1.46 | 0.85 | No — conf, exp, ratio; no anchor |
| 9 | BNB | 2026-04-19 15:00 | LONG | 51.6 | 0.95 | 0.93 | No — conf, exp, ratio; anchor stale N=401h; reversal block |
| 10 | ETH | 2026-02-27 22:00 | SHORT | 42.0 | — | 1.12 | No — conf; anchor stale N=649h |

**First 10 points: 0 setups.** Per the task rule (<5 setups), extended to 50 points continuing the same seed sequence. The 10-point and 50-point results are reported separately and never blended.

## The 50-point extension (points 11–50, same seed sequence)

| # | Coin | Timestamp (WIB) | Side | Conf | Ratio | Verdict (short) |
|---|------|-----------------|------|------|-------|-----------------|
| 11 | ETH | 2025-07-18 21:00 | LONG | 42.0 | 0.44 | conf, ratio, no anchor |
| 12 | ETH | 2025-01-23 07:00 | SHORT | 67.9 | 0.74 | conf, ratio, stale N=894h |
| 13 | BNB | 2025-08-31 17:00 | LONG | 55.7 | 1.24 | conf, stale N=477h |
| 14 | BNB | 2025-03-06 04:00 | LONG | 57.0 | 0.87 | conf, ratio, stale N=739h |
| 15 | ETH | 2026-04-09 14:00 | SHORT | 60.1 | 0.92 | conf, ratio, no anchor |
| 16 | ETH | 2026-09-30 20:00 | LONG | 69.7 | 0.63 | exp, ratio |
| 17 | ETH | 2025-10-03 06:00 | LONG | 42.0 | 0.63 | conf, ratio, late 4.99x |
| 18 | BTC | 2026-05-04 13:00 | LONG | 27.0 | 0.60 | conf, exp, ratio |
| 19 | ETH | 2024-11-20 08:00 | SHORT | 27.0 | 0.86 | conf, ratio, no anchor, late 4.13x |
| 20 | BTC | 2026-07-01 14:00 | SHORT | 48.6 | 1.57 | conf |
| 21 | ETH | 2025-06-17 10:00 | LONG | 48.8 | 0.52 | conf, ratio, no anchor |
| 22 | BTC | 2025-04-15 22:00 | LONG | 32.0 | 0.97 | conf, exp, ratio, no anchor |
| 23 | BTC | 2026-01-22 15:00 | LONG | 27.0 | 0.28 | conf, exp, ratio, no anchor |
| 24 | ETH | 2026-01-17 16:00 | LONG | 61.3 | 0.98 | conf, exp, ratio, no anchor, late 6.05x |
| 25 | ETH | 2026-06-23 01:00 | SHORT | 32.0 | 0.87 | conf, ratio |
| 26 | ETH | 2025-02-16 23:00 | SHORT | 44.0 | 1.09 | conf, no anchor |
| 27 | ETH | 2026-10-01 08:00 | LONG | 47.0 | 0.57 | conf, exp, ratio |
| 28 | BTC | 2026-08-18 19:00 | LONG | 32.0 | 0.42 | conf, exp, ratio, no anchor |
| 29 | BTC | 2024-12-06 16:00 | SHORT | 42.4 | 0.18 | conf, exp, ratio, no anchor, late 4.88x |
| 30 | BNB | 2025-07-14 11:00 | LONG | 63.7 | 0.59 | conf, exp, ratio, late 6.78x |
| 31 | BNB | 2026-11-11 15:00 | SHORT | 61.8 | 0.61 | conf, exp, ratio |
| 32 | BTC | 2026-05-09 10:00 | LONG | 27.0 | 0.83 | conf, exp, ratio, bias LONG vs SHORT |
| 33 | BNB | 2025-10-28 16:00 | SHORT | 66.0 | 1.19 | conf, no anchor |
| 34 | BNB | 2026-08-25 21:00 | SHORT | 57.0 | 0.17 | conf, exp, ratio, bias SHORT vs LONG |
| 35 | BTC | 2026-07-23 08:00 | LONG | 47.0 | 0.71 | conf, exp, ratio, stale N=497h |
| 36 | BNB | 2026-05-20 22:00 | LONG | 67.9 | 0.93 | conf, exp, ratio, no anchor |
| 37 | BNB | 2025-12-27 06:00 | SHORT | 55.6 | 1.07 | conf, exp, bias SHORT vs LONG, stale N=851h |
| 38 | ETH | 2026-11-21 05:00 | SHORT | 54.4 | 0.24 | conf, ratio, late 6.26x |
| 39 | BNB | 2025-03-03 02:00 | LONG | 57.0 | 0.55 | conf, ratio, stale N=665h |
| 40 | ETH | 2025-11-17 16:00 | SHORT | 37.0 | 0.59 | conf, ratio, stale N=470h |
| 41 | ETH | 2025-06-10 20:00 | SHORT | 37.0 | 0.68 | conf, ratio, reversal block |
| 42 | ETH | 2025-09-22 17:00 | SHORT | 42.0 | 0.31 | conf, exp, ratio, bias SHORT vs LONG, late 5.3x |
| 43 | BNB | 2025-05-28 09:00 | LONG | 60.3 | 0.71 | conf, exp, ratio, no anchor |
| 44 | BTC | 2026-01-27 14:00 | LONG | 27.0 | 0.51 | conf, exp, ratio, no anchor |
| 45 | BTC | 2026-11-09 00:00 | SHORT | 55.9 | 0.66 | conf, exp, ratio, late 7.25x |
| 46 | BNB | 2026-09-23 01:00 | SHORT | 50.5 | 0.55 | conf, exp, ratio |
| 47 | BTC | 2026-03-22 15:00 | SHORT | 42.0 | 1.26 | conf |
| 48 | ETH | 2024-11-15 19:00 | LONG | 32.0 | 0.34 | conf, ratio, no anchor |
| 49 | ETH | 2025-05-09 17:00 | LONG | 67.9 | 0.17 | conf, ratio, stale N=729h |
| 50 | ETH | 2026-02-15 06:00 | SHORT | 32.0 | 2.40 | conf, stale N=345h |

**Extended 50 points: 0 setups.** Full per-point records (including SL/TP levels the scanner computed even for non-actionable reads, ML accuracy, vol factors) are in `~/workspace/gate-scanner/research/replay/replay_results.jsonl`; the point list is in `points.json`; the run log is in `replay_run.log`.

## Results

- **Setups found: 0 of 10 points; 0 of 50 points.**
- **Win %: undefined — no setups, so no win rate exists.** A Wilson interval needs at least one trial; 0/0 has no interval. TP1-before-SL rate and direction-right rate are likewise undefined (no trades to score).
- The only rate this run can estimate is the **setup rate: 0/50, Wilson 95% CI [0%, 7.1%]** — i.e. the data are consistent with a true per-point setup rate anywhere from zero up to about 7%.
- **Sample-size honesty: this sample cannot establish a win rate, and neither could 50 points.** For roughly ±10pp precision on a win rate you need ~100 setups (normal approximation, p=0.5, z=1.96: n ≈ 96). At the setup rate observed here (0–7% per random major-coin point), collecting 100 setups by random-point replay would take on the order of 1,500–2,000+ random points — and that is before the majors-vs-alts problem below.

## Why zero setups — the pattern in the failures

Failure counts across the 50 points (a point can fail on several bars): conf <68 on 47, ratio <1.0 on 41, exp <1.5% on 25, no anchor at all on 17, stale anchor (N>168h) on 14, late_block on 8, bias mismatch on 7, reversal block on 3.

- **Confidence is the binding constraint, and it is usually nowhere near the bar:** mean conf 49.2, median 50.5, max 88.7. Only 3 of 50 points cleared conf ≥68, and **none of those 3 also cleared ratio ≥1.0** (0 of 50 cleared all three Tier 1 bars jointly). The three closest calls: point 6 (BTC 2026-04-23, conf 88.7 — failed exp 1.37<1.5 and ratio 0.66), point 4 (BNB 2025-08-16, conf 69.8 — failed ratio 0.78 and bias), point 16 (ETH 2026-09-30, conf 69.7 — failed exp 1.35 and ratio 0.63).
- **Anchors are usually absent or stale on the majors:** 17/50 points had no monthly-level touch at all in the lookback (N=1000), 14/50 had a stale anchor (N>168h, capped at 67.9% by the anchor rule), only 19/50 had a fresh anchor. The anchor cap alone puts a ceiling on 31 of 50 points.
- **The ML is usually off or below baseline:** ML weight was not applied on 24/50 points (walk-forward accuracy <50% or similar), and ML accuracy beat its majority baseline on only 5/50.
- **v10 vol scaling was active** (vol_factor 1.00–2.50, mean 1.53) and widened stops on most points, which pushes ratios down — the same trade-off seen live on 2026-11-26 21:00 when v10 blocked NEAR.

## Interpretation — what 0/50 does and does not mean

- It does **not** mean the scanner never fires: live, 31 of 32 actionable setups across 23 saved scans came from Tier 1, on a 200-coin universe dominated by alts. This replay only ever looked at BTC/ETH/BNB — the three most liquid majors, which rarely produce the sharp 24h moves the Tier 1 bar (exp ≥1.5% with ratio ≥1.0) demands, and which touch monthly levels rarely. The zero is at least partly a **universe effect**, not a scanner verdict.
- It **does** show the Tier 1 bar is very selective on majors: even the best random major-coin read in 50 tries (conf 88.7) failed two of three bars. If the scanner's edge lives in alts, a majors-only replay cannot measure it.
- The honest next step for a win rate is **not more random points** — it is a full-universe walk-forward: run the real scanner over all 200 contracts at each historical scan slot (e.g. every 8h over the same 26 months) and score the setups it actually produces. That is a bigger job (each slot is a full scan), and it is the only design that samples setups the way the live scanner does.

## Simplifications and deviations from the live scanner

- **Funding-neutral:** funding_pct=0, OI change 0, crowd neutral — exactly like the Binance scanner (funding/OI/LSR/depth are unavailable historically). Live Gate scans have real funding; funding affects the net move, ratio and EV.
- **Spread 0** (live uses the real bid/ask spread) and **leverage max 20** (live uses the contract max).
- **Tier 1 only** — no cascade to Tiers 2–4; a point that would have passed a deeper tier does not count.
- **3 coins only** (BTC/ETH/BNB) instead of the 200-contract universe.
- **1h candles as the base granularity**, resampled to 4h/daily; live Gate scans use native 1h/4h/daily candles from the Gate API. Monthly levels are computed from the resampled daily candles via the real `monthly_levels()`.
- **7d volume from resampled daily candles** (sum of close×volume over 7 days), not the exchange's 7d volume.
- Data quirk: the loader read 19,584 1h candles per coin, not the 19,224 quoted in the brief (zips cover full months).

## Files

- Report: `~/workspace/gate-scanner/research/replay-10-points-2026-11-26.md` (this file)
- Harness: `~/workspace/gate-scanner/research/replay/replay.py`
- Points (seed 20261126): `~/workspace/gate-scanner/research/replay/points.json`
- Per-point results: `~/workspace/gate-scanner/research/replay/replay_results.jsonl`
- Run log: `~/workspace/gate-scanner/research/replay/replay_run.log`
