#!/usr/bin/env python3
"""Shared loader for exit-fixes track: Binance-vision 1h klines as
float32 numpy arrays (t_ms int64, o/h/l/c float32). Chunked, low memory.
"""
import glob
import io
import os
import zipfile

import numpy as np

DATA = "/home/hatch/workspace/gate-scanner/research/data"
FILES = {"BTC": "btc_klines1h", "ETH": "eth_klines1h", "BNB": "bnb_klines1h",
         "PEPE": "pepe_klines1h", "SOL": "sol_klines1h", "LINK": "link_klines1h"}


def load_coin_np(coin):
    """Return (t_ms int64, o, h, l, c float32) sorted, deduped."""
    rows = {}
    for zpath in sorted(glob.glob(os.path.join(DATA, FILES[coin], "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                first = txt.readline()
                has_header = not first.split(",")[0].strip().lstrip("-").isdigit()
                lines = ([first] if not has_header else []) + txt.readlines()
                for line in lines:
                    p = line.strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10**14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]))
    ts = sorted(rows)
    t = np.array(ts, dtype=np.int64)
    arr = np.array([rows[x] for x in ts], dtype=np.float32)  # o,h,l,c
    return t, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3]
