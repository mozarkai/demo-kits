// Runs a scene in Chrome against TCM. Records video + timestamped markers unless --no-video.
// usage: node browser/rec.js <scene.js> <outName> [--project sandbox|demo] [--no-video]
// Scenes get { page, mark, click, type, hover, glide, go, scrollBy, waitUntil, S, CFG, KIT, RUN, args }.
const fs = require('fs'), path = require('path');
const { KIT, RUN, CFG, state, pw, query, BROWSER_STATE } = require('./kit');
const W = 1440, H = 900;
const argv = process.argv.slice(2);
const [sceneFile, outName] = argv;
const which = argv.includes('--project') ? argv[argv.indexOf('--project') + 1] : 'demo';
const record = !argv.includes('--no-video');
const Q = query(which);

const CURSOR = `
(() => {
  if (window.__cur) return; window.__cur = 1;
  const add = () => {
    const c = document.createElement('div');
    c.style.cssText = 'position:fixed;z-index:2147483647;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:rgba(0,45,222,.35);border:2px solid #002dde;pointer-events:none;transition:transform .12s;left:-50px;top:-50px';
    document.documentElement.appendChild(c);
    addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', e => {
      c.style.transform = 'scale(.7)';
      const r = document.createElement('div');
      r.style.cssText = 'position:fixed;z-index:2147483646;left:' + e.clientX + 'px;top:' + e.clientY + 'px;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;border:3px solid #f35800;pointer-events:none;transition:all .5s ease-out;opacity:1';
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.width = r.style.height = '56px'; r.style.margin = '-28px 0 0 -28px'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 600);
    }, true);
    addEventListener('mouseup', () => { c.style.transform = 'scale(1)'; }, true);
  };
  if (document.documentElement) add(); else addEventListener('DOMContentLoaded', add);
})();`;

(async () => {
  const { chromium } = pw();
  const outDir = path.join(RUN, 'rec', outName); fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome' });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, storageState: BROWSER_STATE,
    ...(record ? { recordVideo: { dir: outDir, size: { width: W, height: H } } } : {}) });
  await ctx.addInitScript(CURSOR);
  const page = await ctx.newPage();
  // REHEARSAL FIX: log failed API calls (HTTP >= 400) to run/rec/<name>/http-errors.log for diagnosis.
  page.on('response', async (r) => { if (r.status() >= 400 && /mozark\.ai/.test(r.url())) { let b = ''; try { b = (await r.text()).slice(0, 500); } catch {} fs.appendFileSync(path.join(outDir, 'http-errors.log'), new Date().toISOString() + ' ' + r.status() + ' ' + r.request().method() + ' ' + r.url().split('?')[0] + ' ' + b.replace(/\s+/g, ' ') + '\n'); } });
  // REHEARSAL FIX: the AI Author UI only says "Something went wrong"; the real reason (e.g. HTTP 402
  // INSUFFICIENT_CREDITS) is in the ai-jobs API response. Print it and expose it to scenes as ai.lastError.
  const ai = { lastError: null };
  page.on('response', async (r) => { if (!/\/api\/ai-jobs/.test(r.url())) return; try { const j = await r.json(); for (const x of [].concat(j.data || j)) { const d = x && x.error && (x.error.detail || x.error.message); if (d && d !== ai.lastError) { ai.lastError = d; console.log('AI_JOB_ERROR', d.slice(0, 400)); } } } catch {} });
  const t0 = Date.now(); const marks = [];
  const mark = (label) => { const t = (Date.now() - t0) / 1000; marks.push({ t, label }); console.log(`[${t.toFixed(1)}s] ${label}`); };
  const glide = async (loc) => {
    await loc.scrollIntoViewIfNeeded();
    const bb = await loc.boundingBox(); if (!bb) return;
    await page.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2, { steps: 18 });
    await page.waitForTimeout(250);
  };
  const click = async (loc, pause = 900) => { await glide(loc); await loc.click(); await page.waitForTimeout(pause); };
  const type = async (loc, text) => { await click(loc, 200); await loc.pressSequentially(text, { delay: 45 }); await page.waitForTimeout(500); };
  const hover = async (loc, pause = 1200) => { await glide(loc).catch(() => {}); await page.waitForTimeout(pause); };
  const go = async (p) => { await page.goto(CFG.tcmUrl + p + (p.includes('?') ? '&' : '?') + Q, { waitUntil: 'domcontentloaded' }); await page.waitForTimeout(3500); };
  const scrollBy = async (dy, loc) => { if (loc) await glide(loc).catch(() => {}); for (let i = 0; i < 8; i++) { await page.mouse.wheel(0, dy / 8); await page.waitForTimeout(60); } await page.waitForTimeout(700); };
  const waitUntil = async (fn, label, maxMs = 30 * 60e3, every = 5000) => {
    mark('WAIT START ' + label);
    const end = Date.now() + maxMs; let ok = false;
    // REHEARSAL FIX: save a screenshot every minute during long waits (run/rec/<name>/wait.png) so a stuck
    // or failed AI job can be seen without killing the scene.
    let lastShot = 0;
    while (Date.now() < end) {
      if (await fn().catch(() => false)) { ok = true; break; }
      if (Date.now() - lastShot > 60e3) { lastShot = Date.now(); await page.screenshot({ path: path.join(outDir, 'wait.png') }).catch(() => {}); }
      await page.waitForTimeout(every);
    }
    mark('WAIT END ' + label + (ok ? '' : ' (TIMED OUT)'));
    await page.waitForTimeout(800);
    return ok;
  };
  const env = { ai, page, ctx, mark, click, type, hover, glide, go, scrollBy, waitUntil, S: state(), CFG, KIT, RUN, Q, which, args: argv };
  let failed = false;
  try { await require(path.resolve(sceneFile))(env); mark('END'); }
  catch (e) { failed = true; mark('ERROR ' + e.message.split('\n')[0]); await page.screenshot({ path: path.join(outDir, 'error.png') }); }
  const vid = record ? page.video() : null;
  await ctx.storageState({ path: BROWSER_STATE });
  await ctx.close(); await b.close();
  if (vid) fs.renameSync(await vid.path(), path.join(outDir, 'raw.webm'));
  fs.writeFileSync(path.join(outDir, 'markers.json'), JSON.stringify(marks, null, 1));
  console.log(failed ? 'SCENE_FAILED: see ' + path.join(outDir, 'error.png') : 'saved ' + outDir);
  process.exit(failed ? 1 : 0);
})();
