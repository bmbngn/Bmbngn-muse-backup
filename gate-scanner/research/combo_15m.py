"""Combo tests 1, 5, 10 — 15m-data cross-asset tests (BTC+ETH+BNB).
Test 1: pooled OB hold + FVG bounce (same per-coin definitions as the
  single-coin batches; pool the events; distance-matched base pooled with
  each coin's own median break distance).
Test 5: simultaneous signals — same reversal pattern fires on ALL 3 coins
  within the same 1h window; next-3h hit rate vs single-coin rate.
Test 10: triple sweep — all 3 coins sweep the same-side swing within the
  same 3h window; reversal rate vs single-coin sweep rate.
Data: Binance spot 15m, 16 Sep 2024 - 25 Nov 2026, aligned on identical UTC
timestamps (inner join). Method rules (BTC batch): n>=100 to claim; base rate
reported; split-sample first 70% vs last 30%.
"""
import numpy as np
from datetime import datetime, timezone, timedelta
import sys
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research')
from combo_lib import (load, arrays, se, split_rate, ob_events, fvg_events,
                       distance_matched_base, shooting_star_idx, bear_engulf_idx,
                       sweep_events, ifvg_events, dir3h_rate, WIB)

COINS = ['BTC', 'ETH', 'BNB']
m15 = {}
for s in COINS:
    rows = load(s, '15m')
    print(f'{s} 15m: {len(rows)}  {rows[0][0]} -> {rows[-1][0]}', flush=True)
    m15[s] = rows
ts_sets = [set(r[0] for r in m15[s]) for s in COINS]
common = sorted(set.intersection(*ts_sets))
print(f'common 15m timestamps: {len(common)} (BTC {len(m15["BTC"])}, ETH {len(m15["ETH"])}, BNB {len(m15["BNB"])})')
for s in COINS:
    print(f'  {s} rows dropped by inner join: {len(m15[s]) - len(common)}')
idx = {s: {r[0]: i for i, r in enumerate(m15[s])} for s in COINS}
T, O, H, L, C = {}, {}, {}, {}, {}
for s in COINS:
    sel = [m15[s][idx[s][t]] for t in common]
    T[s], O[s], H[s], L[s], C[s] = arrays(sel)
N = len(common)
SPLIT = int(N * 0.7)
print(f'aligned N={N}  {common[0]} -> {common[-1]}  split idx {SPLIT} = {common[SPLIT]} UTC', flush=True)

def rate_str(p, n):
    return f'{p*100:.1f}% (n={n}, SE {se(p,n)*100:.1f}pp)' if n else 'n=0'

def summarise_events(name, events):
    dec = [e for e in events if e['outcome'] in ('hold', 'break')]
    n = len(dec)
    holds = sum(1 for e in dec if e['outcome'] == 'hold')
    neither = sum(1 for e in events if e['outcome'] == 'neither')
    p = holds / n if n else float('nan')
    flags = [e['outcome'] == 'hold' for e in dec]
    idxs = [e['entry_idx'] for e in dec]
    (r1, n1), (r2, n2) = split_rate(flags, idxs, SPLIT)
    print(f'{name}: events={len(events)} decided={n} hold={holds} break={n-holds} '
          f'neither={neither} HOLD/BOUNCE {rate_str(p, n)} | first70 {r1*100:.1f}% (n={n1}) last30 {r2*100:.1f}% (n={n2})')
    return p, n

# =====================================================================
# TEST 1 — Pooled OB hold + FVG bounce
# =====================================================================
print('\n===== COMBO TEST 1 — POOLED OB HOLD + FVG BOUNCE =====')
print('Definitions: identical to single-coin tests 1/2 (v9 OB point-in-time;'
      ' unmitigated 15m FVG first retest; hold/bounce = >=0.5% away within 3h'
      ' without a 15m close through the far edge). Pooled = events from all'
      ' three coins combined. Distance-matched base: per coin, random 3h windows'
      ' with that coin\'s own median break distance (0.5% target vs barrier);'
      ' pooled base = events-weighted mean of the three per-coin bases.')
ob_all, fvg_all = [], []
per_coin = {}
for s in COINS:
    ev = ob_events(T[s], O[s], H[s], L[s], C[s])
    ob_all.extend(ev)
    bd = float(np.median([e['break_dist'] for e in ev])) if ev else float('nan')
    print(f'{s} OBs: retested events={len(ev)} median break dist {bd:.3f}%', flush=True)
    summarise_events(f'  {s} OB', ev)
    per_coin[s] = {'ob': ev, 'ob_bd': bd}
p_ob, n_ob = summarise_events('POOLED OB', ob_all)
# pooled matched base for OB (per-coin base, weighted by decided n)
base_num = base_den = 0
for s in COINS:
    ev = per_coin[s]['ob']
    dec_n = len([e for e in ev if e['outcome'] in ('hold', 'break')])
    (bb, bn), (br, bnr) = distance_matched_base(C[s], H[s], L[s], 0.005, per_coin[s]['ob_bd'] / 100)
    print(f'  {s} matched base: bull {bb*100:.1f}% (n={bn}) bear {br*100:.1f}% (n={bnr})')
    base_num += (bb * bn + br * bnr); base_den += (bn + bnr)
print(f'POOLED OB distance-matched base: {base_num/base_den*100:.1f}% (n={base_den} base windows)')
print('Single-coin reference: BTC 69.4% vs base 71.2/73.3%; ETH 78.6% vs 80.3/81.6%; BNB 75.6% vs 71.4/73.8%.')

for s in COINS:
    ev, formed, dead = fvg_events(T[s], O[s], H[s], L[s], C[s])
    fvg_all.extend(ev)
    bd = float(np.median([e['break_dist'] for e in ev])) if ev else float('nan')
    print(f'{s} FVGs: formed={formed} inverted-before-retest={dead} retested={len(ev)} median break dist {bd:.3f}%', flush=True)
    summarise_events(f'  {s} FVG', ev)
    per_coin[s]['fvg'] = ev; per_coin[s]['fvg_bd'] = bd
p_fvg, n_fvg = summarise_events('POOLED FVG', fvg_all)
base_num = base_den = 0
for s in COINS:
    ev = per_coin[s]['fvg']
    (bb, bn), (br, bnr) = distance_matched_base(C[s], H[s], L[s], 0.005, per_coin[s]['fvg_bd'] / 100)
    print(f'  {s} matched base: bull {bb*100:.1f}% (n={bn}) bear {br*100:.1f}% (n={bnr})')
    base_num += (bb * bn + br * bnr); base_den += (bn + bnr)
print(f'POOLED FVG distance-matched base: {base_num/base_den*100:.1f}% (n={base_den} base windows)')
print('Single-coin reference: BTC 28.4% vs base 23.9/25.0%; ETH 39.3% vs 34.7/34.1%; BNB 32.5% vs 29.3/29.4%.')

# =====================================================================
# TEST 5 — Simultaneous signals (same pattern on all 3 coins, same 1h window)
# =====================================================================
print('\n===== COMBO TEST 5 — SIMULTANEOUS SIGNALS =====')
print('Definitions: patterns exactly as in single-coin test 6 (shooting star:'
      ' upper wick >= 2x body, body <= range/3, after uptrend C[i-1]>C[i-6];'
      ' bearish engulfing; FULL IFVG+sweep+HTF per btc_ifvg.py, dedup >=12'
      ' candles per side). A 1h window = a UTC clock hour (4 x 15m candles).'
      ' Event = the pattern fires on ALL 3 coins within the same 1h window'
      ' with the SAME predicted direction (bearish for SS/engulfing; same side'
      ' for IFVG). Outcome per coin = predicted direction over next 3h'
      ' (C[i+12] vs C[i], i = the coin\'s own firing candle). Pooled hit ='
      ' across the 3 coins (n = 3 x windows); unanimous = all 3 coins correct'
      ' in the same window. Base: single-coin rates (SS ~51%, engulf ~47%,'
      ' IFVG BTC 50.7% / ETH 57.5% / BNB 52.6%).')
# 1h window id for each 15m index: floor to UTC hour
win_id = np.array([int(t.timestamp() // 3600) for t in common])

def pattern_maps(kind):
    """Returns dict coin -> dict window_id -> list of (idx15, bearish_bool)."""
    out = {}
    for s in COINS:
        if kind == 'ss':
            ev = [(i, True) for i in shooting_star_idx(O[s], H[s], L[s], C[s])]
        elif kind == 'engulf':
            ev = [(i, True) for i in bear_engulf_idx(O[s], H[s], L[s], C[s])]
        elif kind == 'ifvg':
            # IFVG needs 1h closes for nothing except HTF (built from 15m); pass C1h=None
            h1rows = load(s, '1h')
            _, _, _, _, C1 = arrays(h1rows)
            ev = ifvg_events(T[s], O[s], H[s], L[s], C[s], None, C1)
        else:
            raise ValueError(kind)
        # single-coin rate for reference
        r, n = dir3h_rate(C[s], ev)
        print(f'  {s} {kind}: n={n} dir3h={r*100:.1f}%', flush=True)
        m = {}
        for i, b in ev:
            m.setdefault(int(win_id[i]), []).append((i, b))
        out[s] = m
    return out

for kind, label in (('ss', 'shooting star (bearish)'),
                    ('engulf', 'bearish engulfing'),
                    ('ifvg', 'FULL IFVG+sweep+HTF')):
    print(f'\n--- {label} ---')
    maps = pattern_maps(kind)
    wins = sorted(set(maps['BTC']) & set(maps['ETH']) & set(maps['BNB']))
    # keep windows where all three agree on direction
    agree_wins = []
    for w in wins:
        b = [maps[s][w][0][1] for s in COINS]
        if b[0] == b[1] == b[2]:
            agree_wins.append(w)
    print(f'windows with pattern on all 3 coins: {len(wins)}; same-direction: {len(agree_wins)}')
    if agree_wins:
        # pooled per-coin outcomes
        hits, idxs = [], []
        unan_hits, unan_idx = [], []
        for w in agree_wins:
            ok = True
            for s in COINS:
                i, b = maps[s][w][0]
                if i + 12 >= N:
                    ok = False; break
                h = (C[s][i + 12] < C[s][i]) == b
                hits.append(h); idxs.append(i)
                ok = ok and h
            if ok:
                unan_hits.append(True); unan_idx.append(w)
            else:
                unan_hits.append(False); unan_idx.append(w)
        p = float(np.mean(hits))
        (r1, n1), (r2, n2) = split_rate(hits, idxs, SPLIT)
        print(f'SIMULTANEOUS {label}: windows n={len(agree_wins)} pooled per-coin hit={rate_str(p, len(hits))} '
              f'| unanimous (all 3 correct) {float(np.mean(unan_hits))*100:.1f}% (n={len(unan_hits)}) '
              f'| split pooled {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')
    else:
        print(f'SIMULTANEOUS {label}: n=0 windows — no test possible.')

# =====================================================================
# TEST 10 — Triple sweep
# =====================================================================
print('\n===== COMBO TEST 10 — TRIPLE SWEEP =====')
print('Definitions: sweep exactly as in single-coin test 10 (15m wick beyond'
      ' prior-20-candle swing high/low, closes back inside). A 3h window = 12'
      ' consecutive 15m candles. Event = all 3 coins sweep the SAME side'
      ' (all highs or all lows) with at least one sweep each inside the same'
      ' 3h window. Outcome per coin = reversal direction over the next 3h'
      ' from the coin\'s own last sweep candle in the window (C[i+12] vs C[i]).'
      ' Pooled hit = across the 3 coins. Base: single-coin sweep rates'
      ' (BTC 52.3% n=7,578; ETH 53.1% n=7,181; BNB 51.5% n=7,773) and plain'
      ' 3h directional base ~50%.')
sweeps = {}
for s in COINS:
    ev = sweep_events(O[s], H[s], L[s], C[s])
    sweeps[s] = ev
    hits = 0; n = 0
    for i, side, d in ev:
        rev = (C[s][i + 12] < C[s][i]) if side == 'hi' else (C[s][i + 12] > C[s][i])
        hits += int(rev); n += 1
    print(f'  {s} sweeps: n={n} pooled reversal {hits/n*100:.1f}%', flush=True)
# window the sweeps: 3h windows aligned to 15m index // 12
sw_by_win = {}
for s in COINS:
    m = {}
    for i, side, d in sweeps[s]:
        m.setdefault(i // 12, []).append((i, side))
    sw_by_win[s] = m
wins = sorted(set(sw_by_win['BTC']) & set(sw_by_win['ETH']) & set(sw_by_win['BNB']))
for side in ('hi', 'lo'):
    ev_wins = []
    for w in wins:
        ok = True
        last = {}
        for s in COINS:
            cand = [x for x in sw_by_win[s][w] if x[1] == side]
            if not cand:
                ok = False; break
            last[s] = max(x[0] for x in cand)
        if ok:
            ev_wins.append((w, last))
    hits, idxs = [], []
    for w, last in ev_wins:
        for s in COINS:
            i = last[s]
            if i + 12 >= N:
                continue
            rev = (C[s][i + 12] < C[s][i]) if side == 'hi' else (C[s][i + 12] > C[s][i])
            hits.append(rev); idxs.append(i)
    if hits:
        p = float(np.mean(hits))
        (r1, n1), (r2, n2) = split_rate(hits, idxs, SPLIT)
        print(f'TRIPLE SWEEP {side} ({"highs" if side=="hi" else "lows"}): windows n={len(ev_wins)} '
              f'pooled per-coin reversal={rate_str(p, len(hits))} | split {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')
    else:
        print(f'TRIPLE SWEEP {side}: n=0')
# combined both sides
all_hits, all_idxs = [], []
for side in ('hi', 'lo'):
    for w in wins:
        last = {}
        ok = True
        for s in COINS:
            cand = [x for x in sw_by_win[s][w] if x[1] == side]
            if not cand:
                ok = False; break
            last[s] = max(x[0] for x in cand)
        if not ok:
            continue
        for s in COINS:
            i = last[s]
            if i + 12 >= N:
                continue
            rev = (C[s][i + 12] < C[s][i]) if side == 'hi' else (C[s][i + 12] > C[s][i])
            all_hits.append(rev); all_idxs.append(i)
if all_hits:
    p = float(np.mean(all_hits))
    (r1, n1), (r2, n2) = split_rate(all_hits, all_idxs, SPLIT)
    print(f'TRIPLE SWEEP both sides pooled: pooled per-coin reversal={rate_str(p, len(all_hits))} '
          f'| split {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')
# dedup sensitivity: windows >= 12 candles apart are already non-overlapping by
# construction (windows are disjoint 12-candle blocks), so no extra dedup needed.
print('\nDONE combo_15m')
