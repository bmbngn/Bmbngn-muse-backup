#!/usr/bin/env python3
"""MDPI pipeline — Flores harness (purged walk-forward + DSR) + event backtest.

MEASUREMENT ONLY. No scanner changes, no trading.

FIXED DEFINITIONS (written before running):
- Models: the best model by TSS y_sltp AUC is LogReg (0.517); XGB is best on
  the y24 holdout (0.534). Both are run through the harness (LogReg primary,
  XGB secondary). Model params identical to train.py.
- Harness protocols (same as validation-harness/harness.py):
    A: folds at b in (0.60, 0.75, 0.90); B: b in (0.50..0.90 step 0.10);
    test = next 10% of rows. Variants naive and purge24 (train rows must
    satisfy t <= T_s - 48h). Labels y_sltp and y24.
  Pass bar (from the literature review): pooled purged OOS AUC > 0.58 AND
  net return > 0; DSR > 0 net of 0.15% round-trip costs.
- DSR: from protocol B purge24 OOS predictions (y24 label AND y_sltp label,
  reported separately). Daily grid: 00:00 UTC bar; position +1 if p>0.5 else
  -1, held 24h; coin daily return = pos * ret24; portfolio = equal weight
  across coins with a prediction that day (require >=4 of 6). Net subtracts
  0.15% per daily position. DSR per Bailey & Lopez de Prado (harness.py's
  deflated_sharpe, incl. the N=1 SR0=0 fix). Trial counts N in {1,10,50,200,1000}.
- Event backtest (paper mirror): on the HOLDOUT OOS predictions (phase 2
  npz), y_sltp label. At each hour: p>=0.7 -> long, p<=0.3 -> short, else
  flat. Exit at TP +2% / SL -1% (hourly high/low touch; both in one bar ->
  closer-to-open rule, same as the label builder) or 24h expiry at
  close[t+24]. No overlapping positions per coin (skip hours until exit).
  Gross and net (0.15% round-trip per trade) reported per coin + pooled:
  n trades, win rate, mean return/trade, compounded total, Sharpe on the
  daily-aggregated trade-return series (x sqrt(365)).
- Resumable: protocol B OOS npz files are cached; re-running skips them.
"""
import os, sys, json, time, math
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/validation-harness"))
sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/mdpi-pipeline"))
import harness as H
from train import make_model, COINS, OUT, FRAMES, HOLDOUT_START
import features as F

FOLDS = {"A": [0.60, 0.75, 0.90], "B": [0.50, 0.60, 0.70, 0.80, 0.90]}

def log(*a):
    print(*a, flush=True)

def load_frames():
    frames = {}
    for coin in COINS:
        frames[coin] = pd.read_pickle(os.path.join(FRAMES, f"{coin}.pkl"))
    return frames

def run_wf_model(frames, model_name, label, proto, variant):
    """Walk-forward OOS predictions for one model/label/protocol/variant."""
    folds = FOLDS[proto]
    res = {}
    for coin in COINS:
        fr = frames[coin]
        X = fr["X"].to_numpy(dtype=float); y = fr[label].to_numpy()
        times = fr["times"]
        n = len(X)
        oof_idx, oof_p, acct = [], [], []
        for fi, b in enumerate(folds):
            s = int(n * b); e = min(n, s + int(n * 0.10))
            if e - s < 100:
                continue
            T_s = times.iloc[s]
            train_mask = np.arange(n) < s
            n_before = int(train_mask.sum())
            if variant == "purge24":
                cutoff = T_s - pd.Timedelta(hours=48)
                train_mask = train_mask & ((times <= cutoff).to_numpy() | (np.arange(n) >= s))
            acct.append({"fold": fi, "b": b, "test_n": int(e - s),
                         "train_before": n_before, "train_after": int(train_mask.sum()),
                         "purged_rows": n_before - int(train_mask.sum())})
            m = make_model(model_name)
            m.fit(X[train_mask], y[train_mask])
            oof_idx.append(np.arange(s, e)); oof_p.append(m.predict_proba(X[s:e])[:, 1])
        idx = np.concatenate(oof_idx); p = np.concatenate(oof_p)
        s = H.summarize(y[idx], p)
        s["test_days"] = len(set(times.iloc[idx].dt.date))
        res[coin] = {"summary": s, "idx": idx, "p": p, "accounting": acct}
        log(f"  {proto}/{variant} {model_name}/{label} {coin}: auc={s['auc']:.3f} "
            f"[{s['auc_lo']:.3f},{s['auc_hi']:.3f}] acc={s['acc']:.3f} base={s['baseline']:.3f}")
    y_p = np.concatenate([frames[c][label].to_numpy()[res[c]["idx"]] for c in COINS])
    p_p = np.concatenate([res[c]["p"] for c in COINS])
    pooled = H.summarize(y_p, p_p)
    pooled["test_days"] = sum(res[c]["summary"]["test_days"] for c in COINS)
    log(f"== {proto}/{variant} {model_name}/{label} POOLED: auc={pooled['auc']:.3f} "
        f"[{pooled['auc_lo']:.3f},{pooled['auc_hi']:.3f}] acc={pooled['acc']:.3f} "
        f"base={pooled['baseline']:.3f} n={pooled['n']} test_days={pooled['test_days']}")
    return {"per_coin": {c: res[c]["summary"] for c in COINS}, "pooled": pooled,
            "oos": {c: {"idx": res[c]["idx"].tolist(), "p": res[c]["p"].tolist()} for c in COINS},
            "accounting": {c: res[c]["accounting"] for c in COINS}}

def dsr_from_oos(frames, oos, label):
    """Daily strategy + DSR from protocol B OOS predictions (same as strategy.py)."""
    from scipy.stats import skew, kurtosis
    per_coin = {}
    for coin in COINS:
        fr = frames[coin]
        idx = np.array(oos[coin]["idx"]); p = np.array(oos[coin]["p"])
        times = fr["times"].iloc[idx].reset_index(drop=True)
        ret24 = fr["ret24"].iloc[idx].reset_index(drop=True)
        pos = np.where(p > 0.5, 1.0, -1.0)
        d = pd.DataFrame({"time": times, "ret": pos * ret24.to_numpy()})
        d = d[d["time"].dt.hour == 0]
        per_coin[coin] = d.groupby(d["time"].dt.date)["ret"].first()
    dates = sorted(set().union(*[set(s.index) for s in per_coin.values()]))
    rows = []
    for dt in dates:
        vals = [per_coin[c].get(dt, np.nan) for c in COINS]
        vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
        if len(vals) >= 4:
            rows.append((dt, float(np.mean(vals)), len(vals)))
    port = pd.DataFrame(rows, columns=["date", "ret", "n_coins"]).set_index("date")
    out = {}
    for name, s in (("gross", port["ret"]), ("net_0.15pct", port["ret"] - 0.0015)):
        r = s.to_numpy(dtype=float)
        sr = float(r.mean() / r.std(ddof=1)) if r.std(ddof=1) > 0 else 0.0
        sk = float(skew(r)); ku = float(kurtosis(r, fisher=False))
        out[name] = {"T_days": len(r), "mean_daily_pct": float(r.mean() * 100),
                     "SR_annualised": sr * math.sqrt(365),
                     "total_return_pct": float((np.prod(1 + r) - 1) * 100),
                     "skew": sk, "kurtosis": ku,
                     "DSR_by_N": {str(N): H.deflated_sharpe(sr, len(r), sk, ku, N)
                                  for N in (1, 10, 50, 200, 1000)}}
    log(f"  DSR {label}: T={len(port)} gross SR_ann={out['gross']['SR_annualised']:.3f} "
        f"net SR_ann={out['net_0.15pct']['SR_annualised']:.3f} "
        f"net DSR(N=50)={out['net_0.15pct']['DSR_by_N']['50']['DSR']:.4f}")
    return out

def backtest(frames, model_name, label="y_sltp"):
    """Event-driven backtest on holdout OOS predictions (paper mirror)."""
    res = {}
    for coin in COINS:
        path = os.path.join(OUT, f"holdout_{model_name}_{coin}_{label}.npz")
        z = np.load(path)
        fr = frames[coin]
        idx = z["idx"]; p = z["p"]
        # map frame rows to raw 1h klines for high/low/close after entry
        df1h = F.load_klines(coin, "1h")
        t0 = fr["times"].iloc[0]
        base = int(df1h.index[df1h["close_time"] == t0][0])
        close = df1h["close"].to_numpy(); hi = df1h["high"].to_numpy()
        lo = df1h["low"].to_numpy(); op = df1h["open"].to_numpy()
        trades = []
        k = 0
        order = np.argsort(idx)
        idx_s = idx[order]; p_s = p[order]
        i = 0
        while i < len(idx_s):
            row = idx_s[i]; prob = p_s[i]
            if prob >= 0.7:
                side = 1
            elif prob <= 0.3:
                side = -1
            else:
                i += 1
                continue
            j0 = base + int(row)
            entry = close[j0]
            exit_ret, exit_bar = None, None
            for j in range(1, 25):
                jj = j0 + j
                if jj >= len(close):
                    break
                if side == 1:
                    tp_hit = hi[jj] >= entry * 1.02
                    sl_hit = lo[jj] <= entry * 0.99
                else:
                    tp_hit = lo[jj] <= entry * 0.98
                    sl_hit = hi[jj] >= entry * 1.01
                if tp_hit and sl_hit:
                    # closer-to-open decides
                    tp_dist = abs((entry * (1 + 0.02 * side)) - op[jj])
                    sl_dist = abs(op[jj] - (entry * (1 - 0.01 * side)))
                    if tp_dist < sl_dist:
                        exit_ret, exit_bar = 0.02, j
                    else:
                        exit_ret, exit_bar = -0.01, j
                    break
                if tp_hit:
                    exit_ret, exit_bar = 0.02, j
                    break
                if sl_hit:
                    exit_ret, exit_bar = -0.01, j
                    break
            if exit_ret is None:
                jj = min(j0 + 24, len(close) - 1)
                exit_ret = side * (close[jj] / entry - 1)
                exit_bar = jj - j0
            trades.append({"entry_row": int(row), "side": side, "p": float(prob),
                           "ret": float(exit_ret), "bars_held": int(exit_bar),
                           "date": str(fr["times"].iloc[row].date())})
            # skip to after exit bar
            nxt = row + max(exit_bar, 1)
            i = int(np.searchsorted(idx_s, nxt))
        rets = np.array([t["ret"] for t in trades], dtype=float)
        if len(rets):
            comp = float(np.prod(1 + rets) - 1)
            net_rets = rets - 0.0015
            comp_net = float(np.prod(1 + net_rets) - 1)
            d = pd.DataFrame(trades)
            daily = d.groupby("date")["ret"].sum()
            sharpe = float(daily.mean() / daily.std(ddof=1) * np.sqrt(365)) if len(daily) > 1 and daily.std(ddof=1) > 0 else 0.0
            res[coin] = {"n_trades": len(rets), "win_rate": float((rets > 0).mean()),
                         "mean_ret_pct": float(rets.mean() * 100),
                         "total_gross_pct": comp * 100, "total_net_pct": comp_net * 100,
                         "sharpe_daily_agg": sharpe, "trades": trades}
        else:
            res[coin] = {"n_trades": 0, "win_rate": None, "mean_ret_pct": None,
                         "total_gross_pct": 0.0, "total_net_pct": 0.0,
                         "sharpe_daily_agg": 0.0, "trades": []}
        log(f"  BACKTEST {model_name}/{label} {coin}: n={res[coin]['n_trades']} "
            f"win={res[coin]['win_rate']} gross={res[coin]['total_gross_pct']:.2f}% "
            f"net={res[coin]['total_net_pct']:.2f}%")
    all_trades = [t for c in COINS for t in res[c]["trades"]]
    rets = np.array([t["ret"] for t in all_trades], dtype=float)
    if len(rets):
        d = pd.DataFrame(all_trades)
        daily = d.groupby("date")["ret"].sum()
        sharpe = float(daily.mean() / daily.std(ddof=1) * np.sqrt(365)) if len(daily) > 1 and daily.std(ddof=1) > 0 else 0.0
        pooled = {"n_trades": len(rets), "win_rate": float((rets > 0).mean()),
                  "mean_ret_pct": float(rets.mean() * 100),
                  "total_gross_pct": float((np.prod(1 + rets) - 1) * 100),
                  "total_net_pct": float((np.prod(1 + (rets - 0.0015)) - 1) * 100),
                  "sharpe_daily_agg": sharpe}
    else:
        pooled = {"n_trades": 0, "win_rate": None, "mean_ret_pct": None,
                  "total_gross_pct": 0.0, "total_net_pct": 0.0, "sharpe_daily_agg": 0.0}
    log(f"== BACKTEST {model_name}/{label} POOLED: n={pooled['n_trades']} "
        f"win={pooled['win_rate']} gross={pooled['total_gross_pct']:.2f}% "
        f"net={pooled['total_net_pct']:.2f}% sharpe={pooled['sharpe_daily_agg']:.3f}")
    return {"per_coin": {c: {k: v for k, v in res[c].items() if k != "trades"} for c in COINS},
            "pooled": pooled,
            "trades": {c: res[c]["trades"] for c in COINS}}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    args = ap.parse_args()
    t0 = time.time()
    frames = load_frames()
    out_path = os.path.join(OUT, "harness_results.json")
    results = {}
    if os.path.exists(out_path):
        with open(out_path) as fh:
            results = json.load(fh)
    results.setdefault("harness", {})
    results.setdefault("dsr", {})
    results.setdefault("backtest", {})
    for label in ("y_sltp", "y24"):
        for proto in ("A", "B"):
            for variant in ("naive", "purge24"):
                key = f"{args.model}/{label}/{proto}/{variant}"
                cache = os.path.join(OUT, f"harness_{args.model}_{label}_{proto}_{variant}.json")
                if proto == "B" and os.path.exists(os.path.join(
                        OUT, f"harness_oos_{args.model}_{label}_{variant}.npz")):
                    with open(cache) as fh:
                        results["harness"][key] = json.load(fh)
                    log(f"{key}: cached")
                    continue
                r = run_wf_model(frames, args.model, label, proto, variant)
                slim = {"per_coin": r["per_coin"], "pooled": r["pooled"],
                        "accounting": r["accounting"]}
                results["harness"][key] = slim
                with open(cache, "w") as fh:
                    json.dump(slim, fh, indent=1, default=str)
                if proto == "B":
                    np.savez(os.path.join(OUT, f"harness_oos_{args.model}_{label}_{variant}.npz"), **{
                        f"{c}_idx": np.array(r["oos"][c]["idx"]) for c in COINS} | {
                        f"{c}_p": np.array(r["oos"][c]["p"]) for c in COINS})
    # DSR from protocol B purge24 OOS (both labels)
    for label in ("y_sltp", "y24"):
        z = np.load(os.path.join(OUT, f"harness_oos_{args.model}_{label}_purge24.npz"))
        oos = {c: {"idx": z[f"{c}_idx"], "p": z[f"{c}_p"]} for c in COINS}
        results["dsr"][f"{args.model}/{label}"] = dsr_from_oos(frames, oos, label)
    # Backtest on holdout OOS (y_sltp label)
    results["backtest"][args.model] = backtest(frames, args.model, "y_sltp")
    with open(out_path, "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    log(f"harness {args.model} done in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
