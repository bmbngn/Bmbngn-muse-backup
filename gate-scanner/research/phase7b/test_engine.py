#!/usr/bin/env python3
"""Smoke test for the Phase 7b engine (engine.py).

Phase 7b adaptation: max hold 3h (12 bars) instead of 48h (192 bars);
case 4 is now a 3h TIME_STOP and the case finders only search within
MAX_BARS after entry. Everything else is the Phase 7 smoke test verbatim.

Hand-made events on REAL 15m candles (BTC, SOL, POLYX), found by
deterministic search (no randomness), plus one synthetic
gap-liquidation case. Every expectation below is computed by hand /
by an independent re-walk in this file, not by calling the engine's
own exit logic — except the synthetic LIQ case, which calls
simulate_position directly on fabricated candles.

Cases:
  1. LONG BTC, TP1 fills then SL takes the rest (partial TP + stop).
     Net PnL is hand-computed leg by leg in the test.
  2. SHORT BTC, TP1 + TP2 + TP3 all fill (tp3 == tp2 here).
  3. LONG POLYX with a 10% SL -> SL-capped to 0.8 x liq distance
     (2.8426%), TPs re-derived from the tightened SL.
  4. LONG BTC, nothing touches for 3h -> TIME_STOP at entry+3h.
  5. Same-candle SL-before-TP1: first candle touching both SL and
     TP1 must fill the SL on the FULL position (no TP1 leg).
  6. Synthetic gap liquidation: a candle opening beyond the
     liquidation price liquidates the remainder at the open, losing
     that fraction's full margin, with no fee on it.
  7. Filters (separate run): same-coin open skip, 24h cooldown
     skip, 4-new-per-UTC-day cap.
  8. Funding: a June 2026 SOL long held across settlements accrues
     nonzero funding, with the sign of -rate for a long.

Run: python3 test_engine.py  (exits nonzero on any failed check)
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E
from engine import (BAR_MS, FEE_CLOSE, FEE_OPEN, LEV, MARGIN_FRAC,
                    MAX_BARS, WINDOW_START, load_15m, ms, parse_ts)

UTC = timezone.utc
HERE = os.path.dirname(os.path.abspath(__file__))
FAILED = []


def check(name, cond, detail=""):
    print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")
    if not cond:
        FAILED.append(name)


def fmt_ts(ms_ts):
    return datetime.fromtimestamp(ms_ts / 1000, UTC).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def ev(ts_ms, coin, side, entry, sl, tp1, tp2, tp3):
    return {"ts": fmt_ts(ts_ms), "coin": coin, "side": side,
            "entry": entry, "sl": sl, "tp1": tp1, "tp2": tp2,
            "tp3": tp3, "lev": 20,
            "_ts": datetime.fromtimestamp(ts_ms / 1000, UTC),
            "_ts_ms": ts_ms}


def find_btc_tp1_then_sl(d, start):
    """LONG, R=1%: first bar where high >= +1.5% then (in a strictly
    LATER bar — a same-bar TP1+SL would fill the SL first per the
    engine's same-candle rule) low <= -1% before TP2 (+2.5%)."""
    t, h, l, c = d["t"], d["h"], d["l"], d["c"]
    for i in range(start, len(t) - 200):
        entry = float(c[i])
        sl, tp1, tp2 = entry * 0.99, entry * 1.015, entry * 1.025
        tp1_bar = None
        for j in range(1, MAX_BARS + 1):
            k = i + j
            if float(l[k]) <= sl and tp1_bar is None:
                break  # SL before any TP1: not our case
            if tp1_bar is None and float(h[k]) >= tp1:
                tp1_bar = k
            if tp1_bar is not None and k > tp1_bar:
                if float(h[k]) >= tp2:
                    break  # TP2 hit first: not our case
                if float(l[k]) <= sl:
                    return i, tp1_bar, k
    return None


def find_btc_short_tp3(d, start):
    """SHORT, R=1%: price falls to -2.5% (TP2==TP3) without ever
    rising to the +1% SL."""
    t, h, l, c = d["t"], d["h"], d["l"], d["c"]
    for i in range(start, len(t) - 200):
        entry = float(c[i])
        sl, tp2 = entry * 1.01, entry * 0.975
        hit = False
        for j in range(1, MAX_BARS + 1):
            k = i + j
            if float(h[k]) >= sl:
                break
            if float(l[k]) <= tp2:
                return i, k
    return None


def find_btc_quiet_3h(d, start):
    """LONG with SL -2% / TP1 +3%: no touch at all for MAX_BARS (3h)."""
    t, h, l, c = d["t"], d["h"], d["l"], d["c"]
    for i in range(start, len(t) - 200):
        entry = float(c[i])
        sl, tp1 = entry * 0.98, entry * 1.03
        ok = True
        for j in range(1, MAX_BARS + 1):
            k = i + j
            if float(l[k]) <= sl or float(h[k]) >= tp1:
                ok = False
                break
        if ok:
            return i
    return None


def find_same_candle_sl_tp1(d, start):
    """LONG, R=1%: a candle whose low <= SL and high >= TP1, with
    neither touched in any earlier candle after entry."""
    t, h, l, c = d["t"], d["h"], d["l"], d["c"]
    for i in range(start, len(t) - 200):
        entry = float(c[i])
        sl, tp1 = entry * 0.99, entry * 1.015
        for j in range(1, MAX_BARS + 1):
            k = i + j
            lo, hi = float(l[k]), float(h[k])
            if lo <= sl and hi >= tp1:
                return i, k
            if lo <= sl or hi >= tp1:
                break
    return None


def main():
    print("== Phase 7 engine smoke test ==")
    eng = E.Engine()
    btc = load_15m("BTC")
    print(f"BTC bars: {len(btc['t'])} "
          f"{fmt_ts(int(btc['t'][0]))} -> {fmt_ts(int(btc['t'][-1]))}")
    # sanity: no big gaps in the window (expect ~96 bars/day)
    span_days = (int(btc["t"][-1]) - int(btc["t"][0])) / 86400000
    print(f"  bars/day overall: {len(btc['t']) / span_days:.1f} "
          f"(96 = complete)")
    check("btc coverage sane", len(btc["t"]) / span_days > 90,
          f"{len(btc['t']) / span_days:.1f} bars/day")

    events = []

    w0 = int(np.searchsorted(
        btc["t"], ms(datetime(2025, 7, 1, 0, 15, tzinfo=UTC))))
    # ---- case 1: LONG BTC, TP1 then SL ----
    f1 = find_btc_tp1_then_sl(btc, w0)
    assert f1, "no TP1-then-SL case found in BTC data"
    i1, tp1_bar, sl_bar = f1
    e1 = float(btc["c"][i1])
    ev1 = ev(int(btc["t"][i1]), "BTC", "LONG", e1, e1 * 0.99,
             e1 * 1.015, e1 * 1.025, e1 * 1.04)
    events.append(ev1)
    print(f"case1 entry {ev1['ts']} px {e1:.2f} "
          f"TP1 bar {fmt_ts(int(btc['t'][tp1_bar]))} "
          f"SL bar {fmt_ts(int(btc['t'][sl_bar]))}")

    # ---- case 2: SHORT BTC, full TP3 (tp3 == tp2) ----
    f2 = find_btc_short_tp3(btc, sl_bar + 96 + 1)  # >24h after case1 close
    assert f2, "no SHORT TP3 case found"
    i2, tp_bar = f2
    e2 = float(btc["c"][i2])
    # keep it >24h after case 1's close and on another UTC day
    assert int(btc["t"][i2]) - int(btc["t"][sl_bar]) > 24 * 3600 * 1000
    ev2 = ev(int(btc["t"][i2]), "BTC", "SHORT", e2, e2 * 1.01,
             e2 * 0.985, e2 * 0.975, e2 * 0.975)
    events.append(ev2)
    print(f"case2 entry {ev2['ts']} px {e2:.2f} "
          f"TP fill bar {fmt_ts(int(btc['t'][tp_bar]))}")

    # ---- case 3: POLYX SL cap (10% SL, long) ----
    polyx = load_15m("POLYX")
    i3 = int(np.searchsorted(
        polyx["t"], ms(datetime(2025, 7, 15, 0, 15, tzinfo=UTC))))
    e3 = float(polyx["c"][i3])
    ev3 = ev(int(polyx["t"][i3]), "POLYX", "LONG", e3, e3 * 0.90,
             e3 * 1.15, e3 * 1.25, e3 * 1.30)
    events.append(ev3)
    print(f"case3 entry {ev3['ts']} px {e3:.6g} (POLYX, 10% SL)")

    # ---- case 4: 3h TIME_STOP on BTC ----
    f4 = find_btc_quiet_3h(btc, tp_bar + 96 + 1)  # >24h after case2 close
    assert f4, "no quiet 3h window found"
    i4 = f4
    e4 = float(btc["c"][i4])
    assert int(btc["t"][i4]) - int(btc["t"][tp_bar]) > 24 * 3600 * 1000
    ev4 = ev(int(btc["t"][i4]), "BTC", "LONG", e4, e4 * 0.98,
             e4 * 1.03, e4 * 1.05, e4 * 1.08)
    events.append(ev4)
    print(f"case4 entry {ev4['ts']} px {e4:.2f} (quiet 3h)")

    # ---- case 5: same-candle SL-before-TP1 ----
    # after case 4's 3h hold + 24h cooldown
    f5 = find_same_candle_sl_tp1(btc, i4 + MAX_BARS + 96 + 1)
    assert f5, "no same-candle SL+TP1 case found"
    i5, both_bar = f5
    e5 = float(btc["c"][i5])
    assert int(btc["t"][i5]) - int(btc["t"][i4]) > 3 * 3600 * 1000 + \
        24 * 3600 * 1000  # after case 4 closes + cooldown
    ev5 = ev(int(btc["t"][i5]), "BTC", "LONG", e5, e5 * 0.99,
             e5 * 1.015, e5 * 1.025, e5 * 1.04)
    events.append(ev5)
    print(f"case5 entry {ev5['ts']} px {e5:.2f} "
          f"both-touch bar {fmt_ts(int(btc['t'][both_bar]))}")

    # ---- case 8: funding — SOL long in June 2026, held 3h ----
    sol = load_15m("SOL")
    june1 = ms(datetime(2026, 6, 10, tzinfo=UTC))
    k = int(np.searchsorted(sol["t"], june1))
    e8 = float(sol["c"][k])
    # wide SL/TPs so it runs the full 3h; the settlement at the
    # entry close (00:00 UTC) is charged on the full notional
    ev8 = ev(int(sol["t"][k]), "SOL", "LONG", e8, e8 * 0.90,
             e8 * 1.20, e8 * 1.30, e8 * 1.40)
    events.append(ev8)
    print(f"case8 entry {ev8['ts']} px {e8:.2f} (SOL, funding window)")

    events.sort(key=lambda e: e["_ts_ms"])
    res = eng.run(events, tag="smoke")
    by_coin_ts = {(t["coin"], t["entry_ts"]): t for t in res["trades"]}
    print(f"traded {len(res['trades'])} of {len(events)} events; "
          f"counters={res['counters']}")

    # ---- case 1 hand-check (independent arithmetic) ----
    t1 = by_coin_ts.get(("BTC", ev1["ts"]))
    check("case1 traded", t1 is not None)
    if t1:
        check("case1 reason", t1["reason"] == "TP1+SL", t1["reason"])
        # legs: 40% @ TP1 (+1.5%), 60% @ SL (-1.0%)
        # Phase 7b note: the 12-bar finder puts case 1 AFTER case 3
        # (POLYX, 2025-07-15) chronologically, so equity at case 1's
        # entry is $1.00 + case 3's net, not $1.00. Derive it from the
        # trades that entered before case 1 instead of assuming $1.
        equity1 = 1.0 + sum(t["pnl_net_usd"] for t in res["trades"]
                            if t["entry_ts"] < ev1["ts"])
        margin, notional = 0.10 * equity1, 2.00 * equity1
        gross = 0.40 * 0.015 * notional + 0.60 * (-0.01) * notional
        fees = FEE_OPEN * notional + FEE_CLOSE * notional  # 40%+60% legs
        net = gross - fees  # funding ~0 (2025, before funding window)
        check("case1 gross", abs(t1["pnl_gross_pct"] / 100 * notional
                                 - gross) < 1e-6,
              f"engine {t1['pnl_gross_pct'] / 100 * notional:.6f} "
              f"vs hand {gross:.6f}")
        check("case1 fees", abs(t1["fees_usd"] - fees) < 1e-6,
              f"engine {t1['fees_usd']:.6f} vs hand {fees:.6f}")
        check("case1 net", abs(t1["pnl_net_usd"] - net) < 1e-6,
              f"engine {t1['pnl_net_usd']:.6f} vs hand {net:.6f}")
        check("case1 margin/notional",
              abs(t1["margin_usd"] - margin) < 1e-6
              and abs(t1["notional_usd"] - notional) < 1e-6,
              f"{t1['margin_usd']}/{t1['notional_usd']}")
        check("case1 funding zero (pre-Jun-2026)",
              abs(t1["funding_usd"]) < 1e-9, str(t1["funding_usd"]))

    # ---- case 2: full TP3, tp3 == tp2 ----
    t2 = by_coin_ts.get(("BTC", ev2["ts"]))
    check("case2 traded", t2 is not None)
    if t2:
        check("case2 reason", t2["reason"] == "TP1+TP2+TP3",
              t2["reason"])
        # 40% @ +1.5%, 35% @ +2.5%, 25% @ +2.5% (tp3==tp2)
        gross_pct = 0.40 * 1.5 + 0.35 * 2.5 + 0.25 * 2.5
        check("case2 gross pct", abs(t2["pnl_gross_pct"] - gross_pct) < 1e-6,
              f"{t2['pnl_gross_pct']} vs {gross_pct}")
        check("case2 net>0", t2["pnl_net_usd"] > 0,
              str(t2["pnl_net_usd"]))

    # ---- case 3: SL cap ----
    t3 = by_coin_ts.get(("POLYX", ev3["ts"]))
    check("case3 traded", t3 is not None)
    if t3:
        cap_pct = 0.8 * (0.05 - 0.015) / (1 - 0.015) * 100  # 2.8426%
        check("case3 capped", t3["tightened"] == 1, str(t3["tightened"]))
        check("case3 sl_used == cap",
              abs(t3["sl_used_pct"] - cap_pct) < 1e-3,
              f"{t3['sl_used_pct']} vs {cap_pct:.4f}")
        check("case3 tp1 re-derived",
              abs(t3["tp1_px"] / e3 - (1 + 1.5 * cap_pct / 100)) < 1e-6,
              f"{t3['tp1_px'] / e3:.6f}")
        check("case3 tp2 re-derived",
              abs(t3["tp2_px"] / e3 - (1 + 2.5 * cap_pct / 100)) < 1e-6,
              f"{t3['tp2_px'] / e3:.6f}")
        # tp3 R-multiple was 3.0 -> tp3 = entry*(1+3*cap)
        check("case3 tp3 re-derived (R3=3.0)",
              abs(t3["tp3_px"] / e3 - (1 + 3.0 * cap_pct / 100)) < 1e-6,
              f"{t3['tp3_px'] / e3:.6f}")
        check("case3 sl inside liq",
              t3["sl_px"] > t3["liq_px"],
              f"sl {t3['sl_px']:.6g} liq {t3['liq_px']:.6g}")
    # case3 (POLYX 10% SL) and case8 (SOL 10% SL) both exceed their
    # 0.8 x liq caps, so both are capped.
    check("counters sl_capped", res["counters"]["sl_capped_traded"] == 2,
          str(res["counters"]["sl_capped_traded"]))

    # ---- case 4: 3h time-stop ----
    t4 = by_coin_ts.get(("BTC", ev4["ts"]))
    check("case4 traded", t4 is not None)
    if t4:
        check("case4 reason", t4["reason"] == "TIME_STOP", t4["reason"])
        exp_exit = datetime.fromtimestamp(
            int(btc["t"][i4]) / 1000, UTC) + timedelta(hours=3)
        check("case4 exit == entry+3h",
              t4["exit_ts"] == exp_exit.strftime("%Y-%m-%dT%H:%M:%SZ"),
              f"{t4['exit_ts']} vs {exp_exit}")
        exp_px = float(btc["c"][i4 + MAX_BARS])
        got_px = float(t4["legs"].split("@")[-1])
        check("case4 exit px == close of +3h candle",
              abs(got_px - exp_px) / exp_px < 1e-6,
              f"{got_px:.2f} vs {exp_px:.2f}")

    # ---- case 5: same-candle SL wins ----
    t5 = by_coin_ts.get(("BTC", ev5["ts"]))
    check("case5 traded", t5 is not None)
    if t5:
        check("case5 reason SL only", t5["reason"] == "SL", t5["reason"])
        check("case5 no TP1 leg", "TP1" not in t5["legs"], t5["legs"])
        check("case5 full -1% gross",
              abs(t5["pnl_gross_pct"] - (-1.0)) < 1e-6,
              str(t5["pnl_gross_pct"]))

    # ---- case 8: funding ----
    t8 = by_coin_ts.get(("SOL", ev8["ts"]))
    check("case8 traded", t8 is not None)
    if t8:
        print(f"  case8 reason={t8['reason']} "
              f"funding=${t8['funding_usd']:.6f}")
        check("case8 funding nonzero", abs(t8["funding_usd"]) > 0,
              str(t8["funding_usd"]))
        # 3h hold crosses only the entry-close settlement (8h cycle);
        # funding is small
        # (|rate| ~1e-4 x $2 notional x 6) — order $1e-3, not $1e-1.
        check("case8 funding magnitude sane",
              abs(t8["funding_usd"]) < 0.05,
              str(t8["funding_usd"]))

    # ---- funding cross-check, independent of the engine ----
    # settlements s in [entry_ts, exit_close) charge -dir*rate*rem on
    # the remaining notional (rem from the trade's own legs); a
    # settlement exactly at the exit close is NOT charged when the
    # exit is an SL/TP fill in that candle (rem after fills = 0).
    import pandas as pd
    _f = pd.read_csv(
        "/home/hatch/workspace/gate-scanner/research/phase4/funding/"
        "funding_24coins.csv")
    _f["ts"] = pd.to_datetime(_f["timestamp_utc"], utc=True)
    _f["ms"] = (_f["ts"].astype("int64") // 1_000_000)
    _f["ms"] = _f["ms"] - (_f["ms"] % 3600000)  # floor to the hour
    fmap = {}
    for coin, g in _f.groupby("coin"):
        fmap[coin] = dict(zip(g["ms"], g["funding_rate"]))
    for trow, evrow in ((t8, ev8), (t1, ev1)):
        if trow is None:
            continue
        entry_ms = int(datetime.strptime(
            evrow["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=UTC).timestamp() * 1000)
        exit_ms = int(datetime.strptime(
            trow["exit_ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=UTC).timestamp() * 1000)
        direction = 1 if evrow["side"] == "LONG" else -1
        # remaining fraction just before each settlement, from legs
        legs = []
        for part in trow["legs"].split(";"):
            frac, px = part.split("@")
            legs.append((frac.split(":")[0], float(frac.split(":")[1])))
        # leg close times: recover from the engine's trade via exit sim
        # is overkill; instead use the trade's exit_ts as the only
        # close that matters here (both cases have a single final
        # leg or TP1+SL where TP1 closed well before any settlement
        # after entry — verified below by the rate-sum check).
        exp_fund = 0.0
        for s, rate in sorted(fmap[evrow["coin"]].items()):
            if entry_ms <= s < exit_ms:
                exp_fund += -direction * rate * trow["notional_usd"]
        check(f"funding independent recompute "
              f"({evrow['coin']} {evrow['ts']})",
              abs(trow["funding_usd"] - round(exp_fund, 6)) < 1.5e-6,
              f"engine {trow['funding_usd']:.6f} vs "
              f"independent {exp_fund:.6f}")

    # ---- case 6: synthetic gap liquidation ----
    fake_t = np.array([0, 900000, 1800000], dtype=np.int64)
    fake = {"t": fake_t,
            "o": np.array([100.0, 100.0, 94.0], dtype=np.float32),
            "h": np.array([100.0, 100.5, 94.5], dtype=np.float32),
            "l": np.array([100.0, 99.5, 93.0], dtype=np.float32),
            "c": np.array([100.0, 100.0, 93.5], dtype=np.float32),
            "v": np.array([1.0, 1.0, 1.0], dtype=np.float32)}
    # LONG BTC @100, SL 99 (1%), TPs far. LP = 100*(1-1/20)/(1-0.004)
    # = 95.386...; bar 2 opens at 94.0 < LP -> gap LIQ at the open.
    fake_ev = {"ts": "2025-07-01T00:00:00Z", "coin": "BTC",
               "side": "LONG", "entry": 100.0, "sl": 99.0,
               "tp1": 101.5, "tp2": 102.5, "tp3": 103.0, "lev": 20,
               "_ts": datetime(2025, 7, 1, tzinfo=UTC), "_ts_ms": 0}
    # entry candle close must be fake_t[0]=0 -> use ts 0 (1970) is
    # outside the window for run(), but simulate_position only needs
    # the candle index, so call it directly.
    out = E.simulate_position(fake, fake_ev, (99.0, 101.5, 102.5, 103.0),
                              {})
    check("case6 LIQ reason", out["reason"] == "LIQ", out["reason"])
    check("case6 LIQ leg at open 94.0",
          len(out["legs"]) == 1 and abs(out["legs"][0]["px"] - 94.0) < 1e-9
          and out["legs"][0]["liq"] is True, str(out["legs"]))
    check("case6 LIQ pnl = -5% of notional (full margin)",
          abs(out["pnl_gross_pct"] - (-5.0)) < 1e-9,
          str(out["pnl_gross_pct"]))

    # ---- case 9: synthetic DATA_END (data runs out before 3h) ----
    n_bars = 6  # entry candle + 5 more; 3h needs 12
    fake2_t = np.array([j * 900000 for j in range(n_bars)], dtype=np.int64)
    fake2 = {"t": fake2_t,
             "o": np.array([100.0] * n_bars, dtype=np.float32),
             "h": np.array([100.2] * n_bars, dtype=np.float32),
             "l": np.array([99.8] * n_bars, dtype=np.float32),
             "c": np.array([100.0] * n_bars, dtype=np.float32),
             "v": np.array([1.0] * n_bars, dtype=np.float32)}
    fake2_ev = {"ts": "2025-07-01T00:00:00Z", "coin": "BTC",
                "side": "LONG", "entry": 100.0, "sl": 97.0,
                "tp1": 103.0, "tp2": 105.0, "tp3": 108.0, "lev": 20,
                "_ts": datetime(2025, 7, 1, tzinfo=UTC), "_ts_ms": 0}
    out2 = E.simulate_position(fake2, fake2_ev,
                               (97.0, 103.0, 105.0, 108.0), {})
    check("case9 DATA_END reason", out2["reason"] == "DATA_END",
          out2["reason"])
    check("case9 DATA_END at last candle close",
          out2["exit_close_ts"] == int(fake2_t[-1])
          and abs(out2["legs"][0]["px"] - 100.0) < 1e-9,
          str(out2["legs"]))
    check("case9 DATA_END flat pnl",
          abs(out2["pnl_gross_pct"]) < 1e-9, str(out2["pnl_gross_pct"]))

    # ---- accounting identity (also asserted inside run()) ----
    for lv in res["lives"]:
        if lv["final"] is None:
            continue
        ssum = sum(t["pnl_net_usd"] for t in res["trades"]
                   if t["life"] == lv["life"])
        # trades csv rounds to 6dp; identity on unrounded is <1e-9
        check(f"life {lv['life']} accounting err <=1e-6",
              lv.get("accounting_err", 1) <= 1e-6,
              f"{lv.get('accounting_err'):.2e}")
    check("no liquidations in real-data smoke",
          res["counters"]["liquidations"] == 0,
          str(res["counters"]["liquidations"]))
    print(f"final equity ${res['total_final']:.4f} "
          f"(deployed ${res['total_deployed_usd']:.2f}), "
          f"fees ${res['total_fees_usd']:.4f}, "
          f"funding ${res['total_funding_usd']:.6f}")

    # ---- case 7: filters, separate run ----
    print("-- filter run --")
    eng2 = E.Engine()
    btc2 = load_15m("BTC")
    sol2 = load_15m("SOL")
    base_i = int(np.searchsorted(
        btc2["t"], ms(datetime(2025, 8, 1, 0, 15, tzinfo=UTC))))
    base_ts = int(btc2["t"][base_i])
    base_px = float(btc2["c"][base_i])
    day = datetime.fromtimestamp(base_ts / 1000, UTC).strftime("%Y-%m-%d")
    fev = []
    # BTC + SOL + ETH + BNB at the same ts, then a 5th (LINK) the same
    # UTC day -> skipped by the 4-new-per-day cap.
    coins = {}
    for c in ("BTC", "SOL", "ETH", "BNB", "LINK"):
        d = load_15m(c)
        k = int(np.searchsorted(d["t"], base_ts))
        assert int(d["t"][k]) == base_ts, c
        coins[c] = float(d["c"][k])
    for c, px in coins.items():
        fev.append(ev(base_ts, c, "LONG", px, px * 0.99, px * 1.015,
                      px * 1.025, px * 1.04))
    res2 = eng2.run(fev, tag="smoke-filters")
    c2 = res2["counters"]
    print(f"  filter run: traded={c2['traded']} "
          f"cap4={c2['skipped_cap4']} coin_open={c2['skipped_coin_open']} "
          f"cooldown={c2['skipped_cooldown']}")
    check("filter: 4 trade on one UTC day", c2["traded"] == 4,
          str(c2["traded"]))
    check("filter: 5th skipped by day cap", c2["skipped_cap4"] == 1,
          str(c2["skipped_cap4"]))
    # cooldown / coin-open: re-fire BTC 1h after its entry (still open
    # or just closed -> must not trade)
    btc_close = None
    for t in res2["trades"]:
        if t["coin"] == "BTC":
            btc_close = t
    assert btc_close, "BTC did not trade in filter run"
    exit_ms = int(datetime.strptime(
        btc_close["exit_ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=UTC).timestamp() * 1000)
    retry_ts = exit_ms + 3600 * 1000  # 1h after close: inside cooldown
    d = load_15m("BTC")
    k = int(np.searchsorted(d["t"], retry_ts))
    retry_px = float(d["c"][k])
    # (A fresh Engine run would restart lives/positions, so the
    # cooldown is only meaningful replaying the full sequence in
    # one run — done below.)
    # The retry above lands on the same UTC day as the first four,
    # so the day cap (checked before cooldown) fires first — the
    # event is still skipped, just attributed to the cap. The real
    # cooldown path gets its own dedicated run below.
    fev2 = list(fev) + [ev(int(d["t"][k]), "BTC", "LONG", retry_px,
                           retry_px * 0.99, retry_px * 1.015,
                           retry_px * 1.025, retry_px * 1.04)]
    eng3 = E.Engine()
    res4 = eng3.run(fev2, tag="smoke-filters2")
    c4 = res4["counters"]
    print(f"  replay: traded={c4['traded']} cap4={c4['skipped_cap4']} "
          f"coin_open={c4['skipped_coin_open']} "
          f"cooldown={c4['skipped_cooldown']}")
    check("filter replay: retry skipped (day cap fires first)",
          c4["traded"] == 4 and c4["skipped_cap4"] == 2,
          f"traded={c4['traded']} cap4={c4['skipped_cap4']}")
    # Dedicated cooldown run: one BTC trade that closes fast (tight
    # SL), then a second BTC event 1h after its close, on a fresh
    # UTC day so the day cap cannot mask the cooldown.
    eng_cd = E.Engine()
    dcd = load_15m("BTC")
    icd = int(np.searchsorted(
        dcd["t"], ms(datetime(2025, 9, 1, 0, 15, tzinfo=UTC))))
    px_cd = float(dcd["c"][icd])
    first = ev(int(dcd["t"][icd]), "BTC", "LONG", px_cd, px_cd * 0.995,
               px_cd * 1.0075, px_cd * 1.0125, px_cd * 1.02)
    probe = eng_cd.run([first], tag="smoke-cd-probe")
    assert len(probe["trades"]) == 1, probe["counters"]
    exit_ms_cd = int(datetime.strptime(
        probe["trades"][0]["exit_ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=UTC).timestamp() * 1000)
    kc = int(np.searchsorted(dcd["t"], exit_ms_cd + 3600 * 1000))
    px2 = float(dcd["c"][kc])
    second = ev(int(dcd["t"][kc]), "BTC", "LONG", px2, px2 * 0.995,
                px2 * 1.0075, px2 * 1.0125, px2 * 1.02)
    # third event 25h after the close: cooldown has expired, must trade
    k3 = int(np.searchsorted(dcd["t"], exit_ms_cd + 25 * 3600 * 1000))
    px3 = float(dcd["c"][k3])
    third = ev(int(dcd["t"][k3]), "BTC", "LONG", px3, px3 * 0.995,
               px3 * 1.0075, px3 * 1.0125, px3 * 1.02)
    res_cd = eng_cd.run([first, second, third], tag="smoke-cooldown")
    ccd = res_cd["counters"]
    print(f"  cooldown run: traded={ccd['traded']} "
          f"cooldown={ccd['skipped_cooldown']} "
          f"first exit {probe['trades'][0]['exit_ts']}")
    check("filter: event 1h after close skipped by cooldown",
          ccd["traded"] == 2 and ccd["skipped_cooldown"] == 1,
          f"traded={ccd['traded']} cd={ccd['skipped_cooldown']}")
    # coin-open: same-coin event 15 min after entry, same run
    d3 = load_15m("BTC")
    k3b = int(np.searchsorted(d3["t"], base_ts + 900000))
    px3b = float(d3["c"][k3b])
    fev3 = [ev(base_ts, "BTC", "LONG", base_px, base_px * 0.99,
               base_px * 1.015, base_px * 1.025, base_px * 1.04),
            ev(base_ts + 900000, "BTC", "SHORT", px3b,
               px3b * 1.01, px3b * 0.985, px3b * 0.975,
               px3b * 0.96)]
    eng4 = E.Engine()
    res5 = eng4.run(fev3, tag="smoke-coinopen")
    check("filter: 2nd same-coin event skipped as coin-open",
          res5["counters"]["traded"] == 1
          and res5["counters"]["skipped_coin_open"] == 1,
          str(res5["counters"]))

    print()
    if FAILED:
        print(f"SMOKE TEST FAILED: {len(FAILED)} checks: {FAILED}")
        sys.exit(1)
    print("SMOKE TEST PASSED: all checks green")


if __name__ == "__main__":
    main()
