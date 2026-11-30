#!/usr/bin/env python3
"""Live historical setups: re-simulate the 18 cross-book unique
actionable setups (Track A) with the same variant ladders as exit_sim.

Data: Binance-vision spot 1h, monthly zips + Nov-2026 daily zips from
exit-fixes/live_data/<COIN>/ (downloaded 2026-11-27). Coins without
Binance spot (INTC/SKHYNIX/SNDK/SOXL/XAG — Gate tokenised stocks /
commodities) cannot be simulated and are excluded with a note.
Setups whose 24h forward window runs past now (Nov 27 ~09:30 UTC)
are excluded as incomplete (SOL-binance, XRP-binance Nov 26, PYTH).

Entry: recorded setup price at entered_utc (else scan_utc); forward
window = the 24 1h candles after the candle containing the entry
time — same convention as replay.evaluate (idx+1..idx+24, SL first
within a candle, TP1 40% / TP2 35% / TP3-or-time-stop 25%).
W80 distances: per-coin 80%-survival from the test-4 method computed
on the same downloaded data (see live_survival80.json); HYPE's is
short-history (Binance spot HYPE only since Sep 2026) and flagged.
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exit_sim import evaluate_np, levels, summarise, FEE_PCT
from load_data import load_coin_np
from survival80 import adverse_excursions

LIVE = os.path.join(HERE, "live_data")
D80_BASE = {"BTC": 2.78, "ETH": 4.25, "BNB": 3.08,
            "PEPE": 7.17, "SOL": 4.64, "LINK": 5.56}


def load_live_coin(coin):
    """Monthly + daily Nov zips under live_data/<COIN>/ -> arrays."""
    import glob
    import io
    import zipfile
    rows = {}
    paths = sorted(glob.glob(os.path.join(LIVE, coin, "*.zip")))
    paths += sorted(glob.glob(os.path.join(LIVE, coin, "daily", "*.zip")))
    for zpath in paths:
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
                    rows[t] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]))
    ts = sorted(rows)
    t = np.array(ts, dtype=np.int64)
    arr = np.array([rows[x] for x in ts], dtype=np.float32)
    return t, arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3]


def main():
    setups = json.load(open(os.path.join(HERE, "live_setups.json")))
    cross = setups["setups_cross_book"]
    print(f"Cross-book unique setups: {len(cross)}")
    coins_needed = sorted({s["coin"] for s in cross})
    print("Coins:", coins_needed)

    data = {}
    for coin in coins_needed:
        if coin in ("INTC", "SKHYNIX", "SNDK", "SOXL", "XAG"):
            print(f"  {coin}: NO Binance spot data (Gate tokenised "
                  f"stock/commodity) — excluded")
            continue
        t, o, h, l, c = load_live_coin(coin)
        data[coin] = (t, h, l, c)
        print(f"  {coin}: {len(c)} bars, "
              f"{datetime.fromtimestamp(t[0]/1000, timezone.utc):%Y-%m-%d} -> "
              f"{datetime.fromtimestamp(t[-1]/1000, timezone.utc):%Y-%m-%d %H:%M} UTC",
              flush=True)
    # overlap sanity: ETH/SOL downloaded closes vs local archive
    for coin in ("ETH", "SOL"):
        t0, o0, h0, l0, c0 = load_coin_np(coin)
        t1, h1, l1, c1 = data[coin][0], data[coin][1], data[coin][2], data[coin][3]
        common = np.intersect1d(t0, t1)
        i0 = np.searchsorted(t0, common)
        i1 = np.searchsorted(t1, common)
        d = np.abs(c0[i0] - c1[i1]).max()
        print(f"  overlap check {coin}: {len(common)} shared bars, "
              f"max |close diff| = {d:.6f}")

    # ---- 80% survival distances on the downloaded data ----
    d80 = dict(D80_BASE)
    surv = {}
    for coin in ("ETH", "SOL", "XRP", "HYPE", "NEAR", "UNI", "INIT", "PYTH"):
        t, h, l, c = data[coin][0], data[coin][1], data[coin][2], data[coin][3]
        # adverse_excursions needs (t,o,h,l,c); o unused except shape
        idx, d, exc = adverse_excursions(t, None, h, l, c)
        sx = np.sort(exc)
        n = len(exc)
        surv[coin] = {"n_entries": int(n),
                      "dist_80pct_survival": round(float(sx[int(0.80 * n)]), 2),
                      "bars": int(len(c)),
                      "first_bar": datetime.fromtimestamp(t[0] / 1000, timezone.utc).isoformat(),
                      "last_bar": datetime.fromtimestamp(t[-1] / 1000, timezone.utc).isoformat()}
        d80[coin] = surv[coin]["dist_80pct_survival"]
        print(f"  80% dist {coin}: {d80[coin]:.2f}% (n={n} momentum entries, "
              f"{surv[coin]['first_bar'][:10]} -> {surv[coin]['last_bar'][:10]})",
              flush=True)
    with open(os.path.join(HERE, "live_survival80.json"), "w") as fh:
        json.dump(surv, fh, indent=1)

    # ---- simulate ----
    variants = {}

    def run_variant(name, R_fn, tp1_mult):
        rows = []
        for s in cross:
            coin = s["coin"]
            if coin not in data:
                continue
            t, h, l, c = data[coin]
            ts = datetime.fromisoformat(s["ts"]).timestamp()
            # candle containing the entry time
            idx = int(np.searchsorted(t, int(ts * 1000), side="right") - 1)
            if idx < 0 or idx + 24 >= len(c):
                s.setdefault("excluded", []).append(
                    f"{name}: forward window incomplete "
                    f"(idx {idx}, bars {len(c)})")
                continue
            R = R_fn(s)
            sl, tp1, tp2, tp3 = levels(s["price"], s["side"], R, tp1_mult,
                                      s["exp_move_pct"] or 0.0,
                                      s.get("tp3_source") or "tp2", s["tp3"])
            out = evaluate_np(s["price"], s["side"], sl, tp1, tp2, tp3,
                              h, l, c, idx)
            rows.append((out, R, s))
        variants[name] = rows
        return rows

    R0 = lambda s: s["sl_dist_pct"]
    run_variant("BASE", R0, 1.5)
    run_variant("W80", lambda s: d80[s["coin"]], 1.5)
    run_variant("W200", lambda s: 2.0, 1.5)
    run_variant("W250", lambda s: 2.5, 1.5)
    run_variant("T10", R0, 1.0)
    run_variant("C_W80_T10", lambda s: d80[s["coin"]], 1.0)
    run_variant("C_W200_T10", lambda s: 2.0, 1.0)
    run_variant("C_W250_T10", lambda s: 2.5, 1.0)

    # which setups were simulated / excluded
    simmed = [s for _, _, s in variants["BASE"]]
    print(f"\nSimulated (complete 24h window): {len(simmed)} setups")
    for s in cross:
        if s not in simmed:
            print(f"  EXCLUDED {s['coin']:8s} {s['side']:5s} "
                  f"{s['ts'][:16]}: {'; '.join(s.get('excluded', ['no data']))[:120]}")
    for s in simmed:
        print(f"  {s['coin']:8s} {s['side']:5s} {s['ts'][:16]} "
              f"conf {s['confidence']} R0 {s['sl_dist_pct']}%")

    print()
    summary = {}
    for name, rows in variants.items():
        s = summarise(name, [(o, R) for o, R, _ in rows])
        summary[name] = s
        print(f"{name}: n={s['n']} stop-survival {s['stop_survival_pct']}% | "
              f"TP1 {s['tp1_hit_pct']}% | TP2 {s['tp2_hit_pct']}% | "
              f"win net {s['win_pct_net']}% | mean PnL net "
              f"{s['mean_blended_pnl_pct_net']:+.3f}% | "
              f"ladder EV net {s['ladder_ev_R_net']:+.3f}R "
              f"(gross {s['ladder_ev_R_gross']:+.3f}R)")
    # per-setup BASE detail
    print("\nPer-setup BASE outcomes:")
    for o, R, s in variants["BASE"]:
        print(f"  {s['coin']:8s} {s['side']:5s} {s['ts'][:16]} "
              f"R0 {R:.2f}% -> {o['blended_pnl_pct']:+.2f}% gross "
              f"({o['blended_pnl_net_pct']:+.2f}% net) "
              f"first={o['first_event']} TP1={'Y' if o['tp1_hit'] else 'n'} "
              f"dir={'right' if o['direction_right'] else 'wrong'}")
    with open(os.path.join(HERE, "live_sim_results.json"), "w") as fh:
        json.dump({"summary": summary, "d80": d80,
                   "n_simulated": len(simmed),
                   "n_excluded": len(cross) - len(simmed),
                   "simulated": [{"coin": s["coin"], "side": s["side"],
                                  "ts": s["ts"], "confidence": s["confidence"],
                                  "sl_dist_pct": s["sl_dist_pct"]}
                                 for _, _, s in variants["BASE"]],
                   "outcomes": {name: [{"coin": s["coin"], "side": s["side"],
                                        "ts": s["ts"], "R_pct": round(R, 4),
                                        "outcome": o}
                                       for o, R, s in rows]
                              for name, rows in variants.items()}},
                  fh, indent=1)
    print("\nWrote live_sim_results.json + live_survival80.json")


if __name__ == "__main__":
    main()
