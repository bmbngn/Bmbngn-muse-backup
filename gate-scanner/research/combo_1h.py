"""Combo tests 2,3,4,6,7,8,9 — 1h-data cross-asset tests (BTC+ETH+BNB).
Data: Binance spot 1h, 16 Sep 2024 - 25 Nov 2026, aligned on identical UTC
timestamps (inner join). All hour-of-day work in WIB (UTC+7).
Method rules (BTC batch): claimed rate needs n>=100; base rate reported;
split-sample first 70% vs last 30% where the test allows.
"""
import numpy as np
from datetime import datetime, timezone, timedelta
import sys
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research')
from combo_lib import load, arrays, se, split_rate, WIB, START

COINS = ['BTC', 'ETH', 'BNB']
h1 = {}
for s in COINS:
    rows = load(s, '1h')
    print(f'{s} 1h: {len(rows)}  {rows[0][0]} -> {rows[-1][0]}')
    h1[s] = rows

# ---- alignment: inner join on timestamps ----
ts_sets = [set(r[0] for r in h1[s]) for s in COINS]
common = sorted(set.intersection(*ts_sets))
print(f'common 1h timestamps: {len(common)} (BTC {len(h1["BTC"])}, ETH {len(h1["ETH"])}, BNB {len(h1["BNB"])})')
for s in COINS:
    miss = len(h1[s]) - len(common)
    print(f'  {s} rows dropped by inner join: {miss}')
idx = {s: {r[0]: i for i, r in enumerate(h1[s])} for s in COINS}
C, O, H, L = {}, {}, {}, {}
for s in COINS:
    sel = [h1[s][idx[s][t]] for t in common]
    _, O[s], H[s], L[s], C[s] = arrays(sel)
N = len(common)
print(f'aligned N={N}  {common[0]} -> {common[-1]}')
SPLIT = int(N * 0.7)
print(f'split idx {SPLIT} = {common[SPLIT]} UTC')
# 1h close-to-close returns and body returns
ret = {s: (C[s][1:] - C[s][:-1]) / C[s][:-1] for s in COINS}   # ret[i] = return of candle i+1 vs i
body = {s: (C[s] - O[s]) / O[s] for s in COINS}
absbody = {s: np.abs(body[s]) for s in COINS}
for s in COINS:
    print(f'{s}: median |1h body| {np.median(absbody[s])*100:.3f}%  p90 {np.percentile(absbody[s],90)*100:.3f}%')

def rate_str(p, n):
    return f'{p*100:.1f}% (n={n}, SE {se(p,n)*100:.1f}pp)' if n else 'n=0'

# =====================================================================
# TEST 2 — Lead-lag: lag-1 cross-correlation of 1h returns, 6 ordered pairs
# =====================================================================
print('\n===== COMBO TEST 2 — LEAD-LAG (1h returns) =====')
print('Definition: 1h close-to-close returns, aligned timestamps. Lag-1 cross-corr'
      ' r(X_t, Y_{t+1}) for each ordered pair X->Y; also contemporaneous corr r(X_t,Y_t).')
print('Conditional: after |X 1h body move| >= 2%, hit = Y next-1h close-to-close'
      ' return in the same direction as X move. Base: unconditional P(Y next-1h up).')
for x in COINS:
    for y in COINS:
        if x == y:
            continue
        # lag-1: X return at t (ret index i) vs Y return at t+1 (ret index i+1)
        rx = ret[x][:-1]; ry = ret[y][1:]
        cc = float(np.corrcoef(rx, ry)[0, 1])
        c0 = float(np.corrcoef(ret[x], ret[y])[0, 1])
        # reverse lag for reference is the other ordered pair; also lag-2
        rx2 = ret[x][:-2]; ry2 = ret[y][2:]
        cc2 = float(np.corrcoef(rx2, ry2)[0, 1])
        print(f'{x}->{y}: lag-1 cross-corr {cc:+.3f} | lag-2 {cc2:+.3f} | contemporaneous {c0:+.3f}')
print('\nConditional after |X 1h body| >= 2% (n, hit rate, base = unconditional P(Y up next 1h)):')
for x in COINS:
    for y in COINS:
        if x == y:
            continue
        # body move of candle i (index i in 1h arrays); next-1h return = ret[i] (C[i+1] vs C[i])
        big = np.abs(body[x]) >= 0.02
        sel = np.where(big[:-1])[0]  # need a next candle
        dirs = np.sign(body[x][sel])
        nxt = ret[y][sel]
        hits = (np.sign(nxt) == dirs)
        # split
        (r1, n1), (r2, n2) = split_rate(hits, sel, SPLIT)
        base_up = float(np.mean(ret[y] > 0))
        print(f'{x}->{y}: n={len(sel)} hit={rate_str(float(np.mean(hits)), len(sel))} '
              f'| base P({y} up next 1h)={base_up*100:.1f}% | split first70 {r1*100:.1f}% (n={n1}) last30 {r2*100:.1f}% (n={n2})')
# also the >=3% version (expected small n)
print('\nSame conditional at |X 1h body| >= 3% (expect n<100 -> inconclusive):')
for x in COINS:
    for y in COINS:
        if x == y:
            continue
        big = np.abs(body[x]) >= 0.03
        sel = np.where(big[:-1])[0]
        if len(sel) == 0:
            print(f'{x}->{y}: n=0'); continue
        hits = (np.sign(ret[y][sel]) == np.sign(body[x][sel]))
        print(f'{x}->{y}: n={len(sel)} hit={float(np.mean(hits))*100:.1f}%')

# =====================================================================
# TEST 3 — Breakout follow-through: BTC 20-period 1h breakout, ETH/BNB follow?
# =====================================================================
print('\n===== COMBO TEST 3 — BREAKOUT FOLLOW-THROUGH =====')
print('Definition: BTC momentum entry as BTC test 4 — 1h close above prior 20-period'
      ' high (long) / below prior 20-period low (short). Follow = ETH/BNB'
      ' close-to-close return in the same direction over the next 1h / next 3h'
      ' (sign match; zero return counts as miss). Base: (a) unconditional'
      ' same-direction rate of the follower vs a random BTC-breakout direction'
      ' (= P(follower up) if long, P(follower down) if short, averaged);'
      ' (b) contemporaneous sign agreement of the pair over all hours.')
for src in COINS:
    sig = []  # (i, dir)
    for i in range(20, N - 3):
        hi20 = H[src][i - 20:i].max(); lo20 = L[src][i - 20:i].min()
        if C[src][i] > hi20:
            sig.append((i, 1))
        elif C[src][i] < lo20:
            sig.append((i, -1))
    print(f'\n{src} breakout signals: n={len(sig)} (long {sum(1 for _,d in sig if d==1)}, short {sum(1 for _,d in sig if d==-1)})')
    for fol in COINS:
        if fol == src:
            continue
        for horizon, lab in ((1, 'next 1h'), (3, 'next 3h')):
            idxs = np.array([i for i, _ in sig if i + horizon < N])
            dirs = np.array([d for i, d in sig if i + horizon < N])
            fwd = (C[fol][idxs + horizon] - C[fol][idxs]) / C[fol][idxs]
            hits = (np.sign(fwd) == dirs)
            (r1, n1), (r2, n2) = split_rate(hits, idxs, SPLIT)
            # base (a): unconditional direction rate matched to signal mix
            p_up = float(np.mean((C[fol][1:] - C[fol][:-1]) / C[fol][:-1] > 0))
            n_long = int((dirs == 1).sum()); n_short = int((dirs == -1).sum())
            base_a = (n_long * p_up + n_short * (1 - p_up)) / len(dirs)
            # base (b): contemporaneous sign agreement over all hours
            base_b = float(np.mean(np.sign(ret[src]) == np.sign(ret[fol])))
            print(f'  {src}->{fol} {lab}: hit={rate_str(float(np.mean(hits)), len(hits))} '
                  f'| base(a) unconditional-dir {base_a*100:.1f}% | base(b) contemporaneous sign-agree {base_b*100:.1f}% '
                  f'| split {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')

# =====================================================================
# TEST 4 — Relative-strength momentum (24h)
# =====================================================================
print('\n===== COMBO TEST 4 — RELATIVE-STRENGTH MOMENTUM (24h) =====')
print('Definition: non-overlapping WIB calendar days from 1h closes (day open ='
      ' first 1h open of the WIB day, close = last 1h close). Prior-24h relative'
      ' return = alt 24h return minus BTC 24h return. Hit = the outperformer over'
      ' the prior 24h keeps outperforming over the next 24h (same sign of the'
      ' relative return). Base: 50% (sign persistence of an uncorrelated pair).'
      ' Also mean next-24h relative return, and the same test with a 24h-return'
      ' difference threshold of |rel| >= 1%.')
# build WIB days
day_id = np.array([(t + timedelta(hours=7)).date().toordinal() for t in common])
days = []
for d in sorted(set(day_id)):
    ii = np.where(day_id == d)[0]
    if len(ii) < 20:
        continue
    days.append((d, ii[0], ii[-1]))
print(f'WIB days with >=20 1h candles: {len(days)}')
dret = {}
for s in COINS:
    dret[s] = np.array([(C[s][j] - O[s][i]) / O[s][i] for _, i, j in days])
for alt in ('ETH', 'BNB'):
    rel = dret[alt] - dret['BTC']
    prior = rel[:-1]; nxt = rel[1:]
    hits = (np.sign(nxt) == np.sign(prior)) & (prior != 0)
    (r1, n1), (r2, n2) = split_rate(hits, np.arange(len(hits)), int(len(hits) * 0.7))
    print(f'{alt} vs BTC: n={len(hits)} persist={rate_str(float(np.mean(hits)), len(hits))} '
          f'| base 50.0% | mean next-24h rel return {np.mean(nxt)*100:+.3f}% '
          f'(after prior-outperf {np.mean(nxt[prior>0])*100:+.3f}%, after prior-underperf {np.mean(nxt[prior<0])*100:+.3f}%) '
          f'| split {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')
    # thresholded version |prior rel| >= 1%
    m = np.abs(prior) >= 0.01
    h2 = hits[m]
    print(f'  |prior rel|>=1%: n={len(h2)} persist={float(np.mean(h2))*100:.1f}% '
          f'| mean next-24h rel {np.mean(nxt[m])*100:+.3f}%')
    # correlation of consecutive relative returns
    print(f'  corr(prior rel, next rel) = {float(np.corrcoef(prior, nxt)[0,1]):+.3f}')

# =====================================================================
# TEST 6 — Cross-asset vol spillover
# =====================================================================
print('\n===== COMBO TEST 6 — CROSS-ASSET VOL SPILLOVER =====')
print('Definition: source top-decile |1h body| hour (own p90 threshold); target'
      ' next-hour |1h body| above the TARGET coin\'s own median. Base 50% by'
      ' construction. n = number of source top-decile hours with a next hour.')
for x in COINS:
    p90 = np.percentile(absbody[x], 90)
    med_x = np.median(absbody[x])
    for y in COINS:
        if x == y:
            continue
        top = absbody[x][:-1] >= p90
        sel = np.where(top)[0]
        hits = absbody[y][sel + 1] > np.median(absbody[y])
        (r1, n1), (r2, n2) = split_rate(hits, sel, SPLIT)
        print(f'{x}->{y}: n={len(sel)} next-hour above {y} median={rate_str(float(np.mean(hits)), len(hits))} '
              f'| base 50.0% | split {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')
print('Own-coin reference (same definition, BTC test 7): BTC 70.4%, ETH 68.5%, BNB 71.5%.')

# =====================================================================
# TEST 7 — Rolling correlation regime
# =====================================================================
print('\n===== COMBO TEST 7 — ROLLING CORRELATION REGIME =====')
print('Definition: 24h rolling correlation of 1h close-to-close returns (trailing'
      ' 24 returns, step 1h). Regime at hour t from corr ending at t. Outcomes'
      ' over the NEXT 24h: (a) same-direction rate = sign agreement of the pair\'s'
      ' next-24h close-to-close returns; (b) average |next-24h return| per coin'
      ' (magnitude). High corr >0.8, low corr <0.5. Base: same stats computed on'
      ' ALL hours regardless of regime.')
for a, b in (('BTC', 'ETH'), ('BTC', 'BNB')):
    ra, rb = ret[a], ret[b]
    # rolling corr over trailing 24 returns, aligned so corr[i] uses ret[i-23..i]
    w = 24
    cs = np.full(len(ra), np.nan)
    for i in range(w - 1, len(ra)):
        cs[i] = np.corrcoef(ra[i - w + 1:i + 1], rb[i - w + 1:i + 1])[0, 1]
    valid = ~np.isnan(cs)
    print(f'\n{a}-{b}: rolling 24h corr of 1h returns: median {np.nanmedian(cs):.3f}, '
          f'mean {np.nanmean(cs):.3f}, share >0.8: {np.mean(cs[valid] > 0.8)*100:.1f}%, '
          f'share <0.5: {np.mean(cs[valid] < 0.5)*100:.1f}%')
    # next-24h returns: C[i+24] vs C[i] — ret index mapping: next-24h return ending
    # at candle i+24 uses closes C[i] and C[i+24]; define on 1h index i (close of candle i)
    for lab, mask in (('HIGH corr >0.8', cs > 0.8), ('LOW corr <0.5', cs < 0.5),
                      ('ALL (base)', valid)):
        # cs[i] covers returns of candles up to i+1, so the next-24h window starts
        # at close of candle i+1 (no overlap with the regime window).
        ii = np.where(mask & (np.arange(len(cs)) + 25 < N))[0]
        na = (C[a][ii + 25] - C[a][ii + 1]) / C[a][ii + 1]
        nb = (C[b][ii + 25] - C[b][ii + 1]) / C[b][ii + 1]
        agree = (np.sign(na) == np.sign(nb))
        mag = (np.abs(na).mean() + np.abs(nb).mean()) / 2
        (r1, n1), (r2, n2) = split_rate(agree, ii, SPLIT)
        print(f'  {lab}: n={len(ii)} same-direction next-24h={rate_str(float(np.mean(agree)), len(ii))} '
              f'| mean |next-24h return| {mag*100:.2f}% (per coin {np.abs(na).mean()*100:.2f}% / {np.abs(nb).mean()*100:.2f}%) '
              f'| split same-dir {r1*100:.1f}% (n={n1}) / {r2*100:.1f}% (n={n2})')

# =====================================================================
# TEST 8 — Alt lag on big BTC moves (15m resolution of the follow move)
# =====================================================================
print('\n===== COMBO TEST 8 — ALT LAG ON BIG MOVES =====')
print('Definition: BTC 1h body move >= 3% (as specified; expected n<100,'
      ' inconclusive) and >= 2% sensitivity (powered). For each event, look at'
      ' the next 2h (8 x 15m candles) of the alt coin; lag = number of 15m'
      ' candles until the alt\'s LARGEST same-direction 15m body move in that'
      ' window (lag 1 = first 15m candle after the BTC hour close). Report'
      ' median lag, % within 1/2/4 candles. Base: if the largest move were'
      ' uniform over the 8 candles, median lag 4.5, % within 1/2/4 = 12.5/25/50%.')
m15 = {}
for s in COINS:
    rows = load(s, '15m')
    print(f'{s} 15m: {len(rows)}  {rows[0][0]} -> {rows[-1][0]}')
    m15[s] = rows
ts15_sets = [set(r[0] for r in m15[s]) for s in COINS]
common15 = sorted(set.intersection(*ts15_sets))
print(f'common 15m timestamps: {len(common15)}')
idx15 = {s: {r[0]: i for i, r in enumerate(m15[s])} for s in COINS}
C15, O15 = {}, {}
for s in COINS:
    sel = [m15[s][idx15[s][t]] for t in common15]
    _, O15[s], _, _, C15[s] = arrays(sel)
N15 = len(common15)
# map each 1h close time (common[i] + 1h) to a 15m index: the 15m candle opening
# at that time is the first candle of the next hour.
t15_list = common15
pos15 = {t: i for i, t in enumerate(t15_list)}
for thr in (0.03, 0.02):
    for alt in ('ETH', 'BNB'):
        lags = []
        for i in range(20, N - 1):
            if abs(body['BTC'][i]) < thr:
                continue
            close_t = common[i] + timedelta(hours=1)
            j0 = pos15.get(close_t)
            if j0 is None or j0 + 8 > N15:
                continue
            d = 1 if body['BTC'][i] > 0 else -1
            moves = (C15[alt][j0:j0 + 8] - O15[alt][j0:j0 + 8]) / O15[alt][j0:j0 + 8]
            signed = moves * d
            lag = int(np.argmax(signed)) + 1  # 1..8
            lags.append(lag)
        lags = np.array(lags)
        if len(lags):
            print(f'BTC>={thr*100:.0f}% -> {alt}: n={len(lags)} median lag {np.median(lags):.0f} '
                  f'| within 1 candle {(lags<=1).mean()*100:.1f}% | within 2 {(lags<=2).mean()*100:.1f}% '
                  f'| within 4 {(lags<=4).mean()*100:.1f}% | mean lag {lags.mean():.2f} '
                  f'| base (uniform over 8): median 4.5, within 1/2/4 = 12.5/25.0/50.0%')
        else:
            print(f'BTC>={thr*100:.0f}% -> {alt}: n=0')

# =====================================================================
# TEST 9 — Pooled volatility clustering
# =====================================================================
print('\n===== COMBO TEST 9 — POOLED VOLATILITY CLUSTERING =====')
print('Definition: pool the three coins\' top-decile |1h body| hours (each coin\'s'
      ' own p90, own median). Same two statistics as BTC test 7: (a) next hour'
      ' above own median; (b) high-vol 24h (top quartile of rolling 24h summed'
      ' |1h body|) -> next 24h also top-quartile. Base: 50% / 25%.')
# (a) pooled hourly
all_hits = []
all_idx = []
for s in COINS:
    p90 = np.percentile(absbody[s], 90)
    med = np.median(absbody[s])
    top = absbody[s][:-1] >= p90
    sel = np.where(top)[0]
    hits = absbody[s][sel + 1] > med
    all_hits.append(hits); all_idx.append(sel)
    print(f'  {s} alone: n={len(sel)} next-hour above median {float(np.mean(hits))*100:.1f}%')
ah = np.concatenate(all_hits)
print(f'POOLED (a): n={len(ah)} next-hour above own median {float(np.mean(ah))*100:.1f}% '
      f'(SE {se(float(np.mean(ah)), len(ah))*100:.1f}pp) | base 50.0%')
# split on pooled events (use the max of per-coin split positions — approximate by
# time: event index < SPLIT per coin)
first = np.concatenate([h[i < SPLIT] for h, ii in zip(all_hits, all_idx) for i in [ii]]) if False else None
f_hits = np.concatenate([h[ii < SPLIT] for h, ii in zip(all_hits, all_idx)])
l_hits = np.concatenate([h[ii >= SPLIT] for h, ii in zip(all_hits, all_idx)])
print(f'  split first70 {float(np.mean(f_hits))*100:.1f}% (n={len(f_hits)}) / last30 {float(np.mean(l_hits))*100:.1f}% (n={len(l_hits)})')
# (b) pooled 24h
w_hits = []
for s in COINS:
    w = np.convolve(absbody[s], np.ones(24), mode='valid')
    q75 = np.percentile(w, 75)
    is_high = w >= q75
    n_pairs = len(w) - 24
    hi = is_high[:n_pairs]; nxt = is_high[24:24 + n_pairs]
    n_hi = int(hi.sum()); n_hn = int((hi & nxt).sum())
    w_hits.append((hi, nxt))
    print(f'  {s} alone: n_high={n_hi} next-24h also top-quartile {n_hn/n_hi*100:.1f}% | mean next sum after high {w[24:24+n_pairs][hi].mean()*100:.2f}% vs non-high {w[24:24+n_pairs][~hi].mean()*100:.2f}%')
hi_all = np.concatenate([h for h, _ in w_hits])
nx_all = np.concatenate([n for _, n in w_hits])
print(f'POOLED (b): n_high={int(hi_all.sum())} next-24h also top-quartile '
      f'{int((hi_all & nx_all).sum())/int(hi_all.sum())*100:.1f}% | base 25.0%')
# non-overlapping-block robustness, pooled
for s in COINS:
    nb = N // 24
    blocks = absbody[s][:nb * 24].reshape(nb, 24).sum(axis=1)
    bq75 = np.percentile(blocks, 75)
    bhi = blocks >= bq75
    print(f'  {s} blocks: {nb} blocks, next-block also high {int((bhi[:-1] & bhi[1:]).sum())}/{int(bhi[:-1].sum())} = {float((bhi[:-1] & bhi[1:]).mean() / bhi[:-1].mean() if False else (bhi[:-1] & bhi[1:]).sum()/bhi[:-1].sum())*100:.1f}%')
print('\nDONE combo_1h')
