#!/usr/bin/env python3
"""Standalone v2/v2.1 condition library for chart re-verification.

Copies the condition implementation from retest_v2.py / retest_v2p1.py
(parse_rule, SPEC_FN builds, conds_for, cond_entries, with_masks,
with_masks21, prep2) WITHOUT importing those modules, because both
execute their full multi-minute retest loops at import time (no
__main__ guard). Only v2lib is imported (definitions-only).
"""
import sys, os, json, re
import numpy as np

HERE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results"
HIDDEN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import v2lib

A_ALL = [f"A{i:02d}" for i in range(1, 23)]
A_V21 = ["A01", "A04", "A16"]
A_V2 = [p for p in A_ALL if p not in A_V21]

CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD_CHK = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist-v1.json")))}

# ---------------------------------------------------------------- helpers (retest_v2)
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

def _retrace_up(ctx):   # primary UP + local DOWN
    return _up50(ctx) & (S(ctx["C"], 1) < S(ctx["C"], 11))

def _retrace_down(ctx):  # primary DOWN + local UP
    return _down50(ctx) & (S(ctx["C"], 1) > S(ctx["C"], 11))

# ---------------------------------------------------------------- rule parser (retest_v2.parse_rule, verbatim)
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

# ---------------------------------------------------------------- SPEC_FN builds (retest_v2 logic for A_V2, retest_v2p1 logic for A_V21)
def _build_v2(pids):
    spec_fn, spec_str, unmatched = {}, {}, []
    for pid in pids:
        specs = [x for x in CONTRACT[pid]["conditions"] if x["layer"] == "SPECIFIC"]
        by_proxy = {x["proxy"]: x for x in specs if x.get("proxy")}
        old_rules = {s["code"]: s for s in OLD_CHK[pid]["with_specific"]}
        for s in CHECKLIST[pid]["with_specific"]:
            if not s["implementable"]:
                continue
            code = s["code"]
            m = by_proxy.get(s["rule"])
            if m is not None:
                spec_str[(pid, code)] = m["strength"]
            else:
                unmatched.append((pid, code, s["rule"]))
                idx = int(code.split("-S")[1]) - 1
                spec_str[(pid, code)] = specs[idx]["strength"] if idx < len(specs) else "factor"
            o = old_rules.get(code)
            if o is not None and o.get("implementable") and o.get("rule") == s["rule"] and code in v2lib.SPECIFIC_FN:
                spec_fn[(pid, code)] = v2lib.SPECIFIC_FN[code]
            else:
                spec_fn[(pid, code)] = parse_rule(s["rule"], pid)
    missing = [(pid, s["code"]) for pid in pids for s in CHECKLIST[pid]["with_specific"]
               if s["implementable"] and (pid, s["code"]) not in spec_fn]
    assert not missing, f"missing specific fns (v2): {missing}"
    return spec_fn, spec_str, unmatched

def _build_v21(pids):
    spec_fn, spec_str = {}, {}
    for pid in pids:
        specs = [x for x in CONTRACT[pid]["conditions"] if x["layer"] == "SPECIFIC"]
        by_proxy = {x["proxy"]: x for x in specs if x.get("proxy")}
        old_rules = {s["code"]: s for s in OLD_CHK[pid]["with_specific"]}
        for s in CHECKLIST[pid]["with_specific"]:
            if s.get("rule") is None:
                continue
            code = s["code"]
            m = by_proxy.get(s["rule"])
            if m is not None:
                spec_str[(pid, code)] = m["strength"]
            else:
                idx = int(code.split("-S")[1]) - 1
                spec_str[(pid, code)] = specs[idx]["strength"] if idx < len(specs) else "factor"
            o = old_rules.get(code)
            if o is not None and o.get("implementable") and o.get("rule") == s["rule"] and code in v2lib.SPECIFIC_FN:
                spec_fn[(pid, code)] = v2lib.SPECIFIC_FN[code]
            else:
                spec_fn[(pid, code)] = parse_rule(s["rule"], pid)
    missing = [(pid, s["code"]) for pid in pids for s in CHECKLIST[pid]["with_specific"]
               if s.get("rule") is not None and (pid, s["code"]) not in spec_fn]
    assert not missing, f"missing specific fns (v2.1): {missing}"
    return spec_fn, spec_str

SPEC_FN_V2, SPEC_STRENGTH_V2, UNMATCHED = _build_v2(A_V2)
SPEC_FN_V21, SPEC_STRENGTH_V21 = _build_v21(A_V21)

LAYER_STRENGTH = {}
for pid in A_ALL:
    for x in CONTRACT[pid]["conditions"]:
        if x["layer"] in ("L1", "L2", "L3") and x["applies"] and x["testable"] == "in_main":
            LAYER_STRENGTH[(pid, x["layer"])] = x["strength"]

def prep2(t, O, H, L, C, V, step_ms):
    ctx = v2lib.prep(t, O, H, L, C, V, step_ms)
    ctx["medU20"] = v2lib._roll_median_prev(ctx["U"], 20)
    ctx["medUW20"] = v2lib._roll_median_prev(ctx["U"] + ctx["W"], 20)
    ctx["maxH10"] = v2lib._roll_max_prev(ctx["H"], 10)
    ctx["maxH20"] = v2lib._roll_max_prev(ctx["H"], 20)
    return ctx

def conds_for(pid, ctx):
    """[(mask, strength, tag)] for every in-main v2 condition of pid (retest_v2)."""
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((v2lib._LAYER_FN[layer](ctx, pid),
                    LAYER_STRENGTH.get((pid, layer), "factor"), layer))
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        out.append((SPEC_FN_V2[(pid, s["code"])](ctx),
                    SPEC_STRENGTH_V2[(pid, s["code"])], s["code"]))
    return out

def apply_conds(base, conds, gates_only=False, skip_tags=()):
    m = base.copy()
    for mask, strength, tag in conds:
        if tag in skip_tags:
            continue
        if gates_only and strength != "gate":
            continue
        m &= mask
    return m

def with_masks(pid, shape, ctx):
    """full, gates, noL1-full, conds (retest_v2)."""
    if not CHECKLIST[pid]["has_textbook_checklist"]:
        return shape.copy(), shape.copy(), shape.copy(), []
    base = shape.copy()
    base &= ctx["contig20"]
    conds = conds_for(pid, ctx)
    full = apply_conds(base, conds)
    gates = apply_conds(base, conds, gates_only=True)
    noL1 = apply_conds(base, conds, skip_tags=("L1",))
    return full, gates, noL1, conds

def cond_entries(pid, ctx):
    """[(tag, mask, strength)] for main WITH-v2.1 (retest_v2p1)."""
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((layer, v2lib._LAYER_FN[layer](ctx, pid),
                    LAYER_STRENGTH.get((pid, layer), "factor")))
    specs = [s for s in CHECKLIST[pid]["with_specific"] if s["implementable"]]
    grouped = [s for s in specs if s.get("regime_group") == "yearly_pair"]
    assert len(grouped) in (0, 2), (pid, grouped)
    if len(grouped) == 2:
        assert all(SPEC_STRENGTH_V21[(pid, s["code"])] == "factor" for s in grouped), pid
        m = SPEC_FN_V21[(pid, grouped[0]["code"])](ctx) | SPEC_FN_V21[(pid, grouped[1]["code"])](ctx)
        out.append(("yearly_pair", m, "factor"))
    for s in specs:
        if s in grouped:
            continue
        out.append((s["code"], SPEC_FN_V21[(pid, s["code"])](ctx), SPEC_STRENGTH_V21[(pid, s["code"])]))
    return out

def with_masks21(pid, shape, ctx):
    if not CHECKLIST[pid]["has_textbook_checklist"]:
        return shape.copy(), shape.copy()
    base = shape.copy()
    base &= ctx["contig20"]
    conds = cond_entries(pid, ctx)
    full = base.copy()
    gates = base.copy()
    for tag, mask, strength in conds:
        full &= mask
        if strength == "gate":
            gates &= mask
    return full, gates
