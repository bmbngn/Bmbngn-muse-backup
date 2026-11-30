#!/usr/bin/env python3
"""Phase 7b Wave 1 — filter the five Phase 7 event lists to check-time events only.

Check times (WIB 00/03/06/09/12/15/18/21 = UTC 17/20/23/02/05/08/11/14):
an event qualifies iff its ts has minute == 0, second == 0 and its UTC
hour is in CHECK_HOURS_UTC. Input rows are copied verbatim (no field is
touched); output preserves the input's chronological sort.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import CHECK_HOURS_UTC, is_check_time, parse_ts

SRC = "/home/hatch/workspace/gate-scanner/research/phase7"
HERE = os.path.dirname(os.path.abspath(__file__))
STRATS = ("scanner", "t11", "t13", "t17", "h29")

for strat in STRATS:
    src = os.path.join(SRC, f"events_{strat}.jsonl")
    dst = os.path.join(HERE, f"events_{strat}.jsonl")
    n_in = n_out = 0
    first = last = None
    with open(src) as fh, open(dst, "w") as out:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            n_in += 1
            e = json.loads(line)
            dt = parse_ts(e["ts"])
            assert dt.minute % 15 == 0 and dt.second == 0, \
                f"non-15m-boundary ts in source: {e['ts']}"
            if not is_check_time(dt):
                continue
            out.write(line + "\n")
            n_out += 1
            first = first or e["ts"]
            last = e["ts"]
    print(f"{strat}: {n_in} -> {n_out} kept "
          f"({n_out / n_in * 100:.2f}%), span {first} .. {last}")
    assert n_out > 0
print("done")
