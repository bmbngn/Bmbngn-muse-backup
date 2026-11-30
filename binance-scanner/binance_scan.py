#!/usr/bin/env python3
"""Binance USDT Perpetual scanner via TradingView data — port of the
Gate.io scanner (~/workspace/gate-scanner/gate_scan.py).

Same algorithm, different exchange and data source. Binance's own API
is geo-blocked from this VM (US IP, HTTP 451 on fapi/api), so all data
comes from TradingView (tv_client.py): the scanner endpoint for the
universe + live bid/ask, and the chart websocket for candles.

What is IDENTICAL to Gate (imported from gate_scan.py, never copied —
so the two scanners cannot drift): TIERS, anchor_cap (N>168h stale
anchor block), tp3_level + prior_daily_swing (v8 swing TP3 with the
1.5x cap), fvgs_from_candles, monthly_levels, reversal_signals (v5),
ml_direction (ens-xgb+lgb+logreg), recheck_verdict (v6/v7 recheck).
Only the data layer differs.

Data-layer differences (and what they cost):
- Native 1M candles from TV — Gate's 1M is invalid and Gate resamples
  from daily. monthly_levels() is fed the native monthly candles
  directly (grouping by calendar month is a no-op on them).
- 7d volume = sum over 7 daily candles of close*volume (quote). TV's
  scanner volume column is BASE volume, so the 24h rank is close*volume.
- Funding / OI / LSR / depth are UNAVAILABLE from TV (scanner returns
  null). They are neutral by design, NOT faked: funding_pct=0.0,
  funding_cost_24h_pct=0.0, oi_change_24h_pct=0.0, funding_hist=[],
  funding guardrail never fires, v5 funding-percentile signal is False,
  the 15% funding/OI confidence weight falls to the neutral 7/7 split
  (oi=0 and funding=0 match neither the LONG nor the SHORT branch),
  crowd_score=0 / crowd_mixed with a note saying the crowd is unknown.
  Every result and the JSON top level record source="binance-tv" and
  funding_available=false, so no downstream reader mistakes the zeros
  for measured values.
- Leverage: TV gives no max leverage — contract cap is 20x, same as
  the Gate scanner's own cap (lev = min(20, floor(15/SL%))).
- Binance is crypto-only: no --crypto-only flag. Contract names are
  Binance-style (XRPUSDT, no underscore) so the recheck book is
  separate from Gate's (XRP_USDT) by construction.

Usage (Gate venv, so XGBoost/LightGBM/sklearn are available):
  ~/workspace/gate-scanner/venv/bin/python binance_scan.py --top 3
  ~/workspace/gate-scanner/venv/bin/python binance_scan.py --cascade --session morning --out <path>.json
Read-only analysis, no trading, no login, no Binance key.
"""
import argparse
import json
import math
import os
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/home/hatch/workspace/gate-scanner")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate_scan as gs
from tv_client import TVClient, fetch_universe

TIERS = gs.TIERS
TOUCH_TOL = gs.TOUCH_TOL
f = gs.f


def scan_contract(contract, tick, tier=1, vol7d=0, tv=None, market_ratio=None):
    """One Binance perp, same logic as gate_scan.scan_contract. tick is a
    TV universe row (tv_symbol, close, bid, ask). tv is a TVClient."""
    if tv is None:
        tv = TVClient()
    tv_symbol = tick["tv_symbol"]
    out = {"contract": contract, "tier": tier, "vol7d_usd": vol7d,
           "source": "binance-tv", "funding_available": False}
    # Funding is UNAVAILABLE from TradingView — neutral by design (0.0),
    # never faked. The guardrail never fires and the funding-aware net
    # move carries no funding cost. See module docstring.
    funding = 0.0
    out["funding_pct"] = 0.0
    # Live bid/ask spread, for the Tier 2/3 spread floors.
    try:
        bid = f(tick.get("bid") or 0)
        ask = f(tick.get("ask") or 0)
        out["spread_pct"] = (ask - bid) / ((bid + ask) / 2) * 100 if bid and ask else None
    except Exception:
        out["spread_pct"] = None
    out["mark_price"] = f(tick.get("close") or 0)
    out["leverage_max"] = 20
    # 1h candles
    h1 = tv.get_candles(tv_symbol, "60", 1000)
    h1 = sorted(h1, key=lambda x: int(x["t"]))
    closes = [f(x["c"]) for x in h1]
    highs = [f(x["h"]) for x in h1]
    lows = [f(x["l"]) for x in h1]
    out["live_1m_price"] = None
    try:
        m1 = tv.get_candles(tv_symbol, "1", 30)
        m1 = sorted(m1, key=lambda x: int(x["t"]))
        out["live_1m_price"] = f(m1[-1]["c"])
        out["m1_candles"] = len(m1)
    except Exception as e:
        out["m1_error"] = str(e)
    price = out["live_1m_price"] or closes[-1]
    out["price"] = price
    # Monthly levels from NATIVE 1M candles (TV has real monthly candles;
    # Gate resamples from daily because its 1M is invalid). monthly_levels
    # groups by calendar month, which is a no-op on monthly candles.
    monthly = tv.get_candles(tv_symbol, "1M", 60)
    levels, fvgs = gs.monthly_levels(monthly)
    out["monthly_levels"] = len(levels)
    out["monthly_fvgs"] = len(fvgs)
    # Daily candles (110: enough for the TP3 swing search + 7d volume).
    daily = tv.get_candles(tv_symbol, "1D", 110)
    # Dynamic N: most recent touch within 0.35%
    best = None  # (N, kind, level, date)
    for kind, lvl, date in levels:
        for idx in range(len(h1) - 1, -1, -1):
            if lows[idx] <= lvl * (1 + TOUCH_TOL) and highs[idx] >= lvl * (1 - TOUCH_TOL):
                n = len(h1) - 1 - idx
                if best is None or n < best[0]:
                    best = (n, kind, lvl, date)
                break
    if best is None:
        n, kind, lvl = 1000, None, None
    else:
        n, kind, lvl, _date = best
    n = max(3, min(1000, n))
    out["N"] = n
    out["anchor_kind"] = kind
    out["anchor_level"] = lvl
    # v4 multi-timeframe: monthly = bias only.
    if kind is None or lvl is None:
        bias = "NEUTRAL"
    elif (kind == "S" and price >= lvl) or (kind == "R" and price > lvl):
        bias = "LONG"
    else:
        bias = "SHORT"
    out["monthly_bias"] = bias
    # 4h FVG structure + 1h FVGs from the candles we already fetch.
    try:
        h4 = sorted(tv.get_candles(tv_symbol, "240", 250), key=lambda x: int(x["t"]))
        f4 = gs.fvgs_from_candles(h4, 0.1, price)
    except Exception as e:
        h4, f4 = [], []
        out["fvg4h_error"] = str(e)
    # v5 funding history: UNAVAILABLE from TV — empty list, so the
    # funding-percentile signal is False (not extreme), never a block.
    out["funding_hist"] = []
    f1 = gs.fvgs_from_candles(h1, 0.1, price)
    out["fvg4h_count"] = len(f4)
    out["fvg1h_count"] = len(f1)

    def _nearest(fv, kind_want, above):
        cands = [(lo, hi) for k, (lo, hi) in fv
                 if k == kind_want and ((lo > price) if above else (hi < price))]
        if not cands:
            return None
        return min(cands, key=lambda x: x[0]) if above else max(cands, key=lambda x: x[1])
    out["fvg4h_bear_above"] = _nearest(f4, "bear", True)
    out["fvg4h_bull_below"] = _nearest(f4, "bull", False)
    out["fvg1h_bear_above"] = _nearest(f1, "bear", True)
    out["fvg1h_bull_below"] = _nearest(f1, "bull", False)
    # Anchored VWAP from touch candle
    start = len(h1) - n
    tpv = 0.0
    vol = 0.0
    for x in h1[start:]:
        tp = (f(x["h"]) + f(x["l"]) + f(x["c"])) / 3
        v = f(x["v"])
        tpv += tp * v
        vol += v
    out["anchored_vwap"] = tpv / vol if vol else price
    out["vwap_dist_pct"] = (price / out["anchored_vwap"] - 1) * 100 if out["anchored_vwap"] else 0
    a = gs.atr(highs, lows, closes)
    out["atr_pct"] = a / price * 100 if price else 0
    out["atr"] = a
    out["rsi14"] = gs.rsi(closes)
    # Median absolute 24h move, last 90 days of 1h closes.
    moves = [abs(closes[i] / closes[i - 24] - 1) * 100 for i in range(24, len(closes))]
    moves_sorted = sorted(moves[-2160:]) if moves else [0]
    out["median_24h_move_pct"] = moves_sorted[len(moves_sorted) // 2] if moves_sorted else 0
    # Signed 24h returns, last 30 days, for the directional expected move.
    signed30 = [(closes[i] / closes[i - 24] - 1) * 100
                for i in range(max(24, len(closes) - 720), len(closes))]
    out["_signed30"] = signed30
    # OI / LSR / depth: UNAVAILABLE from TV. Same values Gate's code sets
    # when its own fetches fail (oi_change 0, ratios None, depth None).
    out["oi_change_24h_pct"] = 0.0
    out["oi_usd"] = None
    out["lsr_account"] = None
    out["lsr_taker"] = None
    out["top_lsr_account"] = None
    out["long_liq_usd"] = None
    out["short_liq_usd"] = None
    out["depth_bid_1pct_usd"] = None
    out["depth_ask_1pct_usd"] = None
    out["depth_total_1pct_usd"] = None
    out["depth_bid_ask_ratio"] = None
    # ML ensemble (XGBoost + LightGBM + LogisticRegression soft vote)
    p_long, acc, base, model = gs.ml_direction(h1)
    out["ml_model"] = model
    out["ml_p_long"] = p_long
    out["ml_accuracy"] = acc
    out["ml_baseline"] = base
    out["ml_beats_baseline"] = bool(acc is not None and base is not None and acc > base)
    out["ml_edge_ok"] = bool(acc is not None and acc >= 0.50)
    # Direction + confidence (honest weights, ML capped if missing)
    long_score = 0.0
    short_score = 0.0
    # S/R reaction 30%
    if kind == "S" and price >= lvl * 0.999:
        long_score += 30
    elif kind == "R" and price <= lvl * 1.001:
        short_score += 30
    elif price > out["anchored_vwap"]:
        long_score += 15
    else:
        short_score += 15
    # MSS/FVG 20%: RSI + momentum
    if out["rsi14"] > 55:
        long_score += 20
    elif out["rsi14"] < 45:
        short_score += 20
    else:
        long_score += 10
        short_score += 10
    # Funding/OI 15% — with funding=0 and oi_change=0 neither branch
    # matches, so both sides take the neutral 7. This is the intended
    # neutral case, not a bug: TV gives no funding/OI signal.
    if out["oi_change_24h_pct"] > 0 and funding <= 0.0005:
        long_score += 15
    elif out["oi_change_24h_pct"] < 0 and funding >= -0.0005:
        short_score += 15
    else:
        long_score += 7
        short_score += 7
    # ML 35% -- only when the ensemble is at least better than chance.
    if p_long is not None and acc is not None and out["ml_edge_ok"]:
        ml_long = min(35.0, p_long * 35)
        ml_short = min(35.0, (1 - p_long) * 35)
        long_score += ml_long
        short_score += ml_short
        out["ml_weight_applied"] = True
    else:
        out["ml_weight_applied"] = False
    side = "LONG" if long_score >= short_score else "SHORT"
    conf = max(long_score, short_score)
    # Funding guardrail -15pp: funding is 0, so it never fires.
    if side == "LONG" and funding > 0.0005:
        conf -= 15
        out["funding_guardrail"] = "-15pp LONG vs funding >+0.05%"
    elif side == "SHORT" and funding < -0.0005:
        conf -= 15
        out["funding_guardrail"] = "-15pp SHORT vs funding <-0.05%"
    else:
        out["funding_guardrail"] = None
    # If no ML, cap at 65 so nothing passes 68% on rules alone
    if not out["ml_weight_applied"]:
        conf = min(conf, 65.0)
    # No-anchor / stale-anchor caps (imported, identical to Gate).
    out["no_anchor"] = out["anchor_level"] is None
    out["anchor_stale_block"] = bool(out["anchor_level"] is not None and n > 168)
    conf = gs.anchor_cap(conf, n, out["anchor_level"] is not None)
    out["side"] = side
    out["confidence"] = round(conf, 1)
    # Directional expected move: median 24h move in the trade direction
    # over the last 30 days.
    if side == "SHORT":
        dir_moves = sorted(-r for r in signed30 if r < 0)
    else:
        dir_moves = sorted(r for r in signed30 if r > 0)
    dir_move = dir_moves[len(dir_moves) // 2] if len(dir_moves) >= 50 else out["median_24h_move_pct"]
    out["expected_24h_move_pct"] = round(dir_move, 2)
    out["expected_24h_move_30d_dir_pct"] = round(dir_move, 2)
    # Net of costs: taker fee 0.15% round trip + spread. Funding cost is
    # 0 by design (unavailable from TV).
    fee_pct = 0.15
    spread = out.get("spread_pct") or 0
    fund = out.get("funding_pct") or 0
    funding_cost_24h_pct = 3 * fund * (1 if side == "LONG" else -1)
    out["funding_cost_24h_pct"] = round(funding_cost_24h_pct, 4)
    net_move = max(0.0, dir_move - fee_pct - spread - funding_cost_24h_pct)
    out["expected_net_move_pct"] = round(net_move, 2)
    exp_move = dir_move
    direction = 1 if side == "LONG" else -1
    out["p24h"] = price * (1 + direction * exp_move / 100)
    # Risk math — manipulation-aware stop-loss (identical to Gate).
    atr_pct = out["atr_pct"]
    if direction == -1:  # SHORT: adverse wick is (high - close)/close
        adv_wicks = sorted((f(x["h"]) - f(x["c"])) / f(x["c"]) * 100
                           for x in h1[-72:] if f(x["c"]))
    else:  # LONG: adverse wick is (close - low)/close
        adv_wicks = sorted((f(x["c"]) - f(x["l"])) / f(x["c"]) * 100
                           for x in h1[-72:] if f(x["c"]))
    p90_wick = adv_wicks[min(len(adv_wicks) - 1, int(0.90 * len(adv_wicks)))] if adv_wicks else 0
    max_wick = adv_wicks[-1] if adv_wicks else 0
    out["p90_wick_72h_pct"] = round(p90_wick, 2)
    out["max_wick_72h_pct"] = round(max_wick, 2)
    sl_dist_pct = max(1.5 * atr_pct, p90_wick + 0.5 * atr_pct, 0.5)
    # v10 adaptive vol-scaled stop (2026-11-26, John's go — improvement #1
    # from the 30-test batch; shared helpers live in gate_scan.py).
    # Same rule as Gate: floor 1.0x, cap 2.5x, max of the coin's own
    # ratio and the market-wide ratio. Applied BEFORE the round-number
    # nudge and the v9 OB logic.
    _sl_v3 = sl_dist_pct
    _own_ratio = gs.vol_ratio(closes)
    _vfactor = gs.vol_factor(_own_ratio, market_ratio)
    sl_dist_pct = _sl_v3 * _vfactor
    out["sl_dist_pct_v3"] = round(_sl_v3, 2)
    out["vol_ratio_own"] = round(_own_ratio, 2)
    out["vol_ratio_mkt"] = round(market_ratio, 2) if market_ratio is not None else None
    out["vol_factor"] = round(_vfactor, 2)
    sl = price * (1 - direction * sl_dist_pct / 100)
    # Round-number nudge.
    step = 1 if price < 100 else (25 if price < 1000 else 500)
    if direction == -1:
        nxt = math.ceil(sl / step) * step
        if 0 <= (nxt - sl) / sl * 100 <= 0.5:
            sl = nxt * 1.0025
            out["sl_round_nudge"] = True
        else:
            out["sl_round_nudge"] = False
    else:
        nxt = math.floor(sl / step) * step
        if 0 <= (sl - nxt) / sl * 100 <= 0.5:
            sl = nxt * 0.9975
            out["sl_round_nudge"] = True
        else:
            out["sl_round_nudge"] = False
    sl_dist_pct = abs(sl / price - 1) * 100
    # v9 order-block-aware stop + lateness gauge (imported from
    # gate_scan.py; identical rule to Gate — see gate_scan.py for the
    # full comment). Everything downstream (TPs, leverage, ratio, EV,
    # FVG warnings, hunt risk) derives from the FINAL sl below.
    out["wick_sl"] = sl
    ob_cand, ob_zone = gs.ob_stop_for(side, price, sl, h4, out["atr"])
    sl, ob_used, ob_gap = gs.apply_ob_stop(side, price, sl, ob_cand, ob_zone,
                                           net_move, TIERS[tier]["ratio"])
    sl_dist_pct = abs(sl / price - 1) * 100
    out["ob_zone"] = list(ob_zone) if ob_zone else None
    out["ob_sl"] = ob_cand
    out["ob_stop_used"] = ob_used
    out["ob_gap_flag"] = ob_gap
    ob_dist, ob_x, late, late_reason = gs.ob_lateness(side, price, ob_zone, net_move)
    out["ob_distance_pct"] = ob_dist
    out["ob_distance_x_exp"] = ob_x
    out["late_block"] = late
    out["late_block_reason"] = late_reason
    out["hunt_risk"] = bool(max_wick > sl_dist_pct)
    out["sl_dist_pct"] = round(sl_dist_pct, 2)
    tp1 = price * (1 + direction * 1.5 * sl_dist_pct / 100)
    tp2 = price * (1 + direction * 2.5 * sl_dist_pct / 100)
    lev = min(out["leverage_max"], 20, math.floor(15 / sl_dist_pct)) if sl_dist_pct > 0 else 1
    # TP3: prior daily swing beyond TP2 (v8 trial), else further of P_24h / TP2.
    swing = gs.prior_daily_swing(daily, direction, tp2)
    tp3, tp3_source = gs.tp3_level(price, direction, exp_move, sl_dist_pct, swing)
    tp3_move = abs(tp3 / price - 1) * 100 if price else 0
    out.update({"sl": sl, "sl_dist_pct": round(sl_dist_pct, 2), "tp1": tp1, "tp2": tp2,
                "tp3": tp3, "tp3_move_pct": round(tp3_move, 2),
                "tp3_is_p24h": tp3_source == "p24h", "tp3_source": tp3_source,
                "tp3_swing_level": swing, "leverage": max(1, lev)})
    # v7 time stop: the thesis is 24h.
    _now = datetime.now(timezone.utc)
    out["entered_utc"] = _now.isoformat()
    out["time_stop_utc"] = (_now + timedelta(hours=24)).isoformat()
    # v4 FVG warnings (display only, never change the gate).
    def _inside(x, gap):
        return gap is not None and gap[0] <= x <= gap[1]
    if direction == -1:
        out["sl_inside_supply"] = bool(
            _inside(sl, out["fvg4h_bear_above"]) or _inside(sl, out["fvg1h_bear_above"]))
        bull_below = out["fvg1h_bull_below"]
        out["bounce_risk"] = bool(bull_below and 0 <= (price - bull_below[1]) / price * 100 <= 0.5)
        out["tp_demand_warning"] = bool(bull_below and tp1 < bull_below[0])
    else:
        out["sl_inside_supply"] = bool(
            _inside(sl, out["fvg4h_bull_below"]) or _inside(sl, out["fvg1h_bull_below"]))
        bear_above = out["fvg1h_bear_above"]
        out["bounce_risk"] = bool(bear_above and 0 <= (bear_above[0] - price) / price * 100 <= 0.5)
        out["tp_demand_warning"] = bool(bear_above and tp1 > bear_above[1])
    # v5 turning-point filter (hard block). funding_hist is empty, so the
    # funding-percentile signal is False; the other four signals still run.
    cur_fund = out["funding_pct"] / 100 if out.get("funding_pct") is not None else None
    rev = gs.reversal_signals(h4, out.get("funding_hist") or [], cur_fund, direction)
    out["reversal_signals"] = rev["signals"]
    out["reversal_score"] = rev["score"]
    out["reversal_block"] = rev["block"]
    out["reversal_warning"] = rev["warning"]
    # Tiered actionable rule.
    rule = TIERS[tier]
    out["exp_sl_ratio_abs"] = round(out["median_24h_move_pct"] / sl_dist_pct, 2) if sl_dist_pct else 0
    out["exp_sl_ratio"] = round(net_move / sl_dist_pct, 2) if sl_dist_pct else 0
    tp1_dist = 1.5 * sl_dist_pct
    if out["ml_weight_applied"] and acc is not None:
        out["expectancy_pct"] = round(acc * tp1_dist - (1 - acc) * sl_dist_pct - out.get("funding_cost_24h_pct", 0), 2)
    else:
        out["expectancy_pct"] = None
    # Crowd / depth: UNAVAILABLE from TV. Fixed neutral values with an
    # explicit note — never invented from nothing.
    out["crowd_score"] = 0
    out["crowd_flag"] = "crowd_mixed"
    out["crowd_note"] = "TradingView has no Binance LSR/depth — crowd unknown"
    out["tier_rule"] = rule
    vol_ok = vol7d >= rule["vol7d_min"]
    spread_ok = rule["spread_max"] is None or (
        out["spread_pct"] is not None and out["spread_pct"] <= rule["spread_max"])
    ev_ok = out["expectancy_pct"] is None or out["expectancy_pct"] > 0
    # v11: monthly bias is a WARNING only, not a gate (see gate_scan.py:
    # monthly bias -> 24h direction 50.5% vs 51.2% base, n=685 — no
    # signal, so blocking on it blocked on noise). Flagged, not rejected.
    out["monthly_bias_warning"] = not (
        out["monthly_bias"] == "NEUTRAL" or side == out["monthly_bias"])
    out["actionable"] = bool(
        conf >= rule["conf"] and exp_move >= rule["exp"]
        and out["exp_sl_ratio"] >= rule["ratio"]
        and vol_ok and spread_ok and ev_ok and not out["no_anchor"]
        and not out["reversal_block"] and not out["late_block"])
    out.pop("_signed30", None)
    return out


def _vol7d(tv, tick):
    """True 7d quote volume = sum over 7 daily candles of close*volume.
    Falls back to 24h quote volume x 7."""
    try:
        d7 = tv.get_candles(tick["tv_symbol"], "1D", 7)
        return sum(f(x["c"]) * f(x["v"]) for x in d7)
    except Exception:
        return tick["quote24h"] * 7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--cascade", action="store_true",
                    help="Tiered cascade: Tier 1 ranks 1-25, then Tier 2 ranks 26-50 only if Tier 1 gives 0 actionable, then Tier 3 ranks 51-100 only if Tier 2 also gives 0, then Tier 4 ranks 101-200 only if Tier 3 also gives 0. Tiers 1-3 use stricter rules as they deepen; Tier 4 uses the flat Tier 2 bar with a $10M volume floor.")
    ap.add_argument("--out", default="")
    ap.add_argument("--resume", action="store_true",
                    help="Resume from an --out file left by a cut-off run: contracts already scanned in it are skipped instead of re-scanned. Use with the same --out path as the interrupted run.")
    ap.add_argument("--prev", default="",
                    help="Previous scan JSON to recheck (v6). Default: auto-discover the newest scan-*.json in the --out directory. Empty + no --out = no recheck.")
    ap.add_argument("--no-recheck", action="store_true", help="Skip the v6 recheck of the previous scan's setups.")
    ap.add_argument("--session", choices=["morning", "evening", "auto"], default="auto",
                    help="Recheck session: morning = report-only (only hard invalidation closes a position), evening = decision (a weak setup closes before the night session). auto: evening only when WIB hour >= 20 (the 21:00 scan), else morning.")
    args = ap.parse_args()
    t0 = time.time()
    tv = TVClient()
    try:
        tickers = fetch_universe()
    except Exception as e:
        print(f"Universe fetch failed: {e}", flush=True)
        return
    # Rank by 24h quote volume (close*base volume — the TV scanner's
    # volume column is base volume), then true 7d for top 50.
    ranked24 = tickers
    cand = ranked24[:50]
    print(f"Step 1: {len(tickers)} Binance USDT perps, computing true 7d volume for top 50 by 24h quote volume...", flush=True)
    for t in cand:
        t["_vol7d"] = _vol7d(tv, t)
    tick_map = {t["contract"]: t for t in tickers}

    # v10 market-wide vol regime (2026-11-26): BTC/ETH/BNB 1h closes via
    # the TV websocket, fetched once per run — vol spills market-wide at
    # near-full strength, so the regime is measured on the majors, not
    # per coin. Symbols come from the universe rows themselves. Each
    # major is fetched independently; on any failure that major is
    # skipped, and if all fail market_ratio stays None (each contract
    # then uses its own ratio only). Never fails the scan.
    market_ratio = None
    try:
        _majors = []
        for _m in ("BTCUSDT", "ETHUSDT", "BNBUSDT"):
            try:
                _sym = tick_map[_m]["tv_symbol"]
                _mc = sorted(tv.get_candles(_sym, "60", 1000), key=lambda x: int(x["t"]))
                _majors.append((_m, gs.vol_ratio([f(x["c"]) for x in _mc])))
            except Exception as _e:
                print(f"  Market vol: {_m} fetch failed ({_e}), skipped.", flush=True)
        if _majors:
            market_ratio = sum(r for _, r in _majors) / len(_majors)
            print(f"Market vol regime: " + " ".join(f"{m} {r:.2f}x" for m, r in _majors) +
                  f" -> mean {market_ratio:.2f}x", flush=True)
    except Exception as e:
        print(f"Market vol fetch failed ({e}) — vol factor uses each coin's own ratio only.", flush=True)
        market_ratio = None

    results = []
    done = set()
    recheck_results = []
    scan_started_utc = datetime.now(timezone.utc).isoformat()

    def save_checkpoint(partial=True):
        if not args.out:
            return
        payload = {"scan_utc": scan_started_utc, "results": results,
                   "recheck": recheck_results, "partial": partial,
                   "source": "binance-tv", "funding_available": False}
        tmp = args.out + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(payload, fh, indent=2, default=str)
        os.replace(tmp, args.out)

    if args.resume and args.out and os.path.exists(args.out):
        try:
            with open(args.out) as fh:
                prev = json.load(fh)
            results = prev.get("results", [])
            scan_started_utc = prev.get("scan_utc", scan_started_utc)
            done = {(r["contract"], r["tier"]) for r in results}
            # Keep the earlier run's recheck verdicts: a --no-recheck resume
            # (evening Tiers 2-4) must not wipe the Tier 1 run's decisions.
            recheck_results = prev.get("recheck", [])
            print(f"Resuming: {len(results)} contracts already scanned in {args.out}, skipping them. "
                  f"Kept {len(recheck_results)} recheck verdicts.", flush=True)
        except Exception as e:
            print(f"Resume file unreadable ({e}), starting fresh.", flush=True)
            results, done = [], set()

    def scan_list(candidates, tier):
        rule = TIERS[tier]
        print(f"\nTier {tier}: scanning {len(candidates)} contracts "
              f"(conf>={rule['conf']}%, exp>={rule['exp']}%, ratio>={rule['ratio']}, "
              f"7d vol>={rule['vol7d_min']/1e6:.0f}M, spread<={rule['spread_max']}%)", flush=True)
        out_list = []
        for t in candidates:
            c = t["contract"]
            if (c, tier) in done:
                print(f"  [T{tier}] {c}: skipped (already in checkpoint)", flush=True)
                continue
            try:
                r = scan_contract(c, tick_map[c], tier=tier, vol7d=t["_vol7d"], tv=tv, market_ratio=market_ratio)
                out_list.append(r)
                results.append(r)
                done.add((c, tier))
                save_checkpoint()
                print(f"  [T{tier}] {c}: N={r['N']}h {r['anchor_kind']} "
                      f"${r['anchor_level'] if r['anchor_level'] else 0:,.2f} "
                      f"price ${r['price']:,.4f} VWAPdist {r['vwap_dist_pct']:+.2f}% RSI {r['rsi14']:.0f} "
                      f"fund {r['funding_pct']:+.4f}% OI24h {r['oi_change_24h_pct']:+.2f}% "
                      f"spread {r['spread_pct'] if r['spread_pct'] is not None else float('nan'):.4f}% "
                      f"ML {r['ml_model']} acc={r['ml_accuracy']} base={r['ml_baseline']} "
                      f"beats_base={r['ml_beats_baseline']} -> {r['side']} {r['confidence']}% "
                      f"expDir {r['expected_24h_move_pct']}% net {r['expected_net_move_pct']}% "
                      f"ratio {r['exp_sl_ratio']} (abs {r['exp_sl_ratio_abs']}) EV {r['expectancy_pct']}% "
                      f"LSR {r['lsr_account']} topLSR {r['top_lsr_account']} "
                      f"depth1% ${r['depth_total_1pct_usd'] if r['depth_total_1pct_usd'] is not None else 0:,.0f} "
                      f"crowd {r['crowd_flag']} ({r['crowd_score']:+d}) "
                      f"SL {r['sl_dist_pct']}% volF {r.get('vol_factor', 1.0)}x p90wick {r['p90_wick_72h_pct']}% maxwick {r['max_wick_72h_pct']}% "
                      f"hunt={'YES' if r['hunt_risk'] else 'no'} "
                      f"bias {r['monthly_bias']} "
                      f"slInSupply={'YES' if r['sl_inside_supply'] else 'no'} "
                      f"bounce={'YES' if r['bounce_risk'] else 'no'} "
                      f"tpWall={'YES' if r['tp_demand_warning'] else 'no'} "
                      f"rev={r['reversal_score']}"
                      f"{' BLOCK' if r['reversal_block'] else (' warn' if r['reversal_warning'] else '')} "
                      f"actionable={r['actionable']}", flush=True)
            except Exception as e:
                print(f"  [T{tier}] {c}: FAILED {e}", flush=True)
        return out_list

    def run_recheck():
        """Same v6/v7 recheck as Gate (imported recheck_verdict), against
        this scanner's own previous file. Contract names are Binance-style
        (XRPUSDT), so Gate positions (XRP_USDT) never match by accident."""
        prev_path = args.prev
        if not prev_path and args.out:
            out_dir = os.path.dirname(os.path.abspath(args.out))
            try:
                cands = [os.path.join(out_dir, f) for f in os.listdir(out_dir)
                         if f.startswith("scan-") and f.endswith(".json")]
            except Exception:
                cands = []
            cands = [p for p in cands if os.path.abspath(p) != os.path.abspath(args.out)]
            cands.sort(key=os.path.getmtime, reverse=True)
            prev_path = ""
            for p in cands[:5]:
                try:
                    with open(p) as fh:
                        _d = json.load(fh)
                except Exception:
                    continue
                if "recheck" in _d:
                    prev_path = p
                    break
                if [r for r in _d.get("results", []) if r.get("actionable")]:
                    prev_path = p
                    break
            if not prev_path and cands:
                prev_path = cands[0]
        if not prev_path or not os.path.exists(prev_path):
            print("\nRecheck: no previous scan file found — nothing to recheck.", flush=True)
            return []
        try:
            with open(prev_path) as fh:
                prev_data = json.load(fh)
        except Exception as e:
            print(f"\nRecheck: previous file unreadable ({e}).", flush=True)
            return []
        try:
            prev_utc = datetime.fromisoformat(prev_data.get("scan_utc", ""))
        except Exception:
            prev_utc = None
        now_utc = datetime.now(timezone.utc)

        def _norm(rec, is_carried):
            entered = rec.get("entered_utc")
            if not entered and is_carried and rec.get("hours_old") is not None and prev_utc is not None:
                entered = (prev_utc - timedelta(hours=float(rec["hours_old"]))).isoformat()
            if not entered:
                entered = prev_data.get("scan_utc") or now_utc.isoformat()
            try:
                entered_dt = datetime.fromisoformat(entered)
            except Exception:
                entered_dt = now_utc
            stop = rec.get("time_stop_utc") or (entered_dt + timedelta(hours=24)).isoformat()
            return {"contract": rec["contract"], "side": rec["side"],
                    "entry": rec.get("entry") if is_carried else rec.get("price"),
                    "sl": rec["sl"], "tp1": rec["tp1"],
                    "tp2": rec.get("tp2") or rec["tp1"], "tp3": rec.get("tp3") or rec["tp1"],
                    "tier": rec.get("tier", 1), "entered_utc": entered,
                    "time_stop_utc": stop, "extensions": rec.get("extensions", 0),
                    "prev_confidence": rec.get("prev_confidence") if is_carried else rec.get("confidence"),
                    "checked_from_utc": rec.get("checked_from_utc") or entered}
        positions = []
        seen = set()
        for rec in prev_data.get("recheck", []) or []:
            if rec.get("verdict") in ("HOLD", "HOLD_WEAK", "EXTEND_24H"):
                positions.append(_norm(rec, True))
                seen.add(rec["contract"])
        for r in prev_data.get("results", []) or []:
            if r.get("actionable") and r["contract"] not in seen:
                positions.append(_norm(r, False))
                seen.add(r["contract"])
        if not positions:
            print(f"\nRecheck: previous scan {os.path.basename(prev_path)} has no open positions — nothing to recheck.", flush=True)
            return []
        if args.session in ("morning", "evening"):
            session = args.session
        else:
            wib_hour = (now_utc.hour + 7) % 24
            session = "evening" if wib_hour >= 20 else "morning"
        print(f"\nRecheck ({session} session, {len(positions)} open position(s) from "
              f"{os.path.basename(prev_path)}):", flush=True)
        cur_by_contract = {r["contract"]: r for r in results}
        out = []
        for pos in positions:
            c = pos["contract"]
            cur = cur_by_contract.get(c)
            if cur is None:
                if c not in tick_map:
                    print(f"  {c}: not in Binance universe this run — NOT_SCANNED", flush=True)
                    cur = None
                else:
                    try:
                        v7 = _vol7d(tv, tick_map[c])
                    except Exception:
                        v7 = 0
                    try:
                        cur = scan_contract(c, tick_map[c], tier=pos.get("tier", 1), vol7d=v7, tv=tv, market_ratio=market_ratio)
                    except Exception as e:
                        cur = None
                        print(f"  {c}: recheck read failed ({e})", flush=True)
            touches = {"sl_hit": False, "tp1_hit": False, "tp2_hit": False, "tp3_hit": False}
            try:
                try:
                    chk_dt = datetime.fromisoformat(pos["checked_from_utc"])
                except Exception:
                    chk_dt = now_utc
                hrs = max(0.0, (now_utc - chk_dt).total_seconds() / 3600)
                lim = max(3, min(48, int(hrs) + 2))
                h1 = sorted(tv.get_candles(tick_map[c]["tv_symbol"], "60", lim), key=lambda x: int(x["t"])) if c in tick_map else []
                if pos["side"] == "SHORT":
                    touches["sl_hit"] = any(f(x["h"]) >= pos["sl"] for x in h1)
                    touches["tp1_hit"] = any(f(x["l"]) <= pos["tp1"] for x in h1)
                    touches["tp2_hit"] = any(f(x["l"]) <= pos["tp2"] for x in h1)
                    touches["tp3_hit"] = any(f(x["l"]) <= pos["tp3"] for x in h1)
                else:
                    touches["sl_hit"] = any(f(x["l"]) <= pos["sl"] for x in h1)
                    touches["tp1_hit"] = any(f(x["h"]) >= pos["tp1"] for x in h1)
                    touches["tp2_hit"] = any(f(x["h"]) >= pos["tp2"] for x in h1)
                    touches["tp3_hit"] = any(f(x["h"]) >= pos["tp3"] for x in h1)
            except Exception as e:
                print(f"  {c}: touch check failed ({e})", flush=True)
            verdict, reason = gs.recheck_verdict(pos, cur, session, now_utc, touches)
            rec = {"contract": c, "side": pos["side"], "entry": pos["entry"],
                   "sl": pos["sl"], "tp1": pos["tp1"], "tp2": pos["tp2"], "tp3": pos["tp3"],
                   "tier": pos.get("tier", 1), "entered_utc": pos["entered_utc"],
                   "time_stop_utc": pos["time_stop_utc"], "extensions": pos.get("extensions", 0),
                   "checked_from_utc": pos["checked_from_utc"],
                   "prev_confidence": pos["prev_confidence"],
                   "hours_old": round((now_utc - datetime.fromisoformat(pos["entered_utc"])).total_seconds() / 3600, 1) if pos.get("entered_utc") else None,
                   "session": session,
                   "sl_hit": touches["sl_hit"], "tp1_hit": touches["tp1_hit"],
                   "tp2_hit": touches["tp2_hit"], "tp3_hit": touches["tp3_hit"],
                   "cur_confidence": cur["confidence"] if cur else None,
                   "cur_side": cur["side"] if cur else None,
                   "cur_price": cur["price"] if cur else None,
                   "verdict": verdict, "reason": reason}
            if verdict == "EXTEND_24H" and cur is not None:
                direction = 1 if pos["side"] == "LONG" else -1
                r_new = abs(cur["price"] - pos["entry"])
                rec["sl"] = pos["entry"]
                rec["tp1"] = cur["price"] + direction * 1.5 * r_new
                rec["tp2"] = cur["price"] + direction * 2.5 * r_new
                r_new_pct = r_new / cur["price"] * 100 if cur["price"] else 0
                rec["tp3"], rec["tp3_source"] = gs.tp3_level(
                    cur["price"], direction, cur["expected_24h_move_pct"],
                    r_new_pct, cur.get("tp3_swing_level"))
                rec["time_stop_utc"] = (now_utc + timedelta(hours=24)).isoformat()
                rec["extensions"] = 1
                rec["checked_from_utc"] = now_utc.isoformat()
                reason += (f" | new SL ${rec['sl']:,.2f} (breakeven) TP1 ${rec['tp1']:,.2f} "
                           f"TP2 ${rec['tp2']:,.2f} TP3 ${rec['tp3']:,.2f}")
                rec["reason"] = reason
            out.append(rec)
            print(f"  {c} {pos['side']} entry ${pos['entry']:,.2f} (was {pos['prev_confidence']:.0f}%) -> "
                  f"{verdict}: {reason}", flush=True)
        return out

    ranked7d = sorted(cand, key=lambda x: x["_vol7d"], reverse=True)
    if args.cascade:
        print(f"Cascade scan {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC (source: Binance via TradingView)", flush=True)
        tier1 = ranked7d[:25]
        for i, t in enumerate(tier1, 1):
            print(f"  T1 {i:2d}. {t['contract']:15s} 7d ${t['_vol7d']/1e9:.2f}B", flush=True)
        scan_list(tier1, 1)
        actionable = [r for r in results if r["actionable"]]
        if not actionable:
            tier2 = ranked7d[25:50]
            print("\nTier 1 gave 0 actionable, moving to Tier 2 (ranks 26-50).", flush=True)
            scan_list(tier2, 2)
            actionable = [r for r in results if r["actionable"]]
        if not actionable:
            print("\nTier 2 gave 0 actionable, moving to Tier 3 (ranks 51-100). "
                  "Computing true 7d volume for ranks 51-100 by 24h...", flush=True)
            cand2 = ranked24[50:100]
            for t in cand2:
                t["_vol7d"] = _vol7d(tv, t)
            all100 = sorted(cand + cand2, key=lambda x: x["_vol7d"], reverse=True)
            tier3 = all100[50:100]
            scan_list(tier3, 3)
            actionable = [r for r in results if r["actionable"]]
        if not actionable:
            print("\nTier 3 gave 0 actionable, moving to Tier 4 (ranks 101-200). "
                  "Computing true 7d volume for ranks 101-200 by 24h...", flush=True)
            cand3 = ranked24[100:200]
            for t in cand3:
                t["_vol7d"] = _vol7d(tv, t)
            all200 = sorted(cand + cand2 + cand3, key=lambda x: x["_vol7d"], reverse=True)
            tier4 = all200[100:200]
            scan_list(tier4, 4)
    else:
        top = ranked7d[:args.top]
        print(f"Top {args.top} by 7d volume (scan {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, source: Binance via TradingView):", flush=True)
        for i, t in enumerate(top, 1):
            print(f"  {i:2d}. {t['contract']:15s} 7d ${t['_vol7d']/1e9:.2f}B  24h ${t['quote24h']/1e9:.2f}B", flush=True)
        scan_list(top, 1)
    results.sort(key=lambda x: x["confidence"], reverse=True)
    actionable = [r for r in results if r["actionable"]]
    tiers_scanned = sorted(set(r["tier"] for r in results))
    print(f"\nScan time: {time.time()-t0:.0f}s | Contracts: {len(results)} | Tiers scanned: {tiers_scanned} | "
          f"Fresh touch <72h: {sum(1 for r in results if r['N'] < 72)} | Actionable: {len(actionable)}")
    for i, r in enumerate(actionable, 1):
        print(f"\n#{i} [Tier {r['tier']}] {r['contract']} {r['side']} {r['confidence']}% lev {r['leverage']}x")
        tp3_note = ""
        if r.get("tp3_source") == "swing_high":
            tp3_note = " [TP3 = prior daily swing high — v8 trial]"
        elif r.get("tp3_source") == "swing_low":
            tp3_note = " [TP3 = prior daily swing low — v8 trial]"
        print(f"  Entry ${r['price']:,.4f} | SL ${r['sl']:,.4f} (-{r['sl_dist_pct']}%) | "
              f"TP1 ${r['tp1']:,.4f} TP2 ${r['tp2']:,.4f} TP3 ${r['tp3']:,.4f} (TP3 move {r['tp3_move_pct']:+.2f}%, P_24h {r['expected_24h_move_pct']:+.2f}%){tp3_note}")
        try:
            _stop_wib = datetime.fromisoformat(r["time_stop_utc"]) + timedelta(hours=7)
            print(f"  Close by {_stop_wib:%Y-%m-%d %H:%M} WIB (24h thesis — funding unavailable from TradingView, so no funding cost in the net move; recheck closes at market, or extends once if winning)")
        except Exception:
            pass
        anchor_txt = (f"Monthly {r['anchor_kind']} ${r['anchor_level']:,.2f} touched N={r['N']}h ago"
                      if r['anchor_level'] is not None else "No monthly anchor touched in 1000h")
        print(f"  Anchor: {anchor_txt} | "
              f"Funding n/a (TV) OI24h n/a | ML {r['ml_model']} acc={r['ml_accuracy']}")
        print(f"  Crowd: {r['crowd_flag']} ({r['crowd_score']:+d}) — {r['crowd_note']} (warning only, does not change the gate)")
        fvg_txt = []
        if r['fvg4h_bear_above']:
            fvg_txt.append(f"4h bear FVG above ${r['fvg4h_bear_above'][0]:,.2f}-${r['fvg4h_bear_above'][1]:,.2f}")
        if r['fvg4h_bull_below']:
            fvg_txt.append(f"4h bull FVG below ${r['fvg4h_bull_below'][0]:,.2f}-${r['fvg4h_bull_below'][1]:,.2f}")
        if r['fvg1h_bull_below']:
            fvg_txt.append(f"1h bull FVG below ${r['fvg1h_bull_below'][0]:,.2f}-${r['fvg1h_bull_below'][1]:,.2f}")
        if r['fvg1h_bear_above']:
            fvg_txt.append(f"1h bear FVG above ${r['fvg1h_bear_above'][0]:,.2f}-${r['fvg1h_bear_above'][1]:,.2f}")
        warn_txt = []
        if r['sl_inside_supply']:
            warn_txt.append("STOP SITS INSIDE SUPPLY — a retracement into the gap can sweep it")
        if r['bounce_risk']:
            warn_txt.append("BOUNCE RISK — price sits on demand below")
        if r['tp_demand_warning']:
            warn_txt.append("TP1 IS BEHIND DEMAND — target sits beyond a demand wall")
        if r['hunt_risk']:
            warn_txt.append("HUNT RISK — worst 72h wick beats the SL")
        print(f"  Monthly bias: {r['monthly_bias']} | FVG: {'; '.join(fvg_txt) if fvg_txt else 'none nearby'}")
        if warn_txt:
            print(f"  Warnings: {'; '.join(warn_txt)}")
        rs = r['reversal_signals']
        rev_on = [k for k in ("funding_extreme", "rsi_divergence", "structure_break", "pct_b_extreme", "volume_climax") if rs.get(k)]
        print(f"  Reversal: score {r['reversal_score']}/5"
              f"{' — BLOCKED (structure broke + another signal)' if r['reversal_block'] else (' — warning only' if r['reversal_warning'] else '')}"
              f" | on: {', '.join(rev_on) if rev_on else 'none'}"
              f" | funding percentile {rs.get('funding_pctile')}% | %B {rs.get('pct_b')}")
    if not args.no_recheck:
        recheck_results = run_recheck()
    save_checkpoint(partial=False)
    if args.out:
        print(f"\nSaved {args.out}")
    if not actionable:
        print("\nNo setup passed its tier rules (Tier 1: conf>=68%, exp>=1.5%, ratio>=1.0; "
              "Tier 2: conf>=75%, exp>=3.0%, ratio>=1.25; Tier 3: conf>=80%, exp>=5.0%, ratio>=1.5; "
              "Tier 4: conf>=75%, exp>=3.0%, ratio>=1.25, 7d vol>=$10M). "
              "No trade signal - this is the honest output, not a forced pick.")
    try:
        tv.close()
    except Exception:
        pass


if __name__ == "__main__":
    main()
