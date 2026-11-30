#!/usr/bin/env python3
"""Follow-up search: B17, B18, B21 (normal, improved stop rule) + B06, B14,
B16 (exhaustive; record EVERY WITH-FULL occurrence with its ret4, to
identify the 1-2 winning occurrences / confirm shortfall).
Rebuilt 2026-11-29 after a VM restart wiped /tmp."""
import sys, os, json, time
from datetime import datetime, timezone
CHARTS = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
sys.path.insert(0, CHARTS)
import numpy as np
import b21lib, v2lib

MAN = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.json")))}
ORIG = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.orig.json")))}
SCAN = json.load(open(os.path.join(CHARTS, "scan_b.json")))
LOG = open(os.path.join(CHARTS, "b21_search2.log"), "w", buffering=1)

def log(*a):
    print(*a, file=LOG); print(*a, flush=True)

def dt_str(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")

RESULTS = json.load(open(os.path.join(CHARTS, "b21_search.json")))
NORMAL = ["B17", "B18", "B21"]
THIN = ["B06", "B14", "B16"]

class SeriesCache:
    def __init__(self):
        self.cache = {}
    def get(self, pid, coin, tf):
        key = (coin, tf)
        if key not in self.cache:
            t0 = time.time()
            step = v2lib.TF_STEPS[tf]
            t, O, H, L, C, V = v2lib.load_coin(coin, tf)
            shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
            ctx = b21lib.prep2(t, O, H, L, C, V, step)
            entries = b21lib.cond_entries(pid, ctx)
            full = shapes[pid].copy() & ctx["contig20"]
            for tag, m in entries:
                full &= m
            self.cache[key] = (t, O, H, L, C, V, shapes[pid], full, step)
            log(f"  load {coin} {tf} {time.time()-t0:.1f}s (cache {len(self.cache)})")
        return self.cache[key]
    def clear(self):
        self.cache.clear()

def candidates(pid, exclude_idx):
    cands = []
    for tf, lst in SCAN[pid]["win"].items():
        for c in lst:
            if (c["coin"], tf, c["idx"]) in exclude_idx:
                continue
            cands.append((c["score"], tf, c))
    cands.sort(key=lambda x: x[0])
    return cands

# slots to fill per pattern, from the verification run (see b21_verify.json):
SLOTS = {"B17": ["winner1", "winner2"], "B18": ["winner1", "winner2"], "B21": ["winner2"],
         "B06": ["winner1", "winner2"], "B14": ["winner1", "winner2"], "B16": ["winner1", "winner2"]}
KEPT = {"B21": {"winner1": ["GLM", "15m"]}}

for pid in NORMAL:
    t_start = time.time()
    slots = SLOTS[pid]
    kept = KEPT.get(pid, {})
    failed_idx = {(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"],
                   b21lib.find_idx(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"], ORIG[pid][s]["date_utc"]))
                  for s in slots}
    cands = candidates(pid, failed_idx)
    log(f"=== {pid} slots={slots} kept={kept} {len(cands)} candidates ===")
    cache = SeriesCache()
    found, tested = [], 0
    for score, tf, c in cands:
        if len(found) >= 2 and (len({f[1] for f in found}) >= 2 or tested > 60):
            break
        if tested >= 200:
            break
        t, O, H, L, C, V, shape, full, step = cache.get(pid, c["coin"], tf)
        idx = c["idx"]
        tested += 1
        if idx < 20 or idx + 4 >= len(C):
            continue
        if not shape[idx] or not full[idx]:
            continue
        if not (t[idx] - t[idx - 20] == 20 * step and t[idx + 4] - t[idx] == 4 * step):
            continue
        ret4 = float((C[idx + 4] - C[idx]) / C[idx])
        if not (0.015 <= ret4 <= 0.045):
            continue
        found.append((score, tf, c["coin"], idx, ret4, dt_str(int(t[idx]))))
        log(f"  FOUND {pid} {c['coin']} {tf} idx={idx} {found[-1][5]} ret4={ret4*100:+.2f}% score={score:.4f}")
    log(f"  {pid}: tested {tested}, found {len(found)}, {time.time()-t_start:.0f}s")
    RESULTS[pid] = {"slots": slots, "kept": kept, "tested": tested,
                    "found": [{"score": f[0], "tf": f[1], "coin": f[2], "idx": f[3],
                               "ret4_pct": round(f[4] * 100, 4), "date_utc": f[5]} for f in found]}
    cache.clear()
    json.dump(RESULTS, open(os.path.join(CHARTS, "b21_search.json"), "w"), indent=1)

for pid in THIN:
    t_start = time.time()
    slots = SLOTS[pid]
    failed_idx = {(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"],
                   b21lib.find_idx(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"], ORIG[pid][s]["date_utc"]))
                  for s in slots}
    cands = candidates(pid, failed_idx)
    log(f"=== {pid} THIN exhaustive: {len(cands)} candidates ===")
    cache = SeriesCache()
    occ, tested = [], 0
    for score, tf, c in cands:
        t, O, H, L, C, V, shape, full, step = cache.get(pid, c["coin"], tf)
        idx = c["idx"]
        tested += 1
        if idx < 20 or idx + 4 >= len(C):
            continue
        if not shape[idx] or not full[idx]:
            continue
        if not (t[idx] - t[idx - 20] == 20 * step and t[idx + 4] - t[idx] == 4 * step):
            continue
        ret4 = float((C[idx + 4] - C[idx]) / C[idx])
        occ.append((score, tf, c["coin"], idx, ret4, dt_str(int(t[idx]))))
        log(f"  FULL-OCC {pid} {c['coin']} {tf} idx={idx} {occ[-1][5]} ret4={ret4*100:+.2f}%")
    log(f"  {pid}: tested {tested}, WITH-FULL occurrences among v1-win candidates: {len(occ)}, {time.time()-t_start:.0f}s")
    RESULTS.setdefault(pid, {"slots": slots, "kept": {}, "tested": 116 if pid == "B06" else None})
    RESULTS[pid]["full_occ"] = [{"score": f[0], "tf": f[1], "coin": f[2], "idx": f[3],
                                 "ret4_pct": round(f[4] * 100, 4), "date_utc": f[5]} for f in occ]
    RESULTS[pid]["thin_tested"] = tested
    cache.clear()
    json.dump(RESULTS, open(os.path.join(CHARTS, "b21_search.json"), "w"), indent=1)

log("SEARCH2 DONE")
for pid, r in RESULTS.items():
    log(pid, "found", len(r.get("found", [])), "full_occ", len(r.get("full_occ", [])) if "full_occ" in r else "-")
