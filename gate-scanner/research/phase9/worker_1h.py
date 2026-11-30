#!/usr/bin/env python3
"""Phase 9 worker — 1h timeframe. Implements definitions.md exactly.

60 candlestick patterns, GLOBAL (pooled 24 coins) + PER-COIN scopes.
Primary outcome: sign of C[i+4]-C[i]; secondary: C[i+1]-C[i].
Ties excluded from rate denominators, counted in n_ties.
"""
import sys, json, math
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np

OUT = '/home/hatch/workspace/gate-scanner/research/phase9'
EPS = 1e-12
START = 25  # safe start: LONG(i-4) needs i-4>=20, UP/DOWN needs i>=6

# ---------------------------------------------------------------- primitives
def primitives(o, h, l, c):
    B = np.abs(c - o)
    R = h - l
    U = h - np.maximum(o, c)
    W = np.minimum(o, c) - l
    n = len(c)
    # LONG(k): B[k] >= 2*median(B[k-20:k])
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw, axis=1)[:n - 20]  # windows starting 0..n-21
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2.0 * med20[20:]
    SMALL = (R > 0) & (B <= R / 3.0)
    DOJI = (R > 0) & (B <= 0.10 * R)
    UP = np.zeros(n, dtype=bool); DOWN = np.zeros(n, dtype=bool)
    UP[6:] = c[5:-1] > c[:-6]      # UP(i): C[i-1] > C[i-6]
    DOWN[6:] = c[5:-1] < c[:-6]
    return B, R, U, W, LONG, SMALL, DOJI, UP, DOWN

# short-hands on shifted arrays (all take idx array)
def bull(c, o, k):  return c[k] > o[k]
def bear(c, o, k):  return c[k] < o[k]

# ---------------------------------------------------------------- patterns
# Each fn(P, i) -> bool mask over candidate index array i. P = dict of arrays.
def p_B01(P, i):
    o, c = P['o'], P['c']
    return bear(c, o, i-1) & bull(c, o, i) & (o[i] < c[i-1]) & (c[i] > o[i-1])
def p_B02(P, i):
    B, R, U, W = P['B'], P['R'], P['U'], P['W']
    return P['DOWN'][i] & P['SMALL'][i] & (W[i] >= 2*np.maximum(B[i], EPS)) & (U[i] <= B[i])
def p_B03(P, i):
    o, c = P['o'], P['c']
    return P['DOWN'][i] & bear(c, o, i-2) & P['SMALL'][i-1] & bull(c, o, i) & (c[i] > (o[i-2]+c[i-2])/2)
def p_B04(P, i):
    o, c = P['o'], P['c']
    return P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & bull(c, o, i) & (c[i] > (o[i-1]+c[i-1])/2)
def p_B05(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & bull(c, o, i)
            & (o[i] > c[i-1]) & (c[i] < o[i-1]) & (B[i] < B[i-1]))
def p_B06(P, i):
    o, c, B, U = P['o'], P['c'], P['B'], P['U']
    return (P['DOWN'][i] & bull(c, o, i-2) & bull(c, o, i-1) & bull(c, o, i)
            & P['LONG'][i-2] & P['LONG'][i-1] & P['LONG'][i]
            & (o[i-1] > o[i-2]) & (o[i-1] < c[i-2]) & (o[i] > o[i-1]) & (o[i] < c[i-1])
            & (c[i-1] > c[i-2]) & (c[i] > c[i-1])
            & (U[i-2] <= B[i-2]) & (U[i-1] <= B[i-1]) & (U[i] <= B[i]))
def p_B07(P, i):
    B, U, W = P['B'], P['U'], P['W']
    return P['DOWN'][i] & P['SMALL'][i] & (U[i] >= 2*np.maximum(B[i], EPS)) & (W[i] <= B[i])
def p_B08(P, i):
    R, U, W = P['R'], P['U'], P['W']
    return P['DOWN'][i] & P['DOJI'][i] & (W[i] >= 0.5*R[i]) & (U[i] <= 0.1*R[i])
def p_B09(P, i):
    o, c, h, l, R = P['o'], P['c'], P['h'], P['l'], P['R']
    return (P['DOWN'][i] & P['LONG'][i-2] & bear(c, o, i-2) & P['DOJI'][i-1]
            & (h[i-1] <= l[i-2] + 0.25*R[i-2]) & P['LONG'][i] & bull(c, o, i)
            & (l[i] >= h[i-1]) & (c[i] > o[i-2]))
def p_B10(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & P['LONG'][i-2] & bear(c, o, i-2) & bull(c, o, i-1)
            & (c[i-1] > (o[i-2]+c[i-2])/2) & bull(c, o, i) & (c[i] > o[i-2]))
def p_B11(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & bear(c, o, i-2) & bull(c, o, i-1)
            & (o[i-1] < c[i-2]) & (c[i-1] > o[i-2]) & bull(c, o, i) & (c[i] > c[i-1]))
def p_B12(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & P['LONG'][i] & bull(c, o, i)
            & (c[i] > o[i-1]) & (B[i] >= B[i-1]))
def p_B13(P, i):
    o, c, l, R = P['o'], P['c'], P['l'], P['R']
    return P['DOWN'][i] & bear(c, o, i-1) & bull(c, o, i) & (np.abs(l[i]-l[i-1]) <= 0.1*R[i-1])
def _methods(P, i, first_bull):
    """Shared Rising/Falling Three Methods + Mat Hold core (excl. close-order partition)."""
    o, c, h, l = P['o'], P['c'], P['h'], P['l']
    if first_bull:
        return (P['UP'][i] & P['LONG'][i-4] & bull(c, o, i-4)
                & bear(c, o, i-3) & bear(c, o, i-2) & bear(c, o, i-1)
                & (h[i-3] < h[i-4]) & (l[i-3] > l[i-4])
                & (h[i-2] < h[i-4]) & (l[i-2] > l[i-4])
                & (h[i-1] < h[i-4]) & (l[i-1] > l[i-4])
                & P['LONG'][i] & bull(c, o, i) & (c[i] > h[i-4]))
    else:
        return (P['DOWN'][i] & P['LONG'][i-4] & bear(c, o, i-4)
                & bull(c, o, i-3) & bull(c, o, i-2) & bull(c, o, i-1)
                & (h[i-3] < h[i-4]) & (l[i-3] > l[i-4])
                & (h[i-2] < h[i-4]) & (l[i-2] > l[i-4])
                & (h[i-1] < h[i-4]) & (l[i-1] > l[i-4])
                & P['LONG'][i] & bear(c, o, i) & (c[i] < l[i-4]))
def p_B14(P, i):
    c = P['c']
    return _methods(P, i, True) & ~((c[i-3] > c[i-2]) & (c[i-2] > c[i-1]))
def p_B15(P, i):
    o, c, l = P['o'], P['c'], P['l']
    return (P['DOWN'][i] & P['LONG'][i-3] & bear(c, o, i-3) & P['LONG'][i-2] & bear(c, o, i-2)
            & P['SMALL'][i-1] & (l[i-1] < l[i-2])
            & P['LONG'][i] & bear(c, o, i)
            & (o[i] > np.maximum(o[i-1], c[i-1])) & (c[i] < np.minimum(o[i-1], c[i-1])))
def p_B16(P, i):
    c = P['c']
    return _methods(P, i, True) & (c[i-3] > c[i-2]) & (c[i-2] > c[i-1])
def p_B17(P, i):
    o, c = P['o'], P['c']
    return P['UP'][i] & bear(c, o, i-1) & bull(c, o, i) & (c[i] > o[i-1])
def p_B18(P, i):
    o, c, h, l, R = P['o'], P['c'], P['h'], P['l'], P['R']
    return (P['DOWN'][i] & P['LONG'][i] & bull(c, o, i)
            & (o[i]-l[i] <= 0.1*R[i]) & (h[i]-c[i] <= 0.1*R[i]))
def p_B19(P, i):
    o, c = P['o'], P['c']
    return (P['UP'][i] & P['LONG'][i-3] & bull(c, o, i-3) & P['LONG'][i-2] & bull(c, o, i-2)
            & P['LONG'][i-1] & bull(c, o, i-1) & P['LONG'][i] & bear(c, o, i) & (c[i] < o[i-3]))
def p_B20(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & P['LONG'][i-4] & bear(c, o, i-4) & P['LONG'][i-3] & bear(c, o, i-3)
            & P['LONG'][i-2] & bear(c, o, i-2) & P['SMALL'][i-1] & P['LONG'][i] & bull(c, o, i))
def p_B21(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & P['LONG'][i] & bull(c, o, i)
            & (np.abs(c[i]-c[i-1]) <= 0.1*B[i-1]))
def p_S01(P, i):
    o, c = P['o'], P['c']
    return bull(c, o, i-1) & bear(c, o, i) & (o[i] > c[i-1]) & (c[i] < o[i-1])
def p_S02(P, i):
    o, c, h, l, R = P['o'], P['c'], P['h'], P['l'], P['R']
    return (P['UP'][i] & P['LONG'][i] & bear(c, o, i)
            & (h[i]-o[i] <= 0.1*R[i]) & (c[i]-l[i] <= 0.1*R[i]))
def p_S03(P, i):
    o, c, B, U = P['o'], P['c'], P['B'], P['U']
    return (P['UP'][i] & bear(c, o, i-2) & bear(c, o, i-1) & bear(c, o, i)
            & P['LONG'][i-2] & P['LONG'][i-1] & P['LONG'][i]
            & (o[i-1] > c[i-2]) & (o[i-1] < o[i-2]) & (o[i] > c[i-1]) & (o[i] < o[i-1])
            & (c[i-1] < c[i-2]) & (c[i] < c[i-1])
            & (U[i-2] <= B[i-2]) & (U[i-1] <= B[i-1]) & (U[i] <= B[i]))
def p_S04(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & P['LONG'][i-3] & bear(c, o, i-3) & P['LONG'][i-2] & bear(c, o, i-2)
            & P['LONG'][i-1] & bear(c, o, i-1) & P['LONG'][i] & bull(c, o, i) & (c[i] > o[i-3]))
def p_S05(P, i):
    B, U, W = P['B'], P['U'], P['W']
    return P['UP'][i] & P['SMALL'][i] & (W[i] >= 2*np.maximum(B[i], EPS)) & (U[i] <= B[i])
def p_S06(P, i):
    o, c, h = P['o'], P['c'], P['h']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & P['SMALL'][i-1] & bear(c, o, i-1)
            & (h[i-1] > h[i-2]) & bear(c, o, i) & (c[i] < c[i-1]))
def p_S07(P, i):
    o, c = P['o'], P['c']
    return P['UP'][i] & bull(c, o, i-2) & P['SMALL'][i-1] & bear(c, o, i) & (c[i] < (o[i-2]+c[i-2])/2)
def p_S08(P, i):
    B, U, W = P['B'], P['U'], P['W']
    return P['UP'][i] & P['SMALL'][i] & (U[i] >= 2*np.maximum(B[i], EPS)) & (W[i] <= B[i])
def p_S09(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['UP'][i] & P['LONG'][i-1] & bull(c, o, i-1) & bear(c, o, i)
            & (o[i] < c[i-1]) & (c[i] > o[i-1]) & (B[i] < B[i-1]))
def p_S10(P, i):
    o, c, h = P['o'], P['c'], P['h']
    return P['UP'][i] & P['LONG'][i-1] & bull(c, o, i-1) & P['DOJI'][i] & (h[i] > h[i-1])
def p_S11(P, i):
    o, c, h, l, R = P['o'], P['c'], P['h'], P['l'], P['R']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & P['DOJI'][i-1]
            & (l[i-1] >= h[i-2] - 0.25*R[i-2]) & P['LONG'][i] & bear(c, o, i)
            & (h[i] <= l[i-1]) & (c[i] < o[i-2]))
def p_S12(P, i):
    o, c, h, R = P['o'], P['c'], P['h'], P['R']
    return P['UP'][i] & bull(c, o, i-1) & bear(c, o, i) & (np.abs(h[i]-h[i-1]) <= 0.1*R[i-1])
def p_S13(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['UP'][i] & P['LONG'][i-1] & bull(c, o, i-1) & P['LONG'][i] & bear(c, o, i)
            & (c[i] < o[i-1]) & (B[i] >= B[i-1]))
def p_S14(P, i):
    o, c = P['o'], P['c']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & bear(c, o, i-1)
            & (c[i-1] < (o[i-2]+c[i-2])/2) & bear(c, o, i) & (c[i] < o[i-2]))
def p_S15(P, i):
    o, c = P['o'], P['c']
    return (P['UP'][i] & bull(c, o, i-2) & bear(c, o, i-1)
            & (o[i-1] > c[i-2]) & (c[i-1] < o[i-2]) & bear(c, o, i) & (c[i] < c[i-1]))
def p_S16(P, i):
    c = P['c']
    return _methods(P, i, False) & (c[i-3] < c[i-2]) & (c[i-2] < c[i-1])
def p_S17(P, i):
    o, c, h = P['o'], P['c'], P['h']
    return (P['UP'][i] & P['LONG'][i-1] & bull(c, o, i-1) & bear(c, o, i)
            & (h[i] > h[i-1]) & (c[i] < (o[i-1]+c[i-1])/2))
def p_A01(P, i):
    return P['DOJI'][i]
def p_A02(P, i):
    R, U, W = P['R'], P['U'], P['W']
    return P['UP'][i] & P['DOJI'][i] & (U[i] >= 0.5*R[i]) & (W[i] <= 0.1*R[i])
def p_A03(P, i):
    B, U, W = P['B'], P['U'], P['W']
    return P['SMALL'][i] & (U[i] >= B[i]) & (W[i] >= B[i])
def p_A04(P, i):
    o, c, B, R = P['o'], P['c'], P['B'], P['R']
    return bull(c, o, i) & (R[i] > 0) & (B[i] >= 0.95*R[i])
def p_A05(P, i):
    o, c, B, R = P['o'], P['c'], P['B'], P['R']
    return bear(c, o, i) & (R[i] > 0) & (B[i] >= 0.95*R[i])
def p_A06(P, i):
    c = P['c']
    return _methods(P, i, False) & ~((c[i-3] < c[i-2]) & (c[i-2] < c[i-1]))
def p_A07(P, i):
    o, c = P['o'], P['c']
    return P['DOWN'][i] & bear(c, o, i-2) & P['DOJI'][i-1] & bull(c, o, i) & (c[i] > (o[i-2]+c[i-2])/2)
def p_A08(P, i):
    o, c = P['o'], P['c']
    return P['UP'][i] & bull(c, o, i-2) & P['DOJI'][i-1] & bear(c, o, i) & (c[i] < (o[i-2]+c[i-2])/2)
def p_A09(P, i):
    o, c = P['o'], P['c']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & P['LONG'][i-1] & bull(c, o, i-1)
            & bear(c, o, i) & (o[i-2] < c[i]) & (c[i] < c[i-1]))
def p_A10(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & P['LONG'][i-2] & bear(c, o, i-2) & P['LONG'][i-1] & bear(c, o, i-1)
            & bull(c, o, i) & (c[i-1] < c[i]) & (c[i] < o[i-2]))
def p_A11(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & bear(c, o, i) & P['SMALL'][i]
            & (o[i] < o[i-1]) & (c[i] > c[i-1]) & (B[i] <= 0.5*B[i-1]))
def p_A12(P, i):
    o, c, h = P['o'], P['c'], P['h']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & P['SMALL'][i-1] & bear(c, o, i-1)
            & (h[i-1] > h[i-2]) & bear(c, o, i) & (c[i] < c[i-1]) & (c[i] > o[i-2]))
def p_A13(P, i):
    o, c, R = P['o'], P['c'], P['R']
    mx = np.maximum.reduce([c[i-3], c[i-2], c[i-1]])
    mn = np.minimum.reduce([c[i-3], c[i-2], c[i-1]])
    return (P['DOWN'][i] & P['LONG'][i-4] & bear(c, o, i-4)
            & P['SMALL'][i-3] & P['SMALL'][i-2] & P['SMALL'][i-1]
            & ((mx - mn) <= 0.3*R[i-4]) & P['LONG'][i] & bull(c, o, i))
def p_A14(P, i):
    o, c, R = P['o'], P['c'], P['R']
    mx = np.maximum.reduce([c[i-3], c[i-2], c[i-1]])
    mn = np.minimum.reduce([c[i-3], c[i-2], c[i-1]])
    return (P['UP'][i] & P['LONG'][i-4] & bull(c, o, i-4)
            & P['SMALL'][i-3] & P['SMALL'][i-2] & P['SMALL'][i-1]
            & ((mx - mn) <= 0.3*R[i-4]) & P['LONG'][i] & bear(c, o, i))
def p_A15(P, i):
    o, c, B, R, U = P['o'], P['c'], P['B'], P['R'], P['U']
    return (P['UP'][i] & bull(c, o, i-2) & bull(c, o, i-1) & bull(c, o, i)
            & (B[i-2] >= 0.5*R[i-2]) & (B[i-1] >= 0.5*R[i-1]) & (B[i] >= 0.5*R[i])
            & (B[i-2] > B[i-1]) & (B[i-1] > B[i])
            & (U[i-2] >= 0.5*B[i-2]) & (U[i-1] >= 0.5*B[i-1]) & (U[i] >= 0.5*B[i]))
def p_A16(P, i):
    o, c, B, U = P['o'], P['c'], P['B'], P['U']
    return (P['UP'][i] & P['LONG'][i-2] & bull(c, o, i-2) & P['LONG'][i-1] & bull(c, o, i-1)
            & P['SMALL'][i] & bull(c, o, i) & (U[i] >= B[i]))
def p_A17(P, i):
    o, c = P['o'], P['c']
    return P['DOWN'][i] & bull(c, o, i-1) & bear(c, o, i) & (c[i] < o[i-1])
def p_A18(P, i):
    o, c, B = P['o'], P['c'], P['B']
    return (P['DOWN'][i] & bear(c, o, i-2) & bull(c, o, i-1) & bear(c, o, i)
            & (np.abs(c[i]-c[i-2]) <= 0.1*B[i-2]))
def p_A19(P, i):
    o, c, h = P['o'], P['c'], P['h']
    return P['UP'][i] & bull(c, o, i-1) & P['LONG'][i] & bull(c, o, i) & (c[i] > h[i-1])
def p_A20(P, i):
    o, c, l = P['o'], P['c'], P['l']
    return P['DOWN'][i] & bear(c, o, i-1) & P['LONG'][i] & bear(c, o, i) & (c[i] < l[i-1])
def p_A21(P, i):
    o, c, l = P['o'], P['c'], P['l']
    return P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & P['DOJI'][i] & (l[i] < l[i-1])
def p_A22(P, i):
    o, c = P['o'], P['c']
    return (P['DOWN'][i] & P['LONG'][i-1] & bear(c, o, i-1) & bull(c, o, i)
            & (c[i-1] < c[i]) & (c[i] < (o[i-1]+c[i-1])/2))

PATTERNS = [
    ("B01","Bullish Engulfing","BULL",False,p_B01,None),
    ("B02","Hammer","BULL",False,p_B02,None),
    ("B03","Morning Star","BULL",False,p_B03,None),
    ("B04","Piercing Line","BULL",True,p_B04,None),
    ("B05","Bullish Harami","BULL",False,p_B05,None),
    ("B06","Three White Soldiers","BULL",False,p_B06,None),
    ("B07","Inverted Hammer","BULL",False,p_B07,None),
    ("B08","Dragonfly Doji","BULL",False,p_B08,None),
    ("B09","Bullish Abandoned Baby","BULL",True,p_B09,lambda P,i: (P['o'][i-1] < P['l'][i-2]) & (P['o'][i] > P['h'][i-1])),
    ("B10","Three Inside Up","BULL",False,p_B10,None),
    ("B11","Three Outside Up","BULL",False,p_B11,None),
    ("B12","Bullish Kicker","BULL",True,p_B12,lambda P,i: P['o'][i] > P['h'][i-1]),
    ("B13","Tweezer Bottom","BULL",False,p_B13,None),
    ("B14","Rising Three Methods","CONT-BULL",False,p_B14,None),
    ("B15","Concealing Baby Swallow","BULL",True,p_B15,lambda P,i: P['o'][i-1] < P['l'][i-2]),
    ("B16","Mat Hold (bullish)","CONT-BULL",False,p_B16,None),
    ("B17","Bullish Separating Lines","CONT-BULL",True,p_B17,None),
    ("B18","Bullish Belt Hold","BULL",False,p_B18,None),
    ("B19","Three-Line Strike (bullish)","CONT-BULL",True,p_B19,None),
    ("B20","Ladder Bottom","BULL",False,p_B20,None),
    ("B21","Meeting Lines","BULL",False,p_B21,None),
    ("S01","Bearish Engulfing","BEAR",False,p_S01,None),
    ("S02","Bearish Belt Hold","BEAR",False,p_S02,None),
    ("S03","Three Black Crows","BEAR",False,p_S03,None),
    ("S04","Bearish Three-Line Strike","CONT-BEAR",True,p_S04,None),
    ("S05","Hanging Man","BEAR",False,p_S05,None),
    ("S06","Upside Gap Two Crows","BEAR",True,p_S06,lambda P,i: P['o'][i-1] > P['h'][i-2]),
    ("S07","Evening Star","BEAR",False,p_S07,None),
    ("S08","Shooting Star","BEAR",False,p_S08,None),
    ("S09","Bearish Harami","BEAR",False,p_S09,None),
    ("S10","Bearish Doji Star","BEAR",True,p_S10,lambda P,i: P['o'][i] > P['h'][i-1]),
    ("S11","Bearish Abandoned Baby","BEAR",True,p_S11,lambda P,i: (P['o'][i-1] > P['h'][i-2]) & (P['o'][i] < P['l'][i-1])),
    ("S12","Tweezer Top","BEAR",False,p_S12,None),
    ("S13","Bearish Kicker","BEAR",True,p_S13,lambda P,i: P['o'][i] < P['l'][i-1]),
    ("S14","Three Inside Down","BEAR",False,p_S14,None),
    ("S15","Three Outside Down","BEAR",False,p_S15,None),
    ("S16","Bearish Mat Hold","CONT-BEAR",False,p_S16,None),
    ("S17","Dark Cloud Cover","BEAR",True,p_S17,lambda P,i: P['o'][i] > P['h'][i-1]),
    ("A01","Doji (standard)","NEUT",False,p_A01,None),
    ("A02","Gravestone Doji","BEAR",False,p_A02,None),
    ("A03","Spinning Top","NEUT",False,p_A03,None),
    ("A04","White Marubozu","BULL",False,p_A04,None),
    ("A05","Black Marubozu","BEAR",False,p_A05,None),
    ("A06","Falling Three Methods","CONT-BEAR",False,p_A06,None),
    ("A07","Morning Doji Star","BULL",False,p_A07,None),
    ("A08","Evening Doji Star","BEAR",False,p_A08,None),
    ("A09","Upside Tasuki Gap","CONT-BULL",True,p_A09,lambda P,i: P['o'][i-1] > P['h'][i-2]),
    ("A10","Downside Tasuki Gap","CONT-BEAR",True,p_A10,lambda P,i: P['o'][i-1] < P['l'][i-2]),
    ("A11","Homing Pigeon","BULL",False,p_A11,None),
    ("A12","Two Crows","BEAR",True,p_A12,lambda P,i: P['o'][i-1] > P['h'][i-2]),
    ("A13","Tower Bottom","BULL",False,p_A13,None),
    ("A14","Tower Top","BEAR",False,p_A14,None),
    ("A15","Advance Block","BEAR",False,p_A15,None),
    ("A16","Deliberation (Stalled)","BEAR",False,p_A16,None),
    ("A17","Bearish Separating Lines","CONT-BEAR",True,p_A17,None),
    ("A18","Stick Sandwich","BULL",False,p_A18,None),
    ("A19","Rising Window","CONT-BULL",True,p_A19,lambda P,i: P['o'][i] > P['h'][i-1]),
    ("A20","Falling Window","CONT-BEAR",True,p_A20,lambda P,i: P['o'][i] < P['l'][i-1]),
    ("A21","Bullish Doji Star","BULL",True,p_A21,lambda P,i: P['o'][i] < P['l'][i-1]),
    ("A22","Thrusting Pattern","CONT-BEAR",False,p_A22,None),
]

# strict separating-lines version: i-1 DOJI + direction leg
def strict_sep(P, i, bull_side):
    o, c = P['o'], P['c']
    if bull_side:
        return P['DOJI'][i-1] & bull(c, o, i) & (c[i] > o[i-1])
    return P['DOJI'][i-1] & bear(c, o, i) & (c[i] < o[i-1])

# ---------------------------------------------------------------- stats
def rate(pos, denom):
    return (pos / denom) if denom > 0 else None

def cell_stats(occ_t, s4, s1):
    """occ_t: timestamps of occurrences; s4/s1: sign arrays (-1/0/1) with
    NaN where no outcome. Returns dict of counts/rates."""
    n = len(occ_t)
    m4 = ~np.isnan(s4); m1 = ~np.isnan(s1)
    n4, n1 = int(m4.sum()), int(m1.sum())
    up4 = int(((s4 == 1) & m4).sum()); dn4 = int(((s4 == -1) & m4).sum())
    up1 = int(((s1 == 1) & m1).sum()); dn1 = int(((s1 == -1) & m1).sum())
    t4 = n4 - up4 - dn4; t1 = n1 - up1 - dn1
    d4 = up4 + dn4; d1 = up1 + dn1
    return dict(n=n, n_4bar=n4, n_1bar=n1,
                up4=up4, dn4=dn4, ties_4bar=t4, up1=up1, dn1=dn1, ties_1bar=t1,
                up_4bar=rate(up4, d4), down_4bar=rate(dn4, d4),
                up_1bar=rate(up1, d1), down_1bar=rate(dn1, d1))

def split_stats(occ_t, s4, is_pos):
    """Split-sample 4-bar positive rate, first 70% / last 30% by time.
    is_pos: bool array aligned to s4 (True where outcome is positive)."""
    m = ~np.isnan(s4)
    tt, ss, pp = occ_t[m], s4[m], is_pos[m]
    order = np.argsort(tt, kind='stable')
    tt, ss, pp = tt[order], ss[order], pp[order]
    non_tie = ss != 0
    tt, pp = tt[non_tie], pp[non_tie]
    k = int(len(tt) * 0.7)
    if len(tt) == 0 or k == 0 or k == len(tt):
        return None
    return {"first70": rate(int(pp[:k].sum()), k),
            "last30": rate(int(pp[k:].sum()), len(tt) - k)}

def main():
    bars_per_coin = {}
    mismatches = {}
    strict_gap_bars = {}
    base_per_coin = {}
    # per-pattern storage: pid -> {coin -> (occ_t, s4, s1)}, plus strict counts
    pat_coin = {pid: {} for pid, *_ in PATTERNS}
    pat_strict = {pid: 0 for pid, *_ in PATTERNS}
    strict_sep_n = {"B17": 0, "A17": 0}
    global_base = {"up4": 0, "dn4": 0, "up1": 0, "dn1": 0, "n4": 0, "n1": 0}

    for coin in C.COINS:
        t, o, h, l, c, v = C.load_klines(coin, "1h")
        n = len(c)
        bars_per_coin[coin] = n
        mismatches[coin] = int((o[1:] != c[:-1]).sum())
        strict_gap_bars[coin] = int((((o[1:] > h[:-1]) | (o[1:] < l[:-1]))).sum())
        B, R, U, W, LONG, SMALL, DOJI, UP, DOWN = primitives(o, h, l, c)
        P = dict(o=o, h=h, l=l, c=c, B=B, R=R, U=U, W=W, LONG=LONG,
                 SMALL=SMALL, DOJI=DOJI, UP=UP, DOWN=DOWN)
        idx = np.arange(START, n)
        # base rates for this coin
        d4 = c[4:] - c[:-4]; d1 = c[1:] - c[:-1]
        b = dict(up4=int((d4 > 0).sum()), dn4=int((d4 < 0).sum()),
                 up1=int((d1 > 0).sum()), dn1=int((d1 < 0).sum()),
                 n4=len(d4), n1=len(d1))
        b["up_4bar"] = rate(b["up4"], b["up4"] + b["dn4"])
        b["up_1bar"] = rate(b["up1"], b["up1"] + b["dn1"])
        base_per_coin[coin] = b
        for k in ("up4", "dn4", "up1", "dn1", "n4", "n1"):
            global_base[k] += b[k]
        for pid, name, cls, adapted, fn, strict_fn in PATTERNS:
            mask = fn(P, idx)
            occ = idx[mask]
            s4 = np.full(len(occ), np.nan)
            s1 = np.full(len(occ), np.nan)
            ok4 = occ + 4 < n
            ok1 = occ + 1 < n
            s4[ok4] = np.sign(c[occ[ok4] + 4] - c[occ[ok4]])
            s1[ok1] = np.sign(c[occ[ok1] + 1] - c[occ[ok1]])
            pat_coin[pid][coin] = (t[occ], s4, s1)
            if strict_fn is not None:
                pat_strict[pid] += int((strict_fn(P, occ)).sum())
            if pid in strict_sep_n:
                strict_sep_n[pid] += int(strict_sep(P, occ, pid == "B17").sum())
        print(f"{coin}: {n} bars done", flush=True)

    g_up4 = rate(global_base["up4"], global_base["up4"] + global_base["dn4"])
    g_up1 = rate(global_base["up1"], global_base["up1"] + global_base["dn1"])
    base_rates = {
        "global": {"up_4bar": g_up4, "up_1bar": g_up1,
                   "n_4bar": global_base["n4"], "n_1bar": global_base["n1"],
                   "down_4bar": rate(global_base["dn4"], global_base["up4"] + global_base["dn4"]),
                   "down_1bar": rate(global_base["dn1"], global_base["up1"] + global_base["dn1"])},
        "per_coin": {coin: {"up_4bar": base_per_coin[coin]["up_4bar"],
                            "up_1bar": base_per_coin[coin]["up_1bar"],
                            "n_4bar": base_per_coin[coin]["n4"],
                            "n_1bar": base_per_coin[coin]["n1"],
                            "down_4bar": rate(base_per_coin[coin]["dn4"], base_per_coin[coin]["up4"] + base_per_coin[coin]["dn4"]),
                            "down_1bar": rate(base_per_coin[coin]["dn1"], base_per_coin[coin]["up1"] + base_per_coin[coin]["dn1"])}
                     for coin in C.COINS},
    }

    def pos_dir(cls):
        # +1 => positive is up; -1 => positive is down; 0 => NEUT
        if cls in ("BULL", "CONT-BULL"): return 1
        if cls in ("BEAR", "CONT-BEAR"): return -1
        return 0

    def build_cell(st, cls, base_up, base_dn, occ_t, s4):
        d = pos_dir(cls)
        cell = {"n": st["n"], "n_4bar": st["n_4bar"], "ties_4bar": st["ties_4bar"],
                "n_1bar": st["n_1bar"], "ties_1bar": st["ties_1bar"],
                "up_4bar": st["up_4bar"], "down_4bar": st["down_4bar"],
                "up_1bar": st["up_1bar"], "down_1bar": st["down_1bar"],
                "split_4bar": None}
        if d == 1:
            cell["pos_4bar"] = st["up_4bar"]; cell["pos_1bar"] = st["up_1bar"]
            base = base_up
        elif d == -1:
            cell["pos_4bar"] = st["down_4bar"]; cell["pos_1bar"] = st["down_1bar"]
            base = base_dn
        else:
            cell["pos_4bar"] = None; cell["pos_1bar"] = None
            base = None
        if d != 0 and base is not None and st["n"] >= 100 and cell["pos_4bar"] is not None \
                and (cell["pos_4bar"] - base) >= 0.05:
            is_pos = (s4 == d) if d == 1 else (s4 == -1)
            cell["split_4bar"] = split_stats(occ_t, s4, is_pos)
        return cell

    patterns_out = {}
    for pid, name, cls, adapted, fn, strict_fn in PATTERNS:
        # global: pool all coins, sort by time
        all_t = np.concatenate([pat_coin[pid][coin][0] for coin in C.COINS])
        all_s4 = np.concatenate([pat_coin[pid][coin][1] for coin in C.COINS])
        all_s1 = np.concatenate([pat_coin[pid][coin][2] for coin in C.COINS])
        order = np.argsort(all_t, kind='stable')
        all_t, all_s4, all_s1 = all_t[order], all_s4[order], all_s1[order]
        gst = cell_stats(all_t, all_s4, all_s1)
        gcell = build_cell(gst, cls, g_up4,
                           rate(global_base["dn4"], global_base["up4"] + global_base["dn4"]),
                           all_t, all_s4)
        per_coin = {}
        for coin in C.COINS:
            ct, cs4, cs1 = pat_coin[pid][coin]
            st = cell_stats(ct, cs4, cs1)
            bc = base_per_coin[coin]
            per_coin[coin] = build_cell(st, cls, bc["up_4bar"],
                                        rate(bc["dn4"], bc["up4"] + bc["dn4"]),
                                        ct, cs4)
        notes = ""
        if adapted:
            notes = "ADAPTED crypto definition (no literal gap required); strict-gap count measured directly."
        if pid in ("A19", "A20"):
            notes = "ADAPTED PROXY (not the textbook pattern): close extends beyond prior high/low. strict_gap_n measured directly."
        if pid in strict_sep_n:
            notes += f" Strict separating-lines version (i-1 DOJI) count: {strict_sep_n[pid]}."
        patterns_out[pid] = {
            "name": name, "class": cls, "adapted": adapted,
            "global": gcell, "per_coin": per_coin,
            "strict_gap_n": int(pat_strict[pid]) if strict_fn is not None else 0,
            "notes": notes,
        }

    out = {
        "timeframe": "1h",
        "window": ["2024-09-01", "2026-11-25"],
        "coins": list(C.COINS),
        "bars_per_coin": bars_per_coin,
        "open_eq_prev_close_mismatches": mismatches,
        "strict_gap_bars_per_coin": strict_gap_bars,
        "base_rates": base_rates,
        "patterns": patterns_out,
    }
    with open(f"{OUT}/results_1h.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote results_1h.json")

    # cross-check: BTC census patterns as % of bars
    btc_n = bars_per_coin["BTC"]
    for pid in ("S08", "S05", "B02", "B07", "B03"):
        g = patterns_out[pid]["per_coin"]["BTC"]
        print(f"CROSSCHECK BTC {pid} {patterns_out[pid]['name']}: n={g['n']} "
              f"({100*g['n']/btc_n:.2f}% of bars)")

if __name__ == "__main__":
    main()
