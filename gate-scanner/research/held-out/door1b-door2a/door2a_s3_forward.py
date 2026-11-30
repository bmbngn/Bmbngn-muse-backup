#!/usr/bin/env python3
"""DOOR 2a — S3 ASTER 12h next-4 LogReg, FORWARD test on 26-27 Nov 2026 data.

Frozen rule, verbatim from workerB3_s3_design.md (B3):
  A2's feats_w1 (10 features) + fit_lr (StandardScaler + LogReg C=1.0),
  p > 0.5 -> LONG else SHORT; hold exactly 4 bars (48h), exit at close;
  2% of equity per trade, max 1 concurrent; 0.15% round-trip fee on
  notional; walk-forward expanding-window refits at the first entry
  decision on/after the 1st of each month + first-ever fit; training rows
  j with j+4 <= i (label fully known at bar i close); warmup 200 labelled
  rows; kill-switch equity < $8.00. 12h bars resampled from 1h exactly as
  A2 did (NOT native 12h files). Fill at close, zero slippage.

Method: rerun B3's FULL walk-forward loop on the extended data
(ASTER 1h through 27 Nov 23:00 UTC -> 12h bars through 27 Nov 12:00
open / 28 Nov 00:00 close) so the monthly-refit schedule and model
state are exactly what B3's frozen schedule produces, then report ONLY
the trades whose entry decision falls at a 12h close on/after
2026-11-26 00:00 UTC (entry bar opening 2026-11-25 12:00 UTC or later).
Forward equity base = equity after the last 12h bar closing before
26 Nov 00:00 UTC (bar opening 2026-11-25 00:00, closing 2026-11-25
12:00), carried from the full rerun; also normalised to $10.
28 Nov daily zips are 404 on Binance Vision (not published yet), so
no 12h bar opens after 27 Nov 12:00 UTC.
NO rule was changed, tuned, or re-derived.
"""
import os, json, importlib.util
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/held-out/door1b-door2a")
os.makedirs(OUT, exist_ok=True)

_spec = importlib.util.spec_from_file_location(
    "a2", os.path.expanduser(
        "~/workspace/gate-scanner/research/informed-ml-100coin/workerA2_tail_hetero.py"))
a2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a2)

START_EQUITY = 10.0
SIZE_FRAC = 0.02
FEE_RT = 0.0015
MIN_TRAIN = 200
KILL_EQUITY = 8.00
HOLD = 4
FWD_START = pd.Timestamp("2026-11-26 00:00", tz="UTC")  # entry-decision close >= this


def main():
    df1h = a2.load_tf("ASTER", "1h")
    df = a2.resample(df1h, "12h")
    del df1h
    n = len(df)
    X, fwd1, fwd4 = a2.feats_w1(df)
    x_ok = ~np.isnan(X).any(axis=1)
    y4 = (fwd4 > 0)
    print(f"ASTER 12h bars (resampled from 1h): {n}, first {df.index[0]}, last open {df.index[-1]}, last close {df.index[-1] + pd.Timedelta(hours=12)}")
    print(f"X-finite rows: {int(x_ok.sum())}, first {df.index[np.where(x_ok)[0][0]]}, last valid {df.index[np.where(x_ok)[0][-1]]}")

    equity = START_EQUITY
    position = None
    model = None
    last_fit_month = None
    killed = False
    trades = []
    curve = []
    n_fits = 0
    fit_log = []

    def train_rows(i):
        return np.where(x_ok & (np.arange(n) + HOLD <= i))[0]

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
                "entry_open": str(df.index[position["entry_idx"]]),
                "entry_close": str(df.index[position["entry_idx"]] + pd.Timedelta(hours=12)),
                "exit_open": str(ts),
                "exit_close": str(ts + pd.Timedelta(hours=12)),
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
                    fit_log.append({"fit_bar_open": str(ts), "month": f"{ts.year}-{ts.month:02d}",
                                    "n_train_rows": int(len(tr_idx))})
                p = float(model.predict_proba(X[i].reshape(1, -1))[0, 1])
                direction = 1 if p > 0.5 else -1
                notional = SIZE_FRAC * equity
                position = {"entry_idx": i, "exit_idx": i + HOLD,
                            "entry_price": float(df["c"].iloc[i]),
                            "direction": direction, "prob": p,
                            "notional": notional, "equity_before": equity}
        curve.append((ts, equity))

    open_at_end = position is not None
    print(f"full rerun: trades={len(trades)}, fits={n_fits}, killed={killed}, open_at_end={open_at_end}")
    print(f"full-rerun final equity: ${equity:.4f} (B3 reference: $10.0794 on data to 25 Nov)")

    # ---- forward slice: entry decisions at closes >= 2026-11-26 00:00 UTC ----
    fwd_trades = [t for t in trades if pd.Timestamp(t["entry_close"]) >= FWD_START]
    # equity base: equity after the last 12h bar closing strictly before 26 Nov 00:00
    # (bar opening 2026-11-25 00:00, closing 2026-11-25 12:00). curve is (bar open, equity
    # after that bar's processing); the bar closing 25 Nov 12:00 is the last one before FWD_START.
    base_idx = next(k for k, (t, e) in enumerate(curve)
                    if t + pd.Timedelta(hours=12) >= FWD_START) - 1
    eq_base = float(curve[base_idx][1])
    eq_base_ts = str(curve[base_idx][0] + pd.Timedelta(hours=12))
    # forward equity path: start at eq_base, apply forward trades' pnl in order
    eq_fwd = eq_base
    for t in fwd_trades:
        eq_fwd = t["equity_after"] if abs(t["equity_before"] - eq_fwd) < 1e-9 else eq_fwd + t["pnl_usd"]
    # NOTE: equity_after in the full rerun already reflects the same pnl sequence
    # (no other trades intervene between forward trades by construction: max 1
    # concurrent, entries only when flat). Verify consistency:
    if fwd_trades:
        assert abs(eq_fwd - fwd_trades[-1]["equity_after"]) < 1e-6, "forward equity chain mismatch"
    fwd_final = float(eq_fwd)
    fwd_norm10 = round(10.0 * fwd_final / eq_base, 4) if eq_base else None

    correct = [t["correct"] for t in fwd_trades]
    actual = np.array([t["actual_up_next4"] for t in fwd_trades]).astype(int) if fwd_trades else np.array([])
    probs = np.array([t["prob_up"] for t in fwd_trades]) if fwd_trades else np.array([])
    live_auc = None
    if len(fwd_trades) >= 2 and len(np.unique(actual)) > 1:
        live_auc = float(roc_auc_score(actual, probs))
    maj = float(max(actual.mean(), 1 - actual.mean())) if len(actual) else None

    # forward entry opportunities that were NOT taken (diagnostic: why so few?)
    # entry bars with close >= FWD_START where a decision could have been made
    fwd_entry_bars = []
    for i in range(n):
        close_ts = df.index[i] + pd.Timedelta(hours=12)
        if close_ts >= FWD_START:
            fwd_entry_bars.append({"bar_open": str(df.index[i]), "bar_close": str(close_ts),
                                   "valid_features": bool(x_ok[i]),
                                   "exit_bar_exists": bool(i + HOLD <= n - 1),
                                   "close_price": round(float(df["c"].iloc[i]), 4)})

    out = {
        "strategy": "S3 ASTER 12h next-4 LOGREG_PC forward test (DOOR 2a)",
        "design_file": "workerB3_s3_design.md (frozen before backtest); A2 loader/resampler/feats_w1/fit_lr imported verbatim",
        "method": "Full B3 walk-forward rerun on extended data (ASTER 1h through 2026-11-27 23:00 UTC), "
                  "then forward slice = trades whose entry decision falls at a 12h close on/after "
                  "2026-11-26 00:00 UTC. Monthly expanding-window refits, no lookahead (train rows j+4 <= i), "
                  "2% sizing, 0.15% round-trip fee, max 1 concurrent, hold exactly 4 bars. "
                  "NO rule changed, tuned, or re-derived.",
        "data": {"location": "~/workspace/gate-scanner/research/data/aster_klines1h/ "
                             "(daily zips 2026-11-26 and 2026-11-27 added; 2026-11-28 daily zip 404 on "
                             "Binance Vision — not published yet)",
                 "bars_12h_total": n,
                 "first_12h_bar_open": str(df.index[0]),
                 "last_12h_bar_open": str(df.index[-1]),
                 "last_12h_bar_close": str(df.index[-1] + pd.Timedelta(hours=12)),
                 "valid_feature_rows": int(x_ok.sum()),
                 "n_model_fits_full_rerun": n_fits,
                 "fit_log": fit_log,
                 "full_rerun_final_equity": round(float(equity), 4),
                 "full_rerun_trades": len(trades),
                 "b3_reference_full_window": {"final_capital": 10.0794, "trades": 150,
                                              "live_accuracy": 0.6467, "auc": 0.6271},
                 "kill_switch_fired": killed,
                 "open_position_at_data_end": open_at_end,
                 "last_3_trades_full_rerun": trades[-3:]},
        "forward_window": {"entry_decisions_from_close": "2026-11-26 00:00 UTC",
                           "entry_bars_in_window": fwd_entry_bars,
                           "equity_base_usd": round(eq_base, 4),
                           "equity_base_at_close": eq_base_ts,
                           "forward_trades": fwd_trades,
                           "n_forward_trades": len(fwd_trades),
                           "forward_final_equity": round(fwd_final, 4),
                           "forward_return_pct_on_base": round((fwd_final / eq_base - 1) * 100, 4) if eq_base else None,
                           "forward_final_equity_normalised_to_10usd": fwd_norm10,
                           "forward_correct_count": int(sum(correct)) if correct else 0,
                           "forward_accuracy_counts": (f"{int(sum(correct))} correct of {len(correct)}"
                                                       if correct else "no forward trades — no accuracy to report"),
                           "forward_majority_baseline_always_down_share": round(maj, 4) if maj is not None else None,
                           "forward_excess_over_majority_pp": (round((np.mean(correct) - maj) * 100, 2)
                                                                if correct and maj is not None else None),
                           "forward_auc": round(live_auc, 4) if live_auc is not None else None,
                           "forward_auc_note": ("AUC not computable: fewer than 2 forward trades / "
                                                "single class" if live_auc is None else None),
                           "forward_wins_count": sum(1 for t in fwd_trades if t["net_ret_pct"] > 0),
                           "forward_mean_net_per_trade_pct": (round(float(np.mean([t["net_ret_pct"] for t in fwd_trades])), 4)
                                                              if fwd_trades else None)},
    }
    with open(os.path.join(OUT, "door2a_s3_forward.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"bars_12h": n, "full_rerun_trades": len(trades),
                      "full_rerun_final": round(float(equity), 4),
                      "forward_trades": len(fwd_trades),
                      "forward_entry_bars": len(fwd_entry_bars),
                      "eq_base": round(eq_base, 4), "fwd_final": round(fwd_final, 4),
                      "fwd_correct": f"{int(sum(correct))}/{len(correct)}" if correct else "n/a"},
                     indent=1))
    print("WROTE door2a_s3_forward.json")


if __name__ == "__main__":
    main()
