#!/usr/bin/env python3
"""Pool channel-test results: real vs random/flat/random-bar/GBM, Wilson CIs,
split-sample, direction-specific breakout bases, test 4 conditionals."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.abspath("."))
from channel_test import load, detect, base_rates, summarise, COINS, TFS, FWD

OUT = os.path.abspath(".")
def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - m) / d), min(1.0, (c + m) / d))

def pool_rate(events, key="outcome"):
    r = [e for e in events if e[key] in ("bounce", "fail")]
    k = sum(1 for e in r if e[key] == "bounce")
    return len(r), k, (k / len(r) if r else None), wilson(k, len(r))

def main():
    rng = np.random.default_rng(42)
    all_ev = {"real": [], "random": [], "flat": []}
    all_bo = []
    channels_all = []
    for tf in TFS:
        for coin in COINS:
            df = load(coin, tf)
            channels, touches, breakouts = detect(df, tf)
            bases = base_rates(df, channels, tf, np.random.default_rng(42))
            for ev in touches:
                ev.update(coin=coin, tf=tf, split="first" if ev["bar"] < int(len(df) * 0.7) else "last")
            for ev in bases["random"]:
                ev.update(coin=coin, tf=tf)
            for ev in bases["flat"]:
                ev.update(coin=coin, tf=tf)
            for bo in breakouts:
                bo.update(coin=coin, tf=tf, width_pct=channels[bo["channel"]]["width_pct"],
                          slope=channels[bo["channel"]]["slope_mid"])
            for ch in channels:
                ch.update(coin=coin, tf=tf)
            all_ev["real"] += touches
            all_ev["random"] += bases["random"]
            all_ev["flat"] += bases["flat"]
            all_bo += breakouts
            channels_all += channels
            del df
    with open(os.path.join(OUT, "channel_events.json"), "w") as f:
        json.dump({"channels": channels_all, "touches": all_ev["real"],
                   "random_touches": all_ev["random"], "flat_touches": all_ev["flat"],
                   "breakouts": all_bo}, f, indent=1, default=float)

    # ---- GBM pooled from summary_null3.json
    g = json.load(open(os.path.join(OUT, "summary_null3.json")))
    gbm = {"1h": {"ch": 0, "mo": 0, "tn": 0, "tk": 0, "bn": 0, "bk": 0},
           "4h": {"ch": 0, "mo": 0, "tn": 0, "tk": 0, "bn": 0, "bk": 0}}
    for key, recs in g.items():
        if not key.startswith("gbm"): continue
        tf = key.split("_")[1]
        for r in recs:
            gbm[tf]["ch"] += r["channels"]
            gbm[tf]["mo"] += 27
            n, rate = r["pooled"]["n"], r["pooled"]["rate"]
            gbm[tf]["tn"] += n; gbm[tf]["tk"] += round(n * rate)
            bn = r["breakouts_scored"]; ba = r["breakout_acc"]
            gbm[tf]["bn"] += bn
            gbm[tf]["bk"] += round(bn * ba) if ba is not None else 0
    for tf in TFS:
        d = gbm[tf]
        d["ch_per_mo"] = d["ch"] / d["mo"]
        d["touch_rate"] = d["tk"] / d["tn"] if d["tn"] else None
        d["touch_ci"] = wilson(d["tk"], d["tn"])
        d["bo_acc"] = d["bk"] / d["bn"] if d["bn"] else None
        d["bo_ci"] = wilson(d["bk"], d["bn"])

    # ---- pooled real
    res = {}
    for tf in TFS:
        ev = [e for e in all_ev["real"] if e["tf"] == tf]
        lo = [e for e in ev if e["line"] == "lower"]
        hi = [e for e in ev if e["line"] == "upper"]
        rnd = [e for e in all_ev["random"] if e["tf"] == tf]
        flt = [e for e in all_ev["flat"] if e["tf"] == tf]
        bo = [b for b in all_bo if b["tf"] == tf and b["outcome"] is not None]
        bo_up = [b for b in bo if b["dir"] == 1]
        bo_dn = [b for b in bo if b["dir"] == -1]
        ch = [c for c in channels_all if c["tf"] == tf]
        months = 6 * 27
        # direction-specific 24h base rates (recompute from data)
        base_up, base_dn = [], []
        for coin in COINS:
            df = load(coin, tf)
            c = df["c"].to_numpy(); fwd = FWD[tf]
            rets = (c[fwd:] - c[:-fwd]) / c[:-fwd]
            base_up.append(float(np.mean(rets > 0)))
            base_dn.append(float(np.mean(rets < 0)))
            del df
        res[tf] = dict(
            channels=len(ch), ch_per_mo=len(ch) / months,
            touch=pool_rate(ev), touch_lower=pool_rate(lo), touch_upper=pool_rate(hi),
            touch_line_level=pool_rate(ev, "outcome_line"),
            random=pool_rate(rnd), flat=pool_rate(flt),
            random_line_level=pool_rate(rnd, "outcome_line"),
            flat_line_level=pool_rate(flt, "outcome_line"),
            bo_n=len(bo), bo_k=sum(1 for b in bo if b["outcome"]["correct"]),
            bo_up=(len(bo_up), sum(1 for b in bo_up if b["outcome"]["correct"])),
            bo_dn=(len(bo_dn), sum(1 for b in bo_dn if b["outcome"]["correct"])),
            bo_mean_signed=float(np.mean([b["outcome"]["signed_ret"] for b in bo])) if bo else None,
            base_up=float(np.mean(base_up)), base_dn=float(np.mean(base_dn)),
            touch_first=pool_rate([e for e in ev if e["split"] == "first"]),
            touch_last=pool_rate([e for e in ev if e["split"] == "last"]),
            bo_first=([b for b in bo if b["bar"] < 0] ),  # placeholder, fixed below
            distinct_days=len({e["coin"] + str(e["bar"] // FWD[tf]) for e in ev}),
        )
        # split-sample breakout accuracy (need bar vs split point per coin: use channel formed bar)
        res[tf]["bo_first"] = None
    # split-sample breakout: recompute with per-coin split bar
    for tf in TFS:
        for coin in COINS:
            df = load(coin, tf)
            split = int(len(df) * 0.7)
            for b in all_bo:
                if b["coin"] == coin and b["tf"] == tf:
                    b["split"] = "first" if b["bar"] < split else "last"
            del df
        bo = [b for b in all_bo if b["tf"] == tf and b["outcome"] is not None]
        f = [b for b in bo if b["split"] == "first"]; l = [b for b in bo if b["split"] == "last"]
        res[tf]["bo_first"] = (len(f), sum(1 for b in f if b["outcome"]["correct"]))
        res[tf]["bo_last"] = (len(l), sum(1 for b in l if b["outcome"]["correct"]))
    # ---- test 4: breakout continuation by slope / width tercile (1h + pooled)
    def tercile_cond(events, key):
        vals = np.array([e[key] for e in events], dtype=float)
        qs = np.quantile(vals, [1/3, 2/3])
        out = {}
        for name, m in [("low", vals <= qs[0]), ("mid", (vals > qs[0]) & (vals <= qs[1])), ("high", vals > qs[1])]:
            sub = [e for e, flag in zip(events, m) if flag and e["outcome"] is not None]
            k = sum(1 for e in sub if e["outcome"]["correct"])
            out[name] = (len(sub), k, (k / len(sub) if sub else None))
        return out
    bo_all = [b for b in all_bo if b["outcome"] is not None]
    bo_1h = [b for b in bo_all if b["tf"] == "1h"]
    res["test4_bo_slope_1h"] = tercile_cond(bo_1h, "slope")
    res["test4_bo_width_1h"] = tercile_cond(bo_1h, "width_pct")
    res["test4_bo_slope_all"] = tercile_cond(bo_all, "slope")
    res["test4_bo_width_all"] = tercile_cond(bo_all, "width_pct")
    # touch respect by slope/width tercile (channel-level attributes)
    ch_by_id = {(c["coin"], c["tf"], c["id"]): c for c in channels_all}
    for e in all_ev["real"]:
        c = ch_by_id[(e["coin"], e["tf"], e["channel"])]
        e["slope"] = c["slope_mid"]; e["width_pct"] = c["width_pct"]
    def tercile_touch(events, key):
        vals = np.array([e[key] for e in events], dtype=float)
        qs = np.quantile(vals, [1/3, 2/3])
        out = {}
        for name, m in [("low", vals <= qs[0]), ("mid", (vals > qs[0]) & (vals <= qs[1])), ("high", vals > qs[1])]:
            sub = [e for e, flag in zip(events, m) if flag]
            out[name] = pool_rate(sub)
        return out
    res["test4_touch_slope"] = tercile_touch(all_ev["real"], "slope")
    res["test4_touch_width"] = tercile_touch(all_ev["real"], "width_pct")
    res["gbm"] = gbm
    with open(os.path.join(OUT, "analysis.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    for tf in TFS:
        r = res[tf]; g = gbm[tf]
        print(f"== {tf} == channels={r['channels']} ({r['ch_per_mo']:.2f}/mo/coin) | GBM {g['ch_per_mo']:.2f}/mo/coin")
        print(f"  touch pooled {r['touch']} | lower {r['touch_lower']} | upper {r['touch_upper']}")
        print(f"  touch line-level {r['touch_line_level']} | random {r['random']} | flat {r['flat']} | GBM touch {g['tn']} {g['tk']/g['tn']:.3f} CI {g['touch_ci']}")
        print(f"  touch split first {r['touch_first']} last {r['touch_last']} | distinct days {r['distinct_days']}")
        print(f"  breakout {r['bo_k']}/{r['bo_n']}={r['bo_k']/r['bo_n']:.3f} up {r['bo_up']} (base {r['base_up']:.3f}) dn {r['bo_dn']} (base {r['base_dn']:.3f}) mean signed {r['bo_mean_signed']}")
        print(f"  breakout split first {r['bo_first']} last {r['bo_last']} | GBM bo {g['bk']}/{g['bn']}={g['bo_acc']:.3f} CI {g['bo_ci']}")
    print("TEST4 bo slope 1h:", res["test4_bo_slope_1h"])
    print("TEST4 bo width 1h:", res["test4_bo_width_1h"])
    print("TEST4 bo slope all:", res["test4_bo_slope_all"])
    print("TEST4 bo width all:", res["test4_bo_width_all"])
    print("TEST4 touch slope:", res["test4_touch_slope"])
    print("TEST4 touch width:", res["test4_touch_width"])
    print("DONE")
main()
