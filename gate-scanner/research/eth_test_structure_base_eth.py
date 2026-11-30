"""ETH-matched distance base for tests 1 & 2.
Same race_decided method as test_structure_base2.py, but with ETH's own
measured medians instead of BTC's:
  OB median break distance (entry close -> far edge) = 1.162%
  OB median zone width = 1.42%
  FVG median gap width = 0.099%; FVG median break distance = 0.102%
"""
import csv, io, zipfile, glob, os
from datetime import datetime, timezone
import numpy as np

candles = []
START = datetime(2024, 9, 16, tzinfo=timezone.utc)
for fn in sorted(glob.glob(os.path.expanduser('~/workspace/gate-scanner/research/data/eth_klines15/*.zip'))):
    z = zipfile.ZipFile(fn)
    for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if len(rec) < 8 or not rec[0].isdigit():
            continue
        ts = int(rec[0])
        ts = ts / 1000 if ts < 10**14 else ts / 10**6
        t = datetime.fromtimestamp(ts, timezone.utc)
        if t < START:
            continue
        candles.append((t, float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])))
candles.sort()
N = len(candles)
H = np.array([c[2] for c in candles])
L = np.array([c[3] for c in candles])
C = np.array([c[4] for c in candles])
print('N =', N)

def race_decided(tgt, adv):
    for direction in ('bull', 'bear'):
        w = l = ne = 0
        for k in range(0, N - 12, 12):
            ref = C[k]
            dec = None
            for m in range(k + 1, k + 13):
                if direction == 'bull':
                    if C[m] <= ref * (1 - adv):
                        dec = 'loss'; break
                    if H[m] >= ref * (1 + tgt):
                        dec = 'win'; break
                else:
                    if C[m] >= ref * (1 + adv):
                        dec = 'loss'; break
                    if L[m] <= ref * (1 - tgt):
                        dec = 'win'; break
            if dec == 'win': w += 1
            elif dec == 'loss': l += 1
            else: ne += 1
        print(f'  {direction}: win-among-decided {w / (w + l) * 100:.1f}% '
              f'(win={w} loss={l} neither={ne})')

for label, tgt, adv in (
        ('ETH OB-matched 0.5% vs 1.162% (median actual break dist)', 0.005, 0.01162),
        ('ETH OB-matched 0.5% vs 1.42% (median zone width)', 0.005, 0.0142),
        ('ETH OB 1.0% target vs 1.162%', 0.01, 0.01162),
        ('ETH FVG-matched 0.5% vs 0.102% (median break dist)', 0.005, 0.00102),
        ('ETH FVG-matched 0.5% vs 0.099% (median gap width)', 0.005, 0.00099),
        ('ETH FVG 1.0% target vs 0.102%', 0.01, 0.00102)):
    print(label)
    race_decided(tgt, adv)
