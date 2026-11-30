# Worker B2 — Trade-test STRATEGY S2 (Split-Confirmed Tail)

**Isolation:** Data ONLY from Binance klines zips in `~/workspace/gate-scanner/research/data/`
(Sep 2024–Oct 2026 monthly + Nov 2026 daily) plus the feature/model definitions copied from
`worker2_run.py` (the one allowed file). No `MEMORY.md`, no prior reports, no goal files, no
other `.json`/`.md` in the work dir were read. Companion files: `workerB2_s2.json` (full detail
+ daily equity curve + all 1,888 trades) and `workerB2_s2.py` (runnable script).

**Frozen spec (as briefed):** 10 cells — ETH 3d next-1 LR; ICP 3d next-1 LR; ETHFI 3d next-1 LR;
CHZ 3d next-1 LR; SFP 3d next-1 XGB; RENDER 3d next-4 XGB; ONDO 1d next-4 LR; GNO 1d next-4 LR;
2Z 1d next-4 LR; PUMP 1d next-1 mean-reversion rule (no model). Monthly retrain at each calendar
month start on bars closed before that month (expanding window from Sep 2024, no lookahead;
training rows also require the label bar to have closed before month start). Enter at signal-bar
close, exit at close horizon bars later, no stop/target. 1% of current equity per signal, max 10
concurrent, one position per coin, skip signals while holding. Fees 0.15% round trip on notional.
Kill-switch at equity < $8.00 (never triggered). Window 1 Sep 2024 → 25 Nov 2026, $10 start.
Warmup: ≥60 bars per cell before first trade.

## Headline results

| | Full window | Second half (from 1 Jul 2025) |
|---|---|---|
| Capital | $10.00 → **$10.9786 (+9.79%)** | $10.1879 → $10.9786 (**+7.76%**) |
| Trades | 1,888 | 1,610 |
| Wins / win rate (net of fees) | 1,023 / **54.18%** | 890 / **55.28%** |
| Mean net return / trade | **+0.500%** | +0.484% |
| Mean gross return / trade | +0.650% | +0.634% |
| Total net PnL | +$0.9786 | +$0.8150 |

- Max drawdown (full window, daily equity curve): **2.49%**, trough 3 Aug 2025.
- Kill-switch: never triggered (equity never near $8.00).
- First half (Sep 2024–Jun 2025): 278 trades, 47.84% win rate, mean net +0.593%/trade, +$0.1636.
  The first half is thin because the 3d cells only start trading Mar 2025 (60-bar warmup) and
  ONDO/2Z/PUMP list later.

## Per-cell breakdown

| Cell | First trade | Trades | Win rate | Mean net / trade | Net PnL | 2H trades | 2H win rate | 2H mean net | 2H PnL |
|---|---|---|---|---|---|---|---|---|---|
| ETH 3d n1 LR | 2025-03-03 | 211 | 55.9% | +0.27% | +$0.0576 | 170 | 57.1% | −0.00% | +$0.0003 |
| ICP 3d n1 LR | 2025-03-03 | 210 | 54.3% | +0.42% | +$0.0953 | 169 | 55.6% | +0.47% | +$0.0876 |
| **ETHFI 3d n1 LR** | 2025-03-03 | 210 | **59.5%** | **+1.98%** | **+$0.4225** | 169 | 59.8% | +1.47% | +$0.2537 |
| CHZ 3d n1 LR | 2025-03-03 | 209 | 50.2% | +0.69% | +$0.1474 | 168 | 53.0% | +0.94% | +$0.1616 |
| SFP 3d n1 XGB | 2025-03-03 | 211 | 57.8% | +0.64% | +$0.1396 | 170 | 57.1% | +0.59% | +$0.1050 |
| **RENDER 3d n4 XGB** | 2025-03-03 | 52 | 50.0% | **−2.67%** | **−$0.1429** | 41 | 56.1% | −2.37% | −$0.1001 |
| ONDO 1d n4 LR | 2025-07-01 | 128 | 56.2% | +0.93% | +$0.1212 | 127 | 56.7% | +0.94% | +$0.1221 |
| GNO 1d n4 LR | 2024-11-01 | 188 | 49.5% | −0.09% | −$0.0135 | 127 | 54.3% | +0.23% | +$0.0334 |
| 2Z 1d n4 LR | 2025-12-01 | 90 | 53.3% | +0.41% | +$0.0389 | 90 | 53.3% | +0.41% | +$0.0389 |
| PUMP 1d n1 MR | 2025-11-10 | 379 | 52.8% | +0.27% | +$0.1126 | 379 | 52.8% | +0.27% | +$0.1126 |

- **Best cell: ETHFI 3d next-1 LR** — 59.5% win rate, +1.98% mean net/trade, +$0.4225, i.e. 43% of
  the strategy's entire profit. Its edge is also the most stable across halves (1H mean net
  +4.08%/trade, 2H +1.47%).
- **Worst cell: RENDER 3d next-4 XGB** — 50.0% win rate but −2.67% mean net/trade, −$0.1429.
  Wins and losses are asymmetric: its losing 4-bar holds are much larger than its winners.
  It is the only cell with a clearly negative mean net return, in both halves.
- 8 of 10 cells are net positive; GNO is ~breakeven (−$0.0135). Excluding ETHFI, the strategy
  would be +$0.5561 (+5.6%) — still positive, but the concentration in one cell is real.
- Next-4 cells skip ~75% of bars while holding (RENDER 156, ONDO 384, GNO 564, 2Z 270 skipped
  signals). PUMP's 379 trades all fall in the last ~2 weeks of the window (first trade
  10 Nov 2025 — 60-bar warmup after its Sep 2025 listing) and 2Z's 90 trades all in Dec 2025;
  late-listed cells contribute 469/1,888 trades (25%).

## Controls ($10 start, from the same data)

| Control | Full window | Second half |
|---|---|---|
| Buy-and-hold BTC (buy 1 Sep 2024 close $57,301.86, sell 25 Nov 2026 close $60,458.01, less 0.15% fee) | **$10.5350 (+5.35%)** | $18.6986 → $10.5350 (**−43.57%**; BTC peaked at $107,146.50 on 30 Jun 2025) |
| Buy-and-hold equal-weight 100 coins ($0.10/coin at first close on/after 1 Sep 2024, less 0.15% fee) | **$7.3234 (−26.77%)** | $8.8963 → $7.3234 (**−17.56%**; 10 coins listed after 30 Jun 2025 sat as $0.10 cash until listing) |

S2 (+9.79% full, +7.76% 2H) beat both controls on the full window and by a wide margin in the
second half, when both buy-and-hold controls lost heavily.

## Method notes (judgement calls, all documented)

1. **Latent bug in the allowed file, repaired minimally.** `worker2_run.py`'s `roll_mean` uses
   `np.cumsum`, which propagates the single leading NaN of `tbs_lag` through the whole column:
   `tbs_m5` is all-NaN (verified: 816/816 NaN on GNO 1d), so **no row is ever valid and a
   literal copy yields 0 trades in all 10 cells** (verified on the first run). `tbs_m5` is
   therefore computed with a NaN-aware rolling mean of the identical window formula
   `mean(a[i-5:i])`, NaN when the window holds <5 non-NaN values. All other 14 features are
   bit-identical to `worker2_run.py`. Without this repair there is no trade test at all.
2. **PUMP MR rule = worker2's `rule_mr`.** At bar `t`, LONG iff `X[t,0]` (r1) < 0, SHORT iff > 0,
   entered at close[t], exit at close[t+1]. Note `r1[t]` is the log return of bar `t−1`
   (worker2's feature lag), not of the bar that just closed; the brief's "bar that just
   closed" reading would use close[t] vs close[t-1] instead. The worker2 version is what was
   evaluated on the two splits, so it is the faithful replication.
3. **Features/models exactly as worker2:** 15 features
   [r1,r2,r4,r8,r20,absr1,vol20,vol_ratio,vol_z,tbs_lag,tbs_m5,wick_lag,hour_sin,hour_cos,dow/6];
   LR = StandardScaler + LogisticRegression(max_iter=500, C=1.0), UP iff proba > 0.5;
   XGB = XGBClassifier(n_estimators=150, max_depth=3, lr=0.05, subsample=0.8,
   colsample_bytree=0.8, eval_metric=logloss). Rows with any NaN feature skipped, as in
   worker2's eval. 1d/3d bars resampled from 1h exactly as worker2's `resample()` (3d aligned
   to 2024-09-01); timestamps normalised µs→ms when ≥10¹⁴; deduped on timestamp.
4. **Realisation-date convention.** A bar closing at 00:00 UTC realises at the end of the
   previous day (e.g. the 25 Nov 2026 1d bar closes 26 Nov 00:00 = end of 25 Nov). The daily
   equity curve, the equity at 1 Jul 2025, and the half split all use this date, so the
   curve's final value equals final capital exactly ($10.9786). Exits are processed before
   entries at the same timestamp, so a fresh signal may fire on an exit bar.
5. **Equity is realised cash:** PnL settles only at trade close; sizing (1% of equity) uses
   equity at entry = $10 + realised PnL of trades closed before entry. Kill-switch checked on
   realised equity after each close; if triggered, no new entries and open positions run to
   their scheduled exits (never triggered here).

## Verdict

**S2 made money (+9.79% full window, +7.76% second half, max DD 2.49%) and beat both
buy-and-hold controls — but this is not proof the tail is real.** The 10 cells were *selected*
because they looked good (AUC ≥0.60) on these same two chronological splits, so this backtest
replays the selection data: even the second half is selection-contaminated, not a clean
out-of-sample test. The profit is also concentrated (ETHFI = 43% of it) and the tail is
heterogeneous (RENDER −2.67%/trade). What the test does establish: the flagged tail is not
obviously an artefact that collapses the moment it is traded with monthly retraining and fees —
8 of 10 cells stayed net positive and the strategy survived the brutal H2 drawdown in BTC
(−43.6%) with a gain. The honest next step is a genuinely held-out check (forward data, or
the same cells on coins/timeframes not used for selection) before sizing this above 1%.
