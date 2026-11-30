#!/usr/bin/env python3
"""Phase 7 worker 1 — scanner-logic trigger event list.

Evaluates the LIVE gate_scan.py entry criteria on every 15m candle in
the trading window (1 Jul 2025 00:00 UTC -> 25 Nov 2026 00:00 UTC),
for all 24 coins. Every passing candle is an event (the engine enforces
one open position per coin, not this list).

HOW IT STAYS FAITHFUL WITHOUT CALLING scan_contract 1.18M TIMES
------------------------------------------------------------------
scan_contract retrains the ML ensemble per call and recomputes every
helper per call; at 15m resolution that is infeasible. Instead:
  * ML is FROZEN (see prep.py / common.py): one ensemble per coin,
    trained once on warmup, p_long batch-predicted per 1h candle.
  * Features are computed ONCE per 1h boundary (the task's own
    optimisation: only the live price changes within the hour).
    The hourly state is assembled from the REAL helpers wherever the
    helper itself is the cost centre: monthly_levels (per day),
    order_blocks (per 4h block), reversal_signals (per 4h block, both
    directions), apply_ob_stop / ob_lateness / tp3_level / anchor_cap /
    vol_factor (per evaluation), prior_daily_swing (on pass only).
  * Numpy equivalents (validated against the helpers — see
    validate.py) cover: vol_ratio, ATR(14), RSI(14), directional
    24h-move medians, anchor-N search, anchored VWAP, p90 wicks.
    1h/4h FVGs are NOT computed: in scan_contract they feed display-only
    warnings (sl_inside_supply / bounce_risk / tp_demand_warning) and
    no gate reads them.
  * The price-dependent tail (scores, side, confidence, bias, SL chain,
    TPs, tier gates) transcribes scan_contract's arithmetic exactly.
    validate.py checks the whole pipeline against REAL scan_contract
    calls on random (coin, 15m candle) points.

FUNDING-NEUTRAL (like the Binance scanner): funding_pct = 0,
funding_cost_24h_pct = 0, oi_change = 0, funding guardrail never fires,
v5 signal A always False (funding_hist empty), crowd neutral.
Spread: no historical spread exists. Tier 1 (the only tier any of the
24 coins can reach — rank is computed within this 24-coin universe, so
every rank is 1..24) has spread_max None, so no spread condition
applies. If a coin ever fell to Tier 2/3 the spread check would have no
data to test against — it never happens here (see diag rank table).

GATES APPLIED (the task's enumerated criteria — exactly these six):
  conf >= tier bar, exp_move (gross directional) >= tier bar,
  exp/SL ratio (net of 0.15% fees) >= tier bar, fresh anchor N <= 168h,
  monthly bias agrees (NEUTRAL passes), no v5 reversal hard-block,
  not late_block. scan_contract's actionable ALSO requires
  expectancy > 0 (when ML applied); the task's list omits it, so it is
  NOT applied — but each event's EV is recorded in the diag file so the
  parent can see how many events would fail it.
Tier bars from gate_scan.TIERS. Rank: per coin per DAY, trailing 7d
volume = sum(close*volume) over the last 7 COMPLETED daily candles
(resampled from 1h), ranked across the 24 coins (1 = highest volume).
lev is always 20 (task schema), NOT scan_contract's leverage formula.

NO LOOKAHEAD: at a 15m candle closing at T, the 1h window is the last
1000 1h candles with close <= T, 4h/daily are completed buckets only,
monthly levels come from completed daily candles only, and the ML
feature row for hour i uses 1h candles with index <= i.
Entry = the triggering 15m candle's close; ts = its close time (UTC ISO).
"""
import argparse
import json
import math
import os
import pickle
import sys
import time
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate_scan as g
import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
DAY_MS = 24 * 3600_000
HOUR_MS = 3600_000
FOUR_H_MS = 4 * 3600_000


def _dicts(t_ms, o, h, l, c, v):
    return [{"t": int(tm // 1000), "o": float(oo), "h": float(hh),
             "l": float(ll), "c": float(cc), "v": float(vv)}
            for tm, oo, hh, ll, cc, vv in zip(t_ms, o, h, l, c, v)]


def tier_from_rank(rank):
    if rank <= 25:
        return 1
    if rank <= 50:
        return 2
    if rank <= 100:
        return 3
    return 4


def ob_select(obs, side, entry, atr_abs):
    """Order-block stop candidate, mirroring gate_scan.ob_stop_for's
    selection over the precomputed (real) order_blocks() list for the
    current 4h block. Validated against ob_stop_for in validate.py."""
    if side == "SHORT":
        cands = [(lo, hi) for kind, lo, hi, _t in obs
                 if kind == "bear" and hi > entry]
        if not cands:
            return None, None
        lo, hi = min(cands, key=lambda x: x[0])
        return hi + 0.1 * (atr_abs or 0), [lo, hi]
    cands = [(lo, hi) for kind, lo, hi, _t in obs
             if kind == "bull" and lo < entry]
    if not cands:
        return None, None
    lo, hi = max(cands, key=lambda x: x[1])
    return lo - 0.1 * (atr_abs or 0), [lo, hi]


class CoinBuilder:
    def __init__(self, coin, majors_vr, ranks, vol7d):
        self.coin = coin
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        self.t1, self.o, self.h, self.l, self.c, self.v = (
            d["t1"], d["o"], d["h"], d["l"], d["c"], d["v"])
        self.t15, self.c15 = d["t15"], d["c15"]
        self.td, self.cd, self.vd = d["td"], d["cd"], d["vd"]
        self.t4 = d["t4"]
        self.X = d["X"]
        self.p_long_arr = d["p_long"]
        self.vr = d["vol_ratio"]
        self.atr14 = d["atr14"]
        self.ret24 = d["ret24"]  # signed 24h returns, %
        with open(os.path.join(C.PREP, f"{coin}_model.pkl"), "rb") as fh:
            m = pickle.load(fh)
        self.acc, self.base = m["acc"], m["base"]
        self.ml_edge_ok = bool(self.acc is not None and self.acc >= 0.50)
        self.majors_vr = majors_vr  # dict major -> vol_ratio array
        self.ranks = ranks          # dict date_str -> rank (this coin)
        self.vol7d = vol7d          # dict date_str -> trailing 7d USD vol
        # persistent dict lists for the real helpers
        _, od, hd, ld, cd, vd = d["td"], d["od"], d["hd"], d["ld"], d["cd"], d["vd"]
        self.daily_dicts = _dicts(d["td"], od, hd, ld, cd, vd)
        _, o4, h4, l4, c4, v4 = d["t4"], d["o4"], d["h4"], d["l4"], d["c4"], d["v4"]
        self.h4_dicts = _dicts(d["t4"], o4, h4, l4, c4, v4)
        # VWAP cumsums
        tp = (self.h + self.l + self.c) / 3.0
        self.cum_tpv = np.concatenate([[0.0], np.cumsum(tp * self.v)])
        self.cum_v = np.concatenate([[0.0], np.cumsum(self.v)])
        # adverse-wick arrays (%, per 1h candle)
        self.wick_long = (self.c - self.l) / self.c * 100.0
        self.wick_short = (self.h - self.c) / self.c * 100.0
        # caches
        self._levels_cache = {}
        self._touch_cache = {}
        self._block_cache = {}
        # diagnostics
        self.diag = {"coin": coin, "evals": 0, "events": 0,
                     "fail_anchor": 0, "fail_conf": 0, "fail_exp": 0,
                     "fail_ratio": 0, "fail_bias": 0, "fail_reversal": 0,
                     "fail_late": 0, "long": 0, "short": 0,
                     "events_fail_ev": 0, "events_ob_used": 0,
                     "events_ob_gap": 0}

    # ------------------------------------------------------- hourly state
    def levels_for_day(self, D):
        if D not in self._levels_cache:
            levels, _fvgs = g.monthly_levels(self.daily_dicts[:D + 1])
            self._levels_cache[D] = levels
        return self._levels_cache[D]

    def last_touch(self, lvl):
        key = round(float(lvl), 8)
        if key not in self._touch_cache:
            touch = (self.l <= lvl * 1.0035) & (self.h >= lvl * 0.9965)
            idx = np.where(touch, np.arange(len(self.c)), -1)
            self._touch_cache[key] = np.maximum.accumulate(idx)
        return self._touch_cache[key]

    def anchor_for(self, i, levels):
        best = None  # (n, kind, lvl)
        for kind, lvl, _date in levels:
            lt = self.last_touch(lvl)[i]
            if lt < i - 999:
                continue
            n = i - int(lt)
            if best is None or n < best[0]:
                best = (n, kind, lvl)
        if best is None:
            return 1000, None, None
        n = max(3, min(1000, best[0]))
        return n, best[1], best[2]

    def block_for(self, b):
        if b not in self._block_cache:
            sl = self.h4_dicts[max(0, b - 249):b + 1]
            obs = g.order_blocks(sl)
            rev_long = g.reversal_signals(sl, [], None, 1)
            rev_short = g.reversal_signals(sl, [], None, -1)
            self._block_cache[b] = (obs, rev_long, rev_short)
            if len(self._block_cache) > 8:  # only the current block matters
                for k in list(self._block_cache)[:-8]:
                    del self._block_cache[k]
        return self._block_cache[b]

    def hour_state(self, i):
        C_close = int(self.t1[i]) + HOUR_MS
        D = int(np.searchsorted(self.td, C_close - DAY_MS, side="right") - 1)
        b = int(np.searchsorted(self.t4, C_close - FOUR_H_MS, side="right") - 1)
        levels = self.levels_for_day(D)
        n, kind, lvl = self.anchor_for(i, levels)
        # anchored VWAP over global 1h idx [i-n+1, i]
        a, bb = i - n + 1, i
        vol = self.cum_v[bb + 1] - self.cum_v[a]
        vwap = ((self.cum_tpv[bb + 1] - self.cum_tpv[a]) / vol
                if vol else float(self.c[i]))
        mkt = float(np.mean([self.majors_vr[m][i] for m in ("BTC", "ETH", "BNB")]))
        vol_factor = g.vol_factor(float(self.vr[i]), mkt)
        # directional 24h-move medians over the last 720 hourly closes.
        # gate_scan takes sorted(dir_moves)[len//2] (upper median) — see
        # common.upper_median — NOT np.median.
        w = self.ret24[max(0, i - 719):i + 1]
        pos = w[w > 0]
        neg = w[w < 0]
        if len(pos) >= 50:
            dir_long = C.upper_median(pos)
        else:
            dir_long = None
        if len(neg) >= 50:
            dir_short = C.upper_median(-neg)
        else:
            dir_short = None
        if dir_long is None or dir_short is None:
            med_abs = C.upper_median(
                np.abs(self.ret24[max(0, i - 2159):i + 1]))
            if dir_long is None:
                dir_long = med_abs
            if dir_short is None:
                dir_short = med_abs
        # RSI(14) bit-identical to gate_scan.rsi(): plain sequential sum
        # of the last 14 gains/losses. The numpy rolling RSI differs in
        # the last ~1e-11, which flips the 45/55 branch when RSI sits
        # exactly on 45/55 — observed on OP 2026-03-05 (mine
        # 44.999999999992 vs scan's 45.00000000000001, a 10pt conf gap).
        # (The ML feature RSI stays the numpy version; the two differ by
        # ~1e-11, far below any effect on p_long.)
        ch = [float(self.c[k] - self.c[k - 1]) for k in range(i - 13, i + 1)]
        ag = sum(x for x in ch if x > 0) / 14.0
        al = sum(-x for x in ch if x < 0) / 14.0
        rsi_exact = 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
        # p90 adverse wicks over the last 72 1h candles
        wl = self.wick_long[i - 71:i + 1]
        ws = self.wick_short[i - 71:i + 1]
        p90_long = float(np.partition(wl, 64)[64])
        p90_short = float(np.partition(ws, 64)[64])
        obs, rev_long, rev_short = self.block_for(b)
        date_str = datetime.fromtimestamp(C_close / 1000,
                                          tz=timezone.utc).strftime("%Y-%m-%d")
        # rank for the UTC date of the hour's close (00:00-based day)
        rank = self.ranks.get(date_str)
        tier = tier_from_rank(rank) if rank else 1
        return {"i": i, "D": D, "b": b, "n": n, "kind": kind, "lvl": lvl,
                "vwap": vwap, "atr_abs": float(self.atr14[i]),
                "rsi": rsi_exact, "p_long": float(self.p_long_arr[i]),
                "vol_factor": vol_factor, "dir_long": dir_long,
                "dir_short": dir_short, "p90_long": p90_long,
                "p90_short": p90_short, "obs": obs,
                "rev_long": rev_long, "rev_short": rev_short,
                "rank": rank, "tier": tier,
                "vol7d": self.vol7d.get(date_str),
                "date": date_str}

    # ------------------------------------------------------- 15m tail
    def eval_price(self, st, price):
        """The price-dependent tail of scan_contract, transcribed exactly.
        Returns (event_dict_or_None, diag_dict)."""
        kind, lvl, n = st["kind"], st["lvl"], st["n"]
        long_score = 0.0
        short_score = 0.0
        if kind == "S" and price >= lvl * 0.999:
            long_score += 30
        elif kind == "R" and price <= lvl * 1.001:
            short_score += 30
        elif price > st["vwap"]:
            long_score += 15
        else:
            short_score += 15
        rsi = st["rsi"]
        if rsi > 55:
            long_score += 20
        elif rsi < 45:
            short_score += 20
        else:
            long_score += 10
            short_score += 10
        # Funding/OI 15%: funding 0, oi_change 0 -> else branch, both +7.
        long_score += 7
        short_score += 7
        p_long = st["p_long"]
        applied = False
        if p_long is not None and not math.isnan(p_long) and self.ml_edge_ok:
            long_score += min(35.0, p_long * 35)
            short_score += min(35.0, (1 - p_long) * 35)
            applied = True
        side = "LONG" if long_score >= short_score else "SHORT"
        conf = max(long_score, short_score)
        # funding guardrail never fires (funding = 0)
        if not applied:
            conf = min(conf, 65.0)
        has_anchor = lvl is not None
        conf = g.anchor_cap(conf, n, has_anchor)
        if not has_anchor:
            bias = "NEUTRAL"
        elif (kind == "S" and price >= lvl) or (kind == "R" and price > lvl):
            bias = "LONG"
        else:
            bias = "SHORT"
        direction = 1 if side == "LONG" else -1
        dir_move = st["dir_long"] if side == "LONG" else st["dir_short"]
        net_move = max(0.0, dir_move - 0.15)  # 0.15% fees, spread 0, funding 0
        atr_pct_p = st["atr_abs"] / price * 100 if price else 0
        p90 = st["p90_long"] if side == "LONG" else st["p90_short"]
        sl_v3 = max(1.5 * atr_pct_p, p90 + 0.5 * atr_pct_p, 0.5)
        sl_dist = sl_v3 * st["vol_factor"]
        sl = price * (1 - direction * sl_dist / 100)
        step = 1 if price < 100 else (25 if price < 1000 else 500)
        if direction == -1:
            nxt = math.ceil(sl / step) * step
            if 0 <= (nxt - sl) / sl * 100 <= 0.5:
                sl = nxt * 1.0025
        else:
            nxt = math.floor(sl / step) * step
            if 0 <= (sl - nxt) / sl * 100 <= 0.5:
                sl = nxt * 0.9975
        sl_dist = abs(sl / price - 1) * 100
        ob_cand, ob_zone = ob_select(st["obs"], side, price, st["atr_abs"])
        ratio_bar = g.TIERS[st["tier"]]["ratio"]
        sl, ob_used, ob_gap = g.apply_ob_stop(
            side, price, sl, ob_cand, ob_zone, net_move, ratio_bar)
        sl_dist = abs(sl / price - 1) * 100
        _ob_dist, ob_x, late, _reason = g.ob_lateness(
            side, price, ob_zone, net_move)
        tp1 = price * (1 + direction * 1.5 * sl_dist / 100)
        tp2 = price * (1 + direction * 2.5 * sl_dist / 100)
        rule = g.TIERS[st["tier"]]
        g_anchor = bool(has_anchor and n <= 168)
        g_conf = conf >= rule["conf"]
        g_exp = dir_move >= rule["exp"]
        g_ratio = (net_move / sl_dist >= rule["ratio"]) if sl_dist else False
        g_bias = bias == "NEUTRAL" or side == bias
        rev = st["rev_long"] if side == "LONG" else st["rev_short"]
        g_rev = not rev["block"]
        g_late = not late
        passed = (g_anchor and g_conf and g_exp and g_ratio and g_bias
                  and g_rev and g_late)
        diag = {"side": side, "conf": round(conf, 1), "conf_raw": conf,
                "exp_move": round(dir_move, 2), "net_move": round(net_move, 2),
                "ratio": round(net_move / sl_dist, 2) if sl_dist else 0,
                "sl_dist": round(sl_dist, 2), "N": n,
                "anchor_kind": kind, "anchor_level": lvl,
                "bias": bias, "tier": st["tier"], "rank": st["rank"],
                "vol7d": st["vol7d"], "rev_score": rev["score"],
                "rev_block": bool(rev["block"]),
                "ob_x": ob_x, "late_block": bool(late),
                "ob_used": bool(ob_used), "ob_gap": bool(ob_gap),
                "ml_applied": bool(applied), "p_long": p_long,
                "gates": {"anchor": g_anchor, "conf": g_conf, "exp": g_exp,
                          "ratio": g_ratio, "bias": g_bias,
                          "reversal": g_rev, "late": g_late}}
        if applied and self.acc is not None:
            tp1_dist = 1.5 * sl_dist
            ev = (self.acc * tp1_dist - (1 - self.acc) * sl_dist
                  - 0.0)  # funding_cost 0
            diag["expectancy_pct"] = round(ev, 2)
            diag["ev_ok"] = bool(ev > 0)
        else:
            diag["expectancy_pct"] = None
            diag["ev_ok"] = None
        if not passed:
            return None, diag
        swing = g.prior_daily_swing(
            self.daily_dicts[:st["D"] + 1], direction, tp2)
        tp3, tp3_source = g.tp3_level(price, direction, dir_move, sl_dist,
                                      swing)
        diag["tp3_source"] = tp3_source
        diag["tp3_swing"] = swing
        event = {"side": side, "entry": float(price), "sl": float(sl),
                 "tp1": float(tp1), "tp2": float(tp2), "tp3": float(tp3),
                 "lev": 20}
        return event, diag

    def run(self, out_path, diag_path, summary_path):
        t0 = time.time()
        t15_close = self.t15 + 900_000
        mask = (t15_close > C.TRADE_START_MS) & (t15_close <= C.TRADE_END_MS)
        idx15 = np.where(mask)[0]
        closes_1h = self.t1 + HOUR_MS
        hour_idx = np.searchsorted(closes_1h, t15_close[idx15],
                                   side="right") - 1
        events = []
        cur_i = None
        st = None
        dfh = open(diag_path, "w")
        for k, j in enumerate(idx15):
            i = int(hour_idx[k])
            if i != cur_i:
                st = self.hour_state(i)
                cur_i = i
            price = float(self.c15[j])
            T = int(t15_close[j])
            ev, dg = self.eval_price(st, price)
            self.diag["evals"] += 1
            for gate in ("anchor", "conf", "exp", "ratio", "bias",
                         "reversal", "late"):
                if not dg["gates"][gate]:
                    self.diag["fail_" + gate] += 1
            if ev is not None:
                ts = datetime.fromtimestamp(T / 1000,
                                            tz=timezone.utc).strftime(
                                                "%Y-%m-%dT%H:%M:%SZ")
                rec = {"ts": ts, "coin": self.coin, **ev}
                events.append(rec)
                dg["ts"] = ts
                dg["entry"] = ev["entry"]
                dg["sl"] = ev["sl"]
                dg["tp1"] = ev["tp1"]
                dg["tp2"] = ev["tp2"]
                dg["tp3"] = ev["tp3"]
                dfh.write(json.dumps(dg) + "\n")
                self.diag["events"] += 1
                self.diag["long" if ev["side"] == "LONG" else "short"] += 1
                if dg.get("ev_ok") is False:
                    self.diag["events_fail_ev"] += 1
                if dg["ob_used"]:
                    self.diag["events_ob_used"] += 1
                if dg["ob_gap"]:
                    self.diag["events_ob_gap"] += 1
            if (k + 1) % 10000 == 0:
                print(f"  {self.coin}: {k + 1}/{len(idx15)} 15m candles, "
                      f"{self.diag['events']} events", flush=True)
        dfh.close()
        with open(out_path, "w") as fh:
            for rec in events:
                fh.write(json.dumps(rec) + "\n")
        self.diag["seconds"] = round(time.time() - t0, 1)
        self.diag["evals_15m"] = int(len(idx15))
        with open(summary_path, "w") as fh:
            json.dump(self.diag, fh, indent=1)
        print(f"{self.coin}: {self.diag['evals']} evals, "
              f"{self.diag['events']} events "
              f"(LONG {self.diag['long']}, SHORT {self.diag['short']}) "
              f"in {self.diag['seconds']}s", flush=True)
        return self.diag


def compute_ranks():
    """Trailing-7d USD volume per coin per UTC date (last 7 COMPLETED
    daily candles), ranked across the 24 coins (1 = highest).
    Returns (ranks, vol7d): dicts coin -> {date_str: value}."""
    data = {}
    for coin in C.COINS:
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        data[coin] = d
    # all UTC dates in the trading window
    dates = []
    cur = C.TRADE_START_MS
    while cur <= C.TRADE_END_MS:
        dates.append(datetime.fromtimestamp(cur / 1000,
                                            tz=timezone.utc).strftime("%Y-%m-%d"))
        cur += DAY_MS
    ranks = {coin: {} for coin in C.COINS}
    vol7d = {coin: {} for coin in C.COINS}
    for date in dates:
        # last completed day before 00:00 UTC on `date` is date-1
        vals = {}
        for coin in C.COINS:
            d = data[coin]
            td = d["td"]
            # daily index of the day BEFORE `date` (00:00 open)
            target = (datetime.strptime(date, "%Y-%m-%d")
                      .replace(tzinfo=timezone.utc).timestamp() * 1000 - DAY_MS)
            k = int(np.searchsorted(td, target, side="left"))
            assert td[k] == target, (coin, date)
            v7 = float(np.sum(d["cd"][k - 6:k + 1] * d["vd"][k - 6:k + 1]))
            vals[coin] = v7
            vol7d[coin][date] = v7
        order = sorted(vals, key=lambda co: -vals[co])
        for r, co in enumerate(order, start=1):
            ranks[co][date] = r
    return ranks, vol7d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", nargs="*", default=C.COINS)
    args = ap.parse_args()
    ranks, vol7d = compute_ranks()
    print("ranks computed; sample 2025-07-01:",
          {c: ranks[c]["2025-07-01"] for c in C.COINS[:6]}, flush=True)
    # majors' vol_ratio arrays (index-aligned hourly grids)
    majors_vr = {}
    t1_ref = None
    for m in ("BTC", "ETH", "BNB"):
        d = np.load(os.path.join(C.PREP, f"{m}.npz"))
        majors_vr[m] = d["vol_ratio"]
        if t1_ref is None:
            t1_ref = d["t1"]
        assert np.array_equal(d["t1"][:len(t1_ref)], t1_ref), m
    for coin in args.coins:
        d = np.load(os.path.join(C.PREP, f"{coin}.npz"))
        assert np.array_equal(d["t1"][:len(t1_ref)], t1_ref), coin
        b = CoinBuilder(coin, majors_vr, ranks[coin], vol7d[coin])
        b.run(os.path.join(HERE, f"events_{coin}.jsonl"),
              os.path.join(HERE, f"diag_{coin}.jsonl"),
              os.path.join(HERE, f"diag_{coin}_summary.json"))


if __name__ == "__main__":
    main()
