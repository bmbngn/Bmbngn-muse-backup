# Worker B2 — Strategy S2: High-Vol Later-Legs Bounce — RESULTS

Date: 2026-11-28. Informed 3-strategies trade tests (item 9b), Worker B2.
Design: `workerB2_s2_design.md` (rules frozen before any backtest ran).
Code: `workerB2_s2.py`. Numbers: `workerB2_s2.json` (incl. daily equity curves).

## Question

Does A3's high-vol regime filter ALSO help the later-legs bounce? A3 measured
the filter on the 5-concurrent-cap bounce ($10.6228 vs $10.2507 bounce alone).
A1 measured the later-legs bounce (no cap) at $13.6564. S2 = later-legs bounce
AND high-vol regime only. The comparison that matters is S2 vs S1 (later-legs
bounce, same signals minus the filter) through the same engine.

## Answer in one line

**The high-vol filter HURTS the later-legs bounce: S2 $12.6330 vs S1 $13.6564
(−$1.02, −10.2pp), on 83 fewer trades at a lower mean net per trade — because
within later legs the filter cuts the better bucket (low-vol later legs average
+9.84%/trade vs high-vol +7.94%).**

## Results

| | S2 high-vol later-legs | S1 later-legs only (same engine) | S1-warmup200 (diagnostic) |
|---|---|---|---|
| Final capital (full window) | **$12.6330** (+26.33%) | **$13.6564** (+36.56%) | $13.5781 (+35.78%) |
| Second half: equity 30 Jun 2025 → final | $12.1199 → $12.6330 (+4.23%) | $13.0934 → $13.6564 (+4.30%) | $13.0453 → $13.5781 (+4.08%) |
| Max drawdown (full window) | −0.89% | −0.90% | −0.90% |
| Max drawdown (second half) | −0.89% | −0.90% | −0.90% |
| Trades (full / 2H) | 288 / 142 | 371 / 168 | 353 / 161 |
| Win rate (full / 2H) | 77.08% / 69.01% | 77.09% / 67.26% | 78.19% / 67.08% |
| Mean net/trade (full / 2H) | +8.487% / +2.99% | +8.925% / +2.57% | +9.194% / +2.55% |
| Worst / best trade | −34.78% / +60.13% | −35.62% / +60.13% | −35.62% / +60.13% |
| Total PnL | +$2.6330 | +$3.6564 | +$3.5781 |
| DSR (K=7, daily returns) | 0.985 | 0.982 | 0.982 |
| Kill-switch fired | No | No | No |
| Signals seen / skipped | 664 seen; 44 warmup, 245 first-leg, 66 high-vol filter, 21 holding | 664 seen; 0 warmup, 266 first-leg, 27 holding | 664 seen; 44 warmup, 245 first-leg, 22 holding |

Controls (daily-close convention — buy at first 1d close on/after 1 Sep 2024):

| Control | Full window | Second half (30 Jun 2025 → 25 Nov 2026) |
|---|---|---|
| BTC buy-and-hold | $10.5508 (+5.51%; buy $57,301.86 → sell $60,458.01) | $18.6986 → $10.5508 (−43.57%) |
| Equal-weight 100 coins | $7.3344 (−26.66%) | $8.5649 → $7.3344 (−14.37%) |

Both S2 and S1 beat both controls on the full window and in the second half.
The S2-vs-S1 gap (−$1.02) is the finding, not the level: both strategies make
money in-sample; the filter makes the better one worse.

## Why the filter hurts — the diagnostic cell

A3's cell on ALL crash signals showed the filter separating: high-vol crashes
bounce 67.5% / +5.53% vs low-vol 57.9% / +3.41%. Inside the later legs, the
separation reverses:

| Signal set (unconditional forward 4-bar returns, net of 0.15% fees) | n | P(up net) | Mean net/trade |
|---|---|---|---|
| All ≥10% 4h crash signals | 664 | 64.16% | +4.81% |
| First legs (0 priors in 16h) | 266 | 46.99% | −0.50% |
| Later legs (≥1 prior in 16h) | 398 | 75.63% | +8.36% |
| Later legs AND high-vol (S2 signals) | 309 | 75.40% | +7.94% |
| Later legs but LOW-vol (skipped by S2) | 89 | 76.40% | **+9.84%** |
| Later legs before 200-bar warmup (skipped by S2) | 23 | 56.52% | +2.95% |

The later-legs condition already selects crash-cascade regimes; within those,
the 89 low-vol later legs are the best bucket in the study (+9.84%, 76.4% win)
and the filter throws them away. The filter's edge on all crashes lives in the
first legs it was never going to trade here — it separates first legs from each
other, not later legs from each other. (Mechanically: a later leg in a low-vol
regime is a coin crashing after the market already crashed — the cascade has
done the regime work the filter was proxying for.)

Trade-test decomposition confirms the cell story and separates the two
confounds in the headline comparison:

- Filter effect (S2 vs S1-with-200-bar-warmup, same warmup): **−$0.9451**
  final capital, −0.707pp mean net/trade. The filter itself costs ~$0.95.
- Warmup effect (S1-warmup200 vs S1, no filter in either): −$0.0783 final
  capital. The 200-bar warmup costs ~$0.08 (it skips 18 later-legs trades,
  23 later-legs signals, which averaged only +2.95% — the warmup skips the
  weakest early signals, nearly for free).
- Total S2 − S1: −$1.0234 ≈ filter (−$0.9451) + warmup (−$0.0783). The
  headline gap is the filter, not the warmup.

## Second half (Jul 2025 → Nov 2026)

- S2 +4.23% vs S1 +4.30% in the second half — nearly identical. The filter's
  damage is concentrated in the first half (S2 enters 2H at $12.12 vs S1 at
  $13.09); in 2H the filter is roughly neutral on return.
- Per-trade edge fades hard in 2H for both: S1 mean net/trade +8.93% full →
  +2.57% 2H; S2 +8.49% → +2.99%. Win rates fall from ~77% to ~67–69%. This is
  A1's fade (§2) showing up in the trade test: the recent-window mean is
  +1.5–2.5%, not the +4.96% headline. S2's 2H mean/trade is actually slightly
  higher than S1's (+2.99% vs +2.57%) on fewer trades — the filter does not
  rescue the fade, it just trades less of it.
- 2H is selection-contaminated (same window the rules were designed on) — a
  fade check, not a holdout.

## Replication and method notes

1. **S1 replicates A1 variant (c) EXACTLY through my engine: $13.6564,
   −0.90% max DD, 371 trades, 77.09% win, +8.925% mean net/trade** (A1:
   $13.6564, −0.90%, 371, 77.1%, +8.93%). Skipped counts also match A1
   (266 first-leg, 27 holding). The S2-vs-S1 comparison is therefore
   apples-to-apples; the −$1.02 gap is the filter, not engine drift.
2. **One implementation deviation from the frozen design file, recorded here
   (design file not edited):** the design said "Warmup for S1 is 2 bars
   (A1's warmup)". A1's docstring says "warmup 2 bars" but its code enforces
   no warmup beyond a signal needing a prior bar (signals start at bar index
   1). My first run enforced idx ≥ 2 and skipped 5 signals A1 trades,
   giving $13.7028. Correcting S1's warmup to 1 bar (i.e. no warmup beyond
   the signal definition, exactly A1's code) reproduces $13.6564 to the cent.
   S2's rules (warmup 200, filter, sizing) are untouched by this fix.
3. **Controls check:** BTC buy price $57,301.86 and 2H start equity $18.6986
   reproduce blank-slate Part B exactly. BTC full-window final is $10.5508
   vs blank-slate's $10.5350 (+0.15%): the last 1d close used here is the
   25 Nov 2026 close ($60,458.01); the difference is the last-day close.
   EW100 $7.3344 vs $7.3234, same cause. No verdict changes under either.
4. **DSR:** S1 0.982, S2 0.985 (Lopez de Prado deflated Sharpe, K=7 trials, on
   daily equity returns, A3's method). Both clear the 0.95 numeric bar — but
   the test is in-sample (both the later-legs rule and the filter were
   designed on this window), so this is not proof of a live edge; it says the
   in-sample equity curves are smooth (max DD −0.9%), not that the edge is
   real out of sample. The filter does not change DSR materially (0.985 vs
   0.982) while costing $1.02 — DSR alone would miss the harm.
5. **Drawdowns are tiny for both** (−0.89% / −0.90%) because 1% sizing and
   16h holds diversify across dozens of concurrent positions; the worst
   single trade (−35.6% S1, −34.8% S2) costs at most ~0.36% of equity.
   Equity range: S1 $10.00 → $13.69 peak; S2 $9.99 → $12.64 peak.
6. **Per-coin PnL (S2):** top SYN +$0.157, DCR +$0.097, RSR +$0.084, PORTAL
   +$0.075, BONK +$0.071; bottom BANANAS31 −$0.040, MUBARAK −$0.017,
   W −$0.011, ENA −$0.010, GPS −$0.008. 92 of 100 coins traded at least once
   (S1: 95). Profit is broad, not one-coin concentrated — the S2-vs-S1 gap
   is a filter effect across the book, not one bad coin.
7. **Assumptions (frozen):** fill at close, zero slippage (least realistic —
   up to ~40 simultaneous crash positions), 0.15% round-trip fees, 1x long
   only, no stop/target, kill-switch $8.00 (never fired), 1% sizing, no
   concurrent cap, one position per coin. Prior-signal count is over the full
   global signal list (all coins, all ≥10% drops, irrespective of warmup or
   filter status), strictly-earlier timestamps in [t−16h, t).

## Verdict

**The high-vol filter hurts the later-legs bounce and should not be added to
it.** On the same engine, S2 ($12.6330, 288 trades, +8.49%/trade) loses to S1
($13.6564, 371 trades, +8.93%/trade) by $1.02 over the full window, with no
drawdown benefit (−0.89% vs −0.90%) and no DSR benefit (0.985 vs 0.982). The
isolated filter effect is −$0.95; the warmup accounts for only −$0.08. The
mechanism is visible in the cells: A3's filter separates first legs, but
within later legs the low-vol bucket it discards is the best one (+9.84% vs
+7.94%). The later-legs condition already does the regime selection the filter
was proxying for. Recommendation: keep S1 (later-legs only, 1%, no cap) as the
bounce regime; do not stack the high-vol filter on it. Both remain in-sample
results — a genuinely held-out test is still needed before sizing above 1%.
