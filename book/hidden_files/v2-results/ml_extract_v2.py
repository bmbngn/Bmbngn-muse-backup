#!/usr/bin/env python3
"""ML v2.1 feature extraction for book v2: NEW term features only.

For each of the 63 audit-flagged directional patterns that gained at least
one implementable in-main v2.1 condition (66 re-run minus A06/A18/B08,
which gained none), compute the NEW term features for every occurrence in
the existing v1 tables (ml_features/{pid}_{tf}.npz), aligned to the v1
row order (verified: per-(pid,tf) row count AND timestamp array must match
the v1 table exactly, or the run aborts).

Rules (NOT in v2lib, which must not be modified):
  * v2.1 checklist/contract are read (contract_version 2.1).
  * Flags come from parse_rule() copied verbatim (branch order included)
    from retest_v2.py / retest_v2p1.py -- the retest implementation.
    v2lib.with_mask is NEVER used here (it silently drops v2-new yearly
    specifics; verified live: A04 15m 1,924 vs correct 355).
  * Yearly OR-pairs (A04, C17, C18, C25, C28): BOTH yearly flags are
    separate features -- the ML learns the OR itself; they are NOT ANDed
    or ORed into one feature.
  * Variant patterns (B02, B10, B13, B21, C33, C34, A16): only the
    direction-consistent yearly tidbit (the implementable one in the v2.1
    checklist) is a feature; the opposite-direction tidbit is a separate
    variant arm, NOT a feature.
  * L4 confirmation stays EXCLUDED (uses candle i+1).
  * One binary flag per NEW implementable in-main v2.1 condition NOT
    already in the v1 feature set, PLUS its underlying continuous value.

Output: ml_features_v2/{pid}_{tf}.npz with t, y, coin, X_new, new_cols;
plus manifest.json. One TF at a time; each TF is checkpointed on disk.
"""
import sys, os, json, hashlib, time, re, warnings
warnings.filterwarnings("ignore")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
FEAT = os.path.join(HERE, "ml_features")
OUT = os.path.join(HERE, "ml_features_v2")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
EPS = 1e-12

V1 = {e["id"]: e for e in json.load(open(os.path.join(FEAT, "contract_at_run_checklist.json")))}
V21 = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
AUD = {p["pattern_id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-multisource-audit.json")))["patterns"]}
NEUT = {"A01", "A03", "C11", "C12", "C29"}
RERUN = [p for p in AUD if AUD[p]["verdict"] != "PASS" and p not in NEUT]
assert len(RERUN) == 66, f"rerun {len(RERUN)} != 66"

# ---------------------------------------------------------------- helpers (same as ml_extract.py)
def S(arr, lag):
    out = np.empty_like(np.asarray(arr, dtype=float))
    out[:lag] = np.nan
    if lag < len(out):
        out[lag:] = np.asarray(arr, dtype=float)[:-lag] if lag else arr
    return out

def SB(arr, lag):
    return v2lib._sh(np.asarray(arr, dtype=bool), lag, False)

def safe_div(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.asarray(a, dtype=float) / np.where(np.abs(np.asarray(b, dtype=float)) < EPS, np.nan, b)
    return np.where(np.isfinite(r), r, 0.0)

def safe_log_ratio(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.log(np.where(np.asarray(a, dtype=float) > EPS, a, np.nan) /
                   np.where(np.asarray(b, dtype=float) > EPS, b, np.nan))
    return np.where(np.isfinite(r), r, 0.0)

def clip(a):
    return np.clip(np.where(np.isfinite(a), a, 0.0), -20.0, 20.0)

# ---------------------------------------------------------------- rule parser: copied verbatim from retest_v2.py
# (branch order preserved -- it matters, e.g. retrace rules must hit the
# "while the 10-bar trend is ..." branches before the plain trend ones).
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

# ---------------------------------------------------------------- continuous values for NEW rules
# One continuous column per new specific, except a yearly-high rule that
# also carries a regime leg (two: range position + 50-bar trend value).
def _range_pos(ctx, pid):
    lo, hi = v2lib._lo365(ctx), v2lib._hi365(ctx)
    return safe_div(v2lib._pat_low(ctx, v2lib.SPAN[pid]) - lo, hi - lo)

def _range_pos_hi(ctx, pid):
    lo, hi = v2lib._lo365(ctx), v2lib._hi365(ctx)
    return safe_div(v2lib._pat_high(ctx, v2lib.SPAN[pid]) - lo, hi - lo)

def _trend50_signed(ctx):
    C = ctx["C"]
    return safe_div(S(C, 1) - S(C, 51), S(C, 51))

def _long_body_rel_min(ctx, rule):
    lags = [int(x) if x else 0 for x in re.findall(r"B\[i(?:-(\d+))?\]", rule)]
    vals = [safe_log_ratio(S(ctx["B"], lg) if lg else ctx["B"], ctx["med20"]) for lg in lags]
    return np.nanmin(np.column_stack(vals), axis=1) if len(vals) > 1 else vals[0]

def cont_values(rule, pid, code, ctx):
    """{colname: array} of continuous values for one NEW specific rule."""
    r = rule
    if r.startswith("Pattern low sits within the lowest third"):
        return {code + "_range_pos": clip(_range_pos(ctx, pid))}
    if r.startswith("Pattern high sits within the highest third"):
        out = {code + "_range_pos_hi": clip(_range_pos_hi(ctx, pid))}
        if " AND C[i-1] > C[i-51]" in r or " AND C[i-1] < C[i-51]" in r:
            out[code + "_trend50"] = clip(_trend50_signed(ctx))
        return out
    if r.startswith("U[i]+W[i] > median combined shadow"):
        return {code + "_shadow_ratio": clip(safe_log_ratio(ctx["U"] + ctx["W"], ctx["medUW20"]))}
    if r == "R[i] > median(R[i-20..i-1])":
        return {code + "_range_ratio": clip(safe_log_ratio(ctx["R"], ctx["med_range20"]))}
    if r.startswith("C[i] < EMA50"):
        return {code + "_close_vs_ema": clip(safe_div(ctx["C"] - v2lib._ema50(ctx), ctx["C"]))}
    if "while the 10-bar trend is down (L1 down leg)" in r or \
       "while the 10-bar trend is up (L1 up leg)" in r:
        return {code + "_trend50": clip(_trend50_signed(ctx))}
    if r.startswith("C[i-1] > C[i-51] (50-bar trend up") or \
       r.startswith("C[i-1] < C[i-51] (50-bar trend down"):
        return {code + "_trend50": clip(_trend50_signed(ctx))}
    if r == "max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])":
        return {code + "_range_ratio": clip(safe_log_ratio(_pat_range(ctx, 3), ctx["med_range20"]))}
    if r == "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])":
        return {code + "_range_ratio": clip(safe_log_ratio(_pat_range(ctx, 5), ctx["med_range20"]))}
    if ">= 2x median body of prior 20 bars (LONG" in r:
        return {code + "_body_rel_min": clip(_long_body_rel_min(ctx, r))}
    if r == "B[i] > 0.10 x R[i]":
        return {code + "_body_frac": clip(safe_div(ctx["B"], ctx["R"]))}
    if r == "U[i] > median upper shadow of prior 20 bars":
        return {code + "_up_ratio": clip(safe_log_ratio(ctx["U"], ctx["medU20"]))}
    if r in ("C[i-3] > C[i-4]", "C[i-3] < C[i-4]"):
        return {code + "_close_diff": clip(safe_div(S(ctx["C"], 3) - S(ctx["C"], 4), S(ctx["R"], 3)))}
    if r.startswith("C[i-3]<O[i-3] AND C[i-1]<O[i-1]"):
        b3 = safe_div(S(ctx["C"], 3) - S(ctx["O"], 3), S(ctx["R"], 3))
        b1 = safe_div(S(ctx["C"], 1) - S(ctx["O"], 1), S(ctx["R"], 1))
        return {code + "_body_signed_min": clip(np.minimum(b3, b1))}
    if r.startswith("V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]"):
        vals = [safe_log_ratio(S(ctx["V"], lg), S(ctx["V"], 4)) for lg in (1, 2, 3)]
        return {code + "_vol_ratio_min": clip(np.nanmin(np.column_stack(vals), axis=1))}
    if r.startswith("max(H[i-10..i-1]) == max(H[i-20..i-1])"):
        return {code + "_high_gap": clip(safe_div(ctx["maxH10"] - ctx["maxH20"], ctx["med_range20"]))}
    if r.startswith("C[i-1] < C[i-21] AND C[i-1] > C[i-31]"):
        return {code + "_window_pos": clip(safe_div(S(ctx["C"], 1) - S(ctx["C"], 31),
                                                    S(ctx["C"], 21) - S(ctx["C"], 31)))}
    if r == "NOT (O[i]==O[i-1] AND C[i]==C[i-1])":
        d = np.maximum(np.abs(ctx["O"] - S(ctx["O"], 1)), np.abs(ctx["C"] - S(ctx["C"], 1)))
        return {code + "_diff_max": clip(safe_div(d, ctx["R"]))}
    if r == "NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])":
        d = np.maximum(np.abs(S(ctx["O"], 1) - S(ctx["O"], 2)), np.abs(S(ctx["C"], 1) - S(ctx["C"], 2)))
        return {code + "_diff_max": clip(safe_div(d, S(ctx["R"], 1)))}
    if r == "C[i] < O[i-1]":
        return {code + "_close_vs_open1": clip(safe_div(S(ctx["O"], 1) - ctx["C"], S(ctx["R"], 1)))}
    raise ValueError(f"no continuous def for rule: {r!r}")

def prep2(t, O, H, L, C, V, step_ms):
    ctx = v2lib.prep(t, O, H, L, C, V, step_ms)
    ctx["medU20"] = v2lib._roll_median_prev(ctx["U"], 20)
    ctx["medUW20"] = v2lib._roll_median_prev(ctx["U"] + ctx["W"], 20)
    ctx["maxH10"] = v2lib._roll_max_prev(ctx["H"], 10)
    ctx["maxH20"] = v2lib._roll_max_prev(ctx["H"], 20)
    return ctx

# ---------------------------------------------------------------- new-feature spec per pattern
def _cont_colnames(rule, code):
    if rule.startswith("Pattern low sits within the lowest third"):
        return [code + "_range_pos"]
    if rule.startswith("Pattern high sits within the highest third"):
        out = [code + "_range_pos_hi"]
        if " AND C[i-1] > C[i-51]" in rule or " AND C[i-1] < C[i-51]" in rule:
            out.append(code + "_trend50")
        return out
    if rule.startswith("U[i]+W[i] > median combined shadow"):
        return [code + "_shadow_ratio"]
    if rule == "R[i] > median(R[i-20..i-1])":
        return [code + "_range_ratio"]
    if rule.startswith("C[i] < EMA50"):
        return [code + "_close_vs_ema"]
    if "while the 10-bar trend is down (L1 down leg)" in rule or \
       "while the 10-bar trend is up (L1 up leg)" in rule:
        return [code + "_trend50"]
    if rule.startswith("C[i-1] > C[i-51] (50-bar trend up") or \
       rule.startswith("C[i-1] < C[i-51] (50-bar trend down"):
        return [code + "_trend50"]
    if rule in ("max(H[i-2..i]) - min(L[i-2..i]) > median(R[i-20..i-1])",
                "max(H[i-4..i]) - min(L[i-4..i]) > median(R[i-20..i-1])"):
        return [code + "_range_ratio"]
    if ">= 2x median body of prior 20 bars (LONG" in rule:
        return [code + "_body_rel_min"]
    if rule == "B[i] > 0.10 x R[i]":
        return [code + "_body_frac"]
    if rule == "U[i] > median upper shadow of prior 20 bars":
        return [code + "_up_ratio"]
    if rule in ("C[i-3] > C[i-4]", "C[i-3] < C[i-4]"):
        return [code + "_close_diff"]
    if rule.startswith("C[i-3]<O[i-3] AND C[i-1]<O[i-1]"):
        return [code + "_body_signed_min"]
    if rule.startswith("V[i-3]<V[i-4] AND V[i-2]<V[i-4] AND V[i-1]<V[i-4]"):
        return [code + "_vol_ratio_min"]
    if rule.startswith("max(H[i-10..i-1]) == max(H[i-20..i-1])"):
        return [code + "_high_gap"]
    if rule.startswith("C[i-1] < C[i-21] AND C[i-1] > C[i-31]"):
        return [code + "_window_pos"]
    if rule == "NOT (O[i]==O[i-1] AND C[i]==C[i-1])":
        return [code + "_diff_max"]
    if rule == "NOT (O[i-1]==O[i-2] AND C[i-1]==C[i-2])":
        return [code + "_diff_max"]
    if rule == "C[i] < O[i-1]":
        return [code + "_close_vs_open1"]
    raise ValueError(f"no continuous colnames for rule: {rule!r}")

def new_spec2(pid):
    """(cols, builders) -- clean version using _cont_colnames."""
    v1, v21 = V1[pid], V21[pid]
    cols, builders = [], []
    for layer in sorted(set(v21["with_layers"]) - set(v1["with_layers"])):
        assert layer == "L2", (pid, layer)
        cols += ["L2_flag", "L2_vol_ratio"]
        def _l2(ctx, pid=pid):
            flag = v2lib._l2_mask(ctx, pid).astype(np.float32)
            return np.column_stack([flag, clip(safe_log_ratio(ctx["V"], ctx["med_vol20"])).astype(np.float32)])
        builders.append((["L2_flag", "L2_vol_ratio"], _l2))
    s1 = {s["code"] for s in v1["with_specific"] if s["implementable"]}
    for s in v21["with_specific"]:
        if not s["implementable"] or s["code"] in s1:
            continue
        code, rule = s["code"], s["rule"]
        assert rule is not None, (pid, code)
        flag_fn = parse_rule(rule, pid)
        ccols = _cont_colnames(rule, code)
        # cross-check: cont_values keys must match the static names
        cols.append(code + "_flag")
        cols += ccols
        def _mk(flag_fn=flag_fn, rule=rule, pid=pid, code=code, ccols=ccols):
            def _f(ctx):
                flag = flag_fn(ctx).astype(np.float32)
                vals = cont_values(rule, pid, code, ctx)
                assert list(vals.keys()) == ccols, (code, list(vals.keys()), ccols)
                parts = [flag.reshape(-1, 1)]
                for v in vals.values():
                    parts.append(np.asarray(v, dtype=np.float32).reshape(-1, 1))
                return np.column_stack(parts)
            return _f
        builders.append(([code + "_flag"] + ccols, _mk()))
    return cols, builders

# build the spec once; assert every new rule parses and every new code is covered
SPECS = {}
ZERO_NEW = []
for pid in RERUN:
    cols, builders = new_spec2(pid)
    if not cols:
        ZERO_NEW.append(pid)
    else:
        SPECS[pid] = (cols, builders)
print(f"re-run patterns: {len(RERUN)}; with new features: {len(SPECS)}; zero-new: {ZERO_NEW}", flush=True)
print(f"total new columns: {sum(len(c) for c, _ in SPECS.values())}", flush=True)

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    tfs = sys.argv[1].split(",") if len(sys.argv) > 1 else TFS
    manifest_path = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {
        "contract_md5": md5(os.path.join(HIDDEN, "v2-conditions.json")),
        "checklist_md5": md5(os.path.join(HIDDEN, "v2-conditions-checklist.json")),
        "v1_contract_md5": md5(os.path.join(FEAT, "contract_at_run_v2-conditions.json")),
        "v1_checklist_md5": md5(os.path.join(FEAT, "contract_at_run_checklist.json")),
        "window": "2024-03-01..2026-11-27",
        "outcome": "sign of close 4 bars after completion vs completion close, ties excluded",
        "rerun_patterns": RERUN, "zero_new_patterns": ZERO_NEW,
        "new_cols": {pid: cols for pid, (cols, _) in SPECS.items()},
        "files": {}}
    for tf in tfs:
        step = v2lib.TF_STEPS[tf]
        # preallocate exact-size arrays from the v1 tables
        ref = {}
        store = {}
        for pid, (cols, _) in SPECS.items():
            fn1 = os.path.join(FEAT, f"{pid}_{tf}.npz")
            if not os.path.exists(fn1):
                # v1 table absent == zero occurrences (manifest: n=0);
                # v2 table is empty too, row alignment trivially holds.
                ref[pid] = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int8),
                            np.zeros(0, dtype=np.int16))
                store[pid] = {"t": np.empty(0, dtype=np.int64),
                              "X": np.zeros((0, len(cols)), dtype=np.float32),
                              "off": 0, "n": 0}
                continue
            d = np.load(fn1)
            n = len(d["y"])
            ref[pid] = (d["t"], d["y"], d["coin"])
            store[pid] = {"t": np.empty(n, dtype=np.int64),
                          "X": np.zeros((n, len(cols)), dtype=np.float32),
                          "off": 0, "n": n}
        t0 = time.time()
        for ci, coin in enumerate(v2lib.COINS_200):
            try:
                t, O, H, L, C, V = v2lib.load_coin(coin, tf)
            except FileNotFoundError:
                print(f"  {tf} {coin}: NO DATA", flush=True)
                continue
            ctx = prep2(t, O, H, L, C, V, step)
            shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
            n = len(C)
            for pid, (cols, builders) in SPECS.items():
                occ = np.where(shapes[pid])[0]
                if len(occ) == 0:
                    continue
                inb = occ + 4 < n
                ok = np.zeros(len(occ), dtype=bool)
                ok[inb] = (t[occ[inb] + 4] - t[occ[inb]] == 4 * step)
                oi = occ[ok]
                if len(oi) == 0:
                    continue
                diff = C[oi + 4] - C[oi]
                keep = diff != 0
                oi = oi[keep]
                if len(oi) == 0:
                    continue
                # new features at these occurrence indices
                feats = np.column_stack([b(ctx)[oi] for _, b in builders]).astype(np.float32)
                st = store[pid]
                o, k = st["off"], len(oi)
                if o + k > st["n"]:
                    raise RuntimeError(f"cap exceeded {pid} {tf}: {o+k} > {st['n']}")
                st["t"][o:o + k] = t[oi]
                st["X"][o:o + k] = feats
                st["off"] += k
            if (ci + 1) % 50 == 0:
                print(f"  {tf}: {ci+1}/200 coins, {time.time()-t0:.0f}s", flush=True)
        # verify row alignment + write
        for pid, (cols, _) in SPECS.items():
            st = store[pid]
            tv, yv, coinv = ref[pid]
            if st["off"] != st["n"]:
                raise RuntimeError(f"ROW COUNT MISMATCH {pid} {tf}: extracted {st['off']} vs v1 {st['n']}")
            if not np.array_equal(st["t"], tv):
                bad = np.where(st["t"] != tv)[0]
                raise RuntimeError(f"TIMESTAMP MISMATCH {pid} {tf}: {len(bad)} rows differ, first {bad[:5]}")
            fn = os.path.join(OUT, f"{pid}_{tf}.npz")
            np.savez_compressed(fn, t=tv, y=yv, coin=coinv,
                                X_new=st["X"], new_cols=np.array(cols))
            manifest["files"][f"{pid}_{tf}"] = {"n": int(st["n"]), "n_new_cols": len(cols),
                                                "new_cols": cols, "t_match_v1": True}
            del store[pid]
        json.dump(manifest, open(manifest_path, "w"), indent=1)
        print(f"TF {tf} DONE in {time.time()-t0:.0f}s (verified t-match for {len(SPECS)} patterns)", flush=True)
    print("EXTRACTION V2 COMPLETE", flush=True)

if __name__ == "__main__":
    main()
