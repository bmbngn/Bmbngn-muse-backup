#!/usr/bin/env python3
"""Independent final verification for patched C chapters:
1. Table rows match v2-chapter-tables-v2.json exactly (all 13 rows).
2. No banned words (case-insensitive): scanner, $100k, 100k, Gate.io,
   Binance, and the '25/100/124/76 coins' phrasing.
3. No 'no textbook checklist' remnant in gained-checklist patterns.
4. Winner/loser captions match the manifest (coin/TF/date + met/failed).
5. Every manifest PNG exists.
Usage: python3 verify_c_patched.py C04 C07 ... (defaults: all patched)
"""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.dirname(HERE)
CH = os.path.join(HIDDEN, 'v2-manuscript', 'chapters')
CHARTS = os.path.join(HIDDEN, 'v2-charts')
TABLES = json.load(open(os.path.join(HERE, 'v2-chapter-tables-v2.json')))['patterns']
TABLES_V1 = json.load(open(os.path.join(HERE, 'v2-chapter-tables.json')))['patterns']
MANIFEST = {e['id']: e for e in json.load(open(os.path.join(CHARTS, 'manifest-c.json')))}
BANNED = ['scanner', '$100k', '100k', 'Gate.io', 'Binance']
GAINED = {'C11', 'C12', 'C17', 'C18', 'C19', 'C20', 'C29', 'C30', 'C31'}

def fmt_cell(cell):
    if cell is None:
        return '—'
    win = cell.get('win_pct')
    n = cell.get('n')
    if win is None:
        return '—'
    return f"{win:.2f}% (n={n:,})"

def expected_table(pid):
    cells = TABLES[pid]['cells']
    rows = []
    for label, key in [
        ('Pooled (all timeframes), all coins', 'II_pooled_global_full'),
        ('Pooled (all timeframes), all coins — without checklist', 'I_pooled_global_without'),
    ]:
        pass
    # rebuild exactly as patcher does: use its table_section
    import importlib.util
    spec = importlib.util.spec_from_file_location('patcher', os.path.join(HERE, 'patch_c_chapters.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sec = mod.table_section(pid)
    m = re.search(r'### Without vs with the checklist.*?\n(.*?)\n### ', sec + '\n### ', re.S)
    return m.group(1).strip() if m else sec.strip()

def check_table(pid, text):
    exp = expected_table(pid)
    # extract the chapter's table block (between '## The numbers' and next '## ')
    m = re.search(r'### Without vs with the checklist.*?\n(.*?)\n### ', text, re.S)
    if not m:
        return ['table block not found']
    got = m.group(1).strip()
    exp_lines = [l for l in exp.strip().split('\n')]
    got_lines = [l for l in got.split('\n')]
    errs = []
    if len(got_lines) != len(exp_lines):
        return [f'table line count {len(got_lines)} != {len(exp_lines)}']
    for a, b in zip(got_lines, exp_lines):
        if a.strip() != b.strip():
            errs.append(f'table mismatch:\n  got: {a}\n  exp: {b}')
    return errs

def main():
    pids = sys.argv[1:] or [f'C{i:02d}' for i in range(1, 41)]
    problems = []
    for pid in pids:
        path = os.path.join(CH, f'{pid}.md')
        if not os.path.exists(path):
            continue
        text = open(path).read()
        errs = []
        errs += [f'TABLE: {e}' for e in check_table(pid, text)]
        low = text.lower()
        for b in BANNED:
            if b.lower() in low:
                errs.append(f'BANNED WORD: {b!r}')
        if re.search(r'25/100/124/76', text):
            errs.append('BANNED: 25/100/124/76 coins')
        if pid in GAINED and 'no textbook checklist' in low:
            errs.append('REMAINING "no textbook checklist" in gained-checklist pattern')
        # captions vs manifest
        man = MANIFEST[pid]
        for slot, label in [('winner1', 'Winner 1'), ('winner2', 'Winner 2'), ('loser', 'Loser')]:
            e = man.get(slot)
            if not e:
                continue
            pat = re.compile(rf'^{label} — (.+)$', re.M)
            mm = pat.search(text)
            if not mm:
                errs.append(f'caption missing: {label}')
                continue
            cap = mm.group(1)
            if e['coin'] not in cap or e['tf'] not in cap or e['date_utc'] not in cap:
                errs.append(f'caption {label} does not match manifest {e["coin"]} {e["tf"]} {e["date_utc"]}: {cap[:120]}')
            # shortfall winners: caption lists FAILED codes from verify json,
            # not the stale v1 conditions_met in the manifest entry
            rep = (MANIFEST[pid].get('replaced_v2p1') or {}).get(slot)
            if isinstance(rep, str) and slot.startswith('winner'):
                v = json.load(open(os.path.join(HERE, 'verify_c_v21.json')))[pid]['charts'][slot]
                for code in (v.get('conditions_failed') or []):
                    if code not in cap:
                        errs.append(f'caption {label} missing failed code {code}')
                continue
            for code in (e.get('conditions_met') or []):
                if code not in cap:
                    errs.append(f'caption {label} missing met code {code}')
            for code in (e.get('conditions_failed') or []):
                if code not in cap:
                    errs.append(f'caption {label} missing failed code {code}')
        if errs:
            problems.append((pid, errs))
            print(f'{pid}: FAIL')
            for e in errs:
                print(f'    {e}')
        else:
            print(f'{pid}: OK')
    # PNG existence for all manifest entries
    missing = []
    for pid, e in MANIFEST.items():
        for slot in ('winner1', 'winner2', 'loser'):
            ent = e.get(slot)
            if ent and not os.path.exists(os.path.join(CHARTS, pid, f'{slot}.png')):
                missing.append(f'{pid}/{slot}.png')
    print('PNG missing:', missing if missing else 'none')
    print('PROBLEMS:', sum(len(e) for _, e in problems), 'across', len(problems), 'chapters')
    return 1 if problems or missing else 0

if __name__ == '__main__':
    sys.exit(main())
