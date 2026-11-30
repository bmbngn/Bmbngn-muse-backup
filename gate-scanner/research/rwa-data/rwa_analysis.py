#!/usr/bin/env python3
"""RWA stage-2 analysis: direction ML, session split, cross-venue, lead-lag, fortune-teller.
Reads ~/workspace/gate-scanner/research/rwa-data/ (stage-1 downloads, all verified on disk).
Writes rwa_analysis_results.json next to this script. No downloads of candles; Yahoo
underlying daily prices fetched free (no key) for the tracking / open-gap tests.
"""
import json, math, os, re, sys, urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/workspace/gate-scanner/research/rwa-data")
OUT = os.path.join(BASE, "rwa_analysis_results.json")
RNG = np.random.default_rng(42)
NY = ZoneInfo("America/New_York")
UTC = timezone.utc

# ---------------------------------------------------------------- universe lists
PREIPO = {"OPENAI","MOONSHOT","OURA","PREDICT","ANDURIL","NEURALINK","POLYMARKET",
          "KALSHI","SHEIN","UNITREE","ZHIPU","MINIMAX","DANGOTE","ZHIPUHKD","MINIMAXHKD"}
LEV = {"SOXL","SOXS","TQQQ","SQQQ","TQQQX","NVDL","MSTU","TMF","TBT","UVXY","TSLL",
       "AMZU","MSFU","AAPU","AGPU","AMDL","CONL","QLD","TZA","GGLL","METU","MUU","KORU",
       "SKHY","CSOPSAMSUNG2L","CSOPSKHYNIX2L","SQQQX","TQQQ2L","SPYU","SPXS","QQQU"}
BTCLINK = {"MSTR","COIN","MARA","HUT","CLSK","CORZ","IREN","CIFR","BTGO","GLXY","CRCL",
           "BLSH","BMNR","STRC","APLD","DFDVX","SBET","ETHZILLA","XXI"}
UNVERIFIED = {"FLY","FWDI","LYTE","QNT"}
FX = {"EURUSD","GBPUSD","USDBRL","USDC"}
GOLD = {"XAUT","PAXG","GLD","IAU","XAU","XAG"}
ETF_NAMES = {"QQQ","SPY","DIA","IWM","GLD","IAU","SLV","TLT","AGG","LQD","XLE","XLF",
             "XLK","XLV","XLY","XLP","XLB","XLU","XLI","XLC","XLRE","ARKK","VOO","VTI",
             "EEM","EFA","HYG","BND","SCHD","JEPI","JEPQ","SQQQ","TQQQ","SOXX","SMH",
             "IBIT","BITO","GDX","GDXJ","USO","UNG","DBC","KRE","XBI","IYR","VNQ"}
SPLIT_EVENTS = [  # documented in manifests; per-series detection below is authoritative
    ("KORU", "2026-07-13/15"), ("MUU", "2026-07-13/15"), ("SOXS", "2026-07-13/15"),
    ("MSTU", "2026-08-24"), ("KIOXIA", "2026-09-28/29"), ("INTW", "2026-10-29"),
    ("SNXX", "2026-07-27"), ("SNDK", "2026-11-19/20"), ("ANT", "2026-11-17 redefinition")]

# ---------------------------------------------------------------- load
def parse_series(s):
    if len(s) == 0:
        return pd.to_datetime(s, utc=True)
    v0 = str(s.iloc[0])
    if "T" in v0:
        return pd.to_datetime(s, utc=True)
    return pd.to_datetime(s.astype(float), unit="s", utc=True)

def load_all():
    series = {}  # (venue, base, kind) -> df indexed by UTC Timestamp, cols o,h,l,c,v
    # gate: flat csvs
    for fn in sorted(os.listdir(os.path.join(BASE, "gate"))):
        if not fn.endswith(".csv"):
            continue
        base = fn[:-len("_USDT.csv")]
        df = pd.read_csv(os.path.join(BASE, "gate", fn))
        df["t"] = parse_series(df["t"])
        series[("gate", base, "perp")] = df.set_index("t").sort_index()
    for venue in ("binance", "okx", "bitget", "kucoin", "kraken"):
        vdir = os.path.join(BASE, venue)
        if not os.path.isdir(vdir):
            continue
        for d in sorted(os.listdir(vdir)):
            f = os.path.join(vdir, d, "candles_1h.csv")
            if not os.path.isfile(f):
                continue
            m = re.match(r"(.+)_(perp|spot)$", d)
            if not m:
                continue
            base, kind = m.group(1), m.group(2)
            df = pd.read_csv(f)
            df["t"] = parse_series(df["t"])
            series[(venue, base, kind)] = df.set_index("t").sort_index()
    return series

def logret(df):
    return np.log(df["c"]).diff()

def split_mask(df):
    """True on bars whose 1h log-return exceeds +-20% (split / redefinition / crash bar)."""
    r = logret(df)
    return r.abs() > 0.20

# ---------------------------------------------------------------- universe
def build_universe(series):
    by_base = defaultdict(set)  # base -> venues
    for (v, b, k) in series:
        by_base[b].add(v)
    gate_stats = {x["name"][:-len("_USDT")]: x for x in
                  json.load(open(os.path.join(BASE, "gate-coverage-stats.json")))}
    gate_bases = {b for (v, b, k) in series if v == "gate"}
    main, flagged = [], {"preipo": [], "leveraged": [], "btc_linked": [], "unverified": [],
                         "fx": [], "short_history": []}
    for b in sorted(gate_bases):
        st = gate_stats.get(b, {})
        if b in PREIPO:
            flagged["preipo"].append(b); continue
        if b in LEV:
            flagged["leveraged"].append(b); continue
        if b in BTCLINK:
            flagged["btc_linked"].append(b); continue
        if b in UNVERIFIED:
            flagged["unverified"].append(b); continue
        if b in FX or st.get("cat") == "forex":
            flagged["fx"].append(b); continue
        if st.get("rows", 0) < 500:
            flagged["short_history"].append(b); continue
        main.append(b)
    # also count bases only on other venues
    other_only = sorted(set(by_base) - gate_bases)
    return {"union_bases": sorted(by_base), "n_union": len(by_base),
            "gate_bases": sorted(gate_bases), "n_gate": len(gate_bases),
            "main_universe": main, "n_main": len(main), "flagged": flagged,
            "other_only_bases": other_only, "n_other_only": len(other_only),
            "venues_per_base": {b: sorted(vs) for b, vs in by_base.items()}}

# ---------------------------------------------------------------- direction ML
def build_ml_rows(series, bases, venue="gate"):
    """Daily 00:00 UTC grid. Label: sign of 24h-ahead log return."""
    rows = []
    for b in bases:
        df = series.get((venue, b, "perp"))
        if df is None or len(df) < 800:
            continue
        c = df["c"].astype(float)
        lr = np.log(c).diff()
        sm = split_mask(df)
        # feature windows must be split-free
        def feat(t):
            try:
                idx = c.index.get_loc(t)
                if isinstance(idx, slice):
                    return None
                if idx < 720 or idx + 24 >= len(c):
                    return None
                win = c.iloc[idx-720:idx+25]
                if sm.iloc[idx-720:idx+25].any():
                    return None
                cc = c.iloc[idx]
                r1 = math.log(cc / c.iloc[idx-1]); r4 = math.log(cc / c.iloc[idx-4])
                r24 = math.log(cc / c.iloc[idx-24]); r168 = math.log(cc / c.iloc[idx-168])
                r720 = math.log(cc / c.iloc[idx-720])
                v24 = lr.iloc[idx-24:idx].std(); v720 = lr.iloc[idx-720:idx].std()
                hi24 = c.iloc[idx-24:idx+1].max(); lo24 = c.iloc[idx-24:idx+1].min()
                # RSI-14 on 1h closes
                d = c.iloc[idx-14:idx+1].diff().dropna()
                up = d.clip(lower=0).mean(); dn = -d.clip(upper=0).mean()
                rsi = 100 - 100 / (1 + up / dn) if dn > 0 else 100.0
                lab = math.log(c.iloc[idx+24] / cc)
                return [r1, r4, r24, r168, r720, v24 / (v720 + 1e-9), v24,
                        math.log(cc / hi24), math.log(cc / lo24), rsi / 100.0,
                        1 if lab > 0 else 0, lab, b]
            except Exception:
                return None
        midnights = df.index[(df.index.hour == 0) & (df.index.minute == 0)]
        for t in midnights:
            f = feat(t)
            if f is not None:
                rows.append([t] + f)
    cols = ["t", "r1", "r4", "r24", "r168", "r720", "vol_ratio", "vol24",
            "dist_hi", "dist_lo", "rsi", "y", "labret", "base"]
    return pd.DataFrame(rows, columns=cols)

def eval_model(Xtr, ytr, Xte, yte):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import roc_auc_score, accuracy_score
    from sklearn.pipeline import make_pipeline
    import xgboost as xgb
    out = {}
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=1.0))
    lr.fit(Xtr, ytr)
    p = lr.predict_proba(Xte)[:, 1]
    out["logreg_auc"] = float(roc_auc_score(yte, p))
    out["logreg_acc"] = float(accuracy_score(yte, p > 0.5))
    x = xgb.XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                          subsample=0.8, colsample_bytree=0.8, random_state=42,
                          eval_metric="logloss")
    x.fit(Xtr, ytr)
    p2 = x.predict_proba(Xte)[:, 1]
    out["xgb_auc"] = float(roc_auc_score(yte, p2))
    out["xgb_acc"] = float(accuracy_score(yte, p2 > 0.5))
    # bootstrap CI on the better of the two (logreg, pre-registered simple model)
    yte = np.asarray(yte); p = np.asarray(p)
    boots = []
    for _ in range(200):
        idx = RNG.integers(0, len(yte), len(yte))
        if len(np.unique(yte[idx])) < 2:
            continue
        boots.append(roc_auc_score(yte[idx], p[idx]))
    out["logreg_auc_ci"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    out["base_rate_up"] = float(np.mean(yte))
    out["majority_acc"] = float(max(np.mean(yte), 1 - np.mean(yte)))
    out["n_test"] = int(len(yte))
    return out

def direction_ml(series, main, venue):
    df = build_ml_rows(series, main, venue)
    feats = ["r1", "r4", "r24", "r168", "r720", "vol_ratio", "vol24", "dist_hi", "dist_lo", "rsi"]
    res = {"n_rows": len(df), "n_assets": df["base"].nunique() if len(df) else 0,
           "date_range": [str(df["t"].min()), str(df["t"].max())] if len(df) else []}
    # single split: train t <= 2026-10-30, test t >= 2026-11-01 (48h purge gap)
    tr = df[df["t"] < "2026-10-30"]
    te = df[df["t"] >= "2026-11-01"]
    res["split"] = {"n_train": len(tr), "n_test": len(te)}
    if len(tr) > 500 and len(te) > 200:
        res["single_split"] = eval_model(tr[feats], tr["y"], te[feats], te["y"])
    # purged walk-forward: expanding train, test windows Nov 1-7, 8-14, 15-21, 22-27
    folds = []
    for s, e in [("2026-11-01", "2026-11-08"), ("2026-11-08", "2026-11-15"),
                ("2026-11-15", "2026-11-22"), ("2026-11-22", "2026-11-28")]:
        trf = df[df["t"] < pd.Timestamp(s, tz="UTC") - pd.Timedelta(days=2)]
        tef = df[(df["t"] >= s) & (df["t"] < e)]
        if len(trf) > 500 and len(tef) > 100:
            r = eval_model(trf[feats], trf["y"], tef[feats], tef["y"])
            r["window"] = f"{s}..{e}"
            folds.append(r)
    res["walk_forward"] = folds
    # per-category on the single split
    cats = {}
    gate_stats = {x["name"][:-len("_USDT")]: x for x in
                  json.load(open(os.path.join(BASE, "gate-coverage-stats.json")))}
    def catof(b):
        if b in GOLD:
            return "gold"
        if b in ETF_NAMES:
            return "etf"
        return gate_stats.get(b, {}).get("cat", "stocks")
    te2 = te.copy(); te2["cat"] = te2["base"].map(catof)
    tr2 = tr.copy(); tr2["cat"] = tr2["base"].map(catof)
    for cat in ("stocks", "etf", "gold", "indices"):
        trc, tec = tr2[tr2["cat"] == cat], te2[te2["cat"] == cat]
        if len(trc) > 300 and len(tec) > 100:
            cats[cat] = eval_model(trc[feats], trc["y"], tec[feats], tec["y"])
    res["per_category"] = cats
    return res, df

# ---------------------------------------------------------------- session split
def session_analysis(series, main):
    """Market hours = weekday bars opening 09:00-15:00 ET (session 09:30-16:00 ET).
    The 09:00 bar straddles the open by 30 min; noted, not hidden."""
    stats = {"market": [], "off": []}
    per_asset = []
    overnight_rows = []
    for b in main:
        df = series.get(("gate", b, "perp"))
        if df is None or len(df) < 500:
            continue
        lr = np.log(df["c"].astype(float)).diff()
        sm = split_mask(df)
        lr = lr.mask(sm)
        ny = df.index.tz_convert(NY)
        is_mkt = np.asarray((ny.dayofweek < 5) & (ny.hour >= 9) & (ny.hour <= 15))
        m, o = lr[is_mkt], lr[~is_mkt]
        m = m.dropna(); o = o.dropna()
        stats["market"].append((len(m), float(m.abs().mean()), float(m.std()),
                                float((m ** 2).sum())))
        stats["off"].append((len(o), float(o.abs().mean()), float(o.std()),
                             float((o ** 2).sum())))
        # 1h momentum within same session (consecutive bars both market / both off)
        lr_s = lr.dropna()
        ny_s = df.index.tz_convert(NY)
        # overnight vs intraday per calendar day (NY date of the 16:00 close)
        c = df["c"].astype(float)
        # close at 16:00 ET = close of bar opening 15:00 ET; open 09:30 ~ open of 09:00 bar
        try:
            daily = {}
            for t, row in df.iterrows():
                nt = t.tz_convert(NY)
                key = nt.date()
                if nt.hour == 9:
                    daily.setdefault(key, {})["open0930"] = row["o"]
                if nt.hour == 15:
                    daily.setdefault(key, {})["close1600"] = row["c"]
                if nt.hour == 8:
                    daily.setdefault(key, {})["close0900"] = row["c"]
            days = sorted(daily)
            for i in range(1, len(days)):
                d0, d1 = days[i-1], days[i]
                if (d1 - d0).days > 3:
                    continue
                a, bb = daily[d0], daily[d1]
                if "close1600" in a and "open0930" in bb and "close1600" in bb and "close0900" in bb:
                    intra = math.log(bb["close1600"] / bb["open0930"])
                    over = math.log(bb["close0900"] / a["close1600"])
                    # intraday prev day
                    prev_intra = math.log(a["close1600"] / a["open0930"]) if "open0930" in a else np.nan
                    overnight_rows.append({"base": b, "date": str(d1),
                                           "overnight": over, "intraday": intra,
                                           "prev_intraday": prev_intra})
        except Exception:
            pass
        per_asset.append(b)
    def agg(lst):
        n = sum(x[0] for x in lst)
        wmean_abs = sum(x[0]*x[1] for x in lst) / n
        var = sum(x[0]*x[2]**2 for x in lst) / n
        sq = sum(x[3] for x in lst)
        return {"n_bars": int(n), "mean_abs_1h_ret": wmean_abs,
                "std_1h_ret": math.sqrt(var), "sum_sq_ret": sq}
    mk, off = agg(stats["market"]), agg(stats["off"])
    tot = mk["sum_sq_ret"] + off["sum_sq_ret"]
    ov = pd.DataFrame(overnight_rows)
    ov = ov[np.abs(ov["overnight"]) < 0.20]
    ov = ov[np.abs(ov["intraday"]) < 0.20]
    out = {"market": mk, "off_hours": off,
           "market_share_of_variance": mk["sum_sq_ret"] / tot if tot else None,
           "market_share_of_bars": mk["n_bars"] / (mk["n_bars"] + off["n_bars"]),
           "n_assets": len(per_asset)}
    if len(ov) > 50:
        out["overnight_vs_intraday"] = {
            "n_days": len(ov),
            "overnight_std": float(ov["overnight"].std()),
            "intraday_std": float(ov["intraday"].std()),
            "overnight_mean_abs": float(ov["overnight"].abs().mean()),
            "intraday_mean_abs": float(ov["intraday"].abs().mean()),
            "corr_overnight_next_intraday": float(ov["overnight"].corr(ov["intraday"])),
            "corr_prev_intraday_overnight": float(ov["prev_intraday"].corr(ov["overnight"])),
            "sign_agree_overnight_intraday": float(np.mean(np.sign(ov["overnight"]) == np.sign(ov["intraday"])))}
    return out, ov

# ---------------------------------------------------------------- Yahoo underlying
YAHOO_TICKERS = ["AAPL", "AMD", "AMZN", "COIN", "GOOGL", "META", "MSFT", "MSTR",
                 "NVDA", "QQQ", "SPY", "SQQQ", "TSLA", "GLD", "IAU", "DIA", "NFLX",
                 "JPM", "AVGO", "PLTR", "HOOD", "MU", "ORCL", "CRM", "ADBE", "INTC",
                 "BA", "DIS", "XOM", "TLT"]

def fetch_yahoo(tickers):
    out = {}
    for tk in tickers:
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}"
               f"?range=2y&interval=1d")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.load(r)
            res = j["chart"]["result"][0]
            ts = res["timestamp"]
            q = res["indicators"]["quote"][0]
            adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
            rows = []
            for i, t in enumerate(ts):
                if q["close"][i] is None:
                    continue
                rows.append({"date": datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d"),
                             "o": q["open"][i], "c": q["close"][i],
                             "adj": adj[i] if adj else q["close"][i]})
            out[tk] = rows
        except Exception as e:
            out[tk] = {"error": str(e)}
    return out

def tracking_analysis(series, main, yahoo):
    """Token 16:00 ET close vs underlying daily close; token overnight vs underlying open gap."""
    rows = []
    for tk, data in yahoo.items():
        if not isinstance(data, list) or tk not in main:
            continue
        df = series.get(("gate", tk, "perp"))
        if df is None:
            continue
        und = pd.DataFrame(data).set_index("date")
        und.index = pd.to_datetime(und.index)
        # token close at 16:00 ET per NY date, and 09:00 ET close per NY date
        tok1600, tok0900 = {}, {}
        for t, row in df.iterrows():
            nt = t.tz_convert(NY)
            if nt.hour == 15:  # bar closes 16:00 ET
                tok1600[nt.date()] = row["c"]
            if nt.hour == 8:   # bar closes 09:00 ET
                tok0900[nt.date()] = row["c"]
        recs = []
        for d, c1600 in sorted(tok1600.items()):
            dd = pd.Timestamp(d)
            if dd.tzinfo is None:
                dd = dd.tz_localize(UTC)
            if dd.normalize() in und.index:
                u = und.loc[dd.normalize()]
                recs.append({"date": str(dd.date()), "tok1600": c1600,
                             "und_close": u["c"], "und_open": u["o"]})
        if len(recs) < 10:
            continue
        r = pd.DataFrame(recs)
        r["tok_ret"] = np.log(r["tok1600"]).diff()
        r["und_ret"] = np.log(r["und_close"]).diff()
        r["premium"] = r["tok1600"] / r["und_close"] - 1
        # overnight: token 16:00 -> next day 09:00 vs underlying open gap
        gaps = []
        for i in range(len(r) - 1):
            d0 = pd.Timestamp(r.iloc[i]["date"]).date()
            d1 = pd.Timestamp(r.iloc[i+1]["date"]).date()
            if (d1 - d0).days > 3 or d1 not in tok0900:
                continue
            over = math.log(tok0900[d1] / r.iloc[i]["tok1600"])
            gap = math.log(r.iloc[i+1]["und_open"] / r.iloc[i]["und_close"])
            gaps.append({"overnight_tok": over, "gap_und": gap,
                         "und_next_intraday": math.log(r.iloc[i+1]["und_close"] / r.iloc[i+1]["und_open"])})
        g = pd.DataFrame(gaps)
        g = g[np.abs(g["overnight_tok"]) < 0.10]
        rec = {"ticker": tk, "n_days": len(r),
               "corr_daily_ret": float(r["tok_ret"].corr(r["und_ret"])),
               "premium_mean_pct": float(r["premium"].mean() * 100),
               "premium_std_pct": float(r["premium"].std() * 100)}
        if len(g) > 10:
            rec.update({"n_gaps": len(g),
                        "corr_overnight_gap": float(g["overnight_tok"].corr(g["gap_und"])),
                        "corr_overnight_next_intraday_und": float(g["overnight_tok"].corr(g["und_next_intraday"])),
                        "corr_gap_next_intraday_und": float(g["gap_und"].corr(g["und_next_intraday"]))})
        rows.append(rec)
    return rows

# ---------------------------------------------------------------- cross-check
def cross_check(series, main):
    """Per-base close comparison across venues on common 1h timestamps (perps preferred)."""
    per_base, all_diffs = [], []
    last_close = {}
    for b in sorted(set(main) | set(BTCLINK) | set(LEV)):
        frames = {}
        for (v, bb, k), df in series.items():
            if bb == b and k == "perp":
                frames[v] = df["c"].astype(float)
        if len(frames) < 2:
            continue
        common = None
        for s in frames.values():
            common = s.index if common is None else common.intersection(s.index)
        if common is None or len(common) < 100:
            continue
        mat = pd.DataFrame({v: frames[v].reindex(common) for v in frames})
        med = mat.median(axis=1)
        diff = (mat.sub(med, axis=0)).div(med, axis=0).abs() * 100  # % vs cross-venue median
        # last-bar spot check 2026-11-27T23:00Z
        t_last = pd.Timestamp("2026-11-27T23:00:00Z")
        if t_last in mat.index:
            lc = mat.loc[t_last]
            last_close[b] = {"max_pct_vs_median": float((lc / lc.median() - 1).abs().max() * 100),
                             "venues": sorted(frames)}
        rec = {"base": b, "venues": sorted(frames), "n_common": int(len(common)),
               "median_abs_diff_pct": float(diff.median().median()),
               "p95_abs_diff_pct": float(diff.quantile(0.95).max()),
               "max_abs_diff_pct": float(diff.max().max()),
               "frac_bars_gt_0.5pct": float((diff > 0.5).any(axis=1).mean())}
        per_base.append(rec)
        all_diffs.append(diff.values.ravel())
    all_d = np.concatenate(all_diffs) if all_diffs else np.array([])
    return {"n_bases_compared": len(per_base),
            "overall_median_abs_diff_pct": float(np.median(all_d)) if len(all_d) else None,
            "overall_p95_abs_diff_pct": float(np.percentile(all_d, 95)) if len(all_d) else None,
            "overall_max_abs_diff_pct": float(np.max(all_d)) if len(all_d) else None,
            "last_close_2026-11-27T23Z": {
                "n_bases": len(last_close),
                "median_max_pct_vs_median": float(np.median([v["max_pct_vs_median"] for v in last_close.values()])) if last_close else None,
                "worst": sorted(((v["max_pct_vs_median"], k) for k, v in last_close.items()), reverse=True)[:10]},
            "worst_bases_by_max": sorted(per_base, key=lambda r: -r["max_abs_diff_pct"])[:10],
            "worst_bases_by_median": sorted(per_base, key=lambda r: -r["median_abs_diff_pct"])[:10],
            "per_base": per_base}

# ---------------------------------------------------------------- lead-lag + fortune-teller
def venue_returns(series, bases, min_overlap=500):
    """Return dict base -> DataFrame of 1h log returns per venue (perp), split-cleaned."""
    out = {}
    for b in bases:
        frames = {}
        for (v, bb, k), df in series.items():
            if bb == b and k == "perp":
                r = np.log(df["c"].astype(float)).diff()
                r = r.mask(split_mask(df))
                frames[v] = r
        if len(frames) < 2:
            continue
        mat = pd.DataFrame(frames)
        mat = mat.dropna(how="all")
        # keep only timestamps where >=2 venues have a return
        mat = mat[mat.notna().sum(axis=1) >= 2]
        if len(mat) >= min_overlap:
            out[b] = mat
    return out

def lead_lag(mats):
    """Cross-corr of venue returns at lags -2..+2. Lag +k: corr(ret_A(t), ret_B(t+k)),
    i.e. +k>0 means A leads B."""
    venues = ["gate", "binance", "okx", "bitget", "kucoin"]
    pooled = defaultdict(list)   # (A,B,lag) -> list of per-asset corrs
    per_asset_best = []
    for b, mat in mats.items():
        for A in venues:
            for B in venues:
                if A == B or A not in mat or B not in mat:
                    continue
                a = mat[A]; bb = mat[B]
                for lag in (-2, -1, 0, 1, 2):
                    s = bb.shift(-lag)  # B at t+lag aligned to A at t
                    pair = pd.DataFrame({"a": a, "b": s}).dropna()
                    if len(pair) > 200:
                        pooled[(A, B, lag)].append(float(pair["a"].corr(pair["b"])))
        # per-asset: which venue leads? mean lag+1 minus lag-1 cross-corr vs others
        lead_scores = {}
        for A in venues:
            if A not in mat:
                continue
            fwd, bwd = [], []
            for B in venues:
                if B == A or B not in mat:
                    continue
                pair = pd.DataFrame({"a": mat[A], "b": mat[B].shift(-1)}).dropna()
                if len(pair) > 200:
                    fwd.append(pair["a"].corr(pair["b"]))
                pair2 = pd.DataFrame({"a": mat[A], "b": mat[B].shift(1)}).dropna()
                if len(pair2) > 200:
                    bwd.append(pair2["a"].corr(pair2["b"]))
            if fwd and bwd:
                lead_scores[A] = float(np.mean(fwd) - np.mean(bwd))
        if lead_scores:
            per_asset_best.append({"base": b, "lead_scores": lead_scores,
                                   "leader": max(lead_scores, key=lead_scores.get)})
    table = {}
    for (A, B, lag), vals in sorted(pooled.items()):
        table[f"{A}->{B}@lag{lag:+d}"] = {"mean_corr": float(np.mean(vals)),
                                          "n_assets": len(vals)}
    leaders = Counter(x["leader"] for x in per_asset_best)
    return {"n_bases": len(mats), "table": table, "leader_counts": dict(leaders),
            "per_asset": per_asset_best}

def fortune_teller(mats):
    """Target: next-bar return of the cross-venue median close. Predictor: venue return
    at bar t (bar CLOSES at t; target bar is (t, t+1]). Train <=2026-10-31, test Nov.
    Leakage checks: shifted predictor (t-1), contemporaneous control, leaky demo."""
    venues = ["gate", "binance", "okx", "bitget", "kucoin"]
    # build pooled panel: for each base, target = median return across venues at t+1
    panels = []
    for b, mat in mats.items():
        med = mat.median(axis=1)
        panel = pd.DataFrame({"target_next": med.shift(-1), "target_now": med})
        for v in venues:
            if v in mat:
                panel[f"ret_{v}"] = mat[v]
        panel["base"] = b
        panels.append(panel)
    P = pd.concat(panels).dropna()
    P = P.reset_index().rename(columns={"index": "t"})
    P["t"] = pd.to_datetime(P["t"], utc=True)
    tr = P[P["t"] < "2026-11-01"]
    te = P[P["t"] >= "2026-11-01"]
    res = {"n_train": len(tr), "n_test": len(te),
           "target_next_std_test": float(te["target_next"].std()) if len(te) else None}
    def corr(x, y):
        d = pd.DataFrame({"x": x, "y": y}).dropna()
        return float(d["x"].corr(d["y"])) if len(d) > 50 else None
    # honest test: venue return at t -> median return at t+1
    for v in venues:
        col = f"ret_{v}"
        if col not in te:
            continue
        res[f"honest_{v}_corr_test"] = corr(te[col], te["target_next"])
        res[f"honest_{v}_corr_train"] = corr(tr[col], tr["target_next"])
    # leakage check 1: shifted predictor (t-1 return -> target t+1): honest signal at 2-bar
    # horizon should be ~0; if the t predictor worked only via misalignment this also dies.
    for v in venues:
        col = f"ret_{v}"
        if col not in te:
            continue
        shifted = P.copy()
        shifted[col] = shifted.groupby("base")[col].shift(1)
        sh_te = shifted[shifted["t"] >= "2026-11-01"]
        res[f"shifted1_{v}_corr_test"] = corr(sh_te[col], sh_te["target_next"])
    # leakage check 2: contemporaneous control — partial out target_now + other venues' t
    from sklearn.linear_model import LinearRegression
    preds = [f"ret_{v}" for v in venues if f"ret_{v}" in te]
    if len(preds) >= 2 and len(te) > 500:
        for v in venues:
            col = f"ret_{v}"
            if col not in te:
                continue
            others = [p for p in preds if p != col] + ["target_now"]
            # residualize predictor and target on the controls (test set, in-sample control)
            m1 = LinearRegression().fit(te[others], te[col])
            m2 = LinearRegression().fit(te[others], te["target_next"])
            rp = te[col] - m1.predict(te[others])
            rt = te["target_next"] - m2.predict(te[others])
            res[f"partial_{v}_corr_test"] = corr(rp, rt)
    # leakage check 3: stale bars — fraction of zero 1h returns per venue (test window)
    stale = {}
    for v in venues:
        col = f"ret_{v}"
        if col in te:
            stale[v] = float((te[col].abs() < 1e-12).mean())
    res["stale_zero_return_frac_test"] = stale
    # leaky demo (labelled as leakage): same-bar predictor -> same-bar target
    for v in venues:
        col = f"ret_{v}"
        if col in te:
            res[f"LEAKY_samebar_{v}_corr_test"] = corr(te[col], te["target_now"])
    # multivariate honest model, train/test
    if len(preds) >= 2 and len(tr) > 500 and len(te) > 200:
        m = LinearRegression().fit(tr[preds], tr["target_next"])
        pred = m.predict(te[preds])
        res["multivariate_R2_test"] = float(1 - np.var(te["target_next"] - pred) / np.var(te["target_next"]))
        res["multivariate_coefs"] = {p: float(c) for p, c in zip(preds, m.coef_)}
    return res

# ---------------------------------------------------------------- main
def main():
    print("loading...", flush=True)
    series = load_all()
    print(f"loaded {len(series)} series", flush=True)
    uni = build_universe(series)
    print("universe:", uni["n_union"], "bases; main:", uni["n_main"], flush=True)
    main = uni["main_universe"]
    results = {"universe": uni,
               "total_series": len(series),
               "total_rows": int(sum(len(df) for df in series.values())),
               "split_events_documented": SPLIT_EVENTS}
    # split-bar counts (detected, authoritative)
    det = []
    for (v, b, k), df in series.items():
        n = int(split_mask(df).sum())
        if n:
            det.append({"venue": v, "base": b, "kind": k, "n_split_bars": n})
    results["detected_split_bars"] = det
    print("direction ML (gate)...", flush=True)
    res_g, _ = direction_ml(series, main, "gate")
    results["direction_ml_gate"] = res_g
    print("direction ML (binance, robustness)...", flush=True)
    res_b, _ = direction_ml(series, main, "binance")
    results["direction_ml_binance"] = res_b
    print("session split...", flush=True)
    sess, ov = session_analysis(series, main)
    results["session"] = sess
    print("yahoo underlying...", flush=True)
    yahoo = fetch_yahoo(YAHOO_TICKERS)
    results["yahoo_fetch"] = {t: ("ok" if isinstance(d, list) else d)
                              for t, d in yahoo.items()}
    with open(os.path.join(BASE, "yahoo_underlying.json"), "w") as f:
        json.dump(yahoo, f)
    trk = tracking_analysis(series, main, yahoo)
    results["tracking"] = trk
    print("cross-check...", flush=True)
    results["cross_check"] = cross_check(series, main)
    print("lead-lag / fortune-teller...", flush=True)
    mats = venue_returns(series, main, min_overlap=500)
    results["lead_lag"] = lead_lag(mats)
    results["fortune_teller"] = fortune_teller(mats)
    results["leadlag_n_bases"] = len(mats)
    with open(OUT, "w") as f:
        json.dump(results, f, indent=1, default=str)
    print("WROTE", OUT, flush=True)
    print(json.dumps({k: results[k] for k in
                      ("direction_ml_gate", "direction_ml_binance", "session")}, indent=1, default=str))

if __name__ == "__main__":
    main()
