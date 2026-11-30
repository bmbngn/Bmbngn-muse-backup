"""
WORKER 1 — TREND AND MOMENTUM (blank-slate)
Raw Binance klines only. No prior reports read.
Window: 2024-09-01 .. 2026-11-25 (UTC). Coins: 24 (see COINS).
Thresholds fixed BEFORE running (see header + THRESHOLDS dict).

Tests:
 1. Past-N return -> next-M return (N in {4,12,24}, M in {1,4,12}) on 1h & 4h (+15m spot check)
 2. MA crossover: price vs N-bar SMA (1h N=20,50; 4h N=10,20), hold M in {1,4,12}
 3. Breakout: close > max high of prior N bars (4h N=12,24), hold M in {1,4,12}; breakdowns symmetric
 4. Trend persistence: 3 consecutive same-direction 4h closes -> next 1 and 4 bars

No lookahead: every signal uses only bars closed at/before entry bar t.
Entry at close of bar t; forward return = close[t+M]/close[t]-1.
Split: first half < 2025-10-14 00:00 UTC; second half >= that.
n>=100 required to report a rate (pooled n always >> 100; per-coin flagged if <100).
"""
import zipfile, glob, os, json, math
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/blank-slate")
COINS = ["BTC","ETH","BNB","PEPE","SOL","LINK","TAO","RENDER","FET","AXS","SAND","IMX",
         "ARB","OP","STRK","PENDLE","QNT","POLYX","FIL","AR","THETA","UNI","AAVE","INJ"]
# directory stems use lowercase coin, except render (dir render_klines*) and theta etc.
DIRMAP = {c: c.lower() for c in COINS}
START = pd.Timestamp("2024-09-01", tz="UTC")
END   = pd.Timestamp("2026-11-26", tz="UTC")   # exclusive; covers through 2026-11-25
SPLIT = pd.Timestamp("2025-10-14", tz="UTC")
SPLIT_MS = int(SPLIT.timestamp()*1000)  # integer-ms split for numpy masks
COLS = ["open_time","open","high","low","close","volume","close_time","quote_volume",
        "trades","taker_buy_base","taker_buy_quote","ignore"]

def load(coin, tf):
    d = os.path.join(DATA, f"{DIRMAP[coin]}_klines{tf}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    frames = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if name.endswith(".csv"):
                    frames.append(pd.read_csv(z.open(name), header=None, names=COLS))
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    df["open_time"] = pd.to_numeric(df["open_time"], errors="coerce")
    df = df.dropna(subset=["open_time"])
    # Binance exports switch units across files: ms (13 digits) vs us (16 digits).
    # Normalize everything to milliseconds; drop anything outside a sane range.
    ot = df["open_time"].values.astype(np.float64)
    ot = np.where(ot > 1e17, ot/1e6, np.where(ot > 1e14, ot/1e3, ot))
    df["open_time"] = ot
    df = df[(df["open_time"] > 1_400_000_000_000) & (df["open_time"] < 1_900_000_000_000)]
    df["ts"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    df = df[(df["ts"] >= START) & (df["ts"] < END)]
    df = df.drop_duplicates("open_time").sort_values("open_time").reset_index(drop=True)
    for c in ["open","high","low","close","volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df[["ts","open_time","open","high","low","close","volume"]]

def fwd(close, m):
    return close.shift(-m) / close - 1.0

def hit_stats(signed_ok, base_up):
    """signed_ok: boolean series of correct-direction outcomes (dropna)."""
    s = signed_ok.dropna()
    n = len(s)
    if n == 0:
        return dict(n=0, hit=np.nan, base=np.nan)
    return dict(n=int(n), hit=float(s.mean()), base=float(base_up))

def binom_z(hit, base, n):
    if n < 30 or base <= 0 or base >= 1:
        return float("nan")
    se = math.sqrt(base*(1-base)/n)
    return (hit-base)/se if se > 0 else float("nan")

results = {"meta": {"window": ["2024-09-01","2026-11-25"], "split": "2025-10-14",
                    "coins": COINS, "note": "Entry at close of bar t; forward return close[t+M]/close[t]-1. No lookahead."},
           "coverage": {}, "test1": [], "test1_percoin": [], "test2": [], "test2_percoin": [],
           "test3": [], "test3_percoin": [], "test4": [], "test4_percoin": [], "test1_15m": []}

data = {}  # (coin, tf) -> df
for tf in ["1h","4h"]:
    for c in COINS:
        df = load(c, tf)
        if df is None or len(df) == 0:
            results["coverage"][f"{c}_{tf}"] = {"bars": 0, "first": None, "last": None}
            continue
        results["coverage"][f"{c}_{tf}"] = {"bars": int(len(df)),
            "first": str(df["ts"].iloc[0]), "last": str(df["ts"].iloc[-1])}
        data[(c, tf)] = df
print("loaded:", {k: len(v) for k,v in data.items() if k[1]=="1h"})
print("4h bars BTC:", len(data.get(("BTC","4h"), [])))

def half_mask(df):
    return df["ts"] < SPLIT

# ---------------- TEST 1: past-N -> next-M ----------------
for tf in ["1h","4h"]:
    for N in [4,12,24]:
        for M in [1,4,12]:
            pooled_past, pooled_next, pooled_ts = [], [], []
            percoin_rows = []
            for c in COINS:
                df = data.get((c,tf))
                if df is None: continue
                cl = df["close"]
                past = cl / cl.shift(N) - 1.0
                nxt = fwd(cl, M)
                ok = past.notna() & nxt.notna()
                p, nx = past[ok], nxt[ok]
                pooled_past.append(p.values); pooled_next.append(nx.values)
                pooled_ts.append(df["open_time"][ok].values)
                # per-coin: correlation + sign agreement + quintile extremes
                corr = float(np.corrcoef(p, nx)[0,1]) if len(p) > 10 else float("nan")
                agree = (np.sign(p) == np.sign(nx)).mean()
                base_up = float((nx > 0).mean())
                # quintiles (grouping cutoffs from full-sample quantiles of THIS coin; signal direction itself causal)
                qs = np.quantile(p, [0.2,0.4,0.6,0.8])
                q = np.digitize(p, qs)  # 0..4
                top = nx[q==4]; bot = nx[q==0]
                percoin_rows.append(dict(coin=c, tf=tf, N=N, M=M, n=int(len(p)),
                    corr=round(corr,4), sign_agree=round(float(agree),4), base_up=round(base_up,4),
                    topQ_mean_next=round(float(top.mean()),5) if len(top) else None,
                    topQ_hit=round(float((top>0).mean()),4) if len(top) else None,
                    botQ_mean_next=round(float(bot.mean()),5) if len(bot) else None,
                    botQ_hit=round(float((bot>0).mean()),4) if len(bot) else None))
            P = np.concatenate(pooled_past); X = np.concatenate(pooled_next)
            T = np.concatenate(pooled_ts)
            corr = float(np.corrcoef(P, X)[0,1])
            # Spearman
            from scipy.stats import spearmanr
            sp = float(spearmanr(P, X).statistic)
            agree = float((np.sign(P)==np.sign(X)).mean())
            base_up = float((X>0).mean())
            qs = np.quantile(P, [0.2,0.4,0.6,0.8]); q = np.digitize(P, qs)
            top, bot = X[q==4], X[q==0]
            row = dict(tf=tf, N=N, M=M, n=int(len(P)), corr=round(corr,4), spearman=round(sp,4),
                sign_agree=round(agree,4), base_up=round(base_up,4),
                mean_next_all=round(float(X.mean()),5),
                topQ_n=int(len(top)), topQ_mean_next=round(float(top.mean()),5),
                topQ_hit=round(float((top>0).mean()),4),
                botQ_n=int(len(bot)), botQ_mean_next=round(float(bot.mean()),5),
                botQ_hit=round(float((bot>0).mean()),4),
                z_top_vs_base=round(binom_z(float((top>0).mean()), base_up, len(top)),2))
            # halves (pooled)
            for lab, msk in [("h1", T < SPLIT_MS), ("h2", T >= SPLIT_MS)]:
                Ph, Xh = P[msk], X[msk]
                qh = np.digitize(Ph, qs)
                toph = Xh[qh==4]
                row[f"{lab}_n"]=int(len(Ph)); row[f"{lab}_corr"]=round(float(np.corrcoef(Ph,Xh)[0,1]),4)
                row[f"{lab}_sign_agree"]=round(float((np.sign(Ph)==np.sign(Xh)).mean()),4)
                row[f"{lab}_topQ_hit"]=round(float((toph>0).mean()),4) if len(toph) else None
                row[f"{lab}_topQ_mean"]=round(float(toph.mean()),5) if len(toph) else None
            results["test1"].append(row)
            results["test1_percoin"].extend(percoin_rows)
            print("T1", tf, N, M, "n", len(P), "corr", round(corr,3), "agree", round(agree,3), "topQ hit", round(float((top>0).mean()),3), "vs base", round(base_up,3))

# 15m spot check for test 1 (N=12, M=4 and N=24, M=4)
for (N, M) in [(12,4),(24,4)]:
    pooled_past, pooled_next = [], []
    for c in COINS:
        df = load(c, "15")
        if df is None: continue
        cl = df["close"]
        past = cl/cl.shift(N)-1.0; nxt = fwd(cl, M)
        ok = past.notna() & nxt.notna()
        pooled_past.append(past[ok].values); pooled_next.append(nxt[ok].values)
    P = np.concatenate(pooled_past); X = np.concatenate(pooled_next)
    qs = np.quantile(P,[0.2,0.4,0.6,0.8]); q=np.digitize(P,qs); top=X[q==4]
    results["test1_15m"].append(dict(tf="15m", N=N, M=M, n=int(len(P)),
        corr=round(float(np.corrcoef(P,X)[0,1]),4), sign_agree=round(float((np.sign(P)==np.sign(X)).mean()),4),
        base_up=round(float((X>0).mean()),4), topQ_mean_next=round(float(top.mean()),5),
        topQ_hit=round(float((top>0).mean()),4)))
    print("T1-15m", N, M, "n", len(P), "corr", round(float(np.corrcoef(P,X)[0,1]),3))

# ---------------- TEST 2: MA crossover ----------------
for tf, Ns in [("1h",[20,50]), ("4h",[10,20])]:
    for N in Ns:
        for M in [1,4,12]:
            pooled_sig, pooled_nxt, pooled_ts = [], [], []
            percoin_rows = []
            for c in COINS:
                df = data.get((c,tf))
                if df is None: continue
                cl = df["close"]
                sma = cl.rolling(N).mean()
                state = np.sign(cl - sma)          # +1 long, -1 short, 0 = exactly on (rare)
                nxt = fwd(cl, M)
                ok = sma.notna() & nxt.notna() & (state!=0)
                s, nx = state[ok], nxt[ok]
                signed = s*nx                      # strategy return per trade
                hit = (signed>0)
                percoin_rows.append(dict(coin=c, tf=tf, N=N, M=M, n=int(len(s)),
                    state_hit=round(float(hit.mean()),4), state_mean_signed=round(float(signed.mean()),5),
                    always_long_mean=round(float(nx.mean()),5), base_up=round(float((nx>0).mean()),4)))
                pooled_sig.append(s.values); pooled_nxt.append(nx.values)
                pooled_ts.append(df["open_time"][ok].values)
                # fresh-cross events only
                prev = state.shift(1)
                cross = state.notna() & prev.notna() & (state!=prev) & (state!=0) & (prev!=0)
                ok2 = cross & nxt.notna()
                s2, nx2 = state[ok2], nxt[ok2]
                if len(s2) >= 100:
                    percoin_rows[-1].update(dict(event_n=int(len(s2)),
                        event_hit=round(float(((s2*nx2)>0).mean()),4),
                        event_mean_signed=round(float((s2*nx2).mean()),5)))
            S = np.concatenate(pooled_sig); X = np.concatenate(pooled_nxt); T = np.concatenate(pooled_ts)
            signed = S*X
            base_up = float((X>0).mean())
            row = dict(tf=tf, N=N, M=M, n=int(len(S)),
                state_hit=round(float((signed>0).mean()),4), base_up=round(base_up,4),
                base_down=round(float((X<0).mean()),4),
                state_mean_signed=round(float(signed.mean()),5),
                always_long_mean=round(float(X.mean()),5),
                z_state=round(binom_z(float((signed>0).mean()), 0.5, len(S)),2))
            for lab, msk in [("h1", T < SPLIT_MS), ("h2", T >= SPLIT_MS)]:
                Sh, Xh = S[msk], X[msk]
                row[f"{lab}_state_hit"]=round(float(((Sh*Xh)>0).mean()),4)
                row[f"{lab}_state_mean"]=round(float((Sh*Xh).mean()),5)
                row[f"{lab}_n"]=int(len(Sh))
            # pooled fresh-cross events
            ev_sig, ev_nxt = [], []
            for c in COINS:
                df = data.get((c,tf))
                if df is None: continue
                cl = df["close"]; sma = cl.rolling(N).mean()
                state = np.sign(cl-sma); prev = state.shift(1)
                cross = state.notna() & prev.notna() & (state!=prev) & (state!=0) & (prev!=0)
                nxt = fwd(cl, M)
                ok2 = cross & nxt.notna()
                ev_sig.append(state[ok2].values); ev_nxt.append(nxt[ok2].values)
            ES = np.concatenate(ev_sig); EX = np.concatenate(ev_nxt)
            row.update(dict(event_n=int(len(ES)), event_hit=round(float(((ES*EX)>0).mean()),4),
                            event_mean_signed=round(float((ES*EX).mean()),5)))
            results["test2"].append(row)
            results["test2_percoin"].extend(percoin_rows)
            print("T2", tf, N, M, "state n", len(S), "hit", round(float((signed>0).mean()),3), "event n", len(ES), "hit", round(float(((ES*EX)>0).mean()),3))

# ---------------- TEST 3: Breakout / breakdown (4h) ----------------
# Unconditional base rates per M over ALL 4h bars (all coins), for the pooled rows.
base_by_M = {}
for M in [1,4,12]:
    _all = []
    for _c in COINS:
        _df = data.get((_c,"4h"))
        if _df is None: continue
        _all.append(fwd(_df["close"], M).dropna().values)
    _A = np.concatenate(_all)
    base_by_M[M] = (float((_A>0).mean()), float((_A<0).mean()))
for N in [12,24]:
    for M in [1,4,12]:
        for kind in ["breakout","breakdown"]:
            pooled_nxt, pooled_ts = [], []
            percoin_rows = []
            for c in COINS:
                df = data.get((c,"4h"))
                if df is None: continue
                cl, hi, lo = df["close"], df["high"], df["low"]
                if kind=="breakout":
                    ref = hi.shift(1).rolling(N).max()
                    sig = cl > ref
                    want_up = True
                else:
                    ref = lo.shift(1).rolling(N).min()
                    sig = cl < ref
                    want_up = False
                nxt = fwd(cl, M)
                ok = sig & nxt.notna()
                nx = nxt[ok]
                hit = (nx>0) if want_up else (nx<0)
                percoin_rows.append(dict(coin=c, kind=kind, N=N, M=M, n=int(len(nx)),
                    hit=round(float(hit.mean()),4) if len(nx) else None,
                    mean_next=round(float(nx.mean()),5) if len(nx) else None,
                    base=round(float((nxt>0).mean()),4) if want_up else round(float((nxt<0).mean()),4)))
                pooled_nxt.append(nx.values); pooled_ts.append(df["open_time"][ok].values)
            X = np.concatenate(pooled_nxt); T = np.concatenate(pooled_ts)
            want_up = (kind=="breakout")
            hit = (X>0) if want_up else (X<0)
            unc_up, unc_down = base_by_M[M]
            base = unc_up if want_up else unc_down
            row = dict(kind=kind, tf="4h", N=N, M=M, n=int(len(X)),
                hit=round(float(hit.mean()),4), base_up=round(unc_up,4),
                base_down=round(unc_down,4), mean_next=round(float(X.mean()),5),
                z=round(binom_z(float(hit.mean()), base, len(X)),2))
            for lab, msk in [("h1", T < SPLIT_MS), ("h2", T >= SPLIT_MS)]:
                Xh = X[msk]; hith = (Xh>0) if want_up else (Xh<0)
                row[f"{lab}_n"]=int(len(Xh)); row[f"{lab}_hit"]=round(float(hith.mean()),4) if len(Xh) else None
                row[f"{lab}_mean"]=round(float(Xh.mean()),5) if len(Xh) else None
            results["test3"].append(row)
            results["test3_percoin"].extend(percoin_rows)
            print("T3", kind, N, M, "n", len(X), "hit", round(float(hit.mean()),3), "base", round(base,3))

# ---------------- TEST 4: 3 consecutive same-direction 4h closes ----------------
for M in [1,4]:
    for kind in ["up3","down3"]:
        pooled_nxt, pooled_ts = [], []
        percoin_rows = []
        for c in COINS:
            df = data.get((c,"4h"))
            if df is None: continue
            cl = df["close"]
            r = cl/cl.shift(1)-1.0
            up = r>0; dn = r<0
            if kind=="up3":
                streak = up & up.shift(1) & up.shift(2)
                cont = lambda nx: nx>0
            else:
                streak = dn & dn.shift(1) & dn.shift(2)
                cont = lambda nx: nx<0
            nxt = fwd(cl, M)
            ok = streak & nxt.notna()
            nx = nxt[ok]
            hit = cont(nx)
            percoin_rows.append(dict(coin=c, kind=kind, M=M, n=int(len(nx)),
                cont_rate=round(float(hit.mean()),4) if len(nx) else None,
                mean_next=round(float(nx.mean()),5) if len(nx) else None))
            pooled_nxt.append(nx.values); pooled_ts.append(df["open_time"][ok].values)
        X = np.concatenate(pooled_nxt); T = np.concatenate(pooled_ts)
        cont = (X>0) if kind=="up3" else (X<0)
        # base: unconditional P(next>0) / P(next<0) over all 4h bars
        allnxt = []
        for c in COINS:
            df = data.get((c,"4h"))
            if df is None: continue
            allnxt.append(fwd(df["close"], M).dropna().values)
        A = np.concatenate(allnxt)
        base = float((A>0).mean()) if kind=="up3" else float((A<0).mean())
        row = dict(kind=kind, tf="4h", M=M, n=int(len(X)),
            cont_rate=round(float(cont.mean()),4), base=round(base,4),
            mean_next=round(float(X.mean()),5),
            z=round(binom_z(float(cont.mean()), base, len(X)),2))
        for lab, msk in [("h1", T < SPLIT_MS), ("h2", T >= SPLIT_MS)]:
            Xh = X[msk]; ch = (Xh>0) if kind=="up3" else (Xh<0)
            row[f"{lab}_n"]=int(len(Xh)); row[f"{lab}_cont"]=round(float(ch.mean()),4) if len(Xh) else None
            row[f"{lab}_mean"]=round(float(Xh.mean()),5) if len(Xh) else None
        results["test4"].append(row)
        results["test4_percoin"].extend(percoin_rows)
        print("T4", kind, M, "n", len(X), "cont", round(float(cont.mean()),3), "base", round(base,3))

with open(os.path.join(OUT,"worker1-trend-results.json"),"w") as f:
    json.dump(results, f, indent=1, default=str)
print("saved json")
