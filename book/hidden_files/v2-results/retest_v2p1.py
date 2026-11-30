#!/usr/bin/env python3
"""v2.1 re-run — dual-yearly fix (book v2).

Re-runs WITH-FULL-v2.1 / WITH-GATES-v2.1 for the 13 dual-yearly patterns
(A01, A04, A16, B02, B10, B13, B21, C17, C18, C25, C28, C33, C34) on all
6 TFs, global + BTC, plus the 9 new variant arms, plus a C23 leg
diagnostic (C23 is NOT fixed: single yearly condition only).

Rules (NOT in v2lib, which must not be modified):
  * v2.1 checklist/contract are read (contract_version 2.1).
  * OR pairs (A04, C17, C18, C25, C28): the two yearly specifics form ONE
    location condition = low-third OR high-third (regime_group yearly_pair).
  * VARIANT pairs: the yearly-high specific is implementable=false in the
    v2.1 checklist, so main WITH keeps only the yearly-low factor.
  * A01 (NEUT): both yearly specifics are implementable=false; main WITH
    has no yearly factor; the two yearly arms are variants.
  * Everything else (layers, strengths, all other specifics, WITHOUT,
    outcome/base rules, pooling) is identical to retest_v2.py / the v2 run.
    WITHOUT is recomputed from shapes as a verification (must match v2).

Outputs: retest_v2p1_counts.pkl, retest_v2p1_runlog.json
Writer stage is separate (retest_v2p1_write.py).
"""
import sys, os, json, re, time, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
WS = "/home/hatch/workspace"
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
RETEST21 = ["A01", "A04", "A16", "B02", "B10", "B13", "B21",
            "C17", "C18", "C25", "C28", "C33", "C34"]
# pid -> (low_code, high_code) yearly pair (both thirds, whatever their status)
YEARLY = {
    "A01": ("A01-S3", "A01-S5"), "A04": ("A04-S1", "A04-S2"),
    "A16": ("A16-S2", "A16-S4"), "B02": ("B02-S2", "B02-S3"),
    "B10": ("B10-S2", "B10-S3"), "B13": ("B13-S2", "B13-S3"),
    "B21": ("B21-S3", "B21-S4"), "C17": ("C17-S2", "C17-S3"),
    "C18": ("C18-S2", "C18-S4"), "C25": ("C25-S2", "C25-S4"),
    "C28": ("C28-S2", "C28-S3"), "C33": ("C33-S2", "C33-S3"),
    "C34": ("C34-S2", "C34-S3"),
}
# variant arms: pid -> {arm_name: (code_of_yearly_rule, direction)}
VAR_ARMS = {
    "B02": {"bearish_hammer_at_high": ("B02-S3", "down")},
    "B10": {"bearish_three_inside_up_at_high": ("B10-S3", "down")},
    "B13": {"bearish_tweezer_bottom_at_high": ("B13-S3", "down")},
    "B21": {"bearish_meeting_lines_at_high": ("B21-S4", "down")},
    "C33": {"bearish_white_hammer_at_high": ("C33-S3", "down")},
    "C34": {"bearish_black_hammer_at_high": ("C34-S3", "down")},
    "A16": {"bullish_deliberation_at_high": ("A16-S4", "up")},
    "A01": {"yearly_low_arm": ("A01-S3", "none"),
            "yearly_high_arm": ("A01-S5", "none")},
}

CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
assert CONTRACT["A01"].get("contract_version") is None  # version lives top-level
assert json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["contract_version"] == "2.1"
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD = {tf: json.load(open(os.path.join(HERE, f"results_v2_{tf}.json"))) for tf in TFS}

# ---------------------------------------------------------------- helpers (copied from retest_v2.py, unchanged)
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

# ---------------------------------------------------------------- build specific fns + strengths (v2.1 files)
OLD_CHK = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist-v1.json")))}
SPEC_FN = {}
SPEC_STRENGTH = {}
for pid in RETEST21 + ["C23"]:
    specs = [x for x in CONTRACT[pid]["conditions"] if x["layer"] == "SPECIFIC"]
    by_proxy = {x["proxy"]: x for x in specs if x.get("proxy")}
    old_rules = {s["code"]: s for s in OLD_CHK[pid]["with_specific"]}
    for s in CHECKLIST[pid]["with_specific"]:
        if s.get("rule") is None:
            continue
        code = s["code"]
        m = by_proxy.get(s["rule"])
        if m is not None:
            SPEC_STRENGTH[(pid, code)] = m["strength"]
        else:
            idx = int(code.split("-S")[1]) - 1
            SPEC_STRENGTH[(pid, code)] = specs[idx]["strength"] if idx < len(specs) else "factor"
        o = old_rules.get(code)
        if o is not None and o.get("implementable") and o.get("rule") == s["rule"] and code in v2lib.SPECIFIC_FN:
            SPEC_FN[(pid, code)] = v2lib.SPECIFIC_FN[code]
        else:
            SPEC_FN[(pid, code)] = parse_rule(s["rule"], pid)
missing = [(pid, s["code"]) for pid in RETEST21 + ["C23"] for s in CHECKLIST[pid]["with_specific"]
           if s.get("rule") is not None and (pid, s["code"]) not in SPEC_FN]
assert not missing, f"missing specific fns: {missing}"
print(f"specific fns: {len(SPEC_FN)} (incl. variant-only yearly rules, parsed from rule text)", flush=True)

LAYER_STRENGTH = {}
for pid in RETEST21 + ["C23"]:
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

def cond_entries(pid, ctx):
    """[(tag, mask, strength)] for main WITH-v2.1. Yearly OR-group contributes
    ONE entry (low | high); variant-only yearly rules are not implementable
    and never appear here."""
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((layer, v2lib._LAYER_FN[layer](ctx, pid),
                    LAYER_STRENGTH.get((pid, layer), "factor")))
    specs = [s for s in CHECKLIST[pid]["with_specific"] if s["implementable"]]
    grouped = [s for s in specs if s.get("regime_group") == "yearly_pair"]
    assert len(grouped) in (0, 2), (pid, grouped)
    if len(grouped) == 2:
        assert all(SPEC_STRENGTH[(pid, s["code"])] == "factor" for s in grouped), pid
        m = SPEC_FN[(pid, grouped[0]["code"])](ctx) | SPEC_FN[(pid, grouped[1]["code"])](ctx)
        out.append(("yearly_pair", m, "factor"))
    for s in specs:
        if s in grouped:
            continue
        out.append((s["code"], SPEC_FN[(pid, s["code"])](ctx), SPEC_STRENGTH[(pid, s["code"])]))
    return out

def base_no_yearly(pid, shape, ctx):
    """shape & contig20 & all main-WITH conditions EXCEPT any yearly rule.
    Used for variant arms (base + one yearly rule)."""
    m = shape.copy()
    m &= ctx["contig20"]
    for layer in CHECKLIST[pid]["with_layers"]:
        m &= v2lib._LAYER_FN[layer](ctx, pid)
    lo, hi = YEARLY[pid]
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        if s["code"] in (lo, hi):
            continue
        m &= SPEC_FN[(pid, s["code"])](ctx)
    return m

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

def fast_counts(mask, C, t, step):
    C = np.asarray(C, dtype=float); t = np.asarray(t, dtype=np.int64)
    occ = np.where(np.asarray(mask, dtype=bool))[0]
    n_occ = int(len(occ))
    if n_occ == 0:
        return (0, 0, 0, 0, 0)
    inb = occ + 4 < len(C)
    ok = np.zeros(n_occ, dtype=bool)
    ok[inb] = (t[occ[inb] + 4] - t[occ[inb]] == 4 * step)
    oi = occ[ok]
    if len(oi) == 0:
        return (n_occ, 0, 0, 0, 0)
    sgn = np.sign(C[oi + 4] - C[oi])
    n = int(len(sgn)); ties = int((sgn == 0).sum())
    return (n_occ, n, ties, int((sgn == 1).sum()), int((sgn == -1).sum()))

def acc(store, key, cnt):
    a = store.get(key)
    if a is None:
        store[key] = list(cnt)
    else:
        for i in range(5):
            a[i] += cnt[i]

MAIN = {}
VAR = {}
VAR_DIR = {}
DIAG = {}  # (tf, mask_key) -> n_occ only (C23 leg diagnosis, global scope)
VOL_FALSE = {tf: [] for tf in TFS}
MONO_VIOL = []
DONE_TFS = []
_PARTIAL = os.path.join(HERE, "retest_v2p1_partial.pkl")
if os.path.exists(_PARTIAL):
    with open(_PARTIAL, "rb") as f:
        _pp = pickle.load(f)
    MAIN, VAR, VAR_DIR = _pp["MAIN"], _pp["VAR"], _pp["VAR_DIR"]
    DIAG, VOL_FALSE, DONE_TFS = _pp["DIAG"], _pp["VOL_FALSE"], _pp["DONE_TFS"]
    print(f"RESUMED: {len(DONE_TFS)} TFs already done: {DONE_TFS}", flush=True)

# C23 diagnostic masks: shape + each leg alone, cumulative, leave-one-out
C23_LEGS = ["L1", "L3", "S1", "S2", "S3", "S4"]
def c23_leg_masks(shape, ctx):
    legs = {}
    legs["L1"] = v2lib._LAYER_FN["L1"](ctx, "C23")
    legs["L3"] = v2lib._LAYER_FN["L3"](ctx, "C23")
    for code in ("S1", "S2", "S3", "S4"):
        legs[code] = SPEC_FN[("C23", f"C23-{code}")](ctx)
    out = {"shape": shape.copy()}
    for k, m in legs.items():
        out[f"shape+{k}"] = shape & m
    cum = shape.copy()
    for k in C23_LEGS:
        cum = cum & legs[k]
        out[f"cum_thru_{k}"] = cum.copy()
    full = shape.copy()
    for m in legs.values():
        full &= m
    for k in C23_LEGS:
        rest = shape.copy()
        for k2, m in legs.items():
            if k2 != k:
                rest &= m
        out[f"loo_drop_{k}"] = rest
    out["full"] = full
    return out

t_start = time.time()
for tf in TFS:
    if tf in DONE_TFS:
        print(f"SKIP {tf} (already in partial)", flush=True)
        continue
    step = v2lib.TF_STEPS[tf]
    for ci, coin in enumerate(v2lib.COINS_200):
        t, O, H, L, C, V = v2lib.load_coin(coin, tf)
        ctx = prep2(t, O, H, L, C, V, step)
        if not ctx["volume_ok"]:
            VOL_FALSE[tf].append(coin)
        shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
        for pid in RETEST21:
            shape = shapes[pid]
            full, gates = with_masks21(pid, shape, ctx)
            for scope in (("global",) if coin != "BTC" else ("global", "btc")):
                acc(MAIN, (tf, scope, pid, "without"), fast_counts(shape, C, t, step))
                acc(MAIN, (tf, scope, pid, "full"), fast_counts(full, C, t, step))
                acc(MAIN, (tf, scope, pid, "gates"), fast_counts(gates, C, t, step))
            # variant arms (global + btc counted the same way)
            base_ny = base_no_yearly(pid, shape, ctx)
            for arm, (code, direction) in VAR_ARMS.get(pid, {}).items():
                VAR_DIR[(pid, arm)] = direction
                mask = base_ny & SPEC_FN[(pid, code)](ctx)
                for scope in (("global",) if coin != "BTC" else ("global", "btc")):
                    acc(VAR, (tf, scope, pid, arm), fast_counts(mask, C, t, step))
        # C23 diagnostic (global scope only)
        dm = c23_leg_masks(shapes["C23"], ctx)
        for key, m in dm.items():
            DIAG[(tf, key)] = DIAG.get((tf, key), 0) + int(m.sum())
        if ci % 50 == 49:
            print(f"  {tf} {ci+1}/200 coins, {time.time()-t_start:.0f}s", flush=True)
    print(f"DONE {tf}  {time.time()-t_start:.0f}s", flush=True)
    DONE_TFS.append(tf)
    with open(_PARTIAL, "wb") as f:
        pickle.dump({"MAIN": MAIN, "VAR": VAR, "VAR_DIR": VAR_DIR,
                     "DIAG": DIAG, "VOL_FALSE": VOL_FALSE, "DONE_TFS": DONE_TFS}, f)
    print(f"CHECKPOINT {tf} saved", flush=True)

# ---------------------------------------------------------------- verification
def frac(x):
    if x is None:
        return None
    return x / 100.0 if abs(x) > 1.5 else float(x)

BASE = {}
for tf in TFS:
    for scope in ("global", "btc"):
        br = OLD[tf]["base_rates"].get("BTC" if scope == "btc" else scope)
        if br is None:
            br = OLD[tf]["base_rates"][scope]
        _up = frac(br["up_4bar"])
        _dn = frac(br["down_4bar"]) if "down_4bar" in br else (1.0 - _up if _up is not None else None)
        BASE[(tf, scope)] = (_up, _dn, int(br["n_4bar"]))

print("--- WITHOUT recomputation check (v2.1 loop vs v2 files) ---")
mismatch = 0
for tf in TFS:
    for pid in RETEST21:
        for scope in ("global", "btc"):
            old = OLD[tf]["patterns"][pid][scope]["without"]
            cnt = MAIN[(tf, scope, pid, "without")]
            for i, k in enumerate(["n_occ", "n", "ties", "up_count", "down_count"]):
                if old[k] != cnt[i]:
                    mismatch += 1
                    print(f"  MISMATCH {tf} {scope} {pid} {k}: v2 {old[k]} recomputed {cnt[i]}")
print(f"  WITHOUT mismatches: {mismatch} (expect 0)")

print("--- WITH-GATES-v2.1 vs WITH-GATES-v2 (expect identical: no gate changed) ---")
gdiff = 0
for tf in TFS:
    for pid in RETEST21:
        for scope in ("global", "btc"):
            old = OLD[tf]["patterns"][pid][scope]["gates"]
            cnt = MAIN[(tf, scope, pid, "gates")]
            d = CHECKLIST[pid]["direction"]
            old_pos = old["pos"]
            new_pos = None if d == "none" else (cnt[3] if d == "up" else cnt[4])
            if (old["n_occ"], old["n"], old["ties"], old_pos) != (cnt[0], cnt[1], cnt[2], new_pos):
                gdiff += 1
                print(f"  GATES DIFF {tf} {scope} {pid}: v2 n_occ={old['n_occ']} pos={old['pos']} | v2.1 n_occ={cnt[0]}")
print(f"  gates differing cells: {gdiff} (expect 0)")

print("--- monotonicity (full <= gates <= without on n_occ) ---")
for tf in TFS:
    for pid in RETEST21:
        for scope in ("global", "btc"):
            w = MAIN[(tf, scope, pid, "without")][0]
            f = MAIN[(tf, scope, pid, "full")][0]
            g = MAIN[(tf, scope, pid, "gates")][0]
            if not (f <= w and f <= g <= w):
                MONO_VIOL.append((tf, scope, pid, w, f, g))
print(f"  monotonicity violations: {len(MONO_VIOL)}")
for v in MONO_VIOL:
    print("  ", v)

print("--- C23 diagnostic (global n_occ per TF) ---")
for tf in TFS:
    print(f"  {tf}: " + ", ".join(f"{k}={DIAG[(tf,k)]}" for k in
          ["shape"] + [f"shape+{k}" for k in C23_LEGS] +
          [f"cum_thru_{k}" for k in C23_LEGS] + [f"loo_drop_{k}" for k in C23_LEGS] + ["full"]))

json.dump({"main_keys": len(MAIN), "var_keys": len(VAR), "var_dir": {f"{k[0]}:{k[1]}": v for k, v in VAR_DIR.items()},
           "vol_false": VOL_FALSE, "mono_viol": MONO_VIOL,
           "c23_diag": {f"{tf}:{k}": v for (tf, k), v in DIAG.items()},
           "elapsed_s": time.time() - t_start},
          open(os.path.join(HERE, "retest_v2p1_runlog.json"), "w"), indent=1)
with open(os.path.join(HERE, "retest_v2p1_counts.pkl"), "wb") as f:
    pickle.dump({"MAIN": MAIN, "VAR": VAR, "VAR_DIR": VAR_DIR,
                 "VOL_FALSE": VOL_FALSE, "MONO_VIOL": MONO_VIOL, "DIAG": DIAG}, f)
print(f"COUNTS SAVED  {time.time()-t_start:.0f}s")
