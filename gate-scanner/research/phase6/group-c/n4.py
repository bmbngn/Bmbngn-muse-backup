#!/usr/bin/env python3
"""Phase 6 group C — N4: ML-150 HGB + MDPI agreement filter on S1 signals.

- Base: the 42 S1 Tier-1 signals from Phase 2 (signals_s1.json, reused
  verbatim — NOT regenerated). Direction/side come from S1, never filters.
- Filter (a): ML-150 HGB (max_depth=2, lr=0.05, max_iter=100, l2=1.0,
  median imputation; 54 scanner features, NO confidence) trained on ALL
  200 sweep points (150 + 50 re-run), target win_gross. Pass if win
  prob >= 0.50. Features per signal come from gate_scan.scan_contract
  run at the signal's (coin, entry_idx) via a ReplayWorld-style
  monkeypatched data layer (funding-neutral, no network, no lookahead) —
  the exact path that produced the sweep points' full_out.
- Filter (b): MDPI XGB y24 agreement at the signal's entry bar
  (p >= 0.55 LONG / <= 0.45 SHORT), from oos_mdpi.json (shared with N2/N5).
- Exits/sizing: the S1 signal as recorded (S1 ladder, flat 10%).

FLAGS (spec-mandated, reported prominently):
- The 200 sweep points span Oct 2024-Nov 2026, i.e. the filter is trained
  on outcomes from the SAME period it filters (in-sample in time).
- The sweep points cover BTC/ETH/BNB only; the filter extrapolates to
  the other 21 coins.
- featurize()'s "mom24" uses full_out["p24h"], which scan_contract sets
  to the PROJECTED price (price*(1+direction*exp/100)), not the price
  24h ago. That is the same definition the sweep training rows carry,
  so it is used as-is, not "fixed".
"""
import json, os, sys
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/replay/ml150")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/replay")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import groupc_common as C
import gate_scan as g
import train as ml150  # noqa: E402  (featurize, ALL_FEATURES/NOCONF)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
UTC = timezone.utc
REPLAY = "/home/hatch/workspace/gate-scanner/research/replay"
BAKEOFF = "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff"


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------- replay world (24 coins)
def resample(rows, end_idx, hours):
    bucket_ms = hours * 3600 * 1000
    buckets = {}
    for r in rows[:end_idx + 1]:
        b = r["t"] // bucket_ms
        if b not in buckets:
            buckets[b] = {"t": r["t"], "o": r["o"], "h": r["h"], "l": r["l"],
                          "c": r["c"], "v": 0.0, "n": 0}
        cur = buckets[b]
        cur["h"] = max(cur["h"], r["h"])
        cur["l"] = min(cur["l"], r["l"])
        cur["c"] = r["c"]
        cur["v"] += r["v"]
        cur["n"] += 1
    full = [c for c in buckets.values() if c["n"] == hours]
    full.sort(key=lambda x: x["t"])
    for c in full:
        c.pop("n", None)
    return full


def resample_daily(rows, end_idx):
    day_ms = 24 * 3600 * 1000
    buckets = {}
    for r in rows[:end_idx + 1]:
        b = r["t"] // day_ms
        if b not in buckets:
            buckets[b] = {"t": r["t"], "o": r["o"], "h": r["h"], "l": r["l"],
                          "c": r["c"], "v": 0.0, "n": 0}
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


class World:
    """Monkeypatched data layer for one (coin, idx) point, any of 24 coins."""

    def __init__(self, rows_by_coin, coin, idx):
        self.coin = coin
        self.idx = idx
        self.rows = rows_by_coin[coin]
        self.ts = self.rows[idx]["t"]
        self.h1 = self.rows[idx - 999:idx + 1]
        assert len(self.h1) == 1000 and self.h1[-1]["t"] == self.ts
        self.h4 = resample(self.rows, idx, 4)[-250:]
        self.daily = resample_daily(self.rows, idx)[-1000:]
        assert max(c["t"] for c in self.h1) <= self.ts
        assert max(c["t"] for c in self.h4) <= self.ts
        assert max(c["t"] for c in self.daily) <= self.ts
        self.vol7d = sum(c["c"] * c["v"] for c in self.daily[-7:])

    def candles(self, contract, interval, limit):
        assert contract == f"{self.coin}_USDT", f"wrong contract {contract}"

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
            raise RuntimeError("no 1m candles in replay")
        raise RuntimeError(f"unknown interval {interval}")

    def fetch(self, path, timeout=20, retries=2):
        raise RuntimeError("no network in replay")


def market_ratio(rows_by_coin, idx_by_coin):
    ratios = []
    for coin in ("BTC", "ETH", "BNB"):
        rows = rows_by_coin[coin]
        idx = idx_by_coin[coin]
        closes = [r["c"] for r in rows[idx - 999:idx + 1]]
        ratios.append(g.vol_ratio(closes))
    return sum(ratios) / len(ratios)


def rows_for_coin(coin, H1):
    d = H1[coin]
    return [{"t": int(t), "o": float(o), "h": float(h), "l": float(l),
             "c": float(c), "v": float(v)}
            for t, o, h, l, c, v in zip(d["t"], d["o"], d["h"], d["l"], d["c"], d["v"])]


def main():
    H1 = {c: C.load_h1(c) for c in C.COINS}
    sigs1 = json.load(open(os.path.join(BAKEOFF, "signals_s1.json")))
    log(f"S1 signals loaded: {len(sigs1)}")
    # --- ML-150 training set: 150 + 50 re-run, target win_gross
    rows150 = ml150.load(os.path.join(REPLAY, "sweep_results.jsonl"))
    rows50 = ml150.load(os.path.join(REPLAY, "ml150", "rerun50.jsonl"))
    rows200 = rows150 + rows50
    X200, y200, _yd, _c = ml150.build_matrix(rows200, ml150.NOCONF_FEATURES)
    log(f"ML-150 train: n={len(rows200)} win_rate={y200.mean():.3f} "
        f"features={len(ml150.NOCONF_FEATURES)}")
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    hgb = Pipeline([
        ("imp", SimpleImputer(strategy="median")),
        ("m", HistGradientBoostingClassifier(
            max_depth=2, learning_rate=0.05, max_iter=100,
            l2_regularization=1.0, random_state=0)),
    ])
    hgb.fit(X200, y200)
    log("ML-150 HGB fit on all 200 sweep points")

    # --- MDPI OOS lookup
    mdpi_d = json.load(open(os.path.join(OUT, "oos_mdpi.json")))["per_coin"]
    mdpi = {c: (np.array(v["times_ms"], dtype=np.int64),
                np.array(v["p"], dtype=float)) for c, v in mdpi_d.items()}

    def mdpi_at(coin, ts_ms):
        times, p = mdpi[coin]
        j = int(np.searchsorted(times, ts_ms))
        if j < len(times) and int(times[j]) == int(ts_ms):
            return float(p[j])
        return None

    # --- score the 42 S1 signals
    rows_by_coin = {}
    orig_candles, orig_fetch = g.candles, g.fetch
    scored = []
    cnt = {"total": len(sigs1), "scan_fail": 0, "side_disagree": 0,
           "hgb_pass": 0, "mdpi_pass": 0, "both_pass": 0, "missing_mdpi": 0}
    for s in sigs1:
        coin = s["coin"]
        idx = int(s["entry_idx"])
        if coin not in rows_by_coin:
            rows_by_coin[coin] = rows_for_coin(coin, H1)
        # market ratio needs the same timestamp's idx in each major
        ts_ms = int(H1[coin]["t"][idx])
        idx_by_coin = {}
        for mc in ("BTC", "ETH", "BNB"):
            if mc not in rows_by_coin:
                rows_by_coin[mc] = rows_for_coin(mc, H1)
            idx_by_coin[mc] = int(np.searchsorted(H1[mc]["t"], ts_ms, side="right")) - 1
        world = World(rows_by_coin, coin, idx)
        mkt = market_ratio(rows_by_coin, idx_by_coin)
        price = world.rows[idx]["c"]
        tick = {"funding_rate": 0, "highest_bid": price, "lowest_ask": price,
                "mark_price": price, "last": price}
        g.candles, g.fetch = world.candles, world.fetch
        try:
            out = g.scan_contract(f"{coin}_USDT", tick, 20, tier=1,
                                  vol7d=world.vol7d, market_ratio=mkt)
        except Exception as e:
            cnt["scan_fail"] += 1
            log(f"  {coin} idx={idx}: scan_contract FAILED ({e})")
            continue
        finally:
            g.candles, g.fetch = orig_candles, orig_fetch
        if out.get("side") is not None and out["side"] != s["side"]:
            cnt["side_disagree"] += 1
        rec = {"side": s["side"], "confidence": s.get("conf"),
               "full_out": out}
        feats, _comps = ml150.featurize(rec)
        x = np.array([[feats[n] for n in ml150.NOCONF_FEATURES]], dtype=float)
        p_win = float(hgb.predict_proba(x)[0, 1])
        hgb_pass = p_win >= 0.50
        bar_close_ms = ts_ms + 3600000
        p_mdpi = mdpi_at(coin, bar_close_ms)
        if p_mdpi is None:
            cnt["missing_mdpi"] += 1
            mdpi_pass = False
        else:
            mdpi_pass = (p_mdpi >= 0.55) if s["side"] == "LONG" else (p_mdpi <= 0.45)
        cnt["hgb_pass"] += int(hgb_pass)
        cnt["mdpi_pass"] += int(mdpi_pass)
        cnt["both_pass"] += int(hgb_pass and mdpi_pass)
        scored.append({"signal": s, "p_win": p_win, "hgb_pass": bool(hgb_pass),
                       "p_mdpi": p_mdpi, "mdpi_pass": bool(mdpi_pass),
                       "scan_side": out.get("side"),
                       "scan_conf": out.get("confidence"),
                       "passed": bool(hgb_pass and mdpi_pass)})
        log(f"  {coin} {datetime.fromtimestamp(ts_ms/1000, UTC):%Y-%m-%d} "
            f"{s['side']} p_win={p_win:.3f} {'HGB-PASS' if hgb_pass else 'hgb-fail'} "
            f"p_mdpi={p_mdpi if p_mdpi is None else round(p_mdpi, 3)} "
            f"{'MDPI-PASS' if mdpi_pass else 'mdpi-fail'} "
            f"scan_side={out.get('side')}")
    with open(os.path.join(OUT, "n4_scored.json"), "w") as fh:
        json.dump({"counts": cnt, "scored": scored}, fh, indent=1, default=str)
    log(f"[n4] counts: {cnt}")
    passed = [r for r in scored if r["passed"]]
    log(f"[n4] passed both filters: {len(passed)} / {len(sigs1)}")
    # signals keep S1-recorded exits (S1 ladder exactly); adapt to simulator dicts
    sigs = []
    for r in passed:
        s = dict(r["signal"])
        s["size_frac"] = 0.10
        s["p_win"] = r["p_win"]
        s["p_mdpi"] = r["p_mdpi"]
        sigs.append(s)
    summ = C.run_strategy("n4_ml150_mdpi", sigs, H1)
    sub = [s for s in sigs if s["coin"] in C.SIX]
    summ6 = C.run_strategy("n4_ml150_mdpi_6coin", sub, H1)
    summ["counts"] = cnt
    summ["subset6"] = summ6
    with open(os.path.join(OUT, "summary_n4.json"), "w") as fh:
        json.dump(summ, fh, indent=1, default=str)
    log("[n4] done")


if __name__ == "__main__":
    main()
