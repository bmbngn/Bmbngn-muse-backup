#!/usr/bin/env python3
"""v2.1 contract fix — dual-yearly logic error (book v2).

Reads v2-conditions.json / v2-conditions-checklist.json (v2, backed up
to *-v2.json already), applies the Step-2 fix, writes v2.1 in place.

Classification (see v2-dual-yearly-fix.md for quotes + reasoning):
  OR (same direction — both tidbits predict the tested direction):
    A04, C17, C18, C25, C28
  VARIANT (yearly-high tidbit points opposite to the tested direction):
    B02, B10, B13, B21, C33, C34, A16
  NEUT arms (no direction to resolve by): A01
  C23: NOT fixed — single yearly condition only; n=0 has another cause.
"""
import json, os, copy

HIDDEN = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
CPATH = os.path.join(HIDDEN, "v2-conditions.json")
LPATH = os.path.join(HIDDEN, "v2-conditions-checklist.json")

OR = {  # pid -> (low_cond_id, high_cond_id, low_code, high_code)
    "A04": ("A04-C5", "A04-C6", "A04-S1", "A04-S2"),
    "C17": ("C17-C6", "C17-C7", "C17-S2", "C17-S3"),
    "C18": ("C18-C6", "C18-C8", "C18-S2", "C18-S4"),
    "C25": ("C25-C6", "C25-C8", "C25-S2", "C25-S4"),
    "C28": ("C28-C6", "C28-C7", "C28-S2", "C28-S3"),
}
VARIANT = {  # pid -> (kept_low_cond, moved_high_cond, kept_code, moved_code, arm, arm_dir)
    "B02": ("B02-C6", "B02-C7", "B02-S2", "B02-S3", "bearish_hammer_at_high", "down"),
    "B10": ("B10-C6", "B10-C7", "B10-S2", "B10-S3", "bearish_three_inside_up_at_high", "down"),
    "B13": ("B13-C6", "B13-C7", "B13-S2", "B13-S3", "bearish_tweezer_bottom_at_high", "down"),
    "B21": ("B21-C7", "B21-C8", "B21-S3", "B21-S4", "bearish_meeting_lines_at_high", "down"),
    "C33": ("C33-C6", "C33-C7", "C33-S2", "C33-S3", "bearish_white_hammer_at_high", "down"),
    "C34": ("C34-C6", "C34-C7", "C34-S2", "C34-S3", "bearish_black_hammer_at_high", "down"),
    "A16": ("A16-C6", "A16-C8", "A16-S2", "A16-S4", "bullish_deliberation_at_high", "up"),
}
# arm direction wording for variant definitions
ARM_DEF = {
    "bearish_hammer_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: a hammer at the yearly high reverses the uptrend down).",
    "bearish_three_inside_up_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: three inside up at the yearly high reverses down).",
    "bearish_tweezer_bottom_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: a tweezer bottom at the yearly high reverses down).",
    "bearish_meeting_lines_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range AND the bull-market leg (C[i-1] > C[i-51]); enter short (the reversal reading: meeting lines at the yearly high in a bull market reverse down).",
    "bearish_white_hammer_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: a white hammer at the yearly high reverses the uptrend down).",
    "bearish_black_hammer_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter short (the reversal reading: a black hammer at the yearly high reverses the uptrend down).",
    "bullish_deliberation_at_high": "WITH conditions except the yearly-low factor, plus pattern high in the highest third of the prior 365-day range; enter long (the continuation reading: the prior uptrend continues up).",
}
NEUT_ARMS = {
    "yearly_low_arm": "WITH conditions except both yearly factors, plus pattern low in the lowest third of the prior 365-day range; report P(up)/P(down) (direction-free pattern).",
    "yearly_high_arm": "WITH conditions except both yearly factors, plus pattern high in the highest third of the prior 365-day range; report P(up)/P(down) (direction-free pattern).",
}

contract = json.load(open(CPATH))
checklist = json.load(open(LPATH))
CP = {p["id"]: p for p in contract["patterns"]}
CL = {e["id"]: e for e in checklist}

def cond(p, cid):
    for x in p["conditions"]:
        if x["id"] == cid:
            return x
    raise KeyError(cid)

def spec(e, code):
    for s in e["with_specific"]:
        if s["code"] == code:
            return s
    raise KeyError(code)

# ---------------------------------------------------------------- OR pairs
for pid, (lo_id, hi_id, lo_code, hi_code) in OR.items():
    p, e = CP[pid], CL[pid]
    lo, hi = cond(p, lo_id), cond(p, hi_id)
    for c in (lo, hi):
        c["regime_group"] = "yearly_pair"
        c["pair_logic"] = "or"
        c["notes"] = c.get("notes", "") + (" [v2.1: part of the yearly_pair OR-group — "
            "see contract §11. ANDing the two yearly thirds was a logic error: a pattern "
            "cannot sit in both thirds of the yearly range at once.]")
    for s in (spec(e, lo_code), spec(e, hi_code)):
        s["regime_group"] = "yearly_pair"
        s["pair_logic"] = "or"
    e["yearly_pair_rule"] = ("Location check passes if EITHER yearly condition holds: pattern low "
        "in the lowest third of the prior 365-day range OR pattern high in the highest third "
        "(with any regime leg the rule itself carries, e.g. the bear-market leg on C28-S3). "
        "The two thirds are mutually exclusive, so they are ORed, not ANDed (v2.1 dual-yearly fix).")
    p["yearly_pair"] = {"logic": "or", "low_condition": lo_id, "high_condition": hi_id,
        "rule": e["yearly_pair_rule"]}
    p.setdefault("variant_arms", [])

# ---------------------------------------------------------------- VARIANT pairs
for pid, (lo_id, hi_id, lo_code, hi_code, arm, adir) in VARIANT.items():
    p, e = CP[pid], CL[pid]
    lo, hi = cond(p, lo_id), cond(p, hi_id)
    direction = p["direction"]
    tested = "up" if direction == "up" else "down"
    opp = "down" if tested == "up" else "up"
    lo["notes"] = lo.get("notes", "") + (f" [v2.1: kept in main WITH; the paired yearly-high "
        f"tidbit ({hi_id}) moved to variant arm '{arm}' — it points the opposite way. See contract §11.]")
    hi["v2_1_status"] = "variant_only"
    hi["notes"] = hi.get("notes", "") + (f" [v2.1: moved to variant arm '{arm}' — opposite-direction "
        "tidbit (yearly-high reversals/continuations point the opposite way to the tested direction); "
        "removed from main WITH. The yearly-low and yearly-high thirds are mutually exclusive and "
        "cannot be ANDed. See contract §11.]")
    s_hi = spec(e, hi_code)
    s_hi["implementable"] = False
    s_hi["reason_if_not"] = (f"v2.1: opposite-direction tidbit — moved to variant arm '{arm}' "
        "(see contract variant_arms); not part of main WITH. The yearly-low and yearly-high "
        "thirds are mutually exclusive and cannot be ANDed.")
    s_hi["variant_arm"] = arm
    va = {"arm": arm, "condition_id": hi_id, "wording": hi["condition"],
          "source": hi["set_by"], "direction": adir, "definition": ARM_DEF[arm],
          "variant_test": (f"WITH-as-tested-direction (current main WITH: yearly-low factor, enter {tested}) "
              f"vs variant arm '{arm}' ({ARM_DEF[arm]}). Report win% vs base for both; the variant arm "
              "adjudicates the direction the yearly-high tidbit actually points.")}
    p.setdefault("variant_arms", []).append(va)
    p.setdefault("contradictions", []).append({
        "topic": f"{p['name']} near the yearly high: tested direction or the opposite way?",
        "side_a": {"source": hi["set_by"] + " (kept in main WITH)", "wording": lo["condition"]},
        "side_b": {"source": hi["set_by"], "wording": hi["condition"]},
        "variant_test_feasible": True,
        "variant_test": va["variant_test"],
    })
    p["yearly_pair"] = {"logic": "variant", "kept_condition": lo_id,
        "variant_condition": hi_id, "variant_arm": arm}

# ---------------------------------------------------------------- A01 NEUT arms
p, e = CP["A01"], CL["A01"]
lo, hi = cond(p, "A01-C7"), cond(p, "A01-C9")
for c, code, arm in ((lo, "A01-S3", "yearly_low_arm"), (hi, "A01-S5", "yearly_high_arm")):
    c["v2_1_status"] = "variant_only"
    c["notes"] = c.get("notes", "") + (f" [v2.1: moved to variant arm '{arm}' — A01 is direction-free "
        "(NEUT), so the yearly pair cannot be resolved by direction; the two thirds are separate "
        "regime arms, neither in main WITH. See contract §11.]")
    s = spec(e, code)
    s["implementable"] = False
    s["reason_if_not"] = (f"v2.1: NEUT pattern — separate regime arm '{arm}' (see contract variant_arms); "
        "not part of main WITH. The yearly-low and yearly-high thirds are mutually exclusive and cannot be ANDed.")
    s["variant_arm"] = arm
p["variant_arms"] = [
    {"arm": "yearly_low_arm", "condition_id": "A01-C7", "wording": lo["condition"],
     "source": lo["set_by"], "direction": "none", "definition": NEUT_ARMS["yearly_low_arm"],
     "variant_test": "Main WITH (no yearly factor) vs yearly_low_arm vs yearly_high_arm; report P(up)/P(down) for each arm against base."},
    {"arm": "yearly_high_arm", "condition_id": "A01-C9", "wording": hi["condition"],
     "source": hi["set_by"], "direction": "none", "definition": NEUT_ARMS["yearly_high_arm"],
     "variant_test": "Main WITH (no yearly factor) vs yearly_low_arm vs yearly_high_arm; report P(up)/P(down) for each arm against base."},
]
p.setdefault("contradictions", []).append({
    "topic": "Southern doji: yearly-low arm vs yearly-high arm?",
    "side_a": {"source": lo["set_by"], "wording": lo["condition"]},
    "side_b": {"source": hi["set_by"], "wording": hi["condition"]},
    "variant_test_feasible": True,
    "variant_test": "A01 is direction-free (NEUT), so neither tidbit belongs in a single WITH: test yearly_low_arm and yearly_high_arm separately, reporting P(up)/P(down) for each against base.",
})
p["yearly_pair"] = {"logic": "neut_arms", "low_condition": "A01-C7", "high_condition": "A01-C9",
    "arms": ["yearly_low_arm", "yearly_high_arm"],
    "rule": "NEUT: no single WITH location — the yearly-low and yearly-high tidbits are separate regime arms, each reporting P(up)/P(down); neither is in main WITH (v2.1)."}
e["yearly_pair_rule"] = p["yearly_pair"]["rule"]

# ---------------------------------------------------------------- version marker
contract["contract_version"] = "2.1"
# keep top-level key order: contract_version first
contract = {"contract_version": contract.pop("contract_version"), **contract}

json.dump(contract, open(CPATH, "w"), indent=1)
json.dump(checklist, open(LPATH, "w"), indent=1)
print("wrote v2.1 contract + checklist")

# ---------------------------------------------------------------- verify: diff vs backups, only intended changes
import subprocess
for f, b in (("v2-conditions.json", "v2-conditions-v2.json"),
             ("v2-conditions-checklist.json", "v2-conditions-checklist-v2.json")):
    d = subprocess.run(["diff", b, f], capture_output=True, text=True, cwd=HIDDEN)
    lines = d.stdout.splitlines()
    print(f"{f}: {len(lines)} diff lines vs v2 backup")
    # every changed pattern id mentioned
    ids = sorted({l.split('"')[1] for l in lines if l.startswith(("<", ">")) and '"id"' in l or (l.startswith(("<", ">")) and any(k in l for k in ('"A01"','"A04"','"A16"','"B02"','"B10"','"B13"','"B21"','"C17"','"C18"','"C25"','"C28"','"C33"','"C34"')))})
    print("  pattern ids in diff:", ids)
