#!/usr/bin/env python3
"""Replay the Gate/Binance futures scanner at random points in the
BTC/ETH/BNB 1h data — a spot check, not a full backtest.

Uses the REAL scanner code (gate_scan.scan_contract) with a monkeypatched
data layer: the 1h candles are sliced from the durable Binance-vision
data to end at the chosen timestamp, 4h and daily candles are resampled
from that 1h slice, monthly levels come from the real monthly_levels().
No network: gate_scan.fetch is patched to raise, so funding history, OI,
LSR and depth all fall back to the scanner's own neutral defaults
(funding_hist=[], OI change 0, LSR None, depth None) — exactly the
funding-neutral mode the Binance scanner runs in live. No lookahead:
every candle the scanner sees ends at or before the timestamp; the
outcome is read from the 24h after it.

Run (one process, ML libs loaded once):
  ~/workspace/gate-scanner/venv/bin/python replay.py
Results stream to replay_results.jsonl as each point finishes; the
summary goes to replay_summary.json. The report is written separately.
"""
import csv
import glob
import io
import json
import math
import os
import random
import sys
import zipfile
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = "/home/hatch/workspace/gate-scanner/research/data"
SEED = 20261126
WIB = timezone(timedelta(hours=7))
COINS = ["BTC", "ETH", "BNB"]
CONTRACT = {"BTC": "BTC_USDT", "ETH": "ETH_USDT", "BNB": "BNB_USDT"}
FILES = {"BTC": "btc_klines1h", "ETH": "eth_klines1h", "BNB": "bnb_klines1h"}

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as g

CALLS = {"candles": 0, "fetch": 0}


# ---------------------------------------------------------------- data load
def load_coin(coin):
    """All 1h candles for one coin from the monthly vision zips.
    Returns a sorted, deduped list of dicts {t,o,h,l,c,v} with t in ms.
    Normalises microsecond open_time (some 2025 files) to ms."""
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
                    parts = line.strip().split(",")
                    if len(parts) < 6:
                        continue
                    t = int(float(parts[0]))
                    if t >= 10**14:  # microseconds -> ms
                        t //= 1000
                    rows[t] = {
                        "t": t,
                        "o": float(parts[1]), "h": float(parts[2]),
                        "l": float(parts[3]), "c": float(parts[4]),
                        "v": float(parts[5]),
                    }
    out = [rows[t] for t in sorted(rows)]
    return out


def resample(rows, end_idx, hours):
    """Resample 1h rows into `hours`-hour candles ending at or before
    rows[end_idx]. Drops the incomplete trailing bucket (the live
    scanner only ever sees closed candles). Returns candle dicts."""
    bucket_ms = hours * 3600 * 1000
    buckets = {}
    for r in rows[:end_idx + 1]:
        b = r["t"] // bucket_ms
        if b not in buckets:
            buckets[b] = {"t": r["t"], "o": r["o"], "h": r["h"],
                          "l": r["l"], "c": r["c"], "v": 0.0, "n": 0}
        cur = buckets[b]
        cur["h"] = max(cur["h"], r["h"])
        cur["l"] = min(cur["l"], r["l"])
        cur["c"] = r["c"]
        cur["v"] += r["v"]
        cur["n"] += 1
    # A bucket is complete only if it holds the full `hours` candles and
    # its last hour is <= end_idx (guaranteed by the slice above).
    full = [c for c in buckets.values() if c["n"] == hours]
    full.sort(key=lambda x: x["t"])
    for c in full:
        c.pop("n", None)
    return full


def resample_daily(rows, end_idx):
    """UTC-day candles ending at or before rows[end_idx]; drops the
    incomplete current day."""
    day_ms = 24 * 3600 * 1000
    buckets = {}
    for r in rows[:end_idx + 1]:
        b = r["t"] // day_ms
        if b not in buckets:
            buckets[b] = {"t": r["t"], "o": r["o"], "h": r["h"],
                          "l": r["l"], "c": r["c"], "v": 0.0, "n": 0}
        cur = buckets[b]
        cur["h"] = max(cur["h"], r["h"])
        cur["l"] = min(cur["l"], r["l"])
        cur["c"] = r["c"]
        cur["v"] += r["v"]
        cur["n"] += 1
    full = [c for c in buckets.values() if c["n"] == 24]
    full.sort(key=lambda x: x["t"])
    for c in full:
        c.pop("n", None)
    return full


# ------------------------------------------------------- monkeypatched layer
class ReplayWorld:
    """Holds the sliced data for one (coin, idx) point. gate_scan.candles
    and gate_scan.fetch are pointed at this object's methods while a
    point runs, then restored."""

    def __init__(self, data, coin, idx):
        self.coin = coin
        self.idx = idx
        self.rows = data[coin]
        self.ts = self.rows[idx]["t"]
        self.h1 = self.rows[idx - 999:idx + 1]
        assert len(self.h1) == 1000, f"h1 slice {len(self.h1)}"
        assert self.h1[-1]["t"] == self.ts
        self.h4 = resample(self.rows, idx, 4)[-250:]
        self.daily = resample_daily(self.rows, idx)[-1000:]
        # No-lookahead assertion: nothing the scanner can see is after ts.
        assert max(c["t"] for c in self.h1) <= self.ts
        assert max(c["t"] for c in self.h4) <= self.ts
        assert max(c["t"] for c in self.daily) <= self.ts
        self.vol7d = sum(c["c"] * c["v"] for c in self.daily[-7:])

    def candles(self, contract, interval, limit):
        CALLS["candles"] += 1
        assert contract == CONTRACT[self.coin], f"wrong contract {contract}"
        # Gate's API returns "t" in SECONDS; the vision data is in ms,
        # so convert at the boundary. Everything inside this class stays ms.
        def sec(c):
            d = dict(c)
            d["t"] = d["t"] // 1000
            return d
        if interval == "1h":
            return [sec(c) for c in self.h1[-limit:]]
        if interval == "4h":
            return [sec(c) for c in self.h4[-limit:]]
        if interval == "1d":
            return [sec(c) for c in self.daily[-limit:]]
        if interval == "1m":
            raise RuntimeError("no 1m candles in replay (live price = last 1h close)")
        raise RuntimeError(f"unknown interval {interval}")

    def fetch(self, path, timeout=20, retries=2):
        CALLS["fetch"] += 1
        raise RuntimeError("no network in replay")


def market_ratio(data, idx):
    """v10 market-wide vol ratio at a timestamp: mean of the three
    majors' own vol_ratio() on their 1000-close slices ending at idx."""
    ratios = []
    for coin in COINS:
        closes = [r["c"] for r in data[coin][idx - 999:idx + 1]]
        ratios.append(g.vol_ratio(closes))
    return sum(ratios) / len(ratios), ratios


# ------------------------------------------------------------------- outcome
def evaluate(setup, rows, idx):
    """What happened in the 24h after the entry (candles idx+1..idx+24).
    Within one hour the stop is checked first (conservative: a wick that
    touches both SL and TP1 counts as stopped out). TP1 banks 40%, TP2
    35%, TP3 the remaining 25%; whatever is left at the 24h mark closes
    at the close of candle idx+24 (the time stop). Returns the event log
    and blended P&L in price %, gross and net of 0.15% round-trip fees."""
    entry = setup["price"]
    sl, tp1, tp2, tp3 = setup["sl"], setup["tp1"], setup["tp2"], setup["tp3"]
    direction = 1 if setup["side"] == "LONG" else -1

    def leg(exit_price):
        return (exit_price / entry - 1) if direction == 1 else (1 - exit_price / entry)

    remaining = 1.0
    pnl = 0.0
    events = []
    banked = {"tp1": False, "tp2": False, "tp3": False}
    for j in range(1, 25):
        c = rows[idx + j]
        lo, hi = c["l"], c["h"]
        sl_hit = (lo <= sl) if direction == 1 else (hi >= sl)
        if sl_hit:
            pnl += remaining * leg(sl)
            events.append({"hour": j, "event": "SL", "price": sl})
            remaining = 0.0
            break
        if not banked["tp1"] and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            pnl += 0.40 * leg(tp1)
            remaining -= 0.40
            banked["tp1"] = True
            events.append({"hour": j, "event": "TP1", "price": tp1})
        if banked["tp1"] and not banked["tp2"] and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            pnl += 0.35 * leg(tp2)
            remaining -= 0.35
            banked["tp2"] = True
            events.append({"hour": j, "event": "TP2", "price": tp2})
        if banked["tp1"] and banked["tp2"] and not banked["tp3"] and ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            pnl += 0.25 * leg(tp3)
            remaining -= 0.25
            banked["tp3"] = True
            events.append({"hour": j, "event": "TP3", "price": tp3})
            break
    close24 = rows[idx + 24]["c"]
    if remaining > 0:
        pnl += remaining * leg(close24)
        events.append({"hour": 24, "event": "TIME_STOP", "price": close24})
    pnl_pct = pnl * 100
    dir_right = ((close24 - entry) * direction) > 0
    return {
        "events": events,
        "sl_hit_first": events and events[0]["event"] == "SL",
        "tp1_hit": banked["tp1"],
        "tp2_hit": banked["tp2"],
        "tp3_hit": banked["tp3"],
        "blended_pnl_pct": round(pnl_pct, 3),
        "blended_pnl_net_pct": round(pnl_pct - 0.15, 3),
        "close_24h": close24,
        "return_24h_pct": round((close24 / entry - 1) * 100 * direction, 3),
        "direction_right": dir_right,
        "win_gross": pnl_pct > 0,
        "win_net": (pnl_pct - 0.15) > 0,
    }


def fail_reasons(out):
    """Which Tier 1 gates a non-actionable read failed (for the report)."""
    r = []
    if out["confidence"] < 68:
        r.append(f"conf {out['confidence']}<68")
    if out["expected_24h_move_pct"] < 1.5:
        r.append(f"exp {out['expected_24h_move_pct']}<1.5")
    if out["exp_sl_ratio"] < 1.0:
        r.append(f"ratio {out['exp_sl_ratio']}<1.0")
    if out["monthly_bias"] != "NEUTRAL" and out["side"] != out["monthly_bias"]:
        r.append(f"bias {out['side']} vs {out['monthly_bias']}")
    if out.get("no_anchor"):
        r.append("no_anchor")
    if out.get("anchor_stale_block"):
        r.append(f"anchor stale N={out['N']}h")
    if out.get("late_block"):
        r.append(f"late {out.get('ob_distance_x_exp')}x")
    if out.get("reversal_block"):
        r.append("reversal_block")
    if out.get("expectancy_pct") is not None and out["expectancy_pct"] <= 0:
        r.append(f"EV {out['expectancy_pct']}<=0")
    return r or ["passed Tier 1 (should not happen)"]


# ---------------------------------------------------------------------- main
def main():
    print("Loading 1h data ...", flush=True)
    data = {coin: load_coin(coin) for coin in COINS}
    for coin in COINS:
        rows = data[coin]
        print(f"  {coin}: {len(rows)} candles, "
              f"{datetime.fromtimestamp(rows[0]['t']/1000, tz=WIB):%Y-%m-%d %H:%M} WIB -> "
              f"{datetime.fromtimestamp(rows[-1]['t']/1000, tz=WIB):%Y-%m-%d %H:%M} WIB",
              flush=True)
    n = {coin: len(data[coin]) for coin in COINS}
    rng = random.Random(SEED)
    # Draw 50 pairs from the seed sequence (coin, then index per coin).
    pairs = []
    for _ in range(50):
        coin = rng.choice(COINS)
        idx = rng.randint(1000, n[coin] - 25)
        pairs.append((coin, idx))
    with open(os.path.join(HERE, "points.json"), "w") as fh:
        json.dump({"seed": SEED,
                   "points": [{"coin": c, "idx": i,
                               "ts_ms": data[c][i]["t"],
                               "ts_wib": datetime.fromtimestamp(data[c][i]["t"]/1000, tz=WIB).isoformat()}
                              for c, i in pairs]}, fh, indent=1)

    orig_candles, orig_fetch = g.candles, g.fetch
    results_path = os.path.join(HERE, "replay_results.jsonl")
    setups = 0
    done = 0
    for pi, (coin, idx) in enumerate(pairs, start=1):
        world = ReplayWorld(data, coin, idx)
        mkt, mkt_parts = market_ratio(data, idx)
        price = world.rows[idx]["c"]
        tick = {"funding_rate": 0, "highest_bid": price, "lowest_ask": price,
                "mark_price": price, "last": price}
        g.candles, g.fetch = world.candles, world.fetch
        try:
            out = g.scan_contract(CONTRACT[coin], tick, 20, tier=1,
                                  vol7d=world.vol7d, market_ratio=mkt)
        finally:
            g.candles, g.fetch = orig_candles, orig_fetch
        rec = {
            "point": pi, "coin": coin, "idx": idx,
            "ts_wib": datetime.fromtimestamp(world.ts/1000, tz=WIB).isoformat(),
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
            "tp1": out.get("tp1"), "tp2": out.get("tp2"), "tp3": out.get("tp3"),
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
            rec["outcome"] = evaluate(out, data[coin], idx)
            setups += 1
        else:
            rec["fail_reasons"] = fail_reasons(out)
        with open(results_path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done += 1
        print(f"[{pi}/50] {coin} {rec['ts_wib'][:16]} {rec['side']} "
              f"conf {rec['confidence']} ratio {rec['exp_sl_ratio']} "
              f"actionable={rec['actionable']}"
              + (f" -> outcome {rec['outcome']['blended_pnl_pct']:+.2f}% "
                 f"({'WIN' if rec['outcome']['win_gross'] else 'LOSS'})"
                 if rec["actionable"] else f" ({'; '.join(rec['fail_reasons'])})"),
              flush=True)
        if pi == 10 and setups < 5:
            print(f"Only {setups} setup(s) in the first 10 points — "
                  f"extending to 50 points (same seed sequence).", flush=True)
        if pi == 10 and setups >= 5:
            print(f"{setups} setups in the first 10 points — stopping at 10.",
                  flush=True)
            break
    print(f"Done: {done} points, {setups} setups. "
          f"Data calls: candles={CALLS['candles']} fetch={CALLS['fetch']} "
          f"(fetch all raised = no network).", flush=True)
    summary = {"seed": SEED, "points_run": done, "setups": setups,
               "calls": CALLS}
    with open(os.path.join(HERE, "replay_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)


if __name__ == "__main__":
    main()
