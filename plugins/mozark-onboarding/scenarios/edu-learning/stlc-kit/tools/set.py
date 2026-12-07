#!/usr/bin/env python3
"""Save values in run/state.json:  python3 tools/set.py reqCount=94 demoRunTr=TR-2"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import save_state
kv = {}
for a in sys.argv[1:]:
    k, v = a.split('=', 1)
    try: v = json.loads(v)
    except Exception: pass
    kv[k] = v
save_state(**kv); print('saved', ', '.join(kv))
