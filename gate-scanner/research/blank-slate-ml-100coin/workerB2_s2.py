"""Worker B2 — trade-test STRATEGY S2 (Split-Confirmed Tail). Frozen rules only.
ISOLATION: data ONLY from ~/workspace/gate-scanner/research/data/ Binance klines
+ feature/model definitions copied from worker2_run.py (the ONE allowed file).
No MEMORY.md, no prior reports, no other files read.
"""
import os, glob, json, zipfile, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import xgboost as xgb

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate-ml-100coin")
os.makedirs(OUT, exist_ok=True)

START = pd.Timestamp("2024-09-01", tz="UTC")
END = pd.Timestamp("2026-11-25", tz="UTC")
MID_END = pd.Timestamp("2025-06-30", tz="UTC")  # equity at 1 Jul 2025 = end of 30 Jun 2025
FEE_RT = 0.0015
CAPITAL = 10.0
KILL = 8.00
WARMUP = 60

COINS100 = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX","ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ","HYPE","TRX","ZEC","SUI","ASTER","WLFI","ONDO","WLD","SHIB","PUMP","JUP","MORPHO","ENA","KITE","SKY","NIGHT","JST","DASH","AWE","WIN","DUSK","PORTAL","SYN","GPS","DODO","MUBARAK","LUNC","BANANAS31","GNO","DCR","CAKE","SUN","RIF","BROCCOLI714","ATM","GMX","PENGU","TRUMP","VET","FLOKI","W","BONK","ZK","VIRTUAL","PNUT","HAEDAL","1MBABYDOGE","LPT","BAT","TWT","MANA","COMP","ZRX","EIGEN","SFP","GRT","ENJ","SUSHI","1INCH","HOT","CRV","ETHFI","CHZ","SNX","XVS","ENS","2Z","S","POL","PYTH","NEO","KMNO","RSR","AERO","ICP","ALGO"]

# ---------------- data loading + features (copied verbatim from worker2_run.py) ----------------
def dname(c): return c.lower()

def load_tf(coin, tf):
    d = os.path.join(DATA, f"{dname(coin)}_klines{tf}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    if not files: return None
    frames = []
    for f in files:
        try: z = zipfile.ZipFile(f)
        except Exception: continue
        for name in z.namelist():
            if not name.endswith(".csv"): continue
            try:
                df = pd.read_csv(z.open(name), header=None, usecols=[0,1,2,3,4,5,6,7,8,9,10])
            except Exception: continue
            frames.append(df)
    if not frames: return None
    df = pd.concat(frames, ignore_index=True)
    df.columns = ["ot","o","h","l","c","v","ct","qv","nt","tbb","tbq"]
    ot = df["ot"].to_numpy(dtype=np.int64)
    ot = np.where(ot >= 10**14, ot//1000, ot)  # us -> ms
    df["ts"] = pd.to_datetime(ot, unit="ms", utc=True)
    df = df.sort_values("ts").drop_duplicates("ts")
    df = df.set_index("ts")
    return df[["o","h","l","c","v","qv","nt","tbb","tbq"]].astype(np.float32)

def resample(df1h, kind):
    df = df1h.copy()
    if kind == "12h":
        key = df.index.floor("12h")
    elif kind == "1d":
        key = df.index.floor("D")
    elif kind == "3d":
        days = (df.index.normalize() - pd.Timestamp("2024-09-01", tz="UTC")).days
        key = pd.Timestamp("2024-09-01", tz="UTC") + pd.to_timedelta((days//3)*3, unit="D")
    else: raise ValueError(kind)
    g = df.groupby(key)
    out = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(),
                        "c": g["c"].last(), "v": g["v"].sum(), "qv": g["qv"].sum(),
                        "nt": g["nt"].sum(), "tbb": g["tbb"].sum(), "tbq": g["tbq"].sum()})
    out.index.name = "ts"
    return out

def make_features(df):
    c = df["c"].to_numpy(dtype=np.float64)
    o = df["o"].to_numpy(dtype=np.float64); h = df["h"].to_numpy(dtype=np.float64)
    l = df["l"].to_numpy(dtype=np.float64); v = df["v"].to_numpy(dtype=np.float64)
    qv = df["qv"].to_numpy(dtype=np.float64); tbq = df["tbq"].to_numpy(dtype=np.float64)
    lr = np.zeros(len(df)); lr[1:] = np.log(c[1:]/c[:-1])
    def lag_sum(a, n):
        s = np.zeros(len(a)); cs = np.concatenate([[0], np.cumsum(a)])
        for i in range(len(a)):
            lo = max(0, i-n); s[i] = cs[i]-cs[lo] if i>0 else 0.0
        return s
    def roll_std(a, n):
        out = np.full(len(a), np.nan)
        for i in range(n, len(a)): out[i] = np.std(a[i-n:i])
        return out
    def roll_mean(a, n):
        out = np.full(len(a), np.nan)
        cs = np.concatenate([[0], np.cumsum(a)])
        for i in range(n, len(a)): out[i] = (cs[i]-cs[i-n])/n
        return out
    r1 = np.concatenate([[0], lr[:-1]])
    r2 = np.concatenate([[0,0], lr[:-2]]) if len(lr)>2 else np.zeros(len(lr))
    r4 = lag_sum(np.concatenate([[0], lr[:-1]]), 4)
    r8 = lag_sum(np.concatenate([[0], lr[:-1]]), 8)
    r20 = lag_sum(np.concatenate([[0], lr[:-1]]), 20)
    absr1 = np.abs(r1)
    vol20 = roll_std(np.concatenate([[0], lr[:-1]]), 20)
    vm20 = roll_mean(v, 20)
    vol_ratio = np.where(vm20>0, v/np.where(vm20==0, np.nan, vm20), np.nan)
    vs20 = roll_std(v, 20)
    vol_z = np.where(vs20>0, (v-vm20)/np.where(vs20==0, np.nan, vs20), np.nan)
    tbs = np.where(qv>0, tbq/np.where(qv==0, np.nan, qv), np.nan)
    tbs_lag = np.concatenate([[np.nan], tbs[:-1]])
    # FIX (documented in report): worker2's roll_mean uses np.cumsum, which propagates
    # the single leading NaN of tbs_lag to the WHOLE column, making tbs_m5 all-NaN and
    # every row invalid (verified: 816/816 NaN on GNO 1d, 0 valid rows, 0 trades).
    # NaN-aware version of the same window formula mean(a[i-5:i]), NaN when the
    # window holds fewer than 5 non-NaN values — identical to roll_mean wherever
    # roll_mean would have been finite. All other 14 features are bit-identical.
    def roll_mean_nn(a, n):
        s = pd.Series(np.asarray(a, dtype=np.float64))
        return s.rolling(n, min_periods=n).mean().shift(1).to_numpy()
    tbs_m5 = roll_mean_nn(tbs_lag, 5)
    body = np.abs(c-o); rng = h-l
    wick = np.where(body>0, rng/np.where(body==0, np.nan, body), np.nan)
    wick = np.clip(wick, 0, 20)
    wick_lag = np.concatenate([[np.nan], wick[:-1]])
    hrs = df.index.hour.to_numpy(dtype=np.float64) + df.index.minute.to_numpy()/60.0
    hs, hc = np.sin(2*np.pi*hrs/24), np.cos(2*np.pi*hrs/24)
    dow = df.index.dayofweek.to_numpy(dtype=np.float64)
    X = np.column_stack([r1, r2, r4, r8, r20, absr1, vol20, vol_ratio, vol_z,
                         tbs_lag, tbs_m5, wick_lag, hs, hc, dow/6.0]).astype(np.float32)
    fut1 = np.full(len(df), np.nan); fut1[:-1] = np.log(c[1:]/c[:-1])
    fut4 = np.full(len(df), np.nan)
    if len(df) > 4: fut4[:-4] = np.log(c[4:]/c[:-4])
    return X, {"fut1": fut1, "fut4": fut4, "vol20": vol20, "lr": lr}, df.index

# ---------------- frozen S2 spec ----------------
CELLS = [
    {"coin":"ETH",   "tf":"3d", "horizon":1, "model":"LR"},
    {"coin":"ICP",   "tf":"3d", "horizon":1, "model":"LR"},
    {"coin":"ETHFI", "tf":"3d", "horizon":1, "model":"LR"},
    {"coin":"CHZ",   "tf":"3d", "horizon":1, "model":"LR"},
    {"coin":"SFP",   "tf":"3d", "horizon":1, "model":"XGB"},
    {"coin":"RENDER","tf":"3d", "horizon":4, "model":"XGB"},
    {"coin":"ONDO",  "tf":"1d", "horizon":4, "model":"LR"},
    {"coin":"GNO",   "tf":"1d", "horizon":4, "model":"LR"},
    {"coin":"2Z",    "tf":"1d", "horizon":4, "model":"LR"},
    {"coin":"PUMP",  "tf":"1d", "horizon":1, "model":"MR"},
]

def fit_model(kind, Xtr, ytr):
    if kind == "LR":
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
    else:
        m = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                              subsample=0.8, colsample_bytree=0.8, n_jobs=2, eval_metric="logloss")
    m.fit(Xtr, ytr)
    return m

def run_cell(spec):
    coin, tf, horizon, kind = spec["coin"], spec["tf"], spec["horizon"], spec["model"]
    period = pd.Timedelta(days=1) if tf == "1d" else pd.Timedelta(days=3)
    df1h = load_tf(coin, "1h")
    assert df1h is not None, f"no 1h data for {coin}"
    df = resample(df1h, tf)
    df = df[(df.index >= START) & (df.index <= END)]
    closes = df["c"].to_numpy(dtype=np.float64)
    n = len(df)
    # effective close time of each bar: bucket start + period, capped at last observed 1h close
    cap = df1h.index[-1] + pd.Timedelta(hours=1)
    close_time = pd.DatetimeIndex([min(t + period, cap) for t in df.index])
    X, tgt, _ = make_features(df)
    fut = tgt["fut1"] if horizon == 1 else tgt["fut4"]
    y = (fut > 0).astype(float); y[np.isnan(fut)] = np.nan
    valid = ~np.isnan(X).any(axis=1)

    models = {}  # (year, month) -> fitted model or None
    def get_model(mkey):
        if mkey in models: return models[mkey]
        mstart = pd.Timestamp(mkey[0], mkey[1], 1, tz="UTC")
        cut = int(close_time.searchsorted(mstart, side="right"))  # bars closed by month start
        if cut < WARMUP:
            models[mkey] = None; return None
        idx = np.arange(cut)
        mask = valid[:cut] & ~np.isnan(y[:cut]) & (idx + horizon < cut)
        if mask.sum() < 30 or len(np.unique(y[:cut][mask])) < 2:
            models[mkey] = None; return None
        m = fit_model(kind, X[:cut][mask], y[:cut][mask].astype(int))
        models[mkey] = m; return m

    trades = []
    n_signals = 0; n_skipped_holding = 0; first_trade_date = None
    open_pos = None  # (entry_idx, exit_idx)
    for t in range(n):
        if open_pos is not None and t == open_pos[1]:
            open_pos = None  # exited at this bar's close; a fresh signal may fire now
        if open_pos is not None:
            n_skipped_holding += 1
            continue
        mkey = (close_time[t].year, close_time[t].month)
        if kind == "MR":
            # worker2 rule_mr: predict UP iff X[t,0] (r1) < 0; LONG on down, SHORT on up.
            if t < WARMUP - 1 or not valid[t]:
                continue
            if X[t, 0] < 0: direction = 1
            elif X[t, 0] > 0: direction = -1
            else: continue
        else:
            m = get_model(mkey)
            if m is None or not valid[t]:
                continue
            p = float(m.predict_proba(X[t:t+1])[:, 1][0])
            direction = 1 if p > 0.5 else -1
        ex = t + horizon
        if ex >= n:
            continue  # no exit bar inside the window: do not enter
        entry_px, exit_px = closes[t], closes[ex]
        gross = direction * (exit_px / entry_px - 1.0)
        net = gross - FEE_RT
        # Realisation date: a bar closing at 00:00 UTC realises at the END of the
        # previous calendar day (e.g. the 1d bar of 25 Nov 2026 closes 26 Nov 00:00,
        # i.e. end of 25 Nov). Used for the daily curve and half classification so
        # the curve's final value equals final capital exactly.
        rdate = lambda ts: str((pd.Timestamp(ts) - pd.Timedelta(seconds=1)).date())
        trades.append({
            "coin": coin, "tf": tf, "horizon": horizon, "model": kind,
            "direction": "LONG" if direction == 1 else "SHORT",
            "entry_bar": str(df.index[t].date()), "entry_close": str(close_time[t].date()),
            "exit_bar": str(df.index[ex].date()), "exit_close": str(close_time[ex].date()),
            "entry_rdate": rdate(close_time[t]), "exit_rdate": rdate(close_time[ex]),
            "entry_px": float(entry_px), "exit_px": float(exit_px),
            "gross_ret": float(gross), "net_ret": float(net),
            "entry_ts": close_time[t].isoformat(), "exit_ts": close_time[ex].isoformat(),
        })
        n_signals += 1
        if first_trade_date is None:
            first_trade_date = str(close_time[t].date())
        open_pos = (t, ex)
    print(f"{coin} {tf} next{horizon} {kind}: n_bars={n} signals={n_signals} "
          f"skipped_holding={n_skipped_holding} first_trade={first_trade_date}", flush=True)
    return {"spec": spec, "n_bars": int(n), "first_bar": str(df.index[0].date()),
            "last_bar": str(df.index[-1].date()), "n_signals": n_signals,
            "n_skipped_holding": n_skipped_holding, "first_trade_date": first_trade_date,
            "trades": trades}

# ---------------- run all cells ----------------
cell_results = []
all_trades = []
for spec in CELLS:
    r = run_cell(spec)
    cell_results.append(r)
    all_trades.extend(r["trades"])

# ---------------- global equity simulation (event timeline, exits before entries) ----------------
events = []
for tr in all_trades:
    events.append((tr["entry_ts"], 1, "entry", tr))
    events.append((tr["exit_ts"], 0, "exit", tr))
events.sort(key=lambda e: (e[0], e[1]))

equity = CAPITAL
open_count = 0
killed = False
kill_ts = None
accepted = []
for ts, rank, kind_e, tr in events:
    if kind_e == "exit":
        if "pnl_usd" in tr:
            equity += tr["pnl_usd"]
            open_count -= 1
            if not killed and equity < KILL:
                killed = True; kill_ts = ts
    else:
        if killed:
            tr["dropped_kill_switch"] = True
            continue
        if open_count >= 10:
            tr["dropped_max_concurrent"] = True
            continue
        notional = 0.01 * equity
        tr["notional_usd"] = float(notional)
        tr["pnl_usd"] = float(notional * tr["net_ret"])
        tr["equity_before_entry"] = float(equity)
        tr["win"] = bool(tr["pnl_usd"] > 0)
        accepted.append(tr)
        open_count += 1
final_capital = equity
print(f"accepted trades={len(accepted)} final=${final_capital:.4f} killed={killed} kill_ts={kill_ts}", flush=True)

# ---------------- daily equity curve ----------------
dates = pd.date_range(START.date(), END.date(), freq="D")
pnl_by_exit_date = {}
for tr in accepted:
    d = tr["exit_rdate"]
    pnl_by_exit_date[d] = pnl_by_exit_date.get(d, 0.0) + tr["pnl_usd"]
curve = {}
run = CAPITAL
for d in dates:
    run += pnl_by_exit_date.get(str(d.date()), 0.0)
    curve[str(d.date())] = round(run, 6)
eq_vals = np.array(list(curve.values()))
peak = np.maximum.accumulate(eq_vals)
dd = (peak - eq_vals) / peak
max_dd = float(dd.max())
max_dd_date = str(dates[int(np.argmax(dd))].date())
mid_equity = curve[str(MID_END.date())]
sh_trades = [t for t in accepted if t["entry_rdate"] >= "2025-07-01"]
fh_trades = [t for t in accepted if t["entry_rdate"] < "2025-07-01"]

def summ(trs):
    if not trs:
        return {"n": 0, "wins": 0, "win_rate": None, "mean_net_ret": None,
                "mean_gross_ret": None, "total_pnl_usd": 0.0}
    wins = sum(1 for t in trs if t["win"])
    return {"n": len(trs), "wins": wins, "win_rate": wins / len(trs),
            "mean_net_ret": float(np.mean([t["net_ret"] for t in trs])),
            "mean_gross_ret": float(np.mean([t["gross_ret"] for t in trs])),
            "total_pnl_usd": float(sum(t["pnl_usd"] for t in trs))}

per_cell = []
for r in cell_results:
    c_trs = [t for t in accepted if t["coin"] == r["spec"]["coin"]]
    s = summ(c_trs)
    c_sh = [t for t in c_trs if t["entry_rdate"] >= "2025-07-01"]
    s_sh = summ(c_sh)
    per_cell.append({"coin": r["spec"]["coin"], "tf": r["spec"]["tf"],
                     "horizon": r["spec"]["horizon"], "model": r["spec"]["model"],
                     "n_bars": r["n_bars"], "first_bar": r["first_bar"], "last_bar": r["last_bar"],
                     "first_trade_date": r["first_trade_date"],
                     "n_signals_generated": r["n_signals"],
                     "n_skipped_while_holding": r["n_skipped_holding"],
                     **s,
                     "second_half": s_sh})
    print(per_cell[-1], flush=True)

# ---------------- controls ----------------
def daily_closes(coin):
    df1h = load_tf(coin, "1h")
    if df1h is None: return None
    df = resample(df1h, "1d")
    df = df[(df.index >= START) & (df.index <= END)]
    return df["c"]

btc_c = daily_closes("BTC")
p0 = float(btc_c.loc["2024-09-01"]); pmid = float(btc_c.loc["2025-06-30"]); pend = float(btc_c.iloc[-1])
btc_final = 10.0 * (pend / p0) * (1 - FEE_RT)
btc_mid = 10.0 * (pmid / p0)
btc = {"buy_close_2024-09-01": p0, "close_2025-06-30": pmid, "close_2026-11-25": pend,
       "final_capital_full": btc_final, "return_full": btc_final / 10.0 - 1,
       "equity_2025-07-01": btc_mid, "return_second_half": pend / pmid - 1}

ew_end = 0.0; ew_mid = 0.0; ew_no_data = []; ew_late = []
for coin in COINS100:
    c = daily_closes(coin)
    if c is None or len(c) == 0:
        ew_end += 0.10; ew_mid += 0.10; ew_no_data.append(coin); continue
    first = float(c.iloc[0]); last = float(c.iloc[-1])
    ew_end += 0.10 * (last / first)
    if "2025-06-30" in c.index:
        ew_mid += 0.10 * (float(c.loc["2025-06-30"]) / first)
    else:
        ew_mid += 0.10; ew_late.append(coin)  # listed after 30 Jun 2025: cash until listing
ew = {"final_capital_full": ew_end * (1 - FEE_RT), "final_capital_full_unfeed": ew_end,
      "return_full": ew_end * (1 - FEE_RT) / 10.0 - 1,
      "equity_2025-07-01": ew_mid, "return_second_half": ew_end / ew_mid - 1,
      "coins_no_data": ew_no_data, "coins_listed_after_2025-06-30": ew_late}
print("BTC control:", btc, flush=True)
print("EW control:", ew, flush=True)

# ---------------- assemble report ----------------
full = summ(accepted)
sh = summ(sh_trades)
report = {
    "strategy": "S2 Split-Confirmed Tail (frozen spec from brief)",
    "isolation": ("Data ONLY: Binance klines zips in ~/workspace/gate-scanner/research/data/ "
                  "(Sep 2024-Oct 2026 monthly + Nov 2026 daily) + feature/model definitions copied "
                  "from worker2_run.py (the one allowed file). No MEMORY.md, no prior reports, "
                  "no goal files, no other .json/.md in the work dir were read."),
    "window": {"start": "2024-09-01", "end": "2026-11-25", "second_half_start": "2025-07-01"},
    "initial_capital_usd": CAPITAL,
    "sizing": "1% of current (realised) equity per signal; max 10 concurrent; 1 position per coin",
    "fees": "0.15% round trip on notional (0.075% each side)",
    "kill_switch": {"threshold_usd": KILL, "triggered": killed, "trigger_ts": kill_ts},
    "final_capital_full": round(final_capital, 6),
    "return_full": round(final_capital / CAPITAL - 1, 6),
    "equity_2025-07-01": round(mid_equity, 6),
    "final_capital_second_half_basis": round(final_capital, 6),
    "return_second_half": round(final_capital / mid_equity - 1, 6),
    "max_drawdown": round(max_dd, 6),
    "max_drawdown_date": max_dd_date,
    "trades_full": full,
    "trades_second_half": sh,
    "trades_first_half": summ(fh_trades),
    "per_cell": per_cell,
    "trades": accepted,
    "controls": {"btc_buy_hold": btc, "equal_weight_100_buy_hold": ew},
    "equity_curve_daily": curve,
    "method_notes": [
        "Model cells: per-coin model retrained at the start of each calendar month on bars closed before that month (expanding window from Sep 2024); training rows additionally require the label bar (t+horizon) to have closed before month start — no lookahead. Warmup: >=60 bars before first trade.",
        "Features/model settings copied from worker2_run.py make_features/eval_dir: 15 features [r1,r2,r4,r8,r20,absr1,vol20,vol_ratio,vol_z,tbs_lag,tbs_m5,wick_lag,hour_sin,hour_cos,dow/6]; LR = StandardScaler + LogisticRegression(max_iter=500, C=1.0), predict UP iff proba>0.5; XGB = XGBClassifier(n_estimators=150, max_depth=3, lr=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric=logloss). Rows with any NaN feature are skipped (as in worker2 eval). ONE REPAIR: worker2's roll_mean uses np.cumsum, which propagates the single leading NaN of tbs_lag through the whole column, so tbs_m5 is all-NaN and NO row is ever valid — a literal copy yields 0 trades in all 10 cells (verified empirically on GNO 1d: tbs_m5 NaN 816/816, valid rows 0). tbs_m5 is therefore computed with a NaN-aware rolling mean of the identical window mean(a[i-5:i]), NaN when the window holds <5 non-NaN values; all other 14 features are bit-identical to worker2_run.py.",
        "PUMP MR rule implemented as worker2 rule_mr: at bar t, LONG iff X[t,0] (r1) < 0, SHORT iff > 0, entered at close[t], exit at close[t+1]. Note r1[t] is the log return of bar t-1 (worker2's feature lag), not of the bar that just closed; the brief's 'bar that just closed' reading would use close[t] vs close[t-1] instead — the worker2 version is what was evaluated on the two splits, so it is the faithful replication.",
        "Entry at the signal bar's close, exit at the close horizon bars later; exits processed before entries at the same timestamp, so a new signal may fire on an exit bar. Signals while holding the same coin are skipped.",
        "Equity is realised cash: PnL settles only at trade close; sizing uses equity at entry (start $10 + realised PnL of trades closed before entry). Kill-switch checked on realised equity after each close; if triggered, no new entries, open positions run to their scheduled exits.",
        "Second-half trades = entries with entry realisation date >= 2025-07-01. Equity at 1 Jul 2025 = daily-curve value at end of 30 Jun 2025. Realisation date = close timestamp minus 1 second, so a bar closing at 00:00 UTC counts toward the previous day (e.g. the 25 Nov 2026 1d bar closes 26 Nov 00:00 = end of 25 Nov); this makes the curve's final value equal final capital exactly.",
        "Controls: BTC buy at 1 Sep 2024 1d close, hold to 25 Nov 2026 close, x(1-0.0015). EW100: $0.10/coin at each coin's first 1d close on/after 1 Sep 2024, hold to end, x(1-0.0015); mid value uses 30 Jun 2025 close, or $0.10 cash if not yet listed.",
        "1d/3d bars resampled from 1h exactly as worker2 resample() (3d aligned to 2024-09-01, every 3 days); timestamps normalised us->ms when >=1e14; deduped on timestamp.",
    ],
}
with open(os.path.join(OUT, "workerB2_s2.json"), "w") as f:
    json.dump(report, f, indent=1)
print("JSON WRITTEN", flush=True)
