"""Phase 8 worker B — net yield after costs + basis risk. Analysis only, no trading.
METHOD (fixed before running):
- Window: 2026-06-01 00:00 UTC (Gate 180-day wall) to last settlement
  2026-11-27 16:00 UTC (8h coins) / 20:00 UTC (4h coins). NO extrapolation.
- Trade: enter ONCE at window start (long 1 coin spot + short 1 coin perp),
  exit ONCE at window end. Held the whole window. NO rebalancing.
- Gross funding (short receives +r): sum over settlements of r_i * Pperp(day_i)/Pperp(entry),
  as % of entry notional. Funding is charged on current position value, so a
  settlement when price is 2x entry pays 2x in % of entry notional. Pperp(day)
  is the Gate futures 1d close; entry price = 2026-05-31 futures close.
  Settlement rates are used only on/after their own timestamp (no lookahead;
  trivially satisfied: a buy-and-hold uses no timing decisions at all).
- Costs, Gate.io VIP 0 (no VIP, no GT discount), verified against Gate's
  published schedule Nov 2026 (fee page / Gate Learn, updated 4 Nov 2026):
  spot taker 0.10% / trade, perp taker 0.05% / trade. NOTE: Gate's public API
  pair field still carries a stale 0.20% spot fee (pre-Jan-2024 cut); the live
  VIP 0 rate is 0.10%. Spread 0.02% (2 bps) per execution (crossing
  half-spread; optimistic for thin alts, flagged). 4 executions
  (enter spot+perp, exit spot+perp):
  round trip BASE = 2*(0.10+0.02) + 2*(0.05+0.02) = 0.38% of notional.
  Net = gross - 0.38%. Annualised = net * 365/days.
  Sensitivities: net at 0.58% RT (if the stale 0.20% spot fee applied) and
  at 1.00% RT (wide-spread thin alts).
- Denominator: $1 of hedge notional (= spot purchase). The short's margin is
  NOT counted as extra capital; if it needed separate margin, yield on total
  capital would be lower (halve it at 2x effective leverage). Stated, not hidden.
- Drift (no rebalance): coin ratio stays 1:1 by construction. Dollar drift is
  the basis b(t) = (S(t)-F(t))/F(t) from Gate spot vs futures 1d closes.
- Basis-risk MTM (the safety number): MTM(t) = [S(t)-S0]/S0 - [F(t)-F0]/F0,
  % of entry notional, S0/F0 = 2026-05-31 closes. Max DD = worst peak-to-trough
  fall of the MTM series (starts at 0). Worst day = min daily change.
  Also total equity E(t) = MTM(t) + funding accrued through day t, and its max DD.
- Pooled: equal-weight mean across the 24 coins, daily series aligned on
  common dates (all coins cover the full window).
- Prices: Gate spot + Gate futures candles (same venue, no mismatch).
  Last candle (2026-11-27) is a partial day (fetched ~20:15 UTC); flagged.
"""
import json, os, math
from datetime import datetime, timezone
from collections import defaultdict

D = os.path.expanduser("~/workspace/gate-scanner/research/phase8-funding")
COINS = ["BTC_USDT","ETH_USDT","BNB_USDT","PEPE_USDT","SOL_USDT","LINK_USDT",
         "TAO_USDT","RENDER_USDT","FET_USDT","AXS_USDT","SAND_USDT","IMX_USDT",
         "ARB_USDT","OP_USDT","STRK_USDT","PENDLE_USDT","QNT_USDT","POLYX_USDT",
         "FIL_USDT","AR_USDT","THETA_USDT","UNI_USDT","AAVE_USDT","INJ_USDT"]
RT_COST = 0.0038   # 0.38% round trip, base case (spot taker 0.10%)
RT_MID = 0.0058    # 0.58% round trip, stale-0.20%-spot-fee sensitivity
RT_STRESS = 0.0100 # 1.00% round trip, wide-spread stress
FLOOR = 1780272000 # 2026-06-01 00:00 UTC

def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")

def max_dd(series):
    """series: list of floats. Returns (max_dd_pp, peak_idx, trough_idx) as positive % fall."""
    peak = series[0]; mdd = 0.0; pi = ti = 0
    for i, v in enumerate(series):
        if v > peak: peak = v; pi = i
        dd = peak - v
        if dd > mdd: mdd = dd; ti = i
    return mdd, pi, ti

def load_coin(c):
    fund = json.load(open(f"{D}/worker-basis-funding_{c}.json"))
    spot = json.load(open(f"{D}/spot_{c}.json"))      # [t, quote_vol, close, high, low, open, ...]
    fut = json.load(open(f"{D}/fut_{c}.json"))        # {t,o,h,l,c,v,...}
    s_close = {int(x[0]): float(x[2]) for x in spot}
    f_close = {int(x["t"]): float(x["c"]) for x in fut}
    return fund, s_close, f_close

results = {}
pooled_mtm = defaultdict(list)   # date -> list of mtm values
pooled_eq = defaultdict(list)    # date -> list of equity values

for c in COINS:
    fund, s_close, f_close = load_coin(c)
    # entry reference: 2026-05-31 closes (last close before window start)
    entry_day = 1780185600  # 2026-05-31 00:00 UTC
    S0 = s_close.get(entry_day); F0 = f_close.get(entry_day)
    assert S0 and F0, f"{c} missing 2026-05-31 close"
    first_t, last_t = fund[0]["t"], fund[-1]["t"]
    days = (last_t - FLOOR) / 86400.0
    # gross funding: sum r_i * F(day_i)/F0 ; settlement day = UTC date of t
    gross = 0.0
    fund_by_day = defaultdict(float)
    for x in fund:
        d = day(x["t"])
        fpx = f_close.get(int(datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()))
        if fpx is None:
            # settlement on last partial day: use latest available close
            fpx = f_close[max(f_close)]
        contrib = x["r"] * fpx / F0
        gross += contrib
        fund_by_day[d] += contrib
    n = len(fund)
    pos = sum(1 for x in fund if x["r"] > 0)
    mean_r = sum(x["r"] for x in fund) / n
    net = gross - RT_COST
    net_mid = gross - RT_MID
    net_stress = gross - RT_STRESS
    ann = lambda v: v * 365.0 / days
    # daily MTM series Jun 1 .. Nov 27 (dates with both closes)
    dates = sorted(set(day(t) for t in s_close) & set(day(t) for t in f_close))
    dates = [d for d in dates if d >= "2026-06-01"]
    mtm, eq = [], []
    cum_fund = 0.0
    basis = []
    for d in dates:
        ts = int(datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
        S, F = s_close[ts], f_close[ts]
        m = (S - S0) / S0 - (F - F0) / F0
        mtm.append(m)
        cum_fund += fund_by_day.get(d, 0.0)
        eq.append(m + cum_fund)
        basis.append((S - F) / F)
        pooled_mtm[d].append(m)
        pooled_eq[d].append(m + cum_fund)
    # MTM series must start at entry: prepend 0 at 2026-05-31
    mtm_full = [0.0] + mtm
    eq_full = [0.0] + eq
    mdd, pi, ti = max_dd(mtm_full)
    mdd_eq, pie, tie = max_dd(eq_full)
    dchg = [b - a for a, b in zip(mtm_full, mtm_full[1:])]
    worst_day = min(dchg)
    worst_day_date = dates[dchg.index(worst_day)] if dchg else None
    results[c] = {
        "interval_h": 8 if n == 540 else 4, "n_settlements": n, "days": round(days, 2),
        "gross_pct": gross * 100, "cost_pct": RT_COST * 100, "net_pct": net * 100,
        "gross_ann_pct": ann(gross) * 100, "net_ann_pct": ann(net) * 100,
        "net_ann_mid_pct": ann(net_mid) * 100,
        "net_ann_stress_pct": ann(net_stress) * 100,
        "mean_rate_pct": mean_r * 100, "pos_share_pct": pos / n * 100,
        "max_rate_pct": max(x["r"] for x in fund) * 100,
        "min_rate_pct": min(x["r"] for x in fund) * 100,
        "basis_mean_bps": sum(basis) / len(basis) * 1e4,
        "basis_std_bps": (sum((b - sum(basis)/len(basis)) ** 2 for b in basis) / len(basis)) ** 0.5 * 1e4,
        "basis_min_bps": min(basis) * 1e4, "basis_max_bps": max(basis) * 1e4,
        "basis_end_bps": basis[-1] * 1e4,
        "mtm_end_pct": mtm[-1] * 100,
        "mtm_max_dd_pct": mdd * 100, "mtm_worst_day_pct": worst_day * 100,
        "mtm_worst_day_date": worst_day_date,
        "eq_max_dd_pct": mdd_eq * 100, "eq_end_pct": eq[-1] * 100,
        "mtm_range_pct": (max(mtm_full) - min(mtm_full)) * 100,
    }

# pooled (equal weight, common dates)
common_dates = sorted(d for d, v in pooled_mtm.items() if len(v) == len(COINS))
p_mtm = [0.0] + [sum(pooled_mtm[d]) / len(COINS) for d in common_dates]
p_eq = [0.0] + [sum(pooled_eq[d]) / len(COINS) for d in common_dates]
p_mdd, _, _ = max_dd(p_mtm)
p_mdd_eq, _, _ = max_dd(p_eq)
p_dchg = [b - a for a, b in zip(p_mtm, p_mtm[1:])]
p_worst = min(p_dchg)
p_worst_date = common_dates[p_dchg.index(p_worst)]
pool_gross = sum(r["gross_pct"] for r in results.values()) / len(results)
pool_net = sum(r["net_pct"] for r in results.values()) / len(results)
pool_days = sum(r["days"] for r in results.values()) / len(results)
pool = {"gross_pct": pool_gross, "net_pct": pool_net,
        "gross_ann_pct": pool_gross * 365 / pool_days,
        "net_ann_pct": pool_net * 365 / pool_days,
        "net_ann_mid_pct": sum(r["net_ann_mid_pct"] for r in results.values()) / len(results),
        "net_ann_stress_pct": sum(r["net_ann_stress_pct"] for r in results.values()) / len(results),
        "mtm_end_pct": p_mtm[-1] * 100, "mtm_max_dd_pct": p_mdd * 100,
        "mtm_worst_day_pct": p_worst * 100, "mtm_worst_day_date": p_worst_date,
        "eq_max_dd_pct": p_mdd_eq * 100, "eq_end_pct": p_eq[-1] * 100,
        "n_common_dates": len(common_dates)}

with open(f"{D}/worker-basis-results.json", "w") as f:
    json.dump({"per_coin": results, "pooled": pool, "common_dates": common_dates,
               "pooled_mtm_daily": [round(x * 100, 4) for x in p_mtm],
               "pooled_eq_daily": [round(x * 100, 4) for x in p_eq]}, f, indent=2)

print(f"{'coin':<12} {'gross%':>7} {'net%':>7} {'netAnn%':>8} {'mtmDD%':>7} {'eqDD%':>7} {'worstDay%':>9}")
for c in COINS:
    r = results[c]
    print(f"{c:<12} {r['gross_pct']:>7.2f} {r['net_pct']:>7.2f} {r['net_ann_pct']:>8.2f} {r['mtm_max_dd_pct']:>7.2f} {r['eq_max_dd_pct']:>7.2f} {r['mtm_worst_day_pct']:>9.2f}")
print()
print("POOLED:", {k: round(v, 3) if isinstance(v, float) else v for k, v in pool.items()})
