#!/usr/bin/env python3
"""Attach Failure Intelligence verdicts to the hero failures and choose the review pair.

  python3 tools/pick_heroes.py RUN_ID [--right TC-n] [--wrong TC-n --wrong-category "Test script issue"]

Needs run/demo-fi-<run>.json (tools/wait_fi.py demo RUN_ID) and heroes from map_suite.py --apply.
--right: a verdict that correctly blames the test (default: highest-confidence TEST_SCRIPT_ERROR).
--wrong: a verdict you checked and found wrong (no default: you must look at the evidence first).
Prints which heroes failed as expected. Saves heroes + review in run/state.json.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import RUN, state, save_state, CFG

run = sys.argv[1]; a = sys.argv
fi = json.loads((RUN / f'demo-fi-{run}.json').read_text())
by_tc = {x['testCaseReadableId']: x for x in fi['analyses']}
s = state(); heroes = s.get('heroes', {})
LABEL = {'PRODUCT_BUG': 'Product bug', 'TEST_SCRIPT_ERROR': 'Test script issue', 'UI_ISSUE': 'UI issue',
         'ENVIRONMENT_ISSUE': 'Environment issue', 'NETWORK_ISSUE': 'Network issue', 'TEST_DATA_ISSUE': 'Test data issue'}
ok = True
for h in CFG['heroes']:
    k = h['key']; hh = heroes.get(k)
    if not hh: print(f'HERO_UNMAPPED {k}: no test case mapped (see START.md, "When a hero is missing")'); ok = False; continue
    x = by_tc.get(hh['tc'])
    if not x: print(f'HERO_PASSED {k}: {hh["tc"]} did not fail in this run; is the bug fixed? ({h["bug"]})'); ok = False; continue
    v = x['verdict']
    hh.update(testCaseId=x['testCaseId'], category=v['category'], categoryLabel=LABEL.get(v['category'], v['category'].title()),
              subcategory=v.get('subcategory', ''), confidence=round(v['confidence'] * 100), ambiguous=v.get('ambiguous', False),
              cause=v['primaryCause'])
    if k == 'backend':
        hh['related'] = [{'tc': t, 'confidence': round(by_tc[t]['verdict']['confidence'] * 100), 'title': by_tc[t]['testCaseTitle']}
                         for t in by_tc if t != hh['tc'] and by_tc[t]['verdict'].get('subcategory') == v.get('subcategory')
                         and any(r in by_tc[t]['testCaseTitle'].lower() for r in h.get('related', []))]
        hh['related'].sort(key=lambda r: int(r['tc'].split('-')[1]))
    flag = '' if v['category'] == 'PRODUCT_BUG' else '  <-- expected PRODUCT_BUG, check the evidence'
    print(f"HERO {k:8} {hh['tc']:7} {v['category']} {v.get('subcategory','')} {hh['confidence']}%{flag}")

def pick(tc):
    x = by_tc.get(tc)
    if not x: sys.exit(f'{tc} has no verdict in this run')
    return x
right = pick(a[a.index('--right') + 1]) if '--right' in a else max(
    [x for x in fi['analyses'] if x['verdict']['category'] == 'TEST_SCRIPT_ERROR'] or [None], key=lambda x: x['verdict']['confidence'] if x else 0)
review = {}
if right:
    review.update(rightTc=right['testCaseReadableId'], rightTestCaseId=right['testCaseId'], rightConfidence=round(right['verdict']['confidence'] * 100),
                  rightCause=right['verdict']['primaryCause'], rightSub=right['verdict'].get('subcategory', ''))
    print('REVIEW right', right['testCaseReadableId'], right['verdict']['category'], review['rightConfidence'], '%')
if '--wrong' in a:
    w = pick(a[a.index('--wrong') + 1])
    review.update(wrongTc=w['testCaseReadableId'], wrongTestCaseId=w['testCaseId'], wrongConfidence=round(w['verdict']['confidence'] * 100),
                  wrongCategory=LABEL.get(w['verdict']['category'], w['verdict']['category']), wrongCause=w['verdict']['primaryCause'],
                  correctCategoryLabel=a[a.index('--wrong-category') + 1] if '--wrong-category' in a else 'Test script')
    print('REVIEW wrong', w['testCaseReadableId'], w['verdict']['category'], review['wrongConfidence'], '%')
else:
    print('REVIEW wrong: not chosen yet. Candidates (product-bug verdicts outside the heroes, lowest confidence first):')
    hero_tcs = {h.get('tc') for h in heroes.values()}
    for x in sorted([x for x in fi['analyses'] if x['verdict']['category'] == 'PRODUCT_BUG' and x['testCaseReadableId'] not in hero_tcs],
                    key=lambda x: x['verdict']['confidence'])[:8]:
        print(f"   {x['testCaseReadableId']:7} {round(x['verdict']['confidence']*100)}% {x['testCaseTitle'][:60]} | {x['verdict']['primaryCause'][:90]}")
save_state(heroes=heroes, review=review, demoRunId=run)
print('READY' if ok and 'wrongTc' in review else 'NOT_READY')
