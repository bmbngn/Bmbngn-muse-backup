"""Live smoke test for the TV websocket client (needs network).
Run: ~/workspace/gate-scanner/venv/bin/python tests/test_tv_live.py
Checks one real fetch: XRP 1h, 5 bars — values must be sane and recent."""
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tv_client import TVClient

tv = TVClient(timeout=30)
t0 = time.time()
c = tv.get_candles("BINANCE:XRPUSDT.P", "60", 5)
dt = time.time() - t0
print(f"fetched {len(c)} bars in {dt:.1f}s")
assert len(c) == 5, f"expected 5 bars, got {len(c)}"
ts = [x["t"] for x in c]
assert ts == sorted(ts), "candles not sorted by time"
now = time.time()
assert now - ts[-1] < 7200, f"last bar too old: {datetime.fromtimestamp(ts[-1], timezone.utc)}"
last = c[-1]
assert 0.5 < last["c"] < 2.0, f"XRP close out of range: {last['c']}"
assert last["l"] <= min(last["o"], last["c"]) <= max(last["o"], last["c"]) <= last["h"], "OHLC inconsistent"
print(f"last bar {datetime.fromtimestamp(ts[-1], timezone.utc)} o={last['o']} h={last['h']} l={last['l']} c={last['c']} v={last['v']:,.0f}")
tv.close()
print("LIVE TEST PASS")
