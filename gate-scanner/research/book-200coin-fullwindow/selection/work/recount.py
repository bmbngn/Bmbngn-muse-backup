import json, os, zipfile, io, datetime
base='/home/hatch/workspace/gate-scanner/research/data'
ex=json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-1000day/universe/existing-100.json'))
new=json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-1000day/universe/universe-100new.json'))
uni=sorted(set(ex)|{c['symbol'] for c in new})
def norm(ts):
    ts=int(ts)
    if ts>=10**14: ts//=1000
    return datetime.datetime.utcfromtimestamp(ts/1000)
out={}
for sym in uni:
    d=os.path.join(base, sym.lower()+'_klines15')
    files=sorted(f for f in os.listdir(d) if f.endswith('.zip'))
    first=None; last=None
    with zipfile.ZipFile(os.path.join(d, files[0])) as z:
        name=z.namelist()[0]
        lines=z.read(name).decode().strip().split('\n')
        first=norm(lines[0].split(',')[0])
    with zipfile.ZipFile(os.path.join(d, files[-1])) as z:
        name=z.namelist()[0]
        lines=z.read(name).decode().strip().split('\n')
        last=norm(lines[-1].split(',')[0])
    out[sym]={'first_bar': first.strftime('%Y-%m-%d %H:%M'), 'last_bar': last.strftime('%Y-%m-%d %H:%M'),
              'first_file': files[0], 'last_file': files[-1], 'nfiles': len(files)}
full=[s for s,v in out.items() if v['first_bar']<='2024-03-03 23:59' and v['last_bar']>='2026-11-27 00:00']
partial=[s for s in out if s not in full]
print('total', len(out), 'full', len(full), 'partial', len(partial))
print('FULL:', full)
print('PARTIAL:', partial)
json.dump({'full': sorted(full), 'partial': sorted(partial), 'detail': out}, open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/work/recount-200.json','w'), indent=1)
