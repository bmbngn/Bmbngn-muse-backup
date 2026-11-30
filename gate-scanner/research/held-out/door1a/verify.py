#!/usr/bin/env python3
"""Door 1a verification: bar counts, coverage, continuity per coin per timeframe.
Same conventions as download-76 verification: timestamps /1000 when >=1e14,
sorted, deduped on open_time; expected steps 15m/1h/4h; gaps = missing steps
inside [first, last]."""
import os, json, zipfile, glob, io
import numpy as np
import pandas as pd
from datetime import datetime, timezone

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1a")
COINS = ["ZRO", "RAY", "NEXO", "STX", "APT", "TIA", "SEI", "XTZ", "LDO", "JTO",
         "RUNE", "CFX", "IOTA", "JASMY", "WIF", "SUPER", "CVX", "DEXE", "XEC",
         "GLM", "PROM", "NMR", "ZEN", "IO", "GALA"]
TF = {"15": 15 * 60 * 1000, "1h": 3600 * 1000, "4h": 4 * 3600 * 1000}
EXP = {"15": 78336, "1h": 19584, "4h": 4896}  # full Sep 2024 - 25 Nov 2026 window

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

def load(coin, suffix):
    d = os.path.join(DATA, f"{coin.lower()}_klines{suffix}")
    frames = []
    nfiles = 0
    for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
        nfiles += 1
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if name.endswith(".csv"):
                    frames.append(pd.read_csv(io.BytesIO(zf.read(name)), header=None, usecols=[0]))
    t = pd.concat(frames, ignore_index=True).iloc[:, 0].to_numpy(np.float64)
    t = np.where(t >= 1e14, t / 1000.0, t).astype(np.int64)
    t = np.sort(t)
    uniq, counts = np.unique(t, return_counts=True)
    return uniq, int((counts > 1).sum()), nfiles

report = {"coins": {}, "totals": {}}
tot_bars = 0
for coin in COINS:
    report["coins"][coin] = {}
    for suffix, step in TF.items():
        t, ndup, nfiles = load(coin, suffix)
        gaps = []
        if len(t) > 1:
            diffs = np.diff(t)
            bad = np.where(diffs != step)[0]
            for i in bad:
                gaps.append({"after": dt(int(t[i])), "step_ms": int(diffs[i]),
                             "missing_bars": int(diffs[i] // step - 1)})
        rec = {"files": nfiles, "bars": int(len(t)), "expected_full_window": EXP[suffix],
               "first": dt(int(t[0])) if len(t) else None,
               "last": dt(int(t[-1])) if len(t) else None,
               "duplicate_open_times": ndup, "gaps_in_coverage": gaps}
        report["coins"][coin][suffix] = rec
        tot_bars += len(t)
        print(f"{coin} {suffix}: {len(t)} bars (exp {EXP[suffix]}), {rec['first']} -> {rec['last']}, dups={ndup}, gaps={len(gaps)}", flush=True)
report["totals"] = {"bars": tot_bars,
                    "expected_if_all_full": sum(EXP.values()) * len(COINS)}
with open(os.path.join(OUT, "verify.json"), "w") as f:
    json.dump(report, f, indent=2)
print("TOTAL bars:", tot_bars, "expected if all full:", report["totals"]["expected_if_all_full"])
