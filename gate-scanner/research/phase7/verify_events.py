#!/usr/bin/env python3
"""Independent verification of phase7 event lists.

1. Schema/window/arithmetic checks on all four JSONL files.
2. H29-SHORT vs T17 file equality (the two masks are the same conjunction).
3. Hand spot-checks: 3 events per trigger, recomputed from the raw klines
   with plain-loop code (not the vectorised build code): candle close ==
   entry, pattern/sweep shape numbers, Wilder RSI(14), 24h momentum vs the
   warmup decile cutoff, hot-vol (mean |1h ret| last 24h vs warmup
   top-quartile cutoff), fresh anchor (a monthly level touched within the
   last 96 bars = 24h) + monthly bias of the nearest-touched level.
"""
import os, sys, json, glob, csv, io, zipfile, math
from datetime import datetime, timezone
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, '/home/hatch/workspace/gate-scanner')
import gate_scan as gs

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/phase7'
WIN_START = datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp()
WIN_END = datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp()
META = json.load(open(f'{OUT}/build_meta.json'))


def load(sym, tf):
    suffix = {'15m': '15', '1h': '1h', '4h': '4h'}[tf]
    rows = []
    for fn in sorted(glob.glob(f'{BASE}/{sym.lower()}_klines{suffix}/*.zip')):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0]); ts = ts / 1000 if ts < 10**14 else ts / 10**6
            rows.append((ts, float(rec[1]), float(rec[2]), float(rec[3]),
                         float(rec[4]), float(rec[5])))
    rows.sort()
    a = np.array(rows, dtype=np.float64)
    return a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]


def resample_daily(T1, O1, H1, L1, C1, V1):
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


def rsi_loop(C, i, period=14):
    # Wilder RSI(14) ending at bar i, plain loop
    gains, losses = [], []
    for k in range(i - period + 1, i + 1):
        d = C[k] - C[k - 1]
        gains.append(max(d, 0.0)); losses.append(max(-d, 0.0))
    ag = sum(gains) / period; al = sum(losses) / period
    if al == 0:
        return 100.0
    # Wilder smoothing over the whole history up to i
    ag = sum(max(C[k] - C[k - 1], 0.0) for k in range(1, period + 1)) / period
    al = sum(max(C[k - 1] - C[k], 0.0) for k in range(1, period + 1)) / period
    for k in range(period + 1, i + 1):
        d = C[k] - C[k - 1]
        ag = (ag * (period - 1) + max(d, 0.0)) / period
        al = (al * (period - 1) + max(-d, 0.0)) / period
    return 100 - 100 / (1 + ag / al) if al > 0 else 100.0


CACHE = {}


def coin_data(coin):
    if coin not in CACHE:
        T15, O15, H15, L15, C15, V15 = load(coin, '15m')
        T1, O1, H1, L1, C1, V1 = load(coin, '1h')
        daily = resample_daily(T1, O1, H1, L1, C1, V1)
        levels, _ = gs.monthly_levels(daily)
        CACHE[coin] = dict(T15=T15, O15=O15, H15=H15, L15=L15, C15=C15,
                           T1=T1, C1=C1, daily=daily, levels=levels)
    return CACHE[coin]


def nearest_anchor(coin, i):
    """Plain-loop nearest-touched monthly level at 15m bar i.
    Returns (N_hours, kind, level) with the combo30/scanner rule:
    level dated month M usable from start of month M+2; touch = 15m bar
    high/low within 0.35% of the level."""
    d = coin_data(coin)
    T15, H15, L15, C15 = d['T15'], d['H15'], d['L15'], d['C15']
    best = None
    for kind, lvl, mdate in d['levels']:
        y, m = int(mdate[:4]), int(mdate[5:7])
        am, ay = m + 2, y
        while am > 12:
            am -= 12; ay += 1
        avail = datetime(ay, am, 1, tzinfo=timezone.utc).timestamp()
        if T15[i] < avail:
            continue
        last = -1
        for k in range(0, i + 1):
            if T15[k] < avail:
                continue
            if L15[k] <= lvl * 1.0035 and H15[k] >= lvl * 0.9965:
                last = k
        if last < 0:
            continue
        n_h = (i - last) * 0.25
        if best is None or n_h < best[0]:
            best = (n_h, kind, lvl)
    return best


def volreg_value(coin, tc):
    """Mean |1h return| over the last 24h ending at 15m close tc."""
    d = coin_data(coin)
    T1, C1 = d['T1'], d['C1']
    close1 = T1 + 3600.0
    j = int(np.searchsorted(close1, tc, side='right')) - 1
    rets = [abs(C1[k] / C1[k - 1] - 1) for k in range(j - 23, j + 1)]
    return sum(rets) / len(rets)


# ------------------------------------------------------------------
# 1. Schema / arithmetic checks
# ------------------------------------------------------------------
print('=== SCHEMA CHECKS ===')
totals = {}
for tid in ('T11', 'T13', 'T17', 'H29'):
    fn = f'{OUT}/events_{tid.lower()}.jsonl'
    recs = [json.loads(l) for l in open(fn)]
    totals[tid] = recs
    assert recs, tid
    seen = set()
    prev_ts = None
    for r in recs:
        assert list(r.keys()) == ['ts', 'coin', 'side', 'entry', 'sl', 'tp1',
                                  'tp2', 'tp3', 'lev'], r
        assert r['lev'] == 20, r
        t = datetime.strptime(r['ts'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp()
        assert WIN_START <= t < WIN_END, r
        assert r['ts'].endswith('Z')
        assert (r['coin'], r['ts'], r['side']) not in seen
        seen.add((r['coin'], r['ts'], r['side']))
        d = 1 if r['side'] == 'LONG' else -1
        e, sl, tp1, tp2, tp3 = r['entry'], r['sl'], r['tp1'], r['tp2'], r['tp3']
        assert e > 0 and sl > 0 and tp1 > 0 and tp2 > 0 and tp3 > 0, r
        assert (sl - e) * d < 0, f"SL on wrong side {r}"
        assert (tp1 - e) * d > 0 and (tp2 - e) * d > 0 and (tp3 - e) * d > 0, r
        sld = abs(sl / e - 1) * 100
        assert abs(tp1 - e * (1 + d * 1.5 * sld / 100)) <= max(1e-9, abs(e) * 1e-9), r
        assert abs(tp2 - e * (1 + d * 2.5 * sld / 100)) <= max(1e-9, abs(e) * 1e-9), r
        assert abs(tp3 - e) >= abs(tp2 - e) - max(1e-12, abs(e) * 1e-12), f"TP3 inside TP2 {r}"
        # entry == raw 15m close at that timestamp
        cd = coin_data(r['coin'])
        j = int(np.searchsorted(cd['T15'] + 900.0, t, side='left'))
        assert abs(cd['C15'][j] - e) <= abs(e) * 1e-12, f"entry != raw close {r}"
    # sorted by ts, dedupe gap >= 96 bars per (coin, side)
    by_coin_side = defaultdict(list)
    for r in recs:
        by_coin_side[(r['coin'], r['side'])].append(r['ts'])
    for k, tss in by_coin_side.items():
        assert tss == sorted(tss), k
        for a, b in zip(tss, tss[1:]):
            ta = datetime.strptime(a, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
            tb = datetime.strptime(b, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
            assert (tb - ta).total_seconds() >= 96 * 900, (k, a, b)
    per_coin = Counter(r['coin'] for r in recs)
    per_side = Counter(r['side'] for r in recs)
    print(f'{tid}: n={len(recs)} sides={dict(per_side)} per-coin={dict(sorted(per_coin.items()))}')
print('schema checks: ALL PASS')

# H29 SHORT == T17 ?
h29_short = [json.dumps(r, sort_keys=True) for r in totals['H29'] if r['side'] == 'SHORT']
t17 = [json.dumps(r, sort_keys=True) for r in totals['T17']]
print(f'H29 SHORT rows == T17 rows: {sorted(h29_short) == sorted(t17)} '
      f'(H29 SHORT n={len(h29_short)}, T17 n={len(t17)})')

# ------------------------------------------------------------------
# 2. Hand spot-checks (3 per trigger)
# ------------------------------------------------------------------
print('\n=== HAND SPOT-CHECKS (recomputed from raw klines, plain loops) ===')


def check_event(tid, r):
    coin, side = r['coin'], r['side']
    d = coin_data(coin)
    T15, O15, H15, L15, C15 = d['T15'], d['O15'], d['H15'], d['L15'], d['C15']
    tc = datetime.strptime(r['ts'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp()
    i = int(np.searchsorted(T15 + 900.0, tc, side='left'))
    assert abs(C15[i] - r['entry']) < abs(r['entry']) * 1e-12
    o, h, l, c = O15[i], H15[i], L15[i], C15[i]
    body, rng = abs(c - o), h - l
    upper, lower = h - max(o, c), min(o, c) - l
    uptrend = C15[i - 1] > C15[i - 6]
    downtrend = C15[i - 1] < C15[i - 6]
    ss = rng > 0 and upper >= 2 * max(body, 1e-9) and lower <= body and body <= rng / 3 and uptrend
    hm = rng > 0 and lower >= 2 * max(body, 1e-9) and upper <= body and body <= rng / 3 and uptrend
    ham = rng > 0 and lower >= 2 * max(body, 1e-9) and upper <= body and body <= rng / 3 and downtrend
    ih = rng > 0 and upper >= 2 * max(body, 1e-9) and lower <= body and body <= rng / 3 and downtrend
    pb = ss or hm
    pu = ham or ih
    # morning star (3-bar) for completeness
    ms = (C15[i - 2] < O15[i - 2] and abs(C15[i - 1] - O15[i - 1]) <= (H15[i - 1] - L15[i - 1]) / 3
          and C15[i] > O15[i] and C15[i] > (O15[i - 2] + C15[i - 2]) / 2 and downtrend)
    pu = pu or ms
    sw_hi = max(H15[i - 20:i]); sw_lo = min(L15[i - 20:i])
    sw_b = h > sw_hi and c < sw_hi
    sw_u = l < sw_lo and c > sw_lo
    rsi = rsi_loop(C15, i)
    mom24 = C15[i] / C15[i - 96] - 1
    cut = META['cutoffs'][coin]
    vr = volreg_value(coin, tc)
    anch = nearest_anchor(coin, i)
    fresh = anch is not None and anch[0] <= 24
    bias = None
    if anch is not None:
        _n, kind, lvl = anch
        bias = 'LONG' if ((kind == 'S' and c >= lvl) or (kind == 'R' and c > lvl)) else 'SHORT'
    print(f"[{tid}] {coin} {side} {r['ts']} entry={r['entry']:.6g} "
          f"SLdist={abs(r['sl']/r['entry']-1)*100:.2f}%")
    print(f"  candle O={o:.6g} H={h:.6g} L={l:.6g} C={c:.6g} body={body:.6g} "
          f"range={rng:.6g} upper={upper:.6g} lower={lower:.6g} uptrend={uptrend}")
    print(f"  PB(shooting={ss},hangman={hm})={pb} PU={pu} | "
          f"sweepHigh: H {h:.6g} > prior20max {sw_hi:.6g} & C {c:.6g} < max -> {sw_b} | "
          f"sweepLow: L {l:.6g} < prior20min {sw_lo:.6g} & C > min -> {sw_u}")
    print(f"  RSI14={rsi:.1f} mom24={mom24*100:.2f}% (cut hi={cut['mom_hi']*100:.2f}% / "
          f"lo={cut['mom_lo']*100:.2f}%) vol24={vr*100:.4f}% (cut={cut['volreg_cut']*100:.4f}%)")
    print(f"  anchor: nearest={anch} fresh(N<=24h)={fresh} bias={bias}")
    ok = {'T11': pb and fresh and bias == 'SHORT',
          'T13': mom24 >= cut['mom_hi'] and rsi > 70 and vr >= cut['volreg_cut'],
          'T17': sw_b and fresh and vr >= cut['volreg_cut'],
          'H29': ((sw_b and side == 'SHORT') or (sw_u and side == 'LONG'))
                 and fresh and vr >= cut['volreg_cut']}[tid]
    print(f"  -> trigger conditions re-verified: {ok}")
    assert ok, f'spot-check FAILED {tid} {r}'
    return ok


for tid in ('T11', 'T13', 'T17', 'H29'):
    recs = totals[tid]
    picks = [recs[0], recs[len(recs) // 2], recs[-1]]
    if tid == 'H29':
        longs = [r for r in recs if r['side'] == 'LONG']
        picks = [recs[0], longs[len(longs) // 2], recs[-1]]
    for r in picks:
        check_event(tid, r)
print('\nALL SPOT-CHECKS PASS (12/12)')
