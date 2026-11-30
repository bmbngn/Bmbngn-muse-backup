#!/usr/bin/env python3
"""Phase 7 worker — pattern-trigger event lists (T11, T13, T17, H29).

Strategies 2-4 of Phase 7. Definitions are implemented EXACTLY as written
in the prior batches; this file reuses their code verbatim where possible:

- T11/T13/T17: ~/workspace/gate-scanner/research/trigger-bigmove/trigger.py
  (which itself reuses the feature engine of combo30.py).
- H29: ~/workspace/gate-scanner/research/combo30/combo30.py.
- SL/TPs: shared helpers imported from ~/workspace/gate-scanner/gate_scan.py
  (v3 wick SL, v9 order-block logic, v10 vol scaling, tp3_level,
  prior_daily_swing, monthly_levels).

Adaptations (all documented in worker-patterns.md):
- 24 coins, per-coin (not the aligned 3-coin grid of the prior batches).
- MOMREV decile cutoffs, VOLREG top-quartile cutoff: computed from the
  WARMUP window only (Sep 2024 - Jun 2025, before the trading window), so
  no trading-window data leaks into the cutoffs. The prior batches used
  their discovery period (first 70%); the warmup is this batch's
  pre-trading analogue.
- Dedupe: 96 bars (24h) per (coin, trigger, side), as in trigger.py.
- OB stop: gate_scan.order_blocks is replayed incrementally (verified
  equal to order_blocks at sampled cutoffs) because calling it per event
  is O(n^2); the creation/mitigation rules are identical.
- OB affordability uses the Tier-1 ratio bar (1.0) — Phase 7 has no
  volume-rank tiering, so the scanner's base tier applies.
- net_move for the OB decision is dir_move minus the 0.15% round-trip
  taker fee only: live spread and funding are not in kline data.
- lev is always 20 per the Phase 7 spec (overrides the scanner's
  leverage formula min(20, floor(15/sl_dist))).

No lookahead: at each 15m candle, every input uses only data with close
time <= that candle's close. Monthly levels are fractal levels dated
month M, usable only from the start of month M+2 (scanner rule), so a
level usable at bar i was fully determined before bar i.
"""
import os, sys, json, math, glob, csv, io, zipfile, statistics
from datetime import datetime, timezone, timedelta
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, '/home/hatch/workspace/gate-scanner')
import gate_scan as gs

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/phase7'
os.makedirs(OUT, exist_ok=True)

COINS = ['BTC', 'ETH', 'BNB', 'PEPE', 'SOL', 'LINK',
         'TAO', 'RENDER', 'FET', 'AXS', 'SAND', 'IMX', 'ARB', 'OP',
         'STRK', 'PENDLE', 'QNT', 'POLYX', 'FIL', 'AR', 'THETA',
         'UNI', 'AAVE', 'INJ']
MAJORS = ['BTC', 'ETH', 'BNB']

WIN_START = datetime(2025, 7, 1, tzinfo=timezone.utc)
WIN_END = datetime(2026, 11, 25, tzinfo=timezone.utc)
WIN_START_TS = WIN_START.timestamp()
WIN_END_TS = WIN_END.timestamp()
# warmup: everything before the trading window (data starts 2024-09-01)
WARMUP_END_TS = WIN_START_TS

TRADING = {'T11': 'SHORT', 'T13': 'SHORT', 'T17': 'SHORT', 'H29': 'BOTH'}


# ----------------------------------------------------------------------
# Loaders (same parsing as combo30.load, per coin, no aligned grid)
# ----------------------------------------------------------------------
def load(sym, tf):
    """tf '15m'/'1h'/'4h'. Returns (T_open_sec, O, H, L, C, V) float64,
    sorted by open time. T is the OPEN time; close = open + tf seconds."""
    suffix = {'15m': '15', '1h': '1h', '4h': '4h'}[tf]
    pat = f'{BASE}/{sym.lower()}_klines{suffix}/*.zip'
    rows = []
    for fn in sorted(glob.glob(pat)):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            rows.append((ts, float(rec[1]), float(rec[2]), float(rec[3]),
                         float(rec[4]), float(rec[5])))
    rows.sort()
    a = np.array(rows, dtype=np.float64)
    return a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]


# ----------------------------------------------------------------------
# Feature functions copied VERBATIM from combo30.py / trigger.py
# ----------------------------------------------------------------------
def roll_mean(x, w):
    n = len(x)
    out = np.full(n, np.nan)
    cs = np.concatenate([[0.0], np.cumsum(x)])
    out[w - 1:] = (cs[w:] - cs[:-w]) / w
    return out


def rsi_wilder(C, period=14):
    n = len(C)
    rsi = np.full(n, np.nan)
    d = np.diff(C)
    gain = np.where(d > 0, d, 0.0)
    loss = np.where(d < 0, -d, 0.0)
    ag = np.mean(gain[:period]); al = np.mean(loss[:period])
    rsi[period] = 100 - 100 / (1 + ag / al) if al > 0 else 100.0
    for i in range(period + 1, n):
        ag = (ag * (period - 1) + gain[i - 1]) / period
        al = (al * (period - 1) + loss[i - 1]) / period
        rsi[i] = 100 - 100 / (1 + ag / al) if al > 0 else 100.0
    return rsi


def patterns_15m(O, H, L, C):
    n = len(C)
    body = np.abs(C - O)
    rng = H - L
    upper = H - np.maximum(O, C)
    lower = np.minimum(O, C) - L
    uptrend = np.zeros(n, bool); downtrend = np.zeros(n, bool)
    uptrend[6:] = C[5:-1] > C[:-6]
    downtrend[6:] = C[5:-1] < C[:-6]
    small = body <= rng / 3
    ss = (rng > 0) & (upper >= 2 * np.maximum(body, 1e-9)) & (lower <= body) & small & uptrend
    hm = (rng > 0) & (lower >= 2 * np.maximum(body, 1e-9)) & (upper <= body) & small & uptrend
    ham = (rng > 0) & (lower >= 2 * np.maximum(body, 1e-9)) & (upper <= body) & small & downtrend
    ih = (rng > 0) & (upper >= 2 * np.maximum(body, 1e-9)) & (lower <= body) & small & downtrend
    ms = np.zeros(n, bool)
    b1 = (C[:-2] < O[:-2])
    b2 = (np.abs(C[1:-1] - O[1:-1]) <= (H[1:-1] - L[1:-1]) / 3)
    b3 = (C[2:] > O[2:]) & (C[2:] > (O[:-2] + C[:-2]) / 2)
    ms[2:] = b1 & b2 & b3 & downtrend[2:]
    return {'ss': ss, 'hangman': hm, 'hammer': ham, 'invhammer': ih, 'mornstar': ms}


def sweep_flags(H, L, C):
    n = len(C)
    sh = np.full(n, -np.inf); sl = np.full(n, np.inf)
    for k in range(1, 21):
        sh[k:] = np.maximum(sh[k:], H[:-k])
        sl[k:] = np.minimum(sl[k:], L[:-k])
    sw_b = (H > sh) & (C < sh)
    sw_u = (L < sl) & (C > sl)
    sw_b[:20] = False; sw_u[:20] = False
    return sw_b, sw_u


def resample_1h_to_daily(T1, O1, H1, L1, C1, V1):
    days = {}
    for i in range(len(T1)):
        dt = datetime.fromtimestamp(T1[i], timezone.utc)
        key = (dt.year, dt.month, dt.day)
        if key not in days:
            days[key] = {"t": int(datetime(dt.year, dt.month, dt.day,
                                           tzinfo=timezone.utc).timestamp()),
                         "o": O1[i], "h": H1[i], "l": L1[i], "c": C1[i], "v": V1[i]}
        else:
            d = days[key]
            d["h"] = max(d["h"], H1[i]); d["l"] = min(d["l"], L1[i])
            d["c"] = C1[i]; d["v"] += V1[i]
    return [days[k] for k in sorted(days)]


# ----------------------------------------------------------------------
# Monthly anchor N / bias — combo30 slow block, verbatim logic, but
# levels come from the imported gate_scan.monthly_levels.
# ----------------------------------------------------------------------
def monthly_anchor(T15_open, H15, L15, C15, daily):
    """Returns (N_h hours, bias array). N = hours since price last touched
    a monthly swing level within 0.35%; level dated month M usable only
    from start of month M+2; N capped at 1000h."""
    N = len(C15)
    levels, _fvgs = gs.monthly_levels(daily)
    N_h = np.full(N, 1000.0)
    kind_arr = np.full(N, '', dtype='<U1')
    lvl_arr = np.full(N, np.nan)
    for kind, lvl, mdate in levels:
        y, m = int(mdate[:4]), int(mdate[5:7])
        am, ay = m + 2, y
        while am > 12:
            am -= 12; ay += 1
        avail = datetime(ay, am, 1, tzinfo=timezone.utc).timestamp()
        ai = int(np.searchsorted(T15_open, avail, side='left'))
        if ai >= N:
            continue
        touch = (L15 <= lvl * 1.0035) & (H15 >= lvl * 0.9965)
        touch[:ai] = False
        last = np.maximum.accumulate(np.where(touch, np.arange(N), -1))
        nh = np.where(last >= 0, (np.arange(N) - last) * 0.25, 1000.0)
        upd = nh < N_h
        N_h[upd] = nh[upd]
        kind_arr[upd] = kind
        lvl_arr[upd] = lvl
    N_h = np.minimum(N_h, 1000.0)
    has_anchor = kind_arr != ''
    bias = np.full(N, 'NEUTRAL', dtype='<U7')
    long_b = ((kind_arr == 'S') & (C15 >= lvl_arr)) | ((kind_arr == 'R') & (C15 > lvl_arr))
    short_b = has_anchor & ~long_b
    bias[long_b] = 'LONG'; bias[short_b] = 'SHORT'
    return N_h, bias, len(levels)


# ----------------------------------------------------------------------
# 4h order blocks, incremental replay of gate_scan.order_blocks.
# Creation: displacement candle (body >= 1.2x median body of prior 20 4h
# candles) closing below prior low after an up-candle -> bear OB = prior
# candle's [low, high]; mirror for bull. Mitigation: a later 4h CLOSE
# through the far edge (bear: close > hi; bull: close < lo) kills it.
# Verified equal to gate_scan.order_blocks at sampled cutoffs (see main).
# ----------------------------------------------------------------------
def build_ob_snapshots(h4):
    """h4: list of dicts {t,o,h,l,c} (open time). Returns dict n4 -> list of
    live (kind, lo, hi) after the first n4 completed 4h candles."""
    n = len(h4)
    bodies = [abs(h4[i]['c'] - h4[i]['o']) for i in range(n)]
    live = []  # [kind, lo, hi]
    snaps = {}
    for j in range(n):
        if j >= 2:
            med = statistics.median(bodies[max(0, j - 20):j])
            o_j, c_j = h4[j]['o'], h4[j]['c']
            o_p, h_p, l_p, c_p = h4[j - 1]['o'], h4[j - 1]['h'], h4[j - 1]['l'], h4[j - 1]['c']
            if abs(c_j - o_j) >= 1.2 * med:
                if c_j < l_p and c_p > o_p:
                    live.append(['bear', l_p, h_p])
                elif c_j > h_p and c_p < o_p:
                    live.append(['bull', l_p, h_p])
        # mitigation against candle j's close (includes a just-created OB;
        # it cannot kill itself: bear c_j < l_p <= hi; bull c_j > h_p >= lo)
        cj = h4[j]['c']
        live = [ob for ob in live
                if not ((ob[0] == 'bear' and cj > ob[2]) or
                        (ob[0] == 'bull' and cj < ob[1]))]
        snaps[j + 1] = [(k, lo, hi) for k, lo, hi in live]
    return snaps


def ob_candidate(side, entry, live_obs, atr_abs):
    """Selection logic of gate_scan.ob_stop_for, applied to a precomputed
    live-OB list. SHORT: nearest bearish OB with zone HIGH above entry,
    SL = OB high + 0.1*ATR. LONG: nearest bullish OB with zone LOW below
    entry, SL = OB low - 0.1*ATR. Returns (cand_or_None, zone_or_None)."""
    if side == 'SHORT':
        cands = [(lo, hi) for kind, lo, hi in live_obs
                 if kind == 'bear' and hi > entry]
        if not cands:
            return None, None
        lo, hi = min(cands, key=lambda x: x[0])
        return hi + 0.1 * (atr_abs or 0), [lo, hi]
    cands = [(lo, hi) for kind, lo, hi in live_obs
             if kind == 'bull' and lo < entry]
    if not cands:
        return None, None
    lo, hi = max(cands, key=lambda x: x[1])
    return lo - 0.1 * (atr_abs or 0), [lo, hi]


# ----------------------------------------------------------------------
# Market vol ratio (BTC/ETH/BNB mean) cached by trigger close time
# ----------------------------------------------------------------------
MAJORS_1H = {}
_mr_cache = {}


def market_ratio_at(tc):
    if tc in _mr_cache:
        return _mr_cache[tc]
    rs = []
    for m in MAJORS:
        T1, _o, _h, _l, C1, _v = MAJORS_1H[m]
        close1 = T1 + 3600.0
        j = int(np.searchsorted(close1, tc, side='right')) - 1
        if j < 26:
            continue
        closes = list(C1[max(0, j - 999):j + 1])
        rs.append(gs.vol_ratio(closes))
    mr = sum(rs) / len(rs) if rs else None
    _mr_cache[tc] = mr
    return mr


# ----------------------------------------------------------------------
# Scanner SL/TP for one event (entry = triggering 15m close)
# ----------------------------------------------------------------------
def scanner_levels(coin, side, entry, tc, ctx):
    """ctx holds per-coin 1h/4h/daily arrays + OB snapshots. All inputs use
    only candles with close time <= tc."""
    direction = 1 if side == 'LONG' else -1
    T1, O1, H1, L1, C1, _V1 = ctx['h1']
    close1 = T1 + 3600.0
    j = int(np.searchsorted(close1, tc, side='right')) - 1
    assert j >= 100, f'{coin} too little 1h history at {tc}'
    closes = list(C1[max(0, j - 999):j + 1])
    highs = list(H1[max(0, j - 999):j + 1])
    lows = list(L1[max(0, j - 999):j + 1])
    price = entry
    atr_abs = gs.atr(highs, lows, closes)
    atr_pct = atr_abs / price * 100 if price else 0.0
    # v3 wick SL: max(1.5*ATR, p90 adverse 1h wick of last 72h + 0.5*ATR, 0.5%)
    w72 = list(zip(H1[j - 71:j + 1], L1[j - 71:j + 1], C1[j - 71:j + 1]))
    if direction == -1:
        adv = sorted((h - c) / c * 100 for h, _l, c in w72 if c)
    else:
        adv = sorted((c - lo) / c * 100 for _h, lo, c in w72 if c)
    p90 = adv[min(len(adv) - 1, int(0.90 * len(adv)))] if adv else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    # v10 vol scaling
    own_ratio = gs.vol_ratio(closes)
    mr = market_ratio_at(tc)
    vfactor = gs.vol_factor(own_ratio, mr)
    sl_dist = sl_v3 * vfactor
    sl = price * (1 - direction * sl_dist / 100)
    # round-number nudge (scanner verbatim)
    step = 1 if price < 100 else (25 if price < 1000 else 500)
    if direction == -1:
        nxt = math.ceil(sl / step) * step
        if 0 <= (nxt - sl) / sl * 100 <= 0.5:
            sl = nxt * 1.0025
    else:
        nxt = math.floor(sl / step) * step
        if 0 <= (sl - nxt) / sl * 100 <= 0.5:
            sl = nxt * 0.9975
    sl_dist = abs(sl / price - 1) * 100
    # directional expected move: median 24h move in the trade direction,
    # last 30d (720 hourly values); fallback median absolute 24h move 90d
    signed30 = [(closes[i] / closes[i - 24] - 1) * 100
                for i in range(max(24, len(closes) - 720), len(closes))]
    if direction == -1:
        dir_moves = sorted(-r for r in signed30 if r < 0)
    else:
        dir_moves = sorted(r for r in signed30 if r > 0)
    if len(dir_moves) >= 50:
        dir_move = dir_moves[len(dir_moves) // 2]
    else:
        moves = [abs(closes[i] / closes[i - 24] - 1) * 100
                 for i in range(24, len(closes))]
        ms = sorted(moves[-2160:])
        dir_move = ms[len(ms) // 2] if ms else 0.0
    # net of costs: 0.15% round-trip taker fee only (no spread/funding in
    # kline data); used only for the v9 OB affordability decision.
    net_move = max(0.0, dir_move - 0.15)
    # v9 order-block stop (Tier-1 ratio bar 1.0)
    T4, _o4, _h4, _l4, _c4, _v4 = ctx['h4']
    close4 = T4 + 14400.0
    n4 = int(np.searchsorted(close4, tc, side='right'))
    live_obs = ctx['ob_snaps'].get(n4, [])
    ob_cand, ob_zone = ob_candidate(side, price, live_obs, atr_abs)
    sl, ob_used, ob_gap = gs.apply_ob_stop(side, price, sl, ob_cand, ob_zone,
                                           net_move, gs.TIERS[1]['ratio'])
    sl_dist = abs(sl / price - 1) * 100
    tp1 = price * (1 + direction * 1.5 * sl_dist / 100)
    tp2 = price * (1 + direction * 2.5 * sl_dist / 100)
    # TP3 via tp3_level with the prior daily swing (scanner v8)
    daily = [d for d in ctx['daily'] if d['t'] <= tc]
    swing = gs.prior_daily_swing(daily, direction, tp2)
    tp3, tp3_source = gs.tp3_level(price, direction, dir_move, sl_dist, swing)
    return dict(entry=float(price), sl=float(sl), tp1=float(tp1),
                tp2=float(tp2), tp3=float(tp3), sl_dist_pct=float(sl_dist),
                dir_move=float(dir_move), vol_factor=float(vfactor),
                own_ratio=float(own_ratio),
                mkt_ratio=(None if mr is None else float(mr)),
                ob_used=bool(ob_used), ob_gap=bool(ob_gap),
                tp3_source=tp3_source, p90_wick=float(p90),
                sl_v3=float(sl_v3))


# ----------------------------------------------------------------------
# Per-coin processing
# ----------------------------------------------------------------------
def process_coin(coin, meta):
    print(f'--- {coin} ---', flush=True)
    T15, O15, H15, L15, C15, V15 = load(coin, '15m')
    T1, O1, H1, L1, C1, V1 = load(coin, '1h')
    T4, O4, H4, L4, C4, V4 = load(coin, '4h')
    N = len(C15)
    close15 = T15 + 900.0
    # contiguity check on the 15m grid
    gaps = int(np.sum(np.diff(T15) != 900.0))
    print(f'  15m bars={N} {datetime.fromtimestamp(T15[0], timezone.utc)} -> '
          f'{datetime.fromtimestamp(T15[-1], timezone.utc)} gaps={gaps}', flush=True)
    meta['gaps'][coin] = gaps
    meta['n15'][coin] = N

    # --- 15m-native features (verbatim combo30) ---
    pat = patterns_15m(O15, H15, L15, C15)
    PB = pat['ss'] | pat['hangman']
    PU = pat['hammer'] | pat['invhammer'] | pat['mornstar']
    sw_b, sw_u = sweep_flags(H15, L15, C15)
    rsi = rsi_wilder(C15, 14)
    mom24 = np.full(N, np.nan)
    mom24[96:] = (C15[96:] - C15[:-96]) / C15[:-96]

    # --- slow features ---
    daily = resample_1h_to_daily(T1, O1, H1, L1, C1, V1)
    N_h, bias, n_levels = monthly_anchor(T15, H15, L15, C15, daily)
    meta['n_levels'][coin] = n_levels
    # VOLREG: mean |1h ret| last 24h mapped to the 15m grid (verbatim combo30)
    r1 = np.abs(np.diff(C1) / C1[:-1])
    r1 = np.concatenate([[np.nan], r1])
    vol24_1h = roll_mean(np.nan_to_num(r1, nan=0.0), 24)
    close1 = T1 + 3600.0
    idx1 = np.searchsorted(close1, close15, side='right') - 1
    idx1 = np.clip(idx1, 0, len(T1) - 1)
    vol24_15 = vol24_1h[idx1]
    # cutoffs from WARMUP only (bars with close < 2025-07-01)
    warm = close15 < WARMUP_END_TS
    m_w = mom24[warm]
    m_w = m_w[~np.isnan(m_w)]
    mom_lo = float(np.quantile(m_w, 0.10))
    mom_hi = float(np.quantile(m_w, 0.90))
    v_w = vol24_15[warm]
    v_w = v_w[~np.isnan(v_w)]
    volreg_cut = float(np.nanquantile(v_w, 0.75))
    meta['cutoffs'][coin] = dict(mom_lo=mom_lo, mom_hi=mom_hi,
                                 volreg_cut=volreg_cut)
    print(f'  levels={n_levels} mom deciles lo={mom_lo*100:.2f}% hi={mom_hi*100:.2f}% '
          f'volreg_cut={volreg_cut*100:.4f}% PB={int(PB.sum())} PU={int(PU.sum())} '
          f'swB={int(sw_b.sum())} swU={int(sw_u.sum())}', flush=True)

    FRESH = N_h <= 24
    BIAS_B = bias == 'SHORT'
    BIAS_U = bias == 'LONG'
    VOLREG = (~np.isnan(vol24_15)) & (vol24_15 >= volreg_cut)
    MOMREV_B = mom24 >= mom_hi
    MOMREV_U = mom24 <= mom_lo
    RSI_B = rsi > 70
    RSI_U = rsi < 30

    # --- trigger masks (verbatim conjunctions from trigger.py / combo30.py) ---
    masks = {
        'T11': (FRESH & BIAS_B & PB, 'SHORT'),
        'T13': (MOMREV_B & RSI_B & VOLREG, 'SHORT'),
        'T17': (sw_b & FRESH & VOLREG, 'SHORT'),
        'H29_SHORT': (sw_b & FRESH & VOLREG, 'SHORT'),
        'H29_LONG': (sw_u & FRESH & VOLREG, 'LONG'),
    }
    in_window = (close15 >= WIN_START_TS) & (close15 < WIN_END_TS)
    VALID = np.zeros(N, bool)
    VALID[200:] = True
    VALID &= in_window

    # --- 4h OB snapshots (incremental replay; verified vs order_blocks) ---
    h4dicts = [{'t': int(T4[i]), 'o': float(O4[i]), 'h': float(H4[i]),
                'l': float(L4[i]), 'c': float(C4[i])} for i in range(len(T4))]
    ob_snaps = build_ob_snapshots(h4dicts)
    ctx = {'h1': (T1, O1, H1, L1, C1, V1),
           'h4': (T4, O4, H4, L4, C4, V4),
           'daily': daily, 'ob_snaps': ob_snaps}

    out = defaultdict(list)
    dropped = []
    for key, (mask, side) in masks.items():
        raw = int((mask & in_window).sum())
        idxs = np.where(mask & VALID)[0]
        events = []
        last_taken = -10**9
        for i in idxs:
            if i - last_taken >= 96:
                events.append(int(i))
                last_taken = int(i)
        tid = 'H29' if key.startswith('H29') else key
        meta['raw'][tid][coin] += raw
        meta['dedup'][tid][coin] += len(events)
        meta['dedup_side'][tid][side][coin] += len(events)
        for i in events:
            tc = float(close15[i])
            entry = float(C15[i])
            lv = scanner_levels(coin, side, entry, tc, ctx)
            ts = datetime.fromtimestamp(tc, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            rec = {'ts': ts, 'coin': coin, 'side': side,
                   'entry': lv['entry'], 'sl': lv['sl'], 'tp1': lv['tp1'],
                   'tp2': lv['tp2'], 'tp3': lv['tp3'], 'lev': 20}
            # A TP at or below zero is not a price: the scanner's stop
            # formula (ATR(14) x vol factor, capped 2.5x) blows out to
            # 40%+ in genuine crash hours (e.g. THETA 2025-10-10, confirmed
            # real in the 15m bars), which puts a SHORT's TP2 below zero.
            # Such rows cannot be traded at any price, so they are dropped
            # (and saved to dropped_degenerate.jsonl for audit), not
            # re-priced: the SL/TP computation itself is unchanged.
            if lv['tp1'] <= 0 or lv['tp2'] <= 0 or lv['tp3'] <= 0 or lv['sl'] <= 0:
                dropped.append({**rec, 'sl_dist_pct': lv['sl_dist_pct'],
                                'drop_reason': 'tp_or_sl_le_zero'})
                meta['dropped'][tid][coin] += 1
                continue
            out[tid].append(rec)
            meta['sl_stats'][tid]['n'] += 1
            meta['sl_stats'][tid]['ob_used'] += int(lv['ob_used'])
            meta['sl_stats'][tid]['ob_gap'] += int(lv['ob_gap'])
            meta['sl_stats'][tid]['sl_dist_sum'] += lv['sl_dist_pct']
            meta['sl_stats'][tid]['tp3_source'][lv['tp3_source']] += 1
            meta['sl_stats'][tid]['vol_factor_sum'] += lv['vol_factor']
        print(f'  {key} {side}: raw={raw} dedup={len(events)}', flush=True)
    return out, dropped


def main():
    global MAJORS_1H
    for m in MAJORS:
        MAJORS_1H[m] = load(m, '1h')

    # --- verify incremental OB replay == gate_scan.order_blocks ---
    print('verifying OB replay vs gate_scan.order_blocks ...', flush=True)
    T4, O4, H4, L4, C4, _V4 = load('BTC', '4h')
    h4dicts = [{'t': int(T4[i]), 'o': float(O4[i]), 'h': float(H4[i]),
                'l': float(L4[i]), 'c': float(C4[i])} for i in range(len(T4))]
    snaps = build_ob_snapshots(h4dicts)
    for n4 in (500, 1500, 3000, len(h4dicts)):
        ref = [(k, lo, hi) for k, lo, hi, _t in gs.order_blocks(h4dicts[:n4])]
        got = snaps[n4]
        assert sorted(ref) == sorted(got), f'OB replay mismatch at n4={n4}: ref={len(ref)} got={len(got)}'
        print(f'  n4={n4}: order_blocks={len(ref)} replay={len(got)} MATCH', flush=True)

    meta = {'gaps': {}, 'n15': {}, 'n_levels': {}, 'cutoffs': {},
            'dropped': defaultdict(lambda: defaultdict(int)),
            'raw': defaultdict(lambda: defaultdict(int)),
            'dedup': defaultdict(lambda: defaultdict(int)),
            'dedup_side': defaultdict(lambda: defaultdict(lambda: defaultdict(int))),
            'sl_stats': defaultdict(lambda: {'n': 0, 'ob_used': 0, 'ob_gap': 0,
                                             'sl_dist_sum': 0.0, 'vol_factor_sum': 0.0,
                                             'tp3_source': Counter()})}
    all_events = defaultdict(list)
    all_dropped = []
    for coin in COINS:
        out, dropped = process_coin(coin, meta)
        all_dropped.extend(dropped)
        for tid, recs in out.items():
            all_events[tid].extend(recs)

    with open(f'{OUT}/dropped_degenerate.jsonl', 'w') as fh:
        for r in sorted(all_dropped, key=lambda r: (r['ts'], r['coin'])):
            fh.write(json.dumps(r) + '\n')
    print(f'dropped degenerate (TP/SL<=0): {len(all_dropped)} -> dropped_degenerate.jsonl', flush=True)

    for tid in ('T11', 'T13', 'T17', 'H29'):
        recs = sorted(all_events[tid], key=lambda r: (r['ts'], r['coin']))
        fn = f'{OUT}/events_{tid.lower()}.jsonl'
        with open(fn, 'w') as fh:
            for r in recs:
                fh.write(json.dumps(r) + '\n')
        print(f'{tid}: {len(recs)} events -> {fn}', flush=True)

    # serialisable meta
    m2 = {'gaps': meta['gaps'], 'n15': meta['n15'], 'n_levels': meta['n_levels'],
          'cutoffs': meta['cutoffs'],
          'dropped': {k: dict(v) for k, v in meta['dropped'].items()},
          'raw': {k: dict(v) for k, v in meta['raw'].items()},
          'dedup': {k: dict(v) for k, v in meta['dedup'].items()},
          'dedup_side': {k: {s: dict(v) for s, v in sv.items()}
                         for k, sv in meta['dedup_side'].items()},
          'sl_stats': {k: {'n': v['n'], 'ob_used': v['ob_used'],
                           'ob_gap': v['ob_gap'],
                           'mean_sl_dist_pct': (v['sl_dist_sum'] / v['n'] if v['n'] else None),
                           'mean_vol_factor': (v['vol_factor_sum'] / v['n'] if v['n'] else None),
                           'tp3_source': dict(v['tp3_source'])}
                      for k, v in meta['sl_stats'].items()}}
    json.dump(m2, open(f'{OUT}/build_meta.json', 'w'), indent=1)
    print('saved build_meta.json', flush=True)


if __name__ == '__main__':
    main()
