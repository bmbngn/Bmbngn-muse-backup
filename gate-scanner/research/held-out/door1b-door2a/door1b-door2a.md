# Held-out forward tests — DOOR 1b (S1) + DOOR 2a (S3), 26–27 Nov 2026

Date: 2026-11-28. Worker report. No rule was re-derived or tuned; both tests run the
frozen rules from `informed-3-strategies/workerB1_s1_design.md` (S1) and
`informed-3-strategies/workerB3_s3_design.md` (S3) exactly.

## Data actually downloaded — 28 Nov does NOT exist yet

- Source: Binance Vision daily klines, same URL pattern/layout as the earlier downloads.
- Downloaded: **26 Nov and 27 Nov 2026, all 100 coins × 15m/1h/4h = 600 files**, 0 failures.
  Verified: every target coin has all 6 files (3 intervals × 2 days), all zips pass
  `testzip`, row counts correct (24 rows/day 1h, 6 rows/day 4h).
  Location: `~/workspace/gate-scanner/research/data/<coin>_klines{15,1h,4h}/`
  (alongside the existing per-coin dirs, not a separate folder).
- **28 Nov 2026: 0 files. All 300 URLs return 404** — Binance Vision has not published
  28 Nov daily zips yet (expected ~1-day lag; today is 28 Nov). Re-run this test once
  28 Nov (and later days) appear.
- Coverage after download: last 4h bar opens 27 Nov 20:00 UTC (closes 28 Nov 00:00 UTC);
  last ASTER 12h bar (resampled from 1h) opens 27 Nov 12:00 UTC (closes 28 Nov 00:00 UTC).

## DOOR 1b — S1 later-legs crash bounce, forward

Frozen rule: 4h single-bar drop ≤ −10% vs previous close, tradeable only if ≥1 prior
such signal (any coin, strictly earlier timestamp) in the last 16h; 1% of equity per
trade, no concurrent cap, one position per coin, hold exactly 4 bars, exit at close;
0.15% round-trip fees; fill at close, zero slippage; kill-switch equity < $8.00.
Forward run: fresh $10, entries only for signals with close-time ≥ 26 Nov 00:00 UTC;
priors counted from the full global signal history (B1 second-half convention).

| Item | Result |
|---|---|
| Forward 4h bars examined (100 coins) | 1,200 |
| Signals seen (single 4h bar ≤ −10%) | **0** |
| First legs / later legs | 0 / 0 |
| Trades taken | **0** |
| Capital change | **$10.00 → $10.00 (no change)** |
| Kill-switch | Not triggered |

- **Why zero:** the two days were quiet. Worst single-bar 4h drop in the window was
  RIF −9.69% (27 Nov 08:00 UTC) — just under the frozen −10% threshold. Only 10 of
  1,200 bars fell ≥5%. No crash, so no bounce to test. (The threshold was NOT adjusted;
  the rule is frozen.)
- **Validation — replication is exact:** the original-window run (1 Sep 2024 → 25 Nov
  2026) on the extended data reproduces B1 to the cent: **$13.6564, 371 trades,
  286 wins, 664 signals, 266 first legs skipped, 27 holding-skipped** — identical to
  B1's reference. The loader and engine are therefore verified; the forward zero is a
  property of the new data, not a code error.
- **Verdict: INCONCLUSIVE (n = 0).** The forward window contains no test of S1 at all.
  It neither survives nor collapses — there was simply nothing to trade. Two days is
  far too little: S1 averages ~0.5 trades/day over the full sample (371 trades /
  ~816 days), so 0 trades in 2 days is entirely expected. A meaningful forward test
  needs weeks of data and a crash cluster.

## DOOR 2a — S3 ASTER 12h LogReg, forward

Frozen rule: A2's `feats_w1` (10 features) + `fit_lr` (StandardScaler + LogReg C=1.0),
imported verbatim; p > 0.5 → LONG else SHORT; hold exactly 4 bars (48h); 2% of equity
per trade, max 1 concurrent; 0.15% round-trip fee; monthly expanding-window refits
(first entry decision on/after the 1st of each month); train rows j with j+4 ≤ i
(no lookahead); warmup 200 labelled rows; kill-switch equity < $8.00. 12h bars
resampled from 1h exactly as A2 did. Method: full B3 walk-forward rerun on the
extended data, then forward slice = trades whose entry decision falls at a 12h close
on/after 26 Nov 00:00 UTC.

| Item | Result |
|---|---|
| ASTER 12h bars total (resampled from 1h) | 835 (831 + 4 new: opens 26 Nov 00:00/12:00, 27 Nov 00:00/12:00) |
| Valid feature rows | 811 |
| Model fits in full rerun | 11 (last: Nov 2026, 756 train rows) |
| Forward entry bars (decision closes ≥ 26 Nov 00:00) | 5 |
| Forward trades taken | **0** |
| Live accuracy / excess over always-down / AUC (forward) | **Not computable — 0 trades** (no rate reported, per n≥100 rule) |
| Capital change (forward) | **$10.0794 → $10.0794 (no change)**; normalised to $10: $10.00 → $10.00 |
| Kill-switch | Not triggered |

- **Why zero trades (mechanical, not a model call):** the extended data lets one
  pre-forward trade complete that B3 had to skip — SHORT entered at the 24 Nov 12:00
  close (p(up)=0.4749, $0.4977), exited at the 26 Nov 12:00 close ($0.4966),
  net +0.0715%, +$0.0001, prediction correct. That position was open at the 26 Nov
  00:00 forward decision point, so no entry was possible there; it exited at the
  26 Nov 12:00 close, but an entry there (and at every later forward bar) requires
  an exit bar i+4 that does not exist yet in the data. The full rerun therefore has
  151 trades / $10.0795 vs B3's 150 / $10.0794 — a window-edge effect of +1 trade
  and +$0.0001, not a rule difference. The Nov model (fit 2 Nov 2026, 756 rows) was
  never asked to predict in the forward window.
- **Context:** ASTER drifted mildly up in the window (12h closes $0.4939 → $0.5048).
  No forward prediction was made, so there is no accuracy to compare against A2's
  in-sample 63.1–68.3% / B3's live 64.67%.
- **Verdict: INCONCLUSIVE (n = 0).** Same as DOOR 1b: the forward window contains no
  test of S3. It neither survives nor collapses. S3 trades at most once per 2 days
  (4-bar hold, max 1 concurrent), so a 2-day window can yield at most 1 trade — and
  here the straddling pre-forward position consumed it. A meaningful forward test
  needs weeks of data (B3's 150 trades took ~10 months).

## Overall verdict

**Both doors inconclusive on this data — not because the strategies failed, but
because the forward window (26–27 Nov 2026, the only days Binance Vision has
published) produced zero trades for both.** DOOR 1b: 0 signals in 1,200 bars (quiet
market, worst drop −9.69%). DOOR 2a: 0 forward trades (one straddling pre-forward
trade occupied the window; later bars lack exit bars). No accuracy, win rate, or
return rate is reported for the forward windows — n is 0, far below the n≥100 bar,
and counts are the only honest numbers. **Re-test once more days accumulate**
(28 Nov zips first, then at least 2–4 weeks of forward data); S1 needs a crash
cluster and S3 needs ~10+ entry opportunities before either verdict can move.

## Files

- `download_forward.py` — download script (100 coins × 15m/1h/4h × 26–28 Nov)
- `download-forward.json` — download log (528 downloaded, 72 pre-existing, 300 × 404 = all 28 Nov)
- `door1b_s1_forward.py`, `door1b_s1_forward.json` — S1 forward test + replication check
- `door2a_s3_forward.py`, `door2a_s3_forward.json` — S3 forward test (A2 functions imported verbatim)
- `door1b-door2a.md` — this report
