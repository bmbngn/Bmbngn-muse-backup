"""Phase 8 worker B — fetch Gate funding history + spot/futures daily candles.
Same curl-first transport as gate_scan.py fetch(). Public endpoints only.
Funding: GET /futures/usdt/funding_rate?contract=X&limit=100&from=A&to=B
  - No from/to: server caps at 90 records (~30d). With from/to: 100/chunk.
  - from must be within 180 days of now (server enforces the wall).
Candles: spot /spot/candlesticks?currency_pair=X&interval=1d&limit=200
         fut  /futures/usdt/candlesticks?contract=X&interval=1d&limit=200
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
FLOOR = 1780272000  # 2026-06-01 00:00 UTC (180-day wall is ~2026-05-31)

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

def fetch_funding(contract):
    """Walk back in ~30d chunks. Returns list of {t:int, r:float} ascending."""
    recs = {}
    to = NOW
    while True:
        frm = max(to - 30*86400, FLOOR)
        url = f"{BASE}/futures/usdt/funding_rate?contract={contract}&limit=100&from={frm}&to={to}"
        try:
            d = fetch_json(url)
        except Exception as e:
            print(f"  {contract} chunk from={frm} to={to} FAILED: {e}")
            break
        if isinstance(d, dict):
            print(f"  {contract} chunk ERROR: {d}")
            break
        if not d:
            break
        for x in d:
            recs[int(x["t"])] = float(x["r"])
        oldest = min(int(x["t"]) for x in d)
        print(f"  {contract}: chunk got {len(d)}, oldest {datetime.fromtimestamp(oldest, timezone.utc).date()}")
        if frm <= FLOOR:
            break
        to = oldest - 1
        time.sleep(0.3)
    return [{"t": t, "r": recs[t]} for t in sorted(recs)]

def main():
    summary = {}
    for c in COINS:
        print(f"== {c} ==")
        fund = fetch_funding(c)
        with open(f"{OUT}/funding_{c}.json","w") as f:
            json.dump(fund, f)
        # candles
        try:
            spot = fetch_json(f"{BASE}/spot/candlesticks?currency_pair={c}&interval=1d&limit=200")
            with open(f"{OUT}/spot_{c}.json","w") as f: json.dump(spot, f)
        except Exception as e:
            spot = None; print(f"  {c} SPOT FAILED: {e}")
        time.sleep(0.3)
        try:
            fut = fetch_json(f"{BASE}/futures/usdt/candlesticks?contract={c}&interval=1d&limit=200")
            with open(f"{OUT}/fut_{c}.json","w") as f: json.dump(fut, f)
        except Exception as e:
            fut = None; print(f"  {c} FUT FAILED: {e}")
        time.sleep(0.3)
        if fund:
            first = datetime.fromtimestamp(fund[0]["t"], timezone.utc)
            last = datetime.fromtimestamp(fund[-1]["t"], timezone.utc)
            summary[c] = {"n": len(fund), "first": str(first), "last": str(last),
                          "spot_n": len(spot) if spot else 0, "fut_n": len(fut) if fut else 0}
            print(f"  -> {len(fund)} settlements {first.date()} .. {last.date()} | spot {len(spot) if spot else 0} fut {len(fut) if fut else 0}")
        else:
            summary[c] = {"n": 0}
            print(f"  -> NO FUNDING DATA")
    with open(f"{OUT}/worker-basis-fetch-summary.json","w") as f:
        json.dump(summary, f, indent=2)
    print("DONE", sum(1 for v in summary.values() if v["n"] > 0), "coins with funding")

if __name__ == "__main__":
    main()
