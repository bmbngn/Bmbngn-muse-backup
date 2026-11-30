"""Phase 10 Item A — funding-filter basis test. Definitions fixed in
worker-funding-filter.md §0 BEFORE this script ran. Chronological only:
a decision at settlement t uses settlements <= t (V1/V2) or < T (V3).
"""
import json, os, statistics
from datetime import datetime, timezone, timedelta
from collections import defaultdict

D = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase10")
COINS = ["BTC_USDT","ETH_USDT","BNB_USDT","PEPE_USDT","SOL_USDT","LINK_USDT",
         "TAO_USDT","RENDER_USDT","FET_USDT","AXS_USDT","SAND_USDT","IMX_USDT",
         "ARB_USDT","OP_USDT","STRK_USDT","PENDLE_USDT","QNT_USDT","POLYX_USDT",
         "FIL_USDT","AR_USDT","THETA_USDT","UNI_USDT","AAVE_USDT","INJ_USDT"]
FLOOR = 1780272000          # 2026-06-01 00:00 UTC
DAYS = 179.67               # Phase 8 window length
ANN = 365.0 / DAYS
LEG = {"base": 0.0019, "mid": 0.0029, "stress": 0.0050}  # per leg; RT 0.38/0.58/1.00%
WARMUP_V2 = 1783276800      # 2026-07-01 00:00 UTC

def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")

def dts(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())

def max_dd(series):
    peak = series[0]; mdd = 0.0
    for v in series:
        if v > peak: peak = v
        mdd = max(mdd, peak - v)
    return mdd

def load_coin(c):
    fund = json.load(open(f"{D}/funding_{c}.json"))["settlements"]  # [{t, r}]
    spot = json.load(open(f"{D}/spot_{c}.json"))
    fut = json.load(open(f"{D}/fut_{c}.json"))
    s_close = {int(x[0]): float(x[2]) for x in spot}
    f_close = {int(x["t"]): float(x["c"]) for x in fut}
    return fund, s_close, f_close

def run_variant(fund, s_close, f_close, rule):
    """rule: function(state, idx, fund) -> 'in'/'out' target AFTER settlement idx.
    Returns per-coin dict with funding (fraction of $1 notional), legs, entries,
    exits, and daily mtm/equity series (fractions)."""
    # entry reference prices: close of the UTC day BEFORE the entry date
    def refs(entry_day_ts):
        prev = entry_day_ts - 86400
        return s_close[prev], f_close[prev]
    funding = 0.0
    legs = 0
    entries = exits = 0
    in_pos = False
    S_e = F_e = None
    # daily accumulators
    fund_by_day = defaultdict(float)
    cost_by_day = defaultdict(float)
    state_by_day = {}   # date -> (in_at_close, S_e, F_e)
    for i, x in enumerate(fund):
        t, r = x["t"], x["r"]
        d = day(t)
        if in_pos:
            # collect this settlement, price-weighted vs entry reference
            fpx = f_close.get(dts(d), f_close[max(f_close)])
            funding += r * fpx / F_e
            fund_by_day[d] += r * fpx / F_e
        target = rule(in_pos, i, fund)
        if target == "in" and not in_pos:
            in_pos = True
            entries += 1; legs += 1
            cost_by_day[d] += LEG["base"]  # placeholder; recomputed per cost level later
            S_e, F_e = refs(dts(d))
        elif target == "out" and in_pos:
            in_pos = False
            exits += 1; legs += 1
            cost_by_day[d] += LEG["base"]
        state_by_day[d] = (in_pos, S_e, F_e)
    if in_pos:  # exit at window end
        exits += 1; legs += 1
        cost_by_day[day(fund[-1]["t"])] += LEG["base"]
        in_pos = False
    # daily series Jun 1 .. Nov 27
    dates = sorted(set(day(t) for t in s_close) & set(day(t) for t in f_close))
    dates = [d for d in dates if d >= "2026-06-01"]
    mtm, eq = [], []
    cum_f, cum_c = 0.0, 0.0
    last_state = (False, None, None)
    for d in dates:
        st = state_by_day.get(d, last_state)
        last_state = st
        in_c, S_e2, F_e2 = st
        ts = dts(d)
        m = 0.0
        if in_c:
            m = (s_close[ts] - S_e2) / S_e2 - (f_close[ts] - F_e2) / F_e2
        mtm.append(m)
        cum_f += fund_by_day.get(d, 0.0)
        cum_c += cost_by_day.get(d, 0.0)
        eq.append(m + cum_f - cum_c)
    return {"funding": funding, "legs": legs, "entries": entries, "exits": exits,
            "mtm": [0.0] + mtm, "eq": [0.0] + eq, "dates": dates}

# ---- rules ----
def rule_v1(in_pos, i, fund):
    # exit after 3 consecutive negative settlements; re-enter after first positive
    if in_pos:
        run = 0
        for j in range(i, -1, -1):
            if fund[j]["r"] < 0: run += 1
            else: break
        return "out" if run >= 3 else "in"
    else:
        return "in" if fund[i]["r"] > 0 else "out"

def rule_v2(in_pos, i, fund):
    t = fund[i]["t"]
    if t < WARMUP_V2:
        return "out"
    win = [x["r"] for x in fund if t - 30 * 86400 < x["t"] <= t]
    med = statistics.median(win)
    return "in" if fund[i]["r"] >= med else "out"

# ---- V1 / V2: per-coin runs ----
def summarize(res, cost_key):
    leg = LEG[cost_key]
    net = res["funding"] - res["legs"] * leg
    return {"net_pct": net * 100, "net_ann_pct": net * ANN * 100,
            "gross_pct": res["funding"] * 100,
            "mtm_max_dd_pct": max_dd(res["mtm"]) * 100,
            "eq_max_dd_pct": max_dd(res["eq"]) * 100,
            "entries": res["entries"], "exits": res["exits"], "legs": res["legs"]}

variants = {}
for name, rule in [("v1_exit_neg3", rule_v1), ("v2_above_median30d", rule_v2)]:
    per_coin, pooled_mtm, pooled_eq = {}, defaultdict(list), defaultdict(list)
    for c in COINS:
        fund, s_close, f_close = load_coin(c)
        res = run_variant(fund, s_close, f_close, rule)
        # recompute eq series per cost level is unnecessary for mtm; eq dd at base only
        per_coin[c] = {k: summarize(res, k) for k in LEG}
        for d, m, e in zip(res["dates"], res["mtm"][1:], res["eq"][1:]):
            pooled_mtm[d].append(m); pooled_eq[d].append(e)
    common = sorted(d for d, v in pooled_mtm.items() if len(v) == len(COINS))
    p_mtm = [0.0] + [sum(pooled_mtm[d]) / len(COINS) for d in common]
    p_eq = [0.0] + [sum(pooled_eq[d]) / len(COINS) for d in common]
    pool = {}
    for k in LEG:
        pool[k] = sum(per_coin[c][k]["net_ann_pct"] for c in COINS) / len(COINS)
    variants[name] = {"per_coin": per_coin,
                      "pooled_net_ann_pct": pool,
                      "pooled_mtm_max_dd_pct": max_dd(p_mtm) * 100,
                      "pooled_eq_max_dd_pct": max_dd(p_eq) * 100,
                      "total_entries": sum(per_coin[c]["base"]["entries"] for c in COINS),
                      "total_exits": sum(per_coin[c]["base"]["exits"] for c in COINS),
                      "total_legs": sum(per_coin[c]["base"]["legs"] for c in COINS)}

# ---- V3: weekly top-5 rotation ----
# rebalance Mondays 00:00 UTC, Jun 8 .. Nov 23 2026
rebals = []
t = 1780876800  # 2026-06-08 00:00 UTC (Monday)
while t <= 1795459200:  # 2026-11-23 00:00 UTC
    rebals.append(t); t += 7 * 86400
assert len(rebals) == 25, len(rebals)

data = {}
for c in COINS:
    fund, s_close, f_close = load_coin(c)
    data[c] = (fund, s_close, f_close)

def trailing_mean(c, T, days):
    fund = data[c][0]
    vals = [x["r"] for x in fund if T - days * 86400 <= x["t"] < T]
    return sum(vals) / len(vals) if vals else float("nan")

v3_coin = {}   # coin -> {funding, legs, entries, exits, mtm series, eq series}
held = set()
for c in COINS:
    v3_coin[c] = {"funding": 0.0, "legs": 0, "entries": 0, "exits": 0,
                  "fund_by_day": defaultdict(float), "cost_by_day": defaultdict(float),
                  "state_by_day": {}}
for T in rebals:
    ranked = sorted(COINS, key=lambda c: (-trailing_mean(c, T, 7),
                                          -trailing_mean(c, T, 30), c))
    top5 = set(ranked[:5])
    entering = top5 - held
    leaving = held - top5
    d = day(T)
    for c in entering:
        v3_coin[c]["entries"] += 1; v3_coin[c]["legs"] += 1
        v3_coin[c]["cost_by_day"][d] += LEG["base"]
    for c in leaving:
        v3_coin[c]["exits"] += 1; v3_coin[c]["legs"] += 1
        v3_coin[c]["cost_by_day"][d] += LEG["base"]
    held = top5
    # mark entry refs for newly entered coins
    for c in entering:
        _, s_close, f_close = data[c]
        prev = dts(d) - 86400
        v3_coin[c].setdefault("entries_ref", []).append((T, s_close[prev], f_close[prev]))

# walk settlements chronologically per coin; a coin collects funding while held.
# held intervals: build per-coin list of (start_T, end_T) from rebalance events.
intervals = {c: [] for c in COINS}
held = set()
open_since = {}
for T in rebals:
    ranked = sorted(COINS, key=lambda c: (-trailing_mean(c, T, 7),
                                          -trailing_mean(c, T, 30), c))
    top5 = set(ranked[:5])
    for c in top5 - held:
        open_since[c] = T
    for c in held - top5:
        intervals[c].append((open_since.pop(c), T))
    held = top5
last_T = {c: data[c][0][-1]["t"] for c in COINS}  # per-coin last settlement
for c in held:
    intervals[c].append((open_since[c], last_T[c] + 1))

for c in COINS:
    fund, s_close, f_close = data[c]
    ivs = intervals[c]
    # entry refs per interval start
    refs = {}
    for (s, e) in ivs:
        d = day(s)
        prev = dts(d) - 86400
        refs[s] = (s_close[prev], f_close[prev])
    for x in fund:
        t, r = x["t"], x["r"]
        # collect iff some interval has start < t <= end
        for (s, e) in ivs:
            if s < t <= e:
                S_e, F_e = refs[s]
                fpx = f_close.get(dts(day(t)), f_close[max(f_close)])
                v3_coin[c]["funding"] += r * fpx / F_e
                v3_coin[c]["fund_by_day"][day(t)] += r * fpx / F_e
                break
    # exits at window end for coins still held
    if intervals[c] and intervals[c][-1][1] == last_T[c] + 1:
        v3_coin[c]["exits"] += 1; v3_coin[c]["legs"] += 1
        v3_coin[c]["cost_by_day"][day(last_T[c])] += LEG["base"]
    # daily mtm/eq series
    fund_by_day = v3_coin[c]["fund_by_day"]; cost_by_day = v3_coin[c]["cost_by_day"]
    dates = sorted(set(day(t) for t in s_close) & set(day(t) for t in f_close))
    dates = [d for d in dates if d >= "2026-06-01"]
    mtm, eq = [], []
    cum_f, cum_c = 0.0, 0.0
    for d in dates:
        ts = dts(d)
        # in position at close of d iff some interval covers end of day d (t in (start, end], day-end ts+86399)
        m = 0.0
        for (s, e) in ivs:
            if s < ts + 86399 <= e:
                S_e, F_e = refs[s]
                m = (s_close[ts] - S_e) / S_e - (f_close[ts] - F_e) / F_e
                break
        mtm.append(m)
        cum_f += fund_by_day.get(d, 0.0)
        cum_c += cost_by_day.get(d, 0.0)
        eq.append(m + cum_f - cum_c)
    v3_coin[c]["mtm"] = [0.0] + mtm
    v3_coin[c]["eq"] = [0.0] + eq
    v3_coin[c]["dates"] = dates

# per-coin-slot summaries + true portfolio
v3_per_coin = {}
for c in COINS:
    v3_per_coin[c] = {k: {"net_pct": (v3_coin[c]["funding"] - v3_coin[c]["legs"] * LEG[k]) * 100,
                          "net_ann_pct": (v3_coin[c]["funding"] - v3_coin[c]["legs"] * LEG[k]) * ANN * 100,
                          "gross_pct": v3_coin[c]["funding"] * 100,
                          "mtm_max_dd_pct": max_dd(v3_coin[c]["mtm"]) * 100,
                          "eq_max_dd_pct": max_dd(v3_coin[c]["eq"]) * 100,
                          "entries": v3_coin[c]["entries"], "exits": v3_coin[c]["exits"],
                          "legs": v3_coin[c]["legs"]} for k in LEG}
# portfolio: capital $1 split 1/5 among held coins.
# portfolio daily funding = (1/5) * sum over coins of fund_by_day; costs likewise.
all_dates = sorted(set().union(*[set(v3_coin[c]["dates"]) for c in COINS]))
p_fund_day = defaultdict(float); p_cost_day = defaultdict(float)
for c in COINS:
    for d, v in v3_coin[c]["fund_by_day"].items(): p_fund_day[d] += v / 5.0
    for d, v in v3_coin[c]["cost_by_day"].items(): p_cost_day[d] += v / 5.0
# portfolio mtm: (1/5) * sum over coins of per-coin mtm (flat coins contribute 0)
p_mtm_day = defaultdict(float)
for c in COINS:
    for d, m in zip(v3_coin[c]["dates"], v3_coin[c]["mtm"][1:]):
        p_mtm_day[d] += m / 5.0
p_mtm, p_eq = [0.0], [0.0]
cum_f = cum_c = 0.0
for d in sorted(d for d in all_dates if d >= "2026-06-01"):
    cum_f += p_fund_day.get(d, 0.0)
    cum_c += p_cost_day.get(d, 0.0)
    p_mtm.append(p_mtm_day.get(d, 0.0))
    p_eq.append(p_mtm_day.get(d, 0.0) + cum_f - cum_c)
v3_port = {}
for k in LEG:
    # recompute portfolio net at each cost level: funding - legs*leg/5 summed
    tot_legs = sum(v3_coin[c]["legs"] for c in COINS)
    tot_fund = sum(v3_coin[c]["funding"] for c in COINS)
    net = (tot_fund - tot_legs * LEG[k]) / 5.0
    v3_port[k] = {"net_pct": net * 100, "net_ann_pct": net * ANN * 100}
variants["v3_top5_weekly"] = {"per_coin": v3_per_coin,
                              "pooled_net_ann_pct": {k: v3_port[k]["net_ann_pct"] for k in LEG},
                              "pooled_net_pct": {k: v3_port[k]["net_pct"] for k in LEG},
                              "pooled_mtm_max_dd_pct": max_dd(p_mtm) * 100,
                              "pooled_eq_max_dd_pct": max_dd(p_eq) * 100,
                              "total_entries": sum(v3_coin[c]["entries"] for c in COINS),
                              "total_exits": sum(v3_coin[c]["exits"] for c in COINS),
                              "total_legs": sum(v3_coin[c]["legs"] for c in COINS),
                              "n_rebalances": len(rebals)}

# add pooled net_pct for v1/v2 too
for name in ["v1_exit_neg3", "v2_above_median30d"]:
    variants[name]["pooled_net_pct"] = {k: sum(variants[name]["per_coin"][c][k]["net_pct"]
                                               for c in COINS) / len(COINS) for k in LEG}

with open(f"{OUT}/worker-funding-filter-results.json", "w") as f:
    json.dump(variants, f, indent=2)

STATIC = 0.65
for name, v in variants.items():
    print(f"== {name} ==")
    print(f"  pooled net ann: base {v['pooled_net_ann_pct']['base']:.2f}%  "
          f"mid {v['pooled_net_ann_pct']['mid']:.2f}%  stress {v['pooled_net_ann_pct']['stress']:.2f}%"
          f"  (static +{STATIC:.2f}%)")
    print(f"  pooled MTM max DD {v['pooled_mtm_max_dd_pct']:.2f}%  eq max DD {v['pooled_eq_max_dd_pct']:.2f}%")
    print(f"  entries {v['total_entries']}  exits {v['total_exits']}  legs {v['total_legs']}")
    top = sorted(COINS, key=lambda c: -v["per_coin"][c]["base"]["net_ann_pct"])[:5]
    bot = sorted(COINS, key=lambda c: v["per_coin"][c]["base"]["net_ann_pct"])[:3]
    print("  best:", [(c, round(v["per_coin"][c]["base"]["net_ann_pct"], 2)) for c in top])
    print("  worst:", [(c, round(v["per_coin"][c]["base"]["net_ann_pct"], 2)) for c in bot])
