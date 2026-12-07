#!/usr/bin/env python3
"""Cut a raw scene recording into a captioned MP4.
usage: edit.py spec.json
spec: {"raw": "...webm", "out": "...mp4", "eyebrow": "...", "title": "...", "subtitle": "...",
       "segments": [{"from": s, "to": s, "speed": 1, "caption": "..."}], "end": "closing line"}
"""
import json, subprocess, sys, os, tempfile, textwrap

FONT_B = str(__import__('pathlib').Path(__file__).resolve().parent.parent / 'inputs/fonts/Poppins-SemiBold.ttf')
FONT_R = str(__import__('pathlib').Path(__file__).resolve().parent.parent / 'inputs/fonts/Poppins-Regular.ttf')
W, H, FPS = 1440, 810, 30
NAVY, AZURE, PURPLE = '0x00092c', '0x002dde', '0x9672f8'

def esc(t):  # drawtext escaping
    return t.replace('\\', '\\\\').replace(':', '\\:').replace("'", "’").replace(',', '\\,')

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:400]); print(r.stderr[-2000:]); sys.exit(1)

def card(path, eyebrow, title, subtitle, secs=3.5):
    lines = textwrap.wrap(title, 34)
    dt = [f"drawbox=x=0:y=0:w=16:h={H}:color={AZURE}:t=fill",
          f"drawtext=expansion=none:fontfile={FONT_B}:text='{esc(eyebrow.upper())}':fontcolor={PURPLE}:fontsize=22:x=120:y=300"]
    y = 350
    for ln in lines:
        dt.append(f"drawtext=expansion=none:fontfile={FONT_B}:text='{esc(ln)}':fontcolor=0xfafbfa:fontsize=56:x=120:y={y}"); y += 72
    for ln in textwrap.wrap(subtitle or '', 70):
        dt.append(f"drawtext=expansion=none:fontfile={FONT_R}:text='{esc(ln)}':fontcolor=0xc9cde0:fontsize=26:x=120:y={y + 20}"); y += 40
    dt.append(f"drawtext=expansion=none:fontfile={FONT_B}:text='mozark':fontcolor=0xfafbfa@0.8:fontsize=26:x=120:y={H - 90}")
    vf = ','.join(dt) + f",fade=t=in:st=0:d=0.4,fade=t=out:st={secs - 0.4}:d=0.4"
    run(['ffmpeg', '-y', '-f', 'lavfi', '-i', f'color=c={NAVY}:s={W}x{H}:r={FPS}:d={secs}', '-vf', vf,
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS), path])

def segment(raw, path, a, b, speed, caption, step=None):
    cap = []
    if caption:
        lines = textwrap.wrap(caption, 100)[:2]
        bh = 30 + 40 * len(lines)
        cap.append(f"drawbox=x=0:y={H - bh}:w={W}:h={bh}:color={NAVY}@0.88:t=fill")
        cap.append(f"drawbox=x=0:y={H - bh}:w=10:h={bh}:color={AZURE}:t=fill")
        y = H - bh + 18
        for ln in lines:
            cap.append(f"drawtext=expansion=none:fontfile={FONT_R}:text='{esc(ln)}':fontcolor=0xfafbfa:fontsize=27:x=40:y={y}"); y += 40
    if speed != 1:
        cap.append(f"drawtext=expansion=none:fontfile={FONT_B}:text='{speed:g}× speed':fontcolor=0xfafbfa:fontsize=20:x={W - 170}:y=24:box=1:boxcolor={NAVY}@0.8:boxborderw=10")
    vf = f"crop=1440:810:0:0,setpts=(PTS-STARTPTS)/{speed},fps={FPS}" + (',' + ','.join(cap) if cap else '')
    run(['ffmpeg', '-y', '-ss', f'{a}', '-to', f'{b}', '-i', raw, '-an', '-vf', vf,
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', path])

def main(spec_path):
    s = json.load(open(spec_path))
    tmp = tempfile.mkdtemp(prefix='edit-')
    parts = []
    c = os.path.join(tmp, '00-card.mp4'); card(c, s.get('eyebrow', ''), s['title'], s.get('subtitle', '')); parts.append(c)
    for i, g in enumerate(s['segments']):
        p = os.path.join(tmp, f'{i + 1:02d}.mp4')
        segment(g.get('raw', s['raw']), p, g['from'], g['to'], g.get('speed', 1), g.get('caption', ''))
        parts.append(p)
    if s.get('end'):
        e = os.path.join(tmp, '99-end.mp4'); card(e, s.get('eyebrow', ''), s['end'], s.get('endSub', ''), 3); parts.append(e)
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', s['out']])
    d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', s['out']], capture_output=True, text=True).stdout.strip()
    print('wrote', s['out'], f'{float(d):.1f}s')

if __name__ == '__main__':
    main(sys.argv[1])
