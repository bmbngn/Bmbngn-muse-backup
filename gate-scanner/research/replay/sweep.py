#!/usr/bin/env python3
"""Confidence sweep — run the REAL scanner at new random points and
simulate every read's hypothetical 24h trade, actionable or not.

Same harness as replay.py (identical ReplayWorld / market_ratio /
scan_contract call, same no-lookahead rule, same funding-neutral
mocked data layer, Tier 1 levels). The only differences from
replay.py's main loop:
  * points come from sweep_points.json (seed 20261127, 150 points,
    none duplicating the first 50);
  * --batch B --batch-size 25 selects one slice of the point list,
    so each batch is its own process (ML libs loaded once per batch);
  * EVERY read gets an "outcome" from simulate.simulate_read,
    regardless of actionable — the sweep needs outcomes at all
    confidence levels, and the scanner computes SL/TP levels even
    for reads that fail the Tier 1 bar;
  * EVERY read also saves "full_out": the COMPLETE scan_contract
    result dict verbatim (every confidence-component input the
    scanner returns — ml_p_long, ml_beats_baseline, ml_edge_ok,
    rsi14, anchored_vwap, funding_pct, funding_guardrail, OI,
    depth, FVGs, reversal_signals/score, order-block fields,
    crowd fields, ratio, exp, expectancy, ...). The next step is a
    weight search over alternative combinations on these same 200
    points, and it needs the components to avoid re-running ML
    training. NOTE: the four weighted confidence sub-scores
    themselves (S/R 30 / MSS-FVG 20 / funding-OI 15 / ML 35) are
    locals inside scan_contract, not fields of `out` — but every
    input they are computed from IS in `out`, so the sub-scores are
    exactly reconstructible from full_out. full_out also carries
    two replay artifacts: entered_utc/time_stop_utc are wall-clock
    times from the replay run, NOT the historical point time
    (that is ts_wib); live_1m_price is None with m1_error set
    (no 1m candles in replay).
  * results append incrementally to sweep_results.jsonl (one line per
    point, flushed immediately), so an interruption loses at most the
    point in flight; re-running a batch skips points already recorded.

Usage:
  ~/workspace/gate-scanner/venv/bin/python sweep.py --batch 0
  (batches 0..5, 25 points each; driver run_sweep.sh chains them and
  waits out live cron scans between batches.)
"""
import argparse
import json
import os
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import replay  # noqa: E402  (ReplayWorld, market_ratio, fail_reasons, ...)
from simulate import simulate_read  # noqa: E402

WIB = timezone(timedelta(hours=7))


def _jsonable(v):
    """Recursively coerce a value to plain JSON-native types.

    scan_contract's `out` is written to live scan JSON files, so it is
    almost all plain types — but ML outputs can surface numpy scalars
    (e.g. ml_p_long as np.float64), which json.dumps rejects. Convert
    those via .item(); anything else exotic falls back to str(v)."""
    if isinstance(v, dict):
        return {k: _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if v is None or isinstance(v, (bool, str, int, float)):
        return v
    try:
        import numpy as _np
        if isinstance(v, _np.generic):
            return v.item()
    except Exception:
        pass
    return str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, required=True)
    ap.add_argument("--batch-size", type=int, default=25)
    args = ap.parse_args()

    with open(os.path.join(HERE, "sweep_points.json")) as fh:
        all_points = json.load(fh)["points"]
    sel = all_points[args.batch * args.batch_size:
                      (args.batch + 1) * args.batch_size]
    print(f"Batch {args.batch}: points "
          f"{args.batch * args.batch_size + 1}-"
          f"{args.batch * args.batch_size + len(sel)} "
          f"of {len(all_points)}", flush=True)

    results_path = os.path.join(HERE, "sweep_results.jsonl")
    done_keys = set()
    if os.path.exists(results_path):
        for line in open(results_path):
            if line.strip():
                r = json.loads(line)
                done_keys.add((r["coin"], r["idx"]))
    print(f"Already recorded: {len(done_keys)} points", flush=True)

    print("Loading 1h data ...", flush=True)
    t0 = time.time()
    data = {coin: replay.load_coin(coin) for coin in replay.COINS}
    print(f"Data loaded in {time.time() - t0:.1f}s", flush=True)

    orig_candles, orig_fetch = replay.g.candles, replay.g.fetch
    ran = skipped = 0
    for k, pt in enumerate(sel, start=1):
        coin, idx = pt["coin"], pt["idx"]
        if (coin, idx) in done_keys:
            print(f"  [{k}/{len(sel)}] {coin} {pt['ts_wib'][:16]} "
                  f"already recorded — skipping", flush=True)
            skipped += 1
            continue
        pt0 = time.time()
        try:
            world = replay.ReplayWorld(data, coin, idx)
            mkt, mkt_parts = replay.market_ratio(data, idx)
            price = world.rows[idx]["c"]
            tick = {"funding_rate": 0, "highest_bid": price,
                    "lowest_ask": price, "mark_price": price, "last": price}
            replay.g.candles, replay.g.fetch = world.candles, world.fetch
            try:
                out = replay.g.scan_contract(
                    replay.CONTRACT[coin], tick, 20, tier=1,
                    vol7d=world.vol7d, market_ratio=mkt)
            finally:
                replay.g.candles, replay.g.fetch = orig_candles, orig_fetch
        except Exception:
            with open(os.path.join(HERE, "sweep_errors.jsonl"), "a") as fh:
                fh.write(json.dumps({"coin": coin, "idx": idx,
                                     "ts_wib": pt["ts_wib"],
                                     "error": traceback.format_exc()}) + "\n")
            print(f"  [{k}/{len(sel)}] {coin} {pt['ts_wib'][:16]} "
                  f"ERROR — logged to sweep_errors.jsonl, continuing",
                  flush=True)
            traceback.print_exc()
            continue
        rec = {
            "sweep_point": args.batch * args.batch_size + k,
            "batch": args.batch,
            "coin": coin, "idx": idx,
            "ts_wib": datetime.fromtimestamp(world.ts / 1000,
                                             tz=WIB).isoformat(),
            "price": price,
            "actionable": bool(out.get("actionable")),
            "side": out.get("side"), "confidence": out.get("confidence"),
            "ml_model": out.get("ml_model"),
            "ml_accuracy": out.get("ml_accuracy"),
            "ml_baseline": out.get("ml_baseline"),
            "ml_weight_applied": out.get("ml_weight_applied"),
            "exp_move_pct": out.get("expected_24h_move_pct"),
            "net_move_pct": out.get("expected_net_move_pct"),
            "exp_sl_ratio": out.get("exp_sl_ratio"),
            "sl": out.get("sl"), "sl_dist_pct": out.get("sl_dist_pct"),
            "sl_dist_pct_v3": out.get("sl_dist_pct_v3"),
            "vol_factor": out.get("vol_factor"),
            "vol_ratio_own": out.get("vol_ratio_own"),
            "vol_ratio_mkt": out.get("vol_ratio_mkt"),
            "tp1": out.get("tp1"), "tp2": out.get("tp2"),
            "tp3": out.get("tp3"),
            "tp3_source": out.get("tp3_source"),
            "leverage": out.get("leverage"),
            "N": out.get("N"), "anchor_kind": out.get("anchor_kind"),
            "anchor_level": out.get("anchor_level"),
            "monthly_bias": out.get("monthly_bias"),
            "late_block": out.get("late_block"),
            "ob_stop_used": out.get("ob_stop_used"),
            "reversal_block": out.get("reversal_block"),
            "expectancy_pct": out.get("expectancy_pct"),
            "vol7d_usd": world.vol7d,
            "market_ratio_parts": [round(x, 3) for x in mkt_parts],
        }
        if rec["actionable"]:
            rec["fail_reasons"] = []
        else:
            rec["fail_reasons"] = replay.fail_reasons(out)
        # Full scan_contract breakdown, verbatim (see module docstring).
        rec["full_out"] = _jsonable(out)
        outcome = simulate_read(rec, data[coin])
        rec["outcome"] = outcome  # None only if levels unusable
        with open(results_path, "a") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")
        done_keys.add((coin, idx))
        ran += 1
        dt = time.time() - pt0
        o = outcome or {}
        print(f"  [{k}/{len(sel)}] {coin} {rec['ts_wib'][:16]} "
              f"{rec['side']} conf {rec['confidence']} "
              f"ratio {rec['exp_sl_ratio']} actionable={rec['actionable']} "
              + (f"-> {o.get('blended_pnl_pct', float('nan')):+.2f}% "
                 f"({'WIN' if o.get('win_gross') else 'LOSS'})"
                 if outcome else "-> no outcome")
              + f" [{dt:.0f}s]", flush=True)
    print(f"Batch {args.batch} done: ran {ran}, skipped {skipped}, "
          f"total {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
