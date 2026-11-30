#!/usr/bin/env python3
"""v2 retest worker: 15m and 1h, 100 patterns, GLOBAL + BTC, WITHOUT / FULL / GATES.
Uses only v2lib public API. Aggregates per-coin counts with numpy (no
outcome_stats per coin/pattern — same arithmetic, verified against it).
"""
import sys, os, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v2lib

OUTDIR = HERE
NEUT = {"A01", "A03", "C11", "C12", "C29"}

def arm_stats(mask, valid4, sgn4, direction):
    """direction 'up'/'down'/'none'. Returns dict per task schema (fractions)."""
    n_occ = int(mask.sum())
    m = mask & valid4
    n = int(m.sum())
    s = sgn4[m]
    up_c = int((s == 1).sum()); dn_c = int((s == -1).sum()); ties = int((s == 0).sum())
    denom = n - ties
    d = {"n_occ": n_occ, "n": n, "ties": ties}
    if direction == "none":
        d["pos"] = None
        d["win_pct"] = None
        d["up_pct"] = (up_c / denom) if denom else None
        d["down_pct"] = (dn_c / denom) if denom else None
        d["up_count"] = up_c; d["down_count"] = dn_c
        d["base_pct"] = None
    else:
        pos = up_c if direction == "up" else dn_c
        d["pos"] = pos
        d["win_pct"] = (pos / denom) if denom else None
        d["up_pct"] = (up_c / denom) if denom else None
        d["down_pct"] = (dn_c / denom) if denom else None
        d["up_count"] = up_c; d["down_count"] = dn_c
        # base filled in by caller (scope base in pattern direction)
    return d

def run_tf(tf):
    step = v2lib.TF_STEPS[tf]
    t0 = time.time()
    coins = list(v2lib.COINS_200)
    bars_per_coin = {}
    vol_bad = []
    # accumulators: per pid, per scope, per arm -> [n_occ, n, pos_up, pos_dn, ties]
    # store as dict of lists
    acc = {}   # (pid, scope, arm) -> [n_occ, n, up_c, dn_c, ties]
    for pid in v2lib.PIDS:
        for scope in ("global", "btc"):
            for arm in ("without", "full", "gates"):
                acc[(pid, scope, arm)] = [0, 0, 0, 0, 0]
    base = {"global": [0, 0, 0], "BTC": [0, 0, 0]}  # up, dn, ties (valid outcomes)
    total_bars = 0
    ckpt_path = os.path.join(OUTDIR, f"ckpt_{tf}.json")
    done_coins = set()
    if os.path.exists(ckpt_path):
        with open(ckpt_path) as f:
            ck = json.load(f)
        bars_per_coin = ck["bars_per_coin"]; vol_bad = ck["vol_bad"]
        total_bars = ck["total_bars"]
        for k, v in ck["acc"].items():
            pid, scope, arm = k.split("|")
            acc[(pid, scope, arm)] = v
        base = ck["base"]
        done_coins = set(ck["done_coins"])
        print(f"[{tf}] RESUMED from checkpoint: {len(done_coins)} coins done", flush=True)
    for ci, coin in enumerate(coins):
        if coin in done_coins:
            continue
        t, O, H, L, C, V = v2lib.load_coin(coin, tf)
        bars_per_coin[coin] = int(len(C))
        total_bars += int(len(C))
        rep = v2lib.volume_report(t, O, H, L, C, V)
        if not rep["volume_ok"]:
            vol_bad.append(coin)
        ctx = v2lib.prep(t, O, H, L, C, V, step)
        shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
        n = len(C)
        valid4 = np.zeros(n, dtype=bool)
        valid4[:-4] = (t[4:] - t[:-4] == 4 * step)
        sgn4 = np.zeros(n, dtype=np.int8)
        diff = C[4:] - C[:-4]
        sgn4[:-4] = np.sign(diff).astype(np.int8)
        # base counts for this coin
        up_c = int((sgn4[valid4] == 1).sum()); dn_c = int((sgn4[valid4] == -1).sum())
        ti_c = int((sgn4[valid4] == 0).sum())
        base["global"][0] += up_c; base["global"][1] += dn_c; base["global"][2] += ti_c
        if coin == "BTC":
            base["BTC"] = [up_c, dn_c, ti_c]
        scopes = ["global"] + (["btc"] if coin == "BTC" else [])
        for pid in v2lib.PIDS:
            shape = shapes[pid]
            full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t, step_ms=step,
                                          shape=shape, ctx=ctx)
            for arm, mask in (("without", shape), ("full", full), ("gates", gates)):
                m = mask & valid4
                nn = int(m.sum())
                if nn == 0 and int(mask.sum()) == 0:
                    # still need n_occ (0) — counts below handle it
                    pass
                s = sgn4[m]
                u = int((s == 1).sum()); dnc = int((s == -1).sum()); ti = int((s == 0).sum())
                for scope in scopes:
                    a = acc[(pid, scope, arm)]
                    a[0] += int(mask.sum()); a[1] += nn; a[2] += u; a[3] += dnc; a[4] += ti
        if (ci + 1) % 25 == 0 or ci == len(coins) - 1:
            print(f"[{tf}] {ci+1}/{len(coins)} coins, {time.time()-t0:.0f}s", flush=True)
            with open(ckpt_path, "w") as f:
                json.dump({"bars_per_coin": bars_per_coin, "vol_bad": vol_bad,
                           "total_bars": total_bars,
                           "acc": {"|".join(k): v for k, v in acc.items()},
                           "base": base,
                           "done_coins": sorted(done_coins | {c for c in coins[:ci+1]})}, f)

    def build_arm(a, direction):
        n_occ, n, u, dnc, ti = a
        denom = n - ti
        out = {"n_occ": n_occ, "n": n, "ties": ti,
               "up_count": u, "down_count": dnc,
               "up_pct": (u / denom) if denom else None,
               "down_pct": (dnc / denom) if denom else None}
        if direction == "none":
            out["pos"] = None; out["win_pct"] = None; out["base_pct"] = None
        else:
            pos = u if direction == "up" else dnc
            out["pos"] = pos
            out["win_pct"] = (pos / denom) if denom else None
        return out

    def base_rates(scope):
        u, dnc, ti = base[scope]
        denom = u + dnc
        return {"up_4bar": (u / denom) if denom else None,
                "down_4bar": (dnc / denom) if denom else None,
                "n_4bar": u + dnc + ti, "ties_4bar": ti,
                "up_count": u, "down_count": dnc}

    br = {"global": base_rates("global"), "BTC": base_rates("BTC")}
    patterns = {}
    for pid in v2lib.PIDS:
        direction = v2lib._CHECKLIST[pid]["direction"]  # up/down/none
        neut = direction == "none"
        assert neut == (pid in NEUT), f"NEUT mismatch {pid} {direction}"
        entry = {"name": v2lib.PNAME[pid], "class": v2lib.PCLASS[pid],
                 "direction": direction, "neut": neut}
        for scope, skey in (("global", "global"), ("btc", "BTC")):
            sbase = br[skey]
            scope_entry = {}
            for arm in ("without", "full", "gates"):
                a = build_arm(acc[(pid, scope, arm)], direction)
                if not neut:
                    a["base_pct"] = sbase["up_4bar"] if direction == "up" else sbase["down_4bar"]
                scope_entry[arm] = a
            entry[scope] = scope_entry
        patterns[pid] = entry

    out = {"timeframe": tf, "coins": 200, "coin_list": coins,
           "bars_per_coin": bars_per_coin, "base_rates": br,
           "patterns": patterns,
           "total_bars": total_bars, "volume_ok_false": vol_bad}
    path = os.path.join(OUTDIR, f"results_{tf}.json")
    with open(path, "w") as f:
        json.dump(out, f)
    print(f"[{tf}] DONE total_bars={total_bars} vol_bad={vol_bad} "
          f"elapsed={time.time()-t0:.0f}s -> {path}", flush=True)
    if os.path.exists(ckpt_path):
        os.remove(ckpt_path)
    return path

if __name__ == "__main__":
    tfs = sys.argv[1:] or ["15m", "1h"]
    for tf in tfs:
        run_tf(tf)
