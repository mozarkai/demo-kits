#!/usr/bin/env python3
"""Build the three shareable pages from this run: video hub, downloads page, outline deck.

  python3 tools/build_pages.py                      build everything into run/site/
  python3 tools/build_pages.py --set hubUrl=... --set deckUrl=... --set filesUrl=... --set prdUrl=...
                                                    record published links, then build again
  python3 tools/build_pages.py --assets run/site/deck/assets.json
                                                    swap deck stills for uploaded asset URLs

Needs: run/state.json (counts, heroes, review), run/videos/*.mp4, run/rec/*, run/demo-fi-<run>.json,
run/review.csv (created here on first build with an empty our_review column for you to fill).
Outputs: run/site/hub/, run/site/files/, run/site/deck/project/, plus run/site/*-publish.json
(the `files` map to pass to the Artifact tool for each page).
"""
import sys, os, json, re, csv, shutil, subprocess, zipfile, datetime, pathlib, html
sys.path.insert(0, os.path.dirname(__file__))
from common import KIT, RUN, CFG, state, save_state

args = sys.argv[1:]
for i, a in enumerate(args):
    if a == '--set':
        k, v = args[i + 1].split('=', 1); save_state(**{k: v})
S = state()
SITE = RUN / 'site'; SITE.mkdir(exist_ok=True)
VID = RUN / 'videos'
run_id = S['demoRunId']
fi = json.loads((RUN / f'demo-fi-{run_id}.json').read_text())
esc = html.escape

def dur(name):
    p = VID / f'{name}.mp4'
    if not p.exists(): return '–'
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout or 0)
    return f'{int(d // 60)}:{int(round(d % 60)):02d}'
def secs(name):
    p = VID / f'{name}.mp4'
    if not p.exists(): return 0
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout or 0)
NAMES = ['1-gather-prd-to-requirements', '2-design-requirements-to-test-cases', '3-execute-ci-run-and-upload', '4a-analyse-run-overview'] + \
        [h['video'] for h in CFG['heroes']] + ['4g-analyse-human-review']

# ---- review.csv (you fill our_review: right / partly / wrong, and our_note) ----
LABEL = {'PRODUCT_BUG': 'Product bug', 'TEST_SCRIPT_ERROR': 'Test script', 'UI_ISSUE': 'UI issue', 'ENVIRONMENT_ISSUE': 'Environment', 'NETWORK_ISSUE': 'Network', 'TEST_DATA_ISSUE': 'Test data'}
rv_path = RUN / 'review.csv'
an = sorted(fi['analyses'], key=lambda a: int(a['testCaseReadableId'].split('-')[1]))
if not rv_path.exists():
    with open(rv_path, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['test_case', 'title', 'category', 'subcategory', 'confidence_pct', 'ambiguous', 'primary_cause', 'our_review', 'our_note'])
        for a in an:
            v = a['verdict']; w.writerow([a['testCaseReadableId'], a['testCaseTitle'], v['category'], v.get('subcategory', ''), round(v['confidence'] * 100), v.get('ambiguous', False), v['primaryCause'], '', ''])
    print('CREATED run/review.csv: fill our_review (right/partly/wrong) and our_note for every row, then build again.')
rows = list(csv.DictReader(open(rv_path)))
filled = [r for r in rows if r['our_review'].strip()]
tally = {k: sum(1 for r in rows if r['our_review'].strip().lower() == k) for k in ('right', 'partly', 'wrong')}
review_tally = f"{tally['right']} right, {tally['partly']} partly right, {tally['wrong']} wrong" if len(filled) == len(rows) else 'review not finished'
if len(filled) != len(rows): print(f'WARN review.csv: {len(rows) - len(filled)} rows still have no our_review')

cats = {}
for a in an: cats[a['verdict']['category']] = cats.get(a['verdict']['category'], 0) + 1
pb, ts = cats.get('PRODUCT_BUG', 0), cats.get('TEST_SCRIPT_ERROR', 0)
avg = round(sum(a['verdict']['confidence'] for a in an) / len(an) * 100) if an else 0
oth = len(an) - pb - ts
fi_summary = f"{pb} product bugs and {ts} test-script issues" + (f" ({oth} other)" if oth else '') + f", {avg}% average confidence"
total_s = sum(secs(n) for n in NAMES)
rvw = S.get('review', {})
ctx = dict(orgName=S['orgName'], appName=S['appName'], demoProjectName=S['demoProjectName'], reqCount=S.get('reqCount'), tcCount=S.get('tcCount'),
           total=S.get('scenarioCount'), passed=S.get('passedCount'), failed=S.get('failedCount'), runTr=S.get('demoRunTr'),
           jobCount=len(S.get('designJobs') or []), pb=pb, ts=ts, avg=avg, fiSummary=fi_summary, reviewTally=review_tally,
           date=datetime.date.today().strftime('%-d %b %Y'), tcmHost=CFG['tcmUrl'].replace('https://', ''), autHost=CFG['appUnderTest']['url'].replace('https://', ''),
           autBuild=CFG['appUnderTest']['build'], hubUrl=S.get('hubUrl', '#'), deckUrl=S.get('deckUrl', '#'), filesUrl=S.get('filesUrl', '#'),
           filesUrlShort=S.get('filesUrl', '').replace('https://', ''), prdUrl=S.get('prdUrl', CFG['prd']['referenceArtifact']),
           runUrl=f"{CFG['tcmUrl']}/test-runs/{run_id}?orgId={S['orgId']}&appId={S['appId']}&projectId={S['demoProjectId']}",
           prdName=pathlib.Path(S.get('prdPath', CFG['prd']['requirementsOnly'])).name,
           durTotal=f"{round(total_s / 60 * 2) / 2:g} minutes".replace('.5', '½'), **{k: v for k, v in rvw.items()})
for key, n in zip(['1', '2', '3', '4a', '4b', '4c', '4d', '4e', '4f', '4g'], NAMES): ctx['dur' + key] = dur(n)
ctx['dur4bf'] = f"{int(sum(secs(h['video']) for h in CFG['heroes']) // 60)}:{int(sum(secs(h['video']) for h in CFG['heroes']) % 60):02d}"
SHORT = {'backend': 'Search for “C++”', 'link': 'Footer “Help & support”', 'data': 'Search with spaces', 'video': 'Play a lesson video', 'logic': 'Lesson ticked without watching'}
for h in CFG['heroes']:
    hh = (S.get('heroes') or {}).get(h['key'], {}); k = h['key']
    sub = (hh.get('subcategory') or '').replace('_', ' ')
    ctx.update({f'h_{k}_tc': hh.get('tc', '?'), f'h_{k}_title': hh.get('title', ''), f'h_{k}_conf': hh.get('confidence', '?'),
                f'h_{k}_short': SHORT[k], f'h_{k}_cause': hh.get('cause', ''),
                f'h_{k}_verdict': f"{hh.get('categoryLabel', '?')} · {sub} · {hh.get('confidence', '?')}%",
                f'h_{k}_verdictLine': f"{hh.get('tc', '?')} · {hh.get('categoryLabel', '?')} · {sub} · {hh.get('confidence', '?')}%" + (' · ambiguous' if hh.get('ambiguous') else '')})
rel = (S.get('heroes') or {}).get('backend', {}).get('related') or []
ctx['h_backend_related'] = ' '.join(f"{r['tc']} gets the same verdict at {r['confidence']}%." for r in rel)

def fill(t):
    return re.sub(r'\{([A-Za-z0-9_]+)\}', lambda m: esc(str(ctx[m.group(1)])) if m.group(1) in ctx and ctx[m.group(1)] is not None else m.group(0), t)
def check(name, t):
    left = sorted(set(re.findall(r'\{(?:h_|img_|dur|reqCount|tcCount|runTr|rightTc|wrongTc)[A-Za-z0-9_]*\}', t)))
    if left: print('WARN', name, 'unfilled:', ' '.join(left))

# ---- video hub ----
hub = SITE / 'hub'; (hub / 'v').mkdir(parents=True, exist_ok=True)
pub = {}
for n in NAMES:
    p = VID / f'{n}.mp4'
    if not p.exists(): print('WARN missing video', n); continue
    shutil.copy(p, hub / 'v' / p.name)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{secs(n) * 0.45:.1f}', '-i', str(p), '-frames:v', '1', '-q:v', '4', str(hub / 'v' / f'{n}.jpg')], check=True)
    pub[f'v/{n}.mp4'] = f'v/{n}.mp4'; pub[f'v/{n}.jpg'] = f'v/{n}.jpg'
t = fill((KIT / 'templates/hub.html').read_text()); check('hub', t)
(hub / 'index.html').write_text(t)
(SITE / 'hub-publish.json').write_text(json.dumps({'file_path': str(hub / 'index.html'), 'root': str(hub), 'files': pub}, indent=1))

# ---- downloads page ----
fs_ = SITE / 'files'; shutil.rmtree(fs_, ignore_errors=True); (fs_ / 'files').mkdir(parents=True)
F = fs_ / 'files'; bundles = {}
def put(src, dest, bundle=None, arc=None):
    d = F / dest; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, d)
    if bundle: bundles.setdefault(bundle, []).append([dest, arc or dest.split('/', 1)[-1]])
prd = KIT / S.get('prdPath', CFG['prd']['requirementsOnly']); put(prd, prd.name)
for i, f in enumerate(sorted((KIT / CFG['screens']).iterdir())):
    if f.suffix.lower() in ('.webp', '.png', '.jpg', '.jpeg'): put(f, f'screens/{f.name}', 'ai-author-screenshots.zip', f.name)
for f in ['package.json', 'package-lock.json', 'playwright.demo.config.ts', 'README.md']:
    if (KIT / 'suite' / f).exists(): put(KIT / 'suite' / f, f'suite/{f}', 'playwright-suite.zip', f)
for sub in ['steps', 'support', 'demo/features', '.github']:
    for f in (KIT / 'suite' / sub).rglob('*'):
        if f.is_file(): rel = f.relative_to(KIT / 'suite'); put(f, f'suite/{rel}', 'playwright-suite.zip', str(rel))
rep = KIT / 'suite/demo/reports'
put(rep / 'results.json', 'results/results.json', 'playwright-results.zip', 'results.json')
put(rep / 'junit.xml', 'results/junit.xml', 'playwright-results.zip', 'junit.xml')
put(RUN / 'run-log.txt', 'results/run-log.txt', 'playwright-results.zip', 'run-log.txt')
# evidence for failures, from results.json
import base64
res = json.loads((rep / 'results.json').read_text())
def walk(s, out):
    for x in s.get('suites', []): walk(x, out)
    for sp in s.get('specs', []):
        for t_ in sp['tests']:
            r = t_['results'][-1] if t_['results'] else None
            if r and r['status'] != 'passed': out.append((sp['title'], r))
fails = []
for s_ in res['suites']: walk(s_, fails)
tmp = RUN / 'tmp-ev'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
for title, r in fails:
    tc = (re.match(r'(TC-\d+)', title) or [None, 'scenario'])[1]; d = tmp / tc; d.mkdir(exist_ok=True)
    (d / 'error.txt').write_text(title + '\n\n' + '\n\n'.join(re.sub(r'\x1b\[[0-9;]*m', '', e.get('message', '')) for e in r.get('errors', [])))
    for a in r['attachments']:
        n = a['name']
        if 'body' in a: (d / n).write_bytes(base64.b64decode(a['body']))
        elif a.get('path') and os.path.exists(a['path']):
            pth = a['path']
            if pth.endswith('.png'):
                m = re.match(r'step (\d+)', n); out = d / (f"step-{int(m.group(1)):02d}.jpg" if m else 'final-screenshot.jpg')
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', pth, '-vf', "scale='min(1440,iw)':-2", '-q:v', '5', str(out)])
            elif pth.endswith('.har'): shutil.copy(pth, d / 'network.har')
            elif n == 'error-context': shutil.copy(pth, d / 'error-context.md')
for f in sorted(tmp.rglob('*')):
    if f.is_file(): rel = f.relative_to(tmp); put(f, f'evidence/{rel}', 'failure-evidence.zip', str(rel))
shutil.rmtree(tmp)
put(RUN / f'demo-fi-{run_id}.json', 'failure-intelligence.json')
put(rv_path, 'verdict-review.csv')
# TCM exports as CSV
R = json.loads((RUN / 'demo-requirements.json').read_text()); T = json.loads((RUN / 'demo-testcases.json').read_text())
def clean(x):
    x = re.sub(r'</li>', '\n', x or ''); return html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
with open(F / 'tcm-requirements.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'title', 'description', 'type', 'priority', 'acceptance_criteria'])
    for r in R: w.writerow([r['readableId'], r['title'], clean(r.get('descriptionText') or r.get('description')), r.get('type'), r.get('priority'), clean(r.get('useCases') if isinstance(r.get('useCases'), str) else '')])
with open(F / 'tcm-test-cases.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'title', 'covers', 'steps'])
    for t_ in T: w.writerow([t_['tc'], t_['title'], '; '.join(t_['covers']), '\n'.join(f"{s['n']}. {s['action']}" + (f" → {s['expected']}" if s.get('expected') not in (None, '', '-') else '') for s in t_['steps'])])
(F / 'bundles.json').write_text(json.dumps(bundles))
cls = {'right': 'right', 'partly': 'partly', 'wrong': 'wrong'}
vrows = '\n'.join(f"    <tr><td class=\"id\">{esc(r['test_case'])}</td><td>{esc(LABEL.get(r['category'], r['category']))} · {esc(r['subcategory'].replace('_', ' '))}</td><td>{r['confidence_pct']}%</td>"
                  f"<td><span class=\"tag {cls.get(r['our_review'].strip().lower(), '')}\">{esc(r['our_review'] or '–')}</span></td><td>{esc(r['our_note'])}</td></tr>" for r in rows)
ctx['verdictRows'] = '%%VROWS%%'
t = fill((KIT / 'templates/files.html').read_text()).replace('%%VROWS%%', vrows); check('files', t)
(fs_ / 'index.html').write_text(t)
SERVED = {'.css', '.json', '.txt', '.md', '.csv', '.xml', '.svg', '.png', '.jpg', '.jpeg', '.webp'}
fmap = {}
for f in sorted(F.rglob('*')):
    if not f.is_file(): continue
    rel = 'files/' + str(f.relative_to(F))
    fmap[rel] = rel if f.suffix.lower() in SERVED else {'from': rel, 'contentType': 'application/json' if f.suffix == '.har' else 'text/plain'}
if len(fmap) > 250: print(f'WARN downloads page has {len(fmap)} files; publish in two calls (the tool takes 255 per call)')
(SITE / 'files-publish.json').write_text(json.dumps({'file_path': str(fs_ / 'index.html'), 'root': str(fs_), 'capabilities': {'downloads': True}, 'files': fmap}, indent=1))

# ---- deck ----
dk = SITE / 'deck' / 'project'; (dk / 'slides').mkdir(parents=True, exist_ok=True); st = SITE / 'deck' / 'stills'; st.mkdir(exist_ok=True)
shutil.copy(KIT / 'templates/deck/deck.css', dk / 'deck.css')
def marks(rec): p = RUN / 'rec' / rec / 'markers.json'; return json.loads(p.read_text()) if p.exists() else []
def grab(rec, label, off, name):
    m = next((x for x in marks(rec) if x['label'].startswith('SCENE ' + label)), None)
    raw = RUN / 'rec' / rec / 'raw.webm'
    if not m or not raw.exists(): print('WARN no still', name); return
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f"{m['t'] + off:.1f}", '-i', str(raw), '-frames:v', '1', '-vf', 'crop=1440:810:0:0', str(st / f'{name}.png')], check=True)
grab('gather', 'Review proposed requirements', 4, 'gather'); grab('design-1', 'Open a test case', 6, 'design')
grab('execute', 'Review matching', 3, 'execute'); grab('review', 'Correction options', 1.5, 'review')
for h in CFG['heroes']: grab('hero-' + h['key'], 'Overview', 5, 'hero-' + h['key'])
IMG = {'img_gather_1': 'gather', 'img_design_1': 'design', 'img_execute_1': 'execute', 'img_review_1': 'review', 'img_p1_1': 'hero-backend',
       'img_p25_1': 'hero-link', 'img_p25_2': 'hero-data', 'img_p25_3': 'hero-video', 'img_p25_4': 'hero-logic'}
amap = {}
if '--assets' in args: amap = json.loads(pathlib.Path(args[args.index('--assets') + 1]).read_text())
for k, v in IMG.items(): ctx[k] = amap.get(v, f'stills/{v}.png')
ORDER = ['cover', 'story', 'setup', 'gather', 'design', 'execute', 'analyse', 'problems', 'p1', 'p25', 'review', 'runbook', 'close',
         'prereq', 'code-scenario', 'code-evidence', 'code-config', 'files']
for n in ORDER:
    t = fill((KIT / f'templates/deck/slides/{n}.html').read_text()); check('slide ' + n, t)
    (dk / 'slides' / f'{n}.html').write_text(t)
deck = {'v': 5, 'lists': 'css', 'format': {'v': 1, 'shared': ['project/deck.css']}, 'title': 'STLC with Failure Intelligence: Demo Outline', 'order': ORDER,
        'sections': {'s0': {'description': 'What the demo shows and the setup behind it', 'start': 'cover'},
                     's1': {'description': 'Gather, Design and Execute', 'start': 'gather'},
                     's2': {'description': 'Analyse: Failure Intelligence on real failures', 'start': 'analyse'},
                     's3': {'description': 'How to run the demo', 'start': 'runbook'},
                     's4': {'description': 'Appendix: environment, Playwright code and files', 'start': 'prereq'}},
        'cover': 'cover',
        'faces': {'poppins': {'family': 'Poppins', 'href': 'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap'},
                  'jetbrains-mono': {'family': 'JetBrains Mono', 'href': 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap'}}}
(dk / 'deck.json').write_text(json.dumps(deck, indent=1))
(SITE / 'deck-publish.json').write_text(json.dumps({'root': str(SITE / 'deck'), 'file_path': str(dk / 'deck.json'),
    'files': {'project/deck.css': 'project/deck.css', **{f'project/slides/{n}.html': f'project/slides/{n}.html' for n in ORDER}},
    'stills_to_upload': sorted(str(p) for p in st.glob('*.png'))}, indent=1))
save_state(reviewTally=review_tally)
print('BUILT run/site/hub, run/site/files, run/site/deck  ·', fi_summary, '·', review_tally)
