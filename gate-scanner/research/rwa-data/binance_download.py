#!/usr/bin/env python3
"""Download 1h candles for Binance RWA symbols via TradingView websocket.
Pages back with request_more_data until history is exhausted.
Caps at 2026-11-27 23:00 UTC. One CSV per asset:
  ~/workspace/gate-scanner/research/rwa-data/binance/<BASE>_<venue>/candles_1h.csv
Columns: t,o,h,l,c,v  (t = unix seconds UTC, candle open time)
Progress + per-asset coverage written to download_log.jsonl / coverage.json.
"""
import csv, json, os, sys, time, uuid, datetime
sys.path.insert(0, "/home/hatch/workspace/binance-scanner")
import tv_client
from tv_client import TVClient, _frame, _iter_frames

OUTDIR = "/home/hatch/workspace/gate-scanner/research/rwa-data/binance"
END_TS = int(datetime.datetime(2026, 11, 27, 23, 0, tzinfo=datetime.timezone.utc).timestamp())
LOG = os.path.join(OUTDIR, "download_log.jsonl")

def log(**kw):
    kw["wall"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(LOG, "a") as f:
        f.write(json.dumps(kw) + "\n")
    print(json.dumps(kw), flush=True)

def fetch_all_bars(client, tv_symbol, interval="60", chunk=5000, max_rounds=14):
    """Fetch full 1h history via create_series + request_more_data loop."""
    client._connect()
    client._n += 1
    cs = "cs_" + uuid.uuid4().hex[:12]
    sym_id = f"sds_sym_{client._n}"
    series_id = f"sds_{client._n}"
    client._send("set_auth_token", ["unauthorized_user_token"])
    client._send("chart_create_session", [cs, ""])
    client._send("resolve_symbol", [cs, sym_id, tv_symbol])
    client._send("create_series", [cs, series_id, "s1", sym_id, interval, 1000])
    bars = {}

    def drain(timeout_s=25):
        """Read until series_completed or timeout; returns (new_count, error)."""
        t0 = time.time()
        new = 0
        while time.time() - t0 < timeout_s:
            try:
                raw = client.ws.recv()
            except Exception:
                return new, "recv-timeout"
            for payload, is_hb in _iter_frames(raw):
                if is_hb:
                    try: client.ws.send(_frame(payload))
                    except Exception: pass
                    continue
                try: msg = json.loads(payload)
                except Exception: continue
                m = msg.get("m")
                if m == "timescale_update":
                    s = msg.get("p", [None, {}])[1].get(series_id, {}).get("s", [])
                    for c in s:
                        v = c["v"]
                        t = int(v[0])
                        if t not in bars:
                            bars[t] = [float(v[1]), float(v[2]), float(v[3]), float(v[4]), float(v[5])]
                            new += 1
                elif m == "series_completed":
                    return new, None
                elif m in ("series_error", "symbol_error", "critical_error"):
                    return new, f"TV {m}: {str(msg)[:200]}"
        return new, "drain-timeout"
    new, err = drain()
    if err:
        raise RuntimeError(err)
    rounds = 0
    while rounds < max_rounds:
        before = len(bars)
        client._send("request_more_data", [cs, series_id, chunk])
        new, err = drain()
        if err:
            raise RuntimeError(err)
        rounds += 1
        if len(bars) == before:
            break
    out = sorted((t, *v) for t, v in bars.items() if t <= END_TS)
    return out

def main():
    syms = json.load(open("/home/hatch/workspace/gate-scanner/research/rwa-data/binance_symbols_remaining.json"))
    coverage = {}
    if os.path.exists(os.path.join(OUTDIR, "coverage.json")):
        coverage = json.load(open(os.path.join(OUTDIR, "coverage.json")))
    client = TVClient(timeout=30)
    done = 0
    for i, s in enumerate(syms):
        key = f"{s['base']}_{s['venue']}"
        if key in coverage and coverage[key].get("status") == "ok":
            done += 1
            continue
        ddir = os.path.join(OUTDIR, key)
        os.makedirs(ddir, exist_ok=True)
        ok = False
        last_err = None
        for attempt in range(2):
            try:
                bars = fetch_all_bars(client, s["tv"])
                ok = True
                break
            except Exception as e:
                last_err = str(e)
                client.close()
                time.sleep(2)
        if not ok:
            coverage[key] = {"base": s["base"], "venue": s["venue"], "tv_symbol": s["tv"],
                             "status": "FAILED", "error": last_err}
            log(symbol=key, status="FAILED", error=last_err)
        else:
            path = os.path.join(ddir, "candles_1h.csv")
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["t", "o", "h", "l", "c", "v"])
                w.writerows(bars)
            # gaps: missing whole hours between first and last
            gaps = 0
            if len(bars) >= 2:
                ts = [b[0] for b in bars]
                expect = (ts[-1] - ts[0]) // 3600 + 1
                gaps = expect - len(ts)
            first = datetime.datetime.fromtimestamp(bars[0][0], datetime.timezone.utc).isoformat() if bars else None
            last = datetime.datetime.fromtimestamp(bars[-1][0], datetime.timezone.utc).isoformat() if bars else None
            coverage[key] = {"base": s["base"], "venue": s["venue"], "tv_symbol": s["tv"],
                             "status": "ok", "rows": len(bars), "first": first, "last": last,
                             "missing_hours_in_range": gaps,
                             "atlas_underlying": s.get("atlas_underlying"), "atlas_listed": s.get("atlas_listed")}
            log(symbol=key, status="ok", rows=len(bars), first=first, last=last, gaps=gaps)
        json.dump(coverage, open(os.path.join(OUTDIR, "coverage.json"), "w"), indent=1)
        done += 1
        if i % 25 == 24:
            client.close()  # fresh connection periodically
            time.sleep(1)
        time.sleep(0.15)
    client.close()
    n_ok = sum(1 for v in coverage.values() if v.get("status") == "ok")
    n_fail = sum(1 for v in coverage.values() if v.get("status") == "FAILED")
    log(done=True, ok=n_ok, failed=n_fail, total=len(syms))
    print(f"DONE ok={n_ok} failed={n_fail} total={len(syms)}")

if __name__ == "__main__":
    main()
