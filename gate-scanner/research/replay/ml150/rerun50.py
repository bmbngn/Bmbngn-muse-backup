#!/usr/bin/env python3
"""Re-run the original 50 replay points (seed 20261126) through the
same sweep harness (sweep.py's loop, verbatim record schema incl.
full_out + simulate_read outcome) so the ML training set can be 200
points with full components.

Reads points from replay/points.json (same coin/idx — NOT new points),
writes ml150/rerun50.jsonl (one line per point, flushed immediately).
Skips points already recorded in rerun50.jsonl, so it is safe to
re-run. Mirrors sweep.py exactly: ReplayWorld, market_ratio, tick,
scan_contract(tier=1, vol7d, market_ratio), fail_reasons, _jsonable
full_out, simulate_read outcome.

Determinism check: after the run, compare conf/SL/TP1 per point
against replay_results.jsonl — the same harness on the same points
should reproduce the same reads. Outcomes are simulated from THIS
run's own levels and then compared with outcomes_50.jsonl (26/50
wins expected).
"""
import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = os.path.dirname(HERE)
sys.path.insert(0, REPLAY)

import replay  # noqa: E402
from simulate import simulate_read  # noqa: E402
from sweep import _jsonable  # noqa: E402

WIB = timezone(timedelta(hours=7))
OUT = os.path.join(HERE, "rerun50.jsonl")


def main():
    with open(os.path.join(REPLAY, "points.json")) as fh:
        all_points = json.load(fh)["points"]
    print(f"Points: {len(all_points)} (seed 20261126, original 50)",
          flush=True)

    done_keys = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            if line.strip():
                r = json.loads(line)
                done_keys.add((r["coin"], r["idx"]))
    print(f"Already recorded: {len(done_keys)}", flush=True)

    print("Loading 1h data ...", flush=True)
    t0 = time.time()
    data = {coin: replay.load_coin(coin) for coin in replay.COINS}
    print(f"Data loaded in {time.time() - t0:.1f}s", flush=True)

    orig_candles, orig_fetch = replay.g.candles, replay.g.fetch
    ran = skipped = 0
    for k, pt in enumerate(all_points, start=1):
        coin, idx = pt["coin"], pt["idx"]
        if (coin, idx) in done_keys:
            print(f"  [{k}/{len(all_points)}] {coin} {pt['ts_wib'][:16]} "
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
            with open(os.path.join(HERE, "rerun50_errors.jsonl"), "a") as fh:
                fh.write(json.dumps({"coin": coin, "idx": idx,
                                     "ts_wib": pt["ts_wib"],
                                     "error": traceback.format_exc()}) + "\n")
            print(f"  [{k}/{len(all_points)}] {coin} {pt['ts_wib'][:16]} "
                  f"ERROR — logged, continuing", flush=True)
            traceback.print_exc()
            continue
        rec = {
            "sweep_point": k,
            "batch": "rerun50",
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
        rec["full_out"] = _jsonable(out)
        outcome = simulate_read(rec, data[coin])
        rec["outcome"] = outcome
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")
        done_keys.add((coin, idx))
        ran += 1
        dt = time.time() - pt0
        o = outcome or {}
        print(f"  [{k}/{len(all_points)}] {coin} {rec['ts_wib'][:16]} "
              f"{rec['side']} conf {rec['confidence']} "
              f"ratio {rec['exp_sl_ratio']} actionable={rec['actionable']} "
              + (f"-> {o.get('blended_pnl_pct', float('nan')):+.2f}% "
                 f"({'WIN' if o.get('win_gross') else 'LOSS'})"
                 if outcome else "-> no outcome")
              + f" [{dt:.0f}s]", flush=True)
    print(f"Done: ran {ran}, skipped {skipped}, "
          f"total {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
