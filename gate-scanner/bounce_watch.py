#!/usr/bin/env python3
"""Crash-bounce watch (scanner v11, 2026-11-28).

S1 Later-Legs Crash Bounce, from the informed 3-strategies research
(informed-3-strategies-2026-11-28.md, S1 — frozen rules, replicates
exactly to the cent):
- Buy at the close of a 4h bar down >=10% vs the previous close, ONLY
  when >=1 prior such signal occurred in the last 16h (the 4 bars
  before it). First legs average -0.50%; legs with 1-5 priors +8.68%.
- 1% of equity per trade; NO concurrent-position cap; hold exactly 4
  bars (16h); exit at close; no stop, no target; one position per coin.
- Backtest: $13.66 from $10 (+36.6%), max DD -0.90%, 371 trades, 77.1%
  win — but IN-SAMPLE and FADED (second half +4.30% at +2.57%/trade).
  Sizing must use the RECENT mean (+1.5-2.5%/trade), not the +4.96%
  headline. The held-out test ran 2026-11-28 and Door 1 FAILED on
  fresh coins (frozen S1 +3.75% vs +36.56% in-sample) — this watch
  REPORTS setups, it does not trade, paper/monitor only at 1%, and
  every setup carries the caveat. Its own live record is now the only
  evidence that could revive the rule (John chose KEEP, 2026-11-28).

Every report item carries a plain "action" line for John: actionable
setups say OPEN with entry + the 16h close as the exit (S1 has no
stop-loss and no target by design — the 16h close IS the take-profit,
and there is no stop); first legs say WAIT for more candles; empty
runs say nothing to do and name the next watch time.

Universe: the 100-coin ML list (24 original + 76 new), mapped to Gate
contracts (COIN_USDT), skipping coins with no Gate perp. Derived from
the data directory (research/data/*_klines15), excluding the 12
Phase-10 validation coins.

Runs every 4h, ~15 min after each 4h bar close (03:15 / 07:15 / 11:15 /
15:15 / 19:15 / 23:15 WIB). Uses the latest CLOSED 4h bar only
(open_time < current 4h boundary). Entry = crash bar close (the
backtest's fill); the live price is reported alongside for context.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
import gate_scan as gs

CRASH_PCT = 0.10          # a 4h bar down >=10% vs previous close
PRIOR_WINDOW_BARS = 4     # priors counted over the 4 bars before the latest (16h)
HOLD_BARS = 4             # hold exactly 4 bars (16h), exit at close
SIZING_PCT = 1.0          # 1% of equity per trade (S1)
EXPECTED_RECENT = "+1.5-2.5%/trade (recent mean; headline +4.96% is stale)"
WATCH_SLOTS_WIB = [3, 7, 11, 15, 19, 23]  # watches run 15 min after each 4h close


def next_watch_wib(now_wib):
    """Next watch slot ('HH:MM' WIB) after now."""
    for h in WATCH_SLOTS_WIB:
        if (now_wib.hour, now_wib.minute) < (h, 15):
            return f"{h:02d}:15"
    return "03:15"


def actionable_action(rec):
    """Plain action line for an actionable setup. S1 has no stop and no
    target by design: the 16h close IS the exit (the take-profit), and
    there is no stop-loss — the position rides the full 16h."""
    return (f"OPEN LONG — 1% sizing, entry ${rec['entry']:,.4g}, "
            f"exit at the 16h close by {rec['exit_by_utc'][:16]}Z "
            f"(expected +1.5-2.5%), NO stop-loss by design")


def first_leg_action(rec):
    """Plain action line for a first-leg watch: wait for more candles."""
    return (f"WAIT for more candles — if {rec['contract']} drops >=10% again "
            f"in a 4h bar before {rec['exit_by_utc'][:16]}Z, that second leg "
            f"is an actionable LONG at 1%")


ORIG24 = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
          "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
          "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
FINAL76_PATH = "/home/hatch/workspace/gate-scanner/research/download-76/final-76.json"


def universe():
    """The 100-coin ML list (24 original + 76 new), as coin symbols.
    Authoritative lists only — the data directory holds 25 extra coin
    dirs from intermediate download work that are NOT in the 100, so the
    universe is NOT derived from the directory listing (that bug shipped
    in the first dry run: 125 coins, 13 with no Gate perp)."""
    coins = list(ORIG24)
    with open(FINAL76_PATH) as fh:
        coins += [x["symbol"] for x in json.load(fh)]
    assert len(set(coins)) == 100, f"universe is {len(set(coins))}, not 100"
    return sorted(set(coins))


def gate_contracts(tickers=None):
    """Set of Gate USDT perp contract names. Reuses the tickers fetch
    (which the watch needs anyway for live prices) instead of a second
    large contracts call — Gate's API runs ~3-5s per call from this VM,
    and the watch makes ~100 candle calls already."""
    if tickers is None:
        tickers = gs.fetch("/tickers")
    return {t["contract"] for t in tickers if "contract" in t}


def closed_4h(contract, limit=10):
    """4h candles for a contract, CLOSED bars only, oldest first.
    Returns list of (t_ms, open, high, low, close)."""
    raw = gs.candles(contract, "4h", limit)
    bars = []
    for x in raw:
        bars.append((int(x["t"]) * 1000, gs.f(x["o"]), gs.f(x["h"]),
                     gs.f(x["l"]), gs.f(x["c"])))
    bars.sort(key=lambda b: b[0])
    now_ms = int(time.time() * 1000)
    boundary_ms = (now_ms // (4 * 3600 * 1000)) * (4 * 3600 * 1000)
    return [b for b in bars if b[0] < boundary_ms]


def is_crash(closes, i):
    """Bar i down >=10% vs bar i-1 close."""
    return closes[i] <= 0.90 * closes[i - 1]


def evaluate(closes):
    """Signal evaluation on a list of closes (oldest first).
    Returns (is_crash_latest, priors_16h, crash_pct) for the latest bar.
    A crash bar is down >=10% vs the previous close; priors count crash
    bars in the 4 bars before the latest (16h)."""
    if len(closes) < 2:
        return (False, 0, 0.0)
    latest_i = len(closes) - 1
    crash = is_crash(closes, latest_i)
    crash_pct = ((closes[latest_i - 1] - closes[latest_i]) / closes[latest_i - 1] * 100
                 if crash else 0.0)
    priors = sum(1 for i in range(latest_i - PRIOR_WINDOW_BARS, latest_i)
                 if i >= 1 and is_crash(closes, i))
    return (crash, priors, round(crash_pct, 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--state", default="/home/hatch/workspace/gate-scanner/bounce_state.json")
    args = ap.parse_args()
    now_utc = datetime.now(timezone.utc)
    wib = now_utc + timedelta(hours=7)

    # --- state: open positions + last signal bar seen per coin
    state = {"open_positions": [], "last_signal_bar": {}}
    if os.path.exists(args.state):
        try:
            state = json.load(open(args.state))
        except Exception:
            state = {"open_positions": [], "last_signal_bar": {}}
    open_pos = {p["contract"]: p for p in state.get("open_positions", [])}
    last_sig = state.get("last_signal_bar", {})

    coins = universe()
    # live prices (one call) — also the contract-availability set
    live = {}
    try:
        tickers = gs.fetch("/tickers")
        for t in tickers:
            live[t["contract"]] = gs.f(t["last"])
    except Exception:
        tickers = []
    available = gate_contracts(tickers)
    watch_list = [c + "_USDT" for c in coins if c + "_USDT" in available]
    missing = [c for c in coins if c + "_USDT" not in available]

    actionable, first_leg, exits, errors = [], [], [], []
    for contract in watch_list:
        try:
            bars = closed_4h(contract, limit=10)
        except Exception as e:
            errors.append({"contract": contract, "error": str(e)[:120]})
            continue
        if len(bars) < 6:
            continue
        closes = [b[4] for b in bars]
        latest_i = len(bars) - 1
        latest_t = bars[latest_i][0]
        # --- exits first: close positions whose 16h is up
        if contract in open_pos:
            p = open_pos[contract]
            exit_by = datetime.fromisoformat(p["exit_by_utc"])
            if now_utc >= exit_by:
                # exit bar = the bar closing at exit_by (open = exit_by - 4h)
                exit_bar = None
                for b in bars:
                    if b[0] == int(exit_by.timestamp() * 1000) - 4 * 3600 * 1000:
                        exit_bar = b
                if exit_bar is not None:
                    exit_px = exit_bar[4]
                    pnl = (exit_px - p["entry"]) / p["entry"] * 100
                    exits.append({"contract": contract, "side": "LONG",
                                  "entry": p["entry"], "exit": exit_px,
                                  "pnl_pct": round(pnl, 2),
                                  "entry_time_utc": p["entry_time_utc"],
                                  "exit_time_utc": exit_by.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                  "action": (f"Position closed at ${exit_px:,.4g} "
                                             f"({pnl:+.2f}%) — nothing to do")})
                    del open_pos[contract]
                # else: exit bar not fetched yet — keep the position, retry next run
        # --- new signals: latest closed bar a crash bar?
        crash, priors, crash_pct = evaluate(closes)
        if not crash:
            continue
        if last_sig.get(contract, 0) >= latest_t:
            continue  # same bar already seen on a previous run
        last_sig[contract] = latest_t
        entry_dt = datetime.fromtimestamp(latest_t / 1000, tz=timezone.utc) + timedelta(hours=4)
        rec = {"contract": contract, "side": "LONG",
               "entry": closes[latest_i],
               "entry_time_utc": entry_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
               "exit_by_utc": (entry_dt + timedelta(hours=16)).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "crash_pct": round(crash_pct, 2), "priors_16h": priors,
               "live_price": live.get(contract),
               "sizing_pct": SIZING_PCT,
               "expected_mean": EXPECTED_RECENT,
               "rule": "S1 later-legs crash bounce",
               "caveat": "in-sample, faded; held-out test FAILED on fresh coins — paper/monitor only, 1% sizing max"}
        if priors >= 1 and contract not in open_pos:
            rec["action"] = actionable_action(rec)
            actionable.append(rec)
            open_pos[contract] = {"contract": contract, "entry": closes[latest_i],
                                  "entry_time_utc": rec["entry_time_utc"],
                                  "exit_by_utc": rec["exit_by_utc"],
                                  "crash_pct": rec["crash_pct"], "priors_16h": priors}
        elif priors == 0:
            rec["action"] = first_leg_action(rec)
            first_leg.append(rec)

    # --- save state
    state = {"open_positions": list(open_pos.values()), "last_signal_bar": last_sig,
             "updated_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(args.state, "w") as fh:
        json.dump(state, fh, indent=1)

    # --- run-level action line: one plain sentence for John
    nxt = next_watch_wib(wib)
    if actionable:
        run_action = ("OPEN the LONG(s) above — " +
                      "; ".join(s["action"] for s in actionable))
    elif first_leg:
        run_action = ("WAIT for more candles — " +
                      "; ".join(s["action"] for s in first_leg))
    elif exits:
        run_action = (f"Positions closed — nothing to open, "
                      f"wait for the next watch at {nxt} WIB.")
    else:
        run_action = (f"Nothing to do — no crashes, "
                      f"wait for the next watch at {nxt} WIB.")

    result = {"watch_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "watch_wib": wib.strftime("%Y-%m-%d %H:%M WIB"),
              "universe_coins": len(coins),
              "gate_contracts_checked": len(watch_list),
              "no_gate_perp": missing,
              "action": run_action,
              "actionable": actionable,
              "first_leg_watch_only": first_leg,
              "exits": exits,
              "open_positions": list(open_pos.values()),
              "errors": errors}
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w") as fh:
            json.dump(result, fh, indent=1)

    # --- human summary
    print(f"Bounce watch {result['watch_wib']} — {len(watch_list)} Gate contracts checked, "
          f"{len(missing)} of the 100 coins have no Gate perp.")
    for s in actionable:
        print(f"  ACTIONABLE LONG {s['contract']} entry ${s['entry']:,.4g} "
              f"(crash -{s['crash_pct']}%, {s['priors_16h']} priors) "
              f"exit by {s['exit_by_utc'][:16]}Z, 1% sizing, live ${s['live_price']}")
        print(f"    Action: {s['action']}")
    for s in first_leg:
        print(f"  FIRST LEG (watch only) {s['contract']} crash -{s['crash_pct']}% "
              f"— no priors in 16h, not actionable yet")
        print(f"    Action: {s['action']}")
    for e in exits:
        print(f"  EXIT {e['contract']} ${e['entry']:,.4g} -> ${e['exit']:,.4g} "
              f"({e['pnl_pct']:+.2f}%)")
        print(f"    Action: {e['action']}")
    if open_pos:
        print(f"  Open bounce positions: {len(open_pos)}")
    if errors:
        print(f"  Errors: {len(errors)} contracts skipped")
    print(f"  Action: {run_action}")
    print(f"  Caveat: S1 is in-sample and faded; held-out test FAILED on fresh "
          f"coins (Door 1 closed); paper/monitor only at 1%.")
    return result


if __name__ == "__main__":
    main()
