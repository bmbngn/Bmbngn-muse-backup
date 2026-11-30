#!/usr/bin/env python3
"""Phase 3 Job 2(b) — per-category bake-off for S1/S3/S4/S8.
Reuses bakeoff.py engine + signal definitions verbatim; NO strategy changes.
Each category run is its own $1 sub-account (10% positions, same ladder,
0.15% round-trip fees, 1 Jul 2025 -> 25 Nov 2026).
S1 signals reused from signals_s1.json (42). S8 rebuilt from SIG1 + w80.json.
S4 signals regenerated with channel_test.detect() (exact bakeoff_run.py block).
S3: OI data exists only for the Originals 6, so S3 per-category = Originals
only, and its universe == the pooled S3 universe, so the Originals cell IS
the pooled run by construction (verified by re-simulating the 32 traded rows).
"""
import csv, json, os, sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd

OUTDIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
from bakeoff import *  # noqa: F401,F403  (loads 1h data, features, exits, simulator)
# NOTE: star-import rebinds HERE to the bakeoff folder; OUTDIR is ours and is set above.
HERE = OUTDIR
UTC = timezone.utc
BO = "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff"

CATS = {
    "AI": ["TAO", "RENDER", "FET"],
    "Gaming": ["AXS", "SAND", "IMX"],
    "Layer-2": ["ARB", "OP", "STRK"],
    "RWA": ["PENDLE", "QNT", "POLYX"],
    "DePIN": ["FIL", "AR", "THETA"],
    "DeFi": ["UNI", "AAVE", "INJ"],
    "Originals": ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"],
}
CAT_OF = {c: k for k, vs in CATS.items() for c in vs}

def run_cell(sid, signals):
    """Simulate one (strategy, coin-subset) cell; returns summary dict."""
    trades, curve, summ = simulate(signals, fee=FEE)
    gross = simulate_gross(signals)
    return {"strategy": sid, "n_signals": len(signals), "n": summ["n"],
            "wins": summ["wins"], "win_rate": summ["win_rate"],
            "max_dd_pct": summ["max_dd_pct"], "skipped": summ["skipped"],
            "final_net": summ["final_net"], "final_gross": gross,
            "mean_pnl_net_pct": float(np.mean([t["pnl_net"] for t in trades])) if trades else 0.0}, trades

def save_cell_trades(sid, cat, trades):
    path = os.path.join(HERE, f"trades_{sid}_{cat}.csv")
    with open(path, "w") as fh:
        fh.write("coin,entry_date,entry_px,side,kind,reason,exit_date,pnl_gross_pct,pnl_net_pct,size_usd\n")
        for t in trades:
            fh.write(f"{t['coin']},{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['entry_px']:.8g},{t['side']},{t.get('kind','')},{t.get('reason','')},"
                     f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['pnl_gross']:.4f},{t['pnl_net']:.4f},{t['size']:.6f}\n")
    return path

# ------------------------------------------------------------- S1 + S8
print("Loading S1 signals ...", flush=True)
SIG1 = json.load(open(os.path.join(BO, "signals_s1.json")))
W80 = json.load(open(os.path.join(BO, "w80.json")))

def rebuild_ladder(sig, sl_dist=None, tp1_mult=1.5):
    coin, i, side = sig["coin"], sig["entry_idx"], sig["side"]
    entry = sig["entry_px"]; R = sl_dist if sl_dist is not None else sig["sl_dist"]
    direction = 1 if side == "LONG" else -1
    sl = entry*(1 - direction*R/100)
    tp1 = entry*(1 + direction*tp1_mult*R/100)
    tp2 = entry*(1 + direction*2.5*R/100)
    tp3 = entry*(1 + direction*max(sig["exp_move"], 2.5*R)/100)
    gross, net, reason, ei = exit_ladder(coin, i, side, sl, tp1, tp2, tp3)
    s = dict(sig); s.update({"pnl_gross": gross, "reason": reason,
        "exit_ts": int(H1[coin]["t"][ei]), "exit_idx": ei, "sl_dist": R})
    return s

SIG8 = [rebuild_ladder(s, sl_dist=W80[s["coin"]]) for s in SIG1]
print(f"S1 signals={len(SIG1)} S8 signals={len(SIG8)}", flush=True)

# ------------------------------------------------------------- S4 regenerate (exact bakeoff_run.py block)
print("S4: channel-breakout fade regeneration ...", flush=True)
import channel_test as ct
def hourly_atr(coin):
    d = H1[coin]
    h = pd.Series(d["h"]); l = pd.Series(d["l"]); c = pd.Series(d["c"])
    tr = pd.concat([(h-l), (h-c.shift(1)).abs(), (l-c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/14, adjust=False).mean().to_numpy()
SIG4 = []
for coin in COINS:
    d = H1[coin]
    df = pd.DataFrame({"o": d["o"], "h": d["h"], "l": d["l"], "c": d["c"], "v": d["v"]})
    _ch, _tch, bos = ct.detect(df, "1h")
    atr = hourly_atr(coin)
    for bo in bos:
        b = int(bo["bar"])
        if b+24 >= len(d["c"]): continue
        if d["t"][b] < ms(START) or d["t"][b] > ms(LAST_ENTRY): continue
        fade = "SHORT" if bo["dir"] == 1 else "LONG"
        entry = float(d["c"][b]); a = float(atr[b])
        if fade == "SHORT":
            stop = float(d["h"][b]) + 0.5*a; R = (stop-entry)/entry
            tp = entry*(1 - 1.0*R)
        else:
            stop = float(d["l"][b]) - 0.5*a; R = (entry-stop)/entry
            tp = entry*(1 + 1.0*R)
        if R <= 0: continue
        gross = None; reason = "TIMEOUT"; ei = min(b+24, len(d["c"])-1)
        for k in range(b+1, min(b+25, len(d["c"]))):
            if fade == "SHORT":
                hs = d["h"][k] >= stop; ht = d["l"][k] <= tp
            else:
                hs = d["l"][k] <= stop; ht = d["h"][k] >= tp
            if hs and ht:
                gross = (-R*100 if abs(d["o"][k]-stop) < abs(d["o"][k]-tp) else R*100)
                reason = "SL" if abs(d["o"][k]-stop) < abs(d["o"][k]-tp) else "TP1"
                ei = k; break
            if hs:
                gross = -R*100; reason = "SL"; ei = k; break
            if ht:
                gross = R*100; reason = "TP1"; ei = k; break
        if gross is None:
            r = (float(d["c"][ei])/entry - 1) if fade == "LONG" else (1 - float(d["c"][ei])/entry)
            gross = r*100; reason = "TIMEOUT"
        SIG4.append({"coin": coin, "entry_ts": int(d["t"][b]),
            "exit_ts": int(d["t"][ei]), "entry_px": entry, "side": fade,
            "kind": "fade_tp1", "reason": reason, "pnl_gross": gross,
            "strength": R, "entry_idx": b, "exit_idx": ei})
    print(f"  S4 {coin}: breakouts={len(bos)}, signals so far={len(SIG4)}", flush=True)
print(f"S4 signals: {len(SIG4)} (bake-off reported 206)", flush=True)
json.dump(SIG4, open(os.path.join(HERE, "signals_s4_regen.json"), "w"))

# ------------------------------------------------------------- S3 traded rows (pooled cross-check only)
def ms_date(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=UTC).timestamp()*1000)
SIG3_TRADED = []
for r in csv.DictReader(open(os.path.join(BO, "trades_s3_okx_oi.csv"))):
    e_ts = ms_date(r["entry_date"]) - 3600*1000  # 23:00 bar before midnight
    x_ts = ms_date(r["exit_date"]) - 3600*1000
    SIG3_TRADED.append({"coin": r["coin"], "entry_ts": e_ts, "exit_ts": x_ts,
        "entry_px": float(r["entry_px"]), "side": r["side"], "kind": r["kind"],
        "reason": r["reason"], "pnl_gross": float(r["pnl_gross_pct"]),
        "strength": 0.0, "entry_idx": 0, "exit_idx": 0})

# ------------------------------------------------------------- pooled cross-check
PUB = json.load(open(os.path.join(BO, "summary.json")))
RESULTS = {"cells": {}, "per_coin": {}, "cross_check": {}}
for sid, sigs, pubkey in [("s1_control", SIG1, "s1_control"),
                          ("s8_w80", SIG8, "s8_w80"),
                          ("s4_channel_fade", SIG4, "s4_channel_fade")]:
    summ, _ = run_cell(sid, sigs)
    pub = PUB[pubkey]
    RESULTS["cross_check"][sid] = {
        "recomputed_net": summ["final_net"], "published_net": pub["final_net"],
        "diff": summ["final_net"] - pub["final_net"],
        "recomputed_n": summ["n"], "published_n": pub["n"],
        "recomputed_win_rate": summ["win_rate"], "published_win_rate": pub["win_rate"],
        "recomputed_gross": summ["final_gross"], "published_gross": pub["final_gross"]}
    print(f"CROSS-CHECK {sid}: net {summ['final_net']:.4f} vs pub {pub['final_net']:.4f} "
          f"(diff {summ['final_net']-pub['final_net']:+.4f}) n={summ['n']} vs {pub['n']}", flush=True)
summ3, _ = run_cell("s3_okx_oi", SIG3_TRADED)
pub3 = PUB["s3_okx_oi"]
RESULTS["cross_check"]["s3_okx_oi"] = {
    "recomputed_net": summ3["final_net"], "published_net": pub3["final_net"],
    "diff": summ3["final_net"] - pub3["final_net"],
    "recomputed_n": summ3["n"], "published_n": pub3["n"],
    "recomputed_win_rate": summ3["win_rate"], "published_win_rate": pub3["win_rate"],
    "recomputed_gross": summ3["final_gross"], "published_gross": pub3["final_gross"],
    "note": "traded-rows-only replay; S3 universe == Originals, so Originals cell = pooled run"}
print(f"CROSS-CHECK s3_okx_oi: net {summ3['final_net']:.4f} vs pub {pub3['final_net']:.4f} "
      f"(diff {summ3['final_net']-pub3['final_net']:+.4f}) n={summ3['n']} vs {pub3['n']}", flush=True)

# ------------------------------------------------------------- per-category cells
SIGS = {"s1_control": SIG1, "s8_w80": SIG8, "s4_channel_fade": SIG4}
for sid, sigs in SIGS.items():
    for cat, coins in CATS.items():
        sub = [s for s in sigs if s["coin"] in coins]
        summ, trades = run_cell(sid, sub)
        summ["category"] = cat
        RESULTS["cells"][f"{sid}|{cat}"] = summ
        save_cell_trades(sid, cat, trades)
        print(f"[{sid}][{cat}] signals={len(sub)} n={summ['n']} win={summ['win_rate']:.1%} "
              f"net=${summ['final_net']:.4f} gross=${summ['final_gross']:.4f} "
              f"maxDD={summ['max_dd_pct']:.1f}% skipped={summ['skipped']}", flush=True)
# S3: Originals only (= pooled)
summ, trades = run_cell("s3_okx_oi", SIG3_TRADED)
summ["category"] = "Originals"
RESULTS["cells"]["s3_okx_oi|Originals"] = summ
save_cell_trades("s3_okx_oi", "Originals", trades)
print(f"[s3_okx_oi][Originals] n={summ['n']} win={summ['win_rate']:.1%} "
      f"net=${summ['final_net']:.4f} maxDD={summ['max_dd_pct']:.1f}%", flush=True)

# ------------------------------------------------------------- per-coin (all coins x S1/S8/S4; S3 Originals coins)
for sid, sigs in list(SIGS.items()) + [("s3_okx_oi", SIG3_TRADED)]:
    for coin in COINS:
        if sid == "s3_okx_oi" and coin not in CATS["Originals"]:
            continue
        sub = [s for s in sigs if s["coin"] == coin]
        if not sub:
            RESULTS["per_coin"][f"{sid}|{coin}"] = {"strategy": sid, "coin": coin,
                "category": CAT_OF[coin], "n_signals": 0, "n": 0, "wins": 0,
                "win_rate": None, "max_dd_pct": 0.0, "skipped": 0,
                "final_net": 1.0, "final_gross": 1.0, "mean_pnl_net_pct": 0.0}
            continue
        summ, _ = run_cell(sid, sub)
        summ["coin"] = coin; summ["category"] = CAT_OF[coin]
        RESULTS["per_coin"][f"{sid}|{coin}"] = summ

json.dump(RESULTS, open(os.path.join(HERE, "per_category_results.json"), "w"), indent=1)
print("DONE — results written to per_category_results.json", flush=True)
