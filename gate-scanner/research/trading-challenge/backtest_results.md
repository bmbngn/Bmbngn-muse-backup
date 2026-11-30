# Trading Challenge — Backtest Results (Static Top-1 Basis Hold)

**Engine:** `backtest.py` in this directory (implements `design.md` exactly as
frozen; every rule cites its design section in a code comment).
**Data:** Gate funding + spot/futures daily candles from
`../phase8-funding/` (same files as Phase 8 worker B; controls worker
reproduced Phase 8's +0.65%/yr from them).
**Run date:** 2026-11-28. No rule was changed after seeing results.

## Headline

| Item | Result |
|---|---|
| Selected coin | **IMX** |
| Entry | Mon 8 Jun 2026 00:00 UTC — buy $4.80 IMX spot + short $4.80 IMX perp, 1x isolated |
| Exit | Fri 27 Nov 2026 00:00 UTC (scheduled; §5) |
| **Final capital** | **$10.1669** (from $10.00; **+1.67%** over the full window) |
| Pre-registered band (§6/§10) | $10.02–$10.12 |
| **Inside the band?** | **NO — above it by $0.047.** Below the "best plausible ~$10.30" cap. |
| Kill-switch (§7) | **Did NOT fire** (min equity $9.9905; trigger is <$9.00) |
| Trades | 1 entry + 1 exit (2 fills per leg, 0 re-entries, 0 rotations) |
| Max drawdown | **$0.0782 (0.78%)**, peak 30 Aug 2026 → trough 31 Aug 2026 |
| Return on deployed notional (172 live days) | +3.48% (funding +3.84%, MTM +0.01%, fees −0.38%) |

**Why above the band — re-checked, not adjusted.** The design's band assumed
the selected coin would collect roughly the V3 top-5 portfolio gross of
5.91%/yr (≈ +$0.134 gross). IMX collected **8.15%/yr annualised** — it was
pinned at the 4h funding cap (+0.00005/settlement) for the entire selection
week *and* for 925 of the 1,032 settlements in the hold (90%), with only 70
negative prints. Design failure mode #1 (selection does not persist) did NOT
occur: IMX's funding persisted above the top-5 average the band was built
on. The result is consistent with the design's own "best plausible" case
(AR/THETA-class +6–8%/yr → ~$10.30); IMX simply delivered 8.15%/yr. All
reconciliation checks below pass, and every sensitivity (fees, F0
convention, raw-timestamp boundary) still lands above the band — the
above-band result is driven by IMX's realised funding, not by an
implementation choice. Per the brief, the design was NOT adjusted to fit.

## 1. Selection — trailing 7-day funding SUM, 1–8 Jun 2026 (§4)

Window [1 Jun 00:00, 8 Jun 00:00), slot-based (see §7 below). Sum, not mean
(design §4 rule 1). Tie-break alphabetical (no tie occurred).

| Rank | Coin | Trailing-7d sum | Settlements | Interval |
|---|---|---|---|---|
| **1** | **IMX** | **+0.002100** | 42 | 4h |
| 2 | THETA | +0.001809 | 21 | 8h |
| 3 | POLYX | +0.001740 | 42 | 4h |
| 4 | QNT | +0.001703 | 21 | 8h |
| 5 | SAND | +0.000994 | 21 | 8h |
| 6 | BTC | +0.000794 | 21 | 8h |
| 7 | BNB | +0.000776 | 21 | 8h |
| 8 | PENDLE | +0.000627 | 21 | 8h |
| 9 | LINK | +0.000519 | 21 | 8h |
| 10 | UNI | +0.000418 | 21 | 8h |
| 11 | ETH | +0.000335 | 21 | 8h |
| 12 | TAO | +0.000247 | 42 | 4h |
| 13 | FET | +0.000111 | 21 | 8h |
| 14 | ARB | +0.000090 | 21 | 8h |
| 15 | PEPE | −0.000322 | 21 | 8h |
| 16 | OP | −0.000472 | 21 | 8h |
| 17 | AR | −0.000480 | 21 | 8h |
| 18 | INJ | −0.000568 | 21 | 8h |
| 19 | RENDER | −0.000779 | 42 | 4h |
| 20 | AAVE | −0.000925 | 21 | 8h |
| 21 | SOL | −0.001489 | 21 | 8h |
| 22 | STRK | −0.002088 | 42 | 4h |
| 23 | FIL | −0.002089 | 21 | 8h |
| 24 | AXS | −0.003382 | 21 | 8h |

**Selection is auditable and robust:** IMX wins by +0.000291 over THETA
(+16%). IMX printed the 4h cap (+0.00005) at *all 42* settlements in the
observation week — the maximum possible 7-day sum for a 4h coin at the
+0.03%/day cap (42 × 0.00005 = 0.002100 exactly). No lookahead: only
settlements with slots strictly before 8 Jun 00:00 UTC enter the sum.

## 2. Entry and exit (§4, §5)

| | Spot leg | Perp leg |
|---|---|---|
| Entry 8 Jun 2026 00:00 UTC | Buy $4.80 IMX @ $0.13525 | Short $4.80 notional @ $0.1348, 1x isolated |
| Exit 27 Nov 2026 00:00 UTC | Sell @ $0.09323 | Buy back @ $0.0929 |
| Price change over hold | −31.07% | −31.08% |

Reference prices are the closes of the daily candles keyed 7 Jun 2026
(entry) and 26 Nov 2026 (exit): a Gate daily candle keyed date *d* closes at
~*d*+1 00:00 UTC, so the close keyed *d*−1 is the price at *d* 00:00 UTC
(see §7). The two legs moved almost identically — the hedge did what it is
supposed to do while IMX fell 31%.

## 3. P&L decomposition

| Component | $ | % of $4.80 notional |
|---|---|---|
| Funding accrued (1,032 settlements, §4) | **+$0.1844** | +3.842% |
| Spot leg MTM | −$1.4913 | −31.07% |
| Perp leg MTM (short) | +$1.4920 | +31.08% |
| **Net MTM (both legs)** | **+$0.0007** | +0.015% |
| Fees — entry half (0.19%) | −$0.0091 | |
| Fees — exit half (0.19%) | −$0.0091 | |
| **Total fees (0.38% round trip, §6)** | **−$0.0182** | −0.38% |
| **Net P&L** | **+$0.1669** | |
| **Terminal capital** | **$10.1669** | |

Funding by month (USD; full per-settlement detail in `funding_detail.csv`,
1,032 rows):

| Month | Funding $ | Settlements | Mean rate/settlement |
|---|---|---|---|
| Jun 2026 (8–30) | +$0.0298 | 137 | +0.000045 |
| Jul 2026 | +$0.0246 | 186 | +0.000028 |
| Aug 2026 | +$0.0324 | 186 | +0.000036 |
| Sep 2026 | +$0.0437 | 180 | +0.000051 |
| Oct 2026 | +$0.0350 | 186 | +0.000039 |
| Nov 2026 (1–27) | +$0.0190 | 157 | +0.000025 |
| **Total** | **+$0.1844** | **1,032** | **+0.000039** |

IMX funding during the hold: mean +0.000039/settlement, 925 prints at the
+0.00005 cap, 70 negative prints, min −0.000489, max +0.000164. No month was
negative — including Oct 2026, the pooled-negative month in Phase 8
(design failure mode #3 did not bite this coin).

## 4. Kill-switch and drawdown (§7)

- **Kill-switch: never triggered.** Minimum daily equity $9.9905 (16 Jun
  2026); the $9.00 trigger was never within $0.99 of being hit.
- **Max drawdown $0.0782 (0.78%)**, 30 Aug → 31 Aug 2026: equity $10.0870 →
  $10.0088. This was a one-day **basis** move, not funding bleed: the hedged
  MTM fraction went +0.245% → −1.411% in one day (spot/fut basis −1.23% on
  the 30 Aug-keyed candle vs +0.59% the day before — verified real closes,
  no missing candles) and recovered to −0.174% the next day. Peak-to-trough
  basis swing 1.66pp — well under the 3% level that would falsify the
  "hedge is safe" premise (design §10 failure mode #5).
- Equity at entry mark (after entry fee): $9.9909. Equity never closed a day
  below $9.99.

## 5. Splits required by the design

### (a) Live-period split — Jun–Aug 2026 vs Sep–Nov 2026 (§10, cleaner read)

Boundary: 1 Sep 2026 00:00 UTC (equity at the boundary: $10.0695).

| Segment | Funding $ | MTM $ | Fees $ | Net P&L $ |
|---|---|---|---|---|
| Jun–Aug 2026 (8 Jun → 1 Sep) | +$0.0870 | −$0.0083 | −$0.0091 (entry) | **+$0.0695** |
| Sep–Nov 2026 (1 Sep → 27 Nov) | +$0.0974 | +$0.0090 | −$0.0091 (exit) | **+$0.0974** |
| **Total** | **+$0.1844** | **+$0.0007** | **−$0.0182** | **+$0.1669** |

The second half earned more than the first (+$0.097 vs +$0.070) — the design
does not only "work" in the half its selection was tuned on. September was
the strongest funding month (+$0.0437) and it sits in the second half.

### (b) Brief's second-half window (Jul 2025 → Nov 2026)

The strategy is in cash from Jul 2025 through 7 Jun 2026 (no funding data
exists before 1 Jun 2026; design §3), then runs the identical live trade.
Second-half numbers are therefore identical to the full-window live
numbers: **terminal $10.1669, live P&L +$0.1669, funding +$0.1844, fees
−$0.0182, max DD $0.0782, kill-switch not fired.** There is no separate
second-half effect to report — the trade lives entirely inside the window.

## 6. Reconciliation

1. **Accounting identity (to the cent):**
   $10.00 + $0.1844 (funding) − $0.0182 (fees) + $0.0007 (net MTM)
   = **$10.1669** = terminal. Exact to < $0.000001 (verified at full
   precision: 10.16688974 vs 10.16688974).
2. **Funding engine cross-checked against Phase 8:** recomputing IMX's
   gross funding over Phase 8's full window with worker B's method
   (F0 = futures close keyed 31 May 2026, all 1,080 settlements) gives
   **+3.4063%**, matching `worker-basis-results.json` IMX gross
   (+3.4063%) to 8.4e-15 pp. The accrual engine is the same one that
   reproduced the pooled +0.65%/yr.
3. **Selection recomputed by an independent second method:** per-day
   Decimal sums, different grouping code path — identical sums and counts
   for all 24 coins (agreement to <1e-12), same winner (IMX).
4. **Boundary sensitivity (raw timestamps vs slot-normalised):** using raw
   settlement timestamps instead of nominal slots credits one extra
   settlement (the 8 Jun 00:00 print stamped 00:00:02, +$0.0002) and gives
   terminal $10.1671 vs $10.1669. Immaterial; see §7.
5. **Fee sensitivities (design appendix):** 0.58% round trip →
   $10.1573; 1.00% round trip → $10.1371. Both still above the band.
6. **F0-convention sensitivity (worker B literal keying, F0/S0 = closes
   keyed 8 Jun instead of 7 Jun):** terminal $10.1583. Still above the
   band; the price-reference convention moves the result by $0.009 at most.
7. **No missing data:** all daily spot/futures candles 7 Jun–26 Nov 2026
   present for IMX; every credited settlement has a futures-close day key
   (no fallback used); 1,032 credited settlements = 5 (8 Jun after 00:00)
   + 171 days × 6 + 1 (27 Nov 00:00), no duplicate timestamps.

## 7. Implementation notes — ambiguities found, and the literal reading used

These are the only three points where the design left room; each was
resolved by the literal/economically-correct reading and is reported here,
not silently reinterpreted:

1. **Daily-candle timestamp convention.** Gate daily candles are keyed by
   their *open* (00:00 UTC); the close of the candle keyed *d* is the price
   at ~*d*+1 00:00 UTC. So the price at entry (8 Jun 00:00) is the close
   keyed 7 Jun, and at exit (27 Nov 00:00) the close keyed 26 Nov.
   Worker B's code keyed its reference by the entry *date* (31 May close =
   price at 1 Jun 00:00 — one day late); that off-by-one cannot be copied
   here because a 27 Nov-keyed close is the price at 28 Nov, *after* the
   exit. The funding-weighting formula itself (r × F(day)/F0) is worker
   B's exactly; only F0/S0 sit at the true entry instant. Sensitivity in
   §6.6: $0.009.
2. **Funding-settlement timestamp jitter (0–3 s).** Gate prints each
   settlement 0–3 s after its slot (IMX's 8 Jun 00:00 print is stamped
   00:00:02). A settlement pays for the interval *ending* at its slot, so
   boundary rules use the nominal slot: the 8 Jun 00:00 print covers
   pre-entry time and is NOT credited; the 27 Nov 00:00 print covers held
   time and IS credited. Raw-timestamp handling would credit the 8 Jun
   print (+$0.0002). Selection is unaffected either way (IMX top under
   both readings).
3. **Fee split.** The design states only the round-trip total ($0.018 on
   $4.80, §6). It is charged half at entry ($0.00912) and half at exit
   ($0.00912) — entry leg (spot buy + perp open) vs exit leg (spot sell +
   perp buy-back). Charging the full fee at entry instead would lower
   daily equity by at most $0.00912 and cannot affect any outcome (min
   equity $9.9905 vs $9.00 trigger).

## 8. Design failure modes (§10) — checked

1. Selection does not persist — **did NOT occur.** IMX collected 8.15%/yr
   annualised vs 5.91%/yr assumed; the top-1 pick beat the top-5 average.
2. Selected coin is a SAND/QNT/POLYX — **no.** IMX is the opposite: the
   strongest collector in the universe that week.
3. Hostile funding regime (Oct-2026-type month) — **no.** Oct 2026 funding
   for IMX was +$0.0350; no month was negative.
4. Funding data unavailable / wall moves — **no.** Full history 1 Jun →
   27 Nov 2026 for all 24 coins; the trade happened on schedule.
5. Basis blowout — **no.** Worst one-day basis swing 1.66pp (31 Aug);
   pooled-premise threshold is 3%.
6. Backtest flatters the design — **acknowledged, as the design states:**
   the design was built from findings derived from the full window
   including Jun–Nov 2026, so this is an upper bound / consistency check.
   The cleaner read (§5a) shows the second half earned *more* than the
   first, which is the opposite of what pure in-sample tuning would
   produce — but with a single 172-day trade on one coin, that is a
   consistency observation, not proof.

## Files

- `backtest.py` — the engine (rules as literal code, design section cited
  per rule).
- `backtest_summary.json` — machine-readable headline numbers.
- `equity_curve.csv` — daily 00:00 UTC equity, 1 Sep 2024 → 27 Nov 2026
  (819 rows: 818 daily marks + the post-exit row; cash flat at $10.00
  until 8 Jun 2026, then the live hedge; 27 Nov appears twice — the
  pre-close mark $10.1760 and the post-exit row $10.1669).
- `funding_detail.csv` — all 1,032 credited IMX settlements with rate,
  day futures close, price weight, and USD contribution.
