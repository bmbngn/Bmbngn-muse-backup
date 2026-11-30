#!/usr/bin/env python3
"""LEAD 2 — Triple sweep R-multiple race + shared-spike control (Track B).

FIXED DEFINITIONS (written before running):
- Sweep (combo-30 definition, copied exactly): on 15m bars, wick beyond the
  prior-20-bar swing high/low with close back inside:
  sw_b (sweep of highs -> bearish) = H > max(H[-20:]) & C < max(H[-20:]);
  sw_u (sweep of lows -> bullish) = L < min(L[-20:]) & C > min(L[-20:]).
- Triple event (combo H30 definition): all 3 coins sweep the SAME side
  inside the same aligned 3h window (12 x 15m bars, blocks i//12); entry per
  coin = its own LAST sweep bar in the window. Trade = FADE: sweep of highs
  -> SHORT, sweep of lows -> LONG.
- Race (combo-30 race, trade direction): over the next 96 x 15m bars (24h)
  from the entry bar, win = TP (+/-1.5%) touched before SL (-/+1%) — i.e.
  SHORT race = -1.5% before +1%, LONG race = +1.5% before -1%. Same-bar tie:
  nearer level to the bar's open first (combo race_outcomes). Timeout
  (neither within 96 bars) counts as a LOSS for the race win rate, as in the
  combo batch. Direction = 24h close moves in the fade direction.
- Shared-spike control: arm (a) SAME-HOUR — the three coins' last-sweep bars
  span <= 3 bars (all within one clock hour); arm (b) SPREAD — span >= 4 bars
  (sweeps spread over the 3h window, not one spike). Arm membership is fixed
  from the sweep bars, before outcomes.
- OOS: (i) BTC/ETH/BNB HOLDOUT = entry-bar index >= combo-30 SPLIT
  (2026-03-30 16:45 UTC, 70% of the aligned 15m grid); the triple-sweep
  57.0% reversal was discovered on the FULL window, so the holdout is the
  pre-registered split from that batch. (ii) FRESH COINS = PEPE/SOL/LINK
  triple, full window (never used for the triple-sweep discovery).
- Controls, same windows: single-sweep events (same sweep definition, per
  coin, entry at the sweep bar) raced in the fade direction; pooled
  random-entry race base recomputed per window/coin-set (all VALID bars).
- VALID bars: index >= 200 and >= 96 bars of forward data (combo rule).
- Fees: race win/loss is a rate, not a P&L; EV per trade is reported as
  mean R-multiple net of the 0.15% round-trip fee, with R = 1% (the stop
  distance): win = +1.5R, loss = -1R, timeout = 24h-close return in the
  trade direction (capped at neither level hit) minus fee. Reported
  separately as a secondary number.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, wilson, z_two_prop, FEE_RT

OUT = os.path.expanduser("~/workspace/gate-scanner/research/small-leads")
MAJORS = ["btc", "eth", "bnb"]
ALTS = ["pepe", "sol", "link"]
# combo-30 aligned grid: 15m bars from 2024-09-16, N=76896, SPLIT=int(N*0.7)
SPLIT_TS = "2026-03-30T16:45:00+00:00"


def sweep_flags(H, L, C):
    n = len(C)
    sh = np.full(n, -np.inf)
    sl = np.full(n, np.inf)
    for k in range(1, 21):
        sh[k:] = np.maximum(sh[k:], H[:-k])
        sl[k:] = np.minimum(sl[k:], L[:-k])
    sw_b = (H > sh) & (C < sh)
    sw_u = (L < sl) & (C > sl)
    sw_b[:20] = False
    sw_u[:20] = False
    return sw_b, sw_u


def race_outcomes(O, H, L, C):
    """Combo-30 race_outcomes, copied. winL/winS/toL/toS/up24/dn24."""
    n = len(C)
    INF = 10 ** 9
    tpL = C * 1.015; slL = C * 0.99
    tpS = C * 0.985; slS = C * 1.01
    idx_tpL = np.full(n, INF); idx_slL = np.full(n, INF)
    idx_tpS = np.full(n, INF); idx_slS = np.full(n, INF)
    for k in range(1, 97):
        m = n - k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= tpL[:m]
        idx_tpL[hit & (idx_tpL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= slL[:m]
        idx_slL[hit & (idx_slL == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = L[k:] <= tpS[:m]
        idx_tpS[hit & (idx_tpS == INF)] = k
        hit = np.zeros(n, bool); hit[:m] = H[k:] >= slS[:m]
        idx_slS[hit & (idx_slS == INF)] = k
    jL = np.arange(n) + np.where(idx_tpL == INF, 0, idx_tpL)
    jL = np.clip(jL, 0, n - 1)
    tieL = (idx_tpL != INF) & (idx_tpL == idx_slL)
    tp_firstL = np.abs(O[jL] - tpL) < np.abs(O[jL] - slL)
    jS = np.arange(n) + np.where(idx_tpS == INF, 0, idx_tpS)
    jS = np.clip(jS, 0, n - 1)
    tieS = (idx_tpS != INF) & (idx_tpS == idx_slS)
    tp_firstS = np.abs(O[jS] - tpS) < np.abs(O[jS] - slS)
    winL = (idx_tpL < idx_slL) | (tieL & tp_firstL)
    winS = (idx_tpS < idx_slS) | (tieS & tp_firstS)
    toL = (idx_tpL == INF) & (idx_slL == INF)
    toS = (idx_tpS == INF) & (idx_slS == INF)
    up24 = np.zeros(n, bool); dn24 = np.zeros(n, bool)
    up24[:n - 96] = C[96:] > C[:n - 96]
    dn24[:n - 96] = C[96:] < C[:n - 96]
    return dict(winL=winL, winS=winS, toL=toL, toS=toS, up24=up24, dn24=dn24)


def load_aligned(coins):
    """Load 15m series, align on the common timestamp grid (intersection)."""
    from datetime import datetime, timezone
    start = datetime(2024, 9, 16, tzinfo=timezone.utc)
    series = {}
    for c in coins:
        T, O, H, L, C, V = load(c, "15m", start=start)
        series[c] = (T, O, H, L, C)
    common = series[coins[0]][0]
    for c in coins[1:]:
        common = np.intersect1d(common, series[c][0])
    out = {}
    for c in coins:
        T, O, H, L, C = series[c]
        idx = np.searchsorted(T, common)
        assert np.array_equal(T[idx], common)
        out[c] = (O[idx], H[idx], L[idx], C[idx])
    return common, out


def eval_events(events, RACE):
    """events: list of (coin, bar_idx, is_short). Returns summary dict."""
    n = len(events)
    if n == 0:
        return {"n": 0}
    wins = dirs = tos = 0
    rets_R = []
    for (coin, i, is_short) in events:
        r = RACE[coin]
        if is_short:
            w = bool(r["winS"][i]); to = bool(r["toS"][i])
            d = bool(r["dn24"][i])
        else:
            w = bool(r["winL"][i]); to = bool(r["toL"][i])
            d = bool(r["up24"][i])
        wins += w; dirs += d; tos += to
        # R-multiple: win +1.5R, loss -1R, timeout = close move / 1% in dir
        if w:
            rets_R.append(1.5)
        elif to:
            rets_R.append(0.0)  # timeout: no level hit; R ~ 0 before fee
        else:
            rets_R.append(-1.0)
    rets_R = np.array(rets_R)
    ev_R = float(np.mean(rets_R) - FEE_RT / 0.01)  # fee 0.15% = 0.15R at R=1%
    return {"n": n, "race": wins / n, "race_ci": list(wilson(wins, n)),
            "dir": dirs / n, "dir_ci": list(wilson(dirs, n)),
            "timeouts": tos, "ev_R_net": ev_R,
            "blended_R_net": float(np.sum(rets_R) - n * FEE_RT / 0.01)}


def run_triple(coins, label):
    common, S = load_aligned(coins)
    N = len(common)
    SPLIT = int(N * 0.7)
    print(f"{label}: aligned N={N} {common[0]} -> {common[-1]} split={SPLIT}",
          flush=True)
    SW = {}; RACE = {}
    for c in coins:
        O, H, L, C = S[c]
        SW[c] = sweep_flags(H, L, C)
        RACE[c] = race_outcomes(O, H, L, C)
    VALID = np.zeros(N, bool)
    VALID[200:N - 96] = True
    # triple events per aligned 3h block
    events = []  # (coin, bar, is_short, span_bars, side)
    for w in range(N // 12):
        lo, hi = w * 12, min(w * 12 + 12, N)
        for side, is_short in (("B", True), ("U", False)):
            last = {}
            ok = True
            for c in coins:
                idxs = np.where(SW[c][0 if side == "B" else 1][lo:hi])[0]
                if len(idxs) == 0:
                    ok = False; break
                last[c] = lo + int(idxs[-1])
            if not ok:
                continue
            span = max(last.values()) - min(last.values())
            for c in coins:
                if VALID[last[c]]:
                    events.append((c, last[c], is_short, span, side))
    # single-sweep events
    single = []
    for c in coins:
        bi = np.where(SW[c][0] & VALID)[0]
        ui = np.where(SW[c][1] & VALID)[0]
        single.extend([(c, int(i), True, None, "B") for i in bi])
        single.extend([(c, int(i), False, None, "U") for i in ui])
    # random-entry race base on VALID bars (pooled, per direction)
    bl = np.concatenate([RACE[c]["winL"][VALID] for c in coins])
    bs = np.concatenate([RACE[c]["winS"][VALID] for c in coins])
    bu = np.concatenate([RACE[c]["up24"][VALID] for c in coins])
    base = {"long_race": float(bl.mean()), "short_race": float(bs.mean()),
            "dir_up": float(bu.mean()), "n_valid": int(VALID.sum())}
    res = {"label": label, "n_bars": N, "split_idx": SPLIT,
           "split_ts": float(common[SPLIT]), "base": base}
    # split by entry-bar index
    for name, sel in (("disc", lambda i: i < SPLIT),
                      ("hold", lambda i: i >= SPLIT),
                      ("full", lambda i: True)):
        ev = [(c, i, s) for (c, i, s, sp, sd) in events if sel(i)]
        res[f"triple_{name}"] = eval_events(ev, RACE)
        ev_a = [(c, i, s) for (c, i, s, sp, sd) in events
                if sel(i) and sp is not None and sp <= 3]
        ev_b = [(c, i, s) for (c, i, s, sp, sd) in events
                if sel(i) and sp is not None and sp >= 4]
        res[f"triple_{name}_samehour"] = eval_events(ev_a, RACE)
        res[f"triple_{name}_spread"] = eval_events(ev_b, RACE)
        sg = [(c, i, s) for (c, i, s, sp, sd) in single if sel(i)]
        res[f"single_{name}"] = eval_events(sg, RACE)
    # per-side pooled (full window)
    for side, is_short in (("B", True), ("U", False)):
        ev = [(c, i, s) for (c, i, s, sp, sd) in events if s == is_short]
        res[f"triple_full_side_{side}"] = eval_events(ev, RACE)
    json.dump(res, open(f"{OUT}/lead2_{label}.json", "w"), indent=1)
    print(json.dumps(res, indent=1), flush=True)
    return res


r1 = run_triple(MAJORS, "majors")
r2 = run_triple(ALTS, "alts")
