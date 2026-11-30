#!/usr/bin/env python3
"""Volume-only Worker 1 — VOLUME SPIKE rules (continuation vs fade).

FIXED DEFINITIONS (stated before results):
- Volume measure: QUOTE VOLUME (USDT, Binance kline col 7). NOT base volume.
- Data: Binance-vision monthly zips, 24 coins, 15m + 1h, Sep 2024-Nov 2026.
- Trailing window: 30 days on the same timeframe, EXCLUDING the signal bar
  (median/percentile over bars i-W .. i-1 only). 15m: W=2880 bars; 1h: W=720.
  No lookahead: every quantity used at signal i is known at i's close.
- Spike triggers:
    S2 : quote_vol[i] >= 2 x trailing-30d median quote volume.
    S3 : quote_vol[i] >= 3 x trailing-30d median (15m sensitivity only).
    D10: quote_vol[i] >= 90th percentile of trailing-30d quote volume
         (top-decile variant).
- Signal direction d[i] = +1 if close>open, -1 if close<open. Doji bars
  (close==open) have no direction and are EXCLUDED from both rules
  (counted separately as spike_doji).
- CONTINUATION: trade direction = d[i]. FADE: trade direction = -d[i].
  Entry at close of signal bar i.
- Primary outcome: sign of close[i+4]-close[i] (next 4 bars, same TF).
  Secondary: sign of close[i+1]-close[i]. Hit = trade direction equals
  outcome sign. Ties (diff==0) excluded from hit-rate denominators,
  counted separately. A rule's hit rate is P(trade direction correct).
- Base rate: unconditional P(up) = P(close[i+4]>close[i]) over ALL bars
  with a 4-bar outcome (same TF, pooled across coins), ties excluded.
  Null hit rate under independence (reported alongside): P(up)*P(sig up)
  + P(down)*P(sig down) using the rule's own signal-direction mix.
  Hit-minus-base uses the task's base = P(up); with P(up)~0.5 the null
  and the base differ by <0.5pp, so the ranking is unaffected.
- P&L backtest (per rule per TF): entry at signal close; range R = high-low
  of signal bar; SL = 1.5*R from entry, TP = 3*R from entry (TP = 2x SL
  distance); time-stop at close of bar i+4. Within each of bars i+1..i+4,
  if a bar's [low,high] touches SL first (or both SL and TP in the same
  bar) the trade exits at SL (conservative: SL wins ties within a bar);
  else if it touches TP it exits at TP. Otherwise exit at close[i+4].
  Fees 0.15% round trip (0.0015 of notional) charged on every trade.
  Returns are per-trade % (1 unit notional each, no compounding, no
  overlap exclusion — overlapping signals are separate trades).
  Win rate = fraction of trades with net P&L > 0 (after fees).
  Max drawdown = max peak-to-trough fall of the cumulative per-trade
  return curve (time-ordered, pooled).
- Honesty: chronological; split-sample first 70% / last 30% by signal
  timestamp (pooled, time-ordered) reported for EVERY rule; rates
  reported only when n>=100 (below 100: count only, rate null).
"""
import glob, json, os, zipfile
import numpy as np
import pandas as pd

DATA = "/home/hatch/workspace/gate-scanner/research/data"
OUTDIR = "/home/hatch/workspace/gate-scanner/research/volume-only"
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK",
         "TAO", "RENDER", "FET", "AXS", "SAND", "IMX", "ARB", "OP",
         "STRK", "PENDLE", "QNT", "POLYX", "FIL", "AR", "THETA",
         "UNI", "AAVE", "INJ"]
FEE = 0.0015
HORIZON = 4

def load(coin, tf):
    """Return t(ms), O,H,L,C, quote_vol arrays, sorted, deduped."""
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines{tf}")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            with z.open(z.namelist()[0]) as fh:
                for line in fh:
                    p = line.decode().strip().split(",")
                    if len(p) < 8:
                        continue
                    t = int(float(p[0]))
                    if t >= 10**14:
                        t //= 1000
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[7]))
    ts = np.array(sorted(rows), dtype=np.int64)
    arr = np.array([rows[t] for t in ts], dtype=np.float64)
    return ts, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]

def rate_or_none(n, num):
    return (num / n) if n >= 100 and n > 0 else None

def analyse_signals(sig_dir, out4, out1, t_sig, entry, R, H, L, C, fee=FEE):
    """sig_dir: +1/-1 trade direction per signal. out4/out1: sign arrays.
    Returns dict with hit stats + P&L stats. P&L needs the following bars;
    done by caller via indices — here we take precomputed pnl array."""
    raise NotImplementedError

def pnl_for_signals(idx, sig_dir, O, H, L, C, entry):
    """Simulate SL/TP/time-stop for signals at indices idx.
    Returns net return per trade (fraction), exit-bar offset (1..4), exit kind."""
    rets, exits, kinds = [], [], []
    n = len(C)
    for j, i in enumerate(idx):
        d = sig_dir[j]
        e = entry[j]
        rng = H[i] - L[i]
        if rng <= 0:
            rets.append(0.0); exits.append(0); kinds.append("degenerate_range0")
            continue
        sl_dist = 1.5 * rng
        tp_dist = 3.0 * rng
        if d > 0:
            sl_p, tp_p = e - sl_dist, e + tp_dist
        else:
            sl_p, tp_p = e + sl_dist, e - tp_dist
        ret, kind, off = None, "time_stop", 4
        for k in range(1, 5):
            b = i + k
            if b >= n:
                break
            lo, hi = L[b], H[b]
            if d > 0:
                hit_sl = lo <= sl_p
                hit_tp = hi >= tp_p
            else:
                hit_sl = hi >= sl_p
                hit_tp = lo <= tp_p
            if hit_sl:  # SL wins same-bar ties (conservative)
                ret = -sl_dist / e * d * d  # magnitude sl_dist/e, sign negative
                ret = -sl_dist / e
                kind, off = "stop_loss", k
                break
            if hit_tp:
                ret = tp_dist / e
                kind, off = "take_profit", k
                break
        if ret is None:
            ret = d * (C[i + 4] - e) / e
            kind, off = "time_stop", 4
        rets.append(ret - FEE)
        exits.append(off)
        kinds.append(kind)
    return np.array(rets), np.array(exits), kinds

def summarise(name, t_sig, sig_dir, s4, s1, pnl, exits, kinds):
    """s4/s1: outcome signs (+1/-1/0). pnl: net returns. All time-ordered."""
    n = len(sig_dir)
    def hit_stats(s):
        nz = s != 0
        den = int(nz.sum())
        hits = int(((s[nz] == sig_dir[nz]).sum())) if den else 0
        return den, hits, (hits / den if den >= 100 else None)
    den4, hits4, hr4 = hit_stats(s4)
    den1, hits1, hr1 = hit_stats(s1)
    ties4 = int((s4 == 0).sum()); ties1 = int((s1 == 0).sum())
    # split-sample (time-ordered, first 70 / last 30) on 4-bar hits
    order = np.argsort(t_sig, kind="stable")
    s4o, d_o = s4[order], sig_dir[order]
    k = int(len(s4o) * 0.7)
    def half_rate(s, dd):
        nz = s != 0
        den = int(nz.sum())
        hits = int((s[nz] == dd[nz]).sum()) if den else 0
        return {"n": int(len(s)), "n_non_tie": den, "hits": hits,
                "hit_rate": (hits / den if den >= 100 else None)}
    split = {"first70": half_rate(s4o[:k], d_o[:k]),
             "last30": half_rate(s4o[k:], d_o[k:])}
    # P&L stats (time-ordered cumulative for MDD)
    pnl_o = pnl[order]
    wins = int((pnl > 0).sum())
    tot = float(pnl.sum())
    mean = float(pnl.mean()) if n else 0.0
    cum = np.cumsum(pnl_o)
    peak = np.maximum.accumulate(cum) if n else np.array([0.0])
    dd = float(np.min(cum - peak)) if n else 0.0  # <=0
    from collections import Counter
    kc = Counter(kinds)
    return {
        "rule": name, "n": int(n),
        "n_4bar_non_tie": den4, "hits_4bar": hits4,
        "hit_rate_4bar": hr4, "ties_4bar": ties4,
        "n_1bar_non_tie": den1, "hits_1bar": hits1,
        "hit_rate_1bar": hr1, "ties_1bar": ties1,
        "split_4bar": split,
        "pnl": {"trades": int(n), "wins": wins,
                "win_rate": (wins / n if n >= 100 else None),
                "total_net_pct": tot * 100,
                "mean_net_pct_per_trade": mean * 100,
                "max_drawdown_pct": dd * 100,
                "exit_counts": dict(kc)},
    }

def process_tf(tf, W, do_s3):
    # triggers: (key, label, rule)
    trig_defs = [("spike2x", "S2 >=2x median"),
                 ("topdecile", "D10 >=90th pct")]
    if do_s3:
        trig_defs.append(("spike3x", "S3 >=3x median"))
    per_coin = {}
    # pooled accumulators per (trigger, side)
    pool = {}
    base_num4 = base_den4 = base_num1 = base_den1 = 0
    bars_total = 0
    first_ts = last_ts = None
    for coin in COINS:
        t, O, H, L, C, Q = load(coin, tf)
        n = len(C)
        bars_total += n
        if first_ts is None or t[0] < first_ts:
            first_ts = int(t[0])
        if last_ts is None or t[-1] > last_ts:
            last_ts = int(t[-1])
        # base rates (all bars with outcome)
        d4 = np.sign(C[4:] - C[:-4]); d1 = np.sign(C[1:] - C[:-1])
        for d, is4 in ((d4, True), (d1, False)):
            nz = d != 0
            if is4:
                base_den4 += int(nz.sum()); base_num4 += int((d[nz] == 1).sum())
            else:
                base_den1 += int(nz.sum()); base_num1 += int((d[nz] == 1).sum())
        qs = pd.Series(Q)
        med = qs.rolling(W, min_periods=W).median().shift(1).to_numpy()
        p90 = qs.rolling(W, min_periods=W).quantile(0.9).shift(1).to_numpy()
        trig = {}
        trig["spike2x"] = Q >= 2.0 * med
        trig["topdecile"] = Q >= p90
        if do_s3:
            trig["spike3x"] = Q >= 3.0 * med
        sig_dir_all = np.sign(C - O)  # +1 up bar, -1 down bar, 0 doji
        coin_res = {"bars": int(n), "first_ts": int(t[0]), "last_ts": int(t[-1])}
        for key, _label in trig_defs:
            mask = trig[key] & (np.arange(n) + 4 < n) & ~np.isnan(med)
            idx_all = np.where(mask)[0]
            doji = int((sig_dir_all[idx_all] == 0).sum())
            idx = idx_all[sig_dir_all[idx_all] != 0]
            d = sig_dir_all[idx]
            s4 = np.sign(C[idx + 4] - C[idx])
            s1 = np.sign(C[idx + 1] - C[idx])
            for side, tdir in (("continuation", d), ("fade", -d)):
                pnl, exits, kinds = pnl_for_signals(idx, tdir, O, H, L, C, C[idx])
                summ = summarise(f"{key}_{side}", t[idx], tdir, s4, s1, pnl, exits, kinds)
                summ["spike_bars_total"] = int(len(idx_all))
                summ["spike_doji_excluded"] = doji
                summ["spike_bars_directional"] = int(len(idx))
                coin_res[f"{key}_{side}"] = summ
                pk = (key, side)
                if pk not in pool:
                    pool[pk] = {"t": [], "dir": [], "s4": [], "s1": [],
                                "pnl": [], "exits": [], "kinds": [],
                                "spike_total": 0, "doji": 0}
                p = pool[pk]
                p["t"].append(t[idx]); p["dir"].append(tdir); p["s4"].append(s4)
                p["s1"].append(s1); p["pnl"].append(pnl); p["exits"].append(exits)
                p["kinds"].extend(kinds)
                p["spike_total"] += int(len(idx_all)); p["doji"] += doji
        per_coin[coin] = coin_res
        print(f"  {tf} {coin}: bars={n} done", flush=True)
    base_up4 = base_num4 / base_den4
    base_up1 = base_num1 / base_den1
    pooled = {}
    for (key, side), p in pool.items():
        t_all = np.concatenate(p["t"]); d_all = np.concatenate(p["dir"])
        s4 = np.concatenate(p["s4"]); s1 = np.concatenate(p["s1"])
        pnl = np.concatenate(p["pnl"]); exits = np.concatenate(p["exits"])
        summ = summarise(f"{key}_{side}", t_all, d_all, s4, s1, pnl, exits, p["kinds"])
        # null hit rate under independence, from this rule's signal mix
        p_up_sig = float((d_all == 1).mean())
        null4 = base_up4 * p_up_sig + (1 - base_up4) * (1 - p_up_sig)
        null1 = base_up1 * p_up_sig + (1 - base_up1) * (1 - p_up_sig)
        summ["base_rate_up_4bar"] = base_up4
        summ["base_rate_up_1bar"] = base_up1
        summ["null_hit_rate_4bar"] = null4
        summ["null_hit_rate_1bar"] = null1
        summ["hit_minus_base_4bar"] = (summ["hit_rate_4bar"] - base_up4
                                       if summ["hit_rate_4bar"] is not None else None)
        summ["hit_minus_null_4bar"] = (summ["hit_rate_4bar"] - null4
                                       if summ["hit_rate_4bar"] is not None else None)
        summ["p_up_signal"] = p_up_sig
        summ["spike_bars_total"] = p["spike_total"]
        summ["spike_doji_excluded"] = p["doji"]
        summ["spike_bars_directional"] = int(len(d_all))
        pooled[f"{key}_{side}"] = summ
    return {"bars_total": bars_total, "first_ts": first_ts, "last_ts": last_ts,
            "base_rate_up_4bar": base_up4, "base_rate_up_1bar": base_up1,
            "base_n_4bar": base_den4, "base_n_1bar": base_den1,
            "pooled": pooled, "per_coin": per_coin}

def main():
    out = {"definitions": {
        "volume_measure": "quote volume (USDT), Binance kline column 7",
        "window": "Sep 2024 - Nov 2026 (actual first/last timestamps per TF in results)",
        "coins": COINS,
        "trailing_window": {"15m": "2880 bars (30 days), excluding signal bar",
                            "1h": "720 bars (30 days), excluding signal bar"},
        "triggers": {
            "spike2x": "quote_vol >= 2 x trailing-30d median quote volume",
            "spike3x": "quote_vol >= 3 x trailing-30d median quote volume (15m only)",
            "topdecile": "quote_vol >= 90th percentile of trailing-30d quote volume"},
        "continuation": "trade in signal-bar direction (long if close>open, short if close<open)",
        "fade": "trade against signal-bar direction",
        "entry": "close of signal bar",
        "primary_outcome": "sign of close[bar+4] - close[signal bar]",
        "secondary_outcome": "sign of close[bar+1] - close[signal bar]",
        "base_rate": "unconditional P(up) over all bars with a 4-bar (resp. 1-bar) outcome, pooled",
        "pnl": ("SL 1.5x signal-bar range, TP 3x signal-bar range (2x SL), "
                "time-stop at bar+4 close, SL wins same-bar ties, fees 0.15% round trip, "
                "1 unit notional per trade, overlapping signals are separate trades"),
        "doji": "close==open bars have no direction; excluded from both rules, counted",
        "n100_rule": "rates reported only when n>=100; below 100 count only",
        "split": "first 70% / last 30% chronological by signal timestamp, pooled"},
        "timeframes": {}}
    for tf, W, do_s3 in (("15", 2880, True), ("1h", 720, False)):
        print(f"Processing {tf} ...", flush=True)
        out["timeframes"][tf] = process_tf(tf, W, do_s3)
    with open(os.path.join(OUTDIR, "worker1-spike.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("WROTE worker1-spike.json")

if __name__ == "__main__":
    main()
