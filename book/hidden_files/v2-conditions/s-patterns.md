# S-patterns conditions — Groww Bearish S01–S17 (book v2)

Source file: `s-patterns.json` (same folder). Definitions frozen from
`~/workspace/gate-scanner/research/phase9/definitions.md`. Textbook sources
checked: Steve Nison, *Japanese Candlestick Charting Techniques* (1991);
Thomas Bulkowski, *Encyclopedia of Candlestick Charts* (2008) and
thepatternsite.com identification guidelines / trading tidbits; Groww,
"38 Candlestick Patterns". Where a condition is stated only in a
non-textbook guide it is recorded as "no textbook condition found" and the
layer is NOT applied.

Rule applied (John's 2026-11-29 clarification): the terms are a **gating
checklist** — the pattern alone is not enough. The standard layers L1–L3
are operational proxies only and are applied ONLY where the textbook states
the underlying concept for that pattern. L4 confirmation is recorded but
tested separately (closing chapter).

## Per-pattern condition counts

| ID | Pattern | Total conds | L1 | L2 | L3 | L4 | SPECIFIC | Checklist? |
|----|---------|----|----|----|----|----|----------|------------|
| S01 | Bearish Engulfing | 7 | ✓ | ✓ | ✓ | ✓ | 3 | yes |
| S02 | Bearish Belt Hold | 6 | ✓ | – | ✓ | ✓ | 2 | yes |
| S03 | Three Black Crows | 6 | ✓ | – | ✓ | ✓ | 2 | yes |
| S04 | Bearish Three-Line Strike | 4 | ✓↓ | – | n/a | ✓ | 0 | yes |
| S05 | Hanging Man | 6 | ✓ | – | ✓ | ✓ | 2 | yes |
| S06 | Upside Gap Two Crows | 6 | ✓ | – | – | – | 2 | yes |
| S07 | Evening Star | 6 | ✓ | – | – | – | 2 | yes |
| S08 | Shooting Star | 7 | ✓ | – | ✓ | ✓ | 3 | yes |
| S09 | Bearish Harami | 4 | ✓ | – | – | ✓ | 0 | yes |
| S10 | Bearish Doji Star | 6 | ✓ | ✓ | – | ✓ | 2 | yes |
| S11 | Bearish Abandoned Baby | 6 | ✓ | – | – | – | 2 | yes |
| S12 | Tweezer Top | 4 | ✓ | – | – | ✓ | 0 | yes |
| S13 | Bearish Kicker | 6 | ✓* | ✓ | – | – | 2 | yes |
| S14 | Three Inside Down | 5 | ✓ | – | – | – | 1 | yes |
| S15 | Three Outside Down | 7 | ✓ | – | – | – | 3 | yes |
| S16 | Bearish Mat Hold | 5 | ✓↓ | – | n/a | – | 1 | yes |
| S17 | Dark Cloud Cover | 6 | ✓ | ✓ | – | ✓ | 2 | yes |

✓ = layer applies (textbook states the concept); – = no textbook condition
found in sources checked, layer NOT applied; n/a = continuation, location
does not apply; ↓ = downtrend direction (continuations S04, S16);
\* S13 L1 is disputed (see below).

## Patterns with NO textbook checklist beyond the standard layers

**None.** All 17 patterns have a textbook checklist (`has_textbook_checklist:
true` for every pattern). No pattern is shape-only in the textbooks, so no
chapter needs the "no checklist found — WITH equals WITHOUT" note.

## Patterns with NO textbook-specific (SPECIFIC) condition beyond L1–L3

**3 patterns: S04, S09, S12.** Their checklists consist only of the
standard layers (trend + location/confirmation where the textbook states
them) plus the shape itself:

- **S04 Bearish Three-Line Strike** — downtrend + three falling closes +
  strike close above the first open. No volume, location or extra textbook
  condition found.
- **S09 Bearish Harami** — uptrend + long white mother + smaller body
  inside it + later confirmation. No textbook volume or resistance condition
  found.
- **S12 Tweezer Top** — uptrend + matching highs + close below the pair's
  lowest low. The shared high IS the level, so the L3 proxy is vacuous and
  was not applied; no textbook volume condition found.

The other **14 patterns have at least one SPECIFIC textbook condition**
beyond L1–L3 (tall-candle selection, within-a-third-of-the-yearly-low/high,
upward-retracement-of-primary-downtrend, doji shadow length, marubozu
no-shadow, gap legs, red-body preference, stronger third-candle close).

## Patterns where a textbook condition is untestable

- **S06 Upside Gap Two Crows, S11 Bearish Abandoned Baby, S13 Bearish
  Kicker, S16 Bearish Mat Hold** — strict gap legs are structurally
  impossible in 24/7 crypto (open == prior close); the old test's adapted
  forms drop or offset them. The strict textbook form is untestable in
  crypto; recorded, not dropped.
- **S07 Evening Star, S08 Shooting Star** — the star's gap legs (S07) and
  Nison's ideal gap-up (S08) are likewise impossible in crypto.
- **S10 Bearish Doji Star** — the gap-up leg is impossible in crypto
  (adapted to doji high above prior high).
- **S17 Dark Cloud Cover** — the gap-up open leg is impossible in crypto
  (adapted to high above prior high).
- **S01, S02, S03, S05, S08, S09, S12, S14, S17** — "at a known resistance
  level" / "at a high price area" / "at an all-time high" beyond the L3
  20-bar-high proxy: no OHLCV definition of a "known" level is stated, so
  L3 is the proxy, not the thing itself.
- **S10, S13** — Bulkowski's "volume gives performance clues" states no
  direction or threshold; the L2 threshold is the coordinator's proxy, not
  Bulkowski's.

## Disagreements between sources (recorded in the JSON notes)

- **S04 Three-Line Strike** — textbook class is bearish continuation, but
  Bulkowski's tests show the falling version reversing 84% of the time.
- **S05 Hanging Man** — Nison wants it at a high; Bulkowski finds hanging
  men within a third of the yearly HIGH tend to act as continuations, and
  the shape overall is a bullish continuation 59% of the time.
- **S06 Upside Gap Two Crows** — Bulkowski's tip says near the yearly high
  it acts as a continuation, not a reversal.
- **S12 Tweezer Top** — textbook bearish reversal, but Bulkowski's tests
  show bullish continuation 56% of the time.
- **S13 Bearish Kicker** — Bulkowski: "price trend leading to the pattern:
  None required"; Nison-derived guides require an advance first. The old
  test imposed UP(i), following the Nison reading.

## What the old test already met (all patterns)

Shape + 5-bar trend only (except S01, whose trend column was "none", so not
even the 5-bar trend was imposed). No volume, no location, no 10-bar
trend window, no move-magnitude filter, no confirmation in any pattern.
Every L2/L3/L4 item and every SPECIFIC item is therefore NEW except:
S03/S06/S11/S13 tall-candle items (already in the shape via LONG) and
S14's stronger third-candle close (already required as C[i] < O[i-2]).
