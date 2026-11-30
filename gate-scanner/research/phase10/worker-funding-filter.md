# Phase 10 — Item A: Funding-filter basis test (worker report)

**Question:** Phase 8 closed the static basis hold (+0.65%/yr pooled net). Does a
funding filter / exit rule — the only follow-up candidate Phase 8 left open —
beat the static hold net of the turnover it adds?

**Verdict in one line:** No variant beats the static hold — the best (weekly
top-5 rotation) loses −3.21%/yr net; every filter saves ~1pp of funding and
pays 8–28pp in turnover, so the funding-filter follow-up is closed too.

## 0. Fixed definitions (written BEFORE any run — 2026-11-28)

### 0.1 Shared method (identical to Phase 8 unless stated)

- **Window:** 2026-06-01 00:00 UTC → last settlement 2026-11-27 (8h coins 16:00,
  4h coins 20:00). 179.67 days. No extrapolation (Gate 180-day wall).
- **Coins:** the same 24 as Phase 8. Five settle every 4h (TAO, RENDER, IMX,
  STRK, POLYX); nineteen every 8h. Settlement counts 540 / 1,080.
- **Trade:** long 1 coin spot + short 1 coin perp (delta-neutral hedge).
  Funding collected while in position: per settlement, `r_i × F(day_i)/F_entry`,
  as % of entry notional — same price-weighting as Phase 8. `F_entry` is the
  Gate futures 1d close of the UTC day BEFORE the entry date (the close known
  at entry time; for the window-start entry this is the 2026-05-31 close,
  exactly Phase 8's `F0`). Same for the spot reference `S_entry`.
- **Costs:** one leg (enter OR exit of both spot + perp) = 0.19% of notional
  at base (spot taker 0.10% + 2 bps spread + perp taker 0.05% + 2 bps spread),
  so one full round trip = 0.38%, matching Phase 8's base. Sensitivities:
  0.58% round trip → 0.29%/leg; 1.00% round trip → 0.50%/leg. Every entry and
  every exit is charged. No cost is charged for a decision that leaves the
  position unchanged.
- **Denominator:** $1 of hedge notional per coin slot (Phase 8's convention;
  the short's margin is NOT counted as extra capital — same flattery, stated).
  Annualisation: net % × 365 / 179.67 over the full window for every variant,
  including variants that start late or sit flat — the warmup / idle time is
  part of the strategy's cost.
- **No lookahead:** a funding rate is known only after its settlement prints.
  A filter decision at settlement `t` uses only settlements with timestamp
  ≤ `t` (Variants 1–2) or < the rebalance time (Variant 3). A position
  entered after settlement `t` collects no funding from `t` itself, only from
  settlements > `t`. A position exited after settlement `t` still pays `r_t`
  (it was open at `t`).
- **MTM / drawdown:** daily hedged MTM while in position at the day's close =
  `(S−S_entry)/S_entry − (F−F_entry)/F_entry` vs the position's own entry
  references; MTM = 0 on days flat at the close. Equity(day) = MTM(day) +
  cumulative funding through that day − cumulative leg costs through that day.
  Max DD = worst peak-to-trough fall of the series starting at 0 (2026-05-31).
  Pooled MTM/equity = equal-weight mean of the 24 per-coin daily series
  (Variant 3: the true portfolio series, see §0.4).
- **Prices:** Gate spot + Gate futures 1d closes, same venue (Phase 8 files).
  Last candle 2026-11-27 is a partial day, as flagged in Phase 8.

### 0.2 Variant 1 — Exit-on-negative (N = 3)

- Enter at window start (position open from the first settlement, 2026-06-01
  00:00) unconditionally, exactly like the static hold.
- After each settlement prints, count consecutive settlements with `r < 0`
  (strictly negative; `r = 0` breaks the run). When the count reaches **3**,
  exit immediately after that settlement (it still pays `r_t`); flat from the
  next settlement on.
- Re-enter after the first settlement with `r > 0` (strictly positive)
  following an exit. That settlement itself is NOT collected (flat at `t`);
  collection resumes from the next settlement.
- If funding never turns positive again, the coin stays flat to window end.
- A position still open at window end is exited at the last settlement and
  charged the exit leg.

### 0.3 Variant 2 — Above trailing 30-day median (stay in iff r ≥ median)

- **Warmup:** flat 2026-06-01 → 2026-06-30. No position until a full 30-day
  trailing window exists. Trading starts at the first settlement on
  2026-07-01 00:00 UTC.
- At every settlement `t` from 2026-07-01, compute the median of all
  settlements with timestamps in `(t − 30d, t]` (includes `r_t` itself;
  90 settlements for 8h coins, 180 for 4h coins).
- Target state: IN iff `r_t ≥ median`, OUT iff `r_t < median`. If the target
  differs from the current state, enter/exit after settlement `t`, effective
  for settlements > `t`.
- `≥` (not `>`) is deliberate: funding is pinned exactly at the +0.0100%
  cap on up to 90% of settlements, so for the top coins the trailing median
  IS the cap; a strict `>` would keep them flat whenever funding sits at the
  cap, which is the normal state. The rule as written exits only when funding
  drops below its own trailing median.
- A position still open at window end is exited at the last settlement and
  charged the exit leg.

### 0.4 Variant 3 — Weekly top-5 rotation by trailing 7-day mean funding

- **Rebalances:** every Monday 00:00 UTC, starting 2026-06-08 (first Monday
  with a full 7-day lookback; flat 2026-06-01 → 2026-06-08) through
  2026-11-23 — 25 rebalances. (2026-06-01 is itself a Monday, but there is no
  trailing history at window start.)
- At each rebalance time `T`, rank all 24 coins by the plain mean of their
  settlement rates with timestamps in `[T − 7d, T)` (settlements strictly
  before `T`; the Monday 00:00 settlement itself is excluded). Hold the
  **top 5**, equal-weight (1/5 of portfolio capital each). Coins in the top 5
  at consecutive rebalances stay in at no cost; coins entering or leaving pay
  one leg (0.19% base) on their allocated notional.
- Tie-break (exact ties are possible: capped funding pins means): higher
  trailing 30-day mean, then coin name alphabetical.
- A coin entering at `T` collects funding only from settlements with `t > T`.
  All positions still held are exited at window end (last settlement) and
  charged the exit leg.
- **Pooled number = the true portfolio return:** portfolio capital $1, split
  equally among the 5 held coins, so portfolio net = (1/5) × Σ_coins
  (funding collected while held − leg costs), annualised over 179.67 days.
  Per-coin yields in the table are the per-coin-slot figures (funding while
  held − costs, on $1, annualised over the window); the pooled portfolio
  number equals (24/5) × the mean of the per-coin-slot nets. This is the
  return on deployed capital, comparable to the static pooled +0.65%/yr.
  (Idle capital is NOT redeployed in Variants 1–2 either — the pooled mean
  there is likewise the return on $1 per coin slot, flat periods included.)

### 0.5 What counts as beating the static hold

Pooled net annualised yield > +0.65%/yr at base costs (0.38% round trip),
with the 0.58% and 1.00% sensitivities reported alongside. A variant that
beats static only at base costs but goes negative at 0.58% is noted as such.

## 1. Validation: the engine reproduces Phase 8

Before running the variants, the same engine with an always-in rule was run
as a static hold. It reproduces Phase 8 almost exactly: pooled net
**+0.637%/yr vs Phase 8's +0.65%/yr** (difference 0.013pp), max per-coin
difference 0.037pp (AR +8.28% vs +8.25%). The residual is the entry-reference
convention (§0.1: previous-day close, identical to Phase 8 for the window-start
entry). All variant numbers below come from this validated engine.

## 2. Results — pooled

| Variant | Net ann. % base (0.38% RT) | Net ann. % mid (0.58%) | Net ann. % stress (1.00%) | Pooled MTM max DD % | Pooled eq. max DD % | Entries | Exits | Legs |
|---|---|---|---|---|---|---|---|---|
| Static hold (Phase 8) | **+0.65** | +0.24 | −0.61 | 0.17 | 0.47 | 24 | 24 | 48 |
| V1 exit-on-negative N=3 | −13.02 | −21.64 | −39.73 | 0.18 | 6.37 | 509 | 509 | 1,018 |
| V2 above 30d median | −52.62 | −82.04 | −143.83 | 0.16 | 25.89 | 1,738 | 1,738 | 3,476 |
| V3 weekly top-5 rotation | −3.21 | −8.00 | −18.07 | 0.68 | 1.92 | 59 | 59 | 118 |

**No variant beats +0.65%/yr.** Not one is even positive at base costs. V3 is
the least bad by a wide margin, and it still loses 3.86pp/yr against the
static hold.

## 3. Why the filters lose — the funding/turnover arithmetic

The core numbers, per $1 of notional over the 179.67-day window:

| | Gross funding collected | Turnover cost | Net over window |
|---|---|---|---|
| Static | +0.70% | 0.38% (1 RT) | +0.32% |
| V1 (mean per coin) | +1.65% | 8.06% (21.2 RT/coin) | −6.41% |
| V2 (mean per coin) | +1.62% | 27.52% (72.4 RT/coin) | −25.90% |
| V3 (portfolio) | +2.91% | 4.48% (59 RT) | −1.58% |

The filters *do* work directionally on the funding leg — V1/V2 collect more
than twice the static gross funding. But the improvement is ~+0.95pp over the
window, while the turnover that buys it costs 8.06pp (V1) and 27.52pp (V2).
The filter saves ~1pp and pays 8–28pp. V3 concentrates well (portfolio gross
2.91% vs static 0.70%) but its 59 round trips still cost more than the
funding it collects.

The break-even arithmetic makes this structural, not a tuning miss. Funding
upside is capped at **+0.03%/day for every coin** (3 × +0.0100% for 8h coins,
6 × +0.0050% for 4h coins). One 0.38% round trip therefore costs **12.7 days
of maximum possible funding**. A filter must save more than 12.7 days of
funding per round trip just to break even — before counting the funding
forgone while flat. V1 averages 21.2 round trips per coin, so it would need
to save ~269 days of funding inside a 180-day window. V2 needs ~920 days.
No N, no median window, no rotation frequency can fix that: the round trip
costs 38 capped settlements and the funding it dodges is worth a few
settlements at most.

Two secondary observations:

- **V1's gross improvement mixes two effects.** Part is genuine
  negative-dodging — SAND's gross improves from −12.63% (static) to −4.83%
  (V1 dodges its 40-settlement negative run in Sep–Oct), the clearest case.
  Part is redeployment price-weighting: a re-entry redeploys the full $1 at
  the new price, so funding per $1 rises after price falls. The split does
  not matter for the verdict — costs exceed the total improvement by 8×.
- **V1 helps only the two worst coins, slightly.** SAND −24.49% vs static
  −26.44% (+1.95pp) and QNT −12.32% vs −13.65% (+1.33pp) are the only
  improvements in V1; every other coin is worse, most by 10–20pp. POLYX,
  the third loser, gets *worse* (−16.46% vs −7.32%) because it churns
  (21 round trips) through short negative runs. INJ is the worst V1 case
  (−27.97% vs static −1.11%): 36 negative runs ≥ 3, 37 round trips.
- **V2 churns because the median is the cap.** For the top coins the
  trailing 30-day median IS the +0.0100% cap (funding pinned there 74–90%
  of settlements), so any single dip below the cap flips the coin out and
  the next cap print flips it back in. Each flip costs 0.38%; the funding
  dodged by sitting out one settlement is ~0.005–0.01%. TAO/STRK/POLYX
  (4h coins, 2× the settlements) flip 105–122 times each. The warmup cost
  (flat all of June) is minor next to this.
- **V3 holds the right coins and still loses.** THETA was held 20/25 weeks,
  AR 19/25, AXS 16/25 — the rotation does concentrate in the best funders,
  and its portfolio gross (5.91%/yr annualised) is the best of the three
  variants. But 59 round trips × 0.38% on 1/5 of capital each = 4.48% of
  portfolio over the window, against 2.91% collected. Even at zero turnover
  cost V3's ceiling is +5.91%/yr gross — a better savings account, not a
  trading return — and it needs 25 correct weekly ranking decisions to get
  there. The per-trade math is brutal at this scale too: a round trip costs
  0.38% on a coin's allocation, while that coin earns at most 0.21% in a
  maximum-funding week (0.03%/day × 7) — one round trip costs ~1.8× a
  maximum-funding week.

## 4. Per-coin results

Net annualised % at base / mid / stress round-trip costs; MTM DD and equity
DD at base costs; entries = number of entries (exits equal entries in V1/V2;
in V3 exits equal entries including the window-end exit).

### 4.1 V1 — exit-on-negative N=3 (pooled −13.02%)

| Coin | Gross % | Net ann. base | Net ann. mid | Net ann. stress | MTM DD % | Eq. DD % | Entries | Legs |
|---|---|---|---|---|---|---|---|---|
| THETA | 4.48 | +3.70 | +0.86 | −5.12 | 1.64 | 2.30 | 7 | 14 |
| IMX | 3.79 | +2.29 | −0.55 | −6.52 | 2.27 | 2.76 | 7 | 14 |
| AR | 4.35 | +1.11 | −2.96 | −11.49 | 1.59 | 2.35 | 10 | 20 |
| BTC | 2.07 | −2.75 | −6.41 | −14.09 | 0.06 | 1.44 | 9 | 18 |
| AXS | 2.64 | −3.89 | −8.77 | −19.01 | 0.75 | 3.64 | 12 | 24 |
| PENDLE | 2.56 | −6.38 | −12.48 | −25.27 | 1.27 | 3.71 | 15 | 30 |
| FET | 2.06 | −8.94 | −15.85 | −30.36 | 0.59 | 4.49 | 17 | 34 |
| LINK | 2.01 | −9.04 | −15.94 | −30.45 | 0.21 | 4.44 | 17 | 34 |
| ETH | 1.47 | −9.36 | −15.86 | −29.51 | 0.07 | 4.62 | 16 | 32 |
| AAVE | 1.65 | −9.77 | −16.67 | −31.18 | 0.32 | 4.77 | 17 | 34 |
| BNB | 1.99 | −10.63 | −18.35 | −34.56 | 0.22 | 5.27 | 19 | 38 |
| FIL | 1.46 | −11.71 | −19.43 | −35.64 | 0.35 | 5.67 | 19 | 38 |
| UNI | 2.02 | −12.12 | −20.65 | −38.57 | 0.35 | 6.01 | 21 | 42 |
| QNT | 1.16 | −12.32 | −20.04 | −36.25 | 1.58 | 6.06 | 19 | 38 |
| PEPE | 1.55 | −13.06 | −21.60 | −39.51 | 0.34 | 6.40 | 21 | 42 |
| POLYX | −0.12 | −16.46 | −24.99 | −42.91 | 1.88 | 8.55 | 21 | 42 |
| OP | 0.87 | −17.53 | −27.69 | −49.02 | 0.52 | 8.60 | 25 | 50 |
| TAO | 2.49 | −21.18 | −34.99 | −64.00 | 0.40 | 10.40 | 34 | 68 |
| ARB | 0.73 | −21.68 | −33.87 | −59.46 | 0.46 | 10.77 | 30 | 60 |
| SOL | 0.81 | −23.06 | −36.06 | −63.37 | 0.13 | 11.28 | 32 | 64 |
| RENDER | 2.55 | −24.16 | −39.60 | −72.03 | 0.54 | 12.00 | 38 | 76 |
| SAND | −4.83 | −24.49 | −32.21 | −48.42 | 2.00 | 12.89 | 19 | 38 |
| INJ | 0.29 | −27.97 | −43.00 | −74.57 | 0.51 | 13.82 | 37 | 74 |
| STRK | 1.58 | −33.07 | −52.17 | −92.27 | 0.65 | 16.36 | 47 | 94 |

Only 3 of 24 coins stay positive at base costs (THETA, IMX, AR — the same
three that top the static table, all much reduced: static +6.49/+6.14/+8.25%).
At mid costs only THETA stays positive (+0.86%); at stress costs none do.
Negative runs ≥ 3 per coin, independently counted: SAND 18 (longest run 40
settlements), INJ 36 (longest 15), STRK 47 (longest 14), BTC 8 (longest 6),
THETA 6 (longest 4) — the entry counts above track these run counts, as the
rule requires.

### 4.2 V2 — above trailing 30-day median (pooled −52.62%)

| Coin | Gross % | Net ann. base | Net ann. mid | Net ann. stress | MTM DD % | Eq. DD % | Entries | Legs |
|---|---|---|---|---|---|---|---|---|
| THETA | 3.66 | −12.63 | −23.19 | −45.38 | 1.77 | 7.01 | 26 | 52 |
| AR | 3.53 | −12.89 | −23.46 | −45.64 | 0.83 | 8.81 | 26 | 52 |
| AXS | 3.18 | −15.94 | −27.72 | −52.46 | 0.86 | 8.10 | 29 | 58 |
| IMX | 3.77 | −27.07 | −45.35 | −83.75 | 2.92 | 15.20 | 45 | 90 |
| SAND | −0.71 | −39.26 | −59.17 | −100.98 | 1.15 | 19.41 | 49 | 98 |
| QNT | 1.24 | −39.94 | −62.28 | −109.21 | 1.89 | 19.79 | 55 | 110 |
| UNI | 1.39 | −46.59 | −72.59 | −127.20 | 0.20 | 22.98 | 64 | 128 |
| FET | 1.72 | −47.45 | −74.27 | −130.58 | 0.52 | 23.36 | 66 | 132 |
| PENDLE | 1.70 | −49.81 | −77.85 | −136.72 | 0.87 | 24.79 | 69 | 138 |
| BNB | 1.39 | −50.44 | −78.48 | −137.35 | 0.21 | 24.89 | 69 | 138 |
| PEPE | 1.32 | −50.59 | −78.63 | −137.50 | 0.28 | 24.90 | 69 | 138 |
| INJ | 0.99 | −52.79 | −81.64 | −142.22 | 0.44 | 26.09 | 71 | 142 |
| SOL | 0.81 | −53.17 | −82.02 | −142.60 | 0.15 | 26.13 | 71 | 142 |
| BTC | 1.14 | −54.03 | −83.69 | −145.98 | 0.05 | 26.60 | 73 | 146 |
| AAVE | 1.16 | −55.55 | −86.02 | −150.01 | 0.17 | 27.34 | 75 | 150 |
| LINK | 1.25 | −57.68 | −89.37 | −155.92 | 0.21 | 28.39 | 78 | 156 |
| ETH | 1.02 | −58.14 | −89.84 | −156.39 | 0.06 | 28.62 | 78 | 156 |
| FIL | 1.05 | −62.71 | −96.84 | −168.51 | 0.29 | 30.76 | 84 | 168 |
| ARB | 0.70 | −63.43 | −97.56 | −169.23 | 0.34 | 31.22 | 84 | 168 |
| OP | 0.78 | −66.35 | −102.10 | −177.19 | 0.41 | 32.60 | 88 | 176 |
| RENDER | 2.48 | −76.02 | −118.68 | −208.27 | 0.62 | 37.42 | 105 | 210 |
| STRK | 1.80 | −88.98 | −137.74 | −240.13 | 0.70 | 43.80 | 120 | 240 |
| TAO | 1.98 | −90.15 | −139.72 | −243.81 | 0.43 | 44.38 | 122 | 244 |
| POLYX | 1.42 | −91.30 | −140.87 | −244.97 | 1.83 | 44.40 | 122 | 244 |

No coin is positive at any cost level. The rule flips 26–122 times per coin
(1,738 entries total) and the equity drawdown reaches 25.89% pooled. The
30-day warmup (flat June) is a minor contributor; churn is the whole story.

### 4.3 V3 — weekly top-5 rotation (pooled portfolio −3.21%)

Per-coin-slot figures (funding while held − own leg costs, on $1, annualised
over the window). The pooled portfolio number is (24/5) × the mean of these
slots, i.e. the return on $1 of portfolio capital split 1/5 across the held
coins — see §0.4.

| Coin | Gross % | Net ann. base | Net ann. mid | Net ann. stress | MTM DD % | Eq. DD % | Entries | Legs | Weeks held |
|---|---|---|---|---|---|---|---|---|---|
| AR | 3.47 | +4.72 | +3.50 | +0.95 | 1.06 | 1.06 | 3 | 6 | 19 |
| AXS | 2.80 | +3.37 | +2.15 | −0.41 | 0.79 | 0.60 | 3 | 6 | 16 |
| THETA | 3.69 | +2.86 | +0.42 | −4.70 | 1.78 | 2.11 | 6 | 12 | 20 |
| SOL | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0 |
| STRK | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0 |
| AAVE | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0 |
| SAND | 0.71 | −0.10 | −0.91 | −2.62 | 0.65 | 0.63 | 2 | 4 | 6 |
| RENDER | 0.15 | −0.47 | −0.88 | −1.73 | 0.20 | 0.29 | 1 | 2 | 1 |
| TAO | 0.08 | −0.60 | −1.01 | −1.86 | 0.15 | 0.30 | 1 | 2 | 1 |
| ARB | 0.08 | −0.61 | −1.02 | −1.87 | 0.06 | 0.30 | 1 | 2 | 1 |
| ETH | 0.05 | −0.67 | −1.07 | −1.93 | 0.02 | 0.33 | 1 | 2 | 1 |
| BTC | 0.80 | −0.70 | −1.92 | −4.48 | 0.07 | 0.74 | 3 | 6 | 8 |
| INJ | 0.02 | −0.74 | −1.14 | −2.00 | 0.05 | 0.36 | 1 | 2 | 1 |
| UNI | 0.27 | −0.99 | −1.80 | −3.51 | 0.16 | 0.53 | 2 | 4 | 3 |
| OP | 0.27 | −1.00 | −1.81 | −3.51 | 0.36 | 0.62 | 2 | 4 | 3 |
| IMX | 0.92 | −1.22 | −2.84 | −6.26 | 2.10 | 2.83 | 4 | 8 | 7 |
| PENDLE | 1.19 | −1.45 | −3.48 | −7.75 | 0.86 | 1.24 | 5 | 10 | 9 |
| FIL | 0.03 | −1.49 | −2.30 | −4.00 | 0.27 | 0.76 | 2 | 4 | 2 |
| PEPE | 0.47 | −2.13 | −3.75 | −7.17 | 0.33 | 1.05 | 4 | 8 | 5 |
| LINK | 0.41 | −2.25 | −3.87 | −7.29 | 0.18 | 1.11 | 4 | 8 | 5 |
| BNB | 0.38 | −2.31 | −3.93 | −7.34 | 0.08 | 1.14 | 4 | 8 | 5 |
| FET | 0.24 | −2.61 | −4.24 | −7.65 | 0.30 | 1.31 | 4 | 8 | 5 |
| QNT | −0.16 | −3.42 | −5.04 | −8.45 | 1.00 | 1.99 | 4 | 8 | 4 |
| POLYX | −1.33 | −4.25 | −5.06 | −6.77 | 1.06 | 2.09 | 2 | 4 | 2 |

Only 3 of 24 slots are positive at base costs. The rotation held the right
names (THETA 20/25 weeks, AR 19, AXS 16) but the churn tax is structural:
every round trip costs 0.38% on a coin's 1/5 allocation, while that coin
earns at most 0.21% in a maximum-funding week — one round trip costs ~1.8×
a maximum-funding week. SAND was top-5 in 6 weeks (Jun–Jul, when its trailing
7-day mean was still +0.003–0.008%/settlement, before the Sep–Oct blowout) —
the trailing mean cannot see the regime change coming, it only reacts after
the bleed has started; by the 2026-08-31 rebalance SAND's trailing mean was
already −0.129%/settlement and it was never selected again.

## 5. Small-account feasibility — best variant (V3, −3.21%/yr)

- **$1 account: NOT feasible.** Same blocker as Phase 8: Gate's $3.00 spot
  minimum order per coin, and V3 holds five coins at once.
- **$10 account: NOT feasible as designed.** V3 needs five simultaneous spot
  legs of ≥ $3 each = $15 of spot alone. Using Phase 8 worker C's formula
  ($6.17 per coin at 1x isolated, $4.17 at 3x, incl. spot buy + fee, perp
  margin, exit-fee reserve, 5% buffer), V3 as designed needs **$30.83 at 1x
  / $20.83 at 3x**. $10 does not run it.
- **What it would have earned:** negative at any size. A $30.83 account
  deploying $25 (5 × $5) in V3 would have lost ~3.21%/yr on deployed
  capital ≈ **−$0.80/yr**. There is no account size at which V3 pays.
- For completeness, the best single-coin outcome anywhere in this test is
  V1 on THETA, +3.70%/yr at base costs. A $10 account deploying the $3
  minimum on that one coin would have earned **+$0.11/yr** (+$0.03/yr at
  mid costs) — but that is the ex-post best of 24 coins; the pooled V1
  return is −13.02%/yr, so a $10 account running V1 across the universe
  loses money. No variant changes Phase 8's conclusion that John cannot
  capture basis yield at $1 or $10 in any meaningful amount.

## 6. Verdict

- **Does any funding filter beat the static +0.65%/yr? No.** Best is V3 at
  −3.21%/yr; V1 −13.02%/yr; V2 −52.62%/yr. All three are negative at base
  costs and worse at every sensitivity.
- The failure is structural, not a parameter miss. Funding is capped at
  +0.03%/day while a round trip costs 0.38% = 12.7 days of maximum funding.
  Any rule that trades more than ~once a month per coin is arithmetically
  incapable of paying for its own turnover, and a rule that trades less
  often than that cannot dodge enough negative funding to matter (V1's
  best dodge, SAND, saved 7.8pp of gross and still netted −24.49%).
- The static hold stays closed, and the funding-filter follow-up is now
  closed too. The only remaining basis-related candidate from Phase 8 is
  the reverse leg (long perp + short spot when funding is negative), which
  was untested for lack of public per-coin borrow rates — it is a different
  trade, not a filter on this one.
- **One-line verdict:** No variant beats the static hold — the best
  (weekly top-5 rotation) loses −3.21%/yr; every filter saves ~1pp of
  funding and pays 8–28pp in turnover, so the funding-filter follow-up is
  closed too.

## 7. Files

- This report: `~/workspace/gate-scanner/research/phase10/worker-funding-filter.md`
- Results JSON: `~/workspace/gate-scanner/research/phase10/worker-funding-filter-results.json`
  (per-variant pooled + per-coin summaries at base/mid/stress costs)
- Script: `~/workspace/gate-scanner/research/phase10/funding_filter_analysis.py`
- Inputs (unchanged, Phase 8): `~/workspace/gate-scanner/research/phase8-funding/`
  (`funding_<COIN>.json`, `spot_<COIN>.json`, `fut_<COIN>.json`,
  `worker-basis-results.json`)
