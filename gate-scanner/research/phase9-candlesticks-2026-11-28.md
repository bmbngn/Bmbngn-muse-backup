# Phase 9 — 60 candlestick patterns on real data

**Verdict: no pattern survives all 8 cuts. Not one of the 60 patterns
predicts direction above a coin flip on our data — not the 38 from Groww,
not the 22 most-cited additions. The famous names are coin flips at the
timeframe with the most data (15m), and every cell that looks strong is
contradicted by the same pattern measured at another timeframe, by its
per-coin breakdown, or by its own split-sample.**

## Method (fixed before running)

- **Patterns:** 38 from Groww (`groww.in/blog/candlestick-patterns`, fetched
  2026-11-28) + 22 most-cited additions (Nison/Bulkowski canon). Detection
  rules fixed in writing in `phase9/definitions.md` (body/wick ratios,
  `LONG` = body >= 2x median of prior 20 bodies, `SMALL` = body <= range/3,
  doji = body <= 10% of range, trend = close[i-1] vs close[i-6] exactly as
  the 2026-11-26 reversal census).
- **Data:** Binance klines, 24 coins, Sep 2024–Nov 2026. 15m: 1,847,232 bars
  (15m worker used a Sep-16 start to reproduce the census window exactly);
  1h: 470,448 bars; 4h: 117,612 bars; 12h: 39,120 bars resampled from 1h
  (aligned 00:00/12:00 UTC, zero bars trimmed).
- **Outcome (pre-registered):** primary = sign of return over the NEXT 4
  BARS on the pattern's timeframe; secondary = next 1 bar. Positive =
  the move the pattern's own definition predicts (bullish -> up, bearish
  -> down, continuation -> trend direction; doji/spinning top report P(up)
  and P(down) separately). Every cell is judged against the base rate
  (unconditional P(up) on that timeframe/scope).
- **Rules:** n>=100 to claim a rate; split-sample first-70%/last-30% for
  anything >= +5pp; no lookahead; no scanner changes.
- **Base rates (global, P(up) 4-bar):** 15m 49.41%, 1h 48.99%, 4h 48.46%,
  12h 47.44%. (Bearish patterns compare against P(down) = 1 - P(up).)

## The 60x8 table — GLOBAL scope (pooled across all 24 coins)

`pos` = positive rate over the next 4 bars. `diff` = pos − base rate, in
percentage points. `n` = occurrences. Cells with n<100 carry no rate claim
(the pos is shown for completeness but the diff is not claimable).

| ID | Pattern | Class | 15m n | 15m pos | 15m diff | 1h n | 1h pos | 1h diff | 4h n | 4h pos | 4h diff | 12h n | 12h pos | 12h diff |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | Bullish Engulfing | BULL | 126109 | 0.479 | -1.55 | 35973 | 0.479 | -1.07 | 9619 | 0.475 | -0.92 | 3143 | 0.456 | -1.84 |
| B02 | Hammer | BULL | 56722 | 0.502 | +0.83 | 13325 | 0.491 | +0.12 | 3286 | 0.495 | +1.08 | 1123 | 0.525 | +5.03 |
| B03 | Morning Star | BULL | 58470 | 0.481 | -1.31 | 17118 | 0.479 | -1.06 | 4528 | 0.483 | -0.12 | 1651 | 0.484 | +1.00 |
| B04 | Piercing Line | BULL | 35232 | 0.495 | +0.14 | 8757 | 0.520 | +3.03 | 2080 | 0.502 | +1.71 | 618 | 0.509 | +3.45 |
| B05 | Bullish Harami | BULL | 18042 | 0.514 | +2.00 | 4986 | 0.500 | +0.98 | 1107 | 0.509 | +2.45 | 468 | 0.519 | +4.49 |
| B06 | Three White Soldiers | BULL | 161 | 0.405 | -8.89 | 32 | 0.581 | +9.08 | 4 | 0.500 | +1.54 | 2 | 0.500 | +2.56 |
| B07 | Inverted Hammer | BULL | 52271 | 0.510 | +1.62 | 11900 | 0.509 | +1.90 | 2507 | 0.482 | -0.22 | 908 | 0.464 | -1.06 |
| B08 | Dragonfly Doji | BULL | 11977 | 0.483 | -1.10 | 1709 | 0.492 | +0.25 | 348 | 0.451 | -3.37 | 112 | 0.580 | +10.59 |
| B09 | Bullish Abandoned Baby | BULL | 29 | — | — | 1 | 1.000 | +51.01 | 0 | — | — | 0 | — | — |
| B10 | Three Inside Up | BULL | 7885 | 0.488 | -0.60 | 2071 | 0.513 | +2.34 | 452 | 0.448 | -3.67 | 136 | 0.452 | -2.26 |
| B11 | Three Outside Up | BULL | 19418 | 0.479 | -1.54 | 5484 | 0.474 | -1.57 | 1619 | 0.466 | -1.91 | 548 | 0.508 | +3.39 |
| B12 | Bullish Kicker | BULL | 10318 | 0.489 | -0.51 | 2698 | 0.520 | +3.03 | 686 | 0.469 | -1.55 | 187 | 0.465 | -0.92 |
| B13 | Tweezer Bottom | BULL | 81658 | 0.497 | +0.28 | 22369 | 0.498 | +0.82 | 5801 | 0.496 | +1.11 | 1771 | 0.512 | +3.75 |
| B14 | Rising Three Methods | CONT-BULL | 3 | — | — | 1 | 0.000 | -48.99 | 0 | — | — | 0 | — | — |
| B15 | Concealing Baby Swallow | BULL | 142 | 0.550 | +5.59 | 37 | 0.364 | -12.62 | 8 | 0.750 | +26.54 | 0 | — | — |
| B16 | Mat Hold (bullish) | CONT-BULL | 26 | — | — | 9 | 0.500 | +1.01 | 0 | — | — | 3 | — | — |
| B17 | Bullish Separating Lines | CONT-BULL | 72867 | 0.469 | -2.48 | 20519 | 0.475 | -1.53 | 5372 | 0.459 | -2.57 | 1733 | 0.444 | -3.07 |
| B18 | Bullish Belt Hold | BULL | 27114 | 0.474 | -2.06 | 4986 | 0.493 | +0.33 | 1068 | 0.469 | -1.52 | 271 | 0.504 | +2.93 |
| B19 | Three-Line Strike (bullish) | CONT-BULL | 16 | — | — | 0 | — | — | 2 | 0.500 | +1.54 | 0 | — | — |
| B20 | Ladder Bottom | BULL | 447 | 0.434 | -6.06 | 81 | 0.457 | -3.31 | 21 | 0.524 | +3.92 | 10 | — | — |
| B21 | Meeting Lines | BULL | 101 | 0.393 | -10.13 | 9 | 0.444 | -4.54 | 2 | 0.500 | +1.54 | 0 | — | — |
| S01 | Bearish Engulfing | BEAR | 124494 | 0.489 | -1.66 | 37621 | 0.495 | -1.52 | 10204 | 0.495 | -2.08 | 3618 | 0.535 | +0.93 |
| S02 | Bearish Belt Hold | BEAR | 26589 | 0.490 | -1.57 | 4530 | 0.501 | -0.94 | 942 | 0.472 | -4.32 | 255 | 0.698 | +17.25 |
| S03 | Three Black Crows | BEAR | 163 | 0.445 | -6.07 | 29 | 0.345 | -16.53 | 5 | 0.600 | +8.46 | 3 | 0.667 | +14.11 |
| S04 | Bearish Three-Line Strike | CONT-BEAR | 11 | — | — | 7 | 0.000 | -51.01 | 0 | — | — | 0 | — | — |
| S05 | Hanging Man | BEAR | 49868 | 0.526 | +1.98 | 11452 | 0.526 | +1.61 | 2409 | 0.546 | +3.05 | 705 | 0.511 | -1.49 |
| S06 | Upside Gap Two Crows | BEAR | 7079 | 0.485 | -2.12 | 2296 | 0.496 | -1.39 | 715 | 0.532 | +1.63 | 209 | 0.569 | +4.38 |
| S07 | Evening Star | BEAR | 57127 | 0.499 | -0.73 | 16218 | 0.490 | -1.99 | 4348 | 0.527 | +1.17 | 1518 | 0.591 | +6.59 |
| S08 | Shooting Star | BEAR | 54810 | 0.515 | +0.88 | 12765 | 0.500 | -1.00 | 2883 | 0.512 | -0.32 | 895 | 0.579 | +5.37 |
| S09 | Bearish Harami | BEAR | 17336 | 0.523 | +1.69 | 4313 | 0.538 | +2.78 | 983 | 0.557 | +4.15 | 350 | 0.590 | +6.40 |
| S10 | Bearish Doji Star | BEAR | 11464 | 0.520 | +1.44 | 3196 | 0.523 | +1.33 | 866 | 0.521 | +0.61 | 273 | 0.576 | +5.01 |
| S11 | Bearish Abandoned Baby | BEAR | 26 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S12 | Tweezer Top | BEAR | 82244 | 0.511 | +0.55 | 22141 | 0.517 | +0.65 | 5570 | 0.523 | +0.80 | 1744 | 0.551 | +2.59 |
| S13 | Bearish Kicker | BEAR | 9875 | 0.501 | -0.53 | 2773 | 0.506 | -0.43 | 755 | 0.554 | +3.85 | 180 | 0.544 | +1.89 |
| S14 | Three Inside Down | BEAR | 7719 | 0.502 | -0.34 | 2176 | 0.519 | +0.91 | 552 | 0.589 | +7.36 | 189 | 0.519 | -0.70 |
| S15 | Three Outside Down | BEAR | 19967 | 0.495 | -1.10 | 6192 | 0.490 | -2.00 | 1653 | 0.541 | +2.55 | 659 | 0.548 | +2.27 |
| S16 | Bearish Mat Hold | CONT-BEAR | 15 | — | — | 12 | 0.750 | +23.99 | 4 | 0.750 | +23.46 | 1 | — | — |
| S17 | Dark Cloud Cover | BEAR | 12014 | 0.510 | +0.46 | 3504 | 0.515 | +0.54 | 912 | 0.562 | +4.63 | 243 | 0.554 | +2.82 |
| A01 | Doji (standard) | NEUT | 211793 | — | — | 50918 | — | — | 12932 | — | — | 4393 | — | — |
| A02 | Gravestone Doji | BEAR | 11203 | 0.501 | -0.45 | 1534 | 0.514 | +0.41 | 257 | 0.545 | +2.97 | 104 | 0.582 | +5.61 |
| A03 | Spinning Top | NEUT | 423146 | — | — | 111911 | — | — | 29343 | — | — | 9733 | — | — |
| A04 | White Marubozu | BULL | 52122 | 0.453 | -4.13 | 4355 | 0.467 | -2.33 | 459 | 0.499 | +1.43 | 63 | — | — |
| A05 | Black Marubozu | BEAR | 53399 | 0.471 | -3.45 | 4447 | 0.484 | -2.64 | 411 | 0.431 | -8.40 | 55 | — | — |
| A06 | Falling Three Methods | CONT-BEAR | 3 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| A07 | Morning Doji Star | BULL | 18716 | 0.480 | -1.39 | 5233 | 0.469 | -2.10 | 1397 | 0.510 | +2.55 | 494 | 0.504 | +2.96 |
| A08 | Evening Doji Star | BEAR | 18146 | 0.498 | -0.75 | 4923 | 0.493 | -1.72 | 1295 | 0.530 | +1.49 | 455 | 0.584 | +5.83 |
| A09 | Upside Tasuki Gap | CONT-BULL | 13998 | 0.477 | -1.72 | 4024 | 0.471 | -1.89 | 1053 | 0.436 | -4.90 | 338 | 0.462 | -1.29 |
| A10 | Downside Tasuki Gap | CONT-BEAR | 13689 | 0.492 | -1.35 | 3834 | 0.488 | -2.24 | 946 | 0.506 | -0.95 | 357 | 0.543 | +1.79 |
| A11 | Homing Pigeon | BULL | 343 | 0.495 | +0.14 | 35 | 0.559 | +6.90 | 8 | 0.125 | -35.96 | 1 | — | — |
| A12 | Two Crows | BEAR | 5470 | 0.486 | -1.99 | 1785 | 0.483 | -2.72 | 557 | 0.542 | +2.71 | 151 | 0.576 | +5.06 |
| A13 | Tower Bottom | BULL | 1036 | 0.470 | -2.39 | 338 | 0.499 | +0.86 | 94 | 0.574 | +8.99 | 27 | — | — |
| A14 | Tower Top | BEAR | 890 | 0.472 | -3.42 | 343 | 0.504 | -0.57 | 89 | 0.528 | +1.27 | 33 | — | — |
| A15 | Advance Block | BEAR | 8 | — | — | 2 | 1.000 | +48.99 | 1 | 1.000 | +48.46 | 0 | — | — |
| A16 | Deliberation (Stalled) | BEAR | 3372 | 0.536 | +2.98 | 1108 | 0.496 | -1.42 | 315 | 0.556 | +4.01 | 116 | 0.430 | -9.57 |
| A17 | Bearish Separating Lines | CONT-BEAR | 73780 | 0.481 | -2.52 | 21480 | 0.490 | -2.03 | 5737 | 0.479 | -3.68 | 2030 | 0.497 | -2.85 |
| A18 | Stick Sandwich | BULL | 12474 | 0.519 | +2.53 | 3438 | 0.502 | +1.24 | 930 | 0.498 | +1.32 | 326 | 0.532 | +5.79 |
| A19 | Rising Window | CONT-BULL | 57041 | 0.460 | -3.42 | 15660 | 0.462 | -2.81 | 4272 | 0.487 | +0.20 | 1454 | 0.491 | +1.69 |
| A20 | Falling Window | CONT-BEAR | 58593 | 0.453 | -5.30 | 16020 | 0.468 | -4.19 | 4171 | 0.498 | -1.77 | 1433 | 0.447 | -7.90 |
| A21 | Bullish Doji Star | BULL | 11720 | 0.518 | +2.35 | 3269 | 0.497 | +0.72 | 831 | 0.475 | -0.96 | 283 | 0.507 | +3.26 |
| A22 | Thrusting Pattern | CONT-BEAR | 39240 | 0.489 | -1.71 | 12072 | 0.493 | -1.68 | 3240 | 0.507 | -0.79 | 1089 | 0.483 | -4.30 |

## The 60x8 table — PER-COIN scope (BTC, the user's example)

Same layout for BTC alone. ETH, BNB and the other 21 coins are in
`reconcile.json` and `results_<tf>.json` (full per-coin data for all 24).

| ID | Pattern | 15m n | 15m pos | 15m diff | 1h n | 1h pos | 1h diff | 4h n | 4h pos | 4h diff | 12h n | 12h pos | 12h diff |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | Bullish Engulfing | 7359 | 0.486 | -1.77 | 1845 | 0.497 | -0.82 | 473 | 0.460 | -4.92 | 154 | 0.503 | -0.29 |
| B02 | Hammer | 2048 | 0.514 | +0.97 | 509 | 0.530 | +2.50 | 153 | 0.474 | -3.53 | 48 | — | — |
| B03 | Morning Star | 2620 | 0.502 | -0.21 | 726 | 0.489 | -1.65 | 168 | 0.467 | -4.19 | 60 | — | — |
| B04 | Piercing Line | 1461 | 0.518 | +1.42 | 401 | 0.556 | +5.06 | 92 | 0.522 | +1.27 | 37 | — | — |
| B05 | Bullish Harami | 742 | 0.491 | -1.34 | 234 | 0.577 | +7.14 | 62 | 0.387 | -12.19 | 26 | — | — |
| B06 | Three White Soldiers | 8 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| B07 | Inverted Hammer | 1821 | 0.511 | +0.73 | 362 | 0.561 | +5.53 | 65 | 0.508 | -0.13 | 26 | — | — |
| B08 | Dragonfly Doji | 287 | 0.495 | -0.92 | 67 | 0.463 | -4.28 | 11 | 0.364 | -14.54 | 3 | — | — |
| B09 | Bullish Abandoned Baby | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| B10 | Three Inside Up | 388 | 0.469 | -3.49 | 116 | 0.466 | -4.00 | 22 | 0.455 | -5.44 | 14 | — | — |
| B11 | Three Outside Up | 1300 | 0.492 | -1.17 | 336 | 0.473 | -3.23 | 66 | 0.470 | -3.93 | 30 | 0.533 | +2.72 |
| B12 | Bullish Kicker | 460 | 0.509 | +0.47 | 153 | 0.562 | +5.66 | 29 | 0.345 | -16.42 | 14 | — | — |
| B13 | Tweezer Bottom | 3995 | 0.524 | +1.99 | 968 | 0.529 | +2.34 | 224 | 0.478 | -3.13 | 58 | — | — |
| B14 | Rising Three Methods | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| B15 | Concealing Baby Swallow | 6 | — | — | 4 | 0.500 | -0.55 | 2 | 1.000 | +49.10 | 0 | — | — |
| B16 | Mat Hold (bullish) | 3 | — | — | 1 | 1.000 | +49.45 | 0 | — | — | 0 | — | — |
| B17 | Bullish Separating Lines | 4255 | 0.485 | -1.85 | 1038 | 0.473 | -3.30 | 281 | 0.477 | -3.21 | 87 | — | — |
| B18 | Bullish Belt Hold | 1097 | 0.516 | +1.20 | 199 | 0.508 | +0.20 | 37 | 0.432 | -7.66 | 9 | — | — |
| B19 | Three-Line Strike (bullish) | 1 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| B20 | Ladder Bottom | 17 | — | — | 3 | 0.000 | -50.55 | 2 | 1.000 | +49.10 | 0 | — | — |
| B21 | Meeting Lines | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S01 | Bearish Engulfing | 7404 | 0.480 | -1.58 | 1951 | 0.478 | -1.68 | 504 | 0.442 | -4.85 | 161 | 0.540 | +4.65 |
| S02 | Bearish Belt Hold | 1058 | 0.469 | -2.72 | 191 | 0.508 | +1.33 | 40 | 0.425 | -6.60 | 11 | — | — |
| S03 | Three Black Crows | 4 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S04 | Bearish Three-Line Strike | 1 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S05 | Hanging Man | 1902 | 0.529 | +3.29 | 482 | 0.523 | +2.83 | 104 | 0.577 | +8.59 | 30 | — | — |
| S06 | Upside Gap Two Crows | 375 | 0.467 | -2.94 | 109 | 0.500 | +0.55 | 39 | 0.564 | +7.31 | 7 | — | — |
| S07 | Evening Star | 2672 | 0.483 | -1.31 | 736 | 0.470 | -2.44 | 189 | 0.492 | +0.11 | 69 | — | — |
| S08 | Shooting Star | 2061 | 0.527 | +3.09 | 514 | 0.488 | -0.62 | 110 | 0.473 | -1.83 | 23 | — | — |
| S09 | Bearish Harami | 743 | 0.524 | +2.75 | 187 | 0.460 | -3.46 | 44 | 0.432 | -5.92 | 10 | — | — |
| S10 | Bearish Doji Star | 405 | 0.481 | -1.45 | 140 | 0.540 | +4.51 | 39 | 0.436 | -5.51 | 9 | — | — |
| S11 | Bearish Abandoned Baby | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S12 | Tweezer Top | 4134 | 0.502 | +0.59 | 1032 | 0.513 | +1.81 | 261 | 0.510 | +1.86 | 77 | — | — |
| S13 | Bearish Kicker | 394 | 0.487 | -0.87 | 139 | 0.540 | +4.51 | 38 | 0.553 | +6.16 | 6 | — | — |
| S14 | Three Inside Down | 288 | 0.479 | -1.69 | 92 | 0.598 | +10.33 | 26 | 0.346 | -14.49 | 5 | — | — |
| S15 | Three Outside Down | 1313 | 0.478 | -1.77 | 366 | 0.464 | -3.00 | 89 | 0.539 | +4.83 | 31 | 0.633 | +13.95 |
| S16 | Bearish Mat Hold | 1 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| S17 | Dark Cloud Cover | 540 | 0.476 | -2.01 | 138 | 0.500 | +0.55 | 41 | 0.488 | -0.32 | 7 | — | — |
| A01 | Doji (standard) | 6520 | — | — | 2013 | — | — | 516 | — | — | 186 | — | — |
| A02 | Gravestone Doji | 262 | 0.519 | +2.31 | 68 | 0.529 | +3.49 | 8 | 0.375 | -11.60 | 4 | — | — |
| A03 | Spinning Top | 13714 | — | — | 4242 | — | — | 1202 | — | — | 437 | — | — |
| A04 | White Marubozu | 1631 | 0.500 | -0.43 | 146 | 0.500 | -0.55 | 15 | 0.533 | +2.43 | 1 | — | — |
| A05 | Black Marubozu | 1578 | 0.470 | -2.64 | 147 | 0.483 | -1.15 | 22 | 0.227 | -26.37 | 0 | — | — |
| A06 | Falling Three Methods | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| A07 | Morning Doji Star | 722 | 0.488 | -1.64 | 205 | 0.434 | -7.13 | 45 | 0.467 | -4.23 | 16 | — | — |
| A08 | Evening Doji Star | 759 | 0.472 | -2.37 | 213 | 0.451 | -4.38 | 56 | 0.500 | +0.90 | 28 | — | — |
| A09 | Upside Tasuki Gap | 632 | 0.503 | -0.08 | 161 | 0.435 | -7.07 | 48 | 0.479 | -2.98 | 17 | — | — |
| A10 | Downside Tasuki Gap | 642 | 0.502 | +0.55 | 190 | 0.479 | -1.56 | 61 | 0.525 | +3.36 | 18 | — | — |
| A11 | Homing Pigeon | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| A12 | Two Crows | 309 | 0.469 | -2.68 | 89 | 0.477 | -1.72 | 31 | 0.613 | +12.19 | 5 | — | — |
| A13 | Tower Bottom | 32 | — | — | 11 | 0.273 | -23.28 | 6 | 0.500 | -0.90 | 2 | — | — |
| A14 | Tower Top | 29 | — | — | 16 | 0.562 | +6.80 | 3 | 0.667 | +17.57 | 1 | — | — |
| A15 | Advance Block | 0 | — | — | 0 | — | — | 0 | — | — | 0 | — | — |
| A16 | Deliberation (Stalled) | 121 | 0.504 | +0.81 | 55 | 0.545 | +5.09 | 12 | 0.500 | +0.90 | 5 | — | — |
| A17 | Bearish Separating Lines | 3864 | 0.472 | -2.43 | 948 | 0.458 | -3.67 | 248 | 0.460 | -3.13 | 100 | 0.430 | -6.38 |
| A18 | Stick Sandwich | 513 | 0.532 | +2.82 | 143 | 0.594 | +8.89 | 46 | 0.478 | -3.07 | 19 | — | — |
| A19 | Rising Window | 2319 | 0.467 | -3.70 | 679 | 0.461 | -4.45 | 194 | 0.440 | -6.86 | 67 | — | — |
| A20 | Falling Window | 2584 | 0.443 | -5.25 | 711 | 0.463 | -3.18 | 189 | 0.492 | +0.11 | 57 | — | — |
| A21 | Bullish Doji Star | 431 | 0.520 | +1.57 | 144 | 0.479 | -2.63 | 37 | 0.306 | -20.34 | 6 | — | — |
| A22 | Thrusting Pattern | 2092 | 0.494 | -0.22 | 581 | 0.482 | -1.26 | 168 | 0.548 | +5.66 | 46 | — | — |

## Ranked lists (global, 4-bar primary, n>=100)

### 15m — best +5.59pp, and it fails its own split
Top 5: B15 Concealing Baby Swallow **+5.59pp** (n=142 — split 49.0% first
70% / 69.0% last 30%: the whole edge comes from 42 late occurrences),
A16 Deliberation +2.98pp (n=3,372), A18 Stick Sandwich +2.53pp
(n=12,474), A21 Bullish Doji Star +2.35pp (n=11,720), B05 Bullish Harami
+2.00pp (n=18,042).
Bottom 5: A20 Falling Window −5.30pp (n=58,593), B20 Ladder Bottom −6.06pp
(n=447), S03 Three Black Crows −6.07pp (n=163), B06 Three White Soldiers
−8.89pp (n=161), B21 Meeting Lines −10.13pp (n=101).

### 1h — nothing reaches +5pp
Top 5: B12 Bullish Kicker +3.03pp (n=2,698), B04 Piercing Line +3.03pp
(n=8,757), S09 Bearish Harami +2.78pp (n=4,313), B10 Three Inside Up
+2.34pp (n=2,071), B07 Inverted Hammer +1.90pp (n=11,900).
Bottom 5: A04 White Marubozu −2.33pp, A05 Black Marubozu −2.64pp,
A12 Two Crows −2.72pp, A19 Rising Window −2.81pp, A20 Falling Window
−4.19pp (n=16,020).

### 4h — one qualifier, contradicted everywhere else
Top 5: S14 Three Inside Down **+7.36pp** (n=552 — split 60.6% / 54.9% vs
base 51.54%, both halves above base), S17 Dark Cloud Cover +4.63pp
(n=912), S09 Bearish Harami +4.15pp (n=983), A16 Deliberation +4.01pp
(n=315), S13 Bearish Kicker +3.85pp (n=755).
Bottom 5: B10 Three Inside Up −3.67pp, A17 Bearish Separating Lines
−3.68pp, S02 Bearish Belt Hold −4.32pp, A09 Upside Tasuki Gap −4.90pp,
A05 Black Marubozu −8.40pp (n=411).

### 12h — eleven qualifiers, all small-n, all contradicted
Top 5: S02 Bearish Belt Hold **+17.25pp** (n=255 — split 75.3% / 57.1%),
B08 Dragonfly Doji +10.59pp (n=112), S07 Evening Star +6.59pp (n=1,518),
S09 Bearish Harami +6.40pp (n=350), A08 Evening Doji Star +5.83pp
(n=455). Six more at +5.01 to +5.79pp (A18, A02, S08, A12, B02, S10).
Bottom 5: A17 Bearish Separating Lines −2.85pp, B17 Bullish Separating
Lines −3.07pp, A22 Thrusting −4.30pp, A20 Falling Window −7.90pp,
A16 Deliberation −9.57pp (n=116).

## Does anything survive all 8 cuts? No.

A pattern survives only if it beats its base rate with n>=100 AND
split-sample stability AND consistency across timeframes. The tally:

- **>= +5pp at n>=100 (global, 4-bar):** 15m: 1 (B15). 1h: 0. 4h: 1
  (S14). 12h: 11. **No pattern reaches +5pp on more than one timeframe.**
- **B15 (15m, +5.59pp, n=142):** fails split-sample — first 70% is
  49.0%, below base; the edge is 42 late occurrences. Per-coin n's are
  single digits everywhere (BTC 6, ETH 6, BNB 9). Not a finding.
- **S14 (4h, +7.36pp, n=552):** split-stable (60.6% / 54.9%), but its
  own other timeframes read −0.3pp (15m), +0.9pp (1h), −0.7pp (12h), and
  its per-coin 4h cells disagree violently — BTC −14.5pp (n=26), ETH
  −4.9pp (n=27), BNB +33.1pp (n=26). The global edge is pooled noise
  from tiny cells, not a signal any coin carries.
- **The 12h eleven:** every one reads ~0 or negative at 15m/1h/4h
  (e.g. S02: −1.6pp / −0.9pp / −4.3pp at the other timeframes;
  S07: −0.7 / −2.0 / +1.2; B08: −1.1 / +0.2 / −3.4). The 12h timeframe
  has the fewest bars (1,630/coin) and the noisiest cells; the "edges"
  live exactly where n is smallest. Four of the eleven also fail their
  own split (A18 flips sign, A02's edge is entirely in the last 30%,
  B02 and S10 fall below base in the last 30%).
- **The most consistent pattern in the set is S09 Bearish Harami:**
  +1.7pp (15m, n=17,336), +2.8pp (1h, n=4,313), +4.2pp (4h, n=983),
  +6.4pp (12h, n=350) — positive at all four timeframes, split-stable
  at 12h (54.7% / 68.9%). But the magnitudes are 2–6pp on a direction
  call, the per-coin cells disagree (15m: BTC +2.8, ETH +5.4, BNB −0.7;
  1h: BTC −3.5, ETH +7.3, BNB +7.5), and a ~52% direction call does not
  survive the +1.5%/−1% race and 0.15% fees (direction ≠ trade — the
  combo-30 lesson). It is the single follow-up candidate, not a finding:
  it needs fresh-data validation before anyone trades on it.
- **Per-coin extremes are multiple-comparison noise:** 32 of 696
  BTC/ETH/BNB cells show |diff| >= 5pp at n>=100 — exactly the rate
  chance produces across that many cells (the 1h worker found the same:
  57 split cells firing across 1,440 per-coin cells).
- **NEUT patterns are dead-on base everywhere:** Doji P(up) vs base:
  −0.23pp (15m, n=211,793), −0.24pp (1h), −0.80pp (4h), −0.25pp (12h).
  Spinning Top: −0.22 / −0.30 / −0.55 / −0.34pp. Indecision candles
  predict indecision — i.e. nothing.

## The famous names are coin flips

At 15m, the timeframe with the most data (1.85M bars), the patterns
everyone trades: Bullish Engulfing −1.55pp (n=126,109), Bearish Engulfing
−1.66pp (n=124,494), Morning Star −1.31pp (n=58,470), Evening Star
−0.73pp (n=57,127), Shooting Star +0.88pp (n=54,810), Hammer +0.83pp
(n=56,722), Hammer's mirror Hanging Man and the Doji family all within
±1pp of base. This agrees with the 2026-11-26 reversal census (8 of
these patterns, all 48–52%) and extends it to all 60 patterns and all
four timeframes.

## The extinct family

The strict 5-candle patterns essentially never occur in 26 months of
crypto data (total global n across all four timeframes): Falling Three
Methods 3, Rising Three Methods 4, Advance Block 11, Three-Line Strike
(bullish) 18, Bearish Three-Line Strike 18, Bearish Abandoned Baby 26,
Bullish Abandoned Baby 30, Bearish Mat Hold 32, Mat Hold (bullish) 38.
Three White Soldiers / Three Black Crows total 199/200 — rare, and they
read −8.89pp / −6.07pp at 15m (they reverse, they don't continue). The
`LONG` = 2x-median-body requirement for three consecutive candles is
what kills them, not the open leg.

## Gap patterns — crypto has no gaps

Crypto trades 24/7, so literal gaps (open beyond the prior candle's
high/low) are ~absent, and the measured counts are one-tick dust:
- 15m: exact open==prev-close fails on 53.8% of bars, but median |diff|
  is 0.0 and median nonzero relative diff ~1.2e-7. Literal strict gaps
  30,666 up / 30,938 down pooled (1.7%) — but BTC is 83/77 (0.11%); the
  pooled count is tick dust in low-priced coins (POLYX, QNT, THETA, IMX,
  SAND, AXS). No economic gap: even the largest relative jump (STRK
  +17.8%) opens inside the prior candle's range.
- 1h: strict-gap bars 9–843/coin; per-pattern strict_gap_n 40–200
  (<=3.1% of adapted n); B09/S11/B12/S13 = 0.
- 4h: literal strict-gap inequality holds on 386/117,576 bars (0.33%),
  all <=1 stored-price tick — zero genuine gaps.
- 12h: 0 gap-up bars on every coin; 0 gap-down except QNT with 4.
The adapted definitions (a long candle extending beyond the prior
candle's range, etc.) are what the gap patterns were actually scored on,
and they score at base like everything else. The one exception to note:
B06/S03 were n=0 under strict `<` on the open-inside-body leg and stay
~zero under `<=` (4h: 4/5 occurrences) — the triple-LONG requirement,
not the gap, is what makes soldiers/crows extinct.

## Secondary outcome (next 1 bar)

Same story. No pattern is >= +5pp on 1-bar at more than one timeframe.
Best 1-bar cells: 15m B15 +4.18pp (n=142, same unstable pattern), 1h
A14 +5.10pp (n=343), 4h S05 Hanging Man +6.52pp (n=2,409 — but its
4-bar primary is ~0 everywhere), 12h S02 +15.44pp (n=255, same small-n
cell). A next-1-bar blip that doesn't persist to 4 bars is
microstructure, not a signal.

## Method notes and caveats

- **Amendment v2 (definitions.md §2a, verified by direct test):** the
  engulfing / open-inside-body legs use `<=`, not `<`. Strict `<` counts
  only 2,089 bullish engulfings on BTC 15m vs 7,499 loose — the census
  reported 7,363 (loose, window-adjusted, matches within 0.3%). Strict
  `<` turned the leg into a one-tick lottery because open == prior close
  in Binance klines. `patch_v2.py` recomputed B01/S01/B06/S03/B11/S15
  for 1h/4h/12h (originals in `results_<tf>_v1.json`); the 15m worker
  implemented v2 natively. Positive rates barely moved under the patch
  (e.g. 4h B01 47.4% -> 47.5%) — the strict subsample was unbiased,
  just smaller.
- **Morning/Evening Star census figures (569/570) do not reproduce.**
  The verbatim `trigger.py` function gives 2,675/2,721 on BTC 15m
  (2,621/2,663 on the census window); tested variants (+LONG first
  candle: 493/434; +LONG + close-above-open: 173/152; DOJI middle: 732)
  — none recovers 569/570. The census used a stricter star definition
  not on file. B03/S07 keep the contract definition; the §4 gate for
  them was struck. All other census validations pass within 0.13%
  (shooting star 2,061/2,062, hanging man 1,902/1,903, hammer
  2,048/2,050, inverted hammer 1,821/1,821, engulfings 7,359/7,363 and
  7,404/7,414, doji 6,520/6,365).
- **Window note:** the 15m worker used a Sep-16 start (trigger.py
  START) to reproduce the census window exactly (76,896 BTC bars); the
  other three workers used Sep-1. The 15-day difference is 1.9% of bars
  and changes no verdict.
- **Multiple comparisons:** 60 patterns x 4 timeframes = 240 global
  cells (plus 5,760 per-coin cells). At that many looks, a handful of
  +5pp cells is what chance produces — which is exactly what the 12h
  timeframe shows. The 1-bar secondary was not multiplicity-corrected
  either.
- **What this test does NOT cover:** patterns conditioned on volume,
  on support/resistance, or on multi-timeframe confirmation (pattern on
  15m + trend on 4h, etc.) were not tested — each pattern was scored
  alone, on its own timeframe, exactly as the blog presents it.

## Files

- This report: `phase9-candlesticks-2026-11-28.md`
- Definitions (contract): `phase9/definitions.md` (+ Amendment v2, §2a)
- Results: `phase9/results_15m.json`, `results_1h.json`,
  `results_4h.json`, `results_12h.json` (pre-patch originals:
  `results_<tf>_v1.json`)
- Reconciliation: `phase9/reconcile.py`, `phase9/reconcile.json`
- Patch: `phase9/patch_v2.py`, `phase9/patch_v2.md`
- Worker write-ups: `phase9/worker_15m.md`, `worker_1h.md`,
  `worker_4h.md`, `worker_12h.md`
