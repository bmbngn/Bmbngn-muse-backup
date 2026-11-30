# Trading-challenge controls — computed 2026-11-28

Window for the challenge: **1 Sep 2024 → 25 Nov 2026** (816 days, 2.2356 yrs).
Initial capital **$10** each. Recompute scripts:
`controls_compute.py` (controls 1–2) and `controls_basis_recompute.py` (control 3),
in this directory. Raw per-coin numbers in `controls_raw.json` / `controls_basis.json`.

## Controls table (all on a $10 start)

| Control | Final capital on $10 | Total return | Max DD | Method note |
|---|---|---|---|---|
| 1. Buy-and-hold BTC | **$10.54** ($10.5350) | **+5.35%** | **52.97%** | $10 BTC spot at 1 Sep 2024 close, held to 25 Nov 2026, less 0.15% round-trip fee |
| 2. Buy-and-hold equal-weight 24 coins | **$4.93** ($4.9315) | **−50.69%** | **81.87%** | $10/24 per coin at 1 Sep 2024 close, held to 25 Nov 2026, less 0.15% round-trip fee |
| 3. Static basis trade (long spot + short perp, EW 24) | **$10.15** ($10.1450) *extrapolated*; **$10.03** ($10.0318) *over the funded sub-window* | **+1.45%** extrapolated over full window; **+0.32%** over the 179.67-day funded sub-window | **0.47%** (funding-inclusive equity DD, funded sub-window) | Pooled net +0.6458%/yr (reproduces Phase 8's +0.65%/yr exactly); full-window figure is an extrapolation — see caveat |
| 4. Phase 4 scanner control S1 at 20x | **$7.01** ($7.0111) | **−29.9%** | **35.75%** | $0.7011 on $1 (Phase 4 report) scaled ×10 linearly; S1 window is 1 Jul 2025 → 25 Nov 2026, not the challenge window |

## 1. Buy-and-hold BTC — REPRODUCED from data (no prior report number to match)

- Data: Binance-vision 1h klines, `research/data/btc_klines1h/` (same dataset as Phases 2–10).
- Entry: close of the 23:00 UTC 1h bar on 2024-09-01 = **$57,301.86**. Exit: close of the
  23:00 UTC 1h bar on 2026-11-25 = **$60,458.01**. Gross return +5.51%; less the single
  0.15% round-trip fee → **$10.5350, +5.35%**.
- Max DD **52.97%** on the daily-close equity curve: peak $21.75 on 2025-10-06
  (BTC daily close $124,658.54) → trough $10.23 on 2026-06-30. BTC gave back the whole
  Oct-2025 top and ended the window barely above its Sep-2024 entry.
- Sanity: entry price matches the known Sep-2024 level (~$57–58k); no prior report
  published a BTC B&H number for this window, so there is nothing to reproduce against —
  this is a fresh computation, not a verification.

## 2. Buy-and-hold equal-weight 24 coins — REPRODUCED from data (fresh computation)

- Coin list verified against the Phase 2 bake-off / `phase7/common.py` COINS (identical):
  BTC, ETH, BNB, PEPE, SOL, LINK, TAO, RENDER, FET, AXS, SAND, IMX, ARB, OP, STRK,
  PENDLE, QNT, POLYX, FIL, AR, THETA, UNI, AAVE, INJ.
  (Also matches the Track D 24-coin dataset in `explore-all-2026-11-27.md`.)
- Method: $10/24 = $0.4167 per coin at each coin's 1 Sep 2024 close (23:00 UTC 1h bar),
  held to each coin's 25 Nov 2026 close, no rebalancing, less 0.15% round-trip fee
  on the final value. Gross final $4.9389 → **net $4.9315, −50.69%**.
- Max DD **81.87%** on the daily-close equity curve: peak $22.74 on 2024-12-08 →
  trough $4.12 on 2026-06-10. The basket more than doubled by Dec 2024, then lost
  four-fifths of its value.
- Only **3 of 24 coins** finished positive. Best: **QNT +139.8%** ($60.60 → $145.30,
  slice final $0.9990). Next: BNB +8.1%, BTC +5.5%. Worst: **OP −94.9%**
  ($1.357 → $0.0693, slice final $0.0213), IMX −92.8%, STRK −91.3%.
  Every other alt finished −12.7% (LINK) or worse; the median coin lost ~−76%.
- Implication for the challenge: equal-weight alt exposure was a disaster over this
  window — a strategy that merely avoids alts and holds BTC already beats this control
  by ~56 points. Any challenge design must beat **$10.54 (BTC)**, not just $4.93.

## 3. Static basis trade — REPRODUCES Phase 8 EXACTLY

- Cited report: `phase8-funding-basis-2026-11-28.md` — pooled net **+0.65%/yr**.
- Recomputation: re-ran worker B's method exactly (same files
  `phase8-funding/worker-basis-funding_*_USDT.json`, `spot_*`, `fut_*`; gross =
  Σ r_i × F(day_i)/F0 with F = Gate futures 1d close, F0 = 2026-05-31 close;
  net = gross − 0.38% round-trip; annualise ×365/days).
  Result: **24/24 coins reproduce to <1e-9**; pooled gross +0.6980%, net +0.3180%,
  **net annualised +0.6458%/yr** — the report's +0.65%/yr, reproduced exactly
  (0.6458 rounds to 0.65). Pooled MTM max DD 0.1693% and funding-inclusive equity
  max DD **0.4698%** also reproduce exactly.
- Per-coin extremes (recomputed, = report): best AR +8.25%/yr, THETA +6.49%,
  UNI +6.36%; worst SAND −26.44%/yr, QNT −13.65%/yr, POLYX −7.32%/yr.
- **CAVEAT — the full-window $10 figure is an extrapolation, not a measurement.**
  Gate's public funding endpoint has a 180-day wall: funding is observable only
  **1 Jun 2026 → 27 Nov 2026** (179.67 days; see `worker-basis.md` §1 — "No
  extrapolation beyond the window"). No funding data exists on disk for
  Sep 2024 – May 2026, so a true full-window basis final capital **cannot** be
  computed. Two figures are given instead:
  - Measured: **$10.0318** over the actual 179.67-day funded sub-window
    (net +0.3180% after the 0.38% round-trip cost), max DD 0.47%.
  - Extrapolated (assumes the +0.6458%/yr rate held constant for the whole
    816-day window — NOT observed): **$10.1450, +1.45%**. Use this only as the
    comparability figure for the challenge table, and flag the assumption.
  - A naive sum-of-rates recomputation (no price-weighting) gives pooled gross
    +0.645% vs the correct price-weighted +0.698% — price-weighting matters
    (SAND: −15.46% naive vs −12.63% price-weighted, because its price collapsed
    while funding stayed negative). The exact reproduction above uses
    price-weighting, as worker B did.
- Note the cost base: 0.38% round trip is Gate VIP-0 (0.10% spot + 0.05% perp
  taker + 2 bps spread × 4 executions), not the 0.15% used for the spot controls.
  At a 1.00% round-trip stress the pooled yield is −0.61%/yr (Phase 8).

## 4. Phase 4 scanner control S1 at 20x — VERIFIED from raw run data

- Cited report: `phase4-leverage-2026-11-27.md` — S1 final **$0.7011 on $1 (−29.9%)**,
  42 trades, 38.1% win, max DD 35.8%, 1 life used, 0 burned.
- Verification (not just copying the report): `phase4/scanner-family/results.json`
  (`s1_20x`, life 1) gives final **0.7011109166**, net −0.29888908, fees $0.10930,
  funding +$0.00093, gross −$0.19051, **max DD 35.7544%**, min equity $0.68908,
  accounting error 7.2e-16. The equity CSV `equity_s1_20x_20x_net.csv` ends
  2026-11-25 at 0.701111. **Reproduces exactly.**
- Scaling to a $10 start: **$0.7011109 × 10 = $7.0111, −29.9%, max DD 35.75%**
  (max DD is scale-invariant). Scaling is linear because the simulator sizes every
  trade as a fixed multiple of equity (2× equity notional per trade at 20x) and the
  life-burn threshold is a fixed 50% equity fraction — the $10 run is the $1 run
  multiplied by 10 throughout. Caveat: at $10 the $1 minimum-notional / fee
  granularity issues that bind a $1 account do not apply, so the scaled figure is
  the clean comparability number, not a literal $10-account simulation.
- **Window mismatch, flagged:** S1 ran **1 Jul 2025 → 25 Nov 2026**, not the challenge
  window (1 Sep 2024 → 25 Nov 2026). It is the closest available scanner control;
  the challenge strategy's window is ~10 months longer. Do not present S1 as a
  same-window control without this note.

## Reading the four controls together

- The bar is BTC, not the alt basket: **$10.54** (+5.35%) with a brutal 53% drawdown.
- The alt basket (−50.7%, 82% DD) shows what unselective long exposure did in this window.
- The basis trade is the low-risk anchor (+1.45% extrapolated, 0.47% DD) — it proves
  a near-zero-volatility positive return existed, but it is tiny.
- The scanner control S1 (−29.9% at 20x) is the strategy-family baseline the challenge
  design must beat — and note S1 at 1x was $0.9839 (−1.6%), so leverage, not signal,
  did most of the damage.
- A challenge strategy that finishes between $7.01 and $10.54 has beaten the scanner
  but lost to doing nothing in BTC. Finishing above $10.54 means beating buy-and-hold.
