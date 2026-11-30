#!/usr/bin/env python3
"""Retest worker for book v2: timeframes 1d and 3d only, 200 full-window coins.

Uses ONLY v2lib.load_coin / detect_all / prep / with_mask / outcome_stats
(+ volume_report). Arms: WITHOUT (shape), WITH-FULL, WITH-GATES.
Scopes: GLOBAL (200 pooled) and BTC only.
Primary outcome: sign of C[i+4]-C[i], ties excluded from num+denom.
Base rate: unconditional P(direction) over same scope/TF/window.
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v2lib

OUTDIR = HERE
NEUT = {"A01", "A03", "C11", "C12", "C29"}
DIR_OF_CLASS = {"BULL": "up", "CONT-BULL": "up", "BEAR": "down",
                "CONT-BEAR": "down", "NEUT": "none"}


def base_counts(C, t, step):
    """Pooled unconditional 4-bar outcome counts for one coin series."""
    C = np.asarray(C, dtype=float); t = np.asarray(t, dtype=np.int64)
    idx = np.arange(0, len(C) - 4)
    if len(idx) == 0:
        return 0, 0, 0
    ok = (t[idx + 4] - t[idx] == 4 * step)
    idx = idx[ok]
    s = np.sign(C[idx + 4] - C[idx])
    return int((s == 1).sum()), int((s == -1).sum()), int((s == 0).sum())


def run_tf(tf):
    step = v2lib.TF_STEPS[tf]
    coins = list(v2lib.COINS_200)
    assert len(coins) == 200, len(coins)
    bars_per_coin = {}
    vol_not_ok = []
    total_bars = 0

    # pooled base counts
    g_up = g_dn = g_ties = 0
    b_up = b_dn = b_ties = 0

    # accumulators: pid -> scope -> arm -> dict
    acc = {}
    for pid in v2lib.PIDS:
        acc[pid] = {
            scope: {arm: {"n_occ": 0, "n": 0, "pos": 0, "ties": 0,
                          "up": 0, "down": 0}
                    for arm in ("without", "full", "gates")}
            for scope in ("global", "btc")}

    for ci, coin in enumerate(coins):
        t, O, H, L, C, V = v2lib.load_coin(coin, tf)
        bars_per_coin[coin] = int(len(C))
        total_bars += int(len(C))
        rep = v2lib.volume_report(t, O, H, L, C, V)
        if not rep["volume_ok"]:
            vol_not_ok.append(coin)
        up, dn, ti = base_counts(C, t, step)
        g_up += up; g_dn += dn; g_ties += ti
        is_btc = (coin == "BTC")
        if is_btc:
            b_up, b_dn, b_ties = up, dn, ti
        ctx = v2lib.prep(t, O, H, L, C, V, step)
        shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
        for pid in v2lib.PIDS:
            direction = DIR_OF_CLASS[v2lib.PCLASS[pid]]
            full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t,
                                          step_ms=step, shape=shapes[pid],
                                          ctx=ctx)
            masks = {"without": shapes[pid], "full": full, "gates": gates}
            for arm, mask in masks.items():
                st = v2lib.outcome_stats(mask, C, t, step, direction)
                for scope in ("global", "btc"):
                    if scope == "btc" and not is_btc:
                        continue
                    a = acc[pid][scope][arm]
                    a["n_occ"] += st["n_occurrences"]
                    a["n"] += st["n"]
                    a["ties"] += st["ties"]
                    a["up"] += st["up_count"]
                    a["down"] += st["down_count"]
                    if st["pos"] is not None:
                        a["pos"] += st["pos"]
        if (ci + 1) % 50 == 0:
            print(f"  {tf}: {ci+1}/200 coins done", flush=True)

    def arm_out(pid, scope, arm):
        a = acc[pid][scope][arm]
        n, ties = a["n"], a["ties"]
        denom = n - ties
        is_neut = pid in NEUT
        if scope == "global":
            bu, bd = g_up, g_dn
        else:
            bu, bd = b_up, b_dn
        out = {"n_occ": a["n_occ"], "n": n, "ties": ties}
        if is_neut:
            out["pos"] = None
            out["win_pct"] = None
            out["base_pct"] = None
            out["up_pct"] = (a["up"] / denom) if denom else None
            out["down_pct"] = (a["down"] / denom) if denom else None
            out["base_up_pct"] = (bu / (bu + bd)) if (bu + bd) else None
            out["base_down_pct"] = (bd / (bu + bd)) if (bu + bd) else None
        else:
            direction = DIR_OF_CLASS[v2lib.PCLASS[pid]]
            base = (bu / (bu + bd)) if direction == "up" else (bd / (bu + bd))
            out["pos"] = a["pos"]
            out["win_pct"] = (a["pos"] / denom) if denom else None
            out["base_pct"] = base if (bu + bd) else None
        return out

    patterns = {}
    for pid in v2lib.PIDS:
        patterns[pid] = {
            "name": v2lib.PNAME[pid],
            "class": v2lib.PCLASS[pid],
            "direction": DIR_OF_CLASS[v2lib.PCLASS[pid]],
            "neut": pid in NEUT,
            "global": {arm: arm_out(pid, "global", arm)
                       for arm in ("without", "full", "gates")},
            "btc": {arm: arm_out(pid, "btc", arm)
                    for arm in ("without", "full", "gates")},
        }

    result = {
        "timeframe": tf,
        "coins": 200,
        "coin_list": coins,
        "bars_per_coin": bars_per_coin,
        "base_rates": {
            "global": {"up_4bar": (g_up / (g_up + g_dn)) if (g_up + g_dn) else None,
                       "n_4bar": g_up + g_dn + g_ties},
            "BTC": {"up_4bar": (b_up / (b_up + b_dn)) if (b_up + b_dn) else None,
                    "n_4bar": b_up + b_dn + b_ties},
        },
        "patterns": patterns,
    }
    path = os.path.join(OUTDIR, f"results_{tf}.json")
    with open(path, "w") as f:
        json.dump(result, f, indent=1)
    print(f"{tf}: wrote {path} total_bars={total_bars} "
          f"vol_not_ok={vol_not_ok} base_global_up={result['base_rates']['global']['up_4bar']:.4f} "
          f"base_btc_up={result['base_rates']['BTC']['up_4bar']:.4f}", flush=True)
    return result, total_bars, vol_not_ok


def main():
    for tf in ("1d", "3d"):
        print(f"=== running {tf} ===", flush=True)
        run_tf(tf)


if __name__ == "__main__":
    main()
