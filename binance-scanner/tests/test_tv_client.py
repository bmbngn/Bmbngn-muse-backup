"""Offline unit tests for the Binance scanner's TV data layer.
Run: ~/workspace/gate-scanner/venv/bin/python -m pytest tests/ -v
(or python3 tests/test_tv_client.py). No network."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, "/home/hatch/workspace/gate-scanner")

from tv_client import _frame, _iter_frames, _rows_to_perps
import gate_scan as gs

passed = failed = 0


def check(name, got, want):
    global passed, failed
    ok = got == want
    print(("PASS" if ok else "FAIL"), name, "got", got, "want", want)
    if ok:
        passed += 1
    else:
        failed += 1


# 1) Frame parsing: a real timescale_update payload (from the 2026-11-25
# live debug) + a heartbeat frame in the same message.
payload = json.dumps({"m": "timescale_update", "p": ["cs_x", {"sds_1": {"s": [
    {"i": 0, "v": [1794502800.0, 1.0243, 1.0313, 1.0214, 1.0301, 21399362.4]},
    {"i": 1, "v": [1794506400.0, 1.03, 1.0346, 1.0242, 1.0296, 21834429.7]}]}}]})
raw = _frame(payload) + _frame("~h~1")
frames = list(_iter_frames(raw))
check("two frames parsed", len(frames), 2)
check("timescale payload parses", json.loads(frames[0][0])["m"], "timescale_update")
check("heartbeat flagged", frames[1][1], True)
check("heartbeat payload", frames[1][0], "~h~1")
s = json.loads(frames[0][0])["p"][1]["sds_1"]["s"]
check("candles in payload", len(s), 2)
check("first candle close", s[0]["v"][4], 1.0301)

# 2) Quote-volume ranking: BTC must rank above 1000SATS even though
# 1000SATS has ~1,000,000x the BASE volume. Naive base-volume sort
# gets this backwards.
rows = [
    {"s": "BINANCE:1000SATSUSDT.P", "d": ["1000SATSUSDT.P", 6.93e-06, 37583000000.0, 6.9e-06, 6.95e-06]},
    {"s": "BINANCE:BTCUSDT.P", "d": ["BTCUSDT.P", 59172.5, 38427.309, 59170.0, 59175.0]},
    {"s": "BINANCE:XRPUSDT.P", "d": ["XRPUSDT.P", 0.9168, 67543009.3, 0.9167, 0.9169]},
    {"s": "BINANCE:PEPEUSDT", "d": ["PEPEUSDT", 3.48e-06, 1600298028279.0, 3.48e-06, 3.49e-06]},  # spot, no .P
    {"s": "BINANCE:AVAXUSDC.P", "d": ["AVAXUSDC.P", 6.51, 106457.31, 6.50, 6.52]},  # USDC perp
    {"s": "BINANCE:BTCUSDT.P", "d": ["BTCUSDT.P", 59172.5, 38427.309, 59170.0, 59175.0]},  # duplicate
    {"s": "BINANCE:NULLUSDT.P", "d": ["NULLUSDT.P", None, 12345.0, None, None]},  # null close
]
perps = _rows_to_perps(rows)
check("perps kept", len(perps), 3)
check("rank 1 is BTC", perps[0]["contract"], "BTCUSDT")
check("rank 2 is XRP", perps[1]["contract"], "XRPUSDT")
check("rank 3 is 1000SATS", perps[2]["contract"], "1000SATSUSDT")
check("BTC quote24h ~$2.27B", round(perps[0]["quote24h"] / 1e9, 2), 2.27)
check("XRP quote24h ~$61.9M", round(perps[1]["quote24h"] / 1e6, 1), 61.9)
check("1000SATS quote24h ~$0.26M", round(perps[2]["quote24h"] / 1e6, 2), 0.26)
check("XRP tv_symbol", perps[1]["tv_symbol"], "BINANCE:XRPUSDT.P")
check("XRP bid", perps[1]["bid"], 0.9167)

# 3) Imported Gate helpers behave identically in the Binance scanner.
check("anchor_cap stale", gs.anchor_cap(90.0, 200, True), 67.9)
check("anchor_cap fresh", gs.anchor_cap(90.0, 100, True), 90.0)
check("anchor_cap no anchor", gs.anchor_cap(90.0, 1000, False), 67.9)
# TP3 cap: swing 29% away must fall back to TP2 (SOXL live case, 2026-11-24).
tp3, src = gs.tp3_level(32.0, -1, 7.81, 5.82, 22.7)
check("tp3 far swing falls back", src, "tp2")
# XRP's real swing $0.8594 is 7.15% away vs a 6.53% cap, so it also falls
# back (verified in the 2026-11-24 21:00 Gate scan: tp3_source tp2).
tp3, src = gs.tp3_level(0.9256, -1, 1.93, 1.74, 0.8594)
check("tp3 XRP swing beyond cap falls back", src, "tp2")
# A swing inside the cap (6.01% away, beyond TP2 $0.8853) applies.
tp3, src = gs.tp3_level(0.9256, -1, 1.93, 1.74, 0.8700)
check("tp3 near swing applies", src, "swing_low")

# 4) monthly_levels accepts native TV monthly candles (t/o/h/l/c/v).
# 5 months: a swing high in month 3, a swing low in month 2.
months = [
    {"t": 1754006400, "o": 1.0, "h": 1.10, "l": 0.90, "c": 1.05, "v": 100},
    {"t": 1756684800, "o": 1.05, "h": 1.08, "l": 0.80, "c": 0.95, "v": 100},
    {"t": 1759363200, "o": 0.95, "h": 1.30, "l": 0.92, "c": 1.20, "v": 100},
    {"t": 1762041600, "o": 1.20, "h": 1.22, "l": 1.00, "c": 1.10, "v": 100},
    {"t": 1764720000, "o": 1.10, "h": 1.15, "l": 0.95, "c": 1.00, "v": 100},
]
levels, fvgs = gs.monthly_levels(months)
kinds = [(k, round(p, 2)) for k, p, _ in levels]
check("monthly swing low found", ("S", 0.8) in kinds, True)
check("monthly swing high found", ("R", 1.3) in kinds, True)

# 5) TIERS imported intact.
check("tier1 conf", gs.TIERS[1]["conf"], 68)
check("tier4 vol floor", gs.TIERS[4]["vol7d_min"], 10_000_000)

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
