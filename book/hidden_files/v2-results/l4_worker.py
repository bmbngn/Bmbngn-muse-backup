#!/usr/bin/env python3
"""L4 confirmation-candle test worker (book v2 closing chapter).

Arm A: enter at close of C[i+1], no confirmation required.
Arm B: same entry, only where C[i+1] closed in the pattern direction
        beyond the completion close C[i] (up: C[i+1]>C[i]; down: C[i+1]<C[i]).
Outcome: sign of C[i+5] - C[i+1]; ties excluded from n.
Base: unconditional P(direction) over the same scope/TF (all bars with a
valid 4-bar outcome, ties excluded) - pooled counts.
Scopes: global (all 200 coins pooled) and BTC only.
NEUT patterns (direction 'none') skipped.
Saves partial results after each timeframe.
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v2lib

OUT = os.path.join(HERE, "results_l4_confirmation.json")
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]

# direction from contract (up/down); NEUT = 'none'
DIRECTION = {pid: v2lib._CONTRACT[pid]["direction"] for pid in v2lib.PIDS}
NON_NEUT = [pid for pid in v2lib.PIDS if DIRECTION[pid] in ("up", "down")]
print(f"non-NEUT patterns: {len(NON_NEUT)}; skipped: {[p for p in v2lib.PIDS if p not in NON_NEUT]}", flush=True)

def empty_arm():
    return {"n_occ": 0, "n": 0, "pos": 0, "ties": 0,
            "win": None, "base": None}

def finalize(arm, base_up, base_down):
    n, pos, ties = arm["n"], arm["pos"], arm["ties"]
    denom = n - ties
    arm["win"] = (pos / denom) if denom else None
    tot = base_up + base_down
    arm["base"] = None
    return arm

def main():
    results = {
        "test": "L4 confirmation candle",
        "method": ("Arm A: all shape occurrences at completion i with C[i+1] existing "
                   "and contiguous; entry = close C[i+1]; outcome = sign(C[i+5]-C[i+1]), "
                   "ties excluded. Arm B: same, only where C[i+1] closed in the pattern "
                   "direction beyond C[i] (up: C[i+1]>C[i]; down: C[i+1]<C[i]). "
                   "Base = unconditional P(direction) over the same scope/TF, "
                   "all bars with a valid 4-bar outcome, ties excluded. "
                   "Pooled rows sum counts across the 6 timeframes (same occurrence "
                   "counted up to 6 times, once per timeframe) - see pooled caveat."),
        "window": "2024-03-01..2026-11-27",
        "coins": 200,
        "timeframes": TFS,
        "patterns": {},
        "pooled": {},
        "monotonicity_violations": [],
        "notes": [],
    }
    # accumulators: results[tf][pid][scope] -> counts
    per_tf = {}   # tf -> pid -> scope -> {"A": {...}, "B": {...}, "base_up":..,"base_down":..}
    pooled_acc = {}  # pid -> scope -> same

    for tf in TFS:
        step = v2lib.TF_STEPS[tf]
        per_tf[tf] = {}
        for pid in NON_NEUT:
            per_tf[tf][pid] = {"global": {"A": empty_arm(), "B": empty_arm(), "base_up": 0, "base_down": 0},
                               "btc":    {"A": empty_arm(), "B": empty_arm(), "base_up": 0, "base_down": 0}}
        dir_sign = {pid: (1 if DIRECTION[pid] == "up" else -1) for pid in NON_NEUT}
        for ci, coin in enumerate(v2lib.COINS_200):
            try:
                t, O, H, L, C, V = v2lib.load_coin(coin, tf)
            except FileNotFoundError:
                results["notes"].append(f"{tf} {coin}: no data dir, skipped")
                continue
            shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
            N = len(C)
            # base counts for this coin/TF: all bars j with valid 4-bar outcome
            idx_all = np.arange(0, N - 4)
            contig = (t[idx_all + 4] - t[idx_all] == 4 * step)
            idx_all = idx_all[contig]
            bd = np.sign(C[idx_all + 4] - C[idx_all])
            b_up = int((bd == 1).sum()); b_dn = int((bd == -1).sum())
            scopes = ["global"] + (["btc"] if coin == "BTC" else [])
            for pid in NON_NEUT:
                occ = np.where(shapes[pid])[0]
                if len(occ) == 0:
                    continue
                # need i+1 and i+5 in range and contiguous
                ok = (occ + 5 < N)
                occ = occ[ok]
                if len(occ) == 0:
                    continue
                ok = (t[occ + 1] - t[occ] == step) & (t[occ + 5] - t[occ + 1] == 4 * step)
                occ = occ[ok]
                if len(occ) == 0:
                    continue
                entry = C[occ + 1]
                out = np.sign(C[occ + 5] - entry)
                sgn = dir_sign[pid]
                pos_all = (out == sgn)
                ties_all = (out == 0)
                conf = (C[occ + 1] > C[occ]) if sgn == 1 else (C[occ + 1] < C[occ])
                for sc in scopes:
                    acc = per_tf[tf][pid][sc]
                    acc["base_up"] += b_up; acc["base_down"] += b_dn
                    A = acc["A"]; B = acc["B"]
                    A["n_occ"] += len(occ)
                    A["n"] += int(len(out)); A["pos"] += int(pos_all.sum()); A["ties"] += int(ties_all.sum())
                    B["n_occ"] += int(conf.sum())
                    outB = out[conf]
                    B["n"] += int(len(outB)); B["pos"] += int((outB == sgn).sum()); B["ties"] += int((outB == 0).sum())
            if (ci + 1) % 50 == 0:
                print(f"  {tf}: {ci+1}/200 coins", flush=True)
        # finalize TF
        for pid in NON_NEUT:
            for sc in ("global", "btc"):
                acc = per_tf[tf][pid][sc]
                for arm in ("A", "B"):
                    a = acc[arm]
                    denom = a["n"] - a["ties"]
                    a["win"] = (a["pos"] / denom) if denom else None
                    tot = acc["base_up"] + acc["base_down"]
                    a["base"] = ((acc["base_up"] if DIRECTION[pid] == "up" else acc["base_down"]) / tot) if tot else None
                    a["base_n"] = tot
                if acc["B"]["n_occ"] > acc["A"]["n_occ"]:
                    results["monotonicity_violations"].append(
                        f"{tf} {pid} {sc}: n_B_occ {acc['B']['n_occ']} > n_A_occ {acc['A']['n_occ']}")
                acc["confirmation_rate"] = (acc["B"]["n_occ"] / acc["A"]["n_occ"]) if acc["A"]["n_occ"] else None
        # store into results structure
        results["patterns"].setdefault(tf, {})
        for pid in NON_NEUT:
            results["patterns"][tf][pid] = {
                "name": v2lib.PNAME[pid], "class": v2lib.PCLASS[pid],
                "direction": DIRECTION[pid],
                "global": {"arm_a": per_tf[tf][pid]["global"]["A"],
                           "arm_b": per_tf[tf][pid]["global"]["B"],
                           "confirmation_rate": per_tf[tf][pid]["global"]["confirmation_rate"]},
                "btc": {"arm_a": per_tf[tf][pid]["btc"]["A"],
                        "arm_b": per_tf[tf][pid]["btc"]["B"],
                        "confirmation_rate": per_tf[tf][pid]["btc"]["confirmation_rate"]},
            }
        with open(OUT, "w") as f:
            json.dump(results, f, indent=1)
        print(f"DONE {tf} (partial saved)", flush=True)

    # pooled across TFs: sum counts
    for pid in NON_NEUT:
        results["pooled"][pid] = {
            "name": v2lib.PNAME[pid], "class": v2lib.PCLASS[pid],
            "direction": DIRECTION[pid],
            "global": {}, "btc": {},
        }
        for sc in ("global", "btc"):
            for arm in ("A", "B"):
                n_occ = sum(per_tf[tf][pid][sc][arm]["n_occ"] for tf in TFS)
                n = sum(per_tf[tf][pid][sc][arm]["n"] for tf in TFS)
                pos = sum(per_tf[tf][pid][sc][arm]["pos"] for tf in TFS)
                ties = sum(per_tf[tf][pid][sc][arm]["ties"] for tf in TFS)
                # base: pooled base rate = weighted by base_n
                bnum = 0; bden = 0
                for tf in TFS:
                    acc = per_tf[tf][pid][sc]
                    tot = acc["base_up"] + acc["base_down"]
                    bnum += (acc["base_up"] if DIRECTION[pid] == "up" else acc["base_down"])
                    bden += tot
                denom = n - ties
                results["pooled"][pid][sc][f"arm_{arm.lower()}"] = {
                    "n_occ": n_occ, "n": n, "pos": pos, "ties": ties,
                    "win": (pos / denom) if denom else None,
                    "base": (bnum / bden) if bden else None, "base_n": bden}
            nA = results["pooled"][pid][sc]["arm_a"]["n_occ"]
            nB = results["pooled"][pid][sc]["arm_b"]["n_occ"]
            results["pooled"][pid][sc]["confirmation_rate"] = (nB / nA) if nA else None
            if nB > nA:
                results["monotonicity_violations"].append(f"pooled {pid} {sc}: n_B > n_A")
    results["pooled_caveat"] = ("Pooled rows sum the six timeframe counts, so one "
        "pattern occurrence can be counted up to six times (once per timeframe); "
        "pooled win% is a count-weighted average across timeframes, not an "
        "independent sample.")
    with open(OUT, "w") as f:
        json.dump(results, f, indent=1)
    print("ALL DONE", flush=True)
    print(f"monotonicity violations: {len(results['monotonicity_violations'])}", flush=True)

if __name__ == "__main__":
    main()
