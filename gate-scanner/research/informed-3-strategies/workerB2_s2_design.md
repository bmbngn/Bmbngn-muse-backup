# Worker B2 — Strategy S2: High-Vol Later-Legs Bounce — DESIGN (FROZEN)

Date: 2026-11-28. Informed 3-strategies trade tests (item 9b), Worker B2.

**Status: rules frozen in writing BEFORE any backtest ran.** This file was written
after reading `informed-ml-100coin-2026-11-28.md` (Part A, Q1 and Q4),
`informed-ml-100coin/workerA1_bounce.md` and `informed-ml-100coin/workerA3_combos_new.md`,
and before `workerB2_s2.py` was executed. No rule in this file may be changed
after seeing a backtest result. Any deviation found during implementation must be
recorded in `workerB2_s2.md` as a deviation, not silently fixed by editing this file.

## 1. Question

Does Worker A3's high-vol regime filter ALSO help the later-legs bounce?
A3 measured the filter on the 5-concurrent-cap bounce: $10.6228 (+6.23%, DSR 0.414)
vs bounce alone $10.2507. A1 measured the later-legs bounce (no cap) at $13.6564
(−0.90% max DD, 371 trades, 77.1% win, +8.93% mean net/trade). S2 is the
combination: later-legs bounce AND high-vol regime only. The test is the
difference between S2 and S1 (later-legs bounce, same signals minus the filter)
run through the same engine — apples to apples.

## 2. Data

- Binance klines in `~/workspace/gate-scanner/research/data/`, 100 coins (the same
  100-coin universe as A1/A3: BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET,
  AXS, SAND, IMX, ARB, OP, STRK, PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE,
  INJ, HYPE, TRX, ZEC, SUI, ASTER, WLFI, ONDO, WLD, SHIB, PUMP, JUP, MORPHO,
  ENA, KITE, SKY, NIGHT, JST, DASH, AWE, WIN, DUSK, PORTAL, SYN, GPS, DODO,
  MUBARAK, LUNC, BANANAS31, GNO, DCR, CAKE, SUN, RIF, BROCCOLI714, ATM, GMX,
  PENGU, TRUMP, VET, FLOKI, W, BONK, ZK, VIRTUAL, PNUT, HAEDAL, 1MBABYDOGE, LPT,
  BAT, TWT, MANA, COMP, ZRX, EIGEN, SFP, GRT, ENJ, SUSHI, 1INCH, HOT, CRV,
  ETHFI, CHZ, SNX, XVS, ENS, 2Z, S, POL, PYTH, NEO, KMNO, RSR, AERO, ICP, ALGO).
- Timeframe: 4h bars only. Window: 1 Sep 2024 → 25 Nov 2026.
- Technical notes (as verified in Part A): timestamps normalised by dividing by
  1000 when the value is ≥10^14 (µs→ms); sorted; deduped on open_time (HOT 4h has
  one duplicate row); directories are `_klines15`, not `_klines15m`; listing
  starts recorded per coin and are not gaps.
- Columns used per 4h bar: open, high, low, close, quote volume (volume needed
  only for the S1/S2 engine's close prices; the high-vol filter uses closes only).

## 3. Rules (frozen)

### 3.1 Signal — the crash (identical to A1)

A signal occurs at the close of a 4h bar whose single-bar return is
`close[t] / close[t-1] − 1 ≤ −10%`. The signal is known only at that bar's close;
there is no lookahead.

### 3.2 Later-legs condition (A1 variant (c), exactly as A1 defined it)

Enter ONLY if at least one prior such signal (any coin, strictly earlier
timestamp) occurred in the last 16h, i.e. with a timestamp in `[t − 16h, t)`.
Implementation: global sorted list of all crash-signal timestamps across all
100 coins; count via bisect on `[t−16h, t)`; require count ≥ 1.

Frozen clarifications (decided now, before running):
- "Prior such signal" means a ≥10% single-bar drop on ANY coin — it does NOT
  need to have passed the high-vol filter itself, and it does NOT need to have
  been traded. The prior-signal count is over the full global signal list from
  the window start, irrespective of warmup or filter status. This is A1's
  counting (A1 counted all signals in its global list), and it is the only
  reading under which "later legs" means "the crash has already started".
- First legs (0 priors in 16h) are skipped. A1 measured first legs at −0.50%
  mean net (n=266, P(up) 47.0%) vs 1–5 priors +8.68% (n=380, P(up) 76.3%).

### 3.3 High-vol regime filter (A3's definition, EXACTLY as defined in workerA3_combos_new.md — quoted verbatim, not redefined, not tuned)

> "take the bounce long ONLY when the coin is in a high-volatility regime at the
> crash bar: trailing 20-bar (4h) standard deviation of bar returns, computed
> over bars t−20..t−1 (crash bar excluded), is ABOVE the median of that same
> 20-bar std over the trailing 180 bars. Otherwise skip the signal."

Implementation, exactly as in A3's code (`workerA3_combos_new.py`):
- `bar_ret[t] = close[t]/close[t-1] − 1` (first bar NaN → 0 for the std computation).
- `std20[t]` = pandas rolling(20, min_periods=20) sample standard deviation
  (ddof=1) of bar returns, shifted by 1 — i.e. the std over bars `t−20..t−1`,
  crash bar excluded.
- `med_std[t]` = pandas rolling(180, min_periods=180) median of `std20` —
  i.e. the median of that same 20-bar std over the trailing 180 bars (including
  the current bar's `std20` value, as in A3's code).
- High-vol at bar t iff `std20[t] > med_std[t]` (strictly above; NaN → False,
  i.e. not high-vol).
- No threshold tuning, no alternative window, no per-coin calibration. The
  definition is taken as given.

### 3.4 Entry

Buy (long only) at the close of the signal bar, at that bar's close price, IF
all of: (a) crash signal (§3.1), (b) later-legs condition (§3.2), (c) high-vol
regime (§3.3). Fill at close with **zero slippage** (stated assumption).
One position per coin at a time: if a signal fires for a coin already held,
skip it (counted as skipped_holding).

### 3.5 Exit

Hold exactly 4 bars (16h); exit at the close of the 4th bar after entry.
No stop, no target, no trailing exit, no early exit for any reason except the
kill-switch (§3.8). If the 4th-bar exit falls past the window end, liquidate at
the last in-window close.

### 3.6 Sizing

**1% of current equity per trade.** Sizing base = mark-to-market equity
(cash + open positions marked at latest closes) computed once per bar close,
before that close's entries (A1's convention: all entries at the same bar
close share the same equity snapshot). No leverage (1x). No concurrent-position
cap (the cap is the thing A1 showed destroys this edge; S2 tests the filter,
not the cap).

### 3.7 Fees

0.15% round trip: 0.075% on entry, 0.075% on exit. Entry: units =
notional × (1 − 0.00075) / entry price; cash −= notional. Exit: proceeds =
units × exit price × (1 − 0.00075); cash += proceeds. Net return per trade =
proceeds / notional − 1.

### 3.8 Risk limits / kill-switch

Hard kill-switch: stop trading entirely if mark-to-market equity falls below
**$8.00** at a bar close. On triggering, liquidate all open positions at that
close (exit fee paid) and take no further entries. (A1's kill-switch never
fired in any variant; it is retained unchanged.)

### 3.9 Warmup

Trade only once enough bars exist for the high-vol regime definition: **200
bars per coin** (180 trailing bars of the 20-bar std; first valid `med_std`
appears at bar index 199). Signals on bars before a coin's 200th bar are
skipped (counted as skipped_warmup). The later-legs prior-signal count is NOT
subject to warmup (§3.2). The high-vol filter needs no other warmup.

### 3.10 Coins, timeframe, leverage

- Coins: all 100 (no category, listing-age or other sub-selection).
- Timeframe: 4h only.
- Leverage: 1x, long only. No shorts.

## 4. Comparison run — S1 later-legs bounce through the same engine

To make the filter's contribution apples-to-apples, the SAME engine runs S1:
identical rules except §3.3 is omitted (enter on crash + later-legs only),
same 1% sizing, no cap, hold 4 bars, same fees, same kill-switch, same window.
Warmup for S1 is 2 bars (A1's warmup — the high-vol warmup does not apply when
there is no high-vol filter). Expected replication check: A1 variant (c)
reported $13.6564, −0.90% max DD, 371 trades, 77.1% win, +8.93% mean
net/trade. If my engine does not reproduce that (to within rounding / the
documented engine-convention differences below), the discrepancy must be
investigated and reported before any S2 conclusion is drawn.

Engine convention (A1's `run_backtest`, adopted unchanged): entries share one
equity snapshot per bar close (computed after that bar's exits); exits are
processed before entries at each close; stop logic absent (no stop in either
run); trades entered so late their 4th-bar exit falls past the window are
liquidated at the last in-window close; daily equity curve is built from
per-bar-close equity snapshots sampled at each day end.

## 5. Controls (computed from the data, daily-close convention)

- Buy-and-hold BTC: buy at the first 1d close on/after 1 Sep 2024, hold to the
  last 1d close on/before 25 Nov 2026. 1d bars resampled from 1h klines,
  aligned to UTC midnight (A1's resampling).
- Buy-and-hold equal-weight 100 coins: same convention, $10 split equally
  across all 100 coins at the first 1d close on/after 1 Sep 2024 (a coin listed
  after 1 Sep 2024 enters at its first 1d close; its slice sits in cash until
  then — frozen choice, stated here), hold to the last 1d close.
- Both controls reported for the full window and for the second half
  (1 Jul 2025 → 25 Nov 2026, same convention: start price = first 1d close
  on/after 1 Jul 2025).

## 6. Reporting (frozen before running)

- Full window (1 Sep 2024 → 25 Nov 2026) AND second half (Jul 2025 → Nov 2026)
  separately. Second half for the strategies = sub-period of the same
  full-window run: equity at 1 Jul 2025 (daily-curve value at end of
  30 Jun 2025) → final capital, plus 2H trades / win rate / mean net per trade
  (trades entered on/after 1 Jul 2025 00:00 UTC). This is the blank-slate Part B
  convention (e.g. S1: $10.0906 → $10.2507, +1.59%).
- Metrics each: final capital, return, max drawdown (full window; 2H drawdown
  also reported), trades, win rate, mean net/trade, worst/best trade,
  signals seen, skipped counts (warmup / later-legs rule / high-vol filter /
  holding), kill-switch fired or not, daily equity curve.
- DSR (Lopez de Prado deflated Sharpe on daily equity returns, K=7 trials,
  as in A3) for S2 and for the S1 comparison run.
- Diagnostic cell stats (reporting only, not rules): for the S2-filtered
  signals vs later-legs-only signals vs all crash signals — n, P(up next 4),
  mean next-4 return net of fees — to show whether the filter separates
  within the later legs, as A3's cell did for all crashes (high-vol 67.5% /
  +5.53% vs low-vol 57.9% / +3.41%).

## 7. Justification for each rule (from the Part A findings)

- **Crash ≥10% single 4h bar (Q1):** the strongest robust cell — n=664,
  P(up next 4) 64.9% vs 47.6% base, mean +4.96% (+4.81% net). Bigger drops
  bounce more (≥15%: 80.9% / +9.19%); single-bar crashes beat multi-bar
  slides of the same size (w1 64.9% vs w4 54.6% vs w24 52.3%). Small drops
  (2–5%) are noise. The bounce dies at 1d for multi-bar drops and entirely
  at 3d — hence 4h, hence ≥10%, hence single-bar.
- **Later legs only (Q1 §3):** the concurrency problem is solved by taking the
  later legs, not the first. First legs average −0.50% (n=266); 1–5 priors
  +8.68% (n=380, P(up) 76.3%); cluster rank 5+ +9.93% (n=319). A1 variant (c)
  later-legs-only, 1%, no cap: $13.6564, −0.90% DD — the best regime in Part A.
  The 5-concurrent cap takes ranks 0–4 (mean ≈ −0.3%) and blocks rank 5+.
- **No concurrent cap:** A1 (a) no-cap 1% = $13.4151 vs S1 5-cap $10.2507;
  the cap destroyed ~93% of the no-cap edge. S2 tests the filter, so the cap
  must not confound it.
- **High-vol filter (Q4 (a)):** A3's best combination. Cell: high-vol crashes
  bounce 67.5% / +5.53% vs low-vol 57.9% / +3.41% — the filter genuinely
  separates, unlike volume (64.9% vs 64.7%, no separation). Trade test on the
  5-cap bounce: $10.6228 vs $10.2507, DD −4.66% vs −6.76%, mean net/trade
  3.1×. DSR 0.414 — below the 0.95 bar, unproven, which is why this test
  asks whether it also helps the much stronger later-legs base. The filter
  definition is used exactly as A3 defined it; any redefinition would make
  the comparison meaningless.
- **Hold exactly 4 bars:** the cell is defined on the next-4-bar return; the
  bounce is a 16h phenomenon at 4h. No stop: A1 found a stop (crash low −2%)
  costs ~$0.07–0.16 of final capital and much win rate in every variant
  (positions stop out then recover by bar+4); it is insurance, not alpha, and
  S2 is an alpha test, not an insurance test.
- **Sizing 1%:** A1's (c) sizing; at 1% the worst single trade (−44.1% RIF)
  costs at most 0.44% of equity, and peak concurrent exposure (30–40
  positions in a crash cluster) stays survivable. No sizing change: the
  question is the filter, not the sizing.
- **Kill-switch $8.00:** A1/A3 convention, retained unchanged; never fired
  in Part A variants.
- **Fade caveat carried forward (Q1 §2):** the edge faded in magnitude —
  recent 6m (25 May–25 Nov 2026) 60.6% / +2.53% vs early ~75% / +11%. Sizing
  must use the recent mean, not the +4.96% headline; the second-half split
  is the check on whether the later-legs + high-vol combination holds up
  where the edge is weakest. The second half is selection-contaminated (same
  window the rules were designed on) — it is a fade check, not a holdout.
- **Known limitation (A1's caveat, adopted):** everything is in-sample on the
  discovery window; the later-legs rule was designed from the same buckets it
  is tested on; zero-slippage fills across up to ~40 simultaneous crash
  positions is the least realistic assumption. A genuinely held-out test is
  needed before sizing above 1%.

## 8. What would count as "the filter helps"

S2 beats S1 on final capital (full window) AND does not materially worsen max
drawdown, with the diagnostic cell showing the filter separates within later
legs. S2 below S1 on final capital = the filter hurts the later-legs bounce
(even if S2 still beats the 5-cap numbers — the comparison that matters is
S1-through-my-engine, not A3's capped numbers). DSR is reported for both; the
harness bar (DSR > 0.95) applies to any claim that S2 is a proven edge, and
neither A1's (c) nor A3's (a) cleared it.
