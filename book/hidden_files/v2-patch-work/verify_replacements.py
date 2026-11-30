#!/usr/bin/env python3
"""Reconstruct the 17 replacements found before the VM restart (recorded in
the worker's context) by re-evaluating each (coin, tf, date) triple with
verify_lib and confirming it qualifies as a winner replacement. Writes
verified entries into replacements.json; any triple that fails is left out
so find_all.py re-searches it."""
import sys, os, json
from datetime import datetime, timezone
import numpy as np

WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import v2lib
import verify_lib as vl

V21 = {"A01", "A04", "A16"}
OUT = os.path.join(WORK, "replacements.json")

# (pid, slot, coin, tf, date_utc) recovered from pre-restart search logs
TRIPLES = [
    ("A01", "winner1", "1INCH", "15m", "2025-02-01 20:45"),
    ("A02", "winner2", "ARB", "15m", "2025-06-30 08:00"),
    ("A03", "winner1", "1INCH", "15m", "2025-12-15 06:45"),
    ("A03", "winner2", "1INCH", "15m", "2026-09-25 06:45"),
    ("A04", "winner1", "1INCH", "15m", "2026-10-03 10:00"),
    ("A04", "winner2", "ALGO", "15m", "2025-11-09 10:15"),
    ("A05", "winner1", "1INCH", "15m", "2026-06-05 05:00"),
    ("A05", "winner2", "1INCH", "15m", "2025-11-22 11:30"),
    ("A07", "winner1", "DODO", "15m", "2026-11-14 16:30"),
    ("A07", "winner2", "CRV", "15m", "2025-07-30 19:15"),
    ("A09", "winner1", "1INCH", "15m", "2025-10-12 15:30"),
    ("A09", "winner2", "1INCH", "15m", "2026-09-11 13:00"),
    ("A10", "winner1", "COMP", "15m", "2025-05-12 13:45"),
    ("A10", "winner2", "DCR", "15m", "2026-01-14 21:15"),
    ("A11", "winner1", "ATM", "15m", "2026-08-26 08:45"),
    ("A12", "winner1", "IMX", "15m", "2025-05-15 00:30"),
    ("A12", "winner2", "BONK", "15m", "2025-11-06 13:45"),
]

def ts_ms(ds):
    return int(datetime.strptime(ds, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() * 1000)

def qualifies(pid, out):
    d = v2lib._CHECKLIST[pid]["direction"]
    if d == "none":
        return abs(out) < 1.0
    if d == "up":
        return 2.0 <= out <= 4.0
    return -4.0 <= out <= -2.0

groups = {}
for pid, slot, coin, tf, ds in TRIPLES:
    groups.setdefault((coin, tf), []).append((pid, slot, ds))

res = {}
if os.path.exists(OUT):
    try:
        res = json.load(open(OUT))
    except Exception:
        res = {}

for (coin, tf), items in sorted(groups.items()):
    step = v2lib.TF_STEPS[tf]
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    ctx = vl.prep2(t, O, H, L, C, V, step)
    shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
    for pid, slot, ds in items:
        idx = int(np.where(t == ts_ms(ds))[0][0])
        shape = shapes[pid]
        if pid in V21:
            conds = vl.cond_entries(pid, ctx)
            full, _ = vl.with_masks21(pid, shape, ctx)
        else:
            full, _, _, conds3 = vl.with_masks(pid, shape, ctx)
            conds = [(tag, mask, strength) for (mask, strength, tag) in conds3]
        passed = [tag for tag, m, s in conds if bool(m[idx])]
        failed = [tag for tag, m, s in conds if not bool(m[idx])]
        out = float((C[idx + 4] - C[idx]) / C[idx] * 100)
        ok = bool(shape[idx]) and bool(full[idx]) and qualifies(pid, out)
        print(f"{pid} {slot}: {coin} {tf} {ds} shape={bool(shape[idx])} full={bool(full[idx])} "
              f"out={out:.4f} qualifies={ok} passed={passed} failed={failed}", flush=True)
        if ok:
            d = v2lib._CHECKLIST[pid]["direction"]
            score = abs(abs(out) - 0.3) if d == "none" else abs(abs(out) - 3.0)
            res.setdefault(pid, {})[slot] = {"coin": coin, "tf": tf, "date_utc": ds,
                                             "outcome_pct": out, "passed": passed,
                                             "failed": failed, "score": score, "idx": idx}
        else:
            print(f"  !! {pid} {slot} reconstruction FAILED — will re-search", flush=True)
    json.dump(res, open(OUT, "w"), indent=1)

print(f"reconstructed {sum(len(v) for v in res.values())} of {len(TRIPLES)}", flush=True)
