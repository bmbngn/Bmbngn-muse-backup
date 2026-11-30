#!/usr/bin/env python3
"""Outcome simulator for scanner reads — confidence sweep, 2026-11-27.

Takes a scanner read (coin, idx, side, sl, tp1, tp2, tp3, price) and the
1h candles and simulates the hypothetical trade over the NEXT 24h of 1h
candles, using the scanner's exit logic. Works for ANY read, actionable
or not: the scanner computes SL/TP levels even for reads that fail the
Tier 1 bar, and the confidence sweep needs outcomes at every confidence
level, not only above the 68 bar.

Exit logic (identical to replay.evaluate(), the single source of truth —
this module imports it, it does not reimplement it):
  * 40% off at TP1, 35% at TP2, remaining 25% at TP3 if hit, else the
    remaining position closes at the 24h time-stop (close of candle
    idx+24).
  * If SL is hit first, the unbanked remainder closes at SL and the
    trade ends.
  * Touch checks use 1h candle highs/lows, in time order.
  * SAME-CANDLE RULE (stated once, applied consistently): within one
    1h candle the stop is checked FIRST — a candle whose range crosses
    both SL and TP1 counts as stopped out. This is the conservative
    rule: on 1h bars the intra-candle order is unknowable, so the
    adverse outcome wins the tie. (The task brief floated "SL first
    only if the adverse excursion is larger"; that rule needs an
    excursion comparison the 1h bars cannot settle either, so the
    simpler always-SL-first rule from replay.evaluate() is kept, and
    it is the rule already documented in the 2026-11-26 replay report.)
  * TP2 is only checked after TP1 has banked; TP3 only after TP1+TP2.
    A TP level can bank in the same candle as the previous TP (levels
    are checked in order within the candle, after the SL check).

Win = blended gross P&L > 0 (blended_pnl_pct from evaluate()). The net
figure (gross minus 0.15% round-trip fees) is recorded alongside and
reported as a sensitivity; the primary win rate uses gross, per the
task definition.

Usage:
  ~/workspace/gate-scanner/venv/bin/python simulate.py
    -> simulates the 50 existing reads in replay_results.jsonl and
       writes one line per read to outcomes_50.jsonl (same directory).

  from simulate import simulate_read
    -> simulate_read(read_dict, rows) returns the outcome dict, or
       None if the read has no usable levels.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import replay  # noqa: E402  (load_coin, evaluate, COINS)


def simulate_read(read, rows):
    """Simulate one read's hypothetical trade over rows[idx+1..idx+24].

    read: dict with keys coin, idx, side, sl, tp1, tp2, tp3, price.
    rows: the coin's full 1h candle list (dicts {t,o,h,l,c,v}).
    Returns the evaluate() outcome dict, or None if levels are missing.
    """
    if read.get("side") not in ("LONG", "SHORT"):
        return None
    if any(read.get(k) is None for k in ("sl", "tp1", "tp2", "tp3", "price")):
        return None
    setup = {"price": read["price"], "sl": read["sl"],
             "tp1": read["tp1"], "tp2": read["tp2"], "tp3": read["tp3"],
             "side": read["side"]}
    return replay.evaluate(setup, rows, read["idx"])


def main():
    results_path = os.path.join(HERE, "replay_results.jsonl")
    out_path = os.path.join(HERE, "outcomes_50.jsonl")
    reads = [json.loads(line) for line in open(results_path)
             if line.strip()]
    print(f"Simulating {len(reads)} existing reads ...", flush=True)
    data = {coin: replay.load_coin(coin) for coin in replay.COINS}
    wins = tp1s = dir_right = 0
    with open(out_path, "w") as fh:
        for r in reads:
            out = simulate_read(r, data[r["coin"]])
            if out is None:
                print(f"  SKIP point {r['point']} {r['coin']} "
                      f"{r['ts_wib'][:16]}: no usable levels", flush=True)
                continue
            rec = {"point": r["point"], "coin": r["coin"], "idx": r["idx"],
                   "ts_wib": r["ts_wib"], "confidence": r["confidence"],
                   "side": r["side"], "actionable": r["actionable"],
                   "outcome": out}
            fh.write(json.dumps(rec) + "\n")
            wins += out["win_gross"]
            tp1s += out["tp1_hit"]
            dir_right += out["direction_right"]
            print(f"  [{r['point']}/50] {r['coin']} {r['ts_wib'][:16]} "
                  f"{r['side']} conf {r['confidence']} -> "
                  f"{out['blended_pnl_pct']:+.2f}% gross "
                  f"({'WIN' if out['win_gross'] else 'LOSS'}), "
                  f"TP1 {'yes' if out['tp1_hit'] else 'no'}, "
                  f"dir {'right' if out['direction_right'] else 'wrong'}",
                  flush=True)
    n = len(reads)
    print(f"Done: {n} simulated, wins {wins} ({wins/n:.1%}), "
          f"TP1-before-SL {tp1s} ({tp1s/n:.1%}), "
          f"direction-right {dir_right} ({dir_right/n:.1%}). "
          f"Wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
