#!/usr/bin/env python3
"""Writer stage for the v2.1 dual-yearly fix.

Reads retest_v2p1_counts.pkl + the v2 result files. WITHOUT is copied
from v2 (never recomputed at face value — the counts pickle already
verified WITHOUT recomputation matches v2 exactly).

Outputs:
  results_v2p1_{tf}.json      (13 patterns; without/full/gates, fractions)
  results_v2p1_pooled.json    (13 patterns; pooled + per_tf, fractions)
  results_v2_variants.json    (APPENDED: 9 new arms; existing v2 arms untouched)
  v2-chapter-tables-v2.json   (OVERWRITTEN in place: only the 13 patterns'
                               WITH-full cells; all other cells verified
                               byte-identical afterwards by the checker)
  retest_v2p1_stats.json      (per-pattern old-vs-new pooled numbers for the
                               summary section)
"""
import json, os, pickle, copy

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
RETEST21 = ["A01", "A04", "A16", "B02", "B10", "B13", "B21",
            "C17", "C18", "C25", "C28", "C33", "C34"]
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
OLD = {tf: json.load(open(os.path.join(HERE, f"results_v2_{tf}.json"))) for tf in TFS}
V2_POOLED = json.load(open(os.path.join(HERE, "results_v2_pooled.json")))
V1_TABLES = json.load(open(os.path.join(HERE, "v2-chapter-tables-v2.json")))
with open(os.path.join(HERE, "retest_v2p1_counts.pkl"), "rb") as f:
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

direction_of_pool = "up"

def pooled_arm(per_tf_arms, scope):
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

def direction(pid):
    return CHECKLIST[pid]["direction"]

# ---------------------------------------------------------------- per-TF v2.1 files
per_tf = {}  # (tf, scope, pid, arm) -> arm dict (for pooling)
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
           "notes": ("v2.1 WITH numbers for the 13 dual-yearly-fix patterns "
                     "(contract v2.1: yearly-low/yearly-high OR-group or variant "
                     "split — see v2-dual-yearly-fix.md). WITHOUT copied from the "
                     "v2 result files. All rates are fractions (0-1).")}
    for pid in RETEST21:
        e = OLD[tf]["patterns"][pid]
        d = direction(pid)
        entry = {"name": e["name"], "class": e["class"], "direction": d,
                 "neut": e.get("neut", d == "none"),
                 "has_textbook_checklist": CHECKLIST[pid]["has_textbook_checklist"]}
        for scope in ("global", "btc"):
            bu, bd, _ = BASE[(tf, scope)]
            arms = {"without": copy.deepcopy(e[scope]["without"])}
            for arm in ("full", "gates"):
                arms[arm] = arm_from_counts(MAIN[(tf, scope, pid, arm)], d, bu, bd)
            entry[scope] = arms
            for arm in ("without", "full", "gates"):
                per_tf[(tf, scope, pid, arm)] = arms[arm]
        out["patterns"][pid] = entry
    json.dump(out, open(os.path.join(HERE, f"results_v2p1_{tf}.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote", f"results_v2p1_{tf}.json")

# ---------------------------------------------------------------- pooled v2.1 file
pooled = {"patterns": {},
          "base_rates_pooled": V2_POOLED["base_rates_pooled"],
          "notes": ("v2.1 pooled WITH for the 13 dual-yearly-fix patterns; WITHOUT "
                    "copied verbatim from results_v2_pooled.json (identical to v1). "
                    "Pooled win = sum pos / sum(n-ties) over the 6 TFs; pooled base = "
                    "sum_TF(base_TF * n_4bar_TF)/sum_TF(n_4bar_TF). NEUT pooled "
                    "up/down = sum_TF(rate_TF * (n_TF-ties_TF))/sum_TF(n_TF-ties_TF). "
                    "All rates are fractions (0-1). Pooled double-counting "
                    "caveat: one market move is counted at up to 6 resolutions; "
                    "pooled numbers are a summary, not independent evidence.")}
for pid in RETEST21:
    d = direction(pid)
    direction_of_pool = d
    entry = {"name": OLD["15m"]["patterns"][pid]["name"],
             "class": OLD["15m"]["patterns"][pid]["class"],
             "direction": d, "neut": d == "none",
             "has_textbook_checklist": CHECKLIST[pid]["has_textbook_checklist"],
             "pooled": {}, "per_tf": {}}
    for scope in ("global", "btc"):
        entry["per_tf"][scope] = {tf: {arm: per_tf[(tf, scope, pid, arm)]
                                       for arm in ("without", "full", "gates")}
                                  for tf in TFS}
        pooled_arms = {"without": copy.deepcopy(V2_POOLED["patterns"][pid]["pooled"][scope]["without"])}
        for arm in ("full", "gates"):
            pooled_arms[arm] = pooled_arm([per_tf[(tf, scope, pid, arm)] for tf in TFS], scope)
        entry["pooled"][scope] = pooled_arms
    pooled["patterns"][pid] = entry
json.dump(pooled, open(os.path.join(HERE, "results_v2p1_pooled.json"), "w"), indent=1, ensure_ascii=False)
print("wrote results_v2p1_pooled.json")

# ---------------------------------------------------------------- variants append (never overwrite existing arms)
VAR_DEFS21 = {
 "B02": {"name": "Hammer", "topic": "Hammer near the yearly high: bullish reversal or bearish reversal? (v2.1 dual-yearly fix)",
         "arms": {"bearish_hammer_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: a hammer at the yearly high reverses the uptrend down).", "down")}},
 "B10": {"name": "Three Inside Up", "topic": "Three Inside Up near the yearly high: bullish reversal or bearish reversal? (v2.1 dual-yearly fix)",
         "arms": {"bearish_three_inside_up_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading).", "down")}},
 "B13": {"name": "Tweezer Bottom", "topic": "Tweezer Bottom near the yearly high: bullish reversal or bearish reversal? (v2.1 dual-yearly fix)",
         "arms": {"bearish_tweezer_bottom_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading). NOTE: the v2 definition/tall-selection arms stay as run on the collapsed v2 WITH (n = 3 / 1); this arm is on the fixed v2.1 base.", "down")}},
 "B21": {"name": "Meeting Lines", "topic": "Meeting Lines near the yearly high in a bull market: bullish reversal or bearish reversal? (v2.1 dual-yearly fix; wording ambiguous — variant is the conservative treatment)",
         "arms": {"bearish_meeting_lines_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range AND the bull-market leg (C[i-1] > C[i-51]); enter short (the reversal reading). If this arm goes UP more than down, the retrace-up (OR) reading was right.", "down")}},
 "C33": {"name": "White Hammer", "topic": "White Hammer near the yearly high: bullish reversal or bearish reversal? (v2.1 dual-yearly fix)",
         "arms": {"bearish_white_hammer_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading).", "down")}},
 "C34": {"name": "Black Hammer", "topic": "Black Hammer near the yearly high: bullish reversal or bearish reversal? (v2.1 dual-yearly fix)",
         "arms": {"bearish_black_hammer_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading).", "down")}},
 "A16": {"name": "Deliberation (Stalled)", "topic": "Deliberation near the yearly high: bearish reversal or continuation up? (v2.1 dual-yearly fix)",
         "arms": {"bullish_deliberation_at_high": ("WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter long (the continuation reading: the prior uptrend continues up).", "up")}},
 "A01": {"name": "Doji (standard)", "topic": "Southern doji: yearly-low arm vs yearly-high arm (v2.1 dual-yearly fix; NEUT — separate regime arms, P(up)/P(down) each)",
         "arms": {
          "yearly_low_arm": ("WITH conditions except both yearly factors, plus pattern low in the lowest third of the prior 365-day range; report P(up)/P(down).", "none"),
          "yearly_high_arm": ("WITH conditions except both yearly factors, plus pattern high in the highest third of the prior 365-day range; report P(up)/P(down).", "none")}},
}
var_path = os.path.join(HERE, "results_v2_variants.json")
var_out = json.load(open(var_path))
n_before = sum(len(v["arms"]) for v in var_out["variants"].values())
for pid, vdef in VAR_DEFS21.items():
    if pid not in var_out["variants"]:
        var_out["variants"][pid] = {"name": vdef["name"],
            "class": OLD["15m"]["patterns"][pid]["class"],
            "direction": direction(pid), "topic": vdef["topic"], "arms": {}}
    else:
        # keep existing topic; append a v2.1 note to it once
        if "v2.1" not in var_out["variants"][pid]["topic"]:
            var_out["variants"][pid]["topic"] += " [v2.1 dual-yearly-fix arms appended; v2 arms kept as run.]"
    for arm, (definition, adir) in vdef["arms"].items():
        assert arm not in var_out["variants"][pid]["arms"], (pid, arm, "arm already exists — refusing to overwrite")
        assert VAR_DIR[(pid, arm)] == adir, (pid, arm)
        aentry = {"definition": definition, "direction": adir, "pooled": {}, "per_tf": {}}
        for scope in ("global", "btc"):
            per_tf_v = {}
            for tf in TFS:
                bu, bd, _ = BASE[(tf, scope)]
                per_tf_v[tf] = arm_from_counts(VAR[(tf, scope, pid, arm)], adir, bu, bd)
            direction_of_pool = adir
            aentry["per_tf"][scope] = per_tf_v
            aentry["pooled"][scope] = pooled_arm([per_tf_v[tf] for tf in TFS], scope)
        var_out["variants"][pid]["arms"][arm] = aentry
n_after = sum(len(v["arms"]) for v in var_out["variants"].values())
json.dump(var_out, open(var_path, "w"), indent=1, ensure_ascii=False)
print(f"appended {n_after - n_before} v2.1 variant arms to results_v2_variants.json ({n_before} -> {n_after} arms)")

# ---------------------------------------------------------------- chapter tables v2.1 (overwrite only the 13 patterns' full cells)
tables2 = copy.deepcopy(V1_TABLES)
changed = []
for pid in RETEST21:
    d = direction(pid)
    cells = tables2["patterns"][pid]["cells"]
    pf = pooled["patterns"][pid]["pooled"]["global"]["full"]
    cell = cells["II_pooled_global_full"]
    if d == "none":
        v1v, v2v = cell["up_pct"], pf["up"] * 100 if pf["up"] is not None else None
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
    changed.append((pid, "II_pooled_global_full", v1v, v2v))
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
            changed.append((pid, key, v1v2, v2v2))
json.dump(tables2, open(os.path.join(HERE, "v2-chapter-tables-v2.json"), "w"), indent=1, ensure_ascii=False)
print(f"updated v2-chapter-tables-v2.json: {len(changed)} full cells overwritten (13 patterns x 13)")

# ---------------------------------------------------------------- stats for the summary section
rows = []
for pid in RETEST21:
    d = direction(pid)
    v2 = V2_POOLED["patterns"][pid]["pooled"]["global"]["full"]
    n21 = pooled["patterns"][pid]["pooled"]["global"]["full"]
    wo = pooled["patterns"][pid]["pooled"]["global"]["without"]
    v2b = V2_POOLED["patterns"][pid]["pooled"]["btc"]["full"]
    n21b = pooled["patterns"][pid]["pooled"]["btc"]["full"]
    rows.append({"pid": pid, "name": pooled["patterns"][pid]["name"], "direction": d,
                 "v2_win": v2["win"], "v21_win": n21["win"],
                 "v2_n": v2["n_minus_ties"], "v21_n": n21["n_minus_ties"],
                 "v2_n_occ": v2["n_occ"], "v21_n_occ": n21["n_occ"],
                 "v2_up": v2["up"], "v21_up": n21["up"], "v21_down": n21["down"],
                 "without_win": wo["win"], "without_n": wo["n_minus_ties"],
                 "without_up": wo["up"], "without_down": wo["down"],
                 "base": n21["base"],
                 "btc_v2_win": v2b["win"], "btc_v21_win": n21b["win"],
                 "btc_v2_n": v2b["n_minus_ties"], "btc_v21_n": n21b["n_minus_ties"],
                 "btc_v21_n_occ": n21b["n_occ"],
                 "per_tf": {tf: {"v21_win": pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]["win"],
                             "v21_n": pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]["n_minus_ties"],
                             "v21_n_occ": pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]["n_occ"],
                             "v21_up": pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]["up"],
                             "v21_down": pooled["patterns"][pid]["per_tf"]["global"][tf]["full"]["down"],
                             "btc_v21_win": pooled["patterns"][pid]["per_tf"]["btc"][tf]["full"]["win"],
                             "btc_v21_n": pooled["patterns"][pid]["per_tf"]["btc"][tf]["full"]["n_minus_ties"],
                             "btc_v21_n_occ": pooled["patterns"][pid]["per_tf"]["btc"][tf]["full"]["n_occ"]}
                            for tf in TFS}})
vstats = {}
for pid, vdef in VAR_DEFS21.items():
    for arm, aentry in var_out["variants"][pid]["arms"].items():
        if arm not in {a for v in VAR_DEFS21.values() for a in v["arms"]}:
            continue
        p = aentry["pooled"]["global"]
        vstats[f"{pid}:{arm}"] = {"direction": aentry["direction"],
            "win": p["win"], "base": p["base"], "up": p["up"], "down": p["down"],
            "n": p["n_minus_ties"], "n_occ": p["n_occ"],
            "btc_win": aentry["pooled"]["btc"]["win"],
            "btc_n": aentry["pooled"]["btc"]["n_minus_ties"],
            "btc_n_occ": aentry["pooled"]["btc"]["n_occ"],
            "per_tf": {tf: {"win": aentry["per_tf"]["global"][tf]["win"],
                            "base": aentry["per_tf"]["global"][tf]["base"],
                            "up": aentry["per_tf"]["global"][tf]["up"],
                            "down": aentry["per_tf"]["global"][tf]["down"],
                            "n": aentry["per_tf"]["global"][tf]["n_minus_ties"],
                            "n_occ": aentry["per_tf"]["global"][tf]["n_occ"]}
                       for tf in TFS}}
json.dump({"changed_cells": changed, "rows": rows, "variants": vstats},
          open(os.path.join(HERE, "retest_v2p1_stats.json"), "w"), indent=1, ensure_ascii=False)
print("wrote retest_v2p1_stats.json")
