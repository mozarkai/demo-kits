// Shared paths and settings for the browser scripts.
const fs = require('fs'), path = require('path'), os = require('os');
const KIT = path.resolve(__dirname, '..');
const RUN = path.join(KIT, 'run');
const CFG = JSON.parse(fs.readFileSync(path.join(KIT, 'kit.json'), 'utf8'));
const state = () => JSON.parse(fs.readFileSync(path.join(RUN, 'state.json'), 'utf8'));
const pw = () => require(path.join(KIT, 'suite', 'node_modules', 'playwright'));
const creds = () => {
  const p = (process.env.MOZARK_CREDS || state().credsPath || CFG.defaultCredsPath).replace(/^~/, os.homedir());
  const [u, pass] = fs.readFileSync(p, 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
  return { u, pass };
};
const query = (which = 'demo') => { const s = state(); return `orgId=${s.orgId}&appId=${s.appId}&projectId=${which === 'sandbox' ? s.sandboxProjectId : s.demoProjectId}`; };
module.exports = { KIT, RUN, CFG, state, pw, creds, query, BROWSER_STATE: path.join(RUN, 'browser-state.json') };
