#!/usr/bin/env python3
"""Draw the 150 new confidence-sweep points (seed 20261127).

Draw rule mirrors replay.py: coin first, then idx in [1000, n-25] per
coin, where n is the coin's actually-loaded 1h candle count. Draws
continue until 150 pairs are collected that (a) do not duplicate any
of the first 50 points in replay_results.jsonl / points.json and
(b) do not duplicate each other. Writes sweep_points.json.
"""
import json
import os
import random
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import replay  # noqa: E402

SEED = 20261127
WIB = timezone(timedelta(hours=7))
N_NEW = 150


def main():
    data = {coin: replay.load_coin(coin) for coin in replay.COINS}
    n = {coin: len(data[coin]) for coin in replay.COINS}
    print(f"Loaded: {n}", flush=True)
    existing = set()
    for line in open(os.path.join(HERE, "replay_results.jsonl")):
        if line.strip():
            r = json.loads(line)
            existing.add((r["coin"], r["idx"]))
    print(f"Existing points to avoid: {len(existing)}", flush=True)
    rng = random.Random(SEED)
    seen = set(existing)
    pairs = []
    draws = 0
    while len(pairs) < N_NEW:
        coin = rng.choice(replay.COINS)
        idx = rng.randint(1000, n[coin] - 25)
        draws += 1
        if (coin, idx) in seen:
            continue
        seen.add((coin, idx))
        pairs.append((coin, idx))
    print(f"Drew {len(pairs)} unique new points in {draws} draws "
          f"({draws - len(pairs)} collisions/skips).", flush=True)
    from collections import Counter
    print("By coin:", dict(Counter(c for c, _ in pairs)), flush=True)
    out = {"seed": SEED,
           "points": [{"coin": c, "idx": i,
                       "ts_ms": data[c][i]["t"],
                       "ts_wib": datetime.fromtimestamp(
                           data[c][i]["t"] / 1000, tz=WIB).isoformat()}
                      for c, i in pairs]}
    with open(os.path.join(HERE, "sweep_points.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"Wrote {os.path.join(HERE, 'sweep_points.json')}", flush=True)


if __name__ == "__main__":
    main()
