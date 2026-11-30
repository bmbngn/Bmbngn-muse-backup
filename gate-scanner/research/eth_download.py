"""Download ETHUSDT 15m + 1h klines from data.binance.vision into durable storage.
Monthly zips 2024-09..2026-10, daily zips 2026-11-01..2026-11-25.
404s are noted and skipped."""
import os, urllib.request, urllib.error

BASE = os.path.expanduser('~/workspace/gate-scanner/research/data')
OUT = {'15m': os.path.join(BASE, 'eth_klines15'), '1h': os.path.join(BASE, 'eth_klines1h')}
for d in OUT.values():
    os.makedirs(d, exist_ok=True)

months = []
y, m = 2024, 9
while (y, m) <= (2026, 10):
    months.append(f'{y}-{m:02d}')
    m += 1
    if m == 13:
        y, m = y + 1, 1

missing = []
for tf, outdir in OUT.items():
    for ym in months:
        fn = f'ETHUSDT-{tf}-{ym}.zip'
        url = f'https://data.binance.vision/data/spot/monthly/klines/ETHUSDT/{tf}/{fn}'
        path = os.path.join(outdir, fn)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print(f'skip (exists) {fn}')
            continue
        try:
            urllib.request.urlretrieve(url, path)
            print(f'OK {fn} {os.path.getsize(path)} bytes')
        except urllib.error.HTTPError as e:
            missing.append((url, e.code))
            print(f'MISSING {fn} HTTP {e.code}')
            if os.path.exists(path):
                os.remove(path)
        except Exception as e:
            missing.append((url, repr(e)))
            print(f'ERROR {fn}: {e}')
    for day in range(1, 26):
        dd = f'2026-11-{day:02d}'
        fn = f'ETHUSDT-{tf}-{dd}.zip'
        url = f'https://data.binance.vision/data/spot/daily/klines/ETHUSDT/{tf}/{fn}'
        path = os.path.join(outdir, fn)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print(f'skip (exists) {fn}')
            continue
        try:
            urllib.request.urlretrieve(url, path)
            print(f'OK {fn} {os.path.getsize(path)} bytes')
        except urllib.error.HTTPError as e:
            missing.append((url, e.code))
            print(f'MISSING {fn} HTTP {e.code}')
            if os.path.exists(path):
                os.remove(path)
        except Exception as e:
            missing.append((url, repr(e)))
            print(f'ERROR {fn}: {e}')

print(f'\nDone. Missing/errored: {len(missing)}')
for u, c in missing:
    print(' ', u, c)
for tf, outdir in OUT.items():
    print(tf, len(os.listdir(outdir)), 'files')
