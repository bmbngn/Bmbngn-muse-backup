#!/usr/bin/env python3
"""Job 1 re-verification for A patterns, v2.1 checklist (resumable, grouped).
Uses verify_lib.py (standalone retest logic — never imports retest_v2 /
retest_v2p1, which run their full retests at import time).
Writes verify_a.json after every (coin, tf) group."""
import sys, os, json
from datetime import datetime, timezone
import numpy as np

WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import v2lib
import verify_lib as vl

HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
MAN = json.load(open(os.path.join(HIDDEN, "v2-charts/manifest-a.json")))
DIR = {p: v2lib._CHECKLIST[p]["direction"] for p in v2lib.PIDS}
V21 = {"A01", "A04", "A16"}
OUT = os.path.join(WORK, "verify_a.json")

def ts_ms(datestr):
    dt = datetime.strptime(datestr, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)

def verdict(pid, slot, ev):
    d = DIR[pid]
    neut = (d == "none")
    out = ev["outcome_pct"]
    if not ev["shape"]:
        return "FAIL-not-shape"
    if slot in ("winner1", "winner2"):
        if not ev["full"]:
            return f"FAIL-not-WITH-full failed={ev['failed']}"
        if neut:
            return "KEEP" if (out is not None and abs(out) < 1.0) else f"FAIL-neut-move {out}"
        if d == "up":
            return "KEEP" if (out is not None and out > 0) else f"FAIL-outcome {out}"
        return "KEEP" if (out is not None and out < 0) else f"FAIL-outcome {out}"
    if not ev["failed"]:
        return "FAIL-no-condition-failed"
    if neut:
        return "KEEP" if (out is not None and abs(out) >= 2.0) else f"FAIL-neut-move-small {out}"
    if d == "up":
        return "KEEP" if (out is not None and out < 0) else f"FAIL-outcome {out}"
    return "KEEP" if (out is not None and out > 0) else f"FAIL-outcome {out}"

# group slots by (coin, tf)
groups = {}
for entry in MAN:
    pid = entry["id"]
    for slot in ("winner1", "winner2", "loser"):
        e = entry[slot]
        groups.setdefault((e["coin"], e["tf"]), []).append((pid, slot, e))

results = {}
if os.path.exists(OUT):
    try:
        results = json.load(open(OUT))
    except Exception:
        results = {}

done_groups = 0
for (coin, tf), slots in sorted(groups.items()):
    pending = [(pid, slot, e) for pid, slot, e in slots
               if pid not in results or slot not in results.get(pid, {})]
    if not pending:
        continue
    step = v2lib.TF_STEPS[tf]
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    ctx = vl.prep2(t, O, H, L, C, V, step)
    shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
    for pid, slot, e in pending:
        idx = int(np.where(t == ts_ms(e["date_utc"]))[0][0])
        shape = shapes[pid]
        if pid in V21:
            conds = vl.cond_entries(pid, ctx)
            full, gates = vl.with_masks21(pid, shape, ctx)
        else:
            full, gates, noL1, conds3 = vl.with_masks(pid, shape, ctx)
            conds = [(tag, mask, strength) for (mask, strength, tag) in conds3]
        passed = {tag: bool(m[idx]) for tag, m, s in conds}
        failed = [tag for tag, ok in passed.items() if not ok]
        ok4 = idx + 4 < len(C) and (t[idx + 4] - t[idx] == 4 * step)
        out_pct = float((C[idx + 4] - C[idx]) / C[idx] * 100) if ok4 else None
        ev = {"shape": bool(shape[idx]), "full": bool(full[idx]), "contig20": bool(ctx["contig20"][idx]),
              "failed": failed, "passed": passed, "outcome_pct": out_pct}
        v = verdict(pid, slot, ev)
        results.setdefault(pid, {})[slot] = {"verdict": v, "shape": ev["shape"], "full": ev["full"],
            "contig20": ev["contig20"], "failed": failed, "passed": passed,
            "outcome_pct": out_pct,
            "manifest": {k: e[k] for k in ("coin", "tf", "date_utc")}}
        print(f"{pid} {slot}: {v} shape={ev['shape']} full={ev['full']} failed={failed} out={out_pct}", flush=True)
    done_groups += 1
    json.dump(results, open(OUT, "w"), indent=1)
    print(f"--- group {coin} {tf} done ({done_groups} groups, {sum(len(v) for v in results.values())} slots)", flush=True)

print("SAVED " + OUT, flush=True)
