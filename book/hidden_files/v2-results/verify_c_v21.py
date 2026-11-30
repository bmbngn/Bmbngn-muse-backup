#!/usr/bin/env python3
"""v2.1 chart re-verification for C patterns (book v2 patch worker).

Replicates the condition implementation from retest_v2.py + retest_v2p1.py
(cond_entries / with_masks21) — does NOT use v2lib.with_mask, which silently
drops the v2-new yearly specifics. Importing retest_v2(.py)/retest_v2p1(.py)
would run their full scans, so the rule parser + SPEC_FN builder are copied
here verbatim in logic, reading the CURRENT v2.1 contract/checklist files.

Usage: python3 verify_c_v21.py            # verify all manifest-c charts
       python3 verify_c_v21.py --out FILE # write JSON report
"""
import sys, os, json, re
from datetime import datetime, timezone
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CHARTS = os.path.join(HIDDEN, 'v2-charts')
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
PIDS = [f'C{i:02d}' for i in range(1, 41)]
CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
assert json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["contract_version"] == "2.1"
DIST = json.load(open(os.path.join(CHARTS, 'dist_c.json')))
MANIFEST = json.load(open(os.path.join(CHARTS, 'manifest-c.json')))
DIR = {}
for pid in PIDS:
    d = CHECKLIST[pid]['direction']
    DIR[pid] = {'up': 1, 'down': -1, 'none': 0}[d]

# ---- rule parser (copied from retest_v2.py / retest_v2p1.py, unchanged) ----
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

# ---- build SPEC_FN for all C patterns (retest_v2 logic, v2.1 files) ----
OLD_CHK = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist-v1.json")))}
SPEC_FN = {}
SPEC_STRENGTH = {}
for pid in PIDS:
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
missing = [(pid, s["code"]) for pid in PIDS for s in CHECKLIST[pid]["with_specific"]
           if s.get("rule") is not None and (pid, s["code"]) not in SPEC_FN]
assert not missing, f"missing specific fns: {missing}"
print(f"specific fns built for C: {len(SPEC_FN)}", flush=True)

LAYER_STRENGTH = {}
for pid in PIDS:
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
    """[(tag, mask, strength, [codes])] for main WITH-v2.1.
    Yearly OR-group contributes ONE entry (low | high)."""
    out = []
    for layer in CHECKLIST[pid]["with_layers"]:
        out.append((layer, v2lib._LAYER_FN[layer](ctx, pid),
                    LAYER_STRENGTH.get((pid, layer), "factor"), [layer]))
    specs = [s for s in CHECKLIST[pid]["with_specific"] if s["implementable"]]
    grouped = [s for s in specs if s.get("regime_group") == "yearly_pair"]
    assert len(grouped) in (0, 2), (pid, grouped)
    if len(grouped) == 2:
        m = SPEC_FN[(pid, grouped[0]["code"])](ctx) | SPEC_FN[(pid, grouped[1]["code"])](ctx)
        out.append(("yearly_pair", m, "factor", [s["code"] for s in grouped]))
    for s in specs:
        if s in grouped:
            continue
        out.append((s["code"], SPEC_FN[(pid, s["code"])](ctx), SPEC_STRENGTH[(pid, s["code"])], [s["code"]]))
    return out

def cond_status(pid, ctx, idx):
    """{code: bool} per in-main condition code at idx (yearly codes individually)."""
    out = {}
    for layer in CHECKLIST[pid]["with_layers"]:
        out[layer] = bool(v2lib._LAYER_FN[layer](ctx, pid)[idx])
    specs = [s for s in CHECKLIST[pid]["with_specific"] if s["implementable"]]
    for s in specs:
        out[s["code"]] = bool(SPEC_FN[(pid, s["code"])](ctx)[idx])
    return out

def with_full(pid, shape, ctx):
    if not CHECKLIST[pid]["has_textbook_checklist"]:
        return shape.copy()
    base = shape.copy()
    base &= ctx["contig20"]
    full = base.copy()
    for _tag, mask, _st, _codes in cond_entries(pid, ctx):
        full &= mask
    return full

def load_idx(coin, tf, date_utc):
    step = v2lib.TF_STEPS[tf]
    t, O, H, L, C, Vv = v2lib.load_coin(coin, tf)
    ts = int(datetime.strptime(date_utc, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() * 1000)
    hits = np.where(t == ts)[0]
    if len(hits) == 0:
        return None, None, None
    idx = int(hits[0])
    ctx = prep2(t, O, H, L, C, Vv, step)
    shapes = v2lib.detect_all(O, H, L, C, Vv, t=t, step_ms=step)
    return (t, O, H, L, C, Vv, ctx, shapes, idx), step, ts

def verify_chart(pid, slot, entry):
    """entry: manifest winner/loser dict (or None). Returns report dict."""
    if entry is None:
        return {"slot": slot, "exists": False, "kept": None, "reason": "no chart in manifest"}
    coin, tf, date_utc = entry["coin"], entry["tf"], entry["date_utc"]
    loaded, step, _ts = load_idx(coin, tf, date_utc)
    if loaded is None:
        return {"slot": slot, "exists": True, "kept": False, "reason": f"date {date_utc} not found in {coin} {tf} series",
                "coin": coin, "tf": tf, "date_utc": date_utc}
    t, O, H, L, C, Vv, ctx, shapes, idx = loaded
    shape = bool(shapes[pid][idx])
    full = with_full(pid, shapes[pid], ctx)
    full_i = bool(full[idx])
    if idx + 4 >= len(C) or t[idx+4] - t[idx] != 4 * step:
        return {"slot": slot, "exists": True, "kept": False, "reason": "no valid 4-bar outcome at index",
                "coin": coin, "tf": tf, "date_utc": date_utc, "shape": shape, "full": full_i}
    ret4 = float((C[idx+4] - C[idx]) / C[idx])
    cond = cond_status(pid, ctx, idx)
    met = [c for c, v in cond.items() if v]
    failed = [c for c, v in cond.items() if not v]
    d = DIR[pid]
    rep = {"slot": slot, "exists": True, "coin": coin, "tf": tf, "date_utc": date_utc,
           "idx": idx, "shape": shape, "full": full_i, "ret4_pct": round(ret4*100, 4),
           "cond_met": met, "cond_failed": failed}
    if slot in ("winner1", "winner2"):
        if d == 0:
            ok = shape and full_i and abs(ret4) <= DIST[tf]["median_abs_ret4"]
            rep["kept"] = bool(ok)
            rep["reason"] = ("kept: WITH-FULL v2.1, small |4-bar move|" if ok else
                             f"FAIL: shape={shape} full={full_i} |ret4|={abs(ret4)*100:.2f}% vs median {DIST[tf]['median_abs_ret4']*100:.2f}%")
        else:
            ok = shape and full_i and (ret4 * d > 0)
            rep["kept"] = bool(ok)
            rep["reason"] = ("kept: WITH-FULL v2.1, positive 4-bar outcome" if ok else
                             f"FAIL: shape={shape} full={full_i} ret4={ret4*100:+.2f}% dir={d} failed={failed}")
    else:  # loser
        if d == 0:
            ok = shape and (abs(ret4) >= DIST[tf]["q75_abs_ret4"]) and (not full_i)
            rep["kept"] = bool(ok)
            rep["reason"] = ("kept: shape, strong move, checklist-violating (not WITH-FULL)" if ok else
                             f"FAIL: shape={shape} full={full_i} |ret4|={abs(ret4)*100:.2f}% vs q75 {DIST[tf]['q75_abs_ret4']*100:.2f}%")
        else:
            ok = shape and (ret4 * d < 0) and (not full_i)
            rep["kept"] = bool(ok)
            rep["reason"] = ("kept: shape, negative outcome, checklist-violating (not WITH-FULL)" if ok else
                             f"FAIL: shape={shape} full={full_i} ret4={ret4*100:+.2f}% dir={d} failed={failed}")
    return rep

def main():
    out = {}
    for entry in MANIFEST:
        pid = entry["id"]
        rep = {"id": pid, "name": entry["name"], "charts": {}}
        for slot in ("winner1", "winner2", "loser"):
            r = verify_chart(pid, slot, entry.get(slot))
            rep["charts"][slot] = r
            print(f"{pid} {slot}: kept={r.get('kept')} {r.get('reason')}", flush=True)
        out[pid] = rep
    path = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else os.path.join(HERE, 'verify_c_v21.json')
    json.dump(out, open(path, 'w'), indent=1)
    print(f"WROTE {path}", flush=True)

if __name__ == "__main__":
    main()
