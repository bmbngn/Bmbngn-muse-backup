#!/usr/bin/env python3
"""P2 worker (full-window follow-up): 100 candlestick patterns
(60 phase-9 + 40 new) on 4h and 12h, on the 200 FULL-COVERAGE coins only.

Contract: phase9/definitions.md (+ patch_v2 / amendment v2: engulfing and
open-inside-body legs use <=) and book-200coin-1000day/patterns/
definitions-40new.md (C01-C40). Copied from
book-200coin-1000day/patterns/worker_4h_12h.py; pattern code UNCHANGED
(all 100 definitions verbatim). Only the universe, data roots, loaders
and output schema differ:
  - Universe: 124 full-window coins from research/data/ + 76 new coins
    from research/book-200coin-fullwindow/data/ (selection
    fullwindow-76.json field 'selected'). No other coin is used.
  - 4h loaded directly from native _klines4h zips; 12h loaded directly
    from _klines12h resampled zips (NOT resampled on the fly from 1h).
    Both roots use the same zip layout; timestamps ms Sep-Dec 2024 then
    us from Jan 2025 (normalised /1000 when >=1e14); dedupe on open_time
    (covers HOT/AVAX/TLM 4h duplicates in the old root).
  - Outcome windows must be contiguous in time: a pattern whose
    +4/+1-bar window crosses a source hole counts in n but has no
    outcome. RED is NOT in this universe (partial), so no hole is
    expected; non-step transitions are still counted and reported.
  - Output schema = book results_{tf}.json shape PLUS raw counts:
    every global and per-coin cell carries positives_4bar/positives_1bar
    (counts), up/down counts, and base_pct_4bar/base_pct_1bar, and rates
    are NOT nulled below n=100 (the n>=100 rule applies to CLAIMS in
    the .md report only; the aggregator needs small-n cells with counts).
No lookahead; completion = last candle. No ML.
"""
import sys, os, json, glob, zipfile
import numpy as np
from datetime import datetime, timezone

EPS = 1e-12
OUTDIR = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns'
OLD_ROOT = '/home/hatch/workspace/gate-scanner/research/data'
NEW_ROOT = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/data'
WS = int(datetime(2024, 3, 1, tzinfo=timezone.utc).timestamp() * 1000)
WE = int(datetime(2026, 11, 28, tzinfo=timezone.utc).timestamp() * 1000)  # incl. 2026-11-27
STEP = {'4h': 4 * 3600_000, '12h': 12 * 3600_000}

# 124 full-window coins from the old set (task text; cross-checked against
# selection/fullwindow-76.md section 1: identical, zero discrepancies).
OLD124 = ("1INCH AAVE ALGO AR ARB ATM AXS BAT BNB BONK BTC CAKE CHZ COMP CRV "
    "DASH DCR DODO DUSK ENJ ENS ETH FET FIL FLOKI GMX GNO GRT HOT ICP IMX INJ "
    "JST JUP LINK LPT LUNC MANA NEO OP PENDLE PEPE POLYX PORTAL PYTH QNT RIF "
    "RSR SAND SFP SHIB SNX SOL STRK SUI SUN SUSHI SYN THETA TRX TWT UNI VET "
    "WIN WLD XVS ZEC ZRX XRP DOGE ADA XLM BCH NEAR LTC AVAX HBAR DOT ETC RAY "
    "ATOM NEXO STX APT PROM REQ OG AVA BNT CVX ASR BTTC YFI MAGIC DIA ZEN "
    "BEAMX XVG GALA APE MAV AMP JASMY ID GTC GMT C98 ONE AXL TLM LDO ANKR SLP "
    "CVC SUPER XEC CFX IOTA XTZ RUNE GLM SEI JTO TIA").split()
_sel = json.load(open(os.path.join(NEW_ROOT, '..', 'selection', 'fullwindow-76.json')))
NEW76 = [x['symbol'] for x in _sel['selected']]
assert len(OLD124) == 124 and len(set(OLD124)) == 124
assert len(NEW76) == 76 and len(set(NEW76)) == 76
assert not (set(OLD124) & set(NEW76)), 'overlap old/new'
COINS = OLD124 + NEW76
ROOTS = {c: OLD_ROOT for c in OLD124}
ROOTS.update({c: NEW_ROOT for c in NEW76})
assert len(COINS) == 200 and len(set(COINS)) == 200, len(COINS)


def load_klines_root(root, coin, tf):
    """Binance-vision klines -> (t_ms int64, o,h,l,c,v float64), sorted,
    deduped on open_time. t is the OPEN time (ms). Microsecond stamps
    normalised to ms (same quirk as phase7/common.load_klines)."""
    rows = {}
    d = os.path.join(root, f"{coin.lower()}_klines{tf}")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p = line.decode().strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10 ** 14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[5]))
    ts = np.array(sorted(rows), dtype=np.int64)
    arr = np.array([rows[t] for t in ts], dtype=np.float64)
    return ts, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]


def load_4h(coin):
    t, o, h, l, c, v = load_klines_root(ROOTS[coin], coin, '4h')
    m = (t >= WS) & (t < WE)
    return t[m], o[m], h[m], l[m], c[m]


def load_12h(coin):
    """12h loaded DIRECTLY from the _klines12h resampled zips (both roots),
    not resampled on the fly from 1h. The download workers built them from
    1h by timestamp bucket (00:00/12:00 UTC); full-window coins have 2004
    complete buckets, verified in work_p2/data_check.json."""
    t, o, h, l, c, v = load_klines_root(ROOTS[coin], coin, '12h')
    m = (t >= WS) & (t < WE)
    return t[m], o[m], h[m], l[m], c[m]


def sh(a, k, fill=np.nan):
    out = np.full(len(a), fill, dtype=float)
    if k == 0:
        return a.astype(float)
    out[k:] = a[:-k]
    return out


def shb(a, k):
    out = np.zeros(len(a), dtype=bool)
    if k == 0:
        return a.astype(bool)
    out[k:] = a[:-k]
    return out


class Ctx:
    def __init__(self, o, h, l, c):
        self.o, self.h, self.l, self.c = o, h, l, c
        n = len(c)
        self.B = np.abs(c - o)
        self.R = h - l
        self.U = h - np.maximum(o, c)
        self.W = np.minimum(o, c) - l
        self.bull = c > o
        self.bear = c < o
        med20 = np.full(n, np.nan)
        if n > 20:
            sw = np.lib.stride_tricks.sliding_window_view(self.B, 20)
            med20[20:] = np.median(sw[:n - 20], axis=1)
        self.LONG = (self.B >= 2.0 * med20) & (med20 == med20)
        self.SMALL = (self.R > 0) & (self.B <= self.R / 3.0)
        self.DOJI = (self.R > 0) & (self.B <= 0.10 * self.R)
        c1 = sh(c, 1); c6 = sh(c, 6)
        self.UP = c1 > c6
        self.DOWN = c1 < c6


def patterns60(x):
    """The 60 phase-9 patterns, with amendment v2 (<= on engulfing /
    open-inside-body legs: B01, S01, B06, S03, B11, S15)."""
    o, h, l, c = x.o, x.h, x.l, x.c
    B, R, U, W = x.B, x.R, x.U, x.W
    bull, bear = x.bull, x.bear
    LONG, SMALL, DOJI = x.LONG, x.SMALL, x.DOJI
    UP, DOWN = x.UP, x.DOWN
    def s(a, k): return sh(a, k)
    def sb(a, k): return shb(a, k)
    o1, o2, o3, o4 = s(o,1), s(o,2), s(o,3), s(o,4)
    c1, c2, c3, c4 = s(c,1), s(c,2), s(c,3), s(c,4)
    h1, h2, h4 = s(h,1), s(h,2), s(h,4)
    l1, l2, l4 = s(l,1), s(l,2), s(l,4)
    B1, B2, B3 = s(B,1), s(B,2), s(B,3)
    R1, R2, R4 = s(R,1), s(R,2), s(R,4)
    U1, U2 = s(U,1), s(U,2)
    W1 = s(W,1)
    bull1, bull2, bull3 = sb(bull,1), sb(bull,2), sb(bull,3)
    bear1, bear2, bear3, bear4 = sb(bear,1), sb(bear,2), sb(bear,3), sb(bear,4)
    LONG1, LONG2, LONG3, LONG4 = sb(LONG,1), sb(LONG,2), sb(LONG,3), sb(LONG,4)
    SMALL1, SMALL2, SMALL3 = sb(SMALL,1), sb(SMALL,2), sb(SMALL,3)
    DOJI1 = sb(DOJI,1)
    bull0, bear0 = bull, bear
    LONG0 = LONG
    P = {}
    P['B01'] = bear1 & bull0 & (o <= c1) & (c > o1)                       # v2 <=
    P['B02'] = DOWN & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B)
    P['B03'] = DOWN & bear2 & SMALL1 & bull0 & (c > (o2 + c2)/2)
    P['B04'] = DOWN & LONG1 & bear1 & bull0 & (c > (o1 + c1)/2)
    P['B05'] = DOWN & LONG1 & bear1 & bull0 & (o > c1) & (c < o1) & (B < B1)
    P['B06'] = (DOWN & bull2 & bull1 & bull0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 >= o2) & (o1 <= c2) & (o >= o1) & (o <= c1)        # v2 inclusive
                & (c1 > c2) & (c > c1) & (s(U,2) <= s(B,2)) & (U1 <= B1) & (U <= B))
    P['B07'] = DOWN & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B)
    P['B08'] = DOWN & DOJI & (W >= 0.5*R) & (U <= 0.1*R)
    P['B09'] = (DOWN & LONG2 & bear2 & DOJI1 & (h1 <= l2 + 0.25*R2)
                & LONG0 & bull0 & (l >= h1) & (c > o2))
    P['B10'] = (DOWN & LONG2 & bear2 & bull1 & (c1 > (o2 + c2)/2)
                & bull0 & (c > o2))
    P['B11'] = (DOWN & bear2 & (o1 <= c2) & (c1 > o2) & bull0 & (c > c1))  # v2 <=
    P['B12'] = DOWN & LONG1 & bear1 & LONG0 & bull0 & (c > o1) & (B >= B1)
    P['B13'] = DOWN & bear1 & bull0 & (np.abs(l - l1) <= 0.1*R1)
    mid_desc = (c3 > c2) & (c2 > c1)
    inside14 = (bear3 & bear2 & bear1 & (s(h,3) < h4) & (s(h,2) < h4) & (h1 < h4)
                & (s(l,3) > l4) & (s(l,2) > l4) & (l1 > l4))
    P['B14'] = (UP & LONG4 & sb(bear,4) & inside14 & LONG0 & bull0
                & (c > h4) & (~mid_desc))
    P['B15'] = (DOWN & LONG3 & sb(bear,3) & LONG2 & bear2 & SMALL1
                & (l1 < l2) & sb(bear,0) & (o > np.maximum(o1, c1))
                & (c < np.minimum(o1, c1)) & LONG0)
    P['B16'] = (UP & LONG4 & sb(bear,4) & inside14 & LONG0 & bull0
                & (c > h4) & mid_desc)
    P['B17'] = UP & bear1 & bull0 & (c > o1)
    P['B18'] = DOWN & LONG0 & bull0 & ((o - l) <= 0.1*R) & ((h - c) <= 0.1*R)
    P['B19'] = (UP & sb(LONG,3) & sb(bull,3) & LONG2 & bull2 & LONG1 & bull1
                & LONG0 & bear0 & (c < o3))
    P['B20'] = (DOWN & LONG4 & sb(bear,4) & LONG3 & sb(bear,3) & LONG2 & bear2
                & SMALL1 & LONG0 & bull0)
    P['B21'] = DOWN & LONG1 & bear1 & LONG0 & bull0 & (np.abs(c - c1) <= 0.1*B1)
    P['S01'] = bull1 & bear0 & (o >= c1) & (c < o1)                       # v2 >=
    P['S02'] = UP & LONG0 & bear0 & ((h - o) <= 0.1*R) & ((c - l) <= 0.1*R)
    P['S03'] = (UP & bear2 & bear1 & bear0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 <= o2) & (o1 >= c2) & (o <= o1) & (o >= c1)        # v2 inclusive
                & (c1 < c2) & (c < c1) & (s(U,2) <= s(B,2)) & (U1 <= B1) & (U <= B))
    P['S04'] = (DOWN & sb(LONG,3) & sb(bear,3) & LONG2 & bear2 & LONG1 & bear1
                & LONG0 & bull0 & (c > o3))
    P['S05'] = UP & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B)
    P['S06'] = UP & LONG2 & sb(bull,2) & SMALL1 & bear1 & (h1 > h2) & bear0 & (c < c1)
    P['S07'] = UP & bull2 & SMALL1 & bear0 & (c < (o2 + c2)/2)
    P['S08'] = UP & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B)
    P['S09'] = UP & LONG1 & bull1 & bear0 & (o < c1) & (c > o1) & (B < B1)
    P['S10'] = UP & LONG1 & bull1 & DOJI & (h > h1)
    P['S11'] = (UP & LONG2 & sb(bull,2) & DOJI1 & (l1 >= h2 - 0.25*R2)
                & LONG0 & bear0 & (h <= l1) & (c < o2))
    P['S12'] = UP & bull1 & bear0 & (np.abs(h - h1) <= 0.1*R1)
    P['S13'] = UP & LONG1 & bull1 & LONG0 & bear0 & (c < o1) & (B >= B1)
    P['S14'] = (UP & LONG2 & sb(bull,2) & bear1 & (c1 < (o2 + c2)/2)
                & bear0 & (c < o2))
    P['S15'] = (UP & bull2 & (o1 >= c2) & (c1 < o2) & bear0 & (c < c1))    # v2 >=
    mid_asc = (c3 < c2) & (c2 < c1)
    inside16 = (bull3 & bull2 & bull1 & (s(h,3) < h4) & (s(h,2) < h4) & (h1 < h4)
                & (s(l,3) > l4) & (s(l,2) > l4) & (l1 > l4))
    P['S16'] = (DOWN & LONG4 & sb(bear,4) & inside16 & LONG0 & bear0
                & (c < l4) & mid_asc)
    P['S17'] = UP & LONG1 & bull1 & bear0 & (h > h1) & (c < (o1 + c1)/2)
    P['A01'] = DOJI
    P['A02'] = UP & DOJI & (U >= 0.5*R) & (W <= 0.1*R)
    P['A03'] = SMALL & (U >= B) & (W >= B)
    P['A04'] = bull0 & (B >= 0.95*R)
    P['A05'] = bear0 & (B >= 0.95*R)
    P['A06'] = (DOWN & LONG4 & sb(bear,4) & inside16 & LONG0 & bear0
                & (c < l4) & (~mid_asc))
    P['A07'] = DOWN & bear2 & DOJI1 & bull0 & (c > (o2 + c2)/2)
    P['A08'] = UP & bull2 & DOJI1 & bear0 & (c < (o2 + c2)/2)
    P['A09'] = UP & LONG2 & sb(bull,2) & LONG1 & bull1 & bear0 & (o2 < c) & (c < c1)
    P['A10'] = DOWN & LONG2 & bear2 & LONG1 & bear1 & bull0 & (c1 < c) & (c < o2)
    P['A11'] = (DOWN & LONG1 & bear1 & bear0 & (o < o1) & (c > c1)
                & (B <= 0.5*B1))
    P['A12'] = (UP & LONG2 & sb(bull,2) & SMALL1 & bear1 & (h1 > h2)
                & bear0 & (c < c1) & (c > o2))
    mid_close_range = np.maximum(np.maximum(c3, c2), c1) - np.minimum(np.minimum(c3, c2), c1)
    P['A13'] = (DOWN & LONG4 & sb(bear,4) & SMALL3 & SMALL2 & SMALL1
                & (mid_close_range <= 0.3*R4) & LONG0 & bull0)
    P['A14'] = (UP & LONG4 & sb(bull,4) & SMALL3 & SMALL2 & SMALL1
                & (mid_close_range <= 0.3*R4) & LONG0 & bear0)
    P['A15'] = (UP & bull2 & bull1 & bull0 & (B2 >= 0.5*R2) & (B1 >= 0.5*R1)
                & (B >= 0.5*R) & (B2 > B1) & (B1 > B)
                & (s(U,2) >= 0.5*B2) & (U1 >= 0.5*B1) & (U >= 0.5*B))
    P['A16'] = (UP & LONG2 & sb(bull,2) & LONG1 & bull1 & SMALL & bull0
                & (U >= B))
    P['A17'] = DOWN & bull1 & bear0 & (c < o1)
    P['A18'] = (DOWN & bear2 & bull1 & bear0
                & (np.abs(c - c2) <= 0.1*B2))
    P['A19'] = UP & bull1 & LONG0 & bull0 & (c > h1)
    P['A20'] = DOWN & bear1 & LONG0 & bear0 & (c < l1)
    P['A21'] = DOWN & LONG1 & bear1 & DOJI & (l < l1)
    P['A22'] = DOWN & LONG1 & bear1 & bull0 & (c1 < c) & (c < (o1 + c1)/2)
    return P


def patterns40(x):
    """The 40 new patterns C01-C40 per definitions-40new.md §4."""
    o, h, l, c = x.o, x.h, x.l, x.c
    B, R, U, W = x.B, x.R, x.U, x.W
    bull, bear = x.bull, x.bear
    LONG, SMALL, DOJI = x.LONG, x.SMALL, x.DOJI
    UP, DOWN = x.UP, x.DOWN
    def s(a, k): return sh(a, k)
    def sb(a, k): return shb(a, k)
    o1, o2, o3, o4 = s(o,1), s(o,2), s(o,3), s(o,4)
    c1, c2, c3, c4 = s(c,1), s(c,2), s(c,3), s(c,4)
    h1, h2, h4 = s(h,1), s(h,2), s(h,4)
    l1, l2, l4 = s(l,1), s(l,2), s(l,4)
    B1, B2 = s(B,1), s(B,2)
    R1, R2, R4 = s(R,1), s(R,2), s(R,4)
    W1 = s(W,1)
    bull1, bull2 = sb(bull,1), sb(bull,2)
    bear1, bear2 = sb(bear,1), sb(bear,2)
    LONG1, LONG2, LONG4 = sb(LONG,1), sb(LONG,2), sb(LONG,4)
    SMALL1, SMALL2, SMALL3 = sb(SMALL,1), sb(SMALL,2), sb(SMALL,3)
    DOJI1, DOJI2 = sb(DOJI,1), sb(DOJI,2)
    bull0, bear0 = bull, bear
    LONG0 = LONG
    P = {}
    # C01/C02 Breakaway (i-3 leg: C[i-3] vs C[i-4], L/H[i-3] vs L/H[i-4];
    # i-2 leg: SMALL, C[i-2] vs C[i-3])
    P['C01'] = (DOWN & LONG4 & sb(bear,4)
                & sb(bear,3) & (c3 < c4) & (s(l,3) < l4)
                & sb(bear,2) & sb(SMALL,2) & (c2 < c3)
                & bull1
                & LONG0 & bull0 & (c > (o4 + c4) / 2))
    P['C02'] = (UP & LONG4 & sb(bull,4)
                & sb(bull,3) & (c3 > c4) & (s(h,3) > h4)
                & sb(bull,2) & sb(SMALL,2) & (c2 > c3)
                & bear1
                & LONG0 & bear0 & (c < (o4 + c4) / 2))
    # C03 Ladder Top (mirror of B20)
    P['C03'] = (UP & LONG4 & sb(bull,4) & sb(LONG,3) & sb(bull,3)
                & LONG2 & bull2 & SMALL1 & LONG0 & bear0)
    # C04 Unique Three River Bottom
    P['C04'] = (DOWN & LONG2 & bear2 & bear1 & (l1 < l2) & (W1 >= B1)
                & SMALL & bull0 & (c > c1) & (l >= l1))
    # C05/C06 Three Stars
    P['C05'] = (DOWN & LONG2 & bear2 & bear1 & (l1 < l2)
                & (o1 >= l2) & (c1 >= l2) & (h1 <= h2)
                & bear0 & SMALL & (l > l1)
                & (o >= l1) & (c >= l1) & (o <= h1) & (c <= h1))
    P['C06'] = (UP & LONG2 & bull2 & bull1 & (h1 > h2)
                & (o1 <= h2) & (c1 <= h2) & (l1 >= l2)
                & bull0 & SMALL & (h < h1)
                & (o <= h1) & (c <= h1) & (o >= l1) & (c >= l1))
    # C07/C08 On-Neck / In-Neck
    P['C07'] = DOWN & LONG1 & bear1 & SMALL & bull0 & (R1 > 0) & (np.abs(c - l1) <= 0.1 * R1)
    P['C08'] = DOWN & LONG1 & bear1 & SMALL & bull0 & (c > c1) & (c <= c1 + 0.25 * B1)
    # C09/C10 Harami Cross
    P['C09'] = (DOWN & LONG1 & bear1 & DOJI
                & (np.minimum(o, c) >= c1) & (np.maximum(o, c) <= o1))
    P['C10'] = (UP & LONG1 & bull1 & DOJI
                & (np.minimum(o, c) >= o1) & (np.maximum(o, c) <= c1))
    # C11/C12 Long-Legged Doji / Rickshaw Man
    P['C11'] = DOJI & (R > 0) & (U >= 0.4 * R) & (W >= 0.4 * R)
    P['C12'] = (DOJI & (R > 0) & (U >= 0.35 * R) & (W >= 0.35 * R)
                & (np.abs((o + c) / 2 - (h + l) / 2) <= 0.1 * R))
    # C13/C14 Dumpling Top / Frypan Bottom
    cl_range = (np.maximum(np.maximum(c3, c2), c1)
                - np.minimum(np.minimum(c3, c2), c1))
    P['C13'] = (UP & LONG4 & sb(bull,4) & SMALL3 & SMALL2 & SMALL1
                & (R4 > 0) & (cl_range <= 0.4 * R4)
                & (s(h,2) >= s(h,3)) & (s(h,2) >= h1)
                & LONG0 & bear0 & (c < np.minimum(np.minimum(c3, c2), c1)))
    P['C14'] = (DOWN & LONG4 & sb(bear,4) & SMALL3 & SMALL2 & SMALL1
                & (R4 > 0) & (cl_range <= 0.4 * R4)
                & (s(l,2) <= s(l,3)) & (s(l,2) <= l1)
                & LONG0 & bull0 & (c > np.maximum(np.maximum(c3, c2), c1)))
    # C15/C16 Matching Low / High
    P['C15'] = DOWN & bear1 & bear0 & (B1 > 0) & (np.abs(c - c1) <= 0.1 * B1) & (l <= l1)
    P['C16'] = UP & bull1 & bull0 & (B1 > 0) & (np.abs(c - c1) <= 0.1 * B1) & (h >= h1)
    # C17-C20 Marubozu variants
    P['C17'] = (bull0 & (R > 0) & (B >= 0.9 * R)
                & ((o - l) <= 0.05 * R) & ((h - c) >= 0.05 * R))
    P['C18'] = (bull0 & (R > 0) & (B >= 0.9 * R)
                & ((h - c) <= 0.05 * R) & ((o - l) >= 0.05 * R))
    P['C19'] = (bear0 & (R > 0) & (B >= 0.9 * R)
                & ((h - o) <= 0.05 * R) & ((c - l) >= 0.05 * R))
    P['C20'] = (bear0 & (R > 0) & (B >= 0.9 * R)
                & ((c - l) <= 0.05 * R) & ((h - o) >= 0.05 * R))
    # C21/C22 Gap Three Methods (ADAPTED)
    P['C21'] = (UP & LONG2 & sb(bull,2) & LONG1 & bull1 & (c1 > h2)
                & bear0 & (o >= o1) & (o <= c1) & (c >= o2) & (c <= c2))
    P['C22'] = (DOWN & LONG2 & bear2 & LONG1 & bear1 & (c1 < l2)
                & bull0 & (o <= o1) & (o >= c1) & (c <= o2) & (c >= c2))
    # C23/C24 Tri-Star
    P['C23'] = DOWN & DOJI2 & DOJI1 & DOJI & (l1 < l2) & (l1 < l)
    P['C24'] = UP & DOJI2 & DOJI1 & DOJI & (h1 > h2) & (h1 > h)
    # C25/C26 Side-by-Side White Lines (ADAPTED)
    P['C25'] = (UP & LONG2 & sb(bull,2) & LONG1 & bull1 & (c1 > h2)
                & bull0 & (R1 > 0) & (np.abs(c - c1) <= 0.25 * R1)
                & (l >= l1 - 0.1 * R1))
    P['C26'] = (DOWN & LONG2 & bear2 & bull1 & (c1 < l2)
                & bull0 & (R1 > 0) & (np.abs(c - c1) <= 0.25 * R1)
                & (h <= h1 + 0.1 * R1))
    # C27 Two Black Gapping Candles (ADAPTED)
    P['C27'] = DOWN & LONG2 & bear2 & bear1 & (c1 < l2) & bear0 & (c < c1) & (l < l1)
    # C28 Bearish Meeting Lines (mirror of B21)
    P['C28'] = UP & LONG1 & bull1 & LONG0 & bear0 & (B1 > 0) & (np.abs(c - c1) <= 0.1 * B1)
    # C29 High-Wave Candle
    P['C29'] = SMALL & (U >= 2 * np.maximum(B, EPS)) & (W >= 2 * np.maximum(B, EPS))
    # C30/C31 Long White/Black Line
    P['C30'] = LONG0 & bull0
    P['C31'] = LONG0 & bear0
    # C32 Three Identical Crows
    P['C32'] = (UP & bear2 & bear1 & bear0 & LONG2 & LONG1 & LONG0
                & (B2 > 0) & (np.abs(o1 - c2) <= 0.1 * B2)
                & (B1 > 0) & (np.abs(o - c1) <= 0.1 * B1)
                & (R2 > 0) & ((c2 - s(l,2)) <= 0.1 * R2)
                & (R1 > 0) & ((c1 - l1) <= 0.1 * R1)
                & (R > 0) & ((c - l) <= 0.1 * R)
                & (c1 < c2) & (c < c1))
    # C33/C34 Hammer colour split (partition of B02)
    P['C33'] = DOWN & SMALL & (W >= 2 * np.maximum(B, EPS)) & (U <= B) & bull0
    P['C34'] = DOWN & SMALL & (W >= 2 * np.maximum(B, EPS)) & (U <= B) & bear0
    # C35 White Inverted Hammer (colour split of B07)
    P['C35'] = DOWN & SMALL & (U >= 2 * np.maximum(B, EPS)) & (W <= B) & bull0
    # C36 Black Shooting Star (colour split of S08)
    P['C36'] = UP & SMALL & (U >= 2 * np.maximum(B, EPS)) & (W <= B) & bear0
    # C37/C38 Engulfing-Long (B01/S01 v2 + LONG second candle)
    P['C37'] = bear1 & bull0 & (o <= c1) & (c > o1) & LONG0
    P['C38'] = bull1 & bear0 & (o >= c1) & (c < o1) & LONG0
    # C39/C40 Deep Piercing / Deep Dark Cloud
    P['C39'] = DOWN & LONG1 & bear1 & bull0 & (c > c1 + 0.75 * B1)
    P['C40'] = UP & LONG1 & bull1 & bear0 & (h > h1) & (c < o1 + 0.25 * B1)
    return P


META60 = {
 'B01': ('Bullish Engulfing','BULL',False), 'B02': ('Hammer','BULL',False),
 'B03': ('Morning Star','BULL',False), 'B04': ('Piercing Line','BULL',True),
 'B05': ('Bullish Harami','BULL',False), 'B06': ('Three White Soldiers','BULL',False),
 'B07': ('Inverted Hammer','BULL',False), 'B08': ('Dragonfly Doji','BULL',False),
 'B09': ('Bullish Abandoned Baby','BULL',True), 'B10': ('Three Inside Up','BULL',False),
 'B11': ('Three Outside Up','BULL',False), 'B12': ('Bullish Kicker','BULL',True),
 'B13': ('Tweezer Bottom','BULL',False), 'B14': ('Rising Three Methods','CONT-BULL',False),
 'B15': ('Concealing Baby Swallow','BULL',True), 'B16': ('Mat Hold (bullish)','CONT-BULL',False),
 'B17': ('Bullish Separating Lines','CONT-BULL',True), 'B18': ('Bullish Belt Hold','BULL',False),
 'B19': ('Three-Line Strike (bullish)','CONT-BULL',True), 'B20': ('Ladder Bottom','BULL',False),
 'B21': ('Meeting Lines','BULL',False),
 'S01': ('Bearish Engulfing','BEAR',False), 'S02': ('Bearish Belt Hold','BEAR',False),
 'S03': ('Three Black Crows','BEAR',False), 'S04': ('Bearish Three-Line Strike','CONT-BEAR',True),
 'S05': ('Hanging Man','BEAR',False), 'S06': ('Upside Gap Two Crows','BEAR',True),
 'S07': ('Evening Star','BEAR',False), 'S08': ('Shooting Star','BEAR',False),
 'S09': ('Bearish Harami','BEAR',False), 'S10': ('Bearish Doji Star','BEAR',True),
 'S11': ('Bearish Abandoned Baby','BEAR',True), 'S12': ('Tweezer Top','BEAR',False),
 'S13': ('Bearish Kicker','BEAR',True), 'S14': ('Three Inside Down','BEAR',False),
 'S15': ('Three Outside Down','BEAR',False), 'S16': ('Bearish Mat Hold','CONT-BEAR',False),
 'S17': ('Dark Cloud Cover','BEAR',True),
 'A01': ('Doji (standard)','NEUT',False), 'A02': ('Gravestone Doji','BEAR',False),
 'A03': ('Spinning Top','NEUT',False), 'A04': ('White Marubozu','BULL',False),
 'A05': ('Black Marubozu','BEAR',False), 'A06': ('Falling Three Methods','CONT-BEAR',False),
 'A07': ('Morning Doji Star','BULL',False), 'A08': ('Evening Doji Star','BEAR',False),
 'A09': ('Upside Tasuki Gap','CONT-BULL',True), 'A10': ('Downside Tasuki Gap','CONT-BEAR',True),
 'A11': ('Homing Pigeon','BULL',False), 'A12': ('Two Crows','BEAR',True),
 'A13': ('Tower Bottom','BULL',False), 'A14': ('Tower Top','BEAR',False),
 'A15': ('Advance Block','BEAR',False), 'A16': ('Deliberation (Stalled)','BEAR',False),
 'A17': ('Bearish Separating Lines','CONT-BEAR',True), 'A18': ('Stick Sandwich','BULL',False),
 'A19': ('Rising Window','CONT-BULL',True), 'A20': ('Falling Window','CONT-BEAR',True),
 'A21': ('Bullish Doji Star','BULL',True), 'A22': ('Thrusting Pattern','CONT-BEAR',False),
}
META40 = {
 'C01': ('Breakaway (bullish)','BULL',True), 'C02': ('Breakaway (bearish)','BEAR',True),
 'C03': ('Ladder Top','BEAR',False), 'C04': ('Unique Three River Bottom','BULL',False),
 'C05': ('Three Stars in the South','BULL',False), 'C06': ('Three Stars in the North','BEAR',False),
 'C07': ('On-Neck Pattern','CONT-BEAR',False), 'C08': ('In-Neck Pattern','CONT-BEAR',False),
 'C09': ('Bullish Harami Cross','BULL',False), 'C10': ('Bearish Harami Cross','BEAR',False),
 'C11': ('Long-Legged Doji','NEUT',False), 'C12': ('Rickshaw Man','NEUT',False),
 'C13': ('Dumpling Top','BEAR',True), 'C14': ('Frypan Bottom','BULL',True),
 'C15': ('Matching Low','BULL',False), 'C16': ('Matching High','BEAR',False),
 'C17': ('Opening White Marubozu','BULL',False), 'C18': ('Closing White Marubozu','BULL',False),
 'C19': ('Opening Black Marubozu','BEAR',False), 'C20': ('Closing Black Marubozu','BEAR',False),
 'C21': ('Upside Gap Three Methods','CONT-BULL',True), 'C22': ('Downside Gap Three Methods','CONT-BEAR',True),
 'C23': ('Bullish Tri-Star','BULL',False), 'C24': ('Bearish Tri-Star','BEAR',False),
 'C25': ('Bullish Side-by-Side White Lines','CONT-BULL',True),
 'C26': ('Bearish Side-by-Side White Lines','CONT-BEAR',True),
 'C27': ('Two Black Gapping Candles','CONT-BEAR',True),
 'C28': ('Bearish Meeting Lines','BEAR',False), 'C29': ('High-Wave Candle','NEUT',False),
 'C30': ('Long White Line','BULL',False), 'C31': ('Long Black Line','BEAR',False),
 'C32': ('Three Identical Crows','BEAR',False),
 'C33': ('White Hammer','BULL',False), 'C34': ('Black Hammer','BULL',False),
 'C35': ('White Inverted Hammer','BULL',False), 'C36': ('Black Shooting Star','BEAR',False),
 'C37': ('Bullish Engulfing — Long','BULL',False), 'C38': ('Bearish Engulfing — Long','BEAR',False),
 'C39': ('Piercing Line — Deep','BULL',False), 'C40': ('Dark Cloud Cover — Deep','BEAR',False),
}
META = {**META60, **META40}
# patterns whose strict_gap_n is reported (gap leg / same-open leg)
GAP_PATTERNS = {'B09','B12','S06','S10','S11','S13','S17','A09','A10','A12','A19','A20','A21',
                'B17','A17',
                'C01','C02','C13','C14','C21','C22','C25','C26','C27'}


def _pos_rate(up, dn, cls):
    den = up + dn
    if den == 0:
        return None
    if cls in ('BULL', 'CONT-BULL'):
        return up / den
    if cls in ('BEAR', 'CONT-BEAR'):
        return dn / den
    return None


def _split(times, signs, cls):
    """First-70% / last-30% positive rate by time. times/signs aligned, ties excluded."""
    if len(times) == 0:
        return None
    order = np.argsort(times, kind='stable')
    s = np.asarray(signs)[order]
    k = int(round(0.7 * len(s)))
    def rate(seg):
        u = int((seg > 0).sum()); d = int((seg < 0).sum())
        if u + d == 0:
            return None
        return u / (u + d) if cls in ('BULL', 'CONT-BULL') else d / (u + d)
    return {'first70': rate(s[:k]), 'last30': rate(s[k:])}


def cell_raw(idx, t, c, step, cls, base_up4, base_up1):
    """Raw (unmasked) cell for one pattern on one coin's series."""
    n = int(len(idx))
    nb = len(c)
    cell = {'n': n}
    # 4-bar outcome: needs i+4 < nb AND contiguous steps (no hole crossed)
    sel4 = idx[idx + 4 < nb] if n else idx
    ok4 = sel4[t[sel4 + 4] - t[sel4] == 4 * step] if n else idx
    d4 = c[ok4 + 4] - c[ok4] if len(ok4) else np.array([])
    s4 = np.sign(d4)
    up4 = int((s4 > 0).sum()); dn4 = int((s4 < 0).sum()); tie4 = int((s4 == 0).sum())
    sel1 = idx[idx + 1 < nb] if n else idx
    ok1 = sel1[t[sel1 + 1] - t[sel1] == step] if n else idx
    d1 = c[ok1 + 1] - c[ok1] if len(ok1) else np.array([])
    s1 = np.sign(d1)
    up1 = int((s1 > 0).sum()); dn1 = int((s1 < 0).sum()); tie1 = int((s1 == 0).sum())
    cell.update({'n_4bar': int(len(ok4)), 'ties_4bar': tie4,
                 'n_1bar': int(len(ok1)), 'ties_1bar': tie1,
                 'up_count_4bar': up4, 'down_count_4bar': dn4,
                 'up_count_1bar': up1, 'down_count_1bar': dn1})
    den4 = up4 + dn4; den1 = up1 + dn1
    cell['up_4bar'] = up4 / den4 if den4 else None
    cell['down_4bar'] = dn4 / den4 if den4 else None
    cell['up_1bar'] = up1 / den1 if den1 else None
    cell['down_1bar'] = dn1 / den1 if den1 else None
    # Comparable base: P(up) for BULL/CONT-BULL/NEUT, P(down) for BEAR/CONT-BEAR.
    _b4 = base_up4 if cls in ('BULL', 'CONT-BULL', 'NEUT') else (1 - base_up4 if base_up4 is not None else None)
    _b1 = base_up1 if cls in ('BULL', 'CONT-BULL', 'NEUT') else (1 - base_up1 if base_up1 is not None else None)
    cell['base_4bar'] = _b4
    cell['base_1bar'] = _b1
    cell['base_pct_4bar'] = (_b4 * 100) if _b4 is not None else None
    cell['base_pct_1bar'] = (_b1 * 100) if _b1 is not None else None
    if cls == 'NEUT':
        cell['pos_4bar'] = None; cell['pos_1bar'] = None
        cell['positives_4bar'] = None; cell['positives_1bar'] = None
        diff4 = None
    else:
        cell['pos_4bar'] = _pos_rate(up4, dn4, cls)
        cell['pos_1bar'] = _pos_rate(up1, dn1, cls)
        cell['positives_4bar'] = up4 if cls in ('BULL', 'CONT-BULL') else dn4
        cell['positives_1bar'] = up1 if cls in ('BULL', 'CONT-BULL') else dn1
        base4 = _b4
        diff4 = (cell['pos_4bar'] - base4) if (cell['pos_4bar'] is not None and base4 is not None) else None
    # split-sample: trigger (pos4 - base4) >= 5pp AND n>=100 AND n_4bar>=100
    split = None
    if diff4 is not None and diff4 >= 0.05 and n >= 100 and len(ok4) >= 100:
        keep = s4 != 0
        split = _split(t[ok4][keep], s4[keep], cls)
    cell['split_4bar'] = split
    cell['_diff4'] = diff4
    cell['_events4'] = list(zip(t[ok4][s4 != 0].tolist(), s4[s4 != 0].tolist()))
    return cell


def mask_cell(cell):
    """P2: NO masking. The book worker nulled rates below n=100; this task
    requires the raw numbers (counts AND rates) for ALL cells regardless
    of n, so the downstream a-i aggregator can compute Wilson CIs on
    small-n cells. The n>=100 rule applies to CLAIMS in the .md report
    only. This just strips private ('_') keys."""
    return {k: v for k, v in cell.items() if not k.startswith('_')}


def run_tf(tf):
    step = STEP[tf]
    loader = load_4h if tf == '4h' else load_12h
    bars = {}
    mismatch = {}   # bars where open[i] != close[i-1]
    lit_gap = {}    # bars where open[i] > high[i-1] or open[i] < low[i-1]
    gap_bars = {}   # non-step transitions in the final series
    base_pc = {}
    g_base = [0, 0, 0, 0]  # up4, dn4, up1, dn1 pooled
    g_n4 = g_n1 = 0
    acc = {pid: {'n': 0, 'up4': 0, 'dn4': 0, 'tie4': 0, 'n4': 0,
                  'up1': 0, 'dn1': 0, 'tie1': 0, 'n1': 0, 'events4': []}
           for pid in META}
    full_pc = {pid: {} for pid in META}   # pid -> coin -> raw cell (aux)
    per_coin_n = {pid: {} for pid in META}
    for coin in COINS:
        t, o, h, l, c = loader(coin)
        n = len(c)
        bars[coin] = n
        mismatch[coin] = int(np.sum(o[1:] != c[:-1]))
        lit_gap[coin] = int(np.sum((o[1:] > h[:-1]) | (o[1:] < l[:-1])))
        gap_bars[coin] = int(np.sum(np.diff(t) != step))
        # base rates over valid (contiguous) forward windows only
        ok4 = np.arange(n - 4)
        ok4 = ok4[t[ok4 + 4] - t[ok4] == 4 * step]
        d4 = c[ok4 + 4] - c[ok4]
        up4 = int((d4 > 0).sum()); dn4 = int((d4 < 0).sum())
        ok1 = np.arange(n - 1)
        ok1 = ok1[t[ok1 + 1] - t[ok1] == step]
        d1 = c[ok1 + 1] - c[ok1]
        up1 = int((d1 > 0).sum()); dn1 = int((d1 < 0).sum())
        bu4 = up4 / (up4 + dn4) if (up4 + dn4) else None
        bu1 = up1 / (up1 + dn1) if (up1 + dn1) else None
        base_pc[coin] = {'up_4bar': bu4, 'up_1bar': bu1,
                         'n_4bar': int(len(ok4)), 'n_1bar': int(len(ok1)),
                         'ties_4bar': int((d4 == 0).sum()), 'ties_1bar': int((d1 == 0).sum()),
                         'up_count_4bar': up4, 'down_count_4bar': dn4,
                         'up_count_1bar': up1, 'down_count_1bar': dn1}
        g_base[0] += up4; g_base[1] += dn4; g_base[2] += up1; g_base[3] += dn1
        g_n4 += len(ok4); g_n1 += len(ok1)
        x = Ctx(o, h, l, c)
        P = {**patterns60(x), **patterns40(x)}
        assert len(P) == 100, len(P)
        for pid, mask in P.items():
            idx = np.where(mask)[0]
            cls = META[pid][1]
            st = cell_raw(idx, t, c, step, cls, bu4, bu1)
            full_pc[pid][coin] = {k: v for k, v in st.items() if not k.startswith('_')}
            per_coin_n[pid][coin] = st['n']
            g = acc[pid]
            g['n'] += st['n']; g['n4'] += st['n_4bar']; g['n1'] += st['n_1bar']
            g['tie4'] += st['ties_4bar']; g['tie1'] += st['ties_1bar']
            # recover up/dn counts from the raw cell via events + ties
            s4 = np.array([s for _, s in st['_events4']])
            g['up4'] += int((s4 > 0).sum()); g['dn4'] += int((s4 < 0).sum())
            g['events4'].extend(st['_events4'])
            sel1i = idx[idx + 1 < n]
            ok1i = sel1i[t[sel1i + 1] - t[sel1i] == step]
            d1p = c[ok1i + 1] - c[ok1i]
            g['up1'] += int((d1p > 0).sum()); g['dn1'] += int((d1p < 0).sum())
        print(f'{tf} {coin}: {n} bars mismatch={mismatch[coin]} litgap={lit_gap[coin]} gapbars={gap_bars[coin]}', flush=True)
    g_up4 = g_base[0] / (g_base[0] + g_base[1])
    g_up1 = g_base[2] / (g_base[2] + g_base[3])
    tot_mismatch = sum(mismatch.values())
    tot_litgap = sum(lit_gap.values())
    tot_bars = sum(bars.values())

    out_patterns = {}
    aux_patterns = {}
    n_clear5 = 0
    for pid, (name, cls, adapted) in META.items():
        g = acc[pid]
        cell = {'n': g['n'], 'n_4bar': g['n4'], 'ties_4bar': g['tie4'],
                'n_1bar': g['n1'], 'ties_1bar': g['tie1'],
                'up_count_4bar': g['up4'], 'down_count_4bar': g['dn4'],
                'up_count_1bar': g['up1'], 'down_count_1bar': g['dn1']}
        den4 = g['up4'] + g['dn4']; den1 = g['up1'] + g['dn1']
        cell['up_4bar'] = g['up4'] / den4 if den4 else None
        cell['down_4bar'] = g['dn4'] / den4 if den4 else None
        cell['up_1bar'] = g['up1'] / den1 if den1 else None
        cell['down_1bar'] = g['dn1'] / den1 if den1 else None
        _b4 = g_up4 if cls in ('BULL', 'CONT-BULL', 'NEUT') else 1 - g_up4
        _b1 = g_up1 if cls in ('BULL', 'CONT-BULL', 'NEUT') else 1 - g_up1
        cell['base_4bar'] = _b4
        cell['base_1bar'] = _b1
        cell['base_pct_4bar'] = _b4 * 100
        cell['base_pct_1bar'] = _b1 * 100
        if cls == 'NEUT':
            cell['pos_4bar'] = None; cell['pos_1bar'] = None
            cell['positives_4bar'] = None; cell['positives_1bar'] = None
            diff4 = None
        else:
            cell['pos_4bar'] = _pos_rate(g['up4'], g['dn4'], cls)
            cell['pos_1bar'] = _pos_rate(g['up1'], g['dn1'], cls)
            cell['positives_4bar'] = g['up4'] if cls in ('BULL', 'CONT-BULL') else g['dn4']
            cell['positives_1bar'] = g['up1'] if cls in ('BULL', 'CONT-BULL') else g['dn1']
            base4 = _b4
            diff4 = (cell['pos_4bar'] - base4) if cell['pos_4bar'] is not None else None
        split = None
        if diff4 is not None and diff4 >= 0.05 and g['n'] >= 100 and g['n4'] >= 100:
            ev = sorted(g['events4'], key=lambda e: e[0])
            times = np.array([e[0] for e in ev]); signs = np.array([e[1] for e in ev])
            split = _split(times, signs, cls)
        cell['split_4bar'] = split
        if diff4 is not None and diff4 >= 0.05 and g['n'] >= 100:
            n_clear5 += 1
        # top coin by n (COINS order breaks ties)
        top_coin = max(COINS, key=lambda co: per_coin_n[pid][co])
        pc_out = {}
        for co in ('BTC', 'ETH', 'BNB', top_coin):
            pc_out[co] = mask_cell(full_pc[pid][co])
        notes = ''
        if pid in GAP_PATTERNS:
            notes = ('ADAPTED: strict gap impossible in crypto (open==prev close up to one tick); '
                     'strict_gap_n counts bars where open[i]!=close[i-1] (one-tick dust).')
        if pid in ('A19', 'A20'):
            notes += ' PROXY definition (see definitions.md).'
        if pid in ('B04',):
            notes += ' ADAPTED: strict opens-below-prev-close dropped.'
        if pid in ('B17', 'A17'):
            notes += ' ADAPTED: same-open vacuous in crypto.'
        if pid in ('C01', 'C02'):
            notes += ' Midpoint-recovery threshold is the contract operationalisation (see definitions-40new §4).'
        if pid in ('C04',):
            notes += ' "Low holds" leg is the contract operationalisation (see definitions-40new §4).'
        if pid in ('C30', 'C31'):
            notes += ' Single-LONG-candle definition; expect large n, rate at base (see definitions-40new §4).'
        if pid in ('C32',):
            notes += ' Open legs near-vacuous in crypto; binding content is the low closes.'
        out_patterns[pid] = {
            'name': name, 'class': cls, 'adapted': adapted,
            'global': mask_cell(cell),
            'per_coin': pc_out,
            'top_coin': top_coin,
            'strict_gap_n': tot_mismatch if pid in GAP_PATTERNS else None,
            'notes': notes.strip(),
        }
        aux_patterns[pid] = {
            'name': name, 'class': cls, 'adapted': adapted,
            'global_raw': {k: v for k, v in cell.items()},
            'diff4_vs_base': diff4,
            'per_coin_n': per_coin_n[pid],
            'top_coin': top_coin,
        }
    result = {
        'timeframe': tf,
        'window': ['2024-03-01', '2026-11-27'],
        'universe': '200 full-coverage coins only (124 old + 76 new, first bar <=2024-03-03)',
        'universe_old124_root': OLD_ROOT,
        'universe_new76_root': NEW_ROOT,
        'coins': COINS,
        'coins_old124': OLD124,
        'coins_new76': NEW76,
        'bars_per_coin': bars,
        'total_bars': tot_bars,
        'open_eq_prev_close_mismatches': mismatch,
        'open_eq_prev_close_mismatches_total': tot_mismatch,
        'strict_gap_beyond_prior_range_total': tot_litgap,
        'strict_gap_beyond_prior_range_per_coin': lit_gap,
        'nonstep_transitions_per_coin': gap_bars,
        'base_rates': {
            'global': {'up_4bar': g_up4, 'up_1bar': g_up1, 'n_4bar': g_n4, 'n_1bar': g_n1,
                       'up_count_4bar': g_base[0], 'down_count_4bar': g_base[1],
                       'up_count_1bar': g_base[2], 'down_count_1bar': g_base[3],
                       'ties_4bar': int(sum(v['ties_4bar'] for v in base_pc.values())),
                       'ties_1bar': int(sum(v['ties_1bar'] for v in base_pc.values()))},
            'per_coin': base_pc,
        },
        'cells_clearing_5pp_4bar_n100': n_clear5,
        'patterns': out_patterns,
    }
    if tf == '12h':
        result['resampled_from'] = ('12h zips built from 1h by the download workers '
            '(timestamp bucket 00:00/12:00 UTC, complete 12-bar buckets; '
            'loaded directly, not resampled on the fly)')
    with open(os.path.join(OUTDIR, f'results_{tf}.json'), 'w') as f:
        json.dump(result, f, indent=1)
    aux = {'timeframe': tf, 'window': ['2024-03-01', '2026-11-27'],
           'global_base': {'up_4bar': g_up4, 'up_1bar': g_up1},
           'cells_clearing_5pp_4bar_n100': n_clear5,
           'patterns': aux_patterns,
           'per_coin_cells_raw': full_pc}
    with open(os.path.join(OUTDIR, f'worker_{tf}_aux.json'), 'w') as f:
        json.dump(aux, f, indent=1)
    print(f'{tf} DONE: total_bars={tot_bars} base_up4={g_up4:.4f} base_up1={g_up1:.4f} '
          f'mismatch={tot_mismatch} litgap={tot_litgap} clear5pp={n_clear5}', flush=True)
    return result, aux


# subset / partition validation checks (definitions-40new §7)
CHECKS = [
    ('n(C08) <= n(A22)', lambda n: n['C08'] <= n['A22']),
    ('n(C09) <= n(B05)', lambda n: n['C09'] <= n['B05']),
    ('n(C10) <= n(S09)', lambda n: n['C10'] <= n['S09']),
    ('n(C11) <= n(A01)', lambda n: n['C11'] <= n['A01']),
    ('n(C12) <= n(A01)', lambda n: n['C12'] <= n['A01']),
    ('n(C13) <= n(A14)', lambda n: n['C13'] <= n['A14']),
    ('n(C14) <= n(A13)', lambda n: n['C14'] <= n['A13']),
    ('n(C29) <= n(A03)', lambda n: n['C29'] <= n['A03']),
    ('n(C33)+n(C34) = n(B02)', lambda n: n['C33'] + n['C34'] == n['B02']),
    ('n(C37) <= n(B01)', lambda n: n['C37'] <= n['B01']),
    ('n(C38) <= n(S01)', lambda n: n['C38'] <= n['S01']),
    ('n(C39) <= n(B04)', lambda n: n['C39'] <= n['B04']),
    ('n(C40) <= n(S17)', lambda n: n['C40'] <= n['S17']),
]


def main():
    import sys
    tfs = sys.argv[1:] or ['4h', '12h']
    all_checks = {}
    for tf in tfs:
        res, aux = run_tf(tf)
        nmap = {pid: res['patterns'][pid]['global']['n'] for pid in META}
        all_checks[tf] = []
        for label, fn in CHECKS:
            ok = fn(nmap)
            all_checks[tf].append({'check': label, 'pass': bool(ok), 'n': {k: nmap[k] for k in
                ['C08','A22','C09','B05','C10','S09','C11','C12','A01','C13','A14','C14','A13','C29','A03','C33','C34','B02','C37','B01','C38','S01','C39','B04','C40','S17'] if k in label}})
            print(f'{tf} CHECK {label}: {"PASS" if ok else "FAIL"}', flush=True)
    with open(os.path.join(OUTDIR, 'worker_4h_12h_checks.json'), 'w') as f:
        json.dump(all_checks, f, indent=1)
    print('ALL DONE', flush=True)


if __name__ == '__main__':
    main()
