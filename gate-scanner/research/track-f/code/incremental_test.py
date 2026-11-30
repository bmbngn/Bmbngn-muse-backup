#!/usr/bin/env python3
"""Track F1 — incremental test: do Elon/Trump post activity + VADER sentiment
add OUT-OF-SAMPLE value over the price-only scanner ensemble?

FIXED DEFINITIONS (written before running):
- Price data: 1h Binance spot klines, BTC/ETH/BNB/PEPE/SOL/LINK, from
  ~/workspace/gate-scanner/research/data/{coin}_klines1h/ (same as harness).
  Price features = the scanner's exact 10 (harness.scanner_features).
  Rows i in [72, n-25): y24 = 1 if close[i+24] > close[i] (primary);
  y1h = 1 if close[i+1] > close[i] (secondary, intraday).
- Tweet features: from tweets/features/tweet_arrays.npz (see
  build_tweet_features.py). At prediction time t (bar close) use ONLY posts
  with ts in (t-24h, t] or (t-1h, t] — strictly past, no lookahead.
  Per account a in {elon, trump}:
    cnt24_a, cnt1h_a, crypto_cnt24_a, crypto_cnt1h_a,
    sent24_a (mean VADER compound, 0 if empty),
    crypto_sent24_a, sent1h_a.
  Pooled: tot_cnt24, tot_cnt1h, tot_sent24, tot_crypto_cnt24.
- Feature sets (all include the 10 price features):
    A price-only (baseline, rerun here for exact comparability)
    B activity: + elon_cnt24, elon_cnt1h, elon_crypto_cnt24,
                trump_cnt24, trump_cnt1h, trump_crypto_cnt24,
                tot_cnt24, tot_cnt1h
    C activity+sentiment: B + elon_sent24, elon_crypto_sent24,
                trump_sent24, tot_sent24
    D crypto-only: + elon_crypto_cnt24, elon_crypto_cnt1h,
                elon_crypto_sent24, trump_crypto_cnt24, trump_crypto_sent24
- Protocol: harness protocol B (expanding folds b in 0.50..0.90, test = next
  10%), variant purge24 (train rows end >=48h before test start), same
  ensemble (XGB+LGBM+LogReg soft vote, seeds fixed), per coin, pooled AUC
  with 500-bootstrap CI. Incremental AUC = paired bootstrap CI of
  (AUC_set - AUC_base) over pooled OOS rows (500 resamples, seed 0).
- Magnitude: Ridge (alpha=1.0, standardized) predicting |ret24| and ret24,
  same folds/purge; report pooled OOS R^2 per set and RMSE vs the
  yesterday-|ret| baseline for |ret24|.
- Pass bar (harness rules): pooled purged AUC > 0.53 AND incremental AUC CI
  excludes 0, or incremental R^2 clearly > 0 for magnitude. DSR computed
  only if a set passes (daily 00:00 UTC grid, +/-1, 24h hold, equal weight,
  >=4 coins, net of 0.15% per round trip, DSR at N=50/200).
- RAM-light: coin by coin; only OOS predictions retained.
"""
import os, sys, json, math, time
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/validation-harness"))
import harness as H

BASE = os.path.expanduser("~/workspace/gate-scanner/research/track-f")
FEAT = os.path.join(BASE, "tweets", "features")
OUT = os.path.join(BASE, "tweets")
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK"]
FOLDS_B = [0.50, 0.60, 0.70, 0.80, 0.90]

def log(*a, **kw):
    print(*a, flush=True)

# ---------------------------------------------------------------- tweet window features
def window_feats(times_s, arr):
    """times_s: int64 epoch seconds of bar closes (n,).
    arr: dict with per-account ts/compound/crypto sorted arrays.
    Returns DataFrame of tweet features (float32)."""
    n = len(times_s)
    feats = {}
    per_acct = {}
    for acct in ("elon", "trump"):
        ts = arr[f"{acct}_ts"]
        comp = arr[f"{acct}_compound"].astype(np.float64)
        cry = arr[f"{acct}_crypto"]
        csum = np.concatenate([[0.0], np.cumsum(comp)])
        csum_c = np.concatenate([[0.0], np.cumsum(np.where(cry, comp, 0.0))])
        ccount = np.concatenate([[0], np.cumsum(cry.astype(np.int64))])
        for hours, tag in ((24, "24"), (1, "1h")):
            lo = np.searchsorted(ts, times_s - hours * 3600, side="right")
            hi = np.searchsorted(ts, times_s, side="right")
            cnt = (hi - lo).astype(np.float64)
            s = csum[hi] - csum[lo]
            mean = np.where(cnt > 0, s / np.maximum(cnt, 1), 0.0)
            ccnt = (ccount[hi] - ccount[lo]).astype(np.float64)
            cs = csum_c[hi] - csum_c[lo]
            cmean = np.where(ccnt > 0, cs / np.maximum(ccnt, 1), 0.0)
            per_acct[(acct, tag)] = (cnt, ccnt, mean, cmean)
        feats[f"{acct}_cnt24"] = per_acct[(acct, "24")][0]
        feats[f"{acct}_cnt1h"] = per_acct[(acct, "1h")][0]
        feats[f"{acct}_crypto_cnt24"] = per_acct[(acct, "24")][1]
        feats[f"{acct}_crypto_cnt1h"] = per_acct[(acct, "1h")][1]
        feats[f"{acct}_sent24"] = per_acct[(acct, "24")][2]
        feats[f"{acct}_crypto_sent24"] = per_acct[(acct, "24")][3]
        feats[f"{acct}_sent1h"] = per_acct[(acct, "1h")][2]
    feats["tot_cnt24"] = feats["elon_cnt24"] + feats["trump_cnt24"]
    feats["tot_cnt1h"] = feats["elon_cnt1h"] + feats["trump_cnt1h"]
    feats["tot_crypto_cnt24"] = feats["elon_crypto_cnt24"] + feats["trump_crypto_cnt24"]
    feats["tot_sent24"] = np.where(
        feats["tot_cnt24"] > 0,
        (feats["elon_sent24"] * feats["elon_cnt24"] +
         feats["trump_sent24"] * feats["trump_cnt24"]) / np.maximum(feats["tot_cnt24"], 1),
        0.0)
    return pd.DataFrame(feats, dtype=np.float32)

SETS = {
    "A": [],
    "B": ["elon_cnt24", "elon_cnt1h", "elon_crypto_cnt24",
          "trump_cnt24", "trump_cnt1h", "trump_crypto_cnt24",
          "tot_cnt24", "tot_cnt1h"],
    "C": ["elon_cnt24", "elon_cnt1h", "elon_crypto_cnt24",
          "trump_cnt24", "trump_cnt1h", "trump_crypto_cnt24",
          "tot_cnt24", "tot_cnt1h",
          "elon_sent24", "elon_crypto_sent24", "trump_sent24", "tot_sent24"],
    "D": ["elon_crypto_cnt24", "elon_crypto_cnt1h", "elon_crypto_sent24",
          "trump_crypto_cnt24", "trump_crypto_sent24"],
}

def paired_incr_auc(y, p_base, p_set, n_boot=500, seed=0):
    rng = np.random.default_rng(seed)
    diffs = []
    n = len(y)
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(np.unique(y[idx])) < 2:
            continue
        diffs.append(H._auc_rank(y[idx], p_set[idx]) - H._auc_rank(y[idx], p_base[idx]))
    diffs = np.array(diffs)
    return float(np.mean(diffs)), float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))

def ridge_oos(X, y, times, folds, variant="purge24"):
    """Purged walk-forward Ridge OOS predictions (standardized inside fit)."""
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    n = len(X)
    oof = np.full(n, np.nan)
    embargo = H.VARIANTS[variant]
    Xv = X.to_numpy(dtype=np.float64)
    yv = y.to_numpy(dtype=np.float64)
    for b in folds:
        s = int(n * b)
        e = min(n, s + int(n * 0.10))
        if e - s < 100:
            continue
        T_s = times.iloc[s]
        mask = np.arange(n) < s
        if embargo is not None:
            cutoff = T_s - pd.Timedelta(hours=24 + embargo)
            mask = mask & ((times <= cutoff).to_numpy() | (np.arange(n) >= s))
        m = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
        m.fit(Xv[mask], yv[mask])
        oof[s:e] = m.predict(Xv[s:e])
    return oof

def r2_oos(y, p):
    m = ~np.isnan(p)
    yv, pv = y.to_numpy(dtype=float)[m], p[m]
    ss_res = float(((yv - pv) ** 2).sum())
    ss_tot = float(((yv - yv.mean()) ** 2).sum())
    rmse = float(np.sqrt(ss_res / len(yv)))
    return float(1 - ss_res / ss_tot), rmse, int(m.sum())

def main():
    t0 = time.time()
    arr = dict(np.load(os.path.join(FEAT, "tweet_arrays.npz")))
    results = {"feature_sets": SETS, "direction_24h": {}, "direction_1h": {},
               "magnitude": {}, "notes": []}
    # ---- load price frames once, build tweet features per coin ----
    frames = {}
    for coin in COINS:
        df = H.load_klines(coin)
        X, y, ret24, times, closes = H.scanner_features(df)
        # 1h label: close[i+1] > close[i]; rows i in [72, n-2)
        c = df["close"]
        ret1 = c.shift(-1) / c - 1
        y1h = (ret1 > 0).astype(int)
        idx1 = np.arange(72, len(df) - 1)
        # align tweet features to the scanner frame rows
        # epoch seconds, resolution-independent (see build script note)
        times_s = (times - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().to_numpy(dtype=np.int64)
        tw = window_feats(times_s, arr)
        assert 10 < tw["elon_cnt24"].mean() < 500, tw["elon_cnt24"].mean()
        assert 1 < tw["trump_cnt24"].mean() < 200, tw["trump_cnt24"].mean()
        assert len(tw) == len(X)
        frames[coin] = {"X": X, "y": y, "ret24": ret24, "times": times,
                        "close": closes, "tw": tw,
                        "y1h": y1h.iloc[idx1].reset_index(drop=True),
                        "ret1": ret1.iloc[idx1].reset_index(drop=True),
                        "times1h": df["close_time"].iloc[idx1].reset_index(drop=True),
                        "absret24": ret24.abs()}
        log(f"{coin}: rows={len(X)} {times.iloc[0]} -> {times.iloc[-1]} "
            f"pos24={y.mean():.3f} pos1h={frames[coin]['y1h'].mean():.3f} "
            f"elon_cnt24 mean={tw['elon_cnt24'].mean():.1f} "
            f"trump_cnt24 mean={tw['trump_cnt24'].mean():.1f}", flush=True)
    # ---- direction 24h, sets A-D ----
    oos24 = {}  # (set, coin) -> (idx, p, y)
    for sname, extra in SETS.items():
        pooled_y, pooled_p = [], []
        per_coin = {}
        for coin in COINS:
            fr = frames[coin]
            X = pd.concat([fr["X"], fr["tw"][extra]], axis=1) if extra else fr["X"]
            out, _acct = H.run_wf(X, fr["y"], fr["times"], FOLDS_B, "purge24")
            ys, ps, idxs = [], [], []
            for _fi, idx, p in out:
                ys.append(fr["y"].to_numpy()[idx]); ps.append(p); idxs.append(idx)
            y_c = np.concatenate(ys); p_c = np.concatenate(ps); i_c = np.concatenate(idxs)
            oos24[(sname, coin)] = (i_c, p_c, y_c)
            per_coin[coin] = H.summarize(y_c, p_c)
            pooled_y.append(y_c); pooled_p.append(p_c)
        y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
        pooled = H.summarize(y_p, p_p)
        days = set()
        for coin in COINS:
            fr = frames[coin]
            for b in FOLDS_B:
                s = int(len(fr["X"]) * b); e = min(len(fr["X"]), s + int(len(fr["X"]) * 0.10))
                days |= set(fr["times"].iloc[s:e].dt.date)
        pooled["test_days"] = len(days)
        results["direction_24h"][sname] = {"per_coin": per_coin, "pooled": pooled}
        log(f"24h set {sname}: POOLED auc={pooled['auc']:.3f} "
            f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
            f"base={pooled['baseline']:.3f} n={pooled['n']} days={pooled['test_days']} "
            f"({time.time()-t0:.0f}s)", flush=True)
    # paired incremental AUC vs A (pooled OOS rows)
    yA = np.concatenate([oos24[("A", c)][2] for c in COINS])
    pA = np.concatenate([oos24[("A", c)][1] for c in COINS])
    for sname in ("B", "C", "D"):
        pS = np.concatenate([oos24[(sname, c)][1] for c in COINS])
        d, lo, hi = paired_incr_auc(yA, pA, pS)
        results["direction_24h"][sname]["incr_auc_vs_A"] = {
            "mean": d, "lo": lo, "hi": hi}
        log(f"24h INCREMENTAL {sname} vs A: dAUC={d:+.4f} [{lo:+.4f},{hi:+.4f}]", flush=True)
    np.savez(os.path.join(OUT, "oos_24h.npz"), **{
        f"{s}_{c}_p": oos24[(s, c)][1] for s in SETS for c in COINS} | {
        f"{s}_{c}_y": oos24[(s, c)][2] for s in SETS for c in COINS} | {
        f"{s}_{c}_idx": oos24[(s, c)][0] for s in SETS for c in COINS})
    # ---- direction 1h (secondary), sets A-D ----
    oos1 = {}
    for sname, extra in SETS.items():
        pooled_y, pooled_p = [], []
        for coin in COINS:
            fr = frames[coin]
            nX = len(fr["X"])
            # X rows and y1h/times1h positions all map to bar 72+j; truncate the
            # longer 1h series to len(X) so run_wf's purge mask aligns.
            y1 = fr["y1h"].iloc[:nX].reset_index(drop=True)
            t1 = fr["times1h"].iloc[:nX].reset_index(drop=True)
            X = pd.concat([fr["X"], fr["tw"][extra]], axis=1) if extra else fr["X"]
            out, _a = H.run_wf(X, y1, t1, FOLDS_B, "purge24")
            ys, ps, idxs = [], [], []
            for _fi, idx, p in out:
                ys.append(y1.to_numpy()[idx]); ps.append(p); idxs.append(idx)
            y_c = np.concatenate(ys); p_c = np.concatenate(ps)
            oos1[(sname, coin)] = (np.concatenate(idxs), p_c, y_c)
            pooled_y.append(y_c); pooled_p.append(p_c)
        y_p = np.concatenate(pooled_y); p_p = np.concatenate(pooled_p)
        pooled = H.summarize(y_p, p_p)
        results["direction_1h"][sname] = {"pooled": pooled}
        log(f"1h set {sname}: POOLED auc={pooled['auc']:.3f} "
            f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
            f"base={pooled['baseline']:.3f} n={pooled['n']} ({time.time()-t0:.0f}s)", flush=True)
    yA1 = np.concatenate([oos1[("A", c)][2] for c in COINS])
    pA1 = np.concatenate([oos1[("A", c)][1] for c in COINS])
    for sname in ("B", "C", "D"):
        pS = np.concatenate([oos1[(sname, c)][1] for c in COINS])
        d, lo, hi = paired_incr_auc(yA1, pA1, pS)
        results["direction_1h"][sname]["incr_auc_vs_A"] = {"mean": d, "lo": lo, "hi": hi}
        log(f"1h INCREMENTAL {sname} vs A: dAUC={d:+.4f} [{lo:+.4f},{hi:+.4f}]", flush=True)
    # ---- magnitude: Ridge on |ret24| and ret24 ----
    for target, tname in (("absret24", "absret24"), ("ret24", "ret24")):
        for sname, extra in SETS.items():
            r2s, rmses, ns = [], [], []
            for coin in COINS:
                fr = frames[coin]
                X = pd.concat([fr["X"], fr["tw"][extra]], axis=1) if extra else fr["X"]
                oof = ridge_oos(X, fr[target], fr["times"], FOLDS_B)
                r2, rmse, n = r2_oos(fr[target], oof)
                r2s.append(r2 * n); rmses.append(rmse * n); ns.append(n)
            n_tot = sum(ns)
            results["magnitude"].setdefault(tname, {})[sname] = {
                "pooled_R2": float(sum(r2s) / n_tot),
                "pooled_RMSE": float(sum(rmses) / n_tot), "n": int(n_tot)}
            log(f"magnitude {tname} set {sname}: R2={sum(r2s)/n_tot:+.4f} "
                f"RMSE={sum(rmses)/n_tot:.4f} n={n_tot}", flush=True)
    # yesterday-|ret| baseline RMSE for |ret24| (pooled, same OOS rows)
    rmses = []
    for coin in COINS:
        fr = frames[coin]
        yv = fr["absret24"].to_numpy(dtype=float)
        prev = np.concatenate([[np.nan], yv[:-1]])
        m = ~np.isnan(prev[72:len(yv) - 24])
        # restrict to OOS rows: use the same fold spans
        keep = np.zeros(len(yv), dtype=bool)
        n = len(yv)
        for b in FOLDS_B:
            s = int(n * b); e = min(n, s + int(n * 0.10))
            keep[s:e] = True
        yy = yv[keep]; pp = prev[keep]
        mm = ~np.isnan(pp)
        rmses.append(float(np.sqrt(np.mean((yy[mm] - pp[mm]) ** 2))) * mm.sum())
        results["magnitude"].setdefault("absret24_baseline_yesterday", {})[coin] = {
            "RMSE": float(np.sqrt(np.mean((yy[mm] - pp[mm]) ** 2))), "n": int(mm.sum())}
    log(f"magnitude absret24 yesterday-baseline pooled RMSE="
        f"{sum(rmses) / sum(results['magnitude']['absret24_baseline_yesterday'][c]['n'] for c in COINS):.4f}")
    with open(os.path.join(OUT, "incremental_test_results.json"), "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    log(f"done in {time.time()-t0:.0f}s")
    return results

if __name__ == "__main__":
    main()
