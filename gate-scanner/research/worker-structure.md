# Structure tests — worker report (tests 1 & 2 of batch 7a6d75e7)

**Data:** Binance BTCUSDT spot 15m, 16 Sep 2024 – 25 Nov 2026, 76,896 candles
(4,806 UTC-aligned 4h candles built from the 15m data). Times WIB (UTC+7) where
relevant. Scripts: `test_structure.py` (main), `test_structure_controls.py`
(flipped-direction control, fixed-barrier bases, entry position),
`test_structure_base2.py` (conditional-on-decided race base). Data kept durably at
`data/btc_klines15/` (51 zips).

**Data incident:** `/tmp` was wiped mid-task (all of `/tmp/btc_klines15/`,
`/tmp/btc_klines/`, `/tmp/btc_ifvg.py`, `/tmp/btc_tf.py` gone). All 51 15m zips
were re-downloaded from `data.binance.vision` (monthly Sep 2024–Oct 2026 + daily
1–25 Nov 2026) into durable workspace storage and the main script was re-run:
**every headline number reproduced exactly.**

**Method note — one deliberate deviation from `gate_scan.py`:** the scanner's
`order_blocks()` returns only OBs never mitigated through the *end* of the data
(a "live" list). Using that list for a historical hold-rate test is
survivorship-biased (OBs that broke are deleted from the sample). Here OBs are
tested point-in-time: formed at the displacement 4h close, eligible while no
later close has gone through the far edge, first retest only. Every other part
of the v9 definition is exact (see Test 1).

**How to read the rates:** "hold rate" = holds / (holds + breaks) — i.e.
conditional on a decision inside the 3h window. "Neither" cases (price neither
bounces 0.5% nor closes through the far edge in 3h) are excluded from that
denominator but always reported, plus the unconditional shares. The base rate
that matters is the **distance-matched conditional base**: among random 3h
windows where *either* the +0.5% target *or* the adverse close-through barrier
is hit first, what fraction hit the target? The plain "reach 0.5%" base
(37.6%/38.9%) is the wrong comparator for a hold rate that excludes neithers
and has a much closer/farther stop — it flatters OBs and slanders FVGs (see
"Why the naive base misleads" in each test).

---

## TEST 1 — 4h order-block hold rate

### Definitions used (v9, from `gate_scan.py` `order_blocks`, lines 246–340)

- 4h candles: UTC-aligned blocks (00/04/08/12/16/20 UTC) built from the 15m data.
- Bearish OB: the last **up**-candle before a displacement **down**-candle that
  closes below the prior candle's low; zone = that up-candle's high–low.
  Bullish OB: mirror image. Displacement = body ≥ 1.2× the median body of the
  previous 20 4h candles.
- Mitigation (v9): a later 4h candle **closes** through the zone (bear: close >
  zone high; bull: close < zone low). Wicks inside do not kill it. (In this
  test the equivalent 15m-close check is used: a 4h close through is the 15m
  close of that block, so the two coincide.)
- Event: the **first** 15m close inside the zone after the displacement 4h
  closes, entered from the expected side (bullish OB: from above; bearish: from
  below). OBs that never get a close inside, or whose price closes through the
  far edge first, are counted separately, not in the hold rate.
- Outcome over the next 12 15m candles (3h), checked candle by candle,
  break-first on ties: **hold** = price moves ≥0.5% away in the OB's direction
  (high ≥ entry×1.005 for bull, low ≤ entry×0.995 for bear) before any 15m close
  through the far edge; **break** = 15m close through the far edge first
  (bull: close < zone low; bear: close > zone high); **neither** = neither
  happens in 3h.
- Age split: time from displacement 4h close to first entry, <24h vs ≥24h.
- Split-sample: first 70% vs last 30% of the window by event time
  (cutoff 30 Mar 2026 16:45 UTC).

### Results

| | n (decided) | Hold rate | Neither | Unconditional hold / break / neither |
|---|---|---|---|---|
| **All OBs** | **360** | **69.4%** (250 hold / 110 break) | 198 (35.5% of retests) | 44.8% / 19.7% / 35.5% |
| Bullish | 184 | 67.9% (125/59) | 110 | — |
| Bearish | 176 | 71.0% (125/51) | 88 | — |
| Age <24h | 254 | 70.9% | 160 | — |
| Age ≥24h | 106 | 66.0% | 38 | — |

- Candidates formed: 590 (bull 307, bear 283). First retest: 558 (94.6%).
  Never retested: 11. Passed through the far edge without ever closing inside: 21.
- Zone width at entry: median 0.95%, mean 1.07%. Median distance from entry
  close to the far edge (the break distance): **0.779%**, vs the 0.5% bounce
  target. Entry closes sit a median 89% of the zone width away from the far
  edge (i.e. near the near edge, as expected — price just crossed into the zone).
- Split-sample: first 70% **72.9%** (n=247) vs last 30% **61.9%** (n=113) — an
  ~11pp decay (~2σ, borderline; not conclusive). Bullish last-30% is 57.6% but
  **n=59, below the n≥100 bar — indicative only**.
- Age split: <24h 70.9% (n=254) vs ≥24h 66.0% (n=106) — 4.9pp apart, SE of the
  difference ≈5.4pp: **not significant**. No meaningful freshness effect.
- Sensitivity, 1.0% bounce target instead of 0.5%: hold 43.9% (n=228 decided,
  neither 330). First 70% 47.1% (n=157), last 30% 36.6% (n=71, <100).
- 95% CI on the headline 69.4% (n=360): **64.6–74.2%** (SE 2.4pp; nominal —
  events overlap, so true uncertainty is wider).

### Base rates

- Plain reach in a random 3h window (n=6,407 non-overlapping windows):
  +0.5% **37.6%**, −0.5% **38.9%**. Race (+0.5%-first / −0.5%-first): 32.4% / 33.9%.
- **Distance-matched conditional base (the correct comparator):** random 3h
  windows, target +0.5% vs adverse close-through at the median actual break
  distance 0.78%, win among decided: **bull 71.2%** (win 2,341 / loss 947 /
  neither 3,119), **bear 73.3%** (2,439 / 890 / 3,078). With the full median zone
  width 0.95% as the barrier: 77.6% / 79.5%. Symmetric 0.5%-vs-0.5% conditional
  base: 57.5% / 58.9%.
- At the 1.0% target, conditional matched base (1.0% vs 0.78%): 45.4% bull /
  50.4% bear, vs the OBs' 43.9%.

### Why the naive base misleads

69.4% looks far above the plain 38% base — but the comparison is rigged in
the OBs' favour twice: (1) the break distance (0.78%) is 1.6× the bounce
target (0.5%), so random price reaches the near target first most of the time;
(2) the hold rate excludes "neither" windows, while the plain base counts them
as failures. Against the distance-matched conditional base (71–73%), the OBs
hold at **exactly the base rate, if anything slightly below it** — and the base
sits inside the headline 95% CI. The flipped-direction control (same entries,
opposite direction: 34.5% hold) looks like strong evidence *for* OB direction,
but it is equally misleading in the other direction: the flipped break barrier
is the *near* edge, only ~0.1% away, so flipped breaks are trivially easy.
The matched conditional base is the honest null, and the OBs do not beat it.

### What it means for the scanner

**No change to the OB stop logic, and no new OB-based signal.** A 4h order
block does not hold better than chance once you account for how wide it is:
the 69.4% hold rate is what random price does with a 0.5% target and a 0.78%
stop. The v9 OB stop's value, if any, is purely that it is *wider* than the
wick stop — a wider stop gets clipped less often by construction, not because
the block is a real level. Do not add OB-retest entries, do not strengthen the
lateness gate (4× rule) on hold-rate grounds — the age split shows no
meaningful freshness effect — and do not describe OBs as high-probability hold
levels in scanner output. (Whether the OB stop beats the wick stop *as a stop*
is a different test — hit-rate of OB-high vs wick-level from actual entries —
not covered here.)

---

## TEST 2 — Unmitigated 15m FVG as support/resistance

### Definitions used

- 15m FVG at candle j: **bullish** if low[j] > high[j−2], gap = (high[j−2],
  low[j]); **bearish** if high[j] < low[j−2], gap = (high[j], low[j−2]).
  No minimum gap width (median width is 0.067% — see below).
- Unmitigated = never closed through: bullish gap dies on a close < its bottom
  edge (high[j−2]); bearish on a close > its top edge (low[j−2]).
- Event: the **first** 15m close inside the gap after formation, provided no
  close-through happened first. Gaps that invert before any retest, or never
  retest/invert, are counted separately.
- Outcome: same 3h / 12-candle race as Test 1 — **bounce** = ≥0.5% away in the
  gap's direction before a close through the far edge; **break-through** = close
  through the far edge first; **neither** = neither in 3h. Break checked first
  on same-candle ties.
- Split-sample: first 70% vs last 30% by event time (same cutoff as Test 1).

### Results

| | n (decided) | Bounce rate | Neither | Unconditional bounce / break / neither |
|---|---|---|---|---|
| **All FVGs** | **7,301** | **28.4%** (2,075 bounce / 5,226 break) | 755 (9.4% of retests) | 25.8% / 64.9% / 9.4% |
| Bullish | 3,738 | 29.2% | 378 | — |
| Bearish | 3,563 | 27.6% | 377 | — |

- FVGs formed: 17,922 (bull 9,071, bear 8,851). First retest: 8,056 (45.0%).
  **Inverted before any retest: 9,740 (54.3%)**. Never retested/inverted: 123.
  No 3h window left: 3.
- Gap width: median **0.067%**, mean 0.118%. Median distance from entry close
  to the far edge: **0.065%**, vs the 0.5% bounce target — the break is ~8×
  closer than the bounce target.
- Split-sample: first 70% **29.5%** (n=5,103) vs last 30% **25.8%**
  (n=2,198) — mild decay, both well above n=100.
- Sensitivity, dedup ≥12 candles separation per direction: 28.0% (n=4,861
  decided; first 70% 28.8%, last 30% 26.0%) — the headline is not an artefact
  of counting overlapping consecutive-candle gaps. (Note: raw events still
  overlap heavily, so the effective n is much smaller than 7,301; the nominal
  95% CI on 28.4% is 27.4–29.5%, SE 0.53pp, but treat it as optimistic.)
- Sensitivity, 1.0% bounce target: 13.2% (n=6,439 decided) — breaks dominate
  even harder at a bigger target.
- Context check vs the earlier finding (65.8% of FVGs invert within 5h): the
  two numbers measure different things and are consistent — 65.8% counts
  inversion within 5h *whether or not price touched the gap first*; 54.3%
  here counts inversion *before any touch*. The ~11pp gap is gaps that were
  touched first and then inverted within 5h. The conclusion is the same: most
  gaps do not hold.

### Base rates

- Plain reach in a random 3h window: +0.5% 37.6%, −0.5% 38.9% (n=6,407).
  Naively, 28.4% looks *below* base — but that comparison is rigged *against*
  FVGs, because the far edge sits only 0.065% away: random price closes 0.065%
  through far more often than it runs 0.5% the other way.
- **Distance-matched conditional base (correct comparator):** random 3h
  windows, target +0.5% vs adverse close-through at 0.065%, win among decided:
  **bull 23.9%** (win 1,412 / loss 4,490 / neither 505), **bear 25.0%**
  (1,490 / 4,470 / 447). Unconditional version of the same race: 22.1% / 23.4%.
- Flipped-direction control (same entries, opposite direction): 22.2% hold
  (n=7,676) — in line with the matched base, as expected.
- So FVGs bounce **~4pp above** the distance-matched base (28.4% vs ~24–25%),
  and above the flipped control (22.2%). A small real directional effect —
  but **71.6% of decided retests still break through**, so as support/resistance
  the level fails nearly three times out of four.

### What it means for the scanner

**No change — do not use unmitigated 15m FVGs as support/resistance, and do
not add FVG-retest entries.** A 28.4% bounce rate that is only ~4pp above a
distance-matched coin flip, with 71.6% break-through, is not a tradeable S/R
level; the +4pp edge is small, measured on heavily overlapping events, and
worth nothing after spread/slippage on a 0.5% target. If anything, a retest is
weak evidence of *continuation through* the gap, but the edge there is too
small to build on either. The 54.3% pre-retest inversion rate also means more
than half of all FVGs never even survive to a retest — any FVG-based scanner
rule would be selecting on survivors.

---

## Bottom line for the batch

| Test | Headline | vs matched base | Verdict |
|---|---|---|---|
| 1 — 4h OB hold | 69.4% (n=360) | 71–73% — **at/below base** | No edge once zone width is accounted for. No scanner change. |
| 2 — 15m FVG retest bounce | 28.4% (n=7,301) | ~24–25% — **~4pp above base** | Small edge, 71.6% still break. No scanner change. |

The common lesson: both structures' raw rates are dominated by the geometry
(target distance vs far-edge distance), not by the structure. Any future
structure test must compare against a distance-matched conditional base, not
the plain reach rate — otherwise wide zones look like magic and narrow gaps
look useless, and both conclusions are wrong.
