#!/usr/bin/env python3
"""Chart worker for book v2, patterns C01-C40.

Phase 1: per-TF |4-bar return| distribution (sampled) -> median / q75.
Phase 2: scan all 200 coins x 6 TFs with v2lib; collect winner/loser
         candidates per pattern (bounded keepers).
Phase 3: select, verify (reload + re-run detector + with_mask at index),
         draw real charts + schematics, write manifest-a.json.
"""
import sys, os, json, math
sys.path.insert(0, '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from datetime import datetime, timezone
import v2lib as V

OUT = '/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts'
PIDS = [f'C{i:02d}' for i in range(1, 41)]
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
        for coin in [V.COINS_200[i] for i in range(0, 200, 8)]:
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
    json.dump(dist, open(os.path.join(OUT, 'dist_c.json'), 'w'), indent=1)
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
              open(os.path.join(OUT, 'candidates_c.json'), 'w'), indent=1)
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
             f"Completes {comp} UTC — textbook says price {verb}")
    ax.set_title(title, fontsize=17, fontweight='bold', pad=12, loc='left')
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
    adapt = (' ADAPTED form: the textbook gap leg is replaced (no literal gap in 24/7 crypto).'
             if pid in ADAPTED else '')
    caption = (f"Real {coin} {tf} candles, 2024-03-01..2026-11-27 window. Gold = pattern candles, "
               f"blue = next 4 bars.{adapt} {note} One example proves nothing — that is the point of the book.")
    fig.text(0.01, 0.01, caption, fontsize=13, color='#333333', ha='left', va='bottom', wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    path = os.path.join(OUT, pid, fname)
    fig.savefig(path); plt.close(fig)
    return path

# ---------------------------------------------------------------- schematics
# (O,H,L,C) per candle, base ~100. ctx = 2 trend candles, pat = pattern candles.
ADAPTED = {'C01','C02','C13','C14','C21','C22','C25','C26','C27'}
SCHEM = {
 'C01': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(90,91,84,86),(86,87,84,85),(85,88,84,87),(87,98,86,97)],
         ['1 long black','2 black, new low','3 small black','4 white','5 long white closes','above the 1st body midpoint']),
 'C02': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,111,99,110),(110,115,109,114),(114,116,113,115),(115,116,112,113),(113,114,102,103)],
         ['1 long white','2 white, new high','3 small white','4 black','5 long black closes','below the 1st body midpoint']),
 'C03': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,109,99,108),(108,117,107,116),(116,125,115,124),(124,125,122,123),(123,124,111,112)],
         ['1–3 long white','4 small, either colour','5 long black']),
 'C04': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(90,91,82,88),(88,90,82,89)],
         ['1 long black','2 black, new low,','long lower shadow','3 small white,','low holds']),
 'C05': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,86,88),(88,89,82,87),(87,88,85.5,86.5)],
         ['1 long black','2 black, new low,','body inside the 1st range','3 small black,','higher low, body inside the 2nd range']),
 'C06': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,113,99,112),(112,115,111,113),(113,114,112.5,113.5)],
         ['1 long white','2 white, new high,','body inside the 1st range','3 small white,','lower high, body inside the 2nd range']),
 'C07': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(89.0,92,88.5,89.5)],
         ['1 long black','2 small white, closes','at the 1st low (on the neck)']),
 'C08': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(90.5,92.5,89.5,91.5)],
         ['1 long black','2 small white, closes','just inside the 1st body (≤25%)']),
 'C09': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(94,95,93,94.1)],
         ['1 long black','2 doji, body inside','the 1st body']),
 'C10': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,111,99,110),(105,106,104,105.1)],
         ['1 long white','2 doji, body inside','the 1st body']),
 'C11': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,110,90,100.2)],
         ['Doji: open ≈ close,','upper & lower wicks','each ≥ 40% of the range']),
 'C12': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,108,92,100.1)],
         ['Doji: open ≈ close,','body centred in the range,','wicks each ≥ 35%']),
 'C13': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,113,99,112),(112,113,110,111),(111,114,110,112),(112,113,110,111),(111,112,99,100)],
         ['1 long white','2–4 small, closes clustered,','middle high is the peak','5 long black closes','below the cluster']),
 'C14': ('down', [(118,119,116,117),(117,118,115,116)],
         [(112,113,99,100),(100,102,99,101),(101,102,98,100),(100,102,99,101),(101,113,100,112)],
         ['1 long black','2–4 small, closes clustered,','middle low is the trough','5 long white closes','above the cluster']),
 'C15': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,94,95),(96,97,93,95.2)],
         ['1 black','2 black, equal close','(within 10% of the 1st body),','reaches at least as low']),
 'C16': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,106,99,105),(105,107,104,105.2)],
         ['1 white','2 white, equal close','(within 10% of the 1st body),','reaches at least as high']),
 'C17': ('none', [(99,100,98,99),(100,101,99,100)],
         [(100,110,100,109)],
         ['White marubozu, opens at the low','(no lower shadow),','upper shadow remains']),
 'C18': ('none', [(99,100,98,99),(100,101,99,100)],
         [(100,109,99,109)],
         ['White marubozu, closes at the high','(no upper shadow),','lower shadow remains']),
 'C19': ('none', [(108,109,107,108),(109,110,108,109)],
         [(109,109,99,100)],
         ['Black marubozu, opens at the high','(no upper shadow),','lower shadow remains']),
 'C20': ('none', [(108,109,107,108),(109,110,108,109)],
         [(109,110,100,100)],
         ['Black marubozu, closes at the low','(no lower shadow),','upper shadow remains']),
 'C21': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,109,99,108),(108,116,107,115),(113,114,103,104)],
         ['1 long white','2 long white, closes','above the 1st high','3 black, opens inside the 2nd body,','closes inside the 1st body']),
 'C22': ('down', [(114,115,112,113),(113,114,111,112)],
         [(108,109,99,100),(100,101,92,93),(95,105,94,104)],
         ['1 long black','2 long black, closes','below the 1st low','3 white, opens inside the 2nd body,','closes inside the 1st body']),
 'C23': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,102,98,100.1),(99,101,96,99.1),(100,102,98.5,100.2)],
         ['Three doji in a row,','middle doji lowest']),
 'C24': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,102,98,100.1),(101,104,99,100.9),(100,102,98,100.2)],
         ['Three doji in a row,','middle doji highest']),
 'C25': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,109,99,108),(108,117,107,116),(116,118,115,117)],
         ['1 long white','2 long white, closes','above the 1st high','3 white, side by side','with the 2nd at a similar level']),
 'C26': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,91,92),(88,91,87,90),(90,91.2,89,90.5)],
         ['1 long black','2 white, closes','below the 1st low','3 white, side by side','with the 2nd at a similar level']),
 'C27': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,91,92),(92,93,87,88),(88,89,83,84)],
         ['1 long black','2 black, closes','below the 1st low','3 black, lower close','and lower low']),
 'C28': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,109,99,108),(116,117,107,108)],
         ['1 long white','2 long black,','same close as the 1st']),
 'C29': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,108,92,101)],
         ['Small body,','upper & lower wicks','each ≥ 2× the body']),
 'C30': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,111,99,110)],
         ['One long white candle']),
 'C31': ('none', [(110,111,109,110),(110,111,109,110)],
         [(110,111,99,100)],
         ['One long black candle']),
 'C32': ('up', [(100,101,98,99),(102,103,100,101)],
         [(110,111,100,101),(101,102,91,92),(92,93,82,83)],
         ['Three long black,','each closes in the','lower 10% of its range,','closes descending']),
 'C33': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,102,96,101)],
         ['White hammer: small white body,','long lower shadow (≥2× body),','little or no upper shadow']),
 'C34': ('down', [(106,107,104,105),(105,106,103,104)],
         [(101,102,96,100)],
         ['Black hammer: small black body,','long lower shadow (≥2× body),','little or no upper shadow']),
 'C35': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,106,99,101)],
         ['White inverted hammer: small white body,','long upper shadow (≥2× body),','little or no lower shadow']),
 'C36': ('up', [(92,93,90,91),(94,95,92,93)],
         [(101,106,99,100)],
         ['Black shooting star: small black body,','long upper shadow (≥2× body),','little or no lower shadow']),
 'C37': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,101,93,94),(94,109,93,108)],
         ['1 black','2 long white engulfs','the 1st body']),
 'C38': ('none', [(100,101,99,100),(100,101,99,100)],
         [(100,107,99,106),(106,107,91,92)],
         ['1 white','2 long black engulfs','the 1st body']),
 'C39': ('down', [(106,107,104,105),(105,106,103,104)],
         [(100,101,89,90),(90,100,89,99)],
         ['1 long black','2 white, closes past 75%','up the 1st body (deep piercing)']),
 'C40': ('up', [(92,93,90,91),(94,95,92,93)],
         [(100,111,99,110),(110,112,100,101)],
         ['1 long white','2 black, closes past 75%','down the 1st body (deep dark cloud)']),
}
# Trend of the sustained move before the pattern, per definitions-40new.md §3.
SCHEM_TREND = {'C01':'down','C02':'up','C03':'up','C04':'down','C05':'down','C06':'up',
 'C07':'down','C08':'down','C09':'down','C10':'up','C11':None,'C12':None,'C13':'up',
 'C14':'down','C15':'down','C16':'up','C17':None,'C18':None,'C19':None,'C20':None,
 'C21':'up','C22':'down','C23':'down','C24':'up','C25':'up','C26':'down','C27':'down',
 'C28':'up','C29':None,'C30':None,'C31':None,'C32':'up','C33':'down','C34':'down',
 'C35':'down','C36':'up','C37':None,'C38':None,'C39':'down','C40':'up'}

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
            ax.text(k, h+0.9, f'{k-nctx+1}', ha='center', va='bottom', fontsize=15,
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
    _lo = min(l for (_o, _h, l, _c) in all_c); _hi = max(h for (_o, h, _l, _c) in all_c)
    ax.set_ylim(_lo - 0.10*(_hi-_lo), _hi + 0.14*(_hi-_lo))
    ax.set_xticks([])
    ax.tick_params(axis='y', labelsize=14)
    ax.set_ylabel('Price (illustrative)', fontsize=15)
    adapt_note = '\nADAPTED — no literal gap in 24/7 crypto' if pid in ADAPTED else ''
    ax.set_title(f"{name} ({pid}) — ideal shape (drawn, not copied){adapt_note}",
                 fontsize=18, fontweight='bold', pad=12, loc='left')
    ax.grid(True, axis='y', color='#DDDDDD', linewidth=0.8)
    fig.text(0.01, 0.01,
             ' '.join(labels) + '. '
             'Schematic: idealised candles drawn from the pattern definition in definitions-40new.md. '
             'Numbered candles are the pattern; faded candles show the prior trend. Not real market data.'
             + (' ADAPTED form: the textbook gap leg is replaced — a literal gap cannot occur in 24/7 crypto.'
                if pid in ADAPTED else ''),
             fontsize=13, color='#333333', ha='left', va='bottom', wrap=True)
    fig.tight_layout(rect=[0, 0.09, 1, 1])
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
                if pid in ('C01', 'C02', 'C05'):
                    shortfall = ('No WITH-FULL winner exists in 1000 days of data '
                                 '(pooled WITH-FULL n = 0); no winner chart produced and '
                                 'no shape-only substitute used.')
                else:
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
                    if fb and CHECK[pid]['has_textbook_checklist']:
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
    json.dump(manifest, open(os.path.join(OUT, 'manifest-c.json'), 'w'), indent=1)
    print('MANIFEST WRITTEN', flush=True)

if __name__ == '__main__':
    main()
