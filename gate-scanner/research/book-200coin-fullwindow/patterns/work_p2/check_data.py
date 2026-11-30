"""P2 data check: direct-load 4h (native) + 12h (resampled zips) for the 200
full-coverage coins from the two roots; report counts, first/last, gaps."""
import os, glob, zipfile, json
import numpy as np
from datetime import datetime, timezone

OLD='/home/hatch/workspace/gate-scanner/research/data'
NEW='/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/data'
WS=int(datetime(2024,3,1,tzinfo=timezone.utc).timestamp()*1000)
WE=int(datetime(2026,11,28,tzinfo=timezone.utc).timestamp()*1000)

def load(root, coin, tf):
    rows={}
    d=os.path.join(root, f"{coin.lower()}_klines{tf}")
    for zp in sorted(glob.glob(os.path.join(d,'*.zip'))):
        with zipfile.ZipFile(zp) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p=line.decode().strip().split(',')
                    if len(p)<6: continue
                    t=int(float(p[0]))
                    if t>=10**14: t//=1000
                    rows[t]=(float(p[1]),float(p[2]),float(p[3]),float(p[4]),float(p[5]))
    ts=np.array(sorted(rows),dtype=np.int64)
    arr=np.array([rows[t] for t in ts],dtype=np.float64)
    return ts,arr

old124="1INCH AAVE ALGO AR ARB ATM AXS BAT BNB BONK BTC CAKE CHZ COMP CRV DASH DCR DODO DUSK ENJ ENS ETH FET FIL FLOKI GMX GNO GRT HOT ICP IMX INJ JST JUP LINK LPT LUNC MANA NEO OP PENDLE PEPE POLYX PORTAL PYTH QNT RIF RSR SAND SFP SHIB SNX SOL STRK SUI SUN SUSHI SYN THETA TRX TWT UNI VET WIN WLD XVS ZEC ZRX XRP DOGE ADA XLM BCH NEAR LTC AVAX HBAR DOT ETC RAY ATOM NEXO STX APT PROM REQ OG AVA BNT CVX ASR BTTC YFI MAGIC DIA ZEN BEAMX XVG GALA APE MAV AMP JASMY ID GTC GMT C98 ONE AXL TLM LDO ANKR SLP CVC SUPER XEC CFX IOTA XTZ RUNE GLM SEI JTO TIA".split()
sel=json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/fullwindow-76.json'))['selected']
new76=[x['symbol'] for x in sel]
coins=[(c,OLD) for c in old124]+[(c,NEW) for c in new76]
print('coins:',len(coins))
out={}
for tf,step in (('4h',4*3600_000),('12h',12*3600_000)):
    bad=[]
    for coin,root in coins:
        t,a=load(root,coin,tf)
        m=(t>=WS)&(t<WE)
        t2=t[m]
        n=len(t2)
        first=datetime.fromtimestamp(t2[0]//1000,tz=timezone.utc).strftime('%Y-%m-%d %H:%M') if n else None
        last=datetime.fromtimestamp(t2[-1]//1000,tz=timezone.utc).strftime('%Y-%m-%d %H:%M') if n else None
        nonstep=int(np.sum(np.diff(t2)!=step)) if n>1 else 0
        out.setdefault(tf,{})[coin]={'n':n,'first':first,'last':last,'nonstep':nonstep,
                                     'raw_n':len(t),'raw_first':datetime.fromtimestamp(t[0]//1000,tz=timezone.utc).strftime('%Y-%m-%d %H:%M')}
        if n != (6012 if tf=='4h' else 2004) or nonstep>0:
            bad.append((coin,n,first,last,nonstep))
    print(tf,'total bars:',sum(v['n'] for v in out[tf].values()))
    print(tf,'anomalies (n!=expected or nonstep>0):',bad)
json.dump(out,open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns/work_p2/data_check.json','w'),indent=1)
# compare vs book 12h resampled counts for the 124 (book worker resampled from 1h)
book=json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-1000day/patterns/results_12h.json'))
bpc=book['bars_per_coin']
diffs=[(c,out['12h'][c]['n'],bpc.get(c)) for c,_ in coins if c in bpc and out['12h'][c]['n']!=bpc[c]]
print('12h direct-vs-book-resampled count diffs (124 overlap):',diffs)
book4=json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-1000day/patterns/results_4h.json'))
bpc4=book4['bars_per_coin']
diffs4=[(c,out['4h'][c]['n'],bpc4.get(c)) for c,_ in coins if c in bpc4 and out['4h'][c]['n']!=bpc4[c]]
print('4h direct-vs-book count diffs:',diffs4)
print('book 12h bars BTC:',bpc.get('BTC'),' book 4h bars BTC:',bpc4.get('BTC'))
