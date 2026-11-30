import json, os, datetime, glob
out, bad = {}, []
for f in sorted(glob.glob('cat2_raw/*.json')):
    sym = os.path.basename(f)[:-5]
    try:
        bars = json.load(open(f))
    except Exception as e:
        bad.append((sym, f'unparseable: {e}')); continue
    if isinstance(bars, dict):  # error payload
        bad.append((sym, str(bars)[:120])); continue
    if not bars:
        out[sym] = {"bars": 0, "first_date": None, "first_close": None, "last_date": None, "last_close": None, "ret": None}
        continue
    fd = datetime.datetime.fromtimestamp(bars[0][0] / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")
    ld = datetime.datetime.fromtimestamp(bars[-1][0] / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")
    fc, lc = float(bars[0][4]), float(bars[-1][4])
    out[sym] = {"bars": len(bars), "first_date": fd, "first_close": fc, "last_date": ld, "last_close": lc,
                "ret": (lc / fc - 1.0) if fc else None}
json.dump(out, open('cat2_returns.json', 'w'), indent=1)
print("computed:", len(out), "bad:", bad)
