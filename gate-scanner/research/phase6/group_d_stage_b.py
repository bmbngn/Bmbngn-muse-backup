#!/usr/bin/env python3
"""Phase 6 group D — stage B: score S1-control + W-A/W-B/W-C on the 3-slot
grid from the stage-A cache, run exits + simulation, write outputs.
Paper only. Run: venv python group_d_stage_b.py
"""
import json, math, os, sys
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bakeoff as B  # noqa: E402
import gate_scan as g  # noqa: E402

UTC = timezone.utc
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
OUT = HERE
COINS = B.COINS
TRIPLES = B.TRIPLES
START = B.START
LAST_ENTRY = B.LAST_ENTRY
FEE = B.FEE


def ms(dt):
    return int(dt.timestamp() * 1000)


def load_cache(coin):
    z = np.load(os.path.join(CACHE, f"{coin}.npz"))
    return {k: z[k] for k in z.files}


def build_s5_signals(caches):
    """Triple-sweep fade signals per coin (signal time = 15m bar close),
    verbatim bakeoff S5 detection, window extended 3 days before START so
    the first Jul-1 slots have a full 24h pattern lookback."""
    t0, t1 = ms(START - timedelta(days=3)), ms(LAST_ENTRY)
    out = {c: {"long": [], "short": []} for c in COINS}
    for triple in TRIPLES:
        for fade in ("long", "short"):
            ev = []
            for c in triple:
                key = "s5ev_long" if fade == "long" else "s5ev_short"
                ev.append(caches[c][key])
            times0 = caches[triple[0]]["m15_t"]
            seen = set()
            for a in ev[0]:
                if not (t0 <= times0[a] <= t1):
                    continue
                if a + 96 >= len(caches[triple[0]]["m15_t"]):
                    continue
                lasts, ok = [], True
                for ci in range(3):
                    arr = ev[ci]
                    lo = np.searchsorted(arr, a)
                    hi = np.searchsorted(arr, a + 12)
                    if hi <= lo:
                        ok = False
                        break
                    lasts.append(int(arr[hi - 1]))
                if not ok:
                    continue
                if max(lasts) - min(lasts) > 3:
                    continue
                key = tuple(lasts)
                if key in seen:
                    continue
                seen.add(key)
                for ci, coin in enumerate(triple):
                    b = lasts[ci]
                    sig_t = int(caches[coin]["m15_t"][b]) + 900 * 1000
                    out[coin][fade].append(sig_t)
    for c in COINS:
        out[c]["long"] = np.sort(np.array(out[c]["long"], dtype=np.int64))
        out[c]["short"] = np.sort(np.array(out[c]["short"], dtype=np.int64))
    return out


def count_in_window(arr, t_ms):
    """# of signal times in (t-24h, t]."""
    if len(arr) == 0:
        return 0
    hi = np.searchsorted(arr, t_ms, side="right")
    lo = np.searchsorted(arr, t_ms - 24 * 3600 * 1000, side="right")
    return int(hi - lo)


def vol_ratio_at(coin, t_ms):
    d = B.H1[coin]
    i = int(np.searchsorted(d["t"], t_ms))
    if i >= len(d["t"]) or d["t"][i] != t_ms:
        return 1.0
    return B.vol_ratio_np(d["c"][max(0, i - 999):i + 1])


def sl_tp_levels_slot(coin, i, atr_pct, side):
    """bakeoff.sl_tp_levels re-parameterised by 1h bar index i (not a daily
    row j): v3 wick stop x v10 vol factor, then v9 order-block stop."""
    d = B.H1[coin]
    c = d["c"]
    entry = float(c[i])
    atr = atr_pct / 100 * entry
    if side == "LONG":
        wicks = np.sort((c[max(0, i - 71):i + 1] - d["l"][max(0, i - 71):i + 1])
                        / c[max(0, i - 71):i + 1] * 100)
    else:
        wicks = np.sort((d["h"][max(0, i - 71):i + 1] - c[max(0, i - 71):i + 1])
                        / c[max(0, i - 71):i + 1] * 100)
    p90 = float(wicks[min(len(wicks) - 1, int(0.90 * len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    t_ms = int(d["t"][i])
    own = B.vol_ratio_np(c[max(0, i - 999):i + 1])
    mkt = float(np.mean([vol_ratio_at(k, t_ms) for k in ("BTC", "ETH", "BNB")]))
    vf = g.vol_factor(float(own), float(mkt))
    sl_dist = sl_v3 * vf
    s = c[max(24, i - 719):i + 1] / c[max(0, i - 743):i - 23] - 1
    if side == "LONG":
        dd = np.sort(s[s > 0])
        exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    else:
        dd = np.sort(-s[s < 0])
        exp_move = float(dd[len(dd) // 2] * 100) if len(dd) >= 50 else float(np.median(np.abs(s)) * 100)
    ob_used = False
    try:
        h4 = []
        for b in range(max(0, i - 999), i + 1, 4):
            seg = slice(b, min(b + 4, i + 1))
            if seg.stop - seg.start < 4:
                continue
            h4.append({"t": int(d["t"][b]), "o": float(d["o"][b]),
                       "h": float(np.max(d["h"][seg])),
                       "l": float(np.min(d["l"][seg])),
                       "c": float(d["c"][seg.stop - 1]),
                       "v": float(np.sum(d["v"][seg]))})
        direction = 1 if side == "LONG" else -1
        wick_sl = entry * (1 - direction * sl_dist / 100)
        ob_cand, ob_zone = g.ob_stop_for(side, entry, wick_sl, h4, atr)
        final_sl, ob_used, _gap = g.apply_ob_stop(side, entry, wick_sl, ob_cand,
                                                  ob_zone, exp_move, 1.0)
        sl_dist = abs(final_sl / entry - 1) * 100
    except Exception:
        pass
    R = sl_dist
    if side == "LONG":
        tp1 = entry * (1 + 1.5 * R / 100)
        tp2 = entry * (1 + 2.5 * R / 100)
        tp3 = entry * (1 + max(exp_move, 2.5 * R) / 100)
    else:
        tp1 = entry * (1 - 1.5 * R / 100)
        tp2 = entry * (1 - 2.5 * R / 100)
        tp3 = entry * (1 - max(exp_move, 2.5 * R) / 100)
    return sl_dist, exp_move, tp1, tp2, tp3, ob_used


# variant weights: (ml, sr, struct, funding_mode, downside, pattern, har_boost)
# funding_mode: "fund7" (+7 each), "none" (0); downside: 0/15; pattern: 0/15
VARIANTS = {
    "s1_3slot": dict(ml=35, sr=30, st=20, funding="fund7", downside=0, pattern=0, har=0),
    "wa": dict(ml=20, sr=25, st=40, funding="fund7", downside=0, pattern=0, har=0),
    "wb": dict(ml=35, sr=30, st=20, funding="none", downside=15, pattern=0, har=0),
    "wc": dict(ml=15, sr=20, st=25, funding="none", downside=15, pattern=15, har=10),
}


def score_row(v, r, C, s5, t_close_ms):
    """Score one slot row; returns dict with side/conf/pre-cap conf/flags.
    t_close_ms = close time of the entry bar (ms)."""
    p = float(C["p_long"][r])
    ok = bool(C["ml_ok"][r])
    price = float(C["close"][r])
    rsi_v = float(C["rsi"][r])
    W = VARIANTS[v]
    ml_long = ml_short = 0.0
    if ok and not np.isnan(p):
        ml_long = min(float(W["ml"]), p * W["ml"])
        ml_short = min(float(W["ml"]), (1 - p) * W["ml"])
    # S/R: live rule, weight-scaled (level branch = full weight, VWAP = half)
    K, LV, VW = int(C["anchor_K"][r]), float(C["anchor_LV"][r]), float(C["anchor_VW"][r])
    sr_long = sr_short = 0.0
    if K == 1 and price >= LV * 0.999:
        sr_long = float(W["sr"])
    elif K == 2 and price <= LV * 1.001:
        sr_short = float(W["sr"])
    elif price > VW:
        sr_long = float(W["sr"]) / 2
    else:
        sr_short = float(W["sr"]) / 2
    # structure (RSI)
    st_long = st_short = 0.0
    if rsi_v > 55:
        st_long = float(W["st"])
    elif rsi_v < 45:
        st_short = float(W["st"])
    else:
        st_long = st_short = float(W["st"]) / 2
    # funding slot or downside-rank slot
    fu_long = fu_short = 0.0
    if W["funding"] == "fund7":
        fu_long = fu_short = 7.0
    if W["downside"]:
        pd_ = float(C["p_down"][r])
        lo, hi = float(C["down_lo"][r]), float(C["down_hi"][r])
        if np.isnan(pd_):
            fu_long = fu_short = 7.0
        elif pd_ >= hi:
            fu_short = float(W["downside"])
        elif pd_ <= lo:
            fu_long = float(W["downside"])
        else:
            fu_long = fu_short = 7.0
    # pattern agreement (W-C only)
    pa_long = pa_short = 0.0
    pat = {"long": False, "short": False}
    if W["pattern"]:
        t_close = t_close_ms
        nl = count_in_window(s5["long"], t_close) + count_in_window(C["s4_long"], t_close)
        ns = count_in_window(s5["short"], t_close) + count_in_window(C["s4_short"], t_close)
        pat = {"long": nl > 0, "short": ns > 0}
        if pat["long"] and not pat["short"]:
            pa_long = float(W["pattern"])
        elif pat["short"] and not pat["long"]:
            pa_short = float(W["pattern"])
    long_s = ml_long + sr_long + st_long + fu_long + pa_long
    short_s = ml_short + sr_short + st_short + fu_short + pa_short
    side = "LONG" if long_s >= short_s else "SHORT"
    conf = max(long_s, short_s)
    har_boost = 0.0
    if W["har"] and bool(C["har_topq"][r]):
        # boost the winning side, cap total at 100 — applied BEFORE the
        # cap-65 rule, so the cap still binds when ML is off (spec §3.4).
        conf = min(conf + float(W["har"]), 100.0)
        har_boost = float(W["har"])
    pre_cap = conf
    if not ok:
        conf = min(conf, 65.0)
    conf = g.anchor_cap(conf, int(C["anchor_N"][r]), K != 0)
    return {"side": side, "conf": float(conf), "pre_cap_conf": float(pre_cap),
            "ml_ok": ok, "p_long": p, "har_boost": har_boost, "pattern": pat,
            "long_s": float(long_s), "short_s": float(short_s)}


def main():
    caches = {}
    for coin in COINS:
        caches[coin] = load_cache(coin)
    print("S5 assembly ...", flush=True)
    s5 = build_s5_signals(caches)
    for c in COINS:
        print(f"  S5 {c}: long={len(s5[c]['long'])} short={len(s5[c]['short'])}", flush=True)
    exit_cache = {}

    def levels_and_exit(coin, i, atr_pct, side):
        key = (coin, int(i), side)
        if key in exit_cache:
            return exit_cache[key]
        sl, exp, tp1, tp2, tp3, ob = sl_tp_levels_slot(coin, int(i), float(atr_pct), side)
        d = B.H1[coin]
        entry = float(d["c"][int(i)])
        sl_px = entry * (1 - (1 if side == "LONG" else -1) * sl / 100)
        gross, _net, reason, ei = B.exit_ladder(coin, int(i), side, sl_px, tp1, tp2, tp3)
        val = (sl, exp, gross, reason, ei, ob)
        exit_cache[key] = val
        return val

    results = {}
    all_signals = {}
    for v in VARIANTS:
        sigs, fails = [], {"conf<68": 0, "anchor_cap_kill": 0, "exp<1.5": 0,
                           "ratio<1.0": 0, "ev<=0": 0, "bias_block": 0,
                           "ml_off_capped": 0}
        cand_conf68 = 0
        n_test_rows = 0
        pat_agree = 0
        for coin in COINS:
            C = caches[coin]
            slot_utc = C["slot_utc"]
            wib = (pd.to_datetime(slot_utc, unit="ms", utc=True)
                   + pd.Timedelta(hours=7))
            test = np.array([(d.date() >= datetime(2025, 7, 1).date()
                              and d.date() <= datetime(2026, 11, 24).date())
                             for d in wib])
            s5c = {"long": s5[coin]["long"], "short": s5[coin]["short"]}
            for r in np.where(test)[0]:
                n_test_rows += 1
                if np.isnan(C["p_long"][r]):
                    continue
                sc = score_row(v, int(r), C, s5c,
                               int(B.H1[coin]["t"][int(C["entry_idx"][r])]) + 3600 * 1000)
                if sc["pattern"]["long"] or sc["pattern"]["short"]:
                    pat_agree += 1
                if not sc["ml_ok"]:
                    fails["ml_off_capped"] += 1
                if sc["pre_cap_conf"] >= 68 and sc["conf"] < 68:
                    fails["anchor_cap_kill"] += 1
                if sc["conf"] < 68:
                    fails["conf<68"] += 1
                    continue
                cand_conf68 += 1
                i = int(C["entry_idx"][r])
                sl, exp, gross, reason, ei, ob = levels_and_exit(
                    coin, i, float(C["atr_pct"][r]), sc["side"])
                if exp < 1.5:
                    fails["exp<1.5"] += 1
                    continue
                if exp / max(sl, 1e-9) < 1.0:
                    fails["ratio<1.0"] += 1
                    continue
                p_dir = sc["p_long"] if sc["side"] == "LONG" else 1 - sc["p_long"]
                if p_dir * exp - (1 - p_dir) * sl <= 0:
                    fails["ev<=0"] += 1
                    continue
                bias = int(C["bias"][r])
                if bias != 0 and ((bias == 1 and sc["side"] != "LONG")
                                  or (bias == -1 and sc["side"] != "SHORT")):
                    fails["bias_block"] += 1
                    continue
                d = B.H1[coin]
                sigs.append({"coin": coin,
                             "entry_ts": int(d["t"][i]),
                             "exit_ts": int(d["t"][ei]),
                             "entry_px": float(d["c"][i]),
                             "side": sc["side"], "kind": "ladder",
                             "reason": reason, "pnl_gross": float(gross),
                             "strength": sc["conf"], "entry_idx": i,
                             "exit_idx": int(ei), "sl_dist": float(sl),
                             "exp_move": float(exp), "ob_used": bool(ob),
                             "p_long": float(sc["p_long"]),
                             "conf": float(sc["conf"]),
                             "har_boost": float(sc["har_boost"]),
                             "pattern_long": bool(sc["pattern"]["long"]),
                             "pattern_short": bool(sc["pattern"]["short"])})
        all_signals[v] = sigs
        trades, curve, summ = B.simulate(sigs, fee=FEE)
        gross = B.simulate_gross(sigs)
        summ["final_gross"] = gross
        summ["mean_pnl_net_pct"] = float(np.mean([t["pnl_net"] for t in trades])) if trades else 0.0
        # accounting identity: sum(size*pnl_net/100) == final_net - 1
        acct = sum(t["size"] * t["pnl_net"] / 100 for t in trades)
        summ["acct_identity_err"] = float(acct - (summ["final_net"] - 1.0))
        summ["n_test_rows"] = int(n_test_rows)
        summ["n_conf68_candidates"] = int(cand_conf68)
        summ["fails"] = fails
        summ["pattern_agree_rows"] = int(pat_agree)
        results[v] = summ
        B.save_trades(f"{v}_phase6", trades)
        with open(os.path.join(OUT, f"equity_{v}_phase6.csv"), "w") as fh:
            fh.write("date,equity_net\n")
            for dt, eq in curve:
                fh.write(f"{dt},{eq:.6f}\n")
        with open(os.path.join(OUT, f"signals_{v}_phase6.json"), "w") as fh:
            json.dump([{k: (float(x) if isinstance(x, (np.floating, np.integer)) else x)
                        for k, x in s.items()} for s in sigs], fh)
        print(f"[{v}] n={summ['n']} win={summ['win_rate']:.1%} "
              f"final_net=${summ['final_net']:.4f} gross=${gross:.4f} "
              f"maxDD={summ['max_dd_pct']:.2f}% skipped={summ['skipped']} "
              f"acct_err={summ['acct_identity_err']:.2e} fails={fails}", flush=True)
        # 6-coin + BTC/BNB subsets (fresh $1 accounts)
        for name, subset in (("6coin", ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]),
                             ("btcbnb", ["BTC", "BNB"])):
            ss = [s for s in sigs if s["coin"] in subset]
            tr, _cu, sm = B.simulate(ss, fee=FEE)
            print(f"  [{v}/{name}] n={sm['n']} final_net=${sm['final_net']:.4f} "
                  f"win={sm['win_rate']:.1%}", flush=True)
            results[v][f"final_net_{name}"] = float(sm["final_net"])
            results[v][f"n_{name}"] = int(sm["n"])
            results[v][f"win_rate_{name}"] = float(sm["win_rate"])
    # gained/lost vs S1 control (same grid): key (coin, entry_ts, side)
    base = {(s["coin"], s["entry_ts"], s["side"]) for s in all_signals["s1_3slot"]}
    for v in ("wa", "wb", "wc"):
        keys = {(s["coin"], s["entry_ts"], s["side"]) for s in all_signals[v]}
        gained = keys - base
        lost = base - keys
        flips = {(c, t) for (c, t, _s) in gained} & {(c, t) for (c, t, _s) in lost}
        results[v]["gained_vs_s1"] = len(gained)
        results[v]["lost_vs_s1"] = len(lost)
        results[v]["side_flips_vs_s1"] = len(flips)
        print(f"[{v}] vs S1: gained={len(gained)} lost={len(lost)} "
              f"side_flips={len(flips)}", flush=True)
    results["s1_3slot"]["gained_vs_s1"] = 0
    results["s1_3slot"]["lost_vs_s1"] = 0
    results["s1_3slot"]["side_flips_vs_s1"] = 0
    json.dump(results, open(os.path.join(OUT, "summary_group_d.json"), "w"), indent=1,
              default=float)
    print("Stage B done.", flush=True)


if __name__ == "__main__":
    main()
