#!/usr/bin/env python3
"""Run the BDD suite locally (the CI step), then package the report for TCM.

  python3 tools/run_suite.py [--workers 4] [--grep TEXT]

Needs Node 20+ on PATH. Installs the suite's packages on first run.
Outputs: suite/demo/reports/{results.json,junit.xml,html/}, run/report.zip (zip root = html/),
run/run-log.txt and run/term.html (the CI console replay for the Execute video).
Saves scenarioCount, passedCount, failedCount in run/state.json.
"""
import sys, os, json, subprocess, shutil, zipfile, re, pathlib
sys.path.insert(0, os.path.dirname(__file__))
from common import KIT, RUN, CFG, save_state

SUITE = KIT / 'suite'
args = sys.argv[1:]
workers = args[args.index('--workers') + 1] if '--workers' in args else '4'
node = shutil.which('node')
if not node: sys.exit('NODE_MISSING: install Node.js 22 (see START.md, "Tools").')
v = subprocess.run([node, '-v'], capture_output=True, text=True).stdout.strip()
if int(v.lstrip('v').split('.')[0]) < 20: sys.exit(f'NODE_TOO_OLD: {v}; Playwright 1.64 needs Node 20 or newer.')
npx = shutil.which('npx')
if not (SUITE / 'node_modules' / '@playwright' / 'test').exists():
    print('Installing suite packages (first run)…')
    subprocess.run(['npm', 'ci'], cwd=SUITE, check=True)
for d in ('demo/reports', 'demo/test-results', '.features-gen-demo'):
    shutil.rmtree(SUITE / d, ignore_errors=True)
subprocess.run([npx, 'bddgen', '--config', 'playwright.demo.config.ts'], cwd=SUITE, check=True)
cmd = [npx, 'playwright', 'test', '--config', 'playwright.demo.config.ts', '--workers', workers]
if '--grep' in args: cmd += ['--grep', args[args.index('--grep') + 1]]
env = dict(os.environ, BASE_URL=CFG['appUnderTest']['url'], FORCE_COLOR='0')
log = open(RUN / 'run-log.txt', 'w')
p = subprocess.run(cmd, cwd=SUITE, env=env, stdout=log, stderr=subprocess.STDOUT)
log.close()

res = json.loads((SUITE / 'demo/reports/results.json').read_text())
st = res.get('stats', {})
passed, failed = st.get('expected', 0), st.get('unexpected', 0) + st.get('flaky', 0)
total = passed + failed + st.get('skipped', 0)
fails = []
def walk(s):
    for x in s.get('suites', []): walk(x)
    for sp in s.get('specs', []):
        for t in sp['tests']:
            if t['results'] and t['results'][-1]['status'] != 'passed': fails.append(sp['title'])
for s in res['suites']: walk(s)
(RUN / 'failed.json').write_text(json.dumps(sorted(fails, key=lambda x: int(re.match(r'TC-(\d+)', x).group(1)) if re.match(r'TC-(\d+)', x) else 0), indent=1))

zp = RUN / 'report.zip'
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    base = SUITE / 'demo/reports'
    for f in (base / 'html').rglob('*'):
        if f.is_file(): z.write(f, f.relative_to(base))
subprocess.run([sys.executable, str(KIT / 'tools/build_term.py'), str(RUN / 'run-log.txt'), str(RUN / 'term.html'), str(total)], check=True)
save_state(scenarioCount=total, passedCount=passed, failedCount=failed)
print(f'RESULT total={total} passed={passed} failed={failed}  report.zip={zp.stat().st_size/1e6:.1f} MB')
for f in fails: print('  FAILED', f)
if zp.stat().st_size > 200e6: print('WARN report.zip is large; TCM upload may be slow.')
