#!/usr/bin/env python3
"""Phase 8 worker A: fetch Gate.io funding-rate history for the 24-coin universe.

Endpoint (same as gate_scan.py): GET https://api.gateio.ws/api/v4/futures/usdt/funding_rate
Params: contract, limit, from, to (unix seconds).
Findings from probing:
 - No from/to: returns only the last 30 days (~90 settlements).
 - from/to window up to 180 days works in a single call (limit=1000).
 - from more than 180 days before to -> HTTP 400 {"label":"INVALID_PARAM_VALUE",
   "message":"from time exceeds 180-day limit"}  => the history wall is 180 days.
 - Timestamps are settlement times, mostly exactly 00:00/08:00/16:00 UTC,
   occasionally +1s.
Transport: curl first, urllib fallback (same pattern as fetch() in gate_scan.py).
"""
import json, subprocess, time, urllib.request, datetime, os, sys

BASE = "https://api.gateio.ws/api/v4/futures/usdt"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")

COINS = ["BTC_USDT","ETH_USDT","BNB_USDT","PEPE_USDT","SOL_USDT","LINK_USDT",
         "TAO_USDT","RENDER_USDT","FET_USDT","AXS_USDT","SAND_USDT","IMX_USDT",
         "ARB_USDT","OP_USDT","STRK_USDT","PENDLE_USDT","QNT_USDT","POLYX_USDT",
         "FIL_USDT","AR_USDT","THETA_USDT","UNI_USDT","AAVE_USDT","INJ_USDT"]

# Window: max 180 days ending at 2026-11-28 00:00 UTC (fetch run 2026-11-27 ~20:20 UTC).
TO = 1795824000          # 2026-11-28 00:00:00 UTC
FROM = TO - 180*86400    # 2026-06-01 00:00:00 UTC

def fetch_json(url, timeout=60):
    try:
        out = subprocess.run(["curl","-sS","--max-time",str(timeout),url],
                             capture_output=True, timeout=timeout+10)
        out.check_returncode()
        return json.loads(out.stdout.decode("utf-8"))
    except Exception as e:
        last = e
        for i in range(3):
            try:
                req = urllib.request.Request(url, headers={"Accept":"application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return json.load(r)
            except Exception as e2:
                last = e2
                time.sleep(1.5*(i+1))
        raise last

def main():
    os.makedirs(OUT, exist_ok=True)
    summary = {}
    for coin in COINS:
        url = f"{BASE}/funding_rate?contract={coin}&limit=1000&from={FROM}&to={TO}"
        try:
            data = fetch_json(url)
        except Exception as e:
            summary[coin] = {"status":"fetch_error","error":str(e)}
            print(f"{coin}: FETCH ERROR {e}", flush=True)
            continue
        if isinstance(data, dict):
            # API error object, e.g. {"label":"INVALID_CONTRACT","message":...}
            summary[coin] = {"status":"api_error","error":data}
            print(f"{coin}: API ERROR {data}", flush=True)
            with open(os.path.join(OUT, f"funding_{coin}.json"),"w") as fh:
                json.dump({"contract":coin,"from":FROM,"to":TO,
                           "fetched_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
                           "error":data,"settlements":[]}, fh, indent=2)
            continue
        recs = sorted(data, key=lambda x: x["t"])
        rows = [{"t": int(x["t"]),
                 "utc": datetime.datetime.fromtimestamp(int(x["t"]), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "r": float(x["r"])} for x in recs]
        payload = {"contract": coin, "from": FROM, "to": TO,
                   "from_utc": datetime.datetime.fromtimestamp(FROM, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "to_utc": datetime.datetime.fromtimestamp(TO, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   "endpoint": "/api/v4/futures/usdt/funding_rate",
                   "n_settlements": len(rows),
                   "settlements": rows}
        with open(os.path.join(OUT, f"funding_{coin}.json"),"w") as fh:
            json.dump(payload, fh, indent=2)
        summary[coin] = {"status":"ok","n":len(rows),
                         "first":rows[0]["utc"] if rows else None,
                         "last":rows[-1]["utc"] if rows else None}
        print(f"{coin}: ok n={len(rows)} {summary[coin]['first']} .. {summary[coin]['last']}", flush=True)
        time.sleep(0.3)
    with open(os.path.join(OUT,"fetch_summary.json"),"w") as fh:
        json.dump({"from":FROM,"to":TO,"coins":summary}, fh, indent=2)
    print("DONE")

if __name__ == "__main__":
    main()
