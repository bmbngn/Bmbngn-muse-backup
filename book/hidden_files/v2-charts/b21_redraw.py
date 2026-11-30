#!/usr/bin/env python3
"""B21 Job 1 completion: re-verify kept winners + all losers with the v2.1
mask, draw replacement winner charts for failed slots, and update
manifest-b.json (replaced_v2p1 notes, refreshed conditions_met/failed,
shortfalls). Reads selections from b21_search.json.
Run ONLY after b21_search2.py has finished."""
import sys, os, json, time
CHARTS = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
sys.path.insert(0, CHARTS)
import b21lib, draw_b

MAN_PATH = os.path.join(CHARTS, "manifest-b.json")
SEARCH = json.load(open(os.path.join(CHARTS, "b21_search.json")))
MAN = {e["id"]: e for e in json.load(open(MAN_PATH))}
ORIG = {e["id"]: e for e in json.load(open(os.path.join(CHARTS, "manifest-b.orig.json")))}

# verification outcome from the 2026-11-29 run (reconstructed record):
# slots that FAILED (need replacement) / KEPT (verified WITH-FULL v2.1).
FAILED = {
    "B01": ["winner1", "winner2"], "B02": ["winner2"], "B03": ["winner1", "winner2"],
    "B04": ["winner1", "winner2"], "B05": ["winner1", "winner2"], "B06": ["winner1", "winner2"],
    "B09": ["winner2"], "B10": ["winner1", "winner2"], "B11": ["winner1", "winner2"],
    "B13": ["winner2"], "B14": ["winner1", "winner2"], "B16": ["winner1", "winner2"],
    "B17": ["winner1", "winner2"], "B18": ["winner1", "winner2"], "B21": ["winner2"],
}
FAILED_CONDS = {  # v2.1 conditions failed at the original charted winner index
    "B01": {"winner1": ["B01-S4"], "winner2": ["B01-S3", "B01-S4"]},
    "B02": {"winner2": ["B02-S2"]},
    "B03": {"winner1": ["B03-S4"], "winner2": ["B03-S3", "B03-S4"]},
    "B04": {"winner1": ["B04-S4", "B04-S5"], "winner2": ["B04-S3", "B04-S4"]},
    "B05": {"winner1": ["B05-S4"], "winner2": ["B05-S3", "B05-S4"]},
    "B06": {"winner1": ["B06-S3"], "winner2": ["B06-S3"]},
    "B09": {"winner2": ["B09-S4"]},
    "B10": {"winner1": ["B10-S2", "B10-S4"], "winner2": ["B10-S2", "B10-S4"]},
    "B11": {"winner1": ["B11-S3"], "winner2": ["B11-S2", "B11-S3"]},
    "B13": {"winner2": ["B13-S2"]},
    "B14": {"winner1": ["B14-S5"], "winner2": ["B14-S7"]},
    "B16": {"winner1": ["B16-S5"], "winner2": ["B16-S5"]},
    "B17": {"winner1": ["B17-S3"], "winner2": ["B17-S3"]},
    "B18": {"winner1": ["B18-S4"], "winner2": ["B18-S2", "B18-S4"]},
    "B21": {"winner2": ["B21-S5"]},
}

def select(pid):
    """Pick replacements from SEARCH found lists: exclude kept winners,
    prefer different TFs, best score first. Returns {slot: found-entry}."""
    failed = FAILED[pid]
    kept = {(MAN[pid][s]["coin"], MAN[pid][s]["tf"]) for s in ("winner1", "winner2")
            if s not in failed}
    pool = [f for f in SEARCH[pid]["found"] + SEARCH[pid].get("found_ext", [])
            if (f["coin"], f["tf"]) not in kept]
    pool.sort(key=lambda f: f["score"])
    picks, used_tfs = {}, {tf for (_, tf) in kept}  # prefer TFs unlike kept winners
    for slot in failed:
        # prefer a TF not yet used by this pattern's winners
        rest = [f for f in pool if f["tf"] not in used_tfs]
        cand = (rest or pool)[0]
        picks[slot] = cand
        pool.remove(cand)
        used_tfs.add(cand["tf"])
    return picks

def main():
    log = open(os.path.join(CHARTS, "b21_redraw.log"), "w", buffering=1)
    def lg(*a):
        print(*a, file=log); print(*a, flush=True)
    for pid in [f"B{i:02d}" for i in range(1, 22)]:
        if pid == "B15":
            continue
        m = MAN[pid]
        # 1) re-verify kept winners + loser with the v2.1 mask
        for slot in ("winner1", "winner2"):
            if slot in FAILED.get(pid, []):
                continue
            e = m[slot]
            idx = b21lib.find_idx(e["coin"], e["tf"], e["date_utc"])
            v = b21lib.verify_index(pid, e["coin"], e["tf"], idx)
            assert v["ok"] and v["shape"] and v["with_full"] and v["ret4"] > 0, \
                f"{pid} {slot} kept winner no longer verifies: {v}"
            e["conditions_met"] = b21lib.conditions_met_list(pid)
            lg(f"{pid} {slot} KEPT verified: {e['coin']} {e['tf']} {e['date_utc']} ret4={v['ret4']*100:+.2f}%")
        e = m["loser"]
        idx = b21lib.find_idx(e["coin"], e["tf"], e["date_utc"])
        v = b21lib.verify_index(pid, e["coin"], e["tf"], idx)
        assert v["ok"] and v["shape"] and not v["with_full"] and v["ret4"] < 0 and v["failed"], \
            f"{pid} loser no longer verifies: shape={v.get('shape')} full={v.get('with_full')} ret4={v.get('ret4')}"
        e["conditions_failed"] = v["failed"]
        lg(f"{pid} loser KEPT verified: {e['coin']} {e['tf']} {e['date_utc']} ret4={v['ret4']*100:+.2f}% failed={v['failed']}")
        # 2) replacements
        if pid in ("B06", "B14", "B16"):
            # decided from full_occ in the thin scan — handled by THIN_DECISIONS
            for slot, dec in THIN_DECISIONS.get(pid, {}).items():
                apply_decision(pid, slot, dec, lg)
            json.dump([MAN[p] for p in sorted(MAN)], open(MAN_PATH, "w"), indent=1)
            continue
        picks = select(pid) if FAILED.get(pid) else {}
        for slot, f in picks.items():
            old = ORIG[pid][slot]
            v = b21lib.verify_index(pid, f["coin"], f["tf"], f["idx"])
            assert v["ok"] and v["shape"] and v["with_full"] and 0.015 <= v["ret4"] <= 0.045, \
                f"{pid} {slot} replacement fails verify: {f}"
            path = os.path.join(CHARTS, pid, f"{slot}.png")
            draw_b.draw_real(pid, f["coin"], f["tf"], v, "winner", path)
            m[slot] = {"file": f"v2-charts/{pid}/{slot}.png", "coin": f["coin"], "tf": f["tf"],
                       "date_utc": f["date_utc"], "outcome_4bar_pct": round(v["ret4"] * 100, 4),
                       "conditions_met": b21lib.conditions_met_list(pid),
                       "replaced_v2p1": (
                           f"v1 {old['coin']} {old['tf']} {old['date_utc']} failed v2.1 condition(s) "
                           f"{', '.join(FAILED_CONDS[pid][slot])} at that index — replaced by "
                           f"{f['coin']} {f['tf']} {f['date_utc']} (WITH-FULL v2.1, "
                           f"+{v['ret4']*100:.2f}% over 4 bars)")}
            lg(f"{pid} {slot} REPLACED: {old['coin']} {old['tf']} {old['date_utc']} -> "
               f"{f['coin']} {f['tf']} {f['date_utc']} ret4={v['ret4']*100:+.2f}%")
        # save incrementally so a later crash does not lose finished patterns
        json.dump([MAN[p] for p in sorted(MAN)], open(MAN_PATH, "w"), indent=1)
    json.dump([MAN[pid] for pid in sorted(MAN)], open(MAN_PATH, "w"), indent=1)
    lg("MANIFEST UPDATED + VALID JSON")

# Thin-pattern decisions, from the exhaustive thin scans (b21_search2.py):
# B06: 0 WITH-FULL occurrences among all 116 v1-win candidates — no readable
#   winner exists (pooled WITH n=4, 1 up; its move is outside 1.5-4.5%).
# B14: exactly 2 winning WITH occurrences exist; XNO +1.69% is readable,
#   SUPER +0.71% is not.
# B16: 0 WITH-FULL occurrences; pooled WITH n=1, 0 up — no winner exists.
THIN_DECISIONS = {
    "B06": {
        "winner1": ("shortfall", "the full v2.1 checklist leaves only 4 pooled WITH cases, of which 1 rose, and no occurrence among the 116 candidates has a readable 1.5–4.5% four-bar move"),
        "winner2": ("shortfall", "the full v2.1 checklist leaves only 4 pooled WITH cases, of which 1 rose, and no occurrence among the 116 candidates has a readable 1.5–4.5% four-bar move"),
    },
    "B14": {
        "winner1": ("replace", {"score": 0.01305084745762703, "tf": "15m", "coin": "XNO", "idx": 33512,
                                 "ret4_pct": 1.6949, "date_utc": "2025-02-13 02:00"}),
        "winner2": ("shortfall", "only two winning WITH occurrences exist in the data and only one (XNO, +1.69%) has a readable move; the other rose +0.71%"),
    },
    "B16": {
        "winner1": ("shortfall", "the full v2.1 checklist leaves a single pooled WITH case, which fell — no winning WITH occurrence exists"),
        "winner2": ("shortfall", "the full v2.1 checklist leaves a single pooled WITH case, which fell — no winning WITH occurrence exists"),
    },
}

def apply_decision(pid, slot, dec, lg):
    kind, val = dec
    m = MAN[pid]
    if kind == "shortfall":
        old = ORIG[pid][slot]
        m[slot] = None
        if m.get("shortfall") is None:
            m["shortfall"] = {}
        m["shortfall"][slot] = val
        lg(f"{pid} {slot} SHORTFALL: {val} (was {old['coin']} {old['tf']} {old['date_utc']})")
        return
    f = val
    old = ORIG[pid][slot]
    v = b21lib.verify_index(pid, f["coin"], f["tf"], f["idx"])
    assert v["ok"] and v["shape"] and v["with_full"] and v["ret4"] > 0, f"{pid} {slot} thin replacement fails verify"
    path = os.path.join(CHARTS, pid, f"{slot}.png")
    draw_b.draw_real(pid, f["coin"], f["tf"], v, "winner", path)
    m[slot] = {"file": f"v2-charts/{pid}/{slot}.png", "coin": f["coin"], "tf": f["tf"],
               "date_utc": f["date_utc"], "outcome_4bar_pct": round(v["ret4"] * 100, 4),
               "conditions_met": b21lib.conditions_met_list(pid),
               "replaced_v2p1": (
                   f"v1 {old['coin']} {old['tf']} {old['date_utc']} failed v2.1 condition(s) "
                   f"{', '.join(FAILED_CONDS[pid][slot])} at that index — replaced by "
                   f"{f['coin']} {f['tf']} {f['date_utc']} (WITH-FULL v2.1, "
                   f"+{v['ret4']*100:.2f}% over 4 bars)")}
    lg(f"{pid} {slot} REPLACED (thin): {old['coin']} {old['tf']} -> {f['coin']} {f['tf']} {f['date_utc']} ret4={v['ret4']*100:+.2f}%")

if __name__ == "__main__":
    main()
