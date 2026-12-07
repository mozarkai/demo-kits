#!/usr/bin/env python3
"""Wait until Failure Intelligence has a verdict for every failure in a run.

  python3 tools/wait_fi.py sandbox|demo RUN_ID [--max-min 30] [--reanalyze]

Saves run/<project>-fi-<run>.json. Flags verdicts that look rule-based only (no AI step),
which happens when the user's default org has no agent credits (HTTP 402 in the UI).
--reanalyze asks TCM to analyse the run again (use after fixing the default org).
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(__file__))
from common import tcm, state, RUN, die_if_error, save_state

which, run = sys.argv[1], sys.argv[2]
mx = float(sys.argv[sys.argv.index('--max-min') + 1]) if '--max-min' in sys.argv else 30
s = state(); pid = s['sandboxProjectId'] if which == 'sandbox' else s['demoProjectId']
P = f"projectId={pid}&orgId={s['orgId']}"
if '--reanalyze' in sys.argv:
    print('reanalyze', json.dumps(tcm('POST', f'/api/v1/failure-intelligence/runs/{run}/analyze?{P}', {}))[:300])
    time.sleep(20)
end = time.time() + mx * 60
while True:
    r = die_if_error(tcm('GET', f'/api/v1/failure-intelligence/runs/{run}?{P}'), 'failure intelligence')
    pend = len(r.get('pending', [])) + len(r.get('reanalysis', []))
    c = r.get('counts', {})
    print(time.strftime('%H:%M:%S'), 'analysed', c.get('analysed'), 'of', c.get('failedAttempts'), 'pending', pend, flush=True)
    if not pend and c.get('analysed') and c.get('analysed') >= c.get('failedAttempts', 0): break
    if time.time() > end: sys.exit('FI_TIMEOUT: still pending after %d minutes' % mx)
    time.sleep(30)
(RUN / f'{which}-fi-{run}.json').write_text(json.dumps(r, indent=1))
an = r['analyses']
rule = [a for a in an if not a.get('modelUsed') and not a['verdict'].get('citedEvidenceIds')]
cats = {}
for a in an: cats[a['verdict']['category']] = cats.get(a['verdict']['category'], 0) + 1
avg = sum(a['verdict']['confidence'] for a in an) / len(an) if an else 0
print('CATEGORIES', cats, f'average confidence {avg:.0%}')
if rule:
    print(f'RULE_BASED_ONLY: {len(rule)} of {len(an)} verdicts have no AI step. Check the default org has agent credits (preflight --switch-default), then re-run with --reanalyze.')
if which == 'demo':
    save_state(fiCounts={'total': len(an), 'categories': cats, 'avgConfidence': round(avg * 100)})
for a in sorted(an, key=lambda a: int(a['testCaseReadableId'].split('-')[1])):
    v = a['verdict']; print(f"  {a['testCaseReadableId']:7} {v['category']:17} {v.get('subcategory',''):22} {round(v['confidence']*100):3}% {'amb' if v.get('ambiguous') else '   '} | {v['primaryCause'][:110]}")
