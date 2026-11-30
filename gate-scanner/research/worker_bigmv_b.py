"""Worker B — tests 5 & 6: monthly-bias -> direction, RSI extremes -> direction.
Pure stdlib only (csv, zipfile, math, datetime). One coin at a time, sequential.
Data: ~/workspace/gate-scanner/research/data/{btc,eth,bnb}_klines1h/ (1h, UTC).
Days = UTC calendar days resampled from 1h. Signal at close of day i,
outcome = next calendar day's return close[i+1]/close[i]-1. Up = ret > 0.

Test 5 definitions (fixed in advance):
- Monthly candles from daily OHLC; 3-bar fractal EXACTLY as monthly_levels in
  gate_scan.py: month M is R if high[M] > high[M-1] and > high[M+1];
  S if low[M] < low[M-1] and < low[M+1].
- A level is usable for signal day i only if its confirming month (M+1) has
  FULLY closed before day i starts, i.e. date(i) is in month M+2 or later.
  (Conservative no-lookahead reading; costs one day vs using it at the close
  of the last day of M+1.)
- "Held" vs "broken": scan daily closes from the 1st day of month M+1 through
  day i inclusive. Broken = any daily close beyond the level (below S, above R).
  First such close = break day. (Closes inside month M cannot break it: the
  level IS that month's extreme.)
- Operative level = nearest known level to close[i] (min |level/close-1|).
  If nearest is >5% away -> class (e) no anchor, no prediction.
  Nearest S held -> (a) UP; nearest S broken -> (c) DOWN.
  Nearest R held -> (b) DOWN; nearest R broken -> (d) UP.
  Break-day subset = (c)/(d) days where the FIRST breaking close is day i itself.
- NOTE: this "nearest level" operationalisation differs slightly from the live
  scanner, which uses the nearest level TOUCHED (within 0.35%) in the last
  1000h. The class logic (S held / R broken = LONG; S broken / R held = SHORT)
  is the same bias rule.

Test 6 definitions:
- RSI(14) on daily closes, same simple-average method as rsi() in gate_scan.py:
  avg gain / avg loss over the last 14 daily changes; al==0 -> 100.
  RSI<30 -> predict UP; RSI>70 -> predict DOWN. Also <25 / >75 buckets.
- No expiry on monthly levels; only the 5% distance cutoff.

Split-sample: per coin, split_pos = int(0.7 * N_days_with_outcome); a signal day
is "first70" if its day index < split_pos. Pooled splits are the union of the
per-coin splits. n>=100 required for any claimed rate.
"""
import csv, io, zipfile, glob, math, json, sys
from datetime import datetime, timezone, timedelta, date

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUTDIR = '/home/hatch/workspace/gate-scanner/research'
START = datetime(2024, 9, 16, tzinfo=timezone.utc)


def load_1h(sym):
    rows = []
    for fn in sorted(glob.glob(f'{BASE}/{sym.lower()}_klines1h/*.zip')):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10 ** 14 else ts / 10 ** 6
            t = datetime.fromtimestamp(ts, timezone.utc)
            if t < START:
                continue
            rows.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
    rows.sort(key=lambda r: r[0])
    return rows


def to_daily(rows):
    """UTC calendar days. Returns list of dicts d(date), o,h,l,c. Drops partial days."""
    days = {}
    order = []
    for t, o, h, l, c in rows:
        d = t.date()
        if d not in days:
            days[d] = {'d': d, 'o': o, 'h': h, 'l': l, 'c': c, 'n': 1}
            order.append(d)
        else:
            m = days[d]
            m['h'] = max(m['h'], h); m['l'] = min(m['l'], l); m['c'] = c; m['n'] += 1
    out = [days[d] for d in order]
    # continuity check on hourly rows
    gaps = sum(1 for a, b in zip(rows, rows[1:])
               if (b[0] - a[0]) != timedelta(hours=1))
    partial = [x for x in out if x['n'] != 24]
    return [x for x in out if x['n'] == 24], gaps, partial


def monthly_candles(days):
    months = {}
    order = []
    for x in days:
        key = (x['d'].year, x['d'].month)
        if key not in months:
            months[key] = {'ym': key, 'o': x['o'], 'h': x['h'], 'l': x['l'],
                           'c': x['c'], 'first': x['d'], 'last': x['d']}
            order.append(key)
        else:
            m = months[key]
            m['h'] = max(m['h'], x['h']); m['l'] = min(m['l'], x['l'])
            m['c'] = x['c']; m['last'] = x['d']
    return [months[k] for k in order]


def fractal_levels(mlist):
    """Copy of monthly_levels fractal logic. Returns list of dicts:
    kind R/S, price, month index M, confirm_end (last day of month M+1)."""
    levels = []
    for i in range(1, len(mlist) - 1):
        if mlist[i]['h'] > mlist[i - 1]['h'] and mlist[i]['h'] > mlist[i + 1]['h']:
            levels.append({'kind': 'R', 'price': float(mlist[i]['h']),
                           'month': mlist[i]['ym'], 'confirm_end': mlist[i + 1]['last'],
                           'form_start': mlist[i + 1]['first']})
        if mlist[i]['l'] < mlist[i - 1]['l'] and mlist[i]['l'] < mlist[i + 1]['l']:
            levels.append({'kind': 'S', 'price': float(mlist[i]['l']),
                           'month': mlist[i]['ym'], 'confirm_end': mlist[i + 1]['last'],
                           'form_start': mlist[i + 1]['first']})
    return levels


def rsi_daily(closes, i, period=14):
    """rsi() from gate_scan.py applied to closes[:i+1]: simple avg of last
    `period` gains/losses. Needs i >= period."""
    if i < period:
        return None
    gains = 0.0; losses = 0.0
    for j in range(i - period + 1, i + 1):
        d = closes[j] - closes[j - 1]
        gains += max(d, 0.0); losses += max(-d, 0.0)
    ag = gains / period; al = losses / period
    if al == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + ag / al)


def agg(records):
    """records: list of (hit_bool, first70_bool, big_hit_bool, big_bool).
    Returns dict with n, hit, base handled by caller; here hit rate + splits."""
    n = len(records)
    if n == 0:
        return {'n': 0, 'hit': None, 'hit1': None, 'n1': 0, 'hit2': None, 'n2': 0,
                'big_rate': None, 'big_hit_rate': None}
    hits = sum(1 for r in records if r[0])
    f = [r for r in records if r[1]]; s = [r for r in records if not r[1]]
    big = sum(1 for r in records if r[3])
    bighit = sum(1 for r in records if r[2])
    return {'n': n, 'hit': hits / n,
            'hit1': (sum(1 for r in f if r[0]) / len(f)) if f else None, 'n1': len(f),
            'hit2': (sum(1 for r in s if r[0]) / len(s)) if s else None, 'n2': len(s),
            'big_rate': big / n,
            'big_hit_rate': (bighit / big) if big else None, 'n_big': big}


def run(sym):
    rows = load_1h(sym)
    days, gaps, partial = to_daily(rows)
    n_days = len(days)
    closes = [d['c'] for d in days]
    # next-day outcomes: day i -> return of day i+1
    rets = [closes[i + 1] / closes[i] - 1 for i in range(n_days - 1)]
    ups = [r > 0 for r in rets]
    base_up = sum(ups) / len(ups)
    base_big = sum(1 for r in rets if abs(r) >= 0.03) / len(rets)
    base_big_up = (sum(1 for r in rets if abs(r) >= 0.03 and r > 0) /
                   max(1, sum(1 for r in rets if abs(r) >= 0.03)))
    split_pos = int(0.7 * (n_days - 1))  # day-index split on outcome days

    # ---- Test 5
    mlist = monthly_candles(days)
    levels = fractal_levels(mlist)
    # day index lookup by date for form_start
    date_to_idx = {d['d']: i for i, d in enumerate(days)}
    classes = {k: [] for k in ('a', 'b', 'c', 'd', 'e')}
    e_no_level = 0; e_far = 0
    break_days = []  # (hit, first70, big_hit, big) for fresh-break days only
    level_stats = {'n_levels': len(levels),
                   'n_R': sum(1 for l in levels if l['kind'] == 'R'),
                   'n_S': sum(1 for l in levels if l['kind'] == 'S')}
    for i in range(n_days - 1):
        d = days[i]['d']
        price = closes[i]
        # usable levels: confirming month fully closed before day i
        usable = [l for l in levels if l['confirm_end'] < d]
        if not usable:
            e_no_level += 1
            classes['e'].append((False, i < split_pos, False, False))
            continue
        # nearest level
        lv = min(usable, key=lambda l: abs(l['price'] / price - 1))
        dist = abs(lv['price'] / price - 1)
        if dist > 0.05:
            e_far += 1
            classes['e'].append((False, i < split_pos, False, False))
            continue
        # held/broken: scan daily closes from form_start (1st day of M+1) .. day i
        start_idx = date_to_idx[lv['form_start']]
        first_break = None
        for j in range(start_idx, i + 1):
            if lv['kind'] == 'S' and closes[j] < lv['price']:
                first_break = j; break
            if lv['kind'] == 'R' and closes[j] > lv['price']:
                first_break = j; break
        broken = first_break is not None
        up = ups[i]; ret = rets[i]
        big = abs(ret) >= 0.03
        f70 = i < split_pos
        if lv['kind'] == 'S':
            if broken:
                cls, pred_up = 'c', False
            else:
                cls, pred_up = 'a', True
        else:
            if broken:
                cls, pred_up = 'd', True
            else:
                cls, pred_up = 'b', False
        hit = (up == pred_up)
        classes[cls].append((hit, f70, hit and big, big))
        if broken and first_break == i:
            break_days.append((hit, f70, hit and big, big))

    t5 = {}
    for k in ('a', 'b', 'c', 'd', 'e'):
        recs = classes[k]
        a = agg(recs)
        # for class e there is no prediction: hit meaningless; report n only
        t5[k] = a
    t5['break_day'] = agg(break_days)
    # predicted-direction pooled (a+b+c+d)
    pred_recs = classes['a'] + classes['b'] + classes['c'] + classes['d']
    t5['all_pred'] = agg(pred_recs)

    # ---- Test 6
    rsi_buckets = {'lt25': [], 'lt30': [], 'gt70': [], 'gt75': [],
                   'mid': [], 'lt30_all': [], 'gt70_all': []}
    for i in range(n_days - 1):
        r = rsi_daily(closes, i)
        if r is None:
            continue
        up = ups[i]; ret = rets[i]; big = abs(ret) >= 0.03; f70 = i < split_pos
        if r < 25:
            rsi_buckets['lt25'].append((up, f70, up and big, big))
        if r < 30:
            rsi_buckets['lt30'].append((up, f70, up and big, big))
        if r > 70:
            rsi_buckets['gt70'].append((not up, f70, (not up) and big, big))
        if r > 75:
            rsi_buckets['gt75'].append((not up, f70, (not up) and big, big))
        if 30 <= r <= 70:
            rsi_buckets['mid'].append((up, f70, up and big, big))
    t6 = {k: agg(v) for k, v in rsi_buckets.items()}

    res = {'sym': sym, 'n_1h': len(rows), 'n_days': n_days, 'gaps_1h': gaps,
           'partial_days_dropped': len(partial),
           'first_day': str(days[0]['d']), 'last_day': str(days[-1]['d']),
           'base_up': base_up, 'base_big': base_big, 'base_big_up': base_big_up,
           'n_outcomes': len(rets), 'split_pos': split_pos,
           'level_stats': level_stats, 'e_no_level': e_no_level, 'e_far': e_far,
           'test5': t5, 'test6': t6}
    with open(f'{OUTDIR}/worker_bigmv_b_{sym.lower()}.json', 'w') as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == '__main__':
    syms = sys.argv[1:] or ['BTC', 'ETH', 'BNB']
    for s in syms:
        r = run(s)
        print(f"{s}: days={r['n_days']} outcomes={r['n_outcomes']} "
              f"base_up={r['base_up']:.3f} base_big={r['base_big']:.3f} "
              f"levels={r['level_stats']} gaps={r['gaps_1h']} "
              f"partial_dropped={r['partial_days_dropped']}")
