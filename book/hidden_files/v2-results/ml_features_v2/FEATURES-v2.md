# ML features v2.1 — NEW term features (re-run patterns)

Contract v2.1 (725 conditions); checklist v2.1. First-run (v1) feature lists live in `ml_features/FEATURES.md` and are NOT repeated in full here except as the retained v1 column list per pattern.

## Rules that apply to every re-run pattern

- **(b2) SHAPE + v1 TERMS + NEW v2.1 TERMS** — v1 shape features (18 `s_*` columns) + v1 term features (unchanged, retained verbatim) + one binary flag per NEW implementable in-main v2.1 condition NOT already in the v1 feature set, plus its underlying continuous value.
- **L4 confirmation is EXCLUDED from both sets** — it uses candle i+1; a separate test covers it.
- **NEUT patterns (A01, A03, C11, C12, C29) are EXCLUDED from the ML** — no direction to predict.
- **Yearly OR-pairs** (A04, C17, C18, C25, C28): both yearly flags are separate features; the ML learns the OR itself.
- **Variant patterns** (B02, B10, B13, B21, C33, C34, A16): only the direction-consistent yearly tidbit is a feature; the opposite-direction tidbit is a separate variant arm, NOT a feature.
- Continuous values are clipped to [-20, 20]; missing history reads as 0 with its flag at 0. Log-ratios use natural log.
- Three re-run patterns gained NO new implementable in-main v2.1 condition, so (b2) == (b) for them by construction and their first-run numbers are carried over: **A06, A18, B08** (see their sections).

### A02 — Gravestone Doji (BEAR, down)

- New v2.1 term columns (4): `A02-S1_flag`, `A02-S1_range_pos`, `A02-S2_flag`, `A02-S2_range_ratio`

- A02-S1 — set by **Bulkowski**, strength factor: `A02-S1_flag`, `A02-S1_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A02-S2 — set by **Bulkowski**, strength factor: `A02-S2_flag`, `A02-S2_range_ratio`. Rule: "R[i] > median(R[i-20..i-1])"

- Full (b2) term columns (6): v1 (2) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - L1 (Bulkowski): does not apply to this pattern. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-1"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### A04 — White Marubozu (BULL, up)

- New v2.1 term columns (6): `A04-S1_flag`, `A04-S1_range_pos`, `A04-S2_flag`, `A04-S2_range_pos_hi`, `A04-S3_flag`, `A04-S3_close_vs_ema`

- A04-S1 — set by **Bulkowski**, strength factor: `A04-S1_flag`, `A04-S1_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A04-S2 — set by **Bulkowski**, strength factor: `A04-S2_flag`, `A04-S2_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."
- A04-S3 — set by **Bulkowski**, strength factor: `A04-S3_flag`, `A04-S3_close_vs_ema`. Rule: "C[i] < EMA50 of closes (50-bar exponential moving average)"

- Full (b2) term columns (6): v1 (0) + new (6).
- Yearly OR-pair: A04-S1, A04-S2 are encoded as SEPARATE features (one flag + continuous value each); the ML learns the OR itself. They are NOT ANDed or ORed into one feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - L1 (Bulkowski): does not apply to this pattern. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-1"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A05 — Black Marubozu (BEAR, down)

- New v2.1 term columns (2): `A05-S1_flag`, `A05-S1_range_pos`

- A05-S1 — set by **Bulkowski**, strength factor: `A05-S1_flag`, `A05-S1_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (2): v1 (0) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - L1 (Bulkowski): does not apply to this pattern. "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-1"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."

### A06 — Falling Three Methods (CONT-BEAR, down)

- New v2.1 term columns (0): none — (b2) == (b) for this pattern.
- Retained v1 term columns (7): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A06-S1_flag`, `A06-S1_contain`, `A06-S1_close_vs_close4`

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A06-S2 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A07 — Morning Doji Star (BULL, up)

- New v2.1 term columns (4): `L2_flag`, `L2_vol_ratio`, `A07-S3_flag`, `A07-S3_range_pos_hi`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).
- A07-S3 — set by **Bulkowski**, strength factor: `A07-S3_flag`, `A07-S3_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (10): v1 (6) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A07-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A08 — Evening Doji Star (BEAR, down)

- New v2.1 term columns (2): `A08-S3_flag`, `A08-S3_range_pos`

- A08-S3 — set by **Bulkowski**, strength factor: `A08-S3_flag`, `A08-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (8): v1 (6) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A08-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."

### A09 — Upside Tasuki Gap (CONT-BULL, up)

- New v2.1 term columns (2): `A09-S3_flag`, `A09-S3_range_pos`

- A09-S3 — set by **Bulkowski**, strength factor: `A09-S3_flag`, `A09-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (8): v1 (6) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A09-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A10 — Downside Tasuki Gap (CONT-BEAR, down)

- New v2.1 term columns (4): `A10-S3_flag`, `A10-S3_range_pos`, `A10-S4_flag`, `A10-S4_window_pos`

- A10-S3 — set by **Bulkowski**, strength factor: `A10-S3_flag`, `A10-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A10-S4 — set by **Bulkowski**, strength factor: `A10-S4_flag`, `A10-S4_window_pos`. Rule: "C[i-1] < C[i-21] AND C[i-1] > C[i-31] (downtrend began 20-30 bars ago)"

- Full (b2) term columns (10): v1 (6) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A10-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - A10-S5 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A11 — Homing Pigeon (BULL, up)

- New v2.1 term columns (4): `A11-S2_flag`, `A11-S2_range_pos`, `A11-S3_flag`, `A11-S3_body_rel_min`

- A11-S2 — set by **Bulkowski**, strength factor: `A11-S2_flag`, `A11-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A11-S3 — set by **Bulkowski**, strength factor: `A11-S3_flag`, `A11-S3_body_rel_min`. Rule: "B[i-1] >= 2x median body of prior 20 bars (LONG; the tall mother candle)"

- Full (b2) term columns (11): v1 (7) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A11-S4 (Bulkowski): Chart-pattern context, not definable from OHLCV alone.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A12 — Two Crows (BEAR, down)

- New v2.1 term columns (6): `A12-S3_flag`, `A12-S3_range_pos`, `A12-S4_flag`, `A12-S4_range_ratio`, `A12-S5_flag`, `A12-S5_trend50`

- A12-S3 — set by **Bulkowski**, strength factor: `A12-S3_flag`, `A12-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A12-S4 — set by **Bulkowski**, strength factor: `A12-S4_flag`, `A12-S4_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- A12-S5 — set by **Bulkowski**, strength factor: `A12-S5_flag`, `A12-S5_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"

- Full (b2) term columns (13): v1 (7) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A12-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."

### A15 — Advance Block (BEAR, down)

- New v2.1 term columns (2): `A15-S3_flag`, `A15-S3_body_rel_min`

- A15-S3 — set by **Bulkowski**, strength factor: `A15-S3_flag`, `A15-S3_body_rel_min`. Rule: "B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the advancing candles)"

- Full (b2) term columns (9): v1 (7) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A15-S1 (Bulkowski): Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."

### A16 — Deliberation (Stalled) (BEAR, down)

- New v2.1 term columns (4): `A16-S2_flag`, `A16-S2_range_pos`, `A16-S3_flag`, `A16-S3_body_rel_min`

- A16-S2 — set by **Bulkowski**, strength factor: `A16-S2_flag`, `A16-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A16-S3 — set by **Bulkowski**, strength factor: `A16-S3_flag`, `A16-S3_body_rel_min`. Rule: "B[i-2], B[i-1] and B[i] >= 2x median body of prior 20 bars (LONG; the deliberation candles)"

- Full (b2) term columns (8): v1 (4) + new (4).
- Variant: A16-S4 is the opposite-direction yearly tidbit (variant arm 'bullish_deliberation_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A16-S1 (Bulkowski): Bundles exact legs (each candle closes higher than the previous) with 'opens near the second day's close', for which no threshold is stated; no single exact rule covers the whole condition.
  - A16-S4 (Bulkowski): opposite-direction tidbit — separate variant arm 'bullish_deliberation_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bullish_deliberation_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."

### A17 — Bearish Separating Lines (CONT-BEAR, down)

- New v2.1 term columns (2): `A17-S3_flag`, `A17-S3_range_pos`

- A17-S3 — set by **Bulkowski**, strength factor: `A17-S3_flag`, `A17-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (8): v1 (6) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."
  - A17-S1 (Bulkowski): Vacuous in 24/7 crypto (open == prior close); no binding content as stated.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### A18 — Stick Sandwich (BULL, up)

- New v2.1 term columns (0): none — (b2) == (b) for this pattern.
- Retained v1 term columns (6): `L1_flag`, `L1_mag_ratio`, `L1_move10_signed`, `L1_move5_signed`, `A18-S1_flag`, `A18-S1_close_gap`

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
  - A18-C6 SPECIFIC (Bulkowski): does not apply to this pattern. "Buy the stick sandwich as part of a downward retrace in an upward price trend (Bulkowski trading tidbit, p.716)."

### A21 — Bullish Doji Star (BULL, up)

- New v2.1 term columns (4): `A21-S3_flag`, `A21-S3_range_pos`, `A21-S4_flag`, `A21-S4_body_rel_min`

- A21-S3 — set by **Bulkowski**, strength factor: `A21-S3_flag`, `A21-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- A21-S4 — set by **Bulkowski**, strength factor: `A21-S4_flag`, `A21-S4_body_rel_min`. Rule: "B[i-1] >= 2x median body of prior 20 bars (LONG; the tall black first candle)"

- Full (b2) term columns (8): v1 (4) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
  - A21-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - A21-S2 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B01 — Bullish Engulfing (BULL, up)

- New v2.1 term columns (4): `B01-S3_flag`, `B01-S3_range_pos`, `B01-S4_flag`, `B01-S4_trend50`

- B01-S3 — set by **Bulkowski**, strength factor: `B01-S3_flag`, `B01-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B01-S4 — set by **Bulkowski**, strength factor: `B01-S4_flag`, `B01-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"

- Full (b2) term columns (14): v1 (10) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B01-S1 (Nison): No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

### B02 — Hammer (BULL, up)

- New v2.1 term columns (2): `B02-S2_flag`, `B02-S2_range_pos`

- B02-S2 — set by **Bulkowski**, strength factor: `B02-S2_flag`, `B02-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (10): v1 (8) + new (2).
- Variant: B02-S3 is the opposite-direction yearly tidbit (variant arm 'bearish_hammer_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Common trading practice): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B02-S3 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_hammer_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_hammer_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B03 — Morning Star (BULL, up)

- New v2.1 term columns (4): `B03-S3_flag`, `B03-S3_range_pos`, `B03-S4_flag`, `B03-S4_trend50`

- B03-S3 — set by **Bulkowski**, strength factor: `B03-S3_flag`, `B03-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B03-S4 — set by **Bulkowski**, strength factor: `B03-S4_flag`, `B03-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B03-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B04 — Piercing Line (BULL, up)

- New v2.1 term columns (6): `B04-S3_flag`, `B04-S3_range_pos`, `B04-S4_flag`, `B04-S4_trend50`, `B04-S5_flag`, `B04-S5_close_vs_open1`

- B04-S3 — set by **Bulkowski**, strength factor: `B04-S3_flag`, `B04-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B04-S4 — set by **Bulkowski**, strength factor: `B04-S4_flag`, `B04-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)"
- B04-S5 — set by **Bulkowski**, strength gate: `B04-S5_flag`, `B04-S5_close_vs_open1`. Rule: "C[i] < O[i-1]"

- Full (b2) term columns (14): v1 (8) + new (6).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B04-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B04-S2 (Nison): No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.

### B05 — Bullish Harami (BULL, up)

- New v2.1 term columns (6): `B05-S3_flag`, `B05-S3_range_pos`, `B05-S4_flag`, `B05-S4_trend50`, `B05-S5_flag`, `B05-S5_diff_max`

- B05-S3 — set by **Bulkowski**, strength factor: `B05-S3_flag`, `B05-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B05-S4 — set by **Bulkowski**, strength factor: `B05-S4_flag`, `B05-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"
- B05-S5 — set by **Bulkowski**, strength factor: `B05-S5_flag`, `B05-S5_diff_max`. Rule: "NOT (O[i]==O[i-1] AND C[i]==C[i-1])"

- Full (b2) term columns (14): v1 (8) + new (6).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B05-S1 (Nison): States a non-restriction (either colour counts); it removes a filter rather than adding an OHLCV rule, and the old test's stricter C[i]>O[i] is already in the shape.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B06 — Three White Soldiers (BULL, up)

- New v2.1 term columns (4): `L2_flag`, `L2_vol_ratio`, `B06-S3_flag`, `B06-S3_range_pos_hi`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).
- B06-S3 — set by **Bulkowski**, strength factor: `B06-S3_flag`, `B06-S3_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B06-S2 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.

### B07 — Inverted Hammer (BULL, up)

- New v2.1 term columns (4): `B07-S2_flag`, `B07-S2_up_ratio`, `B07-S3_flag`, `B07-S3_body_frac`

- B07-S2 — set by **Bulkowski**, strength factor: `B07-S2_flag`, `B07-S2_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"
- B07-S3 — set by **Bulkowski**, strength gate: `B07-S3_flag`, `B07-S3_body_frac`. Rule: "B[i] > 0.10 x R[i]"

- Full (b2) term columns (13): v1 (9) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B08 — Dragonfly Doji (BULL, up)

- New v2.1 term columns (0): none — (b2) == (b) for this pattern.
- Retained v1 term columns (4): `L2_flag`, `L2_vol_ratio`, `L3_flag`, `L3_dist`

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B08-S1 (Bulkowski): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L1 (Bulkowski): does not apply to this pattern. "Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i"

### B09 — Bullish Abandoned Baby (BULL, up)

- New v2.1 term columns (4): `B09-S3_flag`, `B09-S3_range_pos`, `B09-S4_flag`, `B09-S4_high_gap`

- B09-S3 — set by **Bulkowski**, strength factor: `B09-S3_flag`, `B09-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B09-S4 — set by **Bulkowski**, strength factor: `B09-S4_flag`, `B09-S4_high_gap`. Rule: "max(H[i-10..i-1]) == max(H[i-20..i-1]) (the 20-bar high occurred within the last 10 bars)"

- Full (b2) term columns (13): v1 (9) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B09-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B10 — Three Inside Up (BULL, up)

- New v2.1 term columns (6): `B10-S2_flag`, `B10-S2_range_pos`, `B10-S4_flag`, `B10-S4_trend50`, `B10-S5_flag`, `B10-S5_diff_max`

- B10-S2 — set by **Bulkowski**, strength factor: `B10-S2_flag`, `B10-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B10-S4 — set by **Bulkowski**, strength factor: `B10-S4_flag`, `B10-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"
- B10-S5 — set by **Bulkowski**, strength factor: `B10-S5_flag`, `B10-S5_diff_max`. Rule: "NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])"

- Full (b2) term columns (14): v1 (8) + new (6).
- Variant: B10-S3 is the opposite-direction yearly tidbit (variant arm 'bearish_three_inside_up_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B10-S3 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_three_inside_up_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_three_inside_up_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B11 — Three Outside Up (BULL, up)

- New v2.1 term columns (4): `B11-S2_flag`, `B11-S2_range_pos`, `B11-S3_flag`, `B11-S3_trend50`

- B11-S2 — set by **Bulkowski**, strength factor: `B11-S2_flag`, `B11-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B11-S3 — set by **Bulkowski**, strength factor: `B11-S3_flag`, `B11-S3_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"

- Full (b2) term columns (14): v1 (10) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

### B12 — Bullish Kicker (BULL, up)

- New v2.1 term columns (2): `B12-S3_flag`, `B12-S3_close_vs_ema`

- B12-S3 — set by **Bulkowski**, strength factor: `B12-S3_flag`, `B12-S3_close_vs_ema`. Rule: "C[i] < EMA50 of closes (50-bar exponential moving average)"

- Full (b2) term columns (8): v1 (6) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B12-S1 (Nison): No threshold stated for 'near-marubozu' (very small shadows); the unfilled-gap leg is a gap leg, impossible in 24/7 crypto.
  - B12-S2 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L3 (Nison): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B13 — Tweezer Bottom (BULL, up)

- New v2.1 term columns (2): `B13-S2_flag`, `B13-S2_range_pos`

- B13-S2 — set by **Bulkowski**, strength factor: `B13-S2_flag`, `B13-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (8): v1 (6) + new (2).
- Variant: B13-S3 is the opposite-direction yearly tidbit (variant arm 'bearish_tweezer_bottom_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B13-S1 (Nison): States what is NOT part of the definition; no positive OHLCV rule to apply.
  - B13-S3 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_tweezer_bottom_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_tweezer_bottom_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B14 — Rising Three Methods (CONT-BULL, up)

- New v2.1 term columns (10): `L2_flag`, `L2_vol_ratio`, `B14-S4_flag`, `B14-S4_trend50`, `B14-S5_flag`, `B14-S5_up_ratio`, `B14-S6_flag`, `B14-S6_body_signed_min`, `B14-S7_flag`, `B14-S7_vol_ratio_min`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).
- B14-S4 — set by **Bulkowski**, strength gate: `B14-S4_flag`, `B14-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)"
- B14-S5 — set by **Bulkowski**, strength factor: `B14-S5_flag`, `B14-S5_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"
- B14-S6 — set by **Bulkowski**, strength gate: `B14-S6_flag`, `B14-S6_body_signed_min`. Rule: "C[i-3]<O[i-3] AND C[i-1]<O[i-1] (days 2 and 4 black); day 3 any colour (no leg)"
- B14-S7 — set by **Bulkowski**, strength factor: `B14-S7_flag`, `B14-S7_vol_ratio_min`. Rule: "V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]"

- Full (b2) term columns (18): v1 (8) + new (10).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B14-S3 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L3 (Nison): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B16 — Mat Hold (bullish) (CONT-BULL, up)

- New v2.1 term columns (4): `B16-S4_flag`, `B16-S4_range_ratio`, `B16-S5_flag`, `B16-S5_close_diff`

- B16-S4 — set by **Bulkowski**, strength factor: `B16-S4_flag`, `B16-S4_range_ratio`. Rule: "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])"
- B16-S5 — set by **Bulkowski**, strength gate: `B16-S5_flag`, `B16-S5_close_diff`. Rule: "C[i-3] > C[i-4]"

- Full (b2) term columns (10): v1 (6) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B16-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B16-S3 (Nison): Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).
  - B16-S6 (Nison): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B17 — Bullish Separating Lines (CONT-BULL, up)

- New v2.1 term columns (2): `B17-S3_flag`, `B17-S3_range_pos_hi`

- B17-S3 — set by **Bulkowski**, strength factor: `B17-S3_flag`, `B17-S3_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (9): v1 (7) + new (2).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B17-S2 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B18 — Bullish Belt Hold (BULL, up)

- New v2.1 term columns (6): `B18-S2_flag`, `B18-S2_range_pos`, `B18-S3_flag`, `B18-S3_range_ratio`, `B18-S4_flag`, `B18-S4_up_ratio`

- B18-S2 — set by **Bulkowski**, strength factor: `B18-S2_flag`, `B18-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B18-S3 — set by **Bulkowski**, strength factor: `B18-S3_flag`, `B18-S3_range_ratio`. Rule: "R[i] > median(R[i-20..i-1])"
- B18-S4 — set by **Bulkowski**, strength factor: `B18-S4_flag`, `B18-S4_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B18-S1 (Nison): No binary threshold stated in sources checked (graded strength / qualitative wording only); no rule invented.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### B19 — Three-Line Strike (bullish) (CONT-BULL, up)

- New v2.1 term columns (2): `L2_flag`, `L2_vol_ratio`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).

- Full (b2) term columns (6): v1 (4) + new (2).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B19-S1 (Nison): Strike-open leg (opens at/above the third close) requires O[i] > C[i-1], impossible in 24/7 crypto; the close leg C[i] < O[i-3] is already in the old test.
  - B19-S2 (Nison): Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.
  - B19-S3 (Nison): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L3 (Nison): does not apply to this pattern. "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."

### B20 — Ladder Bottom (BULL, up)

- New v2.1 term columns (4): `L2_flag`, `L2_vol_ratio`, `B20-S4_flag`, `B20-S4_range_ratio`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).
- B20-S4 — set by **Bulkowski**, strength factor: `B20-S4_flag`, `B20-S4_range_ratio`. Rule: "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])"

- Full (b2) term columns (10): v1 (6) + new (4).

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B20-S1 (Nison): No exact OHLCV rule stated in sources checked; no rule invented.
  - B20-S2 (Nison): Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).
  - B20-S3 (Nison): Open-inside leg is vacuous in 24/7 crypto (open == prior close, always at the prior close); no other binary threshold stated for this condition.

### B21 — Meeting Lines (BULL, up)

- New v2.1 term columns (6): `B21-S3_flag`, `B21-S3_range_pos`, `B21-S5_flag`, `B21-S5_trend50`, `B21-S6_flag`, `B21-S6_body_frac`

- B21-S3 — set by **Bulkowski**, strength factor: `B21-S3_flag`, `B21-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- B21-S5 — set by **Bulkowski**, strength factor: `B21-S5_flag`, `B21-S5_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"
- B21-S6 — set by **Nison**, strength gate: `B21-S6_flag`, `B21-S6_body_frac`. Rule: "B[i] > 0.10 x R[i]"

- Full (b2) term columns (12): v1 (6) + new (6).
- Variant: B21-S4 is the opposite-direction yearly tidbit (variant arm 'bearish_meeting_lines_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Nison): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."
  - B21-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - B21-S2 (Nison): No exact OHLCV rule stated in sources checked; no rule invented.
  - B21-S4 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_meeting_lines_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_meeting_lines_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Nison): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."

### C04 — Unique Three River Bottom (BULL, up)

- New v2.1 term columns (6): `C04-S4_flag`, `C04-S4_range_pos`, `C04-S5_flag`, `C04-S5_body_rel_min`, `C04-S6_flag`, `C04-S6_trend50`

- C04-S4 — set by **Bulkowski**, strength factor: `C04-S4_flag`, `C04-S4_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C04-S5 — set by **Bulkowski**, strength factor: `C04-S5_flag`, `C04-S5_body_rel_min`. Rule: "B[i-2] >= 2x median body of prior 20 bars (LONG; the tall black first candle)"
- C04-S6 — set by **Bulkowski**, strength factor: `C04-S6_flag`, `C04-S6_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)"

- Full (b2) term columns (17): v1 (11) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C04-S2 (Bulkowski): Direct contradiction with the contracted shape (contract requires C[i] > C[i-1]; Bulkowski/Nison require the third candle to stay BELOW the second close); cannot be applied as a WITH rule — recorded as a discrepancy for the chapter.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C07 — On-Neck Pattern (CONT-BEAR, down)

- New v2.1 term columns (2): `C07-S2_flag`, `C07-S2_range_pos`

- C07-S2 — set by **Bulkowski**, strength factor: `C07-S2_flag`, `C07-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (6): v1 (4) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C07-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C08 — In-Neck Pattern (CONT-BEAR, down)

- New v2.1 term columns (4): `C08-S3_flag`, `C08-S3_range_pos`, `C08-S4_flag`, `C08-S4_trend50`

- C08-S3 — set by **Bulkowski**, strength factor: `C08-S3_flag`, `C08-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C08-S4 — set by **Bulkowski**, strength factor: `C08-S4_flag`, `C08-S4_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)"

- Full (b2) term columns (8): v1 (4) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C08-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - C08-S2 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C09 — Bullish Harami Cross (BULL, up)

- New v2.1 term columns (4): `C09-S2_flag`, `C09-S2_range_pos`, `C09-S3_flag`, `C09-S3_body_rel_min`

- C09-S2 — set by **Bulkowski**, strength factor: `C09-S2_flag`, `C09-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C09-S3 — set by **Bulkowski**, strength factor: `C09-S3_flag`, `C09-S3_body_rel_min`. Rule: "B[i-1] >= 2x median body of prior 20 bars (LONG)"

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C10 — Bearish Harami Cross (BEAR, down)

- New v2.1 term columns (4): `C10-S2_flag`, `C10-S2_range_pos`, `C10-S3_flag`, `C10-S3_body_rel_min`

- C10-S2 — set by **Bulkowski**, strength factor: `C10-S2_flag`, `C10-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C10-S3 — set by **Bulkowski**, strength factor: `C10-S3_flag`, `C10-S3_body_rel_min`. Rule: "B[i-1] >= 2x median body of prior 20 bars (LONG)"

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C15 — Matching Low (BULL, up)

- New v2.1 term columns (4): `C15-S3_flag`, `C15-S3_trend50`, `C15-S4_flag`, `C15-S4_range_pos`

- C15-S3 — set by **Bulkowski**, strength factor: `C15-S3_flag`, `C15-S3_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"
- C15-S4 — set by **Bulkowski**, strength factor: `C15-S4_flag`, `C15-S4_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C15-S2 (Bulkowski): Equal-close leg already in the shape; the new content is a non-restriction (the low need not match) — no new OHLCV rule.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C16 — Matching High (BEAR, down)

- New v2.1 term columns (2): `C16-S2_flag`, `C16-S2_trend50`

- C16-S2 — set by **Bulkowski**, strength factor: `C16-S2_flag`, `C16-S2_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"

- Full (b2) term columns (10): v1 (8) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C17 — Opening White Marubozu (BULL, up)

- New v2.1 term columns (6): `L2_flag`, `L2_vol_ratio`, `C17-S2_flag`, `C17-S2_range_pos`, `C17-S3_flag`, `C17-S3_range_pos_hi`

- L2 — set by **Bulkowski**, strength factor: `L2_flag`, `L2_vol_ratio` (volume of the completion candle vs the median volume of the prior 20 bars).
- C17-S2 — set by **Bulkowski**, strength factor: `C17-S2_flag`, `C17-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C17-S3 — set by **Bulkowski**, strength factor: `C17-S3_flag`, `C17-S3_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (6): v1 (0) + new (6).
- Yearly OR-pair: C17-S2, C17-S3 are encoded as SEPARATE features (one flag + continuous value each); the ML learns the OR itself. They are NOT ANDed or ORed into one feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C17-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L3 (Nison): does not apply to this pattern. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."

### C18 — Closing White Marubozu (BULL, up)

- New v2.1 term columns (6): `C18-S2_flag`, `C18-S2_range_pos`, `C18-S3_flag`, `C18-S3_range_ratio`, `C18-S4_flag`, `C18-S4_range_pos_hi`

- C18-S2 — set by **Bulkowski**, strength factor: `C18-S2_flag`, `C18-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C18-S3 — set by **Bulkowski**, strength factor: `C18-S3_flag`, `C18-S3_range_ratio`. Rule: "R[i] > median(R[i-20..i-1])"
- C18-S4 — set by **Bulkowski**, strength factor: `C18-S4_flag`, `C18-S4_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (6): v1 (0) + new (6).
- Yearly OR-pair: C18-S2, C18-S4 are encoded as SEPARATE features (one flag + continuous value each); the ML learns the OR itself. They are NOT ANDed or ORed into one feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C18-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."

### C19 — Opening Black Marubozu (BEAR, down)

- New v2.1 term columns (4): `C19-S2_flag`, `C19-S2_range_pos`, `C19-S3_flag`, `C19-S3_close_vs_ema`

- C19-S2 — set by **Bulkowski**, strength factor: `C19-S2_flag`, `C19-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C19-S3 — set by **Bulkowski**, strength factor: `C19-S3_flag`, `C19-S3_close_vs_ema`. Rule: "C[i] < EMA50 of closes (50-bar exponential moving average)"

- Full (b2) term columns (4): v1 (0) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C19-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C20 — Closing Black Marubozu (BEAR, down)

- New v2.1 term columns (4): `C20-S2_flag`, `C20-S2_range_pos`, `C20-S3_flag`, `C20-S3_up_ratio`

- C20-S2 — set by **Bulkowski**, strength factor: `C20-S2_flag`, `C20-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C20-S3 — set by **Bulkowski**, strength factor: `C20-S3_flag`, `C20-S3_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"

- Full (b2) term columns (4): v1 (0) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C20-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C21 — Upside Gap Three Methods (CONT-BULL, up)

- New v2.1 term columns (4): `C21-S3_flag`, `C21-S3_range_pos`, `C21-S4_flag`, `C21-S4_body_rel_min`

- C21-S3 — set by **Bulkowski**, strength factor: `C21-S3_flag`, `C21-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C21-S4 — set by **Bulkowski**, strength factor: `C21-S4_flag`, `C21-S4_body_rel_min`. Rule: "B[i-2] and B[i-1] >= 2x median body of prior 20 bars (LONG; the two tall white candles)"

- Full (b2) term columns (10): v1 (6) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C21-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."

### C23 — Bullish Tri-Star (BULL, up)

- New v2.1 term columns (6): `C23-S2_flag`, `C23-S2_range_pos_hi`, `C23-S3_flag`, `C23-S3_range_ratio`, `C23-S4_flag`, `C23-S4_trend50`

- C23-S2 — set by **Bulkowski**, strength factor: `C23-S2_flag`, `C23-S2_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."
- C23-S3 — set by **Bulkowski**, strength factor: `C23-S3_flag`, `C23-S3_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- C23-S4 — set by **Bulkowski**, strength factor: `C23-S4_flag`, `C23-S4_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"

- Full (b2) term columns (14): v1 (8) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C24 — Bearish Tri-Star (BEAR, down)

- New v2.1 term columns (6): `C24-S2_flag`, `C24-S2_range_pos`, `C24-S3_flag`, `C24-S3_range_ratio`, `C24-S4_flag`, `C24-S4_trend50`

- C24-S2 — set by **Bulkowski**, strength factor: `C24-S2_flag`, `C24-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C24-S3 — set by **Bulkowski**, strength factor: `C24-S3_flag`, `C24-S3_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- C24-S4 — set by **Bulkowski**, strength factor: `C24-S4_flag`, `C24-S4_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"

- Full (b2) term columns (14): v1 (8) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C25 — Bullish Side-by-Side White Lines (CONT-BULL, up)

- New v2.1 term columns (6): `C25-S2_flag`, `C25-S2_range_pos`, `C25-S3_flag`, `C25-S3_range_ratio`, `C25-S4_flag`, `C25-S4_range_pos_hi`

- C25-S2 — set by **Bulkowski**, strength factor: `C25-S2_flag`, `C25-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C25-S3 — set by **Bulkowski**, strength factor: `C25-S3_flag`, `C25-S3_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- C25-S4 — set by **Bulkowski**, strength factor: `C25-S4_flag`, `C25-S4_range_pos_hi`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range."

- Full (b2) term columns (10): v1 (4) + new (6).
- Yearly OR-pair: C25-S2, C25-S4 are encoded as SEPARATE features (one flag + continuous value each); the ML learns the OR itself. They are NOT ANDed or ORed into one feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C25-S1 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."

### C26 — Bearish Side-by-Side White Lines (CONT-BEAR, down)

- New v2.1 term columns (6): `C26-S3_flag`, `C26-S3_up_ratio`, `C26-S4_flag`, `C26-S4_range_ratio`, `C26-S5_flag`, `C26-S5_range_pos`

- C26-S3 — set by **Bulkowski**, strength factor: `C26-S3_flag`, `C26-S3_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"
- C26-S4 — set by **Bulkowski**, strength factor: `C26-S4_flag`, `C26-S4_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- C26-S5 — set by **Bulkowski**, strength factor: `C26-S5_flag`, `C26-S5_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C26-S2 (Bulkowski): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C27 — Two Black Gapping Candles (CONT-BEAR, down)

- New v2.1 term columns (6): `C27-S3_flag`, `C27-S3_range_pos`, `C27-S4_flag`, `C27-S4_range_ratio`, `C27-S5_flag`, `C27-S5_trend50`

- C27-S3 — set by **Bulkowski**, strength factor: `C27-S3_flag`, `C27-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C27-S4 — set by **Bulkowski**, strength factor: `C27-S4_flag`, `C27-S4_range_ratio`. Rule: "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])"
- C27-S5 — set by **Bulkowski**, strength factor: `C27-S5_flag`, `C27-S5_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form)"

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C27-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C28 — Bearish Meeting Lines (BEAR, down)

- New v2.1 term columns (5): `C28-S2_flag`, `C28-S2_range_pos`, `C28-S3_flag`, `C28-S3_range_pos_hi`, `C28-S3_trend50`

- C28-S2 — set by **Bulkowski**, strength factor: `C28-S2_flag`, `C28-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C28-S3 — set by **Bulkowski**, strength factor: `C28-S3_flag`, `C28-S3_range_pos_hi`, `C28-S3_trend50`. Rule: "Pattern high sits within the highest third of the prior 365-day high-low range AND C[i-1] < C[i-51] (bear-market regime, 50-bar trend down)"

- Full (b2) term columns (11): v1 (6) + new (5).
- Yearly OR-pair: C28-S2, C28-S3 are encoded as SEPARATE features (one flag + continuous value each); the ML learns the OR itself. They are NOT ANDed or ORed into one feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C28-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - C28-S4 (Bulkowski): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C30 — Long White Line (BULL, up)

- New v2.1 term columns (6): `C30-S2_flag`, `C30-S2_range_pos`, `C30-S3_flag`, `C30-S3_range_ratio`, `C30-S4_flag`, `C30-S4_close_vs_ema`

- C30-S2 — set by **Bulkowski**, strength factor: `C30-S2_flag`, `C30-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C30-S3 — set by **Bulkowski**, strength factor: `C30-S3_flag`, `C30-S3_range_ratio`. Rule: "R[i] > median(R[i-20..i-1])"
- C30-S4 — set by **Bulkowski**, strength factor: `C30-S4_flag`, `C30-S4_close_vs_ema`. Rule: "C[i] < EMA50 of closes (50-bar exponential moving average)"

- Full (b2) term columns (6): v1 (0) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C30-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern low within 2% of the lowest low of the prior 20 bars (L[i] <= min(L[i-20..i-1]) * 1.02)."

### C31 — Long Black Line (BEAR, down)

- New v2.1 term columns (2): `C31-S2_flag`, `C31-S2_range_pos`

- C31-S2 — set by **Bulkowski**, strength factor: `C31-S2_flag`, `C31-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (2): v1 (0) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C31-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - C31-S3 (Bulkowski): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L1 (Bulkowski): does not apply to this pattern. "Prior trend must hold over BOTH the 5-bar window (C[i-1] vs C[i-6]) AND the 10-bar window (C[i-1] vs C[i-11]), same direction, AND the prior 10-bar move magnitu"
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."
  - L3 (Nison): does not apply to this pattern. "Pattern high within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### C32 — Three Identical Crows (BEAR, down)

- New v2.1 term columns (2): `C32-S3_flag`, `C32-S3_close_vs_ema`

- C32-S3 — set by **Bulkowski**, strength factor: `C32-S3_flag`, `C32-S3_close_vs_ema`. Rule: "C[i] < EMA50 of closes (50-bar exponential moving average)"

- Full (b2) term columns (12): v1 (10) + new (2).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C32-S2 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - C32-S4 (Bulkowski): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.

### C33 — White Hammer (BULL, up)

- New v2.1 term columns (2): `C33-S2_flag`, `C33-S2_range_pos`

- C33-S2 — set by **Bulkowski**, strength factor: `C33-S2_flag`, `C33-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (10): v1 (8) + new (2).
- Variant: C33-S3 is the opposite-direction yearly tidbit (variant arm 'bearish_white_hammer_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C33-S3 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_white_hammer_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_white_hammer_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C34 — Black Hammer (BULL, up)

- New v2.1 term columns (2): `C34-S2_flag`, `C34-S2_range_pos`

- C34-S2 — set by **Bulkowski**, strength factor: `C34-S2_flag`, `C34-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (10): v1 (8) + new (2).
- Variant: C34-S3 is the opposite-direction yearly tidbit (variant arm 'bearish_black_hammer_at_high'), NOT a feature. Only the direction-consistent yearly tidbit is a feature.

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C34-S3 (Bulkowski): opposite-direction tidbit — separate variant arm 'bearish_black_hammer_at_high', NOT a feature. v2.1: opposite-direction tidbit — moved to variant arm 'bearish_black_hammer_at_high' (see contract variant_arms); not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C35 — White Inverted Hammer (BULL, up)

- New v2.1 term columns (4): `C35-S3_flag`, `C35-S3_up_ratio`, `C35-S4_flag`, `C35-S4_body_frac`

- C35-S3 — set by **Bulkowski**, strength factor: `C35-S3_flag`, `C35-S3_up_ratio`. Rule: "U[i] > median upper shadow of prior 20 bars"
- C35-S4 — set by **Bulkowski**, strength gate: `C35-S4_flag`, `C35-S4_body_frac`. Rule: "B[i] > 0.10 x R[i]"

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C35-S1 (Bulkowski): Requires an open strictly above/below the prior close, impossible in 24/7 crypto (open == prior close).
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C36 — Black Shooting Star (BEAR, down)

- New v2.1 term columns (4): `C36-S3_flag`, `C36-S3_range_pos`, `C36-S4_flag`, `C36-S4_trend50`

- C36-S3 — set by **Bulkowski**, strength factor: `C36-S3_flag`, `C36-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C36-S4 — set by **Bulkowski**, strength factor: `C36-S4_flag`, `C36-S4_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C36-S1 (Bulkowski): No exact OHLCV rule stated in sources checked; no rule invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C37 — Bullish Engulfing — Long (BULL, up)

- New v2.1 term columns (6): `C37-S2_flag`, `C37-S2_trend50`, `C37-S3_flag`, `C37-S3_range_pos`, `C37-S4_flag`, `C37-S4_body_rel_min`

- C37-S2 — set by **Bulkowski**, strength factor: `C37-S2_flag`, `C37-S2_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form) while the 10-bar trend is down (L1 down leg)"
- C37-S3 — set by **Bulkowski**, strength factor: `C37-S3_flag`, `C37-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C37-S4 — set by **Bulkowski**, strength factor: `C37-S4_flag`, `C37-S4_body_rel_min`. Rule: "B[i] >= 2x median body of prior 20 bars (LONG)"

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C37-S1 (Bulkowski): Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C38 — Bearish Engulfing — Long (BEAR, down)

- New v2.1 term columns (6): `C38-S2_flag`, `C38-S2_trend50`, `C38-S3_flag`, `C38-S3_range_pos`, `C38-S4_flag`, `C38-S4_body_rel_min`

- C38-S2 — set by **Bulkowski**, strength factor: `C38-S2_flag`, `C38-S2_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"
- C38-S3 — set by **Bulkowski**, strength factor: `C38-S3_flag`, `C38-S3_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C38-S4 — set by **Bulkowski**, strength factor: `C38-S4_flag`, `C38-S4_body_rel_min`. Rule: "B[i] >= 2x median body of prior 20 bars (LONG)"

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C38-S1 (Bulkowski): Duplicates L1 (prior-trend guideline); the trend rule is already carried in with_layers, not as a separate SPECIFIC rule.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C39 — Piercing Line — Deep (BULL, up)

- New v2.1 term columns (6): `C39-S3_flag`, `C39-S3_trend50`, `C39-S4_flag`, `C39-S4_range_pos`, `C39-S5_flag`, `C39-S5_body_rel_min`

- C39-S3 — set by **Bulkowski**, strength factor: `C39-S3_flag`, `C39-S3_trend50`. Rule: "C[i-1] > C[i-51] (50-bar trend up, L1 close-to-close form)"
- C39-S4 — set by **Bulkowski**, strength factor: `C39-S4_flag`, `C39-S4_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- C39-S5 — set by **Bulkowski**, strength factor: `C39-S5_flag`, `C39-S5_body_rel_min`. Rule: "B[i] >= 2x median body of prior 20 bars (LONG)"

- Full (b2) term columns (14): v1 (8) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] > C[i])."
  - C39-S2 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### C40 — Dark Cloud Cover — Deep (BEAR, down)

- New v2.1 term columns (4): `C40-S3_flag`, `C40-S3_trend50`, `C40-S4_flag`, `C40-S4_range_pos`

- C40-S3 — set by **Bulkowski**, strength factor: `C40-S3_flag`, `C40-S3_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"
- C40-S4 — set by **Bulkowski**, strength factor: `C40-S4_flag`, `C40-S4_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."

- Full (b2) term columns (12): v1 (8) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Next candle after completion (i+1) closes in the pattern direction beyond the completion close (C[i+1] < C[i])."
  - C40-S2 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle must exceed the median volume of the prior 20 bars."

### S14 — Three Inside Down (BEAR, down)

- New v2.1 term columns (6): `S14-S2_flag`, `S14-S2_range_pos`, `S14-S3_flag`, `S14-S3_body_rel_min`, `S14-S4_flag`, `S14-S4_trend50`

- S14-S2 — set by **Bulkowski**, strength factor: `S14-S2_flag`, `S14-S2_range_pos`. Rule: "Pattern low sits within the lowest third of the prior 365-day high-low range."
- S14-S3 — set by **Bulkowski**, strength factor: `S14-S3_flag`, `S14-S3_body_rel_min`. Rule: "B[i-2] >= 2x median body of prior 20 bars (LONG; the tall white first candle)"
- S14-S4 — set by **Bulkowski**, strength factor: `S14-S4_flag`, `S14-S4_trend50`. Rule: "C[i-1] < C[i-51] (50-bar trend down, L1 close-to-close form) while the 10-bar trend is up (L1 up leg)"

- Full (b2) term columns (12): v1 (6) + new (6).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in the pattern direction beyond the completion close."
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Pattern high sits within 2% of the highest high of the prior 20 bars (H[i] >= max(H[i-20..i-1]) * 0.98)."

### S16 — Bearish Mat Hold (CONT-BEAR, down)

- New v2.1 term columns (4): `S16-S2_flag`, `S16-S2_range_ratio`, `S16-S3_flag`, `S16-S3_close_diff`

- S16-S2 — set by **Bulkowski**, strength factor: `S16-S2_flag`, `S16-S2_range_ratio`. Rule: "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])"
- S16-S3 — set by **Bulkowski**, strength gate: `S16-S3_flag`, `S16-S3_close_diff`. Rule: "C[i-3] < C[i-4]"

- Full (b2) term columns (8): v1 (4) + new (4).

- **Excluded from the ML:**
  - L4 (Bulkowski): excluded — uses candle i+1 (separate confirmation test). "Confirmation by a further candle after completion; the closing-chapter test uses the next candle closing in the pattern direction beyond the completion close."
  - S16-S1 (Nison): Gap/open leg structurally impossible in 24/7 crypto (open == prior close); no proxy invented.
  - S16-S4 (Nison): Uses candle i+1 or later candles (separate confirmation/resolution test); not a rule on candles <= i.
  - L2 (Bulkowski): does not apply to this pattern. "Volume of the completion candle exceeds the median volume of the prior 20 bars."
  - L3 (Bulkowski): does not apply to this pattern. "Location: pattern high within 2% of the highest high of the prior 20 bars."
