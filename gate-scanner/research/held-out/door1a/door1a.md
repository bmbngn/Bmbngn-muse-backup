# Door 1a — Later-legs crash bounce on FRESH COINS (held-out test)

Date: 28 Nov 2026. Worker report. Frozen rule, no tuning: the rule below was read
from `final-report-2026-11-28.md`, `informed-3-strategies-2026-11-28.md` and
`informed-3-strategies/workerB1_s1_design.md` (S1, A1 variant (c)) before any
backtest was run on these coins. The engine is B1's `workerB1_s1.py` with only
the coin list, output dir, and EW-control size ($10/25) changed.

## Verdict: COLLAPSES

**One sentence:** On 25 fresh coins the later-legs rule earns +3.75% vs +36.56%
in-sample, its defining later-vs-first gap shrinks from +9.2pp to +0.5pp of mean
return (and reverses to −2.9pp in the second half), the 5+ deep-leg bucket is a
single losing trade, and dropping the filter entirely does better (+7.87%) — the
rule as a sized edge does not survive its held-out test.

## 1. The frozen rule (as tested)

- **Signal:** a 4h bar down ≥10% vs the previous close (single-bar drop, w1 only).
- **Later-legs filter:** tradeable ONLY if ≥1 prior such signal (any coin,
  including the same coin) occurred with a strictly earlier timestamp within the
  last 16h, i.e. close-time in `[t−16h, t)`; same-timestamp signals do not count
  as priors for each other. First legs (0 priors) are skipped.
- **Entry:** buy at the signal-bar close, zero slippage (same stated assumption
  as in-sample).
- **Size:** 1% of equity per trade; equity snapshotted once per bar close, after
  exits, before entries; all entries at one close use the same snapshot.
- **Exit:** hold exactly 4 bars (16h), exit at close. No stop, no target.
  Positions entered too late for bar `i+4` are liquidated at the last in-window
  close (forced-end exit; 0 such exits here).
- **Constraints:** one position per coin at a time (later signal while holding is
  skipped); NO concurrent-position cap; kill-switch liquidates everything and
  stops trading if equity < $8.00 at a bar close (never fired).
- **Fees:** 0.15% round trip (0.075% per leg). **Capital:** $10 from 1 Sep 2024.
  **Window:** 1 Sep 2024 → 25 Nov 2026. **Second half:** standalone $10 run over
  signals with close-time on/after 1 Jul 2025, priors counted from the full
  global signal history.

**Ambiguities — none material.** Two documentation notes: (1) the design states
the prior window as close-time in `[t−16h, t)` and B1's code implements it with
`bisect_left` on close-times — identical; the code reading was used. (2) A1's
buckets ("1–5 priors" vs "rank 5+") and B1's buckets ("1–5" vs "6+") differ by
one at the boundary, so both bucketings are reported below.

**In-sample reference (B1 S1, 100 coins):** $13.6564 (+36.56%), max DD −0.90%,
371 trades, 77.09% win, +8.93% mean net/trade; second half standalone $10.43
(+4.30%), 168 trades, 67.26% win, +2.57% mean net/trade.

## 2. Fresh coins — selection

**Method:** next-ranked by FDV after the 16 top-FDV coins used in the 76-coin
download (HYPE, TRX, ZEC, SUI, ASTER, WLFI, ONDO, WLD, SHIB, PUMP, JUP, MORPHO,
ENA, KITE, SKY, NIGHT). Walked CoinGecko FDV order downward, taking the first 25
coins passing all filters. Full audit trail in `selection.json`.

- **Source:** CoinGecko public API `GET /coins/markets?vs_currency=usd&
  order=fdv_desc&per_page=250&page=1..2` (500 rows), fetched **28 Nov 2026
  ~04:16 UTC (11:16 WIB)**; rows re-sorted locally by `fully_diluted_valuation`
  descending.
- **Binance pair check:** Binance public `exchangeInfo`
  (`data-api.binance.vision`), same fetch; pair must be TRADING spot with
  quoteAsset USDT, matched on `baseAsset` (531 such pairs).
- **Filters:** not in the 100-coin universe; not in the 12 Part-A validation
  coins (DOGE, XRP, ADA, LTC, DOT, NEAR, ATOM, AVAX, BCH, ETC, XLM, HBAR); not
  non-tradable (stablecoins / USD-pegged, gold-backed, tokenised stocks/ETFs,
  wrapped/staked); Binance USDT pair TRADING; **full klines history** — the
  Sep-2024 4h monthly zip must exist on `data.binance.vision` (HEAD 200);
  404 = listed after Sep 2024 (or a renamed series) → rejected. 84 candidates
  checked: 52 passed the history check, 29 failed (404), 1 errored.
- **Explicit exclusions:** `ONE` — ticker collision (CoinGecko row is ONEchain,
  a 2025 token; Binance ONEUSDT is Harmony); `币安人生` ("BinanceLife") —
  non-standard ticker, not a usable dataset symbol. `GRAM` — the only fresh
  candidate inside the top 60 by FDV (rank 25, $5.17B) — fails the history check
  (Sep-2024 zip 404s; klines start Jul 2026), the same reason the 76-download
  dropped it.
- **Consequence:** inside the top 60 by FDV there is exactly one fresh
  Binance-paired candidate and it fails the history filter, so reaching 25 coins
  with full Sep-2024 history necessarily walks down to **FDV rank 357**. No
  sibling worker's coin list existed on disk at selection time
  (`held-out/door2b` and `held-out/door1b-door2a` contained scripts only, checked
  28 Nov ~11:20 WIB), so overlap with the seeded random draw could not be
  verified from this side — the deterministic FDV-ordered list below is the
  record to compare against.

### The 25 fresh coins (FDV rank/value at fetch)

| # | Coin | FDV rank | FDV (USD) | Binance pair |
|---:|---|---:|---:|---|
| 1 | ZRO | 82 | $1.097B | ZROUSDT |
| 2 | RAY | 106 | $0.724B | RAYUSDT |
| 3 | NEXO | 114 | $0.621B | NEXOUSDT |
| 4 | STX | 125 | $0.497B | STXUSDT |
| 5 | APT | 129 | $0.469B | APTUSDT |
| 6 | TIA | 137 | $0.401B | TIAUSDT |
| 7 | SEI | 141 | $0.383B | SEIUSDT |
| 8 | XTZ | 180 | $0.256B | XTZUSDT |
| 9 | LDO | 188 | $0.238B | LDOUSDT |
| 10 | JTO | 189 | $0.235B | JTOUSDT |
| 11 | RUNE | 203 | $0.202B | RUNEUSDT |
| 12 | CFX | 220 | $0.180B | CFXUSDT |
| 13 | IOTA | 231 | $0.165B | IOTAUSDT |
| 14 | JASMY | 237 | $0.157B | JASMYUSDT |
| 15 | WIF | 247 | $0.140B | WIFUSDT |
| 16 | SUPER | 271 | $0.119B | SUPERUSDT |
| 17 | CVX | 278 | $0.114B | CVXUSDT |
| 18 | DEXE | 291 | $0.106B | DEXEUSDT |
| 19 | XEC | 293 | $0.105B | XECUSDT |
| 20 | GLM | 308 | $0.097B | GLMUSDT |
| 21 | PROM | 320 | $0.090B | PROMUSDT |
| 22 | NMR | 342 | $0.078B | NMRUSDT |
| 23 | ZEN | 343 | $0.078B | ZENUSDT |
| 24 | IO | 344 | $0.078B | IOUSDT |
| 25 | GALA | 357 | $0.073B | GALAUSDT |

## 3. Download and verification

- **Source:** Binance Vision (`data.binance.vision`), public spot klines.
  Monthly zips Sep 2024 → Oct 2026 + daily zips 1–25 Nov 2026; 15m/1h/4h.
  Layout `~/workspace/gate-scanner/research/data/{coinlower}_klines{15,1h,4h}/`,
  same as the 100-coin dataset. No 12h files (S1 needs only 4h; controls use 1h→1d).
- **Download:** 3,825 jobs, 3,621 downloaded, 0 404s, 0 failed (log:
  `download-log.json`). The log also records 204 "exists" — most plausibly a
  second process instance racing the first on already-written files; immaterial,
  because verification below is on the bytes on disk.
- **Verification** (`verify.py`, `verify.json`): **all 25 coins have the FULL
  window, exact expected bar counts, zero in-coverage gaps, zero duplicate
  open-times** — 15m 78,336; 1h 19,584; 4h 4,896 per coin; first bar
  2024-09-01 00:00 UTC, last 4h bar 2026-11-25 20:00 UTC. Total **2,570,400
  bars**. Timestamps normalised (÷1000 when ≥10¹⁴), sorted, deduped on open_time.

## 4. Raw cell numbers — the later-legs signals themselves

Forward return = close at signal bar +4 bars vs signal-bar close. "Net" = gross
− 0.15% fees. Base rate over ALL 4h bars (122,300 bars): P(up next 4) **47.34%**,
mean next-4 return **−0.02%** — same base as in-sample (47.6%).

### Full window (1 Sep 2024 → 25 Nov 2026), 194 signals

| Bucket | n | P(up) gross | P(up) net | Mean gross | Mean net |
|---|---:|---:|---:|---:|---:|
| All 4h ≥10% signals | 194 | 62.89% | 62.37% | +3.95% | +3.80% |
| First legs (0 priors) | 112 | 58.93% | 58.93% | +3.75% | +3.60% |
| **Later legs (≥1 prior)** | **82** | **68.29%** | **67.07%** | **+4.22%** | **+4.07%** |
| 1–5 priors (B1) | 82 | 68.29% | 67.07% | +4.22% | +4.07% |
| 6+ priors (B1) | 0 | — | — | — | — |
| 1–4 priors (A1) | 81 | 69.14% | 67.90% | +4.41% | +4.26% |
| 5+ priors (A1) | 1 | 0.0% | 0.0% | −11.69% | −11.84% |

In-sample comparison (100 coins, 664 signals): all +4.96% mean / 64.9% hit;
first legs **−0.50%** (n=266); 1–5 priors **+8.68%** (n=380, 76.3% hit);
rank 5+ **+9.93%** (n=319). On fresh coins the later-vs-first gap is
**+0.47pp of mean return** (in-sample +9.18pp) and +8.1pp of hit rate
(in-sample +29.3pp); the deep-leg bucket that carried the in-sample story
essentially does not exist here (n=1, and it lost −11.7%).

### First half (1 Sep 2024 → 30 Jun 2025), 98 signals

| Bucket | n | P(up) net | Mean net |
|---|---:|---:|---:|
| All signals | 98 | 69.39% | +8.03% |
| First legs | 62 | 64.52% | +5.82% |
| **Later legs (≥1 prior)** | **36** | **77.78%** | **+11.84%** |

The mechanism DID show up in the first half on fresh coins — later legs
+11.84% / 77.8% vs first legs +5.82% / 64.5%. It is not that the pattern never
existed on these coins; it is that it died afterwards.

### Second half (1 Jul 2025 → 25 Nov 2026), 96 signals

| Bucket | n | P(up) net | Mean net |
|---|---:|---:|---:|
| All signals | 96 | 55.21% | −0.53% |
| First legs | 50 | 52.00% | +0.84% |
| **Later legs (≥1 prior)** | **46** | **58.70%** | **−2.02%** |

In the second half the later-legs edge **reverses in mean** (−2.02% vs first legs
+0.84%) while keeping a small hit-rate edge (58.7% vs 52.0%) — the wins are
smaller than the losses. The single 5+-prior signal in the whole dataset sits
in H2 and lost −11.84% net.

## 5. Trade test — frozen S1 rule, $10 start

| Run | Final capital | Return | Max DD | Trades | Win rate | Mean net/trade |
|---|---:|---:|---:|---:|---:|---:|
| **Main, full window** | **$10.3748** | **+3.75%** | **−1.70%** | **72** | **70.83%** | **+5.23%** |
| Second half standalone ($10) | $10.0241 | +0.24% | −1.70% | 40 | 65.00% | +0.63% |
| Main as continuation (equity $10.3499 at 30 Jun 2025 → end) | — | +0.24% | — | — | — | — |
| Stop sensitivity (secondary only: stop = crash-bar low × 0.98) | $10.4207 | +4.21% | −1.28% | 81 | 56.79% | +5.21% |
| Second-half stop sensitivity | $10.0108 | +0.11% | −1.28% | 45 | 48.89% | +0.26% |

- Signals seen: 194; skipped by rule (first legs): 112; skipped-holding: 10
  (main), 6 (H2). Kill-switch never fired. Peak concurrent positions: 23
  (in-sample: 86). Worst trade −65.35% of notional (DEXE, entered 21 Jul 2026 —
  the coin kept crashing; a second DEXE entry 23 Jul lost −43.81%, a third the
  same day gained +26.88%); best trade +27.52% (SUPER, 3 Feb 2025). 21 of 72
  trades lost money.
- **Controls (same daily-close convention as B1, 0.15% fee):** BTC buy-and-hold
  **$10.5350 (+5.35%)** full window, $5.7122 (−42.88%) second half — the frozen
  rule **underperforms BTC over the full window** and beats it only in H2.
  Equal-weight 25 fresh coins $3.0153 (−69.85%) full window, $3.6518 second
  half — the rule beats the basket in both windows, as in-sample.
- **Caveat on the H2 trade result:** the H2 trade test (+0.24%,
  +0.63%/trade) is flattered relative to the H2 later-legs cell (−2.02% mean):
  6 of 46 H2 later-leg signals were skipped-holding (signals arriving while a
  position was open, i.e. mid-crash-cluster), and the taken subset did better
  than the unconditional set. The cell is the cleaner read of the edge, and it
  is negative in H2.

### Diagnostic (NOT the frozen rule): variant (a), all signals, filter off

Same engine, later-legs filter disabled — A1's variant (a), run only to isolate
the filter's contribution (`door1a_diagnostic_a.py`,
`door1a_diagnostic_variant_a.json`):

| Run | Final capital | Return | Trades | Win rate | Mean net/trade |
|---|---:|---:|---:|---:|---:|
| All signals, full window | $10.787 | +7.87% | 176 | 64.20% | +4.40% |
| All signals, second half | $10.0601 | +0.60% | 84 | 58.33% | +0.73% |

On fresh coins the filter **subtracts** $0.41 (−4.1pp) full-window and $0.04 in
H2. In-sample it added +$0.24 ($13.6564 vs $13.4151). The filter's value-add
reverses sign out of sample. What carries the (small) profit on fresh coins is
the unconditional crash bounce, not the later-legs selection — and even that is
flat since Jul 2025 (H2 all-signals cell −0.53% mean).

## 6. What this means for Door 1a

- The **generic** 4h ≥10% bounce is still positive on fresh coins full-window
  (+3.95% mean, 62.9% hit vs 47.3% base) — weaker than in-sample (+4.96% /
  64.9%) but the same direction, and it was strong in H1 (+8.03%).
- The **later-legs rule specifically** does not survive: its return is ~1/10th
  of in-sample, it underperforms BTC buy-and-hold, it is flat in the second
  half, its signature deep-leg bucket is absent (n=1, a loser), first legs are
  +3.60% here instead of −0.50%, and its filter destroys value relative to
  trading all crash bars.
- The shape is a fade, not a never-existed: the mechanism replicated in H1 on
  fresh coins (+11.84% later legs) and then reversed in H2. That is the same
  fade the in-sample second half already showed (+8.93% → +2.57%/trade),
  carried one step further — to zero/negative.
- Small-n caveat: 82 later-leg signals / 72 trades is a thin base, and crash
  signals cluster, so effective n is lower still. But the verdict does not rest
  on one number: the gap collapse, the missing deep-leg bucket, the H2 cell
  reversal, the filter subtracting value, and the BTC underperformance all point
  the same way. No parameter was changed, so there is nothing to re-tune back —
  the rule was tested exactly as frozen and failed to hold its edge.

## 7. Files

All under `~/workspace/gate-scanner/research/held-out/door1a/`:

- `door1a.md` — this report
- `selection.json` — coin selection audit trail (source, fetch time, filters,
  explicit exclusions, FDV ranks/values, disposition of all 84 candidates)
- `download.py`, `download-stdout.log`, `download-log.json` — download
- `verify.py`, `verify.json` — bar-count / coverage / gap verification
- `door1a_test.py`, `door1a_test_stdout.log`, `door1a_test.json` — frozen-rule
  test (main result; includes per-trade detail and daily equity curves)
- `door1a_diagnostic_a.py`, `door1a_diagnostic_a_stdout.log`,
  `door1a_diagnostic_variant_a.json` — variant (a) diagnostic only
- Data: `~/workspace/gate-scanner/research/data/{coinlower}_klines{15,1h,4h}/`
  for the 25 coins (2,570,400 bars)
