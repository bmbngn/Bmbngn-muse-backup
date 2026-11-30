#!/usr/bin/env python3
"""Phase 10 worker — Bearish Harami (S09) fresh-data validation.

Implements definitions.md EXACTLY for S09 (Bearish Harami, BEAR):
  UP(i) [C[i-1] > C[i-6]]; LONG(i-1) bullish; C[i]<O[i];
  O[i] < C[i-1]; C[i] > O[i-1]; B(i) < B(i-1).
LONG(k) = B[k] >= 2*median(B[k-20:k]). No v2 amendment touches S09
(no engulfing/open-inside-body leg).

TRADE RULES (fixed in writing BEFORE running — see worker-harami.md):
  SHORT at the close of the completion candle i, entry = C[i].
  SL = max(H[i-1], H[i]) * 1.001   (pattern high + 0.1% buffer).
  R  = SL - entry;  TP = entry - 1.5*R.
  Exit over bars i+1..i+4 (close prices only for the time-stop):
    a bar's high >= SL  -> SL hit; low <= TP -> TP hit;
    both in the same bar -> SL (conservative).
    No hit by close of i+4 -> time-stop exit at C[i+4].
  Fee: 0.15% round-trip, charged as net = gross - 0.0015 per trade.
  Each occurrence = one independent trade (same as direction scoring).
  No lookahead: entry/exit use closes/highs/lows of bars > i only.

Runs:
  (0) REPRODUCTION: S09 direction test on the original 24 coins, to prove
      the detector matches Phase 9 (15m global n=17,336 pos 0.523).
  (a) POST-WINDOW: 24 coins, occurrences with open >= 2026-11-26 00:00 UTC.
  (b) FRESH COINS: 12 coins NOT in the 24, Sep 2024-Nov 2026, 8-cell table.
  (c) TRADE TEST: original 24 (in-sample) + fresh 12, per timeframe.
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/gate-scanner/research/phase7')
import common as C
import numpy as np
from datetime import datetime, timezone

OUT = '/home/hatch/workspace/gate-scanner/research/phase10'
EPS = 1e-12
START = 25
POST_START_MS = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)

ORIG24 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
          "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
          "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
FRESH12 = ["DOGE", "XRP", "ADA", "LTC", "DOT", "NEAR", "ATOM", "AVAX",
           "BCH", "ETC", "XLM", "HBAR"]

def primitives(o, h, l, c):
    B = np.abs(c - o); R = h - l
    U = h - np.maximum(o, c); W = np.minimum(o, c) - l
    n = len(c)
    med20 = np.full(n, np.nan)
    if n > 20:
        sw = np.lib.stride_tricks.sliding_window_view(B, 20)
        med20[20:] = np.median(sw, axis=1)[:n - 20]
    LONG = np.zeros(n, dtype=bool)
    LONG[20:] = B[20:] >= 2.0 * med20[20:]
    SMALL = (R > 0) & (B <= R / 3.0)
    DOJI = (R > 0) & (B <= 0.10 * R)
    UP = np.zeros(n, dtype=bool); DOWN = np.zeros(n, dtype=bool)
    UP[6:] = c[5:-1] > c[:-6]
    DOWN[6:] = c[5:-1] < c[:-6]
    return B, R, U, W, LONG, SMALL, DOJI, UP, DOWN

def harami_mask(P, idx):
    o, c, B = P['o'], P['c'], P['B']
    return (P['UP'][idx] & P['LONG'][idx-1] & (c[idx-1] > o[idx-1])
            & (c[idx] < o[idx]) & (o[idx] < c[idx-1])
            & (c[idx] > o[idx-1]) & (B[idx] < B[idx-1]))

def load_tf(coin, tf):
    """Returns (t,o,h,l,c) for tf; 12h resampled from 1h like Phase 9.
    NOTE: common.load_klines takes tf='15' (not '15m') — dir is <coin>_klines15."""
    if tf == "12h":
        t, o, h, l, c, v = C.load_klines(coin, "1h")
        bt, bo, bh, bl, bc, bv = C.resample_ohlcv(t, o, h, l, c, v, 12*3600_000)
        return bt, bo, bh, bl, bc
    t, o, h, l, c, v = C.load_klines(coin, "15" if tf == "15m" else tf)
    return t, o, h, l, c

def direction_cell(t, o, h, l, c):
    """S09 direction stats for one coin/tf. Returns dict + occurrence arrays."""
    n = len(c)
    B, R, U, W, LONG, SMALL, DOJI, UP, DOWN = primitives(o, h, l, c)
    P = dict(o=o, h=h, l=l, c=c, B=B, R=R, U=U, W=W, LONG=LONG,
             SMALL=SMALL, DOJI=DOJI, UP=UP, DOWN=DOWN)
    idx = np.arange(START, n)
    occ = idx[harami_mask(P, idx)]
    s4 = np.full(len(occ), np.nan); s1 = np.full(len(occ), np.nan)
    ok4 = occ + 4 < n; ok1 = occ + 1 < n
    s4[ok4] = np.sign(c[occ[ok4] + 4] - c[occ[ok4]])
    s1[ok1] = np.sign(c[occ[ok1] + 1] - c[occ[ok1]])
    return dict(t=t, occ=occ, s4=s4, s1=s1, n=n)

def summarize(occ_t, s4, s1, base_down_4bar, base_down_1bar):
    """Aggregate a cell (pooled arrays). Ties excluded from rate denominators."""
    def rate(pos, dn):
        return (pos / (pos + dn)) if (pos + dn) > 0 else None
    m4 = ~np.isnan(s4); m1 = ~np.isnan(s1)
    up4 = int(((s4 == 1) & m4).sum()); dn4 = int(((s4 == -1) & m4).sum())
    up1 = int(((s1 == 1) & m1).sum()); dn1 = int(((s1 == -1) & m1).sum())
    n4 = int(m4.sum()); n1 = int(m1.sum())
    pos4 = rate(dn4, up4); pos1 = rate(dn1, up1)
    # split-sample first-70% / last-30% by time (non-tie 4-bar outcomes)
    split = None
    if n4 > 0:
        tt, ss = occ_t[m4], s4[m4]
        order = np.argsort(tt, kind='stable'); tt, ss = tt[order], ss[order]
        nt = ss != 0; tt, ss = tt[nt], ss[nt]
        k = int(len(tt) * 0.7)
        if 0 < k < len(tt):
            split = {"first70": rate(int((ss[:k] == -1).sum()), int((ss[:k] == 1).sum())),
                     "last30": rate(int((ss[k:] == -1).sum()), int((ss[k:] == 1).sum())),
                     "n_first70": k, "n_last30": len(tt) - k}
    return {"n": len(occ_t), "n_4bar": n4, "n_1bar": n1,
            "up_4bar": up4, "down_4bar": dn4, "ties_4bar": n4 - up4 - dn4,
            "up_1bar": up1, "down_1bar": dn1, "ties_1bar": n1 - up1 - dn1,
            "pos_4bar": pos4, "pos_1bar": pos1,
            "base_down_4bar": base_down_4bar, "base_down_1bar": base_down_1bar,
            "diff_4bar_pp": (100*(pos4 - base_down_4bar)) if pos4 is not None else None,
            "diff_1bar_pp": (100*(pos1 - base_down_1bar)) if pos1 is not None else None,
            "split_4bar": split}

def base_rates(t, c):
    d4 = c[4:] - c[:-4]; d1 = c[1:] - c[:-1]
    up4 = int((d4 > 0).sum()); dn4 = int((d4 < 0).sum())
    up1 = int((d1 > 0).sum()); dn1 = int((d1 < 0).sum())
    return {"up_4bar": up4/(up4+dn4), "down_4bar": dn4/(up4+dn4),
            "up_1bar": up1/(up1+dn1), "down_1bar": dn1/(up1+dn1),
            "n_4bar": len(d4), "n_1bar": len(d1)}

def run_direction(coins, tfs, label):
    """Full 8-cell direction run for a coin set. Returns dict."""
    out = {"label": label, "coins": list(coins), "timeframes": {}}
    for tf in tfs:
        per_coin = {}
        pool_t, pool_s4, pool_s1 = [], [], []
        g_up4 = g_dn4 = g_up1 = g_dn1 = 0
        bars = {}
        for coin in coins:
            t, o, h, l, c = load_tf(coin, tf)
            bars[coin] = len(c)
            d = direction_cell(t, o, h, l, c)
            b = base_rates(t, c)
            g_up4 += int((c[4:] - c[:-4] > 0).sum()); g_dn4 += int((c[4:] - c[:-4] < 0).sum())
            g_up1 += int((c[1:] - c[:-1] > 0).sum()); g_dn1 += int((c[1:] - c[:-1] < 0).sum())
            cell = summarize(t[d['occ']], d['s4'], d['s1'], b["down_4bar"], b["down_1bar"])
            cell["bars"] = len(c)
            cell["first_bar"] = datetime.fromtimestamp(int(t[0])/1000, tz=timezone.utc).strftime("%Y-%m-%d")
            cell["last_bar"] = datetime.fromtimestamp(int(t[-1])/1000, tz=timezone.utc).strftime("%Y-%m-%d")
            per_coin[coin] = cell
            pool_t.append(t[d['occ']]); pool_s4.append(d['s4']); pool_s1.append(d['s1'])
        pt = np.concatenate(pool_t); ps4 = np.concatenate(pool_s4); ps1 = np.concatenate(pool_s1)
        order = np.argsort(pt, kind='stable')
        gcell = summarize(pt[order], ps4[order], ps1[order],
                          g_dn4/(g_up4+g_dn4), g_dn1/(g_up1+g_dn1))
        out["timeframes"][tf] = {"global": gcell, "per_coin": per_coin,
                                 "bars_per_coin": bars,
                                 "base_rates_global": {"down_4bar": g_dn4/(g_up4+g_dn4),
                                                       "down_1bar": g_dn1/(g_up1+g_dn1)}}
        print(f"[{label}] {tf}: global n={gcell['n']} pos4={gcell['pos_4bar']} "
              f"base_down={g_dn4/(g_up4+g_dn4):.4f} diff={gcell['diff_4bar_pp']}", flush=True)
    return out

def trade_test(coins, tfs, label):
    """SHORT-on-Harami trade test, rules fixed in the module docstring."""
    FEE = 0.0015
    out = {"label": label, "rules": {
        "entry": "SHORT at close of completion candle i",
        "sl": "max(H[i-1], H[i]) * 1.001",
        "tp": "entry - 1.5 * (SL - entry)",
        "time_stop": "close of candle i+4",
        "same_bar_both_hit": "SL (conservative)",
        "fee_round_trip": 0.0015,
        "overlap": "each occurrence = one independent trade"},
        "timeframes": {}}
    for tf in tfs:
        rows = []  # per-trade dicts
        n_no_fwd = 0
        for coin in coins:
            t, o, h, l, c = load_tf(coin, tf)
            n = len(c)
            B, R, U, W, LONG, SMALL, DOJI, UP, DOWN = primitives(o, h, l, c)
            P = dict(o=o, h=h, l=l, c=c, B=B, R=R, U=U, W=W, LONG=LONG,
                     SMALL=SMALL, DOJI=DOJI, UP=UP, DOWN=DOWN)
            idx = np.arange(START, n)
            occ = idx[harami_mask(P, idx)]
            for i in occ:
                if i + 4 >= n:
                    n_no_fwd += 1
                    continue
                entry = c[i]
                sl = max(h[i-1], h[i]) * 1.001
                risk = sl - entry
                tp = entry - 1.5 * risk
                exit_px, how = None, None
                for j in range(i+1, i+5):
                    hit_sl = h[j] >= sl
                    hit_tp = l[j] <= tp
                    if hit_sl and hit_tp:
                        exit_px, how = sl, "SL"
                        break
                    if hit_sl:
                        exit_px, how = sl, "SL"
                        break
                    if hit_tp:
                        exit_px, how = tp, "TP"
                        break
                if exit_px is None:
                    exit_px, how = c[i+4], "TIME"
                gross = (entry - exit_px) / entry
                rows.append({"coin": coin, "tf": tf, "i": int(i),
                             "entry": float(entry), "sl": float(sl), "tp": float(tp),
                             "exit": float(exit_px), "how": how,
                             "gross": gross, "net": gross - FEE})
        gross = np.array([r["gross"] for r in rows])
        net = np.array([r["net"] for r in rows])
        n_tp = sum(1 for r in rows if r["how"] == "TP")
        n_sl = sum(1 for r in rows if r["how"] == "SL")
        n_tm = sum(1 for r in rows if r["how"] == "TIME")
        out["timeframes"][tf] = {
            "trades": len(rows), "no_forward_data": n_no_fwd,
            "exits": {"TP": n_tp, "SL": n_sl, "TIME": n_tm},
            "win_rate_tp": (n_tp / len(rows)) if rows else None,
            "mean_gross_per_trade": float(gross.mean()) if len(rows) else None,
            "mean_net_per_trade": float(net.mean()) if len(rows) else None,
            "median_net_per_trade": float(np.median(net)) if len(rows) else None,
            "total_net_return": float(net.sum()) if len(rows) else None,
            "total_gross_return": float(gross.sum()) if len(rows) else None,
            "net_positive_share": float((net > 0).mean()) if len(rows) else None,
            "max_net": float(net.max()) if len(rows) else None,
            "min_net": float(net.min()) if len(rows) else None,
        }
        print(f"[TRADE {label}] {tf}: trades={len(rows)} TP={n_tp} SL={n_sl} "
              f"TIME={n_tm} mean_net={out['timeframes'][tf]['mean_net_per_trade']} "
              f"total_net={out['timeframes'][tf]['total_net_return']}", flush=True)
    return out

def main():
    tfs = ["15m", "1h", "4h", "12h"]
    # (0) reproduction on original 24
    repro = run_direction(ORIG24, tfs, "reproduction-original24")
    # (a) post-window: occurrences after Nov 26 00:00 UTC on the 24 coins
    post = {"label": "post-window-original24", "window": "occurrences with open >= 2026-11-26 00:00 UTC",
            "timeframes": {}}
    for tf in tfs:
        per_coin = {}
        pool_t, pool_s4, pool_s1 = [], [], []
        g_up4 = g_dn4 = g_up1 = g_dn1 = 0
        for coin in ORIG24:
            t, o, h, l, c = load_tf(coin, tf)
            d = direction_cell(t, o, h, l, c)
            b = base_rates(t, c)
            g_up4 += int((c[4:] - c[:-4] > 0).sum()); g_dn4 += int((c[4:] - c[:-4] < 0).sum())
            g_up1 += int((c[1:] - c[:-1] > 0).sum()); g_dn1 += int((c[1:] - c[:-1] < 0).sum())
            m = t[d['occ']] >= POST_START_MS
            cell = summarize(t[d['occ']][m], d['s4'][m], d['s1'][m],
                             b["down_4bar"], b["down_1bar"])
            cell["bars"] = len(c)
            cell["last_bar"] = datetime.fromtimestamp(int(t[-1])/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            per_coin[coin] = cell
            pool_t.append(t[d['occ']][m]); pool_s4.append(d['s4'][m]); pool_s1.append(d['s1'][m])
        pt = np.concatenate(pool_t); ps4 = np.concatenate(pool_s4); ps1 = np.concatenate(pool_s1)
        order = np.argsort(pt, kind='stable')
        gcell = summarize(pt[order], ps4[order], ps1[order],
                          g_dn4/(g_up4+g_dn4), g_dn1/(g_up1+g_dn1))
        post["timeframes"][tf] = {"global": gcell, "per_coin": per_coin}
        print(f"[POST] {tf}: global n={gcell['n']} n_4bar={gcell['n_4bar']} pos4={gcell['pos_4bar']}", flush=True)
    # (b) fresh coins
    fresh = run_direction(FRESH12, tfs, "fresh-coins")
    # (c) trade tests
    trade_orig = trade_test(ORIG24, tfs, "trade-original24-in-sample")
    trade_fresh = trade_test(FRESH12, tfs, "trade-fresh-coins")
    with open(f"{OUT}/harami_results.json", "w") as f:
        json.dump({"reproduction": repro, "post_window": post, "fresh_coins": fresh,
                   "trade_original24": trade_orig, "trade_fresh": trade_fresh}, f, indent=1)
    print("wrote harami_results.json")

if __name__ == "__main__":
    main()
