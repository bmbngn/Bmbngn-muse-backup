#!/usr/bin/env python3
"""Download 1h candles for all Gate USDT-perp RWA contracts (stocks, indices,
metals, commodities, forex) from listing to 2026-11-27 23:00 UTC.

Gate candlesticks endpoint: /futures/usdt/candlesticks?contract=X&interval=1h
- `limit` and `from`/`to` cannot be combined.
- with from/to it returns the most recent ~2000 rows, so page in 1400h windows.
- transport: curl first (gate_scan.py lesson: urllib IncompleteRead on this VM).

Output: one CSV per contract under gate/<CONTRACT>.csv with columns t,o,h,l,c,v
(t = ISO 8601 UTC). Resume-safe: contracts with a complete CSV + .done marker
are skipped.
"""
import csv, json, os, subprocess, sys, time
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "gate")
os.makedirs(OUT_DIR, exist_ok=True)

BASE = "https://api.gateio.ws/api/v4/futures/usdt"
CUTOFF = 1795824000          # 2026-11-28 00:00 UTC; keep candles with t < CUTOFF
CHUNK = 1400 * 3600          # 1400h windows, safely under the ~2000-row cap
EXCLUDE = {"IBIT_USDT", "BITO_USDT", "USDC_USDT"}  # BTC ETFs / stablecoin pair

def fetch(path, timeout=60, retries=2):
    url = BASE + path
    for attempt in range(retries + 1):
        try:
            out = subprocess.run(["curl", "-sSf", "--max-time", str(timeout), url],
                                 capture_output=True, timeout=timeout + 10)
            out.check_returncode()
            return json.loads(out.stdout.decode("utf-8"))
        except Exception as e:
            if attempt == retries:
                raise
            time.sleep(2 * (attempt + 1))

def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def download(contract, launch_ts):
    """Return (rows, first_ts, last_ts, missing_hours, status)."""
    start = (launch_ts // 3600) * 3600
    rows = {}
    while start < CUTOFF:
        end = min(start + CHUNK, CUTOFF)
        data = fetch(f"/candlesticks?contract={contract}&interval=1h&from={start}&to={end}")
        if isinstance(data, dict):  # error payload
            raise RuntimeError(f"API error: {data}")
        for r in data:
            t = int(r["t"])
            if t < CUTOFF:
                rows[t] = r
        if end >= CUTOFF:
            break
        start = end
        time.sleep(0.05)
    ts_sorted = sorted(rows)
    if not ts_sorted:
        return [], None, None, 0, "no_candles"
    missing = 0
    for a, b in zip(ts_sorted, ts_sorted[1:]):
        gap = (b - a) // 3600 - 1
        if gap > 0:
            missing += gap
    return [rows[t] for t in ts_sorted], ts_sorted[0], ts_sorted[-1], missing, "ok"

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    args = ap.parse_args()
    contracts = json.load(open(os.path.join(BASE_DIR, "contracts.json")))
    rwa = [c for c in contracts
           if (c.get("contract_type") in ("stocks", "indices", "metals", "commodities", "forex"))
           and c["name"] not in EXCLUDE]
    rwa.sort(key=lambda c: c["name"])
    if args.nshards > 1:
        rwa = [c for i, c in enumerate(rwa) if i % args.nshards == args.shard]
    print(f"RWA contracts to download (shard {args.shard}/{args.nshards}): {len(rwa)}", flush=True)
    summary = {}
    for i, c in enumerate(rwa):
        name = c["name"]
        done_marker = os.path.join(OUT_DIR, name + ".done")
        csv_path = os.path.join(OUT_DIR, name + ".csv")
        if os.path.exists(done_marker) and os.path.exists(csv_path):
            print(f"[{i+1}/{len(rwa)}] {name} skip (done)", flush=True)
            continue
        launch = int(c.get("launch_time") or c.get("create_time") or 0)
        try:
            rows, first, last, missing, status = download(name, launch)
        except Exception as e:
            print(f"[{i+1}/{len(rwa)}] {name} FAILED: {e}", flush=True)
            summary[name] = {"contract_type": c.get("contract_type"), "status": f"failed: {e}",
                             "launch_time": launch, "rows": 0}
            time.sleep(1)
            continue
        with open(csv_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t", "o", "h", "l", "c", "v"])
            for r in rows:
                w.writerow([iso(int(r["t"])), r["o"], r["h"], r["l"], r["c"], r["v"]])
        with open(done_marker, "w") as f:
            f.write(f"rows={len(rows)}\n")
        summary[name] = {"contract_type": c.get("contract_type"), "status": status,
                         "launch_time": launch,
                         "first": iso(first) if first else None,
                         "last": iso(last) if last else None,
                         "rows": len(rows), "missing_hours": missing}
        print(f"[{i+1}/{len(rwa)}] {name} {status} rows={len(rows)} "
              f"first={summary[name]['first']} last={summary[name]['last']} missing_h={missing}",
              flush=True)
        time.sleep(0.05)
    json.dump(summary, open(os.path.join(BASE_DIR, "gate-download-summary.json"), "w"), indent=2)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
