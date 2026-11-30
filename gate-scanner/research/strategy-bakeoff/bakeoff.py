#!/usr/bin/env python3
"""Phase 2 — Top-10 strategy bake-off (paper trade only, no real money).
1 Jul 2025 -> 27 Nov 2026 (data truncated to 25 Nov 2026 23:00 UTC common end;
last entries 24 Nov 2026 so every 24h exit completes inside the data).
Universe: 24 coins from Track D. Start $1 each. Position size 10% of equity.
Ladder: max concurrent = 1 while equity < $2, +1 per doubling, cap 6.
Fees: 0.15% round-trip per trade, net reported beside gross.
Chronological only, no lookahead in any signal; exit outcomes are computed
from bars after entry (outcome computation, not signal lookahead).
Run: ~/workspace/gate-scanner/venv/bin/python bakeoff.py
"""
import glob, io, json, math, os, sys, zipfile
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = "/home/hatch/workspace/gate-scanner/research/data"
OUT = HERE
UTC = timezone.utc
sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/channel-test")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/small-leads")
import gate_scan as g  # noqa: E402  (rsi/atr/vol_ratio/vol_factor/order blocks)

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND",
         "IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
CAT = {"BTC":"Majors","ETH":"Majors","BNB":"Majors","PEPE":"Meme","SOL":"L1",
       "LINK":"Oracle","TAO":"AI","RENDER":"AI","FET":"AI","AXS":"Gaming",
       "SAND":"Gaming","IMX":"Gaming","ARB":"L2","OP":"L2","STRK":"L2",
       "PENDLE":"RWA","QNT":"RWA","POLYX":"RWA","FIL":"DePIN","AR":"DePIN",
       "THETA":"DePIN","UNI":"DeFi","AAVE":"DeFi","INJ":"DeFi"}
TRIPLES = [["BTC","ETH","BNB"],["TAO","RENDER","FET"],["AXS","SAND","IMX"],
           ["ARB","OP","STRK"],["PENDLE","QNT","POLYX"],["FIL","AR","THETA"],
           ["UNI","AAVE","INJ"]]
FEE = 0.15  # % round-trip
START = datetime(2025,7,1,tzinfo=UTC)
LAST_ENTRY = datetime(2025,11,24,tzinfo=UTC)  # placeholder fixed below
LAST_ENTRY = datetime(2026,11,24,tzinfo=UTC)
END = datetime(2026,11,25,23,0,tzinfo=UTC)
WARM_END = datetime(2025,7,1,tzinfo=UTC)

def ms(dt): return int(dt.timestamp()*1000)

# ---------------------------------------------------------------- data load
def load_1h(coin):
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines1h")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                first = txt.readline()
                has_header = not first.split(",")[0].strip().lstrip("-").isdigit()
                lines = ([first] if not has_header else []) + txt.readlines()
                for line in lines:
                    p = line.strip().split(",")
                    if len(p) < 6: continue
                    t = int(float(p[0]))
                    if t >= 10**14: t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]))
    ts = sorted(rows)
    a = np.array([rows[t] for t in ts], dtype=float)
    return {"t": np.array(ts, dtype=np.int64), "o": a[:,0], "h": a[:,1],
            "l": a[:,2], "c": a[:,3], "v": a[:,4]}

def load_15m(coin):
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines15")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                first = txt.readline()
                has_header = not first.split(",")[0].strip().lstrip("-").isdigit()
                lines = ([first] if not has_header else []) + txt.readlines()
                for line in lines:
                    p = line.strip().split(",")
                    if len(p) < 6: continue
                    t = int(float(p[0]))
                    if t >= 10**14: t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]))
    ts = sorted(rows)
    a = np.array([rows[t] for t in ts], dtype=float)
    return {"t": np.array(ts, dtype=np.int64), "o": a[:,0], "h": a[:,1],
            "l": a[:,2], "c": a[:,3], "v": a[:,4]}

print("Loading 1h data ...", flush=True)
H1 = {}
for coin in COINS:
    H1[coin] = load_1h(coin)
    print(f"  {coin}: {len(H1[coin]['t'])} bars "
          f"{datetime.fromtimestamp(H1[coin]['t'][0]/1000, UTC):%Y-%m-%d} -> "
          f"{datetime.fromtimestamp(H1[coin]['t'][-1]/1000, UTC):%Y-%m-%d %H:%M}", flush=True)

# ------------------------------------------------------- daily grid + feats
def entry_indices(coin, start=None, end=None):
    """1h bar index of the 23:00 bar before each midnight start..end.
    Default grid covers warmup (2024-09-01) through last entry (2026-11-24);
    only dates >= 2025-07-01 are tradable."""
    start = start or datetime(2024,9,1,tzinfo=UTC)
    end = end or LAST_ENTRY
    t = H1[coin]["t"]
    idxs, dates = [], []
    d = start
    while d <= end:
        target = ms(d) - 3600*1000
        i = int(np.searchsorted(t, target))
        if i < len(t) and t[i] == target:
            idxs.append(i); dates.append(d)
        d += timedelta(days=1)
    return np.array(idxs), dates

def hourly_features(coin):
    """10 scanner ML features + extras, hourly, sampled at daily entry idxs."""
    d = H1[coin]
    c = pd.Series(d["c"]); h = pd.Series(d["h"]); l = pd.Series(d["l"])
    v = pd.Series(d["v"])
    # RSI14 (gate_scan.rsi equivalent, vectorised Wilder)
    delta = c.diff()
    gain = delta.clip(lower=0); loss = -delta.clip(upper=0)
    ag = gain.ewm(alpha=1/14, adjust=False).mean()
    al = loss.ewm(alpha=1/14, adjust=False).mean()
    rsi = 100 - 100/(1 + ag/al.replace(0, np.nan))
    tr = pd.concat([(h-l), (h-c.shift(1)).abs(), (l-c.shift(1)).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/14, adjust=False).mean()
    atr_pct = atr/c*100
    mom24 = c/c.shift(24)-1; mom72 = c/c.shift(72)-1
    hi24 = h.rolling(24).max(); lo24 = l.rolling(24).min()
    dist_hi = c/hi24-1; dist_lo = c/lo24-1
    ret5 = c/c.shift(5)-1; ret1 = c/c.shift(1)-1
    vol_ratio = v/v.rolling(20).mean()
    atr_ratio = atr/atr.rolling(30).mean()
    ret3 = c/c.shift(72)-1; ret7 = c/c.shift(168)-1; ret30 = c/c.shift(720)-1
    ma7 = c/c.rolling(168).mean()-1; ma30 = c/c.rolling(720).mean()-1
    dlogvol = np.log(v.replace(0, np.nan)).diff()
    ret24 = c/c.shift(24)-1  # signed 24h return ending at this bar
    feats = pd.DataFrame({"rsi": rsi, "atr_pct": atr_pct, "mom24": mom24,
        "mom72": mom72, "dist_hi": dist_hi, "dist_lo": dist_lo, "ret5": ret5,
        "ret1": ret1, "vol_ratio": vol_ratio, "atr_ratio": atr_ratio,
        "ret3": ret3, "ret7": ret7, "ret30": ret30, "ma7": ma7, "ma30": ma30,
        "dlogvol": dlogvol, "ret24": ret24})
    return feats

print("Computing features ...", flush=True)
FEAT, EIDX, DATES = {}, {}, None
for coin in COINS:
    EIDX[coin], DATES = entry_indices(coin)
    FEAT[coin] = hourly_features(coin).iloc[EIDX[coin]].reset_index(drop=True)
    FEAT[coin]["date"] = DATES
    FEAT[coin]["idx"] = EIDX[coin]
    FEAT[coin]["close"] = H1[coin]["c"][EIDX[coin]]
print(f"  daily grid: {len(DATES)} days {DATES[0].date()} -> {DATES[-1].date()} "
      f"({sum(1 for d in DATES if d >= START)} tradable)", flush=True)

def vol_ratio_np(closes):
    """gate_scan.vol_ratio, numpy version: mean|1h ret| last 24h / median|1h ret| last 720h."""
    if len(closes) < 26: return 1.0
    r = np.abs(np.diff(closes)/closes[:-1])
    if len(r) < 24: return 1.0
    med = np.median(r[-720:]) if len(r) >= 720 else np.median(r)
    return float(np.mean(r[-24:])/med) if med else 1.0

def exp_move_and_sl(coin, i):
    """Expected directional 24h move (median directional 24h move, last 30d)
    + v3 wick stop + v10 vol factor. i = 1h entry index."""
    d = H1[coin]; c = d["c"]
    signed = c[max(0,i-719):i+1] / c[max(0,i-743):i-23] - 1 if i >= 744 else np.array([])
    # simpler: signed 24h returns ending at bars i-719..i
    s = c[max(24,i-719):i+1] / c[max(0,i-743):i-23] - 1
    pos = np.sort(s[s > 0]); neg = np.sort(-s[s < 0])
    exp_long = float(pos[len(pos)//2]*100) if len(pos) >= 50 else float(np.median(np.abs(s))*100)
    exp_short = float(neg[len(neg)//2]*100) if len(neg) >= 50 else exp_long
    atr_pct = float(FEAT[coin].iloc[0]["atr_pct"])  # placeholder, replaced below
    return exp_long, exp_short

# per-day vol ratios + market ratio (vectorised over entry days)
print("Computing vol ratios / exp moves / wick stops ...", flush=True)
VOL, MKT = {}, []
for coin in COINS:
    vr = []
    for i in EIDX[coin]:
        vr.append(vol_ratio_np(H1[coin]["c"][max(0,i-999):i+1]))
    VOL[coin] = np.array(vr)
for j in range(len(DATES)):
    MKT.append(float(np.mean([VOL[k][j] for k in ("BTC","ETH","BNB")])))
MKT = np.array(MKT)

def sl_tp_levels(coin, j, side):
    """Returns (sl_dist_pct, exp_move_pct, tp1, tp2, tp3, ob_used) for entry day j.
    v3 wick stop x v10 vol factor, then v9 order-block stop if affordable."""
    i = int(EIDX[coin][j]); d = H1[coin]; c = d["c"]; entry = float(c[i])
    f = FEAT[coin].iloc[j]
    atr_pct = float(f["atr_pct"]); atr = atr_pct/100*entry
    if side == "LONG":
        wicks = np.sort((c[max(0,i-71):i+1]-d["l"][max(0,i-71):i+1])/c[max(0,i-71):i+1]*100)
    else:
        wicks = np.sort((d["h"][max(0,i-71):i+1]-c[max(0,i-71):i+1])/c[max(0,i-71):i+1]*100)
    p90 = float(wicks[min(len(wicks)-1, int(0.90*len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5*atr_pct, p90 + 0.5*atr_pct, 0.5)
    vf = g.vol_factor(float(VOL[coin][j]), float(MKT[j]))
    sl_dist = sl_v3 * vf
    # expected directional move
    s = c[max(24,i-719):i+1] / c[max(0,i-743):i-23] - 1
    if side == "LONG":
        dd = np.sort(s[s > 0]); exp_move = float(dd[len(dd)//2]*100) if len(dd) >= 50 else float(np.median(np.abs(s))*100)
    else:
        dd = np.sort(-s[s < 0]); exp_move = float(dd[len(dd)//2]*100) if len(dd) >= 50 else float(np.median(np.abs(s))*100)
    # v9 order block on 4h candles
    ob_used = False
    try:
        h4 = []
        for b in range(max(0, i-999), i+1, 4):
            seg = slice(b, min(b+4, i+1))
            if seg.stop - seg.start < 4: continue
            h4.append({"t": int(d["t"][b]), "o": float(d["o"][b]), "h": float(np.max(d["h"][seg])),
                       "l": float(np.min(d["l"][seg])), "c": float(d["c"][seg.stop-1]),
                       "v": float(np.sum(d["v"][seg]))})
        direction = 1 if side == "LONG" else -1
        wick_sl = entry * (1 - direction*sl_dist/100)
        ob_cand, ob_zone = g.ob_stop_for(side, entry, wick_sl, h4, atr)
        final_sl, ob_used, _gap = g.apply_ob_stop(side, entry, wick_sl, ob_cand, ob_zone, exp_move, 1.0)
        sl_dist = abs(final_sl/entry - 1)*100
    except Exception as e:
        pass
    R = sl_dist
    if side == "LONG":
        tp1 = entry*(1+1.5*R/100); tp2 = entry*(1+2.5*R/100)
        tp3 = entry*(1+max(exp_move, 2.5*R)/100)
    else:
        tp1 = entry*(1-1.5*R/100); tp2 = entry*(1-2.5*R/100)
        tp3 = entry*(1-max(exp_move, 2.5*R)/100)
    return sl_dist, exp_move, tp1, tp2, tp3, ob_used

# ---------------------------------------------------------------- exits
def exit_ladder(coin, i, side, sl, tp1, tp2, tp3, fee=FEE):
    """replay.evaluate logic on numpy arrays. Returns (pnl_gross%, pnl_net%, reason, exit_idx)."""
    d = H1[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    def leg(px): return (px/entry - 1) if direction == 1 else (1 - px/entry)
    remaining, pnl = 1.0, 0.0
    b1 = b2 = b3 = False; reason = "TIME_STOP"; ei = min(i+24, len(d["c"])-1)
    for j in range(1, 25):
        k = i+j
        if k >= len(d["c"]): break
        lo, hi = d["l"][k], d["h"][k]
        sl_hit = (lo <= sl) if direction == 1 else (hi >= sl)
        if sl_hit:
            pnl += remaining*leg(sl); remaining = 0.0; reason = "SL"; ei = k; break
        if not b1 and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            pnl += 0.40*leg(tp1); remaining -= 0.40; b1 = True; reason = "TP1"
        if b1 and not b2 and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            pnl += 0.35*leg(tp2); remaining -= 0.35; b2 = True; reason = "TP2"
        if b1 and b2 and not b3 and ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            pnl += 0.25*leg(tp3); remaining -= 0.25; b3 = True; reason = "TP3"; ei = k; break
    if remaining > 0:
        pnl += remaining*leg(float(d["c"][ei])); reason = "TIME_STOP" if reason == "TIME_STOP" else reason+"+TIME"
    gross = pnl*100
    return gross, gross - fee, reason, ei

def exit_close_hold(coin, i, side, fee=FEE):
    d = H1[coin]; entry = float(d["c"][i]); k = min(i+24, len(d["c"])-1)
    r = (float(d["c"][k])/entry - 1) if side == "LONG" else (1 - float(d["c"][k])/entry)
    gross = r*100
    return gross, gross - fee, "CLOSE24", k

def exit_race(coin, i, side, bars=24, win=1.5, lose=1.0, arr="1h", fee=FEE):
    """Race: +win% before -lose% (in fade direction). Timeout = 0R gross.
    Tie within a bar -> nearer level to the bar's open first."""
    d = H1[coin] if arr == "1h" else None
    entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    up = entry*(1+win/100) if direction == 1 else entry*(1+lose/100)
    dn = entry*(1-lose/100) if direction == 1 else entry*(1-win/100)
    for j in range(1, bars+1):
        k = i+j
        if k >= len(d["c"]): break
        o, hi, lo = d["o"][k], d["h"][k], d["l"][k]
        hit_up = hi >= up; hit_dn = lo <= dn
        if hit_up and hit_dn:
            if abs(o-up) < abs(o-dn):
                return (win if direction == 1 else -lose), None, "WIN" if direction == 1 else "LOSS", k
            return (-lose if direction == 1 else win), None, "LOSS" if direction == 1 else "WIN", k
        if hit_up:
            g = win if direction == 1 else -lose
            return g, None, "WIN" if g > 0 else "LOSS", k
        if hit_dn:
            g = -lose if direction == 1 else win
            return g, None, "WIN" if g > 0 else "LOSS", k
    k = min(i+bars, len(d["c"])-1)
    return 0.0, None, "TIMEOUT", k

def race_pnl(gross_r_pct, fee=FEE):
    return gross_r_pct - fee

# ------------------------------------------------------------- simulator
def max_pos(equity):
    if equity < 2: return 1
    return min(6, 1 + int(math.floor(math.log2(equity))))

def simulate(signals, fee=FEE):
    """signals: list of dicts with entry_ts, exit_ts, coin, side, pnl_gross%,
    reason, strength, entry_idx, kind. Returns (trades, equity_curve, summary).
    One open position per coin; size 10% of equity at entry; ladder by equity."""
    sigs = sorted(signals, key=lambda s: (s["entry_ts"], -s.get("strength", 0)))
    cash = 1.0; opens = []  # {coin, size, pnl_net%, pnl_gross%, exit_ts, exit_idx, ...}
    trades = []; skipped = 0
    # midnight snapshots for equity curve
    days = sorted(set([datetime.fromtimestamp(s["entry_ts"]/1000, UTC).date() for s in sigs] +
                      [d.date() for d in DATES]))
    eq_curve = []
    def settle(upto_ts):
        nonlocal cash
        keep = []
        for o in opens:
            if o["exit_ts"] <= upto_ts:
                cash += o["size"]*(1 + o["pnl_net"]/100)
                trades.append(o)
            else:
                keep.append(o)
        return keep
    def mtm_equity(ts):
        # equity at ts: cash + open sizes marked at the 23:00 bar before ts (1h close)
        eq = cash
        for o in opens:
            coin = o["coin"]; d = H1[coin]
            k = int(np.searchsorted(d["t"], ts - 3600*1000))
            k = min(max(k, 0), len(d["c"])-1)
            px = float(d["c"][k])
            r = (px/o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px/o["entry_px"])
            eq += o["size"]*(1 + r)
        return eq
    day_iter = iter([d for d in DATES if d >= START] +
                    [datetime(2026,11,25,tzinfo=UTC), datetime(2026,11,26,tzinfo=UTC)])
    cur_day = next(day_iter, None)
    for s in sigs:
        # snapshot end-of-day (23:00 UTC) before this signal: all positions
        # entered on/before that day have exited by then (max hold 24h),
        # so daily equity = settled cash — no MTM approximation needed.
        while cur_day is not None and ms(cur_day) <= s["entry_ts"]:
            opens[:] = settle(ms(cur_day) + 23*3600*1000)
            eq_curve.append((cur_day.isoformat(),
                             cash + sum(o["size"] for o in opens)))
            cur_day = next(day_iter, None)
        opens[:] = settle(s["entry_ts"])
        equity = cash + sum(o["size"] for o in opens)
        if len(opens) >= max_pos(equity) or any(o["coin"] == s["coin"] for o in opens):
            skipped += 1; continue
        size = 0.10 * equity
        o = dict(s); o["size"] = size
        o["pnl_net"] = o["pnl_gross"] - fee
        opens.append(o)
        cash -= size  # notional leaves liquid cash; returns at close
    # final settle
    while cur_day is not None:
        opens[:] = settle(ms(cur_day) + 23*3600*1000)
        eq_curve.append((cur_day.isoformat(),
                         cash + sum(o["size"] for o in opens)))
        cur_day = next(day_iter, None)
    for o in opens:
        # exits past data end: mark to market at the last 1h close
        d = H1[o["coin"]]; px = float(d["c"][-1])
        r = (px/o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px/o["entry_px"])
        o = dict(o); o["pnl_gross"] = r*100; o["pnl_net"] = r*100 - fee
        o["reason"] = (o.get("reason", "") or "") + "+TRUNCATED"
        cash += o["size"]*(1 + o["pnl_net"]/100)
        trades.append(o)
    # dedupe equity curve by date (keep last)
    seen = {}
    for dt, eq in eq_curve: seen[dt] = eq
    curve = sorted(seen.items())
    eqs = np.array([e for _, e in curve]) if curve else np.array([1.0])
    peak = np.maximum.accumulate(eqs)
    dd = np.max((peak - eqs)/peak)*100 if len(eqs) else 0.0
    wins = sum(1 for t in trades if t["pnl_net"] > 0)
    gross_final = None
    # gross capital: rerun with fee 0 on same trades (same fills, sizes differ
    # because compounding differs — approximate by replaying with pnl_gross)
    cash_g = 1.0; opens_g = []
    # simple replay: same order, same sizes as fractions of running equity
    # (recompute sizes with gross pnls)
    sigs2 = sorted(signals, key=lambda s: (s["entry_ts"], -s.get("strength", 0)))
    # reuse simulate() recursively with fee=0 by swapping pnl: emulate via flag
    return trades, curve, {"n": len(trades), "wins": wins,
        "win_rate": wins/len(trades) if trades else 0.0, "max_dd_pct": float(dd),
        "skipped": skipped, "final_net": float(cash),
        "equity_curve": curve}

def simulate_gross(signals):
    """Same fills as simulate() but with fee=0 (sizes recomputed on gross equity)."""
    sigs = sorted(signals, key=lambda s: (s["entry_ts"], -s.get("strength", 0)))
    cash = 1.0; opens = []
    for s in sigs:
        keep = []
        for o in opens:
            if o["exit_ts"] <= s["entry_ts"]:
                cash += o["size"]*(1 + o["pnl_gross"]/100)
            else:
                keep.append(o)
        opens = keep
        equity = cash + sum(o["size"] for o in opens)
        if len(opens) >= max_pos(equity) or any(o["coin"] == s["coin"] for o in opens):
            continue
        o = dict(s); o["size"] = 0.10*equity; o["pnl_net"] = o["pnl_gross"]
        opens.append(o)
        cash -= o["size"]
    for o in opens:
        cash += o["size"]*(1 + o["pnl_gross"]/100)
    return float(cash)

def save_trades(sid, trades):
    path = os.path.join(OUT, f"trades_{sid}.csv")
    with open(path, "w") as fh:
        fh.write("coin,entry_date,entry_px,side,kind,reason,exit_date,pnl_gross_pct,pnl_net_pct,size_usd\n")
        for t in trades:
            fh.write(f"{t['coin']},{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['entry_px']:.8g},{t['side']},{t.get('kind','')},{t.get('reason','')},"
                     f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d},"
                     f"{t['pnl_gross']:.4f},{t['pnl_net']:.4f},{t['size']:.6f}\n")
    return path

if __name__ == "__main__":
    print("engine loaded OK; run stages via bakeoff_run.py", flush=True)
