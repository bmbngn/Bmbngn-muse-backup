#!/usr/bin/env python3
"""P3 worker (full-window follow-up): 100 candlestick patterns (60 phase-9 + 40 new C01-C40)
on 1d and 3d, resampled from 1h klines, 200 FULL-COVERAGE coins only
(124 old + 76 new), 2024-03-01..2026-11-27. Copied verbatim from
book-200coin-1000day/patterns/worker_1d_3d.py; only the universe, data roots,
output dir and raw-count fields changed. Pattern definitions untouched."
Implements phase9/definitions.md + patch_v2 (<= engulfing/open legs)
+ book-200coin-1000day/patterns/definitions-40new.md exactly.
1d: calendar-day buckets 00:00 UTC. 3d: epoch-aligned 72h buckets.
Partial first/last buckets kept (noted in output)."""
import sys, json, os, re
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np

import glob, zipfile
OLD_ROOT = '/home/hatch/workspace/gate-scanner/research/data'
NEW_ROOT = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/data'
NEW76 = set()
def load_klines_root(coin, tf, root):
    """Same as phase7 common.load_klines but with an explicit data root:
    Binance-vision klines -> (t_ms, o,h,l,c,v), sorted, deduped; us stamps
    normalised to ms (>=1e14 //= 1000)."""
    rows = {}
    d = os.path.join(root, f"{coin.lower()}_klines{tf}")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    pp = line.decode().strip().split(",")
                    if len(pp) < 6:
                        continue
                    t = int(float(pp[0]))
                    if t >= 10 ** 14:
                        t //= 1000
                    rows[t] = (float(pp[1]), float(pp[2]), float(pp[3]),
                               float(pp[4]), float(pp[5]))
    ts = np.array(sorted(rows), dtype=np.int64)
    arr = np.array([rows[t] for t in ts], dtype=np.float64)
    return ts, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]

EPS = 1e-12
BASE = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns'
WIN_START = 1709251200000  # 2024-03-01 00:00 UTC ms
WIN_END = 1795824000000    # 2026-11-28 00:00 UTC ms (exclusive)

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
    # v2: engulfing/open-inside-body legs use <= / >= (inclusive bounds)
    P['B01'] = bear1 & bull0 & (o <= c1) & (c > o1)
    P['B02'] = DOWN & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B)
    P['B03'] = DOWN & bear2 & SMALL1 & bull0 & (c > (o2 + c2)/2)
    P['B04'] = DOWN & LONG1 & bear1 & bull0 & (c > (o1 + c1)/2)
    P['B05'] = DOWN & LONG1 & bear1 & bull0 & (o > c1) & (c < o1) & (B < B1)
    P['B06'] = (DOWN & bull2 & bull1 & bull0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 >= o2) & (o1 <= c2) & (o >= o1) & (o <= c1)
                & (c1 > c2) & (c > c1) & (s(U,2) <= s(B,2)) & (U1 <= B1) & (U <= B))
    P['B07'] = DOWN & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B)
    P['B08'] = DOWN & DOJI & (W >= 0.5*R) & (U <= 0.1*R)
    P['B09'] = (DOWN & LONG2 & bear2 & DOJI1 & (h1 <= l2 + 0.25*R2)
                & LONG0 & bull0 & (l >= h1) & (c > o2))
    P['B10'] = (DOWN & LONG2 & bear2 & bull1 & (c1 > (o2 + c2)/2)
                & bull0 & (c > o2))
    P['B11'] = (DOWN & bear2 & (o1 <= c2) & (c1 > o2) & bull0 & (c > c1))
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
    P['S01'] = bull1 & bear0 & (o >= c1) & (c < o1)
    P['S02'] = UP & LONG0 & bear0 & ((h - o) <= 0.1*R) & ((c - l) <= 0.1*R)
    P['S03'] = (UP & bear2 & bear1 & bear0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 >= c2) & (o1 <= o2) & (o >= c1) & (o <= o1)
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
    P['S15'] = (UP & bull2 & (o1 >= c2) & (c1 < o2) & bear0 & (c < c1))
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
    o, h, l, c = x.o, x.h, x.l, x.c
    B, R, U, W = x.B, x.R, x.U, x.W
    bull, bear = x.bull, x.bear
    LONG, SMALL, DOJI = x.LONG, x.SMALL, x.DOJI
    UP, DOWN = x.UP, x.DOWN
    def s(a, k): return sh(a, k)
    def sb(a, k): return shb(a, k)
    o1, o2, o3, o4 = s(o,1), s(o,2), s(o,3), s(o,4)
    c1, c2, c3, c4 = s(c,1), s(c,2), s(c,3), s(c,4)
    h1, h2, h3, h4 = s(h,1), s(h,2), s(h,3), s(h,4)
    l1, l2, l3, l4 = s(l,1), s(l,2), s(l,3), s(l,4)
    B1, B2 = s(B,1), s(B,2)
    R1, R4 = s(R,1), s(R,4)
    U1, W1 = s(U,1), s(W,1)
    bull1, bull2 = sb(bull,1), sb(bull,2)
    bear1, bear2 = sb(bear,1), sb(bear,2)
    LONG1, LONG2, LONG3, LONG4 = sb(LONG,1), sb(LONG,2), sb(LONG,3), sb(LONG,4)
    SMALL1, SMALL2, SMALL3 = sb(SMALL,1), sb(SMALL,2), sb(SMALL,3)
    DOJI1, DOJI2 = sb(DOJI,1), sb(DOJI,2)
    bull0, bear0 = bull, bear
    LONG0 = LONG
    P = {}
    P['C01'] = (DOWN & LONG4 & sb(bear,4) & bear1 & (c3 < c4) & (l3 < l4)
                & SMALL2 & bear2 & (c2 < c3) & bull1 & LONG0 & bull0
                & (c > (o4 + c4)/2))
    P['C02'] = (UP & LONG4 & sb(bull,4) & bull1 & (c3 > c4) & (h3 > h4)
                & SMALL2 & bull2 & (c2 > c3) & bear1 & LONG0 & bear0
                & (c < (o4 + c4)/2))
    P['C03'] = (UP & LONG4 & sb(bull,4) & LONG3 & sb(bull,3) & LONG2 & bull2
                & SMALL1 & LONG0 & bear0)
    P['C04'] = (DOWN & LONG2 & bear2 & bear1 & (l1 < l2) & (W1 >= B1)
                & SMALL & bull0 & (c > c1) & (l >= l1))
    P['C05'] = (DOWN & LONG2 & bear2 & bear1 & (l1 < l2)
                & (o1 >= l2) & (c1 >= l2) & (h1 <= h2)
                & bear0 & SMALL & (l > l1)
                & (o >= l1) & (c >= l1) & (o <= h1) & (c <= h1))
    P['C06'] = (UP & LONG2 & bull2 & bull1 & (h1 > h2)
                & (o1 <= h2) & (c1 <= h2) & (l1 >= l2)
                & bull0 & SMALL & (h < h1)
                & (o <= h1) & (c <= h1) & (o >= l1) & (c >= l1))
    P['C07'] = DOWN & LONG1 & bear1 & SMALL & bull0 & (R1 > 0) & (np.abs(c - l1) <= 0.1*R1)
    P['C08'] = (DOWN & LONG1 & bear1 & SMALL & bull0
                & (c1 < c) & (c <= c1 + 0.25*B1))
    P['C09'] = (DOWN & LONG1 & bear1 & DOJI
                & (np.minimum(o, c) >= c1) & (np.maximum(o, c) <= o1))
    P['C10'] = (UP & LONG1 & bull1 & DOJI
                & (np.minimum(o, c) >= o1) & (np.maximum(o, c) <= c1))
    P['C11'] = DOJI & (U >= 0.4*R) & (W >= 0.4*R)
    P['C12'] = (DOJI & (U >= 0.35*R) & (W >= 0.35*R)
                & (np.abs((o + c)/2 - (h + l)/2) <= 0.1*R))
    clust = np.maximum(np.maximum(c3, c2), c1) - np.minimum(np.minimum(c3, c2), c1)
    P['C13'] = (UP & LONG4 & sb(bull,4) & SMALL3 & SMALL2 & SMALL1
                & (R4 > 0) & (clust <= 0.4*R4) & (h2 >= h3) & (h2 >= h1)
                & LONG0 & bear0 & (c < np.minimum(np.minimum(c3, c2), c1)))
    P['C14'] = (DOWN & LONG4 & sb(bear,4) & SMALL3 & SMALL2 & SMALL1
                & (R4 > 0) & (clust <= 0.4*R4) & (l2 <= l3) & (l2 <= l1)
                & LONG0 & bull0 & (c > np.maximum(np.maximum(c3, c2), c1)))
    P['C15'] = DOWN & bear1 & bear0 & (B1 > 0) & (np.abs(c - c1) <= 0.1*B1) & (l <= l1)
    P['C16'] = UP & bull1 & bull0 & (B1 > 0) & (np.abs(c - c1) <= 0.1*B1) & (h >= h1)
    P['C17'] = bull0 & (B >= 0.9*R) & (R > 0) & ((o - l) <= 0.05*R) & ((h - c) >= 0.05*R)
    P['C18'] = bull0 & (B >= 0.9*R) & (R > 0) & ((h - c) <= 0.05*R) & ((o - l) >= 0.05*R)
    P['C19'] = bear0 & (B >= 0.9*R) & (R > 0) & ((h - o) <= 0.05*R) & ((c - l) >= 0.05*R)
    P['C20'] = bear0 & (B >= 0.9*R) & (R > 0) & ((c - l) <= 0.05*R) & ((h - o) >= 0.05*R)
    P['C21'] = (UP & LONG2 & sb(bull,2) & LONG1 & bull1 & (c1 > h2)
                & bear0 & (o >= o1) & (o <= c1) & (c >= o2) & (c <= c2))
    P['C22'] = (DOWN & LONG2 & bear2 & LONG1 & bear1 & (c1 < l2)
                & bull0 & (o <= o1) & (o >= c1) & (c <= o2) & (c >= c2))
    P['C23'] = DOWN & DOJI2 & DOJI1 & DOJI & (l1 < l2) & (l1 < l)
    P['C24'] = UP & DOJI2 & DOJI1 & DOJI & (h1 > h2) & (h1 > h)
    P['C25'] = (UP & LONG2 & sb(bull,2) & LONG1 & bull1 & (c1 > h2)
                & bull0 & (R1 > 0) & (np.abs(c - c1) <= 0.25*R1)
                & (l >= l1 - 0.1*R1))
    P['C26'] = (DOWN & LONG2 & bear2 & bull1 & (c1 < l2)
                & bull0 & (R1 > 0) & (np.abs(c - c1) <= 0.25*R1)
                & (h <= h1 + 0.1*R1))
    P['C27'] = DOWN & LONG2 & bear2 & bear1 & (c1 < l2) & bear0 & (c < c1) & (l < l1)
    P['C28'] = UP & LONG1 & bull1 & LONG0 & bear0 & (B1 > 0) & (np.abs(c - c1) <= 0.1*B1)
    P['C29'] = SMALL & (U >= 2*np.maximum(B, EPS)) & (W >= 2*np.maximum(B, EPS))
    P['C30'] = LONG0 & bull0
    P['C31'] = LONG0 & bear0
    P['C32'] = (UP & bear2 & bear1 & bear0 & LONG2 & LONG1 & LONG0
                & (B2 > 0) & (np.abs(o1 - c2) <= 0.1*B2)
                & (B1 > 0) & (np.abs(o - c1) <= 0.1*B1)
                & (s(R,2) > 0) & (c2 - l2 <= 0.1*s(R,2))
                & (R1 > 0) & (c1 - l1 <= 0.1*R1)
                & (R > 0) & (c - l <= 0.1*R)
                & (c1 < c2) & (c < c1))
    P['C33'] = DOWN & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B) & bull0
    P['C34'] = DOWN & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B) & bear0
    P['C35'] = DOWN & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B) & bull0
    P['C36'] = UP & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B) & bear0
    P['C37'] = bear1 & bull0 & (o <= c1) & (c > o1) & LONG0
    P['C38'] = bull1 & bear0 & (o >= c1) & (c < o1) & LONG0
    P['C39'] = DOWN & LONG1 & bear1 & bull0 & (c > c1 + 0.75*B1)
    P['C40'] = UP & LONG1 & bull1 & bear0 & (h > h1) & (c < o1 + 0.25*B1)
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
 'C25': ('Bullish Side-by-Side White Lines','CONT-BULL',True), 'C26': ('Bearish Side-by-Side White Lines','CONT-BEAR',True),
 'C27': ('Two Black Gapping Candles','CONT-BEAR',True), 'C28': ('Bearish Meeting Lines','BEAR',False),
 'C29': ('High-Wave Candle','NEUT',False), 'C30': ('Long White Line','BULL',False),
 'C31': ('Long Black Line','BEAR',False), 'C32': ('Three Identical Crows','BEAR',False),
 'C33': ('White Hammer','BULL',False), 'C34': ('Black Hammer','BULL',False),
 'C35': ('White Inverted Hammer','BULL',False), 'C36': ('Black Shooting Star','BEAR',False),
 'C37': ('Bullish Engulfing — Long','BULL',False), 'C38': ('Bearish Engulfing — Long','BEAR',False),
 'C39': ('Piercing Line — Deep','BULL',False), 'C40': ('Dark Cloud Cover — Deep','BEAR',False),
}
META = {**META60, **META40}
GAP_PATTERNS = {'B09','B12','S06','S10','S11','S13','S17','A09','A10','A12','A19','A20','A21',
                'C01','C02','C13','C14','C21','C22','C25','C26','C27'}
# strict_gap_n per task = count of bars where open[i] != close[i-1] (global per TF).
# Literal strict gaps (open beyond prior H/L) tracked separately as diagnostics.

def resample(t, o, h, l, c, v, bucket_ms):
    """Group 1h bars into epoch-aligned buckets; keep partial buckets.
    Returns (bt, bo, bh, bl, bc, bv, counts)."""
    b = ((t - 0) // bucket_ms) * bucket_ms  # epoch-aligned
    # restrict to window buckets
    idx = np.where((t >= WIN_START) & (t < WIN_END))[0]
    t, o, h, l, c, v, b = t[idx], o[idx], h[idx], l[idx], c[idx], v[idx], b[idx]
    ub, first = np.unique(b, return_index=True)
    # boundaries: positions of bucket starts in the sorted array
    bounds = np.concatenate([first, [len(t)]])
    bt = ub.astype(np.int64)
    bo = o[first]
    bh = np.array([h[bounds[k]:bounds[k+1]].max() for k in range(len(ub))])
    bl = np.array([l[bounds[k]:bounds[k+1]].min() for k in range(len(ub))])
    bc = c[bounds[1:]-1]
    bv = np.array([v[bounds[k]:bounds[k+1]].sum() for k in range(len(ub))])
    cnt = np.diff(bounds)
    return bt, bo, bh, bl, bc, bv, cnt

def cell_counts(idx, c):
    """Return (n, n4, up4, dn4, tie4, n1, up1, dn1, tie1, ok4_idx, d4)."""
    n = int(len(idx))
    ok4 = idx[idx + 4 < len(c)]
    d4 = c[ok4 + 4] - c[ok4]
    ok1 = idx[idx + 1 < len(c)]
    d1 = c[ok1 + 1] - c[ok1]
    return (n, int(len(ok4)), int((d4 > 0).sum()), int((d4 < 0).sum()), int((d4 == 0).sum()),
            int(len(ok1)), int((d1 > 0).sum()), int((d1 < 0).sum()), int((d1 == 0).sum()),
            ok4, d4)

def rates_from_counts(n, n4, up4, dn4, tie4, n1, up1, dn1, tie1, cls, base_up4, base_up1):
    out = {'n': n, 'n_4bar': n4, 'ties_4bar': tie4, 'n_1bar': n1, 'ties_1bar': tie1}
    out['up_4bar'] = up4/(up4+dn4) if (up4+dn4) else None
    out['down_4bar'] = dn4/(up4+dn4) if (up4+dn4) else None
    out['up_1bar'] = up1/(up1+dn1) if (up1+dn1) else None
    out['down_1bar'] = dn1/(up1+dn1) if (up1+dn1) else None
    if cls == 'NEUT':
        out['pos_4bar'] = None; out['pos_1bar'] = None
        out['base_up_4bar'] = base_up4; out['base_up_1bar'] = base_up1
        out['diff_4bar_pp'] = None
    else:
        if cls in ('BULL','CONT-BULL'):
            pos4 = out['up_4bar']; pos1 = out['up_1bar']
            b4, b1 = base_up4, base_up1
        else:
            pos4 = out['down_4bar']; pos1 = out['down_1bar']
            b4 = 1-base_up4 if base_up4 is not None else None
            b1 = 1-base_up1 if base_up1 is not None else None
        out['pos_4bar'] = pos4; out['pos_1bar'] = pos1
        out['base_pos_4bar'] = b4; out['base_pos_1bar'] = b1
        out['diff_4bar_pp'] = (pos4-b4)*100 if (pos4 is not None and b4 is not None) else None
        out['diff_1bar_pp'] = (pos1-b1)*100 if (pos1 is not None and b1 is not None) else None
    # raw counts (added for P3 downstream a-i aggregation / Wilson CIs)
    if cls == 'NEUT':
        out['pos_count_4bar'] = None; out['neg_count_4bar'] = None
        out['pos_count_1bar'] = None; out['neg_count_1bar'] = None
        out['base_pos_count_4bar'] = None; out['base_pos_count_1bar'] = None
    else:
        if cls in ('BULL','CONT-BULL'):
            out['pos_count_4bar'] = up4; out['neg_count_4bar'] = dn4
            out['pos_count_1bar'] = up1; out['neg_count_1bar'] = dn1
        else:
            out['pos_count_4bar'] = dn4; out['neg_count_4bar'] = up4
            out['pos_count_1bar'] = dn1; out['neg_count_1bar'] = up1
        out['base_pos_count_4bar'] = None; out['base_pos_count_1bar'] = None
    out['split_4bar'] = None
    return out

def run_tf(tf, bucket_ms, coins):
    bars = {}; mismatch = {}; literal_gap = {}; partial = {}
    base_per_coin = {}
    g_base_num4 = [0,0]; g_base_num1 = [0,0]
    gacc = {pid: {'n':0,'n4':0,'up4':0,'dn4':0,'tie4':0,'n1':0,'up1':0,'dn1':0,'tie1':0,'events':[]}
            for pid in META}
    # per-pattern per-coin best (top coin) + BTC/ETH/BNB cells
    keep = {pid: {} for pid in META}   # pid -> {coin: celldict}
    top = {pid: (None, -1, None) for pid in META}  # pid -> (coin, n, celldict)
    per_coin_n = {pid: {} for pid in META}
    for ci, coin in enumerate(coins):
        root = NEW_ROOT if coin in NEW76 else OLD_ROOT
        t1, o1, h1, l1, c1, v1 = load_klines_root(coin, '1h', root)
        bt, bo, bh, bl, bc, bv, cnt = resample(t1, o1, h1, l1, c1, v1, bucket_ms)
        n = len(bc)
        bars[coin] = n
        partial[coin] = [int(bt[k]) for k in range(n) if cnt[k] != bucket_ms//3600000]
        mismatch[coin] = int((bo[1:] != bc[:-1]).sum()) if n > 1 else 0
        literal_gap[coin] = int(((bo[1:] > bh[:-1]) | (bo[1:] < bl[:-1])).sum()) if n > 1 else 0
        if n < 30:
            print(f'{tf} {coin}: only {n} bars, skipped pattern eval', flush=True)
            continue
        x = Ctx(bo, bh, bl, bc)
        P = {**patterns60(x), **patterns40(x)}
        d4 = bc[4:] - bc[:-4]
        up4 = int((d4 > 0).sum()); dn4 = int((d4 < 0).sum())
        d1 = bc[1:] - bc[:-1]
        up1 = int((d1 > 0).sum()); dn1 = int((d1 < 0).sum())
        bup4 = up4/(up4+dn4) if (up4+dn4) else None
        bup1 = up1/(up1+dn1) if (up1+dn1) else None
        base_per_coin[coin] = {'up_4bar': bup4, 'up_1bar': bup1,
                               'n_4bar': up4+dn4, 'n_1bar': up1+dn1}
        g_base_num4[0] += up4; g_base_num4[1] += dn4
        g_base_num1[0] += up1; g_base_num1[1] += dn1
        for pid, mask in P.items():
            idx = np.where(mask)[0]
            cls = META[pid][1]
            cc = cell_counts(idx, bc)
            cell = rates_from_counts(*cc[:9], cls, bup4, bup1)
            per_coin_n[pid][coin] = cell['n']
            g = gacc[pid]
            g['n'] += cell['n']; g['n4'] += cell['n_4bar']
            g['up4'] += cc[2]; g['dn4'] += cc[3]; g['tie4'] += cc[4]
            g['n1'] += cell['n_1bar']; g['up1'] += cc[6]; g['dn1'] += cc[7]; g['tie1'] += cc[8]
            ok4, d4p = cc[9], cc[10]
            g['events'].extend(zip(bt[ok4].tolist(), np.sign(d4p).tolist()))
            if coin in ('BTC','ETH','BNB'):
                keep[pid][coin] = cell
            if cell['n'] > top[pid][1]:
                top[pid] = (coin, cell['n'], cell)
        if (ci+1) % 25 == 0:
            print(f'{tf}: {ci+1}/200 coins done', flush=True)
    g_up4 = g_base_num4[0]/sum(g_base_num4)
    g_up1 = g_base_num1[0]/sum(g_base_num1)
    total_mismatch = sum(mismatch.values())
    total_litgap = sum(literal_gap.values())
    out_patterns = {}
    for pid, (name, cls, adapted) in META.items():
        g = gacc[pid]
        cell = rates_from_counts(g['n'], g['n4'], g['up4'], g['dn4'], g['tie4'],
                                 g['n1'], g['up1'], g['dn1'], g['tie1'], cls, g_up4, g_up1)
        # global split-sample
        split = None
        if cell.get('diff_4bar_pp') is not None and cell['diff_4bar_pp'] >= 5 and g['n'] >= 100 and g['n4'] >= 100:
            ev = sorted(g['events'], key=lambda e: e[0])
            k = int(round(0.7*len(ev)))
            def rate(evs):
                u = sum(1 for _, s in evs if s > 0); d = sum(1 for _, s in evs if s < 0)
                if cls in ('BULL','CONT-BULL'):
                    return u/(u+d) if (u+d) else None
                return d/(u+d) if (u+d) else None
            split = {'first70': rate(ev[:k]), 'last30': rate(ev[k:]),
                     'n_first70': k, 'n_last30': len(ev)-k}
        cell['split_4bar'] = split
        pc = dict(keep[pid])
        tcoin, tn, tcell = top[pid]
        if tcoin is not None and tcoin not in pc:
            pc[tcoin] = tcell
        notes = ''
        if pid in GAP_PATTERNS:
            notes = ('ADAPTED: strict gap impossible in crypto; strict_gap_n = bars with '
                     'open != prev close (global per TF, see top level).')
        if pid in ('A19','A20'):
            notes += ' PROXY definition (see definitions.md).'
        if pid in ('B17','A17'):
            notes = ('ADAPTED: same-open vacuous in crypto; strict version (i-1 DOJI) '
                     'not separately counted here.')
        out_patterns[pid] = {
            'name': name, 'class': cls, 'adapted': adapted,
            'global': cell,
            'per_coin': pc,
            'top_coin': tcoin, 'top_coin_n': tn,
            'strict_gap_n': total_mismatch if pid in GAP_PATTERNS else None,
            'notes': notes.strip(),
        }
    result = {
        'timeframe': tf,
        'window': ['2024-03-01', '2026-11-27'],
        'resample': ('1d: calendar-day buckets 00:00 UTC from 1h; 3d: epoch-aligned 72h buckets. '
                     'Partial first/last buckets kept; per-coin partial bucket open-times (ms) in partial_buckets. '
                     'Universe is the 200 FULL-COVERAGE coins only (124 old + 76 new); RED is not in it, so its '
                     '2025-03-06 source hole is irrelevant here.'),
        'coins': coins,
        'bars_per_coin': bars,
        'partial_buckets': partial,
        'open_eq_prev_close_mismatches': mismatch,
        'open_eq_prev_close_mismatches_total': total_mismatch,
        'literal_gap_beyond_prior_range_total': total_litgap,
        'literal_gap_beyond_prior_range_per_coin': literal_gap,
        'base_rates': {
            'global': {'up_4bar': g_up4, 'up_1bar': g_up1,
                       'n_4bar': sum(g_base_num4), 'n_1bar': sum(g_base_num1)},
            'per_coin': base_per_coin,
        },
        'patterns': out_patterns,
    }
    with open(f'{BASE}/results_{tf}.json', 'w') as f:
        json.dump(result, f, indent=1)
    print(f'{tf}: WROTE results_{tf}.json  bars total={sum(bars.values())} '
          f'base up4={g_up4:.4f} up1={g_up1:.4f} mismatch={total_mismatch} litgap={total_litgap}', flush=True)
    return result

def main():
    coins124 = ("1INCH AAVE ALGO AR ARB ATM AXS BAT BNB BONK BTC CAKE CHZ COMP CRV DASH DCR DODO DUSK ENJ ENS ETH FET FIL FLOKI GMX GNO GRT HOT ICP IMX INJ JST JUP LINK LPT LUNC MANA NEO OP PENDLE PEPE POLYX PORTAL PYTH QNT RIF RSR SAND SFP SHIB SNX SOL STRK SUI SUN SUSHI SYN THETA TRX TWT UNI VET WIN WLD XVS ZEC ZRX XRP DOGE ADA XLM BCH NEAR LTC AVAX HBAR DOT ETC RAY ATOM NEXO STX APT PROM REQ OG AVA BNT CVX ASR BTTC YFI MAGIC DIA ZEN BEAMX XVG GALA APE MAV AMP JASMY ID GTC GMT C98 ONE AXL TLM LDO ANKR SLP CVC SUPER XEC CFX IOTA XTZ RUNE GLM SEI JTO TIA").split()
    coins76 = ("DEXE NMR EGLD ARKM QTUM DYDX GAS FTT CELO TFUEL ACH ORDI MINA KSM EDU DGB XNO ADX PHA STEEM QKC PUNDIX ONG ARK KNC T ONT MTL TRB PEOPLE ARPA POWR PORTO MBL LAZIO ALPINE HIVE LUNA BAND MEME JOE ZIL TKO ILV XAI ALT BLUR WOO ALICE AI OGN QI AUDIO SPELL CYBER SKL RLC COTI UMA DYM ASTR API3 MOVR CELR RAD MANTA GLMR ACE SC BEL FLUX IOTX LSK 1000SATS CTSI FLOW").split()
    # cross-check vs selection files (asserts, not silent trust)
    sel = json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/fullwindow-76.json'))
    assert [x['symbol'] for x in sel['selected']] == coins76 or set(x['symbol'] for x in sel['selected']) == set(coins76), '76 mismatch vs fullwindow-76.json'
    md = open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/fullwindow-76.md').read()
    sec1 = md.split('The 124:')[1].split('The 76 partial')[0]
    assert set(re.findall(r'[A-Z0-9]+', sec1)) == set(coins124), '124 mismatch vs fullwindow-76.md §1'
    global NEW76
    NEW76 = set(coins76)
    coins = coins124 + coins76
    assert len(coins) == 200 and len(set(coins)) == 200, len(coins)
    assert not (set(coins124) & set(coins76))
    run_tf('1d', 24*3600*1000, coins)
    run_tf('3d', 72*3600*1000, coins)

if __name__ == '__main__':
    main()
