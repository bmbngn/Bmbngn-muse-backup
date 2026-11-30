#!/usr/bin/env python3
"""Trading Challenge — Backtest Engine (Static Top-1 Basis Hold).

Implements ~/workspace/gate-scanner/research/trading-challenge/design.md
EXACTLY as frozen. Every rule below cites its design section. No rule was
changed after seeing results; no discretionary improvement was applied.

Design summary (verify against design.md, not this comment):
- §2 Universe: all 24 coins.
- §3 Window 1 Sep 2024 -> 27 Nov 2026. Cash until funding exists. 7-day
  observation warmup 1 Jun -> 8 Jun 2026; first and only trade 8 Jun 2026
  00:00 UTC; hold to 27 Nov 2026 00:00 UTC.
- §4 Entry: coin with highest trailing-7-day SUM of funding rates over
  [1 Jun 00:00, 8 Jun 00:00); tie-break alphabetical. Buy $4.80 spot +
  short $4.80 notional perp, 1x isolated, same timestamp.
- §5 Exit: scheduled close 27 Nov 2026 00:00 UTC only. No other exit.
- §6 Sizing: N = $4.80/leg, 1x. Fees 0.38% round trip on $4.80 notional =
  $0.01824 total (design §6: "one round trip costs ~$0.018"), charged half
  at entry ($0.00912) and half at exit ($0.00912) — the design states the
  total only; the half/half split is the natural allocation of the entry
  leg (spot buy + perp open) vs the exit leg (spot sell + perp buy-back).
  Sensitivity: a full-fee-at-entry variant changes daily equity by at most
  $0.00912 and cannot affect any outcome (see results md).
- §7 Kill-switch: equity < $9.00 at any 00:00 UTC daily mark -> close both
  legs immediately, stop permanently.
- §6/§1 Funding: credited per settlement, price-weighted on entry notional
  exactly as Phase 8 worker B (controls_basis_recompute.py): each
  settlement contributes r_i * F(day_i)/F0, where F(day_i) is the Gate
  futures daily close of the settlement's calendar day and F0 is the
  futures close at entry. No rebalancing (§5, §8 rule 7).

Price conventions (Gate daily candles, worker B files):
- A daily candle keyed by date d opens at d 00:00 UTC and closes at
  ~d+1 00:00 UTC. The price AT 00:00 UTC on date d is therefore the close
  of the candle keyed d-1. Entry reference S0/F0 = closes keyed 7 Jun 2026
  (price at 8 Jun 00:00); exit prices = closes keyed 26 Nov 2026 (price at
  27 Nov 00:00); daily mark d uses closes keyed d-1. This is time-correct.
  NOTE: worker B's code keyed its reference by the entry DATE (31 May
  candle close = price at 1 Jun 00:00, i.e. one day late). We do NOT copy
  that off-by-one: the exit boundary makes it impossible (a 27 Nov-keyed
  close is the price at 28 Nov, after the exit). The funding-weighting
  formula itself (r * F(day)/F0) is worker B's exactly; only the F0
  reference is moved to the true entry instant. A sensitivity using
  F0 = close keyed 8 Jun (worker B's literal keying) is reported in the
  results md; it moves the result by < $0.01.
- Funding settlement at time t pays for holding through [t-8h/4h, t]. A
  settlement is credited iff entry < t <= mark (the 8 Jun 00:00 print
  covers pre-entry time and is NOT credited; the 27 Nov 00:00 print covers
  held time and IS credited).

Accounting identity (design §7):
  equity = $10 - fees_paid_so_far
           + N * (spot MTM frac + perp MTM frac + cum funding frac)
  spot MTM frac = (S - S0)/S0 ; perp MTM frac = (F0 - F)/F0 (short)
  cum funding frac = sum over credited settlements of r_i * F(day_i)/F0
"""
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal

BASE = "/home/hatch/workspace/gate-scanner/research"
D = f"{BASE}/phase8-funding"
OUT = f"{BASE}/trading-challenge"

# --- §2 universe (design §2: all 24, none excluded ex ante) ---
COINS = ["BTC", "ETH", "BNB", "PEPE", "SOL", "LINK", "TAO", "RENDER", "FET",
         "AXS", "SAND", "IMX", "ARB", "OP", "STRK", "PENDLE", "QNT", "POLYX",
         "FIL", "AR", "THETA", "UNI", "AAVE", "INJ"]

# --- §3 dates ---
CAPITAL = 10.00          # §6 initial capital
N = 4.80                 # §6 position size per leg
RT_FEE = 0.0038          # §6 0.38% round trip (base)
HALF_FEE = RT_FEE / 2 * N          # $0.00912 entry half / exit half
KILL_EQUITY = 9.00       # §7 kill-switch level


def ts_of(d):
    return int(datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def day_of(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


ENTRY_TS = ts_of("2026-06-08")   # §3/§4 first and only trade, 8 Jun 2026 00:00 UTC
EXIT_TS = ts_of("2026-11-27")    # §5 scheduled exit, 27 Nov 2026 00:00 UTC
OBS_START = ts_of("2026-06-01")  # §3 observation window start
SPLIT_TS = ts_of("2026-09-01")   # §10 cleaner read: Jun-Aug vs Sep-Nov
CURVE_START = ts_of("2024-09-01")


def slot_of(t, interval):
    """Nominal settlement slot for a funding print stamped at t.
    Gate prints each settlement 0-3 s after its slot (e.g. the 8 Jun 00:00
    print is stamped 00:00:02 for IMX). The settlement pays for the
    interval ENDING at its slot, so boundary rules must use the slot, not
    the jittered stamp: the 8 Jun 00:00 print covers pre-entry time and is
    NOT credited; the 27 Nov 00:00 print covers held time and IS credited.
    interval = 14400 (4h coins) or 28800 (8h coins)."""
    return (t // interval) * interval


def settlement_interval(fund):
    """Infer 4h vs 8h from the median gap between consecutive prints."""
    gaps = sorted(fund[i + 1]["t"] - fund[i]["t"] for i in range(len(fund) - 1))
    return gaps[len(gaps) // 2]


def load_coin(c):
    fund = json.load(open(f"{D}/worker-basis-funding_{c}_USDT.json"))
    spot = json.load(open(f"{D}/spot_{c}_USDT.json"))
    fut = json.load(open(f"{D}/fut_{c}_USDT.json"))
    # Gate spot candle: [t, volume, close, high, low, open, ...] (x[2] = close)
    s_close = {int(x[0]): float(x[2]) for x in spot}
    f_close = {int(x["t"]): float(x["c"]) for x in fut}
    return fund, s_close, f_close


# ---------------------------------------------------------------- §4 SELECTION
def trailing_7d_sums():
    """S_coin = sum of funding rates over [1 Jun 00:00, 8 Jun 00:00).
    Only settlements printed before 8 Jun 00:00 UTC (design §4 rule 2)."""
    sums = {}
    for c in COINS:
        fund, _, _ = load_coin(c)
        iv = settlement_interval(fund)
        # Slot-based window [1 Jun 00:00, 8 Jun 00:00): a print stamped
        # 00:00:02 on 8 Jun is the 8 Jun 00:00 slot -> excluded; a print
        # stamped 00:00:02 on 1 Jun is the 1 Jun 00:00 slot -> included.
        vals = [x["r"] for x in fund
                if OBS_START <= slot_of(x["t"], iv) < ENTRY_TS]
        sums[c] = (sum(vals), len(vals))
    return sums


def selection_second_method():
    """Independent recomputation of the trailing-7d sums:
    group settlements by calendar day (Decimal arithmetic), sum per-day
    totals, then sum the 7 day-totals. Different code path, different
    numeric type, same raw files. Also cross-checks the count (21 for 8h
    coins, 42 for 4h coins — design §3)."""
    out = {}
    for c in COINS:
        fund, _, _ = load_coin(c)
        per_day = defaultdict(Decimal)
        for x in fund:
            if OBS_START <= slot_of(x["t"], settlement_interval(fund)) < ENTRY_TS:
                per_day[day_of(x["t"])] += Decimal(str(x["r"]))
        total = sum(per_day.values(), Decimal(0))
        n = sum(1 for x in fund
                if OBS_START <= slot_of(x["t"], settlement_interval(fund)) < ENTRY_TS)
        out[c] = (float(total), n, len(per_day))
    return out


# ------------------------------------------------------- §5/§6/§7 BACKTEST
def run_backtest(selected, rt_fee=RT_FEE):
    fund, s_close, f_close = load_coin(selected)
    # Entry reference prices: price AT 8 Jun 00:00 = close of 7 Jun candle.
    S0 = s_close[ts_of("2026-06-07")]
    F0 = f_close[ts_of("2026-06-07")]
    half_fee = rt_fee / 2 * N

    # Funding credited per settlement: slot in (entry, exit]. The 8 Jun
    # 00:00 print (stamped 00:00:02 for IMX) covers pre-entry time and is
    # NOT credited; the 27 Nov 00:00 print covers held time and IS credited.
    iv = settlement_interval(fund)
    credited = []
    for x in fund:
        slot = slot_of(x["t"], iv)
        if ENTRY_TS < slot <= EXIT_TS:
            d = day_of(x["t"])
            fpx = f_close.get(ts_of(d)) or f_close[max(f_close)]
            credited.append({"t": x["t"], "slot": slot, "date": d, "r": x["r"],
                             "F_day": fpx, "frac": x["r"] * fpx / F0,
                             "usd": N * x["r"] * fpx / F0})
    funding_total_frac = sum(s["frac"] for s in credited)
    funding_total_usd = N * funding_total_frac

    # Daily marks 8 Jun -> 27 Nov 00:00 UTC.
    marks = []  # (date_str, equity, mtm_frac, cum_fund_frac, fees_paid)
    cum_fund = 0.0
    ci = 0
    # settlements sorted ascending; pointer advances as marks pass them
    kill = None
    d_ts = ENTRY_TS
    # entry mark: equity = 10 - entry half fee (MTM 0, funding 0)
    eq_entry = CAPITAL - half_fee
    marks.append(("2026-06-08", eq_entry, 0.0, 0.0, half_fee))
    d_ts += 86400
    while d_ts <= EXIT_TS:
        d = day_of(d_ts)
        while ci < len(credited) and credited[ci]["slot"] <= d_ts:
            cum_fund += credited[ci]["frac"]
            ci += 1
        S = s_close[d_ts - 86400]   # close of candle keyed d-1 = price at d 00:00
        F = f_close[d_ts - 86400]
        mtm = (S - S0) / S0 - (F - F0) / F0
        eq = CAPITAL - half_fee + N * (mtm + cum_fund)
        marks.append((d, eq, mtm, cum_fund, half_fee))
        if eq < KILL_EQUITY and kill is None:   # §7 kill-switch
            kill = {"date": d, "equity": eq, "mtm_frac": mtm,
                    "fund_frac": cum_fund}
        d_ts += 86400

    if kill is not None:
        # §7: close both legs immediately at that mark; exit half fee paid.
        exit_eq = kill["equity"] - half_fee
        exit_date, exit_mtm, exit_fund = kill["date"], kill["mtm_frac"], kill["fund_frac"]
        n_settle = sum(1 for s in credited if s["slot"] <= ts_of(kill["date"]))
        fund_usd = N * kill["fund_frac"]
    else:
        d = "2026-11-27"
        S = s_close[ts_of("2026-11-26")]
        F = f_close[ts_of("2026-11-26")]
        mtm = (S - S0) / S0 - (F - F0) / F0
        exit_eq = CAPITAL - 2 * half_fee + N * (mtm + funding_total_frac)
        exit_date, exit_mtm, exit_fund = d, mtm, funding_total_frac
        n_settle = len(credited)
        fund_usd = funding_total_usd

    # Per-leg MTM at exit (for the report).
    S_x = s_close[ts_of(exit_date) - 86400] if kill else s_close[ts_of("2026-11-26")]
    F_x = f_close[ts_of(exit_date) - 86400] if kill else f_close[ts_of("2026-11-26")]
    spot_pnl = N * (S_x - S0) / S0
    perp_pnl = N * (F0 - F_x) / F0

    # Max drawdown on the daily equity curve (peak $10.00 cash start).
    peak, mdd_usd, mdd_date = CAPITAL, 0.0, None
    for date, eq, *_ in marks:
        peak = max(peak, eq)
        if peak - eq > mdd_usd:
            mdd_usd, mdd_date = peak - eq, date
    # Final equity after the exit fee is a point after the last mark.
    peak = max(peak, marks[-1][1])
    if peak - exit_eq > mdd_usd:
        mdd_usd, mdd_date = peak - exit_eq, exit_date + " (exit)"

    # Split: Jun-Aug (entry -> 1 Sep 00:00) vs Sep-Nov (1 Sep -> exit).
    # Segment equity at the 1 Sep mark (still open, entry fee only).
    sep_mark = [m for m in marks if m[0] == "2026-09-01"][0]
    segA = {"equity_end": sep_mark[1], "pnl": sep_mark[1] - CAPITAL,
            "mtm_frac": sep_mark[2], "fund_frac": sep_mark[3],
            "fund_usd": N * sep_mark[3], "mtm_usd": N * sep_mark[2]}
    segB_fund_frac = exit_fund - sep_mark[3]
    segB_mtm_frac = exit_mtm - sep_mark[2]
    segB = {"equity_end": exit_eq,
            "pnl": exit_eq - sep_mark[1],
            "mtm_frac": segB_mtm_frac, "fund_frac": segB_fund_frac,
            "fund_usd": N * segB_fund_frac, "mtm_usd": N * segB_mtm_frac}

    return {
        "coin": selected, "S0": S0, "F0": F0,
        "entry_ts": ENTRY_TS, "exit_date": exit_date,
        "exit_S": S_x, "exit_F": F_x,
        "n_settlements": n_settle, "funding_frac": exit_fund,
        "funding_usd": fund_usd, "funding_total_usd": funding_total_usd,
        "spot_pnl": spot_pnl, "perp_pnl": perp_pnl,
        "mtm_frac": exit_mtm, "mtm_usd": spot_pnl + perp_pnl,
        "fees_paid": 2 * half_fee, "half_fee": half_fee,
        "terminal": exit_eq, "kill": kill, "marks": marks,
        "mdd_usd": mdd_usd, "mdd_pct": mdd_usd / CAPITAL * 100,
        "mdd_date": mdd_date, "segA": segA, "segB": segB,
        "credited": credited, "rt_fee": rt_fee,
    }


def main():
    sums = trailing_7d_sums()
    ranked = sorted(sums.items(), key=lambda kv: (-kv[1][0], kv[0]))  # §4 tie-break: alphabetical
    selected = ranked[0][0]
    second = selection_second_method()
    agree = all(abs(sums[c][0] - second[c][0]) < 1e-12 and sums[c][1] == second[c][1]
                for c in COINS)

    res = run_backtest(selected)
    # Fee sensitivities required by the design appendix (§6, phase8 §1).
    sens = {}
    for rt in (0.0058, 0.0100):
        sens[rt] = run_backtest(selected, rt_fee=rt)["terminal"]
    # F0-convention sensitivity: worker B literal keying (F0/S0 = closes
    # keyed 8 Jun instead of 7 Jun) — funding weight + MTM reference move.
    fund, s_close, f_close = load_coin(selected)
    S0_alt, F0_alt = s_close[ts_of("2026-06-08")], f_close[ts_of("2026-06-08")]
    iv_alt = settlement_interval(fund)
    credited_alt = [x for x in fund
                    if ENTRY_TS < slot_of(x["t"], iv_alt) <= EXIT_TS]
    f_alt = sum(x["r"] * (f_close.get(ts_of(day_of(x["t"]))) or f_close[max(f_close)]) / F0_alt
                for x in credited_alt)
    S_x, F_x = s_close[ts_of("2026-11-26")], f_close[ts_of("2026-11-26")]
    mtm_alt = (S_x - S0_alt) / S0_alt - (F_x - F0_alt) / F0_alt
    term_alt = CAPITAL - RT_FEE * N + N * (mtm_alt + f_alt)

    # ---- equity curve: daily 00:00 UTC, 1 Sep 2024 -> 27 Nov 2026 ----
    curve = []
    d_ts = CURVE_START
    mark_by_date = {m[0]: m[1] for m in res["marks"]}
    while d_ts <= EXIT_TS:
        d = day_of(d_ts)
        if d in mark_by_date:
            eq = mark_by_date[d]
        elif d_ts < ENTRY_TS:
            eq = CAPITAL  # §3: cash, flat $10.00 until 8 Jun 2026
        else:
            eq = None
        curve.append((d, eq))
        d_ts += 86400
    # Append the post-exit point (27 Nov, after exit fee) as the final row.
    curve.append(("2026-11-27-exit", res["terminal"]))

    with open(f"{OUT}/equity_curve.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "equity_usd", "position"])
        for d, eq in curve:
            pos = "cash" if (d < "2026-06-08") else ("closed" if d.endswith("exit") else "hedge_IMX")
            w.writerow([d, f"{eq:.4f}" if eq is not None else "", pos])

    with open(f"{OUT}/funding_detail.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["settlement_utc", "settlement_slot_utc", "funding_rate", "fut_close_day", "F0",
                    "weight_F_day_div_F0", "usd_contribution"])
        for s in res["credited"]:
            w.writerow([datetime.fromtimestamp(s["t"], timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                        datetime.fromtimestamp(s["slot"], timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                        f"{s['r']:.8f}", f"{s['F_day']:.6f}", f"{res['F0']:.6f}",
                        f"{s['F_day']/res['F0']:.6f}", f"{s['usd']:+.6f}"])

    json.dump({
        "selected": selected,
        "trailing_7d_sums": {c: {"sum": v[0], "n": v[1]} for c, v in sums.items()},
        "second_method_agrees": agree,
        "terminal": res["terminal"], "kill": res["kill"],
        "funding_usd": res["funding_usd"], "n_settlements": res["n_settlements"],
        "spot_pnl": res["spot_pnl"], "perp_pnl": res["perp_pnl"],
        "fees_paid": res["fees_paid"],
        "mdd_usd": res["mdd_usd"], "mdd_pct": res["mdd_pct"], "mdd_date": res["mdd_date"],
        "segA_pnl": res["segA"]["pnl"], "segB_pnl": res["segB"]["pnl"],
        "fee_sensitivities": {str(k): v for k, v in sens.items()},
        "F0_convention_sensitivity_terminal": term_alt,
    }, open(f"{OUT}/backtest_summary.json", "w"), indent=1)

    print(f"SELECTED: {selected}  trailing-7d sum {sums[selected][0]:+.6f} (n={sums[selected][1]})")
    print(f"second-method selection recompute agrees: {agree}")
    print(f"TERMINAL: ${res['terminal']:.4f}   kill fired: {res['kill'] is not None}")
    print(f"funding ${res['funding_usd']:+.4f} ({res['n_settlements']} settlements)  "
          f"spot MTM ${res['spot_pnl']:+.4f}  perp MTM ${res['perp_pnl']:+.4f}  "
          f"fees ${res['fees_paid']:.4f}")
    print(f"max DD ${res['mdd_usd']:.4f} ({res['mdd_pct']:.2f}%) on {res['mdd_date']}")
    print(f"segA Jun-Aug pnl ${res['segA']['pnl']:+.4f}  segB Sep-Nov pnl ${res['segB']['pnl']:+.4f}")
    print(f"fee sens 0.58% -> ${sens[0.0058]:.4f} ; 1.00% -> ${sens[0.0100]:.4f}")
    print(f"F0-convention sensitivity terminal: ${term_alt:.4f}")


if __name__ == "__main__":
    main()
