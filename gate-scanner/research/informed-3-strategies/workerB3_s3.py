#!/usr/bin/env python3
"""Worker B3 — S3: ASTER 12h next-4 LogReg forward trade test.

Implements workerB3_s3_design.md EXACTLY (frozen 2026-11-28, before any
backtest). Imports A2's loader / resampler / feats_w1 verbatim so bars and
features are bit-identical to what A2 evaluated in workerA2_tail_hetero.py.
No rule in this file may be changed after results are seen.
"""
import os, json, importlib.util
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/informed-3-strategies")
os.makedirs(OUT, exist_ok=True)

# --- import A2's functions verbatim (module import; main() not run) ---
_spec = importlib.util.spec_from_file_location(
    "a2", os.path.expanduser(
        "~/workspace/gate-scanner/research/informed-ml-100coin/workerA2_tail_hetero.py"))
a2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a2)

COINS100 = a2.COINS100
START_EQUITY = 10.0
SIZE_FRAC = 0.02          # 2% of equity per trade (design §6)
FEE_RT = 0.0015           # 0.15% round-trip on notional (design §6)
MIN_TRAIN = 200           # labelled rows (design §5)
KILL_EQUITY = 8.00        # hard kill-switch (design §7)
HOLD = 4                  # bars (design §4)
SECOND_HALF_START = pd.Timestamp("2025-07-01 00:00", tz="UTC")
WINDOW_END_1D = pd.Timestamp("2026-11-25", tz="UTC")  # last 1d bar open


def main():
    # ---------- ASTER 12h bars (resampled from 1h, exactly as A2) ----------
    df1h = a2.load_tf("ASTER", "1h")
    df = a2.resample(df1h, "12h")
    del df1h
    n = len(df)
    X, fwd1, fwd4 = a2.feats_w1(df)
    x_ok = ~np.isnan(X).any(axis=1)
    y4 = (fwd4 > 0)  # label known only once bar j+4 has closed
    print(f"ASTER 12h bars: {n}, first {df.index[0]}, last {df.index[-1]}")
    print(f"X-finite rows: {int(x_ok.sum())}, first {df.index[np.where(x_ok)[0][0]]}")

    equity = START_EQUITY
    position = None  # dict(entry_idx, entry_price, direction +1/-1, prob, notional)
    model = None
    last_fit_month = None
    killed = False
    trades = []
    curve = []  # (ts, equity) after each bar's processing
    n_fits = 0

    def train_rows(i):
        """Valid rows j with label fully known at bar i close: j+4 <= i."""
        idx = np.where(x_ok & (np.arange(n) + HOLD <= i))[0]
        return idx

    for i in range(n):
        ts = df.index[i]
        # 1) settle exit at this bar's close
        if position is not None and i == position["exit_idx"]:
            exit_price = float(df["c"].iloc[i])
            if position["direction"] == 1:
                gross = exit_price / position["entry_price"] - 1.0
            else:
                gross = position["entry_price"] / exit_price - 1.0
            net = gross - FEE_RT
            pnl = position["notional"] * net
            equity += pnl
            actual_up = bool(fwd4[position["entry_idx"]] > 0)
            trades.append({
                "entry_ts": str(df.index[position["entry_idx"]]),
                "exit_ts": str(ts),
                "direction": "LONG" if position["direction"] == 1 else "SHORT",
                "prob_up": round(position["prob"], 4),
                "predicted_up": bool(position["prob"] > 0.5),
                "actual_up_next4": actual_up,
                "correct": bool((position["prob"] > 0.5) == actual_up),
                "entry_price": position["entry_price"],
                "exit_price": exit_price,
                "notional_usd": round(position["notional"], 4),
                "equity_before": round(position["equity_before"], 4),
                "gross_ret_pct": round(gross * 100, 4),
                "net_ret_pct": round(net * 100, 4),
                "pnl_usd": round(pnl, 4),
                "equity_after": round(equity, 4),
            })
            position = None
            if equity < KILL_EQUITY:
                killed = True
        # 2) entry decision (only when flat)
        if position is None and not killed and x_ok[i] and i + HOLD <= n - 1:
            tr_idx = train_rows(i)
            if len(tr_idx) >= MIN_TRAIN:
                month = (ts.year, ts.month)
                if model is None or month != last_fit_month:
                    model = a2.fit_lr(X[tr_idx], y4[tr_idx].astype(np.int8))
                    last_fit_month = month
                    n_fits += 1
                p = float(model.predict_proba(X[i].reshape(1, -1))[0, 1])
                direction = 1 if p > 0.5 else -1
                notional = SIZE_FRAC * equity
                position = {"entry_idx": i, "exit_idx": i + HOLD,
                            "entry_price": float(df["c"].iloc[i]),
                            "direction": direction, "prob": p,
                            "notional": notional, "equity_before": equity}
        curve.append((ts, equity))

    # positions still open at data end cannot exit: none should exist, since
    # entry requires i+4 <= n-1; assert and report.
    open_at_end = position is not None
    print(f"trades: {len(trades)}, fits: {n_fits}, killed: {killed}, "
          f"open_at_end: {open_at_end}")
    if trades:
        print(f"first trade entry: {trades[0]['entry_ts']}, "
              f"last trade exit: {trades[-1]['exit_ts']}")

    # ---------- metrics ----------
    eq = np.array([c[1] for c in curve])
    ts_arr = [c[0] for c in curve]
    peak = np.maximum.accumulate(eq)
    dd = (eq - peak) / peak
    max_dd = float(dd.min())
    max_dd_idx = int(dd.argmin())
    rets = np.array([t["net_ret_pct"] for t in trades]) / 100.0
    wins = [t for t in trades if t["net_ret_pct"] > 0]
    longs = [t for t in trades if t["direction"] == "LONG"]
    shorts = [t for t in trades if t["direction"] == "SHORT"]
    correct = np.array([t["correct"] for t in trades])
    probs = np.array([t["prob_up"] for t in trades])
    actual = np.array([t["actual_up_next4"] for t in trades]).astype(int)
    live_auc = float(roc_auc_score(actual, probs)) if len(np.unique(actual)) > 1 else None
    live_majority = float(max(actual.mean(), 1 - actual.mean()))
    live_acc = float(correct.mean()) if len(correct) else None

    # second half: equity at first 12h close on/after 2025-07-01
    sh_start_pos = next(k for k, t in enumerate(ts_arr) if t >= SECOND_HALF_START)
    eq_sh_start = float(eq[sh_start_pos])
    trades_2h = [t for t in trades if pd.Timestamp(t["entry_ts"]) >= SECOND_HALF_START]
    rets_2h = np.array([t["net_ret_pct"] for t in trades_2h]) / 100.0
    correct_2h = np.array([t["correct"] for t in trades_2h])
    # calendar halves of the trade period
    mid = pd.Timestamp("2026-07-01 00:00", tz="UTC")
    h1 = [t for t in trades if pd.Timestamp(t["entry_ts"]) < mid]
    h2 = [t for t in trades if pd.Timestamp(t["entry_ts"]) >= mid]

    def acc_block(ts_):
        if not ts_:
            return {"n": 0}
        c = np.array([t["correct"] for t in ts_])
        a = np.array([t["actual_up_next4"] for t in ts_]).astype(int)
        maj = float(max(a.mean(), 1 - a.mean()))
        return {"n": len(ts_), "accuracy": round(float(c.mean()), 4),
                "majority_baseline": round(maj, 4),
                "excess_over_majority_pp": round((float(c.mean()) - maj) * 100, 2),
                "p_up": round(float(a.mean()), 4)}

    # daily equity curve (last equity each UTC day)
    daily = {}
    for t, e in curve:
        daily[str(t.date())] = round(float(e), 4)

    # ---------- controls (daily-close convention, as in Part B) ----------
    def daily_closes(coin):
        d1h = a2.load_tf(coin, "1h")
        if d1h is None:
            return None
        d = a2.resample(d1h, "1d")
        return d

    def control(coin):
        """Buy $alloc at first 1d close on/after 2024-09-01; value at Jul 1
        2025 and at last 1d close <= 2026-11-25. Late listers: cash ($1.00 per
        $1 allocated) until listing."""
        d = daily_closes(coin)
        if d is None or len(d) == 0:
            return None
        first = d[d.index >= pd.Timestamp("2024-09-01", tz="UTC")]
        if len(first) == 0:
            return None
        buy = float(first["c"].iloc[0])
        buy_ts = first.index[0]
        end = d[d.index <= WINDOW_END_1D]
        end_price = float(end["c"].iloc[-1])
        jul = d[d.index >= SECOND_HALF_START]
        if buy_ts <= SECOND_HALF_START:
            jul_price = float(jul["c"].iloc[0])
            val_jul1 = jul_price / buy
        else:
            val_jul1 = 1.0  # not yet listed: still cash
        return {"buy_ts": str(buy_ts), "buy_price": buy,
                "jul1_value_per_usd": round(val_jul1, 4),
                "end_value_per_usd": round(end_price / buy, 4)}

    btc = control("BTC")
    ew_per = {}
    ew_missing = []
    for c in COINS100:
        r = control(c)
        if r is None:
            ew_missing.append(c)
        else:
            ew_per[c] = r
    alloc = START_EQUITY / len(COINS100)
    ew_full = round(sum(alloc * v["end_value_per_usd"] for v in ew_per.values())
                    + alloc * len(ew_missing) * 1.0, 4)
    ew_jul1 = round(sum(alloc * v["jul1_value_per_usd"] for v in ew_per.values())
                    + alloc * len(ew_missing) * 1.0, 4)
    btc_full = round(START_EQUITY * btc["end_value_per_usd"], 4)
    btc_jul1 = round(START_EQUITY * btc["jul1_value_per_usd"], 4)

    out = {
        "strategy": "S3 ASTER 12h next-4 LOGREG_PC (worker B3)",
        "design_file": "workerB3_s3_design.md (frozen before backtest)",
        "window": "2024-09-01 to 2026-11-25 (ASTER data from 2025-10-06)",
        "bars_12h": n,
        "first_trade_entry": trades[0]["entry_ts"] if trades else None,
        "last_trade_exit": trades[-1]["exit_ts"] if trades else None,
        "n_model_fits": n_fits,
        "kill_switch_fired": killed,
        "open_position_at_data_end": open_at_end,
        "final_capital_full": round(float(eq[-1]), 4),
        "return_full_pct": round((float(eq[-1]) / START_EQUITY - 1) * 100, 2),
        "equity_second_half_start_2025_07_01": round(eq_sh_start, 4),
        "final_capital_second_half_segment": round(float(eq[-1]), 4),
        "return_second_half_pct": round((float(eq[-1]) / eq_sh_start - 1) * 100, 2),
        "max_drawdown_pct": round(max_dd * 100, 2),
        "max_drawdown_trough_ts": str(ts_arr[max_dd_idx]),
        "peak_equity": round(float(peak.max()), 4),
        "trough_equity": round(float(eq.min()), 4),
        "trades": len(trades),
        "trades_second_half": len(trades_2h),
        "win_rate_pct": round(len(wins) / len(trades) * 100, 2) if trades else None,
        "win_rate_second_half_pct": (round(float(np.mean([t["net_ret_pct"] > 0
            for t in trades_2h])) * 100, 2) if trades_2h else None),
        "mean_net_per_trade_pct": round(float(rets.mean()) * 100, 4) if len(rets) else None,
        "mean_net_per_trade_second_half_pct": (round(float(rets_2h.mean()) * 100, 4)
                                               if len(rets_2h) else None),
        "mean_gross_per_trade_pct": (round(float(np.mean(
            [t["gross_ret_pct"] for t in trades])), 4) if trades else None),
        "total_pnl_usd": round(float(eq[-1]) - START_EQUITY, 4),
        "best_trade_net_pct": round(float(max(rets)) * 100, 2) if len(rets) else None,
        "worst_trade_net_pct": round(float(min(rets)) * 100, 2) if len(rets) else None,
        "longs": {"n": len(longs),
                  "win_rate_pct": round(float(np.mean([t["net_ret_pct"] > 0
                      for t in longs])) * 100, 2) if longs else None,
                  "mean_net_pct": round(float(np.mean([t["net_ret_pct"]
                      for t in longs])), 4) if longs else None},
        "shorts": {"n": len(shorts),
                   "win_rate_pct": round(float(np.mean([t["net_ret_pct"] > 0
                       for t in shorts])) * 100, 2) if shorts else None,
                   "mean_net_pct": round(float(np.mean([t["net_ret_pct"]
                       for t in shorts])), 4) if shorts else None},
        "live_walkforward_accuracy": {
            "overall": {**acc_block(trades),
                        "auc": round(live_auc, 4) if live_auc is not None else None},
            "first_half_trades_2026_01_28_to_2026_06_30": acc_block(h1),
            "second_half_trades_2026_07_01_to_2026_11_25": acc_block(h2),
        },
        "a2_insample_cell_for_comparison": {
            "split50": {"acc": 0.6493, "excess_pp": 11.19, "auc": 0.6903, "n": 402},
            "split60": {"acc": 0.6646, "excess_pp": 12.73, "auc": 0.6703, "n": 322},
            "split70": {"acc": 0.6307, "excess_pp": 10.37, "auc": 0.6361, "n": 241},
            "split80": {"acc": 0.6832, "excess_pp": 11.18, "auc": 0.7413, "n": 161},
            "majority_baseline_range": "0.527-0.571 (always-down; P(up) 0.463-0.473)",
        },
        "controls_daily_close_convention": {
            "btc": {"buy_price_2024_09_01": btc["buy_price"],
                    "full_10usd": btc_full,
                    "jul1_2025_value_of_full_position": btc_jul1,
                    "second_half_segment_return_pct": round(
                        (btc_full / btc_jul1 - 1) * 100, 2)},
            "equal_weight_100": {"full_10usd": ew_full,
                                 "jul1_2025_value_of_full_position": ew_jul1,
                                 "second_half_segment_return_pct": round(
                                     (ew_full / ew_jul1 - 1) * 100, 2),
                                 "coins_missing": ew_missing},
        },
        "equity_curve_12h": [{"ts": str(t), "equity": round(float(e), 4)}
                             for t, e in curve],
        "equity_curve_daily": [{"date": d, "equity": e}
                               for d, e in daily.items()],
        "trades": trades,
    }
    with open(os.path.join(OUT, "workerB3_s3.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("equity_curve_12h", "equity_curve_daily", "trades")},
                     indent=1))


if __name__ == "__main__":
    main()
