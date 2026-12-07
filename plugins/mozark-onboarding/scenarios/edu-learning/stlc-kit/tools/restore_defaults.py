#!/usr/bin/env python3
"""Put the user's default org/app/project back to what preflight.py recorded."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import acp, state, save_state
p = state().get('prevDefaults')
if not p or not p.get('defaultOrganizationId'): sys.exit('Nothing recorded to restore.')
r = acp('PATCH', '/users/me/platform-defaults', p)
if 'error' in r: sys.exit(f'API_ERROR {r}')
save_state(defaultSwitched=False)
print('Restored default org/app/project.')
