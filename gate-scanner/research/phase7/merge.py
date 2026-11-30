#!/usr/bin/env python3
"""Merge per-coin event lists into events_scanner.jsonl (sorted by ts, coin)
and print the final counts. Schema is exactly the task's 9 fields."""
import glob, json, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "events_*.jsonl"))):
    coin = os.path.basename(f)[len("events_"):-len(".jsonl")]
    if coin in ("t11", "t13", "t17", "h29"):  # sibling workers' files
        continue
    with open(f) as fh:
        for line in fh:
            r = json.loads(line)
            assert set(r) == {"ts", "coin", "side", "entry", "sl", "tp1",
                              "tp2", "tp3", "lev"}, r
            assert r["coin"] == coin and r["lev"] == 20
            rows.append(r)
rows.sort(key=lambda r: (r["ts"], r["coin"]))
with open(os.path.join(HERE, "events_scanner.jsonl"), "w") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
per_coin = Counter(r["coin"] for r in rows)
per_side = Counter(r["side"] for r in rows)
print("total events:", len(rows))
print("per coin:", dict(sorted(per_coin.items())))
print("per side:", dict(per_side))
print("first ts:", rows[0]["ts"], "last ts:", rows[-1]["ts"])
print("ts range ok:", rows[0]["ts"] > "2025-07-01T00:00:00Z"
      and rows[-1]["ts"] <= "2026-11-25T00:00:00Z")
# schema/type spot checks
bad = [r for r in rows if not all(isinstance(r[k], float) for k in
                                  ("entry", "sl", "tp1", "tp2", "tp3"))]
print("non-float price fields:", len(bad))
# SL/TP side sanity on every event
wrong = 0
for r in rows:
    if r["side"] == "LONG":
        if not (r["sl"] < r["entry"] < r["tp1"] < r["tp2"] <= r["tp3"]):
            wrong += 1
    else:
        if not (r["sl"] > r["entry"] > r["tp1"] > r["tp2"] >= r["tp3"]):
            wrong += 1
print("events with SL/TP ladder on the wrong side:", wrong)
