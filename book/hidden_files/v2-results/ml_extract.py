#!/usr/bin/env python3
"""ML feature extraction for book v2: shape-only vs shape + final terms.

One pass over the 200-coin, 1 Mar 2024-27 Nov 2026 dataset (6 TFs).
For each directional pattern (95; NEUT A01/A03/C11/C12/C29 excluded):
  - occurrence = shape completion at bar i (v2lib.detect_all, verbatim shapes)
    with a valid 4-bar outcome (t[i+4]-t[i]==4*step); ties excluded.
  - y = 1 if close 4 bars after completion moves in the pattern direction.
  - (a) SHAPE-ONLY features: continuous quantities of the pattern's own
    candles (completion + 2 preceding candles + span aggregates). No trend,
    no volume, no 20-bar-extreme distance, no confirmation (i+1).
  - (b) SHAPE + FINAL TERMS: (a) plus, per implementable in-main checklist
    condition, a binary flag (exact v2lib rule) and its underlying
    continuous value. L4 confirmation is EXCLUDED from both sets.
  - Patterns with has_textbook_checklist=false get no term features:
    (b) == (a) for them, by construction (v2lib with_mask rule).

Output: ml_features/{pid}_{tf}.npz with t, y, coin, X_shape, X_terms,
shape_cols, term_cols; plus manifest.json. Memmap-backed accumulation
(row caps from the retest results' WITHOUT n_occ, +2% margin) so RAM
stays flat. Contract snapshot (md5) recorded in manifest.
"""
import sys, os, json, hashlib, time, warnings
warnings.filterwarnings("ignore")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ml_features")
TMP = os.path.join(OUT, "_mmap")
os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, HERE)
import v2lib

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
DIR_PIDS = [p for p in v2lib.PIDS if v2lib.PCLASS[p] != "NEUT"]
DIRECTION = {p: ("up" if v2lib.PCLASS[p] in ("BULL", "CONT-BULL") else "down")
             for p in DIR_PIDS}
EPS = 1e-12

# ---------------------------------------------------------------- helpers
def S(a, lag):
    out = np.empty_like(a, dtype=float)
    out[:lag] = np.nan
    if lag < len(a):
        out[lag:] = a[:-lag] if lag else a
    return out

def safe_div(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        r = a / np.where(np.abs(b) < EPS, np.nan, b)
    return np.where(np.isfinite(r), r, 0.0)

def safe_log_ratio(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.log(np.where(a > EPS, a, np.nan) / np.where(b > EPS, b, np.nan))
    return np.where(np.isfinite(r), r, 0.0)

def clip(a):
    return np.clip(np.where(np.isfinite(a), a, 0.0), -20.0, 20.0)

def span_extremes(ctx, span):
    H, L = ctx["H"], ctx["L"]
    mx, mn = H.copy(), L.copy()
    for k in range(1, span):
        mx = np.maximum(mx, S(H, k))
        mn = np.minimum(mn, S(L, k))
    return mx, mn

# ---------------------------------------------------------------- shape (a)
SHAPE_COLS = [
    "s_body_frac0", "s_up_frac0", "s_lo_frac0", "s_close_pos0",
    "s_body_rel0", "s_range_rel0", "s_body_frac1", "s_body_ratio_01",
    "s_range_ratio_01", "s_body_frac2", "s_span_range_rel", "s_span_move",
    "s_bull_frac", "s_body_ratio_12", "s_gap01", "s_gap12",
    "s_body_rel1", "s_signed_body0",
]

def shape_features(ctx, span):
    O, H, L, C = ctx["O"], ctx["H"], ctx["L"], ctx["C"]
    B, R, U, W = ctx["B"], ctx["R"], ctx["U"], ctx["W"]
    med20, medr = ctx["med20"], ctx["med_range20"]
    mxH, mnL = span_extremes(ctx, span)
    bull = np.zeros(len(C))
    for k in range(span):
        bull += (S(C, k) > S(O, k)).astype(float)
    bull /= span
    feats = np.column_stack([
        clip(safe_div(B, R)), clip(safe_div(U, R)), clip(safe_div(W, R)),
        clip(safe_div(C - L, R)),
        clip(safe_log_ratio(B, med20)), clip(safe_log_ratio(R, medr)),
        clip(safe_div(S(B, 1), S(R, 1))),
        clip(safe_log_ratio(B, S(B, 1))),
        clip(safe_log_ratio(R, S(R, 1))),
        clip(safe_div(S(B, 2), S(R, 2))),
        clip(safe_log_ratio(mxH - mnL, medr)),
        clip(safe_div(C - S(C, span - 1), np.where(mxH - mnL < EPS, np.nan, mxH - mnL))),
        bull,
        clip(safe_log_ratio(S(B, 1), S(B, 2))),
        clip(safe_div(O - S(C, 1), S(R, 1))),
        clip(safe_div(S(O, 1) - S(C, 2), S(R, 2))),
        clip(safe_log_ratio(S(B, 1), med20)),
        clip(safe_div(C - O, R)),
    ])
    return feats

# ---------------------------------------------------------------- layers
def layer_features(ctx, pid):
    """Returns (cols, full-length float32 array) of term features for
    L1/L2/L3 that are in_main for this pattern (contract, via v2lib.LAYERS).
    Flag columns are 0/1; continuous columns are the underlying value."""
    cols, arrs = [], []
    C, V = ctx["C"], ctx["V"]
    layers = v2lib.LAYERS[pid]
    if "L1" in layers:
        flag = v2lib._l1_mask(ctx, pid).astype(float)
        m10 = ctx["med10"]
        mv10 = safe_div(S(C, 1) - S(C, 11), S(C, 11))
        mv5 = safe_div(S(C, 1) - S(C, 6), S(C, 6))
        cols += ["L1_flag", "L1_mag_ratio", "L1_move10_signed", "L1_move5_signed"]
        arrs += [flag, clip(np.abs(mv10) / m10 if np.isfinite(m10) and m10 > 0 else np.zeros(len(C))),
                 clip(mv10 / m10 if np.isfinite(m10) and m10 > 0 else np.zeros(len(C))),
                 clip(mv5 / m10 if np.isfinite(m10) and m10 > 0 else np.zeros(len(C)))]
    if "L2" in layers:
        flag = v2lib._l2_mask(ctx, pid).astype(float)
        cols += ["L2_flag", "L2_vol_ratio"]
        arrs += [flag, clip(safe_log_ratio(V, ctx["med_vol20"]))]
    if "L3" in layers:
        flag = v2lib._l3_mask(ctx, pid).astype(float)
        if v2lib.PCLASS[pid] == "BULL":
            dist = safe_log_ratio(ctx["L"], ctx["minL20"])
        else:
            dist = safe_log_ratio(ctx["H"], ctx["maxH20"])
        cols += ["L3_flag", "L3_dist"]
        arrs += [flag, clip(dist)]
    if arrs:
        return cols, np.column_stack(arrs).astype(np.float32)
    return cols, np.zeros((len(C), 0), dtype=np.float32)

# ---------------------------------------------------------------- specifics
# Each entry: code -> fn(ctx) returning {colname: full-length array}.
# Flag comes from v2lib.SPECIFIC_FN (exact retest rule). Continuous values
# are the measured quantity the flag thresholds, candles <= i only.
def _range_pos(ctx, pid):
    lo, hi = v2lib._lo365(ctx), v2lib._hi365(ctx)
    pos = safe_div(v2lib._pat_low(ctx, v2lib.SPAN[pid]) - lo, hi - lo)
    return pos

def _range_pos_hi(ctx, pid):
    lo, hi = v2lib._lo365(ctx), v2lib._hi365(ctx)
    return safe_div(v2lib._pat_high(ctx, v2lib.SPAN[pid]) - lo, hi - lo)

def _trend50(ctx):
    C = ctx["C"]
    return safe_div(S(C, 1) - S(C, 51), S(C, 51))

def _contain(ctx):
    H, L, R = ctx["H"], ctx["L"], ctx["R"]
    m = np.full(len(H), np.nan)
    vals = []
    for k in (1, 2, 3):
        vals.append(np.minimum(S(H, 4) - S(H, k), S(L, k) - S(L, 4)))
    m = np.nanmin(np.column_stack(vals), axis=1)
    return safe_div(m, S(R, 4))

def _body_signed(ctx):
    return safe_div(ctx["C"] - ctx["O"], ctx["R"])

SPEC_CONT = {
    "B01-S2": lambda c: {"B01-S2_cov_min": clip(np.minimum(
        safe_log_ratio(c["B"], S(c["B"], 1)), safe_log_ratio(c["B"], S(c["B"], 2))))},
    "B02-S1": lambda c: {"B02-S1_body_signed": clip(_body_signed(c))},
    "B03-S2": lambda c: {"B03-S2_close_vs_mid": clip(safe_div(
        c["C"] - v2lib._mid(c["O"], c["C"], 2), S(c["R"], 2)))},
    "B05-S2": lambda c: {"B05-S2_body_frac": clip(safe_div(c["B"], c["R"]))},
    "B06-S1": lambda c: {"B06-S1_body_ratio": clip(safe_log_ratio(c["B"], S(c["B"], 1)))},
    "B07-S1": lambda c: {"B07-S1_body_rel": clip(safe_log_ratio(S(c["B"], 1), c["med20"])),
                         "B07-S1_bear_frac": clip(safe_div(S(c["O"], 1) - S(c["C"], 1), S(c["R"], 1)))},
    "B09-S2": lambda c: {"B09-S2_body_rel": clip(safe_log_ratio(c["B"], c["med20"])),
                         "B09-S2_close_vs_open2": clip(safe_div(c["C"] - S(c["O"], 2), S(c["R"], 2)))},
    "B10-S1": lambda c: {"B10-S1_close_vs_open2": clip(safe_div(c["C"] - S(c["O"], 2), S(c["R"], 2)))},
    "B11-S1": lambda c: {"B11-S1_close_vs_close1": clip(safe_div(c["C"] - S(c["C"], 1), S(c["R"], 1)))},
    "B14-S1": lambda c: {"B14-S1_contain": clip(_contain(c))},
    "B14-S2": lambda c: {"B14-S2_close_vs_close4": clip(safe_div(c["C"] - S(c["C"], 4), S(c["R"], 4)))},
    "B15-S3": lambda c: {"B15-S3_engulf_margin": clip(safe_div(np.minimum(
        c["O"] - S(c["H"], 1), S(c["L"], 1) - c["C"]), S(c["R"], 1)))},
    "B16-S2": lambda c: {"B16-S2_hold_margin": clip(safe_div(np.nanmin(np.column_stack([
        np.minimum(S(c["O"], k), S(c["C"], k)) - v2lib._mid(c["O"], c["C"], 4)
        for k in (1, 2, 3)]), axis=1), S(c["R"], 4)))},
    "B17-S1": lambda c: {"B17-S1_open_low_gap": clip(safe_div(c["O"] - c["L"], c["R"])),
                         "B17-S1_body_rel": clip(safe_log_ratio(c["B"], c["med20"]))},
    "S01-S1": lambda c: {"S01-S1_body_rel": clip(safe_log_ratio(c["B"], c["med20"]))},
    "S01-S2": lambda c: {"S01-S2_range_pos": clip(_range_pos(c, "S01"))},
    "S01-S3": lambda c: {"S01-S3_trend50": clip(_trend50(c))},
    "S02-S1": lambda c: {"S02-S1_range_pos": clip(_range_pos(c, "S02"))},
    "S02-S2": lambda c: {"S02-S2_close_vs_ema": clip(safe_div(c["C"] - v2lib._ema50(c), c["C"]))},
    "S03-S1": lambda c: {"S03-S1_range_pos": clip(_range_pos(c, "S03"))},
    "S03-S2": lambda c: {"S03-S2_body_rel_min": clip(safe_log_ratio(
        np.minimum(np.minimum(c["B"], S(c["B"], 1)), S(c["B"], 2)), c["med20"]))},
    "S05-S1": lambda c: {"S05-S1_body_signed": clip(_body_signed(c))},
    "S05-S2": lambda c: {"S05-S2_range_pos": clip(_range_pos(c, "S05")),
                         "S05-S2_range_rel": clip(safe_log_ratio(c["R"], c["med_range20"]))},
    "S06-S1": lambda c: {"S06-S1_range_pos": clip(_range_pos_hi(c, "S06"))},
    "S06-S2": lambda c: {"S06-S2_body_rel": clip(safe_log_ratio(S(c["B"], 2), c["med20"]))},
    "S07-S1": lambda c: {"S07-S1_range_pos": clip(_range_pos(c, "S07"))},
    "S07-S2": lambda c: {"S07-S2_trend50": clip(_trend50(c))},
    "S08-S2": lambda c: {"S08-S2_range_pos": clip(_range_pos(c, "S08"))},
    "S08-S3": lambda c: {"S08-S3_trend50": clip(_trend50(c))},
    "S10-S1": lambda c: {"S10-S1_shadow_vs_body": clip(safe_div(c["U"] + c["W"], S(c["B"], 1)))},
    "S10-S2": lambda c: {"S10-S2_trend50": clip(_trend50(c))},
    "S11-S2": lambda c: {"S11-S2_body_rel_min": clip(safe_log_ratio(
        np.minimum(c["B"], S(c["B"], 2)), c["med20"]))},
    "S13-S1": lambda c: {"S13-S1_shadow_max": clip(np.nanmax(np.column_stack([
        safe_div(c["U"], c["R"]), safe_div(c["W"], c["R"]),
        safe_div(S(c["U"], 1), S(c["R"], 1)), safe_div(S(c["W"], 1), S(c["R"], 1))]), axis=1))},
    "S13-S2": lambda c: {"S13-S2_body_rel_min": clip(safe_log_ratio(
        np.minimum(c["B"], S(c["B"], 1)), c["med20"]))},
    "S14-S1": lambda c: {"S14-S1_close_vs_open2": clip(safe_div(c["C"] - S(c["O"], 2), S(c["R"], 2)))},
    "S15-S1": lambda c: {"S15-S1_range_pos": clip(_range_pos(c, "S15"))},
    "S15-S2": lambda c: {"S15-S2_trend50": clip(_trend50(c))},
    "S15-S3": lambda c: {"S15-S3_body_rel": clip(safe_log_ratio(S(c["B"], 1), c["med20"]))},
    "S17-S1": lambda c: {"S17-S1_range_pos": clip(_range_pos(c, "S17"))},
    "S17-S2": lambda c: {"S17-S2_trend50": clip(_trend50(c))},
    "A01-S1": lambda c: {"A01-S1_mag_ratio": clip(np.abs(safe_div(
        S(c["C"], 1) - S(c["C"], 11), S(c["C"], 11))) / c["med10"])},
    "A03-S1": lambda c: {"A03-S1_mag_ratio": clip(np.abs(safe_div(
        S(c["C"], 1) - S(c["C"], 11), S(c["C"], 11))) / c["med10"])},
    "A06-S1": lambda c: {"A06-S1_contain": clip(_contain(c)),
                         "A06-S1_close_vs_close4": clip(safe_div(c["C"] - S(c["C"], 4), S(c["R"], 4)))},
    "A07-S2": lambda c: {"A07-S2_close_vs_mid": clip(safe_div(
        c["C"] - v2lib._mid(c["O"], c["C"], 2), S(c["R"], 2)))},
    "A08-S2": lambda c: {"A08-S2_close_vs_mid": clip(safe_div(
        c["C"] - v2lib._mid(c["O"], c["C"], 2), S(c["R"], 2)))},
    "A09-S2": lambda c: {"A09-S2_close_pos": clip(safe_div(
        c["C"] - S(c["O"], 2), S(c["C"], 1) - S(c["O"], 2)))},
    "A10-S2": lambda c: {"A10-S2_close_pos": clip(safe_div(
        c["C"] - S(c["C"], 1), S(c["O"], 2) - S(c["C"], 1)))},
    "A11-S1": lambda c: {"A11-S1_body_rel": clip(safe_log_ratio(S(c["B"], 1), c["med20"])),
                         "A11-S1_body_ratio": clip(safe_log_ratio(c["B"], S(c["B"], 1)))},
    "A12-S2": lambda c: {"A12-S2_close_vs_close1": clip(safe_div(c["C"] - S(c["C"], 1), S(c["R"], 1))),
                         "A12-S2_close_vs_open2": clip(safe_div(c["C"] - S(c["O"], 2), S(c["R"], 2)))},
    "A13-S1": lambda c: {"A13-S1_close_spread": clip(safe_div(
        np.nanmax(np.column_stack([S(c["C"], 3), S(c["C"], 2), S(c["C"], 1)]), axis=1) -
        np.nanmin(np.column_stack([S(c["C"], 3), S(c["C"], 2), S(c["C"], 1)]), axis=1),
        0.3 * S(c["R"], 4)))},
    "A14-S1": lambda c: {"A14-S1_close_spread": clip(safe_div(
        np.nanmax(np.column_stack([S(c["C"], 3), S(c["C"], 2), S(c["C"], 1)]), axis=1) -
        np.nanmin(np.column_stack([S(c["C"], 3), S(c["C"], 2), S(c["C"], 1)]), axis=1),
        0.3 * S(c["R"], 4)))},
    "A15-S2": lambda c: {"A15-S2_body_ratio": clip(safe_log_ratio(c["B"], S(c["B"], 1))),
                         "A15-S2_shadow_ratio": clip(safe_log_ratio(c["U"], S(c["U"], 1)))},
    "A17-S2": lambda c: {"A17-S2_body_rel_min": clip(safe_log_ratio(
        np.minimum(c["B"], S(c["B"], 1)), c["med20"]))},
    "A18-S1": lambda c: {"A18-S1_close_gap": clip(safe_div(
        np.abs(c["C"] - S(c["C"], 2)), 0.1 * S(c["B"], 2)))},
    "A22-S2": lambda c: {"A22-S2_close_vs_mid1": clip(safe_div(
        c["C"] - v2lib._mid(c["O"], c["C"], 1), S(c["R"], 1)))},
    "C01-S3": lambda c: {"C01-S3_drop": clip(safe_div(S(c["C"], 3) - S(c["C"], 1), S(c["R"], 2)))},
    "C02-S2": lambda c: {"C02-S2_rise": clip(safe_div(S(c["C"], 1) - S(c["C"], 3), S(c["R"], 2)))},
    "C04-S1": lambda c: {"C04-S1_body_cov": clip(safe_log_ratio(S(c["B"], 1), S(c["B"], 2))),
                         "C04-S1_low_gap": clip(safe_div(S(c["L"], 2) - S(c["L"], 1), S(c["R"], 2)))},
    "C04-S3": lambda c: {"C04-S3_low_margin": clip(safe_div(c["L"] - S(c["L"], 1), S(c["R"], 1)))},
    "C05-S2": lambda c: {"C05-S2_marubozu_gap": clip(np.maximum(
        safe_div(np.abs(c["O"] - c["H"]), c["R"]), safe_div(np.abs(c["C"] - c["L"]), c["R"])))},
    "C09-S1": lambda c: {"C09-S1_range_ratio": clip(safe_log_ratio(c["R"], S(c["R"], 1)))},
    "C10-S1": lambda c: {"C10-S1_range_ratio": clip(safe_log_ratio(c["R"], S(c["R"], 1)))},
    "C15-S1": lambda c: {"C15-S1_body_rel": clip(safe_log_ratio(S(c["B"], 1), c["med20"]))},
    "C16-S1": lambda c: {"C16-S1_body_rel": clip(safe_log_ratio(S(c["B"], 1), c["med20"]))},
    "C21-S2": lambda c: {"C21-S2_open_vs_low1": clip(safe_div(c["O"] - S(c["L"], 1), S(c["R"], 1)))},
    "C23-S1": lambda c: {"C23-S1_body_gap": clip(safe_div(
        np.minimum(np.minimum(S(c["O"], 2), S(c["C"], 2)), np.minimum(c["O"], c["C"])) -
        np.maximum(S(c["O"], 1), S(c["C"], 1)), S(c["R"], 1)))},
    "C24-S1": lambda c: {"C24-S1_body_gap": clip(safe_div(
        np.minimum(S(c["O"], 1), S(c["C"], 1)) -
        np.maximum(np.maximum(S(c["O"], 2), S(c["C"], 2)), np.maximum(c["O"], c["C"])),
        S(c["R"], 1)))},
    "C26-S1": lambda c: {"C26-S1_close_vs_close2": clip(safe_div(c["C"] - S(c["C"], 2), S(c["R"], 2)))},
    "C27-S2": lambda c: {"C27-S2_high_drop": clip(safe_div(S(c["H"], 1) - c["H"], S(c["R"], 1)))},
    "C32-S1": lambda c: {"C32-S1_shadow_max": clip(np.nanmax(np.column_stack([
        safe_div(c["U"], c["R"]), safe_div(S(c["U"], 1), S(c["R"], 1)),
        safe_div(S(c["U"], 2), S(c["R"], 2))]), axis=1))},
    "C33-S1": lambda c: {"C33-S1_body_signed": clip(_body_signed(c))},
    "C34-S1": lambda c: {"C34-S1_body_signed": clip(_body_signed(c))},
    "C35-S2": lambda c: {"C35-S2_body_signed": clip(_body_signed(c))},
    "C36-S2": lambda c: {"C36-S2_body_signed": clip(_body_signed(c))},
    "C39-S1": lambda c: {"C39-S1_close_vs_close1": clip(safe_div(c["C"] - S(c["C"], 1), S(c["B"], 1)))},
    "C40-S1": lambda c: {"C40-S1_close_vs_close1": clip(safe_div(S(c["C"], 1) - c["C"], S(c["B"], 1)))},
}

# coverage check: every implementable specific must have a continuous def
_missing = []
for pid in DIR_PIDS:
    if not v2lib._CHECKLIST[pid]["has_textbook_checklist"]:
        continue
    for s in v2lib._CHECKLIST[pid]["with_specific"]:
        if s["implementable"] and s["code"] not in SPEC_CONT:
            _missing.append((pid, s["code"]))
assert not _missing, f"missing continuous defs: {_missing}"

def term_columns(pid):
    """Ordered (flag, continuous) term columns for one pattern."""
    cols = []
    if not v2lib._CHECKLIST[pid]["has_textbook_checklist"]:
        return cols
    layers = v2lib.LAYERS[pid]
    if "L1" in layers:
        cols += ["L1_flag", "L1_mag_ratio", "L1_move10_signed", "L1_move5_signed"]
    if "L2" in layers:
        cols += ["L2_flag", "L2_vol_ratio"]
    if "L3" in layers:
        cols += ["L3_flag", "L3_dist"]
    for s in v2lib._CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        cols.append(s["code"] + "_flag")
        cols += list(SPEC_CONT[s["code"]](_DUMMY_CTX).keys()) if _DUMMY_CTX is not None else []
    return cols

_DUMMY_CTX = None  # set per coin/TF is impossible; column names are static

def term_col_names(pid):
    """Static column names (no ctx needed): flag + continuous keys."""
    cols = []
    if not v2lib._CHECKLIST[pid]["has_textbook_checklist"]:
        return cols
    layers = v2lib.LAYERS[pid]
    if "L1" in layers:
        cols += ["L1_flag", "L1_mag_ratio", "L1_move10_signed", "L1_move5_signed"]
    if "L2" in layers:
        cols += ["L2_flag", "L2_vol_ratio"]
    if "L3" in layers:
        cols += ["L3_flag", "L3_dist"]
    # continuous keys are the dict keys of SPEC_CONT lambdas; recover by
    # calling with a tiny fake ctx is fragile, so names are derived from
    # the lambda source is not possible; instead we build them in
    # term_features() and cache the order on first use per pid.
    return cols

_TERM_COL_CACHE = {}

def term_features(ctx, pid):
    """(cols, full-length float32 array) of term features for one pattern."""
    if pid in _TERM_COL_CACHE:
        cols = _TERM_COL_CACHE[pid]
    else:
        cols = None
    if not v2lib._CHECKLIST[pid]["has_textbook_checklist"]:
        return [], np.zeros((len(ctx["C"]), 0), dtype=np.float32)
    lcols, larr = layer_features(ctx, pid)
    cols = list(lcols)
    arrs = [larr] if larr.shape[1] else []
    for s in v2lib._CHECKLIST[pid]["with_specific"]:
        if not s["implementable"]:
            continue
        code = s["code"]
        flag = v2lib.SPECIFIC_FN[code](ctx).astype(np.float32)
        cont = SPEC_CONT[code](ctx)
        cols.append(code + "_flag")
        arrs.append(flag.reshape(-1, 1))
        for k, v in cont.items():
            cols.append(k)
            arrs.append(np.asarray(v, dtype=np.float32).reshape(-1, 1))
    if pid not in _TERM_COL_CACHE:
        _TERM_COL_CACHE[pid] = cols
    return cols, np.column_stack(arrs).astype(np.float32) if arrs else np.zeros((len(ctx["C"]), 0), dtype=np.float32)

# ---------------------------------------------------------------- caps
def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    tfs = sys.argv[1].split(",") if len(sys.argv) > 1 else TFS
    contract_md5 = md5(os.path.join(HERE, "..", "v2-conditions.json"))
    checklist_md5 = md5(os.path.join(HERE, "..", "v2-conditions-checklist.json"))
    manifest_path = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {
        "contract_md5": contract_md5, "checklist_md5": checklist_md5,
        "window": "2024-03-01..2026-11-27", "outcome": "sign of close 4 bars after completion vs completion close, ties excluded",
        "files": {}}
    manifest["contract_md5"] = contract_md5
    manifest["checklist_md5"] = checklist_md5
    for tf in tfs:
        step = v2lib.TF_STEPS[tf]
        res = json.load(open(os.path.join(HERE, f"results_{tf}.json")))
        # memmaps per pattern
        mms, offs, tcols = {}, {}, {}
        for pid in DIR_PIDS:
            cap = int(res["patterns"][pid]["global"]["without"]["n_occ"] * 1.02) + 10
            tcols[pid] = term_col_names(pid)  # placeholder; real cols from first coin
            mms[pid] = {
                "t": np.lib.format.open_memmap(os.path.join(TMP, f"{pid}_{tf}_t.npy"),
                                               mode="w+", dtype=np.int64, shape=(cap,)),
                "y": np.lib.format.open_memmap(os.path.join(TMP, f"{pid}_{tf}_y.npy"),
                                               mode="w+", dtype=np.int8, shape=(cap,)),
                "coin": np.lib.format.open_memmap(os.path.join(TMP, f"{pid}_{tf}_coin.npy"),
                                                  mode="w+", dtype=np.int16, shape=(cap,)),
                "shape": np.lib.format.open_memmap(os.path.join(TMP, f"{pid}_{tf}_shape.npy"),
                                                   mode="w+", dtype=np.float32, shape=(cap, len(SHAPE_COLS))),
            }
            offs[pid] = 0
        term_mms = {}
        t0 = time.time()
        for ci, coin in enumerate(v2lib.COINS_200):
            try:
                t, O, H, L, C, V = v2lib.load_coin(coin, tf)
            except FileNotFoundError:
                print(f"  {tf} {coin}: NO DATA", flush=True)
                continue
            ctx = v2lib.prep(t, O, H, L, C, V, step)
            shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
            n = len(C)
            for pid in DIR_PIDS:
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
                diff = diff[keep]
                if len(oi) == 0:
                    continue
                y = (np.sign(diff) == (1 if DIRECTION[pid] == "up" else -1)).astype(np.int8)
                sf = shape_features(ctx, v2lib.SPAN[pid])[oi]
                tcols_pid, tf_arr = term_features(ctx, pid)
                if pid not in term_mms:
                    nterm = tf_arr.shape[1]
                    tcols[pid] = tcols_pid
                    term_mms[pid] = np.lib.format.open_memmap(
                        os.path.join(TMP, f"{pid}_{tf}_terms.npy"),
                        mode="w+", dtype=np.float32,
                        shape=(mms[pid]["shape"].shape[0], nterm))
                o = offs[pid]
                k = len(oi)
                if o + k > mms[pid]["shape"].shape[0]:
                    raise RuntimeError(f"cap exceeded {pid} {tf}: {o+k} > cap")
                mms[pid]["t"][o:o + k] = t[oi]
                mms[pid]["y"][o:o + k] = y
                mms[pid]["coin"][o:o + k] = ci
                mms[pid]["shape"][o:o + k] = sf
                if tf_arr.shape[1]:
                    term_mms[pid][o:o + k] = tf_arr[oi]
                offs[pid] += k
            if (ci + 1) % 50 == 0:
                print(f"  {tf}: {ci+1}/200 coins, {time.time()-t0:.0f}s", flush=True)
        # finalize per pattern
        for pid in DIR_PIDS:
            k = offs[pid]
            ref_n = int(res["patterns"][pid]["global"]["without"]["n"]) - int(res["patterns"][pid]["global"]["without"].get("ties", 0))
            fn = os.path.join(OUT, f"{pid}_{tf}.npz")
            if k == 0:
                manifest["files"][f"{pid}_{tf}"] = {"n": 0, "n_pos": 0, "base": None,
                                                    "shape_cols": SHAPE_COLS,
                                                    "term_cols": tcols[pid], "note": "no occurrences"}
                continue
            cols = tcols[pid]
            np.savez_compressed(fn,
                                t=np.asarray(mms[pid]["t"][:k]),
                                y=np.asarray(mms[pid]["y"][:k]),
                                coin=np.asarray(mms[pid]["coin"][:k]),
                                X_shape=np.asarray(mms[pid]["shape"][:k]),
                                X_terms=np.asarray(term_mms[pid][:k]) if pid in term_mms
                                        else np.zeros((k, 0), dtype=np.float32),
                                shape_cols=np.array(SHAPE_COLS),
                                term_cols=np.array(cols))
            yv = np.asarray(mms[pid]["y"][:k])
            manifest["files"][f"{pid}_{tf}"] = {
                "n": int(k), "n_pos": int(yv.sum()), "base": float(yv.mean()),
                "shape_cols": SHAPE_COLS, "term_cols": cols,
                "retest_without_n": ref_n, "retest_n_match": bool(k == ref_n)}
            for key in ("t", "y", "coin", "shape"):
                del mms[pid][key]
            if pid in term_mms:
                del term_mms[pid]
        # remove mmap files
        for f in os.listdir(TMP):
            if f.endswith(f"_{tf}_t.npy") or f"_{tf}_" in f:
                try:
                    os.remove(os.path.join(TMP, f))
                except OSError:
                    pass
        json.dump(manifest, open(manifest_path, "w"), indent=1)
        print(f"TF {tf} DONE in {time.time()-t0:.0f}s", flush=True)
    print("EXTRACTION COMPLETE", flush=True)

if __name__ == "__main__":
    main()
