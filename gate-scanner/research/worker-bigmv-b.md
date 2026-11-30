# Worker B — Tests 5 & 6: monthly bias → direction, RSI extremes → direction

**Question (John):** after certain criteria, does a coin have a big move in the next 24h AND a certain direction?
**Scope:** tests 5 and 6 only — the scanner-core structure tests. Direction is the thing to fix:
the scanner's ML + monthly-bias direction has never been proven. **No scanner change implemented.
Proposals only.**

**Scripts:** `worker_bigmv_b.py` (loader + both tests, pure stdlib), `worker_bigmv_b_pool.py`
(pooling + tables). Per-coin JSON: `worker_bigmv_b_{btc,eth,bnb}.json`.

## Data & method (shared)

- Binance 1h klines, 16 Sep 2024 – 25 Nov 2026, 19,224 hourly candles per coin, 0 gaps,
  801 complete UTC days per coin, no partial days dropped. Hours are **UTC**; a "day" is a
  UTC calendar day (00:00–23:00 UTC), OHLC resampled from 1h.
- Signal at the **close of day i**; outcome = next calendar day's return
  `close[i+1]/close[i] − 1`. Up = return > 0. Big move = |return| ≥ 3%.
- Base rates (2,400 pooled outcome days): **51.2% up days** (BTC 50.1%, ETH 50.9%, BNB 52.8%);
  big-move days 19.8% pooled (BTC 14.6%, ETH 28.0%, BNB 16.6%).
- Split-sample: per coin, split at 70% of outcome days (day 560 of 800); "first70" vs "last30".
  Pooled splits are the union of the per-coin splits. **n ≥ 100 required for any claimed rate;
  smaller cells are "inconclusive", never a finding.**
- "big-hit" = % of big-move days in that cell where the move went in the predicted direction.
  Note big-hit is conditioned on a big move happening, so its n is small even when the cell n is large.

## Test 5 — Monthly bias → next-day direction

**Fractal (copied exactly from `monthly_levels` in `gate_scan.py`):** calendar-month OHLC from
daily; month M is R if `high[M] > high[M−1]` and `> high[M+1]`; S if `low[M] < low[M−1]` and
`< low[M+1]`. Levels found: BTC 11 (7 R / 4 S), ETH 8 (4/4), BNB 11 (6/5) over 27 months.

**Point-in-time rules (fixed in advance):**
- A level is usable for signal day i only if its confirming month (M+1) has **fully closed
  before day i starts** — i.e. day i is in month M+2 or later. (Conservative by one day vs
  using it at the close of the last day of M+1.)
- Operative level = **nearest** known level to close[i]. If nearest is > 5% away → class (e)
  no anchor, no prediction.
- "Held" vs "broken": scan daily closes from the 1st day of month M+1 through day i.
  Broken = any daily close beyond the level (below S, above R). The first such close is the
  **break day**. (Closes inside month M cannot break the level — it IS that month's extreme.)
- (a) nearest S held → UP. (b) nearest R held → DOWN. (c) nearest S broken → DOWN (follow-through).
  (d) nearest R broken → UP (follow-through). (e) no level within 5% → no prediction.
- **Difference from the live scanner, stated plainly:** the scanner uses the nearest level
  *touched* (within 0.35%) in the last 1000h; this test uses the nearest level within 5%
  regardless of touch. The class logic (S held / R broken = LONG; S broken / R held = SHORT)
  is the same bias rule. No expiry on levels here; only the 5% cutoff.
- Partial-month caveats (checked, immaterial): Sep 2024 is partial (data starts 16 Sep) and
  Nov 2026 is partial (ends 25 Nov). No fractal month depends on Sep 2024 as a deciding
  neighbour, and the only Oct-2026 level (BNB R 809.99, confirming month Nov 2026) is never
  usable — no signal day falls after its confirm date — so neither affects any number.

### Test 5 results — next-day direction hit rate vs base up-rate

| class | BTC n / hit (70% / 30%) | ETH n / hit (70% / 30%) | BNB n / hit (70% / 30%) | POOLED n / hit (70% / 30%) |
|---|---|---|---|---|
| (a) S held → UP | 12 / 33.3% (25.0% / 37.5%) — inconcl. | 3 / 0.0% — inconcl. | 17 / 76.5% — inconcl. | **32 / 53.1%** (20.0% / 59.3%) — **inconclusive (n<100)** |
| (b) R held → DOWN | 10 / 20.0% — inconcl. | 1 / 0.0% — inconcl. | 15 / 33.3% — inconcl. | **26 / 26.9%** (24.0% / 100%) — **inconclusive (n<100)** |
| (c) S broken → DOWN | 146 / 49.3% (80.0% n=10 / 47.1% n=136) | 56 / 48.2% — inconcl. | 70 / 51.4% — inconcl. | **272 / 49.6%** (78.6% n=14 / 48.1% n=258) |
| (d) R broken → UP | 168 / 51.2% (52.1% / 46.4%) | 80 / 48.8% — inconcl. | 107 / 57.9% (65.5% / 55.1%) | **355 / 52.7%** (53.2% / 51.9%) |
| break day (fresh) → break dir | 7 / 57.1% — inconcl. | 2 / 0.0% — inconcl. | 4 / 75.0% — inconcl. | **13 / 53.8%** — **inconclusive (n<100)** |
| ALL predicted (a+b+c+d) | 336 / 48.8% (51.2% / 46.5%) | 140 / 47.1% (44.1% / 48.1%) | 209 / 55.5% (55.3% / 55.6%) | **685 / 50.5%** (51.0% / 50.2%) vs base 51.2% |
| (e) no anchor (n only) | 464 | 660 | 591 | **1,715 of 2,400 (71.5%)** |

Base up-rates: BTC 50.1%, ETH 50.9%, BNB 52.8%, pooled 51.2%.

**Big-move supplement (test 5):** on predicted days, a big move (≥3%) happened on 13.7% of
pooled days (BTC 10.7%, ETH 23.6%, BNB 12.0%) vs 19.8% base — the bias signal does **not**
concentrate big moves. Of those big-move days, 51.1% went in the predicted direction
(BTC 52.8%, ETH 42.4%, BNB 60.0%) — a coin flip on direction conditional on a big move.

### Test 5 verdict: NO EDGE. The monthly bias does not predict next-day direction.

- Pooled over all predicted days: **50.5% (n=685) vs 51.2% base** — dead on the base rate,
  and the split-sample agrees (51.0% / 50.2%). No coin beats its base rate by more than
  ~3 points, and BNB's 55.5% (n=209) is within noise of its 52.8% base.
- The two "follow-through" classes that carry almost all the sample — (c) 49.6% (n=272) and
  (d) 52.7% (n=355) — are both coin flips, with splits that agree (except (c)'s first-70%,
  n=14 at 78.6%, which collapses to 48.1% on n=258 in validation — a discovery-only artefact).
- The "holding" classes (a)/(b) — the ones the scanner actually leans on for bias — are
  **nearly untestable: n=32 and n=26 pooled**. Monthly levels are sparse (8–11 per coin over
  26 months) and price rarely sits near a *held* level: 71.5% of all days are class (e) no
  anchor, and of the rest most days sit near a level that was broken long ago. This is a
  structural property, not a bug: "broken" is a sticky state, so (c)/(d) days are
  overwhelmingly *stale* breaks, months after the break happened.
- The fresh-break question is unanswerable on this data: only **13 pooled break days** in
  26 months (BTC 7, ETH 2, BNB 4). A monthly level breaks on a daily close roughly once
  every two months per coin. Any claim about break-day follow-through would need years more
  data (or intraday break timing, which is a different test).
- Warning sign, not a finding (n=26, inconclusive): class (b) held resistance → DOWN hit only
  26.9% pooled — i.e. on held-resistance days price went UP 73% of the time. If that held at
  n≥100 it would mean the bias rule points the *wrong* way at resistance; as it stands it is
  only a reason to re-test (b) on a longer window, not evidence.

## Test 6 — RSI(14) extremes → next-day direction

**RSI (copied exactly from `rsi()` in `gate_scan.py`):** simple average of gains / average of
losses over the last 14 daily changes; avg loss 0 → 100. Computed on daily closes at the
close of day i. RSI<30 → predict UP (oversold bounce); RSI>70 → predict DOWN. Also <25 / >75.

### Test 6 results — next-day direction hit rate vs base up-rate

| signal | BTC n / hit (70% / 30%) | ETH n / hit (70% / 30%) | BNB n / hit (70% / 30%) | POOLED n / hit (70% / 30%) |
|---|---|---|---|---|
| RSI<25 → UP | 47 / 44.7% — inconcl. | 50 / 50.0% — inconcl. | 39 / 59.0% — inconcl. | **136 / 50.7%** (52.9% / 48.5%) |
| RSI<30 → UP | 83 / 48.2% — inconcl. | 113 / 52.2% (54.4% / 50.0%) | 74 / 45.9% — inconcl. | **270 / 49.3%** (48.7% / 50.0%) |
| RSI>70 → DOWN | 123 / 52.8% (50.0% / 60.6%) | 113 / 46.0% (45.2% / 48.3%) | 99 / 48.5% — inconcl. | **335 / 49.3%** (48.2% / 52.2%) |
| RSI>75 → DOWN | 81 / 53.1% — inconcl. | 72 / 45.8% — inconcl. | 57 / 50.9% — inconcl. | **210 / 50.0%** (51.0% / 47.4%) |
| RSI 30–70 (no prediction; up-rate shown) | 580 / 50.5% | 560 / 49.6% | 613 / 53.3% | **1,753 / 51.2%** |

Base up-rates: BTC 50.1%, ETH 50.9%, BNB 52.8%, pooled 51.2%.

**Big-move supplement (test 6):** RSI<30 days are more volatile — 25.6% of them are big-move
days pooled (vs 19.8% base; BTC 27.7%, ETH 27.4%, BNB 20.3%) — but direction on those big
days is still a coin flip: 47.8% in the predicted direction (n_big=69). RSI>70: 19.1% big
days, 40.6% in predicted direction (n_big=64) — if anything slightly *against* the signal.
RSI<25: 30.1% big days, 48.8% correct direction (n_big=41).

### Test 6 verdict: NO EDGE. John's challenge is upheld — RSI(14) extremes do not predict next-day direction.

- Pooled RSI<30 → UP: **49.3% (n=270)** vs 51.2% base; RSI>70 → DOWN: **49.3% (n=335)**.
  Both splits agree (48.7%/50.0% and 48.2%/52.2%). The tighter thresholds are no better:
  RSI<25 50.7% (n=136), RSI>75 50.0% (n=210).
- Per-coin signs disagree (BTC RSI>70 52.8% vs ETH 46.0%; BNB RSI<25 59.0% on n=39 vs
  BTC 44.7% on n=47) — no consistent direction anywhere, which is what a null looks like.
- The one real pattern: oversold days are *more volatile* (25–30% big-move rate vs ~20% base),
  so RSI extremes mark volatility, not direction. An RSI signal used as a direction input
  adds noise, not edge. (Whether RSI extremes predict *magnitude* is a different test and
  was not the question here.)

## Headline (both tests)

| test | pooled headline | verdict |
|---|---|---|
| 5 monthly bias → direction | 50.5% hit (n=685) vs 51.2% base; splits 51.0% / 50.2%; break days n=13 inconclusive; 71.5% of days no anchor | **No edge. Bias rule unproven as a directional predictor.** |
| 6 RSI extremes → direction | RSI<30: 49.3% (n=270); RSI>70: 49.3% (n=335); <25: 50.7% (n=136); >75: 50.0% (n=210); splits agree | **No edge. RSI is lagged noise for direction; it marks volatility, not direction.** |

## Proposals only (no scanner change made)

1. **Do not use monthly bias as a direction input.** It is unproven and, on this test, exactly
   at the base rate — and it fires on only 28.5% of days (71.5% no-anchor), so it mostly
   contributes "NEUTRAL" anyway. If bias is kept at all, keep it as the weak tie-breaker it
   already is (bias gate only blocks counter-trend trades), never as a directional vote, and
   do not let it raise confidence.
2. **Do not add RSI as a direction input.** Both thresholds are coin flips on n≥200 pooled
   with agreeing splits. Its only signal is volatility (oversold days move big more often,
   direction random) — if RSI is ever used, it should feed a volatility/stop-sizing input,
   not direction.
3. **If the bias rule is to be salvaged, re-test with a different design, not more of this one:**
   (a) test the *live* rule as literally coded (nearest *touched* anchor in 1000h) rather than
   nearest-within-5% — this test's operationalisation is close but not identical; (b) test
   break follow-through on **4h closes / intraday timing** instead of daily closes, since
   daily closes give only 13 fresh breaks in 26 months; (c) test (b) held-resistance on a
   longer window — its 26.9% (n=26) is the only cell pointing the wrong way and deserves a
   properly-powered check before anyone trusts "resistance holding = SHORT".
4. **Direction remains the scanner's unproven core.** Neither of its two structure inputs
   (monthly bias, RSI-style mean reversion) predicts next-day direction on 2,400 pooled days.
   Any direction claim needs a *different* input with a powered, split-validated test — not a
   re-tune of these two definitions.
