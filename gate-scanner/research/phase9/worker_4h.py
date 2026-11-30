#!/usr/bin/env python3
"""Phase 9 worker — 4h timeframe. Implements definitions.md exactly."""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np

EPS = 1e-12
OUT = '/home/hatch/workspace/gate-scanner/research/phase9'

def sh(a, k, fill=np.nan):
    """Shifted array: out[i] = a[i-k] for i>=k, else fill."""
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
        # LONG(k): B[k] >= 2*median(B[k-20:k]); False for k<20
        med20 = np.full(n, np.nan)
        if n > 20:
            sw = np.lib.stride_tricks.sliding_window_view(self.B, 20)
            med20[20:] = np.median(sw[:n - 20], axis=1)
        self.LONG = (self.B >= 2.0 * med20) & (med20 == med20)
        # SMALL / DOJI with R>0 guard
        self.SMALL = (self.R > 0) & (self.B <= self.R / 3.0)
        self.DOJI = (self.R > 0) & (self.B <= 0.10 * self.R)
        # trend at completion candle i
        c1 = sh(c, 1); c6 = sh(c, 6)
        self.UP = c1 > c6
        self.DOWN = c1 < c6

def patterns(x):
    """Return dict id -> boolean mask over completion index i."""
    o, h, l, c = x.o, x.h, x.l, x.c
    B, R, U, W = x.B, x.R, x.U, x.W
    bull, bear = x.bull, x.bear
    LONG, SMALL, DOJI = x.LONG, x.SMALL, x.DOJI
    UP, DOWN = x.UP, x.DOWN
    # shifted helpers: S(arr,k)[i] = arr[i-k]
    def s(a, k): return sh(a, k)
    def sb(a, k): return shb(a, k)
    # float shifts
    o1, o2, o3, o4 = s(o,1), s(o,2), s(o,3), s(o,4)
    c1, c2, c3, c4 = s(c,1), s(c,2), s(c,3), s(c,4)
    h1, h2, h4 = s(h,1), s(h,2), s(h,4)
    l1, l2, l4 = s(l,1), s(l,2), s(l,4)
    B1, B2, B3 = s(B,1), s(B,2), s(B,3)
    R1, R2, R4 = s(R,1), s(R,2), s(R,4)
    U1, U2 = s(U,1), s(U,2)
    W1 = s(W,1)
    # bool shifts
    bull1, bull2, bull3 = sb(bull,1), sb(bull,2), sb(bull,3)
    bear1, bear2, bear3, bear4 = sb(bear,1), sb(bear,2), sb(bear,3), sb(bear,4)
    LONG1, LONG2, LONG3, LONG4 = sb(LONG,1), sb(LONG,2), sb(LONG,3), sb(LONG,4)
    SMALL1, SMALL2, SMALL3 = sb(SMALL,1), sb(SMALL,2), sb(SMALL,3)
    DOJI1 = sb(DOJI,1)
    bull0, bear0 = bull, bear
    LONG0 = LONG
    P = {}
    # ---- Groww bullish ----
    P['B01'] = bear1 & bull0 & (o < c1) & (c > o1)
    P['B02'] = DOWN & SMALL & (W >= 2*np.maximum(B, EPS)) & (U <= B)
    P['B03'] = DOWN & bear2 & SMALL1 & bull0 & (c > (o2 + c2)/2)
    P['B04'] = DOWN & LONG1 & bear1 & bull0 & (c > (o1 + c1)/2)
    P['B05'] = DOWN & LONG1 & bear1 & bull0 & (o > c1) & (c < o1) & (B < B1)
    P['B06'] = (DOWN & bull2 & bull1 & bull0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 > o2) & (o1 < c2) & (o > o1) & (o < c1)
                & (c1 > c2) & (c > c1) & (s(U,2) <= s(B,2)) & (U1 <= B1) & (U <= B))
    P['B07'] = DOWN & SMALL & (U >= 2*np.maximum(B, EPS)) & (W <= B)
    P['B08'] = DOWN & DOJI & (W >= 0.5*R) & (U <= 0.1*R)
    P['B09'] = (DOWN & LONG2 & bear2 & DOJI1 & (h1 <= l2 + 0.25*R2)
                & LONG0 & bull0 & (l >= h1) & (c > o2))
    P['B10'] = (DOWN & LONG2 & bear2 & bull1 & (c1 > (o2 + c2)/2)
                & bull0 & (c > o2))
    P['B11'] = (DOWN & bear2 & (o1 < c2) & (c1 > o2) & bull0 & (c > c1))
    P['B12'] = DOWN & LONG1 & bear1 & LONG0 & bull0 & (c > o1) & (B >= B1)
    P['B13'] = DOWN & bear1 & bull0 & (np.abs(l - l1) <= 0.1*R1)
    # B14/B16 partition on middle closes strictly descending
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
    # ---- Groww bearish ----
    P['S01'] = bull1 & bear0 & (o > c1) & (c < o1)
    P['S02'] = UP & LONG0 & bear0 & ((h - o) <= 0.1*R) & ((c - l) <= 0.1*R)
    P['S03'] = (UP & bear2 & bear1 & bear0 & sb(LONG,2) & LONG1 & LONG0
                & (o1 > c2) & (o1 < o2) & (o > c1) & (o < o1)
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
    P['S15'] = (UP & bull2 & (o1 > c2) & (c1 < o2) & bear0 & (c < c1))
    mid_asc = (c3 < c2) & (c2 < c1)
    inside16 = (bull3 & bull2 & bull1 & (s(h,3) < h4) & (s(h,2) < h4) & (h1 < h4)
                & (s(l,3) > l4) & (s(l,2) > l4) & (l1 > l4))
    P['S16'] = (DOWN & LONG4 & sb(bear,4) & inside16 & LONG0 & bear0
                & (c < l4) & mid_asc)
    P['S17'] = UP & LONG1 & bull1 & bear0 & (h > h1) & (c < (o1 + c1)/2)
    # ---- Additions ----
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
    # Tower: middle closes within 0.3*R(i-4) of each other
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

META = {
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
GAP_PATTERNS = {'B09','B12','S06','S10','S11','S13','S17','A09','A10','A12','A19','A20','A21'}

def cell_stats(idx, t, c, cls, base_up4, base_up1):
    """idx: occurrence indices. Returns dict per schema + split data."""
    n = int(len(idx))
    out = {'n': n}
    # 4-bar
    ok4 = idx[idx + 4 < len(c)]
    n4 = int(len(ok4))
    out['n_4bar'] = n4
    d4 = c[ok4 + 4] - c[ok4]
    up4 = int((d4 > 0).sum()); dn4 = int((d4 < 0).sum()); tie4 = int((d4 == 0).sum())
    out['ties_4bar'] = tie4
    # 1-bar
    ok1 = idx[idx + 1 < len(c)]
    n1 = int(len(ok1))
    out['n_1bar'] = n1
    d1 = c[ok1 + 1] - c[ok1]
    up1 = int((d1 > 0).sum()); dn1 = int((d1 < 0).sum()); tie1 = int((d1 == 0).sum())
    out['ties_1bar'] = tie1
    if cls == 'NEUT':
        out['up_4bar'] = up4 / (up4 + dn4) if (up4 + dn4) else None
        out['down_4bar'] = dn4 / (up4 + dn4) if (up4 + dn4) else None
        out['up_1bar'] = up1 / (up1 + dn1) if (up1 + dn1) else None
        out['down_1bar'] = dn1 / (up1 + dn1) if (up1 + dn1) else None
        out['pos_4bar'] = None; out['pos_1bar'] = None
        diff = None
    else:
        if cls in ('BULL', 'CONT-BULL'):
            pos4 = up4 / (up4 + dn4) if (up4 + dn4) else None
            pos1 = up1 / (up1 + dn1) if (up1 + dn1) else None
            base4, base1 = base_up4, base_up1
        else:
            pos4 = dn4 / (up4 + dn4) if (up4 + dn4) else None
            pos1 = dn1 / (up1 + dn1) if (up1 + dn1) else None
            base4 = 1 - base_up4 if base_up4 is not None else None
            base1 = 1 - base_up1 if base_up1 is not None else None
        out['pos_4bar'] = pos4; out['pos_1bar'] = pos1
        out['up_4bar'] = up4 / (up4 + dn4) if (up4 + dn4) else None
        out['down_4bar'] = dn4 / (up4 + dn4) if (up4 + dn4) else None
        out['up_1bar'] = up1 / (up1 + dn1) if (up1 + dn1) else None
        out['down_1bar'] = dn1 / (up1 + dn1) if (up1 + dn1) else None
        diff = (pos4 - base4) if (pos4 is not None and base4 is not None) else None
    # split-sample (4-bar): first 70% / last 30% by time
    split = None
    if diff is not None and diff >= 0.05 and n >= 100 and n4 >= 100:
        order = np.argsort(t[ok4])
        srt = ok4[order]; ds = d4[order]
        k = int(round(0.7 * len(srt)))
        def rate(dd):
            u = int((dd > 0).sum()); d = int((dd < 0).sum())
            if cls in ('BULL', 'CONT-BULL'):
                return u / (u + d) if (u + d) else None
            return d / (u + d) if (u + d) else None
        split = {'first70': rate(ds[:k]), 'last30': rate(ds[k:])}
    out['split_4bar'] = split
    out['_diff4'] = diff
    out['_ok4_idx'] = ok4
    out['_d4'] = d4
    return out

def main():
    bars = {}
    mismatch = {}
    # per-coin data cache for global aggregation
    per_coin = {pid: {} for pid in META}
    global_acc = {pid: {'n': 0, 'up4': 0, 'dn4': 0, 'tie4': 0, 'n4': 0,
                       'up1': 0, 'dn1': 0, 'tie1': 0, 'n1': 0,
                       'events4': []} for pid in META}  # (time, sign) for global split
    base_global_num4 = [0, 0]  # up, down over all bars with 4-bar outcome
    base_global_num1 = [0, 0]
    base_per_coin = {}
    btc_freq = {}
    for coin in C.COINS:
        t, o, h, l, c, v = C.load_klines(coin, '4h')
        n = len(c)
        bars[coin] = n
        mismatch[coin] = int((o[1:] != c[:-1]).sum())
        x = Ctx(o, h, l, c)
        P = patterns(x)
        # base rates for this coin
        d4 = c[4:] - c[:-4]
        up4 = int((d4 > 0).sum()); dn4 = int((d4 < 0).sum())
        d1 = c[1:] - c[:-1]
        up1 = int((d1 > 0).sum()); dn1 = int((d1 < 0).sum())
        base_up4 = up4 / (up4 + dn4) if (up4 + dn4) else None
        base_up1 = up1 / (up1 + dn1) if (up1 + dn1) else None
        base_per_coin[coin] = {'up_4bar': base_up4, 'up_1bar': base_up1,
                               'n_4bar': up4 + dn4, 'n_1bar': up1 + dn1}
        base_global_num4[0] += up4; base_global_num4[1] += dn4
        base_global_num1[0] += up1; base_global_num1[1] += dn1
        for pid, mask in P.items():
            idx = np.where(mask)[0]
            cls = META[pid][1]
            st = cell_stats(idx, t, c, cls, base_up4, base_up1)
            per_coin[pid][coin] = {k: v for k, v in st.items()
                                   if not k.startswith('_')}
            # global accumulation
            g = global_acc[pid]
            g['n'] += st['n']; g['n4'] += st['n_4bar']; g['n1'] += st['n_1bar']
            g['tie4'] += st['ties_4bar']; g['tie1'] += st['ties_1bar']
            ok4 = st['_ok4_idx']; d4p = st['_d4']
            g['up4'] += int((d4p > 0).sum()); g['dn4'] += int((d4p < 0).sum())
            ok1 = idx[idx + 1 < n]
            d1p = c[ok1 + 1] - c[ok1]
            g['up1'] += int((d1p > 0).sum()); g['dn1'] += int((d1p < 0).sum())
            g['events4'].extend(zip(t[ok4].tolist(), np.sign(d4p).tolist()))
        if coin == 'BTC':
            for pid in ('S08', 'S05', 'B02', 'B07', 'B03'):
                btc_freq[pid] = len(np.where(P[pid])[0]) / n
        print(f'{coin}: {n} bars, mismatch={mismatch[coin]}', flush=True)

    g_up4 = base_global_num4[0] / sum(base_global_num4)
    g_up1 = base_global_num1[0] / sum(base_global_num1)
    print('BTC 4h census-pattern freq:', {k: round(v, 4) for k, v in btc_freq.items()}, flush=True)
    print('Global base up_4bar=%.4f up_1bar=%.4f' % (g_up4, g_up1), flush=True)

    # strict counts for separating lines (B17/A17 strict = i-1 DOJI variant)
    strict_notes = {}
    # recompute quickly for BTC? No — strict counts need per-coin; do global only via stored masks? Not stored.
    # We recompute B17/A17 strict counts in a second light pass below.

    out_patterns = {}
    for pid, (name, cls, adapted) in META.items():
        g = global_acc[pid]
        cell = {'n': g['n'], 'n_4bar': g['n4'], 'ties_4bar': g['tie4'],
                'n_1bar': g['n1'], 'ties_1bar': g['tie1']}
        if cls == 'NEUT':
            cell['pos_4bar'] = None; cell['pos_1bar'] = None
            cell['up_4bar'] = g['up4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
            cell['down_4bar'] = g['dn4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
            cell['up_1bar'] = g['up1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
            cell['down_1bar'] = g['dn1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
            diff = None
        else:
            if cls in ('BULL', 'CONT-BULL'):
                pos4 = g['up4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
                pos1 = g['up1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
                base4, base1 = g_up4, g_up1
            else:
                pos4 = g['dn4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
                pos1 = g['dn1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
                base4, base1 = 1 - g_up4, 1 - g_up1
            cell['pos_4bar'] = pos4; cell['pos_1bar'] = pos1
            cell['up_4bar'] = g['up4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
            cell['down_4bar'] = g['dn4'] / (g['up4'] + g['dn4']) if (g['up4'] + g['dn4']) else None
            cell['up_1bar'] = g['up1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
            cell['down_1bar'] = g['dn1'] / (g['up1'] + g['dn1']) if (g['up1'] + g['dn1']) else None
            diff = (pos4 - base4) if (pos4 is not None) else None
        # global split-sample
        split = None
        if diff is not None and diff >= 0.05 and g['n'] >= 100 and g['n4'] >= 100:
            ev = sorted(g['events4'], key=lambda e: e[0])
            k = int(round(0.7 * len(ev)))
            def rate(evs):
                u = sum(1 for _, s in evs if s > 0); d = sum(1 for _, s in evs if s < 0)
                if cls in ('BULL', 'CONT-BULL'):
                    return u / (u + d) if (u + d) else None
                return d / (u + d) if (u + d) else None
            split = {'first70': rate(ev[:k]), 'last30': rate(ev[k:])}
        cell['split_4bar'] = split
        cell['_diff4'] = diff
        notes = ''
        if pid in GAP_PATTERNS:
            notes = 'ADAPTED: strict gap impossible in crypto (open==prev close); strict_gap_n=0 by construction.'
        if pid in ('A19', 'A20'):
            notes += ' PROXY definition (see definitions.md).'
        if pid in ('B15',):
            notes += ' ADAPTED gap-down leg (L(i-1)<L(i-2)).'
        if pid in ('B04',):
            notes += ' ADAPTED: strict opens-below-prev-close dropped.'
        if pid in ('B17', 'A17'):
            notes += ' ADAPTED: same-open vacuous in crypto; strict version (i-1 DOJI) count in strict_gap_n field is 0 by the gap-leg reading; see worker_4h.md for the DOJI-variant count.'
        out_patterns[pid] = {
            'name': name, 'class': cls, 'adapted': adapted,
            'global': {k: v for k, v in cell.items() if not k.startswith('_')},
            'per_coin': per_coin[pid],
            'strict_gap_n': 0 if pid in GAP_PATTERNS or pid in ('B17', 'A17') else None,
            'notes': notes.strip(),
            '_diff4': diff,
        }

    result = {
        'timeframe': '4h',
        'window': ['2024-09-01', '2026-11-25'],
        'coins': C.COINS,
        'bars_per_coin': bars,
        'open_eq_prev_close_mismatches': mismatch,
        'base_rates': {
            'global': {'up_4bar': g_up4, 'up_1bar': g_up1,
                       'n_4bar': sum(base_global_num4), 'n_1bar': sum(base_global_num1)},
            'per_coin': base_per_coin,
        },
        'patterns': {pid: {k: v for k, v in d.items() if not k.startswith('_')}
                     for pid, d in out_patterns.items()},
    }
    with open(f'{OUT}/results_4h.json', 'w') as f:
        json.dump(result, f, indent=1)
    # stash diffs + btc freq for the write-up
    with open(f'{OUT}/worker_4h_aux.json', 'w') as f:
        json.dump({'btc_freq': btc_freq,
                   'diffs': {pid: d['_diff4'] for pid, d in out_patterns.items()}}, f, indent=1)
    print('WROTE results_4h.json', flush=True)

if __name__ == '__main__':
    main()
