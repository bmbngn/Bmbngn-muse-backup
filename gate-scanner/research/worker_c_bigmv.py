"""Worker C — tests 9, 10, 11: BTC/ETH/BNB direction prediction.
Pure stdlib only. 1h Binance klines, 16 Sep 2024 - 25 Nov 2026, UTC.
Hours are UTC throughout (WIB = UTC+7 noted only for reference).

Definitions (fixed in advance):
- next-24h return (hourly) = C[t+24]/C[t]-1. Day-level target = calendar-day
  return = close(23:00 candle)/close(prev 23:00 candle)-1.
- Big move = |24h return| >= 3% (also 2% / 5% where n allows).
- A "day" = UTC calendar day. Daily OHLC resampled from 1h.
- Realised vol (24h) = mean |1h return| over trailing 24h.
- Split-sample: first 70% of observations by time = discovery, last 30% = holdout.
- n>=100 required for any claimed rate; smaller cells are "inconclusive".

Test 9: first-4h (00:00-04:00 UTC close-to-close) -> rest-of-day direction.
  first4 = C[03:00 candle]/C[prev 23:00 candle]-1 (close at 04:00 / close at 00:00)
  rest   = C[23:00 candle]/C[03:00 candle]-1
  full   = C[23:00 candle]/C[prev 23:00 candle]-1
Test 10: combo. Signals (a)-(d) as in task; (a)(b)(c) known at 00:00 UTC of day D,
  target = day D return; (d) known at 04:00, target = rest-of-day return.
  High-vol regime = trailing-24h realised vol in top quartile for that coin
  (quartile threshold from the full sample of that coin, stated as a caveat).
  (b) RSI: daily RSI(14) simple-average method copied from gate_scan.rsi().
  (c) Monthly bias: monthly candles from daily OHLC, 3-bar fractal swings
      exactly as gate_scan.monthly_levels(); a level is usable only once the
      confirming month (i+1) has fully closed, i.e. from the 1st of month i+2.
      price_ref = yesterday's daily close. Broken = any daily close since the
      level became usable crossed it (S: close < lvl; R: close > lvl);
      if several levels are broken, the most recently broken one decides.
      If none broken: nearest level within 5% of price_ref decides
      (S below price -> UP; R above price -> DOWN). Else no signal.
Test 11: hourly ML features -> next-24h return sign.
  mom24 = C[t]/C[t-24]-1; RSI(14) on 1h closes (gate_scan.rsi method, sliding
  last-14 diffs); ATR ratio = ATR(14h)/median ATR(14h) over trailing 720h;
  dist24 = (C[t]-low24)/(high24-low24), high/low over trailing 24 candles incl t.
"""
import csv, io, zipfile, glob, json, math, bisect, statistics
from datetime import datetime, timezone, timedelta
from collections import deque

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUTDIR = '/home/hatch/workspace/gate-scanner/research'
START = datetime(2024, 9, 16, tzinfo=timezone.utc)
COINS = ['BTC', 'ETH', 'BNB']


def load_1h(sym):
    rows = []
    for fn in sorted(glob.glob(f'{BASE}/{sym.lower()}_klines1h/*.zip')):
        z = zipfile.ZipFile(fn)
        name = z.namelist()[0]
        for rec in csv.reader(io.StringIO(z.read(name).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1e6 if ts >= 10**14 else ts / 1000
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            rows.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
    rows.sort()
    # dedup by timestamp, keep last
    out = []
    for r in rows:
        if out and out[-1][0] == r[0]:
            out[-1] = r
        else:
            out.append(r)
    return out


def rsi_from_diffs(diffs, period=14):
    """gate_scan.rsi(): simple avg of gains/losses over last `period` diffs."""
    if len(diffs) < period:
        return 50.0
    d = diffs[-period:]
    ag = sum(x for x in d if x > 0) / period
    al = sum(-x for x in d if x < 0) / period
    if al == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + ag / al)


def rate(flags):
    n = len(flags)
    return (sum(flags) / n, n) if n else (float('nan'), 0)


def split_rates(flags, split_idx):
    """flags aligned with time order; split_idx = first index of holdout."""
    f1 = flags[:split_idx]
    f2 = flags[split_idx:]
    return rate(f1), rate(f2)


def fmt_rate(r):
    v, n = r
    if n == 0 or v != v:
        return 'n/a (n=0)'
    return f'{v*100:.1f}% (n={n})'


def cond_table(rows, pred_key, target_up_key):
    """rows: list of dicts with boolean pred_up/pred_down and target up/down.
    Returns dict for up-signal and down-signal conditional hit rates."""
    out = {}
    for sig, want_up in (('up', True), ('down', False)):
        sel = [r for r in rows if r[pred_key] == sig]
        hits = [r[target_up_key] == want_up for r in sel]
        sp = int(len(rows) * 0.7)
        # split by time order within the selected subset is wrong; use global split:
        # recompute with time-ordered flags
        ordered = [(r['_i'] < sp, r[target_up_key] == want_up) for r in sel]
        d = [h for s, h in ordered if s]
        h = [h for s, h in ordered if not s]
        out[sig] = {'rate': rate(hits), 'disc': rate(d), 'hold': rate(h)}
    return out


def build_daily(rows):
    """rows: sorted (t,O,H,L,C) hourly. Returns list of day dicts."""
    by_day = {}
    for i, (t, o, h, l, c) in enumerate(rows):
        by_day.setdefault(t.date(), []).append((t.hour, i, o, h, l, c))
    days = []
    prev_close = None
    for d in sorted(by_day):
        hrs = by_day[d]
        if len(hrs) < 24:
            continue
        by_hour = {hh: v for hh, v in [(x[0], x) for x in hrs]}
        if not all(k in by_hour for k in (0, 3, 23)):
            continue
        i0 = by_hour[0][1]
        i3 = by_hour[3][1]
        i23 = by_hour[23][1]
        c_prev = prev_close
        close = by_hour[23][4]
        days.append({
            'date': d, 'i0': i0, 'i3': i3, 'i23': i23,
            'open': by_hour[0][2], 'high': max(x[3] for x in hrs),
            'low': min(x[4] for x in hrs), 'close': close,
            'first4': (by_hour[3][4] / c_prev - 1) if c_prev else None,
            'rest': by_hour[23][4] / by_hour[3][4] - 1,
            'dayret': (close / c_prev - 1) if c_prev else None,
            'c_prev': c_prev,
        })
        prev_close = close
    return [d for d in days if d['dayret'] is not None]


def realised_vol(rows, idx_end, n=24):
    """mean |1h return| over the n hourly returns ending at candle idx_end
    (return of candle i uses C[i]/C[i-1]-1)."""
    s = 0.0
    for i in range(idx_end - n + 1, idx_end + 1):
        s += abs(rows[i][4] / rows[i - 1][4] - 1)
    return s / n


def monthly_levels_from_daily(days):
    months = {}
    for d in days:
        key = (d['date'].year, d['date'].month)
        if key not in months:
            months[key] = {'o': d['open'], 'h': d['high'], 'l': d['low'],
                           'c': d['close'], 'date': d['date'].replace(day=1)}
        else:
            m = months[key]
            m['h'] = max(m['h'], d['high']); m['l'] = min(m['l'], d['low'])
            m['c'] = d['close']
    mlist = [months[k] for k in sorted(months)]
    levels = []  # (kind, price, usable_from_date)
    for i in range(1, len(mlist) - 1):
        # usable once month i+1 has fully closed -> 1st of month i+2
        nxt = mlist[i + 1]['date']
        y, m = nxt.year, nxt.month
        usable = datetime(y + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1,
                          tzinfo=timezone.utc).date()
        if mlist[i]['h'] > mlist[i - 1]['h'] and mlist[i]['h'] > mlist[i + 1]['h']:
            levels.append(('R', float(mlist[i]['h']), usable))
        if mlist[i]['l'] < mlist[i - 1]['l'] and mlist[i]['l'] < mlist[i + 1]['l']:
            levels.append(('S', float(mlist[i]['l']), usable))
    return levels


def monthly_signal(days, levels, di):
    """Signal for day index di (predicting day di). price_ref = close of day di-1.
    Returns +1 (UP), -1 (DOWN), or 0 (no signal)."""
    if di == 0:
        return 0
    d = days[di]['date']
    price = days[di - 1]['close']
    avail = [lv for lv in levels if lv[2] <= d]
    if not avail:
        return 0
    # broken levels: any daily close from usable date through day di-1 crossing it
    broken = []  # (first_break_date, kind, price)
    for kind, lvl, usable in avail:
        fb = None
        for j in range(di):
            if days[j]['date'] < usable:
                continue
            c = days[j]['close']
            if (kind == 'S' and c < lvl) or (kind == 'R' and c > lvl):
                fb = days[j]['date']
                break
        if fb is not None:
            broken.append((fb, kind, lvl))
    if broken:
        # most recently broken decides
        fb, kind, lvl = max(broken, key=lambda x: (x[0], -abs(x[2] / price - 1)))
        return -1 if kind == 'S' else +1
    # nearest level within 5%
    near = [(abs(lvl / price - 1), kind, lvl) for kind, lvl, _u in avail]
    dist, kind, lvl = min(near)
    if dist > 0.05:
        return 0
    if kind == 'S' and price > lvl:
        return +1
    if kind == 'R' and price < lvl:
        return -1
    return 0


def analyse_coin(sym):
    rows = load_1h(sym)
    closes = [r[4] for r in rows]
    days = build_daily(rows)
    n_days = len(days)

    # ---- realised vol per day (trailing 24h ending 00:00 and ending 04:00)
    rv00, rv04 = [], []
    for d in days:
        rv00.append(realised_vol(rows, d['i0'] - 1))
        rv04.append(realised_vol(rows, d['i3']))
    srt = sorted(rv00)
    q75_00 = srt[int(0.75 * len(srt))]
    srt4 = sorted(rv04)
    q75_04 = srt4[int(0.75 * len(srt4))]

    # ---- daily RSI(14) as of yesterday's close
    daily_closes = [d['close'] for d in days]
    diffs = [daily_closes[i] - daily_closes[i - 1] for i in range(1, len(daily_closes))]
    rsi_day = [None] * n_days
    for di in range(1, n_days):
        # diffs up to day di-1: diffs[0..di-2]
        rsi_day[di] = rsi_from_diffs(diffs[:di - 1], 14)

    levels = monthly_levels_from_daily(days)

    # ---- per-day signal records
    recs = []
    for di, d in enumerate(days):
        if di == 0:
            continue
        prior = days[di - 1]['dayret']
        sig_a = +1 if prior >= 0.03 else (-1 if prior <= -0.03 else 0)
        r = rsi_day[di]
        sig_b = +1 if (r is not None and r < 30) else (-1 if (r is not None and r > 70) else 0)
        sig_c = monthly_signal(days, levels, di)
        sig_d = +1 if d['first4'] > 0 else -1
        recs.append({
            'date': str(d['date']), 'dayret': d['dayret'], 'rest': d['rest'],
            'first4': d['first4'], 'rv00': rv00[di], 'rv04': rv04[di],
            'hv00': rv00[di] >= q75_00, 'hv04': rv04[di] >= q75_04,
            'a': sig_a, 'b': sig_b, 'c': sig_c, 'd': sig_d,
            'rsi': r,
        })
    return rows, days, recs, q75_00, q75_04


def eval_signal(recs, key, target_key, big_only, hv_key=None):
    """Hit = predicted sign == sign(target). Returns dict with overall,
    discovery (first 70% by time), holdout (last 30%), n."""
    sel = [r for r in recs if r[key] != 0]
    if big_only:
        sel = [r for r in sel if abs(r[target_key]) >= 0.03]
    if hv_key:
        sel = [r for r in sel if r[hv_key]]
    if not sel:
        return {'rate': (float('nan'), 0), 'disc': (float('nan'), 0), 'hold': (float('nan'), 0)}
    sp = int(len(recs) * 0.7)
    # split by position in full recs list (time order); map via index
    idx_of = {id(r): i for i, r in enumerate(recs)}
    hits = []
    for r in sel:
        tgt = r[target_key]
        if tgt == 0:
            continue
        hits.append((idx_of[id(r)] < sp, (r[key] > 0) == (tgt > 0)))
    d = [h for s, h in hits if s]
    h = [h for s, h in hits if not s]
    return {'rate': rate([x for _, x in hits]), 'disc': rate(d), 'hold': rate(h)}


def main():
    all_recs = {}
    test11_pool = []  # (coin, mom24, rsi, atr_ratio, dist, ret24)
    out = {'coins': {}, 'pooled': {}}

    for sym in COINS:
        rows, days, recs, q75_00, q75_04 = analyse_coin(sym)
        all_recs[sym] = recs
        n = len(recs)
        sp = int(n * 0.7)
        base_up_day = sum(1 for r in recs if r['dayret'] > 0) / n
        base_up_rest = sum(1 for r in recs if r['rest'] > 0) / n
        base_big_day = sum(1 for r in recs if abs(r['dayret']) >= 0.03) / n
        base_big_rest = sum(1 for r in recs if abs(r['rest']) >= 0.03) / n

        # ---------- TEST 9
        t9 = {}
        for label, filt in (('all', lambda r: True),
                            ('mag>=1%', lambda r: abs(r['first4']) >= 0.01)):
            for sig, want_up in (('up', True), ('down', False)):
                sel = [r for r in recs if filt(r) and ((r['first4'] > 0) == want_up)]
                for tgt, tkey in (('rest', 'rest'), ('full', 'dayret')):
                    hits = [(i < sp, (r[tkey] > 0) == want_up)
                            for i, r in enumerate(recs) if filt(r) and ((r['first4'] > 0) == want_up)]
                    d = [h for s, h in hits if s]; h = [h for s, h in hits if not s]
                    t9[f'{label}|{sig}|{tgt}'] = {
                        'rate': rate([x for _, x in hits]), 'disc': rate(d), 'hold': rate(h)}
        # ---------- TEST 10
        t10 = {}
        for sig_key, tgt_key, hv in (('a', 'dayret', 'hv00'), ('b', 'dayret', 'hv00'),
                                     ('c', 'dayret', 'hv00'), ('d', 'rest', 'hv04')):
            for big in (True, False):
                for joint in (False, True):
                    k = f'{sig_key}|big={big}|joint={joint}'
                    t10[k] = eval_signal(recs, sig_key, tgt_key, big,
                                         hv_key=hv if joint else None)
        # signal counts
        counts = {k: sum(1 for r in recs if r[k] != 0) for k in 'abcd'}
        counts_big = {}
        for k, tk in (('a', 'dayret'), ('b', 'dayret'), ('c', 'dayret'), ('d', 'rest')):
            counts_big[k] = sum(1 for r in recs
                                if r[k] != 0 and abs(r[tk]) >= 0.03)
        out['coins'][sym] = {
            'n_days': n, 'n_hours': len(rows),
            'base_up_day': base_up_day, 'base_up_rest': base_up_rest,
            'base_big_day': base_big_day, 'base_big_rest': base_big_rest,
            'q75_rv00_pct': q75_00 * 100, 'q75_rv04_pct': q75_04 * 100,
            'test9': t9, 'test10': t10, 'sig_counts': counts,
            'sig_counts_big': counts_big,
            'n_monthly_levels': len(monthly_levels_from_daily(days)),
        }
        print(f'{sym}: {len(rows)} hours, {n} days, '
              f'base up-day {base_up_day:.3f}, big-day {base_big_day:.3f}, '
              f'q75 rv00 {q75_00*100:.3f}%', flush=True)

        # ---------- TEST 11 (hourly features)
        closes = [r[4] for r in rows]
        highs = [r[2] for r in rows]
        lows = [r[3] for r in rows]
        N = len(rows)
        # TR and ATR14 sliding
        tr = [0.0] * N
        for i in range(1, N):
            tr[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]),
                        abs(lows[i] - closes[i - 1]))
        atr14 = [0.0] * N
        s = 0.0
        for i in range(N):
            s += tr[i]
            if i >= 14:
                s -= tr[i - 14]
            atr14[i] = s / min(14, i + 1) if i >= 1 else 0.0
        # median ATR over trailing 720h via sorted window
        feats = []  # (mom24, rsi, atr_ratio, dist, ret24, idx)
        win = []
        # RSI sliding: gains/losses over last 14 diffs
        gq = deque(maxlen=14); lq = deque(maxlen=14)
        gsum = lsum = 0.0
        for i in range(N):
            if i >= 1:
                d = closes[i] - closes[i - 1]
                g = max(d, 0.0); l = max(-d, 0.0)
                if len(gq) == 14:
                    gsum -= gq[0]; lsum -= lq[0]
                gq.append(g); lq.append(l); gsum += g; lsum += l
            # ATR median window: insert atr14[i], drop atr14[i-720]
            bisect.insort(win, atr14[i])
            if len(win) > 720:
                j = bisect.bisect_left(win, atr14[i - 720])
                del win[j]
            if i < 720 + 24 or i + 24 >= N:
                continue
            if len(gq) < 14:
                continue
            rsi = 100.0 if lsum == 0 else 100.0 - 100.0 / (1.0 + (gsum / 14) / (lsum / 14))
            med = win[len(win) // 2] if len(win) % 2 else 0.5 * (win[len(win)//2 - 1] + win[len(win)//2])
            atr_ratio = atr14[i] / med if med else float('nan')
            hi24 = max(highs[i - 23:i + 1]); lo24 = min(lows[i - 23:i + 1])
            dist = (closes[i] - lo24) / (hi24 - lo24) if hi24 > lo24 else 0.5
            mom24 = closes[i] / closes[i - 24] - 1
            ret24 = closes[i + 24] / closes[i] - 1
            feats.append((mom24, rsi, atr_ratio, dist, ret24, i))
            test11_pool.append((sym, mom24, rsi, atr_ratio, dist, ret24, i, N))
        out['coins'][sym]['test11'] = deciles(feats, N)
        print(f'{sym}: test11 n={len(feats)}', flush=True)
        del rows, closes, highs, lows, tr, atr14, feats

    # pooled test 10
    pooled = []
    for sym in COINS:
        pooled.extend(all_recs[sym])
    pooled.sort(key=lambda r: r['date'])
    out['pooled']['n_days'] = len(pooled)
    out['pooled']['base_up_day'] = sum(1 for r in pooled if r['dayret'] > 0) / len(pooled)
    out['pooled']['base_big_day'] = sum(1 for r in pooled if abs(r['dayret']) >= 0.03) / len(pooled)
    t9p = {}
    sp = int(len(pooled) * 0.7)
    # NOTE: pooled test 9 split is by pooled time order (coins interleaved by date);
    # per-coin splits are the primary read. Pooled rates here are simple aggregates.
    for label, filt in (('all', lambda r: True), ('mag>=1%', lambda r: abs(r['first4']) >= 0.01)):
        for sig, want_up in (('up', True), ('down', False)):
            for tgt, tkey in (('rest', 'rest'), ('full', 'dayret')):
                hits = [(i < sp, (r[tkey] > 0) == want_up)
                        for i, r in enumerate(pooled) if filt(r) and ((r['first4'] > 0) == want_up)]
                d = [h for s, h in hits if s]; h = [h for s, h in hits if not s]
                t9p[f'{label}|{sig}|{tgt}'] = {
                    'rate': rate([x for _, x in hits]), 'disc': rate(d), 'hold': rate(h)}
    out['pooled']['test9'] = t9p
    t10p = {}
    for sig_key, tgt_key, hv in (('a', 'dayret', 'hv00'), ('b', 'dayret', 'hv00'),
                                 ('c', 'dayret', 'hv00'), ('d', 'rest', 'hv04')):
        for big in (True, False):
            for joint in (False, True):
                t10p[f'{sig_key}|big={big}|joint={joint}'] = eval_signal(
                    pooled, sig_key, tgt_key, big, hv_key=hv if joint else None)
    out['pooled']['test10'] = t10p
    # pooled test 11: deciles on pooled feature values
    pool_feats = [(m, r, a, d, ret, i) for (_s, m, r, a, d, ret, i, _N) in test11_pool]
    # split-aware: use each coin's own N for split; approximate pooled split by
    # per-coin 70% cutoffs stored in the tuples
    out['pooled']['test11'] = deciles(pool_feats, None, pool=test11_pool)
    with open(f'{OUTDIR}/worker-c-results.json', 'w') as f:
        json.dump(out, f, indent=1, default=str)
    print('wrote worker-c-results.json', flush=True)


def deciles(feats, N, pool=None):
    """feats: tuples (mom24, rsi, atr_ratio, dist, ret24, idx).
    Returns per-feature list of decile dicts + top-minus-bottom %up.
    Split: discovery = idx < 0.7*N (per coin); for pooled, idx < 0.7*N_coin."""
    names = ['mom24', 'rsi', 'atr_ratio', 'dist']
    res = {}
    for fi, name in enumerate(names):
        order = sorted(range(len(feats)), key=lambda k: feats[k][fi])
        dec = []
        m = len(order)
        for d in range(10):
            grp = order[d * m // 10:(d + 1) * m // 10]
            rets = [feats[k][4] for k in grp]
            ups = [1 if x > 0 else 0 for x in rets]
            entry = {'decile': d + 1, 'n': len(grp),
                     'mean_ret24_pct': (sum(rets) / len(rets) * 100) if rets else float('nan'),
                     'pct_up': (sum(ups) / len(ups) * 100) if ups else float('nan')}
            # split-sample %up for this decile
            if pool is None:
                sp = int(0.7 * N)
                dd = [feats[k][4] > 0 for k in grp if feats[k][5] < sp]
                hh = [feats[k][4] > 0 for k in grp if feats[k][5] >= sp]
            else:
                dd, hh = [], []
                for k in grp:
                    sym, _m, _r, _a, _d, ret, i, Nc = pool[k]
                    (dd if i < int(0.7 * Nc) else hh).append(ret > 0)
            entry['pct_up_disc'] = (sum(dd) / len(dd) * 100) if dd else float('nan')
            entry['pct_up_hold'] = (sum(hh) / len(hh) * 100) if hh else float('nan')
            entry['n_disc'] = len(dd); entry['n_hold'] = len(hh)
            dec.append(entry)
        res[name] = {'deciles': dec,
                     'top_minus_bottom_pct_up': dec[9]['pct_up'] - dec[0]['pct_up'],
                     'top_minus_bottom_disc': dec[9]['pct_up_disc'] - dec[0]['pct_up_disc'],
                     'top_minus_bottom_hold': dec[9]['pct_up_hold'] - dec[0]['pct_up_hold']}
    return res


if __name__ == '__main__':
    main()
