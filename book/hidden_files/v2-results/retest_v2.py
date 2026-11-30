#!/usr/bin/env python3
"""v2 retest worker — book v2, combined multi-source checklist (contract v2).

Retests the 72 checklist-changed patterns (70 audit-flagged + C22 + C12 promoted)
on all 6 TFs, global + BTC, arms WITHOUT / WITH-FULL-v2 / WITH-GATES-v2,
plus the feasible contradiction variants. WITHOUT is copied from the old
result files (recomputed from counts); only WITH is recomputed.

Rules implemented here (NOT in v2lib, which was built on contract v1):
  * layers from the v2 CHECKLIST with_layers (== contract in_main layers
    for every pattern except C12, where the checklist has [] and the
    promotion adds the yearly-low condition only — L2 stays out, exactly
    as in v1 where C12's WITH equalled its shape).
  * strengths: contract SPECIFIC matched to checklist rule by proxy text
    (not by index — C12's new S1 maps to contract C12-C7, not C12-C5).
  * new v2 SPECIFIC rules (yearly-third, EMA50, tall/retrace/50-bar,
    combined/tall shadows, LONG lags, duration, NOT-both, etc.) parsed
    from the checklist rule text; v1 rules reused verbatim from
    v2lib.SPECIFIC_FN where the rule text is unchanged.
  * v2lib is NOT modified; its loader/detector/prep/layer fns are reused.

All rates in output files are fractions (0-1). Old 4h/12h files store
percentages — WITHOUT is recomputed from raw counts, never copied at
face value.
"""
import sys, os, json, re, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
WS = "/home/hatch/workspace"
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
RETEST = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09",
          "A10", "A11", "A12", "A15", "A16", "A17", "A18", "A21",
          "B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08", "B09",
          "B10", "B11", "B12", "B13", "B14", "B16", "B17", "B18", "B19",
          "B20", "B21",
          "C04", "C07", "C08", "C09", "C10", "C11", "C12", "C15", "C16",
          "C17", "C18", "C19", "C20", "C21", "C22", "C23", "C24", "C25",
          "C26", "C27", "C28", "C29", "C30", "C31", "C32", "C33", "C34",
          "C35", "C36", "C37", "C38", "C39", "C40", "S14", "S16"]
assert len(RETEST) == 72 and len(set(RETEST)) == 72  # 70 audit-flagged + C22 + C12 promoted

# ---------------------------------------------------------------- load v2
CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD = {}
for tf in TFS:
    OLD[tf] = json.load(open(os.path.join(HERE, f"results_{tf}.json")))
V1_POOLED = json.load(open(os.path.join(HERE, "v2-pooled.json")))

# ---------------------------------------------------------------- helpers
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

# ---------------------------------------------------------------- rule parser for NEW/CHANGED v2 specifics
def parse_rule(rule, pid):
    """Return fn(ctx) -> bool array for a v2 checklist rule string."""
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

# ---------------------------------------------------------------- build v2 specific fns + strengths
OLD_CHK = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist-v1.json")))}
SPEC_FN = {}          # (pid, code) -> fn
SPEC_STRENGTH = {}    # (pid, code) -> gate|factor
SPEC_SOURCE = {}      # (pid, code) -> 'v1-reuse' | 'v2-new'
UNMATCHED_PROXY = []
for pid in RETEST:
    specs = [x for x in CONTRACT[pid]["conditions"] if x["layer"] == "SPECIFIC"]
    by_proxy = {}
    for x in specs:
        if x.get("proxy"):
            by_proxy[x["proxy"]] = x
    old_rules = {s["code"]: s for s in OLD_CHK[pid]["with_specific"]}
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        code = s["code"]
        # strength: match contract SPECIFIC by proxy text; fall back to index
        m = by_proxy.get(s["rule"])
        if m is not None:
            SPEC_STRENGTH[(pid, code)] = m["strength"]
        else:
            UNMATCHED_PROXY.append((pid, code, s["rule"]))
            idx = int(code.split("-S")[1]) - 1
            SPEC_STRENGTH[(pid, code)] = specs[idx]["strength"] if idx < len(specs) else "factor"
        o = old_rules.get(code)
        if o is not None and o.get("implementable") and o.get("rule") == s["rule"] and code in v2lib.SPECIFIC_FN:
            SPEC_FN[(pid, code)] = v2lib.SPECIFIC_FN[code]
            SPEC_SOURCE[(pid, code)] = "v1-reuse"
        else:
            SPEC_FN[(pid, code)] = parse_rule(s["rule"], pid)
            SPEC_SOURCE[(pid, code)] = "v2-new"
# every implementable code in the retest set must have a fn
missing = [(pid, s["code"]) for pid in RETEST for s in CHECKLIST[pid]["with_specific"]
           if s["implementable"] and (pid, s["code"]) not in SPEC_FN]
assert not missing, f"missing specific fns: {missing}"
print(f"specific fns: {len(SPEC_FN)} "
      f"({sum(1 for v in SPEC_SOURCE.values() if v=='v1-reuse')} v1-reuse, "
      f"{sum(1 for v in SPEC_SOURCE.values() if v=='v2-new')} v2-new); "
      f"proxy-unmatched (index fallback): {UNMATCHED_PROXY}")

# layers: checklist with_layers + contract strengths
LAYER_STRENGTH = {}
for pid in RETEST:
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
    """[(mask, strength, tag)] for every in-main v2 condition of pid."""
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((v2lib._LAYER_FN[layer](ctx, pid),
                    LAYER_STRENGTH.get((pid, layer), "factor"), layer))
    for s in CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        out.append((SPEC_FN[(pid, s["code"])](ctx),
                    SPEC_STRENGTH[(pid, s["code"])], s["code"]))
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
    """full, gates, noL1-full, conds (all in-main v2 conditions)."""
    if not CHECKLIST[pid]["has_textbook_checklist"]:
        return shape.copy(), shape.copy(), shape.copy(), []
    base = shape.copy()
    base &= ctx["contig20"]
    conds = conds_for(pid, ctx)
    full = apply_conds(base, conds)
    gates = apply_conds(base, conds, gates_only=True)
    noL1 = apply_conds(base, conds, skip_tags=("L1",))
    return full, gates, noL1, conds

# ---------------------------------------------------------------- fast outcome counts
def fast_counts(mask, C, t, step):
    """(n_occ, n, ties, up_count, down_count) for one mask, horizon 4 bars."""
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

# ---------------------------------------------------------------- WITHOUT normalisation (old files)
def frac(x):
    """Old-file rate -> fraction. None stays None; >1.5 means percent."""
    if x is None:
        return None
    return x / 100.0 if abs(x) > 1.5 else float(x)

def norm_arm(arm, direction, base_up, base_down):
    """Old-file arm -> canonical counts + fraction rates."""
    n_occ = int(arm["n_occ"]); n = int(arm["n"]); ties = int(arm["ties"])
    denom = n - ties
    up = arm.get("up_count"); dn = arm.get("down_count")
    pos = arm.get("pos")
    if up is None:
        up_pct = frac(arm.get("up_pct"))
        up = int(round(up_pct * denom)) if up_pct is not None else None
    if dn is None:
        dn = denom - up if up is not None else None
    if pos is None and direction in ("up", "down"):
        pos = up if direction == "up" else dn
    if direction == "up":
        win = (pos / denom) if denom else None
    elif direction == "down":
        win = (pos / denom) if denom else None
    else:
        win = None
    base = None
    if direction != "none":
        base = frac(arm.get("base_pct"))
        if base is None:
            base = base_up if direction == "up" else base_down
    return {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
            "pos": pos, "win": win,
            "up_count": up, "down_count": dn,
            "up": (up / denom) if (up is not None and denom) else None,
            "down": (dn / denom) if (dn is not None and denom) else None,
            "base": base, "base_up": base_up, "base_down": base_down}

def arm_from_counts(cnt, direction, base_up, base_down):
    n_occ, n, ties, up, dn = cnt
    denom = n - ties
    if direction == "up":
        pos = up; win = (up / denom) if denom else None; base = base_up
    elif direction == "down":
        pos = dn; win = (dn / denom) if denom else None; base = base_down
    else:
        pos = None; win = None; base = None
    return {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
            "pos": pos, "win": win,
            "up_count": up, "down_count": dn,
            "up": (up / denom) if denom else None,
            "down": (dn / denom) if denom else None,
            "base": base, "base_up": base_up, "base_down": base_down}

BASE = {}   # (tf, scope) -> (base_up, base_down, n_4bar)
for tf in TFS:
    for scope in ("global", "btc"):
        br = OLD[tf]["base_rates"].get("BTC" if scope == "btc" else scope)
        if br is None:
            br = OLD[tf]["base_rates"][scope]
        _up = frac(br["up_4bar"])
        _dn = frac(br["down_4bar"]) if "down_4bar" in br else (1.0 - _up if _up is not None else None)
        BASE[(tf, scope)] = (_up, _dn, int(br["n_4bar"]))
WITHOUT = {}  # (tf, scope, pid) -> canonical arm
for tf in TFS:
    for pid in RETEST:
        e = OLD[tf]["patterns"][pid]
        direction = v2lib._CHECKLIST[pid]["direction"]
        for scope in ("global", "btc"):
            bu, bd, _ = BASE[(tf, scope)]
            WITHOUT[(tf, scope, pid)] = norm_arm(e[scope]["without"], direction, bu, bd)

# ---------------------------------------------------------------- accumulation
# MAIN[(tf, scope, pid, arm)] -> [n_occ, n, ties, up, down]; arm in without/full/gates
MAIN = {}
VAR = {}   # (tf, scope, pid, variant_arm) -> counts list
VOL_FALSE = {tf: [] for tf in TFS}
MONO_VIOL = []

def acc(store, key, cnt):
    a = store.get(key)
    if a is None:
        store[key] = list(cnt)
    else:
        for i in range(5):
            a[i] += cnt[i]

def b16_variant_shape(ctx):
    """B16 shape with day-3 (i-2) any colour: drop bear(i-2) and the
    strictly-descending-closes legs (c3>c2, c2>c1); keep days 2 & 4 black,
    middle candles inside the first candle, last close above first high."""
    O, H, L, C = ctx["O"], ctx["H"], ctx["L"], ctx["C"]
    n = ctx["n"]
    idx_ok = np.zeros(n, dtype=bool); idx_ok[24:] = True
    up5 = S(C, 1) > S(C, 6)
    mid_in4 = (S(H, 3) < S(H, 4)) & (S(L, 3) > S(L, 4)) & \
              (S(H, 2) < S(H, 4)) & (S(L, 2) > S(L, 4)) & \
              (S(H, 1) < S(H, 4)) & (S(L, 1) > S(L, 4))
    return (idx_ok & ctx["contig20"] & up5
            & SB(ctx["LONG"], 4) & (S(C, 4) > S(O, 4))
            & (S(C, 3) < S(O, 3)) & (S(C, 1) < S(O, 1))
            & mid_in4 & ctx["LONG"] & (C > O) & (C > S(H, 4)))

def variant_masks(pid, shape, full, gates, noL1, conds, ctx):
    """{variant_arm_key: (mask, direction)} for pid (empty if none)."""
    out = {}
    C = ctx["C"]
    yl = lambda p: v2lib._third_low(ctx, p)
    if pid == "B06":
        out["long_reversal"] = (full, "up")
        out["short_retrace_swap"] = (noL1 & _retrace_down(ctx), "down")
        out["short_retrace_pure"] = (shape & ctx["contig20"] & _retrace_down(ctx), "down")
    elif pid == "B07":
        m_yl = full & yl("B07")
        out["yearlylow_reversal"] = (m_yl, "up")
        out["yearlylow_continuation"] = (m_yl, "down")
        out["retrace_reversal"] = (full, "up")
        out["retrace_variant"] = (noL1 & _retrace_up(ctx), "up")
    elif pid == "B12":
        out["with_trend"] = (full, "up")
        out["no_trend"] = (noL1, "up")
    elif pid == "B19":
        out["uptrend"] = (full, "up")
        out["bear_market"] = (noL1 & _down50(ctx) & ctx["LONG"], "up")
    elif pid == "B20":
        u1 = S(ctx["U"], 1); med_u1 = S(ctx["medU20"], 1)
        out["long_shadow"] = (full & (u1 > med_u1), "up")
        out["any_shadow"] = (full & (u1 > 0), "up")
    elif pid == "B13":
        out["definition"] = (full, "up")
        out["tall_selection"] = (full & SB(ctx["LONG"], 1) & ctx["LONG"], "up")
    elif pid == "B16":
        out["strict_descending"] = (full, "up")
        vshape = b16_variant_shape(ctx)
        out["any_colour_day3"] = (apply_conds(vshape, conds), "up")
    elif pid == "A15":
        out["uptrend"] = (full, "down")
        out["retrace_variant"] = (noL1 & _retrace_down(ctx), "down")
    elif pid == "A18":
        out["downtrend"] = (full, "up")
        out["retrace_variant"] = (noL1 & _retrace_up(ctx), "up")
    elif pid == "C35":
        m_yl = full & yl("C35")
        out["yearlylow_reversal"] = (m_yl, "up")
        out["yearlylow_continuation"] = (m_yl, "down")
        out["retrace_reversal"] = (full, "up")
        out["retrace_variant"] = (noL1 & _retrace_up(ctx), "up")
    return out

VAR_DIR = {}  # (pid, variant_arm) -> direction
VAR_PIDS = ["B06", "B07", "B12", "B19", "B20", "B13", "B16", "A15", "A18", "C35"]

t_start = time.time()
for tf in TFS:
    step = v2lib.TF_STEPS[tf]
    for ci, coin in enumerate(v2lib.COINS_200):
        t, O, H, L, C, V = v2lib.load_coin(coin, tf)
        ctx = prep2(t, O, H, L, C, V, step)
        if not ctx["volume_ok"]:
            VOL_FALSE[tf].append(coin)
        shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
        for pid in RETEST:
            shape = shapes[pid]
            full, gates, noL1, conds = with_masks(pid, shape, ctx)
            for scope in (("global",) if coin != "BTC" else ("global", "btc")):
                acc(MAIN, (tf, scope, pid, "without"), fast_counts(shape, C, t, step))
                acc(MAIN, (tf, scope, pid, "full"), fast_counts(full, C, t, step))
                acc(MAIN, (tf, scope, pid, "gates"), fast_counts(gates, C, t, step))
                if pid in VAR_PIDS:
                    for arm, (mask, direction) in variant_masks(
                            pid, shape, full, gates, noL1, conds, ctx).items():
                        VAR_DIR[(pid, arm)] = direction
                        acc(VAR, (tf, scope, pid, arm), fast_counts(mask, C, t, step))
        if ci % 50 == 49:
            print(f"  {tf} {ci+1}/200 coins, {time.time()-t_start:.0f}s", flush=True)
    print(f"DONE {tf}  {time.time()-t_start:.0f}s", flush=True)

# ---------------------------------------------------------------- verification: WITHOUT recomputed vs old files
print("--- WITHOUT recomputation check (recomputed counts vs old files) ---")
worst = 0.0; worst_key = None
for tf in TFS:
    for pid in RETEST:
        for scope in ("global", "btc"):
            old = WITHOUT[(tf, scope, pid)]
            cnt = MAIN[(tf, scope, pid, "without")]
            for i, k in enumerate(["n_occ", "n", "ties", "up_count", "down_count"]):
                if old[k] != cnt[i]:
                    print(f"  MISMATCH {tf} {scope} {pid} {k}: old {old[k]} recomputed {cnt[i]}")
            # win recomputed from counts vs old win
            direction = v2lib._CHECKLIST[pid]["direction"]
            rec = arm_from_counts(cnt, direction, *BASE[(tf, scope)][:2])
            if direction != "none" and old["win"] is not None and rec["win"] is not None:
                d = abs(old["win"] - rec["win"])
                if d > worst:
                    worst, worst_key = d, (tf, scope, pid)
print(f"  max |win recomputed - win old| = {worst:.6g} at {worst_key} (expect ~0)")

# monotonicity: full <= without, gates in [full, without] on n_occ
for tf in TFS:
    for pid in RETEST:
        for scope in ("global", "btc"):
            w = MAIN[(tf, scope, pid, "without")][0]
            f = MAIN[(tf, scope, pid, "full")][0]
            g = MAIN[(tf, scope, pid, "gates")][0]
            if not (f <= w and f <= g <= w):
                MONO_VIOL.append((tf, scope, pid, w, f, g))
print(f"--- monotonicity violations: {len(MONO_VIOL)} ---")
for v in MONO_VIOL:
    print("  ", v)

# A06 / A18 unchanged verification vs v1 WITH (per-TF + pooled later)
print("--- A06/A18 WITH unchanged vs v1 ---")
for pid in ("A06", "A18"):
    bad = 0
    for tf in TFS:
        for scope in ("global", "btc"):
            for arm in ("full", "gates"):
                v1 = OLD[tf]["patterns"][pid][scope][arm]
                direction = v2lib._CHECKLIST[pid]["direction"]
                bu, bd, _ = BASE[(tf, scope)]
                v1n = norm_arm(v1, direction, bu, bd)
                cnt = MAIN[(tf, scope, pid, arm)]
                rec = arm_from_counts(cnt, direction, bu, bd)
                if (v1n["n_occ"], v1n["n"], v1n["ties"], v1n["pos"]) != \
                   (rec["n_occ"], rec["n"], rec["ties"], rec["pos"]):
                    bad += 1
                    print(f"  DIFF {pid} {tf} {scope} {arm}: v1 "
                          f"n_occ={v1n['n_occ']} n={v1n['n']} ties={v1n['ties']} pos={v1n['pos']} | "
                          f"v2 n_occ={rec['n_occ']} n={rec['n']} ties={rec['ties']} pos={rec['pos']}")
    print(f"  {pid}: {'UNCHANGED (all 24 arm/scope/TF cells identical)' if bad == 0 else f'{bad} differing cells'}")

json.dump({"main_keys": len(MAIN), "var_keys": len(VAR),
           "vol_false": VOL_FALSE, "mono_viol": MONO_VIOL,
           "elapsed_s": time.time() - t_start},
          open(os.path.join(HERE, "retest_v2_runlog.json"), "w"), indent=1)
# persist raw counts for the writer stage
import pickle
with open(os.path.join(HERE, "retest_v2_counts.pkl"), "wb") as f:
    pickle.dump({"MAIN": MAIN, "VAR": VAR, "VAR_DIR": VAR_DIR,
                 "VOL_FALSE": VOL_FALSE, "MONO_VIOL": MONO_VIOL}, f)
print(f"COUNTS SAVED  {time.time()-t_start:.0f}s")
