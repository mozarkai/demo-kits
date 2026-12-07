#!/usr/bin/env python3
"""Pre-flight and provisioning.

  python3 tools/preflight.py [--creds PATH] [--org NAME_OR_ID] [--app NAME]
                             [--sandbox NAME] [--demo NAME] [--create] [--switch-default]

Without --create it only checks and reports what it would create.
Writes run/state.json with the user, org, app and project ids. Never prints the password.
Exit codes: 0 ready, 2 needs a decision (message says which), 1 hard failure.
"""
import argparse, json, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from common import CFG, acp, login, save_state, state, creds_path

ap = argparse.ArgumentParser()
ap.add_argument('--creds'); ap.add_argument('--org'); ap.add_argument('--app', default=CFG['defaults']['appName'])
ap.add_argument('--sandbox', default=CFG['defaults']['sandboxProject'])
ap.add_argument('--demo', default=CFG['defaults']['demoProject'])
ap.add_argument('--create', action='store_true', help='create the app/projects if missing')
ap.add_argument('--switch-default', action='store_true', help="set the user's default org/app/project to the demo project")
a = ap.parse_args()

if a.creds: save_state(credsPath=a.creds)
print('Credentials file:', creds_path())
login(force=True)
print('OK  signed in to Mozark preprod')

me = acp('GET', '/users/me')
if 'error' in me: sys.exit(f'API_ERROR /users/me {me}')
save_state(userId=me['id'], userName=me.get('name'),
           prevDefaults=state().get('prevDefaults') or {k: me.get(k) for k in ('defaultOrganizationId', 'defaultAppId', 'defaultProjectId')})
print('OK  user', me.get('name'))

orgs = acp('GET', '/organizations').get('items', [])
if not orgs: sys.exit('NO_ORG: this account belongs to no organisation. Ask a Mozark admin to add you to one.')
pick = None
if not a.org:
    a.org = state().get('orgName')  # remembered from an earlier run
if a.org:
    pick = next((o for o in orgs if o['id'] == a.org or o['name'].lower() == a.org.lower()), None)
    if not pick: sys.exit('ORG_NOT_FOUND: ' + a.org + '. Your orgs: ' + '; '.join(o['name'] for o in orgs))
elif len(orgs) == 1:
    pick = orgs[0]
else:
    print('ORG_CHOICE_NEEDED: you belong to several orgs. Re-run with --org "<name>". Orgs:')
    for o in orgs: print('   -', o['name'])
    sys.exit(2)
org = pick['id']
print('OK  org', pick['name'])

perms = set(acp('POST', '/users/permissions', {'orgId': org}).get('permissions', []))
missing = [p for p in CFG['requiredPermissions'] if p not in perms]
if missing:
    sys.exit('PERMISSIONS_MISSING in ' + pick['name'] + ': ' + ', '.join(missing) + '. Ask an org admin for Editor (or Admin) with AI agent access.')
print('OK  permissions for AI Author, test cases and runs')

apps = acp('GET', f'/apps?orgId={org}').get('items', [])
app = next((x for x in apps if x['name'].lower() == a.app.lower()), None)
todo = []
if not app:
    if CFG['createPermissions']['app'] not in perms: sys.exit(f'APP_MISSING: no app "{a.app}" and you cannot create apps in {pick["name"]}.')
    todo.append(f'app "{a.app}"')
    if a.create:
        app = acp('POST', '/apps', {'orgId': org, 'name': a.app})
        if 'error' in app: sys.exit(f'API_ERROR creating app {app}')
        print('NEW app', a.app)
projects = acp('GET', f"/projects?orgId={org}&appId={app['id']}").get('items', []) if app else []
ids = {}
for role, name in (('sandbox', a.sandbox), ('demo', a.demo)):
    p = next((x for x in projects if x['name'].lower() == name.lower()), None)
    if p and any(f['id'] == p['id'] for f in CFG['forbiddenProjects']): sys.exit('FORBIDDEN_PROJECT: ' + name)
    if not p:
        if CFG['createPermissions']['project'] not in perms: sys.exit(f'PROJECT_MISSING: no project "{name}" and you cannot create projects.')
        todo.append(f'{role} project "{name}"')
        if a.create:
            p = acp('POST', '/projects', {'orgId': org, 'appId': app['id'], 'name': name,
                                          'description': 'STLC demo kit: PRD to requirements, test cases, CI run and Failure Intelligence'})
            if 'error' in p: sys.exit(f'API_ERROR creating project {p}')
            print('NEW project', name)
    elif role == 'demo':
        print(f'WARN demo project "{name}" already exists. A clean recording needs an empty project; pass --demo "<new name>" if it has content.')
    if p: ids[role] = p['id']
if todo and not a.create:
    print('WOULD_CREATE: ' + ', '.join(todo) + '. Re-run with --create to create them.')
    sys.exit(2)

save_state(orgId=org, orgName=pick['name'], appId=app['id'], appName=app['name'],
           sandboxProjectId=ids['sandbox'], sandboxProjectName=a.sandbox,
           demoProjectId=ids['demo'], demoProjectName=a.demo)
print('OK  app and projects ready')

cur = me.get('defaultOrganizationId')
if cur != org:
    if a.switch_default:
        r = acp('PATCH', '/users/me/platform-defaults', {'defaultOrganizationId': org, 'defaultAppId': app['id'], 'defaultProjectId': ids['demo']})
        if 'error' in r: sys.exit(f'API_ERROR switching default org {r}')
        save_state(defaultSwitched=True)
        print('OK  default org switched to', pick['name'], '(previous defaults saved in run/state.json; tools/restore_defaults.py puts them back)')
    else:
        print(f'DEFAULT_ORG_DIFFERENT: your default org is not {pick["name"]}. Failure Intelligence bills its AI step to the default org.'
              ' Ask the user, then re-run with --switch-default.')
        sys.exit(2)
else:
    print('OK  default org is already', pick['name'])

s = state()
print(json.dumps({k: s[k] for k in ('orgName', 'appName', 'sandboxProjectName', 'demoProjectName')}, indent=1))
print('READY')
