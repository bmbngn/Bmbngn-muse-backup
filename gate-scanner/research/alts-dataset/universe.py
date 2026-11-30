#!/usr/bin/env python3
"""Top-200 Binance USDT perps by TRUE 7d quote volume, same definition as the
live Binance scanner (binance_scan.py _vol7d: sum over 7 daily candles of
close*volume via TradingView websocket; universe from TV scanner endpoint).
Candidate pool: top 250 by 24h quote volume (7d ranking can only promote a
coin a few ranks, so 250 covers the top-200 boundary with margin).
Resumable: writes universe_7d_partial.json after each coin, final top-200 to
universe_top200_2026-11-27.json + .csv. Safe to re-run (skips coins already
in the partial file)."""
import sys, os, json, time
sys.path.insert(0, os.path.expanduser("~/workspace/binance-scanner"))
from tv_client import fetch_universe, TVClient

OUT = os.path.expanduser("~/workspace/gate-scanner/research/alts-dataset")
PARTIAL = os.path.join(OUT, "universe_7d_partial.json")
FINAL = os.path.join(OUT, "universe_top200_2026-11-27.json")
CSV = os.path.join(OUT, "universe_top200_2026-11-27.csv")
N_CAND = 250

def f(x):
    try: return float(x)
    except Exception: return 0.0

def main():
    done = {}
    if os.path.exists(PARTIAL):
        done = json.load(open(PARTIAL))
        print(f"resuming: {len(done)} coins already measured", flush=True)
    tickers = fetch_universe()
    print(f"universe: {len(tickers)} Binance USDT perps", flush=True)
    cand = tickers[:N_CAND]
    tv = TVClient()
    try:
        for i, t in enumerate(cand):
            c = t["contract"]
            if c in done:
                continue
            try:
                d7 = tv.get_candles(t["tv_symbol"], "1D", 7)
                v7 = sum(f(x["c"]) * f(x["v"]) for x in d7)
                src = "tv-7d"
            except Exception as e:
                v7 = t["quote24h"] * 7
                src = f"fallback-24hx7 ({e})"
            done[c] = {"contract": c, "vol7d_usd": v7, "quote24h_usd": t["quote24h"],
                       "close": t["close"], "source": src,
                       "rank24h": i + 1}
            if (i + 1) % 25 == 0 or i == len(cand) - 1:
                json.dump(done, open(PARTIAL, "w"), indent=1)
                print(f"  {i+1}/{len(cand)} measured, last {c} 7d ${v7/1e9:.2f}B", flush=True)
    finally:
        tv.close()
    json.dump(done, open(PARTIAL, "w"), indent=1)
    ranked = sorted(done.values(), key=lambda x: x["vol7d_usd"], reverse=True)
    top200 = ranked[:200]
    for i, t in enumerate(top200):
        t["rank7d"] = i + 1
    meta = {"date": "2026-11-27", "method": "TV scanner universe, true 7d quote volume = sum of 7 daily candles close*volume; candidate pool top 250 by 24h quote volume",
            "n_perps_total": len(tickers), "n_candidates_7d": len(done),
            "boundary_7d_usd": {"rank200": top200[-1]["vol7d_usd"], "rank201": ranked[200]["vol7d_usd"] if len(ranked) > 200 else None}}
    json.dump({"meta": meta, "top200": top200}, open(FINAL, "w"), indent=1)
    with open(CSV, "w") as fh:
        fh.write("rank7d,contract,vol7d_usd,quote24h_usd,rank24h,close\n")
        for t in top200:
            fh.write(f"{t['rank7d']},{t['contract']},{t['vol7d_usd']:.0f},{t['quote24h_usd']:.0f},{t['rank24h']},{t['close']}\n")
    print(f"DONE: top200 written to {FINAL}")
    print(f"rank1 {top200[0]['contract']} 7d ${top200[0]['vol7d_usd']/1e9:.2f}B | rank200 {top200[-1]['contract']} 7d ${top200[-1]['vol7d_usd']/1e6:.1f}M")
    print(f"boundary: rank201 {ranked[200]['contract']} 7d ${ranked[200]['vol7d_usd']/1e6:.1f}M" if len(ranked) > 200 else "")

if __name__ == "__main__":
    main()
