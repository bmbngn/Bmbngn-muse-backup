import json, time, urllib.request, datetime, os
from concurrent.futures import ThreadPoolExecutor, as_completed

bases = json.load(open('binance_trading_usdt_bases.json'))
START, END = 1709424000000, 1795737600000
URL = "https://data-api.binance.vision/api/v3/klines?symbol={s}USDT&interval=1d&startTime={a}&endTime={b}&limit=1000"
PARTIAL = 'cat2_returns_partial.json'
out = {}
if os.path.exists(PARTIAL):
    out = json.load(open(PARTIAL))
    print(f"resuming with {len(out)} already fetched", flush=True)
todo = [b for b in bases if b not in out]
print(f"todo: {len(todo)}", flush=True)

def fetch(b):
    sym = b + "USDT"
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL.format(s=sym, a=START, b=END), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                bars = json.load(r)
            break
        except Exception as e:
            last_err = str(e)
            time.sleep(3 * (attempt + 1))
    else:
        return b, {"bars": -1, "error": last_err}
    if not bars:
        return b, {"bars": 0, "first_date": None, "first_close": None, "last_date": None, "last_close": None, "ret": None}
    fd = datetime.datetime.fromtimestamp(bars[0][0] / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")
    ld = datetime.datetime.fromtimestamp(bars[-1][0] / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")
    fc, lc = float(bars[0][4]), float(bars[-1][4])
    return b, {"bars": len(bars), "first_date": fd, "first_close": fc, "last_date": ld, "last_close": lc,
               "ret": (lc / fc - 1.0) if fc else None}

t0 = time.time()
done = 0
with ThreadPoolExecutor(max_workers=6) as ex:
    futs = {ex.submit(fetch, b): b for b in todo}
    for fut in as_completed(futs):
        b, rec = fut.result()
        out[b] = rec
        done += 1
        if done % 25 == 0:
            print(f"{done}/{len(todo)} in {time.time()-t0:.0f}s err={rec.get('error')}", flush=True)
            json.dump(out, open(PARTIAL, 'w'))
json.dump(out, open('cat2_returns.json', 'w'), indent=1)
fails = {k: v for k, v in out.items() if v.get("bars", 0) == -1 or v.get("bars") == 0}
print("DONE", len(out), "fails/empty:", fails, flush=True)
