"""Worker A: BTC/ETH/BNB magnitude + direction tests 1,2,3,4,7,8.
PURE PYTHON STDLIB ONLY (csv, zipfile, statistics, math, json).
Data: ~/workspace/gate-scanner/research/data/{btc,eth,bnb}_klines1h/ (51 zips each,
19,224 hourly candles, 16 Sep 2024 - 25 Nov 2026, hours UTC).
Definitions (fixed in advance):
- Next-24h return (rolling) = C[t+24]/C[t]-1 on 1h series.
- Big move = |24h return| >= 3% (also >=2%, >=5%, >= 2x coin median |24h move|).
- Realised vol (24h) = mean |1h return| over trailing 24h (24 hourly returns ending at t).
- Day = UTC calendar day (00:00-23:00 UTC), OHLC resampled from 1h.
- Split-sample: first 70% / last 30% chronologically for every claimed rate.
- n>=100 required for a claimed rate; smaller cells are "inconclusive".
"""
import csv, io, zipfile, glob, json, math, statistics
from datetime import datetime, timezone, timedelta

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/worker-bigmv-a-results.json'
START = datetime(2024, 9, 16, tzinfo=timezone.utc)
COINS = ['BTC', 'ETH', 'BNB']


def load(sym):
    """Returns lists T (epoch s, UTC), O, H, L, C, V sorted by time, deduped."""
    rows = {}
    for fn in sorted(glob.glob(f'{BASE}/{sym.lower()}_klines1h/*.zip')):
        z = zipfile.ZipFile(fn)
        name = z.namelist()[0]
        for rec in csv.reader(io.StringIO(z.read(name).decode())):
            if len(rec) < 6 or not rec[0].lstrip('-').isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10**14 else ts / 10**6
            t = int(ts)
            if datetime.fromtimestamp(t, timezone.utc) < START:
                continue
            rows[t] = (float(rec[1]), float(rec[2]), float(rec[3]),
                       float(rec[4]), float(rec[5]))
    ts = sorted(rows)
    T = ts
    O = [rows[t][0] for t in ts]; H = [rows[t][1] for t in ts]
    L = [rows[t][2] for t in ts]; C = [rows[t][3] for t in ts]
    V = [rows[t][4] for t in ts]
    return T, O, H, L, C, V


def pctile(sorted_vals, q):
    n = len(sorted_vals)
    if n == 0:
        return float('nan')
    i = min(n - 1, max(0, int(q * n)))
    return sorted_vals[i]


def rate(flags):
    n = len(flags)
    return (sum(flags) / n if n else float('nan'), n)


def split(flags, times):
    """Chronological first-70% / last-30% split. flags, times aligned lists."""
    pairs = sorted(zip(times, flags))
    n = len(pairs)
    k = int(0.7 * n)
    f1 = [f for _, f in pairs[:k]]; f2 = [f for _, f in pairs[k:]]
    return (rate(f1), rate(f2))


def fmt_rate(r):
    p, n = r
    if n == 0 or p != p:
        return 'n/a (n=0)'
    return f'{p*100:.1f}% (n={n})'


def cell(flags, times, base_flags=None):
    """Return dict with rate, n, split rates."""
    r, n = rate(flags)
    s1, s2 = split(flags, times)
    d = {'rate': r, 'n': n, 'first70': s1, 'last30': s2}
    return d


def build_days(T, C, O, H, L, V):
    """UTC calendar days. Returns list of dicts with date, O,H,L,C,V,ret (vs prev day close)."""
    days = {}
    for t, o, h, l, c, v in zip(T, O, H, L, C, V):
        d = datetime.fromtimestamp(t, timezone.utc).date()
        if d not in days:
            days[d] = {'date': d, 'O': o, 'H': h, 'L': l, 'C': c, 'V': v}
        else:
            dd = days[d]
            dd['H'] = max(dd['H'], h); dd['L'] = min(dd['L'], l)
            dd['C'] = c; dd['V'] += v
    out = [days[d] for d in sorted(days)]
    for i, dd in enumerate(out):
        dd['ret'] = (dd['C'] / out[i-1]['C'] - 1) if i > 0 else None
        dd['range'] = (dd['H'] - dd['L']) / dd['C'] if dd['C'] else float('nan')
    return out


def analyse(sym):
    T, O, H, L, C, V = load(sym)
    N = len(C)
    print(f'{sym}: {N} hourly candles, '
          f'{datetime.fromtimestamp(T[0], timezone.utc).date()} to '
          f'{datetime.fromtimestamp(T[-1], timezone.utc).date()}', flush=True)
    # hourly returns
    r1 = [None] * N
    for i in range(1, N):
        r1[i] = C[i] / C[i-1] - 1
    # trailing 24h realised vol = mean |1h ret| over last 24 returns (i-23..i)
    vol = [None] * N
    run = 0.0
    for i in range(1, N):
        run += abs(r1[i])
        if i - 24 >= 1:
            run -= abs(r1[i-24])
        if i >= 24:
            vol[i] = run / 24.0
    # next-24h return
    nxt = [None] * N
    for i in range(N - 24):
        nxt[i] = C[i+24] / C[i] - 1
    # samples where vol and nxt both defined
    idx = [i for i in range(N) if vol[i] is not None and nxt[i] is not None]
    vols = sorted(vol[i] for i in idx)
    q75 = pctile(vols, 0.75)
    med_abs24 = statistics.median(abs(nxt[i]) for i in idx)
    print(f'{sym}: q75 vol={q75*100:.3f}%/h mean|1h|, median |24h move|={med_abs24*100:.2f}%', flush=True)

    res = {'coin': sym, 'n_hours': N, 'q75_vol_pct': q75*100,
           'median_abs24_pct': med_abs24*100}
    # ---- Test 1 & 2: rolling ----
    all_big3 = [abs(nxt[i]) >= 0.03 for i in idx]
    all_big2 = [abs(nxt[i]) >= 0.02 for i in idx]
    all_big5 = [abs(nxt[i]) >= 0.05 for i in idx]
    all_big2x = [abs(nxt[i]) >= 2*med_abs24 for i in idx]
    all_up = [nxt[i] > 0 for i in idx]
    t_all = [T[i] for i in idx]
    hi = [i for i in idx if vol[i] >= q75]
    t_hi = [T[i] for i in hi]
    res['t1_t2_rolling'] = {
        'base': {'big3': cell(all_big3, t_all), 'big2': cell(all_big2, t_all),
                 'big5': cell(all_big5, t_all), 'big2xmed': cell(all_big2x, t_all),
                 'up': cell(all_up, t_all)},
        'topq_vol': {'big3': cell([abs(nxt[i]) >= 0.03 for i in hi], t_hi),
                     'big2': cell([abs(nxt[i]) >= 0.02 for i in hi], t_hi),
                     'big5': cell([abs(nxt[i]) >= 0.05 for i in hi], t_hi),
                     'big2xmed': cell([abs(nxt[i]) >= 2*med_abs24 for i in hi], t_hi),
                     'up': cell([nxt[i] > 0 for i in hi], t_hi)},
    }
    # ---- Tests 1 & 2: non-overlapping (every 24th hour) ----
    idx_no = [i for i in idx if i % 24 == 0]
    hi_no = [i for i in idx_no if vol[i] >= q75]
    res['t1_t2_nonoverlap'] = {
        'base': {'big3': cell([abs(nxt[i]) >= 0.03 for i in idx_no], [T[i] for i in idx_no]),
                 'up': cell([nxt[i] > 0 for i in idx_no], [T[i] for i in idx_no])},
        'topq_vol': {'big3': cell([abs(nxt[i]) >= 0.03 for i in hi_no], [T[i] for i in hi_no]),
                     'up': cell([nxt[i] > 0 for i in hi_no], [T[i] for i in hi_no])},
    }
    # ---- Day-level ----
    days = build_days(T, C, O, H, L, V)
    res['n_days'] = len(days)
    print(f'{sym}: {len(days)} UTC days', flush=True)
    # daily base rates (next-day return defined)
    dret = [d['ret'] for d in days]  # ret of day d vs prev close
    # next-day return for day d = days[d+1]['ret']
    # Test 3: prior-day return thresholds
    t3 = {}
    for label, cond in [('+3%', lambda x: x >= 0.03), ('-3%', lambda x: x <= -0.03),
                        ('+5%', lambda x: x >= 0.05), ('-5%', lambda x: x <= -0.05)]:
        sel = [i for i in range(len(days)-1)
               if days[i]['ret'] is not None and cond(days[i]['ret'])]
        flags = [days[i+1]['ret'] > 0 for i in sel]
        t3[label] = cell(flags, [days[i]['date'].toordinal() for i in sel])
        # also magnitude of next day
        t3[label + '_big3'] = cell([abs(days[i+1]['ret']) >= 0.03 for i in sel],
                                   [days[i]['date'].toordinal() for i in sel])
    res['t3'] = t3
    # base next-day up / big over all days with a next day
    all_d = [i for i in range(len(days)-1) if days[i+1]['ret'] is not None]
    res['day_base'] = {
        'up': cell([days[i+1]['ret'] > 0 for i in all_d],
                   [days[i]['date'].toordinal() for i in all_d]),
        'big3': cell([abs(days[i+1]['ret']) >= 0.03 for i in all_d],
                     [days[i]['date'].toordinal() for i in all_d]),
    }
    # Test 4: run length 2 / 3 consecutive same-direction days
    t4 = {}
    for Lrun in (2, 3):
        for direction in ('up', 'down'):
            sel = []
            for i in range(len(days)-1):
                if i - Lrun + 1 < 0:
                    continue
                window = [days[j]['ret'] for j in range(i-Lrun+1, i+1)]
                if any(x is None for x in window):
                    continue
                if direction == 'up' and all(x > 0 for x in window):
                    sel.append(i)
                if direction == 'down' and all(x < 0 for x in window):
                    sel.append(i)
            flags = [days[i+1]['ret'] > 0 for i in sel]
            t4[f'{direction}{Lrun}'] = cell(flags, [days[i]['date'].toordinal() for i in sel])
    res['t4'] = t4
    # Test 7: volume spike — daily vol vs trailing 30-day median (prior 30 days, excl today)
    ratios = [None]*len(days)
    for i in range(len(days)):
        if i >= 30:
            med = statistics.median(days[j]['V'] for j in range(i-30, i))
            ratios[i] = days[i]['V']/med if med else None
    vals = sorted(r for r in ratios if r is not None)
    q90 = pctile(vals, 0.90)
    res['t7_q90_ratio'] = q90
    sel = [i for i in range(len(days)-1) if ratios[i] is not None and ratios[i] >= q90]
    res['t7'] = {
        'big3': cell([abs(days[i+1]['ret']) >= 0.03 for i in sel],
                     [days[i]['date'].toordinal() for i in sel]),
        'up': cell([days[i+1]['ret'] > 0 for i in sel],
                   [days[i]['date'].toordinal() for i in sel]),
    }
    # Test 8: NR7 — narrowest daily range in trailing 7 days incl today
    sel8 = []
    for i in range(len(days)-1):
        if i >= 6:
            window = [days[j]['range'] for j in range(i-6, i+1)]
            if days[i]['range'] == min(window):
                sel8.append(i)
    res['t8'] = {
        'big3': cell([abs(days[i+1]['ret']) >= 0.03 for i in sel8],
                     [days[i]['date'].toordinal() for i in sel8]),
        'up': cell([days[i+1]['ret'] > 0 for i in sel8],
                   [days[i]['date'].toordinal() for i in sel8]),
    }
    return res


def pooled_cell(samples):
    """samples: list of (time_ordinal, flag). Returns cell dict."""
    flags = [f for _, f in samples]
    times = [t for t, _ in samples]
    return cell(flags, times)


def main():
    all_res = {}
    # store raw per-coin day/rolling samples for pooling of day tests
    pool = {'t3': {}, 't4': {}, 't7': {'big3': [], 'up': []},
            't8': {'big3': [], 'up': []}, 'day_base': {'up': [], 'big3': []}}
    for sym in COINS:
        r = analyse(sym)
        all_res[sym] = r
    # Pooled day-level: recompute by re-loading days (cheap, pure python)
    # We stored per-coin cells already; for pooling we need raw flags.
    # Re-derive from stored cells is impossible, so recompute quickly:
    for sym in COINS:
        T, O, H, L, C, V = load(sym)
        days = build_days(T, C, O, H, L, C and V) if False else build_days(T, C, O, H, L, V)
        all_d = [i for i in range(len(days)-1)]
        for k, f in (('up', lambda i: days[i+1]['ret'] > 0),
                     ('big3', lambda i: abs(days[i+1]['ret']) >= 0.03)):
            pool['day_base'][k] += [(days[i]['date'].toordinal(), f(i)) for i in all_d]
        for label, cond in [('+3%', lambda x: x >= 0.03), ('-3%', lambda x: x <= -0.03),
                            ('+5%', lambda x: x >= 0.05), ('-5%', lambda x: x <= -0.05)]:
            sel = [i for i in range(len(days)-1)
                   if days[i]['ret'] is not None and cond(days[i]['ret'])]
            pool['t3'].setdefault(label, []).extend(
                [(days[i]['date'].toordinal(), days[i+1]['ret'] > 0) for i in sel])
            pool['t3'].setdefault(label + '_big3', []).extend(
                [(days[i]['date'].toordinal(), abs(days[i+1]['ret']) >= 0.03) for i in sel])
        for Lrun in (2, 3):
            for direction in ('up', 'down'):
                sel = []
                for i in range(len(days)-1):
                    if i - Lrun + 1 < 0:
                        continue
                    window = [days[j]['ret'] for j in range(i-Lrun+1, i+1)]
                    if any(x is None for x in window):
                        continue
                    if direction == 'up' and all(x > 0 for x in window):
                        sel.append(i)
                    if direction == 'down' and all(x < 0 for x in window):
                        sel.append(i)
                pool['t4'].setdefault(f'{direction}{Lrun}', []).extend(
                    [(days[i]['date'].toordinal(), days[i+1]['ret'] > 0) for i in sel])
        ratios = [None]*len(days)
        for i in range(len(days)):
            if i >= 30:
                med = statistics.median(days[j]['V'] for j in range(i-30, i))
                ratios[i] = days[i]['V']/med if med else None
        vals = sorted(r for r in ratios if r is not None)
        q90 = pctile(vals, 0.90)
        sel = [i for i in range(len(days)-1) if ratios[i] is not None and ratios[i] >= q90]
        pool['t7']['big3'] += [(days[i]['date'].toordinal(), abs(days[i+1]['ret']) >= 0.03) for i in sel]
        pool['t7']['up'] += [(days[i]['date'].toordinal(), days[i+1]['ret'] > 0) for i in sel]
        sel8 = []
        for i in range(len(days)-1):
            if i >= 6:
                window = [days[j]['range'] for j in range(i-6, i+1)]
                if days[i]['range'] == min(window):
                    sel8.append(i)
        pool['t8']['big3'] += [(days[i]['date'].toordinal(), abs(days[i+1]['ret']) >= 0.03) for i in sel8]
        pool['t8']['up'] += [(days[i]['date'].toordinal(), days[i+1]['ret'] > 0) for i in sel8]
    pooled = {
        'day_base': {k: pooled_cell(v) for k, v in pool['day_base'].items()},
        't3': {k: pooled_cell(v) for k, v in pool['t3'].items()},
        't4': {k: pooled_cell(v) for k, v in pool['t4'].items()},
        't7': {k: pooled_cell(v) for k, v in pool['t7'].items()},
        't8': {k: pooled_cell(v) for k, v in pool['t8'].items()},
    }
    all_res['POOLED_day'] = pooled
    # Pooled rolling (tests 1-2): recompute pooled from per-coin? Need raw flags;
    # recompute cheaply per coin and pool.
    pool_r = {'base_big3': [], 'base_up': [], 'hi_big3': [], 'hi_big2': [],
              'hi_big5': [], 'hi_big2x': [], 'hi_up': [],
              'base_big2': [], 'base_big5': [], 'base_big2x': []}
    pool_no = {'base_big3': [], 'base_up': [], 'hi_big3': [], 'hi_up': []}
    for sym in COINS:
        T, O, H, L, C, V = load(sym)
        N = len(C)
        r1 = [None]*N
        for i in range(1, N):
            r1[i] = C[i]/C[i-1]-1
        vol = [None]*N; run = 0.0
        for i in range(1, N):
            run += abs(r1[i])
            if i-24 >= 1:
                run -= abs(r1[i-24])
            if i >= 24:
                vol[i] = run/24.0
        nxt = [None]*N
        for i in range(N-24):
            nxt[i] = C[i+24]/C[i]-1
        idx = [i for i in range(N) if vol[i] is not None and nxt[i] is not None]
        vols = sorted(vol[i] for i in idx)
        q75 = pctile(vols, 0.75)
        med_abs24 = statistics.median(abs(nxt[i]) for i in idx)
        for i in idx:
            t = T[i]
            pool_r['base_big3'].append((t, abs(nxt[i]) >= 0.03))
            pool_r['base_big2'].append((t, abs(nxt[i]) >= 0.02))
            pool_r['base_big5'].append((t, abs(nxt[i]) >= 0.05))
            pool_r['base_big2x'].append((t, abs(nxt[i]) >= 2*med_abs24))
            pool_r['base_up'].append((t, nxt[i] > 0))
            if vol[i] >= q75:
                pool_r['hi_big3'].append((t, abs(nxt[i]) >= 0.03))
                pool_r['hi_big2'].append((t, abs(nxt[i]) >= 0.02))
                pool_r['hi_big5'].append((t, abs(nxt[i]) >= 0.05))
                pool_r['hi_big2x'].append((t, abs(nxt[i]) >= 2*med_abs24))
                pool_r['hi_up'].append((t, nxt[i] > 0))
        idx_no = [i for i in idx if i % 24 == 0]
        for i in idx_no:
            t = T[i]
            pool_no['base_big3'].append((t, abs(nxt[i]) >= 0.03))
            pool_no['base_up'].append((t, nxt[i] > 0))
            if vol[i] >= q75:
                pool_no['hi_big3'].append((t, abs(nxt[i]) >= 0.03))
                pool_no['hi_up'].append((t, nxt[i] > 0))
    all_res['POOLED_rolling'] = {
        'base': {k: pooled_cell(v) for k, v in
                 [('big3', pool_r['base_big3']), ('big2', pool_r['base_big2']),
                  ('big5', pool_r['base_big5']), ('big2xmed', pool_r['base_big2x']),
                  ('up', pool_r['base_up'])]},
        'topq_vol': {k: pooled_cell(v) for k, v in
                     [('big3', pool_r['hi_big3']), ('big2', pool_r['hi_big2']),
                      ('big5', pool_r['hi_big5']), ('big2xmed', pool_r['hi_big2x']),
                      ('up', pool_r['hi_up'])]},
        'nonoverlap_base': {k: pooled_cell(v) for k, v in
                            [('big3', pool_no['base_big3']), ('up', pool_no['base_up'])]},
        'nonoverlap_topq': {k: pooled_cell(v) for k, v in
                            [('big3', pool_no['hi_big3']), ('up', pool_no['hi_up'])]},
    }
    with open(OUT, 'w') as f:
        json.dump(all_res, f, indent=1, default=str)
    print('WROTE', OUT)


if __name__ == '__main__':
    main()
