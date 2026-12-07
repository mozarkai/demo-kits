// Signs in to TCM in Chrome and saves the browser session to run/browser-state.json.
// usage: node browser/login.js
const fs = require('fs');
const { CFG, pw, creds, query, BROWSER_STATE, RUN } = require('./kit');
(async () => {
  const { chromium } = pw();
  const { u, pass } = creds();
  const b = await chromium.launch({ channel: 'chrome' });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(CFG.tcmUrl + '/?' + query('demo'), { waitUntil: 'networkidle' });
  const email = page.locator('input[type=email], input[name=email], input[name=username]').first();
  await email.fill(u);
  const pwField = page.locator('input[type=password]').first();
  if (!(await pwField.isVisible().catch(() => false))) { await page.keyboard.press('Enter'); await page.waitForTimeout(2000); }
  await page.locator('input[type=password]').first().fill(pass);
  await page.keyboard.press('Enter');
  try { await page.waitForURL(u => u.toString().startsWith(CFG.tcmUrl), { timeout: 60000 }); }
  catch { await page.screenshot({ path: RUN + '/login-error.png' }); console.log('LOGIN_UI_FAILED: see run/login-error.png'); process.exit(1); }
  await page.waitForLoadState('networkidle'); await page.waitForTimeout(3000);
  await ctx.storageState({ path: BROWSER_STATE });
  console.log('OK browser session saved');
  await b.close();
})();
