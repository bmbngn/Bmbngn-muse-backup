#!/usr/bin/env python3
"""Phase 4 (leveraged backtest) — S2 COT trio + S3 OKX OI. Paper trade only.

Worker: market-data (S2, S3). Run with ~/workspace/gate-scanner/venv/bin/python.

SIGNALS: regenerated EXACTLY as Phase 2 (bakeoff_run.py):
  S2: pooled LogReg on 10 price features + 8 market features, monthly expanding
      refits (train rows < month start - 2d), trade p>=0.60 long / p<=0.40 short.
  S3: pooled single-feature LogReg on oi_chg1, fit 19 Aug-6 Oct 2026, traded
      7 Oct-25 Nov 2026 on the 6 OI coins, same thresholds. NO lagged/leakage-free
      substitution (per task order; see report for the Phase 3 verdict).

EXECUTION (Phase 4 rules):
  * Each daily signal (known at 00:00 UTC, date D) is taken at the FIRST live
    scan slot after that: 13:15 WIB = 06:15 UTC on D. Entry price = close of
    the last fully-closed 1h bar before the slot (open 05:00 UTC, close 06:00).
    This is a fill delay vs Phase 2 (23:00 bar close), not signal lookahead:
    the signal uses bars closed by 00:00 UTC only.
  * Fixed 20x isolated. Margin per position = 10% of current equity;
    notional = 20 x margin. $1 notional minimum (needs equity >= $0.50).
  * SL CAP: stop = min(natural SL, 0.8 x liq distance) per coin/side from
    liquidation.py (exact Binance formula). S2 had NO stop in Phase 2, so its
    Phase 4 stop IS the cap (natural = infinity -> capped on every trade).
    S3 TPs derive from the (possibly tightened) SL exactly as Phase 2
    (TP1 1.5R 40%, TP2 2.5R 35%, TP3 max(exp,2.5R) 25%, time-stop remainder).
  * Exits replayed on 1h bars after entry (max 24 bars). Per bar, in order:
    (1) gap liquidation: bar OPENS beyond the liquidation price -> position
    liquidates (full remaining margin lost); (2) SL hit (low/high) -> SL fill;
    (3) TP hits (S3 ladder, SL-first tie rule as Phase 2). SL is always closer
    than liquidation, so a candle reaching liquidation must pass the SL first
    and the SL fills; liquidation occurs ONLY on a gap open beyond LP.
  * Up to 4 NEW positions per WIB calendar day across the 3 slots; one
    position per coin at a time; no other concurrent cap. Signals at a slot
    are ranked strongest first (|p-0.5|).
  * FUNDING: Gate funding_24coins.csv, charged on notional at each settlement
    while open (long pays when rate positive; short pays when negative),
    settlements strictly after entry and <= leg exit time. 5 coins settle
    every 4h, rest every 8h. No funding data before 2026-06-01 (180-day wall)
    -> funding-neutral 1 Jul 2025-31 May 2026, stated as a limitation.
  * COSTS: 0.15% round-trip on notional, charged per closed leg portion
    (incl. liquidation legs). Gross = realised price PnL only (for a
    liquidation leg: -remaining margin); net = gross - fees - funding.
  * LIVES: 3 per strategy. A life ends when equity (no open positions) falls
    below $0.50. Reason (correction standardised across Phase 4 workers):
    margin per position = 10% of equity, notional = 20 x margin = 2 x equity,
    so a $1-notional position needs equity >= $0.50; $0.05 is the MARGIN for
    a $1 notional position ($1/20), not the equity threshold. The $0.0515
    threshold in the original brief would stall a life forever below $0.50
    (no position could ever open). Balance resets to $1.00, max 3 lives; if
    all 3 burn, stop. A one-line $0.0515 counterfactual is recorded separately
    (results_*_cf00515.json) from a second simulator pass over the same
    candidates — it is NOT the operative result.
  * ACCOUNTING: equity = cash + locked margins + unrealised PnL, asserted in
    code; per life, sum(trade net $) == final cash - $1.00 checked to 4dp.
"""
import sys, os, json, math
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/phase4")
from bakeoff import *  # noqa: F401,F403  (H1, FEAT, EIDX, DATES, VOL, MKT, COINS, FEE, START, LAST_ENTRY, END, sl_tp_levels helpers via gate_scan)
import gate_scan as g  # noqa: E402
from liquidation import liq_distance, liq_price, sl_cap, MMR, GATE_FUNDING_INTERVAL_S  # noqa: E402

UTC = timezone.utc
OUT = "/home/hatch/workspace/gate-scanner/research/phase4/market-data"
LEV = 20
LIFE_THRESHOLD = 0.50  # operative: equity < $0.50 ends a life (see docstring).
LIFE_THRESHOLD_CF = 0.0515  # counterfactual only: original brief's literal figure
MAX_LIVES = 3
MAX_NEW_PER_WIB_DAY = 4
FEE_RT = 0.0015  # 0.15% round-trip on notional

def ms(dt):
    return int(dt.timestamp() * 1000)

def dstr(dt):
    return dt.strftime("%Y-%m-%d")

# ---------------------------------------------------------------- funding
FUND = pd.read_csv("/home/hatch/workspace/gate-scanner/research/phase4/funding/funding_24coins.csv",
                   parse_dates=["timestamp_utc"])
FUND["ts"] = FUND["timestamp_utc"].astype("datetime64[ms]").astype(np.int64)
# NOTE: astype("int64") // 10**6 is WRONG here — venv pandas (3.1.1) reads the
# CSV timestamps as datetime64[us], so int64 is microseconds and //1e6 yields
# SECONDS, which made every searchsorted miss (funding silently 0.0 in the
# first run). Casting to datetime64[ms] first is resolution-independent.
# Floor to the settlement grid (per the task): Gate's raw `t` jitters 0-8s
# past the settlement (e.g. ETH 2026-06-01 08:00:02), so floor each coin's
# timestamps to its interval (8h, or 4h for TAO/RENDER/IMX/STRK/POLYX).
FUND["interval_ms"] = FUND["coin"].map(GATE_FUNDING_INTERVAL_S).astype(np.int64) * 1000
FUND["ts"] = (FUND["ts"] // FUND["interval_ms"]) * FUND["interval_ms"]
FUND = FUND.drop_duplicates(subset=["coin", "ts"], keep="first")
FUND_MAP = {}
for coin, sub in FUND.groupby("coin"):
    sub = sub.sort_values("ts")
    FUND_MAP[coin] = (sub["ts"].to_numpy(dtype=np.int64),
                      sub["funding_rate"].to_numpy(dtype=float))
print(f"funding loaded: {len(FUND)} rows, coins={len(FUND_MAP)}, "
      f"range {FUND['timestamp_utc'].min()} -> {FUND['timestamp_utc'].max()}", flush=True)

def funding_cost(coin, side, t0_ms, t1_ms, notional):
    """$ funding paid (positive = paid) on `notional` for settlements in (t0, t1]."""
    if coin not in FUND_MAP or notional == 0 or t1_ms <= t0_ms:
        return 0.0
    ts, rs = FUND_MAP[coin]
    lo = int(np.searchsorted(ts, t0_ms, side="right"))
    hi = int(np.searchsorted(ts, t1_ms, side="right"))
    if hi <= lo:
        return 0.0
    s = float(rs[lo:hi].sum())
    return (s if side == "LONG" else -s) * notional

# ---------------------------------------------------------------- slot mapping
SLOT_UTC = timedelta(hours=6, minutes=15)  # 13:15 WIB = 06:15 UTC, first slot after 00:00 UTC

def slot_entry(coin, sig_date):
    """First scan slot after the daily signal (00:00 UTC sig_date).
    Returns (entry_bar_idx, entry_ts_ms, entry_px) or None if bars missing."""
    slot = datetime(sig_date.year, sig_date.month, sig_date.day, tzinfo=UTC) + SLOT_UTC
    t = H1[coin]["t"]
    i = int(np.searchsorted(t, ms(slot))) - 2  # last bar FULLY closed before the slot:
    # the bar opened at 06:00 closes 07:00, i.e. after the 06:15 slot, so the
    # last closed bar is the 05:00 bar (close 06:00 UTC). (-1 would use the
    # 06:00 bar's close — 45 min after the slot — lookahead in the fill.)
    if i < 0 or i + 24 >= len(t):
        return None
    entry_ts = int(t[i]) + 3600 * 1000  # close of that bar
    return i, entry_ts, float(H1[coin]["c"][i])

def wib_date(ts_ms):
    return (datetime.fromtimestamp(ts_ms / 1000, UTC) + timedelta(hours=7)).date()

# ------------------------------------------------- S3 slot levels (v3+v10+v9, capped)
def slot_levels(coin, j, i, side):
    """Natural SL/TPs at slot entry bar i (daily row j for ATR/vol), then capped.
    Mirrors bakeoff.sl_tp_levels exactly, but at an arbitrary 1h bar i."""
    d = H1[coin]; c = d["c"]; entry = float(c[i])
    f = FEAT[coin].iloc[j]
    atr_pct = float(f["atr_pct"]); atr = atr_pct / 100 * entry
    if side == "LONG":
        wicks = np.sort((c[max(0, i-71):i+1] - d["l"][max(0, i-71):i+1]) / c[max(0, i-71):i+1] * 100)
    else:
        wicks = np.sort((d["h"][max(0, i-71):i+1] - c[max(0, i-71):i+1]) / c[max(0, i-71):i+1] * 100)
    p90 = float(wicks[min(len(wicks)-1, int(0.90 * len(wicks)))]) if len(wicks) else 0.0
    sl_v3 = max(1.5 * atr_pct, p90 + 0.5 * atr_pct, 0.5)
    vf = g.vol_factor(float(VOL[coin][j]), float(MKT[j]))
    sl_dist = sl_v3 * vf
    s = c[max(24, i-719):i+1] / c[max(0, i-743):i-23] - 1
    if side == "LONG":
        dd = np.sort(s[s > 0]); exp_move = float(dd[len(dd)//2]*100) if len(dd) >= 50 else float(np.median(np.abs(s))*100)
    else:
        dd = np.sort(-s[s < 0]); exp_move = float(dd[len(dd)//2]*100) if len(dd) >= 50 else float(np.median(np.abs(s))*100)
    ob_used = False
    try:
        h4 = []
        for b in range(max(0, i-999), i+1, 4):
            seg = slice(b, min(b+4, i+1))
            if seg.stop - seg.start < 4:
                continue
            h4.append({"t": int(d["t"][b]), "o": float(d["o"][b]), "h": float(np.max(d["h"][seg])),
                       "l": float(np.min(d["l"][seg])), "c": float(d["c"][seg.stop-1]),
                       "v": float(np.sum(d["v"][seg]))})
        direction = 1 if side == "LONG" else -1
        wick_sl = entry * (1 - direction * sl_dist / 100)
        ob_cand, ob_zone = g.ob_stop_for(side, entry, wick_sl, h4, atr)
        final_sl, ob_used, _gap = g.apply_ob_stop(side, entry, wick_sl, ob_cand, ob_zone, exp_move, 1.0)
        sl_dist = abs(final_sl / entry - 1) * 100
    except Exception:
        pass
    return sl_dist, exp_move, ob_used

# ---------------------------------------------------------------- exit replay
def replay(coin, i, side, sl_dist_pct, tps):
    """Replay 24x1h bars after entry bar i. Returns (legs, reason, liq_px, sl_px).
    legs: list of (name, frac, px, ts_ms, is_liq). tps=None -> close-hold (S2)."""
    d = H1[coin]; entry = float(d["c"][i]); direction = 1 if side == "LONG" else -1
    liq_px = liq_price(entry, side.lower(), LEV, MMR[coin])
    sl_px = entry * (1 - direction * sl_dist_pct / 100)
    legs = []
    remaining = 1.0
    leg_defs = [(0.40, "TP1"), (0.35, "TP2"), (0.25, "TP3")] if tps else []
    taken = [False] * 3
    exit_bar = min(i + 24, len(d["c"]) - 1)
    reason = "TIME_STOP"
    last_k = exit_bar
    for k in range(i + 1, exit_bar + 1):
        o, hi, lo = float(d["o"][k]), float(d["h"][k]), float(d["l"][k])
        # (1) gap liquidation at the open — only way to liquidate (SL is closer)
        if (direction == 1 and o <= liq_px) or (direction == -1 and o >= liq_px):
            legs.append(("LIQ", remaining, o, int(d["t"][k]), True))
            remaining = 0.0; reason = "LIQ"; last_k = k; break
        # (2) SL fill (SL-first tie rule, as Phase 2)
        sl_hit = (lo <= sl_px) if direction == 1 else (hi >= sl_px)
        if sl_hit:
            legs.append(("SL", remaining, sl_px, int(d["t"][k]) + 3600 * 1000, False))
            remaining = 0.0; reason = "SL"; last_k = k; break
        # (3) TP ladder (S3 only), legs in order
        if tps:
            for li, (frac, name) in enumerate(leg_defs):
                if taken[li] or (li > 0 and not taken[li - 1]):
                    continue
                tp = tps[li]
                hit = (hi >= tp) if direction == 1 else (lo <= tp)
                if hit:
                    legs.append((name, frac, tp, int(d["t"][k]) + 3600 * 1000, False))
                    taken[li] = True; remaining -= frac
                    if name in ("TP1", "TP2"):
                        reason = name  # terminal reason refined below (+TIME / SL / TP3)
            if remaining <= 1e-12:
                reason = "TP3"; last_k = k; break
    if remaining > 0:
        legs.append(("TIME_STOP", remaining, float(d["c"][exit_bar]),
                     int(d["t"][exit_bar]) + 3600 * 1000, False))
        if reason != "TIME_STOP":
            reason = reason + "+TIME"
        last_k = exit_bar
    return legs, reason, liq_px, sl_px, last_k

# ---------------------------------------------------------------- signal regen (Phase 2 exact)
FEATS10 = ["rsi", "atr_pct", "mom24", "mom72", "dist_hi", "dist_lo", "ret5", "ret1",
           "vol_ratio", "atr_ratio"]
MKT8 = ["fng_lag1", "fng_chg1_lag1", "fng_chg7_lag1", "stable_chg1_lag1",
        "stable_chg7_lag1", "cot_hf", "cot_inst", "cot_oi_chg"]
MONTHS = []
_dd = datetime(2025, 7, 1, tzinfo=UTC)
while _dd <= datetime(2026, 11, 1, tzinfo=UTC):
    MONTHS.append(_dd); _dd = (_dd.replace(day=1) + timedelta(days=32)).replace(day=1)

def y_next(coin, j):
    i = int(EIDX[coin][j])
    return 1 if H1[coin]["c"][i+24] > H1[coin]["c"][i] else 0

print("Regenerating S2 signals (Phase 2 exact) ...", flush=True)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
panel = pd.read_csv("/home/hatch/workspace/gate-scanner/research/new-data/panel_daily.csv")
mkt = panel.drop_duplicates("date").set_index("date")[MKT8].sort_index().ffill()
mkt_idx = {d: mkt.loc[d].to_numpy(dtype=float) for d in mkt.index}
SIG2 = []
for mstart in MONTHS:
    mend = (mstart.replace(day=1) + timedelta(days=32)).replace(day=1)
    tr_rows, tr_y = [], []
    for coin in COINS:
        F = FEAT[coin]
        for j in range(len(F)):
            if F["date"].iloc[j] >= mstart - timedelta(days=2):
                continue
            ds = dstr(F["date"].iloc[j])
            if ds not in mkt_idx:
                continue
            x = np.concatenate([F[FEATS10].iloc[j].to_numpy(dtype=float), mkt_idx[ds]])
            if np.isnan(x).any():
                continue
            tr_rows.append(x); tr_y.append(y_next(coin, j))
    mdl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
    mdl.fit(np.array(tr_rows), np.array(tr_y))
    for coin in COINS:
        F = FEAT[coin]
        for j in range(len(F)):
            if not (mstart <= F["date"].iloc[j] < mend):
                continue
            ds = dstr(F["date"].iloc[j])
            if ds not in mkt_idx:
                continue
            x = np.concatenate([F[FEATS10].iloc[j].to_numpy(dtype=float), mkt_idx[ds]])
            if np.isnan(x).any():
                continue
            p = float(mdl.predict_proba(x.reshape(1, -1))[0, 1])
            if p >= 0.60:
                side = "LONG"
            elif p <= 0.40:
                side = "SHORT"
            else:
                continue
            SIG2.append({"coin": coin, "date": F["date"].iloc[j], "j": j,
                         "side": side, "p": p, "strength": abs(p - 0.5)})
print(f"S2 signals: {len(SIG2)}", flush=True)

print("Regenerating S3 signals (Phase 2 exact) ...", flush=True)
ps = pd.read_csv("/home/hatch/workspace/gate-scanner/research/new-data/panel_short.csv")
ps["date"] = pd.to_datetime(ps["date"])
fit = ps[ps["date"] <= "2026-10-06"].dropna(subset=["oi_chg1", "y"])
mdl3 = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, C=1.0))
mdl3.fit(fit[["oi_chg1"]].to_numpy(dtype=float), fit["y"].to_numpy(dtype=int))
print(f"  S3 fit n={len(fit)}, coef {mdl3[-1].coef_[0][0]:.3f}", flush=True)
SIG3 = []
trade = ps[ps["date"] > "2026-10-06"]
for _, r in trade.iterrows():
    coin = r["coin"]
    if coin not in COINS or pd.isna(r["oi_chg1"]):
        continue
    p = float(mdl3.predict_proba(np.array([[r["oi_chg1"]]]))[0, 1])
    if p >= 0.60:
        side = "LONG"
    elif p <= 0.40:
        side = "SHORT"
    else:
        continue
    F = FEAT[coin]
    jj = np.where(pd.to_datetime(F["date"]).dt.date == r["date"].date())[0]
    if len(jj) == 0:
        continue
    SIG3.append({"coin": coin, "date": r["date"].to_pydatetime().replace(tzinfo=UTC),
                 "j": int(jj[0]), "side": side, "p": p, "strength": abs(p - 0.5)})
print(f"S3 signals: {len(SIG3)}", flush=True)

# ---------------------------------------------------------------- simulator
class Life:
    def __init__(self, n):
        self.n = n
        self.trades = []          # closed trade dicts
        self.equity_curve = []    # (date_iso, equity) daily UTC-midnight snapshots
        self.final_capital = None
        self.burned = False
        self.stranded_zombie = False
        self.skips = {}

def mtm_equity(cash, opens, asof_ts_ms):
    """cash + sum(remaining margin + unrealised PnL at last closed bar <= asof)."""
    eq = cash
    for o in opens:
        d = H1[o["coin"]]
        k = int(np.searchsorted(d["t"], asof_ts_ms)) - 1
        k = min(max(k, 0), len(d["c"]) - 1)
        px = float(d["c"][k])
        r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
        eq += o["rem_margin"] + o["rem_notional"] * r
    return eq

def run_strategy(sid, signals, kind, threshold=LIFE_THRESHOLD, suffix=""):
    """kind: 's2' (cap-stop, close-hold) or 's3' (capped ladder)."""
    # ---- build candidates: slot entry + precomputed exit replay
    cands = []
    n_no_bars = 0
    for s in signals:
        se = slot_entry(s["coin"], s["date"])
        if se is None:
            n_no_bars += 1
            continue
        i, entry_ts, entry_px = se
        if s["date"] < START or s["date"] > LAST_ENTRY:
            continue
        liq_d = liq_distance(LEV, MMR[s["coin"]], s["side"].lower())
        cap = sl_cap(liq_d) * 100  # PERCENT: liq_distance returns a fraction,
        # every downstream use of sl_dist is in percent (replay divides by 100)
        if kind == "s2":
            sl_dist, natural, tightened = cap, float("inf"), True
            tps = None
        else:
            natural, exp_move, _ob = slot_levels(s["coin"], s["j"], i, s["side"])
            tightened = natural > cap
            sl_dist = min(natural, cap)
            direction = 1 if s["side"] == "LONG" else -1
            tp1 = entry_px * (1 + direction * 1.5 * sl_dist / 100)
            tp2 = entry_px * (1 + direction * 2.5 * sl_dist / 100)
            tp3 = entry_px * (1 + direction * max(exp_move, 2.5 * sl_dist) / 100)
            tps = (tp1, tp2, tp3)
        legs, reason, liq_px, sl_px, _lk = replay(s["coin"], i, s["side"], sl_dist, tps)
        cands.append({"coin": s["coin"], "date": s["date"], "j": s["j"], "side": s["side"],
                      "p": s["p"], "strength": s["strength"], "entry_idx": i,
                      "entry_ts": entry_ts, "entry_px": entry_px,
                      "sl_dist": sl_dist, "natural_sl": natural, "tightened": tightened,
                      "liq_dist": liq_d, "liq_px": liq_px, "sl_px": sl_px,
                      "tps": tps, "legs": legs, "reason": reason,
                      "exit_ts": legs[-1][3]})
    cands.sort(key=lambda c: (c["entry_ts"], -c["strength"]))
    print(f"[{sid}] candidates with slot entry: {len(cands)} "
          f"(dropped no-bars: {n_no_bars})", flush=True)

    lives = []
    life = Life(1)
    lives.append(life)
    cash = 1.0
    opens = []          # position dicts (with remaining margin/notional, legs, leg pointer)
    pending = []        # (leg_ts, pos_id, leg) not yet settled, sorted by ts on use
    next_pos = 0
    per_day = {}        # WIB date -> new positions opened
    stopped = False
    skip_reasons = {}

    def settle_upto(ts_ms):
        """Settle every pending leg with ts <= ts_ms, in time order."""
        nonlocal cash
        pending.sort(key=lambda x: x[0])
        while pending and pending[0][0] <= ts_ms:
            _ts, _pid, leg = pending.pop(0)
            pos = next((o for o in opens if o["id"] == _pid), None)
            if pos is None:
                continue
            name, frac, px, leg_ts, is_liq = leg
            leg_notional = frac * pos["notional"]
            if is_liq:
                gross = -frac * pos["margin"]
            else:
                move = (px / pos["entry_px"] - 1) if pos["side"] == "LONG" else (1 - px / pos["entry_px"])
                gross = leg_notional * move
            fee = FEE_RT * leg_notional
            fund = funding_cost(pos["coin"], pos["side"], pos["entry_ts"], leg_ts, leg_notional)
            cash += frac * pos["margin"] + gross - fee - fund
            pos["rem_margin"] -= frac * pos["margin"]
            pos["rem_notional"] -= leg_notional
            pos["gross"] += gross; pos["fees"] += fee; pos["funding"] += fund
            pos["legs_done"].append((name, frac, px, leg_ts, is_liq, gross, fee, fund))
            if pos["rem_notional"] <= 1e-12:
                opens.remove(pos)
                pos["net"] = pos["gross"] - pos["fees"] - pos["funding"]
                pos["win"] = 1 if pos["net"] > 0 else 0
                life.trades.append(pos)

    def check_life_end():
        """Burn a life when equity < threshold with no open positions."""
        nonlocal cash, life
        if opens:
            return False
        eq = cash
        if eq < threshold:
            life.final_capital = eq
            life.burned = True
            if len(lives) >= MAX_LIVES:
                return True  # all lives burned -> stop
            life = Life(len(lives) + 1)
            lives.append(life)
            cash = 1.0
            return False
        return False

    # ---- daily loop: UTC-midnight snapshot, then that day's slot entries
    day = datetime(2025, 7, 1, tzinfo=UTC)
    last_day = datetime(2026, 11, 26, tzinfo=UTC)
    ci = 0
    while day <= last_day and not stopped:
        day_start = ms(day)
        settle_upto(day_start)
        # snapshot at midnight (only if this life has begun trading / or day>=START)
        eq = mtm_equity(cash, opens, day_start)
        assert math.isfinite(eq) and eq > -1e-9, f"bad equity {eq}"
        life.equity_curve.append((day.date().isoformat(), eq))
        if check_life_end():
            stopped = True
            break
        day_end = ms(day + timedelta(days=1))
        while ci < len(cands) and cands[ci]["entry_ts"] < day_end:
            c = cands[ci]; ci += 1
            settle_upto(c["entry_ts"])
            if check_life_end():
                stopped = True
                break
            eq = mtm_equity(cash, opens, c["entry_ts"])
            wd = wib_date(c["entry_ts"])
            reason_skip = None
            if per_day.get(wd, 0) >= MAX_NEW_PER_WIB_DAY:
                reason_skip = "cap4"
            elif any(o["coin"] == c["coin"] for o in opens):
                reason_skip = "coin-open"
            elif eq < threshold:
                reason_skip = "below-threshold"
            elif eq < 0.50:
                reason_skip = "zombie"  # reachable only when threshold < 0.50 (counterfactual)
            if reason_skip:
                skip_reasons[reason_skip] = skip_reasons.get(reason_skip, 0) + 1
                continue
            margin = 0.10 * eq
            notional = LEV * margin
            if notional < 1.0 - 1e-12:
                skip_reasons["zombie"] = skip_reasons.get("zombie", 0) + 1
                continue
            pos = {"id": next_pos, "coin": c["coin"], "date": c["date"], "side": c["side"],
                   "p": c["p"], "entry_idx": c["entry_idx"], "entry_ts": c["entry_ts"],
                   "entry_px": c["entry_px"], "margin": margin, "notional": notional,
                   "sl_dist": c["sl_dist"], "natural_sl": c["natural_sl"],
                   "tightened": c["tightened"], "liq_dist": c["liq_dist"],
                   "liq_px": c["liq_px"], "sl_px": c["sl_px"], "tps": c["tps"],
                   "reason": c["reason"], "exit_ts": c["exit_ts"],
                   "rem_margin": margin, "rem_notional": notional,
                   "gross": 0.0, "fees": 0.0, "funding": 0.0, "legs_done": []}
            next_pos += 1
            cash -= margin
            opens.append(pos)
            per_day[wd] = per_day.get(wd, 0) + 1
            for leg in c["legs"]:
                pending.append((leg[3], pos["id"], leg))
        if stopped:
            break
        day += timedelta(days=1)
    # final settle + snapshot
    settle_upto(ms(datetime(2026, 11, 27, tzinfo=UTC)))
    eq = cash + sum(o["rem_margin"] for o in opens)  # any stragglers MTM'd at last close below
    # straggler opens (should be none: all exits <= 25 Nov 23:00 + 24h... guard anyway)
    for o in list(opens):
        d = H1[o["coin"]]; px = float(d["c"][-1])
        r = (px / o["entry_px"] - 1) if o["side"] == "LONG" else (1 - px / o["entry_px"])
        gross = o["rem_notional"] * r
        fee = FEE_RT * o["rem_notional"]
        fund = funding_cost(o["coin"], o["side"], o["entry_ts"],
                            int(d["t"][-1]) + 3600 * 1000, o["rem_notional"])
        cash += o["rem_margin"] + gross - fee - fund
        o["gross"] += gross; o["fees"] += fee; o["funding"] += fund
        o["legs_done"].append(("TRUNCATED", o["rem_notional"] / o["notional"], px,
                               int(d["t"][-1]) + 3600 * 1000, False, gross, fee, fund))
        o["rem_margin"] = 0.0; o["rem_notional"] = 0.0
        o["reason"] = o["reason"] + "+TRUNCATED"
        o["net"] = o["gross"] - o["fees"] - o["funding"]
        o["win"] = 1 if o["net"] > 0 else 0
        opens.remove(o)
        life.trades.append(o)
    life.equity_curve.append(("2026-11-27", cash))
    # life-end / zombie bookkeeping at window end
    if not life.burned:
        if cash < threshold:
            life.final_capital = cash; life.burned = True
        else:
            life.final_capital = cash
            if cash < 0.50:
                life.stranded_zombie = True  # only possible when threshold < 0.50
    # ---- per-life accounting verification: sum(net $) == final - $1.00
    verif = []
    for lf in lives:
        s = sum(t["net"] for t in lf.trades)
        expect = (lf.final_capital - 1.0) if lf.final_capital is not None else None
        resid = (s - expect) if expect is not None else None
        verif.append({"life": lf.n, "sum_net": round(s, 6),
                      "final_minus_1": round(expect, 6) if expect is not None else None,
                      "residual": round(resid, 6) if resid is not None else None,
                      "ok_4dp": bool(abs(resid) < 0.00005) if resid is not None else None})
    # ---- summary
    all_trades = [t for lf in lives for t in lf.trades]
    n = len(all_trades)
    wins = sum(t["win"] for t in all_trades)
    # max DD per life on its daily curve (incl. $1.00 start)
    dds = []
    for lf in lives:
        eqs = np.array([1.0] + [e for _, e in lf.equity_curve], dtype=float)
        peak = np.maximum.accumulate(eqs)
        dds.append(float(np.max((peak - eqs) / peak) * 100) if len(eqs) else 0.0)
    summ = {
        "strategy": sid, "kind": kind, "life_threshold": threshold,
        "signals_total": len(signals), "candidates_slot": len(cands),
        "dropped_no_bars": n_no_bars,
        "skips": skip_reasons, "stopped_all_lives_burned": stopped,
        "lives_used": len(lives),
        "lives": [{"life": lf.n, "final_capital_net": round(lf.final_capital, 6) if lf.final_capital is not None else None,
                   "burned": lf.burned, "stranded_zombie": lf.stranded_zombie,
                   "trades": len(lf.trades),
                   "win_rate": round(sum(t["win"] for t in lf.trades) / len(lf.trades), 4) if lf.trades else None,
                   "max_dd_pct": round(dds[k], 2),
                   "gross_usd": round(sum(t["gross"] for t in lf.trades), 6),
                   "fees_usd": round(sum(t["fees"] for t in lf.trades), 6),
                   "funding_usd": round(sum(t["funding"] for t in lf.trades), 6),
                   "net_usd": round(sum(t["net"] for t in lf.trades), 6)} for k, lf in enumerate(lives)],
        "total_final_net_across_lives": round(sum(lf.final_capital for lf in lives if lf.final_capital is not None), 6),
        "trades": n, "wins": wins,
        "win_rate": round(wins / n, 4) if n else None,
        "max_dd_pct": round(max(dds) if dds else 0.0, 2),
        "gross_usd": round(sum(t["gross"] for t in all_trades), 6),
        "fees_usd": round(sum(t["fees"] for t in all_trades), 6),
        "funding_usd": round(sum(t["funding"] for t in all_trades), 6),
        "net_usd": round(sum(t["net"] for t in all_trades), 6),
        "liquidations": sum(1 for t in all_trades if "LIQ" in t["reason"]),
        "sl_exits": sum(1 for t in all_trades if t["reason"].startswith("SL")),
        "stops_tightened": sum(1 for t in all_trades if t["tightened"]),
        "accounting_verification": verif,
    }
    # ---- save trades + equity
    with open(os.path.join(OUT, f"trades_{sid}{suffix}.csv"), "w") as fh:
        fh.write("life,coin,entry_date,entry_ts_utc,entry_px,side,margin_usd,notional_usd,"
                 "sl_dist_pct,natural_sl_pct,tightened,liq_dist_pct,liq_px,sl_px,"
                 "tp1,tp2,tp3,reason,exit_ts_utc,pnl_gross_usd,fees_usd,funding_usd,"
                 "pnl_net_usd,win\n")
        for lf in lives:
            for t in lf.trades:
                tps = t["tps"] or (float("nan"), float("nan"), float("nan"))
                fh.write(f"{lf.n},{t['coin']},{t['date'].strftime('%Y-%m-%d')},"
                         f"{datetime.fromtimestamp(t['entry_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                         f"{t['entry_px']:.8g},{t['side']},{t['margin']:.6f},{t['notional']:.6f},"
                         f"{t['sl_dist']:.4f},{t['natural_sl'] if np.isfinite(t['natural_sl']) else float('nan'):.4f},"
                         f"{int(t['tightened'])},{t['liq_dist']*100:.4f},{t['liq_px']:.8g},{t['sl_px']:.8g},"
                         f"{tps[0]:.8g},{tps[1]:.8g},{tps[2]:.8g},{t['reason']},"
                         f"{datetime.fromtimestamp(t['exit_ts']/1000, UTC):%Y-%m-%d %H:%M},"
                         f"{t['gross']:.6f},{t['fees']:.6f},{t['funding']:.6f},{t['net']:.6f},{t['win']}\n")
    with open(os.path.join(OUT, f"equity_{sid}{suffix}.csv"), "w") as fh:
        fh.write("life,date,equity_net\n")
        for lf in lives:
            for dt, e in lf.equity_curve:
                fh.write(f"{lf.n},{dt},{e:.6f}\n")
    with open(os.path.join(OUT, f"results_{sid}{suffix}.json"), "w") as fh:
        json.dump(summ, fh, indent=1)
    print(f"[{sid}] " + json.dumps({k: summ[k] for k in
          ("trades", "win_rate", "max_dd_pct", "lives_used", "total_final_net_across_lives",
           "gross_usd", "fees_usd", "funding_usd", "liquidations", "stops_tightened")}), flush=True)
    print(f"[{sid}] lives: " + json.dumps(summ["lives"]), flush=True)
    print(f"[{sid}] skips: {skip_reasons} | verification: {verif}", flush=True)
    return summ

if __name__ == "__main__":
    s2 = run_strategy("s2_cot_trio", SIG2, "s2")
    s3 = run_strategy("s3_okx_oi", SIG3, "s3")
    # Counterfactual only (NOT operative): literal $0.0515 threshold from the
    # original brief, same candidates, to show what it would have changed.
    s2_cf = run_strategy("s2_cot_trio", SIG2, "s2", threshold=LIFE_THRESHOLD_CF, suffix="_cf00515")
    s3_cf = run_strategy("s3_okx_oi", SIG3, "s3", threshold=LIFE_THRESHOLD_CF, suffix="_cf00515")
    json.dump({"s2_cot_trio": s2, "s3_okx_oi": s3},
              open(os.path.join(OUT, "results_s2_s3.json"), "w"), indent=1)
    json.dump({"s2_cot_trio_cf00515": s2_cf, "s3_okx_oi_cf00515": s3_cf},
              open(os.path.join(OUT, "results_s2_s3_cf00515.json"), "w"), indent=1)
    print("DONE", flush=True)
