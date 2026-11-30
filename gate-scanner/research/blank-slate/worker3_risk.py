#!/usr/bin/env python3
"""
Worker 3 — blank-slate coin statistics, risk, sizing, funding.
Inputs ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/
  (1h and 4h, 24 coins) + Gate.io public futures contracts endpoint (no key)
  for minimum-size / fee facts. Funding HISTORY endpoint requires auth
  (returns INVALID_CREDENTIALS) and Binance fapi is geo-blocked from this VM,
  so section 5 is skipped — see report.
Window: 2024-09-01 00:00 UTC .. 2026-11-25 23:00 UTC (last 1h bar open).
"""
import glob, json, math, os, zipfile
from datetime import datetime, timezone
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate")
os.makedirs(OUT, exist_ok=True)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND",
         "IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-11-25 23:00", tz="UTC")
COLS = ["open_time","open","high","low","close","volume","close_time",
        "quote_volume","trades","taker_buy_base","taker_buy_quote","ignore"]

def load(coin, tf):
    pat = os.path.join(DATA, f"{coin.lower()}_klines{tf}", "*.zip")
    frames = []
    for zf in sorted(glob.glob(pat)):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if name.endswith(".csv"):
                    df = pd.read_csv(z.open(name), header=None, names=COLS)
                    frames.append(df)
    if not frames:
        raise FileNotFoundError(pat)
    df = pd.concat(frames, ignore_index=True)
    # Monthly zips use ms; daily Nov-2026 zips use microseconds — normalise.
    ot = pd.to_numeric(df["open_time"], errors="coerce")
    ot = np.where(ot > 1e15, ot // 1000, ot)
    df["ts"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df[(df["ts"] >= START) & (df["ts"] <= END)]
    df = df.sort_values("ts").drop_duplicates("ts")
    return df[["ts","open","high","low","close","volume"]].reset_index(drop=True)

def max_dd(closes):
    peak = np.maximum.accumulate(closes)
    dd = closes / peak - 1.0
    return dd.min(), int(np.argmin(dd))

def adverse(close, low, horizon, thresholds=(0.01,0.02,0.03,0.05)):
    """For each entry bar i (close), worst low over next `horizon` bars.
    Returns dict thr -> fraction of entries whose adverse excursion <= -thr.
    Uses vectorised rolling min of lows shifted by 1."""
    n = len(close)
    lows = low.values
    # rolling min of next `horizon` lows: use pandas rolling on reversed series
    s = pd.Series(lows)
    # min low in bars i+1..i+horizon
    fwd_min = s.shift(-1).rolling(horizon, min_periods=horizon).min()
    # alternative via shift: rolling ending at i+horizon over window horizon of s shifted
    fwd_min = s.iloc[::-1].rolling(horizon, min_periods=horizon).min().iloc[::-1].shift(-1)
    # fwd_min[i] = min(low[i+1 .. i+horizon])
    exc = fwd_min.values / close.values - 1.0
    valid = ~np.isnan(exc)
    return {thr: float(np.mean(exc[valid] <= -thr)) for thr in thresholds}, float(np.nanmedian(exc))

rng = np.random.default_rng(20261128)

per_coin = {}
daily_rets = {}
h1 = {}
h4 = {}

for coin in COINS:
    d1 = load(coin, "1h")
    d4 = load(coin, "4h")
    h1[coin] = d1; h4[coin] = d4
    c = d1["close"].values.astype(float)
    lr = np.diff(np.log(c))
    ann_vol = float(np.std(lr, ddof=1) * np.sqrt(365*24))
    total_ret = float(c[-1]/c[0] - 1)
    mdd, mdd_i = max_dd(c)
    # worst close-to-close moves
    r1 = np.diff(c)/c[:-1]
    c4 = d4["close"].values.astype(float)
    r4 = np.diff(c4)/c4[:-1]
    # daily closes: last 1h close of each UTC day
    dd = d1.set_index("ts")["close"].resample("D").last().dropna()
    dr = np.diff(dd.values)/dd.values[:-1]
    daily_rets[coin] = pd.Series(np.diff(np.log(dd.values)),
                                 index=dd.index[1:])
    adv4, med4 = adverse(d1["close"], d1["low"], 4)
    adv24, med24 = adverse(d1["close"], d1["low"], 24)
    adv4_4h, med4_4h = adverse(d4["close"], d4["low"], 4)
    per_coin[coin] = dict(
        n_1h=int(len(d1)), n_4h=int(len(d4)),
        first_close=float(c[0]), last_close=float(c[-1]),
        first_ts=str(d1["ts"].iloc[0]), last_ts=str(d1["ts"].iloc[-1]),
        total_return=total_ret,
        ann_vol_1h=ann_vol,
        ann_vol_daily=float(np.std(np.diff(np.log(dd.values)), ddof=1)*np.sqrt(365)),
        max_drawdown=float(mdd),
        worst_1h_down=float(r1.min()), worst_1h_up=float(r1.max()),
        worst_4h_down=float(r4.min()), worst_4h_up=float(r4.max()),
        worst_24h_down=float(dr.min()), worst_24h_up=float(dr.max()),
        median_1h_abs_ret=float(np.median(np.abs(r1))),
        pct_1h_abs_gt2=float(np.mean(np.abs(r1) > 0.02)),
        pct_1h_abs_gt5=float(np.mean(np.abs(r1) > 0.05)),
        pct_days_down_gt5=float(np.mean(dr < -0.05)),
        pct_days_up_gt5=float(np.mean(dr > 0.05)),
        adv_1h_4bar_med=float(med4),
        adv_1h_4bar_le1=adv4[0.01], adv_1h_4bar_le2=adv4[0.02],
        adv_1h_4bar_le3=adv4[0.03], adv_1h_4bar_le5=adv4[0.05],
        adv_1h_24bar_le2=adv24[0.02], adv_1h_24bar_le5=adv24[0.05],
        adv_4h_4bar_le2=adv4_4h[0.02], adv_4h_4bar_le5=adv4_4h[0.05],
        adv_4h_4bar_med=float(med4_4h),
    )
    print(f"{coin}: n1h={len(d1)} {d1['ts'].iloc[0].date()}->{d1['ts'].iloc[-1]} "
          f"ret={total_ret:+.1%} vol={ann_vol:.0%} mdd={mdd:.0%}", flush=True)

# ---- cross-coin correlation (daily log returns) ----
D = pd.DataFrame(daily_rets).dropna()
corr = D.corr()
vals = corr.values[np.triu_indices(len(COINS), k=1)]
eig = np.linalg.eigvalsh(corr.values)
pc1_share = float(eig[-1] / eig.sum())
corr_summary = dict(
    n_days=int(len(D)), mean_pairwise_corr=float(vals.mean()),
    median_pairwise_corr=float(np.median(vals)),
    min_pairwise_corr=float(vals.min()), max_pairwise_corr=float(vals.max()),
    mean_corr_to_BTC=float(corr["BTC"].drop("BTC").mean()),
    min_corr_to_BTC=float(corr["BTC"].drop("BTC").min()),
    max_corr_to_BTC=float(corr["BTC"].drop("BTC").max()),
    pc1_variance_share=pc1_share,
    least_corr_coin=str(corr["BTC"].drop("BTC").idxmin()),
    most_corr_coin=str(corr["BTC"].drop("BTC").idxmax()),
)
corr.to_csv(os.path.join(OUT, "worker3_daily_corr.csv"))

# ---- random-entry simulation: 2% stop / 3% target, long, 4h bars ----
# (a) chained sequential trades from first bar; (b) independent random entries.
STOP, TGT = 0.02, 0.03
sim_rows = []
all_seq_outcomes = []   # pooled sequential trades: +1.5 (win) / -1 (loss) in R units
streak_rows = []

def run_chained(d4):
    """Enter at close of bar i; scan forward; stop-first if low<=entry*(1-STOP)
    before/on same bar as high>=entry*(1+TGT) (same-bar tie -> stop)."""
    closes = d4["close"].values.astype(float)
    highs = d4["high"].values.astype(float)
    lows = d4["low"].values.astype(float)
    n = len(closes)
    outcomes, holds = [], []
    i = 0
    while i < n - 1:
        entry = closes[i]
        stop_px, tgt_px = entry*(1-STOP), entry*(1+TGT)
        j = i + 1
        resolved = False
        while j < n:
            hit_stop = lows[j] <= stop_px
            hit_tgt = highs[j] >= tgt_px
            if hit_stop or hit_tgt:
                outcomes.append(1 if (hit_tgt and not hit_stop) else 0)
                holds.append(j - i)
                resolved = True
                break
            j += 1
        if not resolved:
            break  # censored tail trade discarded
        i = j + 1  # next entry at close of the bar AFTER exit bar
    return outcomes, holds

def run_random(d4, k=2000, seed=0):
    closes = d4["close"].values.astype(float)
    highs = d4["high"].values.astype(float)
    lows = d4["low"].values.astype(float)
    n = len(closes)
    r = np.random.default_rng(seed)
    idx = r.integers(0, n - 200, size=k)  # leave room to resolve
    wins = 0; resolved = 0; holds = []
    for i in idx:
        entry = closes[i]
        stop_px, tgt_px = entry*(1-STOP), entry*(1+TGT)
        sh = np.argmax(lows[i+1:] <= stop_px)
        th = np.argmax(highs[i+1:] >= tgt_px)
        sh_hit = lows[i+1:][sh] <= stop_px if len(lows[i+1:]) else False
        th_hit = highs[i+1:][th] >= tgt_px if len(highs[i+1:]) else False
        # argmax returns 0 when no True; verify
        if not sh_hit: sh = np.inf
        if not th_hit: th = np.inf
        if np.isinf(sh) and np.isinf(th):
            continue
        resolved += 1
        if th < sh or (th == sh and False):
            wins += 1; holds.append(th+1)
        elif sh <= th:  # stop first, incl. same-bar tie
            holds.append(sh+1)
        else:
            wins += 1; holds.append(th+1)
    return wins, resolved, holds

for coin in COINS:
    d4 = h4[coin]
    oc, holds = run_chained(d4)
    w, res, holds_r = run_random(d4, k=2000, seed=hash(coin) % 10000)
    # streaks in chained sequence
    max_loss_streak = cur = 0
    streak_lengths = []
    for o in oc:
        if o == 0:
            cur += 1; max_loss_streak = max(max_loss_streak, cur)
        else:
            if cur: streak_lengths.append(cur)
            cur = 0
    if cur: streak_lengths.append(cur)
    all_seq_outcomes += [1.5 if o else -1.0 for o in oc]
    sim_rows.append(dict(
        coin=coin, chained_trades=len(oc),
        chained_win_rate=float(np.mean(oc)) if oc else float("nan"),
        chained_stop_first=float(1-np.mean(oc)) if oc else float("nan"),
        chained_median_hold_bars=float(np.median(holds)) if holds else float("nan"),
        chained_max_loss_streak=int(max_loss_streak),
        chained_n_loss_streaks=len(streak_lengths),
        chained_streaks_ge3=int(sum(1 for s in streak_lengths if s >= 3)),
        chained_streaks_ge5=int(sum(1 for s in streak_lengths if s >= 5)),
        random_n=2000, random_resolved=int(res),
        random_win_rate=float(w/res) if res else float("nan"),
        random_stop_first=float(1-w/res) if res else float("nan"),
        random_median_hold_bars=float(np.median(holds_r)) if holds_r else float("nan"),
    ))
    print(f"SIM {coin}: chained n={len(oc)} win={np.mean(oc):.3f} maxLoseStreak={max_loss_streak} "
          f"| random win={w/res:.3f} (n={res})", flush=True)

sim = pd.DataFrame(sim_rows)
pooled_win = float(np.mean([1 if o > 0 else 0 for o in all_seq_outcomes]))
pooled_R = np.array(all_seq_outcomes, dtype=float)
n_trades_pooled = len(pooled_R)

# Kelly for the 2%-stop/3%-target payoff (win +1.5R, loss -1R), pooled chained win rate
p = pooled_win; b = 1.5
kelly = p - (1-p)/b
ev_R = p*1.5 - (1-p)*1.0

# ---- Monte Carlo sizing: bootstrap pooled sequential trade outcomes ----
# Paths of N trades, fixed-fraction risk f of current equity per trade.
# P(max drawdown from running peak >= 50%) and P(ruin to <10%) over the path.
rng2 = np.random.default_rng(7)
N_TRADES, N_PATHS = 200, 20000
mc = {}
for f in [0.005, 0.01, 0.02, 0.03, 0.05]:
    draws = rng2.choice(pooled_R, size=(N_PATHS, N_TRADES))
    eq = np.cumprod(1 + f*draws, axis=1)
    eq = np.concatenate([np.ones((N_PATHS, 1)), eq], axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = eq/peak - 1
    mc[f] = dict(
        risk_per_trade=f,
        p_dd50=float(np.mean(dd.min(axis=1) <= -0.50)),
        p_dd30=float(np.mean(dd.min(axis=1) <= -0.30)),
        p_dd20=float(np.mean(dd.min(axis=1) <= -0.20)),
        median_final_eq=float(np.median(eq[:, -1])),
        p_final_below_half=float(np.mean(eq[:, -1] < 0.5)),
        p_final_above_start=float(np.mean(eq[:, -1] > 1.0)),
    )
    print("MC f=", f, mc[f], flush=True)

# Also: same MC but with the win rate a strategy MUST have to justify f=1%:
# analytic ruin approx for fixed-fraction: P(50% DD) dominated by streaks.
# Max consecutive losses needed to halve equity at risk f: n = ln(0.5)/ln(1-f)
streak_halving = {f: math.ceil(math.log(0.5)/math.log(1-f)) for f in [0.005,0.01,0.02,0.03,0.05]}

# ---- Gate.io public contracts: minimum size / fees (no key) ----
import urllib.request
gate = {}
for coin in COINS:
    contract = f"{coin}_USDT"
    try:
        with urllib.request.urlopen(
                f"https://api.gateio.ws/api/v4/futures/usdt/contracts/{contract}",
                timeout=15) as resp:
            j = json.load(resp)
        gate[coin] = dict(
            contract=contract, status=j.get("status"),
            order_size_min=j.get("order_size_min"),
            quanto_multiplier=float(j.get("quanto_multiplier", 0) or 0),
            mark_price=float(j.get("mark_price", 0) or 0),
            min_notional_usd=(float(j.get("order_size_min", 0) or 0)
                              * float(j.get("quanto_multiplier", 0) or 0)
                              * float(j.get("mark_price", 0) or 0)),
            leverage_max=j.get("leverage_max"), leverage_min=j.get("leverage_min"),
            taker_fee_rate=j.get("taker_fee_rate"), maker_fee_rate=j.get("maker_fee_rate"),
            funding_interval_s=j.get("funding_interval"),
            funding_rate_now=j.get("funding_rate"),
        )
    except Exception as e:
        gate[coin] = dict(contract=contract, error=str(e))
    print("GATE", coin, gate[coin], flush=True)

out = dict(
    window=dict(start="2024-09-01T00:00:00Z", end="2026-11-25T23:00:00Z",
                note="1h bars; 4h bars same window"),
    per_coin=per_coin,
    correlation=corr_summary,
    corr_to_btc={c: float(corr["BTC"][c]) for c in COINS},
    simulation=dict(stop=STOP, target=TGT, side="long", entry="4h close",
                    tie_rule="same-bar stop+target -> stop first",
                    pooled_chained_trades=n_trades_pooled,
                    pooled_chained_win_rate=pooled_win,
                    pooled_stop_first_rate=1-pooled_win,
                    pooled_EV_R_per_trade=float(ev_R),
                    kelly_fraction_R=float(kelly),
                    per_coin=sim_rows),
    sizing_monte_carlo=dict(N_trades=N_TRADES, N_paths=N_PATHS,
                            outcomes="bootstrap of pooled chained 2%/3% trades (+1.5R/-1R, no fees)",
                            results=list(mc.values()),
                            consecutive_losses_to_halve_equity=streak_halving),
    gate_contracts=gate,
    funding="SKIPPED: Gate.io /futures/usdt/funding_rate_history returns "
            "INVALID_CREDENTIALS (auth required) from this VM; Binance fapi "
            "geo-blocked. No funding history fetched.",
)
with open(os.path.join(OUT, "worker3-risk.json"), "w") as f:
    json.dump(out, f, indent=2)
pd.DataFrame.from_dict(per_coin, orient="index").to_csv(
    os.path.join(OUT, "worker3-per-coin.csv"))
sim.to_csv(os.path.join(OUT, "worker3-simulation.csv"), index=False)
print("DONE")
print("pooled win", pooled_win, "EV_R", ev_R, "kelly", kelly)
print("corr", corr_summary)
