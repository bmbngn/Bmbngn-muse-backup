#!/usr/bin/env python3
"""Fast targeted A15 replacement search (same masks as the driver, cheaper
per-coin: minimal ctx + _W15.detect only, no prep2 deque loops, no detect40).
Scans TFs 15m, 1h, 4h, 12h, 1d, 3d; coins in COINS_200 order.
Writes a15_fast.json incrementally: {slot: best-or-None}."""
import sys, os, json
from datetime import datetime, timezone
import numpy as np

WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import v2lib
import verify_lib as vl

HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
MAN = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-charts/manifest-a.json")))}
TFS = ["1h", "15m", "4h", "12h", "1d", "3d"]  # cheapest first: 1h coins cost ~1/4 of 15m
OUT = os.path.join(WORK, "a15_fast.json")
PID = "A15"

def min_ctx(t, O, H, L, C, V, step):
    n = len(C)
    B = np.abs(C - O); R = H - L
    U = H - np.maximum(O, C); W = np.minimum(O, C) - L
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw[:-1], axis=1)
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2 * med20[20:]
    contig20 = np.zeros(n, dtype=bool)
    if n > 20:
        contig20[20:] = (t[20:] - t[:-20] == 20 * step)
    contig10 = np.zeros(n, dtype=bool)
    if n > 11:
        contig10[11:] = (t[10:-1] - t[:-11] == 10 * step)
    return {"t": t, "O": O, "H": H, "L": L, "C": C, "V": V, "step_ms": step,
            "n": n, "B": B, "R": R, "U": U, "W": W, "med20": med20, "LONG": LONG,
            "contig20": contig20, "contig10": contig10,
            "med10": v2lib.median10_move(C, t, step), "_lazy": {}}

def scan_coin(coin, tf):
    """Returns (t, C, step, shape_full, full, cond_masks) or raises on load error."""
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    step = v2lib.TF_STEPS[tf]
    ctx = min_ctx(t, O, H, L, C, V, step)
    n = len(C)
    idx = np.arange(24, n)
    idx = idx[(t[idx] - t[idx - 20] == 20 * step)]
    det = v2lib._W15.detect(O, H, L, C, idx)
    shape = np.zeros(n, dtype=bool)
    shape[idx] = det[PID]
    full, _, _, conds3 = vl.with_masks(PID, shape, ctx)
    cond_masks = {tag: m for (m, s, tag) in conds3}
    return t, C, step, shape, full, cond_masks

def outcome_array(C, t, step):
    n = len(C)
    out = np.full(n, np.nan)
    valid = np.zeros(n, dtype=bool)
    idx = np.arange(n - 4)
    ok = (t[idx + 4] - t[idx] == 4 * step)
    ii = idx[ok]
    out[ii] = (C[ii + 4] - C[ii]) / C[ii] * 100.0
    valid[ii] = True
    return out, valid

def find(slot, exclude):
    for tf in TFS:
        step = v2lib.TF_STEPS[tf]
        best = None
        for ci, coin in enumerate(v2lib.COINS_200):
            if ci % 25 == 0:
                print(f"  fast {slot} {tf}: coin {ci} best={'%.4f' % best['score'] if best else None}", flush=True)
            try:
                t, C, st, shape, full, cond_masks, = scan_coin(coin, tf)
            except Exception:
                continue
            out, valid = outcome_array(C, t, step)
            cand = np.where(shape & valid)[0]
            cand = cand[cand >= 25]
            for i in cand:
                ds = datetime.fromtimestamp(int(t[i]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
                if (coin, tf, ds) in exclude:
                    continue
                o = float(out[i])
                failed = [tag for tag, m in cond_masks.items() if not bool(m[i])]
                passed = [tag for tag, m in cond_masks.items() if bool(m[i])]
                if not bool(full[i]):
                    continue
                if not (o < 0 and 2.0 <= abs(o) <= 4.0):
                    continue
                score = abs(abs(o) - 3.0)
                if best is None or score < best["score"]:
                    best = {"coin": coin, "tf": tf, "date_utc": ds, "outcome_pct": o,
                            "passed": passed, "failed": failed, "score": score, "idx": int(i)}
            if best is not None and best["score"] < 0.75:
                break
        if best is not None:
            print(f"fast {slot}: replacement {best['coin']} {best['tf']} {best['date_utc']} "
                  f"out={best['outcome_pct']:.4f} passed={best['passed']} failed={best['failed']}", flush=True)
            return best
    print(f"fast {slot}: NO REPLACEMENT FOUND", flush=True)
    return None

def main():
    res = {}
    if os.path.exists(OUT):
        try:
            res = json.load(open(OUT))
        except Exception:
            res = {}

    for slot in ("winner1", "winner2"):
        if slot in res:
            print(f"fast {slot}: already done, skip", flush=True)
            continue
        excl = {(MAN[PID][s]["coin"], MAN[PID][s]["tf"], MAN[PID][s]["date_utc"])
                for s in ("winner1", "winner2", "loser")}
        other = "winner2" if slot == "winner1" else "winner1"
        if other in res and res[other]:
            r = res[other]
            excl.add((r["coin"], r["tf"], r["date_utc"]))
        print(f"--- fast searching A15 {slot}", flush=True)
        best = find(slot, excl)
        res[slot] = best
        json.dump(res, open(OUT, "w"), indent=1)

    print("DONE " + OUT, flush=True)

if __name__ == "__main__":
    main()
