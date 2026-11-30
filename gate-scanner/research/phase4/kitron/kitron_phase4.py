#!/usr/bin/env python3
"""Phase 4 — S10 Kitron 15-min mean reversion at fixed 20x isolated leverage.
Paper trade only. No real money, no scanner changes.

Strategy (Phase 2, ~/workspace/gate-scanner/research/strategy-bakeoff/):
  fade the previous 15m bar, hold one 15m bar. Phase 2 traded every bar,
  top-|prev-return| coin per bar under the ladder: 49,247 trades, win 43.0%,
  mean gross +0.0405%/trade (log), mean net -0.1095%/trade, final $0.0044.

Phase 4 changes (this script):
  * Fixed 20x isolated leverage, margin 10% of equity per position,
    notional = 20 x margin, $1 notional minimum.
  * Signals ONLY at the 3 live scan slots (04:15 / 13:15 / 21:00 WIB).
    At a slot, each coin yields ONE candidate from the just-closed 15m bar
    (prev return = that bar's return; entry at its close = open of the
    next 15m bar; hold that bar). No bars after the slot time are used.
  * Each WIB day, rank that day's candidates (max 72 = 24 coins x 3 slots)
    by |prev log-return| and take the TOP 4, one per coin (distinct coins).
    HEADLINE mode = this daily ranking, exactly as specified.
  * CAUSAL variant (robustness only): process slots in time order, take the
    top candidates per slot until the 4/day quota is hit. Reported beside
    the headline so the within-day selection lookahead in the headline
    (a later slot's |prev| can displace an earlier slot's trade) is
    quantified, not hidden.
  * Stop = 0.8 x liquidation distance (S10 has no natural SL in Phase 2;
    the cap IS the stop). If the hold bar's adverse extreme reaches the
    stop first, exit at the stop. Liquidation ONLY on a gap: if the hold
    bar OPENS beyond the liquidation price, the position liquidates
    (full margin lost). Else exit at the hold-bar close.
  * Costs: 0.15% round-trip on notional. Funding: Gate history
    (2026-06-01 -> 2026-11-27 only; 1 Jul 2025 -> 31 May 2026 is
    funding-neutral by necessity — the 180-day wall). A 15-min hold spans
    a settlement only if a settlement timestamp falls in (entry, exit].
  * Lives: 3. A life ends when equity can no longer open a $1-notional
    position under the 10%-margin sizing rule — see THRESHOLD NOTE below.
  * Window: WIB days 2025-07-01 .. 2026-11-25 inclusive (513 days).
    Last entries 25 Nov 2026 14:00 UTC; every hold completes inside data.

THRESHOLD NOTE — the task specifies a life-end threshold of $0.0515
($0.05 margin for a $1 notional + $0.0015 fee buffer). That number is
arithmetically inconsistent with the task's own sizing rule:
margin = 10% of equity, notional = 20 x margin = 2 x equity, so a
$1-notional position needs equity >= $0.50 (margin $0.05 = 10% x $0.50).
At $0.0515 equity, 10% sizing gives $0.103 notional — the position
"cannot open" per the task's own rule — and equity can never trade its
way down to $0.0515 (trades stop below $0.50, equity is then frozen, the
life would stall forever with lives unburned). Operative threshold used
here: $0.50. The literal-$0.0515 counterfactual (life 1 stalls at its
first dip below $0.50, no reset) is reported in results.json / the report
so the parent can apply a uniform ruling across Phase 4 workers.

Accounting: cash + locked margins + unrealised PnL = equity, checked at
every close; sum(net $ per trade) == life final - $1.00, verified to
4 decimals per life. Money PnL uses SIMPLE returns (log returns are
reported alongside for the Phase 2 comparison only).
"""
import csv, glob, io, json, math, os, re, sys, zipfile
from datetime import datetime, timedelta, timezone, date
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHASE4 = os.path.dirname(HERE)
sys.path.insert(0, PHASE4)
from liquidation import liq_distance, liq_price, sl_cap, MMR  # noqa: E402

DATA = "/home/hatch/workspace/gate-scanner/research/data"
FUNDING_CSV = os.path.join(PHASE4, "funding", "funding_24coins.csv")
UTC = timezone.utc
WIB = timezone(timedelta(hours=7))
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
         "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
         "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]
LEV = 20
FEE_RT = 0.0015          # 0.15% round-trip on notional
MARGIN_FRAC = 0.10       # margin per position = 10% of equity
NOTIONAL_MIN = 1.0       # $1 notional minimum per position
LIFE_THRESHOLD = 0.50    # operative: min equity that can open $1 notional
LIFE_THRESHOLD_SPEC = 0.0515  # task-specified value (see THRESHOLD NOTE)
MAX_LIVES = 3
PER_DAY = 4
SLOT_WIB = [(4, 15), (13, 15), (21, 0)]
DAY0 = date(2025, 7, 1)
DAY1 = date(2026, 11, 25)
BAR_MS = 15 * 60 * 1000

def ms(dt):
    return int(dt.timestamp() * 1000)

def iso(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, UTC).strftime("%Y-%m-%d %H:%M UTC")

# ---------------------------------------------------------------- funding
def load_funding():
    """coin -> (sorted settlement timestamps ms floored to the hour, rates)."""
    out = defaultdict(list)
    with open(FUNDING_CSV, newline="") as fh:
        for r in csv.DictReader(fh):
            t = datetime.strptime(r["timestamp_utc"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
            tms = ms(t)
            tms = tms - (tms % 3600000)  # floor :01/:03 seconds to the hour
            out[r["coin"]].append((tms, float(r["funding_rate"])))
    for c in out:
        out[c].sort()
    return out

FUND = load_funding()
FUND_TS = {c: np.array([t for t, _ in v], dtype=np.int64) for c, v in FUND.items()}
FUND_RT = {c: np.array([r for _, r in v], dtype=float) for c, v in FUND.items()}

def funding_for(coin, entry_ms, exit_ms, notional, side):
    """Funding cost $ for a position open (entry, exit]. Long pays +rate,
    short pays -rate. Returns (cost_$, n_events)."""
    ts = FUND_TS.get(coin)
    if ts is None or len(ts) == 0:
        return 0.0, 0
    i0 = int(np.searchsorted(ts, entry_ms, side="right"))
    i1 = int(np.searchsorted(ts, exit_ms, side="right"))
    if i1 <= i0:
        return 0.0, 0
    rates = FUND_RT[coin][i0:i1]
    sign = 1.0 if side == "LONG" else -1.0
    return float(sign * np.sum(rates) * notional), int(i1 - i0)

# ---------------------------------------------------------------- 15m data
def load_15m(coin):
    """Reused loader logic from strategy-bakeoff/bakeoff.py load_15m
    (same Binance Vision zip parsing, same microsecond handling), restricted
    to months 2025-06..2026-11 and the window range. Returns dict
    t_ms -> (o, h, l, c)."""
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines15")
    t_lo = ms(datetime(2025, 6, 30, 20, 0, tzinfo=UTC))
    t_hi = ms(datetime(2026, 11, 25, 15, 0, tzinfo=UTC))
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        m = re.search(r"(\d{4}-\d{2})", os.path.basename(zpath))
        if not m or not ("2025-06" <= m.group(1) <= "2026-11"):
            continue
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                first = txt.readline()
                has_header = not first.split(",")[0].strip().lstrip("-").isdigit()
                lines = ([first] if not has_header else []) + txt.readlines()
                for line in lines:
                    p = line.strip().split(",")
                    if len(p) < 6:
                        continue
                    t = int(float(p[0]))
                    if t >= 10**14:
                        t //= 1000
                    if t_lo <= t <= t_hi:
                        rows[t] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]))
    return rows

# ---------------------------------------------------------------- signals
def build_candidates():
    """One candidate per coin per slot: fade the just-closed 15m bar.
    Returns (candidates, stats) where candidates is a list of dicts."""
    days = []
    d = DAY0
    while d <= DAY1:
        days.append(d)
        d += timedelta(days=1)
    # slot UTC datetimes per WIB day
    slots = []  # (wib_date, slot_idx, slot_ms_utc)
    for wd in days:
        for si, (hh, mm) in enumerate(SLOT_WIB):
            s = datetime(wd.year, wd.month, wd.day, hh, mm, tzinfo=WIB).astimezone(UTC)
            slots.append((wd, si, ms(s)))
    slot_by_ms = {s: (wd, si) for wd, si, s in slots}
    cands = []
    stats = {"slots": len(slots), "days": len(days), "missing_bar": 0,
             "zero_prev": 0, "open_ne_entry": 0, "max_open_entry_diff_pct": 0.0,
             "prev_nan": 0}
    for ci, coin in enumerate(COINS):
        bars = load_15m(coin)
        for wd, si, sms in slots:
            pb = bars.get(sms - BAR_MS)
            hb = bars.get(sms)
            if pb is None or hb is None:
                stats["missing_bar"] += 1
                continue
            po, ph, pl, pc = pb
            ho, hh, hl, hc = hb
            if pc <= 0 or po <= 0 or hc <= 0:
                stats["prev_nan"] += 1
                continue
            r_log = math.log(pc / po)
            r_smp = pc / po - 1.0
            if r_log == 0.0 or not math.isfinite(r_log):
                stats["zero_prev"] += 1
                continue
            if abs(ho - pc) / pc > 1e-12:
                stats["open_ne_entry"] += 1
                stats["max_open_entry_diff_pct"] = max(
                    stats["max_open_entry_diff_pct"], abs(ho - pc) / pc * 100)
            side = "SHORT" if r_log > 0 else "LONG"
            cands.append({
                "coin": coin, "coin_idx": ci, "wib_date": wd.isoformat(),
                "slot_idx": si, "entry_ms": sms, "exit_ms": sms + BAR_MS,
                "entry_px": pc, "prev_ret_log": r_log, "prev_ret_smp": r_smp,
                "side": side, "hold_o": ho, "hold_h": hh, "hold_l": hl,
                "hold_c": hc,
            })
        del bars
    cands.sort(key=lambda c: (c["entry_ms"], -abs(c["prev_ret_log"]), c["coin_idx"]))
    return cands, stats

def select_daily_rank(cands):
    """Headline: per WIB day, rank the day's candidates by |prev log-ret|,
    take top 4 distinct coins."""
    by_day = defaultdict(list)
    for c in cands:
        by_day[c["wib_date"]].append(c)
    taken, rank = [], {}
    for wd in sorted(by_day):
        pool = sorted(by_day[wd], key=lambda c: (-abs(c["prev_ret_log"]),
                                                 c["slot_idx"], c["coin_idx"]))
        seen_coins, n = set(), 0
        for c in pool:
            if c["coin"] in seen_coins:
                continue
            seen_coins.add(c["coin"])
            rank[id(c)] = n
            taken.append(c)
            n += 1
            if n >= PER_DAY:
                break
    taken.sort(key=lambda c: (c["entry_ms"], -abs(c["prev_ret_log"]), c["coin_idx"]))
    return taken

def select_causal(cands):
    """Robustness variant: slots in time order; per slot take top |prev|
    distinct coins until the 4/day quota is hit."""
    taken = []
    per_day_n, per_day_coins = defaultdict(int), defaultdict(set)
    slots = sorted(set(c["entry_ms"] for c in cands))
    by_slot = defaultdict(list)
    for c in cands:
        by_slot[c["entry_ms"]].append(c)
    for sms in slots:
        pool = sorted(by_slot[sms], key=lambda c: (-abs(c["prev_ret_log"]), c["coin_idx"]))
        wd = pool[0]["wib_date"]
        for c in pool:
            if per_day_n[wd] >= PER_DAY or c["coin"] in per_day_coins[wd]:
                continue
            per_day_n[wd] += 1
            per_day_coins[wd].add(c["coin"])
            taken.append(c)
    taken.sort(key=lambda c: (c["entry_ms"], -abs(c["prev_ret_log"]), c["coin_idx"]))
    return taken

# ---------------------------------------------------------------- simulation
def simulate(selected, fee_rate=FEE_RT, gross_mode=False, threshold=LIFE_THRESHOLD):
    """Simulate selected trades in chronological order. Returns dict with
    lives, trades, verification numbers. fee_rate=0 + gross_mode=True gives
    the gross run (same fills, sizes recomputed on the gross equity path)."""
    lives = []
    trades = []
    equity_series = []  # (exit_ms, equity_after, life_no) — all lives
    cur = {"life": 1, "equity": 1.0, "cash": 1.0, "locked": 0.0,
           "peak": 1.0, "max_dd": 0.0, "sum_net": 0.0, "sum_gross": 0.0,
           "sum_fee": 0.0, "sum_fund": 0.0, "n": 0, "wins": 0,
           "stop_outs": 0, "liquidations": 0, "stop_gaps": 0,
           "fund_events": 0, "stops_at_cap": 0}
    max_acct_err = 0.0
    i = 0
    stopped_all_burned = False
    untraded = 0
    while i < len(selected):
        c = selected[i]
        eq = cur["cash"] + cur["locked"]
        assert abs(eq - cur["equity"]) < 1e-12, "equity identity broken at open"
        if eq < threshold - 1e-12:
            # life ends before this trade can open
            lives.append(dict(cur, final_equity=eq, burned=True,
                              end_reason="equity_below_threshold"))
            if cur["life"] >= MAX_LIVES:
                stopped_all_burned = True
                untraded = len(selected) - i
                break
            cur = {"life": cur["life"] + 1, "equity": 1.0, "cash": 1.0,
                   "locked": 0.0, "peak": 1.0, "max_dd": 0.0, "sum_net": 0.0,
                   "sum_gross": 0.0, "sum_fee": 0.0, "sum_fund": 0.0,
                   "n": 0, "wins": 0, "stop_outs": 0, "liquidations": 0,
                   "stop_gaps": 0, "fund_events": 0, "stops_at_cap": 0}
            continue  # retry same trade under the new life
        margin = MARGIN_FRAC * eq
        notional = LEV * margin
        if notional < NOTIONAL_MIN - 1e-9:
            # cannot open under the sizing rule -> same as threshold burn
            lives.append(dict(cur, final_equity=eq, burned=True,
                              end_reason="notional_min_unreachable"))
            if cur["life"] >= MAX_LIVES:
                stopped_all_burned = True
                untraded = len(selected) - i
                break
            cur = {"life": cur["life"] + 1, "equity": 1.0, "cash": 1.0,
                   "locked": 0.0, "peak": 1.0, "max_dd": 0.0, "sum_net": 0.0,
                   "sum_gross": 0.0, "sum_fee": 0.0, "sum_fund": 0.0,
                   "n": 0, "wins": 0, "stop_outs": 0, "liquidations": 0,
                   "stop_gaps": 0, "fund_events": 0, "stops_at_cap": 0}
            continue
        # ---- open
        entry = c["entry_px"]
        side = c["side"]
        coin = c["coin"]
        liq_d = liq_distance(LEV, MMR[coin], side.lower())
        cap = sl_cap(liq_d)
        liq_px = liq_price(entry, side.lower(), LEV, MMR[coin])
        stop_px = entry * (1 - cap) if side == "LONG" else entry * (1 + cap)
        cur["cash"] -= margin
        cur["locked"] += margin
        cur["stops_at_cap"] += 1  # S10 has no natural SL; the cap IS the stop
        # ---- close (hold bar)
        ho, hh, hl, hc = c["hold_o"], c["hold_h"], c["hold_l"], c["hold_c"]
        outcome, exit_px = "CLOSE", hc
        if side == "LONG":
            if ho < liq_px:
                outcome, exit_px = "LIQUIDATED", liq_px
            elif ho <= stop_px:
                outcome, exit_px = "STOP_GAP", ho
            elif hl <= stop_px:
                outcome, exit_px = "STOP", stop_px
        else:
            if ho > liq_px:
                outcome, exit_px = "LIQUIDATED", liq_px
            elif ho >= stop_px:
                outcome, exit_px = "STOP_GAP", ho
            elif hh >= stop_px:
                outcome, exit_px = "STOP", stop_px
        fee = 0.0 if gross_mode else fee_rate * notional
        if outcome == "LIQUIDATED":
            # full margin lost; fee subsumed in the wipe (isolated margin
            # cannot lose more than the margin). Mark-to-market loss at LP
            # is notional*liq_d (~0.92-0.96 x margin); the residual is the
            # liquidation wipe. Recorded gross = -margin for reconciliation.
            gross_usd = -margin
            fee = 0.0
            fund_usd, fund_n = 0.0, 0
            cur["liquidations"] += 1
        else:
            r_smp = (exit_px / entry - 1.0) if side == "LONG" else (1.0 - exit_px / entry)
            gross_usd = notional * r_smp
            fund_usd, fund_n = (0.0, 0) if gross_mode else funding_for(
                coin, c["entry_ms"], c["exit_ms"], notional, side)
            if outcome in ("STOP", "STOP_GAP"):
                cur["stop_outs"] += 1
                if outcome == "STOP_GAP":
                    cur["stop_gaps"] += 1
            cur["fund_events"] += fund_n
        net_usd = gross_usd - fee - fund_usd
        cur["cash"] += margin + net_usd
        cur["locked"] -= margin
        eq_after = cur["cash"] + cur["locked"]
        # accounting identity: equity change == net $ of this trade
        err = abs((eq_after - cur["equity"]) - net_usd)
        max_acct_err = max(max_acct_err, err)
        cur["equity"] = eq_after
        cur["sum_net"] += net_usd
        cur["sum_gross"] += gross_usd
        cur["sum_fee"] += fee
        cur["sum_fund"] += fund_usd
        cur["n"] += 1
        if net_usd > 0:
            cur["wins"] += 1
        if eq_after > cur["peak"]:
            cur["peak"] = eq_after
        dd = (cur["peak"] - eq_after) / cur["peak"] if cur["peak"] > 0 else 0.0
        cur["max_dd"] = max(cur["max_dd"], dd)
        equity_series.append((c["exit_ms"], eq_after, cur["life"]))
        trades.append({
            "life": cur["life"], "wib_date": c["wib_date"],
            "slot_idx": c["slot_idx"], "coin": coin, "side": side,
            "entry_ts_utc": iso(c["entry_ms"]), "exit_ts_utc": iso(c["exit_ms"]),
            "entry_px": entry, "prev_ret_log_pct": c["prev_ret_log"] * 100,
            "prev_ret_smp_pct": c["prev_ret_smp"] * 100,
            "stop_px": stop_px, "liq_px": liq_px, "sl_cap_pct": cap * 100,
            "liq_dist_pct": liq_d * 100, "exit_px": exit_px,
            "outcome": outcome, "gross_usd": gross_usd, "fee_usd": fee,
            "funding_usd": fund_usd, "funding_events": fund_n,
            "net_usd": net_usd, "margin_usd": margin,
            "notional_usd": notional, "equity_after": eq_after,
        })
        i += 1
        # ---- life-end check after the close
        if cur["equity"] < threshold - 1e-12:
            lives.append(dict(cur, final_equity=cur["equity"], burned=True,
                              end_reason="equity_below_threshold"))
            if cur["life"] >= MAX_LIVES:
                stopped_all_burned = True
                untraded = len(selected) - i
                break
            cur = {"life": cur["life"] + 1, "equity": 1.0, "cash": 1.0,
                   "locked": 0.0, "peak": 1.0, "max_dd": 0.0, "sum_net": 0.0,
                   "sum_gross": 0.0, "sum_fee": 0.0, "sum_fund": 0.0,
                   "n": 0, "wins": 0, "stop_outs": 0, "liquidations": 0,
                   "stop_gaps": 0, "fund_events": 0, "stops_at_cap": 0}
    else:
        lives.append(dict(cur, final_equity=cur["equity"], burned=False,
                          end_reason="window_end"))
    # per-life accounting verification: sum(net) == final - 1.00
    verif = []
    for lv in lives:
        err = abs(lv["sum_net"] - (lv["final_equity"] - 1.0))
        verif.append({"life": lv["life"], "sum_net_usd": lv["sum_net"],
                      "final_minus_start": lv["final_equity"] - 1.0,
                      "abs_error": err, "ok_4dp": bool(err < 1e-4)})
    return {"lives": lives, "trades": trades, "equity_series": equity_series,
            "stopped_all_burned": stopped_all_burned, "untraded": untraded,
            "max_acct_err": max_acct_err, "verification": verif}

def life_summary(sim):
    out = []
    for lv in sim["lives"]:
        out.append({"life": lv["life"], "burned": lv["burned"],
                    "end_reason": lv["end_reason"],
                    "final_capital": lv["final_equity"], "trades": lv["n"],
                    "wins": lv["wins"],
                    "win_rate": (lv["wins"] / lv["n"]) if lv["n"] else 0.0,
                    "max_dd_pct": lv["max_dd"] * 100,
                    "sum_gross_usd": lv["sum_gross"], "sum_fee_usd": lv["sum_fee"],
                    "sum_funding_usd": lv["sum_fund"],
                    "sum_net_usd": lv["sum_net"],
                    "stop_outs": lv["stop_outs"], "stop_gaps": lv["stop_gaps"],
                    "liquidations": lv["liquidations"],
                    "funding_events": lv["fund_events"],
                    "stops_at_cap": lv["stops_at_cap"]})
    return out

def trade_means(trades):
    if not trades:
        return {}
    g_smp = np.array([t["gross_usd"] / t["notional_usd"] * 100 for t in trades])
    n_smp = np.array([t["net_usd"] / t["notional_usd"] * 100 for t in trades])
    # log-return equivalents (Phase 2 convention): fade return on hold bar
    g_log = np.array([-np.sign(t["prev_ret_log_pct"]) *
                      math.log(t["exit_px"] / t["entry_px"]) * 100
                      if t["outcome"] != "LIQUIDATED" else
                      -np.sign(t["prev_ret_log_pct"]) *
                      math.log(t["liq_px"] / t["entry_px"]) * 100
                      for t in trades])
    eq_chg = np.array([t["net_usd"] / (t["equity_after"] - t["net_usd"]) * 100
                       for t in trades])
    return {
        "mean_gross_pct_notion_simple": float(np.mean(g_smp)),
        "mean_gross_pct_notion_log": float(np.mean(g_log)),
        "mean_net_pct_notion_simple": float(np.mean(n_smp)),
        "mean_net_pct_equity": float(np.mean(eq_chg)),
        "mean_fee_pct_equity": float(np.mean(
            [t["fee_usd"] / (t["equity_after"] - t["net_usd"]) * 100 for t in trades])),
        "win_rate_net": float(np.mean([t["net_usd"] > 0 for t in trades])),
        "win_rate_gross": float(np.mean([t["gross_usd"] > 0 for t in trades])),
        "median_abs_prev_ret_pct": float(np.median([abs(t["prev_ret_log_pct"]) for t in trades])),
    }

def main():
    print("building candidates ...", flush=True)
    cands, stats = build_candidates()
    print(f"  candidates: {len(cands)} over {stats['days']} days, "
          f"{stats['slots']} slots; missing_bar={stats['missing_bar']} "
          f"zero_prev={stats['zero_prev']} open!=entry={stats['open_ne_entry']} "
          f"(max diff {stats['max_open_entry_diff_pct']:.4f}%)", flush=True)
    gen_per_day = len(cands) / stats["days"]

    results = {"params": {
        "window_wib": [DAY0.isoformat(), DAY1.isoformat()],
        "days": stats["days"], "leverage": LEV, "margin_frac": MARGIN_FRAC,
        "fee_roundtrip_pct": FEE_RT * 100, "notional_min_usd": NOTIONAL_MIN,
        "per_day_cap": PER_DAY, "slots_wib": ["04:15", "13:15", "21:00"],
        "life_threshold_operative_usd": LIFE_THRESHOLD,
        "life_threshold_task_specified_usd": LIFE_THRESHOLD_SPEC,
        "threshold_note": ("Task-specified $0.0515 is inconsistent with "
            "margin=10% of equity (notional=2x equity, so $1 notional needs "
            "equity>=$0.50). Operative threshold $0.50 used; see report."),
        "funding": "Gate 2026-06-01..2026-11-27; 2025-07-01..2026-05-31 funding-neutral (180-day wall)",
        "stop_rule": "stop = 0.8 x liq distance (cap IS the stop; S10 has no natural SL)",
        "liq_rule": "liquidation only if hold bar OPENS beyond liq price (full margin lost)",
        "max_lives": MAX_LIVES},
        "candidates": {"generated_total": len(cands),
                       "generated_per_day": gen_per_day, **stats}}

    for mode, selector in (("daily_rank", select_daily_rank),
                           ("causal_greedy", select_causal)):
        sel = selector(cands)
        print(f"[{mode}] selected {len(sel)} trades", flush=True)
        sim = simulate(sel)
        sim_g = simulate(sel, fee_rate=0.0, gross_mode=True)
        lives = life_summary(sim)
        lives_g = life_summary(sim_g)
        means = trade_means(sim["trades"])
        # terminal capital: $0 if all lives burned, else last life's final
        terminal = 0.0 if sim["stopped_all_burned"] else lives[-1]["final_capital"]
        terminal_g = 0.0 if sim_g["stopped_all_burned"] else lives_g[-1]["final_capital"]
        # literal-$0.0515 counterfactual: life 1 stalls at first dip below $0.50
        stall_eq = None
        for _, eq_after, _ in sim["equity_series"]:
            if eq_after < 0.50:
                stall_eq = eq_after
                break
        # per-coin aggregates (net run)
        per_coin = {}
        for t in sim["trades"]:
            d = per_coin.setdefault(t["coin"], {"n": 0, "wins": 0, "net_usd": 0.0,
                                                "gross_usd": 0.0, "fee_usd": 0.0,
                                                "stops": 0, "liqs": 0})
            d["n"] += 1
            d["wins"] += int(t["net_usd"] > 0)
            d["net_usd"] += t["net_usd"]
            d["gross_usd"] += t["gross_usd"]
            d["fee_usd"] += t["fee_usd"]
            d["stops"] += int(t["outcome"] in ("STOP", "STOP_GAP"))
            d["liqs"] += int(t["outcome"] == "LIQUIDATED")
        # daily equity snapshots (WIB midnight) from the trade-close series
        daily = []
        cur_d = DAY0
        ser = sim["equity_series"]
        for wd in [DAY0 + timedelta(days=k) for k in range(stats["days"] + 1)]:
            boundary = ms(datetime(wd.year, wd.month, wd.day, 0, 0, tzinfo=WIB))
            # equity at WIB midnight = last close before boundary, else 1.0
            # (series spans lives; a reset jumps the series to ~1.0 — the
            # daily snapshot is per-life-continuous only within a life;
            # record the raw value and the life it belongs to)
            val, life_no = 1.0, None
            for ts, eq, ln in ser:
                if ts <= boundary:
                    val, life_no = eq, ln
                else:
                    break
            daily.append({"wib_date": wd.isoformat(), "equity": val, "life": life_no})
        # max DD across lives (worst single-life DD) and overall trade-series
        res = {"mode": mode, "selected_trades": len(sel),
               "taken_per_day": len(sel) / stats["days"],
               "lives_used": len(lives), "lives_burned": sum(1 for l in lives if l["burned"]),
               "stopped_all_burned": sim["stopped_all_burned"],
               "untraded_after_stop": sim["untraded"],
               "terminal_capital_net": terminal,
               "terminal_capital_gross": terminal_g,
               "sum_of_life_finals_net": sum(l["final_capital"] for l in lives),
               "lives_net": lives, "lives_gross": lives_g,
               "means": means,
               "verification": sim["verification"],
               "max_acct_err_usd": sim["max_acct_err"],
               "funding_trades_with_events": sum(1 for t in sim["trades"] if t["funding_events"] > 0),
               "funding_total_usd": sum(t["funding_usd"] for t in sim["trades"]),
               "stop_outs_total": sum(l["stop_outs"] for l in lives),
               "stop_gaps_total": sum(l["stop_gaps"] for l in lives),
               "liquidations_total": sum(l["liquidations"] for l in lives),
               "stops_at_cap_total": sum(l["stops_at_cap"] for l in lives),
               "per_coin": per_coin,
               "literal_00515_counterfactual_life1_stall_equity": stall_eq,
               "daily_equity": daily}
        results[mode] = res
        # write trade CSVs per life (headline mode only keeps per-life files;
        # causal gets one file)
        if mode == "daily_rank":
            for lv in lives:
                ln = lv["life"]
                path = os.path.join(HERE, f"trades_life{ln}.csv")
                rows = [t for t in sim["trades"] if t["life"] == ln]
                write_trades(path, rows)
                path_g = os.path.join(HERE, f"trades_life{ln}_gross.csv")
                write_trades(path_g, [t for t in sim_g["trades"] if t["life"] == ln])
            with open(os.path.join(HERE, "equity_daily.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["wib_date", "equity", "life"])
                for r in daily:
                    w.writerow([r["wib_date"], f"{r['equity']:.6f}", r["life"]])
        else:
            write_trades(os.path.join(HERE, "trades_causal.csv"), sim["trades"])
        print(f"[{mode}] lives={len(lives)} burned={res['lives_burned']} "
              f"terminal_net=${terminal:.4f} terminal_gross=${terminal_g:.4f} "
              f"trades={len(sel)} win={means.get('win_rate_net', 0):.1%} "
              f"acct_err={sim['max_acct_err']:.2e}", flush=True)

    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1, default=str)
    print("wrote results.json", flush=True)

def write_trades(path, rows):
    cols = ["life", "wib_date", "slot_idx", "coin", "side", "entry_ts_utc",
            "exit_ts_utc", "entry_px", "prev_ret_log_pct", "prev_ret_smp_pct",
            "stop_px", "liq_px", "sl_cap_pct", "liq_dist_pct", "exit_px",
            "outcome", "gross_usd", "fee_usd", "funding_usd",
            "funding_events", "net_usd", "margin_usd", "notional_usd",
            "equity_after"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for t in rows:
            w.writerow({k: t[k] for k in cols})

if __name__ == "__main__":
    main()
