#!/usr/bin/env python3
"""B21 patch worker lib: v2.1 WITH masks built the retest way (retest_v2.py
conds_for + parse_rule), NEVER v2lib.with_mask (silently drops yearly rules).
Also per-condition status at an index, and chart-index verification.
Rebuilt 2026-11-29 after a VM restart wiped /tmp; lives in the goal's
hidden_files/v2-charts/ so it survives restarts."""
import sys, os, json, re
import numpy as np

HERE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results"
HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts")
import v2lib

PIDS = [f"B{i:02d}" for i in range(1, 22)]
CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD_CHK = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist-v1.json")))}

def S(arr, lag):
    return v2lib._sh(np.asarray(arr, dtype=float), lag, np.nan)

def SB(arr, lag):
    return v2lib._sh(np.asarray(arr, dtype=bool), lag, False)

def _pat_range(ctx, span):
    return v2lib._pat_high(ctx, span) - v2lib._pat_low(ctx, span)

def _up50(ctx):
    return S(ctx["C"], 1) > S(ctx["C"], 51)

def _down50(ctx):
    return S(ctx["C"], 1) < S(ctx["C"], 51)

def _retrace_up(ctx):
    return _up50(ctx) & (S(ctx["C"], 1) < S(ctx["C"], 11))

def _retrace_down(ctx):
    return _down50(ctx) & (S(ctx["C"], 1) > S(ctx["C"], 11))

def parse_rule(rule, pid):
    r = rule
    if r.startswith("Pattern low sits within the lowest third"):
        return lambda c: v2lib._third_low(c, pid)
    if r.startswith("Pattern high sits within the highest third"):
        if " AND C[i-1] > C[i-51]" in r:
            return lambda c: v2lib._third_high(c, pid) & _up50(c)
        if " AND C[i-1] < C[i-51]" in r:
            return lambda c: v2lib._third_high(c, pid) & _down50(c)
        return lambda c: v2lib._third_high(c, pid)
    if r.startswith("U[i]+W[i] > median combined shadow"):
        return lambda c: (c["U"] + c["W"]) > c["medUW20"]
    if r == "R[i] > median(R[i-20..i-1])":
        return lambda c: c["R"] > c["med_range20"]
    if r.startswith("C[i] < EMA50"):
        return lambda c: c["C"] < v2lib._ema50(c)
    if "while the 10-bar trend is down (L1 down leg)" in r:
        return lambda c: _retrace_up(c)
    if "while the 10-bar trend is up (L1 up leg)" in r:
        return lambda c: _retrace_down(c)
    if r.startswith("C[i-1] > C[i-51] (50-bar trend up"):
        return lambda c: _up50(c)
    if r.startswith("C[i-1] < C[i-51] (50-bar trend down"):
        return lambda c: _down50(c)
    if r == "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])":
        return lambda c: _pat_range(c, 3) > c["med_range20"]
    if r == "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])":
        return lambda c: _pat_range(c, 5) > c["med_range20"]
    if ">= 2x median body of prior 20 bars (LONG" in r:
        lags = [int(x) if x else 0 for x in re.findall(r"B\[i(?:-(\d+))?\]", r)]
        assert lags, r
        def f(c, lags=lags):
            out = np.ones(c["n"], dtype=bool)
            for lg in lags:
                out &= SB(c["LONG"], lg) if lg else c["LONG"]
            return out
        return f
    if r == "B[i] > 0.10 x R[i]":
        return lambda c: c["B"] > 0.10 * c["R"]
    if r == "U[i] > median upper shadow of prior 20 bars":
        return lambda c: c["U"] > c["medU20"]
    if r == "C[i-3] > C[i-4]":
        return lambda c: S(c["C"], 3) > S(c["C"], 4)
    if r == "C[i-3] < C[i-4]":
        return lambda c: S(c["C"], 3) < S(c["C"], 4)
    if r.startswith("C[i-3]<O[i-3] AND C[i-1]<O[i-1]"):
        return lambda c: (S(c["C"], 3) < S(c["O"], 3)) & (S(c["C"], 1) < S(c["O"], 1))
    if r.startswith("V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]"):
        return lambda c: (S(c["V"], 3) < S(c["V"], 4)) & (S(c["V"], 2) < S(c["V"], 4)) & (S(c["V"], 1) < S(c["V"], 4))
    if r.startswith("max(H[i-10..i-1]) == max(H[i-20..i-1])"):
        return lambda c: c["maxH10"] == c["maxH20"]
    if r.startswith("C[i-1] < C[i-21] AND C[i-1] > C[i-31]"):
        return lambda c: (S(c["C"], 1) < S(c["C"], 21)) & (S(c["C"], 1) > S(c["C"], 31))
    if r == "NOT (O[i]==O[i-1] AND C[i]==C[i-1])":
        return lambda c: ~(v2lib._eq(c["O"], S(c["O"], 1)) & v2lib._eq(c["C"], S(c["C"], 1)))
    if r == "NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])":
        return lambda c: ~(v2lib._eq(S(c["O"], 1), S(c["O"], 2)) & v2lib._eq(S(c["C"], 1), S(c["C"], 2)))
    if r == "C[i] < O[i-1]":
        return lambda c: c["C"] < S(c["O"], 1)
    raise ValueError(f"no parser branch for rule: {r!r}")

SPEC_FN = {}
for pid in PIDS:
    specs = [x for x in CONTRACT[pid]["conditions"] if x["layer"] == "SPECIFIC"]
    by_proxy = {x["proxy"]: x for x in specs if x.get("proxy")}
    old_rules = {s["code"]: s for s in OLD_CHK[pid]["with_specific"]}
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        code = s["code"]
        o = old_rules.get(code)
        if o is not None and o.get("implementable") and o.get("rule") == s["rule"] and code in v2lib.SPECIFIC_FN:
            SPEC_FN[(pid, code)] = v2lib.SPECIFIC_FN[code]
        else:
            SPEC_FN[(pid, code)] = parse_rule(s["rule"], pid)
missing = [(pid, s["code"]) for pid in PIDS for s in CHECKLIST[pid]["with_specific"]
           if s["implementable"] and (pid, s["code"]) not in SPEC_FN]
assert not missing, f"missing specific fns: {missing}"

def prep2(t, O, H, L, C, V, step_ms):
    ctx = v2lib.prep(t, O, H, L, C, V, step_ms)
    ctx["medU20"] = v2lib._roll_median_prev(ctx["U"], 20)
    ctx["medUW20"] = v2lib._roll_median_prev(ctx["U"] + ctx["W"], 20)
    ctx["maxH10"] = v2lib._roll_max_prev(ctx["H"], 10)
    ctx["maxH20"] = v2lib._roll_max_prev(ctx["H"], 20)
    return ctx

def cond_entries(pid, ctx):
    """[(tag, mask)] for every in-main v2.1 condition. Yearly-pair OR-groups:
    no B pattern carries a regime_group pair in main WITH (B02/B10/B13/B21
    high tidbits are implementable=false variant-only), so plain AND is the
    v2.1 mask for all B patterns. Asserted, not assumed."""
    for s in CHECKLIST[pid]["with_specific"]:
        assert s.get("regime_group") is None, (pid, s)
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((layer, v2lib._LAYER_FN[layer](ctx, pid)))
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        out.append((s["code"], SPEC_FN[(pid, s["code"])](ctx)))
    return out

def conditions_met_list(pid):
    return list(CHECKLIST[pid]["with_layers"]) + [s["code"] for s in CHECKLIST[pid]["with_specific"] if s["implementable"]]

def verify_index(pid, coin, tf, idx):
    """Reload series, re-run detector + v2.1 WITH-FULL at idx. Returns dict."""
    step = v2lib.TF_STEPS[tf]
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    if idx is None or idx < 0 or idx + 4 >= len(C):
        return {"ok": False, "reason": "idx out of range"}
    shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
    ctx = prep2(t, O, H, L, C, V, step)
    entries = cond_entries(pid, ctx)
    full = shapes[pid].copy() & ctx["contig20"]
    for tag, m in entries:
        full &= m
    shape = bool(shapes[pid][idx])
    contig = bool(t[idx] - t[idx - 20] == 20 * step and t[idx + 4] - t[idx] == 4 * step) if idx >= 20 else False
    ret4 = float((C[idx + 4] - C[idx]) / C[idx])
    ret1 = float((C[idx + 1] - C[idx]) / C[idx])
    status = {tag: bool(m[idx]) for tag, m in entries}
    return {"ok": True, "t": t, "O": O, "H": H, "L": L, "C": C, "V": V, "idx": idx,
            "shape": shape, "contig": contig, "with_full": bool(full[idx]),
            "ret4": ret4, "ret1": ret1, "status": status,
            "failed": [k for k, v in status.items() if not v],
            "met": [k for k, v in status.items() if v]}

def find_idx(coin, tf, date_utc):
    """date_utc 'YYYY-MM-DD HH:MM' -> index in series, or None."""
    from datetime import datetime, timezone
    dt = datetime.strptime(date_utc, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    ts = int(dt.timestamp() * 1000)
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    pos = np.where(t == ts)[0]
    return int(pos[0]) if len(pos) else None
