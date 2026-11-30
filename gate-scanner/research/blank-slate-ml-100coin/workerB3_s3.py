#!/usr/bin/env python3
"""Worker B3 — trade-test STRATEGY S3 (4h Mean-Reversion Fade), rules FROZEN.

Data used: ONLY Binance 4h klines in
  ~/workspace/gate-scanner/research/data/{coin}_klines4h/
plus the frozen spec in the task brief. Nothing else was read.

Rules (frozen, verbatim from brief):
- 4h bars. Signal at close of a 4h bar if |bar return| >= 2% (close vs
  previous close): bar DOWN -> BUY at close; bar UP -> SHORT at close.
- Entry at signal bar close (fill at close, zero slippage — assumption).
- Exit at close of the 4th 4h bar after entry (16h hold). NO stop, NO target.
- One position per coin at a time; signal while holding that coin -> skip.
- Sizing 2% of current equity per trade. Max 5 concurrent. If >5 signals
  fire at the same bar close, take the 5 with LARGEST |bar return|,
  tie-break alphabetical by coin symbol.
- Fees 0.15% round trip (0.075% entry + 0.075% exit) on notional.
- Kill-switch: equity < $8.00 at any point -> STOP trading entirely,
  remaining equity sits in cash. (Implemented: no new entries after the
  breach; already-open positions still exit at their scheduled close.
  Never fired in this run — see report.)
- Window 1 Sep 2024 -> 25 Nov 2026. Initial capital $10.
  Warmup: needs 2 bars; trades from the 2nd bar onward.

Accounting assumptions (stated, not in the brief):
- Net return per trade on notional = side*(exit/entry - 1) - 0.0015.
  (0.15% of notional; exit-leg fee on exit notional ignored — difference
  is second-order, <0.01% of notional on a 2% move.)
- Equity changes only at exits (positions carried at entry value, no
  mark-to-market). At a bar close, exits are processed BEFORE entries,
  and all entries at that close size off the same post-exit equity.
- A signal is only taken if its scheduled exit bar (i+4) exists in the
  coin's data inside the window; otherwise the signal is not counted
  as a trade (it could not complete the frozen 16h hold).
- "Second half" = on/after 1 Jul 2025 00:00 UTC (per brief: equity at
  1 Jul 2025 and at end). Second-half trades = trades ENTERED on/after
  1 Jul 2025. Second-half equity snapshot = equity after the last bar
  close before 1 Jul 2025 00:00 UTC.
"""
import csv
import json
import math
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

DATA = Path.home() / "workspace/gate-scanner/research/data"
OUTDIR = Path.home() / "workspace/gate-scanner/research/blank-slate-ml-100coin"

UNIVERSE = """BTC ETH BNB PEPE SOL LINK TAO RENDER FET AXS SAND IMX ARB OP STRK PENDLE QNT
POLYX FIL AR THETA UNI AAVE INJ HYPE TRX ZEC SUI ASTER WLFI ONDO WLD SHIB PUMP JUP
MORPHO ENA KITE SKY NIGHT JST DASH AWE WIN DUSK PORTAL SYN GPS DODO MUBARAK LUNC
BANANAS31 GNO DCR CAKE SUN RIF BROCCOLI714 ATM GMX PENGU TRUMP VET FLOKI W BONK ZK
VIRTUAL PNUT HAEDAL 1MBABYDOGE LPT BAT TWT MANA COMP ZRX EIGEN SFP GRT ENJ SUSHI
1INCH HOT CRV ETHFI CHZ SNX XVS ENS 2Z S POL PYTH NEO KMNO RSR AERO ICP ALGO""".split()
assert len(UNIVERSE) == 100, len(UNIVERSE)
IGNORE = "DOGE XRP ADA LTC DOT NEAR ATOM AVAX BCH ETC XLM HBAR".split()

START = int(datetime(2024, 9, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_EXCL = int(datetime(2026, 11, 26, tzinfo=timezone.utc).timestamp() * 1000)  # bars starting < 26 Nov
HALF = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)

FEE_RT = 0.0015
SIZE_FRAC = 0.02
MAX_POS = 5
KILL = 8.00
START_EQ = 10.0


def load_coin(symbol):
    """Return (times_ms list, closes list) for 4h bars in window, sorted, deduped."""
    d = DATA / f"{symbol.lower()}_klines4h"
    rows = {}
    for zf in sorted(d.glob("*.zip")):
        with zipfile.ZipFile(zf) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                text = z.read(name).decode()
                for line in text.splitlines():
                    if not line.strip():
                        continue
                    parts = line.split(",")
                    t = int(parts[0])
                    if t >= 10**14:
                        t //= 1000  # µs -> ms
                    if t < START or t >= END_EXCL:
                        continue
                    rows[t] = float(parts[4])  # close; dedupe on open_time (first wins)
    times = sorted(rows)
    return times, [rows[t] for t in times]


def main():
    # ---- load all coins (closes only) ----
    data = {}
    missing = []
    for sym in UNIVERSE:
        d = DATA / f"{sym.lower()}_klines4h"
        if not d.is_dir():
            missing.append(sym)
            continue
        times, closes = load_coin(sym)
        data[sym] = (times, closes)
    print(f"loaded {len(data)} coins, missing dirs: {missing}")
    for sym in UNIVERSE:
        n = len(data[sym][0]) if sym in data else 0
        if n == 0:
            print(f"WARNING: {sym} has 0 bars in window")

    # ---- precompute per-coin signals: list of (bar_idx, time_ms, ret, side) ----
    # side +1 = LONG (fade down bar), -1 = SHORT (fade up bar)
    signals = defaultdict(list)  # time_ms -> list of (absret, symbol, ret, side, exit_time, entry_idx)
    total_signals = 0
    for sym, (times, closes) in data.items():
        idx_of = {t: i for i, t in enumerate(times)}
        for i in range(1, len(times)):
            ret = closes[i] / closes[i - 1] - 1.0
            if abs(ret) < 0.02:
                continue
            if i + 4 >= len(times):
                continue  # exit bar does not exist in window -> cannot complete hold
            total_signals += 1
            side = 1 if ret < 0 else -1
            signals[times[i]].append((abs(ret), sym, ret, side, times[i + 4], i))

    timeline = sorted(set(list(signals.keys()) + [t for times, _ in data.values() for t in times]))
    # exit events: time_ms -> list of positions (filled at entry)
    # We simulate chronologically over the union of all bar times.
    equity = START_EQ
    peak = equity
    max_dd = 0.0
    max_dd_peak_t = None
    max_dd_trough_t = None
    killed = False
    kill_time = None
    open_pos = {}  # symbol -> position dict
    trades = []
    skipped_cap = 0
    skipped_holding = 0
    skipped_no_exit = 0  # counted separately below (not in signals dict)
    equity_jul1 = None
    daily_eq = {}  # date str -> equity after last bar of that day

    # count signals dropped for missing exit bar (for reporting completeness)
    for sym, (times, closes) in data.items():
        for i in range(1, len(times)):
            ret = closes[i] / closes[i - 1] - 1.0
            if abs(ret) >= 0.02 and i + 4 >= len(times):
                skipped_no_exit += 1

    prev_day = None
    for t in timeline:
        # snapshot equity at 1 Jul 2025 (after last bar before HALF)
        if equity_jul1 is None and t >= HALF:
            equity_jul1 = equity
        # 1) exits at this bar close
        exiting = [p for p in list(open_pos.values()) if p["exit_time"] == t]
        for p in exiting:
            sym = p["symbol"]
            _, closes = data[sym]
            exit_price = closes[p["exit_idx"]]
            gross = p["side"] * (exit_price / p["entry_price"] - 1.0)
            net = gross - FEE_RT
            pnl = p["notional"] * net
            equity += pnl
            trade = dict(p)
            trade.update(exit_price=exit_price, gross_ret=gross, net_ret=net, pnl=pnl)
            trades.append(trade)
            del open_pos[sym]
        # drawdown tracking (equity only moves at exits)
        if equity > peak:
            peak = equity
        dd = (peak - equity) / peak if peak > 0 else 0.0
        if dd > max_dd:
            max_dd = dd
            max_dd_peak_t = peak
            max_dd_trough_t = equity
        # kill-switch check (after exits)
        if not killed and equity < KILL:
            killed = True
            kill_time = t
        # 2) entries at this bar close
        if not killed and t in signals:
            cands = []
            for absret, sym, ret, side, exit_time, entry_idx in signals[t]:
                if sym in open_pos:
                    skipped_holding += 1
                    continue
                cands.append((absret, sym, ret, side, exit_time, entry_idx))
            # largest |ret| first, tie-break alphabetical
            cands.sort(key=lambda c: (-c[0], c[1]))
            free = MAX_POS - len(open_pos)
            take, skip = cands[:free], cands[free:]
            skipped_cap += len(skip)
            for absret, sym, ret, side, exit_time, entry_idx in take:
                times, closes = data[sym]
                notional = SIZE_FRAC * equity
                open_pos[sym] = dict(
                    symbol=sym, side=side, side_name="LONG" if side == 1 else "SHORT",
                    entry_time=t, entry_idx=entry_idx, entry_price=closes[entry_idx],
                    exit_time=exit_time, exit_idx=entry_idx + 4,
                    bar_ret=ret, notional=notional,
                )
        # daily equity (after processing this bar)
        day = datetime.fromtimestamp(t / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
        daily_eq[day] = equity

    if equity_jul1 is None:
        equity_jul1 = equity
    # fill any missing calendar days in the curve (carry last equity forward)
    all_days = []
    d0 = datetime(2024, 9, 1, tzinfo=timezone.utc)
    d1 = datetime(2026, 11, 25, tzinfo=timezone.utc)
    cur = d0
    last = START_EQ
    curve = {}
    while cur <= d1:
        ds = cur.strftime("%Y-%m-%d")
        if ds in daily_eq:
            last = daily_eq[ds]
        curve[ds] = round(last, 6)
        cur = datetime.fromordinal(cur.toordinal() + 1).replace(tzinfo=timezone.utc)

    # ---- trade stats ----
    def stats(ts):
        if not ts:
            return dict(n=0, wins=0, win_rate=None, mean_net=None, worst=None, total_pnl=0.0)
        wins = sum(1 for x in ts if x["net_ret"] > 0)
        return dict(
            n=len(ts),
            wins=wins,
            win_rate=wins / len(ts),
            mean_net=sum(x["net_ret"] for x in ts) / len(ts),
            worst=min(x["net_ret"] for x in ts),
            best=max(x["net_ret"] for x in ts),
            total_pnl=sum(x["pnl"] for x in ts),
        )

    second = [x for x in trades if x["entry_time"] >= HALF]
    longs = [x for x in trades if x["side"] == 1]
    shorts = [x for x in trades if x["side"] == -1]
    longs2 = [x for x in second if x["side"] == 1]
    shorts2 = [x for x in second if x["side"] == -1]

    # ---- controls ----
    def control_btc():
        times, closes = data["BTC"]
        p_start = closes[0]  # first bar >= 1 Sep 2024
        p_end = closes[-1]
        # last close before 1 Jul 2025
        pj = None
        for t, c in zip(times, closes):
            if t < HALF:
                pj = c
            else:
                break
        full_net = p_end / p_start - 1 - FEE_RT
        v_jul1 = START_EQ * pj / p_start
        v_end = START_EQ * (1 + full_net)
        return dict(
            entry_price=p_start, end_price=p_end, jul1_price=pj,
            entry_time=times[0], end_time=times[-1],
            full_final=round(v_end, 4), full_return=full_net,
            jul1_value=round(v_jul1, 4),
            second_half_final=round(v_end, 4),
            second_half_return=v_end / v_jul1 - 1,
        )

    def control_ew():
        v_jul1 = 0.0
        v_end = 0.0
        per_coin = {}
        for sym, (times, closes) in data.items():
            if not times:
                v_jul1 += 0.10
                v_end += 0.10
                per_coin[sym] = dict(first=None, end_value=0.10)
                continue
            p_first = closes[0]
            p_end = closes[-1]
            pj = None
            for t, c in zip(times, closes):
                if t < HALF:
                    pj = c
                else:
                    break
            if pj is None:
                v_jul1 += 0.10  # not yet listed at Jul 1 -> cash
            else:
                v_jul1 += 0.10 * pj / p_first
            v_end += 0.10 * (p_end / p_first - FEE_RT)
            per_coin[sym] = dict(first_close=p_first, end_value=round(0.10 * (p_end / p_first - FEE_RT), 4))
        return dict(
            full_final=round(v_end, 4), full_return=v_end / START_EQ - 1,
            jul1_value=round(v_jul1, 4),
            second_half_final=round(v_end, 4),
            second_half_return=v_end / v_jul1 - 1,
        )

    btc_c = control_btc()
    ew_c = control_ew()

    result = dict(
        strategy="S3 4h Mean-Reversion Fade",
        worker="B3",
        window=dict(start="2024-09-01", end="2026-11-25", second_half_start="2025-07-01"),
        initial_capital=START_EQ,
        final_capital=round(equity, 4),
        total_return=equity / START_EQ - 1,
        equity_at_2025_07_01=round(equity_jul1, 4),
        second_half_final=round(equity, 4),
        second_half_return=equity / equity_jul1 - 1,
        max_drawdown=max_dd,
        max_drawdown_pct=round(max_dd * 100, 2),
        kill_switch_fired=killed,
        kill_switch_time=(datetime.fromtimestamp(kill_time / 1000, tz=timezone.utc).isoformat() if kill_time else None),
        open_positions_at_end=len(open_pos),
        signals_total=total_signals,
        signals_skipped_by_5cap=skipped_cap,
        signals_skipped_already_holding=skipped_holding,
        signals_skipped_no_exit_bar_in_window=skipped_no_exit,
        trades_full=stats(trades),
        trades_second_half=stats(second),
        longs_full=stats(longs),
        shorts_full=stats(shorts),
        longs_second_half=stats(longs2),
        shorts_second_half=stats(shorts2),
        control_btc_buy_hold=btc_c,
        control_equal_weight_100=ew_c,
        equity_curve_daily=curve,
        trades=[
            dict(symbol=x["symbol"], side=x["side_name"], entry_time=datetime.fromtimestamp(x["entry_time"] / 1000, tz=timezone.utc).isoformat(),
                 exit_time=datetime.fromtimestamp(x["exit_time"] / 1000, tz=timezone.utc).isoformat(),
                 entry_price=x["entry_price"], exit_price=x["exit_price"], bar_ret=round(x["bar_ret"], 6),
                 notional=round(x["notional"], 6), gross_ret=round(x["gross_ret"], 6),
                 net_ret=round(x["net_ret"], 6), pnl=round(x["pnl"], 6))
            for x in trades
        ],
    )
    OUTDIR.mkdir(parents=True, exist_ok=True)
    with open(OUTDIR / "workerB3_s3.json", "w") as f:
        json.dump(result, f, indent=2)

    # console summary
    print(json.dumps({k: v for k, v in result.items() if k not in ("equity_curve_daily", "trades")}, indent=2, default=str))
    print("curve days:", len(curve), "trades:", len(trades))


if __name__ == "__main__":
    main()
