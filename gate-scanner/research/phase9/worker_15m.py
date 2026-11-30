#!/usr/bin/env python3
"""Phase 9 worker — 15m timeframe. Implements definitions.md exactly.
Usage: python3 worker_15m.py [--validate]  (validate = BTC census check only)
"""
import sys, json, os
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np

OUTDIR = '/home/hatch/workspace/gate-scanner/research/phase9'
EPS = 1e-12

# id, name, class, adapted/proxy label
PATTERNS = [
    ("B01","Bullish Engulfing","BULL",False),("B02","Hammer","BULL",False),
    ("B03","Morning Star","BULL",False),("B04","Piercing Line","BULL",True),
    ("B05","Bullish Harami","BULL",False),("B06","Three White Soldiers","BULL",False),
    ("B07","Inverted Hammer","BULL",False),("B08","Dragonfly Doji","BULL",False),
    ("B09","Bullish Abandoned Baby","BULL",True),("B10","Three Inside Up","BULL",False),
    ("B11","Three Outside Up","BULL",False),("B12","Bullish Kicker","BULL",True),
    ("B13","Tweezer Bottom","BULL",False),("B14","Rising Three Methods","CONT-BULL",False),
    ("B15","Concealing Baby Swallow","BULL",True),("B16","Mat Hold (bullish)","CONT-BULL",False),
    ("B17","Bullish Separating Lines","CONT-BULL",True),("B18","Bullish Belt Hold","BULL",False),
    ("B19","Three-Line Strike (bullish)","CONT-BULL",True),("B20","Ladder Bottom","BULL",False),
    ("B21","Meeting Lines","BULL",False),
    ("S01","Bearish Engulfing","BEAR",False),("S02","Bearish Belt Hold","BEAR",False),
    ("S03","Three Black Crows","BEAR",False),("S04","Bearish Three-Line Strike","CONT-BEAR",True),
    ("S05","Hanging Man","BEAR",False),("S06","Upside Gap Two Crows","BEAR",True),
    ("S07","Evening Star","BEAR",False),("S08","Shooting Star","BEAR",False),
    ("S09","Bearish Harami","BEAR",False),("S10","Bearish Doji Star","BEAR",True),
    ("S11","Bearish Abandoned Baby","BEAR",True),("S12","Tweezer Top","BEAR",False),
    ("S13","Bearish Kicker","BEAR",True),("S14","Three Inside Down","BEAR",False),
    ("S15","Three Outside Down","BEAR",False),("S16","Bearish Mat Hold","CONT-BEAR",False),
    ("S17","Dark Cloud Cover","BEAR",True),
    ("A01","Doji (standard)","NEUT",False),("A02","Gravestone Doji","BEAR",False),
    ("A03","Spinning Top","NEUT",False),("A04","White Marubozu","BULL",False),
    ("A05","Black Marubozu","BEAR",False),("A06","Falling Three Methods","CONT-BEAR",False),
    ("A07","Morning Doji Star","BULL",False),("A08","Evening Doji Star","BEAR",False),
    ("A09","Upside Tasuki Gap","CONT-BULL",True),("A10","Downside Tasuki Gap","CONT-BEAR",True),
    ("A11","Homing Pigeon","BULL",False),("A12","Two Crows","BEAR",True),
    ("A13","Tower Bottom","BULL",False),("A14","Tower Top","BEAR",False),
    ("A15","Advance Block","BEAR",False),("A16","Deliberation (Stalled)","BEAR",False),
    ("A17","Bearish Separating Lines","CONT-BEAR",True),("A18","Stick Sandwich","BULL",False),
    ("A19","Rising Window","CONT-BULL","PROXY"),("A20","Falling Window","CONT-BEAR","PROXY"),
    ("A21","Bullish Doji Star","BULL",True),("A22","Thrusting Pattern","CONT-BEAR",False),
]
PCLASS = {p[0]: p[2] for p in PATTERNS}
# gap patterns whose strict-gap count is 0 by construction (open==prev close)
GAP_ZERO = {"B09","B12","S06","S10","S11","S17","A09","A10","A12","A19","A20","A21"}
# B17/A17: strict version count reported in strict_gap_n (see notes)
STRICT_SEP = {"B17","A17"}

def detect(O, H, L, Cc, idx):
    """Return dict pid -> bool array over idx (completion candles)."""
    n = len(Cc)
    B = np.abs(Cc - O); R = H - L
    U = H - np.maximum(O, Cc); W = np.minimum(O, Cc) - L
    # med20(k) = median body of 20 candles before k
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw[:-1], axis=1)  # sw[j]=B[j:j+20] -> med20[j+20]
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2 * med20[20:]
    SMALL = (B <= R / 3.0)
    DOJI = (B <= 0.10 * R) & (R > 0)
    # shifted accessors at completion index i (idx array)
    def s(arr, lag): return arr[idx - lag]
    o0, o1, o2, o3, o4 = s(O,0), s(O,1), s(O,2), s(O,3), s(O,4)
    c0, c1, c2, c3, c4 = s(Cc,0), s(Cc,1), s(Cc,2), s(Cc,3), s(Cc,4)
    h0, h1, h2, h3, h4 = s(H,0), s(H,1), s(H,2), s(H,3), s(H,4)
    l0, l1, l2, l3, l4 = s(L,0), s(L,1), s(L,2), s(L,3), s(L,4)
    b0, b1, b2, b3, b4 = s(B,0), s(B,1), s(B,2), s(B,3), s(B,4)
    r0, r1, r2, r3, r4 = s(R,0), s(R,1), s(R,2), s(R,3), s(R,4)
    u0, u1, u2, u3, u4 = s(U,0), s(U,1), s(U,2), s(U,3), s(U,4)
    w0, w1, w2, w3, w4 = s(W,0), s(W,1), s(W,2), s(W,3), s(W,4)
    lg0, lg1, lg2, lg3, lg4 = s(LONG,0), s(LONG,1), s(LONG,2), s(LONG,3), s(LONG,4)
    sm0, sm1, sm2, sm3, sm4 = s(SMALL,0), s(SMALL,1), s(SMALL,2), s(SMALL,3), s(SMALL,4)
    dj0, dj1, dj2, dj3, dj4 = s(DOJI,0), s(DOJI,1), s(DOJI,2), s(DOJI,3), s(DOJI,4)
    UP = c1 > s(Cc,6); DOWN = c1 < s(Cc,6)
    bull = lambda c_, o_: c_ > o_
    bear = lambda c_, o_: c_ < o_

    d = {}
    # ENGULFING / OPEN-INSIDE-BODY LEGS USE <= (Amendment v2, §2a):
    # strict < on the open leg turns it into a one-tick lottery (open[i] ==
    # close[i-1] up to a tick). Census counts 7,363/7,414 match the loose form
    # (7,359/7,404 on this window, within 0.13%). Applied to B01, S01, B11,
    # S15 (engulfing open leg) and B06, S03 (open-inside-prior-body inclusive
    # bounds [O,C]). All other rules implemented exactly as written in
    # definitions.md (incl. B03/S07, whose §4 gate was STRUCK by Amendment v2).
    d["B01"] = bear(c1,o1) & bull(c0,o0) & (o0 <= c1) & (c0 > o1)
    d["B02"] = DOWN & sm0 & (w0 >= 2*np.maximum(b0,EPS)) & (u0 <= b0) & (r0 > 0)
    d["B03"] = DOWN & bear(c2,o2) & sm1 & bull(c0,o0) & (c0 > (o2+c2)/2)
    d["B04"] = DOWN & lg1 & bear(c1,o1) & bull(c0,o0) & (c0 > (o1+c1)/2)
    d["B05"] = DOWN & lg1 & bear(c1,o1) & bull(c0,o0) & (o0 > c1) & (c0 < o1) & (b0 < b1)
    d["B06"] = DOWN & bull(c2,o2) & bull(c1,o1) & bull(c0,o0) & lg2 & lg1 & lg0 \
        & (o1 >= o2) & (o1 <= c2) & (o0 >= o1) & (o0 <= c1) \
        & (c1 > c2) & (c0 > c1) & (u2 <= b2) & (u1 <= b1) & (u0 <= b0)
    d["B07"] = DOWN & sm0 & (u0 >= 2*np.maximum(b0,EPS)) & (w0 <= b0) & (r0 > 0)
    d["B08"] = DOWN & dj0 & (w0 >= 0.5*r0) & (u0 <= 0.1*r0)
    d["B09"] = DOWN & lg2 & bear(c2,o2) & dj1 & (h1 <= l2 + 0.25*r2) \
        & lg0 & bull(c0,o0) & (l0 >= h1) & (c0 > o2)
    d["B10"] = DOWN & lg2 & bear(c2,o2) & bull(c1,o1) & (c1 > (o2+c2)/2) \
        & bull(c0,o0) & (c0 > o2)
    d["B11"] = DOWN & bear(c2,o2) & (o1 <= c2) & (c1 > o2) & bull(c0,o0) & (c0 > c1)
    d["B12"] = DOWN & lg1 & bear(c1,o1) & lg0 & bull(c0,o0) & (c0 > o1) & (b0 >= b1)
    d["B13"] = DOWN & bear(c1,o1) & bull(c0,o0) & (np.abs(l0-l1) <= 0.1*r1)
    mid_bear = bear(c3,o3) & bear(c2,o2) & bear(c1,o1)
    mid_in4 = (h3 < h4) & (l3 > l4) & (h2 < h4) & (l2 > l4) & (h1 < h4) & (l1 > l4)
    d["B14"] = UP & lg4 & bull(c4,o4) & mid_bear & mid_in4 & lg0 & bull(c0,o0) \
        & (c0 > h4) & ~( (c3 > c2) & (c2 > c1) )
    d["B15"] = DOWN & lg3 & bear(c3,o3) & lg2 & bear(c2,o2) & sm1 & (l1 < l2) \
        & lg0 & bear(c0,o0) & (o0 > np.maximum(o1,c1)) & (c0 < np.minimum(o1,c1))
    d["B16"] = UP & lg4 & bull(c4,o4) & mid_bear & mid_in4 & lg0 & bull(c0,o0) \
        & (c0 > h4) & (c3 > c2) & (c2 > c1)
    d["B17"] = UP & bear(c1,o1) & bull(c0,o0) & (c0 > o1)
    d["B18"] = DOWN & lg0 & bull(c0,o0) & ((o0-l0) <= 0.1*r0) & ((h0-c0) <= 0.1*r0)
    d["B19"] = UP & lg3 & bull(c3,o3) & lg2 & bull(c2,o2) & lg1 & bull(c1,o1) \
        & lg0 & bear(c0,o0) & (c0 < o3)
    d["B20"] = DOWN & lg4 & bear(c4,o4) & lg3 & bear(c3,o3) & lg2 & bear(c2,o2) \
        & sm1 & lg0 & bull(c0,o0)
    d["B21"] = DOWN & lg1 & bear(c1,o1) & lg0 & bull(c0,o0) & (np.abs(c0-c1) <= 0.1*b1)

    d["S01"] = bull(c1,o1) & bear(c0,o0) & (o0 >= c1) & (c0 < o1)
    d["S02"] = UP & lg0 & bear(c0,o0) & ((h0-o0) <= 0.1*r0) & ((c0-l0) <= 0.1*r0)
    d["S03"] = UP & bear(c2,o2) & bear(c1,o1) & bear(c0,o0) & lg2 & lg1 & lg0 \
        & (o1 >= c2) & (o1 <= o2) & (o0 >= c1) & (o0 <= o1) \
        & (c1 < c2) & (c0 < c1) & (u2 <= b2) & (u1 <= b1) & (u0 <= b0)
    d["S04"] = DOWN & lg3 & bear(c3,o3) & lg2 & bear(c2,o2) & lg1 & bear(c1,o1) \
        & lg0 & bull(c0,o0) & (c0 > o3)
    d["S05"] = UP & sm0 & (w0 >= 2*np.maximum(b0,EPS)) & (u0 <= b0) & (r0 > 0)
    d["S06"] = UP & lg2 & bull(c2,o2) & sm1 & bear(c1,o1) & (h1 > h2) & bear(c0,o0) & (c0 < c1)
    d["S07"] = UP & bull(c2,o2) & sm1 & bear(c0,o0) & (c0 < (o2+c2)/2)
    d["S08"] = UP & sm0 & (u0 >= 2*np.maximum(b0,EPS)) & (w0 <= b0) & (r0 > 0)
    d["S09"] = UP & lg1 & bull(c1,o1) & bear(c0,o0) & (o0 < c1) & (c0 > o1) & (b0 < b1)
    d["S10"] = UP & lg1 & bull(c1,o1) & dj0 & (h0 > h1)
    d["S11"] = UP & lg2 & bull(c2,o2) & dj1 & (l1 >= h2 - 0.25*r2) \
        & lg0 & bear(c0,o0) & (h0 <= l1) & (c0 < o2)
    d["S12"] = UP & bull(c1,o1) & bear(c0,o0) & (np.abs(h0-h1) <= 0.1*r1)
    d["S13"] = UP & lg1 & bull(c1,o1) & lg0 & bear(c0,o0) & (c0 < o1) & (b0 >= b1)
    d["S14"] = UP & lg2 & bull(c2,o2) & bear(c1,o1) & (c1 < (o2+c2)/2) \
        & bear(c0,o0) & (c0 < o2)
    d["S15"] = UP & bull(c2,o2) & (o1 >= c2) & (c1 < o2) & bear(c0,o0) & (c0 < c1)
    mid_bull = bull(c3,o3) & bull(c2,o2) & bull(c1,o1)
    d["S16"] = DOWN & lg4 & bear(c4,o4) & mid_bull & mid_in4 & lg0 & bear(c0,o0) \
        & (c0 < l4) & (c3 < c2) & (c2 < c1)
    d["S17"] = UP & lg1 & bull(c1,o1) & bear(c0,o0) & (h0 > h1) & (c0 < (o1+c1)/2)

    d["A01"] = dj0
    d["A02"] = UP & dj0 & (u0 >= 0.5*r0) & (w0 <= 0.1*r0)
    d["A03"] = sm0 & (u0 >= b0) & (w0 >= b0)
    d["A04"] = bull(c0,o0) & (b0 >= 0.95*r0)
    d["A05"] = bear(c0,o0) & (b0 >= 0.95*r0)
    d["A06"] = DOWN & lg4 & bear(c4,o4) & mid_bull & mid_in4 & lg0 & bear(c0,o0) \
        & (c0 < l4) & ~( (c3 < c2) & (c2 < c1) )
    d["A07"] = DOWN & bear(c2,o2) & dj1 & bull(c0,o0) & (c0 > (o2+c2)/2)
    d["A08"] = UP & bull(c2,o2) & dj1 & bear(c0,o0) & (c0 < (o2+c2)/2)
    d["A09"] = UP & lg2 & bull(c2,o2) & lg1 & bull(c1,o1) & bear(c0,o0) \
        & (o2 < c0) & (c0 < c1)
    d["A10"] = DOWN & lg2 & bear(c2,o2) & lg1 & bear(c1,o1) & bull(c0,o0) \
        & (c1 < c0) & (c0 < o2)
    d["A11"] = DOWN & lg1 & bear(c1,o1) & bear(c0,o0) & (o0 < o1) & (c0 > c1) & (b0 <= 0.5*b1)
    d["A12"] = UP & lg2 & bull(c2,o2) & sm1 & bear(c1,o1) & (h1 > h2) \
        & bear(c0,o0) & (c0 < c1) & (c0 > o2)
    mid_close = np.stack([c3, c2, c1])
    mid_spread = mid_close.max(axis=0) - mid_close.min(axis=0)
    d["A13"] = DOWN & lg4 & bear(c4,o4) & sm3 & sm2 & sm1 \
        & (mid_spread <= 0.3*r4) & lg0 & bull(c0,o0)
    d["A14"] = UP & lg4 & bull(c4,o4) & sm3 & sm2 & sm1 \
        & (mid_spread <= 0.3*r4) & lg0 & bear(c0,o0)
    d["A15"] = UP & bull(c2,o2) & bull(c1,o1) & bull(c0,o0) \
        & (b2 >= 0.5*r2) & (b1 >= 0.5*r1) & (b0 >= 0.5*r0) \
        & (b2 > b1) & (b1 > b0) & (u2 >= 0.5*b2) & (u1 >= 0.5*b1) & (u0 >= 0.5*b0)
    d["A16"] = UP & lg2 & bull(c2,o2) & lg1 & bull(c1,o1) & sm0 & bull(c0,o0) & (u0 >= b0)
    d["A17"] = DOWN & bull(c1,o1) & bear(c0,o0) & (c0 < o1)
    d["A18"] = DOWN & bear(c2,o2) & bull(c1,o1) & bear(c0,o0) & (np.abs(c0-c2) <= 0.1*b2)
    d["A19"] = UP & bull(c1,o1) & lg0 & bull(c0,o0) & (c0 > h1)
    d["A20"] = DOWN & bear(c1,o1) & lg0 & bear(c0,o0) & (c0 < l1)
    d["A21"] = DOWN & lg1 & bear(c1,o1) & dj0 & (l0 < l1)
    d["A22"] = DOWN & lg1 & bear(c1,o1) & bull(c0,o0) & (c1 < c0) & (c0 < (o1+c1)/2)
    # strict separating-lines counts (i-1 DOJI version)
    d["__B17_strict"] = UP & bear(c1,o1) & dj1 & bull(c0,o0) & (c0 > o1)
    d["__A17_strict"] = DOWN & bull(c1,o1) & dj1 & bear(c0,o0) & (c0 < o1)
    return d

def outcome_stats(Cc, occ_idx, cls, horizon):
    """occ_idx: completion indices (array). Returns dict with n_h, pos, up, down, ties, signs array (time order)."""
    valid = occ_idx + horizon < len(Cc)
    oi = occ_idx[valid]
    diff = Cc[oi + horizon] - Cc[oi]
    sgn = np.sign(diff)  # +1 up, -1 down, 0 tie
    ties = int((sgn == 0).sum())
    denom = int((sgn != 0).sum())
    up = float(((sgn == 1).sum()) / denom) if denom else None
    down = float(((sgn == -1).sum()) / denom) if denom else None
    if cls == "NEUT":
        pos = None
    elif cls in ("BULL", "CONT-BULL"):
        pos = up
    else:
        pos = down
    return {"n_h": int(valid.sum()), "pos": pos, "up": up, "down": down,
            "ties": ties, "sgn": sgn, "oi": oi}

def split_rates(sgn):
    """First 70% / last 30% (time order) positive-rate inputs: returns (up,down,denom) per half."""
    n = len(sgn)
    if n == 0:
        return None
    k = int(n * 0.7)
    out = []
    for part in (sgn[:k], sgn[k:]):
        den = int((part != 0).sum())
        out.append((float(((part == 1).sum()) / den) if den else None,
                    float(((part == -1).sum()) / den) if den else None))
    return out

def scope_cell(n, st4, st1, cls, base_up4, base_up1, split4=None):
    """Build one result cell. Rates nulled when n<100 (n>=100 rule)."""
    def rate(v):
        return v if n >= 100 else None
    cell = {"n": int(n), "n_4bar": st4["n_h"],
            "pos_4bar": rate(st4["pos"]), "ties_4bar": st4["ties"],
            "n_1bar": st1["n_h"],
            "pos_1bar": rate(st1["pos"]), "ties_1bar": st1["ties"],
            "split_4bar": split4,
            "up_4bar": rate(st4["up"]), "down_4bar": rate(st4["down"]),
            "up_1bar": rate(st1["up"]), "down_1bar": rate(st1["down"])}
    return cell

def maybe_split(st4, cls, base_up4, n):
    """Split-sample trigger: (pos-base)>=5pp and n>=100, 4-bar primary."""
    if n < 100 or st4["pos"] is None or base_up4 is None:
        return None
    base = base_up4 if cls in ("BULL", "CONT-BULL") else (1 - base_up4)
    if st4["pos"] - base < 0.05:
        return None
    sp = split_rates(st4["sgn"])
    if sp is None:
        return None
    def pick(half):
        return half[0] if cls in ("BULL", "CONT-BULL") else half[1]
    return {"first70": pick(sp[0]), "last30": pick(sp[1])}

def process_coin(coin, collect_global):
    from datetime import datetime, timezone
    t, O, H, L, Cc, V = C.load_klines(coin, "15")
    # WINDOW: census N=76,896 = 2024-09-16 -> 2026-11-25 (trigger.py START).
    # common.load_klines loads from 2024-09-01 (78,336 bars); the extra 15 days
    # break the census validation, so slice to the census window.
    start_ms = int(datetime(2024, 9, 16, tzinfo=timezone.utc).timestamp() * 1000)
    i0 = int(np.searchsorted(t, start_ms))
    t, O, H, L, Cc, V = t[i0:], O[i0:], H[i0:], L[i0:], Cc[i0:], V[i0:]
    N = len(Cc)
    mism = int((O[1:] != Cc[:-1]).sum())
    idx = np.arange(24, N)
    det = detect(O, H, L, Cc, idx)
    # base rates (all bars with outcome)
    def base(h):
        d = Cc[h:] - Cc[:-h]
        s = np.sign(d)
        den = int((s != 0).sum())
        return (float(((s == 1).sum()) / den) if den else None, den)
    bu4, bn4 = base(4); bu1, bn1 = base(1)
    per_coin = {}
    for pid, name, cls, ad in PATTERNS:
        occ = idx[det[pid]]
        st4 = outcome_stats(Cc, occ, cls, 4)
        st1 = outcome_stats(Cc, occ, cls, 1)
        sp = maybe_split(st4, cls, bu4, len(occ))
        per_coin[pid] = scope_cell(len(occ), st4, st1, cls, bu4, bu1, sp)
        if collect_global is not None:
            collect_global[pid]["times4"].append(t[st4["oi"]])
            collect_global[pid]["times1"].append(t[st1["oi"]])
            collect_global[pid]["sgn4"].append(st4["sgn"])
            collect_global[pid]["sgn1"].append(st1["sgn"])
            collect_global[pid]["occ_n"].append(len(occ))
            collect_global[pid]["ties4"].append(st4["ties"])
            collect_global[pid]["ties1"].append(st1["ties"])
    strict = {"B17": int(det["__B17_strict"].sum()), "A17": int(det["__A17_strict"].sum())}
    return {"bars": N, "mismatches": mism,
            "first_ts": int(t[0]), "last_ts": int(t[-1]),
            "base": {"up_4bar": bu4, "up_1bar": bu1, "n_4bar": bn4, "n_1bar": bn1},
            "per_coin": per_coin, "strict": strict}

def main():
    validate = "--validate" in sys.argv
    coins = ["BTC"] if validate else C.COINS
    gcol = {pid: {"times4": [], "times1": [], "sgn4": [], "sgn1": [], "occ_n": [],
                  "ties4": [], "ties1": []} for pid, _, _, _ in PATTERNS}
    bars, mism, bases = {}, {}, {}
    first_ts, last_ts = {}, {}
    per_coin_all = {}
    strict_all = {}
    for coin in coins:
        r = process_coin(coin, gcol)
        bars[coin] = r["bars"]; mism[coin] = r["mismatches"]; bases[coin] = r["base"]
        first_ts[coin] = r["first_ts"]; last_ts[coin] = r["last_ts"]
        per_coin_all[coin] = r["per_coin"]; strict_all[coin] = r["strict"]
        print(f"{coin}: bars={r['bars']} mism={r['mismatches']} "
              f"base_up4={r['base']['up_4bar']:.4f} base_up1={r['base']['up_1bar']:.4f}", flush=True)
    if validate:
        pc = per_coin_all["BTC"]
        census = {"S08": 2062, "S05": 1903, "B02": 2050, "B07": 1821,
                  "B03": 569, "S07": 570, "B01": 7363, "S01": 7414, "A01": 6365}
        print("\nCENSUS VALIDATION (BTC 15m, 76,896 candles):")
        ok = True
        for pid, exp in census.items():
            got = pc[pid]["n"]
            tol = 0.10 if pid == "A01" else 0.02
            dev = (got - exp) / exp
            flag = "OK" if abs(dev) <= tol else "FAIL"
            if flag == "FAIL" and pid not in ("B03", "S07"):
                ok = False
            print(f"  {pid}: got {got} expected {exp} dev {dev:+.2%} {flag}")
        print("VALIDATION (Amendment v2 gate — B03/S07 STRUCK):",
              "PASS" if ok else "FAIL")
        print("NOTE (Amendment v2): B03/S07 as written (trigger.py verbatim) yield "
              "2620/2672, not the struck census 569/570. The census used a stricter "
              "star definition not on file; B03/S07 are reported as measured per the "
              "contract definition.")
        return
    # global base rates (pooled counts)
    gbase4_num = gbase4_den = gbase1_num = gbase1_den = 0
    for coin in C.COINS:
        b = bases[coin]
        gbase4_den += b["n_4bar"]; gbase1_den += b["n_1bar"]
        gbase4_num += round(b["up_4bar"] * b["n_4bar"])
        gbase1_num += round(b["up_1bar"] * b["n_1bar"])
    gbu4 = gbase4_num / gbase4_den; gbu1 = gbase1_num / gbase1_den
    patterns = {}
    for pid, name, cls, ad in PATTERNS:
        g = gcol[pid]
        n = int(sum(g["occ_n"]))
        # global: sort occurrences by time (pooled across coins)
        times4 = np.concatenate(g["times4"]) if g["times4"] else np.array([], dtype=np.int64)
        times1 = np.concatenate(g["times1"]) if g["times1"] else np.array([], dtype=np.int64)
        s4 = np.concatenate(g["sgn4"]) if g["sgn4"] else np.array([], dtype=float)
        s1 = np.concatenate(g["sgn1"]) if g["sgn1"] else np.array([], dtype=float)
        s4o = s4[np.argsort(times4, kind="stable")]
        s1o = s1[np.argsort(times1, kind="stable")]
        # rebuild stats from ordered signs (n_h = len, ties from stored sums)
        def st_from(sgn, ties):
            den = int((sgn != 0).sum())
            up = float(((sgn == 1).sum()) / den) if den else None
            down = float(((sgn == -1).sum()) / den) if den else None
            pos = None if cls == "NEUT" else (up if cls in ("BULL", "CONT-BULL") else down)
            return {"n_h": len(sgn), "pos": pos, "up": up, "down": down, "ties": int(ties),
                    "sgn": sgn}
        st4 = st_from(s4o, sum(g["ties4"])); st1 = st_from(s1o, sum(g["ties1"]))
        sp = maybe_split(st4, cls, gbu4, n)
        cell = scope_cell(n, st4, st1, cls, gbu4, gbu1, sp)
        per_coin = {coin: per_coin_all[coin][pid] for coin in C.COINS}
        gap_n = None
        if pid in GAP_ZERO:
            gap_n = 0
        elif pid in STRICT_SEP:
            gap_n = int(sum(strict_all[c][pid] for c in C.COINS))
        notes = ""
        if ad == "PROXY":
            notes = "ADAPTED PROXY (not the textbook pattern); strict_gap_n=0 structural."
        elif ad is True:
            notes = "ADAPTED crypto definition (gap leg dropped); strict_gap_n=0 structural."
        if pid in STRICT_SEP:
            notes += (" Strict version (prior candle DOJI) count in strict_gap_n; "
                      "same-open leg is vacuous in crypto (O[i]==C[i-1]).")
        patterns[pid] = {"name": name, "class": cls,
                         "adapted": bool(ad),
                         "global": cell, "per_coin": per_coin,
                         "strict_gap_n": gap_n, "notes": notes}
    out = {
        "timeframe": "15m",
        "window": ["2024-09-16", "2026-11-25"],
        "window_note": ("Census window (trigger.py START=2024-09-16; BTC N=76,896). "
                        "definitions.md schema says 2024-09-01 but its own section 4 "
                        "census counts are on 76,896 bars = Sep 16 start."),
        "coins": C.COINS,
        "bars_per_coin": bars,
        "first_ts_ms": first_ts,
        "last_ts_ms": last_ts,
        "open_eq_prev_close_mismatches": mism,
        "base_rates": {"global": {"up_4bar": gbu4, "up_1bar": gbu1,
                                  "n_4bar": gbase4_den, "n_1bar": gbase1_den},
                       "per_coin": bases},
        "patterns": patterns,
    }
    with open(os.path.join(OUTDIR, "results_15m.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("WROTE results_15m.json")

if __name__ == "__main__":
    main()
