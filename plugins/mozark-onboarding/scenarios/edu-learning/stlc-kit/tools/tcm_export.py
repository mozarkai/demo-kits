#!/usr/bin/env python3
"""Export what the project holds now.

  python3 tools/tcm_export.py sandbox|demo [requirements] [testcases] [runs] [fi RUN_ID]

Writes run/<project>-requirements.json, -testcases.json, -runs.json, -fi-<run>.json and prints counts.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import tcm, state, RUN, die_if_error

which = sys.argv[1]; what = sys.argv[2:] or ['requirements', 'testcases', 'runs']
s = state(); pid = s['sandboxProjectId'] if which == 'sandbox' else s['demoProjectId']
P = f"projectId={pid}&orgId={s['orgId']}"

def all_pages(path):
    out, page = [], 1
    while True:
        r = die_if_error(tcm('GET', f'{path}?{P}&page={page}&limit=100&sortBy=createdAt&sortOrder=ASC'), path)
        d = r.get('data', []); out += d
        if len(d) < 100: return out
        page += 1

num = lambda x: int(x['readableId'].split('-')[1])
i = 0
while i < len(what):
    w = what[i]
    if w == 'requirements':
        R = sorted(all_pages('/api/requirements'), key=num)
        (RUN / f'{which}-requirements.json').write_text(json.dumps(R, indent=0))
        print('requirements', len(R))
    elif w == 'testcases':
        from concurrent.futures import ThreadPoolExecutor
        L = sorted(all_pages('/api/testcases'), key=num)
        def detail(x):
            r = tcm('GET', f"/api/testcases/{x['_id']}?{P}")
            return r.get('data', r) if 'error' not in r else x
        with ThreadPoolExecutor(8) as ex: T = list(ex.map(detail, L))
        slim = [{'id': t['_id'], 'tc': t['readableId'], 'title': t['title'],
                 'covers': sorted({l['readableId'] for l in t.get('linkedWorkItems') or [] if l.get('type') == 'Requirement'}),
                 'steps': [{'n': st['stepNumber'], 'action': st['action'], 'data': st.get('data'), 'expected': st.get('expectedResult')} for st in t.get('testSteps') or []]}
                for t in T]
        (RUN / f'{which}-testcases.json').write_text(json.dumps(slim, indent=1))
        print('testcases', len(T))
    elif w == 'runs':
        Rn = all_pages('/api/testruns')
        (RUN / f'{which}-runs.json').write_text(json.dumps([{'id': r['_id'], 'tr': r['readableId'], 'status': r.get('status'), 'name': r.get('name'), 'tests': len(r.get('testCases') or [])} for r in Rn], indent=1))
        for r in Rn: print('run', r['readableId'], r['_id'], r.get('status'), len(r.get('testCases') or []))
    elif w == 'fi':
        run = what[i + 1]; i += 1
        r = die_if_error(tcm('GET', f'/api/v1/failure-intelligence/runs/{run}?{P}'), 'failure intelligence')
        (RUN / f'{which}-fi-{run}.json').write_text(json.dumps(r, indent=1))
        an = r.get('analyses', [])
        print('fi', r.get('counts'), 'pending', len(r.get('pending', [])), 'reanalysis', len(r.get('reanalysis', [])))
        for a in sorted(an, key=lambda a: int(a['testCaseReadableId'].split('-')[1])):
            v = a['verdict']; print(f"  {a['testCaseReadableId']:7} {v['category']:17} {v.get('subcategory',''):22} {round(v['confidence']*100):3}% {a['testCaseId']} | {v['primaryCause'][:100]}")
    i += 1
