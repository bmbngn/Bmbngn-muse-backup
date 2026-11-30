#!/usr/bin/env python3
"""P1 (full-window): 100 patterns (60 phase-9 + 40 new) on 15m + 1h, 200 FULL-COVERAGE coins only, 2024-03-01..2026-11-27.
Implements phase9/definitions.md (+patch v2 <=) and book-200coin-1000day/patterns/definitions-40new.md exactly.
Reuses phase9 worker_15m.detect (census-validated) for the 60; detect40 below for C01-C40.
Contiguity: a completion is valid only if t[i]-t[i-20]==20*step (covers LONG med20,
trend i-6, 5-candle lookback); an outcome at horizon h is valid only if t[i+h]-t[i]==h*step.
This makes the RED 2025-03-06 hole (and any gap) drop affected completions/outcomes, never fabricated.
"""
import sys, json, os, glob, zipfile
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase9')
import common as C
import worker_15m as W15
import numpy as np
from datetime import datetime, timezone

OUTDIR = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns'
OLD_DATA = '/home/hatch/workspace/gate-scanner/research/data'
NEW_DATA = '/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/data'
COINS_124 = ['1INCH', 'AAVE', 'ALGO', 'AR', 'ARB', 'ATM', 'AXS', 'BAT', 'BNB', 'BONK', 'BTC', 'CAKE', 'CHZ', 'COMP', 'CRV', 'DASH', 'DCR', 'DODO', 'DUSK', 'ENJ', 'ENS', 'ETH', 'FET', 'FIL', 'FLOKI', 'GMX', 'GNO', 'GRT', 'HOT', 'ICP', 'IMX', 'INJ', 'JST', 'JUP', 'LINK', 'LPT', 'LUNC', 'MANA', 'NEO', 'OP', 'PENDLE', 'PEPE', 'POLYX', 'PORTAL', 'PYTH', 'QNT', 'RIF', 'RSR', 'SAND', 'SFP', 'SHIB', 'SNX', 'SOL', 'STRK', 'SUI', 'SUN', 'SUSHI', 'SYN', 'THETA', 'TRX', 'TWT', 'UNI', 'VET', 'WIN', 'WLD', 'XVS', 'ZEC', 'ZRX', 'XRP', 'DOGE', 'ADA', 'XLM', 'BCH', 'NEAR', 'LTC', 'AVAX', 'HBAR', 'DOT', 'ETC', 'RAY', 'ATOM', 'NEXO', 'STX', 'APT', 'PROM', 'REQ', 'OG', 'AVA', 'BNT', 'CVX', 'ASR', 'BTTC', 'YFI', 'MAGIC', 'DIA', 'ZEN', 'BEAMX', 'XVG', 'GALA', 'APE', 'MAV', 'AMP', 'JASMY', 'ID', 'GTC', 'GMT', 'C98', 'ONE', 'AXL', 'TLM', 'LDO', 'ANKR', 'SLP', 'CVC', 'SUPER', 'XEC', 'CFX', 'IOTA', 'XTZ', 'RUNE', 'GLM', 'SEI', 'JTO', 'TIA']
COINS_76 = ['DEXE', 'NMR', 'EGLD', 'ARKM', 'QTUM', 'DYDX', 'GAS', 'FTT', 'CELO', 'TFUEL', 'ACH', 'ORDI', 'MINA', 'KSM', 'EDU', 'DGB', 'XNO', 'ADX', 'PHA', 'STEEM', 'QKC', 'PUNDIX', 'ONG', 'ARK', 'KNC', 'T', 'ONT', 'MTL', 'TRB', 'PEOPLE', 'ARPA', 'POWR', 'PORTO', 'MBL', 'LAZIO', 'ALPINE', 'HIVE', 'LUNA', 'BAND', 'MEME', 'JOE', 'ZIL', 'TKO', 'ILV', 'XAI', 'ALT', 'BLUR', 'WOO', 'ALICE', 'AI', 'OGN', 'QI', 'AUDIO', 'SPELL', 'CYBER', 'SKL', 'RLC', 'COTI', 'UMA', 'DYM', 'ASTR', 'API3', 'MOVR', 'CELR', 'RAD', 'MANTA', 'GLMR', 'ACE', 'SC', 'BEL', 'FLUX', 'IOTX', 'LSK', '1000SATS', 'CTSI', 'FLOW']
COINS_124_SET = set(COINS_124)
EPS = 1e-12
START_MS = int(datetime(2024, 3, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_MS = int(datetime(2026, 11, 28, tzinfo=timezone.utc).timestamp() * 1000)

PAT60 = W15.PATTERNS  # (id, name, class, adapted)
PAT40 = [
    ("C01","Breakaway (bullish)","BULL",True),("C02","Breakaway (bearish)","BEAR",True),
    ("C03","Ladder Top","BEAR",False),("C04","Unique Three River Bottom","BULL",False),
    ("C05","Three Stars in the South","BULL",False),("C06","Three Stars in the North","BEAR",False),
    ("C07","On-Neck Pattern","CONT-BEAR",False),("C08","In-Neck Pattern","CONT-BEAR",False),
    ("C09","Bullish Harami Cross","BULL",False),("C10","Bearish Harami Cross","BEAR",False),
    ("C11","Long-Legged Doji","NEUT",False),("C12","Rickshaw Man","NEUT",False),
    ("C13","Dumpling Top","BEAR",True),("C14","Frypan Bottom","BULL",True),
    ("C15","Matching Low","BULL",False),("C16","Matching High","BEAR",False),
    ("C17","Opening White Marubozu","BULL",False),("C18","Closing White Marubozu","BULL",False),
    ("C19","Opening Black Marubozu","BEAR",False),("C20","Closing Black Marubozu","BEAR",False),
    ("C21","Upside Gap Three Methods","CONT-BULL",True),("C22","Downside Gap Three Methods","CONT-BEAR",True),
    ("C23","Bullish Tri-Star","BULL",False),("C24","Bearish Tri-Star","BEAR",False),
    ("C25","Bullish Side-by-Side White Lines","CONT-BULL",True),("C26","Bearish Side-by-Side White Lines","CONT-BEAR",True),
    ("C27","Two Black Gapping Candles","CONT-BEAR",True),("C28","Bearish Meeting Lines","BEAR",False),
    ("C29","High-Wave Candle","NEUT",False),("C30","Long White Line","BULL",False),
    ("C31","Long Black Line","BEAR",False),("C32","Three Identical Crows","BEAR",False),
    ("C33","White Hammer","BULL",False),("C34","Black Hammer","BULL",False),
    ("C35","White Inverted Hammer","BULL",False),("C36","Black Shooting Star","BEAR",False),
    ("C37","Bullish Engulfing — Long","BULL",False),("C38","Bearish Engulfing — Long","BEAR",False),
    ("C39","Piercing Line — Deep","BULL",False),("C40","Dark Cloud Cover — Deep","BEAR",False),
]
PATTERNS = PAT60 + PAT40
PCLASS = {p[0]: p[2] for p in PATTERNS}
PNAME = {p[0]: p[1] for p in PATTERNS}
PADAPT = {p[0]: p[3] for p in PATTERNS}
GAP_ADAPTED = {"B09","B12","S06","S10","S11","S17","A09","A10","A12","A19","A20","A21",
               "C01","C02","C13","C14","C21","C22","C25","C26","C27"}

def detect40(O, H, L, Cc, idx):
    n = len(Cc)
    B = np.abs(Cc - O); R = H - L
    U = H - np.maximum(O, Cc); W = np.minimum(O, Cc) - L
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw[:-1], axis=1)
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2 * med20[20:]
    SMALL = (B <= R / 3.0)
    DOJI = (B <= 0.10 * R) & (R > 0)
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
    d["C01"] = DOWN & lg4 & bear(c4,o4) & bear(c3,o3) & (c3 < c4) & (l3 < l4) \
        & bear(c2,o2) & sm2 & (c2 < c3) & bull(c1,o1) & lg0 & bull(c0,o0) & (c0 > (o4+c4)/2)
    d["C02"] = UP & lg4 & bull(c4,o4) & bull(c3,o3) & (c3 > c4) & (h3 > h4) \
        & bull(c2,o2) & sm2 & (c2 > c3) & bear(c1,o1) & lg0 & bear(c0,o0) & (c0 < (o4+c4)/2)
    d["C03"] = UP & lg4 & bull(c4,o4) & lg3 & bull(c3,o3) & lg2 & bull(c2,o2) \
        & sm1 & lg0 & bear(c0,o0)
    d["C04"] = DOWN & lg2 & bear(c2,o2) & bear(c1,o1) & (l1 < l2) & (w1 >= b1) \
        & sm0 & bull(c0,o0) & (c0 > c1) & (l0 >= l1)
    d["C05"] = DOWN & lg2 & bear(c2,o2) & bear(c1,o1) & (l1 < l2) \
        & (o1 >= l2) & (c1 >= l2) & (h1 <= h2) \
        & bear(c0,o0) & sm0 & (l0 > l1) & (o0 >= l1) & (c0 >= l1) & (o0 <= h1) & (c0 <= h1)
    d["C06"] = UP & lg2 & bull(c2,o2) & bull(c1,o1) & (h1 > h2) \
        & (o1 <= h2) & (c1 <= h2) & (l1 >= l2) \
        & bull(c0,o0) & sm0 & (h0 < h1) & (o0 <= h1) & (c0 <= h1) & (o0 >= l1) & (c0 >= l1)
    d["C07"] = DOWN & lg1 & bear(c1,o1) & sm0 & bull(c0,o0) & (np.abs(c0-l1) <= 0.1*r1) & (r1 > 0)
    d["C08"] = DOWN & lg1 & bear(c1,o1) & sm0 & bull(c0,o0) & (c0 > c1) & (c0 <= c1 + 0.25*b1)
    d["C09"] = DOWN & lg1 & bear(c1,o1) & dj0 & (np.minimum(o0,c0) >= c1) & (np.maximum(o0,c0) <= o1)
    d["C10"] = UP & lg1 & bull(c1,o1) & dj0 & (np.minimum(o0,c0) >= o1) & (np.maximum(o0,c0) <= c1)
    d["C11"] = dj0 & (u0 >= 0.4*r0) & (w0 >= 0.4*r0) & (r0 > 0)
    d["C12"] = dj0 & (u0 >= 0.35*r0) & (w0 >= 0.35*r0) \
        & (np.abs((o0+c0)/2 - (h0+l0)/2) <= 0.1*r0) & (r0 > 0)
    mid3_close = np.stack([c3, c2, c1])
    cl_spread = mid3_close.max(axis=0) - mid3_close.min(axis=0)
    d["C13"] = UP & lg4 & bull(c4,o4) & sm3 & sm2 & sm1 & (cl_spread <= 0.4*r4) & (r4 > 0) \
        & (h2 >= h3) & (h2 >= h1) & lg0 & bear(c0,o0) & (c0 < np.minimum(np.minimum(c3,c2),c1))
    d["C14"] = DOWN & lg4 & bear(c4,o4) & sm3 & sm2 & sm1 & (cl_spread <= 0.4*r4) & (r4 > 0) \
        & (l2 <= l3) & (l2 <= l1) & lg0 & bull(c0,o0) & (c0 > np.maximum(np.maximum(c3,c2),c1))
    d["C15"] = DOWN & bear(c1,o1) & bear(c0,o0) & (np.abs(c0-c1) <= 0.1*b1) & (b1 > 0) & (l0 <= l1)
    d["C16"] = UP & bull(c1,o1) & bull(c0,o0) & (np.abs(c0-c1) <= 0.1*b1) & (b1 > 0) & (h0 >= h1)
    d["C17"] = bull(c0,o0) & (b0 >= 0.9*r0) & (r0 > 0) & ((o0-l0) <= 0.05*r0) & ((h0-c0) >= 0.05*r0)
    d["C18"] = bull(c0,o0) & (b0 >= 0.9*r0) & (r0 > 0) & ((h0-c0) <= 0.05*r0) & ((o0-l0) >= 0.05*r0)
    d["C19"] = bear(c0,o0) & (b0 >= 0.9*r0) & (r0 > 0) & ((h0-o0) <= 0.05*r0) & ((c0-l0) >= 0.05*r0)
    d["C20"] = bear(c0,o0) & (b0 >= 0.9*r0) & (r0 > 0) & ((c0-l0) <= 0.05*r0) & ((h0-o0) >= 0.05*r0)
    d["C21"] = UP & lg2 & bull(c2,o2) & lg1 & bull(c1,o1) & (c1 > h2) \
        & bear(c0,o0) & (o0 >= o1) & (o0 <= c1) & (c0 >= o2) & (c0 <= c2)
    d["C22"] = DOWN & lg2 & bear(c2,o2) & lg1 & bear(c1,o1) & (c1 < l2) \
        & bull(c0,o0) & (o0 <= o1) & (o0 >= c1) & (c0 <= o2) & (c0 >= c2)
    d["C23"] = DOWN & dj2 & dj1 & dj0 & (l1 < l2) & (l1 < l0)
    d["C24"] = UP & dj2 & dj1 & dj0 & (h1 > h2) & (h1 > h0)
    d["C25"] = UP & lg2 & bull(c2,o2) & lg1 & bull(c1,o1) & (c1 > h2) \
        & bull(c0,o0) & (np.abs(c0-c1) <= 0.25*r1) & (l0 >= l1 - 0.1*r1) & (r1 > 0)
    d["C26"] = DOWN & lg2 & bear(c2,o2) & bull(c1,o1) & (c1 < l2) \
        & bull(c0,o0) & (np.abs(c0-c1) <= 0.25*r1) & (h0 <= h1 + 0.1*r1) & (r1 > 0)
    d["C27"] = DOWN & lg2 & bear(c2,o2) & bear(c1,o1) & (c1 < l2) \
        & bear(c0,o0) & (c0 < c1) & (l0 < l1)
    d["C28"] = UP & lg1 & bull(c1,o1) & lg0 & bear(c0,o0) & (np.abs(c0-c1) <= 0.1*b1) & (b1 > 0)
    d["C29"] = sm0 & (u0 >= 2*np.maximum(b0,EPS)) & (w0 >= 2*np.maximum(b0,EPS)) & (r0 > 0)
    d["C30"] = lg0 & bull(c0,o0)
    d["C31"] = lg0 & bear(c0,o0)
    d["C32"] = UP & bear(c2,o2) & bear(c1,o1) & bear(c0,o0) & lg2 & lg1 & lg0 \
        & (np.abs(o1-c2) <= 0.1*b2) & (np.abs(o0-c1) <= 0.1*b1) & (b2 > 0) & (b1 > 0) \
        & ((c2-l2) <= 0.1*r2) & ((c1-l1) <= 0.1*r1) & ((c0-l0) <= 0.1*r0) \
        & (r2 > 0) & (r1 > 0) & (r0 > 0) & (c1 < c2) & (c0 < c1)
    d["C33"] = DOWN & sm0 & (w0 >= 2*np.maximum(b0,EPS)) & (u0 <= b0) & (r0 > 0) & bull(c0,o0)
    d["C34"] = DOWN & sm0 & (w0 >= 2*np.maximum(b0,EPS)) & (u0 <= b0) & (r0 > 0) & bear(c0,o0)
    d["C35"] = DOWN & sm0 & (u0 >= 2*np.maximum(b0,EPS)) & (w0 <= b0) & (r0 > 0) & bull(c0,o0)
    d["C36"] = UP & sm0 & (u0 >= 2*np.maximum(b0,EPS)) & (w0 <= b0) & (r0 > 0) & bear(c0,o0)
    # C37/C38: B01/S01 verbatim (v2 <=/>=) PLUS LONG(i)
    d["C37"] = bear(c1,o1) & bull(c0,o0) & (o0 <= c1) & (c0 > o1) & lg0
    d["C38"] = bull(c1,o1) & bear(c0,o0) & (o0 >= c1) & (c0 < o1) & lg0
    d["C39"] = DOWN & lg1 & bear(c1,o1) & bull(c0,o0) & (c0 > c1 + 0.75*b1)
    d["C40"] = UP & lg1 & bull(c1,o1) & bear(c0,o0) & (h0 > h1) & (c0 < o1 + 0.25*b1)
    return d

def load_klines_dir(base, coin, tf_suffix):
    """Binance-vision monthly klines -> (t_ms, o,h,l,c,v), sorted, deduped.
    Same normalisation as phase7/common.load_klines (us stamps >=1e14 -> ms);
    only the base dir is parameterised (old 124 vs new 76 live in different dirs)."""
    rows = {}
    d = os.path.join(base, f"{coin.lower()}_klines{tf_suffix}")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p = line.decode().strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10 ** 14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[5]))
    ts = np.array(sorted(rows), dtype=np.int64)
    arr = np.array([rows[t] for t in ts], dtype=np.float64)
    return ts, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]

def load_coin(coin, tf_suffix, step_ms):
    base = OLD_DATA if coin in COINS_124_SET else NEW_DATA
    t, O, H, L, Cc, V = load_klines_dir(base, coin, tf_suffix)
    m = (t >= START_MS) & (t < END_MS)
    return t[m], O[m], H[m], L[m], Cc[m]

def outcomes(Cc, t, occ, step_ms, h):
    """occ: completion indices. Returns (sgn array time-ordered, oi indices)."""
    within = occ + h < len(Cc)
    oi = occ[within]
    contig = (t[oi + h] - t[oi] == h * step_ms)
    oi = oi[contig]
    return np.sign(Cc[oi + h] - Cc[oi]), oi

def cell_from(n, s4, s1, cls, base4=None, base1=None):
    """Existing schema fields are UNCHANGED (pos_*/up_*/down_* are None when n<100).
    ADDED (always populated, any n): raw direction counts so the downstream
    a-i aggregator can use small-n cells and compute Wilson CIs:
      positives_4bar/1bar = count in the pattern's direction (None for NEUT),
      up/down_count_4bar/1bar = raw up/down counts, base_4bar/1bar = the
      direction-appropriate base rate (fraction), pos/base_pct_* = 0-100 scale.
    base4/base1 passed by the caller: pooled base for global cells, the
    coin's own base for per-coin cells."""
    def rate(sgn, want_up):
        den = int((sgn != 0).sum())
        if n < 100 or den == 0:
            return None
        return float(((sgn == 1).sum()) / den) if want_up else float(((sgn == -1).sum()) / den)
    if cls == "NEUT":
        pos4 = pos1 = None
        positives4 = positives1 = None
    elif cls in ("BULL", "CONT-BULL"):
        pos4, pos1 = rate(s4, True), rate(s1, True)
        positives4, positives1 = int((s4 == 1).sum()), int((s1 == 1).sum())
    else:
        pos4, pos1 = rate(s4, False), rate(s1, False)
        positives4, positives1 = int((s4 == -1).sum()), int((s1 == -1).sum())
    return {"n": int(n), "n_4bar": int(len(s4)), "pos_4bar": pos4, "ties_4bar": int((s4 == 0).sum()),
            "n_1bar": int(len(s1)), "pos_1bar": pos1, "ties_1bar": int((s1 == 0).sum()),
            "split_4bar": None,
            "up_4bar": rate(s4, True), "down_4bar": rate(s4, False),
            "up_1bar": rate(s1, True), "down_1bar": rate(s1, False),
            "up_count_4bar": int((s4 == 1).sum()), "down_count_4bar": int((s4 == -1).sum()),
            "up_count_1bar": int((s1 == 1).sum()), "down_count_1bar": int((s1 == -1).sum()),
            "positives_4bar": positives4, "positives_1bar": positives1,
            "base_4bar": base4, "base_1bar": base1,
            "pos_pct_4bar": (pos4 * 100.0 if pos4 is not None else None),
            "pos_pct_1bar": (pos1 * 100.0 if pos1 is not None else None),
            "base_pct_4bar": (base4 * 100.0 if base4 is not None else None),
            "base_pct_1bar": (base1 * 100.0 if base1 is not None else None)}

def run_tf(tf_label, tf_suffix, step_ms, coins):
    print(f"=== {tf_label} ===", flush=True)
    bars, mism, litgap, bases, gap_locs = {}, {}, {}, {}, {}
    # global aggregates per pattern: counts
    gagg = {pid: {"n": 0, "up4": 0, "dn4": 0, "tie4": 0, "n4": 0,
                  "up1": 0, "dn1": 0, "tie1": 0, "n1": 0} for pid, _, _, _ in PATTERNS}
    gbase = {"up4": 0, "dn4": 0, "n4": 0, "up1": 0, "dn1": 0, "n1": 0}
    per_coin_cells = {pid: {} for pid, _, _, _ in PATTERNS}
    per_coin_n = {pid: {} for pid, _, _, _ in PATTERNS}
    strict_sep = {"B17": 0, "A17": 0}
    for coin in coins:
        t, O, H, L, Cc = load_coin(coin, tf_suffix, step_ms)
        N = len(Cc)
        bars[coin] = N
        if N == 0:
            print(f"{coin}: NO BARS", flush=True)
            continue
        mism[coin] = int((O[1:] != Cc[:-1]).sum())
        litgap[coin] = int(((O[1:] > H[:-1]) | (O[1:] < L[:-1])).sum())
        gaps = np.where(np.diff(t) != step_ms)[0]
        if len(gaps):
            gap_locs[coin] = [(int(t[g]), int(t[g+1])) for g in gaps]
        # base rates (all bars with contiguous outcome)
        for h, k in ((4, "4"), (1, "1")):
            ok = (t[h:] - t[:-h] == h * step_ms)
            d = Cc[h:][ok] - Cc[:-h][ok]
            s = np.sign(d)
            gbase[f"up{k}"] += int((s == 1).sum()); gbase[f"dn{k}"] += int((s == -1).sum())
            gbase[f"n{k}"] += int(len(s))
            bases.setdefault(coin, {})[f"up_{k}bar"] = float(((s == 1).sum()) / max(1, int((s != 0).sum()))) if (s != 0).any() else None
            bases[coin][f"n_{k}bar"] = int(len(s))
        idx = np.arange(24, N)
        valid = (t[idx] - t[idx - 20] == 20 * step_ms)
        idxv = idx[valid]
        det60 = W15.detect(O, H, L, Cc, idxv)
        det40 = detect40(O, H, L, Cc, idxv)
        det = {**det60, **det40}
        strict_sep["B17"] += int(det60["__B17_strict"].sum())
        strict_sep["A17"] += int(det60["__A17_strict"].sum())
        for pid, _, cls, _ in PATTERNS:
            occ = idxv[det[pid]]
            s4, _ = outcomes(Cc, t, occ, step_ms, 4)
            s1, _ = outcomes(Cc, t, occ, step_ms, 1)
            _b4u = bases[coin]["up_4bar"]; _b1u = bases[coin]["up_1bar"]
            if cls in ("BULL", "CONT-BULL", "NEUT"):
                _b4, _b1 = _b4u, _b1u
            else:
                _b4 = (1.0 - _b4u) if _b4u is not None else None
                _b1 = (1.0 - _b1u) if _b1u is not None else None
            per_coin_cells[pid][coin] = cell_from(len(occ), s4, s1, cls, _b4, _b1)
            per_coin_n[pid][coin] = int(len(occ))
            g = gagg[pid]
            g["n"] += int(len(occ))
            g["up4"] += int((s4 == 1).sum()); g["dn4"] += int((s4 == -1).sum())
            g["tie4"] += int((s4 == 0).sum()); g["n4"] += int(len(s4))
            g["up1"] += int((s1 == 1).sum()); g["dn1"] += int((s1 == -1).sum())
            g["tie1"] += int((s1 == 0).sum()); g["n1"] += int(len(s1))
        print(f"{coin}: bars={N} mism={mism[coin]} litgap={litgap[coin]} gaps={len(gaps)}", flush=True)
    gbu4 = gbase["up4"] / max(1, gbase["up4"] + gbase["dn4"])
    gbu1 = gbase["up1"] / max(1, gbase["up1"] + gbase["dn1"])
    # global cells + split-sample trigger list
    patterns = {}
    qualifiers = []
    for pid, name, cls, ad in PATTERNS:
        g = gagg[pid]
        s4 = np.array([1]*g["up4"] + [-1]*g["dn4"] + [0]*g["tie4"], dtype=float)
        s1 = np.array([1]*g["up1"] + [-1]*g["dn1"] + [0]*g["tie1"], dtype=float)
        if cls in ("BULL", "CONT-BULL", "NEUT"):
            _gb4, _gb1 = gbu4, gbu1
        else:
            _gb4, _gb1 = 1.0 - gbu4, 1.0 - gbu1
        cell = cell_from(g["n"], s4, s1, cls, _gb4, _gb1)
        # split trigger (primary 4-bar)
        base = gbu4 if cls in ("BULL", "CONT-BULL") else (1 - gbu4)
        if cls != "NEUT" and g["n"] >= 100 and cell["pos_4bar"] is not None and cell["pos_4bar"] - base >= 0.05:
            qualifiers.append(pid)
        # top coin
        top_coin = max(per_coin_n[pid], key=lambda c: per_coin_n[pid][c])
        keep = {}
        for c in ("BTC", "ETH", "BNB"):
            keep[c] = per_coin_cells[pid].get(c, {"n": 0})
        keep[top_coin] = per_coin_cells[pid][top_coin]
        gap_n = None
        if pid in GAP_ADAPTED:
            gap_n = int(sum(mism.values()))
        notes = ""
        if ad is True:
            notes = "ADAPTED crypto definition (gap leg dropped); strict_gap_n is the pooled open!=prev-close mismatch count, strict_gap_literal_n the literal gap count."
        elif ad == "PROXY":
            notes = "ADAPTED PROXY (not the textbook pattern); strict_gap_n as above."
        if pid in ("B17", "A17"):
            notes += " Strict version (prior candle DOJI) count in strict_separating_lines_n; same-open leg vacuous in crypto."
        patterns[pid] = {"name": name, "class": cls, "adapted": bool(ad),
                         "global": cell, "per_coin": keep,
                         "top_coin": top_coin, "top_coin_n": per_coin_n[pid][top_coin],
                         "strict_gap_n": gap_n,
                         "strict_gap_literal_n": int(sum(litgap.values())) if pid in GAP_ADAPTED else None,
                         "strict_separating_lines_n": strict_sep.get(pid) if pid in ("B17", "A17") else None,
                         "notes": notes}
    # pass 2: split-sample for qualifiers — ONE extra pass over coins, collecting
    # time-ordered signs for all qualifiers at once (not one full pass per pattern).
    if qualifiers:
        qdata = {pid: ([], []) for pid in qualifiers}
        for coin in coins:
            t, O, H, L, Cc = load_coin(coin, tf_suffix, step_ms)
            N = len(Cc)
            if N < 25:
                continue
            idx = np.arange(24, N)
            valid = (t[idx] - t[idx - 20] == 20 * step_ms)
            idxv = idx[valid]
            det = {**W15.detect(O, H, L, Cc, idxv), **detect40(O, H, L, Cc, idxv)}
            for pid in qualifiers:
                occ = idxv[det[pid]]
                s4, oi = outcomes(Cc, t, occ, step_ms, 4)
                qdata[pid][0].append(t[oi]); qdata[pid][1].append(s4)
        print(f"split pass done for {len(qualifiers)} qualifiers", flush=True)
        for pid in qualifiers:
            cls = PCLASS[pid]
            tt = np.concatenate(qdata[pid][0]); ss = np.concatenate(qdata[pid][1])
            ss = ss[np.argsort(tt, kind="stable")]
            k = int(len(ss) * 0.7)
            def pick(part):
                den = int((part != 0).sum())
                if den == 0:
                    return None
                return float(((part == 1).sum()) / den) if cls in ("BULL", "CONT-BULL") else float(((part == -1).sum()) / den)
            patterns[pid]["global"]["split_4bar"] = {"first70": pick(ss[:k]), "last30": pick(ss[k:])}
            print(f"split {pid}: {patterns[pid]['global']['split_4bar']}", flush=True)
    out = {"timeframe": tf_label, "window": ["2024-03-01", "2026-11-27"],
           "coins": coins, "bars_per_coin": bars,
           "universe": {"n_old_full_124": 124, "n_new_76": 76, "n_total": 200,
                        "old_data_dir": OLD_DATA, "new_data_dir": NEW_DATA,
                        "cross_check_vs_selection_s1": "task 124 == selection recount-200.json full list, exact match, 0 discrepancies; task 76 == fullwindow-76.json selected, exact match, 0 discrepancies; overlap 0",
                        "note": "Full-coverage only: every coin first 15m bar 2024-03-01 00:00 UTC, last 2026-11-27 23:45 UTC (verified pre-run). RED (partial, source hole 2025-03-06) NOT in universe."},
           "open_eq_prev_close_mismatches": mism,
           "open_eq_prev_close_mismatches_total": int(sum(mism.values())),
           "strict_gap_literal_total": int(sum(litgap.values())),
           "strict_gap_literal_per_coin": litgap,
           "time_gaps": gap_locs,
           "base_rates": {"global": {"up_4bar": gbu4, "up_1bar": gbu1,
                                      "n_4bar": gbase["n4"], "n_1bar": gbase["n1"]},
                          "per_coin": bases},
           "patterns": patterns}
    with open(os.path.join(OUTDIR, f"results_{tf_label}.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"WROTE results_{tf_label}.json  qualifiers={qualifiers}", flush=True)
    return out

def main():
    recount = json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/work/recount-200.json'))
    assert set(COINS_124) == set(recount["full"]), "124 mismatch vs selection §1 recount"
    sel76 = [x["symbol"] for x in json.load(open('/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/selection/fullwindow-76.json'))["selected"]]
    assert set(COINS_76) == set(sel76), "76 mismatch vs fullwindow-76.json"
    coins = COINS_124 + COINS_76
    assert len(coins) == 200 and len(set(coins)) == 200, (len(coins), len(set(coins)))
    assert not (set(COINS_124) & set(COINS_76))
    print("universe OK: 124+76=200, cross-check vs selection §1 exact, 0 discrepancies", flush=True)
    run_tf("15m", "15", 900_000, coins)
    run_tf("1h", "1h", 3_600_000, coins)

if __name__ == "__main__":
    main()
