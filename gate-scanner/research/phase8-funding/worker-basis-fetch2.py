"""Phase 8 worker B — independent re-fetch of Gate funding history.
Fixes the v1 chunking bug: a 30d chunk at limit=100 truncates 4h-interval
coins (180 settlements/30d > 100), silently dropping the oldest ~2 weeks.
Now: probe funding_interval per contract first, chunk so a chunk holds
<=75 settlements (25d for 8h coins, 12d for 4h coins). Saves to
worker-basis-funding_<COIN>.json (list of {t,r} ascending). Verifies
completeness: expected slot count + no timestamp gaps.
"""
import json, os, subprocess, time, urllib.request
from datetime import datetime, timezone

COINS = ["BTC_USDT","ETH_USDT","BNB_USDT","PEPE_USDT","SOL_USDT","LINK_USDT",
         "TAO_USDT","RENDER_USDT","FET_USDT","AXS_USDT","SAND_USDT","IMX_USDT",
         "ARB_USDT","OP_USDT","STRK_USDT","PENDLE_USDT","QNT_USDT","POLYX_USDT",
         "FIL_USDT","AR_USDT","THETA_USDT","UNI_USDT","AAVE_USDT","INJ_USDT"]
BASE = "https://api.gateio.ws/api/v4"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")
NOW = int(time.time())
FLOOR = 1780272000  # 2026-06-01 00:00 UTC

def fetch_json(url, timeout=30):
    try:
        out = subprocess.run(["curl","-sSf","--max-time",str(timeout),url],
                             capture_output=True, timeout=timeout+10)
        out.check_returncode()
        return json.loads(out.stdout.decode("utf-8"))
    except Exception:
        pass
    req = urllib.request.Request(url, headers={"Accept":"application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def fetch_funding(contract, interval):
    chunk_days = 25 if interval == 28800 else 12
    recs = {}
    to = NOW
    while True:
        frm = max(to - chunk_days*86400, FLOOR)
        url = f"{BASE}/futures/usdt/funding_rate?contract={contract}&limit=100&from={frm}&to={to}"
        d = fetch_json(url)
        if isinstance(d, dict):
            raise RuntimeError(f"{contract} chunk error: {d}")
        if not d:
            break
        for x in d:
            recs[int(x["t"])] = float(x["r"])
        oldest = min(int(x["t"]) for x in d)
        if frm <= FLOOR:
            break
        to = oldest - 1
        time.sleep(0.25)
    return [{"t": t, "r": recs[t]} for t in sorted(recs)]

def main():
    summary = {}
    for c in COINS:
        ctr = fetch_json(f"{BASE}/futures/usdt/contracts/{c}")
        interval = int(ctr.get("funding_interval", 28800))
        fund = fetch_funding(c, interval)
        with open(f"{OUT}/worker-basis-funding_{c}.json","w") as f:
            json.dump(fund, f)
        # completeness: slots from FLOOR 00:00 to last t, step=interval
        ts = [x["t"] for x in fund]
        gaps = [(a,b) for a,b in zip(ts, ts[1:]) if b-a > interval+120]
        exp_n = (ts[-1]-FLOOR)//interval + 1 if ts else 0
        first = datetime.fromtimestamp(ts[0], timezone.utc) if ts else None
        last = datetime.fromtimestamp(ts[-1], timezone.utc) if ts else None
        summary[c] = {"interval_h": interval//3600, "n": len(ts),
                      "expected_n": exp_n, "gaps": len(gaps),
                      "first": str(first), "last": str(last)}
        print(f"{c}: interval {interval//3600}h n={len(ts)} expected~{exp_n} gaps={len(gaps)} {first.date()}..{last.date() if last else ''}")
        time.sleep(0.25)
    with open(f"{OUT}/worker-basis-fetch-summary.json","w") as f:
        json.dump(summary, f, indent=2)
    print("DONE")

if __name__ == "__main__":
    main()
