# Phase 4 — Leveraged backtest (fixed 20x isolated)

**Date:** 2026-11-27. **Status:** complete, all five workers verified on disk.
**Question:** does 20x leverage + up to 4 trades a day change the outcome vs the
Phase 2 (1x) bake-off?
**Short answer: leverage amplifies, it does not create an edge.** Four strategies
burn all 3 lives; the two that end above $1 only do so on a second $1 life after
the first burned — and one of them (S3) runs on a feature Phase 3 proved is a
lookahead artefact.

Per-worker reports under `~/workspace/gate-scanner/research/phase4/`:
`infra-2026-11-27.md` (funding + liquidation math), `scanner-family/`,
`market-data/`, `pattern-strategies/`, `kitron/`.

## Rules as run (pinned)

- Same 10 strategies (S1–S10), same 24 coins, same window 1 Jul 2025 → 25 Nov
  2026, $1 start per strategy. Paper trade only.
- Fixed 20x isolated. SL capped at 0.8 × liquidation distance, computed exactly
  per trade from `liquidation.py` (Binance formula, verified against Binance's
  own worked example to <$0.01): long distance (1/L−MMR)/(1−MMR), short
  (1/L−MMR)/(1+MMR). At 20x/0.4% MMR that is 4.6185% long / 4.5817% short
  (cap 3.6948% / 3.6653%). Per-coin tier-1 MMR: only BTC/ETH 0.40%; BNB/SOL/LINK
  0.50%; ARB/OP/UNI 0.60%; PEPE 0.65%; 15 coins 1.00%; POLYX 1.50% (liq 3.55%,
  cap 2.84%). TPs derive from the (possibly tightened) SL as in Phase 2.
- Margin per position = 10% of equity; notional = 20 × margin. $1 notional
  minimum. Up to 4 new positions/day, signal-driven, at the 3 scan slots
  (04:15/13:15/21:00 WIB). One position per coin at a time.
- **Lives — threshold correction (important).** The brief's $0.0515 threshold was
  wrong and was corrected to **equity < $0.50** in all four strategy workers
  (S10 caught it; the correction was sent to the other three mid-run and applied).
  Reason: margin = 10% of equity, notional = 2 × equity, so a $1-notional
  position needs equity ≥ $0.50. $0.05 is the *margin* for a $1 position, not the
  equity threshold — below $0.50 no position can open at all. Counterfactuals
  run in all four workers confirm it: under $0.0515 every strategy stalls
  forever just below $0.50 with no life ever burning (S2 would strand after 20
  trades at $0.4836 with 2,821 zombie skips). The scanner-family worker's
  counterfactual is identical either way (minima never fell below $0.50).
- Funding: Gate funding 1 Jun–27 Nov 2026 only (180-day wall — Jul 2025–May
  2026 is funding-neutral by necessity, stated as a limitation). 5 coins settle
  every 4h (TAO, RENDER, IMX, STRK, POLYX), the rest every 8h. Charged on
  notional while a position is open.
- Costs: 0.15% round-trip per trade on notional. Liquidation only on a gap
  (candle opens beyond the liquidation price) — **0 liquidations occurred in
  all 10 strategies**. Accounting identity verified to 4 decimals per life in
  every worker (Phase 2's $44.67 simulator bug was the warning).

## Convention for "final capital" and "total"

Each life is a fresh $1 stake; a burned life's remainder is replaced by the
reset, not carried forward. **Final capital** = the surviving life's final
($0 if all 3 burned). **Deployed** = $1 × lives used. **Return on deployed** =
(final − deployed) / deployed. The sum of life finals is shown as an accounting
footnote only. This is the honest reading of "the balance RESETS to $1.00".

## 1x-vs-20x comparison (the headline table)

| Strategy | Phase 2 net (1x) | Phase 4 final net (20x) | Lives used / burned | Trades (20x) | Win rate (20x) | Max DD (20x) | Stops tightened |
|---|---|---|---|---|---|---|---|
| S1 control | $0.9839 | **$0.7011** | 1 / 0 | 42 | 38.1% | 35.8% | 4 / 42 |
| S2 COT trio | $0.8236 | **$0.00** | 3 / 3 | 217 | 36.9% | 82.3% | 217 / 217 |
| S3 OKX OI | $0.9957 | **$1.1031** | 1 / 0 | 58 | 43.1% | 36.0% | 23 / 58 |
| S4 channel fade | $0.9919 | **$1.2904** | 2 / 1 | 206 | 53.4% | 56.5% | 4 |
| S5 triple sweep | $0.9793 | **$2.1036** | 2 / 1 | 1,969 | 45.6% | 80.7% | 0 |
| S6 mom24 fade | $0.8938 | **$0.00** | 3 / 3 | 453 | 37.5% | 52.8% | 0 |
| S7 downside rank | $0.8107 | **$0.00** | 3 / 3 | 200 | 37.0% | 77.2% | 0 (stop IS the cap) |
| S8 W80 | $0.9885 | **$0.9646** | 1 / 0 | 42 | 50.0% | 33.4% | 42 / 42 |
| S9 TP1 1.0R | $0.9835 | **$0.7301** | 1 / 0 | 42 | 38.1% | 30.8% | 4 / 42 |
| S10 Kitron | $0.0044 | **$0.00** | 3 / 3 | 1,644 | 44.0% | 70.4% | 1,644 (stop IS the cap) |

## Per-life detail

| Strategy | Life finals (net) | Sum of finals | Deployed | Return on deployed |
|---|---|---|---|---|
| S1 | L1 $0.7011 | $0.7011 | $1.00 | −29.9% |
| S2 | $0.4836 / $0.4722 / $0.4528 (all burned; dead by 9 Nov 2025) | $1.4086 | $3.00 | −100% walk-away |
| S3 | L1 $1.1031 (only life) | $1.1031 | $1.00 | +10.3% |
| S4 | L1 $0.4997 burned (1 Jul 2025–22 Mar 2026, 119 trades) / L2 $1.2904 (22 Mar–25 Nov 2026, 87 trades, 59.8% win) | $1.7901 | $2.00 | −35.5% |
| S5 | L1 $0.4798 burned (1 Jul–9 Sep 2025, 274 trades) / L2 $2.1036 (9 Sep 2025–25 Nov 2026, 1,695 trades, 46.4% win) | $2.5834 | $2.00 | +5.2% |
| S6 | $0.4801 / $0.4980 / $0.4930 (all burned; dead by 1 Feb 2026) | $1.4711 | $3.00 | −100% walk-away |
| S7 | $0.4586 / $0.4011 / $0.4320 (all burned; dead by 20 Nov 2025) | $1.2917 | $3.00 | −100% walk-away |
| S8 | L1 $0.9646 | $0.9646 | $1.00 | −3.5% |
| S9 | L1 $0.7301 | $0.7301 | $1.00 | −27.0% |
| S10 | $0.4881 / $0.4932 / $0.4999 (all burned; dead by 15 Aug 2026) | $1.4812 | $3.00 | −100% walk-away |

## What the numbers mean

- **Leverage amplifies the negative expectancy.** Each trade is 2× equity of
  notional, so a −2.84% SL costs −5.68% of equity and the 0.15% fee costs 0.30%
  of equity per trade. S1: $0.9839 → $0.7011. S9: $0.9835 → $0.7301.
- **S8 holds up best only because the cap pins every W80 stop to ~3.2%**
  (42/42 tightened — at 20x S8 is not a wider-stops strategy at all) and
  because the 9 trades Phase 2's cap-1 ladder skipped net +$0.1428 for S8.
  Its gross edge ($1.0894, the only gross above $1 in the scanner family)
  still dies on fees. Net $0.9646, −3.5%.
- **S5 is the only strategy with a positive return on deployed capital
  (+5.2%), and it is not a win:** life 2 peaked at $3.54 (27 Nov 2025) and
  troughed at $0.68 (2 Aug 2026) — an 80.7% max drawdown — on a thin gross
  edge (+0.2012%/trade vs 0.15% fee). Life 1 burned first. Fees $9.4688.
- **S4's $1.2904 is −35.5% on deployed capital** (two $1 lives in, $1.2904
  out). Life 2 won 59.8% of 87 trades, but life 1 burned.
- **S3's $1.1031 is the only above-$1 final on a single life — and it runs on
  a broken feature.** Phase 3 proved the 0.627 AUC was a 16-hour lookahead
  artefact (leakage-free 0.527 OKX / 0.472 on 1,144 days of Gate OI). It is
  also not a clean leverage multiple: 58 trades vs Phase 2's 32 (the 4/day cap
  skipped 3 vs the 1-concurrent ladder's 29) and different fills (06:00 UTC
  slot vs 23:00 bar). The leverage comparison is valid; the strategy is closed.
- **S2, S6, S7, S10 burn all 3 lives within months.** S2 dead by 9 Nov 2025
  (life 3 peaked $2.5618 on 14 Oct before collapsing to $0.4528); S7 dead by
  20 Nov 2025 (life 3 peaked $1.8938 on 4 Nov); S6 dead by 1 Feb 2026; S10
  dead by 15 Aug 2026. Leverage converts slow 1x bleeds into fast ruin events.
- **S10's gross edge is real and bigger under top-4/day selection** (+0.0926%
  notional/trade vs +0.0405% in Phase 2; gross $14.51 with no fees) — but fees
  total $4.18 vs $2.66 gross edge on traded positions, and at 20x the fee is
  0.30% of equity per trade against +0.1852% gross. Mean net −0.1148%/trade,
  verified against the simulation. The causal variant (no within-day ranking
  lookahead) also burns all 3 lives (gross $9.98 vs $14.51) — the verdict is
  robust to the selection method.
- **Funding is immaterial in this run:** S1/S8/S9 received +$0.0009–$0.0020
  (all shorts in the funded window); S3 paid $0.0044; S4 +$0.0005, S5 +$0.0067;
  S2/S6/S7 $0 (lives burned before the Jun 2026 funding window opens); S10 $0
  (no 15m hold spans a settlement timestamp).
- **The 4/day cap:** never bound for S1/S8/S9 (max 3 per WIB day, 0 skipped);
  S2 took 217 of 2,872 signals (421 skipped on the cap, 2,234 never evaluated
  after the lives burned); S5 took 1,969 of 9,801 (7,505 skipped); S6 453 of
  1,921; S7 200 of 1,004; S10 1,644 of 2,052 selected (33,832 candidates
  generated). S3 took 58 of 61.
- **Bugs caught and fixed before delivery (bad runs deleted, not shipped):**
  pattern worker — funding loader used `.astype("int64")`, which in this pandas
  version returns microseconds, silently shifting every funding stamp 1000×
  and zeroing all funding joins (caught by the funded-trades check, whole run
  redone); market-data worker — stop-units bug (`sl_cap()` fraction treated as
  percent, 0.03% stops), entry-bar lookahead (06:00 bar for a 06:15 slot, fixed
  to the last fully-closed 05:00 bar), funding-timestamp bug (pandas 3.1.1
  datetime64[us], fixed by casting to datetime64[ms] first).

## Verdict

**20x leverage does not change the outcome — it accelerates it.** No strategy
ends above $1 net on a single life except S3 (+10.3%, on a proven-broken
feature with a different trade set), and the only other above-$1 finals (S4,
S5) each cost a second burned $1 life to get there. Four of ten strategies
burn all three lives. The Phase 2 verdict stands, faster: the gross edge, where
it exists at all, is smaller than the fee — and at 20x the fee is 0.30% of
equity per trade.

No scanner changes follow from Phase 4.
