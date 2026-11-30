#!/usr/bin/env python3
"""Chart worker for book v2, patterns A01-A22.

Phase 1: per-TF |4-bar return| distribution (sampled) -> median / q75.
Phase 2: scan all 200 coins x 6 TFs with v2lib; collect winner/loser
         candidates per pattern (bounded keepers).
Phase 3: select, verify (reload + re-run detector + with_mask at index),
         draw real charts + schematics, write manifest-a.json.
"""
import sys, os, json, math, textwrap
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from datetime import datetime, timezone
import v2lib as V

OUT = '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts'
PIDS = [f'A{i:02d}' for i in range(1, 23)]
TFS = ['15m', '1h', '4h', '12h', '1d', '3d']
STEP = V.TF_STEPS
PREFERRED = ['BTC','ETH','BNB','SOL','XRP','DOGE','ADA','LINK','AVAX','LTC','NEAR',
             'DOT','ATOM','UNI','AAVE','TRX','ETC','BCH','XLM','HBAR','SUI','TAO',
             'RENDER','FET','ARB','OP','INJ','PEPE','SHIB','WIF','BONK','FLOKI',
             'SEI','APT','TIA','STRK']
DIR = {}   # pid -> +1 up / -1 down / 0 neut
for pid in PIDS:
    cls = V.PCLASS[pid]
    DIR[pid] = {'BULL': 1, 'CONT-BULL': 1, 'BEAR': -1, 'CONT-BEAR': -1, 'NEUT': 0}[cls]
NEUT = {pid for pid in PIDS if DIR[pid] == 0}
CHECK = {e['id']: e for e in json.load(open(
    '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions-checklist.json'))}
NOCHECK = {pid for pid in PIDS if not CHECK[pid]['has_textbook_checklist']}

def fmt_price(p):
    if p >= 1000: return f'${p:,.2f}'
    if p >= 10: return f'${p:,.3f}'
    if p >= 0.1: return f'${p:.4f}'
    return f'${p:.6f}'

def dt_str(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).strftime('%Y-%m-%d %H:%M')

# ---------------------------------------------------------------- phase 1
def phase1():
    rng = np.random.default_rng(7)
    dist = {}
    for tf in TFS:
        step = STEP[tf]
        samples = []
        for coin in V.COINS_200:
            try:
                t, O, H, L, C, Vv = V.load_coin(coin, tf)
            except Exception:
                continue
            if len(C) < 30:
                continue
            idx = np.arange(24, len(C)-4)
            ok = (t[idx+4]-t[idx] == 4*step) & (t[idx]-t[idx-20] == 20*step)
            idx = idx[ok]
            if len(idx) == 0:
                continue
            take = idx if len(idx) <= 1500 else rng.choice(idx, 1500, replace=False)
            samples.append(np.abs(C[take+4]-C[take])/C[take])
        a = np.concatenate(samples)
        dist[tf] = {'median_abs_ret4': float(np.median(a)),
                    'q75_abs_ret4': float(np.quantile(a, 0.75)),
                    'n_sample': int(len(a))}
        print(f'DIST {tf}: median|ret4|={dist[tf]["median_abs_ret4"]*100:.3f}% '
              f'q75={dist[tf]["q75_abs_ret4"]*100:.3f}% n={len(a)}', flush=True)
    json.dump(dist, open(os.path.join(OUT, 'dist_a.json'), 'w'), indent=1)
    return dist

# ---------------------------------------------------------------- phase 2
class Keeper:
    """Bounded best-by-score list of candidate tuples (score, coin, tf, idx, ret4)."""
    def __init__(self, cap=60):
        self.cap, self.items = cap, []
    def add(self, item):
        self.items.append(item)
        if len(self.items) > 300:
            self.items.sort(key=lambda x: x[0])
            del self.items[self.cap:]
    def best(self):
        return sorted(self.items, key=lambda x: x[0])

def phase2(dist):
    keep_w, keep_l, keep_l_fb = {}, {}, {}   # per pid
    cnt_w, cnt_l = {}, {}
    for pid in PIDS:
        keep_w[pid], keep_l[pid], keep_l_fb[pid] = Keeper(), Keeper(), Keeper()
        cnt_w[pid], cnt_l[pid] = 0, 0
    for tf in TFS:
        step = STEP[tf]
        med, q75 = dist[tf]['median_abs_ret4'], dist[tf]['q75_abs_ret4']
        for ci, coin in enumerate(V.COINS_200):
            try:
                t, O, H, L, C, Vv = V.load_coin(coin, tf)
            except Exception as e:
                print(f'  load fail {tf} {coin}: {e}', flush=True); continue
            if len(C) < 30:
                continue
            ctx = V.prep(t, O, H, L, C, Vv, step)
            shapes = V.detect_all(O, H, L, C, Vv, t=t, step_ms=step)
            valid = np.zeros(len(C), dtype=bool)
            valid[:-4] = (t[4:] - t[:-4] == 4*step)
            ret4 = np.full(len(C), np.nan)
            ret4[:-4] = (C[4:] - C[:-4]) / C[:-4]
            aret = np.abs(ret4)
            pref_pen = 0.0 if coin in PREFERRED else 0.002
            for pid in PIDS:
                shape = shapes[pid]
                full, _g = V.with_mask(pid, O, H, L, C, Vv, t=t, step_ms=step,
                                       shape=shape, ctx=ctx)
                d = DIR[pid]
                if pid in NEUT:
                    # winners: WITH, |ret4| <= median (bottom half)
                    m = full & valid & (aret <= med) & (aret >= 0.0005)
                    for i in np.where(m)[0]:
                        cnt_w[pid] += 1
                        keep_w[pid].add((abs(aret[i]-0.5*med)+pref_pen, coin, tf, int(i), float(ret4[i])))
                    # losers: shape, NOT full, |ret4| >= q75
                    m = shape & (~full) & valid & (aret >= q75) & (aret <= 0.35)
                    for i in np.where(m)[0]:
                        cnt_l[pid] += 1
                        keep_l[pid].add((abs(aret[i]-q75)+pref_pen, coin, tf, int(i), float(ret4[i])))
                    # fallback losers: shape, any full status, strong move
                    m = shape & valid & (aret >= q75) & (aret <= 0.35)
                    for i in np.where(m)[0]:
                        keep_l_fb[pid].add((abs(aret[i]-q75)+pref_pen, coin, tf, int(i), float(ret4[i])))
                else:
                    m = full & valid & (ret4*d > 0) & (aret >= 0.005) & (aret <= 0.35)
                    for i in np.where(m)[0]:
                        cnt_w[pid] += 1
                        keep_w[pid].add((abs(aret[i]-0.03)+pref_pen, coin, tf, int(i), float(ret4[i])))
                    m = shape & (~full) & valid & (ret4*d < 0) & (aret >= 0.005) & (aret <= 0.35)
                    for i in np.where(m)[0]:
                        cnt_l[pid] += 1
                        keep_l[pid].add((abs(aret[i]-0.03)+pref_pen, coin, tf, int(i), float(ret4[i])))
                    m = shape & valid & (ret4*d < 0) & (aret >= 0.005) & (aret <= 0.35)
                    for i in np.where(m)[0]:
                        keep_l_fb[pid].add((abs(aret[i]-0.03)+pref_pen, coin, tf, int(i), float(ret4[i])))
            if (ci+1) % 50 == 0:
                print(f'  {tf}: {ci+1}/200 coins', flush=True)
        print(f'DONE scan {tf}', flush=True)
    cand = {}
    for pid in PIDS:
        cand[pid] = {'winners': keep_w[pid].best(), 'losers': keep_l[pid].best(),
                     'losers_fb': keep_l_fb[pid].best(),
                     'n_winners': cnt_w[pid], 'n_losers': cnt_l[pid]}
        print(f'{pid} {V.PNAME[pid]}: WITH winners avail={cnt_w[pid]} '
              f'(kept {len(cand[pid]["winners"])}), WITHOUT losers avail={cnt_l[pid]} '
              f'(kept {len(cand[pid]["losers"])})', flush=True)
    json.dump({pid: {'winners': [[s,c,t,i,r] for s,c,t,i,r in v['winners']],
                        'losers': [[s,c,t,i,r] for s,c,t,i,r in v['losers']],
                        'losers_fb': [[s,c,t,i,r] for s,c,t,i,r in v['losers_fb']],
                        'n_winners': v['n_winners'], 'n_losers': v['n_losers']}
               for pid, v in cand.items()},
              open(os.path.join(OUT, 'candidates_a.json'), 'w'), indent=1)
    return cand

# ---------------------------------------------------------------- conditions
def cond_lists(pid):
    """(met_codes, per-condition fns) for WITH: layers + implementable specifics."""
    codes, fns = [], []
    for layer in CHECK[pid]['with_layers']:
        codes.append(layer)
        fns.append((layer, V._LAYER_FN[layer]))
    for spec in CHECK[pid]['with_specific']:
        if spec['implementable'] and spec['code'] in V.SPECIFIC_FN:
            codes.append(spec['code'])
            fns.append((spec['code'], lambda ctx, _fn=V.SPECIFIC_FN[spec['code']]: _fn(ctx)))
    return codes, fns

def cond_status(pid, ctx, idx):
    """{code: bool} evaluated at idx."""
    out = {}
    for layer in CHECK[pid]['with_layers']:
        out[layer] = bool(V._LAYER_FN[layer](ctx, pid)[idx])
    for spec in CHECK[pid]['with_specific']:
        if spec['implementable'] and spec['code'] in V.SPECIFIC_FN:
            out[spec['code']] = bool(V.SPECIFIC_FN[spec['code']](ctx)[idx])
    return out

def verify(pid, coin, tf, idx):
    """Reload + re-run detector + with_mask at idx. Returns dict or None."""
    step = STEP[tf]
    t, O, H, L, C, Vv = V.load_coin(coin, tf)
    ctx = V.prep(t, O, H, L, C, Vv, step)
    shapes = V.detect_all(O, H, L, C, Vv, t=t, step_ms=step)
    full, _g = V.with_mask(pid, O, H, L, C, Vv, t=t, step_ms=step,
                           shape=shapes[pid], ctx=ctx)
    if not shapes[pid][idx]:
        return None
    if idx+4 >= len(C) or t[idx+4]-t[idx] != 4*step:
        return None
    ret4 = float((C[idx+4]-C[idx])/C[idx])
    return {'t': t, 'O': O, 'H': H, 'L': L, 'C': C, 'idx': idx,
            'shape': True, 'full': bool(full[idx]), 'ret4': ret4,
            'cond': cond_status(pid, ctx, idx),
            'entry': float(C[idx])}

# ---------------------------------------------------------------- drawing
def draw_real(occ, pid, tf, coin, fname, kind):
    """kind: 'winner' | 'loser'. 30 bars, gold pattern band, blue outcome band."""
    t, O, H, L, C = occ['t'], occ['O'], occ['H'], occ['L'], occ['C']
    i = occ['idx']; span = V.SPAN[pid]; name = V.PNAME[pid]
    lo, hi = i-25, i+4
    xs = np.arange(lo, hi+1)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    ax.axvspan(i-span+1-0.5, i+0.5, color='#FFF3B0', alpha=0.85, zorder=0)
    ax.axvspan(i+0.5, i+4.5, color='#DCEEFF', alpha=0.55, zorder=0)
    up_c, dn_c = '#0E7A3E', '#C81E1E'
    for k in xs:
        col = up_c if C[k] >= O[k] else dn_c
        lw = 2.6 if (i-span+1 <= k <= i) else 1.6
        ax.plot([k, k], [L[k], H[k]], color=col, linewidth=lw, solid_capstyle='round')
        blo, bhi = min(O[k], C[k]), max(O[k], C[k])
        bhgt = max(bhi-blo, (H[k]-L[k])*0.02)
        edge = '#B8860B' if (i-span+1 <= k <= i) else col
        ax.add_patch(Rectangle((k-0.32, blo), 0.64, bhgt, facecolor=col, edgecolor=edge,
                               linewidth=2.2 if (i-span+1 <= k <= i) else 0.8))
    entry = C[i]
    ax.axhline(entry, color='#1F4E79', linestyle='--', linewidth=2)
    ax.text(lo+0.3, entry, f'  ENTRY (close) {fmt_price(entry)}', color='#1F4E79',
            fontsize=15, fontweight='bold',
            va='bottom' if entry < np.median(C[lo:hi+1]) else 'top')
    ax.annotate('PATTERN', xy=(i-span+1, H[i-span+1:i+1].max()),
                xytext=(i-span+1, H[lo:hi+1].max()), fontsize=15, fontweight='bold',
                color='#7A5A00', ha='center')
    d = DIR[pid]; r4 = occ['ret4']
    comp = dt_str(int(t[i]))
    if pid in NEUT:
        ok = abs(r4) <= 0.02  # placeholder, replaced by caller text
        if kind == 'winner':
            outcome_txt = f'INDECISIVE  |4-bar move| {abs(r4)*100:.2f}%'
            col = '#0E7A3E'
        else:
            outcome_txt = f'STRONG MOVE — indecision failed  |4-bar move| {abs(r4)*100:.2f}%'
            col = '#C81E1E'
    else:
        win = (r4*d) > 0
        outcome_txt = (f'Next 4 bars: {r4*100:+.2f}%  '
                       f'({"WIN " + ("▲ up" if d > 0 else "▼ down") if win else "LOSS " + ("▼ down" if d > 0 else "▲ up")})')
        col = '#0E7A3E' if win else '#C81E1E'
    ax.text(0.98, 0.02, outcome_txt, transform=ax.transAxes, ha='right', va='bottom',
            fontsize=16, fontweight='bold', color=col,
            bbox=dict(boxstyle='round,pad=0.45', facecolor='white', edgecolor=col, linewidth=2))
    ticks = list(range(lo, hi+1, 5)) + [i]
    ax.set_xticks(ticks)
    ax.set_xticklabels([datetime.fromtimestamp(t[k]/1000, timezone.utc).strftime('%d %b %H:%M')
                        for k in ticks], fontsize=13)
    ax.tick_params(axis='y', labelsize=14)
    ax.ticklabel_format(axis='y', useOffset=False, style='plain')
    ax.set_ylabel('Price (USDT)', fontsize=15)
    verb = 'rises' if d > 0 else ('falls' if d < 0 else 'goes nowhere')
    title = (f"{name} ({pid}) — {coin} ({tf})\n"
             f"Completes {comp} UTC — pattern says price {verb}")
    ax.set_title(title, fontsize=18, fontweight='bold', pad=12, loc='left')
    ax.grid(True, axis='y', color='#DDDDDD', linewidth=0.8)
    ax.set_xlim(lo-0.6, hi+0.6)
    if pid in NOCHECK:
        note = 'No textbook checklist exists for this pattern — WITH = shape alone.'
    elif kind == 'winner':
        met = [c for c, v in occ['cond'].items() if v]
        note = f"WITH checklist met: {', '.join(met) if met else '—'}."
    else:
        failed = [c for c, v in occ['cond'].items() if not v]
        note = (f"Checklist FAILED: {', '.join(failed)}. Shown WITHOUT the full checklist — "
                f"the pattern fired but the textbook conditions did not all hold."
                if failed else
                "No checklist condition was available to fail here — shape occurrence with a negative outcome.")
    caption = (f"Real {coin} {tf} candles, 2024-03-01..2026-11-27 window. Gold = pattern candles, "
               f"blue = next 4 bars. {note} One example proves nothing — that is the point of the book.")
    fig.text(0.01, 0.01, caption, fontsize=13, color='#333333', ha='left', va='bottom', wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    path = os.path.join(OUT, pid, fname)
    fig.savefig(path); plt.close(fig)
    return path

# ---------------------------------------------------------------- schematics
# (O,H,L,C) per candle, base ~100. ctx = 2 trend candles, pat = pattern candles.
SCHEM = {
 'A01': ('none', [(100,100.6,98.6,99.0),(99.0,99.6,97.6,98.0)],
         [(98.0,99.6,96.4,98.1)],
         ['Doji: open ≈ close','long shadows both sides']),
 'A02': ('up', [(94,94.8,93.2,94.4),(94.4,95.6,93.8,95.2)],
         [(98.0,100.6,97.8,98.1)],
         ['Gravestone doji:','open ≈ close at the low,','long upper shadow']),
 'A03': ('none', [(100,100.5,99.0,99.6),(99.6,100.4,99.2,100.0)],
         [(100.0,102.0,98.0,100.4)],
         ['Spinning top: small body,','upper & lower shadows','each ≥ body']),
 'A04': ('none', [(98,98.6,96.8,97.4),(97.4,98.2,96.6,98.0)],
         [(96.0,104.1,95.9,104.0)],
         ['White marubozu: long white body,','almost no shadows']),
 'A05': ('none', [(102,102.8,100.8,101.4),(101.4,102.0,100.6,102.0)],
         [(104.0,104.1,95.9,96.0)],
         ['Black marubozu: long black body,','almost no shadows']),
 'A06': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,96.5,97.0),(98.0,99.5,97.8,99.0),(99.0,100.2,98.5,99.8),
          (99.5,100.5,99.2,100.0),(100.0,100.5,95.0,95.5)],
         ['1 long black','2–4 small white inside','its range','5 long black closes','below the first low']),
 'A07': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,96.5,97.0),(95.5,96.5,94.5,95.6),(95.6,101.5,95.4,101.0)],
         ['1 long black','2 doji','3 long white closes','above the first body midpoint']),
 'A08': ('up', [(94,95.5,93.5,95.0),(95,96.5,94.5,96.0)],
         [(96.0,103.5,95.5,103.0),(104.5,105.5,103.5,104.6),(104.5,104.8,98.5,99.0)],
         ['1 long white','2 doji','3 long black closes','below the first body midpoint']),
 'A09': ('up', [(94,95.0,93.0,94.6),(94.6,96.5,94.2,96.0)],
         [(96.0,102.5,95.8,102.0),(102.0,107.5,101.8,107.0),(107.0,107.5,105.0,105.5)],
         ['1 long white','2 long white','3 small black, close','between the first two closes']),
 'A10': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,97.5,98.0),(98.0,98.5,92.5,93.0),(93.0,95.0,92.5,94.5)],
         ['1 long black','2 long black','3 small white, close','between the first two closes']),
 'A11': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,96.5,97.0),(102.0,102.5,100.0,100.5)],
         ['1 long black','2 small black, body inside','the first body, ≤ half its size']),
 'A12': ('up', [(94,95.0,93.0,94.6),(94.6,96.5,94.2,96.0)],
         [(96.0,103.5,95.5,103.0),(104.0,105.0,102.0,102.5),(102.5,103.0,98.5,99.0)],
         ['1 long white','2 small black above','the first high','3 black, closes below','the 2nd close, above the 1st open']),
 'A13': ('down', [(108,108.5,106.5,107.0),(107,107.5,105.5,106.0)],
         [(106.0,106.5,97.5,98.0),(97.5,98.2,97.0,97.6),(97.6,98.3,97.1,97.4),
          (97.4,98.1,97.0,97.7),(97.0,105.5,96.8,105.0)],
         ['1 long black','2–4 small bodies, closes','flat within 0.3× first range','5 long white']),
 'A14': ('up', [(92,93.5,91.5,93.0),(93,94.5,92.5,94.0)],
         [(94.0,102.5,93.5,102.0),(102.5,103.0,101.8,102.4),(102.4,102.9,101.9,102.6),
          (102.6,103.1,102.1,102.3),(103.0,103.2,94.5,95.0)],
         ['1 long white','2–4 small bodies, closes','flat within 0.3× first range','5 long black']),
 'A15': ('up', [(94,95.0,93.0,94.6),(94.6,96.5,94.2,96.0)],
         [(96.0,105.2,95.8,102.0),(102.0,109.0,101.8,106.5),(106.5,113.0,106.3,110.0)],
         ['Three white candles,','bodies shrinking,','upper shadows growing']),
 'A16': ('up', [(94,95.0,93.0,94.6),(94.6,96.5,94.2,96.0)],
         [(96.0,102.5,95.8,102.0),(102.0,107.5,101.8,107.0),(107.0,110.5,106.8,108.0)],
         ['1–2 long white','3 small white with','a long upper shadow']),
 'A17': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(96.0,102.5,95.8,102.0),(102.0,102.5,95.0,95.5)],
         ['1 white','2 black, opens at the','white open, closes below it']),
 'A18': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,97.5,98.0),(98.0,103.5,97.8,103.0),(103.0,103.5,97.8,98.2)],
         ['1 black','2 white','3 black, close ≈','the first close']),
 'A19': ('up', [(94,95.0,93.0,94.6),(94.6,96.5,94.2,96.0)],
         [(98.0,101.5,97.8,101.0),(101.0,107.5,100.8,107.0)],
         ['1 white','2 long white, close','above the first high']),
 'A20': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(102.0,102.5,98.5,99.0),(99.0,99.2,92.5,93.0)],
         ['1 black','2 long black, close','below the first low']),
 'A21': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,96.5,97.0),(96.0,97.0,94.5,96.1)],
         ['1 long black','2 doji below','the first low']),
 'A22': ('down', [(106,106.5,104.5,105.0),(105,105.5,103.5,104.0)],
         [(104.0,104.5,96.5,97.0),(97.0,100.0,96.8,99.5)],
         ['1 long black','2 white, close below','the first body midpoint']),
}

def draw_schematic(pid):
    trend, ctx_c, pat_c, labels = SCHEM[pid]
    name = V.PNAME[pid]
    all_c = ctx_c + pat_c
    nctx = len(ctx_c)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    ax.axvspan(nctx-0.5, len(all_c)-0.5, color='#FFF3B0', alpha=0.85, zorder=0)
    up_c, dn_c = '#0E7A3E', '#C81E1E'
    for k, (o, h, l, c) in enumerate(all_c):
        col = up_c if c >= o else dn_c
        alpha = 1.0 if k >= nctx else 0.45
        ax.plot([k, k], [l, h], color=col, linewidth=2.4, solid_capstyle='round', alpha=alpha)
        blo, bhi = min(o, c), max(o, c)
        bhgt = max(bhi-blo, (h-l)*0.03)
        ax.add_patch(Rectangle((k-0.32, blo), 0.64, bhgt, facecolor=col, edgecolor=col,
                               linewidth=1.0, alpha=alpha))
        if k >= nctx:
            ax.text(k, l-1.2, f'{k-nctx+1}', ha='center', va='top', fontsize=15,
                    fontweight='bold', color='#7A5A00')
    if trend in ('down', 'up'):
        y0 = all_c[0][1]+2.5 if trend == 'up' else all_c[0][2]-2.5
        y1 = all_c[nctx-1][1]+2.5 if trend == 'up' else all_c[nctx-1][2]-2.5
        ax.annotate('', xy=(nctx-0.7, y1), xytext=(0.1, y0),
                    arrowprops=dict(arrowstyle='->', color='#555555', lw=2.5))
        ax.text(0.1, y0+ (1.6 if trend == 'up' else -1.6),
                'prior trend: ' + ('rising' if trend == 'up' else 'falling'),
                fontsize=14, color='#555555', va='bottom' if trend == 'up' else 'top')
    ax.set_xlim(-0.6, len(all_c)-0.4)
    ax.set_xticks([])
    ax.tick_params(axis='y', labelsize=14)
    ax.set_ylabel('Price (illustrative)', fontsize=15)
    ax.set_title(f"{name} ({pid}) — ideal shape (drawn, not copied)\n"
                 f"{textwrap.fill(' '.join(labels), width=58)}", fontsize=17,
                 fontweight='bold', pad=12, loc='left')
    ax.grid(True, axis='y', color='#DDDDDD', linewidth=0.8)
    fig.text(0.01, 0.01,
             'Schematic: idealised candles drawn from the pattern definition in phase9/definitions.md. '
             'Numbered candles are the pattern; faded candles show the prior trend. Not real market data.',
             fontsize=13, color='#333333', ha='left', va='bottom', wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    path = os.path.join(OUT, pid, 'schematic.png')
    fig.savefig(path); plt.close(fig)
    return path

# ---------------------------------------------------------------- selection
def pick(cands, exclude_tfs=(), exclude_coins=(), exclude_keys=()):
    """Best candidate not in excluded TFs/coins/keys; fall back gracefully."""
    for c in cands:
        if c[2] not in exclude_tfs and c[1] not in exclude_coins and (c[1], c[2], c[3]) not in exclude_keys:
            return c
    for c in cands:
        if c[2] not in exclude_tfs and (c[1], c[2], c[3]) not in exclude_keys:
            return c
    for c in cands:
        if (c[1], c[2], c[3]) not in exclude_keys:
            return c
    return None

def main():
    if os.environ.get('REDRAW_ONLY'):
        dist = json.load(open(os.path.join(OUT, 'dist_a.json')))
        raw = json.load(open(os.path.join(OUT, 'candidates_a.json')))
        cand = {pid: {'winners': [tuple(x) for x in v['winners']],
                      'losers': [tuple(x) for x in v['losers']],
                      'losers_fb': [tuple(x) for x in v['losers_fb']],
                      'n_winners': v['n_winners'], 'n_losers': v['n_losers']}
                for pid, v in raw.items()}
        print('REDRAW_ONLY: loaded dist + candidates, skipping scan', flush=True)
    else:
        dist = phase1()
        cand = phase2(dist)
    manifest = []
    for pid in PIDS:
        os.makedirs(os.path.join(OUT, pid), exist_ok=True)
        draw_schematic(pid)
        name = V.PNAME[pid]
        shortfall = None
        entry = {'id': pid, 'name': name,
                 'schematic': f'v2-charts/{pid}/schematic.png',
                 'winner1': None, 'winner2': None, 'loser': None, 'shortfall': None}
        # ---- winners
        winners = []
        used_tfs, used_coins, used_keys = set(), set(), set()
        for slot in ('winner1', 'winner2'):
            c = pick(cand[pid]['winners'], exclude_tfs=used_tfs, exclude_keys=used_keys)
            if c is None:
                break
            _s, coin, tf, idx, _r = c
            ver = verify(pid, coin, tf, idx)
            if ver is None:
                print(f'  VERIFY FAIL winner {pid} {coin} {tf} {idx}', flush=True)
                used_keys.add((coin, tf, idx))
                continue
            # re-check winner criteria on verified values
            d = DIR[pid]
            if pid in NEUT:
                ok = ver['full'] and abs(ver['ret4']) <= dist[tf]['median_abs_ret4']
            else:
                ok = ver['full'] and (ver['ret4']*d > 0)
            if not ok:
                print(f'  VERIFY CRITERIA FAIL winner {pid} {coin} {tf} {idx} full={ver["full"]} ret4={ver["ret4"]}', flush=True)
                used_keys.add((coin, tf, idx))
                continue
            fname = f'{slot}.png'
            draw_real(ver, pid, tf, coin, fname, 'winner')
            met = [code for code, v in ver['cond'].items() if v]
            if pid in NEUT:
                winners.append({'file': f'v2-charts/{pid}/{fname}', 'coin': coin, 'tf': tf,
                                'date_utc': dt_str(int(ver['t'][idx])),
                                'abs_move_4bar_pct': round(abs(ver['ret4'])*100, 4),
                                'conditions_met': met})
            else:
                winners.append({'file': f'v2-charts/{pid}/{fname}', 'coin': coin, 'tf': tf,
                                'date_utc': dt_str(int(ver['t'][idx])),
                                'outcome_4bar_pct': round(ver['ret4']*100, 4),
                                'conditions_met': met})
            used_tfs.add(tf); used_coins.add(coin); used_keys.add((coin, tf, idx))
            entry[slot] = winners[-1]
            print(f'  {pid} {slot}: {coin} {tf} {dt_str(int(ver["t"][idx]))} ret4={ver["ret4"]*100:+.2f}%', flush=True)
        if len(winners) < 2:
            shortfall = (f'Only {len(winners)} WITH-FULL winner(s) with a valid 4-bar outcome '
                         f'found in the whole dataset ({cand[pid]["n_winners"]} qualifying '
                         f'WITH-FULL winning occurrences counted; kept candidates exhausted or '
                         f'verification failed). No shape-only substitute used.')
            if cand[pid]['n_winners'] == 0:
                shortfall = 'No WITH-FULL winner exists in the whole dataset (0 qualifying occurrences).'
        # ---- loser
        loser_c = pick(cand[pid]['losers'], exclude_tfs=used_tfs, exclude_keys=used_keys)
        fb = False
        if loser_c is None:
            loser_c = pick(cand[pid]['losers_fb'], exclude_tfs=used_tfs, exclude_keys=used_keys)
            fb = True
        if loser_c is not None:
            _s, coin, tf, idx, _r = loser_c
            ver = verify(pid, coin, tf, idx)
            if ver is not None:
                d = DIR[pid]
                if pid in NEUT:
                    ok = (abs(ver['ret4']) >= dist[tf]['q75_abs_ret4'])
                    failed = [code for code, v in ver['cond'].items() if not v]
                else:
                    ok = (ver['ret4']*d < 0)
                    failed = [code for code, v in ver['cond'].items() if not v]
                if ok:
                    draw_real(ver, pid, tf, coin, 'loser.png', 'loser')
                    if pid in NEUT:
                        entry['loser'] = {'file': f'v2-charts/{pid}/loser.png', 'coin': coin,
                                          'tf': tf, 'date_utc': dt_str(int(ver['t'][idx])),
                                          'abs_move_4bar_pct': round(abs(ver['ret4'])*100, 4),
                                          'conditions_failed': failed}
                    else:
                        entry['loser'] = {'file': f'v2-charts/{pid}/loser.png', 'coin': coin,
                                          'tf': tf, 'date_utc': dt_str(int(ver['t'][idx])),
                                          'outcome_4bar_pct': round(ver['ret4']*100, 4),
                                          'conditions_failed': failed}
                    if fb:
                        note = ('Loser is a shape occurrence with a negative outcome; no '
                                'checklist-violating loser was available.')
                        shortfall = (shortfall + ' ' + note) if shortfall else note
                    print(f'  {pid} loser: {coin} {tf} {dt_str(int(ver["t"][idx]))} ret4={ver["ret4"]*100:+.2f}% failed={failed} fb={fb}', flush=True)
                else:
                    print(f'  VERIFY CRITERIA FAIL loser {pid} {coin} {tf} {idx} ret4={ver["ret4"]}', flush=True)
        if entry['loser'] is None:
            note = 'No loser chart produced (no qualifying shape occurrence with a negative outcome found).'
            shortfall = (shortfall + ' ' + note) if shortfall else note
        if pid in NOCHECK and shortfall is None:
            # No gap: nothing to record (the no-checklist fact is in the chart captions).
            pass
        entry['shortfall'] = shortfall
        manifest.append(entry)
        print(f'DONE {pid}: w={len(winners)} loser={entry["loser"] is not None} shortfall={shortfall}', flush=True)
    json.dump(manifest, open(os.path.join(OUT, 'manifest-a.json'), 'w'), indent=1)
    print('MANIFEST WRITTEN', flush=True)

if __name__ == '__main__':
    main()
