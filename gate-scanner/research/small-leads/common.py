"""Shared helpers for small-leads track B (2026-11-27).

Loader copies the exact zip-reading logic of combo_lib / channel_test so
bar indices align with the earlier batches. All prices float64; series are
small (<= ~80k bars/coin), one coin loaded at a time where possible.
"""
import glob, io, csv, zipfile, math, os
import numpy as np

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
COINS6 = ["btc", "eth", "bnb", "pepe", "sol", "link"]
SYM = {"btc": "BTCUSDT", "eth": "ETHUSDT", "bnb": "BNBUSDT",
       "pepe": "PEPEUSDT", "sol": "SOLUSDT", "link": "LINKUSDT"}
FEE_RT = 0.0015  # 0.15% round-trip, harness rule


def load(coin, tf, start=None):
    """tf '15m'/'1h'/'4h'. Returns (T seconds epoch, O, H, L, C, V) sorted,
    deduped by timestamp. start: datetime (UTC) or None (load all)."""
    from datetime import datetime, timezone
    suffix = {"15m": "15", "1h": "1h", "4h": "4h"}[tf]
    pat = f"{DATA}/{coin}_klines{suffix}/*.zip"
    rows = []
    for fn in sorted(glob.glob(pat)):
        z = zipfile.ZipFile(fn)
        for rec in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if len(rec) < 8 or not rec[0].isdigit():
                continue
            ts = int(rec[0])
            ts = ts / 1000 if ts < 10 ** 14 else ts / 10 ** 6
            if start is not None and ts < start.timestamp():
                continue
            rows.append((ts, float(rec[1]), float(rec[2]), float(rec[3]),
                         float(rec[4]), float(rec[5])))
    rows.sort()
    arr = np.array(rows, dtype=np.float64)
    # dedupe by timestamp (keep first)
    _, idx = np.unique(arr[:, 0], return_index=True)
    arr = arr[np.sort(idx)]
    return arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4], arr[:, 5]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / den, (c + m) / den)


def z_two_prop(k1, n1, k2, n2):
    """Two-proportion z-test (two-sided). Returns (z, p)."""
    if n1 == 0 or n2 == 0:
        return (float("nan"), float("nan"))
    p1, p2 = k1 / n1, k2 / n2
    pp = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    if se == 0:
        return (0.0, 1.0)
    z = (p1 - p2) / se
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return (z, p)


def atr14(h, l, c):
    prev_c = np.empty_like(c)
    prev_c[0] = c[0]
    prev_c[1:] = c[:-1]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    out = np.full_like(tr, np.nan)
    cs = np.concatenate([[0.0], np.cumsum(tr)])
    n = 14
    out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out
