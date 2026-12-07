"""Shared helpers for the STLC demo kit: config, run state, credentials, Cognito sign-in,
and thin clients for the Mozark admin (ACP) API and the TCM (tcr-be) API.

Nothing here prints or stores the password. Tokens live in run/ only.
"""
import json, os, sys, time, urllib.request, urllib.error, pathlib

KIT = pathlib.Path(__file__).resolve().parent.parent
RUN = KIT / 'run'
RUN.mkdir(exist_ok=True)
CFG = json.loads((KIT / 'kit.json').read_text())
STATE_FILE = RUN / 'state.json'


def state():
    return json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}


def save_state(**kv):
    s = state(); s.update(kv)
    STATE_FILE.write_text(json.dumps(s, indent=1))
    return s


def creds_path():
    p = os.environ.get('MOZARK_CREDS') or state().get('credsPath') or CFG['defaultCredsPath']
    return pathlib.Path(os.path.expanduser(p))


def read_creds():
    p = creds_path()
    if not p.exists():
        sys.exit(f'CREDS_MISSING: no credentials file at {p}. Create it with your email on line 1 and password on line 2.')
    lines = [l.strip() for l in p.read_text().splitlines() if l.strip()]
    if len(lines) < 2:
        sys.exit(f'CREDS_BAD: {p} must have the email on line 1 and the password on line 2.')
    return lines[0], lines[1]


def login(force=False):
    """Cognito USER_PASSWORD_AUTH; caches the ID token in run/idtoken for 50 minutes."""
    tf = RUN / 'idtoken'
    if not force and tf.exists() and time.time() - tf.stat().st_mtime < 50 * 60:
        return tf.read_text().strip()
    u, p = read_creds()
    c = CFG['cognito']
    req = urllib.request.Request(
        f"https://cognito-idp.{c['region']}.amazonaws.com/",
        data=json.dumps({'AuthFlow': 'USER_PASSWORD_AUTH', 'ClientId': c['clientId'],
                         'AuthParameters': {'USERNAME': u, 'PASSWORD': p}}).encode(),
        headers={'Content-Type': 'application/x-amz-json-1.1',
                 'X-Amz-Target': 'AWSCognitoIdentityProviderService.InitiateAuth'})
    try:
        r = json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:300]
        sys.exit(f'LOGIN_FAILED: Cognito refused the sign-in ({e.code}). Check the email and password in {creds_path()}. {body}')
    if 'AuthenticationResult' not in r:
        sys.exit(f"LOGIN_CHALLENGE: the account needs an extra sign-in step ({r.get('ChallengeName')}). Sign in once at {CFG['tcmUrl']} in a browser, then retry.")
    tok = r['AuthenticationResult']['IdToken']
    tf.write_text(tok)
    return tok


def _http(method, url, body=None, headers=None):
    h = {'Accept': 'application/json'}
    h.update(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, method=method, data=data, headers=h)
    try:
        raw = urllib.request.urlopen(req, timeout=120).read()
        return json.loads(raw) if raw.strip() else {'ok': True}
    except urllib.error.HTTPError as e:
        return {'error': e.code, 'body': e.read().decode()[:600]}


def acp(method, path, body=None):
    return _http(method, CFG['acpApi'] + path, body, {'Authorization': 'Bearer ' + login()})


def tcm(method, path, body=None, org=None, app=None):
    s = state()
    org = org or s.get('orgId'); app = app or s.get('appId')
    h = {'Authorization': 'Bearer ' + login(), 'x-organization-id': org or '', 'x-organization': org or '',
         'x-app-id': app or '', 'x-user-id': s.get('userId', ''), 'Referer': CFG['tcmUrl'] + '/'}
    return _http(method, CFG['tcmApi'] + path, body, h)


def q(project_key='demoProjectId'):
    """orgId/appId/projectId query string for the sandbox or the demo project."""
    s = state()
    return f"orgId={s['orgId']}&appId={s['appId']}&projectId={s[project_key]}"


def project_id(which):
    s = state()
    return s['sandboxProjectId'] if which == 'sandbox' else s['demoProjectId']


def die_if_error(r, what):
    if isinstance(r, dict) and 'error' in r:
        sys.exit(f'API_ERROR during {what}: HTTP {r["error"]} {r["body"]}')
    return r
