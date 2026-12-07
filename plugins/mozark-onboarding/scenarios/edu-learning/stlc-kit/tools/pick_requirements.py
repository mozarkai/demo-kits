#!/usr/bin/env python3
"""Split the project's requirements into AI Author jobs of at most 50, hero behaviours first.

  python3 tools/pick_requirements.py sandbox|demo [--size 15] [--skip REQ-1,REQ-2]
Needs run/<project>-requirements.json (tools/tcm_export.py <project> requirements).
Saves designJobs in run/state.json and prints them.
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
from common import CFG, RUN, save_state
which = sys.argv[1]
R = json.loads((RUN / f'{which}-requirements.json').read_text())
text = lambda r: (r['title'] + ' ' + (r.get('descriptionText') or r.get('description') or '')).lower()
first = []
for h in CFG['heroes']:
    for r in R:
        if re.search(h['requirement'], text(r), re.I) and r['readableId'] not in first:
            first.append(r['readableId'])
rest = [r['readableId'] for r in R if r['readableId'] not in first]
ids = first + rest
# REHEARSAL FIX: 50-requirement AI Author jobs failed on preprod ("Something went wrong"); 5 worked in 30 s.
# Job size is now configurable: --size N (default 15).
SIZE = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 15
skip = set(sys.argv[sys.argv.index('--skip') + 1].split(',')) if '--skip' in sys.argv else set()
ids = [i for i in ids if i not in skip]
jobs = [ids[i:i + SIZE] for i in range(0, len(ids), SIZE)]
save_state(designJobs=jobs)
print(f'{len(R)} requirements, {len(first)} linked to hero behaviours, {len(jobs)} jobs:')
for i, j in enumerate(jobs, 1): print(f'  job {i}: {len(j)} -> {",".join(j)}')
