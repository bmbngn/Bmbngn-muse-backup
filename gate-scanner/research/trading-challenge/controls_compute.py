#!/usr/bin/env python3
"""Trading-challenge CONTROLS worker — recompute controls 1-3 from on-disk data.
Controls 1-2: Binance-vision 1h klines (phase7/common.py loader).
Control 3: Gate funding JSONs in phase8-funding/ (1 Jun - 27 Nov 2026 only).
Control 4 verified separately from phase4/scanner-family/results.json + equity CSV.
Entry: close of the 23:00 UTC 1h bar on 2024-09-01 (the 1 Sep 2024 daily close).
Exit:  close of the 23:00 UTC 1h bar on 2026-11-25 (common last day; old six end Nov 25).
Fees: 0.15% round trip on the single B&H buy+sell (applied once to final capital).
Max DD: peak-to-trough on the DAILY-close equity curve (close of each UTC day's 23:00 bar).
"""
import sys, json, glob
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/phase7")
import numpy as np
from datetime import datetime, timezone
from common import load_klines, COINS

def ms(y, m, d, h=0):
    return int(datetime(y, m, d, h, tzinfo=timezone.utc).timestamp() * 1000)

START = ms(2024, 9, 1)          # first 1h bar open 2024-09-01 00:00 UTC
END_OPEN = ms(2026, 11, 25, 23) # last 1h bar open 2025-11-25 23:00 UTC
FEE_RT = 0.0015

def daily_closes(coin):
    t, o, h, l, c, v = load_klines(coin, "1h")
    sel = (t >= START) & (t <= END_OPEN)
    t, c = t[sel], c[sel]
    # entry close = close of 2024-09-01 23:00 bar; exit close = close of 2026-11-25 23:00 bar
    assert t[0] == START and t[-1] == END_OPEN, (coin, t[0], t[-1], len(t))
    # daily closes: one per UTC day = close of the 23:00 bar each day
    day_idx = (t - START) // 3600_000 // 24
    # bars are complete 24/day; take every 24th bar (the 23:00 bar)
    dc = c[23::24]
    assert len(dc) == 816, (coin, len(dc))  # 2024-09-01 .. 2025-11-25 inclusive = 816 days
    return t, c, dc

def max_dd(equity):
    peak = np.maximum.accumulate(equity)
    dd = (equity - peak) / peak
    return -dd.min()

results = {}
eq_curves = {}
for coin in COINS:
    t, c, dc = daily_closes(coin)
    entry, exitp = dc[0], dc[-1]
    eq = 10.0 / 24 * (dc / entry)  # per-coin $10/24 slice, gross of fees
    eq_curves[coin] = eq
    results[coin] = dict(entry=float(entry), exit=float(exitp),
                         ret=float(exitp / entry - 1),
                         final_gross=float(10.0 / 24 * exitp / entry),
                         max_dd=float(max_dd(eq)))

# Control 1: BTC buy-and-hold
btc = results["BTC"]
btc_final = 10.0 * (btc["exit"] / btc["entry"]) * (1 - FEE_RT)
btc_eq = 10.0 * (daily_closes("BTC")[2] / btc["entry"])
print(f"BTC entry {btc['entry']:.2f} exit {btc['exit']:.2f} "
      f"gross ret {btc['ret']*100:.2f}% final net ${btc_final:.4f} maxDD {max_dd(btc_eq)*100:.2f}%")

# Control 2: equal-weight 24
eq24 = sum(eq_curves[c] for c in COINS)  # sums to $10 at entry
eq24_net = eq24 * (1 - FEE_RT)
print(f"EW24 final net ${eq24_net[-1]:.4f} ret {(eq24_net[-1]/10-1)*100:.2f}% "
      f"maxDD {max_dd(eq24)*100:.2f}% (gross final ${eq24[-1]:.4f})")
ranked = sorted(results.items(), key=lambda kv: kv[1]["ret"])
print("worst:", [(k, f"{v['ret']*100:.1f}%") for k, v in ranked[:3]])
print("best: ", [(k, f"{v['ret']*100:.1f}%") for k, v in ranked[-3:]])
print("n positive:", sum(1 for v in results.values() if v["ret"] > 0), "/24")
for k, v in sorted(results.items(), key=lambda kv: -kv[1]["ret"]):
    print(f"  {k:7s} entry {v['entry']:12.6g} exit {v['exit']:12.6g} ret {v['ret']*100:7.2f}% "
          f"slice-final ${v['final_gross']:.4f} maxDD {v['max_dd']*100:5.2f}%")

# Control 3: basis — recompute from raw funding JSONs (Gate, 1 Jun - 27 Nov 2026)
print("\n--- BASIS recompute ---")
fund_dir = "/home/hatch/workspace/gate-scanner/research/phase8-funding"
tot_gross, tot_net, n = 0.0, 0.0, 0
per = {}
for coin in COINS:
    d = json.load(open(f"{fund_dir}/funding_{coin}_USDT.json"))
    s = d["settlements"]
    # common window used by worker B: 1 Jun 2026 -> 27 Nov 2026 (first 540 settlements
    # for 8h coins; 4h coins TAO/RENDER/IMX/STRK/POLYX have 1000-1080 over a shorter span)
    rates = [x["r"] for x in s]
    days = (s[-1]["t"] - s[0]["t"]) / 86400
    gross = sum(rates) * 100  # % of notional over the window
    net = gross - 0.38        # base round-trip cost 0.38% (worker B)
    net_ann = net * 365 / days
    per[coin] = dict(n=len(rates), days=days, gross=gross, net=net, net_ann=net_ann)
    tot_gross += gross; tot_net += net; n += 1
    print(f"  {coin:7s} n={len(rates):4d} days={days:6.2f} gross {gross:+7.3f}% net {net:+7.3f}% net_ann {net_ann:+7.2f}%/yr")
print(f"POOLED mean-of-coins: gross {tot_gross/n:.4f}% net {tot_net/n:.4f}% over window; "
      f"net_ann (mean of per-coin ann) {sum(v['net_ann'] for v in per.values())/n:.4f}%/yr")
# pooled from worker-basis-results.json for comparison
wb = json.load(open(f"{fund_dir}/worker-basis-results.json"))["pooled"]
print(f"worker-basis pooled: gross {wb['gross_pct']:.4f}% net {wb['net_pct']:.4f}% "
      f"net_ann {wb['net_ann_pct']:.4f}%/yr eq_end {wb['eq_end_pct']:.4f}% eq_max_dd {wb['eq_max_dd_pct']:.4f}%")
eqd = np.array(json.load(open(f"{fund_dir}/worker-basis-results.json"))["pooled_eq_daily"])
print(f"recomputed pooled-eq max DD from pooled_eq_daily: {max_dd(100+eqd):.4f}% "
      f"(eq_end {eqd[-1]:.4f}%)")
# full-window extrapolation of the verified +0.65%/yr over 2.2329 yrs (1 Sep 2024 -> 25 Nov 2026)
yrs = (ms(2026,11,25)-ms(2024,9,1))/86400/365
print(f"window years {yrs:.4f}; $10 extrapolated at +0.6458%/yr: ${10*(1.006458**yrs):.4f}; "
      f"at +0.65%/yr: ${10*(1.0065**yrs):.4f}")
print(f"basis sub-window $10 final (net, 179.67d): ${10*(1+wb['net_pct']/100):.4f}")
json.dump({"per_coin_bh": results, "basis_per_coin": per}, open(
    "/home/hatch/workspace/gate-scanner/research/trading-challenge/controls_raw.json", "w"), indent=1)
