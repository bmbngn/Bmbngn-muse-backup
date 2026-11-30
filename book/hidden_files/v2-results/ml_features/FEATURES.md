# ML features — shape-only vs shape + final terms

Contract md5: `047a90d8100ee3a5005aa000f5d2f79c` — checklist md5: `75d1b92477e0027cc6bf7aa55f6bbd7a`
Dataset: 200 coins, 1000 days (1 Mar 2024–27 Nov 2026), timeframes 15m, 1h, 4h, 12h, 1d, 3d.
Outcome (both feature sets): sign of the close 4 bars after completion vs the completion close; ties excluded.

## Rules that apply to every pattern

- **(a) SHAPE-ONLY** — the 18 `s_*` columns below, computed from the pattern's own candles only (completion candle + 2 preceding candles + span aggregates). No trend, no volume, no 20-bar-extreme distance, no confirmation. Medians used only as normalisation.
- **(b) SHAPE + FINAL TERMS** — (a) plus, for each implementable in-main checklist condition, one binary flag (the exact retest rule) and its underlying continuous value.
- **L4 confirmation is EXCLUDED from both sets** — it uses candle i+1; a separate L4 test covers it.
- **NEUT patterns (A01, A03, C11, C12, C29) are EXCLUDED from the ML** — no direction to predict.
- **Patterns with `has_textbook_checklist=false` have no term features**: (b) == (a) for them by construction.
- Continuous values are clipped to [-20, 20]; missing history reads as 0 with its flag at 0. Log-ratios use natural log.

## (a) Shape-only features (all 95 directional patterns)

- `s_body_frac0` — completion candle body / range
- `s_up_frac0` — completion candle upper shadow / range
- `s_lo_frac0` — completion candle lower shadow / range
- `s_close_pos0` — completion close position inside its high-low range
- `s_body_rel0` — log completion body / median body of prior 20 bars
- `s_range_rel0` — log completion range / median range of prior 20 bars
- `s_body_frac1` — prior candle body / range
- `s_body_ratio_01` — log completion body / prior candle body
- `s_range_ratio_01` — log completion range / prior candle range
- `s_body_frac2` — second-prior candle body / range
- `s_span_range_rel` — log pattern span (max high - min low) / median range
- `s_span_move` — pattern drift (completion close - first candle close) / span range
- `s_bull_frac` — fraction of pattern-span candles that closed up
- `s_body_ratio_12` — log prior candle body / second-prior candle body
- `s_gap01` — open gap completion vs prior close, / prior range
- `s_gap12` — open gap prior vs second-prior close, / second-prior range
- `s_body_rel1` — log prior candle body / median body of prior 20 bars
- `s_signed_body0` — completion signed body (close-open) / range

## Per-pattern term features and exclusions

### B01 — Bullish Engulfing (BULL, up)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`, `B01-S2_flag`, `B01-S2_cov_min`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `V[i] > median(V[i-20..i-1])`)
- L3 — set by **Bulkowski**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B01-S2 — set by **Nison**, strength factor: body(i) completely covers the real bodies of both i-1 and i-2 (min/max of body(i) outside min/max of each prior body)
- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B01-S1: not implementable — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

### B02 — Hammer (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B02-S1_flag`, `B02-S1_body_signed`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B02-S1 — set by **Nison**, strength factor: C[i] > O[i] (white body is the stronger form; the long-shadow / small-body grading is already in the shape thresholds)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B03 — Morning Star (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B03-S2_flag`, `B03-S2_close_vs_mid`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B03-S2 — set by **Nison**, strength gate: C[i] > midpoint of first candle's body
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Star body gaps below the first body, and the third body gaps above the star body (Nison/Bulkowski)."
  - B03-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B04 — Piercing Line (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `V[i] > median(V[i-20..i-1])`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Second candle opens below the first candle's low (gap down in stocks)."
  - B04-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B04-S2: not implementable — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

### B05 — Bullish Harami (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B05-S2_flag`, `B05-S2_body_frac`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B05-S2 — set by **Nison**, strength factor: body(i) <= 0.10x range(i) (DOJI as defined in the shape contract)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B05-S1: not implementable — States a non-restriction (either colour counts); it removes a filter rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape.

### B06 — Three White Soldiers (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B06-S1_flag`, `B06-S1_body_ratio`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B06-S1 — set by **Nison**, strength factor: B[i] >= B[i-1] (third body does not shrink vs the second; the named warning sign). No tolerance is stated for 'similar in size', so that phrasing is not separa...
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "A gap-up open breaks the steady rhythm and is not part of the pattern."
  - B06-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B07 — Inverted Hammer (BULL, up)

- Term columns (9): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B07-S1_flag`, `B07-S1_body_rel`, `B07-S1_bear_frac`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength gate: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B07-S1 — set by **Bulkowski**, strength gate: Candle i-1 is LONG (body >= 2x median body of prior 20 bars) and bearish (C[i-1] < O[i-1])
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B08 — Dragonfly Doji (BULL, up)

- Term columns (4): `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`

- L2 — set by **Bulkowski**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `V[i] > median(V[i-20..i-1])`)
- L3 — set by **Bulkowski**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11..."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B09 — Bullish Abandoned Baby (BULL, up)

- Term columns (9): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B09-S2_flag`, `B09-S2_body_rel`, `B09-S2_close_vs_open2`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B09-S2 — set by **Nison**, strength gate: LONG(i) and bullish, C[i] > O[i-2]
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Doji's entire range sits below the first candle and the third candle's entire range sits above the doji — cle..."
  - B09-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B10 — Three Inside Up (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `B10-S1_flag`, `B10-S1_close_vs_open2`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B10-S1 — set by **Bulkowski**, strength gate: C[i] > O[i-2] (old test; Bulkowski's alternative reading is C[i] > C[i-1] — see discrepancies)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B11 — Three Outside Up (BULL, up)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`, `B11-S1_flag`, `B11-S1_close_vs_close1`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `V[i] > median(V[i-20..i-1])`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- B11-S1 — set by **Bulkowski**, strength factor: C[i] > C[i-1]
- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B12 — Bullish Kicker (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `V[i] > median(V[i-20..i-1])`)
- **Excluded from the ML:**
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Strict gap: second candle opens above the first candle's open (in the strict form, the entire second candle s..."
  - B12-S1: not implementable — No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg is a gap leg, impossible in 24/7 crypto.
  - B12-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B13 — Tweezer Bottom (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B13-S1: not implementable — States what is NOT part of the definition; no positive OHLCV rule to apply.

### B14 — Rising Three Methods (CONT-BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `B14-S1_flag`, `B14-S1_contain`, `B14-S2_flag`, `B14-S2_close_vs_close4`

- L1 — set by **Nison**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- B14-S1 — set by **Bulkowski**, strength gate: H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k (wholly inside the first candle's high-low range)
- B14-S2 — set by **Nison**, strength gate: C[i] > C[i-4] (close above the first candle's close, Nison; the old test's stricter C[i] > H[i-4] already implies it)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B14-S3: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.

### B15 — Concealing Baby Swallow (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `B15-S3_flag`, `B15-S3_engulf_margin`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- B15-S3 — set by **Nison**, strength gate: O[i] >= H[i-1] and C[i] <= L[i-1] (fourth candle engulfs the third candle including its shadows)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Third candle gaps down at the open, then trades up into the second candle's body, leaving a long upper shadow..."
  - B15-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - B15-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B16 — Mat Hold (bullish) (CONT-BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `B16-S2_flag`, `B16-S2_hold_margin`

- L1 — set by **Nison**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- B16-S2 — set by **Nison**, strength gate: min(O[k],C[k]) >= midpoint of first candle's body for each middle (reaction) candle k
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Second candle's small black body gaps up above the first body (the upside gap / rising window is the defining..."
  - B16-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B16-S3: not implementable — Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).

### B17 — Bullish Separating Lines (CONT-BULL, up)

- Term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `B17-S1_flag`, `B17-S1_open_low_gap`, `B17-S1_body_rel`

- L1 — set by **Nison**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- B17-S1 — set by **Nison**, strength gate: O[i] = L[i] (second candle opens on its low, i.e. a bullish belt hold) and B[i] >= 2x median body of prior 20 bars (LONG)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Same open: the second candle opens at (gaps up to) the first candle's open."
  - B17-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B18 — Bullish Belt Hold (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B18-S1: not implementable — No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

### B19 — Three-Line Strike (bullish) (CONT-BULL, up)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Nison**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B19-S1: not implementable — Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test.
  - B19-S2: not implementable — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.

### B20 — Ladder Bottom (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B20-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - B20-S2: not implementable — Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).
  - B20-S3: not implementable — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.

### B21 — Meeting Lines (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- L3 — set by **Nison**, strength factor: Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02. (proxy: `L[i] <= min(L[i-20..i-1]) * 1.02`)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - SPECIFIC (Nison): recorded untestable in the contract. "Second candle gaps down at the open (in the same direction as the trend) before rallying back to the first cl..."
  - B21-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B21-S2: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.

### S01 — Bearish Engulfing (BEAR, down)

- Term columns (14): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`, `S01-S1_flag`, `S01-S1_body_rel`, `S01-S2_flag`, `S01-S2_range_pos`, `S01-S3_flag`, `S01-S3_trend50`

- L1 — set by **Nison**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'clearly definable uptrend')`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `L2 as stated (coordinator proxy for 'heavy volume on the 2nd day')`)
- L3 — set by **Nison**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `L3 as stated (coordinator proxy for 'at a known resistance level / after a long run up')`)
- S01-S1 — set by **Bulkowski**, strength factor: Second candle body B(i) >= 2x the median body of the prior 20 bars (LONG, as in definitions.md).
- S01-S2 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day (1000-day window: prior 365 days of bars) high-low range.
- S01-S3 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: a later close below the low of the two-candle pattern (Bulkowski's breakout definition); the cl..."

### S02 — Bearish Belt Hold (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `S02-S1_flag`, `S02-S1_range_pos`, `S02-S2_flag`, `S02-S2_close_vs_ema`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'uptrend')`)
- L3 — set by **Bulkowski**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `L3 as stated (coordinator proxy for 'at the peak/top of a retrace')`)
- S02-S1 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S02-S2 — set by **Bulkowski**, strength factor: C[i] < EMA50 of closes (50-bar exponential moving average)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation: price crosses below the last close (the close before the belt-hold candle) for a sell signal; t..."

### S03 — Three Black Crows (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `S03-S1_flag`, `S03-S1_range_pos`, `S03-S2_flag`, `S03-S2_body_rel_min`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- L3 — set by **Nison**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `L3 as stated (coordinator proxy for 'at a high price area / first crow at or near the recent high')`)
- S03-S1 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S03-S2 — set by **Bulkowski**, strength factor: Each of the three candles is LONG (body >= 2x median body of prior 20 bars), as already in the old-test shape.
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: the next candle closes below the pattern low (below the lowest low of the three crows); the clo..."

### S04 — Bearish Three-Line Strike (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C... (proxy: `L1 as stated, direction DOWN (coordinator proxy for 'downtrend')`)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Location: pattern high within 2% of the highest high of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: trade only after a breakout close — a later close below the low of the pattern (in the downtren..."

### S05 — Hanging Man (BEAR, down)

- Term columns (11): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `S05-S1_flag`, `S05-S1_body_signed`, `S05-S2_flag`, `S05-S2_range_pos`, `S05-S2_range_rel`

- L1 — set by **Nison**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'extended rally')`)
- L3 — set by **Nison**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `L3 as stated (coordinator proxy for 'preferably at an all-time high' / at resistance after a prolonged advance)`)
- S05-S1 — set by **Nison**, strength factor: Completion candle closes below its open (C[i] < O[i]).
- S05-S2 — set by **Bulkowski**, strength factor: Pattern low within the lowest third of the prior 365-day high-low range; candle range above the median range of the prior 20 bars.
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation REQUIRED: the next candle closes below the hanging man's body (stricter form: below its low); th..."

### S06 — Upside Gap Two Crows (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `S06-S1_flag`, `S06-S1_range_pos`, `S06-S2_flag`, `S06-S2_body_rel`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- S06-S1 — set by **Bulkowski**, strength factor: Pattern high sits within the highest third of the prior 365-day high-low range.
- S06-S2 — set by **Bulkowski**, strength factor: First candle LONG (body >= 2x median body of prior 20 bars), as already in the old-test shape.
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: a later close below the third candle's low (or below the first white candle's midpoint); the cl..."

### S07 — Evening Star (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `S07-S1_flag`, `S07-S1_range_pos`, `S07-S2_flag`, `S07-S2_trend50`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- S07-S1 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S07-S2 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in t..."

### S08 — Shooting Star (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `S08-S2_flag`, `S08-S2_range_pos`, `S08-S3_flag`, `S08-S3_trend50`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- L3 — set by **Nison**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `L3 as stated (coordinator proxy for 'at resistance / above a prior high')`)
- S08-S2 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S08-S3 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation: the next candle closes below the shooting star's body (stricter form: below its low); the closi..."
  - SPECIFIC (Nison): recorded untestable in the contract. "An ideal shooting star gaps up from the prior body."
  - S08-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### S09 — Bearish Harami (BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Nison**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'uptrend / advance')`)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation: a later candle closes below the harami's low — the third candle closing below the first candle'..."

### S10 — Bearish Doji Star (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `S10-S1_flag`, `S10-S1_shadow_vs_body`, `S10-S2_flag`, `S10-S2_trend50`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- L2 — set by **Bulkowski**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `L2 as stated (coordinator proxy — see notes)`)
- S10-S1 — set by **Bulkowski**, strength gate: U(i) + W(i) < B(i-1).
- S10-S2 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- **Excluded from the ML:**
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation: a following candle covers the gap — a black candle whose body sits wholly below the doji's body..."

### S11 — Bearish Abandoned Baby (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `S11-S2_flag`, `S11-S2_body_rel_min`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- S11-S2 — set by **Bulkowski**, strength factor: First and third candles LONG (body >= 2x median body of prior 20 bars), as already in the old-test shape.
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in t..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The doji's lower shadow remains above the prior candle's high, and the third day's upper shadow stays below t..."
  - S11-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### S12 — Tweezer Top (BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'uptrend')`)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: a close below the lowest low of the pair; the closing-chapter test uses the next candle closing..."

### S13 — Bearish Kicker (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `S13-S1_flag`, `S13-S1_shadow_max`, `S13-S2_flag`, `S13-S2_body_rel_min`

- L1 — set by **Nison**, strength factor: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'after an advance')`)
- L2 — set by **Bulkowski**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `L2 as stated (coordinator proxy — see notes)`)
- S13-S1 — set by **Bulkowski**, strength gate: Both candles with upper and lower shadows each <= 10% of their range (near-marubozu; strict zero-shadow marubozu is rare in crypto).
- S13-S2 — set by **Bulkowski**, strength factor: Both candles LONG (body >= 2x median body of prior 20 bars), as already in the old-test shape.
- **Excluded from the ML:**
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation: a follow-through candle closing lower; the closing-chapter test uses the next candle closing in..."

### S14 — Three Inside Down (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `S14-S1_flag`, `S14-S1_close_vs_open2`

- L1 — set by **Nison**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'uptrend / advance')`)
- S14-S1 — set by **Nison**, strength gate: C[i] < O[i-2]
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in t..."

### S15 — Three Outside Down (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `S15-S1_flag`, `S15-S1_range_pos`, `S15-S2_flag`, `S15-S2_trend50`, `S15-S3_flag`, `S15-S3_body_rel`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- S15-S1 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S15-S2 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- S15-S3 — set by **Bulkowski**, strength factor: Second (engulfing) candle LONG (body >= 2x median body of prior 20 bars).
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in t..."

### S16 — Bearish Mat Hold (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Nison**, strength gate: Prior downtrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C... (proxy: `L1 as stated, direction DOWN (coordinator proxy for 'decline in place')`)
- **Excluded from the ML:**
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Location: pattern high within 2% of the highest high of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in t..."
  - SPECIFIC (Nison): recorded untestable in the contract. "Candle two is a small real body that gaps down: the entire real body sits below the real body of candle one, ..."
  - S16-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### S17 — Dark Cloud Cover (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `S17-S1_flag`, `S17-S1_range_pos`, `S17-S2_flag`, `S17-S2_trend50`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend holds over BOTH the 5-bar window (C[i-1] vs C[i-6]) and the 10-bar window (C[i-1] vs C[i-11]), and the 10-bar move magnitude |C[i-1]-C[i-11]|/C[i... (proxy: `L1 as stated (coordinator proxy for 'upward price trend')`)
- L2 — set by **Nison**, strength factor: Volume of the completion candle exceeds the median volume of the prior 20 bars. (proxy: `L2 as stated (coordinator proxy for 'very heavy volume' on the second candle)`)
- S17-S1 — set by **Bulkowski**, strength factor: Pattern low sits within the lowest third of the prior 365-day high-low range.
- S17-S2 — set by **Bulkowski**, strength factor: C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)
- **Excluded from the ML:**
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Confirmation: a third bearish candle / follow-through on the next candle; Nison explicitly requires a second ..."

### A02 — Gravestone Doji (BEAR, down)

- Term columns (2): `L3_flag`, `L3_dist`

- L3 — set by **Nison**, strength factor: Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98. (proxy: `H[i] >= max(H[i-20..i-1]) * 0.98`)
- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "Gravestone doji candles that appear within a third of the yearly low perform best; candles taller than the me..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Gravestone doji candles that appear within a third of the yearly low perform best; candles taller than the me..."

### A04 — White Marubozu (BULL, up)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "White marubozu candles within a third of the yearly low perform best; patterns within a third of the yearly h..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "White marubozu candles within a third of the yearly low perform best; patterns within a third of the yearly h..."

### A05 — Black Marubozu (BEAR, down)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "Black marubozu candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.506-507)."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Black marubozu candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.506-507)."

### A06 — Falling Three Methods (CONT-BEAR, down)

- Term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A06-S1_flag`, `A06-S1_contain`, `A06-S1_close_vs_close4`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A06-S1 — set by **Bulkowski**, strength gate: H[k] < H[i-4] and L[k] > L[i-4] for each middle candle k; C[i] < C[i-4] (Bulkowski; the old test's stricter C[i] < L[i-4] already implies it)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A06-S2: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.

### A07 — Morning Doji Star (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A07-S2_flag`, `A07-S2_close_vs_mid`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A07-S2 — set by **Bulkowski**, strength gate: C[i] > midpoint of first candle's body
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The middle doji's body gaps below the prior candle's body, and the final white candle's body gaps above the d..."
  - A07-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### A08 — Evening Doji Star (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A08-S2_flag`, `A08-S2_close_vs_mid`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A08-S2 — set by **Bulkowski**, strength gate: C[i] < midpoint of first candle's body
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The middle doji's body gaps above the prior candle's body, and the final black candle's body gaps below the d..."
  - A08-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### A09 — Upside Tasuki Gap (CONT-BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A09-S2_flag`, `A09-S2_close_pos`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A09-S2 — set by **Bulkowski**, strength factor: O[i-2] < C[i] < C[i-1] (body terms, already in old test; textbook states it in shadow/gap terms)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The second white candle gaps higher, including a gap between the shadows of the first two candles (Bulkowski)."
  - A09-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### A10 — Downside Tasuki Gap (CONT-BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A10-S2_flag`, `A10-S2_close_pos`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A10-S2 — set by **Bulkowski**, strength factor: C[i-1] < C[i] < O[i-2] (body terms, already in old test; textbook states it in shadow/gap terms)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The second black candle gaps lower, with no shadow overlap between the first two candles (Bulkowski)."
  - A10-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### A11 — Homing Pigeon (BULL, up)

- Term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A11-S1_flag`, `A11-S1_body_rel`, `A11-S1_body_ratio`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A11-S1 — set by **Bulkowski**, strength factor: LONG(i-1) bearish; body(i) inside body(i-1) with B(i) <= 0.5x B(i-1)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "Homing pigeon candles that appear within a third of the yearly low perform best; select tall candles (Bulkows..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Reversals from homing pigeons occur on the right of an inverted and ascending scallop (Bulkowski trading tidb..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Homing pigeon candles that appear within a third of the yearly low perform best; select tall candles (Bulkows..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Reversals from homing pigeons occur on the right of an inverted and ascending scallop (Bulkowski trading tidb..."

### A12 — Two Crows (BEAR, down)

- Term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A12-S2_flag`, `A12-S2_close_vs_close1`, `A12-S2_close_vs_open2`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A12-S2 — set by **Bulkowski**, strength gate: C[i] < C[i-1] and C[i] > O[i-2] (already in old test; the open-inside-second-body leg is vacuous in crypto)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The second (black) candle has a body that gaps above the prior candle's body (Bulkowski)."
  - A12-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### A13 — Tower Bottom (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A13-S1_flag`, `A13-S1_close_spread`

- L1 — set by **Nison**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A13-S1 — set by **Nison**, strength factor: Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Nison): recorded untestable in the contract. "The final white candle rebuilds a large part of the drop — it closes back near the first black candle's open ..."
  - A13-S2: not implementable — No numeric threshold stated in sources checked; no rule invented.

### A14 — Tower Top (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A14-S1_flag`, `A14-S1_close_spread`

- L1 — set by **Nison**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A14-S1 — set by **Nison**, strength factor: Closes of the middle candles lie within 0.3x the first candle's range of each other (already in the old test; the textbook adds no fixed middle-candle count)
- **Excluded from the ML:**
  - L2 (Nison): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Nison): recorded untestable in the contract. "The final black candle erases most of the first candle's rise — it closes back near the first white candle's ..."
  - A14-S2: not implementable — No numeric threshold stated in sources checked; no rule invented.

### A15 — Advance Block (BEAR, down)

- Term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A15-S2_flag`, `A15-S2_body_ratio`, `A15-S2_shadow_ratio`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A15-S2 — set by **Bulkowski**, strength gate: Bodies strictly decreasing (B[i] < B[i-1] < B[i-2]) OR upper shadows lengthening (U[i] > U[i-1] > U[i-2]); the old test required both
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "For advance blocks that signal a reversal, look for them in an upward retracement of a downward price trend; ..."
  - A15-S1: not implementable — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "For advance blocks that signal a reversal, look for them in an upward retracement of a downward price trend; ..."

### A16 — Deliberation (Stalled) (BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "Deliberation candles within a third of the yearly low perform best; select tall candles; deliberations within..."
  - A16-S1: not implementable — Bundles exact legs (each candle closes higher than the previous) with 'opens near the second day's close', for which no threshold is stated; no single exact rule covers the whole condition.
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Deliberation candles within a third of the yearly low perform best; select tall candles; deliberations within..."

### A17 — Bearish Separating Lines (CONT-BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A17-S2_flag`, `A17-S2_body_rel_min`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A17-S2 — set by **Bulkowski**, strength gate: B[i-1] LONG and C[i-1] > O[i-1]; B[i] LONG and C[i] < O[i]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The two candles share a common opening price (Bulkowski; the bullish version's guidelines state the same leg ..."
  - A17-S1: not implementable — Vacuous in 24/7 crypto (open == prior close); no binding content as stated.

### A18 — Stick Sandwich (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A18-S1_flag`, `A18-S1_close_gap`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A18-S1 — set by **Bulkowski**, strength factor: Bearish, bullish, bearish with |C[i]-C[i-2]| <= 0.1x B[i-2]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): does not apply to this pattern. "Buy the stick sandwich as part of a downward retrace in an upward price trend (Bulkowski trading tidbit, p.71..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Buy the stick sandwich as part of a downward retrace in an upward price trend (Bulkowski trading tidbit, p.71..."

### A19 — Rising Window (CONT-BULL, up)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-... (proxy: `C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Strict gap: yesterday's high is below today's low, leaving a hole on the chart (Bulkowski). Candle colour is ..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's Risin..."
  - SPECIFIC (Bulkowski): separate test, not an in-main feature. "The window acts as support: as long as it stays open the side that created it controls the market; price retu..."
  - A19-S1: not implementable — Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule.
  - A19-S2: not implementable — Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule.
  - A19-S3: not implementable — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

### A20 — Falling Window (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Strict gap: the low of the first candle remains above the high of the next bar, leaving a hole on the chart (..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's windo..."
  - SPECIFIC (Bulkowski): separate test, not an in-main feature. "The window acts as resistance: as long as it stays open the side that created it controls the market; price r..."
  - A20-S1: not implementable — Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule.
  - A20-S2: not implementable — Strict gap untestable in 24/7 crypto; the adapted close-beyond-prior-high/low leg is already in the shape, not a new WITH rule.
  - A20-S3: not implementable — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

### A21 — Bullish Doji Star (BULL, up)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Nison): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The doji's real body gaps below the first (long black) candle's real body; shadows may overlap — the gap is b..."
  - A21-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - A21-S2: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.

### A22 — Thrusting Pattern (CONT-BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A22-S2_flag`, `A22-S2_close_vs_mid1`

- L1 — set by **Bulkowski**, strength gate: Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[... (proxy: `C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|`)
- A22-S2 — set by **Nison**, strength factor: C[i-1] < C[i] < midpoint of first candle's body
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): recorded untestable in the contract. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "The white candle opens below the prior low (gap-open leg) and closes near but below the midpoint of the black..."
  - SPECIFIC (Nison): does not apply to this pattern. "Nison qualifier: the thrusting pattern is bullish if it occurs in a rising market, or if it occurs twice with..."
  - A22-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - SPECIFIC (extra, Nison): dropped — beyond the checklist list (yearly tidbit / duplicate). "Nison qualifier: the thrusting pattern is bullish if it occurs in a rising market, or if it occurs twice with..."

### C01 — Breakaway (bullish) (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C01-S3_flag`, `C01-S3_drop`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C01-S3 — set by **Bulkowski**, strength factor: C[i-2] < C[i-3] (day 3, any colour, lower close) and C[i-1] < O[i-1] with C[i-1] < C[i-2] (day 4 black, lower close) — Bulkowski's guideline, which the contrac...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Fifth (tall white) candle closes within the gap between the bodies of the first two candles — Bulkowski: 'clo..."
  - SPECIFIC (Nison): recorded untestable in the contract. "First candle must not be short; the three middle candles may be short; final white candle should close within..."
  - C01-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C01-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### C02 — Breakaway (bearish) (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C02-S2_flag`, `C02-S2_rise`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C02-S2 — set by **Bulkowski**, strength factor: C[i-2] > O[i-2] with C[i-2] > C[i-3] and C[i-1] > O[i-1] with C[i-1] > C[i-2] (days 3 and 4 both white with higher closes) — Bulkowski's example, which the con...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Fifth (tall black) candle closes within the gap between the bodies of the first two candles (Bulkowski). Cont..."
  - C02-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### C03 — Ladder Top (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L2 — set by **Bulkowski**, strength factor: Volume of the completion candle must exceed the median volume of the prior 20 bars. (proxy: `Volume of the completion candle must exceed the median volume of the prior 20 bars.`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Fourth candle is a black candle with an upper shadow in Bulkowski's Ladder Bottom guideline (mirror: white ca..."
  - C03-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C03-S2: not implementable — Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.

### C04 — Unique Three River Bottom (BULL, up)

- Term columns (11): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C04-S1_flag`, `C04-S1_body_cov`, `C04-S1_low_gap`, `C04-S3_flag`, `C04-S3_low_margin`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C04-S1 — set by **Bulkowski**, strength gate: Body(i-1) inside body(i-2) and L[i-1] < L[i-2] (second candle's body rests inside the first body, its lower shadow below the first day's low)
- C04-S3 — set by **Nison**, strength factor: L[i] >= L[i-1] (third candle's low stays above the low of candle 2; the new bottom is not retested)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: unique three-river bottom candles within a third of the yearly low act as continuat..."
  - C04-S2: not implementable — Direct contradiction with the contracted shape (contract requires C[i] > C[i-1]; Bulkowski/Nison require the third candle to stay BELOW the second close); cannot be applied as a WITH rule — recorded as a discrepancy for the chapter.
  - C04-S4: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C05 — Three Stars in the South (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C05-S2_flag`, `C05-S2_marubozu_gap`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C05-S2 — set by **Bulkowski**, strength gate: O[i] = H[i] and C[i] = L[i] (small black marubozu: open is the high, close is the low) with H[i] <= H[i-1] and L[i] >= L[i-1] (inside the second day's range)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Nison): separate test, not an in-main feature. "Leavitt Brothers summary of Nison: 'As long as the low of the first candle is held, and a white candle on vol..."
  - C05-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C05-S3: not implementable — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

### C06 — Three Stars in the North (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - C06-S1: not implementable — No threshold stated for 'long upper shadow' / 'little or no lower shadow'; no rule invented.
  - C06-S2: not implementable — No threshold stated for 'almost no shadows'; no rule invented.
  - C06-S3: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.

### C07 — On-Neck Pattern (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Second candle opens below the first candle's low (Bulkowski via TA-Lib CDLONNECK: open < prior low). Contract..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: on-neck candles within a third of the yearly low perform best; on-neck continuation..."
  - C07-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C07-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C08 — In-Neck Pattern (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Second candle opens below the first (black) day's low (Bulkowski identification guidelines). Contract require..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: in-neck candles within a third of the yearly low perform best; trade in a falling p..."
  - C08-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C08-S2: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C08-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C09 — Bullish Harami Cross (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C09-S1_flag`, `C09-S1_range_ratio`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C09-S1 — set by **Bulkowski**, strength gate: H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range, shadows included — Bulkowski's test; the contract uses body-inside-body in...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: bullish harami cross candles within a third of the yearly low perform best; select ..."
  - C09-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C10 — Bearish Harami Cross (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C10-S1_flag`, `C10-S1_range_ratio`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C10-S1 — set by **Bulkowski**, strength gate: H[i] <= H[i-1] and L[i] >= L[i-1] (doji range inside the prior day's high-low range, shadows included — Bulkowski's test; the contract uses body-inside-body in...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: bearish harami cross candles within a third of the yearly low perform best; select ..."
  - C10-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C13 — Dumpling Top (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Nison): recorded untestable in the contract. "The dome must be small real bodies forming a convex (rounded) pattern; the pattern 'should have a downside wi..."
  - SPECIFIC (Nison): separate test, not an in-main feature. "If price climbs back through the gap, the signal is cancelled (synapsetrading.com summary of Nison/Morris)."
  - C13-S1: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C13-S2: not implementable — Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

### C14 — Frypan Bottom (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Nison): recorded untestable in the contract. "The base must be small real bodies forming a concave design, then a window to the upside opens (Nison). Contr..."
  - SPECIFIC (Nison): recorded untestable in the contract. "Nison's Exhibit 6.57: bullish confirmation came at candle 2 even though it missed being a window by 4 ticks, ..."
  - C14-S1: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C14-S2: not implementable — No numeric threshold stated in sources checked; no rule invented.

### C15 — Matching Low (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C15-S1_flag`, `C15-S1_body_rel`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C15-S1 — set by **Bulkowski**, strength gate: B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body' as translated in S01/S03/S06)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbit: trade the matching low as part of a downward retracement in an upward price trend —..."
  - C15-S2: not implementable — Equal-close leg already in the shape; the new content is a non-restriction (the low need not match) — no new OHLCV rule.
  - C15-S3: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.

### C16 — Matching High (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C16-S1_flag`, `C16-S1_body_rel`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C16-S1 — set by **Bulkowski**, strength gate: B[i-1] >= 2x median body of prior 20 bars (LONG; 'tall body') — the close-match leg is already in the shape
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Mirror of the Matching Low tidbit: best setup is an upward retracement in a downward primary trend (Bulkowski..."
  - C16-S2: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.

### C17 — Opening White Marubozu (BULL, up)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L3 (Nison): recorded untestable in the contract. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Candle must be tall — height is relative; compare with other recent candles to gauge whether it is 'tall' (Bu..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C18 — Closing White Marubozu (BULL, up)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C19 — Opening Black Marubozu (BEAR, down)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C20 — Closing Black Marubozu (BEAR, down)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Candle must be tall (Bulkowski). Contract uses B >= 0.9*R, not a tallness-vs-recent-candles test."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C21 — Upside Gap Three Methods (CONT-BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `C21-S2_flag`, `C21-S2_open_vs_low1`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- C21-S2 — set by **Bulkowski**, strength gate: O[i] > L[i-1] and L[i] < H[i-2] (Bulkowski's shadow fill test; the contract uses the stricter body test instead, see discrepancies)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Gap must exist between the two white candles INCLUDING between the shadows — the candles do not overlap (Bulk..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low act as reve..."
  - C21-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C21-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C22 — Downside Gap Three Methods (CONT-BEAR, down)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Gap must exist between the two black candles, shadows do not overlap (Bulkowski). Contract adapts to C[i-1] <..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly high act as rev..."
  - C22-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C22-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C23 — Bullish Tri-Star (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C23-S1_flag`, `C23-S1_body_gap`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C23-S1 — set by **Bulkowski**, strength factor: max(O[i-1],C[i-1]) < min(O[i-2],C[i-2]) and max(O[i-1],C[i-1]) < min(O[i],C[i]) (middle doji's body below the other two bodies)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly high tend to ac..."
  - C23-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C24 — Bearish Tri-Star (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C24-S1_flag`, `C24-S1_body_gap`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C24-S1 — set by **Bulkowski**, strength factor: min(O[i-1],C[i-1]) > max(O[i-2],C[i-2]) and min(O[i-1],C[i-1]) > max(O[i],C[i]) (middle doji's body above the other two bodies)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C24-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C25 — Bullish Side-by-Side White Lines (CONT-BULL, up)

- Term columns (4): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Last two candles should have bodies of similar size, open near the same price and above the top of the body o..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C25-S1: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C25-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C26 — Bearish Side-by-Side White Lines (CONT-BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `C26-S1_flag`, `C26-S1_close_vs_close2`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- C26-S1 — set by **Bulkowski**, strength gate: C[i-1] < C[i-2] and C[i] < C[i-2] (both white candles' closes remain below the black candle's body)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Gap-down leg: the two white candles sit below the black candle with a gap (Bulkowski configuration). Contract..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles with tall upper shadows perform best; select..."
  - C26-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C26-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C27 — Two Black Gapping Candles (CONT-BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `C27-S2_flag`, `C27-S2_high_drop`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- C27-S2 — set by **Bulkowski**, strength gate: H[i] < H[i-1]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C27-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C27-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C28 — Bearish Meeting Lines (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C28-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C28-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C30 — Long White Line (BULL, up)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Body at least three times taller than the average body height over the last 2 or 3 weeks, with shadows shorte..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C31 — Long Black Line (BEAR, down)

- No textbook checklist: **no term features**; feature set (b) is identical to (a).

- **Excluded from the ML:**
  - L1 (Bulkowski): recorded untestable in the contract. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11])..."
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): recorded untestable in the contract. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Body three times the average body height of recent candles, with shadows shorter than the body (Bulkowski). C..."
  - SPECIFIC (extra, Bulkowski): dropped — beyond the checklist list (yearly tidbit / duplicate). "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."

### C32 — Three Identical Crows (BEAR, down)

- Term columns (10): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`, `C32-S1_flag`, `C32-S1_shadow_max`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L2 — set by **Bulkowski**, strength factor: Volume of the completion candle must exceed the median volume of the prior 20 bars. (proxy: `Volume of the completion candle must exceed the median volume of the prior 20 bars.`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C32-S1 — set by **Bulkowski**, strength gate: U[k] = 0 (no upper shadow) with B[k] LONG and bearish for k = i-2, i-1, i (three opening black marubozu)
- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): in an uptrend expect a downward breakout but a quick..."
  - C32-S2: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C32-S3: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.

### C33 — White Hammer (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C33-S1_flag`, `C33-S1_body_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C33-S1 — set by **Bulkowski**, strength factor: C[i] > O[i]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): hammers within a third of the yearly low perform bes..."
  - C33-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C34 — Black Hammer (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C34-S1_flag`, `C34-S1_body_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength factor: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C34-S1 — set by **Nison**, strength factor: C[i] < O[i]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits as for the hammer generally: within a third of the yearly low perform best; within ..."
  - C34-S2: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C35 — White Inverted Hammer (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C35-S2_flag`, `C35-S2_body_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C35-S2 — set by **Nison**, strength factor: C[i] > O[i]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - C35-S1: not implementable — Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).

### C36 — Black Shooting Star (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C36-S2_flag`, `C36-S2_body_signed`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C36-S2 — set by **Bulkowski**, strength factor: C[i] < O[i]
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C36-S1: not implementable — No exact OHLCV rule stated in sources checked; no rule invented.
  - C36-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C37 — Bullish Engulfing — Long (BULL, up)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Avoid bullish engulfing candles that appear in a downward primary trend; trade them as a downward retrace in ..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C37-S1: not implementable — Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule.
  - C37-S2: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C37-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C38 — Bearish Engulfing — Long (BEAR, down)

- Term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Trade upward retracements in a downward price trend (Bulkowski, Encyclopedia of Candlestick Charts, p.313) — ..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C38-S1: not implementable — Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule.
  - C38-S2: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C38-S3: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C39 — Piercing Line — Deep (BULL, up)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C39-S1_flag`, `C39-S1_close_vs_close1`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (downtrend), AND the prior 10-bar... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02). (proxy: `Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02).`)
- C39-S1 — set by **Nison**, strength gate: C[i] >= C[first candle] + 0.75*B[first candle] (white candle closes at least 75% up the black body; the contract's deep variant — Bulkowski requires only above...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "White candle opens below the black candle's low (Bulkowski identification guidelines). Contract B04/C39 adapt..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Avoid trading piercing patterns when the primary trend is downward (Bulkowski, Encyclopedia of Candlestick Ch..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C39-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C39-S3: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C39-S4: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.

### C40 — Dark Cloud Cover — Deep (BEAR, down)

- Term columns (8): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `L3_flag`, `L3_dist`, `C40-S1_flag`, `C40-S1_close_vs_close1`

- L1 — set by **Bulkowski**, strength gate: Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction (uptrend), AND the prior 10-bar m... (proxy: `Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same dir...`)
- L3 — set by **Nison**, strength gate: Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98). (proxy: `Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98).`)
- C40-S1 — set by **Nison**, strength gate: C[i] <= C[first candle] - 0.75*B[first candle] (black candle closes at least 75% down the white body; the contract's deep variant — Bulkowski requires only bel...
- **Excluded from the ML:**
  - L2 (Bulkowski): recorded untestable in the contract. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L4 (Bulkowski): excluded — uses candle i+1 (separate L4 test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i]..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Black candle opens above the top of the white candle — above the prior high (Bulkowski). Contract S17/C40 ada..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Best setup: the pattern appears as an upward retrace of a downward primary trend, then breaks out downward an..."
  - SPECIFIC (Bulkowski): recorded untestable in the contract. "Bulkowski trading tidbits (performance only, not gates): candles within a third of the yearly low perform bes..."
  - C40-S2: not implementable — Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C40-S3: not implementable — Recorded as untestable in the slice (testable=untestable); no exact OHLCV rule stated.
  - C40-S4: not implementable — No pre-registered proxy for a yearly range on intraday timeframes; performance tidbit, not a gate.
