#!/usr/bin/env python3
"""Phase 4 — scanner-family leveraged backtest (S1 / S8 / S9), 20x isolated.

Paper trade only. No real money, no scanner changes.

Reuses Phase 2 inputs verbatim:
  - signals_s1.json (42 S1 signals, entry at the 23:00 UTC bar close)
  - w80.json (warmup-only 80%-survival stops, for S8)
  - bakeoff.exit_ladder logic (copied below, extended only for legs /
    funding / gap-liquidation; the plain copy is verified to reproduce
    Phase 2 pnl_gross for S1/S8/S9 before any leverage is applied)
  - bakeoff.load_1h data loader (copied, float32, signal coins only)

Phase 4 rules (shared order):
  - Window 1 Jul 2025 -> 25 Nov 2026, $1 start per strategy per life.
  - Fixed 20x isolated leverage. Margin per position = 10% of current
    equity; notional = 20 x margin. $1 notional minimum per position
    (needs equity >= $0.50 to open).
  - SL CAP: SL distance = min(natural SL, 0.8 x liq distance) per coin
    and side, using the exact Binance formula in liquidation.py.
    TPs derive from the (possibly tightened) SL exactly as Phase 2:
    TP1 mult x R, TP2 2.5R, TP3 max(exp_move, 2.5R).
  - Up to 4 NEW positions per WIB calendar day, 1 per coin at a time.
    Entries are the reused daily-grid signals (23:00 UTC = 06:00 WIB);
    the slot rule is applied as the per-day cap, counted per WIB day.
  - LIVES: 3 per strategy. A life ends when equity < $0.50. Reason:
    margin per position = 10% of equity, notional = 20 x margin =
    2 x equity, so a $1-notional position needs equity >= $0.50; the
    $0.05 figure is the MARGIN for a $1 notional position ($1/20), not
    the equity threshold. Below $0.50 equity no position can open at
    all, so the originally briefed $0.0515 would stall a life forever
    instead of ending it. (Correction standardised across all Phase 4
    workers, 2026-11-27; the $0.0515 literal is run once as a
    counterfactual and reported in one line.)
  - FUNDING: Gate funding_24coins.csv, 2026-06-01 -> 2026-11-27 only
    (180-day wall: 1 Jul 2025 -> 31 May 2026 is funding-neutral by
    necessity). Charged on NOTIONAL at each settlement while open
    (long pays when rate positive); timestamps floored to the hour/grid.
    4h coins TAO/RENDER/IMX/STRK/POLYX settle 6x/day, rest 3x/day.
    Funding convention: a settlement at timestamp s is charged on the
    notional open after fills in bars ending at or before s (a leg
    exiting during bar j is closed as of that bar's close). The one
    exception is the time-stop leg, which exits exactly at the close
    of its bar, so a settlement at that same timestamp IS charged on
    the pre-exit remaining notional.
  - COSTS: 0.15% round-trip on notional, charged pro-rata per filled
    leg (0.0015 x notional closed). A liquidated fraction pays no
    taker fee (no fill occurs); its cost is the full margin lost.
  - LIQUIDATION vs SL on 1h candles (mark ~= close; intrabar
    excursions unobservable, same caveat as Phase 2): the SL is always
    closer than liquidation, so a candle reaching liquidation must
    pass the SL first and the SL fills. Liquidation occurs ONLY on a
    gap: if a candle OPENS beyond the liquidation price, the remaining
    position liquidates (full remaining margin lost + funding accrued
    to that point). A liquidated leg's loss as % of notional is
    -5.00% x fraction (margin = notional/20), not the price move to
    the liquidation price (the gap between the two is the maintenance
    margin consumed).
  - ACCOUNTING: equity = cash + locked margins + unrealised PnL +
    accrued funding; verified per life (sum of trade net $ equals
    cash change) to <1e-9, and the plain-ladder reproduction check
    below guards the exit logic.

Run: python3 phase4_scanner_family.py
"""
import glob, io, json, math, os, sys, zipfile
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/phase4")
from liquidation import liq_distance, liq_price, sl_cap, MMR  # noqa: E402
import liquidation as _liq  # noqa: E402
_liq._self_test()

HERE = os.path.dirname(os.path.abspath(__file__))
BAKE = "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff"
DATA = "/home/hatch/workspace/gate-scanner/research/data"
FUND = "/home/hatch/workspace/gate-scanner/research/phase4/funding/funding_24coins.csv"
UTC = timezone.utc

LEV = 20
FEE_RT = 0.0015          # 0.15% round-trip on notional
MARGIN_FRAC = 0.10       # margin per position, fraction of equity
MIN_NOTIONAL = 1.00
LIFE_THRESHOLD = 0.50   # equity; corrected 2026-11-27 (was $0.0515 in the
# original brief — that figure is the margin for a $1 notional at 20x,
# not the equity threshold: notional = 2 x equity, so equity < $0.50
# cannot open a $1 position at all)
LIFE_THRESHOLD_COUNTERFACTUAL = 0.0515  # original brief's literal value
MAX_LIVES = 3
MAX_NEW_PER_DAY = 4
START = datetime(2025, 7, 1, tzinfo=UTC)
END = datetime(2026, 11, 25, 23, 0, tzinfo=UTC)
FUND_START = datetime(2026, 6, 1, tzinfo=UTC)

def ms(dt):
    return int(dt.timestamp() * 1000)

# ---------------------------------------------------------------- data load
# (bakeoff.load_1h, copied; float32 OHLC, signal coins only)
def load_1h(coin):
    rows = {}
    d = os.path.join(DATA, f"{coin.lower()}_klines1h")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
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
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]),
                               float(p[4]), float(p[5]))
    ts = sorted(rows)
    a = np.array([rows[t] for t in ts], dtype=np.float32)
    return {"t": np.array(ts, dtype=np.int64), "o": a[:, 0], "h": a[:, 1],
            "l": a[:, 2], "c": a[:, 3], "v": a[:, 4]}

SIG = json.load(open(os.path.join(BAKE, "signals_s1.json")))
W80 = json.load(open(os.path.join(BAKE, "w80.json")))
SIG = sorted(SIG, key=lambda s: (s["entry_ts"], -s["strength"]))
COINS = sorted(set(s["coin"] for s in SIG))
print(f"Signals: {len(SIG)} across {len(COINS)} coins", flush=True)
H1 = {}
for coin in COINS:
    H1[coin] = load_1h(coin)
    print(f"  {coin}: {len(H1[coin]['t'])} bars", flush=True)

# entry-price check against the reused signals
for s in SIG:
    d = H1[s["coin"]]
    i = s["entry_idx"]
    assert d["t"][i] == s["entry_ts"], (s["coin"], s["entry_ts"])
    assert abs(float(d["c"][i]) - s["entry_px"]) / s["entry_px"] < 1e-6, s

# ---------------------------------------------------------------- funding
_f = pd.read_csv(FUND)
_f["ts"] = pd.to_datetime(_f["timestamp_utc"], utc=True)
_f["ts_floor"] = _f["ts"].dt.floor("h")
FUND_MAP = {}   # coin -> {floored ts ms: rate}
for coin, g in _f.groupby("coin"):
    FUND_MAP[coin] = {int(t.value // 1_000_000): float(r)
                      for t, r in zip(g["ts_floor"], g["funding_rate"])}
FOUR_H = {"TAO", "RENDER", "IMX", "STRK", "POLYX"}
print(f"Funding rows: {len(_f)}, coins: {len(FUND_MAP)}, "
      f"range {_f['ts'].min()} -> {_f['ts'].max()}", flush=True)

# ------------------------------------------------- plain ladder (Phase 2)
# bakeoff.exit_ladder, copied verbatim (fee param kept for the gross call).
def exit_ladder(coin, i, side, sl, tp1, tp2, tp3, fee=0.15):
    d = H1[coin]; entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    def leg(px):
        return (px / entry - 1) if direction == 1 else (1 - px / entry)
    remaining, pnl = 1.0, 0.0
    b1 = b2 = b3 = False; reason = "TIME_STOP"
    ei = min(i + 24, len(d["c"]) - 1)
    for j in range(1, 25):
        k = i + j
        if k >= len(d["c"]):
            break
        lo, hi = d["l"][k], d["h"][k]
        sl_hit = (lo <= sl) if direction == 1 else (hi >= sl)
        if sl_hit:
            pnl += remaining * leg(sl); remaining = 0.0
            reason = "SL"; ei = k; break
        if not b1 and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            pnl += 0.40 * leg(tp1); remaining -= 0.40; b1 = True; reason = "TP1"
        if b1 and not b2 and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            pnl += 0.35 * leg(tp2); remaining -= 0.35; b2 = True; reason = "TP2"
        if b1 and b2 and not b3 and ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            pnl += 0.25 * leg(tp3); remaining -= 0.25; b3 = True
            reason = "TP3"; ei = k; break
    if remaining > 0:
        pnl += remaining * leg(float(d["c"][ei]))
        reason = "TIME_STOP" if reason == "TIME_STOP" else reason + "+TIME"
    gross = pnl * 100
    return gross, gross - fee, reason, ei

def levels(sig, sl_dist, tp1_mult=1.5):
    """(sl_px, tp1, tp2, tp3) from a stop distance R (%), Phase 2 formula."""
    entry = sig["entry_px"]; R = sl_dist
    direction = 1 if sig["side"] == "LONG" else -1
    sl = entry * (1 - direction * R / 100)
    tp1 = entry * (1 + direction * tp1_mult * R / 100)
    tp2 = entry * (1 + direction * 2.5 * R / 100)
    tp3 = entry * (1 + direction * max(sig["exp_move"], 2.5 * R) / 100)
    return sl, tp1, tp2, tp3

# --- verification: reproduce Phase 2 pnl_gross for S1 / S8 / S9 ---
def verify_plain():
    worst = 0.0
    for s in SIG:  # S1: natural SL, TP1 1.5R
        sl, tp1, tp2, tp3 = levels(s, s["sl_dist"])
        g, _n, _r, _e = exit_ladder(s["coin"], s["entry_idx"], s["side"],
                                    sl, tp1, tp2, tp3)
        worst = max(worst, abs(g - s["pnl_gross"]))
    print(f"VERIFY S1 plain ladder vs signals_s1.json: max |d pnl_gross| "
          f"= {worst:.6f} pp over {len(SIG)} signals", flush=True)
    assert worst < 1e-3, "S1 reproduction failed"
    for strat, csvname, fn in (
            ("S8", "trades_s8_w80.csv",
             lambda s: levels(s, W80[s["coin"]])),
            ("S9", "trades_s9_tp1_1r.csv",
             lambda s: levels(s, s["sl_dist"], tp1_mult=1.0))):
        t = pd.read_csv(os.path.join(BAKE, csvname))
        t["key"] = t["coin"] + "|" + t["entry_date"]
        worst = 0.0; n = 0
        for s in SIG:
            key = s["coin"] + "|" + datetime.fromtimestamp(
                s["entry_ts"] / 1000, UTC).strftime("%Y-%m-%d")
            if key not in set(t["key"]):
                continue
            sl, tp1, tp2, tp3 = fn(s)
            g, _n, _r, _e = exit_ladder(s["coin"], s["entry_idx"], s["side"],
                                        sl, tp1, tp2, tp3)
            ref = float(t.loc[t["key"] == key, "pnl_gross_pct"].iloc[0])
            worst = max(worst, abs(g - ref)); n += 1
        print(f"VERIFY {strat} plain ladder vs {csvname}: max |d pnl_gross| "
              f"= {worst:.6f} pp over {n} traded signals", flush=True)
        assert worst < 1e-3, f"{strat} reproduction failed"

verify_plain()

# ------------------------------------------------------- leveraged exit
def exit_leveraged(sig, sl_dist_used, tp1_mult):
    """Bar-by-bar leveraged exit. Returns dict with legs, funding, outcome.

    legs: list of dicts {frac, px, reason_part, bar_j, close_ts_ms,
    liq(bool), fee_usd (filled later, needs notional), pnl_pct_of_notional}
    funding_events: list of (ts_ms, usd) — usd filled later (needs notional);
    here stored as (ts_ms, rate_signed_contrib_per_unit_notional).
    """
    coin, i, side = sig["coin"], sig["entry_idx"], sig["side"]
    d = H1[coin]
    entry = float(d["c"][i])
    direction = 1 if side == "LONG" else -1
    sl, tp1, tp2, tp3 = levels(sig, sl_dist_used, tp1_mult)
    lp = liq_price(entry, side.lower(), LEV, MMR[coin])
    fmap = FUND_MAP.get(coin, {})

    def move(px):
        return (px / entry - 1) if direction == 1 else (1 - px / entry)

    legs, fund = [], []   # fund: (ts_ms, -dir*rate*rem_frac) per unit notional
    rem = 1.0
    b1 = b2 = False
    exit_bar = None
    outcome = None
    for j in range(1, 25):
        k = i + j
        if k >= len(d["c"]):
            break
        # settlement at this bar's open, on the notional open before the bar
        s_ts = int(d["t"][k])
        if s_ts in fmap and rem > 0:
            fund.append((s_ts, -direction * fmap[s_ts] * rem))
        o, lo, hi = float(d["o"][k]), float(d["l"][k]), float(d["h"][k])
        # gap liquidation on the open (only way to liquidate: SL is closer)
        if (direction == 1 and o <= lp) or (direction == -1 and o >= lp):
            legs.append({"frac": rem, "px": o, "part": "LIQ", "bar_j": j,
                         "close_ts": int(d["t"][k]) + 3600 * 1000,
                         "liq": True})
            rem = 0.0; outcome = "LIQ"; exit_bar = k; break
        # SL first (Phase 2 tie rule)
        if (direction == 1 and lo <= sl) or (direction == -1 and hi >= sl):
            legs.append({"frac": rem, "px": sl, "part": "SL", "bar_j": j,
                         "close_ts": int(d["t"][k]) + 3600 * 1000,
                         "liq": False})
            rem = 0.0; outcome = "SL"; exit_bar = k; break
        if not b1 and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            legs.append({"frac": 0.40, "px": tp1, "part": "TP1", "bar_j": j,
                         "close_ts": int(d["t"][k]) + 3600 * 1000,
                         "liq": False})
            rem -= 0.40; b1 = True
        if b1 and not b2 and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            legs.append({"frac": 0.35, "px": tp2, "part": "TP2", "bar_j": j,
                         "close_ts": int(d["t"][k]) + 3600 * 1000,
                         "liq": False})
            rem -= 0.35; b2 = True
        if b1 and b2 and rem > 0 and \
                ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            legs.append({"frac": rem, "px": tp3, "part": "TP3", "bar_j": j,
                         "close_ts": int(d["t"][k]) + 3600 * 1000,
                         "liq": False})
            rem = 0.0; outcome = "TP3"; exit_bar = k; break
        if rem <= 0:
            outcome = "TP2"; exit_bar = k; break
    if rem > 0:  # time-stop at close of bar i+24
        k = min(i + 24, len(d["c"]) - 1)
        # settlement exactly at the time-stop close is charged (position
        # was open through that bar)
        s_ts = int(d["t"][k]) + 3600 * 1000
        if s_ts in fmap:
            fund.append((s_ts, -direction * fmap[s_ts] * rem))
        legs.append({"frac": rem, "px": float(d["c"][k]), "part": "TIME",
                     "bar_j": k - i, "close_ts": s_ts, "liq": False})
        rem = 0.0; outcome = "TIME_STOP"; exit_bar = k
    # reason string, Phase 2 style
    parts = [lg["part"] for lg in legs]
    if "LIQ" in parts:
        pre = [p for p in parts if p in ("TP1", "TP2")]
        reason = "+".join(pre + ["LIQ"]) if pre else "LIQ"
    elif "SL" in parts:
        pre = [p for p in parts if p in ("TP1", "TP2")]
        reason = "+".join(pre + ["SL"]) if pre else "SL"
    elif "TP3" in parts:
        reason = "TP3"
    elif "TIME" in parts:
        pre = [p for p in parts if p in ("TP1", "TP2")]
        reason = "+".join(pre + ["TIME"]) if pre else "TIME_STOP"
    else:
        reason = "+".join(parts)
    # per-leg pnl as % of notional; LIQ leg loses its margin (5% of notional)
    pnl_gross_pct = 0.0
    for lg in legs:
        if lg["liq"]:
            lg["pnl_pct"] = -lg["frac"] * 100.0 / LEV
        else:
            lg["pnl_pct"] = lg["frac"] * move(lg["px"]) * 100
        pnl_gross_pct += lg["pnl_pct"]
    return {"legs": legs, "fund_per_unit": fund, "reason": reason,
            "exit_bar": exit_bar,
            "exit_order_ts": int(d["t"][exit_bar]),
            "exit_close_ts": legs[-1]["close_ts"],
            "sl_px": sl, "tp1": tp1, "tp2": tp2, "tp3": tp3, "liq_px": lp,
            "pnl_gross_pct": pnl_gross_pct}

# ------------------------------------------------------------- simulator
def run_strategy(name, sl_fn, tp1_mult, fee_rate, funding_on,
                 life_threshold=LIFE_THRESHOLD):
    """One full run (net or gross). sl_fn(sig) -> natural SL distance %.

    Returns dict with lives, trades, equity curve, counters.
    """
    # precompute capped levels + leveraged exits per signal (fills do not
    # depend on equity, fees or funding)
    prepped = []
    n_tight = 0
    for s in SIG:
        side = s["side"].lower()
        cap = sl_cap(liq_distance(LEV, MMR[s["coin"]], side))
        nat = sl_fn(s)
        used = min(nat, cap * 100.0)  # cap is a fraction; nat is in percent
        tight = nat > cap * 100.0
        ex = exit_leveraged(s, used, tp1_mult)
        prepped.append({"sig": s, "nat_sl": nat, "cap_pct": cap * 100.0,
                        "used_sl": used, "tightened": tight, "exit": ex})
        n_tight += int(tight)
    prepped.sort(key=lambda p: (p["sig"]["entry_ts"], -p["sig"]["strength"]))

    cash = 1.0
    life_no = 1
    lives = [{"life": 1, "start": 1.0, "final": None, "trades": 0,
              "wins": 0, "fees_usd": 0.0, "funding_usd": 0.0,
              "gross_usd": 0.0, "net_usd": 0.0, "max_dd_pct": 0.0,
              "min_equity": 1.0, "end_reason": None}]
    trades = []
    net_full = {}       # life -> sum of UNROUNDED trade net $ (accounting check)
    curve = []          # (date_iso, equity, life)
    counters = {"signals": 0, "traded": 0, "skipped_cap4": 0,
                "skipped_coin_open": 0, "skipped_min_notional": 0,
                "skipped_lives_out": 0, "tightened_all": n_tight,
                "tightened_traded": 0, "liquidations": 0,
                "funded_trades": 0, "gap_below_050": False,
                "gap_below_050_events": 0}
    opens = []          # open position dicts
    day_counts = {}     # WIB date -> new positions that day
    curve_days = []     # UTC dates to snapshot, 23:00
    d0 = datetime(2025, 7, 1, tzinfo=UTC)
    while d0 <= datetime(2026, 11, 25, tzinfo=UTC):
        curve_days.append(d0)
        d0 += timedelta(days=1)
    day_ptr = 0

    def equity_now(ts_ms):
        """cash + open margins (remaining) + unrealised + accrued funding."""
        eq = cash
        for o in opens:
            rem = o["rem_at"](ts_ms)
            if rem <= 0:
                continue
            d = H1[o["coin"]]
            k = int(np.searchsorted(d["t"], ts_ms - 3600 * 1000))
            k = min(max(k, 0), len(d["c"]) - 1)
            px = float(d["c"][k])
            direction = 1 if o["side"] == "LONG" else -1
            mv = (px / o["entry_px"] - 1) if direction == 1 \
                else (1 - px / o["entry_px"])
            fund_acc = sum(u for (fts, u) in o["fund_events"] if fts <= ts_ms)
            eq += o["margin"] * rem + o["notional"] * rem * mv + fund_acc
        return eq

    def settle_due(ts_ms):
        """Settle opens whose exit ordering ts <= ts_ms. Returns settled."""
        nonlocal cash
        settled = []
        keep = []
        for o in opens:
            if o["exit_order_ts"] <= ts_ms:
                cash += o["return_cash"]
                settled.append(o)
            else:
                keep.append(o)
        opens[:] = keep
        return settled

    def snapshot_day(day):
        snap_ts = ms(day) + 23 * 3600 * 1000
        settle_due(snap_ts)
        eq = equity_now(snap_ts)
        curve.append((day.strftime("%Y-%m-%d"), round(eq, 6), life_no))
        lv = lives[-1]
        lv["min_equity"] = min(lv["min_equity"], eq)

    def end_life(reason):
        nonlocal cash, life_no
        lv = lives[-1]
        lv["final"] = cash
        lv["end_reason"] = reason
        # max DD from this life's curve points
        pts = [e for (_dt, e, lf) in curve if lf == life_no]
        pts = [1.0] + pts
        peak = -1e18; dd = 0.0
        for e in pts:
            peak = max(peak, e)
            dd = max(dd, (peak - e) / peak * 100 if peak > 0 else 0.0)
        lv["max_dd_pct"] = dd
        if life_no >= MAX_LIVES:
            return False
        life_no += 1
        cash = 1.0
        lives.append({"life": life_no, "start": 1.0, "final": None,
                      "trades": 0, "wins": 0, "fees_usd": 0.0,
                      "funding_usd": 0.0, "gross_usd": 0.0, "net_usd": 0.0,
                      "max_dd_pct": 0.0, "min_equity": 1.0,
                      "end_reason": None})
        return True

    def maybe_end_life():
        """End the life if settled equity (no opens) is below threshold."""
        nonlocal cash
        if opens:
            return True
        if cash < life_threshold:
            return end_life("equity_below_threshold")
        return True

    alive = True
    for p in prepped:
        if not alive:
            counters["skipped_lives_out"] += 1
            continue
        s = p["sig"]
        counters["signals"] += 1
        # advance daily snapshots to this signal's entry
        while day_ptr < len(curve_days) and \
                ms(curve_days[day_ptr]) + 23 * 3600 * 1000 <= s["entry_ts"]:
            snapshot_day(curve_days[day_ptr])
            day_ptr += 1
        settle_due(s["entry_ts"])
        if not maybe_end_life():
            alive = False
            counters["skipped_lives_out"] += 1
            continue
        # 4/day cap, WIB calendar day
        wib_date = datetime.fromtimestamp(
            s["entry_ts"] / 1000 + 7 * 3600, UTC).strftime("%Y-%m-%d")
        if day_counts.get(wib_date, 0) >= MAX_NEW_PER_DAY:
            counters["skipped_cap4"] += 1
            continue
        if any(o["coin"] == s["coin"] for o in opens):
            counters["skipped_coin_open"] += 1
            continue
        eq = equity_now(s["entry_ts"])
        if eq < 0.50:
            counters["gap_below_050"] = True
            counters["gap_below_050_events"] += 1
        margin = MARGIN_FRAC * eq
        notional = LEV * margin
        if notional < MIN_NOTIONAL - 1e-12:
            counters["skipped_min_notional"] += 1
            continue
        ex = p["exit"]
        # cash flows
        fees = 0.0
        gross_usd = 0.0
        for lg in ex["legs"]:
            if not lg["liq"]:
                fees += fee_rate * lg["frac"] * notional
            gross_usd += lg["pnl_pct"] / 100.0 * notional
        fund_events = []
        fund_usd = 0.0
        if funding_on:
            for (fts, per_unit) in ex["fund_per_unit"]:
                u = per_unit * notional
                fund_events.append((fts, u))
                fund_usd += u
        return_cash = 0.0
        for lg in ex["legs"]:
            if lg["liq"]:
                continue  # margin portion lost
            return_cash += lg["frac"] * margin + \
                lg["pnl_pct"] / 100.0 * notional - \
                fee_rate * lg["frac"] * notional
        return_cash += fund_usd
        net_usd = return_cash - margin
        win = net_usd > 0
        liq_hit = any(lg["liq"] for lg in ex["legs"])
        counters["liquidations"] += int(liq_hit)
        counters["tightened_traded"] += int(p["tightened"])
        if s["entry_ts"] >= ms(FUND_START):
            counters["funded_trades"] += 1
        # remaining-fraction function (for MTM before settlement)
        closed = sorted((lg["close_ts"], lg["frac"]) for lg in ex["legs"])

        def rem_at(ts_ms, _closed=closed):
            r = 1.0
            for (cts, fr) in _closed:
                if cts <= ts_ms:
                    r -= fr
            return max(r, 0.0)

        o = {"coin": s["coin"], "side": s["side"], "entry_px": s["entry_px"],
             "entry_ts": s["entry_ts"], "margin": margin,
             "notional": notional, "exit_order_ts": ex["exit_order_ts"],
             "return_cash": return_cash, "fund_events": fund_events,
             "rem_at": rem_at, "life": life_no}
        cash -= margin
        opens.append(o)
        day_counts[wib_date] = day_counts.get(wib_date, 0) + 1
        counters["traded"] += 1
        lv = lives[-1]
        lv["trades"] += 1
        lv["wins"] += int(win)
        lv["fees_usd"] += fees
        lv["funding_usd"] += fund_usd
        lv["gross_usd"] += gross_usd
        lv["net_usd"] += net_usd
        net_full[life_no] = net_full.get(life_no, 0.0) + net_usd
        trades.append({
            "life": life_no, "coin": s["coin"],
            "entry_date": datetime.fromtimestamp(s["entry_ts"] / 1000, UTC)
                          .strftime("%Y-%m-%d"),
            "entry_ts": s["entry_ts"], "entry_px": s["entry_px"],
            "side": s["side"], "sl_nat_pct": round(p["nat_sl"], 4),
            "sl_cap_pct": round(p["cap_pct"], 4),
            "sl_used_pct": round(p["used_sl"], 4),
            "tightened": int(p["tightened"]),
            "sl_px": ex["sl_px"], "liq_px": ex["liq_px"],
            "tp1_px": ex["tp1"], "tp2_px": ex["tp2"], "tp3_px": ex["tp3"],
            "margin_usd": round(margin, 6), "notional_usd": round(notional, 6),
            "reason": ex["reason"], "liquidated": int(liq_hit),
            "exit_date": datetime.fromtimestamp(
                ex["exit_order_ts"] / 1000, UTC).strftime("%Y-%m-%d"),
            "exit_order_ts": ex["exit_order_ts"],
            "pnl_gross_pct": round(ex["pnl_gross_pct"], 4),
            "fees_usd": round(fees, 6), "funding_usd": round(fund_usd, 6),
            "pnl_net_usd": round(net_usd, 6),
            "pnl_net_pct": round(net_usd / notional * 100, 4),
            "legs": ";".join(
                f"{lg['part']}:{lg['frac']:.2f}@{lg['px']:.8g}"
                for lg in ex["legs"]),
            "funded_window": int(s["entry_ts"] >= ms(FUND_START)),
        })
        # settle anything due right after this entry (same-ts exits)
        settle_due(s["entry_ts"])
        if not maybe_end_life():
            alive = False
    # final snapshots + settle
    while day_ptr < len(curve_days):
        snapshot_day(curve_days[day_ptr])
        day_ptr += 1
    settle_due(10**15)
    if lives[-1]["final"] is None:
        lv = lives[-1]
        lv["final"] = cash
        # terminal equity below the threshold counts as a burned life even
        # though the window ends before a reset could trade again
        lv["end_reason"] = "equity_below_threshold" \
            if cash < life_threshold else "window_end"
        pts = [e for (_dt, e, lf) in curve if lf == life_no]
        pts = [1.0] + pts
        peak = -1e18; dd = 0.0
        for e in pts:
            peak = max(peak, e)
            dd = max(dd, (peak - e) / peak * 100 if peak > 0 else 0.0)
        lv["max_dd_pct"] = dd
    # accounting identity per life: cash change == sum of trade net $
    # (unrounded values; the CSV rounds pnl_net_usd to 6dp, which alone
    # accounts for ~2e-6 of apparent error over 42 trades)
    for lv in lives:
        if lv["final"] is None:
            continue
        ssum = net_full.get(lv["life"], 0.0)
        lv["accounting_err"] = abs((lv["final"] - lv["start"]) - ssum)
        assert lv["accounting_err"] < 1e-9, (name, lv)
    # dedupe curve by date (keep last)
    seen = {}
    for dt, eq, lf in curve:
        seen[(dt, lf)] = eq
    curve_out = sorted((dt, eq, lf) for (dt, lf), eq in seen.items())
    total_final = sum(lv["final"] for lv in lives if lv["final"] is not None)
    return {"strategy": name, "lives": lives, "trades": trades,
            "curve": curve_out, "counters": counters,
            "total_final": total_final,
            "lives_used": len([lv for lv in lives if lv["final"] is not None
                               or lv["trades"] > 0]),
            "lives_burned": len([lv for lv in lives
                                 if lv["end_reason"] ==
                                 "equity_below_threshold"])}

def save_outputs(res, tag):
    sid = res["strategy"]
    tpath = os.path.join(HERE, f"trades_{sid}_{tag}.csv")
    cols = ["life", "coin", "entry_date", "entry_px", "side", "sl_nat_pct",
            "sl_cap_pct", "sl_used_pct", "tightened", "sl_px", "liq_px",
            "tp1_px", "tp2_px", "tp3_px", "margin_usd", "notional_usd",
            "reason", "liquidated", "exit_date", "pnl_gross_pct",
            "fees_usd", "funding_usd", "pnl_net_usd", "pnl_net_pct",
            "legs", "funded_window"]
    pd.DataFrame(res["trades"])[cols].to_csv(tpath, index=False)
    cpath = os.path.join(HERE, f"equity_{sid}_{tag}.csv")
    with open(cpath, "w") as fh:
        fh.write("date,equity_usd,life\n")
        for dt, eq, lf in res["curve"]:
            fh.write(f"{dt},{eq:.6f},{lf}\n")
    return tpath, cpath

def main():
    configs = [
        ("s1_20x", lambda s: s["sl_dist"], 1.5),
        ("s8_20x", lambda s: W80[s["coin"]], 1.5),
        ("s9_20x", lambda s: s["sl_dist"], 1.0),
    ]
    results = {}
    for name, sl_fn, tp1_mult in configs:
        net = run_strategy(name, sl_fn, tp1_mult, FEE_RT, True)
        gross = run_strategy(name, sl_fn, tp1_mult, 0.0, False)
        # counterfactual: the original brief's literal $0.0515 threshold
        cf = run_strategy(name, sl_fn, tp1_mult, FEE_RT, True,
                          life_threshold=LIFE_THRESHOLD_COUNTERFACTUAL)
        save_outputs(net, "20x_net")
        save_outputs(gross, "20x_gross")
        net["gross_run"] = {
            "lives": gross["lives"], "total_final": gross["total_final"],
            "counters": gross["counters"]}
        net["counterfactual_00515"] = {
            "lives": cf["lives"], "total_final": cf["total_final"],
            "lives_used": cf["lives_used"],
            "lives_burned": cf["lives_burned"],
            "counters": cf["counters"]}
        results[name] = net
        ntr = len(net["trades"])
        wins = sum(1 for t in net["trades"] if t["pnl_net_usd"] > 0)
        print(f"[{name}] NET total=${net['total_final']:.4f} "
              f"lives={net['lives_used']} burned={net['lives_burned']} "
              f"trades={ntr} win={wins / ntr:.1%} "
              f"tightened={net['counters']['tightened_traded']}/"
              f"{net['counters']['tightened_all']} "
              f"liq={net['counters']['liquidations']} "
              f"GROSS total=${gross['total_final']:.4f} "
              f"CF0515 total=${cf['total_final']:.4f} "
              f"lives={cf['lives_used']} burned={cf['lives_burned']}",
              flush=True)
        for lv in net["lives"]:
            print(f"    life {lv['life']}: final=${lv['final']:.4f} "
                  f"trades={lv['trades']} wins={lv['wins']} "
                  f"maxDD={lv['max_dd_pct']:.2f}% end={lv['end_reason']} "
                  f"acct_err={lv.get('accounting_err', float('nan')):.2e}",
                  flush=True)
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1, default=float)
    print("saved results.json", flush=True)
    return results

if __name__ == "__main__":
    main()
