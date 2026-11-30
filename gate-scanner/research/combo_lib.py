"""Shared loader + pattern/structure definitions for the combo (cross-asset) batch.
Definitions copied exactly from the single-coin workers:
  - OB/FVG: bnb_structure.py (v9 OB definition, 15m FVG)
  - IFVG/sweep/HTF/shooting star/engulfing: bnb_hours_regimes.py (from /tmp/btc_ifvg.py)
  - vol clustering / sweep depth: bnb_vol_sweep.py
Timestamp normalisation: open_time >= 1e14 -> microseconds (/1e6) else ms (/1e3).
Window: 16 Sep 2024 - 25 Nov 2026. All hour-of-day work in WIB (UTC+7).
"""
import csv, io, zipfile, glob, os, math, bisect, statistics
from datetime import datetime, timezone, timedelta
import numpy as np

WIB = timezone(timedelta(hours=7))
START = datetime(2024, 9, 16, tzinfo=timezone.utc)
BASE = '/home/hatch/workspace/gate-scanner/research/data'
SYMS = {'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT', 'BNB': 'BNBUSDT'}


def load(sym, tf):
    """tf '15m' or '1h'. Returns list of (datetime UTC, O, H, L, C) sorted."""
    suffix = '15' if tf == '15m' else '1h'
    pat = f'{BASE}/{sym.lower()}_klines{suffix}/*.zip'
    rows = []
    for fn in sorted(glob.glob(pat)):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            rows.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
    rows.sort()
    return rows


def arrays(rows):
    T = np.array([r[0].timestamp() for r in rows])
    O = np.array([r[1] for r in rows]); H = np.array([r[2] for r in rows])
    L = np.array([r[3] for r in rows]); C = np.array([r[4] for r in rows])
    return T, O, H, L, C


def se(p, n):
    return math.sqrt(p * (1 - p) / n) if n else float('nan')


def split_rate(flags, idx, split):
    """flags: boolean array aligned with idx positions. Returns (first70, last30)
    as (rate, n) tuples."""
    f1 = [f for f, i in zip(flags, idx) if i < split]
    f2 = [f for f, i in zip(flags, idx) if i >= split]
    r1 = (float(np.mean(f1)), len(f1)) if f1 else (float('nan'), 0)
    r2 = (float(np.mean(f2)), len(f2)) if f2 else (float('nan'), 0)
    return r1, r2


# ---------------------------------------------------------------- OB / FVG
def build_4h(T, O, H, L, C):
    """UTC-aligned 4h candles from 15m arrays. Returns list of dicts."""
    four = []
    cur_block = None; cur = None
    for i in range(len(T)):
        t = datetime.fromtimestamp(T[i], timezone.utc)
        block = t.replace(minute=0, second=0, microsecond=0, hour=(t.hour // 4) * 4)
        if cur is None or cur_block != block:
            if cur is not None:
                four.append(cur)
            cur_block = block; cur = [i, O[i], H[i], L[i], C[i], t]
        else:
            cur[0] = i; cur[2] = max(cur[2], H[i]); cur[3] = min(cur[3], L[i])
            cur[4] = C[i]; cur[5] = t
    if cur is not None:
        four.append(cur)
    return four


def outcome_3h(C, H, L, entry_idx, kind, lo, hi, pct=0.005):
    N = len(C)
    ref = C[entry_idx]
    if kind == 'bull':
        tgt = ref * (1 + pct)
        for m in range(entry_idx + 1, min(entry_idx + 13, N)):
            if C[m] < lo:
                return 'break'
            if H[m] >= tgt:
                return 'hold'
        return 'neither'
    tgt = ref * (1 - pct)
    for m in range(entry_idx + 1, min(entry_idx + 13, N)):
        if C[m] > hi:
            return 'break'
        if L[m] <= tgt:
            return 'hold'
    return 'neither'


def ob_events(T, O, H, L, C):
    """Point-in-time v9 OB first-retest events. Returns list of dicts
    (kind, entry_idx, outcome, lo, hi, break_dist_pct)."""
    four = build_4h(T, O, H, L, C)
    F4 = len(four)
    f_end = np.array([f[0] for f in four])
    f_o = np.array([f[1] for f in four]); f_h = np.array([f[2] for f in four])
    f_l = np.array([f[3] for f in four]); f_c = np.array([f[4] for f in four])
    f_t = np.array([f[5].timestamp() for f in four])
    N = len(C)
    bodies = np.abs(f_c - f_o)
    cands = []
    for i in range(2, F4):
        med = statistics.median(bodies[max(0, i - 20):i])
        if abs(f_c[i] - f_o[i]) < 1.2 * med:
            continue
        if f_c[i] < f_l[i - 1] and f_c[i - 1] > f_o[i - 1]:
            cands.append(('bear', f_l[i - 1], f_h[i - 1], i))
        elif f_c[i] > f_h[i - 1] and f_c[i - 1] < f_o[i - 1]:
            cands.append(('bull', f_l[i - 1], f_h[i - 1], i))
    events = []
    for kind, lo, hi, fi in cands:
        start = f_end[fi] + 1
        if start >= N - 13:
            continue
        seg_c = C[start:]
        inside_mask = (seg_c >= lo) & (seg_c <= hi)
        thr_mask = (seg_c < lo) if kind == 'bull' else (seg_c > hi)
        has_in = bool(np.any(inside_mask)); has_thr = bool(np.any(thr_mask))
        if not has_in and not has_thr:
            continue
        in_i = int(np.argmax(inside_mask)) if has_in else -1
        th_i = int(np.argmax(thr_mask)) if has_thr else -1
        if has_thr and (not has_in or th_i < in_i):
            continue
        eidx = start + in_i
        if eidx >= N - 12:
            continue
        bd = (C[eidx] - lo) / C[eidx] * 100 if kind == 'bull' else (hi - C[eidx]) / C[eidx] * 100
        events.append(dict(kind=kind, entry_idx=int(eidx),
                           outcome=outcome_3h(C, H, L, int(eidx), kind, lo, hi),
                           lo=lo, hi=hi, break_dist=bd))
    return events


def fvg_events(T, O, H, L, C):
    """Unmitigated 15m FVG first-retest events. Returns (events, n_formed,
    n_inverted_before_retest)."""
    N = len(C)
    fvg_idx = []
    for j in range(2, N):
        if L[j] > H[j - 2]:
            fvg_idx.append(('bull', j, H[j - 2], L[j]))
        elif H[j] < L[j - 2]:
            fvg_idx.append(('bear', j, H[j], L[j - 2]))
    events = []
    dead = 0
    for kind, j, lo, hi in fvg_idx:
        start = j + 1
        if start >= N - 13:
            continue
        seg = C[start:]
        inside_mask = (seg >= lo) & (seg <= hi)
        thr_mask = (seg < lo) if kind == 'bull' else (seg > hi)
        has_in = bool(np.any(inside_mask)); has_thr = bool(np.any(thr_mask))
        if not has_in and not has_thr:
            continue
        in_i = int(np.argmax(inside_mask)) if has_in else -1
        th_i = int(np.argmax(thr_mask)) if has_thr else -1
        if has_thr and (not has_in or th_i < in_i):
            dead += 1
            continue
        eidx = start + in_i
        if eidx >= N - 12:
            continue
        bd = (C[eidx] - lo) / C[eidx] * 100 if kind == 'bull' else (hi - C[eidx]) / C[eidx] * 100
        events.append(dict(kind=kind, entry_idx=int(eidx),
                           outcome=outcome_3h(C, H, L, int(eidx), kind, lo, hi),
                           lo=lo, hi=hi, break_dist=bd))
    return events, len(fvg_idx), dead


def distance_matched_base(C, H, L, target_pct, break_dist_pct, n_seed=0, step=12):
    """Random 3h windows (every `step`th candle): win among decided where
    target = +target_pct reached before a close through the barrier at
    break_dist_pct on the adverse side. Returns (bull_rate, bull_n,
    bear_rate, bear_n) as win-among-decided rates."""
    N = len(C)
    rng = np.random.default_rng(12345)
    out = {}
    for kind in ('bull', 'bear'):
        wins = dec = 0
        for k in range(0, N - 12, step):
            ref = C[k]
            if kind == 'bull':
                tgt = ref * (1 + target_pct)
                barr = ref * (1 - break_dist_pct)
                decided = None
                for m in range(k + 1, k + 13):
                    if C[m] < barr:
                        decided = False; break
                    if H[m] >= tgt:
                        decided = True; break
                if decided is None:
                    continue
                dec += 1; wins += int(decided)
            else:
                tgt = ref * (1 - target_pct)
                barr = ref * (1 + break_dist_pct)
                decided = None
                for m in range(k + 1, k + 13):
                    if C[m] > barr:
                        decided = False; break
                    if L[m] <= tgt:
                        decided = True; break
                if decided is None:
                    continue
                dec += 1; wins += int(decided)
        out[kind] = (wins / dec if dec else float('nan'), dec)
    return out['bull'], out['bear']


# ---------------------------------------------------------------- patterns (15m)
def shooting_star_idx(O, H, L, C):
    N = len(C)
    out = []
    for i in range(6, N):
        o, h, l, c = O[i], H[i], L[i], C[i]
        body = abs(c - o); rng = h - l
        upper = h - max(o, c); lower = min(o, c) - l
        if rng > 0 and upper >= 2 * max(body, 1e-9) and lower <= body and body <= rng / 3 \
                and C[i - 1] > C[i - 6]:
            out.append(i)
    return out


def bear_engulf_idx(O, H, L, C):
    N = len(C)
    return [i for i in range(1, N)
            if C[i - 1] > O[i - 1] and C[i] < O[i]
            and O[i] >= C[i - 1] and C[i] <= O[i - 1]]


def sweep_events(O, H, L, C):
    """Returns list of (idx15, side 'hi'/'lo', depth_pct). Same def as btc_ifvg.py."""
    N = len(C)
    ev = []
    for i in range(20, N - 12):
        sh = H[i - 20:i].max(); sl = L[i - 20:i].min()
        if H[i] > sh and C[i] < sh:
            ev.append((i, 'hi', (H[i] - sh) / sh * 100))
        if L[i] < sl and C[i] > sl:
            ev.append((i, 'lo', (sl - L[i]) / sl * 100))
    return ev


def ifvg_events(T, O, H, L, C, T1h, C1h):
    """FULL IFVG + sweep + HTF, exactly as bnb_hours_regimes.py.
    Returns list of (idx15, bearish_bool). Dedup >=12 candles per side."""
    N = len(C)
    N1 = len(C1h)
    # 4h candles from 15m
    four = build_4h(T, O, H, L, C)
    four_end = [f[0] for f in four]
    htf_high = [None] * N; htf_low = [None] * N
    for i in range(N):
        j = bisect.bisect_right(four_end, i) - 1
        if j >= 11:
            window = four[j - 11:j + 1]
            htf_high[i] = max(f[2] for f in window)
            htf_low[i] = min(f[3] for f in window)
    sweep_hi = [False] * N; sweep_lo = [False] * N
    for i in range(20, N):
        sh = max(H[i - 20:i]); sl = min(L[i - 20:i])
        if H[i] > sh and C[i] < sh:
            sweep_hi[i] = True
        if L[i] < sl and C[i] > sl:
            sweep_lo[i] = True
    inv_bear = [False] * N; inv_bull = [False] * N
    for j in range(2, N):
        if L[j] > H[j - 2]:
            for k in range(j + 1, min(j + 21, N)):
                if C[k] < H[j - 2]:
                    inv_bear[k] = True; break
        if H[j] < L[j - 2]:
            for k in range(j + 1, min(j + 21, N)):
                if C[k] > L[j - 2]:
                    inv_bull[k] = True; break

    def near_htf(k, bearish):
        if bearish:
            return htf_high[k] is not None and abs(C[k] - htf_high[k]) / C[k] <= 0.005
        return htf_low[k] is not None and abs(C[k] - htf_low[k]) / C[k] <= 0.005

    def swept(k, bearish):
        lo, hi = max(0, k - 12), k + 1
        return any(sweep_hi[s] for s in range(lo, hi)) if bearish else any(sweep_lo[s] for s in range(lo, hi))

    full_ev = []
    last = {'b': -100, 'u': -100}
    for k in range(25, N - 13):
        for bearish in (True, False):
            inv = inv_bear[k] if bearish else inv_bull[k]
            if inv and swept(k, bearish) and near_htf(k, bearish):
                key = 'b' if bearish else 'u'
                if k - last[key] < 12:
                    continue
                last[key] = k
                full_ev.append((k, bearish))
    return full_ev


def dir3h_rate(C, events):
    """events: list of (idx15, bearish_bool). Returns (rate, n) of predicted
    direction over next 3h (C[i+12] vs C[i])."""
    ev = [(i, b) for i, b in events if i + 12 < len(C)]
    if not ev:
        return float('nan'), 0
    hits = sum(1 for i, b in ev if (C[i + 12] < C[i]) == b)
    return hits / len(ev), len(ev)
