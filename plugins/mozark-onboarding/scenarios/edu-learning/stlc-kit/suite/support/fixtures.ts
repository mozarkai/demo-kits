import { test as base, createBdd } from 'playwright-bdd';
import type { Page, TestInfo } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

// Evidence captured for every scenario, matching what TCM Failure Intelligence reads:
// console-log.json, network-log.json, a HAR, a screenshot after every step, plus Playwright's video and trace.
type Evidence = { console: any[]; network: any[] };

export const test = base.extend<{ evidence: Evidence; world: Record<string, any> }>({
  world: async ({}, use) => { await use({}); },
  context: async ({ browser }, use, testInfo) => {
    const harPath = testInfo.outputPath('network.har');
    const context = await browser.newContext({
      ...testInfo.project.use,
      baseURL: testInfo.project.use.baseURL,
      recordHar: { path: harPath, content: 'omit' },
      recordVideo: { dir: testInfo.outputPath('video') },
    } as any);
    // Record every toast the app shows (they auto-dismiss), so assertions and evidence never miss one.
    await context.addInitScript(() => {
      (window as any).__eduToasts = [];
      const seen = new WeakSet();
      const scan = () => document.querySelectorAll('.edu-toast, .lms-toast').forEach((el) => {
        if (seen.has(el)) return; seen.add(el);
        (window as any).__eduToasts.push({ type: /--error/.test(el.className) ? 'error' : /lms-toast/.test(el.className) ? 'lesson' : (el.className.match(/--(\w+)/) || [])[1] || 'info', text: (el as HTMLElement).innerText.replace(/\s+/g, ' ').trim(), at: Date.now() });
      });
      new MutationObserver(scan).observe(document, { childList: true, subtree: true });
    });
    await use(context);
    await context.close();
    if (fs.existsSync(harPath)) await testInfo.attach('network.har', { path: harPath, contentType: 'application/json' });
  },
  evidence: [async ({ page }, use, testInfo) => {
    const ev: Evidence = { console: [], network: [] };
    let n = 0, c = 0;
    page.on('console', (m) => ev.console.push({ id: `con-${++c}`, type: m.type(), text: m.text(), location: m.location(), time: new Date().toISOString() }));
    page.on('pageerror', (e) => ev.console.push({ id: `con-${++c}`, type: 'pageerror', text: e.message, time: new Date().toISOString() }));
    page.on('requestfinished', async (req) => {
      if (!/\/api\//.test(req.url())) return;
      const res = await req.response();
      let body: string | undefined;
      try { body = (await res?.text())?.slice(0, 2000); } catch { /* binary or gone */ }
      const t = req.timing();
      ev.network.push({ id: `net-${++n}`, method: req.method(), url: req.url(), status: res?.status(), durationMs: Math.round(t.responseEnd), requestBody: req.postData()?.slice(0, 1000), responseBody: body, time: new Date().toISOString() });
    });
    page.on('requestfailed', (req) => ev.network.push({ id: `net-${++n}`, method: req.method(), url: req.url(), status: 0, failure: req.failure()?.errorText, time: new Date().toISOString() }));
    await use(ev);
    await testInfo.attach('console-log.json', { body: JSON.stringify(ev.console, null, 2), contentType: 'application/json' });
    await testInfo.attach('network-log.json', { body: JSON.stringify(ev.network, null, 2), contentType: 'application/json' });
  }, { auto: true }],
});

export const { Given, When, Then, Before, After, AfterStep } = createBdd(test);

// Screenshot after every step, named by step order, so each BDD step has visual evidence.
let stepNo = 0;
Before(async () => { stepNo = 0; });
AfterStep(async ({ page, $step, $testInfo }: { page: Page; $step: any; $testInfo: TestInfo }) => {
  stepNo += 1;
  const file = $testInfo.outputPath(`step-${String(stepNo).padStart(2, '0')}.png`);
  await page.screenshot({ path: file }).catch(() => {});
  if (fs.existsSync(file)) await $testInfo.attach(`step ${stepNo}: ${$step.title}`, { path: file, contentType: 'image/png' });
});
