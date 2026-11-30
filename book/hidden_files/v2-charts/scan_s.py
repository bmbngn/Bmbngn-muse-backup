#!/usr/bin/env python3
"""Scan S01-S17 for chart candidates: WITH-FULL winners + WITHOUT losers.

One pass over all 200 coins x 6 TFs. Per (coin,TF): load, detect_all,
prep, per-pattern with_mask + per-condition masks (layers + implementable
specifics), outcome ret4. Keep best candidates per (pid,TF,kind).
"""
import sys, os, json
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import numpy as np
import v2lib as V

PIDS = [f"S{i:02d}" for i in range(1, 18)]
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
OUT = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts/candidates-s.json"

# condition lists per pid: (label, kind) kind in LAYER/SPEC
def cond_list(pid):
    out = []
    for layer in V.LAYERS[pid]:
        out.append((layer, "layer"))
    for spec in V._CHECKLIST[pid]["with_specific"]:
        if spec["implementable"]:
            out.append((spec["code"], "spec"))
    return out

def cond_masks(pid, ctx):
    """{label: bool array} for every applicable in_main condition."""
    m = {}
    for layer in V.LAYERS[pid]:
        m[layer] = V._LAYER_FN[layer](ctx, pid)
    for spec in V._CHECKLIST[pid]["with_specific"]:
        if not spec["implementable"]:
            continue
        fn = V.SPECIFIC_FN.get(spec["code"])
        if fn is not None:
            m[spec["code"]] = fn(ctx)
    return m

def main():
    # candidates[pid][tf][kind] = list of dicts sorted by score
    cand = {pid: {tf: {"win": [], "lose": []} for tf in TFS} for pid in PIDS}
    coins = V.COINS_200
    # rotate coin order per TF for diversity (deterministic)
    for ti, tf in enumerate(TFS):
        step = V.TF_STEPS[tf]
        rot = (ti * 37) % len(coins)
        order = coins[rot:] + coins[:rot]
        for ci, coin in enumerate(order):
            try:
                t, O, H, L, C, Vv = V.load_coin(coin, tf)
            except Exception as e:
                print(f"  {tf} {coin}: load fail {e}", flush=True)
                continue
            if len(C) < 100:
                continue
            try:
                shapes = V.detect_all(O, H, L, C, Vv, t=t, step_ms=step)
                ctx = V.prep(t, O, H, L, C, Vv, step)
            except Exception as e:
                print(f"  {tf} {coin}: detect fail {e}", flush=True)
                continue
            n = len(C)
            ret4 = np.full(n, np.nan)
            ok4 = np.zeros(n, dtype=bool)
            ok4[:-4] = (t[4:] - t[:-4] == 4 * step)
            ret4[ok4] = (C[4:][ok4[:-4]] - C[:-4][ok4[:-4]]) / C[:-4][ok4[:-4]]
            for pid in PIDS:
                shape = shapes[pid]
                if not shape.any():
                    continue
                try:
                    full, gates = V.with_mask(pid, O, H, L, C, Vv, t=t, step_ms=step,
                                              shape=shape, ctx=ctx)
                    cm = cond_masks(pid, ctx)
                except Exception as e:
                    print(f"  {tf} {coin} {pid}: mask fail {e}", flush=True)
                    continue
                labels = list(cm.keys())
                # winners: with_full & ret4 in [-15%, -1%]
                idx = np.where(full & ok4 & (ret4 <= -0.01) & (ret4 >= -0.15))[0]
                for i in idx:
                    score = abs(abs(float(ret4[i])) - 0.04)
                    cand[pid][tf]["win"].append({
                        "coin": coin, "idx": int(i), "ts_ms": int(t[i]),
                        "ret4": float(ret4[i]), "score": float(score),
                        "conditions_met": labels})
                # losers: shape & not full & ret4 in [+1%, +15%]
                idx = np.where(shape & (~full) & ok4 & (ret4 >= 0.01) & (ret4 <= 0.15))[0]
                for i in idx:
                    failed = [lb for lb in labels if not bool(cm[lb][i])]
                    if not failed:
                        continue  # should not happen; with_full false implies a failure
                    score = abs(abs(float(ret4[i])) - 0.04)
                    cand[pid][tf]["lose"].append({
                        "coin": coin, "idx": int(i), "ts_ms": int(t[i]),
                        "ret4": float(ret4[i]), "score": float(score),
                        "conditions_failed": failed})
            if (ci + 1) % 50 == 0:
                print(f"  {tf}: {ci+1}/{len(order)} coins", flush=True)
        # trim per (pid,tf,kind) to top 8 by score, distinct coins preferred
        for pid in PIDS:
            for kind in ("win", "lose"):
                lst = sorted(cand[pid][tf][kind], key=lambda d: d["score"])
                # prefer distinct coins: first pass one per coin
                seen, kept = set(), []
                for d in lst:
                    if d["coin"] not in seen:
                        kept.append(d); seen.add(d["coin"])
                    if len(kept) >= 8:
                        break
                if len(kept) < 8:
                    for d in lst:
                        if d not in kept:
                            kept.append(d)
                        if len(kept) >= 8:
                            break
                cand[pid][tf][kind] = kept
        print(f"== {tf} done", flush=True)
        for pid in PIDS:
            nw = sum(len(cand[pid][x]["win"]) for x in TFS)
            nl = sum(len(cand[pid][x]["lose"]) for x in TFS)
            print(f"   {pid}: win-cands={nw} lose-cands={nl}", flush=True)
        with open(OUT, "w") as f:
            json.dump(cand, f, indent=1)
    print("DONE ->", OUT)

if __name__ == "__main__":
    main()
