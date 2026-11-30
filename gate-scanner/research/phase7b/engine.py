#!/usr/bin/env python3
"""Phase 7b backtest engine — trigger-fired 20x perps, 15m candles.

Phase 7b = Phase 7 engine with EXACTLY two changes (see engine7b.md):
  (a) max hold TIME_STOP 48h (192 bars) -> 3h (12 bars);
  (b) events are considered ONLY at 8 fixed check times per day
      (CHECK_TIMES_UTC below); load_events() drops any event whose
      ts is not exactly on a check time.
Everything else is byte-identical in behaviour to phase7/engine.py.

Paper trade only. No real money, no scanner changes.

One shared simulator every Phase 7 strategy runs through. It consumes an
event list (JSONL, one trigger event per row) and simulates the ladder
exits against 15m candles. See engine.md for the full written spec.

Reuse from Phase 4 (~/workspace/gate-scanner/research/phase4/):
  - liquidation.py: exact Binance isolated-margin liquidation price /
    distance, per-coin tier-1 MMR, sl_cap() = 0.8 x liq distance.
    Imported directly; if the import fails a verbatim copy of the same
    MMR table and formulas is used as fallback (kept in sync by test).
  - scanner-family/phase4_scanner_family.py: fee convention (0.15%
    round-trip on notional, pro-rata per filled leg), lives ($1.00
    start, end when equity < $0.50, max 3), funding convention
    (Gate funding_24coins.csv, floored to the hour, charged on the
    notional open after fills in bars ending at or before the
    settlement, with the time-stop-close exception), gap-liquidation
    rule (liquidation only when a candle OPENS beyond the liquidation
    price; SL is always closer, so an intrabar touch of the
    liquidation price is impossible without the SL filling first),
    same-candle SL-before-targets rule, accounting identity.
  - funding/funding_24coins.csv: Gate funding history, 2026-06-01 ->
    2026-11-27 (180-day wall: before 2026-06-01 funding = 0).

Phase 7 differences from Phase 4 (all deliberate, see engine.md):
  - 15m candles instead of 1h; max hold 3h (12 bars) instead of 24h
    (Phase 7b change: TIME_STOP 48h -> 3h; see CHECK_TIMES below).
  - Events are trigger rows (entry = trigger candle close, SL/TPs
    given as prices), not daily-grid signals with derived levels.
  - TP ladder is fixed: TP1 1.5R closes 40%, TP2 2.5R closes 35%,
    TP3 closes the remaining 25%.
  - Filters: 1 open position per coin, 24h cooldown per coin after a
    close, max 4 NEW positions per UTC calendar day (Phase 4 used a
    WIB day; Phase 7 uses UTC per the task).
  - Fee split (same 0.15% total as Phase 4): 0.075% of notional at
    open + 0.075% of the leg notional at each close leg.
  - SL cap re-derives TP1/TP2/TP3 from the tightened SL distance,
    preserving TP3's original R-multiple.

Deterministic: no randomness anywhere. Chronological only: the engine
only ever reads candles with close time <= the candle being evaluated.
Data is loaded lazily per coin (float32 OHLC) and cached; at most the
coins present in the event list are ever in RAM (~1 MB per coin).
"""
import glob
import io
import json
import os
import sys
import zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

UTC = timezone.utc

# ---------------------------------------------------------------- paths
PHASE4 = "/home/hatch/workspace/gate-scanner/research/phase4"
DATA_DIR = "/home/hatch/workspace/gate-scanner/research/data"
FUND_CSV = os.path.join(PHASE4, "funding", "funding_24coins.csv")
HERE = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, PHASE4)
try:
    from liquidation import liq_distance, liq_price, sl_cap, MMR
    import liquidation as _liq
    _liq._self_test()
    LIQ_SOURCE = "phase4/liquidation.py (imported)"
except Exception as _e:  # fallback: verbatim copy of the same math
    print(f"WARNING: could not import phase4 liquidation.py ({_e}); "
          f"using embedded fallback copy", flush=True)
    LIQ_SOURCE = "embedded fallback copy of phase4/liquidation.py"
    MMR = {
        "BTC": 0.0040, "ETH": 0.0040, "BNB": 0.0050, "PEPE": 0.0065,
        "SOL": 0.0050, "LINK": 0.0050, "TAO": 0.0100, "RENDER": 0.0100,
        "FET": 0.0100, "AXS": 0.0100, "SAND": 0.0100, "IMX": 0.0100,
        "ARB": 0.0060, "OP": 0.0060, "STRK": 0.0100, "PENDLE": 0.0100,
        "QNT": 0.0100, "POLYX": 0.0150, "FIL": 0.0100, "AR": 0.0100,
        "THETA": 0.0100, "UNI": 0.0060, "AAVE": 0.0100, "INJ": 0.0100,
    }

    def liq_distance(leverage, mmr, side="long"):
        inv = 1.0 / leverage
        if side == "long":
            return (inv - mmr) / (1.0 - mmr)
        return (inv - mmr) / (1.0 + mmr)

    def liq_price(entry, side, leverage, mmr):
        if side == "long":
            return entry * (1.0 - 1.0 / leverage) / (1.0 - mmr)
        return entry * (1.0 + 1.0 / leverage) / (1.0 + mmr)

    def sl_cap(liq_dist):
        return 0.8 * liq_dist

# ---------------------------------------------------------------- constants
LEV = 20
MARGIN_FRAC = 0.10        # margin per position, fraction of equity
MIN_NOTIONAL = 1.00       # $1 minimum notional per position
LIFE_START = 1.00
LIFE_THRESHOLD = 0.50     # a life ends when settled equity < $0.50
MAX_LIVES = 3
MAX_NEW_PER_DAY = 4       # per UTC calendar day, across all coins
COOLDOWN = timedelta(hours=24)
MAX_HOLD = timedelta(hours=3)
MAX_BARS = 12             # 3h / 15m  (Phase 7b: was 48h / 192 bars)
BAR_MS = 15 * 60 * 1000
# Phase 7b check times (fixed, 3h apart, tiling the day). WIB = UTC+7:
#   WIB 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00
# = UTC 17:00, 20:00, 23:00, 02:00, 05:00, 08:00, 11:00, 14:00.
# All are on hour boundaries, hence on 15m bar boundaries. An event is
# a check-time event iff its ts has minute == 0, second == 0 and its
# UTC hour is in this set. The trigger is evaluated on the just-closed
# 15m bar ending at the check time; entry is that bar's close — the
# same entry convention as Phase 7 (ts = trigger candle close,
# entry = that close), so no entry-convention change was needed.
CHECK_HOURS_UTC = frozenset((2, 5, 8, 11, 14, 17, 20, 23))
CHECK_TIMES_WIB = ("00:00", "03:00", "06:00", "09:00", "12:00",
                   "15:00", "18:00", "21:00")


def is_check_time(dt):
    """True iff aware UTC datetime dt falls exactly on a check time."""
    return (dt.minute == 0 and dt.second == 0 and dt.microsecond == 0
            and dt.hour in CHECK_HOURS_UTC)
FEE_OPEN = 0.00075        # 0.075% of notional at open
FEE_CLOSE = 0.00075       # 0.075% of the leg notional at each close leg
# -> 0.15% round-trip on notional for a fully closed position, same
# total as Phase 4 (which charged 0.0015 x frac x notional per leg).
TP1_MULT = 1.5
TP2_MULT = 2.5
TP1_FRAC = 0.40
TP2_FRAC = 0.35
TP3_FRAC = 0.25           # remainder
WINDOW_START = datetime(2025, 7, 1, tzinfo=UTC)
WINDOW_END = datetime(2026, 11, 25, tzinfo=UTC)   # exclusive for events
FUND_START = datetime(2026, 6, 1, tzinfo=UTC)     # funding data starts here


def ms(dt):
    return int(dt.timestamp() * 1000)


def parse_ts(s):
    """UTC ISO string -> aware datetime. Accepts trailing 'Z'."""
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


# ---------------------------------------------------------------- data load
def load_15m(coin, data_dir=DATA_DIR):
    """15m candles for one coin. Returns dict of numpy arrays.

    Source: Binance zip CSVs, no header:
    open_time_us, open, high, low, close, volume, ...
    t[] holds CLOSE timestamps in ms (open + 15 min). OHLC float32.
    Rows are deduplicated by open time and sorted. Only this coin is
    loaded; callers cache per coin (<= 24 coins, ~1 MB each).
    """
    rows = {}
    d = os.path.join(data_dir, f"{coin.lower()}_klines15")
    for zpath in sorted(glob.glob(os.path.join(d, "*.zip"))):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            with z.open(name) as fh:
                txt = io.TextIOWrapper(fh)
                for line in txt:
                    p = line.strip().split(",")
                    if len(p) < 6:
                        continue
                    t_us = int(float(p[0]))
                    if t_us >= 10**14:      # microseconds -> ms
                        t_ms = t_us // 1000
                    else:
                        t_ms = t_us
                    rows[t_ms] = (float(p[1]), float(p[2]), float(p[3]),
                                  float(p[4]), float(p[5]))
    ts = sorted(rows)
    a = np.array([rows[t] for t in ts], dtype=np.float32)
    close_ms = np.array([t + BAR_MS for t in ts], dtype=np.int64)
    return {"t": close_ms, "o": a[:, 0], "h": a[:, 1],
            "l": a[:, 2], "c": a[:, 3], "v": a[:, 4]}


def load_funding(fund_csv=FUND_CSV):
    """Gate funding history -> {coin: {settlement_ms (hour-floored): rate}}.

    Same convention as Phase 4: raw timestamps floored to the hour.
    Settlements are at 00/08/16 UTC for most coins, 00/04/08/12/16/20
    for the 4h coins (TAO, RENDER, IMX, STRK, POLYX). Range
    2026-06-01 -> 2026-11-27; before that funding = 0 (180-day wall).
    """
    f = pd.read_csv(fund_csv)
    f["ts"] = pd.to_datetime(f["timestamp_utc"], utc=True)
    f["ts_floor"] = f["ts"].dt.floor("h")
    out = {}
    for coin, g in f.groupby("coin"):
        out[coin] = {int(t.value // 1_000_000): float(r)
                     for t, r in zip(g["ts_floor"], g["funding_rate"])}
    return out


# ---------------------------------------------------------------- events
REQUIRED_FIELDS = ("ts", "coin", "side", "entry", "sl", "tp1", "tp2",
                   "tp3", "lev")


def load_events(path):
    """Read an event-list JSONL file. Returns (events, n_bad).

    Events are validated against the exact Phase 7 schema and sorted
    chronologically (ts, coin, side) for a deterministic run. Rows
    failing validation are counted and skipped, never silently fixed.
    lev must be 20.

    Phase 7b: rows whose ts is NOT exactly on one of the 8 daily check
    times (see CHECK_HOURS_UTC) are also skipped — counted separately
    as n_offcheck and reported, not as bad rows. The filtered event
    lists in this directory already contain check-time events only, so
    this is defence-in-depth: a run through this engine can never
    accidentally simulate an off-check-time event.
    """
    events = []
    n_bad = 0
    n_offcheck = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
                for k in REQUIRED_FIELDS:
                    if k not in e:
                        raise ValueError(f"missing field {k}")
                if e["lev"] != 20:
                    raise ValueError(f"lev != 20: {e['lev']}")
                if e["side"] not in ("LONG", "SHORT"):
                    raise ValueError(f"bad side {e['side']}")
                if e["coin"] not in MMR:
                    raise ValueError(f"unknown coin {e['coin']}")
                for k in ("entry", "sl", "tp1", "tp2", "tp3"):
                    if not (float(e[k]) > 0):
                        raise ValueError(f"bad {k}={e[k]}")
                e["_ts"] = parse_ts(e["ts"])
                e["_ts_ms"] = ms(e["_ts"])
                if not is_check_time(e["_ts"]):
                    n_offcheck += 1
                    continue
            except Exception as exc:
                n_bad += 1
                print(f"  bad event row skipped: {exc}: {line[:160]}",
                      flush=True)
                continue
            events.append(e)
    events.sort(key=lambda e: (e["_ts_ms"], e["coin"], e["side"]))
    if n_offcheck:
        print(f"  {n_offcheck} events skipped (not on a check time)",
              flush=True)
    return events, n_bad


# ---------------------------------------------------------------- levels
def apply_sl_cap(event):
    """Apply the 0.8 x liquidation-distance SL cap; re-derive TPs.

    Returns (sl, tp1, tp2, tp3, info dict). If the event's SL distance
    is within the cap, levels are returned unchanged and capped=False.
    If capped: the SL is tightened to exactly 0.8 x liq distance and
    TP1/TP2/TP3 are re-derived from the tightened SL distance using
    the event's own R-multiples (TP1 = 1.5R, TP2 = 2.5R by the task;
    TP3 keeps its original R-multiple R3 = |tp3-entry| / SLdist_orig,
    so if the original tp3 equalled tp2, the re-derived tp3 equals
    the re-derived tp2).
    """
    coin, side = event["coin"], event["side"].lower()
    entry = float(event["entry"])
    direction = 1 if side == "long" else -1
    sl_dist_orig = abs(float(event["sl"]) - entry) / entry
    cap = sl_cap(liq_distance(LEV, MMR[coin], side))
    info = {"sl_dist_orig": sl_dist_orig, "liq_dist": cap / 0.8,
            "sl_cap": cap, "capped": False}
    if sl_dist_orig <= cap:
        return (float(event["sl"]), float(event["tp1"]), float(event["tp2"]),
                float(event["tp3"]), info)
    # tighten: SL at exactly the cap; re-derive TPs from the new R.
    sl_dist = cap
    sl = entry * (1 - direction * sl_dist)
    tp1 = entry * (1 + direction * TP1_MULT * sl_dist)
    tp2 = entry * (1 + direction * TP2_MULT * sl_dist)
    r3 = abs(float(event["tp3"]) - entry) / entry / sl_dist_orig
    tp3 = entry * (1 + direction * r3 * sl_dist)
    info.update({"capped": True, "sl_dist_used": sl_dist, "tp3_r_mult": r3})
    return sl, tp1, tp2, tp3, info


# ---------------------------------------------------------------- exit sim
def simulate_position(data, event, levels, fund_map):
    """Walk 15m candles after entry; return the exit (legs + funding).

    legs: [{part, frac, px, close_ts, bar_j, liq, pnl_pct}] where
      pnl_pct is the leg's PnL as % of notional (LIQ leg: -frac*100/LEV,
      i.e. the liquidated fraction's full margin is lost, no fee).
    fund_per_unit: [(ts_ms, contribution per unit notional)] with
      contribution = -direction * rate * remaining_frac (long pays
      when the funding rate is positive).
    reason: e.g. "TP1+SL", "TP1+TP2+TP3", "TIME_STOP", "DATA_END".
    Same-candle rule: within one candle the STOP is checked before
    the targets. TP1/TP2/TP3 are checked sequentially in the same
    candle, so one candle can fill several legs. Touch checks use
    candle high/low (LONG: high touches TP, low touches SL; SHORT
    mirrored). Max hold 3h (Phase 7b): the first candle close at/after
    entry+3h (bar j=12) closes whatever remains at its close.
    Funding: a settlement at time s is charged on the remaining
    notional after fills in the candle closing at s (Phase 4's rule:
    "after fills in bars ending at or before s"); the time-stop
    candle is the Phase 4 exception — a settlement at the time-stop
    close IS charged on the pre-exit remaining notional. A settlement
    exactly at the entry close is charged on the full notional.
    Liquidation: only a gap can liquidate (SL is closer than LP, and
    the SL is checked first in the candle). If a candle OPENS beyond
    the liquidation price, the remaining position liquidates at the
    open, losing that fraction's full margin; no taker fee on it.
    """
    coin, side = event["coin"], event["side"].lower()
    direction = 1 if side == "long" else -1
    entry = float(event["entry"])
    entry_ts = event["_ts_ms"]
    sl, tp1, tp2, tp3 = levels
    lp = liq_price(entry, side, LEV, MMR[coin])
    fmap = fund_map.get(coin, {})

    t = data["t"]
    idx = int(np.searchsorted(t, entry_ts))
    assert idx < len(t) and int(t[idx]) == entry_ts, \
        f"entry candle not found for {coin} {event['ts']}"
    entry_idx = idx

    def move(px):
        return (px / entry - 1) if direction == 1 else (1 - px / entry)

    legs, fund = [], []
    rem = 1.0
    b1 = b2 = False
    outcome = None
    exit_close_ts = None
    # settlement exactly at the entry close: position opens at that
    # instant, so it owes funding on the full notional (Phase 4
    # charges the settlement at the open of the first bar after
    # entry, which is exactly the entry close).
    if entry_ts in fmap:
        fund.append((entry_ts, -direction * fmap[entry_ts] * 1.0))
    for j in range(1, MAX_BARS + 1):
        k = entry_idx + j
        if k >= len(t):
            # data runs out before the 3h hold ends: close at the
            # last available candle close.
            k = len(t) - 1
            legs.append({"part": "DATA_END", "frac": rem,
                         "px": float(data["c"][k]),
                         "close_ts": int(t[k]), "bar_j": k - entry_idx,
                         "liq": False})
            rem = 0.0
            outcome = "DATA_END"
            exit_close_ts = int(t[k])
            break
        o = float(data["o"][k]); lo = float(data["l"][k])
        hi = float(data["h"][k]); c = float(data["c"][k])
        cts = int(t[k])
        is_time_stop = (j == MAX_BARS)
        # gap liquidation on the open (the only way to liquidate)
        if (direction == 1 and o <= lp) or (direction == -1 and o >= lp):
            legs.append({"part": "LIQ", "frac": rem, "px": o,
                         "close_ts": cts, "bar_j": j, "liq": True})
            rem = 0.0
            outcome = "LIQ"
            exit_close_ts = cts
            break
        # SL first (same-candle rule)
        if (direction == 1 and lo <= sl) or (direction == -1 and hi >= sl):
            legs.append({"part": "SL", "frac": rem, "px": sl,
                         "close_ts": cts, "bar_j": j, "liq": False})
            rem = 0.0
            outcome = "SL"
            exit_close_ts = cts
            break  # rem is 0: no funding on this candle's close
        if not b1 and ((hi >= tp1) if direction == 1 else (lo <= tp1)):
            legs.append({"part": "TP1", "frac": TP1_FRAC, "px": tp1,
                         "close_ts": cts, "bar_j": j, "liq": False})
            rem -= TP1_FRAC
            b1 = True
        if b1 and not b2 and ((hi >= tp2) if direction == 1 else (lo <= tp2)):
            legs.append({"part": "TP2", "frac": TP2_FRAC, "px": tp2,
                         "close_ts": cts, "bar_j": j, "liq": False})
            rem -= TP2_FRAC
            b2 = True
        if b1 and b2 and rem > 0 and \
                ((hi >= tp3) if direction == 1 else (lo <= tp3)):
            legs.append({"part": "TP3", "frac": rem, "px": tp3,
                         "close_ts": cts, "bar_j": j, "liq": False})
            rem = 0.0
            outcome = "TP3"
            exit_close_ts = cts
            break
        if is_time_stop and rem > 0:
            # Phase 4 exception: a settlement at the time-stop close
            # IS charged, on the pre-exit remaining notional (the
            # position was open through this bar). This runs only if
            # the position survived to the time-stop (no LIQ/SL/TP3
            # exit above in this same candle).
            if cts in fmap:
                fund.append((cts, -direction * fmap[cts] * rem))
            legs.append({"part": "TIME", "frac": rem, "px": c,
                         "close_ts": cts, "bar_j": j, "liq": False})
            rem = 0.0
            outcome = "TIME_STOP"
            exit_close_ts = cts
            break
        # funding on the post-fill remainder for this candle's close
        if not is_time_stop and cts in fmap and rem > 0:
            fund.append((cts, -direction * fmap[cts] * rem))
    if outcome is None:  # pragma: no cover - defensive
        raise RuntimeError(f"no exit resolved for {coin} {event['ts']}")
    parts = [lg["part"] for lg in legs]
    if outcome == "TIME_STOP":
        reason = "+".join([p for p in parts if p in ("TP1", "TP2")]
                          + ["TIME_STOP"]) if len(parts) > 1 else "TIME_STOP"
    elif outcome == "DATA_END":
        reason = "+".join([p for p in parts if p in ("TP1", "TP2")]
                          + ["DATA_END"]) if len(parts) > 1 else "DATA_END"
    else:
        reason = "+".join(parts)
    pnl_gross_pct = 0.0
    for lg in legs:
        if lg["liq"]:
            lg["pnl_pct"] = -lg["frac"] * 100.0 / LEV
        elif lg["part"] == "DATA_END":
            lg["pnl_pct"] = lg["frac"] * move(lg["px"]) * 100
        else:
            lg["pnl_pct"] = lg["frac"] * move(lg["px"]) * 100
        pnl_gross_pct += lg["pnl_pct"]
    return {"legs": legs, "fund_per_unit": fund, "reason": reason,
            "outcome": outcome, "exit_close_ts": exit_close_ts,
            "sl_px": sl, "tp1": tp1, "tp2": tp2, "tp3": tp3,
            "liq_px": lp, "pnl_gross_pct": pnl_gross_pct}


# ---------------------------------------------------------------- simulator
class Engine:
    """Holds lazily loaded coin data + funding; run() executes a list."""

    def __init__(self, data_dir=DATA_DIR, fund_csv=FUND_CSV):
        self.data_dir = data_dir
        self._data = {}
        self._fund = load_funding(fund_csv)
        n_fund = sum(len(v) for v in self._fund.values())
        print(f"Funding: {n_fund} settlements across "
              f"{len(self._fund)} coins "
              f"(2026-06-01 -> 2026-11-27; before that funding = 0)",
              flush=True)

    def data(self, coin):
        if coin not in self._data:
            self._data[coin] = load_15m(coin, self.data_dir)
            d = self._data[coin]
            print(f"  {coin}: {len(d['t'])} 15m bars "
                  f"{datetime.fromtimestamp(int(d['t'][0]) / 1000, UTC)} -> "
                  f"{datetime.fromtimestamp(int(d['t'][-1]) / 1000, UTC)}",
                  flush=True)
        return self._data[coin]

    def prepare(self, event):
        """Cap levels + simulate the exit. Returns prepped dict or None
        with a skip reason (window / no entry candle). Fills do not
        depend on equity, fees or funding, so this is done once up
        front, exactly as Phase 4 precomputed its exits."""
        if not (WINDOW_START <= event["_ts"] < WINDOW_END):
            return None, "outside_window"
        try:
            d = self.data(event["coin"])
        except Exception as exc:
            return None, f"no_data:{exc}"
        idx = int(np.searchsorted(d["t"], event["_ts_ms"]))
        if idx >= len(d["t"]) or int(d["t"][idx]) != event["_ts_ms"]:
            return None, "no_entry_candle"
        # The schema says entry IS the trigger candle's close. The
        # other workers' lists match to ~6e-8 (float32 rounding);
        # anything beyond 1e-6 is a corrupt event, not rounding, so
        # it is skipped rather than simulated at a fantasy price.
        close_px = float(d["c"][idx])
        if abs(close_px - float(event["entry"])) / float(event["entry"]) \
                > 1e-6:
            return None, "entry_mismatch"
        sl, tp1, tp2, tp3, info = apply_sl_cap(event)
        ex = simulate_position(d, event, (sl, tp1, tp2, tp3), self._fund)
        return {"event": event, "levels": (sl, tp1, tp2, tp3),
                "cap_info": info, "exit": ex}, None

    def run(self, events, tag="phase7"):
        """Simulate an event list. Returns a result dict (and writes
        trades_<tag>.csv, equity_<tag>.csv, summary_<tag>.json)."""
        prepped, counters = [], {
            "events": len(events), "outside_window": 0,
            "no_entry_candle": 0, "entry_mismatch": 0, "no_data": 0,
            "traded": 0,
            "skipped_coin_open": 0, "skipped_cooldown": 0,
            "skipped_cap4": 0, "skipped_min_notional": 0,
            "skipped_lives_out": 0, "sl_capped_all": 0,
            "sl_capped_traded": 0, "liquidations": 0,
            "funded_trades": 0, "data_end_exits": 0,
        }
        for e in events:
            p, why = self.prepare(e)
            if p is None:
                key = {"outside_window": "outside_window",
                       "no_entry_candle": "no_entry_candle",
                       "entry_mismatch": "entry_mismatch"}.get(why,
                                                               "no_data")
                counters[key] += 1
                if why == "entry_mismatch":
                    print(f"  entry mismatch, skipped: {e['coin']} "
                          f"{e['ts']} entry={e['entry']}", flush=True)
                continue
            counters["sl_capped_all"] += int(p["cap_info"]["capped"])
            prepped.append(p)
        prepped.sort(key=lambda p: (p["event"]["_ts_ms"],
                                    p["event"]["coin"], p["event"]["side"]))

        cash = LIFE_START
        life_no = 1
        lives = [{"life": 1, "start": LIFE_START, "final": None,
                  "trades": 0, "wins": 0, "fees_usd": 0.0,
                  "funding_usd": 0.0, "gross_usd": 0.0, "net_usd": 0.0,
                  "max_dd_pct": 0.0, "min_equity": LIFE_START,
                  "end_reason": None}]
        trades = []
        net_full = {}
        curve = []
        opens = []              # open position dicts
        day_counts = {}         # UTC date -> new positions that day
        last_close = {}         # coin -> exit close ts (ms) of last close
        alive = True

        def close_px_at(coin, ts_ms):
            d = self.data(coin)
            k = int(np.searchsorted(d["t"], ts_ms, side="right")) - 1
            k = min(max(k, 0), len(d["c"]) - 1)
            return float(d["c"][k])

        def equity_now(ts_ms):
            eq = cash
            for o in opens:
                rem = o["rem_at"](ts_ms)
                if rem <= 0:
                    continue
                px = close_px_at(o["coin"], ts_ms)
                direction = 1 if o["side"] == "LONG" else -1
                mv = (px / o["entry_px"] - 1) if direction == 1 \
                    else (1 - px / o["entry_px"])
                fund_acc = sum(u for (fts, u) in o["fund_events"]
                               if fts <= ts_ms)
                eq += o["margin"] * rem + o["notional"] * rem * mv \
                    + fund_acc
            return eq

        def settle_due(ts_ms):
            nonlocal cash
            keep = []
            for o in opens:
                if o["exit_close_ts"] <= ts_ms:
                    cash += o["return_cash"]
                    last_close[o["coin"]] = o["exit_close_ts"]
                else:
                    keep.append(o)
            opens[:] = keep

        def snapshot_day(day):
            snap_ts = ms(day + timedelta(days=1))  # 00:00 UTC next day
            settle_due(snap_ts)
            eq = equity_now(snap_ts)
            curve.append((day.strftime("%Y-%m-%d"), round(eq, 6), life_no))
            lives[-1]["min_equity"] = min(lives[-1]["min_equity"], eq)

        def end_life(reason):
            nonlocal cash, life_no
            lv = lives[-1]
            lv["final"] = cash
            lv["end_reason"] = reason
            pts = [1.0] + [e for (_dt, e, lf) in curve if lf == life_no]
            peak, dd = -1e18, 0.0
            for e in pts:
                peak = max(peak, e)
                dd = max(dd, (peak - e) / peak * 100 if peak > 0 else 0.0)
            lv["max_dd_pct"] = dd
            if life_no >= MAX_LIVES:
                return False
            life_no += 1
            cash = LIFE_START
            lives.append({"life": life_no, "start": LIFE_START,
                          "final": None, "trades": 0, "wins": 0,
                          "fees_usd": 0.0, "funding_usd": 0.0,
                          "gross_usd": 0.0, "net_usd": 0.0,
                          "max_dd_pct": 0.0, "min_equity": LIFE_START,
                          "end_reason": None})
            return True

        def maybe_end_life():
            if opens:
                return True
            if cash < LIFE_THRESHOLD:
                return end_life("equity_below_threshold")
            return True

        # daily snapshots from window start to window end
        day_ptr = WINDOW_START
        snap_days = []
        while day_ptr < WINDOW_END:
            snap_days.append(day_ptr)
            day_ptr += timedelta(days=1)
        snap_i = 0

        for p in prepped:
            if not alive:
                counters["skipped_lives_out"] += 1
                continue
            e = p["event"]
            ets = e["_ts_ms"]
            while snap_i < len(snap_days) and \
                    ms(snap_days[snap_i] + timedelta(days=1)) <= ets:
                snapshot_day(snap_days[snap_i])
                snap_i += 1
            settle_due(ets)
            if not maybe_end_life():
                alive = False
                counters["skipped_lives_out"] += 1
                continue
            utc_date = e["_ts"].strftime("%Y-%m-%d")
            if day_counts.get(utc_date, 0) >= MAX_NEW_PER_DAY:
                counters["skipped_cap4"] += 1
                continue
            if any(o["coin"] == e["coin"] for o in opens):
                counters["skipped_coin_open"] += 1
                continue
            lc = last_close.get(e["coin"])
            if lc is not None and ets - lc < int(COOLDOWN.total_seconds()
                                                 * 1000):
                counters["skipped_cooldown"] += 1
                continue
            eq = equity_now(ets)
            margin = MARGIN_FRAC * eq
            notional = LEV * margin
            if notional < MIN_NOTIONAL - 1e-12:
                # Cannot happen while equity >= $0.50 (notional = 2x
                # equity >= $1); kept as a guard with its own counter.
                counters["skipped_min_notional"] += 1
                continue
            ex = p["exit"]
            # ---- cash flows (unrounded internally) ----
            open_fee = FEE_OPEN * notional
            fees = open_fee
            gross_usd = 0.0
            for lg in ex["legs"]:
                if not lg["liq"]:
                    fees += FEE_CLOSE * lg["frac"] * notional
                gross_usd += lg["pnl_pct"] / 100.0 * notional
            fund_events, fund_usd = [], 0.0
            for (fts, per_unit) in ex["fund_per_unit"]:
                u = per_unit * notional
                fund_events.append((fts, u))
                fund_usd += u
            return_cash = 0.0
            for lg in ex["legs"]:
                if lg["liq"]:
                    continue  # margin portion lost, no fee on it
                return_cash += lg["frac"] * margin + \
                    lg["pnl_pct"] / 100.0 * notional - \
                    FEE_CLOSE * lg["frac"] * notional
            return_cash += fund_usd
            net_usd = return_cash - (margin + open_fee)
            win = net_usd > 0
            liq_hit = any(lg["liq"] for lg in ex["legs"])
            counters["liquidations"] += int(liq_hit)
            counters["sl_capped_traded"] += int(p["cap_info"]["capped"])
            counters["data_end_exits"] += int(ex["outcome"] == "DATA_END")
            if ets >= ms(FUND_START):
                counters["funded_trades"] += 1
            closed = sorted((lg["close_ts"], lg["frac"])
                            for lg in ex["legs"])

            def rem_at(ts_ms, _closed=closed):
                r = 1.0
                for (cts, fr) in _closed:
                    if cts <= ts_ms:
                        r -= fr
                return max(r, 0.0)

            opens.append({
                "coin": e["coin"], "side": e["side"],
                "entry_px": float(e["entry"]), "entry_ts": ets,
                "margin": margin, "notional": notional,
                "exit_close_ts": ex["exit_close_ts"],
                "return_cash": return_cash, "fund_events": fund_events,
                "rem_at": rem_at, "life": life_no})
            cash -= margin + open_fee
            day_counts[utc_date] = day_counts.get(utc_date, 0) + 1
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
                "life": life_no, "coin": e["coin"],
                "entry_ts": e["ts"], "entry_px": float(e["entry"]),
                "side": e["side"],
                "sl_nat_pct": round(p["cap_info"]["sl_dist_orig"] * 100, 4),
                "sl_cap_pct": round(p["cap_info"]["sl_cap"] * 100, 4),
                "sl_used_pct": round(
                    p["cap_info"].get("sl_dist_used",
                                      p["cap_info"]["sl_dist_orig"]) * 100, 4),
                "tightened": int(p["cap_info"]["capped"]),
                "sl_px": ex["sl_px"], "liq_px": ex["liq_px"],
                "tp1_px": ex["tp1"], "tp2_px": ex["tp2"],
                "tp3_px": ex["tp3"],
                "margin_usd": round(margin, 6),
                "notional_usd": round(notional, 6),
                "reason": ex["reason"], "liquidated": int(liq_hit),
                "exit_ts": datetime.fromtimestamp(
                    ex["exit_close_ts"] / 1000, UTC).strftime(
                        "%Y-%m-%dT%H:%M:%SZ"),
                "pnl_gross_pct": round(ex["pnl_gross_pct"], 4),
                "fees_usd": round(fees, 6),
                "funding_usd": round(fund_usd, 6),
                "pnl_net_usd": round(net_usd, 6),
                "pnl_net_pct": round(net_usd / notional * 100, 4),
                "legs": ";".join(
                    f"{lg['part']}:{lg['frac']:.2f}@{lg['px']:.8g}"
                    for lg in ex["legs"]),
                "funded_window": int(ets >= ms(FUND_START)),
            })
            settle_due(ets)
            if not maybe_end_life():
                alive = False
        while snap_i < len(snap_days):
            snapshot_day(snap_days[snap_i])
            snap_i += 1
        settle_due(10**15)
        if lives[-1]["final"] is None:
            lv = lives[-1]
            lv["final"] = cash
            lv["end_reason"] = "equity_below_threshold" \
                if cash < LIFE_THRESHOLD else "window_end"
            pts = [1.0] + [e for (_dt, e, lf) in curve if lf == life_no]
            peak, dd = -1e18, 0.0
            for e in pts:
                peak = max(peak, e)
                dd = max(dd, (peak - e) / peak * 100 if peak > 0 else 0.0)
            lv["max_dd_pct"] = dd
        # accounting identity per life (unrounded): cash change must
        # equal the sum of trade nets.
        for lv in lives:
            if lv["final"] is None:
                continue
            ssum = net_full.get(lv["life"], 0.0)
            lv["accounting_err"] = abs((lv["final"] - lv["start"]) - ssum)
            assert lv["accounting_err"] < 1e-9, (tag, lv)
        seen = {}
        for dt, eq, lf in curve:
            seen[(dt, lf)] = eq
        curve_out = sorted((dt, eq, lf) for (dt, lf), eq in seen.items())
        lives_used = len([lv for lv in lives
                          if lv["final"] is not None or lv["trades"] > 0])
        total_final = sum(lv["final"] for lv in lives
                          if lv["final"] is not None)
        deployed = LIFE_START * lives_used
        result = {
            "strategy": tag, "lives": lives, "trades": trades,
            "curve": curve_out, "counters": counters,
            "total_final": total_final, "lives_used": lives_used,
            "lives_burned": len([lv for lv in lives if lv["end_reason"]
                                 == "equity_below_threshold"]),
            "total_deployed_usd": deployed,
            "return_on_deployed_pct":
                (total_final - deployed) / deployed * 100
                if deployed else 0.0,
            "total_fees_usd": sum(lv["fees_usd"] for lv in lives),
            "total_funding_usd": sum(lv["funding_usd"] for lv in lives),
            "total_gross_usd": sum(lv["gross_usd"] for lv in lives),
            "total_net_usd": sum(lv["net_usd"] for lv in lives),
            "liq_source": LIQ_SOURCE,
        }
        self._save(result, tag)
        return result

    def _save(self, res, tag):
        tpath = os.path.join(HERE, f"trades_{tag}.csv")
        cols = ["life", "coin", "entry_ts", "entry_px", "side",
                "sl_nat_pct", "sl_cap_pct", "sl_used_pct", "tightened",
                "sl_px", "liq_px", "tp1_px", "tp2_px", "tp3_px",
                "margin_usd", "notional_usd", "reason", "liquidated",
                "exit_ts", "pnl_gross_pct", "fees_usd", "funding_usd",
                "pnl_net_usd", "pnl_net_pct", "legs", "funded_window"]
        pd.DataFrame(res["trades"])[cols].to_csv(tpath, index=False)
        cpath = os.path.join(HERE, f"equity_{tag}.csv")
        with open(cpath, "w") as fh:
            fh.write("date,equity_usd,life\n")
            for dt, eq, lf in res["curve"]:
                fh.write(f"{dt},{eq:.6f},{lf}\n")
        spath = os.path.join(HERE, f"summary_{tag}.json")
        slim = {k: v for k, v in res.items()
                if k not in ("trades", "curve")}
        slim["curve_points"] = len(res["curve"])
        with open(spath, "w") as fh:
            json.dump(slim, fh, indent=1, default=float)
        print(f"saved {tpath}\n      {cpath}\n      {spath}", flush=True)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Phase 7b backtest engine")
    ap.add_argument("events", help="event-list JSONL file")
    ap.add_argument("--tag", default="phase7b", help="output tag")
    ap.add_argument("--data-dir", default=DATA_DIR)
    ap.add_argument("--fund-csv", default=FUND_CSV)
    args = ap.parse_args(argv)
    events, n_bad = load_events(args.events)
    print(f"Events: {len(events)} valid, {n_bad} bad rows skipped",
          flush=True)
    eng = Engine(data_dir=args.data_dir, fund_csv=args.fund_csv)
    res = eng.run(events, tag=args.tag)
    print(f"[{args.tag}] total=${res['total_final']:.4f} "
          f"deployed=${res['total_deployed_usd']:.2f} "
          f"return={res['return_on_deployed_pct']:.2f}% "
          f"lives={res['lives_used']} burned={res['lives_burned']} "
          f"trades={len(res['trades'])} "
          f"fees=${res['total_fees_usd']:.4f} "
          f"funding=${res['total_funding_usd']:.4f} "
          f"liq={res['counters']['liquidations']} "
          f"sl_capped={res['counters']['sl_capped_traded']}/"
          f"{res['counters']['sl_capped_all']}", flush=True)
    for lv in res["lives"]:
        print(f"    life {lv['life']}: final=${lv['final']:.4f} "
              f"trades={lv['trades']} wins={lv['wins']} "
              f"maxDD={lv['max_dd_pct']:.2f}% end={lv['end_reason']} "
              f"acct_err={lv.get('accounting_err', float('nan')):.2e}",
              flush=True)
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
