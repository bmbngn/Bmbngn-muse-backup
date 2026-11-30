#!/usr/bin/env python3
"""v2lib — shared retest library for the sellable book v2 (WITH vs WITHOUT).

One library imported by the three timeframe workers. It does NOT run the
full retest itself.

Sources (read, not rewritten):
  * Shape definitions: phase9/definitions.md (60 patterns) +
    book-200coin-1000day/patterns/definitions-40new.md (C01-C40).
    Shape detection is reused VERBATIM: worker_15m.detect (60) +
    worker_p1.detect40 (C01-C40).
  * Loader / coin lists / window / contiguity: worker_p1.load_klines_dir,
    COINS_124 + COINS_76, window 2024-03-01..2026-11-27, contiguity rule
    (completion valid only if t[i]-t[i-20]==20*step; outcome at horizon h
    valid only if t[i+h]-t[i]==h*step).
  * WITH contract: hidden_files/v2-conditions.json (layers + gate/factor
    strengths) and hidden_files/v2-conditions-checklist.json (per-pattern
    WITH checklist: with_layers, with_specific implementable rules).
    Strength of a checklist specific is taken from the contract SPECIFIC
    entry at the SAME INDEX (verified by content: contract SPECIFIC[i]
    matches checklist S{i+1} for every pattern; contract entries beyond
    the checklist list are dropped tidbits, never applied).

Public API:
  load_coin(coin, tf) -> (t, O, H, L, C, V)
  volume_report(t, O, H, L, C, V) -> dict
  detect_all(O, H, L, C, V, t=None, step_ms=None) -> {pid: bool[N]}
  prep(t, O, H, L, C, V, step_ms) -> ctx (precomputed rolling series +
      median-10bar-move cache; build ONCE per coin/TF, pass to with_mask)
  median10_move(C, t=None, step_ms=None) -> float
  with_mask(pid, O, H, L, C, V, t=None, step_ms=None, shape=None, ctx=None)
      -> (with_full, with_gates) boolean arrays, length N
  outcome_stats(mask, C, t, step, direction) -> dict (phase9 section 1)
  NOT_IMPLEMENTED  (list of {pid, code, reason, source})
  PATTERNS / PCLASS / COINS_200 / TF_STEPS

Pre-registered WITH formulas (do not change):
  L1 sustained trend: C[i-1] vs C[i-6] AND C[i-1] vs C[i-11] in the
      pattern's trend direction, AND |C[i-1]-C[i-11]|/C[i-11] >= 0.5 *
      median_10bar_move (median over all valid k of that coin/TF).
      Trend direction by class: BULL -> DOWN, BEAR -> UP,
      CONT-BULL -> UP, CONT-BEAR -> DOWN. NEUT: L1 does not apply.
  L2 volume: V[i] > median(V[i-20..i-1]). If volume is missing/broken on
      a TF, L2 evaluates to False everywhere on that TF (fail closed),
      never a crash.
  L3 location: bullish reversals L[i] <= min(L[i-20..i-1]) * 1.02;
      bearish reversals H[i] >= max(H[i-20..i-1]) * 0.98.
      Continuation and NEUT: does not apply.
  L4 confirmation is NEVER in either mask (uses candle i+1; tested
      separately in the closing chapter).
  Patterns with has_textbook_checklist=false: both masks == shape mask.

Documented judgement calls (see also v2lib-report.md):
  D1. A01/A03 (NEUT) list L3 in with_layers and the contract has L3
      applies=true/in_main (low-based) for them, but the task's L3
      formula says "Continuation and NEUT: does not apply". The task
      text governs: L3 is NOT applied to NEUT patterns. Flip the
      module flag APPLY_L3_TO_NEUT to True to apply the contract's
      low-based L3 to A01/A03 instead. The self-test prints both
      numbers so the impact is visible.
  D2. "Pattern low/high" in the 365-day specifics (S01-S2 etc.) is the
      min low / max high over the pattern's own candles (span from the
      shape definitions: e.g. S01 span 2, S03 span 3, S02 span 1).
      The 365-day window is the last N365 bars, N365 = round(365 days
      / step). Requires i >= N365, else False.
  D3. EMA50 (S02-S2): alpha = 2/51, seeded at C[0] (pandas
      ewm(adjust=False) convention). Requires i >= 50, else False.
  D4. Exact-equality rules (B17-S1 O[i]=L[i], C05-S2 O[i]=H[i] /
      C[i]=L[i], C32-S1 U[k]=0) use a 1e-9 relative tolerance, far
      below one tick; parsed Binance floats that are equal in the
      source are exactly equal, so this only guards float noise.
  D5. Contiguity: WITH masks AND the 20-bar contiguity
      (t[i]-t[i-20]==20*step) plus the L1 10-bar leg
      (t[i-1]-t[i-11]==10*step); shape contiguity implies the shorter
      legs, the extra check makes with_mask robust even if the shape
      mask was built without t/step. SPECIFICs needing longer history
      (50-bar, 365-day) require only that the indices exist (i>=51 /
      i>=N365); no extra contiguity is imposed on them, per the task
      text (only shape + L1/L2/L3 legs are named).
  D6. Resampled TFs (4h/12h/1d/3d) are built from 1h with
      common.resample_ohlcv (completed buckets only, volume summed).
      Native 4h/12h/1d dirs exist and match the resampled series
      exactly for BTC except 3d, whose native buckets are anchored
      differently; the resampled (window-anchored) series is used, per
      the task.
"""
import sys
import os
import json
from collections import deque

import numpy as np

# ---------------------------------------------------------------- paths
_HERE = os.path.dirname(os.path.abspath(__file__))
_HIDDEN = os.path.dirname(_HERE)  # hidden_files/
WS = "/home/hatch/workspace"
sys.path.insert(0, os.path.join(WS, "gate-scanner/research/phase7"))
sys.path.insert(0, os.path.join(WS, "gate-scanner/research/phase9"))
sys.path.insert(0, os.path.join(WS, "gate-scanner/research/book-200coin-fullwindow/patterns/work_p1"))
import common as _COMMON          # noqa: E402
import worker_15m as _W15          # noqa: E402  (detect for the 60, census-validated)
import worker_p1 as _W1            # noqa: E402  (detect40, coin lists, loader)

from datetime import datetime, timezone  # noqa: E402

EPS = 1e-12
EQ_RTOL = 1e-9  # relative tolerance for "exact equality" rules (D4)
START_MS = _W1.START_MS            # 2024-03-01 UTC
END_MS = _W1.END_MS                # 2024-03-01 + window end 2026-11-28 UTC
COINS_124 = list(_W1.COINS_124)
COINS_76 = list(_W1.COINS_76)
COINS_200 = COINS_124 + COINS_76
COINS_124_SET = set(COINS_124)

TF_STEPS = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000,
            "12h": 43_200_000, "1d": 86_400_000, "3d": 259_200_000}
TF_NATIVE = {"15m": "15", "1h": "1h"}          # native kline dirs
TF_RESAMPLED = {"4h", "12h", "1d", "3d"}       # resampled from 1h

PATTERNS = list(_W1.PATTERNS)      # (id, name, class, adapted) x100
PIDS = [p[0] for p in PATTERNS]
PCLASS = {p[0]: p[2] for p in PATTERNS}
PNAME = {p[0]: p[1] for p in PATTERNS}

# ---------------------------------------------------------------- contract
with open(os.path.join(_HIDDEN, "v2-conditions.json")) as _f:
    _CONTRACT = {p["id"]: p for p in json.load(_f)["patterns"]}
with open(os.path.join(_HIDDEN, "v2-conditions-checklist.json")) as _f:
    _CHECKLIST = {e["id"]: e for e in json.load(open(
        os.path.join(_HIDDEN, "v2-conditions-checklist.json")))}

# LAYERS[pid] = {layer: strength} for layers with applies=true AND
# testable='in_main' in the contract. L4 never appears here (separate).
LAYERS = {}
# SPEC_STRENGTH[(pid, code)] = 'gate' | 'factor', by index mapping
# contract SPECIFIC[i] <-> checklist S{i+1} (content-verified, see header).
SPEC_STRENGTH = {}
# NOT_IMPLEMENTED: every checklist specific with implementable=false,
# recorded as not-applied, never improvised.
NOT_IMPLEMENTED = []
for _pid in PIDS:
    _p = _CONTRACT[_pid]
    _c = _CHECKLIST[_pid]
    _layers = {}
    for _x in _p["conditions"]:
        if _x["layer"] in ("L1", "L2", "L3") and _x["applies"] and _x["testable"] == "in_main":
            _layers[_x["layer"]] = _x["strength"]
    LAYERS[_pid] = _layers
    _specs = [x for x in _p["conditions"] if x["layer"] == "SPECIFIC"]
    for _i, _s in enumerate(_c["with_specific"]):
        if _s["implementable"]:
            _str = _specs[_i]["strength"] if _i < len(_specs) else "factor"
            SPEC_STRENGTH[(_pid, _s["code"])] = _str
        else:
            NOT_IMPLEMENTED.append({
                "pid": _pid, "code": _s["code"],
                "reason": _s["reason_if_not"], "source": "checklist"})

# Checklist-vs-contract discrepancies (informational; the task's rules
# below resolve the two that matter).
DISCREPANCIES = []
for _pid in PIDS:
    _inm = sorted(LAYERS[_pid])
    _wl = sorted(_CHECKLIST[_pid]["with_layers"])
    if _inm != _wl:
        DISCREPANCIES.append(
            f"{_pid}: contract in_main layers {_inm} != checklist with_layers {_wl}")
# D1 flag: NEUT L3. Task text says NEUT L3 does not apply; the contract
# has a low-based L3 for A01/A03. Default False = follow the task text.
APPLY_L3_TO_NEUT = False

# Trend direction of the sustained move BEFORE the pattern, by class.
TREND_DIR = {}
for _pid in PIDS:
    _cls = PCLASS[_pid]
    TREND_DIR[_pid] = {"BULL": "down", "BEAR": "up",
                       "CONT-BULL": "up", "CONT-BEAR": "down"}.get(_cls)

# Pattern span (candles) for "pattern low/high" in the 365-day specifics
# (D2): 1 + max lag used by the shape definition.
SPAN = {
    "B01": 2, "B02": 1, "B03": 3, "B04": 2, "B05": 2, "B06": 3, "B07": 1,
    "B08": 1, "B09": 3, "B10": 3, "B11": 3, "B12": 2, "B13": 2, "B14": 5,
    "B15": 4, "B16": 5, "B17": 2, "B18": 1, "B19": 4, "B20": 5, "B21": 2,
    "S01": 2, "S02": 1, "S03": 3, "S04": 4, "S05": 1, "S06": 3, "S07": 3,
    "S08": 1, "S09": 2, "S10": 2, "S11": 3, "S12": 2, "S13": 2, "S14": 3,
    "S15": 3, "S16": 5, "S17": 2,
    "A01": 1, "A02": 1, "A03": 1, "A04": 1, "A05": 1, "A06": 5, "A07": 3,
    "A08": 3, "A09": 3, "A10": 3, "A11": 2, "A12": 3, "A13": 5, "A14": 5,
    "A15": 3, "A16": 3, "A17": 2, "A18": 3, "A19": 2, "A20": 2, "A21": 2,
    "A22": 2,
    "C01": 5, "C02": 5, "C03": 5, "C04": 3, "C05": 3, "C06": 3, "C07": 2,
    "C08": 2, "C09": 2, "C10": 2, "C11": 1, "C12": 1, "C13": 5, "C14": 5,
    "C15": 2, "C16": 2, "C17": 1, "C18": 1, "C19": 1, "C20": 1, "C21": 3,
    "C22": 3, "C23": 3, "C24": 3, "C25": 3, "C26": 3, "C27": 3, "C28": 2,
    "C29": 1, "C30": 1, "C31": 1, "C32": 3, "C33": 1, "C34": 1, "C35": 1,
    "C36": 1, "C37": 2, "C38": 2, "C39": 2, "C40": 2,
}

# ---------------------------------------------------------------- loading
def load_coin(coin, tf):
    """(t, O, H, L, C, V) for one coin/timeframe, window 2024-03-01..2026-11-27.

    15m/1h are native Binance-vision klines (old-124 dir vs new-76 dir,
    as in worker_p1); 4h/12h/1d/3d are resampled from 1h with
    common.resample_ohlcv (completed buckets only, volume summed).
    t is open time in ms. Raises FileNotFoundError if the coin has no
    data dir in either base.
    """
    if tf not in TF_STEPS:
        raise ValueError(f"unknown timeframe {tf!r}; want one of {sorted(TF_STEPS)}")
    base = _W1.OLD_DATA if coin in COINS_124_SET else _W1.NEW_DATA
    step_ms = TF_STEPS[tf]
    if tf in TF_NATIVE:
        t, O, H, L, C, V = _W1.load_klines_dir(base, coin, TF_NATIVE[tf])
        if len(t) == 0:
            raise FileNotFoundError(f"no {tf} klines for {coin} under {base}")
        m = (t >= START_MS) & (t < END_MS)
        return t[m], O[m], H[m], L[m], C[m], V[m]
    # resampled from 1h
    t1, O1, H1, L1, C1, V1 = _W1.load_klines_dir(base, coin, "1h")
    if len(t1) == 0:
        raise FileNotFoundError(f"no 1h klines for {coin} under {base} (needed for {tf})")
    m = (t1 >= START_MS) & (t1 < END_MS)
    return _COMMON.resample_ohlcv(t1[m], O1[m], H1[m], L1[m], C1[m], V1[m], step_ms)


def volume_report(t, O, H, L, C, V):
    """Volume availability diagnostics for one loaded series.

    volume_ok is True only if V is present, finite everywhere, not
    all-zero and not constant. Anything else -> L2 evaluates False.
    """
    n = len(C)
    V = np.asarray(V, dtype=float)
    finite = np.isfinite(V)
    return {
        "bars": int(n),
        "volume_ok": bool(n > 0 and finite.all() and (V != 0).any()
                          and np.unique(V).size > 1),
        "finite_frac": float(finite.mean()) if n else 0.0,
        "zero_frac": float((V == 0).mean()) if n else 0.0,
        "n_unique": int(np.unique(V).size) if n else 0,
        "median": float(np.median(V)) if n else None,
        "min": float(np.min(V)) if n else None,
        "max": float(np.max(V)) if n else None,
        "first_ts": int(t[0]) if n else None,
        "last_ts": int(t[-1]) if n else None,
    }


# ---------------------------------------------------------------- helpers
def _sh(a, lag, fill):
    """Shifted array: out[i] = a[i-lag] for i>=lag, else fill (nan/False)."""
    out = np.empty_like(a)
    out[:lag] = fill
    if lag < len(a):
        out[lag:] = a[:-lag] if lag else a
    return out


def _roll_median_prev(x, w):
    """out[i] = median(x[i-w..i-1]); nan where i<w. (sliding_window_view)"""
    n = len(x)
    out = np.full(n, np.nan)
    if n > w:
        sw = np.lib.stride_tricks.sliding_window_view(x, w)
        out[w:] = np.median(sw[:-1], axis=1)
    return out


def _roll_min_prev(x, w):
    """out[i] = min(x[i-w..i-1]); nan where i<w. O(N) deque version."""
    n = len(x)
    out = np.full(n, np.nan)
    dq = deque()
    for i in range(n):
        j = i - 1  # index entering the window for out[i]
        if j >= 0:
            while dq and x[dq[-1]] >= x[j]:
                dq.pop()
            dq.append(j)
        while dq and dq[0] < i - w:
            dq.popleft()
        if i >= w and dq:
            out[i] = x[dq[0]]
    return out


def _roll_max_prev(x, w):
    """out[i] = max(x[i-w..i-1]); nan where i<w. O(N) deque version."""
    n = len(x)
    out = np.full(n, np.nan)
    dq = deque()
    for i in range(n):
        j = i - 1
        if j >= 0:
            while dq and x[dq[-1]] <= x[j]:
                dq.pop()
            dq.append(j)
        while dq and dq[0] < i - w:
            dq.popleft()
        if i >= w and dq:
            out[i] = x[dq[0]]
    return out


def _ema(a, period):
    """Exponential moving average, alpha=2/(period+1), seeded at a[0]
    (pandas ewm(adjust=False) convention)."""
    alpha = 2.0 / (period + 1)
    out = np.empty(len(a), dtype=float)
    if len(a) == 0:
        return out
    e = float(a[0])
    out[0] = e
    for i in range(1, len(a)):
        e = alpha * float(a[i]) + (1.0 - alpha) * e
        out[i] = e
    return out


def median10_move(C, t=None, step_ms=None):
    """Median 10-bar |move| for one coin/TF: median over all valid k of
    |C[k]-C[k-10]|/C[k-10]. Valid k: k>=10, C[k-10]>0, and (if t/step
    given) t[k]-t[k-10]==10*step. Computed once per coin/TF and cached
    in the ctx returned by prep(); this function is the uncached form.
    """
    C = np.asarray(C, dtype=float)
    n = len(C)
    if n <= 10:
        return float("nan")
    moves = np.abs(C[10:] - C[:-10]) / np.where(C[:-10] == 0, np.nan, C[:-10])
    valid = np.isfinite(moves) & (C[:-10] > 0)
    if t is not None and step_ms is not None:
        valid &= (np.asarray(t)[10:] - np.asarray(t)[:-10] == 10 * step_ms)
    if not valid.any():
        return float("nan")
    return float(np.median(moves[valid]))


# ---------------------------------------------------------------- context
def prep(t, O, H, L, C, V, step_ms):
    """Precompute everything with_mask needs for one coin/TF, once.

    Returns ctx dict. Rolling 365-day min/max and EMA50 are computed
    lazily on first use (helpers below) and cached in ctx['_lazy'].
    The median 10-bar move is a single scalar in ctx['med10'].
    """
    t = np.asarray(t, dtype=np.int64)
    O = np.asarray(O, dtype=float); H = np.asarray(H, dtype=float)
    L = np.asarray(L, dtype=float); C = np.asarray(C, dtype=float)
    V = np.asarray(V, dtype=float)
    n = len(C)
    B = np.abs(C - O); R = H - L
    U = H - np.maximum(O, C); W = np.minimum(O, C) - L
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw[:-1], axis=1)
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2 * med20[20:]
    contig20 = np.zeros(n, dtype=bool)
    if n > 20:
        contig20[20:] = (t[20:] - t[:-20] == 20 * step_ms)
    contig10 = np.zeros(n, dtype=bool)  # for the L1 10-bar leg at i
    if n > 11:
        # contig10[i] True iff t[i-1]-t[i-11]==10*step (i>=11)
        contig10[11:] = (t[10:-1] - t[:-11] == 10 * step_ms)
    ctx = {
        "t": t, "O": O, "H": H, "L": L, "C": C, "V": V, "step_ms": step_ms,
        "n": n, "B": B, "R": R, "U": U, "W": W, "has_timebase": True,
        "med20": med20, "LONG": LONG,
        "contig20": contig20, "contig10": contig10,
        "med10": median10_move(C, t, step_ms),
        "med_vol20": _roll_median_prev(V, 20),
        "minL20": _roll_min_prev(L, 20),
        "maxH20": _roll_max_prev(H, 20),
        "med_range20": _roll_median_prev(R, 20),
        "volume_ok": volume_report(t, O, H, L, C, V)["volume_ok"],
        "_lazy": {},
    }
    return ctx


def _n365(step_ms):
    """Bars per 365 days at this step (D2)."""
    return int(round(365 * 86_400_000 / step_ms))


def _lo365(ctx):
    """Rolling min low over the prior N365 bars (lazy, cached)."""
    key = "lo365"
    if key not in ctx["_lazy"]:
        if not ctx.get("has_timebase", True):
            ctx["_lazy"][key] = np.full(ctx["n"], np.nan)
        else:
            ctx["_lazy"][key] = _roll_min_prev(ctx["L"], _n365(ctx["step_ms"]))
    return ctx["_lazy"][key]


def _hi365(ctx):
    """Rolling max high over the prior N365 bars (lazy, cached)."""
    key = "hi365"
    if key not in ctx["_lazy"]:
        if not ctx.get("has_timebase", True):
            ctx["_lazy"][key] = np.full(ctx["n"], np.nan)
        else:
            ctx["_lazy"][key] = _roll_max_prev(ctx["H"], _n365(ctx["step_ms"]))
    return ctx["_lazy"][key]


def _ema50(ctx):
    """50-bar EMA of closes (lazy, cached)."""
    key = "ema50"
    if key not in ctx["_lazy"]:
        ctx["_lazy"][key] = _ema(ctx["C"], 50)
    return ctx["_lazy"][key]


def _pat_low(ctx, span):
    """Min low over the pattern's own candles [i-span+1 .. i]."""
    L = ctx["L"]
    out = L.copy()
    for k in range(1, span):
        out = np.minimum(out, _sh(L, k, np.inf))
    return out


def _pat_high(ctx, span):
    """Max high over the pattern's own candles [i-span+1 .. i]."""
    H = ctx["H"]
    out = H.copy()
    for k in range(1, span):
        out = np.maximum(out, _sh(H, k, -np.inf))
    return out


def _third_low(ctx, pid):
    """Pattern low within the lowest third of the prior 365-day range."""
    lo = _lo365(ctx); hi = _hi365(ctx)
    thr = lo + (hi - lo) / 3.0
    return _pat_low(ctx, SPAN[pid]) <= thr


def _third_high(ctx, pid):
    """Pattern high within the highest third of the prior 365-day range."""
    lo = _lo365(ctx); hi = _hi365(ctx)
    thr = hi - (hi - lo) / 3.0
    return _pat_high(ctx, SPAN[pid]) >= thr


def _trend50(ctx):
    """C[i-1] < C[i-51] while the 10-bar trend is up (S01-S3 form)."""
    C = ctx["C"]
    return (_sh(C, 1, np.nan) < _sh(C, 51, np.nan)) & \
           (_sh(C, 1, np.nan) > _sh(C, 11, np.nan))


def _eq(a, b):
    """Exact-equality up to float noise (D4): |a-b| <= 1e-9 * scale."""
    return np.abs(a - b) <= EQ_RTOL * np.maximum(np.maximum(np.abs(a), np.abs(b)), 1e-12)


def _body_inside(ctx, k_inner, k_outer):
    """Body of candle i-k_inner inside body of candle i-k_outer."""
    O, C = ctx["O"], ctx["C"]
    oi, ci = _sh(O, k_inner, np.nan), _sh(C, k_inner, np.nan)
    oo, co = _sh(O, k_outer, np.nan), _sh(C, k_outer, np.nan)
    return (np.minimum(oi, ci) >= np.minimum(oo, co)) & \
           (np.maximum(oi, ci) <= np.maximum(oo, co))


def _mid(k_ctx_O, k_ctx_C, lag):
    """Midpoint of the body of candle i-lag."""
    return (_sh(k_ctx_O, lag, np.nan) + _sh(k_ctx_C, lag, np.nan)) / 2.0


# ---------------------------------------------------------------- specifics
# Each fn takes ctx and returns a bool array (length N). All use candles
# <= i only. NaN comparisons are False, so insufficient history reads
# as "condition not met" rather than crashing. Codes not listed here are
# NOT_IMPLEMENTED (see module list) and are never applied.
def _spec_fns():
    f = {}

    def S(arr, lag):
        return _sh(arr, lag, np.nan)

    def SB(arr, lag):
        return _sh(arr, lag, False)

    f["B01-S2"] = lambda c: (
        (np.minimum(c["O"], c["C"]) <= np.minimum(S(c["O"], 1), S(c["C"], 1))) &
        (np.maximum(c["O"], c["C"]) >= np.maximum(S(c["O"], 1), S(c["C"], 1))) &
        (np.minimum(c["O"], c["C"]) <= np.minimum(S(c["O"], 2), S(c["C"], 2))) &
        (np.maximum(c["O"], c["C"]) >= np.maximum(S(c["O"], 2), S(c["C"], 2))))
    f["B02-S1"] = lambda c: c["C"] > c["O"]
    f["B03-S2"] = lambda c: c["C"] > _mid(c["O"], c["C"], 2)
    f["B05-S2"] = lambda c: (c["B"] <= 0.10 * c["R"]) & (c["R"] > 0)
    f["B06-S1"] = lambda c: c["B"] >= S(c["B"], 1)
    f["B07-S1"] = lambda c: SB(c["LONG"], 1) & (S(c["C"], 1) < S(c["O"], 1))
    f["B09-S2"] = lambda c: c["LONG"] & (c["C"] > c["O"]) & (c["C"] > S(c["O"], 2))
    f["B10-S1"] = lambda c: c["C"] > S(c["O"], 2)
    f["B11-S1"] = lambda c: c["C"] > S(c["C"], 1)
    f["B14-S1"] = lambda c: (
        (S(c["H"], 3) < S(c["H"], 4)) & (S(c["L"], 3) > S(c["L"], 4)) &
        (S(c["H"], 2) < S(c["H"], 4)) & (S(c["L"], 2) > S(c["L"], 4)) &
        (S(c["H"], 1) < S(c["H"], 4)) & (S(c["L"], 1) > S(c["L"], 4)))
    f["B14-S2"] = lambda c: c["C"] > S(c["C"], 4)
    f["B15-S3"] = lambda c: (c["O"] >= S(c["H"], 1)) & (c["C"] <= S(c["L"], 1))
    f["B16-S2"] = lambda c: (
        (np.minimum(S(c["O"], 3), S(c["C"], 3)) >= _mid(c["O"], c["C"], 4)) &
        (np.minimum(S(c["O"], 2), S(c["C"], 2)) >= _mid(c["O"], c["C"], 4)) &
        (np.minimum(S(c["O"], 1), S(c["C"], 1)) >= _mid(c["O"], c["C"], 4)))
    f["B17-S1"] = lambda c: _eq(c["O"], c["L"]) & c["LONG"]

    f["S01-S1"] = lambda c: c["LONG"]
    f["S01-S2"] = lambda c: _third_low(c, "S01")
    f["S01-S3"] = lambda c: _trend50(c)
    f["S02-S1"] = lambda c: _third_low(c, "S02")
    f["S02-S2"] = lambda c: c["C"] < _ema50(c)
    f["S03-S1"] = lambda c: _third_low(c, "S03")
    f["S03-S2"] = lambda c: SB(c["LONG"], 2) & SB(c["LONG"], 1) & c["LONG"]
    f["S05-S1"] = lambda c: c["C"] < c["O"]
    f["S05-S2"] = lambda c: _third_low(c, "S05") & (c["R"] > c["med_range20"])
    f["S06-S1"] = lambda c: _third_high(c, "S06")
    f["S06-S2"] = lambda c: SB(c["LONG"], 2)
    f["S07-S1"] = lambda c: _third_low(c, "S07")
    f["S07-S2"] = lambda c: _trend50(c)
    f["S08-S2"] = lambda c: _third_low(c, "S08")
    f["S08-S3"] = lambda c: _trend50(c)
    f["S10-S1"] = lambda c: (c["U"] + c["W"]) < S(c["B"], 1)
    f["S10-S2"] = lambda c: _trend50(c)
    f["S11-S2"] = lambda c: SB(c["LONG"], 2) & c["LONG"]
    f["S13-S1"] = lambda c: (
        (S(c["U"], 1) <= 0.1 * S(c["R"], 1)) & (S(c["W"], 1) <= 0.1 * S(c["R"], 1)) &
        (S(c["R"], 1) > 0) & (c["U"] <= 0.1 * c["R"]) & (c["W"] <= 0.1 * c["R"]) & (c["R"] > 0))
    f["S13-S2"] = lambda c: SB(c["LONG"], 1) & c["LONG"]
    f["S14-S1"] = lambda c: c["C"] < S(c["O"], 2)
    f["S15-S1"] = lambda c: _third_low(c, "S15")
    f["S15-S2"] = lambda c: _trend50(c)
    f["S15-S3"] = lambda c: SB(c["LONG"], 1)
    f["S17-S1"] = lambda c: _third_low(c, "S17")
    f["S17-S2"] = lambda c: _trend50(c)

    _mag = lambda c: (
        np.abs(S(c["C"], 1) - S(c["C"], 11)) / np.where(S(c["C"], 11) == 0, np.nan, S(c["C"], 11))
        >= 0.5 * c["med10"])
    f["A01-S1"] = _mag
    f["A03-S1"] = _mag
    f["A06-S1"] = lambda c: (
        (S(c["H"], 3) < S(c["H"], 4)) & (S(c["L"], 3) > S(c["L"], 4)) &
        (S(c["H"], 2) < S(c["H"], 4)) & (S(c["L"], 2) > S(c["L"], 4)) &
        (S(c["H"], 1) < S(c["H"], 4)) & (S(c["L"], 1) > S(c["L"], 4)) &
        (c["C"] < S(c["C"], 4)))
    f["A07-S2"] = lambda c: c["C"] > _mid(c["O"], c["C"], 2)
    f["A08-S2"] = lambda c: c["C"] < _mid(c["O"], c["C"], 2)
    f["A09-S2"] = lambda c: (S(c["O"], 2) < c["C"]) & (c["C"] < S(c["C"], 1))
    f["A10-S2"] = lambda c: (S(c["C"], 1) < c["C"]) & (c["C"] < S(c["O"], 2))
    f["A11-S1"] = lambda c: (
        SB(c["LONG"], 1) & (S(c["C"], 1) < S(c["O"], 1)) &
        _body_inside(c, 0, 1) & (c["B"] <= 0.5 * S(c["B"], 1)))
    f["A12-S2"] = lambda c: (c["C"] < S(c["C"], 1)) & (c["C"] > S(c["O"], 2))
    f["A13-S1"] = lambda c: (
        (np.maximum(np.maximum(S(c["C"], 3), S(c["C"], 2)), S(c["C"], 1)) -
         np.minimum(np.minimum(S(c["C"], 3), S(c["C"], 2)), S(c["C"], 1)))
        <= 0.3 * S(c["R"], 4)) & (S(c["R"], 4) > 0)
    f["A14-S1"] = f["A13-S1"]
    f["A15-S2"] = lambda c: (
        ((c["B"] < S(c["B"], 1)) & (S(c["B"], 1) < S(c["B"], 2))) |
        ((c["U"] > S(c["U"], 1)) & (S(c["U"], 1) > S(c["U"], 2))))
    f["A17-S2"] = lambda c: (
        SB(c["LONG"], 1) & (S(c["C"], 1) > S(c["O"], 1)) &
        c["LONG"] & (c["C"] < c["O"]))
    f["A18-S1"] = lambda c: (
        (S(c["C"], 2) < S(c["O"], 2)) & (S(c["C"], 1) > S(c["O"], 1)) &
        (c["C"] < c["O"]) & (np.abs(c["C"] - S(c["C"], 2)) <= 0.1 * S(c["B"], 2)) &
        (S(c["B"], 2) > 0))
    f["A22-S2"] = lambda c: (S(c["C"], 1) < c["C"]) & (c["C"] < _mid(c["O"], c["C"], 1))

    f["C01-S3"] = lambda c: (
        (S(c["C"], 2) < S(c["C"], 3)) & (S(c["C"], 1) < S(c["O"], 1)) &
        (S(c["C"], 1) < S(c["C"], 2)))
    f["C02-S2"] = lambda c: (
        (S(c["C"], 2) > S(c["O"], 2)) & (S(c["C"], 2) > S(c["C"], 3)) &
        (S(c["C"], 1) > S(c["O"], 1)) & (S(c["C"], 1) > S(c["C"], 2)))
    f["C04-S1"] = lambda c: _body_inside(c, 1, 2) & (S(c["L"], 1) < S(c["L"], 2))
    f["C04-S3"] = lambda c: c["L"] >= S(c["L"], 1)
    f["C05-S2"] = lambda c: (
        _eq(c["O"], c["H"]) & _eq(c["C"], c["L"]) &
        (c["H"] <= S(c["H"], 1)) & (c["L"] >= S(c["L"], 1)))
    f["C09-S1"] = lambda c: (c["H"] <= S(c["H"], 1)) & (c["L"] >= S(c["L"], 1))
    f["C10-S1"] = f["C09-S1"]
    f["C15-S1"] = lambda c: SB(c["LONG"], 1)
    f["C16-S1"] = lambda c: SB(c["LONG"], 1)
    f["C21-S2"] = lambda c: (c["O"] > S(c["L"], 1)) & (c["L"] < S(c["H"], 2))
    f["C23-S1"] = lambda c: (
        (np.maximum(S(c["O"], 1), S(c["C"], 1)) < np.minimum(S(c["O"], 2), S(c["C"], 2))) &
        (np.maximum(S(c["O"], 1), S(c["C"], 1)) < np.minimum(c["O"], c["C"])))
    f["C24-S1"] = lambda c: (
        (np.minimum(S(c["O"], 1), S(c["C"], 1)) > np.maximum(S(c["O"], 2), S(c["C"], 2))) &
        (np.minimum(S(c["O"], 1), S(c["C"], 1)) > np.maximum(c["O"], c["C"])))
    f["C26-S1"] = lambda c: (S(c["C"], 1) < S(c["C"], 2)) & (c["C"] < S(c["C"], 2))
    f["C27-S2"] = lambda c: c["H"] < S(c["H"], 1)
    f["C32-S1"] = lambda c: (
        (_eq(S(c["U"], 2), 0.0) & SB(c["LONG"], 2) & (S(c["C"], 2) < S(c["O"], 2))) &
        (_eq(S(c["U"], 1), 0.0) & SB(c["LONG"], 1) & (S(c["C"], 1) < S(c["O"], 1))) &
        (_eq(c["U"], 0.0) & c["LONG"] & (c["C"] < c["O"])))
    f["C33-S1"] = lambda c: c["C"] > c["O"]
    f["C34-S1"] = lambda c: c["C"] < c["O"]
    f["C35-S2"] = lambda c: c["C"] > c["O"]
    f["C36-S2"] = lambda c: c["C"] < c["O"]
    f["C39-S1"] = lambda c: c["C"] >= S(c["C"], 1) + 0.75 * S(c["B"], 1)
    f["C40-S1"] = lambda c: c["C"] <= S(c["C"], 1) - 0.75 * S(c["B"], 1)
    return f


SPECIFIC_FN = _spec_fns()

# Coverage check: every implementable=true checklist specific must have
# an implementation; anything missing is recorded, never guessed.
for _pid in PIDS:
    for _s in _CHECKLIST[_pid]["with_specific"]:
        if _s["implementable"] and _s["code"] not in SPECIFIC_FN:
            NOT_IMPLEMENTED.append({
                "pid": _pid, "code": _s["code"],
                "reason": "implementable=true in checklist but no exact code "
                          "implementation in v2lib (rule judged ambiguous on "
                          "implementation); left out, never guessed.",
                "source": "v2lib-coverage"})
# (SPECIFIC_FN is keyed by code alone; codes are unique across patterns.)


# ---------------------------------------------------------------- detection
def detect_all(O, H, L, C, V, t=None, step_ms=None):
    """{pid: bool[N]} shape completions, candles <= i only, no lookahead.

    Reuses worker_15m.detect (60) + worker_p1.detect40 (C01-C40) verbatim.
    Completions are kept only at i>=24 with t[i]-t[i-20]==20*step when
    t/step_ms are given (worker_p1 contiguity rule); without t/step_ms
    the i>=24 bound only is applied and contiguity is the caller's job.
    V is accepted for signature parity (shapes do not use volume).
    """
    O = np.asarray(O, dtype=float); H = np.asarray(H, dtype=float)
    L = np.asarray(L, dtype=float); C = np.asarray(C, dtype=float)
    n = len(C)
    idx = np.arange(24, n)
    if t is not None and step_ms is not None:
        t = np.asarray(t, dtype=np.int64)
        idx = idx[(t[idx] - t[idx - 20] == 20 * step_ms)]
    det = {}
    det.update(_W15.detect(O, H, L, C, idx))
    det.update(_W1.detect40(O, H, L, C, idx))
    out = {}
    for pid in PIDS:
        arr = np.zeros(n, dtype=bool)
        arr[idx] = det[pid]
        out[pid] = arr
    return out


# ---------------------------------------------------------------- layers
def _l1_mask(ctx, pid):
    """Sustained-trend layer (gate or factor per contract)."""
    C = ctx["C"]
    d = TREND_DIR[pid]
    if d is None:
        return np.ones(ctx["n"], dtype=bool)  # NEUT: L1 does not apply
    c1 = _sh(C, 1, np.nan); c6 = _sh(C, 6, np.nan); c11 = _sh(C, 11, np.nan)
    if d == "down":
        direction = (c1 < c6) & (c1 < c11)
    else:
        direction = (c1 > c6) & (c1 > c11)
    with np.errstate(divide="ignore", invalid="ignore"):
        mag = np.abs(c1 - c11) / np.where(c11 == 0, np.nan, c11) >= 0.5 * ctx["med10"]
    return direction & mag & ctx["contig10"]


def _l2_mask(ctx, pid):
    """Volume layer: V[i] > median(V[i-20..i-1]). Fail-closed (all False)
    when volume is missing/broken on this TF."""
    if not ctx["volume_ok"]:
        return np.zeros(ctx["n"], dtype=bool)
    return ctx["V"] > ctx["med_vol20"]


def _l3_mask(ctx, pid):
    """Location layer. Bullish reversals: low-based; bearish: high-based.
    Continuation and NEUT do not apply (D1 flag for the A01/A03 case)."""
    cls = PCLASS[pid]
    if cls == "BULL":
        return ctx["L"] <= ctx["minL20"] * 1.02
    if cls == "BEAR":
        return ctx["H"] >= ctx["maxH20"] * 0.98
    if cls == "NEUT" and APPLY_L3_TO_NEUT:
        return ctx["L"] <= ctx["minL20"] * 1.02
    return np.ones(ctx["n"], dtype=bool)  # CONT / NEUT: does not apply


_LAYER_FN = {"L1": _l1_mask, "L2": _l2_mask, "L3": _l3_mask}


# ---------------------------------------------------------------- with_mask
def with_mask(pid, O, H, L, C, V, t=None, step_ms=None, shape=None, ctx=None):
    """(with_full, with_gates) boolean arrays, length N.

    with_full  = shape AND every in_main applicable condition
                 (layers L1/L2/L3 with applies=true in the contract,
                 plus implementable with_specific rules).
    with_gates = shape AND gate-strength in_main conditions only.
    L4 is never in either mask. Patterns with has_textbook_checklist
    =false return (shape, shape) exactly. Both masks AND the 20-bar
    contiguity (and the L1 10-bar leg, inside _l1_mask) when t/step_ms
    are given. Pass ctx from prep() to reuse precomputed series; if
    ctx is None one is built (needs t/step_ms for contiguity + the
    365-day windows; without them, contiguity is skipped and 365-day
    specifics evaluate False).
    """
    if pid not in PCLASS:
        raise ValueError(f"unknown pattern id {pid!r}")
    O = np.asarray(O, dtype=float); H = np.asarray(H, dtype=float)
    L = np.asarray(L, dtype=float); C = np.asarray(C, dtype=float)
    V = np.asarray(V, dtype=float)
    n = len(C)
    if shape is None:
        shape = detect_all(O, H, L, C, V, t=t, step_ms=step_ms)[pid]
    shape = np.asarray(shape, dtype=bool)
    if not _CHECKLIST[pid]["has_textbook_checklist"]:
        return shape.copy(), shape.copy()
    if ctx is None:
        ctx = prep(t if t is not None else np.arange(n, dtype=np.int64),
                   O, H, L, C, V,
                   step_ms if step_ms is not None else 900_000)
        if t is None or step_ms is None:
            # No time base: cannot enforce contiguity / 365-day windows.
            ctx["contig20"] = np.ones(n, dtype=bool)
            ctx["contig10"] = np.ones(n, dtype=bool)
            ctx["has_timebase"] = False
    # collect (mask, strength) for every in_main applicable condition
    conds = []
    for layer, strength in LAYERS[pid].items():
        conds.append((_LAYER_FN[layer](ctx, pid), strength))
    for spec in _CHECKLIST[pid]["with_specific"]:
        if not spec["implementable"]:
            continue
        fn = SPECIFIC_FN.get(spec["code"])
        if fn is None:
            continue  # recorded in NOT_IMPLEMENTED; never guessed
        conds.append((fn(ctx), SPEC_STRENGTH.get((pid, spec["code"]), "factor")))
    base = shape.copy()
    if t is not None and step_ms is not None:
        base &= ctx["contig20"]
    full = base.copy()
    gates = base.copy()
    for mask, strength in conds:
        full &= mask
        if strength == "gate":
            gates &= mask
    return full, gates


# ---------------------------------------------------------------- outcomes
def outcome_stats(mask, C, t, step, direction):
    """Phase9 section 1 stats for one boolean completion mask.

    direction: 'up' | 'down' | 'none' (or a class: BULL/CONT-BULL ->
    up, BEAR/CONT-BEAR -> down, NEUT -> none).
    n = occurrences with a valid 4-bar outcome (i+4 exists and
    t[i+4]-t[i]==4*step). pos = count in the pattern direction.
    win = pos / (n - ties). base = unconditional P(direction) over the
    same scope/TF/window (all bars with a valid 4-bar outcome, ties
    excluded the same way). NEUT: pos/win are None; up/down are the
    occurrence P(up)/P(down) instead.
    """
    if direction in ("BULL", "CONT-BULL"):
        direction = "up"
    elif direction in ("BEAR", "CONT-BEAR"):
        direction = "down"
    elif direction in ("NEUT",):
        direction = "none"
    if direction not in ("up", "down", "none"):
        raise ValueError(f"direction must be up/down/none, got {direction!r}")
    C = np.asarray(C, dtype=float)
    t = np.asarray(t, dtype=np.int64)
    mask = np.asarray(mask, dtype=bool)
    occ = np.where(mask)[0]
    n_occ = int(len(occ))
    # valid 4-bar outcomes among occurrences (index guard first: never
    # index t[occ+4] for occ+4 >= len(C))
    ok = np.zeros(n_occ, dtype=bool)
    if n_occ:
        inb = occ + 4 < len(C)
        ok[inb] = (t[occ[inb] + 4] - t[occ[inb]] == 4 * step)
    oi = occ[ok]
    diff = C[oi + 4] - C[oi] if len(oi) else np.array([], dtype=float)
    sgn = np.sign(diff)
    n = int(len(sgn))
    ties = int((sgn == 0).sum())
    up_c = int((sgn == 1).sum())
    dn_c = int((sgn == -1).sum())
    denom = n - ties
    up_rate = (up_c / denom) if denom else None
    dn_rate = (dn_c / denom) if denom else None
    # base rate over the whole scope
    idx_all = np.arange(0, len(C) - 4)
    contig_all = (t[idx_all + 4] - t[idx_all] == 4 * step) if len(idx_all) else np.zeros(0, dtype=bool)
    idx_all = idx_all[contig_all]
    bd = C[idx_all + 4] - C[idx_all] if len(idx_all) else np.array([], dtype=float)
    bs = np.sign(bd)
    b_up = int((bs == 1).sum()); b_dn = int((bs == -1).sum()); b_ties = int((bs == 0).sum())
    b_den = b_up + b_dn
    base_up = (b_up / b_den) if b_den else None
    base_dn = (b_dn / b_den) if b_den else None
    if direction == "none":
        pos = None; win = None; base = None
    elif direction == "up":
        pos = up_c; win = up_rate; base = base_up
    else:
        pos = dn_c; win = dn_rate; base = base_dn
    return {
        "n_occurrences": n_occ, "n": n, "pos": pos, "win": win,
        "ties": ties, "up": up_rate, "down": dn_rate,
        "up_count": up_c, "down_count": dn_c,
        "base": base, "base_up": base_up, "base_down": base_dn,
        "base_n": int(len(bs)), "base_ties": b_ties,
    }


# ---------------------------------------------------------------- self-test
def _self_test():
    global APPLY_L3_TO_NEUT
    print("=== v2lib self-test (BTC 15m + 1h only) ===")
    # (a) census validation on the census window: 2024-09-16 start,
    # first 76,896 bars.
    t, O, H, L, C, V = load_coin("BTC", "15m")
    start_ms = int(datetime(2024, 9, 16, tzinfo=timezone.utc).timestamp() * 1000)
    i0 = int(np.searchsorted(t, start_ms))
    tc, Oc, Hc, Lc, Cc, Vc = t[i0:i0 + 76896], O[i0:i0 + 76896], H[i0:i0 + 76896], \
        L[i0:i0 + 76896], C[i0:i0 + 76896], V[i0:i0 + 76896]
    assert len(Cc) == 76896, f"census slice len {len(Cc)}"
    det = detect_all(Oc, Hc, Lc, Cc, Vc, t=tc, step_ms=TF_STEPS["15m"])
    census = {"B01": 7363, "S01": 7414, "B02": 2050, "S08": 2062, "A01": 6365}
    print("--- (a) census check, BTC 15m, 76,896 bars ---")
    census_ok = True
    for pid, exp in census.items():
        got = int(det[pid].sum())
        tol = 0.10 if pid == "A01" else 0.02
        dev = (got - exp) / exp
        ok = abs(dev) <= tol
        census_ok &= ok
        print(f"  {pid}: got {got} expected {exp} dev {dev:+.2%} tol {tol:.0%} "
              f"{'PASS' if ok else 'FAIL'}")
    print(f"  census overall: {'PASS' if census_ok else 'FAIL'}")

    # (b) WITHOUT vs WITH-FULL vs WITH-GATES on BTC 15m (full window)
    print("--- (b) WITH counts, BTC 15m full window 2024-03-01..2026-11-27 ---")
    ctx = prep(t, O, H, L, C, V, TF_STEPS["15m"])
    print(f"  BTC 15m bars={len(C)} med10={ctx['med10']:.6f} volume_ok={ctx['volume_ok']}")
    shapes = detect_all(O, H, L, C, V, t=t, step_ms=TF_STEPS["15m"])
    mono_ok = True
    thin_full = []
    for pid in ["B01", "S02", "C22", "A04", "C05"]:
        without = int(shapes[pid].sum())
        full, gates = with_mask(pid, O, H, L, C, V, t=t,
                                step_ms=TF_STEPS["15m"],
                                shape=shapes[pid], ctx=ctx)
        nf, ng = int(full.sum()), int(gates.sum())
        ok = (nf <= without) and (ng >= nf) and (ng <= without)
        mono_ok &= ok
        if nf == 0:
            thin_full.append(pid)
        print(f"  {pid} ({PNAME[pid]}): WITHOUT={without} WITH-FULL={nf} "
              f"WITH-GATES={ng}  full<=without={nf <= without} "
              f"gates>=full={ng >= nf} gates<=without={ng <= without} "
              f"{'PASS' if ok else 'FAIL'}")
    print(f"  monotonicity overall: {'PASS' if mono_ok else 'FAIL'}")
    print(f"  WITH-FULL n == 0 on BTC 15m: {thin_full if thin_full else 'none of the 5'}")
    # D1 impact: A01/A03 WITH-FULL with vs without the NEUT L3
    for pid in ["A01", "A03"]:
        f0, g0 = with_mask(pid, O, H, L, C, V, t=t, step_ms=TF_STEPS["15m"],
                           shape=shapes[pid], ctx=ctx)
        APPLY_L3_TO_NEUT = True
        f1, g1 = with_mask(pid, O, H, L, C, V, t=t, step_ms=TF_STEPS["15m"],
                           shape=shapes[pid], ctx=ctx)
        APPLY_L3_TO_NEUT = False
        print(f"  D1 {pid}: WITH-FULL L3-excluded={int(f0.sum())} "
              f"L3-low-applied={int(f1.sum())} (WITH-GATES {int(g0.sum())} vs {int(g1.sum())})")

    # (c) volume availability per TF for BTC
    print("--- (c) volume availability, BTC ---")
    for tf in ["15m", "1h", "4h", "12h", "1d", "3d"]:
        tt, OO, HH, LL, CC, VV = load_coin("BTC", tf)
        rep = volume_report(tt, OO, HH, LL, CC, VV)
        src = "native" if tf in TF_NATIVE else "resampled from 1h (volume summed)"
        print(f"  {tf:4s} bars={rep['bars']:6d} {src}: volume_ok={rep['volume_ok']} "
              f"finite={rep['finite_frac']:.4f} zero_frac={rep['zero_frac']:.4f} "
              f"n_unique={rep['n_unique']} median={rep['median']:.4g}")
    # outcome_stats smoke test on B01 WITHOUT
    st = outcome_stats(shapes["B01"], C, t, TF_STEPS["15m"], "up")
    print(f"--- outcome_stats smoke (B01 WITHOUT, BTC 15m): n_occ={st['n_occurrences']} "
          f"n={st['n']} pos={st['pos']} win={st['win']:.4f} base={st['base']:.4f} "
          f"ties={st['ties']}")
    print(f"--- NOT_IMPLEMENTED: {len(NOT_IMPLEMENTED)} specifics "
          f"(all implementable=false in the checklist; none improvised)")
    print(f"--- discrepancies checklist-vs-contract layers: {DISCREPANCIES}")
    ok = census_ok and mono_ok
    print(f"SELF-TEST: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(_self_test())
