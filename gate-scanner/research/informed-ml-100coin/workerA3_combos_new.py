#!/usr/bin/env python3
"""Worker A3 — combinations + new signals, informed ML re-run, 100 coins.
Rules/hypotheses fixed in workerA3_combos_new.md BEFORE this script ran.
Data: Binance 4h klines in ~/workspace/gate-scanner/research/data/.
Loader: timestamps /1000 when >=1e14, sorted, deduped on open_time.
Fees 0.15% RT. Chronological only. n>=100 to report a pooled rate.
Parts: (1) cell diagnostics for filters, (2) shared trade engine for C0/Ca/Cb/Cc/Ce
+ uncapped diagnostic + Cd satellite, (3) new signals N-a..N-e (N-d funding read
from funding100/ + Phase 8 files), (4) CoinGecko categories for N-b.
"""
import os, json, zipfile, glob, io, math, time, subprocess, urllib.request
from datetime import datetime, timezone, timedelta
from statistics import NormalDist
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUTDIR = os.path.expanduser("~/workspace/gate-scanner/research/informed-ml-100coin")
PH8 = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")
FUND100 = os.path.join(OUTDIR, "funding100")

COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER",
"WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN",
"DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF",
"BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL",
"1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT",
"CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]
OLD24 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP",
"STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
WIN_START = int(datetime(2024,9,1,tzinfo=timezone.utc).timestamp()*1000)
WIN_END = int(datetime(2026,11,26,tzinfo=timezone.utc).timestamp()*1000)
BAR_MS = 4*3600*1000
FEE_HALF = 0.00075
ND = NormalDist()

# ---------------- loader ----------------
def load_4h(coin):
    d = os.path.join(DATA, f"{coin.lower()}_klines4h")
    zips = sorted(glob.glob(os.path.join(d, "*.zip")))
    ts, cl, qv, tb = [], [], [], []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if not name.endswith(".csv"):
                    continue
                raw = zf.read(name).decode()
                arr = np.loadtxt(io.StringIO(raw), delimiter=",", dtype=np.float64,
                                 usecols=(0,4,7,10))
                if arr.ndim == 1:
                    arr = arr.reshape(1, -1)
                t = arr[:,0]
                t = np.where(t >= 1e14, t/1000.0, t)
                ts.append(t.astype(np.int64)); cl.append(arr[:,1].astype(np.float32))
                qv.append(arr[:,2].astype(np.float32)); tb.append(arr[:,3].astype(np.float32))
    if not ts:
        return None
    ts = np.concatenate(ts); cl = np.concatenate(cl); qv = np.concatenate(qv); tb = np.concatenate(tb)
    order = np.argsort(ts, kind="stable")
    ts, cl, qv, tb = ts[order], cl[order], qv[order], tb[order]
    _, uniq = np.unique(ts, return_index=True)
    uniq = np.sort(uniq)
    ts, cl, qv, tb = ts[uniq], cl[uniq], qv[uniq], tb[uniq]
    m = (ts >= WIN_START) & (ts < WIN_END)
    return ts[m], cl[m], qv[m], tb[m]

print("loading 4h ...", flush=True)
S = {}   # coin -> dict of arrays
for i, c in enumerate(COINS):
    s = load_4h(c)
    assert s is not None, c
    ts, cl, qv, tb = s
    close = pd.Series(cl.astype(np.float64))
    bar_ret = close.pct_change().values  # bar_ret[t] = close[t]/close[t-1]-1
    r4 = np.full(len(cl), np.nan); r4[:-4] = cl[4:]/cl[:-4]-1
    r1 = np.full(len(cl), np.nan); r1[:-1] = cl[1:]/cl[:-1]-1
    qvol = pd.Series(qv.astype(np.float64))
    med_qv = qvol.rolling(180, min_periods=180).median().values  # trailing 30d median
    vol_spike = qv >= 2.0*med_qv
    # rolling 20-bar std of bar returns (excl current bar): std over t-20..t-1
    br = pd.Series(np.where(np.isnan(bar_ret), 0.0, bar_ret))
    std20 = br.rolling(20, min_periods=20).std().shift(1).values
    med_std = pd.Series(std20).rolling(180, min_periods=180).median().values
    highvol = std20 > med_std
    buy_share = np.where(qv > 0, tb/np.maximum(qv, 1e-12), np.nan)
    S[c] = dict(ts=ts, close=cl.astype(np.float64), qv=qv, tb=tb, bar_ret=bar_ret,
                r1=r1, r4=r4, vol_spike=vol_spike, highvol=highvol,
                buy_share=buy_share, med_qv=med_qv)
    if (i+1) % 25 == 0:
        print(f"  loaded {i+1}/100", flush=True)
first_bar = {c: datetime.fromtimestamp(int(S[c]['ts'][0])/1000, tz=timezone.utc).strftime("%Y-%m-%d")
             for c in COINS}
n_bars = {c: len(S[c]['ts']) for c in COINS}
print("total 4h bars:", sum(n_bars.values()), flush=True)

# ---------------- helpers ----------------
def cell(mask_r4):
    """mask_r4: boolean array over concatenated (r4, valid) — here per-coin lists."""
    vals = [v for v in mask_r4 if not np.isnan(v)]
    n = len(vals)
    if n == 0:
        return {"n": 0, "p_up4": None, "mean_r4": None, "p_up1": None, "mean_r1": None}
    a = np.array(vals)
    return {"n": n, "p_up4": round(float((a > 0).mean()), 4), "mean_r4": round(float(a.mean()), 5)}

def pooled_cell(mask_fn):
    """mask_fn(coin, d) -> bool mask over bars (valid where r4 defined). Returns pooled stats."""
    r4s, r1s = [], []
    for c in COINS:
        d = S[c]; m = mask_fn(c, d)
        m = m & ~np.isnan(d['r4'])
        r4s.append(d['r4'][m])
        m1 = m & ~np.isnan(d['r1'])
        r1s.append(d['r1'][m1])
    r4 = np.concatenate(r4s) if r4s else np.array([])
    r1 = np.concatenate(r1s) if r1s else np.array([])
    out = {"n": int(len(r4))}
    out["p_up4"] = round(float((r4 > 0).mean()), 4) if len(r4) else None
    out["mean_r4"] = round(float(r4.mean()), 5) if len(r4) else None
    out["mean_net_r4"] = round(float(r4.mean()) - 0.0015, 5) if len(r4) else None
    out["p_up1"] = round(float((r1 > 0).mean()), 4) if len(r1) else None
    return out

def base_rates():
    r4s, r1s = [], []
    for c in COINS:
        d = S[c]
        r4s.append(d['r4'][~np.isnan(d['r4'])]); r1s.append(d['r1'][~np.isnan(d['r1'])])
    r4 = np.concatenate(r4s); r1 = np.concatenate(r1s)
    return {"n4": int(len(r4)), "p_up4": round(float((r4 > 0).mean()), 4),
            "mean_r4": round(float(r4.mean()), 5),
            "n1": int(len(r1)), "p_up1": round(float((r1 > 0).mean()), 4)}

BASE = base_rates()
print("BASE 4h:", BASE, flush=True)

# crash mask helper
def crash_mask(d, thr=0.10):
    m = np.zeros(len(d['close']), dtype=bool)
    m[1:] = d['bar_ret'][1:] <= -thr
    return m

# ---------------- §2 diagnostics: filter cells ----------------
diag = {}
diag["bounce_all"] = pooled_cell(lambda c, d: crash_mask(d))
diag["bounce_highvol"] = pooled_cell(lambda c, d: crash_mask(d) & d['highvol'])
diag["bounce_lowvol_regime"] = pooled_cell(lambda c, d: crash_mask(d) & ~d['highvol'])
diag["bounce_volspike"] = pooled_cell(lambda c, d: crash_mask(d) & d['vol_spike'])
diag["bounce_novolspike"] = pooled_cell(lambda c, d: crash_mask(d) & ~d['vol_spike'])
diag["bounce_triple"] = pooled_cell(lambda c, d: crash_mask(d) & d['vol_spike'] & (d['buy_share'] <= 0.40))
diag["bounce_volspike_only"] = pooled_cell(lambda c, d: crash_mask(d) & d['vol_spike'] & (d['buy_share'] > 0.40))
diag["bounce_drop_ge15"] = pooled_cell(lambda c, d: crash_mask(d, 0.15))
diag["bounce_drop_10_15"] = pooled_cell(lambda c, d: crash_mask(d) & (d['bar_ret'] > -0.15))
diag["bounce_buy_share_le40"] = pooled_cell(lambda c, d: crash_mask(d) & (d['buy_share'] <= 0.40))
diag["bounce_buy_share_gt40"] = pooled_cell(lambda c, d: crash_mask(d) & (d['buy_share'] > 0.40))
# fade cell (4h analogue): |bar|>=2% + vol spike, direction = against bar; next-4 signed return in trade direction
def fade_cell():
    vals = []
    for c in COINS:
        d = S[c]
        m = d['vol_spike'] & (np.abs(np.where(np.isnan(d['bar_ret']), 0, d['bar_ret'])) >= 0.02) & ~np.isnan(d['r4'])
        # trade direction: long if bar down, short if bar up -> signed ret = -sign(bar_ret)*r4
        sgn = np.sign(d['bar_ret'][m])
        vals.append(-sgn * d['r4'][m])
    a = np.concatenate(vals)
    return {"n": int(len(a)), "p_win_signed": round(float((a > 0).mean()), 4),
            "mean_signed_r4": round(float(a.mean()), 5),
            "mean_net_signed_r4": round(float(a.mean()) - 0.0015, 5)}
diag["fade_4h_volspike"] = fade_cell()
# fade split by direction
def fade_cell_dir(down=True):
    vals = []
    for c in COINS:
        d = S[c]
        br = np.where(np.isnan(d['bar_ret']), 0, d['bar_ret'])
        m = d['vol_spike'] & (np.abs(br) >= 0.02) & ~np.isnan(d['r4'])
        m &= (br < 0) if down else (br > 0)
        sgn = np.sign(d['bar_ret'][m])
        vals.append(-sgn * d['r4'][m])
    a = np.concatenate(vals)
    return {"n": int(len(a)), "p_win_signed": round(float((a > 0).mean()), 4) if len(a) else None,
            "mean_signed_r4": round(float(a.mean()), 5) if len(a) else None}
diag["fade_4h_long_sleeve"] = fade_cell_dir(True)
diag["fade_4h_short_sleeve"] = fade_cell_dir(False)
print("DIAG:", json.dumps(diag, indent=1), flush=True)

# ---------------- shared trade engine ----------------
# global timeline: sorted unique open times
all_ts = sorted(set().union(*[set(S[c]['ts'].tolist()) for c in COINS]))
ts_index = {t: i for i, t in enumerate(all_ts)}
# per coin: dict open_time -> bar idx
pos_of = {}
for c in COINS:
    pos_of[c] = {int(t): i for i, t in enumerate(S[c]['ts'])}
# signal dicts per coin: open_time -> (drop, bar_ret)
bounce_sig, fade_sig = {}, {}
for c in COINS:
    d = S[c]
    bs, fs = {}, {}
    for i in range(1, len(d['ts'])):
        t = int(d['ts'][i])
        if d['bar_ret'][i] <= -0.10:
            bs[t] = (i, float(d['bar_ret'][i]))
        br = d['bar_ret'][i]
        if d['vol_spike'][i] and abs(br) >= 0.02:
            fs[t] = (i, float(br))
    bounce_sig[c] = bs; fade_sig[c] = fs

def run_engine(name, start_capital, signal_fn, max_conc=5, kill_level=8.0, sizing=0.02):
    """signal_fn(coin, open_time, d, i) -> (kind, direction) or None.
    kind in {'bounce','fade'}; direction +1 long / -1 short.
    Returns dict with final capital, max DD, trades, win rate, daily curve, DSR."""
    cash = float(start_capital)
    positions = {}  # coin -> dict(entry_idx, exit_t, units, notional, direction, entry_price, kind)
    latest = {c: S[c]['close'][0] for c in COINS}
    trades = []
    stopped = False
    kill_time = None
    equity_snap = []  # (open_time_ms, equity)
    n_signals = 0
    for t in all_ts:
        # update latest closes
        for c in COINS:
            idx = pos_of[c].get(t)
            if idx is not None:
                latest[c] = S[c]['close'][idx]
        # exits due. Cash flows (symmetric fee model, cf. B1 long leg):
        # long: entry cash -= notional, units = notional*(1-fee)/entry; exit cash += units*px*(1-fee).
        # short: entry cash += notional*(1-fee) (sale net of entry fee), units = notional/entry;
        #        exit cash -= units*px*(1+fee) (buyback + exit fee).
        # net_return (short) = (1-fee) - (px/entry)*(1+fee); at px=entry that is -2*fee. Correct.
        due = [c for c, p in positions.items() if p['exit_t'] == t]
        for c in due:
            p = positions.pop(c)
            px = latest[c]
            if p['direction'] == 1:
                proceeds = p['units'] * px * (1 - FEE_HALF)
                cash += proceeds
                net_ret = proceeds / p['notional'] - 1.0
            else:
                cash -= p['units'] * px * (1 + FEE_HALF)
                net_ret = (1 - FEE_HALF) - (px / p['entry_price']) * (1 + FEE_HALF)
                proceeds = p['notional'] * (1 + net_ret)
            trades.append({"coin": c, "kind": p['kind'], "dir": p['direction'],
                           "entry_t": p['entry_t'], "exit_t": t,
                           "entry_price": p['entry_price'], "exit_price": px,
                           "notional": p['notional'], "proceeds": proceeds,
                           "net_return": net_ret})
        # entries
        if not stopped:
            cands = []  # (priority, rank_key, coin, kind, direction, idx)
            for c in COINS:
                idx = pos_of[c].get(t)
                if idx is None or idx < 1:
                    continue
                got = signal_fn(c, t, S[c], idx)
                if got is None:
                    continue
                n_signals += 1
                if c in positions:
                    continue
                kind, direction, rank = got
                cands.append((0 if kind == 'bounce' else 1, rank, c, kind, direction, idx))
            slots = max_conc - len(positions)
            if slots > 0 and cands:
                cands.sort(key=lambda x: (x[0], x[1], x[2]))
                taken = cands[:slots]
                eq = cash
                for cc, p in positions.items():
                    eq += p['units'] * latest[cc] if p['direction'] == 1 else -p['units'] * latest[cc]
                for _, _, c, kind, direction, idx in taken:
                    entry_px = latest[c]
                    notional = sizing * eq
                    units = notional * (1 - FEE_HALF) / entry_px if direction == 1 else notional / entry_px
                    exit_idx = idx + 4
                    exit_t = int(S[c]['ts'][exit_idx]) if exit_idx < len(S[c]['ts']) else int(S[c]['ts'][-1])
                    positions[c] = {"entry_idx": idx, "entry_t": t, "exit_t": exit_t,
                                    "units": units, "notional": notional, "direction": direction,
                                    "entry_price": entry_px, "kind": kind}
                    if direction == 1:
                        cash -= notional
                    else:
                        cash += notional * (1 - FEE_HALF)
        # mark-to-market equity: cash + long units*px - short units*px (exit fee ignored in MTM, as B1)
        eq = cash
        for cc, p in positions.items():
            eq += p['units'] * latest[cc] if p['direction'] == 1 else -p['units'] * latest[cc]
        equity_snap.append((t, eq))
        if not stopped and eq < kill_level:
            stopped = True
            kill_time = t
            for c, p in list(positions.items()):
                px = latest[c]
                if p['direction'] == 1:
                    proceeds = p['units'] * px * (1 - FEE_HALF)
                    cash += proceeds
                    net_ret = proceeds / p['notional'] - 1.0
                else:
                    cash -= p['units'] * px * (1 + FEE_HALF)
                    net_ret = (1 - FEE_HALF) - (px / p['entry_price']) * (1 + FEE_HALF)
                    proceeds = p['notional'] * (1 + net_ret)
                trades.append({"coin": c, "kind": p['kind'], "dir": p['direction'],
                               "entry_t": p['entry_t'], "exit_t": t, "entry_price": p['entry_price'],
                               "exit_price": px, "notional": p['notional'], "proceeds": proceeds,
                               "net_return": net_ret, "forced": True})
                del positions[c]
            equity_snap[-1] = (t, cash)
    # liquidate remaining at window end
    for c, p in list(positions.items()):
        px = latest[c]
        if p['direction'] == 1:
            proceeds = p['units'] * px * (1 - FEE_HALF)
            cash += proceeds
            net_ret = proceeds / p['notional'] - 1.0
        else:
            cash -= p['units'] * px * (1 + FEE_HALF)
            net_ret = (1 - FEE_HALF) - (px / p['entry_price']) * (1 + FEE_HALF)
            proceeds = p['notional'] * (1 + net_ret)
        trades.append({"coin": c, "kind": p['kind'], "dir": p['direction'],
                       "entry_t": p['entry_t'], "exit_t": all_ts[-1], "entry_price": p['entry_price'],
                       "exit_price": px, "notional": p['notional'], "proceeds": proceeds,
                       "net_return": net_ret, "forced": True})
        del positions[c]
    final = cash
    # daily curve
    curve = {}
    for t, eq in equity_snap:
        d = datetime.fromtimestamp(t/1000, tz=timezone.utc).strftime("%Y-%m-%d")
        curve[d] = eq
    curve[datetime.fromtimestamp(all_ts[-1]/1000, tz=timezone.utc).strftime("%Y-%m-%d")] = final
    days = sorted(curve.items())
    eqs = np.array([e for _, e in days], dtype=float)
    peak = -np.inf; mdd = 0.0; pk_d = tr_d = None
    for (d, e) in days:
        if e > peak:
            peak = e; pk_d = d
        dd = e/peak - 1
        if dd < mdd:
            mdd = dd; tr_d = d
    # DSR from daily returns
    rets = np.diff(eqs)/eqs[:-1]
    rets = rets[np.isfinite(rets)]
    dsr, sharpe_ann = None, None
    if len(rets) > 30 and rets.std(ddof=1) > 0:
        mu, sd = rets.mean(), rets.std(ddof=1)
        sr = mu/sd
        sharpe_ann = sr*math.sqrt(365)
        m3 = ((rets-mu)**3).mean()/sd**3
        m4 = ((rets-mu)**4).mean()/sd**4  # raw kurtosis
        exk = m4 - 3
        T = len(rets)
        var_sr = (1 - m3*sr + (exk)/4 * sr**2)/(T-1)
        var_sr = max(var_sr, 1e-12)
        K = 7
        g = 0.5772156649
        z = (1-g)*ND.inv_cdf(1-1/K) + g*ND.inv_cdf(1-1/(K*math.e))
        sr0 = math.sqrt(var_sr)*z
        dsr = ND.cdf((sr - sr0)/math.sqrt(var_sr))
    tr = [x for x in trades]
    rets_t = [x['net_return'] for x in tr]
    out = {"strategy": name, "start": start_capital, "final": round(final, 4),
           "return_pct": round((final/start_capital-1)*100, 2),
           "max_dd_pct": round(mdd*100, 2), "max_dd_peak": pk_d, "max_dd_trough": tr_d,
           "trades": len(tr),
           "win_rate": round(float(np.mean([r > 0 for r in rets_t])), 4) if rets_t else None,
           "mean_net_per_trade": round(float(np.mean(rets_t)), 5) if rets_t else None,
           "worst_trade": round(float(np.min(rets_t)), 4) if rets_t else None,
           "best_trade": round(float(np.max(rets_t)), 4) if rets_t else None,
           "n_signals_seen": n_signals,
           "kill_switch": stopped,
           "kill_time": datetime.fromtimestamp(kill_time/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if kill_time else None,
           "sharpe_ann_daily": round(float(sharpe_ann), 3) if sharpe_ann is not None else None,
           "dsr": round(float(dsr), 4) if dsr is not None else None,
           "daily_curve": [[d, round(float(e), 4)] for d, e in days]}
    return out

# signal functions (fixed rules)
def sig_bounce(c, t, d, i):
    s = bounce_sig[c].get(t)
    if s is None:
        return None
    return ('bounce', 1, s[1])  # rank: largest drop first (most negative)
def sig_bounce_highvol(c, t, d, i):
    s = bounce_sig[c].get(t)
    if s is None or not d['highvol'][i]:
        return None
    return ('bounce', 1, s[1])
def sig_bounce_volspike(c, t, d, i):
    s = bounce_sig[c].get(t)
    if s is None or not d['vol_spike'][i]:
        return None
    return ('bounce', 1, s[1])
def sig_bounce_triple(c, t, d, i):
    s = bounce_sig[c].get(t)
    if s is None or not d['vol_spike'][i]:
        return None
    bs = d['buy_share'][i]
    if np.isnan(bs) or bs > 0.40:
        return None
    return ('bounce', 1, s[1])
def sig_fade(c, t, d, i):
    s = fade_sig[c].get(t)
    if s is None:
        return None
    direction = 1 if s[1] < 0 else -1
    return ('fade', direction, -abs(s[1]))
def sig_portfolio(c, t, d, i):
    b = sig_bounce(c, t, d, i)
    if b is not None:
        return b
    return sig_fade(c, t, d, i)

print("running engines ...", flush=True)
res = {}
res["C0_bounce"] = run_engine("C0 bounce alone (S1 replica)", 10.0, sig_bounce, max_conc=5, kill_level=8.0)
print("C0_bounce:", res["C0_bounce"]["final"], res["C0_bounce"]["trades"], flush=True)
res["C0_fade"] = run_engine("C0 fade alone (4h vol-spike fade)", 10.0, sig_fade, max_conc=5, kill_level=8.0)
print("C0_fade:", res["C0_fade"]["final"], res["C0_fade"]["trades"], flush=True)
res["Ca_bounce_highvol"] = run_engine("Ca bounce + high-vol regime", 10.0, sig_bounce_highvol, max_conc=5, kill_level=8.0)
print("Ca:", res["Ca_bounce_highvol"]["final"], res["Ca_bounce_highvol"]["trades"], flush=True)
res["Cb_bounce_volspike"] = run_engine("Cb bounce + volume-spike agreement", 10.0, sig_bounce_volspike, max_conc=5, kill_level=8.0)
print("Cb:", res["Cb_bounce_volspike"]["final"], res["Cb_bounce_volspike"]["trades"], flush=True)
res["Cc_portfolio"] = run_engine("Cc bounce + fade portfolio", 10.0, sig_portfolio, max_conc=5, kill_level=8.0)
print("Cc:", res["Cc_portfolio"]["final"], res["Cc_portfolio"]["trades"], flush=True)
res["Ce_triple"] = run_engine("Ce bounce + vol spike + whale fade", 10.0, sig_bounce_triple, max_conc=5, kill_level=8.0)
print("Ce:", res["Ce_triple"]["final"], res["Ce_triple"]["trades"], flush=True)
res["C0_bounce_uncapped"] = run_engine("DIAG bounce uncapped (max 50)", 10.0, sig_bounce, max_conc=50, kill_level=8.0)
print("uncapped:", res["C0_bounce_uncapped"]["final"], res["C0_bounce_uncapped"]["trades"], flush=True)
res["Cd_satellite_2"] = run_engine("Cd satellite: bounce on $2", 2.0, sig_bounce, max_conc=5, kill_level=1.60)
print("satellite:", res["Cd_satellite_2"]["final"], res["Cd_satellite_2"]["trades"], flush=True)

# trade-type split for Cc
# (recompute from engine? trades not returned; store counts via n_signals only — skip)

# ---------------- N-a cross-coin ----------------
print("N-a ...", flush=True)
btc = S["BTC"]
btc_events = []
for i in range(1, len(btc['ts'])):
    if btc['bar_ret'][i] <= -0.10 and not np.isnan(btc['r4'][i]):
        btc_events.append((int(btc['ts'][i]), i))
btc_events5 = []
for i in range(1, len(btc['ts'])):
    if btc['bar_ret'][i] <= -0.05 and not np.isnan(btc['r4'][i]):
        btc_events5.append((int(btc['ts'][i]), i))
def alt_after_btc(events):
    vals = []
    for (t, bi) in events:
        for c in COINS:
            if c == "BTC":
                continue
            idx = pos_of[c].get(t)
            if idx is None:
                continue
            r4 = S[c]['r4'][idx]
            if not np.isnan(r4):
                vals.append(r4)
    a = np.array(vals)
    return {"n_events": len(events), "n_alt_obs": int(len(a)),
            "p_up4": round(float((a > 0).mean()), 4) if len(a) else None,
            "mean_r4": round(float(a.mean()), 5) if len(a) else None}
na = {}
na["btc_crash_ge10_alt_next4"] = alt_after_btc(btc_events)
na["btc_crash_ge5_alt_next4"] = alt_after_btc(btc_events5)
# BTC own bounce
own = [btc['r4'][i] for (_, i) in btc_events]
na["btc_crash_ge10_btc_own_next4"] = {"n": len(own), "p_up4": round(float((np.array(own) > 0).mean()), 4),
                                       "mean_r4": round(float(np.mean(own)), 5)}
# reverse: any alt crash -> BTC next4
rev = []
for c in COINS:
    if c == "BTC":
        continue
    d = S[c]
    for i in range(1, len(d['ts'])):
        if d['bar_ret'][i] <= -0.10:
            bi = pos_of["BTC"].get(int(d['ts'][i]))
            if bi is not None and not np.isnan(btc['r4'][bi]):
                rev.append(btc['r4'][bi])
na["alt_crash_ge10_btc_next4"] = {"n": len(rev), "p_up4": round(float((np.array(rev) > 0).mean()), 4) if rev else None,
                                   "mean_r4": round(float(np.mean(rev)), 5) if rev else None}
# alt own-crash bounce (pooled, from diag)
na["alt_own_crash_ge10_next4"] = diag["bounce_all"]
print("N-a:", json.dumps(na, indent=1), flush=True)

# ---------------- N-e breadth ----------------
print("N-e ...", flush=True)
breadth = {}
for c in COINS:
    d = S[c]
    for i in range(1, len(d['ts'])):
        if d['bar_ret'][i] <= -0.10:
            t = int(d['ts'][i])
            breadth[t] = breadth.get(t, 0) + 1
ne = {}
for label, lo, hi in [("breadth_1", 1, 1), ("breadth_2_4", 2, 4), ("breadth_5_9", 5, 9), ("breadth_ge10", 10, 10**9)]:
    vals = []
    for c in COINS:
        d = S[c]
        for i in range(1, len(d['ts'])):
            if d['bar_ret'][i] <= -0.10 and not np.isnan(d['r4'][i]):
                b = breadth.get(int(d['ts'][i]), 0)
                if lo <= b <= hi:
                    vals.append(d['r4'][i])
    a = np.array(vals)
    ne[label] = {"n": int(len(a)), "n_events_bars": None,
                 "p_up4": round(float((a > 0).mean()), 4) if len(a) else None,
                 "mean_r4": round(float(a.mean()), 5) if len(a) else None}
# count distinct bars per bucket
from collections import Counter
bc = Counter(breadth.values())
ne["breadth_distribution_bars"] = {str(k): int(v) for k, v in sorted(bc.items())}
ne["max_breadth"] = max(breadth.values())
print("N-e:", json.dumps(ne, indent=1), flush=True)

# ---------------- N-c listing age ----------------
print("N-c ...", flush=True)
NEW = [c for c in COINS if S[c]['ts'][0] > WIN_START]
nc = {"new_coins": {c: first_bar[c] for c in NEW}, "n_new_coins": len(NEW)}
def age_stats(coins, days, which):
    vals_r4, absret, r4s = [], [], []
    for c in coins:
        d = S[c]
        t0 = d['ts'][0]
        cut = t0 + days*86400*1000
        if which == "first":
            m = (d['ts'] < cut)
        else:
            m = (d['ts'] >= cut)
        br = d['bar_ret'][m]
        absret.append(np.abs(br[~np.isnan(br)]))
        mm = m & crash_mask(d) & ~np.isnan(d['r4'])
        r4s.append(d['r4'][mm])
    a = np.concatenate(absret) if absret else np.array([])
    r = np.concatenate(r4s) if r4s else np.array([])
    return {"n_bars": int(len(a)), "mean_abs_bar_ret_pct": round(float(a.mean())*100, 3) if len(a) else None,
            "bounce_n": int(len(r)), "bounce_p_up4": round(float((r > 0).mean()), 4) if len(r) else None,
            "bounce_mean_r4": round(float(r.mean()), 5) if len(r) else None}
nc["new_first90d"] = age_stats(NEW, 90, "first")
nc["new_after90d"] = age_stats(NEW, 90, "after")
# control: old coins over the same calendar windows as new coins' first 90d
def old_control():
    absret, r4s = [], []
    for c in NEW:
        t0 = int(S[c]['ts'][0]); cut = t0 + 90*86400*1000
        for oc in COINS:
            if oc in NEW:
                continue
            d = S[oc]
            m = (d['ts'] >= t0) & (d['ts'] < cut)
            br = d['bar_ret'][m]
            absret.append(np.abs(br[~np.isnan(br)]))
            mm = m & crash_mask(d) & ~np.isnan(d['r4'])
            r4s.append(d['r4'][mm])
    a = np.concatenate(absret); r = np.concatenate(r4s)
    return {"n_bars": int(len(a)), "mean_abs_bar_ret_pct": round(float(a.mean())*100, 3),
            "bounce_n": int(len(r)), "bounce_p_up4": round(float((r > 0).mean()), 4) if len(r) else None,
            "bounce_mean_r4": round(float(r.mean()), 5) if len(r) else None}
nc["old_same_calendar_windows"] = old_control()
print("N-c:", json.dumps(nc, indent=1)[:2000], flush=True)

# ---------------- N-b categories (CoinGecko) ----------------
print("N-b categories ...", flush=True)
CG_OVERRIDES = {"1INCH": "1inch", "1MBABYDOGE": "1mbabydoge", "2Z": "2z",
                "BANANAS31": "banana-for-scale", "BROCCOLI714": "broccoli-714",
                "S": "sonic-3", "POL": "polygon-ecosystem-token", "W": "wormhole",
                "NIGHT": "midnight", "KITE": "kite", "AWE": "awe-network",
                "ASTER": "aster-2", "WLFI": "world-liberty-financial",
                "PUMP": "pump-fun", "TRUMP": "official-trump", "PENGU": "pudgy-penguins",
                "MUBARAK": "mubarak", "GPS": "goplus-security", "SYN": "synapse-2",
                "SUN": "sun-token", "ETHFI": "ether-fi", "HYPE": "hyperliquid",
                "JST": "just", "ENA": "ethena", "EIGEN": "eigenlayer",
                "DUSK": "dusk", "PORTAL": "portal", "MORPHO": "morpho", "SKY": "sky",
                "ONDO": "ondo-finance", "HAEDAL": "haedal-protocol", "KMNO": "kamino",
                "PYTH": "pyth-network", "RSR": "reserve-rights-token",
                "AERO": "aerodrome-finance", "ICP": "internet-computer",
                "ALGO": "algorand", "NEO": "neo", "DODO": "dodo", "GNO": "gnosis",
                "DCR": "decred", "CAKE": "pancakeswap-token", "RIF": "rif",
                "GMX": "gmx", "ATM": "atletico-madrid", "VET": "vechain",
                "FLOKI": "floki", "BONK": "bonk", "ZK": "zksync", "VIRTUAL": "virtual-protocol",
                "PNUT": "peanut-the-squirrel", "LPT": "livepeer", "BAT": "basic-attention-token",
                "TWT": "trust-wallet-token", "MANA": "decentraland", "COMP": "compound-governance-token",
                "ZRX": "0x", "SFP": "safepal", "GRT": "the-graph", "ENJ": "enjincoin",
                "SUSHI": "sushi", "HOT": "holotoken", "CRV": "curve-dao-token",
                "CHZ": "chiliz", "SNX": "synthetix-network-token", "XVS": "venus",
                "ENS": "ethereum-name-service", "JUP": "jupiter-exchange-solana",
                "DASH": "dash", "WIN": "winklink", "LUNC": "terra-luna-classic",
                "ZEC": "zcash", "SUI": "sui", "TRX": "tron", "WLD": "worldcoin",
                "SHIB": "shiba-inu", "FET": "fetch-ai", "AXS": "axie-infinity",
                "SAND": "the-sandbox", "IMX": "immutable-x", "ARB": "arbitrum",
                "OP": "optimism", "STRK": "starknet", "PENDLE": "pendle",
                "QNT": "quant-network", "POLYX": "polymesh", "FIL": "filecoin",
                "AR": "arweave", "THETA": "theta-token", "UNI": "uniswap",
                "AAVE": "aave", "INJ": "injective-protocol", "TAO": "bittensor",
                "RENDER": "render-token", "LINK": "chainlink", "SOL": "solana",
                "BNB": "binancecoin", "ETH": "ethereum", "BTC": "bitcoin", "PEPE": "pepe"}
MANUAL_BUCKET = {"TRUMP": "Meme", "BROCCOLI714": "Meme", "1MBABYDOGE": "Meme",
                 "BANANAS31": "Meme", "MUBARAK": "Meme", "PNUT": "Meme", "PENGU": "Meme",
                 "W": "Other", "NIGHT": "Other", "KITE": "AI"}

def cg_get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(65)
                continue
            raise
        except Exception:
            time.sleep(2)
    return None

def bucket_of(cats):
    if not cats:
        return "Other"
    low = [c.lower() for c in cats]
    if any("meme" in c for c in low):
        return "Meme"
    if any(("gaming" in c) or ("gamefi" in c) or ("play to earn" in c) for c in low):
        return "Gaming"
    if any(("artificial intelligence" in c) or ("ai agent" in c) for c in low):
        return "AI"
    if any(("decentralized finance" in c) or (c == "defi") for c in low):
        return "DeFi"
    if any(("layer 1" in c) or ("smart contract platform" in c) for c in low):
        return "Layer-1"
    return "Other"

cat_map = {}
try:
    cg_list = cg_get("https://api.coingecko.com/api/v3/coins/list")
    sym2ids = {}
    if cg_list:
        for e in cg_list:
            sym2ids.setdefault(e["symbol"].lower(), []).append(e["id"])
    for coin in COINS:
        cid = CG_OVERRIDES.get(coin)
        if cid is None:
            ids = sym2ids.get(coin.lower(), [])
            cid = ids[0] if len(ids) == 1 else (ids[0] if ids else None)
        if cid is None:
            cat_map[coin] = {"id": None, "categories": [], "bucket": MANUAL_BUCKET.get(coin, "Other"),
                             "source": "manual-fallback-no-id"}
            continue
        data = cg_get(f"https://api.coingecko.com/api/v3/coins/{cid}?localization=false&tickers=false"
                      f"&market_data=false&community_data=false&developer_data=false&sparkline=false")
        time.sleep(1.2)
        if data and "categories" in data:
            cat_map[coin] = {"id": cid, "categories": data["categories"],
                             "bucket": bucket_of(data["categories"]), "source": "coingecko"}
        else:
            cat_map[coin] = {"id": cid, "categories": [], "bucket": MANUAL_BUCKET.get(coin, "Other"),
                             "source": "manual-fallback-fetch-failed"}
except Exception as e:
    print("category fetch failed:", e, flush=True)
    for coin in COINS:
        cat_map.setdefault(coin, {"id": CG_OVERRIDES.get(coin), "categories": [],
                                  "bucket": MANUAL_BUCKET.get(coin, "Other"), "source": "manual-fallback-error"})

def pooled_cell_coins(coins, mask_fn):
    r4s, r1s, absr = [], [], []
    for c in coins:
        d = S[c]
        m = mask_fn(c, d) & ~np.isnan(d['r4'])
        r4s.append(d['r4'][m])
        m1 = mask_fn(c, d) & ~np.isnan(d['r1'])
        r1s.append(d['r1'][m1])
        br = d['bar_ret'][~np.isnan(d['bar_ret'])]
        absr.append(np.abs(br))
    r4 = np.concatenate(r4s) if r4s else np.array([])
    r1 = np.concatenate(r1s) if r1s else np.array([])
    a = np.concatenate(absr) if absr else np.array([])
    return {"n_coins": len(coins), "coins": coins,
            "base_n4": int(len(r1)), "base_p_up4": round(float((r1 > 0).mean()), 4) if len(r1) else None,
            "mean_abs_bar_ret_pct": round(float(a.mean()) * 100, 3) if len(a) else None,
            "bounce_n": int(len(r4)),
            "bounce_p_up4": round(float((r4 > 0).mean()), 4) if len(r4) else None,
            "bounce_mean_r4": round(float(r4.mean()), 5) if len(r4) else None,
            "bounce_mean_net_r4": round(float(r4.mean()) - 0.0015, 5) if len(r4) else None}

nb = {}
for b in ["Meme", "Gaming", "AI", "DeFi", "Layer-1", "Other"]:
    members = [c for c in COINS if cat_map[c]["bucket"] == b]
    nb[b] = pooled_cell_coins(members, lambda c, d: crash_mask(d))
print("N-b:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "coins"} for k, v in nb.items()}, indent=1), flush=True)

# ---------------- N-d funding on 100 coins ----------------
print("N-d funding ...", flush=True)
RT_AMORT = 0.0038 * 365 / 179  # 0.38% round trip amortised over the 179-day window

def funding_stats(path, coin):
    with open(path) as f:
        p = json.load(f)
    rows = p.get("settlements", [])
    if not rows:
        return None
    r = np.array([x["r"] for x in rows], dtype=float)
    ts = np.array([x["t"] for x in rows], dtype=float)
    span_days = max((ts[-1] - ts[0]) / 86400.0, 1.0)
    per_day = len(r) / span_days
    gross = float(r.mean()) * per_day * 365
    return {"coin": coin, "n": int(len(r)), "first": rows[0]["utc"], "last": rows[-1]["utc"],
            "mean_rate_pct": round(float(r.mean()) * 100, 5),
            "settlements_per_day": round(float(per_day), 2),
            "gross_ann_pct": round(gross * 100, 2),
            "net_ann_pct": round((gross - RT_AMORT) * 100, 2),
            "median_rate_pct": round(float(np.median(r)) * 100, 5),
            "max_neg_pct": round(float(r.min()) * 100, 3),
            "share_negative": round(float((r < 0).mean()), 3)}

nd = {"window": "2026-06-02 to 2026-11-28 (179d); old-24 files are 2026-06-01 to 2026-11-28 (180d, Phase 8)",
      "method": "rate-based gross = mean rate x settlements/day x 365; net = gross - 0.38% RT amortised over 179d (= gross - 0.78pp). NOT price-weighted (Phase 8 pooled +0.65%/yr was price-weighted); compare with care.",
      "per_coin": {}, "no_contract": []}
for coin in COINS:
    if coin in OLD24:
        path = os.path.join(PH8, f"funding_{coin}_USDT.json")
    else:
        path = os.path.join(FUND100, f"funding_{coin}_USDT.json")
    if not os.path.exists(path):
        nd["no_contract"].append(coin)
        continue
    st = funding_stats(path, coin)
    if st is None:
        nd["no_contract"].append(coin)
    else:
        nd["per_coin"][coin] = st
# truncated-window flag: n==1000 means the limit cut the window
nd["truncated_limit_n1000"] = [c for c, s in nd["per_coin"].items() if s["n"] == 1000]

def pool_summary(coins):
    vals = [nd["per_coin"][c] for c in coins if c in nd["per_coin"]]
    g = np.array([v["gross_ann_pct"] for v in vals]); n = np.array([v["net_ann_pct"] for v in vals])
    return {"n_coins_with_data": len(vals),
            "gross_ann_equal_weight_pct": round(float(g.mean()), 2),
            "net_ann_equal_weight_pct": round(float(n.mean()), 2),
            "median_net_ann_pct": round(float(np.median(n)), 2),
            "n_net_positive": int((n > 0).sum()),
            "best": max(vals, key=lambda v: v["net_ann_pct"])["coin"] if vals else None,
            "worst": min(vals, key=lambda v: v["net_ann_pct"])["coin"] if vals else None}
nd["pooled_new76"] = pool_summary([c for c in COINS if c not in OLD24])
nd["pooled_old24"] = pool_summary(OLD24)
nd["pooled_all100"] = pool_summary(COINS)
print("N-d pooled:", json.dumps({k: nd[k] for k in ["pooled_new76", "pooled_old24", "pooled_all100"]}, indent=1), flush=True)
print("N-d no-contract:", nd["no_contract"], "truncated:", nd["truncated_limit_n1000"], flush=True)

# ---------------- Cd blend: basis core + bounce satellite ----------------
print("Cd blend ...", flush=True)
# basis leg daily cumulative funding (equal-weight across coins with data)
BASIS_START = datetime(2026, 6, 2, tzinfo=timezone.utc)
BASIS_END = datetime(2026, 11, 28, tzinfo=timezone.utc)
basis_coins = [c for c in COINS if c in nd["per_coin"]]
cum = {}  # date -> pooled mean cumulative sum of r
for coin in basis_coins:
    if coin in OLD24:
        path = os.path.join(PH8, f"funding_{coin}_USDT.json")
    else:
        path = os.path.join(FUND100, f"funding_{coin}_USDT.json")
    with open(path) as f:
        rows = json.load(f)["settlements"]
    s = 0.0
    for x in rows:
        s += x["r"]
        d = datetime.fromtimestamp(x["t"], tz=timezone.utc).strftime("%Y-%m-%d")
        cum.setdefault(d, []).append(s)
basis_daily = {}
day = datetime(2024, 9, 1, tzinfo=timezone.utc)
end_day = datetime(2026, 11, 28, tzinfo=timezone.utc)
last_cum = 0.0
while day <= end_day:
    ds = day.strftime("%Y-%m-%d")
    if ds in cum:
        last_cum = float(np.mean(cum[ds]))
    if day < BASIS_START:
        basis_daily[ds] = 8.0
    elif day >= BASIS_END:
        basis_daily[ds] = 8.0 * (1 + last_cum) - 8.0 * 0.0038
    else:
        basis_daily[ds] = 8.0 * (1 + last_cum) - 8.0 * 0.0019
    day += timedelta(days=1)
basis_final = 8.0 * (1 + last_cum) - 8.0 * 0.0038
sat = res["Cd_satellite_2"]
sat_curve = dict(sat["daily_curve"])
blended = {}
for ds in sorted(set(basis_daily) | set(sat_curve)):
    b = basis_daily.get(ds, basis_daily[max(k for k in basis_daily if k <= ds)] if ds > "2024-09-01" else 8.0)
    s = sat_curve.get(ds)
    if s is None:
        # satellite curve starts at first engine day; before that it is $2.00
        s = 2.0 if ds < sat["daily_curve"][0][0] else sat["final"]
    blended[ds] = round(b + s, 4)
beqs = np.array(list(blended.values()), dtype=float)
peak = -np.inf; mdd = 0.0
for e in beqs:
    peak = max(peak, e)
    mdd = min(mdd, e / peak - 1)
cd = {"basis_leg_capital": 8.0, "satellite_capital": 2.0,
      "basis_coins_with_data": len(basis_coins),
      "basis_pooled_net_ann_pct": nd["pooled_all100"]["net_ann_equal_weight_pct"],
      "basis_window_days": 179,
      "basis_final": round(basis_final, 4),
      "satellite_final": sat["final"],
      "blended_final": round(basis_final + sat["final"], 4),
      "blended_return_pct": round((basis_final + sat["final"]) / 10.0 - 1, 4) * 100,
      "blended_max_dd_pct": round(mdd * 100, 2),
      "satellite_max_dd_pct": sat["max_dd_pct"],
      "note": "Basis leg sits in cash before 2026-06-02 (no funding data). Basis daily path uses cumulative mean funding accrual; final subtracts full 0.38% RT."}
print("Cd:", json.dumps(cd, indent=1), flush=True)

# ---------------- assemble + write JSON ----------------
result = {
    "worker": "A3 combinations + new signals",
    "date": "2026-11-28",
    "data": "Binance 4h klines, 100 coins, 2024-09-01 to 2026-11-25, timestamps /1000 when >=1e14, deduped on open_time",
    "coverage_start": first_bar,
    "n_bars_4h": n_bars,
    "base_rates_4h": BASE,
    "filter_cell_diagnostics": diag,
    "trade_tests": {k: {kk: vv for kk, vv in v.items()} for k, v in res.items()},
    "new_signals": {"N_a_cross_coin": na, "N_b_categories": nb, "N_c_listing_age": nc,
                    "N_d_funding": nd, "N_e_breadth": ne},
    "categories": cat_map,
    "blend_Cd": cd,
    "short_accounting": "Long: B1 model. Short: sale receives notional*(1-0.00075), units=notional/entry; buyback pays units*px*(1+0.00075); net_return=(1-fee)-(px/entry)*(1+fee), i.e. -0.15% at px=entry. MTM equity ignores exit fee, as B1.",
    "caveats": [
        "Zero slippage at bar closes assumed throughout; crash-bar fills in real trading would slip.",
        "Bounce events cluster in crashes: effective independent n is far below nominal n.",
        "Filtered combos use warmup 180-200 bars (30d trailing medians); C0-B uses warmup 2 bars, so trade counts are not directly comparable across warmups — compare final capital / mean net per trade, and note signal counts.",
        "Funding net is rate-based, not price-weighted like Phase 8; the old-24 comparison uses the same rate-based method on both sides.",
        "DSR: Lopez de Prado deflated Sharpe on daily equity returns, K=7 trials (trade systems tested here).",
        "CoinGecko categories fetched live 2026-11-28; bucket rule fixed in the .md (Meme>Gaming>AI>DeFi>Layer-1>Other).",
    ],
}
with open(os.path.join(OUTDIR, "workerA3_combos_new.json"), "w") as f:
    json.dump(result, f, indent=2)
print("WROTE workerA3_combos_new.json")
print(json.dumps({k: {kk: v[kk] for kk in ["final", "return_pct", "max_dd_pct", "trades", "win_rate", "mean_net_per_trade", "dsr", "sharpe_ann_daily"] if kk in v} for k, v in res.items()}, indent=1))
