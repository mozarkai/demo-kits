#!/usr/bin/env python3
"""Build a terminal-replay page from a real Playwright run log (for recording the CI step)."""
import json, re, sys, html
log, out = sys.argv[1], sys.argv[2]
total = sys.argv[3] if len(sys.argv) > 3 else ''
raw = open(log, encoding='utf-8', errors='replace').read()
lines = []
for ln in raw.splitlines():
    ln = re.sub(r'\x1b\[[0-9;]*m', '', ln)
    if re.match(r'\s+[✓✘]\s+\d+', ln):
        ln = re.sub(r'\.features-gen-demo/demo/features/', '', ln)
        ln = re.sub(r'\s@module-\S+', '', ln)
        lines.append(ln.rstrip())
    elif re.match(r'\s+\d+ (passed|failed|flaky)', ln) or ln.startswith('Running '):
        lines.append(ln.rstrip())
data = json.dumps(lines)
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>CI run</title>
<style>
html,body{{margin:0;height:100%;background:#0b1020;font:15px/1.55 'JetBrains Mono',Menlo,monospace;color:#d6deeb}}
.bar{{height:34px;background:#1c2333;display:flex;align-items:center;gap:8px;padding:0 14px;color:#8a93a8;font-size:13px}}
.dot{{width:12px;height:12px;border-radius:50%}}
#t{{padding:16px 22px;white-space:pre;overflow:hidden;height:calc(100% - 66px)}}
.p{{color:#7fdbca}} .ok{{color:#22da6e}} .bad{{color:#ff6b6b}} .dim{{color:#637777}} .sum{{font-weight:bold}}
</style></head><body>
<div class="bar"><span class="dot" style="background:#ff5f56"></span><span class="dot" style="background:#ffbd2e"></span><span class="dot" style="background:#27c93f"></span><span style="margin-left:12px">edu-learning-e2e — CI · npx bddgen &amp;&amp; npx playwright test</span></div>
<div id="t"></div>
<script>
const L={data};
const t=document.getElementById('t');
const add=(h)=>{{const d=document.createElement('div');d.innerHTML=h;t.appendChild(d);while(t.scrollHeight>t.clientHeight&&t.children.length>1)t.removeChild(t.firstChild);}};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
async function type(s){{const d=document.createElement('div');d.innerHTML='<span class="p">ci@edu-learning-e2e $ </span>';t.appendChild(d);for(const c of s){{d.innerHTML+=esc(c);await new Promise(r=>setTimeout(r,35));}}}}
window.play=async(ms)=>{{
  await type('npx bddgen && npx playwright test');
  await new Promise(r=>setTimeout(r,600));
  add('<span class="dim">Generated {total} test files from demo/features (playwright-bdd 9.2.1)</span>');
  for(const l of L){{
    let c=l.includes('✓')?'ok':l.includes('✘')?'bad':/passed|failed/.test(l)?'sum':'dim';
    if(/failed/.test(l)&&!l.includes('✘'))c='sum bad'; if(/passed/.test(l)&&!l.includes('✓'))c='sum ok';
    add('<span class="'+c+'">'+esc(l)+'</span>');
    await new Promise(r=>setTimeout(r,ms));
  }}
  add('');
  add('<span class="dim">Evidence per scenario: step screenshots, console-log.json, network-log.json, network.har, video on failure</span>');
  add('<span class="dim">Reports: demo/reports/results.json · demo/reports/junit.xml · demo/reports/html/</span>');
  window.done=true;
}};
</script></body></html>"""
open(out, 'w').write(page)
print(len(lines), 'lines')
