#!/usr/bin/env python3
"""Run every AI Author design job in run/state.json designJobs, one scene per job.
If a job fails (the AI Author shows "Something went wrong" three times), split it into single-requirement
jobs and run those; a single requirement that still fails is reported as SKIPPED.

  python3 tools/design_jobs.py sandbox|demo [--from N] [--video-first NAME] [--prefix sb-design]

--video-first NAME records job 1 with video as run/rec/NAME (the demo's "design-1"); all others run --no-video.
Needs node on PATH.
"""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(__file__))
from common import KIT, RUN, state, save_state

which = sys.argv[1]; a = sys.argv
start = int(a[a.index('--from') + 1]) if '--from' in a else 1
video_first = a[a.index('--video-first') + 1] if '--video-first' in a else None
prefix = a[a.index('--prefix') + 1] if '--prefix' in a else ('sb-design' if which == 'sandbox' else 'design')
proj = ['--project', 'sandbox'] if which == 'sandbox' else []

def run(job, name, video):
    cmd = ['node', 'browser/rec.js', 'browser/scenes/design.js', name, *proj, '--job', str(job)] + ([] if video else ['--no-video'])
    t = time.time()
    with open(RUN / f'{name}.log', 'w') as log:
        rc = subprocess.run(cmd, cwd=KIT, stdout=log, stderr=subprocess.STDOUT).returncode
    out = (RUN / f'{name}.log').read_text()
    prop = [l for l in out.splitlines() if l.startswith('PROPOSAL') or l.startswith('MISSING')]
    print(f'job {job} ({name}) rc={rc} {round(time.time() - t)}s', ' '.join(prop), flush=True)
    return rc

jobs = state()['designJobs']; skipped = []
j = start
while j <= len(jobs):
    ids = jobs[j - 1]
    video = bool(video_first) and j == start
    name = video_first if video else f'{prefix}-{j}'
    rc = run(j, name, video)
    if rc != 0 and 'INSUFFICIENT_CREDITS' in (RUN / f'{name}.log').read_text():
        print('STOP INSUFFICIENT_CREDITS: the org is out of AI credits; ask an org admin to top up, then re-run with --from', j, flush=True)
        save_state(designJobs=jobs); sys.exit(3)
    if rc != 0:
        if len(ids) > 1:
            singles = [[i] for i in ids]
            jobs = jobs + singles; save_state(designJobs=jobs)
            print(f'  job {j} failed: split into jobs {len(jobs) - len(singles) + 1}..{len(jobs)}', flush=True)
        else:
            skipped += ids; print('  SKIPPED', ids[0], flush=True)
    j += 1
print('DONE', len(jobs), 'jobs', ('SKIPPED ' + ','.join(skipped)) if skipped else '')
save_state(designSkipped=skipped)
