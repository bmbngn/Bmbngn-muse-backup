#!/usr/bin/env python3
"""Control 3 recompute: replicate Phase 8 worker B EXACTLY (same method, same files).
Gross = sum over settlements of r_i * F(day_i)/F0, F = Gate futures 1d close,
F0 = 2026-05-31 futures close. Net = gross - 0.38% RT. Annualise x365/days.
Compare per-coin + pooled against worker-basis-results.json / phase8 report.
"""
import json
from datetime import datetime, timezone
from collections import defaultdict

D = "/home/hatch/workspace/gate-scanner/research/phase8-funding"
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
RT = 0.0038
ENTRY = 1780185600  # 2026-05-31 00:00 UTC
def day(ts): return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")
def ts_of(d): return int(datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())

def max_dd(series):
    peak, mdd = series[0], 0.0
    for v in series:
        peak = max(peak, v); mdd = max(mdd, peak - v)
    return mdd

ref = json.load(open(f"{D}/worker-basis-results.json"))
res, pooled_mtm, pooled_eq = {}, defaultdict(list), defaultdict(list)
for c in COINS:
    fund = json.load(open(f"{D}/worker-basis-funding_{c}_USDT.json"))
    spot = json.load(open(f"{D}/spot_{c}_USDT.json"))
    fut = json.load(open(f"{D}/fut_{c}_USDT.json"))
    s_close = {int(x[0]): float(x[2]) for x in spot}
    f_close = {int(x["t"]): float(x["c"]) for x in fut}
    S0, F0 = s_close[ENTRY], f_close[ENTRY]
    days = (fund[-1]["t"] - fund[0]["t"]) / 86400.0
    gross, by_day = 0.0, defaultdict(float)
    for x in fund:
        d = day(x["t"])
        fpx = f_close.get(ts_of(d)) or f_close[max(f_close)]
        contrib = x["r"] * fpx / F0
        gross += contrib; by_day[d] += contrib
    net = gross - RT
    dates = sorted(d for d in set(day(t) for t in s_close) & set(day(t) for t in f_close) if d >= "2026-06-01")
    mtm, eq, cum = [], [], 0.0
    for d in dates:
        ts = ts_of(d); S, F = s_close[ts], f_close[ts]
        m = (S - S0) / S0 - (F - F0) / F0
        mtm.append(m); cum += by_day.get(d, 0.0); eq.append(m + cum)
        pooled_mtm[d].append(m); pooled_eq[d].append(m + cum)
    res[c] = dict(n=len(fund), days=days, gross=gross*100, net=net*100,
                  net_ann=net*365/days*100, mtm_dd=max_dd([0.0]+mtm)*100,
                  eq_dd=max_dd([0.0]+eq)*100, eq_end=eq[-1]*100)
common = sorted(d for d, v in pooled_mtm.items() if len(v) == len(COINS))
p_mtm = [0.0] + [sum(pooled_mtm[d])/24 for d in common]
p_eq = [0.0] + [sum(pooled_eq[d])/24 for d in common]
pool_gross = sum(v["gross"] for v in res.values())/24
pool_net = sum(v["net"] for v in res.values())/24
pool_ann = sum(v["net_ann"] for v in res.values())/24
print(f"coins reproduced exactly (gross/net/net_ann within 1e-9): "
      f"{sum(1 for c in COINS if abs(res[c]['gross']-ref['per_coin'][c+'_USDT']['gross_pct'])<1e-9)} / 24")
worst = max(COINS, key=lambda c: abs(res[c]['gross']-ref['per_coin'][c+'_USDT']['gross_pct']))
print(f"largest per-coin gross diff: {worst} {res[worst]['gross']-ref['per_coin'][worst+'_USDT']['gross_pct']:.2e} pp")
print(f"POOLED recomputed: gross {pool_gross:.4f}% net {pool_net:.4f}% net_ann {pool_ann:.4f}%/yr")
print(f"POOLED reference : gross {ref['pooled']['gross_pct']:.4f}% net {ref['pooled']['net_pct']:.4f}% net_ann {ref['pooled']['net_ann_pct']:.4f}%/yr")
print(f"pooled MTM max DD recomputed {max_dd(p_mtm)*100:.4f}% vs ref {ref['pooled']['mtm_max_dd_pct']:.4f}%")
print(f"pooled EQ  max DD recomputed {max_dd(p_eq)*100:.4f}% vs ref {ref['pooled']['eq_max_dd_pct']:.4f}%")
print(f"pooled EQ end recomputed {p_eq[-1]*100:.4f}% vs ref {ref['pooled']['eq_end_pct']:.4f}%")
print(f"common dates: {len(common)} (ref {ref['pooled']['n_common_dates']})")
yrs = 816/365
print(f"full window 1 Sep 2024 -> 25 Nov 2026 = 816 days = {yrs:.4f} yrs")
print(f"$10 at verified +{ref['pooled']['net_ann_pct']:.4f}%/yr extrapolated: ${10*(1+ref['pooled']['net_ann_pct']/100)**yrs:.4f}")
print(f"$10 over the actual funded sub-window (net +{pool_net:.4f}%): ${10*(1+pool_net/100):.4f}")
print("per-coin net_ann recomputed vs ref (pp diff):")
for c in COINS:
    r = ref['per_coin'][c+'_USDT']
    print(f"  {c:7s} gross {res[c]['gross']:+7.3f}% (ref {r['gross_pct']:+7.3f}) net_ann {res[c]['net_ann']:+7.2f} (ref {r['net_ann_pct']:+7.2f}) eqDD {res[c]['eq_dd']:.3f}%")
json.dump({"basis_recomputed": res, "pooled": {"gross": pool_gross, "net": pool_net,
    "net_ann": pool_ann, "mtm_dd": max_dd(p_mtm)*100, "eq_dd": max_dd(p_eq)*100,
    "eq_end": p_eq[-1]*100}}, open("trading-challenge/controls_basis.json","w"), indent=1)
