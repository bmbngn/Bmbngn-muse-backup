#!/usr/bin/env python3
"""Phase 7 validation: prove the fast pipeline equals real scan_contract.

V1  feature equivalence (from prep metas): vectorised ML features vs a
    direct transcription of ml_direction's feature loop.
V2  fold-accuracy equivalence: my walk-forward acc on BTC's first 1200
    warmup candles vs gate_scan.ml_direction() on the same slice.
V3  end-to-end: N random (coin, 15m candle) points — half random, half
    known events — run the REAL scan_contract with a mocked data layer
    (frozen ML patch, 1m price = the 15m close, fetch raising =
    funding-neutral) and compare side / conf / exp / ratio / SL / TPs /
    N / bias / reversal / late-block / gates against my pipeline.
V4  OB selection: my ob_select() (over real order_blocks output) vs
    real gate_scan.ob_stop_for() on random (coin, block, price) points.
V5  vol_ratio numpy vs gate_scan.vol_ratio on random hours.
V6  hand spot-checks: 3 events re-verified straight from the raw zips
    (entry == 15m close, SL/TPs on the correct side, tier bar met).

Writes validation.json. Any V3 mismatch is printed in full.
"""
import json
import math
import os
import random
import sys
import zipfile

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate_scan as g
import common as C
import build as B

HERE = os.path.dirname(os.path.abspath(__file__))
CONTRACT = {c: f"{c}_USDT" for c in C.COINS}


# ------------------------------------------------------------- V2
def v2_fold_acc():
    d = np.load(os.path.join(C.PREP, "BTC.npz"))
    t1, o, h, l, c, v = d["t1"], d["o"], d["h"], d["l"], d["c"], d["v"]
    sl = slice(0, 1200)
    X = C.ml_features(o[sl], h[sl], l[sl], c[sl], v[sl])
    idx = np.arange(72, 1200 - 24)
    Xtr = X[idx]
    ytr = (c[idx + 24] > c[idx]).astype(int)
    _m, acc_mine, base_mine, _n = C.train_frozen(Xtr, ytr)
    h1 = [{"t": int(t // 1000), "o": float(oo), "h": float(hh),
           "l": float(ll), "c": float(cc), "v": float(vv)}
          for t, oo, hh, ll, cc, vv in
          zip(t1[sl], o[sl], h[sl], l[sl], c[sl], v[sl])]
    _p, acc_real, base_real, _name = g.ml_direction(h1)
    return {"acc_mine": acc_mine, "acc_real": acc_real,
            "base_mine": base_mine, "base_real": base_real,
            "diff": abs(acc_mine - acc_real) if acc_mine and acc_real else None}


# ------------------------------------------------------------- V3
class RealWorld:
    """Mocked data layer for one (coin, hour i, entry price) point,
    in the style of research/replay/replay.py."""

    def __init__(self, coin, i, entry, builder):
        self.coin = coin
        self.i = i
        self.entry = entry
        self.b = builder
        d = builder
        self.h1 = [{"t": int(t // 1000), "o": float(oo), "h": float(hh),
                    "l": float(ll), "c": float(cc), "v": float(vv)}
                   for t, oo, hh, ll, cc, vv in
                   zip(d.t1[i - 999:i + 1], d.o[i - 999:i + 1],
                       d.h[i - 999:i + 1], d.l[i - 999:i + 1],
                       d.c[i - 999:i + 1], d.v[i - 999:i + 1])]
        C_close = int(d.t1[i]) + 3600_000
        D = int(np.searchsorted(d.td, C_close - 24 * 3600_000,
                                side="right") - 1)
        b4 = int(np.searchsorted(d.t4, C_close - 4 * 3600_000,
                                 side="right") - 1)
        self.h4 = d.h4_dicts[max(0, b4 - 249):b4 + 1]
        self.daily = d.daily_dicts[:D + 1]
        self.vol7d = float(np.sum(d.cd[D - 6:D + 1] * d.vd[D - 6:D + 1]))
        self.ts_sec = int(d.t1[i] // 1000) + 3600

    def candles(self, contract, interval, limit):
        assert contract == CONTRACT[self.coin], contract
        if interval == "1h":
            return self.h1[-limit:]
        if interval == "4h":
            return self.h4[-limit:]
        if interval == "1d":
            return self.daily[-limit:]
        if interval == "1m":
            return [{"t": self.ts_sec, "o": self.entry, "h": self.entry,
                     "l": self.entry, "c": self.entry, "v": 0.0}]
        raise RuntimeError(f"unknown interval {interval}")

    def fetch(self, path, timeout=20, retries=2):
        raise RuntimeError("no network in validation")


def v3_end_to_end(n_random=120, n_events=120, seed=20261128):
    rng = random.Random(seed)
    # builders + frozen ML lookup per coin (built lazily)
    ranks, vol7d = B.compute_ranks()
    majors = {}
    for m in ("BTC", "ETH", "BNB"):
        dd = np.load(os.path.join(C.PREP, f"{m}.npz"))
        majors[m] = dd
    majors_vr = {m: majors[m]["vol_ratio"] for m in majors}
    t1_ref = majors["BTC"]["t1"]

    def market_ratio(coin_builder, i):
        rs = []
        for m in ("BTC", "ETH", "BNB"):
            closes = list(majors[m]["c"][i - 999:i + 1])
            rs.append(g.vol_ratio(closes))
        return float(np.mean(rs)), rs

    builders = {}

    def get_builder(coin):
        if coin not in builders:
            builders[coin] = B.CoinBuilder(coin, majors_vr, ranks[coin],
                                           vol7d[coin])
        return builders[coin]

    # sample points: (coin, 15m idx)
    points = []
    for coin in C.COINS:
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        t15_close = d["t15"] + 900_000
        mask = (t15_close > C.TRADE_START_MS) & (t15_close <= C.TRADE_END_MS)
        idx = np.where(mask)[0]
        for _ in range(n_random // len(C.COINS)):
            points.append((coin, int(rng.choice(idx)), False))
    # known events (from the built lists, if present)
    per_coin = max(1, n_events // len(C.COINS))
    for coin in C.COINS:
        path = os.path.join(HERE, f"events_{coin}.jsonl")
        evs = []
        if os.path.exists(path):
            with open(path) as fh:
                evs = [json.loads(line) for line in fh]
        if not evs:
            continue
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        t15_close = d["t15"] + 900_000
        for ev in rng.sample(evs, min(per_coin, len(evs))):
            from datetime import datetime, timezone
            T = int(datetime.strptime(ev["ts"], "%Y-%m-%dT%H:%M:%SZ")
                    .replace(tzinfo=timezone.utc).timestamp() * 1000)
            j = int(np.where(t15_close == T)[0][0])
            points.append((coin, j, True))
    rng.shuffle(points)

    orig_candles, orig_fetch, orig_ml = g.candles, g.fetch, g.ml_direction
    results = {"n": len(points), "mismatches": [], "max_rel_price_diff": 0.0,
               "max_conf_diff": 0.0, "n_events_mine": 0, "n_events_scan": 0,
               "n_events_both": 0, "n_events_mine_only": 0,
               "n_events_scan_only_ev": 0}
    for pi, (coin, j, is_event) in enumerate(points):
        b = get_builder(coin)
        T = int(b.t15[j]) + 900_000
        entry = float(b.c15[j])
        i = int(np.searchsorted(b.t1 + 3600_000, T, side="right") - 1)
        st = b.hour_state(i)
        my_ev, my_dg = b.eval_price(st, entry)
        # frozen ML patch keyed by hour
        p_long = float(b.p_long_arr[i])
        acc, base = b.acc, b.base

        def frozen_ml(h1, _p=p_long, _a=acc, _b=base):
            return _p, _a, _b, "frozen-ens"

        world = RealWorld(coin, i, entry, b)
        mkt, _parts = market_ratio(b, i)
        tick = {"funding_rate": 0, "highest_bid": entry, "lowest_ask": entry,
                "mark_price": entry, "last": entry}
        g.candles, g.fetch, g.ml_direction = (world.candles, world.fetch,
                                              frozen_ml)
        try:
            out = g.scan_contract(CONTRACT[coin], tick, 20, tier=1,
                                  vol7d=world.vol7d, market_ratio=mkt)
        finally:
            g.candles, g.fetch, g.ml_direction = (orig_candles, orig_fetch,
                                                  orig_ml)
        # my gates vs scan's components (scan's actionable also needs EV)
        scan_gates = {
            "anchor": (not out["no_anchor"]) and out["N"] <= 168,
            "conf": out["confidence"] >= 68,
            "exp": out["expected_24h_move_pct"] >= 1.5,
            "ratio": out["exp_sl_ratio"] >= 1.0,
            "bias": out["monthly_bias"] == "NEUTRAL"
                    or out["side"] == out["monthly_bias"],
            "reversal": not out["reversal_block"],
            "late": not out["late_block"],
        }
        scan_pass_no_ev = all(scan_gates.values())
        my_pass = my_ev is not None
        results["n_events_mine"] += int(my_pass)
        results["n_events_scan"] += int(bool(out["actionable"]))
        results["n_events_both"] += int(my_pass and bool(out["actionable"]))
        results["n_events_mine_only"] += int(my_pass and not out["actionable"])
        if not my_pass and out["actionable"]:
            results["n_events_scan_only_ev"] += 1
        diffs = []
        def cmpf(name, mine, real, tol):
            if isinstance(mine, str) or isinstance(real, str) \
                    or isinstance(mine, bool) or isinstance(real, bool):
                if mine != real:
                    diffs.append(f"{name}: mine={mine} real={real}")
                return
            if mine is None or real is None:
                if mine != real:
                    diffs.append(f"{name}: mine={mine} real={real}")
                return
            if abs(mine - real) > tol:
                diffs.append(f"{name}: mine={mine} real={real}")
        cmpf("side", 1 if my_dg["side"] == "LONG" else -1,
             1 if out["side"] == "LONG" else -1, 0)
        cmpf("conf", my_dg["conf_raw"], out["confidence"], 0.06)
        results["max_conf_diff"] = max(
            results["max_conf_diff"],
            abs(my_dg["conf_raw"] - out["confidence"]))
        cmpf("exp", my_dg["exp_move"], out["expected_24h_move_pct"], 0.02)
        cmpf("net", my_dg["net_move"], out["expected_net_move_pct"], 0.02)
        cmpf("ratio", my_dg["ratio"], out["exp_sl_ratio"], 0.011)
        cmpf("N", my_dg["N"], out["N"], 0)
        cmpf("bias", my_dg["bias"], out["monthly_bias"], 0)
        cmpf("rev_block", my_dg["rev_block"], out["reversal_block"], 0)
        cmpf("late_block", my_dg["late_block"], out["late_block"], 0)
        cmpf("ob_x", my_dg["ob_x"] if my_dg["ob_x"] is not None else -1,
             out["ob_distance_x_exp"] if out["ob_distance_x_exp"] is not None
             else -1, 0.011)
        # prices: on pass points compare SL/TPs exactly (my_ev holds them).
        if my_pass:
            for name in ("sl", "tp1", "tp2", "tp3"):
                mine_v, real_v = my_ev[name], out[name]
                rel = abs(mine_v - real_v) / max(abs(real_v), 1e-12)
                results["max_rel_price_diff"] = max(
                    results["max_rel_price_diff"], rel)
                if rel > 1e-6:
                    diffs.append(f"{name}: mine={mine_v} real={real_v} "
                                 f"rel={rel:.2e}")
        for gate, val in scan_gates.items():
            if my_dg["gates"][gate] != val:
                diffs.append(f"gate {gate}: mine={my_dg['gates'][gate]} "
                             f"scan={val}")
        if my_pass != scan_pass_no_ev:
            diffs.append(f"PASS: mine={my_pass} scan_no_ev={scan_pass_no_ev} "
                         f"scan_actionable={out['actionable']} "
                         f"ev={out.get('expectancy_pct')}")
        if diffs:
            from datetime import datetime, timezone
            ts = datetime.fromtimestamp(T / 1000,
                                        tz=timezone.utc).isoformat()
            results["mismatches"].append(
                {"point": pi, "coin": coin, "ts": ts, "is_event": is_event,
                 "diffs": diffs})
        if (pi + 1) % 50 == 0:
            print(f"  V3: {pi + 1}/{len(points)} points, "
                  f"{len(results['mismatches'])} mismatches", flush=True)
    results["n_mismatch_points"] = len(results["mismatches"])
    return results


# ------------------------------------------------------------- V4 / V5
def v4_ob_select(n=100, seed=99):
    rng = random.Random(seed)
    ranks, vol7d = B.compute_ranks()
    majors_vr = {}
    for m in ("BTC", "ETH", "BNB"):
        majors_vr[m] = np.load(os.path.join(C.PREP, f"{m}.npz"))["vol_ratio"]
    bad = 0
    checked = 0
    for _ in range(n):
        coin = rng.choice(C.COINS)
        b = B.CoinBuilder(coin, majors_vr, ranks[coin], vol7d[coin])
        i = rng.randint(8000, 12000)
        st = b.hour_state(i)
        # the SAME 250-candle 4h slice both sides see: st['b'] is the
        # last completed 4h bucket index.
        sl4 = b.h4_dicts[max(0, st["b"] - 249):st["b"] + 1]
        price = float(b.c[i] * rng.uniform(0.97, 1.03))
        for side in ("LONG", "SHORT"):
            mine_c, mine_z = B.ob_select(st["obs"], side, price,
                                         st["atr_abs"])
            real_c, real_z = g.ob_stop_for(
                side, price, price * 0.99, sl4, st["atr_abs"])
            checked += 1
            same = ((mine_c is None) == (real_c is None)
                    and (mine_z == real_z)
                    and (mine_c is None or abs(mine_c - real_c) < 1e-9))
            if not same:
                bad += 1
    return {"checked": checked, "mismatches": bad}


def v5_vol_ratio(n=60, seed=5):
    rng = random.Random(seed)
    worst = 0.0
    worst_rsi = 0.0
    for _ in range(n):
        coin = rng.choice(C.COINS)
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        i = rng.randint(1000, len(d["c"]) - 1)
        mine = float(d["vol_ratio"][i])
        real = g.vol_ratio(list(d["c"][i - 999:i + 1]))
        worst = max(worst, abs(mine - real))
        # exact-RSI construction as in build.hour_state
        ch = [float(d["c"][k] - d["c"][k - 1]) for k in range(i - 13, i + 1)]
        ag = sum(x for x in ch if x > 0) / 14.0
        al = sum(-x for x in ch if x < 0) / 14.0
        rsi_mine = 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
        rsi_real = g.rsi(list(d["c"][i - 999:i + 1]))
        worst_rsi = max(worst_rsi, abs(rsi_mine - rsi_real))
    return {"checked": n, "max_abs_diff": worst,
            "max_rsi_abs_diff": worst_rsi}


# ------------------------------------------------------------- V6 hand checks
def v6_hand_spot_checks():
    """Three events re-verified straight from the raw zip files:
    entry == the 15m close, SL/TPs on the correct side of entry, and the
    tier bar (conf/exp/ratio) actually met per the diag record."""
    picks = []
    for coin in C.COINS:
        path = os.path.join(HERE, f"events_{coin}.jsonl")
        if not os.path.exists(path):
            continue
        with open(path) as fh:
            lines = fh.readlines()
        if lines:
            picks.append((coin, json.loads(lines[len(lines) // 2])))
        if len(picks) >= 3:
            break
    out = []
    for coin, ev in picks:
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        from datetime import datetime, timezone
        T = int(datetime.strptime(ev["ts"], "%Y-%m-%dT%H:%M:%SZ")
                .replace(tzinfo=timezone.utc).timestamp() * 1000)
        j = int(np.where(d["t15"] + 900_000 == T)[0][0])
        raw_close = None
        # raw close straight from the monthly zip containing T
        import glob as _glob
        month = datetime.fromtimestamp(T / 1000,
                                       tz=timezone.utc).strftime("%Y-%m")
        zpath = os.path.join(C.DATA, f"{coin.lower()}_klines15",
                             f"{coin}USDT-15m-{month}.zip")
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p = line.decode().strip().split(",")
                    t = int(float(p[0]))
                    if t >= 10 ** 14:
                        t //= 1000
                    if t == int(d["t15"][j]):
                        raw_close = float(p[4])
                        break
        direction = 1 if ev["side"] == "LONG" else -1
        sl_ok = ((ev["sl"] < ev["entry"]) if direction == 1
                 else (ev["sl"] > ev["entry"]))
        tp_ok = ((ev["tp1"] > ev["entry"] and ev["tp2"] > ev["tp1"]
                  and ev["tp3"] >= ev["tp2"]) if direction == 1
                 else (ev["tp1"] < ev["entry"] and ev["tp2"] < ev["tp1"]
                       and ev["tp3"] <= ev["tp2"]))
        dg = None
        with open(os.path.join(HERE, f"diag_{coin}.jsonl")) as fh:
            for line in fh:
                r = json.loads(line)
                if r["ts"] == ev["ts"]:
                    dg = r
                    break
        bar_ok = (dg is not None and dg["conf"] >= 68
                  and dg["exp_move"] >= 1.5 and dg["ratio"] >= 1.0)
        out.append({"coin": coin, "ts": ev["ts"], "side": ev["side"],
                    "entry": ev["entry"], "raw_15m_close": raw_close,
                    "entry_matches_raw_close": raw_close == ev["entry"],
                    "sl_correct_side": sl_ok, "tps_correct_side": tp_ok,
                    "tier_bar_met": bar_ok,
                    "conf": dg["conf"] if dg else None,
                    "exp": dg["exp_move"] if dg else None,
                    "ratio": dg["ratio"] if dg else None,
                    "N": dg["N"] if dg else None,
                    "bias": dg["bias"] if dg else None})
    return out


def main():
    print("V1: feature equivalence from prep metas", flush=True)
    v1 = {}
    for coin in C.COINS:
        with open(os.path.join(C.PREP, f"{coin}_meta.json")) as fh:
            v1[coin] = json.load(fh)["feat_maxdiff"]
    print("  max feat_maxdiff across coins:",
          max(v1.values()), flush=True)
    print("V2: fold-acc equivalence (BTC, 1200-candle warmup slice)",
          flush=True)
    v2 = v2_fold_acc()
    print(" ", v2, flush=True)
    print("V3: end-to-end vs real scan_contract", flush=True)
    v3 = v3_end_to_end()
    print(" ", {k: v for k, v in v3.items() if k != "mismatches"}, flush=True)
    for m in v3["mismatches"][:10]:
        print("  MISMATCH:", m, flush=True)
    print("V4: ob_select vs ob_stop_for", flush=True)
    v4 = v4_ob_select()
    print(" ", v4, flush=True)
    print("V5: vol_ratio numpy vs helper", flush=True)
    v5 = v5_vol_ratio()
    print(" ", v5, flush=True)
    print("V6: hand spot-checks", flush=True)
    v6 = v6_hand_spot_checks()
    for row in v6:
        print(" ", row, flush=True)
    with open(os.path.join(HERE, "validation.json"), "w") as fh:
        json.dump({"v1_feat_maxdiff": v1, "v2": v2, "v3": v3, "v4": v4,
                   "v5": v5, "v6": v6}, fh, indent=1)
    print("validation.json written", flush=True)


if __name__ == "__main__":
    main()
