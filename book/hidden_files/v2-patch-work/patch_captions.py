#!/usr/bin/env python3
"""Job 1 finish + captions: given verify_a.json and replacements.json,
redraw every A chart with the correct v2.1 footer, update manifest-a.json,
and rewrite the example captions in the (already table-patched) chapters."""
import sys, os, json, re
from datetime import datetime
WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
from draw_chart import save_chart

BASE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files"
CH = f"{BASE}/v2-manuscript/chapters"
CHARTS = f"{BASE}/v2-charts"
MAN_PATH = f"{BASE}/v2-charts/manifest-a.json"

CHK = {e["id"]: e for e in json.load(open(f"{BASE}/v2-conditions-checklist.json"))}
MAN = json.load(open(MAN_PATH))
VERIFY = json.load(open(os.path.join(WORK, "verify_a.json")))
REPL = json.load(open(os.path.join(WORK, "replacements.json"))) if os.path.exists(os.path.join(WORK, "replacements.json")) else {}
DIRECTION = {e["id"]: e["direction"] for e in json.load(open(f"{BASE}/v2-conditions-checklist.json"))}
# layers that are no-ops for a pattern (mask is all-True by construction):
# L3 does not apply to NEUT, so it must never be listed as a condition met.
NOOP = {"A01": {"L3"}, "A03": {"L3"}}

def drop_noop(pid, tags):
    return [t for t in tags if t not in NOOP.get(pid, set())]

def fmt_caption_date(ds):
    return datetime.strptime(ds, "%Y-%m-%d %H:%M").strftime("%d %b %Y, %H:%M")

def cond_phrase(pid, tag):
    if tag == "L1":
        return "sustained prior trend"
    if tag == "L2":
        return "volume above the 20-bar median"
    if tag == "L3":
        # low-based for BULL/NEUT, high-based for BEAR (A02)
        return "near the 20-bar high" if pid == "A02" else "near the 20-bar low"
    if tag == "yearly_pair":
        return "yearly location (pattern in the yearly-low or yearly-high third)"
    for s in CHK[pid]["with_specific"]:
        if s["code"] == tag:
            return s["rule"]
    return tag

def cond_phrase_failed(pid, tag):
    if tag == "yearly_pair":
        return "yearly location (pattern in neither the yearly-low nor the yearly-high third)"
    return cond_phrase(pid, tag)

def with_line(pid, passed, failed, is_winner):
    if is_winner:
        return "WITH checklist met: " + ", ".join(passed) + "."
    return "WITH checklist failed: " + ", ".join(failed) + "."

def caption(pid, slot, coin, tf, ds, out_pct, passed, failed):
    d = DIRECTION[pid]
    neut = (d == "none")
    date = fmt_caption_date(ds)
    if slot in ("winner1", "winner2"):
        conds = "; ".join(cond_phrase(pid, t) for t in passed)
        head = f"{coin}, {tf}, {date} UTC. checklist met ({conds})."
        if neut:
            return f"*{head} Price moved only {abs(out_pct):.2f}% in either direction over the next 4 bars — indecision held.*"
        verb = "rose" if out_pct > 0 else "fell"
        return f"*{head} Price {verb} {abs(out_pct):.2f}% over the next 4 bars.*"
    conds = "; ".join(cond_phrase_failed(pid, t) for t in failed)
    head = f"{coin}, {tf}, {date} UTC. checklist failed ({conds})."
    if neut:
        return f"*{head} Price moved {abs(out_pct):.2f}% in either direction over the next 4 bars — a strong move, so indecision did not hold.*"
    verb = "rose" if out_pct > 0 else "fell"
    return f"*{head} Price {verb} {abs(out_pct):.2f}% over the next 4 bars.*"

def outcome_kind(pid, slot, out_pct):
    d = DIRECTION[pid]
    if d == "none":
        return "neut_win" if slot != "loser" else "neut_loss"
    if slot == "loser":
        return "loss"
    return "win"

results = {}
for entry in MAN:
    pid = entry["id"]
    results[pid] = {}
    for slot in ("winner1", "winner2", "loser"):
        old = entry[slot]
        v = VERIFY[pid][slot]
        rep = REPL.get(pid, {}).get(slot)
        if v.get("verdict") == "KEEP" and rep is None:
            coin, tf, ds = old["coin"], old["tf"], old["date_utc"]
            out_pct = v["outcome_pct"]
            passed = drop_noop(pid, [t for t, ok in v["passed"].items() if ok])
            failed = v["failed"]
            replaced_note = None
        elif rep is not None:
            coin, tf, ds = rep["coin"], rep["tf"], rep["date_utc"]
            out_pct = rep["outcome_pct"]
            passed, failed = drop_noop(pid, rep["passed"]), rep["failed"]
            replaced_note = (f"Replaced in v2.1 patch: {old['coin']} {old['tf']} {old['date_utc']} -> "
                             f"{coin} {tf} {ds}; old chart no longer qualifies under the final v2.1 checklist "
                             f"({v.get('verdict')}).")
        else:
            results[pid][slot] = {"status": "SHORTFALL", "verdict": v.get("verdict")}
            note = (f"{slot}: no qualifying occurrence under the final v2.1 checklist "
                    f"({v.get('verdict')}); no chart shown for this slot.")
            entry["shortfall"] = (entry.get("shortfall") + " " + note) if entry.get("shortfall") else note
            # the slot keeps its file reference but is disqualified: it does not
            # meet the checklist, and the failed conditions are recorded
            old["conditions_met"] = []
            old["conditions_failed"] = v.get("failed", [])
            old["shortfall"] = True
            continue
        # redraw chart (same style, corrected v2.1 footer)
        kind = outcome_kind(pid, slot, out_pct)
        wl = with_line(pid, passed, failed, slot != "loser")
        out_path = os.path.join(CHARTS, pid, f"{slot}.png")
        info = save_chart(pid, coin, tf, ds, out_path, kind, wl)
        assert abs(info["outcome_pct"] - out_pct) < 1e-6, (pid, slot, info, out_pct)
        # manifest update
        new_entry = {"file": f"v2-charts/{pid}/{slot}.png", "coin": coin, "tf": tf,
                     "date_utc": ds}
        if DIRECTION[pid] == "none":
            new_entry["abs_move_4bar_pct"] = round(abs(out_pct), 4)
        else:
            new_entry["outcome_4bar_pct"] = round(out_pct, 4)
        if slot == "loser":
            new_entry["conditions_failed"] = failed
        else:
            new_entry["conditions_met"] = passed
        entry[slot] = new_entry
        if replaced_note:
            entry["replaced_v2p1"] = entry.get("replaced_v2p1") or []
            entry["replaced_v2p1"].append({slot: replaced_note})
        # shortfall field: clear ONLY the old loser shortfall note ("Loser is a
        # shape occurrence..."); winner shortfall notes added above must survive.
        if slot == "loser" and failed and entry.get("shortfall"):
            old_note = "Loser is a shape occurrence with a negative outcome; no checklist-violating loser was available"
            s = entry["shortfall"].replace(old_note, "").strip()
            if s:
                entry["shortfall"] = s
            else:
                entry.pop("shortfall", None)
        results[pid][slot] = {"status": "REPLACED" if rep else "KEPT",
                              "coin": coin, "tf": tf, "date_utc": ds,
                              "outcome_pct": round(out_pct, 4),
                              "passed": passed, "failed": failed}
        print(f"{pid} {slot}: {results[pid][slot]['status']} {coin} {tf} {ds} out={out_pct:.4f}", flush=True)
    # chapter captions
    path = os.path.join(CH, f"{pid}.md")
    txt = open(path).read()
    sec = re.search(r"(### Three real examples\n\n)(.*?)(?=\n### Caveats)", txt, flags=re.S)
    assert sec, pid
    body = sec.group(2)
    # split into three image+caption blocks
    blocks = re.findall(r"(!\[.*?\]\(.*?\)\n\n\*.*?\*\n?)", body, flags=re.S)
    assert len(blocks) == 3, (pid, len(blocks))
    new_blocks = []
    for slot, block in zip(("winner1", "winner2", "loser"), blocks):
        r = results[pid][slot]
        img = re.search(r"(!\[.*?\]\(.*?\))", block).group(1)
        if r["status"] == "SHORTFALL":
            if slot == "loser":
                cap = ("*No losing example is shown: no shape occurrence with a negative "
                       "4-bar outcome violated a v2.1 checklist condition, so there is no "
                       "checklist-violating loser to illustrate.*")
            else:
                cap = ("*No with-checklist winning example exists under the final checklist: no occurrence met "
                       "every v2.1 checklist condition with a positive 4-bar outcome, so no winning chart is shown here.*")
            new_blocks.append(cap + "\n")
        else:
            cap = caption(pid, slot, r["coin"], r["tf"], r["date_utc"], r["outcome_pct"], r["passed"], r["failed"])
            new_blocks.append(img + "\n\n" + cap + "\n")
    new_body = "\n".join(b.rstrip("\n") for b in new_blocks) + "\n"
    txt = txt[:sec.start(2)] + new_body + txt[sec.end(2):]
    open(path, "w").write(txt)
    print(f"captions patched {pid}", flush=True)

json.dump({"manifest": MAN, "results": results}, open(os.path.join(WORK, "captions_out.json"), "w"), indent=1)
open(MAN_PATH, "w").write(json.dumps(MAN, indent=1) + "\n")
print("manifest written")
