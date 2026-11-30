#!/usr/bin/env python3
"""Extension search: B17 second winner (candidates 201-500) and B18 non-1h
winner (candidates beyond the 61 already tested). Same [1.5%, 4.5%] band."""
import sys, os, json, time
from datetime import datetime, timezone
CHARTS = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
sys.path.insert(0, CHARTS)
import numpy as np
import b21lib, v2lib

ORIG = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.orig.json")))}
SCAN = json.load(open(os.path.join(CHARTS, "scan_b.json")))
RESULTS = json.load(open(os.path.join(CHARTS, "b21_search.json")))
LOG = open(os.path.join(CHARTS, "b21_search3.log"), "w", buffering=1)

def log(*a):
    print(*a, file=LOG); print(*a, flush=True)

def dt_str(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")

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

def search(pid, cands, want_tf=None, cap=300, label=""):
    t_start = time.time()
    cache = SeriesCache()
    found, tested = [], 0
    for score, tf, c in cands:
        if found and (want_tf is None or any(f[1] in want_tf for f in found)):
            break
        if tested >= cap:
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
        log(f"  FOUND {pid} {label} {c['coin']} {tf} idx={idx} {found[-1][5]} ret4={ret4*100:+.2f}% score={score:.4f}")
    log(f"  {pid} {label}: tested {tested}, found {len(found)}, {time.time()-t_start:.0f}s")
    cache.clear()
    return found, tested

# B17: second winner — skip the first 200 tested in search2, test next 300
pid = "B17"
failed_idx = {(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"],
               b21lib.find_idx(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"], ORIG[pid][s]["date_utc"]))
              for s in ("winner1", "winner2")}
cands = candidates(pid, failed_idx)
log(f"=== B17 extension: {len(cands)} candidates, skipping first 200 ===")
found, tested = search(pid, cands[200:500], want_tf=None, cap=300, label="ext")
RESULTS["B17"]["found"].extend([
    {"score": f[0], "tf": f[1], "coin": f[2], "idx": f[3],
     "ret4_pct": round(f[4] * 100, 4), "date_utc": f[5]} for f in found])
RESULTS["B17"]["tested"] += tested
RESULTS["B17"]["ext_tested"] = tested
json.dump(RESULTS, open(os.path.join(CHARTS, "b21_search.json"), "w"), indent=1)

# B18: non-1h winner — skip the first 61 tested in search2, test next 200
pid = "B18"
failed_idx = {(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"],
               b21lib.find_idx(ORIG[pid][s]["coin"], ORIG[pid][s]["tf"], ORIG[pid][s]["date_utc"]))
              for s in ("winner1", "winner2")}
cands = candidates(pid, failed_idx)
log(f"=== B18 extension (non-1h): {len(cands)} candidates, skipping first 61 ===")
found, tested = search(pid, cands[61:261], want_tf={"15m", "4h", "12h", "1d", "3d"}, cap=200, label="ext-non1h")
RESULTS["B18"].setdefault("found_ext", []).extend([
    {"score": f[0], "tf": f[1], "coin": f[2], "idx": f[3],
     "ret4_pct": round(f[4] * 100, 4), "date_utc": f[5]} for f in found])
RESULTS["B18"]["ext_tested"] = tested
json.dump(RESULTS, open(os.path.join(CHARTS, "b21_search.json"), "w"), indent=1)
log("SEARCH3 DONE")
