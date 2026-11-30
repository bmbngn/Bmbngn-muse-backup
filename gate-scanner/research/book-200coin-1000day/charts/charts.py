#!/usr/bin/env python3
"""Generate REAL candlestick chart PNGs for the big-book expansion (section b + d).

Every occurrence is found by running the SAME detection code that produced
research/book-200coin-1000day/patterns/results_*.json:
  - 15m : worker_pt1 (W15.detect for the 60 + detect40 for C01-C40)
  - 4h/12h: worker_4h_12h.patterns60/patterns40 on Ctx
  - 1d/3d : worker_1d_3d.patterns60/patterns40 on Ctx over resampled 1h
Data is re-read from ~/workspace/gate-scanner/research/data/ zips
(timestamps ms Sep-Dec 2024 then us from Jan 2025, normalised /1000 when
>=1e14; duplicate open_time rows deduped) via phase7/common.load_klines.
Verification: each chosen occurrence is re-checked by reloading the coin
series a second time from the zips and re-running the detector at that
index; returns are recomputed from closes. Unverified charts are dropped,
never shipped.

Charts: ~30 bars (25 before + completion + 4 outcome bars), pattern bars
highlighted, entry = completion-bar close, next-4-bar outcome marked.
Phone-readable: 1800x1125 px, large fonts, high contrast.
"""
import sys, os, json
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase9')
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/book-200coin-1000day/patterns')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from datetime import datetime, timezone

import worker_pt1 as PT1
import worker_15m as W15
import worker_4h_12h as W412
import worker_1d_3d as W13

BASE = '/home/hatch/workspace/gate-scanner/research/book-200coin-1000day'
PAT = os.path.join(BASE, 'patterns')
OUT = os.path.join(BASE, 'charts')
os.makedirs(OUT, exist_ok=True)

STEP = {'15m': 900_000, '1h': 3_600_000, '4h': 4*3_600_000,
        '12h': 12*3_600_000, '1d': 24*3_600_000, '3d': 72*3_600_000}
# direction: +1 means the pattern's "positive" outcome is price UP over next 4 bars
DIR = {}
for _tf in ['15m','1h','4h','12h','1d','3d']:
    _d = json.load(open(os.path.join(PAT, f'results_{_tf}.json')))
    for _pid, _p in _d['patterns'].items():
        DIR[(_tf, _pid)] = 1 if _p['class'] in ('BULL', 'CONT-BULL') else -1

def cell_stats(tf, pid):
    d = json.load(open(os.path.join(PAT, f'results_{tf}.json')))
    p = d['patterns'][pid]
    g = p['global']
    base_up = d['base_rates']['global']['up_4bar']
    base = base_up if p['class'] in ('BULL', 'CONT-BULL') else 1 - base_up
    return {'name': p['name'], 'class': p['class'], 'n': g.get('n_4bar', g['n']),
            'pos_4bar': g['pos_4bar'], 'pos_1bar': g.get('pos_1bar'),
            'base_4bar': base, 'split_4bar': g.get('split_4bar')}

def load_series(coin, tf):
    """Return (t, o, h, l, c) exactly as the results workers built them."""
    if tf == '15m':
        return PT1.load_coin(coin, '15', STEP['15m'])
    if tf == '4h':
        return W412.load_4h(coin)
    if tf == '12h':
        return W412.load_12h(coin)
    if tf in ('1d', '3d'):
        import common as C
        t1, o1, h1, l1, c1, v1 = C.load_klines(coin, '1h')
        bt, bo, bh, bl, bc, bv, cnt = W13.resample(t1, o1, h1, l1, c1, v1, STEP[tf])
        return bt, bo, bh, bl, bc
    raise ValueError(tf)

def detect_mask(coin, tf, t, o, h, l, c):
    """Boolean mask over the full series (same detector as the results)."""
    step = STEP[tf]
    if tf == '15m':
        idx = np.arange(24, len(c))
        valid = (t[idx] - t[idx - 20] == 20 * step)
        idxv = idx[valid]
        det = {**W15.detect(o, h, l, c, idxv), **PT1.detect40(o, h, l, c, idxv)}
        out = {}
        for pid, m in det.items():
            if pid.startswith('__'):
                continue
            mm = np.zeros(len(c), dtype=bool)
            mm[idxv[np.asarray(m, dtype=bool)]] = True
            out[pid] = mm
        return out
    x = W412.Ctx(o, h, l, c) if tf in ('4h', '12h') else W13.Ctx(o, h, l, c)
    fn60, fn40 = (W412.patterns60, W412.patterns40) if tf in ('4h', '12h') \
        else (W13.patterns60, W13.patterns40)
    return {**fn60(x), **fn40(x)}

def find_occurrence(pid, tf, coins, want_win, min_abs_ret=0.01):
    """Scan coins in order; return dict for one verified occurrence.
    want_win=True: outcome matches pattern direction; False: opposite.
    Picks, per coin, the occurrence whose |4-bar return| is closest to 3%
    (readable move, not a freak spike); takes the first coin that yields one.
    """
    step = STEP[tf]
    direction = DIR[(tf, pid)]
    for coin in coins:
        try:
            t, o, h, l, c = load_series(coin, tf)
        except Exception as e:
            print(f'  {tf} {coin}: load failed {e}', flush=True)
            continue
        if len(c) < 40:
            continue
        masks = detect_mask(coin, tf, t, o, h, l, c)
        m = masks.get(pid)
        if m is None or not m.any():
            continue
        occ = np.where(m)[0]
        # validity: 20-bar contiguous lookback + contiguous 4-bar outcome
        occ = [i for i in occ if i >= 24 and i + 4 < len(c)
               and t[i] - t[i - 20] == 20 * step
               and t[i + 4] - t[i] == 4 * step
               and t[i + 1] - t[i] == step]
        cands = []
        for i in occ:
            r4 = (c[i + 4] - c[i]) / c[i]
            r1 = (c[i + 1] - c[i]) / c[i]
            win = (r4 * direction) > 0
            if win != want_win:
                continue
            if abs(r4) < min_abs_ret or abs(r4) > 0.35:
                continue
            cands.append((abs(abs(r4) - 0.03), i, r4, r1))
        if not cands:
            continue
        cands.sort()
        _, i, r4, r1 = cands[0]
        print(f'  FOUND {pid} {tf} {coin} idx={i} '
              f'{datetime.fromtimestamp(t[i]/1000, timezone.utc):%Y-%m-%d %H:%M}UTC '
              f'ret4={r4*100:+.2f}% ret1={r1*100:+.2f}%', flush=True)
        return {'coin': coin, 'idx': int(i), 't': t, 'o': o, 'h': h, 'l': l, 'c': c,
                'ret4': float(r4), 'ret1': float(r1)}
    return None

def verify_occurrence(pid, tf, coin, idx):
    """Independent re-check: reload series from zips, re-run detector at idx,
    recompute returns from closes. Returns (ok, detail dict)."""
    t, o, h, l, c = load_series(coin, tf)
    masks = detect_mask(coin, tf, t, o, h, l, c)
    fired = bool(masks[pid][idx])
    step = STEP[tf]
    contig = (t[idx] - t[idx - 20] == 20 * step) and (t[idx + 4] - t[idx] == 4 * step)
    r4 = (c[idx + 4] - c[idx]) / c[idx]
    r1 = (c[idx + 1] - c[idx]) / c[idx]
    ok = fired and contig and idx + 4 < len(c)
    return ok, {'fired_at_index': fired, 'contiguous_lookback_and_outcome': bool(contig),
                'ret4_recomputed': float(r4), 'ret1_recomputed': float(r1),
                'completion_ts_ms': int(t[idx]), 'entry_close': float(c[idx])}

def fmt_price(p):
    if p >= 1000: return f'${p:,.2f}'
    if p >= 10: return f'${p:,.3f}'
    if p >= 0.1: return f'${p:.4f}'
    return f'${p:.6f}'

def draw_chart(occ, pid, tf, span, fname, title, caption):
    t, o, h, l, c = occ['t'], occ['o'], occ['h'], occ['l'], occ['c']
    i = occ['idx']
    lo, hi = i - 25, i + 4
    xs = np.arange(lo, hi + 1)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    # pattern band
    ax.axvspan(i - span + 1 - 0.5, i + 0.5, color='#FFF3B0', alpha=0.85, zorder=0)
    # outcome band
    ax.axvspan(i + 0.5, i + 4.5, color='#DCEEFF', alpha=0.55, zorder=0)
    up_c, dn_c = '#0E7A3E', '#C81E1E'
    for k in xs:
        col = up_c if c[k] >= o[k] else dn_c
        lw = 2.6 if (i - span + 1 <= k <= i) else 1.6
        ax.plot([k, k], [l[k], h[k]], color=col, linewidth=lw, solid_capstyle='round')
        body_lo, body_hi = min(o[k], c[k]), max(o[k], c[k])
        bhgt = max(body_hi - body_lo, (h[k] - l[k]) * 0.02)
        edge = '#B8860B' if (i - span + 1 <= k <= i) else col
        ax.add_patch(Rectangle((k - 0.32, body_lo), 0.64, bhgt,
                               facecolor=col, edgecolor=edge,
                               linewidth=2.2 if (i - span + 1 <= k <= i) else 0.8))
    entry = c[i]
    ax.axhline(entry, color='#1F4E79', linestyle='--', linewidth=2)
    ax.text(lo + 0.3, entry, f'  ENTRY (close) {fmt_price(entry)}',
            color='#1F4E79', fontsize=15, fontweight='bold',
            va='bottom' if entry < np.median(c[lo:hi+1]) else 'top')
    # pattern label
    ax.annotate('PATTERN', xy=(i - span + 1, h[i - span + 1:i + 1].max()),
                xytext=(i - span + 1, h[lo:hi+1].max() * 1.0),
                fontsize=15, fontweight='bold', color='#7A5A00', ha='center')
    direction = DIR[(tf, pid)]
    win = (occ['ret4'] * direction) > 0
    outcome = ('WIN  ▲ up' if (win and direction > 0) else
               'WIN  ▼ down' if win else
               'LOSS ▼ down' if direction > 0 else 'LOSS ▲ up')
    ax.text(0.98, 0.02,
            f"Next 4 bars: {occ['ret4']*100:+.2f}%  ({outcome})   |   Next 1 bar: {occ['ret1']*100:+.2f}%",
            transform=ax.transAxes, ha='right', va='bottom', fontsize=16,
            fontweight='bold',
            color='#0E7A3E' if win else '#C81E1E',
            bbox=dict(boxstyle='round,pad=0.45', facecolor='white',
                      edgecolor='#0E7A3E' if win else '#C81E1E', linewidth=2))
    # x ticks: every 5th bar, UTC dates
    ticks = list(range(lo, hi + 1, 5)) + [i]
    ax.set_xticks(ticks)
    ax.set_xticklabels([datetime.fromtimestamp(t[k]/1000, timezone.utc).strftime('%d %b %H:%M')
                        for k in ticks], fontsize=13)
    ax.tick_params(axis='y', labelsize=14)
    ax.ticklabel_format(axis='y', useOffset=False, style='plain')
    ax.set_ylabel('Price (USDT)', fontsize=15)
    ax.set_title(title, fontsize=20, fontweight='bold', pad=12, loc='left')
    ax.grid(True, axis='y', color='#DDDDDD', linewidth=0.8)
    ax.set_xlim(lo - 0.6, hi + 0.6)
    fig.text(0.01, 0.01, caption, fontsize=13, color='#333333', ha='left', va='bottom',
             wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    path = os.path.join(OUT, fname)
    fig.savefig(path)
    plt.close(fig)
    return path

def main():
    coins_all = json.load(open(os.path.join(PAT, 'results_15m.json')))['coins']
    preferred = ['BTC', 'ETH', 'BNB', 'SOL', 'XRP', 'DOGE', 'ADA', 'LINK', 'AVAX',
                 'LTC', 'NEAR', 'DOT', 'ATOM', 'UNI', 'AAVE', 'TRX', 'ETC', 'BCH',
                 'XLM', 'HBAR', 'SUI', 'TAO', 'RENDER', 'FET', 'ARB', 'OP', 'INJ',
                 'PEPE', 'SHIB', 'WIF', 'BONK', 'FLOKI', 'SEI', 'APT', 'TIA', 'STRK']
    coins = preferred + [c for c in coins_all if c not in preferred]

    # (file, pid, tf, span, want_win, kind) — top 6 = task's headline cells
    jobs = [
        ('top1_c05_three-stars-south_15m.png', 'C05', '15m', 3, True, 'top'),
        ('top2_c22_downside-gap-three-methods_12h.png', 'C22', '12h', 3, True, 'top'),
        ('top3_s02_bearish-belt-hold_12h.png', 'S02', '12h', 1, True, 'top'),
        ('top4_b18_bullish-belt-hold_1d.png', 'B18', '1d', 1, True, 'top'),
        ('top5_a04_white-marubozu_3d.png', 'A04', '3d', 1, True, 'top'),
        ('top6_a13_tower-bottom_4h.png', 'A13', '4h', 5, True, 'top'),
        ('example1_b01_bullish-engulfing_15m.png', 'B01', '15m', 2, False, 'example'),
        ('example2_s08_shooting-star_12h.png', 'S08', '12h', 1, True, 'example'),
        ('example3_b04_piercing-line_3d.png', 'B04', '3d', 2, True, 'example'),
    ]
    manifest = []
    used = set()
    for j, (fname, pid, tf, span, want_win, kind) in enumerate(jobs):
        st = cell_stats(tf, pid)
        # rotate the coin order per chart so the book is not 9x BTC:
        # each chart starts its search at a different liquid coin
        rot = (j * 5) % len(coins)
        job_coins = coins[rot:] + coins[:rot]
        print(f'== {fname}: {pid} {st["name"]} {tf} '
              f'n={st["n"]} pos={st["pos_4bar"]*100:.1f}% base={st["base_4bar"]*100:.1f}%', flush=True)
        occ = find_occurrence(pid, tf, job_coins, want_win)
        if occ is None:
            print(f'  !! NO OCCURRENCE FOUND for {pid} {tf} — DROPPED', flush=True)
            continue
        ok, ver = verify_occurrence(pid, tf, occ['coin'], occ['idx'])
        if not ok or abs(ver['ret4_recomputed'] - occ['ret4']) > 1e-12:
            print(f'  !! VERIFICATION FAILED for {pid} {tf} {occ["coin"]} — DROPPED {ver}', flush=True)
            continue
        direction = DIR[(tf, pid)]
        win = (occ['ret4'] * direction) > 0
        comp_dt = datetime.fromtimestamp(occ['t'][occ['idx']] / 1000, timezone.utc)
        end_dt = datetime.fromtimestamp(occ['t'][occ['idx'] + 4] / 1000, timezone.utc)
        verb = 'rises' if direction > 0 else 'falls'
        title = (f"{st['name']} — {occ['coin']} ({tf})\n"
                 f"Pattern says price {verb}. Did it?")
        caption = (f"Pooled over 200 coins: {st['n']:,} times this pattern fired, "
                   f"{st['pos_4bar']*100:.1f}% went the pattern's way over the next 4 bars "
                   f"(vs {st['base_4bar']*100:.1f}% for any random 4 bars). "
                   f"This real case: {'it worked' if win else 'it did NOT work'} "
                   f"({occ['ret4']*100:+.2f}% over 4 bars). One example proves nothing — "
                   f"that is the point of the book.")
        path = draw_chart(occ, pid, tf, span, fname, title, caption)
        print(f'  SAVED {path}', flush=True)
        manifest.append({
            'file': fname, 'kind': kind, 'pattern_id': pid, 'pattern_name': st['name'],
            'pattern_class': st['class'], 'timeframe': tf, 'coin': occ['coin'],
            'completion_bar_timestamp_utc': comp_dt.strftime('%Y-%m-%d %H:%M'),
            'completion_bar_timestamp_ms': int(occ['t'][occ['idx']]),
            'outcome_window_end_utc': end_dt.strftime('%Y-%m-%d %H:%M'),
            'entry_price_close': ver['entry_close'],
            'outcome': 'win' if win else 'loss',
            'return_4bar_pct': round(occ['ret4'] * 100, 4),
            'return_1bar_pct': round(occ['ret1'] * 100, 4),
            'cell_n_4bar': st['n'],
            'cell_positive_rate_4bar_pct': round(st['pos_4bar'] * 100, 2),
            'cell_positive_rate_1bar_pct': (round(st['pos_1bar'] * 100, 2)
                                           if st['pos_1bar'] is not None else None),
            'cell_base_rate_4bar_pct': round(st['base_4bar'] * 100, 2),
            'cell_edge_pp': round((st['pos_4bar'] - st['base_4bar']) * 100, 2),
            'cell_split_4bar': st['split_4bar'],
            'pattern_bars_highlighted': span,
            'bars_shown': 30,
            'verification': ('Reloaded the coin series a second time from the '
                             'Binance-vision zips in research/data/ and re-ran the '
                             'exact results detector at that index (same code as '
                             'results_' + tf + '.json); fired=True, 20-bar lookback '
                             'and 4-bar outcome contiguous in time; returns '
                             'recomputed from closes and matched.'),
            'verification_detail': ver,
        })
    with open(os.path.join(OUT, 'charts.json'), 'w') as f:
        json.dump({'generated_utc': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M'),
                   'window': ['2024-03-01', '2026-11-27'],
                   'data_source': 'Binance-vision klines, research/data/ '
                                  '({coinlower}_klines{tf} monthly zips); ms stamps '
                                  'Sep-Dec 2024, us stamps from Jan 2025 normalised '
                                  '/1000 when >=1e14; duplicate open_time rows deduped.',
                   'charts': manifest}, f, indent=1)
    print(f'DONE: {len(manifest)}/{len(jobs)} charts verified and saved', flush=True)
    return manifest

if __name__ == '__main__':
    main()
