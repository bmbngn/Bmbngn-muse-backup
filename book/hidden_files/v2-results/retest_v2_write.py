#!/usr/bin/env python3
"""Writer stage for the v2 retest: builds all output files from
retest_v2_counts.pkl (raw counts) + the old result files (WITHOUT).

Outputs (all rates as fractions unless the file schema says percent):
  results_v2_{tf}.json, results_v2_pooled.json, results_v2_variants.json,
  v2-chapter-tables-v2.json, v2-retest-summary.md
"""
import json, os, pickle, copy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
RETEST = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09",
          "A10", "A11", "A12", "A15", "A16", "A17", "A18", "A21",
          "B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08", "B09",
          "B10", "B11", "B12", "B13", "B14", "B16", "B17", "B18", "B19",
          "B20", "B21",
          "C04", "C07", "C08", "C09", "C10", "C11", "C12", "C15", "C16",
          "C17", "C18", "C19", "C20", "C21", "C22", "C23", "C24", "C25",
          "C26", "C27", "C28", "C29", "C30", "C31", "C32", "C33", "C34",
          "C35", "C36", "C37", "C38", "C39", "C40", "S14", "S16"]
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD = {tf: json.load(open(os.path.join(HERE, f"results_{tf}.json"))) for tf in TFS}
V1_POOLED = json.load(open(os.path.join(HERE, "v2-pooled.json")))
V1_TABLES = json.load(open(os.path.join(HERE, "v2-chapter-tables.json")))
with open(os.path.join(HERE, "retest_v2_counts.pkl"), "rb") as f:
    PK = pickle.load(f)
MAIN, VAR, VAR_DIR = PK["MAIN"], PK["VAR"], PK["VAR_DIR"]

def frac(x):
    if x is None:
        return None
    return x / 100.0 if abs(x) > 1.5 else float(x)

BASE = {}
for tf in TFS:
    for scope in ("global", "btc"):
        br = OLD[tf]["base_rates"].get("BTC" if scope == "btc" else scope)
        if br is None:
            br = OLD[tf]["base_rates"][scope]
        up = frac(br["up_4bar"])
        dn = frac(br["down_4bar"]) if "down_4bar" in br else (1.0 - up if up is not None else None)
        BASE[(tf, scope)] = (up, dn, int(br["n_4bar"]))

def norm_arm(arm, direction, base_up, base_down):
    n_occ = int(arm["n_occ"]); n = int(arm["n"]); ties = int(arm["ties"])
    denom = n - ties
    up = arm.get("up_count"); dn = arm.get("down_count")
    pos = arm.get("pos")
    if up is None:
        up_pct = frac(arm.get("up_pct"))
        up = int(round(up_pct * denom)) if up_pct is not None else None
    if dn is None:
        dn = denom - up if up is not None else None
    if up is None and pos is not None and direction != "none":
        # 1d/3d directional arms carry pos but no up/down split
        up = pos if direction == "up" else denom - pos
        dn = denom - up
    if pos is None and direction in ("up", "down"):
        pos = up if direction == "up" else dn
    if direction == "up":
        win = (pos / denom) if denom else None; base = base_up
    elif direction == "down":
        win = (pos / denom) if denom else None; base = base_down
    else:
        win = None; base = None
    return {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
            "pos": pos, "win": win, "up_count": up, "down_count": dn,
            "up": (up / denom) if (up is not None and denom) else None,
            "down": (dn / denom) if (dn is not None and denom) else None,
            "base": base, "base_up": base_up, "base_down": base_down}

def arm_from_counts(cnt, direction, base_up, base_down):
    n_occ, n, ties, up, dn = (int(x) for x in cnt)
    denom = n - ties
    if direction == "up":
        pos = up; win = (up / denom) if denom else None; base = base_up
    elif direction == "down":
        pos = dn; win = (dn / denom) if denom else None; base = base_down
    else:
        pos = None; win = None; base = None
    return {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
            "pos": pos, "win": win, "up_count": up, "down_count": dn,
            "up": (up / denom) if denom else None,
            "down": (dn / denom) if denom else None,
            "base": base, "base_up": base_up, "base_down": base_down}

def direction(pid):
    return CHECKLIST[pid]["direction"]

def pooled_arm(per_tf_arms, scope):
    """Pool per-TF arms (fractions schema) the v2-pooled way."""
    n_occ = sum(a["n_occ"] for a in per_tf_arms)
    n = sum(a["n"] for a in per_tf_arms)
    ties = sum(a["ties"] for a in per_tf_arms)
    up = sum(a["up_count"] for a in per_tf_arms)
    dn = sum(a["down_count"] for a in per_tf_arms)
    denom = n - ties
    wsum = sum(BASE[(tf, scope)][2] for tf in TFS)
    bu = sum(BASE[(tf, scope)][0] * BASE[(tf, scope)][2] for tf in TFS) / wsum
    bd = sum(BASE[(tf, scope)][1] * BASE[(tf, scope)][2] for tf in TFS) / wsum
    d = direction_of_pool
    if d == "up":
        pos = up; win = (up / denom) if denom else None; base = bu
    elif d == "down":
        pos = dn; win = (dn / denom) if denom else None; base = bd
    else:
        pos = None; win = None; base = None
    return {"n_occ": n_occ, "n": n, "ties": ties, "n_minus_ties": denom,
            "pos": pos, "win": win, "up_count": up, "down_count": dn,
            "up": (up / denom) if denom else None,
            "down": (dn / denom) if denom else None,
            "base": base, "base_up": bu, "base_down": bd}

direction_of_pool = "up"  # set per pattern before pooling

# ---------------------------------------------------------------- per-TF results_v2 files
for tf in TFS:
    out = {"timeframe": tf, "coins": OLD[tf]["coins"],
           "coin_list": OLD[tf]["coin_list"],
           "bars_per_coin": OLD[tf].get("bars_per_coin"),
           "base_rates": {s: {"up_4bar": BASE[(tf, s)][0],
                              "down_4bar": BASE[(tf, s)][1],
                              "n_4bar": BASE[(tf, s)][2]}
                          for s in ("global", "btc")},
           "patterns": {},
           "total_bars": OLD[tf].get("total_bars"),
           "volume_ok_false": PK["VOL_FALSE"][tf],
           "notes": ("v2 WITH numbers for the 72 checklist-changed patterns "
                     "(contract v2, combined multi-source checklist). WITHOUT "
                     "copied from the v1 result files, recomputed from raw "
                     "counts. All rates are fractions (0-1).")}
    for pid in RETEST:
        e = OLD[tf]["patterns"][pid]
        d = direction(pid)
        entry = {"name": e["name"], "class": e["class"], "direction": d,
                 "neut": e.get("neut", d == "none"),
                 "has_textbook_checklist": CHECKLIST[pid]["has_textbook_checklist"]}
        for scope in ("global", "btc"):
            bu, bd, _ = BASE[(tf, scope)]
            arms = {"without": norm_arm(e[scope]["without"], d, bu, bd)}
            for arm in ("full", "gates"):
                arms[arm] = arm_from_counts(MAIN[(tf, scope, pid, arm)], d, bu, bd)
            entry[scope] = arms
        out["patterns"][pid] = entry
    json.dump(out, open(os.path.join(HERE, f"results_v2_{tf}.json"), "w"), indent=1)
    print("wrote", f"results_v2_{tf}.json")

# ---------------------------------------------------------------- pooled v2 file
pooled = {"patterns": {},
          "base_rates_pooled": V1_POOLED["base_rates_pooled"],
          "notes": ("v2 pooled WITH for the 72 checklist-changed patterns; "
                    "WITHOUT identical to v1 (same data, same shape). Pooled "
                    "win = sum pos / sum(n-ties) over the 6 TFs; pooled base = "
                    "sum_TF(base_TF * n_4bar_TF)/sum_TF(n_4bar_TF). NEUT pooled "
                    "up/down = sum_TF(rate_TF * (n_TF-ties_TF))/sum_TF(n_TF-ties_TF). "
                    "All rates are fractions (0-1). Pooled double-counting "
                    "caveat: one market move is counted at up to 6 resolutions; "
                    "pooled numbers are a summary, not independent evidence.")}
for pid in RETEST:
    d = direction(pid)
    direction_of_pool = d
    entry = {"name": OLD["15m"]["patterns"][pid]["name"],
             "class": OLD["15m"]["patterns"][pid]["class"],
             "direction": d, "neut": d == "none",
             "has_textbook_checklist": CHECKLIST[pid]["has_textbook_checklist"],
             "pooled": {}, "per_tf": {}}
    for scope in ("global", "btc"):
        bu, bd, _ = BASE[("15m", scope)]
        v1 = V1_POOLED["patterns"][pid]["pooled"][scope]
        per_tf = {}
        for tf in TFS:
            b2u, b2d, _ = BASE[(tf, scope)]
            per_tf[tf] = {arm: (norm_arm(OLD[tf]["patterns"][pid][scope]["without"], d, b2u, b2d)
                                if arm == "without" else
                                arm_from_counts(MAIN[(tf, scope, pid, arm)], d, b2u, b2d))
                          for arm in ("without", "full", "gates")}
        entry["per_tf"][scope] = per_tf
        pooled_arms = {}
        for arm in ("without", "full", "gates"):
            if arm == "without":
                _up_c = sum(per_tf[tf]["without"]["up_count"] for tf in TFS)
                _dn_c = sum(per_tf[tf]["without"]["down_count"] for tf in TFS)
                _den = v1["without"]["n_minus_ties"]
                _br = V1_POOLED["base_rates_pooled"][scope]
                pooled_arms[arm] = {"n_occ": v1["without"]["n_occ"], "n": v1["without"]["n"],
                    "ties": v1["without"]["ties"], "n_minus_ties": _den,
                    "pos": v1["without"]["pos"], "win": v1["without"]["win_pct"],
                    "up_count": _up_c, "down_count": _dn_c,
                    "up": (_up_c / _den) if _den else None,
                    "down": (_dn_c / _den) if _den else None,
                    "base": v1["without"]["base_pct"],
                    "base_up": _br["up_4bar"], "base_down": _br["down_4bar"]}
            else:
                pooled_arms[arm] = pooled_arm([per_tf[tf][arm] for tf in TFS], scope)
        entry["pooled"][scope] = pooled_arms
    pooled["patterns"][pid] = entry
json.dump(pooled, open(os.path.join(HERE, "results_v2_pooled.json"), "w"), indent=1)
print("wrote results_v2_pooled.json")

# ---------------------------------------------------------------- variants file
VAR_DEFS = {
 "B06": {"name": "Three White Soldiers", "topic": "Three White Soldiers: reversal or continuation (retrace)?",
         "arms": {
          "long_reversal": ("WITH-FULL-v2 as a bullish reversal (enter long on completion).", "up"),
          "short_retrace_swap": ("WITH with the L1 downtrend leg swapped for the retrace leg (50-bar primary trend DOWN + local 10-bar trend UP); enter short on completion. All other WITH conditions kept.", "down"),
          "short_retrace_pure": ("Sensitivity arm: shape only + the retrace leg (50-bar primary DOWN + local UP); enter short. No other WITH conditions.", "down")}},
 "B07": {"name": "Inverted Hammer", "topic": "Inverted Hammer near the yearly low: reversal or continuation?",
         "arms": {
          "yearlylow_reversal": ("WITH-FULL-v2 restricted to pattern lows in the lowest third of the prior 365-day range; enter long.", "up"),
          "yearlylow_continuation": ("Same occurrences as yearlylow_reversal; enter short (the continuation reading).", "down"),
          "retrace_reversal": ("WITH-FULL-v2 as a bullish reversal after a decline (current L1 downtrend); enter long. Reference arm for the retrace contradiction.", "up"),
          "retrace_variant": ("WITH with the L1 downtrend leg swapped for the retrace leg (50-bar primary UP + local 10-bar DOWN); enter long.", "up")}},
 "B12": {"name": "Bullish Kicker", "topic": "Kicker: prior trend required or not?",
         "arms": {
          "with_trend": ("WITH-FULL-v2 with the prior-downtrend gate (L1).", "up"),
          "no_trend": ("WITH with L1 dropped (no trend requirement); L2 + EMA50 kept.", "up")}},
 "B19": {"name": "Three-Line Strike (bullish)", "topic": "Three-Line Strike (bullish): which market regime?",
         "arms": {
          "uptrend": ("WITH-FULL-v2 with the uptrend gate (L1).", "up"),
          "bear_market": ("WITH with L1 replaced by the bear-market regime (50-bar trend DOWN) + a tall strike candle (completion candle LONG).", "up")}},
 "B20": {"name": "Ladder Bottom", "topic": "Ladder Bottom 4th candle: long upper shadow or any upper shadow?",
         "arms": {
          "long_shadow": ("WITH-FULL-v2 + 4th candle (i-1) upper shadow above the median upper shadow of the prior 20 bars. NOTE: no threshold for 'long' is stated in the sources, so the contract's own tall-shadow proxy (median of prior 20) is used; WITH-FULL-v2 itself does not enforce any shadow leg on i-1.", "up"),
          "any_shadow": ("WITH-FULL-v2 + 4th candle (i-1) upper shadow > 0.", "up")}},
 "B13": {"name": "Tweezer Bottom", "topic": "Tweezer Bottom: does candle size matter?",
         "arms": {
          "definition": ("WITH-FULL-v2; size is not part of the definition (no tall filter).", "up"),
          "tall_selection": ("WITH-FULL-v2 + both candles LONG (tall-candle selection). Definition vs performance selection — the two can coexist.", "up")}},
 "B16": {"name": "Mat Hold (bullish)", "topic": "Mat Hold day 3: strictly descending closes, or any colour?",
         "arms": {
          "strict_descending": ("WITH-FULL-v2 on the current strict shape (middle closes strictly descending, day 3 black).", "up"),
          "any_colour_day3": ("WITH conditions applied to the relaxed shape: day 3 (i-2) any colour — the black-day-3 leg and the strictly-descending-closes legs dropped; days 2 and 4 stay black.", "up")}},
 "A15": {"name": "Advance Block", "topic": "Advance Block: retrace in a downtrend, or reversal after an uptrend?",
         "arms": {
          "uptrend": ("WITH-FULL-v2 as a bearish reversal after an uptrend (current L1).", "down"),
          "retrace_variant": ("WITH with the L1 uptrend leg swapped for the retrace leg (50-bar primary DOWN + local 10-bar UP).", "down")}},
 "A18": {"name": "Stick Sandwich", "topic": "Stick Sandwich: retrace in an uptrend, or reversal after a downtrend?",
         "arms": {
          "downtrend": ("WITH-FULL-v2 as a bullish reversal after a downtrend (current L1).", "up"),
          "retrace_variant": ("WITH with the L1 downtrend leg swapped for the retrace leg (50-bar primary UP + local 10-bar DOWN).", "up")}},
 "C35": {"name": "White Inverted Hammer", "topic": "White Inverted Hammer near the yearly low: reversal or continuation? / retrace in an uptrend, or reversal after a decline?",
         "arms": {
          "yearlylow_reversal": ("WITH-FULL-v2 restricted to pattern lows in the lowest third of the prior 365-day range; enter long.", "up"),
          "yearlylow_continuation": ("Same occurrences as yearlylow_reversal; enter short (the continuation reading).", "down"),
          "retrace_reversal": ("WITH-FULL-v2 as a bullish reversal after a decline (current L1 downtrend); enter long. Reference arm for the retrace contradiction.", "up"),
          "retrace_variant": ("WITH with the L1 downtrend leg swapped for the retrace leg (50-bar primary UP + local 10-bar DOWN); enter long.", "up")}},
}
var_out = {"variants": {}, "not_run": {
    "B02": "No variant run: the contradiction is attribution-only (confirmation side re-attributed to common practice; L4 stays separate). The confirmation test itself already exists as the separate L4 test.",
    "A08": "No variant run: the main test already reports both breakout directions, so no separate variant is needed."}}
for pid, vdef in VAR_DEFS.items():
    d = direction(pid)
    entry = {"name": vdef["name"], "class": OLD["15m"]["patterns"][pid]["class"],
             "direction": d, "topic": vdef["topic"], "arms": {}}
    for arm, (definition, adir) in vdef["arms"].items():
        assert VAR_DIR[(pid, arm)] == adir, (pid, arm)
        aentry = {"definition": definition, "direction": adir,
                  "pooled": {}, "per_tf": {}}
        for scope in ("global", "btc"):
            per_tf = {}
            for tf in TFS:
                bu, bd, _ = BASE[(tf, scope)]
                per_tf[tf] = arm_from_counts(VAR[(tf, scope, pid, arm)], adir, bu, bd)
            direction_of_pool = adir
            aentry["per_tf"][scope] = per_tf
            aentry["pooled"][scope] = pooled_arm([per_tf[tf] for tf in TFS], scope)
        entry["arms"][arm] = aentry
    var_out["variants"][pid] = entry
json.dump(var_out, open(os.path.join(HERE, "results_v2_variants.json"), "w"), indent=1)
print("wrote results_v2_variants.json")

# ---------------------------------------------------------------- chapter tables v2
tables2 = copy.deepcopy(V1_TABLES)
changed_cells = []  # (pid, cell, v1 win/up %, v2 win/up %, delta pp)
for pid in RETEST:
    d = direction(pid)
    cells = tables2["patterns"][pid]["cells"]
    # pooled full
    pf = pooled["patterns"][pid]["pooled"]["global"]["full"]
    cell = cells["II_pooled_global_full"]
    if d == "none":
        v1v, v2v = cell["up_pct"], pf["up"] * 100
        cell.update({"up_pct": round(pf["up"] * 100, 2) if pf["up"] is not None else None,
                     "down_pct": round(pf["down"] * 100, 2) if pf["down"] is not None else None,
                     "base_up_pct": round(pf["base_up"] * 100, 2),
                     "base_down_pct": round(pf["base_down"] * 100, 2),
                     "n": pf["n_minus_ties"], "n_occ": pf["n_occ"]})
    else:
        v1v, v2v = cell["win_pct"], pf["win"] * 100 if pf["win"] is not None else None
        cell.update({"win_pct": round(pf["win"] * 100, 2) if pf["win"] is not None else None,
                     "base_pct": round(pf["base"] * 100, 2) if pf["base"] is not None else None,
                     "n": pf["n_minus_ties"], "n_occ": pf["n_occ"]})
    if v1v is not None and v2v is not None and abs(v2v - v1v) >= 2.0:
        changed_cells.append((pid, "II_pooled_global_full", v1v, v2v, v2v - v1v))
    # per-TF full cells
    for tf in TFS:
        for scope, sfx in (("global", "global"), ("btc", "btc")):
            key = f"{tf}_{sfx}_full"
            arm = pooled["patterns"][pid]["per_tf"][scope][tf]["full"]
            c = cells[key]
            bu, bd, _ = BASE[(tf, scope)]
            if d == "none":
                v1v2, v2v2 = c["up_pct"], arm["up"] * 100 if arm["up"] is not None else None
                c.update({"up_pct": round(arm["up"] * 100, 2) if arm["up"] is not None else None,
                          "down_pct": round(arm["down"] * 100, 2) if arm["down"] is not None else None,
                          "base_up_pct": round(bu * 100, 2), "base_down_pct": round(bd * 100, 2),
                          "n": arm["n_minus_ties"], "n_occ": arm["n_occ"]})
            else:
                v1v2, v2v2 = c["win_pct"], arm["win"] * 100 if arm["win"] is not None else None
                c.update({"win_pct": round(arm["win"] * 100, 2) if arm["win"] is not None else None,
                          "base_pct": round(arm["base"] * 100, 2) if arm["base"] is not None else None,
                          "n": arm["n_minus_ties"], "n_occ": arm["n_occ"]})
            if v1v2 is not None and v2v2 is not None and abs(v2v2 - v1v2) >= 2.0:
                changed_cells.append((pid, key, v1v2, v2v2, v2v2 - v1v2))
json.dump(tables2, open(os.path.join(HERE, "v2-chapter-tables-v2.json"), "w"), indent=1)
print("wrote v2-chapter-tables-v2.json; cells changed by >=2pp:", len(changed_cells))
json.dump({"changed_cells": changed_cells},
          open(os.path.join(HERE, "retest_v2_changed_cells.json"), "w"), indent=1)

# ---------------------------------------------------------------- summary stats (saved for the md writer)
stats = {"changed_cells": changed_cells}
rows = []
for pid in RETEST:
    d = direction(pid)
    v1 = V1_POOLED["patterns"][pid]["pooled"]["global"]["full"]
    v2 = pooled["patterns"][pid]["pooled"]["global"]["full"]
    v1b = V1_POOLED["patterns"][pid]["pooled"]["btc"]["full"]
    v2b = pooled["patterns"][pid]["pooled"]["btc"]["full"]
    rows.append({"pid": pid, "name": pooled["patterns"][pid]["name"], "direction": d,
                 "v1_win": v1["win_pct"], "v2_win": v2["win"],
                 "v1_n": v1["n_minus_ties"], "v2_n": v2["n_minus_ties"],
                 "v2_n_occ": v2["n_occ"], "v1_n_occ": v1["n_occ"],
                 "v2_base": v2["base"], "v1_base": v1["base_pct"],
                 "v2_up": v2["up"], "v2_down": v2["down"],
                 "v1_up": v1["up_pct"], "v1_down": v1["down_pct"],
                 "btc_v1_win": v1b["win_pct"], "btc_v2_win": v2b["win"],
                 "btc_v1_n": v1b["n_minus_ties"], "btc_v2_n": v2b["n_minus_ties"],
                 "btc_v2_n_occ": v2b["n_occ"],
                 "without_n_occ": pooled["patterns"][pid]["pooled"]["global"]["without"]["n_occ"]})
    # per-TF deltas (global full)
    tf_rows = {}
    for tf in TFS:
        o1 = OLD[tf]["patterns"][pid]["global"]["full"]
        d1 = direction(pid)
        bu, bd, _ = BASE[(tf, "global")]
        v1a = norm_arm(o1, d1, bu, bd)
        v2a = pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]
        tf_rows[tf] = {"v1_win": v1a["win"], "v2_win": v2a["win"],
                       "v1_n": v1a["n_minus_ties"], "v2_n": v2a["n_minus_ties"],
                       "v1_up": v1a["up"], "v2_up": v2a["up"]}
    rows[-1]["per_tf"] = tf_rows
stats["rows"] = rows
# variant pooled numbers for the summary
vstats = {}
for pid, vdef in VAR_DEFS.items():
    for arm, aentry in var_out["variants"][pid]["arms"].items():
        p = aentry["pooled"]["global"]
        vstats[f"{pid}:{arm}"] = {"direction": aentry["direction"],
            "win": p["win"], "base": p["base"], "up": p["up"], "down": p["down"],
            "n": p["n_minus_ties"], "n_occ": p["n_occ"],
            "per_tf": {tf: {"win": aentry["per_tf"]["global"][tf]["win"],
                            "base": aentry["per_tf"]["global"][tf]["base"],
                            "n": aentry["per_tf"]["global"][tf]["n_minus_ties"],
                            "n_occ": aentry["per_tf"]["global"][tf]["n_occ"]}
                       for tf in TFS}}
stats["variants"] = vstats
json.dump(stats, open(os.path.join(HERE, "retest_v2_stats.json"), "w"), indent=1)
print("wrote retest_v2_stats.json")
