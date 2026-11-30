#!/usr/bin/env python3
"""Phase 9 worker — 3d timeframe. Resamples 1h klines to 3d, evaluates
all 60 candlestick patterns per definitions.md, writes results_3d.json
and prints a summary for worker_3d.md."""
import sys, json, math
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np
from datetime import datetime, timezone

BUCKET = 72 * 3600_000  # 3d = 72 x 1h
WIN_START = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp() * 1000)  # exclusive
EPS = 1e-12

def sh(a, k):
    a = np.asarray(a)
    if a.dtype == bool:
        out = np.zeros(len(a), dtype=bool)
        if len(a) > k:
            out[k:] = a[:-k]
        return out
    out = np.full(len(a), np.nan)
    if len(a) > k:
        out[k:] = a[:-k]
    return out

def patterns(O, H, L, Cc):
    n = len(Cc)
    B = np.abs(Cc - O); R = H - L
    U = H - np.maximum(O, Cc); W = np.minimum(O, Cc) - L
    bull = Cc > O; bear = Cc < O
    # med20[k] = median body of 20 candles before k
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        meds = np.median(sw, axis=1)  # meds[j] = median(B[j..j+19])
        med20[20:] = meds[:n - 20]
    LONG = (B >= 2 * med20) & ~np.isnan(med20)
    SMALL = (B <= R / 3) & (R > 0)
    DOJI = (B <= 0.10 * R) & (R > 0)
    UP = sh(Cc, 1) > sh(Cc, 6)
    DOWN = sh(Cc, 1) < sh(Cc, 6)
    # shifted helpers
    def S(a, k): return sh(a, k)
    O1, O2, O3, O4 = S(O,1), S(O,2), S(O,3), S(O,4)
    H1, H2, H3, H4 = S(H,1), S(H,2), S(H,3), S(H,4)
    L1, L2, L3, L4 = S(L,1), S(L,2), S(L,3), S(L,4)
    C1, C2, C3, C4 = S(Cc,1), S(Cc,2), S(Cc,3), S(Cc,4)
    B1, B2, B3, B4 = S(B,1), S(B,2), S(B,3), S(B,4)
    R1, R2, R3, R4 = S(R,1), S(R,2), S(R,3), S(R,4)
    U1, U2, U3, U4 = S(U,1), S(U,2), S(U,3), S(U,4)
    W1, W2, W3, W4 = S(W,1), S(W,2), S(W,3), S(W,4)
    bull1, bull2, bull3 = S(bull,1), S(bull,2), S(bull,3)
    bear1, bear2, bear3 = S(bear,1), S(bear,2), S(bear,3)
    LONG1, LONG2, LONG3, LONG4 = S(LONG,1), S(LONG,2), S(LONG,3), S(LONG,4)
    SMALL1, SMALL2, SMALL3 = S(SMALL,1), S(SMALL,2), S(SMALL,3)
    DOJI1 = S(DOJI,1)
    mid = lambda a: np.maximum(np.abs(a), EPS)
    P = {}
    # ---- Groww bullish
    P['B01'] = (C1 < O1) & bull & (O < C1) & (Cc > O1)
    P['B02'] = DOWN & SMALL & (W >= 2 * np.maximum(B, EPS)) & (U <= B)
    P['B03'] = DOWN & (C2 < O2) & SMALL1 & bull & (Cc > (O2 + C2) / 2)
    P['B04'] = DOWN & LONG1 & bear1 & bull & (Cc > (O1 + C1) / 2)
    P['B05'] = DOWN & LONG1 & bear1 & bull & (O > C1) & (Cc < O1) & (B < B1)
    P['B06'] = DOWN & bull2 & bull1 & bull & LONG2 & LONG1 & LONG & \
        (O1 > O2) & (O1 < C2) & (O > O1) & (O < C1) & (C1 > C2) & (Cc > C1) & \
        (U2 <= B2) & (U1 <= B1) & (U <= B)
    P['B07'] = DOWN & SMALL & (U >= 2 * np.maximum(B, EPS)) & (W <= B)
    P['B08'] = DOWN & DOJI & (W >= 0.5 * R) & (U <= 0.1 * R)
    P['B09'] = DOWN & LONG2 & bear2 & DOJI1 & (H1 <= L2 + 0.25 * R2) & \
        LONG & bull & (L >= H1) & (Cc > O2)
    P['B10'] = DOWN & LONG2 & bear2 & bull1 & (C1 > (O2 + C2) / 2) & bull & (Cc > O2)
    P['B11'] = DOWN & (C2 < O2) & (O1 < C2) & (C1 > O2) & bull & (Cc > C1)
    P['B12'] = DOWN & LONG1 & bear1 & LONG & bull & (Cc > O1) & (B >= B1)
    P['B13'] = DOWN & (C1 < O1) & bull & (np.abs(L - L1) <= 0.1 * R1)
    P['B14'] = UP & S(LONG,4) & S(bull,4) & \
        bear3 & bear2 & bear1 & (H3 < H4) & (H2 < H4) & (H1 < H4) & \
        (L3 > L4) & (L2 > L4) & (L1 > L4) & LONG & bull & (Cc > H4) & \
        ~( (C3 > C2) & (C2 > C1) )
    P['B15'] = DOWN & S(LONG,3) & S(bear,3) & LONG2 & bear2 & SMALL1 & (L1 < L2) & \
        LONG & bear & (O > np.maximum(O1, C1)) & (Cc < np.minimum(O1, C1))
    P['B16'] = UP & S(LONG,4) & S(bull,4) & bear3 & bear2 & bear1 & \
        (H3 < H4) & (H2 < H4) & (H1 < H4) & (L3 > L4) & (L2 > L4) & (L1 > L4) & \
        LONG & bull & (Cc > H4) & (C3 > C2) & (C2 > C1)
    P['B17'] = UP & (C1 < O1) & bull & (Cc > O1)
    P['B18'] = DOWN & LONG & bull & ((O - L) <= 0.1 * R) & ((H - Cc) <= 0.1 * R)
    P['B19'] = UP & S(LONG,3) & S(bull,3) & LONG2 & bull2 & LONG1 & bull1 & \
        LONG & bear & (Cc < O3)
    P['B20'] = DOWN & S(LONG,4) & S(bear,4) & LONG3 & bear3 & LONG2 & bear2 & \
        SMALL1 & LONG & bull
    P['B21'] = DOWN & LONG1 & bear1 & LONG & bull & (np.abs(Cc - C1) <= 0.1 * B1)
    # ---- Groww bearish
    P['S01'] = (C1 > O1) & bear & (O > C1) & (Cc < O1)
    P['S02'] = UP & LONG & bear & ((H - O) <= 0.1 * R) & ((Cc - L) <= 0.1 * R)
    P['S03'] = UP & bear2 & bear1 & bear & LONG2 & LONG1 & LONG & \
        (O1 < O2) & (O1 > C2) & (O < O1) & (O > C1) & (C1 < C2) & (Cc < C1) & \
        (U2 <= B2) & (U1 <= B1) & (U <= B)
    P['S04'] = DOWN & S(LONG,3) & S(bear,3) & LONG2 & bear2 & LONG1 & bear1 & \
        LONG & bull & (Cc > O3)
    P['S05'] = UP & SMALL & (W >= 2 * np.maximum(B, EPS)) & (U <= B)
    P['S06'] = UP & LONG2 & bull2 & SMALL1 & bear1 & (H1 > H2) & bear & (Cc < C1)
    P['S07'] = UP & (C2 > O2) & SMALL1 & bear & (Cc < (O2 + C2) / 2)
    P['S08'] = UP & SMALL & (U >= 2 * np.maximum(B, EPS)) & (W <= B)
    P['S09'] = UP & LONG1 & bull1 & bear & (O < C1) & (Cc > O1) & (B < B1)
    P['S10'] = UP & LONG1 & bull1 & DOJI & (H > H1)
    P['S11'] = UP & LONG2 & bull2 & DOJI1 & (L1 >= H2 - 0.25 * R2) & \
        LONG & bear & (H <= L1) & (Cc < O2)
    P['S12'] = UP & (C1 > O1) & bear & (np.abs(H - H1) <= 0.1 * R1)
    P['S13'] = UP & LONG1 & bull1 & LONG & bear & (Cc < O1) & (B >= B1)
    P['S14'] = UP & LONG2 & bull2 & bear1 & (C1 < (O2 + C2) / 2) & bear & (Cc < O2)
    P['S15'] = UP & (C2 > O2) & (O1 > C2) & (C1 < O2) & bear & (Cc < C1)
    P['S16'] = DOWN & S(LONG,4) & S(bear,4) & bull3 & bull2 & bull1 & \
        (H3 < H4) & (H2 < H4) & (H1 < H4) & (L3 > L4) & (L2 > L4) & (L1 > L4) & \
        LONG & bear & (Cc < L4) & (C3 < C2) & (C2 < C1)
    P['S17'] = UP & LONG1 & bull1 & bear & (H > H1) & (Cc < (O1 + C1) / 2)
    # ---- Additions
    P['A01'] = DOJI
    P['A02'] = UP & DOJI & (U >= 0.5 * R) & (W <= 0.1 * R)
    P['A03'] = SMALL & (U >= B) & (W >= B)
    P['A04'] = bull & (B >= 0.95 * R)
    P['A05'] = bear & (B >= 0.95 * R)
    P['A06'] = DOWN & S(LONG,4) & S(bear,4) & bull3 & bull2 & bull1 & \
        (H3 < H4) & (H2 < H4) & (H1 < H4) & (L3 > L4) & (L2 > L4) & (L1 > L4) & \
        LONG & bear & (Cc < L4) & ~((C3 < C2) & (C2 < C1))
    P['A07'] = DOWN & (C2 < O2) & DOJI1 & bull & (Cc > (O2 + C2) / 2)
    P['A08'] = UP & (C2 > O2) & DOJI1 & bear & (Cc < (O2 + C2) / 2)
    P['A09'] = UP & LONG2 & bull2 & LONG1 & bull1 & bear & (O2 < Cc) & (Cc < C1)
    P['A10'] = DOWN & LONG2 & bear2 & LONG1 & bear1 & bull & (C1 < Cc) & (Cc < O2)
    P['A11'] = DOWN & LONG1 & bear1 & bear & (O < O1) & (Cc > C1) & (B <= 0.5 * B1)
    P['A12'] = UP & LONG2 & bull2 & SMALL1 & bear1 & (H1 > H2) & bear & \
        (Cc < C1) & (Cc > O2)
    # Tower: middle closes within 0.3*R(i-4)
    midc = np.stack([C3, C2, C1])
    spread = midc.max(axis=0) - midc.min(axis=0)
    P['A13'] = DOWN & S(LONG,4) & S(bear,4) & SMALL3 & SMALL2 & SMALL1 & \
        (spread <= 0.3 * R4) & LONG & bull
    P['A14'] = UP & S(LONG,4) & S(bull,4) & SMALL3 & SMALL2 & SMALL1 & \
        (spread <= 0.3 * R4) & LONG & bear
    P['A15'] = UP & bull2 & bull1 & bull & (B2 >= 0.5 * R2) & (B1 >= 0.5 * R1) & \
        (B >= 0.5 * R) & (B2 > B1) & (B1 > B) & (U2 >= 0.5 * B2) & \
        (U1 >= 0.5 * B1) & (U >= 0.5 * B)
    P['A16'] = UP & LONG2 & bull2 & LONG1 & bull1 & SMALL & bull & (U >= B)
    P['A17'] = DOWN & (C1 > O1) & bear & (Cc < O1)
    P['A18'] = DOWN & (C2 < O2) & bull1 & bear & (np.abs(Cc - C2) <= 0.1 * B2)
    P['A19'] = UP & bull1 & LONG & bull & (Cc > H1)
    P['A20'] = DOWN & bear1 & LONG & bear & (Cc < L1)
    P['A21'] = DOWN & LONG1 & bear1 & DOJI & (L < L1)
    P['A22'] = DOWN & LONG1 & bear1 & bull & (C1 < Cc) & (Cc < (O1 + C1) / 2)
    # strict separating-lines counts (i-1 DOJI)
    P['_B17_strict'] = UP & DOJI1 & bull & (Cc > O1)
    P['_A17_strict'] = DOWN & DOJI1 & bear & (Cc < O1)
    # strict gap legs (measured, not assumed): boolean per completion candle
    ST = {}
    ST['B04'] = O < C1
    ST['B09'] = (H1 < L2) & (L > H1)
    ST['B12'] = O > H1
    ST['S06'] = O1 > H2
    ST['S10'] = O > H1
    ST['S11'] = (L1 > H2) & (H < L1)
    ST['S13'] = O < L1
    ST['S17'] = O > H1
    ST['A09'] = O1 > H2
    ST['A10'] = O1 < L2
    ST['A12'] = O1 > H2
    ST['A19'] = L > H1
    ST['A20'] = H < L1
    ST['A21'] = O < L1
    ST['B17'] = DOJI1
    ST['A17'] = DOJI1
    return P, ST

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
GAP_IDS = {'B09','B12','S06','S10','S11','S13','S17','B17','A17','A09','A10','A12','A19','A20','A21','B04'}
PROXY_IDS = {'A19','A20'}

def cell_stats(idx, Cc, base_up4, base_up1):
    """idx: completion indices (np array). Returns dict per schema + internals."""
    n = len(idx)
    out = {'n': int(n)}
    for horizon, key in ((4, '4bar'), (1, '1bar')):
        ok = idx[idx + horizon < len(Cc)]
        n_h = len(ok)
        diff = Cc[ok + horizon] - Cc[ok]
        up = int(np.sum(diff > 0)); dn = int(np.sum(diff < 0)); ties = int(np.sum(diff == 0))
        denom = up + dn
        out[f'n_{key}'] = int(n_h)
        out[f'ties_{key}'] = ties
        out[f'up_{key}'] = (up / denom) if denom else None
        out[f'down_{key}'] = (dn / denom) if denom else None
        out[f'pos_{key}'] = None  # filled by caller per class
        out[f'_up_n_{key}'] = up; out[f'_dn_n_{key}'] = dn; out[f'_den_{key}'] = denom
        out[f'_ok_{key}'] = ok
    return out

def rate_or_none(x, n):
    return x if (x is not None and n >= 100) else None

def main():
    bars_per_coin = {}
    mismatch = {}
    spot_checks = {}
    align_notes = []
    # per-pattern per-coin occurrence data: pid -> coin -> (times, idx, Cc)
    occ = {pid: {} for pid in META}
    strict_counts = {'B17': {}, 'A17': {}}
    base_per_coin = {}
    coin_series = {}
    for coin in C.COINS:
        t, o, h, l, c, v = C.load_klines(coin, "1h")
        m = (t >= WIN_START) & (t < WIN_END)
        t, o, h, l, c, v = t[m], o[m], h[m], l[m], c[m], v[m]
        # alignment: first timestamp must be on a 3d (72h epoch) boundary
        rem = int(t[0] % BUCKET)
        trimmed = 0
        if rem != 0:
            # trim leading partial bucket
            first_aligned = t[0] + (BUCKET - rem)
            keep = t >= first_aligned
            trimmed = int(np.sum(~keep))
            t, o, h, l, c, v = t[keep], o[keep], h[keep], l[keep], c[keep], v[keep]
        bt, bo, bh, bl, bc, bv = C.resample_ohlcv(t, o, h, l, c, v, BUCKET)
        assert np.all(bt % BUCKET == 0), f"{coin}: bucket times not on 3d (72h) boundary"
        # Spot-check resample on buckets 0, 100, last: open==first 1h open,
        # close==last 1h close, high/low==max/min, volume==sum of 72 1h vols.
        per = BUCKET // 3600_000
        checks = []
        for j in (0, 100, len(bt) - 1):
            sl = slice(j * per, (j + 1) * per)
            checks.append({
                'bucket': int(j),
                'bar_open': datetime.fromtimestamp(bt[j] / 1000, timezone.utc).isoformat(),
                'open_ok': bool(bo[j] == o[sl][0]),
                'close_ok': bool(bc[j] == c[sl][-1]),
                'high_ok': bool(bh[j] == h[sl].max()),
                'low_ok': bool(bl[j] == l[sl].min()),
                'volume_ok': bool(abs(bv[j] - v[sl].sum()) <= 1e-9 * max(1.0, abs(bv[j]))),
            })
        spot_checks[coin] = checks
        bars_per_coin[coin] = int(len(bt))
        mismatch[coin] = int(np.sum(bo[1:] != bc[:-1]))
        align_notes.append(f"{coin}: 1h start rem={rem}ms, trimmed_leading_1h={trimmed}, "
                           f"3d bars={len(bt)}, first={datetime.fromtimestamp(bt[0]/1000, timezone.utc).isoformat()}, "
                           f"last={datetime.fromtimestamp(bt[-1]/1000, timezone.utc).isoformat()}")
        coin_series[coin] = (bt, bo, bh, bl, bc)
        # base rates per coin
        n = len(bc)
        for horizon in (4, 1):
            pass
        d4 = bc[4:] - bc[:-4]; d1 = bc[1:] - bc[:-1]
        up4 = int(np.sum(d4 > 0)); dn4 = int(np.sum(d4 < 0))
        up1 = int(np.sum(d1 > 0)); dn1 = int(np.sum(d1 < 0))
        base_per_coin[coin] = {
            'up_4bar': up4 / (up4 + dn4) if up4 + dn4 else None,
            'up_1bar': up1 / (up1 + dn1) if up1 + dn1 else None,
            'n_4bar': int(len(d4)), 'n_1bar': int(len(d1)),
            'ties_4bar': int(np.sum(d4 == 0)), 'ties_1bar': int(np.sum(d1 == 0)),
        }
        P, ST = patterns(bo, bh, bl, bc)
        for pid in META:
            idx = np.where(P[pid])[0]
            occ[pid][coin] = (bt, idx, bc)
        strict_counts['B17'][coin] = int(np.sum(P['_B17_strict']))
        strict_counts['A17'][coin] = int(np.sum(P['_A17_strict']))
        for pid, leg in ST.items():
            strict_counts.setdefault(pid, {})[coin] = int(np.sum(P[pid] & leg))
    # global base rates (pooled over bars of all coins)
    g_up4 = g_dn4 = g_up1 = g_dn1 = g_n4 = g_n1 = 0
    for coin in C.COINS:
        bt, bo, bh, bl, bc = coin_series[coin]
        d4 = bc[4:] - bc[:-4]; d1 = bc[1:] - bc[:-1]
        g_up4 += int(np.sum(d4 > 0)); g_dn4 += int(np.sum(d4 < 0))
        g_up1 += int(np.sum(d1 > 0)); g_dn1 += int(np.sum(d1 < 0))
        g_n4 += len(d4); g_n1 += len(d1)
    base_global = {'up_4bar': g_up4 / (g_up4 + g_dn4), 'up_1bar': g_up1 / (g_up1 + g_dn1),
                   'n_4bar': g_n4, 'n_1bar': g_n1}

    def finalize(cell, cls, n, base_up4, base_up1):
        """Apply n>=100 rule and split-sample trigger; strip internals."""
        # pos per class
        for key, base in (('4bar', base_up4), ('1bar', base_up1)):
            if cls == 'NEUT':
                cell[f'pos_{key}'] = None
            else:
                is_bull = cls in ('BULL', 'CONT-BULL')
                r = cell[f'up_{key}'] if is_bull else cell[f'down_{key}']
                cell[f'pos_{key}'] = rate_or_none(r, n)
                # keep up/down visible only if n>=100 too (rate claim)
                if n < 100:
                    cell[f'up_{key}'] = None; cell[f'down_{key}'] = None
            if cls == 'NEUT' and n < 100:
                cell[f'up_{key}'] = None; cell[f'down_{key}'] = None
        # split-sample (4-bar only), trigger on global/per-scope rates
        cell['split_4bar'] = None
        if cls != 'NEUT' and n >= 100:
            is_bull = cls in ('BULL', 'CONT-BULL')
            pos = cell['pos_4bar']
            base = base_up4 if is_bull else (1 - base_up4)
            if pos is not None and base is not None and (pos - base) >= 0.05:
                ok = cell['_ok_4bar']; Cc = cell['_Cc']
                d = Cc[ok + 4] - Cc[ok]
                k = int(math.floor(0.7 * len(ok)))
                def pr(sub):
                    u = int(np.sum(sub > 0)); dn = int(np.sum(sub < 0))
                    return (u / (u + dn)) if (u + dn) else None
                if is_bull:
                    f = pr(d[:k]); l = pr(d[k:])
                else:
                    def prd(sub):
                        u = int(np.sum(sub > 0)); dn = int(np.sum(sub < 0))
                        return (dn / (u + dn)) if (u + dn) else None
                    f = prd(d[:k]); l = prd(d[k:])
                cell['split_4bar'] = {'first70': f, 'last30': l}
        for k in list(cell.keys()):
            if k.startswith('_'):
                del cell[k]
        return cell

    result = {
        'timeframe': '3d',
        'resampled_from': '1h',
        'note': '3d bars were resampled from 1h klines via common.resample_ohlcv (complete 72h buckets only); '
                'bucket opens fall on 00:00 UTC every 3 days (epoch-aligned 72h buckets: open time % 72h == 0). '
                'Window start 2024-09-01 00:00 UTC is 48h into an epoch 72h bucket, so the first 24 x 1h bars '
                '(2024-09-01) are trimmed and the first 3d bar opens 2024-09-02 00:00 UTC. '
                'Window 2024-09-01 to 2026-11-25 (1h bars in [2024-09-01, 2026-11-25)).',
        'window': ['2024-09-01', '2026-11-25'],
        'coins': list(C.COINS),
        'bars_per_coin': bars_per_coin,
        'open_eq_prev_close_mismatches': mismatch,
        'resample_spot_checks': spot_checks,
        'alignment_notes': align_notes,
        'base_rates': {'global': base_global, 'per_coin': base_per_coin},
        'patterns': {},
    }
    for pid, (name, cls, adapted) in META.items():
        # global: pool occurrences across coins, time-ordered
        all_rows = []
        for coin in C.COINS:
            bt, idx, bc = occ[pid][coin]
            all_rows.append((bt[idx], idx, bc, coin))
        # build global index arrays by concatenating per-coin with time sort
        g_idx_list, g_cc_list, g_t_list = [], [], []
        for bt_i, idx, bc, coin in all_rows:
            g_idx_list.append(idx); g_cc_list.append(bc); g_t_list.append(bt_i)
        # For global stats we need a single close series aligned to occurrences;
        # instead compute per-coin cells then aggregate counts.
        gcell = {'n': 0, 'n_4bar': 0, 'n_1bar': 0, 'ties_4bar': 0, 'ties_1bar': 0,
                 '_up4': 0, '_dn4': 0, '_up1': 0, '_dn1': 0, '_ok4': [], '_ok1': []}
        # time-ordered split needs per-occurrence outcomes; collect (time, d4, d1)
        g_occ = []
        per_coin = {}
        for coin in C.COINS:
            bt, idx, bc = occ[pid][coin]
            cell = cell_stats(idx, bc, None, None)
            cell['_Cc'] = bc
            n = cell['n']
            if cls == 'NEUT':
                cell['pos_4bar'] = None; cell['pos_1bar'] = None
            else:
                is_bull = cls in ('BULL', 'CONT-BULL')
                for key in ('4bar', '1bar'):
                    r = cell[f'up_{key}'] if is_bull else cell[f'down_{key}']
                    cell[f'pos_{key}'] = rate_or_none(r, n)
            # capture internals BEFORE finalize() deletes them
            up4n, dn4n = cell['_up_n_4bar'], cell['_dn_n_4bar']
            up1n, dn1n = cell['_up_n_1bar'], cell['_dn_n_1bar']
            ok4 = cell['_ok_4bar']; ok1 = cell['_ok_1bar']
            n4b, n1b = cell['n_4bar'], cell['n_1bar']
            t4b, t1b = cell['ties_4bar'], cell['ties_1bar']
            # split trigger per coin
            b4 = base_per_coin[coin]['up_4bar']
            cell = finalize(cell, cls, n, b4, base_per_coin[coin]['up_1bar'])
            per_coin[coin] = cell
            gcell['n'] += n
            gcell['n_4bar'] += n4b; gcell['n_1bar'] += n1b
            gcell['ties_4bar'] += t4b; gcell['ties_1bar'] += t1b
            gcell['_up4'] += up4n; gcell['_dn4'] += dn4n
            gcell['_up1'] += up1n; gcell['_dn1'] += dn1n
            d4 = bc[ok4 + 4] - bc[ok4]
            g_occ.append((bt[ok4], d4))
        # global cell
        g = {'n': gcell['n'], 'n_4bar': gcell['n_4bar'], 'n_1bar': gcell['n_1bar'],
             'ties_4bar': gcell['ties_4bar'], 'ties_1bar': gcell['ties_1bar'],
             'up_4bar': (gcell['_up4'] / (gcell['_up4'] + gcell['_dn4'])) if (gcell['_up4'] + gcell['_dn4']) else None,
             'down_4bar': (gcell['_dn4'] / (gcell['_up4'] + gcell['_dn4'])) if (gcell['_up4'] + gcell['_dn4']) else None,
             'up_1bar': (gcell['_up1'] / (gcell['_up1'] + gcell['_dn1'])) if (gcell['_up1'] + gcell['_dn1']) else None,
             'down_1bar': (gcell['_dn1'] / (gcell['_up1'] + gcell['_dn1'])) if (gcell['_up1'] + gcell['_dn1']) else None,
             'pos_4bar': None, 'pos_1bar': None, 'split_4bar': None}
        if cls == 'NEUT':
            if g['n'] < 100:
                g['up_4bar'] = g['down_4bar'] = g['up_1bar'] = g['down_1bar'] = None
        else:
            is_bull = cls in ('BULL', 'CONT-BULL')
            for key in ('4bar', '1bar'):
                r = g[f'up_{key}'] if is_bull else g[f'down_{key}']
                g[f'pos_{key}'] = rate_or_none(r, g['n'])
            if g['n'] < 100:
                g['up_4bar'] = g['down_4bar'] = g['up_1bar'] = g['down_1bar'] = None
            # split-sample on time-ordered pooled occurrences
            pos = g['pos_4bar']; base = base_global['up_4bar'] if is_bull else (1 - base_global['up_4bar'])
            if pos is not None and (pos - base) >= 0.05 and g_occ:
                times = np.concatenate([x[0] for x in g_occ])
                diffs = np.concatenate([x[1] for x in g_occ])
                order = np.argsort(times, kind='stable')
                diffs = diffs[order]
                k = int(math.floor(0.7 * len(diffs)))
                def pr(sub, bull_side):
                    u = int(np.sum(sub > 0)); dn = int(np.sum(sub < 0))
                    den = u + dn
                    if not den: return None
                    return (u / den) if bull_side else (dn / den)
                g['split_4bar'] = {'first70': pr(diffs[:k], is_bull), 'last30': pr(diffs[k:], is_bull)}
        notes = ''
        sgap = None
        if pid in GAP_IDS:
            sgap = int(sum(strict_counts.get(pid, {}).values()))
            if pid in ('B17', 'A17'):
                notes = (f'ADAPTED: "same open" is vacuous in crypto (O[i]==C[i-1] up to a tick); '
                         f'strict version (i-1 DOJI) count = {sgap}.')
            else:
                notes = (f'ADAPTED (gap leg dropped/impossible in crypto 24/7 market); '
                         f'measured strict_gap_n={sgap} (occurrences whose strict gap leg holds; '
                         f'bar-level strict gaps are ~0 at 3d — see worker_3d.md).')
        if pid in PROXY_IDS:
            notes += ' PROXY definition (see definitions.md).'
        result['patterns'][pid] = {
            'name': name, 'class': cls, 'adapted': bool(adapted),
            'global': g, 'per_coin': per_coin,
            'strict_gap_n': sgap,
            'notes': notes.strip(),
        }
    out = '/home/hatch/workspace/gate-scanner/research/patterns-1d-3d/results_3d.json'
    with open(out, 'w') as f:
        json.dump(result, f, indent=1)
    print('bars_per_coin:', bars_per_coin)
    print('mismatches:', mismatch)
    bad = [(coin, ch) for coin, chs in spot_checks.items() for ch in chs
           if not (ch['open_ok'] and ch['close_ok'] and ch['high_ok'] and ch['low_ok'] and ch['volume_ok'])]
    print('spot-check buckets per coin: 3 (idx 0, 100, last); failures:', bad if bad else 'NONE — all open/close/high/low/volume match the 72 underlying 1h bars')
    print('total 3d bars:', sum(bars_per_coin.values()))
    print('base global:', base_global)
    for a in align_notes:
        print('ALIGN:', a)
    # ranking (internal rates, n>=100 only)
    rows = []
    for pid, (name, cls, ad) in META.items():
        if cls == 'NEUT':
            continue
        g = result['patterns'][pid]['global']
        if g['n'] < 100:
            continue
        is_bull = cls in ('BULL', 'CONT-BULL')
        # recompute raw pos from stored? pos is None only if n<100; here n>=100 so present
        pos = g['pos_4bar']
        base = base_global['up_4bar'] if is_bull else (1 - base_global['up_4bar'])
        rows.append((pos - base, pid, name, cls, g['n'], pos, base))
    rows.sort()
    print('BOTTOM 5 (pos-base, 4bar, n>=100):')
    for r in rows[:5]:
        print(f"  {r[1]} {r[2]} [{r[3]}] n={r[4]} pos={r[5]:.4f} base={r[6]:.4f} diff={r[0]*100:+.2f}pp")
    print('TOP 5:')
    for r in rows[-5:][::-1]:
        print(f"  {r[1]} {r[2]} [{r[3]}] n={r[4]} pos={r[5]:.4f} base={r[6]:.4f} diff={r[0]*100:+.2f}pp")
    print('>=5pp & n>=100:')
    for r in rows:
        if r[0] >= 0.05:
            print(f"  {r[1]} {r[2]} n={r[4]} diff={r[0]*100:+.2f}pp")
    print('patterns with n>=100 global:', sum(1 for pid in META if result['patterns'][pid]['global']['n'] >= 100))
    print('measured strict_gap_n per gap pattern (global):')
    for pid in sorted(GAP_IDS):
        print(f"  {pid} {META[pid][0]}: strict_gap_n={result['patterns'][pid]['strict_gap_n']} (adapted n={result['patterns'][pid]['global']['n']})")
    print('NEUT patterns (global, 4-bar P(up)/P(down), base up_4bar=%.4f):' % base_global['up_4bar'])
    for pid in ('A01', 'A03'):
        g = result['patterns'][pid]['global']
        print(f"  {pid} {META[pid][0]}: n={g['n']} P(up)={g['up_4bar']} P(down)={g['down_4bar']} (1-bar P(up)={g['up_1bar']} P(down)={g['down_1bar']})")
    print('split_4bar fired (global):')
    for pid in META:
        s = result['patterns'][pid]['global']['split_4bar']
        if s is not None:
            print(f"  {pid}: {s}")

if __name__ == '__main__':
    main()
