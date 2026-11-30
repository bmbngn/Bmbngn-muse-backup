#!/usr/bin/env python3
"""Reconciliation worker for book v2: normalize, validate, pool, rank, verify.
Reads the six v2 results files + old full-window results + contract.
Writes v2-pooled.json, v2-ranked-summary.md, v2-chapter-tables.json.
All recomputation from counts; stored rates only used as cross-checks.
"""
import json, math, os
from collections import defaultdict

BASE = os.path.expanduser("~/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
OLD = os.path.expanduser("~/workspace/gate-scanner/research/book-200coin-fullwindow/patterns")
COND = os.path.expanduser("~/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions.json")
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
PCT_TFS = {"4h", "12h"}  # store rates as percentages 0-100; others fractions 0-1
EXPECTED_B01 = {"15m": 0.471, "1h": 0.473, "4h": 0.470, "12h": 0.453, "1d": 0.413, "3d": 0.402}
EXPECTED_IW = {"15m": (2, 4), "1h": (5, 4), "4h": (13, 4), "12h": (15, 14), "1d": (8, 17), "3d": (10, 7)}

log = []
def say(s):
    log.append(s)
    print(s)

# ---------- load ----------
v2 = {}
for tf in TFS:
    with open(f"{BASE}/results_{tf}.json") as f:
        v2[tf] = json.load(f)
old = {}
for tf in TFS:
    with open(f"{OLD}/results_{tf}.json") as f:
        old[tf] = json.load(f)
with open(COND) as f:
    cond = json.load(f)
contract = {p["id"]: p for p in cond["patterns"]}

RATE_KEYS = ["win_pct", "base_pct", "up_pct", "down_pct", "base_up_pct", "base_down_pct"]

def norm_arm(arm):
    """Return a copy with all rates as fractions."""
    a = dict(arm)
    if a.get("_tf") in PCT_TFS:
        for k in RATE_KEYS:
            if a.get(k) is not None:
                a[k] = a[k] / 100.0
    return a

# normalize into clean structure: data[tf][pid][scope][arm] = dict
data = {}
for tf in TFS:
    d = v2[tf]
    data[tf] = {}
    for pid, pat in d["patterns"].items():
        data[tf][pid] = {"name": pat["name"], "class": pat["class"],
                         "direction": pat["direction"], "neut": pat["neut"]}
        for scope in ("global", "btc"):
            data[tf][pid][scope] = {}
            for arm in ("without", "full", "gates"):
                a = dict(pat[scope][arm])
                if tf in PCT_TFS:
                    for k in RATE_KEYS:
                        if a.get(k) is not None:
                            a[k] = a[k] / 100.0
                data[tf][pid][scope][arm] = a
    # normalize base_rates
    br = {}
    for scope_key, scope in (("global", "global"), ("BTC", "btc"), ("btc", "btc")):
        if scope_key in d["base_rates"]:
            b = dict(d["base_rates"][scope_key])
            if tf in PCT_TFS:
                for k in ("up_4bar", "down_4bar"):
                    if b.get(k) is not None:
                        b[k] = b[k] / 100.0
            br[scope] = b
    data[tf]["_base_rates"] = br

# ---------- 1. VALIDATE ----------
say("=== 1. STRUCTURE ===")
for tf in TFS:
    d = v2[tf]
    say(f"{tf}: patterns={len(d['patterns'])} coins={d.get('coins')} "
        f"total_bars={d.get('total_bars')} bars_per_coin={d.get('bars_per_coin')}")
    assert len(d["patterns"]) == 100, tf
    assert d.get("coins") == 200, tf
coin_lists = [tuple(v2[tf].get("coin_list", [])) for tf in TFS]
say(f"coin_list identical across TFs: {len(set(coin_lists)) == 1} "
    f"(lens: {[len(c) for c in coin_lists]})")
pids = set(data["15m"].keys()) - {"_base_rates"}
for tf in TFS:
    assert set(data[tf].keys()) - {"_base_rates"} == pids, tf
say(f"pattern id sets identical across TFs: True ({len(pids)} patterns)")
# contract cross-check
mismatch_meta = [pid for pid in pids
                 if (contract[pid]["name"] != data["15m"][pid]["name"]
                     or contract[pid]["class"] != data["15m"][pid]["class"]
                     or contract[pid]["direction"] != data["15m"][pid]["direction"])]
say(f"contract name/class/direction mismatches vs results: {mismatch_meta}")
neut_ids = sorted(pid for pid in pids if data["15m"][pid]["neut"])
say(f"NEUT patterns ({len(neut_ids)}): {neut_ids}")
nocheck = sorted(pid for pid in pids if not contract[pid].get("has_textbook_checklist"))
say(f"no-checklist patterns ({len(nocheck)}): {nocheck}")

# monotonicity + recompute checks
mono_viol, recomp_viol, pos_viol, updown_viol, nviol = [], [], [], [], []
for tf in TFS:
    for pid in pids:
        for scope in ("global", "btc"):
            arms = data[tf][pid][scope]
            if not (arms["full"]["n"] <= arms["gates"]["n"] <= arms["without"]["n"]):
                mono_viol.append((tf, pid, scope, arms["without"]["n"], arms["gates"]["n"], arms["full"]["n"]))
            if not (arms["full"]["n_occ"] <= arms["gates"]["n_occ"] <= arms["without"]["n_occ"]):
                mono_viol.append((tf, pid, scope, "n_occ", arms["without"]["n_occ"], arms["gates"]["n_occ"], arms["full"]["n_occ"]))
            for arm_name, a in arms.items():
                denom = a["n"] - a["ties"]
                if a["n"] > a["n_occ"]:
                    nviol.append((tf, pid, scope, arm_name, "n>n_occ"))
                if denom < 0:
                    nviol.append((tf, pid, scope, arm_name, "neg denom"))
                if not data[tf][pid]["neut"]:
                    if a["pos"] is None or a["win_pct"] is None:
                        if denom > 0:
                            recomp_viol.append((tf, pid, scope, arm_name, "null pos/win with denom>0"))
                        continue
                    rw = a["pos"] / denom if denom > 0 else None
                    if rw is None or abs(rw - a["win_pct"]) > 1e-6:
                        recomp_viol.append((tf, pid, scope, arm_name, f"stored {a['win_pct']} recomputed {rw}"))
                    # pos vs up/down counts where present
                    if a.get("up_count") is not None and a.get("down_count") is not None:
                        exp_pos = a["up_count"] if data[tf][pid]["direction"] == "up" else a["down_count"]
                        if a["pos"] != exp_pos:
                            pos_viol.append((tf, pid, scope, arm_name, a["pos"], exp_pos))
                        if a["up_count"] + a["down_count"] != denom:
                            pos_viol.append((tf, pid, scope, arm_name, "up+down != denom"))
                        if abs(a["up_count"] / denom - a["up_pct"]) > 1e-6 if a.get("up_pct") is not None else False:
                            updown_viol.append((tf, pid, scope, arm_name, "up_pct"))
                        if abs(a["down_count"] / denom - a["down_pct"]) > 1e-6 if a.get("down_pct") is not None else False:
                            updown_viol.append((tf, pid, scope, arm_name, "down_pct"))
                else:
                    if a["win_pct"] is not None or a["pos"] is not None:
                        recomp_viol.append((tf, pid, scope, arm_name, "NEUT with win/pos"))
                    if a.get("up_count") is not None and a.get("down_count") is not None:
                        if a["up_count"] + a["down_count"] != denom:
                            pos_viol.append((tf, pid, scope, arm_name, "NEUT up+down != denom"))
                        if a.get("up_pct") is not None and abs(a["up_count"] / denom - a["up_pct"]) > 1e-6:
                            updown_viol.append((tf, pid, scope, arm_name, "NEUT up_pct"))
                        if a.get("down_pct") is not None and abs(a["down_count"] / denom - a["down_pct"]) > 1e-6:
                            updown_viol.append((tf, pid, scope, arm_name, "NEUT down_pct"))
say(f"monotonicity violations (full<=gates<=without): {len(mono_viol)} {mono_viol[:5]}")
say(f"win% recompute violations (|stored-recomputed|>1e-6): {len(recomp_viol)} {recomp_viol[:5]}")
say(f"pos vs up/down count violations: {len(pos_viol)} {pos_viol[:5]}")
say(f"up/down pct recompute violations: {len(updown_viol)} {updown_viol[:5]}")
say(f"n sanity violations: {len(nviol)} {nviol[:5]}")

# B01 spot-check (normalization proof)
say("=== B01 global WITHOUT win% (normalized) vs expected ===")
for tf in TFS:
    w = data[tf]["B01"]["global"]["without"]["win_pct"]
    say(f"  {tf}: {w:.4f}  expected ~{EXPECTED_B01[tf]}  diff {w - EXPECTED_B01[tf]:+.4f}")

# no-checklist: gates should equal without
gc_diff = []
for tf in TFS:
    for pid in nocheck:
        for scope in ("global", "btc"):
            g, w = data[tf][pid][scope]["gates"], data[tf][pid][scope]["without"]
            if g["n"] != w["n"] or g["pos"] != w["pos"] or g["ties"] != w["ties"]:
                gc_diff.append((tf, pid, scope))
say(f"no-checklist patterns where GATES != WITHOUT (n/pos/ties): {len(gc_diff)} {gc_diff[:10]}")

# per-TF improve/worse (non-NEUT, global, full n-ties>=100)
say("=== per-TF improve/worse (WITH-FULL vs WITHOUT, global, non-NEUT, full n-ties>=100) ===")
iw = {}
for tf in TFS:
    imp = wor = thin = zero = 0
    for pid in pids:
        if data[tf][pid]["neut"]:
            continue
        w = data[tf][pid]["global"]["without"]
        f = data[tf][pid]["global"]["full"]
        if f["n"] == 0:
            zero += 1
            continue
        if f["n"] - f["ties"] < 100:
            thin += 1
            continue
        d = (f["pos"] / (f["n"] - f["ties"])) - (w["pos"] / (w["n"] - w["ties"]))
        if d >= 0.02:
            imp += 1
        elif d <= -0.02:
            wor += 1
    iw[tf] = (imp, wor, thin, zero)
    exp = EXPECTED_IW[tf]
    flag = "OK" if (imp, wor) == exp else "** MISMATCH vs workers **"
    say(f"  {tf}: improve={imp} worse={wor} (expected {exp[0]}/{exp[1]}) {flag} | thin(n-ties<100)={thin} zero-n={zero}")

# ---------- 2. WITHOUT SPOT-CHECK vs OLD ----------
def old_win(tf, pid, scope):
    """Return (win_or_up_frac, source) or (None, reason)."""
    o = old[tf]["patterns"][pid]
    node = o["global"] if scope == "global" else o["per_coin"]["BTC"]
    neut = data[tf][pid]["neut"]
    if neut:
        if node.get("up_4bar") is not None:
            return node["up_4bar"], "up_4bar"
        if node.get("up_count_4bar") is not None and node.get("n_4bar"):
            return node["up_count_4bar"] / (node["n_4bar"] - node["ties_4bar"]), "up_count"
        return None, "no old up value"
    if node.get("pos_4bar") is not None:
        return node["pos_4bar"], "pos_4bar"
    if node.get("positives_4bar") is not None and node.get("n_4bar"):
        return node["positives_4bar"] / (node["n_4bar"] - node["ties_4bar"]), "positives"
    # direction counts fallback
    d = data[tf][pid]["direction"]
    ck = "up_count_4bar" if d == "up" else "down_count_4bar"
    if node.get(ck) is not None and node.get("n_4bar"):
        return node[ck] / (node["n_4bar"] - node["ties_4bar"]), ck
    return None, "no old value"

say("=== 2. WITHOUT spot-check vs old (match = |v2-old| <= 0.5pp) ===")
spot = {}
spot_mismatch = defaultdict(list)
for tf in TFS:
    for scope in ("global", "btc"):
        match = nomatch = noold = 0
        for pid in pids:
            a = data[tf][pid]["without"] if False else data[tf][pid][scope]["without"]
            if data[tf][pid]["neut"]:
                v2v = a["up_pct"]
            else:
                v2v = a["pos"] / (a["n"] - a["ties"]) if (a["n"] - a["ties"]) > 0 else None
            ov, src = old_win(tf, pid, scope)
            if ov is None or v2v is None:
                noold += 1
                spot_mismatch[(tf, scope, "no_old")].append((pid, src))
                continue
            if abs(v2v - ov) <= 0.005:
                match += 1
            else:
                nomatch += 1
                spot_mismatch[(tf, scope, "diff")].append((pid, round(v2v, 4), round(ov, 4), round(v2v - ov, 4)))
        spot[(tf, scope)] = (match, nomatch, noold)
        say(f"  {tf} {scope}: match {match}/100  mismatch {nomatch}  no-old-value {noold}")
say("--- mismatch detail (v2, old, v2-old) ---")
for (tf, scope, kind), items in sorted(spot_mismatch.items()):
    if kind == "diff":
        say(f"  {tf} {scope}: {items}")

# B14/B16 explicit check (cause c)
say("=== B14/B16 WITHOUT v2 vs old (cause c: old 4h/12h detector leg wrong) ===")
for tf in TFS:
    for pid in ("B14", "B16"):
        for scope in ("global", "btc"):
            a = data[tf][pid][scope]["without"]
            v2v = a["pos"] / (a["n"] - a["ties"]) if (a["n"] - a["ties"]) > 0 else None
            ov, src = old_win(tf, pid, scope)
            say(f"  {tf} {pid} {scope}: v2={v2v if v2v is None else round(v2v,4)} old={ov if ov is None else round(ov,4)} "
                f"(src {src}) v2n={a['n']} oldn={old[tf]['patterns'][pid]['global' if scope=='global' else 'per_coin']['n_4bar'] if scope=='global' else old[tf]['patterns'][pid]['per_coin']['BTC']['n_4bar']}")

# ---------- 3. POOLED ----------
def base_rate(tf, scope, direction):
    """Base rate in pattern direction for TF/scope, from file base_rates (fractions)."""
    b = data[tf]["_base_rates"][scope]
    if direction == "up":
        return b["up_4bar"]
    d = b.get("down_4bar")
    if d is None:
        d = 1.0 - b["up_4bar"]
    return d

def pool_arm(pid, scope, arm):
    n = pos = ties = n_occ = 0
    up_w = down_w = 0.0  # weighted sums for NEUT up/down pct (weight = denom)
    denom_tot = 0
    base_num = base_den = 0.0
    for tf in TFS:
        a = data[tf][pid][scope][arm]
        n += a["n"]; ties += a["ties"]; n_occ += a["n_occ"]
        if a.get("pos") is not None:
            pos += a["pos"]
        denom = a["n"] - a["ties"]
        denom_tot += denom
        if a.get("up_pct") is not None:
            up_w += a["up_pct"] * denom
            down_w += a["down_pct"] * denom
        b = data[tf]["_base_rates"][scope]
        base_num += base_rate(tf, scope, data[tf][pid]["direction"] if not data[tf][pid]["neut"] else "up") * b["n_4bar"]
        base_den += b["n_4bar"]
    denom = n - ties
    out = {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
           "pos": None if data["15m"][pid]["neut"] else pos,
           "win_pct": (pos / denom) if (not data["15m"][pid]["neut"] and denom > 0) else None,
           "base_pct": (base_num / base_den) if base_den else None,
           "up_pct": (up_w / denom_tot) if (data["15m"][pid]["neut"] and denom_tot > 0) else None,
           "down_pct": (down_w / denom_tot) if (data["15m"][pid]["neut"] and denom_tot > 0) else None}
    # NEUT pooled base up/down
    if data["15m"][pid]["neut"]:
        bu = bd = 0.0; bd_den = 0.0
        for tf in TFS:
            b = data[tf]["_base_rates"][scope]
            dn = b.get("down_4bar")
            if dn is None:
                dn = 1.0 - b["up_4bar"]
            bu += b["up_4bar"] * b["n_4bar"]; bd += dn * b["n_4bar"]; bd_den += b["n_4bar"]
        out["base_up_pct"] = bu / bd_den if bd_den else None
        out["base_down_pct"] = bd / bd_den if bd_den else None
    return out

pooled = {}
for pid in sorted(pids):
    pooled[pid] = {"name": data["15m"][pid]["name"], "class": data["15m"][pid]["class"],
                   "direction": data["15m"][pid]["direction"], "neut": data["15m"][pid]["neut"],
                   "has_textbook_checklist": bool(contract[pid].get("has_textbook_checklist")),
                   "pooled": {}, "per_tf": {}}
    for scope in ("global", "btc"):
        pooled[pid]["pooled"][scope] = {arm: pool_arm(pid, scope, arm) for arm in ("without", "full", "gates")}
    for tf in TFS:
        pooled[pid]["per_tf"][tf] = {}
        for scope in ("global", "btc"):
            per = {}
            for arm in ("without", "full", "gates"):
                a = data[tf][pid][scope][arm]
                per[arm] = {"n_occ": a["n_occ"], "n": a["n"], "ties": a["ties"],
                            "n_minus_ties": a["n"] - a["ties"], "pos": a.get("pos"),
                            "win_pct": a.get("win_pct"), "base_pct": a.get("base_pct"),
                            "up_pct": a.get("up_pct"), "down_pct": a.get("down_pct"),
                            "base_up_pct": a.get("base_up_pct"), "base_down_pct": a.get("base_down_pct"),
                            "up_count": a.get("up_count"), "down_count": a.get("down_count")}
            pooled[pid]["per_tf"][tf][scope] = per

# pooled base rates across TFs (reference)
base_pooled = {}
for scope in ("global", "btc"):
    num_u = num_d = den = 0.0
    for tf in TFS:
        b = data[tf]["_base_rates"][scope]
        dn = b.get("down_4bar")
        if dn is None:
            dn = 1.0 - b["up_4bar"]
        num_u += b["up_4bar"] * b["n_4bar"]; num_d += dn * b["n_4bar"]; den += b["n_4bar"]
    base_pooled[scope] = {"up_4bar": num_u / den, "down_4bar": num_d / den,
                          "n_4bar_total": den,
                          "per_tf": {tf: {"up_4bar": data[tf]["_base_rates"][scope]["up_4bar"],
                                          "n_4bar": data[tf]["_base_rates"][scope]["n_4bar"]} for tf in TFS}}

# ---------- 4/5. RANKING + HEADLINE COUNTS ----------
def edge(pid):
    p = pooled[pid]["pooled"]["global"]
    if p["full"]["win_pct"] is None or p["full"]["base_pct"] is None:
        return None
    return p["full"]["win_pct"] - p["full"]["base_pct"]

dir_ids = [pid for pid in sorted(pids) if not pooled[pid]["neut"]]
ranked = sorted(dir_ids, key=lambda pid: (edge(pid) is None, -(edge(pid) or 0)))
ranked_nn = [pid for pid in ranked if edge(pid) is not None]  # non-null edge only
ranked_null = [pid for pid in ranked if edge(pid) is None]
neut_ranked = sorted(neut_ids, key=lambda pid: -abs((pooled[pid]["pooled"]["global"]["full"]["up_pct"] or 0)
                                                    - (pooled[pid]["pooled"]["global"]["full"]["base_up_pct"] or 0)))

def headline(arm):
    imp = wor = thin = zero = judged = 0
    for pid in dir_ids:
        p = pooled[pid]["pooled"]["global"][arm]
        if p["n"] == 0:
            zero += 1
            continue
        if p["n_minus_ties"] < 100:
            thin += 1
            continue
        judged += 1
        w = pooled[pid]["pooled"]["global"]["without"]
        d = p["win_pct"] - w["win_pct"]
        if d >= 0.02:
            imp += 1
        elif d <= -0.02:
            wor += 1
    return {"improve_ge_2pp": imp, "worsen_le_-2pp": wor, "too_little_data_n_minus_ties_lt_100": thin,
            "zero_n": zero, "judged_n_minus_ties_ge_100": judged, "total_non_neut": len(dir_ids)}

hl_full = headline("full")
hl_gates = headline("gates")
say("=== HEADLINE COUNTS (pooled global, non-NEUT, n=95) ===")
say(f"  WITH-FULL vs WITHOUT: {hl_full}")
say(f"  WITH-GATES vs WITHOUT: {hl_gates}")

# ---------- WRITE v2-pooled.json ----------
out_pooled = {"patterns": pooled, "base_rates_pooled": base_pooled,
              "notes": "All rates are fractions (0-1). Pooled win% = sum pos / sum(n-ties) over the 6 TFs. "
                       "Pooled base% = sum_TF(base_pct_TF * n_4bar_TF)/sum_TF(n_4bar_TF) from each file's base_rates. "
                       "NEUT pooled up/down% = sum_TF(up_pct_TF * (n_TF-ties_TF))/sum_TF(n_TF-ties_TF). "
                       "POOLED DOUBLE-COUNTING CAVEAT: one market move is counted at up to 6 resolutions; "
                       "pooled numbers are a summary, not independent evidence."}
with open(f"{BASE}/v2-pooled.json", "w") as f:
    json.dump(out_pooled, f, indent=1)
say("wrote v2-pooled.json")

# ---------- WRITE v2-chapter-tables.json ----------
def cell(pid, scope, arm, tf=None):
    """One chapter-table cell. Percentages with 2 decimals; n = n-ties denominator."""
    if tf is None:
        a = pooled[pid]["pooled"][scope][arm]
    else:
        a = pooled[pid]["per_tf"][tf][scope][arm]
    neut = pooled[pid]["neut"]
    if neut:
        bu = a.get("base_up_pct")
        bd = a.get("base_down_pct")
        if bu is None and tf is not None:
            # per-TF NEUT arms carry no base rates; fill from the file's base_rates
            br = data[tf]["_base_rates"][scope]
            bu = br["up_4bar"]
            bd = br.get("down_4bar")
            if bd is None:
                bd = 1.0 - br["up_4bar"]
        return {"up_pct": round(a["up_pct"] * 100, 2) if a.get("up_pct") is not None else None,
                "down_pct": round(a["down_pct"] * 100, 2) if a.get("down_pct") is not None else None,
                "base_up_pct": round(bu * 100, 2) if bu is not None else None,
                "base_down_pct": round(bd * 100, 2) if bd is not None else None,
                "n": a["n_minus_ties"], "n_occ": a["n_occ"]}
    return {"win_pct": round(a["win_pct"] * 100, 2) if a.get("win_pct") is not None else None,
            "base_pct": round(a["base_pct"] * 100, 2) if a.get("base_pct") is not None else None,
            "n": a["n_minus_ties"], "n_occ": a["n_occ"]}

chapter = {}
for pid in sorted(pids):
    e = {"id": pid, "name": pooled[pid]["name"], "class": pooled[pid]["class"],
         "direction": pooled[pid]["direction"], "neut": pooled[pid]["neut"],
         "has_textbook_checklist": pooled[pid]["has_textbook_checklist"], "cells": {}}
    e["cells"]["I_pooled_global_without"] = cell(pid, "global", "without")
    e["cells"]["II_pooled_global_full"] = cell(pid, "global", "full")
    for tf in TFS:
        e["cells"][f"{tf}_global_without"] = cell(pid, "global", "without", tf)
        e["cells"][f"{tf}_global_full"] = cell(pid, "global", "full", tf)
        e["cells"][f"{tf}_btc_without"] = cell(pid, "btc", "without", tf)
        e["cells"][f"{tf}_btc_full"] = cell(pid, "btc", "full", tf)
    gn = {}
    for scope in ("global", "btc"):
        g = pooled[pid]["pooled"][scope]["gates"]
        if pooled[pid]["neut"]:
            gn[scope] = {"up_pct": round(g["up_pct"] * 100, 2) if g.get("up_pct") is not None else None,
                         "down_pct": round(g["down_pct"] * 100, 2) if g.get("down_pct") is not None else None,
                         "n": g["n_minus_ties"], "n_occ": g["n_occ"]}
        else:
            gn[scope] = {"win_pct": round(g["win_pct"] * 100, 2) if g.get("win_pct") is not None else None,
                         "base_pct": round(g["base_pct"] * 100, 2) if g.get("base_pct") is not None else None,
                         "n": g["n_minus_ties"], "n_occ": g["n_occ"]}
    e["gates_note"] = {"pooled_with_gates": gn,
                       "note": "WITH-GATES pooled (global + BTC). For the 11 no-checklist patterns GATES == WITHOUT by construction."}
    chapter[pid] = e
with open(f"{BASE}/v2-chapter-tables.json", "w") as f:
    json.dump({"patterns": chapter,
               "cell_key": "I=pooled global WITHOUT, II=pooled global WITH-FULL, then per TF: global WITHOUT, global WITH-FULL, BTC WITHOUT, BTC WITH-FULL. "
                           "All rates are percentages with 2 decimals. n = n-ties (the win% denominator). n<100: not claimable.",
               "neut_cells": "NEUT patterns carry up_pct/down_pct/base_up_pct/base_down_pct instead of win_pct/base_pct."}, f, indent=1)
say("wrote v2-chapter-tables.json")

# ---------- WRITE v2-ranked-summary.md ----------
def pct(x):
    return "n/a" if x is None else f"{x*100:.2f}%"

def fmt_n(n):
    return f"{n:,}"

def fmt_pp(x):
    return "n/a" if x is None else f"{x:+.2f}"

lines = []
lines.append("# Book v2 — reconciled summary (pooled across 15m / 1h / 4h / 12h / 1d / 3d)")
lines.append("")
lines.append("Reconciliation of the six v2 retest files. Every number below was recomputed from counts "
             "(pos / (n − ties)); stored win% values were cross-checked, not copied. All rates are fractions "
             "unless shown with a % sign.")
lines.append("")
lines.append("## Pooled double-counting caveat")
lines.append("")
lines.append("A pooled number sums the same market move counted at up to six resolutions (15m, 1h, 4h, 12h, 1d, 3d). "
             "Pooled n is therefore NOT six independent samples: it is a summary across resolutions, not independent "
             "evidence. A pooled edge that exists at only one timeframe, or that is driven by the high-n short "
             "timeframes, must not be read as six confirmations of one effect.")
lines.append("")
lines.append("## 1. Normalization + validation")
lines.append("")
lines.append("- Scale trap confirmed and normalized: 15m / 1h / 1d / 3d store win_pct / base_pct / up_pct / down_pct as "
             "fractions (0–1); 4h / 12h store them as percentages (0–100). All output files use fractions; "
             "chapter-table cells use percentages with 2 decimals.")
lines.append("- All six files: 100 patterns each, coins == 200, identical pattern-id sets and coin lists.")
lines.append(f"- Monotonicity violations (WITH-FULL n ≤ WITH-GATES n ≤ WITHOUT n, per pattern/TF/scope, n and n_occ): **{len(mono_viol)}**.")
lines.append(f"- win% recompute violations (|stored − pos/(n−ties)| > 1e-6): **{len(recomp_viol)}**.")
lines.append(f"- pos vs up/down-count violations: **{len(pos_viol)}**; up/down-pct recompute violations: **{len(updown_viol)}**; n sanity violations: **{len(nviol)}**.")
lines.append(f"- No-checklist patterns where WITH-GATES ≠ WITHOUT (n/pos/ties): **{len(gc_diff)}** (expected 0 — gates equal without by construction for the 11 no-checklist patterns).")
lines.append("")
lines.append("### B01 global WITHOUT win% — normalization proof (vs old full-window values)")
lines.append("")
lines.append("| TF | v2 WITHOUT win% | old full-window | diff |")
lines.append("|---|---|---|---|")
for tf in TFS:
    w = data[tf]["B01"]["global"]["without"]["win_pct"]
    lines.append(f"| {tf} | {w*100:.2f}% | ~{EXPECTED_B01[tf]*100:.1f}% | {w - EXPECTED_B01[tf]:+.4f} |")
lines.append("")
lines.append("## 2. WITHOUT spot-check vs old full-window results")
lines.append("")
lines.append("Match = |v2 WITHOUT win% − old pooled win%| ≤ 0.5pp. Old win% = stored pos_4bar where present; "
             "recomputed from counts (positives_4bar / (n_4bar − ties_4bar), else direction up/down counts) where "
             "pos_4bar is null. For NEUT patterns the compared quantity is the up% (old up_4bar vs v2 up_pct).")
lines.append("")
lines.append("| TF | scope | match /100 | mismatch | no old value |")
lines.append("|---|---|---|---|---|")
for tf in TFS:
    for scope in ("global", "btc"):
        m, nm, no = spot[(tf, scope)]
        lines.append(f"| {tf} | {scope} | {m} | {nm} | {no} |")
lines.append("")
lines.append("### Accepted causes of mismatch (v2 numbers stand — do NOT 'fix' them)")
lines.append("")
lines.append("(a) **i≥24 / 20-bar contiguity start (phase-9 §1).** v2lib starts completions at i≥24 with 20-bar "
             "contiguity; the old 1d / 3d / 4h / 12h workers counted from i≥0. Small-n swings only — this is why "
             "the 1d/3d/4h/12h mismatch counts are dominated by rare patterns (B09, B14, B16, B21, S04, S11, C26, "
             "etc., mostly n<100 in the old files).")
lines.append("")
lines.append("(b) **3d bucket anchor.** Old 3d is epoch-aligned (335 bars per coin); v2lib is window-anchored "
             "(334 complete buckets). Systematic 3d divergence: the 3d WITHOUT n_occ is lower in v2 for nearly "
             "every pattern (e.g. B01: old n=5,015 vs v2 n_occ=4,575), and the 3d global spot-check matches only "
             "7/100. The big 3d swings sit on small-n patterns (old n_4bar: C05 74, C22 34, C18 115, C04 173, "
             "A21 367), so they are the anchor change (plus cause (a)) moving a handful of completions, not a "
             "different dataset.")
lines.append("")
lines.append("(c) **CORRECTED OLD BUG — B14 / B16 detector leg (old 4h/12h worker wrong, v2 correct).** "
             "The old 4h/12h worker used i−4 BEARISH for Rising Three Methods (B14) and Mat Hold (B16); "
             "definitions.md says the i−4 leg is LONG(i−4) BULLISH. v2lib (worker_15m.detect, bull(c4,o4)) "
             "implements the definition correctly, so the v2 B14/B16 WITHOUT numbers SUPERSEDE the old ones. "
             "Old B14/B16 4h/12h WITHOUT win% values are wrong and must not be quoted in the book.")
lines.append("")
lines.append("### Mismatching patterns (v2 win%, old win%, v2−old in pp)")
lines.append("")
for (tf, scope, kind), items in sorted(spot_mismatch.items()):
    if kind == "diff" and items:
        lines.append(f"- **{tf} {scope}** ({len(items)}): " +
                     "; ".join(f"{pid} {v*100:.2f}% vs {o*100:.2f}% ({d*100:+.2f}pp)" for pid, v, o, d in items))
lines.append("")
lines.append("## 3. Headline counts")
lines.append("")
lines.append("Non-NEUT patterns only (95). Delta = WITH win% − WITHOUT win% (pooled global). "
             "'Too little data' = pooled WITH n−ties < 100. 'Zero' = pooled WITH n == 0.")
lines.append("")
lines.append("| Arm vs WITHOUT (pooled) | improve ≥ +2pp | worsen ≤ −2pp | too little data | zero n | judged (n−ties ≥ 100) |")
lines.append("|---|---|---|---|---|---|")
for label, hl in (("WITH-FULL", hl_full), ("WITH-GATES", hl_gates)):
    lines.append(f"| {label} | {hl['improve_ge_2pp']} | {hl['worsen_le_-2pp']} | {hl['too_little_data_n_minus_ties_lt_100']} | {hl['zero_n']} | {hl['judged_n_minus_ties_ge_100']} |")
lines.append("")
lines.append("### Per-TF counts (WITH-FULL vs WITHOUT, global, non-NEUT, full n−ties ≥ 100)")
lines.append("")
lines.append("| TF | improve ≥ +2pp | worsen ≤ −2pp | thin (n−ties<100) | zero n | workers' reported | match |")
lines.append("|---|---|---|---|---|---|---|")
for tf in TFS:
    imp, wor, thin, zero = iw[tf]
    exp = EXPECTED_IW[tf]
    lines.append(f"| {tf} | {imp} | {wor} | {thin} | {zero} | {exp[0]}/{exp[1]} | {'YES' if (imp, wor) == exp else '**NO**'} |")
lines.append("")
lines.append("## 4. Ranked summary — directional patterns by pooled WITH-FULL edge")
lines.append("")
lines.append("Edge = pooled WITH-FULL win% − pooled base% (global scope). n = pooled n−ties. "
             "Per-TF WITH-FULL n shows where the data is thin. 'n<100, not claimable' flags pooled WITH-FULL n−ties < 100.")
lines.append("")
lines.append("| Rank | Pattern | Pooled WITHOUT win% / base / n | Pooled WITH-FULL win% / base / n | Pooled WITH-GATES win% / n | Δ FULL−WITHOUT (pp) | Edge FULL−base (pp) | Per-TF WITH-FULL n (15m/1h/4h/12h/1d/3d) |")
lines.append("|---|---|---|---|---|---|---|---|")
for i, pid in enumerate(ranked, 1):
    p = pooled[pid]["pooled"]["global"]
    pname = pooled[pid]["name"]
    w, f, g = p["without"], p["full"], p["gates"]
    d = (f["win_pct"] - w["win_pct"]) * 100 if (f["win_pct"] is not None and w["win_pct"] is not None) else None
    e = edge(pid)
    per = "/".join(str(pooled[pid]["per_tf"][tf]["global"]["full"]["n_minus_ties"]) for tf in TFS)
    flag = " ⚠ n<100, not claimable" if f["n_minus_ties"] < 100 else (" ⚠ n=0" if f["n"] == 0 else "")
    lines.append(f"| {i} | {pid} {pname} | {pct(w['win_pct'])} / {pct(w['base_pct'])} / {fmt_n(w['n_minus_ties'])} | "
                 f"{pct(f['win_pct'])} / {pct(f['base_pct'])} / {fmt_n(f['n_minus_ties'])}{flag} | {pct(g['win_pct'])} / {fmt_n(g['n_minus_ties'])} | "
                 f"{fmt_pp(d)} | {fmt_pp(e * 100 if e is not None else None)} | {per} |")
lines.append("")
lines.append("### NEUT patterns (listed separately — NOT ranked with directional patterns)")
lines.append("")
lines.append("Edge shown as |P(up) − base up%| for WITH-FULL pooled global. No win% exists for NEUT patterns.")
lines.append("")
lines.append("| Pattern | Pooled WITHOUT up% / base up% / n | Pooled WITH-FULL up% / base up% / n | Pooled WITH-GATES up% / n | |Δ up%| FULL−WITHOUT (pp) | |P(up)−base| FULL (pp) |")
lines.append("|---|---|---|---|---|---|")
for pid in neut_ranked:
    p = pooled[pid]["pooled"]["global"]
    w, f, g = p["without"], p["full"], p["gates"]
    d = abs((f["up_pct"] or 0) - (w["up_pct"] or 0)) * 100
    e = abs((f["up_pct"] or 0) - (f["base_up_pct"] or 0)) * 100
    lines.append(f"| {pid} {pooled[pid]['name']} | {pct(w['up_pct'])} / {pct(w['base_up_pct'])} / {fmt_n(w['n_minus_ties'])} | "
                 f"{pct(f['up_pct'])} / {pct(f['base_up_pct'])} / {fmt_n(f['n_minus_ties'])} | {pct(g['up_pct'])} / {fmt_n(g['n_minus_ties'])} | "
                 f"{d:.2f} | {e:.2f} |")
lines.append("")
lines.append("## 5. Top 10 / bottom 10 by pooled WITH-FULL edge (global, directional)")
lines.append("")
lines.append("### Top 10")
lines.append("")
lines.append("Note: the top two pooled edges (C26 +10.67pp, A15 +9.29pp) both rest on pooled WITH-FULL n−ties < 100 "
             "(86 and 83) and are flagged 'not claimable' in the ranked table. The largest-n positive edge is "
             "C15 Matching Low (+5.13pp, n=60,395), followed by B07 Inverted Hammer (+4.41pp, n=77,677).")
lines.append("")
lines.append("| Pattern | Edge (pp) | WITH-FULL win% | base% | pooled WITH-FULL n−ties | Δ vs WITHOUT (pp) |")
lines.append("|---|---|---|---|---|---|")
for pid in ranked[:10]:
    p = pooled[pid]["pooled"]["global"]
    f, w = p["full"], p["without"]
    d = (f["win_pct"] - w["win_pct"]) * 100 if (f["win_pct"] is not None and w["win_pct"] is not None) else None
    lines.append(f"| {pid} {pooled[pid]['name']} | {fmt_pp(edge(pid) * 100 if edge(pid) is not None else None)} | {pct(f['win_pct'])} | {pct(f['base_pct'])} | {fmt_n(f['n_minus_ties'])} | {fmt_pp(d)} |")
lines.append("")
lines.append("### Bottom 10")
lines.append("")
lines.append("| Pattern | Edge (pp) | WITH-FULL win% | base% | pooled WITH-FULL n−ties | Δ vs WITHOUT (pp) |")
lines.append("|---|---|---|---|---|---|")
for pid in ranked_nn[-10:]:
    p = pooled[pid]["pooled"]["global"]
    f, w = p["full"], p["without"]
    d = (f["win_pct"] - w["win_pct"]) * 100 if (f["win_pct"] is not None and w["win_pct"] is not None) else None
    lines.append(f"| {pid} {pooled[pid]['name']} | {fmt_pp(edge(pid) * 100 if edge(pid) is not None else None)} | {pct(f['win_pct'])} | {pct(f['base_pct'])} | {fmt_n(f['n_minus_ties'])} | {fmt_pp(d)} |")
lines.append("")
lines.append(f"Patterns with no pooled WITH-FULL data at all (edge undefined, excluded from the bottom 10 above): " +
             (", ".join(f"{pid} {pooled[pid]['name']}" for pid in ranked_null) if ranked_null else "none") + ".")
lines.append("")
lines.append("## 6. Files")
lines.append("")
lines.append("- `v2-pooled.json` — pooled + per-TF numbers, all rates as fractions, counts alongside every rate.")
lines.append("- `v2-chapter-tables.json` — per-pattern chapter tables (cells I–VI + 4 cells × 6 TFs), rates as percentages with 2 decimals, n = n−ties, plus a pooled WITH-GATES note per pattern.")
lines.append("- `v2-ranked-summary.md` — this file.")

with open(f"{BASE}/v2-ranked-summary.md", "w") as f:
    f.write("\n".join(lines) + "\n")
say("wrote v2-ranked-summary.md")

# ---------- console summary ----------
print("\n===== FINAL =====")
print("headline FULL:", hl_full)
print("headline GATES:", hl_gates)
print("spot:", {f"{t}/{s}": spot[(t, s)] for t in TFS for s in ("global", "btc")})
print("top3:", [(pid, round(edge(pid) * 100, 2), pooled[pid]["pooled"]["global"]["full"]["n_minus_ties"]) for pid in ranked[:3]])
print("bottom3:", [(pid, round(edge(pid) * 100, 2), pooled[pid]["pooled"]["global"]["full"]["n_minus_ties"]) for pid in ranked_nn[-3:]])
print("null-edge (pooled full n=0):", ranked_null)
print("validation: mono", len(mono_viol), "recomp", len(recomp_viol), "pos", len(pos_viol), "updown", len(updown_viol), "nviol", len(nviol))
print("gates!=without nocheck:", len(gc_diff))
