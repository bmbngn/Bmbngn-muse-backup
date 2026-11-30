#!/usr/bin/env python3
"""Find a replacement chart occurrence for a failed A-pattern slot.
Scans TFs in order (15m, 1h, 4h, 12h, 1d, 3d), coins in COINS_200 order,
stops at the first TF with a candidate, best-scored within it.
Uses verify_lib cond logic (never v2lib.with_mask)."""
import sys, os, json
from datetime import datetime, timezone
import numpy as np

HERE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results"
WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
sys.path.insert(0, HERE)
import v2lib
import verify_lib as r2
from verify_lib import cond_entries as _ce21, with_masks21 as _wm21

V21 = {"A01", "A04", "A16"}
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]

def masks_for(pid, coin, tf):
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    step = v2lib.TF_STEPS[tf]
    ctx = r2.prep2(t, O, H, L, C, V, step)
    shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
    shape = shapes[pid]
    if pid in V21:
        conds = _ce21(pid, ctx)
        full, _ = _wm21(pid, shape, ctx)
    else:
        full, _, _, conds3 = r2.with_masks(pid, shape, ctx)
        conds = [(tag, mask, strength) for (mask, strength, tag) in conds3]
    # per-condition pass arrays (only in-WITH conditions)
    cond_masks = {tag: m for tag, m, s in conds}
    return t, C, step, shape, full, cond_masks, ctx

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

def find(pid, slot, exclude):
    """exclude: set of (coin, tf, date_str) to skip. Returns dict or None."""
    d = v2lib._CHECKLIST[pid]["direction"]
    neut = (d == "none")
    for tf in TFS:
        step = v2lib.TF_STEPS[tf]
        best = None
        for ci, coin in enumerate(v2lib.COINS_200):
            if ci % 25 == 0:
                print(f"  {pid} {slot} {tf}: coin {ci} best={'%.4f' % best['score'] if best else None}", flush=True)
            try:
                t, C, st, shape, full, cond_masks, ctx = masks_for(pid, coin, tf)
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
                if slot in ("winner1", "winner2"):
                    if not bool(full[i]):
                        continue
                    if neut:
                        if abs(o) > 1.0:
                            continue
                        score = abs(abs(o) - 0.3)
                    else:
                        if d == "up" and not (o > 0):
                            continue
                        if d == "down" and not (o < 0):
                            continue
                        if not (2.0 <= abs(o) <= 4.0):
                            continue
                        score = abs(abs(o) - 3.0)
                else:  # loser
                    if not failed:
                        continue
                    if neut:
                        if abs(o) < 2.0:
                            continue
                        score = abs(abs(o) - 3.5)
                    else:
                        if d == "up" and not (o < 0):
                            continue
                        if d == "down" and not (o > 0):
                            continue
                        if abs(o) < 2.0:
                            continue
                        score = abs(abs(o) - 3.0)
                if best is None or score < best["score"]:
                    best = {"coin": coin, "tf": tf, "date_utc": ds, "outcome_pct": o,
                            "passed": passed, "failed": failed, "score": score, "idx": int(i)}
            if best is not None and best["score"] < (0.15 if neut else 0.75):
                break
        if best is not None:
            print(f"{pid} {slot}: replacement {best['coin']} {best['tf']} {best['date_utc']} "
                  f"out={best['outcome_pct']:.4f} passed={best['passed']} failed={best['failed']}", flush=True)
            return best
    print(f"{pid} {slot}: NO REPLACEMENT FOUND", flush=True)
    return None

if __name__ == "__main__":
    pid, slot = sys.argv[1], sys.argv[2]
    exclude = set()
    if len(sys.argv) > 3:
        exclude = {tuple(x.split("|")) for x in sys.argv[3].split(";") if x}
    r = find(pid, slot, exclude)
    print(json.dumps(r, indent=1) if r else "null")
