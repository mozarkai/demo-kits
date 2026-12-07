#!/usr/bin/env python3
"""Re-link the template BDD suite to the test cases the AI Author generated in this project.

  python3 tools/map_suite.py sandbox|demo [--min 0.55] [--apply]

Each template scenario is titled "TC-<old>: <old title>". This finds the most similar new
test case by title (one-to-one), then with --apply rewrites suite/demo/features/*.feature:
"TC-<new>: <new title>" and tags @TC-<new> @REQ-<covered>. Scenarios with no match are
removed and listed. Hero scenarios (see kit.json heroes) are reported separately.
Writes run/mapping.json. Without --apply it only prints the proposal.
"""
import sys, os, re, json, difflib, pathlib
sys.path.insert(0, os.path.dirname(__file__))
from common import CFG, RUN, KIT, save_state

which = sys.argv[1]; apply = '--apply' in sys.argv
MIN = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.5
TCS = json.loads((RUN / f'{which}-testcases.json').read_text())
FEAT = KIT / 'suite' / 'demo' / 'features'
TEMPLATE = KIT / 'suite' / 'demo' / 'features.template'
if not TEMPLATE.exists():
    import shutil; shutil.copytree(FEAT, TEMPLATE)        # keep the originals once

norm = lambda s: re.sub(r'[^a-z0-9+*() ]+', ' ', s.lower()).split()
def score(a, b):
    ta, tb = norm(a), norm(b)
    seq = difflib.SequenceMatcher(None, ' '.join(ta), ' '.join(tb)).ratio()
    jac = len(set(ta) & set(tb)) / max(1, len(set(ta) | set(tb)))
    return 0.6 * seq + 0.4 * jac

scen = []   # (file, old tc, old title, gherkin steps text)
for f in sorted(TEMPLATE.glob('*.feature')):
    for b in re.split(r'\n(?=[ \t]*@TC-\d+)', f.read_text())[1:]:
        m = re.search(r'Scenario: (TC-\d+): (.+)', b)
        steps = ' '.join(re.findall(r'^\s*(?:Given|When|Then|And|But) (.+)$', b, re.M))
        scen.append((f.name, m.group(1), m.group(2).strip(), steps))
tc_steps = [' '.join(f"{s['action']} {s.get('expected') or ''}" for s in tc['steps']) for tc in TCS]

HERO_OLD = {'backend': 'TC-1', 'link': 'TC-183', 'data': 'TC-178', 'video': 'TC-167', 'logic': 'TC-68'}
used_s, used_t, match = set(), set(), {}
# heroes first: the behaviour pattern in kit.json must match the new test case title
for h in CFG['heroes']:
    i = next((k for k, s in enumerate(scen) if s[1] == HERO_OLD[h['key']]), None)
    if i is None: continue
    cands = [(score(scen[i][2], tc['title']), j) for j, tc in enumerate(TCS) if re.search(h['testCase'], tc['title'], re.I) and j not in used_t]
    if cands:
        sc, j = max(cands); used_s.add(i); used_t.add(j); match[i] = (j, max(sc, 0.99))

pairs = sorted(((0.85 * score(s[2], tc["title"]) + 0.15 * score(s[3], tc_steps[j]), i, j)
                for i, s in enumerate(scen) for j, tc in enumerate(TCS)), reverse=True)
for sc, i, j in pairs:
    if sc < MIN: break
    if i in used_s or j in used_t: continue
    used_s.add(i); used_t.add(j); match[i] = (j, sc)

mapping, unmatched = [], []
for i, (fn, old, title, _) in enumerate(scen):
    if i in match:
        j, sc = match[i]; tc = TCS[j]
        mapping.append({'file': fn, 'old': old, 'oldTitle': title, 'new': tc['tc'], 'newTitle': tc['title'], 'testCaseId': tc['id'],
                        'req': (tc['covers'] or ['REQ-0'])[0], 'score': round(sc, 2)})
    else:
        unmatched.append({'file': fn, 'old': old, 'oldTitle': title})
MP = RUN / 'mapping.json'
if apply and MP.exists() and json.loads(MP.read_text()).get('reviewed'):
    j = json.loads(MP.read_text()); mapping, unmatched = j['mapped'], j['unmatched']
    print('Using the reviewed mapping in run/mapping.json')
else:
    MP.write_text(json.dumps({'reviewed': False, 'note': 'Check every pair (scenario intent must match the test case). Move pairs to unmatched or change new/newTitle/testCaseId/req, then set reviewed to true and run --apply.', 'mapped': mapping, 'unmatched': unmatched}, indent=1))

print(f'{len(mapping)} of {len(scen)} scenarios matched (min score {MIN}); {len(unmatched)} unmatched')
for m in sorted(mapping, key=lambda m: m['score'])[:12]:
    print(f"  low  {m['score']:.2f}  {m['old']:7} {m['oldTitle'][:55]:55} -> {m['new']:7} {m['newTitle'][:55]}")
heroes = {}
for key, old in HERO_OLD.items():
    m = next((x for x in mapping if x['old'] == old), None)
    print(f"  hero {key:8} {old:7} -> " + (f"{m['new']} {m['newTitle'][:60]} ({m['score']})" if m else 'NOT MATCHED'))
    if m: heroes[key] = {'tc': m['new'], 'title': m['newTitle'], 'testCaseId': m['testCaseId'], 'scenario': f"{m['new']}: {m['newTitle']}"}
for u in unmatched[:40]: print('  none', u['old'], u['oldTitle'][:80])

if apply:
    by_file = {}
    for m in mapping: by_file.setdefault(m['file'], {})[m['old']] = m
    drop = {(u['file'], u['old']) for u in unmatched}
    total = 0
    for f in sorted(TEMPLATE.glob('*.feature')):
        blocks = re.split(r'\n(?=[ \t]*@TC-\d+)', f.read_text())
        out = [blocks[0]]
        for b in blocks[1:]:
            old = re.search(r'@(TC-\d+)', b).group(1)
            if (f.name, old) in drop: continue
            m = by_file[f.name][old]
            b = re.sub(r'@TC-\d+ @REQ-\d+', f"@{m['new']} @{m['req']}", b, count=1)
            b = re.sub(r'Scenario: TC-\d+: .+', 'Scenario: ' + m['new'] + ': ' + m['newTitle'].replace('\n', ' '), b, count=1)
            out.append(b); total += 1
        (FEAT / f.name).write_text('\n'.join(out))
    save_state(heroes={**heroes}, scenarioCount=total, mappedFor=which)
    print(f'APPLIED: {total} scenarios written to suite/demo/features (originals kept in features.template)')
