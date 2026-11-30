#!/usr/bin/env python3
"""Worker A3 (N-d): fetch Gate funding history for the 76 NEW coins.
Same endpoint/method as Phase 8 worker A: GET /api/v4/futures/usdt/funding_rate
Window: 179 days ending 2026-11-28 00:00 UTC (the 180-day wall has moved since
Phase 8; FROM=2026-06-01 is now rejected). One call per coin, limit=1000.
Old 24 coins are NOT re-fetched here; Phase 8 files are reused (see main script).
"""
import json, subprocess, time, datetime, os, sys

BASE = "https://api.gateio.ws/api/v4/futures/usdt"
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin/funding100")
os.makedirs(OUT, exist_ok=True)

OLD24 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
COINS100 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
NEW76 = [c for c in COINS100 if c not in OLD24]
assert len(NEW76) == 76, len(NEW76)

TO = 1795824000            # 2026-11-28 00:00:00 UTC
FROM = TO - 179*86400      # 2026-06-02 00:00:00 UTC

ALIASES = {"1MBABYDOGE": ["BABYDOGE_USDT"]}

def fetch_json(url, timeout=60):
    out = subprocess.run(["curl","-sS","--max-time",str(timeout),url],
                         capture_output=True, timeout=timeout+10)
    out.check_returncode()
    return json.loads(out.stdout.decode("utf-8"))

def fetch_coin(coin):
    contracts = [f"{coin}_USDT"] + ALIASES.get(coin, [])
    for contract in contracts:
        url = f"{BASE}/funding_rate?contract={contract}&limit=1000&from={FROM}&to={TO}"
        try:
            data = fetch_json(url)
        except Exception as e:
            return {"status":"fetch_error","error":str(e),"contract_tried":contract}
        if isinstance(data, dict):
            if data.get("label") == "INVALID_CONTRACT":
                continue
            return {"status":"api_error","error":data,"contract_tried":contract}
        recs = sorted(data, key=lambda x: x["t"])
        rows = [{"t": int(x["t"]),
                 "utc": datetime.datetime.fromtimestamp(int(x["t"]), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "r": float(x["r"])} for x in recs]
        payload = {"contract": contract, "coin": coin, "from": FROM, "to": TO,
                   "from_utc": datetime.datetime.fromtimestamp(FROM, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "to_utc": datetime.datetime.fromtimestamp(TO, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   "endpoint": "/api/v4/futures/usdt/funding_rate",
                   "n_settlements": len(rows), "settlements": rows}
        with open(os.path.join(OUT, f"funding_{coin}_USDT.json"),"w") as fh:
            json.dump(payload, fh, indent=2)
        return {"status":"ok","contract":contract,"n":len(rows),
                "first":rows[0]["utc"] if rows else None,
                "last":rows[-1]["utc"] if rows else None}
    return {"status":"no_contract","error":"INVALID_CONTRACT for all tried contracts"}

def main():
    summary = {}
    for coin in NEW76:
        r = fetch_coin(coin)
        summary[coin] = r
        print(f"{coin}: {r}", flush=True)
        time.sleep(0.35)
    with open(os.path.join(OUT,"fetch_summary.json"),"w") as fh:
        json.dump({"from":FROM,"to":TO,"coins":summary}, fh, indent=2)
    ok = sum(1 for v in summary.values() if v["status"]=="ok")
    print(f"DONE ok={ok}/76 no_contract={sum(1 for v in summary.values() if v['status']=='no_contract')}")

if __name__ == "__main__":
    main()
