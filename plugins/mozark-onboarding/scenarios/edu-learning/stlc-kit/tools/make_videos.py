#!/usr/bin/env python3
"""Turn recordings into the demo videos: cut lists from the scene markers, captions from
tools/captions.json filled with this run's numbers and verdicts, then tools/edit.py.

  python3 tools/make_videos.py [video-name ...]   (default: every video whose recording exists)
  python3 tools/make_videos.py --specs-only        (write run/specs/*.json to review, no render)

Recordings are read from run/rec/<name>/{raw.webm,markers.json}. Videos go to run/videos/.
"""
import sys, os, json, math, re, subprocess, string
sys.path.insert(0, os.path.dirname(__file__))
from common import KIT, RUN, CFG, state

S = state(); CAP = json.loads((KIT / 'tools/captions.json').read_text())
(RUN / 'specs').mkdir(exist_ok=True); (RUN / 'videos').mkdir(exist_ok=True)

class Safe(dict):
    def __missing__(self, k): return '{' + k + '}'
def fmt(t, ctx): return string.Formatter().vformat(t, (), Safe(ctx)) if t else t

fi = S.get('fiCounts', {}); cats = fi.get('categories', {})
pb, ts = cats.get('PRODUCT_BUG', 0), cats.get('TEST_SCRIPT_ERROR', 0)
others = fi.get('total', 0) - pb - ts
fi_summary = f"{pb} product bugs, {ts} test issues" + (f", {others} other" if others else '') + f", {fi.get('avgConfidence', 0)}% average confidence"
rv = S.get('review', {})
base = dict(appName=S.get('appName', ''), reqCount=S.get('reqCount', ''), tcCount=S.get('tcCount', ''),
            job1Count=len((S.get('designJobs') or [[]])[0]), total=S.get('scenarioCount', ''), passed=S.get('passedCount', ''),
            failed=S.get('failedCount', ''), runTr=S.get('demoRunTr', 'the run'), fiSummary=fi_summary,
            reviewTally=S.get('reviewTally', 'see the review table'), **rv)

def segments(markers, spec):
    ev = [m for m in markers if re.match(r'(SCENE|WAIT START|WAIT END|END|ERROR)', m['label'])]
    end_t = next((m['t'] for m in ev if m['label'].startswith(('END', 'ERROR'))), markers[-1]['t'] if markers else 0)
    segs, cur_scene, i = [], '', 0
    def cap_for(label, table):
        for k, v in table.items():
            if label.startswith(k): return v
        return None
    while i < len(ev):
        m = ev[i]; lab = m['label']
        nxt = ev[i + 1]['t'] if i + 1 < len(ev) else end_t
        if lab.startswith(('END', 'ERROR')): break
        if lab.startswith('SCENE '):
            name = lab[6:]; c = cap_for(name, spec['scenes'])
            cur_scene = c if c is not None else cur_scene
            speed = 8 if '(cut)' in name else 1
            segs.append({'from': m['t'], 'to': nxt, 'speed': speed, 'caption': cur_scene})
        elif lab.startswith('WAIT START '):
            name = lab[11:]; endm = next((e for e in ev[i + 1:] if e['label'].startswith('WAIT END ' + name)), None)
            t1 = endm['t'] if endm else nxt; dur = t1 - m['t']
            c = cap_for(name, spec['waits']); c = cur_scene if c is None else c
            speed = 1 if dur <= 10 else max(2, math.ceil(dur / 10))
            segs.append({'from': m['t'], 'to': t1, 'speed': speed, 'caption': c})
            if endm: i = ev.index(endm); nxt = ev[i + 1]['t'] if i + 1 < len(ev) else end_t; segs.append({'from': endm['t'], 'to': nxt, 'speed': 1, 'caption': cur_scene})
        i += 1
    out = []
    for g in segs:
        if g['to'] - g['from'] < 1.5 and out:
            out[-1]['to'] = g['to']; continue
        if out and out[-1]['caption'] == g['caption'] and out[-1]['speed'] == g['speed'] and abs(out[-1]['to'] - g['from']) < 0.05:
            out[-1]['to'] = g['to']
        else: out.append(dict(g))
    if out: out[0]['from'] = max(0.5, out[0]['from'])
    return out

jobs = []
for name, spec in CAP.items():
    if name == 'hero': continue
    jobs.append((name, spec, base))
for n, h in enumerate(CFG['heroes'], 1):
    hh = (S.get('heroes') or {}).get(h['key'])
    if not hh or 'confidence' not in hh: continue
    rel = hh.get('related') or []
    end_line = {'PRODUCT_BUG': 'a product bug, not the test'}.get(hh['category'], hh['categoryLabel'].lower())
    end_sub = ('; '.join(f"{r['tc']} gets the same verdict at {r['confidence']}%" for r in rel) + '.') if rel else h['bug'] + '.'
    ctx = dict(base, n=n, kind=h['kind'], heroTitle=h['title'], tc=hh['tc'], categoryLabel=hh['categoryLabel'],
               sub=hh['subcategory'].replace('_', ' '), confidence=hh['confidence'],
               ambiguousNote=' (flagged ambiguous)' if hh.get('ambiguous') else '', cause=hh['cause'].rstrip('.') + '.',
               endLine=end_line, endSub=end_sub)
    jobs.append((h['video'], dict(CAP['hero'], rec='hero-' + h['key']), ctx))

want = [a for a in sys.argv[1:] if not a.startswith('--')]
for name, spec, ctx in jobs:
    if want and name not in want: continue
    rec = RUN / 'rec' / spec['rec']
    if not (rec / 'markers.json').exists(): print('skip', name, '(no recording yet)'); continue
    markers = json.loads((rec / 'markers.json').read_text())
    sp = {'raw': str(rec / 'raw.webm'), 'out': str(RUN / 'videos' / (name + '.mp4')),
          'eyebrow': fmt(spec['eyebrow'], ctx), 'title': fmt(spec['title'], ctx), 'subtitle': fmt(spec['subtitle'], ctx),
          'segments': [dict(g, caption=fmt(g['caption'], ctx)) for g in segments(markers, spec)],
          'end': fmt(spec['end'], ctx), 'endSub': fmt(spec['endSub'], ctx)}
    left = re.findall(r'\{[a-zA-Z]+\}', json.dumps(sp))
    if left: print('WARN', name, 'unfilled', sorted(set(left)))
    p = RUN / 'specs' / (name + '.json'); p.write_text(json.dumps(sp, indent=1))
    if '--specs-only' in sys.argv: print('spec', p); continue
    subprocess.run([sys.executable, str(KIT / 'tools/edit.py'), str(p)], check=True)
