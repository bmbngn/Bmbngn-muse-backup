"""Follow-up controls for eth_test_structure.py: is the OB/FVG hold rate real,
or a mechanical artefact of zone width vs the 0.5% target?

Controls:
 (a) FLIPPED direction at the SAME entry candles/windows: evaluate each event
     as if it were the opposite kind (bull OB tested as bearish: bounce = -0.5%,
     far edge = zone high). If structure direction is meaningless, flipped
     hold ~= true hold; the width asymmetry is identical in both.
 (b) FIXED-BARRIER race base on random non-overlapping 3h windows, barriers
     matched to the median zone/gap width: bull +0.5% vs -W%, bear -0.5% vs +W%.
 (c) Entry position inside the zone (0=far edge, 1=near edge) — first close
     inside the zone should sit near the near edge, making the break distance
     ~ the full zone width while the bounce target is only 0.5%.
Also: 1.0% reach base rate.
"""
import csv, io, zipfile, glob, os, statistics
from datetime import datetime, timezone
import numpy as np
exec(open('/home/hatch/workspace/gate-scanner/research/eth_test_structure.py').read().split("# ================= TEST 1")[0].split("def outcome")[0])
# re-define outcome + summarise (they were cut off above)
def outcome(entry_idx, kind, lo, hi):
    ref = C[entry_idx]
    if kind == 'bull':
        tgt = ref * 1.005
        for m in range(entry_idx + 1, min(entry_idx + 13, N)):
            if C[m] < lo: return 'break'
            if H[m] >= tgt: return 'hold'
        return 'neither'
    tgt = ref * 0.995
    for m in range(entry_idx + 1, min(entry_idx + 13, N)):
        if C[m] > hi: return 'break'
        if L[m] <= tgt: return 'hold'
    return 'neither'

def rate(events):
    dec = [e for e in events if e['outcome'] in ('hold','break')]
    h = sum(1 for e in dec if e['outcome']=='hold')
    return (h/len(dec)*100 if dec else float('nan'), len(dec),
            sum(1 for e in events if e['outcome']=='neither'))

# rebuild 4h + OB events (same code path as main script, condensed)
four=[]; cur_block=None; cur=None
for i,(t,o,h,l,c) in enumerate(candles):
    block=t.replace(minute=0,second=0,microsecond=0,hour=(t.hour//4)*4)
    if cur is None or cur_block!=block:
        if cur is not None: four.append(cur)
        cur_block=block; cur=[i,o,h,l,c,t]
    else:
        cur[0]=i; cur[2]=max(cur[2],h); cur[3]=min(cur[3],l); cur[4]=c; cur[5]=t
if cur is not None: four.append(cur)
F4=len(four)
f_end=np.array([f[0] for f in four]); f_o=np.array([f[1] for f in four])
f_h=np.array([f[2] for f in four]); f_l=np.array([f[3] for f in four])
f_c=np.array([f[4] for f in four]); f_t=np.array([f[5].timestamp() for f in four])
bodies=np.abs(f_c-f_o)
cands=[]
for i in range(2,F4):
    med=statistics.median(bodies[max(0,i-20):i])
    if abs(f_c[i]-f_o[i])<1.2*med: continue
    if f_c[i]<f_l[i-1] and f_c[i-1]>f_o[i-1]: cands.append(('bear',f_l[i-1],f_h[i-1],i))
    elif f_c[i]>f_h[i-1] and f_c[i-1]<f_o[i-1]: cands.append(('bull',f_l[i-1],f_h[i-1],i))
ob_events=[]
for kind,lo,hi,fi in cands:
    start=f_end[fi]+1
    if start>=N-13: continue
    seg=C[start:]
    inside=np.argmax((seg>=lo)&(seg<=hi)) if np.any((seg>=lo)&(seg<=hi)) else -1
    thr=np.argmax(seg<lo) if kind=='bull' and np.any(seg<lo) else (np.argmax(seg>hi) if kind=='bear' and np.any(seg>hi) else -1)
    if inside==-1 or (thr!=-1 and thr<inside): continue
    eidx=start+inside
    if eidx>=N-12: continue
    ob_events.append(dict(kind=kind,entry_idx=int(eidx),outcome=outcome(int(eidx),kind,lo,hi),lo=lo,hi=hi,age_h=(T[eidx]-f_t[fi])/3600.0))

# FVG events (same as main script)
fvg_events=[]
for j in range(2,N):
    if L[j]>H[j-2]: kind,lo,hi='bull',H[j-2],L[j]
    elif H[j]<L[j-2]: kind,lo,hi='bear',H[j],L[j-2]
    else: continue
    start=j+1
    if start>=N-13: continue
    seg=C[start:]
    im=(seg>=lo)&(seg<=hi)
    tm=seg<lo if kind=='bull' else seg>hi
    if not np.any(im) and not np.any(tm): continue
    ii=int(np.argmax(im)) if np.any(im) else -1
    ti=int(np.argmax(tm)) if np.any(tm) else -1
    if np.any(tm) and (ii==-1 or ti<ii): continue
    eidx=start+ii
    if eidx>=N-12: continue
    fvg_events.append(dict(kind=kind,entry_idx=int(eidx),outcome=outcome(int(eidx),kind,lo,hi),lo=lo,hi=hi))

flip = {'bull':'bear','bear':'bull'}
print('=== (a) FLIPPED-direction control, same entries/windows ===')
for name, evs in (('OB', ob_events), ('FVG', fvg_events)):
    true_r = rate(evs)
    flipped=[dict(e, outcome=outcome(e['entry_idx'], flip[e['kind']], e['lo'], e['hi'])) for e in evs]
    fl_r = rate(flipped)
    print(f'{name}: TRUE hold {true_r[0]:.1f}% (n={true_r[1]}, neither={true_r[2]})  '
          f'FLIPPED hold {fl_r[0]:.1f}% (n={fl_r[1]}, neither={fl_r[2]})')

print('\n=== (c) entry position inside zone (0=far edge, 1=near edge) ===')
for name, evs in (('OB', ob_events), ('FVG', fvg_events)):
    pos=[]
    for e in evs:
        ref=C[e['entry_idx']]
        pos.append((ref-e['lo'])/(e['hi']-e['lo']) if e['hi']>e['lo'] else 0.5)
    # far_frac = entry close's distance from the FAR edge, as a fraction of zone
    # width (bull: far edge is lo, so (ref-lo)/width; bear: far edge is hi)
    far_frac = []
    for e, p in zip(evs, pos):
        far_frac.append(p if e['kind'] == 'bull' else 1 - p)
    print(f'{name}: median position-from-far-edge {statistics.median(pos):.2f}; '
          f'median distance-to-FAR-edge {statistics.median(far_frac):.2f} of zone width '
          f'(1.0 = entry at near edge, i.e. break needs the full zone width)')
    # distance to far edge (break distance) vs 0.5% target, in % of price
    d_far=[]
    for e in evs:
        ref=C[e['entry_idx']]
        d_far.append((ref-e['lo'])/ref*100 if e['kind']=='bull' else (e['hi']-ref)/ref*100)
    print(f'   median break distance (entry close to far edge): {statistics.median(d_far):.3f}% '
          f'vs bounce target 0.5%')

print('\n=== (b) FIXED-BARRIER race base, random non-overlapping 3h windows ===')
def race_base(tgt_pct, adv_pct, n_target=6407):
    # bull-style: reach +tgt before close drops -adv; bear-style mirrored
    up_w=up_n=dn_w=dn_n=0
    for k in range(0, N-12, 12):
        ref=C[k]
        for m in range(k+1,k+13):
            if H[m]>=ref*(1+tgt_pct) and C[m]<=ref*(1-adv_pct): break
            if H[m]>=ref*(1+tgt_pct): up_w+=1; break
            if C[m]<=ref*(1-adv_pct): break
        up_n+=1
        for m in range(k+1,k+13):
            if L[m]<=ref*(1-tgt_pct) and C[m]>=ref*(1+adv_pct): break
            if L[m]<=ref*(1-tgt_pct): dn_w+=1; break
            if C[m]>=ref*(1+adv_pct): break
        dn_n+=1
    return up_w/up_n*100, dn_w/dn_n*100, up_n
for label, tgt, adv in (('OB-matched (0.5% vs 0.95%)',0.005,0.0095),
                        ('FVG-matched (0.5% vs 0.067%)',0.005,0.00067),
                        ('symmetric (0.5% vs 0.5%)',0.005,0.005),
                        ('1.0% target vs 0.95% (OB)',0.01,0.0095)):
    u,d,n=race_base(tgt,adv)
    print(f'{label}: bull-style win {u:.1f}%  bear-style win {d:.1f}%  (n={n} windows)')

# plain 1% reach base
n1=u1=d1=0
for k in range(0,N-12,12):
    ref=C[k]; n1+=1
    if H[k+1:k+13].max()>=ref*1.01: u1+=1
    if L[k+1:k+13].min()<=ref*0.99: d1+=1
print(f'BASE reach 1.0% in 3h: +1.0% {u1/n1*100:.1f}%  -1.0% {d1/n1*100:.1f}% (n={n1})')
