# Blank-slate Worker 2 — Direction on 1d/3d, Magnitude, Per-coin Heterogeneity

**Isolation statement:** fresh instance. I used ONLY the raw Binance klines in
`~/workspace/gate-scanner/research/data/` (Sep 2024–Oct 2026 monthly zips + Nov 2026 daily
zips, 100 coins). I read no memory file, no prior report, no goal file, nothing else.
Timestamp normalisation applied (ms before Jan 2025, µs after; divide by 1000 when ≥10¹⁴),
sorted + deduped on open_time. 12h/1d/3d resampled from 1h (12h = 00:00/12:00 UTC,
1d = 24×1h, 3d = 72×1h aligned to 2024-09-01). The 12 ignored directories
(DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR) were not used.

**Method (all my own):** features from closed bars only — lagged log-returns (1, 2, 4, 8, 20 bars),
|ret1|, 20-bar rolling volatility, volume ratio/z vs 20-bar mean, taker-buy share (lag +
5-bar mean), lagged wick ratio, hour sin/cos, day-of-week. Targets: sign of next-1-bar and
next-4-bar return (direction); |return| next 1 and next 4 bars, and "big move" = |return|
above its train 75th percentile (magnitude). Models: LogisticRegression, XGBoost
(100 trees, depth 3), plus two rules — momentum (r4>0 → up) and mean-reversion (r1<0 → up).
All splits chronological 60/40 with a 4-bar gap. Hit rate reported only where n_test ≥ 100.
Full tables: `worker2_longtf_magnitude.json`.

**Two bugs found and fixed during the run (disclosed, not hidden):**
1. First run: a rolling-mean helper ran `cumsum` over an array starting with NaN, making one
   feature all-NaN — every cell came back "insufficient". Rewrote features vectorised
   (pandas rolling) and re-ran everything; sanity-checked on BTC before the full run.
2. First pooled direction numbers were WRONG (XGB AUC 0.59 on 1d, 0.63 on 3d): the pooled
   split cut the concatenated coin-major array by row index, so train held whole coins and
   test held other whole coins — a cross-coin split, not a chronological one. Redid it
   correctly (split each coin 60/40 first, then concatenate). The wrong numbers are kept in
   the JSON under `direction_pooled` for audit; the corrected ones are under
   `direction_pooled_corrected` and are the only ones cited here.

## 1. Direction on 1d and 3d — verdict: unpredictable

| Pooled (corrected, chronological) | next-1-bar | next-4-bar |
|---|---|---|
| 1d LR AUC / hit | 0.524 / 0.529 (base 0.542) | 0.526 / 0.554 (base 0.572) |
| 1d XGB AUC / hit | 0.527 / 0.525 | 0.533 / 0.551 |
| 3d LR AUC / hit | 0.542 / 0.534 (base 0.561) | 0.547 / 0.563 (base 0.579) |
| 3d XGB AUC / hit | 0.526 / 0.531 | 0.530 / 0.542 |
| Rules (mom / mean-rev AUC) | 1d: 0.485 / 0.504; 3d: 0.536 / 0.491 | 1d: 0.492 / 0.505; 3d: 0.546 / 0.480 |

Per-coin means: 1d next1 LR AUC 0.515, XGB 0.513 (98 coins); 1d next4 0.509 / 0.516;
3d next1 0.534 / 0.508 (87 coins); 3d next4 0.521 / 0.513 (85 coins). Median per-coin AUC
≈ 0.51 everywhere. Hit rates sit at or below the base rate (the test window is a downtrend:
up-rate 0.46 on 1d, 0.44 on 3d). **No model, no rule, no timeframe beats chance on direction.**

Coverage honesty: 1d reportable for 98/100 coins (HYPE, AERO too short — listed Sep 2026).
3d reportable for 87/100 (next1) / 85/100 (next4); 13–15 coins too short (HYPE, ASTER, WLFI,
PUMP, MORPHO, KITE, SKY, NIGHT, AWE, HAEDAL, 2Z, KMNO, AERO, ONDO, VIRTUAL). Full-history
3d coins have n_test ≈ 100–101; 21 coins have n_test 71–99 and I make no rate claim for them.
3d gives ~272 bars/coin at most, as expected.

### >60% cells (full lists in JSON: `flags_over60_hit` 34 cells, `flags_over60_auc` 27 cells)
Most >60% **hit** cells do NOT beat their base rate — they are the model predicting the
majority (down) class in a downtrending test window (e.g. WLFI 1d next1 LR hit 0.608 vs base
0.608; ENJ 1d next4 hit 0.622 vs base 0.670; 2Z rule 0.633 vs base 0.728). The one rule cell
that beats base on **both** splits: **PUMP, 1d next1, mean-reversion rule — hit 0.605 vs base
0.515, split-70 0.627 vs 0.524** (n=167/126). Interesting, not tradeable on its own.
AUC ≥ 0.60 cells that **also confirm ≥ 0.60 on the second (70/30) split** (9 coins):
ETH 3d next1 LR 0.692→0.639; ICP 3d next1 LR 0.671→0.681; ETHFI 3d next1 LR 0.629→0.700;
CHZ 3d next1 LR 0.632→0.618; SFP 3d next1 XGB 0.654→0.623; RENDER 3d next4 XGB 0.637→0.655
(hit 0.680→0.667); ONDO 1d next4 LR 0.622→0.622; GNO 1d next4 LR 0.610→0.600;
2Z 1d next4 LR 0.630→0.673.
**Multiple-testing warning:** ~800 direction cells were tested on 1d/3d. At n≈100,
SE(AUC)≈0.05, so AUC ≥ 0.60 is ~2σ and dozens of such cells are expected under pure chance;
~30 were found — consistent with chance. The 9 confirmed cells are the interesting tail but
remain plausibly artefacts. None is a tradeable claim without a fresh out-of-sample window.

## 2. Magnitude — verdict: real at 15m/1h, gone by 1d/3d, NOT monetisable

Pooled (n-weighted mean across coins), big-move = |return| above train 75th pct (base 25%):

| TF | horizon | XGB R² | Ridge R² | XGB big-AUC | Ridge big-AUC | vol-only big-AUC | pred-big actually big |
|---|---|---|---|---|---|---|---|
| 15m | next1 | 0.054 | 0.103 | 0.716 | 0.698 | 0.692 | 36.8% |
| 15m | next4 | 0.100 | 0.088 | 0.705 | 0.688 | 0.683 | 36.2% |
| 1h | next1 | 0.086 | 0.081 | 0.700 | 0.690 | 0.660 | 34.5% |
| 1h | next4 | 0.062 | 0.059 | 0.675 | 0.662 | 0.643 | 33.3% |
| 4h | next1 | 0.012 | 0.031 | 0.645 | 0.644 | 0.619 | 31.1% |
| 4h | next4 | −0.041 | −0.012 | 0.602 | 0.611 | 0.607 | 26.5% |
| 12h | next1 | −0.098 | −0.030 | 0.597 | 0.621 | 0.590 | 24.9% |
| 12h | next4 | −0.235 | −0.105 | 0.552 | 0.573 | 0.565 | 21.1% |
| 1d | next1 | −0.315 | −0.084 | 0.555 | 0.576 | 0.557 | 22.4% |
| 1d | next4 | −0.609 | −0.236 | 0.531 | 0.554 | 0.532 | 18.3% |
| 3d | next1 | −1.561 | −0.440 | 0.554 | 0.553 | 0.479 | 19.4% |
| 3d | next4 | −0.852 | −0.658 | 0.528 | 0.490 | 0.492 | 19.7% |

So **how big** the next move is predictable at 15m/1h (big-move AUC ~0.70, R² 0.05–0.10),
fading with horizon and gone by 1d/3d (AUC ~0.53–0.56, R² negative). Most of the signal is
plain volatility clustering: rolling 20-bar vol alone gives big-AUC 0.66–0.69 on 15m/1h;
the full feature set adds only ~0.02–0.04 AUC on top of it.

**Does direction help on big moves? No.** P(up | predicted big) vs P(up | big, unconditional)
vs P(up | all): 15m next1 0.464 / 0.501 / 0.447; 1h next1 0.472 / 0.499 / 0.462; 4h next1
0.470 / 0.488 / 0.467; 1d next1 0.458 / 0.477 / 0.458. Big moves are symmetric; knowing a
big move is coming tells you nothing about its sign.

**Monetisation — NO, not from this evidence.** Mean |return| on predicted-big bars does
exceed the 0.30% two-leg fee on every TF (e.g. 15m next1: 0.54% mean |r|, net +0.25%;
1h next1: 1.02%, net +0.72%; 1d next1: 3.74%, net +3.44%). That arithmetic is **not profit
and must not be read as profit**: a straddle pays option premium, and the premium IS the
market's price of expected |return| — it is not in this data (klines only, no options /
implied-vol data), nor are spread or time decay. A long+short perp pair nets zero minus
fees; there is no perp straddle. What the magnitude edge would need is buying options
*below* fair value because implied vol underprices the predictable part of realised vol —
untestable here, and crypto implied vol typically sits *above* realised vol (vol risk
premium works against the buyer). Verdict: magnitude edge is real at short horizons but
**not monetisable from this evidence**.

## 3. Per-coin heterogeneity — verdict: coins differ in wildness, not in direction predictability

1h descriptives (full table in JSON): per-bar vol 0.47%–2.32% (median 1.12%); lag-1 return
autocorr −0.264…+0.029 (median −0.016 — essentially zero for most coins); >5% one-bar moves
0.02%–2.07% of bars (median 0.44%); >2% bars 0.6%–12.5%; volume-spike-no-follow-through
0.15–0.46 (median 0.25 — volume spikes are usually followed by a move, not by nothing).

- **Direction is uniformly chance on 15m/1h:** best per-coin direction AUC (either model,
  either TF) median 0.518, maximum 0.553 (ASTER). **No coin reaches 0.58 on 15m/1h.**
  The same features/models fail everywhere at short horizons.
- **Direction dispersion on 1d/3d is small-n noise** (see §1 multiple-testing note).
- **Magnitude predictability DOES differ by coin:** SUN big-AUC 0.832 (15m) / 0.814 (1h) /
  0.775 (4h) / 0.720 (12h); SYN 0.788 / 0.788 / 0.749; ASTER 0.790 / 0.776 / 0.701 —
  consistent across TFs, large n. Weakest: AERO 0.630 / 0.608, HYPE 0.617 (1h), PUMP 0.551 (4h).
- Correlations of "wildness" with best direction AUC: extreme-bar freq −0.03, wick ratio
  −0.25, vol-spike-no-follow −0.22, autocorr −0.02 — at most a weak negative tilt for wicky
  coins, nothing that separates winners from losers.

**(a) Nothing works anywhere (max AUC ≤ 0.52 across every testable direction cell, all TFs):
HYPE, SKY, WIN.** (HYPE caveat: very short history, only 4 testable cells.) Note the bar is
strict; the median coin's best AUC is 0.518, so "nothing works" is nearly the default state.
**(b) Something works noticeably better than the pool:** direction — the 9 split70-confirmed
cells in §1 (ETH, ICP, ETHFI, CHZ, SFP, RENDER, ONDO, GNO, 2Z) plus the PUMP mean-reversion
rule; magnitude — SUN, SYN, ASTER (big-AUC 0.72–0.83 across TFs). All direction candidates
carry the multiple-testing caveat.
**(c) Erratic / manipulation-prone by my own measures.** Measures defined first:
(i) extreme-bar frequency = share of 1h bars with |return| > 5%; (ii) wick dominance =
median (high−low)/|close−open|; (iii) volume spikes with no follow-through = share of
top-5% volume bars whose next-bar |return| is below the median. Findings:
- Most extreme bars (1h): SYN 2.07%, BANANAS31 1.99%, MUBARAK 1.75%, BROCCOLI714 1.63%,
  PNUT 1.46%.
- **Wick measure failed as a discriminator:** median wick ratio is 2.00–2.35 for ALL coins,
  so "wicky" is not a coin property in this data — I do not lean on it.
- Vol-spike-no-follow is 0.15–0.46 everywhere (median 0.25): no coin shows volume spikes
  that systematically lead nowhere.
- Strongest single erratic signal: **BROCCOLI714, lag-1 autocorr −0.264** (next most negative
  is −0.089) — strong 1h mean reversion — plus the highest 1h vol (2.32%/bar) and 1.63%
  extreme bars. ATM (−0.089), GNO (−0.087), DCR (−0.083), AWE (−0.079) are the rest of the
  negative-autocorr tail.
- Coins in the top quartile on BOTH extreme-bar frequency and wick ratio: ZEC, WLD, PUMP,
  MUBARAK, BANANAS31, DCR, BROCCOLI714, ATM, PENGU, TRUMP. **Are these the coins where rules
  fail? No clear link:** their best 15m/1h direction AUCs are 0.508–0.528 — i.e. chance, but
  so is every other coin's (median 0.518). Wildness does not explain direction failure,
  because direction fails (nearly) equally on calm coins too.

## Overall verdict
Direction on 1d/3d is unpredictable (pooled AUC 0.52–0.55, per-coin mean ~0.51, hits at/below
base rate); the >60% cells are what chance produces across ~800 tested cells, with 9
second-split survivors that still need a fresh out-of-sample window. Magnitude is genuinely
predictable at 15m/1h (big-move AUC ~0.70, mostly volatility clustering) but decays to chance
by 1d/3d and cannot be monetised from klines alone — no options/premium data, and direction
adds nothing on big moves. Coins differ 5× in volatility and 100× in extreme-bar frequency,
but not in direction predictability (uniformly chance on 15m/1h); they do differ in magnitude
predictability (SUN/SYN/ASTER high, AERO/HYPE/PUMP low). The most erratic coin by the data
is BROCCOLI714 (autocorr −0.264, highest 1h vol).
