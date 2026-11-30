"""A1 addendum: variant (b) queue re-tested with DISTINCT-TIMESTAMP clusters.
The main run's cluster_rank counted same-timestamp signals as sequential, so
"2nd/3rd of a cluster" mostly meant "another coin crashing at the same bar close"
-- still a first leg, not a later leg. Here a cluster is a chain of DISTINCT signal
timestamps with gaps <=16h; rank = number of distinct earlier signal-times in the
cluster. Variants: b2 = take distinct-time ranks 1-2 (2nd/3rd signal-TIME of a
cluster); b4 = take distinct-time ranks >=3 (deep legs only). Same engine/rules
as workerA1_bounce.py: 4h >=10% single-bar, $10, 1% sizing, no cap, hold 4 bars,
0.15% round-trip fees, zero slippage, kill-switch $8.00, no stop.
"""
import os, glob, zipfile, io, bisect
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import numpy as np, pandas as pd, json

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
WIN_START_MS = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
WIN_END_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)
FEE_HALF = 0.00075
BAR4H_MS = 4 * 3600 * 1000
W16 = 16 * 3600 * 1000

coin_bars, coin_lows, coin_close_ms = {}, {}, {}
for coin in COINS:
    d = os.path.join(DATA, f"{coin.lower()}_klines4h")
    rows = {}
    for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if not n.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(zf.read(n)), header=None, usecols=[0, 3, 4])
                for t, lo, c in zip(df.iloc[:, 0], df.iloc[:, 1], df.iloc[:, 2]):
                    t = int(t); t = t // 1000 if t >= 10**14 else t
                    if WIN_START_MS <= t < WIN_END_MS:
                        rows[t] = (float(lo), float(c))
    bars = sorted(rows.items())
    coin_bars[coin] = [c for _, (_, c) in bars]
    coin_lows[coin] = [lo for _, (lo, _) in bars]
    coin_close_ms[coin] = [t + BAR4H_MS - 1 for t, _ in bars]

signals = {}
for coin in COINS:
    cl = coin_bars[coin]
    sig = {}
    for i in range(1, len(cl)):
        if cl[i] / cl[i - 1] - 1 <= -0.10:
            sig[coin_close_ms[coin][i]] = i
    signals[coin] = sig

# distinct-timestamp cluster ranks
times = sorted({ct for coin in COINS for ct in signals[coin]})
trank = {}
prev = None; r = 0
for t in times:
    if prev is None or t - prev > W16:
        r = 0
    else:
        r += 1
    trank[t] = r
    prev = t
print("distinct signal-times:", len(times), "clusters:",
      sum(1 for i, t in enumerate(times) if i == 0 or t - times[i-1] > W16))

all_ct = sorted({ct for coin in COINS for ct in coin_close_ms[coin]})
close_at = defaultdict(dict)
for coin in COINS:
    for ct, c in zip(coin_close_ms[coin], coin_bars[coin]):
        close_at[ct][coin] = c
bar_idx_at = {coin: {ct: i for i, ct in enumerate(coin_close_ms[coin])} for coin in COINS}

def run(name, take):
    cash = 10.0; positions = {}; latest = {}; trades = []
    n_sig = 0; n_rule = 0; n_hold = 0; stopped = False; snaps = []
    def eq_now():
        return cash + sum(p["units"] * latest.get(c, p["entry_price"]) for c, p in positions.items())
    for ct in all_ct:
        for coin, px in close_at.get(ct, {}).items():
            latest[coin] = px
        for coin in list(positions):
            p = positions[coin]
            if p["exit_ct"] == ct:
                px = latest[coin]
                proc = p["units"] * px * (1 - FEE_HALF)
                cash += proc
                trades.append({"coin": coin, "notional": p["notional"], "proceeds": proc,
                               "net_return": proc / p["notional"] - 1.0})
                del positions[coin]
        if not stopped:
            cands = []
            for coin in COINS:
                idx = signals[coin].get(ct)
                if idx is None:
                    continue
                n_sig += 1
                if not take(trank[ct]):
                    n_rule += 1; continue
                if coin in positions:
                    n_hold += 1; continue
                cands.append((coin, idx))
            if cands:
                eq = eq_now()
                for coin, idx in cands:
                    px = latest[coin]; notional = 0.01 * eq
                    units = notional * (1 - FEE_HALF) / px
                    exit_ct = coin_close_ms[coin][idx + 4] if idx + 4 < len(coin_bars[coin]) else coin_close_ms[coin][-1]
                    positions[coin] = {"entry_price": px, "exit_ct": exit_ct, "units": units, "notional": notional}
                    cash -= notional
        eq = eq_now(); snaps.append((ct, eq))
        if not stopped and eq < 8.0:
            stopped = True
            for coin, p in list(positions.items()):
                px = latest.get(coin, p["entry_price"]); proc = p["units"] * px * (1 - FEE_HALF)
                cash += proc
                trades.append({"coin": coin, "notional": p["notional"], "proceeds": proc,
                               "net_return": proc / p["notional"] - 1.0})
                del positions[coin]
            snaps[-1] = (ct, eq_now())
    for coin, p in list(positions.items()):
        px = latest.get(coin, p["entry_price"]); proc = p["units"] * px * (1 - FEE_HALF)
        cash += proc
        trades.append({"coin": coin, "notional": p["notional"], "proceeds": proc,
                       "net_return": proc / p["notional"] - 1.0})
        del positions[coin]
    # max DD on daily equity
    st = [t for t, _ in snaps]; se = [e for _, e in snaps]
    peak = -1e18; mdd = 0.0; day = datetime(2024, 9, 1, tzinfo=timezone.utc)
    d1 = datetime(2026, 11, 25, tzinfo=timezone.utc)
    while day <= d1:
        dem = int((day + timedelta(days=1)).timestamp() * 1000) - 1
        i = bisect.bisect_right(st, dem) - 1
        eq = se[i] if i >= 0 else 10.0
        if day == d1: eq = cash
        peak = max(peak, eq); mdd = min(mdd, eq / peak - 1.0)
        day += timedelta(days=1)
    rets = [t["net_return"] for t in trades]
    out = {"variant": name, "stop": False, "final_capital": round(cash, 4),
           "return_pct": round((cash / 10 - 1) * 100, 2), "max_drawdown_pct": round(mdd * 100, 2),
           "trades": len(trades),
           "win_rate": round(sum(1 for x in rets if x > 0) / len(rets), 4) if rets else None,
           "mean_net_per_trade": round(sum(rets) / len(rets), 5) if rets else None,
           "worst_trade": round(min(rets), 4) if rets else None,
           "best_trade": round(max(rets), 4) if rets else None,
           "signals_seen": n_sig, "skipped_rule": n_rule, "skipped_holding": n_hold,
           "kill_switch_triggered": stopped}
    print(name, out, flush=True)
    return out

res = {
  "b2_queue_distinct_time_ranks1-2": run("b2_queue_distinct_time_ranks1-2", lambda r: r in (1, 2)),
  "b4_queue_distinct_time_ranks3plus": run("b4_queue_distinct_time_ranks3plus", lambda r: r >= 3),
}
with open(os.path.join(OUT, "workerA1_bounce_addendum.json"), "w") as f:
    json.dump(res, f, indent=2)
print("WROTE workerA1_bounce_addendum.json")
