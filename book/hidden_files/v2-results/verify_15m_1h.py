#!/usr/bin/env python3
"""Verification for worker_15m_1h outputs."""
import json, os

D = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results"
OLD = "/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow/patterns"
NEUT = {"A01", "A03", "C11", "C12", "C29"}

for tf in ("15m", "1h"):
    new = json.load(open(f"{D}/results_{tf}.json"))
    old = json.load(open(f"{OLD}/results_{tf}.json"))
    print(f"\n===== {tf} =====")
    print(f"coins={new['coins']} total_bars={new['total_bars']} vol_bad={new['volume_ok_false']}")
    print(f"base global up={new['base_rates']['global']['up_4bar']:.4f} "
          f"n={new['base_rates']['global']['n_4bar']} | "
          f"BTC up={new['base_rates']['BTC']['up_4bar']:.4f} n={new['base_rates']['BTC']['n_4bar']}")
    # (1) monotonicity, both scopes
    viol = []
    for pid, p in new["patterns"].items():
        for scope in ("global", "btc"):
            a = p[scope]
            for arm in ("full", "gates"):
                if a[arm]["n"] > a["without"]["n"]:
                    viol.append((pid, scope, arm, a[arm]["n"], a["without"]["n"]))
            if a["full"]["n"] > a["gates"]["n"]:
                viol.append((pid, scope, "full>gates", a["full"]["n"], a["gates"]["n"]))
            if a["without"]["n_occ"] < a["full"]["n_occ"] or a["without"]["n_occ"] < a["gates"]["n_occ"]:
                viol.append((pid, scope, "n_occ", a["without"]["n_occ"], a["full"]["n_occ"]))
    print(f"(1) monotonicity violations: {len(viol)} {viol[:10]}")
    # (2) spot-check WITHOUT vs old pooled win% (global), and BTC per-coin
    for scope, oldkey in (("global", "global"), ("btc", "per_coin")):
        match = 0; mism = []
        for pid, p in new["patterns"].items():
            o = old["patterns"][pid][oldkey] if scope == "global" else old["patterns"][pid]["per_coin"]["BTC"]
            # old file nulls pos_4bar when n_4bar<100; recompute from counts
            denom = o["n_4bar"] - o["ties_4bar"]
            if pid in NEUT:
                oldv = (o["up_count_4bar"] / denom) if denom else None
                mine = p[scope]["without"]["up_pct"]
            else:
                oldv = (o["positives_4bar"] / denom) if denom else None
                mine = p[scope]["without"]["win_pct"]
            if mine is None and oldv is None:
                match += 1; continue
            if mine is None or oldv is None:
                mism.append((pid, mine, oldv)); continue
            if abs(mine - oldv) * 100 <= 0.5:
                match += 1
            else:
                mism.append((pid, round(mine * 100, 3), round(oldv * 100, 3),
                             o["n_4bar"]))
        print(f"(2) {scope} WITHOUT match vs old: {match}/100; mismatches>0.5pp: {mism}")
    # (3) thin cells + top5
    thin = [pid for pid, p in new["patterns"].items() if p["global"]["full"]["n"] == 0]
    print(f"(3) WITH-FULL global n==0: {thin}")
    def edge(p):
        a = p["global"]["full"]
        return (a["win_pct"] - a["base_pct"]) if (a["win_pct"] is not None and a["n"] >= 100) else None
    ranked = sorted(((pid, edge(p)) for pid, p in new["patterns"].items()
                     if edge(p) is not None), key=lambda x: -x[1])
    print("top5 WITH-FULL win%-base (n>=100):")
    for pid, e in ranked[:5]:
        a = new["patterns"][pid]["global"]["full"]
        print(f"  {pid} {new['patterns'][pid]['name']}: edge {e*100:+.2f}pp win {a['win_pct']*100:.2f}% base {a['base_pct']*100:.2f}% n={a['n']}")
    def impr(p):
        f, w = p["global"]["full"], p["global"]["without"]
        return (f["win_pct"] - w["win_pct"]) if (f["win_pct"] is not None and w["win_pct"] is not None and f["n"] >= 100) else None
    ranked2 = sorted(((pid, impr(p)) for pid, p in new["patterns"].items()
                      if impr(p) is not None), key=lambda x: -x[1])
    print("top5 WITH-FULL minus WITHOUT (n>=100):")
    for pid, e in ranked2[:5]:
        f = new["patterns"][pid]["global"]["full"]; w = new["patterns"][pid]["global"]["without"]
        print(f"  {pid} {new['patterns'][pid]['name']}: {e*100:+.2f}pp full {f['win_pct']*100:.2f}% (n={f['n']}) vs without {w['win_pct']*100:.2f}% (n={w['n']})")
    # headline counts
    up = sum(1 for pid, p in new["patterns"].items()
             if pid not in NEUT and impr(p) is not None and impr(p) >= 0.02)
    down = sum(1 for pid, p in new["patterns"].items()
               if pid not in NEUT and impr(p) is not None and impr(p) <= -0.02)
    print(f"HEADLINE {tf}: improve >=+2pp (n>=100): {up}; worse <=-2pp (n>=100): {down} "
          f"(of {sum(1 for p in new['patterns'].values() if p['global']['full']['n']>=100 and p['global']['full']['win_pct'] is not None)} non-NEUT with full n>=100)")
