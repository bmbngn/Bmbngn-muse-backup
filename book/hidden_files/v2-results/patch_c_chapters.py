#!/usr/bin/env python3
"""Patch C chapters to contract v2.1 (book v2 patch worker).

Replaces, per pattern:
  * the checklist section — every contract v2.1 condition, grouped by
    setter, each labelled Gate / Factor / confirmation / variant-only /
    not-tested; states the WITH test uses the full combined
    non-contradictory checklist;
  * the with/without table — v2.1 numbers from v2-chapter-tables-v2.json,
    exactly, 2 decimals, n shown even when <100 — plus the
    not-claimable line and interpretation sentences;
  * winner/loser captions — from the final manifest-c.json (post
    re-verification / replacement) and verify_c_v21.json;
  * caveats bullet 1 (pooled numbers) and the "no textbook checklist"
    caveat bullet for patterns that gained a checklist;
  * contradiction/variant paragraphs for C33, C34, C35.

Leaves untouched: intro, "Why traders believe it", psychology, other
caveats, image paths (../v2-charts/...). No banned words are written.
"""
import sys, os, json, re
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CH = os.path.join(HIDDEN, 'v2-manuscript', 'chapters')
CHARTS = os.path.join(HIDDEN, 'v2-charts')

CONTRACT = {p["id"]: p for p in json.load(open(os.path.join(HIDDEN, "v2-conditions.json")))["patterns"]}
CHECKLIST = {e["id"]: e for e in json.load(open(os.path.join(HIDDEN, "v2-conditions-checklist.json")))}
TABS2 = json.load(open(os.path.join(HERE, 'v2-chapter-tables-v2.json')))['patterns']
TABS1 = json.load(open(os.path.join(HERE, 'v2-chapter-tables.json')))['patterns']
MANIFEST = {e['id']: e for e in json.load(open(os.path.join(CHARTS, 'manifest-c.json')))}
VERIFY = json.load(open(os.path.join(HERE, 'verify_c_v21.json')))
VARIANTS = json.load(open(os.path.join(HERE, 'results_v2_variants.json')))['variants']

TFS = ["15m", "1h", "4h", "12h", "1d", "3d"]
DIRWORD = {'up': 'up', 'down': 'down', 'none': None}

def fmt_pct(x):
    return "—" if x is None else f"{x:.2f}"

def short_label(pid, code):
    """Short caption label for a condition code."""
    if code == 'L1':
        return 'prior trend'
    if code == 'L2':
        return 'volume above the 20-bar median'
    if code == 'L3':
        return 'location near the recent low or high'
    specs = {s['code']: s for s in CHECKLIST[pid]['with_specific']}
    s = specs.get(code)
    rule = s.get('rule') if s else None
    if rule:
        txt = rule.strip()
    else:
        cond = next((c for c in CONTRACT[pid]['conditions'] if c['id'] == code.replace('-S', '-C')), None)
        txt = cond['condition'].strip() if cond else code
    txt = re.sub(r'\s+', ' ', txt)
    if len(txt) <= 90:
        return txt
    cut = txt[:87].rsplit(' ', 1)[0]
    return cut + '…'

def code_list(pid, codes):
    return ', '.join(f"{c} ({short_label(pid, c)})" for c in codes)

# ---------------------------------------------------------------- checklist
def checklist_section(pid):
    p = CONTRACT[pid]
    c = CHECKLIST[pid]
    cond_by_id = {x['id']: x for x in p['conditions']}
    lines = []
    lines.append("The checklist below is the full combined checklist from the contract (version 2.1): every condition the sources state for this pattern, grouped by who set it. The WITH test uses the full combined non-contradictory checklist — shape plus every condition labelled Gate or Factor below, all at once. Conditions labelled Not tested are stated in the sources but are not enforced by the WITH test. Shape alone is the WITHOUT column; shape plus the checklist is the WITH column.")
    lines.append("")
    # yearly-pair note (OR patterns) — stated once, before the groups
    yp = p.get('yearly_pair') or {}
    if yp.get('logic') == 'or':
        lines.append("Location check (yearly pair): the two yearly conditions below form ONE check — the pattern passes if EITHER holds (pattern low in the lowest third of the prior 365-day range, or pattern high in the highest third). They are ORed, not ANDed: a pattern cannot sit in both thirds of the yearly range at once.")
        lines.append("")
    setters = p.get('conditions_by_setter') or {}
    spec_order = [x['id'] for x in p['conditions'] if x['layer'] == 'SPECIFIC']
    def first_sentence(t):
        t = (t or '').strip().replace('\n', ' ')
        s = t.split('. ', 1)[0]
        if not s.endswith('.'):
            s += '.'
        return s[:240]
    for setter, ids in setters.items():
        lines.append(f"**{setter}'s conditions:**")
        lines.append("")
        for cid in ids:
            cond = cond_by_id.get(cid)
            if cond is None:
                continue
            layer, strength = cond['layer'], cond['strength']
            text = cond['condition'].strip()
            # enforced? layers: in with_layers; specifics: same-index
            # checklist specific is implementable (contract SPECIFIC[i] <-> S{i+1})
            if layer in ('L1', 'L2', 'L3'):
                enforced = layer in c['with_layers']
            elif layer == 'SPECIFIC':
                si = spec_order.index(cid)
                enforced = bool(c['with_specific'][si]['implementable']) if si < len(c['with_specific']) else False
            else:
                enforced = False
            if layer == 'L4':
                label = 'Gate — confirmation, after completion'
                suffix = " This is a confirmation step after the pattern completes; it is not counted in the WITH column of the table below."
            elif cond.get('v2_1_status') == 'variant_only':
                label = 'Variant only — not in the WITH checklist'
                suffix = " This reading contradicts the main checklist and is tested separately as a variant arm (see below), not ANDed into WITH."
            elif not enforced:
                label = 'Not tested'
                if cond['testable'] == 'in_main':
                    suffix = (" Listed as in-main in the contract but with no implementable rule in the checklist, "
                              "so the WITH test does not enforce it.")
                    if any(k in (cond.get('notes') or '') for k in ('CONTRADICTION', 'OPPOSITE')):
                        suffix += " See the discrepancy note below."
                elif not cond['applies']:
                    suffix = " No such condition is stated for this pattern in the sources checked."
                else:
                    suffix = " Not applied in the test: " + first_sentence(cond.get('notes'))
            else:
                label = 'Gate' if strength == 'gate' else 'Factor'
                suffix = ''
            lines.append(f"- **{label}** ({setter}) [{cid}]: {text}{suffix}")
        lines.append("")
    # genuine textbook-vs-contract conflicts among the in-main conditions
    conflict_notes = []
    for cond in p['conditions']:
        if cond['testable'] == 'in_main' and cond.get('notes'):
            n = cond['notes']
            if 'CONTRADICTION' in n or 'OPPOSITE' in n:
                first = n.strip().split('. ', 1)[0]
                if not first.endswith('.'):
                    first += '.'
                conflict_notes.append(f"{cond['id']}: {first}")
    if conflict_notes:
        lines.append("Discrepancy between the contract and the textbook: " + " ".join(conflict_notes))
        lines.append("")
    if pid == 'C23':
        lines.append("As specified, the combined checklist leaves zero qualifying cases pooled (WITH n = 0), so no with-checklist win rate can be quoted — see the table below. The yearly-high location is nearly incompatible with the rest of the checklist: a tri-star at the yearly high after a sustained downtrend, with its low at the 20-bar low, is vanishingly rare.")
        lines.append("")
    # contradiction / variant paragraphs
    if pid == 'C35':
        lines.append("Contradictions in the sources: first, whether a white inverted hammer near the yearly low is a reversal or a continuation — the same occurrences read long win 51.18% up against a 49.05% base (n=90,006), while the same occurrences read short win only 48.82% down against a 50.95% base, so the reversal reading wins pooled, though the continuation reading wins on the 4h, 12h and 3d timeframes. Second, whether it is a reversal after a decline or a retrace in an uptrend — the reversal reading wins 50.72% up and the retrace reading 50.34% up, a dead heat, so the two readings cannot be separated in this data.")
        lines.append("")
    elif pid in ('C33', 'C34'):
        arm = VARIANTS[pid]['arms']
        name = list(arm)[0]
        d = arm[name]
        win = d['pooled']['global']['win'] * 100
        n = d['pooled']['global']['n']
        base = d['pooled']['global']['base'] * 100
        lines.append(f"Contradiction in the sources: the same shape near the yearly high is also described as acting as a reversal — the opposite direction to the main test. Tested separately as a variant arm (enter short at the yearly high), it wins {win:.2f}% down (n={n}) against a {base:.2f}% base, so the reversal reading loses: hammers at the yearly high go up more often than the base down rate. The variant arm is not part of the WITH column.")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

# ---------------------------------------------------------------- table
def table_section(pid):
    pat = TABS2[pid]
    cells = pat['cells']
    neut = pat['neut']
    lines = []
    lines.append("Win% is the share of cases where the price moved in the pattern's expected direction over the next 4 bars. Base% is the share of all candles where the price moved that way over the next 4 bars, whether or not the pattern appeared. n is the number of cases counted, excluding ties. For neutral patterns there is no expected direction, so the table shows the share of cases moving up and the share moving down instead.")
    lines.append("")
    if neut:
        lines.append("| Row | WITHOUT up% | WITHOUT down% | WITHOUT base up% | WITHOUT base down% | WITHOUT n | WITH up% | WITH down% | WITH base up% | WITH base down% | WITH n |")
    else:
        lines.append("| Row | WITHOUT win% | WITHOUT base% | WITHOUT n | WITH win% | WITH base% | WITH n |")
    def row(label, wo, wi):
        if neut:
            return (f"| {label} | {fmt_pct(wo.get('up_pct'))} | {fmt_pct(wo.get('down_pct'))} | "
                    f"{fmt_pct(wo.get('base_up_pct'))} | {fmt_pct(wo.get('base_down_pct'))} | {wo['n']} | "
                    f"{fmt_pct(wi.get('up_pct'))} | {fmt_pct(wi.get('down_pct'))} | "
                    f"{fmt_pct(wi.get('base_up_pct'))} | {fmt_pct(wi.get('base_down_pct'))} | {wi['n']} |")
        return (f"| {label} | {fmt_pct(wo.get('win_pct'))} | {fmt_pct(wo.get('base_pct'))} | {wo['n']} | "
                f"{fmt_pct(wi.get('win_pct'))} | {fmt_pct(wi.get('base_pct'))} | {wi['n']} |")
    lines.append(row("I — Pooled, all coins", cells['I_pooled_global_without'], cells['II_pooled_global_full']))
    roman = {'15m': 'II', '1h': 'III', '4h': 'IV', '12h': 'V', '1d': 'VI', '3d': 'VII'}
    thin = []
    for tf in TFS:
        for scope, lab in (('global', 'all coins'), ('btc', 'BTC only')):
            wo = cells[f'{tf}_{scope}_without']
            wi = cells[f'{tf}_{scope}_full']
            lines.append(row(f"{roman[tf]} — {tf} — {lab}", wo, wi))
            if wi['n'] < 100:
                thin.append(f"{tf} {'all coins' if scope == 'global' else 'BTC only'} (n={wi['n']})")
    lines.append("")
    if thin:
        lines.append("Any WITH cell with n below 100 is not claimable: " + "; ".join(thin) + ".")
    else:
        lines.append("Every WITH cell has n of at least 100.")
    lines.append("")
    lines.append(interpretation(pid))
    return "\n".join(lines).rstrip() + "\n"

def tf_paragraph(pid, pooled_good=None):
    cells = TABS2[pid]['cells']
    usable = []
    for tf in TFS:
        wo = cells[f'{tf}_global_without']
        wi = cells[f'{tf}_global_full']
        if wi['n'] >= 100 and wi.get('win_pct') is not None and wo.get('win_pct') is not None:
            usable.append((tf, wi['win_pct'] - wo['win_pct'], wi['n']))
    if len(usable) >= 2:
        best = max(usable, key=lambda x: x[1])
        worst = min(usable, key=lambda x: x[1])
        tail = "No single timeframe rescues the pooled picture." if pooled_good is False else "No single timeframe overturns the pooled picture."
        return (f"Across timeframes, the largest WITH gain over WITHOUT on a usable sample is at {best[0]} "
                f"({best[1]:+.2f} percentage points, n={best[2]}), and the weakest is at {worst[0]} "
                f"({worst[1]:+.2f} percentage points). {tail}")
    if len(usable) == 1:
        tf, d, n = usable[0]
        return (f"Only one timeframe, {tf}, has a usable WITH sample (n={n}); there the WITH rate is "
                f"{d:+.2f} percentage points from WITHOUT. No single timeframe rescues the pooled picture.")
    return "No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made."

def interpretation(pid):
    pat = TABS2[pid]
    cells = pat['cells']
    wo = cells['I_pooled_global_without']
    wi = cells['II_pooled_global_full']
    if pat['neut']:
        wup, woup = wi.get('up_pct'), wo.get('up_pct')
        bup = wi.get('base_up_pct')
        n = wi['n']
        d = (wup - woup) if (wup is not None and woup is not None) else None
        e = (wup - bup) if (wup is not None and bup is not None) else None
        if wup is None:
            s = (f"Pooled, WITH the checklist there are no qualifying cases (n=0), so no with-checklist up share can be quoted. "
                 f"WITHOUT the checklist the up share is {woup:.2f}% (n={wo['n']}) against a base up share of {bup:.2f}%.")
        else:
            s = (f"Pooled, WITH the checklist the up share is {wup:.2f}% against a base up share of {bup:.2f}% (n={n}), "
                 f"versus {woup:.2f}% WITHOUT — a change of {d:+.2f} percentage points. ")
            if abs(e) <= 1.0:
                s += ("The up share sits almost exactly on the base rate, which is what indecision looks like in the numbers: "
                      "after this shape, the next move is no more likely to be up than on any ordinary candle.")
            elif e > 0:
                s += (f"The up share sits {e:.2f} percentage points above the base rate — a small tilt up, not indecision "
                      f"in the strict sense, but far from a usable signal.")
            else:
                s += (f"The up share sits {abs(e):.2f} percentage points below the base rate — a small tilt down, not "
                      f"indecision in the strict sense, but far from a usable signal.")
        return s + "\n" + tf_paragraph_neutral(pid)
    w, b, n = wi.get('win_pct'), wi.get('base_pct'), wi['n']
    wo_w = wo.get('win_pct')
    if w is None or n == 0:
        above = "above" if wo_w > b else "below"
        s = (f"Pooled, there is no WITH data at all (WITH n=0), so the checklist cannot be judged from this test: "
             f"not a single case in 1,000 days of data met the full checklist. WITHOUT the checklist, the pattern won "
             f"{wo_w:.2f}% of the time against a base of {b:.2f}% (n={wo['n']}), which is {above} the base rate. "
             f"Nothing here supports using the pattern, with or without its checklist — and because the combined "
             f"checklist leaves zero qualifying cases, the checklist as specified is untestable for this pattern, "
             f"not a finding that the pattern fails.")
        return s + "\n" + tf_paragraph(pid, pooled_good=False)
    d = w - wo_w
    e = w - b
    if n < 100:
        s = (f"Pooled, WITH the checklist the win rate is {w:.2f}% against a base of {b:.2f}% (n={n}), "
             f"a change of {d:+.2f} percentage points from WITHOUT ({wo_w:.2f}%). That n is below 100, so the WITH "
             f"figure is not claimable — it rests on too few cases to trust, whatever the percentage says.")
        return s + "\n" + tf_paragraph(pid, pooled_good=(d >= 0))
    if d < 0:
        s = (f"Pooled, WITH the checklist the win rate is {w:.2f}% against a base of {b:.2f}% (n={n}), "
             f"which is {d:+.2f} percentage points worse than WITHOUT ({wo_w:.2f}%) and {e:+.2f} percentage points "
             f"from the base rate. The checklist does not help here — applying it makes the result worse, not better — "
             f"and the WITH n is large enough that this is not a small-sample fluke.")
    else:
        rel = "above" if e >= 0 else "below"
        s = (f"Pooled, WITH the checklist the win rate is {w:.2f}% against a base of {b:.2f}% (n={n}), "
             f"which is {d:+.2f} percentage points better than WITHOUT ({wo_w:.2f}%) and {abs(e):.2f} percentage points "
             f"{rel} the base rate. The WITH n is large enough to take seriously as a measured rate, but the gain is "
             f"small: the checklist helps a little, it does not turn the pattern into a reliable signal.")
    return s + "\n" + tf_paragraph(pid, pooled_good=(d >= 0))

def tf_paragraph_neutral(pid):
    cells = TABS2[pid]['cells']
    usable = []
    for tf in TFS:
        wo = cells[f'{tf}_global_without']
        wi = cells[f'{tf}_global_full']
        if wi['n'] >= 100 and wi.get('up_pct') is not None and wo.get('up_pct') is not None:
            usable.append((tf, wi['up_pct'] - wo['up_pct'], wi['n']))
    if len(usable) >= 2:
        best = max(usable, key=lambda x: x[1])
        worst = min(usable, key=lambda x: x[1])
        return (f"Across timeframes, the largest WITH change in the up share on a usable sample is at {best[0]} "
                f"({best[1]:+.2f} percentage points, n={best[2]}), and the weakest is at {worst[0]} "
                f"({worst[1]:+.2f} percentage points). No timeframe moves the up share far from the base rate.")
    if len(usable) == 1:
        tf, d, n = usable[0]
        return (f"Only one timeframe, {tf}, has a usable WITH sample (n={n}); there the up share is "
                f"{d:+.2f} percentage points from WITHOUT. No timeframe moves the up share far from the base rate.")
    return "No timeframe has a usable WITH sample (n of at least 100), so no timeframe comparison can be made."

# ---------------------------------------------------------------- captions
def caption(pid, slot, entry, is_shortfall_winner=False, failed_codes=None):
    direction = CHECKLIST[pid]['direction']
    d = {'up': 1, 'down': -1, 'none': 0}[direction]
    dir_word = 'up' if d > 0 else 'down'
    coin, tf, date = entry['coin'], entry['tf'], entry['date_utc']
    if d == 0:
        move = entry.get('abs_move_4bar_pct')
        if slot == 'loser':
            failed = entry.get('conditions_failed') or failed_codes or []
            fl = f"Failed condition(s): {code_list(pid, failed)}. " if failed else ""
            return (f"Loser — {coin}, {tf}, {date} UTC. {fl}This pattern has no direction, so the loser is chosen "
                    f"by the size of the move: the price moved {move:.2f}% in absolute terms over the next 4 bars — "
                    f"a large move, so the shape did not mark indecision.")
        met = entry.get('conditions_met') or []
        ml = f"Checklist met: {code_list(pid, met)}. " if met else ""
        return (f"{'Winner 1' if slot == 'winner1' else 'Winner 2'} — {coin}, {tf}, {date} UTC. {ml}The winner is "
                f"chosen by the size of the move: the price moved only {move:.2f}% in absolute terms over the next "
                f"4 bars — a small move, in line with indecision.")
    ret = entry.get('outcome_4bar_pct')
    if slot == 'loser':
        failed = entry.get('conditions_failed') or failed_codes or []
        fl = f"Failed condition(s): {code_list(pid, failed)}. " if failed else ""
        return (f"Loser — {coin}, {tf}, {date} UTC. {fl}Price moved {ret:+.2f}% over the next 4 bars, against the "
                f"pattern's expected direction ({dir_word}).")
    if is_shortfall_winner:
        failed = failed_codes or []
        fl = f"Failed condition(s): {code_list(pid, failed)}. " if failed else ""
        if pid == 'C23':
            note = ("No with-checklist winning example exists under the final checklist, "
                    "so this shape example is shown instead.")
        else:
            note = ("No qualifying with-checklist winning example was found to replace this chart "
                    "in the search, so the earlier shape example is shown instead.")
        return (f"{'Winner 1' if slot == 'winner1' else 'Winner 2'} — {coin}, {tf}, {date} UTC. This example does NOT "
                f"meet the final checklist: {fl}{note} Price moved {ret:+.2f}% over the next 4 bars, in the "
                f"pattern's expected direction ({dir_word}).")
    met = entry.get('conditions_met') or []
    ml = f"Checklist met: {code_list(pid, met)}. " if met else ""
    return (f"{'Winner 1' if slot == 'winner1' else 'Winner 2'} — {coin}, {tf}, {date} UTC. {ml}Price moved "
            f"{ret:+.2f}% over the next 4 bars, in the pattern's expected direction ({dir_word}).")

def examples_section(pid, text):
    """Rebuild the '### Three real examples' section captions (keep image lines)."""
    man = MANIFEST[pid]
    ver = VERIFY[pid]['charts']
    repl = man.get('replaced_v2p1') or {}
    # shortfall winners: C23, or any winner slot whose replacement note is a shortfall string
    def shortfall_winner(slot):
        if pid == 'C23':
            return True
        r = repl.get(slot)
        return isinstance(r, str) and r.startswith('shortfall')
    lines = []
    has_winners = man.get('winner1') is not None or man.get('winner2') is not None
    if not has_winners:
        # C01/C02/C05: keep the existing body verbatim
        m = re.search(r"### Three real examples\n\n(.*?)(?=\n### Caveats)", text, re.S)
        return m.group(1).rstrip() + "\n" if m else ""
    for slot in ('winner1', 'winner2'):
        entry = man.get(slot)
        if entry is None:
            continue
        lines.append(f"![{pid} {slot}](../v2-charts/{pid}/{slot}.png)")
        lines.append("")
        if shortfall_winner(slot):
            failed = ver[slot].get('cond_failed') or []
            lines.append(caption(pid, slot, entry, is_shortfall_winner=True, failed_codes=failed))
        else:
            # prefer v2.1 verified met codes when the chart was kept
            if ver[slot].get('kept') and ver[slot].get('cond_met') is not None:
                e2 = dict(entry)
                e2['conditions_met'] = ver[slot]['cond_met']
                lines.append(caption(pid, slot, e2))
            else:
                lines.append(caption(pid, slot, entry))
        lines.append("")
    loser = man.get('loser')
    if loser is not None:
        lines.append(f"![{pid} loser](../v2-charts/{pid}/loser.png)")
        lines.append("")
        if ver['loser'].get('kept') and ver['loser'].get('cond_failed') is not None:
            e2 = dict(loser)
            e2['conditions_failed'] = ver['loser']['cond_failed']
            lines.append(caption(pid, 'loser', e2))
        else:
            lines.append(caption(pid, 'loser', loser))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

# ---------------------------------------------------------------- caveats
def patch_caveats(pid, text):
    pat = TABS2[pid]
    cells = pat['cells']
    wo = cells['I_pooled_global_without']
    wi = cells['II_pooled_global_full']
    if pat['neut']:
        wup, woup, bup = wi.get('up_pct'), wo.get('up_pct'), wi.get('base_up_pct')
        if wup is None:
            b1 = (f"What the table actually shows: WITH the checklist there are no qualifying cases pooled (n=0), "
                  f"so no with-checklist up share can be quoted; WITHOUT the checklist the up share is {woup:.2f}% "
                  f"against a base up share of {bup:.2f}% — essentially the ordinary odds, with no direction to be right about.")
        else:
            b1 = (f"What the table actually shows: after this shape, the up share is {wup:.2f}% with the checklist "
                  f"and {woup:.2f}% without it, against a base up share of {bup:.2f}% — essentially the ordinary odds, "
                  f"with no direction to be right about.")
    else:
        w, b, n = wi.get('win_pct'), wi.get('base_pct'), wi['n']
        wo_w = wo.get('win_pct')
        if w is None:
            b1 = (f"What the table actually shows: WITH the checklist there are no qualifying cases pooled (n=0), "
                  f"so no with-checklist win rate can be quoted; WITHOUT the checklist the win rate is {wo_w:.2f}% "
                  f"(n={wo['n']}) against a base of {b:.2f}%.")
        else:
            d = w - wo_w
            b1 = (f"What the table actually shows: WITH the checklist the pooled win rate is {w:.2f}% (n={n}) "
                  f"against a base of {b:.2f}%, versus {wo_w:.2f}% WITHOUT — a change of {d:+.2f} percentage points.")
    # replace the first caveat bullet (starts with "- What the table actually shows:")
    text = re.sub(r"- What the table actually shows:.*?(?=\n- |\n\Z)", "- " + b1 + "\n", text, count=1, flags=re.S)
    # gained-checklist patterns: drop the "no textbook checklist" caveat bullet
    gained = {'C11', 'C12', 'C17', 'C18', 'C19', 'C20', 'C29', 'C30', 'C31'}
    if pid in gained:
        text = re.sub(r"- Because there is no textbook checklist, nothing in this chapter can say the pattern works 'if you follow the rules' — the rules do not exist in the sources checked\.\n",
                      "- The checklist above is new in this edition: the WITH column now tests the pattern with those conditions applied, where the earlier edition had no checklist to apply.\n", text)
    return text

def split_sections(text):
    """Return dict of section bodies keyed by heading, preserving order."""
    parts = re.split(r"(?m)^(### .+)$", text)
    # parts[0] = pre-heading (title + intro), then alternating heading/body
    out = {'_head': parts[0]}
    order = []
    for i in range(1, len(parts), 2):
        h = parts[i].strip()
        b = parts[i+1] if i+1 < len(parts) else ''
        out[h] = b
        order.append(h)
    return out, order

def patch(pid):
    path = os.path.join(CH, f'{pid}.md')
    text = open(path).read()
    secs, order = split_sections(text)
    # checklist section
    chk_key = '### The checklist'
    secs[chk_key] = "\n" + checklist_section(pid) + "\n"
    # table section
    tab_key = '### Without vs with the checklist'
    secs[tab_key] = "\n" + table_section(pid) + "\n"
    # examples section
    ex_key = '### Three real examples'
    new_ex = examples_section(pid, text)
    if new_ex:
        secs[ex_key] = "\n" + new_ex + "\n"
    # reassemble
    out = secs['_head']
    for h in order:
        out += h + "\n" + secs[h]
    out = patch_caveats(pid, out)
    out = re.sub(r"\n{3,}", "\n\n", out).rstrip() + "\n"
    # banned-word guard
    for bad in ['scanner', '$100k', '100k', 'Gate.io', 'Binance']:
        assert bad not in out, f"{pid}: banned word {bad!r} in patched chapter"
    assert '25/100/124/76' not in out, f"{pid}: banned count phrase"
    open(path, 'w').write(out)
    return out

def main():
    changed = ['C04'] + [f'C{i:02d}' for i in range(7, 41)]
    # controls only if a chart was replaced
    for pid in ['C01', 'C02', 'C03', 'C05', 'C06', 'C13', 'C14']:
        if (MANIFEST[pid].get('replaced_v2p1')):
            changed.append(pid)
    changed = sorted(set(changed))
    only = sys.argv[1:] if len(sys.argv) > 1 else changed
    report = {}
    for pid in only:
        out = patch(pid)
        v1 = TABS1[pid]['cells']['II_pooled_global_full']
        v2 = TABS2[pid]['cells']['II_pooled_global_full']
        report[pid] = {
            'words': len(out.split()),
            'v1_pooled_with': (v1.get('win_pct'), v1['n']) if 'win_pct' in v1 else (v1.get('up_pct'), v1['n']),
            'v2_pooled_with': (v2.get('win_pct'), v2['n']) if 'win_pct' in v2 else (v2.get('up_pct'), v2['n']),
        }
        print(f"PATCHED {pid}: words={report[pid]['words']} pooled WITH v1={report[pid]['v1_pooled_with']} -> v2.1={report[pid]['v2_pooled_with']}", flush=True)
    json.dump(report, open(os.path.join(HERE, 'patch_c_report.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
